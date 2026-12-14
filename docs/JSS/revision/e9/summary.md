# E9: direct LLM reranking baseline (confirm250, exploratory)

| Model | Runs | Top-1 | Top-5 | MRR | Fn Top-1 (eligible) | Fallback | Partial | Excerpts shown (median, min) | Input tokens (median) | Seconds (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen7b | 747 | 66.1 | 81.8 | 0.736 | 15.4 (n=714) | 4 | 59 | 20, 6 | 11072 | 7.7 |
| deepseek7b | 747 | 48.7 | 74.8 | 0.605 | 0.4 (n=714) | 122 | 32 | 20, 0 | 13226 | 19.6 |

## Paired differences, E9 minus comparator (pp; repository-cluster bootstrap 95% CI)

| Model | Comparator | Pairs | E9 | Comparator | Diff | 95% CI | E9 only | Comparator only | McNemar p |
|---|---|---|---|---|---|---|---|---|---|
| qwen7b | continuous | 747 | 66.1 | 43.4 | +22.8 | [+16.8, +29.2] | 209 | 39 | 2.74e-29 |
| qwen7b | full adaptive | 747 | 66.1 | 44.8 | +21.3 | [+14.1, +28.3] | 198 | 39 | 8.29e-27 |
| qwen7b | fixed reset | 747 | 66.1 | 44.3 | +21.8 | [+14.9, +29.4] | 204 | 41 | 3.43e-27 |
| qwen7b | observation-only | 747 | 66.1 | 53.0 | +13.1 | [+5.4, +21.1] | 142 | 44 | 3.13e-13 |
| qwen7b | O* | 747 | 66.1 | 52.1 | +14.1 | [+6.8, +20.7] | 147 | 42 | 7.44e-15 |
| qwen7b | BM25 | 747 | 66.1 | 39.4 | +26.8 | [+16.4, +36.8] | 238 | 38 | 1.47e-36 |
| qwen7b | graph | 747 | 66.1 | 39.4 | +26.8 | [+16.4, +36.8] | 238 | 38 | 1.47e-36 |
| qwen7b | observation-only, first request | 747 | 66.1 | 52.7 | +13.4 | [+7.2, +19.4] | 144 | 44 | 1.33e-13 |
| qwen7b | continuous, first request | 747 | 66.1 | 47.0 | +19.1 | [+14.0, +24.4] | 180 | 37 | 9.37e-24 |
| deepseek7b | continuous | 747 | 48.7 | 38.0 | +10.7 | [+6.8, +15.4] | 88 | 8 | 3.67e-18 |
| deepseek7b | full adaptive | 747 | 48.7 | 37.8 | +11.0 | [+7.0, +15.4] | 92 | 10 | 9.4e-18 |
| deepseek7b | fixed reset | 747 | 48.7 | 36.8 | +11.9 | [+8.1, +15.9] | 97 | 8 | 1.5e-20 |
| deepseek7b | observation-only | 747 | 48.7 | 45.8 | +2.9 | [-2.5, +8.3] | 88 | 66 | 0.0903 |
| deepseek7b | O* | 747 | 48.7 | 44.6 | +4.1 | [-1.0, +10.1] | 91 | 60 | 0.0144 |
| deepseek7b | BM25 | 747 | 48.7 | 39.4 | +9.4 | [+5.0, +14.3] | 77 | 7 | 5.14e-16 |
| deepseek7b | graph | 747 | 48.7 | 39.4 | +9.4 | [+5.0, +14.3] | 77 | 7 | 5.14e-16 |
| deepseek7b | observation-only, first request | 747 | 48.7 | 44.8 | +3.9 | [-1.5, +9.4] | 77 | 48 | 0.012 |
| deepseek7b | continuous, first request | 747 | 48.7 | 39.5 | +9.2 | [+5.0, +14.0] | 77 | 8 | 2.77e-15 |

Patch file inside the 20-file pool (the ceiling for E9's reordering): qwen7b 663/747, deepseek7b 663/747

## Where the Top-1 difference comes from (Top-1 hits / runs, by the patch file's position in the 20-file pool)

| Model | Pool position of patch file | Runs | E9 | Observation-only, first request | Observation-only, final | Continuous, final |
|---|---|---|---|---|---|---|
| qwen7b | 1-4 (shown in the agent's first request) | 522 | 424 | 394 | 384 | 319 |
| qwen7b | 5-20 | 141 | 70 | 0 | 12 | 5 |
| qwen7b | not in pool | 84 | 0 | 0 | 0 | 0 |
| deepseek7b | 1-4 | 522 | 347 | 335 | 326 | 284 |
| deepseek7b | 5-20 | 141 | 17 | 0 | 16 | 0 |
| deepseek7b | not in pool | 84 | 0 | 0 | 0 | 0 |

Qwen: of the +98 runs over observation-only, 58 come from patch files at pool positions 5-20 (the agent
sees four files per request and rarely ranks a later file first) and 40 from the first four files, which the
agent saw in its first request. DeepSeek: +22 runs, nearly all from the first four files; 122 of its 747
replies fell back to BM25 (no usable JSON), and 44 of those were still correct at Top-1.

## Function level and cost (medians per run)

| Model | Policy | Function Top-1 (eligible, n=714) | Tokens | Seconds |
|---|---|---|---|---|
| qwen7b | E9 | 15.4 | 11,072 input | 7.7 |
| qwen7b | observation-only | 22.5 | 29,786 | 94 |
| qwen7b | O* | 22.8 | 29,715 | 88 |
| qwen7b | continuous | 15.5 | 27,127 | 55 |
| deepseek7b | E9 | 0.4 | 13,226 input | 19.6 |
| deepseek7b | observation-only | 11.3 | 30,153 | 63 |
| deepseek7b | O* | 12.2 | 30,202 | 54 |
| deepseek7b | continuous | 2.1 | 28,147 | 21 |

E9 asks for functions only optionally, so its function Top-1 is a weak comparison.
