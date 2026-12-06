"""Results-section figures of the completed v12 study, generated from the saved score records only.

    python docs/JSS/scripts/figures_completed_study.py [--out docs/JSS/figures] [--png]

Inputs are the records behind the tables of Section 5 (the same ones analyze_completed_study.mjs
reads): experiments/pilot/results/analysis/{scores.csv, controls.json, report.md}. Before drawing,
the script reproduces every aggregate printed in the tables and the saved paired 2,000-draw
repository-cluster intervals; any mismatch aborts, so a figure cannot disagree with a table.

Figure design follows the statistical visualization standards of the academic-paper skill
(imbad0202/academic-research-skills): intervals on every estimate, a colorblind-safe Tol palette
with redundant marker shapes, no dual axes or truncated rate axes, direct labels where possible,
vector PDF at the text-block width (164.6 mm) with STIX text to match the body font.

eval_f1_ranking   Top-k rates per policy with 95% repository-cluster intervals, BM25 reference.
eval_f2_paired    Forest plot of paired file Top-1 differences, full adaptive minus comparator.
eval_f3_issues    Per-issue rank of the first patch file, all policies and both LLMs; empty pools.
eval_f4_process   Resets per run and final-pool availability (RQ2, RQ4).
eval_f5_cost      Per-run distributions of total tokens, output tokens and elapsed time (RQ3).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "experiments/pilot/results/analysis"
OUT = ROOT / "docs/JSS/figures"

SEED, DRAWS = 20261024, 2000  # the paper's stated bootstrap procedure (Section 4.5)
BUDGET = 32000
WIDTH = 164.6 / 25.4  # cas-sc text block, inches

MODELS = [
    ("Qwen/Qwen2.5-Coder-7B-Instruct", "Qwen2.5-Coder-7B"),
    ("deepseek-ai/deepseek-coder-6.7b-instruct", "DeepSeek-Coder-6.7B"),
]
SHORT = {"Qwen/Qwen2.5-Coder-7B-Instruct": "Qwen", "deepseek-ai/deepseek-coder-6.7b-instruct": "DeepSeek"}
MINUS = str.maketrans({"-": "\u2212"})
# Paul Tol "vibrant" subset: CVD-safe as a set; every series also has its own marker.
POLICIES = [
    ("no_forgetting", "Continuous", "#0077BB", "o"),
    ("morph", "Full adaptive", "#EE7733", "s"),
    ("fixed_reset", "Fixed reset", "#009988", "D"),
    ("stateless_summary", "Observation-only", "#EE3377", "^"),
]
NAME = {v: n for v, n, _, _ in POLICIES}
COLOR = {v: c for v, _, c, _ in POLICIES}
MARKER = {v: m for v, _, _, m in POLICIES}
INK, MUTED, GRID, REF = "#222222", "#666666", "#E5E5E5", "#8C8C8C"

plt.rcParams.update(
    {
        "font.family": "STIXGeneral",
        "mathtext.fontset": "stix",
        "font.size": 8.5,
        "axes.titlesize": 9,
        "axes.labelsize": 8.5,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.edgecolor": MUTED,
        "axes.linewidth": 0.6,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelcolor": INK,
        "ytick.labelcolor": INK,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }
)


# ------------------------------------------------------------------------------------- data


def load():
    with open(DATA / "scores.csv", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 400, len(rows)
    for r in rows:
        if r["function_eligible"] != "True":  # no function target: fields are blank
            r["function_top1"] = r["function_mrr"] = "0"
        for k in ("top1", "top5", "top10", "function_top1", "resets", "input_tokens",
                  "output_tokens", "tokens"):
            r[k] = int(float(r[k]))
        for k in ("mrr", "function_mrr", "end_to_end_seconds"):
            r[k] = float(r[k])
        for k in ("has_hypotheses", "function_eligible"):
            r[k] = r[k] == "True"
    controls = json.loads((DATA / "controls.json").read_text())["scores"]
    bm25 = {c["instance_id"]: c for c in controls if c["variant"] == "bm25"}
    assert len(bm25) == 50
    cell = {(r["model_id"], r["variant"], r["instance_id"]): r for r in rows}
    return rows, cell, bm25


def saved_intervals():
    """Paired intervals of the saved 2,000-draw analysis, as printed in Table 7."""
    text = (DATA / "report.md").read_text()
    out = {}
    for model, _ in MODELS:
        block = text.split("## " + model)[1].split("\n## ")[0]
        for m in re.finditer(r"- (\w+): ([+-][\d.]+) percentage points \[([+-][\d.]+), ([+-][\d.]+)\]", block):
            out[(model, m[1])] = tuple(float(x) for x in m.groups()[1:])
    return out


def cluster_bootstrap(clusters: dict[str, list[float]]):
    """Mean and percentile 95% interval, resampling repositories (the original procedure)."""
    values = list(clusters.values())
    point = sum(map(sum, values)) / sum(map(len, values))
    rng = random.Random(SEED)
    draws = []
    for _ in range(DRAWS):
        sample = [rng.choice(values) for _ in values]
        draws.append(sum(map(sum, sample)) / sum(map(len, sample)))
    draws.sort()
    return point, draws[49], draws[1949]


def rate(rows, key, model, variant, filt=lambda r: True):
    clusters = defaultdict(list)
    for r in rows:
        if r["model_id"] == model and r["variant"] == variant and filt(r):
            clusters[r["repo"]].append(float(r[key]))
    return cluster_bootstrap(clusters)


def paired(rows, cell, model, comparator, ids, bm25=None):
    clusters, gain, loss = defaultdict(list), 0, 0
    for i in ids:
        left = cell[(model, "morph", i)]
        right = bm25[i] if comparator == "bm25" else cell[(model, comparator, i)]
        d = left["top1"] - right["top1"]
        gain, loss = gain + (d > 0), loss + (d < 0)
        clusters[left["repo"]].append(d)
    return (*cluster_bootstrap(clusters), gain, loss)


def issue_order(rows):
    """Issues in the order the original analysis paired them (scores.csv order, first model)."""
    seen = []
    for r in rows:
        if r["instance_id"] not in seen:
            seen.append(r["instance_id"])
    return seen


def check(rows, cell, bm25):
    """Reproduce the tables' aggregates and the saved intervals; abort on any difference."""
    expected = {  # Table 6 (file Top-1 hits, function Top-1 hits) and Table 8 (final pools)
        ("Qwen", "morph"): (21, 8, 49), ("Qwen", "no_forgetting"): (21, 8, 49),
        ("Qwen", "fixed_reset"): (21, 7, 49), ("Qwen", "stateless_summary"): (25, 11, 50),
        ("deep", "morph"): (20, 0, 6), ("deep", "no_forgetting"): (20, 0, 6),
        ("deep", "fixed_reset"): (20, 0, 7), ("deep", "stateless_summary"): (20, 6, 47),
    }
    for (m, v), (t1, f1, pools) in expected.items():
        rs = [r for r in rows if r["model_id"].startswith(m) and r["variant"] == v]
        assert len(rs) == 50
        got = (sum(r["top1"] for r in rs), sum(r["function_top1"] for r in rs if r["function_eligible"]),
               sum(r["has_hypotheses"] for r in rs))
        assert got == (t1, f1, pools), (m, v, got)
    assert sum(c["top1"] for c in bm25.values()) == 20
    saved = saved_intervals()
    ids = issue_order(rows)
    for model, _ in MODELS:
        for comp in ("no_forgetting", "fixed_reset", "stateless_summary"):
            d, lo, hi, *_ = paired(rows, cell, model, comp, ids)
            got = tuple(round(100 * x, 1) for x in (d, lo, hi))
            assert got == saved[(model, comp)], (model, comp, got, saved[(model, comp)])


# ---------------------------------------------------------------------------------- helpers


def panel_title(ax, letter, text):
    ax.set_title(f"({letter}) {text}", loc="left", fontsize=9, color=INK, pad=4)


def policy_legend(fig, y=1.0, extra=()):
    handles = [Line2D([], [], color=c, marker=mk, ls="none", ms=5, mec="white", mew=0.6, label=n)
               for _, n, c, mk in POLICIES]
    fig.legend(handles=list(handles) + list(extra), loc="lower center", bbox_to_anchor=(0.5, y),
               ncol=len(handles) + len(extra), handletextpad=0.3, columnspacing=1.4)


def save(fig, out: Path, name: str, png: bool):
    path = out / f"{name}.pdf"
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None, "Creator": None,
                                "Producer": None})
    if png:
        fig.savefig(out / f"{name}.png", dpi=300)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------------- figures


def fig_ranking(rows, bm25):
    """F1: Top-1/5/10 and function Top-1 per policy, 95% cluster intervals, BM25 reference."""
    metrics = [("top1", "File Top-1"), ("top5", "File Top-5"), ("top10", "File Top-10"),
               ("function_top1", "Function Top-1")]
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 2.45), sharey=True)
    offsets = np.linspace(-0.27, 0.27, len(POLICIES))
    ctrl_clusters = defaultdict(lambda: defaultdict(list))
    for c in bm25.values():
        for k, _ in metrics[:3]:
            ctrl_clusters[k][c["repo"]].append(float(c[k]))
    for ax, (model, title), letter in zip(axes, MODELS, "ab"):
        for x, (key, _) in enumerate(metrics):
            if key != "function_top1":
                ref = 100 * cluster_bootstrap(ctrl_clusters[key])[0]
                ax.plot([x - 0.4, x + 0.4], [ref, ref], color=REF, lw=1.1, ls=(0, (3, 2)),
                        zorder=1, solid_capstyle="butt")
            for off, (v, _, color, mk) in zip(offsets, POLICIES):
                filt = (lambda r: r["function_eligible"]) if key == "function_top1" else (lambda r: True)
                p, lo, hi = (100 * t for t in rate(rows, key, model, v, filt))
                ax.plot([x + off] * 2, [lo, hi], color=color, lw=1.4, solid_capstyle="round", zorder=2)
                ax.plot(x + off, p, marker=mk, ms=5.2, color=color, mec="white", mew=0.7, zorder=3)
        ax.axvline(2.5, color=GRID, lw=0.8)
        ax.set_xticks(range(len(metrics)), [m[1] for m in metrics])
        ax.set_xlim(-0.55, len(metrics) - 0.45)
        ax.set_ylim(0, 103)
        ax.set_yticks(range(0, 101, 20))
        ax.spines["left"].set_bounds(0, 100)
        ax.grid(axis="y", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", length=0)
        panel_title(ax, letter, title)
    axes[0].set_ylabel("Issues localized (%)")
    ref = Line2D([], [], color=REF, lw=1.1, ls=(0, (3, 2)), label="BM25 retrieval")
    policy_legend(fig, y=0.98, extra=[ref])
    fig.tight_layout(w_pad=1.5)
    return fig


def fig_paired(rows, cell, bm25):
    """F2: forest plot of paired file Top-1 differences, full adaptive minus comparator."""
    ids = issue_order(rows)
    comps = [("no_forgetting", "Continuous"), ("fixed_reset", "Fixed reset"),
             ("stateless_summary", "Observation-only"), ("bm25", "BM25 retrieval")]
    lines = []
    for model, title in MODELS:
        lines.append(("head", title))
        for comp, label in comps:
            lines.append(("row", label, comp, *paired(rows, cell, model, comp, ids, bm25)))
    fig, ax = plt.subplots(figsize=(WIDTH, 2.75))
    y, yt, yl = 0, [], []
    for item in lines:
        if item[0] == "head":
            ax.text(-31, y, item[1], ha="left", va="center", fontsize=8.5, fontweight="bold",
                    transform=ax.transData, clip_on=False)
            y += 1
            continue
        _, label, comp, d, lo, hi, gain, loss = item
        color = COLOR.get(comp, REF)
        mk = MARKER.get(comp, "X")
        ax.plot([100 * lo, 100 * hi], [y, y], color=color, lw=1.6, solid_capstyle="round")
        ax.plot(100 * d, y, marker=mk, ms=6, color=color, mec="white", mew=0.7, zorder=3)
        ax.text(23.5, y, f"{gain}", ha="center", va="center", fontsize=8)
        ax.text(29, y, f"{loss}", ha="center", va="center", fontsize=8)
        txt = f"{100 * d:+.0f}  [{100 * lo:+.1f}, {100 * hi:+.1f}]"
        txt = txt.replace("+0 ", "0 ").replace("-0.0", "0.0").replace("+0.0", "0.0").translate(MINUS)
        ax.text(39.5, y, txt, ha="center", va="center", fontsize=8)
        yt.append(y)
        yl.append(label)
        y += 1
    ax.set_yticks(yt, yl)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_ylim(y - 0.4, -0.8)
    ax.set_xlim(-20, 20)
    ax.set_xticks(range(-20, 21, 5))
    ax.axvline(0, color=MUTED, lw=0.8, zorder=0)
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Difference in file Top-1 (percentage points); negative favors the comparator")
    for x, head in ((23.5, "Full\nonly"), (29, "Comp.\nonly"), (39.5, "Difference (pp)\n[95% interval]")):
        ax.text(x, -0.75, head, ha="center", va="bottom", fontsize=8, color=MUTED, clip_on=False)
    ax.text(-20, -1.1, "Full adaptive vs.", ha="right", va="bottom", fontsize=8, color=MUTED, clip_on=False)
    fig.subplots_adjust(left=0.2, right=0.66, top=0.88, bottom=0.17)
    return fig


RANK_BINS = [("1", "#08306B"), ("2–5", "#2F7EBC"), ("6–10", "#8DC1DD"), (">10", "#DCEAF6"),
             ("not ranked", "#FFFFFF")]


def rank_bin(mrr: float) -> int:
    if mrr <= 0:
        return 4
    r = round(1 / mrr)
    return 0 if r == 1 else 1 if r <= 5 else 2 if r <= 10 else 3


def fig_issues(rows, cell, bm25):
    """F3: rank of the first patch file per issue; dots mark runs ending with an empty pool."""
    repos = sorted({r["repo"] for r in rows})
    ids = sorted({r["instance_id"] for r in rows},
                 key=lambda i: (bm25[i]["repo"], -bm25[i]["mrr"], i))
    lines = [("BM25 retrieval", None, None)]
    for model, title in MODELS:
        for v, n, _, _ in POLICIES:
            lines.append((n, model, v))
    grid = np.zeros((len(lines), len(ids)), dtype=int)
    empty = []
    for y, (_, model, v) in enumerate(lines):
        for x, i in enumerate(ids):
            rec = bm25[i] if model is None else cell[(model, v, i)]
            grid[y, x] = rank_bin(float(rec["mrr"]))
            if model is not None and not rec["has_hypotheses"]:
                empty.append((x, y))
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    cmap = ListedColormap([c for _, c in RANK_BINS])
    ax.imshow(grid, cmap=cmap, norm=BoundaryNorm(np.arange(-0.5, 5), 5), aspect="auto",
              interpolation="none")
    # cell borders
    ax.set_xticks(np.arange(-0.5, len(ids)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(lines)), minor=True)
    ax.grid(which="minor", color="#C8C8C8", lw=0.35)
    ax.tick_params(which="minor", length=0)
    xs, ys = zip(*empty)
    ax.scatter(xs, ys, s=4, color="#E08214", edgecolors="none", zorder=3)
    # repository separators and labels
    start = 0
    short = {"scikit-learn/scikit-learn": "sklearn", "matplotlib/matplotlib": "mpl",
             "pylint-dev/pylint": "pylint", "pytest-dev/pytest": "pytest"}
    for repo in repos:
        n = sum(1 for i in ids if bm25[i]["repo"] == repo)
        if start:
            ax.axvline(start - 0.5, color=INK, lw=0.8)
        ax.text(start + n / 2 - 0.5, -0.9, short.get(repo, repo.split("/")[1]), ha="center",
                va="bottom", fontsize=7, clip_on=False)
        start += n
    for y in (0.5, 4.5):
        ax.axhline(y, color=INK, lw=0.8)
    ax.set_yticks(range(len(lines)), [ln[0] for ln in lines])
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    tr = ax.get_yaxis_transform()  # x in axes fraction, y in rows
    for y0, (model, _) in zip((2.5, 6.5), MODELS):
        ax.text(-0.205, y0, SHORT[model], rotation=90, ha="center", va="center", fontsize=8.5,
                fontweight="bold", transform=tr, clip_on=False)
        ax.plot([-0.19, -0.19], [y0 - 1.85, y0 + 1.85], color=INK, lw=0.7, transform=tr,
                clip_on=False)
    ax.set_xlim(-0.5, len(ids) - 0.5)
    ax.set_ylim(len(lines) - 0.5, -0.5)
    ax.set_xlabel("Issue (grouped by repository; ordered by BM25 rank within each repository)")
    used = set(np.unique(grid))
    handles = [Patch(facecolor=c, edgecolor="#9A9A9A", lw=0.5, label=lab)
               for k, (lab, c) in enumerate(RANK_BINS) if k in used]
    handles.append(Line2D([], [], marker="o", ls="none", color="#E08214", ms=3,
                          label="empty final pool (retrieval fallback)"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.55, 0.99), ncol=len(handles),
               title="Rank of the first patch file:", title_fontsize=8, alignment="left",
               handlelength=1.2, columnspacing=1.0, handletextpad=0.4)
    fig.legends[0]._legend_box.align = "left"
    fig.subplots_adjust(left=0.2, right=0.995, top=0.86, bottom=0.08)
    return fig


def fig_process(rows):
    """F4: (a) runs by number of resets; (b) final-pool availability with 95% intervals."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(WIDTH, 2.7), gridspec_kw={"width_ratios": [1.35, 1]},
                               sharey=True)
    shades = ["#EDEDED", "#9ECAE1", "#4292C6", "#08519C"]
    labels = []
    y = 0
    ypos = []
    for model, title in MODELS:
        for v, n, color, mk in POLICIES:
            rs = [r for r in rows if r["model_id"] == model and r["variant"] == v]
            counts = [sum(1 for r in rs if min(r["resets"], 3) == k) for k in range(4)]
            left = 0
            for k, c in enumerate(counts):
                if c:
                    a.barh(y, 100 * c / 50, left=left, color=shades[k], height=0.68,
                           edgecolor="white", lw=0.5)
                    if c >= 4:
                        a.text(left + 50 * c / 50, y, str(c), ha="center", va="center", fontsize=7.5,
                               color="white" if k >= 2 else INK)
                    left += 100 * c / 50
            total = sum(r["resets"] for r in rs)
            a.text(101.5, y, f"{total}", ha="left", va="center", fontsize=8)
            p, lo, hi = (100 * t for t in rate(rows, "has_hypotheses", model, v))
            b.plot([lo, hi], [y, y], color=color, lw=1.5, solid_capstyle="round", clip_on=False)
            b.plot(p, y, marker=mk, ms=5.5, color=color, mec="white", mew=0.7, zorder=3,
                   clip_on=False)
            b.text(107, y, f"{sum(r['has_hypotheses'] for r in rs)}/50", ha="left", va="center",
                   fontsize=8)
            labels.append(n)
            ypos.append(y)
            y += 1
        y += 0.6
    a.set_yticks(ypos, labels)
    a.set_ylim(y - 0.9, -0.6)
    a.tick_params(axis="y", length=0)
    for ax in (a, b):
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        ax.set_xlim(0, 100)
        ax.set_xticks(range(0, 101, 25))
    b.set_xlim(0, 103)
    b.spines["bottom"].set_bounds(0, 100)
    a.text(101.5, -0.95, "resets", ha="left", va="bottom", fontsize=8, color=MUTED, clip_on=False)
    b.text(107, -0.95, "pools", ha="left", va="bottom", fontsize=8, color=MUTED, clip_on=False)
    for y0, (model, _) in zip((1.5, 6.1), MODELS):
        a.text(-41, y0, SHORT[model], rotation=90, ha="center", va="center", fontsize=8.5,
               fontweight="bold", clip_on=False)
        a.plot([-38, -38], [y0 - 1.85, y0 + 1.85], color=INK, lw=0.7, clip_on=False)
    a.set_xlabel("Runs (%), by number of resets in the run")
    b.set_xlabel("Runs ending with a nonempty hypothesis pool (%)")
    panel_title(a, "a", "Reset exposure (RQ2)")
    panel_title(b, "b", "Final-pool availability (RQ4)")
    a.legend(handles=[Patch(facecolor=s, label=l) for s, l in zip(shades, ["0", "1", "2", "≥3"])],
             title="Resets per run", ncol=4, loc="lower left", bbox_to_anchor=(0, -0.42),
             title_fontsize=8, handlelength=1.1, columnspacing=1.0)
    a.get_legend()._legend_box.align = "left"
    fig.subplots_adjust(left=0.17, right=0.95, wspace=0.16, top=0.9, bottom=0.27)
    return fig


def fig_cost(rows):
    """F5: per-run distributions of total tokens, output tokens and elapsed seconds (RQ3)."""
    measures = [("tokens", "Total tokens per run (thousands)", 1000),
                ("output_tokens", "Output tokens per run (thousands)", 1000),
                ("end_to_end_seconds", "Elapsed time per run (s)", 1)]
    fig, axes = plt.subplots(2, 3, figsize=(WIDTH, 4.1), sharey=True)
    rng = np.random.default_rng(SEED)
    for row, (model, title) in enumerate(MODELS):
        for col, (key, label, scale) in enumerate(measures):
            ax = axes[row, col]
            for y, (v, n, color, mk) in enumerate(POLICIES):
                vals = np.array([r[key] for r in rows if r["model_id"] == model and r["variant"] == v],
                                dtype=float) / scale
                bp = ax.boxplot(vals, positions=[y], vert=False, widths=0.55, whis=(0, 100),
                                patch_artist=True, manage_ticks=False, showfliers=False)
                for part in ("boxes",):
                    for p in bp[part]:
                        p.set(facecolor=color + "26", edgecolor=color, lw=0.9)
                for part in ("whiskers", "caps"):
                    for p in bp[part]:
                        p.set(color=color, lw=0.9)
                for p in bp["medians"]:
                    p.set(color=color, lw=1.6)
                ax.scatter(vals, y + rng.uniform(-0.2, 0.2, len(vals)), s=3.5, color=color,
                           alpha=0.55, edgecolors="none", zorder=3)
                ax.plot(vals.mean(), y, marker=mk, ms=5.5, color="white", mec=INK, mew=0.8, zorder=4)
            if key == "tokens":
                ax.axvline(BUDGET / 1000, color=MUTED, lw=0.9, ls=(0, (3, 2)))
                ax.text(BUDGET / 1000 - 0.3, -0.55, "budget", ha="right", va="center",
                        fontsize=7.5, color=MUTED)
                ax.set_xlim(15, 33)
            else:
                ax.set_xlim(left=0)
            ax.grid(axis="x", color=GRID, lw=0.6)
            ax.set_axisbelow(True)
            ax.set_ylim(len(POLICIES) - 0.4, -0.9)
            ax.set_xlabel(label)
            ax.tick_params(axis="y", length=0)
        axes[row, 0].set_yticks(range(len(POLICIES)), [p[1] for p in POLICIES])
        for col, ax in enumerate(axes[row]):
            panel_title(ax, "abcdef"[3 * row + col], f"{SHORT[model]}: " + measures[col][1]
                        .split(" per run")[0].replace("Elapsed time", "elapsed time")
                        .replace("Total", "total").replace("Output", "output"))
    for col in range(3):  # shared x per measure so the two LLMs read on one scale
        lo = min(axes[r, col].get_xlim()[0] for r in range(2))
        hi = max(axes[r, col].get_xlim()[1] for r in range(2))
        for r in range(2):
            axes[r, col].set_xlim(lo, hi)
    mean = Line2D([], [], marker="o", ls="none", color="white", mec=INK, ms=5, label="mean (marker shape = policy)")
    dots = Line2D([], [], marker="o", ls="none", color=MUTED, alpha=0.6, ms=3, label="one run")
    box = Patch(facecolor="#BBBBBB40", edgecolor=MUTED, label="quartiles, median; whiskers: min–max")
    fig.legend(handles=[box, mean, dots], loc="lower center", bbox_to_anchor=(0.55, 0.985), ncol=3)
    fig.tight_layout(w_pad=1.2, h_pad=1.0)
    return fig


# ------------------------------------------------------------------------------------- main


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--png", action="store_true", help="also write 300-dpi PNG previews")
    a = p.parse_args(argv)
    rows, cell, bm25 = load()
    check(rows, cell, bm25)
    a.out.mkdir(parents=True, exist_ok=True)
    made = [
        save(fig_ranking(rows, bm25), a.out, "eval_f1_ranking", a.png),
        save(fig_paired(rows, cell, bm25), a.out, "eval_f2_paired", a.png),
        save(fig_issues(rows, cell, bm25), a.out, "eval_f3_issues", a.png),
        save(fig_process(rows), a.out, "eval_f4_process", a.png),
        save(fig_cost(rows), a.out, "eval_f5_cost", a.png),
    ]
    digests = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in made}
    index = a.out / "figures.json"
    old = json.loads(index.read_text()) if index.exists() else {}
    index.write_text(json.dumps(old | digests, indent=2, sort_keys=True) + "\n")
    for f in made:
        print(f, digests[f.name][:12])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
