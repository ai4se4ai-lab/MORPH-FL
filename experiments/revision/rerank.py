"""E0g and E0h: offline re-ranking of saved runs (REVISION_PLAN.md section 4, E0).

    python -m experiments.revision.rerank ROWS_DIR... [--out docs/JSS/revision/e0]

E0g (R4-5) rescores every saved hypothesis under alternative Eq. 1 weights and reranks the files.
E0h (R2-8) reranks the observation-only runs (and, for contrast, every policy) by BM25 alone and
by the part of the pool that received at least one conclusive assessment, which shows how much
the hypotheses that are withheld from requests still shape the final ranking.

The final ranking of a run is the BM25 order re-sorted by the best hypothesis score per file;
files without a hypothesis score -1 (controller.py). The BM25 order is recomputed from the
pilot50 archives, and a rerank with the published weights must reproduce the saved ranking.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import tempfile
from collections import defaultdict
from pathlib import Path

from experiments.revision.analyze import cluster_bootstrap, load

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "artifacts/revision-data/pilot50"
OUT = ROOT / "docs/JSS/revision/e0"
# Eq. 1 weights by assessment scope: (source presence, static structure, dynamic prediction).
PUBLISHED = (0.25, 1.0, 2.0)
WEIGHTS = {
    "published (0.25, 1, 2)": PUBLISHED,
    "uniform (1, 1, 1)": (1.0, 1.0, 1.0),
    "(0.5, 1, 2)": (0.5, 1.0, 2.0),
    "(0.25, 1, 4)": (0.25, 1.0, 4.0),
    "no source presence (0, 1, 2)": (0.0, 1.0, 2.0),
}
SCOPES = ("source_presence_only", "static_structure_only", "causal_prediction")
NAMES = dict(
    morph="Full adaptive",
    no_forgetting="Continuous",
    fixed_reset="Fixed reset",
    stateless_summary="Observation-only",
)


def rescore(row: dict, weights: tuple[float, float, float], only_assessed: bool = False):
    """Hypothesis scores of a saved run under other weights: {hypothesis id: (path, score)}."""
    w = dict(zip(SCOPES, weights))
    score, assessed = defaultdict(float), set()
    for a in row.get("assessments") or []:
        if a["verdict"] == "inconclusive":
            continue
        assessed.add(a["hypothesis_id"])
        score[a["hypothesis_id"]] += w[a["scope"]] * (1 if a["verdict"] == "supports" else -1)
    return {
        h["id"]: (h["path"], score[h["id"]])
        for h in row.get("hypotheses") or []
        if not only_assessed or h["id"] in assessed
    }


def rerank(bm25: list[str], hypotheses: dict) -> list[str]:
    if not hypotheses:
        return list(bm25)
    best: dict[str, float] = {}
    for path, s in hypotheses.values():
        best[path] = max(best.get(path, s), s)
    order = {p: i for i, p in enumerate(bm25)}
    return sorted(bm25, key=lambda p: (-best.get(p, -1), order[p]))


def file_metrics(ranking: list[str], gold: list[str]) -> tuple[int, float]:
    hits = [i + 1 for i, p in enumerate(ranking) if p in set(gold)]
    return (int(bool(hits) and hits[0] == 1), 1 / hits[0] if hits else 0.0)


def bm25_rankings(data: Path = DATA) -> dict[str, list[str]]:
    from experiments.revision.run import extract_python
    from morph_fl.engine import localize

    out = {}
    for case in map(json.loads, (data / "cases.jsonl").open()):
        with tempfile.TemporaryDirectory() as tmp:
            extract_python(data / "archives" / Path(case["archive"]).name, tmp)
            out[case["instance_id"]] = localize(
                Path(tmp), case["report"], case["revision"], None, "bm25"
            )["ranking"]
    return out


def gold_files(data: Path = DATA) -> dict[str, list[str]]:
    return {r["instance_id"]: r["files"] for r in map(json.loads, (data / "labels.jsonl").open())}


def check(rows, bm25) -> tuple[int, int]:
    """Rows whose saved ranking (first 50) the published-weight rerank reproduces."""
    ok = 0
    for r in rows:
        again = rerank(bm25[r["instance_id"]], rescore(r, PUBLISHED))
        ok += again[: len(r["ranking"])] == r["ranking"]
    return ok, len(rows)


def paired(rows, gold, bm25, ranker) -> list[dict]:
    """Per row: saved Top-1/MRR vs the alternative ranking's."""
    out = []
    for r in rows:
        top1, mrr = file_metrics(ranker(r, bm25[r["instance_id"]]), gold[r["instance_id"]])
        out.append(dict(r=r, top1=top1, mrr=mrr))
    return out


def summarize(label: str, model: str, variant: str, items: list[dict]) -> dict:
    base = [i["r"]["top1"] for i in items]
    alt = [i["top1"] for i in items]
    by_repo = defaultdict(list)
    for i in items:
        by_repo[i["r"]["repo"]].append(i["top1"] - i["r"]["top1"])
    mean, lo, hi = cluster_bootstrap(dict(by_repo))
    return dict(
        model=model,
        policy=NAMES.get(variant, variant),
        ranking=label,
        n=len(items),
        top1_saved=round(100 * statistics.mean(base), 1),
        top1=round(100 * statistics.mean(alt), 1),
        diff_pp=round(100 * mean, 1),
        ci=f"[{100 * lo:.1f}, {100 * hi:.1f}]",
        changed=sum(a != b for a, b in zip(base, alt)),
        mrr=round(statistics.mean(i["mrr"] for i in items), 3),
    )


def table(rows_out: list[dict]) -> list[str]:
    cols = list(rows_out[0])
    return [
        "| " + " | ".join(cols) + " |",
        "|" + "---|" * len(cols),
        *("| " + " | ".join(str(r[c]) for c in cols) + " |" for r in rows_out),
    ]


def write_csv(path: Path, rows_out: list[dict]) -> None:
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)


def report(rows: list[dict], bm25: dict, gold: dict, out: Path, source: str) -> str:
    out.mkdir(parents=True, exist_ok=True)
    ok, n = check(rows, bm25)
    scopes = defaultdict(int)
    for r in rows:
        for a in r.get("assessments") or []:
            scopes[(a["scope"], a["verdict"])] += 1
    groups = defaultdict(list)
    for r in rows:
        groups[(r["model"], r["variant"])].append(r)
    g_rows, h_rows = [], []
    for (model, variant), group in sorted(groups.items()):
        for label, w in WEIGHTS.items():
            if w == PUBLISHED:
                continue
            items = paired(group, gold, bm25, lambda r, b, w=w: rerank(b, rescore(r, w)))
            g_rows.append(summarize(label, model, variant, items))
        for label, ranker in (
            ("BM25 only (pool ignored)", lambda r, b: list(b)),
            (
                "assessed hypotheses only",
                lambda r, b: rerank(b, rescore(r, PUBLISHED, only_assessed=True)),
            ),
        ):
            h_rows.append(summarize(label, model, variant, paired(group, gold, bm25, ranker)))
    write_csv(out / "e0g_weights.csv", g_rows)
    write_csv(out / "e0h_hidden_pool.csv", h_rows)
    conclusive = {k: v for k, v in scopes.items() if k[1] != "inconclusive"}
    lines = [
        "# E0g: sensitivity of the Eq. 1 weights (R4-5)",
        "",
        f"Source: {source} ({n} runs). A rerank with the published weights reproduces the saved "
        f"ranking on {ok}/{n} runs.",
        "",
        "Assessments by scope and verdict: "
        + ", ".join(f"{s} {v}: {c}" for (s, v), c in sorted(scopes.items()))
        + ".",
        "Dynamic predictions with a conclusive verdict: "
        f"{sum(c for (s, v), c in conclusive.items() if s == 'causal_prediction')} — the dynamic "
        "weight therefore cannot change any ranking in these runs; only the ratio of the "
        "source-presence and static-structure weights matters.",
        "",
        "Diff = alternative minus published, file Top-1 in percentage points, 95% "
        "repository-cluster bootstrap interval; changed = runs whose Top-1 outcome flips.",
        "",
        *table(g_rows),
        "",
        "# E0h: how much the withheld pool shapes the ranking (R2-8)",
        "",
        "Rankings recomputed (1) by BM25 alone, ignoring the hypothesis pool, and (2) from the "
        "hypotheses that received at least one conclusive assessment only. Diff = alternative "
        "minus the saved ranking.",
        "",
        *table(h_rows),
        "",
    ]
    text = "\n".join(lines)
    (out / "e0g_e0h.md").write_text(text)
    return text


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rows", nargs="+", type=Path)
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--experiment", default=None, help="keep only rows of this experiment")
    a = p.parse_args(argv)
    rows = [
        r
        for r in load(a.rows)
        if r.get("variant") in NAMES and (a.experiment is None or r["experiment"] == a.experiment)
    ]
    exps = sorted({r["experiment"] for r in rows})
    print(report(rows, bm25_rankings(), gold_files(), a.out, ", ".join(exps)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
