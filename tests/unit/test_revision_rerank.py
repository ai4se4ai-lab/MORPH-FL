from experiments.revision.rerank import PUBLISHED, file_metrics, rerank, rescore


def _row():
    return dict(
        hypotheses=[
            dict(id="a", path="x.py", score=-0.25),
            dict(id="b", path="y.py", score=1.0),
            dict(id="c", path="z.py", score=0.0),
        ],
        assessments=[
            dict(hypothesis_id="a", scope="source_presence_only", verdict="contradicts"),
            dict(hypothesis_id="b", scope="static_structure_only", verdict="supports"),
            dict(hypothesis_id="b", scope="causal_prediction", verdict="inconclusive"),
        ],
    )


def test_rescore_reproduces_published_scores():
    scores = rescore(_row(), PUBLISHED)
    assert {k: s for k, (_, s) in scores.items()} == {"a": -0.25, "b": 1.0, "c": 0.0}
    assert set(rescore(_row(), PUBLISHED, only_assessed=True)) == {"a", "b"}


def test_rerank_puts_scored_files_first_and_unscored_at_minus_one():
    bm25 = ["w.py", "x.py", "z.py", "y.py"]
    assert rerank(bm25, rescore(_row(), PUBLISHED)) == ["y.py", "z.py", "x.py", "w.py"]
    # Uniform weights: x.py falls to -1 and ties with unhypothesized w.py (BM25 order).
    assert rerank(bm25, rescore(_row(), (1, 1, 1))) == ["y.py", "z.py", "w.py", "x.py"]
    assert rerank(bm25, {}) == bm25


def test_file_metrics():
    assert file_metrics(["a", "b"], ["a"]) == (1, 1.0)
    assert file_metrics(["a", "b"], ["b"]) == (0, 0.5)
    assert file_metrics(["a"], ["c"]) == (0, 0.0)
