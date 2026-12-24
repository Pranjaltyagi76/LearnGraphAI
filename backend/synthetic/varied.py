"""Simulator `varied-sim-v1`, as fixed in evaluation/varied_data_protocol.md.

Pure functions over the release graph and catalog. Every number below is taken from the
protocol; changing one requires a new simulator version, data version and protocol.
"""

import hashlib
import math
import random
from uuid import NAMESPACE_URL, uuid5

SIMULATOR = "varied-sim-v1"
SEED = 20261224
SPLITS = (("train", 80), ("development", 30), ("test", 60))
SUFFIXES = (
    "diagnostic_01",
    "practice_01",
    "practice_02",
    "practice_03",
    "practice_04",
    "reassessment_01",
)
GAP_PROBABILITY = 0.30
GAP_PENALTY = (1.0, 2.5)
LEARNING_RATE = (0.05, 0.35)
OFFSET_SD = 0.5
PREREQUISITE_DRAG = 0.4
GUESS = 0.25
SLIP = 0.05
SCALE = 1.7


def learner_ids() -> list[tuple[str, str]]:
    return [
        (split, f"varied_{split}_{i:03}") for split, count in SPLITS for i in range(1, count + 1)
    ]


def stream(learner_id: str) -> random.Random:
    digest = hashlib.sha256(f"{SEED}:{learner_id}".encode()).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def location(difficulty: float) -> float:
    return 4 * (difficulty - 0.4)


def p_correct(skill: float, difficulty: float) -> float:
    return GUESS + (1 - GUESS - SLIP) / (1 + math.exp(-SCALE * (skill - location(difficulty))))


def simulate(learner_id: str, order: list[str], parents: dict[str, set[str]], activities: dict):
    """One learner's responses and the hidden truth behind them, in the fixed draw order."""
    rng = stream(learner_id)
    ability = rng.gauss(0, 1)
    rate = rng.uniform(*LEARNING_RATE)
    has_gap = rng.random() < GAP_PROBABILITY
    gap = order[rng.randrange(len(order))] if has_gap else None
    penalty = rng.uniform(*GAP_PENALTY) if has_gap else 0.0
    studied = rng.randint(3, len(order))
    offsets = {c: rng.gauss(0, OFFSET_SD) for c in order}

    skill = {}
    for c in order:
        drag = 0.0
        if parents[c]:
            drag = (
                PREREQUISITE_DRAG
                * sum(min(0.0, skill[p]) for p in sorted(parents[c]))
                / len(parents[c])
            )
        skill[c] = ability + offsets[c] - (penalty if c == gap else 0.0) + drag
    initial = dict(skill)

    responses = []
    for c in order[:studied]:
        for suffix in SUFFIXES[: rng.randint(2, 6)]:
            activity = activities[f"{c}_{suffix}"]
            before = skill[c]
            p = p_correct(before, activity["difficulty"])
            correct = rng.random() < p
            responses.append(
                {
                    "activity": activity,
                    "concept_id": c,
                    "correct": correct,
                    "p_correct": p,
                    "skill_before": before,
                }
            )
            skill[c] += rate / 2 if c == gap else rate
    truth = {
        "ability": ability,
        "learning_rate": rate,
        "gap_concept_id": gap,
        "gap_penalty": penalty,
        "concepts_studied": studied,
        "concept_offsets": offsets,
        "initial_skill": initial,
    }
    return responses, truth


def events(learner_id: str, responses: list[dict]) -> list[dict]:
    run = str(uuid5(NAMESPACE_URL, f"{learner_id}:run"))
    out = []
    for n, r in enumerate(responses, start=1):
        a = r["activity"]
        option = (
            a["correct_option"]
            if r["correct"]
            else next(o["id"] for o in a["options"] if o["id"] != a["correct_option"])
        )
        out.append(
            {
                "schema_version": 1,
                "kind": "response",
                "event_id": str(uuid5(NAMESPACE_URL, f"{learner_id}:{n}")),
                "sequence_number": n,
                "activity_id": a["id"],
                "activity_version": a["version"],
                "assessment_run_id": run,
                "occurred_at": f"2026-12-01T{n // 3600:02}:{n // 60 % 60:02}:{n % 60:02}.000Z",
                "time_spent_seconds": None,
                "hints_used": 0,
                "response": {"option_id": option},
            }
        )
    return out
