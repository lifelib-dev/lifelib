# mx2cy's spec for CI_KR_SEC: the length of each C-array cache in Projection, by the cells'
# parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.3, *C*).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forwards read and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by
# a cell's parameter names, so every cell taking t alone shares one, and each other
# parameter, the policy month-end d, the policy month u, a cohort's label s, the attained
# age y and a carried cohort's count j, names a range of its own.  The contract is four
# References and one of Data's.  Projection.proj_len refuses an issue age below
# issue_age_min, 15, a mortality table whose terminal age for the point's sex, the age cover
# runs to, passes omega_age_max, 110, and a carried cohort paid past CI cover, which ends at
# the ci_cover_end_age, 100, 계약해당일; and Data refuses a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  So the longest cover from
# issue is 12 * (omega_age_max - issue_age_min + 1) = 1,152 months, 96 policy years, a life
# issued at 15 to the end of its terminal year, and the longest CI cover
# 12 * (ci_cover_end_age - issue_age_min) = 1,020 months, and no point a report projects
# outruns these sizes; a change to one of the four References or to the horizon needs them
# recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,152 months,
# issued future_horizon_mth, 120 months, after the valuation date: 1,272 months,
# t = 0 .. 1,271, and 1,272 in the month after it; and the roll-forwards' residuals there,
# check_pols_roll_fwd_resid(1272) and check_ci_state_roll_fwd_resid(1272), read the counts
# carried into 1,273, pols_if_at(1273, BEF_NB), pols_if_pre(1273), pols_new_biz(1273) and
# pols_if_ci(1273): 1,274, which is 12 * (omega_age_max - issue_age_min + 1) +
# future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to
# 12 * (omega_age_max - issue_age_min + 1) + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4.
# kind, beside t in claims: CI = 0 to LAPSE_CI = 4 and ALL = 5, the codes, 6.
# reduced, beside t in pols_ci_in: FULL = 0 and REDUCED = 1, the flags, 2.  The three 2-D
# caches of t share one inner width, the widest, 6: Cython's unpickle code converts the 2-D
# caches of one outer size with one function, and two widths are refused by gcc 14 and
# would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record -- M15;
# UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So pols_if_at's cache holds the codes 4 and 5 too,
# which it refuses as no timing, and pols_ci_in's the codes 2 to 5, which it refuses as no
# flag; claims takes every code inside the width.
# d, a policy month-end, in pol_val_pp, cum_prem_pp, base_benefit_pp, surr_chg_pp,
# cv_std_pp, cv_mult, cv_pp, cv_pp_ci, loan_avail_pp, loan_avail_ci_pp, pol_loan_draw,
# loan_pp and the two residuals of a month-end, check_cv_carve_out_resid and
# check_loan_roll_fwd_resid: 0 .. end_mth(), the month-end that closes the last month of
# cover, 1,152 at the longest cover, where result_val reads the values closing the frame's
# last month and check_cv_carve_out its last month-end: 1,153, which is
# 12 * (omega_age_max - issue_age_min + 1) + 1, and does not grow with the horizon.
# u, a policy month, in mort_rate_base, mort_rate_base_mth, mort_rate_ci_base,
# mort_rate_ci_base_mth, ci_wait_factor_mth, ci_wait_share, ci_rate_base, ci_rate_mth_base,
# ci_reduced_share_at, lapse_rate_base, epv_resid, epv_ben, annuity_due and
# check_pol_val_roll_fwd_resid: 0 .. end_mth(), 1,152 at the longest cover, where the
# account at the last month-end reads epv_ben(end_mth()) and annuity_due(end_mth()), each
# 0.0 there, the account's roll-forward over the last month epv_resid(end_mth()), and on a
# 전기납 point on the lapse table, whose 납입기간 is the whole cover, the post-CI surrender
# reads the table at 납입완료, lapse_rate_base(end_mth()): 1,153, which is
# 12 * (omega_age_max - issue_age_min + 1) + 1.
# s, a cohort's label, the policy month-end its acceleration was paid at, in
# accel_benefit_pp and resid_nominal_pp, beside the flag: 1 .. end_mth(), where result_val
# reads the full cohort its last month would form, at the month-end closing it, though CI
# cover has ended: 1,153, and the flag, FULL = 0 and REDUCED = 1, 2.  This 2-D cache's
# outer size is no other's, so its width is its own.
# y, an attained age, in mort_rate_at_age and ci_rate_at_age: the issue age to the
# terminal age, omega_age_max, 110, which the pricing recursions read the table to and no
# further, the frame ending with the terminal year, and ci_rate_at_age inside CI cover
# alone, to ci_cover_end_age - 1, 99: 111, which is omega_age_max + 1.  The tables are held
# from their first ages in Data, so this size bounds the reads, not the tables.
# cause, beside y in ci_rate_at_age: CANCER = 0 to LTC = 4, the codes, 5.
# j, a carried cohort counted in the companion's order, in ci_cohort_s_init,
# ci_cohort_reduced_init, pols_if_ci_init and resid_nominal_pp_init: 1 .. the most cohorts
# a point can hold, each full label from 1 to the longest CI cover's last month-end and each
# 감액 label of the first policy year, 12 * (ci_cover_end_age - issue_age_min) + 12 = 1,032:
# 1,033, which is 12 * (ci_cover_end_age - issue_age_min) + 13.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1274, ("t", "timing"): (1274, 6), ("t", "kind"): (1274, 6),
    ("t", "reduced"): (1274, 6), "d": 1153, "u": 1153, ("s", "reduced"): (1153, 2),
    "y": 111, ("y", "cause"): (111, 5), "j": 1033}}}}
