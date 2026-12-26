"""mx2cy's sample run for Medical_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the ten checks reach all but these: ``model_point`` and the label accessor
``sex``, which only a reader asks for; ``point_id``, which only a refusal names; and the
count at ``AFT_DECR``, the end of the month, which no formula reads.  Those are called
here too, the count in every month of the frame and the month after it.  Every other
timing and every kind, the total ``ALL`` among them, are reached by the reports and the
checks, and every severity stream by the claims and the indemnity's check.  A code a cell
refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the aggregates, the per-visit cap, the top-up, the visit and act
counters, the gate and the three sub-limits binding, the corridor's lower and 급여 clips
and a frame ending at the age ceiling, which the splice grid's variants take; and a power
past the largest float, which the refusals reach.  That is enough to type every cell,
because every branch of a cell returns the one type its other branches return, a count or
a claim a float in every branch, ``0.0`` or ``False`` outside cover.  What the compiled
model computes on those branches is not traced but tested: the compile tests run it
there and compare it with modelx, C4 on the splice grid, at the contract's longest
covers, where the limits bind and on tables that move every array, and the refusal test
on the overflow.

The label accessor ``sex()`` validates its column, as ``Medical_KR_S``'s does, so it
returns text or raises, whatever ``Data`` holds, and compiles to ``str``; it needs a trace
on nothing but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is in the last month of the longest cover, a point issued at 0 and
# covered to max_cover_age_max, 100, 1,200 months, with the rider, the 3대비급여, the
# relativity and the 무사고 할인 on: the maturity there, pols_maturity, and the renewal
# decline, pols_renewal_decline, each reading the count before the month's decline, need a
# limit of 2,445 in the export, called cold, issued now or 120 months on, with the
# suspension or without, inside 국민건강보험 or outside it.  The count at BEF_RENEWAL, the
# cash flow residual, the claim expenses and the suspensions need 2,443; net_cf, the
# expenses and the commissions 2,442; the claims' total and the roll-forward's residual at
# proj_len(), which C4's full sweep calls, 2,441; and the count carried into the month, its
# own head, 2,433: every cell the last month and the month after it read was bisected, now
# and 120 months on (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*).  The reports
# and checks below, which run in ascending t, need 52 from a script's top level (measured
# at M10).  So the build itself needs 52, and the rest is margin for an edit that calls a
# cell cold.  The limit is four times the first, 9,780, rounded up to the thousand, 10,000,
# which a test holds to this comment.
sys.setrecursionlimit(10_000)

from Medical_KR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.result_prem()
    p.check_pols_roll_fwd()
    p.check_net_cf()
    p.check_claim_shape()
    p.check_band_shares()
    p.check_relativity_neutral()
    p.check_renewal_corridor()
    p.check_annual_limits()
    p.check_indemnity()
    p.check_oop_ceiling()
    p.check_expense_split()
    p.model_point(), p.sex()
    p.point_id()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
