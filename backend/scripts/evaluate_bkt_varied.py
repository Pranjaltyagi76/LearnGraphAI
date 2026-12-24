"""BKT rerun on varied synthetic data v1 (evaluation/bkt_varied_protocol.md).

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
from collections import defaultdict
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path

from app.contracts import normalized_events
from app.release import load_release
from app.replay import replay
from evaluation.metrics import prediction_metrics
from evaluation.runner import EVENTS
from research.bkt import G_GRID, L0_GRID, S_GRID, T_GRID, fit, next_probability
from scripts.freeze_full_audit import ROOT, encoded

PROTOCOL = "evaluation/bkt_varied_protocol.md"
SCENARIOS = "evaluation/varied-scenarios.v1.json"
TRUTH = "evaluation/varied-truth.v1.json"
DATA_MANIFEST = "evaluation/varied-manifest.v1.json"
NEAR_OPTIMAL_NATS = 1.0
MIN_CONCEPT_SEQUENCES = 10
MODELS = ("global_rate", "concept_smoothed", "bkt_shared", "bkt_per_concept", "oracle")
COMPETITORS = ("bkt_shared", "bkt_per_concept")
BASELINES = ("global_rate", "concept_smoothed")
GRID = {"p_init": L0_GRID, "p_learn": T_GRID, "p_guess": G_GRID, "p_slip": S_GRID}


def lf_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def source_hashes() -> dict:
    paths = [
        *sorted((ROOT / "backend/app").glob("*.py")),
        *sorted((ROOT / "backend/evaluation").glob("*.py")),
        *sorted((ROOT / "backend/research").glob("*.py")),
        ROOT / "backend/scripts/evaluate_bkt_varied.py",
    ]
    return {p.relative_to(ROOT).as_posix(): lf_hash(p) for p in paths}


def input_hashes() -> dict:
    return {p: lf_hash(ROOT / p) for p in (PROTOCOL, SCENARIOS, TRUTH, DATA_MANIFEST)}


def load_data() -> tuple[dict, dict]:
    raw, truth_raw = (ROOT / SCENARIOS).read_bytes(), (ROOT / TRUTH).read_bytes()
    manifest = json.loads((ROOT / DATA_MANIFEST).read_bytes())
    assert hashlib.sha256(raw).hexdigest() == manifest["scenarios_sha256"], "scenario hash"
    assert hashlib.sha256(truth_raw).hexdigest() == manifest["truth_sha256"], "truth hash"
    data, truth = json.loads(raw), json.loads(truth_raw)
    oracle = {r["event_id"]: r["p_correct"] for t in truth["learners"] for r in t["responses"]}
    return data, oracle


def graded(release, case: dict):
    events = normalized_events(EVENTS.validate_python(case["events"]))
    return events, replay(release.graph.order, release.activities, [], events, release.config)


def training(release, data: dict) -> tuple[dict, Fraction]:
    """Training sequences by concept, and the global rate with the release's prior."""
    by_concept, successes, count = defaultdict(list), 0, 0
    for case in data["cases"]:
        if case["split"] != "train":
            continue
        _, state = graded(release, case)
        per = defaultdict(list)
        for g in state.graded:
            if g.eligible:
                per[g.concept_id].append(bool(g.is_correct))
                count += 1
                successes += bool(g.is_correct)
        for concept in sorted(per):
            by_concept[concept].append(per[concept])
    policy = release.config["prediction"]
    prior_s, prior_f = policy["global_rate_prior_successes"], policy["global_rate_prior_failures"]
    return dict(by_concept), Fraction(successes + prior_s, count + prior_s + prior_f)


def rows_for(release, data: dict, split: str, oracle: dict) -> tuple[list[dict], int]:
    rows, excluded = [], 0
    for case in data["cases"]:
        if case["split"] != split:
            continue
        events, final = graded(release, case)
        for index, grade in enumerate(final.graded):
            if not grade.eligible:
                excluded += 1
                continue
            prefix = replay(
                release.graph.order, release.activities, [], events[:index], release.config
            )
            concept = grade.concept_id
            history = [
                bool(g.is_correct) for g in prefix.graded if g.eligible and g.concept_id == concept
            ]
            assert len(history) == prefix.estimates[concept].eligible_count
            rows.append(
                {
                    "event_id": grade.event_id,
                    "concept_id": concept,
                    "outcome": int(grade.is_correct),
                    "history": history,
                    "concept_smoothed": float(prefix.probabilities[concept]),
                    "oracle": oracle[grade.event_id],
                }
            )
    return rows, excluded


def at_edge(params) -> list[str]:
    values = params.as_dict()
    return sorted(k for k, grid in GRID.items() if values[k] in (grid[0], grid[-1]))


def metrics_for(rows: list[dict], excluded: int, column: str) -> dict:
    return prediction_metrics(
        [{"probability": r[column], "outcome": r["outcome"]} for r in rows], excluded
    )


def verdicts(metrics: dict) -> dict:
    """The protocol's rule: better on a metric only if it beats both baselines."""
    lower, higher = ("log_loss", "brier"), ("roc_auc", "pr_auc")
    out = {}
    for model in COMPETITORS:
        out[model] = {}
        for key in lower + higher:
            mine = metrics[model][key]
            others = [metrics[b][key] for b in BASELINES]
            if mine is None or None in others:
                out[model][key] = None
            elif key in lower:
                out[model][key] = all(mine < o for o in others)
            else:
                out[model][key] = all(mine > o for o in others)
    return out


def compute() -> dict:
    release = load_release(ROOT, "learngraph-full-v1")
    data, oracle = load_data()
    by_concept, global_probability = training(release, data)
    all_sequences = [s for concept in sorted(by_concept) for s in by_concept[concept]]
    shared, shared_ll, scored = fit(all_sequences)
    near = [p for p, ll in scored if ll >= shared_ll - NEAR_OPTIMAL_NATS]
    per_concept, concept_fits = {}, {}
    for concept in release.graph.order:
        sequences = by_concept.get(concept, [])
        if len(sequences) < MIN_CONCEPT_SEQUENCES:
            per_concept[concept] = shared
            concept_fits[concept] = {"sequences": len(sequences), "uses_shared_fit": True}
            continue
        params, ll, _ = fit(sequences)
        per_concept[concept] = params
        concept_fits[concept] = {
            "sequences": len(sequences),
            "responses": sum(map(len, sequences)),
            "uses_shared_fit": False,
            "fitted": params.as_dict(),
            "training_log_likelihood": ll,
            "at_grid_edge": at_edge(params),
        }
    outputs = {
        "fit": {
            "protocol": PROTOCOL,
            "training_sequences": len(all_sequences),
            "training_responses": sum(map(len, all_sequences)),
            "global_rate": float(global_probability),
            "grid": GRID,
            "grid_points": len(scored),
            "shared": {
                "fitted": shared.as_dict(),
                "training_log_likelihood": shared_ll,
                "at_grid_edge": at_edge(shared),
                "near_optimal_nats": NEAR_OPTIMAL_NATS,
                "near_optimal_points": len(near),
            },
            "per_concept": concept_fits,
            "min_concept_sequences": MIN_CONCEPT_SEQUENCES,
        }
    }
    for split in ("development", "test"):
        rows, excluded = rows_for(release, data, split, oracle)
        for r in rows:
            r["global_rate"] = float(global_probability)
            r["bkt_shared"] = next_probability(r["history"], shared)
            r["bkt_per_concept"] = next_probability(r["history"], per_concept[r["concept_id"]])
        metrics = {m: metrics_for(rows, excluded, m) for m in MODELS}
        result = {
            "split": split,
            "metrics": metrics,
            "better_than_both_baselines": verdicts(metrics),
            "rows": [
                {
                    "event_id": r["event_id"],
                    "concept_id": r["concept_id"],
                    "outcome": r["outcome"],
                    "prior_eligible_on_concept": len(r["history"]),
                    **{m: r[m] for m in MODELS},
                }
                for r in rows
            ],
        }
        if split == "test":
            spread = {"log_loss": [], "brier": [], "roc_auc": []}
            for params in near:
                m = prediction_metrics(
                    [
                        {
                            "probability": next_probability(r["history"], params),
                            "outcome": r["outcome"],
                        }
                        for r in rows
                    ],
                    excluded,
                )
                for key, values in spread.items():
                    values.append(m[key])
            result["sensitivity"] = {
                "description": "Shared BKT test metrics across every grid point within "
                f"{NEAR_OPTIMAL_NATS} nat of the best training log-likelihood. Descriptive only.",
                "points": len(near),
                **{key: {"min": min(v), "max": max(v)} for key, v in spread.items()},
            }
        outputs[split] = result
    return outputs


def fmt(value) -> str:
    return "—" if value is None else f"{value:.6f}"


NAMES = {
    "global_rate": "Global rate",
    "concept_smoothed": "Per-concept smoothing",
    "bkt_shared": "Shared BKT",
    "bkt_per_concept": "Per-concept BKT",
    "oracle": "Oracle (reference only)",
}


def report(outputs: dict, manifest: dict) -> str:
    fit_ = outputs["fit"]
    s = fit_["shared"]["fitted"]
    fallback = [c for c, f in fit_["per_concept"].items() if f["uses_shared_fit"]]
    lines = [
        "# BKT rerun on varied synthetic data — v1",
        "",
        "Protocol fixed before measurement: "
        "[bkt_varied_protocol.md](../../bkt_varied_protocol.md). "
        f"Measured at commit {manifest['source_commit'][:7]}"
        f"{' (dirty tree)' if manifest['source_dirty'] else ''}. Simulator output "
        "(varied-sim-v1), public, not blind.",
        "",
        f"Fitted on {fit_['training_responses']} training responses in "
        f"{fit_['training_sequences']} learner-concept sequences. Shared BKT, grid maximum "
        f"likelihood over {fit_['grid_points']} points: L0={s['p_init']}, T={s['p_learn']}, "
        f"G={s['p_guess']}, S={s['p_slip']}; training log-likelihood "
        f"{fit_['shared']['training_log_likelihood']:.6f}; at grid edge: "
        f"{', '.join(fit_['shared']['at_grid_edge']) or 'none'}. Per-concept BKT fitted "
        f"{12 - len(fallback)} concepts separately"
        + (f"; {', '.join(fallback)} used the shared fit." if fallback else ".")
        + f" Global rate {fit_['global_rate']:.6f}.",
        "",
    ]
    for split in ("test", "development"):
        result = outputs[split]
        n = result["metrics"]["global_rate"]["eligible_predictions"]
        lines += [
            f"## {split.capitalize()} ({n} predictions)",
            "",
            "| Model | Log loss | Brier | ROC AUC | Average precision |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        for model in MODELS:
            m = result["metrics"][model]
            lines.append(
                f"| {NAMES[model]} | {fmt(m['log_loss'])} | {fmt(m['brier'])} | "
                f"{fmt(m['roc_auc'])} | {fmt(m['pr_auc'])} |"
            )
        lines.append("")
        for model, verdict in result["better_than_both_baselines"].items():
            wins = [k for k, v in verdict.items() if v]
            lines.append(
                f"- {NAMES[model]} beats both baselines on: {', '.join(wins) or 'no metric'}."
            )
        lines.append("")
    sens = outputs["test"]["sensitivity"]
    lines += [
        "## Sensitivity (descriptive, shared BKT)",
        "",
        f"{sens['points']} grid points lie within {NEAR_OPTIMAL_NATS} nat of the best training "
        "log-likelihood. Across them, test log loss ranges "
        f"{fmt(sens['log_loss']['min'])}–{fmt(sens['log_loss']['max'])}, Brier "
        f"{fmt(sens['brier']['min'])}–{fmt(sens['brier']['max'])}, ROC AUC "
        f"{fmt(sens['roc_auc']['min'])}–{fmt(sens['roc_auc']['max'])}.",
        "",
        "The oracle row uses the simulator's true probabilities and is not a model. Per-row "
        "probabilities, per-concept fits, hashes and environment are in the adjacent JSON files. "
        "Results describe fit to this simulator only, not real learners, mastery or "
        "learning gains.",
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
