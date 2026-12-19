"""mx2cy's sample run for WholeLife_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the six checks reach all but these: ``model_point`` and the two label
accessors, ``sex`` and ``dividend_type``, which only a reader asks for; ``point_id``,
which only a refusal names; the count at ``AFT_DECR``, the end of the month, which no
formula reads; ``cum_prem_pp``, the premiums paid by an anniversary, which no formula
reads, the dynamic surrender reading them by the elapsed month instead,
``cum_prem_pp_m``; and ``apl_advances``, the advances a cohort makes, which no report
reads.  Those are called here too, each cell of a month in every month of the frame and
the month after it, the premiums paid at every anniversary of the frame, and the advances
at every cohort the frame can hold.  Every other timing and every kind, the total ``ALL``
among them, are reached by the reports and the checks.  A code a cell refuses is not
called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the cap on mortality, which the cap's points reach; the APL with a
conversion or with a loan, a paying count of 0 beside cohorts, and 終身払 with the APL at
the longest cover, which the splice grid's variants take; and a power past the largest
float and a zero divisor, which the refusals reach.  That is enough to type every cell,
because every branch of a cell returns the one type its other branches return, a count a
float in every branch, ``0.0`` or ``False`` outside cover.  What the compiled model
computes on those branches is not traced but tested: the compile tests run it there and
compare it with modelx, C4 on the splice grid, at the contract's longest covers and where
the cap binds, and the refusal test on the overflow and the divisors.

The label accessors, ``sex()`` and ``dividend_type()``, each validate their column, as
``WholeLife_JP_S``'s do, so each returns text or raises, whatever ``Data`` holds, and each
compiles to ``str``; none needs a trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, a female point
# issued at 15 and covered to the first month of her terminal year, paying to 80, now or 120
# months on, with the APL on, needs a limit of 2,384 in the export, 2,382 paying for life
# and the first APL cohort's head 2,374 where it lives to the end, and the calls below,
# which run in ascending t, need 128 from a script's top level (measured at M4 and at its
# rework).  So the build itself needs 128, and the rest is margin for an edit that calls a
# cell cold.  The limit is four times the first, rounded up to the thousand, 10,000, which a
# test holds to this comment.
sys.setrecursionlimit(10_000)

from WholeLife_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.result_val()
    p.check_pols_roll_fwd()
    p.check_decrement_sum()
    p.check_pol_val_roll_fwd()
    p.check_reserve_identity()
    p.check_loan_roll_fwd()
    p.check_net_cf()
    p.model_point(), p.sex(), p.dividend_type()
    p.point_id()
    held = 0
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
        held = max(held, p.apl_entry_count(t))
    for d in range(p.proj_years() + 1):
        p.cum_prem_pp(d)
    for s in range(held):
        p.apl_advances(s)
