"""E0a, E0b, E0d, E0e on the regenerated traces (E1 = v12-equivalent, E2 = jss-r1).

    python -m experiments.revision.traces ROWS_DIR... [--out docs/JSS/revision/e0]

The archived v12 traces are unreachable (A1), so these analyses run on E1, which reproduces the
v12 runtime with three seeds, and contrast it with E2 where that is informative.

E0a (R1-C4, R2-2, R4-2) ambiguity entries, duplicates and the tokens of the behavior model per
     request; Top-1 of runs with and without duplicates.
E0b (R1-C6) what a request is made of, how many attempts fit the budget, and why runs stop.
E0d (R1-C5, R2-5) share of retrieval-fallback files at ranks 1, <=5 and <=10; hypothesis-backed
     Top-1.
E0e (R2-3, R3-M2) every reset event: the monitor's signals at the trigger, the retained pool and
     what happened in the next three rounds (new observations, leader change).
"""

from __future__ import annotations

import argparse
import json
import statistics
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

from experiments.revision.analyze import load
from experiments.revision.rerank import NAMES, table, write_csv

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/JSS/revision/e0"
RUNTIME = dict(e1="v12-equivalent", e2="jss-r1")


def mean(xs) -> float:
    xs = list(xs)
    return statistics.mean(xs) if xs else float("nan")


def r3(x) -> float:
    return round(x, 3)


def fmt(x):
    """Rounded, or a dash when undefined (fixed reset has no monitor reading)."""
    return "–" if x != x else round(x, 3)


def groups(rows):
    out = defaultdict(list)
    for r in rows:
        out[(r["experiment"], r["model"], r["variant"])].append(r)
    return sorted(out.items())


def e0a(rows) -> list[dict]:
    out = []
    for (exp, model, variant), g in groups(rows):
        reqs = [q for r in g for q in r.get("requests") or []]
        dup_runs = [r for r in g if any(q.get("ambiguity_duplicates") for q in r["requests"])]
        clean = [r for r in g if r not in dup_runs]
        out.append(
            dict(
                runtime=RUNTIME[exp],
                model=model,
                policy=NAMES[variant],
                ambiguities_per_request=r3(mean(q.get("ambiguities", 0) for q in reqs)),
                duplicates_per_request=r3(mean(q.get("ambiguity_duplicates", 0) for q in reqs)),
                max_duplicates=max((q.get("ambiguity_duplicates", 0) for q in reqs), default=0),
                behavior_tokens=round(
                    mean((q.get("tokens") or {}).get("behavior", 0) for q in reqs)
                ),
                behavior_share=r3(
                    mean(
                        (q.get("tokens") or {}).get("behavior", 0) / q["input_tokens"]
                        for q in reqs
                        if q.get("input_tokens")
                    )
                ),
                runs_with_duplicates=len(dup_runs),
                top1_with=r3(mean(r["top1"] for r in dup_runs)) if dup_runs else "–",
                top1_without=r3(mean(r["top1"] for r in clean)) if clean else "–",
            )
        )
    return out


def e0b(rows) -> list[dict]:
    out = []
    for (exp, model, variant), g in groups(rows):
        reqs = [q for r in g for q in r.get("requests") or []]
        comp = Counter()
        for q in reqs:
            comp.update(q.get("tokens") or {})
        total = sum(comp.values()) or 1
        stops = Counter(r["stop_reason"] for r in g)
        out.append(
            dict(
                runtime=RUNTIME[exp],
                model=model,
                policy=NAMES[variant],
                attempts=r3(mean(len(r["requests"]) for r in g)),
                accepted=r3(mean(sum(q.get("accepted", False) for q in r["requests"]) for r in g)),
                input_per_request=round(mean(q.get("input_tokens") or 0 for q in reqs)),
                first_request=round(
                    mean(r["requests"][0]["input_tokens"] for r in g if r["requests"])
                ),
                largest=", ".join(
                    f"{k} {100 * v / total:.0f}%" for k, v in comp.most_common(5) if v
                ),
                stops=", ".join(f"{k} {v}" for k, v in stops.most_common()),
            )
        )
    return out


def e0d(rows) -> list[dict]:
    out = []
    for (exp, model, variant), g in groups(rows):
        src = [r.get("ranking_sources") or [] for r in g]
        out.append(
            dict(
                runtime=RUNTIME[exp],
                model=model,
                policy=NAMES[variant],
                fallback_at_1=r3(mean(s[:1] == ["retrieval"] for s in src if s)),
                fallback_in_5=r3(mean(s[:5].count("retrieval") / len(s[:5]) for s in src if s)),
                fallback_in_10=r3(mean(s[:10].count("retrieval") / len(s[:10]) for s in src if s)),
                top1=r3(mean(r["top1"] for r in g)),
                hypothesis_backed_top1=r3(
                    mean(bool(r["top1"] and r.get("top1_hypothesis_backed")) for r in g)
                ),
                fallback_top1=r3(
                    mean(bool(r["top1"] and not r.get("top1_hypothesis_backed")) for r in g)
                ),
            )
        )
    return out


_ARCHIVES: dict[str, Path] = {}


def audit(row: dict, roots: list[Path]) -> list[dict]:
    if not _ARCHIVES:
        for root in roots:
            for path in root.rglob("*.tar.gz"):
                _ARCHIVES.setdefault(path.name, path)
    path = _ARCHIVES.get(Path(row.get("evidence_archive") or "").name)
    if path is None:
        return []
    with tarfile.open(path) as tar:
        member = next(m for m in tar.getmembers() if m.name.endswith("audit.jsonl"))
        return [json.loads(line)["event"] for line in tar.extractfile(member)]


def e0e(rows, roots) -> tuple[list[dict], list[dict]]:
    events = []
    for r in rows:
        if not r.get("resets"):
            continue
        ev = audit(r, roots)
        rounds = [e for e in ev if e.get("type") == "round"]
        decisions = {e["step"]: e for e in ev if e.get("type") == "reset_decision"}
        for e in (e for e in ev if e.get("type") == "reset"):
            step = e["step"]
            before = [x for x in rounds if x["step"] <= step]
            after = [x for x in rounds if step < x["step"] <= step + 3]
            d = decisions.get(step, {})
            retained = sum(len(p) for p in e.get("retained", {}).values())
            events.append(
                dict(
                    runtime=RUNTIME[r["experiment"]],
                    model=r["model"],
                    policy=NAMES[r["variant"]],
                    instance_id=r["instance_id"],
                    seed=r["seed"],
                    step=step,
                    consumed=r3(d.get("consumed_fraction", float("nan"))),
                    gain_rate=d.get("evidence_gain_rate"),
                    repetition=d.get("repetition"),
                    diversity=d.get("diversity"),
                    retained=retained,
                    empty_pool=retained == 0,
                    rounds_after=len(after),
                    gained_after=sum(x.get("gained", 0) for x in after),
                    leader_changed=bool(
                        before
                        and after
                        and any(x.get("leader") != before[-1].get("leader") for x in after)
                    ),
                    top1=r["top1"],
                )
            )
    summary = []
    by = defaultdict(list)
    for e in events:
        by[(e["runtime"], e["model"], e["policy"])].append(e)
    for (rt, model, policy), g in sorted(by.items()):
        summary.append(
            dict(
                runtime=rt,
                model=model,
                policy=policy,
                resets=len(g),
                runs=len({(e["instance_id"], e["seed"]) for e in g}),
                consumed_at_reset=fmt(
                    mean(e["consumed"] for e in g if e["consumed"] == e["consumed"])
                ),
                gain_rate=r3(mean(e["gain_rate"] or 0 for e in g)),
                repetition=r3(mean(e["repetition"] or 0 for e in g)),
                empty_pool=r3(mean(e["empty_pool"] for e in g)),
                retained=r3(mean(e["retained"] for e in g)),
                with_rounds_after=r3(mean(e["rounds_after"] > 0 for e in g)),
                new_observations_after=r3(mean(e["gained_after"] > 0 for e in g)),
                leader_changed=r3(mean(e["leader_changed"] for e in g)),
            )
        )
    return events, summary


def report(rows, roots, out: Path) -> str:
    out.mkdir(parents=True, exist_ok=True)
    a, b, d = e0a(rows), e0b(rows), e0d(rows)
    events, e = e0e(rows, roots)
    for name, data in (("e0a_ambiguity", a), ("e0b_budget", b), ("e0d_fallback", d)):
        write_csv(out / f"{name}.csv", data)
    if events:
        write_csv(out / "e0e_reset_events.csv", events)
        write_csv(out / "e0e_resets.csv", e)
    lines = [
        "# E0a, E0b, E0d, E0e on the regenerated traces",
        "",
        f"Runs: {len(rows)} (E1 = v12-equivalent runtime, E2 = corrected runtime jss-r1; 50 "
        "issues × 3 seeds per model and policy). Exploratory; no tests.",
        "",
        "## E0a: the ambiguity defect (R1-C4, R2-2, R4-2)",
        "",
        "Per request: ambiguity entries in the behavior model, duplicates among them, and the "
        "behavior model's tokens and share of the request. Top-1 of runs with at least one "
        "duplicate vs runs with none (descriptive; duplicates are not randomly assigned).",
        "",
        *table(a),
        "",
        "## E0b: request composition and where the budget binds (R1-C6)",
        "",
        *table(b),
        "",
        "## E0d: retrieval fallback in the ranking (R1-C5, R2-5)",
        "",
        "fallback_at_1 = share of runs whose first file has no hypothesis; fallback_top1 = share "
        "of runs whose Top-1 hit comes from such a file.",
        "",
        *table(d),
        "",
        "## E0e: what resets acted on (R2-3, R3-M2)",
        "",
        "Per reset event: the monitor's signals at the trigger, the retained portfolio, and the "
        "next three rounds (any new observation; any change of the leading hypothesis).",
        "",
        *(table(e) if e else ["No reset events found (evidence archives missing?)."]),
        "",
    ]
    text = "\n".join(lines)
    (out / "e0_traces.md").write_text(text)
    return text


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rows", nargs="+", type=Path)
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args(argv)
    rows = [r for r in load(a.rows) if r["experiment"] in RUNTIME and r.get("variant") in NAMES]
    print(report(rows, a.rows, a.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
