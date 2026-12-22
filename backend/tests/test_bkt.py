"""Offline BKT research model (evaluation/bkt_protocol.md); no network, no test-split scoring."""

from math import isclose

import pytest

from research.bkt import (
    G_GRID,
    L0_GRID,
    S_GRID,
    T_GRID,
    Params,
    fit,
    log_likelihood,
    next_probability,
    predictions,
    update,
)

P = Params(p_init=0.5, p_learn=0.1, p_guess=0.2, p_slip=0.1)


def test_grid_matches_the_protocol():
    assert L0_GRID == tuple(round(0.05 * i, 2) for i in range(1, 20))
    assert (len(L0_GRID), len(T_GRID), len(G_GRID), len(S_GRID)) == (19, 11, 7, 7)
    assert T_GRID[0] == G_GRID[0] == S_GRID[0] == 0.0
    assert (L0_GRID[-1], T_GRID[-1], G_GRID[-1], S_GRID[-1]) == (0.95, 0.5, 0.3, 0.3)


def test_first_prediction_and_update_match_hand_calculation():
    assert isclose(next_probability([], P), 0.5 * 0.9 + 0.5 * 0.2)
    # Correct: posterior 0.45 / 0.55, then learning transition 0.1.
    known = update(0.5, True, P)
    assert isclose(known, 0.45 / 0.55 + (1 - 0.45 / 0.55) * 0.1)
    assert isclose(next_probability([True], P), known * 0.9 + (1 - known) * 0.2)
    # Incorrect: posterior 0.05 / (0.05 + 0.4).
    assert isclose(update(0.5, False, P), 0.05 / 0.45 + (1 - 0.05 / 0.45) * 0.1)


def test_predictions_use_only_earlier_outcomes():
    history = [True, False, True]
    full = predictions(history, P)
    assert len(full) == len(history) + 1
    for i in range(len(history) + 1):
        assert isclose(full[i], next_probability(history[:i], P))
    # Changing a later outcome never changes an earlier prediction.
    assert predictions([True, True, True], P)[:2] == predictions([True, True, False], P)[:2]


def test_correct_answers_raise_and_errors_lower_the_next_prediction():
    assert next_probability([True], P) > next_probability([], P) > next_probability([False], P)


def test_log_likelihood_sums_per_response_probabilities():
    expected = 0.0
    from math import log

    for p, y in zip(predictions([True, False], P), [True, False], strict=False):
        expected += log(p if y else 1 - p)
    assert isclose(log_likelihood([[True, False]], P), expected)


def test_fit_returns_a_grid_maximum_and_keeps_the_first_tie():
    sequences = [[True, False, True, True]] * 3 + [[False, False, True]]
    best, best_ll, scored = fit(sequences)
    assert len(scored) == 19 * 11 * 7 * 7
    assert best_ll == pytest.approx(max(ll for _, ll in scored))
    assert isclose(log_likelihood(sequences, best), best_ll)
    # With no data every point ties at zero, so the first grid point is kept.
    first, ll, _ = fit([])
    assert ll == 0 and first == Params(0.05, 0.0, 0.0, 0.0)


def test_research_code_is_not_imported_by_the_api():
    from pathlib import Path

    app = Path(__file__).resolve().parents[1] / "app"
    assert not any("research" in p.read_text(encoding="utf-8") for p in app.glob("*.py"))
