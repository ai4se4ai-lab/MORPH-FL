# MORPH-FL research questions: empirical assessment

Status: the frozen external-baseline study is complete: 128 new case-run records plus 72 reused original records, over 12 unique issues. A later, separately versioned policy-sensitivity diagnostic is documented under `experiments/alignment/`. These records are repeated conditions, not 200 independent bugs.

This report answers the three questions in `docs/MORPH-FL_Research_Proposal.md` using measured local experiments. It separates what the prototype implements, what the experiments observe, and what remains untested. It does not turn the proposal's expected benefits into established findings.

## Experimental scope and fairness

The comparison uses real inference on the local NVIDIA GB10 through Ollama: Qwen2.5-Coder 7B and Qwen3-Coder 30B, both Q4_K_M. They differ in architecture and training as well as size. A difference between them cannot be attributed to parameter count alone. Model digests, tokenizer revisions and server settings accompany the predictions.

Two public implementations were retrieved from GitHub: [Agentless](https://github.com/OpenAutoCoder/Agentless) and [RGFL](https://github.com/MelikaSepidband/RGFL). Pinned upstream prompts and Agentless source compression are used in locally adapted localization pipelines. The [adaptation manifest](../README.md) specifies every omitted stage and budget constraint. These results are not the authors' published configurations. In particular, RGFL's embedding retrieval and broad element coverage are not reproduced; its reasoning/ranking components operate on a constrained Agentless shortlist.

The original three development cases are used only for development observations. Three previously examined test cases are reused for a direct pilot comparison. Six additional cases from previously unused repositories provide a separate fresh replication. They were selected using public IDs, before evaluation, and no method was tuned on their results. Do not pool the development, reused-test and fresh results as interchangeable independent samples. The same public benchmark may nevertheless have appeared in model pretraining.

All short-run LLM conditions receive the same 16,000 input-plus-output token ceiling, model, sampling settings and source revision. The algorithms choose different contexts and output representations. External adaptations use free-text output and tree/skeleton views; MORPH-FL uses structured JSON, report-aware source windows and static evidence probes. This is a practical same-model/budget workflow comparison, not an experiment isolating a single algorithmic change. Two rounds constrain MORPH-FL's investigation depth. We neither force cheaper methods to waste their unused allowance nor infer equal actual expenditure from equal ceilings.

Gold labels identify production Python files/functions touched by the reference patch. They remain **unreviewed proxies**, not independently validated causal fault locations. Class-only predictions do not count as exact function hits. Missing predictions and context/budget failures remain in the denominator. There is one seed and only one selected issue per fresh repository. No statistical significance, dollar advantage, or whole-benchmark claim is made.

## RQ1 — Localization effectiveness

**Question:** Does MORPH-FL localize faults more accurately than strong retrieval, agentic and structural baselines, especially for cross-file and low-similarity bugs?

The original reused-test pilot favors the upstream adaptations. Agentless and RGFL each achieve 3/3 file Top-1 with both models; MORPH-FL achieves 1/3 with 7B and 2/3 with 30B. The 7B stateless summary achieves 2/3. At function level the two external adaptations reach 2/3 with 30B; MORPH-FL reaches 0/3 with either model. Thus the original evidence does not support an effectiveness advantage for MORPH-FL.

Concrete reused-test failures help interpret the averages. For `psf__requests-2317`, the issue explicitly names `requests/sessions.py`; both MORPH-FL models rank `requests/utils.py` first, whereas both Agentless adaptations select `requests/sessions.py`. This is evidence of a failed ranking/context decision, not an example requiring an elaborate hidden cross-layer diagnosis. For `pytest-dev__pytest-5692`, MORPH-FL finds `src/_pytest/junitxml.py` but ranks `pytest_addoption` first at function level; the patch proxy identifies `LogXML.pytest_sessionfinish`. File-level success therefore overstates the granularity of the diagnosis. On the Flask issue, 30B MORPH-FL improves the file ranking but still does not identify the target function first. These observations motivate investigating candidate preservation and function-level ranking before attributing failures to insufficient model size.

On the six prospectively selected fresh cases, the picture changes. With 7B, MORPH-FL reaches **4/6 file Top-1**, compared with 2/6 for the initial Agentless adaptation, 3/6 for RGFL, 3/6 for BM25 and **4/6 for the stateless summary**. With 30B, MORPH-FL reaches **2/6**, compared with **4/6 for Agentless and RGFL**, 3/6 for BM25 and 3/6 for the stateless summary. MORPH-FL function Top-1 is 2/6 with either model. Thus the earlier three-case observation that 30B was the stronger MORPH-FL configuration does not generalize to this fresh subset. The 7B result is encouraging relative to the constrained external profiles, but the summary baseline matches it and the context-sensitivity qualification below is substantial. No consistent superiority is demonstrated. File and function rankings are scored independently: on the fresh Seaborn case, 30B MORPH-FL places the proxy-correct `ContinuousBase._setup` function first but puts `seaborn/_core/plot.py` ahead of its containing `seaborn/_core/scales.py` in the file ranking. This disagreement identifies final ranking aggregation as another concrete issue to investigate; the error cannot simply be attributed to the model never finding the relevant function.

The separate fresh results and complete case-level rankings are in [the measured report](report.md) and `case_scores.csv`. They must be interpreted alongside truncation and eligibility. In larger repositories, a fixed stage budget can remove part of the tree before file selection, while MORPH-FL's retrieval may present a different subset. Truncation can remove directory evidence needed for selection. A model may still name an existing path from the report or prior knowledge, so visibility is not a hard upper bound here. Such failures are part of the measured configuration, not proof that the upstream method is intrinsically inferior. Post-hoc tree reconstruction shows truncation on four of the six fresh cases and at least one gold-proxy file visible in only three of six trees, for both adaptations and both models (`visibility.csv`). Consequently, any MORPH-FL advantage on these cases must be qualified by this strong candidate-presentation constraint; full-budget upstream/hybrid retrieval could change the comparison.

The post-hoc larger-tree control keeps the same 16,000-token total ceiling but raises the initial tree allowance to 12,000. Gold-proxy directory entries are then visible in all six cases. Agentless reaches **3/6 with 7B and 5/6 with 30B**; RGFL reaches **4/6 with either model**. This removes any unique 7B file-accuracy advantage over the executed RGFL component and strengthens the unfavorable 30B comparison. It also illustrates sensitivity to stage allocation. Later stages may exhaust the remaining budget, and the full upstream embedding pipelines are still not reproduced. These controls reuse the six cases after inspecting a context limitation; they are descriptive sensitivity results, not a new confirmatory test.

The sample has not been manually stratified into cross-layer, cross-file and low-lexical-overlap fault classes. Therefore, the “especially” clause remains unanswered. The built-in graph control is a conservative structural retrieval control; it is not a reproduction of LocAgent or ARISE. No learned embedding retriever has been evaluated in this study. Defects4J/Java and BugsInPy results are absent.

**Implication:** Treat a broad effectiveness advantage as an unconfirmed hypothesis. A credible next comparison needs larger frozen samples, exact upstream configurations or carefully matched alternatives, reviewed labels, and a declared stratification protocol. Repair success rates from upstream papers cannot substitute for localization results.

## RQ2 — Mechanism, fixation and recovery

**Question:** Do model-guided hypotheses and evidence-preserving forgetting reduce fixation and improve recovery from incorrect early hypotheses? Which component causes an improvement?

The two-round comparisons do not exercise adaptive forgetting. Ties between adaptive and continuous-context conditions on that horizon provide no evidence about the value of resetting. They also do not establish that the hypothesis metamodel is a sufficient memory for a fresh agent.

A separate diagnostic uses pydicom-901 from the original development set, eight rounds, 48,000 tokens, both models, and four conditions: adaptive MORPH-FL, continuous context, fixed resets, and stateless summaries. It measures reset counts, physical probes, duplicate inspections, hypothesis switching and final rankings. Every recorded reset is checked against the final observation store. Passing that check demonstrates retention of those observation IDs; it does not prove that all useful semantic knowledge survives, that the selected portfolio is correct, or that the observations establish causality.

The earlier 7B diagnostic observed one adaptive reset, eight physical probes and 47,711 tokens, versus zero resets, two physical probes and 39,234 tokens for continuous context. That is an engineering observation: resetting enabled further distinct inspections at greater expenditure. More probes are not necessarily better probes. A changed final ranking alone would also not show recovery from fixation without an independently justified wrong initial lead and a recorded recovery event.

In the completed repeated diagnostic, adaptive 7B MORPH-FL performs one reset, executes two distinct probes, records 24 duplicate proposals and consumes **45,845 tokens**. Continuous context executes two distinct probes, records 16 duplicates and consumes **40,223 tokens**. Fixed reset performs two resets and consumes **42,944 tokens**. All three obtain a file hit but no function Top-1 hit. The 7B stateless summary obtains both file and function hits using **26,676 tokens**. With 30B, adaptive MORPH-FL performs no reset on this trajectory; fixed reset performs two. The 30B summary again obtains the function hit that the other conditions miss. All recorded reset observation IDs are retained. This one-case outcome supports implementation feasibility, not a benefit of the adaptive trigger.

The repeated 7B adaptive diagnostic also illustrates run variability: its first request has the same SHA-256 as the earlier diagnostic and the same nominal seed, but the first response differs. The new run produces two distinct probes rather than the earlier eight. Settings and request/response digests are retained in `repeatability.json`; the cause of the difference has not been established. A fixed seed does not provide a bitwise determinism guarantee in this setup, reinforcing the need for repeated trials.

No planted-incorrect-clue experiment is included. No human assessment of whether mechanisms are genuinely distinct has been performed. Implemented diversity scores and hypothesis switches are operational proxies, not validated measures of cognitive fixation. The full proposed component matrix—no MDE, no probes, no skeptic, one hypothesis, context-only retention, independent agents and one-agent versus four-agent conditions—has not been executed in this external-baseline study.

**Answer:** Reset execution and observation retention can be tested and observed; reduced fixation, improved recovery, and the causal contribution of MDE remain unestablished. Neither a baseline win nor a MORPH-FL win in a short run identifies the forgetting mechanism as its cause.

## RQ3 — Efficiency and reliability

**Question:** At equal model/tool/token/dollar budgets, does MORPH-FL provide better quality, stronger evidence and more reliable uncertainty?

Token ceilings and actual usage must be distinguished. On the reused three-case test pilot, Agentless uses about 2,303 tokens per issue with 7B and 3,312 with 30B while achieving 3/3 file hits. MORPH-FL uses about 10,974 and 11,163 tokens respectively and achieves fewer hits. This is unfavorable to MORPH-FL on those cases. RGFL's extra reasoning does not improve that pilot's file accuracy over Agentless, while increasing token use. A ceiling-matched experiment can legitimately find that a simpler workflow stops earlier and performs better.

The fresh cases also favor the simpler summary on cost. With 7B, MORPH-FL and the stateless summary both achieve 4/6 file and 2/6 function Top-1; mean tokens are **11,464 versus 9,058** (the summary uses about 21% fewer), and MRR is 0.707 versus 0.729. With 30B, MORPH-FL achieves 2/6 using **12,790** tokens, while the summary achieves 3/6 using **9,260**. The initial 30B Agentless adaptation achieves 4/6 using **4,309** tokens. These are descriptive within-sample results, not robust population efficiency estimates. They provide no evidence that the current metamodel overhead earns a quality-per-token advantage.

Latency is recorded but is less controlled than tokens: model loading, cache state, execution order and local system activity differ. Downloads and installation are outside the per-case timings. The external baseline timer excludes initial repository indexing, whereas MORPH-FL includes structural analysis; these recorded seconds must not be used for an end-to-end speedup claim. Subsequent skeleton/context construction is timed. Dollar cost is not measured for local hardware, and zero API charges do not mean zero compute cost. One token ceiling does not establish an accuracy-versus-budget curve; the longer development diagnostic is a different track, not a point on a fresh-test scaling curve.

MORPH-FL produces source-versioned observations, a reusable evidence ledger and explicit uncertainty. This is more auditable than an unsupported narrative. However, the executed study uses static source/AST observations; it does not supply discriminating failing-test, runtime-trace or counterfactual evidence. A source quote proves that text exists at a location, not that it caused the failure. No independently judged causal explanations or inter-rater agreement measurements are available.

Confidence is deliberately null. There is no measured Brier score, expected calibration error or meaningful calibrated selective-accuracy comparison. Causal abstention in a static-only run should not be counted as successful fault localization, and returning a file ranking should not be mistaken for a verified causal diagnosis. External baselines are not penalized for lacking evidence that they were never designed or equipped to produce.

**Answer:** The study measures token efficiency and auditability, but does not establish an overall quality-per-cost advantage, stronger causal evidence, or better calibration for MORPH-FL. Equal tool access in a dynamic-test track and calibrated uncertainty evaluation remain outstanding.

## Positioning and novelty boundary

| System or component | Relevant overlap | What this study establishes |
|---|---|---|
| Agentless | Hierarchical file/element localization and compact code representations | Pinned components adapted and executed; useful strong, inexpensive comparator |
| RGFL | Explicit explanations used to rank files and elements | Pinned reasoning/ranking prompts executed in a restricted pipeline; hypothesis reasoning alone is not novel |
| [AutoFL](https://github.com/coinse/autofl) | Explainable tool-driven localization with failing-test/coverage context | Primary artifact inspected; not executed because the issue-only track lacks its required inputs |
| [LocAgent](https://github.com/gersteinlab/LocAgent) | Graph-guided agentic code localization | Relevant published comparator; not executed here |
| [ARISE](https://github.com/FARD-Lab/ARISE) | Typed repository graphs and queryable data-flow information | Relevant structural comparator; not executed here |
| MORPH-FL | Typed hypotheses, predicted observations, external evidence store and adaptive portfolio-preserving resets | Implemented prototype and measured diagnostics; joint effectiveness and novelty remain to be demonstrated |

This targeted audit does not establish that any feature is absent from all prior work. Claims about the novelty of the combination require a broader systematic review. The [RGFL paper](https://arxiv.org/abs/2601.18044) is particularly relevant because it already investigates reasoning-informed localization. Graph construction, source compression, context reset and evidence summaries are individually established ideas.

## Practical implications and next experiments

1. Preserve strong direct-localization candidates before spending tokens on hypothesis elaboration. The pilot suggests that representation and ranking can lose a correct location already identifiable from the report/tree. This is a design hypothesis for a new development version, not a retrospectively validated improvement.
2. Evaluate a hybrid with a pinned Agentless shortlist and allow MORPH-FL to investigate disagreements or uncertainty. Compare against that same shortlist alone, including all selection and investigation costs. Freeze a new validation split before measuring the change.
3. Add independently registered executable reproductions before describing probe support as causal. Separate cases with runnable tests from those without them.
4. Run long-horizon paired ablations at several token limits and seeds. Include disclosed, plausible incorrect initial leads; log whether the method actually follows the lead before claiming recovery.
5. Curate file/function root-cause labels and multi-file dependencies, then test cross-layer and low-overlap subsets. Add a compatible second benchmark and a real Java analyzer before making Defects4J claims.
6. Evaluate LocAgent/ARISE and an embedding retriever in matched model/tool tracks. The two executed adaptations are useful comparators, not an exhaustive current state-of-the-art ranking.

The proposal remains a testable research direction. Current results justify reporting implementation feasibility, measured tradeoffs and negative findings; they do not justify claiming that strategic forgetting already improves bug localization broadly.

Function-metric caveat: the upstream element prompt permits classes and global variables as valid outputs. This study counts only exact qualified functions for function Top-k, so class-only output may be a useful coarse localization while receiving zero on this strict metric. These function scores are not equivalent to the upstream papers' element-coverage metrics.


## Reconciliation with the supplied Gemini design discussion

The five executable algorithm definitions and their deviations from the design sketch are in [ALGORITHMS.md](../../../docs/ALGORITHMS.md), with a [claim-alignment matrix](../../../docs/CLAIM_ALIGNMENT.md). The historical benchmark uses lexical/path diversity and heuristic probe utility, not graph-edit distance or calibrated entropy reduction. Its window is three valid rounds with no 15% exploration gate. The later extension makes these settings explicit and adds an optional original-budget fraction and diagnostic tracing. The window/fraction experiment is development-only; its measurements cannot replace the frozen benchmark results or establish optimal thresholds.


The later configurable-policy diagnostic completed six model/window conditions on pydicom-901. With the optional 15% exploration gate and windows 3/4/5, all obtain a file hit and none a function Top-1 hit. Every recorded reset preserves its observation IDs. Reset frequency, distinct probes and tokens vary non-monotonically; the 30B window 5 trajectory makes no reset and uses fewer tokens with more distinct probes than window 3. These are separate-source development measurements, not replacements for the frozen leaderboard or calibrated parameter choices. See [the policy results](../../alignment/results/report.md).
