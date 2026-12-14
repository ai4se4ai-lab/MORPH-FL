"""Step-by-step replay of the confirmatory runs from their audit logs (no new LLM run).

    python -m experiments.revision.replay [--out docs/JSS/revision/replay] [--jobs 8]

For every E6 run, the hash-linked audit log records each request, response, grounded hypothesis,
assessment and reset in order. Replaying these events gives the hypothesis pool, with scores,
after every request. From it the script rebuilds the file ranking of the controller (best live
hypothesis score per file, files without a hypothesis at -1, BM25 order breaking ties) and
checks that the replayed final ranking reproduces the saved first file of every run.

It then reports, per LLM and policy:

* rank movement: how the first file of each run relates to the LLM-free BM25 ranking
  (promotions of a lower-ranked patch file, displacements of a correct BM25 first file), the
  BM25 rank of the patch files, and whether the 20-file candidate pool contains one;
* scoring ablations at the end of the run: the published score, positive scores only, no
  assessment at all (every live hypothesis scores 0) and proposal order;
* a single-request reference: the ranking after the first request, with the files of the
  first response in the order the LLM proposed them;
* anytime accuracy: file Top-1 after k requests, after t seconds of LLM time and after a given
  number of tokens, so that policies can be compared at equal calls, time or tokens.

The anytime figures are prefixes of the actual runs. A run stopped after k requests would have
seen the same first k requests except for the displayed remaining budget.
"""

from __future__ import annotations

import argparse
import json
import tarfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from experiments.revision.analyze import EXCLUDED, cluster_bootstrap, mcnemar_exact
from experiments.revision.analyze import table as _table
from experiments.revision.analyze import write as _write


def table(rows: list[dict]) -> str:
    return "\n".join(_table(rows, list(rows[0]))) if rows else ""


def write(path: Path, rows: list[dict]) -> None:
    _write(path.parent, path.stem, rows)

ROOT = Path(__file__).resolve().parents[2]
FETCHED = ROOT / "hpc/fetched"
LABELS = ROOT / "artifacts/revision-data/confirm250/labels.jsonl"
OUT = ROOT / "docs/JSS/revision/replay"
POLICIES = ["no_forgetting", "morph", "fixed_reset", "stateless_summary", "cell_D0H0I0P0R0"]
LABEL = {
    "no_forgetting": "Continuous",
    "morph": "Full adaptive",
    "fixed_reset": "Fixed reset",
    "stateless_summary": "Observation-only",
    "cell_D0H0I0P0R0": "O*",
}
MODELS = {"qwen7b": "Qwen", "deepseek7b": "DeepSeek"}
POOL = 20
K_STEPS = list(range(1, 17))
T_STEPS = [15, 30, 45, 60, 90, 120, 180]
TOKEN_STEPS = [8000, 16000, 24000, 32000]
T_FINE = list(range(0, 181, 5))
RULES = ["published", "positive_only", "no_assessment", "proposal_order"]


def weight(scope: str) -> float:
    """Eq. 1 weights by assessment scope (execution never conclusive in this study)."""
    return {"source_presence_only": 0.25, "static_structure_only": 1.0}.get(scope, 2.0)


def controls() -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """BM25 and graph rankings (top 50 files) per confirmation issue."""
    bm25, graph = {}, {}
    for f in FETCHED.glob("*/runs/e6-full__e6_controls*/tasks/*/out/rows.jsonl"):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r.get("smoke") or r["instance_id"] in EXCLUDED:
                continue
            (bm25 if r["variant"] == "bm25" else graph)[r["instance_id"]] = r["ranking"]
    return bm25, graph


def e6_rows() -> list[tuple[str, dict]]:
    seen: dict[str, tuple[str, dict]] = {}
    for f in sorted(FETCHED.glob("*/runs/e6-full__e6__*/tasks/*/out/rows.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("smoke") or r["instance_id"] in EXCLUDED:
                    continue
                seen.setdefault(json.dumps(r["key"]), (str(f), r))
    return list(seen.values())


def snapshots(events: list[dict]) -> list[dict]:
    """Pool state after each request: {hypothesis id: [path, score, order]}, in request order.

    The state after request k is taken just before request k + 1 is sent, and at the end."""
    pool: dict[str, list] = {}
    order = 0
    states: list[dict] = []
    requests = 0
    for e in events:
        t = e.get("type")
        if t == "agent_request":
            if requests:
                states.append({k: [v[0], v[1], v[2], list(v[3])] for k, v in pool.items()})
            requests += 1
        elif t == "hypothesis":
            h = e["hypothesis"]
            if h["id"] not in pool:
                path = h.get("path") or (h.get("locations") or [{}])[0].get("path")
                pool[h["id"]] = [path, 0.0, order, []]
                order += 1
            symbols = pool[h["id"]][3]
            for loc in h.get("locations") or []:
                if loc.get("symbol"):
                    f = f"{loc.get('path')}::{loc['symbol']}"
                    if f not in symbols:
                        symbols.append(f)
        elif t == "assessment":
            h = pool.get(e["hypothesis_id"])
            if h is not None:
                sign = {"supports": 1, "contradicts": -1}.get(e["verdict"], 0)
                h[1] += sign * weight(e["scope"])
        elif t == "reset":
            retained = {i for ids in (e.get("retained") or {}).values() for i in ids}
            for hid in list(pool):
                if hid not in retained:
                    del pool[hid]
    if requests:
        states.append({k: [v[0], v[1], v[2], list(v[3])] for k, v in pool.items()})
    return states


def first_function(state: dict) -> str | None:
    """First entry of the function ranking: enclosing symbols of live hypotheses by score,
    ties in pool order, locations in the order given."""
    for _, _, _, symbols in sorted(state.values(), key=lambda v: (-v[1], v[2])):
        if symbols:
            return symbols[0]
    return None


def first_file(state: dict, key: dict[str, float], rule: str) -> str:
    """First file of the controller's ranking under a scoring rule."""
    best: dict[str, float] = {}
    first_seen: dict[str, int] = {}
    for path, score, order, _ in state.values():
        if rule == "positive_only" and score <= 0:
            continue
        s = 0.0 if rule in ("no_assessment", "proposal_order") else score
        best[path] = max(best.get(path, -1e9), s)
        first_seen[path] = min(first_seen.get(path, 10**9), order)
    files = set(key) | set(best)
    if rule == "proposal_order" and best:
        return min(best, key=lambda p: first_seen[p])
    return min(files, key=lambda p: (-best.get(p, -1.0), key.get(p, 10**6)))


def replay(args: tuple) -> dict:
    path, row, bm25, graph, targets, functions = args
    archive = Path(path).parent / row["evidence_archive"]
    with tarfile.open(archive) as t:
        audit = next(n for n in t.getnames() if n.endswith("audit.jsonl"))
        events = [json.loads(line)["event"] for line in t.extractfile(audit)]
    states = snapshots(events)
    # Tie-break key in BM25 order: the BM25 top 50, then neighborhood files in graph order
    # (graph order is BM25 order within the neighborhood).
    key = {p: i for i, p in enumerate(bm25)}
    for i, p in enumerate(graph):
        key.setdefault(p, 1000 + i)
    target = set(targets)
    reqs = row.get("requests") or []
    secs, toks = [], []
    s = tk = 0.0
    for q in reqs:
        s += q.get("llm_seconds") or 0.0
        tk += (q.get("input_tokens") or 0) + (q.get("output_tokens") or 0)
        secs.append(s)
        toks.append(tk)
    n = len(states)
    final = states[-1] if states else {}
    out = dict(
        model=row["model"],
        variant=row["variant"],
        instance=row["instance_id"],
        repo=row["repo"],
        seed=row["seed"],
        top1=row["top1"],
        saved_first=(row["ranking"] or [None])[0],
        requests=n,
        consistent=len(reqs) == n,
    )
    out["replayed_first"] = first_file(final, key, "published") if states else bm25[0]
    for rule in RULES:
        out[f"final_{rule}"] = int(first_file(final, key, rule) in target) if states else int(
            bm25[0] in target
        )
    first = states[0] if states else {}
    out["single_request"] = int(first_file(first, key, "proposal_order") in target) if first else int(
        bm25[0] in target
    )
    out["single_request_published"] = (
        int(first_file(first, key, "published") in target) if first else int(bm25[0] in target)
    )
    out["by_k"] = [
        int(first_file(states[min(k, n) - 1], key, "published") in target) if n else int(bm25[0] in target)
        for k in K_STEPS
    ]

    def at(limit: float, cum: list[float]) -> int:
        idx = max((i for i, c in enumerate(cum) if c <= limit), default=-1)
        if idx < 0 or not states:
            return int(bm25[0] in target)
        return int(first_file(states[min(idx, n - 1)], key, "published") in target)

    out["by_t"] = [at(t, secs) for t in T_STEPS]
    out["by_tokens"] = [at(t, toks) for t in TOKEN_STEPS]
    out["by_t_fine"] = [at(t, secs) for t in T_FINE]
    # Function Top-1 (function-eligible issues only): saved, replayed, first request, by k.
    if row.get("function_eligible"):
        fset = set(functions)
        out["fn_saved"] = row.get("function_top1")
        out["fn_replayed_first"] = first_function(final) if states else None
        out["fn_saved_first"] = (row.get("function_ranking") or [None])[0]
        out["fn_by_k"] = [
            int(first_function(states[min(k, n) - 1]) in fset) if n else 0 for k in K_STEPS
        ]
    # Rank movement against the LLM-free BM25 ranking.
    pool = graph[:POOL]
    out["bm25_hit"] = int(bm25[0] in target)
    ranks = [i + 1 for i, p in enumerate(bm25) if p in target]
    out["bm25_rank"] = ranks[0] if ranks else None
    pool_ranks = [i + 1 for i, p in enumerate(pool) if p in target]
    out["pool_rank"] = pool_ranks[0] if pool_ranks else None
    first_path = out["saved_first"]
    out["first_bm25_rank"] = (bm25.index(first_path) + 1) if first_path in bm25 else None
    out["first_in_pool"] = first_path in pool
    out["hyp_paths_in_pool"] = all(v[0] in pool for st in states for v in st.values())
    return out


def rate(xs) -> float:
    xs = list(xs)
    return 100 * sum(xs) / len(xs) if xs else float("nan")


def paired(rows_a: list[dict], rows_b: list[dict], f) -> dict:
    """Paired difference (a - b) with a repository-cluster interval and McNemar counts."""
    b_by = {(r["instance"], r["seed"]): r for r in rows_b}
    units: dict[str, list[float]] = defaultdict(list)
    wins = losses = 0
    for r in rows_a:
        o = b_by.get((r["instance"], r["seed"]))
        if o is None:
            continue
        d = f(r) - f(o)
        units[r["repo"]].append(d)
        wins += d > 0
        losses += d < 0
    m, lo, hi = cluster_bootstrap(units)
    return dict(diff=100 * m, low=100 * lo, high=100 * hi, wins=wins, losses=losses,
                p=mcnemar_exact(wins, losses))


def fmt(x: float) -> str:
    return f"{x:+.1f}"


def report(runs: list[dict], out: Path) -> str:
    by = defaultdict(list)
    for r in runs:
        by[(r["model"], r["variant"])].append(r)
    md = ["# Step-by-step replay of the confirmatory runs (E6, audit logs, no new LLM run)\n"]
    md.append(
        f"Runs replayed: {len(runs)}. Replayed final first file equals the saved one in "
        f"{sum(r['replayed_first'] == r['saved_first'] for r in runs)} runs; request counts "
        f"match in {sum(r['consistent'] for r in runs)}; every hypothesis file lies in the "
        f"20-file pool in {sum(r['hyp_paths_in_pool'] for r in runs)} runs.\n"
    )
    # Candidate pool and BM25 ranks (issue level, model independent).
    issues = {}
    for r in runs:
        issues[r["instance"]] = r
    n = len(issues)
    md.append("## Candidate pool and BM25 ranks of the patch files (249 issues)\n")
    pr = [r["pool_rank"] for r in issues.values()]
    br = [r["bm25_rank"] for r in issues.values()]
    rows = [
        dict(measure="patch file at BM25 rank 1", issues=sum(b == 1 for b in br)),
        dict(measure="patch file at BM25 rank 2-4", issues=sum(b is not None and 2 <= b <= 4 for b in br)),
        dict(measure="patch file at BM25 rank 5-20", issues=sum(b is not None and 5 <= b <= 20 for b in br)),
        dict(measure="patch file in the 20-file pool", issues=sum(p is not None for p in pr)),
        dict(measure="patch file among the first 4 pool files", issues=sum(p is not None and p <= 4 for p in pr)),
        dict(measure="no patch file in the pool", issues=sum(p is None for p in pr)),
        dict(measure="issues", issues=n),
    ]
    md.append(table(rows))
    write(out / "pool_recall.csv", rows)

    # Rank movement against BM25.
    md.append("\n## Rank movement against the BM25 first file (runs)\n")
    rows = []
    for model in MODELS:
        for v in POLICIES:
            rs = by[(model, v)]
            rows.append(dict(
                llm=MODELS[model], policy=LABEL[v], runs=len(rs),
                top1=f"{rate(r['top1'] for r in rs):.1f}",
                promoted=sum(r["top1"] and not r["bm25_hit"] for r in rs),
                displaced=sum(r["bm25_hit"] and not r["top1"] for r in rs),
                kept=sum(r["bm25_hit"] and r["top1"] for r in rs),
                both_miss=sum(not r["bm25_hit"] and not r["top1"] for r in rs),
                first_is_bm25_first=f"{rate(r['first_bm25_rank'] == 1 for r in rs):.1f}",
                promoted_from_rank_2_4=sum(
                    r["top1"] and not r["bm25_hit"] and r["bm25_rank"] and r["bm25_rank"] <= 4 for r in rs
                ),
            ))
    md.append(table(rows))
    write(out / "rank_movement.csv", rows)

    # Scoring ablations and the single-request reference.
    md.append("\n## File Top-1 under alternative ranking rules (offline, same runs)\n")
    rows = []
    for model in MODELS:
        for v in POLICIES:
            rs = by[(model, v)]
            rows.append(dict(
                llm=MODELS[model], policy=LABEL[v],
                published=f"{rate(r['final_published'] for r in rs):.1f}",
                positive_only=f"{rate(r['final_positive_only'] for r in rs):.1f}",
                no_assessment=f"{rate(r['final_no_assessment'] for r in rs):.1f}",
                proposal_order=f"{rate(r['final_proposal_order'] for r in rs):.1f}",
                first_request_published=f"{rate(r['single_request_published'] for r in rs):.1f}",
                first_response_order=f"{rate(r['single_request'] for r in rs):.1f}",
            ))
    md.append(table(rows))
    write(out / "ranking_rules.csv", rows)

    # Paired contrasts for the key ablations (observation-only and continuous).
    md.append("\n## Paired contrasts (pp, 95% repository-cluster interval, wins/losses)\n")
    rows = []
    for model in MODELS:
        obs, cont = by[(model, "stateless_summary")], by[(model, "no_forgetting")]
        for name, a, b, fa, fb in [
            ("obs-only: published - no assessment", obs, obs, "final_published", "final_no_assessment"),
            ("obs-only: published - first request", obs, obs, "final_published", "single_request"),
            ("obs-only: published - first request (published rule)", obs, obs, "final_published",
             "single_request_published"),
            ("continuous: published - no assessment", cont, cont, "final_published", "final_no_assessment"),
            ("continuous: published - first request", cont, cont, "final_published", "single_request"),
            ("obs-only - continuous, no assessment", obs, cont, "final_no_assessment", "final_no_assessment"),
            ("obs-only - continuous, first request", obs, cont, "single_request", "single_request"),
        ]:
            pa = {(r["instance"], r["seed"]): r for r in a}
            pb = {(r["instance"], r["seed"]): r for r in b}
            units: dict[str, list[float]] = defaultdict(list)
            w = l = 0
            for k, ra in pa.items():
                rb = pb.get(k)
                if rb is None:
                    continue
                d = ra[fa] - rb[fb]
                units[ra["repo"]].append(d)
                w += d > 0
                l += d < 0
            m, lo, hi = cluster_bootstrap(units)
            rows.append(dict(llm=MODELS[model], contrast=name, diff=fmt(100 * m),
                             interval=f"[{100 * lo:.1f}, {100 * hi:.1f}]", wins=w, losses=l,
                             p=f"{mcnemar_exact(w, l):.3g}"))
    md.append(table(rows))
    write(out / "ablation_contrasts.csv", rows)

    # Anytime accuracy.
    for name, steps, field in [
        ("requests", K_STEPS, "by_k"),
        ("LLM seconds", T_STEPS, "by_t"),
        ("tokens", TOKEN_STEPS, "by_tokens"),
    ]:
        md.append(f"\n## File Top-1 after a given number of {name} (prefix of each run)\n")
        rows = []
        for model in MODELS:
            for v in POLICIES:
                rs = by[(model, v)]
                row = dict(llm=MODELS[model], policy=LABEL[v])
                for i, s in enumerate(steps):
                    row[str(s)] = f"{rate(r[field][i] for r in rs):.1f}"
                rows.append(row)
        md.append(table(rows))
        write(out / f"anytime_{field}.csv", rows)
    fn = [r for r in runs if "fn_by_k" in r]
    md.append(
        f"\n## Function Top-1 after k requests (function-eligible runs; replayed first function "
        f"equals the saved one in {sum(r['fn_replayed_first'] == r['fn_saved_first'] for r in fn)} "
        f"of {len(fn)})\n"
    )
    rows = []
    for model in MODELS:
        for v in POLICIES:
            rs = [r for r in fn if r["model"] == model and r["variant"] == v]
            row = dict(llm=MODELS[model], policy=LABEL[v], saved=f"{rate(r['fn_saved'] for r in rs):.1f}")
            for i, s in enumerate(K_STEPS):
                if s in (1, 2, 3, 5, 8, 16):
                    row[str(s)] = f"{rate(r['fn_by_k'][i] for r in rs):.1f}"
            rows.append(row)
    md.append(table(rows))
    write(out / "anytime_function.csv", rows)
    # Paired anytime contrasts at equal calls and equal time.
    md.append("\n## Observation-only minus continuous at equal requests or equal LLM time\n")
    rows = []
    for model in MODELS:
        obs, cont = by[(model, "stateless_summary")], by[(model, "no_forgetting")]
        for name, field, steps in [("requests", "by_k", K_STEPS), ("seconds", "by_t", T_STEPS)]:
            for i, s in enumerate(steps):
                if field == "by_k" and s not in (1, 3, 5, 8, 16):
                    continue
                c = paired(obs, cont, lambda r, i=i, field=field: r[field][i])
                rows.append(dict(llm=MODELS[model], budget=f"{s} {name}", diff=fmt(c["diff"]),
                                 interval=f"[{c['low']:.1f}, {c['high']:.1f}]",
                                 wins=c["wins"], losses=c["losses"], p=f"{c['p']:.3g}"))
    md.append(table(rows))
    write(out / "anytime_contrasts.csv", rows)
    text = "\n".join(md) + "\n"
    (out / "summary.md").write_text(text)
    return text


def figure(runs: list[dict], path: Path) -> Path:
    """F8: file Top-1 against cumulative LLM time, per LLM and policy, with BM25 as reference."""
    import hashlib

    from experiments.revision import figures as F

    plt = F.plt
    style = {v: (label, color, marker) for v, label, color, marker in F.POLICIES}
    style["cell_D0H0I0P0R0"] = ("$O^*$", "#8c8c8c", "v")
    by = defaultdict(list)
    for r in runs:
        by[(r["model"], r["variant"])].append(r)
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7), sharey=True)
    for ax, (model, title) in zip(axes, F.MODELS):
        bm = rate(r["bm25_hit"] for r in by[(model, "no_forgetting")])
        ax.axhline(bm, color=F.MUTED, lw=1, ls=":", zorder=1)
        ax.text(178, bm + 0.6, "BM25", color=F.MUTED, ha="right", fontsize=7)
        for v in POLICIES:
            label, color, marker = style[v]
            ys = [rate(r["by_t_fine"][i] for r in by[(model, v)]) for i in range(len(T_FINE))]
            ax.plot(T_FINE, ys, color=color, lw=1.8, ls="--" if v == "morph" else "-",
                    marker=marker, markevery=6, ms=4, mec="white", mew=0.8, label=label)
        ax.set_title(title, color=F.TEXT, loc="left", fontsize=9)
        ax.set_xlabel("Cumulative LLM time per run (s)")
        ax.set_xlim(0, 180)
        ax.set_ylim(34, 56)
        ax.grid(axis="y", color=F.GRID, lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("File Top-1 (% of runs)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=5, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(path.with_suffix(".png"), dpi=110)
    plt.close(fig)
    index = path.parent / "figures.json"
    old = json.loads(index.read_text()) if index.exists() else {}
    old[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    index.write_text(json.dumps(old, indent=2, sort_keys=True) + "\n")
    return path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    labels, functions = {}, {}
    for line in LABELS.read_text().splitlines():
        x = json.loads(line)
        labels[x["instance_id"]] = x["files"]
        functions[x["instance_id"]] = x.get("functions") or []
    bm25, graph = controls()
    work = [
        (p, r, bm25[r["instance_id"]], graph[r["instance_id"]], labels[r["instance_id"]],
         functions[r["instance_id"]])
        for p, r in e6_rows()
        if r["variant"] in POLICIES and r.get("eligible", True)
    ]
    with ProcessPoolExecutor(a.jobs) as ex:
        runs = list(ex.map(replay, work, chunksize=32))
    (a.out / "runs.jsonl").write_text("\n".join(json.dumps(r) for r in runs) + "\n")
    print(report(runs, a.out))
    print(figure(runs, ROOT / "docs/JSS/figures/rev_f8_anytime_e6.pdf").relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
