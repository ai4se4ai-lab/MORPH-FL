"""E9: direct LLM reranking baseline (exploratory, post hoc; added in the third review round).

One request per issue: the report plus the agent's 20-file candidate pool, built exactly as the
controller builds it (BM25 seeds, 2-hop slice, BM25 order). Each pool file is shown with the
same 40-line excerpt the agent sees (source_window). The model returns a ranked list of pool
files; that order is followed by the rest of the repository in BM25 order. No hypotheses,
probes, monitor or resets. An unusable reply falls back to BM25 and is recorded.

Excerpts are added in pool order until the request would leave fewer than MAX_NEW tokens of
the 16,384-token context; every pool path is listed either way, so a file without an excerpt
can still be ranked by its path.
"""

from __future__ import annotations

import json
import re
import time

from morph_fl.inference.local import BudgetExceeded
from morph_fl.program_analysis import analyze_python
from morph_fl.program_analysis.retrieval import bm25
from morph_fl.search.config import SearchConfig
from morph_fl.search.controller import source_window
from morph_fl.transformations import compose_slice

MAX_NEW = 1536
MARGIN = 64
SYSTEM = (
    "You are a fault-localization assistant. Given a bug report and candidate source files, "
    "rank the files by how likely each is to need a change that fixes the bug."
)
INSTRUCTION = (
    "Return only a JSON object of the form "
    '{"files": ["path", ...], "functions": ["path::Qualified.name", ...]}. '
    '"files" ranks candidate paths, most likely first, using only paths from the list above. '
    '"functions" optionally names up to five functions or methods most likely to change.'
)


def pool(system, report: str, size: int | None = None) -> tuple[list[str], list[str]]:
    """(BM25 ranking, candidate pool); identical to LocalizationController.run."""
    size = size or SearchConfig().candidate_count
    ranking = bm25(report, system.sources)
    seeds = ranking[: min(5, len(ranking))]
    expanded = set(compose_slice(system, seeds))
    candidates = list(dict.fromkeys(seeds + [p for p in ranking if p in expanded] + ranking))
    return ranking, candidates[:size]


def messages(report: str, candidates, excerpts: dict, rank_of: dict) -> list[dict]:
    listing = "\n".join(f"- {p} (retrieval rank {rank_of[p]})" for p in candidates)
    shown = "\n\n".join(f"### {p}\n{excerpts[p]}" for p in candidates if p in excerpts)
    user = (
        f"Bug report:\n{report}\n\nCandidate files:\n{listing}\n\n"
        f"Source excerpts (numbered lines):\n\n{shown}\n\n{INSTRUCTION}"
    )
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def build(system, report: str, count_tokens, context: int, width: int | None = None):
    """Messages with as many excerpts as fit; returns (messages, ranking, candidates, shown)."""
    width = width or SearchConfig().source_lines
    ranking, candidates = pool(system, report)
    rank_of = {p: i + 1 for i, p in enumerate(ranking)}
    windows = {p: source_window(system.sources[p], report, width, p) for p in candidates}
    limit = context - MAX_NEW - MARGIN
    excerpts: dict[str, str] = {}
    for path in candidates:
        trial = excerpts | {path: windows[path]}
        if count_tokens(messages(report, candidates, trial, rank_of)) > limit:
            break
        excerpts = trial
    return messages(report, candidates, excerpts, rank_of), ranking, candidates, len(excerpts)


def parse(text: str, candidates) -> tuple[list[str], list[str], str]:
    """(files in model order, functions, status); status is ok, partial or invalid."""
    allowed = set(candidates)
    data = None
    for match in re.finditer(r"\{", text or ""):
        try:
            data, _ = json.JSONDecoder().raw_decode(text[match.start() :])
        except json.JSONDecodeError:
            continue
        if isinstance(data, dict) and isinstance(data.get("files"), list):
            break
        data = None
    if data is None:
        return [], [], "invalid"
    files = [p for p in dict.fromkeys(str(x).strip() for x in data["files"]) if p in allowed]
    functions = [
        f
        for f in dict.fromkeys(str(x).strip() for x in data.get("functions") or [])
        if "::" in f and f.split("::")[0] in allowed
    ]
    if not files:
        return [], functions, "invalid"
    unknown = len(data["files"]) - len(files)
    return files, functions, "ok" if unknown == 0 else "partial"


def final_ranking(files, ranking) -> list[str]:
    return list(dict.fromkeys(files + ranking))


def run_case(root, case: dict, backend) -> dict:
    """One reranking request; the returned fields mirror compact() where they overlap."""
    started = time.monotonic()
    system = analyze_python(root, case["revision"])
    msgs, ranking, candidates, shown = build(
        system,
        case["report"],
        lambda m: backend.count_tokens(backend.render(m)),
        backend.context,
    )
    previous = getattr(backend, "text_mode", False)
    backend.text_mode = True
    text, error = None, None
    try:
        _, text = backend.ask(msgs, backend.context, max_new=MAX_NEW)
    except BudgetExceeded as exc:
        error = str(exc)
    finally:
        backend.text_mode = previous
    files, functions, status = parse(text, candidates) if text else ([], [], "invalid")
    return dict(
        ranking=final_ranking(files, ranking)[:50],
        function_ranking=functions,
        hypotheses=[],
        llm_files=files,
        parse_status=status,
        fallback=not files,
        error=error,
        pool=candidates,
        pool_excerpts=shown,
        response=(text or "")[:4000],
        input_tokens=backend.input_tokens,
        output_tokens=backend.output_tokens,
        seconds=time.monotonic() - started,
        call=getattr(backend, "last_call", None),
    )
