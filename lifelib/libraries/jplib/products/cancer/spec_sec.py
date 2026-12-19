# mx2cy's spec for Cancer_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.7).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forwards read and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that: each is held to its derivation by a test.  mx2cy keys a
# size by a cell's parameter names, so every cell taking t alone shares one.  The contract
# is three References of Projection's and one of Data's.  Projection.proj_len refuses an
# issue age below issue_age_min, 20, a terminal age above omega_age_max, 118, and a
# cycle longer than cycle_months_max, 24 months; and Data refuses a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  So no frame runs past age
# omega_age_max + 1, the terminal age's end, and the longest cover from issue is
# 12 * (omega_age_max + 1 - issue_age_min) = 1,188 months, 99 years, a female point issued
# at 20 and covered to her terminal age, on either chassis and design.  No point a report
# projects outruns these sizes; a change to one of the four References needs them
# recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,188
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,308 months,
# t = 0 .. 1,307, and 1,308 in the month after it, which the count's look-ahead from the
# frame's last month reads; and C4's full sweep evaluates every cell of t at that month
# too, where two residuals read the month after it: check_pols_roll_fwd_resid(1308) the
# count carried into 1,309, pols_if_at(1309, BEF_NB), and
# check_cancer_roll_fwd_resid(1308) the diagnosed count there, pols_cancer(1309): 1,310,
# which is 12 * (omega_age_max + 1 - issue_age_min) + future_horizon_mth + 2.  A longer
# future_horizon_mth needs t raised to 12 * (omega_age_max + 1 - issue_age_min) + the
# horizon + 2.
# kind, beside t in claims: DIAG = 0 to LAPSE = 8 and ALL = 9, the codes, 10.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4, widened to 10,
# since the two 2-D caches of t share one inner width, the wider, here the kinds' 10:
# Cython's unpickle code converts the 2-D caches of one outer size with one function, and
# two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the
# timings 4 to 9, inside the width, are codes pols_if_at refuses, in either engine.
# x, an attained age, alone in inc_band_at_age: the ages of cover, issue_age_min, 20, to
# omega_age_max, 118, the terminal age's twelve months: 119, which is omega_age_max + 1.
# The mortality table is read inline, at the attained age and the next, and by
# mort_rate_at_age, an engine cell of a float age that no compiled cell calls, with a
# Python dict for a cache.
# lag, alone in pols_locked_init: the months since a locked cohort's trigger at the
# valuation instant, 1 to C - 1 in the pipeline, and C, which unlock_frac(0) reads, the
# cohort that unlocked at the valuation instant, 0 there; C is at most cycle_months_max,
# 24: 25, which is cycle_months_max + 1.
#
# The incidence bands and the stay table's rows have no size here: no cell takes a band or
# a row.  They are Data's vectors and arrays, read at inc_band_index and scanned by
# hosp_stay_days to each basis's count, whose extents are the tables' own.
#
# One return type is given, policy_id's, object.  The label returns str() of its column, as
# Cancer_JP_S's does, and refuses nothing in its own formula, Data refusing a policy_id
# that is not text.  mx2cy types a cell from what the sample's calls return, text alone
# here, which would compile it to str; and C3 lets a label compile to str only where its
# own formula refuses a column that is not text, read past Data's checks (USLIB-SEC-PLAN.md
# 6.2, precised at M26), so that a label returning the column as read cannot raise
# TypeError compiled.  So it is declared object, as every reporting cell that refuses
# nothing compiles, and returns the same text.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 1310, ("t", "timing"): (1310, 10), ("t", "kind"): (1310, 10), "x": 119,
        "lag": 25},
    "cells": {"policy_id": {"return_type": "object"}}}}}
