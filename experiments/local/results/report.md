# DGXSpark localization pilot

Real local Ollama inference on pre-fix SWE-bench Lite snapshots. Labels are unreviewed patch-change proxies. One seed and three cases per split: exploratory only; no statistical significance or SOTA superiority claim. Development and held-out repositories are disjoint.

| Run | Model | Variant | n | File Top-1 | Function Top-1 (eligible n) | Mean input tokens | Median seconds | Invalid outputs/probes |
|---|---|---|---:|---:|---:|---:|---:|---:|
| before-dev | qwen2.5-coder_7b | bm25 | 3 | 100.0% | 0.0% (3) | 0 | 0.38 | 0 |
| before-dev | qwen2.5-coder_7b | graph | 3 | 100.0% | 0.0% (3) | 0 | 0.38 | 0 |
| before-dev | qwen2.5-coder_7b | morph | 3 | 100.0% | 33.3% (3) | 8619 | 13.44 | 0 |
| before-dev | qwen2.5-coder_7b | no_forgetting | 3 | 100.0% | 33.3% (3) | 8619 | 13.28 | 0 |
| before-dev | qwen2.5-coder_7b | rerank | 3 | 100.0% | 33.3% (3) | 8619 | 16.45 | 0 |
| before-dev | qwen2.5-coder_7b | stateless_summary | 3 | 100.0% | 33.3% (3) | 5792 | 26.66 | 12 |
| compact-dev | qwen2.5-coder_7b | bm25 | 3 | 100.0% | 0.0% (3) | 0 | 0.37 | 0 |
| compact-dev | qwen2.5-coder_7b | graph | 3 | 100.0% | 0.0% (3) | 0 | 0.37 | 0 |
| compact-dev | qwen2.5-coder_7b | morph | 3 | 66.7% | 0.0% (3) | 8993 | 29.43 | 12 |
| compact-dev | qwen2.5-coder_7b | no_forgetting | 3 | 66.7% | 0.0% (3) | 8997 | 30.18 | 12 |
| compact-dev | qwen2.5-coder_7b | rerank | 3 | 66.7% | 33.3% (3) | 3496 | 15.63 | 0 |
| compact-dev | qwen2.5-coder_7b | stateless_summary | 3 | 66.7% | 33.3% (3) | 5867 | 28.40 | 11 |
| compact-dev | qwen3-coder_30b | bm25 | 3 | 100.0% | 0.0% (3) | 0 | 0.37 | 0 |
| compact-dev | qwen3-coder_30b | graph | 3 | 100.0% | 0.0% (3) | 0 | 0.37 | 0 |
| final-dev | qwen2.5-coder_7b | bm25 | 3 | 100.0% | 0.0% (3) | 0 | 0.36 | 0 |
| final-dev | qwen2.5-coder_7b | graph | 3 | 100.0% | 0.0% (3) | 0 | 0.37 | 0 |
| final-dev | qwen2.5-coder_7b | morph | 3 | 66.7% | 33.3% (3) | 9731 | 35.39 | 1 |
| final-dev | qwen2.5-coder_7b | no_forgetting | 3 | 66.7% | 33.3% (3) | 9738 | 35.42 | 1 |
| final-dev | qwen2.5-coder_7b | rerank | 3 | 100.0% | 33.3% (3) | 3601 | 16.03 | 0 |
| final-dev | qwen2.5-coder_7b | stateless_summary | 3 | 100.0% | 100.0% (3) | 6182 | 38.80 | 1 |
| final-dev | qwen3-coder_30b | bm25 | 3 | 100.0% | 0.0% (3) | 0 | 0.37 | 0 |
| final-dev | qwen3-coder_30b | graph | 3 | 100.0% | 0.0% (3) | 0 | 0.37 | 0 |
| validated-dev | qwen2.5-coder_7b | bm25 | 3 | 100.0% | 0.0% (3) | 0 | 0.38 | 0 |
| validated-dev | qwen2.5-coder_7b | graph | 3 | 100.0% | 0.0% (3) | 0 | 0.38 | 0 |
| validated-dev | qwen2.5-coder_7b | morph | 3 | 66.7% | 66.7% (3) | 9509 | 37.51 | 1 |
| validated-dev | qwen2.5-coder_7b | no_forgetting | 3 | 100.0% | 66.7% (3) | 9514 | 37.66 | 1 |
| validated-dev | qwen2.5-coder_7b | rerank | 3 | 66.7% | 66.7% (3) | 3609 | 18.18 | 0 |
| validated-dev | qwen2.5-coder_7b | stateless_summary | 3 | 100.0% | 100.0% (3) | 6264 | 35.85 | 0 |
| validated-dev | qwen3-coder_30b | bm25 | 3 | 100.0% | 0.0% (3) | 0 | 0.38 | 0 |
| validated-dev | qwen3-coder_30b | graph | 3 | 100.0% | 0.0% (3) | 0 | 0.38 | 0 |
| validated-dev | qwen3-coder_30b | morph | 3 | 100.0% | 66.7% (3) | 9580 | 29.44 | 1 |
| validated-dev | qwen3-coder_30b | no_forgetting | 3 | 100.0% | 66.7% (3) | 9585 | 30.24 | 1 |
| validated-dev | qwen3-coder_30b | rerank | 3 | 100.0% | 66.7% (3) | 3609 | 14.08 | 0 |
| validated-dev | qwen3-coder_30b | stateless_summary | 3 | 100.0% | 66.7% (3) | 6250 | 29.10 | 3 |
| validated-test | qwen2.5-coder_7b | bm25 | 3 | 33.3% | 0.0% (3) | 0 | 0.39 | 0 |
| validated-test | qwen2.5-coder_7b | graph | 3 | 33.3% | 0.0% (3) | 0 | 0.38 | 0 |
| validated-test | qwen2.5-coder_7b | morph | 3 | 33.3% | 0.0% (3) | 9413 | 29.39 | 8 |
| validated-test | qwen2.5-coder_7b | no_forgetting | 3 | 33.3% | 0.0% (3) | 9419 | 34.58 | 8 |
| validated-test | qwen2.5-coder_7b | rerank | 3 | 33.3% | 0.0% (3) | 3525 | 18.19 | 1 |
| validated-test | qwen2.5-coder_7b | stateless_summary | 3 | 66.7% | 0.0% (3) | 5839 | 29.10 | 0 |
| validated-test | qwen3-coder_30b | bm25 | 3 | 33.3% | 0.0% (3) | 0 | 0.39 | 0 |
| validated-test | qwen3-coder_30b | graph | 3 | 33.3% | 0.0% (3) | 0 | 0.38 | 0 |
| validated-test | qwen3-coder_30b | morph | 3 | 66.7% | 0.0% (3) | 9206 | 28.95 | 8 |
| validated-test | qwen3-coder_30b | no_forgetting | 3 | 66.7% | 0.0% (3) | 9211 | 30.14 | 8 |
| validated-test | qwen3-coder_30b | rerank | 3 | 66.7% | 0.0% (3) | 3525 | 13.45 | 4 |
| validated-test | qwen3-coder_30b | stateless_summary | 3 | 33.3% | 0.0% (3) | 5859 | 26.46 | 4 |
| before-test | qwen2.5-coder_7b | morph | 3 | 33.3% | 0.0% (3) | 8071 | 16.18 | 1 |
| stress-dev | qwen2.5-coder_7b | morph | 1 | 100.0% | 0.0% (1) | 44029 | 101.68 | 0 |
| stress-dev | qwen2.5-coder_7b | no_forgetting | 1 | 100.0% | 0.0% (1) | 35440 | 97.99 | 0 |

`rerank`, `stateless_summary` and `no_forgetting` are controlled in-repository baselines, not executions of published Agentless/AutoFL systems. All LLM conditions use the same model/backend/token and tool limits within each source version. When generated hypotheses are rejected or absent, the explicitly abstaining pipeline retains its retrieval fallback; invalid outputs/proposals remain counted. Before/after versions intentionally change context construction. Quantized Ollama/structured decoding is not numerically interchangeable with BF16 Transformers on Nibi.

Full traces remain in ignored artifacts/local/. Model digests and generation settings are in each predictions.jsonl.config.json sidecar. Prompt/response/evidence artifacts and tamper-evident audits are preserved for each case.
