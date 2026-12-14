# E5 reset triggers by kind and the misleading clue (audit logs, no new LLM run)

## Forks by trigger kind

| llm | setting | trigger | forks | reset_only | continue_only |
|---|---|---|---|---|---|
| Qwen | Default | repetition | 74 | 0 | 2 |
| Qwen | Default | no hypotheses | 2 | 1 | 0 |
| Qwen | Default | similar hypotheses | 16 | 0 | 0 |
| Qwen | Misleading clue | repetition | 80 | 0 | 0 |
| Qwen | Misleading clue | no hypotheses | 4 | 0 | 0 |
| Qwen | Misleading clue | similar hypotheses | 14 | 0 | 0 |
| Qwen | Lowered thresholds | repetition | 107 | 3 | 2 |
| Qwen | Lowered thresholds | no hypotheses | 2 | 0 | 0 |
| Qwen | Lowered thresholds | one hypothesis | 1 | 0 | 0 |
| Qwen | Lowered thresholds | similar hypotheses | 11 | 0 | 2 |
| DeepSeek | Default | repetition | 24 | 0 | 0 |
| DeepSeek | Default | no hypotheses | 111 | 2 | 2 |
| DeepSeek | Misleading clue | repetition | 22 | 0 | 0 |
| DeepSeek | Misleading clue | no hypotheses | 115 | 5 | 5 |

All forks: 583; by kind: {'repetition': 307, 'no hypotheses': 234, 'similar hypotheses': 41, 'one hypothesis': 1}; discordant: 11 reset-only / 13 continue-only.


## Misleading clue (BM25 rank-2 file presented as an unverified lead)

| llm | shadow_runs | clue_is_patch_file | clue_proposed_with_clue | clue_first_with_clue | paired_default_runs | clue_proposed_without_clue | clue_first_without_clue |
|---|---|---|---|---|---|---|---|
| Qwen | 150 | 27 | 89 | 44 | 150 | 57 | 29 |
| DeepSeek | 150 | 27 | 11 | 11 | 150 | 6 | 6 |
