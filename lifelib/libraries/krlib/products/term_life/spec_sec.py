# mx2cy's spec for Term_KR_SEC: the length of each C-array cache in Projection, by the cells'
# parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.1, *C*).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by a
# cell's parameter names, so every cell taking t alone shares one, and the six cells of a
# renewal index share k's.  The contract is three References and two of Data's.
# Projection.proj_len refuses an issue age outside issue_age_min, 19, to issue_age_max, 65,
# and a 갱신형 ceiling above renew_ceiling_max, 보험나이 80; Data refuses a 년만기 term other
# than 10, 20 or 30 years, a 세만기 expiry other than 60, 65, 70, 80 or 90, its menu, whose
# latest is 90, a 갱신형 cycle other than 10 years, and a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  So the longest cover from
# issue is 12 * (90 - issue_age_min) = 852 months, 71 years, a 세만기 90 point from 19; the
# 갱신형 from 19 to its ceiling runs 61 years, and the longest 년만기 term 30.  No point a
# report projects outruns these sizes; a change to one of the three References, to the
# menus or to the horizon needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 852 months,
# issued future_horizon_mth, 120 months, after the valuation date: 972 months, t = 0 ..
# 971, and 972 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(972), reads the count carried into 973,
# pols_if_at(973, BEF_NB): 974, which is 12 * (90 - issue_age_min) + future_horizon_mth +
# 2.  A longer future_horizon_mth needs t raised to 12 * (90 - issue_age_min) + the
# horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 4, the codes, 5, widened to 6.
# kind, beside t in claims: DEATH = 0 to LAPSE = 4 and ALL = 5, the codes, 6.  The two
# 2-D caches of t share one inner width, the wider, here the kinds' 6: Cython's unpickle
# code converts the 2-D caches of one outer size with one function, and two widths are
# refused by gcc 14 and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record
# -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the timing 5, inside the width, is a
# code pols_if_at refuses, in either engine.
# k, a renewal index, alone in term_start_age, term_len, term_pay_years, pay_factor,
# prem_rate_mth_k and premium_mth_pp_k: 1 .. 7, a cycle of 10 years starting every 10
# years of the 61 from issue_age_min, 19, to renew_ceiling_max, 80, the seventh from 79 to
# 80, one year long, on a 갱신형 point, and a 비갱신형 point's one term 1: 8, which is
# ceil((renew_ceiling_max - issue_age_min) / 10) + 1.  The decline reads the next cycle's
# premium only where the cover renews, so the cycle after the last is never read.
# lag, a vintage of the 부활 pool, alone in lapse_pool_init: 1 .. min(reinstate_window,
# duration_mth_init()), below the months in force, so below the months of cover at any
# window, reinstate_window having no bound of the contract: 1 .. 851, 852, which is
# 12 * (90 - issue_age_min).
# x, an attained age, in mort_rate_at_age and acc_mort_rate_at_age: the ages of cover,
# issue_age_min, 19, to the oldest a frame reaches, 94, a 30-year 년만기 term from
# issue_age_max, 65, the menu's longest term from the oldest issue age (KRLIB-SEC-PLAN.md
# 6.1, *Decided* 7); the 세만기 90 point ends at 89 and the 갱신형 at 79: 95, which is
# issue_age_max + 30.  The anchor cell's ages, the premium table's, read the mortality table
# in mort_table_mean_anchor, not through this cache.
# (x, m), a cycle's start age and its length in years, in mort_table_mean: a cycle starts
# at 19 to 79, a 갱신형 cycle below renew_ceiling_max and a 비갱신형 term at its issue age,
# and runs 1 to 71 years, the 갱신형's last cycle from 79 the shortest and the 세만기 90
# point from 19 the longest: 80 by 72, which is renew_ceiling_max by 90 - issue_age_min +
# 1.  Its outer size, 80, is no other 2-D cache's, so its inner width is its own
# (UKLIB-SEC-PLAN.md 6.3, Record -- M8: caches of one outer size share one inner width).
{"spaces": {"Projection": {"cells_param_size": {
    "t": 974, ("t", "timing"): (974, 6), ("t", "kind"): (974, 6), "k": 8, "lag": 852,
    "x": 95, ("x", "m"): (80, 72)}}}}
