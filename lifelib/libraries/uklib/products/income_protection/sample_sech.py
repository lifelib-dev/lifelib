"""mx2cy's sample run for IP_UK_SECH: the model run on its committed policies.

For every policy of the committed table it computes the three reports and the three checks, then calls the cells only a
reader asks for (``model_point`` and the label accessors ``escalation``, ``premium_basis``, ``recovery_basis``,
``sex`` and ``status``), ``occ_class`` and ``deferred_weeks``, the present value and the annuity factor, and, in every
month of the frame and the month after it, ``pols_if_at`` at every timing, ``claims`` at every kind, ``disc_factor``
and ``pols_sick_dur`` at every claim duration of the vector, 0 to ``max_dur()``, so that every cell is typed from the
values it computes.  It is the released ``sample_sec.py`` keyed by ``point_id``.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The released
# model's sample_sec.py sets 6,000 for its export; this one keeps that limit.
sys.setrecursionlimit(6_000)

from IP_UK_SECH_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
timings = (projection.BEF_NB, projection.BEF_DECR, projection.AFT_DECR)
kinds = (projection.BENEFIT, projection.DEATH, projection.LAPSE, projection.ALL)
for key in mx_model.Data.model_point_table().index:
    p = projection[int(key)]
    p.result_cf()
    p.result_states()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_states()
    p.check_benefit_max()
    p.model_point(), p.occ_class(), p.deferred_weeks()
    p.escalation(), p.premium_basis(), p.recovery_basis(), p.sex(), p.status()
    p.pv_benefits(), p.annuity_dis()
    for t in range(p.proj_len() + 1):
        for code in timings:
            p.pols_if_at(t, code)
        for code in kinds:
            p.claims(t, code)
        p.disc_factor(t)
        for z in range(p.max_dur() + 1):
            p.pols_sick_dur(t, z)
