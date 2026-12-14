# MORPH-FL — JSS Major Revision Plan, Tests and Tracker

Manuscript: *Keep the Evidence, Drop the Reasoning: Context Policies in LLM-Based Fault Localization* ([main.tex](main.tex)).
Reviews: [MORPH_FL_Reviewer_Feedback.md](MORPH_FL_Reviewer_Feedback.md) (R1 Dec 3, R2 Dec 3, R3 Nov 19, R4 Dec 2; all four ask for major revision or more).
Created 2026-12-04. Owner: author. This file is the single source of truth for the revision. Update the tracker (§9) and the logs (§13) after every working session.

---

## 0. How to use this file

| Symbol | Status |
|---|---|
| ☐ | not started |
| ◐ | in progress |
| ● | done, not yet verified |
| ✔ | done and verified by its acceptance test |
| ✖ | dropped or rebutted (the reason is recorded in §13.3) |

**Extent of addressing** (tracker column "Extent", current → target):
`0` not addressed · `1` acknowledged in text only · `2` partially addressed (scoped or limited evidence) · `3` substantially addressed (new evidence, residual limits stated) · `4` fully addressed and verified by a test.

Every row in §9 links to work items: **E#** experiment, **W#** code work package, **M#** manuscript edit, **A#** artifact or release task. An item counts as addressed only when its *acceptance test* passes, not when the text has been edited.

---

## 1. Situation snapshot (facts checked on 2026-12-04)

| Fact | Where | Consequence for the plan |
|---|---|---|
| The paper's 50-issue study (400 runs + 100 controls, frozen **v12**, seed 1) lives on `origin/main`, not on `dev`. | `origin/main:experiments/pilot/results/analysis/scores.csv`, `pilot.json`, `docs/JSS/scripts/analyze_completed_study.mjs` | Branch the revision from a merge of `main` into `dev` (W0). |
| The raw v12 traces (requests, responses, audit logs) are on **UFV**, not on Alliance. | `pilot.json` → `source=/home/babaei/morph-ufv/runs/ufv-full-v12-20261020-01/results`, `frozen_root=/home/babaei/projects/MORPH-FL-full-v12-20261020` | The offline analyses (E0) need them. Pull and digest them first (A1). If they cannot be recovered, E1's seed-1 regeneration replaces them. |
| The frozen v12 code has **no git tag**. Protocol SHA-256 `3afba2e4…f076`. | `pilot.json` | Recover the v12 tree, verify its digest and tag it `jss-v12-frozen` (A1). |
| **Ambiguity defect mechanism:** the LLM echoes the displayed ambiguities; `complaint_to_contract` keeps them and appends the "Expected/observed…" gap note again, so the list grows with each round. | `dev:src/morph_fl/transformations/pipeline.py:30-34` (defective); `origin/main` (fixed in `e3de5ac` with `dict.fromkeys` deduplication and a guarded append) | The corrected runtime **jss-r1** = v12 + this fix + instrumentation only (W1). |
| The observation-only view (`stateless_summary` = `forgetting="stateless", model_memory=False`) changes, all at once: dialogue (dropped), hypotheses, behavior, unresolved predictions, budget (replaced by a `summary` string), relations (dropped), provenance format, and resets/pruning (none). | `src/morph_fl/search/controller.py:202-249`, `agents/sessions.py:30-35`, `search/config.py:88-103` | Factor flags (W2) make each switch independent → factorial design E3. |
| **Graph control**: files in the two-hop slice of the top-5 BM25 seeds come first, in BM25 order. The seeds are BM25 ranks 1–5, so **graph Top-1 and Top-5 always equal BM25**. Only ranks 6 and below can differ. | `controller.py:146-147` | Answers R1-m1 and R3-m1. E0f confirms rank identity on the 50 issues. |
| **Function ranking**: a stable sort of all live hypotheses by score, keeping the first occurrence of each `path::symbol`. Ties keep the order in which hypotheses were inserted into the pool. There is no lexical fallback. | `controller.py:508-515` | Answers R3-m2 (text). |
| Existing infrastructure: misdirection track (wrong BM25-rank-2 clue), reset windows 3/4/5, budget curves 16k/32k/48k, a five-family pin set (Qwen2.5-Coder-7B, DeepSeek-Coder-6.7B, CodeLlama-7B, Mistral-NeMo-12B, Granite-3.1-8B), and the `agentless_adapted` and `rgfl_adapted` external adapters. | `experiments/full/README.md`, `suite.py`, `pins.json` | Reuse them for E5, E7 and E6 rather than writing new code. |
| Four-cluster fleet tooling installed in this repo (from the SHIFT / paper-orchestra-hpc pattern). | `hpc/scripts/ssh-session.sh`, `hpc/scripts/fleet.py`, `hpc/slurm/po_task.sbatch`, `hpc/config/clusters.json`, [hpc/FLEET.md](../../hpc/FLEET.md) | §7. `fleet.py doctor` passes the config check; sessions are DOWN until the user runs `connect all`. |
| Reference issues: same surname and year for Chang 2025 (`bugcerberus2025`, `llmflsurvey2025`), Wang 2026 (`repomem2026`, `ledger2026`), Xu 2025 (`flexfl2025`, `amem2025`) and Yang 2024 (`llmao2024`, `sweagent2024`). Moreau has a redundant `note` field. | `references.bib:144-147` | M-REF. |

---

## 2. Cross-reviewer themes

Most comments overlap. Each theme is addressed once, and its evidence is cited in every response it supports.

| Theme | What reviewers ask | Comments | Primary work |
|---|---|---|---|
| **T1 Confounded contrast** | Separate dialogue, hypothesis visibility, other fields, provenance, pruning and prompt length. | R1-C2, R2-1, R3-M1, R4-1, R4-2 | E3 (factorial), E3b (length control), W2 |
| **T2 Ambiguity defect** | Quantify it, fix it, rerun under matched conditions. | R1-C4, R2-2, R3-M1, R4-2 | E0a, E2, W1 |
| **T3 Robustness** | Seeds, more and independent issues, more and larger models, reused predictions. | R1-C8, R1-C9(ii), R2-6, R3-M3, R4-3 | E1, E6, E0c |
| **T4 Reset effectiveness** | Did resets have a real chance to redirect a stalled investigation? Non-randomized exposure; few Qwen resets. | R2-3, R3-M2, R1-C5 | E5 (forked counterfactual), E0e |
| **T5 DeepSeek empty pools / effectiveness** | The null result is an artifact of the fallback. Is the framework effective enough to be an instrument? | R1-C5, R2-5 | E0d, E2/E6 reporting, M-RQ1 |
| **T6 Cost / ceiling** | Tokens are bounded by the ceiling; decompose by component and attempt; phase timing. | R1-C6, R3-m3 | E0b, E7, W3 |
| **T7 Architecture as contribution** | Novelty vs structured-memory agents; ablate the separation; MemGPT-style eviction; observation preservation untested. | R1-C1, R1-C3, R2-4, R2-7 | E4, M-CONTRIB, M-REL |
| **T8 Terminology** | "grounded", "forgetting", policy/workflow/configuration, rank one/Top-1. | R1-C7, R1-m2, R1-m3, R2-8 | M-TERM |
| **T9 Artifact and data availability** | State what is deposited, where, with a DOI; data statement. | R1-C9 | A1–A4 |
| **T10 Presentation** | Running example, Algorithm I/O, symbols, figures, related-work taxonomy, organization, references. | R4-4…R4-6, R4-m1…m7, R3-m1/m2/t1, R1-m4 | M-* |

---

## 3. Claim strategy and pre-registered decision rules

The revision changes the paper from a post hoc exploratory comparison into a **two-phase study**:

1. **Exploratory phase** (existing v12 data + E0–E4 on the original 50 issues): diagnose the defect, decompose the observation-only view, and fix a *single* best configuration and its hypotheses.
2. **Confirmatory phase** (E6 on ≥250 untouched issues, 3 seeds, ≥2 models; 4 in Tier B): test the pre-registered hypotheses with pre-specified tests.

**Pre-registration (A2):** before any E6 job is submitted, commit `docs/JSS/PREREGISTRATION.md` (hypotheses, primary metric, analysis, exclusion rules, subject list digest, and the E3-selected configuration). Tag the commit `jss-prereg` and archive it on OSF or Zenodo with a timestamp.

Confirmatory hypotheses (to be frozen in A2):

| ID | Hypothesis | Test | Decision → what the paper claims |
|---|---|---|---|
| H1 | Reset policies (adaptive, fixed) do not change file Top-1 relative to continuous context. | Paired TOST equivalence, margin ±5 pp, per model; GLMM marginal effect | Equivalence shown → "resets did not help (equivalent within ±5 pp)". Not shown → "inconclusive", report CIs. A difference → report it, and the abstract changes. |
| H2 | The observation-only view (and the E3-selected cell O\*) improves file Top-1 over continuous context. | Mixed-effects logistic regression (issue ⊂ repo random intercepts, seed), Holm across the family; McNemar per seed as a robustness check | Supported for ≥2 models → the ordering may appear in the abstract with its scope. Otherwise → descriptive statement only (R1-C2 option b). |
| H3 | Under the observation-only view, the share of runs with a nonempty final pool is higher, particularly for weaker instruction followers. | GLMM on the binary pool outcome | Reported as a process finding, never as correctness. |
| H4 | Which factor drives H2 (from E3: dialogue D, hypothesis view H, interpretive fields I, provenance P, reset R). | Factorial main effects and two-way interactions | The paper names the factor(s) responsible, or states that the effect is distributed or interactive. |

**Wording rule (R1-C2, R1-C8):** no ordering of the two mechanisms ("what is shown matters more than when to reset") appears in the abstract or conclusions unless H2 is supported in the confirmatory phase *and* E3 attributes the effect to a request-content factor rather than to the defect or to length.

---

## 4. Experiment program

The cost figures are **planning estimates** derived from the paper's A30 timings (48–140 s per 7B investigation), assuming roughly 120 s per 7B investigation and 480 s per 32B investigation on A100/H100, including overhead. Replace them with smoke-measured throughput (`fleet.py efficiency`) before the full submissions. Each run is one (model, workflow/cell, issue, seed) investigation.

### E0 — Offline analyses of the archived v12 study (no GPU) · Tier A
Inputs: the v12 raw traces (A1) and `scores.csv`. Script: `experiments/revision/offline.py` (W6). Every sub-analysis writes a CSV and a table or figure under `experiments/revision/results/e0/`.

| Sub | Question | Method | Addresses |
|---|---|---|---|
| E0a | How often does the ambiguity defect occur and how large is it? | For every stored request: the number of ambiguity entries, the duplicate count, and the tokens occupied (model tokenizer) and their share of the request; by workflow, model and attempt. Correlate with stop reason and Top-1. | R1-C4, R2-2, R4-2 |
| E0b | Where does the budget bind? What is each request made of? | Per-request token decomposition: system, report, behavior, hypotheses/portfolio, observations, unresolved predictions, relations, source excerpts, dialogue history, other. Per-attempt cumulative curves; the attempt at which the 32k ceiling is reached; distribution of stop reasons. | R1-C6 |
| E0c | Do the conclusions depend on the 132 reused Qwen predictions? | Table 7/8/9 recomputed on (i) all 400, (ii) fresh only (268), and (iii) the reused subset; paired contrasts restricted to issues where all four workflows are fresh. | R1-C9(ii) |
| E0d | How much of each ranking is retrieval fallback? | Per run: whether the final top-1 file comes from a live hypothesis or from the BM25 fallback; the fallback share at Top-1, 5 and 10; a "hypothesis-backed Top-1" metric. | R1-C5, R2-5, T5 |
| E0e | What did resets act on? | For each reset event: pool size, ḡ, ū and d̄ at the trigger, whether the pool was empty, whether the leader changed in the next 3 rounds, and whether new files were shown. | R2-3, R3-M2 |
| E0f | Are the BM25 and Graph controls identical? | Rank-by-rank comparison; the first rank at which they differ; the share of issues where the slice covers ≥ the 20-file pool. | R1-m1, R3-m1 |
| E0g | Sensitivity of Eq. 1 weights | Rescore the saved assessments under alternative weights {(1,1,1), (0.5,1,2), (0.25,1,4), (0,1,2)} and rerank offline. Report the Top-1 changes. | R4-5 |
| E0h | Is "forgetting" accurate for the observation-only view? | Rerank observation-only runs (1) by the internal pool (as published), (2) with the pool ignored (BM25 only), and (3) with the pool restricted to hypotheses whose observations were shown. Shows how much the hidden pool contributes to ranking. | R2-8 |

**Acceptance tests:** every script asserts full key coverage (400 runs, 100 controls). E0c reproduces the published tables exactly when it is given all records (golden comparison against `generated/*.tex`). Token decomposition sums to within ±1% of the logged input tokens for every request.

### E1 — v12 replication with seeds · Tier A
Purpose: estimate seed variance on the *published* runtime, and check that the v12 runs regenerate deterministically.
Matrix: 50 issues × 2 models (Qwen-7B, DeepSeek-6.7B) × 4 workflows × seeds {1 (regenerated), 2, 3} = **1,200 runs ≈ 40 GPU-h**.
Tests: seed-1 regeneration matches the saved `scores.csv` per key (report the agreement rate; any mismatch is documented as GPU nondeterminism). All 132 reused records are regenerated fresh, which closes R1-C9(ii) at the data level.
Output: a variance decomposition (issue / seed / workflow) in the Bouthillier et al. style; per-seed paired tables.

### E2 — Corrected runtime jss-r1 (defect fixed, instrumentation added, nothing else) · Tier A
Matrix: 50 × 2 × 4 workflows × 3 seeds = **1,200 runs ≈ 40 GPU-h**.
Analysis: v12 vs r1 difference-in-differences by workflow. This isolates how much of the observation-only advantage the defect explains (R1-C4: "quantify the defect and rerun").
Tests: a golden-request regression check (W1-T2) confirms that r1 requests equal v12 requests whenever no duplicate ambiguity is present.

### E3 — Factorial decomposition of the observation-only view · Tier A
Factors on jss-r1 (coded −/+):

| Factor | − level | + level |
|---|---|---|
| D dialogue | none (stateless) | role dialogue kept |
| H hypothesis view | portfolio hidden | portfolio shown |
| I interpretive fields | behavior, unresolved predictions, relations and budget hidden | shown |
| P provenance | compact one-line observations | detailed structured observations |
| R reset/prune | never | adaptive reset and pruning |

Design: a 2^(5−1) fractional factorial of **resolution V** with generator **R = −DHIP**. This gives 16 cells, and all main effects and two-way interactions can be estimated. Both published corners are included by construction: D+H+I+P+R− is continuous context, and D−H−I−P−R− is observation-only. Full adaptive comes from E2.
Matrix: 16 cells × 50 × 2 models × 3 seeds = **4,800 runs ≈ 160 GPU-h** (the two corner cells are shared with E2, so about 4,200 new runs).
**E3b length control** (R2-1 "shorter prompts"): the observation-only view padded with *inert* filler (non-informative padding lines) up to the median request length of continuous context; ~~and a richer view truncated to the observation-only length~~ (dropped, §13.2; request length enters the E3 model as a covariate). 1 arm × 50 × 2 × 3 = **300 runs ≈ 10 GPU-h**.
Analysis: logistic GLMM with factor main effects, two-way interactions, issue random effects and seed; effects on Top-1, MRR, function Top-1, pool availability, output tokens and time. **The best cell O\* is chosen by a rule fixed in A2** (highest mean file MRR across both models, with ties going to fewer shown fields). It is frozen before E6.
Tests: W2-T1 (every legacy variant reproduces its v12 request byte-for-byte with defect-free inputs) and W2-T2 (every one of the 16 cells produces the request fields its coding declares, checked by a schema assertion).

### E4 — Architecture and retention ablations · Tier A
On jss-r1, 50 × 2 × 3 seeds per arm:

| Arm | Definition | Answers |
|---|---|---|
| A1 coupled lifecycle | Hypotheses exist only in the dialogue; a reset clears dialogue *and* the pool (no portfolio survives); observations kept. | R1-C1 ("hypotheses and dialogue share one lifecycle") |
| A2 transcript-only | No projected models; the dialogue alone with the oldest turns truncated to fit; a reset restarts from the report. | R1-C1, R2-7 (no separation) |
| A3 observation deletion | As full adaptive, but a reset also removes the recorded observations from all later requests (the ledger is kept for audit but not shown). | R2-4 (is preserving observations useful?) |
| A4 evict-recallable (MemGPT-style) | A bounded dialogue window (last k = 2 turns per role); evicted turns are archived and BM25-recalled into a `recalled_memory` field of ≤1,500 tokens each request. | R1-C3 (the interior point of the retention space) |
| A5 summary reset | At a reset, the dialogue is replaced by an LLM-written summary of ≤300 tokens. | R1-C3, R4-6 (compression lineage) |

Matrix: 5 arms × 300 = **1,500 runs ≈ 55 GPU-h**.
Tests: a unit test per arm asserts the request content before and after a reset (W4-T1…T5); A3 asserts that the I4 assertion still holds for the ledger while the request carries no observation IDs.

### E5 — Targeted reset effectiveness (forked counterfactuals) · Tier A
Problem: reset exposure is not randomized (R1 RQ2, R3-M2), and Qwen rarely triggers resets (R2-3).
Design: **fork at the trigger.** Run full adaptive with a longer budget (64k tokens, 32 attempts). Each time the monitor would reset, snapshot the complete controller state (pools, ledger, sessions, monitor, budget and the RNG state) and run two branches from it under identical seeds: **B-reset** (apply the reset) and **B-cont** (do not reset). A paired difference per trigger gives a causal effect of resetting *conditional on stagnation*.
Subjects that create real plateaus: (i) the 50 original issues; (ii) the same issues with the existing **misdirection clue** (a wrong BM25-rank-2 file shown as an unverified lead); (iii) issues whose r1 continuous-context traces keep a wrong leader for ≥4 rounds. These are selected from E2 *no-reset* traces only, so they carry no outcome information from the reset branch.
Lowered thresholds are an extra condition for Qwen (θ_u = θ_d = 0.3, W = 2), so that resets occur often enough to study.
Measures: the leader changes within 3 rounds; new files and new observations after the trigger; post-reset proposals that cite pre-reset observation IDs or recheck recorded contradictions ("retained observations remain useful", R3-M2); recovery to a patch file (proxy); final Top-1 and MRR.
Matrix: about 100 subject variants × 2 models × 3 seeds × ≈1.5 triggers × 2 branches ≈ **1,800 branch runs ≈ 120 GPU-h** (64k budgets).
Tests: W5-T1 — the two branches share a byte-identical prefix up to the fork (request digests); W5-T2 — the snapshot round-trips (restore → continue equals uninterrupted continuation under a mocked deterministic backend).

### E6 — Confirmation on independent subjects · Tier A (two original models) / Tier B (additional models)
Subjects: **250 untouched issues** — *amended 2026-12-04 (§13.2)*: drawn from the full SWE-bench test split ∖ every ID touched anywhere in the repository (742 IDs, including all Lite/Verified), because only 127 Lite/Verified issues were untouched. Frozen in `experiments/revision/subjects/confirm250.json` (sha256 `ddec8e8b…`). They are repository-stratified and chosen by hash order with the seed string `morph-jss-r1-confirm:` before any label is read. The list digest goes into A2. Optional Tier C: **100 decontaminated issues** from SWE-rebench / SWE-bench-Live created after the model cut-off dates (R4-3, R1-C8, contamination threat).
Arms: continuous, adaptive, fixed reset, observation-only, O\* (from E3), and the BM25/Graph controls.

**Sample-size justification (R4-3 Q1):** for a paired binary outcome the McNemar sample size is n = [z_{α/2}√ψ + z_β√(ψ−δ²)]²/δ². With the observed Qwen discordance ψ = 0.12 and δ = 8 pp, α = 0.05 and 80% power give n ≈ 144. Holm-adjusted α ≈ 0.008 for six comparisons gives n ≈ 225. **Equivalence** of resets (±5 pp, ψ ≈ 0.04) needs n ≈ 140. **250 issues** cover both, before the extra precision from 3 seeds. The 50 issues of the current paper had about 37% power for δ = 8 pp (α = 0.05, unadjusted).

| Tier | Models | Runs | GPU-h (est.) |
|---|---|---|---|
| A | Qwen2.5-Coder-7B, DeepSeek-Coder-6.7B | 250 × 2 × 5 × 3 = 7,500 | ≈ 250 |
| B | + Qwen2.5-Coder-32B-Instruct (larger scale, 32k context) | 3,750 | ≈ 500 (H100 80 GB, or 2 × A100 40 GB on narval) |
| B | + one further family from `pins.json` (Mistral-NeMo-12B or Granite-3.1-8B) | 3,750 | ≈ 160 |
| C | Decontaminated 100 issues × 2 models | 3,000 | ≈ 100 |

### E7 — Budget and ceiling sensitivity · Tier B
Budgets of 16k, 48k and 64k tokens (32k comes from E2) × 50 × 2 × 4 workflows × 2 seeds = **2,400 runs ≈ 105 GPU-h**. These show whether the policy ordering survives when the ceiling does not bind (R1-C6) and give the token-use curves per attempt.

### E8 — Reset-threshold sensitivity · Tier C (optional)
Reuse the alignment track: W ∈ {3, 4, 5} and θ ∈ {0.3, 0.5, 0.7} on 50 × 2 × 1 seed. This answers "the thresholds are design parameters" if a reviewer pushes further.

**Totals:** Tier A ≈ 13,000 runs ≈ **700 GPU-h**; Tier B adds ≈ 765 GPU-h; Tier C ≈ 150 GPU-h. Spread over the four clusters with roughly 10–16 concurrent GPUs, Tier A takes about 1–1.5 weeks of wall time once the code is ready.

---

## 5. Code work packages (each with tests)

| WP | Content | Tests (pytest, `tests/unit/test_revision_*.py`) |
|---|---|---|
| **W0** | Merge `origin/main` into `dev` (pilot results, JSS scripts, defect fix) on branch `jss-revision-r1`; resolve conflicts with the dev five-family changes. | `pytest` green; `node docs/JSS/scripts/analyze_completed_study.mjs` reproduces the 6 tables. |
| **W1** | Runtime **jss-r1**: v12 + the ambiguity fix + instrumentation (W3); version string and protocol digest bumped. | T1 duplicate echo → no growth over 16 mocked rounds; T2 golden-request equality with v12 on defect-free inputs; T3 the protocol digest changes. |
| **W2** | Request factor flags in `SearchConfig`: `show_dialogue`, `show_hypotheses`, `show_interpretation`, `provenance∈{detailed,compact}`, `reset∈{none,adaptive,fixed}`, `prune_on_reset`, `pad_to_tokens`, `truncate_to_tokens`; legacy variants become flag presets. | T1 legacy presets give byte-identical requests; T2 the 16 E3 cells pass a request-schema assertion; T3 padding hits its target to within ±2%. |
| **W3** | Instrumentation: per-request component token counts (model tokenizer), per-phase timing (prefill, decode, grounding, probes, projection), stop reason, the attempt at which the budget binds, a fallback flag, the ambiguity duplicate count, and observation-ID citations in proposals. | T1 component tokens sum to the logged input; T2 phase times sum to the wall time within ±5%; T3 the fields are present in every scores row. |
| **W4** | E4 arms A1–A5 (A4 recall index, A5 summarizer prompt). | T1–T5 request content before and after a reset for each arm. |
| **W5** | State snapshot and fork at a trigger (E5): pickle the controller state plus the RNG; `--fork-at-trigger` runner emits a branch pair. | T1 identical prefix digests; T2 snapshot round-trip with a deterministic mock backend. |
| **W6** | Analysis in Python (`experiments/revision/analyze.py`): GLMM (statsmodels/`pymer4` or a bootstrap fallback), McNemar, TOST, Vargha–Delaney Â12, Holm, a variance decomposition, a repository-cluster bootstrap (2,000 draws, fixed seed), fallback share, and figures. Keep the `.mjs` audit for v12. | T1 reproduces the published v12 tables exactly; T2 known-answer tests for McNemar, TOST and Â12 on synthetic data; T3 deterministic output digests. |
| **W7** | Subject selection for E6 (hash order, exclusion list, no label access) + manifest digest. | T1 the selection is reproducible; T2 no overlap with the excluded IDs; T3 the selector does not open label files (monkeypatched file access). |
| **W8** | Fleet job specs `hpc/experiments/{e1,e2,e3,e3b,e4,e5,e6a,e6b,e7}.json` (command template + matrix + smoke block). | `fleet.py submit --dry-run`, then a smoke run on fir and narval before the full submission (enforced by fleet: no full submit without a smoke run). |

---

## 6. Per-reviewer plans

Format for each comment: **Concern → Response → Actions → Verification (acceptance test) → Manuscript locations**.

### Reviewer 1

**R1-C1 Contributions inconsistent; architecture is unsupported as the primary contribution.**
- Response: accept. The empirical study becomes the primary contribution and the architecture becomes the *instrument*, and the component evidence the reviewer asks for is supplied (E4 A1/A2).
- Actions: M-CONTRIB rewrites the 4 contributions so that (1) is the controlled empirical study, (2) is the diagnostic measures, (3) is the instrument with retention specification and invariants, *validated by E4 ablations*, and (4) is the artifact. Align §6.3's last paragraph (main.tex:730) and the conclusion. Add a short E4 section.
- Verification: a consistency check, by grep across the abstract, §1 and §6, that the contribution statements match; E4 results reported; the R1-C1 row in the response letter cites the E4 table.
- Locations: main.tex:65, 77-83, 730, 796.

**R1-C2 The causal claim is not identifiable.**
- Response: both remedies are applied. E3 is the requested one-factor ablation, done as a factorial, and the abstract and conclusions are restricted to what E3 and E6 support (decision rule §3).
- Actions: E3, E3b, E6; M-ABS, M-DISC.
- Verification: the E3 main-effects table exists; the wording rule in §3 is checked against the final abstract (a checklist item in §10).
- Locations: main.tex:49, 75, 713, 719-720, 740.

**R1-C3 Memory lineage is missing from the comparison (HippoRAG, Ledger, MemGPT); no evict-recallable configuration.**
- Response: add a memory-lineage block to Table 12 (MemGPT, HippoRAG, A-Mem, Ledger, ACON, observation masking/Lindenbauer, HiAgent), state that no cited work contrasts reset timing with retained content under one implementation (checked by a literature scan, logged in §13), and evaluate **E4-A4** (evict-recallable) and **A5** (summary).
- Actions: add the HippoRAG bib entry (Gutiérrez et al., NeurIPS 2024); restructure Table 12 (with R4-6); E4.
- Verification: Table 12 has the memory rows; the A4/A5 results are in the E4 table; the literature-scan query log is in §13.
- Locations: main.tex:520-521 (retention space), 753-770, 785-790.

**R1-C4 The ambiguity defect is asymmetric between configurations.**
- Response: quantify it (E0a), fix it (jss-r1), rerun (E2), and report v12 vs r1.
- Verification: the E0a table (occurrence rate and token share per workflow); the E2 DiD estimate with CI; the abstract no longer mentions an unquantified defect.
- Locations: main.tex:75, 329, 577, 709, 720, 733, 740.

**R1-C5 The DeepSeek null result is an artifact of empty pools.**
- Response: accept. Report DeepSeek as "not comparable at file level, because 44/50 runs fall back to retrieval", base the reset claim on Qwen plus the confirmatory models, and add a fallback-share column and a hypothesis-backed Top-1 metric (E0d) to Table 7.
- Verification: the RQ1 answer and the abstract do not use DeepSeek file Top-1 as evidence about resets; Table 7 has a fallback-share column.
- Locations: main.tex:49, 618, 636-638, 715.

**R1-C6 RQ3 measures the ceiling, not the policy.**
- Response: E0b (component and per-attempt token decomposition, the point at which the budget binds), W3 phase timing in all new runs, E7 budgets.
- Verification: a figure of cumulative tokens per attempt by workflow with the ceiling marked; a component stacked bar; a phase-time table; the RQ3 answer rewritten to state where the budget binds.
- Locations: main.tex:571, 666-688.

**R1-C7 "Grounded" is used in two senses.**
- Response: replace "grounded hypotheses" with "source-valid proposals" everywhere the result is stated; define it once in §3.3.
- Verification: `grep -n "grounded hyp" main.tex` returns 0 matches; "grounding" is kept only for the operation name.
- Locations: main.tex:49, 75, 709 (§5.4), 713-715, 796.

**R1-C8 An ordering is not licensed by one seed and 50 issues.**
- Response: do both. Add seeds (E1, E2) and independent subjects (E6) analyzed as Arcuri & Briand and Bouthillier et al. recommend (both cited), and move the ordering to a hypothesis unless H2 is confirmed.
- Verification: the variance-decomposition table; E6 pre-registered results; the citations added to the bib.
- Locations: main.tex:575, 590, 638, 713, 748.

**R1-C9 Artifact: (i) what is deposited and where, (ii) results with and without reused predictions, (iii) a data-availability statement.**
- (i) A3: Zenodo deposit with DOI of the frozen v12 and r1 source, configurations, scores, receipts, permissible traces (requests and responses are LLM outputs on public SWE-bench data), selection manifests, and the analysis scripts. Appendix A lists the contents.
- (ii) E0c table, plus the E1 regeneration of all 132.
- (iii) A4: a Data Availability section (uncomment and complete main.tex:917-918).
- Verification: the DOI resolves; a clean-environment reproduction (`make reproduce-tables` in a fresh container) rebuilds every table; the reviewer's three sub-requests are answered as three separate items in the response letter.

**Minors:** R1-m1 Table 7 BM25 = Graph (explain from E0f + controller fact §1; state that the rows are identical by construction at Top-1/Top-5). R1-m2: one term, "context policy" (defined at first use); "configuration" only for factorial cells. R1-m3: use "Top-1" throughout, with "(rank one)" at first use. R1-m4: Table 9 header "Mean resets per run (n = 50)".

### Reviewer 2

| # | Concern | Response and actions | Verification |
|---|---|---|---|
| R2-1 | The observation-only gain may be due to shorter prompts or fewer fields; a controlled ablation is needed. | E3 factorial (D, H, I, P, R) + E3b length control. | The E3 effects table; the E3b padded-vs-unpadded contrast reported. |
| R2-2 | The defect affects only the richer configurations. | E0a + jss-r1 + E2 (= R1-C4). | As R1-C4. |
| R2-3 | Adaptive resets are rare for Qwen, so there is little chance to evaluate them. | E0e (what resets acted on) + E5 forked counterfactuals with misdirection and lowered thresholds. | E5 paired reset effects per trigger; Qwen trigger count ≥ 100. |
| R2-4 | Observation preservation is never tested. | E4-A3 (observation deletion at reset) vs full adaptive. | A3 vs adaptive contrast reported; the §4.2 sentence "none of them measures…" replaced by the result. |
| R2-5 | Is MORPH-FL effective enough to be an instrument? Low Top-1; DeepSeek contributes nothing. | (a) Report hypothesis-backed Top-1 and fallback share (E0d). (b) Add an external reference point: the existing `agentless_adapted` and `rgfl_adapted` adapters on the same 50 (+250) issues with the same models (cheap, already implemented). (c) Larger model (E6-B). (d) Argue explicitly that an instrument for a *within-implementation* contrast needs a nonempty pool, and report the issues where it has one. | A table placing MORPH-FL configurations next to the Agentless/RGFL adaptations and BM25; a statement of absolute performance. |
| R2-6 | 50 issues, two small LLMs, one seed. | E1, E2 (3 seeds), E6 (250 issues; 4 models in Tier B). | As R1-C8. |
| R2-7 | Is the architecture distinct from structured-memory agents? What does the metamodel contribute? | Text: a precise distinction (state partitioned by epistemic status, with invariants I1–I4 enforced at insertion and reset, and every request as a model-to-view projection); comparison rows in Table 12; *evidence* from E4-A1/A2. Reduce the claims about MDE novelty. | The new §3 paragraph plus the E4 table. |
| R2-8 | Is "forgetting" accurate for observation-only when hypotheses stay internal? | Rename: the observation-only view *withholds* hypotheses and dialogue from requests; "forgetting" is reserved for deletion or pruning. Quantify the hidden pool's influence (E0h). | Terminology table in §3.1; the E0h result in §5.4. |

### Reviewer 3

| # | Concern | Response and actions | Verification |
|---|---|---|---|
| R3-W1/M1 | A controlled comparison: fix the defect, and vary dialogue, hypothesis display and pruning separately. | jss-r1 + E2 + E3 (the R factor carries pruning). | As R1-C2 and R1-C4. |
| R3-M2 | Validate reset effectiveness on genuinely stalled investigations, with enough budget afterwards; do retained observations inform later assessments? | E5 (forked, 64k budget, misdirection, plateau subjects); citation and recheck measures of pre-reset observations. | E5 table: leader change, new observations, citations of retained observation IDs, recovery. |
| R3-M3 | Robustness across models, scenarios and repeated runs; confirm observation-only on independently selected cases. | E1, E2, E6 (untouched 250 + optional decontaminated 100; Tier B models). The pre-registration states that the *qualitative* conclusions are tested, not just more runs. | Pre-registration tag; the E6 results stated against H1–H3. |
| R3-m1 | How the graph control orders files. | Text in §4.2 (slice first in BM25 order, then the rest; identical to BM25 in the top 5 by construction) + E0f. | The sentence exists; the E0f numbers are cited. |
| R3-m2 | Function-ranking merge and tie rules. | Text in §3.7: stable sort by score; first occurrence of `path::symbol` kept; ties keep pool insertion order; class-only entries are excluded from exact-function hits. Ties are resolved deterministically by hypothesis identifier in r1 (W1). | The sentence exists; a unit test for the tie order. |
| R3-m3 | The RQ3 summary over-claims "driven by output volume". | Reword to "plausibly", then replace with W3 phase timing on the r1 runs. | The RQ3 answer cites the measured decode-time share. |
| R3-t1 | Moreau "luc". | Remove the redundant `note` field from the Moreau entry (references.bib:147) and brace `{L}uc` if needed. | The compiled PDF shows "Luc Moreau and Paolo Missier (Eds.)". |

### Reviewer 4

| # | Concern | Response and actions | Verification |
|---|---|---|---|
| R4-1 | The findings need a systematic interpretation: which kinds of forgetting help, which do not, and when. Scope the conclusions. | A new Discussion subsection with a **factor × outcome table**: dialogue removal, hypothesis hiding, observation retention (E4-A3), pruning (R factor) and interpretive fields, each with its effect on Top-1, pool availability, cost and model. Conclusions scoped to the evaluated configurations, models and benchmark. | The table exists; no generalization to "LLM agents" without a scope qualifier (grep check). |
| R4-2 | Confounds and the defect (= R2-1, R2-2). | E3, E3b, E0a, E2. | As above. |
| R4-3 | (a) Why 50? (b) Another 50? (c) Composition or difficulty effects? (d) More issues or resampling? More model families and larger sizes; seeds. | (a) The power analysis (§4 E6) and an honest statement that the original 50 was chosen for cost. (b) Subsample-robustness: 1,000 random 50-issue subsamples of the 250 confirmation issues, reporting the distribution of the paired difference. (c) Leave-one-repository-out analysis + a difficulty stratum (BM25 rank of the patch file: 1 / 2–5 / >5) as a moderator. (d) E6 250 issues, E6-B 4 models incl. 32B, 3 seeds. | Each of (a)–(d) answered separately in the response letter; subsample and LORO figures. |
| R4-4 | The framework's execution is unclear (Figure 1 blocks, roles, how models update); add a full running example. | Extend §2.2/§3.8: a step-by-step trace figure (a swimlane per role: request view → LLM proposals → grounding → probes → assessment → monitor → reset → rank), with concrete JSON snippets of one projected request and one response from the running example, generated by an executable script (`experiments/revision/trace_example.py`) so that it matches the code. Map each Fig. 1 block to Fig. 2 elements and to the Table 13 functions. | The script runs in CI; its output matches the figure text (test). |
| R4-5 | Algorithm and math clarity: ExtractBehavior before Algorithm 1; Eq. 1 weights justified; h/h′ in Eq. 2; S_j before Eq. 3; the indicator in Eq. 5. | Define ExtractBehavior (input r, z; output b; replace-not-append semantics in r1) in §3.3 before Algorithm 1. Eq. 1: the rationale (ordinal strength of evidence) + the **E0g sensitivity analysis**; note the correlation threat. Eq. 2: "for two hypotheses h, h′ ∈ H". Define S_j before Eq. 3. Define 𝟙[·] at its first use (Eq. 2) and unify `\mathbf{1}` and `\mathbb{1}`. | A symbol-definition checklist (every symbol defined before or at first use); the E0g table. |
| R4-6 | Related work as a taxonomy that pins down what is new. | Reorganize §8 into 5 categories (LLM-based FL agents; hypothesis-driven debugging and diagnosis; agent memory and context management; context compression and reset; models@runtime/MDE). Each ends with "addressed / open / what MORPH-FL adds". Restructure Table 12 by category with a "contrasts reset timing vs retained content?" column. | Table 12 grouped; each subsection ends with a delta statement. |
| R4-m1 | Merge §2.1–2.3; reduce Discussion/Threats overlap. | Merge into one "Background and Motivation"; move the confound and defect material to Threats and cross-reference it from the Discussion. | Section count; no paragraph duplicated between §6 and §7 (manual diff). |
| R4-m2 | Visualizations. | Figures: (1) paired Top-1 dot-plot with CIs per model and policy; (2) fallback share and pool availability bars; (3) cumulative tokens per attempt; (4) E3 factor-effect forest plot; (5) E5 forked-branch outcomes. Generated by W6 from the data (no hand edits). | Figures are generated by the script; the digests are recorded. |
| R4-m3 | Algorithm Input/Output instead of Require/Ensure. | `\algrenewcommand\algorithmicrequire{\textbf{Input:}}` and the matching Output command; consistent parameter formatting. | Compiled PDF check. |
| R4-m4 | Generic captions. | Rewrite every figure and table caption so that it stands alone (what is shown, the unit, n, and how to read it). | Caption checklist §10. |
| R4-m5 | The `config.py:2` notation. | Show line numbers in Listing 1 (`numbers=left` per file, restarting) and write "config.py, line 2". | Compiled PDF check. |
| R4-m6 | Reference suffixes and incomplete entries. | The 4 same-surname pairs → check that natbib distinguishes them by first author's initial or that the suffixes are correct (they are different first authors, so the suffix should not appear if the full names differ; fix the bst/`\citeauthor` usage). Run `verify_citations.py` (paper-orchestra) + a completeness pass (pages, venue, DOI). | Zero warnings from the bib-check script. |
| R4-m7 | Concision. | A tightening pass after all content changes; target −10% words in §§3–7 excluding the new results. | Word count before and after recorded in §13. |

---

## 7. HPC execution (four Alliance clusters, SHIFT pattern)

Tooling (installed 2026-12-04): `hpc/scripts/ssh-session.sh`, `hpc/scripts/fleet.py`, `hpc/slurm/po_task.sbatch`, `hpc/config/clusters.json`, [hpc/FLEET.md](../../hpc/FLEET.md), [hpc/STATE.md](../../hpc/STATE.md). The older single-cluster graph (`hpc/slurm/submit.py`, `hpc/config/cluster.env`) stays in place for the frozen pipelines.

**Cluster preference (December 2026):** fir and narval first, rorqual second, nibi last (its priority comes too late). Default weights: `--weights fir=0.4,narval=0.35,rorqual=0.2,nibi=0.05`. 32B models: fir and rorqual (H100 80 GB), or narval with `gres gpu:a100:2`. Use MIG slices (`h100_2g.20gb`) for 7B smoke runs where they are offered (`fleet.py probe`).

Session procedure (each working session):
```bash
# 1. you, in a terminal (password + Duo MFA once per cluster; sessions last 12 h)
bash hpc/scripts/ssh-session.sh connect all          # nibi, fir, narval, rorqual
bash hpc/scripts/ssh-session.sh status all
# 2. agent
python hpc/scripts/fleet.py doctor
python hpc/scripts/fleet.py probe                     # GPUs, queues, fairshare, quotas -> pick weights
python hpc/scripts/fleet.py deploy --sites fir,narval,rorqual,nibi
python hpc/scripts/fleet.py deploy --data <staged models+cases> --sites fir,narval,rorqual,nibi
python hpc/scripts/fleet.py setup-env --sites fir,narval,rorqual,nibi
python hpc/scripts/fleet.py submit --spec hpc/experiments/e2.json --tag e2-smoke --smoke --sites fir,narval
python hpc/scripts/fleet.py watch --tag e2-smoke --interval 120 --max-hours 1
python hpc/scripts/fleet.py efficiency --tag e2-smoke  # right-size time/mem; update §4 estimates
python hpc/scripts/fleet.py submit --spec hpc/experiments/e2.json --tag e2 --sites fir,narval,rorqual,nibi \
       --weights fir=0.4,narval=0.35,rorqual=0.2,nibi=0.05
python hpc/scripts/fleet.py watch --tag e2            # status + fetch + collect into hpc/results/
python hpc/scripts/fleet.py retry --run <run_id>      # failed/missing tasks only
python hpc/scripts/fleet.py accounting                # GPU-hours for the paper
```

Rules:
- Compute nodes have no internet. Stage the models (pinned HF revisions from `experiments/full/pins.json`, plus `Qwen2.5-Coder-32B-Instruct` and the chosen fourth family pinned to a commit) and the SWE-bench snapshots on a login node or locally, then `deploy --data`.
- Every spec writes to `$PO_OUT`, one JSONL record per run with the full W3 instrumentation, and is resumable (it skips completed keys).
- No full submission without a passing smoke run on the same site (fleet enforces this).
- Shard by (model, cell, seed) with roughly 25–50 issues per task, so that one task loads one model once and fits a 12 h limit with requeue.
- After each `watch`, append to `hpc/STATE.md` and the run ledger in §13.4.

Submission order (dependencies): A1 → W0 → W1–W3 → E0 (local) → E1 + E2 (parallel) → E3 + E3b + E4 → freeze O\* → **A2 pre-registration** → E5, E6-A → E6-B, E7 → analysis.

---

## 8. Statistical analysis plan (applies to E1–E7)

- **Unit**: issue × model × policy × seed. Primary outcome: file Top-1 (binary). Secondary outcomes: file MRR, function Top-1 and MRR, hypothesis-backed Top-1, final-pool availability, output tokens, elapsed time, and resets per run (denominator stated).
- **Primary model**: a mixed-effects logistic regression, `top1 ~ policy (+ factors in E3) + (1|repo/issue) + (1|seed)`, fitted per model. Report marginal effects (pp) with 95% repository-cluster bootstrap CIs (2,000 draws, fixed seed).
- **Robustness checks**: McNemar per seed; pooled exact discordance counts; leave-one-repository-out; random 50-issue subsamples.
- **Equivalence**: paired TOST with a ±5 pp margin for the reset policies.
- **Effect sizes** for continuous outcomes: Vargha–Delaney Â12 with bootstrap CIs (Arcuri & Briand 2014).
- **Multiplicity**: Holm within each pre-registered family (confirmatory); the exploratory results (E0–E4) are labeled as exploratory and get no p-values.
- **Variance**: decomposition into issue, seed and policy components (Bouthillier et al. 2021).
- Two models are never pooled into a single accuracy estimate. Token counts are compared within a model only.

---

## 9. Master tracking table

Columns: **ID** · **Reviewer comment** · **Type** (T = text, An = offline analysis, Ex = experiment, Ar = artifact) · **Work items** · **Acceptance test** · **Status** · **Extent now → target** · **Evidence / notes**

| ID | Comment (short) | Type | Work | Acceptance test | Status | Extent | Evidence / notes |
|---|---|---|---|---|---|---|---|
| R1-C1 | Contributions inconsistent; architecture unsupported | T+Ex | M-CONTRIB, E4 (A1, A2) | Contribution statements consistent; E4 table cited | ◐ | 0 → 4 | E4 arms A1/A2 implemented (W4 ✔); runs + M-CONTRIB pending **12-07: E4 complete** (`docs/JSS/revision/e4/`); letter filled: A1/A2 not detectably different from full adaptive (Holm min p 0.19). Remaining: M-CONTRIB text. |
| R1-C2 | Causal claim not identifiable | Ex+T | E3, E3b, E6, M-ABS | E3 effects table; §3 wording rule satisfied | ● | 0 → 4 | E3 16 cells + E3b padding implemented and tested (W2 ✔); **12-06: E3 complete (4,800 runs; `docs/JSS/revision/e3/`)**; E3b pending narval; **12-05:** E3 running (fir 65/75 done); E3b submitted with corrected padding (Qwen 6,985 / DeepSeek 2,832 chars) **12-06:** response letter filled with E3 effects + F4; E3b (rorqual) and E6 H2 remain. **12-07: E3b complete**: padding lowers obs-only Top-1 −4.0 (Qwen) / −8.0 pp (DeepSeek, McNemar p 0.029) ≈ the E2 obs-only advantage → length explains much of it; letter filled. Remaining: E6 H2, M-ABS.; **12-11 E6:** H2a/H2b supported for both models (obs-only +9.6/+7.8 pp, O* +8.7/+6.6 pp, Holm p<0.001); per §6 rule 3 no 'what is shown > when to reset' claim (E3/E3b do not attribute the effect to content). Letter filled. |
| R1-C3 | Memory lineage + evict-recallable | T+Ex | M-REL, E4 (A4, A5), bib HippoRAG | Table 12 memory rows; A4/A5 results | ◐ | 0 → 4 | Text done: HippoRAG + memory lineage in §8.4 and Table 12; §8.6 states that no cited work varies reset timing and retained content in one implementation; evict+recall (A4) and summary reset (A5) announced as arms. Pending: E4 results; systematic search to back the claim (§13.5) **12-07:** E4 results in the letter. |
| R1-C4 | Ambiguity defect asymmetric | An+Ex | E0a, W1, E2 | E0a rates; v12 vs r1 DiD with CI | ● | 1 → 4 | Fix in jss-r1 (`ambiguity_dedup`); test `test_v12_grows_ambiguities_r1_does_not` ✔; DiD awaits E1/E2 runs; **12-05:** E2 done (1,200 runs, 0 ambiguity duplicates in jss-r1); E1 fir 39/39, rorqual 16/21 → DiD when E1 completes; **12-05 E1 done:** DiD of (full adaptive − observation-only) Top-1, E2 minus E1: Qwen −1.3 pp [−6.7, 4.8], DeepSeek +4.7 pp [−1.3, 10.2] (`docs/JSS/revision/e1e2_defect.md`). Qwen obs-only vs continuous: +8.7 pp (E1) and +6.7 pp (E2) → the defect does not explain the Qwen advantage; for DeepSeek the adaptive vs obs-only gap (−4.7 → 0.0) closes after the fix. E0a: v12 runtime puts 1.8–2.2 duplicate ambiguities per DeepSeek rich-view request (0.3–0.4 Qwen), 0 in obs-only (behavior model not shown) — confirms the asymmetry. Remaining: §5/§6 text |
| R1-C5 | DeepSeek null is an empty-pool artifact | An+T | E0d, M-RQ1 | Fallback column; RQ1 answer rewritten | ☐ | 1 → 4 | §6.1 already says this; the abstract and RQ1 do not; **12-05 E1 done:** E0d: DeepSeek rich views put a retrieval-only file first in 79–85% of runs; 31–35% of runs get Top-1 only through fallback vs 5–9% through a hypothesis; obs-only 39–41% hypothesis-backed (`docs/JSS/revision/e0/e0_traces.md`). Remaining: abstract/RQ1 wording |
| R1-C6 | RQ3 measures the ceiling | An+Ex | E0b, W3, E7 | Per-attempt and component token figures; budget-binding attempt | ● | 0 → 4 | W3 per-component tokens, prefill/decode, phase times ✔; E7 spec written; runs pending; **12-05:** E2 request profile: source text is 33–69% of request tokens; obs-only requests ≈35% shorter (Qwen 12.9k vs 19.8k chars median); budget stop 87–100% of runs; E7 (16k/48k/64k) submitted, 100 tasks; **12-05 E1 done:** E0b: 5–8 attempts per run, 3.5–4.8k input tokens per request, first request 3.5–4.8k; 87–100% of runs stop on the context/token budget **12-07: E7 complete** (2,400 runs, `docs/JSS/revision/e7/`): budget still binds at 64k (72–100% stop on it); full adaptive Top-1 39/41/42% (Qwen), 40/38/42% (DeepSeek) at 16k/48k/64k; ordering unchanged at every budget (Qwen obs-only +9/+8/+11 pp over full adaptive, Holm p 0.067/0.17/0.038; DeepSeek all within 5 pp). Letter filled. **12-08:** F6 (Top-1 by budget, `rev_f6_budget_e7`) + test; F3 already gives the per-attempt token curve with the budget marked. |
| R1-C7 | "Grounded" in two senses | T | M-TERM | grep "grounded hyp" = 0 | ✔ | 0 → 4 | "grounded hypotheses" → "source-valid proposals" in abstract, §1, RQ4 answer, conclusion; defined at first use; `grep 'grounded hyp'` = 0 outside comments |
| R1-C8 | Ordering not licensed by 1 seed | Ex+T | E1, E2, E6, W6 | Variance decomposition; H2 pre-registered result | ● | 1 → 4 | E1/E2 specs: 3 seeds × 2 models; runs pending; **12-05:** E2 seed table: Top-1 varies by up to 8 pp across seeds for one policy (Qwen continuous 40/48/42); 5–10 of 50 issues change outcome across seeds; seed share of variance 9–18%; **12-05 E1 done:** E1 also 3 seeds: Qwen continuous 40.7% vs obs-only 49.3% (seed spread up to 8 pp); **12-07 E7:** 2 seeds at 3 budgets; seed share 12–27%, 8–17 of 50 issues change outcome across seeds; **12-11 E6:** 3 seeds × 249 issues; a policy's Top-1 varies ≤4.8 pp across seeds; obs-only > continuous in every seed for both models. |
| R1-C9(i) | What is deposited, and where | Ar | A3 | DOI resolves; contents listed in Appendix A | ☐ | 0 → 4 | |
| R1-C9(ii) | With/without the 132 reused | An+Ex | E0c, E1 | E0c table; all 132 regenerated | ◐ | 0 → 3 | E0c ✔ `docs/JSS/revision/e0/e0c_reuse.md`: 132 = 33 issues × 4; Obs-only gap −11.8 pp fresh vs −6.1 pp reused; resets = continuous in both. E1 regenerates all 132; **12-05 E1 done:** all 132 formerly reused records regenerated fresh (E1, 3 seeds) |
| R1-C9(iii) | Data availability statement | T | A4 | Section present in the compiled PDF | ☐ | 0 → 4 | Draft is commented out at main.tex:917 |
| R1-m1 | BM25 = Graph rows | An+T | E0f, M-RQ1 | Explanation + E0f numbers | ✔ | 0 → 4 | E0f numbers + construction sentence in §4 (variants paragraph), commit 8b5a3e1 |
| R1-m2 | Policy/workflow/configuration terms | T | M-TERM | One term defined; grep audit | ✔ | 0 → 4 | One term "context policy" defined in §4.1 (policy = arm; configuration = its option values); 55 "workflow(s)" replaced; Table 5 caption rewritten |
| R1-m3 | Rank one vs Top-1 | T | M-TERM | grep "rank one" ≤ 1 (definition) | ✔ | 0 → 4 | "rank one" → "Top-1" everywhere (0 left); Top-1 defined at first use in §1 |
| R1-m4 | Mean-resets denominator | T | M-TAB9 | Header states n = 50 | ✔ | 0 → 4 | Table 9 header "Mean resets per run"; caption states n = 50 runs per row and the denominator |
| R2-1 | Controlled ablation of prompt components | Ex | W2, E3, E3b | E3/E3b tables | ◐ | 0 → 4 | W2 + E3/E3b code ✔; runs pending; **12-05:** = R1-C2 **12-06:** E3 effects in the letter (as R1-C2); E3b pending. **12-07:** E3b done; letter item 1 filled. |
| R2-2 | Defect imbalance | An+Ex | E0a, E2 | = R1-C4 | ● | 1 → 4 | = R1-C4; **12-05:** = R1-C4; **12-05 E1 done:** = R1-C4 |
| R2-3 | Few Qwen resets | An+Ex | E0e, E5 | ≥100 Qwen triggers in E5; paired effects | ● | 0 → 3 | W5 fork/replay ✔ (prefix digest verification); E5 spec: 3 settings incl. lowered thresholds for Qwen; runs pending; **12-05:** e5-probe ✔ on GPU (branches replay 4–5 steps with verified digests; every reset arm resets once); full E5 submitted (150 tasks, fir/narval/rorqual); **12-05 E1 done:** E0e: full-adaptive resets happen at 65–76% of the budget with zero evidence gain; DeepSeek resets act on an empty pool 92–97% of the time; new observations in the next 3 rounds after only 0–16% of resets; Qwen leader changes after 28–37%. E5 (running) estimates the causal effect **12-07: E5 complete** (150/150; `docs/JSS/revision/e5/`, F5): triggers 61–81% Qwen, 90–91% DeepSeek; reset vs continue flips Top-1 in ≤5 runs each way per setting (all p = 1.0); DeepSeek pool 27–29% vs 19–20%. Letter filled. |
| R2-4 | Observation preservation untested | Ex | E4-A3 | A3 vs adaptive contrast | ◐ | 1 → 4 | A3 observation_deletion ✔ (code+test); runs pending **12-07:** E4 results in the letter. |
| R2-5 | Framework effectiveness | An+Ex+T | E0d, external adapters, E6-B | Placement table vs Agentless/RGFL/BM25 | ● | 0 → 3 |; **12-11 E6:** BM25 and graph 39.4% Top-1 on confirm; continuous 43.4% (Qwen) / 38.0% (DeepSeek); obs-only 53.0 / 45.8%. Scope statement (no comparison with independent agents). Letter filled; abstract/§7 text pending. |
| R2-6 | Sample, models, seed | Ex | E1, E2, E6 | As R1-C8 | ● | 1 → 4 | **12-05:** 3 seeds × 2 models in E1–E5/E7; confirm250 prepared; **12-11 E6** done (249 issues, 3 seeds); 32B tier skipped (deviation stated). Letter filled. |
| R2-7 | Architecture vs structured memory | T+Ex | M-ARCH, M-REL, E4 | New §3 paragraph + E4 | ● | 0 → 3 | New §3.2 paragraph "What the metamodel adds to structured memory" (status fixed per element, typed operations, per-model reset semantics with I4); explicitly no claim that the representation improves localization; E4 adds A1/A2 evidence **12-07:** E4 results in the letter. |
| R2-8 | "Forgetting" term for observation-only | T+An | M-TERM, E0h | Terminology table; E0h | ● | 0 → 4 | forget (delete) vs withhold (omit from requests) defined in §1; observation-only described as withholding; E0h pending E1 data; **12-05: E0h done on E2**: ignoring the withheld pool (BM25 only) lowers Qwen observation-only Top-1 from 50.0% to 40.0% (33/150 runs change); only-assessed hypotheses give 44.0% → the withheld pool shapes the ranking, so 'withholding' (not 'forgetting') is the accurate term. Note: unassessed proposals score 0 and rank above all retrieval-only files (−1). Remaining: §5 text |
| R3-M1 | Controlled comparison + fix defect | Ex | W1, W2, E2, E3 | = R1-C2/C4 | ◐ | 1 → 4 | = R1-C2/C4 |
| R3-M2 | Targeted reset validation | Ex | W5, E5 | E5 table incl. retained-observation use | ● | 0 → 3 | = R2-3; **12-05:** = R2-3; **12-05 E1 done:** = R2-3 (E0e) **12-07: E5 complete** (150/150; `docs/JSS/revision/e5/`, F5): triggers 61–81% Qwen, 90–91% DeepSeek; reset vs continue flips Top-1 in ≤5 runs each way per setting (all p = 1.0); DeepSeek pool 27–29% vs 19–20%. Letter filled. |
| R3-M3 | Robustness + independent confirmation | Ex | A2, E6 (+ decontaminated) | Pre-registered H1–H3 results | ● | 1 → 4 | confirm250 frozen (W7 ✔, sha256 ddec8e8b…); data prep running; A2 pending; **12-05:** confirm250 prepared 250/250; sympy__sympy-18667 excluded by the pre-registered rule (no file target) → 249; data deploy to 4 clusters running; **12-08:** pre-registration deposited (doi:10.5281/zenodo.24979167); E6 smoke ✔; E6 full submitted (300 + 50 controls); **12-11: E6 complete** (7,470 runs; `docs/JSS/revision/e6/confirmatory.md`): H1a/H1b equivalent (±5 pp) and H2a/H2b/H3 supported for both models; leave-one-repo-out obs-only advantage +8.4..+11.0 (Qwen), +5.6..+9.4 pp (DeepSeek). Letter filled. |
| R3-m1 | Graph control ordering | T+An | E0f | Sentence + numbers | ✔ | 0 → 4 | = R1-m1 (8b5a3e1) |
| R3-m2 | Function merge/tie rules | T+code | M-RANK, W1 tie-break test | Sentence + unit test | ✔ | 0 → 4 | Tie/merge rules in §3.6 (stable sort, first occurrence of path::symbol kept, insertion order on ties); verified against controller.py function_ranking (8b5a3e1) |
| R3-m3 | RQ3 "driven by output" | T+Ex | W3 | The answer cites measured phase times | ● | 0 → 4 | **12-05:** measured: median prefill share 0.6–6% of LLM time per request; run time is decode-dominated (Qwen ≈600 output tok/request) → supports 'driven by output' with numbers; text pending |
| R3-t1 | "luc" Moreau | T | M-REF | PDF shows "Luc" | ✔ | 0 → 4 | Redundant lower-case note removed; PDF shows "Moreau, L., Missier, P., 2013" (8b5a3e1) |
| R4-1 | Systematic interpretation | T+Ex | M-DISC (factor table), E3, E4 | Factor × outcome table | ◐ | 0 → 4 | **12-06:** E3 factor × outcome effects available (effects.csv, F4); table in §6 when results are rewritten. |
| R4-2 | Confounds + defect | Ex | = R2-1, R2-2 | — | ☐ | 1 → 4 | |
| R4-3a | Why 50 | T | Power analysis | Paragraph in §4.3 | ● | 0 → 4 | Power paragraph drafted (`docs/JSS/revision/design_section.tex` §Subjects: McNemar n≈145 / 224 Holm, TOST n≈137, 37% power at n=50; Connor 1987); enters main.tex with the results |
| R4-3b | A different 50? | An | Subsample analysis (E6 data) | Subsample distribution figure | ● | 0 → 4 |; **12-11 E6:** 12 repos, 7–23 issues each; per-repo continuous Top-1 14–62%; leave-one-repo-out effects stable. Letter filled. |
| R4-3c | Composition / difficulty | An | LORO + difficulty strata | Moderator table | ☐ | 0 → 4 | |
| R4-3d | Larger sample, more models, seeds | Ex | E6-A/B, E1, E2 | E6 results | ◐ | 0 → 3 | confirm250 frozen; 32B model available on nibi |
| R4-4 | Framework explanation + running example | T+code | M-EXAMPLE, trace script | Script-generated trace matches the figure | ✔ | 1 → 4 | Numbered listing (51f7eac); **12-05:** `experiments/revision/example_trace.py` runs the example through the controller with a scripted LLM and checks all 9 rows of Table 4 (all hold; unit test `test_revision_example_trace.py`); exports the trace and request/response JSON (`docs/JSS/revision/example/`); abridged round-5 request added as Listing 2 in the appendix; §3 sentence fixed ("Scripts … check both" was a broken sentence) |
| R4-5 | ExtractBehavior, Eq. 1 weights, symbols | T+An | M-MATH, E0g | Symbol checklist; E0g table | ✔ | 0 → 4 | ExtractBehavior defined before Alg. 1 (inputs, outputs, replace-not-accumulate, defect); h/h′, S_j, 𝟙[·] defined at first use (8b5a3e1). Eq. 1 weight rationale + E0g sensitivity pending E1 data; **12-05: E0g done on E2** (`docs/JSS/revision/e0/e0g_e0h.md`, `experiments/revision/rerank.py`): published-weight rerank reproduces 1200/1200 saved rankings; alternative weights flip Top-1 in 0–6 of 150 runs per cell (|diff| ≤ 2.7 pp); 0 conclusive dynamic predictions (no procedures registered → all blocked), so the execution weight 2 never applied — the Eq. 1 text must say so. Eq. 1 rationale + E0g sentence added to §3.5 (12-05); E0g table added to Threats (Table `tab:weights`, construct validity; 12-05 (3)) — remaining: final check once results are integrated |
| R4-6 | Related work taxonomy | T | M-REL | Grouped §8 + Table 12 | ● | 0 → 4 | §8 states per line what it provides / leaves open / what MORPH-FL adds; new §8.6 Positioning names 3 mechanisms claimed as new and the components that are integration only; Table 12 regrouped by line (ii)–(iv) with 6 memory rows |
| R4-m1 | Organization | T | M-ORG | Merged §2; overlap removed | ◐ | 0 → 4 | §2.1–2.3 merged into one "Background and Motivation" section with paragraph lead-ins (labels kept). Discussion/Threats overlap is removed when both are rewritten with the new results (M-THREATS) |
| R4-m2 | Visualizations | T+code | W6 figures | 5 generated figures | ● | 0 → 4 | **12-05:** `experiments/revision/figures.py` generates F1 (paired Top-1 difference to continuous, cluster CIs), F2 (Top-1 split hypothesis-backed vs fallback, pool share), F3 (median cumulative tokens by attempt, budget line) from run records, PDFs + SHA-256 in `docs/JSS/figures/figures.json`; palette validated (CVD/normal-vision pass; low-contrast slots carry labels + marker shapes); drafts from E2, regenerated from E6 for the paper. F4 (E3 effects) and F5 (E5 forks) after those runs; **12-05:** five v12 Results figures in the manuscript (`docs/JSS/scripts/figures_completed_study.py` → `figures/eval_f1…f5`: Top-k with cluster CIs, paired forest plot, per-issue rank matrix with empty-pool marks, reset/pool process, per-run cost distributions); the script reproduces Tables 6–9 and the saved intervals before drawing **12-06:** F4 (E3 factor effects, `rev_f4_factors_e3`) added + test. **12-07:** F5 (E5 forks) added + test; 5/5 figures exist (F1–F3 to be regenerated on E6).; **12-11:** F1–F3 regenerated on E6 (F1 now includes O*); six figures in total. Letter filled. |
| R4-m3 | Input/Output in the algorithm | T | M-ALG | PDF check | ✔ | 0 → 4 | Algorithm 1 shows Input:/Output: (PDF checked, 8b5a3e1) |
| R4-m4 | Captions | T | M-CAP | Caption checklist | ◐ | 0 → 4 | Self-contained captions for Fig. 1 (operations and information flow), Tables 1, 2, 3, 5, 9, 12. Results-table captions are rewritten when the tables are regenerated from E1–E7 |
| R4-m5 | Line-number notation | T | M-EXAMPLE | Numbered listing | ✔ | 0 → 4 | Listing 1 split per file with line numbers; text says "line 2 of config.py" and defines file:line notation (PDF p.3 checked) |
| R4-m6 | References | T | M-REF | Zero bib-check warnings | ◐ | 0 → 4 | a/b suffixes replaced by initials (C. Xu / W. Xu, B. Wang / Z. Wang, A. Z. H. Yang / J. Yang) via `labelauthor` field in the bst; 6 refs added (Arcuri & Briand, Vargha & Delaney, Bouthillier, HippoRAG, Schuirmann, Holm). Remaining: 8 `empty pages` warnings — 6 are ICLR/workshop (unpaginated); NeurIPS 2025 (swerebench, amem) and ICML 2026 (acon) pages to be verified by the author |
| R4-m7 | Concision | T | M-TIGHT | −10% words in §§3–7 | ☐ | 0 → 3 | |

Infrastructure and release rows:

| ID | Task | Acceptance test | Status | Notes |
|---|---|---|---|---|
| A1 | Recover the v12 frozen tree + raw traces from UFV; verify the protocol SHA; tag `jss-v12-frozen` | The SHA matches `3afba2e4…f076`; all 400 traces present | ✖→fallback | UFV host unreachable (no route; VPN?). Fallback: v12-equivalent runtime (jss-r1 with dedup off, verified by git diff) regenerates traces in E1; E0a/b/d/e/g/h run on E1 seed-1. Author may still supply the traces |
| A2 | Pre-registration (H1–H4, O\*, subject digest), tagged + timestamped | The tag exists before the first E6 job in the ledger | ✔ | **12-08: deposited, doi:10.5281/zenodo.24979167 (2026-12-08 15:31 UTC; PREREGISTRATION.md, selected_cell.json, confirm250.json, SHA256SUMS; MD5s match the tag). No E6 job in the ledger before this time.** **12-06: O\* = `cell_D0H0I0P0R0` filled by `select_cell` (4,800 runs, tie with D1H0I0P0R1/D1H0I0P1R0 broken by fewer components), committed and tagged `jss-prereg`; awaiting the author's timestamped deposit (Zenodo/OSF) — E6 not submitted.** Draft `docs/JSS/PREREGISTRATION.md` (subjects, digest, exclusions, O\* rule, tests, decision rules); O\* blank until E3; then tag `jss-prereg` + deposit. Blocks E6 |
| A3 | Zenodo deposit with DOI (source, configurations, scores, receipts, traces, manifests, scripts) | Clean-container `make reproduce-tables` passes | ☐ | |
| A4 | Data-availability, CRediT, competing interests and funding sections | Present in the PDF; no `\authoraction` remains | ☐ | main.tex:917-927 |
| HPC-0 | Four-cluster fleet tooling installed | `fleet.py doctor` passes the config check | ✔ | Sessions UP 2026-12-04 |
| HPC-1 | Sessions + probe + deploy + setup-env on all 4 clusters | `doctor` shows UP; `probe.json` saved | ◐ | probe ✔ (4/4); code snapshot `20261204-192824-747807b` deployed 4/4; pilot50 data on 4/4; setup-env ENV_OK 4/4; models on 4/4; **12-05:** narval smokes (e2, e5) ✔ on A100 → narval added to E3b/E5/E7 |
| W0 | Merge main, baseline | pytest green; .mjs audit reproduces 6 tables | ✔ | 23e0cdf, 851476e; audit fixed to ignore commented labels |
| W1 | jss-r1 runtime | dedup test; legacy corners byte-identical | ✔ | 4044b58 |
| W2 | Factor flags + 16 cells + padding | corner identity, cell schema, resolution V, exact padding | ✔ | truncation arm dropped (§13.2) |
| W3 | Instrumentation | fields present per request/row | ✔ | prefill/decode via first-token hook |
| W4 | E4 arms A1–A5 | per-arm request tests | ✔ | |
| W5 | Fork/replay (E5) | prefix digests, divergence detection, branch tests | ✔ | record/replay instead of pickle (§13.2) |
| W6 | analyze.py | known-answer stats tests | ● | `experiments/revision/analyze.py` + 8 tests (exact McNemar, Holm, Â12, cluster bootstrap, TOST, variance split, planted factorial effect, end-to-end report) — 7727903. GLMM deferred: statsmodels not installed; fixed-effect + cluster bootstrap used meanwhile; **12-05:** fixed `median_request_chars` (payload was counted twice via `_user`) and prefill share now a median of per-request shares (a few requests stalled 200–400 s on shared GPUs); +1 regression test, 155 pass |
| W7 | confirm250 selection | `test_revision_subjects.py` (3 tests) | ✔ | |
| W8 | Fleet specs | smoke on fir+narval | ◐ | e1,e2,e3,e4,e5,e7 written; e3b/e6 wait on E2 / O* |

---

## 10. Manuscript change checklist (main.tex)

| Code | Location (current lines) | Change | Done |
|---|---|---|---|
| M-ABS | 49 | Rewrite to the confirmed findings only; no ordering claim unless H2 holds; "source-valid proposals"; DeepSeek file-level non-comparability | ✔ 12-12 (253 words; no ordering claim) |
| M-CONTRIB | 65, 77-83, 730 | Study first; the instrument validated by E4; artifact with DOI | ✔ 12-12 (study first; MORPH-FL as instrument; artifact DOI still \authoraction) |
| M-TERM | throughout | "context policy"; "Top-1"; "withholds" vs "forgets"; "source-valid"; terminology table in §3.1 | ✔ (definitions inline in §1 and §4.1) |
| M-ORG | 87-130 | Merge §2.1–2.3 into Background and Motivation | ✔ |
| M-EXAMPLE | 93-127, 484-503 | Numbered listing; step-by-step trace figure; JSON request/response snippet | ✔ numbered listing; Table 4 checked by script (9/9 rows); Listing 2 (round-5 request) in the appendix (12-05) |
| M-ARCH | 277, 361 | Distinction from structured-memory agents; what the metamodel guarantees | ✔ |
| M-MATH | 391-395, 439-453, 580-586 | ExtractBehavior defined before Alg. 1; Eq. 1 rationale + E0g; h, h′, S_j and 𝟙 defined | ✔ (Eq. 1 rationale + E0g sentence 12-05) |
| M-ALG | 403-432 | Input/Output | ✔ 8b5a3e1 |
| M-RANK | 480 | Function tie rules; graph-control ordering | ✔ 8b5a3e1 |
| M-DESIGN | 508-590 | Two-phase design; factorial; E4/E5; power analysis; subjects for E6; seeds; r1 runtime; statistical plan | ✔ 12-12 spliced (§4, Fig. 3 design diagram, Tables 5–7) |
| M-RQ1…4 | 592-709 | New results; Table 7 fallback column; Table 9 denominator; RQ3 decomposition and phase times; figures | ✔ 12-12 (§5 RQ1–RQ5, Tables 8–13, Figs. 4–10) |
| M-DISC | 711-733 | Factor × outcome interpretation table; scoped implications; next steps updated | ✔ 12-12 |
| M-THREATS | 735-748 | Remove overlap with §6; update to the new design | ✔ 12-12 (§7.2 cross-refers to §6.2) |
| M-REL | 750-793 | 5-category taxonomy; Table 12 regrouped with memory lineage + HippoRAG | ● (E4 numbers to add) |
| M-CAP | all floats | Self-contained captions | ✔ 12-12 |
| M-REF | references.bib | Moreau; suffixes; completeness; add Arcuri & Briand 2014, Bouthillier et al. 2021, HippoRAG 2024 | ◐ (3 page ranges to verify) |
| M-DATA | 917-927 | Data availability, CRediT, interests, funding | ☐ needs author input (CRediT roles, funding, interests) and A3 DOI |
| M-TIGHT | all | Concision pass; word counts logged | ◐ 12-12 readability pass (semicolons 60→~10 in prose, colons trimmed, plain words); word count not logged |

Final pre-submission checks: compile with no undefined references; every number in the text is generated from the analysis outputs (script check against `generated/*.tex`); all `\authoraction` removed; the tracker shows every row at its target extent or a recorded justification.

---

## 11. Response-letter skeleton

Draft started: [`docs/JSS/RESPONSE_TO_REVIEWERS.md`](RESPONSE_TO_REVIEWERS.md) (text-only items answered; `[RESULT]` placeholders for experiment items). For every comment: a quote, then **Response** (agree / partly / respectfully disagree + reason), **Changes** (sections, tables, figures, with page numbers), and **New evidence** (E#, with key numbers). Open with a summary of the major changes: the two-phase design, the corrected runtime, the factorial decomposition, the forked reset experiment, the 250-issue pre-registered confirmation, the additional models and seeds, the artifact DOI, and the restructured related work.

---

## 12. Timeline and risks

| Week (from 2026-12-07) | Milestone |
|---|---|
| 1 | A1 (UFV data recovery), W0 merge, W1–W3 + tests, E0 offline analyses, HPC-1 |
| 2 | Smoke and full E1 + E2; W2/W4 tests; E3/E4 specs smoked |
| 3 | E3, E3b, E4 full; W5; analysis of the exploratory phase; freeze O\*; **A2 pre-registration** |
| 4–5 | E5, E6-A (+ E6-B, E7 if the allocation allows) |
| 6 | Analysis (W6), figures, manuscript rewrite (M-*), A3 deposit |
| 7 | Tightening, response letter, internal check against §9, resubmission |

| Risk | Mitigation |
|---|---|
| The UFV raw traces cannot be recovered | E1 seed-1 regeneration with full traces replaces E0 inputs; disclosed in the paper |
| Queue delays (nibi) | Weights favor fir and narval; nibi gets only a 5% share; specs are resumable |
| GPU nondeterminism breaks seed-1 regeneration | Report the agreement rate; treat seeds as samples; never mix regenerated and archived records in a single contrast |
| E3 selects O\* on the same 50 issues (selection bias) | O\* is confirmed only on the untouched 250 (E6); the pre-registration locks it |
| Confirmation does not support H2 | The paper keeps its negative and diagnostic contribution, with the ordering removed (wording rule §3) |
| The 32B compute budget is insufficient | Tier B is optional; R4-3d extent is then 3, with the limitation stated |
| The A4/A5 arms add implementation risk | Unit tests W4; implement A4 with simple BM25 recall, not a learned index |

---

## 13. Logs

### 13.1 Session log
| Date | Who | What was done | Next |
|---|---|---|---|
| 2026-12-04 | Claude (with author) | Read main.tex in full and the 4 reviews; mapped 46 reviewer items to themes T1–T10; inspected the code to establish facts (§1: defect mechanism, graph-control identity, function ranking, the factors bundled in observation-only); found that the pilot data is on `origin/main` and the raw traces are on UFV; installed the four-cluster fleet tooling (`ssh-session.sh`, `fleet.py`, `po_task.sbatch`, `clusters.json` with fir/narval preference, `FLEET.md`, `STATE.md`); `fleet.py doctor` passes the config check (sessions DOWN); wrote this plan. | Author: run `bash hpc/scripts/ssh-session.sh connect all`; confirm the Tier A/B scope and the model choice for E6-B; start A1 and W0. |
| 2026-12-04 (2) | Claude | **Code:** W0 merge + baseline (23e0cdf, 851476e); jss-r1 runtime with factor flags, E3 cells, E4 arms A1–A5, E3b padding, instrumentation, record/replay forks (4044b58); revision runner, conditions, subject lists, data prep (201b384, de2cc74); private evidence dir after security review (747807b); 146 unit tests pass. **Subjects:** confirm250 frozen (sha256 `ddec8e8b…`), disjoint from 742 touched IDs and from Lite/Verified. **Offline:** E0c and E0f done (`docs/JSS/revision/e0/`). **HPC:** sessions UP, probe 4/4, code snapshot `20261204-192824-747807b` and pilot50 data deployed 4/4, models symlinked on nibi, setup-env running; specs e1–e5, e7 written. **Blocked:** A1 (UFV unreachable) → fallback in §13.2. | Finish setup-env; download pinned models to fir/narval/rorqual; smoke E2 on fir+narval; then E1+E2 full; write analyze.py; non-result manuscript edits (M-TERM, M-REF, M-ALG, M-MATH, M-RANK, M-DATA, captions). |
| 2026-12-04 (3) | Claude | setup-env done on fir/narval/rorqual (nibi installing); models downloaded to fir, narval/rorqual in progress; six smoke runs queued on fir; W6 analysis + tests (7727903, 152 tests pass); manuscript: Input/Output, ExtractBehavior, symbol definitions, function tie rules, graph-control explanation, reference fixes (8b5a3e1). TinyTeX: `seqsplit` installed so main.tex builds locally (28 pp). | Check smokes → `efficiency` → full E1+E2 with weights; M-TERM, M-EXAMPLE, M-CAP, M-REL, M-ORG; author: CRediT/funding/interests, 3 page ranges, UFV traces if reachable via VPN. |
| 2026-12-04 (4) | Claude | Terminology pass (6747251); numbered listing + resets denominator (51f7eac); captions (c50a3c1); related-work taxonomy, positioning, metamodel vs structured memory (ea416c7); §2 merged (55033e2); literature scan logged (§13.5); design-section draft + power analysis (8257d6a); PREREGISTRATION draft; response-letter draft (95fe264). E2 smoke verified on fir; **E1 + E2 full submitted** (fir 78 tasks, rorqual 42); remaining smokes queued; confirm250 prep 93/250. | When E1/E2 finish: fetch, `analyze.py`, fill E0a/b/d/e and the DiD; set E3b padding; submit E3+E4 (+narval if its smoke passes), then E5, E7; freeze O\* and tag `jss-prereg`; E6. Author: CRediT/funding/interests, 3 bib page ranges, read the 7 papers in §13.5. |

| 2026-12-05 | Claude | **E2 complete** (1,200 runs) and analyzed → `docs/JSS/revision/e2/summary.md`. Corrected runtime, file Top-1 continuous / full adaptive / fixed reset / observation-only: Qwen 43.3 / 42.0 / 42.0 / 50.0; DeepSeek 37.3 / 42.7 / 40.0 / 42.7. DeepSeek still leaves the pool empty in 79–82% of rich-view runs (vs 9% observation-only). Exploratory, no p-values claimed. **e5-probe** verified forks on GPU. Found and fixed a double-count in `median_request_chars` that had doubled the first E3b padding; cancelled those two runs within minutes and resubmitted. narval smokes ✔. **Submitted:** E3b (2 × 30 tasks), E5 (150), E7 (100) on fir/narval/rorqual. confirm250 prepared (250/250, 1 pre-registered exclusion); deploying. | When E1 finishes: DiD (R1-C4), E0a/b/d/e, E0g/E0h. When E3 finishes: O\* → freeze pre-registration → author deposits → E6. |
| 2026-12-05 (2) | Claude | **E1 complete** (1,200 runs), fetched, analyzed with E2: DiD (R1-C4), E0a/b/d/e (`experiments/revision/traces.py` + 3 tests, `docs/JSS/revision/e0/e0_traces.md`), E0g/E0h (`rerank.py`). Eq. 1 rationale added to main.tex. confirm250 deployed 4/4 with digests. 161 tests pass. | E3 completion → O\* → freeze pre-registration; E4/E5/E7/E3b queued on priority. |
| 2026-12-05 (3) | Claude | Monitoring: no job running on any cluster (all queued on priority; E5/E7 held on fir/narval behind E3). Progress since (2): E4 fir 21/30, rorqual 21/21; E5 rorqual 25/30. E0g sensitivity table added to Threats (`tab:weights`); Eq. 1 now points to it; PDF builds (33 pp, 0 errors). R4-5 → ✔. |
| 2026-12-06 | Claude | Overnight: fir finished 36/40 moved E3 tasks, E3b 28/28 (fir share), E4 30/30; rorqual E4 21/21, E5 30/30, E7 19/20. narval started nothing in ~24 h (queue congested, priority comparable to the account's other projects). **Incident:** `fleet.py cancel --sites narval` ignored `--sites` and also cancelled fir's e3-move tasks 119, 121–123 (3 running, 1 pending); fixed `cmd_cancel` to filter by site. Resubmitted those 4 + narval's 124–149 on fir (`move2__e3__20261206-090153`, 30 tasks). E5/E7 holds on narval released (E3 no longer runs there); fir holds stay until move2 has started. E4 tasks 51–59 moved nibi → fir (`move__e4__20261206-090227`). Fetched E4, E5 (rorqual), E3b (fir). E4 preview on 1,275 runs (DeepSeek seed 3 pending): not reported until complete. |
| 2026-12-06 (2) | Claude | All moved E3 tasks have started on fir (move2: 15 done, 15 running; e3-move74 done); fir E5/E7 holds (8644005, 8644015) released automatically. |
| 2026-12-06 (3) | Claude | **E3 complete** (150/150 tasks; 4,800 runs, no duplicates). `select_cell --write` → **O\* = `cell_D0H0I0P0R0`** (MRR 0.6051; ties within 0.005: D1H0I0P0R1 0.6007, D1H0I0P1R0 0.6002 → fewest components). O\* ≠ observation-only (`stateless_summary`): same minimal view but continuous lifecycle with model memory, so H2a/H2b stay distinct. PREREGISTRATION.md §4 filled, status frozen; tag `jss-prereg`. E3 report in `docs/JSS/revision/e3/`. **Waiting on the author's deposit before any E6 job.** |
| 2026-12-06 (4) | Claude | E6 spec `hpc/experiments/e6.json` written (confirm250, 4 policies + O\*, 2 models × 3 seeds × 50 shards = 300 tasks, 7,500 runs); conditions resolve to O\* = cell_D0H0I0P0R0. **Not submitted, not smoked** — a smoke job would itself be an E6 job in the ledger before the deposit. |
| 2026-12-06 (5) | Claude | narval still idle (2 days): its E3b (20), E7 (35) and E5 (52) tasks moved to rorqual (`move__e3bqwen__20261206-164035`, `move__e3bdeep__…164042`, `move__e7__…164050`, `move__e5__…164058`). F4 (E3 factor effects) generated + test (168 tests pass). Response letter R1-C2 / R4-1 filled with E3 results. E6 still waiting on the deposit. |
| 2026-12-07 | Claude | **E4 complete** (fir move 9/9) and **E3b complete** (rorqual moves 20/20); E7 rorqual share 55/55 done; E5 rorqual 43+30 done, fir E5 running. `padding_contrast` added to analyze.py (+ test; 169 pass); reports `docs/JSS/revision/e4/`, `e3b/`. Letter filled for R1-C1, C2 (E3b), C3, R2-1, R2-4, R2-7. E6 still waiting on the deposit. |
| 2026-12-07 (2) | Claude | **E5 complete** (fir 68 + rorqual 82); fetched, analyzed; F5 + test (170 pass); letter R2-3, R3-M1, R3-M2, R2-2 filled. E7: 30/45 moved tasks done on rorqual. E6 still waiting on the deposit. |
| 2026-12-07 (3) | Claude | main.tex Internal Validity: new paragraph on what E3 (no single factor), E3b (length bounds the effect) and E5 (reset not causal at trigger) establish; PDF builds, 0 errors. E7: 34/45 moved tasks done on rorqual. E6 still waiting on the deposit. |
| 2026-12-07 (4) | Claude | **E7 complete** (rorqual 20 + 35 + 45 tasks; 2,400 runs); fetched, analyzed (`docs/JSS/revision/e7/`, new per-budget paired table + test; 171 tests pass). Letter R1-C6 filled; R1-C6 → ●. All experiments except E6 are done; E6 waits on the deposit. |
| 2026-12-08 | Claude | F6 (file Top-1 by budget, per policy and model, from E7) + test; 172 tests pass. Letter R1-C6 cites F6. No jobs running; E6 waits on the deposit. |
| 2026-12-08 (2) | Claude | E6 specs completed (not submitted): `hpc/experiments/e6_controls.json` (BM25/graph on confirm250, CPU, 50 tasks) and `e6b_qwen32b.json` (Tier B, 375 tasks of 2 issues, full 80 GB H100 on fir/rorqual/nibi, 128 GB RAM). Both build locally. Qwen2.5-Coder-32B weights staged at the pinned revision `381fc969` on fir (62 GB, receipt) and rorqual. confirm250 verified on all four clusters (250 cases/labels). E6 still waits on the deposit. |
| 2026-12-08 (3) | Author + Claude | **Pre-registration deposited**: doi:10.5281/zenodo.24979167 (open, 2026-12-08 15:31 UTC); Zenodo file checksums verified against tag `jss-prereg`. A2 → ✔. E6 unblocked: smoke e6 + e6_controls on fir and rorqual next. |
| 2026-12-08 (4) | Author + Claude | E6 smoke jobs submitted on fir and rorqual (e6 + e6_controls; first E6 job 15:32:39 UTC, after the deposit). **Tier B (32B) skipped** (§13.2); External Validity now states the 7B-only scope and the pre-registration deviation. |
| 2026-12-08 (5) | Claude | E6 smoke ✔ on fir and rorqual (fetched; every condition present and scored). **E6 full submitted**: 300 tasks (fir 150, rorqual 150) + controls 50 (fir). Expected completion 11–13 Dec. |
| 2026-12-11 | Claude | **E6 complete** (300/300 + 50/50; 7,470 runs on 249 issues after the pre-registered exclusion). Confirmatory analysis (`confirm.py`, known-answer tests): H1a/H1b equivalent, H2a/H2b/H3 supported for both models. F1–F3 regenerated (F1 + O*); 175 tests pass. Letter filled for R1-C2, R2-5, R2-6, R3-M3, R4-3b/3c, R4-m2. **All experiments done.** Next: manuscript rewrite (abstract, RQs, results, discussion). |
| 2026-12-12 | Claude | **Manuscript rewrite spliced into main.tex**: new abstract, intro (RQ1–RQ5, four contributions), §4 Study Design with TikZ two-phase overview (Fig. 3), §5 Results (E6 confirmatory first, then exploratory E1–E7), §6 Discussion, §7 Threats (Literature Search kept), §9 Conclusion, end matter (Data Availability, CRediT, interests, funding as \authoraction). Approach defect wording now says original vs corrected runtime. Readability pass. PDF 39 pp, 0 errors, no undefined refs. Letter: interval reverted to [−2.9, +3.3]; section/figure/table numbers updated to the new structure; R4-1, R4-m1, R4-m2, R4-m4 placeholders filled. |
| 2026-12-13 | Claude | **Second review round (internal pre-submission review) checked and addressed.** New `experiments/revision/audit.py` reads the stored E6/E2/E3/E3b audit logs (no new LLM runs) → `docs/JSS/revision/audit/`. Findings: (1) DeepSeek empty pools are mostly well-formed responses with empty hypothesis lists (560/641 continuous), not format failures; (2) 79–86% of Qwen first files rest on score-0 hypotheses (mostly blocked dynamic probes / execution predicates); a positive-score-only ranking gives 39–41% for every policy (≈BM25); (3) 378/380 DeepSeek adaptive resets fired with <2 live hypotheses (vacuous diversity condition); (4) re-proposed refuted hypotheses: 21 Qwen reset-policy runs, 1 Top-1 change when relinked; (5) full adaptive's extra time = run-order artifact (always first per issue; 28–31% slow calls); (6) O* and observation-only send byte-identical first requests in 1,494/1,494 pairs, divergence always starts at a response (GPU generation not bit-reproducible); (7) cluster sign-flip p (Holm): all H2/H3 hold except DeepSeek H2b p=0.064; (8) E3 two-factor interactions (Top-1 ≤ 2.2 pp; DeepSeek pool IP +12.2, HI −8.2); (9) E3b padding cut attempts (6.9→5.5 Qwen, 7.8→6.8 DeepSeek) but not files shown. main.tex: Agentless/AutoFL framing, 7B + static scope in abstract/intro, withheld-field wording, cross-ref fixes, §3.6/§3.7 edge cases, O* description, GPU nondeterminism, McNemar caveat + cluster p column in Table 7, GLMM details + O* odds ratios, DiD sign/comparator, timing explanation, RQ5 process paragraphs, new Table (process diagnostics), pools in Tables 16–17, BM25 Top-5, Fn denominator, §8.4/§8.6/App. C claims narrowed, conclusion cost/scope. PDF 41 pp (main text to p. 26), 0 undefined refs. | Author: confirm the −1 fallback rationale wording (§3.7) and whether the plateau rule on empty pools was intended (§3.6); decide on condensing to the 20-page target; optionally full-text check of the closest gap-analysis records. |
| 2026-12-13 (2) | Claude | **Third internal review (critical review, "major revision") addressed; paper re-centred on two findings** (selective view of retained state; accuracy can conceal an investigation that contributed little). New offline analyses, no new LLM runs: `experiments/revision/replay.py` (+ `tests/unit/test_revision_replay.py`, 3 tests) replays every E6 audit log step by step (reproduces the saved first file in 7,470/7,470 runs, first function in 7,061/7,140) → `docs/JSS/revision/replay/`: ranking rules (no assessment ≥ published; first-response ranking within ~1 pp of final), rank movement vs BM25 and pool recall, anytime Top-1 by requests/tokens/LLM seconds, function Top-1 by request, F8 `figures/rev_f8_anytime_e6.pdf`. `experiments/revision/triggers.py` → `docs/JSS/revision/triggers/` (E5 forks by trigger kind; misleading clue: rank-2 file is a patch file in 27/150 runs, Qwen followed it). main.tex: new title, abstract, intro (new RQ1–RQ5 order, two findings, contributions), condensed background, policy-difference wording fixed (four components; neither resets), margin justification + ±3/±2 sensitivity, replay method paragraph, Results reorganized (RQ1 accuracy, RQ2 investigation contribution + Table `tab:replay`, RQ3 explanation incl. first-request decomposition, RQ4 resets/triggers/clue/E4, RQ5 cost + equal-time F8 + architecture properties), Table 7 DeepSeek H2b footnote, Discussion rewritten (§6.1–6.5), restored pre-registration deviation (32B) and Conclusion Validity subsection, new Appendix `app:examples` (django-11592 win, sphinx-9464 loss), conclusion rewritten, highlights updated. Main text ends p. 29 (was 27; +2 pages allowed by the author). Concern-by-concern record: `docs/JSS/revision/review3/concerns.md`. | Author: decide whether to run the new experiments (direct LLM reranking baseline; selective view without observations / without scoring; informative length control) — needs HPC sessions; check title choice. |
| 2026-12-13 (3) | Claude | **E9 direct LLM reranking baseline prepared (author chose to run only this one of the four proposed experiments).** `experiments/revision/llm_rerank.py` (+ `tests/unit/test_revision_llm_rerank.py`, 4 tests), wired into `run.py` as `--experiment e9`: one request per issue with the report and the agent's 20-file pool (same BM25 + 2-hop construction, same 40-line `source_window` excerpts, added in pool order while the request fits 16,384 − 1,536 − 64 tokens; every pool path listed), JSON reply `{files, functions}`, model order then BM25; invalid reply falls back to BM25 (recorded). Same sampling and `case_seed` as E6. Spec `hpc/experiments/e9.json` (confirm250, qwen7b + deepseek7b, seeds 1–3, 5 shards = 30 tasks, 1h30). Exploratory, post hoc; not pre-registered. Smoke on fir submitted (job 10448338). | Full run on fir after smoke passes; then analysis vs E6 (Top-1 per model, paired with observation-only per issue/seed, cost) and an RQ2 paragraph. |
| 2026-12-13 (4) | Claude | **E9 complete on fir** (30/30 tasks, 1,494 runs after the exclusion). `experiments/revision/e9.py` → `docs/JSS/revision/e9/`. File Top-1: Qwen 66.1 (observation-only 53.0, continuous 43.4, BM25 39.4); DeepSeek 48.7 (observation-only 45.8, continuous 38.0). Paired E9 − observation-only: Qwen +13.1 pp [+5.4, +21.1], DeepSeek +2.9 [−2.5, +8.3]. Qwen gain: 58 runs from patch files at pool positions 5–20, 40 from positions 1–4. Function Top-1 favours the agent (Qwen 22.5 vs 15.4; DeepSeek 11.3 vs 0.4). DeepSeek fallback 122/747. Cost ~11–13k input tokens, 8–20 s per issue. | Author: decide how E9 enters the paper (it answers review concern C1 and changes the framing of the second finding). |
| 2026-12-13 (5) | Claude | **E9 written into main.tex as "E8"** (the paper numbers E1–E7; repo/spec name stays `e9`). Abstract (one sentence, 303 words), intro two-findings paragraph + contribution 2, Table `tab:experiments` (new row), method paragraph after the replay paragraph, RQ2 paragraph "A direct reranking baseline" (pool-position breakdown, function Top-1 caveat) + answer box, new appendix Table `tab:rerank`, Discussion §6.2 paragraph rewritten, implications bullet, Next Steps (reranker removed, file-then-function combination added), Internal Validity, Conclusion, highlight 5. To stay at +2 pages: Table `tab:closest` moved to Appendix D (gap analysis); DeepSeek empty-pool diagnosis and request-composition details moved to Appendix B with summary sentences in RQ2/RQ5. Main text still ends p. 29; 0 errors, 0 undefined refs. | Author: review the new framing of finding 2. |

### 13.2 Decision log
| Date | Decision | Rationale |
|---|---|---|
| 2026-12-04 | The corrected runtime is named **jss-r1** (not v13). | "v13" already names the five-family protocol on `main`. |
| 2026-12-04 | E3 uses a 2^(5−1) resolution-V design with R = −DHIP. | It includes both published corners and estimates all main effects and two-way interactions in 16 cells. |
| 2026-12-04 | Confirmation uses n = 250 untouched issues. | Power for an 8 pp paired difference under Holm correction (n ≈ 225) and ±5 pp equivalence (n ≈ 140). |
| 2026-12-04 | Cluster weights fir 0.4 / narval 0.35 / rorqual 0.2 / nibi 0.05. | The author reports that fir and narval are faster at present and nibi gives priority too late. |
| 2026-12-04 | **Amendment (before any result):** confirmation subjects are drawn from the full SWE-bench test split (pinned revision `e48e2bd1…`) minus every ID touched anywhere in `experiments/`, `docs/`, `artifacts/` (742 IDs, incl. all Lite/Verified). | Only 127 Lite/Verified issues are untouched, fewer than the 250 the power analysis needs. Selection uses IDs and repository names only (repository round-robin, salted hash). |
| 2026-12-04 | "v12-equivalent" = jss-r1 code with `ambiguity_dedup=False`. | `git diff e3de5ac^..HEAD` on the runtime shows only the dedup fix plus formatting/robustness changes that preserve behavior; corner-cell tests confirm byte-identical requests. Raw v12 traces are unreachable (A1), so E1 regenerates them; agreement with v12 is judged on outcomes (artifact paths in prompts differ). |
| 2026-12-04 | E3b uses padding only; the truncation arm is dropped; request length enters the E3 GLMM as a covariate. | Truncating the continuous view would change content, not only length; padding isolates length. |
| 2026-12-04 | E5 forks at the first trigger only, three arms (shadow, reset, continue); fork by record/replay with digest-verified prefixes rather than state pickling. | Replay is deterministic and testable; later triggers depend on branch history. Settings: default, misdirection (BM25 rank-2 clue), lowered thresholds for Qwen to obtain enough triggers. |
| 2026-12-04 | Qwen2.5-Coder-32B (rev `381fc969…`) is the candidate E6-B model; already on nibi. | Larger model from the same family; avoids a new download on nibi. |
| 2026-12-06 | O\* is used exactly as selected, although it coincides with the observation-only *view* corner of E3. | The rule was fixed in advance; it differs from `stateless_summary` in lifecycle and memory, so H2b is a distinct contrast. |
| 2026-12-07 | E3b is read as bounding, not isolating, the length effect. | The padding is a repeated inert line, not informative content of equal length. |
| 2026-12-08 | **E6 Tier B (Qwen2.5-Coder-32B) is not run** (author decision). | It would roughly double E6 compute (1–2 more weeks). The pre-registration lists the 32B model but no hypothesis depends on it (tests are per model), so H1–H4 on the two 7B models are unaffected. Reported as a deviation from the pre-registration and as an external-validity limitation (main.tex, External Validity). |
| 2026-12-11 | Under PREREGISTRATION §6, the abstract states the observation-only improvement with its scope, but no ordering of *what is shown* over *when to reset*. | H2 holds for both models, but the third rule also requires E3 to attribute the effect to request content; E3 finds no single responsible factor and E3b shows that length can explain much of it. |
| 2026-12-11 | The confirmatory analysis is `experiments/revision/confirm.py`, which only composes the statistical functions of analyze.py that are unchanged since `jss-prereg`; the pre-registered exclusion moved into the shared loader. The GLMM robustness check was not fitted (no GLMM package); no decision depends on it. | §7 names analyze.py at the frozen commit; the functions are byte-identical, and the composition is tested on planted data before it was run on E6. |

| 2026-12-05 | E3b padding = median continuous minus median observation-only request characters (system + earlier dialogue + user message) in E2, per model: **Qwen 6,985, DeepSeek 2,832**. | Medians from E2 (Qwen 19,848.5 vs 12,863.5; DeepSeek 14,452 vs 11,620). A first submission used doubled values (13,448 / 5,569) because the payload components were summed together with the whole user message; cancelled (runs `…081308`, `…081324`) and resubmitted (`…081541`, `…081602`). Rows carry `pad_chars` in their key, so the cancelled runs cannot mix in. |
| 2026-12-05 | Prefill share is reported as the median of per-request shares. | 4 of ~2,000 DeepSeek requests on rorqual took 190–410 s of prefill (shared-GPU stalls), which made the pooled ratio 0.23 instead of ≈0.05. |
| 2026-12-05 | narval joins E3b/E5/E7 (weights fir 0.45, narval 0.35, rorqual 0.2); nibi only for the E3/E4 share already queued and the 32B tier. | narval smokes passed on A100; per the author's preference. |
| 2026-12-05 | `sympy__sympy-18667` excluded from confirm250 (n = 249). | Pre-registered rule: the patch yields no file target in the pre-fix source. Decided from data preparation only, before any confirmatory run. |
| 2026-12-05 | Note on E5 Qwen continue arms: they reproduce the shadow run token for token. | At temperature 0.2 Qwen is near-deterministic, so the reseed at the fork changes nothing; the continue arm is still the correct no-reset comparator. DeepSeek branches drift slightly. |
| 2026-12-05 | E3b on fir runs from code snapshot `20261205-081435-4c3a212`, narval/rorqual from `20261204-192824-747807b`. | The confirm250 deploy created a new snapshot between the two E3b submissions. `git diff 747807b 4c3a212` over `src/`, `run.py`, `conditions.py` is empty, so both snapshots run identical code. |
| 2026-12-05 | E3 tasks still queued on rorqual (84–126) and nibi (127–149) moved to fir/narval. | E3 is the critical path to the pre-registration; the author reports nibi gives priority too late. Rows are keyed per run, so the partial rorqual output and the moved tasks combine without duplicates. |
| 2026-12-05 | `experiments/revision/select_cell.py` applies the pre-registered O\* rule mechanically and refuses to select until all 16 cells × 2 models × 3 seeds × 50 issues are present. | Keeps the selection free of judgment; a partial preview was printed while testing the script, which cannot change the outcome because the rule was fixed in advance. |
| 2026-12-05 | E5 and E7 arrays on fir (8644005, 8644015) and narval (11558756, 11558763) put on user hold until every moved E3 task has started; released automatically then. | Slurm starts a user's jobs oldest first, so E5/E7 (submitted earlier) would have taken the slots before E3, the critical path to the pre-registration; `scontrol top` is not permitted for users. Other projects' jobs on the same account (am2m, floc) were not touched. |
| 2026-12-13 | **Correction to the 2026-12-06 (3) note:** O\* and observation-only send identical requests (factorial corner = legacy compact view, unit-tested; byte-identical first requests in all 1,494 E6 pairs). Their outcome differences are run-to-run variation from non-bit-reproducible GPU generation. The paper now calls O\* an independent replication of observation-only. | Audit-log check (`audit.py`, `e6_obsonly_ostar_identity.csv`). |

### 13.3 Rebuttals and dropped items
| ID | Reason | Date |
|---|---|---|
| A1 (raw traces) | Not dropped, replaced: UFV cluster unreachable from here; E1 regenerates traces with the v12-equivalent runtime. Reopen if the author retrieves the archive. | 2026-12-04 |
| W2 truncation arm | Dropped in favour of padding + length covariate (§13.2). | 2026-12-04 |

### 13.4 Run ledger (summary; the full record is `hpc/ledger/jobs.jsonl`)
| Run tag | Experiment | Sites | Tasks | Submitted | State | Fetched | Notes |
|---|---|---|---|---|---|---|---|
| local-e0 | E0c, E0f | local | — | 2026-12-04 | done | n/a | `python -m experiments.revision.offline all` |
| models | download | fir, narval, rorqual | qwen7b, deepseek7b | 2026-12-04 | fir ✔; narval, rorqual running | — | pinned revisions, `receipt.json` per model |
| e2-smoke__e2__20261204-195417 | E2 smoke | fir | 2 | 2026-12-04 | ✔ COMPLETED | ✔ | All W3 fields present (component tokens, prefill/decode, phases, runtime tag). Qwen ≈14 s/request decode on H100 MIG 3g.40gb. DeepSeek rich views stop at request 1 only because the smoke budget (6,000) < first request (5,664 tok) + reply; not an issue at 32,000 |
| e1/e3/e4/e5/e7-smoke | smoke | fir | 2 each | 2026-12-04 | ✔ COMPLETED | ✔ | No tracebacks. E1 rows tagged v12-equivalent; E3 all 16 cells × 2 models; E4 all 5 arms × 2 models; E7 24 rows. E5 smoke had no trigger (6k/3 rounds too short) → fork checked by e5-probe |
| **e3-full__e3__20261204-202402** | **E3** | fir 75, rorqual 52, nibi 23 | 150 (4,800 runs) | 2026-12-04 | fir 74/75 ✔, rorqual 9/52 ✔ (tasks 75–83); rest cancelled 12-05 and moved (rows below) | fir ✔, rorqual ✔ (partial) | `--allow-unsmoked` for rorqual/nibi: same code + same GPU type as fir smoke |
| **e4-full__e4__20261204-202430** | **E4** | fir 30, rorqual 21, nibi 9 | 60 (1,500 runs) | 2026-12-04 | running (12-05: fir 13/30; rorqual, nibi queued) | — | as E3 |
| e5-probe__e5probe__20261204-202346 | E5 fork check | fir | 2 (smoke issue, 64k, 32 attempts) | 2026-12-04 | ✔ COMPLETED (8–11 min/issue) | ✔ | Both models: shadow + reset + continue in every setting; replayed 4–5 steps with matching digests; each reset arm reset once |
| e2/e5-smoke | smoke | narval | 2 each | 2026-12-04 | ✔ COMPLETED | ✔ | No tracebacks on A100; same smoke-budget pattern as fir |
| e2-smoke__e2__20261204-200031 | smoke | rorqual | 2 | 2026-12-04 | ✔ COMPLETED | — | |
| **e2-full__e2__20261204-200757** | **E2** | fir 39, rorqual 21 | 60 (50 issues × 2 models × 3 seeds × 4 policies = 1,200 runs) | 2026-12-04 | ✔ COMPLETED 60/60 | ✔ 12-05 | 1,200 rows, no tracebacks; analysis in `docs/JSS/revision/e2/` |
| **e1-full__e1__20261204-200806** | **E1** | fir 39, rorqual 21 | 60 (1,200 runs) | 2026-12-04 | ✔ COMPLETED 60/60 | ✔ 12-05 | `--allow-unsmoked`: identical code path to E2 except `ambiguity_dedup=False` (unit-tested) |
| prep-confirm250 | data prep | local | 250 issues | 2026-12-04 | ✔ 250/250 (12-05) | — | 1 pre-registered exclusion (§13.2); deployed to `$WORK/data/confirm250` on 4/4 clusters (12-05); sha256 of cases/labels/manifest and 750 archives verified on each |
| ~~e3b_*-full …081308 / …081324~~ | E3b | fir, narval, rorqual | 2 × 30 | 2026-12-05 | **cancelled** | — | padding doubled by an analysis bug (§13.2) |
| **e3b_qwen7b-full__e3bqwen__20261205-081541** | **E3b Qwen** | fir 14, narval 10, rorqual 6 | 30 (150 runs) | 2026-12-05 | submitted | — | `--pad-chars 6985`; `--allow-unsmoked` (padding unit-tested; runtime code identical to the smoked snapshot) |
| **e3b_deepseek7b-full__e3bdeep__20261205-081602** | **E3b DeepSeek** | fir 14, narval 10, rorqual 6 | 30 (150 runs) | 2026-12-05 | submitted | — | `--pad-chars 2832` |
| **e5-full__e5__20261205-081339** | **E5** | fir 68, narval 52, rorqual 30 | 150 (50 issues × 2 models × 3 seeds; 2–3 settings × 3 arms) | 2026-12-05 | submitted | — | 64k budget, 32 attempts |
| **e7-full__e7__20261205-081356** | **E7** | fir 45, narval 35, rorqual 20 | 100 (50 × 2 models × 2 seeds × 4 policies × 3 budgets = 2,400 runs) | 2026-12-05 | ✔ complete (rorqual 20 + moves) | — | |
| **e3-move__e3__20261205-163015** | **E3 (moved tasks 84–149)** | fir 40, narval 26 | 66 | 2026-12-05 | done (36) / 4 cancelled by bug, 26 moved | — | rorqual/nibi still queued on priority after ~20 h while fir finished 74/75; same spec, same task ids (`--only`), so the matrix entries are unchanged |
| e3-move74__e3__20261205-163202 | E3 task 74 | fir | 1 | 2026-12-05 | done | — | fir task 74 ended CANCELLED while pending on the array task limit; rerun |
| move2__e3__20261206-090153 | E3 tasks 119, 121–149 | fir | 30 | 2026-12-06 | done (30/30) | — | 119/121–123 cancelled by the `cmd_cancel` site bug; 124–149 moved from narval (nothing started there in ~24 h) |
| move__e4__20261206-090227 | E4 tasks 51–59 | fir | 9 | 2026-12-06 | done (9/9) | — | moved from nibi (queued ~36 h) |
| move2__e7__20261207-014522 | E7 tasks 0–44 | rorqual | 45 | 2026-12-07 | ✔ 45/45 | — | moved from fir (never started; rorqual finished its 55 E7 tasks within a day) |
| move__e7__20261206-164050 | E7 narval share | rorqual | 35 | 2026-12-06 | ✔ 35/35 | — | moved from narval (idle 2+ days) |
| e6-smoke__e6 (fir 083236, rorqual 083248) + e6-smoke__e6_controls | E6 smoke | fir, rorqual | 2 + 2 + 1 + 1 | 2026-12-08 | ✔ all conditions incl. O* and BM25/graph present and scored | — | first E6 job 15:32:39 UTC, after the deposit (15:31:32 UTC) |
| **e6-full__e6__20261208-085147** | **E6 Tier A** | fir 0–149 (9223742), rorqual 150–299 (28829673) | 300 (250 issues × 2 models × 3 seeds × 5 conditions = 7,500 runs) | 2026-12-08 | ✔ 300/300 (2026-12-11 03:00) | — | code d3a45b9 |
| e6-full__e6_controls__20261208-085158 | E6 controls | fir (9223794) | 50 (BM25, graph; 500 runs) | 2026-12-08 | ✔ 50/50 | — | CPU only |

### 13.5 Literature scan log (R1-C3: "has anyone contrasted reset timing with retained content under one implementation?")
| Date | Source / query | Result |
|---|---|---|
| 2026-12-04 | The 60+ works cited in main.tex (§8) | None varies reset timing and retained content within one implementation; closest are Complexity Trap (masking vs summarization, fixed timing) and discovery forgetting (restart vs continue). §8.6 restricts the claim to cited works. A systematic search (Scholar/arXiv 2023–2026: "context reset" agent, "memory management" ablation agent, "observation masking") is still to do before the claim is widened. |
| 2026-12-04 | Web search (extended): "context reset timing vs retained memory ablation agent"; "context management ablation observations reasoning SWE-bench 2026" | No paper found that varies reset timing and retained content in one implementation. **To read and probably cite in §8.4/§8.6 (abstract-level only so far; verify before citing):** SWE-AGILE arXiv 2604.11716 (discarding prior reasoning beats keeping it on SWE-bench Verified — supports the withholding result); "Context Has a Price" arXiv 2611.22238 (removing observations from coding-agent context, 20k runs); ContextWeaver arXiv 2604.23069 (dependency-selected observations vs full history/summarization, SWE-Bench Pro); harness-design paper arXiv 2610.26632 (recoverable elided content added no accuracy — relevant to A4 evict+recall); AgentRewind arXiv 2608.14380 (rewind + rewind memory ablation); RevengeBench arXiv 2606.26094 (persistent vs cleared history across rounds); Less Context, Better Agents arXiv 2606.10209 (recency window beats full context). |
