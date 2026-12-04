"""mx2cy's sample run for VUL_US_SECH: the model run on its committed points.

The released ``sample_sec.py`` keyed by ``point_id``: for every point of the committed
table it switches the behaviour module on first, ``dyn_behavior_on``, which the shipped
References leave off, so that the reports reach the pricing path behind the funding
ratio, the premium persistency scale and its reader; computes the four reports and the
three checks; and then calls the cells no report reaches: ``model_point`` and the seven
label accessors, which only a reader asks for; ``inv_return_mth``; the default and
shortfall tests and their searches; the pricing path's three closes; and, in every month
of the frame and the month after it, every account cell at every timing it takes,
``pols_if_at`` at ``BEF_MAT``, ``av_at`` at ``EOM``, ``claim_pp`` at ``WITHDRAWAL`` and
``claims_from_av`` at ``MATURITY``, and the pricing path at every policy month a point
reads, at every timing it takes.  The released sample's second instance, run on a copy of
the table with every label blank, is not run: the run is on the committed table only.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, issue age 0, needs
# a limit of 2,994 in the export with the behaviour module off and 2,984 with it on, and
# the reports below need 1,834 (measured for VUL_US_SEC at M17).  The limit is four times
# the first, rounded up to the thousand, 12,000.
sys.setrecursionlimit(12_000)

from VUL_US_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
projection.dyn_behavior_on = True          # so the pricing path and its readers are traced
ACCOUNT = (projection.BEF_PREM, projection.BEF_WD, projection.BEF_FEE, projection.BEF_INV,
           projection.BEF_ME)
PRICING = (projection.BEF_PREM, projection.BEF_FEE, projection.BEF_INV)
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.result_net()
    p.check_av_roll_fwd()
    p.check_margin()
    p.check_net_view()
    p.first_default_month()
    p.first_shortfall_month()
    p.model_point(), p.sex(), p.rate_class(), p.db_option(), p.qual_test()
    p.premium_type(), p.surr_charge_id(), p.scenario_id()
    n = p.subaccount_count()
    for t in range(p.proj_len() + 1):
        p.is_default(t)
        p.is_shortfall(t)
        p.pols_if_at(t, projection.BEF_MAT)
        for timing in ACCOUNT:
            p.av_pp_at(t, timing)
            p.unloaned_av_pp_at(t, timing)
            p.av_at(t, timing)
            p.fa_pp_at(t, timing)
            p.la_pp_at(t, timing)
            p.loan_bal_pp_at(t, timing)
        p.av_at(t, projection.EOM)
        for i in range(n):
            p.inv_return_mth(t, i)
            for timing in ACCOUNT:
                p.sa_pp_at(t, i, timing)
        p.claim_pp(t, projection.WITHDRAWAL)
        p.claims_from_av(t, projection.MATURITY)
    for m in range(p.duration_mth(p.proj_len() - 1) + 1):   # the path, issue to the end
        p.fa_pricing_pp(m)
        p.av_pricing_pp(m)
        for timing in PRICING:
            p.fa_pricing_pp_at(m, timing)
            p.av_pricing_pp_at(m, timing)
        for i in range(n):
            p.sa_pricing_pp(m, i)
            for timing in PRICING:
                p.sa_pricing_pp_at(m, i, timing)
