# A two-to-three-minute walkthrough

This is a real, silent screen recording of the public synthetic demo, with burned-in descriptive captions and a separate WebVTT transcript. No mocked API, altered learner result, stock UI, invented student, or voice impersonation is used. The capture manifest below records the actual date, source, request statuses, release identity, duration and file hashes.

[Watch the captioned MP4](evidence/phase6_walkthrough.mp4) · [WebVTT captions](evidence/phase6_walkthrough.vtt) · [Capture manifest](evidence/phase6_capture.json) · [Live demo](https://learngraph-ai-web.vercel.app/learn)

The script deliberately selects authored correct answers to demonstrate the interface. That is a controlled product tour, not an assessment of a person or an experiment showing learning. It makes four explicit live analysis submissions: initial analysis, two practices, and one different reassessment. It does not automatically retry, bypass quotas, reset another user’s history, or mutate canonical seeds.

**Final capture, 22 November 2026:** 173.68 seconds (2:54 rounded), H.264 MP4, 1,666,218 bytes, 1364×1020 including the separate lower caption band. Recorded actions span 164.08 seconds; the encoded file also includes recorder startup/closing overhead. Source is `3801878772b9e0e0173e4764f04eadb98c8fe136`, web deployment `dpl_FpTVaKghnp23kW72xuftj5FvHSRQ`. All four live submissions returned 200. Frames at 105 and 143 seconds were visually inspected; captions fit below the source viewport. [Release binding](evidence/phase6_release.json) hashes the video, captions and images. [Initial review](evidence/phase6_capture_initial.json) records the rejected oversized subtitle treatment; the final recording replaces it.

## Walkthrough transcript

Chapter timestamps in the [VTT](evidence/phase6_walkthrough.vtt) and [manifest](evidence/phase6_capture.json) come from actual capture timing. Nominal pacing below totals about 2 minutes 44 seconds; provider latency may alter the measured duration.

| Approximate time | What to inspect | What it demonstrates |
| --- | --- | --- |
| 0:00–0:10 | Landing page | Synthetic demo, no account/LLM; live loop and measured results entry points. |
| 0:10–0:25 | Mira, then Analyze this learner | Immutable seed and an explicit live, server-graded analysis. |
| 0:25–0:40 | Graph/list and diagnosis evidence | Twelve concepts, instructional prerequisites, hypothesis supported by real response IDs. |
| 0:40–1:16 | Two fresh base-case practices | Different authored activities and visible catalog feedback. |
| 1:16–1:34 | Distinct same-skill reassessment | A different question after practice, rather than a memorized retry. |
| 1:34–1:50 | Counts and exhausted pool | Seed 0/3 → current 3/6 correct; smoothed correctness 0.5, still developing. No learning claim. |
| 1:50–2:02 | Refresh | Three accepted local events recover; saved analysis requires explicit recheck. |
| 2:02–2:16 | Leena’s recorded example | Early/unknown evidence, API-independent and clearly read only. |
| 2:16–2:34 | Measured audit | Concept smoothing loses on log loss/Brier; prediction, diagnosis and product examples have different scopes. |
| 2:34–2:44 | Methodology/free-hosting boundary | Browser storage, bounded quotas, no paid fallback, deferred human validation and P1 features. |

## Screenshots

![Actual landing page](evidence/phase6_landing.png)

![Live hypothesis with inspectable evidence IDs](evidence/phase6_evidence.png)

![Actual synthetic dashboard after distinct reassessment](evidence/phase6_dashboard.png)

![Recorded full-track benchmark comparison](evidence/phase6_evaluation.png)

[Mobile benchmark capture](evidence/phase6_mobile.png) verifies a real 390-pixel viewport. The table scrolls within its named, keyboard-focusable region; the document itself does not overflow. These selected captures do not establish complete accessibility conformance.

## Recreate the capture

Install the locked frontend development dependencies and Chromium as in [setup.md](setup.md). Install local `ffmpeg`/`ffprobe` if unavailable; no hosted video or paid service is required. After source CI and the existing production alias are verified, from `frontend/`:

```powershell
node scripts/capture-portfolio.mjs
```

Run once in a fresh browser and preserve previous artifacts before deliberately rerunning. The recorder asserts all four analysis responses, distinct question IDs, exact before/current counts, refresh recovery, no browser exceptions, no mobile document overflow, and a 120–180-second encoded video. A failed live request fails the recording instead of showing a fabricated result. It uses the normal shared quota; stop and wait on denial or unavailability.

The raw Chromium video stays in ignored `frontend/.vercel/phase6-recording/`. Local H.264 encoding preserves screen content, adds a dedicated lower caption band, and drops no steps to shorten the tour. The checked-in MP4 is a delivery artifact; its recorded hashes identify these captures, not arbitrary future executions.

Public presentation verification is separately reproducible with `node scripts/verify-portfolio.mjs` from `frontend/`. Its [eight real hosted page/viewport scans](evidence/phase6_public.json) passed with zero reported violations or page exceptions. It consumes no analysis reservations. API aborts in that script are local browser failure fixtures; the actual provider pause/recovery evidence remains in Phase 5.
