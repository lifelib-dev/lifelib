"""mx2cy's sample run for VA_US_SECH: the calls that type every cell.

The released ``sample_sec.py``, keyed by ``point_id``: on each point of the committed table,
``Projection[point_id]``, the four reports and the three checks; every ``Projection`` cell
of no parameter, ``model_point``, the label accessors and ``sub_ids`` among them; every
monthly cell, from ``t = 0`` to the month after the frame, ``t = proj_len()``; each timed
cell at every code of its family, ``sa_pp_at`` and the subaccount cells at every subaccount
the point's set holds, and each kinded cell at its three kinds, ``claims`` and
``claims_over_av`` at ``ALL`` too; the rate scenario at both columns, ``VIX_SQ`` and
``CMT10``, from the point's first month with a level; the quarter readers at every quarter
from the point's first on the books; the keyed readers at every policy month, completed
year and attained age of cover; the subaccount readers at every id the set holds; and the
three engine cells keyed by a float at the arguments the module's own tests use.  First
every ``Data`` cell of no parameter, bare.  The released sample's second instance, run on a
doctored copy of the table, is not run: the sample runs the committed table only.
"""
import inspect
import sys

# The deepest calls the contract allows need a limit of 2,092 in the export, and the
# reports 1,149 (the released sample's measurement); four times the first, rounded up.
sys.setrecursionlimit(9_000)

from VA_US_SECH_nomx import mx_model  # noqa: E402

ITM_RATIOS = (0.0, 0.5, 1.0, 1.1, 1.3, 1.5, 2.0)
VIX_RAW_ARGS = ((0.0125, 204.42), (0.0145, 602.30), (0.0125, 0.0), (0.0125, 1500.0))
VIX_CLIP_ARGS = ((0.0142, 0.0186), (0.0142, 0.0126), (0.008, 0.002), (0.0245, 0.04))
FAMILIES = {
    "pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
    "av_pp_at": ("BEF_PREM", "BEF_WD", "BEF_INV", "BEF_FEE", "EOM"),
    "av_at": ("BEF_PREM", "BEF_WD", "BEF_INV", "BEF_FEE", "EOM"),
    "gwb_pp_at": ("BEF_PREM", "BEF_WD", "BEF_ANNIV"),
    "gawa_pp_at": ("BEF_PREM", "BEF_WD", "BEF_ANNIV"),
    "rb_pp_at": ("BEF_PREM", "BEF_WD", "BEF_ANNIV"),
}
SA_TIMINGS = ("BEF_PREM", "BEF_WD", "BEF_INV", "BEF_FEE", "EOM")
KINDED = ("pols_decr", "claim_pp", "claim_from_av_pp", "claims", "claims_from_av",
          "claims_over_av")
KINDS = ("DEATH", "LAPSE", "MATURITY")
TOTALLED = ("claims", "claims_over_av")
SCENARIO = ("cmt10",)             # keyed by t alone, but read from the first level only


def parameters(space):
    """Each formula of ``space``'s class, by name, and its parameters but ``self``."""
    found = {}
    for name, member in vars(type(space)).items():
        if not name.startswith("_") and inspect.isfunction(member):
            found[name] = tuple(inspect.signature(member).parameters)[1:]
    return found


data = mx_model.Data
for name, params in parameters(data).items():
    if not params:
        getattr(data, name)()

projection = mx_model.Projection
cells = parameters(projection)
NOARG = sorted(name for name, params in cells.items() if not params)
MONTHLY = sorted(name for name, params in cells.items()
                 if params == ("t",) and name not in SCENARIO)
rates = data.rate_scenario_steps_by_number()
for key in data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.result_bases()
    p.check_av_roll_fwd()
    p.check_pols_roll_fwd()
    p.check_charge_split()
    for name in NOARG:
        getattr(p, name)()
    ids = [p.subaccount_id(j) for j in range(p.subaccount_count())]
    entry, n = p.t_entry(), p.proj_len()
    s = p.rate_scenario_number()
    rate_first = int(rates.loc[s].index.min()) if s > 0 else n + 1
    for t in range(n + 1):
        for name in MONTHLY:
            getattr(p, name)(t)
        for cell, labels in FAMILIES.items():
            for label in labels:
                getattr(p, cell)(t, getattr(projection, label))
        for cell in KINDED:
            for kind in KINDS:
                getattr(p, cell)(t, getattr(projection, kind))
        for cell in TOTALLED:
            getattr(p, cell)(t, projection.ALL)
        for i in ids:
            p.sa_pp(t, i)
            p.sa_weight(t, i)
            for label in SA_TIMINGS:
                p.sa_pp_at(t, i, getattr(projection, label))
            if t >= entry:
                p.inv_return_mth(t, i)
                p.unit_growth(t, i)
        if t >= max(entry, rate_first):
            p.cmt10(t)
            p.scenario_rate(t, projection.VIX_SQ)
            p.scenario_rate(t, projection.CMT10)
    if s > 0:
        for k in range(max(p.duration_mth_init(), 0) // 3 + 1, p.maturity_mth() // 3 + 1):
            p.vix_sq(k)
            p.phi_glwb_vix(k)
    for m in range(p.maturity_mth()):
        p.t_of_month(m)
        p.prem_scheduled_pm(m)
        p.wd_scheduled_pm(m)
    for k in range(p.policy_term()):
        p.surr_charge_rate_at(k)
    for a in range(p.age_at_entry(), p.omega_age):
        p.mort_rate_base_at(a)
        p.gawa_pct_at_age(a)
    for i in ids:
        p.alloc(i)
        p.fund_expense_rate(i)
        p.sa_pp_init(i)
    for ratio in ITM_RATIOS:
        p.lapse_itm_mult(ratio)
    for args in VIX_RAW_ARGS:
        p.fee_rate_vix_raw(*args)
    for args in VIX_CLIP_ARGS:
        p.fee_rate_vix_clip(*args)
