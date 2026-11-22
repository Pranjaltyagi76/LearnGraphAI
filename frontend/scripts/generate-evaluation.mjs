// Copy measured summary only; no runtime evaluator, labels, or external requests.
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
const target = new URL("../lib/generated/evaluation-full-v1.json", import.meta.url);
if (process.argv.includes("--check")) {
  if ((await readFile(target, "utf8")).replace(/\r\n/g, "\n") !== output) throw new Error("Evaluation page data is stale; run node scripts/generate-evaluation.mjs");
  console.log("Measured evaluation summary matches frozen artifacts");
} else {
  await writeFile(target, output);
  console.log("Generated measured evaluation summary");
}
