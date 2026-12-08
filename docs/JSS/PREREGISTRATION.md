# Pre-registration: confirmatory phase of the MORPH-FL JSS revision (E6)

**Status: FROZEN at tag `jss-prereg` (2026-12-06); deposited on Zenodo, doi:10.5281/zenodo.24979167 (published 2026-12-08 15:31 UTC, before any confirmatory job; the deposited files are byte-identical to the tag).** It is frozen by (1) filling in the O\* line below from the E3
results with the rule in §4, (2) committing, (3) tagging the commit `jss-prereg`, and (4)
depositing the file with a timestamp (Zenodo or OSF), all **before the first E6 job appears in
`hpc/ledger/jobs.jsonl`**. After freezing, any change is an amendment: dated, justified and
listed in §8, with the original text kept.

## 1. Question
Do context reset policies change file-level fault localization by small open code LLMs, and
does withholding the investigator's own hypotheses and dialogue from its requests
(observation-only view) improve it?

## 2. Subjects
- `experiments/revision/subjects/confirm250.json`: 250 issues from `princeton-nlp/SWE-bench`
  (test split, revision `e48e2bd1e9fecd5bbd641e9414ac59da9f2e69f6`), excluding 742 issue IDs that
  appear anywhere in earlier results, reports or development artifacts (all Lite and Verified
  included). Selection: repository round-robin, salted SHA-256 order (`morph-jss-r1-confirm:`),
  from IDs and repository names only.
- List digest (SHA-256 of the newline-joined IDs):
  `ddec8e8b9d89af13b2c86415a0aaa752306d2085c8aba200b710ba090346c759`.
- **Exclusions (decided now):** an issue is excluded from all analyses only if its source
  archive cannot be built or its patch yields no file target. Exclusions are listed with their
  reason. No exclusion depends on a run outcome. Runs that fail for infrastructure reasons
  (node failure, timeout) are rerun with the same seed; they are not dropped.
- **Exclusions applied (from data preparation, 2026-12-05, before any confirmatory run):**
  `sympy__sympy-18667` — the patch yields no file target in the pre-fix source. Analyzed
  sample: 249 issues.

## 3. Conditions
- Runtime: jss-r1 (corrected `ExtractBehavior`), code commit recorded per job in the ledger.
- Policies: continuous context (`no_forgetting`), full adaptive (`morph`), fixed reset
  (`fixed_reset`), observation-only (`stateless_summary`), and O\*; controls BM25 and graph.
- Models: Qwen2.5-Coder-7B-Instruct (`c03e6d35…`), DeepSeek-Coder-6.7B-Instruct (`e5d64add…`);
  Tier B: Qwen2.5-Coder-32B-Instruct (`381fc969…`).
- Seeds 1, 2, 3; budget 32,000 tokens; 16 attempts; temperature 0.2; context 16,384 tokens.

## 4. Selection of O\* (from E3, exploratory phase)
Among the 16 E3 configurations, O\* is the one with the highest mean file MRR averaged over the
two 7B models and three seeds on the 50 exploratory issues; ties (difference < 0.005) go to the
configuration that shows fewer request components (count of D, H, I, P at their + level), then to
the lexicographically smaller name.

**O\* = `cell_D0H0I0P0R0`** (selected on 2026-12-06 by `python -m experiments.revision.select_cell
… --write` → `experiments/revision/selected_cell.json`; outcomes in
`docs/JSS/revision/e3/outcomes.csv`, 4,800 runs = 16 cells × 2 models × 3 seeds × 50 issues).
Model-balanced file MRR 0.6051 (Qwen 0.6307, DeepSeek 0.5795). Within the 0.005 tie margin:
`cell_D1H0I0P0R1` (0.6007, 1 component shown) and `cell_D1H0I0P1R0` (0.6002, 2 shown); O\* shows
none, so the tie rule selects it.

O\* shows no dialogue, no hypotheses, no interpretation and compact provenance, and never resets
(`forgetting = none`, model memory kept). It therefore differs from the observation-only policy
(`stateless_summary`: stateless lifecycle, no model memory), so H2a and H2b remain distinct
contrasts: H2b isolates the minimal request view without the stateless lifecycle.

## 5. Hypotheses and tests (per model; models are never pooled)
| ID | Hypothesis | Test | Family |
|---|---|---|---|
| H1a, H1b | Adaptive reset, and fixed reset, are each equivalent to continuous context in file Top-1 within ±5 pp. | Paired difference per (issue, seed); 90% repository-cluster bootstrap interval inside (−5, +5) pp (equivalent to two one-sided tests at α = 0.05). | Not corrected (each is a separate equivalence claim). |
| H2a, H2b | Observation-only, and O\*, have higher file Top-1 than continuous context. | Exact McNemar on discordant (issue, seed) pairs, one-sided direction stated, reported two-sided; 95% repository-cluster bootstrap interval. | Holm over {H2a, H2b} × models. |
| H3 | Observation-only ends with a nonempty hypothesis pool more often than continuous context. | Exact McNemar on pool availability. | Holm with H2. |

Primary outcome: file Top-1 (the first-ranked file is a patch file). Secondary, reported
descriptively with Â12 and cluster intervals: file MRR, function Top-1 and MRR,
hypothesis-backed Top-1, tokens, elapsed time.

A mixed-effects logistic model (`top1 ~ policy + (1|repo/issue) + (1|seed)`) is fitted as a
robustness check if a GLMM package is available; the decisions above do not depend on it.

## 6. Decision rules for the paper's claims
- H1 equivalence shown → "resets did not change Top-1 (equivalent within ±5 pp)". Not shown →
  "inconclusive", with intervals.
- H2 supported for both 7B models → the abstract may state the improvement with its scope.
  Otherwise → descriptive statement only.
- No ordering of "what is shown" over "when to reset" appears in the abstract or conclusions
  unless H2 holds **and** E3 attributes the effect to request content rather than to the defect
  or to request length.

## 7. Analysis code
`experiments/revision/analyze.py` at the frozen commit (seed 20261204, 2,000 bootstrap draws).

## 8. Amendments
None yet.
