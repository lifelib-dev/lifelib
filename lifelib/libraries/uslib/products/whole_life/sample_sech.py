"""mx2cy's sample run for WholeLife_US_SECH: the model run on its committed policies.

For every policy of the committed table, keyed by its ``point_id``, it computes the four
reports and the two checks, then calls the cells no report reaches: ``model_point`` and
the six label accessors, which only a reader asks for; ``mec_flag`` and ``policy_year``,
which no cell reads; ``dyn_lapse_factor``, which the lapse rate reads only with its
overlay switched on, and it ships off; and ``pols_if_at`` at ``AFT_DECR``, the one timing
no formula asks for, in every month of the frame and the month after it, with the count
carried into that month, which the roll-forward reads.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, issue age 0, needs
# a limit of 2,448 in the export, and the reports below, which run in ascending t, need
# 128 (measured at M15).  So the build itself needs 128, and the rest is margin for an
# edit that calls a cell cold.  The limit is four times the first, rounded up to the
# thousand, 10,000, which a test holds to this comment.
sys.setrecursionlimit(10_000)

from WholeLife_US_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_cv()
    p.result_cf_annual()
    p.check_pols_roll_fwd()
    p.check_pua_roll_fwd()
    p.model_point(), p.product(), p.premium_period(), p.sex(), p.risk_class()
    p.dividend_option(), p.premium_mode()
    p.mec_flag()
    for t in range(p.proj_len() + 1):
        p.policy_year(t)
        p.dyn_lapse_factor(t)
        p.pols_if_at(t, projection.AFT_DECR)
    p.pols_if_at(p.proj_len(), projection.BEF_NB)
