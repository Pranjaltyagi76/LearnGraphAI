// Bounded public read-only checks. No analysis POSTs or provider mutations.
import { chromium, expect } from "@playwright/test";
import axe from "axe-core";
import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";
import { execFileSync } from "node:child_process";

const base = "https://learngraph-ai-web.vercel.app";
const report = { observed_at: new Date().toISOString(), frontend: base,
  source_commit: execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim(),
  script_sha256: createHash("sha256").update(await readFile(new URL(import.meta.url))).digest("hex"),
  method: "Public production pages in fresh Chromium contexts; API abort for read-only views is a local browser failure fixture, not a provider outage.",
  scans: [], read_only_api_requests: [], browser_errors: [] };
const browser = await chromium.launch({ headless: true });
try {
  for (const width of [1365, 360]) {
    const context = await browser.newContext({ viewport: { width, height: 900 }, reducedMotion: "reduce" });
    const page = await context.newPage();
    page.on("pageerror", (error) => report.browser_errors.push(error.message));
    await page.goto(base);
    if (width === 1365) {
      await page.getByRole("link", { name: "Measured results", exact: true }).click();
      await expect(page.getByRole("heading", { name: "What held up. What didn’t.", exact: true })).toBeVisible();
    }
    for (const route of ["/", "/evaluation", "/methodology", "/examples/demo_sparse"]) {
      const blocked = [];
      await page.route("**/api/v1/**", (request) => { blocked.push(request.request().url()); return request.abort("failed"); });
      const response = await page.goto(base + route);
      expect(response.status()).toBe(200);
      if (route === "/evaluation") {
        await page.getByText("Artifact provenance & reproduction", { exact: true }).click();
        const summary = JSON.parse(await readFile("lib/generated/evaluation-full-v1.json", "utf8"));
        for (const row of summary.summary.prediction) for (const key of ["log_loss", "brier", "roc_auc", "pr_auc"]) await expect(page.getByRole("table")).toContainText(row[key].toFixed(6));
        await expect(page.getByText(summary.artifact_sha256, { exact: false })).toBeVisible();
        const region = page.getByRole("region", { name: "Prediction results table", exact: true });
        await region.focus(); await expect(region).toBeFocused();
        await expect(page.locator("form, input[type=radio]")).toHaveCount(0);
      }
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
      await page.addScriptTag({ content: axe.source });
      const violations = await page.evaluate(async () => (await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "best-practice"] } })).violations.map((v) => ({ id: v.id, nodes: v.nodes.map((n) => n.target) })));
      report.scans.push({ route, width, status: response.status(), violations, document_overflow: false });
      report.read_only_api_requests.push(...blocked);
      expect(violations).toEqual([]); expect(blocked).toEqual([]);
      await page.unrouteAll({ behavior: "wait" });
    }
    await context.close();
  }
  expect(report.browser_errors).toEqual([]); report.status = "pass";
} catch (error) {
  report.status = "fail"; report.error = error.message; throw error;
} finally {
  await browser.close();
  await writeFile("../context/evidence/phase6_public.json", JSON.stringify(report, null, 2) + "\n");
}
