# E2 summary

Records: 1200 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | Fixed reset | 32000 | 150 | 0.400 | 0.700 | 0.542 | 0.049 | 0.207 | 0.793 | 0.893 | 29509.2 | 29.4 | 0.980 | 0.000 |
| deepseek7b | Full adaptive | 32000 | 150 | 0.427 | 0.713 | 0.565 | 0.049 | 0.193 | 0.807 | 0.607 | 28955.1 | 44.7 | 0.993 | 0.000 |
| deepseek7b | Continuous | 32000 | 150 | 0.373 | 0.700 | 0.527 | 0.021 | 0.180 | 0.820 | 0.000 | 27252.7 | 28.3 | 1.000 | 0.000 |
| deepseek7b | Observation-only | 32000 | 150 | 0.427 | 0.767 | 0.581 | 0.111 | 0.907 | 0.093 | 0.000 | 29919.3 | 65.8 | 0.933 | 0.000 |
| qwen7b | Fixed reset | 32000 | 150 | 0.420 | 0.767 | 0.580 | 0.160 | 0.993 | 0.027 | 0.987 | 28374.9 | 62.9 | 0.900 | 0.000 |
| qwen7b | Full adaptive | 32000 | 150 | 0.420 | 0.760 | 0.577 | 0.146 | 0.993 | 0.047 | 0.267 | 27369.3 | 76.9 | 0.927 | 0.000 |
| qwen7b | Continuous | 32000 | 150 | 0.433 | 0.767 | 0.587 | 0.139 | 0.987 | 0.047 | 0.000 | 26928.7 | 62.6 | 0.960 | 0.000 |
| qwen7b | Observation-only | 32000 | 150 | 0.500 | 0.787 | 0.638 | 0.208 | 1.000 | 0.000 | 0.000 | 29334.3 | 100.1 | 0.873 | 0.000 |

## Paired file Top-1, full adaptive minus comparator (Holm per model)

| model | comparator | pairs | reference_only | comparator_only | diff | ci_low | ci_high | p_holm | equivalent | a12_mrr |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | no_forgetting | 150 | 8 | 0 | 0.053 | 0.007 | 0.111 | 0.023 | no | 0.530 |
| deepseek7b | fixed_reset | 150 | 6 | 2 | 0.027 | -0.007 | 0.076 | 0.578 | no | 0.513 |
| deepseek7b | stateless_summary | 150 | 15 | 15 | 0.000 | -0.085 | 0.076 | 1.000 | no | 0.523 |
| qwen7b | no_forgetting | 150 | 5 | 7 | -0.013 | -0.059 | 0.032 | 1.000 | no | 0.497 |
| qwen7b | fixed_reset | 150 | 6 | 6 | 0.000 | -0.039 | 0.035 | 1.000 | yes | 0.500 |
| qwen7b | stateless_summary | 150 | 4 | 16 | -0.080 | -0.163 | 0.000 | 0.035 | no | 0.437 |

## Seed stability (R1-C8)

| model | variant | seeds | top1_by_seed | seed_share | unstable_issues | issues |
|---|---|---|---|---|---|---|
| deepseek7b | fixed_reset | 3 | 42.0 / 38.0 / 40.0 | 0.093 | 5 | 50 |
| deepseek7b | morph | 3 | 42.0 / 42.0 / 44.0 | 0.109 | 6 | 50 |
| deepseek7b | no_forgetting | 3 | 40.0 / 36.0 / 36.0 | 0.095 | 5 | 50 |
| deepseek7b | stateless_summary | 3 | 44.0 / 44.0 / 40.0 | 0.164 | 9 | 50 |
| qwen7b | fixed_reset | 3 | 42.0 / 40.0 / 44.0 | 0.164 | 9 | 50 |
| qwen7b | morph | 3 | 42.0 / 42.0 / 42.0 | 0.146 | 8 | 50 |
| qwen7b | no_forgetting | 3 | 40.0 / 48.0 / 42.0 | 0.181 | 10 | 50 |
| qwen7b | stateless_summary | 3 | 54.0 / 48.0 / 48.0 | 0.142 | 8 | 50 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | fixed_reset | 6.933 | 4124.2 | 131.9 | source 56%, behavior 17%, relations 15%, _system 5% | 0.063 | 1.000 | 13713.0 |
| deepseek7b | morph | 6.787 | 4142.1 | 124.3 | source 54%, behavior 16%, relations 14%, _dialogue 6% | 0.053 | 1.000 | 13729.0 |
| deepseek7b | no_forgetting | 6.027 | 4393.9 | 128.1 | source 46%, _dialogue 19%, behavior 14%, relations 12% | 0.051 | 1.000 | 14452.0 |
| deepseek7b | stateless_summary | 7.820 | 3508.6 | 317.4 | source 69%, report 18%, _system 6%, summary 2% | 0.016 | 1.000 | 11620 |
| qwen7b | fixed_reset | 5.207 | 4826.1 | 623.6 | source 38%, observations 23%, behavior 11%, hypotheses 11% | 0.009 | 0.999 | 18781 |
| qwen7b | morph | 5.053 | 4800.6 | 615.5 | source 35%, observations 21%, behavior 11%, hypotheses 10% | 0.009 | 0.999 | 19102.0 |
| qwen7b | no_forgetting | 4.973 | 4806.9 | 607.7 | source 33%, observations 20%, _dialogue 13%, behavior 10% | 0.009 | 0.999 | 19848.5 |
| qwen7b | stateless_summary | 6.867 | 3504.8 | 767.2 | source 55%, summary 24%, report 14%, _system 5% | 0.006 | 0.999 | 12863.5 |
