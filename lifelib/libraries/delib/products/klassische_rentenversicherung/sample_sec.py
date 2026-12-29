"""mx2cy's sample run for RV_DE_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (DELIB-SEC-PLAN.md §4, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the nine checks reach all but the cells called by name below: the reporting
cell ``model_point``, which only a reader asks for; ``point_id``, which only a refusal
names; the annuity-due factor, a diagnostic no cash flow reads; the two accounts at fund
level inside a policy year, which S publishes and neither model reads; and three of S's
monthly cells whose policy-year form every formula reads, the attained age, the calendar
year and the first-order rate.  The run also asks the counts, the claims and the accounts at
every code, which C4 compares.

The run takes the committed points alone, and they leave branches untaken: the caps on
mortality, a guaranteed capital above the account, a paid-up conversion ahead that is cashed
out on a policy in force.  That is enough to type every cell, because every branch of a cell
returns the one type its other branches return.  What the compiled model computes on those
branches is not traced but tested: the compile tests run it on points that take them, and
compare it with modelx.

``Projection`` has no label accessor.  What S spells as text is a code here, which ``Data``
reads from the label, so the run needs no table of blank labels to type one.
"""
import sys

# The export does not raise the recursion limit as modelx does.  The deepest call the
# contract allows is a cold net_cf in the last month of the longest frame: the count's
# chain, two Python frames a month over the 1236 months from age 18 to the terminal age, and
# the accounts' beside it.  25,000 is ten times what that needs.
sys.setrecursionlimit(25_000)

from RV_DE_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_cf_annual()
    p.result_pols()
    p.check_net_cf(), p.check_pols_roll_fwd(), p.check_decrement_closure()
    p.check_av_roll_fwd(), p.check_av_sur_roll_fwd()
    p.check_prem_split(), p.check_cv_floor()
    p.check_annuity_conv(), p.check_annuity_guarantee()
    p.model_point(), p.point_id(), p.annuity_due_factor()
    for t in range(p.proj_len() + 1):
        p.age(t), p.calendar_year(t), p.mort_rate_guar(t)
        for timing in (projection.BEF_NB, projection.BEF_LAPSE, projection.AFT_DECR):
            p.pols_if_at(t, timing)
        p.claims(t, projection.ALL)
    for k in range(p.k_start(), p.proj_len_y()):
        for timing in (projection.BEF_PREM, projection.AFT_PREM, projection.AFT_INT):
            p.av_at(k, timing), p.av_sur_at(k, timing)
            p.av_pp_at(k, timing), p.av_sur_pp_at(k, timing)
            p.spread_diff_pp_at(k, timing), p.av_spread_pp_at(k, timing)
