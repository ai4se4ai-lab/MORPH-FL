# E6 robustness check: Bayesian binomial mixed model (variational)

top1 ~ policy + (1|repo) + (1|repo:issue) + (1|seed), per model; reference: continuous.
Odds ratios with +/-1.96 posterior SD intervals; sd_* are posterior random-effect SDs.

| model | comparator | odds_ratio | or_low | or_high | sd_repo | sd_issue | sd_seed |
|---|---|---|---|---|---|---|---|
| deepseek7b | cell_D0H0I0P0R0 | 2.552 | 1.947 | 3.345 | 0.115 | 4.836 | 0.174 |
| deepseek7b | fixed_reset | 0.822 | 0.623 | 1.083 | 0.115 | 4.836 | 0.174 |
| deepseek7b | morph | 0.945 | 0.717 | 1.244 | 0.115 | 4.836 | 0.174 |
| deepseek7b | stateless_summary | 3.034 | 2.315 | 3.977 | 0.115 | 4.836 | 0.174 |
| qwen7b | cell_D0H0I0P0R0 | 3.165 | 2.421 | 4.137 | 0.109 | 4.961 | 0.303 |
| qwen7b | fixed_reset | 1.112 | 0.859 | 1.441 | 0.109 | 4.961 | 0.303 |
| qwen7b | morph | 1.193 | 0.921 | 1.546 | 0.109 | 4.961 | 0.303 |
| qwen7b | stateless_summary | 3.616 | 2.760 | 4.737 | 0.109 | 4.961 | 0.303 |
