"""mx2cy's sample run for LTC_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  And a call that raises types
its cell, and every cell beneath it on the stack, as a Python object too: mx2cy logs a
call unwound by an exception as returning ``None``, which merges with the type the cell
returns elsewhere to ``object`` (uslib's M22).  So the run calls every cell, of ``Data`` and
of ``Projection``, at least once, on every point of the committed table, and each only
where the point computes it, so that no call raises.

First every ``Data`` cell of no parameter, bare, so that each vector, array, extent and
parameter is typed whatever the projections reach.  Then, on each point: the two reports
and the six checks; every ``Projection`` cell of no parameter, ``model_point``,
``point_id``, the six label accessors and the decodes among them; every cell of ``t`` alone
in every month of the frame and the month after it, as C4's full sweep evaluates them; the
count at each of its four timings and the claims at each of their eight kinds, ``BEF_LAPSE``
and ``AFT_DECR``, which no formula reads, among them; ``disclosed_inc_at`` and
``disclosed_inc_ratio_at``, which no report or check reads, at every attained age of the
frame; and the six engine cells, which no compiled cell calls, each as ``LTC_KR_S``'s
formulas call it: ``prev_param`` at the logistic's three names, ``lapse_param`` at the
lapse table's four, ``dem_param`` at the dementia table's five, ``share_ge_at`` at ``g1``
and the point's benefit grade and ``share_slope_at`` at the benefit grade, each at every
attained age of the frame, and ``av_ratio_at`` at the run-off's fractions, 0 to 1 in
quarters.  The annuity's cohorts carried in, their survivals and their amounts, the
rider's basis and the account's run-off are reached by the reports on the points that hold
them.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the rider's ``min`` binding, which a heavy lapse table reaches, T2's
heavy variant; the progression's and the mortality caps binding beyond the two shipped
points' progression; a NaN through each floor and cap; a zero divisor; and a power past
the largest float, expense inflation's and the logistics' ``exp``, which the refusals
reach.  That is enough to type every cell, because every branch of a cell returns the one
type its other branches return, a count a float in every branch, ``0.0`` or ``False``
outside cover.  What the compiled model computes on those branches is not traced but
tested: the compile tests run it there and compare it with modelx, C4 on the splice grid,
on T2's heavy and capped variants, at the contract's longest covers and on tables that
move every array, and the refusal test on the divisors and the overflows.

The label accessors ``sex()``, ``benefit_grade()``, ``prem_mode()``, ``cv_form()`` and
``lapse_form()`` each validate their column, as ``LTC_KR_S``'s do, so each returns text or
raises, whatever ``Data`` holds, and each compiles to ``str``.  ``policy_id()`` returns
``str`` of its column, as ``LTC_KR_S``'s does, and refuses nothing, so ``spec_sec.py``
declares it ``object``, as a label that refuses nothing compiles.  None needs a trace on
anything but text.
"""
import inspect
import sys

# The export does not raise the recursion limit as modelx does (F7), and its chains recurse
# in Python, a cell a month.  The deepest call the contract allows is in the last month of
# cover of the longest frame, issued at 30, the youngest age the contract issues, and run
# to the 100세만기, 840 months, now or 120 months on, every module on: the statement's
# residual there, check_net_cf_resid(proj_len() - 2), whose count's chain runs one cell a
# month back to t_entry() through the three compartments' shares, called cold, the
# point's labels read and nothing else, so that its first table is read at the chain's
# foot, needs a limit of 1,738 in the export; net_cf there 1,736; the claims, their total,
# the care state's deaths, the count after the decrements and the care state's count after
# the month's certifications at the 만기 instant 1,734.  Every cell the last month, the
# 만기 instant and the month after it read, at every code and every whole year survived,
# was called so on a fresh ItemSpace, its depth measured by a profile hook, and each within
# four of the deepest bisected in a child of its own, one at a time (JPLIB-SEC-PLAN.md §4,
# *Decided at the review of M18*; M14's review: a call made after proj_len() has read the
# tables needs 21 less).  The reports and checks below, which run in ascending t, need 128
# from a script's top level (measured at M14).  So the build itself needs 128, and the rest
# is margin for an edit that calls a cell cold.  The limit is four times the first, rounded
# up to the thousand, 7,000, which a test holds to this comment.
sys.setrecursionlimit(7_000)

from LTC_KR_SEC_nomx import mx_model  # noqa: E402

REPORTS = ("result_cf", "result_pols")
CHECKS = ("check_pols_roll_fwd", "check_nesting", "check_ann_ledger", "check_av_continuity",
          "check_cv_form", "check_net_cf")
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("LUMP", "ANNUITY", "DEMENTIA", "DEATH", "LAPSE", "VOID", "MATURITY", "ALL")
PREV_NAMES = ("prev_ceil", "prev_beta", "prev_x_mid")
LAPSE_NAMES = ("lapse_year1", "lapse_completion", "lapse_ultimate", "lapse_level_std")
DEM_NAMES = ("dem_ceil", "dem_beta", "dem_x_mid", "dem_factor_m", "dem_factor_f")
FRACTIONS = (0.0, 0.25, 0.5, 0.75, 1.0)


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
        for kind in KINDS:
            p.claims(t, getattr(projection, kind))
    ages = sorted({p.age(t) for t in range(p.proj_len()) if p.is_active(t)})
    for x in ages:
        p.disclosed_inc_at(x)
        p.disclosed_inc_ratio_at(x)
        p.share_ge_at("g1", x)
        p.share_ge_at(p.benefit_grade(), x)
        p.share_slope_at(p.benefit_grade(), x)
    for name in PREV_NAMES:
        p.prev_param(name)
    for name in LAPSE_NAMES:
        p.lapse_param(name)
    for name in DEM_NAMES:
        p.dem_param(name)
    for fraction in FRACTIONS:
        p.av_ratio_at(fraction)
