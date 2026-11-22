import Link from "next/link";
import data from "@/lib/generated/evaluation-full-v1.json";

export const metadata = { title: "Measured synthetic audit · LearnGraph AI" };
const source = "https://github.com/Pranjaltyagi76/LearnGraphAI/blob/main/";
const names: Record<string, string> = { global_rate: "Global rate", concept_smoothed: "Per-concept smoothing", lowest_estimate: "Lowest estimate", prerequisite_aware: "Prerequisite aware", random_eligible: "Random eligible" };
const metric = (n: number | null) => n === null ? "Undefined" : n.toFixed(6);

export default function Evaluation() {
  const summary = data.summary;
  const prediction = summary.prediction[0];
  return <main className="learn-shell document-shell" id="audit">
    <a className="skip-link" href="#audit-results">Skip to audit results</a>
    <Link className="brand" href="/">LearnGraph <span className="brand-ai">AI</span></Link>
    <nav className="learn-nav" aria-label="Learning navigation"><Link href="/learn">Live demo</Link><Link href="/examples">Recorded examples</Link><Link href="/methodology">Methodology & limits</Link></nav>
    <p className="eyebrow">MEASURED / SYNTHETIC / READ ONLY</p><h1>What held up. What didn’t.</h1>
    <p className="document-lede">A frozen full-track audit, measured on 21 November 2026. These are recorded engineering results, not your sandbox’s live analysis or evidence of student learning.</p>
    <section className="learn-panel" id="audit-results"><h2>The prediction comparison</h2>
      <p>12 training groups, 12 development cases, 24 test cases. Test predictions use only each response’s preceding history. The global rate is fitted on training responses only.</p>
      <p>{prediction.eligible_predictions} eligible test predictions: {prediction.positive_outcomes} correct and {prediction.negative_outcomes} incorrect; {prediction.excluded_events} excluded events. Lower log loss and Brier are better. Higher ROC AUC and average precision describe ranking.</p>
      <div className="audit-table-scroll" role="region" aria-label="Prediction results table" tabIndex={0}><table className="audit-table"><caption>Test prediction results · rounded to six decimal places</caption><thead><tr><th scope="col">Baseline</th><th scope="col">Log loss ↓</th><th scope="col">Brier ↓</th><th scope="col">ROC AUC ↑</th><th scope="col">Average precision ↑</th></tr></thead><tbody>{summary.prediction.map((row) => <tr key={row.baseline}><th scope="row">{names[row.baseline]}</th><td>{metric(row.log_loss)}</td><td>{metric(row.brier)}</td><td>{metric(row.roc_auc)}</td><td>{metric(row.pr_auc)}</td></tr>)}</tbody></table></div>
      <p><strong>Per-concept smoothing performed worse on log loss and Brier.</strong> Better ranking metrics do not cancel that result or establish overall superiority. Outcomes are heavily correct-skewed. No scoring policy was tuned on these test outputs.</p>
    </section>
    <section className="learn-panel"><h2>Diagnosis and plans</h2><p>Both diagnosis methods tied on 16 authored gap cases: Precision@1, Recall@3 and reciprocal rank were 1. They emitted candidates on 16 of 24 cases, with zero false diagnoses on three no-gap controls. Three missing-evidence and two no-trigger controls complete the packet. These small constructed counts are not general accuracy estimates.</p>
      <p>All three plan comparators emitted 85 items across 24 checked plans. Catalog and prerequisite checks passed; 18 reassessment items were distinct, and one exhaustion case was handled honestly. This verifies the declared constraints in this packet, not whether a plan helps someone learn.</p>
      <p><a href={`${source}evaluation/results/phase5-full-v1/report.md`}>Inspect the report, all baselines and per-case outputs →</a></p>
    </section>
    <section className="learn-panel"><h2>How far this evidence reaches</h2><ul>{summary.limitations.map((limit) => <li key={limit}>{limit}</li>)}</ul><p>The four demo profiles are excluded. Independent human content validation is deferred under the owner-approved synthetic-demo scope. This audit did not change the immutable live release or add an API evaluation summary.</p></section>
    <details className="release-details"><summary>Artifact provenance & reproduction</summary><p>Evaluation: {summary.evaluation_version} · {summary.scenario_version} · {summary.model_version}. Measurement: <time dateTime={summary.measured_at}>{summary.measured_at}</time>.</p><p className="event-id">Freeze/source commit: {summary.source_commit}</p><p className="event-id">Compatible release hash: {data.release_hash}</p><p className="event-id">Test artifact SHA-256: {data.artifact_sha256}</p><p className="event-id">Run manifest SHA-256: {data.manifest_sha256}</p><p>From <code>backend/</code>: <code>uv run --frozen python -m scripts.evaluate_full --check ../evaluation/results/phase5-full-v1</code>. The website’s summary is checked against the measured artifact during CI.</p><p><a href={`${source}${data.artifact}`}>Exact test artifact</a> · <a href={`${source}${data.manifest}`}>Run manifest</a> · <a href={`${source}evaluation/model_card.md`}>Model card</a></p></details>
    <footer className="learn-footer"><Link href="/learn">Try the live loop →</Link><Link href="/examples">Inspect recorded examples →</Link></footer>
  </main>;
}
