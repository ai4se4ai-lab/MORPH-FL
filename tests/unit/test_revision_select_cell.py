from experiments.revision.select_cell import select, shown


def test_shown_counts_d_h_i_p_only():
    assert shown("cell_D1H1I1P1R0") == 4
    assert shown("cell_D0H0I0P0R0") == 0
    assert shown("cell_D0H1I0P1R1") == 2


def test_select_highest_then_fewer_components_then_name():
    cells = [
        dict(cell="cell_D1H1I1P1R0", mrr=0.600, shown=4),
        dict(cell="cell_D0H1I0P1R0", mrr=0.597, shown=2),
        dict(cell="cell_D0H0I1P1R0", mrr=0.597, shown=2),
        dict(cell="cell_D0H0I0P0R0", mrr=0.590, shown=0),
    ]
    chosen = select(cells)
    assert chosen["cell"] == "cell_D0H0I1P1R0"
    assert set(chosen["tied"]) == {"cell_D1H1I1P1R0", "cell_D0H1I0P1R0", "cell_D0H0I1P1R0"}
    assert (
        select([dict(cell="a", mrr=0.7, shown=4), dict(cell="b", mrr=0.6, shown=0)])["cell"] == "a"
    )
