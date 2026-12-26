# mx2cy's spec for VA_KR_SEC: the length of each C-array cache in Projection, by the cells'
# parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; KRLIB-SEC-PLAN.md 6.9, *C*).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the roll-forward reads and C4's full
# sweep evaluates every monthly cell at; plus one because the index starts at 0.  No size
# has headroom past that: each is held to its derivation by a test.  mx2cy keys a size by a
# cell's parameter names, so every cell taking t alone shares one, and the cells of a
# fund's id share j's.  The contract is five References and one of Data's.
# Projection.proj_len refuses an issue age below issue_age_min, 15, an omega_age above
# omega_age_max, 120, a yeongeum gaesi nai below annuity_age_min, 45, and a fund set
# holding a fund whose id is above fund_id_max, 7; Data refuses a fund id below 1 and a
# point issued more than future_horizon_mth, 120 months, after the valuation date.  So the
# longest frame from issue is 12 * (omega_age_max - issue_age_min) = 1,260 months, 105
# years, a point issued at 15 to the terminal age 120; the longest payout runs from 45 to
# 120, 75 years.  No point a report projects outruns these sizes; a change to one of the
# five References or to the horizon needs them recomputed here and the model rebuilt.
#
# t, months from the valuation date.  The longest frame is the longest from issue, 1,260
# months, issued future_horizon_mth, 120 months, after the valuation date: 1,380 months,
# t = 0 .. 1,379, and 1,380 in the month after it; and the roll-forward's residual there,
# check_pols_roll_fwd_resid(1380), reads the count carried into 1,381,
# pols_if_at(1381, BEF_NB): 1,382, which is 12 * (omega_age_max - issue_age_min) +
# future_horizon_mth + 2.  A longer future_horizon_mth needs t raised to 12 * 105 + the
# horizon + 2.
# timing, beside t in pols_if_at and av_pp_at: the count's BEF_NB = 0 to AFT_DECR = 3 and
# the account's BEF_PREM = 4 to AFT_DERISK = 7, one numbering, the codes, 8.
# kind, beside t in claims, claim_pp, pols_decr and claims_from_av: DEATH = 0 to MATURITY
# = 3 and ALL = 4, the codes, 5, widened to 8.
# j, a fund's id, beside t in fund_pp: 1 .. fund_id_max, slot 0 unused, 8, which is
# fund_id_max + 1 and the timings' count too.  The three 2-D caches of t share one inner
# width, the widest, 8: Cython's unpickle code converts the 2-D caches of one outer size
# with one function, and two widths are refused by gcc 14 and would write past the
# narrower array (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3, Record --
# M8).  So the kinds 5 to 7, inside the width, are codes claims and its kind's cells
# refuse, and the account's instants codes pols_if_at refuses and the count's timings
# codes av_pp_at refuses, in either engine.
# (t, j, timing), fund_pp_at, the one 3-D cache, with one inner shape: the ids' 8 by the
# timings' 8, which fund_pp_at takes at the account's four instants and refuses at the
# count's four inside the frame's 연금개시 전 보험기간.
# j alone, a fund's id, in fund_alloc, fund_mgmt_fee, fund_is_bond, gross_return,
# fund_growth and fund_pp_init: 1 .. fund_id_max, slot 0 unused: 8, which is
# fund_id_max + 1.
# pos, a fund's position in its set, in fund_id: 0 .. fund_id_max - 1, a set holding each
# id once and none past fund_id_max: 7, which is fund_id_max.
# m, a policy month from issue, in premium_mth_pp_pm, addl_prem_pp_pm and prem_pp_pm: the
# months of the longest frame from issue, 0 .. 1,259, which the premiums read at the policy
# month of a month in cover and the premiums paid to date sum from issue below the
# valuation month: 1,260, which is 12 * (omega_age_max - issue_age_min).
# k, a completed year of the payout, in decl_rate, min_guar_rate, credit_rate and
# ann_surv: the years the annuity factor reads, 0 .. omega_age - annuity_age - 1, at most
# 120 - 45 - 1 = 74, and C4's also asks credit_rate at each of them: 75, which is
# omega_age_max - annuity_age_min.
# x, an attained age, in mort_rate_at_age, ann_mort_rate_at_age and risk_prem_rate: the
# ages a frame reads, from issue_age_min, 15, to omega_age_max - 1, 119, the last month of
# a frame ending at the terminal age, which the 연금사망률 reads there and the annuity
# factor's survival at most at 118: 120, which is omega_age_max.  The mortality table is
# held from its first age in Data, so this size bounds the reads, not the table.
# y, a policy year, in comm_rate: the years of the longest frame, 1 .. 105, which the
# commission reads at policy_year(t) in cover: 106, which is omega_age_max - issue_age_min
# + 1.
#
# The engine cells fund_ids() and charge_rate(line) have no size here: fund_ids returns a
# list and charge_rate takes a charge line by its name, each a Python object, no compiled
# cell calls either, and charge_rate caches in a Python dict (USLIB-SEC-PLAN.md R14).
#
# Five return types are given, the label accessors', object.  Each returns its column as
# read, as VA_KR_S's does, refusing nothing in its own formula.  mx2cy types a cell from
# what the sample's calls return, text alone here, which would compile it to str; and C3
# lets a label compile to str only where its own formula refuses a column that is not text,
# read past Data's checks (USLIB-SEC-PLAN.md 6.2, precised at M26), so that a label
# returning the column as read cannot raise TypeError compiled.  So each is declared
# object, as every reporting cell that refuses nothing compiles, and returns the same value
# (JPLIB-SEC-PLAN.md section 4, *Decided at the review of M12*).
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 1382, ("t", "timing"): (1382, 8), ("t", "kind"): (1382, 8),
        ("t", "j"): (1382, 8), ("t", "j", "timing"): (1382, 8, 8), "j": 8, "pos": 7,
        "m": 1260, "k": 75, "x": 120, "y": 106},
    "cells": {"policy_id": {"return_type": "object"}, "sex": {"return_type": "object"},
              "fund_set": {"return_type": "object"},
              "scenario_id": {"return_type": "object"},
              "crediting_basis": {"return_type": "object"}}}}}
