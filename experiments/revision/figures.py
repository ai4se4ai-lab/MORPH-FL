"""Figures for the revised paper (R4-m2), generated from run records only — no hand edits.

    python -m experiments.revision.figures ROWS_DIR... [--experiment e2] [--out docs/JSS/figures]

F1 paired file Top-1 difference to continuous context, per policy and model (and O* when the
   records contain it), with 95% repository-cluster bootstrap intervals.
F2 file Top-1 split into hypothesis-backed hits and retrieval-fallback hits, with the share of
   runs that end with a nonempty hypothesis pool.
F3 median cumulative tokens by attempt, with the budget (E2 drafts). For E6 the paper uses
   rev_f3_violins_e6: per-run violins of requests, request length, output length and seconds,
   per model and policy (with O*), annotated with A12 against continuous context.
F4 (--experiment e3) main effects of the five E3 factors on file Top-1 and on ending with a
   nonempty hypothesis pool, per model, with 95% repository-cluster bootstrap intervals.
F5 (--experiment e5) forked branches at the first trigger: paired file Top-1 of reset minus
   continue, and the share of runs ending with a nonempty hypothesis pool in each branch.
F6 (--experiment e7) file Top-1 by token budget, per policy and model.
F7 (--experiment e6) per-repository paired file Top-1 difference to continuous context for the
   observation-only view and O*, with 95% issue-level bootstrap intervals, and the pooled
   estimate with its repository-cluster interval.

Every figure is written as PDF; their SHA-256 digests go to figures.json next to them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from experiments.revision.analyze import block, cluster_bootstrap, factorial_table, load  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/JSS/figures"
# Fixed categorical order (validated: CVD and normal-vision separation pass; contrast below 3:1
# for slots 2-4, so every mark is also labeled and has its own marker shape).
POLICIES = [
    ("no_forgetting", "Continuous", "#257de0", "o"),
    ("morph", "Full adaptive", "#f47230", "s"),
    ("fixed_reset", "Fixed reset", "#00b894", "D"),
    ("stateless_summary", "Observation-only", "#f2a600", "^"),
]
MODELS = [("qwen7b", "Qwen2.5-Coder-7B"), ("deepseek7b", "DeepSeek-Coder-6.7B")]
TEXT, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
BUDGET = 32000
ATTEMPTS = 10

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 8,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": TEXT,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "svg.hashsalt": "morph-fl",
    }
)


def by_cell(rows):
    out = defaultdict(list)
    for r in rows:
        out[(r["model"], r["variant"])].append(r)
    return out


def paired_diff(rows, model, variant, reference="no_forgetting"):
    pairs = defaultdict(dict)
    for r in rows:
        if r["model"] == model and r["variant"] in (variant, reference):
            pairs[(r["instance_id"], r["seed"])][r["variant"]] = r
    units = defaultdict(list)
    for p in pairs.values():
        if variant in p and reference in p:
            units[p[variant]["repo"]].append(p[variant]["top1"] - p[reference]["top1"])
    return cluster_bootstrap(dict(units))


def f1_conditions(rows):
    """The three published policies, plus O* (E6) when the records contain it. O* is drawn in
    the neutral ink with its own marker; it is identified by its axis label, not by color."""
    extra = sorted({r["variant"] for r in rows if r["variant"].startswith("cell_")})
    return POLICIES[1:] + [(c, "O* (minimal view)", MUTED, "v") for c in extra]


def f1(rows, ax_row):
    for ax, (model, title) in zip(ax_row, MODELS):
        ys = []
        for y, (variant, label, color, marker) in enumerate(f1_conditions(rows)):
            mean, lo, hi = paired_diff(rows, model, variant)
            ax.plot([100 * lo, 100 * hi], [y, y], color=color, lw=2, solid_capstyle="round")
            ax.plot(100 * mean, y, marker=marker, ms=7, color=color, mec="white", mew=1.5)
            ax.annotate(
                f"{100 * mean:+.1f}",
                (100 * hi, y),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
                color=TEXT,
            )
            ys.append(label)
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_yticks(range(len(ys)), ys)
        ax.set_ylim(-0.6, len(ys) - 0.4)
        ax.invert_yaxis()
        ax.set_title(title, color=TEXT, loc="left", fontsize=9)
        ax.set_xlabel("Top-1 minus continuous (pp)")
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)


def f2(rows, ax_row):
    cells = by_cell(rows)
    for ax, (model, title) in zip(ax_row, MODELS):
        for y, (variant, label, color, _) in enumerate(POLICIES):
            g = cells[(model, variant)]
            backed = 100 * statistics.mean(
                bool(r["top1"] and r["top1_hypothesis_backed"]) for r in g
            )
            total = 100 * statistics.mean(r["top1"] for r in g)
            pools = 100 * statistics.mean(bool(r["has_hypotheses"]) for r in g)
            ax.barh(y, backed, color=color, height=0.6)
            ax.barh(
                y,
                total - backed,
                left=backed + 0.4,
                color="white",
                edgecolor=color,
                hatch="////",
                height=0.6,
                lw=1,
            )
            ax.annotate(
                f"{total:.0f}%  (pool {pools:.0f}%)",
                (total, y),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
                color=TEXT,
            )
        ax.set_yticks(range(len(POLICIES)), [p[1] for p in POLICIES])
        ax.invert_yaxis()
        ax.set_xlim(0, 75)
        ax.set_title(title, color=TEXT, loc="left", fontsize=9)
        ax.set_xlabel("File Top-1 (% of runs)")
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)


def f3(rows, ax_row):
    cells = by_cell(rows)
    for ax, (model, title) in zip(ax_row, MODELS):
        for variant, label, color, marker in POLICIES:
            curves = []
            for r in cells[(model, variant)]:
                total, curve = 0, []
                for q in r["requests"]:
                    total += (q.get("input_tokens") or 0) + (q.get("output_tokens") or 0)
                    curve.append(total)
                curves.append(curve)
            # A run that has stopped keeps its final total: the curve is the median token use
            # after k attempts over all runs, not over the runs still going (no survivorship).
            xs = list(range(1, ATTEMPTS + 1))
            ys = [
                statistics.median(c[min(k, len(c)) - 1] if c else 0 for c in curves) / 1000
                for k in xs
            ]
            ax.plot(xs, ys, color=color, lw=2, marker=marker, ms=5, mec="white", mew=1, label=label)
        ax.axhline(BUDGET / 1000, color=MUTED, lw=1, ls=(0, (4, 3)))
        ax.annotate("budget", (1, BUDGET / 1000), xytext=(0, 3), textcoords="offset points")
        ax.set_title(title, color=TEXT, loc="left", fontsize=9)
        ax.set_xlabel("Attempt")
        ax.set_ylabel("Median cumulative tokens (thousands)")
        ax.set_xlim(0.5, ATTEMPTS + 0.5)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)


def a12(x, y) -> float:
    """Vargha-Delaney A12: the probability that a value drawn from x exceeds one drawn from y,
    counting ties as one half."""
    import bisect

    ys = sorted(y)
    wins = 0.0
    for a in x:
        lo, hi = bisect.bisect_left(ys, a), bisect.bisect_right(ys, a)
        wins += lo + 0.5 * (hi - lo)
    return wins / (len(x) * len(ys))


def _mean_per_request(key):
    return lambda r: statistics.mean(q.get(key) or 0 for q in r["requests"]) if r["requests"] else 0


# Per-run cost measures of the violin figure: (title, value of a run, divisor).
COST_MEASURES = [
    ("LLM requests per run", lambda r: len(r["requests"]), 1),
    ("Request length, k tokens", _mean_per_request("input_tokens"), 1000),
    ("Output tokens per request", _mean_per_request("output_tokens"), 1),
    ("Seconds per run", lambda r: r["seconds"], 1),
]


def violin_conditions(rows):
    """The four published policies, plus O* (E6) when the records contain it."""
    extra = sorted({r["variant"] for r in rows if r["variant"].startswith("cell_")})
    return POLICIES + [(c, "O*", MUTED, "v") for c in extra]


def f3_violins(rows, out: Path, name: str) -> Path:
    """Per-run distributions of four cost measures (columns) per LLM (rows) and policy, as
    violins with the median and interquartile range, and A12 against continuous context."""
    import numpy as np

    cells = by_cell(rows)
    conds = violin_conditions(rows)
    fig, axes = plt.subplots(
        len(MODELS), len(COST_MEASURES), figsize=(7.2, 4.0), sharex=True, squeeze=False
    )
    for i, (model, mtitle) in enumerate(MODELS):
        for j, (title, value, scale) in enumerate(COST_MEASURES):
            ax = axes[i][j]
            data = [
                np.array([value(r) / scale for r in cells[(model, v)]], dtype=float)
                for v, *_ in conds
            ]
            ref = data[0]
            pos = np.arange(1, len(conds) + 1)
            # Axis range from the 1st to 99th percentile of all runs, so that a few very long
            # runs do not flatten the bodies; the violins themselves use every run.
            pooled = np.concatenate([d for d in data if d.size])
            lo, hi = np.percentile(pooled, [1, 99])
            pad = 0.08 * (hi - lo)
            discrete = j == 0
            for k, ((_, _, color, _), d) in enumerate(zip(conds, data)):
                if not d.size:
                    continue
                body = ax.violinplot(
                    d, [pos[k]], widths=0.82, showextrema=False,
                    bw_method=0.45 if discrete else "scott",
                )["bodies"][0]
                body.set_facecolor(color)
                body.set_edgecolor(color)
                body.set_alpha(0.35)
                body.set_linewidth(0.8)
                q1, med, q3 = np.percentile(d, [25, 50, 75])
                ax.vlines(pos[k], q1, q3, color=color, lw=3.2, zorder=3)
                ax.scatter(pos[k], med, s=16, color="white", edgecolor=TEXT, lw=0.7, zorder=4)
                label = "ref." if k == 0 else f"{a12(d, ref):.2f}"
                ax.annotate(
                    label, (pos[k], hi + 0.55 * pad), ha="center", va="bottom", fontsize=6,
                    color=MUTED if k == 0 else TEXT,
                )
            ax.set_ylim(max(0, lo - pad), hi + 2.6 * pad)
            ax.set_xticks(pos)
            ax.set_xticklabels(
                [c[1].replace("Observation-only", "Obs.-only").replace("Full adaptive", "Adaptive")
                 .replace("Fixed reset", "Fixed").replace("Continuous", "Cont.") for c in conds],
                rotation=40, ha="right",
            )
            ax.grid(axis="y", color=GRID, lw=0.8)
            ax.set_axisbelow(True)
            ax.tick_params(axis="x", length=0)
            if i == 0:
                ax.set_title(f"({'abcd'[j]}) {title}", color=TEXT, loc="left", fontsize=7.5)
            if j == 0:
                ax.set_ylabel(mtitle, fontsize=8.5, color=TEXT, labelpad=6)
    fig.tight_layout(h_pad=0.6, w_pad=0.8)
    path = out / f"{name}.pdf"
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out / f"{name}.png", dpi=160)
    plt.close(fig)
    return path


FACTORS = [
    ("D", "D  dialogue shown"),
    ("H", "H  hypotheses shown"),
    ("I", "I  interpretation shown"),
    ("P", "P  detailed provenance"),
    ("R", "R  adaptive reset"),
]
F4_OUTCOMES = [
    ("top1", "file Top-1", POLICIES[0][2], "o", -0.14),
    ("has_hypotheses", "nonempty hypothesis pool", POLICIES[1][2], "s", 0.14),
]


def f4(rows, ax_row):
    effects = {(e["model"], e["outcome"], e["term"]): e for e in factorial_table(rows)}
    for ax, (model, title) in zip(ax_row, MODELS):
        for outcome, label, color, marker, dy in F4_OUTCOMES:
            for y, (term, _) in enumerate(FACTORS):
                e = effects[(model, outcome, term)]
                ax.plot(
                    [100 * e["ci_low"], 100 * e["ci_high"]],
                    [y + dy, y + dy],
                    color=color,
                    lw=2,
                    solid_capstyle="round",
                )
                ax.plot(
                    100 * e["effect"],
                    y + dy,
                    marker=marker,
                    ls="none",
                    ms=6,
                    color=color,
                    mec="white",
                    mew=1.2,
                    label=label if y == 0 else None,
                )
        ax.axvline(0, color=MUTED, lw=1)
        ax.set_yticks(range(len(FACTORS)), [f[1] for f in FACTORS])
        ax.tick_params(axis="y", labelleft=ax is ax_row[0])
        ax.set_ylim(-0.6, len(FACTORS) - 0.4)
        ax.invert_yaxis()
        ax.set_title(title, color=TEXT, loc="left", fontsize=9)
        ax.set_xlabel("Effect of showing / enabling (percentage points)")
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)


SETTINGS = {
    "default": "default",
    "lowered": "lowered thresholds",
    "misdirection": "misleading clue",
}


def fork_pairs(rows):
    """(model, setting) -> [(reset, continue)] paired on the same shadow run."""
    by = defaultdict(lambda: defaultdict(dict))
    for r in rows:
        if r.get("e5_arm") in ("reset", "continue"):
            by[(r["model"], r["e5_setting"])][block(r)][r["e5_arm"]] = r
    return {
        k: [(b["reset"], b["continue"]) for b in v.values() if len(b) == 2] for k, v in by.items()
    }


def f5(rows, ax_row):
    pairs = fork_pairs(rows)
    keys = [(m, s) for m, _ in MODELS for s in SETTINGS if (m, s) in pairs]
    names = dict(MODELS)
    labels = [f"{names[m].split('-')[0]}, {SETTINGS[s]}" for m, s in keys]
    left, right = ax_row
    reset_c, cont_c = POLICIES[1][2], POLICIES[0][2]
    for y, k in enumerate(keys):
        units = defaultdict(list)
        for x, c in pairs[k]:
            units[x["repo"]].append(x["top1"] - c["top1"])
        mean, lo, hi = cluster_bootstrap(dict(units))
        left.plot([100 * lo, 100 * hi], [y, y], color=reset_c, lw=2, solid_capstyle="round")
        left.plot(100 * mean, y, marker="s", ms=6, color=reset_c, mec="white", mew=1.2)
        left.annotate(
            f"n = {len(pairs[k])}",
            (100 * hi, y),
            xytext=(4, 0),
            textcoords="offset points",
            va="center",
            color=MUTED,
        )
        pr = 100 * statistics.mean(x["has_hypotheses"] for x, _ in pairs[k])
        pc = 100 * statistics.mean(c["has_hypotheses"] for _, c in pairs[k])
        right.plot([pc, pr], [y, y], color=GRID, lw=3, zorder=1)
        right.plot(
            pc,
            y,
            marker="o",
            ls="none",
            ms=6,
            color=cont_c,
            mec="white",
            mew=1.2,
            label="continue" if y == 0 else None,
            zorder=2,
        )
        right.plot(
            pr,
            y,
            marker="s",
            ls="none",
            ms=6,
            color=reset_c,
            mec="white",
            mew=1.2,
            label="reset" if y == 0 else None,
            zorder=2,
        )
    left.axvline(0, color=MUTED, lw=1)
    left.set_xlabel("File Top-1, reset minus continue (pp)")
    right.set_xlabel("Runs ending with a nonempty pool (%)")
    right.set_xlim(0, 105)
    for ax in ax_row:
        ax.set_yticks(range(len(keys)), labels)
        ax.set_ylim(-0.6, len(keys) - 0.4)
        ax.invert_yaxis()
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    right.tick_params(axis="y", labelleft=False)


def f6(rows, ax_row):
    cells = defaultdict(list)
    for r in rows:
        cells[(r["model"], r["variant"], r["budget"])].append(r["top1"])
    budgets = sorted({r["budget"] for r in rows})
    for ax, (model, title) in zip(ax_row, MODELS):
        for variant, label, color, marker in POLICIES:
            pts = [(b, cells[(model, variant, b)]) for b in budgets if cells[(model, variant, b)]]
            ax.plot(
                [b / 1000 for b, _ in pts],
                [100 * statistics.mean(g) for _, g in pts],
                color=color,
                lw=2,
                marker=marker,
                ms=5,
                mec="white",
                mew=1,
                label=label,
            )
        ax.set_title(title, color=TEXT, loc="left", fontsize=9)
        ax.set_xlabel("Token budget (thousands)")
        ax.set_ylabel("File Top-1 (% of runs)")
        ax.set_xticks([b / 1000 for b in budgets])
        ax.set_ylim(30, 60)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)


def repo_effects(rows, model, variant, reference="no_forgetting", draws=2000, seed=20261204):
    """Per repository: mean paired Top-1 difference over (issue, seed) pairs and a 95% interval
    that resamples issues (all seeds of an issue together) within the repository."""
    import random

    by = defaultdict(dict)
    for r in rows:
        if r["model"] == model and r["variant"] in (variant, reference):
            by[(r["repo"], r["instance_id"], r["seed"])][r["variant"]] = r["top1"]
    issues = defaultdict(lambda: defaultdict(list))
    for (repo, iid, _), v in by.items():
        if variant in v and reference in v:
            issues[repo][iid].append(v[variant] - v[reference])
    out = {}
    rng = random.Random(seed)
    for repo, per_issue in sorted(issues.items()):
        keys = sorted(per_issue)
        vals = [d for k in keys for d in per_issue[k]]
        means = []
        for _ in range(draws):
            sample = [d for k in (rng.choice(keys) for _ in keys) for d in per_issue[k]]
            means.append(sum(sample) / len(sample))
        means.sort()
        out[repo] = (sum(vals) / len(vals), means[int(0.025 * draws)], means[int(0.975 * draws) - 1], len(keys))
    return out


def f7(rows, ax_row):
    cell = next(iter(sorted({r["variant"] for r in rows if r["variant"].startswith("cell_")})), None)
    shown = [("stateless_summary", "Observation-only", POLICIES[3][2], "^", -0.17)]
    if cell:
        shown.append((cell, "O* (minimal view)", MUTED, "v", 0.17))
    repos = sorted({r["repo"] for r in rows})
    for ax, (model, title) in zip(ax_row, MODELS):
        for variant, label, color, marker, dy in shown:
            eff = repo_effects(rows, model, variant)
            for y, repo in enumerate(repos):
                mean, lo, hi, _ = eff[repo]
                ax.plot([100 * lo, 100 * hi], [y + dy] * 2, color=color, lw=1.2, alpha=0.8)
                ax.plot(100 * mean, y + dy, marker=marker, ms=4.5, color=color, mec="white", mew=0.8,
                        ls="none", label=label if y == 0 else None)
            mean, lo, hi = paired_diff(rows, model, variant)
            y = len(repos) + 0.6 + dy
            ax.plot([100 * lo, 100 * hi], [y, y], color=color, lw=2.2)
            ax.plot(100 * mean, y, marker="D", ms=6, color=color, mec="white", mew=1, ls="none")
        ax.axvline(0, color=MUTED, lw=1)
        n = {repo: len({r["instance_id"] for r in rows if r["repo"] == repo}) for repo in repos}
        ax.set_yticks(
            list(range(len(repos))) + [len(repos) + 0.6],
            [f"{repo.split('/')[1]} ({n[repo]})" for repo in repos] + ["All 249 issues"],
        )
        ax.get_yticklabels()[-1].set_fontweight("bold")
        ax.invert_yaxis()
        ax.set_title(title, color=TEXT, loc="left", fontsize=9)
        ax.set_xlabel("Top-1 minus continuous (pp)")
        ax.grid(axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
    ax_row[1].tick_params(axis="y", labelleft=False)


def draw(name, builder, rows, out: Path, height: float) -> Path:
    fig, axes = plt.subplots(1, 2, figsize=(7.2, height), sharex=builder is not f5)
    builder(rows, axes)
    if builder in (f3, f4, f5, f6, f7):
        handles, labels = axes[1 if builder is f5 else 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False)
        fig.tight_layout(rect=(0, 0, 1, 0.9))
    elif builder is f2:
        from matplotlib.patches import Patch

        fig.legend(
            [
                Patch(facecolor=MUTED),
                Patch(facecolor="white", edgecolor=MUTED, hatch="////"),
            ],
            ["hit from a hypothesis", "hit from the retrieval fallback"],
            loc="upper center",
            ncol=2,
            frameon=False,
        )
        fig.tight_layout(rect=(0, 0, 1, 0.9))
    else:
        fig.tight_layout()
    path = out / f"{name}.pdf"
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(out / f"{name}.png", dpi=110)
    plt.close(fig)
    return path


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rows", nargs="+", type=Path)
    p.add_argument("--experiment", default="e2")
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args(argv)
    rows = [r for r in load(a.rows) if r["experiment"] == a.experiment]
    a.out.mkdir(parents=True, exist_ok=True)
    if a.experiment == "e3":
        made = [draw("rev_f4_factors_e3", f4, rows, a.out, 2.6)]
    elif a.experiment == "e5":
        made = [draw("rev_f5_forks_e5", f5, rows, a.out, 2.4)]
    elif a.experiment == "e7":
        made = [draw("rev_f6_budget_e7", f6, rows, a.out, 2.6)]
    else:
        made = [
            draw(f"rev_f1_top1_diff_{a.experiment}", f1, rows, a.out, 2.0 + 0.25 * any(
                r["variant"].startswith("cell_") for r in rows)),
            draw(f"rev_f2_fallback_{a.experiment}", f2, rows, a.out, 2.2),
            draw(f"rev_f3_tokens_{a.experiment}", f3, rows, a.out, 2.6),
        ]
        if a.experiment == "e6":
            made.append(draw("rev_f7_repos_e6", f7, rows, a.out, 4.0))
            made.append(f3_violins(rows, a.out, "rev_f3_violins_e6"))
    digests = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in made}
    index = a.out / "figures.json"
    old = json.loads(index.read_text()) if index.exists() else {}
    index.write_text(json.dumps(old | digests, indent=2, sort_keys=True) + "\n")
    for p in made:
        print(p.relative_to(ROOT), digests[p.name][:12])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
