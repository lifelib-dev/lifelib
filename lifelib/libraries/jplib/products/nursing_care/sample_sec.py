"""mx2cy's sample run for LTC_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two
reports and the four checks reach all but these: ``model_point`` and the eight label
accessors, which only a reader asks for; ``point_id``, which only a refusal names;
``care_dem``, the rider's ledger as a count, whose share the recursions read instead; the
five engine cells of a text parameter, ``prev_param``, ``grade_share``, ``prev_grade``,
``inc_rate`` and ``inc_rate_mth``, which no other cell calls, ``Data`` holding the
logistic's parameters and each point's grade shares, and each limb's incidence written
inline; and the count at ``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR``, which no formula
reads.  Those are called here too, each cell of a month in every month of the frame and
the month after it, and the engine cells of a grade in every month of cover, at the three
grades ``LTC_JP_S`` reads them at, the point's waiver, lump-sum and annuity grades, and
``prev_param`` at the logistic's three names.  ``inc_rate_w`` and ``inc_rate_n``, which no
report or check of ``LTC_JP_S`` reaches, are read here by the limbs' monthly cells, and
are called too, in every month.  Every kind, the total ``ALL`` among them, is reached by
the reports.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the rider's ``min`` binding, which a heavy lapse table and the rider's
point's own selective lapse reach, T2's last two variants; the monthly entry rate's cap
at 1; a NaN through each bound; and each power past the largest float, expense
inflation's and the prevalence logistic's, which the refusals reach.  That is enough to
type every cell, because every branch of a cell returns the one type its other branches
return, a count a float in every branch, ``0.0`` or ``False`` outside cover.  What the
compiled model computes on those branches is not traced but tested: the compile tests run
it there and compare it with modelx, C4 on the splice grid, on T2's last two variants, at
the contract's longest covers and on tables past the contract, and the refusal test on the
overflows.

The label accessors ``sex()``, ``annuity_test()`` and ``prem_period_type()`` each validate
their column, as ``LTC_JP_S``'s do, so each returns text or raises, whatever ``Data``
holds, and each compiles to ``str``.  ``policy_id()``, the three grades and
``prem_mode()`` return ``str`` of their column, as ``LTC_JP_S``'s do, and refuse nothing,
so ``spec_sec.py`` declares each ``object``, as a label that refuses nothing compiles.
None needs a trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, a female point
# issued at 40 and covered to her terminal age, 118, 948 months, at ten instalments with
# every module on, issued now or 120 months on, needs a limit of 1,925 in the export, and
# the reports and checks below, which run in ascending t, need 243 from a script's top
# level (measured at M14).  So the build itself needs 243, and the rest is margin for an
# edit that calls a cell cold.  The limit is four times the first, rounded up to the
# thousand, 8,000, which a test holds to this comment.
sys.setrecursionlimit(8_000)

from LTC_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_nesting()
    p.check_ann_ledger()
    p.check_net_cf()
    p.model_point(), p.policy_id(), p.sex(), p.grade_lump(), p.grade_annuity()
    p.grade_waiver(), p.annuity_test(), p.prem_mode(), p.prem_period_type()
    p.point_id()
    for name in ("prev_ceil", "prev_beta", "prev_x_mid"):
        p.prev_param(name)
    grades = (p.grade_waiver(), p.grade_lump(), p.grade_annuity())
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.BEF_DECR)
        p.pols_if_at(t, projection.BEF_LAPSE)
        p.pols_if_at(t, projection.AFT_DECR)
        p.care_dem(t)
        p.inc_rate_w(t)
        p.inc_rate_n(t)
        if p.is_active(t):
            for grade in grades:
                p.grade_share(grade)
                p.prev_grade(t, grade)
                p.inc_rate(t, grade)
                p.inc_rate_mth(t, grade)
