// Real hosted UI recording; no mocks, DOM overlays, secrets, or automatic POST retries.
// Chromium and ffmpeg/ffprobe are local tools. Run after verified frontend promotion.
import { chromium, expect } from "@playwright/test";
import { createHash } from "node:crypto";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { resolve } from "node:path";
import { execFileSync } from "node:child_process";

const web = "https://learngraph-ai-web.vercel.app";
const api = "https://learngraph-ai-api.vercel.app";
const output = resolve("../context/evidence");
const scratch = resolve(".vercel/phase6-recording");
await mkdir(scratch, { recursive: true });
await mkdir(output, { recursive: true });
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");
const catalog = JSON.parse(await readFile("../curriculum/catalog-full.v1.json", "utf8"));
const report = { observed_at: new Date().toISOString(), source_commit: execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim(),
  script_sha256: sha(await readFile(new URL(import.meta.url))),
  frontend: web, api, method: "Fresh desktop-sized Chromium recording of public UI; four explicit analysis submissions, no mocks or UI overlays; silent video with descriptive subtitle track.",
  synthetic_only: true, chapters: [], requests: [], screenshots: [], checks: {}, browser_errors: [] };
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 1365, height: 900 }, recordVideo: { dir: scratch, size: { width: 1365, height: 900 } } });
const page = await context.newPage();
const started = performance.now();
const seconds = () => (performance.now() - started) / 1000;
page.on("pageerror", (error) => report.browser_errors.push(error.message));
async function chapter(caption, action, duration) {
  const begin = seconds();
  await action();
  // Local recording dwell only; no traffic, retries or service keepalive.
  const remaining = duration * 1000 - (performance.now() - started - begin * 1000);
  if (remaining > 0) await new Promise((r) => setTimeout(r, remaining));
  report.chapters.push({ start_seconds: begin, end_seconds: seconds(), caption });
}
async function shot(name) {
  const path = resolve(output, name);
  await page.screenshot({ path, fullPage: true });
  report.screenshots.push({ file: name, sha256: sha(await readFile(path)), url: page.url(), width: page.viewportSize().width });
}
async function analyze(action, count) {
  const waiting = page.waitForResponse((r) => r.url() === `${api}/api/v1/demo/analyze` && r.request().method() === "POST");
  await action(); const response = await waiting; const bundle = await response.json();
  report.requests.push({ status: response.status(), accepted_visitor_events: bundle.accepted_visitor_events, history_digest: bundle.history_digest, release_hash: bundle.versions?.release_hash });
  expect(response.status()).toBe(200); expect(bundle.accepted_visitor_events).toBe(count); expect(bundle.persisted).toBe(false);
  await expect(page.getByText("Live analysis · server-graded", { exact: true })).toBeVisible();
  return bundle;
}
let video;
try {
  await chapter("LearnGraph AI: an explainable synthetic learning demo. No account or LLM is required.", async () => {
    await page.goto(web); await expect(page.getByRole("link", { name: "Measured results", exact: true })).toBeVisible();
    await shot("phase6_landing.png");
  }, 10);
  await chapter("Mira's sandbox starts from immutable synthetic history. Analyze explicitly; progress belongs to this browser.", async () => {
    await page.goto(`${web}/learn`); await expect(page.getByRole("button", { name: "Analyze this learner", exact: true })).toBeVisible();
    report.before = await analyze(() => page.getByRole("button", { name: "Analyze this learner", exact: true }).click(), 0);
    await page.locator(".curriculum-panel").scrollIntoViewIfNeeded();
  }, 15);
  await chapter("The twelve-concept prerequisite graph has an equivalent list. A supported hypothesis links to actual response evidence.", async () => {
    await page.getByRole("button", { name: "List view", exact: true }).click();
    await page.getByRole("button", { name: "Graph view", exact: true }).click();
    await page.getByText("Inspect diagnosis evidence", { exact: true }).click();
    await page.getByRole("heading", { name: "A supported hypothesis", exact: true }).scrollIntoViewIfNeeded();
    await shot("phase6_evidence.png");
  }, 15);
  const ids = ["base_cases_practice_03", "base_cases_practice_04", "base_cases_reassessment_01"];
  for (let i = 0; i < ids.length; i++) {
    await chapter(i < 2 ? `Fresh practice ${i + 1}: the server grades a distinct question. Repeating one would not add another observation.` : "A different same-skill reassessment follows practice. This selected demonstration answer is not evidence of student learning.", async () => {
      const radio = page.locator("input[type=radio]").first();
      expect(await radio.getAttribute("name")).toBe(ids[i]);
      await page.locator(".question-panel").scrollIntoViewIfNeeded();
      await new Promise((r) => setTimeout(r, 6000));
      const correct = catalog.activities.find((a) => a.id === ids[i]).correct_option;
      await page.locator(`input[type=radio][value=${correct}]`).check();
      report.after = await analyze(() => page.getByRole("button", { name: "Submit response", exact: true }).click(), i + 1);
      await page.locator(".response-feedback").scrollIntoViewIfNeeded();
    }, 18);
  }
  await chapter("Three fresh correct responses produce 3/6 eligible correct, 0.5 smoothed correctness: still developing. The question pool is exhausted.", async () => {
    await expect(page.getByText("Distinct reassessment received.", { exact: true })).toBeVisible();
    const estimate = report.after.estimates.find((e) => e.concept_id === "base_cases");
    expect(estimate.successes).toBe(3); expect(estimate.eligible_count).toBe(6); expect(estimate.estimate).toBe(.5);
    expect(estimate.performance_state).toBe("developing"); expect(report.after.plan.status).toBe("catalog_exhausted");
    await page.getByRole("heading", { name: "What the responses tell us", exact: true }).scrollIntoViewIfNeeded();
    await shot("phase6_dashboard.png");
    report.checks.honest_distinct_reassessment = true;
  }, 16);
  await chapter("Refresh restores accepted local history. A saved result requires explicit live recheck before more work.", async () => {
    await page.reload();
    await expect(page.getByText("Saved analysis · recheck before continuing", { exact: true })).toBeVisible();
    await expect(page.getByText("3 accepted local events", { exact: false })).toBeVisible();
    await page.locator(".sandbox-status").scrollIntoViewIfNeeded(); report.checks.refresh_recovery = true;
  }, 12);
  await chapter("Recorded examples remain read only and API-independent. Leena illustrates early and unassessed evidence, not a weakness invented from missing data.", async () => {
    await page.goto(`${web}/examples/demo_sparse`); await expect(page.getByText("No live submission in this example.", { exact: true })).toBeVisible();
    await page.getByRole("heading", { name: "What the responses tell us", exact: true }).scrollIntoViewIfNeeded();
  }, 14);
  await chapter("The frozen public audit reports worse concept prediction losses than the global baseline. Synthetic assumptions do not establish learning gains or general accuracy.", async () => {
    await page.goto(`${web}/evaluation`); await expect(page.getByText("Per-concept smoothing performed worse on log loss and Brier.", { exact: true })).toBeVisible();
    await page.getByRole("heading", { name: "The prediction comparison", exact: true }).scrollIntoViewIfNeeded();
    await shot("phase6_evaluation.png");
  }, 18);
  await chapter("The demo uses free hosting within quotas. Human content validation, accounts, imports and real mentors remain deferred. Source and reproduction instructions are public.", async () => {
    await page.goto(`${web}/methodology`); await page.getByRole("heading", { name: "Local by design, free within quotas", exact: true }).scrollIntoViewIfNeeded();
  }, 10);
  expect(report.browser_errors).toEqual([]);
  expect(seconds()).toBeLessThan(180); expect(seconds()).toBeGreaterThan(120);
  report.checks.no_browser_errors = true;
  video = await page.video().path();
  report.recorded_seconds = seconds();
  await context.close();
  // Additional real mobile screenshot, outside the desktop recording.
  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await mobile.goto(`${web}/evaluation`); await expect(mobile.getByRole("table")).toBeVisible();
  expect(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  const mobilePath = resolve(output, "phase6_mobile.png"); await mobile.screenshot({ path: mobilePath, fullPage: true });
  report.screenshots.push({ file: "phase6_mobile.png", sha256: sha(await readFile(mobilePath)), url: mobile.url(), width: 390 });
  report.checks.mobile_no_document_overflow = true;
  const stamp = (s, sep) => { const ms = Math.floor(s * 1000); return `${String(Math.floor(ms/3600000)).padStart(2,"0")}:${String(Math.floor(ms/60000)%60).padStart(2,"0")}:${String(Math.floor(ms/1000)%60).padStart(2,"0")}${sep}${String(ms%1000).padStart(3,"0")}`; };
  await writeFile(resolve(output, "phase6_walkthrough.vtt"), "WEBVTT\n\n" + report.chapters.map((c) => `${stamp(c.start_seconds,".")} --> ${stamp(c.end_seconds,".")}\n${c.caption}\n`).join("\n"));
  const wrap = (text) => {
    const lines = [""];
    for (const word of text.split(" ")) {
      if ((lines.at(-1) + " " + word).trim().length > 96) lines.push(word);
      else lines[lines.length - 1] = (lines.at(-1) + " " + word).trim();
    }
    return lines.join("\\N");
  };
  // Explicit ASS resolution avoids font scaling that would cover the recorded UI.
  const assTime = (s) => stamp(s, ".").slice(1, -1);
  const ass = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1364\nPlayResY: 1020\nWrapStyle: 2\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Arial,24,&H00FFFFFF,&H00FFFFFF,&H00172C2A,&H00172C2A,0,0,0,0,100,100,0,0,1,0,0,2,40,40,16,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n";
  await writeFile(resolve(scratch, "captions.ass"), ass + report.chapters.map((c) => `Dialogue: 0,${assTime(c.start_seconds)},${assTime(c.end_seconds)},Default,,0,0,0,,${wrap(c.caption)}\n`).join(""));
  // H.264 MP4 for repository/browser playback; captions in a dedicated lower band.
  execFileSync("ffmpeg", ["-y", "-i", video, "-vf", "pad=ceil(iw/2)*2:1020:0:0:color=0x172c2a,ass=captions.ass", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", resolve(output, "phase6_walkthrough.mp4")], { cwd: scratch, stdio: "pipe" });
  const mp4 = await readFile(resolve(output, "phase6_walkthrough.mp4"));
  const info = JSON.parse(execFileSync("ffprobe", ["-v", "quiet", "-show_format", "-show_streams", "-of", "json", resolve(output, "phase6_walkthrough.mp4")], { encoding: "utf8" }));
  report.video = { file: "phase6_walkthrough.mp4", sha256: sha(mp4), bytes: mp4.length, duration_seconds: Number(info.format.duration), codec: info.streams[0].codec_name, width: info.streams[0].width, height: info.streams[0].height, audio: false, captions: "burned-in descriptive text in a lower band plus separate VTT; Chromium viewport capture with even-dimension encoding" };
  expect(report.video.duration_seconds).toBeGreaterThan(120); expect(report.video.duration_seconds).toBeLessThan(180);
  report.checks.video_two_to_three_minutes = true; report.status = "pass";
} catch (error) {
  report.status = "fail"; report.error = error.message; throw error;
} finally {
  await browser.close();
  // Keep compact evidence, not full synthetic event payloads, in the capture manifest.
  for (const key of ["before", "after"]) if (report[key]) report[key] = { estimates: report[key].estimates, plan_status: report[key].plan.status, diagnosis_status: report[key].diagnosis.status, versions: report[key].versions };
  await writeFile(resolve(output, "phase6_capture.json"), JSON.stringify(report, null, 2) + "\n");
}
