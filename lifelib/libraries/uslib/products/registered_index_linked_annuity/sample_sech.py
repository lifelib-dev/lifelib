"""mx2cy's sample run for RILA_US_SECH: the model run on its committed policies.

``sample_sec.py`` keyed by ``point_id``: for every policy of the committed table it computes
the four reports and the three checks, then calls the cells only a reader asks for
(``model_point``, ``sex`` and the six label accessors), ``lapse_shock_year``,
``guar_min_rate`` at each rate kind, ``roll_share`` at each bucket, and, in every month of
the frame and the month after it, the cells and codes no report reads: each timed cell at
every code of its family, each kinded cell at its three kinds and ``ALL``, each bucketed one
at its three buckets, each leg and portfolio on each basis, the market at every column
name to the instant after that month, and the engine cells at the arguments
``RILA_US_S``'s own tests use, so that every cell is typed from the values it computes.
The second instance ``sample_sec.py`` runs on a doctored copy of the table, its labels
blank or numbers, is not run: the committed table only.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7); sample_sec.py's limit,
# four times the deepest call the contract allows (2,213), rounded up to the thousand.
sys.setrecursionlimit(9_000)

from RILA_US_SECH_nomx import mx_model  # noqa: E402

LABELS = ("policy_id", "crediting_type", "iv_family", "amort_rule", "scenario_id",
          "wd_schedule_id")

projection = mx_model.Projection
FAMILIES = {
    "pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_TERM_SURR", "AFT_DECR"),
    "inv_amt_pp_at": ("BEF_CREDIT", "BEF_ROLL", "BEF_WD", "AFT_WD"),
    "interim_value_pp_at": ("BEF_ROLL", "BEF_WD", "AFT_WD"),
    "iv_notional_pp": ("BEF_ROLL", "AFT_WD"),
    "fixed_proxy_pp": ("BEF_ROLL", "AFT_WD"),
    "budget_amort_pp": ("BEF_ROLL", "AFT_WD"),
    "deriv_proxy_pp": ("BEF_ROLL", "AFT_WD"),
    "trading_cost_pp": ("BEF_ROLL", "AFT_WD"),
    "fixed_acct_pp_at": ("BEF_WD", "AFT_WD"),
    "holding_acct_pp_at": ("BEF_WD", "AFT_WD"),
    "av_pp_at": ("BEF_WD", "AFT_WD"),
    "av_at": ("BEF_WD", "AFT_WD"),
}
KINDED = ("pols_decr", "claim_pp", "claim_from_av_pp", "claims", "claims_from_av",
          "claims_over_av")
KINDS = ("DEATH", "LAPSE", "MATURITY")
BUCKETED = ("roll_to_acct_pp", "wd_bucket_value_pp", "wd_alloc_pp")
BUCKETS = ("OPTION", "FIXED", "HOLDING")
NAMES = ("INDEX_LEVEL", "MVR", "RISK_FREE", "DIV_YIELD", "IMPL_VOL")
BASES = ("CURRENT", "TERM_START", "UPDATED_EXPIRY")
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.result_iv()
    p.check_av_roll_fwd()
    p.check_pols_roll_fwd()
    p.check_term_end_identity()
    p.model_point(), p.sex()
    for label in LABELS:
        getattr(p, label)()
    p.lapse_shock_year()
    for kind in ("CAP", "STEP", "EDGE"):
        p.guar_min_rate(getattr(projection, kind))
    for bucket in BUCKETS:
        p.roll_share(getattr(projection, bucket))
    legs = [p.opt_leg(i) for i in range(p.opt_leg_count())]
    for t in range(p.proj_len() + 1):
        p.duration_mth(t), p.fixed_leg_yield(t), p.nge_spread_implied(t)
        p.free_wd_base(t), p.free_wd_allow(t)
        p.credit_rate_accrued(t), p.declared_cap_solved(t)
        for cell, labels in FAMILIES.items():
            for label in labels:
                getattr(p, cell)(t, getattr(projection, label))
        for cell in KINDED:
            for kind in KINDS:
                getattr(p, cell)(t, getattr(projection, kind))
        p.claims(t, projection.ALL), p.claims_over_av(t, projection.ALL)
        for cell in BUCKETED:
            for bucket in BUCKETS:
                getattr(p, cell)(t, getattr(projection, bucket))
        for basis in BASES:
            p.opt_portfolio_at(t, getattr(projection, basis))
            p.opt_portfolio_abs_at(t, getattr(projection, basis))
            for leg in legs:
                p.opt_component_at(t, leg, getattr(projection, basis))
        for leg in legs:
            for timing in ("BEF_ROLL", "AFT_WD"):
                p.opt_component_pp(t, leg, getattr(projection, timing))
        p.credit_rate_by(t, projection.TERM_END), p.credit_rate_by(t, projection.PRORATED)
    for t in range(p.t_entry(), p.proj_len() + 1):
        p.risk_free(t), p.div_yield(t), p.impl_vol(t), p.index_level(t), p.mvr(t)
    for t in range(p.t_entry(), p.proj_len() + 2):
        for name in NAMES:
            p.market_state(t, getattr(projection, name))
    # The engine cells, at the arguments RILA_US_S's tests use.
    e = p.t_entry()
    for x in (-1.0, 0.0, 0.5):
        p.norm_cdf(x)
    for tau_ in (0.0, 1.0, 6.0):
        p.bs_call(100.0, 100.0, tau_, 0.04, 0.02, 0.2)
        p.bs_put(100.0, 90.0, tau_, 0.04, 0.02, 0.2)
        p.bs_binary_call(100.0, 100.0, tau_, 0.04, 0.02, 0.2)
    p.bs_d1(100.0, 100.0, 1.0, 0.04, 0.02, 0.2), p.bs_d2(100.0, 100.0, 1.0, 0.04, 0.02, 0.2)
    for leg in legs:
        p.opt_component(e, leg, 100.0, 1.0, projection.CURRENT)
        p.opt_component(e, leg, 100.0, 1.0, projection.TERM_START)
    p.opt_portfolio(e, 100.0, 1.0, projection.CURRENT)
    p.opt_portfolio_abs(e, 100.0, 1.0, projection.CURRENT)
    p.credit_rate_at(e, 1.0), p.credit_rate_at(e, 0.5), p.opt_budget_at_cap(e, 0.5)
