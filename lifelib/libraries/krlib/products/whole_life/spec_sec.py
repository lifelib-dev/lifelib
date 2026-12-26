# mx2cy's spec for WholeLife_KR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.2, *C*).
# A compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by
# a cell's parameter names, so every cell taking t alone shares one, and each other
# parameter, the policy month-end d, the policy month u, the attained age y and the
# pipeline's lag, names a range of its own.  The contract is two References and one of
# Data's, and the pipeline's lag WholeLife_KR_S's literal.  Projection.proj_len refuses an
# issue age below issue_age_min, 15, and a mortality table whose terminal age for the
# point's sex, the age cover runs to, passes omega_age_max, 115; and Data refuses a point
# issued more than future_horizon_mth, 120 months, after the valuation date, and a
# pipeline lag past 12.  So the longest cover from issue is
# 12 * (omega_age_max - issue_age_min + 1) = 1,212 months, 101 policy years, a life issued
# at 15 to the end of its terminal year, and no point a report projects outruns these
# sizes; a change to one of the three References or to the horizon needs them recomputed
# here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,212 months,
# issued future_horizon_mth, 120 months, after the valuation date: 1,332 months,
# t = 0 .. 1,331, and 1,332 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1332), reads the count carried into 1,333,
# pols_if_at(1333, BEF_NB), as check_decrement_sum_resid(1332) reads the count and the
# 부활's total there: 1,334, which is 12 * (omega_age_max - issue_age_min + 1) +
# future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to
# 12 * (omega_age_max - issue_age_min + 1) + the horizon + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4.
# kind, beside t in claims: DEATH = 0 to REDUCTION = 2 and ALL = 3, the codes, 4.  The two
# 2-D caches of t share one inner width, here both 4: Cython's unpickle code converts the
# 2-D caches of one outer size with one function, and two widths are refused by gcc 14
# and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record -- M15;
# UKLIB-SEC-PLAN.md 6.3, Record -- M8).  No code inside the width is one a cell refuses.
# d, a policy month-end, in sa_factor, pol_val_base_pp, pol_val_pp, prosp_val_pp,
# surr_chg_pp, cv_std_pp, cv_mult, cum_prem_pp, bonus_pp, cv_pp, cv_susp_pp,
# refund_ratio, loan_pp and the five residuals of a month-end,
# check_pol_val_roll_fwd_resid, check_pol_val_prosp_resid, check_surr_chg_cap_resid,
# check_cv_cliff_resid and check_loan_roll_fwd_resid: 0 .. end_mth(), the month-end that
# closes the last month of cover, 1,212 at the longest cover, where result_val reads the
# values closing the frame's last month, the surrender claim the value it is paid on, and
# check_surr_chg_cap and check_cv_cliff their last month-end: 1,213, which is
# 12 * (omega_age_max - issue_age_min + 1) + 1, and does not grow with the horizon.
# u, a policy month, in mort_rate_mth_at, epv_death_mth, annuity_due_mth,
# epv_death_acc_mth, annuity_due_acc_mth and loan_draw: 0 .. end_mth() - 1, the last month
# of cover, 1,211 at the longest cover, where check_pol_val_prosp reads the account
# prospectively at its last month-end but one, prosp_val_pp(end_mth() - 1), and through it
# the EPV at that month; the account's recursion reads the table's monthly rate to
# end_mth() - 2, and the loan's its draw there: 1,212, which is
# 12 * (omega_age_max - issue_age_min + 1), the cover's months.
# y, an attained age, in mort_rate_at_age, epv_death, annuity_due and annuity_due_20yr:
# the issue age, at which the three EPVs are asked, to the terminal age, omega_age_max,
# 115, which the EPV loops and the account read the table to and no further, the frame
# ending with the terminal year: 116, which is omega_age_max + 1.  The mortality table is
# held from its first age in Data, so this size bounds the reads, not the table; and
# annuity_due_20yr reads the table itself, at ages a Reference decides, not through this
# cache (its docstring).
# lag, a lag of the 부활 pipeline, alone in pols_lapse_init: 1 .. 12, WholeLife_KR_S's
# literal lag, which Data holds every lag to: 13, which is 12 + 1.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1334, ("t", "timing"): (1334, 4), ("t", "kind"): (1334, 4), "d": 1213, "u": 1212,
    "y": 116, "lag": 13}}}}
