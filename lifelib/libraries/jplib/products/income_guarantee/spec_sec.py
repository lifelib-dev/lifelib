# mx2cy's spec for IncomeTerm_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.2).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forward reads and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that: each is held to its derivation by a test.  mx2cy keys a
# size by a cell's parameter names, so every cell taking t alone shares one, and each
# other parameter, the policy month m, the count of instalments n, the months past expiry
# j and the pipeline's lag, names a range of its own.  The contract is three References
# of Projection's, one of Data's and the guarantee's menu, which Data holds.
# Projection.proj_len refuses an issue age below issue_age_min, 20, an expiry above
# expiry_age_max, attained age 90, and a reinstatement point whose reinst_lag_m is past
# reinst_window_m, 36 months; Data refuses a 最低支払保証期間 other than 24 or 60 months, its
# menu, and a point issued more than future_horizon_mth, 120 months, after the valuation
# date.  So the longest cover from issue is 12 * (expiry_age_max - issue_age_min) = 840
# months, 70 years, the longest run-off past it 60 - 1 = 59 months, and no point a report
# projects outruns these sizes; a change to one of the four References, to the menu or to
# the horizon needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 840 months,
# and the longer guarantee's run-off, 59 months, a frame from issue of 899 months, issued
# future_horizon_mth, 120 months, after the valuation date: 1,019 months, t = 0 .. 1,018,
# and 1,019 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1019), reads the count carried into 1,020,
# pols_if_at(1020, BEF_NB), and its reinstatements, pols_reinst(1020): 1,021, which is
# 12 * (expiry_age_max - issue_age_min) + 60 - 1 + future_horizon_mth + 2.  A longer
# future_horizon_mth needs t raised to 12 * (expiry_age_max - issue_age_min) + 59 + the
# horizon + 2.
# kind, beside t in claims: ANNUITY = 0 to ALL = 4, the codes, 5.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4, widened to 5,
# since the two 2-D caches of t share one inner width, the wider, here the kinds' 5:
# Cython's unpickle code converts the 2-D caches of one outer size with one function, and
# two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the
# timing 4, inside the width, is a code pols_if_at refuses, in either engine.
# m, a policy month, in pay_count, pay_end and check_pay_count_resid: commute_pp(t) reads
# pay_count at the claim's policy month, duration_mth(t), in every month of the frame
# from issue, 0 .. 898, and check_pay_count reads the months of cover, 0 .. 839: 899,
# which is 12 * (expiry_age_max - issue_age_min) + 60 - 1.
# n, a count of instalments, alone in annuity_certain_factor: pay_count(m), max(N - m, G),
# at most N, the cover's 840 months, at the claim's first month, and at least the shorter
# guarantee's 24: 841, which is 12 * (expiry_age_max - issue_age_min) + 1.
# j, the months past expiry a stream's last instalment falls, alone in
# annuities_guar_init: 1 .. G - 1, at most the longer guarantee's 59: 60, which is the
# longer guarantee on Data's menu, 60.
# lag, the months a lapse lies before the valuation date, in reinst_pipeline_init and
# reinst_pipeline_frac_init, the pipeline's two columns: 1 .. min(reinst_lag_m,
# duration_mth_init()), and reinst_lag_m is at most reinst_window_m on every point that
# reads its pipeline: 37, which is reinst_window_m + 1.
{"spaces": {"Projection": {"cells_param_size": {
    "t": 1021, ("t", "timing"): (1021, 5), ("t", "kind"): (1021, 5), "m": 899, "n": 841,
    "j": 60, "lag": 37}}}}
