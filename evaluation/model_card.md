# Baseline v1 model card

**Measured:** 20 November 2026. **Status:** the deterministic baseline is now active in the verified Phase 3 public API/browser loop; the full curriculum and release audit remain later gates. [Measured report](results/phase2-v2/report.md), [per-case final audit](results/phase2-v2/test.json), [run manifest](results/phase2-v2/manifest.json).

## Intended use and policy

This synthetic demonstration summarizes observed correctness, proposes evidence-supported target/upstream gaps, and offers bounded practice or assessment. It is not validated mastery, causal explanation, student placement, or evidence of improved learning. No real student data is used.

`baseline-v1` uses `(successes+2)/(eligible+4)`. Only the first distinct primary-concept response with known zero hints counts. Unknown/hinted first responses consume the slot; retries cannot rescue it. Lessons and contextual tags add zero observations. Unassessed public estimates are null. Support requires three observations; weakness is strictly below 0.45 and prerequisite readiness is at least 0.65. These frozen initial policies were not fitted to this audit.

Diagnosis considers the focus and ancestors within three edges, requires supported weakness and at least two recent failures, then ranks exact rational weakness, distance, evidence strength and recurrence. It abstains on missing/mixed evidence. Scores are not confidence or causality probabilities. Plans enforce freshness, topology, actual direct-parent readiness and distinct reassessment. A lesson or planned practice never manufactures readiness. Fresh same-run practice after a failure/diagnostic anchor is a workflow predicate, not verified adherence or another correctness-evidence exclusion.

## Data and execution

The unchanged packet has four training, eight development and twelve public final-audit learners, disjoint by learner/scenario group. Items and broad families recur across splits. Annotations are hand-authored assumptions made before the engine existed, kept separate from inference. Public cases were exposed during review: no blind, unseen-family or item-held-out claim is made. Four fixture variants test ties, depth/multiple paths, a graph shortcut and secondary tags. Cloned fixture questions are not a reviewed expanded curriculum or a quality dataset.

The global rate uses only 23 eligible training responses (13 correct), yielding `(13+2)/(23+4)=5/9`. Each test learner starts from the prior; predictions use only their preceding prefix. The final measured implementation is committed as `fc71e487c0e1261928dbe1217a32263f36c255b9`. The v2 manifest honestly records a dirty delivery tree (pending documentation and prior measurement files); every measured implementation file matches that commit after LF normalization. Initial [v1](results/phase2-v1/manifest.json) was measured on a clean tree; v2 repeats the exposed audit after a Windows CLI JSON-output correction, with unchanged policy and metrics. It is regression evidence, not a new independent trial. The manifest records source/input/output hashes, environment, split exposure, comparator seed and command. No new dependency or paid service was added. There was no output-guided final-audit tuning. Development tests corrected implementation defects, including seed-anchored failed-practice handling, before that run.

## Final-audit measurements

| Prediction baseline | Eligible / correct / incorrect | Log loss | Brier | ROC AUC | Average precision |
| --- | --- | ---: | ---: | ---: | ---: |
| Training-only global rate | 50 / 30 / 20 | 0.677044 | 0.241975 | 0.500000 | 0.600000 |
| Prefix concept smoothing | 50 / 30 / 20 | 0.640114 | 0.223396 | 0.695833 | 0.739374 |

Thirteen events are excluded: four unknown-hint first responses, seven hinted first responses, one retry and one lesson. No prediction sees its own outcome. PR AUC means tie-grouped stepwise average precision; log-loss clipping is metric-only at `1e-15`.

Both diagnosis methods have Precision/Recall@1/@3 and MRR of 1.0 on **two labeled-gap cases only**. Both answer 2/12 cases (coverage 0.166667), with no false diagnosis on four no-gap controls. Four missing-evidence and two no-trigger controls remain separate. Precision divides by returned candidates; labeled-case abstention contributes zero. The methods tie; these counts cannot establish diagnosis superiority or general accuracy.

Each recommendation comparator emits 25 items across twelve plans: 25/25 catalog-valid items, 12/12 plans with correct prerequisite ordering/readiness/locks, 3/3 distinct unseen reassessment items, zero repeated questions, and honest exhaustion on 4/4 explicitly annotated controls. Labeled gap coverage is 2/2; mean authored difficulty fit is 0.807905. All twelve plans pass independent invariants for each comparator. Locked steps count as valid; this does not mean every item is currently executable or any learner completed the plan.

Comparators share targets, stages and hard safety constraints. Lowest-estimate changes available-concept priority; random uses fixed per-learner seeds among available concepts/stages. Their aggregate metrics tie in this small two-concept chain. Four annotated controls are the exhaustion denominator; additional naturally exhausted cases remain visible. Both measured splits have zero retained expected-state/invariant failures. Development results are reported separately.

## Limits and next validation

The quality audit covers only twelve questions/two lessons across two of twelve concepts. The separate full-v1 product catalog now has 72 questions/12 lessons, but engineering coverage and accessibility checks do not expand these quality-audit denominators. Browser persistence, bounded HTTP admission/shared quotas and the deployed loop are now verified in Phase 3; full quota/outage/restore drills remain Phase 5. Fixture graph/tag checks are not full-catalog educational evidence. The completed-cycle helper describes observed synthetic workflow, including hinted attempts, without claiming correctness evidence or learning. The sample does not justify uncertainty intervals or probability calibration.

Re-running this public audit is regression verification. Output-guided tuning requires a new independent versioned audit and exposure disclosure. Future full-catalog evaluation needs competing gaps, varied dependency assumptions and noise; educational benefit needs a separate appropriate real-world study. BKT, DKT, LLMs and paid services are unnecessary for this baseline.

## Phase 3 activation record

The [source-pinned Phase 3 regression](results/phase3-regression-v1/manifest.json) reproduces the same policy and exposed audit metrics with the new API modules. The original measurements above remain historical; that historical source used `python -m scripts.evaluate --check ../evaluation/results/phase3-regression-v1`. The actual summary is included in the published immutable package and served through GET /api/v1/analytics/evaluation.

[Live browser proof](../context/evidence/phase3_live.json) verifies Mira's two fresh practices and distinct reassessment: seed evidence 0/3 correct becomes current evidence 3/6, with smoothed estimate 0.5/developing and exhausted fresh questions. Refresh/local reset and a separate fresh browser pass. These observations demonstrate deployed behavior, not new model-quality evidence, verified student adherence or a learning effect. All earlier sample/exposure/calibration limits remain applicable.

## Phase 4 scope and regression

The [current-source Phase 4 regression](results/phase4-regression-v1/manifest.json) reproduces the unchanged exposed two-concept metrics with the release-registry/API changes. Verify with `python -m scripts.evaluate --check ../evaluation/results/phase4-regression-v1`. Its manifest records a dirty delivery tree and explicit normalized source hashes; this is another exposed replay, not a new independent trial. The graph and baseline policy are unchanged.

The new full product release is separately versioned and has four expanded synthetic seeds. [Content checks](../context/evidence/phase4_content.json) and twelve complete workflow fixtures establish structural/functional feasibility only. Full-v1 publishes no incompatible evaluation summary: the active `/api/v1/analytics/evaluation` route returns `404 evaluation_not_published`. The immutable reviewed package still contains its original Phase 3 summary; all original measurements above retain their two-concept scope. Independent full-track quality validation remains open.

## Phase 5 full-track audit — 21 November 2026

[Report](results/phase5-full-v1/report.md), [frozen input manifest](full-manifest.v1.json), [measured-source manifest](results/phase5-full-v1/manifest.json) and [per-case test outputs](results/phase5-full-v1/test.json) separate this new sample from the historical two-concept audit. Inputs were committed at `4b1ffe3` before the first evaluation, with baseline-v1 already known; labels are authored scenario assumptions, not blind or independent educator truth. Policy remained unchanged. Training/development/test have disjoint 12/12/24 learner groups, with reused product items/families. No item-held-out or real-world generalization claim is made.

Test has 659 eligible predictions (592 correct, 67 incorrect), six excluded events. Global log loss/Brier: **0.415177 / 0.119409**; concept smoothing: **0.540454 / 0.175670**. Smoothing is worse on both proper losses. Its ROC AUC/AP are 0.926243/0.984753 versus global 0.5/0.898331; ranking and calibration losses measure different properties. This correct-heavy constructed sample does not establish either method's general superiority. Development results and every failure/invariant denominator are retained separately.

Both diagnosis policies tie: sixteen labeled-gap cases, Precision@1=1, Recall@3=1, MRR=1, coverage 16/24, and zero false diagnoses on three no-gap controls. Three missing-evidence and two no-trigger controls are separate. Plan comparators pass the frozen structural assumptions without proving learning benefit. No model or threshold was changed to remove the unfavorable prediction result. The immutable full-v1 database package remains unchanged; its active evaluation API still returns `evaluation_not_published`, while this public report and the methodology page expose the actual full-track measurements.

## Maintenance reproduction — 22 December 2026

A database connection-pool fix (`79d1a61`, no analysis-code change) required new source-hash-bound reproduction runs: [maintenance-2026-12-regression-v1](results/maintenance-2026-12-regression-v1/manifest.json) and [maintenance-2026-12-full-v1](results/maintenance-2026-12-full-v1/manifest.json). All measured outputs equal the archived Phase 4 regression and Phase 5 full-track runs apart from commit/timestamp provenance. No metric or interpretation above changes. See [benchmark](../context/benchmark.md).

The dev-only httpx → httpx2 swap (`7bd245c`) changed the pinned lockfile, so [maintenance-2026-12-regression-v2](results/maintenance-2026-12-regression-v2/manifest.json) supersedes v1 for CI; outputs are unchanged.

## Offline BKT comparison — 22 December 2026

Research comparison only; the production estimator is unchanged. Offline BKT comparison, fixed in [bkt_protocol.md](bkt_protocol.md) and committed (`c6fdf78`) before fitting; measured once at clean commit `a30ed1e` into [phase7-bkt-v1](results/phase7-bkt-v1/report.md), reproduced byte for byte by `scripts.evaluate_bkt --check` in CI.

- **Model:** shared four-parameter BKT, no forgetting, grid maximum likelihood on the 48 training responses only. Per-concept parameters were not fitted: each concept has one four-response training sequence, and all twelve are the same pattern (correct, incorrect, correct, correct).
- **Fit:** L0 0.95, T 0.50, G 0.30, S 0.25 (training log-likelihood −27.260016). Three of the four values sit at the edge of the pre-set grid.
- **Test, 659 predictions:** BKT log loss 0.399609, Brier 0.113362, ROC AUC 0.928184, average precision 0.985068. That beats both frozen baselines on all four metrics (global rate 0.415177 / 0.119409 / 0.500000 / 0.898331; per-concept smoothing 0.540454 / 0.175670 / 0.926243 / 0.984753), so by the pre-registered rule BKT is better on this test split.
- **Not robust:** 397 grid points fit training within 1 nat of the best; across them test log loss ranges 0.315192–0.459473, Brier 0.079502–0.137927 and ROC AUC 0.717288–0.928184. The margin over the global rate on log loss (0.016) is far smaller than the spread caused by fits the training data cannot tell apart.
- **Development, 36 predictions:** BKT log loss 0.971423 versus 0.767528 for per-concept smoothing and 0.979343 for the global rate; ROC AUC 0 for both BKT and smoothing. Every development sequence is incorrect, incorrect, correct, the reverse of the training pattern.
- **Interpretation:** on this synthetic packet BKT's test win is real under the fixed protocol but fragile, and it does not justify replacing the deterministic estimator. A useful BKT comparison needs more varied training sequences than this packet provides. No claim about real learners, mastery or learning gains.

## BKT rerun on varied synthetic data — 24 December 2026

Protocol [bkt_varied_protocol.md](bkt_varied_protocol.md) was committed (`6e23f3f`) before any model was fitted on [varied synthetic data v1](varied_data_protocol.md). The driver was committed (`573b989`) before the run. Measured once from that clean commit into [phase7-bkt-varied-v1](results/phase7-bkt-varied-v1/report.md), and CI reproduces it byte for byte.

- **Fit:** 2,242 training responses in 558 learner-concept sequences. Shared BKT L0 0.65, T 0.00, G 0.30, S 0.15, with guess at the 0.30 cap and learning at zero. Per-concept BKT fitted 11 concepts separately; tabulation had 5 training sequences and used the shared fit.
- **Test, 1,667 predictions** (1,043 correct, 624 incorrect):

| Model | Log loss ↓ | Brier ↓ | ROC AUC ↑ | Average precision ↑ |
| --- | ---: | ---: | ---: | ---: |
| Global rate | 0.665766 | 0.236258 | 0.500000 | 0.625675 |
| Per-concept smoothing | 0.651639 | 0.229875 | 0.617912 | 0.699350 |
| Shared BKT | 0.638755 | 0.222122 | 0.626438 | 0.705097 |
| Per-concept BKT | 0.652557 | 0.227337 | 0.610406 | 0.696180 |
| Oracle (simulator's true probabilities, reference only) | 0.533192 | 0.179163 | 0.788932 | 0.858245 |

- **By the pre-registered rule,** shared BKT beats both baselines on all four test metrics, and development agrees. Unlike the first comparison, the result is stable. Only 3 grid points fit training within 1 nat, and all give test log loss 0.638755–0.641472, Brier 0.222122–0.223161 and ROC AUC 0.626438–0.626921, still better than both baselines.
- **Per-concept BKT** beats both baselines only on Brier on test, and is worse than shared BKT on every test metric. Several per-concept fits sit at grid edges, and some concepts have few training sequences.
- **Interpretation:** the margins are small. Measured as a share of the log-loss gap between the global rate and the oracle, shared BKT closes about 20% and smoothing about 11%. The fitted learning rate is zero, so BKT's advantage here comes from modelling each learner-concept as known or unknown with a high guess floor, not from modelling learning, even though the simulator learns. None of these models uses item difficulty or learner ability across concepts, which is where most of the remaining gap lies. Results describe fit to this simulator only. They are not evidence about real learners, and the production estimator is unchanged.

## Difficulty-aware prediction on varied synthetic data — 24 December 2026

Protocol [difficulty_protocol.md](difficulty_protocol.md) was committed (`66d086e`) before any model was fitted, and the models and driver were committed (`29e689f`) before the run. Measured once from that clean commit into [phase7-difficulty-v1](results/phase7-difficulty-v1/report.md). That run reproduces on Windows, where it was measured, but not on Linux CI: Windows `math.exp` and `math.log` are not correctly rounded for a few inputs. [Protocol amendment 1](difficulty_protocol.md#amendment-1--24-december-2026-after-v1-and-before-v2) moved `exp` and `log` to decimal arithmetic with the method unchanged. [phase7-difficulty-v2](results/phase7-difficulty-v2/report.md) was then measured once from clean commit `96796d7`, and CI reproduces it byte for byte. Its metrics equal v1's exactly, and its row probabilities differ by at most 2.2×10⁻¹⁶. Logistic models (Performance Factors Analysis, PFA) are fitted in plain Python with a fixed L2 penalty of 1.0 on 2,242 training responses; no dependency was added. Global-rate, smoothing, shared-BKT and oracle rows are copied unchanged from the BKT rerun.

- **Test, 1,667 predictions:**

| Model | Log loss ↓ | Brier ↓ | ROC AUC ↑ | Average precision ↑ |
| --- | ---: | ---: | ---: | ---: |
| Shared BKT | 0.638755 | 0.222122 | 0.626438 | 0.705097 |
| Per-concept smoothing | 0.651639 | 0.229875 | 0.617912 | 0.699350 |
| Global rate | 0.665766 | 0.236258 | 0.500000 | 0.625675 |
| Oracle (simulator's true probabilities, reference only) | 0.533192 | 0.179163 | 0.788932 | 0.858245 |
| PFA | 0.635419 | 0.221204 | 0.626351 | 0.713880 |
| PFA + difficulty | 0.631682 | 0.219721 | 0.631390 | 0.718668 |
| PFA + difficulty + ability | 0.605965 | 0.208417 | 0.693831 | 0.772140 |

- **Question 1, difficulty:** adding catalog difficulty to PFA lowers test log loss 0.635419 → 0.631682 and Brier 0.221204 → 0.219721, so it helps by the pre-registered rule; development agrees. The gain is small. The fitted difficulty weight is -1.72 per unit of difficulty, about 0.69 logits across the catalog's 0.20–0.60 range.
- **Question 2, overall:** both difficulty-aware models beat the global rate, smoothing and shared BKT on all four test metrics, and on development. Most of the gain comes from the other-concept ability proxy (weight 0.73), not from difficulty. Plain PFA alone already edges shared BKT on log loss, Brier and average precision.
- **Gap to the oracle:** measured as a share of the test log-loss gap between the global rate and the oracle, shared BKT closes about 20%, PFA 23%, PFA + difficulty 26% and PFA + difficulty + ability 45%.
- **Sensitivity:** refitting with penalties 0.1 and 10 gives test log loss 0.630298–0.634340 for PFA + difficulty and 0.604654–0.608204 with ability, so the conclusions do not depend on the penalty.
- **Interpretation:** the simulator uses catalog difficulty directly and gives each learner one ability across concepts, and these models were built to use exactly that structure. So the result shows they can recover structure the simulator puts in. It does not show that authored difficulty is accurate for real learners, and it is not a learning-gain claim. The production estimator is unchanged; promoting any model would need real evidence and its own decision.
