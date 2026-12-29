# mx2cy's spec for BU_DE_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (DELIB-SEC-PLAN.md §4).  A compiled cache raises IndexError for an
# argument outside [0, size), so each size covers the largest argument any cell is called
# with on a point the contract allows, in its frame and in the month after it,
# t = proj_len(), which the roll-forward reads and C4's full sweep evaluates every monthly
# cell at; plus one because the index starts at 0; and one of headroom.  mx2cy keys a size
# by a cell's parameter names, so every cell taking t alone shares one.  The contract is
# three References: Projection.proj_len refuses a point entered below entry_age_min, 15, or
# covered past cover_end_age_max, 67; and Data refuses a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  So no point a report projects
# outruns these sizes, and a change to any of the three needs them recomputed here and the
# model rebuilt.
#
# t, months from the valuation date.  The longest cover is 12 * (67 - 15) = 624 months, and
# the longest frame is that cover issued 120 months on: 744 months, t = 0 .. 743, and 744
# in the month after: 745, and one of headroom, 746.  A longer future_horizon_mth needs
# 12 * (67 - 15) + the horizon + 2.
# s, a policy month of the first-order pricing run, and onset, the policy month at whose
# end a claim began: 0 .. 623, the month after, and one of headroom, 626.
# z, a claim duration, of recov_rate and claim_year: result_states lays the rates out along
# the frame, recov_rate(t + 1), so z is sized as t is, 746.
# x, an attained age: 14, the year before the first an anniversary can fall in, to 66: 67,
# and one of headroom, 68.
# cy, a claim year, 1 .. 11, the last the ultimate: 12.
# k, a month of the § 174 run-off, 1 to runoff_months, which proj_len holds to 11: 12.
# timing, beside t in pols_if_at: BEF_NB = 0, BEF_DECR = 1, AFT_DECR = 2; and kind, beside t
# in claims: BU_RENTE = 0, REINTEGRATION = 1, LAPSE = 2, ALL = 3.  Two 2-D caches of one
# outer size share one inner width, so both are 12 wide, as (t, k) is; a code past the
# last is refused by its cell as in modelx, and one from 12 raises IndexError.
# part, beside a month and a claim year: UNPAID = 0, PAID = 1, ALL = 3: 4.
#
# The claims are held by onset and claim year and summed by month and claim year, so their
# caches grow with the term.  By month and claim duration, as BU_DE_S lists them, they would
# grow with its square: 746 by 626, 3.7 MB, for the lives of one point and as much for their
# BU-Renten, and both again in the pricing run.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 746, ("t", "timing"): (746, 12), ("t", "kind"): (746, 12), ("t", "k"): (746, 12),
    ("t", "cy", "part"): (746, 12, 4),
    "s": 626, ("s", "k"): (626, 12), ("s", "cy", "part"): (626, 12, 4),
    ("onset", "cy"): (626, 12),
    "z": 746, "x": 68, ("x", "cy"): (68, 12), "cy": 12}}}}
