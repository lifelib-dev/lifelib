# mx2cy's spec for RLV_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# three References: Projection.proj_len refuses a point whose policy_term is above
# policy_term_max, 40 years, and one whose cover ends above attained age end_age_max, 75,
# on either life; and Data refuses a point issued more than future_horizon_mth, 120 months,
# after the valuation date.  So no point a report projects outruns these sizes, and a
# change to any of the three needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is a policy of 40 years issued 120
# months on: 12 * 40 + 120 = 600 months, t = 0 .. 599, and 600 in the month after: 601,
# and one of headroom, 602.  A longer future_horizon_mth needs 12 * 40 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0, BEF_DECR = 1, BEF_LAPSE = 2, AFT_DECR = 3;
# and kind, beside t in claims: DEATH = 0, LAPSE = 1, MATURITY = 2, ALL = 3.  The codes and
# no more, so a code that is none of them raises IndexError: (602, 4) both.
# y, completed policy years: 0 .. 39 in cover, and 40 at expiry, where the reserve is read
# and the last death benefit is discounted: 41, and one of headroom, 42.
# timing, beside y in the reserves: BEF_PREM = 0 and AFT_PREM = 1: (42, 2).
# sex_code, smoker_code and x, of mort_rate_at_age: M = 0 and F = 1; N = 0 and R = 1; and
# an attained age in cover, at most 74, the year before end_age_max: 75, and one of
# headroom, 76.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 602, ("t", "timing"): (602, 4), ("t", "kind"): (602, 4),
    "y": 42, ("y", "timing"): (42, 2),
    ("sex_code", "smoker_code", "x"): (2, 2, 76)}}}}
