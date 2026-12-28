"""Basis_DE_SEC: the Basisrente in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the opening state against a projection from issue written here from the
notes; the policy year that closes less than a month after the valuation date, and the
instalments still due in one under way; a policy stopped in its first year; one contract
given as two points, on a tariff of its own, or as concluded a year earlier; the bounds an
older book widens, and how far an amount may lie from the model's own; what no cash flow
reads, handed on as given; the policy year under way; today's declaration, and the unit
costs, on the valuation clock; *Rentenbeginn* on the valuation date and either side of it;
what of today reaches a policy in force, input by input; the *Rentengarantiezeit* of an
annuity in payment; what ``Basis_DE_S`` leaves out of a point in force; each check on the
faults it is for; the caps; and C4, the compiled model against modelx, on the splice grid,
at the contract's extremes and where the caps bind (DELIB-SEC-PLAN.md §5, §6.6).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math
import re

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, cases, close, point, put, raised, reading, s_model, sec_model, spliced)
from de_sec_support import (
    _basis_c4_also, compiled_case, compiled_mismatches, frame_mismatches, run_compiled,
    temp_inputs)

SEC = "Basis_DE_SEC"
FILE = "model_point_table_sec.csv"
SURPLUS, CHARGES, BEHAVIOUR = ("surplus_table.csv", "charge_table.csv",
                               "behaviour_table.csv")


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    years = proj["omega_age_max"] - proj["entry_age_min"] + 1
    t, y = 12 * years + data["future_horizon_mth"] + 2, years + 2
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "y": y, ("y", "timing"): (y, 3)}


def _young(rates):
    """The mortality table, which starts at 20, from the youngest age the contract takes."""
    first = rates.head(1)
    return pd.concat([first.assign(age=18), first.assign(age=19), rates], ignore_index=True)


def _late(factors):
    """The *Rentenfaktoren*, which stop at 75, with one at the last age of mortality."""
    return pd.concat([factors, factors[factors["age"] == 75].assign(age=121)],
                     ignore_index=True)


def _extremes():
    """The longest frames the contract allows: from 18 through 121, on an *Aufschubzeit*
    that runs to the last age, with the survivor's annuity, and on one that ends at 60, with
    both options; each issued at the valuation date and 120 months after it."""
    table = CASES.committed()
    late = table.loc[[12]].assign(entry_age=18, ret_age=121, guarantee_period_y=0)
    soon = table.loc[[3]].assign(entry_age=18, ret_age=60, guarantee_period_y=20)
    rows = pd.concat([late, soon, late.assign(duration_mth=-120),
                      soon.assign(duration_mth=-120)])
    return (rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")),
            {"mort_table.csv": _young, "rentenfaktor_table.csv": _late})


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


# ---------------------------------------------------------------------------
# The splice's inputs


def _uneven(rates):
    """The surplus path of the splice: no two valuation years alike, so that a rate read a
    year early or late shows; declared in some years below every guarantee; and at an end in
    year 60, whose rates the later years take."""
    rates = rates[rates["t"] <= 60]
    return rates.assign(decl_rate=0.004 + 0.0017 * ((7 * rates["t"]) % 23),
                        ann_bonus_rate=0.002 + 0.0009 * ((5 * rates["t"]) % 19))


def _uneven_behaviour(rates):
    """The behaviour of the splice: no two policy years alike, and an end in year 30."""
    rates = rates[rates["dur"] <= 30]
    return rates.assign(bf_rate=0.01 + 0.004 * ((5 * rates["dur"]) % 11),
                        zuz_take_up=0.5 + 0.03 * ((3 * rates["dur"]) % 13))


def _level_costs(charges):
    """The tariffs with unit costs that do not inflate, whose two clocks part on a policy in
    force (D7); and the older one, which S's points in force are on, without the renewal
    commission S leaves out of their first month
    (:func:`test_the_first_month_of_a_policy_in_force_pays_its_renewal_commission`)."""
    renewal = charges["comm_renew_rate"].where(charges["tariff_id"] != "de_basis_zill40",
                                               0.0)
    return charges.assign(expense_infl=0.0, comm_renew_rate=renewal)


def _moved(rates, scenario, years):
    """``scenario`` as a policy finds it ``years`` valuation years after S's first, or,
    below 0, that many before it: row ``v`` is S's row ``v + years``, held at the path's
    ends as S holds it.

    A row restated from S's month ``d`` has ``d // 12`` whole years of the path behind it.
    One issued ``k`` months later is credited its first policy year in month ``k + 11``, of
    valuation year ``ceil(k / 12)``, where S reads row 0: ``-k // 12`` is less by that
    ceiling.
    """
    was = rates[rates["scenario_id"] == scenario].set_index("t").sort_index()
    last = int(was.index.max())
    now = range(last + max(-years, 0) + 1)
    rows = was.loc[[min(max(v + years, 0), last) for v in now]].reset_index(drop=True)
    return rows.assign(scenario_id=f"{scenario}{years:+d}", t=list(now))


def _own_paths(table):
    """The splice's table and surplus paths on the valuation clock (DELIB-SEC-PLAN.md §4).

    S reads its path by the year counted from its own month 0 and this model by the year
    counted from the valuation date, so a row restated in force and one issued later each
    read S's path moved by their ``source_mth``: :func:`_moved`.
    """
    years = table["source_mth"] // 12
    ids = [scenario if move == 0 else f"{scenario}{move:+d}"
           for scenario, move in zip(table["surplus_scenario_id"], years)]
    moves = sorted({(scenario, int(move)) for scenario, move
                    in zip(table["surplus_scenario_id"], years) if move != 0})
    def paths(rates):
        rates = _uneven(rates)
        return pd.concat([rates, *(_moved(rates, *move) for move in moves)],
                         ignore_index=True)
    return table.assign(surplus_scenario_id=ids), {SURPLUS: paths}


# ---------------------------------------------------------------------------
# What the tests every SEC model takes need to know of this one

NUMBER, ABOVE_0 = "a number, 0 or more", "a number above 0"
SHARE, YEARS = "a number from 0 to 1", "a whole number of years, 0 or more"
PAST_1 = math.nextafter(1.0, 2.0)
ACCOUNTS = ("av_pp_init", "av_pu_pp_init")
PAYMENT = ("ann_pp_init", "pols_gtd_init")
WRITTEN = ("beitragssumme_pp_init", "prem_freq_load_init", "rf_option_factor_init")
STATE = ("pols_paidup_init", *ACCOUNTS, *PAYMENT, *WRITTEN)
PREMIUM = ("prem_base_pp", "prem_mode", "prem_dyn_rate", "zuzahlung_pp",
           "zuzahlung_end_dur", "buz_prem_share", "prem_freq_load_init")
UP_TO_67 = [1, 2, 3, 4, 5, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20, 21, 23, 24]


def _blank(*columns):
    """``{column: None}``: what an extract leaves out."""
    return dict.fromkeys(columns)


FULL = frozenset({
    (1, 1), (1, 12), (1, 923), (2, 383), (2, 700), (3, 227), (3, 229), (4, 179), (4, 180),
    (4, 298), (5, 60), (5, 107), (5, 108), (6, 1), (6, 35), (7, 203), (7, 204), (8, 12),
    (8, 647), (9, 5), (9, 863), (10, 444), (10, 445), (11, 299), (11, 300), (12, 60),
    (12, 419), (12, 420), (13, 251), (13, 600), (101, 12), (101, 155), (102, 48),
    (102, 107), (103, 204), (103, 443), (104, 24), (104, 35), (105, 36), (105, 37),
    (2, -40), (12, -11), (104, -12)})

CASES = Cases(
    sec=SEC,
    edits={SURPLUS: _uneven, BEHAVIOUR: _uneven_behaviour, CHARGES: _level_costs},
    sec_inputs=_own_paths,
    policy_years="k",
    # A year's row totals what is left of the year under way, and S numbers its years from
    # its own month 0.
    annual=frozenset({"result_cf_annual", "result_pols"}),
    # Branches S's own points leave.  101: in force with both options and a Zuzahlung.
    # 102: an Einmalbeitrag with the survivor's rider and Zuzahlungen of its own.  103: all
    # paid up, with both options.  104: a Rentenbeginn inside the Zillmerung's five years.
    # 105: in force with three of the five instalments still to come.
    variants={101: (6, {"policy_id": "DE-BAS-V101", "surv_annuity_rate": 0.6,
                        "guarantee_period_y": 10, "zuzahlung_pp": 2500.0,
                        "zuzahlung_end_dur": 19}),
              102: (5, {"policy_id": "DE-BAS-V102", "surv_annuity_rate": 0.6,
                        "zuzahlung_pp": 3000.0, "zuzahlung_end_dur": 4}),
              103: (7, {"policy_id": "DE-BAS-V103", "surv_annuity_rate": 0.6,
                        "guarantee_period_y": 20}),
              104: (4, {"policy_id": "DE-BAS-V104", "entry_age": 64,
                        "surv_annuity_rate": 0.6}),
              105: (6, {"policy_id": "DE-BAS-V105", "conclusion_year": 2024,
                        "duration_init": 2, "ret_age": 67, "av_pp_init": 4200.0})},
    splices=((1, 11), (1, 59), (1, 60), (1, 125), (1, 263), (1, 264), (1, 265), (2, 12),
             (3, 100), (3, 228), (4, 181), (4, 250), (4, 299), (4, 300), (5, 30), (6, 13),
             (6, 36), (7, 100), (8, 7), (9, 500), (11, 250), (12, 300), (101, 11),
             (101, 100), (102, 20), (103, 50), (103, 300), (104, 18), (104, 36), (105, 5),
             *sorted(case for case in FULL if case[1] > 0)),
    futures=((1, 1), (4, 7), (5, 13), (3, 120), (102, 3),
             *sorted((p, -k) for p, k in FULL if k < 0)),
    full=FULL,
    coded={"pols_if_at": ("BEF_DECR", "AFT_DEATH", "AFT_FREEZE"),
           "claims": ("DEATH", "ANNUITY", "SURVIVOR")},
    # S counts these from its own month 0, or prices a conversion a policy in payment has
    # behind it: test_every_date_and_a_conversion_ahead_are_s_s compares them.
    splice_exempt=frozenset({"proj_len_y", "ret_y", "proj_year", "rentenfaktor_curr",
                             "rentenfaktor_applied", "fund_at_conv"}),
    # What a policy year takes as it opens, and the balances before it, are behind a
    # valuation date inside the year; and the funds of the year are weighted by the policies
    # in force then, not by those of the anniversary.
    # test_the_policy_year_under_way_has_had_its_contribution_and_its_charges holds both.
    year_exempt=frozenset({
        "prem_pp", "prem_total_pp", "zuz_pp", "alpha_amort_pp", "alpha_zuz_pp",
        "unit_cost_pp", "prem_to_av_pp", "av_pp", "av_pp_at", "av_pu_at", "av_at", "av"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_gtd_init", "pols_new_biz", "pols_if",
        "pols_if_at", "pols_paying", "pols_paidup", "pols_death", "pols_death_paying",
        "pols_death_paidup", "pols_freeze", "pols_gtd", "premiums", "zuzahlungen", "claims",
        "expenses", "commissions", "net_cf", "liability_cf", "av_pu_at", "av_at", "av",
        "fund_at_conv"}),
    count_columns=("policy_count", "pols_gtd_init"),
    valuation_clock=("proj_year", "inflation_factor"),
    held=(("option_table.csv", lambda t: t.assign(factor=t["factor"] * 0.99),
           ("prem_freq_load", "rf_option_factor", "rentenfaktor_applied",
            ("prem_pp", (18,)))),),
    # Three quarters of a block all paid up would need the account of its paying policies;
    # and point 16 is the first with an instalment of its Zillmerung to come.
    moves={"pols_paidup_init": (14, 0.25), "beitragssumme_pp_init": (16, 120_000.0)},
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": (YEARS, (-1,)),
        "ret_age": ("a whole number of years above entry_age", (35, 0, -1)),
        "guarantee_period_y": (YEARS, (-1,)),
        "conclusion_year": ("a whole number from 1900 to 2200", (1899, 2201)),
        "pols_paidup_init": (SHARE, (-0.1, PAST_1, 30.0)),
        "av_pp_init": ("a number other than 0", (0.0,)),
        "av_pu_pp_init": ("a number other than 0", (0.0,)),
        "ann_pp_init": (ABOVE_0, (0.0, -1.0)),
        "pols_gtd_init": (NUMBER, (-0.5,)),
        "prem_freq_load_init": ("a number from 0.5 to 1.5",
                                (0.0, 0.05, 1.501, 105.0)),
        "rf_option_factor_init": ("a number from 0.5 to 1", (0.0, 0.005, PAST_1, 99.5)),
        "prem_base_pp": (ABOVE_0, (0.0, -1.0)),
        "prem_dyn_rate": ("a number from 0 to 0.2", (-0.01, 0.2001, 1.0)),
        "zuzahlung_end_dur": (YEARS, (-1,)),
        "zuzahlung_pp": (NUMBER, (-1.0,)),
        "buz_prem_share": ("a number from 0 to below 1", (-0.1, 1.0, 49.0)),
        "gtd_rate": ("a number from 0 to 0.1", (-0.01, 0.1001, 0.25, 2.25)),
        "surv_annuity_rate": (SHARE, (-0.1, PAST_1, 60.0)),
        "rentenfaktor_gtd": (ABOVE_0, (0.0, -28.0)),
    },
    read_on={"pols_paidup_init": (6, 7), "av_pp_init": (6, 14), "av_pu_pp_init": (7, 14),
             "ann_pp_init": (8, 18), "pols_gtd_init": (18, 19),
             "prem_freq_load_init": (6, 14), "rf_option_factor_init": (6, 7),
             "zuzahlung_pp": (1, 3)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in STATE),
        ("no Beitragssumme", lambda t: t.drop(columns="beitragssumme_pp_init"),
         f"{FILE} has no beitragssumme_pp_init column"),
        ("a share past Rentenbeginn that is none", put(18, pols_paidup_init=37.0),
         f"{FILE}: pols_paidup_init must be a number from 0 to 1; it is not at point_id "
         "[18]"),
        ("a paid Einmalbeitrag given as beitragsfrei",
         lambda t: put(20, pols_paidup_init=1.0, av_pu_pp_init=t.at[20, "av_pp_init"])(t),
         f"{FILE}: pols_paidup_init must be 0 before Rentenbeginn where prem_form is "
         "single; it is not at point_id [20]"),
        *((f"an annuity {when} its Rentenbeginn", put(label, ann_pp_init=5.0),
           f"{FILE}: ann_pp_init must be 0 up to Rentenbeginn, duration_mth 12 * (ret_age "
           f"- entry_age); it is not at point_id [{label}]")
          for when, label in (("before", 14), ("on", 15))),
        *((f"continuations {when}", put(label, **values),
           f"{FILE}: pols_gtd_init must be 0 where no Rentengarantiezeit runs; it is not "
           f"at point_id [{label}]")
          for when, label, values in (
              ("before Rentenbeginn", 14, {"pols_gtd_init": 0.1}),
              ("without a guarantee", 22, {"pols_gtd_init": 0.1}),
              ("past the guarantee", 18, {"duration_mth": 300}))),
        ("a premium form that is neither", put(5, prem_form="flexibel"),
         f"{FILE}: prem_form must be regular or single; it is not at point_id [5]"),
        ("a Zahlweise with no factor", put(3, prem_mode="weekly"),
         "option_table.csv has no factor for the prem_mode of point_id [3]"),
        ("a guarantee with no factor", put(4, guarantee_period_y=15),
         "option_table.csv has no factor for the guarantee_period_y of point_id [4]"),
        ("a survivor's annuity with no factor", put(3, surv_annuity_rate=0.5),
         "option_table.csv has no factor for the surv_annuity_rate of point_id [3]"),
        ("a tariff with no row", put(5, tariff_id="de_basis_zill15"),
         "charge_table.csv has no tariff for the tariff_id of point_id [5]"),
        ("a behaviour table with no rows", put(3, beh_table_id="low"),
         "behaviour_table.csv has no table for the beh_table_id of point_id [3]"),
        ("a surplus scenario with no rows", put(5, surplus_scenario_id="mid"),
         "surplus_table.csv has no scenario for the surplus_scenario_id of point_id [5]"),
        ("Rentenfaktoren guaranteed on 1,000 euros and for a year",
         lambda t: put(14, rentenfaktor_gtd=336.0)(put(6, rentenfaktor_gtd=2.6)(t)),
         f"{FILE}: rentenfaktor_gtd must be from a third of the rf_curr of its ret_age to "
         "three times it; it is not at point_id [6, 14]"),
        ("a Rentenfaktor scenario with no rows", put(5, rf_scenario_id="mid"),
         "rentenfaktor_table.csv has no factor for the rf_scenario_id and ret_age of "
         "point_id [5]"),
    ),
    tables=(
        ("mortality without its improvement", "mort_table.csv",
         lambda t: t.drop(columns="trend"), "mort_table.csv has no trend column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", "mort_table.csv", _cell("qx", PAST_1, 8),
         "mort_table.csv: qx must be a number from 0 to 1; it is not on line [8]"),
        ("an improvement in per cent", "mort_table.csv", _cell("trend", 1.5, 9),
         "mort_table.csv: trend must be a number from -0.5 to 0.5; it is not on line [9]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages must run without a gap or a repeat"),
        ("mortality that starts at 41", "mort_table.csv", lambda t: t[t["age"] > 40],
         "point_id 2: mort_table.csv has no rate at age 35"),
        ("mortality that stops at 66", "mort_table.csv", lambda t: t[t["age"] <= 66],
         "point_id 1: ret_age 67 is above the last age of mort_table.csv, 66"),
        ("mortality that runs to 122", "mort_table.csv",
         lambda t: pd.concat([t, t.tail(1).assign(age=122)]),
         "mort_table.csv runs to attained age 122, above omega_age_max, 121"),
        ("surplus without its uplift", SURPLUS, lambda t: t.drop(columns="ann_bonus_rate"),
         "surplus_table.csv has no ann_bonus_rate column"),
        ("a blank surplus scenario", SURPLUS, _cell("scenario_id", None),
         "surplus_table.csv: scenario_id must be given; it is not on line [2]"),
        ("a declaration in per cent", SURPLUS, _cell("decl_rate", 0.9, 4),
         "surplus_table.csv: decl_rate must be a number from 0 to 0.2; it is not on line "
         "[4]"),
        ("an uplift below 0", SURPLUS, _cell("ann_bonus_rate", -0.01, 5),
         "surplus_table.csv: ann_bonus_rate must be a number from 0 to 0.2; it is not on "
         "line [5]"),
        ("an uplift in per cent", SURPLUS, _cell("ann_bonus_rate", 1.0, 6),
         "surplus_table.csv: ann_bonus_rate must be a number from 0 to 0.2; it is not on "
         "line [6]"),
        ("a declaration missing", SURPLUS, lambda t: t.drop(index=5),
         "surplus_table.csv: the years t of scenario base must run from 0 without a gap or "
         "a repeat"),
        ("Rentenfaktoren without their column", "rentenfaktor_table.csv",
         lambda t: t.drop(columns="rf_curr"), "rentenfaktor_table.csv has no rf_curr "
                                              "column"),
        ("a blank Rentenfaktor scenario", "rentenfaktor_table.csv",
         _cell("rf_scenario_id", None),
         "rentenfaktor_table.csv: rf_scenario_id must be given; it is not on line [2]"),
        ("a Rentenfaktor age past 150", "rentenfaktor_table.csv", _cell("age", 151, 3),
         "rentenfaktor_table.csv: age must be a whole number from 0 to 150; it is not on "
         "line [3]"),
        ("a Rentenfaktor of nothing", "rentenfaktor_table.csv", _cell("rf_curr", 0.0, 4),
         "rentenfaktor_table.csv: rf_curr must be a number above 0; it is not on line [4]"),
        ("a Rentenfaktor age twice", "rentenfaktor_table.csv",
         lambda t: pd.concat([t, t.head(1)]),
         "rentenfaktor_table.csv: age must be new to its scenario; it is not on line [34]"),
        ("Rentenfaktoren that stop at 66", "rentenfaktor_table.csv",
         lambda t: t[t["age"] <= 66],
         "rentenfaktor_table.csv has no factor for the rf_scenario_id and ret_age of "
         f"point_id {UP_TO_67}"),
        ("charges without their column", CHARGES, lambda t: t.drop(columns="gamma_av"),
         "charge_table.csv has no gamma_av column"),
        ("a blank tariff", CHARGES, _cell("tariff_id", None),
         "charge_table.csv: tariff_id must be given; it is not on line [2]"),
        ("a tariff twice", CHARGES, lambda t: pd.concat([t, t.head(1)]),
         "charge_table.csv: tariff_id must be new to the file; it is not on line [4]"),
        ("a charge in per cent", CHARGES, _cell("beta_prem", 7.5),
         "charge_table.csv: beta_prem must be a number from 0 to 1; it is not on line [2]"),
        ("a unit cost below 0", CHARGES, _cell("unit_cost_pp", -36.0, 3),
         "charge_table.csv: unit_cost_pp must be a number, 0 or more; it is not on line "
         "[3]"),
        ("an inflation in per cent", CHARGES, _cell("expense_infl", 1.0),
         "charge_table.csv: expense_infl must be a number from -0.2 to 0.2; it is not on "
         "line [2]"),
        ("a reserve charge in per cent", CHARGES, _cell("gamma_av", 0.35, 3),
         "charge_table.csv: gamma_av must be a number from 0 to 0.1; it is not on line "
         "[3]"),
        ("charges that take more than a Zuzahlung", CHARGES, _cell("alpha_zuz_rate", 0.93),
         "charge_table.csv: alpha_zuz_rate must be at most what beta_prem leaves of a "
         "Zuzahlung; it is not on line [2]"),
        ("behaviour without its take-up", BEHAVIOUR,
         lambda t: t.drop(columns="zuz_take_up"),
         "behaviour_table.csv has no zuz_take_up column"),
        ("a blank behaviour table", BEHAVIOUR, _cell("beh_table_id", None),
         "behaviour_table.csv: beh_table_id must be given; it is not on line [2]"),
        ("a Beitragsfreistellung in per cent", BEHAVIOUR, _cell("bf_rate", 4.0),
         "behaviour_table.csv: bf_rate must be a number from 0 to 1; it is not on line "
         "[2]"),
        ("a take-up below 0", BEHAVIOUR, _cell("zuz_take_up", -0.1, 3),
         "behaviour_table.csv: zuz_take_up must be a number from 0 to 1; it is not on line "
         "[3]"),
        ("a year of behaviour missing", BEHAVIOUR, lambda t: t.drop(index=0),
         "behaviour_table.csv: the policy years dur of table base must run from 1 without "
         "a gap or a repeat"),
        ("options without their factor", "option_table.csv",
         lambda t: t.drop(columns="factor"), "option_table.csv has no factor column"),
        ("a blank option", "option_table.csv", _cell("option_id", None),
         "option_table.csv: option_id must be given; it is not on line [2]"),
        ("a blank key", "option_table.csv", _cell("option_key", None, 3),
         "option_table.csv: option_key must be given; it is not on line [3]"),
        ("a key twice", "option_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "option_table.csv: option_key must be new to its option; it is not on line [11]"),
        ("a surcharge in per cent", "option_table.csv", _cell("factor", 105.0, 5),
         "option_table.csv: factor must be a number from 0.5 to 1.5; it is not on line "
         "[5]"),
        ("a surcharge given as a rate", "option_table.csv", _cell("factor", 0.05, 5),
         "option_table.csv: factor must be a number from 0.5 to 1.5; it is not on line "
         "[5]"),
    ),
    not_issued=(
        ("a life under 18", 1, {"entry_age": 17},
         "entry_age 17 is below entry_age_min, 18"),
        ("a Rentenbeginn past the last age", 1, {"ret_age": 122},
         "ret_age 122 is above the last age of mort_table.csv, 121"),
        ("in force past the table", 22, {"duration_mth": 864},
         "duration_mth 864 is at or past the end of the mortality table, policy month 864"),
        ("a Rentengarantiezeit of ten years in months", 18, {"guarantee_period_y": 120},
         "guarantee_period_y 120 runs past the last age of mort_table.csv, 121"),
        *((f"a Zillmerung under way on {what}", label, {"beitragssumme_pp_init": value},
           "beitragssumme_pp_init must be a number above 0 while the Zillmerung runs")
          for what, label, value in (("no sum", 20, None), ("a sum of 0", 16, 0.0),
                                     ("a sum without end", 16, math.inf))),
        *((f"a Zillmerung under way on {what}", 16, values,
           "beitragssumme_pp_init must be from a tenth to ten times prem_base_pp over "
           "the years to Rentenbeginn")
          for what, values in (
              ("a year's Beitrag for the sum", {"beitragssumme_pp_init": 3000.0}),
              ("the sum for a year's Beitrag", {"prem_base_pp": 157_508.28}),
              ("a monthly instalment for a year's Beitrag", {"prem_base_pp": 250.0}))),
    ),
    # New business; in force before Rentenbeginn, mid-year, on an anniversary, all paid up
    # and on the day of the conversion; an annuity in its guarantee, and one past any; the
    # Einmalbeitrag; and a policy still to be issued.
    sampled=(1, 5, 7, 8, 14, 15, 16, 17, 18, 24),
    unread=(
        ("the opening columns of new business", 3, {}, _blank(*STATE)),
        ("the Zahlweise and the Dynamik of an Einmalbeitrag", 5, {},
         _blank("prem_mode", "prem_dyn_rate", "beh_table_id", "zuzahlung_pp")),
        ("a Zuzahlung nobody plans", 2, {}, _blank("zuzahlung_pp")),
        ("the paid-up account of a point without a paid-up policy", 6, {},
         _blank("av_pu_pp_init", *PAYMENT)),
        ("the premium of a point all paid up", 7, {},
         _blank(*PREMIUM, "prem_form", "av_pp_init", "beitragssumme_pp_init",
                "beh_table_id", *PAYMENT)),
        ("the Zahlweise of a policy in force, and the sum of a Zillmerung past", 14, {},
         _blank("prem_mode", "beitragssumme_pp_init", *PAYMENT)),
        ("the premium of the last policy year before Rentenbeginn", 21, {},
         _blank(*PREMIUM)),
        ("the premium, the interest and the rider on the day of the conversion", 15, {},
         _blank(*PREMIUM, "prem_form", "beh_table_id", "gtd_rate", "surv_annuity_rate")),
        ("the paid-up account on the day of the conversion, where every policy paid", 15,
         {"pols_paidup_init": 0.0}, _blank("av_pu_pp_init")),
        ("which premium it was on the day of the conversion", 15, {},
         {"prem_form": "single"}),
        ("an Einmalbeitrag paid", 20, {}, _blank(*PREMIUM[:4], *PREMIUM[5:])),
        ("the sum of its Zillmerung after the last instalment", 20, {"duration_mth": 49},
         _blank("beitragssumme_pp_init")),
        ("the Aufschubphase of an annuity in payment", 22, {},
         _blank(*PREMIUM, *ACCOUNTS, *WRITTEN, "prem_form", "beh_table_id", "gtd_rate",
                "surv_annuity_rate", "rentenfaktor_gtd", "rf_scenario_id",
                "pols_gtd_init")),
    ),
    past="the end of the mortality table",
    text_columns=("policy_id", "sex", "prem_form", "prem_mode", "tariff_id",
                  "beh_table_id", "surplus_scenario_id", "rf_scenario_id"),
    sizes=_sizes,
    extremes=_extremes,
    stale=("mort_be_factor", 1.0, "pols_if", [120]),
)


@pytest.fixture(autouse=True)
def released(request):
    """Release what a test has compared with S, once it has run.

    A frame here runs to 1,104 months, so a point compared whole holds about 50 MB, and the
    splice's rows would take the module past four gigabytes.  The committed points, which
    many tests read, stay, and so do the S points of the splice, which one row after another
    is compared with.
    """
    held = [request.getfixturevalue(name) for name in ("s_model", "spliced")
            if name in request.fixturenames]
    yield
    for model in held:
        getattr(model, "sec", model).Projection.clear_items()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The opening state and what follows it, against a projection written from the notes


def _basis(row, **then):
    """What the input files hold for one contract, as the notes read them, with ``then`` in
    place of its own: the *Beitragssumme* its *Zillmerung* was struck on, of the one its
    contributions add up to; the two factors of *option_table.csv*, the *aktueller
    Rentenfaktor* and the best-estimate factor on mortality; the *Stückkosten*, the declared
    rate and the *Überschussrente* uplift by valuation year; and the *Beitragsfreistellung*
    and the take-up of the *Zuzahlung* by policy year."""
    def read(name, *keys):
        return pd.read_csv(CASES.folder / f"{name}.csv").set_index(list(keys))
    fee = read("charge_table", "tariff_id").loc[row["tariff_id"]]
    factor = read("option_table", "option_id", "option_key")["factor"]
    path, behaviour = read("surplus_table", "t"), read("behaviour_table", "dur")
    regular = row["prem_form"] == "regular"
    return {
        "fee": fee, "struck": lambda s: s,
        "load": factor["prem_mode", row["prem_mode"]] if regular else 1.0,
        "option": (factor["guarantee_period", str(row["guarantee_period_y"])]
                   * factor["survivor", f"{row['surv_annuity_rate']:.2f}"]),
        "curr": read("rentenfaktor_table", "rf_scenario_id", "age").loc[
            (row["rf_scenario_id"], row["ret_age"]), "rf_curr"],
        "be": 0.85,
        "unit": lambda v: fee["unit_cost_pp"] * (1.0 + fee["expense_infl"]) ** v,
        "decl": lambda v: path.at[min(v, 94), "decl_rate"],
        "bonus": lambda v: path.at[min(v, 94), "ann_bonus_rate"],
        "bf": lambda y: behaviour.at[min(y + 1, 95), "bf_rate"] if regular else 0.0,
        "take": lambda y: behaviour.at[min(y + 1, 95), "zuz_take_up"],
        **then}


def _by_hand(row, d, **then):
    """One policy of ``row``'s contract from its issue, month by month, and what
    ``result_cf`` must say of it from policy month ``d``, the valuation date, on:
    ``(the opening columns, the frame)``.

    Written from the notes and from neither model.  The months before the valuation date run
    on ``then``, where it says something else than today's basis, the ones from it on
    today's, its two clocks as the page has them.  Every policy that goes *beitragsfrei*
    keeps the account it left with: what the model carries as an average is a sum here.
    """
    mort = pd.read_csv(CASES.folder / "mort_table.csv").set_index("age")
    today, was = _basis(row), _basis(row, **then)
    fee, single = today["fee"], row["prem_form"] == "single"
    deferred = int(row["ret_age"] - row["entry_age"])
    growth, base = 1.0 + row["prem_dyn_rate"], row["prem_base_pp"]
    beitragssumme = was["struck"](base if single else math.fsum(
        base * growth ** u for u in range(deferred)))
    load, option = was["load"], was["option"]
    lives, share, account, frozen, annuity, running = 1.0, 1.0, 0.0, [], 0.0, 0.0
    opening, rows = None, []
    for m in range(12 * (122 - int(row["entry_age"]))):
        year, month = divmod(m, 12)
        t, end = m - d, 12 * year + 11 - d
        now, v = (was, year) if t < 0 else (today, t // 12)
        closing, w = (was, year) if end < 0 else (today, end // 12)
        reserve = share * account + math.fsum(n * a for n, a in frozen)
        if t == 0:
            block = math.fsum(n for n, _ in frozen)
            saving, paid = m <= 12 * deferred, m > 12 * deferred
            opening = {
                "policy_count": lives, "pols_paidup_init": block,
                "av_pp_init": account if saving else 0.0,
                "av_pu_pp_init": (reserve - share * account) / block
                if saving and block else 0.0,
                "ann_pp_init": annuity if paid else 0.0,
                "pols_gtd_init": running if paid else 0.0,
                "beitragssumme_pp_init": beitragssumme,
                "prem_freq_load_init": load, "rf_option_factor_init": option}
        age = int(row["entry_age"]) + year
        q = now["be"] * mort.at[age, "qx"] * (1.0 - mort.at[age, "trend"]) ** (
            row["conclusion_year"] + year - 2005)
        # The last age's deaths all fall in its last month.
        dead = lives * (1.0 - (1.0 - q) ** (1.0 / 12.0)) if age < 121 else (
            lives if month == 11 else 0.0)
        flow = dict.fromkeys(("premiums", "zuzahlungen", "claims_death", "claims_annuity",
                              "claims_survivor", "expenses", "commissions"), 0.0)
        flow["pols_if"], flow["pols_paying"] = lives, lives * share
        inflated = (1.0 + fee["expense_infl"]) ** (t // 12) / 12.0
        if m == 0:
            flow["expenses"] = fee["acq_expense_pp"]
            flow["commissions"] = fee["comm_init_rate"] * beitragssumme
        if year < deferred:
            if month == 0:
                premium = (base if year == 0 else 0.0) if single else base * growth ** year
                topped = (row["zuzahlung_pp"] * now["take"](year)
                          if year < row["zuzahlung_end_dur"] else 0.0)
                account += ((premium * load + topped) * (1.0 - fee["beta_prem"])
                            - fee["alpha_zuz_rate"] * topped - now["unit"](v))
                if year < 5:
                    account -= fee["zill_rate"] * beitragssumme / 5.0
                frozen = [(n, a - now["unit"](v)) for n, a in frozen]
                reserve = share * account + math.fsum(n * a for n, a in frozen)
                flow["premiums"] = premium * load * lives * share
                flow["zuzahlungen"] = topped * lives * share
                if m:
                    flow["commissions"] = fee["comm_renew_rate"] * (
                        flow["premiums"] + flow["zuzahlungen"])
            credit = 1.0 + max(row["gtd_rate"], closing["decl"](w)) - fee["gamma_av"]
            if row["surv_annuity_rate"] > 0.0:
                flow["claims_death"] = 0.55 * reserve * credit * dead
            flow["expenses"] += fee["maint_expense_pp"] * inflated * lives
            if month == 11:
                account, gone = account * credit, share * now["bf"](year)
                frozen = [(n, a * credit) for n, a in frozen] + [(gone, account)]
                share -= gone
        else:
            if m == 12 * deferred:
                annuity = (reserve * (1.0 + fee["terminal_bonus_rate"]) / 10_000.0 * option
                           * 12.0 * max(row["rentenfaktor_gtd"], now["curr"]))
            flow["claims_annuity"] = annuity / 12.0 * lives
            flow["claims_survivor"] = annuity / 12.0 * running
            flow["expenses"] += fee["annuity_admin_pp"] * inflated * (lives + running)
            guaranteed = m + 1 < 12 * (deferred + row["guarantee_period_y"])
            running = running + 0.55 * dead if guaranteed else 0.0
            if month == 11:
                annuity *= 1.0 + closing["bonus"](w)
        lives -= dead
        if t >= 0:
            rows.append(flow)
    frame = pd.DataFrame(rows)
    frame["net_cf"] = frame["premiums"] + frame["zuzahlungen"] - frame[
        ["claims_death", "claims_annuity", "claims_survivor", "expenses", "commissions"]
    ].sum(axis=1)
    return opening, frame


def test_each_opening_column_is_what_the_contract_left_since_issue():
    """Every derived row's count and opening state is what a projection written from the
    notes, and from no model, leaves at its month.

    ``Basis_DE_S`` wrote the columns and this model reads them, so the two would agree on a
    column that means something else than its description.  This says what each one is: a
    share, an account a policy, an annuity a life, a count of annuities, a multiplier.
    """
    rows = CASES.of_kind("derived")
    assert len(rows) == 9
    for label, row in rows.iterrows():
        for column, want in _by_hand(row, int(row["source_mth"]))[0].items():
            assert row[column] == pytest.approx(want, rel=1e-10, abs=1e-12), (label, column)
    # The anchor after ten whole policy years: five at 4 per cent and five at 3.
    assert rows.at[14, "pols_paidup_init"] == pytest.approx(1.0 - 0.96 ** 5 * 0.97 ** 5)


def test_a_policy_is_projected_from_what_its_own_past_left(tmp_path):
    """A past that ran on another basis than today's: other declared rates and uplifts,
    other *Stückkosten*, freezes, take-ups and deaths, another surcharge, another price of
    the options and another *Rentenfaktor*; and a *Zillmerung* struck on more than the
    contributions still to come add up to, as where increases were declined.  Every cash
    flow from the valuation date on is what the projection written from the notes has.

    S's past is today's basis, so on every row S generates a model that rebuilt a policy's
    past from today's tables would agree with S, and with this one.
    """
    then = {"struck": lambda s: 1.25 * s, "load": 1.11, "option": 0.88, "curr": 41.0,
            "be": 1.3, "unit": lambda v: 21.0, "decl": lambda v: 0.045 - 0.001 * (v % 7),
            "bonus": lambda v: 0.03, "bf": lambda y: 0.07, "take": lambda y: 0.4}
    table = CASES.of_kind("derived")
    opened, frames = {}, {}
    for label, row in table.iterrows():
        # Nobody takes an Einmalbeitrag beitragsfrei.
        past = then if row["prem_form"] == "regular" else {**then, "bf": lambda y: 0.0}
        opened[label], frames[label] = _by_hand(row, int(row["duration_mth"]), **past)
    opened = pd.DataFrame.from_dict(opened, orient="index")
    for column in STATE:
        apart = (opened[column] / table[column] - 1.0).abs() > 0.03
        assert apart.any(), f"the past of no point departs from S's in {column}"
    given = table.assign(**opened)
    with reading(CASES.inputs(tmp_path, given), "own_past") as model:
        for label in given.index:
            p, want = point(model, label), frames[label]
            assert frame_mismatches(want, p.result_cf()[list(want.columns)], rtol=1e-10,
                                    atol=1e-12) == [], label
            assert p.check_pols_roll_fwd() and p.check_av_roll_fwd()


def test_the_year_before_an_anniversary_is_closed_in_what_a_policy_brings(tmp_path):
    """A policy two weeks before its tenth anniversary has 120 months begun, as it has on
    the day.  Month 0 is the anniversary's, so the policy brings what the year before
    leaves: its interest and its *Beitragsfreistellungen*, which on that valuation date are
    still to be made, and which no month here makes.

    An extract of the accounts as they stand gives 119 instead: month 0 closes the year, and
    from month 1 on every cash flow is the other's a month on.  So it is at a *Rentenbeginn*
    two weeks ahead, 264 months begun or 263.  Given as they stand at 264, the accounts
    convert without the year's interest.  An annuity in payment brings its uplift at 252: at
    251 month 0 would pay the instalment of the month under way again.
    """
    contracts, held = CASES.committed(), ("pols_paidup_init", *ACCOUNTS)
    credit, rows = 1.0 + 0.026 - 0.0035, []
    for label, d, rate in ((14, 120, 0.03), (14, 264, 0.02), (18, 252, 0.0)):
        closed, standing = (_by_hand(contracts.loc[label], m, decl=lambda v: 0.026)[0]
                            for m in (d, d - 1))
        share, av, frozen_av = (standing[column] for column in held)
        now = share + (1.0 - share) * rate
        if d == 252:
            assert closed["ann_pp_init"] == pytest.approx(1.01 * standing["ann_pp_init"])
        else:
            assert [closed[column] for column in held] == pytest.approx([
                now, av * credit, credit * (share * frozen_av + (now - share) * av) / now])
        rows += [(label, d, closed), (label, d - 1, standing)]
    as_they_stand = {column: rows[3][2][column] for column in held}
    rows.append((14, 264, {**rows[2][2], **as_they_stand}))
    table = pd.concat([put(label, duration_mth=d, **state)(contracts.loc[[label]])
                       for label, d, state in rows])
    table = table.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    level = {SURPLUS: lambda t: t.assign(decl_rate=0.026),
             CHARGES: lambda t: t.assign(expense_infl=0.0)}
    with reading(CASES.inputs(tmp_path, table, edits=level), "closing") as model:
        for closed in (1, 3, 5):
            cf, month_more = (point(model, label).result_cf()
                              for label in (closed, closed + 1))
            assert frame_mismatches(cf, month_more.iloc[1:].reset_index(drop=True),
                                    rtol=1e-12, atol=1e-12) == [], closed
            assert (month_more.loc[0, ["premiums", "zuzahlungen"]] == 0.0).all()
            assert (month_more.at[0, "claims_annuity"] > 0.0) == (closed == 5)
        assert point(model, 7).ann_mth_pp(0) == pytest.approx(
            point(model, 3).ann_mth_pp(0) / credit, rel=1e-13)


def test_a_monthly_payer_brings_the_whole_contribution_of_the_year_under_way(tmp_path):
    """A *Zahlweise* moves the amount of the *Beitrag* and not its day.  Five months into
    its second year, point 16's contract has the year's twelve instalments in its account,
    net of their charge, those still to fall due among them; and no month collects one
    before the next anniversary, month 7."""
    row = CASES.committed().loc[16]
    opened = _by_hand(row, 17)[0]
    twelve, struck = 3000.0 * 1.03 * 1.05, 0.025 * row["beitragssumme_pp_init"] / 5.0
    assert opened["av_pp_init"] == pytest.approx(
        row["av_pp_init"] + twelve * (1.0 - 0.075) - struck - 36.0 * 1.015, rel=1e-13)
    table = put(16, duration_mth=17, **opened)(CASES.committed().loc[[16]])
    with reading(CASES.inputs(tmp_path, table), "instalments") as model:
        cf = point(model, 16).result_cf()
        assert [t for t in range(20) if cf.at[t, "premiums"] > 0.0] == [7, 19]
        assert cf.at[7, "premiums"] == pytest.approx(
            twelve * 1.03 * cf.at[7, "pols_paying"], rel=1e-14)


def test_a_policy_stopped_in_its_first_year_is_what_a_hand_calculation_gives(tmp_path):
    """§ 165 VVG lets a policy stop at the end of its *Versicherungsperiode*, and § 12 VVG
    makes that a month where the *Beitrag* is calculated by the month.  Point 16's contract
    is eight months old, *beitragsfrei*, and has 1,500 euros.

    The first anniversary is month 4.  From there on each policy year takes the
    *Stückkosten*, 36 euros inflated from the valuation date; each ends on the declared
    rate, which is above the contract's 1 per cent, less 0.35 for the reserve charge; and
    month 376 converts what is there, 959.16 euros and 4 per cent on it, at today's 31.50:
    3.14 euros a month.
    """
    row = put(16, duration_mth=8, pols_paidup_init=1.0, av_pp_init=None,
              av_pu_pp_init=1500.0)(CASES.committed().loc[[16]])
    declared = pd.read_csv(CASES.folder / SURPLUS)["decl_rate"]
    fund = 1500.0
    for y in range(32):
        fund -= 36.0 * 1.015 ** (y - 1) if y > 0 else 0.0
        fund *= 1.0 + declared[y] - 0.0035
    with reading(CASES.inputs(tmp_path, row), "stopped") as model:
        p = point(model, 16)
        cf = p.result_cf()
        assert p.t_year(p.ret_y()) == 376 and (cf["pols_paying"] == 0.0).all()
        want = pd.DataFrame(0.0, index=cf.index, columns=cf.columns.drop(
            ["pols_if", "net_cf", "liability_cf"]))
        for t, lives in cf["pols_if"].items():
            euro = lives * 1.015 ** (t // 12)
            want.at[t, "expenses"] = (60.0 if t < 376 else 36.0) / 12.0 * euro
            if t >= 376:
                want.at[t, "claims_annuity"] = lives * (
                    1.04 * fund / 10_000.0 * 31.5 * 1.01 ** ((t - 376) // 12))
        assert frame_mismatches(want, cf[want.columns], rtol=1e-12, atol=0.0) == []
        assert (round(p.fund_at_conv_pp() / 1.04, 2), round(p.ann_mth_pp(376), 2)) == (
            959.16, 3.14)
        assert p.check_av_roll_fwd() and p.check_pols_roll_fwd()


def test_a_declined_increase_is_stated_by_the_contributions_to_come(tmp_path):
    """The page's restatement: a policy whose next *Beitrag* is ``P`` with its surcharge,
    falls due ``y`` whole years after its issue and grows by ``r`` a year from there has
    ``prem_dyn_rate`` ``r`` and ``prem_base_pp`` ``P / prem_freq_load_init / (1 + r) ** y``.

    Point 16 declines its first increase, so that its second year costs what its first did,
    3,150 euros with the surcharge.  Its *Zillmerung* runs on in the four instalments it was
    struck in, which the pair would make 3 per cent smaller.
    """
    given = CASES.committed().loc[[16]]
    row = given.loc[16]
    declined = put(16, prem_base_pp=3150.0 / row["prem_freq_load_init"] / 1.03)(given)
    with reading(CASES.inputs(tmp_path, declined), "declined") as model:
        p = point(model, 16)
        for y in range(1, 6):
            assert p.prem_pp(y) == pytest.approx(3150.0 * 1.03 ** (y - 1), rel=1e-14), y
        struck = math.fsum(3000.0 * 1.03 ** u for u in range(32))
        assert row["beitragssumme_pp_init"] == pytest.approx(struck, rel=1e-14)
        assert [p.alpha_amort_pp(y) for y in range(1, 6)] == pytest.approx(
            [0.025 * struck / 5.0] * 4 + [0.0], rel=1e-14)
        rebuilt = math.fsum(p.prem_base_pp(y) for y in range(32))
        assert rebuilt == pytest.approx(struck / 1.03, rel=1e-14)
        assert p.check_av_roll_fwd()


def test_a_contribution_cut_below_a_tenth_is_stated_on_a_tariff_of_its_own(tmp_path):
    """An instalment of the *Zillmerung* is a fifth of the rate times the sum, so a tariff
    of ten times the ``zill_rate`` charges the same on a tenth of the ``beitragssumme``.

    Point 16's *Beitrag* is cut from 3,000 euros to 150, and its sum is refused as twenty
    times the contributions to come.  On the tariff it still bears 787.54 euros a year.  Cut
    to 301 euros, inside the bound, it is taken either way and pays the same.
    """
    given = CASES.committed().loc[[16]]
    tariff, struck = given.at[16, "tariff_id"], given.at[16, "beitragssumme_pp_init"]
    rows = [put(16, prem_base_pp=base, **own)(given) for base in (301.0, 150.0)
            for own in ({}, {"tariff_id": "cut", "beitragssumme_pp_init": struck / 10.0})]
    table = pd.concat(rows).set_axis(pd.RangeIndex(1, 5, name="point_id"))

    def tariffs(t):
        own = t[t["tariff_id"] == tariff]
        return pd.concat([t, own.assign(tariff_id="cut", zill_rate=10 * own["zill_rate"])])
    with reading(CASES.inputs(tmp_path, table, edits={CHARGES: tariffs}), "cut") as model:
        as_is, stated, far, instead = (point(model, label) for label in table.index)
        assert frame_mismatches(as_is.result_cf(), stated.result_cf(), rtol=1e-13,
                                atol=1e-12) == []
        assert raised(far.proj_len) == (
            "ValueError: point_id 3: beitragssumme_pp_init must be from a tenth to ten "
            "times prem_base_pp over the years to Rentenbeginn")
        assert [round(instead.alpha_amort_pp(y), 2) for y in range(1, 6)] == [
            787.54, 787.54, 787.54, 787.54, 0.0]
        assert instead.check_av_roll_fwd() and instead.check_conversion()


def test_the_points_of_a_contract_pay_together_what_it_pays(tmp_path):
    """An increase on terms of its own is a point of its own, on a tariff that charges and
    costs nothing a policy.  Where its terms are the contract's, one point holds them both,
    so the two must pay what the one does.

    Here a third of point 16's contract, with a *Zuzahlung* and both options, is the second
    point, so that every flow is on.  Each counts the policy.
    """
    whole = put(16, zuzahlung_pp=900.0, zuzahlung_end_dur=8, guarantee_period_y=10,
                surv_annuity_rate=0.6)(CASES.committed().loc[[16]])
    amounts = ["prem_base_pp", "zuzahlung_pp", "beitragssumme_pp_init", *ACCOUNTS]
    first, increase = (whole.assign(**{c: share * whole[c] for c in amounts})
                       for share in (2 / 3, 1 / 3))
    table = pd.concat([whole, first, increase.assign(tariff_id="increase")])
    table = table.set_axis(pd.RangeIndex(1, 4, name="point_id"))

    def tariffs(t):
        return pd.concat([t, t[t["tariff_id"] == whole.at[16, "tariff_id"]].assign(
            tariff_id="increase", unit_cost_pp=0.0, maint_expense_pp=0.0,
            annuity_admin_pp=0.0)])
    counts = ["pols_if", "pols_paying"]
    with reading(CASES.inputs(tmp_path, table, edits={CHARGES: tariffs}), "parts") as model:
        one, *parts = (point(model, label).result_cf() for label in table.index)
        assert all(part[counts].equals(one[counts]) for part in parts)
        one, *parts = (cf.drop(columns=counts) for cf in (one, *parts))
        assert (one.abs().sum() > 0.0).all()
        assert frame_mismatches(parts[0] + parts[1], one, rtol=1e-12, atol=1e-9) == []


def test_an_older_book_widens_the_bounds_as_the_page_says(tmp_path):
    """A policy that entered at 16 and is 26 today takes ``entry_age_min`` alone; one that
    is 17 takes rows of *mort_table.csv* too; and a *Rentenbeginn* at 80 takes a row of
    *rentenfaktor_table.csv*."""
    book = CASES.committed().loc[[14]]
    ages = {"mort_table.csv": lambda t: pd.concat(
        [*(t.head(1).assign(age=age) for age in (17, 18, 19)), t])}
    factors = {"rentenfaktor_table.csv": lambda t: pd.concat(
        [t, t[t["age"] == 75].assign(age=80)])}

    def refusal(case, edits=None, refs=None, **values):
        inputs = CASES.inputs(tmp_path / case, book.assign(**values), edits=edits)
        with reading(inputs, "book", refs) as model:
            return raised(point(model, 14).result_cf)
    lower, young = {"entry_age_min": 16}, {"entry_age": 16, "duration_mth": 17}
    assert refusal("16", entry_age=16) == (
        "ValueError: point_id 14: entry_age 16 is below entry_age_min, 18")
    assert refusal("16-lower", refs=lower, entry_age=16) is None
    assert refusal("17", refs=lower, **young) == (
        "ValueError: point_id 14: mort_table.csv has no rate at age 17")
    assert refusal("17-rows", ages, lower, **young) is None
    assert refusal("80", ret_age=80) == (
        "ValueError: rentenfaktor_table.csv has no factor for the rf_scenario_id and "
        "ret_age of point_id [14]")
    assert refusal("80-row", factors, ret_age=80) is None


def test_an_immediate_annuity_in_payment_is_given_a_year_longer_in_force(tmp_path):
    """``ret_age`` is above ``entry_age``, which leaves out an annuity drawn from the month
    of its issue.  In payment it is given as concluded a year earlier: a year less in
    ``entry_age`` and ``conclusion_year`` and twelve months more in ``duration_mth`` leave
    its ages, its calendar years and its instalments where they are.

    Point 18 has drawn its annuity for 70 months, from 67, in 2041.  Given as an immediate
    one bought on that day, it pays what it pays.
    """
    drawn = CASES.committed().loc[[18]]
    assert drawn.at[18, "duration_mth"] == 12 * (67 - drawn.at[18, "entry_age"]) + 70
    immediate = drawn.assign(entry_age=67, conclusion_year=2041, duration_mth=70)
    earlier = immediate.assign(entry_age=66, conclusion_year=2040, duration_mth=82)
    with reading(CASES.inputs(tmp_path / "as_it_is", immediate), "immediate") as model:
        assert raised(model.Data.model_point_table) == (
            f"ValueError: {FILE}: ret_age must be a whole number of years above entry_age; "
            "it is not at point_id [18]")
    table = pd.concat([drawn, earlier]).set_axis(pd.RangeIndex(1, 3, name="point_id"))
    with reading(CASES.inputs(tmp_path / "stated", table), "immediate") as model:
        want, have = (point(model, label).result_cf() for label in (1, 2))
        assert want["claims_survivor"].iloc[49] > 0.0
        assert frame_mismatches(want, have, rtol=1e-13, atol=0.0) == []


def test_an_amount_far_from_the_model_s_own_number_is_refused_and_no_nearer_one(tmp_path):
    """A guaranteed *Rentenfaktor* is taken from a third of today's 31.50 € to three times
    it.  A *Beitragssumme* is taken from a tenth of 32 years of point 16's 3,000 € to ten
    times them with their *Dynamik*, 157,508.28 €; an *Einmalbeitrag* is its own sum,
    however far ahead *Rentenbeginn* is.  And a *Rentengarantiezeit* runs to the last month
    of the mortality table, 55 years from 67, before *Rentenbeginn* as after it."""
    table = CASES.committed()
    rows = [table.loc[[14]].assign(rentenfaktor_gtd=value)
            for value in (10.5, 94.5, 10.49, 94.51)]
    rows += [table.loc[[16]].assign(beitragssumme_pp_init=value)
             for value in (9600.0, 1_575_082.0, 9599.9, 1_575_083.0)]
    rows += [table.loc[[20]].assign(entry_age=40)]
    rows += [table.loc[[label]].assign(guarantee_period_y=years)
             for years in (55, 56) for label in (14, 18)]
    table = pd.concat(rows)
    table = table.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    with reading(CASES.inputs(tmp_path, table), "far") as model:
        assert raised(model.Data.rentenfaktor_curr).endswith("not at point_id [3, 4]")
        refused = {label: raised(point(model, label).proj_len) for label in table.index}
    far = ("beitragssumme_pp_init must be from a tenth to ten times prem_base_pp over the "
           "years to Rentenbeginn")
    late = "guarantee_period_y 56 runs past the last age of mort_table.csv, 121"
    assert {label: text for label, text in refused.items() if text} == {
        label: f"ValueError: point_id {label}: {text}"
        for label, text in ((7, far), (8, far), (12, late), (13, late))}


def test_a_number_nothing_asks_for_is_handed_on_as_given(tmp_path):
    """What a column holds on a point it is not asked of reaches no cash flow, whatever it
    is, and stands in ``Data`` as the file has it: a report that shows it shows that, and
    not a 0 nobody wrote.

    A *Rechnungszins* of 175 on an annuity in payment is credited by no account, and
    ``result_pols`` prints it.  Its share of *beitragsfreie* policies moves ``pols_paying``
    alone, and is 0 where it is blank.  ``prem_total_pp``, which stands in no report, is 0
    on a point that pays nothing, whatever its share of the BUZ says.
    """
    numbers = [*CASES.columns, "beitragssumme_pp_init"]
    cases = [(label, given, [c for c in unread if c not in PAYMENT])
             for case, label, given, unread in CASES.unread
             if label in (6, 7, 15, 22)]
    assert [label for label, *_ in cases] == [6, 7, 15, 15, 15, 22]
    rows = []
    for label, given, columns in cases:
        row = put(label, **given)(CASES.committed().loc[[label]])
        rows += [row, put(label, **dict.fromkeys(columns, 175.0))(row),
                 put(label, **dict.fromkeys(columns, "n. v."))(row)]
    rows.append(put(22, pols_paidup_init=None)(CASES.committed().loc[[22]]))
    table = pd.concat(rows).set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    with reading(CASES.inputs(tmp_path, table), "as_given") as model:
        for i, (label, _, columns) in enumerate(cases):
            was, number, text = (projection(model, 3 * i + j) for j in range(3))
            want = was.result_cf()
            assert number.result_cf().equals(want) and text.result_cf().equals(want), label
            for column in columns:
                if column in numbers:
                    got = model.Data.cells[column]()[3 * i:3 * i + 3]
                    assert got[1] == 175.0, (label, column)
                    # The one int among them has no NaN to hold.
                    assert (got[2] == 0 if column == "zuzahlung_end_dur"
                            else math.isnan(got[2])), (label, column)
        paid_up = projection(model, 3 + 2)
        assert math.isnan(paid_up.buz_prem_share())
        assert {paid_up.prem_total_pp(y) for y in range(paid_up.y_start(), 30)} == {0.0}
        assert set(projection(model, 3 * i + 1).result_pols()["cred_rate"]) == {175.0}
        cf = projection(model, 3 * i + 3).result_cf()
        assert cf["pols_paying"].equals(cf["pols_if"]) and label == 22
        assert cf.drop(columns="pols_paying").equals(want.drop(columns="pols_paying"))


# ---------------------------------------------------------------------------
# The two clocks, on a policy in force


def test_the_policy_year_under_way_has_had_its_contribution_and_its_charges(sec_model):
    """Point 14 is five months into its eleventh policy year: nothing of the year is billed
    or charged again, and what is to come of it falls at its end, in month 6.

    The account the point opens with takes the year's whole interest net of the reserve
    charge, 2.6 less 0.35 per cent, and the year's 2 per cent of *Beitragsfreistellungen*
    carry it into the paid-up block; month 7 pays the twelfth year's contribution.  Point
    20, midway through the third of the five years of its *Zillmerung*, has two instalments
    to come.
    """
    row, p = CASES.committed().loc[14], point(sec_model, 14)
    assert p.y_start() == 10 and p.is_opening_year(10) and not p.is_opening_year(11)
    for cell in ("prem_pp", "zuz_pp", "prem_total_pp", "alpha_amort_pp", "alpha_zuz_pp",
                 "unit_cost_pp", "prem_to_av_pp"):
        assert p.cells[cell](10) == 0.0, cell
    credit = 1.0 + 0.026 - 0.0035
    av, frozen_av, share = (row[c] for c in ("av_pp_init", "av_pu_pp_init",
                                             "pols_paidup_init"))
    for timing in (p.BEF_PREM, p.AFT_PREM):
        assert p.av_pp_at(10, timing) == av and p.av_pu_pp_at(10, timing) == frozen_av
    assert p.av_pp(11) == p.db_pp(10) == pytest.approx(av * credit, rel=1e-14)
    assert p.db_pu_pp(10) == pytest.approx(frozen_av * credit, rel=1e-14)
    now = share + (1.0 - share) * 0.02
    assert p.pols_paidup_share(11) == pytest.approx(now, rel=1e-14)
    assert p.av_pu_pp_at(11, p.BEF_PREM) == pytest.approx(
        (share * frozen_av + (1.0 - share) * 0.02 * av) * credit / now, rel=1e-13)
    assert [t for t in range(20) if p.pols_freeze(t) > 0.0] == [6, 18]
    cf = p.result_cf()
    assert [t for t in range(20) if cf.at[t, "premiums"] > 0.0] == [7, 19]
    assert [t for t in range(20) if cf.at[t, "zuzahlungen"] > 0.0] == [7, 19]
    assert cf.at[7, "premiums"] == pytest.approx(6000.0 * 1.02 ** 11 * p.pols_paying(7))
    p = point(sec_model, 20)
    assert p.is_opening_year(2) and p.alpha_total_pp() > 0.0
    assert [p.alpha_amort_pp(y) for y in range(7)] == [
        0.0, 0.0, 0.0, p.alpha_total_pp() / 5.0, p.alpha_total_pp() / 5.0, 0.0, 0.0]


def test_a_policy_year_is_credited_what_is_declared_for_the_month_it_ends_in(tmp_path):
    """Row ``v`` of the surplus path is valuation year ``v``, and a policy year is credited
    at its end: the year under way takes row 0, and so does one that begins on the valuation
    date; the first year of a policy issued three months later ends in valuation year 1.

    An annuity in payment holds to its next policy anniversary, month 2 of point 18, and
    rises there by row 0's uplift, a year later by row 1's.
    """
    path = {SURPLUS: lambda t: t.assign(decl_rate=0.05 + 0.001 * t["t"],
                                        ann_bonus_rate=0.02 + 0.001 * t["t"])}
    with reading(CASES.inputs(tmp_path, edits=path), "path") as model:
        for label, y, v in ((14, 10, 0), (14, 11, 1), (14, 21, 11), (16, 1, 0), (16, 2, 1),
                            (1, 0, 0), (1, 1, 1), (23, 0, 1), (23, 1, 2), (24, 0, 1)):
            p = point(model, label)
            assert p.decl_year(y) == v, (label, y)
            assert p.cred_rate(y) == pytest.approx(0.05 + 0.001 * v, rel=1e-14), (label, y)
            assert p.decl_rate(p.y_start() - 1) == 0.0
        p, paid = point(model, 18), CASES.committed().at[18, "ann_pp_init"] / 12.0
        for months, want in ((range(2), paid), (range(2, 14), paid * 1.02),
                             (range(14, 26), paid * 1.02 * 1.021)):
            for t in months:
                assert p.ann_mth_pp(t) == pytest.approx(want, rel=1e-14), t


def test_unit_costs_inflate_from_the_valuation_date_on_every_point(sec_model, tmp_path):
    """A policy in force and one issued now bear the same euros in the same month: the
    account's *Stückkosten* at the valuation year of the month they are struck in, and the
    insurer's own at that of every month.  The 250 euros of an acquisition are what the
    table says however late the issue, as in ``basiclife.BasicTerm_SE``: here in month
    30."""
    p = point(sec_model, 14)
    for y, factor in ((10, 0.0), (11, 1.0), (12, 1.015), (13, 1.015 ** 2)):
        assert p.unit_cost_pp(y) == pytest.approx(36.0 * factor, rel=1e-14), y
    assert point(sec_model, 1).unit_cost_pp(1) == pytest.approx(36.0 * 1.015, rel=1e-14)
    for label, amount in ((14, 60.0), (16, 60.0), (22, 36.0)):
        p = point(sec_model, label)
        for t in range(min(p.proj_len(), 30)):
            want = amount / 12.0 * 1.015 ** (t // 12) * p.pols_if(t)
            assert p.expenses(t) == pytest.approx(want, rel=1e-13), (label, t)
    late = put(1, duration_mth=-30)(CASES.committed().loc[[1]])
    with reading(CASES.inputs(tmp_path, late), "late") as model:
        p = point(model, 1)
        assert [p.expenses(t) for t in (29, 30, 31)] == pytest.approx(
            [0.0, 250.0 + 5.0 * 1.015 ** 2, 5.0 * 1.015 ** 2 * p.pols_if(31)], rel=1e-14)


def test_a_report_by_policy_year_opens_with_what_is_left_of_the_one_under_way(sec_model):
    """The two reports by policy year have a row for the year under way and one for each
    after it, numbered from issue.  A row's flows and movements are those of its months
    from the valuation date on; its counts and its rates stand at the first of them.

    S numbers its rows from its own month 0, so the splice leaves them to this test.
    """
    for label, y_first, months in ((14, 10, 7), (16, 1, 12), (18, 20, 2), (24, 0, 12)):
        p = point(sec_model, label)
        cf, annual, state = p.result_cf(), p.result_cf_annual(), p.result_pols()
        begins = [p.t_entry(), *range(p.t_entry() + months, p.proj_len(), 12)]
        years = range(y_first, y_first + len(begins))
        assert list(annual.index) == list(state.index) == list(years), label
        assert years[-1] == p.omega_age() - p.entry_age()
        for y, t, end in zip(years, begins, [*begins[1:], p.proj_len()]):
            rows, got = cf.loc[t:end - 1], state.loc[y]
            assert p.t_year(y) == t and p.duration(t) == p.duration(end - 1) == y
            for column in cf.columns:
                counts = column in ("pols_if", "pols_paying")
                want = rows[column].iloc[0] if counts else math.fsum(rows[column])
                assert close(annual.at[y, column], want), (label, y, column)
            assert (got["policy_year"], got["age"]) == (y + 1, p.entry_age() + y)
            for column in ("pols_if", "pols_paidup", "pols_gtd", "mort_rate", "ann_mth_pp"):
                assert got[column] == p.cells[column](t), (label, y, column)
            for column in ("pols_death", "pols_freeze"):
                want = math.fsum(p.cells[column](u) for u in range(t, end))
                assert close(got[column], want), (label, y, column)
            for column in ("cred_rate", "prem_pp", "zuz_pp", "prem_to_av_pp", "av_pp", "av",
                           "ann_pp"):
                assert got[column] == p.cells[column](y), (label, y, column)


# ---------------------------------------------------------------------------
# Rentenbeginn, on either side of the valuation date


def test_a_rentenbeginn_on_the_valuation_date_converts_in_month_0(sec_model):
    """Point 15 reaches 67 on the valuation date: it brings its accounts, converts them in
    month 0 with the *Schlussüberschussanteil*, at today's 31.50, and pays its first
    instalment there.  Point 21, in the last month of its deferment, converts a month on."""
    row, p = CASES.committed().loc[15], point(sec_model, 15)
    assert p.duration_mth(0) == p.ret_mth()
    share = row["pols_paidup_init"]
    fund = ((1.0 - share) * row["av_pp_init"] + share * row["av_pu_pp_init"]) * 1.04
    rente = fund / 10_000.0 * 31.5
    assert p.fund_at_conv() == pytest.approx(fund * row["policy_count"], rel=1e-14)
    assert p.ann_mth_pp(0) == pytest.approx(rente, rel=1e-13)
    assert p.ann_mth_pp(12) == pytest.approx(rente * 1.01, rel=1e-13)
    cf = p.result_cf()
    assert cf.at[0, "claims_annuity"] == pytest.approx(rente * row["policy_count"])
    assert (cf[["premiums", "zuzahlungen", "claims_death"]] == 0.0).all().all()
    p = point(sec_model, 21)
    assert p.ann_mth_pp(0) == 0.0 < p.ann_mth_pp(1)


def test_a_conversion_ahead_takes_today_s_rentenfaktor_and_the_option_as_written(tmp_path):
    """The *aktueller Rentenfaktor* is the insurer's at *Rentenbeginn*, so today's reaches a
    policy in force; the reduction for its options is the contract's own; and the guaranteed
    factor holds where today's is below it."""
    edits = {"rentenfaktor_table.csv": lambda t: t.assign(rf_curr=1.1 * t["rf_curr"]),
             "option_table.csv": lambda t: t.assign(factor=0.9 * t["factor"])}
    with reading(CASES.inputs(tmp_path, edits=edits), "factors") as model:
        for label, applied in ((17, 1.1 * 31.5 * 0.93), (21, 34.0), (3, 1.1 * 31.5
                                                                    * 0.9 * 0.93 * 0.9)):
            p = point(model, label)
            assert p.rentenfaktor_applied() == pytest.approx(applied, rel=1e-14), label
            assert p.ann_pp(p.ret_y()) == pytest.approx(
                p.fund_at_conv_pp() / 10_000.0 * applied * 12.0, rel=1e-14), label


def test_the_page_s_examples_are_the_model_s(sec_model, tmp_path):
    """What ``model-sec.md`` says today's tables reach, and what they do not, to the cent:
    the next *Beitrag* and the annuity a month at *Rentenbeginn*, on the tables as shipped
    and on each change of them the page makes."""
    def figures(p):
        due = [p.prem_pp(y) for y in range(p.y_start(), p.ret_y()) if p.prem_pp(y) > 0.0]
        return round(due[0], 2), round(p.ann_mth_pp(p.t_year(p.ret_y())), 2)
    assert {label: figures(point(sec_model, label)) for label in (3, 14, 17)} == {
        3: (7416.00, 539.39), 14: (7460.25, 642.33), 17: (8862.81, 546.40)}
    changes = (
        ("option_table.csv", lambda t: t.replace({"factor": {1.03: 1.02, 0.93: 0.92}}),
         {3: (7344.00, 529.36), 17: (8862.81, 546.40)}),
        (SURPLUS, lambda t: t.assign(decl_rate=t["decl_rate"] / 2.0),
         {14: (7460.25, 570.09)}),
        ("rentenfaktor_table.csv", lambda t: t.assign(rf_curr=0.9 * t["rf_curr"]),
         {14: (7460.25, 578.10)}),
        ("rentenfaktor_table.csv", lambda t: t.assign(rf_curr=0.8 * t["rf_curr"]),
         {14: (7460.25, 570.96)}))
    for i, (file, change, want) in enumerate(changes):
        folder = CASES.inputs(tmp_path / str(i), edits={file: change})
        with reading(folder, "page") as model:
            assert {label: figures(point(model, label)) for label in want} == want, file
    p = point(sec_model, 18)
    assert [round(p.ann_mth_pp(t), 2) for t in range(4)] == [449.76, 449.76, 454.26, 454.26]
    assert (round(p.pols_if(0), 4), round(p.pols_gtd(0), 4)) == (0.8946, 0.0241)
    assert [point(sec_model, label).proj_len() for label in (14, 23)] == [799, 927]


def test_each_input_does_to_a_policy_in_force_what_the_page_lists(tmp_path):
    """The page's three lists hold every column of the tables and, with the References it
    names after them, every Reference; and each, changed alone, moves the cash flows of a
    policy in force where the page says that it reaches it or rewrites its contract, and
    nowhere else.  What is new business's alone moves the same contract issued today.  The
    bounds move nothing, and ``ann_freq`` is refused by name on every point.

    The contract has all there is: both options, a *Zuzahlung*, and three instalments of its
    *Zillmerung* to come.  Beside it stands point 18, an annuity in its guarantee.  The
    mortality table ends at 80, to keep the frames short.
    """
    page = (CASES.folder / "model-sec.md").read_text(encoding="utf-8")
    section = page.split("**Input by input**")[1].split("\n## ")[0]
    lists, bounds = section.split("\n\n")[1:3]
    named = [re.findall(r"`(\w+)`", part) for part in (*lists.split("\n- "), bounds)]
    reaches, rewrites, alone, bounds = named
    keys = {"mort_table_file": ("sex", "age"), "surplus_file": ("scenario_id", "t"),
            "rentenfaktor_file": ("rf_scenario_id", "age"), "charge_file": ("tariff_id",),
            "behaviour_file": ("beh_table_id", "dur"),
            "option_file": ("option_id", "option_key")}
    row = put(16, entry_age=55, ret_age=65, conclusion_year=2024, zuzahlung_pp=1000.0,
              zuzahlung_end_dur=8, guarantee_period_y=10, surv_annuity_rate=0.6)(
                  CASES.committed().loc[[16]])
    opening = _by_hand(row.loc[16], 14)[0]
    table = pd.concat([row.assign(duration_mth=14, **opening), CASES.committed().loc[[18]],
                       row.assign(duration_mth=0, policy_count=1.0,
                                  **dict.fromkeys(STATE, 0.0))])
    table = table.set_axis(pd.RangeIndex(1, 4, name="point_id"))
    folder = CASES.inputs(tmp_path, table, edits={
        "mort_table.csv": lambda t: t[t["age"] <= 80]})
    with reading(folder, "inputs") as model:
        def frames():
            return [point(model, label).result_cf() for label in table.index]
        shipped = frames()
        assert (shipped[0].loc[:, ["claims_survivor", "zuzahlungen", "claims_death"]].sum()
                > 0.0).all()
        moved, refused = {}, {}
        for file, key in keys.items():
            name = getattr(model.Data, file)
            data = pd.read_csv(folder.parent / name)
            for column in data.columns.difference([*key, "provenance"]):
                data.assign(**{column: 1.1 * data[column]}).to_csv(
                    folder.parent / "changed.csv", index=False)
                setattr(model.Data, file, "changed.csv")
                moved[column] = [not a.equals(b) for a, b in zip(frames(), shipped)]
                setattr(model.Data, file, name)
        for space in (model.Projection, model.Data):
            for name, value in list(space.refs.items()):
                if type(value) in (int, float) and name == name.lower() and name != "idx":
                    more = 1.1 * value if value < 1.0 else value + 1
                    setattr(space, name, more)
                    said = {raised(point(model, label).result_cf) for label in table.index}
                    if said == {None}:
                        moved[name] = [not a.equals(b) for a, b in zip(frames(), shipped)]
                    else:
                        refused[name] = said
                    setattr(space, name, value)
        assert all(a.equals(b) for a, b in zip(frames(), shipped))
    assert refused == {"ann_freq": {
        "ValueError: ann_freq must be 12, the instalments of a year, not 13.0"}}
    bounds.remove("ann_freq")
    assert sorted(sum(named, [])) == sorted(moved)
    assert {name for name, (saving, paid, _) in moved.items() if saving or paid} == {
        *reaches, *rewrites}
    assert all(moved[name][2] for name in alone) and not any(moved[n][2] for n in bounds)


def test_every_date_and_a_conversion_ahead_are_s_s(spliced):
    """What the splice leaves to this test: on every row, S's months of *Rentenbeginn*, of
    the last age and of the guarantee's end, counted from its own month 0, fall where this
    model's policy months put them; and up to *Rentenbeginn* the fund converted and the
    *Rentenfaktoren* are S's."""
    ahead = 0
    for label, policy, d in zip(spliced.table.index, spliced.table["source_policy_id"],
                                spliced.table["source_mth"]):
        s = spliced.s_point(spliced.ids[policy])
        p = point(spliced.sec, label)
        begun = p.duration_mth_init()
        assert p.ret_mth() - begun == s.ret_t() - d, label
        assert p.end_mth() - begun == p.proj_len() == s.proj_len() - d, label
        if s.ret_t() >= 0:
            assert p.gtd_end_mth() - begun == s.gtd_end_t() - d, label
        if begun <= p.ret_mth():
            ahead += 1
            for cell in ("rentenfaktor_curr", "rentenfaktor_applied", "fund_at_conv"):
                assert close(p.cells[cell](), s.cells[cell]()), (label, cell)
        else:
            assert p.rentenfaktor_curr() == p.fund_at_conv() == p.fund_at_conv_pp() == 0.0
    assert 0 < ahead < len(spliced.table)


def test_the_guarantee_of_an_annuity_in_payment_runs_from_its_rentenbeginn(
        sec_model, s_model, tmp_path):
    """Point 18 drew its first instalment in policy month 180 and is guaranteed to month
    299: in month 49 the survivors of 55 per cent of the deaths since then are paid beside
    those it opened with, and from month 50 nobody is.

    ``Basis_DE_S`` starts the guarantee of a point in payment on the valuation date, with no
    annuity running on: its point 8, three years into its annuity, would be guaranteed ten
    years more, not seven.
    """
    row, p = CASES.committed().loc[18], point(sec_model, 18)
    assert p.pols_gtd(0) == row["pols_gtd_init"] > 0.0
    dead = row["policy_count"] - p.pols_if(49)
    assert p.pols_gtd(49) == pytest.approx(row["pols_gtd_init"] + 0.55 * dead, rel=1e-13)
    assert p.pols_gtd(50) == 0.0 and p.claims(50, p.SURVIVOR) == 0.0
    assert p.claims(49, p.SURVIVOR) == pytest.approx(p.pols_gtd(49) * p.ann_mth_pp(49))
    s_table = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    s_folder = temp_inputs(tmp_path / "s", model_path("Basis_DE_S"),
                           model_points=put(8, guarantee_period_y=10)(s_table))
    table = put(8, guarantee_period_y=10, pols_gtd_init=0.02)(CASES.committed())
    with (reading(s_folder, "guaranteed") as s,
          reading(CASES.inputs(tmp_path / "sec", table), "guaranteed") as sec):
        s, p = projection(s, 8), point(sec, 8)
        assert s.gtd_end_t() == 119 and s.pols_gtd(0) == 0.0 and s.pols_gtd(119) > 0.0
        assert p.gtd_end_mth() - p.duration_mth_init() == 83
        assert p.pols_gtd(0) == 0.02 and p.pols_gtd(83) > 0.0 == p.pols_gtd(84)
        assert p.check_annuity_roll_fwd()


# ---------------------------------------------------------------------------
# What Basis_DE_S leaves out, or no report of it reads


def test_the_first_month_of_a_policy_in_force_pays_its_renewal_commission(sec_model,
                                                                          s_model):
    """S pays the *Bestandsprovision* from its month 1, which leaves out the first policy
    year's and, on a point in force, that of the *Beitrag* its month 0 collects.  Here it is
    paid: 1.5 per cent of point 6's eighteenth premium; and nothing else of S's three points
    in force differs."""
    for label, premium in ((6, 3600.0 * 1.02 ** 17 * 1.05), (7, 0.0), (8, 0.0)):
        want = projection(s_model, label).result_cf()
        assert want.at[0, "premiums"] == pytest.approx(premium, rel=1e-14)
        assert want.at[0, "commissions"] == 0.0
        want.loc[0, ["commissions", "liability_cf"]] += 0.015 * premium
        want.loc[0, "net_cf"] -= 0.015 * premium
        assert frame_mismatches(want, point(sec_model, label).result_cf(), atol=0.0) == []


def test_every_cell_of_a_year_is_s_s_whether_a_report_reads_it_or_not(sec_model, s_model):
    """The contribution with the BUZ, the reserves a death releases and the accounts inside
    a year enter no report where the riders are off, so no sweep asks S for them: here every
    policy year of every new-business twin does."""
    table = CASES.of_kind("twin")
    for label in table.index[table["duration_mth"] == 0]:
        s, p = projection(s_model, label), point(sec_model, label)
        for y in range(p.proj_len_y()):
            for cell in ("prem_total_pp", "prem_base_pp", "zuz_take_up", "alpha_zuz_pp",
                         "db_pp", "db_pu_pp", "cal_year_y"):
                assert close(p.cells[cell](y), s.cells[cell](y)), (label, cell, y)
            for timing in ("BEF_PREM", "AFT_PREM", "AFT_INT"):
                for cell in ("av_pp_at", "av_pu_at", "av_at"):
                    assert close(p.cells[cell](y, getattr(p, timing)),
                                 s.cells[cell](y, timing)), (label, cell, y, timing)
    assert point(sec_model, 11).prem_total_pp(3) == pytest.approx(
        (3600.0 * 1.02 ** 3 * 1.03 + 1500.0 * 0.7) / 0.51, rel=1e-14)


def test_a_reference_on_which_s_charges_or_pays_too_much_is_refused():
    """Instalments over four and a half years would be five, a ninth more than the charge
    they spread.  And the year's annuity over an ``ann_freq`` of 1 would be paid every month
    all the same: S pays point 8 the 7,200 euros of a year in month 0, and little less in
    month 1.  S takes both, and here each Reference is refused by name on every point."""
    with reading(model_path("Basis_DE_S"), "yearly", {"ann_freq": 1}) as model:
        cf = projection(model, 8).result_cf()
        assert cf.at[0, "claims_annuity"] == 7200.0 and cf.at[1, "claims_annuity"] > 7000.0
    for name, value, text in (
            ("zill_spread_y", 4.5, "a whole number of years"),
            *(("ann_freq", value, "12, the instalments of a year")
              for value in (1.0, 4.0, math.nextafter(12.0, 13.0)))):
        with reading(model_path(SEC), "refused", {name: value}) as model:
            for label in (1, 8):
                assert raised(point(model, label).proj_len) == (
                    f"ValueError: {name} must be {text}, not {value}")


# ---------------------------------------------------------------------------
# The checks, on a million policies

_FAULTS = (
    # The survivors' instalments are left out of the net cash flow.
    ("check_net_cf", 18, "net_cf", " - claims(t, SURVIVOR)", ""),
    # A Beitragsfreistellung takes the month's dead along; or it falls at the rate of the
    # year after.
    ("check_pols_roll_fwd", 14, "pols_freeze", " * (1.0 - mort_rate_mth(t))", ""),
    ("check_pols_roll_fwd", 14, "pols_paidup_share", "* bf_rate_y(y - 1)",
     "* bf_rate_y(y)"),
    # Who stops paying leaves the year's interest behind, or is counted in both funds.
    ("check_av_roll_fwd", 14, "av_pu_pp_at", "bf_rate_y(y - 1) * av_pp_at(y - 1, AFT_INT)",
     "bf_rate_y(y - 1) * av_pp_at(y - 1, AFT_PREM)"),
    ("check_av_roll_fwd", 14, "av_at", "* pols_paying(t_year(y))", "* pols_if(t_year(y))"),
    # The fund a policy converts lacks the Schlussueberschussanteil.
    ("check_conversion", 14, "fund_at_conv_pp", " * (1.0 + terminal_bonus_rate())", ""),
    # A death before Rentenbeginn is paid for without the rider; or something is paid that
    # is none of the three kinds.
    ("check_no_capital", 14, "claims", "\n                or surv_annuity_rate() <= 0.0",
     ""),
    ("check_no_capital", 17, "claims", "(claims(t, DEATH) + claims(t, ANNUITY)",
     "(claims(t, DEATH) + 1.01 * claims(t, ANNUITY)"),
    # The guarantee runs a month too long; or an instalment is rounded to the cent.
    ("check_annuity_roll_fwd", 18, "pols_gtd", "duration_mth(t) > gtd_end_mth()",
     "duration_mth(t) > gtd_end_mth() + 1"),
    ("check_annuity_roll_fwd", 18, "ann_mth_pp", "return ann_pp(duration(t)) / ann_freq",
     "return round(ann_pp(duration(t)) / ann_freq, 2)"),
)
"""``(check, point, cell, right, wrong)``: a fault each check is for, as the text of one
formula."""


def test_a_check_is_false_on_its_fault_for_a_million_policies(tmp_path):
    """A flow and a fund are held to a tolerance of the block's size, and what is per policy
    to one of a policy's, so that a million policies hide no fault one of them shows.

    Each fault of :data:`_FAULTS` is written into the formula of its cell, on a model read
    for the test.  An instalment rounded to the cent is wrong by less than half of one.
    """
    table = CASES.committed().loc[[14, 17, 18]]
    table = table.assign(**{c: 1e6 * table[c] for c in CASES.count_columns})
    with reading(CASES.inputs(tmp_path, table), "faulty") as model:
        checks = {name for name in model.Projection.cells
                  if name.startswith("check_") and not name.endswith("_resid")}
        assert checks == {check for check, *_ in _FAULTS}
        for label in table.index:
            p = point(model, label)
            assert all(p.cells[check]() is True for check in checks), label
        for check, label, name, right, wrong in _FAULTS:
            cells = model.Projection.cells[name]
            shipped = cells.formula.source
            assert shipped.count(right) == 1, (name, right)
            cells.formula = shipped.replace(right, wrong)
            assert point(model, label).cells[check]() is False, (check, name, wrong)
            cells.formula = shipped


# ---------------------------------------------------------------------------
# The caps


def test_mortality_is_capped_at_certain_death():
    """The table rate is clipped at 1, and the best estimate capped there, before the
    terminal age as at it: a life certain to die in a policy year dies in its last month,
    having had the year's instalments.

    ``mort_be_factor`` is set to twice the reciprocal of point 1's rate at 90;
    ``mort_base_year`` to a year the improvement runs backward from, past 1; and a factor
    that kills every block in its policy year under way leaves a *Rentenbeginn* ahead with
    nobody to convert for, and point 18's *Rentengarantiezeit* paying the survivors alone.
    """
    month = 12 * (90 - 45)
    with reading(model_path(SEC), "rate") as model:
        q = point(model, 1).mort_rate_base(month)
    with reading(model_path(SEC), "cap", {"mort_be_factor": 2.0 / q}) as model:
        p = point(model, 1)
        rates = [p.mort_rate(t) for t in range(p.proj_len())]
        first = rates.index(1.0)
        assert first % 12 == 0 and 264 < first < month and max(rates) == rates[-1] == 1.0
        assert [p.mort_rate_mth(t) for t in range(first, first + 12)] == [0.0] * 11 + [1.0]
        assert p.pols_if(first + 11) == p.pols_if(first) > 0.0 == p.pols_if(first + 12)
        assert p.check_pols_roll_fwd() and p.check_net_cf()
    with reading(model_path(SEC), "backward", {"mort_base_year": 2200.0}) as model:
        p = point(model, 14)
        assert p.mort_rate_base(540) == 1.0 and p.mort_rate(540) == 0.85
        assert p.check_pols_roll_fwd() and p.check_annuity_roll_fwd()
    with reading(model_path(SEC), "dead", {"mort_be_factor": 1e6}) as model:
        for label, last, paid in ((1, 11, 11), (14, 6, 6), (18, 1, 49), (15, 11, 11),
                                  (24, 18, 18)):
            p, cf = point(model, label), point(model, label).result_cf()
            assert p.pols_if(last) == p.pols_death(last) == p.policy_count(), label
            assert (cf["pols_if"].iloc[last + 1:] == 0.0).all(), label
            assert (cf.iloc[paid + 1:] == 0.0).all().all(), label
            assert all(p.cells[c]() is True for c in p.cells
                       if c.startswith("check_") and not c.endswith("_resid")), label
        assert point(model, 1).ann_pp(22) == 0.0 == point(model, 1).fund_at_conv()
        p, opening = point(model, 18), CASES.committed().loc[18]
        assert [p.pols_gtd(t) for t in (2, 49)] == pytest.approx(
            [opening["pols_gtd_init"] + 0.55 * opening["policy_count"]] * 2, rel=1e-14)


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice: every value, bit for bit.

    A dozen rows at a time: the comparison holds every value of every row it is given, and
    those of the whole splice take 6 GB.
    """
    build, lines = sec_build(SEC), []
    for first in range(0, len(spliced.table), 12):
        folder = compiled_case(build, tmp_path / f"from{first}", edits=spliced.edits,
                               model_points=spliced.table.iloc[first:first + 12])
        lines += compiled_mismatches(build, folder, also=_basis_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months and years read each
    cache at its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_basis_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_a_reference_out_of_its_domain_on_the_compiled_model(sec_build, tmp_path):
    """An int Reference given a fraction is cut to its whole number as it is set, before
    any formula sees it: a ``future_horizon_mth`` of 6.5, which modelx refuses, is 6
    compiled, and point 24, issued in month 7, lies past it; and an ``entry_age_min`` of
    45.5, which in modelx keeps out point 1, a life of 45, is 45 and takes it.
    ``ann_freq`` is a double, and is refused as modelx refuses it."""
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "references")

    def said(name, value):
        got = run_compiled(folder.parent, build.package.name, {
            "refs": {name: value}, "calls": {0: [("proj_len", ())]}})
        assert got["exit"] == 0, got["stderr"]
        return got["values"][0][0]
    assert said("Data.future_horizon_mth", 6.5) == (
        "raised", f"ValueError: {FILE}: duration_mth must be a whole number of months, -6 "
                  "or more; it is not at point_id [24]")
    with reading(model_path(SEC), "cut", {"entry_age_min": 45.5}) as model:
        assert raised(point(model, 1).proj_len) == (
            "ValueError: point_id 1: entry_age 45 is below entry_age_min, 45.5")
    assert said("entry_age_min", 45.5) == ("ok", 12 * (121 + 1 - 45))
    assert said("ann_freq", 1.0) == (
        "raised", "ValueError: ann_freq must be 12, the instalments of a year, not 1.0")


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 where every cap and guard binds: the table rate clipped and the best estimate
    capped; every survivor eligible; a *Zillmerung* of one instalment; a *Beitragsfrei-
    stellung* that leaves nobody paying, so that the paid-up share is 1; tables that have
    run out; and a point that stands for no policy."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[1, 5, 7, 12, 14, 15, 17, 18, 24]]
    table = put(12, policy_count=0.0)(table)
    edits = {BEHAVIOUR: lambda t: t[t["dur"] <= 13].assign(
                 bf_rate=t["bf_rate"].where(t["dur"] < 13, 1.0)),
             SURPLUS: lambda t: t[t["t"] <= 2]}
    folder = compiled_case(build, tmp_path / "caps", model_points=table, edits=edits)
    refs = {"mort_be_factor": 1.6, "mort_base_year": 2120.0, "elig_surv_prob": 1.0,
            "zill_spread_y": 1.0}
    with reading(folder, "caps", refs) as model:
        p = point(model, 14)
        rates = [(p.mort_rate_base(t), p.mort_rate(t)) for t in range(p.proj_len())]
        assert max(rates) == (1.0, 1.0) and any(b < 1.0 == q for b, q in rates)
        assert p.pols_paidup_share(13) == 1.0 and p.pols_paying(200) == 0.0
        assert point(model, 12).ann_pp(15) == 0.0
    lines = compiled_mismatches(build, folder, refs=refs, also=_basis_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: Basis_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 924, "months": (0, 230, 461, 692, 923),
        "result_cf": {
            "pols_if": (606.6125500673936, 1.0, (
                1.0, 0.9473865103563041, 0.7791086251884571, 0.3816429975699947,
                0.032209245824926964)),
            "pols_paying": (379.5326219860656, 1.0, (
                1.0, 0.5530656861383576, 0.42808080742181787, 0.20969353600356813,
                0.017697352478734732)),
            "premiums": (113761.90539431473, 6000.0, (
                6000.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (51236.275108504655, 2800.0, (
                2800.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (265725.5654249018, 597.2157503810172, (
                0.0, 0.0, 575.6923421760944, 340.68721843253974, 34.73643141989566)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3695.9135293351096, 255.0, (
                255.0, 6.2856761803515875, 4.115559382983177, 2.675118108614951,
                0.29958566008041376)),
            "commissions": (6437.82023836139, 4094.8475308190996, (
                4094.8475308190996, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-110861.11868977892, 8417.541309150662, (
                4450.152469180901, -6.2856761803515875, -579.8079015590775,
                -343.36233654115466, -35.03601707997607)),
            "liability_cf": (110861.11868977892, 8417.541309150662, (
                -4450.152469180901, 6.2856761803515875, 579.8079015590775,
                343.36233654115466, 35.03601707997607)),
        },
    },
    2: {"rows": 1044, "months": (0, 260, 521, 782, 1043),
        "result_cf": {
            "pols_if": (745.2319658264457, 1.0, (
                1.0, 0.9705555263656259, 0.8544621019097969, 0.49461138817116723,
                0.0530421779186819)),
            "pols_paying": (413.53634718638637, 1.0, (
                1.0, 0.5441542881892567, 0.38360239227688414, 0.22205093862650913,
                0.023812766295550087)),
            "premiums": (100022.4005869735, 3385.5463635091032, (
                3150.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (180753.81255497423, 384.6553134711635, (
                0.0, 0.0, 382.68459539202183, 275.7290408378795, 36.440858170061325)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5044.520875423207, 255.0, (
                255.0, 6.634027666838355, 4.862435758808907, 3.905513222273291,
                0.5725616240974739)),
            "commissions": (5390.792898017383, 3937.70688921278, (
                3937.70688921278, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-91166.72574144133, 3327.3189491780045, (
                -1042.70688921278, -6.634027666838355, -387.5470311508307,
                -279.63455406015277, -37.0134197941588)),
            "liability_cf": (91166.72574144133, 3327.3189491780045, (
                1042.70688921278, 6.634027666838355, 387.5470311508307, 279.63455406015277,
                37.0134197941588)),
        },
    },
    3: {"rows": 888, "months": (0, 221, 443, 665, 887),
        "result_cf": {
            "pols_if": (566.0079873861937, 1.0, (
                1.0, 0.9376118059150711, 0.7511686193389309, 0.3472777996521179,
                0.027308004676286343)),
            "pols_paying": (368.10435258588814, 1.0, (
                1.0, 0.5585300052702699, 0.4385175251271447, 0.20273397651923789,
                0.01594187818621106)),
            "premiums": (122127.27851105099, 7416.0, (
                7416.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (33881.06488265633, 2100.0, (
                2100.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3828.514897308568, 46.529370261365735, (
                0.6806370501765172, 46.411224405484965, 0.0, 0.0, 0.0)),
            "claims_annuity": (223294.94988616437, 510.72746014262395, (
                0.0, 0.0, 479.8461791630494, 268.0079812154209, 25.20840704691382)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3338.7757192984054, 255.0, (
                255.0, 6.128890072543137, 3.851555961271277, 2.3628197895133813,
                0.24290268053826325)),
            "commissions": (6308.685703655795, 4111.3005527501855, (
                4111.3005527501855, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-80762.5828127198, 9115.259514923917, (
                5149.018810199638, -52.5401144780281, -483.6977351243207,
                -270.37080100493426, -25.451309727452085)),
            "liability_cf": (80762.5828127198, 9115.259514923917, (
                -5149.018810199638, 52.5401144780281, 483.6977351243207, 270.37080100493426,
                25.451309727452085)),
        },
    },
    4: {"rows": 840, "months": (0, 209, 419, 629, 839),
        "result_cf": {
            "pols_if": (512.8415251219947, 1.0, (
                1.0, 0.9220124905355415, 0.7096580915620997, 0.3020540615434513,
                0.021660345162290075)),
            "pols_paying": (352.09576999503923, 1.0, (
                1.0, 0.5835553022834773, 0.44915307155860396, 0.19117446997660406,
                0.01370915188079808)),
            "premiums": (120760.70855274083, 9180.0, (
                9180.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (173168.43062916945, 405.7148983733675, (
                0.0, 402.48650401376176, 366.88252908649747, 186.78727232360035,
                15.86321927683056)),
            "claims_survivor": (1152.4653718377938, 21.730290572644563, (
                0.0, 3.9392496896769202, 0.0, 0.0, 0.0)),
            "expenses": (2904.77066192515, 255.0, (
                255.0, 3.5975817781397152, 3.5319605993440493, 1.9653510336561617,
                0.18152796657602605)),
            "commissions": (5564.729434437571, 3891.0188061464587, (
                3891.0188061464587, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-62029.687544629094, 8826.594303001324, (
                5033.981193853541, -410.0233354815784, -370.41448968584154,
                -188.7526233572565, -16.044747243406587)),
            "liability_cf": (62029.687544629094, 8826.594303001324, (
                -5033.981193853541, 410.0233354815784, 370.41448968584154,
                188.7526233572565, 16.044747243406587)),
        },
    },
    5: {"rows": 768, "months": (0, 191, 383, 575, 767),
        "result_cf": {
            "pols_if": (435.7106162185346, 1.0, (
                1.0, 0.8920523230552427, 0.6385711307913603, 0.23725482113391558,
                0.014920977749298115)),
            "pols_paying": (435.7106162185346, 1.0, (
                1.0, 0.8920523230552427, 0.6385711307913603, 0.23725482113391558,
                0.014920977749298115)),
            "premiums": (60000.0, 60000.0, (
                60000.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (84666.7708066982, 205.96952660117793, (
                0.0, 203.70897423501725, 170.99015047564941, 74.49357908495587,
                5.4934232048236975)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2292.1131176518857, 255.0, (
                255.0, 3.3458172582515577, 3.0393299174255954, 1.4329805202620423,
                0.1143613304426455)),
            "commissions": (1500.0, 1500.0, (
                1500.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-28458.8839243501, 58245.0, (
                58245.0, -207.05479149326882, -174.029480393075, -75.92655960521792,
                -5.607784535266343)),
            "liability_cf": (28458.8839243501, 58245.0, (
                -58245.0, 207.05479149326882, 174.029480393075, 75.92655960521792,
                5.607784535266343)),
        },
    },
    6: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (448.31397995985355, 1.0, (
                1.0, 0.8976462805258618, 0.6510080702963753, 0.24761622211305492,
                0.015910466456198424)),
            "pols_paying": (423.34524067791017, 1.0, (
                1.0, 0.844857498060697, 0.6127235876983861, 0.2330544073230304,
                0.014974803744842308)),
            "premiums": (15810.272636407553, 5292.912564547366, (
                5292.912564547366, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (130948.77313106517, 264.19717148022323, (
                0.0, 263.57732447455606, 224.1460874194598, 99.96911877987002,
                7.532023448772139)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1959.1685512536055, 5.110372458444277, (
                5.0, 3.417300470678554, 3.1450023846466526, 1.5179951219091852,
                0.12377441174451315)),
            "commissions": (237.1540895461133, 79.39368846821048, (
                79.39368846821048, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-117334.82313545734, 5208.518876079155, (
                5208.518876079155, -266.9946249452346, -227.29108980410646,
                -101.4871139017792, -7.655797860516652)),
            "liability_cf": (117334.82313545734, 5208.518876079155, (
                -5208.518876079155, 266.9946249452346, 227.29108980410646,
                101.4871139017792, 7.655797860516652)),
        },
    },
    7: {"rows": 864, "months": (0, 215, 431, 647, 863),
        "result_cf": {
            "pols_if": (539.2729103863763, 1.0, (
                1.0, 0.9302447576759882, 0.7310100783730236, 0.3246913890000913,
                0.02436147827654926)),
            "pols_paying": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (79945.35629898135, 185.03745275979625, (
                0.0, 181.75609320617403, 170.84404304167913, 90.76783464464947,
                8.146096870136917)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2862.1175902938758, 5.976294888322764, (
                5.0, 3.594522481712925, 3.692802643434182, 2.1443331767689835,
                0.21033613655671757)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-82807.47388927524, 188.80968316529783, (
                -5.0, -185.35061568788694, -174.53684568511332, -92.91216782141845,
                -8.356433006693635)),
            "liability_cf": (82807.47388927524, 188.80968316529783, (
                5.0, 185.35061568788694, 174.53684568511332, 92.91216782141845,
                8.356433006693635)),
        },
    },
    8: {"rows": 648, "months": (0, 161, 323, 485, 647),
        "result_cf": {
            "pols_if": (316.67632847927723, 1.0, (
                1.0, 0.8198594196998266, 0.5001149104420783, 0.14326537118073251,
                0.0075213288671272405)),
            "pols_paying": (316.67632847927723, 1.0, (
                1.0, 0.8198594196998266, 0.5001149104420783, 0.14326537118073251,
                0.0075213288671272405)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (223554.59681423655, 600.303472947086, (
                600.0, 559.8458978761853, 388.66619757567656, 127.9815692580287,
                7.646780769725643)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1217.6504925156535, 3.06889670327982, (
                3.0, 2.9848272076217284, 2.2095719907403235, 0.7796580619399142,
                0.049672506169132435)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-224772.24730675216, 603.3198493086766, (
                -603.0, -562.830725083807, -390.87576956641686, -128.7612273199686,
                -7.6964532758947755)),
            "liability_cf": (224772.24730675216, 603.3198493086766, (
                603.0, 562.830725083807, 390.87576956641686, 128.7612273199686,
                7.6964532758947755)),
        },
    },
    9: {"rows": 864, "months": (0, 215, 431, 647, 863),
        "result_cf": {
            "pols_if": (539.2729103863763, 1.0, (
                1.0, 0.9302447576759882, 0.7310100783730236, 0.3246913890000913,
                0.02436147827654926)),
            "pols_paying": (360.20265479305436, 1.0, (
                1.0, 0.5654505067867197, 0.44434544335932613, 0.19736409041214276,
                0.014808156803767186)),
            "premiums": (456540.0395797927, 30826.0, (
                30826.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (680696.0473544339, 1575.5044262368365, (
                0.0, 1547.565236501462, 1454.6544064123905, 772.8442167230793,
                69.36007540114221)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3112.1175902938758, 255.0, (
                255.0, 3.594522481712925, 3.692802643434182, 2.1443331767689835,
                0.21033613655671757)),
            "commissions": (21808.01307872898, 15422.302485032094, (
                15422.302485032094, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-249076.13844366407, 29662.62126380799, (
                15148.697514967906, -1551.159758983175, -1458.3472090558246,
                -774.9885498998483, -69.57041153769893)),
            "liability_cf": (249076.13844366407, 29662.62126380799, (
                -15148.697514967906, 1551.159758983175, 1458.3472090558246,
                774.9885498998483, 69.57041153769893)),
        },
    },
    10: {"rows": 1104, "months": (0, 275, 551, 827, 1103),
        "result_cf": {
            "pols_if": (815.8140466850207, 1.0, (
                1.0, 0.9781249507610046, 0.8829416799897261, 0.5481081948124682,
                0.06620685346172603)),
            "pols_paying": (428.0842364119393, 1.0, (
                1.0, 0.5374302185140283, 0.35830337482109836, 0.2224258072975925,
                0.02686716412787126)),
            "premiums": (7185.795410419119, 315.0, (
                315.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (11345.75921499564, 23.541826165135884, (
                0.0, 0.0, 23.297736298892342, 18.181913992514453, 2.7610091691478025)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5817.204639550734, 255.0, (
                255.0, 6.786053374412347, 5.176368366005088, 4.525623521701998,
                0.7698995176670668)),
            "commissions": (380.56193115628673, 277.5, (
                277.5, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-10357.730375283541, 292.6650169612809, (
                -217.5, -6.786053374412347, -28.474104664897432, -22.70753751421645,
                -3.530908686814869)),
            "liability_cf": (10357.730375283541, 292.6650169612809, (
                217.5, 6.786053374412347, 28.474104664897432, 22.70753751421645,
                3.530908686814869)),
        },
    },
    11: {"rows": 960, "months": (0, 239, 479, 719, 959),
        "result_cf": {
            "pols_if": (647.7345630212778, 1.0, (
                1.0, 0.9557158008804103, 0.8046121620968999, 0.4161162158631712,
                0.037714485637117184)),
            "pols_paying": (390.4127776203795, 1.0, (
                1.0, 0.5579281627816317, 0.4160950648047955, 0.21518927001386873,
                0.019503572136367872)),
            "premiums": (79572.22362704677, 3708.0, (
                3708.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (21365.45545225368, 1050.0, (
                1050.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (168853.61070023137, 373.1359553235932, (
                0.0, 0.0, 363.3050718409118, 229.259311573765, 25.35408887022842)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4074.3169707109373, 255.0, (
                255.0, 6.340938971698398, 4.314033321820781, 3.0049163573854463,
                0.3668147421178025)),
            "commissions": (4325.422161280792, 2882.726975091285, (
                2882.726975091285, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-76315.67075292266, 4559.071146162807, (
                1620.273024908715, -6.340938971698398, -367.6191051627326,
                -232.26422793115043, -25.720903612346223)),
            "liability_cf": (76315.67075292266, 4559.071146162807, (
                -1620.273024908715, 6.340938971698398, 367.6191051627326,
                232.26422793115043, 25.720903612346223)),
        },
    },
    12: {"rows": 804, "months": (0, 200, 401, 602, 803),
        "result_cf": {
            "pols_if": (473.8368880417197, 1.0, (
                1.0, 0.9080924292934265, 0.675294655928616, 0.2691004982536134,
                0.018045526649299586)),
            "pols_paying": (327.30238364319865, 1.0, (
                1.0, 0.5747450902426093, 0.42740394638466106, 0.170317673800503,
                0.011421279935784814)),
            "premiums": (164680.88989708916, 12600.0, (
                12600.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4560.445775774142, 63.774053797077684, (
                1.616543555498698, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (210330.362012242, 548.7444561516872, (
                0.0, 545.0295480774499, 480.0059931151456, 226.53285743659964,
                17.812638041751306)),
            "claims_survivor": (10467.656570476676, 109.47382957089647, (
                0.0, 4.583813003207701, 96.43983379847526, 0.0, 0.0)),
            "expenses": (2736.1088257617594, 255.0, (
                255.0, 3.4861431785458605, 3.976544085213857, 1.6995653529903356,
                0.14462707549092058)),
            "commissions": (7469.238423318281, 5188.025074861944, (
                5188.025074861944, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-70882.9217104837, 12104.784844180624, (
                7155.358381582557, -553.0995042592035, -580.4223709988347,
                -228.23242278958998, -17.957265117242226)),
            "liability_cf": (70882.9217104837, 12104.784844180624, (
                -7155.358381582557, 553.0995042592035, 580.4223709988347,
                228.23242278958998, 17.957265117242226)),
        },
    },
    13: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (593.0156546882831, 1.0, (
                1.0, 0.9443149971260731, 0.7701413037718302, 0.3703063144394842,
                0.030509775773206033)),
            "pols_paying": (375.78224614123167, 1.0, (
                1.0, 0.5625230580441252, 0.43178950773521524, 0.20761694047569046,
                0.017105693458725896)),
            "premiums": (90575.30817439796, 6000.0, (
                6000.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (155911.36347722303, 352.45385053764295, (
                0.0, 0.0, 335.9849834732789, 195.17162188600972, 19.4267732550882)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3574.543212598786, 255.0, (
                255.0, 6.1727068438426125, 4.008069409444569, 2.557294463245579,
                0.2795847244021681)),
            "commissions": (4418.629622615969, 3150.0, (
                3150.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-73329.22813803982, 5659.670717767845, (
                2595.0, -6.1727068438426125, -339.9930528827234, -197.7289163492553,
                -19.706357979490367)),
            "liability_cf": (73329.22813803982, 5659.670717767845, (
                -2595.0, 6.1727068438426125, 339.9930528827234, 197.7289163492553,
                19.706357979490367)),
        },
    },
    14: {"rows": 799, "months": (0, 199, 399, 598, 798),
        "result_cf": {
            "pols_if": (482.7545411919098, 0.9792588818866372, (
                0.9792588818866372, 0.900006654101384, 0.6953833915364788,
                0.31623973413771755, 0.032209245824926916)),
            "pols_paying": (275.4618247748879, 0.6856655912584256, (
                0.6856655912584256, 0.4945081631968013, 0.3820780236448447,
                0.17375774872956798, 0.017697352478734697)),
            "premiums": (53938.396088487425, 5004.741256348601, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (23123.508776650728, 2280.9061005336794, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (270857.84023609257, 608.7504905465927, (
                0.0, 607.5907035955731, 550.4675143622208, 296.4743810351889,
                35.40733755465885)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2381.6753162229493, 5.512555119526943, (
                4.896294409433186, 3.4262863105417614, 3.409769037094609, 1.967767399177388,
                0.25814314638515307)),
            "commissions": (1155.9285729770722, 109.2847103532342, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-197333.53926015442, 7171.474349560248, (
                -4.896294409433186, -611.0169899061149, -553.8772833993154,
                -298.4421484343663, -35.665480701044004)),
            "liability_cf": (197333.53926015442, 7171.474349560248, (
                4.896294409433186, 611.0169899061149, 553.8772833993154, 298.4421484343663,
                35.665480701044004)),
        },
    },
    15: {"rows": 660, "months": (0, 164, 329, 494, 659),
        "result_cf": {
            "pols_if": (349.4603380671116, 0.9327803549849427, (
                0.9327803549849427, 0.8152785232979447, 0.5804908928430592,
                0.24462641504515245, 0.03220924582492688)),
            "pols_paying": (192.01079136492007, 0.5125156551983708, (
                0.5125156551983708, 0.4479543381292066, 0.3189504031599704,
                0.13440984977403256, 0.01769735247873468)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (265725.5654249013, 597.2157503810163, (
                587.8003640380981, 584.7016519811848, 478.54519784012416,
                231.80891578365234, 34.73643141989557)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1397.1497988475126, 2.9977941509335246, (
                2.798341064954828, 2.968149733548625, 2.6031536688651338,
                1.3512395173220253, 0.21590768068504376)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-267122.7152237488, 600.1734863006528, (
                -590.5987051030529, -587.6698017147335, -481.1483515089893,
                -233.16015530097437, -34.95233910058061)),
            "liability_cf": (267122.7152237488, 600.1734863006528, (
                590.5987051030529, 587.6698017147335, 481.1483515089893, 233.16015530097437,
                34.95233910058061)),
        },
    },
    16: {"rows": 1032, "months": (0, 257, 515, 773, 1031),
        "result_cf": {
            "pols_if": (733.2354682512092, 0.9993632687229084, (
                0.9993632687229084, 0.9686117703835103, 0.849708032767867,
                0.4885802438124971, 0.0530421779186819)),
            "pols_paying": (401.53984961114986, 0.959388737973992, (
                0.959388737973992, 0.5322032067656189, 0.38146809949570876,
                0.21934331543411467, 0.023812766295550087)),
            "premiums": (96872.40058697347, 3385.5463635091032, (
                3112.736760356617, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (181170.57815546836, 385.54221649376683, (
                0.0, 0.0, 381.43285890120467, 272.9948814450265, 36.524880166184616)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4664.569839947808, 7.3342057915886505, (
                4.996816343614542, 6.620741532647533, 4.763923217072554, 3.800877393152932,
                0.5641001222635212)),
            "commissions": (1453.086008804602, 50.78319545263655, (
                46.691051405349256, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-90415.83341724728, 3327.428962264878, (
                3061.048892607653, -6.620741532647533, -386.1967821182772,
                -276.79575883817944, -37.088980288448134)),
            "liability_cf": (90415.83341724728, 3327.428962264878, (
                -3061.048892607653, 6.620741532647533, 386.1967821182772,
                276.79575883817944, 37.088980288448134)),
        },
    },
    17: {"rows": 788, "months": (0, 196, 393, 590, 787),
        "result_cf": {
            "pols_if": (466.8938539207544, 0.9803486038869144, (
                0.9803486038869144, 0.8945076078742988, 0.6793208157217073,
                0.29459646310785137, 0.027308004676286343)),
            "pols_paying": (281.9829038009934, 0.7295446931984794, (
                0.7295446931984794, 0.5221960187283218, 0.3965741848212445,
                0.17197964423348197, 0.01594187818621106)),
            "premiums": (60791.41813057756, 6258.747189822241, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (16388.944511889502, 1800.7620220558424, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3406.6248061973038, 47.13414979661377, (
                10.868380851300072, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (226197.2934007406, 517.3657944731433, (
                0.0, 513.6894667874978, 462.01374776815936, 234.93595402810016,
                25.53606092687262)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2265.90637286102, 5.443451072513223, (
                4.901743019434572, 3.4053516799776014, 3.2817804922329765,
                1.8330944958489774, 0.21562741151489384)),
            "commissions": (1157.7054396370058, 120.89263817817124, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-155847.16737696886, 7920.71432081018, (
                -15.770123870734643, -517.0948184674754, -465.29552826039236,
                -236.76904852394912, -25.751688338387513)),
            "liability_cf": (155847.16737696886, 7920.71432081018, (
                15.770123870734643, 517.0948184674754, 465.29552826039236,
                236.76904852394912, 25.751688338387513)),
        },
    },
    18: {"rows": 590, "months": (0, 147, 294, 441, 589),
        "result_cf": {
            "pols_if": (273.24346428313385, 0.8945843374828307, (
                0.8945843374828307, 0.741466872651436, 0.4830661093186715,
                0.17938324571492834, 0.021660345162290075)),
            "pols_paying": (172.93981809737997, 0.5661956197303103, (
                0.5661956197303103, 0.46928531819777375, 0.3057396644188893,
                0.11353430159819636, 0.013709151880798085)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (144998.42711103713, 405.7148983733674, (
                402.34622363359836, 379.53187041228597, 278.6246611857759,
                116.58732743733484, 15.86321927683056)),
            "claims_survivor": (804.8807194836919, 21.730290572644563, (
                10.843426060580322, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1047.1465337511827, 2.8683447200227215, (
                2.756081459059802, 2.659533799436436, 2.0716330848559594,
                0.9197729931710353, 0.13477914526301304)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-146850.454364272, 426.3546362508887, (
                -415.9457311532385, -382.1914042117224, -280.6962942706318,
                -117.50710043050587, -15.997998422093572)),
            "liability_cf": (146850.454364272, 426.3546362508887, (
                415.9457311532385, 382.1914042117224, 280.6962942706318, 117.50710043050587,
                15.997998422093572)),
        },
    },
    19: {"rows": 504, "months": (0, 125, 251, 377, 503),
        "result_cf": {
            "pols_if": (194.85707428435464, 0.8161555492273606, (
                0.8161555492273606, 0.6340084340286819, 0.3783402814072081,
                0.13015117391675357, 0.018045526649299613)),
            "pols_paying": (123.32791589410392, 0.5165568830451225, (
                0.5165568830451225, 0.40127328769156156, 0.23945714352997532,
                0.08237459732614417, 0.01142127993578483)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (145171.17512057442, 535.7415064092165, (
                535.7415064092165, 459.71759888667106, 303.03473709811686,
                116.30356671707885, 17.81263804175134)),
            "claims_survivor": (8473.426456311168, 109.47382957089661, (
                38.20535469984473, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (748.5333531309437, 2.7639132410146843, (
                2.6230742441186763, 2.207378013301648, 1.528708506578563,
                0.6194648295218593, 0.09967782389698453)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-154393.13493001653, 582.2418884346869, (
                -576.56993535318, -461.9249768999727, -304.5634456046954,
                -116.92303154660071, -17.912315865648328)),
            "liability_cf": (154393.13493001653, 582.2418884346869, (
                576.56993535318, 461.9249768999727, 304.5634456046954, 116.92303154660071,
                17.912315865648328)),
        },
    },
    20: {"rows": 738, "months": (0, 184, 368, 552, 737),
        "result_cf": {
            "pols_if": (405.8651362043583, 0.9890608334275601, (
                0.9890608334275601, 0.8710255382835609, 0.6107185094329436,
                0.2230984357588335, 0.014920977749298115)),
            "pols_paying": (405.8651362043583, 0.9890608334275601, (
                0.9890608334275601, 0.8710255382835609, 0.6107185094329436,
                0.2230984357588335, 0.014920977749298115)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (84681.04497244554, 206.00425147769784, (
                0.0, 202.93954489172484, 166.84717458247016, 70.76115384910354,
                5.4943493536846795)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1822.1560581291476, 5.220759739076744, (
                4.945304167137801, 3.2669521765109684, 2.8638060671468684,
                1.3275647839632982, 0.11100616898507173)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-86503.20103057468, 209.22348314128718, (
                -4.945304167137801, -206.2064970682358, -169.71098064961703,
                -72.08871863306683, -5.605355522669751)),
            "liability_cf": (86503.20103057468, 209.22348314128718, (
                4.945304167137801, 206.2064970682358, 169.71098064961703, 72.08871863306683,
                5.605355522669751)),
        },
    },
    21: {"rows": 661, "months": (0, 165, 330, 495, 660),
        "result_cf": {
            "pols_if": (348.5325984855881, 0.9336148673387956, (
                0.9336148673387956, 0.8139259578160492, 0.5764975791671382,
                0.23965673327369755, 0.030509775773206006)),
            "pols_paying": (195.41991247010816, 0.534125549306711, (
                0.534125549306711, 0.4563379303733957, 0.3232206930078785,
                0.1343665927004197, 0.017105693458725892)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (156523.68105592584, 353.8380580998919, (
                0.0, 345.99714312487185, 281.69837030833213, 134.60950112713397,
                19.50306887906497)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1394.1410802779533, 4.668074336693978, (
                4.668074336693978, 2.9632255061098163, 2.585246050891162,
                1.3237885554262492, 0.20758338725585573)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-157917.82213620382, 356.77996362892054, (
                -4.668074336693978, -348.9603686309817, -284.2836163592233,
                -135.93328968256023, -19.710652266320825)),
            "liability_cf": (157917.82213620382, 356.77996362892054, (
                4.668074336693978, 348.9603686309817, 284.2836163592233, 135.93328968256023,
                19.710652266320825)),
        },
    },
    22: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.024361478276549314, 0.024361478276549314, (
                0.024361478276549314,)),
            "pols_paying": (0.01480815680376722, 0.01480815680376722, (
                0.01480815680376722,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "zuzahlungen": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (69.3600754011424, 69.3600754011424, (
                69.3600754011424,)),
            "claims_survivor": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.07308443482964794, 0.07308443482964794, (
                0.07308443482964794,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-69.43315983597205, 69.43315983597205, (
                -69.43315983597205,)),
            "liability_cf": (69.43315983597205, 69.43315983597205, (
                69.43315983597205,)),
        },
    },
    23: {"rows": 927, "months": (0, 231, 463, 694, 926),
        "result_cf": {
            "pols_if": (606.6125500673936, 1.0, (
                0.0, 0.9481925849055562, 0.7802885193249091, 0.38373940817216134,
                0.032209245824926964)),
            "pols_paying": (379.5326219860656, 1.0, (
                0.0, 0.5535362566698011, 0.4287290996089085, 0.21084540766080473,
                0.017697352478734732)),
            "premiums": (113761.90539431473, 6000.0, (
                0.0, 4838.386818694689, 0.0, 0.0, 0.0)),
            "zuzahlungen": (51236.275108504655, 2800.0, (
                0.0, 1992.730524011284, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (264968.304412322, 595.5138132597659, (
                0.0, 0.0, 574.9210949889424, 341.58243516699264, 34.63744002180275)),
            "claims_survivor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3708.728653057792, 255.0, (
                0.0, 6.291024286471355, 4.12179204968357, 2.6898128521335187,
                0.30407944498162)),
            "commissions": (6437.82023836139, 4094.8475308190996, (
                0.0, 102.46676014058959, 0.0, 0.0, 0.0)),
            "net_cf": (-110116.67280092182, 8417.541309150662, (
                0.0, 6722.359558278912, -579.042887038626, -344.27224801912615,
                -34.94151946678437)),
            "liability_cf": (110116.67280092182, 8417.541309150662, (
                -0.0, -6722.359558278912, 579.042887038626, 344.27224801912615,
                34.94151946678437)),
        },
    },
    24: {"rows": 847, "months": (0, 211, 423, 634, 846),
        "result_cf": {
            "pols_if": (512.8415251219947, 1.0, (
                0.0, 0.9250599931177944, 0.714057492248012, 0.30632416868297185,
                0.021660345162290075)),
            "pols_paying": (352.0957699950392, 1.0, (
                0.0, 0.585484111609654, 0.45193751713118235, 0.1938770837569644,
                0.01370915188079808)),
            "premiums": (120760.70855274083, 9180.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zuzahlungen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (172928.45442421213, 405.1526600874829, (
                0.0, 403.2572236584654, 368.6453764689889, 189.16535627103482,
                15.841236083088903)),
            "claims_survivor": (1150.8682893599225, 21.700176812039953, (
                0.0, 3.2031244731046327, 0.0, 0.0, 0.0)),
            "expenses": (2927.878115216964, 255.0, (
                0.0, 3.602880859273544, 3.6071642142146834, 1.9931349986775093,
                0.18425088607466644)),
            "commissions": (5564.729434437571, 3891.0188061464587, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-61811.22171048574, 8826.594303001324, (
                0.0, -410.06322899084364, -372.25254068320356, -191.15849126971233,
                -16.02548696916357)),
            "liability_cf": (61811.22171048574, 8826.594303001324, (
                -0.0, 410.06322899084364, 372.25254068320356, 191.15849126971233,
                16.02548696916357)),
        },
    },
}
# END generated fingerprint: Basis_DE_SEC
