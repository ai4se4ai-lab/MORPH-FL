# Response to the reviewers — JSS manuscript "Does Forgetting Help? Studying Context Reset Policies in LLM Fault Localization"

**DRAFT.** Responses to text-only comments are final drafts. Responses that depend on new
experiments carry `[RESULT: …]` placeholders filled from `docs/JSS/revision/*/summary.md`.
Status per item is tracked in `docs/JSS/REVISION_PLAN.md` §9. Page numbers are filled at the end.

## Summary of the main changes
1. **Two-phase design.** Exploration on the original 50 issues, then a pre-registered
   confirmation on 250 issues that played no role in any earlier run or inspection
   (`PREREGISTRATION.md`, tagged before the first confirmatory job).
2. **Corrected runtime.** The ambiguity defect is fixed; every policy is rerun on both runtimes
   with three seeds, and the defect's contribution is estimated as a difference in differences.
3. **Factorial decomposition** of the observation-only view (16-configuration resolution-V
   fraction over dialogue, hypotheses, interpretive fields, provenance and reset) plus a
   request-length control.
4. **Retention architectures.** Coupled lifecycle, transcript-only, observation deletion,
   MemGPT-style evict-and-recall and summarizing reset.
5. **Forked counterfactuals** at the first reset trigger, which give a paired effect of resetting
   conditional on stagnation.
6. **More issues and seeds.** Seeds 1–3 throughout and 250 new confirmation issues; larger models are stated as a limitation.
7. **Writing.** One terminology (context policy, Top-1, source-valid proposals, forget vs
   withhold); ExtractBehavior and all symbols defined before use; numbered running example;
   self-contained captions; related work organized into five lines with a positioning section;
   reference fixes.

---

## Reviewer 1

**C1 — contributions inconsistent; architecture unsupported.**
*Response:* Agree. The contribution statements now present the study first and the framework
as the instrument that makes it possible. The architectural claim is tested by E4 arms A1
(coupled lifecycle) and A2 (transcript only). *New evidence:* (E4: 50 issues × 2 models × 3 seeds, 1,500 runs per model across the five arms; exploratory; paired by issue and seed against full adaptive from E2; arm minus full adaptive, file Top-1, 95% repository-cluster interval; no difference survives Holm correction, smallest adjusted p = 0.19; `docs/JSS/revision/e4/`). A1 (coupled lifecycle): Qwen +3.3 pp [0.0, 6.7], DeepSeek −2.7 pp [−6.2, 0.6]. A2 (transcript only, no projected models): Qwen +4.7 pp [−0.7, 10.1], DeepSeek 0.0 pp [−12.0, 10.5]. Neither arm is worse than the full architecture by a margin the data can detect, so we do not claim that the projected models improve localization; we present them as the instrument that makes the policies comparable. One difference is large: DeepSeek ends with a nonempty hypothesis pool in 88% of transcript-only runs against 19% under full adaptive, so the richer projected request suppresses DeepSeek's proposals without changing Top-1.

**C2 — the causal claim is not identifiable.**
*Response:* Agree. We removed the claim that what is shown matters more than when to reset. The
revised design decomposes the observation-only view factorially (§4.3), controls request length
(E3b) and confirms the selected configuration on independent issues under pre-registered
hypotheses. An ordering appears only if H2 holds and E3 attributes the effect to request content.
*New evidence:* E3 (16 cells of a resolution-V 2^(5−1) design; 50 issues × 2 models × 3 seeds,
4,800 runs; exploratory) estimates each component of the request separately (Figure 7,
`docs/JSS/revision/e3/`). No single component has a Top-1 effect whose 95% repository-cluster
interval excludes zero. The largest is showing the LLM's interpretation of the report (Qwen
−4.7 pp [−10.3, 0.5]; DeepSeek −1.5 pp [−5.7, 2.0]); dialogue, provenance and adaptive reset
each change Top-1 by less than 1 pp. For DeepSeek the request content does change what the
investigation produces: showing the interpretation, the hypotheses or detailed provenance lowers
the share of runs that end with a nonempty hypothesis pool by 38, 21 and 13 pp, so its ranking
falls back on retrieval more often without a measurable Top-1 change. The configuration
selected by the pre-registered rule, O\* = `cell_D0H0I0P0R0` (no component shown, no reset),
was frozen before any confirmatory run. E3b pads the observation-only request to the median length of the continuous-context request (+6,985 characters for Qwen, +2,832 for DeepSeek) with a repeated line labeled as carrying no information, and keeps everything else fixed. Padding lowers observation-only Top-1 from 50.0% to 46.0% for Qwen (−4.0 pp [−12.7, 5.2]) and from 42.7% to 34.7% for DeepSeek (−8.0 pp [−17.6, 1.3]; exact McNemar 7 vs 19, p = 0.029). This is about as large as the observation-only advantage over continuous context in E2 (+6.7 and +5.3 pp), so request length alone can account for much of that advantage; the paper therefore attributes the effect to shorter requests at least as much as to the withheld content. Repetitive filler is not equivalent to informative content, so E3b bounds rather than isolates the length effect (stated in Threats). The pre-registered confirmation (E6; doi:10.5281/zenodo.24979167, deposited before the first confirmatory job) ran on 249 issues that played no role in development (one issue excluded by the pre-registered rule), from 12 repositories, with three seeds (7,470 runs). It supports every pre-registered hypothesis for both models. Observation-only raises file Top-1 over continuous context by 9.6 pp for Qwen (53.0% vs 43.4%; 118 vs 46 discordant pairs; 95% cluster interval [5.4, 13.9]; Holm-adjusted p < 0.001) and by 7.8 pp for DeepSeek (45.8% vs 38.0%; 108 vs 50; [2.2, 13.5]; p < 0.001). O\* (E3's minimal view without the stateless lifecycle) does likewise: +8.7 pp [5.2, 12.6] and +6.6 pp [0.1, 11.7]. Full adaptive and fixed reset are equivalent to continuous context within ±5 pp for both models (all 90% intervals within [−2.9, +3.3] pp). Observation-only also ends with a nonempty hypothesis pool more often (DeepSeek 79.5% vs 14.2%; Qwen 98.4% vs 91.7%). Following the pre-registered decision rule, the paper states the improvement with its scope, but it does not claim that *what is shown* matters more than *when to reset*: E3 does not attribute the effect to one request component, and E3b shows that request length can account for much of it.

**C3 — memory lineage and evict-recallable configuration.**
*Response:* Agree. §8.4 now continues the lineage to HippoRAG, A-Mem and Generative Agents;
Table 15 (formerly Table 12) is grouped by line of work and includes six memory/context-management rows; §8.7 states
that none of the cited works varies reset timing and retained content in one implementation. We
evaluate the interior point the reviewer describes as arm A4 (last two turns visible, evicted
turns recalled by BM25 into a bounded field), plus a summarizing reset (A5).
*New evidence:* E4 (as C1). A4 (evict + recall): Qwen +0.7 pp [−4.9, 3.5], DeepSeek −5.3 pp [−10.0, −0.7], unadjusted McNemar 2 vs 10 discordant runs, Holm-adjusted p = 0.19. A5 (summarizing reset): Qwen +1.3 pp [−3.2, 5.6], DeepSeek −3.3 pp [−9.6, 2.2]. The interior point does not improve on full adaptive for either model; for DeepSeek it is the weakest arm.

**C4 — ambiguity defect is asymmetric.**
*Response:* Agree. The corrected runtime removes duplicates; all policies were rerun on both
runtimes with three seeds. *New evidence (exploratory phase, 50 issues × 3 seeds):* the defect put 1.8–2.2 duplicate ambiguities into every DeepSeek rich-view request (0.3–0.4 for Qwen) and none into observation-only requests, which do not show the behavior model, so it was indeed asymmetric. Removing it changed the gap between full adaptive and observation-only by −1.3 points for Qwen (95% repository-cluster interval −6.7 to 4.8) and +4.7 points for DeepSeek (−1.3 to 10.2). On the corrected runtime, Qwen's observation-only view still leads continuous context by 6.7 points (8.7 before the fix); for DeepSeek the gap between full adaptive and observation-only closes (from −4.7 to 0.0 points). We report this in §5 and test the observation-only advantage only in the pre-registered confirmation.

**C5 — DeepSeek null is an empty-pool artifact.**
*Response:* Agree. The abstract and RQ1 answer now say that for DeepSeek the policies could not be
compared at file level because most investigations left nothing to rank, and report the share of
Top-1 hits that come from the retrieval fallback. *New evidence:* in DeepSeek's rich-view runs a retrieval-only file is ranked first in 79–85% of runs, and 31–35% of runs reach Top-1 only through the retrieval fallback, against 5–9% through a hypothesis; with the observation-only view, 39–41% of runs reach a hypothesis-backed Top-1. The revised tables report hypothesis-backed Top-1 for every policy.

**C6 — RQ3 measures the ceiling.**
*Response:* Agree. We now log per-request component tokens and prefill/decode times, report where
the budget binds, and repeat the comparison at 16k, 48k and 64k tokens (E7).
*New evidence:* runs make 5–8 attempts of 3.5–4.8k input tokens each, and 87–100% stop because the next request no longer fits the budget; source excerpts are the largest component (33–69% of request tokens), followed by observations or the behavior model. Repeating the four policies at 16k, 48k and 64k tokens (E7; 2,400 runs, two seeds) shows that the budget still binds at every level: 72–100% of runs stop on it even at 64k, because longer budgets buy more attempts rather than ending investigations. Accuracy barely moves with budget: full adaptive reaches file Top-1 of 39/41/42% (Qwen) and 40/38/42% (DeepSeek) at 16k/48k/64k. The policy ordering is the same at every budget (new Figure F6). For Qwen the observation-only view leads full adaptive by 9, 8 and 11 points (Holm-adjusted p = 0.067, 0.17 and 0.038), while the other comparators stay within 6 points; for DeepSeek no policy differs from full adaptive by more than 5 points at any budget. More budget does change the process: Qwen's full adaptive runs reset in 0%, 51% and 64% of runs, and DeepSeek's hypothesis pools are available at the end in 10%, 28% and 30% of runs. We therefore rewrote the RQ3 answer: the 32k comparison reflects the policies rather than the ceiling, but no tested budget lets the investigations finish on their own.

**C7 — "grounded" used in two senses.**
*Response:* Agree. "Grounded hypotheses" is replaced by "source-valid proposals" in the abstract,
introduction, RQ4 answer and conclusion, with a definition at first use (a hypothesis whose cited
file and line exist in the shown source; not necessarily a correct explanation).

**C8 — the ordering is not licensed by one seed.**
*Response:* Agree. Every configuration now runs with seeds 1–3; we report the share of outcome
variance within issues across seeds and test the ordering only in the pre-registered phase.
*New evidence:* across three seeds, the Top-1 rate of a single policy varies by up to 8 points (Qwen continuous context: 40, 48, 42%), and 5–10 of the 50 issues change outcome between seeds. One seed could therefore not support an ordering of policies a few points apart.

**C9 (i) — what is deposited and where.** `[A3: DOI and contents list]`.

**C9 (ii) — with and without the 132 reused predictions.**
*Response:* Agree. The 132 reused records are 33 issues × 4 policies. On the original data, the
observation-only gap is −11.8 pp on the 17 fresh issues and −6.1 pp on the 33 reused issues, and
the three reset/continuous policies hit identical issues in both subsets
(`docs/JSS/revision/e0/e0c_reuse.md`). All 132 are regenerated fresh in E1.

**C9 (iii) — data availability statement.** `[A4: needs author input]`.

**m1 — BM25 and Graph rows identical.**
*Response:* The graph control puts the two-hop neighborhood of the five BM25 seeds first, in BM25
order, and the seeds are BM25 ranks 1–5, so the two controls agree on the first five positions by
construction. On the 50 issues the rankings first differ at rank 6 at the earliest (median 44),
the patch file's rank differs on 3 issues, and MRR is 0.547 for both. On the 249 confirmation issues both reach 39.4% Top-1, with MRR 0.538 and 0.539. §4.2 now explains this.

**m2 — policy/workflow/configuration.** One term, *context policy*, defined in §1 and §4.2; a policy is
implemented as a configuration of the controller. "Workflow" no longer appears.

**m3 — rank one vs Top-1.** "Top-1" is used throughout and defined at first use.

**m4 — mean-resets denominator.** Reset exposure is now reported as the share of runs with at least one reset (§5.1, e.g. adaptive resets occurred in 25% of Qwen runs and 49% of DeepSeek runs on the 249 new issues), so the denominator is always all runs of a cell.

## Reviewer 2

**1 — controlled ablation of prompt components.** As R1-C2: E3 finds no request component with a detectable Top-1 effect, and E3b shows that padding the observation-only request to continuous length removes most of its advantage (−4.0 and −8.0 pp).
**2 — defect imbalance.** As R1-C4 (difference-in-differences of the defect fix, E1 vs E2).
**3 — few Qwen resets.** E5 forks at the first trigger, with a misleading-clue setting and
lowered thresholds for Qwen. E5 (50 issues × 3 seeds per model and setting; 64k budget and 32 attempts so that both branches have room after the fork; a shadow run records where the monitor would first reset, and the run is then forked at that point into a reset branch and a continue branch with digest-verified identical prefixes; `docs/JSS/revision/e5/`, Figure F5). The monitor triggers in 61% of Qwen shadow runs by default, 65% with a misleading clue and 81% with lowered thresholds, and in 90–91% of DeepSeek runs. Resetting instead of continuing changes the Top-1 outcome of at most 5 of 92–137 paired runs in either direction in every setting (reset-only vs continue-only: Qwen 1/2, 3/4, 0/0; DeepSeek 2/2, 5/5; all exact p = 1.0); file MRR differs by at most 0.012. A reset does not help an investigation escape a misleading clue. Its one consistent effect is on the pool: for DeepSeek, 27–29% of reset branches end with a nonempty hypothesis pool against 19–20% of continue branches. For Qwen the near-deterministic decoding at temperature 0.2 makes the continue branch reproduce the shadow run, which is the intended control.
**4 — observation preservation untested.** Arm A3 removes earlier observations from requests
after a reset. A3 minus full adaptive: Qwen 0.0 pp [−7.1, 6.1], DeepSeek −2.7 pp [−5.4, 0.0] (E4, as R1-C1). Deleting the observations does not detectably change Top-1, so the preservation obligation is a correctness property of the design, not a demonstrated source of accuracy; §6 says so.
**5 — effectiveness of the framework.** On the 249 confirmation issues, the LLM-free BM25 and graph rankings reach file Top-1 of 39.4%. With continuous context the investigator barely improves on them (Qwen 43.4%, DeepSeek 38.0%); with the observation-only view it does (53.0% and 45.8%). We now state this placement in the abstract and §5.5, and we state the scope explicitly: the study compares context policies within one controller and does not compare MORPH-FL with independently built localization agents, so it makes no claim of state-of-the-art effectiveness (Threats, Internal Validity).
**6 — sample, models, seed.** 249 confirmation issues (250 drawn, one excluded by the pre-registered rule; power analysis in §4.4) and three seeds. Across seeds, a policy's Top-1 varies by at most 4.8 pp, and observation-only leads continuous context in every seed for both models (Qwen 52.6/52.2/54.2% vs 45.0/40.2/45.0%; DeepSeek 47.0/45.0/45.4% vs 39.4/37.3/37.3%).
We did not add a larger model. The pre-registration listed Qwen2.5-Coder-32B as an additional tier, but running it would have roughly doubled the confirmation's compute. No pre-registered hypothesis depends on it, because every test is made per model. The revised Threats section reports the omission as a deviation from the pre-registration and limits our claims to LLMs of about 7B parameters.
**7 — architecture vs structured memory.** New paragraph in §3.2: element status fixed at
creation (I1), operations typed by the models they may write, per-model reset semantics with a
checked preservation obligation (I4); we state explicitly that the representation itself is not
claimed to improve localization. E4 A1/A2 provide the evidence: neither the coupled lifecycle nor the transcript-only arm differs detectably from full adaptive (R1-C1).
**8 — "forgetting" for the observation-only view.** We now distinguish *forgetting* (deleting
state, as a reset does) from *withholding* (keeping state but omitting it from requests), and
describe the observation-only view as withholding. Re-ranking the saved runs shows that the withheld hypotheses still shape the result: ignoring them (BM25 only) lowers Qwen's observation-only Top-1 from 50.0% to 40.0% and changes the outcome of 33 of 150 runs. The view therefore withholds rather than forgets.

## Reviewer 3

**M1 — controlled comparison and defect fix.** As R1-C2 (E3 factorial, E3b length control) and R1-C4 (E1 vs E2 defect difference-in-differences).
**M2 — targeted reset validation.** E5 (50 issues × 3 seeds per model and setting; 64k budget and 32 attempts so that both branches have room after the fork; a shadow run records where the monitor would first reset, and the run is then forked at that point into a reset branch and a continue branch with digest-verified identical prefixes; `docs/JSS/revision/e5/`, Figure F5). The monitor triggers in 61% of Qwen shadow runs by default, 65% with a misleading clue and 81% with lowered thresholds, and in 90–91% of DeepSeek runs. Resetting instead of continuing changes the Top-1 outcome of at most 5 of 92–137 paired runs in either direction in every setting (reset-only vs continue-only: Qwen 1/2, 3/4, 0/0; DeepSeek 2/2, 5/5; all exact p = 1.0); file MRR differs by at most 0.012. A reset does not help an investigation escape a misleading clue. Its one consistent effect is on the pool: for DeepSeek, 27–29% of reset branches end with a nonempty hypothesis pool against 19–20% of continue branches. For Qwen the near-deterministic decoding at temperature 0.2 makes the continue branch reproduce the shadow run, which is the intended control. We therefore describe the reset as having no detectable effect on localization at the point where it fires, rather than as a mechanism that recovers stalled investigations.
**M3 — robustness and independent confirmation.** The pre-registered confirmation (E6; doi:10.5281/zenodo.24979167, deposited before the first confirmatory job) ran on 249 issues that played no role in development (one issue excluded by the pre-registered rule), from 12 repositories, with three seeds (7,470 runs). It supports every pre-registered hypothesis for both models. Observation-only raises file Top-1 over continuous context by 9.6 pp for Qwen (53.0% vs 43.4%; 118 vs 46 discordant pairs; 95% cluster interval [5.4, 13.9]; Holm-adjusted p < 0.001) and by 7.8 pp for DeepSeek (45.8% vs 38.0%; 108 vs 50; [2.2, 13.5]; p < 0.001). O\* (E3's minimal view without the stateless lifecycle) does likewise: +8.7 pp [5.2, 12.6] and +6.6 pp [0.1, 11.7]. Full adaptive and fixed reset are equivalent to continuous context within ±5 pp for both models (all 90% intervals within [−2.9, +3.3] pp). Observation-only also ends with a nonempty hypothesis pool more often (DeepSeek 79.5% vs 14.2%; Qwen 98.4% vs 91.7%). Leaving out any one repository keeps the observation-only advantage between +8.4 and +11.0 pp for Qwen and between +5.6 and +9.4 pp for DeepSeek.
**m1 — graph control ordering.** As R1-m1.
**m2 — function merge and tie rules.** §3.7 now states them: hypotheses are sorted by score with a
stable sort (ties keep pool insertion order); a function (file and qualified symbol) is listed
once, at the position of the highest-scored hypothesis naming it; later mentions are dropped;
locations without an enclosing symbol count only for files.
**m3 — "driven by output".** We now measure it: the median share of prefill in the LLM time of a request is 0.6–6%; decoding takes the rest, and Qwen writes about 600–770 output tokens per request against about 125–320 for DeepSeek. The RQ3 answer cites these figures.
**t1 — "luc" Moreau.** Fixed.

## Reviewer 4

**1 — systematic interpretation.** E3 provides it: main effects and two-factor interactions of five request factors on Top-1, MRR and pool availability, per model (`docs/JSS/revision/e3/effects.csv`, Figure 7; see R1-C2). The results are in §5.2 (Table 12, Figure 7), and §6.2 interprets them by component: removing the dialogue, hiding hypotheses, interpretive fields, detailed provenance and resets each had a small effect on Top-1 (largest: interpretive fields for Qwen, −4.7 pp [−10.3, 0.5]); preserving observations is examined by arm A3 (§5.3); conclusions are scoped to the two 7B-scale LLMs (§7.3).
**2 — confounds and defect.** As R2-1/R2-2.
**3a — why 50?** The 50 issues were sized for feasibility; §4.4 now gives the power analysis
(37% power for an 8-point difference at n = 50; n ≈ 145, or 224 with Holm, for the confirmation).
**3b/3c — a different 50; composition and difficulty.** The confirmation uses 249 new issues rather than a different 50. They come from 12 repositories (7 to 23 issues each, by repository round-robin), and their difficulty varies widely: continuous-context Top-1 per repository ranges from 24% to 62% for Qwen and from 14% to 62% for DeepSeek. Leaving out any one repository keeps the observation-only advantage between +8.4 and +11.0 pp (Qwen) and +5.6 and +9.4 pp (DeepSeek), and full adaptive within +0.7 to +2.2 pp and −0.6 to 0.0 pp of continuous context.
**3d — larger sample, models, seeds.** As R2-6.
**4 — framework explanation and running example.** Listing 1 is now numbered per file. A new script runs the running example through the implementation with a scripted LLM and checks every row of the step-by-step trace (Table 4) against the audit log and the recorded requests; all nine rows hold, and the check is part of the test suite. The appendix now shows the actual request of round 5, after the reset (Listing 2), so readers can see what the LLM receives: the behavior model, both hypotheses with their supporting and contradicting observations, the unresolved predictions and the remaining budget, but no dialogue and no scores.
**5 — ExtractBehavior, Eq. 1 weights, symbols.** ExtractBehavior is defined before Algorithm 1
(inputs, outputs, replacement semantics, the defect); $h$, $h'$, $S_j$ and $\mathbb{1}[\cdot]$ are
defined at first use. Eq. 1's weights are now justified (§3.3, Table 14), and rescoring all saved runs with uniform weights, with source presence at 0.5 or 0, or with execution at 4 changes the Top-1 outcome of at most 4% of the runs of any model and policy. No execution procedures were registered, so the execution weight never applied; the paper says so.
**6 — related-work taxonomy.** §8 is organized into five lines, each with what it provides, what
it leaves open and MORPH-FL's response; §8.7 names the three mechanisms claimed as new and the
components that only integrate existing ideas; Table 15 is grouped accordingly.
**m1 — organization.** §2.1–2.3 merged into one Background and Motivation section;
§6 now interprets the findings and §7 only states the limits of the evidence, with a cross-reference instead of a repeated explanation (e.g. §7.2 refers to §6.2 for what E3 and E3b show).
**m2 — visualizations.** Seven results figures are now generated from the run records by one script: paired Top-1 differences with cluster intervals (Figure 4), reset-versus-continue forks (Figure 5), per-repository effects (Figure 6), E3 component effects (Figure 7), cumulative tokens per attempt against the budget (Figure 8), Top-1 by budget (Figure 9), and Top-1 split into hypothesis-backed and fallback hits with pool availability (Figure 10). Figure 3 is a new overview of the two-phase design.
**m3 — Input/Output in the algorithm.** Done.
**m4 — captions.** Figure 1 and the method tables now have self-contained captions;
all results tables (Tables 8–14) and Figures 3–10 state their sample, unit and interval in the caption.
**m5 — line-number notation.** Listing 1 shows line numbers; the text says "line 2 of
config.py" and defines the `file:line` shorthand.
**m6 — references.** The a/b suffixes follow the journal's author–year style, which adds them whenever the first author's surname and the year coincide (two remain: Babaei 2026a/b and Liu et al. 2026a/b); entries with the same surname but different first authors are listed in full in the bibliography; the Moreau entry is fixed; `[pending: page ranges for three
proceedings entries]`.
**m7 — concision.** `[pending: M-TIGHT]`
