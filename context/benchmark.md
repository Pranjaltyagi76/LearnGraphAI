# Benchmark and model-quality protocol

**State:** Historical two-concept and new full-track public synthetic audits are frozen, measured and reproducible. No policy tuned on final-audit outputs; no student validation or causal/learning claim. **Date:** 21 November 2026.

Benchmark quality here means prediction/diagnosis/recommendation behavior. Runtime latency/resource tests belong in [performance_review.md](performance_review.md). Neither procedure establishes real learning gains from synthetic outcomes.

## 1. Questions to answer

1. Does per-concept smoothing predict held-out next responses better or worse than a training-only global correctness baseline?
2. Does prerequisite-aware ranking find independently labeled gaps, and when does it abstain?
3. Are plans valid, ordered, and able to gather missing evidence without blaming unknown skills?
4. Do retries, hints, sparse histories, misleading tags, and generator changes expose systematic failures?
5. Can a profile actually complete fresh practice and distinct reassessment under the content/evidence budget?

Question 5 led to the resolved 72-question budget decision OPEN-01 in [phasewise_roadmap.md](phasewise_roadmap.md). The authored slice proves remaining-item availability; a complete live-loop benchmark still needs the actual algorithm and full content.

## 2. Dataset separation

| Artifact | Purpose | Guardrail |
| --- | --- | --- |
| Four public demo profiles | Inspectable product examples | Not an independent hidden test set; do not tune and report on them as if unseen. |
| Training synthetic learners | Fit training-only aggregate rates and any later model parameters | No validation/test events or oracle diagnosis labels used as inference features. |
| Development learners/scenarios | Tune heuristic thresholds/weights and inspect failures | Never relabel them as untouched test evidence. |
| Frozen test learners/scenarios | Final reported evaluation | Freeze before tuning; log changes if the holdout is exposed/replaced. |
| Hand-authored holdout and generator variants | Stress independence from generator assumptions | Labels defined independently of production ranking; different seeds alone do not ensure independence. |
| Later EdNet subset | Separate P2 knowledge-tracing study | Appropriate license/subset manifest, different domain claims, no raw records in runtime/Git. |

The initial [frozen packet](../evaluation/readme.md) has 4 training, 8 development and 12 public synthetic audit learners, with disjoint learner/group IDs, no identical cross-split observation pattern, separate annotations and hashed manifests. Random eligible comparator seed is 761120. Public demo seeds are excluded. These authored cases were visible during engineering review: they are not blind or evidence of real-world generalization. Any output-guided tuning requires a newly versioned independent final audit; never relabel exposed cases as untouched. Items and broad families are reused across splits and explicitly disclosed. Six future-catalog/fixture-DAG blueprints are not metric observations.

The application catalog is small. Repeated generated responses to the same question do not create new distinct observations. Synthetic benchmark sequences must obey the deployed evidence rules. Any separate larger research item pool must be disclosed and must not be presented as evidence that the small product catalog is sufficient.

## 3. Required scenario families

- Supported prerequisite weakness with independent qualifying evidence and a visible upstream path.
- Target-skill weakness with secure assessed prerequisites.
- No observations and early observations, including unknown prerequisites.
- Ambiguous/mixed or contradictory evidence and ordinary slip/guess behavior.
- Hinted first response, unknown hints, unhinted retry after hints, repeated correct response, and lesson completion.
- Multi-tag items where only the primary concept receives evidence.
- Different question difficulty/context, misleading tags, and graph-edge perturbations.
- Duplicate identical event, conflicting reuse, malformed option/version, invalid order, and boundary payload/history sizes.
- Tied ranks, no suitable activity, exhausted catalog, prerequisite locks, and different reassessment IDs.
- Fresh-item feasibility traces before and after remediation, including unchanged or worse estimates.

Specify expected behavior without reading outputs from the implementation being tested. Trusted labels may be planted simulator state or reviewed scenario annotations, with their provenance disclosed. Never feed those hidden labels or synthetic `error_type` truth into the diagnosis engine.

## 4. Next-response prediction protocol

For each held-out learner in chronological order:

1. Initialize the per-learner estimator from its declared prior. Do not start from the final history or an already summarized demo profile.
2. Before each eligible event, calculate `p(correct)` from that learner's earlier prefix and frozen global configuration.
3. Record probability/outcome and activity/learner identifiers for aggregate scoring.
4. Observe/grade the response and update eligibility/state afterward.
5. Skip noneligible events from the primary prediction denominator while still replaying their appropriate context. Report exclusions by reason.

The baseline uses only first responses to distinct primary-concept questions with known zero hints. Retry/hint robustness reports may use other denominators but must label them separately. Item reuse across learner splits must be disclosed; item-held-out claims require a separate valid split.

### P0 prediction baselines

- **Global rate:** One smoothed correctness rate fit on eligible training events only, frozen before evaluation.
- **Concept baseline:** The versioned `(successes + 2) / (eligible_count + 4)` per learner/concept estimate, with the test learner updated only from its own preceding observations.

Report log loss and Brier as primary measures; metric-only clipping epsilon is frozen at `1e-15`. ROC-AUC uses pairwise ranking with half credit for ties; the public pr_auc field reports stepwise average precision, grouping equal scores, not trapezoidal interpolation. Both require positive and negative outcomes, otherwise null with an explanation. Report class/exclusion counts. Optional accuracy uses threshold 0.5 and remains secondary.

## 5. Diagnosis evaluation

Evaluate retrospective diagnosis at a defined failed-target trigger; the just-observed failed answer may be used here. This differs from next-response prediction.

Compare a lowest-estimate comparator and the prerequisite-aware heuristic. Declare each candidate universe explicitly. For a controlled ablation, use the same target-plus-bounded-ancestor universe/evidence eligibility and remove graph relevance from scoring; a whole-curriculum lowest-estimate baseline may be reported separately as a different information policy.

For cases with a nonempty independently labeled gap set `G` and returned top list `P` truncated at `K`:

- Precision@K uses `|P ∩ G| / |P|`; if the model abstains/returns no candidates, assign zero for that labeled-gap case in the all-case aggregate. State this returned-list denominator rather than implying a fixed-K definition.
- Recall@K uses `|P ∩ G| / |G|`; an abstention contributes zero.
- MRR is the reciprocal rank of the first acceptable labeled gap, or zero when absent/abstained.
- Top-1 accuracy is reported on single-gap cases unless an explicit multi-label correctness rule is stated.
- Report `K` (normally 1 and 3 for this API), all-case sample counts, per-scenario results, and evidence eligibility.

No-gap cases have no recall denominator: report false diagnosis rate and appropriate abstention/no-gap behavior separately. Track overall answer coverage/abstention rate and error among answered cases alongside all-case metrics, so selective abstention cannot inflate quality invisibly. Separate missing-evidence cases from confident false diagnoses.

Heuristic ranking/evidence-strength is not a causal probability. Do not publish probabilistic diagnosis calibration without a separately defined target and enough independent labeled data.

## 6. Recommendation evaluation

Compare fixed-seed random eligible selection, lowest-estimate-first, and prerequisite-aware ranking. Use the same catalog, information prefix, and hard readiness/validity constraints for controlled ranking comparisons; disclose any broader policy comparison separately.

| Measure | Definition |
| --- | --- |
| Catalog validity | Fraction of emitted item references that exist, are active, and match the requested catalog version. |
| Prerequisite validity | Fraction of emitted plans satisfying required ordering/readiness/locks; pending assessment is not counted as proven readiness. |
| Gap coverage | Relevant labeled target gaps covered by appropriate plan items, with denominator and assessment-versus-remediation mode stated. |
| Repetition | Reused/immediate-repeat question frequency; intentional review reported separately from fresh assessment. |
| Reassessment distinctness | Fraction of claimed fresh reassessments using an unseen different same-primary-skill item. |
| Exhaustion honesty | Exhausted/no-suitable-item cases return the documented state without fabricated IDs/evidence. |
| Difficulty fit | Fit to the authored ordinal difficulty policy; not measured item difficulty or expected learning gain. |

Ranking relevance metrics require independent relevance labels. Do not infer real learning gain from the recommendation score or simulator rewards generated by the same ranking rule.

## 7. Reproducibility and uncertainty

The measured artifacts are under [evaluation/results/phase2-v2](../evaluation/results/phase2-v2/manifest.json); this is the general layout for future runs:

```text
evaluation/manifests/<run_id>.json
evaluation/results/<run_id>/metrics.json
evaluation/results/<run_id>/report.md
evaluation/results/<run_id>/plots/
```

Manifest fields must include commit, dirty/clean tree state, generator/scenario versions and hashes, seed(s), exact environment/packages, split counts/hash, model/config/graph/catalog versions, eligibility/exclusion counts, metric definitions, execution command, and result hashes. Record run timestamp separately from deterministic input identity.

Use repeated seeds or learner-level bootstrap intervals only where sample size supports them. State method, resampling unit, repeats, and confidence level. Do not bootstrap individual correlated events as if independent learners or imply certainty from tiny synthetic samples.

Avoid committing raw large sequences or private records. Small aggregate metrics and authored independent fixtures are suitable. From backend/, `python -m scripts.evaluate --check ../evaluation/results/phase3-regression-v1` verifies the measured source/input hashes and reproduces exact outputs. Use --output with a new directory for a new immutable run.

## 8. Release policy

- Functional invariants such as valid catalog references, no duplicate evidence, correct version/order handling, and no future-answer leakage must pass.
- Predictive quality has no invented target score or required percentage gain. Publish the actual baseline comparison, including worse results.
- Failures and undefined metrics remain visible with counts/reasons; do not remove difficult cases to improve the headline.
- Synthetic results are limited to the tested assumptions. Distinct real-world learning-gain claims require a later suitable study.
- BKT/DKT/EdNet and optional wording experiments are P2 and cannot block or substitute for honest P0 evaluation.

## 9. Current results

| Evaluation | State | Result |
| --- | --- | --- |
| Prediction baselines | Measured: 50 eligible public-audit responses | Concept/global log loss 0.640114/0.677044; Brier 0.223396/0.241975. |
| Public synthetic diagnosis audit | Twelve public-audit cases measured separately from development | Both policies find 2/2 labeled gaps; coverage 2/12; no false diagnosis on four no-gap controls. Exposed, not blind. |
| Recommendation comparisons | Three policies measured under identical hard constraints | Each: 25/25 catalog items, 12/12 prerequisite-valid plans, 3/3 distinct reassessments, 4/4 annotated exhaustion controls; aggregate tie. |
| Fresh practice/reassessment feasibility | OPEN-01 budget resolved; authored-slice test passes | The authored-slice live loop now passes Phase 3; full-catalog evidence remains pending. |
| Contract/split integrity | Frozen hashes/splits validated; domain and independent metric/leakage tests pass | Four structural variants and explicit failures covered; HTTP/browser integration now passes Phase 3. |
| Real learning benefit | No study | No claim. |

Future entries must link actual run artifacts/commits and record failed as well as passing results.

The [evaluation packet](../evaluation/readme.md) specifies annotation groups, exact denominators, future blueprint prerequisites, and the prefix-only Phase 2 runner. `python -m scripts.check_phase0` validates the definitions from backend/; it does not fit or evaluate a model.

## 10. Phase 2 measurement record

[Manifest](../evaluation/results/phase2-v2/manifest.json), [report](../evaluation/results/phase2-v2/report.md), [per-case development](../evaluation/results/phase2-v2/development.json), [public final audit](../evaluation/results/phase2-v2/test.json), and [model card](../evaluation/model_card.md) contain actual measurements with implementation hashes matching commit fc71e487c0e1261928dbe1217a32263f36c255b9. The manifest records pending documentation/prior artifacts as a dirty delivery tree. Initial clean-tree v1 is retained; v2 is regression reproduction following a Windows CLI output fix, with unchanged policy/metrics and no new independent-trial claim. All eight development and twelve audit expected-state/invariant checks pass; no metric was tuned to obtain this result. Definitions in the frozen packet retain historical results=not_run; the run manifest is the measurement record.

Training has 23 eligible responses (13 correct); smoothed global probability is 5/9. Audit predictions exclude thirteen events with explicit reasons; diagnosis counts separately cover two labeled-gap, four no-gap, four missing-evidence and two no-trigger cases. Prerequisite validity uses returned plans as the denominator (twelve); item checks and complete-plan invariants are separate. Exhaustion uses four explicitly annotated controls, rather than selecting a denominator after viewing model outputs. Average precision groups ties, and all null ratios have reasons.

Four [fixture-only structural variants](../evaluation/variants.v1.json) exercise ties, depth/multiple paths, an independent shortcut and contextual tags. Their artificial question scaffolds are not curriculum additions or quality labels. Exact reproduction is a regression check of an exposed public audit. Both diagnosis policies and all three plan policies tie here; no confidence interval, causal explanation or learning effect is claimed. The authored slice remains too narrow for a broad ranking/generalization conclusion.

## 11. Phase 3 regression and live boundary

[phase3-regression-v1](../evaluation/results/phase3-regression-v1/manifest.json) pins the newly composed API sources and reproduces unchanged predictions, diagnoses and plan metrics. The original exposed audit is reused without policy tuning; no new independent-test claim is made. Archive checks require their own source snapshots; that phase used this new regression run. The measured compatible summary is now published in canonical storage and exposed by the live API.

[Real browser verification](evidence/phase3_live.json) additionally demonstrates two fresh practices and a distinct reassessment, saved-history refresh, local reset and isolation in two independent browser processes. It is a functional deployment check, not another quality dataset or evidence of educational benefit. Basic live-loop feasibility is now verified; full-catalog and later release/failure audits remain open.

## 12. Phase 4 coverage boundary — 21 November 2026

[phase4-regression-v1](../evaluation/results/phase4-regression-v1/manifest.json) binds the current application/evaluator sources and reproduces unchanged exposed two-concept outputs with zero retained development/test failures. The manifest accurately records a dirty delivery tree and explicit source hashes. Current CI checks this run; earlier runs remain archived with their own source snapshots. No policy tuning or new independent-trial claim is made.

Full-v1 content review verifies 72 questions/12 lessons, original activity preservation, 13 new trusted output traces, four contrasting seeds and fresh-item availability. Twelve workflow fixtures complete two practices and distinct reassessment under explicitly ready dependency evidence. These checks do not estimate full-catalog prediction quality, compare diagnosis policies across the new concepts or establish learning. The full product publishes no incompatible quality summary. Phase 5 should define independent full-track scenarios with competing gaps, varied dependency assumptions, noise and fresh exposure records before making broader quality claims.

## 13. Phase 5 full-track result

[Input freeze](../evaluation/full-manifest.v1.json) was committed at `4b1ffe3` before the first measurement. Disjoint 12/12/24 learner groups cover every concept, competing/upstream gaps, unknown/early/mixed controls, hints/retries and exhaustion. Existing implementation knowledge and reused items/families are explicit. Labels were not derived from production outputs; they remain authored assumptions rather than blind educator truth. No baseline parameter was changed after seeing results.

[Report](../evaluation/results/phase5-full-v1/report.md) and source/input/output manifests retain all cases. Test: 659 eligible predictions (592 correct/67 incorrect), six exclusions. Global log loss/Brier 0.415177/0.119409 versus concept 0.540454/0.175670: concept smoothing is worse on proper losses despite better ranking metrics. Both diagnosis policies tie on sixteen labeled-gap cases; coverage 16/24, zero false diagnoses on three no-gap controls. Plan invariants pass, with actual counts and undefined reasons in JSON. Development is separate; no required accuracy threshold or superiority claim was invented.

Reproduce with `python -m scripts.evaluate_full --check ../evaluation/results/phase5-full-v1`; CI also reproduces the historical Phase 4 regression. The new result does not overwrite the immutable full-v1 publication or its absent hosted summary. Public methodology/model-card links expose the actual metrics instead. Student/educator validation, robust population evidence and optional BKT/DKT research remain separate future work.


## Phase 6 public presentation — 22 November 2026

The `/evaluation` page is a read-only presentation of the existing full-track Phase 5 test result, not a new experiment. `frontend/scripts/generate-evaluation.mjs` verifies the test artifact hash against its saved run manifest and copies its public summary with provenance; `--check` runs in CI. No label, measured output, model policy or SQL release was replaced. Both frozen audit reproduction commands passed again unchanged. [Portfolio guide](portfolio.md) explains the prediction losses, small diagnosis labels, known implementation exposure and absence of human/student validation. No new benchmark or learning-gain number is introduced by the walkthrough.

## Maintenance reproduction — 22 December 2026

Commit `79d1a61` changed only `backend/app/database.py`: the connection pool now validates each pooled connection before use (`check_connection`) after a server-closed connection caused a 503 following a Supabase Free resume. Both audit evaluators pin every `backend/app` source hash, so the archived runs can no longer be checked against current source. Following the Phase 3 → Phase 4 precedent, two new reproduction runs were produced from that clean commit (`source_dirty: false`) with unchanged frozen inputs and policy: [maintenance-2026-12-regression-v1](../evaluation/results/maintenance-2026-12-regression-v1/manifest.json) and [maintenance-2026-12-full-v1](../evaluation/results/maintenance-2026-12-full-v1/manifest.json). Their development/test outputs equal [phase4-regression-v1](../evaluation/results/phase4-regression-v1/manifest.json) and [phase5-full-v1](../evaluation/results/phase5-full-v1/manifest.json) in every field except `source_commit` and `measured_at`; the two-concept report is byte-identical. These are reproductions, not new experiments: no metric, label or threshold changed. CI and the setup commands now check the maintenance runs. The original runs remain archived, and the public `/evaluation` page stays bound to the original `phase5-full-v1` test artifact hash.

A later dev-only dependency swap (`7bd245c`: httpx → httpx2 for the Starlette test client) changed `backend/uv.lock`, which the two-concept regression pins as an input. [maintenance-2026-12-regression-v2](../evaluation/results/maintenance-2026-12-regression-v2/manifest.json) was produced from that clean commit; its outputs again equal `phase4-regression-v1` apart from commit/timestamp, and the report is byte-identical. CI now checks v2; v1 remains archived. The full-track audit does not pin the lockfile and is unaffected.

## Offline BKT comparison — 22 December 2026

Offline BKT comparison, fixed in [bkt_protocol.md](../evaluation/bkt_protocol.md) and committed (`c6fdf78`) before fitting; measured once at clean commit `a30ed1e` into [phase7-bkt-v1](../evaluation/results/phase7-bkt-v1/report.md), reproduced byte for byte by `scripts.evaluate_bkt --check` in CI.

- **Model:** shared four-parameter BKT, no forgetting, grid maximum likelihood on the 48 training responses only. Per-concept parameters were not fitted: each concept has one four-response training sequence, and all twelve are the same pattern (correct, incorrect, correct, correct).
- **Fit:** L0 0.95, T 0.50, G 0.30, S 0.25 (training log-likelihood −27.260016). Three of the four values sit at the edge of the pre-set grid.
- **Test, 659 predictions:** BKT log loss 0.399609, Brier 0.113362, ROC AUC 0.928184, average precision 0.985068. That beats both frozen baselines on all four metrics (global rate 0.415177 / 0.119409 / 0.500000 / 0.898331; per-concept smoothing 0.540454 / 0.175670 / 0.926243 / 0.984753), so by the pre-registered rule BKT is better on this test split.
- **Not robust:** 397 grid points fit training within 1 nat of the best; across them test log loss ranges 0.315192–0.459473, Brier 0.079502–0.137927 and ROC AUC 0.717288–0.928184. The margin over the global rate on log loss (0.016) is far smaller than the spread caused by fits the training data cannot tell apart.
- **Development, 36 predictions:** BKT log loss 0.971423 versus 0.767528 for per-concept smoothing and 0.979343 for the global rate; ROC AUC 0 for both BKT and smoothing. Every development sequence is incorrect, incorrect, correct, the reverse of the training pattern.
- **Interpretation:** on this synthetic packet BKT's test win is real under the fixed protocol but fragile, and it does not justify replacing the deterministic estimator. A useful BKT comparison needs more varied training sequences than this packet provides. No claim about real learners, mastery or learning gains.

## BKT rerun on varied synthetic data — 24 December 2026

Protocol [bkt_varied_protocol.md](../evaluation/bkt_varied_protocol.md) was committed (`6e23f3f`) before any model was fitted on [varied synthetic data v1](../evaluation/varied_data_protocol.md). The driver was committed (`573b989`) before the run. Measured once from that clean commit into [phase7-bkt-varied-v1](../evaluation/results/phase7-bkt-varied-v1/report.md), and CI reproduces it byte for byte.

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

Protocol [difficulty_protocol.md](../evaluation/difficulty_protocol.md) was committed (`66d086e`) before any model was fitted, and the models and driver were committed (`29e689f`) before the run. Measured once from that clean commit into [phase7-difficulty-v1](../evaluation/results/phase7-difficulty-v1/report.md). That run reproduces on Windows, where it was measured, but not on Linux CI: Windows `math.exp` and `math.log` are not correctly rounded for a few inputs. [Protocol amendment 1](../evaluation/difficulty_protocol.md#amendment-1--24-december-2026-after-v1-and-before-v2) moved `exp` and `log` to decimal arithmetic with the method unchanged. [phase7-difficulty-v2](../evaluation/results/phase7-difficulty-v2/report.md) was then measured once from clean commit `96796d7`, and CI reproduces it byte for byte. Its metrics equal v1's exactly, and its row probabilities differ by at most 2.2×10⁻¹⁶. Logistic models (Performance Factors Analysis, PFA) are fitted in plain Python with a fixed L2 penalty of 1.0 on 2,242 training responses; no dependency was added. Global-rate, smoothing, shared-BKT and oracle rows are copied unchanged from the BKT rerun.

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
