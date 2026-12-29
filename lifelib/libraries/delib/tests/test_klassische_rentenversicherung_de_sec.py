"""RV_DE_SEC: the klassische Rentenversicherung in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: what an annuity in payment keeps of what it was granted and what of
today's scale reaches it, the declaration of the policy year under way, a contract whose
premium has changed since issue, the paid-up conversion ahead and the one behind, the
*Rentenbeginn* on either side of the valuation date, a policy year that has not closed yet,
instalments still due, the opening accounts that cannot be, the charge table, which the
model point reader reads, and the checks at a million policies, each on the fault it is for;
and C4, the compiled model against modelx, on the splice grid, at the contract's extremes
and where the caps bind (DELIB-SEC-PLAN.md §5, §6.3).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math
import textwrap

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, Spliced, cases, close, point, put, raised, reading, s_model, sec_model)
from de_sec_support import _rv_c4_also, compiled_case, compiled_mismatches, temp_inputs

SEC = "RV_DE_SEC"
FILE = "model_point_table_sec.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    years = proj["omega_age_max"] - proj["issue_age_min"]
    t = 12 * years + data["future_horizon_mth"] + 2
    k = years + 2
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "k": k, ("k", "timing"): (k, 3), "x": proj["omega_age_max"] + 1}


def _extremes():
    """The longest frames the contract allows: 103 years from issue at 18, on the longest
    *Aufschubzeit* the *Rentenfaktoren* reach, with a paid-up conversion in its last year
    whose test reads every account before it, and on the shortest; each issued at the
    valuation date and 120 months after it."""
    table = CASES.committed()
    late = table.loc[[12]].assign(issue_age=18, aufschub_y=57, prem_term_y=57, pup_year=57,
                                  payout_system="teildynamisch")
    soon = table.loc[[5]].assign(issue_age=18, aufschub_y=42, prem_term_y=42, pup_year=2)
    rows = pd.concat([late, soon, late.assign(duration_mth=-120),
                      soon.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _caps():
    """Points of each kind on inputs that bind every cap: deaths certain from the
    best-estimate loading, a cash-out of every paid-up conversion ahead, a *Stornoabzug*
    that takes the whole of both accounts, so that the § 169 floor is what a surrender is
    paid, and a guaranteed capital above every account."""
    rows = CASES.committed().loc[[1, 7, 13, 15, 17, 18, 20, 21, 23, 25]]
    edits = {"param_table.csv": _item("mort_be_factor", 10.0),
             "charge_table.csv": lambda t: _item("stornoabzug_rate", 1.0, "zillmer_25")(
                 _item("min_annuity_mth", 1e4, "zillmer_25")(t))}
    return rows.assign(guar_capital_pp=1e6), edits


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


def _item(item, value, charge_id=None):
    """An edit of *param_table.csv*, or of *charge_table.csv* and one charge set, that gives
    ``item`` this value."""
    def edit(table):
        hit = table["item"] == item
        if charge_id is not None:
            hit = hit & (table["charge_id"] == charge_id)
        assert hit.sum() == 1, (item, charge_id)
        return table.assign(value=table["value"].astype(object).where(~hit, value))
    return edit


ACCOUNTS = ("av_pp_init", "av_sur_pp_init", "spread_diff_pp_init", "prem_cum_pp_init",
            "alpha_amort_pp_init", "alpha_total_pp_init", "freq_load_init")
ANNUITY = ("annuity_guar_mth_pp_init", "annuity_sur_level_mth_pp_init",
           "annuity_sur_dyn_mth_pp_init", "pols_annuity_init")
PREMIUM = ("prem_gross_pp", "dynamik_rate", "premium_single_pp", "prem_freq",
           "freq_load_init", "alpha_amort_pp_init", "alpha_total_pp_init")
# What of it nothing reads either while a year of the § 169 spread is still to be charged.
SPREAD_ON = tuple(c for c in PREMIUM if c != "alpha_total_pp_init")
DEFERMENT = ("pup_year", "prem_term_y", "int_rate_guar", "annuity_rate_guar",
             "guar_capital_pp", "db_incl_surplus", "kapitalwahl_rate", "premium_form",
             "charge_id", "death_benefit_form", "decl_scenario_id", "rf_scenario_id")
NUMBER, ABOVE_0 = "a number, 0 or more", "a number above 0"
YEARS = "a whole number of years, 0 or more"
SOME_YEARS = "a whole number of years, 1 or more"
A_YEAR_S = ("alpha_total_pp_init must be from a tenth to ten times the acquisition charge "
            "of prem_gross_pp, a year's premium")
TENTH_PAID = "prem_cum_pp_init must be a tenth of a year's premium or more"
TENTH_MET = ("alpha_amort_pp_init must be a tenth or more of a year's premium, or of "
             "alpha_total_pp_init where that is less")
APART = ("spread_diff_pp_init must be other than 0 while the acquisition charge is spread, "
         "but on a policy paid up since")


def _blank(*columns):
    """``{column: None}``: what an extract leaves out."""
    return dict.fromkeys(columns)


# What S sums afresh over every exit so far, in every month: as many additions as the square
# of a frame of 1032 months, and as many reads modelx keeps, seven tenths of the time of a
# sweep of S and nine of its memory.  SummedLess takes the two cells out of the copy of S it
# reads.  T1 compares them on S's own points, and SummedLess.row asserts what they assert of
# each row of the splice.
SUMMED = frozenset({"check_decrement_closure", "check_decrement_closure_resid"})

CASES = Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).
    edits={"param_table.csv": _item("expense_infl", 0.0)},
    policy_years="k",
    annual=frozenset({"result_cf_annual", "result_pols"}),
    # Branches S's own points leave.  101: a Beitragssumme of 45 premiums at 40 permille, so
    # that the acquisition charge outruns the first year's premium and is met over two.
    # 102: a Rentenbeginn before the § 169 spread is over.  103: a Rentengarantiezeit that
    # outlasts the terminal age.  104: paid up on the larger of two death benefits, with the
    # surplus, and a guaranteed capital above its accounts.  105: half commuted and no
    # guarantee.  106: paid up at the first anniversary, with the spread still running after
    # it.  107: paid up for the last policy year alone, on a single premium.
    variants={101: (8, {"policy_id": "DE-RV-V101", "issue_age": 22, "aufschub_y": 45,
                        "prem_term_y": 45, "pup_year": 0, "charge_id": "zillmer_40",
                        "payout_system": "volldynamisch"}),
              102: (9, {"policy_id": "DE-RV-V102", "aufschub_y": 4, "prem_term_y": 4,
                        "kapitalwahl_rate": 0.0, "rgz_years": 3,
                        "payout_system": "teildynamisch"}),
              103: (10, {"policy_id": "DE-RV-V103", "rgz_years": 60}),
              104: (7, {"policy_id": "DE-RV-V104", "death_benefit_form": "max",
                        "db_incl_surplus": 1, "prem_freq": "monthly",
                        "guar_capital_pp": 60000.0}),
              105: (11, {"policy_id": "DE-RV-V105", "kapitalwahl_rate": 0.5,
                         "rgz_years": 0}),
              106: (3, {"policy_id": "DE-RV-V106", "prem_gross_pp": 20000.0,
                        "pup_year": 2}),
              107: (2, {"policy_id": "DE-RV-V107", "pup_year": 12})},
    splices=((1, 1), (1, 30), (1, 60), (1, 204), (1, 205), (1, 323), (1, 324), (2, 143),
             (4, 264), (4, 276), (5, 420), (6, 299), (7, 107), (7, 108), (8, 23), (11, 295),
             (14, 100), (101, 7), (101, 12), (102, 41), (102, 59), (103, 700), (105, 230),
             (106, 11), (106, 41), (107, 131),
             # the full grid's
             (1, 12), (1, 59), (1, 851), (2, 1), (2, 144), (3, 120), (3, 324), (4, 245),
             (4, 288), (5, 13), (5, 565), (6, 301), (7, 97), (8, 12), (9, 83), (10, 180),
             (10, 181), (12, 11), (12, 240), (13, 119), (13, 120), (14, 240), (101, 540),
             (101, 700), (102, 48), (103, 180), (104, 100), (104, 263), (105, 228),
             (106, 12), (107, 132)),
    futures=((1, 1), (3, 120), (7, 13), (8, 5), (102, 11), (10, 30), (107, 7)),
    full=frozenset({(1, 12), (1, 59), (1, 851), (2, 1), (2, 144), (3, 120), (3, 324),
                    (4, 245), (4, 288), (5, 13), (5, 565), (6, 301), (7, 97), (8, 12),
                    (9, 83), (10, 180), (10, 181), (12, 11), (12, 240), (13, 119),
                    (13, 120), (14, 240), (101, 540), (101, 700), (102, 48), (103, 180),
                    (104, 100), (104, 263), (105, 228), (106, 12), (107, 132),
                    (10, -30), (107, -7)}),
    coded={"pols_if_at": ("BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
           "claims": ("DEATH", "LAPSE", "COMMUTATION")},
    # The first projected policy year, which is history's end; and the amounts of an event
    # behind the valuation date, which RV_DE_S rebuilds from issue and this model does not
    # hold.  Ahead of the event they are S's
    # (test_an_event_still_ahead_is_the_projection_s_own).
    splice_exempt=SUMMED | {"k_start", "pup_value_pp", "pup_cashout", "capital_gross_pp",
                            "val_reserve_pp", "capital_conv_pp", "pols_surv_rb"},
    # What a policy year takes as it opens, and the balances before it, are behind a
    # valuation date inside the year; and its movements at fund level are weighted by the
    # policies in force then, not by those of the anniversary.
    year_exempt=frozenset({
        "prem_pp", "charge_acq_pp", "charge_acq_spread_pp", "charge_prem_pp",
        "charge_admin_pp", "charge_risk_pp", "charge_due_pp", "charge_from_prem_pp",
        "charge_from_av_pp", "prem_to_av_pp", "nar_pp", "db_base_pp",
        "av_pp", "alpha_cum_pp", "prem_cum_pp", "spread_diff_pp", "av_spread_pp",
        "prem_to_av", "int_credited", "bonus_credited", "av", "av_at", "av_release",
        "av_sur", "av_sur_at", "av_sur_release"}),
    # Of the cells at fund level, all but av_at and av_sur_at, which no other cell and no
    # report reads: T2 compares them.
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_if_y", "pols_death", "pols_lapse", "pols_surv_rb", "pols_commutation",
        "pols_annuitization", "pols_annuitized", "pols_annuity_init", "pols_annuity",
        "pols_exit_cum", "premiums", "claims", "annuity_payments", "expenses", "net_cf",
        "liability_cf", "av", "av_sur", "prem_to_av", "int_credited", "bonus_credited",
        "av_release", "av_sur_release", "pup_uplift"}),
    count_columns=("policy_count", "pols_annuity_init"),
    valuation_clock=("inflation_factor",),
    held=(("freq_load_table.csv", lambda t: t.assign(freq_load=t["freq_load"] + 0.01),
           ("freq_load", ("prem_pp", (16,)))),
          ("charge_table.csv", lambda t: _item("alpha_rate", 0.03, "zillmer_25")(
              _item("alpha_rate", 0.03, "zillmer_40")(t)),
           ("alpha_total_pp", ("charge_acq_spread_pp", (4,))))),
    # A quarter fewer annuities than a guarantee pays are fewer than the lives, and a
    # quarter less of an acquisition charge than the premiums have met less than they have.
    moves={"pols_annuity_init": (21, 0.35), "alpha_total_pp_init": (15, 2000.0)},
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "issue_age": (YEARS, (-1,)),
        "issue_year": ("a whole number from 1900 to 2200", (1899, 2201)),
        "aufschub_y": (SOME_YEARS, (0,)),
        "rgz_years": (YEARS, (-1,)),
        "pup_year": ("a whole number, 0 or more", (-1,)),
        "prem_term_y": (SOME_YEARS, (0,)),
        "int_rate_guar": ("a number from 0 to 0.1", (-0.001, 0.1001, 1.0)),
        "annuity_rate_guar": (ABOVE_0, (0.0, -28.0)),
        "guar_capital_pp": (NUMBER, (-1.0,)),
        "db_incl_surplus": ("0 or 1", (-1, 0.5, 2)),
        "kapitalwahl_rate": ("a number from 0 to 1",
                             (-0.1, 1.001, 30.0)),
        "prem_gross_pp": (ABOVE_0, (0.0, -3000.0)),
        "dynamik_rate": ("a number from 0 to 0.2", (-0.05, 0.2001, 5.0)),
        "premium_single_pp": (ABOVE_0, (0.0, -1.0)),
        "freq_load_init": ("a number from 0.5 to 1.5", (0.0, 0.05, 5.0, 105.0)),
        "av_pp_init": ("a number", ()),
        "av_sur_pp_init": ("a number", ()),
        "spread_diff_pp_init": ("a number", ()),
        "prem_cum_pp_init": (ABOVE_0, (0.0, -1.0)),
        "alpha_amort_pp_init": (ABOVE_0, (0.0, -1.0)),
        "alpha_total_pp_init": (ABOVE_0, (0.0, -1.0)),
        "annuity_guar_mth_pp_init": (ABOVE_0, (0.0, -1.0)),
        "annuity_sur_level_mth_pp_init": (NUMBER, (-1.0,)),
        "annuity_sur_dyn_mth_pp_init": (NUMBER, (-1.0,)),
        "pols_annuity_init": (NUMBER, (-0.5,)),
    },
    read_on={"prem_term_y": (1, 3), "prem_gross_pp": (1, 15), "dynamik_rate": (3, 16),
             "premium_single_pp": (2, 24), "freq_load_init": (6, 15),
             "av_pp_init": (14, 18), "av_sur_pp_init": (6, 19),
             "spread_diff_pp_init": (15, 20), "prem_cum_pp_init": (6, 18),
             "alpha_amort_pp_init": (14, 15), "alpha_total_pp_init": (15, 19),
             "annuity_guar_mth_pp_init": (21, 22),
             "annuity_sur_level_mth_pp_init": (21, 22),
             "annuity_sur_dyn_mth_pp_init": (21, 23), "pols_annuity_init": (21, 22)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        *((f"paid up in policy year {year}", put(3, pup_year=year),
           f"{FILE}: pup_year must be 0, or a policy year from 2 to aufschub_y; it is not "
           "at point_id [3]")
          for year in (1, 28)),
        ("in force without an account", put(18, av_pp_init=0.0),
         f"{FILE}: av_pp_init must be other than 0 on a policy in force before its "
         "Rentenbeginn; it is not at point_id [18]"),
        ("a surplus before the first anniversary", put(19, duration_mth=11),
         f"{FILE}: av_sur_pp_init must be 0 before the first anniversary, duration_mth 12; "
         "it is not at point_id [19]"),
        ("more of the acquisition charge met than there is",
         put(15, alpha_amort_pp_init=1290.0),
         f"{FILE}: alpha_amort_pp_init must be alpha_total_pp_init or less; it is not at "
         "point_id [15]"),
        *((f"{what} for a year's premium", put(15, prem_gross_pp=amount),
           f"{FILE}: {A_YEAR_S}; it is not at point_id [15]")
          for what, amount in (("a monthly instalment", 150.0),
                               ("the premiums of the whole term", 27 * 1800.0))),
        ("a rate for the acquisition charge met", put(15, alpha_amort_pp_init=0.025),
         f"{FILE}: {TENTH_MET}; it is not at point_id [15]"),
        ("a monthly instalment for the premiums paid", put(15, prem_cum_pp_init=157.5),
         f"{FILE}: {TENTH_PAID}; it is not at point_id [15]"),
        ("a § 169 account that is the policy's own", put(15, spread_diff_pp_init=0.0),
         f"{FILE}: {APART}; it is not at point_id [15]"),
        *((f"{column} before the Rentenbeginn", put(20, **{column: value}),
           f"{FILE}: {column} must be 0 before the Rentenbeginn, duration_mth 12 * "
           "aufschub_y; it is not at point_id [20]")
          for column, value in zip(ANNUITY[:3], (5.0, -5.0, "x"))),
        *((f"a level part of {value} on a growing annuity",
           put(23, annuity_sur_level_mth_pp_init=value),
           f"{FILE}: annuity_sur_level_mth_pp_init must be 0 where payout_system is "
           "volldynamisch; it is not at point_id [23]")
          for value in (5.0, -5.0)),
        *((f"growth of {value} on a level annuity",
           put(22, annuity_sur_dyn_mth_pp_init=value),
           f"{FILE}: annuity_sur_dyn_mth_pp_init must be 0 where payout_system is "
           "konstant; it is not at point_id [22]")
          for value in (5.0, -5.0)),
        ("growth in the first payout year", put(21, duration_mth=276),
         f"{FILE}: annuity_sur_dyn_mth_pp_init must be 0 through the first payout year, "
         "duration_mth 12 * (aufschub_y + 1) or less; it is not at point_id [21]"),
        ("fewer annuities than lives", put(21, pols_annuity_init=0.29),
         f"{FILE}: pols_annuity_init must be policy_count or more in the "
         "Rentengarantiezeit; it is not at point_id [21]"),
        ("no annuities in the guarantee", put(22, pols_annuity_init=0.0),
         f"{FILE}: pols_annuity_init must be policy_count or more in the "
         "Rentengarantiezeit; it is not at point_id [22]"),
        ("more annuities than lives at the Rentenbeginn", put(22, duration_mth=324),
         f"{FILE}: pols_annuity_init must be policy_count at the Rentenbeginn, "
         "duration_mth 12 * aufschub_y; it is not at point_id [22]"),
        *((f"{value} annuities past the guarantee", put(23, pols_annuity_init=value),
           f"{FILE}: pols_annuity_init must be 0 where no Rentengarantiezeit runs; it is "
           "not at point_id [23]")
          for value in (0.4, -0.4)),
        ("annuities before the Rentenbeginn", put(20, pols_annuity_init=0.5),
         f"{FILE}: pols_annuity_init must be 0 where no Rentengarantiezeit runs; it is not "
         "at point_id [20]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in (*ACCOUNTS, *ANNUITY)),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a blank sex in payment", put(22, sex=None),
         f"{FILE}: sex must be M or F; it is not at point_id [22]"),
        ("a premium form that is neither", put(5, premium_form="flexibel"),
         f"{FILE}: premium_form must be laufend or einmal; it is not at point_id [5]"),
        ("a death benefit that is none", put(5, death_benefit_form="summe"),
         f"{FILE}: death_benefit_form must be prem_refund, deckungskapital or max; it is "
         "not at point_id [5]"),
        ("a payout system that is none", put(23, payout_system="fallend"),
         f"{FILE}: payout_system must be konstant, teildynamisch or volldynamisch; it is "
         "not at point_id [23]"),
        ("a Zahlweise with no row", put(5, prem_freq="weekly"),
         "freq_load_table.csv has no row for the prem_freq of point_id [5]"),
        ("a charge set with no rows", put(5, charge_id="zillmer_0"),
         "charge_table.csv has no charge set for the charge_id of point_id [5]"),
        ("a Rentenfaktor scenario with no rows", put(5, rf_scenario_id="mid"),
         "rentenfaktor_table.csv has no scenario for the rf_scenario_id of point_id [5]"),
        ("a declaration with no rows", put(5, decl_scenario_id="mid"),
         "decl_rate_table.csv has no scenario for the decl_scenario_id of point_id [5]"),
    ),
    tables=(
        ("mortality without its improvement", "mort_table.csv",
         lambda t: t.drop(columns="improve"), "mort_table.csv has no improve column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "X", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("q_base", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: q_base must be a number from 0 to 1; it is not on line [8]"),
        ("an improvement in per cent", "mort_table.csv", _cell("improve", 1.5, 9),
         "mort_table.csv: improve must be a number from -0.5 to 0.5; it is not on line "
         "[9]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages of sex M must run from 18 to 120 without a gap or a "
         "repeat"),
        ("mortality that stops at 100", "mort_table.csv", lambda t: t[t["age"] <= 100],
         "point_id 1: mort_table.csv has no rate at age 101"),
        ("mortality that starts at 41", "mort_table.csv", lambda t: t[t["age"] > 40],
         "point_id 3: mort_table.csv has no rate at age 40"),
        ("declarations without a year column", "decl_rate_table.csv",
         lambda t: t.drop(columns="calendar_year"),
         "decl_rate_table.csv has no calendar_year column"),
        ("a blank declaration scenario", "decl_rate_table.csv", _cell("scenario_id", None),
         "decl_rate_table.csv: scenario_id must be given; it is not on line [2]"),
        ("half a declaration year", "decl_rate_table.csv",
         _cell("calendar_year", 2005.5, 3),
         "decl_rate_table.csv: calendar_year must be a whole number from 1900 to 2200; it "
         "is not on line [3]"),
        ("a declaration in per cent", "decl_rate_table.csv", _cell("decl_rate", 2.55, 4),
         "decl_rate_table.csv: decl_rate must be a number from 0 to 0.2; it is not on line "
         "[4]"),
        ("a declaration year missing", "decl_rate_table.csv", lambda t: t.drop(index=5),
         "decl_rate_table.csv: the calendar years of scenario base must run without a gap "
         "or a repeat"),
        ("Rentenfaktoren without their column", "rentenfaktor_table.csv",
         lambda t: t.drop(columns="annuity_rate_curr"),
         "rentenfaktor_table.csv has no annuity_rate_curr column"),
        ("a blank Rentenfaktor scenario", "rentenfaktor_table.csv",
         _cell("rf_scenario_id", None),
         "rentenfaktor_table.csv: rf_scenario_id must be given; it is not on line [2]"),
        ("a Rentenfaktor age past 150", "rentenfaktor_table.csv", _cell("age", 151, 3),
         "rentenfaktor_table.csv: age must be a whole number from 0 to 150; it is not on "
         "line [3]"),
        ("a Rentenfaktor of nothing", "rentenfaktor_table.csv",
         _cell("annuity_rate_curr", 0.0, 4),
         "rentenfaktor_table.csv: annuity_rate_curr must be a number above 0; it is not on "
         "line [4]"),
        ("a Rentenfaktor age twice", "rentenfaktor_table.csv",
         lambda t: pd.concat([t, t.head(1)]),
         "rentenfaktor_table.csv: the ages of scenario base must run without a gap or a "
         "repeat"),
        ("Rentenfaktoren that stop at 66", "rentenfaktor_table.csv",
         lambda t: t[t["age"] <= 66],
         "point_id 1: rentenfaktor_table.csv has no factor at age 67"),
        ("Rentenfaktoren that start at 68", "rentenfaktor_table.csv",
         lambda t: t[t["age"] >= 68],
         "point_id 1: rentenfaktor_table.csv has no factor at age 67"),
        ("lapses without their column", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("a lapse rate below 0", "lapse_table.csv", _cell("lapse_rate", -0.01, 4),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=0),
         "lapse_table.csv: the durations must run from 1 without a gap or a repeat"),
        ("surcharges without their column", "freq_load_table.csv",
         lambda t: t.drop(columns="freq_load"),
         "freq_load_table.csv has no freq_load column"),
        ("a Zahlweise twice", "freq_load_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "freq_load_table.csv: prem_freq must appear once; it does not at prem_freq "
         "['annual']"),
        ("a surcharge without its 1", "freq_load_table.csv", _cell("freq_load", 0.05),
         "freq_load_table.csv: freq_load must be a number from 0.5 to 1.5; it is not at "
         "prem_freq ['annual']"),
        ("assumptions without their column", "param_table.csv",
         lambda t: t.drop(columns="value"), "param_table.csv has no value column"),
        ("no terminal age", "param_table.csv", lambda t: t[t["item"] != "omega_age"],
         "param_table.csv: omega_age must be given once, not 0 times"),
        ("an assumption twice", "param_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "param_table.csv: expense_acq_pp must be given once, not 2 times"),
        *((f"{item} of {value}", "param_table.csv", _item(item, value),
           f"param_table.csv: {item} must be {rule}, not {value}")
          for item, value, rule in (
              ("expense_acq_pp", -1.0, NUMBER), ("expense_maint_pp", "x", NUMBER),
              ("expense_annuity_pp", float("inf"), NUMBER),
              ("expense_claim_pp", -120.0, NUMBER),
              ("expense_infl", 2.0, "a number from -1 to 1"),
              ("mort_be_factor", -1.15, "a number from 0 to 10"),
              ("mort_be_factor", 115.0, "a number from 0 to 10"),
              ("mort_base_year", 2005.5, "a whole number from 1900 to 2200"),
              ("omega_age", 120.5, "a whole number, 1 or more"),
              ("val_reserve_rate", 1.5, "a number from 0 to 1"),
              ("sur_ann_rate", 12.0, "a number from 0 to 1"),
              ("sur_ann_growth", 1.0, "a number from 0 to 0.2"),
              ("sur_ann_theta", -0.5, "a number from 0 to 1"),
              ("roll_fwd_tol", -1e-09, "a number from 0 to 1"))),
    ),
    not_issued=(
        ("a life under 18", 8, {"issue_age": 17},
         "issue_age 17 is below issue_age_min, 18"),
        ("a Rentenbeginn at the terminal age", 13, {"issue_age": 111},
         "the Rentenbeginn falls at age 121, not before omega_age, 121"),
        ("in force past the terminal age", 23, {"duration_mth": 828},
         "duration_mth 828 is at or past the terminal age, policy month 828"),
    ),
    # New business; in force at an anniversary; a Beitragsfreistellung ahead, and one
    # behind; an annuity inside its guarantee, and one past it; and a single premium still
    # to come.
    sampled=(1, 6, 17, 18, 21, 23, 24),
    unread=(
        ("the opening columns of new business", 3, {}, _blank(*ACCOUNTS, *ANNUITY)),
        ("the annuity before the Rentenbeginn", 15, {},
         _blank(*ANNUITY, "premium_single_pp")),
        ("the premiums paid where the account is the benefit", 16, {},
         _blank("prem_cum_pp_init")),
        ("the premium of a policy paid up", 18, {}, _blank(*PREMIUM, "prem_term_y")),
        ("the premium past the paying term", 14, {"prem_term_y": 8}, _blank(*PREMIUM)),
        ("the premium inside the last paying year", 20, {}, _blank(*PREMIUM)),
        ("a single premium in force, its spread still running", 19, {},
         _blank("prem_term_y", *SPREAD_ON)),
        ("the premium of a policy paid up, its spread still running", 15, {"pup_year": 2},
         _blank("prem_term_y", *SPREAD_ON)),
        ("a spread that ends with the Aufschubzeit", 19, {"issue_age": 60, "aufschub_y": 2},
         _blank("prem_term_y", *PREMIUM)),
        ("a Zahlweise in force", 6, {}, _blank("prem_freq")),
        ("the Aufschubzeit and the surplus of a level annuity on its anniversary", 22,
         {"duration_mth": 372},
         _blank(*DEFERMENT, *ACCOUNTS, *PREMIUM, "annuity_sur_level_mth_pp_init",
                "annuity_sur_dyn_mth_pp_init")),
        ("the level part of a growing annuity inside a policy year", 23,
         {"duration_mth": 425},
         _blank(*DEFERMENT, *ACCOUNTS, *PREMIUM, "annuity_sur_level_mth_pp_init",
                "pols_annuity_init")),
        ("the growth of a first payout year", 21,
         {"duration_mth": 270, "annuity_sur_dyn_mth_pp_init": 0.0},
         _blank("annuity_sur_dyn_mth_pp_init")),
    ),
    past="the terminal age",
    text_columns=("policy_id", "sex", "premium_form", "prem_freq", "charge_id",
                  "death_benefit_form", "decl_scenario_id", "rf_scenario_id",
                  "payout_system"),
    sizes=_sizes,
    extremes=_extremes,
    stale=None,
)


class SummedLess(Spliced):
    """The splice on a copy of S without :data:`SUMMED`, holding one SEC row at a time.

    The frames of this product run to 1032 months, and its splice to some sixty rows.
    """

    def sec_table(self, derived, future=()):
        """The base's, the first of whose calls precedes every projection of S."""
        for name in SUMMED & set(self.s.Projection.cells):
            delattr(self.s.Projection, name)
        return super().sec_table(derived, future)

    def s_point(self, point_id):
        """The base's, and the accounts inside a policy year at the timings no report
        reads."""
        if point_id not in self._swept:
            proj = projection(self.s, point_id)
            for k in range(proj.k_start(), proj.proj_len_y()):
                for cell in ("av_pp_at", "av_sur_pp_at", "av_at", "av_sur_at"):
                    for timing in ("AFT_PREM", "AFT_INT"):
                        proj.cells[cell](k, timing)
                for cell in ("spread_diff_pp_at", "av_spread_pp_at"):
                    proj.cells[cell](k, "AFT_INT")
        return super().s_point(point_id)

    def row(self, kind, s_point, month):
        """The base's, after letting go of the row before it, and with every policy carried
        into it accounted for: the exits of every month add up to them, on a row opened
        part-way through a policy year, past a *Beitragsfreistellung* or in payment too.
        T2 cannot compare that, S's cells of it being :data:`SUMMED`."""
        for key in list(getattr(self, "_held", ())):
            del self.sec.Projection[key]
        label = self.label(kind, s_point, month)
        self._held = [list(self.table.index).index(label)]
        proj, d = super().row(kind, s_point, month)
        assert proj.check_decrement_closure() is True, label
        assert proj.pols_exit_cum(proj.proj_len() - 1) == pytest.approx(
            proj.policy_count(), rel=1e-12), label
        return proj, d


@pytest.fixture(scope="module")
def spliced(cases, tmp_path_factory):  # noqa: F811 -- the fixture of the module's name
    """S and SEC on the splice's inputs (:class:`SummedLess`)."""
    pair = SummedLess(cases, tmp_path_factory.mktemp("spliced"))
    yield pair
    pair.close()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


def _in_force_at(s_point, months, **terms):
    """The committed row of ``s_point``, a point of S, in force at each of ``months`` on the
    state S carries into it, and on ``terms`` in place of its own; labelled by the month."""
    row = CASES.committed().loc[[s_point.point_id]]
    return pd.concat([
        row.assign(**{column: carried(s_point, month)
                      for column, carried in CASES.spec.state.items()},
                   policy_count=s_point.pols_if(month), duration_mth=month, **terms)
        .set_axis(pd.Index([month], name="point_id")) for month in months])


# ---------------------------------------------------------------------------
# What a policy in force brings, and what of today reaches it


def test_an_event_still_ahead_is_the_projection_s_own(spliced):
    """The conversion of a *Rentenbeginn* ahead, and the paid-up value of a
    *Beitragsfreistellung* ahead, are S's; of one behind the valuation date nothing is
    rebuilt.

    ``splice_exempt`` leaves these cells out of T2, because on a row past the event S still
    rebuilds it from issue.
    """
    conversion = ("capital_gross_pp", "val_reserve_pp", "capital_conv_pp", "pols_surv_rb")
    ahead = behind = freed = settled = 0
    for key, label in enumerate(spliced.table.index):
        s = spliced.s_point(spliced.ids[spliced.table.at[label, "source_policy_id"]])
        p = projection(spliced.sec, key)
        if p.in_payment():
            behind += 1
            assert all(p.cells[name]() == 0.0 for name in conversion), label
            assert p.annuity_guar_mth_pp() == p.annuity_guar_mth_pp_init() > 0.0, label
        else:
            ahead += 1
            for name in conversion:
                assert close(p.cells[name](), s.cells[name]()), (label, name)
        if p.pup_ahead():
            freed += 1
            assert close(p.pup_value_pp(), s.pup_value_pp()) and p.pup_value_pp() > 0.0
            assert p.pup_cashout() is s.pup_cashout()
        else:
            settled += p.pup_year() > 0
            assert p.pup_value_pp() == 0.0 and p.pup_cashout() is False, label
        del p, spliced.sec.Projection[key]
    assert min(ahead, behind, freed, settled) >= 3, (ahead, behind, freed, settled)


def test_an_annuity_in_payment_keeps_what_it_was_granted(tmp_path):
    """What has been granted is the policy's, what is declared next is today's: by each of
    the three systems, on a granted surplus that is not today's scale's.

    Every point is given a guaranteed annuity of 200.00 a month.  Today's scale is 12 % of
    it level, growth of 1.5 % a year, and the half of each on the *teildynamische Rente*.
    Point 21 is 295 months old, seven into its policy year: it draws the level part of
    20.00 and the growth of 5.00 it is given to month 4, and from month 5 the level part of
    today, 12.00, and the growth it had, grown with the guaranteed annuity by 0.75 %.  Point
    22, 378 months old, draws its 30.00 to month 5 and today's 24.00 from month 6.  For
    point 23 the valuation date is an anniversary, so its 40.00 has grown by 1.5 % in month
    0; seven months earlier the same annuity grows in month 7.
    """
    table = put(21, annuity_guar_mth_pp_init=200.0, annuity_sur_level_mth_pp_init=20.0,
                annuity_sur_dyn_mth_pp_init=5.0)(CASES.committed())
    table = put(22, annuity_guar_mth_pp_init=200.0,
                annuity_sur_level_mth_pp_init=30.0)(table)
    table = put(23, annuity_guar_mth_pp_init=200.0,
                annuity_sur_dyn_mth_pp_init=40.0)(table)
    earlier = put(23, duration_mth=425)(table)
    steps = {21: ((0, 225.0), (4, 225.0), (5, 218.5375), (16, 218.5375),
                  (17, 220.08653125)),
             22: ((0, 230.0), (5, 230.0), (6, 224.0), (593, 224.0)),
             23: ((0, 243.6), (11, 243.6), (12, 247.254))}
    with reading(CASES.inputs(tmp_path / "in", table), "granted") as model:
        for label, amounts in steps.items():
            p = point(model, label)
            for t, amount in amounts:
                assert p.annuity_pp(t) == pytest.approx(amount, rel=1e-14), (label, t)
                assert p.annuity_payments(t) == p.annuity_pp(t) * p.pols_annuity(t)
        p = point(model, 21)
        assert p.annuity_sur_level_mth_pp(25) == pytest.approx(12.0, rel=1e-14)
        assert p.annuity_sur_dyn_mth_pp(25) == pytest.approx(6.5375, rel=1e-14)
    with reading(CASES.inputs(tmp_path / "earlier", earlier), "granted") as model:
        p = point(model, 23)
        assert [p.annuity_pp(t) for t in (0, 6, 7, 18, 19)] == pytest.approx(
            [240.0, 240.0, 243.6, 243.6, 247.254], rel=1e-14)


def test_the_guarantee_is_paid_on_where_the_annuitant_has_died(tmp_path):
    """An extract holds annuities whose annuitant is dead and whose *Rentengarantiezeit*
    runs on: no policy in force, and an annuity to pay until it ends.

    Point 21's guarantee ends at policy month 384, month 89 of the frame.
    """
    rows = put(21, policy_count=0.0, pols_annuity_init=1.0)(CASES.committed().loc[[21]])
    with reading(CASES.inputs(tmp_path, rows), "dead") as model:
        p = point(model, 21)
        df = p.result_cf()
        assert (df["pols_if"] == 0.0).all()
        assert (df["pols_annuity"] == [1.0] * 89 + [0.0] * (len(df) - 89)).all()
        assert df["annuity_payments"].iloc[88] == p.annuity_pp(88) > 200.0
        assert (df["expenses"].iloc[:89] > 0.0).all()
        assert (df.iloc[89:] == 0.0).all().all()
        assert all(p.cells[name]() is True for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))


def test_today_s_payout_basis_reaches_a_policy_where_it_still_can(tmp_path, sec_model):
    """Today's *Rentenfaktoren* strike a conversion still ahead, where they beat the
    guaranteed one, and move no annuity in payment; today's surplus scale moves an annuity
    in payment from its next anniversary."""
    richer = {"rentenfaktor_table.csv":
              lambda t: t.assign(annuity_rate_curr=1.1 * t["annuity_rate_curr"])}
    with reading(CASES.inputs(tmp_path / "f", edits=richer), "factor") as model:
        for label in (21, 22, 23):
            assert point(model, label).result_cf().equals(
                point(sec_model, label).result_cf()), label
        for label in (1, 6, 14, 15, 17, 18, 19, 20):
            now, was = point(model, label), point(sec_model, label)
            t = was.rb_mth() - was.duration_mth_init()
            factor = max(was.annuity_rate_guar(), 1.1 * was.annuity_rate_curr())
            assert factor > was.annuity_rate_appl(), label
            assert now.annuity_payments(t) == pytest.approx(
                was.annuity_payments(t) * factor / was.annuity_rate_appl(), rel=1e-12)
            assert (now.result_cf().iloc[:t] == was.result_cf().iloc[:t]).all().all()
    scale = {"param_table.csv": lambda t: _item("sur_ann_growth", 0.0)(
        _item("sur_ann_rate", 0.0)(t))}
    with reading(CASES.inputs(tmp_path / "s", edits=scale), "scale") as model:
        for label, first in ((21, 5), (22, 6), (23, 0)):
            now, was = point(model, label), point(sec_model, label)
            row = CASES.committed().loc[label]
            for t in range(30):
                want = (was.annuity_pp(t) if t < first
                        else row["annuity_guar_mth_pp_init"]
                        + row["annuity_sur_dyn_mth_pp_init"])
                assert now.annuity_pp(t) == pytest.approx(want, rel=1e-14), (label, t)


def test_a_declaration_reaches_a_policy_at_its_next_anniversary(tmp_path, sec_model):
    """The declared rate is read at the calendar year a policy year began in, so a cut from
    2035 on leaves the credit of the year begun in 2034, and takes the interest surplus of
    every year after it.

    Point 16, issued in 2026, is 101 months old, in its ninth policy year, begun in 2034.
    """
    cut = {"decl_rate_table.csv": lambda t: t.assign(
        decl_rate=t["decl_rate"].where(t["calendar_year"] < 2035, 0.0))}
    with reading(CASES.inputs(tmp_path, edits=cut), "cut") as model:
        now, was = point(model, 16), point(sec_model, 16)
        assert was.k_start() == 8
        assert [was.calendar_year(t) for t in (0, 6, 7)] == [2034, 2034, 2035]
        assert now.bonus_credited_pp(8) == was.bonus_credited_pp(8) > 0.0
        assert now.av_sur_pp(9) == was.av_sur_pp(9) == now.av_sur_pp(20)
        assert now.bonus_credited_pp(9) == 0.0 < was.bonus_credited_pp(9)
        assert now.result_cf().iloc[:7].equals(was.result_cf().iloc[:7])


def test_a_new_surcharge_moves_no_cash_flow_of_a_policy_in_force(tmp_path, sec_model):
    """*freq_load_table.csv* prices new business, whose first premium follows it: a policy
    in force keeps the multiplier its premium was written with, in every flow."""
    dearer = {"freq_load_table.csv": lambda t: t.assign(freq_load=t["freq_load"] + 0.1)}
    with reading(CASES.inputs(tmp_path, edits=dearer), "dearer") as model:
        for label, row in CASES.committed().iterrows():
            now, was = point(model, label), point(sec_model, label)
            if row["duration_mth"] > 0:
                assert now.result_cf().equals(was.result_cf()), label
            else:
                assert (now.prem_pp(0) > was.prem_pp(0)) is (
                    row["premium_form"] == "laufend"), label


def test_a_contract_changed_since_keeps_the_acquisition_charge_it_was_written_with(
        tmp_path, sec_model):
    """The charge struck at issue stands whatever has become of the premium since: it runs
    its § 169 spread to the end, and what of it is outstanding is what the premiums still to
    come are charged, whatever they are.

    Point 15, thirty months in, was written on 27 premiums of 1,890.00 €, a charge of
    1,275.75 € and 255.15 € of it a year.  Its premium is halved here, as it is on point 3,
    new business, whose charge halves with it; and on a second copy 275.75 € of the charge
    are still to be met.
    """
    table = CASES.committed()
    halved = put(3, prem_gross_pp=900.0)(put(15, prem_gross_pp=900.0)(table))
    halved = pd.concat([halved, halved.loc[[15]].assign(alpha_amort_pp_init=1000.0)
                        .set_axis(pd.Index([26], name="point_id"))])
    folder = CASES.inputs(tmp_path, halved, source=[*table.index, 15])
    with reading(folder, "halved") as model:
        assert point(model, 3).alpha_total_pp() == pytest.approx(
            0.5 * point(sec_model, 3).alpha_total_pp(), rel=1e-14)
        was, now, owing = (point(m, label) for m, label in (
            (sec_model, 15), (model, 15), (model, 26)))
        for p in (now, owing):
            assert p.prem_pp(3) == 945.0 == 0.5 * was.prem_pp(3)
            assert p.alpha_total_pp() == was.alpha_total_pp() == pytest.approx(1275.75)
            assert [p.charge_acq_spread_pp(k) for k in range(2, 6)] == pytest.approx(
                [0.0, 255.15, 255.15, 0.0], rel=1e-14)
        assert [now.charge_acq_pp(k) for k in (3, 4)] == [0.0, 0.0]
        assert [owing.charge_acq_pp(k) for k in (3, 4)] == pytest.approx([275.75, 0.0])
        for k in (3, 4):
            assert now.spread_diff_pp(k + 1) == was.spread_diff_pp(k + 1)
            assert owing.spread_diff_pp(k + 1) == pytest.approx(
                1.01 * (owing.spread_diff_pp(k) + owing.charge_acq_pp(k) - 255.15))


def test_a_contract_whose_dynamik_ended_is_stated_by_the_premium_it_now_pays(tmp_path):
    """A policy whose *Dynamik* has ended gives the premium it now pays, a
    ``dynamik_rate`` of 0 and the acquisition charge it was written with, and runs on as the
    contract does.

    The contract is formed on ``RV_DE_S``: point 12, 1,500.00 € a year rising by 5 %, its
    premium held at that of policy year 15, and then at that of year 3, on the acquisition
    charge of the premiums as written, 1,443.95 €.  In force at month 180 it pays 2,969.90 €
    and converts 64,003.83 €; at month 30, its § 169 spread still running, its fifth year's
    surrender value is 6,524.79 €.
    """
    clocked = ["expenses", "liability_cf", "net_cf"]
    with reading(model_path(CASES.twin), "ended") as s:
        for month, last, premium, cell, args, amount in (
                (180, 14, 2969.90, "capital_conv_pp", (), 64003.83),
                (30, 2, 1653.75, "cv_pp", (4,), 6524.79)):
            s.Projection.cells["prem_pp"].formula = (
                f"lambda k: prem_pp_sched(min(k, {last})) if prem_pp_sched(k) > 0.0 "
                "else 0.0")
            was = projection(s, 12)
            assert was.prem_pp(21) == pytest.approx(premium, abs=0.005)
            assert was.alpha_total_pp() == pytest.approx(1443.95, abs=0.005)
            rows = _in_force_at(was, [month], prem_gross_pp=1500.0 * 1.05 ** last,
                                dynamik_rate=0.0)
            with reading(CASES.inputs(tmp_path / str(month), rows), "ended") as model:
                now = point(model, month)
                assert now.cells[cell](*args) == pytest.approx(
                    was.cells[cell](*args), rel=1e-12)
                assert now.cells[cell](*args) == pytest.approx(amount, abs=0.005)
                have = now.result_cf().drop(columns=clocked)
                want = was.result_cf().drop(columns=clocked).iloc[month:]
                pd.testing.assert_frame_equal(have, want.set_axis(have.index), rtol=1e-12)


def test_a_tariff_without_an_acquisition_charge_asks_for_none(tmp_path):
    """On a charge set whose ``alpha_rate`` is 0 a policy in force brings no acquisition
    charge, 0 or blank, and no § 169 account of its own, and is charged none; one that
    brings a charge is refused."""
    free = {"charge_table.csv": _item("alpha_rate", 0.0, "zillmer_25")}
    none = CASES.committed().loc[[15, 19]].assign(
        alpha_total_pp_init=[0.0, None], alpha_amort_pp_init=None, spread_diff_pp_init=0.0)
    with reading(CASES.inputs(tmp_path / "none", none, free), "none") as model:
        for label in (15, 19):
            p = point(model, label)
            assert all(p.charge_acq_pp(k) == p.charge_acq_spread_pp(k) == 0.0
                       for k in range(p.k_start(), 6)), label
    some = none.assign(alpha_total_pp_init=[None, 1250.0])
    with reading(CASES.inputs(tmp_path / "some", some, free), "some") as model:
        assert raised(model.Data.model_point_table) == (
            f"ValueError: {FILE}: alpha_total_pp_init must be 0 where the charge set has "
            "no acquisition charge; it is not at point_id [19]")


def test_a_conversion_behind_the_valuation_date_is_not_tested_again(tmp_path):
    """§ 165 VVG tests the *Mindestversicherungsleistung* when a contract is made premium
    free: a higher minimum of today cashes out point 17, eight months before it, whole at
    the end of that policy year, and not point 18, 42 months after it."""
    dear = {"charge_table.csv": _item("min_annuity_mth", 1000.0, "zillmer_25")}
    with reading(CASES.inputs(tmp_path, edits=dear), "minimum") as model:
        p = point(model, 17)
        assert p.pup_ahead() and p.pup_cashout() and p.lapse_rate(0) == 1.0
        assert [p.lapse_rate_mth(t) for t in (0, 6, 7)] == [0.0, 0.0, 1.0]
        assert p.pols_if(7) > 0.0 == p.pols_if(8)
        assert p.claims(7, p.LAPSE) == pytest.approx(p.cv_pp(8) * p.pols_lapse(7))
        q = point(model, 18)
        assert not q.pup_ahead() and not q.pup_cashout() and q.pols_if(8) > 0.0
        assert q.paid_up(q.k_start()) and q.premiums(6) == 0.0


def test_the_columns_of_a_year_under_way_hold_its_premium(sec_model):
    """Point 15 is thirty months old: its third annual premium and that year's charges are
    behind it, in the columns, and the next premium falls at month 6.

    Its *Deckungskapital* then has the guaranteed interest of the whole year added, and is
    what a surrender is paid on: at the end of the third year the § 169 floor.
    """
    p, row = point(sec_model, 15), CASES.committed().loc[15]
    assert (p.k_start(), p.is_opening_year_y(2), p.is_opening_year_y(3)) == (2, True, False)
    assert p.prem_pp(2) == p.charge_due_pp(2) == p.charge_acq_spread_pp(2) == 0.0
    assert [t for t in range(20) if p.premiums(t) > 0.0] == [6, 18]
    assert p.premiums(6) == pytest.approx(1800.0 * 1.05 * p.pols_if(6), rel=1e-14)
    assert row["prem_cum_pp_init"] == pytest.approx(3 * 1800.0 * 1.05, rel=1e-14)
    assert p.db_pp(2) == row["prem_cum_pp_init"]
    assert p.av_pp_at(2, p.AFT_PREM) == row["av_pp_init"]
    assert p.av_pp(3) == pytest.approx(1.01 * row["av_pp_init"], rel=1e-14)
    assert p.cv_pp(2) == pytest.approx(
        1.01 * (row["av_pp_init"] + row["spread_diff_pp_init"]), rel=1e-14)


def test_a_policy_year_not_closed_yet_is_given_one_month_fewer(tmp_path, s_model):
    """``duration_mth`` says what the accounts hold: at a multiple of 12 the year before is
    closed, whatever the date, and one month fewer is that year's last month, which the
    projection closes itself.

    Two weeks before its tenth anniversary point 1 has 120 months begun, and an extract may
    hold its balances before the close, 774.74 € short of those after it.  Given 119 months
    with them it is the contract that is given 120 with the others, and converts the
    59,670.82 € it converts from issue; given 120 with them it never has the 774.74 €, and
    converts 58,728.72 €.  Two weeks before the *Rentenbeginn* no annuity is struck: given
    203 months it is converted in month 0, and draws from month 1 what it draws from month 0
    where it is given 204.
    """
    s = projection(s_model, 1)
    rows = _in_force_at(s, [119, 120, 203, 204])
    early = rows.loc[[119]].assign(duration_mth=120).set_axis(
        pd.Index([1], name="point_id"))
    rows = pd.concat([rows, early])
    held = rows["av_pp_init"] + rows["av_sur_pp_init"]
    assert held[120] - held[119] == pytest.approx(774.74, abs=0.005)
    with reading(CASES.inputs(tmp_path, rows, source=[1] * 5), "close") as model:
        before, after, last, begun, short = (point(model, i) for i in rows.index)
        for p in (before, after):
            assert p.av_pp(10) + p.av_sur_pp(10) == pytest.approx(held[120], rel=1e-14)
            assert p.capital_conv_pp() == pytest.approx(s.capital_conv_pp(), rel=1e-14)
            assert p.capital_conv_pp() == pytest.approx(59670.82, abs=0.005)
        assert [before.premiums(t) > 0.0 for t in (0, 1)] == [False, True]
        assert [after.premiums(t) > 0.0 for t in (0, 1)] == [True, False]
        assert short.av_pp(10) + short.av_sur_pp(10) == held[119]
        assert short.capital_conv_pp() == pytest.approx(58728.72, abs=0.005)
        for p, first, paid in ((last, 1, True), (begun, 0, False)):
            assert p.annuity_guar_mth_pp() == pytest.approx(
                s.annuity_guar_mth_pp(), rel=1e-14)
            assert (p.claims(0, p.COMMUTATION) > 0.0) is paid
            assert [p.annuity_payments(t) for t in range(first + 1)] == pytest.approx(
                [0.0] * first + [s.annuity_payments(204)], rel=1e-12)


def test_the_columns_count_a_year_s_premium_whole(tmp_path, sec_model):
    """The model takes a year's premium as the year opens, whatever the *Zahlweise*, so
    the instalments still due in the year under way are in the columns and in no month.

    Point 15, a monthly payer thirty months in, has paid thirty instalments of 157.50 €,
    4,725.00 €, and its column holds three annual premiums, 5,670.00 €.  On the instalments
    alone its death benefit stays 945.00 € short up to the *Rentenbeginn*.
    """
    p = point(sec_model, 15)
    assert CASES.committed().at[15, "prem_freq"] == "monthly"
    assert p.prem_cum_pp_init() == pytest.approx(36 * 157.5, rel=1e-14)
    assert [t for t in range(12) if p.premiums(t) > 0.0] == [6]
    booked = put(15, prem_cum_pp_init=30 * 157.5)(CASES.committed())
    with reading(CASES.inputs(tmp_path, booked), "booked") as model:
        q = point(model, 15)
        assert [p.db_pp(k) - q.db_pp(k) for k in range(2, 28)] == pytest.approx(
            [945.0] * 25 + [0.0])


def test_an_opening_account_is_refused_where_it_cannot_be_and_nowhere_else(tmp_path):
    """The bounds of the reader, and its 0, from both sides.

    Point 15 pays 1,890.00 € a year and was written with a charge of 1,275.75 €.  Premiums
    paid of 189.00 € pass, since the premium may have been raised since, and so do 127.58 €
    of the charge met, or 189.00 € where the charge is more than a year's premium.  Its
    charge is that of a premium of 1,800.00 € for 27 years, so 180.00 € and 18,000.00 € are
    the ends of what its premium may be now; and with a *Dynamik* of 5 % ahead the lower one
    is 88.90 €, that of a charge struck on the rising sum, and the upper one the same.  A
    paying term written past the *Rentenbeginn* counts to it.  A § 169 difference of 0
    passes where the policy was paid up since, or the last year of the spread has begun, and
    not where the *Beitragsfreistellung* is still ahead, though no premium is, nor on a
    single premium, whose accounts are as far apart.
    """
    table, path = CASES.committed(), tmp_path / "table.csv"
    apart = {"spread_diff_pp_init": 0.0}
    with reading(model_path(SEC), "opening") as model:
        for label, values, refused in (
                (15, {"prem_gross_pp": 180.1}, None),
                (15, {"prem_gross_pp": 179.9}, A_YEAR_S),
                (15, {"prem_gross_pp": 17990.0}, None),
                (15, {"prem_gross_pp": 18010.0}, A_YEAR_S),
                (15, {"prem_gross_pp": 88.95, "dynamik_rate": 0.05}, None),
                (15, {"prem_gross_pp": 88.85, "dynamik_rate": 0.05}, A_YEAR_S),
                (15, {"prem_gross_pp": 17990.0, "dynamik_rate": 0.05}, None),
                (15, {"prem_gross_pp": 18010.0, "dynamik_rate": 0.05}, A_YEAR_S),
                (15, {"prem_term_y": 271}, None),
                (15, {"prem_cum_pp_init": 189.0}, None),
                (15, {"prem_cum_pp_init": 188.9}, TENTH_PAID),
                (15, {"alpha_amort_pp_init": 127.58}, None),
                (15, {"alpha_amort_pp_init": 127.5}, TENTH_MET),
                (15, {"alpha_amort_pp_init": 189.0, "alpha_total_pp_init": 5000.0}, None),
                (15, {"alpha_amort_pp_init": 188.9, "alpha_total_pp_init": 5000.0},
                 TENTH_MET),
                (15, {"pup_year": 3, **apart}, None), (15, {"pup_year": 4, **apart}, APART),
                (15, {"prem_term_y": 3, **apart}, APART), (19, apart, APART),
                (19, {"duration_mth": 48, **apart}, APART),
                (19, {"duration_mth": 49, **apart}, None)):
            put(label, **values)(table).to_csv(path)
            model.Data.model_point_file = str(path)
            assert raised(model.Data.model_point_table) == (
                refused and f"ValueError: {path}: {refused}; it is not at point_id "
                            f"[{label}]"), (label, values)


# ---------------------------------------------------------------------------
# The reports, and the cells no report prints


def test_the_annual_reports_open_on_the_year_under_way(sec_model, s_model):
    """A policy in force opens both reports of policy years on the one under way: its row
    holds the rest of that year, and every row after it is S's.

    T1 compares both reports on S's own points; T2 leaves them out of its rows, whose first
    year may be part of one, and whose expenses inflate from another date than S's.
    """
    inflated = ["expenses", "liability_cf", "net_cf"]
    rows = CASES.of_kind("derived")
    ids = s_model.Data.model_point_table()["policy_id"]
    for label, row in rows.iterrows():
        p, k0 = point(sec_model, label), row["duration_mth"] // 12
        s = projection(s_model, ids.index[ids == row["source_policy_id"]][0])
        have, want = p.result_pols(), s.result_pols()
        assert have.index[0] == k0 + 1 and have.index[-1] == want.index[-1], label
        cash, s_cash = p.result_cf_annual(), s.result_cf_annual()
        assert cash.index.equals(have.index), label
        if row["duration_mth"] % 12:
            first, months = have.iloc[0], 12 - row["duration_mth"] % 12
            assert first["prem_pp"] == first["charge_due_pp"] == 0.0, label
            assert first["av_pp"] == p.av_pp_init(), label
            assert cash.iloc[0]["annuity_payments"] == pytest.approx(
                p.result_cf()["annuity_payments"].iloc[:months].sum(), rel=1e-12), label
            have, cash = have.iloc[1:], cash.iloc[1:]
        pd.testing.assert_frame_equal(have, want.loc[have.index], rtol=1e-9)
        pd.testing.assert_frame_equal(cash.drop(columns=inflated),
                                      s_cash.loc[cash.index].drop(columns=inflated),
                                      rtol=1e-9)
    assert len(rows) == 9


def test_the_statement_s_residual_is_that_of_the_report_s_row(sec_model):
    """``check_net_cf_resid`` is formed from cells, where ``RV_DE_S`` reads ``result_cf``'s
    row: the two agree on every row."""
    outgo = ["claims_death", "claims_lapse", "claims_commutation", "annuity_payments",
             "expenses"]
    for label in (1, 21):
        p = point(sec_model, label)
        df = p.result_cf()
        resid = df["net_cf"] - (df["premiums"] - df[outgo].sum(axis=1))
        cells = [p.check_net_cf_resid(t) for t in df.index]
        assert abs(resid - cells).max() < 1e-9, label
        assert (df["liability_cf"] == -df["net_cf"]).all()


def test_the_opening_balances_are_the_accounts_before_the_premium(sec_model):
    """``BEF_PREM`` is the balance a policy year opens on, the cell of the account itself,
    and ``AFT_PREM`` that of the accounts no premium reaches."""
    for label in (3, 7, 17):
        p = point(sec_model, label)
        for k in range(p.k_start(), 30):
            assert p.av_pp_at(k, p.BEF_PREM) == p.av_pp(k)
            assert p.av_at(k, p.BEF_PREM) == p.av(k)
            assert p.av_sur_at(k, p.AFT_PREM) == p.av_sur_at(k, p.BEF_PREM) == p.av_sur(k)
            assert p.av_sur_pp_at(k, p.BEF_PREM) == p.av_sur_pp(k)
            assert (p.spread_diff_pp_at(k, p.AFT_PREM) == p.spread_diff_pp_at(k, p.BEF_PREM)
                    == p.spread_diff_pp(k))
            assert p.av_spread_pp_at(k, p.BEF_PREM) == p.av_spread_pp(k)


# ---------------------------------------------------------------------------
# The tables the model point reader and the frame read


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="value"), "charge_table.csv has no value column"),
    (_cell("charge_id", None, 3),
     "charge_table.csv: charge_id must be given; it is not on line [3]"),
    (lambda t: t[t["item"] != "gamma_rate"],
     "charge_table.csv: gamma_rate must be given once; it is not for charge_id "
     "['zillmer_25', 'zillmer_40']"),
    (lambda t: pd.concat([t, t.head(1)]),
     "charge_table.csv: alpha_rate must be given once; it is not for charge_id "
     "['zillmer_25']"),
    *((_item(item, value, "zillmer_25"), f"charge_table.csv: {item} must be {rule}; it is "
                                         "not on line")
      for item, value, rule in (
          ("alpha_rate", 25.0, "a number from 0 to 1"),
          ("alpha_spread_years", 0.0, SOME_YEARS), ("alpha_spread_years", 2.5, SOME_YEARS),
          ("beta_rate", 4.0, "a number from 0 to 1"),
          ("gamma_rate", -0.002, "a number from 0 to 0.1"),
          ("gamma_rate", 0.2, "a number from 0 to 0.1"),
          ("gamma_pup_rate", "x", "a number from 0 to 0.1"),
          ("gamma_pup_rate", 0.3, "a number from 0 to 0.1"),
          ("stornoabzug_rate", math.nextafter(1.0, 2.0), "a number from 0 to 1"),
          ("min_annuity_mth", -30.0, NUMBER), ("min_annuity_mth", float("inf"), NUMBER))),
])
def test_a_charge_table_no_tariff_can_be_read_from_is_refused(tmp_path, edit, message):
    """The model point reader reads the charge sets, to know whose premium is still to be
    met by a charge, so what it refuses of them is refused before any point is projected."""
    folder = CASES.inputs(tmp_path, edits={"charge_table.csv": edit})
    with reading(folder, "charges") as model:
        text = raised(model.Data.model_point_table)
        assert text.startswith(f"ValueError: {message}"), text


def test_a_cell_nothing_reads_is_handed_on_as_it_is_given(tmp_path, sec_model):
    """What no cash flow of its point reads is not asked for, and not made good either: a
    number out of its column's range comes back as it is.  A blank is 0, and so is what the
    column cannot hold, a text, an infinity or a fraction among whole numbers, which
    reaches no cash flow as such.  A rule that wants a 0 there takes none of them for one:
    :attr:`Cases.malformed` has a -5.0, a -0.4 and a text among its cases.

    Point 22's annuity is in payment.
    """
    given = {"av_pp_init": -5.0, "prem_gross_pp": -3000.0, "kapitalwahl_rate": 30.0,
             "annuity_rate_guar": 0.0, "freq_load_init": 105.0, "pup_year": -1}
    lost = {"prem_cum_pp_init": "unbekannt", "prem_term_y": 27.5, "db_incl_surplus": "ja",
            "guar_capital_pp": None, "int_rate_guar": float("inf")}
    rows = put(22, **given, **lost)(CASES.committed())
    with reading(CASES.inputs(tmp_path, rows), "given") as model:
        row = model.Data.model_point_table().loc[22]
        assert {column: row[column] for column in given} == given
        assert {column: row[column] for column in lost} == dict.fromkeys(lost, 0.0)
        p = point(model, 22)
        assert p.result_cf().equals(point(sec_model, 22).result_cf())
        assert all(p.cells[name]() is True for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))


# One fault in the cell each check watches, a cent a policy or one policy in 100,000: so
# small that a tolerance which grew with the policies would pass it at a million of them.
# It is put at one month or policy year alone, one whose flows and accounts are not 0, since
# a tolerance is at its least where they are.
FAULTS = {
    "check_net_cf": ("net_cf", 12, "v + 0.01 * pols_if(t)"),
    "check_pols_roll_fwd": ("pols_lapse", 12, "1.00001 * v"),
    "check_decrement_closure": ("pols_new_biz", 0, "1.00001 * v"),
    "check_av_roll_fwd": ("av_release", 5, "v + 0.01 * pols_if_y(k)"),
    "check_av_sur_roll_fwd": ("av_sur_release", 5, "v + 0.01 * pols_if_y(k)"),
    "check_prem_split": ("prem_to_av_pp", 5, "v + 0.01"),
    "check_cv_floor": ("cv_pp", 5, "v - 0.01"),
    "check_annuity_conv": ("annuity_guar_mth_pp", None, "v + 0.01"),
    "check_annuity_guarantee": ("pols_annuity", 240, "1.00001 * v"),
}


def test_every_check_sees_the_fault_it_is_for_whatever_the_count(tmp_path):
    """A check of the block's money or policies is as strict at a million policies as at
    one, and so is a check of one policy's: each is False on its row of :data:`FAULTS` at
    either count, and True without it."""
    rows = CASES.committed().loc[[1, 1]].assign(policy_count=[1.0, 1e6])
    rows = rows.set_axis(pd.RangeIndex(1, 3, name="point_id"))
    with reading(CASES.inputs(tmp_path, rows, source=[1, 1]), "faults") as model:
        space = model.Projection
        checks = {name for name in space.cells
                  if name.startswith("check_") and not name.endswith("_resid")}
        assert checks == set(FAULTS)
        for check, (cell, at, fault) in FAULTS.items():
            assert all(space[key].cells[check]() is True for key in (0, 1)), check
            cells = space.cells[cell]
            args, shipped = ", ".join(cells.parameters), cells.formula.source
            faulted = f"{fault} if {args} == {at} else v" if args else fault
            cells.formula = (f"def {cell}({args}):\n{textwrap.indent(shipped, '    ')}\n"
                             f"    v = {cell}({args})\n    return {faulted}\n")
            assert [space[key].cells[check]() for key in (0, 1)] == [False, False], check
            cells.formula = shipped


def test_where_the_caps_bind_every_check_still_holds(tmp_path):
    """On :func:`_caps`: each cap is met, and no identity breaks on it."""
    rows, edits = _caps()
    with reading(CASES.inputs(tmp_path, rows, edits), "caps") as model:
        p, q, r = (point(model, label) for label in (1, 17, 20))
        assert p.mort_rate(p.proj_len() - 13) == 1.0 > p.mort_rate(0)
        assert q.pup_cashout() and q.lapse_rate(0) == 1.0
        assert p.cv_pp(16) == p.cv_floor_pp(16) > p.cv_tariff_pp(16) == 0.0
        assert r.capital_conv_pp() == 1e6 > r.capital_gross_pp()
        for label in rows.index:
            p = point(model, label)
            failed = [name for name in p.cells if name.startswith("check_")
                      and not name.endswith("_resid") and p.cells[name]() is not True]
            assert not failed, (label, failed)


def test_the_terminal_age_is_the_table_s_last_and_no_higher(tmp_path):
    """A terminal age past the bound the caches are sized from is refused, and one below the
    death table's last age leaves annuitants alive at the end, which
    ``check_decrement_closure`` fails and no other check does."""
    for age in (122, 100):
        edits = {"param_table.csv": _item("omega_age", float(age))}
        with reading(CASES.inputs(tmp_path / str(age), edits=edits), "omega") as model:
            p = point(model, 1)
            if age == 122:
                assert raised(p.proj_len) == ("ValueError: point_id 1: omega_age 122 is "
                                              "above omega_age_max, 121")
                continue
            assert p.proj_len() == 12 * 50 and p.pols_if(p.proj_len()) > 0.01
            failed = [name for name in p.cells if name.startswith("check_")
                      and not name.endswith("_resid") and p.cells[name]() is not True]
            assert failed == ["check_decrement_closure"]


def test_a_bound_is_widened_by_its_reference_and_the_rows_it_needs(tmp_path):
    """What the three bounds refuse, the model computes once they are set wider.

    Point 1's contract is written on a child of 10, to the same *Rentenbeginn* at 67.  On a
    *mort_table.csv* that begins at age 10 it is ``RV_DE_S``'s from its issue, and from its
    ninth policy year on, when the child is 18, on the shipped table too.  A terminal age of
    122 needs the rate at 121, and runs a year longer; and a policy issued 240 months after
    the valuation date needs the horizon alone.
    """
    child = {"issue_age": 10, "aufschub_y": 57, "prem_term_y": 57}
    young = {"mort_table.csv": lambda t: pd.concat(
        [t[t["age"] == 18].assign(age=age) for age in range(10, 18)] + [t])}
    clocked = ["expenses", "liability_cf", "net_cf"]
    points = pd.read_csv(model_path(CASES.twin).parent / "model_point_table.csv",
                         index_col="point_id")
    folder = temp_inputs(tmp_path / "s", model_path(CASES.twin),
                         model_points=points.loc[[1]].assign(**child), edits=young)
    with reading(folder, "child") as s:
        was = projection(s, 1)
        issued = CASES.committed().loc[[1]].assign(**child)
        for name, rows, edits in (("issue", issued, young),
                                  ("held", _in_force_at(was, [96, 100], **child), None)):
            with reading(CASES.inputs(tmp_path / name, rows, edits), "child",
                         {"issue_age_min": 10}) as model:
                for label in rows.index:
                    month = rows.at[label, "duration_mth"]
                    have = point(model, label).result_cf().drop(columns=clocked)
                    want = was.result_cf().drop(columns=clocked).iloc[month:]
                    pd.testing.assert_frame_equal(have, want.set_axis(have.index),
                                                  rtol=1e-12)
    older = {"param_table.csv": _item("omega_age", 122.0),
             "mort_table.csv": lambda t: pd.concat(
                 [t.assign(q_base=t["q_base"].where(t["age"] < 120, 0.6)),
                  t[t["age"] == 120].assign(age=121)])}
    with reading(CASES.inputs(tmp_path / "older", edits=older), "older",
                 {"omega_age_max": 122}) as model:
        p = point(model, 1)
        assert p.proj_len() == 12 * 72 and p.pols_if(12 * 71) > 0.0 == p.pols_if(12 * 72)
        assert p.check_decrement_closure() is True
    late = put(1, duration_mth=-240)(CASES.committed())
    with reading(CASES.inputs(tmp_path / "late", late), "late",
                 {"Data.future_horizon_mth": 240}) as model:
        p = point(model, 1)
        assert p.proj_len() == 240 + 12 * 71 and p.premiums(239) == 0.0 < p.premiums(240)


def test_each_item_is_read_by_the_code_of_its_name(sec_model):
    """The codes that index ``Data.param_array`` are named as the items of *param_table.csv*
    they select."""
    p, table = sec_model.Projection, sec_model.Data.param_table()
    items = {name: value for name, value in p.refs.items()
             if name.isupper() and name.lower() in table.index}
    array = sec_model.Data.param_array()
    assert sorted(items.values()) == list(range(len(array)))
    for name, code in items.items():
        assert array[code] == table.at[name.lower(), "value"], name


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice: every value, bit for bit.

    A dozen rows at a time, since the comparison holds every value of every row it is given,
    and those of all of them take 6 GB.
    """
    build, lines = sec_build(SEC), []
    for first in range(0, len(spliced.table), 12):
        folder = compiled_case(build, tmp_path / f"from{first}", edits=spliced.edits,
                               model_points=spliced.table.iloc[first:first + 12])
        lines += compiled_mismatches(build, folder, refs=dict(CASES.refs),
                                     also=_rv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_rv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound (:func:`_caps`)."""
    build = sec_build(SEC)
    rows, edits = _caps()
    folder = compiled_case(build, tmp_path / "caps", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_rv_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: RV_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 852, "months": (0, 212, 425, 638, 851),
        "result_cf": {
            "pols_if": (247.63619685127887, 1.0, (
                1.0, 0.33479840715894105, 0.25901923023909595, 0.06436682543711361,
                2.1523546089954312e-07)),
            "pols_annuity": (108.08876643617097, 0.33614339295657497, (
                0.0, 0.33614339295657497, 0.25901923023909595, 0.06436682543711361,
                2.1523546089954312e-07)),
            "premiums": (35986.30128648856, 3000.0, (
                3000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1022.0371800898015, 11.71371708535692, (
                0.41895003276459786, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (10688.30141996279, 118.89862099852638, (
                13.610820887535127, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (8596.264466831726, 8596.264466831726, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (23115.88555129549, 71.88769431462478, (
                0.0, 71.88769431462478, 55.39390520593403, 13.76550236590194,
                4.603029939907996e-05)),
            "expenses": (1646.7743759050104, 404.38383335451357, (
                404.38383335451357, 1.1968340807002193, 1.3703650547128792,
                0.5793017498085159, 2.798037220166853e-05)),
            "liability_cf": (9082.961707596252, 8697.851212808793, (
                -2581.5863957251863, 73.084528395325, 56.76427026064691, 14.344804115710456,
                7.401067160074849e-05)),
            "net_cf": (-9082.961707596252, 8697.851212808793, (
                2581.5863957251863, -73.084528395325, -56.76427026064691,
                -14.344804115710456, -7.401067160074849e-05)),
        },
    },
    2: {"rows": 792, "months": (0, 197, 395, 593, 791),
        "result_cf": {
            "pols_if": (315.4386382421475, 1.0, (
                1.0, 0.5602007331748402, 0.4534346594444202, 0.1638190988017087,
                0.00028515161681035543)),
            "pols_annuity": (207.75506489262824, 0.572308265645367, (
                0.0, 0.572308265645367, 0.4534346594444202, 0.1638190988017087,
                0.00028515161681035543)),
            "premiums": (50000.0, 50000.0, (
                50000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1128.8806811469778, 10.101941480554256, (
                6.5946205844118095, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (21374.959317612564, 248.00000964784942, (
                248.00000964784942, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (46844.862135062176, 129.04475670313752, (
                0.0, 129.04475670313752, 102.24099287259509, 36.938127609174224,
                0.06429632983424394)),
            "expenses": (1908.7133700159313, 404.38383511474194, (
                404.38383511474194, 1.996652985680538, 2.2434299688193167,
                1.3022511104135086, 0.036800614820291865)),
            "liability_cf": (21257.415503837623, 49341.021534653, (
                -49341.021534653, 131.04140968881805, 104.4844228414144, 38.24037871958773,
                0.10109694465453581)),
            "net_cf": (-21257.415503837623, 49341.021534653, (
                49341.021534653, -131.04140968881805, -104.4844228414144,
                -38.24037871958773, -0.10109694465453581)),
        },
    },
    3: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (273.79572137460906, 1.0, (
                1.0, 0.44649358413181844, 0.21733581313657915, 0.07606396629567583,
                1.8351256057926582e-07)),
            "pols_annuity": (83.17665823789974, 0.24725251177107282, (
                0.0, 0.0, 0.24725251177107282, 0.07606396629567583,
                1.8351256057926582e-07)),
            "premiums": (30996.079238559185, 1890.0, (
                1890.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (883.5648490675973, 7.517794613835906, (
                0.11144107436740769, 4.3328858362438485, 0.0, 0.0, 0.0)),
            "claims_lapse": (13124.164592607527, 74.27001165980913, (
                8.092919501348524, 52.875752140345895, 0.0, 0.0, 0.0)),
            "claims_commutation": (7178.770745271999, 7178.770745271999, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (20195.54726467595, 60.033666819127966, (
                0.0, 0.0, 60.033666819127966, 18.46856388566818, 4.4557411530529096e-05)),
            "expenses": (1913.7561136017998, 404.37420077356427, (
                404.37420077356427, 2.636890347297382, 1.401058813728696,
                0.7154836105205561, 2.425826807822106e-05)),
            "liability_cf": (12299.724326665693, 7259.831838143021, (
                -1477.42143865072, 59.84552832388712, 61.43472563285666, 19.184047496188736,
                6.881567960875016e-05)),
            "net_cf": (-12299.724326665693, 7259.831838143021, (
                1477.42143865072, -59.84552832388712, -61.43472563285666,
                -19.184047496188736, -6.881567960875016e-05)),
        },
    },
    4: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (278.12236553581886, 1.0, (
                1.0, 0.4653513274892997, 0.2604723304329765, 0.12006501262168598,
                0.00016087559784175266)),
            "pols_annuity": (108.91301910785293, 0.2937372926818215, (
                0.0, 0.0, 0.2604723304329765, 0.12006501262168598, 0.00016087559784175266)),
            "premiums": (33505.29767291849, 2472.0, (
                2472.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (764.7847532257842, 7.354208849391431, (
                0.146811182969011, 5.595508386868549, 0.0, 0.0, 0.0)),
            "claims_lapse": (12808.552357687715, 98.95268841867362, (
                11.034420676389146, 64.15391831423621, 0.0, 0.0, 0.0)),
            "claims_commutation": (7935.0752002498275, 7935.0752002498275, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (26287.80695506362, 66.92485484254158, (
                0.0, 0.0, 61.922390111480695, 32.67552533217879, 0.05016359828046032)),
            "expenses": (1887.5864834054742, 404.3742015153715, (
                404.3742015153715, 2.6461186702377066, 1.3904099101022132,
                1.0169101126240472, 0.0210810721630465)),
            "liability_cf": (16178.508076713944, 8024.750343969137, (
                -2056.44456662527, 72.39554537134246, 63.31280002158291, 33.69243544480284,
                0.07124467044350682)),
            "net_cf": (-16178.508076713944, 8024.750343969137, (
                2056.44456662527, -72.39554537134246, -63.31280002158291,
                -33.69243544480284, -0.07124467044350682)),
        },
    },
    5: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (285.3071080302978, 1.0, (
                1.0, 0.44649358413181844, 0.2483837864418043, 0.08693024719505793,
                2.097286406620175e-07)),
            "pols_annuity": (98.29614739234515, 0.2825742991669404, (
                0.0, 0.0, 0.2825742991669404, 0.08693024719505793, 2.097286406620175e-07)),
            "premiums": (31936.67748988792, 2040.0, (
                2040.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (960.8324024811334, 7.907219468607012, (
                0.12028560407910671, 4.741111082553619, 0.0, 0.0, 0.0)),
            "claims_lapse": (14170.281439387474, 80.5917830942333, (
                8.841175088088036, 57.262092238372965, 0.0, 0.0, 0.0)),
            "claims_commutation": (4888.67036485588, 4888.67036485588, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (30097.658970869896, 90.81834698315886, (
                0.0, 0.0, 83.05721017082696, 34.4141018605549, 0.00011182634032494075)),
            "expenses": (2002.73461571488, 404.37420077356427, (
                404.37420077356427, 2.636890347297382, 1.6012100728327952,
                0.817695554880634, 2.7723734946538278e-05)),
            "liability_cf": (20183.500303421344, 4967.131437053849, (
                -1626.6643385342686, 64.64009366822397, 84.65842024365976,
                35.23179741543554, 0.00013955007527147902)),
            "net_cf": (-20183.500303421344, 4967.131437053849, (
                1626.6643385342686, -64.64009366822397, -84.65842024365976,
                -35.23179741543554, -0.00013955007527147902)),
        },
    },
    6: {"rows": 708, "months": (0, 176, 353, 530, 707),
        "result_cf": {
            "pols_if": (233.2532523383233, 1.0, (
                1.0, 0.5281230422889369, 0.33420458256377394, 0.048067481782820665,
                3.04244650905968e-07)),
            "pols_annuity": (181.31725995134644, 0.5842544624686754, (
                0.0, 0.5842544624686754, 0.33420458256377394, 0.048067481782820665,
                3.04244650905968e-07)),
            "premiums": (12082.324016560564, 2592.0, (
                2592.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1551.7363158621583, 30.91681413865695, (
                21.959116370221256, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (10747.499734358062, 189.7490521472257, (
                173.7993382270819, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (21974.5602123767, 21974.5602123767, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (60594.19585693536, 195.2512923403711, (
                0.0, 195.2512923403711, 111.68742533164593, 16.06361361449792,
                0.00010167515199803927)),
            "expenses": (1011.7306560325214, 33.755687560690426, (
                4.1024938604300365, 2.006200419953605, 1.6728035517196118,
                0.42530581968752446, 3.890804146804422e-05)),
            "liability_cf": (83797.39875900425, 22221.609137796833, (
                -2392.1390515422668, 197.2574927603247, 113.36022888336554,
                16.488919434185444, 0.0001405831934660835)),
            "net_cf": (-83797.39875900425, 22221.609137796833, (
                2392.1390515422668, -197.2574927603247, -113.36022888336554,
                -16.488919434185444, -0.0001405831934660835)),
        },
    },
    7: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (278.12236553581886, 1.0, (
                1.0, 0.4653513274892997, 0.2604723304329765, 0.12006501262168598,
                0.00016087559784175266)),
            "pols_annuity": (108.91301910785293, 0.2937372926818215, (
                0.0, 0.0, 0.2604723304329765, 0.12006501262168598, 0.00016087559784175266)),
            "premiums": (26802.535100891422, 3600.0, (
                3600.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (594.8078778120266, 3.936620426416246, (
                0.21229108234241956, 3.29425227001978, 0.0, 0.0, 0.0)),
            "claims_lapse": (13241.368149467065, 109.17644675123023, (
                15.882555755127223, 47.23270758527916, 0.0, 0.0, 0.0)),
            "claims_commutation": (5591.642607034776, 5591.642607034776, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (17338.235637685626, 46.76104324176282, (
                0.0, 0.0, 41.46548024411926, 19.11355958845505, 0.02561033608821097)),
            "expenses": (1887.5864834054742, 404.3742015153715, (
                404.3742015153715, 2.6461186702377066, 1.3904099101022132,
                1.0169101126240472, 0.0210810721630465)),
            "liability_cf": (11851.105654513549, 5658.836347352359, (
                -3179.530951647159, 53.173078525536646, 42.85589015422148,
                20.130469701079097, 0.04669140825125747)),
            "net_cf": (-11851.105654513549, 5658.836347352359, (
                3179.530951647159, -53.173078525536646, -42.85589015422148,
                -20.130469701079097, -0.04669140825125747)),
        },
    },
    8: {"rows": 1032, "months": (0, 257, 515, 773, 1031),
        "result_cf": {
            "pols_if": (22.93614615655637, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (2327.481438533775, 1200.0, (
                1200.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1.649317675788559, 0.09277060824987311, (
                0.045981450465726326, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (1886.6240787071863, 1828.491492385194, (
                4.983982456802789, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (606.8559678528442, 404.37173603654634, (
                404.37173603654634, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (167.64792570204395, 1944.8735725674399, (
                -790.5983000561853, -0.0, -0.0, -0.0, -0.0)),
            "net_cf": (-167.64792570204395, 1944.8735725674399, (
                790.5983000561853, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (70.3209018200051, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (35971.36753974275, 6000.0, (
                6000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (470.4806475903995, 10.676081343214959, (
                1.2898835101027295, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (5586.375730641357, 105.87894247838219, (
                28.75314293536203, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (30882.027636284463, 30882.027636284463, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (799.0008428432986, 404.39282653227195, (
                404.39282653227195, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (1766.5173176167682, 31082.13516715373, (
                -5565.564147022264, -0.0, -0.0, -0.0, -0.0)),
            "net_cf": (-1766.5173176167682, 31082.13516715373, (
                5565.564147022264, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 828, "months": (0, 206, 413, 620, 827),
        "result_cf": {
            "pols_if": (289.91558344290473, 1.0, (
                1.0, 0.5042114312516396, 0.37994245298780965, 0.08709959796266273,
                3.175415000961963e-07)),
            "pols_annuity": (173.93233811868768, 0.5113710555375727, (
                0.0, 0.5113710555375727, 0.5113710555375727, 0.08709959796266273,
                3.175415000961963e-07)),
            "premiums": (45997.67489888547, 4200.0, (
                4200.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1270.796453354848, 15.83716442096986, (
                0.6969571070260638, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (12634.217294324098, 166.3529338386114, (
                19.266804151778967, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (50334.310132044244, 156.15968362371248, (
                0.0, 121.24007663633334, 156.15968362371248, 34.25876054509314,
                0.00016087135003514918)),
            "expenses": (1865.182700154222, 404.3869721868954, (
                404.3869721868954, 1.8268461570812988, 2.6299935694887075,
                0.7609895198799095, 4.115675268985328e-05)),
            "liability_cf": (20106.83168099195, 3904.5581660753246, (
                -3775.6492665542996, 123.06692279341465, 158.7896771932012,
                35.019750064973046, 0.00020202810272500245)),
            "net_cf": (-20106.83168099195, 3904.5581660753246, (
                3775.6492665542996, -123.06692279341465, -158.7896771932012,
                -35.019750064973046, -0.00020202810272500245)),
        },
    },
    11: {"rows": 876, "months": (0, 218, 437, 656, 875),
        "result_cf": {
            "pols_if": (271.44258526070166, 1.0, (
                1.0, 0.47331521515098424, 0.27781885882082236, 0.11967153149144928,
                0.0001715676092237018)),
            "pols_annuity": (117.95122943869035, 0.32207604439314574, (
                0.0, 0.0, 0.27781885882082236, 0.11967153149144928, 0.0001715676092237018)),
            "premiums": (31336.711276894537, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (591.0014021582626, 6.329073390784584, (
                0.18329957526912466, 6.293353332464666, 0.0, 0.0, 0.0)),
            "claims_lapse": (10093.918631514574, 95.95210088191595, (
                10.772909550307043, 63.42535056439136, 0.0, 0.0, 0.0)),
            "claims_commutation": (7559.1745963098165, 7559.1745963098165, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (24731.098221332322, 61.54074685866828, (
                0.0, 0.0, 58.201459769933344, 28.498513826948855, 0.046479109685981713)),
            "expenses": (1808.9756807351155, 404.37627938297885, (
                404.37627938297885, 2.6955447715013587, 1.4636203842511404,
                0.9942635822461183, 0.022372905371323734)),
            "liability_cf": (13447.457255155558, 7646.331721221629, (
                -1984.667511491445, 72.41424866835739, 59.66508015418449,
                29.492777409194975, 0.06885201505730545)),
            "net_cf": (-13447.457255155558, 7646.331721221629, (
                1984.667511491445, -72.41424866835739, -59.66508015418449,
                -29.492777409194975, -0.06885201505730545)),
        },
    },
    12: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (261.5837328482053, 1.0, (
                1.0, 0.45852689085592163, 0.23923121643062495, 0.07140671477288427,
                1.9873675550726514e-07)),
            "pols_annuity": (93.80014975170855, 0.2879468214794432, (
                0.0, 0.0, 0.23923121643062495, 0.07140671477288427,
                1.9873675550726514e-07)),
            "premiums": (34866.4281188842, 1781.376467844915, (
                1500.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1021.0042746561459, 12.456201422536637, (
                -0.0003671418178497619, 8.01619424012951, 0.0, 0.0, 0.0)),
            "claims_lapse": (10416.794425433314, 76.29928075760952, (
                5.979356706367701, 59.18825523490118, 0.0, 0.0, 0.0)),
            "claims_commutation": (8492.20417603602, 8492.20417603602, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (23134.304967888544, 71.01747278946388, (
                0.0, 0.0, 59.0025488594086, 17.611322803680782, 4.901523848739943e-05)),
            "expenses": (1778.489018197542, 404.37799416323287, (
                404.37799416323287, 2.6137819384259195, 1.2947549279108777,
                0.6413794528957852, 2.604238268888687e-05)),
            "liability_cf": (9976.368743327374, 8591.022648558237, (
                -1089.6430162722172, 69.8182314134566, 60.29730378731948,
                18.252702256576566, 7.50576211762863e-05)),
            "net_cf": (-9976.368743327374, 8591.022648558237, (
                1089.6430162722172, -69.8182314134566, -60.29730378731948,
                -18.252702256576566, -7.50576211762863e-05)),
        },
    },
    13: {"rows": 792, "months": (0, 197, 395, 593, 791),
        "result_cf": {
            "pols_if": (264.44786779211074, 1.0, (
                1.0, 0.43230130440126546, 0.3499109928465364, 0.12641756053488692,
                0.00022004865149073796)),
            "pols_annuity": (170.76472510155367, 0.44492529915865514, (
                0.0, 0.44492529915865514, 0.3499109928465364, 0.12641756053488692,
                0.00022004865149073796)),
            "premiums": (38757.14377899336, 4800.0, (
                4800.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (505.3728067685337, 8.663978376240511, (
                0.6703908255451196, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (7604.654388015817, 97.75312805802957, (
                22.64985380579675, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (11440.936264079704, 11440.936264079704, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (30983.551722425895, 80.72724627934639, (
                0.0, 80.72724627934639, 63.487850542075556, 22.937202183449884,
                0.039925627326479494)),
            "expenses": (1659.7852769577075, 404.38383511474194, (
                404.38383511474194, 1.5520565031732074, 1.7312324751113624,
                1.0049341608306195, 0.028398666491240492)),
            "liability_cf": (13437.156679254285, 11569.612415635258, (
                -4372.295920253917, 82.2793027825196, 65.21908301718692, 23.942136344280502,
                0.06832429381771998)),
            "net_cf": (-13437.156679254285, 11569.612415635258, (
                4372.295920253917, -82.2793027825196, -65.21908301718692,
                -23.942136344280502, -0.06832429381771998)),
        },
    },
    14: {"rows": 792, "months": (0, 197, 395, 593, 791),
        "result_cf": {
            "pols_if": (252.08613171605606, 1.0, (
                1.0, 0.4269010854053624, 0.3069482300295779, 0.06137694284396007,
                2.5746232665615486e-07)),
            "pols_annuity": (143.0908963203874, 0.44138621727118726, (
                0.0, 0.44138621727118726, 0.3069482300295779, 0.06137694284396007,
                2.5746232665615486e-07)),
            "premiums": (17490.7573983183, 1800.0, (
                1800.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1007.2043705570584, 11.787929454055016, (
                3.5354111848143743, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (8165.45319161393, 96.52129392484957, (
                45.232416966570945, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (7384.981980375972, 7384.981980375972, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (20021.078229965744, 61.758142641224126, (
                0.0, 61.758142641224126, 42.94776735629481, 8.58777606259203,
                3.60237689175579e-05)),
            "expenses": (1211.7305376094178, 25.879161890219883, (
                4.1318540214350055, 1.5534678598842862, 1.559332910933398,
                0.5377518602108451, 3.3227137268208667e-05)),
            "liability_cf": (20299.690911803824, 7482.6670685813015, (
                -1747.1003178271797, 63.31161050110841, 44.50710026722821,
                9.125527922802874, 6.925090618576656e-05)),
            "net_cf": (-20299.690911803824, 7482.6670685813015, (
                1747.1003178271797, -63.31161050110841, -44.50710026722821,
                -9.125527922802874, -6.925090618576656e-05)),
        },
    },
    15: {"rows": 942, "months": (0, 235, 470, 705, 941),
        "result_cf": {
            "pols_if": (245.827348584621, 0.87104136367065, (
                0.87104136367065, 0.418688310725759, 0.21262513458027674,
                0.0705823522113531, 1.8351256057926582e-07)),
            "pols_annuity": (83.17665823789974, 0.24725251177107282, (
                0.0, 0.0, 0.24725251177107282, 0.0705823522113531, 1.8351256057926582e-07)),
            "premiums": (25645.440534907, 1608.1447738408338, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (877.589058966754, 7.517794613835906, (
                0.33570073299049974, 5.244066879717029, 0.0, 0.0, 0.0)),
            "claims_lapse": (12784.797216988278, 74.27001165980913, (
                15.878168492259226, 55.87450105654578, 0.0, 0.0, 0.0)),
            "claims_commutation": (7178.770745271999, 7178.770745271999, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (20195.54726467595, 60.033666819127966, (
                0.0, 0.0, 60.033666819127966, 17.13761120408749, 4.4557411530529096e-05)),
            "expenses": (1329.731706291704, 14.977441106910735, (
                3.6737759794564893, 2.4291188866631406, 1.3769453139225971,
                0.6532275587155052, 2.4171411929939774e-05)),
            "liability_cf": (16720.995457287692, 7259.745513125816, (
                19.887645204706217, 63.547686822925954, 61.41061213305056, 17.790838762803,
                6.872882346046886e-05)),
            "net_cf": (-16720.995457287692, 7259.745513125816, (
                -19.887645204706217, -63.547686822925954, -61.41061213305056,
                -17.790838762803, -6.872882346046886e-05)),
        },
    },
    16: {"rows": 811, "months": (0, 202, 405, 607, 810),
        "result_cf": {
            "pols_if": (178.96411209689393, 0.6803854082389584, (
                0.6803854082389584, 0.2821836849820586, 0.21339372564712433,
                0.0499940904863033, 1.9873675550726514e-07)),
            "pols_annuity": (93.80014975170855, 0.2879468214794432, (
                0.0, 0.2879468214794432, 0.21339372564712433, 0.0499940904863033,
                1.9873675550726514e-07)),
            "premiums": (21406.988902436915, 1781.376467844915, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (952.0895250738024, 12.456201422536637, (
                1.743130680634182, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (8596.413895441125, 76.29928075760952, (
                31.592390286850467, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (8492.20417603602, 8492.20417603602, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (23134.304967888544, 71.01747278946388, (
                0.0, 71.01747278946388, 52.630145478681314, 12.330241891551875,
                4.901523848739943e-05)),
            "expenses": (865.8516069475122, 16.95690181907676, (
                2.806534789391287, 1.0086847898879068, 1.0972116757092516,
                0.4407358761437461, 2.5720944661443106e-05)),
            "liability_cf": (20633.87526895009, 8590.679086758952, (
                36.14205575687593, 72.02615757935179, 53.72735715439057, 12.770977767695621,
                7.473618314884254e-05)),
            "net_cf": (-20633.87526895009, 8590.679086758952, (
                -36.14205575687593, -72.02615757935179, -53.72735715439057,
                -12.770977767695621, -7.473618314884254e-05)),
        },
    },
    17: {"rows": 812, "months": (0, 202, 405, 608, 811),
        "result_cf": {
            "pols_if": (196.04249918506918, 0.6853829523827671, (
                0.6853829523827671, 0.29002037273341436, 0.24234807814845266,
                0.09590979084130663, 0.00016087559784175266)),
            "pols_annuity": (108.91301910785296, 0.2937372926818215, (
                0.0, 0.2937372926818215, 0.24234807814845266, 0.09590979084130663,
                0.00016087559784175266)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (485.6237844899141, 3.936620426416246, (
                2.3126891260821645, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (9146.85437110608, 109.17644675123023, (
                64.86474323385349, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (5591.642607034775, 5591.642607034775, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (17338.235637685622, 46.76104324176281, (
                0.0, 46.76104324176281, 38.58021859734815, 15.268207301470506,
                0.025610336088210964)),
            "expenses": (962.2789057229747, 17.289955836661786, (
                2.8225466737387666, 1.0217493702041953, 1.2172876335680645,
                0.7709916006545355, 0.02082087100044777)),
            "liability_cf": (33524.63530603937, 5658.485929656464, (
                69.99997903367442, 47.78279261196701, 39.79750623091621, 16.03919890212504,
                0.046431207088658735)),
            "net_cf": (-33524.63530603937, 5658.485929656464, (
                -69.99997903367442, -47.78279261196701, -39.79750623091621,
                -16.03919890212504, -0.046431207088658735)),
        },
    },
    18: {"rows": 762, "months": (0, 190, 380, 570, 761),
        "result_cf": {
            "pols_if": (164.41001230170167, 0.5735662439353146, (
                0.5735662439353146, 0.2852232490549878, 0.23093319877311957,
                0.08407535146114972, 0.00016087559784175266)),
            "pols_annuity": (108.91301910785293, 0.2937372926818215, (
                0.0, 0.2937372926818215, 0.23093319877311957, 0.08407535146114972,
                0.00016087559784175266)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (363.3371595921358, 3.936620426416246, (
                2.572173408855935, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (5534.75809468056, 51.158854145235935, (
                50.83081317771825, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (5591.642607034776, 5591.642607034776, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (17338.235637685626, 46.76104324176282, (
                0.0, 46.76104324176282, 36.76304494807768, 13.384242461510691,
                0.02561033608821097)),
            "expenses": (766.5626035419097, 17.134497333970202, (
                2.3348580300207242, 1.005720251710647, 1.1273979832717804,
                0.6587843226410485, 0.02070543595361599)),
            "liability_cf": (29594.53610253501, 5658.330471153773, (
                55.73784461659491, 47.76676349347347, 37.890442931349455, 14.04302678415174,
                0.046315772041826964)),
            "net_cf": (-29594.53610253501, 5658.330471153773, (
                -55.73784461659491, -47.76676349347347, -37.890442931349455,
                -14.04302678415174, -0.046315772041826964)),
        },
    },
    19: {"rows": 775, "months": (0, 193, 387, 580, 774),
        "result_cf": {
            "pols_if": (299.13029875164096, 0.917893821575552, (
                0.917893821575552, 0.5565477773883999, 0.44478083404730373,
                0.1565585975302485, 0.00028515161681035543)),
            "pols_annuity": (207.75506489262824, 0.572308265645367, (
                0.0, 0.572308265645367, 0.44478083404730373, 0.1565585975302485,
                0.00028515161681035543)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1018.8098061886693, 10.101941480554256, (
                6.551209564428752, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (17524.67484064239, 190.8774657804672, (
                189.313735670223, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (46844.862135062176, 129.04475670313752, (
                0.0, 129.04475670313752, 100.28971790426479, 35.30102104203096,
                0.06429632983424394)),
            "expenses": (1400.767018175099, 3.9283621821169206, (
                3.9283621821169206, 1.9992608422280551, 2.2108050439727673,
                1.2242836271030044, 0.03674997911827129)),
            "liability_cf": (66789.11380006833, 204.1191045232058, (
                199.79330741676867, 131.0440175453656, 102.50052294823756,
                36.525304669133966, 0.10104630895251523)),
            "net_cf": (-66789.11380006833, 204.1191045232058, (
                -199.79330741676867, -131.0440175453656, -102.50052294823756,
                -36.525304669133966, -0.10104630895251523)),
        },
    },
    20: {"rows": 649, "months": (0, 162, 324, 486, 648),
        "result_cf": {
            "pols_if": (107.05538823918411, 0.4816475091251517, (
                0.4816475091251517, 0.2908626017731504, 0.17760633968573036,
                0.022899732219389346, 2.1523546089954312e-07)),
            "pols_annuity": (108.08876643617094, 0.33614339295657497, (
                0.0, 0.2908626017731504, 0.17760633968573036, 0.022899732219389346,
                2.1523546089954312e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (11.333502872945598, 11.333502872945598, (
                11.333502872945598, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (70.31325360606883, 70.31325360606883, (
                70.31325360606883, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (8596.264466831726, 8596.264466831726, (
                8596.264466831726, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (23115.885551295487, 71.88769431462478, (
                0.0, 62.20393511207844, 37.98292789088556, 4.897341385159674,
                4.603029939907996e-05)),
            "expenses": (429.05914166381956, 19.26667209944852, (
                19.26667209944852, 0.9942676227985375, 0.8687147532634691,
                0.2000250864764594, 2.7395955849801634e-05)),
            "liability_cf": (32222.855916270048, 8697.17789541019, (
                8697.17789541019, 63.19820273487698, 38.85164264414903, 5.097366471636133,
                7.34262552488816e-05)),
            "net_cf": (-32222.855916270048, 8697.17789541019, (
                -8697.17789541019, -63.19820273487698, -38.85164264414903,
                -5.097366471636133, -7.34262552488816e-05)),
        },
    },
    21: {"rows": 617, "months": (0, 154, 308, 462, 616),
        "result_cf": {
            "pols_if": (99.03424449884203, 0.29077148929631264, (
                0.29077148929631264, 0.26225479451408873, 0.18687693357179913,
                0.049026868092333226, 0.00016087559784175266)),
            "pols_annuity": (99.80716303471648, 0.2937372926818215, (
                0.2937372926818215, 0.26225479451408873, 0.18687693357179913,
                0.049026868092333226, 0.00016087559784175266)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (24329.32242571874, 66.9248548425416, (
                63.695536338922736, 62.34613737095682, 48.72772297788527,
                14.027179113898939, 0.050163598280460325)),
            "expenses": (381.92725607315504, 0.9092095760101709, (
                0.7469144772069376, 0.8672568881537686, 0.8548802582959792,
                0.3707122976666088, 0.02040924936597867)),
            "liability_cf": (24711.249681791895, 67.79050914798513, (
                64.44245081612968, 63.213394259110586, 49.58260323618125,
                14.397891411565547, 0.070572847646439)),
            "net_cf": (-24711.249681791895, 67.79050914798513, (
                -64.44245081612968, -63.213394259110586, -49.58260323618125,
                -14.397891411565547, -0.070572847646439)),
        },
    },
    22: {"rows": 594, "months": (0, 148, 296, 444, 593),
        "result_cf": {
            "pols_if": (67.3966077302596, 0.2404829696564892, (
                0.2404829696564892, 0.20336360532540407, 0.1182368149355132,
                0.013296072438023073, 1.8351256057926582e-07)),
            "pols_annuity": (69.82502260226181, 0.2472525117710728, (
                0.2472525117710728, 0.20336360532540407, 0.1182368149355132,
                0.013296072438023073, 1.8351256057926582e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (16953.729256443046, 60.03366681912796, (
                60.03366681912796, 49.37730596866798, 28.708260647178353, 3.228327093745844,
                4.4557411530529096e-05)),
            "expenses": (258.1507688939945, 0.7924660135012266, (
                0.6359917295854287, 0.6895729498951604, 0.5688785462536601,
                0.11806979499417897, 2.323214504215846e-05)),
            "liability_cf": (17211.880025337035, 60.826132832629185, (
                60.669658548713386, 50.06687891856314, 29.277139193432014,
                3.3463968887400233, 6.778955657268755e-05)),
            "net_cf": (-17211.880025337035, 60.826132832629185, (
                -60.669658548713386, -50.06687891856314, -29.277139193432014,
                -3.3463968887400233, -6.778955657268755e-05)),
        },
    },
    23: {"rows": 396, "months": (0, 98, 197, 296, 395),
        "result_cf": {
            "pols_if": (46.802052286000716, 0.3597246142880065, (
                0.3597246142880065, 0.22604683332792247, 0.07476250338327446,
                0.0026430625339358992, 3.175415000961963e-07)),
            "pols_annuity": (46.802052286000716, 0.3597246142880065, (
                0.3597246142880065, 0.22604683332792247, 0.07476250338327446,
                0.0026430625339358992, 3.175415000961963e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (16314.946298750812, 113.1709647024244, (
                113.1709647024244, 80.11090312842919, 29.847322174680098,
                1.1886590871922746, 0.0001608713500351492)),
            "expenses": (177.4629328653781, 1.0401920305653918, (
                1.0401920305653918, 0.8546753299861118, 0.4162627603175042,
                0.02749874130300929, 3.960102962806348e-05)),
            "liability_cf": (16492.409231616188, 114.21115673298979, (
                114.21115673298979, 80.9655784584153, 30.263584934997603,
                1.2161578284952839, 0.0002004723796632127)),
            "net_cf": (-16492.409231616188, 114.21115673298979, (
                -114.21115673298979, -80.9655784584153, -30.263584934997603,
                -1.2161578284952839, -0.0002004723796632127)),
        },
    },
    24: {"rows": 797, "months": (0, 199, 398, 597, 796),
        "result_cf": {
            "pols_if": (315.4386382421475, 1.0, (
                0.0, 0.5610143067504086, 0.45522561265171635, 0.16568623719283218,
                0.00028515161681035543)),
            "pols_annuity": (207.7550648926282, 0.572308265645367, (
                0.0, 0.572308265645367, 0.45522561265171635, 0.16568623719283218,
                0.00028515161681035543)),
            "premiums": (50000.0, 50000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1128.880681146978, 10.101941480554256, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (21374.959317612564, 248.00000964784942, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (46844.862135062176, 129.04475670313752, (
                0.0, 129.04475670313752, 102.64481915779056, 37.359132221333574,
                0.06429632983424394)),
            "expenses": (1920.1409458684604, 404.38383511474194, (
                0.0, 1.996700201744203, 2.295185511942495, 1.3170935986271655,
                0.03685226323635284)),
            "liability_cf": (21268.84307969017, 49341.021534653, (
                -0.0, 131.04145690488173, 104.94000466973306, 38.67622581996074,
                0.10114859307059679)),
            "net_cf": (-21268.84307969017, 49341.021534653, (
                0.0, -131.04145690488173, -104.94000466973306, -38.67622581996074,
                -0.10114859307059679)),
        },
    },
    25: {"rows": 925, "months": (0, 231, 462, 693, 924),
        "result_cf": {
            "pols_if": (261.5837328482053, 1.0, (
                0.0, 0.4705447456848491, 0.24176388171922697, 0.07397317985982177,
                1.9873675550726514e-07)),
            "pols_annuity": (93.80014975170855, 0.2879468214794432, (
                0.0, 0.0, 0.24176388171922697, 0.07397317985982177,
                1.9873675550726514e-07)),
            "premiums": (34866.4281188842, 1781.376467844915, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1021.0042746561459, 12.456201422536637, (
                0.0, 8.22629633136898, 0.0, 0.0, 0.0)),
            "claims_lapse": (10416.794425433312, 76.29928075760952, (
                0.0, 60.73956198086486, 0.0, 0.0, 0.0)),
            "claims_commutation": (8492.20417603602, 8492.20417603602, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (23134.304967888544, 71.01747278946388, (
                0.0, 0.0, 59.627190198715596, 18.244300322030313, 4.901523848739943e-05)),
            "expenses": (1805.7572721191473, 404.45299416323286, (
                0.0, 2.732692426141737, 1.3336138143824015, 0.6756428450678614,
                2.6131019158818677e-05)),
            "liability_cf": (10003.63699724897, 8591.117385653703, (
                -0.0, 71.69855073837559, 60.960804013098, 18.919943167098175,
                7.514625764621811e-05)),
            "net_cf": (-10003.63699724897, 8591.117385653703, (
                0.0, -71.69855073837559, -60.960804013098, -18.919943167098175,
                -7.514625764621811e-05)),
        },
    },
}
# END generated fingerprint: RV_DE_SEC
