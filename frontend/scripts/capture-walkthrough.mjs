// Real hosted UI recording of the December 2026 release: guided demo, readable evidence,
// plan export, hypothesis path, class overview and the measured audit.
// No mocks, DOM overlays, secrets or automatic POST retries. Chromium and ffmpeg/ffprobe are
// local tools. Writes a new dated evidence folder; the Phase 6 capture stays untouched.
import { chromium, expect } from "@playwright/test";
import { createHash } from "node:crypto";
import { readFile, writeFile, mkdir, access } from "node:fs/promises";
import { resolve } from "node:path";
import { execFileSync, spawnSync } from "node:child_process";

const web = "https://learngraph-ai-web.vercel.app";
const api = "https://learngraph-ai-api.vercel.app";
const name = process.argv[2] ?? "walkthrough-2026-12";
const output = resolve("../context/evidence", name);
const scratch = resolve(".vercel", `${name}-recording`);
const exists = await access(resolve(output, "capture.json")).then(() => true, () => false);
if (exists) throw new Error(`${output} already holds a capture; choose a new name instead of overwriting it`);
await mkdir(scratch, { recursive: true });
await mkdir(output, { recursive: true });
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");
const git = (...args) => execFileSync("git", args, { encoding: "utf8" }).trim();
const catalog = JSON.parse(await readFile("../curriculum/catalog-full.v1.json", "utf8"));
const report = {
  observed_at: new Date().toISOString(), source_commit: git("rev-parse", "HEAD"),
  source_dirty: git("-C", "..", "status", "--porcelain", "--", ".", ":!context/evidence").length > 0,
  script_sha256: sha(await readFile(new URL(import.meta.url))),
  frontend: web, api,
  method: "Fresh desktop-sized Chromium recording of the public UI; five explicit analysis submissions (Mira initial, two practices, one distinct reassessment; Arjun initial), no mocks or UI overlays; silent video with descriptive captions.",
  synthetic_only: true, chapters: [], requests: [], screenshots: [], checks: {}, browser_errors: [],
};
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ acceptDownloads: true, viewport: { width: 1365, height: 900 }, recordVideo: { dir: scratch, size: { width: 1365, height: 900 } } });
const page = await context.newPage();
const started = performance.now();
const seconds = () => (performance.now() - started) / 1000;
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
page.on("pageerror", (error) => report.browser_errors.push(error.message));
async function chapter(caption, action, duration) {
  const begin = seconds();
  await action();
  // Local recording dwell only; no traffic, retries or service keepalive.
  const remaining = duration * 1000 - (performance.now() - started - begin * 1000);
  if (remaining > 0) await pause(remaining);
  report.chapters.push({ start_seconds: begin, end_seconds: seconds(), caption });
}
async function shot(file, target = page) {
  const path = resolve(output, file);
  await target.screenshot({ path, fullPage: true });
  report.screenshots.push({ file, sha256: sha(await readFile(path)), url: target.url(), width: target.viewportSize().width });
}
async function analyze(profile, action, count) {
  const waiting = page.waitForResponse((r) => r.url() === `${api}/api/v1/demo/analyze` && r.request().method() === "POST");
  await action(); const response = await waiting; const bundle = await response.json();
  report.requests.push({ profile, status: response.status(), accepted_visitor_events: bundle.accepted_visitor_events, history_digest: bundle.history_digest, release_hash: bundle.versions?.release_hash });
  expect(response.status()).toBe(200); expect(bundle.accepted_visitor_events).toBe(count); expect(bundle.persisted).toBe(false);
  await expect(page.getByText("Live analysis · server-graded", { exact: true })).toBeVisible();
  return bundle;
}
const compact = (b) => ({ estimates: b.estimates.map(({ concept_id, successes, eligible_count, estimate, performance_state }) => ({ concept_id, successes, eligible_count, estimate, performance_state })), plan_status: b.plan.status, diagnosis_status: b.diagnosis.status, top_path: b.diagnosis.candidates[0]?.path ?? null, versions: b.versions });
let video;
try {
  await chapter("LearnGraph AI finds the concept behind a mistake. Synthetic learners, no account and no LLM. Start with the 2-minute demo.", async () => {
    await page.goto(web);
    await expect(page.getByRole("heading", { name: "One learner, start to finish.", exact: true })).toBeVisible();
    await shot("landing.png");
  }, 10);
  await chapter("Mira's history is synthetic and stays in this browser. One explicit, server-graded analysis; the guided checklist tracks each step.", async () => {
    await page.getByRole("link", { name: "Try the 2-minute demo", exact: false }).click();
    await expect(page).toHaveURL(/profile=demo_base_cases/);
    await expect(page.getByRole("button", { name: "Analyze this learner", exact: true })).toBeVisible();
    report.mira_before = compact(await analyze("demo_base_cases", () => page.getByRole("button", { name: "Analyze this learner", exact: true }).click(), 0));
    await expect(page.locator(".demo-guide summary")).toHaveText("Guided demo · 2 of 5");
    await page.locator(".demo-guide").scrollIntoViewIfNeeded();
    await shot("guide.png");
  }, 14);
  await chapter("Base cases 0/3 correct, function calls 3/3: a supported gap on base cases itself. Each supporting response links to the timeline.", async () => {
    await page.getByText("Inspect diagnosis evidence", { exact: true }).click();
    await expect(page.locator(".why-evidence li")).toHaveCount(3);
    await page.getByRole("heading", { name: "A supported hypothesis", exact: true }).scrollIntoViewIfNeeded();
    await shot("evidence.png");
  }, 13);
  const ids = ["base_cases_practice_03", "base_cases_practice_04", "base_cases_reassessment_01"];
  for (let i = 0; i < ids.length; i++) {
    await chapter(i < 2 ? `Fresh practice ${i + 1}: a distinct question, graded on the server. Retrying one would not add another observation.` : "A different same-skill reassessment. This scripted correct answer demonstrates the interface, not student learning.", async () => {
      const radio = page.locator("input[type=radio]").first();
      expect(await radio.getAttribute("name")).toBe(ids[i]);
      await page.locator(".question-panel").scrollIntoViewIfNeeded();
      await pause(5000);
      const correct = catalog.activities.find((a) => a.id === ids[i]).correct_option;
      await page.locator(`input[type=radio][value=${correct}]`).check();
      report.mira_after = await analyze("demo_base_cases", () => page.getByRole("button", { name: "Submit response", exact: true }).click(), i + 1);
      await page.locator(".response-feedback").scrollIntoViewIfNeeded();
    }, 15);
  }
  await chapter("Result: 3/6 eligible correct, 0.5 smoothed correctness, still developing. The question pool is exhausted; no mastery is claimed.", async () => {
    await expect(page.getByText("Distinct reassessment received.", { exact: true })).toBeVisible();
    const estimate = report.mira_after.estimates.find((e) => e.concept_id === "base_cases");
    expect(estimate.successes).toBe(3); expect(estimate.eligible_count).toBe(6); expect(estimate.estimate).toBe(.5);
    expect(estimate.performance_state).toBe("developing"); expect(report.mira_after.plan.status).toBe("catalog_exhausted");
    expect(await page.locator(".demo-guide li.done").count()).toBeGreaterThanOrEqual(4);
    report.mira_after = compact(report.mira_after);
    await page.getByRole("heading", { name: "What the responses tell us", exact: true }).scrollIntoViewIfNeeded();
    await shot("result.png");
    report.checks.honest_distinct_reassessment = true;
  }, 13);
  await chapter("The current plan downloads as readable Markdown: evidence, hypothesis, next steps, limits and pinned versions.", async () => {
    const button = page.getByRole("button", { name: "Download learning plan (.md)", exact: true });
    await button.scrollIntoViewIfNeeded();
    const pending = page.waitForEvent("download"); await button.click(); const download = await pending;
    const file = resolve(scratch, download.suggestedFilename()); await download.saveAs(file);
    const text = await readFile(file, "utf8");
    expect(download.suggestedFilename()).toBe("learngraph-demo_base_cases-plan.md");
    expect(text).toContain("# Mira's learning plan"); expect(text).toContain("Observed correctness is not mastery");
    report.plan_export = { file: download.suggestedFilename(), sha256: sha(text), bytes: Buffer.byteLength(text) };
    report.checks.plan_export = true;
  }, 8);
  await chapter("Arjun's weakness is upstream: the graph highlights the path from overlapping subproblems to memoization.", async () => {
    await page.getByRole("button", { name: /Arjun/ }).click();
    await expect(page).toHaveURL(/profile=demo_upstream/);
    await expect(page.getByRole("button", { name: "Analyze this learner", exact: true })).toBeVisible();
    report.arjun = compact(await analyze("demo_upstream", () => page.getByRole("button", { name: "Analyze this learner", exact: true }).click(), 0));
    expect(report.arjun.top_path).toEqual(["overlapping_subproblems", "memoization"]);
    await expect(page.locator(".graph-edge.on-path")).toHaveCount(1);
    await page.locator(".curriculum-panel").scrollIntoViewIfNeeded();
    await shot("path.png");
    report.checks.upstream_path_highlight = true;
  }, 15);
  await chapter("A read-only class overview compares all four synthetic learners. No live request, accounts or student records.", async () => {
    await page.goto(`${web}/class`);
    await expect(page.getByRole("heading", { name: "Four learners. One map.", exact: true })).toBeVisible();
    await page.getByRole("region", { name: /Concept states by learner/ }).scrollIntoViewIfNeeded();
    await shot("class.png");
  }, 13);
  await chapter("The frozen audit reports that per-concept smoothing loses to a global baseline on log loss and Brier. The result is published unchanged.", async () => {
    await page.goto(`${web}/evaluation`); await expect(page.getByText("Per-concept smoothing performed worse on log loss and Brier.", { exact: true })).toBeVisible();
    await page.getByRole("heading", { name: "The prediction comparison", exact: true }).scrollIntoViewIfNeeded();
  }, 15);
  await chapter("Free hosting within quotas. Human content review, accounts and real mentors are deferred. Source and reproduction steps are public.", async () => {
    await page.goto(`${web}/methodology`); await page.getByRole("heading", { name: "Local by design, free within quotas", exact: true }).scrollIntoViewIfNeeded();
  }, 8);
  expect(report.browser_errors).toEqual([]);
  expect(seconds()).toBeLessThan(180); expect(seconds()).toBeGreaterThan(120);
  report.checks.no_browser_errors = true;
  video = await page.video().path();
  report.recorded_seconds = seconds();
  await context.close();
  // Additional real mobile screenshot, outside the desktop recording.
  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await mobile.goto(`${web}/class`); await expect(mobile.getByRole("table")).toBeVisible();
  expect(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await shot("class-mobile.png", mobile);
  report.checks.mobile_no_document_overflow = true;
  // Chromium's video starts slightly after this script's clock. Measure the lag from an instant,
  // network-free UI change (expanding the diagnosis evidence) and shift every caption by it.
  const inspect = report.chapters.find((c) => c.caption.startsWith("Base cases"));
  const from = Math.max(0, inspect.start_seconds - 4);
  const probe = spawnSync("ffmpeg", ["-hide_banner", "-ss", from.toFixed(2), "-t", "5", "-i", video, "-vf", "select='gt(scene,0.2)',showinfo", "-an", "-f", "null", "-"], { encoding: "utf8" });
  const first = probe.stderr.match(/pts_time:([0-9.]+)/);
  if (!first) throw new Error("could not locate the evidence-expansion frame to align captions");
  const offset = inspect.start_seconds - (from + Number(first[1]));
  expect(offset).toBeGreaterThanOrEqual(0); expect(offset).toBeLessThan(4);
  report.caption_offset_seconds = Number(offset.toFixed(2));
  report.caption_alignment = "Captions are shifted earlier by the measured lag between the script clock and the first video frame that changes after the diagnosis evidence is expanded (scene score above 0.2).";
  const cues = report.chapters.map((c) => ({ start: Math.max(0, c.start_seconds - offset), end: c.end_seconds - offset, caption: c.caption }));
  const stamp = (s, sep) => { const ms = Math.floor(s * 1000); return `${String(Math.floor(ms / 3600000)).padStart(2, "0")}:${String(Math.floor(ms / 60000) % 60).padStart(2, "0")}:${String(Math.floor(ms / 1000) % 60).padStart(2, "0")}${sep}${String(ms % 1000).padStart(3, "0")}`; };
  await writeFile(resolve(output, "walkthrough.vtt"), "WEBVTT\n\n" + cues.map((c) => `${stamp(c.start, ".")} --> ${stamp(c.end, ".")}\n${c.caption}\n`).join("\n"));
  const wrap = (text) => {
    const lines = [""];
    for (const word of text.split(" ")) {
      if ((lines.at(-1) + " " + word).trim().length > 96) lines.push(word);
      else lines[lines.length - 1] = (lines.at(-1) + " " + word).trim();
    }
    return lines.join("\\N");
  };
  // Same caption treatment as the Phase 6 capture: a dedicated lower band, explicit ASS resolution.
  const assTime = (s) => stamp(s, ".").slice(1, -1);
  const ass = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1364\nPlayResY: 1020\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Arial,24,&H00FFFFFF,&H00FFFFFF,&H00172C2A,&H00172C2A,0,0,0,0,100,100,0,0,1,0,0,2,40,40,16,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n";
  await writeFile(resolve(scratch, "captions.ass"), ass + cues.map((c) => `Dialogue: 0,${assTime(c.start)},${assTime(c.end)},Default,,0,0,0,,${wrap(c.caption)}\n`).join(""));
  const mp4Path = resolve(output, "walkthrough.mp4");
  execFileSync("ffmpeg", ["-y", "-i", video, "-vf", "pad=ceil(iw/2)*2:1020:0:0:color=0x172c2a,ass=captions.ass", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", mp4Path], { cwd: scratch, stdio: "pipe" });
  // README preview: an actual frame from the encoded video, near the end of the Arjun chapter.
  const arjun = report.chapters.find((c) => c.caption.startsWith("Arjun"));
  const previewAt = (arjun.end_seconds - 1 - offset).toFixed(2);
  execFileSync("ffmpeg", ["-y", "-ss", previewAt, "-i", mp4Path, "-frames:v", "1", "-q:v", "4", resolve(output, "preview.jpg")], { stdio: "pipe" });
  report.preview = { file: "preview.jpg", frame_seconds: Number(previewAt), sha256: sha(await readFile(resolve(output, "preview.jpg"))) };
  const mp4 = await readFile(mp4Path);
  const info = JSON.parse(execFileSync("ffprobe", ["-v", "quiet", "-show_format", "-show_streams", "-of", "json", mp4Path], { encoding: "utf8" }));
  report.video = { file: "walkthrough.mp4", sha256: sha(mp4), bytes: mp4.length, duration_seconds: Number(info.format.duration), codec: info.streams[0].codec_name, width: info.streams[0].width, height: info.streams[0].height, audio: false, captions: "burned-in descriptive text in a lower band plus separate VTT" };
  report.captions_sha256 = sha(await readFile(resolve(output, "walkthrough.vtt")));
  expect(report.video.duration_seconds).toBeGreaterThan(120); expect(report.video.duration_seconds).toBeLessThan(180);
  report.checks.video_two_to_three_minutes = true; report.status = "pass";
} catch (error) {
  report.status = "fail"; report.error = error.message; throw error;
} finally {
  await browser.close();
  for (const key of ["mira_after"]) if (report[key]?.plan) report[key] = compact(report[key]);
  await writeFile(resolve(output, "capture.json"), JSON.stringify(report, null, 2) + "\n");
}
