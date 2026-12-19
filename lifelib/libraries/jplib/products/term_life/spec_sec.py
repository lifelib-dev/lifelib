# mx2cy's spec for Term_JP_SEC: the length of each C-array cache in Projection, by the cells'
# parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.1).  A compiled
# cache raises IndexError for an argument outside [0, size), so each size covers the
# largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by
# a cell's parameter names, so every cell taking t alone shares one, and the four cells of
# a term index share k's.  The contract is four References and two of Data's.
# Projection.proj_len refuses an issue age below issue_age_min, 20, a 年満了 term below
# term_y_min, 10 years, and a 年満了 ceiling above renew_ceiling_max, attained age 80;
# Data refuses a 歳満了 expiry other than 60, 65, 70 or 80, its menu, whose latest is
# renew_ceiling_max's 80, and a point issued more than future_horizon_mth, 120 months,
# after the valuation date.  So the longest cover from issue is 12 * (renew_ceiling_max -
# issue_age_min) = 720 months, 60 years, on either shape, and no point a report projects
# outruns these sizes; a change to one of the four References, to the menu or to the
# horizon needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 720 months,
# issued future_horizon_mth, 120 months, after the valuation date: 840 months, t = 0 ..
# 839, and 840 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(840), reads the count carried into 841,
# pols_if_at(841, BEF_NB): 842, which is 12 * (renew_ceiling_max - issue_age_min) +
# future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to
# 12 * (renew_ceiling_max - issue_age_min) + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 4, the codes, 5.
# kind, beside t in claims: DEATH = 0 to ALL = 3, the codes, 4, widened to 5, since the two
# 2-D caches of t share one inner width, the wider, here the timings' 5: Cython's unpickle
# code converts the 2-D caches of one outer size with one function, and two widths are
# refused by gcc 14 and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record
# -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the kind 4, inside the width, is a code
# claims refuses, in either engine.
# k, a term index, alone in term_start_age, term_len, premium_mth_pp_k and prem_rate_m_k:
# 1 .. 6, a term of term_y_min, 10 years, starting every 10 years of the 60, the sixth at
# 70 to 80 on a 年満了 point issued at 20, and a 歳満了 point's one term 1: 7, which is
# ceil((renew_ceiling_max - issue_age_min) / term_y_min) + 1.  The decline reads the next
# term's premium only where the cover renews, so the term after the last is never read.
# lag, a vintage of the 復活 pool, alone in its two columns, lapse_pool_init and
# lapse_pool_frac_init: 1 .. min(reinstate_window_m(), duration_mth_init()), below the
# months in force, so below the months of cover at any window: 1 .. 719, 720, which is
# 12 * (renew_ceiling_max - issue_age_min).
# x, an attained age, alone in mort_rate_at_age: the ages of cover, issue_age_min, 20, to
# the ceiling's 79, and with the age-basis shift the next age, 80: 81, which is
# renew_ceiling_max + 1.  The anchor cell's ages, the premium table's, read the mortality
# table in mort_table_mean_anchor, not through this cache.
# (x, m), a term's start age and its length in years, in mort_table_mean: a term starts at
# 20 to 79 and runs 1 to 60 years, the 歳満了 point from 20 to 80 the longest: 80 by 61,
# which is renew_ceiling_max by renew_ceiling_max - issue_age_min + 1.  Its outer size, 80,
# is no other 2-D cache's, so its inner width is its own (UKLIB-SEC-PLAN.md 6.3, Record --
# M8: caches of one outer size share one inner width).
{"spaces": {"Projection": {"cells_param_size": {
    "t": 842, ("t", "timing"): (842, 5), ("t", "kind"): (842, 5), "k": 7, "lag": 720,
    "x": 81, ("x", "m"): (80, 61)}}}}
