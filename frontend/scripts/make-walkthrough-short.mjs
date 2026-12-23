// Cuts a roughly 60-second captioned MP4 from an archived walkthrough, for sharing where a
// 2:40 video is too long. Every frame comes from the recorded video, captions included; nothing
// is re-recorded, staged or retouched. Each segment stays inside one chapter so it keeps its own
// burned-in caption, and a matching VTT is written for players that show text tracks.
// Writes walkthrough-60s.mp4, walkthrough-60s.vtt and short.json next to the video and refuses
// to overwrite them. Usage (from frontend/): node scripts/make-walkthrough-short.mjs [folder-name]
import { createHash } from "node:crypto";
import { readFile, writeFile, access } from "node:fs/promises";
import { resolve } from "node:path";
import { execFileSync } from "node:child_process";

const name = process.argv[2] ?? "walkthrough-2026-12";
const folder = resolve("../context/evidence", name);
const video = resolve(folder, "walkthrough.mp4");
const short = resolve(folder, "walkthrough-60s.mp4");
const captions = resolve(folder, "walkthrough-60s.vtt");
const record = resolve(folder, "short.json");
for (const path of [short, captions, record]) {
  if (await access(path).then(() => true, () => false)) throw new Error(`${path} exists; choose a new evidence folder instead of overwriting it`);
}
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");
const capture = JSON.parse(await readFile(resolve(folder, "capture.json"), "utf8"));
const videoBytes = await readFile(video);
if (sha(videoBytes) !== capture.video.sha256) throw new Error("walkthrough.mp4 does not match its capture record");

// [chapter index, seconds into that chapter, seconds to keep, label]. Chapter times in
// capture.json are on the script clock; the video timeline is earlier by the caption offset.
// Chapter 4 (the second practice) repeats chapter 3's caption and is left out.
const picks = [
  [0, 2.0, 5.0, "landing"],
  // Split around the 0.3 s repaint Playwright caused while taking guide.png.
  [1, 0.95, 0.95, "Mira: Analyze this learner"],
  [1, 2.5, 4.0, "Mira: analysis and guided checklist"],
  [2, 1.6, 6.0, "diagnosis evidence"],
  [3, 3.0, 5.0, "fresh practice: answer, check, graded result"],
  [5, 3.0, 5.0, "distinct reassessment: answer, check, graded result"],
  [6, 0.6, 6.0, "3/6 result, still developing"],
  [7, 0.6, 4.0, "plan download"],
  [8, 2.6, 7.0, "Arjun's highlighted upstream path"],
  [9, 0.6, 5.0, "class overview"],
  [10, 0.6, 6.0, "measured audit"],
  [11, 0.6, 6.0, "limits and hosting"],
];
const offset = capture.caption_offset_seconds ?? 0;
const segments = picks.map(([index, into, keep, label]) => {
  const chapter = capture.chapters[index];
  const start = Math.round((chapter.start_seconds - offset + into) * 100) / 100;
  if (start < 0) throw new Error(`segment "${label}" starts before the video`);
  if (start + keep > chapter.end_seconds - offset) throw new Error(`segment "${label}" runs past its chapter`);
  return { label, chapter: index, caption: chapter.caption, start_seconds: start, duration_seconds: keep };
});

// Playwright's full-page screenshots briefly repaint the recorded viewport as a dark, scaled page.
// Those frames are capture artifacts, not app behaviour: refuse any segment that includes one.
const captionBand = 120; // pixels the capture script adds below the 900 px viewport
const darkFrames = (path, width, height) => {
  const stats = execFileSync("ffmpeg", ["-loglevel", "error", "-i", path, "-vf", `crop=${width}:${height}:0:0,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-`, "-f", "null", "-"], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
  return [...stats.matchAll(/pts_time:([\d.]+)\s+lavfi\.signalstats\.YAVG=([\d.]+)/g)].filter(([, , y]) => Number(y) < 180).map(([, t]) => Number(t));
};
const repaints = darkFrames(video, capture.video.width, capture.video.height - captionBand);
for (const s of segments) {
  const hit = repaints.find((t) => t >= s.start_seconds && t < s.start_seconds + s.duration_seconds);
  if (hit !== undefined) throw new Error(`segment "${s.label}" contains a screenshot repaint frame at ${hit}s`);
}
const repaintRanges = repaints.reduce((ranges, t) => {
  const last = ranges.at(-1);
  if (last && t - last[1] < 0.1) last[1] = t; else ranges.push([t, t]);
  return ranges;
}, []);

const fps = 25;
const inputs = segments.flatMap((s) => ["-ss", String(s.start_seconds), "-t", String(s.duration_seconds), "-i", video]);
const parts = segments.map((_, i) => `[${i}:v]setpts=PTS-STARTPTS,fps=${fps},setsar=1[v${i}]`);
const joined = segments.map((_, i) => `[v${i}]`).join("");
const filter = [...parts, `${joined}concat=n=${segments.length}:v=1:a=0[out]`].join(";");
execFileSync("ffmpeg", ["-loglevel", "error", "-n", ...inputs, "-filter_complex", filter, "-map", "[out]", "-an",
  "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", short], { stdio: "inherit" });

// One cue per run of segments from the same chapter, on the short video's own timeline.
const stamp = (t) => {
  const ms = Math.round(t * 1000);
  const pad = (n, w = 2) => String(n).padStart(w, "0");
  return `${pad(Math.floor(ms / 3600000))}:${pad(Math.floor(ms / 60000) % 60)}:${pad(Math.floor(ms / 1000) % 60)}.${pad(ms % 1000, 3)}`;
};
const cues = [];
let clock = 0;
for (const s of segments) {
  s.short_start_seconds = Math.round(clock * 100) / 100;
  const last = cues.at(-1);
  if (last && last.chapter === s.chapter) last.end = clock + s.duration_seconds;
  else cues.push({ chapter: s.chapter, start: clock, end: clock + s.duration_seconds, text: s.caption });
  clock += s.duration_seconds;
}
const vtt = `WEBVTT\n\n${cues.map((c) => `${stamp(c.start)} --> ${stamp(c.end)}\n${c.text}\n`).join("\n")}`;
await writeFile(captions, vtt);

const shortBytes = await readFile(short);
const probe = JSON.parse(execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration", "-of", "json", short], { encoding: "utf8" }));
const stream = probe.streams[0];
const leftover = darkFrames(short, stream.width, stream.height - captionBand);
if (leftover.length) throw new Error(`the cut still contains dark frames at ${leftover.join(", ")}s`);
const report = {
  made_at: new Date().toISOString(),
  method: "Cut from the archived captioned walkthrough without re-recording or retouching; plain cuts between segments, each inside one chapter with its own burned-in caption. Segments avoid the frames where Playwright's full-page screenshots repainted the recorded viewport.",
  source_video: "walkthrough.mp4",
  source_sha256: sha(videoBytes),
  capture_source_commit: capture.source_commit,
  script_sha256: sha(await readFile(new URL(import.meta.url))),
  ffmpeg: execFileSync("ffmpeg", ["-version"], { encoding: "utf8" }).split("\n")[0],
  codec: stream.codec_name, width: stream.width, height: stream.height, frame_rate: stream.r_frame_rate, audio: false,
  planned_seconds: Math.round(clock * 100) / 100,
  duration_seconds: Number(Number(probe.format.duration).toFixed(2)),
  bytes: shortBytes.length, sha256: sha(shortBytes),
  captions_sha256: sha(Buffer.from(vtt)),
  repaint_frames_excluded_seconds: repaintRanges,
  dark_frames_in_output: 0,
  chapters_left_out: capture.chapters.map((_, i) => i).filter((i) => !segments.some((s) => s.chapter === i)),
  segments,
};
await writeFile(record, `${JSON.stringify(report, null, 2)}\n`);
console.log(`${short}: ${report.width}x${report.height}, ${report.duration_seconds}s, ${(report.bytes / 1e6).toFixed(2)} MB, ${cues.length} caption cues`);
