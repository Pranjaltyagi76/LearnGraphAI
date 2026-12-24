"""Difficulty-aware prediction on varied synthetic data v1 (evaluation/difficulty_protocol.md).

Offline research only. Fits on training, reports development as a sanity check and scores
test once. Never imported by the API. `--output` writes a new run and never overwrites one;
`--check` reproduces an archived run byte for byte.
"""

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from app.release import load_release
from app.replay import replay
from evaluation.metrics import prediction_metrics
from experiments.logistic import fit, log, predict
from scripts.evaluate_bkt_varied import graded, load_data
from scripts.freeze_full_audit import ROOT, encoded

PROTOCOL = "evaluation/difficulty_protocol.md"
RERUN = ROOT / "evaluation/results/phase7-bkt-varied-v1"
VERSION = "v2"
PENALTY = 1.0
SENSITIVITY_PENALTIES = (0.1, 10.0)
COPIED = ("global_rate", "concept_smoothed", "bkt_shared", "oracle")
FITTED = ("pfa", "pfa_difficulty", "pfa_difficulty_ability")
EXTRAS = {
    "pfa": ("wins", "fails"),
    "pfa_difficulty": ("wins", "fails", "difficulty"),
    "pfa_difficulty_ability": ("wins", "fails", "difficulty", "other"),
}
COMPARATORS = ("global_rate", "concept_smoothed", "bkt_shared")
DIFFICULTY_AWARE = ("pfa_difficulty", "pfa_difficulty_ability")


def lf_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def source_hashes() -> dict:
    paths = [
        *sorted((ROOT / "backend/app").glob("*.py")),
        *sorted((ROOT / "backend/evaluation").glob("*.py")),
        *sorted((ROOT / "backend/experiments").glob("*.py")),
        ROOT / "backend/scripts/evaluate_bkt_varied.py",
        ROOT / "backend/scripts/evaluate_difficulty.py",
    ]
    return {p.relative_to(ROOT).as_posix(): lf_hash(p) for p in paths}


def input_hashes() -> dict:
    paths = [
        PROTOCOL,
        "evaluation/varied-scenarios.v1.json",
        "evaluation/varied-truth.v1.json",
        "evaluation/varied-manifest.v1.json",
        *(
            f"evaluation/results/phase7-bkt-varied-v1/{n}"
            for n in ("manifest.json", "development.json", "test.json")
        ),
    ]
    return {p: lf_hash(ROOT / p) for p in paths}


def feature_rows(release, case: dict) -> list[dict]:
    """Every eligible response with features from the replay of only the earlier events."""
    events, final = graded(release, case)
    out = []
    for index, grade in enumerate(final.graded):
        if not grade.eligible:
            continue
        prefix = replay(release.graph.order, release.activities, [], events[:index], release.config)
        concept = grade.concept_id
        earlier = [g for g in prefix.graded if g.eligible]
        same = [bool(g.is_correct) for g in earlier if g.concept_id == concept]
        other = [bool(g.is_correct) for g in earlier if g.concept_id != concept]
        rate = (sum(other) + 1) / (len(other) + 2)
        out.append(
            {
                "event_id": grade.event_id,
                "concept_id": concept,
                "outcome": int(grade.is_correct),
                "history_length": len(same),
                "features": {
                    "wins": float(sum(same)),
                    "fails": float(len(same) - sum(same)),
                    "difficulty": float(release.activities[grade.activity_id]["difficulty"]),
                    "other": log(rate / (1 - rate)),
                },
            }
        )
    return out


def vector(order, row: dict, model: str) -> list[float]:
    indicators = [1.0 if row["concept_id"] == c else 0.0 for c in order]
    return indicators + [row["features"][name] for name in EXTRAS[model]]


def penalised(order, model: str) -> list[bool]:
    return [False] * len(order) + [True] * len(EXTRAS[model])


def joined_rows(release, data: dict, split: str) -> list[dict]:
    archived = json.loads((RERUN / f"{split}.json").read_bytes())["rows"]
    ours = [r for c in data["cases"] if c["split"] == split for r in feature_rows(release, c)]
    assert [r["event_id"] for r in ours] == [r["event_id"] for r in archived], split
    for mine, base in zip(ours, archived, strict=True):
        assert mine["outcome"] == base["outcome"] and mine["concept_id"] == base["concept_id"]
        assert mine["history_length"] == base["prior_eligible_on_concept"]
        mine.update({m: base[m] for m in COPIED})
    return ours


def metrics_for(rows: list[dict], column: str) -> dict:
    return prediction_metrics(
        [{"probability": r[column], "outcome": r["outcome"]} for r in rows], 0
    )


def better(metrics: dict, model: str, against: tuple[str, ...]) -> dict:
    out = {}
    for key in ("log_loss", "brier", "roc_auc", "pr_auc"):
        mine, others = metrics[model][key], [metrics[a][key] for a in against]
        if mine is None or None in others:
            out[key] = None
        elif key in ("log_loss", "brier"):
            out[key] = all(mine < o for o in others)
        else:
            out[key] = all(mine > o for o in others)
    return out


def compute() -> dict:
    release = load_release(ROOT, "learngraph-full-v1")
    order = list(release.graph.order)
    data, _oracle = load_data()
    train = [r for c in data["cases"] if c["split"] == "train" for r in feature_rows(release, c)]
    outcomes = [r["outcome"] for r in train]

    def fit_model(model: str, penalty: float):
        return fit(
            [vector(order, r, model) for r in train], outcomes, penalised(order, model), penalty
        )

    weights, fits = {}, {}
    for model in FITTED:
        w, iterations = fit_model(model, PENALTY)
        weights[model] = w
        names = [f"concept:{c}" for c in order] + list(EXTRAS[model])
        fits[model] = {"weights": dict(zip(names, w, strict=True)), "iterations": iterations}
    sensitivity_weights = {
        (model, penalty): fit_model(model, penalty)[0]
        for model in DIFFICULTY_AWARE
        for penalty in SENSITIVITY_PENALTIES
    }
    outputs = {
        "fit": {
            "protocol": PROTOCOL,
            "training_rows": len(train),
            "penalty": PENALTY,
            "models": fits,
        }
    }
    for split in ("development", "test"):
        rows = joined_rows(release, data, split)
        for r in rows:
            for model in FITTED:
                r[model] = predict(weights[model], vector(order, r, model))
        models = (*COPIED[:3], *FITTED, "oracle")
        metrics = {m: metrics_for(rows, m) for m in models}
        p, pd = metrics["pfa"], metrics["pfa_difficulty"]
        result = {
            "split": split,
            "metrics": metrics,
            "difficulty_helps": pd["log_loss"] < p["log_loss"] and pd["brier"] < p["brier"],
            "better_than_all_comparators": {
                m: better(metrics, m, COMPARATORS) for m in DIFFICULTY_AWARE
            },
            "rows": [
                {
                    "event_id": r["event_id"],
                    "concept_id": r["concept_id"],
                    "outcome": r["outcome"],
                    **{m: r[m] for m in models},
                }
                for r in rows
            ],
        }
        if split == "test":
            result["sensitivity"] = {
                "description": "Test metrics of the difficulty-aware models refitted with other "
                "fixed penalties. Descriptive only; not used to choose anything.",
                "fits": [
                    {
                        "model": model,
                        "penalty": penalty,
                        **{
                            k: v
                            for k, v in prediction_metrics(
                                [
                                    {
                                        "probability": predict(w, vector(order, r, model)),
                                        "outcome": r["outcome"],
                                    }
                                    for r in rows
                                ],
                                0,
                            ).items()
                            if k in ("log_loss", "brier")
                        },
                    }
                    for (model, penalty), w in sensitivity_weights.items()
                ],
            }
        outputs[split] = result
    return outputs


NAMES = {
    "global_rate": "Global rate",
    "concept_smoothed": "Per-concept smoothing",
    "bkt_shared": "Shared BKT",
    "pfa": "PFA",
    "pfa_difficulty": "PFA + difficulty",
    "pfa_difficulty_ability": "PFA + difficulty + ability",
    "oracle": "Oracle (reference only)",
}


def fmt(value) -> str:
    return "—" if value is None else f"{value:.6f}"


def report(outputs: dict, manifest: dict) -> str:
    fit_ = outputs["fit"]
    lines = [
        f"# Difficulty-aware prediction on varied synthetic data — {VERSION}",
        "",
        "Protocol fixed before measurement: "
        "[difficulty_protocol.md](../../difficulty_protocol.md). "
        f"Measured at commit {manifest['source_commit'][:7]}"
        f"{' (dirty tree)' if manifest['source_dirty'] else ''}. Simulator output "
        "(varied-sim-v1), public, not blind. The simulator uses catalog difficulty directly.",
        "",
        "This run replaces [phase7-difficulty-v1](../phase7-difficulty-v1/report.md), whose "
        "floating-point output did not reproduce across platforms. The method is unchanged; exp "
        "and log are now computed in decimal arithmetic (protocol amendment 1).",
        "",
        f"Logistic models fitted on {fit_['training_rows']} training responses with L2 penalty "
        f"{fit_['penalty']} (concept intercepts unpenalised). Non-intercept weights:",
        "",
        "| Model | Iterations | wins | fails | difficulty | other |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for model in FITTED:
        f = fit_["models"][model]
        w = f["weights"]
        cells = [fmt(w[k]) if k in w else "—" for k in ("wins", "fails", "difficulty", "other")]
        lines.append(f"| {NAMES[model]} | {f['iterations']} | {' | '.join(cells)} |")
    lines.append("")
    for split in ("test", "development"):
        result = outputs[split]
        n = result["metrics"]["global_rate"]["eligible_predictions"]
        lines += [
            f"## {split.capitalize()} ({n} predictions)",
            "",
            "| Model | Log loss | Brier | ROC AUC | Average precision |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        for model, m in result["metrics"].items():
            lines.append(
                f"| {NAMES[model]} | {fmt(m['log_loss'])} | {fmt(m['brier'])} | "
                f"{fmt(m['roc_auc'])} | {fmt(m['pr_auc'])} |"
            )
        lines += [
            "",
            "- Difficulty helps (lower log loss and Brier than PFA): "
            f"{'yes' if result['difficulty_helps'] else 'no'}.",
        ]
        for model, verdict in result["better_than_all_comparators"].items():
            wins = [k for k, v in verdict.items() if v]
            lines.append(
                f"- {NAMES[model]} beats the global rate, smoothing and shared BKT on: "
                f"{', '.join(wins) or 'no metric'}."
            )
        lines.append("")
    lines += [
        "## Sensitivity (descriptive)",
        "",
        "| Model | Penalty | Test log loss | Test Brier |",
        "| --- | ---: | ---: | ---: |",
    ]
    for f in outputs["test"]["sensitivity"]["fits"]:
        lines.append(
            f"| {NAMES[f['model']]} | {f['penalty']} | {fmt(f['log_loss'])} | {fmt(f['brier'])} |"
        )
    lines += [
        "",
        "Global-rate, smoothing, shared-BKT and oracle probabilities are copied unchanged from "
        "phase7-bkt-varied-v1. The oracle row is the simulator's true probability, not a model. "
        "Results describe fit to this simulator only, not real learners, mastery or learning "
        "gains, and do not show that authored difficulty is accurate for real learners.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if bool(args.output) == bool(args.check):
        parser.error("Choose exactly one of --output or --check")
    if args.output and args.output.exists():
        raise SystemExit("Never overwrite an existing run")
    outputs = compute()
    files = {f"{name}.json": encoded(value) for name, value in outputs.items()}
    if args.check:
        manifest = json.loads((args.check / "manifest.json").read_bytes())
        assert manifest["source_hashes_lf"] == source_hashes(), "Measured source differs"
        assert manifest["input_hashes_lf"] == input_hashes(), "Measured input differs"
        for name, data in files.items():
            assert (args.check / name).read_bytes() == data, f"{name} differs"
            assert hashlib.sha256(data).hexdigest() == manifest["output_hashes"][name]
        assert (args.check / "report.md").read_bytes() == report(outputs, manifest).encode()
    else:
        manifest = {
            "source_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            "source_dirty": bool(
                subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
            ),
            "measured_at": datetime.now(UTC)
            .isoformat(timespec="milliseconds")
            .replace("+00:00", "Z"),
            "source_hashes_lf": source_hashes(),
            "input_hashes_lf": input_hashes(),
            "release_hash": load_release(ROOT, "learngraph-full-v1").manifest["release_hash"],
            "environment": {"python": sys.version, "platform": platform.platform()},
            "output_hashes": {
                name: hashlib.sha256(data).hexdigest() for name, data in files.items()
            },
            "exposure": "Protocol committed before fitting; test scored once; no tuning",
        }
        args.output.mkdir(parents=True)
        for name, data in files.items():
            (args.output / name).write_bytes(data)
        (args.output / "manifest.json").write_bytes(encoded(manifest))
        (args.output / "report.md").write_bytes(report(outputs, manifest).encode())
    print(json.dumps({s: outputs[s]["metrics"] for s in ("development", "test")}, indent=1))


if __name__ == "__main__":
    main()
