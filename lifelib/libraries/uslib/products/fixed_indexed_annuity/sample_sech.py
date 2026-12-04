"""mx2cy's sample run for FIA_US_SECH: the model run on its committed points.

For every point of the committed table it computes the five reports and the two checks,
then calls the cells only a reader asks for (``model_point`` and the eight label
accessors), ``bonus_factor`` and ``activation_rate``, the five decodes no committed point
asks, the engine cells at the arguments ``FIA_US_S``'s own tests use, and, in every month
of the frame and the month after it, ``wd_cum_pp``, ``av_indexed_pp``, each timed cell at
every code of its family and each kinded cell at its three kinds, and ``claims_over_av``
at ``ALL``, so that every cell is typed from the values it computes.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest calls the
# contract allows, check_pols_roll_fwd_resid, expenses and pols_lapse cold in the last month
# of the longest frame, issue age 40, issued now or 120 months on, each need a limit of
# 2,001 in the export, and the reports below, which run in ascending t, need 742, the
# export's import among the frames they run under (measured at M21).  So the build itself
# needs 742, and the rest is margin for an edit that calls a cell cold.  The limit is four
# times the first, rounded up to the thousand, 9,000, which a test holds to this comment.
sys.setrecursionlimit(9_000)

from FIA_US_SECH_nomx import mx_model  # noqa: E402

LABELS = ("policy_id", "sex", "tax_status", "glwb_basis", "credit_method", "rollup_id",
          "scenario_id", "wd_schedule_id")

projection = mx_model.Projection
FAMILIES = {
    "pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_MORT", "BEF_LAPSE", "AFT_DECR"),
    "av_pp_at": ("BEF_PREM", "BEF_INV", "BEF_FEE", "BEF_WD", "EOY"),
    "av_fixed_pp_at": ("BEF_PREM", "BEF_INV", "BEF_FEE", "BEF_WD", "EOY"),
    "av_indexed_pp_at": ("BEF_PREM", "BEF_INV", "BEF_FEE", "BEF_WD", "EOY"),
    "av_at": ("BEF_PREM", "BEF_INV", "BEF_FEE", "BEF_WD", "EOY"),
    "benefit_base_pp_at": ("BEF_ROLLUP", "BEF_STEP_UP", "BEF_WD", "EOY"),
    "lw_pp_at": ("BEF_WD", "EOY"),
}
KINDED = ("pols_decr", "claim_pp", "claim_from_av_pp", "claims", "claims_from_av",
          "claims_over_av")
KINDS = ("DEATH", "LAPSE", "MATURITY")
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.result_glwb()
    p.result_cf_annual()
    p.check_av_roll_fwd()
    p.check_pols_roll_fwd()
    p.model_point()
    for label in LABELS:
        getattr(p, label)()
    p.bonus_factor()
    p.is_credit_spread(), p.is_credit_trigger(), p.is_step_up_at_exercise()
    p.is_rb_dollar(), p.is_collar_surrender_value()
    for a in (55, 60, 72, 73, 74):
        p.activation_rate(a)
    for r in (-0.1, 0.0, 0.03, 0.1):
        for method in ("cap", "par", "par_cap", "spread", "trigger"):
            p.credit_rate_on(r, method)
    for basis in ("single", "joint"):
        for a in range(40, 121):
            p.payout_rate(a, basis)
    for args in ((0.0, 0.0), (0.02, 0.0), (0.04, 0.01), (0.08, 0.0), (0.08, 0.02)):
        p.mgsv_rate_statutory(*args), p.mgsv_rate_is_compliant(*args)
    for t in range(p.proj_len() + 1):
        p.wd_cum_pp(t)
        p.av_indexed_pp(t)
        for cell, labels in FAMILIES.items():
            for label in labels:
                getattr(p, cell)(t, getattr(projection, label))
        for cell in KINDED:
            for kind in KINDS:
                getattr(p, cell)(t, getattr(projection, kind))
        p.claims_over_av(t, projection.ALL)
