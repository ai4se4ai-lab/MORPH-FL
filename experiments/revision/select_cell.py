"""Select O* from the E3 results by the rule in docs/JSS/PREREGISTRATION.md section 4.

    python -m experiments.revision.select_cell ROWS_DIR... [--write]

Rule: among the 16 E3 configurations, the highest mean file MRR averaged over the two 7B models
and three seeds on the 50 exploratory issues; ties (difference < 0.005) go to the configuration
that shows fewer request components (D, H, I, P at their + level), then to the lexicographically
smaller name. The script refuses to select unless every cell has every (issue, model, seed).
With --write it stores experiments/revision/selected_cell.json, which E6 reads.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

from experiments.revision.analyze import load
from morph_fl.search.config import fractional_cells

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "experiments/revision/selected_cell.json"
TIE = 0.005
MODELS = ("deepseek7b", "qwen7b")
SEEDS = (1, 2, 3)


def shown(cell: str) -> int:
    """Request components shown: D, H, I, P at their + level."""
    return sum(int(b) for b in re.findall(r"[DHIP](\d)", cell))


def table(rows: list[dict]) -> list[dict]:
    """Mean file MRR per cell, model-balanced: the mean over models of the per-model means."""
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["variant"]][r["model"]].append(r["mrr"] or 0.0)
    out = []
    for cell in fractional_cells():
        per_model = {m: statistics.mean(by[cell][m]) for m in MODELS if by[cell][m]}
        out.append(
            dict(
                cell=cell,
                mrr=statistics.mean(per_model.values()) if per_model else float("nan"),
                **{f"mrr_{m}": per_model.get(m) for m in MODELS},
                n=sum(len(by[cell][m]) for m in MODELS),
                shown=shown(cell),
            )
        )
    return out


def coverage(rows: list[dict], issues: int) -> list[str]:
    """Cells or (model, seed) combinations missing runs."""
    have = defaultdict(set)
    for r in rows:
        have[(r["variant"], r["model"], r["seed"])].add(r["instance_id"])
    return [
        f"{c} {m} seed {s}: {len(have[(c, m, s)])}/{issues}"
        for c in fractional_cells()
        for m in MODELS
        for s in SEEDS
        if len(have[(c, m, s)]) < issues
    ]


def select(cells: list[dict]) -> dict:
    best = max(c["mrr"] for c in cells)
    tied = [c for c in cells if best - c["mrr"] < TIE]
    return min(tied, key=lambda c: (c["shown"], c["cell"])) | dict(tied=[c["cell"] for c in tied])


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rows", nargs="+", type=Path)
    p.add_argument("--issues", type=int, default=50)
    p.add_argument("--write", action="store_true")
    a = p.parse_args(argv)
    rows = [r for r in load(a.rows) if r["experiment"] == "e3" and r["model"] in MODELS]
    missing = coverage(rows, a.issues)
    cells = sorted(table(rows), key=lambda c: -c["mrr"])
    for c in cells:
        print(
            f"{c['cell']}  mrr={c['mrr']:.4f}  qwen={c['mrr_qwen7b'] or float('nan'):.4f}  "
            f"deepseek={c['mrr_deepseek7b'] or float('nan'):.4f}  shown={c['shown']}  n={c['n']}"
        )
    if missing:
        print(
            f"INCOMPLETE: {len(missing)} (cell, model, seed) groups lack runs, e.g. {missing[:3]}"
        )
        return 1
    chosen = select(cells)
    print(f"O* = {chosen['cell']} (tied within {TIE}: {chosen['tied']})")
    if a.write:
        TARGET.write_text(
            json.dumps(
                dict(
                    cell=chosen["cell"],
                    rule="PREREGISTRATION.md section 4",
                    mrr=round(chosen["mrr"], 4),
                    tied=chosen["tied"],
                    runs=len(rows),
                ),
                indent=2,
            )
            + "\n"
        )
        print(f"wrote {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
