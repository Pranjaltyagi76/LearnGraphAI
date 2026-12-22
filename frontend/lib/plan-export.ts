import type { AnalysisBundle, SeedResponse } from "@/lib/protocol";

const words = (value: string) => value.replaceAll("_", " ");

/** Readable Markdown summary of one accepted analysis bundle. Pure and deterministic. */
export function planMarkdown(seed: SeedResponse, bundle: AnalysisBundle, source: "live" | "recorded"): string {
  const focus = bundle.estimates.find((e) => e.concept_id === bundle.focus_concept_id);
  const activity = new Map(seed.activities.map((a) => [a.id, a]));
  const lines = [
    `# ${seed.profile.name}'s learning plan`,
    "",
    `Synthetic learner · ${source === "live" ? "browser-local live analysis" : "prerecorded example"} · focus: ${words(bundle.focus_concept_id)}`,
    "",
    "## Evidence",
    "",
    focus?.estimate == null
      ? `- ${words(bundle.focus_concept_id)}: not assessed (no correctness estimate)`
      : `- ${words(bundle.focus_concept_id)}: ${focus.successes}/${focus.eligible_count} eligible correct · ${(focus.estimate * 100).toFixed(1)}% smoothed observed correctness · ${words(focus.evidence_state)} · ${words(focus.performance_state)}`,
    ...bundle.estimates
      .filter((e) => e.concept_id !== bundle.focus_concept_id && e.estimate !== null)
      .map((e) => `- ${words(e.concept_id)}: ${e.successes}/${e.eligible_count} eligible correct · ${words(e.performance_state)}`),
    "",
    "## Hypothesis",
    "",
    `Status: ${words(bundle.diagnosis.status)}`,
    ...bundle.diagnosis.candidates.map((c) =>
      `- ${words(c.concept_id)} (${words(c.relation)} gap): ${c.path.map(words).join(" → ")} · based on ${c.evidence_event_ids.length} eligible responses`),
    ...bundle.diagnosis.evidence_requests.map((r) =>
      `- Needs ${r.needed_observations} more eligible observation(s) on ${words(r.concept_id)} (${words(r.reason)})`),
    "",
    "## Next steps",
    "",
    `Plan: ${words(bundle.plan.mode)} · ${words(bundle.plan.status)}`,
    ...bundle.plan.items.map((item, index) => {
      const a = activity.get(item.activity_id);
      const title = a?.kind === "lesson" ? a.title : a?.kind === "question" ? a.prompt.split("\n")[0] : item.activity_id;
      const locked = item.readiness === "locked"
        ? ` · locked until ready: ${item.blocked_by_concept_ids.map(words).join(", ") || "earlier step"}`
        : "";
      return `${index + 1}. ${words(item.role)} · ${words(item.concept_id)} · ${words(item.reason)}${locked}\n   ${title}`;
    }),
    ...(bundle.plan.items.length ? [] : ["No permitted fresh activity remains for this focus."]),
    "",
    "## Limits",
    "",
    "Observed correctness is not mastery, causal proof, or a learning-gain claim. The prerequisite path is an instructional hypothesis. All learners and responses are synthetic demo data.",
    "",
    `Release ${bundle.versions.release_id} · ${bundle.versions.catalog_version} · ${bundle.versions.graph_version} · ${bundle.versions.model_version} · history digest ${bundle.history_digest}`,
    "",
  ];
  return lines.join("\n");
}

export function downloadPlan(seed: SeedResponse, bundle: AnalysisBundle, source: "live" | "recorded") {
  const blob = new Blob([planMarkdown(seed, bundle, source)], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `learngraph-${seed.profile.id}-plan.md`;
  a.click();
  URL.revokeObjectURL(url);
}
