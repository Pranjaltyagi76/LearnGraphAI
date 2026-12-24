"""BKT rerun driver follows evaluation/bkt_varied_protocol.md.

These tests use hand-built learners only; they never score the frozen test split.
"""

from fractions import Fraction
from pathlib import Path

import pytest

from app.release import load_release
from research.bkt import Params
from scripts.evaluate_bkt_varied import (
    MIN_CONCEPT_SEQUENCES,
    MODELS,
    at_edge,
    load_data,
    rows_for,
    training,
    verdicts,
)
from synthetic.varied import events

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def release():
    return load_release(ROOT, "learngraph-full-v1")


def learner(release, learner_id, split, answers):
    responses = [
        {"activity": release.activities[activity], "correct": correct}
        for activity, correct in answers
    ]
    return {"learner_id": learner_id, "split": split, "events": events(learner_id, responses)}


def test_protocol_constants():
    assert MIN_CONCEPT_SEQUENCES == 10
    assert MODELS == ("global_rate", "concept_smoothed", "bkt_shared", "bkt_per_concept", "oracle")


def test_beats_both_baselines_rule():
    base = {"log_loss": 0.5, "brier": 0.2, "roc_auc": 0.7, "pr_auc": 0.8}
    metrics = {
        "global_rate": base,
        "concept_smoothed": {**base, "log_loss": 0.4, "roc_auc": 0.9},
        "bkt_shared": {"log_loss": 0.45, "brier": 0.1, "roc_auc": 0.95, "pr_auc": None},
        "bkt_per_concept": {"log_loss": 0.3, "brier": 0.2, "roc_auc": 0.8, "pr_auc": 0.9},
    }
    v = verdicts(metrics)
    # Beating only one baseline is not enough; ties are not wins; undefined stays undefined.
    assert v["bkt_shared"] == {"log_loss": False, "brier": True, "roc_auc": True, "pr_auc": None}
    assert v["bkt_per_concept"] == {
        "log_loss": True,
        "brier": False,
        "roc_auc": False,
        "pr_auc": True,
    }


def test_grid_edges():
    assert at_edge(Params(0.05, 0.25, 0.3, 0.1)) == ["p_guess", "p_init"]
    assert at_edge(Params(0.5, 0.25, 0.1, 0.1)) == []


def test_training_uses_only_train_and_the_release_prior(release):
    data = {
        "cases": [
            learner(
                release,
                "t1",
                "train",
                [("base_cases_diagnostic_01", True), ("base_cases_practice_01", False)],
            ),
            learner(release, "d1", "development", [("base_cases_diagnostic_01", False)]),
        ]
    }
    by_concept, rate = training(release, data)
    assert by_concept == {"base_cases": [[True, False]]}
    assert rate == Fraction(1 + 2, 2 + 4)


def test_rows_use_only_earlier_same_concept_outcomes(release):
    case = learner(
        release,
        "x1",
        "test",
        [
            ("function_calls_diagnostic_01", False),
            ("base_cases_diagnostic_01", True),
            ("function_calls_practice_01", True),
            ("function_calls_practice_02", False),
        ],
    )
    oracle = {e["event_id"]: 0.5 for e in case["events"]}
    rows, excluded = rows_for(release, {"cases": [case]}, "test", oracle)
    assert excluded == 0
    assert [r["history"] for r in rows] == [[], [], [False], [False, True]]
    assert [r["outcome"] for r in rows] == [0, 1, 1, 0]
    assert all(0 < r["concept_smoothed"] < 1 for r in rows)


def test_frozen_inputs_are_hash_checked():
    data, oracle = load_data()
    assert len(data["cases"]) == 170
    assert len(oracle) == sum(len(c["events"]) for c in data["cases"])
