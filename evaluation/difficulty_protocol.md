# Difficulty-aware prediction on varied synthetic data — protocol (fixed before measurement)

Written and committed on 24 December 2026, before any model below was fitted or scored. The test split is scored once with the method below. If a defect is found afterwards, the run is kept, the defect is documented, and a new versioned run is made; nothing is overwritten or re-tuned.

## Question

The [BKT rerun](results/phase7-bkt-varied-v1/report.md) left most of the gap to the simulator's true probabilities unexplained, and none of its models used item difficulty or a learner's performance on other concepts. Two questions:

1. **Difficulty:** does adding each question's catalog difficulty to a logistic knowledge-tracing model improve prediction?
2. **Overall:** does a difficulty-aware model beat the global rate, per-concept smoothing **and** shared BKT?

This is offline research. It does not change the production API, the analysis release, the frozen v1 contract or any existing result.

## Data and rows

- [Varied synthetic data v1](varied_data_protocol.md), checked against its manifest. Training (80 learners) is the only data used to fit; development (30) is a sanity check; test (60) is scored once.
- Prediction rows are exactly the rows of the archived [`phase7-bkt-varied-v1`](results/phase7-bkt-varied-v1/report.md) development and test outputs, matched by `event_id` in the same order. The global-rate, per-concept-smoothing, shared-BKT and oracle probabilities are copied from those rows unchanged. The run fails if the replay disagrees on any row's outcome, concept or history length.
- Training rows are every eligible training response, predicted from its own causal prefix.

## Features

Each row is predicted from the replay of only the earlier events (`events[:index]`), the same causal prefix as every other evaluator here:

- `concept`: one indicator per concept (12).
- `wins`, `fails`: earlier eligible correct and incorrect responses on the same concept.
- `difficulty`: the question's catalog difficulty (0.20–0.60), known before the response.
- `other`: logit of (earlier correct on other concepts + 1) / (earlier responses on other concepts + 2), a proxy for ability across concepts.

## Models

All three are logistic regressions, P(correct) = σ(w · x):

- **PFA:** concept indicators, `wins`, `fails` (Performance Factors Analysis).
- **PFA + difficulty:** PFA plus `difficulty`.
- **PFA + difficulty + ability:** PFA plus `difficulty` plus `other`.

## Fitting

- Maximum likelihood with a fixed L2 penalty λ = 1.0 on every weight except the concept indicators, which act as intercepts. The penalty is ½λ‖w‖².
- Newton's method from all-zero weights, solved by Gaussian elimination with partial pivoting, in plain Python. It stops when the largest weight change is below 1e-10, or after 100 iterations. The run records the iteration count and fails if it does not converge.
- No feature scaling, selection or interaction terms. λ is not tuned.

## Metrics and decision rules

- Log loss, Brier score, ROC AUC and average precision from `evaluation.metrics.prediction_metrics`, for every model on development and test.
- **Question 1:** difficulty helps if *PFA + difficulty* has lower test log loss **and** lower test Brier than *PFA*.
- **Question 2:** a difficulty-aware model is called better on a metric only if it beats the global rate, per-concept smoothing and shared BKT on that metric.
- No significance test or interval is claimed.
- **Sensitivity (descriptive):** refit both difficulty-aware models with λ = 0.1 and λ = 10, and report their test log loss and Brier. Not used to choose anything.
- Archived: fitted weights, iteration counts, and per-row probabilities for every model.

## Bias and limits stated in advance

- **The simulator uses catalog difficulty directly** (item location 4 × (difficulty − 0.4)), and its learners have an ability that applies across concepts. These models are built to use exactly that structure, so they are expected to gain. A gain here shows they can recover structure the simulator puts in, not that authored difficulty is accurate for real learners. On real data, authored difficulty could be miscalibrated or wrong.
- The data is public, the simulator and seed are known, and every split uses the same 72 questions. No blind, item-held-out or real-world claim is possible.
- Whatever the result, the production estimator is unchanged. Promoting any model would need a separate decision with real evidence.

## Separation and reproduction

- Model code: `backend/experiments/logistic.py`; driver: `backend/scripts/evaluate_difficulty.py`. Neither is imported by the API, both sit outside every folder the archived audits fingerprint, and `experiments/` is excluded from the API deployment. No dependency is added.
- Output: a new folder `evaluation/results/phase7-difficulty-v1/` with a manifest of source, input and output hashes, written once from a clean tree and never overwritten. A `--check` mode reproduces it byte for byte, and CI runs it.

## Amendment 1 — 24 December 2026, after v1 and before v2

**Defect.** Run [`phase7-difficulty-v1`](results/phase7-difficulty-v1/report.md) was measured once on Windows from clean commit `29e689f`, and it reproduces byte for byte there. It did not reproduce on Linux CI. Python's `math.exp` and `math.log` call the platform's maths library, which is not correctly rounded everywhere. On the logits of v1's own test predictions, Windows differed from the correctly rounded `exp` for 6 of 1,591 arguments, and from the correctly rounded `log` for 4. Newton's method carries such last-bit differences into the stored weights and per-row probabilities, so the archived bytes are platform-dependent.

**Change.** The method, features, data, penalty, stopping rule, decision rules and sensitivity are unchanged. Only `exp` (inside the sigmoid) and `log` (the other-concept feature) are now computed in Python's `decimal` arithmetic at 40 significant digits and rounded to the nearest float. Decimal arithmetic is specified exactly, so the result is the same on every platform. Aggregate metrics still come from `evaluation.metrics`, unchanged.

**Record.** v1 stays archived, unedited, as measured; because the model code changed, its `--check` no longer applies, and CI checks v2 instead. v2 is written once to `evaluation/results/phase7-difficulty-v2/` from a clean commit. This scores the test split a second time with an identical method; no setting is changed, and any difference from v1 is reported.
