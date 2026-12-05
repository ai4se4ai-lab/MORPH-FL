# Configurable PPF development diagnostic

One previously studied development issue; one seed; 48,000 tokens; eight rounds. Window settings and 15% minimum original-budget expenditure were declared before these runs. This is operational sensitivity, not hyperparameter calibration or held-out accuracy evidence.

| Model | Window | Resets | Distinct probes | Duplicate proposals | Tokens | File Top-1 | Function Top-1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| qwen2.5-coder:7b | 3 | 1 | 2 | 24 | 45,849 | 1 | 0 |
| qwen2.5-coder:7b | 4 | 1 | 2 | 24 | 43,430 | 1 | 0 |
| qwen2.5-coder:7b | 5 | 1 | 1 | 24 | 47,968 | 1 | 0 |
| qwen3-coder:30b | 3 | 2 | 3 | 24 | 42,927 | 1 | 0 |
| qwen3-coder:30b | 4 | 1 | 4 | 20 | 43,570 | 1 | 0 |
| qwen3-coder:30b | 5 | 0 | 5 | 15 | 37,575 | 1 | 0 |

All recorded reset observations remain available in the final ledger. See verification.json for whether each reset was followed by another model request. A reset on the terminal round does not demonstrate a subsequent fresh investigation. No thresholds were selected as optimal from these outcomes. Settings are a separate source version from the upstream-baseline study.
