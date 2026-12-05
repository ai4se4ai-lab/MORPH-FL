# E0c: Qwen results with and without the 132 reused predictions

Reused records: 132 = 33 issues x 4 workflows (identified as the pilot keys present with identical token counts in the earlier full-run snapshot). Fresh Qwen issues: 17.

| Subset | Workflow | n | Top-1 | Top-5 % | MRR | Fn Top-1 | Final pools |
|---|---|---|---|---|---|---|---|
| All 50 issues | Full adaptive | 50 | 21/50 | 72.0 | 0.561 | 8/48 | 49/50 |
| All 50 issues | Continuous | 50 | 21/50 | 74.0 | 0.572 | 8/48 | 49/50 |
| All 50 issues | Fixed reset | 50 | 21/50 | 76.0 | 0.577 | 7/48 | 49/50 |
| All 50 issues | Observation-only | 50 | 25/50 | 78.0 | 0.645 | 11/48 | 50/50 |
| Fresh issues only | Full adaptive | 17 | 7/17 | 76.5 | 0.54 | 3/16 | 17/17 |
| Fresh issues only | Continuous | 17 | 7/17 | 76.5 | 0.549 | 3/16 | 17/17 |
| Fresh issues only | Fixed reset | 17 | 7/17 | 82.4 | 0.565 | 3/16 | 17/17 |
| Fresh issues only | Observation-only | 17 | 9/17 | 88.2 | 0.713 | 4/16 | 17/17 |
| Reused issues only | Full adaptive | 33 | 14/33 | 69.7 | 0.572 | 5/32 | 32/33 |
| Reused issues only | Continuous | 33 | 14/33 | 72.7 | 0.584 | 5/32 | 32/33 |
| Reused issues only | Fixed reset | 33 | 14/33 | 72.7 | 0.584 | 4/32 | 32/33 |
| Reused issues only | Observation-only | 33 | 16/33 | 72.7 | 0.61 | 7/32 | 33/33 |

Paired file Top-1 (full adaptive minus comparator), Qwen:

| Subset | Comparator | Full only | Comparator only | Difference (pp) |
|---|---|---|---|---|
| All 50 (n=50) | Continuous | 0 | 0 | 0.0 |
| All 50 (n=50) | Fixed reset | 0 | 0 | 0.0 |
| All 50 (n=50) | Observation-only | 1 | 5 | -8.0 |
| Fresh only (n=17) | Continuous | 0 | 0 | 0.0 |
| Fresh only (n=17) | Fixed reset | 0 | 0 | 0.0 |
| Fresh only (n=17) | Observation-only | 1 | 3 | -11.8 |
| Reused only (n=33) | Continuous | 0 | 0 | 0.0 |
| Reused only (n=33) | Fixed reset | 0 | 0 | 0.0 |
| Reused only (n=33) | Observation-only | 0 | 2 | -6.1 |
