# mx2cy's spec for Immediate_KR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.10, *C*).
# A compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that but the two 2-D caches of t, which take t's outer size, one row
# past their own largest argument (below): each is held to its derivation by a test.
# mx2cy keys a size by a cell's parameter names, so every cell taking t alone shares one,
# and the four cells of the pricing's policy month share k's.  The contract is three
# References and one of Data's.  Projection.proj_len refuses an issue age outside
# issue_age_min, 45, to issue_age_max, 80, an omega_age above omega_age_max, 110, and a
# guarantee or a term that runs past omega_age,
# annuity_term > omega_age - age_at_entry + 1; Data refuses a term off the shape's menu,
# the longest on the inheritance and certain shapes 30 years, and a contract bought more
# than future_horizon_mth, 120 months, after the valuation date.  So the longest frame from
# inception is the life shape's from issue_age_min to the limiting age,
# 12 * (omega_age_max - issue_age_min + 1) = 792 months, 66 years, a guarantee no longer
# than that frame; the inheritance and certain shapes run 30 years at most.  No point a
# report projects outruns these sizes; a change to one of the three References, to the
# menus or to the horizon needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest from inception, 792
# months, bought future_horizon_mth, 120 months, after the valuation date: 912 months,
# t = 0 .. 911, and 912 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(912), reads the obligation at its end, obligation_if(913),
# and with it the survival lives_if(913): 914, which is
# 12 * (omega_age_max - issue_age_min + 1) + future_horizon_mth + 2.  A longer
# future_horizon_mth needs t raised to 12 * 66 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 and BEF_DECR = 1, the codes, 2, widened to 3.
# kind, beside t in claims: DEATH = 0 to MATURITY = 2, the codes, 3.  The two 2-D caches
# of t share one inner width, the wider, here the kinds' 3: Cython's unpickle code
# converts the 2-D caches of one outer size with one function, and two widths are refused
# by gcc 14 and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record --
# M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the timing 2, inside the width, is a code
# pols_if_at refuses, in either engine.  Their outer size is t's, 914, one row past their
# own largest argument: no formula reads pols_if_at or claims past the frame's closing
# time, t = proj_len(), 912 at most, where the roll-forward and C4's full sweep and its
# also ask them, so that every cache of t is one size, derived once, and their last row,
# 913, is read by the compiled refusal test alone, which asks pols_if_at(913, 2) there.
# k, a policy month from inception, in the pricing at inception, mort_rate_mth_pm,
# lives_if_pm, pricing_factor and disc_factor: pricing_factor(k) runs over the frame from
# inception, k = 0 .. 791, reading the survival to its end, lives_if_pm(792), and
# check_annuity_basis_resid the discount there, disc_factor(792); and the projection reads
# mort_rate_mth_pm at the policy month of a month in the frame, at most 791: 793, which is
# 12 * (omega_age_max - issue_age_min + 1) + 1.
# y, a policy year, 1-based, in min_guar_rate_py, crediting_rate_py and
# crediting_rate_mth_py: the years of the longest frame, 1 .. 66, which the projection
# reads at policy_year(t) in cover and the pricing at the year of each policy month it
# discounts: 67, which is omega_age_max - issue_age_min + 2.  The crediting table's
# bands are scanned, not held by year, so no size here follows the file's dur_to.
# x, an attained age, in mort_rate_at_age: the ages a frame reads, from issue_age_min, 45,
# to the limiting age, omega_age_max, 110, a frame on any shape ending at omega_age at the
# latest: 111, which is omega_age_max + 1.  The mortality table is held from its first age
# in Data, so this size bounds the reads, not the table.
#
# The engine cells annuity_factor_certain(m, i) and accum_factor(m, i), each of a float
# rate, have no size here: no compiled cell calls them, and each caches in a Python dict
# (USLIB-SEC-PLAN.md R14).
#
# One return type is given, crediting_basis's, object.  The label returns str() of its
# column, as Immediate_KR_S's does, a raw key refusing nothing in its own formula.  mx2cy
# types a cell from what the sample's calls return, text alone here, which would compile it
# to str; and C3 lets a label compile to str only where its own formula refuses a column
# that is not text, read past Data's checks (USLIB-SEC-PLAN.md 6.2, precised at M26), so
# that a label returning the column as read cannot raise TypeError compiled.  So it is
# declared object, as every reporting cell that refuses nothing compiles, and returns the
# same text (JPLIB-SEC-PLAN.md section 4, *Decided at the review of M12*).
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 914, ("t", "timing"): (914, 3), ("t", "kind"): (914, 3), "k": 793, "y": 67,
        "x": 111},
    "cells": {"crediting_basis": {"return_type": "object"}}}}}
