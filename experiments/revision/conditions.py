"""Conditions of the JSS revision experiments (docs/JSS/REVISION_PLAN.md, section 4).

A condition is (variant, budget, overrides). Overrides are SearchConfig fields; they are part
of the record key, so the same variant under v12 and jss-r1 never collides.
"""

from __future__ import annotations

import json
from pathlib import Path

from morph_fl.search.config import fractional_cells

ROOT = Path(__file__).resolve().parents[2]
LEGACY = ["morph", "no_forgetting", "fixed_reset", "stateless_summary"]
ARMS = [
    "coupled_lifecycle",
    "transcript_only",
    "observation_deletion",
    "evict_recall",
    "summary_reset",
]
CONTROLS = ["bm25", "graph"]
V12 = {"ambiguity_dedup": False}
BUDGET = 32000
ROUNDS = 16


def selected_cell() -> str | None:
    """O*, frozen in PREREGISTRATION.md before E6 (None until then)."""
    path = ROOT / "experiments/revision/selected_cell.json"
    return json.loads(path.read_text())["cell"] if path.exists() else None


def conditions(experiment: str, pad_chars: int = 0) -> list[tuple[str, int, dict]]:
    if experiment == "e1":
        return [(v, BUDGET, dict(V12)) for v in LEGACY]
    if experiment == "e2":
        return [(v, BUDGET, {}) for v in LEGACY]
    if experiment == "e3":
        return [(c, BUDGET, {}) for c in fractional_cells()]
    if experiment == "e3b":
        if pad_chars <= 0:
            raise ValueError("e3b needs --pad-chars (median continuous request length from E2)")
        return [("stateless_summary", BUDGET, {"pad_chars": pad_chars})]
    if experiment == "e4":
        return [(a, BUDGET, {}) for a in ARMS]
    if experiment == "e6":
        cell = selected_cell()
        if cell is None:
            raise ValueError("E6 requires the pre-registered O* (selected_cell.json)")
        return [(v, BUDGET, {}) for v in LEGACY + [cell]]
    if experiment == "e7":
        return [(v, b, {}) for b in (16000, 48000, 64000) for v in LEGACY]
    if experiment == "controls":
        return [(v, BUDGET, {}) for v in CONTROLS]
    raise ValueError(f"unknown experiment {experiment}")


def key(instance_id, variant, budget, overrides, seed, model, extra=None) -> str:
    return json.dumps(
        [instance_id, variant, budget, overrides, seed, model, extra or {}], sort_keys=True
    )
