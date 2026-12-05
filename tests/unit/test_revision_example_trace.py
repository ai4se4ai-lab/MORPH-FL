"""The running example of main.tex (Listing 1, Table 4) agrees with the implementation."""

from experiments.revision.example_trace import checks


def test_every_row_of_table_4_holds():
    rows, artifacts = checks()
    failed = [(step, detail) for step, ok, detail in rows if not ok]
    assert not failed, failed
    assert [step for step, _, _ in rows][0] == "Prepare" and len(rows) == 9
    assert '"hypotheses"' in artifacts["request_round5"]
