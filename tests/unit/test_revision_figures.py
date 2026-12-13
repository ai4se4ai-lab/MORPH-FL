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


def test_f5_pairs_reset_with_continue_on_the_same_shadow(tmp_path):
    from experiments.revision.figures import draw, f5, fork_pairs

    rows = []
    for i in range(4):
        for arm, top1 in (("reset", 1), ("continue", 0), ("shadow", 0)):
            rows.append(
                dict(
                    model="qwen7b",
                    e5_setting="default",
                    e5_arm=arm,
                    instance_id=f"x{i}",
                    seed=1,
                    budget=64000,
                    repo="ab"[i % 2],
                    top1=top1,
                    has_hypotheses=1,
                )
            )
    pairs = fork_pairs(rows)
    assert len(pairs[("qwen7b", "default")]) == 4
    assert draw("f5", f5, rows, tmp_path, 2.4).exists()


def test_f6_plots_one_point_per_budget_and_policy(tmp_path):
    import matplotlib.pyplot as plt

    from experiments.revision.figures import MODELS, POLICIES, draw, f6

    rows = [
        dict(model=model, variant=variant, budget=budget, top1=int(budget == 64000))
        for model, _ in MODELS
        for variant, *_ in POLICIES
        for budget in (16000, 48000, 64000)
        for _ in range(2)
    ]
    fig, axes = plt.subplots(1, 2)
    f6(rows, axes)
    for ax in axes:
        assert len(ax.lines) == len(POLICIES)
        for line in ax.lines:
            assert list(line.get_xdata()) == [16, 48, 64]
            assert list(line.get_ydata()) == [0, 0, 100]
    plt.close(fig)
    assert draw("f6", f6, rows, tmp_path, 2.6).exists()


def test_f1_adds_o_star_only_when_present():
    from experiments.revision.figures import POLICIES, f1_conditions

    base = [dict(variant=v) for v, *_ in POLICIES]
    assert [c[0] for c in f1_conditions(base)] == [v for v, *_ in POLICIES[1:]]
    names = [c[0] for c in f1_conditions(base + [dict(variant="cell_D0H0I0P0R0")])]
    assert names[-1] == "cell_D0H0I0P0R0" and len(names) == len(POLICIES)


def test_a12_counts_ties_as_half():
    from experiments.revision.figures import a12

    assert a12([2, 2], [1, 1]) == 1.0
    assert a12([1], [1]) == 0.5
    assert a12([1, 3], [2]) == 0.5


def test_f3_violins_draws_every_policy_and_o_star(tmp_path):
    from experiments.revision.figures import MODELS, POLICIES, f3_violins

    rows = [
        dict(
            model=model,
            variant=variant,
            seconds=10.0 + i + k,
            requests=[dict(input_tokens=1000 * (k + 1), output_tokens=100 + i)] * (k + 2),
        )
        for model, _ in MODELS
        for k, variant in enumerate([v for v, *_ in POLICIES] + ["cell_D0H0I0P0R0"])
        for i in range(6)
    ]
    path = f3_violins(rows, tmp_path, "violins")
    assert path.exists() and path.stat().st_size > 0
