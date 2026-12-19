# mx2cy's spec for WholeLife_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.3).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forward reads and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that but where a 2-D cache shares its outer size, below: each is
# held to its derivation by a test.  mx2cy keys a size by a cell's parameter names, so
# every cell taking t alone shares one, and each other parameter, the attained age y, the
# anniversary d, the elapsed policy month u and the entry anniversary s, names a range of
# its own.  The contract is three References of Projection's and one of Data's.
# Projection.proj_len refuses an issue age below issue_age_min, 15, and a mortality table
# whose terminal age, the age the frame ends at, passes omega_age_max, 113, the shipped
# table's female terminal age; and Data refuses a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  So the longest cover from
# issue is 12 * (omega_age_max - issue_age_min) + 1 = 1,177 months, a female issued at 15
# to the first month of her terminal year, at most omega_age_max - issue_age_min + 1 = 99
# policy years, and no point a report projects outruns these sizes; a change to one of the
# three References or to the horizon needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,177
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,297 months,
# t = 0 .. 1,296, and 1,297 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1297), reads the count carried into 1,298,
# pols_if_at(1298, BEF_NB): 1,299, which is 12 * (omega_age_max - issue_age_min) + 1 +
# future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to
# 12 * (omega_age_max - issue_age_min) + 1 + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 4, the codes, 5.
# kind, beside t in claims: DEATH = 0 to ALL = 2, the codes, 3, widened to 5, since the two
# 2-D caches of t share one inner width, the wider, here the timings' 5: Cython's unpickle
# code converts the 2-D caches of one outer size with one function, and two widths are
# refused by gcc 14 and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record
# -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the kinds 3 and 4, inside the width,
# are codes claims refuses, in either engine.
# (t, s), the APL cohorts, in pols_apl_in, pols_if_apl and pols_apl_exit_at: every month a
# cohort is read at, to t = proj_len(), where the count carried in sums them, 1,297 at the
# longest frame: 1,298, which is 12 * (omega_age_max - issue_age_min) + 1 +
# future_horizon_mth + 1, an outer size no other 2-D cache of t has, by every entry
# anniversary s, 99 wide (below).  At t's own outer size, 1,299, the cohorts would share the
# timings' and kinds' width, and one width of 99 would widen pols_if_at's and claims' caches
# to 1,299 x 99, about a megabyte a point apiece: Cython's unpickle code,
# __pyx_unpickle__c_Projection__set_state, reads each 2-D cache back through a C-array
# temporary, which it pools by C type, and its C-array types compare equal on the outer
# size and the element type, the inner size not compared (UKLIB-SEC-PLAN.md 6.3, Record --
# M8).  So caches of one outer size share a temporary of the first one's shape, which gcc
# and clang refuse under -Werror=incompatible-pointer-types, as build_sec_cy.py builds on
# Linux and macOS, and which MSVC only warns of; a test reads the generated C's unpickle
# function and requires each 2-D cache to have a temporary of its own shape.
# u, an elapsed policy month, alone in cum_prem_pp_m, pol_val_at_m, cv_mult_at_m, cv_at_m,
# cv_susp_at_m and apl_test_val_m: read at the end of a month of cover, duration_mth(t) +
# 1, 1 .. 1,177 at the longest cover, the frame from issue: 1,178, which is
# 12 * (omega_age_max - issue_age_min) + 2, and does not grow with the horizon.
# d, an anniversary from issue, in the closed forms of the value, the loans and the checks
# of a policy year: 0 .. proj_years(), 99 at the longest cover, where result_val ends and
# pol_val_at_m reads the value at the end of the last year of cover: 100, which is
# omega_age_max - issue_age_min + 2.
# s, an entry anniversary, alone in pols_apl_init, loan_apl_pp_prev_anniv_init,
# loan_apl_pp_init, apl_fail_year, apl_fail_month and apl_advances: 0 .. prem_end() - 1, the
# last anniversary a premium falls due at, and prem_end() is at most proj_years(), 99, on a
# 終身払 point at the longest cover: 99, which is omega_age_max - issue_age_min + 1.
# (d, s), a cohort's loan and its continuation test, in loan_apl_pp and apl_fires: d at most
# proj_years() - 1 = 98, the last anniversary a test is made at, and s as above: 99 by 99,
# which is omega_age_max - issue_age_min + 1 by omega_age_max - issue_age_min + 1.  Its
# outer size, 99, is no other 2-D cache's, so its inner width is its own.
# y, an attained age, alone in mort_rate_at_age, epv_death, epv_death_std, annuity_due and
# annuity_due_std: from the issue age to omega + 1, where the value construction reads
# A(omega + 1) as 0, and the table at most to omega_age_max: 115, which is
# omega_age_max + 2.  annuity_due and annuity_due_std take the age alone (R15), their term
# formed from it.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1299, ("t", "timing"): (1299, 5), ("t", "kind"): (1299, 5),
    ("t", "s"): (1298, 99), "u": 1178, "d": 100, "s": 99, ("d", "s"): (99, 99),
    "y": 115}}}}
