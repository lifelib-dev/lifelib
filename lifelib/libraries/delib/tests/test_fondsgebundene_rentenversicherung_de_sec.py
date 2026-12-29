"""FRV_DE_SEC: the fondsgebundene Rentenversicherung in force at a valuation date, and
compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the opening state against an account kept outside both models, what a
point is asked for, the premium and the acquisition charge on the policy's own calendar, the
return path on the market's, a fund its charges use up, the last month, the caps, the yield
of a policy in force, and what stands beside the cash flows; and C4, the compiled model
against modelx, on the splice grid, at the contract's extremes and where the caps bind
(DELIB-SEC-PLAN.md §5, §6.4).

**The return paths.**  ``FRV_DE_S`` reads a path at the contract's policy year and this
model at the years after the valuation date, so a row restated in force at S's month ``d``
reads S's path only where that path is the same ``d // 12`` years on.  Three of the four
shipped paths are level, where it is.  On the others the splice gives each row a path of its
own, S's moved by those years (:func:`_own_paths`): S's to the month on an anniversary,
which is where the path that changes every year is spliced.

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    SEC_FULL, Cases, SecTests, cases, close, point, put, raised, reading, s_model,
    sec_model, spliced)
from de_sec_support import _frv_c4_also, compiled_case, compiled_mismatches

SEC = "FRV_DE_SEC"
FILE, PATHS = "model_point_table_sec.csv", "fund_scenario_table.csv"
MOVING = "changing"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    t = 12 * (proj["annuity_age_max"] - proj["entry_age_min"]) + 2
    t += data["future_horizon_mth"]
    return {"t": t, ("t", "timing"): (t, 7), ("t", "kind"): (t, 7),
            "x": proj["annuity_age_max"] + 1}


def _longer(year, to, *keys):
    """An edit of a table keyed by ``year`` that repeats its last row, or the last of each
    of ``keys``, to the year ``to``."""
    def edit(t):
        last = t.sort_values(year).groupby(list(keys), sort=False).tail(1) if keys else (
            t.sort_values(year).tail(1))
        more = [last.assign(**{year: y}) for y in range(int(t[year].max()) + 1, to + 1)]
        return pd.concat([t, *more], ignore_index=True)
    return edit


def _extremes():
    """The longest frames the contract allows: 67 years, from 18 to 85, on a monthly payer
    whose last sixty months glide and on a single premium, each issued at the valuation date
    and 120 months after it; with a return, a lapse rate and a *Rentenfaktor* for every year
    and age they reach."""
    table = CASES.committed()
    ages = {"entry_age": 18, "annuity_age": 85}
    monthly = table.loc[[8]].assign(prem_term_y=67, **ages)
    single = table.loc[[2]].assign(**ages)
    rows = pd.concat([monthly, single, monthly.assign(duration_mth=-120),
                      single.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), {
        PATHS: _longer("policy_year", 77, "scenario_id"),
        "lapse_table.csv": _longer("policy_year", 67),
        "rentenfaktor_table.csv": _longer("annuity_age", 85, "factor_id")}


def _moving(t):
    """*fund_scenario_table.csv* with a path whose return and TER change every year."""
    y = pd.Series(range(1, 51))
    return pd.concat([t, pd.DataFrame({
        "scenario_id": MOVING, "policy_year": y, "gross_return_ann": 0.09 - 0.03 * (y % 7),
        "ter_ann": 0.001 * (1 + y % 4)})], ignore_index=True)


def _own_paths(table):
    """A return path of its own for each generated row on a path that moves: S's, begun
    ``source_mth // 12`` years on, so that the row's first year is the policy year its
    month 0 lies in; or, before issue, S's after as many years as no formula reads.

    The row's ``scenario_id`` names its path, which is why the splice does not compare it.
    """
    paths = _moving(pd.read_csv(CASES.folder / PATHS))
    rates = paths.groupby("scenario_id")[["gross_return_ann", "ter_ann"]]
    level = rates.nunique().max(axis=1) == 1
    names, own = table["scenario_id"].astype(object).copy(), {}
    for label in table.index:
        scenario, years = names[label], int(table.at[label, "source_mth"]) // 12
        if level[scenario] or years == 0:
            continue
        names[label] = f"{scenario}{years:+d}"
        path = paths[paths["scenario_id"] == scenario]
        moved = path.assign(policy_year=path["policy_year"] - years)
        ahead = [path.head(1).assign(policy_year=y) for y in range(1, 1 - years)]
        moved = pd.concat([*ahead, moved[moved["policy_year"] >= 1]])
        own[names[label]] = moved.assign(scenario_id=names[label])
    edited = pd.concat([paths, *own.values()], ignore_index=True)
    return table.assign(scenario_id=names), {PATHS: lambda t: edited}


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


NUMBER, ABOVE_0 = "a number, 0 or more", "a number above 0"
MONTHS = "a whole number of months, 0 or more"
YEARS = "a whole number of years, 0 or more"
RATE = "a number from 0 to 1"

CASES = Cases(
    sec=SEC,
    # The dynamic lapse on, so that every policy in force is compared with the premiums it
    # has paid; and no expense inflation, whose two clocks part on a policy in force (D7).
    refs={"expense_infl": 0.0, "lapse_dyn_beta": 0.15},
    edits={PATHS: _moving},
    sec_inputs=_own_paths,
    # Branches S's own points leave: a paid-up fund the Risikobeitrag empties, in month 115;
    # one the Stueckkosten empty, in month 89; a paying term shorter than five years, billed
    # by the quarter, under a glide; a single premium with a Zuzahlung and a Teilentnahme of
    # all it holds; a path that changes every year, under a Beitragsdynamik billed by the
    # half-year; and a last policy year the tax step of a contract of 2005 to 2011 falls in.
    variants={101: (7, {"policy_id": "DE-FRV-V101", "entry_age": 50, "prem_pp": 60.0,
                        "prem_term_y": 17, "pup_month": 26, "charge_id": "std_high",
                        "sum_assured": 15000.0}),
              102: (7, {"policy_id": "DE-FRV-V102", "entry_age": 55, "prem_pp": 40.0,
                        "prem_term_y": 12, "pup_month": 14, "charge_id": "std_high",
                        "db_form": "fund", "sum_assured": 0.0}),
              103: (8, {"policy_id": "DE-FRV-V103", "prem_pp": 1200.0,
                        "prem_mode_months": 3, "prem_term_y": 4, "charge_id": "std_high",
                        "db_form": "pct_fund", "db_pct": 1.05, "scenario_id": "etf"}),
              104: (2, {"policy_id": "DE-FRV-V104", "db_form": "prem_return",
                        "charge_id": "std_high", "topup_month": 30, "topup_amount": 5000.0,
                        "wd_month": 50, "wd_amount": 1e6}),
              105: (10, {"policy_id": "DE-FRV-V105", "prem_pp": 900.0,
                         "prem_mode_months": 6, "scenario_id": MOVING}),
              106: (4, {"policy_id": "DE-FRV-V106", "annuity_age": 61,
                        "prem_term_y": 16})},
    splices=((1, 1), (1, 59), (1, 306), (2, 61), (3, 31), (4, 100), (5, 49), (6, 97),
             (7, 119), (7, 120), (8, 181), (9, 120), (9, 241), (10, 77), (12, 12), (12, 23),
             (13, 335), (101, 116), (102, 89), (103, 47), (104, 50), (105, 132),
             (106, 190), (106, 191),
             # the full grid's
             (1, 60), (1, 300), (2, 1), (2, 203), (3, 57), (3, 443), (4, 263), (5, 11),
             (5, 48), (6, 200), (7, 1), (7, 150), (8, 180), (8, 239), (9, 121), (9, 240),
             (10, 119), (11, 61), (12, 24), (12, 30), (13, 14), (101, 25), (101, 115),
             (102, 40), (102, 90), (103, 48), (103, 200), (104, 29), (104, 30), (104, 51),
             (105, 12), (105, 24)),
    futures=((1, 1), (3, 120), (9, 3), (12, 12), (105, 24), (2, 14), (5, 13), (7, 5),
             (103, 7), (104, 40)),
    full=frozenset({(1, 60), (1, 300), (2, 1), (2, 203), (3, 57), (3, 443), (4, 263),
                    (5, 11), (5, 48), (6, 200), (7, 1), (7, 150), (8, 180), (8, 239),
                    (9, 121), (9, 240), (10, 119), (11, 61), (12, 24), (12, 30), (13, 14),
                    (101, 25), (101, 115), (102, 40), (102, 90), (103, 48), (103, 200),
                    (104, 29), (104, 30), (104, 51), (105, 12), (105, 24), (2, -14),
                    (5, -13), (7, -5), (103, -7), (104, -40)}),
    coded={"pols_if_at": ("BEF_DECR", "AFT_DEATH", "AFT_DECR"),
           "av_pp_at": ("BEF_CHARGE", "AFT_CHARGE", "AFT_WD", "BEF_DECR"),
           "av_at": ("BEF_CHARGE", "AFT_CHARGE", "AFT_WD", "BEF_DECR"),
           "claims": ("DEATH", "LAPSE", "MATURITY")},
    # A row on a path that moves names a path of its own; and the acquisition ledger counts
    # from the valuation date, whatever the policy's age, which a test below holds.
    splice_exempt=frozenset({"scenario_id", "cum_charge_acq_pp"}),
    # Of the frame, not of a month, and compared on the twins alone: the state S opens its
    # own frame on, and the yield of the months a frame holds, which on a restated row run
    # from the valuation date.
    annual=frozenset({"unit_price_init", "units_init", "cum_prem_init", "gross_return_ref",
                      "irr_ann", "reduction_in_yield"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_death", "pols_lapse", "pols_maturity", "premiums", "prem_to_av", "charge_acq",
        "charge_admin_prem", "charge_admin_fund", "charge_policy_fee", "charge_risk",
        "stornoabzug", "withdrawals", "claims", "av_releases", "death_strain", "expenses",
        "commissions", "net_cf", "liability_cf"}),
    valuation_clock=("expense_maint_pp", "scenario_year"),
    # Each cell is one a policy in force has a number in: point 14 gives up an instalment in
    # months 0 and 8, point 17 its last in month 8, and all of them cost money in month 0.
    held=(("charge_table.csv", lambda t: t.assign(alpha_rate=0.8 * t["alpha_rate"]),
           (("charge_acq_pp", (0,)), ("charge_acq_pp", (8,)), ("prem_to_av_pp", (8,)),
            ("net_cf", (0,)))),
          ("expense_issue", 500.0, (("expenses", (0,)), ("net_cf", (0,)))),
          ("comm_acq_rate", 0.04, (("commissions", (0,)), ("net_cf", (0,))))),
    past="Rentenbeginn",
    text_columns=("ablauf_flag", "kapitalwahl"),
    # One of each state: issued, by the month, by the year with a Stornoabzug, and with both
    # events to come; in force, S's own; a single premium; between two annual bills; paid-up
    # over a fixed benefit; between its two events; past its paying term on the path that
    # moves; and a single premium to be issued.
    sampled=(1, 5, 9, 6, 15, 17, 18, 20, 22, 24),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": (YEARS, (-1,)),
        "annuity_age": (YEARS, (-1,)),
        "prem_term_y": ("a whole number of years, 1 or more", (0,)),
        "pup_month": (MONTHS, (-1,)),
        "prem_mode_months": ("1, 3, 6 or 12", (0, 2, 4, 24)),
        "prem_pp": (ABOVE_0, (0.0, -1.0)),
        "dynamik_rate": ("a number from 0 to below 1", (-0.01, 1.0, 3.0)),
        "db_pct": ("a number from 1 to 2", (0.0, 0.999, 2.001, 110.0)),
        "sum_assured": (ABOVE_0, (0.0, -1.0)),
        "topup_month": (MONTHS, (-1,)),
        "topup_amount": (NUMBER, (-1.0,)),
        "wd_month": (MONTHS, (-1,)),
        "wd_amount": (NUMBER, (-1.0,)),
        "unit_price_init": (ABOVE_0, (0.0, -1.0)),
        "units_init": (NUMBER, (-1.0,)),
        "cum_prem_init": (NUMBER, (-1.0,)),
        "charge_acq_pp_init": (NUMBER, (-1.0,)),
        "lapse_tax_age_init": ("62, 60 or 0", (61, 65, 12, -1, 60.5)),
    },
    read_on={"prem_term_y": (1, 4), "pup_month": (1, 4), "prem_mode_months": (1, 4),
             "dynamik_rate": (1, 4), "db_pct": (4, 12), "sum_assured": (7, 18),
             "topup_amount": (9, 23), "wd_amount": (9, 20),
             "charge_acq_pp_init": (14, 17), "lapse_tax_age_init": (14, 18)},
    # A quarter less of 62 is no age the law has had.
    moves={"lapse_tax_age_init": (14, 60)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a paying term past Rentenbeginn", put(1, prem_term_y=31),
         f"{FILE}: prem_term_y must be at most annuity_age less entry_age; it is not at "
         "point_id [1]"),
        ("in force without the premiums its benefit returns", put(14, cum_prem_init=0.0),
         f"{FILE}: cum_prem_init must be above 0 on a policy in force whose db_form is "
         "prem_return; it is not at point_id [14]"),
        ("no instalment on a tariff that takes the charge", put(17, charge_acq_pp_init=0.0),
         f"{FILE}: charge_acq_pp_init must be above 0 on a policy in force with an "
         "instalment still to pay, where the alpha_rate of its charge_id is above 0; it is "
         "not at point_id [17]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in ("units_init", "cum_prem_init", "charge_acq_pp_init")),
        ("an older law on new business", put(3, lapse_tax_age_init=60),
         f"{FILE}: lapse_tax_age_init must be 62 or 0 on a policy not in force, "
         "duration_mth 0 or less; it is not at point_id [3]"),
        ("a premium form that is neither", put(5, prem_form="flexibel"),
         f"{FILE}: prem_form must be laufend or einmal; it is not at point_id [5]"),
        ("a death benefit of no shape", put(5, db_form="keine"),
         f"{FILE}: db_form must be fund, prem_return, pct_fund or sum_assured; it is not "
         "at point_id [5]"),
        ("a glide that is neither on nor off", put(5, ablauf_flag="ja"),
         f"{FILE}: ablauf_flag must be True or False; it is not at point_id [5]"),
        ("a tariff with no row", put(5, charge_id="std_2027"),
         "charge_table.csv has no row for the charge_id of point_id [5]"),
        ("a return path with no rows", put(5, scenario_id="boom"),
         "fund_scenario_table.csv has no scenario for the scenario_id of point_id [5]"),
    ),
    tables=(
        ("mortality without a rate column", "mort_table.csv",
         lambda t: t.drop(columns="qx_tariff"), "mort_table.csv has no qx_tariff column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("qx_tariff", math.nextafter(1.0, 2.0), 8),
         f"mort_table.csv: qx_tariff must be {RATE}; it is not on line [8]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages must run from 18 to 100 without a gap or a repeat"),
        ("mortality that stops at 60", "mort_table.csv", lambda t: t[t["age"] <= 60],
         "point_id 1: mort_table.csv has no rate at age 61"),
        ("mortality that starts at 31", "mort_table.csv", lambda t: t[t["age"] > 30],
         "point_id 3: mort_table.csv has no rate at age 30"),
        ("lapses without their column", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("a lapse rate below 0", "lapse_table.csv", _cell("lapse_rate", -0.01, 4),
         f"lapse_table.csv: lapse_rate must be {RATE}; it is not on line [4]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=0),
         "lapse_table.csv: the policy years must run from 1 without a gap or a repeat"),
        ("lapses that stop at year 20", "lapse_table.csv", lambda t: t.head(20),
         "point_id 1: lapse_table.csv has no rate for policy year 21"),
        ("charges without a column", "charge_table.csv",
         lambda t: t.drop(columns="stornoabzug_rate"),
         "charge_table.csv has no stornoabzug_rate column"),
        ("a blank tariff id", "charge_table.csv", _cell("charge_id", None, 3),
         "charge_table.csv: charge_id must not be blank; it is on line [3]"),
        ("a spread of no month", "charge_table.csv", _cell("alpha_spread_months", 0),
         "charge_table.csv: alpha_spread_months must be a whole number of months, 1 or "
         "more; it is not on line [2]"),
        ("Stueckkosten below 0", "charge_table.csv", _cell("policy_fee_mth", -3.0),
         f"charge_table.csv: policy_fee_mth must be {NUMBER}; it is not on line [2]"),
        ("a charge in per cent", "charge_table.csv", _cell("beta_rate", 4.0),
         f"charge_table.csv: beta_rate must be {RATE}; it is not on line [2]"),
        ("a tariff twice", "charge_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "charge_table.csv: charge_id ['std_gross'] appears more than once"),
        ("a spread shorter than a year", "charge_table.csv",
         _cell("alpha_spread_months", 6, 4),
         "point_id 5: an acquisition charge spread over 6 months has no instalment on a "
         "premium paid every 12 months"),
        ("a spread of a year on an annual premium", "charge_table.csv",
         _cell("alpha_spread_months", 12, 4),
         "point_id 5: a Beitrag of 3000.0 does not cover the charges taken from it, 3150.0 "
         "for acquisition and 300.0 for administration"),
        ("a spread of two months", "charge_table.csv", _cell("alpha_spread_months", 2),
         "point_id 1: a Beitrag of 200.0 does not cover the charges taken from it, 900.0 "
         "for acquisition and 8.0 for administration"),
        ("an Einmalbeitrag that goes in its charges", "charge_table.csv",
         _cell("zuzahlung_charge_rate", 0.97),
         "point_id 2: a Beitrag of 50000.0 does not cover the charges taken from it, "
         "48500.0 for acquisition and 2000.0 for administration"),
        ("paths without a column", PATHS, lambda t: t.drop(columns="ter_ann"),
         f"{PATHS} has no ter_ann column"),
        ("a blank path id", PATHS, _cell("scenario_id", None),
         f"{PATHS}: scenario_id must not be blank; it is on line [2]"),
        *((case, PATHS, _cell("gross_return_ann", value, 3),
           f"{PATHS}: gross_return_ann must be a number above -1 and at most 1; it is not "
           "on line [3]")
          for case, value in (("a return of -100 per cent", -1.0),
                              ("a return in per cent", 5.0))),
        ("a TER in per cent", PATHS, _cell("ter_ann", 45.0, 3),
         f"{PATHS}: ter_ann must be {RATE}; it is not on line [3]"),
        ("a year of returns missing", PATHS, lambda t: t.drop(index=3),
         f"{PATHS}: the policy years of scenario base must run from 1 without a gap or a "
         "repeat"),
        ("returns that stop at year 20", PATHS, lambda t: t[t["policy_year"] <= 20],
         f"point_id 1: {PATHS} has no return for year 21"),
        ("a TER that eats the fund", PATHS,
         lambda t: _cell("ter_ann", 0.25)(_cell("gross_return_ann", -0.75)(t)),
         "point_id 1: the fund's return net of its TER in month 0, -1.0, is not above -1"),
    ),
    not_issued=(
        ("a life under 18", 1, {"entry_age": 17},
         "entry_age 17 is below entry_age_min, 18"),
        ("a Rentenbeginn past 85", 13, {"annuity_age": 86},
         "annuity_age 86 is above annuity_age_max, 85"),
        ("in force past Rentenbeginn", 6, {"duration_mth": 444},
         "duration_mth 444 is at or past Rentenbeginn, policy month 444"),
        ("a single premium with no Aufschubzeit", 2, {"annuity_age": 50},
         "duration_mth 0 is at or past Rentenbeginn, policy month 0"),
        ("in force on a premium its instalment uses up", 14, {"prem_pp": 31.0},
         "a Beitrag of 31.0 does not cover the charges taken from it, 30.0 for acquisition "
         "and 1.24 for administration"),
        ("in force on an instalment past its next premium", 17,
         {"charge_acq_pp_init": 2700.5},
         "a Beitrag of 3000.0 does not cover the charges taken from it, 2700.5 for "
         "acquisition and 300.0 for administration"),
    ),
    unread=(
        ("a premium once the paying term is over", 22, {},
         {"prem_pp": None, "prem_mode_months": None, "dynamik_rate": None,
          "pup_month": None, "charge_acq_pp_init": None}),
        ("a premium on a paid-up policy", 18, {},
         {"prem_pp": None, "prem_mode_months": 0, "dynamik_rate": "n/a",
          "charge_acq_pp_init": "n/a"}),
        ("a premium with no bill left", 16, {}, {"prem_pp": None, "dynamik_rate": None}),
        ("a single premium long paid", 15, {},
         {"prem_pp": None, "prem_mode_months": None, "prem_term_y": None,
          "dynamik_rate": None, "pup_month": None, "charge_acq_pp_init": None}),
        ("an instalment it has paid the last of", 6, {}, {"charge_acq_pp_init": 5000.0}),
        ("no instalment where the last is paid", 21, {}, {"charge_acq_pp_init": None}),
        ("no instalment where the next premium is past the window", 17,
         {"duration_mth": 49}, {"charge_acq_pp_init": None}),
        ("no instalment where no premium is left", 22, {}, {"charge_acq_pp_init": None}),
        ("an age for a tax step behind it", 19, {}, {"lapse_tax_age_init": 65}),
        ("no age for a tax step past its cover", 22, {}, {"lapse_tax_age_init": None}),
        ("the terms of a contract not yet concluded", 1, {},
         {"charge_acq_pp_init": None, "lapse_tax_age_init": None}),
        ("no age before its issue", 23, {}, {"lapse_tax_age_init": 0}),
        ("the terms of instalments on a single premium", 2, {},
         {"prem_mode_months": None, "prem_term_y": 99, "dynamik_rate": -1.0,
          "pup_month": 12}),
        ("the terms of a death benefit it has not", 1, {},
         {"db_pct": None, "sum_assured": None}),
        ("a Zuzahlung it has made", 20, {}, {"topup_amount": None}),
        ("the amounts of events it has not", 1, {},
         {"topup_amount": None, "wd_amount": "-"}),
        ("a Teilentnahme after Rentenbeginn", 1, {"wd_month": 360}, {"wd_amount": None}),
        ("what stands beside the cash flows", 1, {},
         {"sex": None, "rentenfaktor_id": None, "kapitalwahl": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("expense_infl", 0.5, "expenses", [13]),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""

    @pytest.fixture(autouse=True)
    def release_the_rows_a_test_has_compared(self, request):
        """Drop this model's rows of the splice once a test is done with them.

        A row of 444 months holds some 36,000 values in 50 MB, and the full grid compares
        82 rows.  S's points, which the rows share, stay.
        """
        yield
        if "spliced" in request.fixturenames:
            request.getfixturevalue("spliced").sec.Projection.clear_items()


# ---------------------------------------------------------------------------
# The opening state, formed outside S


def _account(row, months):
    """The unit price, the units, the premiums paid, the acquisition instalment still to be
    paid and the policies left of the S contract ``row`` after ``months`` months: the
    account ``technical-notes.md`` states, kept from issue in euros, from the input tables
    and no cell of either model."""
    def table(file, *keys):
        return pd.read_csv(CASES.folder / file).set_index(list(keys))
    rate = table("charge_table.csv", "charge_id").loc[row["charge_id"]]
    path = table(PATHS, "scenario_id", "policy_year").loc[row["scenario_id"]]
    qx = table("mort_table.csv", "age")["qx_tariff"]
    lapse = table("lapse_table.csv", "policy_year")["lapse_rate"]
    beta, once = rate["beta_rate"], rate["zuzahlung_charge_rate"]
    end = 12 * (row["annuity_age"] - row["entry_age"])
    base, mode, term = row["prem_pp"], row["prem_mode_months"], 12 * row["prem_term_y"]
    if row["prem_form"] == "einmal":
        bills, spread, instalment = range(1), 1, once * base
    else:
        bills = range(0, min(term, row["pup_month"] or term), mode)
        spread = min(60, term)
        instalment = rate["alpha_rate"] * base * term / mode / (spread / mode)
    price, fund, paid, lives = 100.0, 0.0, 0.0, 1.0
    for t in range(months):
        year, x = t // 12 + 1, row["entry_age"] + t // 12
        bill = base * (1.0 + row["dynamik_rate"]) ** (year - 1) if t in bills else 0.0
        extra = row["topup_amount"] if t == row["topup_month"] > 0 else 0.0
        paid += bill + extra
        fund += (1.0 - beta) * bill + (1.0 - once) * extra
        fund -= instalment if t in bills and t < spread else 0.0
        gross, left = path.at[year, "gross_return_ann"], end - 1 - t
        if row["ablauf_flag"] and left < 60:
            gross += (0.015 - gross) * (60 - left) / 60
        growth = (1.0 + gross - path.at[year, "ter_ann"]) ** (1 / 12)
        price, fund = price * growth, fund * growth
        fund -= rate["gamma_rate_ann"] / 12 * fund
        fund -= min(fund, rate["policy_fee_mth"])
        fund -= min(fund, row["wd_amount"]) if t == row["wd_month"] > 0 else 0.0
        least = {"fund": 0.0, "prem_return": paid, "pct_fund": row["db_pct"] * fund,
                 "sum_assured": row["sum_assured"]}[row["db_form"]]
        fund -= min(fund, qx[x] / 12 * max(least - fund, 0.0))
        step = 2.5 if year == max(13, 62 - row["entry_age"] + 1) else 1.0
        lives *= 1.0 - 0.75 * qx[x] / 12
        lives *= (1.0 - min(step * lapse[year], 0.4)) ** (1 / 12)
    owed = instalment if any(months <= t < spread for t in bills) else 0.0
    return price, fund / price, paid, owed, lives


def test_a_restated_row_opens_on_what_the_contract_leaves():
    """What the nine restated rows open with is what an account of each contract, kept
    outside both models, comes to at its month: the price of a unit before the month's
    return, the units after the last month's charges, the premiums paid before the month's
    own, the instalment of the acquisition charge where one is still to pay, and the count.

    The generator reads all five off ``FRV_DE_S``, and the splice compares this model with
    ``FRV_DE_S`` again.  A column both took for another instant than the page gives it, or
    an amount both had wrong, would pass there.
    """
    contracts = pd.read_csv(CASES.folder / "model_point_table.csv").set_index("policy_id")
    table = CASES.committed()
    rows = table[table["row_kind"] == "derived"]
    assert len(rows) == 9 and (rows["charge_acq_pp_init"] > 0.0).sum() == 2
    for label, row in rows.iterrows():
        opened = row[["unit_price_init", "units_init", "cum_prem_init",
                      "charge_acq_pp_init", "policy_count"]]
        assert list(opened) == pytest.approx(_account(
            contracts.loc[row["source_policy_id"]], row["source_mth"]), rel=1e-12), label


# ---------------------------------------------------------------------------
# What a point is asked for

# The columns some points alone read, each with the Projection cell that reads it.
ASKED = {"prem_term_y": "prem_term_y", "pup_month": "pup_month",
         "prem_mode_months": "prem_mode_months", "prem_pp": "prem_pp_base",
         "dynamik_rate": "dynamik_rate", "db_pct": "db_pct", "sum_assured": "sum_assured",
         "topup_amount": "topup_amount", "wd_amount": "wd_amount",
         "cum_prem_init": "cum_prem_init", "charge_acq_pp_init": "charge_acq_pp_init",
         "lapse_tax_age_init": "lapse_tax_age_init"}


def test_a_column_is_asked_for_exactly_where_a_cash_flow_reads_it(spliced, tmp_path):
    """A blank is refused on the points whose cash flows read the column, on all of them and
    on no other; and with every blank they allow, the points project as they did.

    What a cash flow reads is what ``result_cf()`` has evaluated on a fresh read, so the
    rule ``Data`` states of each column is held to the formulas and not to itself, on the
    rows of the splice: at, before and past the end of a paying term, a
    *Beitragsfreistellung*, a *Zuzahlung*, a *Teilentnahme*, the last acquisition instalment
    and each policy year the tax step can fall in.  A policy not in force is asked for its 0
    premiums paid whatever its benefit, as it is for its 0 units, and for neither term of a
    contract already concluded.
    """
    table = spliced.table
    if not SEC_FULL:
        cut = [(spliced.ids[policy], mth) not in CASES.full
               for policy, mth in zip(table["source_policy_id"], table["source_mth"])]
        table = table[cut]
    folder = CASES.inputs(tmp_path / "asked", table, spliced.edits)
    read, was = {}, {}
    with reading(folder, "asked") as model:
        for key, label in zip(point_keys(model), table.index):
            p = projection(model, key)
            was[label] = p.result_cf()
            for column, cell in ASKED.items():
                if len(p.cells[cell]) or (column == "cum_prem_init"
                                          and table.at[label, "duration_mth"] <= 0):
                    read.setdefault(column, []).append(label)
            del p, model.Projection[key]
        for column in ASKED:
            table.assign(**{column: None}).to_csv(folder.parent / "blank.csv")
            model.Data.model_point_file = "blank.csv"
            text = raised(model.Data.model_point_table) or ""
            assert text.startswith(f"ValueError: blank.csv: {column} must be "), text
            assert text.endswith(f"it is not at point_id {read[column]}"), text
    blank = table.astype(object)
    for column, labels in read.items():
        blank.loc[~blank.index.isin(labels), column] = None
    folder = CASES.inputs(tmp_path / "blank", blank, spliced.edits)
    with reading(folder, "blank") as model:
        for key, label in zip(point_keys(model), table.index):
            assert projection(model, key).result_cf().equals(was[label]), label
            del model.Projection[key]


def test_the_premiums_paid_are_asked_for_where_the_dynamic_lapse_reads_them(
        sec_model, tmp_path):
    """A policy in force whose benefit does not return its premiums need not say what it has
    paid while ``lapse_dyn_beta`` is 0: ``cum_prem_pp`` alone is then blank in its reports.
    Once that is on it is refused by name without it: a Reference decides it, so
    ``proj_len()`` and not the table's reader."""
    folder = CASES.inputs(tmp_path, put(22, cum_prem_init=None)(CASES.committed()))
    with reading(folder, "off") as model:
        p, was = point(model, 22), point(sec_model, 22)
        assert p.result_cf().equals(was.result_cf())
        fund = p.result_fund()
        assert fund.pop("cum_prem_pp").isna().all()
        assert fund.equals(was.result_fund().drop(columns="cum_prem_pp"))
    with reading(folder, "on", {"lapse_dyn_beta": 0.15}) as model:
        assert raised(point(model, 22).result_cf) == (
            "ValueError: point_id 22: cum_prem_init must be above 0 on a policy in force "
            "where lapse_dyn_beta is, not nan")
        assert raised(point(model, 12).result_cf) is None


def test_each_bound_itself_is_admitted(tmp_path):
    """A death benefit of the *Fondsguthaben* once and twice over, and a year the fund
    doubles in, are the last their rules admit."""
    table = put(4, db_pct=1.0)(put(12, db_pct=2.0)(CASES.committed()))
    folder = CASES.inputs(tmp_path, table, {PATHS: _cell("gross_return_ann", 1.0, 3)})
    with reading(folder, "bounds") as model:
        assert point(model, 4).nar_pp(0) == 0.0
        p = point(model, 12)
        assert p.nar_pp(0) == p.av_pp_at(0, p.AFT_WD) > 0.0
        assert point(model, 1).fund_return_gross_ann(12) == 1.0


def test_what_no_cash_flow_reads_is_refused_by_the_cell_that_reads_it(tmp_path):
    """A sex, a *Kapitalwahl* or a *Rentenfaktor* the model cannot use stops no projection
    and no other point: the cell a reader asks for it refuses, naming its own point."""
    table = put(1, sex="D", kapitalwahl="ja", rentenfaktor_id="std_2031")(
        put(3, annuity_age=80, prem_term_y=37)(CASES.committed()))
    none = "rentenfaktor_table.csv has no factor for its rentenfaktor_id at annuity_age"
    with (reading(CASES.inputs(tmp_path / "odd", table), "odd") as model,
          reading(model_path(SEC), "shipped") as was):
        p = point(model, 1)
        assert p.result_cf().equals(point(was, 1).result_cf())
        assert p.irr_ann() == point(was, 1).irr_ann()
        for cell, message in (
                ("sex", "sex must be M or F, not D"),
                ("kapitalwahl", "kapitalwahl must be True or False"),
                ("rentenfaktor_guar", f"{none} 67"), ("rentenfaktor_curr", f"{none} 67"),
                ("annuity_mth_pp", f"{none} 67")):
            assert raised(p.cells[cell]) == f"ValueError: point_id 1: {message}", cell
        assert raised(point(model, 3).rentenfaktor_curr) == (
            f"ValueError: point_id 3: {none} 80")
        assert point(model, 2).annuity_mth_pp() == point(was, 2).annuity_mth_pp()


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="rentenfaktor_curr"), " has no rentenfaktor_curr column"),
    (lambda t: t.iloc[:0], " has no rows"),
    (_cell("factor_id", None, 4), ": factor_id must not be blank; it is on line [4]"),
    (_cell("annuity_age", 67.5, 4), ": annuity_age must be a whole number from 0 to 150; "
                                    "it is not on line [4]"),
    (_cell("rentenfaktor_guar", -1.0, 4), f": rentenfaktor_guar must be {NUMBER}; it is "
                                          "not on line [4]"),
    (_cell("rentenfaktor_curr", None, 4), f": rentenfaktor_curr must be {NUMBER}; it is "
                                          "not on line [4]"),
    (lambda t: t.drop(index=20), ": the ages of factor rich_current must run from 60 to 75 "
                                 "without a gap or a repeat"),
], ids=("a column missing", "no rows", "a blank id", "half an age", "a factor below 0",
        "a blank factor", "a gap in the ages"))
def test_the_rentenfaktoren_are_checked_when_they_are_read(tmp_path, edit, message):
    """A *Rentenfaktor* file no factor can be read from stops no projection, and every cell
    that needs a factor says what is wrong with it."""
    file = "rentenfaktor_table.csv"
    with reading(CASES.inputs(tmp_path, edits={file: edit}), "factors") as model:
        p = point(model, 1)
        assert raised(p.result_cf) is None
        for cell in ("rentenfaktor_guar", "rentenfaktor_curr", "annuity_mth_pp"):
            assert raised(p.cells[cell]) == f"ValueError: {file}{message}", cell


# ---------------------------------------------------------------------------
# The policy's own calendar


def test_a_policy_is_billed_on_its_own_calendar(tmp_path):
    """The cycle of a premium's frequency starts at issue, so a policy valued between two
    bills pays its next one where its own calendar puts it.

    ``duration_mth`` is the policy months begun before the valuation date.  An annual payer
    issued on that date pays in month 0, with its commission and its issue expense; one
    issued two weeks before it, at 1, has paid all three and pays next in month 11; one
    whose tenth anniversary the date is, at 120, pays in month 0; and one whose tenth
    anniversary was two weeks before it, at 121, in month 11.  ``FRV_DE_S`` starts the cycle
    again at its valuation date.
    """
    table = CASES.committed()
    held = {"units_init": 25.0, "cum_prem_init": 3000.0, "charge_acq_pp_init": 630.0}
    for months, first in ((0, 0), (1, 11), (120, 0), (121, 11), (-3, 3)):
        row = put(5, duration_mth=months, **(held if months > 0 else {}))(table)
        with reading(CASES.inputs(tmp_path / str(months), row), "billed") as model:
            p = point(model, 5)
            due = [t for t in range(40) if p.prem_pp(t) > 0.0]
            assert due == list(range(first, 40, 12)), months
            new = months <= 0
            assert (p.comm_acq_pp(first) > 0.0) is (p.expense_acq_pp(first) > 0.0) is new
            assert p.commissions(first) == pytest.approx(
                (0.025 * 3000.0 * 42 * new + 0.015 * 3000.0) * p.pols_if(first), rel=1e-14)
    for label, mode, first in ((17, 12, 8), (16, 6, None)):
        with reading(model_path(SEC), "between") as model:
            p = point(model, label)
            due = [t for t in range(p.proj_len()) if p.prem_pp(t) > 0.0]
            assert due == ([] if first is None else list(range(first, 464, mode)))


def test_a_single_premium_is_paid_once(sec_model):
    """A single premium falls at issue.  Point 15, five years in force, pays nothing and is
    charged nothing on a premium, and its units only fall; ``FRV_DE_S``, whose premium falls
    in the first month of its frame, would take the 50,000 EUR a second time."""
    p = point(sec_model, 15)
    df = p.result_cf()
    assert not df[["premiums", "prem_to_av", "charge_acq", "charge_admin_prem"]].any().any()
    assert p.units_pp(0) == p.units_init() > p.units_pp(143) > 0.0
    late = point(sec_model, 24)
    assert [t for t in range(late.proj_len()) if late.prem_pp(t) > 0.0] == [14]


def test_the_acquisition_charge_goes_on_where_it_stood(sec_model):
    """The charge a policy still owes is the instalments its own calendar has left.

    Point 14, a year in force, has paid twelve of sixty monthly instalments of 30 EUR and
    pays the other forty-eight; point 17, 40 months in force, has paid four of five annual
    ones of 630 EUR and pays the last in month 8, its policy month 48; and points 15, 18 and
    22, a single premium, a policy past its sixtieth month and one past its paying term,
    owe nothing.
    """
    p = point(sec_model, 14)
    assert [p.charge_acq_pp(t) for t in range(60)] == [30.0] * 48 + [0.0] * 12
    assert p.cum_charge_acq_pp(p.proj_len() - 1) == 48 * 30.0
    p = point(sec_model, 17)
    assert [t for t in range(464) if p.charge_acq_pp(t) != 0.0] == [8]
    assert p.charge_acq_pp(8) == p.cum_charge_acq_pp(463) == pytest.approx(630.0, rel=1e-14)
    for label in (15, 18, 22):
        p = point(sec_model, label)
        assert p.cum_charge_acq_pp(p.proj_len() - 1) == 0.0, label


def test_a_nettotarif_has_no_instalment_to_state(tmp_path):
    """An instalment of 0 is right where the tariff takes no acquisition charge, and only
    there: point 14 on the *Nettotarif*, a year in force, states 0 and gives up none.  On
    its own tariff it is refused, as ``CASES.malformed`` has it for point 17."""
    row = put(14, charge_id="std_netto", charge_acq_pp_init=0.0)(CASES.committed())
    with reading(CASES.inputs(tmp_path, row), "netto") as model:
        p = point(model, 14)
        assert not p.result_cf()["charge_acq"].any() and p.check_acq_charge()
        assert p.prem_to_av_pp(0) == pytest.approx(0.99 * 200.0, rel=1e-14)


def test_a_premium_changed_since_issue_leaves_the_instalment_as_struck(tmp_path):
    """``prem_pp`` gives the premiums still to come, at the level of policy year 1, and
    ``charge_acq_pp_init`` what each of them gives up, struck on the premiums of the day the
    contract was concluded.

    Point 14, its 200 EUR a month cut to 100, states 100 and gives up 30 EUR a month as
    before; had it a *Beitragsdynamik* of 3 per cent and declined its first step, it would
    state 200 / 1.03, pay 200 on, and 206 a year later.  Point 21, whose last two steps were
    declined, states what it pays in its seventh policy year over 1.03 ** 6, and pays 3 per
    cent more from its next anniversary, in month 7.
    """
    table = CASES.committed()
    for i, (label, dynamik, pays, base, step, owed) in enumerate((
            (14, 0.0, 100.0, 100.0, 12, 48), (14, 0.03, 200.0, 200.0 / 1.03, 12, 48),
            (21, 0.03, 168.83, 168.83 / 1.03 ** 6, 7, 0))):
        row = put(label, prem_pp=base, dynamik_rate=dynamik)(table)
        with reading(CASES.inputs(tmp_path / str(i), row), "changed") as model:
            p = point(model, label)
            for t, bill in ((0, pays), (step - 1, pays), (step, pays * (1.0 + dynamik))):
                assert p.prem_pp(t) == pytest.approx(bill, rel=1e-14), (label, t)
            taken = [p.charge_acq_pp(t) for t in range(60)]
            assert taken == [30.0] * owed + [0.0] * (60 - owed), label
            assert p.check_acq_charge() and p.check_prem_split()


def test_a_premium_may_go_whole_in_its_charges_and_no_further(tmp_path):
    """An instalment of the acquisition charge and the *beitragsbezogene* charge may take a
    premium whole, and not a cent more, on a policy issued as on one in force.

    ``FRV_DE_S`` computes on past that: the *Anlagebeitrag* is negative and comes back
    through the *Stueckkosten*.  Of a policy in force the first bill still to come is
    looked at, which on point 17 is eight months away.
    """
    table = CASES.committed()
    whole = [(1, 0, table, {"charge_table.csv": _cell("alpha_rate", rate)})
             for rate in (0.16, 0.16001)]
    whole += [(label, t, put(label, charge_acq_pp_init=most + more)(table), None)
              for label, t, most in ((14, 0, 192.0), (17, 8, 2700.0))
              for more in (0.0, 0.01)]
    for i, (label, t, rows, edits) in enumerate(whole):
        with reading(CASES.inputs(tmp_path / str(i), rows, edits), "whole") as model:
            p = point(model, label)
            text = raised(p.result_cf)
            if i % 2:
                assert text.startswith(f"ValueError: point_id {label}: a Beitrag of "), text
                assert " does not cover the charges taken from it, " in text
            else:
                assert text is None and p.prem_pp(t) > 0.0
                assert p.prem_to_av_pp(t) == pytest.approx(0.0, abs=1e-9)


def test_the_tax_step_waits_for_the_age_of_the_contract_s_own_law(tmp_path):
    """Half the gain is taxable once twelve years have run and an age is attained: 62 on a
    contract concluded from 2012 on, 60 on one of 2005 to 2011, and an older one is not
    under that law.  A policy in force says which, and one that is not has 62.

    Point 18, entered at 40, attains 60 in policy months 240 to 251 and 62 in 264 to 275;
    with no age to attain its step is the thirteenth policy year, 144 to 155, half over at
    its month 150 and gone at month 216.
    """
    for months in (150, 216):
        for age, first in ((62, 264), (60, 240), (0, 144)):
            row = put(18, duration_mth=months, lapse_tax_age_init=age)(CASES.committed())
            folder = CASES.inputs(tmp_path / f"{months}_{age}", row)
            with reading(folder, "law") as model:
                p = point(model, 18)
                step = {months + t: p.lapse_rate(t) / p.lapse_rate_base(t)
                        for t in range(p.proj_len()) if p.lapse_tax_step(t) != 1.0}
                assert list(step) == list(range(max(first, months), first + 12)), age
                assert all(up == pytest.approx(2.5, rel=1e-14) for up in step.values())
                assert p.lapse_tax_age() == age
                assert point(model, 1).lapse_tax_age() == 62


def test_the_acquisition_ledger_is_s_s_from_the_valuation_date_on(spliced):
    """The splice leaves ``cum_charge_acq_pp``, which counts from the valuation date where
    S's counts from issue: on every row it is what S's has gained since S's month ``d``, and
    on a point issued at the valuation date or after it, S's whole ledger."""
    for label in spliced.table.index:
        p, d = point(spliced.sec, label), int(spliced.table.at[label, "source_mth"])
        s = spliced.s_point(spliced.ids[spliced.table.at[label, "source_policy_id"]])
        began = s.proj_start()
        before = s.cum_charge_acq_pp(d - 1) if d > began else 0.0
        for t in range(p.t_entry(), p.proj_len()):
            assert close(p.cum_charge_acq_pp(t), s.cum_charge_acq_pp(d + t) - before,
                         floor=1e-9), (label, t)
        assert p.check_acq_charge() is True


# ---------------------------------------------------------------------------
# The market's calendar


def test_the_market_s_next_year_is_every_policy_s(sec_model, tmp_path):
    """A return path starts at the valuation date, whatever the policy's age.

    Points 12 and 22 are one contract on the stressed path, issued now and thirty months in
    force.  Both lose a fifth of the unit price in the twelve months after the valuation
    date and earn 5 per cent a year after them; ``FRV_DE_S`` gives the fall to the
    contract's own first year, which point 22 has behind it.  The shipped paths end with
    year 50, which point 5's 42 years reach when they begin 96 months on, and pass when
    they begin a month later: that point is refused.
    """
    new, held = point(sec_model, 12), point(sec_model, 22)
    for p in (new, held):
        assert [p.scenario_year(t) for t in (0, 11, 12, 113)] == [1, 1, 2, 10]
        assert [p.fund_return_net_ann(t) for t in (0, 11, 12)] == pytest.approx(
            [-0.2045, -0.2045, 0.0455], abs=1e-15)
        assert p.unit_price(11) == pytest.approx(0.7955 * p.unit_price_open(0), rel=1e-14)
    assert held.unit_price_open(0) == pytest.approx(85.0405851, rel=1e-8)
    for months, last in ((96, 599), (97, 600)):
        row = put(5, duration_mth=-months)(CASES.committed())
        with reading(CASES.inputs(tmp_path / str(months), row), "late") as model:
            p = point(model, 5)
            assert p.proj_len() - 1 == last
            assert raised(p.scenario_year, last) == (None if months == 96 else (
                f"ValueError: point_id 5: {PATHS} has no return for year 51"))


def test_expenses_are_in_valuation_date_euros(sec_model):
    """The maintenance expense starts at its Reference in month 0 on a policy of any age,
    and inflates from there."""
    for label in CASES.sampled:
        p = point(sec_model, label)
        assert p.expense_maint_pp(0) == 4.0
        assert p.expense_maint_pp(p.proj_len() - 1) == pytest.approx(
            4.0 * 1.02 ** ((p.proj_len() - 1) / 12), rel=1e-14)


# ---------------------------------------------------------------------------
# The fund, and the last month


def test_the_two_ways_to_a_month_s_closing_fund_agree_to_the_last_bit(spliced):
    """``units_pp(t + 1)`` takes month ``t``'s charges off itself, one cell a month, and
    ``av_pp_at`` tells the same month instant by instant: the closing balance over the
    closing price is the units carried on, bit for bit.  ``av_at`` is each balance times the
    count that weights the month."""
    twins = spliced.table.index[spliced.table["row_kind"] == "twin"]
    for label in (*twins, *(spliced.label("derived", *row) for row in (
            (2, 61), (9, 120), (102, 89), (104, 50)))):
        p = point(spliced.sec, label)
        for t in range(p.t_entry(), p.proj_len()):
            assert p.units_pp(t + 1) == p.av_pp_at(t, p.BEF_DECR) / p.unit_price(t)
            for timing in (p.BEF_CHARGE, p.AFT_CHARGE, p.AFT_WD, p.BEF_DECR):
                assert p.av_at(t, timing) == p.av_pp_at(t, timing) * p.pols_if(t)


def test_a_fund_its_charges_use_up_stays_in_force(spliced):
    """The charges take what is there and no more.  Then the units are 0 for good and the
    contract stays in force: nothing more is charged, a surrender pays nothing, and what a
    death still pays is the insurer's alone, with no *Risikobeitrag* to meet it.

    Variant 101 loses its last units to the *Risikobeitrag*, in month 115; 102 to the
    *Stueckkosten*, in month 89; and 104 to a *Teilentnahme* of more than it holds, in month
    50.  A policy that opens with no units, 101 restated at month 116, goes on so; it has no
    yield, and gives the top of the bracket it is sought in, as 102, which gets nothing for
    what it pays, gives the bottom.
    """
    charges = ("charge_admin_fund", "charge_policy_fee", "charge_risk", "stornoabzug")
    for variant, t, taken, asked in (
            (101, 115, lambda p: p.charge_risk_pp(115),
             lambda p: p.mort_rate_tariff_mth(115) * p.nar_pp(115)),
            (102, 89, lambda p: p.charge_policy_fee_pp(89), lambda p: p.policy_fee_mth()),
            (104, 50, lambda p: p.withdrawals_pp(50), lambda p: p.wd_amount())):
        p, _ = spliced.row("twin", variant, None)
        assert 0.0 < taken(p) < asked(p)
        assert p.units_pp(t) > 0.0 == p.units_pp(t + 1) == p.units_pp(p.proj_len())
        after = p.result_cf().iloc[t + 1:]
        assert not after[[*charges, "claims_lapse", "claims_maturity"]].any().any()
        assert (after["pols_if"] > 0.0).all()
        assert after["claims_death"].equals(after["death_strain"].rename("claims_death"))
        assert bool((after["death_strain"] > 0.0).all()) is (variant != 102)
        assert p.check_net_cf() and p.check_units_roll_fwd() and p.check_benefit_funding()
    assert spliced.row("twin", 102, None)[0].irr_ann() == pytest.approx(-0.99, rel=1e-15)
    p, _ = spliced.row("derived", 101, 116)
    assert p.duration_mth_init() == 116 and p.units_init() == 0.0 < p.death_strain(0)
    assert p.irr_ann() == 5.0


def test_nobody_surrenders_in_the_last_month(sec_model):
    """The end of the last month is *Rentenbeginn*: whoever is left matures, whatever the
    lapse table says of the policy year and with the dynamic lapse on, and nobody is
    carried past it."""
    with reading(model_path(SEC), "dynamic", {"lapse_dyn_beta": 0.15}) as model:
        for m in (sec_model, model):
            for key in point_keys(m):
                p = projection(m, key)
                last = p.proj_len() - 1
                assert p.duration_mth(last) == p.end_mth() - 1 and p.lapse_rate(last) > 0.0
                assert p.lapse_rate_mth(last) == p.pols_lapse(last) == 0.0
                left = p.pols_if(last) * (1.0 - p.mort_rate_mth(last))
                assert p.pols_maturity(last) == left > 0.0
                assert not any(p.pols_maturity(t) for t in range(last))
                assert p.pols_if_at(last + 1, p.BEF_NB) == 0.0
                assert p.claims(last, p.MATURITY) == left * p.av_maturity_pp()
                if m is model:
                    del p, m.Projection[key]


# ---------------------------------------------------------------------------
# The caps, and amounts of any size


def test_each_cap_binds_past_its_bound_and_not_at_it():
    """A monthly death rate is capped at 1 and an annual lapse rate at ``lapse_cap``.

    ``mort_be_factor`` is set where point 8's last monthly rate comes to 1 or a rounding
    below it, and to twice that: past the cap everyone left dies, where ``FRV_DE_S`` would
    count fewer than none, and the checks close.  The dynamic lapse at a hundredfold is past
    the shipped cap on point 6, which opens below its premiums; and with the cap at 1
    everyone surrenders in month 0.
    """
    with reading(model_path(SEC), "rate") as model:
        q = point(model, 8).mort_rate(239)
    for factor, dead in ((0.75 * 12.0 / q, False), (1.5 * 12.0 / q, True)):
        with reading(model_path(SEC), "deaths", {"mort_be_factor": factor}) as model:
            p = point(model, 8)
            assert p.mort_rate_mth(239) == pytest.approx(1.0) and p.mort_rate_mth(239) <= 1
            if dead:
                assert p.mort_rate(239) > 12.0 and p.pols_maturity(239) == 0.0
            assert p.check_pols_roll_fwd() and p.check_net_cf()
            assert p.check_benefit_funding()
    for cap in (0.4, 1.0):
        refs = {"lapse_dyn_beta": 100.0, "lapse_cap": cap}
        with reading(model_path(SEC), "lapses", refs) as model:
            p = point(model, 6)
            assert p.lapse_rate_base(0) + p.lapse_dyn_add(0) > 1.0
            assert p.lapse_rate(0) == cap
            assert p.lapse_rate_mth(0) == 1.0 - (1.0 - cap) ** (1.0 / 12.0)
            assert (p.pols_if(1) == 0.0) is (cap == 1.0)
            assert p.check_pols_roll_fwd() and p.check_net_cf()


def test_the_checks_close_on_a_contract_of_any_size(tmp_path):
    """Every tolerance is a share of the amounts it adds, so a contract a million times the
    size, whose roundings are too, closes every check."""
    table = CASES.committed()
    money = ["prem_pp", "sum_assured", "topup_amount", "wd_amount", "units_init",
             "cum_prem_init", "charge_acq_pp_init"]
    table = table.assign(**{column: 1e6 * table[column] for column in money})
    with reading(CASES.inputs(tmp_path, table), "large") as model:
        for key in point_keys(model):
            p = projection(model, key)
            failed = [name for name in p.cells
                      if name.startswith("check_") and not name.endswith("_resid")
                      and p.cells[name]() is not True]
            assert not failed, (p.point_id(), failed)
            del p, model.Projection[key]


# A fault each check is for: the point it is looked for on, the cell that has it, and what
# the cell's formula says, less or other than it should.
FAULTS = {
    "check_net_cf": (12, "net_cf", " - commissions(t)", ""),
    "check_prem_split": (12, "prem_to_av_pp", " - charge_admin_prem_pp(t)", ""),
    "check_units_roll_fwd": (12, "units_pp", "(av - charge_risk_pp(t - 1))", "av"),
    "check_av_roll_fwd": (12, "av_pp_at", "av_pp_at(t, AFT_WD) - charge_risk_pp(t)",
                          "av_pp_at(t, AFT_WD)"),
    "check_benefit_funding": (12, "av_releases", "pols_death(t) + ", ""),
    "check_pols_roll_fwd": (12, "pols_lapse", "AFT_DEATH", "BEF_DECR"),
    "check_acq_charge": (14, "charge_acq_pp", "reg = acq_instalment_pp()",
                         "reg = charge_acq_total() / acq_instalments()"),
}


def test_each_check_sees_its_fault_on_a_million_contracts(tmp_path):
    """Each of the seven checks holds of one contract and of a million, and fails on both
    for a fault of the kind it is for.

    A residual per contract, of the units, the fund or the acquisition ledger, is held to
    the amounts of a contract, and one of the block to the block's.  A tolerance that grew
    with ``policy_count`` on the first kind would pass, at a million, the *Risikobeitrag* of
    a benefit 1 per cent above the fund, a hundred-thousandth of it, left in the fund, or an
    instalment rebuilt from a premium of 200.01 EUR where it was struck on 200.
    """
    table = CASES.committed()
    points = table.loc[[12]].assign(db_pct=1.01), table.loc[[14]].assign(prem_pp=200.01)
    rows = pd.concat([row.assign(policy_count=count) for count in (1.0, 1e6)
                      for row in points])
    rows = rows.set_axis(pd.RangeIndex(1, 5, name="point_id"))
    with reading(CASES.inputs(tmp_path, rows), "faults") as model:
        assert set(FAULTS) == {name for name in model.Projection.cells
                               if name.startswith("check_") and not name.endswith("_resid")}
        for name, (label, cell, was, now) in FAULTS.items():
            cells, places = model.Projection.cells[cell], (1, 3) if label == 12 else (2, 4)
            shipped = cells.formula.source
            assert shipped.count(was) == 1, name
            for formula, holds in ((shipped, True), (shipped.replace(was, now), False)):
                cells.formula = formula
                for place in places:
                    assert point(model, place).cells[name]() is holds, (name, place)
            cells.formula = shipped


# ---------------------------------------------------------------------------
# The yield of a policy in force


def test_the_yield_of_a_policy_in_force_is_of_the_months_it_has_left(spliced):
    """``irr_ann`` is the rate at which the fund held at the valuation date and the money
    still to come in grow to what the policy withdraws and the fund at *Rentenbeginn*, and
    ``gross_return_ref`` the path's geometric mean over the same months.

    Counted here flow by flow, each at its own power of the rate, on S points restated in
    force: at a first anniversary, on a single premium, between a *Zuzahlung* and a
    *Teilentnahme*, and on the path that changes every year.  Point 1's charges cost 1.34
    per cent a year from issue and 1.04 from month 59 on: what is taken by then is not in
    it.
    """
    for case in ((1, 59), (2, 61), (9, 120), (10, 77), (105, 132)):
        p, _ = spliced.row("derived", *case)
        n, rate = p.proj_len(), p.irr_ann()
        growth = (1.0 + rate) ** (1.0 / 12.0)
        paid = p.av_pp(0) * growth ** n + math.fsum(
            (p.prem_pp(t) + p.topup_pp(t)) * growth ** (n - t)
            - p.withdrawals_pp(t) * growth ** (n - t - 1) for t in range(n))
        assert paid == pytest.approx(p.av_maturity_pp(), rel=1e-11), case
        logs = [math.log1p(p.fund_return_gross_ann(t)) for t in range(n)]
        assert p.gross_return_ref() == pytest.approx(math.expm1(math.fsum(logs) / n),
                                                     rel=1e-11), case
    issued, _ = spliced.row("twin", 1, 0)
    late, _ = spliced.row("derived", 1, 59)
    assert issued.reduction_in_yield() == pytest.approx(0.013407, abs=1e-6)
    assert late.reduction_in_yield() == pytest.approx(0.010384, abs=1e-6)


def test_the_reduction_in_yield_is_what_charges_cost_on_a_level_path_alone(tmp_path):
    """With every charge, the TER and the death rates at 0 nothing is taken from the
    policyholder's money, and on a level path the reduction in yield is 0, whatever is paid
    in or withdrawn and when, on a policy issued and on one in force.

    Off a level path it is not: the reference weighs every month alike, the yield each by
    the money in it.  Point 12 pays in over the year its path falls and the year after, and
    point 8's fund is at its largest in the months of its glide.
    """
    charges = ("alpha_rate", "beta_rate", "gamma_rate_ann", "policy_fee_mth",
               "zuzahlung_charge_rate", "stornoabzug_rate")
    table = CASES.committed().assign(charge_acq_pp_init=0.0)
    folder = CASES.inputs(tmp_path, table, {
        "charge_table.csv": lambda t: t.assign(**dict.fromkeys(charges, 0.0)),
        "mort_table.csv": lambda t: t.assign(qx_tariff=0.0),
        PATHS: lambda t: t.assign(ter_ann=0.0)})
    with reading(folder, "free") as model:
        for label in (2, 4, 14, 18, 20):
            assert point(model, label).reduction_in_yield() == pytest.approx(
                0.0, abs=1e-12), label
        for label, cost in ((12, -0.016730), (8, 0.002879)):
            assert point(model, label).reduction_in_yield() == pytest.approx(
                cost, abs=1e-6), label


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_frv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_frv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound, deaths certain and lapses at their cap, on a glide that is
    no whole number of months, on contracts of each of the three laws, and with every cell
    blank that no cash flow of the point reads."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[1, 6, 8, 12, 15, 18, 20, 22]].astype(object)
    paid = ["prem_pp", "prem_mode_months", "dynamik_rate"]
    table.loc[[15, 18, 22], paid] = None
    table.loc[15, ["prem_term_y", "pup_month"]] = None
    table.loc[[1, 6, 8, 12, 15, 20, 22], "sum_assured"] = None
    table.loc[20, "topup_amount"] = None
    table["charge_acq_pp_init"] = None
    table["lapse_tax_age_init"] = [None, 60, None, None, 0, 0, 62, None]
    folder = compiled_case(build, tmp_path / "caps", model_points=table)
    refs = {"mort_be_factor": 2000.0, "lapse_dyn_beta": 50.0, "lapse_cap": 0.35,
            "glide_months": 36.5, "expense_infl": -0.5}
    with reading(folder, "caps", refs) as model:
        points = [projection(model, key) for key in point_keys(model)]
        assert {p.mort_rate_mth(p.proj_len() - 1) for p in points} == {1.0}
        assert point(model, 6).lapse_rate(0) == 0.35
        assert point(model, 18).lapse_tax_step(0) == 2.5
        assert not point(model, 8).fund_return_gross_ann(239 - 36) == 0.05
    lines = compiled_mismatches(build, folder, refs=refs, also=_frv_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: FRV_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (202.93141580895252, 1.0, (
                1.0, 0.6776214532847519, 0.5434635733889938, 0.42137012401010765,
                0.3032393347485326)),
            "premiums": (40586.2831617905, 200.0, (
                200.0, 135.52429065695037, 108.69271467779875, 84.27402480202153,
                60.64786694970652)),
            "prem_to_av": (37413.08421464035, 162.0, (
                162.0, 130.10331903067237, 104.34500609068681, 80.90306380994068,
                58.22195227171826)),
            "charge_acq": (1549.747620678535, 30.0, (
                30.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (1623.4513264716202, 8.0, (
                8.0, 5.420971626278015, 4.34770858711195, 3.370960992080861,
                2.4259146779882608)),
            "charge_admin_fund": (2033.1753433662147, 9.835212882914545, (
                0.04065045019213267, 3.0096407129132876, 6.011446956168434,
                8.468717045071267, 9.835212882914545)),
            "charge_policy_fee": (608.7942474268575, 3.0, (
                3.0, 2.0328643598542557, 1.6303907201669814, 1.264110372030323,
                0.9097180042455978)),
            "charge_risk": (5.849973094259023, 0.10658795756589302, (
                0.0026959233121107654, 0.021262557839475407, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3047.802204823108, 31.1948568788602, (
                0.009999865203834396, 1.1884411902730596, 4.564240969607862,
                13.783575630516387, 31.1948568788602)),
            "claims_lapse": (22522.641344117088, 237.75505586273312, (
                0.8205701478205383, 30.5025328425777, 60.926298090798475, 85.8148223993839,
                0.0)),
            "claims_maturity": (39298.91174389215, 39298.91174389215, (
                0.0, 0.0, 0.0, 0.0, 39298.91174389215)),
            "av_releases": (64864.96781301165, 39330.10660077101, (
                0.8285480705402896, 31.675027114471153, 65.49053906040633, 99.5983980299003,
                39330.10660077101)),
            "death_strain": (4.387479820694266, 0.07994096817441976, (
                0.002021942484083074, 0.015946918379606552, 0.0, 0.0, 0.0)),
            "expenses": (1319.97059636228, 204.26463778405906, (
                204.26463778405906, 3.2350777257310503, 3.0052483304636946,
                2.7064210209402435, 32.52944087304315)),
            "commissions": (2408.7942474268575, 1803.0, (
                1803.0, 2.0328643598542557, 1.6303907201669814, 1.264110372030323,
                0.9097180042455978)),
            "net_cf": (2087.866187427654, 1966.223313353039, (
                -1966.223313353039, 5.20085025292012, 7.353907212816691, 9.133257016211886,
                -20.268313312140343)),
            "liability_cf": (-2087.866187427654, 1966.223313353039, (
                1966.223313353039, -5.20085025292012, -7.353907212816691,
                -9.133257016211886, 20.268313312140343)),
        },
        "result_fund": {
            "unit_price": (75639.01159409517, 379.94533328093206, (
                100.37148195588313, 139.61442070010781, 194.92186467426686,
                272.1390321828258, 379.94533328093206)),
            "units_pp": (74377.09887336499, 340.95064061511675, (
                0.0, 125.86950751701717, 226.00200422481603, 294.7003917332713,
                340.95064061511675)),
            "av_pp": (18255262.45110601, 129063.1584355768, (
                0.0, 17508.15872532426, 43889.68980550217, 79902.65544295007,
                129063.1584355768)),
            "av_pp_bef_charge": (18390647.53876368, 129735.31802621314, (
                162.60180076853067, 17765.911621151514, 44245.44532897798, 80392.1926355474,
                129735.31802621314)),
            "av_pp_aft_charge": (18384969.876878988, 129699.88419670658, (
                159.56115031833852, 17758.470143246224, 44231.383967645736,
                80369.0945873885, 129699.88419670658)),
            "av_pp_aft_wd": (18384969.876878988, 129699.88419670658, (
                159.56115031833852, 17758.470143246224, 44231.383967645736,
                80369.0945873885, 129699.88419670658)),
            "av_pp_bef_decr": (18384962.335302718, 129699.88419670658, (
                159.55845439502642, 17758.43876502209, 44231.383967645736, 80369.0945873885,
                129699.88419670658)),
            "cum_prem_pp": (12996000.0, 72000.0, (
                200.0, 18000.0, 36000.0, 54000.0, 72000.0)),
            "db_floor_pp": (12996000.0, 72000.0, (
                200.0, 18000.0, 36000.0, 54000.0, 72000.0)),
            "nar_pp": (79283.80414974315, 1383.9516545527658, (
                40.43884968166148, 241.52985675377568, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.098696413614, 0.0007931546485625, (
                5e-05, 9.7435855e-05, 0.0001898749168125, 0.0004070137469375,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.131595218152, 0.0010575395314166667, (
                6.666666666666667e-05, 0.00012991447333333335, 0.00025316655575,
                0.0005426849959166666, 0.0010575395314166667)),
            "lapse_rate_mth": (1.0933788155510553, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    2: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (136.17179528359213, 1.0, (
                1.0, 0.7649583728893863, 0.644688957028859, 0.5473372989429076,
                0.45723911511994547)),
            "premiums": (50000.0, 50000.0, (
                50000.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (46750.0, 46750.0, (
                46750.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (1250.0, 1250.0, (
                1250.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (2000.0, 2000.0, (
                2000.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (2206.1525660466423, 11.730916953593841, (
                11.730916953593841, 10.63598959842644, 10.665486209645785,
                10.778326029953318, 10.721443570226782)),
            "charge_policy_fee": (408.5153858507764, 3.0, (
                3.0, 2.294875118668159, 1.934066871086577, 1.642011896828723,
                1.3717173453598364)),
            "charge_risk": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3615.78564487774, 34.00545948130758, (
                8.097118628861027, 10.74859074178951, 15.780790752500675,
                23.349270084624173, 34.00545948130758)),
            "claims_lapse": (30340.377661275303, 287.15398404981386, (
                241.21162080560399, 218.68234019209464, 108.07815857533278,
                278.9587659312912, 0.0)),
            "claims_maturity": (42839.675660510235, 42839.675660510235, (
                0.0, 0.0, 0.0, 0.0, 42839.675660510235)),
            "av_releases": (76795.83896666327, 42873.68111999154, (
                249.308739434465, 229.43093093388416, 123.85894932783346, 302.3080360159154,
                42873.68111999154)),
            "death_strain": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (911.6260575096578, 204.28299828801576, (
                204.28299828801576, 3.5486697582990216, 3.1639237440645163,
                3.035124878985207, 48.298802474805896)),
            "commissions": (2000.0, 2000.0, (
                2000.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (2953.0418943877607, 1060.447918665578, (
                1060.447918665578, 9.382194958795576, 9.435629336667844, 9.385213047796835,
                -36.20564155921927)),
            "liability_cf": (-2953.0418943877607, 1060.447918665578, (
                -1060.447918665578, -9.382194958795576, -9.435629336667844,
                -9.385213047796835, 36.20564155921927)),
        },
        "result_fund": {
            "unit_price": (30548.8057438148, 213.06329134996662, (
                100.37148195588313, 120.81675249813767, 145.96687684196257,
                176.35244032341535, 213.06329134996662)),
            "units_pp": (92041.7786677047, 467.3532360321224, (
                0.0, 460.3338748862927, 453.35259172441226, 446.65766296310716,
                440.21136259736664)),
            "av_pp": (13703231.045159489, 93445.74771335335, (
                0.0, 55410.204915666334, 65929.54555688227, 78477.63858594756,
                93445.74771335335)),
            "av_pp_bef_charge": (13801059.743679605, 93792.88180464852, (
                46923.66781437536, 55616.043828645896, 66174.46192222183, 78769.16885269752,
                93792.88180464852)),
            "av_pp_aft_charge": (13796997.478743687, 93766.43358419737, (
                46908.936897421765, 55599.13981768874, 66154.91830674128, 78746.47656048434,
                93766.43358419737)),
            "av_pp_aft_wd": (13796997.478743687, 93766.43358419737, (
                46908.936897421765, 55599.13981768874, 66154.91830674128, 78746.47656048434,
                93766.43358419737)),
            "av_pp_bef_decr": (13796997.478743687, 93766.43358419737, (
                46908.936897421765, 55599.13981768874, 66154.91830674128, 78746.47656048434,
                93766.43358419737)),
            "cum_prem_pp": (10200000.0, 50000.0, (
                50000.0, 50000.0, 50000.0, 50000.0, 50000.0)),
            "db_floor_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "nar_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.08398278632775, 0.0007931546485625, (
                0.00017261356075, 0.00025272351425, 0.0003700124971875, 0.0005417352971875,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.11197704843700002, 0.0010575395314166667, (
                0.00023015141433333332, 0.00033696468566666665, 0.00049334999625,
                0.0007223137295833333, 0.0010575395314166667)),
            "lapse_rate_mth": (0.697911231792532, 0.006475736578073321, (
                0.005143012831822946, 0.005143012831822946, 0.002535048613836688,
                0.006475736578073321, 0.0)),
        },
    },
    3: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (229.89194689010094, 1.0, (
                1.0, 0.6436549271878478, 0.4905251651144988, 0.36086424667732836,
                0.2442975186101855)),
            "premiums": (46130.06799111415, 600.0, (
                600.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (42362.11970682294, 465.0, (
                465.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (1922.7455646466374, 111.0, (
                111.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (1845.2027196445658, 24.0, (
                24.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (3025.86697436355, 11.655015714121948, (
                0.11668184777371414, 3.6612943914849776, 7.249182060260034,
                10.148126911938089, 11.655015714121948)),
            "charge_policy_fee": (689.6758406703029, 3.0, (
                3.0, 1.9309647815635433, 1.4715754953434963, 1.082592740031985,
                0.7328925558305566)),
            "charge_risk": (4.309345534170874, 0.07280377226397904, (
                0.0046659514573609145, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3926.6809573901733, 36.96709404386896, (
                0.0153946238439564, 0.885694911059395, 4.135308421601486,
                13.650526922700246, 36.96709404386896)),
            "claims_lapse": (32943.901738450135, 291.9771194576252, (
                2.3842706526182593, 37.10981515940671, 73.47552498101302,
                102.84090507495011, 0.0)),
            "claims_maturity": (46570.70785417397, 46570.70785417397, (
                0.0, 0.0, 0.0, 0.0, 46570.70785417397)),
            "av_releases": (83438.05854086364, 46607.674948217835, (
                2.396165812869195, 37.9955100704661, 77.6108334026145, 116.49143199765038,
                46607.674948217835)),
            "death_strain": (3.2320091506281554, 0.054602829197984266, (
                0.0034994635930206863, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1520.8559652180566, 204.2609927295348, (
                204.2609927295348, 3.1745018633867326, 2.898243952441253, 2.560492456519802,
                26.469312466037856)),
            "commissions": (2911.951019866712, 2229.0, (
                2229.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (3051.761450623829, 2295.143144393897, (
                -2295.143144393897, 2.417757309661788, 5.822513603162277, 8.670227195450272,
                -14.081404196085352)),
            "liability_cf": (-3051.761450623829, 2295.143144393897, (
                2295.143144393897, -2.417757309661788, -5.822513603162277,
                -8.670227195450272, 14.081404196085352)),
        },
        "result_fund": {
            "unit_price": (113153.02373431007, 518.7873462841435, (
                100.37148195588313, 150.92019013556066, 227.7690379055378,
                343.74946507697484, 518.7873462841435)),
            "units_pp": (103598.02229195375, 367.94242313403635, (
                0.0, 150.7628018046647, 259.53325786114385, 327.23518559455397,
                367.8446333302896)),
            "av_pp": (31411052.00141371, 190126.854213593, (
                0.0, 22668.93969317965, 58894.85668200571, 112070.59795324589,
                190126.854213593)),
            "av_pp_bef_charge": (31611074.82579036, 190833.14117028474, (
                466.72739109485656, 22753.150713729843, 59113.64044752259,
                112486.92000249251, 190833.14117028474)),
            "av_pp_aft_charge": (31601840.057083912, 190782.43288499216, (
                463.61070924708287, 22744.46242605141, 59095.86203741071,
                112455.79827249188, 190782.43288499216)),
            "av_pp_aft_wd": (31601840.057083912, 190782.43288499216, (
                463.61070924708287, 22744.46242605141, 59095.86203741071,
                112455.79827249188, 190782.43288499216)),
            "av_pp_bef_decr": (31601834.4342987, 190782.43288499216, (
                463.6060432956255, 22744.46242605141, 59095.86203741071, 112455.79827249188,
                190782.43288499216)),
            "cum_prem_pp": (19846800.0, 88800.0, (
                600.0, 22200.0, 44400.0, 66600.0, 88800.0)),
            "db_floor_pp": (19846800.0, 88800.0, (
                600.0, 22200.0, 44400.0, 66600.0, 88800.0)),
            "nar_pp": (111999.5279034483, 1878.1126266075225, (
                136.38929075291713, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.10161746490450001, 0.0007931546485625, (
                2.56579059375e-05, 6.05e-05, 0.0001426558353125, 0.0003363749974375,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13548995320600002, 0.0010575395314166667, (
                3.421054125e-05, 8.066666666666667e-05, 0.00019020778041666666,
                0.00044849999658333337, 0.0010575395314166667)),
            "lapse_rate_mth": (1.306322899113337, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    4: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (164.77466520952393, 1.0, (
                1.0, 0.7183602355709573, 0.6042601661426138, 0.5039324019707172,
                0.3895755553696)),
            "premiums": (33262.292612530335, 1200.0, (
                1200.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (30782.31079180159, 1020.0, (
                1020.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (1149.4901162275296, 132.0, (
                132.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (1330.4917045012135, 48.0, (
                48.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (1159.7105106732645, 7.666374306768905, (
                0.25594727898750197, 2.2708991951391884, 4.532269445851355,
                6.513678110230572, 7.665680610088795)),
            "charge_policy_fee": (494.32399562857177, 3.0, (
                3.0, 2.155080706712872, 1.8127804984278413, 1.5117972059121516,
                1.1687266661088)),
            "charge_risk": (275.47320528810616, 3.2420611337472556, (
                0.014584023203980275, 0.20895840007446292, 0.6717393033148971,
                1.7103526914212412, 3.241769838660135)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2272.5070526775085, 26.744432897555672, (
                0.12031662832539007, 1.7238707315608328, 5.541662511598754,
                14.109567378385588, 26.742029944128983)),
            "claims_lapse": (13329.247963455375, 176.38487101809372, (
                5.24797764035801, 23.01163682695265, 30.475415546241067, 65.99276529116868,
                0.0)),
            "claims_maturity": (30626.335560675187, 30626.335560675187, (
                0.0, 0.0, 0.0, 0.0, 30626.335560675187)),
            "av_releases": (46021.48567284198, 30650.646263240316, (
                5.3573562512804145, 24.578788758457634, 35.51327358035365,
                78.81956815098833, 30650.646263240316)),
            "death_strain": (206.60490396607963, 2.431545850310442, (
                0.010938017402985207, 0.15671880005584718, 0.5038044774861729,
                1.2827645185659309, 2.4313273789951007)),
            "expenses": (1074.250296706419, 204.27319999640426, (
                204.27319999640426, 3.308433959446706, 3.076336706784332,
                2.8911615797519516, 41.37813650556613)),
            "commissions": (1818.9343891879553, 1338.0, (
                1338.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (1309.6999424582318, 1359.013606711616, (
                -1359.013606711616, 1.1697855424239705, 3.436648063323589,
                5.561901909246081, -31.733286769703504)),
            "liability_cf": (-1309.6999424582318, 1359.013606711616, (
                1359.013606711616, -1.1697855424239705, -3.436648063323589,
                -5.561901909246081, 31.733286769703504)),
        },
        "result_fund": {
            "unit_price": (44892.80252141997, 266.1514382447996, (
                100.37148195588313, 127.7268507674672, 163.14148406974837,
                208.37547989759875, 266.1514382447996)),
            "units_pp": (45846.08027112662, 296.1931773911559, (
                0.0, 98.99958160419833, 183.90237496673996, 248.12320806930646,
                295.7264677356959)),
            "av_pp": (8806124.951786071, 78416.72074693965, (
                0.0, 12598.105098377466, 29891.066457713856, 51511.43686201496,
                78416.72074693965)),
            "av_pp_bef_charge": (8888389.510206461, 78708.02471490978, (
                1023.7891159500078, 12644.904785601131, 30002.1063760253, 51702.79255517348,
                78708.02471490978)),
            "av_pp_aft_charge": (8885375.412828907, 78685.34770873106, (
                1020.5331686710203, 12638.743559404731, 29991.605849431293,
                51686.866857034685, 78685.34770873106)),
            "av_pp_aft_wd": (8885375.412828907, 78685.34770873106, (
                1020.5331686710203, 12638.743559404731, 29991.605849431293,
                51686.866857034685, 78685.34770873106)),
            "av_pp_bef_decr": (8884801.978208229, 78677.02642215653, (
                1020.5185846478164, 12638.452676934172, 29990.494177107095,
                51683.47284489192, 78677.02642215653)),
            "cum_prem_pp": (7128000.0, 52800.0, (
                1200.0, 13200.0, 26400.0, 39600.0, 52800.0)),
            "db_floor_pp": (9773912.9541118, 86553.88247960417, (
                1122.5864855381224, 13902.617915345205, 32990.766434374425,
                56855.55354273816, 86553.88247960417)),
            "nar_pp": (888537.5412828915, 7868.534770873113, (
                102.05331686710201, 1263.8743559404738, 2999.1605849431326,
                5168.6866857034765, 7868.534770873113)),
            "mort_rate_mth": (0.09183488075400001, 0.0007931546485625, (
                0.00010717944050000001, 0.00017261356075, 0.0002779958656875,
                0.0004924866338125, 0.0007931546485625)),
            "mort_rate_tariff_mth": (0.122446507672, 0.0010575395314166667, (
                0.00014290592066666666, 0.00023015141433333332, 0.00037066115425,
                0.0006566488450833333, 0.0010575395314166667)),
            "lapse_rate_mth": (0.8500141486227333, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.001682142552739574,
                0.002535048613836688, 0.0)),
        },
    },
    5: {"rows": 504, "months": (0, 125, 251, 377, 503),
        "result_cf": {
            "pols_if": (246.07339688675307, 1.0, (
                1.0, 0.622915501580914, 0.45575395991130846, 0.32309454339058846,
                0.2095418767241214)),
            "premiums": (62614.75028098148, 3000.0, (
                3000.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (53560.37139024465, 2070.0, (
                2070.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (2792.9038626386864, 630.0, (
                630.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (6261.475028098148, 300.0, (
                300.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (15831.517190158454, 49.297039144247314, (
                2.0776896764867807, 19.193792261576572, 34.19959248049847,
                45.40394280551227, 48.061108342114395)),
            "charge_policy_fee": (1230.366984433765, 5.0, (
                5.0, 3.11457750790457, 2.2787697995565424, 1.6154727169529424,
                1.047709383620607)),
            "charge_risk": (11.199462583415505, 0.11044618437868818, (
                0.01974211082782246, 0.07629353503007169, 0.0, 0.0, 0.0)),
            "stornoabzug": (853.0044435423085, 6.374680996308341, (
                0.21297825655339114, 0.6449541582397554, 1.7319174559533446,
                2.298936895864723, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4465.111771125912, 38.35268372116828, (
                0.04779430810275439, 0.8494270770685505, 3.6615834569283,
                13.869940900710535, 38.08094060954941)),
            "claims_lapse": (41797.21773357311, 312.3593688191087, (
                10.435934571116166, 31.60275375374801, 84.86395534171388,
                112.64790789737143, 0.0)),
            "claims_maturity": (47973.9185837791, 47973.9185837791, (
                0.0, 0.0, 0.0, 0.0, 47973.9185837791)),
            "av_releases": (95080.85293508288, 48011.99952438865, (
                10.681900552651443, 33.03991483778377, 90.25745625459552,
                128.81678569394668, 48011.99952438865)),
            "death_strain": (8.399596937561627, 0.08283463828401615, (
                0.014806583120866846, 0.057220151272553754, 0.0, 0.0, 0.0)),
            "expenses": (1656.4702924769263, 204.25953627591645, (
                204.25953627591645, 3.1187375057816955, 2.8236166684224027,
                2.4633274133098175, 22.884798458802916)),
            "commissions": (4089.221254214722, 3195.0, (
                3195.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (21226.37582782557, 2461.9639328151693, (
                -2461.9639328151693, 19.853659805696722, 35.38666306758595,
                46.85502500502012, 26.224019266932086)),
            "liability_cf": (-21226.37582782557, 2461.9639328151693, (
                2461.9639328151693, -19.853659805696722, -35.38666306758595,
                -46.85502500502012, -26.224019266932086)),
        },
        "result_fund": {
            "unit_price": (148079.1903968681, 648.0515600875201, (
                100.37148195588313, 159.55205056136293, 254.56856838335707,
                406.16937094035166, 648.0515600875201)),
            "units_pp": (130237.12876600308, 357.57850938983404, (
                0.0, 193.1208931368595, 294.7716415938838, 345.9846044898984,
                353.92675329625956)),
            "av_pp": (44673822.23039117, 228513.89673728746, (
                0.0, 30698.794025748393, 74761.867951247, 140008.24379824905,
                228513.89673728746)),
            "av_pp_bef_charge": (44950436.97783673, 229362.78463035185, (
                2077.6896764867806, 30812.834506227777, 75039.59480056704,
                140528.3491607084, 229362.78463035185)),
            "av_pp_aft_charge": (44902966.540858895, 229128.4218457215, (
                2070.6119868102937, 30777.021671721548, 74959.55520576648,
                140382.8208115477, 229128.4218457215)),
            "av_pp_aft_wd": (44902966.540858895, 229128.4218457215, (
                2070.6119868102937, 30777.021671721548, 74959.55520576648,
                140382.8208115477, 229128.4218457215)),
            "av_pp_bef_decr": (44902950.65223689, 229128.4218457215, (
                2070.592244699466, 30776.8991935767, 74959.55520576648, 140382.8208115477,
                229128.4218457215)),
            "cum_prem_pp": (32508000.0, 126000.0, (
                3000.0, 33000.0, 63000.0, 96000.0, 126000.0)),
            "db_floor_pp": (32508000.0, 126000.0, (
                3000.0, 33000.0, 63000.0, 96000.0, 126000.0)),
            "nar_pp": (415098.2282716463, 4177.978900296928, (
                929.3880131897063, 2222.978328278452, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.10278462870825, 0.0007931546485625, (
                1.5931540875e-05, 4.1322314062499994e-05, 0.00010717944050000001,
                0.00030579545225, 0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13704617161100002, 0.0010575395314166667, (
                2.12420545e-05, 5.509641875e-05, 0.00014290592066666666,
                0.0004077272696666667, 0.0010575395314166667)),
            "lapse_rate_mth": (1.4584258159435384, 0.006475736578073321, (
                0.005143012831822946, 0.001682142552739574, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    6: {"rows": 348, "months": (0, 86, 173, 260, 347),
        "result_cf": {
            "pols_if": (229.1961027730616, 1.0, (
                1.0, 0.8152551627071684, 0.645250728669007, 0.5041206951234252,
                0.3660107047871878)),
            "premiums": (57299.025693265394, 250.0, (
                250.0, 203.81379067679208, 161.31268216725175, 126.03017378085629,
                91.50267619679694)),
            "prem_to_av": (55007.06466553478, 240.0, (
                240.0, 195.6612390497204, 154.8601748805617, 120.98896682962204,
                87.84256914892507)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (2291.9610277306156, 10.0, (
                10.0, 8.152551627071684, 6.45250728669007, 5.041206951234251,
                3.660107047871878)),
            "charge_admin_fund": (5256.619254325775, 21.508898414388643, (
                5.7051150343723975, 11.109092723668091, 15.766896209514018,
                19.67979112931832, 21.508898414388643)),
            "charge_policy_fee": (687.5883083191848, 3.0, (
                3.0, 2.445765488121505, 1.935752186007021, 1.5123620853702755,
                1.0980321143615632)),
            "charge_risk": (1.0863700483504724, 0.10547129835328402, (
                0.10547129835328402, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (7165.683272763221, 68.22160025928515, (
                1.3337441990785905, 4.761212568222272, 13.168750249773755,
                32.03115660827931, 68.22160025928515)),
            "claims_lapse": (56268.616150426955, 536.8720027677136, (
                57.82545999875694, 112.60192831063031, 159.80113302539877,
                199.4219852141053, 0.0)),
            "claims_maturity": (85944.76512676652, 85944.76512676652, (
                0.0, 0.0, 0.0, 0.0, 85944.76512676652)),
            "av_releases": (149378.24977242041, 86012.9867270258, (
                59.08010072407057, 117.36314087885259, 172.96988327517252,
                231.4531418223846, 86012.9867270258)),
            "death_strain": (0.8147775362628543, 0.07910347376496302, (
                0.07910347376496302, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1254.6117047585994, 39.2112114130638, (
                4.134995459308147, 3.8747024642541374, 3.535779839886966, 3.191581432375005,
                39.2112114130638)),
            "commissions": (859.485385398981, 3.75, (
                3.75, 3.057206860151881, 2.4196902325087764, 1.8904526067128444,
                1.3725401429519541)),
            "net_cf": (6122.343092730082, 22.191123158793946, (
                10.84648739965257, 14.775500514455262, 18.199685609815365,
                21.151326126834995, -14.316713979393672)),
            "liability_cf": (-6122.343092730082, 22.191123158793946, (
                -10.84648739965257, -14.775500514455262, -18.199685609815365,
                -21.151326126834995, 14.316713979393672)),
        },
        "result_fund": {
            "unit_price": (84266.86844537537, 430.2776418982537, (
                118.83983463576563, 163.47485911404527, 225.70970914152812,
                311.637355596144, 430.2776418982537)),
            "units_pp": (143059.60398963466, 545.7456731819791, (
                190.0, 331.94827801167196, 431.97218012763994, 500.29474918078546,
                545.7456731819791)),
            "av_pp": (37455304.537597656, 233953.0679004319, (
                22496.0, 54064.35864418093, 97139.45956949833, 155333.49674149914,
                233953.0679004319)),
            "av_pp_bef_charge": (37678274.49720545, 235063.05288961114, (
                22820.46013748959, 54506.08953780213, 97741.20669053552, 156151.42421003024,
                235063.05288961114)),
            "av_pp_aft_charge": (37667810.92858115, 235001.28712638872, (
                22811.755022455218, 54489.46301541768, 97713.77138886288,
                156109.38635397772, 235001.28712638872)),
            "av_pp_aft_wd": (37667810.92858115, 235001.28712638872, (
                22811.755022455218, 54489.46301541768, 97713.77138886288,
                156109.38635397772, 235001.28712638872)),
            "av_pp_bef_decr": (37667809.82472404, 235001.28712638872, (
                22811.649551156865, 54489.46301541768, 97713.77138886288,
                156109.38635397772, 235001.28712638872)),
            "cum_prem_pp": (23533500.0, 111000.0, (
                24250.0, 45750.0, 67500.0, 89250.0, 111000.0)),
            "db_floor_pp": (23533500.0, 111000.0, (
                24250.0, 45750.0, 67500.0, 89250.0, 111000.0)),
            "nar_pp": (14830.49811006499, 1438.2449775447822, (
                1438.2449775447822, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.098096413614, 0.0007931546485625, (
                5.5e-05, 0.00010717944050000001, 0.0002088624085, 0.0004070137469375,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13079521815200001, 0.0010575395314166667, (
                7.333333333333333e-05, 0.00014290592066666666, 0.0002784832113333333,
                0.0005426849959166666, 0.0010575395314166667)),
            "lapse_rate_mth": (0.9064803791058396, 0.006475736578073321, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    7: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (189.62276860008944, 1.0, (
                1.0, 0.6926381571998044, 0.5678130172372379, 0.4504673353517953,
                0.33291461808000644)),
            "premiums": (23047.20825846539, 250.0, (
                250.0, 173.1595392999511, 0.0, 0.0, 0.0)),
            "prem_to_av": (20382.758114430915, 206.25, (
                206.25, 166.23315772795306, 0.0, 0.0, 0.0)),
            "charge_acq": (1742.5618136958583, 33.75, (
                33.75, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (921.8883303386157, 10.0, (
                10.0, 6.926381571998044, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (816.3302042559467, 3.9100416112777117, (
                0.05154312406709529, 2.852133790287891, 3.4248231811653405,
                2.491567057743863, 1.6278349134416819)),
            "charge_policy_fee": (568.8683058002683, 3.0, (
                3.0, 2.077914471599413, 1.7034390517117135, 1.3514020060553857,
                0.9987438542400193)),
            "charge_risk": (1214.0544335273264, 7.3207103414231876, (
                3.5313097340909945, 2.562605159851495, 2.762606882914994, 4.809217434117332,
                7.1995933927835205)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1849.8086094008645, 10.950577258804794, (
                2.6617649913371966, 3.266106962835853, 5.217536245692496, 8.06508835403631,
                10.556400685215412)),
            "claims_lapse": (9120.39123724958, 58.62390652372176, (
                1.0264237841086774, 28.898789512078586, 34.70039509441639,
                25.231739059610867, 0.0)),
            "claims_maturity": (6496.3567759656335, 6496.3567759656335, (
                0.0, 0.0, 0.0, 0.0, 6496.3567759656335)),
            "av_releases": (16556.015797470583, 6501.513481606261, (
                1.039706474877628, 30.24294260502582, 37.845976177922644, 29.68991433805918,
                6501.513481606261)),
            "death_strain": (910.5408251454949, 5.490532756067391, (
                2.648482300568246, 1.921953869888621, 2.0719551621862453,
                3.6069130755879995, 5.399695044587641)),
            "expenses": (1229.868085549605, 204.26711602821595, (
                204.26711602821595, 3.261588282292723, 3.0539729081678315,
                2.773658942902254, 35.57390644709633)),
            "commissions": (2370.708123876981, 2028.75, (
                2028.75, 2.5973930894992665, 0.0, 0.0, 0.0)),
            "net_cf": (752.5860530459345, 2185.332745470626, (
                -2185.332745470626, 6.638099752056232, 2.7649410454379715,
                2.2716144794263284, -31.14742933121875)),
            "liability_cf": (-752.5860530459345, 2185.332745470626, (
                2185.332745470626, -6.638099752056232, -2.7649410454379715,
                -2.2716144794263284, 31.14742933121875)),
        },
        "result_fund": {
            "unit_price": (30499.222504021945, 99.9624224331545, (
                99.9624224331545, 97.00151883876174, 94.09294657026649, 91.27158729330304,
                88.53482594275025)),
            "units_pp": (64876.879042544446, 262.10382642231497, (
                0.0, 167.3295770279608, 256.4104566989702, 242.40058501760205,
                220.91405488929948)),
            "av_pp": (6050224.408244353, 25054.51526889503, (
                0.0, 16237.324709906556, 24135.48493021697, 22132.603049087207,
                19565.939802039364)),
            "av_pp_bef_charge": (6074715.81972952, 25066.908364085688, (
                206.17249626838117, 16471.132932199343, 24126.415402233833,
                22124.286155381793, 19558.587397931304)),
            "av_pp_aft_charge": (6072225.140774587, 25057.641636994667, (
                203.12095314431406, 16464.015148966293, 24117.383798383275,
                22115.75508384295, 19550.69775108182)),
            "av_pp_aft_wd": (6072225.140774587, 25057.641636994667, (
                203.12095314431406, 16464.015148966293, 24117.383798383275,
                22115.75508384295, 19550.69775108182)),
            "av_pp_bef_decr": (6069753.480049917, 25054.51526889503, (
                199.58964341022306, 16460.315374223574, 24112.51845222345,
                22105.07902132587, 19529.071805563704)),
            "cum_prem_pp": (7935000.0, 30000.0, (
                250.0, 20250.0, 30000.0, 30000.0, 30000.0)),
            "db_floor_pp": (12960000.0, 40000.0, (
                40000.0, 40000.0, 40000.0, 40000.0, 40000.0)),
            "nar_pp": (6887774.859225413, 39796.87904685568, (
                39796.87904685568, 23535.984851033707, 15882.616201616725,
                17884.24491615705, 20449.30224891818)),
            "mort_rate_mth": (0.096710413614, 0.0007931546485625, (
                6.655e-05, 0.0001178973845625, 0.0002297486493125, 0.000447715121625,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.12894721815200003, 0.0010575395314166667, (
                8.873333333333334e-05, 0.00015719651275, 0.00030633153241666665,
                0.0005969534955, 0.0010575395314166667)),
            "lapse_rate_mth": (1.0021170654529346, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    8: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (153.81427049211635, 1.0, (
                1.0, 0.73086052172468, 0.6165386633040807, 0.5273562802859875,
                0.4151655332962891)),
            "premiums": (61525.70819684655, 400.0, (
                400.0, 292.344208689872, 246.61546532163229, 210.942512114395,
                166.06621331851562)),
            "prem_to_av": (57003.50276332797, 344.0, (
                344.0, 251.4160194732899, 236.75084670876697, 202.5048116298192,
                159.423564785775)),
            "charge_acq": (2061.1771056447164, 40.0, (
                40.0, 29.2344208689872, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (2461.0283278738616, 16.0, (
                16.0, 11.69376834759488, 9.864618612865291, 8.4377004845758,
                6.642648532740625)),
            "charge_admin_fund": (1887.679663268704, 13.184750571389666, (
                0.0863194744820595, 4.160724449107477, 8.242001723232454, 12.03115258489859,
                13.184750571389666)),
            "charge_policy_fee": (461.4428114763491, 3.0, (
                3.0, 2.1925815651740397, 1.849615989912242, 1.5820688408579624,
                1.2454965998888672)),
            "charge_risk": (13.20938149099641, 0.2688507976096849, (
                0.00999601050067148, 0.22888991622828406, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3537.4102978215947, 41.81873940571536, (
                0.05187355284615668, 3.3304864778825323, 10.078380606802064,
                23.694023020089745, 41.81873940571536)),
            "claims_lapse": (21954.951982361177, 313.31485714137096, (
                1.759616040178927, 85.54453876076487, 83.52436824859804, 121.9036510545009,
                0.0)),
            "claims_maturity": (52682.75329898167, 52682.75329898167, (
                0.0, 0.0, 0.0, 0.0, 52682.75329898167)),
            "av_releases": (78165.20854304617, 52724.572038387385, (
                1.80399258514958, 88.70335780147619, 93.6027488554001, 145.59767407459066,
                52724.572038387385)),
            "death_strain": (9.907036118247309, 0.2016380982072637, (
                0.0074970078755036106, 0.17166743717121308, 0.0, 0.0, 0.0)),
            "expenses": (1010.0601297010168, 204.27657036091426, (
                204.27657036091426, 3.431115620195559, 3.1076760013970133,
                2.940095519178476, 43.99660561019311)),
            "commissions": (3322.885622952698, 2406.0, (
                2406.0, 4.385163130348079, 3.699231979824484, 3.164137681715925,
                2.4909931997777344)),
            "net_cf": (2541.6845009826657, 2551.187751883807, (
                -2551.187751883807, 39.522438959377034, 13.149328344788488,
                15.946688709437954, -25.414703105951684)),
            "liability_cf": (-2541.6845009826657, 2551.187751883807, (
                2551.187751883807, -39.522438959377034, -13.149328344788488,
                -15.946688709437954, 25.414703105951684)),
        },
        "result_fund": {
            "unit_price": (38371.206264856155, 223.41124469706307, (
                100.37148195588313, 124.91660884353519, 156.04159164968775,
                194.92186467426686, 223.41124469706307)),
            "units_pp": (76990.11819703275, 566.8780429941597, (
                0.0, 179.5307228982461, 340.2125372084636, 466.1915463117881,
                566.8780429941597)),
            "av_pp": (13770690.223736323, 126536.73882127732, (
                0.0, 22343.36750904456, 52890.82593053777, 90534.60577817772,
                126536.73882127732)),
            "av_pp_bef_charge": (13901898.61774645, 127031.26357052547, (
                345.27789792823796, 22771.64698560555, 53472.73229589786, 91256.35199318417,
                127031.26357052547)),
            "av_pp_aft_charge": (13897703.143092014, 126996.50575463283, (
                342.1915784537559, 22762.954073859146, 53456.36411282389, 91230.53790518588,
                126996.50575463283)),
            "av_pp_aft_wd": (13897703.143092014, 126996.50575463283, (
                342.1915784537559, 22762.954073859146, 53456.36411282389, 91230.53790518588,
                126996.50575463283)),
            "av_pp_bef_decr": (13897686.729490958, 126996.50575463283, (
                342.1815824432552, 22762.64089520272, 53456.36411282389, 91230.53790518588,
                126996.50575463283)),
            "cum_prem_pp": (11568000.0, 96000.0, (
                400.0, 24000.0, 48000.0, 72000.0, 96000.0)),
            "db_floor_pp": (11568000.0, 96000.0, (
                400.0, 24000.0, 48000.0, 72000.0, 96000.0)),
            "nar_pp": (71620.16105365806, 1376.7237270270707, (
                57.80842154624412, 1237.0459261408541, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.08913395885325001, 0.0007931546485625, (
                0.000129687123, 0.0001898749168125, 0.00030579545225, 0.0004924866338125,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.11884527847100002, 0.0010575395314166667, (
                0.00017291616399999998, 0.00025316655575, 0.0004077272696666667,
                0.0006566488450833333, 0.0010575395314166667)),
            "lapse_rate_mth": (0.7891729818906528, 0.006475736578073321, (
                0.005143012831822946, 0.005143012831822946, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    9: {"rows": 384, "months": (0, 95, 191, 287, 383),
        "result_cf": {
            "pols_if": (211.1936618746774, 1.0, (
                1.0, 0.6677731835285199, 0.5278032493474785, 0.4031009430657821,
                0.28502093036463916)),
            "premiums": (75863.44268719012, 12692.924286658714, (
                300.0, 200.33195505855596, 158.34097480424353, 120.93028291973462,
                85.50627910939174)),
            "prem_to_av": (70536.21425233308, 12372.787477064168, (
                240.0, 192.31867685621373, 152.0073358120738, 116.09307160294524,
                82.08602794501607)),
            "charge_acq": (2792.9044923609226, 312.6336031196727, (
                48.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (2534.323942496129, 12.0, (
                12.0, 8.013278202342239, 6.333638992169742, 4.837211316789385,
                3.42025116437567)),
            "charge_admin_fund": (4100.968954980106, 17.324705546816137, (
                0.06022288917352987, 4.82021302232451, 12.90112250660913,
                15.229734954001868, 17.324705546816137)),
            "charge_policy_fee": (633.5809856240322, 3.0, (
                3.0, 2.0033195505855597, 1.5834097480424354, 1.2093028291973462,
                0.8550627910939175)),
            "charge_risk": (7.6095172005747465, 0.13860176551945505, (
                0.003425270865811667, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (6916.397799274718, 6916.397799274718, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5731.2058496997815, 54.95026358996799, (
                0.012396552678631531, 1.5520507865445696, 8.905134547462795,
                22.534686397914427, 54.95026358996799)),
            "claims_lapse": (44638.37109258066, 427.45440151660364, (
                1.223101441885903, 48.856664851579744, 130.76059696686227, 154.333673651509,
                0.0)),
            "claims_maturity": (69225.69215533667, 69225.69215533667, (
                0.0, 0.0, 0.0, 0.0, 69225.69215533667)),
            "av_releases": (126505.9597589914, 69280.64241892664, (
                1.2329290414151757, 50.40871563812431, 139.66573151432505,
                176.86836004942342, 69280.64241892664)),
            "death_strain": (5.707137900431059, 0.10395132413959128, (
                0.00256895314935875, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1378.6951902590872, 204.26333836264095, (
                204.26333836264095, 3.2171515490601688, 2.9740189284072764,
                2.6626220339469366, 30.658387744010852)),
            "commissions": (3830.3714784360477, 2884.5, (
                2884.5, 3.0049793258783395, 2.375114622063653, 1.8139542437960194,
                1.282594186640876)),
            "net_cf": (4854.614086066198, 3025.702259155751, (
                -3025.702259155751, 8.614679900313797, 15.46903769635038, 16.79967282224564,
                -10.340962428366003)),
            "liability_cf": (-4854.614086066198, 3025.702259155751, (
                3025.702259155751, -8.614679900313797, -15.46903769635038,
                -16.79967282224564, 10.340962428366003)),
        },
        "result_fund": {
            "unit_price": (85193.43774658535, 415.306940435721, (
                100.37148195588313, 142.75531847078267, 203.7908095169458,
                290.9222191401021, 415.306940435721)),
            "units_pp": (147354.5613144094, 584.740616342642, (
                0.0, 200.23271490763972, 478.3490490050098, 518.4777536341604,
                584.740616342642)),
            "av_pp": (37986558.86472301, 241948.0429994053, (
                0.0, 28478.492523875815, 97122.34793069956, 150278.44136875775,
                241948.0429994053)),
            "av_pp_bef_charge": (38255356.6461921, 243135.9061897934, (
                240.8915566941195, 28873.354852942484, 97772.20979642507, 151125.768530058,
                243135.9061897934)),
            "av_pp_aft_charge": (38244640.80703055, 243072.12221324595, (
                237.83133380494596, 28863.13651422925, 97744.76674397597, 151084.9870879255,
                243072.12221324595)),
            "av_pp_aft_wd": (38229640.80703055, 243072.12221324595, (
                237.83133380494596, 28863.13651422925, 97744.76674397597, 151084.9870879255,
                243072.12221324595)),
            "av_pp_bef_decr": (38229630.98693626, 243072.12221324595, (
                237.82790853408014, 28863.13651422925, 97744.76674397597, 151084.9870879255,
                243072.12221324595)),
            "cum_prem_pp": (27456000.0, 135200.0, (
                300.0, 28800.0, 77600.0, 106400.0, 135200.0)),
            "db_floor_pp": (27456000.0, 135200.0, (
                300.0, 28800.0, 77600.0, 106400.0, 135200.0)),
            "nar_pp": (124543.67957827082, 2175.4374754875153, (
                62.168666195054044, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.099737735928, 0.0007931546485625, (
                4.1322314062499994e-05, 8.05255e-05, 0.00017261356075, 0.0003700124971875,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.132983647904, 0.0010575395314166667, (
                5.509641875e-05, 0.00010736733333333334, 0.00023015141433333332,
                0.00049334999625, 0.0010575395314166667)),
            "lapse_rate_mth": (1.1542199822831358, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    10: {"rows": 468, "months": (0, 116, 233, 350, 467),
        "result_cf": {
            "pols_if": (236.64798893313116, 1.0, (
                1.0, 0.6342097966597731, 0.4763268151352041, 0.3452598247985221,
                0.22973673827151103)),
            "premiums": (57956.35488307323, 150.0, (
                150.0, 124.12499034052051, 125.28629303737769, 122.04410905965591,
                105.95860907516305)),
            "prem_to_av": (54125.73185821602, 123.5936202806752, (
                114.75, 119.1599907268997, 120.27484131588257, 117.16234469726967,
                101.72026471215653)),
            "charge_acq": (1512.3688295342697, 29.25, (
                29.25, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (2318.2541953229293, 6.0, (
                6.0, 4.9649996136208205, 5.011451721495107, 4.881764362386236,
                4.238344363006522)),
            "charge_admin_fund": (3479.265417775524, 14.751266812099463, (
                0.02879406888609397, 3.2862467242389215, 7.386088703828743,
                11.600535384797706, 14.751266812099463)),
            "charge_policy_fee": (709.9439667993934, 3.0, (
                3.0, 1.9026293899793192, 1.4289804454056123, 1.0357794743955662,
                0.6892102148145332)),
            "charge_risk": (2.998563320542395, 0.0502370894991575, (
                0.0010702108646623363, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4663.668824169667, 46.787896690679766, (
                0.0031807094469310368, 0.6569899010420734, 3.8303791759323844,
                15.604269700961446, 46.787896690679766)),
            "claims_lapse": (37837.294994468946, 352.57710132222627, (
                0.5767582018285178, 33.308361257490276, 74.86431889501543,
                117.56009333323634, 0.0)),
            "claims_maturity": (58942.83887468026, 58942.83887468026, (
                0.0, 0.0, 0.0, 0.0, 58942.83887468026)),
            "av_releases": (101441.55377082847, 58989.62677137094, (
                0.579136253126952, 33.96535115853235, 78.69469807094782, 133.16436303419778,
                58989.62677137094)),
            "death_strain": (2.2489224904067964, 0.037677817124368115, (
                0.0008026581484967523, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1575.879804548635, 204.26032592088305, (
                204.26032592088305, 3.1571877217506343, 2.868303759180645,
                2.5217873572628133, 24.96879022459122)),
            "commissions": (2624.3453232460984, 1757.25, (
                1757.25, 1.8618748551078077, 1.8792943955606651, 1.8306616358948387,
                1.5893791361274459)),
            "net_cf": (3820.3569224675175, 1923.2312642992808, (
                -1923.2312642992808, 5.1348131509806185, 9.078922715988153,
                13.165630228421854, -6.879347970798149)),
            "liability_cf": (-3820.3569224675175, 1923.2312642992808, (
                1923.2312642992808, -5.1348131509806185, -9.078922715988153,
                -13.165630228421854, 6.879347970798149)),
        },
        "result_fund": {
            "unit_price": (126198.88837519303, 567.0710142996442, (
                100.37148195588313, 154.3154331653965, 238.1325291302396, 367.4752438350431,
                567.0710142996442)),
            "units_pp": (115566.22433403916, 452.13620729392875, (
                0.0, 133.09086119697227, 259.40153517471225, 364.8059024034483,
                452.13620729392875)),
            "av_pp": (38882992.20450578, 255444.40778951178, (
                0.0, 20461.961401539946, 61543.32129774872, 133560.98298627595,
                255444.40778951178)),
            "av_pp_bef_charge": (39150958.42571702, 256837.75129889575, (
                115.17627554437588, 20726.55920199766, 62025.38651310001,
                134397.74397808666, 256837.75129889575)),
            "av_pp_aft_charge": (39139766.68611058, 256770.54186107102, (
                112.14748147548978, 20718.37756219716, 62006.88016647174,
                134361.14454209214, 256770.54186107102)),
            "av_pp_aft_wd": (39139766.68611058, 256770.54186107102, (
                112.14748147548978, 20718.37756219716, 62006.88016647174,
                134361.14454209214, 256770.54186107102)),
            "av_pp_bef_decr": (39139762.74636685, 256770.54186107102, (
                112.14641126462512, 20718.37756219716, 62006.88016647174,
                134361.14454209214, 256770.54186107102)),
            "cum_prem_pp": (24773788.10374509, 130021.61895140244, (
                150.0, 20047.834827924147, 46788.51863239549, 82454.38483826705,
                130021.61895140244)),
            "db_floor_pp": (24773788.10374509, 130021.61895140244, (
                150.0, 20047.834827924147, 46788.51863239549, 82454.38483826705,
                130021.61895140244)),
            "nar_pp": (93592.58533924248, 1524.0252908134025, (
                37.85251852451022, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.10215182790375, 0.0007931546485625, (
                2.12048809375e-05, 5e-05, 0.000129687123, 0.0003363749974375,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13620243720500003, 0.0010575395314166667, (
                2.8273174583333333e-05, 6.666666666666667e-05, 0.00017291616399999998,
                0.00044849999658333337, 0.0010575395314166667)),
            "lapse_rate_mth": (1.3671640658454176, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    11: {"rows": 384, "months": (0, 95, 191, 287, 383),
        "result_cf": {
            "pols_if": (211.1936618746774, 1.0, (
                1.0, 0.6677731835285199, 0.5278032493474785, 0.4031009430657821,
                0.28502093036463916)),
            "premiums": (63358.09856240322, 300.0, (
                300.0, 200.33195505855596, 158.34097480424353, 120.93028291973462,
                85.50627910939174)),
            "prem_to_av": (62724.517576779195, 297.0, (
                297.0, 198.3286355079704, 156.75756505620112, 119.72098009053728,
                84.65121631829783)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (633.5809856240322, 3.0, (
                3.0, 2.0033195505855597, 1.5834097480424354, 1.2093028291973462,
                0.8550627910939175)),
            "charge_admin_fund": (2673.2179918106863, 12.146780190376461, (
                0.04969574838424065, 3.807849480444803, 7.335788910677286,
                10.351952499077035, 12.146780190376461)),
            "charge_policy_fee": (422.3873237493548, 2.0, (
                2.0, 1.3355463670570398, 1.055606498694957, 0.8062018861315642,
                0.5700418607292783)),
            "charge_risk": (0.002464021053893164, 0.0004749590040437424, (
                0.0002135099418265203, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5744.780464845208, 57.7955646318591, (
                0.012396685396025127, 1.8393597255030298, 7.596091400052947,
                22.977982113131173, 57.7955646318591)),
            "claims_lapse": (44251.77376278306, 441.3438077414204, (
                1.522909587394735, 57.90079965776599, 111.53896000019103,
                157.36968023421898, 0.0)),
            "claims_maturity": (72810.16875557581, 72810.16875557581, (
                0.0, 0.0, 0.0, 0.0, 72810.16875557581)),
            "av_releases": (122806.7211351883, 72867.96432020767, (
                1.5351461403343902, 59.74015938326902, 119.13505140024397,
                180.34766234735017, 72867.96432020767)),
            "death_strain": (0.0018480157904198727, 0.00035621925303280674, (
                0.00016013245636989018, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1378.6951902590872, 204.26333836264095, (
                204.26333836264095, 3.2171515490601688, 2.9740189284072764,
                2.6626220339469366, 30.658387744010852)),
            "commissions": (3830.3714784360477, 2884.5, (
                2884.5, 3.0049793258783395, 2.375114622063653, 1.8139542437960194,
                1.282594186640876)),
            "net_cf": (-1479.8797515057995, 3083.7135892367714, (
                -3083.7135892367714, 0.9245845231488943, 4.625671606943747,
                7.890880936662989, -18.36909708845207)),
            "liability_cf": (1479.8797515057995, 3083.7135892367714, (
                3083.7135892367714, -0.9245845231488943, -4.625671606943747,
                -7.890880936662989, 18.36909708845207)),
        },
        "result_fund": {
            "unit_price": (90173.34754450113, 455.18706644538304, (
                100.39545128129423, 146.0654423955584, 213.351134622102, 311.63227864171665,
                455.18706644538304)),
            "units_pp": (135973.19161040417, 561.0984005602218, (
                0.0, 232.1951240571949, 389.47127266719804, 493.4873673539343,
                561.0984005602218)),
            "av_pp": (37480687.219828986, 254398.71197211405, (
                0.0, 33782.091802624265, 82766.83541512497, 153180.83718605892,
                254398.71197211405)),
            "av_pp_bef_charge": (37743404.08195498, 255702.90942850924, (
                298.1744903054439, 34213.858007811185, 83392.3124165662, 154084.76725971387,
                255702.90942850924)),
            "av_pp_aft_charge": (37736345.51460798, 255658.29227693783, (
                296.12479455705966, 34206.155698143215, 83376.41369783011,
                154057.08646517058, 255658.29227693783)),
            "av_pp_aft_wd": (37736345.51460798, 255658.29227693783, (
                296.12479455705966, 34206.155698143215, 83376.41369783011,
                154057.08646517058, 255658.29227693783)),
            "av_pp_bef_decr": (37736345.51210593, 255658.29227693783, (
                296.12458104711783, 34206.155698143215, 83376.41369783011,
                154057.08646517058, 255658.29227693783)),
            "cum_prem_pp": (22176000.0, 115200.0, (
                300.0, 28800.0, 57600.0, 86400.0, 115200.0)),
            "db_floor_pp": (22176000.0, 115200.0, (
                300.0, 28800.0, 57600.0, 86400.0, 115200.0)),
            "nar_pp": (45.41235409065041, 8.755977367715786, (
                3.8752054429403415, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.099737735928, 0.0007931546485625, (
                4.1322314062499994e-05, 8.05255e-05, 0.00017261356075, 0.0003700124971875,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.132983647904, 0.0010575395314166667, (
                5.509641875e-05, 0.00010736733333333334, 0.00023015141433333332,
                0.00049334999625, 0.0010575395314166667)),
            "lapse_rate_mth": (1.1542199822831358, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    12: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (104.73927164199844, 1.0, (
                1.0, 0.8259862139709694, 0.6958690669659274, 0.6228870805663065,
                0.5649839809798182)),
            "premiums": (11280.170046444953, 500.0, (
                500.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (10546.958993426031, 467.5, (
                467.5, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (282.0042511611238, 12.5, (
                12.5, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (451.20680185779815, 20.0, (
                20.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (297.4137426824676, 2.390318205479104, (
                0.11466784196434616, 2.3238815359275256, 2.1930025510594233,
                2.19956032939279, 2.2355513113555507)),
            "charge_policy_fee": (314.2178149259953, 3.0, (
                3.0, 2.4779586419129083, 2.087607200897782, 1.8686612416989195,
                1.6949519429394546)),
            "charge_risk": (80.94015764758187, 0.9452578882505683, (
                0.01688571722540368, 0.41668898183909125, 0.5233926829027065,
                0.6987367163964122, 0.9452578882505683)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (667.7111215058097, 7.797627842379028, (
                0.13930247295000245, 3.437543936417304, 4.317755303128639,
                5.764161526893434, 7.797627842379028)),
            "claims_lapse": (3987.644551567175, 49.13081084890718, (
                2.3421958085312458, 47.76409921822566, 22.21534332892606,
                22.278601054280095, 0.0)),
            "claims_maturity": (8930.240799853465, 8930.240799853465, (
                0.0, 0.0, 0.0, 0.0, 8930.240799853465)),
            "av_releases": (13524.891354690762, 8937.329484279657, (
                2.4688339935621952, 50.88912641826364, 26.14055411987767, 27.51871004387622,
                8937.329484279657)),
            "death_strain": (60.705118235686406, 0.7089434161879263, (
                0.01266428791905276, 0.3125167363793184, 0.3925445121770298,
                0.5240525372973092, 0.7089434161879263)),
            "expenses": (750.2973486112301, 204.29877853462907, (
                204.29877853462907, 3.754399135859533, 3.2643740522080296,
                3.107304183027389, 59.38222340661915)),
            "commissions": (469.2025506966743, 307.5, (
                307.5, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (145.577750731376, 476.17988926335835, (
                -476.17988926335835, 1.1516132874406741, 1.147083870474853,
                1.1356015671634232, -55.215405680261505)),
            "liability_cf": (-145.577750731376, 476.17988926335835, (
                476.17988926335835, -1.1516132874406741, -1.147083870474853,
                -1.1356015671634232, 55.215405680261505)),
        },
        "result_fund": {
            "unit_price": (14633.924524863878, 129.77905057748458, (
                98.11152253633897, 86.95373838749977, 99.37116233503214, 113.56185584350746,
                129.77905057748458)),
            "units_pp": (16571.553150785156, 130.23266965039855, (
                0.0, 129.42343421834056, 126.85606244201257, 124.38100603748153,
                121.95620641104593)),
            "av_pp": (1696928.4248531556, 15768.782498413218, (
                0.0, 11212.200139856302, 12559.179289241662, 14072.660482892268,
                15768.782498413218)),
            "av_pp_bef_charge": (1713729.2274989625, 15827.360680057278, (
                458.67136785738467, 11253.851440233371, 12605.834374108204,
                14124.937877298908, 15827.360680057278)),
            "av_pp_aft_charge": (1712868.7951920878, 15820.403839887264, (
                455.55670001542035, 11248.037977373313, 12599.682915514677,
                14118.406642829583, 15820.403839887264)),
            "av_pp_aft_wd": (1712868.7951920878, 15820.403839887264, (
                455.55670001542035, 11248.037977373313, 12599.682915514677,
                14118.406642829583, 15820.403839887264)),
            "av_pp_bef_decr": (1712747.1556227966, 15818.730769640897, (
                455.5398142981949, 11247.53350287387, 12598.930773038815,
                14117.284871744267, 15818.730769640897)),
            "cum_prem_pp": (1590000.0, 12000.0, (
                500.0, 12000.0, 12000.0, 12000.0, 12000.0)),
            "db_floor_pp": (1884155.6747112966, 17402.44422387599, (
                501.1123700169624, 12372.841775110644, 13859.651207066147,
                15530.247307112542, 17402.44422387599)),
            "nar_pp": (171286.87951920892, 1582.0403839887276, (
                45.55567000154207, 1124.8037977373315, 1259.9682915514695,
                1411.8406642829596, 1582.0403839887276)),
            "mort_rate_mth": (0.07133690973224999, 0.0007931546485625, (
                0.0002779958656875, 0.0003363749974375, 0.000447715121625,
                0.000595908826875, 0.0007931546485625)),
            "mort_rate_tariff_mth": (0.095115879643, 0.0010575395314166667, (
                0.00037066115425, 0.00044849999658333337, 0.0005969534955, 0.0007945451025,
                0.0010575395314166667)),
            "lapse_rate_mth": (0.49937296545258825, 0.005143012831822946, (
                0.005143012831822946, 0.005143012831822946, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    13: {"rows": 336, "months": (0, 83, 167, 251, 335),
        "result_cf": {
            "pols_if": (192.079041238169, 1.0, (
                1.0, 0.6860652570786384, 0.555872979540422, 0.4153926933110174,
                0.31252842937595016)),
            "premiums": (48019.76030954225, 250.0, (
                250.0, 171.5163142696596, 138.96824488510552, 103.84817332775435,
                78.13210734398754)),
            "prem_to_av": (46336.841184125966, 231.0, (
                231.0, 168.0859879842664, 136.1888799874034, 101.77120986119927,
                76.56946519710779)),
            "charge_acq": (722.523919225442, 14.0, (
                14.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (960.3952061908451, 5.0, (
                5.0, 3.430326285393192, 2.77936489770211, 2.076963466555087,
                1.562642146879751)),
            "charge_admin_fund": (802.2291452068985, 4.131085752048155, (
                0.0193215102765075, 1.3193460771414758, 2.5659140351091976,
                3.434207780588529, 4.131085752048155)),
            "charge_policy_fee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_risk": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4961.16726028637, 52.32933222880294, (
                0.01866893543497509, 2.2583607879939467, 8.559048608145181,
                22.3233184398764, 52.32933222880294)),
            "claims_lapse": (26686.15805019613, 269.2191536897714, (
                1.192253918037543, 40.12620766751127, 78.02839949400432, 266.7015003428271,
                0.0)),
            "claims_maturity": (49516.568606597, 49516.568606597, (
                0.0, 0.0, 0.0, 0.0, 49516.568606597)),
            "av_releases": (81163.89391707949, 49568.8979388258, (
                1.2109228534725183, 42.38456845550522, 86.58744810214951,
                289.02481878270345, 49568.8979388258)),
            "death_strain": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1248.3635767958688, 204.26920875940715, (
                204.26920875940715, 3.2487243426031256, 3.022631085712735,
                2.6824151892836565, 33.44222911521638)),
            "commissions": (2820.2964046431334, 2103.75, (
                2103.75, 2.572744714044894, 2.084523673276583, 1.5577225999163153,
                1.171981610159813)),
            "net_cf": (-1583.511710815817, 2288.9998872491306, (
                -2288.9998872491306, -1.071796694113352, 0.2381241738219897,
                1.2710334579436449, -28.920482826448286)),
            "liability_cf": (1583.511710815817, 2288.9998872491306, (
                2288.9998872491306, 1.071796694113352, -0.2381241738219897,
                -1.2710334579436449, 28.920482826448286)),
        },
        "result_fund": {
            "unit_price": (66898.10390541716, 347.59461551618733, (
                100.37148195588313, 136.542628857755, 186.4388949538661, 254.56856838335707,
                347.59461551618733)),
            "units_pp": (91769.2361299908, 455.6265990581759, (
                0.0, 167.2066442917418, 295.78690668891784, 388.7463727290119,
                455.6265990581759)),
            "av_pp": (21158479.291025717, 157787.20153617486, (
                0.0, 22746.336239324366, 54942.08409630026, 98596.33995774329,
                157787.20153617486)),
            "av_pp_bef_charge": (21318861.907228794, 158619.2626493666, (
                231.85812331809004, 23076.744904869876, 55392.09415569607,
                99208.51770063941, 158619.2626493666)),
            "av_pp_aft_charge": (21317085.335403193, 158606.04437747915, (
                231.83880180781352, 23074.82184279447, 55387.47814784976, 99200.25032416436,
                158606.04437747915)),
            "av_pp_aft_wd": (21317085.335403193, 158606.04437747915, (
                231.83880180781352, 23074.82184279447, 55387.47814784976, 99200.25032416436,
                158606.04437747915)),
            "av_pp_bef_decr": (21317085.335403193, 158606.04437747915, (
                231.83880180781352, 23074.82184279447, 55387.47814784976, 99200.25032416436,
                158606.04437747915)),
            "cum_prem_pp": (14154000.0, 84000.0, (
                250.0, 21000.0, 42000.0, 63000.0, 84000.0)),
            "db_floor_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "nar_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.12968786652000003, 0.00105568883725, (
                8.05255e-05, 0.0001426558353125, 0.0002779958656875, 0.0005417352971875,
                0.00105568883725)),
            "mort_rate_tariff_mth": (0.17291715536, 0.0014075851163333332, (
                0.00010736733333333334, 0.00019020778041666666, 0.00037066115425,
                0.0007223137295833333, 0.0014075851163333332)),
            "lapse_rate_mth": (1.0325376488189748, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.006475736578073321, 0.0)),
        },
    },
    14: {"rows": 348, "months": (0, 86, 173, 260, 347),
        "result_cf": {
            "pols_if": (191.26827418545355, 0.9394361550741531, (
                0.9394361550741531, 0.6617235981728761, 0.5345892870028567,
                0.41766326017999716, 0.3032393347485326)),
            "premiums": (38253.654837090704, 187.88723101483063, (
                187.88723101483063, 132.34471963457523, 106.91785740057134,
                83.53265203599943, 60.64786694970652)),
            "prem_to_av": (35523.65527163351, 152.1886571220128, (
                152.1886571220128, 127.05093084919221, 102.64114310454849,
                80.19134595455945, 58.22195227171826)),
            "charge_acq": (1199.8533719735653, 28.183084652224593, (
                28.183084652224593, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (1530.1461934836284, 7.515489240593225, (
                7.515489240593225, 5.293788785383009, 4.2767142960228535,
                3.3413060814399773, 2.4259146779882608)),
            "charge_admin_fund": (2030.132640381902, 9.835212882914545, (
                0.4982030445606221, 3.3183082262134853, 6.190694782107432, 8.54137854188601,
                9.835212882914545)),
            "charge_policy_fee": (573.8048225563606, 2.8183084652224593, (
                2.8183084652224593, 1.9851707945186283, 1.6037678610085702,
                1.2529897805399914, 0.9097180042455978)),
            "charge_risk": (5.657666835851688, 0.10658795756589302, (
                0.03322281134040682, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3047.0513457541456, 31.1948568788602, (
                0.13433754292098019, 1.4220492524542898, 5.1703857196767595,
                13.901847494828543, 31.1948568788602)),
            "claims_lapse": (22460.246410807904, 237.75505586273312, (
                10.231268126819153, 33.631241135455234, 62.74198238339914,
                86.55116827238953, 0.0)),
            "claims_maturity": (39298.91174389215, 39298.91174389215, (
                0.0, 0.0, 0.0, 0.0, 39298.91174389215)),
            "av_releases": (64801.96625032731, 39330.10660077101, (
                10.340688561234828, 35.05329038790953, 67.9123681030759, 100.45301576721808,
                39330.10660077101)),
            "death_strain": (4.243250126888766, 0.07994096817441976, (
                0.024917108505305118, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1050.1363081236836, 32.48643142963549, (
                4.007058291873663, 3.1450056053389446, 2.929388437116907,
                2.6442205588273384, 32.48643142963549)),
            "commissions": (573.8048225563606, 2.8183084652224593, (
                2.8183084652224593, 1.9851707945186283, 1.6037678610085702,
                1.2529897805399914, 0.9097180042455978)),
            "net_cf": (3711.4103144243745, 32.198024348339885, (
                32.198024348339885, 5.467091406257548, 7.538020641013377, 9.238464064498649,
                -20.22530386873268)),
            "liability_cf": (-3711.4103144243745, 32.198024348339885, (
                -32.198024348339885, -5.467091406257548, -7.538020641013377,
                -9.238464064498649, 20.22530386873268)),
        },
        "result_fund": {
            "unit_price": (74409.63763483093, 379.94533328093206, (
                104.93838438487569, 144.35216655720785, 199.30701090157717,
                275.183154793723, 379.94533328093206)),
            "units_pp": (74273.55589592575, 340.95064061511675, (
                18.665082253384032, 137.62081274075354, 231.44401783839868,
                296.5619963283283, 340.95064061511675)),
            "av_pp": (18244609.618907437, 129063.1584355768, (
                1951.4343495912983, 19792.33751995744, 45957.690857546215,
                81306.82555571305, 129063.1584355768)),
            "av_pp_bef_charge": (18378003.911606472, 129735.31802621314, (
                2121.285376849466, 20058.57572784686, 46321.12863177784, 81801.57898690918,
                129735.31802621314)),
            "av_pp_aft_charge": (18372365.410628572, 129699.88419670658, (
                2117.7550555052535, 20050.561083914898, 46306.5483496199, 81778.12859216245,
                129699.88419670658)),
            "av_pp_aft_wd": (18372365.410628572, 129699.88419670658, (
                2117.7550555052535, 20050.561083914898, 46306.5483496199, 81778.12859216245,
                129699.88419670658)),
            "av_pp_bef_decr": (18372358.068754554, 129699.88419670658, (
                2117.7196908759906, 20050.561083914898, 46306.5483496199, 81778.12859216245,
                129699.88419670658)),
            "cum_prem_pp": (12980400.0, 72000.0, (
                2600.0, 19800.0, 37200.0, 54600.0, 72000.0)),
            "db_floor_pp": (12980400.0, 72000.0, (
                2600.0, 19800.0, 37200.0, 54600.0, 72000.0)),
            "nar_pp": (76288.27040015689, 1383.9516545527658, (
                482.2449444947465, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.098096413614, 0.0007931546485625, (
                5.5e-05, 0.00010717944050000001, 0.0002088624085, 0.0004070137469375,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13079521815200001, 0.0010575395314166667, (
                7.333333333333333e-05, 0.00014290592066666666, 0.0002784832113333333,
                0.0005426849959166666, 0.0010575395314166667)),
            "lapse_rate_mth": (1.03166266156918, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    15: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (84.71157733116519, 0.7246806150655966, (
                0.7246806150655966, 0.6560154913234122, 0.5956302218115471,
                0.5141076331991636, 0.45723911511994547)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (1541.3148297565072, 11.094982157661088, (
                10.424937518239469, 10.632946104333138, 10.916843895753537,
                10.656982009020421, 10.721443570226782)),
            "charge_policy_fee": (254.1347319934956, 2.17404184519679, (
                2.17404184519679, 1.9680464739702366, 1.7868906654346413, 1.542322899597491,
                1.3717173453598364)),
            "charge_risk": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3057.9683116471906, 34.00545948130758, (
                11.588855656309399, 14.302390215546307, 19.544856716129583,
                25.39508891461657, 34.00545948130758)),
            "claims_lapse": (16670.383738389373, 287.15398404981386, (
                105.64957628214967, 107.75193974790068, 73.40050390699567,
                107.9685662626493, 0.0)),
            "claims_maturity": (42839.675660510235, 42839.675660510235, (
                0.0, 0.0, 0.0, 0.0, 42839.675660510235)),
            "av_releases": (62568.02771054679, 42873.68111999154, (
                117.23843193845907, 122.05432996344699, 92.94536062312527,
                133.36365517726585, 42873.68111999154)),
            "death_strain": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (441.75250475064456, 48.05777897845806, (
                3.020770686618595, 2.8963076846614553, 2.768756642770326,
                2.5646523246455724, 48.05777897845806)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (1353.6970569993582, 35.96461806287144, (
                9.578208676817663, 9.70468489364192, 9.934977918417852, 9.63465258397234,
                -35.96461806287144)),
            "liability_cf": (-1353.6970569993582, 35.96461806287144, (
                -9.578208676817663, -9.70468489364192, -9.934977918417852,
                -9.63465258397234, 35.96461806287144)),
        },
        "result_fund": {
            "unit_price": (23816.535399767377, 213.06329134996662, (
                125.38065150529002, 142.75531847078267, 163.14148406974837,
                186.4388949538661, 213.06329134996662)),
            "units_pp": (64714.21888050186, 458.9403955185772, (
                458.9403955185772, 454.1582540274092, 449.3822945661564, 444.7373988752779,
                440.21136259736664)),
            "av_pp": (10643856.076686963, 93445.74771335335, (
                57329.27786949144, 64593.55279651452, 73041.55824103029, 82609.46991637356,
                93445.74771335335)),
            "av_pp_bef_charge": (10683396.081422025, 93792.88180464852, (
                57542.24579221469, 64833.50618981742, 73312.89445019158, 82916.34919096359,
                93792.88180464852)),
            "av_pp_aft_charge": (10680293.232401669, 93766.43358419737, (
                57524.86023076664, 64814.297813269965, 73291.56622657903, 82892.62010366585,
                93766.43358419737)),
            "av_pp_aft_wd": (10680293.232401669, 93766.43358419737, (
                57524.86023076664, 64814.297813269965, 73291.56622657903, 82892.62010366585,
                93766.43358419737)),
            "av_pp_bef_decr": (10680293.232401669, 93766.43358419737, (
                57524.86023076664, 64814.297813269965, 73291.56622657903, 82892.62010366585,
                93766.43358419737)),
            "cum_prem_pp": (7200000.0, 50000.0, (
                50000.0, 50000.0, 50000.0, 50000.0, 50000.0)),
            "db_floor_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "nar_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.07133690973224999, 0.0007931546485625, (
                0.0002779958656875, 0.0003363749974375, 0.000447715121625,
                0.000595908826875, 0.0007931546485625)),
            "mort_rate_tariff_mth": (0.095115879643, 0.0010575395314166667, (
                0.00037066115425, 0.00044849999658333337, 0.0005969534955, 0.0007945451025,
                0.0010575395314166667)),
            "lapse_rate_mth": (0.38933046188315523, 0.006475736578073321, (
                0.002535048613836688, 0.002535048613836688, 0.001682142552739574,
                0.002535048613836688, 0.0)),
        },
    },
    16: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.3895755553696, 0.3895755553696, (
                0.3895755553696,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "prem_to_av": (0.0, 0.0, (
                0.0,)),
            "charge_acq": (0.0, 0.0, (
                0.0,)),
            "charge_admin_prem": (0.0, 0.0, (
                0.0,)),
            "charge_admin_fund": (7.665680610088795, 7.665680610088795, (
                7.665680610088795,)),
            "charge_policy_fee": (1.1687266661088, 1.1687266661088, (
                1.1687266661088,)),
            "charge_risk": (3.241769838660135, 3.241769838660135, (
                3.241769838660135,)),
            "stornoabzug": (0.0, 0.0, (
                0.0,)),
            "withdrawals": (0.0, 0.0, (
                0.0,)),
            "claims_death": (26.742029944128983, 26.742029944128983, (
                26.742029944128983,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (30626.335560675187, 30626.335560675187, (
                30626.335560675187,)),
            "av_releases": (30650.646263240316, 30650.646263240316, (
                30650.646263240316,)),
            "death_strain": (2.4313273789951007, 2.4313273789951007, (
                2.4313273789951007,)),
            "expenses": (40.53130744157378, 40.53130744157378, (
                40.53130744157378,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-30.886457705711152, 30.886457705711152, (
                -30.886457705711152,)),
            "liability_cf": (30.886457705711152, 30.886457705711152, (
                30.886457705711152,)),
        },
        "result_fund": {
            "unit_price": (266.1514382447996, 266.1514382447996, (
                266.1514382447996,)),
            "units_pp": (295.7264677356959, 295.7264677356959, (
                295.7264677356959,)),
            "av_pp": (78416.72074693965, 78416.72074693965, (
                78416.72074693965,)),
            "av_pp_bef_charge": (78708.02471490978, 78708.02471490978, (
                78708.02471490978,)),
            "av_pp_aft_charge": (78685.34770873106, 78685.34770873106, (
                78685.34770873106,)),
            "av_pp_aft_wd": (78685.34770873106, 78685.34770873106, (
                78685.34770873106,)),
            "av_pp_bef_decr": (78677.02642215653, 78677.02642215653, (
                78677.02642215653,)),
            "cum_prem_pp": (52800.0, 52800.0, (
                52800.0,)),
            "db_floor_pp": (86553.88247960417, 86553.88247960417, (
                86553.88247960417,)),
            "nar_pp": (7868.534770873113, 7868.534770873113, (
                7868.534770873113,)),
            "mort_rate_mth": (0.0007931546485625, 0.0007931546485625, (
                0.0007931546485625,)),
            "mort_rate_tariff_mth": (0.0010575395314166667, 0.0010575395314166667, (
                0.0010575395314166667,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
        },
    },
    17: {"rows": 464, "months": (0, 115, 231, 347, 463),
        "result_cf": {
            "pols_if": (209.8471604993877, 0.813044876305617, (
                0.813044876305617, 0.585881514305947, 0.43214356116756486,
                0.31400600854280825, 0.2095418767241214)),
            "premiums": (51655.37767969795, 2340.1696017578315, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (45998.40429535901, 1979.2294040098661, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (491.43561636914467, 491.43561636914467, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (5165.537767969795, 234.01696017578317, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (15667.249509166546, 49.297039144247314, (
                7.002658068490496, 22.812462389094822, 36.61417738766095, 46.17972281058797,
                48.061108342114395)),
            "charge_policy_fee": (1049.2358024969385, 4.065224381528084, (
                4.065224381528084, 2.929407571529735, 2.1607178058378245,
                1.5700300427140412, 1.047709383620607)),
            "charge_risk": (9.488414543167927, 0.11044618437868818, (
                0.07817386683743796, 0.004177235919849305, 0.0, 0.0, 0.0)),
            "stornoabzug": (836.1438455506734, 6.374680996308341, (
                0.7191334703860851, 1.1552509080947042, 1.8541679748819175,
                2.3381491275182142, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4460.775627213561, 38.35268372116828, (
                0.20688457991932152, 1.142468744034801, 4.743358721815132,
                15.51764231908232, 38.08094060954941)),
            "claims_lapse": (40971.048431982985, 312.3593688191087, (
                35.23754004891818, 56.6072944966405, 90.85423076921396, 114.56930724839248,
                0.0)),
            "claims_maturity": (47973.9185837791, 47973.9185837791, (
                0.0, 0.0, 0.0, 0.0, 47973.9185837791)),
            "av_releases": (94234.77017761895, 48011.99952438865, (
                36.104927699095505, 58.901881221830116, 97.451757465911, 132.425098694993,
                48011.99952438865)),
            "death_strain": (7.116310907375945, 0.08283463828401615, (
                0.058630400128078464, 0.003132926939886979, 0.0, 0.0, 0.0)),
            "expenses": (1218.1454662963815, 22.762007006624497, (
                3.4638361613659603, 2.911923193580661, 2.5938786190127403,
                2.2824570303814986, 22.762007006624497)),
            "commissions": (774.8306651954692, 35.102544026367475, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (21218.998513697043, 700.2330829833702, (
                8.342723225748065, 23.986241984118557, 38.035184549367955,
                47.805444950438726, 26.346810719110504)),
            "liability_cf": (-21218.998513697043, 700.2330829833702, (
                -8.342723225748065, -23.986241984118557, -38.035184549367955,
                -47.805444950438726, -26.346810719110504)),
        },
        "result_fund": {
            "unit_price": (143759.3307695897, 648.0515600875201, (
                116.41898099070251, 178.3251027774905, 274.16468246894664,
                421.5125741836183, 648.0515600875201)),
            "units_pp": (128619.45845842888, 357.57850938983404, (
                73.98175166312102, 218.34833640810402, 309.0364639911171, 348.9014936832637,
                353.92675329625956)),
            "av_pp": (44496588.24713574, 228513.89673728746, (
                8581.003261776517, 38792.88097826774, 84413.30382935982, 146522.06371086848,
                228513.89673728746)),
            "av_pp_bef_charge": (44764233.84360787, 229362.78463035185, (
                8612.880140527759, 38936.989531269224, 84726.88402145068,
                147066.36673894193, 229362.78463035185)),
            "av_pp_aft_charge": (44717149.60976427, 229128.4218457215, (
                8599.26726038723, 38893.052541737954, 84637.15713742923, 146914.300372203,
                229128.4218457215)),
            "av_pp_aft_wd": (44717149.60976427, 229128.4218457215, (
                8599.26726038723, 38893.052541737954, 84637.15713742923, 146914.300372203,
                229128.4218457215)),
            "av_pp_bef_decr": (44717135.66571969, 229128.4218457215, (
                8599.171110876772, 38893.045411907406, 84637.15713742923, 146914.300372203,
                229128.4218457215)),
            "cum_prem_pp": (32244000.0, 126000.0, (
                12000.0, 39000.0, 69000.0, 99000.0, 126000.0)),
            "db_floor_pp": (32244000.0, 126000.0, (
                12000.0, 39000.0, 69000.0, 99000.0, 126000.0)),
            "nar_pp": (336915.1593662716, 4177.978900296928, (
                3400.7327396127694, 106.94745826204598, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.10206700838, 0.0007931546485625, (
                2.12048809375e-05, 5e-05, 0.000129687123, 0.0003363749974375,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13608934450666668, 0.0010575395314166667, (
                2.8273174583333333e-05, 6.666666666666667e-05, 0.00017291616399999998,
                0.00044849999658333337, 0.0010575395314166667)),
            "lapse_rate_mth": (1.2527053026706205, 0.006475736578073321, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    18: {"rows": 174, "months": (0, 43, 86, 129, 173),
        "result_cf": {
            "pols_if": (79.26890799552878, 0.5852945883321368, (
                0.5852945883321368, 0.5191972501610514, 0.4585361752761434,
                0.38382512669354146, 0.33291461808000644)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (443.872315693946, 3.566904210356632, (
                3.566904210356632, 3.034075714511351, 2.554680467605787, 2.0203065657466444,
                1.6278349134416819)),
            "charge_policy_fee": (237.80672398658632, 1.7558837649964103, (
                1.7558837649964103, 1.5575917504831542, 1.37560852582843,
                1.1514753800806243, 0.9987438542400193)),
            "charge_risk": (809.3470532542962, 7.3207103414231876, (
                2.5479792124048037, 3.521205608944377, 4.410213968637327, 5.780276359592709,
                7.1995933927835205)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1337.4592027892286, 10.950577258804794, (
                4.889309318967533, 6.349649548136553, 7.463426054509163, 9.145546721219404,
                10.556400685215412)),
            "claims_lapse": (4887.712027442993, 58.62390652372176, (
                36.14159932072835, 30.736149360013055, 25.873278064558125,
                20.451413088727946, 0.0)),
            "claims_maturity": (6496.3567759656335, 6496.3567759656335, (
                0.0, 0.0, 0.0, 0.0, 6496.3567759656335)),
            "av_releases": (12114.517716257133, 6501.513481606261, (
                39.11992423039228, 34.44489470144133, 30.02904364258929, 25.261752540252818,
                6501.513481606261)),
            "death_strain": (607.0102899407223, 5.490532756067391, (
                1.9109844093036032, 2.640904206708283, 3.307660476477996, 4.335207269694532,
                5.399695044587641)),
            "expenses": (411.24100898993737, 35.07631745544466, (
                2.433687275698199, 2.319115806374142, 2.1999122624530445, 1.982456481779922,
                35.07631745544466)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (472.77479400416894, 30.64984033956708, (
                3.5260955027560446, 3.1528530608564567, 2.8329302231405027,
                2.6343945539455245, -30.64984033956708)),
            "liability_cf": (-472.77479400416894, 30.64984033956708, (
                -3.5260955027560446, -3.1528530608564567, -2.8329302231405027,
                -2.6343945539455245, 30.64984033956708)),
        },
        "result_fund": {
            "unit_price": (15916.955109986244, 94.48276115557223, (
                94.48276115557223, 92.96806115824661, 91.47764406770563, 90.01112059262897,
                88.53482594275025)),
            "units_pp": (42140.08180282632, 258.00276042714125, (
                258.00276042714125, 251.4318252439248, 243.6172315122383,
                233.90941142464374, 220.91405488929948)),
            "av_pp": (3859440.31949355, 24385.976847666767, (
                24385.976847666767, 23383.91641322805, 22293.907901180413,
                21062.362963016138, 19565.939802039364)),
            "av_pp_bef_charge": (3857990.03572763, 24376.81319091591, (
                24376.81319091591, 23375.129306406776, 22285.530393036373,
                21054.44823949447, 19558.587397931304)),
            "av_pp_aft_charge": (3856503.5382186985, 24367.71898761818, (
                24367.71898761818, 23366.285524080173, 22276.959010438113, 21046.1846274346,
                19550.69775108182)),
            "av_pp_aft_wd": (3856503.5382186985, 24367.71898761818, (
                24367.71898761818, 23366.285524080173, 22276.959010438113, 21046.1846274346,
                19550.69775108182)),
            "av_pp_bef_decr": (3854583.414451447, 24363.365659801388, (
                24363.365659801388, 23359.503505092493, 22267.34098201106,
                21031.124966256637, 19529.071805563704)),
            "cum_prem_pp": (5220000.0, 30000.0, (
                30000.0, 30000.0, 30000.0, 30000.0, 30000.0)),
            "db_floor_pp": (6960000.0, 40000.0, (
                40000.0, 40000.0, 40000.0, 40000.0, 40000.0)),
            "nar_pp": (3103496.4617813015, 20449.30224891818, (
                15632.28101238182, 16633.714475919827, 17723.040989561887, 18953.8153725654,
                20449.30224891818)),
            "mort_rate_mth": (0.07837975014599999, 0.0007931546485625, (
                0.0002088624085, 0.00030579545225, 0.0004070137469375, 0.000595908826875,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.10450633352800004, 0.0010575395314166667, (
                0.0002784832113333333, 0.0004077272696666667, 0.0005426849959166666,
                0.0007945451025, 0.0010575395314166667)),
            "lapse_rate_mth": (0.4858516657645866, 0.006475736578073321, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    19: {"rows": 40, "months": (0, 9, 19, 29, 39),
        "result_cf": {
            "pols_if": (17.716607513010462, 0.47121126641063, (
                0.47121126641063, 0.45796795639154125, 0.4434843939587035,
                0.42923076267436605, 0.4151655332962891)),
            "premiums": (7086.643005204186, 188.484506564252, (
                188.484506564252, 183.1871825566165, 177.3937575834814, 171.69230506974642,
                166.06621331851562)),
            "prem_to_av": (6803.177284996018, 180.9451263016819, (
                180.9451263016819, 175.85969525435183, 170.29800728014214,
                164.82461286695656, 159.423564785775)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (283.4657202081674, 7.53938026257008, (
                7.53938026257008, 7.32748730226466, 7.095750303339256, 6.867692202789857,
                6.642648532740625)),
            "charge_admin_fund": (516.086466994625, 13.184750571389662, (
                12.408248478987035, 12.702108602321157, 12.949179609441998,
                13.110633563681581, 13.184750571389662)),
            "charge_policy_fee": (53.14982253903139, 1.41363379923189, (
                1.41363379923189, 1.3739038691746237, 1.3304531818761105, 1.287692288023098,
                1.2454965998888672)),
            "charge_risk": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1468.6524327315046, 41.81873940571535, (
                29.568502597093058, 33.29568717652454, 37.337710959075636,
                41.58361972745353, 41.81873940571535)),
            "claims_lapse": (5094.497643394176, 133.51392904377852, (
                125.7120556921571, 128.68176165894147, 131.1763468012286,
                132.80245681498664, 0.0)),
            "claims_maturity": (52682.75329898165, 52682.75329898165, (
                0.0, 0.0, 0.0, 0.0, 52682.75329898165)),
            "av_releases": (59245.90337510732, 52724.57203838736, (
                155.28055828925017, 161.97744883546602, 168.51405776030424,
                174.38607654244015, 52724.57203838736)),
            "death_strain": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (118.70196662632634, 43.304072008017165, (
                1.9866564900261756, 1.9623219540619135, 1.934577382405784,
                1.9065163826139042, 43.304072008017165)),
            "commissions": (106.29964507806278, 2.82726759846378, (
                2.82726759846378, 2.7478077383492474, 2.660906363752221, 2.575384576046196,
                2.4909931997777344)),
            "net_cf": (627.7003980374348, 24.722169503775746, (
                16.547338452299048, 16.69337008134928, 16.779899348499356,
                16.784117095834436, -24.722169503775746)),
            "liability_cf": (-627.7003980374348, 24.722169503775746, (
                -16.547338452299048, -16.69337008134928, -16.779899348499356,
                -16.784117095834436, 24.722169503775746)),
        },
        "result_fund": {
            "unit_price": (8684.702408186115, 223.41124469706304, (
                208.44636639946916, 213.17059319461438, 217.56538403893637,
                220.99697524284971, 223.41124469706304)),
            "units_pp": (21425.004217779584, 566.8780429941596, (
                503.4657795665077, 518.6377820819814, 535.0584838563175, 551.1090372461365,
                566.8780429941596)),
            "av_pp": (4646846.306580806, 126536.73882127728, (
                104659.94483700607, 110304.19230214097, 116197.71184852313,
                121629.10608324269, 126536.73882127728)),
            "av_pp_bef_charge": (4670470.4851197135, 127031.26357052542, (
                105330.66047851287, 110943.20836247719, 116794.90675063351,
                122177.94905467112, 127031.26357052542)),
            "av_pp_aft_charge": (4669182.867498433, 126996.50575463279, (
                105301.32781339325, 110912.47256038657, 116762.70802394586,
                122144.40456740744, 126996.50575463279)),
            "av_pp_aft_wd": (4669182.867498433, 126996.50575463279, (
                105301.32781339325, 110912.47256038657, 116762.70802394586,
                122144.40456740744, 126996.50575463279)),
            "av_pp_bef_decr": (4669182.867498433, 126996.50575463279, (
                105301.32781339325, 110912.47256038657, 116762.70802394586,
                122144.40456740744, 126996.50575463279)),
            "cum_prem_pp": (3528000.0, 96000.0, (
                80400.0, 84000.0, 88000.0, 92000.0, 96000.0)),
            "db_floor_pp": (3528000.0, 96000.0, (
                80400.0, 84000.0, 88000.0, 92000.0, 96000.0)),
            "nar_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.02842008377175, 0.0007931546485625, (
                0.000595908826875, 0.0006554997095624999, 0.0007210496805625,
                0.0007931546485625, 0.0007931546485625)),
            "mort_rate_tariff_mth": (0.037893445028999995, 0.0010575395314166667, (
                0.0007945451025, 0.00087399961275, 0.0009613995740833333,
                0.0010575395314166667, 0.0010575395314166667)),
            "lapse_rate_mth": (0.09886689593963083, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    20: {"rows": 254, "months": (0, 63, 126, 189, 253),
        "result_cf": {
            "pols_if": (112.63304929844047, 0.6141699289330739, (
                0.6141699289330739, 0.5249402908782069, 0.4407280872399033,
                0.3664584613176207, 0.28502093036463916)),
            "premiums": (33789.91478953214, 184.25097867992216, (
                184.25097867992216, 157.4820872634621, 132.218426171971, 109.93753839528621,
                85.50627910939174)),
            "prem_to_av": (32438.318197950855, 176.88093953272528, (
                176.88093953272528, 151.1828037729236, 126.92968912509215,
                105.54003685947477, 82.08602794501607)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (1351.5965915812858, 7.370039147196886, (
                7.370039147196886, 6.299283490538484, 5.28873704687884, 4.397501535811449,
                3.42025116437567)),
            "charge_admin_fund": (3640.3533115361115, 17.324705546816137, (
                9.745933616856549, 12.99540028825699, 14.03381393732609, 16.350587428359045,
                17.324705546816137)),
            "charge_policy_fee": (337.89914789532145, 1.8425097867992215, (
                1.8425097867992215, 1.574820872634621, 1.32218426171971, 1.0993753839528622,
                0.8550627910939175)),
            "charge_risk": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (6916.397799274718, 6916.397799274718, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5574.158131252221, 54.95026358996799, (
                4.177012805939036, 9.867235675180874, 17.161210124613913, 32.20118918035252,
                54.95026358996799)),
            "claims_lapse": (39299.21024808809, 427.45440151660364, (
                65.5496788676045, 131.7139358069171, 142.22316957075526, 165.6722678986743,
                0.0)),
            "claims_maturity": (69225.69215533667, 69225.69215533667, (
                0.0, 0.0, 0.0, 0.0, 69225.69215533667)),
            "av_releases": (121015.4583339517, 69280.64241892664, (
                69.72669167354354, 141.581171482098, 159.38437969536918, 197.87345707902682,
                69280.64241892664)),
            "death_strain": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (592.9894076008678, 30.24423675633341, (
                2.5182042062705783, 2.411287359095077, 2.2464259019983372,
                2.0758362900188696, 30.24423675633341)),
            "commissions": (506.8487218429821, 2.7637646801988325, (
                2.7637646801988325, 2.362231308951931, 1.983276392579565,
                1.6490630759292932, 1.282594186640876)),
            "net_cf": (4230.010921568867, 18.5008513364861, (
                13.676513664383247, 16.095985983383088, 16.41503295134674,
                18.122564982175188, -9.926811440688562)),
            "liability_cf": (-4230.010921568867, 18.5008513364861, (
                -13.676513664383247, -16.095985983383088, -16.41503295134674,
                -18.122564982175188, 9.926811440688562)),
        },
        "result_fund": {
            "unit_price": (68458.78806717705, 415.306940435721, (
                162.53768589513794, 205.3077139767569, 259.3322107806797, 327.5726676105735,
                415.306940435721)),
            "units_pp": (128507.9217974121, 584.740616342642, (
                388.7393077472117, 480.91113572691694, 490.02895860044805,
                543.9474483830539, 584.740616342642)),
            "av_pp": (35358445.373993576, 241948.0429994053, (
                62950.93612893117, 98369.341548087, 126609.96002456627, 177522.8513464803,
                241948.0429994053)),
            "av_pp_bef_charge": (35563219.36491912, 243135.9061897934, (
                63473.857365742595, 99023.83577009213, 127369.36304844132,
                178471.38657483464, 243135.9061897934)),
            "av_pp_aft_charge": (35553566.56007788, 243072.12221324595, (
                63454.98890140116, 98996.07981114961, 127334.5207076792, 178423.76872819095,
                243072.12221324595)),
            "av_pp_aft_wd": (35538566.56007788, 243072.12221324595, (
                63454.98890140116, 98996.07981114961, 127334.5207076792, 178423.76872819095,
                243072.12221324595)),
            "av_pp_bef_decr": (35538566.56007788, 243072.12221324595, (
                63454.98890140116, 98996.07981114961, 127334.5207076792, 178423.76872819095,
                243072.12221324595)),
            "cum_prem_pp": (24701500.0, 135200.0, (
                59300.0, 78200.0, 97100.0, 116000.0, 135200.0)),
            "db_floor_pp": (24701500.0, 135200.0, (
                59300.0, 78200.0, 97100.0, 116000.0, 135200.0)),
            "nar_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.09076308634899999, 0.0007931546485625, (
                0.00010717944050000001, 0.0001898749168125, 0.00030579545225,
                0.0004924866338125, 0.0007931546485625)),
            "mort_rate_tariff_mth": (0.12101744846533331, 0.0010575395314166667, (
                0.00014290592066666666, 0.00025316655575, 0.0004077272696666667,
                0.0006566488450833333, 0.0010575395314166667)),
            "lapse_rate_mth": (0.676714870016162, 0.006475736578073321, (
                0.001682142552739574, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    21: {"rows": 391, "months": (0, 97, 195, 292, 390),
        "result_cf": {
            "pols_if": (172.73886264494257, 0.7013987486702374, (
                0.7013987486702374, 0.5566445973351277, 0.42890167094158566,
                0.3268087462251537, 0.22973673827151103)),
            "premiums": (47610.653609680005, 128.74335445903665, (
                125.62601799483959, 126.2962347487838, 123.27299306358867,
                118.98759074532926, 105.95860907516305)),
            "prem_to_av": (45706.2274652928, 123.5936202806752, (
                120.600977275046, 121.24438535883245, 118.34207334104514,
                114.22808711551609, 101.72026471215653)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (1904.4261443872006, 5.1497341783614665, (
                5.025040719793584, 5.051849389951352, 4.930919722543547, 4.759503629813171,
                4.238344363006522)),
            "charge_admin_fund": (3402.4318693276873, 14.751266812099463, (
                2.0399301339235487, 5.316194164478939, 8.784706930203713,
                12.275448342708195, 14.751266812099463)),
            "charge_policy_fee": (518.2165879348278, 2.104196246010712, (
                2.104196246010712, 1.6699337920053832, 1.286705012824757,
                0.9804262386754612, 0.6892102148145332)),
            "charge_risk": (0.6061265369227032, 0.038300124053642824, (
                0.038300124053642824, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4652.457243187598, 46.787896690679766, (
                0.3350939177198841, 1.7117942113202353, 6.063699711193392,
                18.163372342270208, 46.787896690679766)),
            "claims_lapse": (36569.61547970717, 352.57710132222627, (
                20.673908918930586, 53.88519293466133, 89.03773321306474, 124.3957839032635,
                0.0)),
            "claims_maturity": (58942.83887468026, 58942.83887468026, (
                0.0, 0.0, 0.0, 0.0, 58942.83887468026)),
            "av_releases": (100164.45700267234, 58989.62677137094, (
                20.980277743610237, 55.59698714598157, 95.10143292425813, 142.5591562455337,
                58989.62677137094)),
            "death_strain": (0.45459490269202735, 0.028725093040232116, (
                0.028725093040232116, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (965.4499915947456, 24.731809694255723, (
                2.898447935675605, 2.6903740754598333, 2.4323089125932853,
                2.1760773623779914, 24.731809694255723)),
            "commissions": (714.1598041452, 1.9311503168855497, (
                1.8843902699225938, 1.894443521231757, 1.8490948959538298,
                1.784813861179939, 1.5893791361274459)),
            "net_cf": (4145.616337543999, 16.264787350772274, (
                4.395903925143055, 7.453159749744081, 10.720927857024904,
                14.054486987638894, -6.642367440462651)),
            "liability_cf": (-4145.616337543999, 16.264787350772274, (
                -4.395903925143055, -7.453159749744081, -10.720927857024904,
                -14.054486987638894, 6.642367440462651)),
        },
        "result_fund": {
            "unit_price": (117270.61070349402, 567.0710142996442, (
                133.53842247738686, 191.34136822944689, 275.183154793723, 394.2979134776208,
                567.0710142996442)),
            "units_pp": (112384.3316354209, 452.13620729392875, (
                85.8248505655719, 198.5095560393639, 296.7133788192827, 380.15783318059124,
                452.13620729392875)),
            "av_pp": (38497643.50214728, 255444.40778951178, (
                11418.497496053129, 37842.51195562389, 81348.32928827692,
                149340.66678537734, 255444.40778951178)),
            "av_pp_bef_charge": (38753857.896271065, 256837.75129889575, (
                11633.497423774968, 38201.712115267874, 81927.46753276368,
                150246.26463639463, 256837.75129889575)),
            "av_pp_aft_charge": (38742996.431797, 256770.54186107102, (
                11627.589049419024, 38189.16168723906, 81903.9856658805, 150205.70307023553,
                256770.54186107102)),
            "av_pp_aft_wd": (38742996.431797, 256770.54186107102, (
                11627.589049419024, 38189.16168723906, 81903.9856658805, 150205.70307023553,
                256770.54186107102)),
            "av_pp_bef_decr": (38742995.546512306, 256770.54186107102, (
                11627.534444069177, 38189.16168723906, 81903.9856658805, 150205.70307023553,
                256770.54186107102)),
            "cum_prem_pp": (24299950.28477689, 130021.61895140244, (
                12717.784858616102, 32343.602702404554, 57552.94413360897, 89276.6419781643,
                130021.61895140244)),
            "db_floor_pp": (24299950.28477689, 130021.61895140244, (
                12717.784858616102, 32343.602702404554, 57552.94413360897, 89276.6419781643,
                130021.61895140244)),
            "nar_pp": (16525.020684628944, 1090.1958091970773, (
                1090.1958091970773, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.1000006961084375, 0.0007931546485625, (
                3.75657400625e-05, 8.05255e-05, 0.00017261356075, 0.0003700124971875,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13333426147791672, 0.0010575395314166667, (
                5.008765341666667e-05, 0.00010736733333333334, 0.00023015141433333332,
                0.00049334999625, 0.0010575395314166667)),
            "lapse_rate_mth": (1.0154874695008171, 0.006475736578073321, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    22: {"rows": 114, "months": (0, 28, 56, 84, 113),
        "result_cf": {
            "pols_if": (76.98591708408112, 0.8489851197918087, (
                0.8489851197918087, 0.7271517500001395, 0.6649053077861025,
                0.6091515004097054, 0.5649839809798182)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (194.8142794745149, 2.298392355084189, (
                2.298392355084189, 1.6705219956306203, 1.6651821867470185,
                1.663509827126462, 1.6878672479582122)),
            "charge_policy_fee": (230.9577512522434, 2.546955359375426, (
                2.546955359375426, 2.1814552500004187, 1.9947159233583074,
                1.8274545012291163, 1.6949519429394546)),
            "charge_risk": (56.29506406149555, 0.713636788897506, (
                0.4121142715176296, 0.36241784792542064, 0.4808492228326075,
                0.5812576677386286, 0.713636788897506)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (464.4016224800831, 5.886937484067922, (
                3.3998041150834157, 2.9897997363384765, 3.9667455953723776,
                4.794994744611299, 5.886937484067922)),
            "claims_lapse": (2395.345910912954, 47.23971070014066, (
                47.23971070014066, 34.330410910761685, 16.865632520601547,
                16.84693943726913, 0.0)),
            "claims_maturity": (6742.020825960658, 6742.020825960658, (
                0.0, 0.0, 0.0, 0.0, 6742.020825960658)),
            "av_releases": (9559.547061307574, 6747.372535853054, (
                50.33042911158585, 37.0483972611561, 20.47174119884947, 21.205990931076453,
                6747.372535853054)),
            "death_strain": (42.22129804612166, 0.5352275916731296, (
                0.30908570363822213, 0.2718133859440655, 0.36063691712445567,
                0.43594325080397145, 0.5352275916731296)),
            "expenses": (411.2024907274998, 59.24401372605401, (
                3.657020716143927, 3.277461348006992, 3.055380631536777, 2.9359500077948324,
                59.24401372605401)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (28.64330601463233, 55.68278533793196, (
                1.2913555661950957, 0.6651203596054018, 0.7247297842767007,
                0.7003287374954031, -55.68278533793196)),
            "liability_cf": (-28.64330601463233, 55.68278533793196, (
                -1.2913555661950957, -0.6651203596054018, -0.7247297842767007,
                -0.7003287374954031, 55.68278533793196)),
        },
        "result_fund": {
            "unit_price": (9305.52542217502, 98.74627903815309, (
                83.43461284145009, 72.0513534097393, 79.93400310222209, 88.67904001206976,
                98.74627903815309)),
            "units_pp": (14287.887024548661, 129.7889820758483, (
                129.7889820758483, 127.5395830928289, 125.32288524074305, 123.179676958516,
                121.01561255451992)),
            "av_pp": (1162248.076459668, 11905.61423665542, (
                11037.330978706867, 9155.388957185369, 9980.48419970132, 10883.027020044718,
                11905.61423665542)),
            "av_pp_bef_charge": (1163872.8935979712, 11949.841445281647, (
                10828.89347058431, 9189.399575152227, 10017.559897612979,
                10923.455501678069, 11949.841445281647)),
            "av_pp_aft_charge": (1163239.9253745717, 11943.853984920326, (
                10823.186247216663, 9184.102225258439, 10012.055507638575,
                10917.724637802648, 11943.853984920326)),
            "av_pp_aft_wd": (1163239.9253745717, 11943.853984920326, (
                10823.186247216663, 9184.102225258439, 10012.055507638575,
                10917.724637802648, 11943.853984920326)),
            "av_pp_bef_decr": (1163153.3363561071, 11942.590875145674, (
                10822.700827317174, 9183.603817810577, 10011.332323123124,
                10916.770429092094, 11942.590875145674)),
            "cum_prem_pp": (1368000.0, 12000.0, (
                12000.0, 12000.0, 12000.0, 12000.0, 12000.0)),
            "db_floor_pp": (1279563.9179120287, 13138.23938341236, (
                11905.50487193833, 10102.512447784284, 11013.261058402433,
                12009.497101582914, 13138.23938341236)),
            "nar_pp": (116323.99253745725, 1194.3853984920333, (
                1082.3186247216672, 918.4102225258448, 1001.2055507638579,
                1091.7724637802658, 1194.3853984920333)),
            "mort_rate_mth": (0.062313163932375, 0.0007931546485625, (
                0.0003363749974375, 0.0004070137469375, 0.0005417352971875,
                0.0006554997095624999, 0.0007931546485625)),
            "mort_rate_tariff_mth": (0.0830842185765, 0.0010575395314166667, (
                0.00044849999658333337, 0.0005426849959166666, 0.0007223137295833333,
                0.00087399961275, 0.0010575395314166667)),
            "lapse_rate_mth": (0.34508258049789986, 0.005143012831822946, (
                0.005143012831822946, 0.005143012831822946, 0.002535048613836688,
                0.002535048613836688, 0.0)),
        },
    },
    23: {"rows": 387, "months": (0, 96, 193, 289, 386),
        "result_cf": {
            "pols_if": (211.1936618746774, 1.0, (
                0.0, 0.6712798823687077, 0.5292360100883364, 0.4042750074582853,
                0.28502093036463916)),
            "premiums": (75863.44268719012, 12692.924286658714, (
                0.0, 201.3839647106123, 158.77080302650091, 121.2825022374856,
                85.50627910939174)),
            "prem_to_av": (70536.21425233307, 12372.787477064168, (
                0.0, 193.32860612218784, 152.4199709054409, 116.43120214798617,
                82.08602794501607)),
            "charge_acq": (2792.904492360923, 312.6336031196727, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (2534.323942496129, 12.0, (
                0.0, 8.055358588424493, 6.350832121060037, 4.851300089499424,
                3.42025116437567)),
            "charge_admin_fund": (4100.968954980106, 17.324705546816137, (
                0.0, 4.716616549004019, 12.853771347158016, 15.192555846510729,
                17.324705546816137)),
            "charge_policy_fee": (633.5809856240322, 3.0, (
                0.0, 2.0138396471061233, 1.5877080302650093, 1.212825022374856,
                0.8550627910939175)),
            "charge_risk": (7.6095172005747465, 0.13860176551945505, (
                0.0, 0.007554037348989315, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (6916.397799274718, 6916.397799274718, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5731.2058496997815, 54.95026358996799, (
                0.0, 1.5243545700359802, 8.872448170019242, 22.479671913769344,
                54.95026358996799)),
            "claims_lapse": (44638.371092580666, 427.45440151660364, (
                0.0, 47.8064778441541, 130.2806390050344, 153.95689505817833, 0.0)),
            "claims_maturity": (69225.69215533667, 69225.69215533667, (
                0.0, 0.0, 0.0, 0.0, 69225.69215533667)),
            "av_releases": (126505.95975899142, 69280.64241892664, (
                0.0, 49.325166886178344, 139.15308717505366, 176.43656697194766,
                69280.64241892664)),
            "death_strain": (5.70713790043106, 0.10395132413959128, (
                0.0, 0.005665528011741987, 0.0, 0.0, 0.0)),
            "expenses": (1384.2053043237802, 204.28319008893376, (
                0.0, 3.2392332631900684, 2.991683563125896, 2.6789615936895834,
                30.66903318967205)),
            "commissions": (3830.371478436047, 2884.5, (
                0.0, 3.020759470659185, 2.381562045397514, 1.819237533562284,
                1.282594186640876)),
            "net_cf": (4849.103972001505, 3025.722110882044, (
                0.0, 8.52771056002263, 15.419065889959652, 16.758481831133142,
                -10.3516078740272)),
            "liability_cf": (-4849.103972001505, 3025.722110882044, (
                -0.0, -8.52771056002263, -15.419065889959652, -16.758481831133142,
                10.3516078740272)),
        },
        "result_fund": {
            "unit_price": (85493.43774658535, 415.306940435721, (
                100.0, 141.70057885552106, 203.0365653129633, 289.8454954246594,
                415.306940435721)),
            "units_pp": (147354.5613144094, 584.740616342642, (
                0.0, 196.30227705437662, 477.05971248183465, 517.6204344186665,
                584.740616342642)),
            "av_pp": (37986558.86472302, 241948.0429994053, (
                0.0, 27713.196763885815, 96502.0776659203, 149474.6797919646,
                241948.0429994053)),
            "av_pp_bef_charge": (38255356.64619209, 243135.9061897934, (
                0.0, 28105.216157294977, 97149.63533953445, 150319.02112403876,
                243135.9061897934)),
            "av_pp_aft_charge": (38244640.80703055, 243072.12221324595, (
                0.0, 28095.189853255655, 97122.34793069956, 150278.44136875775,
                243072.12221324595)),
            "av_pp_aft_wd": (38229640.80703055, 243072.12221324595, (
                0.0, 28095.189853255655, 97122.34793069956, 150278.44136875775,
                243072.12221324595)),
            "av_pp_bef_decr": (38229630.98693626, 243072.12221324595, (
                0.0, 28095.178600069692, 97122.34793069956, 150278.44136875775,
                243072.12221324595)),
            "cum_prem_pp": (27456000.0, 135200.0, (
                0.0, 28200.0, 77300.0, 106100.0, 135200.0)),
            "db_floor_pp": (27456000.0, 135200.0, (
                0.0, 28200.0, 77300.0, 106100.0, 135200.0)),
            "nar_pp": (124543.67957827082, 2175.4374754875153, (
                0.0, 104.81014674434482, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.099737735928, 0.0007931546485625, (
                0.0, 8.05255e-05, 0.00017261356075, 0.0003700124971875,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.13298364790400002, 0.0010575395314166667, (
                0.0, 0.00010736733333333334, 0.00023015141433333332, 0.00049334999625,
                0.0010575395314166667)),
            "lapse_rate_mth": (1.1542199822831358, 0.006475736578073321, (
                0.0, 0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.0)),
        },
    },
    24: {"rows": 218, "months": (0, 54, 108, 162, 217),
        "result_cf": {
            "pols_if": (136.17179528359213, 1.0, (
                0.0, 0.8073263338500347, 0.6579040515384236, 0.5629664053011921,
                0.45723911511994547)),
            "premiums": (50000.0, 50000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_to_av": (46750.0, 46750.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_acq": (1250.0, 1250.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_prem": (2000.0, 2000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "charge_admin_fund": (2206.152566046642, 11.730916953593841, (
                0.0, 10.849519271442825, 10.62724026012568, 10.935496417171878,
                10.721443570226782)),
            "charge_policy_fee": (408.51538585077634, 3.0, (
                0.0, 2.4219790015501044, 1.9737121546152707, 1.6888992159035765,
                1.3717173453598364)),
            "charge_risk": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "stornoabzug": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3615.7856448777407, 34.00545948130758, (
                0.0, 9.96760048441314, 14.29471301573367, 23.6897385250777,
                34.00545948130758)),
            "claims_lapse": (30340.377661275306, 287.15398404981386, (
                0.0, 223.07734834545386, 107.69410094199644, 283.02641582540974, 0.0)),
            "claims_maturity": (42839.675660510235, 42839.675660510235, (
                0.0, 0.0, 0.0, 0.0, 42839.675660510235)),
            "av_releases": (76795.83896666327, 42873.68111999154, (
                0.0, 233.04494882986697, 121.98881395773012, 306.7161543504875,
                42873.68111999154)),
            "death_strain": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (926.4367922447163, 204.3764863205403, (
                0.0, 3.7656650480870812, 3.261583229555921, 3.1699435435845618,
                48.35855904114821)),
            "commissions": (2000.0, 2000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (2938.2311596527024, 1060.3544306330537, (
                0.0, 9.505833224905848, 9.33936918518503, 9.454452089490893,
                -36.26539812556159)),
            "liability_cf": (-2938.2311596527024, 1060.3544306330537, (
                -0.0, -9.505833224905848, -9.33936918518503, -9.454452089490893,
                36.26539812556159)),
        },
        "result_fund": {
            "unit_price": (31948.805743814803, 213.06329134996662, (
                100.0, 116.41898099070251, 142.22697093735127, 173.7561271355713,
                213.06329134996662)),
            "units_pp": (92041.77866770468, 467.3532360321224, (
                0.0, 461.74008068652785, 454.2929203032008, 447.17332264464744,
                440.21136259736664)),
            "av_pp": (13703231.045159489, 93445.74771335335, (
                0.0, 53556.35747185413, 64373.56977692865, 77411.53481746015,
                93445.74771335335)),
            "av_pp_bef_charge": (13801059.743679605, 93792.88180464852, (
                0.0, 53755.30967609033, 64612.705973007774, 77699.1047010792,
                93792.88180464852)),
            "av_pp_aft_charge": (13796997.478743687, 93766.43358419737, (
                0.0, 53738.87084867131, 64593.55279651452, 77676.67992490393,
                93766.43358419737)),
            "av_pp_aft_wd": (13796997.478743687, 93766.43358419737, (
                0.0, 53738.87084867131, 64593.55279651452, 77676.67992490393,
                93766.43358419737)),
            "av_pp_bef_decr": (13796997.478743687, 93766.43358419737, (
                0.0, 53738.87084867131, 64593.55279651452, 77676.67992490393,
                93766.43358419737)),
            "cum_prem_pp": (10200000.0, 50000.0, (
                0.0, 50000.0, 50000.0, 50000.0, 50000.0)),
            "db_floor_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "nar_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (0.08398278632775, 0.0007931546485625, (
                0.0, 0.0002297486493125, 0.0003363749974375, 0.0005417352971875,
                0.0007931546485625)),
            "mort_rate_tariff_mth": (0.111977048437, 0.0010575395314166667, (
                0.0, 0.00030633153241666665, 0.00044849999658333337, 0.0007223137295833333,
                0.0010575395314166667)),
            "lapse_rate_mth": (0.697911231792532, 0.006475736578073321, (
                0.0, 0.005143012831822946, 0.002535048613836688, 0.006475736578073321,
                0.0)),
        },
    },
}
# END generated fingerprint: FRV_DE_SEC
