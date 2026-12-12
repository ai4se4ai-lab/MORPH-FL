"""Pre-specified search strings for the gap analysis (GTRP Stages 1 and 4).

Three concept blocks are combined per search. The same logical query is rendered in the
syntax of each database. Searches cover publication years 2023-2026 (the period in which
LLM agents with managed context exist) and title, abstract and keywords.

S1  LLM agents for fault localization / debugging / repair / issue resolution that manage
    context or memory.                        -> population of the comparison (all claims)
S2  LLM agents whose memory or state distinguishes observed facts from conjectures,
    beliefs or hypotheses, or records provenance.   -> counterexample search for claim 1
S3  LLM agents that reset, clear, prune, mask or forget their context.
                                              -> counterexample search for claims 2 and 3
"""

LLM = ['"large language model*"', '"LLM"', '"LLMs"', '"language model agent*"']
AGENT = ['agent', 'agents', 'agentic']
SE_TASK = ['"fault localization"', '"fault localisation"', '"bug localization"', 'debugging',
           '"program repair"', '"issue resolution"', '"SWE-bench"']
CTX = ['"context management"', '"memory management"', '"context window"', '"context reset"',
       '"context pruning"', '"context compression"', '"observation masking"', '"working memory"',
       '"agent memory"', 'forgetting', 'summarization']
EPI = ['epistemic', 'conjecture*', '"belief state"', '"hypothesis tracking"',
       '"competing hypotheses"', 'provenance']
EPI_STATE = ['memory', '"context"', 'state']
RESET = ['"context reset"', '"memory reset"', '"context clearing"', '"clear the context"',
         '"context pruning"', '"observation masking"', '"selective forgetting"',
         '"context management"', '"history truncation"', '"context compression"']

# Protocol v2 (2026-12-06). v1 (S1 = LLM x SE_TASK x CTX; S2 = LLM x AGENT x EPI_STATE x EPI;
# S3 = LLM x AGENT x RESET; results in v1/) missed indexed closest works in the recall check
# (HiAgent, A-Mem, RepairAgent, FlexFL, SoapFL; recall_check.md). v2 widens the vocabulary:
MEM = ['memory', '"context"', 'state', 'history']
HYP = ['hypothes*', 'conjecture*', 'epistemic', '"belief state"', 'provenance']
RESET2 = RESET + ['"memory management"', '"working memory"', 'forgetting', '"context summarization"',
                  '"memory compression"', '"long-term memory"', '"memory mechanism"']

SEARCHES = {
    'S1': [LLM, SE_TASK, CTX + MEM],
    'S2': [LLM, AGENT, EPI_STATE, HYP],
    'S3': [LLM, AGENT, RESET2],
}

YEARS = (2023, 2026)


def _or(terms):
    return '(' + ' OR '.join(terms) + ')'


def scopus(sid):
    blocks = ' AND '.join(f'TITLE-ABS-KEY{_or(b)}' for b in SEARCHES[sid])
    return f'{blocks} AND PUBYEAR > {YEARS[0] - 1} AND PUBYEAR < {YEARS[1] + 1}'


def ieee(sid):
    # IEEE Xplore: "All Metadata" covers title, abstract and index terms; years are API params.
    return ' AND '.join(_or(b) for b in SEARCHES[sid])


def _acm_terms(terms):
    # ACM's parser does not take a wildcard inside a quoted phrase: expand "x*" to "x" OR "xs".
    out = []
    for t in terms:
        if t.startswith('"') and t.endswith('*"'):
            stem = t[1:-2]
            out += [f'"{stem}"', f'"{stem}s"']
        else:
            out.append(t)
    return '(' + ' OR '.join(out) + ')'


def acm(sid):
    # ACM DL field syntax for the search box (run by hand; see ACM_MANUAL.md). The date range is
    # set with the Publication Date filter, not in the query. v1 of this function emitted ACM's
    # display form "[Title: t] OR ...", which the search box does not parse as fields: the
    # 2026-12-06 manual run matched the literal word "Keywords" and is kept in ../acm/ as a failed run.
    blocks = []
    for b in SEARCHES[sid]:
        o = _acm_terms(b)
        blocks.append(f'(Title:{o} OR Abstract:{o} OR Keyword:{o})')
    return ' AND '.join(blocks)


if __name__ == '__main__':
    for s in SEARCHES:
        print(s, '\n SCOPUS:', scopus(s), '\n IEEE:', ieee(s), '\n')
