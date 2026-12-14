from tests.support.fakes import scripted


def test_context_at_subproblem_and_cut():
    bd = scripted()
    decisions, generated = [], []

    def on_before_sub_solve(context):
        decisions.append(context.current_comp_vals.copy())

    def on_opti_cut_generated(context):
        assert not context.master_problem.cuts
        assert not context.current_feas_cuts
        generated.extend(context.current_opti_cuts)

    bd.register(on_before_sub_solve)
    bd.register(on_opti_cut_generated)
    bd.solve()
    assert decisions == [{"x": 0}, {"x": 1}]
    assert generated == list(bd.master_problem.cuts.values())
