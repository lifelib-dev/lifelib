"""mx2cy's sample run for Basis_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the six checks reach all but the cells called by name below: the reporting cell
``model_point``, which only a reader asks for; ``point_id``, which only a refusal names; the
total contribution with the BUZ, which enters no cash flow; and two of S's cells whose other
form every formula reads, the calendar year by policy year and the 1-based policy year.  The
run also asks the counts, the claims and the accounts at every code, and the cells of a year
that a point may leave unread, which C4 compares.

The run takes the committed points alone, and they leave branches untaken: the caps on
mortality, a *Zillmerung* cut short by *Rentenbeginn*, a behaviour table that has run out.
That is enough to type every cell, because every branch of a cell returns the one type its
other branches return.  What the compiled model computes on those branches is not traced but
tested: the compile tests run it on points that take them, and compare it with modelx.

``Projection`` has no label accessor.  What S spells as text is a number here, which
``Data`` reads from the label, so the run needs no table of blank labels to type one.
"""
import sys

# The export does not raise the recursion limit as modelx does.  The deepest call the
# contract allows is a cold net_cf in the last month of the longest frame: the count's
# chain, two Python frames a month over the 1248 months from age 18 through age 121, and the
# annuity's beside it.  25,000 is ten times what that needs.
sys.setrecursionlimit(25_000)

from Basis_DE_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_cf_annual()
    p.result_pols()
    p.check_net_cf(), p.check_pols_roll_fwd(), p.check_av_roll_fwd()
    p.check_conversion(), p.check_no_capital(), p.check_annuity_roll_fwd()
    p.model_point(), p.point_id()
    for t in range(p.proj_len() + 1):
        p.policy_year(t)
        for timing in (projection.BEF_NB, projection.AFT_DEATH, projection.AFT_FREEZE):
            p.pols_if_at(t, timing)
        p.claims(t, projection.ALL)
    for y in range(p.y_start(), p.proj_len_y()):
        p.cal_year_y(y), p.prem_base_pp(y), p.prem_total_pp(y), p.zuz_take_up(y)
        p.db_pp(y), p.db_pu_pp(y)
        for timing in (projection.BEF_PREM, projection.AFT_PREM, projection.AFT_INT):
            p.av_pp_at(y, timing), p.av_pu_pp_at(y, timing)
            p.av_pu_at(y, timing), p.av_at(y, timing)
