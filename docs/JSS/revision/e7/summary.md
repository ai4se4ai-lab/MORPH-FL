# E7 summary

Records: 2400 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | Fixed reset | 16000 | 100 | 0.390 | 0.700 | 0.536 | 0.021 | 0.120 | 0.880 | 0.640 | 13554.8 | 17.4 | 0.990 | 0.000 |
| deepseek7b | Fixed reset | 48000 | 100 | 0.400 | 0.700 | 0.541 | 0.052 | 0.280 | 0.720 | 0.950 | 45064.7 | 54.2 | 0.980 | 0.000 |
| deepseek7b | Fixed reset | 64000 | 100 | 0.370 | 0.700 | 0.531 | 0.042 | 0.360 | 0.640 | 0.950 | 60954.8 | 60.5 | 0.960 | 0.000 |
| deepseek7b | Full adaptive | 16000 | 100 | 0.400 | 0.700 | 0.543 | 0.010 | 0.100 | 0.900 | 0.000 | 13598.1 | 58.5 | 0.980 | 0.000 |
| deepseek7b | Full adaptive | 48000 | 100 | 0.380 | 0.700 | 0.530 | 0.062 | 0.280 | 0.720 | 0.760 | 45271.7 | 52.3 | 0.940 | 0.000 |
| deepseek7b | Full adaptive | 64000 | 100 | 0.420 | 0.730 | 0.566 | 0.052 | 0.300 | 0.700 | 0.870 | 61377.1 | 57.9 | 0.960 | 0.000 |
| deepseek7b | Continuous | 16000 | 100 | 0.390 | 0.700 | 0.538 | 0.021 | 0.090 | 0.910 | 0.000 | 13630.5 | 32.7 | 1.000 | 0.000 |
| deepseek7b | Continuous | 48000 | 100 | 0.410 | 0.700 | 0.549 | 0.031 | 0.200 | 0.800 | 0.000 | 43727.2 | 47.6 | 0.990 | 0.000 |
| deepseek7b | Continuous | 64000 | 100 | 0.390 | 0.710 | 0.546 | 0.042 | 0.230 | 0.770 | 0.000 | 57292.4 | 65.6 | 1.000 | 0.000 |
| deepseek7b | Observation-only | 16000 | 100 | 0.400 | 0.730 | 0.568 | 0.104 | 0.820 | 0.180 | 0.000 | 13904.3 | 42.5 | 0.910 | 0.000 |
| deepseek7b | Observation-only | 48000 | 100 | 0.410 | 0.740 | 0.568 | 0.115 | 0.910 | 0.090 | 0.000 | 46055.9 | 109.5 | 0.920 | 0.000 |
| deepseek7b | Observation-only | 64000 | 100 | 0.400 | 0.780 | 0.576 | 0.135 | 0.940 | 0.060 | 0.000 | 61103.9 | 122.4 | 0.720 | 0.000 |
| qwen7b | Fixed reset | 16000 | 100 | 0.410 | 0.730 | 0.566 | 0.156 | 0.960 | 0.100 | 0.110 | 12333.3 | 37.7 | 0.940 | 0.000 |
| qwen7b | Fixed reset | 48000 | 100 | 0.410 | 0.750 | 0.571 | 0.167 | 1.000 | 0.020 | 0.980 | 44528.1 | 93.1 | 0.900 | 0.000 |
| qwen7b | Fixed reset | 64000 | 100 | 0.410 | 0.720 | 0.558 | 0.156 | 1.000 | 0.030 | 0.980 | 59523.3 | 115.0 | 0.920 | 0.000 |
| qwen7b | Full adaptive | 16000 | 100 | 0.390 | 0.720 | 0.548 | 0.146 | 0.950 | 0.140 | 0.000 | 12597.2 | 75.7 | 0.920 | 0.000 |
| qwen7b | Full adaptive | 48000 | 100 | 0.410 | 0.750 | 0.566 | 0.156 | 1.000 | 0.010 | 0.510 | 43436.9 | 111.2 | 0.860 | 0.000 |
| qwen7b | Full adaptive | 64000 | 100 | 0.420 | 0.750 | 0.574 | 0.219 | 1.000 | 0.040 | 0.640 | 56763.5 | 116.7 | 0.950 | 0.000 |
| qwen7b | Continuous | 16000 | 100 | 0.410 | 0.740 | 0.568 | 0.104 | 0.970 | 0.070 | 0.000 | 12461.0 | 39.7 | 0.910 | 0.000 |
| qwen7b | Continuous | 48000 | 100 | 0.470 | 0.750 | 0.606 | 0.146 | 0.990 | 0.020 | 0.000 | 41431.0 | 99.4 | 0.950 | 0.000 |
| qwen7b | Continuous | 64000 | 100 | 0.440 | 0.740 | 0.585 | 0.156 | 0.990 | 0.040 | 0.000 | 55361.1 | 110.2 | 0.940 | 0.000 |
| qwen7b | Observation-only | 16000 | 100 | 0.480 | 0.740 | 0.612 | 0.167 | 0.990 | 0.060 | 0.000 | 14040.9 | 67.9 | 0.760 | 0.000 |
| qwen7b | Observation-only | 48000 | 100 | 0.490 | 0.780 | 0.626 | 0.208 | 1.000 | 0.000 | 0.000 | 44722.4 | 136.7 | 0.810 | 0.000 |
| qwen7b | Observation-only | 64000 | 100 | 0.530 | 0.820 | 0.661 | 0.177 | 1.000 | 0.000 | 0.000 | 59782.9 | 163.4 | 0.870 | 0.000 |

## Paired file Top-1, full adaptive minus comparator (Holm per model)

| model | comparator | pairs | reference_only | comparator_only | diff | ci_low | ci_high | p_holm | equivalent | a12_mrr |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | no_forgetting | 300 | 9 | 8 | 0.003 | -0.028 | 0.033 | 1.000 | yes | 0.493 |
| deepseek7b | fixed_reset | 300 | 11 | 7 | 0.013 | -0.007 | 0.037 | 1.000 | yes | 0.515 |
| deepseek7b | stateless_summary | 300 | 29 | 30 | -0.003 | -0.060 | 0.056 | 1.000 | no | 0.497 |
| qwen7b | no_forgetting | 300 | 10 | 20 | -0.033 | -0.077 | 0.006 | 0.197 | no | 0.488 |
| qwen7b | fixed_reset | 300 | 17 | 18 | -0.003 | -0.033 | 0.019 | 1.000 | yes | 0.500 |
| qwen7b | stateless_summary | 300 | 8 | 36 | -0.093 | -0.160 | -0.035 | 0.000 | no | 0.433 |

## Seed stability (R1-C8)

| model | variant | seeds | top1_by_seed | seed_share | unstable_issues | issues |
|---|---|---|---|---|---|---|
| deepseek7b | fixed_reset | 2 | 39.3 / 38.0 | 0.187 | 12 | 50 |
| deepseek7b | morph | 2 | 41.3 / 38.7 | 0.181 | 11 | 50 |
| deepseek7b | no_forgetting | 2 | 40.0 / 39.3 | 0.123 | 8 | 50 |
| deepseek7b | stateless_summary | 2 | 40.7 / 40.0 | 0.205 | 14 | 50 |
| qwen7b | fixed_reset | 2 | 40.7 / 41.3 | 0.246 | 16 | 50 |
| qwen7b | morph | 2 | 40.0 / 41.3 | 0.272 | 17 | 50 |
| qwen7b | no_forgetting | 2 | 42.0 / 46.0 | 0.225 | 15 | 50 |
| qwen7b | stateless_summary | 2 | 51.3 / 48.7 | 0.164 | 11 | 50 |

## Paired file Top-1 per budget (Holm per model and budget)

| budget | model | comparator | pairs | reference_only | comparator_only | diff | ci_low | ci_high | p_holm |
|---|---|---|---|---|---|---|---|---|---|
| 16000 | deepseek7b | no_forgetting | 100 | 2 | 1 | 0.010 | -0.021 | 0.043 | 1.000 |
| 16000 | deepseek7b | fixed_reset | 100 | 2 | 1 | 0.010 | -0.021 | 0.043 | 1.000 |
| 16000 | deepseek7b | stateless_summary | 100 | 9 | 9 | 0.000 | -0.075 | 0.085 | 1.000 |
| 16000 | qwen7b | no_forgetting | 100 | 2 | 4 | -0.020 | -0.060 | 0.010 | 1.000 |
| 16000 | qwen7b | fixed_reset | 100 | 3 | 5 | -0.020 | -0.049 | 0.000 | 1.000 |
| 16000 | qwen7b | stateless_summary | 100 | 2 | 11 | -0.090 | -0.150 | -0.038 | 0.067 |
| 48000 | deepseek7b | no_forgetting | 100 | 2 | 5 | -0.030 | -0.083 | 0.010 | 1.000 |
| 48000 | deepseek7b | fixed_reset | 100 | 2 | 4 | -0.020 | -0.070 | 0.040 | 1.000 |
| 48000 | deepseek7b | stateless_summary | 100 | 7 | 10 | -0.030 | -0.098 | 0.041 | 1.000 |
| 48000 | qwen7b | no_forgetting | 100 | 3 | 9 | -0.060 | -0.118 | -0.010 | 0.292 |
| 48000 | qwen7b | fixed_reset | 100 | 6 | 6 | 0.000 | -0.054 | 0.059 | 1.000 |
| 48000 | qwen7b | stateless_summary | 100 | 3 | 11 | -0.080 | -0.180 | 0.027 | 0.172 |
| 64000 | deepseek7b | no_forgetting | 100 | 5 | 2 | 0.030 | -0.019 | 0.078 | 0.906 |
| 64000 | deepseek7b | fixed_reset | 100 | 7 | 2 | 0.050 | 0.000 | 0.112 | 0.539 |
| 64000 | deepseek7b | stateless_summary | 100 | 13 | 11 | 0.020 | -0.047 | 0.089 | 0.906 |
| 64000 | qwen7b | no_forgetting | 100 | 5 | 7 | -0.020 | -0.100 | 0.058 | 1.000 |
| 64000 | qwen7b | fixed_reset | 100 | 8 | 7 | 0.010 | -0.040 | 0.068 | 1.000 |
| 64000 | qwen7b | stateless_summary | 100 | 3 | 14 | -0.110 | -0.194 | -0.031 | 0.038 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | fixed_reset | 8.767 | 4392.9 | 153.6 | source 55%, behavior 16%, relations 14%, _system 5% | 0.055 | 1.000 | 13913.0 |
| deepseek7b | morph | 8.647 | 4494.6 | 141.0 | source 53%, behavior 16%, relations 14%, _dialogue 6% | 0.056 | 1.000 | 13836.0 |
| deepseek7b | no_forgetting | 7.040 | 5296.1 | 132.4 | source 41%, _dialogue 27%, behavior 13%, relations 11% | 0.059 | 1.000 | 14886.0 |
| deepseek7b | stateless_summary | 10.0 | 3685.1 | 340.9 | source 68%, report 18%, _system 6%, summary 3% | 0.015 | 1.000 | 11687 |
| qwen7b | fixed_reset | 6.453 | 5352.4 | 659.2 | source 36%, observations 25%, hypotheses 12%, behavior 11% | 0.010 | 0.999 | 19641.0 |
| qwen7b | morph | 5.973 | 5653.4 | 641.1 | source 32%, observations 23%, _dialogue 11%, hypotheses 10% | 0.009 | 1.000 | 19463.5 |
| qwen7b | no_forgetting | 5.437 | 6064.4 | 634.1 | source 28%, _dialogue 24%, observations 18%, behavior 9% | 0.009 | 0.999 | 20948 |
| qwen7b | stateless_summary | 8.280 | 3979.0 | 793.4 | source 50%, summary 30%, report 13%, _system 4% | 0.007 | 0.999 | 13636.5 |
