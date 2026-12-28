# mx2cy's spec for FRV_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forwards read and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# three References: Projection.proj_len refuses a point whose entry_age is below
# entry_age_min, 18, and one whose annuity_age is above annuity_age_max, 85; and Data
# refuses a point issued more than future_horizon_mth, 120 months, after the valuation
# date.  So no point a report projects outruns these sizes, and a change to any of the
# three needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is a policy of 67 years, from 18 to
# 85, issued 120 months on: 12 * 67 + 120 = 924 months, t = 0 .. 923, and 924 in the month
# after: 925, and one of headroom, 926.  A longer future_horizon_mth needs 12 * 67 + the
# horizon + 2.
# timing, beside t in pols_if_at, av_pp_at and av_at: BEF_NB = 0, BEF_DECR = 1,
# AFT_DEATH = 2 and AFT_DECR = 3 of the count, BEF_CHARGE = 4, AFT_CHARGE = 5 and AFT_WD = 6
# of the fund, one set of codes so that a count's is none of the fund's: 7.  kind, beside t
# in claims: DEATH = 0, LAPSE = 1, MATURITY = 2, ALL = 3, a cache of the same outer length,
# which gcc's type names need of one inner length: (926, 7) both.
# x, of the two cells that read the mortality table: an attained age in cover, at most 84,
# the year before annuity_age_max: 85, and one of headroom, 86.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 926, ("t", "timing"): (926, 7), ("t", "kind"): (926, 7), "x": 86}}}}
