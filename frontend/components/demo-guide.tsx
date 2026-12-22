import type { AnalysisBundle, SandboxRecord, SeedResponse } from "@/lib/protocol";

type Step = { title: string; detail: string; done: boolean };

/** Read-only walkthrough derived from accepted local events; it never submits anything. */
export function DemoGuide({ seed, record, bundle }: { seed: SeedResponse; record: SandboxRecord; bundle: AnalysisBundle | null }) {
  const roles = new Map(seed.activities.map((a) => [a.id, a.role]));
  const responses = record.acknowledged_events.filter((e) => e.kind === "response");
  const practiced = responses.filter((e) => roles.get(e.activity_id) === "practice").length;
  const reassessed = responses.some((e) => roles.get(e.activity_id) === "reassessment");
  const steps: Step[] = [
    { title: "Analyze the learner", detail: "Send the synthetic seed history for a live, server-graded analysis.", done: bundle !== null },
    { title: "Read the evidence and hypothesis", detail: "Check the eligible correct counts and why a gap is (or is not) supported.", done: responses.length > 0 },
    { title: "Answer fresh practice", detail: "Use the questions under “Your next steps”. Retries and lessons add no evidence.", done: practiced >= 2 || reassessed },
    { title: "Take a different reassessment", detail: "A new question on the same skill, not a repeat of the diagnostic.", done: reassessed },
    { title: "Compare seed and current evidence", detail: "The result is shown as observed; it may stay developing even after correct answers.", done: false },
  ];
  const current = steps.findIndex((s) => !s.done);
  return <details className="demo-guide" open>
    <summary>Guided demo · {current === -1 ? steps.length : current + 1} of {steps.length}</summary>
    <ol>{steps.map((s, i) => <li key={s.title} aria-current={i === current ? "step" : undefined}
      className={s.done ? "done" : i === current ? "current" : undefined}>
      <span className="guide-mark" aria-hidden="true">{s.done ? "✓" : i + 1}</span>
      <span><strong>{s.title}</strong>{s.done && <span className="visually-hidden"> (completed)</span>}<small>{s.detail}</small></span>
    </li>)}</ol>
  </details>;
}
