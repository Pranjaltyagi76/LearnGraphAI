# BKT rerun on varied synthetic data — v1

Protocol fixed before measurement: [bkt_varied_protocol.md](../../bkt_varied_protocol.md). Measured at commit 573b989. Simulator output (varied-sim-v1), public, not blind.

Fitted on 2242 training responses in 558 learner-concept sequences. Shared BKT, grid maximum likelihood over 10241 points: L0=0.65, T=0.0, G=0.3, S=0.15; training log-likelihood -1323.272868; at grid edge: p_guess, p_learn. Per-concept BKT fitted 11 concepts separately; tabulation used the shared fit. Global rate 0.670971.

## Test (1667 predictions)

| Model | Log loss | Brier | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: |
| Global rate | 0.665766 | 0.236258 | 0.500000 | 0.625675 |
| Per-concept smoothing | 0.651639 | 0.229875 | 0.617912 | 0.699350 |
| Shared BKT | 0.638755 | 0.222122 | 0.626438 | 0.705097 |
| Per-concept BKT | 0.652557 | 0.227337 | 0.610406 | 0.696180 |
| Oracle (reference only) | 0.533192 | 0.179163 | 0.788932 | 0.858245 |

- Shared BKT beats both baselines on: log_loss, brier, roc_auc, pr_auc.
- Per-concept BKT beats both baselines on: brier.

## Development (861 predictions)

| Model | Log loss | Brier | ROC AUC | Average precision |
| --- | ---: | ---: | ---: | ---: |
| Global rate | 0.610072 | 0.209532 | 0.500000 | 0.703833 |
| Per-concept smoothing | 0.612680 | 0.211448 | 0.682787 | 0.812585 |
| Shared BKT | 0.555607 | 0.186023 | 0.691481 | 0.818592 |
| Per-concept BKT | 0.563290 | 0.189416 | 0.671685 | 0.811499 |
| Oracle (reference only) | 0.448415 | 0.144433 | 0.835081 | 0.914790 |

- Shared BKT beats both baselines on: log_loss, brier, roc_auc, pr_auc.
- Per-concept BKT beats both baselines on: log_loss, brier.

## Sensitivity (descriptive, shared BKT)

3 grid points lie within 1.0 nat of the best training log-likelihood. Across them, test log loss ranges 0.638755–0.641472, Brier 0.222122–0.223161, ROC AUC 0.626438–0.626921.

The oracle row uses the simulator's true probabilities and is not a model. Per-row probabilities, per-concept fits, hashes and environment are in the adjacent JSON files. Results describe fit to this simulator only, not real learners, mastery or learning gains.
