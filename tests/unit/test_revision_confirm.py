import json
from pathlib import Path

from experiments.revision import confirm


def _rows(cell):
    """Two models; 10 repositories x 4 issues x 3 seeds. Observation-only and O* win 30 extra
    pairs for qwen; resets equal continuous; deepseek shows no difference anywhere."""
    rows = []
    for model in ("qwen7b", "deepseek7b"):
        for repo in range(10):
            for issue in range(4):
                for seed in (1, 2, 3):
                    base = int(issue == 0)
                    win = int(model == "qwen7b" and issue == 1)
                    for variant, hit, pool in (
                        ("no_forgetting", base, 0),
                        ("morph", base, 0),
                        ("fixed_reset", base, 0),
                        ("stateless_summary", base or win, win),
                        (cell, base or win, 0),
                    ):
                        rows.append(
                            dict(
                                experiment="e6",
                                key=json.dumps([model, repo, issue, seed, variant]),
                                model=model,
                                variant=variant,
                                repo=f"r{repo}",
                                instance_id=f"r{repo}__i-{issue}",
                                seed=seed,
                                top1=hit,
                                mrr=float(hit),
                                function_top1=0,
                                function_mrr=0.0,
                                has_hypotheses=bool(pool),
                                top1_hypothesis_backed=False,
                                tokens=100,
                                seconds=1.0,
                            )
                        )
    return rows


def test_preregistered_decisions_on_planted_effects():
    cell = confirm.selected_cell()
    h1, family = confirm.confirmatory(_rows(cell))
    assert all(h["supported"] and h["diff"] == 0 for h in h1)  # resets identical -> equivalent
    got = {(f["hypothesis"], f["model"]): f for f in family}
    assert len(family) == 6
    for hid in ("H2a", "H2b", "H3"):
        q = got[(hid, "qwen7b")]
        assert (q["comparator_only"], q["continuous_only"], q["pairs"]) == (30, 0, 120)
        assert q["supported"] and q["p_holm"] < 0.05
        d = got[(hid, "deepseek7b")]
        assert (d["comparator_only"], d["continuous_only"]) == (0, 0) and not d["supported"]
    lines = confirm.decisions(h1, family)
    assert "- H2a: supported for qwen7b only." in lines
    assert lines[-1].endswith("descriptive statement only.")


def test_exclusion_is_applied_before_analysis(tmp_path):
    cell = confirm.selected_cell()
    rows = _rows(cell)
    rows += [dict(r, instance_id="sympy__sympy-18667", key=r["key"] + "x") for r in rows[:5]]
    path = tmp_path / "run" / "rows.jsonl"
    path.parent.mkdir()
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    confirm.main([str(tmp_path), "--out", str(tmp_path / "out")])
    text = (tmp_path / "out/confirmatory.md").read_text()
    assert "on 40 issues" in text and "sympy__sympy-18667 (the patch" in text
    assert Path(tmp_path / "out/h2_h3.csv").exists()
