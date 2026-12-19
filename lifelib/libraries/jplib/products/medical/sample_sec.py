"""mx2cy's sample run for Medical_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the seven checks reach all but these: ``model_point`` and the four label
accessors, which only a reader asks for; ``point_id``, which only a refusal names; the
bands' edges, ``inc_band`` and ``los_band``, which ``Medical_JP_S``'s incidence and stay
reads took and this model's read by the bands' positions instead, ``inc_band_index`` and
``los_band_index``; and the count at ``AFT_DECR``, the end of the month, which no formula
reads.  Those are called here too, each cell of a month in every month of the frame and
the month after it.  Every other timing and every kind, the total ``ALL`` among them, are
reached by the reports and the checks.  A code a cell refuses is not called, since a raise
is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the selective-lapse loading, the age-basis offset, the riders' caps
binding and the waiver on the 定期 and 65歳払済 points, which the splice grid's variants
take; the aggregate limit at 30 and 5 days, where the rooms bind, which the bound
variants take; both limbs exhausted, which the termination's test takes; and a power past
the largest float, which the refusals reach.  That is enough to type every cell, because
every branch of a cell returns the one type its other branches return, a count a float in
every branch, ``0.0``, ``0``, ``-1`` or ``False`` outside cover.  What the compiled model
computes on those branches is not traced but tested: the compile tests run it there and
compare it with modelx, C4 on the splice grid and its bound variants, at the contract's
longest covers, where both limbs end cover and on tables past the contract, and the
refusal test on the overflow.

The label accessors, ``chassis()``, ``sex()``, ``prem_period_type()`` and ``prem_mode()``,
each validate their column, as ``Medical_JP_S``'s first three do, so each returns text or
raises, whatever ``Data`` holds, and each compiles to ``str``; none needs a trace on
anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, a female shushin
# point issued at 20 and covered to its terminal age, 118, 1,188 months, now or 120 months
# on, with every rider, 特則 and switch that ships off on, needs a limit of 2,420 in the
# export, and so does a teiki point issued at 20 renewing yearly to 119; and the reports
# and checks below, which run in ascending t, need 128 from a script's top level
# (measured at M10).  So the build itself needs 128, and the rest is margin for an edit
# that calls a cell cold.  The limit is four times the first, rounded up to the thousand,
# 10,000, which a test holds to this comment.
sys.setrecursionlimit(10_000)

from Medical_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.result_days()
    p.check_pols_roll_fwd()
    p.check_agg_days()
    p.check_day_limits()
    p.check_adv_ledger()
    p.check_lump_ledger()
    p.check_waiver_roll_fwd()
    p.check_net_cf()
    p.model_point(), p.chassis(), p.sex(), p.prem_period_type(), p.prem_mode()
    p.point_id()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
        p.inc_band(t)
        p.los_band(t)
