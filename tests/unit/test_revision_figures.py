from experiments.revision.figures import paired_diff


def test_paired_diff_is_policy_minus_continuous():
    rows = []
    for i, repo in enumerate(["a", "a", "b", "b"]):
        for variant, top1 in (("no_forgetting", 0), ("stateless_summary", int(i < 2))):
            rows.append(
                dict(instance_id=f"x{i}", seed=1, model="m", variant=variant, repo=repo, top1=top1)
            )
    mean, lo, hi = paired_diff(rows, "m", "stateless_summary")
    assert mean == 0.5 and lo <= mean <= hi


def test_f4_draws_every_factor_and_outcome(tmp_path):
    from experiments.revision.figures import MODELS, draw, f4
    from morph_fl.search.config import fractional_cells

    rows = []
    for model, _ in MODELS:
        for cell in fractional_cells():
            for i, repo in enumerate(["a", "b", "c"]):
                shown_i = cell[cell.index("I") + 1] == "1"
                rows.append(
                    dict(
                        model=model,
                        variant=cell,
                        repo=repo,
                        instance_id=f"x{i}",
                        seed=1,
                        top1=int(not shown_i),
                        mrr=0.5,
                        has_hypotheses=1,
                    )
                )
    path = draw("f4", f4, rows, tmp_path, 2.6)
    assert path.exists() and path.stat().st_size > 0
