"""mx2cy's sample run for Pension_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  And a call that raises types
its cell, and every cell beneath it on the stack, as a Python object too: mx2cy logs a
call unwound by an exception as returning ``None``, which merges with the type the cell
returns elsewhere to ``object`` (uslib's M22).  So the run calls every cell, of ``Data`` and
of ``Projection``, at least once, on every point of the committed table, and each only
where the point computes it, so that no call raises.

First every ``Data`` cell of no parameter, bare, so that each vector, extent and item is
typed whatever the projections reach: ``struck_unknown``, which only a point valued after
its 연금개시일 reads, and ``mort_revised_row``, which only a ``commencement`` or ``ratchet``
point reads, among them.  Then, on each point: the three reports and the nine checks,
which reach every cell of a month the projection computes; every ``Projection`` cell of no
parameter, ``model_point``, ``point_id`` and the eight label accessors among them, and the
five quantities struck at the 연금개시일 on the points valued after it, NaN there; in every
month and the month after the frame, the cells and codes no report or check reads,
``policy_year``, the count at ``AFT_DECR`` and the fund at ``BEF_PREM``; and the engine
cells at every item a formula of :mod:`~.Pension_KR_S`'s reads, ``pricing_basis``,
``expense_basis`` and ``tax_basis``, and ``mort_anchor`` at the six parameters of the
point's issue table.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: a credited rate at or below 0 at the switch, the certain factor's ``k``;
a power past the largest float; the statutory cap's floor and the surrender charge's cap;
a survival to the switch the projection takes to 0; which the splice grid's variants and
the refusals reach.  That is enough to type every cell, because every branch of a cell
returns the one type its other branches return, an amount or a count a float in every
branch, ``0.0`` or ``False`` outside cover, and a code or a year an int.  What the compiled
model computes on those branches is not traced but tested: the compile tests run it there
and compare it with modelx, C4 on the splice grid, at the contract's longest covers and
where the caps bind, and the refusal test on the overflows and the zero divisors.

The labels ``sex()``, ``payout_form()``, ``mort_vintage()`` and ``lapse_basis()`` each
validate their column, as ``Pension_KR_S``'s do, so each returns text or raises, whatever
``Data`` holds, and each compiles to ``str``; ``decl_path_id()``, ``guar_ladder()``,
``mort_table_issue()`` and ``mort_table_struck()`` each return their column as read and are
declared ``object`` in ``spec_sec.py``, so none needs a trace on anything but text.
"""
import inspect
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is at the closing time of the longest cover, a jongsin yeongeum-hyeong
# point issued at 0, its yeongeum gaesiil at 80 after the three-year napip yuye, projected
# to the terminal age, 120, 1,452 months, now or 120 months on, on the ratchet vintage:
# the survival there, lives_if, and the dividends, div_acc_pp, called cold, each run their
# chain one cell a month back to the point's first month, which reads mort_table_name(),
# and on a ratchet point valued at or before its yeongeum gaesiil that compares the two
# vintages' annuity factors at the chain's foot, so that each needs a limit of 2,940 in the
# export (M20's review, finding 9).  On the issue vintage the survival needs 2,934, the
# dividends 2,930 and the premiums paid 2,910, whose chains run the frame's length too;
# and the claims of a death in the last month 2,036, the count at BEF_LAPSE and the
# roll-forward's residual there 2,034, the cash flow residual 2,032 and net_cf 2,030, each
# reading the count's chain over the deferral, 996 months, before the payout's closed
# form.  Every cell the last month, the closing time, the deferral's last month and the
# switch read was profiled cold, on each vintage, and each within 120 frames of the
# deepest, and each head of a chain, bisected, cold, in a process of its own, one at a time
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*).  The reports, checks and cells
# below, which run in ascending t, need 862 from a script's top level, a point valued in
# its deferral striking its annuity in the first payout month from the fund's chain back
# to its first month before any column has.  So the build itself needs 862, and the rest is
# margin for an edit that calls a cell cold.  The limit is four times the first, 11,760,
# rounded up to the thousand, 12,000, which a test holds to this comment.
sys.setrecursionlimit(12_000)

from Pension_KR_SEC_nomx import mx_model  # noqa: E402

REPORTS = ("result_cf", "result_pols", "result_tax")
CHECKS = ("check_pols_roll_fwd", "check_av_roll_fwd", "check_cv_floor",
          "check_surr_chg_cap", "check_min_fund", "check_annuity_total",
          "check_annuity_limit", "check_mort_law", "check_net_cf")
ANCHOR_ITEMS = ("law_a", "law_b", "law_c", "age_setback", "improve_factor", "omega_age")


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
PRICING = data.pricing_values().index.tolist()
EXPENSES = data.expense_values().index.tolist()
TAXES = data.tax_values().index.tolist()
for idx in range(len(data.model_point_table())):
    p = projection[idx]
    for name in REPORTS + CHECKS:
        getattr(p, name)()
    for name in NOARG:
        getattr(p, name)()
    for t in range(p.proj_len() + 1):
        p.policy_year(t)
        p.pols_if_at(t, projection.AFT_DECR)
        p.av_pp_at(t, projection.BEF_PREM)
    for item in PRICING:
        p.pricing_basis(item)
    for item in EXPENSES:
        p.expense_basis(item)
    for item in TAXES:
        p.tax_basis(item)
    for item in ANCHOR_ITEMS:
        p.mort_anchor(projection.ANNUITANT_ISSUE, item)
