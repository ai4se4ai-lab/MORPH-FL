"""Analysis of the JSS revision experiments (W6; REVISION_PLAN.md sections 4 and 8).

    python -m experiments.revision.analyze ROWS_DIR [ROWS_DIR ...] [--out docs/JSS/revision]

ROWS_DIR is searched recursively for rows.jsonl (hpc/fetched/<site>/<run>/... or a local --out).
Records are deduplicated by key; smoke rows are ignored. One Markdown + CSV report is written per
experiment present, e.g. docs/JSS/revision/e2/summary.md.

Standard library only (exact McNemar, Holm, Vargha-Delaney A12, repository-cluster bootstrap,
bootstrap TOST, variance decomposition, fractional-factorial effects); matplotlib figures are
drawn when matplotlib is importable. Every random draw uses SEED, so outputs are deterministic.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from morph_fl.search.config import CELL

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261204
DRAWS = 2000
MARGIN = 0.05  # TOST equivalence margin (+/- 5 pp)
FACTORS = "DHIPR"
NAMES = dict(
    morph="Full adaptive",
    no_forgetting="Continuous",
    fixed_reset="Fixed reset",
    stateless_summary="Observation-only",
    coupled_lifecycle="A1 coupled lifecycle",
    transcript_only="A2 transcript only",
    observation_deletion="A3 observation deletion",
    evict_recall="A4 evict + recall",
    summary_reset="A5 summary reset",
    bm25="BM25",
    graph="Graph",
)


# ---------------------------------------------------------------- statistics (known-answer tested)


def binom_cdf(k: int, n: int) -> float:
    return sum(math.comb(n, i) for i in range(k + 1)) / 2**n


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value from the discordant counts b and c."""
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * binom_cdf(min(b, c), n))


def holm(pvalues: list[float]) -> list[float]:
    """Holm step-down adjusted p-values, in the input order."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def a12(x: list[float], y: list[float]) -> float:
    """Vargha-Delaney A12: P(X > Y) + 0.5 P(X = Y)."""
    if not x or not y:
        return float("nan")
    gt = sum((a > b) + 0.5 * (a == b) for a in x for b in y)
    return gt / (len(x) * len(y))


def a12_paired(x: list[float], y: list[float]) -> float:
    """Paired version: share of pairs where x wins, ties counted half."""
    return sum((a > b) + 0.5 * (a == b) for a, b in zip(x, y)) / len(x) if x else float("nan")


def cluster_bootstrap(
    units: dict[str, list[float]], draws: int = DRAWS, seed: int = SEED
) -> tuple[float, float, float]:
    """Mean of all values and percentile 95% interval, resampling clusters (repositories)."""
    keys = sorted(units)
    values = [v for k in keys for v in units[k]]
    if not values:
        return float("nan"), float("nan"), float("nan")
    rng = random.Random(seed)
    means = []
    for _ in range(draws):
        sample = [v for k in (rng.choice(keys) for _ in keys) for v in units[k]]
        means.append(sum(sample) / len(sample))
    means.sort()
    return sum(values) / len(values), means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


def tost(
    units: dict[str, list[float]], margin: float = MARGIN, draws: int = DRAWS, seed: int = SEED
) -> tuple[bool, float, float]:
    """Equivalence by interval inclusion: the 90% cluster-bootstrap interval lies in +/- margin
    (equivalent to two one-sided tests at alpha = 0.05)."""
    keys = sorted(units)
    rng = random.Random(seed)
    means = []
    for _ in range(draws):
        sample = [v for k in (rng.choice(keys) for _ in keys) for v in units[k]]
        means.append(sum(sample) / len(sample))
    means.sort()
    low, high = means[int(0.05 * draws)], means[int(0.95 * draws) - 1]
    return (-margin < low and high < margin), low, high


def variance_components(outcomes: dict[str, list[float]]) -> dict:
    """Split the variance of a per-run outcome into between-issue and within-issue (seed) parts.

    outcomes maps an issue to its values across seeds (balanced or not)."""
    groups = [v for v in outcomes.values() if v]
    values = [x for g in groups for x in g]
    if len(values) < 2:
        return dict(total=0.0, between_issue=0.0, within_issue=0.0, seed_share=0.0)
    grand = sum(values) / len(values)
    total = sum((x - grand) ** 2 for x in values) / len(values)
    within = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups) / len(values)
    between = total - within
    return dict(
        total=total,
        between_issue=between,
        within_issue=within,
        seed_share=within / total if total else 0.0,
    )


def factorial_effects(rows: list[dict], outcome: str = "top1") -> dict[str, float]:
    """Main effects and two-factor interactions of the 2^(5-1) fraction (+/-1 coding).

    Effect = mean(outcome | contrast = +1) - mean(outcome | contrast = -1), computed over
    issue-seed-model blocks so every block contributes once per cell."""
    coded = []
    for r in rows:
        m = CELL.fullmatch(r["variant"])
        if m:
            coded.append(({f: 2 * int(x) - 1 for f, x in zip(FACTORS, m.groups())}, r[outcome]))
    terms = [(f,) for f in FACTORS] + list(combinations(FACTORS, 2))
    effects = {}
    for term in terms:
        plus = [y for c, y in coded if math.prod(c[f] for f in term) > 0]
        minus = [y for c, y in coded if math.prod(c[f] for f in term) < 0]
        if plus and minus:
            effects["".join(term)] = sum(plus) / len(plus) - sum(minus) / len(minus)
    return effects


# ---------------------------------------------------------------- loading


# Pre-registered exclusions (PREREGISTRATION.md section 2), decided before any confirmatory run.
EXCLUDED = {"sympy__sympy-18667": "the patch yields no file target in the pre-fix source"}


def load(paths: list[Path]) -> list[dict]:
    """Records of all rows.jsonl below `paths`, deduplicated by key; smoke runs and the
    pre-registered exclusions are dropped."""
    rows: dict[str, dict] = {}
    for base in paths:
        files = [base] if base.is_file() else sorted(base.rglob("rows.jsonl"))
        for f in files:
            for line in f.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    if not r.get("smoke") and r["instance_id"] not in EXCLUDED:
                        rows.setdefault(r["key"], r)
    return list(rows.values())


def block(r: dict) -> tuple:
    """The pairing unit: the same issue, model, seed, budget and E5 setting."""
    return (r["instance_id"], r["model"], r["seed"], r["budget"], r.get("e5_setting"))


def pct(x: float) -> str:
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}"


# ---------------------------------------------------------------- reports


def describe(rows: list[dict]) -> dict:
    n = len(rows)
    mean = lambda k: sum((r.get(k) or 0) for r in rows) / n if n else float("nan")  # noqa: E731
    fn = [r for r in rows if r.get("function_mrr") is not None]
    reqs = [q for r in rows for q in (r.get("requests") or [])]
    return dict(
        n=n,
        top1=mean("top1"),
        top5=mean("top5"),
        mrr=mean("mrr"),
        function_top1=sum(r.get("function_top1") or 0 for r in fn) / len(fn) if fn else None,
        pools=mean("has_hypotheses"),
        fallback_top1=sum(not r.get("top1_hypothesis_backed") for r in rows) / n if n else None,
        resets=mean("resets"),
        any_reset=sum((r.get("resets") or 0) > 0 for r in rows) / n if n else None,
        tokens=mean("tokens"),
        seconds=mean("seconds"),
        budget_stop=sum(r.get("stop_reason") == "context_or_token_budget" for r in rows) / n
        if n
        else None,
        ambiguity_duplicates=sum(q.get("ambiguity_duplicates", 0) for q in reqs) / len(reqs)
        if reqs
        else None,
    )


def comparisons(rows: list[dict], reference: str, others: list[str]) -> list[dict]:
    """Paired file Top-1 of reference minus each comparator, per model, Holm across comparators."""
    out = []
    for model in sorted({r["model"] for r in rows}):
        by = defaultdict(dict)
        for r in rows:
            if r["model"] == model:
                by[block(r)][r["variant"]] = r
        family = []
        for other in others:
            pairs = [(b[reference], b[other]) for b in by.values() if reference in b and other in b]
            if not pairs:
                continue
            gain = sum(x["top1"] and not y["top1"] for x, y in pairs)
            loss = sum(y["top1"] and not x["top1"] for x, y in pairs)
            units = defaultdict(list)
            for x, y in pairs:
                units[x["repo"]].append(x["top1"] - y["top1"])
            diff, low, high = cluster_bootstrap(units)
            equivalent, tlow, thigh = tost(units)
            family.append(
                dict(
                    model=model,
                    reference=reference,
                    comparator=other,
                    pairs=len(pairs),
                    reference_only=gain,
                    comparator_only=loss,
                    diff=diff,
                    ci_low=low,
                    ci_high=high,
                    p=mcnemar_exact(gain, loss),
                    equivalent=equivalent,
                    tost_low=tlow,
                    tost_high=thigh,
                    a12_mrr=a12_paired([x["mrr"] for x, _ in pairs], [y["mrr"] for _, y in pairs]),
                )
            )
        for row, p in zip(family, holm([f["p"] for f in family])):
            row["p_holm"] = p
        out += family
    return out


def padding_contrast(rows: list[dict]) -> list[dict]:
    """E3b: the padded observation-only view (E3b) minus the unpadded one (E2), paired by
    (issue, seed) per model. If padding to the continuous request length removes the gain of the
    observation-only view, its effect was a matter of length, not of content (R1-C2, R2-1)."""
    out = []
    for model in sorted({r["model"] for r in rows if r["experiment"] == "e3b"}):
        pick = lambda exp: {  # noqa: E731
            block(r): r
            for r in rows
            if r["experiment"] == exp and r["model"] == model and r["variant"] == "stateless_summary"
        }
        padded, plain = pick("e3b"), pick("e2")
        pairs = [(padded[b], plain[b]) for b in padded if b in plain]
        if not pairs:
            continue
        gain = sum(x["top1"] and not y["top1"] for x, y in pairs)
        loss = sum(y["top1"] and not x["top1"] for x, y in pairs)
        units = defaultdict(list)
        for x, y in pairs:
            units[x["repo"]].append(x["top1"] - y["top1"])
        diff, low, high = cluster_bootstrap(units)
        def chars(rs):
            xs = [request_chars(q) for r in rs for q in r.get("requests") or [] if q.get("chars")]
            return statistics.median(xs) if xs else None

        out.append(
            dict(
                model=model,
                pairs=len(pairs),
                top1_padded=statistics.mean(x["top1"] for x, _ in pairs),
                top1_plain=statistics.mean(y["top1"] for _, y in pairs),
                padded_only=gain,
                plain_only=loss,
                diff=diff,
                ci_low=low,
                ci_high=high,
                p=mcnemar_exact(gain, loss),
                a12_mrr=a12_paired([x["mrr"] for x, _ in pairs], [y["mrr"] for _, y in pairs]),
                request_chars_padded=chars([x for x, _ in pairs]),
                request_chars_plain=chars([y for _, y in pairs]),
            )
        )
    return out


def seed_agreement(rows: list[dict]) -> list[dict]:
    """R1-C8: does the order of workflows hold across seeds? Variance decomposition per cell."""
    out = []
    for (model, variant), group in sorted(_group(rows, ("model", "variant")).items()):
        per_issue = defaultdict(list)
        per_seed = defaultdict(list)
        for r in group:
            per_issue[r["instance_id"]].append(r["top1"])
            per_seed[r["seed"]].append(r["top1"])
        vc = variance_components(per_issue)
        out.append(
            dict(
                model=model,
                variant=variant,
                seeds=len(per_seed),
                top1_by_seed=" / ".join(pct(sum(v) / len(v)) for _, v in sorted(per_seed.items())),
                seed_share=vc["seed_share"],
                unstable_issues=sum(len(set(v)) > 1 for v in per_issue.values()),
                issues=len(per_issue),
            )
        )
    return out


def _group(rows, keys):
    g = defaultdict(list)
    for r in rows:
        g[tuple(r[k] for k in keys)].append(r)
    return g


def request_profile(rows: list[dict]) -> list[dict]:
    """E0b/W3: request composition and where the time goes (R1-C6, R3-m3)."""
    out = []
    for (model, variant), group in sorted(_group(rows, ("model", "variant")).items()):
        reqs = [q for r in group for q in (r.get("requests") or [])]
        if not reqs:
            continue
        comp = defaultdict(float)
        for q in reqs:
            for k, v in (q.get("tokens") or q.get("chars") or {}).items():
                comp[k] += v
        total = sum(comp.values()) or 1
        top = sorted(comp.items(), key=lambda kv: -kv[1])[:4]
        prefill = [q.get("prefill_seconds") for q in reqs if q.get("prefill_seconds") is not None]
        decode = [q.get("decode_seconds") for q in reqs if q.get("decode_seconds") is not None]
        phases = defaultdict(float)
        for r in group:
            for k, v in (r.get("phase_seconds") or {}).items():
                phases[k] += v
        out.append(
            dict(
                model=model,
                variant=variant,
                requests_per_run=len(reqs) / len(group),
                input_per_request=statistics.mean(q.get("input_tokens") or 0 for q in reqs),
                output_per_request=statistics.mean(q.get("output_tokens") or 0 for q in reqs),
                largest_components=", ".join(f"{k} {100 * v / total:.0f}%" for k, v in top),
                # Median of per-request shares: a few requests stalled for minutes on
                # shared GPUs, and a pooled ratio lets them dominate.
                prefill_share=statistics.median(
                    q["prefill_seconds"] / (q["prefill_seconds"] + q["decode_seconds"])
                    for q in reqs
                    if q.get("prefill_seconds") is not None
                    and q.get("decode_seconds") is not None
                    and q["prefill_seconds"] + q["decode_seconds"] > 0
                )
                if prefill and decode
                else None,
                llm_share=phases["llm"] / sum(phases.values()) if phases else None,
                median_request_chars=statistics.median(request_chars(q) for q in reqs),
            )
        )
    return out


def request_chars(request: dict) -> int:
    """Characters sent to the model: system, earlier dialogue and the user message.

    The other entries of `chars` are the payload components inside the user message, so
    adding all entries would count the payload twice.
    """
    chars = request.get("chars") or {}
    if "_user" in chars:
        return chars.get("_system", 0) + chars.get("_dialogue", 0) + chars["_user"]
    return sum(chars.values())


def fork_effects(rows: list[dict]) -> list[dict]:
    """E5: paired reset-minus-continue effects at the first trigger (R2-3, R3-M2)."""
    out = []
    branches = [r for r in rows if r.get("e5_arm") in ("reset", "continue")]
    shadows = [r for r in rows if r.get("e5_arm") == "shadow"]
    for (model, setting), group in sorted(_group(branches, ("model", "e5_setting")).items()):
        by = defaultdict(dict)
        for r in group:
            by[block(r)][r["e5_arm"]] = r
        pairs = [(b["reset"], b["continue"]) for b in by.values() if len(b) == 2]
        if not pairs:
            continue
        units = defaultdict(list)
        for x, y in pairs:
            units[x["repo"]].append(x["mrr"] - y["mrr"])
        diff, low, high = cluster_bootstrap(units)
        gain = sum(x["top1"] and not y["top1"] for x, y in pairs)
        loss = sum(y["top1"] and not x["top1"] for x, y in pairs)
        shadow = [s for s in shadows if s["model"] == model and s["e5_setting"] == setting]
        out.append(
            dict(
                model=model,
                setting=setting,
                shadow_runs=len(shadow),
                triggered=sum(bool(s.get("would_reset_steps")) for s in shadow),
                pairs=len(pairs),
                reset_only_top1=gain,
                continue_only_top1=loss,
                p=mcnemar_exact(gain, loss),
                mrr_diff=diff,
                mrr_ci_low=low,
                mrr_ci_high=high,
                a12_mrr=a12_paired([x["mrr"] for x, _ in pairs], [y["mrr"] for _, y in pairs]),
                pool_reset=sum(x["has_hypotheses"] for x, _ in pairs) / len(pairs),
                pool_continue=sum(y["has_hypotheses"] for _, y in pairs) / len(pairs),
            )
        )
    return out


def defect_did(rows: list[dict]) -> list[dict]:
    """R1-C4/R2-2: difference-in-differences of (full adaptive - observation-only) between the
    v12-equivalent runtime (E1) and jss-r1 (E2), per model, with a repository-cluster interval."""
    out = []
    for model in sorted({r["model"] for r in rows}):
        gaps = {}
        for exp in ("e1", "e2"):
            by = defaultdict(dict)
            for r in rows:
                if r["experiment"] == exp and r["model"] == model:
                    by[(r["instance_id"], r["seed"])][r["variant"]] = r
            gaps[exp] = {
                k: (b["morph"]["repo"], b["morph"]["top1"] - b["stateless_summary"]["top1"])
                for k, b in by.items()
                if "morph" in b and "stateless_summary" in b
            }
        common = set(gaps["e1"]) & set(gaps["e2"])
        if not common:
            continue
        units = defaultdict(list)
        for k in common:
            units[gaps["e1"][k][0]].append(gaps["e2"][k][1] - gaps["e1"][k][1])
        did, low, high = cluster_bootstrap(units)
        out.append(dict(model=model, pairs=len(common), did=did, ci_low=low, ci_high=high))
    return out


def factorial_table(rows: list[dict]) -> list[dict]:
    out = []
    for model in sorted({r["model"] for r in rows}):
        sub = [r for r in rows if r["model"] == model and CELL.fullmatch(r["variant"])]
        if not sub:
            continue
        for outcome in ("top1", "mrr", "has_hypotheses"):
            point = factorial_effects(sub, outcome)
            # Repository-cluster bootstrap of every effect at once.
            repos = sorted({r["repo"] for r in sub})
            by_repo = _group(sub, ("repo",))
            rng = random.Random(SEED)
            draws = defaultdict(list)
            for _ in range(DRAWS // 4):
                sample = [r for rp in (rng.choice(repos) for _ in repos) for r in by_repo[(rp,)]]
                for k, v in factorial_effects(sample, outcome).items():
                    draws[k].append(v)
            for term, value in point.items():
                d = sorted(draws[term])
                out.append(
                    dict(
                        model=model,
                        outcome=outcome,
                        term=term,
                        effect=value,
                        ci_low=d[int(0.025 * len(d))] if d else None,
                        ci_high=d[int(0.975 * len(d)) - 1] if d else None,
                    )
                )
    return out


# ---------------------------------------------------------------- output


def table(rows: list[dict], columns: list[str]) -> list[str]:
    def fmt(v):
        if isinstance(v, bool):
            return "yes" if v else "no"
        if isinstance(v, float):
            return f"{v:.3f}" if abs(v) < 10 else f"{v:.1f}"
        return "–" if v is None else str(v)

    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(fmt(r.get(c)) for c in columns) + " |" for r in rows]
    return lines


def write(out: Path, name: str, rows: list[dict]) -> None:
    if not rows:
        return
    out.mkdir(parents=True, exist_ok=True)
    with (out / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def report(rows: list[dict], experiment: str, out: Path) -> str:
    sub = [r for r in rows if r["experiment"] == experiment]
    lines = [
        f"# {experiment.upper()} summary",
        "",
        f"Records: {len(sub)} (smoke runs excluded).",
        "",
    ]
    desc = [
        dict(model=m, variant=v, budget=b, **describe(g))
        for (m, v, b), g in sorted(_group(sub, ("model", "variant", "budget")).items())
    ]
    for d in desc:
        d["variant"] = NAMES.get(d["variant"], d["variant"])
    lines += ["## Outcomes per condition", ""]
    lines += table(
        desc,
        [
            "model",
            "variant",
            "budget",
            "n",
            "top1",
            "top5",
            "mrr",
            "function_top1",
            "pools",
            "fallback_top1",
            "any_reset",
            "tokens",
            "seconds",
            "budget_stop",
            "ambiguity_duplicates",
        ],
    )
    write(out, "outcomes", desc)
    if experiment in ("e1", "e2", "e6", "e7"):
        comp = comparisons(sub, "morph", ["no_forgetting", "fixed_reset", "stateless_summary"])
        lines += ["", "## Paired file Top-1, full adaptive minus comparator (Holm per model)", ""]
        lines += table(
            comp,
            [
                "model",
                "comparator",
                "pairs",
                "reference_only",
                "comparator_only",
                "diff",
                "ci_low",
                "ci_high",
                "p_holm",
                "equivalent",
                "a12_mrr",
            ],
        )
        write(out, "paired", comp)
        seeds = seed_agreement(sub)
        lines += ["", "## Seed stability (R1-C8)", ""]
        lines += table(
            seeds,
            [
                "model",
                "variant",
                "seeds",
                "top1_by_seed",
                "seed_share",
                "unstable_issues",
                "issues",
            ],
        )
        write(out, "seeds", seeds)
    if experiment == "e7":
        per_budget = []
        for budget in sorted({r["budget"] for r in sub}):
            comp = comparisons(
                [r for r in sub if r["budget"] == budget],
                "morph",
                ["no_forgetting", "fixed_reset", "stateless_summary"],
            )
            per_budget += [dict(budget=budget, **c) for c in comp]
        lines += ["", "## Paired file Top-1 per budget (Holm per model and budget)", ""]
        lines += table(
            per_budget,
            [
                "budget",
                "model",
                "comparator",
                "pairs",
                "reference_only",
                "comparator_only",
                "diff",
                "ci_low",
                "ci_high",
                "p_holm",
            ],
        )
        write(out, "paired_budget", per_budget)
    if experiment == "e4":
        comp = comparisons(
            sub + [r for r in rows if r["experiment"] == "e2"],
            "morph",
            [
                a
                for a in NAMES
                if a.startswith(("coupled", "transcript", "observation_", "evict", "summary_"))
            ],
        )
        lines += ["", "## Arms against full adaptive (E2 reference)", ""]
        lines += table(
            comp,
            [
                "model",
                "comparator",
                "pairs",
                "reference_only",
                "comparator_only",
                "diff",
                "ci_low",
                "ci_high",
                "p_holm",
                "a12_mrr",
            ],
        )
        write(out, "arms", comp)
    if experiment == "e3b":
        pad = padding_contrast(rows)
        lines += ["", "## Padded minus unpadded observation-only view (E2 reference)", ""]
        lines += table(
            pad,
            [
                "model",
                "pairs",
                "top1_padded",
                "top1_plain",
                "padded_only",
                "plain_only",
                "diff",
                "ci_low",
                "ci_high",
                "p",
                "a12_mrr",
                "request_chars_padded",
                "request_chars_plain",
            ],
        )
        write(out, "padding", pad)
    if experiment == "e3":
        eff = factorial_table(sub)
        lines += [
            "",
            "## Factorial effects (+/-1 coding; D dialogue, H hypotheses, "
            "I interpretation, P provenance, R adaptive reset)",
            "",
        ]
        lines += table(eff, ["model", "outcome", "term", "effect", "ci_low", "ci_high"])
        write(out, "effects", eff)
    if experiment == "e5":
        fe = fork_effects(sub)
        lines += ["", "## Forked counterfactuals at the first trigger (reset minus continue)", ""]
        lines += table(
            fe,
            [
                "model",
                "setting",
                "shadow_runs",
                "triggered",
                "pairs",
                "reset_only_top1",
                "continue_only_top1",
                "p",
                "mrr_diff",
                "mrr_ci_low",
                "mrr_ci_high",
                "a12_mrr",
                "pool_reset",
                "pool_continue",
            ],
        )
        write(out, "forks", fe)
    prof = request_profile(sub)
    if prof:
        lines += ["", "## Request composition and time (W3)", ""]
        lines += table(
            prof,
            [
                "model",
                "variant",
                "requests_per_run",
                "input_per_request",
                "output_per_request",
                "largest_components",
                "prefill_share",
                "llm_share",
                "median_request_chars",
            ],
        )
        write(out, "requests", prof)
    text = "\n".join(lines) + "\n"
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.md").write_text(text)
    return text


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rows", nargs="+", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "docs/JSS/revision")
    a = p.parse_args(argv)
    rows = load(a.rows)
    experiments = sorted({r["experiment"] for r in rows})
    for exp in experiments:
        print(report(rows, exp, a.out / exp))
    if {"e1", "e2"} <= set(experiments):
        did = defect_did(rows)
        text = "\n".join(
            ["# Ambiguity defect: difference in differences (E2 minus E1)", ""]
            + table(did, ["model", "pairs", "did", "ci_low", "ci_high"])
        )
        (a.out / "e1e2_defect.md").write_text(text + "\n")
        write(a.out, "e1e2_defect", did)
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
