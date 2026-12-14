# Third internal review (2026-12-13): concerns and actions

Source: critical pre-submission review ("major revision"). All new evidence comes from stored
run records (no new LLM runs). Section names refer to docs/JSS/main.tex after this revision.

| # | Concern | Action | Where | Status |
|---|---|---|---|---|
| Framing | Centre the paper on (1) retain internally, show selectively and (2) accuracy can conceal an investigation that contributed little | Title, abstract, intro findings paragraph, contributions, RQ order, Discussion §6.1–6.2, Conclusion rewritten around the two findings | front matter, §1, §6, §9 | Done |
| C1 | Does the evidence machinery contribute? Could simple LLM reranking match it? | Offline replays of all 7,470 E6 runs: no-assessment ranking (≥ published), positive-only (≈ BM25), first-response ranking (within ~1 pp of final), rank movement. Discussed as evidence that a simpler reranker could match file Top-1; stated as offline proxies, not a baseline | RQ2, Table `tab:replay`, §6.2, Threats; E8 direct reranker (RQ2, Table `tab:rerank`) | Yes for the reranker (E8: one request beats every Qwen policy at file level, matches DeepSeek; agent wins at function level). Ablations without observations/scoring remain in §6.5 |
| C2 | Why does observation-only help? Length vs content vs attempts | First-request decomposition (≈2/5 Qwen, ≈2/3 DeepSeek of the gap at request 1, where only interpretive fields and length differ); advantage at equal requests (8.8/6.6 pp at 5) and equal LLM time; reviewer's corrected wording replaces "ruled out" | RQ3, §6.3 | Partly (informative length control needs new runs) |
| C3 | Title overclaims | New title: "What Should a Debugging Agent See? Context Policies and Hidden Investigation Failures in LLM-Based Fault Localization" | title | Done (author to confirm) |
| C4 | Cost: compare at equal time/calls/tokens | Anytime Top-1 by requests, tokens and LLM seconds; Figure F8; observation-only leads at every limit (CIs exclude 0 from 30 s) | RQ5, Fig. `fig:f8` | Done (offline prefixes) |
| C5 | Reset trigger categories; misleading clue | E5 forks by trigger kind (Qwen 261/311 repetition; DeepSeek 226/272 empty pool; 7/307 discordant under repetition); clue file was a patch file in 27/150 runs, Qwen followed it (first in 44 vs 29) | RQ4 | Done |
| C6 | Is the MDE architecture necessary? | Verified properties: one controller; 0 of 21,867 selective requests contained hypotheses/dialogue/behavior; I4 held at 2,367 resets; replay reproduces 7,470/7,470 runs | RQ5 | Done |
| 4.2A | Cluster-aware results prominence | Answer box RQ1 and abstract-level claims cite the cluster test outcome | RQ1 | Done |
| 4.2B | Justify ±5 pp; sensitivity ±3/±2 | Justification (smaller than powered 8 pp; seed spread up to 4.8 pp) and sensitivity (±3: only DeepSeek equivalent; ±2: only DeepSeek full adaptive) | §4.6, RQ1, Conclusion validity | Done |
| 4.2C | O* is a replication | Called a separately configured replication in intro and RQ1 | §1, RQ1 | Done |
| 4.2C | Table 7 DeepSeek H2b label | Footnote: supported by pre-registered test, not cluster-significant | Table `tab:confirm` | Done |
| 4.2D | Hidden pre-registration deviation and commented Conclusion Validity | Restored (32B model deviation; Conclusion Validity and Reproducibility subsection, now listing post-freeze analyses) | §7 | Done |
| 4.2E | Factorial described as one-at-a-time; reset listed as a difference | Four request components; neither policy resets; fractional factorial varies them together | §4.2, §4.3 | Done |
| 5.1 | Main-findings summary | Tables 6–8 and answer boxes lead each RQ | §5 | Done (no extra table added, to stay within +2 pages) |
| 5.2 | Top-1 vs Top-5; candidate recall; rank movement | Pool recall (221/249 in pool; 174 among first four; 98 BM25 first), promotions/displacements per policy, Top-5 vs Top-1 contrast | RQ1, RQ2, Table `tab:replay` | Done |
| 5.3 | RQ5 buried | Old RQ5 is now RQ2 | §5.2 | Done |
| 7 | Real running example | Appendix `app:examples`: django-11592 (withholding helped) with side-by-side table, sphinx-9464 (withholding hurt) | Appendix | Done |
| 6 | Background too long | Background condensed (citations kept) | §2 | Done |
| 10.12 | Larger model | Not run (author decision 2026-12-08); disclosed as deviation | §7 | Open |
| — | Author placeholders (DOI, funding, CRediT, interests, AI-rating check) | Unchanged | end matter | Author |

## Proposed new experiments (not run; need HPC sessions)

1. Direct LLM reranking baseline on confirm250: one request with the report and excerpts of the
   20-file pool (or the BM25 top-k that fit the 16k window), asking for a ranked file list; 2 models x 3 seeds.
   **Status: run as E9 (results in `docs/JSS/revision/e9/summary.md`; in main.tex as E8: RQ2, Table `tab:rerank`, §6.2, Threats, abstract, intro, conclusion)** (`experiments/revision/llm_rerank.py`, `hpc/experiments/e9.json`, fir).
2. Observation-only without recorded observations in requests, and observation-only without
   assessment-based scoring. The existing `no_probes` configuration (`probes=False`) removes both together.
3. Length control with informative content (extra source context) at a fixed number of attempts.

Scripts: `experiments/revision/replay.py`, `experiments/revision/triggers.py`;
outputs: `docs/JSS/revision/replay/`, `docs/JSS/revision/triggers/`.
