from experiments.revision.traces import e0a, e0d, fmt


def _row(variant, top1, dup, sources, backed):
    return dict(
        experiment="e1",
        model="m",
        variant=variant,
        top1=top1,
        top1_hypothesis_backed=backed,
        ranking_sources=sources,
        requests=[
            dict(ambiguities=3, ambiguity_duplicates=dup, input_tokens=100, tokens={"behavior": 20})
        ],
    )


def test_e0a_counts_duplicates_and_behavior_share():
    rows = [_row("morph", 1, 2, ["hypothesis"], True), _row("morph", 0, 0, ["retrieval"], False)]
    (out,) = e0a(rows)
    assert out["duplicates_per_request"] == 1.0
    assert out["behavior_share"] == 0.2
    assert out["runs_with_duplicates"] == 1
    assert (out["top1_with"], out["top1_without"]) == (1.0, 0.0)


def test_e0d_separates_fallback_from_hypothesis_hits():
    rows = [
        _row("morph", 1, 0, ["retrieval", "hypothesis"], False),
        _row("morph", 1, 0, ["hypothesis", "retrieval"], True),
    ]
    (out,) = e0d(rows)
    assert out["fallback_at_1"] == 0.5
    assert out["fallback_top1"] == 0.5 and out["hypothesis_backed_top1"] == 0.5


def test_fmt_dash_for_undefined():
    assert fmt(float("nan")) == "–" and fmt(0.12345) == 0.123
