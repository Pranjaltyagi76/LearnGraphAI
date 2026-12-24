// Copy measured summaries only; no runtime evaluator, labels, per-row outputs or external requests.
import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";

const root = new URL("../../", import.meta.url);
const source = "evaluation/results/phase5-full-v1/";
const read = async (path) => (await readFile(new URL(path, root), "utf8")).replace(/\r\n/g, "\n");
const hash = (value) => createHash("sha256").update(value).digest("hex");
const testBytes = await read(`${source}test.json`);
const manifestBytes = await read(`${source}manifest.json`);
const test = JSON.parse(testBytes);
const manifest = JSON.parse(manifestBytes);
if (hash(testBytes) !== manifest.output_hashes["test.json"]) throw new Error("Measured test artifact hash mismatch");
if (test.split !== "test" || !test.summary.synthetic_only || test.failures.length) throw new Error("Unexpected audit scope or failures");
const output = JSON.stringify({
  artifact: `${source}test.json`, artifact_sha256: hash(testBytes),
  manifest: `${source}manifest.json`, manifest_sha256: hash(manifestBytes),
  release_hash: manifest.release_hash,
  training_fit: test.training_fit, summary: test.summary,
}, null, 2) + "\n";
// Offline BKT comparison (Phase 7 research): metrics only, never per-row probabilities.
const bktSource = "evaluation/results/phase7-bkt-v1/";
const bktManifestBytes = await read(`${bktSource}manifest.json`);
const bktManifest = JSON.parse(bktManifestBytes);
const bktFiles = {};
for (const name of ["fit.json", "development.json", "test.json"]) {
  const bytes = await read(`${bktSource}${name}`);
  if (hash(bytes) !== bktManifest.output_hashes[name]) throw new Error(`BKT ${name} hash mismatch`);
  bktFiles[name] = JSON.parse(bytes);
}
const { "fit.json": fit, "development.json": development, "test.json": bktTest } = bktFiles;
if (bktTest.split !== "test" || development.split !== "development" || bktManifest.source_dirty) throw new Error("Unexpected BKT run scope");
if (bktManifest.input_hashes_lf[`${source}test.json`] !== hash(testBytes)) throw new Error("BKT run does not use this frozen audit");
const bktOutput = JSON.stringify({
  report: `${bktSource}report.md`, protocol: "evaluation/bkt_protocol.md",
  manifest: `${bktSource}manifest.json`, manifest_sha256: hash(bktManifestBytes),
  test_sha256: bktManifest.output_hashes["test.json"],
  source_commit: bktManifest.source_commit, measured_at: bktManifest.measured_at, release_hash: bktManifest.release_hash,
  model: fit.model, fitted: fit.fitted, grid_points: fit.grid_points,
  at_grid_edge: Object.keys(fit.fitted).filter((k) => [fit.grid[k][0], fit.grid[k].at(-1)].includes(fit.fitted[k])).sort(),
  training_sequences: fit.training_sequences, training_responses: fit.training_responses, training_patterns: fit.training_patterns,
  training_log_likelihood: fit.training_log_likelihood,
  test: bktTest.metrics, development: development.metrics, sensitivity: bktTest.sensitivity,
}, null, 2) + "\n";

const outputs = [
  [new URL("../lib/generated/evaluation-full-v1.json", import.meta.url), output],
  [new URL("../lib/generated/evaluation-bkt-v1.json", import.meta.url), bktOutput],
];
if (process.argv.includes("--check")) {
  for (const [target, text] of outputs) {
    const current = await readFile(target, "utf8").then((t) => t.replace(/\r\n/g, "\n"), () => null);
    if (current !== text) throw new Error("Evaluation page data is stale; run node scripts/generate-evaluation.mjs");
  }
  console.log("Measured evaluation and BKT summaries match their archived artifacts");
} else {
  for (const [target, text] of outputs) await writeFile(target, text);
  console.log("Generated measured evaluation and BKT summaries");
}
