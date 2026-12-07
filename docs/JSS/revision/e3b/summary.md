# E3B summary

Records: 300 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | Observation-only | 32000 | 150 | 0.347 | 0.747 | 0.531 | 0.076 | 0.953 | 0.047 | 0.000 | 29735.5 | 69.4 | 0.887 | 0.000 |
| qwen7b | Observation-only | 32000 | 150 | 0.460 | 0.780 | 0.609 | 0.174 | 0.980 | 0.020 | 0.000 | 28852.1 | 115.4 | 0.873 | 0.000 |

## Padded minus unpadded observation-only view (E2 reference)

| model | pairs | top1_padded | top1_plain | padded_only | plain_only | diff | ci_low | ci_high | p | a12_mrr | request_chars_padded | request_chars_plain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | 150 | 0.347 | 0.427 | 7 | 19 | -0.080 | -0.176 | 0.013 | 0.029 | 0.467 | 14491.5 | 11620 |
| qwen7b | 150 | 0.460 | 0.500 | 9 | 15 | -0.040 | -0.127 | 0.052 | 0.307 | 0.470 | 19708 | 12863.5 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | stateless_summary | 6.760 | 4081.7 | 317.1 | source 58%, report 16%, padding 16%, _system 5% | 0.018 | 1.000 | 14491.5 |
| qwen7b | stateless_summary | 5.473 | 4526.7 | 744.7 | source 42%, padding 29%, summary 13%, report 11% | 0.007 | 0.999 | 19708 |
