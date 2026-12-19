# mx2cy's spec for Medical_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.6).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forward reads and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that: each is held to its derivation by a test.  mx2cy keys a
# size by a cell's parameter names, so every cell taking t alone shares one.  The contract
# is two References of Projection's and one of Data's.  Projection.proj_len refuses an
# issue age below issue_age_min, 20, a terminal age of the mortality table above
# omega_age_max, 118, and a teiki_expiry_age above omega_age_max + 1, 119; and Data refuses
# a point issued more than future_horizon_mth, 120 months, after the valuation date.  So
# no frame on either chassis runs past age omega_age_max + 1: a shushin frame ends at its
# sex's terminal age plus one and a teiki frame at its final expiry, and the longest cover
# from issue is 12 * (omega_age_max + 1 - issue_age_min) = 1,188 months, 99 years, the
# female shushin point issued at 20 and a teiki point issued at 20 renewing to 119 alike.
# No point a report projects outruns these sizes; a change to one of the three References
# needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,188
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,308 months,
# t = 0 .. 1,307, and 1,308 in the month after it, which the count's look-ahead from the
# frame's last month reads; and C4's full sweep evaluates every cell of t at that month
# too, where four residuals read the month after it: check_pols_roll_fwd_resid(1308) the
# count carried into 1,309, pols_if_at(1309, BEF_NB), and check_adv_ledger_resid,
# check_lump_ledger_resid and check_waiver_roll_fwd_resid(1308) the ledgers there,
# adv_paid, lump_count and waived at 1,309: 1,310, which is
# 12 * (omega_age_max + 1 - issue_age_min) + future_horizon_mth + 2.  A longer
# future_horizon_mth needs t raised to 12 * (omega_age_max + 1 - issue_age_min) + the
# horizon + 2.
# kind, beside t in claims: HOSP = 0 to ALL = 5, the codes, 6.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4, widened to 6,
# since the two 2-D caches of t share one inner width, the wider, here the kinds' 6:
# Cython's unpickle code converts the 2-D caches of one outer size with one function, and
# two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the
# timings 4 and 5, inside the width, are codes pols_if_at refuses, in either engine.
# x, an attained age, alone in mort_rate_at_age: the ages of cover, issue_age_min, 20, to
# omega_age_max, 118, the terminal age's twelve months on a shushin point and the year
# before a teiki expiry at omega_age_max + 1, and with the age-basis offset, at most 1,
# the next age, 119: 120, which is omega_age_max + 2.  An age past a sex's own terminal
# age is read at it, below the cache's end.
#
# The bands and the stays have no size here: no cell takes a band or a stay.  The
# incidence and length-of-stay tables are Data's vectors and arrays, scanned by
# inc_band_index and los_band_index and read stay by stay to each band's count, whose
# extents are the tables' own.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1310, ("t", "timing"): (1310, 6), ("t", "kind"): (1310, 6), "x": 120}}}}
