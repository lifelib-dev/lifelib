"""mx2cy's sample run for MYGA_US_SECH: the model run on its committed policies.

For every policy of the committed table it computes the three reports and the two checks, then calls the cells only a
reader asks for (``model_point`` and the label accessors), the engine cells at one argument each, and, in every month
of the frame and the month after it, ``tax_basis_pp``, ``gp_end``, ``av_pp_at`` at ``EOM``, ``av_at`` at ``BEF_WD``
and ``claims_over_av`` at every kind, so that every cell is typed from the values it computes.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, issue age 0,
# issued now or 120 months on, needs a limit of 2,444 in the export, and the reports
# below, which run in ascending t, need 128, the export's import among the frames they
# run under (54 once the import has returned; measured at M20).  So the build itself needs
# 128, and the rest is margin for an edit that calls a cell cold.  The limit is four times
# the first, rounded up to the thousand, 10,000, which a test holds to this comment.
sys.setrecursionlimit(10_000)

from MYGA_US_SECH_nomx import mx_model  # noqa: E402

LABELS = ("policy_id", "sex", "tax_status", "mgsv_wd_convention", "renewal_architecture",
          "free_wd_rule", "mva_family", "mva_cap_rule", "scenario_id", "wd_schedule_id")

projection = mx_model.Projection
kinds = (projection.DEATH, projection.LAPSE, projection.ANNUITIZATION,
         projection.MATURITY, projection.ALL)
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.check_av_roll_fwd()
    p.check_pols_roll_fwd()
    p.model_point()
    for label in LABELS:
        getattr(p, label)()
    p.mgsv_rate_statutory(0.02), p.mgsv_rate_is_compliant(0.02)
    p.mva_ref_term_years(985 / 365.25)
    for t in range(p.proj_len() + 1):
        p.tax_basis_pp(t)
        p.gp_end(t)
        p.av_pp_at(t, projection.EOM)
        p.av_at(t, projection.BEF_WD)
        for kind in kinds:
            p.claims_over_av(t, kind)
