"""mx2cy's sample run for IUL_US_SECH: the model run on its committed points.

For every point of the committed table, keyed by its ``point_id``, it computes the four
reports and the four checks, then calls the cells no report reaches: ``model_point`` and
the seven label accessors, which only a reader asks for; ``is_target_premium``, which every
committed point, paying a LEVEL premium, decides before it is asked; ``cum_prem_init``,
``is_mec_init``, ``gsp``, ``glp`` and ``seven_pay_prem``; and, in every month of the frame
and the month after it, the guideline premium and 7-pay tests, the MEC latch and the
shortfall trigger, ``gpt_ok``, ``is_mec`` and ``is_shortfall``, with what only they read,
and the codes no formula passes: ``BEF_MAT`` of ``pols_if_at``, every code of ``av_at``
but ``BEF_PREM``, and ``MATURITY`` of ``claims_from_av``.  Then the five engine cells,
which no projection cell calls, each defaulted parameter at its ``None`` default and at a
value, on the worked example's arguments.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, issue age 0,
# needs a limit of 2,966 in the export, issued now or 120 months on, and the reports
# below, which run in ascending t, need 438, the guarantee's expiry on the twin of S point
# 5 and on point 8, S point 5 restated at 6, reading the account value cold back to
# policy month 49 (128 on the other points with the export's import among the frames, 60
# to 64 once it has returned; measured at M19).  So the build itself needs 438,
# and the rest is margin for an edit that calls a cell cold.  The limit is four times the
# first, rounded up to the thousand, 12,000, which a test holds to this comment.
sys.setrecursionlimit(12_000)

from IUL_US_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
ACCOUNT = (projection.BEF_PREM, projection.BEF_CREDIT, projection.BEF_WD,
           projection.BEF_FEE, projection.BEF_INV)
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.result_seg()
    p.check_av_components()
    p.check_av_roll_fwd()
    p.check_seg_ladder()
    p.check_margin()
    p.model_point(), p.sex(), p.rate_class(), p.db_option(), p.qual_test()
    p.premium_type(), p.premium_mode(), p.surr_charge_id()
    p.is_target_premium(), p.cum_prem_init(), p.is_mec_init()
    p.gsp(), p.glp(), p.seven_pay_prem()
    for t in range(p.proj_len() + 1):
        p.gpt_ok(t)
        p.is_mec(t)
        p.is_shortfall(t)
        p.pols_if_at(t, projection.BEF_MAT)
        for timing in ACCOUNT:
            p.av_at(t, timing)
        p.av_at(t, projection.EOM)
        p.claims_from_av(t, projection.MATURITY)
    # The engine, kept for S's worked example and called by no projection cell: each
    # defaulted parameter at its None default and at a value (the module docstring).
    p.index_change(4500.0, 5040.0)
    p.index_credit_rate(0.12)
    p.index_credit_rate(0.12, 0.02)
    p.seg_credit_base(12000.0, 180.0)
    p.seg_credit_base(12000.0, 180.0, projection.ADJ_BEGIN)
    p.index_credit(12000.0, 180.0, 0.12)
    p.index_credit(12000.0, 180.0, 0.12, projection.REMAINING, 0.1)
    p.seg_matured_value(12000.0, 180.0, 0.12)
    p.seg_matured_value(12000.0, 180.0, 0.12, projection.REMAINING, 0.1)
