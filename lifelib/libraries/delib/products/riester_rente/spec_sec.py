# mx2cy's spec for Riester_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0.  mx2cy keys a size by a cell's parameter
# names, so every cell taking t alone shares one.  The contract is three References:
# Projection.proj_len refuses a point issued below the age of issue_age_min, 16, and
# projects every other to omega_age, 110, the end of the mortality table, inside which it
# has the Rentenbeginn and the Rentengarantiezeit lie; and Data refuses a point issued more
# than future_horizon_mth, 120 months, after the valuation date.  So no point a report
# projects outruns these sizes, and a change to any of the three needs them recomputed here
# and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is a policy of 95 years, from 16 to
# the end of the year at 110, issued 120 months on: 12 * 95 + 120 = 1260 months,
# t = 0 .. 1259; and 1260 in the month after, whose own roll-forward reads the count in
# month 1261: 1262.  A longer future_horizon_mth needs 12 * 95 + the horizon + 2.
# kind, beside t in claims: DEATH = 0, LAPSE = 1, TRANSFER = 2, LUMPSUM = 3,
# COMMUTATION = 4, ANNUITY = 5, ALL = 6; and timing, beside t in pols_if_at: BEF_NB = 0,
# BEF_DECR = 1, AFT_DECR = 2, in a cache of the same seven, because two caches of one length
# must share a width: (1262, 7) both.
# y, completed policy years: 0 .. 94 in the frame, 95 the year after it, and 96 where the
# account of that year is read after its interest: 97.
# timing, beside y in the accounts: BEF_PREM = 0, AFT_PREM = 1, AFT_INT = 2: (97, 3).
# x, of the two mortality tables: an attained age, at most omega_age: 111.
# j, beside x in the annuitants' table: whole years after the valuation date.  The last
# month of the longest frame lies 1259 // 12 = 104 years after it, and so does the last age
# of an annuity factor struck in it: 105.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1262, ("t", "timing"): (1262, 7), ("t", "kind"): (1262, 7),
    "y": 97, ("y", "timing"): (97, 3),
    "x": 111, ("x", "j"): (111, 105)}}}}
