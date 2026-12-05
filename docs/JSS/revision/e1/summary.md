# E1 summary

Records: 1200 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | Fixed reset | 32000 | 150 | 0.380 | 0.700 | 0.532 | 0.021 | 0.160 | 0.840 | 0.900 | 29396.6 | 31.4 | 0.907 | 2.167 |
| deepseek7b | Full adaptive | 32000 | 150 | 0.393 | 0.700 | 0.541 | 0.028 | 0.153 | 0.847 | 0.547 | 28945.1 | 57.6 | 0.947 | 2.081 |
| deepseek7b | Continuous | 32000 | 150 | 0.400 | 0.693 | 0.540 | 0.014 | 0.147 | 0.853 | 0.000 | 27863.2 | 30.7 | 1.000 | 1.795 |
| deepseek7b | Observation-only | 32000 | 150 | 0.440 | 0.780 | 0.600 | 0.132 | 0.887 | 0.113 | 0.000 | 29844.5 | 67.8 | 0.907 | 0.000 |
| qwen7b | Fixed reset | 32000 | 150 | 0.427 | 0.760 | 0.585 | 0.146 | 0.973 | 0.040 | 0.980 | 28267.0 | 60.8 | 0.913 | 0.416 |
| qwen7b | Full adaptive | 32000 | 150 | 0.427 | 0.753 | 0.581 | 0.153 | 0.960 | 0.067 | 0.293 | 27773.3 | 76.9 | 0.947 | 0.442 |
| qwen7b | Continuous | 32000 | 150 | 0.407 | 0.753 | 0.572 | 0.160 | 0.960 | 0.080 | 0.000 | 26557.6 | 60.4 | 0.973 | 0.324 |
| qwen7b | Observation-only | 32000 | 150 | 0.493 | 0.780 | 0.631 | 0.160 | 1.000 | 0.007 | 0.000 | 29315.0 | 100.2 | 0.873 | 0.000 |

## Paired file Top-1, full adaptive minus comparator (Holm per model)

| model | comparator | pairs | reference_only | comparator_only | diff | ci_low | ci_high | p_holm | equivalent | a12_mrr |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | no_forgetting | 150 | 1 | 2 | -0.007 | -0.033 | 0.013 | 1.000 | yes | 0.507 |
| deepseek7b | fixed_reset | 150 | 4 | 2 | 0.013 | -0.013 | 0.038 | 1.000 | yes | 0.510 |
| deepseek7b | stateless_summary | 150 | 13 | 20 | -0.047 | -0.121 | 0.026 | 0.889 | no | 0.470 |
| qwen7b | no_forgetting | 150 | 8 | 5 | 0.020 | -0.026 | 0.075 | 1.000 | no | 0.500 |
| qwen7b | fixed_reset | 150 | 7 | 7 | 0.000 | -0.053 | 0.059 | 1.000 | yes | 0.493 |
| qwen7b | stateless_summary | 150 | 6 | 16 | -0.067 | -0.132 | 0.000 | 0.157 | no | 0.433 |

## Seed stability (R1-C8)

| model | variant | seeds | top1_by_seed | seed_share | unstable_issues | issues |
|---|---|---|---|---|---|---|
| deepseek7b | fixed_reset | 3 | 36.0 / 40.0 / 38.0 | 0.075 | 4 | 50 |
| deepseek7b | morph | 3 | 40.0 / 40.0 / 38.0 | 0.093 | 5 | 50 |
| deepseek7b | no_forgetting | 3 | 42.0 / 40.0 / 38.0 | 0.037 | 2 | 50 |
| deepseek7b | stateless_summary | 3 | 48.0 / 44.0 / 40.0 | 0.144 | 8 | 50 |
| qwen7b | fixed_reset | 3 | 44.0 / 42.0 / 42.0 | 0.109 | 6 | 50 |
| qwen7b | morph | 3 | 42.0 / 42.0 / 44.0 | 0.109 | 6 | 50 |
| qwen7b | no_forgetting | 3 | 38.0 / 42.0 / 42.0 | 0.166 | 9 | 50 |
| qwen7b | stateless_summary | 3 | 50.0 / 50.0 / 48.0 | 0.178 | 10 | 50 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | fixed_reset | 6.787 | 4183.8 | 147.7 | source 56%, behavior 17%, relations 15%, _system 5% | 0.044 | 1.000 | 13942.0 |
| deepseek7b | morph | 6.660 | 4207.4 | 138.7 | source 53%, behavior 16%, relations 14%, _dialogue 7% | 0.046 | 1.000 | 13964 |
| deepseek7b | no_forgetting | 6.093 | 4432.1 | 140.6 | source 45%, _dialogue 20%, behavior 14%, relations 12% | 0.042 | 1.000 | 14527.0 |
| deepseek7b | stateless_summary | 7.813 | 3516.8 | 302.9 | source 69%, report 18%, _system 7%, summary 2% | 0.017 | 1.000 | 11579.5 |
| qwen7b | fixed_reset | 5.267 | 4774.4 | 592.8 | source 39%, observations 22%, behavior 12%, hypotheses 11% | 0.010 | 1.000 | 18577.0 |
| qwen7b | morph | 5.147 | 4804.0 | 592.3 | source 35%, observations 21%, behavior 11%, hypotheses 10% | 0.009 | 0.999 | 18912.5 |
| qwen7b | no_forgetting | 4.933 | 4781.1 | 602.2 | source 33%, observations 20%, _dialogue 13%, behavior 10% | 0.009 | 1.000 | 19812.0 |
| qwen7b | stateless_summary | 6.847 | 3512.1 | 769.5 | source 55%, summary 23%, report 14%, _system 5% | 0.006 | 0.999 | 12861 |
