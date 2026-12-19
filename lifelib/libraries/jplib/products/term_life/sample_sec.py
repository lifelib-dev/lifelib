"""mx2cy's sample run for Term_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the five checks reach all but these: ``model_point`` and the four label accessors,
which only a reader asks for; ``point_id``, which only a refusal names; ``omega_age``,
which only the age-basis shift reads, off as shipped; ``prem_rate_m``, the month's rate,
which ``Term_JP_S``'s premium read and this model's reads by the term instead,
``prem_rate_m_k``; and the count at ``AFT_DECR``, the end of the month, which no formula
reads.  Those are called here too, each cell of a month in every month of the frame and
the month after it.  Every other timing and every kind are reached by the reports and the
checks.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the age-basis shift, the selective-lapse loading, the decline's
elasticity and its cap, the commission at 更新, and a living-needs payout, a waiver and a
reinstatement on one point, which the splice grid's variants take; the cap on mortality,
which the cap's points reach; and a power past the largest float and a zero divisor, which
the refusals reach.  That is enough to type every cell, because every branch of a cell
returns the one type its other branches return, a count a float in every branch, ``0.0`` or
``False`` outside cover.  What the compiled model computes on those branches is not traced
but tested: the compile tests run it there and compare it with modelx, C4 on the splice
grid, at the contract's longest covers and where the caps bind, and the refusal test on
the overflows and the divisors.

The label accessors, ``sex()``, ``term_type()``, ``premium_mode()`` and
``contract_boundary()``, each validate their column, as ``Term_JP_S``'s do, so each
returns text or raises, whatever ``Data`` holds, and each compiles to ``str``; none needs a
trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, a 歳満了 point
# issued at 20 and covered to 80, now or 120 months on, with every module and every switch
# that ships off on, needs a limit of 1,484 in the export, the 年満了 point's 1,468, and the
# reports and checks below, which run in ascending t, need 128 from a script's top level
# (measured at M2).  So the build itself needs 128, and the rest is margin for an edit that
# calls a cell cold.  The limit is four times the first, rounded up to the thousand, 6,000,
# which a test holds to this comment.
sys.setrecursionlimit(6_000)

from Term_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_lapse_pool()
    p.check_pols_payer()
    p.check_prem_level()
    p.check_net_cf()
    p.model_point(), p.sex(), p.term_type(), p.premium_mode(), p.contract_boundary()
    p.point_id(), p.omega_age()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
        p.prem_rate_m(t)
