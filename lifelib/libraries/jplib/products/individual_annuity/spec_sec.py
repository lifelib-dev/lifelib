# mx2cy's spec for Annuity_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.9).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forwards read and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that but where a 2-D cache shares its outer size, below: each is
# held to its derivation by a test.  mx2cy keys a size by a cell's parameter names, so
# every cell taking t alone shares one, and each other parameter, the anniversary s, the
# elapsed policy month u, the instalments given up j and the mortality table, names a
# range of its own.  The contract is three References of Projection's and one of Data's.
# Projection.proj_len refuses an issue age below issue_age_min, 20, a start below
# annuity_start_age_min, 50, and a payout table whose terminal age for the point's sex
# passes omega_age_max, 126, the shipped table's female terminal age; Data refuses a
# certain period or a guarantee past that terminal age, and a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  The life form covers to the
# first month of the terminal age, so the longest cover from issue is
# 12 * (omega_age_max - issue_age_min) + 1 = 1,273 months, a female issued at 20 on the
# life form, over omega_age_max - issue_age_min + 1 = 107 policy years, where a certain
# form's is at most 12 * (omega_age_max - issue_age_min) = 1,272.  No point a report
# projects outruns these sizes; a change to one of the four References needs them
# recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,273
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,393 months,
# t = 0 .. 1,392, and 1,393 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1393), reads the count carried into 1,394,
# pols_if_at(1394, BEF_NB): 1,395, which is 12 * (omega_age_max - issue_age_min) + 1 +
# future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to
# 12 * (omega_age_max - issue_age_min) + 1 + the horizon + 2.
# timing, beside t in pols_if_at and beside s in av_pp_at: BEF_NB = 0 to AFT_DECR = 3, the
# count's, and BEF_PREM = 4 to AFT_INT = 6, the fund's, one family of codes, 7.  So the
# codes 4 to 6 are timings pols_if_at refuses, and 0 to 3 timings av_pp_at refuses, in
# either engine.
# kind, beside t in claims: ANNUITY = 0 to COMMUTATION = 3 and ALL = 4, the codes, 5,
# widened to 7, since the two 2-D caches of t share one inner width, the wider, here the
# timings' 7: Cython's unpickle code converts the 2-D caches of one outer size with one
# function, and two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the
# kinds 5 and 6, inside the width, are codes claims refuses, in either engine.
# s, an anniversary from issue, in the fund's recursion, the values of a policy year, the
# modules' balances and the fund's check: 0 .. proj_years(), 107 at the longest cover,
# where the fund is read at the end of the last policy year of cover: 108, which is
# omega_age_max - issue_age_min + 2, and does not grow with the horizon.
# (s, timing), the fund within its year, av_pp_at: s as above by the timings' 7, 108 by 7,
# an outer size no other 2-D cache has.
# u, an elapsed policy month, alone in av_at_m, db_at_m, db_net_at_m, surr_charge_at_m,
# cv_at_m and cv_net_at_m: read at the end of a month of cover, duration_mth(t) + 1, to
# end_mth(), 1,273 at the longest cover, the frame from issue: 1,274, which is
# 12 * (omega_age_max - issue_age_min) + 2, and does not grow with the horizon.
# j, the instalments a commutation gives up, alone in commute_factor: the certain period
# or the guarantee, which Data holds to the payout table's terminal age from the start,
# at most omega_age_max - annuity_start_age_min = 76: 77, which is
# omega_age_max - annuity_start_age_min + 1.
# table, alone in omega_age: DEATH_COVER_2018 = 0 and ANNUITY_PAYOUT_2007 = 1, the codes, 2.
# (table, x), the table rate and the graduated rate at an attained age, in mort_rate_at_age
# and mort_rate_graduated: the two tables by every age a cover reads, from the issue age
# to the terminal age, where the rate is 1, at most omega_age_max: 2 by 127, which is 2 by
# omega_age_max + 1.
# (table, k), the payout law's three coefficients, A, B and c, in makeham_coeff: k 0 to 2,
# 3, widened to 127, since the two 2-D caches of table share one inner width, the wider,
# the ages' 127.  So k from 3 to 126, inside the width, is a coefficient makeham_coeff
# refuses, in either engine.  Each 2-D cache's outer size, 1,395, 108 and 2, is one
# cache's but t's and table's, which share the inner widths above.
#
# The ages of Data's arrays have no size here: the mortality table, its terminal ages and
# the graduation's anchors are read by the table's row and the age less its first, or the
# anchor's place, inside mort_rate_at_age and mort_rate_graduated, each array as wide as
# the widest row its file holds.  The lapse table's steps are read by a loop over their
# count, and the commutation factors by j, inside commute_factor.  pricing_basis,
# expense_basis, mort_anchor_ages and lapse_rate_mean, S's cells of a text parameter, are
# engine cells that no compiled cell calls, each with a Python dict for a cache.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1395, ("t", "timing"): (1395, 7), ("t", "kind"): (1395, 7), "s": 108,
    ("s", "timing"): (108, 7), "u": 1274, "j": 77, "table": 2, ("table", "x"): (2, 127),
    ("table", "k"): (2, 127)}}}}
