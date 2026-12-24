# LearnGraph AI

**Find the concept behind the mistake.**

**Live deployed app:** [https://learngraph-ai-web.vercel.app](https://learngraph-ai-web.vercel.app)

An explainable learning-diagnostics portfolio demo: answer a question, inspect observed correctness and prerequisite evidence, practice, then reassess with a different question. Next.js + FastAPI + PostgreSQL; deterministic analysis, no LLM or paid API.

[Live learning loop](https://learngraph-ai-web.vercel.app/learn) · [Class overview](https://learngraph-ai-web.vercel.app/class) · [Recorded examples](https://learngraph-ai-web.vercel.app/examples) · [Measured audit](https://learngraph-ai-web.vercel.app/evaluation) · [Methodology](https://learngraph-ai-web.vercel.app/methodology) · [Captioned walkthrough](context/walkthrough.md)

**Status, 22 November 2026:** P0 is accepted through Phase 5 under the owner-approved **engineering-reviewed synthetic-demo scope**. Phase 6 adds portfolio presentation and a read-only measured evaluation view. Human content validation is deferred. No student learning, calibrated mastery or causal diagnosis is claimed. [Acceptance](context/release_acceptance.md) identifies evidence and limits; [roadmap](context/phasewise_roadmap.md) records the Phase 6 exit gate.

![28-second loop cut from the captioned walkthrough: landing, Mira's supported base-case gap and its evidence, the 3/6 developing result, Arjun's highlighted upstream path, the class overview and the measured audit](context/evidence/walkthrough-2026-12/walkthrough.gif)

A 28-second loop cut, without retouching, from the **2:40 captioned hosted walkthrough** of the December 2026 release ([how it was cut](context/walkthrough.md#readme-gif)); [watch the full video](context/evidence/walkthrough-2026-12/walkthrough.mp4), the [60-second cut](context/evidence/walkthrough-2026-12/walkthrough-60s.mp4) or read the [captions and capture record](context/walkthrough.md). This is synthetic demonstration history, not a student result. [Green source CI](https://github.com/Pranjaltyagi76/LearnGraphAI/actions/runs/44991713877) and 36 passing browser tests support the Phase 6 release; the December 2026 polish release adds six more (42 total).

## Try it in two minutes

1. Click **Try the 2-minute demo** (Mira), then **Analyze this learner**. The guided checklist above the graph tracks each step from accepted evidence.
2. Inspect her graph/list, eligible response counts and supported base-case hypothesis. **Inspect diagnosis evidence** lists the actual responses behind it, each linked to the timeline; upstream paths (try Arjun) are drawn on the graph.
3. Complete two fresh practice questions, then the different same-skill reassessment. Wrong answers remain wrong; retries do not create observations.
4. Compare seed/current counts. Even three fresh correct answers leave this example at **3/6 correct, 0.5 smoothed observed correctness, developing**, with the question pool exhausted. This does not prove learning.
5. Refresh to recover local history; explicitly recheck before continuing. **Download learning plan (.md)** for a readable summary, export the raw local JSON, or reset only this browser’s profile.

Explore **Arjun** for an upstream gap, **Leena** for early/unknown evidence, and **Kabir** for ambiguity. The read-only [class overview](https://learngraph-ai-web.vercel.app/class) compares all four on one concept map. The four profiles are product examples, not benchmark test learners.

No registration or personal information is needed. Pending and accepted events stay in browser-local IndexedDB; the API receives bounded history for computation but does not store visitor answers. Different browsers/releases have separate sandboxes. Storage can be evicted; export is not a server backup, and JSON import is not implemented.

## What is implemented

| Area | Actual P0 scope |
| --- | --- |
| Curriculum | 12 recursion/introductory-DP concepts, 17 scoped prerequisite edges, 72 distinct questions and 12 lessons. |
| Analysis | Catalog-owned grading, deterministic replay/deduplication, smoothed correctness, unknown/early/supported evidence, bounded diagnosis and constrained plans. |
| Experience | Four profiles, SVG graph/list with highlighted hypothesis paths, readable diagnosis evidence, guided demo steps, evidence timeline, prerequisite locks, real practice and distinct reassessment, explicit exhaustion, Markdown plan export and a read-only synthetic class overview. |
| Recovery | Pending snapshots, manual retry, refresh/reset, tab conflict checks, explicit session-only mode, API-independent examples. |
| Hosting | Two Vercel Hobby projects and Supabase Free; included subdomains, no paid fallback or keepalive. |
| Verification | Backend/isolated SQL/browser CI, bounded public checks, actual quota/outage recovery and compatible rollback. |
| Deferred | Human content validation, real students, accounts, imports, real mentors, production BKT, DKT/EdNet, hosted training and LLM wording. An offline BKT comparison and a [varied synthetic data set](evaluation/varied_data_protocol.md) for future prediction experiments exist as research only. |

## Architecture

```mermaid
flowchart LR
  Browser["Next.js · learner UI"] <-->|"pending / accepted synthetic events"| Local["Browser IndexedDB"]
  Browser -->|"bounded versioned history"| API["FastAPI · deterministic replay"]
  API -->|"restricted pooled TLS"| DB["Supabase · immutable releases + atomic quotas"]
  API -->|"one consistent analysis bundle"| Browser
  Audit["Offline frozen evaluator"] -->|"checked measured summary"| Pages["Read-only examples / audit pages"]
```

[Actual modules](context/architecture.md) · [System design](context/system%20design.md) · [API/event contracts](contracts/protocol.md) · [Browser storage](context/browser_storage.md)

## Measured results, including the unfavorable ones

The [full-track report](evaluation/results/phase5-full-v1/report.md) uses **12 training groups / 12 development cases / 24 test cases**, with **659 eligible test predictions** (592 correct, 67 incorrect; six excluded events). Only preceding history predicts each response; the global baseline is fitted on training responses only.

| Test baseline | Log loss ↓ | Brier ↓ | ROC AUC ↑ | Average precision ↑ |
| --- | ---: | ---: | ---: | ---: |
| Global rate | 0.415177 | 0.119409 | 0.500000 | 0.898331 |
| Per-concept smoothing | 0.540454 | 0.175670 | 0.926243 | 0.984753 |
| Offline BKT (research, [protocol](evaluation/bkt_protocol.md)) | 0.399609 | 0.113362 | 0.928184 | 0.985068 |

**Per-concept smoothing is worse on prediction losses despite better ranking.** An offline BKT model, with its protocol committed before fitting, beats both baselines on this test split, but [the result is fragile](evaluation/results/phase7-bkt-v1/report.md): fits that explain the tiny training split almost equally well give test log loss from 0.315 to 0.459, and BKT is worse than smoothing on development. A [rerun on more varied synthetic data](evaluation/results/phase7-bkt-varied-v1/report.md) (2,242 training responses, 1,667 test predictions) is stable: shared BKT beats both baselines on all four metrics, with test log loss 0.638755 against 0.651639 for smoothing and 0.665766 for the global rate. The margin is small next to the simulator's own true probabilities (0.533192), and the fitted learning rate is zero. A [difficulty-aware logistic model](evaluation/results/phase7-difficulty-v1/report.md) ([protocol](evaluation/difficulty_protocol.md)) does better still: adding catalog difficulty helps slightly (0.635419 → 0.631682), and an ability proxy from other concepts brings test log loss to 0.605965, beating BKT on all four metrics. The simulator uses difficulty and cross-concept ability directly, so this shows recovered simulator structure, not real-world accuracy. The production estimator is unchanged. Diagnosis methods tie on small constructed labels. Public inputs were frozen before measurement with the implementation already known; item families are reused across disjoint learner groups. These are assumption checks, not blind, educator-validated or real-world accuracy results. No policy was tuned to remove the unfavorable outcome. [Model card](evaluation/model_card.md) records interpretation and limits; the original two-concept audit remains separate.

## Reproduce locally

Tested toolchain: Node.js 24.18.0, Python 3.12.10, uv 0.12.23. Dependencies are locked separately; no AI key or database is needed for offline analysis, evaluation, or recorded pages.

From `backend/`:

```powershell
uv sync --frozen --group dev --python 3.12
uv run --frozen python -m scripts.analyze --release learngraph-full-v1 --profile demo_base_cases --explain
uv run --frozen python -m scripts.evaluate_full --check ../evaluation/results/maintenance-2026-12-full-v1
uv run --frozen python -m scripts.evaluate --check ../evaluation/results/maintenance-2026-12-regression-v2
uv run --frozen pytest -q
```

From `frontend/` on first setup:

```powershell
npm ci --no-fund --no-audit
Copy-Item .env.example .env.local
node scripts/generate-evaluation.mjs --check
npm run lint
npm run typecheck
npm run build
npm run start
```

Open `http://127.0.0.1:3000/examples` or `/evaluation`. Preserve existing environment files when returning to a checkout. For browser checks, stop the manual server, install Chromium with `npx playwright install chromium`, then run `npm run test:e2e`. The suite starts a labeled loopback contract fixture. Real SQL tests require an isolated local `_test` database; CI supplies PostgreSQL 17.

[Complete setup and troubleshooting](context/setup.md) explains the database-backed loop, restricted credentials, all three immutable packages and owner/runtime separation. [Database setup](backend/migrations/readme.md) and [source recovery](context/recovery_runbook.md) own migration/publication commands. Legacy routes and the retained two-concept release remain compatible; `/ready` uses its legacy release ID while `/api/v1/demo/release` identifies the full analysis release.

## Free hosting and honest failure states

Recurring service budget: **₹0 / $0**. The existing Vercel Hobby/Supabase Free setup uses no payment setup, paid AI, purchased domain, auto-top-up, expiring-credit dependency or keepalive. These are dated observations, not unlimited usage or permanent provider promises. Application quotas do not guarantee provider allowances cannot be exhausted.

Live analysis can stop on quota/dependency failure or inactivity pause. Keep pending work and retry manually after recovery; use clearly labeled recorded examples and the audit meanwhile. [Deployment](context/deployment.md), [recovery](context/recovery_runbook.md) and [actual resource measurements](context/performance_review.md) explain the trade-offs. Git pushes currently do not automatically deploy; verified source is explicitly released to the matching project with its configured build root.

Before showing the demo, run the manual readiness check from `backend/` (standard library only, no credentials). It checks the public pages, `/health`, `/ready`, the release pointer and CORS, then sends one live analysis for Mira and confirms her recorded evidence. If the database is paused, it prints where to resume it; never schedule it as a keepalive.

```powershell
uv run --frozen python -m scripts.demo_check
```

After resuming Supabase, add `--wait-minutes 10` to poll `/ready` until the database answers.

## Project documentation

| Document | Purpose |
| --- | --- |
| [Portfolio](context/portfolio.md), [walkthrough](context/walkthrough.md) | Reviewer route, actual screenshots/recording, transcript and defensible claims. |
| [Requirements](requirement.md), [PROJECT.md](PROJECT.md) | Stable acceptance IDs and approved detailed specification/algorithm defaults. |
| [Roadmap](context/phasewise_roadmap.md), [AGENTS.md](AGENTS.md) | Current gate, handoff, identity and development policy. |
| [Architecture](context/architecture.md), [system design](context/system%20design.md) | Actual modules, diagram, data/state/service boundaries. |
| [Setup](context/setup.md), [deployment](context/deployment.md), [recovery](context/recovery_runbook.md) | Reproduction, zero-cost release, rollback and source restore. |
| [Performance](context/performance_review.md), [benchmark](context/benchmark.md), [model card](evaluation/model_card.md) | Measurements, protocols, unfavorable outcomes and limits. |
| [Content review](curriculum/full-review.md), [protocol](contracts/protocol.md), [storage](context/browser_storage.md) | Content engineering checks, versions/hashes/errors and local recovery. |
| [Acceptance](context/release_acceptance.md), [Phase 5 evidence](context/evidence/phase5_release.json) | Requirement mapping and actual deployed operations. |

Repository: [Pranjaltyagi76/LearnGraphAI](https://github.com/Pranjaltyagi76/LearnGraphAI). Commits use the owner’s configured identity.

## License

[MIT](LICENSE) © 2026 Pranjal Tyagi. The license covers this repository's code and its original curriculum content (questions, lessons and synthetic profiles). Dependencies installed from npm or PyPI keep their own licenses; third-party resources linked from the documentation keep their own terms.

Release `learngraph-full-v1` records `license_status: "not_licensed"` on each activity because that was its status when the release was frozen on 21 November 2026. The field belongs to the frozen v1 contract and the hashed release, so it is left unchanged; the repository license applies from 22 December 2026.
