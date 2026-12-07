# E4 summary

Records: 1500 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | A1 coupled lifecycle | 32000 | 150 | 0.400 | 0.693 | 0.544 | 0.049 | 0.207 | 0.793 | 0.560 | 28875.0 | 81.1 | 1.000 | 0.000 |
| deepseek7b | A4 evict + recall | 32000 | 150 | 0.373 | 0.707 | 0.529 | 0.028 | 0.173 | 0.827 | 0.000 | 27520.6 | 29.2 | 0.987 | 0.000 |
| deepseek7b | A3 observation deletion | 32000 | 150 | 0.400 | 0.700 | 0.542 | 0.042 | 0.193 | 0.807 | 0.587 | 29032.7 | 28.8 | 0.987 | 0.000 |
| deepseek7b | A5 summary reset | 32000 | 150 | 0.393 | 0.700 | 0.541 | 0.028 | 0.160 | 0.840 | 0.593 | 28772.6 | 50.6 | 0.993 | 0.000 |
| deepseek7b | A2 transcript only | 32000 | 150 | 0.427 | 0.733 | 0.583 | 0.132 | 0.880 | 0.120 | 0.347 | 28715.1 | 66.4 | 0.953 | 0.000 |
| qwen7b | A1 coupled lifecycle | 32000 | 150 | 0.453 | 0.767 | 0.601 | 0.132 | 0.853 | 0.160 | 0.233 | 28072.6 | 77.8 | 0.940 | 0.000 |
| qwen7b | A4 evict + recall | 32000 | 150 | 0.427 | 0.753 | 0.585 | 0.160 | 0.987 | 0.020 | 0.000 | 27110.8 | 60.5 | 0.940 | 0.000 |
| qwen7b | A3 observation deletion | 32000 | 150 | 0.420 | 0.753 | 0.578 | 0.139 | 0.993 | 0.033 | 0.193 | 27043.6 | 61.3 | 0.987 | 0.000 |
| qwen7b | A5 summary reset | 32000 | 150 | 0.433 | 0.767 | 0.592 | 0.146 | 0.993 | 0.020 | 0.280 | 27818.1 | 62.6 | 0.913 | 0.000 |
| qwen7b | A2 transcript only | 32000 | 150 | 0.467 | 0.733 | 0.602 | 0.201 | 0.993 | 0.013 | 0.080 | 27872.2 | 86.3 | 0.920 | 0.000 |

## Arms against full adaptive (E2 reference)

| model | comparator | pairs | reference_only | comparator_only | diff | ci_low | ci_high | p_holm | a12_mrr |
|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | coupled_lifecycle | 150 | 8 | 4 | 0.027 | -0.006 | 0.062 | 0.867 | 0.527 |
| deepseek7b | transcript_only | 150 | 17 | 17 | 0.000 | -0.120 | 0.105 | 1.000 | 0.517 |
| deepseek7b | observation_deletion | 150 | 6 | 2 | 0.027 | 0.000 | 0.054 | 0.867 | 0.517 |
| deepseek7b | evict_recall | 150 | 10 | 2 | 0.053 | 0.007 | 0.100 | 0.193 | 0.533 |
| deepseek7b | summary_reset | 150 | 7 | 2 | 0.033 | -0.022 | 0.096 | 0.719 | 0.507 |
| qwen7b | coupled_lifecycle | 150 | 6 | 11 | -0.033 | -0.067 | 0.000 | 1.000 | 0.483 |
| qwen7b | transcript_only | 150 | 8 | 15 | -0.047 | -0.101 | 0.007 | 1.000 | 0.470 |
| qwen7b | observation_deletion | 150 | 6 | 6 | 0.000 | -0.061 | 0.071 | 1.000 | 0.507 |
| qwen7b | evict_recall | 150 | 9 | 10 | -0.007 | -0.049 | 0.035 | 1.000 | 0.497 |
| qwen7b | summary_reset | 150 | 7 | 9 | -0.013 | -0.056 | 0.032 | 1.000 | 0.490 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | coupled_lifecycle | 6.740 | 4150.9 | 133.2 | source 53%, behavior 16%, relations 14%, _dialogue 6% | 0.054 | 1.000 | 13889 |
| deepseek7b | evict_recall | 6.067 | 4405.2 | 131.1 | source 46%, _dialogue 19%, behavior 14%, relations 12% | 0.057 | 1.000 | 14475.0 |
| deepseek7b | observation_deletion | 6.773 | 4159.1 | 127.3 | source 54%, behavior 16%, relations 14%, _dialogue 6% | 0.059 | 1.000 | 13882.0 |
| deepseek7b | summary_reset | 6.440 | 4137.7 | 123.6 | source 53%, behavior 16%, relations 14%, _dialogue 6% | 0.056 | 0.436 | 14084.0 |
| deepseek7b | transcript_only | 7.220 | 3686.3 | 290.9 | source 61%, report 16%, _dialogue 13%, _system 6% | 0.018 | 1.000 | 11715 |
| qwen7b | coupled_lifecycle | 5.147 | 4840.4 | 614.1 | source 34%, observations 22%, behavior 11%, _dialogue 10% | 0.009 | 1.000 | 19105.0 |
| qwen7b | evict_recall | 4.933 | 4868.3 | 627.1 | source 33%, observations 21%, _dialogue 13%, behavior 10% | 0.009 | 0.999 | 19729.0 |
| qwen7b | observation_deletion | 5.087 | 4717.1 | 599.4 | source 34%, observations 20%, behavior 11%, _dialogue 10% | 0.009 | 0.999 | 18919 |
| qwen7b | summary_reset | 4.920 | 4822.7 | 614.8 | source 35%, observations 21%, behavior 11%, hypotheses 10% | 0.010 | 0.908 | 19014.0 |
| qwen7b | transcript_only | 5.967 | 3970.1 | 701.2 | source 43%, _dialogue 23%, new_observations 18%, report 11% | 0.007 | 0.999 | 13978 |
