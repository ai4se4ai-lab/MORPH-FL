"""Process diagnostics from the stored audit logs (reviewer checks for the JSS revision, R2).

    python -m experiments.revision.audit [ROWS_DIR...] [--out docs/JSS/revision/audit]

Needs no new LLM run. For every run it reads rows.jsonl and the run's evidence archive
(audit.jsonl and the stored request artifacts) and derives:

* why a run ends with an empty hypothesis pool (rejected responses, accepted responses with an
  empty hypothesis list, or proposals rejected at grounding);
* per-call decode throughput (output tokens per second of decoding) and the host of each task;
* how many live hypotheses the pool held when an adaptive reset fired, and whether the
  repetition condition or only the diversity condition held;
* refuted hypotheses that were pruned at a reset, proposed again and returned with a higher score;
* where the first-ranked file comes from (a hypothesis with positive, zero or negative score, or
  the retrieval fallback);
* attempts and distinct files shown per run (E2 and E3b, for the padding control);
* two-factor interactions of the E3 factorial;
* cluster-aware p-values for H2 and H3 (sign-flip test over the twelve repositories, and the
  exact McNemar test on issue-level majority outcomes).
"""

from __future__ import annotations

import argparse
import itertools
import json
import statistics
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

from experiments.revision.analyze import (
    EXCLUDED,
    cluster_bootstrap,
    holm,
    mcnemar_exact,
    table,
    write,
)

ROOT = Path(__file__).resolve().parents[2]
FETCHED = ROOT / "hpc/fetched"
POLICIES = ["no_forgetting", "morph", "fixed_reset", "stateless_summary", "cell_D0H0I0P0R0"]
LABEL = {
    "no_forgetting": "Continuous",
    "morph": "Full adaptive",
    "fixed_reset": "Fixed reset",
    "stateless_summary": "Observation-only",
    "cell_D0H0I0P0R0": "O*",
}


def weight(scope: str, kind: str | None) -> float:
    if scope == "source_presence_only":
        return 0.25
    return 1.0 if kind == "ast_query" else 2.0


def rows_of(pattern: str) -> list[tuple[Path, dict]]:
    """(rows.jsonl path, record) for non-smoke LLM runs, deduplicated by key."""
    seen: dict[str, tuple[Path, dict]] = {}
    for f in sorted(FETCHED.glob(pattern)):
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("smoke") or r["instance_id"] in EXCLUDED or r["model"] == "none":
                continue
            seen.setdefault(json.dumps(r["key"]), (f, r))
    return list(seen.values())


def audit_of(path: Path, row: dict, requests: bool = False):
    archive = path.parent / row["evidence_archive"]
    with tarfile.open(archive) as t:
        names = t.getnames()
        audit = next(n for n in names if n.endswith("audit.jsonl"))
        events = [json.loads(line)["event"] for line in t.extractfile(audit)]
        shown: list[list[str]] = []
        if requests:
            by_digest = {n.rsplit("/", 1)[-1]: n for n in names}
            for e in events:
                if e.get("type") != "agent_request":
                    continue
                messages = json.loads(t.extractfile(by_digest[e["digest"]]).read())
                user = messages[-1]["content"]
                try:
                    data = json.loads(user.split("INPUT DATA (JSON):\n", 1)[1])
                    shown.append(sorted((data.get("source") or {}).keys()))
                except (IndexError, json.JSONDecodeError):
                    shown.append([])
    return events, shown


def analyse_run(path: Path, row: dict, requests: bool = False) -> dict:
    events, shown = audit_of(path, row, requests)
    out = dict(
        model=row["model"],
        variant=row["variant"],
        instance=row["instance_id"],
        repo=row["repo"],
        seed=row["seed"],
        top1=row["top1"],
        pool=bool(row["has_hypotheses"]),
        requests=len(row["requests"]),
        invalid_responses=0,
        accepted=0,
        accepted_empty=0,
        proposed=0,
        rejected_grounding=0,
        grounded=0,
        resets=0,
        resets_small_pool=0,
        resets_diversity_only=0,
        resets_small_pool_diversity_only=0,
        reproposed_refuted=0,
        reproposed_refuted_top1_file=0,
    )
    if requests:
        out["files_shown"] = len({p for files in shown for p in files})
    # Throughput over calls that decoded at least one token.
    dec_tok = sum(q.get("output_tokens", 0) for q in row["requests"] if q.get("decode_seconds"))
    dec_sec = sum(q.get("decode_seconds", 0) for q in row["requests"] if q.get("decode_seconds"))
    out["decode_tok_s"] = dec_tok / dec_sec if dec_sec else float("nan")
    out["output_tokens"] = sum(q.get("output_tokens", 0) for q in row["requests"])
    out["llm_seconds"] = sum(q.get("llm_seconds", 0) for q in row["requests"])
    out["decode_seconds"] = dec_sec

    pool: dict[str, dict] = {}  # id -> {"path", "score"}
    probe_kind: dict[str, str] = {}
    pruned_refuted: dict[str, float] = {}
    reproposed: set[str] = set()
    last_decision: dict | None = None
    for e in events:
        t = e.get("type")
        if t == "invalid_response":
            out["invalid_responses"] += 1
        elif t == "agent_response":
            out["accepted"] += 1
            hyps = (e.get("response") or {}).get("hypotheses") or []
            out["proposed"] += min(4, len(hyps))
            out["accepted_empty"] += int(len(hyps) == 0)
        elif t == "invalid_hypothesis":
            out["rejected_grounding"] += 1
        elif t == "hypothesis":
            out["grounded"] += 1
            h = e["hypothesis"]
            if h["id"] not in pool:
                path = h.get("path") or (h.get("locations") or [{}])[0].get("path")
                pool[h["id"]] = dict(path=path, score=0.0)
                if h["id"] in pruned_refuted:
                    reproposed.add(h["id"])
            probe = e.get("probe") or {}
            probe_kind[probe.get("id")] = probe.get("kind")
        elif t == "assessment":
            h = pool.get(e["hypothesis_id"])
            if h is None:
                continue
            sign = {"supports": 1, "contradicts": -1}.get(e["verdict"], 0)
            # Weight: source presence 0.25, AST 1, execution 2 (Eq. 1).
            kind = "ast_query" if e["scope"] == "static_structure_only" else None
            h["score"] += sign * weight(e["scope"], kind)
        elif t == "reset_decision":
            last_decision = e
        elif t == "reset":
            out["resets"] += 1
            retained = {i for ids in (e.get("retained") or {}).values() for i in ids}
            live = len(pool)
            if live < 2:
                out["resets_small_pool"] += 1
            if last_decision is not None and last_decision.get("should_reset"):
                diversity_only = last_decision.get("repetition", 0) < 0.5
                out["resets_diversity_only"] += int(diversity_only)
                out["resets_small_pool_diversity_only"] += int(diversity_only and live < 2)
            for hid in list(pool):
                if hid not in retained:
                    if pool[hid]["score"] < 0:
                        pruned_refuted[hid] = pool[hid]["score"]
                    del pool[hid]
    if reproposed:
        final = {h["id"]: h for h in row["hypotheses"]}
        top = row["ranking"][0] if row["ranking"] else None
        for hid in reproposed:
            h = final.get(hid)
            if h and h["score"] > pruned_refuted[hid]:
                out["reproposed_refuted"] += 1
                best = max(x["score"] for x in row["hypotheses"] if x["path"] == h["path"])
                if top == h["path"] and best == h["score"]:
                    out["reproposed_refuted_top1_file"] += 1
    # Empty-pool mechanism.
    if not out["pool"]:
        if out["accepted"] == 0:
            cause = "no accepted response"
        elif out["proposed"] == 0:
            cause = "accepted, empty hypothesis lists"
        elif out["grounded"] == 0:
            cause = "all proposals rejected at grounding"
        else:
            cause = "grounded, later removed"
        out["empty_cause"] = cause
    # Source of the first-ranked file.
    top = row["ranking"][0] if row["ranking"] else None
    scores = [h["score"] for h in row["hypotheses"] if h["path"] == top]
    if not scores:
        out["top_source"] = "retrieval"
    else:
        s = max(scores)
        out["top_source"] = "positive" if s > 0 else ("zero" if s == 0 else "negative")
        if s == 0:
            assessed = {a["hypothesis_id"] for a in row["assessments"]}
            zero = [h for h in row["hypotheses"] if h["path"] == top and h["score"] == 0]
            out["top_zero_kind"] = (
                "inconclusive or unlinked"
                if any(h["id"] in assessed for h in zero)
                else "never assessed"
            )
    return out


def mean(xs):
    xs = [x for x in xs if x == x]
    return sum(xs) / len(xs) if xs else float("nan")


def bm25_top1() -> dict[str, int]:
    """File Top-1 of the LLM-free BM25 control per confirmation issue."""
    out = {}
    for f in FETCHED.glob("*/runs/e6-full__e6_controls*/tasks/*/out/rows.jsonl"):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r["variant"] == "bm25" and not r.get("smoke"):
                out[r["instance_id"]] = int(r.get("top1") or 0)
    return out


def e6_tables(runs: list[dict]) -> dict[str, list[dict]]:
    bm25 = bm25_top1()
    by = defaultdict(list)
    for r in runs:
        by[(r["model"], r["variant"])].append(r)
    failure, throughput, resets, ranking = [], [], [], []
    for (model, variant), rs in sorted(by.items()):
        if variant not in LABEL:
            continue
        n = len(rs)
        empty = [r for r in rs if not r["pool"]]
        c = Counter(r["empty_cause"] for r in empty)
        failure.append(
            dict(
                model=model,
                policy=LABEL[variant],
                runs=n,
                empty_pool=f"{100 * len(empty) / n:.1f}",
                no_accepted=c["no accepted response"],
                empty_lists=c["accepted, empty hypothesis lists"],
                rejected_at_grounding=c["all proposals rejected at grounding"],
                removed_later=c["grounded, later removed"],
                invalid_response_share=f"{100 * sum(r['invalid_responses'] for r in rs) / max(1, sum(r['requests'] for r in rs)):.1f}",
                empty_list_share=f"{100 * sum(r['accepted_empty'] for r in rs) / max(1, sum(r['accepted'] for r in rs)):.1f}",
                grounding_reject_share=f"{100 * sum(r['rejected_grounding'] for r in rs) / max(1, sum(r['proposed'] for r in rs)):.1f}",
            )
        )
        throughput.append(
            dict(
                model=model,
                policy=LABEL[variant],
                decode_tok_s=f"{mean([r['decode_tok_s'] for r in rs]):.1f}",
                median_decode_tok_s=f"{statistics.median([r['decode_tok_s'] for r in rs if r['decode_tok_s'] == r['decode_tok_s']]):.1f}",
                output_tokens=f"{mean([r['output_tokens'] for r in rs]):.0f}",
                llm_seconds=f"{mean([r['llm_seconds'] for r in rs]):.1f}",
                requests=f"{mean([r['requests'] for r in rs]):.2f}",
            )
        )
        if variant in ("morph",):
            total = sum(r["resets"] for r in rs)
            resets.append(
                dict(
                    model=model,
                    policy=LABEL[variant],
                    runs_with_reset=sum(r["resets"] > 0 for r in rs),
                    resets=total,
                    pool_below_two=sum(r["resets_small_pool"] for r in rs),
                    diversity_only=sum(r["resets_diversity_only"] for r in rs),
                    below_two_and_diversity_only=sum(
                        r["resets_small_pool_diversity_only"] for r in rs
                    ),
                    runs_all_resets_below_two=sum(
                        r["resets"] > 0 and r["resets_small_pool"] == r["resets"] for r in rs
                    ),
                )
            )
        src = Counter(r["top_source"] for r in rs)
        zero = Counter(r.get("top_zero_kind") for r in rs if r["top_source"] == "zero")
        hit = lambda k: sum(r["top1"] for r in rs if r["top_source"] == k)  # noqa: E731
        ranking.append(
            dict(
                model=model,
                policy=LABEL[variant],
                runs=n,
                top_positive=src["positive"],
                top_zero=src["zero"],
                top_zero_never_assessed=zero["never assessed"],
                top_negative=src["negative"],
                top_retrieval=src["retrieval"],
                hits_positive=hit("positive"),
                hits_zero=hit("zero"),
                hits_negative=hit("negative"),
                hits_retrieval=hit("retrieval"),
                # Top-1 if only hypotheses with a positive score could outrank retrieval.
                top1_positive_only=f"{100 * mean([r['top1'] if r['top_source'] == 'positive' else bm25[r['instance']] for r in rs]):.1f}",
                reproposed_refuted_runs=sum(r["reproposed_refuted"] > 0 for r in rs),
                reproposed_refuted_top1=sum(r["reproposed_refuted_top1_file"] > 0 for r in rs),
            )
        )
    return dict(
        failure_modes=failure, throughput=throughput, reset_pools=resets, top1_source=ranking
    )


def hosts_throughput(runs: list[dict], tasks: dict[tuple, str]) -> list[dict]:
    """Decode throughput by policy within the same host, to separate host from policy."""
    by = defaultdict(list)
    for r in runs:
        host = tasks.get((r["model"], r["instance"], r["seed"]), "?")
        by[(r["model"], host[:3], r["variant"])].append(r["decode_tok_s"])
    out = []
    for (model, host, variant), xs in sorted(by.items()):
        if variant in LABEL:
            out.append(
                dict(
                    model=model,
                    host_prefix=host,
                    policy=LABEL[variant],
                    runs=len(xs),
                    decode_tok_s=f"{mean(xs):.1f}",
                )
            )
    return out


def padding_tables(runs: list[dict]) -> list[dict]:
    by = defaultdict(list)
    for r in runs:
        by[(r["model"], r["label"])].append(r)
    out = []
    for (model, label), rs in sorted(by.items()):
        out.append(
            dict(
                model=model,
                condition=label,
                runs=len(rs),
                top1=f"{100 * mean([r['top1'] for r in rs]):.1f}",
                pool=f"{100 * mean([r['pool'] for r in rs]):.1f}",
                requests=f"{mean([r['requests'] for r in rs]):.2f}",
                accepted=f"{mean([r['accepted'] for r in rs]):.2f}",
                files_shown=f"{mean([r['files_shown'] for r in rs]):.2f}",
            )
        )
    return out


def interactions(rows: list[dict]) -> list[dict]:
    out = []
    for model in sorted({r["model"] for r in rows}):
        rs = [r for r in rows if r["model"] == model]
        for outcome in ("top1", "has_hypotheses"):
            for a, b in itertools.combinations("DHIPR", 2):
                units = defaultdict(list)
                for r in rs:
                    cell = r["variant"].split("_", 1)[1]
                    level = {cell[i]: int(cell[i + 1]) for i in range(0, 10, 2)}
                    sign = (2 * level[a] - 1) * (2 * level[b] - 1)
                    # Contrast per run: +y for the + half, -y for the - half, scaled so that the
                    # mean over all runs equals mean(+) - mean(-) for this balanced design.
                    units[r["repo"]].append(2 * sign * float(bool(r[outcome])))
                est, lo, hi = cluster_bootstrap(units)
                out.append(
                    dict(
                        model=model,
                        outcome="file Top-1" if outcome == "top1" else "nonempty pool",
                        interaction=a + b,
                        effect_pp=f"{100 * est:+.1f}",
                        interval=f"[{100 * lo:.1f}, {100 * hi:.1f}]",
                    )
                )
    return out


def cluster_tests(rows: list[dict]) -> list[dict]:
    """H2a, H2b, H3 with p-values that respect seed and repository clustering."""
    index = {(r["model"], r["variant"], r["instance_id"], r["seed"]): r for r in rows}
    tests = [
        ("H2a", "stateless_summary", "top1"),
        ("H2b", "cell_D0H0I0P0R0", "top1"),
        ("H3", "stateless_summary", "has_hypotheses"),
    ]
    out = []
    for model in ("qwen7b", "deepseek7b"):
        for name, variant, outcome in tests:
            per_repo = defaultdict(float)
            per_issue = defaultdict(list)
            for (m, v, i, s), r in index.items():
                if m != model or v != variant:
                    continue
                ref = index[(m, "no_forgetting", i, s)]
                d = float(bool(r[outcome])) - float(bool(ref[outcome]))
                per_repo[r["repo"]] += d
                per_issue[i].append((bool(r[outcome]), bool(ref[outcome])))
            # Exact sign-flip test over repositories (2^12 assignments), two-sided.
            sums = list(per_repo.values())
            observed = abs(sum(sums))
            extreme = sum(
                abs(sum(s * x for s, x in zip(signs, sums))) >= observed - 1e-9
                for signs in itertools.product((1, -1), repeat=len(sums))
            )
            p_flip = extreme / 2 ** len(sums)
            # Exact McNemar on issue-level majority outcomes (2 of 3 seeds).
            b = c = 0
            for pairs in per_issue.values():
                x = sum(p[0] for p in pairs) >= 2
                y = sum(p[1] for p in pairs) >= 2
                b += x and not y
                c += y and not x
            out.append(
                dict(
                    model=model,
                    hypothesis=name,
                    repo_signflip_p=p_flip,
                    issue_wins=f"{b} / {c}",
                    issue_mcnemar_p=mcnemar_exact(b, c),
                )
            )
    for key in ("repo_signflip_p", "issue_mcnemar_p"):
        adjusted = holm([r[key] for r in out])
        for r, p in zip(out, adjusted):
            r[key + "_holm"] = p
    for r in out:
        for k in list(r):
            if k.endswith("_p") or k.endswith("_holm"):
                r[k] = f"{r[k]:.4f}"
    return out


def paired_identity(e6: list[tuple[Path, dict]]) -> list[dict]:
    """Observation-only and O* on the same issue and seed: are their requests identical, and
    where do the two runs first diverge (a request or an LLM response)?"""

    def sequence(path: Path, row: dict) -> list[tuple[str, object]]:
        archive = path.parent / row["evidence_archive"]
        with tarfile.open(archive) as t:
            names = t.getnames()
            by_digest = {n.rsplit("/", 1)[-1]: n for n in names}
            audit = next(n for n in names if n.endswith("audit.jsonl"))
            out = []
            for line in t.extractfile(audit):
                e = json.loads(line)["event"]
                if e.get("type") == "agent_request":
                    out.append(("request", t.extractfile(by_digest[e["digest"]]).read()))
                elif e.get("type") in ("agent_response", "invalid_response"):
                    out.append(("response", e.get("digest")))
            return out

    index = {(r["model"], r["variant"], r["instance_id"], r["seed"]): (f, r) for f, r in e6}
    counts: Counter = Counter()
    for (model, variant, issue, seed), (f, r) in index.items():
        if variant != "stateless_summary":
            continue
        a = sequence(f, r)
        b = sequence(*index[(model, "cell_D0H0I0P0R0", issue, seed)])
        counts[(model, "pairs")] += 1
        counts[(model, "first request identical")] += a[0] == b[0]
        k = 0
        while k < min(len(a), len(b)) and a[k] == b[k]:
            k += 1
        first = a[k][0] if k < min(len(a), len(b)) else "none (identical runs)"
        counts[(model, f"first divergence: {first}")] += 1
        counts[(model, "first divergence at the first response")] += k == 1
    return [dict(model=m, measure=k, runs=v) for (m, k), v in sorted(counts.items())]


def task_hosts() -> dict[tuple, str]:
    """(model, instance, seed) -> host, from the slurm logs of the E6 runs."""
    hosts: dict[tuple, str] = {}
    for run in FETCHED.glob("*/runs/e6-full__e6__*"):
        for log in (run / "slurm").glob("*.out"):
            text = log.read_text(errors="replace")
            host = next((w[5:] for w in text.split() if w.startswith("host=")), "?")
            task = next((w[5:] for w in text.split() if w.startswith("task=")), None)
            rows = run / "tasks" / str(task) / "out" / "rows.jsonl"
            if task is None or not rows.exists():
                continue
            for line in rows.read_text().splitlines():
                r = json.loads(line)
                hosts[(r["model"], r["instance_id"], r["seed"])] = host
    return hosts


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, default=ROOT / "docs/JSS/revision/audit")
    args = p.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    lines = ["# Process diagnostics from the stored audit logs (no new LLM runs)", ""]

    e6 = rows_of("*/runs/e6-full__e6__*/tasks/*/out/rows.jsonl")
    runs = [analyse_run(f, r) for f, r in e6]
    for name, rows in e6_tables(runs).items():
        write(args.out, f"e6_{name}", rows)
        lines += [f"## E6 {name}", "", *table(rows, list(rows[0])), ""]
    hosts = hosts_throughput(runs, task_hosts())
    write(args.out, "e6_throughput_by_host", hosts)
    lines += ["## E6 decode throughput by host prefix", "", *table(hosts, list(hosts[0])), ""]

    ident = paired_identity(e6)
    write(args.out, "e6_obsonly_ostar_identity", ident)
    lines += ["## Observation-only vs O*: request identity", "", *table(ident, list(ident[0])), ""]

    tests = cluster_tests([r for _, r in e6])
    write(args.out, "e6_cluster_tests", tests)
    lines += ["## H2/H3 with cluster-aware p-values", "", *table(tests, list(tests[0])), ""]
    eligible = {i for _, r in e6 if r.get("function_eligible") for i in [r["instance_id"]]}
    lines += [f"Function-eligible confirmation issues: {len(eligible)} of 249", ""]

    pad = []
    for f, r in rows_of("*/runs/e2-full*/tasks/*/out/rows.jsonl"):
        if r["variant"] in ("no_forgetting", "stateless_summary"):
            x = analyse_run(f, r, requests=True)
            x["label"] = LABEL[r["variant"]]
            pad.append(x)
    for f, r in rows_of("*/runs/*e3*/tasks/*/out/rows.jsonl"):
        if r.get("experiment") != "e3b":
            continue
        x = analyse_run(f, r, requests=True)
        x["label"] = "Observation-only, padded"
        pad.append(x)
    pt = padding_tables(pad)
    write(args.out, "e3b_attempts_files", pt)
    lines += [
        "## E3b attempts and distinct files shown (50 issues x 3 seeds)",
        "",
        *table(pt, list(pt[0])),
        "",
    ]

    e3 = [
        r
        for _, r in rows_of("*/runs/*e3*/tasks/*/out/rows.jsonl")
        if r["variant"].startswith("cell_") and r.get("experiment") in (None, "e3")
    ]
    it = interactions(e3)
    write(args.out, "e3_interactions", it)
    lines += [f"## E3 two-factor interactions ({len(e3)} runs)", "", *table(it, list(it[0])), ""]

    (args.out / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
