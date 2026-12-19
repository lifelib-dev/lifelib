# mx2cy's spec for LTC_JP_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; JPLIB-SEC-PLAN.md 6.8).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its
# frame and in the month after it, t = proj_len(), which the roll-forward reads and C4's
# full sweep evaluates every monthly cell at; plus one because the index starts at 0.  No
# size has headroom past that but the care-state survival's months, below: each is held
# to its derivation by a test.  mx2cy keys a size by a cell's parameter names, so every
# cell taking t alone shares one.  The contract is three References of Projection's and
# one of Data's.  Projection.proj_len refuses an issue age below issue_age_min, 40, a
# terminal age above omega_age_max, 118, and an annuity_max above instalments_max, 10;
# and Data refuses a point issued more than future_horizon_mth, 120 months, after the
# valuation date.  So no frame runs past age omega_age_max + 1, the terminal age's end,
# and the longest cover from issue is 12 * (omega_age_max + 1 - issue_age_min) = 948
# months, 79 years, a female point issued at 40 and covered to her terminal age.  No
# point a report projects outruns these sizes; a change to one of the four References
# needs them recomputed here and the model rebuilt.  The ages bound no cache: an age
# indexes Data's mortality table, not a cache, and the prevalence is computed at the age.
#
# t, months from the valuation date.  The longest frame is the longest cover, 948 months,
# issued future_horizon_mth, 120 months, after the valuation date: 1,068 months, t = 0 ..
# 1,067, and 1,068 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1068), reads the count carried into 1,069,
# pols_if_at(1069, BEF_NB): 1,070, which is 12 * (omega_age_max + 1 - issue_age_min) +
# future_horizon_mth + 2.  A longer future_horizon_mth, a higher omega_age_max or a lower
# issue_age_min needs t raised to 12 * (omega_age_max + 1 - issue_age_min) + the horizon
# + 2.
# kind, beside t in claims: LUMP = 0 to LAPSE = 3 and ALL = 4, the codes, 5.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4, widened to 5,
# since the two 2-D caches of t share one inner width, the wider, here the kinds' 5:
# Cython's unpickle code converts the 2-D caches of one outer size with one function, and
# two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the
# timing 4, inside the width, is a code pols_if_at refuses, in either engine, and a code
# from 5 raises IndexError, compiled alone.
# z, alone in ann_coh_init: the months since an annuity cohort's payment base date, its
# kaigo nenkin shiharai kijunbi, at the valuation instant, 1 to 12 * (annuity_max - 1),
# read by pols_term_frac, ann_count and check_ann_ledger_resid for a cohort that entered
# before the valuation date, at most 12 * (instalments_max - 1) = 108: 109, which is
# 12 * (instalments_max - 1) + 1.
# (t, k), the care-state survival, care_surv: k the months a cohort is carried to t, 0 to
# 12 * (annuity_max - 1), the cohort taking its last instalment, at most 108, as z: 109
# wide; and t's months and one more, 1,071, so that its outer size is no other 2-D
# cache's, whose inner width is 5: one inner width would widen pols_if_at's and claims'
# caches to 109 a month each, about 1.4 MB a point apiece with their flags, where
# care_surv's is the one cache of that width (JPLIB-SEC-PLAN.md 6.8, R15).  Cython's
# unpickle code reads each 2-D cache back through a C-array temporary, which it pools by
# the outer size and the element type, the inner size not compared, so caches of one outer
# size share a temporary of the first one's shape (UKLIB-SEC-PLAN.md 6.3, Record -- M8,
# measured on Cython 3.3.1): at 1,071 care_surv gets a double[1071][109] and an
# int[1071][109] of its own.  The month past t's, 1,070, is one no call reaches.
#
# Five return types are given, object for each label that returns str() of its column and
# refuses nothing in its own formula: policy_id, grade_lump, grade_annuity, grade_waiver
# and prem_mode, as LTC_JP_S's do, Data refusing a policy_id that is not text, a grade off
# the scale and a premium mode but monthly.  mx2cy types a cell from what the sample's
# calls return, text alone here, which would compile each to str; and C3 lets a label
# compile to str only where its own formula refuses a column that is not text, read past
# Data's checks (USLIB-SEC-PLAN.md 6.2, precised at M26), so that a label returning the
# column as read cannot raise TypeError compiled.  So each is declared object, as every
# reporting cell that refuses nothing compiles, and returns the same text.  sex,
# annuity_test and prem_period_type each validate their column, and compile to str.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 1070, ("t", "timing"): (1070, 5), ("t", "kind"): (1070, 5), "z": 109,
        ("t", "k"): (1071, 109)},
    "cells": {"policy_id": {"return_type": "object"},
              "grade_lump": {"return_type": "object"},
              "grade_annuity": {"return_type": "object"},
              "grade_waiver": {"return_type": "object"},
              "prem_mode": {"return_type": "object"}}}}}
