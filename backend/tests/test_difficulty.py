"""Difficulty experiment follows evaluation/difficulty_protocol.md.

Hand-built inputs only; these tests never score the frozen test split.
"""

from math import log
from pathlib import Path

import pytest

from app.release import load_release
from experiments.logistic import exp, fit, predict, sigmoid, solve
from experiments.logistic import log as portable_log
from scripts.evaluate_difficulty import (
    EXTRAS,
    PENALTY,
    SENSITIVITY_PENALTIES,
    better,
    feature_rows,
    penalised,
    vector,
)
from synthetic.varied import events

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def release():
    return load_release(ROOT, "learngraph-full-v1")


def test_protocol_constants():
    assert PENALTY == 1.0 and SENSITIVITY_PENALTIES == (0.1, 10.0)
    assert EXTRAS["pfa"] == ("wins", "fails")
    assert EXTRAS["pfa_difficulty"] == ("wins", "fails", "difficulty")
    assert EXTRAS["pfa_difficulty_ability"] == ("wins", "fails", "difficulty", "other")


def test_solver_and_sigmoid():
    assert solve([[0.0, 2.0], [4.0, 1.0]], [4.0, 6.0]) == pytest.approx([1.0, 2.0])
    assert sigmoid(0) == 0.5 and sigmoid(-800) == pytest.approx(0) and sigmoid(800) == 1


def test_unpenalised_intercept_recovers_the_observed_rate():
    w, iterations = fit([[1.0]] * 4, [1, 1, 1, 0], [False], 1.0)
    assert w[0] == pytest.approx(log(3)) and iterations < 20
    assert predict(w, [1.0]) == pytest.approx(0.75)


def test_penalised_fit_is_a_stationary_point():
    rows = [[1.0, x] for x in (0.0, 1.0, 2.0, 3.0, 0.5, 2.5)]
    y = [0, 0, 1, 1, 1, 0]
    w, _ = fit(rows, y, [False, True], 2.0)
    gradient = [
        sum((t - predict(w, x)) * x[j] for x, t in zip(rows, y, strict=True))
        - (2.0 * w[j] if j else 0)
        for j in range(2)
    ]
    assert gradient == pytest.approx([0, 0], abs=1e-9)


def test_features_use_only_earlier_responses(release):
    answers = [
        ("function_calls_diagnostic_01", True),
        ("function_calls_practice_01", False),
        ("base_cases_diagnostic_01", False),
        ("function_calls_practice_02", True),
    ]
    responses = [{"activity": release.activities[a], "correct": c} for a, c in answers]
    rows = feature_rows(release, {"events": events("x", responses)})
    f = [r["features"] for r in rows]
    assert [(x["wins"], x["fails"]) for x in f] == [(0, 0), (1, 0), (0, 0), (1, 1)]
    assert [x["difficulty"] for x in f] == [release.activities[a]["difficulty"] for a, _ in answers]
    # other = logit((other correct + 1) / (other responses + 2))
    assert f[0]["other"] == 0
    assert f[2]["other"] == pytest.approx(log((1 + 1) / (2 + 2) / (1 - (1 + 1) / (2 + 2))))
    assert f[3]["other"] == pytest.approx(log((0 + 1) / (1 + 2) / (1 - (0 + 1) / (1 + 2))))


def test_vector_layout_and_penalties(release):
    order = list(release.graph.order)
    row = {
        "concept_id": order[2],
        "features": {"wins": 2.0, "fails": 1.0, "difficulty": 0.4, "other": 0.3},
    }
    x = vector(order, row, "pfa_difficulty")
    assert x[:12] == [1.0 if i == 2 else 0.0 for i in range(12)] and x[12:] == [2.0, 1.0, 0.4]
    assert penalised(order, "pfa") == [False] * 12 + [True, True]


def test_better_requires_beating_every_comparator():
    m = {
        "global_rate": {"log_loss": 0.6, "brier": 0.2, "roc_auc": 0.5, "pr_auc": 0.6},
        "concept_smoothed": {"log_loss": 0.5, "brier": 0.21, "roc_auc": 0.6, "pr_auc": 0.7},
        "bkt_shared": {"log_loss": 0.45, "brier": 0.19, "roc_auc": 0.62, "pr_auc": 0.7},
        "x": {"log_loss": 0.45, "brier": 0.18, "roc_auc": 0.7, "pr_auc": None},
    }
    assert better(m, "x", ("global_rate", "concept_smoothed", "bkt_shared")) == {
        "log_loss": False,
        "brier": True,
        "roc_auc": True,
        "pr_auc": None,
    }


def test_portable_exp_and_log_are_correctly_rounded():
    # Values chosen to be platform-independent: Python's float repr of the exact results.
    assert exp(0.0) == 1.0 and portable_log(1.0) == 0.0
    assert exp(1.0) == 2.718281828459045 and portable_log(2.0) == 0.6931471805599453
    assert exp(-745.0) > 0 and portable_log(1e-300) == -690.7755278982137
