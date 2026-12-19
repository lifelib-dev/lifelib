"""mx2cy's sample run for Annuity_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two
reports and the seven checks reach all but these: the label ``sex``, which only a reader
asks for; ``point_id``, which only a refusal names; ``tax_rider``, the rider's check,
which no formula calls, ``Data`` refusing a point that claims the rider where its
conditions fail; ``pols_if_init``, the count in force at the valuation date, which the
count's share reads instead; ``policy_year``, a label of the month, which no formula
reads; ``db_pp_net`` and ``cv_pp_net``, the anniversary values net of the loans, whose
monthly readings the claims read instead; and the four engine cells of a text parameter,
``pricing_basis``, ``expense_basis``, ``mort_anchor_ages`` and ``lapse_rate_mean``, which
no other cell calls, ``Data`` holding each basis item and the anchors as numbers.  Those
are called here too: each cell of a month in every month of the frame and the month after
it, the count at its four timings and the claims at their four kinds and their total
among them; each cell of an anniversary at every anniversary from ``d_0`` to the end of
cover, the fund at its three timings among them; ``pricing_basis`` and ``expense_basis``
at every item of their tables, ``mort_anchor_ages`` at both tables' names and
``lapse_rate_mean`` at both weightings.  ``annuity_fund_pp`` is called on every point, so
that ``Data``'s ``fund_unknown``, which it returns on a point valued after the switch, is
called too.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the 契約者貸付 at its cap in the 据置期間, which T2's seventh variant
reaches on a pricing table of its own; a 基本年金額 struck from a negative quotient, which
an ``expense_loading`` of 1 reaches; a survival to the switch below the least float,
which the count's share divides by, and the non-finite quotient; a NaN through each
bound; and each power past the largest float, expense inflation's, the annuity factor's
discount and the payout law's, which the refusals reach.  That is enough to type every
cell, because every branch of a cell returns the one type its other branches return, a
count a float in every branch, ``0.0`` or ``False`` outside cover.  What the compiled
model computes on those branches is not traced but tested: the compile tests run it
there and compare it with modelx, C4 on the splice grid, on T2's variants and the
seventh on its own pricing table, at the contract's longest covers and on tables past
the contract, and the refusal test on the overflows and on what Python's arithmetic
raises.

The label accessors ``sex()`` and ``payout_form()`` each validate their column, as
``Annuity_JP_S``'s do, so each returns text or raises, whatever ``Data`` holds, and each
compiles to ``str``.  Neither needs a trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is a cold lives_if, the annuitant's survival, in the last month of the
# longest cover, the chain that runs deepest: a female point issued at 20 on the life
# form and covered to her terminal age, 126, 1,273 months, with every module on, issued
# now or 120 months on, needs a limit of 2,574 in the export; on the certain form,
# deferred to 113 and paid to 126, 1,272 months, it needs 2,572, and a cold net_cf there
# 2,274, and 1,609 on the life form.  The reports and checks below, which run in
# ascending t, need 852 from a script's top level (measured at M18).  So the build itself
# needs 852, and the rest is margin for an edit that calls a cell cold.  The limit is four
# times the first, rounded up to the thousand, 11,000, which a test holds to this comment.
sys.setrecursionlimit(11_000)

from Annuity_JP_SEC_nomx import mx_model  # noqa: E402

PRICING = ("int_rate_defer", "int_rate_payout", "expense_loading", "annuitisation_charge",
           "surr_charge_years", "surr_charge_prems", "mort_be_factor_defer",
           "mort_be_factor_payout", "annuity_round_to", "div_int_rate", "loan_rate",
           "apl_rate", "loan_draw_frac", "loan_draw_year", "lapse_dyn_phi", "lapse_dyn_cap",
           "commute_int_rate")
EXPENSE = ("expense_acq", "comm_init_rate", "comm_renewal_rate", "expense_maint_defer",
           "expense_maint_payout", "expense_claim", "inflation_rate")

projection = mx_model.Projection
timings = (projection.BEF_NB, projection.BEF_DECR, projection.BEF_LAPSE,
           projection.AFT_DECR)
kinds = (projection.ANNUITY, projection.DEATH, projection.LAPSE, projection.COMMUTATION,
         projection.ALL)
fund_timings = (projection.BEF_PREM, projection.AFT_PREM, projection.AFT_INT)
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_lives_roll_fwd()
    p.check_fund()
    p.check_cv_cap()
    p.check_annuity_total()
    p.check_net_cf()
    p.check_mort_graduation()
    p.model_point(), p.sex(), p.payout_form(), p.point_id(), p.tax_rider()
    p.pols_if_init(), p.annuity_fund_pp()
    for item in PRICING:
        p.pricing_basis(item)
    for item in EXPENSE:
        p.expense_basis(item)
    for name in ("death_cover_2018", "annuity_payout_2007"):
        p.mort_anchor_ages(name)
    for weighting in ("count", "fund"):
        p.lapse_rate_mean(weighting)
    for t in range(p.proj_len() + 1):
        p.policy_year(t)
        for timing in timings:
            p.pols_if_at(t, timing)
        for kind in kinds:
            p.claims(t, kind)
    for s in range(p.duration_init(), p.proj_years() + 1):
        p.db_pp_net(s)
        p.cv_pp_net(s)
        for timing in fund_timings:
            p.av_pp_at(s, timing)
