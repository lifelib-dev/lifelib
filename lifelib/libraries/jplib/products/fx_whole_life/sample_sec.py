"""mx2cy's sample run for FXWholeLife_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the five checks reach all but these: ``model_point`` and the five label
accessors, ``shape``, ``sex``, ``currency``, ``idb_basis`` and ``target_action``, which
only a reader asks for; ``point_id``, which only a refusal names; the count at
``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR`` and the fund at ``BEF_PREM`` and ``AFT_INT``,
which no formula reads; and ``charge_param``, the engine cell of an item named by text,
which no other cell calls, ``Data`` holding each item a vector by shape.  Those are called
here too, each cell of a month in every month of the frame and the month after it, and
the engine cell at every item of the charge table.  Every other timing and every kind,
the total ``ALL`` among them, are reached by the reports and the checks.  A code a cell
refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the SINGLE shape with the path on, the ratchet binding, the APL with
the 低解約返戻金特則 off, ``yen_in`` apart from ``yen_out``, a target never reached, the
dynamic surrender's cap, a one-year 積立利率適用期間 and the prospective basis with the
ratchet on, which the splice grid's variants take; and a power past the largest float and
a zero divisor, which the refusals reach.  That is enough to type every cell, because
every branch of a cell returns the one type its other branches return, a count a float in
every branch, ``0.0`` or ``False`` outside cover.  What the compiled model computes on
those branches is not traced but tested: the compile tests run it there and compare it
with modelx, C4 on the splice grid, at the contract's longest covers and where the caps
bind, and the refusal test on the overflow and the divisors.

The label accessors, ``shape()``, ``sex()``, ``currency()``, ``idb_basis()`` and
``target_action()``, each validate their column, as ``FXWholeLife_JP_S``'s do, so each
returns text or raises, whatever ``Data`` holds, and each compiles to ``str``; none needs a
trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, a SINGLE female
# point issued at 0 and covered to her terminal age, 113, 1,368 months, now or 120 months
# on, needs a limit of 2,774 in the export, and the LEVEL shape's from 6, paying for life
# or for 240 months, 2,638; and the calls below, which run in ascending t, need 258 from a
# script's top level, the 特別積立金's benchmark being read first at the tenth anniversary,
# whose chain then runs from issue (measured at M8).  So the build itself needs 258, and
# the rest is margin for an edit that calls a cell cold.  The limit is four times the
# first, rounded up to the thousand, 12,000, which a test holds to this comment.
sys.setrecursionlimit(12_000)

from FXWholeLife_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
items = sorted(set(mx_model.Data.charge_table().index.get_level_values("item")))
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.result_av()
    p.check_pols_roll_fwd()
    p.check_av_roll_fwd()
    p.check_cv_ledger()
    p.check_net_cf()
    p.check_fx_ledger()
    p.model_point(), p.shape(), p.sex(), p.currency(), p.idb_basis(), p.target_action()
    p.point_id()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.BEF_DECR)
        p.pols_if_at(t, projection.BEF_LAPSE)
        p.pols_if_at(t, projection.AFT_DECR)
        p.av_pp_at(t, projection.BEF_PREM)
        p.av_pp_at(t, projection.AFT_INT)
    for item in items:
        p.charge_param(item)
