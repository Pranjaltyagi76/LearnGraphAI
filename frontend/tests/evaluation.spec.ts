import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import axe from "axe-core";

const measured = JSON.parse(readFileSync(resolve(process.cwd(), "../evaluation/results/phase5-full-v1/test.json"), "utf8"));
const bkt = JSON.parse(readFileSync(resolve(process.cwd(), "../evaluation/results/phase7-bkt-v1/test.json"), "utf8"));
const bktDevelopment = JSON.parse(readFileSync(resolve(process.cwd(), "../evaluation/results/phase7-bkt-v1/development.json"), "utf8"));

for (const width of [1365, 360]) {
  test(`portfolio landing captions remain readable at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.addScriptTag({ content: axe.source });
    const violations = await page.evaluate(async () => (await (window as unknown as { axe: typeof axe }).axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "best-practice"] } })).violations);
    expect(violations).toEqual([]);
    if (width === 1365) {
      await page.getByRole("link", { name: "Measured results", exact: true }).click();
      await expect(page.getByRole("heading", { name: "What held up. What didn’t." })).toBeVisible();
    }
  });

  test(`recorded audit stays available without API at ${width}px`, async ({ page }) => {
    let calls = 0;
    await page.route("**/api/v1/**", (route) => { calls++; return route.abort("failed"); });
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/evaluation");
    await expect(page.getByRole("heading", { name: "What held up. What didn’t." })).toBeVisible();
    await expect(page.getByText("Per-concept smoothing performed worse on log loss and Brier.", { exact: true })).toBeVisible();
    for (const row of measured.summary.prediction) {
      const actual = page.getByRole("region", { name: "Prediction results table" }).getByRole("row", { name: new RegExp(row.baseline === "global_rate" ? "Global rate" : "Per-concept smoothing") });
      for (const key of ["log_loss", "brier", "roc_auc", "pr_auc"]) await expect(actual).toContainText(row[key].toFixed(6));
    }
    const research = page.getByRole("region", { name: "A later offline check: BKT" });
    await expect(research).toContainText("The live analysis does not use BKT.");
    await expect(research).toContainText("but the result is fragile.");
    const labels = { global_rate: "Global rate", concept_smoothed: "Per-concept smoothing", bkt: "BKT (offline)" } as const;
    for (const [key, label] of Object.entries(labels)) {
      const actual = research.getByRole("row", { name: new RegExp(`^${label.replace(/[()]/g, "\\$&")}`) });
      for (const metric of ["log_loss", "brier", "roc_auc", "pr_auc"]) await expect(actual).toContainText(bkt.metrics[key][metric].toFixed(6));
    }
    for (const bound of [bkt.sensitivity.log_loss.min, bkt.sensitivity.log_loss.max, bkt.sensitivity.roc_auc.min]) await expect(research).toContainText(bound.toFixed(6));
    await expect(research).toContainText(bktDevelopment.metrics.bkt.log_loss.toFixed(6));
    await expect(research).toContainText(bktDevelopment.metrics.concept_smoothed.log_loss.toFixed(6));
    const bktScroll = page.getByRole("region", { name: "BKT comparison table" });
    await bktScroll.focus(); await expect(bktScroll).toBeFocused();
    await page.getByText("Artifact provenance & reproduction", { exact: true }).click();
    await expect(page.getByText(measured.summary.source_commit, { exact: false })).toBeVisible();
    await expect(page.locator("form, input[type=radio]")).toHaveCount(0);
    const scroll = page.getByRole("region", { name: "Prediction results table" });
    await scroll.focus(); await expect(scroll).toBeFocused();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.addScriptTag({ content: axe.source });
    const violations = await page.evaluate(async () => (await (window as unknown as { axe: typeof axe }).axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa"] } })).violations);
    expect(violations).toEqual([]);
    expect(calls).toBe(0);
  });
}
