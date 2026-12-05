# Measured upstream-adaptation comparisons

Patch-change proxy labels; equal 16,000-token ceilings, one seed; mechanism diagnostic uses 48,000. Models and source snapshots match, but algorithms select different context and external adaptations use free-text decoding. Latency timer boundaries differ: external adaptations exclude initial indexing, MORPH-FL includes analysis; no end-to-end speed comparison is valid.

## test

| Model | Method | n | File Top-1 | File Top-5 | MRR | Function Top-1 | Tokens/case | Median seconds | Resets/case |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5-coder_7b | agentless_adapted | 3 | 100.0% | 100.0% | 1.000 | 0.0% | 2,303 | 2.1 | 0.0 |
| qwen2.5-coder_7b | bm25 | 3 | 33.3% | 66.7% | 0.548 | 0.0% | 0 | 0.4 | 0.0 |
| qwen2.5-coder_7b | graph | 3 | 33.3% | 66.7% | 0.548 | 0.0% | 0 | 0.4 | 0.0 |
| qwen2.5-coder_7b | morph | 3 | 33.3% | 66.7% | 0.464 | 0.0% | 10,974 | 29.4 | 0.0 |
| qwen2.5-coder_7b | no_forgetting | 3 | 33.3% | 66.7% | 0.464 | 0.0% | 11,016 | 34.6 | 0.0 |
| qwen2.5-coder_7b | rerank | 3 | 33.3% | 66.7% | 0.464 | 0.0% | 4,340 | 18.2 | 0.0 |
| qwen2.5-coder_7b | rgfl_adapted | 3 | 100.0% | 100.0% | 1.000 | 0.0% | 6,560 | 18.6 | 0.0 |
| qwen2.5-coder_7b | stateless_summary | 3 | 66.7% | 66.7% | 0.714 | 0.0% | 7,269 | 29.1 | 0.0 |
| qwen3-coder_30b | agentless_adapted | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 3,312 | 5.2 | 0.0 |
| qwen3-coder_30b | bm25 | 3 | 33.3% | 66.7% | 0.548 | 0.0% | 0 | 0.4 | 0.0 |
| qwen3-coder_30b | graph | 3 | 33.3% | 66.7% | 0.548 | 0.0% | 0 | 0.4 | 0.0 |
| qwen3-coder_30b | morph | 3 | 66.7% | 66.7% | 0.714 | 0.0% | 11,163 | 29.0 | 0.0 |
| qwen3-coder_30b | no_forgetting | 3 | 66.7% | 66.7% | 0.714 | 0.0% | 11,193 | 30.1 | 0.0 |
| qwen3-coder_30b | rerank | 3 | 66.7% | 66.7% | 0.714 | 0.0% | 4,456 | 13.5 | 0.0 |
| qwen3-coder_30b | rgfl_adapted | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 12,799 | 28.1 | 0.0 |
| qwen3-coder_30b | stateless_summary | 3 | 33.3% | 66.7% | 0.548 | 0.0% | 7,698 | 26.5 | 0.0 |

## fresh

| Model | Method | n | File Top-1 | File Top-5 | MRR | Function Top-1 | Tokens/case | Median seconds | Resets/case |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5-coder_7b | agentless_adapted | 6 | 33.3% | 50.0% | 0.389 | 16.7% | 3,773 | 3.7 | 0.0 |
| qwen2.5-coder_7b | bm25 | 6 | 50.0% | 83.3% | 0.623 | 0.0% | 0 | 1.7 | 0.0 |
| qwen2.5-coder_7b | graph | 6 | 50.0% | 83.3% | 0.624 | 0.0% | 0 | 1.7 | 0.0 |
| qwen2.5-coder_7b | morph | 6 | 66.7% | 83.3% | 0.707 | 33.3% | 11,464 | 38.7 | 0.0 |
| qwen2.5-coder_7b | rgfl_adapted | 6 | 50.0% | 50.0% | 0.500 | 16.7% | 9,594 | 26.6 | 0.0 |
| qwen2.5-coder_7b | stateless_summary | 6 | 66.7% | 83.3% | 0.729 | 33.3% | 9,058 | 41.6 | 0.0 |
| qwen3-coder_30b | agentless_adapted | 6 | 66.7% | 83.3% | 0.750 | 33.3% | 4,309 | 6.4 | 0.0 |
| qwen3-coder_30b | bm25 | 6 | 50.0% | 83.3% | 0.623 | 0.0% | 0 | 1.7 | 0.0 |
| qwen3-coder_30b | graph | 6 | 50.0% | 83.3% | 0.624 | 0.0% | 0 | 1.7 | 0.0 |
| qwen3-coder_30b | morph | 6 | 33.3% | 83.3% | 0.521 | 33.3% | 12,790 | 34.7 | 0.0 |
| qwen3-coder_30b | rgfl_adapted | 6 | 66.7% | 83.3% | 0.750 | 33.3% | 12,379 | 28.5 | 0.0 |
| qwen3-coder_30b | stateless_summary | 6 | 50.0% | 83.3% | 0.623 | 33.3% | 9,260 | 34.0 | 0.0 |

## fresh_sensitivity

| Model | Method | n | File Top-1 | File Top-5 | MRR | Function Top-1 | Tokens/case | Median seconds | Resets/case |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5-coder_7b | agentless_fulltree | 6 | 50.0% | 66.7% | 0.556 | 16.7% | 6,397 | 4.0 | 0.0 |
| qwen2.5-coder_7b | rgfl_fulltree | 6 | 66.7% | 66.7% | 0.667 | 16.7% | 12,857 | 27.6 | 0.0 |
| qwen3-coder_30b | agentless_fulltree | 6 | 83.3% | 100.0% | 0.917 | 33.3% | 7,051 | 7.4 | 0.0 |
| qwen3-coder_30b | rgfl_fulltree | 6 | 66.7% | 100.0% | 0.833 | 33.3% | 14,900 | 25.8 | 0.0 |

## dev

| Model | Method | n | File Top-1 | File Top-5 | MRR | Function Top-1 | Tokens/case | Median seconds | Resets/case |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5-coder_7b | agentless_adapted | 3 | 100.0% | 100.0% | 1.000 | 33.3% | 3,316 | 2.6 | 0.0 |
| qwen2.5-coder_7b | bm25 | 3 | 100.0% | 100.0% | 1.000 | 0.0% | 0 | 0.4 | 0.0 |
| qwen2.5-coder_7b | graph | 3 | 100.0% | 100.0% | 1.000 | 0.0% | 0 | 0.4 | 0.0 |
| qwen2.5-coder_7b | morph | 3 | 66.7% | 100.0% | 0.833 | 66.7% | 11,058 | 37.5 | 0.0 |
| qwen2.5-coder_7b | no_forgetting | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 11,115 | 37.7 | 0.0 |
| qwen2.5-coder_7b | rerank | 3 | 66.7% | 100.0% | 0.833 | 66.7% | 4,399 | 18.2 | 0.0 |
| qwen2.5-coder_7b | rgfl_adapted | 3 | 100.0% | 100.0% | 1.000 | 33.3% | 9,814 | 25.1 | 0.0 |
| qwen2.5-coder_7b | stateless_summary | 3 | 100.0% | 100.0% | 1.000 | 100.0% | 7,776 | 35.8 | 0.0 |
| qwen3-coder_30b | agentless_adapted | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 3,205 | 3.6 | 0.0 |
| qwen3-coder_30b | bm25 | 3 | 100.0% | 100.0% | 1.000 | 0.0% | 0 | 0.4 | 0.0 |
| qwen3-coder_30b | graph | 3 | 100.0% | 100.0% | 1.000 | 0.0% | 0 | 0.4 | 0.0 |
| qwen3-coder_30b | morph | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 11,476 | 29.4 | 0.0 |
| qwen3-coder_30b | no_forgetting | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 11,485 | 30.2 | 0.0 |
| qwen3-coder_30b | rerank | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 4,537 | 14.1 | 0.0 |
| qwen3-coder_30b | rgfl_adapted | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 10,534 | 17.7 | 0.0 |
| qwen3-coder_30b | stateless_summary | 3 | 100.0% | 100.0% | 1.000 | 66.7% | 8,329 | 29.1 | 0.0 |

## mechanism

| Model | Method | n | File Top-1 | File Top-5 | MRR | Function Top-1 | Tokens/case | Median seconds | Resets/case |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5-coder_7b | fixed_reset | 1 | 100.0% | 100.0% | 1.000 | 0.0% | 42,944 | 139.8 | 2.0 |
| qwen2.5-coder_7b | morph | 1 | 100.0% | 100.0% | 1.000 | 0.0% | 45,845 | 132.7 | 1.0 |
| qwen2.5-coder_7b | no_forgetting | 1 | 100.0% | 100.0% | 1.000 | 0.0% | 40,223 | 109.4 | 0.0 |
| qwen2.5-coder_7b | stateless_summary | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 26,676 | 115.0 | 0.0 |
| qwen3-coder_30b | fixed_reset | 1 | 100.0% | 100.0% | 1.000 | 0.0% | 41,457 | 90.3 | 2.0 |
| qwen3-coder_30b | morph | 1 | 100.0% | 100.0% | 1.000 | 0.0% | 37,643 | 78.6 | 0.0 |
| qwen3-coder_30b | no_forgetting | 1 | 100.0% | 100.0% | 1.000 | 0.0% | 37,820 | 77.8 | 0.0 |
| qwen3-coder_30b | stateless_summary | 1 | 100.0% | 100.0% | 1.000 | 100.0% | 30,494 | 100.9 | 0.0 |

