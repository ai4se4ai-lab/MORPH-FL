# Local findings and limits

Real Ollama inference completed with the installed Qwen2.5-Coder 7B and Qwen3-Coder 30B models. The locked main matrix contains 72 case-run records: 48 LLM case-runs and 24 repeated model-independent retrieval controls, over only **six unique issues** (three development, three held-out) and one seed. These are not 72 independent benchmark subjects.

## Held-out results

All methods below use the same three held-out cases and unreviewed patch-change labels. The method/model source was frozen before these results were inspected.

| Condition | File Top-1 | MRR | Mean input+output tokens |
|---|---:|---:|---:|
| BM25 | 1/3 | 0.548 | 0 |
| Original 7B MORPH-FL | 1/3 | 0.492 | 8,929 |
| Revised 7B MORPH-FL | 1/3 | 0.464 | 10,974 |
| 7B stateless evidence summary | 2/3 | 0.714 | 7,269 |
| Revised 30B MORPH-FL | 2/3 | 0.714 | 11,163 |
| 30B stateless evidence summary | 1/3 | 0.548 | 7,698 |

The revised 7B implementation does **not** improve held-out accuracy or MRR over the original. The 30B model improves file hits on this small sample, but model capacity/backend behavior is a confound; this does not demonstrate the benefit of the MORPH-FL mechanism. The 7B stateless summary matches its file accuracy using fewer logical tokens. No local condition achieved a function Top-1 hit on this held-out sample. Broad accuracy, calibration, causal localization, and statistical significance remain unestablished.

The two-round matrix does not exercise adaptive forgetting. Continuous-context and adaptive conditions therefore often tie; those ties must not be interpreted as evidence that forgetting helps or never helps. `rerank` here is a grounded single-round hypothesis shortlist with source-evidence ranking and an explicit retrieval fallback, not a reproduction of Agentless. One 30B shortlist case proposed only invalid/out-of-window locations. That model-component abstention remains in the scores and invalid-proposal counts; it is not silently retried or omitted.

## Actual longer-run reset diagnostic

A separate eight-round, 48,000-token development diagnostic on pydicom-901 exercised **one adaptive reset**. All observation IDs present at reset remain in the final evidence store. Continuous context had zero resets and two physical probes; MORPH-FL had one reset and eight physical probes. Token use was 39,234 versus 47,711 respectively; both stopped at a context/token boundary. This establishes functioning reset/retention/accounting mechanics on a real model, not a general effectiveness gain or independently verified causal diagnosis.

## Verified engineering improvements

- Fixed stale trace offsets by resolving named functions against pre-fix ASTs, and allowed investigators to revisit live explanations.
- Removed repeated graph provenance from model prompts while retaining full records in the audit. Mean input per MORPH-FL call on the development set fell from 8,619 to 4,755 tokens (44.8%). More calls were then possible; total per-case tokens and latency did not necessarily fall.
- Reused physical probes across distinct hypothesis wording, preserved independent-agent behavior isolation, and stopped presenting static source matches as confirmed causal support or resolved causal questions.
- Lossless graph packing reduced a complete three-case output from 23,298,252 to 620,187 bytes including all structural artifacts: **97.3% smaller**. Full sample records round-trip exactly. Shared graphs deduplicate across variant/seed cells.

## Published reference, separate from matched controls

Published [Agentless v1.5.0 artifacts](https://github.com/OpenAutoCoder/Agentless/releases/tag/v1.5.0) achieve 3/3 file hits for both file-level and combined predictions on these IDs. This is an **unmatched artifact reference**: its GPT-4o model, source/retrieval scope, tools and budgets differ, costs are unavailable, and upstream source hashes were not independently revalidated. It cannot establish same-budget superiority or equivalence. Coverage/settings/archive checksum are preserved under `agentless_reference/`.

## Nibi continuation

The earlier smoke failed before experiment steps because Arrow was absent. The new deployment loads the verified `arrow/24.0.0` module before creating virtualenvs and uses 40G MIG slices for the 7B inference stages. Source SHA-256 is `c8084ee01c71a3bc0729fec28f283c81472136c4eab53efe8e683e61db83444a`, identical to the locked local implementation.

Smoke `am-smoke-20261019-012041` was submitted with setup/main/score/collect jobs 24550507/24550508/24550509/24550511. The last audit saw setup waiting for Priority and consumers waiting for dependencies. It is not yet a completed real-GPU smoke. No large 300-case study was submitted. The deployment is `/project/def-mbabaei/mbabaei/MORPH-FL-dgxspark-v1`; the original failed deployment remains unchanged.

The next large study should follow successful runtime validation and stronger method validation, including executable discriminating probes and matched upstream baselines. Quantized Ollama structured decoding and BF16 Transformers require separate validation; their outcomes must not be pooled as identical experimental conditions.

Full measurements are in `report.md`, `summary.csv`, `case_scores.csv`, per-cell configuration sidecars, source archives and provenance manifests. Source/evidence traces remain under the ignored local artifacts directory. Negative development attempts are retained. These results motivate further research; they do not justify a claim of significant accuracy improvement.


## Subsequent upstream comparisons and algorithm alignment

The later [upstream-baseline study](../../baselines/results/research_questions.md) adds Agentless/RGFL adaptations, six prospectively selected additional cases, and a larger-tree sensitivity control. It does not preserve the initial three-case impression that 30B is uniformly better: fresh MORPH-FL file Top-1 is 4/6 with 7B and 2/6 with 30B. The subsequent [paper-alignment specification](../../../docs/ALGORITHMS.md) distinguishes historical settings from a separately versioned configurable-policy diagnostic. This original pilot is retained as historical evidence; it must not be presented as the full current evaluation.


A later accounting/artifact audit classified the Nibi runtime smoke as [partial validation](../../baselines/results/nibi_smoke/README.md): all scheduler jobs completed, but setup/preflight has no step completion and one main record contains no valid hypothesis. This supersedes the historical queued status above. Its BF16 outputs remain separate from the local quantized-model comparisons.
