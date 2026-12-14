# Process diagnostics from the stored audit logs (no new LLM runs)

## E6 failure_modes

| model | policy | runs | empty_pool | no_accepted | empty_lists | rejected_at_grounding | removed_later | invalid_response_share | empty_list_share | grounding_reject_share |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | O* | 747 | 21.3 | 45 | 93 | 21 | 0 | 21.6 | 19.9 | 5.8 |
| deepseek7b | Fixed reset | 747 | 81.9 | 53 | 532 | 27 | 0 | 25.3 | 84.7 | 8.3 |
| deepseek7b | Full adaptive | 747 | 82.7 | 58 | 539 | 21 | 0 | 25.5 | 85.6 | 7.7 |
| deepseek7b | Continuous | 747 | 85.8 | 59 | 560 | 22 | 0 | 26.0 | 86.6 | 8.9 |
| deepseek7b | Observation-only | 747 | 20.5 | 43 | 89 | 21 | 0 | 21.1 | 19.0 | 5.6 |
| qwen7b | O* | 747 | 1.5 | 2 | 0 | 9 | 0 | 4.5 | 2.6 | 22.9 |
| qwen7b | Fixed reset | 747 | 4.0 | 2 | 15 | 13 | 0 | 2.8 | 14.3 | 19.6 |
| qwen7b | Full adaptive | 747 | 4.0 | 3 | 16 | 11 | 0 | 2.4 | 14.7 | 21.1 |
| qwen7b | Continuous | 747 | 8.3 | 2 | 44 | 16 | 0 | 2.9 | 15.6 | 20.3 |
| qwen7b | Observation-only | 747 | 1.6 | 3 | 0 | 9 | 0 | 4.9 | 2.2 | 21.6 |

## E6 throughput

| model | policy | decode_tok_s | median_decode_tok_s | output_tokens | llm_seconds | requests |
|---|---|---|---|---|---|---|
| deepseek7b | O* | 44.1 | 45.0 | 2210 | 44.5 | 7.90 |
| deepseek7b | Fixed reset | 39.5 | 40.6 | 861 | 20.0 | 6.84 |
| deepseek7b | Full adaptive | 29.9 | 28.9 | 810 | 34.1 | 6.66 |
| deepseek7b | Continuous | 32.5 | 33.8 | 736 | 19.4 | 6.14 |
| deepseek7b | Observation-only | 37.3 | 38.9 | 2232 | 54.2 | 7.89 |
| qwen7b | O* | 54.0 | 56.6 | 4894 | 78.3 | 6.74 |
| qwen7b | Fixed reset | 48.8 | 52.1 | 2997 | 51.5 | 5.43 |
| qwen7b | Full adaptive | 39.7 | 42.7 | 2869 | 66.6 | 5.26 |
| qwen7b | Continuous | 45.8 | 49.4 | 2749 | 49.8 | 5.06 |
| qwen7b | Observation-only | 49.9 | 53.6 | 4925 | 87.8 | 6.74 |

## E6 reset_pools

| model | policy | runs_with_reset | resets | pool_below_two | diversity_only | below_two_and_diversity_only | runs_all_resets_below_two |
|---|---|---|---|---|---|---|---|
| deepseek7b | Full adaptive | 365 | 380 | 378 | 344 | 344 | 363 |
| qwen7b | Full adaptive | 186 | 202 | 78 | 110 | 76 | 62 |

## E6 top1_source

| model | policy | runs | top_positive | top_zero | top_zero_never_assessed | top_negative | top_retrieval | hits_positive | hits_zero | hits_negative | hits_retrieval | top1_positive_only | reproposed_refuted_runs | reproposed_refuted_top1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | O* | 747 | 92 | 379 | 0 | 117 | 159 | 46 | 170 | 58 | 59 | 41.1 | 0 | 0 |
| deepseek7b | Fixed reset | 747 | 7 | 73 | 0 | 55 | 612 | 2 | 20 | 19 | 234 | 39.5 | 0 | 0 |
| deepseek7b | Full adaptive | 747 | 11 | 65 | 0 | 53 | 618 | 2 | 17 | 18 | 245 | 39.4 | 0 | 0 |
| deepseek7b | Continuous | 747 | 8 | 60 | 0 | 38 | 641 | 1 | 20 | 13 | 250 | 39.2 | 0 | 0 |
| deepseek7b | Observation-only | 747 | 94 | 370 | 0 | 130 | 153 | 40 | 177 | 64 | 61 | 41.0 | 0 | 0 |
| qwen7b | O* | 747 | 78 | 645 | 62 | 9 | 15 | 34 | 350 | 3 | 2 | 39.6 | 0 | 0 |
| qwen7b | Fixed reset | 747 | 20 | 612 | 74 | 71 | 44 | 10 | 296 | 18 | 7 | 40.0 | 16 | 16 |
| qwen7b | Full adaptive | 747 | 22 | 595 | 58 | 85 | 45 | 8 | 292 | 29 | 6 | 39.6 | 5 | 5 |
| qwen7b | Continuous | 747 | 18 | 587 | 67 | 62 | 80 | 8 | 279 | 23 | 14 | 39.9 | 0 | 0 |
| qwen7b | Observation-only | 747 | 91 | 632 | 56 | 9 | 15 | 41 | 348 | 4 | 3 | 40.0 | 0 | 0 |

## E6 decode throughput by host prefix

| model | host_prefix | policy | runs | decode_tok_s |
|---|---|---|---|---|
| deepseek7b | rg1 | O* | 747 | 44.1 |
| deepseek7b | rg1 | Fixed reset | 747 | 39.5 |
| deepseek7b | rg1 | Full adaptive | 747 | 29.9 |
| deepseek7b | rg1 | Continuous | 747 | 32.5 |
| deepseek7b | rg1 | Observation-only | 747 | 37.3 |
| qwen7b | fc1 | O* | 747 | 54.0 |
| qwen7b | fc1 | Fixed reset | 747 | 48.8 |
| qwen7b | fc1 | Full adaptive | 747 | 39.7 |
| qwen7b | fc1 | Continuous | 747 | 45.8 |
| qwen7b | fc1 | Observation-only | 747 | 49.9 |

## Observation-only vs O*: request identity

| model | measure | runs |
|---|---|---|
| deepseek7b | first divergence at the first response | 441 |
| deepseek7b | first divergence: none (identical runs) | 23 |
| deepseek7b | first divergence: response | 724 |
| deepseek7b | first request identical | 747 |
| deepseek7b | pairs | 747 |
| qwen7b | first divergence at the first response | 611 |
| qwen7b | first divergence: response | 747 |
| qwen7b | first request identical | 747 |
| qwen7b | pairs | 747 |

## H2/H3 with cluster-aware p-values

| model | hypothesis | repo_signflip_p | issue_wins | issue_mcnemar_p | repo_signflip_p_holm | issue_mcnemar_p_holm |
|---|---|---|---|---|---|---|
| qwen7b | H2a | 0.0044 | 36 / 15 | 0.0046 | 0.0176 | 0.0184 |
| qwen7b | H2b | 0.0020 | 34 / 16 | 0.0153 | 0.0098 | 0.0460 |
| qwen7b | H3 | 0.0049 | 16 / 1 | 0.0003 | 0.0176 | 0.0014 |
| deepseek7b | H2a | 0.0166 | 32 / 15 | 0.0186 | 0.0332 | 0.0460 |
| deepseek7b | H2b | 0.0640 | 26 / 13 | 0.0533 | 0.0640 | 0.0533 |
| deepseek7b | H3 | 0.0005 | 179 / 2 | 0.0000 | 0.0029 | 0.0000 |

Function-eligible confirmation issues: 238 of 249

## E3b attempts and distinct files shown (50 issues x 3 seeds)

| model | condition | runs | top1 | pool | requests | accepted | files_shown |
|---|---|---|---|---|---|---|---|
| deepseek7b | Continuous | 150 | 37.3 | 18.0 | 6.03 | 3.95 | 15.77 |
| deepseek7b | Observation-only | 150 | 42.7 | 90.7 | 7.82 | 5.95 | 14.47 |
| deepseek7b | Observation-only, padded | 150 | 34.7 | 95.3 | 6.76 | 4.77 | 14.37 |
| qwen7b | Continuous | 150 | 43.3 | 98.7 | 4.97 | 3.95 | 13.38 |
| qwen7b | Observation-only | 150 | 50.0 | 100.0 | 6.87 | 5.67 | 13.57 |
| qwen7b | Observation-only, padded | 150 | 46.0 | 98.0 | 5.47 | 4.33 | 13.15 |

## E3 two-factor interactions (4800 runs)

| model | outcome | interaction | effect_pp | interval |
|---|---|---|---|---|
| deepseek7b | file Top-1 | DH | +0.5 | [-1.3, 2.7] |
| deepseek7b | file Top-1 | DI | +0.0 | [-1.5, 1.5] |
| deepseek7b | file Top-1 | DP | -0.8 | [-3.0, 1.2] |
| deepseek7b | file Top-1 | DR | +2.2 | [-1.3, 5.8] |
| deepseek7b | file Top-1 | HI | +2.0 | [-1.6, 5.4] |
| deepseek7b | file Top-1 | HP | -1.2 | [-4.1, 1.4] |
| deepseek7b | file Top-1 | HR | +0.2 | [-1.1, 1.4] |
| deepseek7b | file Top-1 | IP | +0.3 | [-2.5, 2.3] |
| deepseek7b | file Top-1 | IR | +0.0 | [-1.7, 1.8] |
| deepseek7b | file Top-1 | PR | -0.2 | [-1.2, 0.9] |
| deepseek7b | nonempty pool | DH | +0.8 | [-1.7, 2.7] |
| deepseek7b | nonempty pool | DI | +1.2 | [-0.7, 3.3] |
| deepseek7b | nonempty pool | DP | +1.9 | [-0.5, 4.6] |
| deepseek7b | nonempty pool | DR | -1.9 | [-5.7, 1.6] |
| deepseek7b | nonempty pool | HI | -8.2 | [-13.4, -3.6] |
| deepseek7b | nonempty pool | HP | -2.9 | [-7.4, 2.2] |
| deepseek7b | nonempty pool | HR | +0.2 | [-1.6, 2.2] |
| deepseek7b | nonempty pool | IP | +12.2 | [8.0, 16.5] |
| deepseek7b | nonempty pool | IR | -0.6 | [-3.1, 2.3] |
| deepseek7b | nonempty pool | PR | -1.6 | [-4.1, 1.2] |
| qwen7b | file Top-1 | DH | +1.2 | [0.4, 2.0] |
| qwen7b | file Top-1 | DI | -0.3 | [-2.0, 1.5] |
| qwen7b | file Top-1 | DP | +0.3 | [-1.1, 1.7] |
| qwen7b | file Top-1 | DR | -1.2 | [-3.2, 0.9] |
| qwen7b | file Top-1 | HI | -0.3 | [-3.5, 2.3] |
| qwen7b | file Top-1 | HP | -0.3 | [-2.3, 1.6] |
| qwen7b | file Top-1 | HR | +0.8 | [-0.4, 2.2] |
| qwen7b | file Top-1 | IP | +0.8 | [-0.7, 2.4] |
| qwen7b | file Top-1 | IR | +0.7 | [-0.3, 1.6] |
| qwen7b | file Top-1 | PR | +0.0 | [-1.9, 2.1] |
| qwen7b | nonempty pool | DH | +0.2 | [-0.2, 0.6] |
| qwen7b | nonempty pool | DI | +0.0 | [-0.4, 0.5] |
| qwen7b | nonempty pool | DP | +0.3 | [-0.1, 0.8] |
| qwen7b | nonempty pool | DR | +0.5 | [0.1, 1.0] |
| qwen7b | nonempty pool | HI | +0.8 | [0.2, 1.7] |
| qwen7b | nonempty pool | HP | +0.2 | [-0.3, 0.6] |
| qwen7b | nonempty pool | HR | +0.0 | [-0.5, 0.6] |
| qwen7b | nonempty pool | IP | +0.0 | [-1.0, 0.7] |
| qwen7b | nonempty pool | IR | +0.2 | [-0.2, 0.5] |
| qwen7b | nonempty pool | PR | -0.2 | [-0.5, 0.1] |

