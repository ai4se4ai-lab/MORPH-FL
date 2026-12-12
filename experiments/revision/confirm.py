"""Confirmatory analysis of E6, exactly as pre-registered (docs/JSS/PREREGISTRATION.md, sections 2, 5, 6).

    python -m experiments.revision.confirm ROWS_DIR... [--out docs/JSS/revision/e6]

It composes the statistical functions of analyze.py, which are unchanged since the frozen tag
`jss-prereg` (same seed, 2,000 bootstrap draws, +/-5 pp margin):

- H1a, H1b: full adaptive (morph) and fixed reset are each equivalent to continuous context
  (no_forgetting) in file Top-1: the 90% repository-cluster bootstrap interval of the paired
  difference per (issue, seed) lies inside (-5, +5) pp. Not corrected.
- H2a, H2b: observation-only (stateless_summary) and O* have higher file Top-1 than continuous
  context: exact McNemar on discordant (issue, seed) pairs, reported two-sided, supported only in
  the stated direction; 95% cluster interval.
- H3: observation-only ends with a nonempty hypothesis pool more often than continuous context
  (exact McNemar). H2a, H2b and H3 form one Holm family over both models.

Models are never pooled. The pre-registered exclusion (sympy__sympy-18667, no file target) is
applied before any analysis. Secondary outcomes are descriptive.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from experiments.revision.analyze import (
    EXCLUDED,
    a12_paired,
    cluster_bootstrap,
    holm,
    load,
    mcnemar_exact,
    table,
    tost,
    write,
)

ROOT = Path(__file__).resolve().parents[2]
CONTINUOUS = "no_forgetting"
ALPHA = 0.05
SECONDARY = [
    ("top1", "file Top-1"),
    ("mrr", "file MRR"),
    ("function_top1", "function Top-1"),
    ("function_mrr", "function MRR"),
    ("backed", "hypothesis-backed Top-1"),
    ("has_hypotheses", "nonempty pool"),
    ("tokens", "tokens"),
    ("seconds", "seconds"),
]


def selected_cell() -> str:
    return json.loads((ROOT / "experiments/revision/selected_cell.json").read_text())["cell"]


def value(r: dict, outcome: str) -> float:
    if outcome == "backed":
        return float(bool(r["top1"] and r.get("top1_hypothesis_backed")))
    v = r.get(outcome)
    return float(bool(v)) if isinstance(v, bool) or outcome == "has_hypotheses" else float(v or 0)


def pairs(rows: list[dict], model: str, variant: str) -> list[tuple[dict, dict]]:
    """(comparator, continuous) records of the same issue and seed."""
    by = defaultdict(dict)
    for r in rows:
        if r["model"] == model:
            by[(r["instance_id"], r["seed"])][r["variant"]] = r
    return [(b[variant], b[CONTINUOUS]) for _, b in sorted(by.items()) if variant in b and CONTINUOUS in b]


def units(ps, outcome="top1") -> dict[str, list[float]]:
    u = defaultdict(list)
    for x, y in ps:
        u[x["repo"]].append(value(x, outcome) - value(y, outcome))
    return u


def equivalence(rows, model, variant, hid) -> dict:
    ps = pairs(rows, model, variant)
    u = units(ps)
    diff, lo95, hi95 = cluster_bootstrap(u)
    equivalent, lo90, hi90 = tost(u)
    return dict(
        hypothesis=hid,
        model=model,
        comparator=variant,
        pairs=len(ps),
        diff=diff,
        ci90_low=lo90,
        ci90_high=hi90,
        ci95_low=lo95,
        ci95_high=hi95,
        supported=equivalent,
        decision="equivalent within ±5 pp" if equivalent else "inconclusive",
    )


def superiority(rows, model, variant, hid, outcome) -> dict:
    ps = pairs(rows, model, variant)
    gain = sum(bool(value(x, outcome)) and not value(y, outcome) for x, y in ps)
    loss = sum(bool(value(y, outcome)) and not value(x, outcome) for x, y in ps)
    diff, lo, hi = cluster_bootstrap(units(ps, outcome))
    return dict(
        hypothesis=hid,
        model=model,
        comparator=variant,
        outcome=outcome,
        pairs=len(ps),
        comparator_only=gain,
        continuous_only=loss,
        diff=diff,
        ci95_low=lo,
        ci95_high=hi,
        p=mcnemar_exact(gain, loss),
    )


def confirmatory(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    cell = selected_cell()
    models = sorted({r["model"] for r in rows})
    h1 = [
        equivalence(rows, m, v, h)
        for m in models
        for v, h in (("morph", "H1a"), ("fixed_reset", "H1b"))
    ]
    family = [
        superiority(rows, m, v, h, o)
        for m in models
        for v, h, o in (
            ("stateless_summary", "H2a", "top1"),
            (cell, "H2b", "top1"),
            ("stateless_summary", "H3", "has_hypotheses"),
        )
    ]
    for row, p in zip(family, holm([f["p"] for f in family])):
        row["p_holm"] = p
        row["supported"] = p < ALPHA and row["comparator_only"] > row["continuous_only"]
    return h1, family


def secondary(rows: list[dict]) -> list[dict]:
    out = []
    for m in sorted({r["model"] for r in rows}):
        for v in sorted({r["variant"] for r in rows if r["model"] == m}):
            g = [r for r in rows if r["model"] == m and r["variant"] == v]
            row = dict(model=m, variant=v, runs=len(g))
            for o, _ in SECONDARY:
                # Function measures count only issues with function targets (value None otherwise).
                eligible = [r for r in g if not o.startswith("function") or r.get(o) is not None]
                row[o] = sum(value(r, o) for r in eligible) / len(eligible)
            if v != CONTINUOUS:
                ps = pairs(rows, m, v)
                row["mrr_diff"], row["mrr_low"], row["mrr_high"] = cluster_bootstrap(units(ps, "mrr"))
                row["a12_mrr"] = a12_paired([x["mrr"] for x, _ in ps], [y["mrr"] for _, y in ps])
            out.append(row)
    return out


def decisions(h1, family) -> list[str]:
    lines = []
    for h in h1:
        lines.append(f"- {h['hypothesis']} ({h['model']}, {h['comparator']}): {h['decision']}.")
    by = defaultdict(dict)
    for f in family:
        by[f["hypothesis"]][f["model"]] = f["supported"]
    for hid in ("H2a", "H2b", "H3"):
        both = all(by[hid].values())
        some = [m for m, s in by[hid].items() if s]
        verdict = (
            "supported for both models"
            if both
            else f"supported for {', '.join(some)} only" if some else "not supported"
        )
        lines.append(f"- {hid}: {verdict}.")
    h2_both = all(by["H2a"].values()) or all(by["H2b"].values())
    lines.append(
        "- Abstract (section 6): "
        + (
            "H2 holds for both 7B models; the improvement may be stated with its scope."
            if h2_both
            else "H2 does not hold for both models; descriptive statement only."
        )
    )
    return lines


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rows", nargs="+", type=Path)
    p.add_argument("--out", type=Path, default=ROOT / "docs/JSS/revision/e6")
    a = p.parse_args(argv)
    raw = [r for r in load(a.rows) if r["experiment"] in ("e6", "controls")]
    excluded = sorted(EXCLUDED)  # load() drops them
    rows = [r for r in raw if r["experiment"] == "e6"]
    controls = [r for r in raw if r["experiment"] == "controls"]
    a.out.mkdir(parents=True, exist_ok=True)
    h1, family = confirmatory(rows)
    sec = secondary(rows)
    issues = len({r["instance_id"] for r in rows})
    lines = [
        "# E6 confirmatory analysis (pre-registered, doi:10.5281/zenodo.24979167)",
        "",
        f"Records: {len(rows)} on {issues} issues; seeds {sorted({r['seed'] for r in rows})}; "
        f"O* = {selected_cell()}.",
        f"Excluded before analysis: {', '.join(f'{i} ({EXCLUDED[i]})' for i in excluded) or 'none'}.",
        "",
        "## H1: equivalence to continuous context (file Top-1, ±5 pp, 90% cluster interval)",
        "",
    ]
    lines += table(
        h1,
        ["hypothesis", "model", "comparator", "pairs", "diff", "ci90_low", "ci90_high", "decision"],
    )
    lines += ["", "## H2 and H3: superiority over continuous context (exact McNemar, Holm over 6)", ""]
    lines += table(
        family,
        [
            "hypothesis",
            "model",
            "comparator",
            "outcome",
            "pairs",
            "comparator_only",
            "continuous_only",
            "diff",
            "ci95_low",
            "ci95_high",
            "p",
            "p_holm",
            "supported",
        ],
    )
    lines += ["", "## Decisions (section 6)", ""] + decisions(h1, family)
    lines += [
        "",
        "## Secondary outcomes (descriptive)",
        "",
        "Means per run; mrr_diff is the paired file-MRR difference to continuous context with its",
        "95% cluster interval; backed = hypothesis-backed Top-1.",
        "",
    ]
    lines += table(
        sec,
        ["model", "variant", "runs"]
        + [o for o, _ in SECONDARY]
        + ["mrr_diff", "mrr_low", "mrr_high", "a12_mrr"],
    )
    if controls:
        ctl = [
            dict(
                variant=v,
                runs=len(g := [r for r in controls if r["variant"] == v]),
                top1=sum(r["top1"] for r in g) / len(g),
                mrr=sum(r["mrr"] for r in g) / len(g),
            )
            for v in sorted({r["variant"] for r in controls})
        ]
        lines += ["", "## LLM-free controls (descriptive)", ""]
        lines += table(ctl, ["variant", "runs", "top1", "mrr"])
    lines += [
        "",
        "Robustness check: the mixed-effects logistic model of section 5 was not fitted, because no",
        "GLMM package is available in the analysis environment; no decision depends on it.",
    ]
    (a.out / "confirmatory.md").write_text("\n".join(lines) + "\n")
    write(a.out, "h1", h1)
    write(a.out, "h2_h3", family)
    write(a.out, "secondary", sec)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
