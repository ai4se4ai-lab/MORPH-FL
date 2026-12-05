"""Offline analyses of the submitted study (E0, REVISION_PLAN.md section 4). No GPU.

    python -m experiments.revision.offline e0c     # with / without the 132 reused Qwen records
    python -m experiments.revision.offline e0f     # BM25 vs Graph controls, rank by rank
    python -m experiments.revision.offline all

Outputs go to docs/JSS/revision/e0/ (small CSV + Markdown, tracked in git).
The remaining E0 analyses (a, b, d, e, g, h) need request/response traces; the UFV archive is not
reachable, so they run on the E1 seed-1 regeneration (experiments/revision/analyze.py).
"""

from __future__ import annotations

import csv
import json
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "experiments/pilot/results"
OUT = ROOT / "docs/JSS/revision/e0"
DATA = ROOT / "artifacts/revision-data/pilot50"
WORKFLOWS = ["morph", "no_forgetting", "fixed_reset", "stateless_summary"]
NAMES = dict(morph="Full adaptive", no_forgetting="Continuous", fixed_reset="Fixed reset",
             stateless_summary="Observation-only")


def scores() -> list[dict]:
    return list(csv.DictReader((PILOT / "analysis/scores.csv").open()))


def reused_keys() -> set[tuple]:
    """Pilot keys also present, with identical tokens, in the earlier full-run snapshot."""
    existing = {
        (r["instance_id"], r["variant"], r["model_id"], r["seed"], r["budget"]): r
        for r in csv.DictReader((PILOT / "existing-analysis/scores.csv").open())
    }
    keys = set()
    for r in scores():
        k = (r["instance_id"], r["variant"], r["model_id"], r["seed"], r["budget"])
        if k in existing and existing[k]["input_tokens"] == r["input_tokens"]:
            keys.add(k)
    return keys


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    f = [r for r in rows if r["function_eligible"] == "True"]
    return dict(
        n=n,
        top1=sum(int(r["top1"]) for r in rows),
        top5=round(100 * sum(int(r["top5"]) for r in rows) / n, 1) if n else None,
        mrr=round(sum(float(r["mrr"]) for r in rows) / n, 3) if n else None,
        fn_top1=sum(int(r["function_top1"] or 0) for r in f),
        fn_n=len(f),
        pools=sum(r["has_hypotheses"] == "True" for r in rows),
    )


def e0c() -> str:
    rows = scores()
    reused = reused_keys()
    assert len(reused) == 132, len(reused)
    key = lambda r: (r["instance_id"], r["variant"], r["model_id"], r["seed"], r["budget"])  # noqa: E731
    qwen = [r for r in rows if "Qwen" in r["model_id"]]
    reused_issues = {r["instance_id"] for r in qwen if key(r) in reused}
    lines = ["# E0c: Qwen results with and without the 132 reused predictions", "",
             f"Reused records: {len(reused)} = {len(reused_issues)} issues x 4 workflows "
             "(identified as the pilot keys present with identical token counts in the earlier "
             "full-run snapshot). Fresh Qwen issues: "
             f"{len({r['instance_id'] for r in qwen}) - len(reused_issues)}.", "",
             "| Subset | Workflow | n | Top-1 | Top-5 % | MRR | Fn Top-1 | Final pools |",
             "|---|---|---|---|---|---|---|---|"]
    table = []
    subsets = [("All 50 issues", lambda r: True),
               ("Fresh issues only", lambda r: r["instance_id"] not in reused_issues),
               ("Reused issues only", lambda r: r["instance_id"] in reused_issues)]
    for label, keep in subsets:
        for w in WORKFLOWS:
            s = summarize([r for r in qwen if r["variant"] == w and keep(r)])
            table.append(dict(subset=label, workflow=w, **s))
            lines.append(f"| {label} | {NAMES[w]} | {s['n']} | {s['top1']}/{s['n']} | {s['top5']}"
                         f" | {s['mrr']} | {s['fn_top1']}/{s['fn_n']} | {s['pools']}/{s['n']} |")
    lines += ["", "Paired file Top-1 (full adaptive minus comparator), Qwen:", "",
              "| Subset | Comparator | Full only | Comparator only | Difference (pp) |",
              "|---|---|---|---|---|"]
    by = defaultdict(dict)
    for r in qwen:
        by[r["instance_id"]][r["variant"]] = int(r["top1"])
    for label, keep_issue in [("All 50", lambda i: True),
                              ("Fresh only", lambda i: i not in reused_issues),
                              ("Reused only", lambda i: i in reused_issues)]:
        issues = [i for i in by if keep_issue(i)]
        for comp in WORKFLOWS[1:]:
            a = sum(by[i]["morph"] and not by[i][comp] for i in issues)
            b = sum(by[i][comp] and not by[i]["morph"] for i in issues)
            lines.append(f"| {label} (n={len(issues)}) | {NAMES[comp]} | {a} | {b} | "
                         f"{round(100 * (a - b) / len(issues), 1)} |")
    write_csv("e0c_reuse.csv", table)
    (OUT / "e0c_reuse.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def e0f() -> str:
    from experiments.revision.run import extract_python
    from morph_fl.engine import localize
    from morph_fl.evaluation.metrics import metrics

    cases = {r["instance_id"]: r for r in map(json.loads, (DATA / "cases.jsonl").open())}
    labels = {r["instance_id"]: r for r in map(json.loads, (DATA / "labels.jsonl").open())}
    saved = json.loads((PILOT / "analysis/controls.json").read_text())["scores"]
    saved = {(s["instance_id"], s["variant"]): s for s in saved}
    rows, lines = [], ["# E0f: BM25 vs Graph retrieval controls", ""]
    for iid, case in cases.items():
        with tempfile.TemporaryDirectory() as tmp:
            extract_python(DATA / "archives" / Path(case["archive"]).name, tmp)
            rank = {v: localize(Path(tmp), case["report"], case["revision"], None, v)["ranking"]
                    for v in ("bm25", "graph")}
        first_diff = next((i + 1 for i, (a, b) in enumerate(zip(rank["bm25"], rank["graph"]))
                           if a != b), None)
        row = dict(instance_id=iid, files=len(rank["bm25"]), first_differing_rank=first_diff,
                   top5_identical=rank["bm25"][:5] == rank["graph"][:5])
        for v in ("bm25", "graph"):
            m = metrics(rank[v], labels[iid]["files"])
            row[f"{v}_top1"], row[f"{v}_mrr"] = m["top1"], round(m["mrr"], 4)
            s = saved.get((iid, v))
            row[f"{v}_matches_saved"] = s is not None and s["top1"] == m["top1"] and abs(
                s["mrr"] - m["mrr"]) < 1e-9
        rows.append(row)
    n = len(rows)
    diff = [r["first_differing_rank"] for r in rows if r["first_differing_rank"]]
    lines += [
        f"Issues: {n}. Recomputed rankings match the saved control scores on "
        f"{sum(r['bm25_matches_saved'] and r['graph_matches_saved'] for r in rows)}/{n} issues.",
        f"Top-5 identical on {sum(r['top5_identical'] for r in rows)}/{n} issues (by "
        "construction: the graph ordering puts the two-hop slice of the five BM25 seeds first, "
        "in BM25 order, and the seeds are BM25 ranks 1-5).",
        f"Rankings differ somewhere on {len(diff)}/{n} issues; the first differing rank is "
        f"{min(diff) if diff else '-'} at the earliest (median "
        f"{sorted(diff)[len(diff) // 2] if diff else '-'}).",
        f"File Top-1: BM25 {sum(r['bm25_top1'] for r in rows)}/{n}, Graph "
        f"{sum(r['graph_top1'] for r in rows)}/{n}; MRR BM25 "
        f"{sum(r['bm25_mrr'] for r in rows) / n:.4f}, Graph {sum(r['graph_mrr'] for r in rows) / n:.4f}.",
        f"Issues whose patch-file rank differs between the controls: "
        f"{sum(r['bm25_mrr'] != r['graph_mrr'] for r in rows)}.",
    ]
    write_csv("e0f_controls.csv", rows)
    (OUT / "e0f_controls.md").write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


def write_csv(name: str, rows: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("e0c", e0c), ("e0f", e0f)):
        if which in (name, "all"):
            print(fn(), "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
