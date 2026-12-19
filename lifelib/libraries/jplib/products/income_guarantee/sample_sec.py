"""mx2cy's sample run for IncomeTerm_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the seven checks reach all but these: ``model_point`` and the three label accessors,
which only a reader asks for; ``point_id``, which only a refusal names; the issued
cohort's share in cover, ``cohort_frac``, its reinstatements, ``cohort_reinst_frac``, and
through them the pipeline per policy issued, ``reinst_pipeline_frac_init``, which only the
selective-lapse loading reads, off as shipped, where ``IncomeTerm_JP_S``'s early return
reads no share; and the count at ``AFT_DECR``, the end of the month, which no formula
reads.  Those are called here too, each cell of a month in every month of the frame and
the month after it.  Every other timing and every kind, the total ``ALL`` among them, are
reached by the reports and the checks.  A code a cell refuses is not called, since a raise
is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the selective-lapse loading, and a living-needs payout beside a
commutation on one point, which the splice grid's variants take; the cap on mortality,
which the cap's points reach; and a power past the largest float and a zero divisor, which
the refusals reach.  That is enough to type every cell, because every branch of a cell
returns the one type its other branches return, a count a float in every branch, ``0.0`` or
``False`` outside cover.  What the compiled model computes on those branches is not traced
but tested: the compile tests run it there and compare it with modelx, C4 on the splice
grid, at the contract's longest covers and where the cap binds, and the refusal test on
the overflows and the divisor.

The label accessors, ``sex()``, ``rate_class()`` and ``premium_mode()``, each validate their
column, as ``IncomeTerm_JP_S``'s do, so each returns text or raises, whatever ``Data``
holds, and each compiles to ``str``; none needs a trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, a point issued at
# 20 and covered to 90 under the five-year guarantee, now or 120 months on, with every
# module but commutation and every switch that ships off on, needs a limit of 1,843 in the
# export, and 1,723 in the last month of cover, and the calls below, which run in
# ascending t, need 128 from a script's top level (measured at M16).  So the build itself
# needs 128, and the rest is margin for an edit that calls a cell cold.  The limit is four
# times the first, rounded up to the thousand, 8,000, which a test holds to this comment.
sys.setrecursionlimit(8_000)

from IncomeTerm_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_annuity_ledger()
    p.check_annuity_total()
    p.check_pay_count()
    p.check_expired_cover()
    p.check_class_factor_norm()
    p.check_net_cf()
    p.model_point(), p.sex(), p.rate_class(), p.premium_mode()
    p.point_id()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
        p.cohort_frac(t)
