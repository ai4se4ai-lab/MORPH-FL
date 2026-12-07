# E5 summary

Records: 1916 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | Full adaptive | 64000 | 844 | 0.418 | 0.714 | 0.561 | 0.049 | 0.229 | 0.771 | 0.322 | 58184.2 | 47.9 | 0.987 | 0.000 |
| qwen7b | Full adaptive | 64000 | 1072 | 0.462 | 0.751 | 0.605 | 0.167 | 0.987 | 0.027 | 0.290 | 56461.5 | 79.5 | 0.948 | 0.000 |

## Forked counterfactuals at the first trigger (reset minus continue)

| model | setting | shadow_runs | triggered | pairs | reset_only_top1 | continue_only_top1 | p | mrr_diff | mrr_ci_low | mrr_ci_high | a12_mrr | pool_reset | pool_continue |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | default | 150 | 135 | 135 | 2 | 2 | 1.000 | -0.001 | -0.011 | 0.010 | 0.496 | 0.267 | 0.185 |
| deepseek7b | misdirection | 150 | 137 | 137 | 5 | 5 | 1.000 | 0.001 | -0.030 | 0.029 | 0.493 | 0.292 | 0.197 |
| qwen7b | default | 150 | 92 | 92 | 1 | 2 | 1.000 | -0.012 | -0.029 | 0.000 | 0.495 | 1.000 | 0.978 |
| qwen7b | lowered | 150 | 121 | 121 | 3 | 4 | 1.000 | -0.010 | -0.052 | 0.024 | 0.500 | 1.000 | 0.992 |
| qwen7b | misdirection | 150 | 98 | 98 | 0 | 0 | 1.000 | -0.004 | -0.010 | 0.000 | 0.490 | 0.990 | 0.969 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | morph | 9.968 | 5690.2 | 146.9 | source 39%, _dialogue 31%, behavior 11%, relations 10% | 0.059 | 1.000 | 15317 |
| qwen7b | morph | 7.576 | 6793.2 | 659.9 | source 27%, _dialogue 25%, observations 20%, hypotheses 9% | 0.011 | 1.000 | 21902 |
