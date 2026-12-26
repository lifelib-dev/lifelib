# mx2cy's spec for Pension_KR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.8, *C*).
# A compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by a
# cell's parameter names, so every cell taking t alone shares one, and the two schedules
# keyed by the policy month share m's.  The contract is four References of Projection's and
# two of Data's.  Projection.proj_len refuses an issue age below issue_age_min, 0, a
# yeongeum gaesi nai outside annuity_start_age_min, 55, to annuity_start_age_max, 80, an
# annuitant table whose terminal age is above omega_age_max, 120, and a bojeung jigeup
# gigan that runs past it; Data refuses a contract issued more than future_horizon_mth, 120
# months, after the valuation date, and a pricing table's holiday_max_years, the longest
# napip yuye, past holiday_max_years_max, 3.  So the longest frame from issue is the jongsin
# yeongeum-hyeong's from issue_age_min to the last month of the terminal age,
# 12 * (omega_age_max - issue_age_min + 1) = 1,452 months, 121 years; the hwakjeong gigan
# yeongeum-hyeong's, 12 * (Y - x + h + k), runs to its last instalment at most
# annuity_start_age_max + holiday_max_years_max - issue_age_min + 20 years from issue, the
# longest certain period on Data's menu 20, 80 + 3 - 0 + 20 = 103 years, 1,236 months,
# inside it, and inside it at every holiday_max_years_max up to 21.  No point a report
# projects outruns these sizes; a change to one of the six References needs them derived
# again here and in Data's read_last_mth, and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest from issue, 1,452
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,572 months,
# t = 0 .. 1,571, and 1,572 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1572), reads the count carried into 1,573,
# pols_if_at(1573, BEF_NB), as the death and surrender claims of 1,572 read their
# benefits at 1,573: 1,574, which is 12 * (omega_age_max - issue_age_min + 1) +
# future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to 12 * 121 + the
# horizon + 2, and Data.read_last_mth, 1,573, the paths' last month, to 12 * 121 + the
# horizon + 1, this cache's last element, which a test holds them to.
# timing, beside t in pols_if_at and av_pp_at: the count's BEF_NB = 0 to AFT_DECR = 3 and
# the fund's BEF_PREM = 4 to AFT_INT = 6, one numbering, the codes, 7.
# kind, beside t in claims: ANNUITY = 0 to LAPSE = 2 and ALL = 3, the codes, 4, widened to
# 7.  The two 2-D caches of t share one inner width, the wider, here the timings' 7:
# Cython's unpickle code converts the 2-D caches of one outer size with one function, and
# two widths are refused by gcc 14 and would write past the narrower array
# (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record -- M8).  So the kinds
# 4 to 6, inside the width, are codes claims refuses, and the fund's instants codes
# pols_if_at refuses and the count's timings codes av_pp_at refuses, in either engine.
# m, a policy month from issue, in acq_charge_rate_pm and maint_charge_rate_pm: the months
# of the longest frame from issue, 0 .. 1,451, which the charge rates of a month in cover
# read at its policy month, and which the statutory cap sums from issue over the premium
# term, the longest 80 years: 1,452, which is 12 * (omega_age_max - issue_age_min + 1).
# table, an annuitant table's code, in omega_age, mort_row and annuity_due_factor_on:
# ANNUITANT_ISSUE = 0, the point's issue table, and ANNUITANT_REVISED = 1, the codes, 2.
# (table, x), a table's code and an attained age, in mort_rate_at_age and mort_rate_law:
# the two tables by the ages a frame or the life factor reads, from issue_age_min, 0, to
# omega_age_max, 120, the terminal age, at which the life factor's loop reads the table's
# certain death: 2 by 121, which is omega_age_max - issue_age_min + 1.  The mortality
# table is held from each row's first age in Data, so this size bounds the reads, not the
# table.
#
# The engine cells pricing_basis(item), expense_basis(item), tax_basis(item) and
# mort_anchor(table, item), each of an item's name, have no size here: no compiled cell
# calls them, and each caches in a Python dict (USLIB-SEC-PLAN.md R14).
#
# Four return types are given, the four labels' that return their column as read, object:
# decl_path_id, guar_ladder, mort_table_issue and mort_table_struck, the last blank, NaN,
# on every point but a ratchet one in payment.  mx2cy types a cell from what the sample's
# calls return, which would compile a label traced on text alone to str; and C3 lets a
# label compile to str only where its own formula refuses a column that is not text, read
# past Data's checks (USLIB-SEC-PLAN.md 6.2, precised at M26), so that a label returning
# the column as read cannot raise TypeError compiled.  So each is declared object, as
# every reporting cell that refuses nothing compiles, and returns the same value
# (JPLIB-SEC-PLAN.md section 4, *Decided at the review of M12*).  The other four labels,
# sex, payout_form, mort_vintage and lapse_basis, validate their column and compile to
# str.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 1574, ("t", "timing"): (1574, 7), ("t", "kind"): (1574, 7), "m": 1452,
        "table": 2, ("table", "x"): (2, 121)},
    "cells": {"decl_path_id": {"return_type": "object"},
              "guar_ladder": {"return_type": "object"},
              "mort_table_issue": {"return_type": "object"},
              "mort_table_struck": {"return_type": "object"}}}}}
