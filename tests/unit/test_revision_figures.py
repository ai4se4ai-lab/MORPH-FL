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
