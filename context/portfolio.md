# Portfolio guide

Phase 6 presentation scope, 22 November 2026. The accepted product is an **engineering-reviewed synthetic demo**. Human content validation remains deferred. Start at the [live loop](https://learngraph-ai-web.vercel.app/learn), [recorded examples](https://learngraph-ai-web.vercel.app/examples), or [measured audit](https://learngraph-ai-web.vercel.app/evaluation).

## A reviewer’s route

1. Follow the [captioned walkthrough and transcript](walkthrough.md) for a two-to-three-minute tour.
2. Inspect the graph, actual evidence IDs, unknown/early states, and two practices followed by a different reassessment.
3. Read the [architecture](architecture.md), [local setup](setup.md), and [deployment/recovery procedure](deployment.md).
4. Reproduce the [full synthetic audit](../evaluation/results/phase5-full-v1/report.md). The concept baseline loses to the global baseline on log loss and Brier. Diagnosis methods tie on small authored labels.
5. Check [requirement acceptance](release_acceptance.md) and [operational proof](evidence/phase5_release.json). They distinguish tests, provider observations, assumptions, and limits.

## What this work demonstrates

- A complete Next.js → FastAPI → PostgreSQL path with deterministic replay and server grading.
- An instructional prerequisite DAG with inspectable hypotheses and explicit abstention.
- Browser-local pending/accepted transactions, refresh/reset, tab conflicts, and retry invariance.
- Shared atomic quotas, least-privilege runtime access, explicit unavailable states, and source-based recovery.
- Frozen evaluation inputs, training-only parameter fitting, raw per-case results, and honest unfavorable outcomes.
- A public read-only evaluation page generated from measured artifacts and usable without the API.

The UI uses an inline SVG and equivalent concept list, not a graph database or React Flow dependency. “AI” describes the diagnostic prototype; no LLM, hosted model training, or paid API is involved. It estimates observed correctness, not latent mastery or the probability that a prerequisite caused a mistake.

## Screenshots and recording

The [walkthrough](walkthrough.md) identifies the capture source, date, hashes, live requests, subtitles, and actual duration. Images show synthetic browser states, not a mockup or a student outcome. Earlier [Phase 5 desktop](evidence/phase5_live_desktop.png) and [mobile](evidence/phase5_live_desktop_mobile.png) images remain historical release evidence.

## A defensible resume description

> Built LearnGraph AI, an explainable learning-diagnostics prototype with a prerequisite graph, deterministic response replay, browser-local practice and distinct reassessment; deployed Next.js and FastAPI with PostgreSQL on free plans and published reproducible synthetic baseline comparisons.

Use exact metrics only with their sample/scope. Do not call synthetic diagnosis scores student accuracy, a change in correctness a learning gain, an automated scan accessibility certification, or free hosting an uptime guarantee. The benchmark is public and implementation-exposed, not a blind educational study. Code and original content are released under the [MIT License](../LICENSE); the frozen release's `not_licensed` activity field predates that choice (see the README license section).

## Optional P1 decisions

The complete exposed Phase 6 slice is the read-only measured evaluation view. Local JSON export already existed; it exports one synthetic sandbox for inspection, with no import, server backup, or portability guarantee. It may contain a pending snapshot or corrupt original record; never upload someone else’s data into it. Feedback is currently by owner/repository review, with no new collection endpoint or service.

CSV import, accounts, server-owned progress, and real mentor access remain deferred. They need a separate feature decision and complete provenance/schema/privacy or authentication/recovery/ownership/deletion/authorization tests before exposure. Phase 6 does not enable them implicitly. Optional P2 research remains separately scoped under the unchanged ₹0 budget.
