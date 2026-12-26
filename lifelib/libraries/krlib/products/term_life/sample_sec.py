"""mx2cy's sample run for Term_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the seven checks reach all but these: ``model_point`` and the six label accessors,
which only a reader asks for; ``point_id``, which only a refusal names; ``accel_cap_binds``,
which no formula reads; ``prem_rate_mth``, the month's rate, which ``Term_KR_S``'s premium
read and this model's reads by the cycle instead, ``prem_rate_mth_k``; and the count at
``AFT_DECR``, the end of the month, which only the maturity reads, in the last covered
month.  Those are called here too, each cell of a month in every month of the frame and the
month after it.  Every other timing and every kind are reached by the reports and the
checks.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the decline's elasticity and its cap, the commission at 갱신, the
acceleration's full payment, every module on one point, which the splice grid's variants
take; the caps on mortality and on the accidental share, which the caps' points reach; and
a power past the largest float and a zero divisor, which the refusals reach.  That is
enough to type every cell, because every branch of a cell returns the one type its other
branches return, a count a float in every branch, ``0.0`` or ``False`` outside cover.  What
the compiled model computes on those branches is not traced but tested: the compile tests
run it there and compare it with modelx, C4 on the splice grid, at the contract's longest
covers and where the caps bind, and the refusal test on the overflows and the divisors.

The label accessors, ``sex()``, ``renewal_type()``, ``rate_class()``, ``maturity_form()``,
``premium_mode()`` and ``contract_boundary()``, each validate their column, as
``Term_KR_S``'s do, so each returns text or raises, whatever ``Data`` holds, and each
compiles to ``str``; none needs a trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is in the last month of the longest cover, a 세만기 point issued at 19 and
# covered to 90, now or 120 months on, with every module and every switch that ships off
# on: the maturity there, pols_maturity, which reads the count at the month's end, needs a
# limit of 1,754 in the export, called cold; the count at AFT_DECR and the decline 1,752;
# the claims' total and the roll-forward's residual at proj_len(), which C4's full sweep
# calls, 1,750; the residual in the last month 1,747, the waived count and the expenses
# 1,746, the count carried into the month after 1,744, the count's own head and the cash
# flow residual 1,742, net_cf and the commissions 1,740, the waived share 1,717 and the
# pool 1,682, every cell the last month reads that opens the count's chain bisected
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*; M2's review, finding 2); and on
# the 갱신형 point from 19 to its ceiling, pols_maturity 1,514.  The reports and checks
# below, which run in ascending t, need 128 from a script's top level (measured at M2).  So
# the build itself needs 128, and the rest is margin for an edit that calls a cell cold.
# The limit is four times the first, 7,016, rounded up to the thousand, 8,000, which a test
# holds to this comment.
sys.setrecursionlimit(8_000)

from Term_KR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_lapse_pool()
    p.check_pols_payer()
    p.check_prem_level()
    p.check_decline_timing()
    p.check_waiver_reset()
    p.check_net_cf()
    p.model_point(), p.sex(), p.renewal_type(), p.rate_class(), p.maturity_form()
    p.premium_mode(), p.contract_boundary()
    p.point_id(), p.accel_cap_binds()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
        p.prem_rate_mth(t)
