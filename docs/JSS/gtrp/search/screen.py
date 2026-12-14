"""Screening decisions, gap matrix and generated LaTeX for the gap analysis (GTRP Stages 1 and 4).

Requirements (solution-independent restatements of the three claims of sec:positioning):
  R1 Epistemic separation: elements of an agent's investigation state carry a status that
     distinguishes observed facts from conjectures, set by the operation that creates them.
  R2 Per-part reset semantics: clearing or compacting the context is specified separately for
     each part of the state, with an obligation to keep recorded observations.
  R3 Joint variation: one implementation in which context policies that differ in when the
     context is reset and in what survives it are compared under matched settings.
Rubric (rated from title and abstract only; full text not read):
  F (full)    the abstract reports the property.
  P (partial) R1: hypotheses or beliefs kept apart from verified evidence, or truth/provenance
                  status on stored items, without a fixed per-element status;
              R2: per-part or per-type retention rules at compaction, folding or eviction, or
                  full observations kept outside the context;
              R3: one implementation or controlled study varying either what is shown/retained
                  or when context is cleared, but not both.
  N (none)    not reported in the title or abstract.
Rater: a single LLM rater (Claude), not yet checked by a human rater. Every evidence string
must occur verbatim (case-insensitive) in the record's abstract; the script aborts otherwise.

Outputs: screening.csv (every record, stage and decision), screening_summary.json, and
../generated/{gap_search_text,tab_gap_matrix}.tex for fill_markers.py.
"""
import csv, json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
GEN = HERE.parent / 'generated'

# rid: (family, bib key or None, R1, R2, R3, [evidence substrings of the abstract])
INCLUDED = {
    # Hypothesis-centred localization, diagnosis and repair agents
    'R1709': ('loc', 'cognigent2026', 'N', 'N', 'N', ['conducts hypothesis testing to support bug localization', 'context engineering']),
    'R1105': ('loc', 'hypodeduce2026', 'P', 'N', 'N', ['generates and evaluates competing hypotheses, integrates evidence across classes and methods']),
    'R1654': ('loc', 'hero2026', 'P', 'N', 'N', ['explicit belief-state tracking']),
    'R2372': ('loc', 'verifyrca2026', 'P', 'N', 'N', ['decouples hypothesis generation from evidence verification']),
    'R2370': ('loc', None, 'P', 'N', 'N', ['compares supporting and refuting evidence']),
    'R1525': ('loc', None, 'P', 'N', 'N', ['verifies hypothesis-evidence consistency']),
    'R1458': ('loc', None, 'P', 'N', 'N', ['records structured evidence traces, including hypotheses, verifier assessments']),
    'R997':  ('loc', 'copr2026', 'P', 'N', 'P', ['four specialized memory stores for hypothesis-driven repair', 'ablation study holding the model constant']),
    # Agents with verified, governed or status-carrying state
    'R2365': ('gov', 'vista2026', 'P', 'N', 'N', ['typed belief graph', 'explicit hypothesis trace']),
    'R1026': ('gov', 'nmic2026', 'P', 'N', 'N', ['independent truth, indeterminacy, and falsity degrees', 'visibility is separated from assertability']),
    'R2361': ('gov', 'vail2026', 'P', 'N', 'N', ['retrieval authorizes inspection, not use', 'append-only ledger keeps conflicting observations visible']),
    'R1391': ('gov', None, 'P', 'N', 'N', ['represents state as high-level beliefs']),
    'R2399': ('gov', None, 'P', 'N', 'N', ['when they should refuse to write memory']),
    'R1509': ('gov', None, 'P', 'N', 'N', ['treat observations, tool results and internal inferences as announcements']),
    # Context management with per-part retention
    'R1331': ('ctx', 'clawvm2026', 'N', 'P', 'N', ['typed pages with minimum-fidelity invariants', 'validated writeback at every lifecycle boundary']),
    'R1376': ('ctx', 'cat2026', 'N', 'P', 'N', ['stable task semantics, condensed long-term memory, and high-fidelity short-term interactions']),
    'R1641': ('ctx', 'goc2026', 'N', 'P', 'N', ['preserving the original subgraph in storage']),
    'R1745': ('ctx', 'jitforget2026', 'N', 'P', 'P', ['stores the full observation externally', 'applying the same filter later is worse']),
    'R2288': ('ctx', None, 'N', 'P', 'N', ['explicit separation between the textual dialogue history and the structured system state']),
    # Controlled comparisons of what is shown, shared or retained
    'R912':  ('cmp', 'factselection2025', 'N', 'N', 'P', ['non-monotonic over the number of used facts']),
    'R969':  ('cmp', 'contexthelp2025', 'N', 'N', 'P', ['under five prompt settings']),
    'R2126': ('cmp', 'seblackboard2026', 'N', 'N', 'P', ['within an otherwise identical multi-agent pipeline']),
    'R722':  ('cmp', 'memengine2025', 'N', 'N', 'P', ['implement abundant memory models']),
    'R1473': ('cmp', None, 'N', 'N', 'P', ['jointly ranks buffer, summary, and retrieved units under one budget']),
    'R1689': ('cmp', None, 'N', 'N', 'P', ['memory addition and deletion']),
}
FAMILY = {'loc': 'Hypothesis-centred localization, diagnosis and repair agents',
          'gov': 'Agents with verified or governed state',
          'ctx': 'Context management with per-part retention',
          'cmp': 'Controlled comparisons of what is shown, shared or retained'}
SYM = {'F': r'$\bullet$', 'P': r'$\circ$', 'N': '--'}
# Records whose abstract could not be obtained; rated on the title only and left unresolved.
UNRESOLVED = ['R2186', 'R2323', 'R2401']


def main():
    recs = {r['rid']: r for r in csv.DictReader(open(HERE / 'records.csv'))}
    extra = json.load(open(HERE / 'extra_abstracts.json'))
    abstract_read = set()
    for f in ('title_keep.txt', 'title_keep2.txt', 'title_keep3.txt'):
        abstract_read |= set(open(HERE / f).read().split())
    # Every evidence string must be a literal substring of the abstract.
    for rid, (_, _, *_r, ev) in INCLUDED.items():
        a = (recs[rid]['abstract'] or extra.get(rid, {}).get('abstract', '')).lower()
        a = re.sub(r'\s+', ' ', a)
        for e in ev:
            assert e.lower() in a, f'{rid}: evidence not in abstract: {e!r}'
        assert rid in abstract_read, rid
    rows = []
    for rid, r in recs.items():
        if rid in INCLUDED:
            fam, key, r1, r2, r3, ev = INCLUDED[rid]
            dec, stage = 'include', 'abstract'
        else:
            fam = key = ''; r1 = r2 = r3 = ''; ev = []
            stage = 'abstract' if rid in abstract_read else 'title'
            dec = 'unresolved (no abstract)' if rid in UNRESOLVED else 'exclude'
        rows.append({'rid': rid, 'title': r['title'], 'year': r['year'], 'doi': r['doi'], 'dbs': r['dbs'],
                     'searches': r['searches'], 'stage': stage, 'decision': dec, 'family': fam, 'bibkey': key or '',
                     'R1': r1, 'R2': r2, 'R3': r3, 'evidence': ' | '.join(ev), 'rater': 'LLM (single)'})
    with open(HERE / 'screening.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    log = list(csv.DictReader(open(HERE / 'search_log.csv')))
    hits = {(l['database'], l['search']): int(l['total_hits']) for l in log}
    s = {
        'date': log[0]['date_utc'][:10],
        'hits_total': sum(hits.values()),
        'hits_scopus': sum(v for (d, _), v in hits.items() if d == 'Scopus'),
        'hits_ieee': sum(v for (d, _), v in hits.items() if d == 'IEEE'),
        'unique': len(recs),
        'abstract_read': len(abstract_read),
        'included': len(INCLUDED),
        'unresolved': len(UNRESOLVED),
        'r1_full': sum(v[2] == 'F' for v in INCLUDED.values()), 'r1_part': sum(v[2] == 'P' for v in INCLUDED.values()),
        'r2_full': sum(v[3] == 'F' for v in INCLUDED.values()), 'r2_part': sum(v[3] == 'P' for v in INCLUDED.values()),
        'r3_full': sum(v[4] == 'F' for v in INCLUDED.values()), 'r3_part': sum(v[4] == 'P' for v in INCLUDED.values()),
    }
    rc = json.load(open(HERE / 'recall_index_check.json'))
    s['recall_indexed'] = sum(1 for v in rc.values() if v[0] > 0)
    s['recall_found'] = 9  # from the v2 recall check (recall_check.md); 2 of the 5 misses are not agents
    json.dump(s, open(HERE / 'screening_summary.json', 'w'), indent=1)
    print(s)

    GEN.mkdir(exist_ok=True)
    fmt = lambda n: f'{n:,}'
    text = (
        f"On {s['date']} we ran three pre-specified searches over title, abstract and keywords in Scopus and IEEE Xplore, "
        f"restricted to 2023--2026: LLM terms combined with (S1) fault localization, debugging, repair or issue-resolution terms "
        f"and context or memory terms; (S2) agent, state or memory terms and hypothesis, conjecture, epistemic, belief-state "
        f"or provenance terms; and (S3) agent terms and context reset, clearing, pruning, masking, compression, forgetting or "
        f"memory-management terms. The searches returned {fmt(s['hits_total'])} records ({fmt(s['hits_scopus'])} from Scopus, "
        f"{fmt(s['hits_ieee'])} from IEEE Xplore) and {fmt(s['unique'])} after removing duplicates. No query reached an export "
        f"limit. A first version of the queries was revised once, before screening, after a recall check: of the "
        f"{s['recall_indexed']} closest works of Table~\\ref{{tab:closest}} that these databases index, the revised queries "
        f"retrieve {s['recall_found']}, and two of the remaining five are not agents. All titles were screened, "
        f"the abstracts of the potentially relevant records were read, and {s['included']} records were rated against the three requirements "
        f"below; {s['unresolved']} records without an available abstract remain unresolved. The queries, raw exports, recall "
        f"check and per-record decisions are in the replication package.\n")
    (GEN / 'gap_search_text.tex').write_text(text)

    words = {5: 'five', 8: 'eight', 13: 'thirteen', 25: '25'}
    w = lambda n: words.get(n, str(n))
    assert s['r1_full'] == s['r2_full'] == s['r3_full'] == 0  # the prose below states this
    findings = (
        f"No rated record reports any of the three properties in full. For R1, {w(s['r1_part'])} of the {s['included']} "
        r"records report part of it. Hypothesis-centred agents keep hypotheses apart from the evidence that tests them: "
        r"HypoDeduce evaluates competing hypotheses against evidence collected across classes and methods~\citep{hypodeduce2026}, "
        r"Hero tracks an explicit belief state over competing root causes~\citep{hero2026}, and VerifyRCA decouples hypothesis "
        r"generation from a non-LLM evidence verifier~\citep{verifyrca2026}. Governed memories attach a status or provenance to "
        r"stored items, such as VISTA's typed belief graph and hypothesis trace~\citep{vista2026}, NMIC's truth, indeterminacy "
        r"and falsity degrees~\citep{nmic2026} and VAIL's append-only ledger~\citep{vail2026}. None of these abstracts reports "
        r"a status that is fixed when an element is created and that no later operation can change. "
        f"For R2, {w(s['r2_part'])} records specify retention per part of the state: ClawVM keeps typed pages with "
        r"minimum-fidelity invariants and validates writeback at compaction and reset~\citep{clawvm2026}, CAT maintains a "
        r"structured workspace for software-engineering agents~\citep{cat2026}, Graph-of-Context folds inactive episodes while "
        r"keeping the originals recoverable~\citep{goc2026}, and JIT-Forget stores full observations outside the "
        r"context~\citep{jitforget2026}. None of them distinguishes observations from conjectures in what it retains. "
        f"For R3, {w(s['r3_part'])} records compare variants within one implementation, but each varies a single dimension: "
        r"the facts or context placed in a repair prompt~\citep{factselection2025,contexthelp2025}, how agents share "
        r"state~\citep{seblackboard2026}, which memory model is used~\citep{memengine2025}, or, in JIT-Forget's delay experiment, "
        r"when the same filter is applied~\citep{jitforget2026}." "\n")
    (GEN / 'gap_findings.tex').write_text(findings)

    order = ['loc', 'gov', 'ctx', 'cmp']
    lines = [r'\begin{table*}[width=\FullWidth,pos=!htbp]',
             r'\caption{Gap matrix from the systematic search (Section~\ref{sec:gap-analysis}). R1: epistemic separation of '
             r'investigation state; R2: per-part reset semantics with preserved observations; R3: comparison of policies that '
             r'differ in when the context is reset and in what survives, within one implementation. $\bullet$: the abstract '
             r'reports the property; $\circ$: it reports part of it (rubric in the text); --: not reported in the title or '
             r'abstract. Ratings rest on abstracts, not full texts. The \tool{} row is rated by design for R1 and R2, which '
             r'runtime checks guard but no proof establishes, and by evidence for R3, which this study supplies.}\label{tab:gap-matrix}',
             r'\centering\footnotesize\setlength{\tabcolsep}{3pt}',
             r'\begin{tabular}{@{}>{\raggedright\arraybackslash}p{.27\textwidth}ccc>{\raggedright\arraybackslash}p{.52\textwidth}@{}}\toprule',
             r'Record & R1 & R2 & R3 & What the abstract reports\\\midrule']
    notes = {
        'cognigent2026': 'Bug localization from reports with hypothesis testing and context engineering; no state status or reset semantics reported',
        'hypodeduce2026': 'Competing hypotheses evaluated against evidence for method-level localization',
        'hero2026': 'Root-cause analysis as discrimination among competing hypotheses with explicit belief-state tracking',
        'verifyrca2026': 'Hypothesis generation decoupled from a non-LLM evidence verifier',
        'copr2026': 'Four memory stores for hypothesis-driven repair; ablation of the memory architecture',
        'vista2026': 'Typed belief graph, explicit hypothesis trace and verifier proof objects outside the token stream',
        'nmic2026': 'Persistent-memory calculus with truth, indeterminacy and falsity degrees and provenance',
        'vail2026': 'Append-only ledger keeps conflicting observations visible; retrieval authorizes inspection, not use',
        'clawvm2026': 'Typed state pages with minimum-fidelity invariants and validated writeback at compaction and reset',
        'cat2026': 'Structured context workspace (task semantics, condensed memory, recent interactions) for SWE agents',
        'goc2026': 'Folding compresses inactive episodes in view while the original subgraph stays in storage',
        'jitforget2026': 'Full observations stored outside the context; delaying the same filter performs worse',
        'factselection2025': 'Repair success is non-monotonic in the number of facts placed in the prompt',
        'contexthelp2025': 'Five prompt-context settings compared for LLM bug fixing',
        'seblackboard2026': 'Message passing, shared blackboard and hybrid compared within one SWE pipeline',
        'memengine2025': 'One library implementing many agent memory models',
    }
    for fam in order:
        items = [(rid, v) for rid, v in INCLUDED.items() if v[0] == fam and v[1]]
        if not items:
            continue
        lines.append(r'\multicolumn{5}{@{}l}{\emph{' + FAMILY[fam] + r'}}\\')
        for rid, (_, key, r1, r2, r3, _) in items:
            name = key.rstrip('0123456789')
            label = {'cognigent': 'CogniGent', 'hypodeduce': 'HypoDeduce', 'hero': 'Hero', 'verifyrca': 'VerifyRCA',
                     'copr': 'CoPR', 'vista': 'VISTA', 'nmic': 'NMIC', 'vail': 'VAIL', 'clawvm': 'ClawVM', 'cat': 'CAT',
                     'goc': 'Graph-of-Context', 'jitforget': 'JIT-Forget', 'factselection': 'Fact selection',
                     'contexthelp': 'When does context help?', 'seblackboard': 'SE-Blackboard', 'memengine': 'MemEngine'}[name]
            lines.append(f'{label}~\\citep{{{key}}} & {SYM[r1]} & {SYM[r2]} & {SYM[r3]} & {notes[key]}\\\\')
    lines += [r'\midrule',
              r'\tool{} (this paper) & $\bullet$ & $\bullet$ & $\bullet$ & R1 and R2 by design (I1, I4); R3 by the study of Section~\ref{sec:study}\\',
              r'\bottomrule\end{tabular}', r'\end{table*}']
    (GEN / 'tab_gap_matrix.tex').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
