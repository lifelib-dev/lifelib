"""Riester_DE_SEC: the Riester-Rente in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the *Zulage* on its way across a valuation date, the inputs on the
valuation clock, the policy year under way, the month before an anniversary, the conversion
that is today's until the *Rentenbeginn* and history after it, the *Rentengarantiezeit* that
outlives its annuitants, what an extract states another way than the contract does, the
running totals no cash flow reads, the reports by year, the caps and the bounds; and C4, the
compiled model against modelx, on the splice grid, at the contract's extremes and where the
caps bind (DELIB-SEC-PLAN.md §5, §6.7).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math

import pandas as pd
import pytest

from de_registry import model_path, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, cases, close, point, put, raised, reading, s_model, sec_model, spliced)
from de_sec_support import (
    _riester_c4_also, compiled_case, compiled_mismatches, frame_mismatches, temp_inputs)

SEC = "Riester_DE_SEC"
FILE = "model_point_table_sec.csv"
INCOME, ZULAGE, RATES = ("income_schedule.csv", "zulage_schedule.csv",
                         "surplus_scenario.csv")
MORT, ANNUITANTS = "mort_table_accum.csv", "annuity_mort_table.csv"
LAPSE, FREQ = "lapse_table.csv", "freq_loading.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    years, horizon = proj["omega_age"] - proj["issue_age_min"] + 1, data[
        "future_horizon_mth"]
    t, y, x = 12 * years + horizon + 2, years + 2, proj["omega_age"] + 1
    return {"t": t, ("t", "timing"): (t, 7), ("t", "kind"): (t, 7),
            "y": y, ("y", "timing"): (y, 3),
            "x": x, ("x", "j"): (x, years - (-horizon // 12))}


def _to(last, key):
    """An edit of a table: the row of each path's last ``key`` again up to ``last``."""
    def edit(table):
        ends = table[table[key] == table[key].max()]
        more = [ends.assign(**{key: n}) for n in range(int(table[key].max()) + 1, last + 1)]
        return pd.concat([table, *more], ignore_index=True)
    return edit


LONGER = {INCOME: _to(96, "t"), ZULAGE: _to(96, "t"), RATES: _to(96, "t"),
          LAPSE: _to(96, "duration")}


def _extremes():
    """The longest frames the contract allows, from the age of 16 to the end of the
    mortality table: a *Rentenbeginn* at 101, as late as ten years of *Rentengarantiezeit*
    leave room for, on a monthly payer whose contract guarantees no *Rentenfaktor*, today's
    for that age being ten times what one guarantees; and one at 55, the first age of the
    annuitants' table, on a level contribution with a rider.  Each is issued at the
    valuation date and 120 months after it."""
    table = CASES.committed()
    late = table.loc[[2]].assign(issue_age=16, rentenbeginn_age=101, prem_freq="monthly",
                                 rentenfaktor_guar=1.0)
    early = table.loc[[2]].assign(issue_age=16, rentenbeginn_age=55, contrib_form="fixed",
                                  contrib_fixed_pp=1500.0, contrib_extra_pp=300.0,
                                  rider_prem_pp=400.0)
    rows = pd.concat([late, early, late.assign(duration_mth=-120),
                      early.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), LONGER


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


# ---------------------------------------------------------------------------
# The splice's inputs


def _uneven_income(table):
    """Earnings that move from year to year on every path, so that a year read out of place
    shows."""
    return table.assign(income=table["income"] * (0.8 + 0.06 * ((5 * table["t"]) % 7)))


def _uneven_zulage(table):
    """Entitlements of which every driver comes and goes on every path, for the same reason.
    No shipped path ends the *Grundzulage* or grants the bonus."""
    t = table["t"]
    return table.assign(
        unmittelbar=(t % 5 != 3).astype(int),
        n_kinder_pre2008=table["n_kinder_pre2008"] + (2 * t) % 3,
        n_kinder_post2008=table["n_kinder_post2008"] + (t % 4 == 1),
        bonus=(t % 6 == 2).astype(int))


def _uneven_rates(table):
    """Declared rates of which no two years running are alike, and none below the
    *Rechnungszins* of a point that is credited it, which would take back surplus already
    granted."""
    return table.assign(
        decl_rate=table["decl_rate"] * (0.5 + 0.1 * ((7 * table["t"]) % 12)))


def _moved(table, key, label, name, years, before):
    """The path ``name`` of ``table`` under the label ``label``, moved ``years`` years
    earlier, or, below 0, later: the years that leaves without a number take ``before``, a
    list of values a column, whose last is the year before the path's first."""
    rows = table[table[key] == name].sort_values("t")
    rows = rows.assign(**{key: label, "t": rows["t"] - years})
    rows = rows[rows["t"] >= 0]
    ahead = pd.DataFrame({**before, key: label, "t": range(max(-years, 0))})
    return pd.concat([ahead, rows], ignore_index=True)[list(table.columns)]


def _own_paths(table):
    """The splice's table and paths on the valuation clock (DELIB-SEC-PLAN.md §4).

    S reads its paths by projection year and this model by the year after the valuation
    date, so the path of a row at S's month ``d`` is S's moved.  The earnings and the
    *Zulage* drivers are read as a contribution year begins, and move by the years begun
    before ``d``; the declared rate is read as the interest falls due, and moves by the
    credits made before it.  Below 0, on a policy issued later, the same two numbers move
    the paths on: the year before the first is then the earnings S's first contribution is
    struck on, and every other year ahead of it holds a number that would show.  A row past
    its *Rentenbeginn* reads none of them and keeps its labels.
    """
    income = _uneven_income(pd.read_csv(CASES.folder / INCOME))
    zulage = _uneven_zulage(pd.read_csv(CASES.folder / ZULAGE))
    rates = _uneven_rates(pd.read_csv(CASES.folder / RATES))
    more, ids = {INCOME: {}, ZULAGE: {}, RATES: {}}, {}
    for label, row in table.iterrows():
        d = int(row["source_mth"])
        begun, credited = -(-d // 12), d // 12
        ids[label] = {}
        if row["duration_mth"] >= 12 * (row["rentenbeginn_age"] - row["issue_age"]):
            continue
        n = max(-begun, 0)
        moves = (
            ("income_id", INCOME, income, begun,
             {"income": [987654.0] * (n - 1) + [row["income_init"]] * min(n, 1)}),
            ("zulage_id", ZULAGE, zulage, begun,
             {"unmittelbar": [9.0] * n, "n_kinder_pre2008": [9.0] * n,
              "n_kinder_post2008": [9.0] * n, "bonus": [9.0] * n}),
            ("scenario_id", RATES, rates, credited,
             {"decl_rate": [0.19] * max(-credited, 0)}))
        for key, file, paths, years, before in moves:
            if years == 0:
                continue
            own = f"{row[key]}{years:+d}"
            if years < 0 and key == "income_id":
                own += f"-{row['income_init']:g}"
            ids[label][key] = own
            if own not in more[file]:
                more[file][own] = _moved(paths, key, own, row[key], years, before)
    renamed = {key: [ids[label].get(key, was) for label, was in table[key].items()]
               for key in ("income_id", "zulage_id", "scenario_id")}
    return table.assign(**renamed), {
        file: pd.concat([paths, *more[file].values()], ignore_index=True)
        for file, paths in ((INCOME, income), (ZULAGE, zulage), (RATES, rates))}


# What converts the account is history on a policy past its Rentenbeginn, and 0 there: the
# annuity it bought is a column.  And its accounts are gone, where S, inside the policy year
# the annuity began in, still holds those of the year's first day.  A contract commuted
# there has ended: nobody is left on the row, and S alone still holds how many reached the
# Rentenbeginn, that the annuity was too small, and what each was paid.
CONVERSION = frozenset({
    "slueb_pp", "bewres_pp", "account_conv_pp", "capital_conv_pp", "garantieluecke_conv_pp",
    "ann_factor", "rentenfaktor_curr", "rentenfaktor_applied", "teilkapital_pp",
    "annuity_capital_pp"})
COMMUTATION = frozenset({"pols_conv", "is_kleinbetrag", "commutation_pp"})
ACCOUNTS = frozenset({"surplus_acct_pp", "av_total_pp_at"})


class _Cases(Cases):
    """:class:`Cases`, leaving S's conversion on the rows past it and there alone, its
    commutation on those of a contract it has commuted, and the account a policy year opened
    with on the rows that opened it before the valuation date."""

    def arg_map(self, s_proj, sec_proj, offset):
        """:meth:`Cases.arg_map`, but for those cells."""
        mapped, past = super().arg_map(s_proj, sec_proj, offset), sec_proj.is_converted()
        begun = sec_proj.y_next() > sec_proj.y_start()
        history = frozenset()
        if past:
            history = CONVERSION | (COMMUTATION if s_proj.is_kleinbetrag() else frozenset())
        def args_here(name, args):
            if name in history:
                return None
            args = mapped(name, args)
            if args is not None and name in ACCOUNTS and begun:
                if args[0] == sec_proj.y_start() and (
                        past or args[1:] == ("BEF_PREM",)):
                    return None
            return args
        return args_here


AMOUNT = "a number, 0 or more"
YEARS = "a whole number of years, 0 or more"
NOT_IN_FORCE = "on a policy not in force, duration_mth 0 or less"
NOT_PAST = ("on a policy whose Rentenbeginn is not past, duration_mth 12 * "
            "(rentenbeginn_age - issue_age) or less")
NO_SUM = "beitragssumme must be a number above 0 until the last acquisition charge is taken"
PAID_UP = ("bfs_year must be -1 for never, or the first policy year without a "
           "contribution, from 1 to rentenbeginn_age - issue_age")
ACCOUNT_COLUMNS = ("dk_pp_init", "surplus_pp_init", "guar_pp_init", "zulage_init_pp",
                   "prem_freq_load_init")
TOTALS = ("zulage_cum_pp_init", "pool_gefoerdert_pp_init", "pool_ungefoerdert_pp_init")
ANNUITY_COLUMNS = ("annuity_month_pp_init", "pols_conv_init")


def _blank(*columns):
    """``{column: None}``, what :attr:`Cases.unread` writes."""
    return dict.fromkeys(columns)


FULL = frozenset({
    (1, 1), (1, 11), (1, 205), (1, 216), (1, 323), (1, 324), (1, 731), (2, 1), (2, 12),
    (2, 13), (2, 60), (2, 239), (2, 241), (3, 12), (3, 250), (4, 1), (4, 85), (5, 100),
    (5, 131), (6, 300), (6, 1043), (7, 100), (7, 210), (8, 30), (9, 60), (9, 203), (10, 12),
    (10, 35), (10, 37), (10, 205), (11, 6), (11, 200), (12, 100), (12, 204), (12, 500),
    (13, 1), (13, 13), (101, 36), (101, 47), (101, 49), (101, 190), (102, 12), (102, 60),
    (102, 240), (103, 1), (103, 100), (104, 23), (104, 25), (104, 400), (105, 11),
    (105, 13),
    (2, -12), (2, -119), (101, -1), (102, -24), (104, -40)})

CASES = _Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).
    refs={"expense_infl": 0.0},
    # The annuitants' mortality level through the calendar, which S reads by projection year
    # and this model by the year after the valuation date: a row restated inside a year
    # ages and is improved in different months than S.  Below,
    # test_the_annuitants_mortality_improves_to_the_calendar_year compares it as it ships.
    # And paths of which no two years are alike.
    edits={ANNUITANTS: lambda t: t.assign(improvement=0.0), INCOME: _uneven_income,
           ZULAGE: _uneven_zulage, RATES: _uneven_rates},
    sec_inputs=_own_paths,
    # S has one point of new business.  Four more, for the branches it leaves: a monthly
    # payer paid up while the acquisition charge runs, whose contract is commuted; a level
    # contribution with an unsubsidised one and a rider beside it, paid up in its tenth
    # year, on the low scenario, with a short Rentengarantiezeit; half the minimum in
    # quarterly instalments, on a pure lifelong annuity and on a Beitragssumme these
    # contributions never reach, whose charges keep both accounts below 0 for two years; and
    # a contract of two years.  And a rider on S's own monthly payer, in force.
    variants={101: (2, {"policy_id": "DE-RIE-V101", "prem_freq": "monthly", "bfs_year": 4,
                        "teilkapital_share": 0.2}),
              102: (2, {"policy_id": "DE-RIE-V102", "contrib_form": "fixed",
                        "contrib_fixed_pp": 1925.0, "contrib_extra_pp": 900.0,
                        "rider_prem_pp": 700.0, "bfs_year": 10, "scenario_id": "low",
                        "prem_freq": "half_yearly", "rentengarantie_years": 2}),
              103: (2, {"policy_id": "DE-RIE-V103", "contrib_ratio": 0.5,
                        "beitragssumme": 150000.0, "prem_freq": "quarterly",
                        "income_id": "grow2_60k",
                        "zulage_id": "k2_mixed", "rentengarantie_years": 0,
                        "teilkapital_share": 0.0}),
              104: (2, {"policy_id": "DE-RIE-V104", "issue_age": 60,
                        "rentenbeginn_age": 62, "prem_freq": "monthly"}),
              105: (3, {"policy_id": "DE-RIE-V105", "rider_prem_pp": 90.0,
                        "contrib_extra_pp": 60.0})},
    splices=((1, 100), (1, 203), (1, 204), (1, 215), (2, 7), (2, 59), (2, 150), (3, 101),
             (4, 80), (4, 83), (4, 84), (5, 71), (6, 170), (6, 516), (6, 520), (7, 13),
             (8, 330), (9, 5), (10, 24), (10, 36), (10, 150), (11, 83), (12, 205), (13, 11),
             (101, 31), (101, 48), (101, 53), (102, 119), (102, 120), (102, 131),
             (102, 262), (103, 5), (103, 24), (103, 77), (103, 243), (104, 12), (105, 100),
             *sorted(case for case in FULL if case[1] > 0)),
    futures=((2, 3), (2, 15), (101, 7), (102, 13), (103, 120), (104, 25),
             *sorted((p, -d) for p, d in FULL if d < 0)),
    full=FULL,
    coded={"pols_if_at": ("BEF_DECR", "AFT_DECR"),
           "claims": ("DEATH", "LAPSE", "TRANSFER", "LUMPSUM", "COMMUTATION", "ANNUITY")},
    # t_conv is S's month and this model's, counted from two dates, and bfs_year S's year
    # and this model's; the calendar year of a restated row is the valuation date's; the
    # path labels are the moved paths' own (_own_paths).  The balances, the Zulage in flight
    # and the earnings are those where the frame opens, S's at its month 0 and a restated
    # row's at its own.  test_where_the_frame_opens_moves_with_it compares the first three.
    splice_exempt=frozenset({
        "t_conv", "bfs_year", "calendar_year", "income_id", "zulage_id", "scenario_id",
        "dk_pp_init", "surplus_pp_init", "guar_pp_init", "zulage_init_pp", "income_init"}),
    policy_years="k",
    # In the policy year under way the contributions, the Zulage and the charges are behind
    # the valuation date, and 0; the account and the guarantee are the balances after them;
    # and the two aggregates weigh the policies in force at that date.
    # test_the_policy_year_under_way_is_s_s_from_there_on compares each of them.
    year_exempt=frozenset({
        "income_ref", "zulage_entitlement_pp", "mindesteigenbeitrag_pp", "eigenbeitrag_pp",
        "eigenbeitrag_paid_pp", "zulage_granted_pp", "zulage_pp", "contrib_total_pp",
        "acq_charge_pp", "admin_charge_pp", "prem_to_av_pp", "guar_carve_out_pp", "dk_pp",
        "av_total_pp", "av_total_at", "int_credited", "guar_pp", "garantieluecke_pp"}),
    annual=frozenset({"result_cf_annual", "result_acct"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_death", "pols_lapse", "pols_transfer", "pols_commute", "pols_conv_init",
        "pols_conv", "pols_annuity_pay", "av_total_at", "int_credited", "exit_charge_pp",
        "premiums", "zulagen", "claims", "expenses", "commissions", "net_cf",
        "liability_cf"}),
    count_columns=("policy_count", "pols_conv_init"),
    valuation_clock=("calendar_year", "inflation_factor"),
    held=((FREQ, lambda t: t.assign(load=t["load"] + 0.04),
           ("prem_freq_load", ("eigenbeitrag_paid_pp", (3,)), ("premiums", (0,)))),
          ("expense_acq", 200.0, (("expenses", (0,)),)),
          ("expense_acq_rate", 0.03, (("expenses", (0,)),)),
          ("comm_rate_init", 0.03, (("commissions", (0,)),))),
    columns={
        "policy_count": (AMOUNT, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "issue_age": (YEARS, (-1,)),
        "rentenbeginn_age": (YEARS, (-1,)),
        "rentengarantie_years": (YEARS, (-1,)),
        "bfs_year": ("a whole number, -1 or more", (-2,)),
        "rechnungszins": ("a number from 0 to 0.1", (-0.001, 0.25)),
        "beitragssumme": ("a number above 0", (0.0, -1.0)),
        "contrib_fixed_pp": (AMOUNT, (-1.0,)),
        "contrib_ratio": ("a number from 0 to 10", (-0.5, 50.0, 100.0)),
        "contrib_extra_pp": (AMOUNT, (-1.0,)),
        "rider_prem_pp": (AMOUNT, (-1.0,)),
        "teilkapital_share": ("a number from 0 to 1", (-0.1, 30.0)),
        "rentenfaktor_guar": (
            "a number, 1 or more, in euros a month for 10 000 euros of capital",
            (0.0, 0.0029, 0.29)),
        "income_init": (AMOUNT, (-1.0,)),
        "dk_pp_init": ("a number", ()),
        "surplus_pp_init": ("a number", ()),
        "guar_pp_init": ("a number above 0", (0.0, -1.0)),
        "zulage_init_pp": (AMOUNT, (-1.0,)),
        "prem_freq_load_init": ("a number from 0.5 to 1.5", (0.0, 0.03, 3.0, 103.0)),
        "annuity_month_pp_init": ("a number above 0", (0.0, -1.0)),
        "pols_conv_init": (AMOUNT, (-0.5,)),
    },
    read_on={"contrib_fixed_pp": (5, 8), "beitragssumme": (2, 24),
             **dict.fromkeys(ACCOUNT_COLUMNS, (4, 14)),
             "annuity_month_pp_init": (21, 22), "pols_conv_init": (21, 23)},
    text_columns=TOTALS,                # numbers a blank is no fault in
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a Rentenbeginn at the age at issue", put(2, rentenbeginn_age=47),
         f"{FILE}: rentenbeginn_age must be above issue_age; it is not at point_id [2]"),
        *((name, put(label, bfs_year=year),
           f"{FILE}: {PAID_UP}; it is not at point_id [{label}]")
          for name, label, year in (("a contract that never paid", 1, 0),
                                    ("paid up in a year of the calendar", 17, 2023),
                                    ("paid up a year past the Rentenbeginn", 1, 21))),
        *((f"{column} on new business", put(2, **{column: 0.6}),
           f"{FILE}: {column} must be 0 {NOT_IN_FORCE}; it is not at point_id [2]")
          for column in (*ACCOUNT_COLUMNS, *TOTALS, *ANNUITY_COLUMNS)),
        *((f"{column} of {value!r} before the Rentenbeginn", put(20, **{column: value}),
           f"{FILE}: {column} must be 0 {NOT_PAST}; it is not at point_id [20]")
          for column in ANNUITY_COLUMNS for value in (0.6, -5.0, "x1")),
        *((f"no contribution on the {form} form", put(label, **{column: 0.0}),
           f"{FILE}: contrib_ratio, or contrib_fixed_pp on the fixed form, must be above "
           "0 on a policy with contributions still to come and a contrib_extra_pp of 0; it "
           f"is not at point_id [{label}]")
          for form, label, column in (("mindest", 1, "contrib_ratio"),
                                      ("fixed", 5, "contrib_fixed_pp"))),
        *((f"{state} without an account", put(label, dk_pp_init=0.0),
           f"{FILE}: dk_pp_init must be other than 0 on a policy in force up to its "
           f"Rentenbeginn; it is not at point_id [{label}]")
          for state, label in (("a saver in force", 3), ("a contract paid up", 17),
                               ("a policy on its Rentenbeginn", 20))),
        ("a surplus before any was credited", put(14, surplus_pp_init=1.0),
         f"{FILE}: surplus_pp_init must be 0 before the first anniversary, duration_mth "
         "12; it is not at point_id [14]"),
        ("fewer paid an annuity than live", put(21, pols_conv_init=0.7),
         f"{FILE}: pols_conv_init must be policy_count or more in the Rentengarantiezeit; "
         "it is not at point_id [21]"),
        *((f"{column} of {value!r}", put(1, **{column: value}),
           f"{FILE}: {column} must be {AMOUNT}; it is not at point_id [1]")
          for column in TOTALS for value in ("x1", -1.0)),
        ("a contribution form that is neither", put(5, contrib_form="flexibel"),
         f"{FILE}: contrib_form must be mindest or fixed; it is not at point_id [5]"),
        ("a payment frequency with no row", put(2, prem_freq="weekly"),
         f"{FREQ} has no row for the prem_freq of point_id [2]"),
        ("earnings with no path", put(3, income_id="flat30"),
         f"{INCOME} has no path for the income_id of point_id [3]"),
        ("Zulagen with no path", put(3, zulage_id="k3"),
         f"{ZULAGE} has no path for the zulage_id of point_id [3]"),
        ("a declaration with no path", put(3, scenario_id="high"),
         f"{RATES} has no path for the scenario_id of point_id [3]"),
    ),
    tables=(
        ("deaths without a rate column", MORT, lambda t: t.drop(columns="qx"),
         f"{MORT} has no qx column"),
        ("a death rate past 1", MORT, _cell("qx", math.nextafter(1.0, 2.0), 8),
         f"{MORT}: qx must be a number from 0 to 1; it is not on line [8]"),
        ("an age that is no whole number", MORT, _cell("age", 20.5, 6),
         f"{MORT}: age must be a whole number from 0 to 150; it is not on line [6]"),
        ("a gap in the ages", MORT, lambda t: t.drop(index=9),
         f"{MORT}: the ages must run without a gap or a repeat"),
        ("deaths that stop at 60", MORT, lambda t: t[t["age"] <= 60],
         f"point_id 1: {MORT} has no rate at age 61"),
        ("deaths that start at 30", MORT, lambda t: t[t["age"] >= 30],
         f"point_id 6: {MORT} has no rate at age 24"),
        ("annuitants without an improvement", ANNUITANTS,
         lambda t: t.drop(columns="improvement"),
         f"{ANNUITANTS} has no improvement column"),
        ("an annuitant's death rate below 0", ANNUITANTS, _cell("qx_base", -0.1, 3),
         f"{ANNUITANTS}: qx_base must be a number from 0 to 1; it is not on line [3]"),
        ("an improvement given in per cent", ANNUITANTS, _cell("improvement", 1.8, 4),
         f"{ANNUITANTS}: improvement must be a number from -0.5 to 0.5; it is not on line "
         "[4]"),
        ("an annuitant's age past 150", ANNUITANTS, _cell("age", 151, 5),
         f"{ANNUITANTS}: age must be a whole number from 0 to 150; it is not on line [5]"),
        ("an annuitant's age twice", ANNUITANTS, _cell("age", 55, 3),
         f"{ANNUITANTS}: the ages must run without a gap or a repeat"),
        ("annuitants that start at 68", ANNUITANTS, lambda t: t[t["age"] >= 68],
         f"point_id 1: {ANNUITANTS} has no rate at age 67"),
        ("annuitants that stop at 90", ANNUITANTS, lambda t: t[t["age"] <= 90],
         f"point_id 1: {ANNUITANTS} has no rate at age 91"),
        ("exits without a transfer rate", LAPSE, lambda t: t.drop(columns="transfer_rate"),
         f"{LAPSE} has no transfer_rate column"),
        ("a surrender rate past 1", LAPSE, _cell("lapse_rate", 1.01, 4),
         f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a transfer rate that is no number", LAPSE, _cell("transfer_rate", "x", 5),
         f"{LAPSE}: transfer_rate must be a number from 0 to 1; it is not on line [5]"),
        ("a year of exits missing", LAPSE, lambda t: t.drop(index=0),
         f"{LAPSE}: the durations must run from 1 without a gap or a repeat"),
        ("exits that stop at year 10", LAPSE, lambda t: t.head(10),
         f"point_id 1: {LAPSE} has no rates for contract year 11"),
        ("Zulagen without a bonus", ZULAGE, lambda t: t.drop(columns="bonus"),
         f"{ZULAGE} has no bonus column"),
        ("a blank Zulage path", ZULAGE, _cell("zulage_id", None, 9),
         f"{ZULAGE}: zulage_id must be given; it is not on line [9]"),
        ("children below 0", ZULAGE, _cell("n_kinder_post2008", -1, 3),
         f"{ZULAGE}: n_kinder_post2008 must be a number, 0 or more; it is not on line [3]"),
        ("a year of Zulagen missing", ZULAGE, lambda t: t.drop(index=2),
         f"{ZULAGE}: the years of k1_2010 must run from 0 without a gap or a repeat"),
        ("Zulagen that stop after ten years", ZULAGE, lambda t: t[t["t"] < 10],
         f"point_id 1: {ZULAGE} has no entitlement for year 10"),
        ("earnings without their column", INCOME, lambda t: t.drop(columns="income"),
         f"{INCOME} has no income column"),
        ("a blank path of earnings", INCOME, _cell("income_id", None, 3),
         f"{INCOME}: income_id must be given; it is not on line [3]"),
        ("earnings below 0", INCOME, _cell("income", -1.0, 4),
         f"{INCOME}: income must be a number, 0 or more; it is not on line [4]"),
        ("a year of earnings twice", INCOME, _cell("t", 0, 3),
         f"{INCOME}: the years of flat20 must run from 0 without a gap or a repeat"),
        ("earnings that stop after ten years", INCOME, lambda t: t[t["t"] < 10],
         f"point_id 1: {INCOME} has no earnings for year 10"),
        ("a declaration without its rate", RATES, lambda t: t.drop(columns="decl_rate"),
         f"{RATES} has no decl_rate column"),
        ("a blank scenario", RATES, _cell("scenario_id", None, 4),
         f"{RATES}: scenario_id must be given; it is not on line [4]"),
        ("a rate declared in per cent", RATES, _cell("decl_rate", 2.3, 5),
         f"{RATES}: decl_rate must be a number from 0 to 0.2; it is not on line [5]"),
        ("a year of declarations missing", RATES, lambda t: t.drop(index=1),
         f"{RATES}: the years of base must run from 0 without a gap or a repeat"),
        ("declarations that stop after ten years", RATES, lambda t: t[t["t"] < 10],
         f"point_id 1: {RATES} has no rate for year 10"),
        ("instalments without their load", FREQ, lambda t: t.drop(columns="load"),
         f"{FREQ} has no load column"),
        ("a payment frequency twice", FREQ, lambda t: pd.concat([t, t.head(1)]),
         f"{FREQ}: prem_freq must appear once; it does not at prem_freq ['annual']"),
        ("a surcharge given without its 1", FREQ, _cell("load", 0.03, 5),
         f"{FREQ}: load must be a number from 0.5 to 1.5; it is not at prem_freq "
         "['monthly']"),
    ),
    not_issued=(
        ("a saver under 16", 2, {"issue_age": 15},
         "issue_age 15 is below issue_age_min, 16"),
        ("a Rentenbeginn past the table", 2, {"rentenbeginn_age": 111},
         "rentenbeginn_age 111 is above omega_age, 110"),
        ("a Rentengarantiezeit past the table", 2, {"rentengarantie_years": 45},
         "the Rentengarantiezeit ends at age 112, after the mortality table, omega_age "
         "110"),
        *((f"a charge to come on a Beitragssumme of {value}", 1, {"beitragssumme": value},
           NO_SUM) for value in (0.0, None)),
        *((f"a Rentenfaktor {name}", 1, {"rentenfaktor_guar": value},
           "rentenfaktor_guar must be from a third of today's 27.95 to three times it, or "
           f"1 for none, in euros a month for 10 000 euros of capital, not {value}")
          for name, value in (("on 1,000 euros", 2.9), ("of a year", 348.0),
                              ("just under a third of today's", 9.31),
                              ("just over three times today's", 83.85))),
        ("in force past the table", 22, {"duration_mth": 768},
         "duration_mth 768 is at or past the end of the mortality table, policy month 768"),
    ),
    # New business; in force on an anniversary; in its first year; with a rider; paid up,
    # which will be commuted; about to be; an annuity inside its Rentengarantiezeit, past
    # it, and in the year it began in; and one to be issued.
    sampled=(2, 1, 14, 15, 17, 19, 21, 22, 23, 25),
    # Of the pols_conv_init a guarantee pays, a quarter less would be fewer than live.
    moves={"pols_conv_init": (21, 0.9)},
    diagnostics={
        "zulage_cum_pp_init": lambda p: p.zulage_cum_pp(p.y_start()),
        "pool_gefoerdert_pp_init": lambda p: p.pool_gefoerdert_pp(p.y_start()),
        "pool_ungefoerdert_pp_init": lambda p: p.pool_ungefoerdert_pp(p.y_start())},
    unread=(
        ("the running totals", 15, {}, _blank(*TOTALS)),
        ("a stated amount on the statutory minimum", 1, {}, _blank("contrib_fixed_pp")),
        ("a share of the minimum on a stated amount", 5, {}, _blank("contrib_ratio")),
        ("a payment frequency today's table lacks", 3, {}, {"prem_freq": "weekly"}),
        ("the Beitragssumme once its charge is taken", 16, {}, _blank("beitragssumme")),
        ("the terms of a contribution on a contract paid up", 17, {},
         {**_blank("contrib_form", "contrib_fixed_pp", "contrib_ratio", "contrib_extra_pp",
                   "income_id", "income_init", "prem_freq", "prem_freq_load_init"),
          "zulage_id": "k3"}),
        ("a contribution year's terms on the Rentenbeginn", 20, {},
         _blank("contrib_form", "contrib_fixed_pp", "contrib_ratio", "contrib_extra_pp",
                "rider_prem_pp", "income_id", "income_init", "zulage_id", "prem_freq",
                "prem_freq_load_init", "bfs_year", "rechnungszins", "scenario_id")),
        ("a saver's terms on an annuity in payment", 22, {},
         _blank("contrib_form", "contrib_fixed_pp", "contrib_ratio", "contrib_extra_pp",
                "rider_prem_pp", "income_id", "income_init", "zulage_id", "prem_freq",
                "bfs_year", "rechnungszins", "beitragssumme", "scenario_id",
                "teilkapital_share", "rentenfaktor_guar", *ACCOUNT_COLUMNS,
                "pols_conv_init")),
        ("the earnings of now on a policy to be issued in two years", 25, {},
         _blank("income_init")),
        ("an opening state on new business", 2, {},
         _blank(*ACCOUNT_COLUMNS, *TOTALS, *ANNUITY_COLUMNS)),
    ),
    past="the end of the mortality table",
    sizes=_sizes,
    extremes=_extremes,
    stale=("expense_maint", 60.0, "net_cf", (0,)),
)


@pytest.fixture(autouse=True)
def release_the_rows_a_test_has_compared(request):
    """Drop this model's rows of the splice once a test is done with them.

    The full grid compares more than a hundred, of up to 1,044 months.  S's points, which
    the rows share, stay.
    """
    yield
    if "spliced" in request.fixturenames:
        request.getfixturevalue("spliced").sec.Projection.clear_items()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The valuation date inside a policy year


def _path(key, name, **columns):
    """An edit of a path table that adds the path ``name``, each column's list its years
    from 0."""
    def edit(table):
        rows = pd.DataFrame({key: name, "t": range(len(next(iter(columns.values())))),
                             **columns})
        return pd.concat([table, rows], ignore_index=True)
    return edit


def test_the_lags_and_the_paths_run_from_the_valuation_date(tmp_path):
    """The two lags of the *Zulage* across a valuation date, in figures worked by hand.

    One contract, paying half its minimum, in force 17 months, in force 24, and issued 3 and
    14 months later.  It earned 30,000 in the year before the valuation date, and earns
    40,000, 50,000 and 60,000 in the three after it, in which it has no child, one and two,
    born before 2008; and 1 %, 2 % and 3 % are declared.

    The first contribution is struck on the 30,000: ``0.5 x (1,200 - 175) = 512.50``; the
    second on the 40,000 and the entitlement of a year later, ``0.5 x (1,600 - 360) =
    620``; the next ``0.5 x (2,000 - 545) = 727.50`` and, at the ceiling, ``0.5 x (2,100 -
    730) = 685``.  Each earns half its year's entitlement, credited a policy year later.
    What is credited on the first anniversary is the *Zulage* in flight, whatever the first
    contribution earns.  A contract issued 14 months on begins in the second year, and reads
    the 40,000 of the first.
    """
    rows = pd.concat([CASES.committed().loc[[14]]] * 4).assign(
        duration_mth=[17, 24, -3, -14], contrib_ratio=0.5, prem_freq="annual",
        income_id="steps", zulage_id="steps", scenario_id="steps", income_init=30000.0)
    rows = rows.set_axis(pd.RangeIndex(1, 5, name="point_id"))
    for label in (1, 2):
        rows = put(label, zulage_init_pp=123.45, prem_freq_load_init=1.04)(rows)
    for label in (3, 4):
        rows = put(label, **dict.fromkeys((*ACCOUNT_COLUMNS, *TOTALS), 0.0))(rows)
    years = range(60)
    edits = {INCOME: _path("income_id", "steps", income=[40000.0 + 10000.0 * t
                                                         for t in years]),
             ZULAGE: _path("zulage_id", "steps", unmittelbar=[1.0] * 60,
                           n_kinder_pre2008=[float(t) for t in years],
                           n_kinder_post2008=[0.0] * 60, bonus=[0.0] * 60),
             RATES: _path("scenario_id", "steps", decl_rate=[0.01 + 0.01 * min(t, 9)
                                                             for t in years])}
    own = (512.5, 620.0, 727.5, 685.0)
    earned = (87.5, 180.0, 272.5)
    cases_here = {1: (7, 2, own, (123.45, *earned), 1.04, (0.02, 0.03, 0.04)),
                  2: (0, 2, own, (123.45, *earned), 1.04, (0.01, 0.02, 0.03)),
                  3: (3, 0, own, (0.0, *earned), 1.0, (0.02, 0.03, 0.04)),
                  4: (14, 0, own[1:], (0.0, *earned[1:]), 1.0, (0.03, 0.04, 0.05))}
    with reading(CASES.inputs(tmp_path, rows, edits), "steps") as model:
        for label, (first, y0, paid, zulagen, load, declared) in cases_here.items():
            p = point(model, label)
            assert (p.y_next(), p.t_year(y0)) == (y0, first)
            for n, (due, zulage) in enumerate(zip(paid, zulagen)):
                t = first + 12 * n
                assert p.premiums(t) == pytest.approx(due * load * p.pols_if(t), rel=1e-14)
                assert p.zulagen(t) == pytest.approx(zulage * p.pols_if(t), rel=1e-14)
                assert p.premiums(t + 1) == p.zulagen(t + 1) == 0.0
            for n, rate in enumerate(declared):
                assert p.decl_rate(y0 + n) == pytest.approx(rate, rel=1e-14), (label, n)
        p = point(model, 1)
        assert all(p.premiums(t) == p.zulagen(t) == 0.0 for t in range(7))
        assert (p.y_start(), p.decl_rate(1)) == (1, 0.01)
        assert p.int_credited_pp(1) == pytest.approx(
            0.01 * (p.dk_pp_init() + p.surplus_pp_init()), rel=1e-14)


def test_a_policy_due_after_the_turn_of_the_year_takes_paths_that_begin_with_it(tmp_path):
    """The years of the paths run from the valuation date, and are the calendar's on a
    1 January alone.  On a 1 July a contribution due in September reads the row that one due
    the February after it reads.

    Valued on 1 July 2027, *Kindergeld* ending with 2027 and the earnings rising by 1,000 a
    year from the 42,000 of 2026 and 2027, both are struck on 475 of *Zulage*: ``4 % x
    42,000 - 475 = 1,205``.  The second falls due in 2028, which grants 175, and is ``1,680
    - 175 = 1,505``.  On paths that begin with 2028 it is; the one after it is struck on the
    43,000 of 2028, ``1,720 - 175 = 1,545``; and the interest credited in January 2028 is
    that year's 3 %, and not the 2 % of 2027.
    """
    due = CASES.committed().loc[[1]].assign(income_init=42000.0)
    rows = pd.concat([
        due.assign(duration_mth=mth, **dict.fromkeys(
            ("income_id", "zulage_id", "scenario_id"), f"from_{first}"))
        for mth, first in ((34, 2027), (29, 2027), (29, 2028))])
    rows = rows.set_axis(pd.RangeIndex(1, 4, name="point_id"))

    def paths(key, **by_year):
        def edit(table):
            for first in (2027, 2028):
                table = _path(key, f"from_{first}", **{
                    column: [value(first + n) for n in range(60)]
                    for column, value in by_year.items()})(table)
            return table
        return edit

    edits = {INCOME: paths("income_id", income=lambda year: 1000.0 * (year - 1985)),
             ZULAGE: paths("zulage_id", unmittelbar=lambda year: 1.0,
                           n_kinder_pre2008=lambda year: 0.0,
                           n_kinder_post2008=lambda year: float(year <= 2027),
                           bonus=lambda year: 0.0),
             RATES: paths("scenario_id",
                          decl_rate=lambda year: 0.02 if year < 2028 else 0.03)}
    with reading(CASES.inputs(tmp_path, rows, edits), "july") as model:
        found = {}
        for label in rows.index:
            p = point(model, label)
            y = p.y_next()
            found[label] = (p.t_year(y), p.zulage_entitlement_pp(y), p.eigenbeitrag_pp(y),
                            p.eigenbeitrag_pp(y + 1), p.decl_rate(y - 1))
    assert found == {1: (2, 475.0, 1205.0, 1505.0, 0.02),
                     2: (7, 475.0, 1205.0, 1505.0, 0.02),
                     3: (7, 175.0, 1505.0, 1545.0, 0.03)}


def test_the_policy_year_under_way_is_s_s_from_there_on(spliced):
    """In the policy year under way each cell the splice leaves, :attr:`Cases.year_exempt`,
    is 0 where its event is past, and otherwise S's once that year's opening events are.

    The balances are S's after its contributions and charges, whose interest is S's whole;
    the guarantee is S's of the year after; and the two aggregates weigh the policies in
    force at the valuation date.  The *Zulage* in flight is the one S's year has earned.
    """
    seen = 0
    for key, label in enumerate(spliced.table.index):
        p, d = projection(spliced.sec, key), int(spliced.table.at[label, "source_mth"])
        y = p.y_start()
        if p.y_next() == y:
            continue
        s, k = spliced.s_point(spliced.ids[spliced.table.at[label, "source_policy_id"]]), (
            d // 12)
        kept, count = not p.is_converted(), p.pols_if(0)
        account = s.dk_pp(k) + s.prem_to_av_pp(k) if kept else 0.0
        total = account + (s.surplus_acct_pp(k) if kept else 0.0)
        after = s.av_total_pp(k + 1) if kept else 0.0
        interest = s.int_credited_pp(k) if kept else 0.0
        want = {**dict.fromkeys(
            ("income_ref", "zulage_entitlement_pp", "mindesteigenbeitrag_pp",
             "eigenbeitrag_pp", "eigenbeitrag_paid_pp", "zulage_granted_pp", "zulage_pp",
             "contrib_total_pp", "acq_charge_pp", "admin_charge_pp", "prem_to_av_pp",
             "guar_carve_out_pp"), 0.0),
                "dk_pp": account, "av_total_pp": total, "guar_pp": s.guar_pp(k + 1),
                "garantieluecke_pp": max(s.guar_pp(k + 1) - total, 0.0),
                "int_credited": interest * count,
                "av_total_at": (total * count, total * count, after * count)}
        assert set(want) == CASES.year_exempt
        for name, value in want.items():
            if name == "av_total_at":
                got = [p.av_total_at(y, at) for at in (p.BEF_PREM, p.AFT_PREM, p.AFT_INT)]
                assert all(map(close, got, value)), (label, name, got, value)
                continue
            assert close(p.cells[name](y), value), (label, name, p.cells[name](y), value)
        if kept:
            assert close(p.zulage_init_pp(), s.zulage_granted_pp(k)), label
        seen += 1
        del p, spliced.sec.Projection[key]
    assert seen >= 20


def test_where_the_frame_opens_moves_with_it(spliced):
    """The three cells the splice leaves because the two frames open at two dates: the
    *Rentenbeginn* is as many months nearer as the row is older, a *Beitragsfreistellung* is
    a policy year here and a projection year in S, and the calendar is that of the valuation
    date, whichever it is."""
    paid_up = 0
    for key, label in enumerate(spliced.table.index):
        p, row = projection(spliced.sec, key), spliced.table.loc[label]
        s = spliced.s_point(spliced.ids[row["source_policy_id"]])
        d, before = row["source_mth"], row["duration_mth"] - row["source_mth"]
        assert p.t_conv() == s.t_conv() - d, label
        assert before == 12 * s.duration_init(), label
        if s.bfs_year() < 0:
            assert p.bfs_year() == -1, label
        else:
            paid_up += 1
            assert p.bfs_year() == s.bfs_year() + s.duration_init(), label
        assert [p.calendar_year(t) for t in (0, 11, 12, 500)] == [2027, 2027, 2028, 2068]
        del p, spliced.sec.Projection[key]
    assert paid_up >= 8


def test_s_s_points_in_force_are_its_points_here():
    """Every point of S's, on the tables as they ship, is its twin here, in every cell and
    in both annual reports, whose rows are numbered from issue here and from the valuation
    date in S: where the expenses do not inflate.

    T1 compares the one point S issues at the valuation date.  The splice levels the
    annuitants' improvement, and this does not.  Where the expenses do inflate, S's
    maintenance is as many years ahead as the policy is old, and nothing else differs.
    """
    level = {"expense_infl": 0.0}
    with (reading(model_path(CASES.twin), "level", level) as theirs,
          reading(model_path(SEC), "level", level) as mine):
        for label in theirs.Data.model_point_table().index:
            s, p = projection(theirs, label), point(mine, label)
            years = s.duration_init()
            assert p.duration_mth_init() == 12 * years
            assert frame_mismatches(s.result_cf(), p.result_cf()) == [], label
            more = CASES.annual | {"policy_id"}
            assert CASES.twin_faults(s, p, 0, more) == [], label
            for name in sorted(CASES.annual):
                want, got = s.cells[name](), p.cells[name]()
                assert list(got.index) == [k + years for k in want.index], (label, name)
                assert list(got.columns) == list(want.columns)
                pd.testing.assert_frame_equal(
                    got.set_axis(want.index), want, check_dtype=False, rtol=1e-10,
                    atol=1e-10)
            for name in ("dk_pp_init", "surplus_pp_init", "guar_pp_init", "zulage_init_pp",
                         "income_init", "income_id", "zulage_id", "scenario_id", "t_conv"):
                assert p.cells[name]() == s.cells[name](), (label, name)
            del s, p, theirs.Projection[label]
            mine.Projection.clear_all()
    with (reading(model_path(CASES.twin), "inflated") as theirs,
          reading(model_path(SEC), "inflated") as mine):
        for label in (1, 3):
            s, p = projection(theirs, label), point(mine, label)
            years = s.duration_init()
            want, got = s.result_cf(), p.result_cf()
            flows = ["expenses", "net_cf", "liability_cf"]
            assert frame_mismatches(want.drop(columns=flows), got.drop(columns=flows)) == []
            for t in (0, 11, 12, s.t_conv() - 1, s.t_conv(), s.t_conv() + 500):
                ahead = (1.02 ** (t // 12 + years) - 1.02 ** (t // 12)) * (
                    30.0 / 12.0 * got["pols_if"].iloc[t] * (t < s.t_conv()))
                assert want["expenses"].iloc[t] - got["expenses"].iloc[t] == pytest.approx(
                    ahead, rel=1e-9, abs=1e-12), (label, t)
                assert (ahead > 0.0) == (t < s.t_conv())


def test_the_columns_of_a_year_under_way_hold_its_contributions(sec_model):
    """Point 14 is five months old: its first contribution, that year's charges and the
    guarantee they built are in its columns, in figures worked by hand.

    ``4 % x 42,000 - 475 = 1,205`` was paid, 168 of acquisition charge and ``4 % x 1,205 +
    12 = 60.20`` of administration charge were taken, and 475 of *Zulage* are earned.  The
    next contribution falls due in month 7, when the *Zulage* is credited; and a death
    before then is paid the account with the whole year's interest, 2.3 %.
    """
    p = point(sec_model, 14)
    assert (p.y_start(), p.y_next(), p.t_year(1)) == (0, 1, 7)
    assert p.dk_pp(0) == 976.8 and p.surplus_acct_pp(0) == 0.0 and p.guar_pp(0) == 1205.0
    assert p.contrib_total_pp(0) == p.acq_charge_pp(0) == p.admin_charge_pp(0) == 0.0
    assert [t for t in range(24) if p.premiums(t) > 0.0] == [7, 19]
    assert p.premiums(7) == pytest.approx(1205.0 * p.pols_if(7), rel=1e-14)
    assert p.zulagen(7) == pytest.approx(475.0 * p.pols_if(7), rel=1e-14)
    assert p.db_pp(0) == pytest.approx(1.023 * 976.8, rel=1e-14)
    assert p.dk_pp(1) == pytest.approx(1.0025 * 976.8, rel=1e-14)
    assert p.surplus_acct_pp(1) == pytest.approx(0.0205 * 976.8, rel=1e-14)
    assert p.guar_pp(2) == pytest.approx(2 * 1205.0 + 475.0, rel=1e-14)


def _before_the_close(rows, declared):
    """``rows``, whose month 0 opens a policy year, given one month fewer: the interest of
    the year before, at the rate ``declared``, is taken back out of the two accounts."""
    dk = rows["dk_pp_init"] / (1.0 + rows["rechnungszins"])
    total = (rows["dk_pp_init"] + rows["surplus_pp_init"]) / (1.0 + declared)
    return rows.assign(duration_mth=rows["duration_mth"] - 1, dk_pp_init=dk,
                       surplus_pp_init=(total - dk).where(rows["duration_mth"] > 12, 0.0))


def test_less_than_a_month_before_an_anniversary_month_0_is_the_anniversary(tmp_path):
    """Two weeks before an anniversary a multiple of 12 months has begun, as on it: month 0
    is the anniversary's, and the accounts hold the interest of the year before, which on
    the valuation date is still to be made and which no month makes.

    The same policy given one month fewer, with the balances before the close, is credited
    that interest in month 0, and is the same contract from month 1 on, in every cash flow:
    the contract of point 14, whose first year earns 22.4664 on 976.80; points 1 and 9,
    three years in force, the second with a rider; point 3, nine years, paying monthly;
    point 1 paid up; and point 20, less than a month before its *Rentenbeginn*, whose
    annuity is struck in month 0, or in month 1, and is in no column yet.  A multiple of 12
    with the balances before the close loses the interest for good.
    """
    table = CASES.committed()
    first = put(14, duration_mth=12, dk_pp_init=979.242, surplus_pp_init=20.0244)(table)
    due = pd.concat([first.loc[[14]], table.loc[[1, 9, 3]],
                     put(1, bfs_year=2)(table).loc[[1]], table.loc[[20]]])
    fewer = _before_the_close(due, 0.023)
    assert fewer["dk_pp_init"].iloc[0] == pytest.approx(976.80, rel=1e-14)
    n, lost = len(due), fewer.assign(duration_mth=due["duration_mth"])
    rows = pd.concat([due, fewer, lost]).set_axis(
        pd.RangeIndex(1, 3 * n + 1, name="point_id"))
    level = {ANNUITANTS: lambda t: t.assign(improvement=0.0)}
    with reading(CASES.inputs(tmp_path, rows, level), "anniversary",
                 {"expense_infl": 0.0}) as model:
        for label in range(1, n + 1):
            p, q, short = (point(model, label + n * k) for k in range(3))
            y = p.duration_mth_init() // 12
            assert (p.y_start(), p.y_next(), p.t_year(y)) == (y, y, 0), label
            assert (q.y_start(), q.y_next(), q.t_year(y)) == (y - 1, y, 1), label
            interest = q.int_credited_pp(y - 1)
            assert interest == pytest.approx(0.023 * q.av_total_pp(y - 1), rel=1e-14)
            assert p.int_credited_pp(y - 1) == short.int_credited_pp(y - 1) == 0.0
            assert close(p.av_total_pp(y), q.av_total_pp(y - 1) + interest, 1e-13), label
            assert close(p.av_total_pp(y), short.av_total_pp(y) + interest, 1e-13), label
            stay = q.pols_if(1) / q.pols_if(0)
            assert frame_mismatches(q.result_cf() / stay, p.result_cf(), t_offset=1) == []
            assert p.t_conv() == q.t_conv() - 1
            paid = [m.annuity_month_pp() + m.commutation_pp() for m in (p, q, short)]
            assert close(*paid[:2], 1e-13) and paid[2] < paid[0] * (1.0 - 1e-4), label
            if label == 1:
                assert interest == pytest.approx(22.4664, rel=1e-14)
        assert (p.t_conv(), p.annuity_month_pp_init()) == (0, 0.0)
        assert p.claims(0, p.ANNUITY) > 0.0 == q.claims(0, q.ANNUITY)


def test_a_monthly_payer_s_year_is_collected_once_as_it_opens(s_model, sec_model):
    """Point 16 pays monthly and is five months into its eighteenth year.  Its account holds
    that year's 1,793.39 whole, seven instalments of which are still due and in no month:
    the next premium is the whole of the nineteenth year's, its surcharge with it."""
    s, p = projection(s_model, 3), point(sec_model, 16)
    assert (p.prem_freq(), p.duration_mth_init(), p.y_next()) == ("monthly", 209, 18)
    year, zulage = s.eigenbeitrag_pp(8), 175.0
    assert [round(year, 2), round(7 * year / 12, 2)] == [1793.39, 1046.14]
    assert p.dk_pp_init() == pytest.approx(
        s.dk_pp(8) + 0.96 * (year + zulage) - 12.0, rel=1e-11)
    collected = [t for t in range(p.proj_len()) if p.premiums(t)]
    assert collected == list(range(7, p.t_conv(), 12))
    assert p.premiums(7) == pytest.approx(
        1.03 * p.eigenbeitrag_pp(18) * p.pols_if(7), rel=1e-14)


# ---------------------------------------------------------------------------
# What of today reaches a policy in force


def test_the_annuitants_mortality_improves_to_the_calendar_year(sec_model):
    """The annuitants' rates and the annuity factor on the tables as they ship, worked from
    the file: the age steps on the policy anniversary, and the year the rate is improved to
    on the anniversary of the valuation date.

    The splice levels the improvement, because S, whose points all stand on an anniversary,
    steps both at once.  Point 21 is ten months into a policy year, so its age steps in
    month 2 and its calendar in month 12.
    """
    table = pd.read_csv(CASES.folder / ANNUITANTS, index_col="age")
    def rate(x, j):
        if x >= 110:
            return 1.0
        return table.at[x, "qx_base"] * (1.0 - table.at[x, "improvement"]) ** j
    for label in (14, 21, 23, 25):
        p = point(sec_model, label)
        begins = max(p.t_conv(), 0)
        for t in range(begins, p.proj_len()):
            x, j = 47 + (p.duration_mth_init() + t) // 12, t // 12
            x = x if label != 23 else x - 24
            assert p.mort_rate(t) == pytest.approx(min(1.15 * rate(x, j), 1.0), rel=1e-12)
        if p.is_converted():
            assert p.ann_factor() == 0.0
            continue
        alive, factor, j = 1.0, 0.0, p.t_conv() // 12
        for k in range(44):
            factor += alive * 1.01 ** -k
            alive *= 1.0 - rate(67 + k, j + k)
        assert p.ann_factor() == pytest.approx(factor - 11.0 / 24.0, rel=1e-12), label
    p = point(sec_model, 21)
    assert [p.age(t) for t in (0, 1, 2, 12, 13, 14)] == [70, 70, 71, 71, 71, 72]
    assert len({p.mort_rate(t) for t in range(2)}) == 1
    assert p.mort_rate(1) < p.mort_rate(2) == p.mort_rate(11) > p.mort_rate(12)


def test_today_s_payout_basis_strikes_a_conversion_ahead_and_none_behind(tmp_path):
    """The *Rentenfaktor*, the additions at the *Rentenbeginn*, the cap on the
    *Teilkapital*, the commutation test and the annuitants' table are today's: each moves
    the annuity a saver will draw and no flow before it, and no annuity in payment, however
    small it is.

    Point 14 guarantees no *Rentenfaktor*, which is stated as 1, so that today's strikes its
    annuity.
    """
    table = put(14, rentenfaktor_guar=1.0)(CASES.committed())
    lighter = {ANNUITANTS: lambda t: t.assign(qx_base=0.8 * t["qx_base"])}
    today = [{"annuity_rechnungszins": 0.02}, {"rentenfaktor_margin": 0.1},
             {"woolhouse": 0.4}, {"slueb_rate": 0.05}, {"bewres_rate": 0.05},
             {"teilkapital_cap": 0.1}, {"kleinbetrag_threshold_mth": 1000.0}, lighter]
    paid = (21, 22, 23)
    with reading(CASES.inputs(tmp_path / "was", table), "was") as was:
        saver = point(was, 14)
        begins, before = saver.t_conv(), saver.result_cf()
        for i, change in enumerate(today):
            refs = {} if change is lighter else change
            folder = CASES.inputs(tmp_path / str(i), table,
                                  change if change is lighter else None)
            with reading(folder, "today", refs) as now:
                for label in paid:
                    p, q = point(was, label), point(now, label)
                    assert q.annuity_month_pp() == p.annuity_month_pp() > 0.0
                    assert not q.is_kleinbetrag() and q.teilkapital_pp() == 0.0
                    assert q.result_cf().equals(p.result_cf()) is bool(refs), label
                q = point(now, 14)
                assert q.annuity_month_pp() != saver.annuity_month_pp(), change
                assert q.result_cf().iloc[:begins].equals(before.iloc[:begins]), change
                assert q.is_kleinbetrag() is ("kleinbetrag_threshold_mth" in refs)
                assert (q.claims(begins, q.COMMUTATION) > 0.0) is q.is_kleinbetrag()


# What an input of today moves: a saver's cash flows, those of a contract paid up for years,
# and those of an annuity in payment.  None of them, the last: new business alone.
WHILE_PAYING = {
    "grundzulage", "kinderzulage_pre2008", "kinderzulage_post2008",
    "berufseinsteiger_bonus", "mindest_rate", "foerder_ceiling", "sockelbeitrag", "income",
    "unmittelbar", "n_kinder_pre2008", "n_kinder_post2008", "bonus", "acq_charge_rate",
    "acq_charge_years", "admin_charge_prem_rate", "comm_rate_renew"}
BEFORE_THE_RENTENBEGINN = {
    "admin_charge_fixed", "decl_rate", "qx", "mort_be_factor", "lapse_rate",
    "transfer_rate", "stornoabzug_rate", "transfer_charge", "expense_maint", "expense_infl",
    "guar_carve_out_cap", "slueb_rate", "bewres_rate", "teilkapital_cap",
    "kleinbetrag_threshold_mth", "rentenfaktor_margin", "annuity_rechnungszins",
    "woolhouse"}
TO_THE_END = {"valuation_year", "annuity_base_year", "qx_base", "improvement",
              "annuity_mort_be_factor", "expense_annuity", "expense_claim", "omega_age"}
NEW_BUSINESS = {"load", "expense_acq", "expense_acq_rate", "comm_rate_init"}


def test_what_of_today_reaches_a_policy_in_force(tmp_path):
    """Every number of the tariff and of the basis, each Reference and each column of a
    table, moved by itself: it reaches the policies the page says, and no other.

    A saver of 17 months who pays for a rider, on accounts whose annuity is past the
    commutation threshold and is struck by today's *Rentenfaktor*; the same contract paid up
    after its fifth year, its last *Zulage* credited and its last charge taken; its annuity,
    seven months in payment; and the contract as new business.
    """
    files = {"mort_accum_file": (MORT, ["qx"]),
             "annuity_mort_file": (ANNUITANTS, ["qx_base", "improvement"]),
             "lapse_file": (LAPSE, ["lapse_rate", "transfer_rate"]),
             "zulage_file": (ZULAGE, ["unmittelbar", "n_kinder_pre2008",
                                      "n_kinder_post2008", "bonus"]),
             "income_file": (INCOME, ["income"]), "surplus_file": (RATES, ["decl_rate"]),
             "freq_loading_file": (FREQ, ["load"])}
    def other(column, values):
        if column in ("unmittelbar", "bonus"):
            return 1 - values
        if column in ("n_kinder_pre2008", "n_kinder_post2008"):
            return values + 1
        if column in ("income", "load"):
            return 1.02 * values
        return (1.1 * values).clip(upper=1.0)
    moved = {"acq_charge_years": 4.0, "valuation_year": 2032.0, "annuity_base_year": 2022.0,
             "foerder_ceiling": 1000.0, "sockelbeitrag": 3000.0, "teilkapital_cap": 0.2,
             "guar_carve_out_cap": 0.1, "kleinbetrag_threshold_mth": 1000.0,
             "woolhouse": 0.3, "rentenfaktor_margin": 0.2, "omega_age": 67}
    terms = dict(
        issue_age=57, rentenbeginn_age=62, rentengarantie_years=2, contrib_form="mindest",
        contrib_ratio=1.0, contrib_fixed_pp=0.0, rider_prem_pp=400.0, zulage_id="k2_mixed",
        prem_freq="monthly", rentenfaktor_guar=1.0, surplus_pp_init=500.0,
        dk_pp_init=40000.0, guar_pp_init=30000.0, zulage_init_pp=475.0,
        prem_freq_load_init=1.03)
    none = dict.fromkeys((*ACCOUNT_COLUMNS, *TOTALS), 0.0)
    states = {1: dict(duration_mth=0, **none), 2: dict(duration_mth=17),
              3: dict(issue_age=55, duration_mth=65, bfs_year=5, zulage_init_pp=0.0),
              4: dict(duration_mth=67, annuity_month_pp_init=80.0, pols_conv_init=1.0)}
    rows = pd.concat([CASES.committed().loc[[1]].assign(**{**terms, **values})
                      for values in states.values()]).set_axis(
                          pd.Index(list(states), name="point_id"))
    folder = CASES.inputs(tmp_path, rows, {ZULAGE: _uneven_zulage})
    reached = {}
    with reading(folder, "today", {"omega_age": 66}) as model:
        def flows(*labels):
            return {label: point(model, label).result_cf() for label in labels}
        base = flows(*states)
        changes = [(name, model.Projection, name, moved.get(name, 1.5 * value))
                   for name, value in model.Projection.refs.items()
                   if name in moved or isinstance(value, float) and name != "roll_fwd_tol"]
        for ref, (file, columns) in files.items():
            table = pd.read_csv(folder.parent / file)
            for column in columns:
                table.assign(**{column: other(column, table[column])}).to_csv(
                    folder.parent / f"{column}.csv", index=False)
                changes.append((column, model.Data, ref, f"{column}.csv"))
        for name, space, ref, value in changes:
            shipped = getattr(space, ref)
            setattr(space, ref, value)
            now = flows(*states)
            reached[name] = {label for label in states
                             if not now[label].equals(base[label])}
            setattr(space, ref, shipped)
    want = {**dict.fromkeys(WHILE_PAYING, {1, 2}),
            **dict.fromkeys(BEFORE_THE_RENTENBEGINN, {1, 2, 3}),
            **dict.fromkeys(TO_THE_END, {1, 2, 3, 4}), **dict.fromkeys(NEW_BUSINESS, {1})}
    assert set(reached) == set(want)
    wrong = {name: labels for name, labels in reached.items() if labels != want[name]}
    assert not wrong, wrong


def test_a_new_surcharge_moves_no_cash_flow_of_a_policy_in_force(tmp_path, sec_model):
    """*freq_loading.csv* prices new business: a policy in force keeps its own tariff's
    multiplier, in every flow."""
    dearer = {FREQ: lambda t: t.assign(load=t["load"] + 0.1)}
    with reading(CASES.inputs(tmp_path, edits=dearer), "dearer") as model:
        for label in CASES.sampled:
            now, was = (point(m, label).result_cf() for m in (model, sec_model))
            assert now.equals(was) is (point(sec_model, label).duration_mth_init() > 0)


def test_the_guarantee_is_paid_on_where_the_annuitant_has_died(tmp_path):
    """An extract holds annuities whose annuitant is dead and whose *Rentengarantiezeit*
    runs on: no policy in force, and an annuity to pay until it ends, ten years after the
    *Rentenbeginn* at policy month 240: month 74 of point 21's frame."""
    rows = put(21, policy_count=0.0, pols_conv_init=1.0)(CASES.committed().loc[[21]])
    with reading(CASES.inputs(tmp_path, rows), "dead") as model:
        p = point(model, 21)
        df = p.result_cf()
        assert (df["pols_if"] == 0.0).all()
        assert (df["pols_annuity_pay"] == [1.0] * 74 + [0.0] * (len(df) - 74)).all()
        assert (df["claims_annuity"].iloc[:74] == p.annuity_month_pp_init()).all()
        assert (df["expenses"].iloc[:74] == 2.0).all()
        assert (df.iloc[74:] == 0.0).all().all()
        assert all(p.cells[name]() is True for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))


def test_a_column_is_asked_for_to_the_last_month_it_is_read_in(tmp_path):
    """Each limit ``Data.model_point_rows`` draws, on either side of it: in the last month a
    column is read a blank is refused by name, and in the month after it runs, and gives
    the flows the column's value gives.

    The last contribution falls due a year before the *Rentenbeginn*, or before the
    *Beitragsfreistellung*; the last interest is credited in the month before the
    *Rentenbeginn*; the accounts are converted on it; a guarantee of ten years pays its last
    instalment 119 months after it; a policy issued within a year of the valuation date pays
    its first contribution on the earnings of the year before; and the last fifth of the
    acquisition charge is taken on the fourth anniversary, or on a *Rentenbeginn* before it.
    """
    table = CASES.committed()
    limits = (("contrib_ratio", 18, 108, 109), ("contrib_ratio", 17, 36, 37),
              ("rider_prem_pp", 18, 108, 109), ("rechnungszins", 18, 119, 120),
              ("scenario_id", 18, 119, 120), ("dk_pp_init", 18, 120, 121),
              ("pols_conv_init", 21, 359, 360), ("income_init", 24, -11, -12),
              ("beitragssumme", 18, 48, 49), ("beitragssumme", 13, 24, 25))
    def row(label, month):
        past = month in (25, 121)
        paid = dict(annuity_month_pp_init=50.0, pols_conv_init=1.0) if past else {}
        return table.loc[[label]].assign(duration_mth=month, **paid)
    for column, label, read, _ in limits:
        rows = row(label, read).assign(**{column: None})
        with reading(CASES.inputs(tmp_path / f"{column}{read}", rows), "read") as model:
            text = f"{RATES} has no path for the scenario_id of point_id [{label}]"
            if column == "beitragssumme":
                text = f"point_id {label}: {NO_SUM}"
            elif column in CASES.columns:
                text = (f"{FILE}: {column} must be {CASES.columns[column][0]}; it is not "
                        f"at point_id [{label}]")
            found = raised(lambda: point(model, label).result_cf())
            assert found == f"ValueError: {text}", (column, read)
    after = [(column, row(label, month)) for column, label, _, month in limits]
    given, blank = (
        pd.concat(rows).set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
        for rows in ([r for _, r in after],
                     [r.assign(**{column: None}) for column, r in after]))
    with (reading(CASES.inputs(tmp_path / "given", given), "given") as full,
          reading(CASES.inputs(tmp_path / "blank", blank), "blank") as bare):
        for label, limit in enumerate(limits, 1):
            assert point(bare, label).result_cf().equals(point(full, label).result_cf()), (
                limit)


def test_a_number_nothing_reads_is_handed_on_as_it_is_given(tmp_path):
    """What a point is not asked for comes back as the file holds it, in its column's range
    or not, so that nothing that reads it takes a 0 for it; a blank, a text and an infinity
    as 0, and ``bfs_year`` as -1.  None of it moves a flow of its point."""
    given = {17: {"contrib_ratio": -3.0, "contrib_extra_pp": -1.0, "income_init": -7.0,
                  "beitragssumme": -1.0, "contrib_fixed_pp": None},
             21: {"bfs_year": 2.5, "rechnungszins": 0.25, "dk_pp_init": "x1"},
             22: {"guar_pp_init": 9.99e14, "rechnungszins": 0.25, "teilkapital_share": 30.0,
                  "rentenfaktor_guar": 0.29, "bfs_year": -7, "pols_conv_init": -2.0,
                  "surplus_pp_init": "inf", "beitragssumme": None}}
    table = committed = CASES.committed().loc[list(given)]
    for label, values in given.items():
        table = put(label, **values)(table)
    with (reading(CASES.inputs(tmp_path / "was", committed), "was") as was,
          reading(CASES.inputs(tmp_path / "odd", table), "odd") as now):
        read = now.Data.model_point_table()
        for label, values in given.items():
            for column, value in values.items():
                if column == "bfs_year":
                    want = -1 if value == 2.5 else value
                else:
                    want = value if isinstance(value, float) else 0.0
                assert read.at[label, column] == want, (label, column)
            assert point(now, label).result_cf().equals(point(was, label).result_cf())
        assert point(now, 22).guar_pp(50) == 9.99e14


def test_two_counts_an_extract_has_rounded_apart_are_taken(tmp_path):
    """The policies a running guarantee pays may be 1 % fewer than those in force, and are
    paid as given; any fewer, and the point is refused by name."""
    def rows(paid):
        return put(21, policy_count=100.0, pols_conv_init=paid)(CASES.committed().loc[[21]])
    with reading(CASES.inputs(tmp_path / "rounded", rows(99.0)), "rounded") as model:
        p = point(model, 21)
        assert (p.pols_if(0), p.pols_annuity_pay(0), p.pols_annuity_pay(73)) == (
            100.0, 99.0, 99.0)
        assert p.pols_annuity_pay(74) == p.pols_if(74) < 99.0
        assert all(p.cells[name]() is True for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))
    with reading(CASES.inputs(tmp_path / "short", rows(98.99)), "short") as model:
        assert raised(point, model, 21) == (
            f"ValueError: {FILE}: pols_conv_init must be policy_count or more in the "
            "Rentengarantiezeit; it is not at point_id [21]")


# ---------------------------------------------------------------------------
# What an extract states another way


def test_a_rider_lowers_the_guarantee_by_its_premium_and_0_leaves_it_whole(tmp_path):
    """§ 1 Abs. 1 Satz 1 Nr. 3 AltZertG guarantees all contributions, a rider's premium
    among them, less that premium up to a fifth of them all.  The model, as S, guarantees
    the contributions without it, less the same, and so lacks the whole premium of a year.

    Point 9 pays 625 and is credited 175 in each of its seventeen years to come, and a last
    175, on 3,400 guaranteed.  Of a rider of 400 the statute carves out 240 and adds 960 a
    year, to 19,895; the model adds 560, to 13,095.  A ``rider_prem_pp`` of 0 adds 800, the
    statute's for a rider of 160 or of 200, the fifth itself, and 160 a year too little for
    one of 400: seventeen times that in ``guar_pp_init`` gives the statute's.  On the low
    path the account buys less than that: S pays it off in one sum.

    The *Mindesteigenbeitrag* is tested on the contribution without the rider: 465 beside a
    rider of 160 draw 465 / 625 of the 175.
    """
    opened, years = 3400.0, 17

    def statute(rider):
        every = 625.0 + 175.0 + rider
        return opened + years * (every - min(rider, 0.2 * every)) + 175.0

    was = CASES.committed().loc[[9]].assign(scenario_id="low")
    rows = pd.concat(
        [was.assign(rider_prem_pp=rider) for rider in (400.0, 200.0, 160.0, 0.0)]
        + [was.assign(rider_prem_pp=0.0, guar_pp_init=opened + years * 160.0),
           was.assign(rider_prem_pp=160.0, contrib_fixed_pp=465.0)])
    rows = rows.set_axis(pd.RangeIndex(1, 7, name="point_id"))
    with reading(CASES.inputs(tmp_path, rows), "rider") as model:
        p = {label: point(model, label) for label in rows.index}
        held = {label: q.guar_pp(q.y_conv() + 1) for label, q in p.items()}
        assert [statute(rider) for rider in (400.0, 200.0, 160.0)] == [
            19895.0, 17175.0, 17175.0]
        for label, rider in ((1, 400.0), (2, 200.0), (3, 160.0)):
            assert held[label] == pytest.approx(statute(rider) - years * rider, rel=1e-14)
        assert [held[label] for label in (1, 4, 5)] == [13095.0, 17175.0, 19895.0]
        assert [round(p[label].slueb_pp(), 2) for label in (1, 4, 5)] == [
            261.9, 343.5, 397.9]
        assert p[1].is_kleinbetrag() and round(p[1].commutation_pp(), 2) == 17523.8
        assert not p[5].is_kleinbetrag() and p[5].capital_conv_pp() == 19895.0
        assert [round(p[5].teilkapital_pp(), 2), round(p[5].annuity_month_pp(), 2)] == [
            5968.5, 40.39]
        y = p[6].y_next()
        assert p[1].zulage_granted_pp(y) == 175.0
        assert p[6].zulage_granted_pp(y) == pytest.approx(130.2, rel=1e-14)


def test_an_amount_that_is_0_in_truth_is_given_as_a_cent(tmp_path):
    """A 0 is refused where it is what an extract holds that leaves the amount out.  A
    contract that bears no acquisition charge, or whose capital was withdrawn whole, with
    the guarantee on it, is given 0.01, which costs a cent and not a policy: S, which takes
    the 0, projects the same to a few cents of a whole column."""
    none = ("beitragssumme", "dk_pp_init", "surplus_pp_init", "guar_pp_init")
    points = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    level = {"expense_infl": 0.0}
    folder = temp_inputs(tmp_path / "s", model_path(CASES.twin), model_points=put(
        1, **dict.fromkeys(none, 0.0))(points))
    cent = put(1, **{**dict.fromkeys(none, 0.01), "surplus_pp_init": 0.0})(
        CASES.committed())
    with (reading(folder, "empty", level) as s_empty,
          reading(CASES.inputs(tmp_path / "sec", cent), "cent", level) as model):
        s, p = projection(s_empty, 1), point(model, 1)
        assert (s.acq_charge_pp(0), p.acq_charge_pp(3)) == (0.0, pytest.approx(5e-5))
        apart = (s.result_cf() - p.result_cf()).abs().sum()
        assert s.result_cf()["premiums"].sum() > 20000.0 and apart.max() < 0.05, apart
        assert all(p.cells[name]() is True for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))


def test_an_annuity_that_began_inside_a_policy_year_counts_its_months_from_there(tmp_path):
    """The *Rentenbeginn* is an anniversary here, on the contract of point 21 240 months
    after its issue.  An annuity that began in month 246 and has been paid for 46 months is
    given 286, those 240 and the 46, as point 21 is: of the ten years guaranteed 74 months
    are left.  Its months from the issue, 292, would leave 68."""
    rows = pd.concat([CASES.committed().loc[[21]].assign(duration_mth=mth)
                      for mth in (286, 292)])
    rows = rows.set_axis(pd.RangeIndex(1, 3, name="point_id"))
    with reading(CASES.inputs(tmp_path, rows), "began") as model:
        for label, left in ((1, 74), (2, 68)):
            p = point(model, label)
            paid = [p.pols_annuity_pay(t) for t in (0, left - 1, left)]
            assert paid[:2] == [p.pols_conv_init()] * 2 and paid[2] == p.pols_if(left)


# ---------------------------------------------------------------------------
# The reports


def test_the_annual_reports_open_on_the_year_under_way(sec_model):
    """The rows of both reports by year are the policy years in the projection: the first
    row of a policy in force is the year under way and holds the rest of it, a policy issued
    later begins with its own first year, and the twelve flows add up to the frame's."""
    first = {14: (0, 7), 15: (3, 7), 17: (4, 8), 21: (23, 2), 25: (0, 27), 1: (3, 12)}
    for label, (year, end) in first.items():
        p = point(sec_model, label)
        cash, by_year, accounts = p.result_cf(), p.result_cf_annual(), p.result_acct()
        begins = p.t_entry()
        years = list(range(year, 111 - p.issue_age()))
        assert list(by_year.index) == list(accounts.index) == years, label
        for y, (a, b) in ((year, (begins, end)), (year + 1, (end, end + 12)),
                          (year + 5, (end + 48, end + 60))):
            assert by_year.at[y, "pols_if"] == cash["pols_if"].iloc[a], (label, y)
            assert by_year.at[y, "pols_annuity_pay"] == cash["pols_annuity_pay"].iloc[a]
            for name in by_year.columns[2:]:
                assert by_year.at[y, name] == pytest.approx(
                    cash[name].iloc[a:b].sum(), rel=1e-12, abs=1e-12), (label, y, name)
            assert accounts.at[y, "mort_rate"] == p.mort_rate(a), (label, y)
            assert accounts.at[y, "age"] == p.age(a) == p.issue_age() + y
            assert accounts.at[y, "contract_year"] == p.contract_year(a) == y + 1
        assert by_year.iloc[:, 2:].sum().to_numpy() == pytest.approx(
            cash.iloc[:, 2:].sum().to_numpy(), rel=1e-12, abs=1e-9)
        under_way = accounts.loc[year]
        if p.y_next() > year:
            assert under_way["dk_pp"] == p.dk_pp_init(), label
            assert under_way["zulage_pp"] == under_way["prem_to_av_pp"] == 0.0


def test_the_statement_s_residual_is_that_of_the_report_s_row(sec_model):
    """``check_net_cf_resid`` is formed from cells, where ``Riester_DE_S`` reads
    ``result_cf``'s row: the two agree on every row."""
    outgo = ["claims_death", "claims_lapse", "claims_transfer", "claims_lumpsum",
             "claims_commutation", "claims_annuity", "expenses", "commissions"]
    for label in (2, 14, 19, 21):
        p = point(sec_model, label)
        df = p.result_cf()
        resid = df["net_cf"] - (df["premiums"] + df["zulagen"] - df[outgo].sum(axis=1))
        cells = [p.check_net_cf_resid(t) for t in df.index]
        assert abs(resid - cells).max() < 1e-9, label
        assert (df["liability_cf"] == -df["net_cf"]).all()


def test_each_check_fails_the_fault_it_is_for_in_a_block_of_a_million(tmp_path):
    """A small fault of a check's own kind turns it False on one policy and on a million:
    what a check allows grows with the count where its residual does, and nowhere else.

    The saver and the annuity are points 1 and 21, the annuity's guarantee, which nothing
    asks for, a filler of an administration system that no check may take a measure from.
    """
    savers, annuities = (1, 2), (3, 4)
    faults = (
        ("check_net_cf", "net_cf", "(premiums(t) + zulagen(t)",
         "(1.0 + premiums(t) + zulagen(t)", (*savers, *annuities)),
        ("check_av_roll_fwd", "int_credited_pp", "return int_guar_pp(y) + ",
         "return 0.01 + int_guar_pp(y) + ", savers),
        ("check_av_roll_fwd", "av_total_pp", "return dk_pp(y)",
         "return 0.01 * (y > y_conv()) + dk_pp(y)", (*savers, *annuities)),
        ("check_guar_roll_fwd", "guar_pp", "return (guar_pp(y - 1) + ",
         "return (0.01 + guar_pp(y - 1) + ", savers),
        ("check_pols_roll_fwd", "pols_if_at", "return (n - n * q ",
         "return (n - 0.999 * n * q ", (*savers, *annuities)),
        ("check_conversion", "annuity_capital_pp", "return capital_conv_pp() - ",
         "return 0.01 + capital_conv_pp() - ", savers),
        ("check_zulage_lag", "zulage_pp", "return zulage_granted_pp(y - zulage_lag)",
         "return 0.01 + zulage_granted_pp(y - zulage_lag)", savers),
        ("check_zulage_lag", "zulage_pp", "or y > y_conv():\n        return 0.0",
         "or y > y_conv():\n        return 0.01", (*savers, *annuities)))
    table = CASES.committed()
    rows = pd.concat([
        table.loc[[label]].assign(
            guar_pp_init=9.99e14 if label == 21 else table.at[label, "guar_pp_init"],
            **{column: count * table.at[label, column] for column in CASES.count_columns})
        for label in (1, 21) for count in (1.0, 1e6)])
    rows = rows.set_axis(pd.RangeIndex(1, 5, name="point_id"))
    with reading(CASES.inputs(tmp_path, rows), "block", {"omega_age": 80}) as model:
        space = model.Projection
        assert {name for name, *_ in faults} == {
            name for name in space.cells
            if name.startswith("check_") and not name.endswith("_resid")}
        for check, name, right, wrong, labels in faults:
            cells = space.cells[name]
            shipped = cells.formula.source
            assert shipped.count(right) == 1, (name, right)
            assert all(point(model, i).cells[check]() is True for i in rows.index), check
            cells.formula = shipped.replace(right, wrong)
            for label in labels:
                assert point(model, label).cells[check]() is False, (check, name, label)
            cells.formula = shipped


# ---------------------------------------------------------------------------
# The caps, the bounds, and the References that are no term of the tariff


def _caps():
    """Points, tables and References on which every cap of the model binds.

    A paid-up contract a month before its *Rentenbeginn*, whose guarantee of 20,000 buys
    60.00 a month, which is the commutation threshold, beside one of a cent more and one
    that elects half its capital; a rider above the cap of its carve-out and one at it; a
    saver who pays half as much again as the minimum; an account below the charge on a
    transfer; a contract year every saver surrenders in, one they all transfer in and an age
    they all die at; a *Rentenbeginn* at 62 on a table improved backwards to certain death;
    and a current *Rentenfaktor* above the guaranteed one.
    """
    table = CASES.committed()
    def row(label, **values):
        return table.loc[[label]].assign(**values)
    ending = dict(bfs_year=5, zulage_init_pp=0.0, dk_pp_init=1000.0, surplus_pp_init=0.0,
                  teilkapital_share=0.0, guar_pp_init=20000.0, rentenfaktor_guar=30.0)
    rows = pd.concat([
        row(18, **ending), row(18, **{**ending, "guar_pp_init": 20000.01}),
        row(18, **{**ending, "guar_pp_init": 40000.0, "teilkapital_share": 0.5}),
        row(15), row(15, rider_prem_pp=200.0), row(14, contrib_ratio=1.5), row(16), row(1),
        row(13), row(11), row(22), row(18, rentenfaktor_guar=20.0)])
    edits = {MORT: lambda t: t.assign(qx=t["qx"].where(t["age"] != 64, 0.6)),
             ANNUITANTS: lambda t: t.assign(
                 qx_base=t["qx_base"].where(t["age"] != 108, 0.9),
                 improvement=t["improvement"].where(t["age"] < 100, -0.2).where(
                     t["age"] != 108, 0.0)),
             LAPSE: lambda t: t.assign(
                 lapse_rate=t["lapse_rate"].where(t["duration"] != 25, 1.0),
                 transfer_rate=t["transfer_rate"].where(t["duration"] != 14, 1.0))}
    refs = {"kleinbetrag_threshold_mth": 60.0, "transfer_charge": 4000.0,
            "mort_be_factor": 2.0}
    return (rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), edits, refs)


def test_where_the_caps_bind_every_check_still_holds(tmp_path):
    """On :func:`_caps`: each cap is met, at the figure worked by hand, and no identity
    breaks on it."""
    rows, edits, refs = _caps()
    with reading(CASES.inputs(tmp_path, rows, edits), "caps", refs) as model:
        p = {label: point(model, label) for label in rows.index}
        assert p[1].is_kleinbetrag() and p[1].commutation_pp() == 20000.0
        assert p[1].garantieluecke_conv_pp() == pytest.approx(
            20000.0 - p[1].account_conv_pp()) and p[1].account_conv_pp() < 2000.0
        assert not p[2].is_kleinbetrag()
        assert p[2].annuity_month_pp() == pytest.approx(60.00003, rel=1e-14)
        assert p[3].teilkapital_pp() == pytest.approx(12000.0, rel=1e-14)
        assert p[3].annuity_month_pp() == pytest.approx(2.8 * 30.0, rel=1e-14)
        assert p[4].guar_carve_out_pp(4) == pytest.approx(240.0, rel=1e-14)
        assert p[5].guar_carve_out_pp(4) == pytest.approx(200.0, rel=1e-14)
        assert p[6].eigenbeitrag_pp(1) == pytest.approx(1807.5, rel=1e-14)
        assert p[6].zulage_granted_pp(1) == p[6].zulage_entitlement_pp(1) == 475.0
        assert 0.0 < p[6].db_pp(0) < 4000.0 and p[6].transfer_value_pp(0) == 0.0
        assert p[6].exit_charge_pp(0) == pytest.approx(p[6].db_pp(0) * (
            p[6].pols_transfer(0) + 0.02 * p[6].pols_lapse(0)), rel=1e-14)
        for label, leaves, end in ((7, "pols_lapse", 12 * 25 - 209 - 1),
                                   (8, "pols_transfer", 12 * 14 - 36 - 1),
                                   (10, "pols_death", 12 * 8 - 36 - 1)):
            q = p[label]
            assert q.pols_if(end) > 0.5 and q.pols_if(end + 1) == 0.0, label
            assert q.cells[leaves](end - 1) == 0.0 < q.cells[leaves](end), label
        assert p[10].mort_rate(end) == 1.0
        assert p[9].annuity_mort_rate(105, 45) == 1.0 > p[9].annuity_mort_rate(99, 39)
        old = 12 * (108 - 60) - 12
        assert p[9].annuity_mort_rate(108, 47) == 0.9 and p[9].mort_rate(old) == 1.0
        assert p[12].rentenfaktor_applied() == p[12].rentenfaktor_curr() > 20.0
        for label, q in p.items():
            failed = [name for name in q.cells if name.startswith("check_")
                      and not name.endswith("_resid") and q.cells[name]() is not True]
            assert not failed, (label, failed)


def test_a_bound_is_widened_by_its_reference_and_the_rows_it_needs(tmp_path):
    """What the three bounds on a contract refuse, the model computes once they are wider.

    A saver who entered at 14 and is 17 needs ``issue_age_min`` alone, and is S's, which
    asks for no such age; one who is 15 needs the death rate of that age too.  A terminal
    age of 112 needs both tables' rates from 110 on, and runs two years longer.  And a
    policy issued 240 months after the valuation date needs the horizon alone.
    """
    young = put(1, issue_age=14)(CASES.committed().loc[[1]])
    points = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    lower, level = {"issue_age_min": 14}, {"expense_infl": 0.0}
    folder = temp_inputs(tmp_path / "s", model_path(CASES.twin),
                         model_points=put(1, issue_age=14)(points))
    held = CASES.inputs(tmp_path / "held", young)
    with reading(held, "young") as model:
        assert raised(point(model, 1).proj_len) == (
            "ValueError: point_id 1: issue_age 14 is below issue_age_min, 16")
    with (reading(folder, "young", level) as theirs,
          reading(held, "young", {**lower, **level}) as model):
        assert frame_mismatches(projection(theirs, 1).result_cf(),
                                point(model, 1).result_cf()) == []
    child = put(1, duration_mth=12, surplus_pp_init=20.0)(young)
    ages = {MORT: lambda t: pd.concat([t.head(1).assign(age=15), t])}
    for name, edits, text in (
            ("child", None, f"ValueError: point_id 1: {MORT} has no rate at age 15"),
            ("rows", ages, None)):
        with reading(CASES.inputs(tmp_path / name, child, edits), name, lower) as model:
            assert raised(point(model, 1).result_cf) == text

    def to_111(rate):
        return lambda t: pd.concat([t[t["age"] < 110], *(
            t.tail(1).assign(**{"age": age, rate: 0.5}) for age in (110, 111))])

    older = {MORT: to_111("qx"), ANNUITANTS: to_111("qx_base")}
    with reading(CASES.inputs(tmp_path / "older", edits=older), "older",
                 {"omega_age": 112}) as model:
        p, last = point(model, 1), 12 * 65 - 36
        assert p.proj_len() == last + 12
        assert p.pols_if(last - 12) > p.pols_if(last) > p.pols_if(last + 12) == 0.0
        assert p.mort_rate(last) == 1.0 and p.check_pols_roll_fwd() is True
    late = put(2, duration_mth=-240)(CASES.committed())
    with reading(CASES.inputs(tmp_path / "late", late), "late",
                 {"Data.future_horizon_mth": 240}) as model:
        p = point(model, 2)
        assert p.proj_len() == 240 + 768 and p.premiums(239) == 0.0 < p.premiums(240)


def test_a_number_at_the_edge_of_another_unit_s_is_taken(tmp_path):
    """The rules that refuse a number in another unit, from the side they let pass.  A
    ``bfs_year`` of the *Rentenbeginn* itself, 20 on point 1, is never, as -1 is.  A
    guaranteed *Rentenfaktor* of a third of today's 27.95 is one, and today's strikes the
    annuity, as it does for a contract that guarantees none and gives 1; one of three times
    today's strikes it itself.  And *Bewertungsreserven* of a fifth of the account are
    paid."""
    was = CASES.committed().loc[[1]]
    rows = pd.concat([was, was.assign(bfs_year=20)] + [
        was.assign(rentenfaktor_guar=factor) for factor in (1.0, 9.32, 83.84)])
    rows = rows.set_axis(pd.RangeIndex(1, 6, name="point_id"))
    with reading(CASES.inputs(tmp_path, rows), "edges", {"bewres_rate": 0.2}) as model:
        p = [point(model, label) for label in rows.index]
        assert {q.proj_len() for q in p} == {12 * 64 - 36}
        assert p[1].result_cf().equals(p[0].result_cf())
        today = p[0].rentenfaktor_curr()
        assert [q.rentenfaktor_applied() for q in p] == [29.0, 29.0, today, today, 83.84]
        account = p[0].av_total_pp_at(p[0].y_conv(), p[0].AFT_PREM)
        assert p[0].bewres_pp() == pytest.approx(0.2 * account, rel=1e-14)


def test_a_rate_given_in_per_cent_is_refused_by_name():
    """Every rate, share and factor of the tariff and the basis, at a hundred times what it
    ships at.  1 for the 1 % of the *Bewertungsreserven* would double the account."""
    names = ("mindest_rate", "acq_charge_rate", "admin_charge_prem_rate",
             "guar_carve_out_cap", "slueb_rate", "bewres_rate", "teilkapital_cap",
             "rentenfaktor_margin", "annuity_rechnungszins", "mort_be_factor",
             "annuity_mort_be_factor", "stornoabzug_rate", "expense_infl",
             "expense_acq_rate", "comm_rate_init", "comm_rate_renew")
    with reading(model_path(SEC), "per_cent") as model:
        space = model.Projection
        rates = {name for name in space.refs if name.endswith(("_rate", "_factor"))}
        assert rates <= set(names)
        for name in names:
            shipped = getattr(space, name)
            setattr(space, name, 100.0 * shipped)
            text = raised(point(model, 1).proj_len)
            assert (text or "").startswith(f"ValueError: {name} must be a number from"), (
                name, text)
            setattr(space, name, shipped)


def test_a_reference_that_is_no_term_of_the_tariff_is_refused_by_name():
    """The *Zulage* in flight is one year's, so a lag of two years would credit a *Zulage*
    no column holds; and a charge is spread over whole contract years."""
    for ref, value, text in (
            ("zulage_lag", 2, "zulage_lag must be 1, not 2"),
            ("zulage_lag", 0, "zulage_lag must be 1, not 0"),
            ("acq_charge_years", 2.5,
             "acq_charge_years must be a whole number of years, not 2.5")):
        with reading(model_path(SEC), "tariff", {ref: value}) as model:
            for label in (2, 21):
                assert raised(point(model, label).result_cf) == f"ValueError: {text}"


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit.  Twenty
    rows at a time, because modelx holds all it computes on every row of the table."""
    build = sec_build(SEC)
    for first in range(0, len(spliced.table), 20):
        folder = compiled_case(build, tmp_path / f"splice{first}",
                               model_points=spliced.table.iloc[first:first + 20],
                               edits=spliced.edits)
        lines = compiled_mismatches(build, folder, refs=dict(CASES.refs),
                                    also=_riester_c4_also)
        assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_riester_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound (:func:`_caps`)."""
    build = sec_build(SEC)
    rows, edits, refs = _caps()
    folder = compiled_case(build, tmp_path / "caps", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, refs=refs, also=_riester_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: Riester_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (386.9848148785459, 1.0, (
                1.0, 0.7894613447083725, 0.6420645417369191, 0.21409304727747935,
                7.8699552928962e-05)),
            "pols_annuity_pay": (213.0912939103351, 0.767587684882556, (
                0.0, 0.0, 0.6420645417369191, 0.21409304727747935, 7.8699552928962e-05)),
            "premiums": (25631.843724496204, 1602.0064219104695, (
                1205.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (3627.0973956719813, 475.0, (
                475.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1150.7242460756215, 15.944952013432616, (
                0.5572052233127842, 13.682649313197679, 0.0, 0.0, 0.0)),
            "claims_lapse": (1478.7764382702774, 11.322502542680843, (
                3.6514488226425796, 10.690562040361842, 0.0, 0.0, 0.0)),
            "claims_transfer": (2259.2733558690784, 17.320998386250718, (
                5.545307896724252, 16.352927794136576, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (10536.61086102022, 10536.61086102022, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (19793.08238276598, 71.2977334929035, (
                0.0, 0.0, 59.63845888044211, 19.886130702850995, 0.0073100440005083025)),
            "expenses": (1025.7664287502691, 2.75642776332693, (
                2.6419104748646904, 2.7354445533742195, 1.3930505007729428,
                0.6545374906753281, 0.006453363340174884)),
            "commissions": (436.86919912970603, 29.433112259733466, (
                25.2, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-7422.16179171297, 10475.148762611452, (
                1642.4041275824554, -43.46158370107032, -61.03150938121505,
                -20.540668193526322, -0.013763407340683187)),
            "liability_cf": (7422.16179171297, 10475.148762611452, (
                -1642.4041275824554, 43.46158370107032, 61.03150938121505,
                20.540668193526322, 0.013763407340683187)),
        },
    },
    2: {"rows": 768, "months": (0, 191, 383, 575, 767),
        "result_cf": {
            "pols_if": (400.0319507458229, 1.0, (
                1.0, 0.7654625833365658, 0.6279703344527365, 0.232746764354072,
                8.228273493098572e-05)),
            "pols_annuity_pay": (201.72331266012804, 0.720505280902654, (
                0.0, 0.0, 0.6279703344527365, 0.232746764354072, 8.228273493098572e-05)),
            "premiums": (27599.90315678756, 1503.7423212477192, (
                1205.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (4325.159756142941, 465.1258744407738, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1087.584586736782, 14.966919449685342, (
                0.07510740471842223, 7.890341967465129, 0.0, 0.0, 0.0)),
            "claims_lapse": (1444.8097189804432, 10.628002102634099, (
                0.6552109019452457, 8.211047572185858, 0.0, 0.0, 0.0)),
            "claims_transfer": (2205.8868933219965, 16.258561796873135, (
                0.953817352320455, 12.55612547302508, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (9891.158820186696, 9891.158820186696, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (18738.761410762032, 66.93017468326332, (
                0.0, 0.0, 58.33429024721827, 21.6206348628929, 0.007643521801045055)),
            "expenses": (1912.0376973680457, 824.6399224085955, (
                824.6399224085955, 2.645908238904678, 1.3380879971939597,
                0.6774936740805255, 0.006747184264340829)),
            "commissions": (1298.909617331588, 840.0, (
                840.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4654.085831757089, 9833.470845955537, (
                -461.3240580675796, -31.303423251580746, -59.67237824441223,
                -22.298128536973426, -0.014390706065385884)),
            "liability_cf": (4654.085831757089, 9833.470845955537, (
                461.3240580675796, 31.303423251580746, 59.67237824441223,
                22.298128536973426, 0.014390706065385884)),
        },
    },
    3: {"rows": 768, "months": (0, 191, 383, 575, 767),
        "result_cf": {
            "pols_if": (425.5325040348887, 1.0, (
                1.0, 0.8213953366929789, 0.6738564569056289, 0.24975369277684922,
                8.829517762717204e-05)),
            "pols_annuity_pay": (216.46334115907362, 0.7731529805368527, (
                0.0, 0.0, 0.6738564569056289, 0.24975369277684922, 8.829517762717204e-05)),
            "premiums": (30565.7478140933, 1727.4471238833444, (
                1050.6000000000001, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (5827.523009392253, 660.0, (
                660.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2087.1351939689325, 24.953053671440365, (
                1.1342079294845442, 14.262945132306129, 0.0, 0.0, 0.0)),
            "claims_lapse": (2710.9561152664864, 17.719151077063174, (
                7.413988376171444, 14.842667337327915, 0.0, 0.0, 0.0)),
            "claims_transfer": (4146.414353816207, 27.117388739467273, (
                11.320320840719114, 22.71111696432365, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (16447.802936496835, 16447.802936496835, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (31160.297854000855, 111.29679987029523, (
                0.0, 0.0, 97.00288185328569, 35.952505469940746, 0.012710253935851094)),
            "expenses": (1154.0389875142548, 2.9413703512008857, (
                2.6063346109460825, 2.8392461448350663, 1.435862790561382,
                0.7269984929936839, 0.007240204565428107)),
            "commissions": (530.5155682867799, 30.590618811391447, (
                25.2, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-21843.89018586481, 16425.37567380167, (
                1662.925148242679, -54.65597557879276, -98.43874464384707,
                -36.67950396293443, -0.019950458501279203)),
            "liability_cf": (21843.89018586481, 16425.37567380167, (
                -1662.925148242679, 54.65597557879276, 98.43874464384707, 36.67950396293443,
                0.019950458501279203)),
        },
    },
    4: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (79.75107601478126, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_annuity_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (405.5346799251477, 61.2, (
                61.2, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (5819.423658769348, 775.0, (
                775.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (196.74013921447687, 4.027442157245887, (
                1.0468270906353574, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (229.5321114112848, 3.5362663579452374, (
                1.9797405489737712, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (348.90846388581355, 5.382514510799987, (
                2.9952620338065348, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (9530.25912448747, 9530.25912448747, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (218.49669678802576, 2.6326084486202914, (
                2.6210826881587668, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (82.99545532781823, 12.525, (
                12.525, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4381.973652420394, 8846.282801371546, (
                815.0320876384257, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (4381.973652420394, 8846.282801371546, (
                -815.0320876384257, -0.0, -0.0, -0.0, -0.0)),
        },
    },
    5: {"rows": 660, "months": (0, 164, 329, 494, 659),
        "result_cf": {
            "pols_if": (121.94296924407928, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_annuity_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (609.804888436892, 60.0, (
                60.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (1926.2551929054434, 175.0, (
                175.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (108.18240768961827, 1.6793665436641845, (
                0.25825173718726757, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (123.5255647661199, 1.1925173524957764, (
                0.7154510569219992, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (185.58220339618558, 1.8048856817450614, (
                1.0584144066059449, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (3828.3121758642637, 3828.3121758642637, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (346.41487772515717, 2.700464235488093, (
                2.614497673030315, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (35.8260371956674, 3.525, (
                3.525, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2091.783185294676, 3680.6545742330886, (
                226.82838512625446, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (2091.783185294676, 3680.6545742330886, (
                -226.82838512625446, -0.0, -0.0, -0.0, -0.0)),
        },
    },
    6: {"rows": 1044, "months": (0, 260, 521, 782, 1043),
        "result_cf": {
            "pols_if": (559.3105367816679, 1.0, (
                1.0, 0.7485234886789078, 0.572329245172125, 0.37426062829160156,
                0.0001406011346525045)),
            "pols_annuity_pay": (170.33322387451696, 0.5733064693793373, (
                0.0, 0.0, 0.5733064693793373, 0.37426062829160156, 0.0001406011346525045)),
            "premiums": (49435.3580322094, 1320.3659132903647, (
                973.35, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (6035.811707502678, 375.0, (
                375.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2902.572541502952, 29.936509352454358, (
                0.01303099959897823, 1.7304361447060723, 0.0, 0.0, 0.0)),
            "claims_lapse": (5159.767177875376, 21.25790049268283, (
                1.0183481098400957, 9.116874908148777, 0.0, 0.0, 0.0)),
            "claims_transfer": (7890.788711194098, 32.54210372374536, (
                1.510292036386168, 13.943828841063553, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (19667.48403726543, 19667.48403726543, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (39539.94977791066, 133.08330865216277, (
                0.0, 0.0, 133.08330865216277, 86.87821500637459, 0.03263815288890921)),
            "expenses": (1893.2949069752713, 3.4045260945469242, (
                2.634589621809169, 2.8900068887152695, 1.1622325279030101,
                0.8993703046635995, 0.011529293041505368)),
            "commissions": (808.9646446577406, 20.97668706021762, (
                19.8, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-22391.652057669457, 19701.400972973795, (
                1323.3737392323656, -27.68114678263367, -134.24554118006577,
                -87.7775853110382, -0.04416744593041458)),
            "liability_cf": (22391.652057669457, 19701.400972973795, (
                -1323.3737392323656, 27.68114678263367, 134.24554118006577,
                87.7775853110382, 0.04416744593041458)),
        },
    },
    7: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (386.9848148785459, 1.0, (
                1.0, 0.7894613447083725, 0.6420645417369191, 0.21409304727747935,
                7.8699552928962e-05)),
            "pols_annuity_pay": (213.0912939103351, 0.767587684882556, (
                0.0, 0.0, 0.6420645417369191, 0.21409304727747935, 7.8699552928962e-05)),
            "premiums": (12944.081080870583, 809.013243064787, (
                608.525, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (1813.5486978359907, 237.5, (
                237.5, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (570.536346448795, 7.910598141628367, (
                0.27476527366293974, 6.78763879871593, 0.0, 0.0, 0.0)),
            "claims_lapse": (732.7223503891133, 5.617311829929518, (
                1.8005777638886475, 5.303335050416592, 0.0, 0.0, 0.0)),
            "claims_transfer": (1116.5559348709007, 8.583441091141768, (
                2.708999540963509, 8.10233515729484, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (5226.83829479229, 5226.83829479229, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (9818.64494521179, 35.36827246142783, (
                0.0, 0.0, 29.584520566464896, 9.86480291090887, 0.003626253111408334)),
            "expenses": (1025.7664287502691, 2.75642776332693, (
                2.6419104748646904, 2.7354445533742195, 1.3930505007729428,
                0.6545374906753281, 0.006453363340174884)),
            "commissions": (218.43459956485302, 14.716556129866733, (
                12.6, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3951.869121321437, 5196.61065777927, (
                825.99874694662, -22.92875355980158, -30.97757106723784,
                -10.519340401584197, -0.010079616451583218)),
            "liability_cf": (3951.869121321437, 5196.61065777927, (
                -825.99874694662, 22.92875355980158, 30.97757106723784, 10.519340401584197,
                0.010079616451583218)),
        },
    },
    8: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (386.9848148785459, 1.0, (
                1.0, 0.7894613447083725, 0.6420645417369191, 0.21409304727747935,
                7.8699552928962e-05)),
            "pols_annuity_pay": (213.0912939103351, 0.767587684882556, (
                0.0, 0.0, 0.6420645417369191, 0.21409304727747935, 7.8699552928962e-05)),
            "premiums": (42159.3779651542, 2825.0, (
                2825.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (2745.9707276516106, 175.0, (
                175.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1902.8299417552942, 25.542638488621765, (
                1.0722335062792896, 22.031726175479513, 0.0, 0.0, 0.0)),
            "claims_lapse": (2505.519163866414, 18.137814964294606, (
                7.02650587305004, 17.21388381327908, 0.0, 0.0, 0.0)),
            "claims_transfer": (3831.94782508937, 27.758718309411787, (
                10.717306490556362, 26.34346108479477, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (16853.113333652967, 16853.113333652967, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (31658.667575276308, 114.0394002243851, (
                0.0, 0.0, 95.39060707601892, 31.807496634694274, 0.011692279580174955)),
            "expenses": (1025.7664287502691, 2.75642776332693, (
                2.6419104748646904, 2.7354445533742195, 1.3930505007729428,
                0.6545374906753281, 0.006453363340174884)),
            "commissions": (470.09571890348934, 31.5, (
                31.5, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13342.591294488295, 16834.39290197568, (
                2947.0420436552495, -68.32451562692758, -96.78365757679187,
                -32.462034125369605, -0.018145642920349838)),
            "liability_cf": (13342.591294488295, 16834.39290197568, (
                -2947.0420436552495, 68.32451562692758, 96.78365757679187,
                32.462034125369605, 0.018145642920349838)),
        },
    },
    9: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (386.9848148785459, 1.0, (
                1.0, 0.7894613447083725, 0.6420645417369191, 0.21409304727747935,
                7.8699552928962e-05)),
            "pols_annuity_pay": (213.0912939103351, 0.767587684882556, (
                0.0, 0.0, 0.6420645417369191, 0.21409304727747935, 7.8699552928962e-05)),
            "premiums": (9327.296009989868, 625.0, (
                625.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (2745.9707276516106, 175.0, (
                175.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (567.8136224265114, 7.3941460467145035, (
                0.41183060593906945, 6.4023361866324855, 0.0, 0.0, 0.0)),
            "claims_lapse": (772.3345401769782, 5.250579452628609, (
                2.6987873018201363, 5.002289442617639, 0.0, 0.0, 0.0)),
            "claims_transfer": (1177.2540676602255, 8.021786745130798, (
                4.085432116106915, 7.641280763318982, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (4885.00962159703, 4885.00962159703, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (9176.517872418834, 33.055231772806565, (
                0.0, 0.0, 27.649730002458274, 9.21965716501341, 0.0033891007030436224)),
            "expenses": (1025.7664287502691, 2.75642776332693, (
                2.6419104748646904, 2.7354445533742195, 1.3930505007729428,
                0.6545374906753281, 0.006453363340174884)),
            "commissions": (179.08408339180548, 12.0, (
                12.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-5710.513498780176, 4785.305021468164, (
                778.1620395012692, -21.781350945943323, -29.042780503231217,
                -9.874194655688738, -0.009842464043218507)),
            "liability_cf": (5710.513498780176, 4785.305021468164, (
                -778.1620395012692, 21.781350945943323, 29.042780503231217,
                9.874194655688738, 0.009842464043218507)),
        },
    },
    10: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (176.24965859764157, 1.0, (
                1.0, 0.7737072347380545, 0.0, 0.0, 0.0)),
            "pols_annuity_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (4042.304395436223, 1552.2895210435431, (
                1241.15, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (1559.2206818766686, 475.0, (
                475.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (277.8783408913798, 2.7989154533856473, (
                0.24562647985189603, 2.5219615638609603, 0.0, 0.0, 0.0)),
            "claims_lapse": (490.4285964876102, 3.7250530242992497, (
                1.609626907897059, 1.9704653641789969, 0.0, 0.0, 0.0)),
            "claims_transfer": (745.0770155153873, 5.660202846072136, (
                2.416382988434329, 2.998406157520364, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (6134.904981029209, 6134.904981029209, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (532.3216132817447, 2.7014218198443762, (
                2.6419104748646904, 2.6808573407128016, 0.0, 0.0, 0.0)),
            "commissions": (82.2568208412989, 29.433112259733466, (
                25.2, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2661.34229073374, 6134.904981029209, (
                1684.036453148952, -10.171690426273123, 0.0, 0.0, 0.0)),
            "liability_cf": (2661.34229073374, 6134.904981029209, (
                -1684.036453148952, 10.171690426273123, -0.0, -0.0, -0.0)),
        },
    },
    11: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (306.09080599367684, 1.0, (
                1.0, 0.8186375169361432, 0.5832831534253144, 0.13026848379428332,
                6.097351988873406e-05)),
            "pols_annuity_pay": (233.12136003769416, 0.8649383501661759, (
                0.0, 0.8649383501661759, 0.5832831534253144, 0.13026848379428332,
                6.097351988873406e-05)),
            "premiums": (12054.812832528241, 1837.065575308624, (
                1625.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (2180.5852804338197, 475.0, (
                475.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (382.6689950589577, 8.015523885609708, (
                1.83161327264822, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (537.732033381155, 8.545591404051697, (
                4.62281213938967, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (820.6075115289689, 13.05831322940548, (
                7.033850671749157, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (5449.1116060469085, 5449.1116060469085, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (9937.963578406903, 36.872321867584084, (
                0.0, 36.872321867584084, 24.865360830521155, 5.553345464150299,
                0.002599301152856733)),
            "expenses": (753.2695650782848, 2.654664285624044, (
                2.654664285624044, 1.7976835354806138, 1.3596910251537082,
                0.47655949626205785, 0.004999828630876193)),
            "commissions": (211.2605085252447, 34.35551205771972, (
                31.5, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3857.21568506436, 5336.393585579985, (
                2052.357059630589, -38.6700054030647, -26.225051855674863,
                -6.029904960412357, -0.007599129783732925)),
            "liability_cf": (3857.21568506436, 5336.393585579985, (
                -2052.357059630589, 38.6700054030647, 26.225051855674863, 6.029904960412357,
                0.007599129783732925)),
        },
    },
    12: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (386.9848148785459, 1.0, (
                1.0, 0.7894613447083725, 0.6420645417369191, 0.21409304727747935,
                7.8699552928962e-05)),
            "pols_annuity_pay": (209.18273074833502, 0.767587684882556, (
                0.0, 0.0, 0.6420645417369191, 0.21409304727747935, 7.8699552928962e-05)),
            "premiums": (25631.843724496204, 1602.0064219104695, (
                1205.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (3627.0973956719813, 475.0, (
                475.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1150.7242460756215, 15.944952013432616, (
                0.5572052233127842, 13.682649313197679, 0.0, 0.0, 0.0)),
            "claims_lapse": (1478.7764382702774, 11.322502542680843, (
                3.6514488226425796, 10.690562040361842, 0.0, 0.0, 0.0)),
            "claims_transfer": (2259.2733558690784, 17.320998386250718, (
                5.545307896724252, 16.352927794136576, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (27757.19100602916, 101.85390498986213, (
                0.0, 0.0, 85.19779840063157, 28.40875814692999, 0.010442920000726144)),
            "expenses": (1017.949302426269, 2.75642776332693, (
                2.6419104748646904, 2.7354445533742195, 1.3930505007729428,
                0.6545374906753281, 0.006453363340174884)),
            "commissions": (436.86919912970603, 29.433112259733466, (
                25.2, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4841.842427631924, 1917.9704314828016, (
                1642.4041275824554, -43.46158370107032, -86.59084890140451,
                -29.063295637605318, -0.016896283340901028)),
            "liability_cf": (4841.842427631924, 1917.9704314828016, (
                -1642.4041275824554, 43.46158370107032, 86.59084890140451,
                29.063295637605318, 0.016896283340901028)),
        },
    },
    13: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (12.848269045886823, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_annuity_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (1550.15, 1550.15, (
                1550.15, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (345.92957105744665, 175.0, (
                175.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10.382578489480775, 0.8745780602031191, (
                0.8745780602031191, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (23.81834466074431, 2.006341843863568, (
                2.006341843863568, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (35.90336651503503, 3.0243254768836585, (
                3.0243254768836585, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (3249.673935327935, 3249.673935327935, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (31.539589116206457, 2.6567420315485326, (
                2.6567420315485326, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (25.2, 25.2, (
                25.2, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1480.4382430519543, 3078.7443642704884, (
                1691.3880125875014, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (1480.4382430519543, 3078.7443642704884, (
                -1691.3880125875014, -0.0, -0.0, -0.0, -0.0)),
        },
    },
    14: {"rows": 763, "months": (0, 190, 381, 571, 762),
        "result_cf": {
            "pols_if": (394.7831176787529, 0.9912853870680352, (
                0.9912853870680352, 0.7618776938539898, 0.6241045514459485,
                0.22918195927964066, 8.106727517921233e-05)),
            "pols_annuity_pay": (201.48103151076387, 0.720505280902654, (
                0.0, 0.0, 0.6241045514459485, 0.22918195927964066, 8.106727517921233e-05)),
            "premiums": (25771.789599497195, 1483.6439256621072, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (4590.560129499977, 465.12587444077377, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1072.7372150110723, 14.790211369379174, (
                0.07445287275797675, 9.250168905702932, 0.0, 0.0, 0.0)),
            "claims_lapse": (1422.9973933049982, 10.502521782160677, (
                0.6495009925459893, 8.749250119766213, 0.0, 0.0, 0.0)),
            "claims_transfer": (2172.725848081546, 16.066387416603135, (
                0.9455052032871907, 13.380478532352374, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (9774.907736292662, 9774.907736292662, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (18496.28239162838, 66.14354234891368, (
                0.0, 0.0, 57.2938005076082, 21.03927206505515, 0.007442106103940867)),
            "expenses": (1071.6644159982106, 2.723369788874515, (
                2.616916506634121, 2.635434897428541, 1.34064344182294, 0.6983263636561651,
                0.006647516564695411)),
            "commissions": (453.5439195725881, 27.175299669370983, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4102.509190892284, 9716.433640309098, (
                -4.286375575225278, -34.01533245525006, -58.634443949431144,
                -21.737598428711316, -0.014089622668636278)),
            "liability_cf": (4102.509190892284, 9716.433640309098, (
                4.286375575225278, 34.01533245525006, 58.634443949431144,
                21.737598428711316, 0.014089622668636278)),
        },
    },
    15: {"rows": 727, "months": (0, 181, 363, 544, 726),
        "result_cf": {
            "pols_if": (381.7144659254818, 0.991162006088303, (
                0.991162006088303, 0.7855104320108758, 0.6372837943428006,
                0.21033071430654693, 7.751511340159674e-05)),
            "pols_annuity_pay": (212.82998879047946, 0.767587684882556, (
                0.0, 0.0, 0.6372837943428006, 0.21033071430654693, 7.751511340159674e-05)),
            "premiums": (8702.296009989868, 611.8249280000005, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (2570.9707276516106, 171.31097984000013, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (565.7617618340298, 7.3941460467145035, (
                0.40819084955112944, 6.370295262142696, 0.0, 0.0, 0.0)),
            "claims_lapse": (758.888392095129, 5.250579452628609, (
                2.6749354360776847, 4.977255146755195, 0.0, 0.0, 0.0)),
            "claims_transfer": (1156.8992493407277, 8.021786745130798, (
                4.04932509193811, 7.603039456894933, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (4885.00962159703, 4885.00962159703, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (9165.265084665249, 33.055231772806565, (
                0.0, 0.0, 27.44385291991492, 9.057636863216006, 0.003338094252746126)),
            "expenses": (1008.061083299395, 2.7386200706792487, (
                2.6185612861725875, 2.7217548360857604, 1.3826779881694131,
                0.6430350714552986, 0.006356239298930933)),
            "commissions": (167.08408339180545, 11.747038617600008, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-6433.702538581887, 4785.305594473496, (
                -9.751012663739512, -21.672344701878586, -28.826530908084333,
                -9.700671934671304, -0.009694333551677058)),
            "liability_cf": (6433.702538581887, 4785.305594473496, (
                9.751012663739512, 21.672344701878586, 28.826530908084333,
                9.700671934671304, 0.009694333551677058)),
        },
    },
    16: {"rows": 667, "months": (0, 166, 333, 499, 666),
        "result_cf": {
            "pols_if": (323.83283545238754, 0.9043468101196452, (
                0.9043468101196452, 0.7601289380542644, 0.5850651975838319,
                0.1598458479327733, 6.490368479598446e-05)),
            "pols_annuity_pay": (211.27228537085313, 0.7731529805368527, (
                0.0, 0.7731529805368527, 0.5850651975838319, 0.1598458479327733,
                6.490368479598446e-05)),
            "premiums": (14372.396497284395, 1514.869921352622, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (3630.873319650745, 585.5585922106151, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1768.7049193368657, 24.050285955486405, (
                4.976161938661638, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (1889.2420887955807, 17.078096168228832, (
                10.101326505766089, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (2890.4661698651526, 26.13560666113432, (
                15.44762387779505, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (15853.09242084644, 15853.09242084644, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (29313.378141337096, 107.27259204772756, (
                0.0, 107.27259204772756, 81.17599212791494, 22.17811851919539,
                0.00900518613622815)),
            "expenses": (819.0749092446072, 2.5060590088662154, (
                2.332941156766221, 1.5901848917904098, 1.3186590148496806,
                0.5472496316489651, 0.0053221021532707255)),
            "commissions": (261.7403183269354, 27.3506872551516, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-34792.42915081754, 15826.646241023438, (
                -32.85805347898899, -108.86277693951797, -82.49465114276462,
                -22.725368150844357, -0.014327288289498877)),
            "liability_cf": (34792.42915081754, 15826.646241023438, (
                32.85805347898899, 108.86277693951797, 82.49465114276462,
                22.725368150844357, 0.014327288289498877)),
        },
    },
    17: {"rows": 692, "months": (0, 172, 345, 518, 691),
        "result_cf": {
            "pols_if": (137.60759793898958, 0.930974570319321, (
                0.930974570319321, 0.0, 0.0, 0.0, 0.0)),
            "pols_annuity_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (258.6349947059761, 2.7989154533856473, (
                0.7506548099117747, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (381.6058195357401, 3.6950362735925317, (
                3.6950362735925317, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (580.2563132445885, 5.615571377961369, (
                5.615571377961369, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (6134.904981029209, 6134.904981029209, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (401.59659808362443, 2.536988526293174, (
                2.4620157225671835, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-7756.998706599138, 6134.904981029209, (
                -12.52327818403286, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (7756.998706599138, 6134.904981029209, (
                12.52327818403286, -0.0, -0.0, -0.0, -0.0)),
        },
    },
    18: {"rows": 529, "months": (0, 132, 264, 396, 528),
        "result_cf": {
            "pols_if": (223.2878157717302, 0.8664235728454526, (
                0.8664235728454526, 0.7385839474737184, 0.4499222293625811,
                0.07276759137706668, 4.637278252588924e-05)),
            "pols_annuity_pay": (228.1193852717256, 0.8649383501661759, (
                0.0, 0.7385839474737184, 0.4499222293625811, 0.07276759137706668,
                4.637278252588924e-05)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (151.3642112790808, 151.3642112790808, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (7.865670426755996, 7.865670426755996, (
                7.865670426755996, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (8.385828118691554, 8.385828118691554, (
                8.385828118691554, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (12.814182785513381, 12.814182785513381, (
                12.814182785513381, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (5449.1116060469085, 5449.1116060469085, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (9848.918231703288, 37.34319674807079, (
                0.0, 31.88792086763044, 19.425123570008786, 3.1416973026516235,
                0.002002117192846262)),
            "expenses": (527.7187153032012, 2.2848767464557596, (
                2.2848767464557596, 1.5874060781336368, 1.120878817975021,
                0.28694096970801247, 0.0038025681671229176)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-15703.450023105277, 5336.870128165017, (
                -31.35055807741669, -33.47532694576408, -20.54600238798381,
                -3.428638272359636, -0.00580468535996918)),
            "liability_cf": (15703.450023105277, 5336.870128165017, (
                31.35055807741669, 33.47532694576408, 20.54600238798381, 3.428638272359636,
                0.00580468535996918)),
        },
    },
    19: {"rows": 532, "months": (0, 132, 265, 398, 531),
        "result_cf": {
            "pols_if": (4.424213038934416, 0.8871380948881264, (
                0.8871380948881264, 0.0, 0.0, 0.0, 0.0)),
            "pols_annuity_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (683.9763231159238, 683.9763231159238, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (15.912616060407991, 3.985892536181371, (
                3.985892536181371, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (11.299540798422667, 2.8303803195987514, (
                2.8303803195987514, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (17.216645584534387, 4.312534084462545, (
                4.312534084462545, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (9530.25912448747, 9530.25912448747, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (9.221197405078124, 2.30978374467319, (
                2.30978374467319, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-8899.93280121999, 8846.282801371546, (
                -13.438590684915857, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (8899.93280121999, 8846.282801371546, (
                13.438590684915857, -0.0, -0.0, -0.0, -0.0)),
        },
    },
    20: {"rows": 528, "months": (0, 131, 263, 395, 527),
        "result_cf": {
            "pols_if": (197.32998810082202, 0.767587684882556, (
                0.767587684882556, 0.6553435671326286, 0.3990642327247956,
                0.06449644227137738, 4.101519202417404e-05)),
            "pols_annuity_pay": (202.39233594002647, 0.767587684882556, (
                0.767587684882556, 0.6553435671326286, 0.3990642327247956,
                0.06449644227137738, 4.101519202417404e-05)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (134.3278448544473, 134.3278448544473, (
                134.3278448544473, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (10536.61086102022, 10536.61086102022, (
                10536.61086102022, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (19039.379712041668, 72.20823519274245, (
                72.20823519274245, 61.64924654152572, 37.54062831012234, 6.067286336595304,
                0.0038583665299557215)),
            "expenses": (466.1916866706574, 1.6284848568660104, (
                1.5792459848704865, 1.4097624438287923, 0.9957418921441248,
                0.25471576412798264, 0.0033632457459822716)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-29907.854414878093, 10476.070497343386, (
                -10476.070497343386, -63.05900898535451, -38.53637020226646,
                -6.322002100723286, -0.0072216122759379935)),
            "liability_cf": (29907.854414878093, 10476.070497343386, (
                10476.070497343386, 63.05900898535451, 38.53637020226646, 6.322002100723286,
                0.0072216122759379935)),
        },
    },
    21: {"rows": 482, "months": (0, 120, 240, 360, 481),
        "result_cf": {
            "pols_if": (161.7615517962376, 0.7459388703316632, (
                0.7459388703316632, 0.6038396185060424, 0.3302426015668071,
                0.04486718868364124, 3.546228546989644e-05)),
            "pols_annuity_pay": (165.8563291164936, 0.767587684882556, (
                0.767587684882556, 0.6038396185060424, 0.3302426015668071,
                0.04486718868364124, 3.546228546989644e-05)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (15405.641054895706, 71.2977334929035, (
                71.2977334929035, 56.087919387721186, 30.674735223397825, 4.167509359965198,
                0.003293930619625291)),
            "expenses": (391.38776785952024, 1.6340456213099253, (
                1.594633872891124, 1.3365124436804023, 0.8711495708726993,
                0.19120262241774913, 0.002907907408531508)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-15797.028822755228, 72.93177911421343, (
                -72.89236736579463, -57.42443183140159, -31.545884794270524,
                -4.358711982382947, -0.006201838028156799)),
            "liability_cf": (15797.028822755228, 72.93177911421343, (
                72.89236736579463, 57.42443183140159, 31.545884794270524, 4.358711982382947,
                0.006201838028156799)),
        },
    },
    22: {"rows": 402, "months": (0, 100, 200, 300, 401),
        "result_cf": {
            "pols_if": (105.36436039017305, 0.6837433670235903, (
                0.6837433670235903, 0.4873885618421939, 0.2120762548608467,
                0.020899825015074737, 2.796775638357106e-05)),
            "pols_annuity_pay": (105.36436039017305, 0.6837433670235903, (
                0.6837433670235903, 0.4873885618421939, 0.2120762548608467,
                0.020899825015074737, 2.796775638357106e-05)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (15653.831738793127, 101.58277030552169, (
                101.58277030552169, 72.41061883009968, 31.507864681108327,
                3.1050569940793067, 0.004155129409211609)),
            "expenses": (265.4281901422333, 1.4849966043788199, (
                1.4849966043788199, 1.1636891975326387, 0.651953499455187,
                0.10460572071397436, 0.002293356023452827)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-15919.259928935362, 103.06776690990051, (
                -103.06776690990051, -73.57430802763231, -32.15981818056351,
                -3.2096627147932812, -0.006448485432664436)),
            "liability_cf": (15919.259928935362, 103.06776690990051, (
                103.06776690990051, 73.57430802763231, 32.15981818056351,
                3.2096627147932812, 0.006448485432664436)),
        },
    },
    23: {"rows": 524, "months": (0, 130, 261, 392, 523),
        "result_cf": {
            "pols_if": (145.1316324390932, 0.5725245566651508, (
                0.5725245566651508, 0.48685344321432195, 0.2938890593245412,
                0.04681913700435932, 3.0268826490068284e-05)),
            "pols_annuity_pay": (148.83318439244732, 0.5733064693793373, (
                0.5733064693793373, 0.48685344321432195, 0.2938890593245412,
                0.04681913700435932, 3.0268826490068284e-05)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (34549.08268805625, 133.08330865216274, (
                133.08330865216274, 113.01471466352686, 68.22132747590328,
                10.868263299949453, 0.0070263912819221045)),
            "expenses": (343.4683333181067, 1.217303363944101, (
                1.1794841140942005, 1.056252783848894, 0.7523225890859804,
                0.19896139321897163, 0.002482043772185599)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-34892.55102137437, 134.30061201610684, (
                -134.26279276625695, -114.07096744737575, -68.97365006498926,
                -11.067224693168423, -0.009508435054107704)),
            "liability_cf": (34892.55102137437, 134.30061201610684, (
                134.26279276625695, 114.07096744737575, 68.97365006498926,
                11.067224693168423, 0.009508435054107704)),
        },
    },
    24: {"rows": 771, "months": (0, 192, 385, 577, 770),
        "result_cf": {
            "pols_if": (400.17961635040945, 1.0, (
                0.0, 0.7672250862038034, 0.6292832876268792, 0.23595665545614639,
                8.301613860548427e-05)),
            "pols_annuity_pay": (201.85885945548165, 0.720505280902654, (
                0.0, 0.0, 0.6292832876268792, 0.23595665545614639, 8.301613860548427e-05)),
            "premiums": (27599.90315678756, 1503.7423212477192, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "zulagen": (4325.159756142941, 465.1258744407738, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1087.5845867367823, 14.966919449685342, (
                0.0, 7.908509740317623, 0.0, 0.0, 0.0)),
            "claims_lapse": (1444.8097189804432, 10.628002102634099, (
                0.0, 8.22995378028021, 0.0, 0.0, 0.0)),
            "claims_transfer": (2205.886893321996, 16.258561796873135, (
                0.0, 12.585036366423864, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (9891.158820186696, 9891.158820186696, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (18751.352811451572, 66.93017468326332, (
                0.0, 0.0, 58.45625491232971, 21.918812513869923, 0.007711650151174618)),
            "expenses": (1915.3231861577192, 824.6399224085955, (
                0.0, 2.7036297275647687, 1.3398765316860155, 0.6857036847767213,
                0.006807323365649711)),
            "commissions": (1298.909617331588, 840.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-4669.9627212362975, 9833.470845955537, (
                0.0, -31.427129614586462, -59.79613144401573, -22.604516198646646,
                -0.014518973516824329)),
            "liability_cf": (4669.9627212362975, 9833.470845955537, (
                -0.0, 31.427129614586462, 59.79613144401573, 22.604516198646646,
                0.014518973516824329)),
        },
    },
    25: {"rows": 783, "months": (0, 195, 391, 586, 782),
        "result_cf": {
            "pols_if": (400.7948197633102, 1.0, (
                0.0, 0.7752067046926661, 0.6366261341160924, 0.24643186595810607,
                8.601098592725756e-05)),
            "pols_annuity_pay": (202.42110349450462, 0.720505280902654, (
                0.0, 0.0, 0.6366261341160924, 0.24643186595810607, 8.601098592725756e-05)),
            "premiums": (28234.584549223393, 1523.6371227021832, (
                0.0, 1492.2729065333822, 0.0, 0.0, 0.0)),
            "zulagen": (4055.340746162311, 465.1258744407738, (
                0.0, 135.66117332121655, 0.0, 0.0, 0.0)),
            "claims_death": (1103.085418859449, 15.14769181583855, (
                0.0, 8.110109562741389, 0.0, 0.0, 0.0)),
            "claims_lapse": (1466.2622486975301, 10.756368470478407, (
                0.0, 8.439747695333752, 0.0, 0.0, 0.0)),
            "claims_transfer": (2238.746387116816, 16.455156187889344, (
                0.0, 12.906137908174232, 0.0, 0.0, 0.0)),
            "claims_lumpsum": (10010.041918524217, 10010.041918524217, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (19029.584206655265, 67.73461698201386, (
                0.0, 0.0, 59.84914822702012, 23.16703082581641, 0.008085882702663083)),
            "expenses": (1928.6397835807, 824.6899224085954, (
                0.0, 2.7317562075360424, 1.3555109969262609, 0.7161452522168078,
                0.0070529008460351195)),
            "commissions": (1304.382553068416, 840.0, (
                0.0, 24.419011197818982, 0.0, 0.0, 0.0)),
            "net_cf": (-4790.8172211166875, 9953.157884789316, (
                0.0, 1571.327317282994, -61.204659223946386, -23.88317607803322,
                -0.015138783548698203)),
            "liability_cf": (4790.8172211166875, 9953.157884789316, (
                -0.0, -1571.327317282994, 61.204659223946386, 23.88317607803322,
                0.015138783548698203)),
        },
    },
}
# END generated fingerprint: Riester_DE_SEC
