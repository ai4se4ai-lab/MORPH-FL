"""Known-answer tests for the audit-log replay (experiments/revision/replay.py)."""

from experiments.revision.replay import first_file, first_function, snapshots


def hyp(hid, path, symbol=None):
    loc = {"path": path}
    if symbol:
        loc["symbol"] = symbol
    return {"type": "hypothesis", "hypothesis": {"id": hid, "path": path, "locations": [loc]}}


def assess(hid, verdict, scope="static_structure_only"):
    return {"type": "assessment", "hypothesis_id": hid, "verdict": verdict, "scope": scope}


EVENTS = [
    {"type": "start"},
    {"type": "agent_request"},
    hyp("a", "x.py", "f"),
    hyp("b", "y.py", "g"),
    assess("a", "contradicts"),
    {"type": "agent_request"},
    hyp("c", "z.py"),
    assess("b", "supports", "source_presence_only"),
    {"type": "reset", "retained": {"shared": ["b", "c"]}},
    {"type": "agent_request"},
    {"type": "stop"},
]
BM25 = {"w.py": 0, "x.py": 1, "y.py": 2, "z.py": 3}


def test_snapshots_follow_requests_assessments_and_resets():
    states = snapshots(EVENTS)
    assert len(states) == 3
    assert states[0] == {"a": ["x.py", -1.0, 0, ["x.py::f"]], "b": ["y.py", 0.0, 1, ["y.py::g"]]}
    # The reset after request 2 prunes "a"; "b" keeps its source-presence support.
    assert set(states[1]) == {"b", "c"} and states[1]["b"][1] == 0.25
    assert states[2] == states[1]


def test_first_file_rules():
    first = snapshots(EVENTS)[0]
    # Published: y.py (0) above every file without a hypothesis (-1); x.py (-1) ties with w.py
    # and loses to it on BM25 order.
    assert first_file(first, BM25, "published") == "y.py"
    assert first_file({}, BM25, "published") == "w.py"
    # Positive only: no positive score yet, so the BM25 order decides.
    assert first_file(first, BM25, "positive_only") == "w.py"
    # No assessment: x.py and y.py both score 0, and x.py wins on BM25 order.
    assert first_file(first, BM25, "no_assessment") == "x.py"
    # Proposal order: the first proposed file.
    assert first_file(first, BM25, "proposal_order") == "x.py"


def test_first_function_by_score_then_pool_order():
    states = snapshots(EVENTS)
    assert first_function(states[0]) == "y.py::g"
    assert first_function(states[1]) == "y.py::g"
    assert first_function({}) is None
