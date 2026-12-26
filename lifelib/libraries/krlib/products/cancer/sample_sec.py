"""mx2cy's sample run for Cancer_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The two reports
and the ten checks reach all but these: ``model_point`` and the five label accessors,
which only a reader asks for; ``point_id``, which only a refusal names;
``pols_if_init`` and ``prem_int_rate_used``, which no formula reads; ``excess_hazard``,
whose month's survival, ``excess_surv_mth``, the diagnosed mortality reads instead; the
counts of the first diagnoses from each state, ``diag_gen_h`` and ``diag_gen_m``, and of
the graduations, ``waived_grad`` and ``minor_grad``, whose shares the recursions read
instead; and the count at ``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR``, which no formula
reads.  Those are called here too, each cell of a month in every month of the frame and
the month after it, the graduations at every bucket that graduates, 1 to 5, and the
excess hazard at each diagnosed state's tier and bucket.  Every kind, the total ``ALL``
among them, is reached by the reports, every tier and share by the claims and the rates,
and every bucket and lag by the recursions.  A code a cell refuses is not called, since a
raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the validity adjustment, the 갱신형 repricing, the diagnosed lapse
loading and the incidence loading, which the splice grid's References switch on; the
mortality cap, which the capped splice's rows reach; and a power past the largest float,
which the refusals reach.  That is enough to type every cell, because every branch of a
cell returns the one type its other branches return, a count a float in every branch,
``0.0`` or ``False`` outside cover.  What the compiled model computes on those branches is
not traced but tested: the compile tests run it there and compare it with modelx, C4 on the
splice grid, at the contract's longest covers, where the cap binds, on tables that move
every array and on keys written as floats, and the refusal test on the overflows.

The label accessors ``sex()``, ``chassis()``, ``waiver_trigger()`` and ``cv_form()`` each
validate their column, as ``Cancer_KR_S``'s do, so each returns text or raises, whatever
``Data`` holds, and each compiles to ``str``. ``policy_id()`` returns ``str`` of its
column, as ``Cancer_KR_S``'s does, and refuses nothing, so ``spec_sec.py`` declares it
``object``, as a label that refuses nothing compiles. None needs a trace on anything but
text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is the treatment ledger's, whose months count from a diagnosis at month 0
# and not from t_entry(): in the month after the longest frame, a point issued at 15 and
# run to the 100세 계약해당일, 1,021 months, issued 120 months on, the ledger's residual,
# check_treat_ledger_resid, needs a limit of 2,298 in the export, called cold, on the
# composite design and the no-waiver one; treat_cum_pp there 2,296.  The chains that run
# back to t_entry() need less: net_cf and the commissions in the frame's last month 2,092,
# the expenses and the premiums 2,090, the account 2,084, and on the same point restated in
# force at 4, its one cohort read at the chains' foot, 2,084: every cell the last month and
# the month after it read was bisected, at every code and bucket, now and 120 months on,
# with every switch that ships off on (JPLIB-SEC-PLAN.md §4, *Decided at the review of
# M18*).  The reports and checks below, which run in ascending t, need 50 from a
# script's top level (measured at M12).  So the build itself needs 50, and the
# rest is margin for an edit that calls a cell cold.  The limit is four times the first,
# 9,192, rounded up to the thousand, 10,000, which a test holds to this comment.
sys.setrecursionlimit(10_000)

from Cancer_KR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_cancer_roll_fwd()
    p.check_canc_dur_ledger()
    p.check_similar_ledger()
    p.check_treat_ledger()
    p.check_tier_shares()
    p.check_waiting_period()
    p.check_cv_floor()
    p.check_net_cf()
    p.check_hosp_cap()
    p.model_point(), p.policy_id(), p.sex(), p.chassis(), p.waiver_trigger(), p.cv_form()
    p.point_id(), p.pols_if_init(), p.prem_int_rate_used()
    for tier in (projection.GENERAL, projection.MINOR):
        for k in range(1, 7):
            p.excess_hazard(tier, k)
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.BEF_DECR)
        p.pols_if_at(t, projection.BEF_LAPSE)
        p.pols_if_at(t, projection.AFT_DECR)
        p.diag_gen_h(t)
        p.diag_gen_m(t)
        for k in range(1, 6):
            p.waived_grad(t, k)
            p.minor_grad(t, k)
