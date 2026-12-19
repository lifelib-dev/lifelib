# mx2cy's spec for FXWholeLife_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.5).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forwards read and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that: each is held to its derivation by a test.  mx2cy keys a
# size by a cell's parameter names, so every cell taking t alone shares one.  The contract
# is three References of Projection's and one of Data's.  Projection.proj_len refuses an
# issue age below issue_age_min_single, 0, the youngest either shape issues at, the LEVEL
# shape's issue_age_min_level being 6, and a mortality table whose terminal age for the
# point's sex, the age the frame ends at, passes omega_age_max, 113, the shipped table's
# female terminal age; and Data refuses a point issued more than future_horizon_mth, 120
# months, after the valuation date.  So no frame runs past the end of age omega_age_max,
# and the longest cover from issue is 12 * (omega_age_max + 1 - issue_age_min_single) =
# 1,368 months, 114 years, a SINGLE point issued at 0 whose sex's terminal age is 113.  No
# point a report projects outruns these sizes; a change to one of the four References needs
# them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,368
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,488 months,
# t = 0 .. 1,487, and 1,488 in the month after it, which the surrender value and the count
# read from the frame's last month; and C4's full sweep evaluates every cell of t at that
# month too, where two residuals read the month after it: check_pols_roll_fwd_resid(1488)
# the count carried into 1,489, pols_if_at(1489, BEF_NB), and check_av_roll_fwd_resid(1488)
# the fund there, av_pp(1489): 1,490, which is
# 12 * (omega_age_max + 1 - issue_age_min_single) + future_horizon_mth + 2.  A longer
# future_horizon_mth needs t raised to 12 * (omega_age_max + 1 - issue_age_min_single) + the
# horizon + 2.
# timing, beside t in pols_if_at and av_pp_at: BEF_NB = 0 to AFT_DECR = 3, the count's, and
# BEF_PREM = 4 to AFT_INT = 8, the fund's, one family of codes, 9.  So the codes 4 to 8 are
# timings pols_if_at refuses, and 0 to 3 timings av_pp_at refuses, in either engine.
# kind, beside t in claims: DEATH = 0 to ALL = 2, the codes, 3, widened to 9, since the
# 2-D caches of t share one inner width, the widest, here the timings' 9: Cython's unpickle
# code converts the 2-D caches of one outer size with one function, and two widths are
# refused by gcc 14 and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record
# -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the kinds 3 to 8, inside the width, are
# codes claims refuses, in either engine.
#
# The ages, the policy years, the charge items, the remaining premium-paying years and the
# FX paths' months have no size here: no cell takes one.  They are Data's arrays and
# vectors, read at the attained age, the policy year, the shape's row, min(years, 4) and the
# month by coi_rate, lapse_rate_base, the charge cells, low_cv_rate and fx_rate, each a cell
# of t.  The mortality, lapse and charge arrays are as wide as their tables, every key from
# the first to the last held.  The paths are held to Data.read_last_mth, which is the last
# t, 1,489, 12 * (omega_age_max + 1 - issue_age_min_single) + future_horizon_mth + 1: no
# frame reads a path past it, and fx_rate reads every later month at it.  Data reads no
# Reference of Projection's, so it holds the number, which a test holds to this
# derivation; a change to the contract needs it derived again with t.
# charge_param, S's cell of an item named by text, is an engine cell that no compiled cell
# calls, with a Python dict for a cache.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1490, ("t", "timing"): (1490, 9), ("t", "kind"): (1490, 9)}}}}
