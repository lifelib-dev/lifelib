"""mx2cy's sample run for UL_US_SECH: the model run on its committed points.

For every point of the committed table, keyed by its ``point_id``, it computes the three
reports and the two checks, then calls the cells no report reaches: ``model_point`` and
the six label accessors, which only a reader asks for; ``is_target_premium``, which a LEVEL
point's premium never asks for; the opening-state accessors ``wd_used_year_init``,
``cum_prem_init`` and ``is_mec_init``; and, in every month of the frame and the month after
it, the guideline premium and 7-pay tests, the MEC latch, the shortfall trigger, the cure
payment and the free withdrawal amount, ``gpt_ok``, ``is_mec``, ``is_shortfall``,
``cure_premium_pp`` and ``wd_free_pp``, with what only they read, and the codes no formula
passes: ``BEF_MAT`` of ``pols_if_at``, ``BEF_WD``, ``BEF_FEE``, ``BEF_INV`` and ``EOM`` of
``av_at`` and ``MATURITY`` of ``claims_from_av``.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, issue age 18,
# needs a limit of 2,530 in the export, and the reports below, which run in ascending t,
# need 130, the export's import among the frames they run under (128 to 130 measured at
# M16; 60 once the import has returned).  So the build itself needs 130, and the rest is
# margin for an edit that calls a cell cold.  The limit is four times the first, rounded
# up to the thousand, 11,000, which a test holds to this comment.
sys.setrecursionlimit(11_000)

from UL_US_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.check_av_roll_fwd()
    p.check_margin()
    p.model_point(), p.sex(), p.rate_class(), p.db_option(), p.qual_test()
    p.premium_type(), p.surr_charge_id()
    p.is_target_premium()
    p.wd_used_year_init(), p.cum_prem_init(), p.is_mec_init()
    for t in range(p.proj_len() + 1):
        p.gpt_ok(t)
        p.is_mec(t)
        p.is_shortfall(t)
        p.cure_premium_pp(t)
        p.wd_free_pp(t)
        p.pols_if_at(t, projection.BEF_MAT)
        for timing in (projection.BEF_WD, projection.BEF_FEE, projection.BEF_INV,
                       projection.EOM):
            p.av_at(t, timing)
        p.claims_from_av(t, projection.MATURITY)
