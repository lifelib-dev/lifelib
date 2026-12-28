# mx2cy's spec for KLV_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# three References: Projection.proj_len refuses a point whose policy_term is above
# policy_term_max, 40 years, and one whose issue_age is above issue_age_max, 60; and Data
# refuses a point issued more than future_horizon_mth, 120 months, after the valuation
# date.  So no point a report projects outruns these sizes, and a change to any of the
# three needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is a policy of 40 years issued 120
# months on: 12 * 40 + 120 = 600 months, t = 0 .. 599, and 600 in the month after: 601,
# and one of headroom, 602.  A longer future_horizon_mth needs 12 * 40 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0, BEF_DECR = 1, AFT_MORT = 2, AFT_LAPSE = 3;
# and kind, beside t in claims: DEATH = 0, MATURITY = 1, LAPSE = 2, ALL = 3.  The codes and
# no more, so a code that is none of them raises IndexError: (602, 4) both.
# k, completed policy years: 0 .. 39 in cover, and 40 at the Ablauf, where the reserve is
# the maturity payment and the last death benefit is discounted: 41, and one of headroom,
# 42.
# timing, beside k: res_pp_at's BEF_PREM = 0, AFT_PREM = 1 and AFT_INT = 3, av_sur_pp_at's
# and av_sur_at's BEF_INT = 2, AFT_INT = 3 and AFT_CREDIT = 4: (42, 5), one size for the
# three, which share the parameter names.
# x, an attained age, of mort_rate_at_age: at most 99, the last policy year of 40 begun at
# 60: 100, and one of headroom, 101; and sex_code beside it in mort_rate_1st, M = 0 and
# F = 1: (2, 101).
{"spaces": {"Projection": {"cells_param_size": {
    "t": 602, ("t", "timing"): (602, 4), ("t", "kind"): (602, 4),
    "k": 42, ("k", "timing"): (42, 5),
    "x": 101, ("sex_code", "x"): (2, 101)}}}}
