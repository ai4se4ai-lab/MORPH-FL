# E3 summary

Records: 4800 (smoke runs excluded).

## Outcomes per condition

| model | variant | budget | n | top1 | top5 | mrr | function_top1 | pools | fallback_top1 | any_reset | tokens | seconds | budget_stop | ambiguity_duplicates |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | cell_D0H0I0P0R0 | 32000 | 150 | 0.420 | 0.747 | 0.579 | 0.125 | 0.900 | 0.100 | 0.000 | 29925.1 | 108.4 | 0.900 | 0.000 |
| deepseek7b | cell_D0H0I0P1R1 | 32000 | 150 | 0.420 | 0.733 | 0.576 | 0.104 | 0.700 | 0.300 | 0.347 | 29855.4 | 50.8 | 0.940 | 0.000 |
| deepseek7b | cell_D0H0I1P0R1 | 32000 | 150 | 0.367 | 0.733 | 0.536 | 0.062 | 0.520 | 0.480 | 0.587 | 29781.2 | 37.5 | 0.933 | 0.000 |
| deepseek7b | cell_D0H0I1P1R0 | 32000 | 150 | 0.407 | 0.720 | 0.556 | 0.097 | 0.487 | 0.513 | 0.000 | 29595.2 | 38.0 | 0.967 | 0.000 |
| deepseek7b | cell_D0H1I0P0R1 | 32000 | 150 | 0.380 | 0.733 | 0.551 | 0.125 | 0.853 | 0.160 | 0.767 | 30006.1 | 49.7 | 0.960 | 0.000 |
| deepseek7b | cell_D0H1I0P1R0 | 32000 | 150 | 0.387 | 0.707 | 0.549 | 0.097 | 0.500 | 0.507 | 0.000 | 29972.0 | 39.9 | 0.940 | 0.000 |
| deepseek7b | cell_D0H1I1P0R0 | 32000 | 150 | 0.393 | 0.693 | 0.543 | 0.042 | 0.193 | 0.807 | 0.000 | 29673.0 | 28.3 | 0.973 | 0.000 |
| deepseek7b | cell_D0H1I1P1R1 | 32000 | 150 | 0.380 | 0.700 | 0.534 | 0.028 | 0.173 | 0.827 | 0.627 | 29560.2 | 28.3 | 0.987 | 0.000 |
| deepseek7b | cell_D1H0I0P0R1 | 32000 | 150 | 0.427 | 0.793 | 0.597 | 0.132 | 0.873 | 0.127 | 0.487 | 28750.2 | 50.7 | 0.960 | 0.000 |
| deepseek7b | cell_D1H0I0P1R0 | 32000 | 150 | 0.400 | 0.733 | 0.567 | 0.083 | 0.660 | 0.347 | 0.000 | 28853.5 | 42.1 | 0.920 | 0.000 |
| deepseek7b | cell_D1H0I1P0R0 | 32000 | 150 | 0.360 | 0.740 | 0.531 | 0.049 | 0.447 | 0.553 | 0.000 | 27830.5 | 31.5 | 0.993 | 0.000 |
| deepseek7b | cell_D1H0I1P1R1 | 32000 | 150 | 0.393 | 0.720 | 0.548 | 0.090 | 0.480 | 0.520 | 0.300 | 28769.2 | 32.6 | 0.980 | 0.000 |
| deepseek7b | cell_D1H1I0P0R0 | 32000 | 150 | 0.380 | 0.740 | 0.558 | 0.111 | 0.753 | 0.253 | 0.000 | 27702.3 | 45.1 | 0.953 | 0.000 |
| deepseek7b | cell_D1H1I0P1R1 | 32000 | 150 | 0.387 | 0.700 | 0.546 | 0.083 | 0.500 | 0.500 | 0.253 | 29648.0 | 37.0 | 0.927 | 0.000 |
| deepseek7b | cell_D1H1I1P0R1 | 32000 | 150 | 0.413 | 0.707 | 0.557 | 0.042 | 0.200 | 0.800 | 0.693 | 28970.7 | 26.6 | 0.987 | 0.000 |
| deepseek7b | cell_D1H1I1P1R0 | 32000 | 150 | 0.367 | 0.700 | 0.523 | 0.014 | 0.180 | 0.820 | 0.000 | 27606.0 | 27.3 | 0.993 | 0.000 |
| qwen7b | cell_D0H0I0P0R0 | 32000 | 150 | 0.487 | 0.787 | 0.631 | 0.215 | 1.000 | 0.000 | 0.000 | 29638.1 | 123.0 | 0.833 | 0.000 |
| qwen7b | cell_D0H0I0P1R1 | 32000 | 150 | 0.480 | 0.753 | 0.615 | 0.160 | 1.000 | 0.000 | 0.100 | 28669.8 | 99.4 | 0.873 | 0.000 |
| qwen7b | cell_D0H0I1P0R1 | 32000 | 150 | 0.440 | 0.780 | 0.586 | 0.194 | 0.980 | 0.027 | 0.140 | 29112.6 | 83.0 | 0.913 | 0.000 |
| qwen7b | cell_D0H0I1P1R0 | 32000 | 150 | 0.447 | 0.760 | 0.595 | 0.146 | 0.980 | 0.027 | 0.000 | 28346.3 | 75.8 | 0.893 | 0.000 |
| qwen7b | cell_D0H1I0P0R1 | 32000 | 150 | 0.473 | 0.727 | 0.604 | 0.194 | 0.993 | 0.007 | 0.307 | 29668.7 | 79.5 | 0.860 | 0.000 |
| qwen7b | cell_D0H1I0P1R0 | 32000 | 150 | 0.453 | 0.733 | 0.597 | 0.132 | 1.000 | 0.000 | 0.000 | 28938.5 | 70.8 | 0.907 | 0.000 |
| qwen7b | cell_D0H1I1P0R0 | 32000 | 150 | 0.400 | 0.767 | 0.571 | 0.146 | 0.987 | 0.033 | 0.000 | 28905.8 | 65.5 | 0.887 | 0.000 |
| qwen7b | cell_D0H1I1P1R1 | 32000 | 150 | 0.433 | 0.753 | 0.586 | 0.146 | 0.993 | 0.033 | 0.247 | 28740.7 | 62.9 | 0.867 | 0.000 |
| qwen7b | cell_D1H0I0P0R1 | 32000 | 150 | 0.460 | 0.760 | 0.605 | 0.174 | 0.993 | 0.007 | 0.113 | 27894.9 | 76.5 | 0.913 | 0.000 |
| qwen7b | cell_D1H0I0P1R0 | 32000 | 150 | 0.493 | 0.767 | 0.633 | 0.188 | 0.993 | 0.007 | 0.000 | 27206.9 | 74.4 | 0.933 | 0.000 |
| qwen7b | cell_D1H0I1P0R0 | 32000 | 150 | 0.427 | 0.760 | 0.569 | 0.167 | 0.960 | 0.053 | 0.000 | 27450.6 | 68.2 | 0.953 | 0.000 |
| qwen7b | cell_D1H0I1P1R1 | 32000 | 150 | 0.433 | 0.760 | 0.586 | 0.153 | 0.980 | 0.020 | 0.100 | 27068.6 | 63.2 | 0.947 | 0.000 |
| qwen7b | cell_D1H1I0P0R0 | 32000 | 150 | 0.487 | 0.733 | 0.610 | 0.188 | 0.980 | 0.020 | 0.000 | 27819.3 | 72.2 | 0.920 | 0.000 |
| qwen7b | cell_D1H1I0P1R1 | 32000 | 150 | 0.473 | 0.720 | 0.603 | 0.153 | 1.000 | 0.007 | 0.100 | 27430.6 | 64.8 | 0.900 | 0.000 |
| qwen7b | cell_D1H1I1P0R1 | 32000 | 150 | 0.420 | 0.760 | 0.584 | 0.167 | 0.987 | 0.033 | 0.273 | 27689.7 | 62.4 | 0.893 | 0.000 |
| qwen7b | cell_D1H1I1P1R0 | 32000 | 150 | 0.433 | 0.753 | 0.583 | 0.153 | 0.987 | 0.033 | 0.000 | 26772.0 | 55.8 | 0.947 | 0.000 |

## Factorial effects (+/-1 coding; D dialogue, H hypotheses, I interpretation, P provenance, R adaptive reset)

| model | outcome | term | effect | ci_low | ci_high |
|---|---|---|---|---|---|
| deepseek7b | top1 | D | -0.003 | -0.014 | 0.009 |
| deepseek7b | top1 | H | -0.013 | -0.045 | 0.017 |
| deepseek7b | top1 | I | -0.015 | -0.057 | 0.020 |
| deepseek7b | top1 | P | 0.000 | -0.025 | 0.027 |
| deepseek7b | top1 | R | 0.007 | -0.011 | 0.023 |
| deepseek7b | top1 | DH | 0.005 | -0.012 | 0.027 |
| deepseek7b | top1 | DI | 0.000 | -0.015 | 0.015 |
| deepseek7b | top1 | DP | -0.008 | -0.031 | 0.013 |
| deepseek7b | top1 | DR | 0.022 | -0.016 | 0.058 |
| deepseek7b | top1 | HI | 0.020 | -0.012 | 0.053 |
| deepseek7b | top1 | HP | -0.012 | -0.039 | 0.016 |
| deepseek7b | top1 | HR | 0.002 | -0.011 | 0.013 |
| deepseek7b | top1 | IP | 0.003 | -0.023 | 0.025 |
| deepseek7b | top1 | IR | 0.000 | -0.017 | 0.016 |
| deepseek7b | top1 | PR | -0.002 | -0.013 | 0.009 |
| deepseek7b | mrr | D | 0.000 | -0.007 | 0.007 |
| deepseek7b | mrr | H | -0.016 | -0.037 | 0.003 |
| deepseek7b | mrr | I | -0.024 | -0.055 | -0.001 |
| deepseek7b | mrr | P | -0.007 | -0.025 | 0.012 |
| deepseek7b | mrr | R | 0.005 | -0.004 | 0.013 |
| deepseek7b | mrr | DH | 0.001 | -0.008 | 0.013 |
| deepseek7b | mrr | DI | -0.003 | -0.012 | 0.007 |
| deepseek7b | mrr | DP | -0.008 | -0.026 | 0.008 |
| deepseek7b | mrr | DR | 0.012 | -0.010 | 0.031 |
| deepseek7b | mrr | HI | 0.013 | -0.007 | 0.031 |
| deepseek7b | mrr | HP | -0.008 | -0.025 | 0.010 |
| deepseek7b | mrr | HR | -0.001 | -0.010 | 0.007 |
| deepseek7b | mrr | IP | 0.005 | -0.011 | 0.019 |
| deepseek7b | mrr | IR | 0.001 | -0.012 | 0.012 |
| deepseek7b | mrr | PR | -0.003 | -0.010 | 0.005 |
| deepseek7b | has_hypotheses | D | -0.029 | -0.051 | -0.008 |
| deepseek7b | has_hypotheses | H | -0.214 | -0.259 | -0.167 |
| deepseek7b | has_hypotheses | I | -0.383 | -0.467 | -0.285 |
| deepseek7b | has_hypotheses | P | -0.133 | -0.202 | -0.061 |
| deepseek7b | has_hypotheses | R | 0.022 | -0.002 | 0.050 |
| deepseek7b | has_hypotheses | DH | 0.008 | -0.018 | 0.028 |
| deepseek7b | has_hypotheses | DI | 0.012 | -0.009 | 0.033 |
| deepseek7b | has_hypotheses | DP | 0.019 | -0.006 | 0.048 |
| deepseek7b | has_hypotheses | DR | -0.019 | -0.057 | 0.016 |
| deepseek7b | has_hypotheses | HI | -0.083 | -0.132 | -0.036 |
| deepseek7b | has_hypotheses | HP | -0.029 | -0.073 | 0.019 |
| deepseek7b | has_hypotheses | HR | 0.002 | -0.017 | 0.023 |
| deepseek7b | has_hypotheses | IP | 0.122 | 0.079 | 0.163 |
| deepseek7b | has_hypotheses | IR | -0.006 | -0.032 | 0.023 |
| deepseek7b | has_hypotheses | PR | -0.016 | -0.041 | 0.011 |
| qwen7b | top1 | D | 0.002 | -0.015 | 0.017 |
| qwen7b | top1 | H | -0.012 | -0.043 | 0.016 |
| qwen7b | top1 | I | -0.047 | -0.103 | 0.005 |
| qwen7b | top1 | P | 0.007 | -0.018 | 0.029 |
| qwen7b | top1 | R | -0.002 | -0.009 | 0.005 |
| qwen7b | top1 | DH | 0.012 | 0.004 | 0.020 |
| qwen7b | top1 | DI | -0.003 | -0.021 | 0.014 |
| qwen7b | top1 | DP | 0.003 | -0.012 | 0.017 |
| qwen7b | top1 | DR | -0.012 | -0.032 | 0.009 |
| qwen7b | top1 | HI | -0.003 | -0.036 | 0.020 |
| qwen7b | top1 | HP | -0.003 | -0.025 | 0.016 |
| qwen7b | top1 | HR | 0.008 | -0.005 | 0.022 |
| qwen7b | top1 | IP | 0.008 | -0.006 | 0.025 |
| qwen7b | top1 | IR | 0.007 | -0.004 | 0.015 |
| qwen7b | top1 | PR | 0.000 | -0.020 | 0.021 |
| qwen7b | mrr | D | -0.001 | -0.014 | 0.012 |
| qwen7b | mrr | H | -0.010 | -0.032 | 0.011 |
| qwen7b | mrr | I | -0.030 | -0.073 | 0.011 |
| qwen7b | mrr | P | 0.005 | -0.015 | 0.023 |
| qwen7b | mrr | R | -0.003 | -0.012 | 0.003 |
| qwen7b | mrr | DH | 0.007 | 0.001 | 0.014 |
| qwen7b | mrr | DI | -0.003 | -0.010 | 0.006 |
| qwen7b | mrr | DP | 0.005 | -0.006 | 0.015 |
| qwen7b | mrr | DR | -0.002 | -0.015 | 0.011 |
| qwen7b | mrr | HI | 0.007 | -0.016 | 0.025 |
| qwen7b | mrr | HP | -0.005 | -0.021 | 0.008 |
| qwen7b | mrr | HR | 0.006 | -0.002 | 0.014 |
| qwen7b | mrr | IP | 0.005 | -0.009 | 0.021 |
| qwen7b | mrr | IR | 0.008 | 0.000 | 0.016 |
| qwen7b | mrr | PR | -0.002 | -0.013 | 0.010 |
| qwen7b | has_hypotheses | D | -0.007 | -0.011 | -0.003 |
| qwen7b | has_hypotheses | H | 0.005 | -0.004 | 0.015 |
| qwen7b | has_hypotheses | I | -0.013 | -0.049 | 0.010 |
| qwen7b | has_hypotheses | P | 0.007 | 0.002 | 0.014 |
| qwen7b | has_hypotheses | R | 0.005 | 0.002 | 0.009 |
| qwen7b | has_hypotheses | DH | 0.002 | -0.003 | 0.007 |
| qwen7b | has_hypotheses | DI | 0.000 | -0.004 | 0.005 |
| qwen7b | has_hypotheses | DP | 0.003 | -0.001 | 0.008 |
| qwen7b | has_hypotheses | DR | 0.005 | 0.001 | 0.010 |
| qwen7b | has_hypotheses | HI | 0.008 | 0.002 | 0.017 |
| qwen7b | has_hypotheses | HP | 0.002 | -0.003 | 0.006 |
| qwen7b | has_hypotheses | HR | 0.000 | -0.005 | 0.005 |
| qwen7b | has_hypotheses | IP | 0.000 | -0.009 | 0.007 |
| qwen7b | has_hypotheses | IR | 0.002 | -0.002 | 0.005 |
| qwen7b | has_hypotheses | PR | -0.002 | -0.005 | 0.001 |

## Request composition and time (W3)

| model | variant | requests_per_run | input_per_request | output_per_request | largest_components | prefill_share | llm_share | median_request_chars |
|---|---|---|---|---|---|---|---|---|
| deepseek7b | cell_D0H0I0P0R0 | 7.793 | 3527.3 | 312.5 | source 69%, report 18%, _system 6%, summary 3% | 0.017 | 1.000 | 11583 |
| deepseek7b | cell_D0H0I0P1R1 | 7.713 | 3636.6 | 234.0 | source 66%, report 17%, observations 7%, _system 6% | 0.024 | 1.000 | 11725 |
| deepseek7b | cell_D0H0I1P0R1 | 7.000 | 4085.2 | 169.3 | source 58%, behavior 17%, relations 15%, _system 5% | 0.055 | 1.000 | 13607.0 |
| deepseek7b | cell_D0H0I1P1R0 | 6.847 | 4147.3 | 175.2 | source 56%, behavior 17%, relations 15%, _system 5% | 0.045 | 1.000 | 13906 |
| deepseek7b | cell_D0H1I0P0R1 | 7.680 | 3637.6 | 269.4 | source 66%, report 18%, _system 6%, hypotheses 5% | 0.020 | 1.000 | 12073.0 |
| deepseek7b | cell_D0H1I0P1R0 | 7.793 | 3654.9 | 190.9 | source 66%, report 17%, _system 6%, observations 4% | 0.037 | 1.000 | 11726 |
| deepseek7b | cell_D0H1I1P0R0 | 7.040 | 4088.4 | 126.5 | source 58%, behavior 17%, relations 15%, _system 5% | 0.074 | 1.000 | 13597.0 |
| deepseek7b | cell_D0H1I1P1R1 | 6.987 | 4103.2 | 127.7 | source 57%, behavior 17%, relations 15%, _system 5% | 0.068 | 1.000 | 13669.0 |
| deepseek7b | cell_D1H0I0P0R1 | 7.127 | 3753.8 | 280.3 | source 59%, report 16%, _dialogue 14%, _system 6% | 0.016 | 1.000 | 11810 |
| deepseek7b | cell_D1H0I0P1R0 | 7.167 | 3812.7 | 213.3 | source 58%, report 16%, _dialogue 13%, _system 5% | 0.028 | 1.000 | 11866 |
| deepseek7b | cell_D1H0I1P0R0 | 6.073 | 4424.9 | 157.5 | source 46%, _dialogue 20%, behavior 14%, relations 12% | 0.055 | 1.000 | 14283 |
| deepseek7b | cell_D1H0I1P1R1 | 6.607 | 4183.2 | 171.4 | source 52%, behavior 15%, relations 14%, _dialogue 7% | 0.045 | 1.000 | 14003 |
| deepseek7b | cell_D1H1I0P0R0 | 6.340 | 4125.1 | 244.4 | source 50%, _dialogue 24%, report 14%, _system 5% | 0.020 | 1.000 | 12935 |
| deepseek7b | cell_D1H1I0P1R1 | 7.667 | 3681.8 | 185.3 | source 64%, report 17%, _system 6%, observations 4% | 0.035 | 1.000 | 11863.0 |
| deepseek7b | cell_D1H1I1P0R1 | 6.853 | 4101.9 | 125.3 | source 55%, behavior 16%, relations 14%, _system 5% | 0.067 | 1.000 | 13700.0 |
| deepseek7b | cell_D1H1I1P1R0 | 6.080 | 4409.7 | 130.7 | source 46%, _dialogue 19%, behavior 14%, relations 12% | 0.056 | 1.000 | 14452.0 |
| qwen7b | cell_D0H0I0P0R0 | 6.867 | 3538.5 | 777.8 | source 55%, summary 23%, report 14%, _system 5% | 0.006 | 0.999 | 12910.5 |
| qwen7b | cell_D0H0I0P1R1 | 5.613 | 4358.5 | 748.9 | source 43%, observations 40%, report 11%, _system 4% | 0.006 | 0.999 | 15612.5 |
| qwen7b | cell_D0H0I1P0R1 | 6.393 | 3860.7 | 692.9 | source 50%, behavior 15%, summary 14%, relations 13% | 0.007 | 0.999 | 14931 |
| qwen7b | cell_D0H0I1P1R0 | 5.407 | 4563.5 | 679.3 | source 40%, observations 31%, behavior 12%, relations 11% | 0.008 | 0.999 | 17129 |
| qwen7b | cell_D0H1I0P0R1 | 6.393 | 3929.3 | 711.3 | source 51%, hypotheses 15%, summary 14%, report 13% | 0.008 | 0.999 | 14831 |
| qwen7b | cell_D0H1I0P1R0 | 5.507 | 4566.1 | 689.1 | source 41%, observations 31%, hypotheses 12%, report 11% | 0.009 | 0.999 | 16993.5 |
| qwen7b | cell_D0H1I1P0R0 | 5.840 | 4321.6 | 628.0 | source 45%, hypotheses 14%, behavior 13%, relations 12% | 0.009 | 0.999 | 17154.0 |
| qwen7b | cell_D0H1I1P1R1 | 5.240 | 4859.1 | 625.8 | source 38%, observations 22%, behavior 12%, hypotheses 11% | 0.010 | 0.999 | 18820.0 |
| qwen7b | cell_D1H0I0P0R1 | 5.980 | 3958.9 | 705.8 | source 44%, _dialogue 22%, summary 17%, report 11% | 0.007 | 0.999 | 13876 |
| qwen7b | cell_D1H0I0P1R0 | 5.287 | 4411.2 | 735.2 | source 36%, observations 33%, _dialogue 16%, report 10% | 0.007 | 0.999 | 15992 |
| qwen7b | cell_D1H0I1P0R0 | 5.580 | 4272.4 | 647.1 | source 39%, _dialogue 23%, behavior 12%, summary 11% | 0.007 | 0.999 | 15936 |
| qwen7b | cell_D1H0I1P1R1 | 5.227 | 4527.3 | 651.6 | source 36%, observations 26%, _dialogue 13%, behavior 11% | 0.009 | 0.999 | 17433.0 |
| qwen7b | cell_D1H1I0P0R0 | 5.687 | 4186.5 | 705.6 | source 41%, _dialogue 23%, hypotheses 12%, report 11% | 0.007 | 0.999 | 15358 |
| qwen7b | cell_D1H1I0P1R1 | 5.140 | 4638.6 | 698.1 | source 36%, observations 27%, _dialogue 12%, hypotheses 11% | 0.009 | 0.999 | 17573 |
| qwen7b | cell_D1H1I1P0R1 | 5.527 | 4391.0 | 619.2 | source 39%, _dialogue 13%, behavior 12%, hypotheses 12% | 0.009 | 0.999 | 17487 |
| qwen7b | cell_D1H1I1P1R0 | 4.927 | 4821.9 | 612.2 | source 33%, observations 20%, _dialogue 13%, behavior 10% | 0.010 | 1.000 | 19706 |
