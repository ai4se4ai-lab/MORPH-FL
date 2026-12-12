# ACM Digital Library: manual search (v2 instructions)

The ACM DL is searched by hand (no API key). The three searches use the same concept blocks as the
Scopus and IEEE Xplore searches in `queries.py` (v2, run 2026-12-06) over title, abstract and author
keywords, with the same years (2023 to 2026).

**Failed first run (kept in `../acm/`, not merged).** The first version of this file gave ACM's
*display* form (`[Title: x] OR [Keywords: x] ...`). ACM's search box does not parse that form as
fields: it matched the word "Keywords" as text (top hits: "Beyond Keywords...", "KP-Agent: Keyword
Pruning..."), only 2-3% of each export satisfies its query, and each export stops at exactly 1,000
records. The queries below use ACM's field syntax instead.

## Steps

1. **Syntax check (one minute).** Paste `Title:("fault localization")` into the search box at
   https://dl.acm.org and run it. Every result title should contain "fault localization". If not,
   stop and tell me what ACM shows in its "Edit search" box after an Advanced Search instead.
2. Paste one query below into the search box exactly as written and run it.
3. Set the date with the **Publication Date** filter on the left: custom range, 2023 to 2026.
   (The date is no longer inside the query.) Do not restrict content type.
4. Note the number of results ACM reports. **If it is over 1,000, ACM will not export them all.**
   Narrow the Publication Date filter and export each part separately, e.g. 2023-2024, 2025,
   2026 (split further if a part is still over 1,000). The parts must add up to the total.
5. For each part: show 50 results per page, select all, **Export Citations -> BibTeX**, and repeat
   for every page. Concatenate the pages of one part into one file named
   `../acm/acm-S<n>-<years>.bib`, e.g. `acm-S1-2026.bib`, `acm-S1-2023-2025.bib`.
6. Add one row per part to `search_log.csv` (columns `date_utc,database,search,query,years,total_hits,retrieved`):
   the UTC time, `ACM`, the search id, the query, the year range, the number ACM reports, and the
   number of records in your file.
7. Run `python3 merge_acm.py ../acm/acm-S*.bib`. It re-checks every file against its query and
   refuses to merge if fewer than 80% of a file's records satisfy the query or a file holds exactly
   1,000 records. Otherwise it drops records already found in Scopus or IEEE Xplore and writes the
   rest to `acm_new.csv`, which I then screen.

The few hundred records that ACM matches only in its own full-text or index terms will fail the
local check; up to 20% is tolerated, and they are dropped, as the other databases did not search
full text.

If ACM rejects a query as too long, split its first block (the LLM terms) into two halves, run
both, and export both; `merge_acm.py` removes the duplicates.

## S1: LLM AND (localization/debugging/repair) AND (context/memory terms)

```
(Title:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents") OR Abstract:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents") OR Keyword:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents")) AND (Title:("fault localization" OR "fault localisation" OR "bug localization" OR debugging OR "program repair" OR "issue resolution" OR "SWE-bench") OR Abstract:("fault localization" OR "fault localisation" OR "bug localization" OR debugging OR "program repair" OR "issue resolution" OR "SWE-bench") OR Keyword:("fault localization" OR "fault localisation" OR "bug localization" OR debugging OR "program repair" OR "issue resolution" OR "SWE-bench")) AND (Title:("context management" OR "memory management" OR "context window" OR "context reset" OR "context pruning" OR "context compression" OR "observation masking" OR "working memory" OR "agent memory" OR forgetting OR summarization OR memory OR "context" OR state OR history) OR Abstract:("context management" OR "memory management" OR "context window" OR "context reset" OR "context pruning" OR "context compression" OR "observation masking" OR "working memory" OR "agent memory" OR forgetting OR summarization OR memory OR "context" OR state OR history) OR Keyword:("context management" OR "memory management" OR "context window" OR "context reset" OR "context pruning" OR "context compression" OR "observation masking" OR "working memory" OR "agent memory" OR forgetting OR summarization OR memory OR "context" OR state OR history))
```

## S2: LLM AND agent terms AND (memory/context/state) AND (hypothesis/epistemic/belief/provenance terms)

```
(Title:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents") OR Abstract:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents") OR Keyword:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents")) AND (Title:(agent OR agents OR agentic) OR Abstract:(agent OR agents OR agentic) OR Keyword:(agent OR agents OR agentic)) AND (Title:(memory OR "context" OR state) OR Abstract:(memory OR "context" OR state) OR Keyword:(memory OR "context" OR state)) AND (Title:(hypothes* OR conjecture* OR epistemic OR "belief state" OR provenance) OR Abstract:(hypothes* OR conjecture* OR epistemic OR "belief state" OR provenance) OR Keyword:(hypothes* OR conjecture* OR epistemic OR "belief state" OR provenance))
```

## S3: LLM AND agent terms AND (reset/clear/prune/mask/compress/forget/memory-management terms)

```
(Title:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents") OR Abstract:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents") OR Keyword:("large language model" OR "large language models" OR "LLM" OR "LLMs" OR "language model agent" OR "language model agents")) AND (Title:(agent OR agents OR agentic) OR Abstract:(agent OR agents OR agentic) OR Keyword:(agent OR agents OR agentic)) AND (Title:("context reset" OR "memory reset" OR "context clearing" OR "clear the context" OR "context pruning" OR "observation masking" OR "selective forgetting" OR "context management" OR "history truncation" OR "context compression" OR "memory management" OR "working memory" OR forgetting OR "context summarization" OR "memory compression" OR "long-term memory" OR "memory mechanism") OR Abstract:("context reset" OR "memory reset" OR "context clearing" OR "clear the context" OR "context pruning" OR "observation masking" OR "selective forgetting" OR "context management" OR "history truncation" OR "context compression" OR "memory management" OR "working memory" OR forgetting OR "context summarization" OR "memory compression" OR "long-term memory" OR "memory mechanism") OR Keyword:("context reset" OR "memory reset" OR "context clearing" OR "clear the context" OR "context pruning" OR "observation masking" OR "selective forgetting" OR "context management" OR "history truncation" OR "context compression" OR "memory management" OR "working memory" OR forgetting OR "context summarization" OR "memory compression" OR "long-term memory" OR "memory mechanism"))
```

