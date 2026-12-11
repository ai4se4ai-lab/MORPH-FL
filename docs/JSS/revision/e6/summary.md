# E6 summary

Records: 7470 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | cell_D0H0I0P0R0 | 32000 | 747 | 0.446 | 0.743 | 0.580 | 0.122 | 0.787 | 0.213 | 0.000 | 29868.4 | 53.4 | 0.910 | 0.000 |
| deepseek7b | Fixed reset | 32000 | 747 | 0.368 | 0.724 | 0.523 | 0.021 | 0.181 | 0.819 | 0.835 | 29091.8 | 29.0 | 0.975 | 0.000 |
| deepseek7b | Full adaptive | 32000 | 747 | 0.378 | 0.726 | 0.528 | 0.022 | 0.173 | 0.827 | 0.489 | 28647.7 | 43.0 | 0.973 | 0.000 |
| deepseek7b | Continuous | 32000 | 747 | 0.380 | 0.724 | 0.529 | 0.021 | 0.142 | 0.858 | 0.000 | 27708.0 | 28.3 | 0.989 | 0.000 |
| deepseek7b | Observation-only | 32000 | 747 | 0.458 | 0.740 | 0.585 | 0.113 | 0.795 | 0.205 | 0.000 | 29850.9 | 63.1 | 0.920 | 0.000 |
| qwen7b | cell_D0H0I0P0R0 | 32000 | 747 | 0.521 | 0.756 | 0.627 | 0.228 | 0.985 | 0.020 | 0.000 | 28905.0 | 86.7 | 0.880 | 0.000 |
| qwen7b | Fixed reset | 32000 | 747 | 0.443 | 0.734 | 0.574 | 0.158 | 0.960 | 0.059 | 0.956 | 28323.9 | 60.0 | 0.906 | 0.000 |
| qwen7b | Full adaptive | 32000 | 747 | 0.448 | 0.728 | 0.576 | 0.155 | 0.960 | 0.060 | 0.249 | 27610.2 | 74.8 | 0.929 | 0.000 |
| qwen7b | Continuous | 32000 | 747 | 0.434 | 0.728 | 0.566 | 0.155 | 0.917 | 0.107 | 0.000 | 26849.4 | 58.1 | 0.932 | 0.000 |
| qwen7b | Observation-only | 32000 | 747 | 0.530 | 0.746 | 0.632 | 0.225 | 0.984 | 0.020 | 0.000 | 29005.2 | 96.2 | 0.851 | 0.000 |

## Paired file Top-1, full adaptive minus comparator (Holm per model)

| model | comparator | pairs | reference_only | comparator_only | diff | ci_low | ci_high | p_holm | equivalent | a12_mrr |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | no_forgetting | 747 | 11 | 13 | -0.003 | -0.014 | 0.009 | 0.839 | yes | 0.497 |
| deepseek7b | fixed_reset | 747 | 19 | 12 | 0.009 | -0.009 | 0.032 | 0.562 | yes | 0.504 |
| deepseek7b | stateless_summary | 747 | 49 | 109 | -0.080 | -0.136 | -0.030 | 0.000 | no | 0.477 |
| qwen7b | no_forgetting | 747 | 34 | 23 | 0.015 | -0.008 | 0.035 | 0.370 | yes | 0.511 |
| qwen7b | fixed_reset | 747 | 34 | 30 | 0.005 | -0.018 | 0.023 | 0.708 | yes | 0.499 |
| qwen7b | stateless_summary | 747 | 44 | 105 | -0.082 | -0.125 | -0.043 | 0.000 | no | 0.456 |

## Seed stability (R1-C8)

| model | variant | seeds | top1_by_seed | seed_share | unstable_issues | issues |
|---|---|---|---|---|---|---|
| deepseek7b | cell_D0H0I0P0R0 | 3 | 43.0 / 43.8 / 47.0 | 0.231 | 64 | 249 |
| deepseek7b | fixed_reset | 3 | 37.3 / 37.3 / 35.7 | 0.088 | 23 | 249 |
| deepseek7b | morph | 3 | 36.9 / 38.6 / 37.8 | 0.080 | 21 | 249 |
| deepseek7b | no_forgetting | 3 | 39.4 / 37.3 / 37.3 | 0.068 | 18 | 249 |
| deepseek7b | stateless_summary | 3 | 47.0 / 45.0 / 45.4 | 0.227 | 63 | 249 |
| qwen7b | cell_D0H0I0P0R0 | 3 | 51.8 / 50.2 / 54.2 | 0.136 | 38 | 249 |
| qwen7b | fixed_reset | 3 | 45.8 / 42.6 / 44.6 | 0.170 | 47 | 249 |
| qwen7b | morph | 3 | 45.8 / 42.6 / 46.2 | 0.206 | 57 | 249 |
| qwen7b | no_forgetting | 3 | 45.0 / 40.2 / 45.0 | 0.171 | 47 | 249 |
| qwen7b | stateless_summary | 3 | 52.6 / 52.2 / 54.2 | 0.129 | 36 | 249 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | cell_D0H0I0P0R0 | 7.904 | 3499.5 | 279.6 | source 69%, report 18%, _system 6%, summary 3% | 0.017 | 1.000 | 11320.0 |
| deepseek7b | fixed_reset | 6.843 | 4125.3 | 125.7 | source 56%, behavior 17%, relations 15%, _system 5% | 0.054 | 1.000 | 13701.5 |
| deepseek7b | morph | 6.659 | 4180.7 | 121.7 | source 53%, behavior 16%, relations 14%, _dialogue 7% | 0.053 | 1.000 | 13786.0 |
| deepseek7b | no_forgetting | 6.145 | 4389.5 | 119.8 | source 47%, _dialogue 18%, behavior 14%, relations 12% | 0.053 | 1.000 | 14242.0 |
| deepseek7b | stateless_summary | 7.894 | 3498.6 | 282.8 | source 69%, report 18%, _system 7%, summary 2% | 0.018 | 1.000 | 11305 |
| qwen7b | cell_D0H0I0P0R0 | 6.736 | 3564.5 | 726.5 | source 52%, summary 27%, report 14%, _system 5% | 0.006 | 0.999 | 12856.5 |
| qwen7b | fixed_reset | 5.427 | 4666.8 | 552.2 | source 39%, observations 22%, behavior 12%, relations 10% | 0.010 | 1.000 | 18184.5 |
| qwen7b | morph | 5.256 | 4707.5 | 545.9 | source 36%, observations 20%, behavior 11%, _dialogue 9% | 0.010 | 1.000 | 18414.5 |
| qwen7b | no_forgetting | 5.058 | 4765.2 | 543.6 | source 34%, observations 19%, _dialogue 14%, behavior 10% | 0.010 | 1.000 | 19244.0 |
| qwen7b | stateless_summary | 6.739 | 3573.2 | 730.9 | source 53%, summary 26%, report 14%, _system 5% | 0.007 | 0.999 | 12930.0 |
