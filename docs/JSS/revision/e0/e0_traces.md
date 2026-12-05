# E0a, E0b, E0d, E0e on the regenerated traces

Runs: 2400 (E1 = v12-equivalent runtime, E2 = corrected runtime jss-r1; 50 issues × 3 seeds per model and policy). Exploratory; no tests.

## E0a: the ambiguity defect (R1-C4, R2-2, R4-2)

Per request: ambiguity entries in the behavior model, duplicates among them, and the behavior model's tokens and share of the request. Top-1 of runs with at least one duplicate vs runs with none (descriptive; duplicates are not randomly assigned).

| runtime | model | policy | ambiguities_per_request | duplicates_per_request | max_duplicates | behavior_tokens | behavior_share | runs_with_duplicates | top1_with | top1_without |
|---|---|---|---|---|---|---|---|---|---|---|
| v12-equivalent | deepseek7b | Fixed reset | 3.169 | 2.167 | 7 | 783 | 0.148 | 138 | 0.406 | 0.083 |
| v12-equivalent | deepseek7b | Full adaptive | 3.081 | 2.081 | 7 | 785 | 0.148 | 141 | 0.397 | 0.333 |
| v12-equivalent | deepseek7b | Continuous | 2.795 | 1.795 | 5 | 801 | 0.145 | 144 | 0.41 | 0.167 |
| v12-equivalent | deepseek7b | Observation-only | 1.169 | 0 | 0 | 0 | 0.0 | 0 | – | 0.44 |
| v12-equivalent | qwen7b | Fixed reset | 1.133 | 0.416 | 8 | 667 | 0.114 | 31 | 0.387 | 0.437 |
| v12-equivalent | qwen7b | Full adaptive | 1.188 | 0.442 | 8 | 674 | 0.114 | 32 | 0.375 | 0.441 |
| v12-equivalent | qwen7b | Continuous | 1.058 | 0.324 | 6 | 684 | 0.115 | 34 | 0.412 | 0.405 |
| v12-equivalent | qwen7b | Observation-only | 0.834 | 0 | 0 | 0 | 0.0 | 0 | – | 0.493 |
| jss-r1 | deepseek7b | Fixed reset | 1 | 0 | 0 | 754 | 0.145 | 0 | – | 0.4 |
| jss-r1 | deepseek7b | Full adaptive | 0.995 | 0 | 0 | 755 | 0.144 | 0 | – | 0.427 |
| jss-r1 | deepseek7b | Continuous | 1.002 | 0 | 0 | 776 | 0.142 | 0 | – | 0.373 |
| jss-r1 | deepseek7b | Observation-only | 1.189 | 0 | 0 | 0 | 0.0 | 0 | – | 0.427 |
| jss-r1 | qwen7b | Fixed reset | 0.689 | 0 | 0 | 665 | 0.111 | 0 | – | 0.42 |
| jss-r1 | qwen7b | Full adaptive | 0.716 | 0 | 0 | 678 | 0.113 | 0 | – | 0.42 |
| jss-r1 | qwen7b | Continuous | 0.724 | 0 | 0 | 684 | 0.114 | 0 | – | 0.433 |
| jss-r1 | qwen7b | Observation-only | 0.871 | 0 | 0 | 0 | 0.0 | 0 | – | 0.5 |

## E0b: request composition and where the budget binds (R1-C6)

| runtime | model | policy | attempts | accepted | input_per_request | first_request | largest | stops |
|---|---|---|---|---|---|---|---|---|
| v12-equivalent | deepseek7b | Fixed reset | 6.787 | 4.567 | 4184 | 4828 | source 56%, behavior 17%, relations 15%, _system 5%, retrieval_rank 1% | context_or_token_budget 136, budget_exhausted 14 |
| v12-equivalent | deepseek7b | Full adaptive | 6.66 | 4.287 | 4207 | 4828 | source 53%, behavior 16%, relations 14%, _dialogue 7%, _system 5% | context_or_token_budget 142, budget_exhausted 8 |
| v12-equivalent | deepseek7b | Continuous | 6.093 | 3.94 | 4432 | 4828 | source 45%, _dialogue 20%, behavior 14%, relations 12%, _system 4% | context_or_token_budget 150 |
| v12-equivalent | deepseek7b | Observation-only | 7.813 | 5.913 | 3517 | 4050 | source 69%, report 18%, _system 7%, summary 2%, retrieval_rank 2% | context_or_token_budget 136, budget_exhausted 14 |
| v12-equivalent | qwen7b | Fixed reset | 5.267 | 4.247 | 4774 | 4141 | source 39%, observations 22%, behavior 12%, hypotheses 11%, relations 10% | context_or_token_budget 137, budget_exhausted 13 |
| v12-equivalent | qwen7b | Full adaptive | 5.147 | 4.12 | 4804 | 4141 | source 35%, observations 21%, behavior 11%, hypotheses 10%, relations 9% | context_or_token_budget 142, budget_exhausted 8 |
| v12-equivalent | qwen7b | Continuous | 4.933 | 3.907 | 4781 | 4141 | source 33%, observations 20%, _dialogue 13%, behavior 10%, hypotheses 10% | context_or_token_budget 146, budget_exhausted 4 |
| v12-equivalent | qwen7b | Observation-only | 6.847 | 5.74 | 3512 | 3464 | source 55%, summary 23%, report 14%, _system 5%, retrieval_rank 1% | context_or_token_budget 131, budget_exhausted 19 |
| jss-r1 | deepseek7b | Fixed reset | 6.933 | 4.713 | 4124 | 4826 | source 56%, behavior 17%, relations 15%, _system 5%, _dialogue 1% | context_or_token_budget 147, budget_exhausted 3 |
| jss-r1 | deepseek7b | Full adaptive | 6.787 | 4.527 | 4142 | 4826 | source 54%, behavior 16%, relations 14%, _dialogue 6%, _system 5% | context_or_token_budget 149, budget_exhausted 1 |
| jss-r1 | deepseek7b | Continuous | 6.027 | 3.947 | 4394 | 4826 | source 46%, _dialogue 19%, behavior 14%, relations 12%, _system 4% | context_or_token_budget 150 |
| jss-r1 | deepseek7b | Observation-only | 7.82 | 5.953 | 3509 | 4048 | source 69%, report 18%, _system 6%, summary 2%, retrieval_rank 2% | context_or_token_budget 140, budget_exhausted 10 |
| jss-r1 | qwen7b | Fixed reset | 5.207 | 4.2 | 4826 | 4139 | source 38%, observations 23%, behavior 11%, hypotheses 11%, relations 10% | context_or_token_budget 135, budget_exhausted 15 |
| jss-r1 | qwen7b | Full adaptive | 5.053 | 4.033 | 4801 | 4139 | source 35%, observations 21%, behavior 11%, hypotheses 10%, relations 9% | context_or_token_budget 139, budget_exhausted 11 |
| jss-r1 | qwen7b | Continuous | 4.973 | 3.953 | 4807 | 4139 | source 33%, observations 20%, _dialogue 13%, behavior 10%, hypotheses 9% | context_or_token_budget 144, budget_exhausted 6 |
| jss-r1 | qwen7b | Observation-only | 6.867 | 5.667 | 3505 | 3462 | source 55%, summary 24%, report 14%, _system 5%, retrieval_rank 1% | context_or_token_budget 131, budget_exhausted 19 |

## E0d: retrieval fallback in the ranking (R1-C5, R2-5)

fallback_at_1 = share of runs whose first file has no hypothesis; fallback_top1 = share of runs whose Top-1 hit comes from such a file.

| runtime | model | policy | fallback_at_1 | fallback_in_5 | fallback_in_10 | top1 | hypothesis_backed_top1 | fallback_top1 |
|---|---|---|---|---|---|---|---|---|
| v12-equivalent | deepseek7b | Fixed reset | 0.84 | 0.968 | 0.984 | 0.38 | 0.047 | 0.333 |
| v12-equivalent | deepseek7b | Full adaptive | 0.847 | 0.969 | 0.985 | 0.393 | 0.053 | 0.34 |
| v12-equivalent | deepseek7b | Continuous | 0.853 | 0.971 | 0.985 | 0.4 | 0.047 | 0.353 |
| v12-equivalent | deepseek7b | Observation-only | 0.113 | 0.767 | 0.883 | 0.44 | 0.407 | 0.033 |
| v12-equivalent | qwen7b | Fixed reset | 0.04 | 0.689 | 0.843 | 0.427 | 0.427 | 0 |
| v12-equivalent | qwen7b | Full adaptive | 0.067 | 0.661 | 0.83 | 0.427 | 0.427 | 0 |
| v12-equivalent | qwen7b | Continuous | 0.08 | 0.675 | 0.836 | 0.407 | 0.4 | 0.007 |
| v12-equivalent | qwen7b | Observation-only | 0.007 | 0.527 | 0.732 | 0.493 | 0.493 | 0 |
| jss-r1 | deepseek7b | Fixed reset | 0.793 | 0.959 | 0.979 | 0.4 | 0.093 | 0.307 |
| jss-r1 | deepseek7b | Full adaptive | 0.807 | 0.961 | 0.981 | 0.427 | 0.093 | 0.333 |
| jss-r1 | deepseek7b | Continuous | 0.82 | 0.964 | 0.982 | 0.373 | 0.06 | 0.313 |
| jss-r1 | deepseek7b | Observation-only | 0.093 | 0.741 | 0.87 | 0.427 | 0.393 | 0.033 |
| jss-r1 | qwen7b | Fixed reset | 0.027 | 0.688 | 0.841 | 0.42 | 0.42 | 0 |
| jss-r1 | qwen7b | Full adaptive | 0.047 | 0.661 | 0.829 | 0.42 | 0.413 | 0.007 |
| jss-r1 | qwen7b | Continuous | 0.047 | 0.671 | 0.834 | 0.433 | 0.42 | 0.013 |
| jss-r1 | qwen7b | Observation-only | 0 | 0.512 | 0.726 | 0.5 | 0.5 | 0 |

## E0e: what resets acted on (R2-3, R3-M2)

Per reset event: the monitor's signals at the trigger, the retained portfolio, and the next three rounds (any new observation; any change of the leading hypothesis).

| runtime | model | policy | resets | runs | consumed_at_reset | gain_rate | repetition | empty_pool | retained | with_rounds_after | new_observations_after | leader_changed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| jss-r1 | deepseek7b | Fixed reset | 228 | 134 | – | 0 | 0 | 0.877 | 0.132 | 0.706 | 0.066 | 0.075 |
| jss-r1 | deepseek7b | Full adaptive | 93 | 91 | 0.654 | 0 | 0.075 | 0.925 | 0.075 | 0.849 | 0.032 | 0.032 |
| jss-r1 | qwen7b | Fixed reset | 155 | 148 | – | 0 | 0 | 0.045 | 2.781 | 0.8 | 0.161 | 0.594 |
| jss-r1 | qwen7b | Full adaptive | 41 | 40 | 0.746 | 0 | 0.6 | 0.098 | 2.561 | 0.585 | 0.049 | 0.366 |
| v12-equivalent | deepseek7b | Fixed reset | 226 | 135 | – | 0 | 0 | 0.903 | 0.106 | 0.69 | 0.031 | 0.035 |
| v12-equivalent | deepseek7b | Full adaptive | 85 | 82 | 0.654 | 0 | 0.035 | 0.965 | 0.047 | 0.824 | 0.035 | 0.035 |
| v12-equivalent | qwen7b | Fixed reset | 155 | 147 | – | 0 | 0 | 0.065 | 2.748 | 0.826 | 0.103 | 0.561 |
| v12-equivalent | qwen7b | Full adaptive | 50 | 44 | 0.756 | 0 | 0.512 | 0.24 | 2.2 | 0.58 | 0 | 0.28 |
