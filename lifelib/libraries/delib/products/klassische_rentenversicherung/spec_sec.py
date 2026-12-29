# mx2cy's spec for RV_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# three References: Projection.proj_len refuses a point whose issue_age is below
# issue_age_min, 18, and a terminal age above omega_age_max, 121; and Data refuses a point
# issued more than future_horizon_mth, 120 months, after the valuation date.  So no point a
# report projects outruns these sizes, and a change to any of the three needs them
# recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is an age of 18 issued 120 months
# on and projected to 121: 12 * 103 + 120 = 1356 months, t = 0 .. 1355, and 1356 in the
# month after: 1357, and one of headroom, 1358.  A longer future_horizon_mth needs
# 12 * 103 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0, BEF_DECR = 1, BEF_LAPSE = 2, AFT_DECR = 3;
# and kind, beside t in claims: DEATH = 0, LAPSE = 1, COMMUTATION = 2, ALL = 3.  The codes
# and no more, so a code that is none of them raises IndexError: (1358, 4) both.
# k, policy years from issue: 0 .. 102 to the terminal age, and 103 after it, where the
# last year's roll-forward reads the accounts: 104, and one of headroom, 105.
# timing, beside k in the accounts: BEF_PREM = 0, AFT_PREM = 1, AFT_INT = 2: (105, 3).
# x, an attained age, of mort_rate_at_age and improve_rate: at most 120, the year before
# omega_age_max: 121, and one of headroom, 122.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1358, ("t", "timing"): (1358, 4), ("t", "kind"): (1358, 4),
    "k": 105, ("k", "timing"): (105, 3), "x": 122}}}}
