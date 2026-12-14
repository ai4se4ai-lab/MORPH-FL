"""E9 analysis: direct LLM reranking vs the E6 policies on confirm250 (exploratory, post hoc).

Pairs each E9 run with the E6 run of the same model, issue and seed (and with the BM25/graph
controls of the same issue); differences are E9 minus comparator, with repository-cluster
bootstrap intervals and exact McNemar tests on Top-1. Also compares E9 with the agent's own
single-request ranking reconstructed by replay.py (docs/JSS/revision/replay/runs.jsonl).

  .venv/bin/python -m experiments.revision.e9
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from statistics import median

from experiments.revision.analyze import EXCLUDED, cluster_bootstrap, mcnemar_exact
from experiments.revision.conditions import selected_cell
from experiments.revision.replay import FETCHED, controls, e6_rows

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/JSS/revision/e9"
NAMES = {
    "no_forgetting": "continuous",
    "morph": "full adaptive",
    "fixed_reset": "fixed reset",
    "stateless_summary": "observation-only",
}


def e9_rows() -> list[dict]:
    seen = {}
    for f in sorted(FETCHED.glob("*/runs/e9__e9__*/tasks/*/out/rows.jsonl")):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("smoke") and r["instance_id"] not in EXCLUDED:
                    seen.setdefault(r["key"], r)
    return list(seen.values())


def top_k(ranking, gold, k) -> int:
    return int(bool(set(ranking[:k]) & set(gold)))


def compare(a: dict, b: dict, repo: dict, outcome="top1") -> dict:
    """a, b: {(model, issue, seed): value}; E9 is a."""
    keys = sorted(set(a) & set(b))
    units = defaultdict(list)
    wins = losses = 0
    for k in keys:
        units[repo[k[1]]].append(a[k] - b[k])
        wins += a[k] > b[k]
        losses += a[k] < b[k]
    mean, lo, hi = cluster_bootstrap(units)
    return dict(
        n=len(keys),
        e9=100 * sum(a[k] for k in keys) / len(keys),
        other=100 * sum(b[k] for k in keys) / len(keys),
        diff=100 * mean,
        lo=100 * lo,
        hi=100 * hi,
        e9_only=wins,
        other_only=losses,
        p=mcnemar_exact(wins, losses) if outcome == "top1" else None,
    )


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = e9_rows()
    labels = {
        r["instance_id"]: r
        for r in map(json.loads, (ROOT / "artifacts/revision-data/confirm250/labels.jsonl").open())
    }
    repo = {r["instance_id"]: r["repo"] for r in rows}
    e6 = [r for _, r in e6_rows()]
    bm25, graph = controls()
    cell = selected_cell()
    names = NAMES | {cell: "O*"}
    replay = [json.loads(x) for x in (ROOT / "docs/JSS/revision/replay/runs.jsonl").open()]

    md = ["# E9: direct LLM reranking baseline (confirm250, exploratory)\n"]
    md.append("| Model | Runs | Top-1 | Top-5 | MRR | Fn Top-1 (eligible) | Fallback | Partial | "
              "Excerpts shown (median, min) | Input tokens (median) | Seconds (median) |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    summary = []
    for model in ("qwen7b", "deepseek7b"):
        rs = [r for r in rows if r["model"] == model]
        fn = [r["function_top1"] for r in rs if r.get("function_eligible")]
        s = dict(
            model=model,
            runs=len(rs),
            top1=100 * sum(r["top1"] for r in rs) / len(rs),
            top5=100 * sum(r["top5"] for r in rs) / len(rs),
            mrr=sum(r["mrr"] for r in rs) / len(rs),
            fn_top1=100 * sum(fn) / len(fn) if fn else None,
            fn_n=len(fn),
            fallback=sum(r["fallback"] for r in rs),
            partial=sum(r["parse_status"] == "partial" for r in rs),
            excerpts_median=median(r["pool_excerpts"] for r in rs),
            excerpts_min=min(r["pool_excerpts"] for r in rs),
            input_tokens=median(r["input_tokens"] for r in rs),
            seconds=median(r["end_to_end_seconds"] for r in rs),
            gold_in_pool=sum(bool(set(r["pool"]) & set(labels[r["instance_id"]]["files"])) for r in rs),
        )
        summary.append(s)
        md.append(
            f"| {model} | {s['runs']} | {s['top1']:.1f} | {s['top5']:.1f} | {s['mrr']:.3f} | "
            f"{s['fn_top1']:.1f} (n={s['fn_n']}) | {s['fallback']} | {s['partial']} | "
            f"{s['excerpts_median']}, {s['excerpts_min']} | {s['input_tokens']:.0f} | {s['seconds']:.1f} |"
        )

    md.append("\n## Paired differences, E9 minus comparator (pp; repository-cluster bootstrap 95% CI)\n")
    md.append("| Model | Comparator | Pairs | E9 | Comparator | Diff | 95% CI | E9 only | Comparator only | McNemar p |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    contrasts = []
    for model in ("qwen7b", "deepseek7b"):
        a = {(model, r["instance_id"], r["seed"]): r["top1"] for r in rows if r["model"] == model}
        comps = {}
        for v in ["no_forgetting", "morph", "fixed_reset", "stateless_summary", cell]:
            comps[names[v]] = {
                (model, r["instance_id"], r["seed"]): r["top1"]
                for r in e6
                if r["model"] == model and r["variant"] == v
            }
        for name, ctrl in (("BM25", bm25), ("graph", graph)):
            comps[name] = {
                k: top_k(ctrl[k[1]], labels[k[1]]["files"], 1) for k in a if k[1] in ctrl
            }
        for v in ("stateless_summary", "no_forgetting"):
            comps[f"{names[v]}, first request"] = {
                (model, r["instance"], r["seed"]): r["single_request"]
                for r in replay
                if r["model"] == model and r["variant"] == v
            }
        for name, b in comps.items():
            c = compare(a, b, repo) | dict(model=model, comparator=name)
            contrasts.append(c)
            md.append(
                f"| {model} | {name} | {c['n']} | {c['e9']:.1f} | {c['other']:.1f} | "
                f"{c['diff']:+.1f} | [{c['lo']:+.1f}, {c['hi']:+.1f}] | {c['e9_only']} | "
                f"{c['other_only']} | {c['p']:.3g} |"
            )
    md.append(
        "\nPatch file inside the 20-file pool (the ceiling for E9's reordering): "
        + ", ".join(f"{s['model']} {s['gold_in_pool']}/{s['runs']}" for s in summary)
    )
    (OUT / "summary.md").write_text("\n".join(md) + "\n")
    (OUT / "summary.json").write_text(json.dumps(dict(summary=summary, contrasts=contrasts), indent=2))
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
