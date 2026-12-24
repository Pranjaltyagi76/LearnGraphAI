# Difficulty-aware prediction on varied synthetic data — v2

Protocol fixed before measurement: [difficulty_protocol.md](../../difficulty_protocol.md). Measured at commit 96796d7. Simulator output (varied-sim-v1), public, not blind. The simulator uses catalog difficulty directly.

This run replaces [phase7-difficulty-v1](../phase7-difficulty-v1/report.md), whose floating-point output did not reproduce across platforms. The method is unchanged; exp and log are now computed in decimal arithmetic (protocol amendment 1).

Logistic models fitted on 2242 training responses with L2 penalty 1.0 (concept intercepts unpenalised). Non-intercept weights:

| Model | Iterations | wins | fails | difficulty | other |
| --- | ---: | ---: | ---: | ---: | ---: |
| PFA | 6 | 0.297776 | -0.545197 | — | — |
| PFA + difficulty | 6 | 0.429867 | -0.417538 | -1.719470 | — |
| PFA + difficulty + ability | 6 | 0.303157 | -0.225434 | -1.638976 | 0.725789 |

## Test (1667 predictions)

| Model | Log loss | Brier | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: |
| Global rate | 0.665766 | 0.236258 | 0.500000 | 0.625675 |
| Per-concept smoothing | 0.651639 | 0.229875 | 0.617912 | 0.699350 |
| Shared BKT | 0.638755 | 0.222122 | 0.626438 | 0.705097 |
| PFA | 0.635419 | 0.221204 | 0.626351 | 0.713880 |
| PFA + difficulty | 0.631682 | 0.219721 | 0.631390 | 0.718668 |
| PFA + difficulty + ability | 0.605965 | 0.208417 | 0.693831 | 0.772140 |
| Oracle (reference only) | 0.533192 | 0.179163 | 0.788932 | 0.858245 |

- Difficulty helps (lower log loss and Brier than PFA): yes.
- PFA + difficulty beats the global rate, smoothing and shared BKT on: log_loss, brier, roc_auc, pr_auc.
- PFA + difficulty + ability beats the global rate, smoothing and shared BKT on: log_loss, brier, roc_auc, pr_auc.

## Development (861 predictions)

| Model | Log loss | Brier | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: |
| Global rate | 0.610072 | 0.209532 | 0.500000 | 0.703833 |
| Per-concept smoothing | 0.612680 | 0.211448 | 0.682787 | 0.812585 |
| Shared BKT | 0.555607 | 0.186023 | 0.691481 | 0.818592 |
| PFA | 0.550934 | 0.183968 | 0.699822 | 0.829114 |
| PFA + difficulty | 0.549540 | 0.183304 | 0.702113 | 0.828749 |
| PFA + difficulty + ability | 0.517640 | 0.170314 | 0.760661 | 0.855876 |
| Oracle (reference only) | 0.448415 | 0.144433 | 0.835081 | 0.914790 |

- Difficulty helps (lower log loss and Brier than PFA): yes.
- PFA + difficulty beats the global rate, smoothing and shared BKT on: log_loss, brier, roc_auc, pr_auc.
- PFA + difficulty + ability beats the global rate, smoothing and shared BKT on: log_loss, brier, roc_auc, pr_auc.

## Sensitivity (descriptive)

| Model | Penalty | Test log loss | Test Brier |
| --- | ---: | ---: | ---: |
| PFA + difficulty | 0.1 | 0.630298 | 0.219167 |
| PFA + difficulty | 10.0 | 0.634340 | 0.220821 |
| PFA + difficulty + ability | 0.1 | 0.604654 | 0.207920 |
| PFA + difficulty + ability | 10.0 | 0.608204 | 0.209323 |

Global-rate, smoothing, shared-BKT and oracle probabilities are copied unchanged from phase7-bkt-varied-v1. The oracle row is the simulator's true probability, not a model. Results describe fit to this simulator only, not real learners, mastery or learning gains, and do not show that authored difficulty is accurate for real learners.
