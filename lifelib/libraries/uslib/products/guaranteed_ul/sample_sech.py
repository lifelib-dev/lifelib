"""mx2cy's sample run for ULSG_US_SECH: the model run on its committed points.

For every point of the committed table, keyed by its ``point_id``, it computes the four
reports and the three checks, which reach every cell but eight, and every code but eight,
then calls those too: the cells ``model_point`` and the five label accessors, which only
a reader asks for; ``cure_premium_pp``, the payment that would cure a grace, a diagnostic
no report shows; and the codes ``BEF_MAT`` of ``pols_if_at``, ``BEF_WD``, ``BEF_FEE``,
``BEF_COI``, ``BEF_INV`` and ``EOM`` of ``av_at``, ``GRACE`` of ``claim_pp``, and
``WITHDRAWAL`` and ``MATURITY`` of ``claims_from_av``, cells the reports reach, at codes no
formula passes them, in every month of the frame and the month after it.  Every committed
point carries a load below 1, so ``cure_premium_pp`` divides by no zero here.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, issue age 18,
# needs a limit of 2,526 in the export, and the reports below, which run in ascending t,
# need 128, the export's import among the frames they run under (measured at M18; 58 once
# the import has returned).  So the build itself needs 128, and the rest is margin for an
# edit that calls a cell cold.  The limit is four times the first, rounded up to the
# thousand, 11,000, which a test holds to this comment.
sys.setrecursionlimit(11_000)

from ULSG_US_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.result_guar()
    p.check_av_roll_fwd()
    p.check_sg_roll_fwd()
    p.check_margin()
    p.model_point(), p.sex(), p.rate_class(), p.premium_type(), p.premium_mode()
    p.surr_charge_id()
    for t in range(p.proj_len() + 1):
        p.cure_premium_pp(t)
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.BEF_MAT)
        for timing in (projection.BEF_WD, projection.BEF_FEE, projection.BEF_COI,
                       projection.BEF_INV, projection.EOM):
            p.av_at(t, timing)
        p.claim_pp(t, projection.GRACE)
        for kind in (projection.WITHDRAWAL, projection.MATURITY):
            p.claims_from_av(t, kind)
