# BKT rerun on varied synthetic data — protocol (fixed before measurement)

Written and committed on 24 December 2026, before any model was fitted or scored on [varied synthetic data v1](varied_data_protocol.md). The test split is scored once with the method below. If a defect is found afterwards, the run is kept, the defect is documented, and a new versioned run is made; nothing is overwritten or re-tuned.

## Question

With far more varied training sequences than the [first BKT comparison](bkt_protocol.md) had, does standard BKT, fitted only on training, predict the next eligible response better than the training-only global rate and per-concept smoothing? A second question: does fitting BKT separately per concept, impossible on the old packet, help?

This is offline research. It does not change the production API, the analysis release, the frozen v1 contract or any existing result.

## Data

- [`varied-scenarios.v1.json`](varied-scenarios.v1.json), checked against [`varied-manifest.v1.json`](varied-manifest.v1.json) (scenario and truth hashes, release `learngraph-full-v1`).
- **Training:** 80 learners, 2,242 responses, 558 learner-concept sequences. This is the only data used to fit anything.
- **Development:** 30 learners, 861 responses. Reported as a sanity check, not used to choose or adjust anything.
- **Test:** 60 learners, 1,667 responses, scored once.
- [`varied-truth.v1.json`](varied-truth.v1.json) is read only for the oracle reference row below, never by a model.

## Prediction rows

Every eligible graded response in a development or test learner's replay is one row, in event order. Its history is the eligible responses on the same concept in the replay of only the earlier events (`events[:index]`), the same causal prefix the existing evaluators use. All responses in this data are eligible.

## Models

1. **Global rate:** training successes plus 2, over training responses plus 4: the frozen release's prediction prior, as in the existing evaluators.
2. **Per-concept smoothing:** the production replay's prefix probability for the concept (`prefix.probabilities[concept]`), unchanged.
3. **Shared BKT (primary):** the same model, grid, search order and tie rule as the first comparison, using `backend/research/bkt.py` unchanged. One parameter set is fitted on all 558 training sequences.
4. **Per-concept BKT (secondary):** the same grid and tie rule, fitted separately on each concept's training sequences. A concept with fewer than 10 training sequences uses the shared fit instead; the run records which concepts did.
5. **Oracle (reference only):** the simulator's true P(correct) for each row. It is not a competitor. It shows the best any model could do on this data.

## Metrics and decision rule

- Log loss, Brier score, ROC AUC and average precision from the existing `evaluation.metrics.prediction_metrics` function, for all five rows on development and test.
- On the test split, a BKT model is called better on a metric only if it beats **both** baselines on that metric. This is the same rule as the first comparison. No significance test or interval is claimed.
- **Sensitivity (descriptive, shared BKT):** every grid point within 1.0 nat of the best training log-likelihood. Report the count, and the minimum and maximum test log loss, Brier and ROC AUC across those points. It is not used to choose a model.
- Archived per run: fitted parameters (shared and per concept), training log-likelihoods, which fitted values sit at a grid edge, and per-row probabilities for every model.

## Bias and limits stated in advance

- The simulator has per-response learning, which BKT models and smoothing partly captures, and item difficulty, which none of these models uses. Its learning is gradual in logit space, not BKT's all-or-nothing switch. A BKT win shows fit to this simulator, not to real learners.
- The data is public, the simulator is known, and every split uses the same 72 questions. No blind, item-held-out or real-world claim is possible.
- Whatever the result, the production estimator is unchanged. Promoting any model would need a separate decision with its own evidence.

## Separation and reproduction

- Driver: `backend/scripts/evaluate_bkt_varied.py`, which imports `research.bkt` without changing it. It is not imported by the API and sits outside every folder the archived audits fingerprint.
- Output: a new folder `evaluation/results/phase7-bkt-varied-v1/` with a manifest of source, input and output hashes, written once from a clean tree and never overwritten. A `--check` mode reproduces it byte for byte, and CI runs it.
