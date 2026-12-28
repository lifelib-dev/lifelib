# mx2cy's spec for Pflege_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# four References: Projection.proj_len refuses a point issued on a life below
# age_at_entry_min, 18, or in force on one that has not reached it, a basis whose terminal
# age is above omega_age_max, 110, and a Karenzzeit above karenz_months_max, 12 months; and
# Data refuses a point issued more than future_horizon_mth, 120 months, after the valuation
# date.  So no point a report projects outruns these sizes, and a change to any of the four
# needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest cover is 12 * (110 - 18) = 1,104 months,
# and the longest frame is that cover issued 120 months on: 1,224 months, t = 0 .. 1223, and
# 1224 in the month after: 1,225, and one of headroom, 1226.  A longer future_horizon_mth
# needs 12 * (110 - 18) + the horizon + 2.
# s, a policy month.  The first-order pricing run asks for 0 .. 1103, and the instalments of
# a policy in force count from its issue, which an older tariff may have made at birth: 0 ..
# 12 * 110 - 1 = 1319, the month after, and one of headroom, 1322.
# y, completed policy years: 0 .. 109 there, the year after, and one of headroom, 112.
# x, an attained age in cover, at most 109, the year before the terminal age: 110, and one
# of headroom, 111.  sex_code, beside x: M = 0 and F = 1.
# g, a Pflegegrad, 1 .. 5: 6.
# z, a month of the Karenzzeit, 1 .. 12: 13.
# timing, beside t in pols_if_at: BEF_NB = 0, BEF_DECR = 1, AFT_DECR = 2; and kind, beside t
# in claims: ANNUITY = 0, LAPSE = 1, DEATH = 2, ALL = 3.  Two 2-D caches of one outer size
# share one inner width, so both are 6 wide, as (t, g) is; a code past the last is refused
# by its cell as in modelx, and one from 6 raises IndexError.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1226, ("t", "g"): (1226, 6), ("t", "timing"): (1226, 6), ("t", "kind"): (1226, 6),
    ("t", "g", "z"): (1226, 6, 13),
    "s": 1322, ("s", "g"): (1322, 6), ("s", "g", "z"): (1322, 6, 13),
    "y": 112, ("y", "g"): (112, 6), ("x", "g"): (111, 6), ("sex_code", "x"): (2, 111),
    "g": 6, ("g", "z"): (6, 13)}}}}
