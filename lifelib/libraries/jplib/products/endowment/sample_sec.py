"""mx2cy's sample run for Endowment_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache, and
the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the six checks reach all but these: ``model_point`` and the six label
accessors, ``policy_id``, ``cell``, ``sex``, ``ph_sex``, ``schedule_id`` and
``dividend_type``, which only a reader asks for; ``point_id``, which only a refusal names;
``henreiritsu``, the 返戻率, which no formula reads; ``default_rate``, the premium-default
rate in its month, which no formula reads, the balance reading it by the anniversary
instead, ``default_rate_py``; and the counts at ``BEF_DECR`` and ``AFT_DECR``, the start
and the end of the month, which no formula reads, the paying strand and the waived one each
reading itself a month back.  Those are called here too, each cell of a month in every
month of the frame and the month after it.  Every other timing and every kind, the total
``ALL`` among them, and both bases, are reached by the reports and the checks.  A code a
cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the cap on either life's mortality, which the cap's rows reach; the
floors of the death benefit and the surrender at a balance past the value, the APL's
advance capped by the value, the dynamic surrender off 1, a staged payment at the
maturity date and the longest covers, which the splice grid's variants and the compile
tests' rows take; and a power past the largest float, which the refusals reach.  That is
enough to type every cell, because every branch of a cell returns the one type its other
branches return, a count a float in every branch, ``0.0`` or ``False`` outside cover.
What the compiled model computes on those branches is not traced but tested: the compile
tests run it there and compare it with modelx, C4 on the splice grid, at the contract's
longest covers, where each cap binds and where the floor binds, and the refusal test on
the overflow.

The label accessors ``policy_id()``, ``cell()``, ``sex()``, ``schedule_id()`` and
``dividend_type()`` each validate their column, so each returns text or raises, whatever
``Data`` holds, and each compiles to ``str``.  ``ph_sex()`` returns its column as read,
the 契約者's sex on the education cell and the blank, NaN, on the endowment cell, which has
no 契約者: the committed table holds both, so the run traces it on each and it compiles to
``object``, as a label that is not text must.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest frame, the 養老 cell's
# 60-year term from issue at 6 with the APL on, paying to maturity or for 15 years, now
# or 120 months on, needs a limit of 1,467 in the export, the 学資 cell's longest 555, and
# the calls below, which run in ascending t, need 128 from a script's top level (measured
# at M6).  So the build itself needs 128, and the rest is margin for an edit that calls a
# cell cold.  The limit is four times the first, rounded up to the thousand, 6,000, which
# a test holds to this comment.
sys.setrecursionlimit(6_000)

from Endowment_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.result_val()
    p.check_pols_roll_fwd()
    p.check_pol_val_roll_fwd()
    p.check_pol_val_terminal()
    p.check_surr_charge()
    p.check_staged_value()
    p.check_net_cf()
    p.model_point(), p.policy_id(), p.cell(), p.sex(), p.ph_sex(), p.schedule_id()
    p.dividend_type()
    p.point_id()
    p.henreiritsu()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.BEF_DECR)
        p.pols_if_at(t, projection.AFT_DECR)
        p.default_rate(t)
