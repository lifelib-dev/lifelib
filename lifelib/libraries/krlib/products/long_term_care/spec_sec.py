# mx2cy's spec for LTC_KR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.6,
# *C*).  A compiled cache raises IndexError for an argument outside [0, size), so each
# size covers the largest argument any cell is called with on a point the contract allows,
# in its frame and in the month after it, t = proj_len(), which the roll-forward reads and
# C4's full sweep evaluates every monthly cell at; plus one because the index starts at 0.
# No size has headroom past that but three, below: s, which takes t's size, three months
# past its own largest argument; the kinds' cache, which takes the count's outer size, a
# month past its own; and care_surv's outer size, four months past its own.  Each size is
# held to its derivation by a test, and C4 at the contract's extremes reads each cache to
# its largest argument.  mx2cy also raises a size to the largest argument the sample
# passes it, and one, where that is larger: on the committed points the sample reaches
# every size but the months', t to 842 and s to 839, and the timings' width, 4 of 8, so a
# size here one short of the contract shows compiled in the months alone.  mx2cy keys a
# size by a cell's parameter names, so every cell taking t alone shares one, every cell of
# an age x another, and the cells of a policy month m a third.  The contract is four
# References of Projection's and one of Data's.  Projection.proj_len refuses an issue age
# outside issue_age_min, 30, to issue_age_max, 70, a term age above term_age_max, 100, the
# 100세만기, and a 간병연금 cap past instalments_max, 120 months; and Data refuses a point issued
# more than future_horizon_mth, 120 months, after the valuation date.  So the longest
# frame from issue is 12 * (term_age_max - issue_age_min) + 1 = 841 rows, 70 years of
# cover from 30 and the 만기 instant, a point issued at 30 to the 100세만기.  No point a report
# projects outruns these sizes; a change to one of the four References or to the horizon
# needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest from issue, 841
# rows, issued future_horizon_mth, 120 months, after the valuation date: 961 rows, t = 0
# .. 960, and 961 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(961), reads the count carried into 962,
# pols_if_at(962, BEF_NB): 963, which is 12 * (term_age_max - issue_age_min) + 1 +
# future_horizon_mth + 2.  The void's refund reads cum_prem_pp(t + 1) in cover alone, at
# most 960.  A longer future_horizon_mth, a higher term_age_max or a lower issue_age_min
# needs t raised to 12 * (term_age_max - issue_age_min) + 1 + the horizon + 2.
# s, the month a cohort is certified, alone in ann_amount_at: a month of cover on the
# valuation clock, which ann_pay reads in cover alone, at most 959 in a frame of 961 rows,
# so that 960 would hold it: s takes t's 963, three months past its need.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4, widened to 8.
# kind, beside t in claims: LUMP = 0 to MATURITY = 6 and ALL = 7, the codes, 8.  Its
# months run to 961, the month after the frame, which C4's also asks, a month short of the
# count's: (t, kind) takes the count's outer size, 963, a month past its need.  The two
# 2-D caches of t share one inner width, the wider, here the kinds' 8: Cython's unpickle
# code converts the 2-D caches of one outer size with one function, and two widths are
# refused by gcc 14 and would write past the narrower array (USLIB-SEC-PLAN.md 7.2,
# Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the timings 4 to 7, inside the
# width, are codes pols_if_at refuses, in either engine, and a code from 8 raises
# IndexError, compiled alone.
# (t, k), the care-state survival, care_surv: k the months survived to t, 0 to 108, the
# most months a survival is read over, a cohort's last test 12 * (instalments_max // 12 -
# 1) = 108 months past its 진단확정일, and a cohort carried in read at most
# instalments_max - 1 - 12 = 107 months past the valuation instant, as z bounds it: 109
# wide, which is 12 * (instalments_max // 12 - 1) + 1; and t's months and one more, 964,
# so that its outer size is no other 2-D cache's, whose inner width is 8: one inner width
# would widen pols_if_at's and claims' caches to 109 a month each, about 1.3 MB a point
# apiece with their flags, where care_surv's is the one cache of that width (USLIB-SEC-
# PLAN.md R15; JPLIB-SEC-PLAN.md 6.8, *Record -- M14*).  Cython's unpickle code reads each
# 2-D cache back through a C-array temporary, which it pools by the outer size and the
# element type, the inner size not compared, so caches of one outer size share a temporary
# of the first one's shape (UKLIB-SEC-PLAN.md 6.3, Record -- M8).  A survival ends at a
# month of cover, at most 959 in a frame of 961 rows: the month past t's, 963, is one no
# call reaches.
# (t, z), the instalments due in month t to the cohort carried in at z, ann_carried: only
# a point in force holds a cohort, so t_entry() is 0 there, and ann_count and ann_pay ask
# it where the cohort is u = t + z months past its 진단확정일, at most annuity_max_mths - 1,
# z at least 1: t at most instalments_max - 2 = 118 and z at most instalments_max - 1 =
# 119, 119 by 120, which is instalments_max - 1 by instalments_max.  Its outer size is no
# other 2-D cache's, so its inner width is its own.
# z, alone in ann_live_init, ann_paid_init and ann_amount_init: the months since an
# annuity cohort's 진단확정일 at the valuation instant, 1 to min(annuity_max_mths - 1,
# duration_mth - wait_mths), at most instalments_max - 1 = 119: 120, which is
# instalments_max.
# x, an attained 만나이, in the 21 cells of the age-keyed basis, mort_rate_at_age and the
# _at(x) cells, share_ge_g1, share_ge_gb and share_slope_gb: the ages a frame reads, from
# issue_age_min, 30, to the 만기's, term_age_max, 100, which proj_len's refusals read at
# every age of the contract too, and max(x, sub65_age_int()), sub65_age's whole age, at
# most term_age_max, which proj_len holds sub65_age to: 101, which is term_age_max + 1.
# The mortality table is held from its first age in Data, so this size bounds the reads,
# not the table.
# m, a policy month from issue, in prem_accum_factor and av_ratio_m: the months of the
# longest frame from issue, 0 to 12 * (term_age_max - issue_age_min) = 840, the 만기
# instant's, which av_pp reads the account's run-off at, and n_P at most the cover's,
# which net_prem_ratio reads the accumulation at: 841, which is 12 * (term_age_max -
# issue_age_min) + 1.
#
# The engine cells prev_param(name), lapse_param(name), dem_param(name), share_ge_at(grade,
# x), share_slope_at(grade, x) and av_ratio_at(fraction) have no size here: each takes a
# name, a grade's text or a fraction, a Python object, no compiled cell calls one, and each
# caches in a Python dict (USLIB-SEC-PLAN.md R14).
#
# One return type is given, policy_id's, object.  It returns str() of its column, as
# LTC_KR_S's does, refusing nothing in its own formula, Data refusing a policy_id that is
# not text.  mx2cy types a cell from what the sample's calls return, text alone here, which
# would compile it to str; and C3 lets a label compile to str only where its own formula
# refuses a column that is not text, read past Data's checks (USLIB-SEC-PLAN.md 6.2,
# precised at M26), so that a label returning the column as read cannot raise TypeError
# compiled.  So it is declared object, as every reporting cell that refuses nothing
# compiles, and returns the same text (JPLIB-SEC-PLAN.md section 4, *Decided at the review
# of M12*).  sex, benefit_grade, prem_mode, cv_form and lapse_form each validate their
# column, and compile to str.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 963, "s": 963, ("t", "timing"): (963, 8), ("t", "kind"): (963, 8),
        ("t", "k"): (964, 109), ("t", "z"): (119, 120), "z": 120, "x": 101, "m": 841},
    "cells": {"policy_id": {"return_type": "object"}}}}}
