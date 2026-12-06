import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "figures_completed_study", ROOT / "docs/JSS/scripts/figures_completed_study.py"
)
figs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(figs)


def test_figure_data_reproduces_tables_and_saved_intervals():
    rows, cell, bm25 = figs.load()
    figs.check(rows, cell, bm25)  # raises on any mismatch with Tables 6-9 or report.md


def test_rank_bins():
    assert [figs.rank_bin(x) for x in (1.0, 0.5, 0.2, 0.1, 1 / 11, 0.0)] == [0, 1, 1, 2, 3, 4]
