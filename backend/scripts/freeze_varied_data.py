"""Write or check the varied synthetic response data v1 (evaluation/varied_data_protocol.md).

Runs only the declared simulator; no prediction model or production inference is invoked.
`--check` (the default) regenerates every file and requires identical bytes.
"""

import argparse
import hashlib
import json
from collections import Counter

from app.contracts import normalized_events
from app.release import load_release
from app.replay import replay
from evaluation.runner import EVENTS
from scripts.freeze_full_audit import ROOT
from synthetic.varied import SEED, SIMULATOR, SPLITS, events, learner_ids, simulate

VERSION = "varied-scenarios-v1"
RELEASE_ID = "learngraph-full-v1"
FILES = (
    "evaluation/varied-scenarios.v1.json",
    "evaluation/varied-truth.v1.json",
    "evaluation/varied-manifest.v1.json",
)


def encoded(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode()


def rounded(x: float) -> float:
    # Stored truth values are rounded so last-bit libm differences across platforms cannot
    # change the frozen bytes.
    return round(x, 10)


def build() -> dict[str, bytes]:
    release = load_release(ROOT, RELEASE_ID)
    order, parents, activities = release.graph.order, release.graph.parents, release.activities
    cases, truths, seen = [], [], set()
    for split, learner in learner_ids():
        responses, truth = simulate(learner, order, parents, activities)
        stream = events(learner, responses)
        studied = order[: truth["concepts_studied"]]
        for concept in studied:  # the first K in topological order is prerequisite-closed
            assert set(parents[concept]) <= set(studied), (learner, concept)
        state = replay(
            order, activities, [], normalized_events(EVENTS.validate_python(stream)), release.config
        )
        graded = state.graded
        assert len(graded) == len(responses) and all(g.eligible for g in graded), learner
        assert [bool(g.is_correct) for g in graded] == [r["correct"] for r in responses], learner
        ids = {e["event_id"] for e in stream}
        assert len(ids) == len(stream) and not ids & seen, learner
        seen |= ids
        cases.append(
            {
                "id": learner,
                "learner_id": learner,
                "scenario_group": learner,
                "split": split,
                "events": stream,
                "annotation": {"evaluation_group": "prediction_only"},
            }
        )
        truths.append(
            {
                "learner_id": learner,
                "split": split,
                "ability": rounded(truth["ability"]),
                "learning_rate": rounded(truth["learning_rate"]),
                "gap_concept_id": truth["gap_concept_id"],
                "gap_penalty": rounded(truth["gap_penalty"]),
                "concepts_studied": truth["concepts_studied"],
                "concept_offsets": {c: rounded(v) for c, v in truth["concept_offsets"].items()},
                "initial_skill": {c: rounded(v) for c, v in truth["initial_skill"].items()},
                "responses": [
                    {
                        "event_id": e["event_id"],
                        "concept_id": r["concept_id"],
                        "p_correct": rounded(r["p_correct"]),
                        "skill_before": rounded(r["skill_before"]),
                    }
                    for e, r in zip(stream, responses, strict=True)
                ],
            }
        )

    scenarios = {
        "scenario_version": VERSION,
        "simulator": SIMULATOR,
        "protocol": "evaluation/varied_data_protocol.md",
        "cases": cases,
        "label_provenance": (
            "Outcomes drawn from the declared simulator varied-sim-v1; no real learner, "
            "educator label or model output."
        ),
        "exposure": "Public at freeze; simulator and seed known. No blind or generalization claim.",
        "item_reuse": "The same 72 catalog questions appear in every split; no item holdout.",
    }
    truth = {
        "scenario_version": VERSION,
        "simulator": SIMULATOR,
        "use": "Oracle reference only; never a model input.",
        "learners": truths,
    }
    scenario_bytes, truth_bytes = encoded(scenarios), encoded(truth)

    split_stats = {}
    patterns, sequences = Counter(), 0
    for split, _ in SPLITS:
        rows = [
            r
            for c, t in zip(cases, truths, strict=True)
            if c["split"] == split
            for r in t["responses"]
        ]
        outcomes = [
            g
            for c in cases
            if c["split"] == split
            for g in replay(
                order,
                activities,
                [],
                normalized_events(EVENTS.validate_python(c["events"])),
                release.config,
            ).graded
        ]
        split_stats[split] = {
            "learners": sum(c["split"] == split for c in cases),
            "responses": len(rows),
            "correct": sum(bool(g.is_correct) for g in outcomes),
        }
    for c in cases:
        if c["split"] != "train":
            continue
        per_concept = {}
        state = replay(
            order,
            activities,
            [],
            normalized_events(EVENTS.validate_python(c["events"])),
            release.config,
        )
        for g in state.graded:
            per_concept.setdefault(g.concept_id, []).append("1" if g.is_correct else "0")
        for outcomes in per_concept.values():
            patterns["".join(outcomes)] += 1
            sequences += 1
    manifest = {
        "scenario_version": VERSION,
        "simulator": SIMULATOR,
        "seed": SEED,
        "protocol_sha256_lf": hashlib.sha256(
            (ROOT / "evaluation/varied_data_protocol.md").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest(),
        "release_id": RELEASE_ID,
        "release_manifest_sha256": hashlib.sha256(
            (ROOT / "contracts/releases/full-v1.json").read_bytes()
        ).hexdigest(),
        "scenarios_sha256": hashlib.sha256(scenario_bytes).hexdigest(),
        "truth_sha256": hashlib.sha256(truth_bytes).hexdigest(),
        "split_counts": {split: count for split, count in SPLITS},
        "descriptive": {
            "splits": split_stats,
            "train_concept_sequences": sequences,
            "train_distinct_outcome_patterns": len(patterns),
        },
        "fixes_after_generation": [],
        "model_outputs": "None; no prediction model has been run on this data.",
    }
    return dict(zip(FILES, (scenario_bytes, truth_bytes, encoded(manifest)), strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write files that do not exist yet")
    args = parser.parse_args()
    for name, data in build().items():
        path = ROOT / name
        if path.exists():
            if path.read_bytes() != data:
                raise SystemExit(f"Frozen data differs: {name}")
        elif args.write:
            path.write_bytes(data)
        else:
            raise SystemExit(f"Missing frozen data: {name}")
    print(f"{VERSION}: {', '.join(FILES)} match the declared simulator; no model was run.")


if __name__ == "__main__":
    main()
