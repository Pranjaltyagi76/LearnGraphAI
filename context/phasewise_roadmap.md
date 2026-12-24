# Phasewise roadmap

**Updated:** 22 November 2026. **Current stage:** Phases 0–5 accepted for the owner-approved synthetic P0; Phase 6 presentation and its read-only evaluation slice complete. Optional remaining P1/P2 features are deferred. **Scope:** [requirement.md](../requirement.md); full phase rationale is in [PROJECT.md](../PROJECT.md), Section 18.

This is the operational handoff/status document. Check an item only after its stated artifact or verification exists. Drafting this context does not create the application, validate a model, provision a service, or pass a release gate.

## 1. Current state

| Area | Actual state |
| --- | --- |
| Git | Local `main`, origin points to the owner's LearnGraphAI repository; configured owner author/committer identity. Delivery evidence is Git history and the remote branch, not an invented hash here. |
| Specification | PROJECT/requirements reconciled with frozen protocol, storage and curriculum review decisions. |
| Code/dependencies | Pure authoritative replay, exact estimates, bounded diagnosis, constrained plans, explanations and hash-verified release loading implemented; live full-analysis routes and the transactional browser loop are implemented and deployed. |
| Curriculum | Full-v1: 12 concepts/17 scoped edges, 72 questions/12 lessons and four expanded synthetic seeds. Three immutable published rows retain legacy routes and the separately supported reviewed slice. |
| Services | Two Vercel Hobby projects and a Healthy Supabase Free Nano project. Migration/seed/runtime login configured; public readiness 200 and actual browser grading passed. |
| Benchmarks/performance | Local checks and source CI pass. Hosted privilege/quota checks, eleven-request smoke, browser grading, artifact/memory and cold/hot provider metrics recorded. Measured public synthetic prediction/diagnosis/plan audit now exists; no real-world or learning-benefit claim. |
| Portfolio | Phase 6 README, actual architecture, setup, captioned hosted walkthrough, screenshots and API-independent measured evaluation page; see completion evidence below. |
| Next action | No outstanding P0/Phase 6 presentation task. Choose an optional P1 slice or Phase 7 research separately; human/educator validation remains deferred before educational use. Keep ₹0 constraints. |

## 2. Resolved content-budget decision — OPEN-01

On 20 November 2026 the accepted direction changed the target from 48 to **72 questions**: six per concept (one diagnostic, four practice, one reassessment). The supported-evidence minimum stays at three distinct eligible first responses. Three initial observations can therefore leave two unused practice items and a distinct unused reassessment.

- [x] Record the budget decision consistently in PROJECT, requirements, and context.
- [x] Author 12 questions across `function_calls` and `base_cases`, with three initial responses and three unused items per concept.
- [x] Pass the catalog feasibility test in `backend/tests/test_api.py` proving two remaining practice questions and one reassessment per authored concept.
- [x] Author/review the complete 72-item catalog and demonstrate the complete learning loop; see Phase 4 evidence below.

This closes the item-budget conflict for the proposed design and authored slice, not the full Phase 0 gate, full curriculum, or diagnosis/reassessment implementation. More questions do not guarantee learning or readiness-threshold crossing.

## 3. Documentation foundation

- [x] Consolidate the approved project specification as PROJECT.md.
- [x] Initialize local Git and configure the owner's identity/origin.
- [x] Add root requirements, README, context-loading instructions, and secret/build ignore rules.
- [x] Document system design, architecture, phase gates, free deployment, performance review, and benchmarking.
- [x] Complete the bounded engineering product/content/schema review required by Phase 0 below.

Checkmarks above mean documentation/configuration exists. They do not mean proposed services/features have been implemented. The Git delivery status can be checked against the remote; no application phase is marked complete by the documentation push.

## 4. Implementation sequence

### Phase 0 — Product, curriculum, and contract freeze

Requirements: FR-02/03/06–11/18, NFR-01/03/09.

- [x] Resolve OPEN-01 and update the target budget; verify item availability in the authored two-concept slice.
- [x] Review canonical concepts, prerequisite rationale, entry assumptions, and DAG validation rules.
- [x] Author/review a small content slice with valid primary tags, grading, roles, and provenance.
- [x] Freeze event envelopes, strict schemas, version manifest, digest canonicalization, timestamp policy, and error contracts.
- [x] Review evidence eligibility, supported/unknown states, gap scoring, plan locks, and exhaustion behavior.
- [x] Define synthetic profiles and independent benchmark scenarios/splits, without creating ground truth from the diagnosis function.
- [x] Define local sandbox keys/revisions, pending recovery, reset, and cross-tab conflict rules.
- [x] Document actual design choices in system design/architecture; keep proposed values distinguishable from measurements.

**Gate:** Reviewed graph/content slice/data dictionary/contracts exist; a feasible fresh-item loop is demonstrated; no unresolved contradiction is hidden by code.

**Passed, 20 November 2026:** reviewed draft assets, frozen schemas/hash vectors, profile/scenario definitions and storage state machine exist and validate. This is an engineering review, not educator validation, deployed analysis, browser-store implementation, or a model benchmark.

### Phase 1 — Prove the free deployment path

Requirements: FR-19, NFR-01–06/08/10/11.

- [x] Create minimal frontend/backend scaffolds with verified supported pinned versions and lockfiles.
- [x] Add verified local setup commands and placeholder-only environment documentation.
- [x] Configure two Vercel Hobby projects and Supabase Free without paid billing, using correct repository roots.
- [x] Apply minimal canonical/quota migrations; verify least-privilege reads and atomic guard behavior on the hosted database.
- [x] Verify live transaction pooling/TLS, runtime/owner separation, FastAPI packaging, public aliases, project ownership, and production CORS.
- [x] Exercise browser → API → database → response; record artifact size, process/provider memory, cold/hot provider metrics, and client smoke timings with their limitations.
- [x] Implement and exercise health/readiness and clear unavailable/example states; hosted readiness now returns 200.
- [x] Record runtime/limits/URLs/checks, immutable hash verification, and idempotent reseeding in deployment/performance evidence.
- [x] Resolve fallback decision: preferred free Vercel path passed; Render is not required or provisioned.

**Gate:** A real public round trip works within verified free eligibility and constraints. Prerecorded examples alone cannot pass.

**Passed, 20 November 2026:** live browser grading and hosted database/resource checks succeeded. Evidence and cold-probe limitations are in [performance review](performance_review.md). This closes Phase 1, not the full learning loop or model evaluation.

### Phase 2 — Deterministic baseline and offline evaluation

Requirements: FR-06–11/14/18, NFR-03/09/10.

- [x] Implement grading, deduplication, ordering validation, semantic digests, and evidence eligibility.
- [x] Implement smoothed estimates/evidence states and bounded graph candidate traversal.
- [x] Implement evidence-gated diagnosis/abstention, assessment requests, and constrained plan ranking.
- [x] Implement evaluation over the frozen synthetic packet and author separately versioned variants/final audits when required; do not describe the public audit as blind.
- [x] Evaluate predictions before outcomes; compare the required P0 baselines and report actual metrics.
- [x] Test retries/conflicts, hints/missing data, sparse/no-gap/ambiguous cases, ties, exhaustion, and graph errors.

**Gate:** CLI analysis and evaluation are reproducible from versioned inputs. No BKT or LLM is needed.

**Passed, 20 November 2026:** CLI analysis and saved development/public-audit evaluation reproduce from frozen versioned inputs. Source/result hashes and limitations are recorded below. This offline gate does not publish a new live release.

### Phase 3 — One complete deployed learning loop

Requirements: FR-01/04/05/12–17/19, NFR-02/07/12.

- [x] Implement profile/seed/analyze routes and one coherent response bundle.
- [x] Add anonymous local sandbox with pending/acknowledged states, refresh, reset, and stale-response protection.
- [x] Ship a feasible question → supported gap/evidence request → fresh practice → different reassessment path.
- [x] Show evidence counts, alternatives, and before/after results without inventing improvement.
- [x] Test independent browsers and concurrent tabs in the completed loop; Phase 1 recorded/dependency failure and grading-contract cases already pass.

**Gate:** The actual live loop completes without developer intervention and without modifying another sandbox/canonical seed.

**Passed, 20 November 2026:** the real public loop completes in fresh browsers, restores local history and isolates canonical/other-browser state. Exact scope and evidence are recorded below.

### Phase 4 — Complete curriculum and learner UI

Requirements: FR-01–05/09–17, NFR-12.

Completed: separate full-v1 content, retained slice support, complete learner views and versioned examples are deployed. Twelve workflow fixtures, content review, source CI and final production verification pass. See [full content review](../curriculum/full-review.md) and completion evidence below.

- [x] Complete the resolved content budget/roles from Phase 0 and all four contrasting profiles.
- [x] Build learner overview, graph/list, timeline, evidence detail, readiness locks, and reassessment display.
- [x] Cover not-assessed/early/ambiguous/no-gap/exhausted/invalid/unavailable states.
- [x] Verify mobile/desktop, keyboard/focus/contrast, non-color alternatives, and reduced motion.
- [x] Publish labeled versioned examples and methodology/limitations pages.

**Gate:** The complete P0 content/UI works honestly; no unresolved OPEN-01 assumption remains.

### Phase 5 — Release, measured evaluation, and recovery

Requirements: all P0 FR/NFR; PROJECT Section 19.

- [x] Run meaningful backend/frontend/browser checks on the actual release candidate.
- [x] Confirm atomic shared limits, bounded payload/work, retries, version conflicts, and concurrent behavior.
- [x] Test quota exhaustion, missing quota storage, paused database, cold/restarted API, and example fallback.
- [x] Review secrets, privileges, logs, bundle contents, browser response projection, and production dependencies.
- [x] Publish reproducible frozen-test metrics/model card and measured performance with sample counts.
- [x] Exercise restore/reseed and compatible-version rollback; recheck free terms/settings/allowances.
- [x] Verify public live URLs and the entire clean-browser loop; complete the acceptance checklist.

**Gate:** All required behavior passes; failed checks remain recorded and resolved. No paid dependency is introduced to make a gate pass.

### Phase 6 — Portfolio and optional P1 features

- [x] Publish accurate screenshots, captioned two-to-three-minute walkthrough, actual architecture, setup, and limitations.
- [x] Deliver one complete optional presentation slice: a read-only measured evaluation page generated from hash-verified artifacts, with source links and offline/a11y checks. Existing local JSON export remains inspection-only; no import or new collection service.
- [ ] **Deferred optional P1:** CSV import requires provenance/privacy/schema validation; no ingestion surface is exposed.
- [ ] **Deferred optional P1:** accounts require verified free auth/recovery, ownership, deletion/export, and durable idempotency together.
- [ ] **Deferred optional P1:** real mentors require explicit assignments, audits, and cross-user denial tests.

**Gate:** P0 remains usable and reproducible; P1 is complete where exposed and does not weaken the ₹0/privacy boundaries.

**Phase 6 scope:** Presentation plus the read-only evaluation view closes this gate. The three deferred optional features above are not implemented or silently included in the accepted release. [Portfolio guide](portfolio.md), [setup](setup.md), [walkthrough](walkthrough.md) and [actual release evidence](evidence/phase6_release.json) form the handoff.

### Phase 7 — Optional P2 research

- [x] Compare offline BKT to the frozen baseline with matched response-prediction semantics ([first comparison](../evaluation/results/phase7-bkt-v1/report.md), [rerun on varied data](../evaluation/results/phase7-bkt-varied-v1/report.md)).
- [ ] Keep any licensed EdNet study separate from DSA diagnosis claims.
- [ ] Evaluate recency/difficulty changes before promotion; use DKT only with sufficient local resources/data. (Difficulty evaluated offline on synthetic data: [phase7-difficulty-v2](../evaluation/results/phase7-difficulty-v2/report.md); recency not yet; nothing promoted.)
- [ ] Add free Gemini wording only if available, disabled by default, bounded, schema-checked, and template-backed.
- [ ] Expand domains/cohorts only when justified and compatible with free deployment.

**Gate:** Independent reproducible report for each experiment; no automatic runtime model switch or paid service.

## 5. Session handoff protocol

At meaningful milestones record: date, phase/task IDs, changed behavior, commit reference, actual checks/artifacts, unresolved blockers, and next action. Use `not run` for missing checks. Git hashes are recorded after commits exist; do not invent self-referential hashes in a pending commit.

| Date | Work | Evidence/status | Next step |
| --- | --- | --- | --- |
| 2026-11-20 | Specification and development context foundation | Documentation only; Git history records delivery. OPEN-01 identified; no runtime/benchmark evidence. | Complete Phase 0 review and the Phase 1 live database gate. |
| 2026-12-22 | Operational resume after Supabase Free inactivity pause; no code, content, settings or billing change | Before: `/health` 200, `/ready` and `/api/v1/demo/release` 503 `dependency_unavailable`. Owner resumed project `qnboukxsaczidpwtnadl` in the dashboard; public `/ready` returned 200 about two minutes later (09:44→09:46 local). Release pointer `learngraph-full-v1` hash matches recorded value; `scripts.verify_runtime` passed TLS, grants, unprivileged role, owner/guard separation and source/published match. Fresh-browser Mira analysis: first POST 503, single manual retry succeeded with expected seed estimates (base cases 0/3, function calls 3/3, supported hypothesis); two quota reservations used. Cause of the first 503 not confirmed (likely a warm instance's pre-pause connection). Local checks: 207 backend tests passed, 8 SQL skipped; full audit reproduced; frontend lint/typecheck/generated check passed. No evidence file recorded. | Pause recurs after about a week without traffic (no keepalive by policy); resume manually before sharing the demo and within 90 days of a pause. Next: fix stale `/health` stage label. |
| 2026-12-22 | Post-resume 503 root cause and API fix (`79d1a61`), reproduction runs (`8768577`) | Vercel runtime logs confirmed the earlier unconfirmed cause: at 09:47:09.76 the pool logged `discarding closed connection ... [BAD]` and that analysis failed in 2.66 ms; the next request opened a fresh connection (200). Fix: `psycopg_pool` `check_connection` validates each pooled connection before lending it. Unit test fails without the fix; CI run #25 passed 217 backend tests with 0 skipped, including an isolated PostgreSQL test that terminates a pooled backend (unchecked control pool fails, application pool recovers and reserves quota). Benchmark source pins required new runs `maintenance-2026-12-regression-v1`/`maintenance-2026-12-full-v1`; outputs equal the archived runs apart from commit/timestamp. API `dpl_xZw5F85r11TCXn1j7jw4Yo75YRPb` READY on the existing alias (basic plan-default build); `/health`, `/ready`, release pointer, CORS and a browser analysis (200, 53 ms) passed. Frontend, content, secrets and settings unchanged. The fix was not re-exercised against a real pause. | Next: fix stale `/health` stage label. |
| 2026-12-22 | Interview polish: `/health` review, httpx2 test client, frontend batch (`15a2ac3`, `a66e836`, `381e47e`, `ef5aaa8`) | `/health` `stage: phase4` left unchanged: it is the frozen v1 contract's API capability stage, not a stale label. Dev-only httpx → httpx2 (`7bd245c`) removed the Starlette deprecation warning; lockfile pin required `maintenance-2026-12-regression-v2` (outputs unchanged). Frontend: highlighted hypothesis path and readable diagnosis evidence, guided demo steps derived from accepted events, Markdown plan export, static `/class` synthetic mentor overview, direct landing demo entry and corrected preview text. Local typecheck/lint/build/generated check; 42/42 Chromium tests passed in three consecutive runs (one earlier full run had five 30 s timeouts right after a cold build; all passed in isolation and on every rerun). CI #26–#28 green. Web `dpl_NAEPmSaGkbTPXuPBcL1SMbu5wMtS` READY (basic plan-default); all seven public routes 200; production click-through reached a server-graded Mira analysis with guide step 2. API unchanged. | Next: pre-interview check script. |
| 2026-12-22 | Pre-interview demo check | `backend/scripts/demo_check.py`: manual, credential-free readiness check (web routes, health, ready, release pointer + CORS, Mira seed, one live analysis with expected evidence). Paused database → Supabase resume hint and optional `--wait-minutes` polling of `/ready` only; the analysis POST is never retried. 8 offline tests; backend 216 passed, 9 skipped. First production run: READY FOR DEMO, 10/10. | Next: one-page interview brief, then refreshed walkthrough video/screenshots. |
| 2026-12-22 | Interview brief and December walkthrough | One-page interview brief written outside the repository (owner's Claude doc). New `frontend/scripts/capture-walkthrough.mjs` recorded `context/evidence/walkthrough-2026-12/` from clean `ab4087a`: 2:40, five live analyses all 200, all checks passed; captions aligned by a measured 1.64 s video lag after a first take (captions ~1.4 s early) was discarded. Phase 6 capture and its release hashes left unchanged. README preview now uses the new frame. | Next: choose a license; offline BKT comparison. |
| 2026-12-22 | MIT License | Owner chose MIT. Root `LICENSE` (© 2026 Pranjal Tyagi) covers code and original curriculum content; dependencies keep their own licenses. Frozen v1 `Provenance.license_status` (`not_licensed`) and release `learngraph-full-v1` left unchanged: they record status at the 21 November freeze, and changing them needs a new protocol/release. No `package.json`/`pyproject.toml` license field, to avoid lockfile churn and another pinned benchmark run. | Next: offline BKT comparison. A future catalog/protocol version can record the license per activity. |
| 2026-12-22 | Offline BKT comparison (Phase 7 research) | Protocol `evaluation/bkt_protocol.md` committed and pushed (`c6fdf78`) before fitting; code `a30ed1e` (`backend/research/bkt.py`, `scripts/evaluate_bkt.py`, 7 tests; research excluded from API deploy; pinned audits still reproduce). One run `phase7-bkt-v1` from clean tree: shared BKT fit L0 0.95/T 0.50/G 0.30/S 0.25 on 48 identical-pattern training responses. Test: BKT beats both baselines on log loss 0.399609, Brier 0.113362, AUC 0.928184, AP 0.985068. Fragile: 397 near-optimal fits give test log loss 0.315–0.459; development worse than smoothing (dev pattern is the reverse of training). CI reproduces the run. Production unchanged. | Next: optional; more varied training sequences would be needed for a meaningful BKT/recency study. |
| 2026-12-23 | README GIF | New `frontend/scripts/make-walkthrough-gif.mjs` cut `context/evidence/walkthrough-2026-12/walkthrough.gif` from the archived video (no re-recording or retouching): 27.55 s loop, 800×598, 10 fps, 0.99 MB, eight segments from seven chapters with their own captions. Five dark frames from Playwright full-page screenshots are detected by brightness and excluded; `gif.json` records segments and hashes. README now shows the GIF in place of the still frame. | Next: show the BKT result on `/evaluation`; owner rehearsal with the brief. |
| 2026-12-23 | 60-second walkthrough cut | New `frontend/scripts/make-walkthrough-short.mjs` cut `walkthrough-60s.mp4` (59.96 s, 1364×1020, H.264, 1.11 MB) and `walkthrough-60s.vtt` from the same archived video, without re-recording or retouching. All chapters except the repeated second practice; same repaint-frame exclusion as the GIF, plus a check that the output has none. Full decode clean; frames inspected against captions. `short.json` records segments and hashes. | Next: show the BKT result on `/evaluation`; owner rehearsal with the brief. |
| 2026-12-24 | BKT result on `/evaluation` | `generate-evaluation.mjs` now also writes `frontend/lib/generated/evaluation-bkt-v1.json` from `phase7-bkt-v1` after checking each file against the run manifest and that the run used the frozen `phase5-full-v1` test artifact; metrics only, no per-row probabilities; CI `--check` covers both. New "A later offline check: BKT" section shows the three-model test table, the fragility range, the worse development result and the research-only status; provenance lists the BKT commit, manifest hash and reproduction command. Evaluation tests extended (values read from the archived run); full Playwright suite 42/42 locally. | Deployed as web `dpl_5aAmw6NbYQ1q31REvUfdnRYsPn5n` after green CI; live page verified; `demo_check` READY FOR DEMO (10/10). Next: owner rehearsal with the brief; run `demo_check` again before sharing the link. |
| 2026-12-24 | Varied synthetic data v1 (Phase 7 research input) | Protocol `evaluation/varied_data_protocol.md` committed and pushed (`0ea8a2c`) before any data existed; simulator `backend/synthetic/varied.py` and freeze tool `scripts/freeze_varied_data.py` with 7 tests committed (`d483d38`) before generation. Generated once (seed 20261224): `evaluation/varied-scenarios.v1.json` (events only), `varied-truth.v1.json` (oracle reference, never a model input) and `varied-manifest.v1.json`. 80/30/60 learners; 2242/861/1667 responses (67.1%/70.4%/62.6% correct); 558 training concept sequences with 98 distinct outcome patterns (v1 packet: 12 sequences, 1 pattern). Every learner replays through the production contract with all responses eligible. No model has been run on it; no fixes after generation. CI byte-checks it; all three archived audits still reproduce; backend 230 passed, 9 skipped. | Next: optional; each experiment (BKT rerun, recency, difficulty) needs its own protocol committed before measuring. |
| 2026-12-24 | BKT rerun on varied data (Phase 7 research) | Protocol `evaluation/bkt_varied_protocol.md` pushed (`6e23f3f`) before fitting; driver `scripts/evaluate_bkt_varied.py` + 6 tests pushed (`573b989`); one run `phase7-bkt-varied-v1` from that clean commit, CI reproduces it. Test 1,667 predictions: shared BKT (L0 0.65/T 0.00/G 0.30/S 0.15) log loss 0.638755, Brier 0.222122, AUC 0.626438, AP 0.705097; beats both baselines on all four (smoothing 0.651639, global 0.665766 log loss); stable: 3 near-optimal fits, all still better. Per-concept BKT beats both only on Brier. Oracle log loss 0.533192: BKT closes ~20% of the global-to-oracle gap. Fitted learning rate 0. Production unchanged. | Done: see the difficulty-aware row. |
| 2026-12-24 | Difficulty-aware prediction (Phase 7 research) | Protocol `evaluation/difficulty_protocol.md` pushed (`66d086e`) before fitting; plain-Python L2 logistic regression `backend/experiments/logistic.py` and driver `scripts/evaluate_difficulty.py` + 7 tests pushed (`29e689f`); one run `phase7-difficulty-v1` from that clean commit reproduced on Windows but not Linux CI (Windows `math.exp`/`math.log` not correctly rounded for a few inputs); protocol amendment 1 moved exp/log to decimal arithmetic, method unchanged (`96796d7`); `phase7-difficulty-v2` measured once from that clean commit, CI reproduces it, metrics identical to v1. Test 1,667 predictions, log loss: PFA 0.635419, PFA + difficulty 0.631682 (difficulty helps by the rule, small), PFA + difficulty + ability 0.605965; both difficulty-aware models beat global, smoothing and shared BKT on all four metrics; penalty 0.1/10 changes little. Closes ~45% of the global-to-oracle gap (BKT ~20%). Simulator uses difficulty and cross-concept ability directly; not a real-world claim. Production unchanged. | Next: optional. Any promotion needs real data and its own decision. |

Before a future batch, read [AGENTS.md](../AGENTS.md), inspect working-tree/remote state, and select a coherent slice. Preserve user changes. Deliver authorized work in 4–6 meaningful commits where the scope supports it, using the owner's configured author/committer and no assistant co-author trailers.


### Phase 1 completion evidence — 20 November 2026

- **Passed gate:** public browser → API → Supabase → real grading feedback. The page switched from its labeled example to a live question, accepted option n, and displayed the server explanation. [Browser proof](evidence/phase1_live_grading.jpg).
- API source 568048188668d0a687b0b08677475f490099c7fd, deployment dpl_8VtMQHBUV5boQida7rGVeaFrkTnh; unchanged frontend source daef1171bdf2608911dba09ea6d658a5f19c5dfb. Public aliases are in deployment.md. Automatic Git push-to-deploy linkage is not configured; future code pushes require an explicit deployment.
- Vercel team is Hobby, confirmed without paid billing. Supabase organization is Free; project qnboukxsaczidpwtnadl is Healthy Nano in us-east-1. No paid plan, add-on, payment setup, or keepalive was introduced.
- Owner migrate/seed/verify and restricted runtime provisioning succeeded. Transaction pooling/TLS, effective grants, owner separation, and source/stored/recomputed hashes passed. Vercel Production Secrets were supplied through CLI stdin. Private configuration remains ignored; the temporary password field was removed.
- [Hosted database report](evidence/phase1_database.json): twelve reservations with four workers admitted exactly ten, both counters equal ten; global exhaustion rejects another client without incrementing. Runtime writes/public-role access are denied, published releases resist owner mutation, and logical expiry is within 48 hours. Temporary quota fixtures were removed. Database size: 11,237,043 bytes.
- [Public smoke](evidence/phase1_deployment.json): eleven sequential requests, three grading reservations, no retries. Health/readiness 200, CORS/projection, correct/incorrect grades, and version 409 passed. The separate browser answer used one additional reservation.
- [Resources](evidence/phase1_resources.json): Python 3.12, reported lambda size 12,699,243 bytes, allocation 2,048 MiB, timeout 15 s, iad1; captured process peak RSS 64,660 KiB. Artifact encoding is unspecified; no uncompressed-size claim.
- [Provider metrics](evidence/phase1_provider_metrics.json): two cold GET / probes (404, no grading) and sixteen hot invocations. Cold duration average/max 902.5/1,006 ms; TTFB 1,313/1,657 ms. Hot duration average/max 34.5/127 ms. Provider peak memory 210 MB. These are small provider samples, not full client cold-grading latency.
- Repeated seed/hash verification and a new API deployment preserving canonical data passed. Full disaster restore, pause/resume, version rollback, and full-loop failure recovery remain Phase 5 work.
- Local lint/format/content and ten API tests passed; five SQL checks skip without a local test DB. [Source CI run 44730530223](https://github.com/Pranjaltyagi76/LearnGraphAI/actions/runs/44730530223) passed backend/frontend with isolated PostgreSQL 17 and four browser tests. No model-quality benchmark was run.
- Initial tool/credential-transfer obstacles were resolved through the authenticated dashboard, owner scripts, and official CLI. Supabase tools remain absent from this chat. Render fallback was unnecessary.
- **Next:** Phase 0 review has now passed (record below); implement Phase 2 deterministic replay, estimates, diagnosis/plans and offline evaluation. Full P0 curriculum and learning-loop acceptance remain open.

### Phase 0 review completion — 20 November 2026

- Reviewed all 12 concepts and 17 scoped edges. The DP route now reaches tabulation without recursion; top-down memoization retains recursive tracing. [Rationales and item review](../curriculum/review.md).
- Revised 12 draft questions at activity version 2, added two supporting lessons, and defined four explicit synthetic seeds (19 events). The published phase1-v1 semantic hash is unchanged. Sixty more questions and the full curriculum UI remain Phase 4 work.
- Frozen [protocol/schema/manifest](../contracts/protocol.md): strict event and API structures, compatible release/hash tuples, UTC milliseconds, null metadata, canonical UTF-8/SHA-256, deterministic ordering and bounded errors. New release-scoped metadata preserves legacy bootstrap clients.
- Reviewed exact evidence eligibility, uncertainty/abstention precedence, rational scores/ties, readiness locks and honest exhaustion. Mira's available fresh practice/reassessment trace ends at 0.5 after three correct new responses, not readiness or a learning claim.
- Frozen [IndexedDB state machine](browser_storage.md): atomic revision checks, pending focus/trigger snapshots, refresh/retry, reset/new UUID, stale responses, cross-tab conflicts and session-only fallback. Fourteen browser scenarios are defined; actual IndexedDB/browser implementation remains Phase 3.
- Frozen [evaluation packet](../evaluation/readme.md): 4 training/8 development/12 public synthetic final-audit cases with separate assumptions/annotations, hashes and split integrity checks; six future-catalog/fixture-DAG blueprints. No production diagnosis output generated labels. Cases were visible in review, not blind or evidence of generalization. No evaluator or benchmark ran.
- Actual local verification: lint/format, schema/manifest, graph/catalog/profile/split checks passed; 68 tests passed and 5 isolated SQL checks skipped locally. Node independently passed nine canonical/hash/storage vectors and five release hashes. [Review evidence](evidence/phase0_review.json). CI now runs the new checks with real isolated PostgreSQL and existing browser regressions.
- Original-content license remains unselected; educator validation is not claimed. No new infrastructure, billing, production migration or activation was performed.
- Next: Phase 2 pure replay/eligibility/estimation/diagnosis/plan services, versioned publication, and real offline evaluator. Reuse frozen DTOs/fixtures; do not mark route integration, saved progress or measured model quality complete.

### Phase 2 completion — 20 November 2026

- **Passed offline gate:** pure release validation, grading/replay, dedup/order/clock/catalog checks, semantic identity, first-response eligibility, exact rational estimates, bounded DAG paths/candidate ranking, abstention/evidence requests, constrained plans, exhaustion and fixed evidence templates. The CLI emits a validated AnalysisBundle; new HTTP routes are not yet activated.
- **Source:** fc71e487c0e1261928dbe1217a32263f36c255b9 contains the final measured implementation. Its source-file hashes match committed bytes after LF normalization; the v2 manifest records pending documentation/prior-run artifacts as a dirty delivery tree. The initial clean-tree v1 remains archived; v2 repeats the exposed audit after a Windows CLI encoding correction without policy tuning. [Run manifest](../evaluation/results/phase2-v2/manifest.json) records environment, source/input/output hashes, fixed seeds and exposure. No frozen curriculum/config/schema or legacy Phase 1 payload changed.
- **Evaluation:** 4 training cases fit the global rate (13/23 eligible correct, smoothed 5/9); eight development and twelve public final-audit cases measured separately. Final audit: 50 predictions, 30 correct/20 incorrect, thirteen excluded events; concept log loss/Brier 0.640114/0.223396 versus global 0.677044/0.241975. Both diagnosis methods find the same two labeled gaps, answer 2/12 cases and make zero false diagnoses on four no-gap controls. Three plan comparators each emit 25 valid items across twelve valid plans, three distinct reassessments and correct exhaustion on four annotated controls. No comparator diagnosis/plan superiority or real learning gain is claimed. [Model card](../evaluation/model_card.md).
- **Robustness:** independent arithmetic/metric oracles, 64 six-question outcome patterns, replay/conflict/reference/clock failures, no-hint rescue, secondary tags, supported thresholds, seed-anchored failed practice, reassessment freshness/runs, graph errors/ties/depth and outside-radius parent locks. Four separately versioned fixture-only graph/tag variants do not expand reviewed curriculum or metric denominators. Browser/HTTP chunked full-analysis behavior remains Phase 3.
- **Actual checks:** 185 local tests passed, five isolated SQL checks skipped locally, one pre-existing Starlette/httpx deprecation warning. Ruff/format, frozen artifacts/content/splits and Node hash conformance pass. The saved benchmark recomputes byte-for-byte with zero retained state/invariant failures. CI runs isolated PostgreSQL/browser regressions plus saved-result reproduction. [Local evidence](evidence/phase2_review.json).
- **Boundary:** the compatible byte-package constructor is ready for a canonical repository adapter; publication, analysis-release pointer/HTTP admission/quota wiring, browser storage and live activation are Phase 3 integration work. No provider migration, service, payment, dependency, deployment or visitor persistence was introduced. Runtime Phase 1 behavior remains compatible.
- **Next:** implement the first three Phase 3 tasks together: publish a new immutable compatible release while retaining legacy routes, expose full-analysis metadata/replay with bounded admission and shared quotas, then build/test the IndexedDB pending/acknowledged loop and deploy it on the existing free topology.

### Phase 3 completion — 20 November 2026

- **Passed live gate:** [guided demo](https://learngraph-ai-web.vercel.app/learn), in two fresh independent Chromium browsers. Mira starts with a seed-based supported gap, receives two fresh practices and a different same-skill reassessment, and ends at 0.5/developing with exhausted questions. Seed evidence 0/3 → current evidence 3/6 correct; no mastery or learning claim. Refresh restores accepted history; reset affects only the local sandbox. [Actual proof](evidence/phase3_live.json), [desktop](evidence/phase3_live_desktop.png), [mobile](evidence/phase3_live_desktop_mobile.png).
- **Published data:** new immutable row learngraph-review-v1, compatible release hash ebd81f72e1bf622e4787e69a5bb93d96f5a084cf1b0246895c50b5a780f7ba80, package hash edfb6e59ca36d9d6d57af5ba3b35602e7addb5f086a4aa05d364516d78b4f76b. Five raw artifact byte strings plus the actual measured synthetic summary round-trip through JSONB. Four profile projections/twelve questions/two lessons omit future grading feedback. Repeated owner verification and restricted runtime verification passed. Legacy phase1-v1/hash is unchanged. No schema migration or visitor database write.
- **API:** new release pointer/scoped profile/seed routes, POST analyze and measured evaluation route compose the pure engine with byte/schema bounds, shared quotas, safe errors, explicit receipt time and one response bundle. Health reports phase3; /ready retains the legacy release_id while checking both configured packages. Unsupported analysis versions return 409; old routes preserve their shapes.
- **Browser:** generated strict protocol types/schema, independent hash-vector conformance and request/bundle/cache validation; IndexedDB transactions commit pending before network, atomically acknowledge, and compare observed records on mutation. Refresh/manual retry preserves the complete snapshot; reset changes generation; profile/version/tab conflicts and delayed responses cannot overwrite newer history. BroadcastChannel is advisory; unavailable/blocked/failed storage requires an explicit isolated session-only choice. Invalid records are preserved for export/reset.
- **Actual checks:** 192 backend tests passed locally; six isolated SQL tests skipped locally and pass in CI. Twenty-three Chromium tests pass, covering the learning loop, two contexts/tabs, retries, mismatches, reset/profile switch in flight, failed/blocked storage, corrupt caches, version isolation and revision overflow. Ruff, type/lint/build, frozen/generated artifacts and exposed regression reproduction pass. [Source CI 44759575477](https://github.com/Pranjaltyagi76/LearnGraphAI/actions/runs/44759575477) passed backend/frontend including PostgreSQL 17 and browser tests.
- **Deployment:** exact tested source 24826440aa9e2eab076b93a39beede64d6525001; API dpl_7BHbv5GpXZY8fXBpbUmyXm4iCw7J and web dpl_6Sj1MYrhVL7d9MLu7XpcvdeDwQSM are READY on the existing production aliases. API was verified before frontend release. No new package, plan, service, payment or paid monitoring was added. [Release evidence](evidence/phase3_release.json) records source/stored hashes, TLS/grants, versions, five public analysis reservations and verification scope. Provider deployment-specific error scans found no matching error logs; no drains are configured.
- **Benchmark:** [phase3-regression-v1](../evaluation/results/phase3-regression-v1/manifest.json) binds the new API sources and reproduces unchanged baseline metrics. It is another exposed regression replay, not an independent final audit or policy change. Older Phase 2 runs remain archived and require their pinned implementation for strict hash checks.
- **Next:** Phase 4 full content/UI. Four contrasting profiles and basic evidence/plan/timeline views are already delivered; the remaining sixty questions, full learner experience, comprehensive keyboard/contrast audit and later release/rollback/failure gates remain open.

### Phase 4 completion — 21 November 2026

- **Content gate:** [full review](../curriculum/full-review.md) and [actual checks](evidence/phase4_content.json) cover 72 original distinct questions, 12 lessons, all twelve concepts and four contrasting versioned seeds. The original fourteen slice activities are preserved. Thirteen new trusted output traces and all twelve two-practice/distinct-reassessment workflow fixtures pass. Engineering review is not independent educator validation.
- **UI gate:** the deployed dashboard exposes graph/list, named unknown/early/ready states, diagnosis paths/event links, a provenance-filtered timeline, prerequisite locks and honest before/current reassessment. A changed focus blocks submission until reanalysis. Explicit old-release navigation reopens separate saved history without migration. Recorded examples are versioned, read only and API-independent; methodology discloses policy and limits.
- **Checks:** [source CI 44873406511](https://github.com/Pranjaltyagi76/LearnGraphAI/actions/runs/44873406511) passed 213 backend tests including six isolated SQL checks and all 32 Chromium tests. Local backend count was 207 with six SQL skips. Initial Linux code-scroll focus failure was fixed; manual review also fixed group semantics and mobile navigation. [CI evidence](evidence/phase4_ci.json), [local evidence](evidence/phase4_local.json).
- **Actual production:** [final public proof](evidence/phase4_live_v2.json) passes metadata/projection/CORS, full coverage, retained slice, real practice/reassessment, refresh/reset and two independent browsers. Mira ends at 3/6 correct, 0.5/developing, with exhausted questions; no learning claim. [Final desktop](evidence/phase4_final_desktop.png), [mobile](evidence/phase4_final_desktop_mobile.png). The initial run/captures remain preserved.
- **Accessibility:** eight final production scans across four routes/two sizes found no violations. The remaining SVG-background uncertainty was resolved with [actual rendered colors and keyboard list review](evidence/phase4_graph_accessibility.json): minimum text ratio 6.2749:1 and arrow ratio 3.7294:1. This is targeted engineering review, not complete assistive-technology conformance.
- **Publication/deployment:** active full-v1 package hash `1945410f663981ced5151e4a1c95009d8295712a7c3578af12bfb1126b857475`; old rows unchanged. [Runtime TLS/grants/hash proof](evidence/phase4_database.json), [release record](evidence/phase4_release.json). Both final deployments are READY at source `489c38fd8636a7699fb4749843eb9dddfbc37565`: API `dpl_FpoNGHyQQKrxqbsKTXx3JwQdtSM4`, web `dpl_4VwzFqJtRUhJbq9oSXPChRdLF3ob`. API readiness/pointer passed before web release. Same two Hobby projects/Supabase Free, no payment/new service/runtime dependency. Ten analysis reservations total across initial/final five-request browser runs; no automatic POST retries.
- **Measurement boundary:** [Phase 4 regression](../evaluation/results/phase4-regression-v1/manifest.json) reuses the original exposed two-concept audit with unchanged metrics. Full-v1 intentionally publishes no incompatible quality summary; the endpoint returns 404. Full release, quota/outage/cold/load, rollback/restore and broader independent quality checks remain Phase 5.
- **Delivery:** source fixes are separate owner-authored commits; this final evidence/documentation handoff does not change runtime code. No force-push or assistant co-author.

### Phase 5 in progress — 21 November 2026

Full-track audit inputs frozen before first measurement (12/12/24 groups), measured and reproduced with unchanged policy; unfavorable test prediction losses retained. Maximum 100-seed/200-visitor local compute measured. Real pause drill confirmed 503, preserved pending/refresh and static examples; first coordination window expired before provider resume, so failed run retained and a longer observation rerun is underway. Real hosted hashes/permissions/atomic limits/secret scan passed. First new CI run passed 214 tests but caught the recovery fixture's tuple row factory; corrected to the production adapter's dict-row contract. Final CI, rollback/promotion, public quota recovery, resource review and acceptance mapping remain pending.

### Phase 5 completion — 21 November 2026

- **Accepted scope:** owner explicitly chose “Accept engineering-reviewed synthetic-demo scope; defer human content validation.” Requirements/PROJECT/acceptance record now reflect this bounded portfolio release, without inventing human review. [Requirement mapping](release_acceptance.md), [operator recovery runbook](recovery_runbook.md).
- **Source/CI:** runtime candidate `0c56e86ba7ad63d43a8b8ed8b36abdf9601a7808`, [CI 44916553094](https://github.com/Pranjaltyagi76/LearnGraphAI/actions/runs/44916553094): 215 backend tests including eight real PostgreSQL checks, 32 Chromium tests, frozen/gen inputs and both audit reproductions. Local: 207 passed/eight SQL skipped; initial tuple-row fixture failure retained and corrected to the real adapter contract.
- **Quality:** separately committed input freeze `4b1ffe3` before first measurement; disjoint 12/12/24 learner groups, reused items/families and implementation exposure disclosed. [Full audit](../evaluation/results/phase5-full-v1/report.md): 659 eligible test predictions, six exclusions; concept proper losses worse than global. Diagnosis policies tie on sixteen constructed gap cases. No parameter tuning, learning gain, blind/student validation or superiority claim. Historical two-concept regression remains archived/reproducible.
- **Actual failure recovery:** real Supabase pause produced controlled 503; pending response survived refresh and examples remained read only. [Successful recovery](evidence/phase5_outage_v3.json) retried the exact snapshot once after resume. Short coordination timeout and test-output cleanup race are retained as failed harness attempts; stable ignored coordination and a fifteen-minute window resolve them. [Real 429 recovery](evidence/phase5_http_quota_v2.json) passes after an initial post-restore 503 was preserved. No automatic POST retry or paid bypass.
- **Database/security:** [post-resume hosted audit](evidence/phase5_hosted_final.json) passes thirteen checks: three immutable source/stored hashes, TLS/effective least privilege, exact ten admissions in twenty attempts across four connections, global denial without partial increments, removed temporary buckets and actual-secret scans. Clean empty-database reconstruction and missing-table 503/transactional recovery passed in isolated PostgreSQL 17; no production data/table was destroyed. Three real pause/resume cycles finished healthy. Expected INFO for absent private quota-table policies is intentional deny-by-default access, documented with its linter link.
- **Rollback/release:** both public aliases moved to immediate previous compatible deployments; actual full/retained analyses passed, then candidate API/web were promoted back. [Rollback probe](evidence/phase5_rollback_probe.json), [release record](evidence/phase5_release.json). Final READY API `dpl_Ej3GCtPc4Z1BFnJcEh6qjK5PEjct` and web `dpl_59XirbEJKgS3ahbnnyB8X6YnXcCm` share the tested source. Production secrets/content/policy were unchanged. Git automatic deployment linkage remains unconfigured.
- **Measured resources:** [maximum-history core profile](evidence/phase5_compute_v2.json): 100 seed/200 visitor events, p95 24.42 ms over 100 measured samples after five warmups. [Public low-volume profile](evidence/phase5_public_profile.json): eight analyses/concurrency two, p95 440.65 ms; eight fresh desktop/mobile-viewport pages max 1.75/1.77 s usable controls. [Provider cold/hot groups](evidence/phase5_provider_final.json) retain two cold/fifty-eight hot invocations and observed peak 216 MB of 2048 MB. Reported pruned API artifact 12.15 MB; owner/evaluation/migration/data/test/env inputs excluded, runtime dependencies unchanged. Small samples are not capacity/SLO/cold-grading guarantees.
- **Final live gate:** [two-browser proof](evidence/phase5_live.json), [desktop](evidence/phase5_live_desktop.png), [mobile](evidence/phase5_live_desktop_mobile.png), [SVG contrast/keyboard review](evidence/phase5_graph_accessibility.json). Entire real practice/reassessment, refresh/reset, isolation, full/retained projections, eight public accessibility scans and actual static fallback pass.
- **Free boundary:** CLI independently confirmed active Hobby; Supabase Free/Healthy. Same two projects/subdomains, 11.4 MB database. No paid feature/service/payment/trial credit/keepalive. Historical observability query requiring payment was not pursued; included recent metrics used. Remaining whole-account monthly allowances unavailable, never fabricated. P0 is a finite synthetic engineering release; real educational validation and optional P1/P2 are deferred.


### Phase 6 completion — 22 November 2026

- **Presentation gate:** rewritten [README](../readme.md), actual module/data-flow [architecture](architecture.md), credential-free versus live [setup](setup.md), [portfolio guide](portfolio.md), screenshots and a real [captioned hosted walkthrough](walkthrough.md). Final MP4 is 173.68 seconds (2:54 rounded), 1,666,218 bytes; local encoding adds a lower caption band, without inventing UI behavior. Four real analysis responses returned 200, demonstrating two fresh practices, distinct reassessment, 3/6 correct / 0.5 developing with exhaustion and saved history after refresh. Frame inspections and full decoding passed.
- **Complete exposed slice:** public `/evaluation` is static, read only and generated from the frozen full-track test summary after verifying its saved artifact hash. Source/manifests/reproduction commands and limits are inspectable; worse concept log loss/Brier remain prominent. The immutable SQL full-v1 package and its unpublished API evaluation endpoint are unchanged. Existing local JSON export is documented as inspection-only; no import or server backup is implied.
- **Actual checks:** lint/typecheck/build, generated summary check, both exact audit reproductions, and all 36 local browser tests passed. [Source CI 44991713877](https://github.com/Pranjaltyagi76/LearnGraphAI/actions/runs/44991713877) passed backend/frontend with real isolated PostgreSQL. [Eight public page/viewport scans](evidence/phase6_public.json) passed with zero reported violations, API calls or page exceptions; keyboard table focus and mobile document bounds passed. Actual ignored credential values/passwords matched against 234 source/media/build files with zero matches. Repository Markdown links and capture/script/artifact hashes passed. These checks are bounded, not assistive-technology certification or student validation.
- **Review fixes retained:** the first hosted scan found low-contrast inherited landing labels. They were darkened/enlarged and desktop/mobile checks added. Initial video assertions passed, but visual review rejected oversized captions over the UI; explicit subtitle resolution fixed the caption band. [Failed scan](evidence/phase6_public_initial.json) and [initial capture review](evidence/phase6_capture_initial.json) remain; the earlier media stays locally ignored rather than being published as the final tour.
- **Deployment:** runtime source `3801878772b9e0e0173e4764f04eadb98c8fe136`; web `dpl_FpTVaKghnp23kW72xuftj5FvHSRQ` READY on the existing public alias. API `dpl_Ej3GCtPc4Z1BFnJcEh6qjK5PEjct` and all canonical packages/settings/secrets remain unchanged. Official CLI independently confirmed Hobby and used the basic plan-default builder. No new provider, payment, paid feature, storage product, quota bypass or keepalive. [Release binding](evidence/phase6_release.json) distinguishes the application source, CI, media delivery and preserved failed attempts. No new latency/capacity claim was measured.
- **Next:** Phase 6 presentation gate is closed. Optional CSV import, accounts, real mentor access, feedback collection, human educational validation and P2 research remain separately scoped; none is silently exposed. The strict ₹0 budget and owner-only Git identity remain in force.
