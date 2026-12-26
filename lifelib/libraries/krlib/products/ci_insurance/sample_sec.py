"""mx2cy's sample run for CI_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the nine checks reach all but these: ``model_point`` and the three label
accessors, ``sex``, ``first_year_scope`` and ``lapse_basis``, which only a reader asks for;
``point_id``, which only a refusal names; ``ci_wait_factor``, the first year's proration
for the 90-day 보장개시일, ``disc_factor``, the 예정이율's annual discount factor, and
``prem_net_level_pp``, the annualised net premium, reporting figures no formula reads;
``ci_rate``, the annual CI rate, a reporting figure the projection reads monthly instead;
and ``loan_avail_ci_pp``, the post-CI loan room, published and never drawn on.  Those are
called here too, each cell of a month in every month of the frame and the month after it,
and the post-CI room at every month-end of the frame.  And the count at ``BEF_LAPSE`` and
at ``AFT_DECR``, which no formula reads: the reports and the checks ask the count at
``BEF_NB`` and ``BEF_DECR`` alone, and these two are called in every month of the frame
and the month after it.  Every kind, the total ``ALL`` among them, both flags of a cohort
and the five causes are reached by the reports and the checks.  A code a cell refuses is
not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the mortality cap below the terminal age, which the splice grid's
variant reaches; every module on a 전기납 point and the premiums paid binding the benefit,
which its variants take; and a power past the largest float, which the refusals reach.
That is enough to type every cell, because every branch of a cell returns the one type its
other branches return, a count a float in every branch, ``0.0`` or ``False`` outside
cover.  What the compiled model computes on those branches is not traced but tested: the
compile tests run it there and compare it with modelx, C4 on the splice grid, at the
contract's longest cover and where the caps bind, and the refusal test on the overflow.

The label accessors, ``sex()``, ``first_year_scope()`` and ``lapse_basis()``, each validate
their column, as ``CI_KR_S``'s do, so each returns text or raises, whatever ``Data`` holds,
and each compiles to ``str``; none needs a trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is on the longest cover, a 전기납 point issued at 15 and covered to the
# terminal age, 110, 1,152 months, every module on, its loan drawn at year 1: the loan's
# roll-forward residual at the closing month-end, check_loan_roll_fwd_resid(1152), called
# cold, runs the loan's chain one cell a month-end back to the point's first, reading the
# loan at the month-end past the frame, and at the draw reads the value there, the
# pricing's chain of a cell a policy year standing on the loan's, and needs a limit of
# 2,507 in the export, at the last month-end but one 2,505; the loan itself 2,503 at the
# closing month-end and 2,501 at the one before.  With the loan drawn at year 30, now or
# 120 months on: the decrement sum's total, pols_exit_cum, at proj_len() 2,356 and in the
# last month 2,354, its running sum and error and the post-CI survival 2,354, the
# roll-forwards' and the cash flow statement's residuals and the claims' total 2,349,
# net_cf, the count and the nominals' total 2,347, the post-CI count 2,343, the pre-CI
# count 2,341 and the waived count 2,339.  Every cell the last month or the closing
# month-end reads, and every cell of a month-end or a policy month at the last two, was
# measured called cold on all three rows, in a process of its own, one at a time, and the
# deepest bisected (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*; M6's review,
# finding 8).  The reports, checks and cells below, which run in ascending t, need 210
# from a script's top level (measured at M6).  So the build itself needs 210, and the rest
# is margin for an edit that calls a cell cold.  The limit is four times the first, 10,028,
# rounded up to the thousand, 11,000, which a test holds to this comment.
sys.setrecursionlimit(11_000)

from CI_KR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.result_val()
    p.check_pols_roll_fwd()
    p.check_ci_state_roll_fwd()
    p.check_decrement_sum()
    p.check_pol_val_roll_fwd()
    p.check_accel_complement()
    p.check_resid_floor()
    p.check_cv_carve_out()
    p.check_loan_roll_fwd()
    p.check_net_cf()
    p.model_point(), p.sex(), p.first_year_scope(), p.lapse_basis()
    p.point_id(), p.ci_wait_factor(), p.disc_factor(), p.prem_net_level_pp()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.BEF_LAPSE)
        p.pols_if_at(t, projection.AFT_DECR)
        p.ci_rate(t)
    for d in range(p.d_base(), p.end_mth() + 1):
        p.loan_avail_ci_pp(d)
