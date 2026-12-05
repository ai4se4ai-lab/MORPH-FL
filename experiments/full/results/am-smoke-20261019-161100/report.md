# Full evaluation results

**Status: COMPLETE; smoke=True.**
Unique subjects: 3; benchmark overlap: 1. Benchmark summaries reuse overlapping issues and are not independent replications.

| Track | Observed records | Planned records |
|---|---:|---:|
| main | 6 | 6 |
| ablations | 8 | 8 |
| budgets | 4 | 4 |
| misdirection | 4 | 4 |
| policy | 1 | 1 |
| retrieval | 2 | 2 |

## Research-question coverage
{
  "RQ1": "Full Lite/Verified file/function patch-proxy comparison; overlap reported, complete only when all planned records present",
  "RQ2": "Long-round memory/ablation, policy sensitivity and disclosed report-blind misdirection; following a wrong lead is checked before counting recovery",
  "RQ3": "Actual tokens, matched timing boundary for MORPH workflows, source observation scopes and multi-budget accuracy; calibration unavailable because confidence is null",
  "missing": [
    "Reviewed causal labels",
    "Independent human causal-chain/diversity annotations",
    "Executable benchmark-container probes",
    "Complete upstream embedding/tool pipelines",
    "Java/BugsInPy ecosystems"
  ],
  "complete": true
}

No significance, calibration or causal-label claim is inferred from partial or static-only results. Seeds are averaged within cases before paired repository-cluster intervals.
