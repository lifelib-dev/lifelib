"""mx2cy's sample run for VA_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  And a call that raises types
its cell, and every cell beneath it on the stack, as a Python object too: mx2cy logs a
call unwound by an exception as returning ``None``, which merges with the type the cell
returns elsewhere to ``object`` (uslib's M22).  So the run calls every cell, of ``Data`` and
of ``Projection``, at least once, on every point of the committed table, and each only
where the point computes it, so that no call raises.

First every ``Data`` cell of no parameter, bare, so that each vector, extent and charge is
typed whatever the projections reach: ``set_bond_count``, which only a de-risking on a set
whose 채권형 holds nothing reads, and ``struck_unknown``, which only a point valued after its
연금개시 reads, among them.  Then, on each point: the four reports and the eight checks,
which reach every cell of a month the projection computes; every ``Projection`` cell of no
parameter, ``model_point``, ``point_id``, the five label accessors and ``fund_ids``, an
engine cell, among them, and the four quantities struck at the 연금개시 on the points
valued after it; in every month and the month after the frame, the statement cells no
report or check reads, ``charge_income``, ``prem_charges``, ``annuity_charges``,
``gmdb_charges``, ``gmab_charges``, ``gmab_claims``, ``prem_alloc_ratio``,
``prem_paid_gross_pp`` and ``wd_cum_pp``, and the codes the reports leave unread, the count
at ``BEF_LAPSE``, the account at ``BEF_PREM`` and the account released at ``LAPSE``, the
other kinds and ``MATURITY``'s; the payout's crediting rate at every year of the annuity
factor, ``credit_rate(k)``, which no formula reads past ``k = 0``; and the engine cell
``charge_rate`` at every line of the charge table.  Every other timing, instant and kind is
reached by the reports and the checks.  A code a cell refuses is not called, since a raise
is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: a set of three funds, the 월공제액 capped at an account run dry and the
중도인출's cumulative cap, which the splice grid's variants reach; a power past the largest
float, which the refusals reach; and a 채권형 at nil at a de-risking, which no row the
generator writes reaches, a row opened so by the tests' own hand reaching it.  That is
enough to type every cell, because every branch of a cell returns the one type its other
branches return, an amount or a count a float in every branch, ``0.0`` or ``False``
outside cover.  What the compiled model computes on those branches is not traced but
tested: the compile tests run it there and compare it with modelx, C4 on the splice grid,
at the contract's longest covers, on a set of three funds and on the opening state's
edges, a 채권형 at nil at a de-risking among them, and the refusal test on the overflows.

The label accessors ``policy_id()``, ``sex()``, ``fund_set()``, ``scenario_id()`` and
``crediting_basis()`` each return their column as read, as ``VA_KR_S``'s do, and are
declared ``object`` in ``spec_sec.py``, so none needs a trace on anything but text.
"""
import inspect
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is in the last month of the longest frame, a point issued at 15, its
# 연금개시 at 80 after 20 years' premiums, projected to the terminal age, 120, 1,260 months,
# now or 120 months on, with the 추가납입 and the 중도인출 on: the withdrawals to date at the
# frame's closing time, wd_cum_pp(proj_len()), whose chain runs one cell a month back to
# t_entry(), called cold, needs a limit of 2,567 in the export, and so does the strike
# there, prem_paid_pp(proj_len()); each in the last month 2,565; the claims' total in the
# last month and the net cash flow's residual at the closing time 2,554; net_cf there, the
# four kinds and the residual in the last month 2,552.  Every cell the last month, the
# closing time, the deferral's last month or the 연금개시's month reads was called cold on a
# fresh ItemSpace, its depth measured by a profile hook, and each within fourteen of the
# deepest bisected in a child of its own, one at a time (JPLIB-SEC-PLAN.md §4, *Decided at
# the review of M18*).  The reports and checks below, which run in ascending t, need 128
# from a script's top level (measured at M18).  So the build itself needs 128, and the
# rest is margin for an edit that calls a cell cold.  The limit is four times the first,
# rounded up to the thousand, 11,000, which a test holds to this comment.
sys.setrecursionlimit(11_000)

from VA_KR_SEC_nomx import mx_model  # noqa: E402

REPORTS = ("result_cf", "result_pols", "result_av", "result_charges")
CHECKS = ("check_net_cf", "check_pols_roll_fwd", "check_av_roll_fwd", "check_charge_split",
          "check_gmdb_floor", "check_bond_floor", "check_surr_chg_cap", "check_prem_alloc")
STATEMENT_CELLS = ("charge_income", "prem_charges", "annuity_charges", "gmdb_charges",
                   "gmab_charges", "gmab_claims", "prem_alloc_ratio", "prem_paid_gross_pp",
                   "wd_cum_pp")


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
NOARG = sorted(name for name, params in parameters(projection).items() if not params)
LINES = data.charge_rates().index.tolist()
for idx in range(len(data.model_point_table())):
    p = projection[idx]
    for name in REPORTS + CHECKS:
        getattr(p, name)()
    for name in NOARG:
        getattr(p, name)()
    for t in range(p.proj_len() + 1):
        for name in STATEMENT_CELLS:
            getattr(p, name)(t)
        p.pols_if_at(t, projection.BEF_LAPSE)
        p.av_pp_at(t, projection.BEF_PREM)
        p.claims_from_av(t, projection.LAPSE)
        p.claims_from_av(t, projection.MATURITY)
    for k in range(int(p.omega_age) - p.annuity_age()):
        p.credit_rate(k)
    for line in LINES:
        p.charge_rate(line)
