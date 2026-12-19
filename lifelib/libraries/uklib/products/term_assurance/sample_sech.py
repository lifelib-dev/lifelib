"""mx2cy's sample run for Term_UK_SECH, the released sample keyed by ``point_id``: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the two checks reach all but these: ``model_point`` and the five label accessors,
which only a reader asks for; and the count at
``AFT_DECR``, the end of the month, which ``Term_UK_S``'s count chain read and this
model's carries at ``BEF_NB`` instead.  Those are called here too, the count in every month
of the frame and the month after it.  Every other timing and every kind are reached by the
reports and the checks.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: an annual payer, a family income benefit commuted in part, an indexed
waiver point, the decreasing shape at a schedule rate of 0 and a joint life who smokes,
which the splice grid's variants take; the clawback window open, which its References
open; the cap on mortality, which the cap's points reach; a commutation discount of 0, and
one whose monthly rate rounds to 0, 1e-17, at which the committed points run; and a power
past the largest float, which the refusals reach.  That is enough to type every cell,
because every branch of a cell returns the one type its other branches return, a count a
float in every branch, ``0.0`` or ``False`` outside cover.  What the compiled model
computes on those branches is not traced but tested: the compile tests run it there and
compare it with modelx, C4 on the splice grid, where the cap binds and at the two
discounts, and the refusal test on the overflows.

The run takes the committed model point table alone: a second instance of the export on a
doctored copy of the table would trace a second frame of model points, whose kinds differ
on the blank columns, and keep every read of the row on pandas.  ``shape()``,
``premium_mode()`` and ``mort_basis()`` validate their column, as ``Term_UK_S``'s do, so
each returns text or raises.  ``sex(life)`` and ``smoker(life)`` are this model's as
``Term_UK_SEC``'s first text wrote them, refusing a second life on a single-life point, so
the run asks the second life on a joint point alone.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, the waiver point
# on the select basis issued at 18 on a 50-year term, now or 120 months on, needs a limit
# of 1,246 in the export, and the reports and checks below, which run in ascending t, need
# 128 from a script's top level (measured at M2).  So the build itself needs 128, and the
# rest is margin for an edit that calls a cell cold.  The limit is four times the first,
# rounded up to the thousand, 5,000, which a test holds to this comment.
sys.setrecursionlimit(5_000)

from Term_UK_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_fib_ledger()
    p.model_point(), p.shape(), p.premium_mode(), p.mort_basis()
    p.sex(1), p.smoker(1)
    if p.is_joint():
        p.sex(2), p.smoker(2)
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)

