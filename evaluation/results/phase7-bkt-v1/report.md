# Offline BKT comparison — v1

Protocol fixed before measurement: [bkt_protocol.md](../../bkt_protocol.md). Measured at commit a30ed1e. Synthetic, public, not blind.

Shared BKT fitted on 48 training responses in 12 sequences (patterns: 1011). Grid maximum likelihood over 10241 points: L0=0.95, T=0.5, G=0.3, S=0.25; training log-likelihood -27.260016.

## Test (659 predictions)

| Model | Log loss | Brier | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: |
| global_rate | 0.415177 | 0.119409 | 0.500000 | 0.898331 |
| concept_smoothed | 0.540454 | 0.175670 | 0.926243 | 0.984753 |
| bkt | 0.399609 | 0.113362 | 0.928184 | 0.985068 |

## Development (36 predictions)

| Model | Log loss | Brier | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: |
| global_rate | 0.979343 | 0.380178 | 0.500000 | 0.333333 |
| concept_smoothed | 0.767528 | 0.284815 | 0.000000 | 0.333333 |
| bkt | 0.971423 | 0.377064 | 0.000000 | 0.333333 |

## Sensitivity (descriptive)

397 grid points lie within 1.0 nat of the best training log-likelihood. Across them, test log loss ranges 0.315192–0.459473, Brier 0.079502–0.137927, ROC AUC 0.717288–0.928184.

Baseline probabilities are copied unchanged from phase5-full-v1. Per-row BKT probabilities, history lengths, hashes and environment are in the adjacent JSON files. No result here is evidence about real learners, mastery or learning gains.
