# Varied synthetic response data v1 — protocol

**Status:** fixed before any data was generated. Committed and pushed before the generator ran. Nothing below was changed after looking at generated data or any model output.

## Why

The frozen `full-scenarios-v1` audit packet was written by hand to check diagnosis and plan behaviour. Its 12 training learners all answer with the same pattern (right, wrong, right, right), so it cannot support response-prediction experiments: the [offline BKT comparison](results/phase7-bkt-v1/report.md) fitted 48 identical-pattern responses, and near-equivalent fits gave very different test results. This data set exists only to give later prediction experiments (BKT again, recency weighting, difficulty adjustment) enough varied sequences to be meaningful.

## What it is and is not

- **Is:** a seeded, declared simulator's output, using the real 72 catalog questions, their authored difficulty and the real prerequisite graph of release `learngraph-full-v1`.
- **Is not:** real or realistic student data, educator-validated, or evidence about learning. Results on it show which models fit *this simulator*, nothing more.
- **Bias, disclosed in advance:** the simulator below is item-response style with per-response learning and prerequisite drag. It is deliberately neither BKT nor per-concept smoothing, but any model whose structure resembles the simulator (difficulty-aware, learning-aware) is favoured. Experiments must say so.
- **Not used by:** the production analysis, the frozen `full-scenarios-v1` audit, the immutable release, or the live site.

## Simulator `varied-sim-v1`

Every learner is independent. A learner's random stream is `random.Random` seeded with the first 8 bytes (big-endian) of SHA-256 of `"20261224:<learner_id>"`. The draw order is fixed in the generator code, which is committed before the data is frozen.

Per learner:

| Quantity | Definition |
| --- | --- |
| Ability θ | Normal(0, 1) |
| Learning rate r | Uniform(0.05, 0.35) logits per answered question |
| Persistent gap | With probability 0.30: one concept chosen uniformly from all 12, penalty m ~ Uniform(1.0, 2.5) |
| Concept offset δ_c | Normal(0, 0.5), drawn for all 12 concepts in graph order |
| Concepts studied K | Uniform integer 3–12; the learner studies the first K concepts in the release's prerequisite (topological) order |
| Questions per concept n_c | Uniform integer 2–6, answered in catalog order: diagnostic, practice 1–4, reassessment |

Initial skill, computed in graph order: s_c = θ + δ_c − m·[c is the gap] + 0.4 × mean over direct prerequisites p of min(0, s_p). Concepts with no prerequisite get no drag term.

Each question i on concept c, with catalog difficulty d_i:

- Item location b_i = 4 × (d_i − 0.4).
- P(correct) = 0.25 + 0.70 × σ(1.7 × (s_c − b_i)). The 0.25 floor is guessing among four options; the 0.05 gap to 1 is slipping.
- Outcome: correct if the next uniform draw is below P(correct).
- After the response, s_c increases by r (by r/2 on the gap concept), whether or not the answer was correct.

All responses are first attempts with `hints_used` 0, so every one is evidence-eligible under the current replay rules. There are no lessons, retries, hints or timing values. Events validate against the existing event contract, and each learner has one assessment run.

## Splits and files

- Disjoint learners: **80 train, 30 development, 60 test**, ids `varied_<split>_<nnn>`. Splits are fixed by id before generation; nothing is re-drawn.
- `evaluation/varied-scenarios.v1.json`: the learner event sequences only. This is the only file a model may read.
- `evaluation/varied-truth.v1.json`: per-learner simulator parameters, plus each response's true P(correct) and pre-response skill. Never a model input. Future experiments may use it only as a stated oracle reference (for example, the log loss of the true probabilities).
- `evaluation/varied-manifest.v1.json`: seed, simulator version, file hashes, release hash, split counts and descriptive counts computed from the data (responses, correct rate, distinct per-concept outcome patterns). It contains no model output.

## Freeze rules

1. The generator and its tests are committed before the files are written once with `--write`. A `--check` mode regenerates the files and requires identical bytes; CI runs it.
2. The data is not regenerated with another seed or new parameters after inspection. The only permitted fix is a defect that makes the data invalid under the event contract or this protocol. Any such fix is disclosed in the manifest and the roadmap.
3. Descriptive counts are reported as they come out. Every experiment on this data needs its own protocol, committed before it is measured, and its own results folder. Test-split outputs may not be used to tune anything.
4. Inputs are public, the simulator is known, and the item bank is shared across splits: no blind, item-held-out or real-world generalization claim is possible.
