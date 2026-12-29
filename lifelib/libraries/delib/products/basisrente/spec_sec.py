# mx2cy's spec for Basis_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# three References: Projection.proj_len refuses a point whose entry_age is below
# entry_age_min, 18, and a mortality table that runs past omega_age_max, 121; and Data
# refuses a point issued more than future_horizon_mth, 120 months, after the valuation date.
# So no point a report projects outruns these sizes, and a change to any of the three needs
# them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is an age of 18 issued 120 months on
# and projected through age 121, 104 policy years: 12 * 104 + 120 = 1368 months, t = 0 ..
# 1367, and 1368 in the month after: 1369, and one of headroom, 1370.  A longer
# future_horizon_mth needs 12 * 104 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0, BEF_DECR = 1, AFT_DEATH = 2, AFT_FREEZE = 3;
# and kind, beside t in claims: DEATH = 0, ANNUITY = 1, SURVIVOR = 2, ALL = 3.  The codes
# and no more, so a code that is none of them raises IndexError: (1370, 4) both.
# y, completed policy years: 0 .. 103 through age 121, and 104 after it, whose first month
# ends the last year's sums: 105, and one of headroom, 106.
# timing, beside y in the accounts: BEF_PREM = 0, AFT_PREM = 1, AFT_INT = 2: (106, 3).
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1370, ("t", "timing"): (1370, 4), ("t", "kind"): (1370, 4),
    "y": 106, ("y", "timing"): (106, 3)}}}}
