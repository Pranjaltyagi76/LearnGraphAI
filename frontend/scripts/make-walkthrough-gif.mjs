// Cuts a short looping README GIF from an archived captioned walkthrough.
// Every frame comes from the recorded video, captions included; nothing is re-recorded,
// staged or retouched. Segments are chosen by chapter so each keeps its own caption.
// Writes walkthrough.gif and gif.json next to the video and refuses to overwrite them.
// Usage (from frontend/): node scripts/make-walkthrough-gif.mjs [evidence-folder-name]
import { createHash } from "node:crypto";
import { readFile, writeFile, access } from "node:fs/promises";
import { resolve } from "node:path";
import { execFileSync } from "node:child_process";

const name = process.argv[2] ?? "walkthrough-2026-12";
const folder = resolve("../context/evidence", name);
const video = resolve(folder, "walkthrough.mp4");
const gif = resolve(folder, "walkthrough.gif");
const record = resolve(folder, "gif.json");
for (const path of [gif, record]) {
  if (await access(path).then(() => true, () => false)) throw new Error(`${path} exists; choose a new evidence folder instead of overwriting it`);
}
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");
const capture = JSON.parse(await readFile(resolve(folder, "capture.json"), "utf8"));
const videoBytes = await readFile(video);
if (sha(videoBytes) !== capture.video.sha256) throw new Error("walkthrough.mp4 does not match its capture record");

// [chapter index, seconds into that chapter, seconds to keep]. Chapter times in capture.json are
// on the script clock; the video timeline is earlier by the measured caption offset.
const picks = [
  [0, 2.0, 3.0, "landing"],
  // Split around the 0.3 s repaint Playwright caused while taking guide.png.
  [1, 0.95, 0.95, "Mira: Analyze this learner"],
  [1, 2.5, 2.6, "Mira: analysis and guided checklist"],
  [2, 1.6, 4.0, "diagnosis evidence"],
  [6, 0.6, 4.0, "3/6 result, still developing"],
  [8, 2.6, 5.0, "Arjun's highlighted upstream path"],
  [9, 0.6, 4.0, "class overview"],
  [10, 0.6, 4.0, "measured audit"],
];
const fps = 10;
const width = 800;
const offset = capture.caption_offset_seconds ?? 0;
const segments = picks.map(([index, into, keep, label]) => {
  const chapter = capture.chapters[index];
  const start = Math.round((chapter.start_seconds - offset + into) * 100) / 100;
  if (start < 0) throw new Error(`segment "${label}" starts before the video`);
  if (start + keep > chapter.end_seconds - offset) throw new Error(`segment "${label}" runs past its chapter`);
  return { label, chapter: index, caption: chapter.caption, start_seconds: start, duration_seconds: keep };
});

// Playwright's full-page screenshots briefly repaint the recorded viewport as a dark, scaled page.
// Those frames are capture artifacts, not app behaviour: find them and refuse any segment that
// includes one. The caption band is cropped off so only the page area is measured.
const captionBand = 120; // pixels the capture script adds below the 900 px viewport
const pageHeight = capture.video.height - captionBand;
const stats = execFileSync("ffmpeg", ["-loglevel", "error", "-i", video, "-vf", `crop=${capture.video.width}:${pageHeight}:0:0,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-`, "-f", "null", "-"], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
const repaints = [...stats.matchAll(/pts_time:([\d.]+)\s+lavfi\.signalstats\.YAVG=([\d.]+)/g)]
  .filter(([, , y]) => Number(y) < 180).map(([, t]) => Number(t));
for (const s of segments) {
  const hit = repaints.find((t) => t >= s.start_seconds && t < s.start_seconds + s.duration_seconds);
  if (hit !== undefined) throw new Error(`segment "${s.label}" contains a screenshot repaint frame at ${hit}s`);
}
const repaintRanges = repaints.reduce((ranges, t) => {
  const last = ranges.at(-1);
  if (last && t - last[1] < 0.1) last[1] = t; else ranges.push([t, t]);
  return ranges;
}, []);

const inputs = segments.flatMap((s) => ["-ss", String(s.start_seconds), "-t", String(s.duration_seconds), "-i", video]);
const parts = segments.map((_, i) => `[${i}:v]fps=${fps},scale=${width}:-1:flags=lanczos,setsar=1[v${i}]`);
const joined = segments.map((_, i) => `[v${i}]`).join("");
const filter = [
  ...parts,
  `${joined}concat=n=${segments.length}:v=1:a=0[cut]`,
  "[cut]split[a][b]",
  "[a]palettegen=max_colors=128:stats_mode=diff[p]",
  "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
].join(";");
execFileSync("ffmpeg", ["-loglevel", "error", "-n", ...inputs, "-filter_complex", filter, "-loop", "0", gif], { stdio: "inherit" });

const gifBytes = await readFile(gif);
const probe = JSON.parse(execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=width,height,nb_read_frames", "-of", "json", gif], { encoding: "utf8" })).streams[0];
const report = {
  made_at: new Date().toISOString(),
  method: "Cut from the archived captioned walkthrough without re-recording or retouching; plain cuts between segments, looping. Segments avoid the frames where Playwright's full-page screenshots repainted the recorded viewport.",
  repaint_frames_excluded_seconds: repaintRanges,
  source_video: "walkthrough.mp4",
  source_sha256: sha(videoBytes),
  capture_source_commit: capture.source_commit,
  script_sha256: sha(await readFile(new URL(import.meta.url))),
  ffmpeg: execFileSync("ffmpeg", ["-version"], { encoding: "utf8" }).split("\n")[0],
  fps, width: probe.width, height: probe.height, frames: Number(probe.nb_read_frames),
  duration_seconds: segments.reduce((total, s) => total + s.duration_seconds, 0),
  bytes: gifBytes.length, sha256: sha(gifBytes),
  segments,
};
await writeFile(record, `${JSON.stringify(report, null, 2)}\n`);
console.log(`${gif}: ${report.width}x${report.height}, ${report.frames} frames, ${report.duration_seconds}s, ${(report.bytes / 1e6).toFixed(2)} MB`);
