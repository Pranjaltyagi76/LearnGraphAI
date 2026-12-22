import { expect, test, type Page } from "@playwright/test";
import axe from "axe-core";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const catalog = JSON.parse(readFileSync(resolve(process.cwd(), "../curriculum/catalog-full.v1.json"), "utf8")) as {
  activities: { id: string; correct_option?: string }[];
};

async function scan(page: Page, label: string) {
  await page.addScriptTag({ content: axe.source });
  const violations = await page.evaluate(async () => (await (window as unknown as { axe: typeof axe }).axe.run(document, {
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "best-practice"] },
  })).violations.map((v) => ({ id: v.id, nodes: v.nodes.map((n) => n.target) })));
  expect(violations, label).toEqual([]);
}

async function enter(page: Page, url = "/learn") {
  await page.goto(url);
  await page.getByRole("button", { name: "Analyze this learner", exact: true }).click();
  await expect(page.getByText("Live analysis · server-graded", { exact: true })).toBeVisible();
}

async function answerCorrectly(page: Page) {
  const id = await page.locator("input[type=radio]").first().getAttribute("name");
  const key = catalog.activities.find((a) => a.id === id)!.correct_option!;
  await page.locator(`input[type=radio][value=${key}]`).check();
  await page.getByRole("button", { name: "Submit response", exact: true }).click();
  await expect(page.getByText("Live analysis · server-graded", { exact: true })).toBeVisible();
}

test("landing offers a direct demo entry and shows Mira's recorded starting evidence", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("link", { name: /Try the 2-minute demo/ })).toHaveAttribute("href", "/learn?profile=demo_base_cases");
  await expect(page.getByRole("link", { name: "See all four learners", exact: true })).toHaveAttribute("href", "/class");
  const strip = page.getByRole("region", { name: "One learner, start to finish." });
  await expect(strip).toContainText("Base cases 0/3 correct");
  await expect(strip).toContainText("Function calls 3/3 correct");
  await expect(page.getByText("Phase 1", { exact: true })).toHaveCount(0);
});

for (const mobile of [false, true]) {
  test(`class overview works without the API and passes accessibility checks (${mobile ? "mobile" : "desktop"})`, async ({ page }) => {
    const calls: string[] = [];
    await page.route("**/api/v1/**", (route) => { calls.push(route.request().url()); return route.abort("failed"); });
    await page.setViewportSize(mobile ? { width: 360, height: 800 } : { width: 1440, height: 1000 });
    await page.goto("/class");
    await expect(page.getByRole("heading", { name: "Four learners. One map." })).toBeVisible();
    const table = page.getByRole("region", { name: "Concept states by learner" });
    await expect(table.getByRole("row")).toHaveCount(5);
    await expect(table.getByRole("rowheader", { name: /Mira/ })).toBeVisible();
    await table.focus(); await expect(table).toBeFocused();
    await expect(page.getByRole("link", { name: "Open Arjun's live sandbox →" })).toHaveAttribute("href", "/learn?profile=demo_upstream");
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await scan(page, "/class");
    expect(calls).toEqual([]);
  });
}

test("guided steps follow accepted evidence and the plan downloads as readable Markdown", async ({ page }) => {
  await page.goto("/learn");
  const guide = page.locator(".demo-guide");
  await expect(guide.locator("summary")).toHaveText("Guided demo · 1 of 5");
  await page.getByRole("button", { name: "Analyze this learner", exact: true }).click();
  await expect(page.getByText("Live analysis · server-graded", { exact: true })).toBeVisible();
  await expect(guide.locator("[aria-current=step]")).toContainText("Read the evidence and hypothesis");

  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download learning plan (.md)", exact: true }).click();
  const file = await download;
  expect(file.suggestedFilename()).toBe("learngraph-demo_base_cases-plan.md");
  const text = readFileSync(await file.path(), "utf8");
  expect(text).toContain("# Mira's learning plan");
  expect(text).toContain("base cases: 0/3 eligible correct");
  expect(text).toContain("Status: supported gap");
  expect(text).toContain("Observed correctness is not mastery");

  await answerCorrectly(page);
  await expect(guide.locator("[aria-current=step]")).toContainText("Answer fresh practice");
  await answerCorrectly(page);
  await expect(guide.locator("[aria-current=step]")).toContainText("Take a different reassessment");
  await answerCorrectly(page);
  await expect(guide.locator("[aria-current=step]")).toContainText("Compare seed and current evidence");
  await expect(guide.locator("li.done")).toHaveCount(4);
});

test("an upstream hypothesis is drawn on the graph and explained with real responses", async ({ page }) => {
  await enter(page, "/learn?profile=demo_upstream");
  const caption = page.locator(".concept-map figcaption");
  await expect(caption).toContainText("Highlighted: the current hypothesis path,");
  expect(await page.locator(".graph-node.on-path").count()).toBeGreaterThan(1);
  expect(await page.locator(".graph-edge.on-path").count()).toBeGreaterThan(0);
  await expect(page.locator(".gap-card").first()).toContainText("is a prerequisite of");
  await page.getByText("Inspect diagnosis evidence", { exact: true }).first().click();
  const rows = page.locator(".gap-card").first().locator(".why-evidence li");
  expect(await rows.count()).toBeGreaterThan(0);
  await expect(rows.first()).toContainText("synthetic seed");
  await page.getByRole("button", { name: "List view", exact: true }).click();
  await expect(page.getByText("On the current hypothesis path", { exact: true }).first()).toBeVisible();
});

test("a recorded example exports its plan without any API request", async ({ page }) => {
  await page.route("**/api/v1/**", (route) => route.abort("failed"));
  await page.goto("/examples/demo_upstream");
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download learning plan (.md)", exact: true }).click();
  const text = readFileSync(await (await download).path(), "utf8");
  expect(text).toContain("prerecorded example");
  expect(text).toContain("upstream gap");
});
