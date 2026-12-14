# Step-by-step replay of the confirmatory runs (E6, audit logs, no new LLM run)

Runs replayed: 7470. Replayed final first file equals the saved one in 7470 runs; request counts match in 7470; every hypothesis file lies in the 20-file pool in 7470 runs.

## Candidate pool and BM25 ranks of the patch files (249 issues)

| measure | issues |
|---|---|
| patch file at BM25 rank 1 | 98 |
| patch file at BM25 rank 2-4 | 76 |
| patch file at BM25 rank 5-20 | 47 |
| patch file in the 20-file pool | 221 |
| patch file among the first 4 pool files | 174 |
| no patch file in the pool | 28 |
| issues | 249 |

## Rank movement against the BM25 first file (runs)

| llm | policy | runs | top1 | promoted | displaced | kept | both_miss | first_is_bm25_first | promoted_from_rank_2_4 |
|---|---|---|---|---|---|---|---|---|---|
| Qwen | Continuous | 747 | 43.4 | 102 | 72 | 222 | 351 | 53.9 | 97 |
| Qwen | Full adaptive | 747 | 44.8 | 108 | 67 | 227 | 345 | 53.1 | 103 |
| Qwen | Fixed reset | 747 | 44.3 | 102 | 65 | 229 | 351 | 53.7 | 97 |
| Qwen | Observation-only | 747 | 53.0 | 121 | 19 | 275 | 332 | 66.7 | 109 |
| Qwen | O* | 747 | 52.1 | 116 | 21 | 273 | 337 | 68.0 | 107 |
| DeepSeek | Continuous | 747 | 38.0 | 5 | 15 | 279 | 448 | 92.0 | 5 |
| DeepSeek | Full adaptive | 747 | 37.8 | 7 | 19 | 275 | 446 | 90.6 | 7 |
| DeepSeek | Fixed reset | 747 | 36.8 | 7 | 26 | 268 | 446 | 89.8 | 7 |
| DeepSeek | Observation-only | 747 | 45.8 | 100 | 52 | 242 | 353 | 58.0 | 84 |
| DeepSeek | O* | 747 | 44.6 | 93 | 54 | 240 | 360 | 59.2 | 78 |

## File Top-1 under alternative ranking rules (offline, same runs)

| llm | policy | published | positive_only | no_assessment | proposal_order | first_request_published | first_response_order |
|---|---|---|---|---|---|---|---|
| Qwen | Continuous | 43.4 | 39.9 | 45.6 | 43.9 | 45.5 | 47.0 |
| Qwen | Full adaptive | 44.8 | 39.6 | 46.2 | 44.4 | 44.2 | 46.3 |
| Qwen | Fixed reset | 44.3 | 40.0 | 46.6 | 43.8 | 45.8 | 48.2 |
| Qwen | Observation-only | 53.0 | 40.0 | 54.1 | 54.1 | 49.1 | 52.7 |
| Qwen | O* | 52.1 | 39.6 | 53.1 | 54.5 | 48.9 | 53.4 |
| DeepSeek | Continuous | 38.0 | 39.2 | 38.0 | 38.0 | 39.5 | 39.5 |
| DeepSeek | Full adaptive | 37.8 | 39.4 | 37.8 | 37.8 | 39.8 | 39.8 |
| DeepSeek | Fixed reset | 36.8 | 39.5 | 36.8 | 36.8 | 39.4 | 39.4 |
| DeepSeek | Observation-only | 45.8 | 41.0 | 45.8 | 43.9 | 44.7 | 44.8 |
| DeepSeek | O* | 44.6 | 41.1 | 44.6 | 42.2 | 43.6 | 43.8 |

## Paired contrasts (pp, 95% repository-cluster interval, wins/losses)

| llm | contrast | diff | interval | wins | losses | p |
|---|---|---|---|---|---|---|
| Qwen | obs-only: published - no assessment | -1.1 | [-3.2, 0.5] | 11 | 19 | 0.2 |
| Qwen | obs-only: published - first request | +0.3 | [-4.8, 5.6] | 54 | 52 | 0.923 |
| Qwen | obs-only: published - first request (published rule) | +3.9 | [1.3, 6.6] | 51 | 22 | 0.000914 |
| Qwen | continuous: published - no assessment | -2.3 | [-3.3, -1.3] | 3 | 20 | 0.000488 |
| Qwen | continuous: published - first request | -3.6 | [-6.5, -0.9] | 34 | 61 | 0.00731 |
| Qwen | obs-only - continuous, no assessment | +8.4 | [4.8, 12.7] | 103 | 40 | 1.37e-07 |
| Qwen | obs-only - continuous, first request | +5.8 | [1.9, 9.8] | 83 | 40 | 0.000132 |
| DeepSeek | obs-only: published - no assessment | +0.0 | [-0.8, 0.8] | 4 | 4 | 1 |
| DeepSeek | obs-only: published - first request | +0.9 | [-0.6, 2.8] | 36 | 29 | 0.457 |
| DeepSeek | obs-only: published - first request (published rule) | +1.1 | [-0.7, 3.0] | 37 | 29 | 0.389 |
| DeepSeek | continuous: published - no assessment | +0.0 | [0.0, 0.0] | 0 | 0 | 1 |
| DeepSeek | continuous: published - first request | -1.5 | [-2.5, -0.6] | 0 | 11 | 0.000977 |
| DeepSeek | obs-only - continuous, no assessment | +7.8 | [2.2, 13.5] | 106 | 48 | 3.39e-06 |
| DeepSeek | obs-only - continuous, first request | +5.4 | [0.0, 10.9] | 71 | 31 | 9.31e-05 |

## File Top-1 after a given number of requests (prefix of each run)

| llm | policy | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen | Continuous | 45.5 | 44.6 | 44.3 | 43.5 | 43.5 | 43.4 | 43.4 | 43.4 | 43.4 | 43.4 | 43.4 | 43.4 | 43.4 | 43.4 | 43.4 | 43.4 |
| Qwen | Full adaptive | 44.2 | 44.0 | 44.6 | 44.3 | 44.4 | 45.0 | 44.8 | 44.8 | 44.8 | 44.8 | 44.8 | 44.8 | 44.8 | 44.8 | 44.8 | 44.8 |
| Qwen | Fixed reset | 45.8 | 44.6 | 44.6 | 44.3 | 44.3 | 44.4 | 44.3 | 44.3 | 44.3 | 44.3 | 44.3 | 44.3 | 44.3 | 44.3 | 44.3 | 44.3 |
| Qwen | Observation-only | 49.1 | 50.6 | 51.4 | 52.5 | 52.3 | 52.9 | 53.0 | 53.0 | 53.0 | 53.0 | 53.0 | 53.0 | 53.0 | 53.0 | 53.0 | 53.0 |
| Qwen | O* | 48.9 | 50.7 | 50.9 | 51.3 | 51.3 | 51.8 | 52.1 | 52.1 | 52.1 | 52.1 | 52.1 | 52.1 | 52.1 | 52.1 | 52.1 | 52.1 |
| DeepSeek | Continuous | 39.5 | 39.2 | 38.8 | 38.4 | 38.4 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 |
| DeepSeek | Full adaptive | 39.8 | 39.4 | 39.0 | 38.4 | 38.0 | 37.8 | 37.8 | 37.8 | 37.8 | 37.8 | 37.8 | 37.8 | 37.8 | 37.8 | 37.8 | 37.8 |
| DeepSeek | Fixed reset | 39.4 | 38.8 | 38.3 | 37.5 | 36.9 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 |
| DeepSeek | Observation-only | 44.7 | 44.8 | 45.0 | 44.7 | 45.0 | 46.1 | 46.2 | 45.9 | 45.8 | 45.8 | 45.8 | 45.8 | 45.8 | 45.8 | 45.8 | 45.8 |
| DeepSeek | O* | 43.6 | 44.0 | 43.5 | 43.4 | 43.4 | 44.7 | 45.6 | 45.1 | 44.8 | 44.6 | 44.6 | 44.6 | 44.6 | 44.6 | 44.6 | 44.6 |

## File Top-1 after a given number of LLM seconds (prefix of each run)

| llm | policy | 15 | 30 | 45 | 60 | 90 | 120 | 180 |
|---|---|---|---|---|---|---|---|---|
| Qwen | Continuous | 41.2 | 42.8 | 43.5 | 43.5 | 43.4 | 43.4 | 43.4 |
| Qwen | Full adaptive | 39.6 | 41.0 | 42.2 | 43.6 | 44.2 | 44.7 | 44.8 |
| Qwen | Fixed reset | 41.9 | 43.2 | 43.8 | 44.0 | 44.3 | 44.3 | 44.3 |
| Qwen | Observation-only | 42.3 | 46.7 | 51.3 | 51.4 | 53.0 | 53.0 | 53.0 |
| Qwen | O* | 46.1 | 49.9 | 50.5 | 50.7 | 51.5 | 52.1 | 52.1 |
| DeepSeek | Continuous | 38.8 | 38.2 | 38.0 | 38.0 | 38.0 | 38.0 | 38.0 |
| DeepSeek | Full adaptive | 39.1 | 38.3 | 38.2 | 37.9 | 37.8 | 37.8 | 37.8 |
| DeepSeek | Fixed reset | 38.7 | 36.9 | 36.8 | 36.8 | 36.8 | 36.8 | 36.8 |
| DeepSeek | Observation-only | 41.9 | 43.6 | 44.4 | 45.2 | 45.8 | 45.8 | 45.8 |
| DeepSeek | O* | 43.4 | 43.2 | 43.8 | 44.2 | 44.6 | 44.6 | 44.6 |

## File Top-1 after a given number of tokens (prefix of each run)

| llm | policy | 8000 | 16000 | 24000 | 32000 |
|---|---|---|---|---|---|
| Qwen | Continuous | 44.7 | 43.8 | 43.5 | 43.4 |
| Qwen | Full adaptive | 43.6 | 43.0 | 43.9 | 44.8 |
| Qwen | Fixed reset | 44.4 | 43.8 | 44.2 | 44.3 |
| Qwen | Observation-only | 49.1 | 51.3 | 51.7 | 53.0 |
| Qwen | O* | 48.7 | 50.5 | 51.5 | 52.1 |
| DeepSeek | Continuous | 39.5 | 38.8 | 38.4 | 38.0 |
| DeepSeek | Full adaptive | 39.8 | 39.0 | 38.3 | 37.8 |
| DeepSeek | Fixed reset | 39.4 | 38.3 | 37.2 | 36.8 |
| DeepSeek | Observation-only | 44.2 | 44.4 | 45.8 | 45.8 |
| DeepSeek | O* | 43.1 | 43.1 | 43.8 | 44.6 |

## Function Top-1 after k requests (function-eligible runs; replayed first function equals the saved one in 7061 of 7140)

| llm | policy | saved | 1 | 2 | 3 | 5 | 8 | 16 |
|---|---|---|---|---|---|---|---|---|
| Qwen | Continuous | 15.5 | 10.5 | 14.4 | 15.0 | 15.4 | 15.5 | 15.5 |
| Qwen | Full adaptive | 15.5 | 10.9 | 13.4 | 15.0 | 15.4 | 15.5 | 15.5 |
| Qwen | Fixed reset | 15.8 | 10.1 | 14.7 | 14.6 | 14.8 | 15.4 | 15.4 |
| Qwen | Observation-only | 22.5 | 15.0 | 19.3 | 20.9 | 22.1 | 22.5 | 22.5 |
| Qwen | O* | 22.8 | 16.5 | 19.9 | 21.7 | 22.5 | 22.8 | 22.8 |
| DeepSeek | Continuous | 2.1 | 0.8 | 1.1 | 1.5 | 2.1 | 2.1 | 2.1 |
| DeepSeek | Full adaptive | 2.2 | 1.0 | 1.3 | 1.7 | 2.2 | 2.2 | 2.2 |
| DeepSeek | Fixed reset | 2.1 | 0.7 | 0.8 | 1.3 | 2.0 | 2.1 | 2.1 |
| DeepSeek | Observation-only | 11.3 | 7.4 | 8.8 | 9.7 | 10.4 | 11.3 | 11.3 |
| DeepSeek | O* | 12.2 | 7.7 | 8.7 | 9.8 | 10.6 | 12.2 | 12.2 |

## Observation-only minus continuous at equal requests or equal LLM time

| llm | budget | diff | interval | wins | losses | p |
|---|---|---|---|---|---|---|
| Qwen | 1 requests | +3.6 | [0.0, 7.3] | 78 | 51 | 0.0217 |
| Qwen | 3 requests | +7.1 | [3.3, 10.3] | 107 | 54 | 3.58e-05 |
| Qwen | 5 requests | +8.8 | [4.7, 12.9] | 117 | 51 | 3.81e-07 |
| Qwen | 8 requests | +9.6 | [5.4, 13.9] | 118 | 46 | 1.76e-08 |
| Qwen | 16 requests | +9.6 | [5.4, 13.9] | 118 | 46 | 1.76e-08 |
| Qwen | 15 seconds | +1.1 | [-2.4, 4.1] | 69 | 61 | 0.539 |
| Qwen | 30 seconds | +3.9 | [0.1, 7.9] | 92 | 63 | 0.0242 |
| Qwen | 45 seconds | +7.8 | [3.3, 11.4] | 111 | 53 | 6.94e-06 |
| Qwen | 60 seconds | +7.9 | [3.0, 12.3] | 113 | 54 | 5.81e-06 |
| Qwen | 90 seconds | +9.6 | [5.6, 13.6] | 118 | 46 | 1.76e-08 |
| Qwen | 120 seconds | +9.6 | [5.4, 13.9] | 118 | 46 | 1.76e-08 |
| Qwen | 180 seconds | +9.6 | [5.4, 13.9] | 118 | 46 | 1.76e-08 |
| DeepSeek | 1 requests | +5.2 | [0.1, 10.5] | 71 | 32 | 0.000153 |
| DeepSeek | 3 requests | +6.2 | [0.8, 11.3] | 90 | 44 | 8.75e-05 |
| DeepSeek | 5 requests | +6.6 | [1.7, 11.8] | 92 | 43 | 2.99e-05 |
| DeepSeek | 8 requests | +7.9 | [2.6, 13.5] | 108 | 49 | 2.84e-06 |
| DeepSeek | 16 requests | +7.8 | [2.2, 13.5] | 108 | 50 | 4.57e-06 |
| DeepSeek | 15 seconds | +3.1 | [-1.5, 7.5] | 53 | 30 | 0.0152 |
| DeepSeek | 30 seconds | +5.5 | [1.0, 10.4] | 91 | 50 | 0.000699 |
| DeepSeek | 45 seconds | +6.4 | [1.3, 11.4] | 101 | 53 | 0.000136 |
| DeepSeek | 60 seconds | +7.2 | [2.0, 12.6] | 105 | 51 | 1.84e-05 |
| DeepSeek | 90 seconds | +7.8 | [2.2, 13.5] | 108 | 50 | 4.57e-06 |
| DeepSeek | 120 seconds | +7.8 | [2.2, 13.5] | 108 | 50 | 4.57e-06 |
| DeepSeek | 180 seconds | +7.8 | [2.2, 13.5] | 108 | 50 | 4.57e-06 |
