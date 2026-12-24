import Link from "next/link";
import data from "@/lib/generated/evaluation-full-v1.json";
import bkt from "@/lib/generated/evaluation-bkt-v1.json";

export const metadata = { title: "Measured synthetic audit · LearnGraph AI" };
const source = "https://github.com/Pranjaltyagi76/LearnGraphAI/blob/main/";
const names: Record<string, string> = { global_rate: "Global rate", concept_smoothed: "Per-concept smoothing", lowest_estimate: "Lowest estimate", prerequisite_aware: "Prerequisite aware", random_eligible: "Random eligible" };
const metric = (n: number | null) => n === null ? "Undefined" : n.toFixed(6);
const bktNames = { global_rate: "Global rate", concept_smoothed: "Per-concept smoothing", bkt: "BKT (offline)" } as const;
const pattern = (p: string) => p.split("").map((c) => c === "1" ? "right" : "wrong").join(", ");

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
    <section className="learn-panel" id="bkt" aria-labelledby="bkt-heading"><h2 id="bkt-heading">A later offline check: BKT</h2>
      <p className="eyebrow">RESEARCH ONLY · MEASURED <time dateTime={bkt.measured_at}>{bkt.measured_at.slice(0, 10)}</time></p>
      <p>The live analysis does not use BKT. Bayesian Knowledge Tracing was compared afterwards, offline, under a protocol committed before fitting. One shared four-parameter model with no forgetting was fitted by grid search ({bkt.grid_points.toLocaleString("en-US")} points) on the {bkt.training_responses} training responses in {bkt.training_sequences} sequences, then scored once on the same test predictions as above.</p>
      <p>Every training sequence has the same pattern ({bkt.training_patterns.map(pattern).join("; ")}). Fitted: initial knowledge {bkt.fitted.p_init.toFixed(2)}, learning {bkt.fitted.p_learn.toFixed(2)}, guess {bkt.fitted.p_guess.toFixed(2)}, slip {bkt.fitted.p_slip.toFixed(2)}. {bkt.at_grid_edge.length} of the 4 values sit at the edge of the searched grid, another sign of how little the data constrains them.</p>
      <div className="audit-table-scroll" role="region" aria-label="BKT comparison table" tabIndex={0}><table className="audit-table"><caption>Offline BKT versus the baselines · {bkt.test.bkt.eligible_predictions} test predictions</caption><thead><tr><th scope="col">Model</th><th scope="col">Log loss ↓</th><th scope="col">Brier ↓</th><th scope="col">ROC AUC ↑</th><th scope="col">Average precision ↑</th></tr></thead><tbody>{(["global_rate", "concept_smoothed", "bkt"] as const).map((key) => <tr key={key}><th scope="row">{bktNames[key]}</th><td>{metric(bkt.test[key].log_loss)}</td><td>{metric(bkt.test[key].brier)}</td><td>{metric(bkt.test[key].roc_auc)}</td><td>{metric(bkt.test[key].pr_auc)}</td></tr>)}</tbody></table></div>
      <p><strong>BKT beat both baselines on all four test metrics, but the result is fragile.</strong> {bkt.sensitivity.points} grid points fit the training data almost as well (within 1.0 nat). Across them, test log loss ranges {metric(bkt.sensitivity.log_loss.min)}–{metric(bkt.sensitivity.log_loss.max)} and ROC AUC {metric(bkt.sensitivity.roc_auc.min)}–{metric(bkt.sensitivity.roc_auc.max)}, so equally plausible fits can lose to the global rate.</p>
      <p>On the {bkt.development.bkt.eligible_predictions} development predictions, BKT’s log loss ({metric(bkt.development.bkt.log_loss)}) was worse than per-concept smoothing ({metric(bkt.development.concept_smoothed.log_loss)}). Twelve identical training sequences cannot support a general claim, and production analysis is unchanged.</p>
      <p><a href={`${source}${bkt.protocol}`}>Read the protocol</a> · <a href={`${source}${bkt.report}`}>Inspect the BKT report →</a></p>
    </section>
    <section className="learn-panel"><h2>Diagnosis and plans</h2><p>Both diagnosis methods tied on 16 authored gap cases: Precision@1, Recall@3 and reciprocal rank were 1. They emitted candidates on 16 of 24 cases, with zero false diagnoses on three no-gap controls. Three missing-evidence and two no-trigger controls complete the packet. These small constructed counts are not general accuracy estimates.</p>
      <p>All three plan comparators emitted 85 items across 24 checked plans. Catalog and prerequisite checks passed; 18 reassessment items were distinct, and one exhaustion case was handled honestly. This verifies the declared constraints in this packet, not whether a plan helps someone learn.</p>
      <p><a href={`${source}evaluation/results/phase5-full-v1/report.md`}>Inspect the report, all baselines and per-case outputs →</a></p>
    </section>
    <section className="learn-panel"><h2>How far this evidence reaches</h2><ul>{summary.limitations.map((limit) => <li key={limit}>{limit}</li>)}</ul><p>The four demo profiles are excluded. Independent human content validation is deferred under the owner-approved synthetic-demo scope. This audit did not change the immutable live release or add an API evaluation summary.</p></section>
    <details className="release-details"><summary>Artifact provenance & reproduction</summary><p>Evaluation: {summary.evaluation_version} · {summary.scenario_version} · {summary.model_version}. Measurement: <time dateTime={summary.measured_at}>{summary.measured_at}</time>.</p><p className="event-id">Freeze/source commit: {summary.source_commit}</p><p className="event-id">Compatible release hash: {data.release_hash}</p><p className="event-id">Test artifact SHA-256: {data.artifact_sha256}</p><p className="event-id">Run manifest SHA-256: {data.manifest_sha256}</p><p>From <code>backend/</code>: <code>uv run --frozen python -m scripts.evaluate_full --check ../evaluation/results/phase5-full-v1</code>. The website’s summary is checked against the measured artifact during CI.</p><p className="event-id">BKT run source commit: {bkt.source_commit}</p><p className="event-id">BKT run manifest SHA-256: {bkt.manifest_sha256}</p><p>BKT, from <code>backend/</code>: <code>uv run --frozen python -m scripts.evaluate_bkt --check ../evaluation/results/phase7-bkt-v1</code>.</p><p><a href={`${source}${data.artifact}`}>Exact test artifact</a> · <a href={`${source}${data.manifest}`}>Run manifest</a> · <a href={`${source}evaluation/model_card.md`}>Model card</a> · <a href={`${source}${bkt.manifest}`}>BKT manifest</a></p></details>
    <footer className="learn-footer"><Link href="/learn">Try the live loop →</Link><Link href="/examples">Inspect recorded examples →</Link></footer>
  </main>;
}
