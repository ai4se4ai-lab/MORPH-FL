# MORPH-FL Reviewer Feedback

Initial submission reviews from Reviewers 1–4. Reviewer wording is preserved, and the two duplicate copies of Reviewer 4’s report are included once under Reviewer 4.

## Reviewer 1

*Initial submission · December 3*

### Summary

The paper studies how an LLM agent's context is managed during fault localization, asking whether clearing the accumulated observations, hypotheses and dialogue helps rather than hurts. MORPH-FL keeps these three in separate runtime models so that a reset can clear one while preserving another, and four policies are compared on 50 SWE-bench issues from twelve Python repositories with two 7B-scale code models. Resetting on stagnation or on a schedule localized exactly the same issues at rank one as continuous context, although resets occurred in 8 of 50 adaptive Qwen runs, 29 of 50 adaptive DeepSeek runs and nearly all scheduled runs. An observation-only view placed a patch file first on 25 of 50 Qwen issues against 21, and left a nonempty hypothesis pool on 47 of 50 DeepSeek issues against 6, at roughly twice the elapsed time.

### Overall Evaluation

The paper is well built and candid. Separating the three runtime models makes forgetting precise, one controller runs every policy, and it discloses what most submissions hide: a post hoc choice of configuration, a defect in the comparison configurations, one seed, reused predictions. Three problems leave the stated claims unsupported by the evidence. The comparison carrying the claim changes five things together and carries a defect absent from the observation-only configuration, so no causal ordering follows. The null result for one model is largely an artifact of investigations ending with nothing to rank. And the contribution said to be reproducible is described as a requirement rather than as a deposit. A major revision is warranted.

### Strength

+ Architectural Precision: Placing observations, hypotheses and dialogue in separate runtime models makes "what is forgotten" a parameter rather than a metaphor, and lets every policy run through one controller as a configuration.

+ Disclosure: The post hoc selection of the comparison configuration, the ambiguity defect, the single seed, the reused predictions and the non-randomized reset interventions are all stated rather than hidden.

+ Diagnostic Contribution: The funnel in Table 11, from 218 accepted responses to 22 hypothesis events, shows why a workflow fails, which file accuracy alone cannot show.

+ Statistical Restraint: The authors decline significance tests on a hypothesis formed by inspecting the same data, which is the correct call.

### Weaknesses

- Claims and Positioning: The paper lists an architecture as its first contribution while the supported contribution is the empirical evidence, and the memory lineage that would situate the comparison never reaches Table 12 (comments 1 and 3).

- The Causal Comparison: The comparison configuration changes five things together, was chosen after the outcomes were seen, and carries an ambiguity defect that the observation-only configuration does not, so no ordering between the two mechanisms follows (comments 2 and 4).

- Reading the Numbers: For DeepSeek the three richer workflows have almost no hypothesis to rank, so their identical scores reflect an empty pool, and the token comparison is bounded by the 32,000-token ceiling rather than by policy (comments 5 and 6).

- Terminology: "Grounded" denotes source validity in the body but reads as correctness in the abstract and in the two sections that report the result (comment 7).

- Statistical Support and the Artifact: One seed cannot separate policy effects from sampling variation, and the contribution said to be reproducible is described as a requirement rather than as a deposit (comments 8 and 9).

### Detailed Comments for Authors

#### 1. Contributions: Inconsistent, and the Primary One Is Not Supported

Section 1 lists an architecture as the first of four contributions, while Section 7.4 states that the contribution of the study is reproducible negative and diagnostic evidence. The two statements assign the primary contribution to different artifacts, and only the second is supported: every configuration instantiates the architecture, no ablation of it is reported, and on DeepSeek all four workflows equal both retrieval controls (20/50, 70, 86, 0.547).
The authors should align the two statements, either by presenting the architecture as the instrument and the empirical study as the primary contribution, or by retaining the architecture and supplying the component-level evidence described below. If retained, it is a methodological claim, and we ask for evidence that the separation of observations, hypotheses and dialogue is necessary for the reported results, for example a variant in which hypotheses and dialogue share one lifecycle, or a comparison against an existing separated-state implementation. Absent such evidence, the architecture is an instrument rather than a validated contribution.

#### 2. Causal Claim: Not Identifiable from the Comparison

The abstract and Section 6.1 state that what an agent is shown matters more than when its context is reset, and call this the main finding. The comparison behind this statement cannot separate the two factors. Section 7.2 reports that the observation-only view changes request fields, provenance verbosity, dialogue, resets and pruning together, and that it was preferred only after the outcomes were inspected; Section 6.2 lists five explanations that the design cannot distinguish. Together, these support at most the weaker claim that an observation-only configuration is a promising candidate.
The authors should either run an ablation that changes one factor at a time, as Sections 6.2 and 6.4 describe, or restrict the abstract and the conclusions to the descriptive statement, namely that the observation-only configuration performed better in an exploratory comparison whose cause is unresolved.

#### 3. Memory Lineage: Missing from the Comparison

Section 8.4 discusses a memory-management lineage (MemGPT, Ledger and prompt compression) and calls Ledger "the closest precedent for separating mechanically recorded state from reasoning", but the lineage stops before later memory systems such as HippoRAG [1], and it never reaches the comparison. Table 12 compares LLM-based localization pipelines only. The retention space of Section 4.2 has two named ends, never forgetting and forgetting everything but the facts, but no interior point for the mechanism Section 8.4 attributes to MemGPT: evicting messages from a bounded context while keeping them recallable.
The authors should add the memory lineage and the closest precedent to Table 12, state whether any cited work has already contrasted reset timing with retained content under one implementation, and either evaluate one configuration that evicts messages while keeping them recallable or explain why the space stops where it does.

**References**

- [1] Gutiérrez B J, Shu Y, Gu Y, Yasunaga M, Su Y. HippoRAG: neurobiologically inspired long-term memory for large language models[C]//Advances in Neural Information Processing Systems 37 (NeurIPS 2024), 2024.

#### 4. Ambiguity Defect: Asymmetric Between Configurations

Section 7.2 states that the ambiguity defect "is demonstrated but unquantified, and it affects only the richer requests". Since the richer requests are the three comparison configurations and the observation-only one does not carry this defect, any observed difference between configurations is partly a difference between one request format with a known defect and another without it. Section 6.4 identifies quantifying this defect as "the most immediate step", which suggests the comparative conclusion is being published before the step that would make it interpretable.
The authors should quantify the defect and rerun, or state explicitly in the abstract that part of the difference may be attributable to a defect in one request format rather than to the withholding of hypotheses.

#### 5. DeepSeek Null Result: Largely an Artifact of Empty Pools

With DeepSeek, the full adaptive, continuous and fixed-reset workflows return a nonempty hypothesis pool on 6, 6 and 7 of 50 issues, respectively, so on the remaining 44, 44 and 43 issues the ranking is the retrieval fallback, and it is not surprising that all three reproduce BM25 exactly in Table 7 (20/50, 70 percent, 86 percent, 0.547). Treating that as evidence that resetting did not change rank-one outcomes therefore attributes a property of an empty pool to the reset policy. Section 5.4 explains the mechanism, but the answer to RQ1 and the abstract still generalize from it, and Section 6.1 reads it as "it acted often, but mostly on investigations that had produced no surviving hypothesis". Section 6.1 already states this; the abstract and the RQ1 answer do not reflect it.
The authors should separate the two cases: report that for DeepSeek the context policies could not be compared because the investigations produced nothing to rank, and base the claim about forgetting on the Qwen results alone, or on a corrected pipeline in which the fallback does not occur. The Qwen results support a descriptive comparison only; comment 8 addresses what they cannot support.

#### 6. RQ3: The Ceiling Is Measured, Not the Policy

Every workflow consumes between 27,573 and 29,920 of the 32,000-token ceiling, so the token comparison is bounded above by the budget by construction: the adaptive-to-continuous difference of 684 tokens with Qwen and 1,285 with DeepSeek (computed from Table 7) lies inside the variation that different stopping points alone can produce. The paper also did not time phases, as Section 5.3 admits, so the attribution of the observation-only view's extra time to output volume is an interpretation. Elapsed time is therefore the only cost measure that can carry RQ3.
The authors should report where the budget is exhausted, and, when reporting token use, report the tokens consumed by each request (or a per-attempt summary that shows how use evolves across attempts) and decompose it by request component (observations, hypotheses, dialogue, source), so that the effect of a policy on request composition, and the point at which the budget binds, are both visible. Only if these cannot be provided should RQ3 be restricted to elapsed time, with the token comparison dropped as a policy effect.

#### 7. "Grounded": Used in Two Senses

The abstract reports that the observation-only view "kept grounded hypotheses on nearly every issue", which a reader will take to mean correct explanations. The body defines the term otherwise: Table 9's note says a nonempty pool "establishes source-valid proposals, not correct causal explanations", and Section 7.1 says grounding measures whether proposals are "admissible against the source, not whether they are true". The same loose use reappears in Section 5.4, which reports "grounded hypotheses on 47 of 50 issues". Defining the term in Section 7.1 does not discharge the abstract, which is read on its own.
The authors should use one term wherever the result is stated, replacing "grounded hypotheses" with "source-valid proposals" in the abstract, in Section 5.4, and in Section 6.

#### 8. Ordering: Not Licensed by One Seed and Fifty Issues

The paper is right not to test significance on a hypothesis formed from the same data, and the submission is transparent about this. The paper itself states that it cannot separate workflow effects from sampling variation within an issue (Runtime and provenance); the abstract and Section 6.1 nevertheless rank the two mechanisms. The difficulty is that the comparative claims are then left as the reported differences from four disagreeing issues with Qwen, with descriptive intervals of [−16, 0] and [−9.8, +12] percentage points (as reported for the repository-cluster interval) that do not exclude zero. A negative result of this kind is worth publishing, and the diagnostic evidence is the paper's real contribution; an ordering of two mechanisms is not established by it.
The authors should either add independent seeds and the subjects without reused predictions that Section 6.4 names, in which case the guidance for comparing randomized algorithms applies [1] and the analysis of benchmark variance applies [2], or reduce the abstract to a descriptive finding and present the ordering as a hypothesis for the next study.

**References**

- [1] Arcuri A, Briand L. A hitchhiker's guide to statistical tests for assessing randomized algorithms in software engineering[J]. Software Testing, Verification and Reliability, 2014, 24(3): 219-250. DOI: 10.1002/stvr.1486.
- [2] Bouthillier X, Delaunay P, Bronzi M, Trofimov A, Nichyporuk B, Szeto J, Sepah N, Raff E, Madan K, Voleti V, Kahou S E, Michalski V, Serdyuk D, Arbel T, Pal C, Varoquaux G, Vincent P. Accounting for variance in machine learning benchmarks[C]//Proceedings of Machine Learning and Systems (MLSys 2021), 2021.

#### 9. Artifact: Contents, Reuse and Availability Not Stated

The stated contribution is "reproducible negative and diagnostic evidence", yet Sections 7.2 and 7.4 describe the artifact as a requirement rather than a fact, saying that the released artifact "must include raw sources, configurations, receipts and the permissible traces" and that the exact evaluated dependencies and a durable public release "remain requirements". Appendix A names a repository but does not say what it holds. Section 7.2 also mentions that 132 Qwen predictions were reused from an earlier collection, without an analysis that separates them from the fresh ones.
The authors should (i) state positively what is deposited and where, (ii) report the Qwen results with and without the reused predictions, and (iii) add a data-availability statement (the paper currently has none) recording what is deposited or, where a public release is not possible, what can be shared. These are three independent requests, and each should be answered.

### Minor and typographical issues

- Table 7, BM25 and Graph rows: both report 20/50, 70, 86 and 0.547; say how the controls differ, or confirm that one row duplicates the other.

- The four arms are named differently across the paper: "four context policies" (abstract and Section 1), the Section 4.2 heading "Context Workflows", the Table 5 caption "Evaluated configurations", and the Table 7 column "Workflow". Choose one term, define it at first use and use it throughout.

- The same metric is called "rank one" (7 occurrences, including the abstract) and "Top-1" (14 occurrences, including the tables), with no statement that the two denote the same quantity; use one form, or state the equivalence at first use.

- Table 9, "Mean resets": the values are means over all 50 runs (72/50 = 1.44), not per affected run (72/45 = 1.60); label the denominator.

## Reviewer 2

*Initial submission · December 3*

This paper presents MORPH-FL, a framework for investigating context management policies in LLM-based fault localization. The framework separates observations, hypotheses, source structure, and dialogue into distinct runtime representations, enabling selective context resets while preserving recorded evidence. The author evaluated four context policies, adaptive reset, continuous context, fixed-interval reset, and observation-only, using two open-source code LLMs on 50 SWE-bench issues from 12 Python repositories. The study results show that adaptive and fixed resets do not improve file-level Top-1 accuracy over continuous context. In contrast, the observation-only configuration improves Qwen's Top-1 accuracy from 42% to 50% and substantially increases the number of DeepSeek investigations producing grounded hypotheses at higher computational cost.

### Strengths

- A relevant and interesting research problem.
- Comparing four policies within the same implementation helps reduce differences due to unrelated agent architectures and tooling.
- Interesting negative findings.

### Detailed comments

- The most important finding concerns the observation-only configuration. However, as acknowledged in Section 4.2, this configuration differs from the other workflows in several respects, including the visibility of hypotheses, dialogue history, interpreted behavior, structural relations, unresolved predictions, budget information, and provenance. Consequently, the observed improvement migh not be attributed to forgetting previous hypotheses or removing dialogue. It may simply result from shorter prompts, reduced input complexity, or the omission of problematic fields. A controlled ablation study is required that independently varies dialogue retention, hypothesis visibility, observation visibility, and other prompt components.

- Section 4.4 reports a known defect in the behavior-model transformation: unresolved ambiguities can accumulate and be repeatedly included in subsequent prompts. This defect may affect the richer-context configurations but not the observation-only configuration. This then introduces an imbalance between the experimental treatments. The better performance of observation-only may therefore be partly attributable to avoiding a defective prompt construction mechanism rather than to a context management policy.

- A key contribution of MORPH-FL is its adaptive stagnation detection and selective reset mechanism. However, the evaluation shows that adaptive resets do not improve file-level Top-1 accuracy compared with continuous context for either LLM. The reset mechanism was activated relatively infrequently for Qwen, potentially limiting opportunities to evaluate its effectiveness.

- One of the design principles of MORPH-FL is preserving observations while selectively discarding hypotheses and dialogue, but Section 4.2 indicates that all evaluated workflows retain observations externally. Therefore, the study does not investigate whether preserving observations improves localization performance or investigation efficiency.

- The reported file-level Top-1 accuracy ranges from 40% to 50%, and the function-level performance is lower. The DeepSeek results reveal that three workflows produce almost no usable hypotheses. In these configurations, the LLM contributes little or nothing to the final localization results. Then the question is whether MORPH-FL provides a sufficiently effective fault localization framework for evaluating context management policies.

- The evaluation uses 50 issues, two relatively small code LLMs, and a single random seed. Although the paired experimental design is appropriate, this sample is limited to establish robust conclusions about the effectiveness of different context policies. LLM-generated hypotheses and investigation trajectories may also vary across runs.

- The paper presents the separation of investigation state into behavior, structure, hypothesis, and evidence models as a central architectural contribution. However, the implementation uses Python dataclasses and conventional state-management operations. The author can explain what distinguishes the proposed approach from existing e.g. structured-memory architectures for LLM agents. The author can clarify the specific technical contribution of the metamodel, its invariants, and model transformations.

- The author should clarify whether the term forgetting accurately describes the observation-only configuration, since its hypotheses remain stored internally and can still influence final rankings.

## Reviewer 3

*Initial submission · November 19*

### Overall Evaluation: Major Revision

This manuscript introduces MORPH-FL, a framework for studying context management in LLM-based fault localization. It separates observations, hypotheses and dialogue, and compares different retention and reset policies. The study addresses a practical question in debugging agents and shows why investigation output and resource use should be considered alongside localization accuracy.

The author explicitly treats the findings as exploratory and acknowledges important limitations, which I appreciate. However, the comparison does not sufficiently separate the effects of context policies from other configuration changes and implementation defects. The evaluation also provides limited evidence about how resets affect stalled investigations, and the main findings require further confirmation. These issues weaken the empirical support for the paper's conclusions about forgetting. I therefore recommend major revision.

### Strengths

Practical Research Problem: The study examines whether a debugging agent should discard earlier reasoning while retaining established observations. This is a relevant problem for agents that conduct extended investigations and may become trapped by their initial assumptions.

Explicit Investigation State: Separating observations, hypotheses and dialogue makes retention decisions easier to inspect and compare. The framework provides a useful basis for describing what an agent forgets and what it retains.

Evaluation Beyond Accuracy: The study considers investigation output, retrieval fallback and resource use in addition to localization performance. This helps distinguish a successful ranking from an investigation that contributes little beyond retrieval.

### Weaknesses

Insufficient Isolation of Policy Effects: The compared workflows change several aspects of the information shown to the agent and the state retained for ranking. A known implementation defect also affects some configurations. These differences make it difficult to attribute the observed outcomes to the intended retention policies.

Limited Validation of Reset Effectiveness: Reporting that resets occurred does not establish whether they had a meaningful opportunity to redirect an investigation. The study also needs stronger evidence that retained observations remain useful when reasoning is revised, rather than merely remaining available as records.

Uncertain Robustness of the Findings: The evaluation covers a limited range of model capabilities and does not assess variation across repeated runs. The preference for the observation-only view emerged after examining the outcomes, so its apparent benefits still require confirmation on independently selected cases.

### Major Comments

Establish a Controlled Comparison of Context Policies: The authors should correct the known implementation defect and reassess the policies under matched conditions. The effects of retaining dialogue, displaying hypotheses and pruning investigation state should be examined separately. This would help distinguish the effects of the intended context policies from differences in prompt construction and state management, providing a firmer basis for the paper's conclusions.

Validate Reset Effectiveness Through Targeted Experiments: The authors should evaluate representative investigations that have genuinely stalled and allow sufficient investigation after resetting. The evaluation should examine whether resets redirect the investigation and whether previously collected evidence continues to inform subsequent assessments. Such validation would clarify whether the observed lack of improvement reflects the reset policy or limited opportunities for it to affect the investigation.

Strengthen the Robustness and Confirmation of the Findings: The authors should examine whether the main observations hold across different model capabilities, fault-localization scenarios and repeated runs. In particular, the observation-only result should be confirmed on cases selected independently of the original outcomes. The additional evaluation should test whether the same qualitative conclusions hold, rather than simply increasing the number of runs.

### Minor Comments

Clarify the Graph Retrieval Control: The paper explains how graph expansion builds the candidate pool, but the final ordering used by the standalone graph control is not clear. Please specify how the expanded files are ranked and how this procedure differs from BM25 retrieval. This would make the role of the graph control in the comparison easier to understand.

Specify Function-Ranking Rules: Please explain how repeated references to the same function are merged and how functions with equal scores are ordered. File ranking has an explicit tie-breaking rule, but the corresponding function-level rules are unclear. A short explanation would make the function Top-1 and MRR results easier to reproduce.

Qualify the Explanation of Runtime Differences: The text acknowledges that individual processing phases were not timed, yet the RQ3 summary says that the longer runtime was "driven by much larger output volumes." Please make the summary consistent with this limitation and present output volume as a possible explanation for the observed time difference.

### Typographical Error

On manuscript page 26, in the Moreau and Missier (2013) reference, change "luc Moreau and Paolo Missier, Eds." to "Luc Moreau and Paolo Missier, Eds." The given name "Luc" should begin with a capital letter.

## Reviewer 4

*Initial submission · December 2*

The paper investigates an interesting research question: whether and when forgetting can benefit LLM-based fault localization agents. The authors propose MORPH-FL, a framework that explicitly separates observations, hypotheses, and dialogue into different runtime models, and conduct experiments to compare four context management policies using two open-source code LLMs.
I appreciate the motivation behind this work. In particular, distinguishing established observations from tentative hypotheses is a reasonable design choice, and investigating the impact of context management on the behavior of fault localization agents is worthwhile. The experimental study also provides some interesting preliminary observations.
However, after carefully examining the manuscript, I have several concerns regarding the novelty, methodological clarity, experimental design, and reliability of the reported findings. In particular, I am not fully convinced that the current experimental evidence is sufficient to support the main conclusions of the paper. My detailed comments are provided below.

### Major Comments

#### 1. The main research question is interesting, but the experimental findings do not provide sufficiently clear answers.

The central question of this paper is whether forgetting helps LLM-based fault localization agents, depending on what information is forgotten and when forgetting occurs. This is an interesting research direction. However, the answers presented in Section 6 (Discussion) remain somewhat vague.
For example, the results indicate that adaptive reset and fixed-interval reset do not improve File Top-1 accuracy, whereas the observation-only configuration shows some improvements in certain metrics. Nevertheless, the paper does not sufficiently establish which types of forgetting are beneficial, which are ineffective, and under what conditions these effects occur.
I suggest that the authors provide a more explicit and systematic interpretation of the findings. In particular, the discussion should clearly distinguish the effects of removing dialogue history, hiding hypotheses, retaining observations, and pruning internal hypothesis pools. The conclusions should also be carefully scoped to the configurations actually evaluated rather than generalized to LLM agents more broadly.

#### 2. The experimental design contains confounding factors that make it difficult to isolate the effects of individual context management policies.

This is my most significant concern.
As described in Section 4.2, the observation-only configuration differs from the other configurations in several aspects. Besides removing dialogue and hiding previous hypotheses, it also omits the behavior interpretation, unresolved predictions, structural relations, displayed budget, and detailed provenance.
Consequently, the observed performance differences cannot be directly attributed to any particular forgetting operation. For example, the performance improvement might result from removing potentially misleading hypotheses, reducing prompt complexity, eliminating redundant information, or simply presenting a more concise input to the LLM.
Furthermore, Section 4.4 explicitly acknowledges a known prompt-growth defect in the evaluated frozen v12 implementation. Repeated unresolved ambiguities can accumulate in the behavior model and be repeatedly included in richer prompts, whereas the observation-only configuration omits this field. The authors also acknowledge that the frequency and impact of this defect have not been quantified.
This raises a serious concern about the fairness of the comparison, since the defect may systematically affect some configurations more than others.
I strongly encourage the authors to evaluate the policies using a corrected implementation and conduct additional controlled experiments that isolate individual factors. For example, the authors could separately investigate the effects of removing dialogue history, hiding hypotheses, and omitting other model fields. Otherwise, it is difficult to establish whether the reported advantages of observation-only are genuinely attributable to a particular forgetting strategy.

#### 3. The benchmark sample size and model diversity are insufficient to support broad conclusions.

The experiments use 50 issues selected from 707 unique issues in SWE-bench Lite and SWE-bench Verified, covering 12 Python repositories. Although the authors explain that the sample was selected using a round-robin strategy to avoid over-representation of large repositories, the resulting sample is relatively small and is explicitly acknowledged as not representative of either benchmark split.
Several questions therefore remain unanswered:

- Why were only 50 issues selected? Is there a statistical or methodological justification for this sample size?
- Would the conclusions remain consistent if a different set of 50 issues were selected?
- Could the findings be affected by the particular repository composition or difficulty distribution of the selected issues?
- Could the authors increase the sample size, or conduct additional sampling-based robustness analyses?
In addition, the experiments involve only two relatively small code LLMs: Qwen2.5-Coder-7B-Instruct and DeepSeek-Coder-6.7B-Instruct. Although the authors provide a rationale for selecting models of this scale, the generalizability of the findings to other LLMs remains uncertain. Context management behavior may vary substantially with model architecture, parameter scale, context-window capacity, and instruction-following ability.
The authors should consider evaluating additional models from different model families and/or larger parameter scales. At a minimum, the conclusions should be more carefully restricted to the models and experimental conditions investigated in this study.
Another concern is that all investigations use a single random seed (seed 1). The authors acknowledge that sampling variation within an issue cannot be separated from workflow effects. Given that the proposed policies can change the subsequent investigation trajectory, repeated runs with independent seeds would provide important evidence regarding the stability of the results.

#### 4. The proposed MORPH-FL framework is not sufficiently explained, particularly regarding its actual execution process and the responsibilities of individual components.

Although Section 3 provides a relatively detailed description of the framework, I still find it difficult to understand precisely how MORPH-FL operates in practice.
Figure 1 presents the overall architecture, but the diagram mainly consists of functional blocks such as Prepare, Project Portfolio, Query Role, Ground and Plan, Run and Assess, Monitor, Context Reset, and Rank. The relationships between these components and their concrete implementation mechanisms are not sufficiently clear.
For example, the manuscript does not provide a sufficiently intuitive explanation of how the four investigator roles interact, how hypotheses and probes are generated, how observations are assessed, and how the different runtime models are updated throughout an investigation.
Figure 2 introduces the internal metamodel, but its relationship with the overall workflow in Figure 1 could be explained more clearly. In particular, the authors should explain why each model and its associated elements are necessary, how they are used by the individual components, and how the proposed design decisions support the intended context management mechanisms.
I strongly recommend adding a detailed running example that demonstrates the complete execution process of MORPH-FL. The constructed example in Section 2.2 could be extended for this purpose. A step-by-step illustration showing the initial hypotheses, generated probes, grounding results, evidence updates, stagnation detection, context reset, and final ranking would make the proposed approach substantially easier to understand.

#### 5. The algorithmic descriptions and mathematical formulations require further clarification.

Several important operations and mathematical notations are not sufficiently explained.
First, Algorithm 1 uses EXTRACTBEHAVIOR as a key operation, but its concrete functionality is not adequately introduced before its use in the algorithm. Although the Behavior Model is described conceptually, the input, output, processing logic, and update mechanism of this function remain unclear. Referring readers to its implementation location in Table 13, which appears after the conclusion, does not adequately explain an important operation in the proposed algorithm. The authors should introduce and explain this operation before or alongside Algorithm 1.
Second, several mathematical formulations lack sufficient explanations of their symbols and assumptions.

- In Equation (1), the authors assign fixed weights of 0.25, 1, and 2 to different types of evidence. However, the rationale for these values is insufficiently justified. Why are these particular weights appropriate? Have they been empirically validated? Furthermore, potentially correlated observations may be accumulated independently, which could affect the reliability of the resulting hypothesis scores.
- In Equation (2), the relationship between (h) and (h') should be explicitly explained, particularly their roles in the hypothesis diversity calculation.
- In Equation (3), the meaning of (S_j) should be clearly defined before the equation is introduced.
- In Equation (5), the indicator function (\mathbf{1}[\cdot]) should be explained when it is first used.
More generally, all mathematical symbols should be defined close to their first occurrence to improve readability and avoid requiring readers to infer their meanings from subsequent equations.

#### 6. The related work comparison does not sufficiently establish the distinctive contribution of MORPH-FL.

Table 12 provides a comparison between MORPH-FL and existing approaches. However, the comparison is largely presented as a list of methods and their characteristics, rather than a systematic classification and analysis of existing research directions.
Considering that MORPH-FL combines ideas from model-driven engineering, hypothesis-driven debugging, fault localization, and LLM agent context management, the authors should organize the related work into meaningful categories and explain the relationship between each category and the proposed framework.
For example, existing approaches could be classified into LLM-based fault localization, hypothesis-driven debugging, agent memory management, context compression/reset, and model-driven runtime adaptation.
The authors should then identify what existing approaches have already addressed, what limitations remain, and which specific mechanisms introduced by MORPH-FL constitute new contributions.
At present, it is difficult to determine whether MORPH-FL provides a substantially new mechanism or primarily integrates existing concepts into a fault localization framework.

### Minor Comments

#### 1. Organization of the manuscript.

Some sections could be reorganized to make the manuscript more concise and coherent. For example, Sections 2.1, 2.2, and 2.3 are relatively short and could be integrated into a more coherent Background and Motivation section.
Sections 6 (Discussion) and 7 (Threats to Validity) also contain some overlapping discussions. The authors should consider reducing repeated explanations and improving the transition between the interpretation of findings and the discussion of validity threats.

#### 2. Presentation of experimental results.

The experimental results are mainly presented in tables. Although the tables provide detailed numerical information, additional visualizations would make the findings easier to interpret.
For example, comparisons of Top-1 accuracy, MRR, reset frequency, hypothesis pool availability, token consumption, and execution time could be presented using appropriate figures. In particular, visual comparisons of the different context policies would help readers better understand the practical implications of the findings.

#### 3. Algorithm presentation.

Algorithm 1 could be made more readable by using a consistent and concise input/output specification. For example, using "Input" and "Output" instead of "Require" and "Ensure" may improve accessibility for readers. The formatting and separation of input parameters should also be consistent throughout the manuscript.

#### 4. Figures and tables.

Some figure captions and table descriptions are overly generic. In particular, Figure 1 should provide more informative details about the actual operations and information flows of MORPH-FL. The authors should also ensure that all figures and tables provide sufficient information to be understood without repeatedly referring to the main text.

#### 5. Running example in Section 2.2.

The statement "the defaulting return is config.py:2 and the handler's return is handler.py:4" may be confusing to readers who are unfamiliar with the notation. The authors should explicitly clarify that these numbers refer to source-code line numbers, preferably by displaying line numbers in the code listing or using a clearer notation such as "config.py, line 2".

#### 6. References and citation consistency.

The reference list and in-text citations should be carefully checked for consistency with the journal's referencing style. For example, the manuscript uses Yang et al. (2024a) and Yang et al. (2024b), Xu et al. (2025a) and Xu et al. (2025b), and Wang et al. (2026a) and Wang et al. (2026b), although the corresponding references have different first authors. The authors should verify whether the alphabetical suffixes are appropriate and use author initials where necessary to distinguish different authors sharing the same surname.
Some references also appear to have incomplete or inconsistent bibliographic information, such as missing publication details or page information where applicable. A careful reference check is recommended.

#### 7. Writing and presentation quality.

The manuscript contains several lengthy and highly structured passages that could be simplified. Some descriptions and section subdivisions appear unnecessarily elaborate, which affects the overall readability. The authors should consider streamlining the presentation, reducing repetitive explanations, and adopting a more concise academic writing style.

### Overall Assessment

The paper addresses a worthwhile research question, and the MORPH-FL framework provides an interesting starting point for studying context management in LLM-based fault localization. However, the current manuscript has substantial limitations in experimental validity, methodological clarity, and the strength of the evidence supporting its main conclusions.
In particular, the confounding factors in the observation-only configuration and the known prompt-growth defect raise serious concerns about the fairness and interpretation of the experimental comparisons. Together with the limited benchmark sample and model diversity, these issues make it difficult to establish the reliability and generalizability of the main findings.
Addressing these concerns would require substantial additional experiments, a clearer methodological presentation, and potentially a reassessment of the main conclusions. Therefore, I believe that the manuscript requires more than routine revisions before it can be considered for publication.

## Attachment referenced in the source

The pasted text lists `Comments for author.docx` (19.95 kB). The DOCX was listed by filename only in the supplied material.
