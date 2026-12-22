"""Offline BKT comparison on the frozen full-track packet (evaluation/bkt_protocol.md).

Fits one shared BKT parameter set on the training split only, scores it on the exact
phase5-full-v1 development and test rows next to the frozen baselines, and archives a
versioned run that is never overwritten. `--check` reproduces an archived run byte for byte.
"""

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from app.contracts import normalized_events
from app.release import load_release
from evaluation.metrics import prediction_metrics
from evaluation.runner import EVENTS
from research.bkt import G_GRID, L0_GRID, S_GRID, T_GRID, fit, next_probability
from scripts.evaluate_full import packet
from scripts.freeze_full_audit import ROOT, encoded

BASELINE_RUN = ROOT / "evaluation/results/phase5-full-v1"
NEAR_OPTIMAL_NATS = 1.0
MODELS = ("global_rate", "concept_smoothed", "bkt")


def lf_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def source_hashes() -> dict:
    paths = [
        *sorted((ROOT / "backend/app").glob("*.py")),
        *sorted((ROOT / "backend/evaluation").glob("*.py")),
        *sorted((ROOT / "backend/research").glob("*.py")),
        ROOT / "backend/scripts/evaluate_bkt.py",
        ROOT / "backend/scripts/evaluate_full.py",
    ]
    return {p.relative_to(ROOT).as_posix(): lf_hash(p) for p in paths}


def input_hashes() -> dict:
    paths = [
        ROOT / "evaluation/bkt_protocol.md",
        ROOT / "evaluation/full-scenarios.v1.json",
        ROOT / "evaluation/full-manifest.v1.json",
        BASELINE_RUN / "manifest.json",
        BASELINE_RUN / "development.json",
        BASELINE_RUN / "test.json",
    ]
    return {p.relative_to(ROOT).as_posix(): lf_hash(p) for p in paths}


def histories(release, case: dict) -> list[dict]:
    """Each eligible response with only the earlier eligible outcomes on its concept.

    Mirrors evaluation.runner.predict_case: the history comes from replaying events[:index].
    """
    from app.replay import replay

    events = normalized_events(EVENTS.validate_python(case["events"]))
    final = replay(release.graph.order, release.activities, [], events, release.config)
    rows = []
    for index, grade in enumerate(final.graded):
        if not grade.eligible:
            continue
        prefix = replay(release.graph.order, release.activities, [], events[:index], release.config)
        history = [
            bool(g.is_correct)
            for g in prefix.graded
            if g.eligible and g.concept_id == grade.concept_id
        ]
        rows.append(
            {
                "event_id": grade.event_id,
                "concept_id": grade.concept_id,
                "outcome": int(grade.is_correct),
                "history": history,
            }
        )
    return rows


def training_sequences(release, data: dict) -> list[list[bool]]:
    from app.replay import replay

    sequences = defaultdict(list)
    for case in data["cases"]:
        if case["split"] != "train":
            continue
        events = normalized_events(EVENTS.validate_python(case["events"]))
        state = replay(release.graph.order, release.activities, [], events, release.config)
        for g in state.graded:
            if g.eligible:
                sequences[(case["learner_id"], g.concept_id)].append(bool(g.is_correct))
    return [sequences[k] for k in sorted(sequences)]


def split_rows(release, data: dict, split: str) -> tuple[list[dict], int]:
    """BKT histories joined to the frozen baseline rows, in the frozen order.

    Each history must match the frozen row's prefix eligible count and successes.
    """
    frozen = json.loads((BASELINE_RUN / f"{split}.json").read_bytes())
    frozen_rows = [r for c in frozen["cases"] for r in c["prediction"]["rows"]]
    ours = [
        row for case in data["cases"] if case["split"] == split for row in histories(release, case)
    ]
    assert [r["event_id"] for r in ours] == [r["event_id"] for r in frozen_rows], (
        f"{split}: replayed rows differ from the frozen baseline rows"
    )
    joined = []
    for mine, base in zip(ours, frozen_rows, strict=True):
        assert mine["outcome"] == base["outcome"] and mine["concept_id"] == base["concept_id"]
        assert len(mine["history"]) == base["prefix_eligible_count"]
        assert sum(mine["history"]) == base["prefix_successes"]
        joined.append(
            {
                **mine,
                "global_rate": base["global_rate"],
                "concept_smoothed": base["concept_smoothed"],
            }
        )
    excluded = sum(sum(c["prediction"]["exclusions"].values()) for c in frozen["cases"])
    return joined, excluded


def metrics_for(rows: list[dict], excluded: int, column: str) -> dict:
    return prediction_metrics(
        [{"probability": r[column], "outcome": r["outcome"]} for r in rows], excluded
    )


def compute() -> dict:
    release = load_release(ROOT, "learngraph-full-v1")
    data, _manifest, _digest = packet()
    sequences = training_sequences(release, data)
    params, best_ll, scored = fit(sequences)
    near = [(p, ll) for p, ll in scored if ll >= best_ll - NEAR_OPTIMAL_NATS]
    outputs = {
        "fit": {
            "model": "Shared four-parameter BKT, no forgetting (evaluation/bkt_protocol.md)",
            "training_sequences": len(sequences),
            "training_responses": sum(map(len, sequences)),
            "training_patterns": sorted({"".join("1" if o else "0" for o in s) for s in sequences}),
            "grid": {"p_init": L0_GRID, "p_learn": T_GRID, "p_guess": G_GRID, "p_slip": S_GRID},
            "grid_points": len(scored),
            "fitted": params.as_dict(),
            "training_log_likelihood": best_ll,
            "near_optimal_nats": NEAR_OPTIMAL_NATS,
            "near_optimal_points": len(near),
        }
    }
    for split in ("development", "test"):
        rows, excluded = split_rows(release, data, split)
        for row in rows:
            row["bkt"] = next_probability(row["history"], params)
        result = {
            "split": split,
            "metrics": {m: metrics_for(rows, excluded, m) for m in MODELS},
            "rows": [
                {
                    "event_id": r["event_id"],
                    "concept_id": r["concept_id"],
                    "outcome": r["outcome"],
                    "prior_eligible_on_concept": len(r["history"]),
                    "global_rate": r["global_rate"],
                    "concept_smoothed": r["concept_smoothed"],
                    "bkt": r["bkt"],
                }
                for r in rows
            ],
        }
        if split == "test":
            spread = {"log_loss": [], "brier": [], "roc_auc": []}
            for near_params, _ll in near:
                scored_rows = [
                    {
                        "probability": next_probability(r["history"], near_params),
                        "outcome": r["outcome"],
                    }
                    for r in rows
                ]
                m = prediction_metrics(scored_rows, excluded)
                for key, values in spread.items():
                    values.append(m[key])
            result["sensitivity"] = {
                "description": "Test metrics across every grid point within "
                f"{NEAR_OPTIMAL_NATS} nat of the best training log-likelihood. Descriptive only.",
                "points": len(near),
                **{
                    key: {"min": min(v), "max": max(v)}
                    for key, v in spread.items()
                    if all(x is not None for x in v)
                },
            }
        outputs[split] = result
    return outputs


def fmt(value) -> str:
    return "—" if value is None else f"{value:.6f}"


def report(outputs: dict, manifest: dict) -> str:
    fit_ = outputs["fit"]
    p = fit_["fitted"]
    lines = [
        "# Offline BKT comparison — v1",
        "",
        f"Protocol fixed before measurement: [bkt_protocol.md](../../bkt_protocol.md). "
        f"Measured at commit {manifest['source_commit'][:7]}"
        f"{' (dirty tree)' if manifest['source_dirty'] else ''}. Synthetic, public, not blind.",
        "",
        f"Shared BKT fitted on {fit_['training_responses']} training responses in "
        f"{fit_['training_sequences']} sequences "
        f"(patterns: {', '.join(fit_['training_patterns'])}). "
        f"Grid maximum likelihood over {fit_['grid_points']} points: "
        f"L0={p['p_init']}, T={p['p_learn']}, G={p['p_guess']}, S={p['p_slip']}; "
        f"training log-likelihood {fit_['training_log_likelihood']:.6f}.",
        "",
    ]
    for split in ("test", "development"):
        result = outputs[split]
        n = result["metrics"]["bkt"]["eligible_predictions"]
        lines += [
            f"## {split.capitalize()} ({n} predictions)",
            "",
            "| Model | Log loss | Brier | ROC AUC | Average precision |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        for model in MODELS:
            m = result["metrics"][model]
            lines.append(
                f"| {model} | {fmt(m['log_loss'])} | {fmt(m['brier'])} | "
                f"{fmt(m['roc_auc'])} | {fmt(m['pr_auc'])} |"
            )
        lines.append("")
    s = outputs["test"]["sensitivity"]
    lines += [
        "## Sensitivity (descriptive)",
        "",
        f"{s['points']} grid points lie within {fit_['near_optimal_nats']} nat of the best "
        "training log-likelihood. Across them, test log loss ranges "
        f"{fmt(s['log_loss']['min'])}–{fmt(s['log_loss']['max'])}, Brier "
        f"{fmt(s['brier']['min'])}–{fmt(s['brier']['max'])}"
        + (
            f", ROC AUC {fmt(s['roc_auc']['min'])}–{fmt(s['roc_auc']['max'])}."
            if "roc_auc" in s
            else "."
        ),
        "",
        "Baseline probabilities are copied unchanged from phase5-full-v1. Per-row BKT "
        "probabilities, history lengths, hashes and environment are in the adjacent JSON files. "
        "No result here is evidence about real learners, mastery or learning gains.",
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
        if args.output.exists():
            raise ValueError("Never overwrite an existing run")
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
            "exposure": "Protocol committed before fitting; training inspected for size only; "
            "test scored once; no tuning",
        }
        args.output.mkdir(parents=True)
        for name, data in files.items():
            (args.output / name).write_bytes(data)
        (args.output / "manifest.json").write_bytes(encoded(manifest))
        (args.output / "report.md").write_bytes(report(outputs, manifest).encode())
    print(json.dumps({s: outputs[s]["metrics"] for s in ("development", "test")}, indent=1))


if __name__ == "__main__":
    main()
