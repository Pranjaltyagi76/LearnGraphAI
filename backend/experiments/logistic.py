"""L2-penalised logistic regression by Newton's method, in plain Python.

Offline research code for evaluation/difficulty_protocol.md. Not imported by the API.
"""

from decimal import Context, Decimal
from math import fsum

TOLERANCE = 1e-10
MAX_ITERATIONS = 100
# math.exp and math.log are not correctly rounded on every platform, so their last bit can
# differ between Windows and Linux. Decimal arithmetic is specified exactly, so these give the
# same float everywhere (protocol amendment 1).
_CONTEXT = Context(prec=40)


def exp(x: float) -> float:
    return float(_CONTEXT.exp(Decimal(x)))


def log(x: float) -> float:
    return float(_CONTEXT.ln(Decimal(x)))


def sigmoid(z: float) -> float:
    if z >= 0:
        return 1 / (1 + exp(-z))
    e = exp(z)
    return e / (1 + e)


def dot(w: list[float], x: list[float]) -> float:
    return fsum(a * b for a, b in zip(w, x, strict=True))


def solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting; inputs are not modified."""
    n = len(vector)
    a = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-300:
            raise ValueError("Singular system")
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(col + 1, n):
            factor = a[r][col] / a[col][col]
            if factor:
                for c in range(col, n + 1):
                    a[r][c] -= factor * a[col][c]
    out = [0.0] * n
    for r in range(n - 1, -1, -1):
        out[r] = (a[r][n] - fsum(a[r][c] * out[c] for c in range(r + 1, n))) / a[r][r]
    return out


def fit(
    rows: list[list[float]], outcomes: list[int], penalised: list[bool], penalty: float
) -> tuple[list[float], int]:
    """Maximise sum log-likelihood - penalty/2 * sum(w_j^2 for penalised j).

    Returns the weights and the number of Newton iterations. Raises if it does not converge.
    """
    k = len(penalised)
    w = [0.0] * k
    for iteration in range(1, MAX_ITERATIONS + 1):
        gradient = [-penalty * w[j] if penalised[j] else 0.0 for j in range(k)]
        hessian = [
            [penalty if (i == j and penalised[i]) else 0.0 for j in range(k)] for i in range(k)
        ]
        for x, y in zip(rows, outcomes, strict=True):
            p = sigmoid(dot(w, x))
            residual, weight = y - p, p * (1 - p)
            for i in range(k):
                if x[i]:
                    gradient[i] += residual * x[i]
                    xi = weight * x[i]
                    for j in range(k):
                        if x[j]:
                            hessian[i][j] += xi * x[j]
        step = solve(hessian, gradient)
        w = [a + b for a, b in zip(w, step, strict=True)]
        if max(abs(s) for s in step) < TOLERANCE:
            return w, iteration
    raise ValueError("Newton's method did not converge")


def predict(w: list[float], x: list[float]) -> float:
    return sigmoid(dot(w, x))
