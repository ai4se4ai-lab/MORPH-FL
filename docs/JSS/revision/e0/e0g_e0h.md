# E0g: sensitivity of the Eq. 1 weights (R4-5)

Source: e2 (1200 runs). A rerank with the published weights reproduces the saved ranking on 1200/1200 runs.

Assessments by scope and verdict: causal_prediction inconclusive: 3823, source_presence_only contradicts: 716, source_presence_only inconclusive: 2, source_presence_only supports: 59, static_structure_only contradicts: 991, static_structure_only supports: 80.
Dynamic predictions with a conclusive verdict: 0 — the dynamic weight therefore cannot change any ranking in these runs; only the ratio of the source-presence and static-structure weights matters.

Diff = alternative minus published, file Top-1 in percentage points, 95% repository-cluster bootstrap interval; changed = runs whose Top-1 outcome flips.

| model | policy | ranking | n | top1_saved | top1 | diff_pp | ci | changed | mrr |
|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | Fixed reset | uniform (1, 1, 1) | 150 | 40.0 | 40.0 | 0.0 | [-1.9, 2.0] | 2 | 0.546 |
| deepseek7b | Fixed reset | (0.5, 1, 2) | 150 | 40.0 | 40.0 | 0.0 | [0.0, 0.0] | 0 | 0.543 |
| deepseek7b | Fixed reset | (0.25, 1, 4) | 150 | 40.0 | 40.0 | 0.0 | [0.0, 0.0] | 0 | 0.543 |
| deepseek7b | Fixed reset | no source presence (0, 1, 2) | 150 | 40.0 | 40.0 | 0.0 | [0.0, 0.0] | 0 | 0.543 |
| deepseek7b | Full adaptive | uniform (1, 1, 1) | 150 | 42.7 | 41.3 | -1.3 | [-3.2, 0.0] | 2 | 0.556 |
| deepseek7b | Full adaptive | (0.5, 1, 2) | 150 | 42.7 | 42.7 | 0.0 | [0.0, 0.0] | 0 | 0.565 |
| deepseek7b | Full adaptive | (0.25, 1, 4) | 150 | 42.7 | 42.7 | 0.0 | [0.0, 0.0] | 0 | 0.565 |
| deepseek7b | Full adaptive | no source presence (0, 1, 2) | 150 | 42.7 | 42.7 | 0.0 | [0.0, 0.0] | 0 | 0.565 |
| deepseek7b | Continuous | uniform (1, 1, 1) | 150 | 37.3 | 38.0 | 0.7 | [0.0, 2.1] | 1 | 0.535 |
| deepseek7b | Continuous | (0.5, 1, 2) | 150 | 37.3 | 37.3 | 0.0 | [0.0, 0.0] | 0 | 0.528 |
| deepseek7b | Continuous | (0.25, 1, 4) | 150 | 37.3 | 37.3 | 0.0 | [0.0, 0.0] | 0 | 0.528 |
| deepseek7b | Continuous | no source presence (0, 1, 2) | 150 | 37.3 | 37.3 | 0.0 | [0.0, 0.0] | 0 | 0.528 |
| deepseek7b | Observation-only | uniform (1, 1, 1) | 150 | 42.7 | 40.0 | -2.7 | [-6.7, 0.7] | 6 | 0.564 |
| deepseek7b | Observation-only | (0.5, 1, 2) | 150 | 42.7 | 42.7 | 0.0 | [0.0, 0.0] | 0 | 0.581 |
| deepseek7b | Observation-only | (0.25, 1, 4) | 150 | 42.7 | 42.7 | 0.0 | [0.0, 0.0] | 0 | 0.581 |
| deepseek7b | Observation-only | no source presence (0, 1, 2) | 150 | 42.7 | 43.3 | 0.7 | [0.0, 2.1] | 1 | 0.586 |
| qwen7b | Fixed reset | uniform (1, 1, 1) | 150 | 42.0 | 42.7 | 0.7 | [0.0, 2.1] | 1 | 0.582 |
| qwen7b | Fixed reset | (0.5, 1, 2) | 150 | 42.0 | 42.0 | 0.0 | [0.0, 0.0] | 0 | 0.581 |
| qwen7b | Fixed reset | (0.25, 1, 4) | 150 | 42.0 | 42.0 | 0.0 | [0.0, 0.0] | 0 | 0.581 |
| qwen7b | Fixed reset | no source presence (0, 1, 2) | 150 | 42.0 | 42.0 | 0.0 | [0.0, 0.0] | 0 | 0.581 |
| qwen7b | Full adaptive | uniform (1, 1, 1) | 150 | 42.0 | 42.0 | 0.0 | [-1.9, 2.0] | 2 | 0.574 |
| qwen7b | Full adaptive | (0.5, 1, 2) | 150 | 42.0 | 42.0 | 0.0 | [0.0, 0.0] | 0 | 0.578 |
| qwen7b | Full adaptive | (0.25, 1, 4) | 150 | 42.0 | 42.0 | 0.0 | [0.0, 0.0] | 0 | 0.578 |
| qwen7b | Full adaptive | no source presence (0, 1, 2) | 150 | 42.0 | 42.7 | 0.7 | [0.0, 2.0] | 1 | 0.582 |
| qwen7b | Continuous | uniform (1, 1, 1) | 150 | 43.3 | 44.0 | 0.7 | [0.0, 2.1] | 1 | 0.589 |
| qwen7b | Continuous | (0.5, 1, 2) | 150 | 43.3 | 43.3 | 0.0 | [0.0, 0.0] | 0 | 0.588 |
| qwen7b | Continuous | (0.25, 1, 4) | 150 | 43.3 | 43.3 | 0.0 | [0.0, 0.0] | 0 | 0.588 |
| qwen7b | Continuous | no source presence (0, 1, 2) | 150 | 43.3 | 43.3 | 0.0 | [0.0, 0.0] | 0 | 0.588 |
| qwen7b | Observation-only | uniform (1, 1, 1) | 150 | 50.0 | 50.0 | 0.0 | [0.0, 0.0] | 0 | 0.635 |
| qwen7b | Observation-only | (0.5, 1, 2) | 150 | 50.0 | 50.0 | 0.0 | [0.0, 0.0] | 0 | 0.639 |
| qwen7b | Observation-only | (0.25, 1, 4) | 150 | 50.0 | 50.0 | 0.0 | [0.0, 0.0] | 0 | 0.639 |
| qwen7b | Observation-only | no source presence (0, 1, 2) | 150 | 50.0 | 50.7 | 0.7 | [0.0, 2.0] | 1 | 0.644 |

# E0h: how much the withheld pool shapes the ranking (R2-8)

Rankings recomputed (1) by BM25 alone, ignoring the hypothesis pool, and (2) from the hypotheses that received at least one conclusive assessment only. Diff = alternative minus the saved ranking.

| model | policy | ranking | n | top1_saved | top1 | diff_pp | ci | changed | mrr |
|---|---|---|---|---|---|---|---|---|---|
| deepseek7b | Fixed reset | BM25 only (pool ignored) | 150 | 40.0 | 40.0 | 0.0 | [-3.9, 4.1] | 6 | 0.547 |
| deepseek7b | Fixed reset | assessed hypotheses only | 150 | 40.0 | 40.0 | 0.0 | [-2.6, 2.7] | 4 | 0.542 |
| deepseek7b | Full adaptive | BM25 only (pool ignored) | 150 | 42.7 | 40.0 | -2.7 | [-7.5, 2.1] | 8 | 0.547 |
| deepseek7b | Full adaptive | assessed hypotheses only | 150 | 42.7 | 41.3 | -1.3 | [-5.2, 2.8] | 6 | 0.556 |
| deepseek7b | Continuous | BM25 only (pool ignored) | 150 | 37.3 | 40.0 | 2.7 | [-0.7, 6.4] | 6 | 0.547 |
| deepseek7b | Continuous | assessed hypotheses only | 150 | 37.3 | 39.3 | 2.0 | [-0.7, 5.6] | 5 | 0.538 |
| deepseek7b | Observation-only | BM25 only (pool ignored) | 150 | 42.7 | 40.0 | -2.7 | [-10.7, 4.9] | 32 | 0.547 |
| deepseek7b | Observation-only | assessed hypotheses only | 150 | 42.7 | 39.3 | -3.3 | [-6.8, 0.0] | 9 | 0.555 |
| qwen7b | Fixed reset | BM25 only (pool ignored) | 150 | 42.0 | 40.0 | -2.0 | [-14.5, 12.1] | 31 | 0.547 |
| qwen7b | Fixed reset | assessed hypotheses only | 150 | 42.0 | 40.0 | -2.0 | [-11.1, 8.2] | 23 | 0.549 |
| qwen7b | Full adaptive | BM25 only (pool ignored) | 150 | 42.0 | 40.0 | -2.0 | [-14.7, 11.6] | 25 | 0.547 |
| qwen7b | Full adaptive | assessed hypotheses only | 150 | 42.0 | 39.3 | -2.7 | [-13.1, 8.3] | 20 | 0.543 |
| qwen7b | Continuous | BM25 only (pool ignored) | 150 | 43.3 | 40.0 | -3.3 | [-14.4, 9.8] | 31 | 0.547 |
| qwen7b | Continuous | assessed hypotheses only | 150 | 43.3 | 38.0 | -5.3 | [-16.3, 6.9] | 28 | 0.539 |
| qwen7b | Observation-only | BM25 only (pool ignored) | 150 | 50.0 | 40.0 | -10.0 | [-25.2, 7.5] | 33 | 0.547 |
| qwen7b | Observation-only | assessed hypotheses only | 150 | 50.0 | 44.0 | -6.0 | [-19.0, 6.1] | 27 | 0.577 |
