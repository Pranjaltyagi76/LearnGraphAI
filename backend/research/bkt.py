"""Standard four-parameter Bayesian Knowledge Tracing (no forgetting), pure Python.

Offline research code for evaluation/bkt_protocol.md. Not imported by the API.
"""

from dataclasses import dataclass
from math import fsum, inf, log

# Fixed grid from the protocol. Integer steps avoid accumulated float error.
L0_GRID = tuple(round(0.05 * i, 2) for i in range(1, 20))
T_GRID = tuple(round(0.05 * i, 2) for i in range(0, 11))
G_GRID = tuple(round(0.05 * i, 2) for i in range(0, 7))
S_GRID = tuple(round(0.05 * i, 2) for i in range(0, 7))
TIE_TOLERANCE = 1e-9


@dataclass(frozen=True)
class Params:
    p_init: float
    p_learn: float
    p_guess: float
    p_slip: float

    def as_dict(self) -> dict:
        return {
            "p_init": self.p_init,
            "p_learn": self.p_learn,
            "p_guess": self.p_guess,
            "p_slip": self.p_slip,
        }


def predict_correct(known: float, params: Params) -> float:
    return known * (1 - params.p_slip) + (1 - known) * params.p_guess


def update(known: float, correct: bool, params: Params) -> float:
    """Posterior after one observation, then the learning transition."""
    if correct:
        hit = known * (1 - params.p_slip)
        total = hit + (1 - known) * params.p_guess
    else:
        hit = known * params.p_slip
        total = hit + (1 - known) * (1 - params.p_guess)
    posterior = hit / total if total > 0 else known
    return posterior + (1 - posterior) * params.p_learn


def predictions(history: list[bool], params: Params) -> list[float]:
    """P(correct) before each observation in `history`, then one more for the next item."""
    known, out = params.p_init, []
    for correct in history:
        out.append(predict_correct(known, params))
        known = update(known, correct, params)
    out.append(predict_correct(known, params))
    return out


def next_probability(history: list[bool], params: Params) -> float:
    """P(correct) for the next opportunity, given only earlier eligible outcomes."""
    return predictions(history, params)[-1]


def log_likelihood(sequences: list[list[bool]], params: Params) -> float:
    terms = []
    for sequence in sequences:
        for probability, correct in zip(predictions(sequence, params), sequence, strict=False):
            p = probability if correct else 1 - probability
            if p <= 0:
                return -inf
            terms.append(log(p))
    return fsum(terms)


def grid():
    for p_init in L0_GRID:
        for p_learn in T_GRID:
            for p_guess in G_GRID:
                for p_slip in S_GRID:
                    yield Params(p_init, p_learn, p_guess, p_slip)


def fit(sequences: list[list[bool]]) -> tuple[Params, float, list[tuple[Params, float]]]:
    """Grid maximum likelihood; the first maximum in grid order wins ties.

    Returns the fitted parameters, their log-likelihood and every grid point with its
    log-likelihood (for the protocol's sensitivity analysis).
    """
    best, best_ll, scored = None, -inf, []
    for params in grid():
        ll = log_likelihood(sequences, params)
        scored.append((params, ll))
        if best is None or ll > best_ll + TIE_TOLERANCE:
            best, best_ll = params, ll
    return best, best_ll, scored
