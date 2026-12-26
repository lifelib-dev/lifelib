# mx2cy's spec for Child_KR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.7, *C*).
# A compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by a
# cell's parameter names, so every cell taking t alone shares one, and each other
# parameter names a range of its own.  The contract is Data's: Data refuses an issue age
# below 0, a term_age off the 만기 ladder, 10, 20, 30, 80, 90, 100 or 110, whose top is 110,
# a 납입기간 off its menu, 10, 15, 20, 25 or 30 years, or past the cover, and a point issued
# more than future_horizon_mth, 120 months, after the valuation date; Projection.proj_len
# refuses an issue_age_min below 0, so that no References move a frame past these.  So the
# longest cover from issue is 12 * (110 - 0) + 1 = 1,321 months, a 110세만기 point from
# 계약나이 0, 태아 or born, its last row the terminal 계약해당일, policy month 1,320, and no
# point a report projects outruns these sizes; a change to the ladder or to the horizon
# needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,321
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,441 months,
# t = 0 .. 1,440, and 1,441 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1441), reads the count carried into 1,442,
# pols_if_at(1442, BEF_NB), as the count at AFT_DECR in the month after the frame reads it:
# 1,443, which is 12 * 110 + 1 + future_horizon_mth + 2.  A longer future_horizon_mth needs
# t raised to 12 * 110 + 1 + the horizon + 2.
# timing, beside t in pols_if_at, pols_pay_at and pols_waived_at: BEF_NB = 0 to AFT_DECR =
# 3, the codes, 4, widened to 12.
# kind, beside t in claims and benefit_pp: DISABILITY = 0 to VOID = 10 and ALL = 11, the
# codes, 12; benefit_pp takes DISABILITY to NEONATAL = 6.
# cause, beside t in inc_rate, inc_rate_mth and frac_open: INC_DISABILITY = 0 to
# INC_HOSP_DIS = 10, the incidence table's causes, 11, widened to 12; frac_open takes
# INC_CANCER = 2 to INC_CARDIAC = 5.
# cover, beside t in cover_open: SA_DISABILITY = 0 to SA_NEONATAL = 10, the sa_ columns, 11,
# widened to 12.  The four 2-D caches of t share one inner width, the widest, here the
# kinds' 12: Cython's unpickle code converts the 2-D caches of one outer size with one
# function, and two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So each code
# inside the width that is not its cell's, the timings 4 to 11, the cause 11 and the cover
# 11, is one its cell refuses, in either engine, invalid timing, cause or cover.
# cover, alone in sum_assured: the eleven covers, SA_DISABILITY = 0 to SA_NEONATAL = 10:
# 11.
# (x, s), an attained 만나이 and a sex's code, in mort_rate_at_age: 0 .. 120, the ages
# Child_KR_S's clamp holds every read to, the insured's 만나이 reaching the ladder's top,
# 110, at most, and the 계약자's and the 기준연령's clamped where they are read; and the
# sex's code, 0 for M and 1 for F, as Data.sex_code numbers it: 121 by 2, which is 120 + 1
# by 2.  The mortality table is held from its first age
# in Data, so this size bounds the reads, not the table.  Its outer size, 121, is no other
# 2-D cache's, so its inner width is its own.
# (x, cause), an attained 만나이 and a cause's code, in inc_rate_by_age: 0 .. 110, the
# insured's 만나이 at the terminal 계약해당일 of a 110세만기 point issued at 0 born, the
# oldest the frame reads the incidence at, which proj_len's bounds read over the cover too;
# and the eleven causes: 111 by 11, which is 110 + 1 by 11.  Its outer size, 111, is no
# other 2-D cache's either.
# x, alone in waiver_rate_child_by_age: 0 .. 109, the 만나이 of the child's waiver's
# window, which ends at 납입완료, the last paying 만나이 issue_age + prem_period_years - 1
# on an ordinary point, at most the ladder's top less one, 109, since Data holds the
# 납입기간 within the cover: 110, which is 110 - 1 + 1.
# u, a policy month, in refund_build_at and refund_taper_at: 0 .. 1,320, the policy months
# of the longest frame from issue, which refund_ratio and the 환급률 grid's check read the
# progression at: 1,321, which is 12 * 110 + 1.
# timing, alone in neonatal_cost_pp: the 태아 module's two terms, BIRTH = 0 and BLOCK = 1:
# 2.
#
# The engine cells basis_param(name), mort_series(name), lapse_param(name),
# inc_pivots(name), inc_rate_at(x, name), refund_build(d) and refund_taper(r) have no size
# here: each takes a name, a text, or a duration in years or a fraction of the term run
# off, a float, which no compiled cell calls, and each caches in a Python dict
# (USLIB-SEC-PLAN.md R14).
#
# One return type is given, policy_id's, object.  It returns str() of its column, as
# Child_KR_S's does, refusing nothing in its own formula, Data refusing a policy_id that is
# not text.  mx2cy types a cell from what the sample's calls return, text alone here, which
# would compile it to str; and C3 lets a label compile to str only where its own formula
# refuses a column that is not text, read past Data's checks (USLIB-SEC-PLAN.md 6.2,
# precised at M26), so that a label returning the column as read cannot raise TypeError
# compiled.  So it is declared object, as every reporting cell that refuses nothing
# compiles, and returns the same text (JPLIB-SEC-PLAN.md section 4, *Decided at the review
# of M12*).  sex, payer_sex, cv_form and lapse_basis each validate their column, and compile
# to str.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 1443, ("t", "timing"): (1443, 12), ("t", "kind"): (1443, 12),
        ("t", "cause"): (1443, 12), ("t", "cover"): (1443, 12), "cover": 11,
        ("x", "s"): (121, 2), ("x", "cause"): (111, 11), "x": 110, "u": 1321, "timing": 2},
    "cells": {"policy_id": {"return_type": "object"}}}}}
