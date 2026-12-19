"""mx2cy's sample run for Cancer_JP_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two
reports and the seven checks reach all but these: ``model_point`` and the six label
accessors, which only a reader asks for; ``point_id``, which only a refusal names;
``surv_5y`` and ``mu_ex``, the survival ratio and its hazard, which ``Data`` turns into
the monthly factor the diagnosed mortality reads; ``unlock``, the cohort unlocking, whose
share the recursions read instead; the two engine cells of a float age,
``mort_rate_at_age`` and ``sex_factor``, which no other cell calls, ``Data`` holding the
mortality table read inline and the sex factor at each band's midpoint; and the count at
``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR``, which no formula reads.  Those are called
here too, each cell of a month in every month of the frame and the month after it, and
the engine cells in every month of cover, at the ages ``Cancer_JP_S`` reads them at: the
attained age and the offset, and each incidence band's midpoint.  Every kind, the total
``ALL`` among them, is reached by the reports.  A code a cell refuses is not called,
since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the selective-lapse loading, the age offset, the cancer-free mortality,
the stay bands by age, the validity adjustment and the 定期 repricing, which the splice
grid's References switch on; the 先進医療 room binding, which the points read under
References of their own hold; the disability trigger, which a variant of the grid takes;
and a power past the largest float, which the refusals reach.  That is enough to type
every cell, because every branch of a cell returns the one type its other branches
return, a count a float in every branch, ``0.0``, ``-1`` or ``False`` outside cover.
What the compiled model computes on those branches is not traced but tested: the compile
tests run it there and compare it with modelx, C4 on the splice grid, at the contract's
longest covers and on tables past the contract, and the refusal test on the overflow.

The label accessors ``chassis()``, ``sex()``, ``prem_period_type()``, ``prem_mode()`` and
``waiver_trigger()`` each validate their column, as ``Cancer_JP_S``'s ``chassis``,
``sex``, ``prem_period_type`` and ``waiver_trigger`` do, so each returns text or raises,
whatever ``Data`` holds, and each compiles to ``str``. ``policy_id()`` returns ``str`` of
its column, as ``Cancer_JP_S``'s does, and refuses nothing, so ``spec_sec.py`` declares it
``object``, as a label that refuses nothing compiles. None needs a trace on anything but
text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, a female point
# issued at 20 and covered to her terminal age, 118, 1,188 months, on either design with
# both riders, issued now or 120 months on, at the shipped References or with every
# switch that ships off on, needs a limit of 2,413 in the export, and the reports and
# checks below, which run in ascending t, need 128 from a script's top level (measured at
# M12).  So the build itself needs 128, and the rest is margin for an edit that calls a
# cell cold.  The limit is four times the first, rounded up to the thousand, 10,000, which
# a test holds to this comment.
sys.setrecursionlimit(10_000)

from Cancer_JP_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_cancer_roll_fwd()
    p.check_cycle_ledger()
    p.check_insitu_ledger()
    p.check_treat_cap()
    p.check_adv_cap()
    p.check_net_cf()
    p.model_point(), p.policy_id(), p.chassis(), p.sex(), p.prem_period_type()
    p.prem_mode(), p.waiver_trigger()
    p.point_id()
    p.surv_5y(), p.mu_ex()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.BEF_DECR)
        p.pols_if_at(t, projection.BEF_LAPSE)
        p.pols_if_at(t, projection.AFT_DECR)
        p.unlock(t)
        if p.is_active(t):
            p.mort_rate_at_age(p.age(t) + projection.mort_age_offset)
            p.sex_factor(p.inc_band_at_age(p.age(t)) + 2.5)
