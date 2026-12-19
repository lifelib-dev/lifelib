# mx2cy's spec for Endowment_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.4).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forward reads and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that but where a 2-D cache shares its outer size, below: each is
# held to its derivation by a test.  mx2cy keys a size by a cell's parameter names, so
# every cell taking t alone shares one, and each other parameter, the elapsed policy month
# u, the anniversary k, the attained age z, the sex's row sx and the basis b, names a
# range of its own.  The contract is three References of Projection's and one of Data's.
# Projection.proj_len refuses, on the endowment cell, an issue age above issue_age_max,
# 75, and a term above term_y_max, 60 years; on the education cell a child's issue age
# above child_age_max, 12, and a 契約者's above ph_age_max, 65, where Data holds the
# education cell's maturity age to 22 at the latest; and Data refuses a point issued more
# than future_horizon_mth, 120 months, after the valuation date.  So the longest cover
# from issue is 12 * term_y_max = 720 months, a 養老 cover of 60 years, the oldest age a
# cover reaches is issue_age_max + term_y_max = 135, its maturity age, the education
# cell's within them, and no point a report projects outruns these sizes; a change to one
# of the three References or to the horizon needs them recomputed here and the model
# rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 720 months,
# issued future_horizon_mth, 120 months, after the valuation date: 840 months, t = 0 ..
# 839, and 840 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(840), reads the count carried into 841,
# pols_if_at(841, BEF_NB), and with it pols_wv(841): 842, which is
# 12 * term_y_max + future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to
# 12 * term_y_max + the horizon + 2.
# timing, beside t in pols_if_at, pols_if_pay_at and pols_wv_at: BEF_NB = 0 to
# AFT_DECR = 3, the codes, 4, widened to 6.
# kind, beside t in claims: DEATH = 0 to PH_DEATH = 4 and their total, ALL = 5, the codes,
# 6.  The two 2-D caches of t share one inner width, the wider, here the kinds' 6:
# Cython's unpickle code converts the 2-D caches of one outer size with one function, and
# two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the
# timings 4 and 5, inside the width, are codes the counts refuse, in either engine.
# u, an elapsed policy month, alone in prem_cum_pp_m, pol_val_pre_at_m, pol_val_at_m,
# surr_charge_at_m and cv_at_m: read at the end of a month of cover, duration_mth(t) + 1,
# 1 .. 720 at the longest cover, the frame from issue: 721, which is 12 * term_y_max + 1,
# and does not grow with the horizon.
# k, an anniversary from issue, in the closed forms of the value, the schedule, the loan
# and the checks of a policy year: 0 .. proj_years(), 60 at the longest cover, where
# result_val ends and pol_val_pre_at_m reads the value before the maturity date's
# benefit: 61, which is term_y_max + 1.
# b, a basis, alone in basis_rate and prem_net_level_at: I_CV = 0 and I_STD = 1, the
# codes, 2.
# (k, b), the education cell's EPV and the value on a basis, in edu_epv and pol_val_at: k as
# above by the two bases: 61 by 2, which is term_y_max + 1 by 2.
# (z, b), the assurance and the annuity on a basis, in endow_epv and annuity_due, which take
# the age alone and form their term from it (R15): from the issue age to the maturity age,
# x + n, where pol_val_at reads both at k = n, at most issue_age_max + term_y_max, 135: 136
# by 2, which is issue_age_max + term_y_max + 1 by 2.
# (sx, z), the table rate of a life's sex, in mort_rate_at_age: the two sexes, M = 0 and
# F = 1, by every age a life's cover reads, the insured's to x + n - 1, at most
# issue_age_max + term_y_max - 1 = 134, and the 契約者's to y + m - 1, at most
# ph_age_max + 22 - 1 = 86 within it: 2 by 135, which is 2 by issue_age_max + term_y_max.
# (z, k), the survival probability, in surv_prob: an age from the issue age, k years on,
# from age z to at most the maturity age: the assurance reads ages to x + n - 1, 134, and
# terms to n, 60, and the education cell's EPV ages to its maturity age, 22 at the latest,
# within both: 135 by 61, which is issue_age_max + term_y_max by term_y_max + 1.  The 2-D
# caches' outer sizes, 842, 136, 135, 61 and 2, are each one cache's, but t's two, which
# share the one inner width above.
#
# One return type is given, policy_id's, object.  The label returns str() of its column, as
# Endowment_JP_S's does, and refuses nothing in its own formula, Data refusing a policy_id
# that is not text.  mx2cy types a cell from what the sample's calls return, text alone
# here, which would compile it to str; and C3 lets a label compile to str only where its
# own formula refuses a column that is not text, read past Data's checks (USLIB-SEC-PLAN.md
# 6.2, precised at M26), so that a label returning the column as read cannot raise
# TypeError compiled.  So it is declared object, as every reporting cell that refuses
# nothing compiles, and returns the same text.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 842, ("t", "timing"): (842, 6), ("t", "kind"): (842, 6), "u": 721, "k": 61,
        "b": 2, ("k", "b"): (61, 2), ("z", "b"): (136, 2), ("sx", "z"): (2, 135),
        ("z", "k"): (135, 61)},
    "cells": {"policy_id": {"return_type": "object"}}}}}
