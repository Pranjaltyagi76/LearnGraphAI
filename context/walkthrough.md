# Captioned walkthroughs

## December 2026 walkthrough (current)

A real, silent screen recording of the public site after the December 2026 polish release, with burned-in descriptive captions and a separate WebVTT transcript. Same method as the Phase 6 capture below: no mocked API, overlays, altered results or voice. It shows the landing demo button, Mira's guided analysis and readable evidence, two practices and a distinct reassessment, the Markdown plan export, Arjun's highlighted upstream path, the class overview, the unfavourable audit and the methodology limits.

[Watch the captioned MP4](evidence/walkthrough-2026-12/walkthrough.mp4) · [WebVTT captions](evidence/walkthrough-2026-12/walkthrough.vtt) · [Capture manifest](evidence/walkthrough-2026-12/capture.json)

**Capture, 2026-12-22:** 160.04 seconds (2:40), H.264 MP4, 1,534,091 bytes, 1364×1020 including the lower caption band. Recorded from clean commit `ab4087a` against web deployment `dpl_NAEPmSaGkbTPXuPBcL1SMbu5wMtS`. Five explicit live analyses (Mira's initial analysis, two practices, one distinct reassessment; Arjun's initial analysis) all returned 200, with no automatic retry. The script asserts Mira's 0/3 → 3/6 developing result, the exhausted question pool, at least four completed guide steps, the downloaded plan's content, Arjun's `overlapping_subproblems → memoization` path, no browser errors and no mobile overflow on `/class`.

Chromium's video starts slightly after the script's clock. The script measures that lag from the first frame that changes after the diagnosis evidence is expanded (1.64 s on this capture) and shifts every caption by it. One frame per chapter was inspected and each matches its caption. A first take was discarded because its captions led the picture by about 1.4 s; the fix is commit `ab4087a`.

| Time | Caption |
| --- | --- |
| 0:00–0:08 | LearnGraph AI finds the concept behind a mistake. Synthetic learners, no account and no LLM. Start with the 2-minute demo. |
| 0:08–0:22 | Mira's history is synthetic and stays in this browser. One explicit, server-graded analysis; the guided checklist tracks each step. |
| 0:22–0:35 | Base cases 0/3 correct, function calls 3/3: a supported gap on base cases itself. Each supporting response links to the timeline. |
| 0:35–0:50 | Fresh practice 1: a distinct question, graded on the server. Retrying one would not add another observation. |
| 0:50–1:05 | Fresh practice 2: a distinct question, graded on the server. Retrying one would not add another observation. |
| 1:05–1:20 | A different same-skill reassessment. This scripted correct answer demonstrates the interface, not student learning. |
| 1:20–1:33 | Result: 3/6 eligible correct, 0.5 smoothed correctness, still developing. The question pool is exhausted; no mastery is claimed. |
| 1:33–1:41 | The current plan downloads as readable Markdown: evidence, hypothesis, next steps, limits and pinned versions. |
| 1:41–1:56 | Arjun's weakness is upstream: the graph highlights the path from overlapping subproblems to memoization. |
| 1:56–2:09 | A read-only class overview compares all four synthetic learners. No live request, accounts or student records. |
| 2:09–2:24 | The frozen audit reports that per-concept smoothing loses to a global baseline on log loss and Brier. The result is published unchanged. |
| 2:24–2:32 | Free hosting within quotas. Human content review, accounts and real mentors are deferred. Source and reproduction steps are public. |

![Arjun's highlighted upstream path, an actual frame from the video](evidence/walkthrough-2026-12/preview.jpg)

Screenshots from the same run: [landing](evidence/walkthrough-2026-12/landing.png) · [guide](evidence/walkthrough-2026-12/guide.png) · [evidence](evidence/walkthrough-2026-12/evidence.png) · [result](evidence/walkthrough-2026-12/result.png) · [path](evidence/walkthrough-2026-12/path.png) · [class](evidence/walkthrough-2026-12/class.png) · [class, 390 px mobile](evidence/walkthrough-2026-12/class-mobile.png).

To record a new one, from `frontend/` after CI and the production deployment are verified (it refuses to overwrite an existing folder):

```powershell
node scripts/capture-walkthrough.mjs walkthrough-YYYY-MM
```

It uses five shared-quota analyses; on any denial or failure it stops instead of showing a fabricated result.

### 60-second cut

[`walkthrough-60s.mp4`](evidence/walkthrough-2026-12/walkthrough-60s.mp4) is a 59.96-second cut of this video for sharing where 2:40 is too long: 1364×1020, H.264, 25 fps, no audio, 1.11 MB. Captions are burned in, with a matching [`walkthrough-60s.vtt`](evidence/walkthrough-2026-12/walkthrough-60s.vtt). It keeps every chapter except the second practice, which repeats the first one's caption. The practice and reassessment each show the question, the answer being checked and the graded result.

It is cut the same way as the GIF below: nothing is re-recorded or retouched, each segment stays inside one chapter, and the repaint frames are excluded. The script also confirms the output has no dark frames. [`short.json`](evidence/walkthrough-2026-12/short.json) records every segment and the hashes. To rebuild from `frontend/` (it refuses to overwrite):

```powershell
node scripts/make-walkthrough-short.mjs walkthrough-YYYY-MM
```

### README GIF

[`walkthrough.gif`](evidence/walkthrough-2026-12/walkthrough.gif) is a 27.55-second looping cut of this video, 800×598, 10 fps, 0.99 MB. Nothing is re-recorded or retouched. It uses eight segments from seven chapters, each keeping its own caption: landing, Mira's analysis, the diagnosis evidence, the 3/6 result, Arjun's path, the class overview and the audit. Practice, reassessment and the plan download appear only in the full video.

The video contains five short dark frames (0.1–0.4 s each) where Playwright's full-page screenshots repainted the recorded viewport. These are capture artifacts, not app behaviour. The script finds them by brightness and refuses any segment that includes one, so Mira's chapter is cut in two around the repaint at 10.40–10.64 s. [`gif.json`](evidence/walkthrough-2026-12/gif.json) records every segment, the excluded frames, and the source and output hashes. To rebuild from `frontend/` (it refuses to overwrite):

```powershell
node scripts/make-walkthrough-gif.mjs walkthrough-YYYY-MM
```

## Phase 6 walkthrough (archived, 22 November 2026)

This is a real, silent screen recording of the public synthetic demo, with burned-in descriptive captions and a separate WebVTT transcript. No mocked API, altered learner result, stock UI, invented student, or voice impersonation is used. The capture manifest below records the actual date, source, request statuses, release identity, duration and file hashes.

[Watch the captioned MP4](evidence/phase6_walkthrough.mp4) · [WebVTT captions](evidence/phase6_walkthrough.vtt) · [Capture manifest](evidence/phase6_capture.json) · [Live demo](https://learngraph-ai-web.vercel.app/learn)

The script deliberately selects authored correct answers to demonstrate the interface. That is a controlled product tour, not an assessment of a person or an experiment showing learning. It makes four explicit live analysis submissions: initial analysis, two practices, and one different reassessment. It does not automatically retry, bypass quotas, reset another user’s history, or mutate canonical seeds.

**Final capture, 22 November 2026:** 173.68 seconds (2:54 rounded), H.264 MP4, 1,666,218 bytes, 1364×1020 including the separate lower caption band. Recorded actions span 164.08 seconds; the encoded file also includes recorder startup/closing overhead. Source is `3801878772b9e0e0173e4764f04eadb98c8fe136`, web deployment `dpl_FpTVaKghnp23kW72xuftj5FvHSRQ`. All four live submissions returned 200. Frames at 105 and 143 seconds were visually inspected; captions fit below the source viewport. [Release binding](evidence/phase6_release.json) hashes the video, captions and images. [Initial review](evidence/phase6_capture_initial.json) records the rejected oversized subtitle treatment; the final recording replaces it.

### Walkthrough transcript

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

### Screenshots

![Actual landing page](evidence/phase6_landing.png)

![Live hypothesis with inspectable evidence IDs](evidence/phase6_evidence.png)

![Actual synthetic dashboard after distinct reassessment](evidence/phase6_dashboard.png)

![Recorded full-track benchmark comparison](evidence/phase6_evaluation.png)

[Mobile benchmark capture](evidence/phase6_mobile.png) verifies a real 390-pixel viewport. The table scrolls within its named, keyboard-focusable region; the document itself does not overflow. These selected captures do not establish complete accessibility conformance.

### Recreate the capture

Install the locked frontend development dependencies and Chromium as in [setup.md](setup.md). Install local `ffmpeg`/`ffprobe` if unavailable; no hosted video or paid service is required. After source CI and the existing production alias are verified, from `frontend/`:

```powershell
node scripts/capture-portfolio.mjs
```

Run once in a fresh browser and preserve previous artifacts before deliberately rerunning. The recorder asserts all four analysis responses, distinct question IDs, exact before/current counts, refresh recovery, no browser exceptions, no mobile document overflow, and a 120–180-second encoded video. A failed live request fails the recording instead of showing a fabricated result. It uses the normal shared quota; stop and wait on denial or unavailability.

The raw Chromium video stays in ignored `frontend/.vercel/phase6-recording/`. Local H.264 encoding preserves screen content, adds a dedicated lower caption band, and drops no steps to shorten the tour. The checked-in MP4 is a delivery artifact; its recorded hashes identify these captures, not arbitrary future executions.

Public presentation verification is separately reproducible with `node scripts/verify-portfolio.mjs` from `frontend/`. Its [eight real hosted page/viewport scans](evidence/phase6_public.json) passed with zero reported violations or page exceptions. It consumes no analysis reservations. API aborts in that script are local browser failure fixtures; the actual provider pause/recovery evidence remains in Phase 5.
