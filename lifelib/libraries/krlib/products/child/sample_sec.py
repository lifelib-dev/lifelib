"""mx2cy's sample run for Child_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table: the three
reports and the twelve checks; every cell of no parameter, ``model_point``, the five
labels and ``point_id`` among them, which only a reader or a refusal asks for, and
``acq_cost_months``, which only ``run.py`` printed; every cell of ``t`` alone, in every
month of the frame and the month after it, ``policy_year`` and ``ref_mort_rate``'s callers
among them, which no formula reads in a frame; each strand's count and the total at every
timing and the claims at every kind and their total, the count at ``AFT_DECR`` among them,
which no formula reads; and the engine cells, ``Child_KR_S``'s cells of a text or a float
parameter that no compiled cell calls, each at the arguments ``Child_KR_S``'s sweep asks:
``basis_param`` at each of the basis's thirteen names, ``mort_series`` at each sex,
``lapse_param`` at each of the lapse table's three rates, ``inc_pivots`` and
``inc_rate_at`` at each of the eleven causes, the second at the 만나이 the frame reads, and
``refund_build`` and ``refund_taper`` at the frame's durations and run-off fractions.  The
cells of another code, the incidence by cause, the ledgers, the covers, the benefits and
the module's two terms, are reached by those at every code a formula passes.  A code a
cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: a rate past 1, which the refusals reach; the inflation's power past the
largest float; the 기준연령's rate of 0 on a point in force, which raises; and the
surrender-charge cap's formula limb on a point issued at the valuation date, which the
splice grid's formula pair takes.  That is enough to type every cell, because every
branch of a cell returns the one type its other branches return, a count a float in every
branch, ``0.0`` or ``False`` outside cover.  What the compiled model computes on those
branches is not traced but tested: the compile tests run it there and compare it with
modelx, C4 on the splice grid, at the contract's longest cover and where the formula limb
binds, and the refusal test on the overflow and the zero divisor.

The label accessors, ``sex()``, ``payer_sex()``, ``cv_form()`` and ``lapse_basis()``, each
validate their column, as ``Child_KR_S``'s do, so each returns text or raises, whatever
``Data`` holds, and each compiles to ``str``; ``policy_id()``, which returns ``str()`` of
its column and refuses nothing, is declared ``object`` by ``spec_sec.py``.
"""
import inspect
import sys

# The export does not raise the recursion limit as modelx does (F7), and its chains recurse
# in Python, a cell a month.  The deepest call the contract allows is in the last month of
# the longest frame, a 110세만기 point issued at 0, 1,321 months, now or 120 months on,
# with both waivers and the broad definitions on: the cash flow statement's residual
# there, check_net_cf_resid, on the point born at 0, needs a limit of 2,694 in the export,
# called cold; on the 태아 point born at six months 2,693; net_cf 2,691, the count's
# maturity 2,687 and the ledgers 2,661, every cell of the last two months and of no month
# probed and the deepest bisected, one cold child at a time (JPLIB-SEC-PLAN.md §4,
# *Decided at the review of M18*).  The reports and checks below, which run in ascending t,
# need 128 from a script's top level (measured at M8).  So the build itself needs 128, and
# the rest is margin for an edit that calls a cell cold.  The limit is four times the
# first, 10,776, rounded up to the thousand, 11,000, which a test holds to this comment.
sys.setrecursionlimit(11_000)

from Child_KR_SEC_nomx import mx_model  # noqa: E402

REPORTS = ("result_cf", "result_pols", "result_val")
CHECKS = ("check_pols_roll_fwd", "check_waiver_split", "check_exit_total",
          "check_cover_at_birth", "check_once_only", "check_neonatal_term", "check_cv_floor",
          "check_av_bounds", "check_surr_chg_cap", "check_acq_cost_cap", "check_refund_grid",
          "check_net_cf")
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL", "EVENT", "LIABILITY", "NEONATAL",
         "DEATH", "LAPSE", "MATURITY", "VOID", "ALL")
BASIS_NAMES = ("disab_severity", "disease_disab_severity", "surgery_rate_cancer",
               "surgery_rate_cerebral", "surgery_rate_cardiac", "hosp_cap_factor",
               "waiver_disab_share", "leak_share", "void_rate_ann", "net_prem_ratio",
               "liability_severity", "payer_disab_ratio", "broad_def_factor")
SEXES = ("M", "F")
LAPSE_NAMES = ("first_year_rate", "completion_rate", "ultimate_rate")
CAUSE_NAMES = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
               "cardiac", "fracture", "burn", "liability", "hosp_acc", "hosp_dis")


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
FORMULAS = parameters(projection)
NOARG = sorted(name for name, params in FORMULAS.items() if not params)
MONTHLY = sorted(name for name, params in FORMULAS.items() if params == ("t",))
for idx in range(len(data.model_point_table())):
    p = projection[idx]
    for name in REPORTS + CHECKS:
        getattr(p, name)()
    for name in NOARG:
        getattr(p, name)()
    for t in range(p.proj_len() + 1):
        for name in MONTHLY:
            getattr(p, name)(t)
        for timing in TIMINGS:
            p.pols_if_at(t, getattr(projection, timing))
            p.pols_pay_at(t, getattr(projection, timing))
            p.pols_waived_at(t, getattr(projection, timing))
        for kind in KINDS:
            p.claims(t, getattr(projection, kind))
    for name in BASIS_NAMES:
        p.basis_param(name)
    for name in SEXES:
        p.mort_series(name)
    for name in LAPSE_NAMES:
        p.lapse_param(name)
    ages = sorted({min(p.age_man(t), 100) for t in range(p.proj_len())
                   if p.is_active(t) and p.born(t)})
    for name in CAUSE_NAMES:
        p.inc_pivots(name)
        for x in ages:
            p.inc_rate_at(x, name)
    for t in range(p.proj_len()):
        if p.is_active(t):
            p.refund_build(p.duration_years(t))
            p.refund_taper(p.runoff(t))
