import Link from "next/link";
import data from "@/lib/generated/examples-full-v1.json";
import { parse } from "@/lib/protocol";
import type { AnalysisBundle, SeedResponse } from "@/lib/protocol";
import { label } from "@/components/learning-evidence";

export const metadata = { title: "Class overview (synthetic) · LearnGraph AI" };

const order = ["ready", "developing", "early", "weak", "unknown"] as const;

export default function ClassOverview() {
  const learners = data.examples.map((e) => ({
    seed: parse<SeedResponse>("SeedResponse", e.seed),
    bundle: parse<AnalysisBundle>("AnalysisBundle", e.analysis),
  }));
  const concepts = learners[0].seed.concepts;
  const weakCount = (id: string) => learners.filter(({ bundle }) =>
    bundle.estimates.find((x) => x.concept_id === id)?.performance_state === "weak").length;
  const attention = concepts.map((c) => ({ id: c.id, weak: weakCount(c.id) }))
    .filter((c) => c.weak > 0).sort((a, b) => b.weak - a.weak || a.id.localeCompare(b.id));
  return <main className="learn-shell document-shell">
    <header className="learn-header"><Link className="brand" href="/">LearnGraph <span className="brand-ai">AI</span></Link>
      <span className="state-pill">Mentor preview · synthetic · read only</span></header>
    <nav className="learn-nav" aria-label="Learning navigation"><Link href="/learn">Live demo</Link><Link href="/examples">Recorded examples</Link><Link href="/methodology">Methodology & limits</Link></nav>
    <p className="eyebrow">CLASS OVERVIEW</p><h1>Four learners. One map.</h1>
    <p className="document-lede">A read-only mentor view of the four synthetic learners at their recorded starting points ({new Date(data.recorded_at).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" })}).
      It makes no live request, stores nothing and is not a real class: there are no accounts, assignments or student records.</p>

    <section className="learn-panel" aria-labelledby="attention-title">
      <h2 id="attention-title">Where evidence shows a weakness</h2>
      {attention.length ? <ul className="attention-list">{attention.map((c) =>
        <li key={c.id}><strong>{label(c.id)}</strong><span>{c.weak} of {learners.length} learners · weak</span></li>)}</ul>
        : <p>No concept is weak for any learner.</p>}
      <p className="learn-muted">Counts use each learner&apos;s supported or early estimates only. Unassessed concepts are not counted as weak.</p>
    </section>

    <div className="audit-table-scroll class-table-scroll" role="region" aria-label="Concept states by learner" tabIndex={0}>
      <table className="audit-table class-table">
        <caption>Observed state by concept (eligible correct / eligible responses)</caption>
        <thead><tr><th scope="col">Learner</th>{concepts.map((c) => <th scope="col" key={c.id}>{label(c.id)}</th>)}</tr></thead>
        <tbody>{learners.map(({ seed, bundle }) => <tr key={seed.profile.id}>
          <th scope="row">{seed.profile.name}<small>{label(seed.profile.archetype)}</small></th>
          {concepts.map((c) => {
            const e = bundle.estimates.find((x) => x.concept_id === c.id);
            const state = e?.performance_state ?? "unknown";
            return <td key={c.id} className={`cell-${state}`}>
              <span>{label(state)}</span>{e && e.eligible_count > 0 && <small>{e.successes}/{e.eligible_count}</small>}
            </td>;
          })}
        </tr>)}</tbody>
      </table>
    </div>
    <p className="learn-muted">States: {order.map(label).join(", ")}. Every state is written in text; colour only repeats it.</p>

    <div className="example-grid">{learners.map(({ seed, bundle }) => {
      const top = bundle.diagnosis.candidates[0];
      const next = bundle.plan.items.find((i) => i.readiness === "ready");
      return <article className="learn-panel" key={seed.profile.id}>
        <span className="state-pill">{label(seed.profile.archetype)} · focus {label(bundle.focus_concept_id)}</span>
        <h2>{seed.profile.name}</h2>
        <p><strong>{bundle.diagnosis.status === "supported_gap" ? "Supported hypothesis" : label(bundle.diagnosis.status)}</strong>
          {top && <>: {top.path.map(label).join(" → ")}</>}</p>
        {bundle.diagnosis.evidence_requests.length > 0 && <p className="learn-muted">Needs more evidence on {bundle.diagnosis.evidence_requests.slice(0, 3).map((r) => label(r.concept_id)).join(", ")}{bundle.diagnosis.evidence_requests.length > 3 ? " and others" : ""}.</p>}
        <p className="learn-muted">Suggested next step: {next ? `${label(next.role)} on ${label(next.concept_id)} (${label(next.reason)})` : label(bundle.plan.status)}.</p>
        <p><Link className="example-link" href={`/examples/${seed.profile.id}`}>Inspect {seed.profile.name}&apos;s evidence →</Link></p>
        <p><Link className="example-link" href={`/learn?profile=${seed.profile.id}`}>Open {seed.profile.name}&apos;s live sandbox →</Link></p>
      </article>;
    })}</div>
    <footer className="learn-footer"><p>Synthetic demonstration only. Real mentor access would require accounts, explicit assignments, authorization checks and audit records, which this project deliberately does not include.</p><Link href="/methodology">Read the limitations</Link></footer>
  </main>;
}
