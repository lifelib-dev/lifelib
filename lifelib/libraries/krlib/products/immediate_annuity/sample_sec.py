"""mx2cy's sample run for Immediate_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the eleven checks reach all but these: ``model_point`` and the four label accessors,
which only a reader asks for; ``point_id``, which only a refusal names; the statement
cells no report reads, ``annuity_pp_annual``, ``claims_death``, ``claims_lapse`` and
``claims_maturity``; ``age`` and ``mort_rate``, the attained age and its annual rate,
which ``Immediate_KR_S``'s tests read and the monthly rate reads by the policy month
instead; ``min_guar_rate``, the month's floor, which the crediting rate reads by the
policy year instead; and the two engine cells of a float rate, ``annuity_factor_certain``
and ``accum_factor``, which no compiled cell calls, each formula being written out where
it is read (USLIB-SEC-PLAN.md R14).  Those are called here too, each cell of a month in
every month of the frame and the month after it, and each engine cell at a month count
and a monthly rate.  Both timings and every kind are reached by the reports and the
checks.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: a declared rate of 0, which takes the certain annuity's and the
retention's ``j == 0`` branch, and a power past the largest float, which the refusals
reach.  That is enough to type every cell, because every branch of a cell returns the one
type its other branches return, a count or an amount a float in every branch, ``0.0`` or
``False`` outside cover.  What the compiled model computes on those branches is not traced
but tested: the compile tests run it there and compare it with modelx, C4 on the splice
grid, at the contract's longest covers and on a basis whose rates are 0, and the refusal
test on the overflows.

The label accessors ``shape()``, ``sex()`` and ``retention_basis()`` each validate their
column, as ``Immediate_KR_S``'s do, so each returns text or raises, whatever ``Data``
holds, and each compiles to ``str``; ``crediting_basis()``, a raw key, is declared
``object`` in ``spec_sec.py``, and needs no trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is in the last month of the longest frame, the life shape from
# issue_age_min, 45, to the limiting age, 110, 792 months, bought now or 120 months on:
# check_av_terminal, called cold, reads the fund at the frame's end, whose chain runs one
# cell a month back to the opening fund, and needs a limit of 1,620 in the export; the
# fund there, av_pp(proj_len()), 1,618, and in the last month 1,616, and so does the
# discount from inception at the frame's end, disc_factor(792), which the pricing reads;
# the count's roll-forward residual 1,614, the obligation and the payment weight 1,610,
# the survival 1,606 and net_cf 1,605.  Every cell the last month or the frame's closing
# time reads was called cold on a fresh ItemSpace, its depth measured, and each within
# fifty of the deepest bisected (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*);
# on the 30-year inheritance and certain shapes the deepest, claims_lapse in the last
# month, now or 120 months on, needs 760, nothing asked before it.  The reports and checks
# below, which run in ascending t, need 128 from a script's top level (measured at M16).
# So the build itself needs 128, and the rest is margin for an edit that calls a cell
# cold.  The limit is four times the first, rounded up to the thousand, 7,000, which a test
# holds to this comment.
sys.setrecursionlimit(7_000)

from Immediate_KR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_net_cf()
    p.check_pols_roll_fwd()
    p.check_lives_roll_fwd()
    p.check_av_roll_fwd()
    p.check_av_terminal()
    p.check_annuity_basis()
    p.check_premium_split()
    p.check_rate_level()
    p.check_guarantee_certain()
    p.check_payment_factor()
    p.check_surr_value()
    p.model_point(), p.shape(), p.sex(), p.retention_basis(), p.crediting_basis()
    p.point_id()
    p.annuity_factor_certain(120, 0.002), p.accum_factor(120, 0.002)
    for t in range(p.proj_len() + 1):
        p.age(t)
        p.mort_rate(t)
        p.min_guar_rate(t)
        p.annuity_pp_annual(t)
        p.claims_death(t)
        p.claims_lapse(t)
        p.claims_maturity(t)
