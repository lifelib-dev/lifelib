# mx2cy's spec for Cancer_KR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.5, *C*).
# A compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forwards read and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by a
# cell's parameter names, so every cell taking t alone shares one, and every cell taking a
# select bucket alone shares k's.  The contract is two References and one of Data's.
# Projection.proj_len refuses an issue age below issue_age_min, 15, and an expiry above
# expiry_age_max, 100, and Data refuses a point issued more than future_horizon_mth, 120
# months, after the valuation date.  So the longest frame from issue is
# 12 * (expiry_age_max - issue_age_min) + 1 = 1,021 months, a point issued at 15 run to the
# 100세 계약해당일, its last row.  No point a report projects outruns these sizes; a change
# to one of the three References needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest cover, 1,021
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,141 months,
# t = 0 .. 1,140, and 1,141 in the month after it; and the roll-forwards' residuals there,
# check_pols_roll_fwd_resid(1141) and check_cancer_roll_fwd_resid(1141), read the count
# carried into 1,142, pols_if_at(1142, BEF_NB), and the diagnosed count there,
# pols_cancer(1142): 1,143, which is
# 12 * (expiry_age_max - issue_age_min) + 1 + future_horizon_mth + 2.  A longer
# future_horizon_mth needs t raised to 12 * (expiry_age_max - issue_age_min) + 3 + the
# horizon.
# kind, beside t in claims and claims_frac: DIAG_GEN = 0 to MATURITY = 9 and ALL = 10, the
# codes, 11; claims_frac takes 0 to 6.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4, widened to 11;
# and k, beside t in the twelve buckets' cells, their survival, mortality, exposures and
# graduations, the select buckets 1 to 6, 7, widened to 11.  The three 2-D caches of t
# share one inner width, the widest, here the kinds' 11: Cython's unpickle code converts
# the 2-D caches of one outer size with one function, and two widths are refused by gcc 14
# and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record -- M15;
# UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the timings 4 to 10 and the buckets 0 and 7 to
# 10, inside the width, are refused by each cell that reads them, in either engine.
# col, a tier share, beside t in tier_share: MINOR_SHARE = 0 to SIMILAR_SHARE = 2, the
# codes, 3, by the 1,143 months of t.  Its outer size, 3, is no other 2-D cache's.
# tier, beside k in excess_hazard and excess_surv_mth: HIGH = 0 to SIMILAR = 3, the codes,
# 4, by the select buckets 1 to 6, 7, widened to the buckets' 11: the diagnosed states'
# mortality and survival, cells of t and k, read the month's excess survival at their own
# bucket, so that each bucket inside their width, 7 to 10 among them, reaches the
# survival's refusal, invalid bucket, in either engine, and not the end of a cache of 7,
# which would raise IndexError compiled alone.  The survival table holds GENERAL's and
# MINOR's alone.  Its outer size, 4, is no other 2-D cache's.
# k, a select bucket, alone in treat_avail and the care table's five readers, hosp_adm_yr,
# hosp_days_adm, surg_open_yr, surg_closed_yr and treat_hazard_yr: 1 to 6, the sixth the
# ultimate, which Cancer_KR_S's formulas fix: 7.
# lag, the months since a cohort's diagnosis, alone in pols_waived_init and
# pols_minor_init: 1 to 60, five select years of twelve months, which Cancer_KR_S's
# formulas fix: 61.
# tier, alone in tier_wait_months and benefit_ratio: HIGH = 0 to SIMILAR = 3, the codes, 4.
#
# The mortality, incidence and tier share tables have no size here: no cell takes an
# attained age.  Data holds each as an array by sex and age, read at the attained age less
# the table's first, whose extents are the tables' own.
#
# One return type is given, policy_id's, object.  The label returns str() of its column, as
# Cancer_KR_S's does, and refuses nothing in its own formula, Data refusing a policy_id
# that is not text.  mx2cy types a cell from what the sample's calls return, text alone
# here, which would compile it to str; and C3 lets a label compile to str only where its
# own formula refuses a column that is not text, read past Data's checks (USLIB-SEC-PLAN.md
# 6.2, precised at M26), so that a label returning the column as read cannot raise
# TypeError compiled.  So it is declared object, as every reporting cell that refuses
# nothing compiles, and returns the same text.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 1143, ("t", "timing"): (1143, 11), ("t", "kind"): (1143, 11),
        ("t", "k"): (1143, 11), ("col", "t"): (3, 1143), ("tier", "k"): (4, 11), "k": 7,
        "lag": 61, "tier": 4},
    "cells": {"policy_id": {"return_type": "object"}}}}}
