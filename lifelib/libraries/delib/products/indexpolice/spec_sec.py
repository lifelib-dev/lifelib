# mx2cy's spec for Index_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# two References: Projection.proj_len refuses a point whose Aufschubdauer is above
# proj_len_y_max, 40 years; and Data refuses a point issued more than future_horizon_mth,
# 120 months, after the valuation date.  So no point a report projects outruns these
# sizes, and a change to either needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is a policy of 40 years issued 120
# months on: 12 * 40 + 120 = 600 months, t = 0 .. 599, and 600 in the month after: 601,
# and one of headroom, 602.  A longer future_horizon_mth needs 12 * 40 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0, BEF_DECR = 1, AFT_DEATH = 2, AFT_LAPSE = 3;
# and kind, beside t in claims: DEATH = 0, LAPSE = 1, MATURITY = 2, ALL = 3.  The codes and
# no more, so a code that is none of them raises IndexError: (602, 4) both.
# k, the 0-based policy year: 0 .. 39 before Rentenbeginn, and 40 at it, where the account
# and the guaranteed capital the benefit is struck on are read: 41, and one of headroom,
# 42.
# m, beside k in index_return and index_return_capped: the month of the Indexjahr, 1 .. 12:
# 13.  timing, beside k in the accounts: BEF_PREM = 0 to AFT_CREDIT = 4, which would need
# 5; gcc names a cache by its outer size, so the two take one inner size: (42, 13) both.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 602, ("t", "timing"): (602, 4), ("t", "kind"): (602, 4),
    "k": 42, ("k", "timing"): (42, 13), ("k", "m"): (42, 13)}}}}
