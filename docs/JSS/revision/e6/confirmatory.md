# E6 confirmatory analysis (pre-registered, doi:10.5281/zenodo.24979167)

Records: 7470 on 249 issues; seeds [1, 2, 3]; O* = cell_D0H0I0P0R0.
Excluded before analysis: sympy__sympy-18667 (the patch yields no file target in the pre-fix source).

## H1: equivalence to continuous context (file Top-1, ±5 pp, 90% cluster interval)

| hypothesis | model | comparator | pairs | diff | ci90_low | ci90_high | decision |
|---|---|---|---|---|---|---|---|
| H1a | deepseek7b | morph | 747 | -0.003 | -0.012 | 0.007 | equivalent within ±5 pp |
| H1b | deepseek7b | fixed_reset | 747 | -0.012 | -0.029 | 0.004 | equivalent within ±5 pp |
| H1a | qwen7b | morph | 747 | 0.015 | -0.004 | 0.033 | equivalent within ±5 pp |
| H1b | qwen7b | fixed_reset | 747 | 0.009 | -0.011 | 0.033 | equivalent within ±5 pp |

## H2 and H3: superiority over continuous context (exact McNemar, Holm over 6)

| hypothesis | model | comparator | outcome | pairs | comparator_only | continuous_only | diff | ci95_low | ci95_high | p | p_holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H2a | deepseek7b | stateless_summary | top1 | 747 | 108 | 50 | 0.078 | 0.022 | 0.135 | 0.000 | 0.000 | yes |
| H2b | deepseek7b | cell_D0H0I0P0R0 | top1 | 747 | 101 | 52 | 0.066 | 0.001 | 0.117 | 0.000 | 0.000 | yes |
| H3 | deepseek7b | stateless_summary | has_hypotheses | 747 | 503 | 15 | 0.653 | 0.572 | 0.717 | 0.000 | 0.000 | yes |
| H2a | qwen7b | stateless_summary | top1 | 747 | 118 | 46 | 0.096 | 0.054 | 0.139 | 0.000 | 0.000 | yes |
| H2b | qwen7b | cell_D0H0I0P0R0 | top1 | 747 | 110 | 45 | 0.087 | 0.052 | 0.126 | 0.000 | 0.000 | yes |
| H3 | qwen7b | stateless_summary | has_hypotheses | 747 | 56 | 6 | 0.067 | 0.034 | 0.095 | 0.000 | 0.000 | yes |

## Decisions (section 6)

- H1a (deepseek7b, morph): equivalent within ±5 pp.
- H1b (deepseek7b, fixed_reset): equivalent within ±5 pp.
- H1a (qwen7b, morph): equivalent within ±5 pp.
- H1b (qwen7b, fixed_reset): equivalent within ±5 pp.
- H2a: supported for both models.
- H2b: supported for both models.
- H3: supported for both models.
- Abstract (section 6): H2 holds for both 7B models; the improvement may be stated with its scope.

## Secondary outcomes (descriptive)

Means per run; mrr_diff is the paired file-MRR difference to continuous context with its
95% cluster interval; backed = hypothesis-backed Top-1.

| model | variant | runs | top1 | mrr | function_top1 | function_mrr | backed | has_hypotheses | tokens | seconds | mrr_diff | mrr_low | mrr_high | a12_mrr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | cell_D0H0I0P0R0 | 747 | 0.446 | 0.580 | 0.116 | 0.126 | 0.367 | 0.787 | 29868.4 | 53.4 | 0.050 | 0.013 | 0.083 | 0.520 |
| deepseek7b | fixed_reset | 747 | 0.368 | 0.523 | 0.020 | 0.020 | 0.055 | 0.181 | 29091.8 | 29.0 | -0.007 | -0.018 | 0.004 | 0.492 |
| deepseek7b | morph | 747 | 0.378 | 0.528 | 0.021 | 0.021 | 0.050 | 0.173 | 28647.7 | 43.0 | -0.002 | -0.006 | 0.003 | 0.497 |
| deepseek7b | no_forgetting | 747 | 0.380 | 0.529 | 0.020 | 0.020 | 0.046 | 0.142 | 27708.0 | 28.3 | – | – | – | – |
| deepseek7b | stateless_summary | 747 | 0.458 | 0.585 | 0.108 | 0.114 | 0.376 | 0.795 | 29850.9 | 63.1 | 0.055 | 0.023 | 0.091 | 0.522 |
| qwen7b | cell_D0H0I0P0R0 | 747 | 0.521 | 0.627 | 0.218 | 0.250 | 0.518 | 0.985 | 28905.0 | 86.7 | 0.060 | 0.038 | 0.085 | 0.552 |
| qwen7b | fixed_reset | 747 | 0.443 | 0.574 | 0.151 | 0.163 | 0.434 | 0.960 | 28323.9 | 60.0 | 0.008 | -0.007 | 0.025 | 0.510 |
| qwen7b | morph | 747 | 0.448 | 0.576 | 0.149 | 0.164 | 0.440 | 0.960 | 27610.2 | 74.8 | 0.010 | -0.003 | 0.023 | 0.511 |
| qwen7b | no_forgetting | 747 | 0.434 | 0.566 | 0.149 | 0.163 | 0.415 | 0.917 | 26849.4 | 58.1 | – | – | – | – |
| qwen7b | stateless_summary | 747 | 0.530 | 0.632 | 0.216 | 0.253 | 0.526 | 0.984 | 29005.2 | 96.2 | 0.066 | 0.037 | 0.094 | 0.552 |

## LLM-free controls (descriptive)

| variant | runs | top1 | mrr |
|---|---|---|---|
| bm25 | 249 | 0.394 | 0.538 |
| graph | 249 | 0.394 | 0.539 |

Robustness check: the mixed-effects logistic model of section 5 was not fitted, because no
GLMM package is available in the analysis environment; no decision depends on it.
