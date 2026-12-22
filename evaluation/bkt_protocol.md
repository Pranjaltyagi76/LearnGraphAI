# Offline BKT comparison — protocol (fixed before measurement)

Written and committed on 22 December 2026, before any BKT parameter was fitted or any BKT prediction was scored. The test split is scored once with the method below. If a defect is found afterwards, the run is kept, the defect is documented, and a new versioned run is made; nothing is overwritten or re-tuned.

## Question

Does standard Bayesian Knowledge Tracing (BKT), fitted only on the frozen training split, predict the next eligible response better than the two frozen baselines of [`phase5-full-v1`](results/phase5-full-v1/report.md): the training-only global rate and per-concept smoothing?

This is an offline research comparison. It does not change the production API, the analysis release, the frozen v1 contract or any existing result.

## Data

- The frozen full-track packet: [`full-scenarios.v1.json`](full-scenarios.v1.json) with [`full-manifest.v1.json`](full-manifest.v1.json), release `learngraph-full-v1`. Hashes are checked as in the existing evaluator.
- **Training** (12 learner cases) is the only data used to fit parameters.
- **Development** (12 cases, 36 predictions) is reported as a sanity check. It is not used to choose or adjust anything.
- **Test** (24 cases, 659 predictions) is scored once.
- The prediction rows are exactly the rows of the frozen `phase5-full-v1` development and test outputs, matched by `event_id` in the same order. The global-rate and per-concept-smoothing probabilities are copied from those frozen rows unchanged. The run fails if the replayed event order differs.

Recorded before fitting: the training split has 48 eligible responses, in 12 learner-concept sequences, one per concept, and every sequence is the same outcome pattern (correct, incorrect, correct, correct). The model is therefore weakly identified; the sensitivity analysis below exists for that reason.

## Model

Standard four-parameter BKT with no forgetting, one parameter set shared by all twelve concepts.

- `p_init` (L0): probability the skill is known before the first opportunity.
- `p_learn` (T): probability of moving from unknown to known after an opportunity.
- `p_guess` (G): probability of a correct response when unknown.
- `p_slip` (S): probability of an incorrect response when known.

An opportunity is an **eligible** graded response for a concept, in the learner's event order, exactly as the frozen replay grades it. Ineligible events (retries, repeated items, lessons) are not opportunities. For each predicted row, the history is the eligible responses on the same concept in the replay of only the earlier events (`events[:index]`), the same causal prefix the frozen baselines use.

With `P(L)` starting at L0, each prediction is `P(correct) = P(L)(1 − S) + (1 − P(L))G`. After observing an outcome:

- correct: `P(L | obs) = P(L)(1 − S) / (P(L)(1 − S) + (1 − P(L))G)`
- incorrect: `P(L | obs) = P(L)S / (P(L)S + (1 − P(L))(1 − G))`
- then `P(L) = P(L | obs) + (1 − P(L | obs))T`

Per-concept parameters are not fitted: each concept has one training sequence of four responses, which cannot identify four parameters.

## Fitting

Maximum likelihood over a fixed grid, using the training sequences only:

| Parameter | Grid |
| --- | --- |
| L0 | 0.05, 0.10, …, 0.95 (19 values) |
| T | 0.00, 0.05, …, 0.50 (11 values) |
| G | 0.00, 0.05, …, 0.30 (7 values) |
| S | 0.00, 0.05, …, 0.30 (7 values) |

Guess and slip are capped at 0.30 so that "unknown" cannot mean "usually correct". The grid is searched in the order L0, T, G, S, each ascending; a later point replaces the current best only if its training log-likelihood is higher by more than 1e-9, so the first maximum in that order is kept. A point whose training likelihood is zero has log-likelihood −∞.

## Metrics and reporting

- Log loss, Brier score, ROC AUC and average precision, computed by the existing `evaluation.metrics.prediction_metrics` function (log-loss clipping 1e-15), for all three models on development and test.
- **Primary result:** the fitted shared BKT on the test split, compared with both frozen baselines. BKT is called better on a metric only if it beats both baselines on that metric; no significance test or interval is claimed for this small synthetic sample.
- **Sensitivity (descriptive):** every grid point whose training log-likelihood is within 1.0 nat of the maximum. Report how many there are and the minimum and maximum test log loss, Brier and ROC AUC across them. This shows how much the test result depends on a fit the training data cannot pin down. It is not used to choose a model.
- The fitted parameters, the training log-likelihood and per-row BKT probabilities are archived.

## Limits stated in advance

The data are synthetic, public and authored with the existing implementation known; items recur across learner groups. Sequences are short (mostly three test opportunities per learner and concept), so BKT's learning dynamics have little room to matter. Whatever the result, it is a check of assumptions on this packet, not evidence about real learners, mastery or learning gains.

## Separation and reproduction

- Model code: `backend/research/bkt.py`; driver: `backend/scripts/evaluate_bkt.py`. Neither is imported by the API, and `research/` is excluded from the API deployment. Neither file is pinned by the existing audits, so those audits are unaffected.
- Output: a new folder `evaluation/results/phase7-bkt-v1/` with a manifest of source, input and output hashes, written once and never overwritten. A `--check` mode reproduces it byte for byte.
