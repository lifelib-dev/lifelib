"""Index_DE_SEC: the Indexpolice in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the policy year under way, whose premium is behind and whose credits are
ahead, and the one that closes in month 0; a contract that has changed since issue; what of
today's basis reaches a policy, and when; the index path every policy shares and the
election each keeps; the floor under the surrender value, the guarantee and the caps; and
C4, the compiled model against modelx, on the splice grid, at the contract's extremes and
where the caps bind (DELIB-SEC-PLAN.md §5, §6.5).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import dataclasses
import math
import shutil

import numpy as np
import pandas as pd
import pytest

from de_registry import model_path, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    SEC_FULL, Cases, SecTests, Spliced, cases, close, first_refusal, point, put, raised,
    reading, run_sec, s_model, sec_model, spliced)
from de_sec_support import (
    _index_c4_also, compiled_case, compiled_mismatches, frame_mismatches, run_compiled)

SEC = "Index_DE_SEC"
FILE = "model_point_table_sec.csv"
RETURNS, PARAMS = "index_return_table.csv", "index_param_table.csv"
SURPLUS, ELECTION = "surplus_rate_table.csv", "election_table.csv"
MORT, LAPSE, FREQ = "mort_table.csv", "lapse_table.csv", "freq_load_table.csv"
MONTHS = [f"m{m:02d}" for m in range(1, 13)]


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    t = 12 * proj["proj_len_y_max"] + data["future_horizon_mth"] + 2
    k = proj["proj_len_y_max"] + 2
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "k": k, ("k", "timing"): (k, 13), ("k", "m"): (k, 13)}


def _ten_more_years(table):
    """An edit of a table on the valuation clock: its first ten years again after its last,
    for a policy issued ten years after the valuation date."""
    more = table[table["t"] < 10]
    return pd.concat([table, more.assign(t=more["t"] + table["t"].max() + 1)],
                     ignore_index=True)


LONGER = {name: _ten_more_years for name in (RETURNS, PARAMS, SURPLUS)}


def _extremes():
    """The longest frames the contract allows: forty years to *Rentenbeginn*, from 25 to 65
    under a Cap and from 30 to 70 under a Quote, each issued at the valuation date and 120
    months after it."""
    table = CASES.committed()
    cap = table.loc[[1]].assign(entry_age=25, ann_start_age=65, prem_term_y=40)
    quote = table.loc[[3]].assign(entry_age=30, ann_start_age=70, prem_term_y=40)
    rows = pd.concat([cap, quote, cap.assign(duration_mth=-120),
                      quote.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), LONGER


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


def _by_year(table):
    """The Caps and Quotes with a level of their own each year, so that a year read out of
    place shows: the shipped ones are level."""
    step = 1.0 + 0.05 * (table["t"] % 7)
    return table.assign(cap=table["cap"] * step, quote=table["quote"] * step)


def _own_paths(table):
    """Each row whose month 0 is not S's on the index path S carries there, and the two
    files with those paths added.

    S reads a path from issue and SEC from the valuation date, so the path of a row at S's
    month ``d`` is S's moved ``d`` months, and its Caps and Quotes are S's moved by the
    *Indexjahre* begun before the valuation date.  What the move leaves without a number, a
    month S has not reached or one before issue, holds one that would show.
    """
    returns = pd.read_csv(CASES.folder / RETURNS)
    params = _by_year(pd.read_csv(CASES.folder / PARAMS))
    paths = {name: rows.sort_values("t")[MONTHS].to_numpy().ravel()
             for name, rows in returns.groupby("index_id")}
    declared = {name: rows.sort_values("t")[["cap", "quote"]].to_numpy()
                for name, rows in params.groupby("index_id")}
    ids, more_returns, more_params = [], {}, {}
    for name, d in zip(table["index_id"], table["source_mth"]):
        own = name if d == 0 else f"{name}-{'M' if d > 0 else 'F'}{abs(d)}"
        ids.append(own)
        if d == 0 or own in more_returns:
            continue
        path, by_year = paths[name], declared[name]
        years = len(by_year) + max(-d // 12 + 1, 0)
        month, year = np.arange(12 * years) + d, np.arange(years) - (-d // 12)
        there = (month >= 0) & (month < len(path))
        months = np.full(12 * years, 0.5)
        months[there] = path[month[there]]
        there = (year >= 0) & (year < len(by_year))
        shifted = np.full((years, 2), 0.9)
        shifted[there] = by_year[year[there]]
        more_returns[own] = pd.DataFrame(months.reshape(-1, 12), columns=MONTHS).assign(
            index_id=own, t=range(years))
        more_params[own] = pd.DataFrame(shifted, columns=["cap", "quote"]).assign(
            index_id=own, t=range(years))
    return table.assign(index_id=ids), {
        RETURNS: pd.concat([returns, *more_returns.values()], ignore_index=True),
        PARAMS: pd.concat([params, *more_params.values()], ignore_index=True)}


IN_FORCE, LATER = "on a policy in force", "part-way through a policy year after the first"
BY_CAP = "part-way through an Indexjahr its Cap pays"
BY_QUOTE = "part-way through an Indexjahr its Quote pays"
YEARS_0, YEARS_1 = ("a whole number of years, 0 or more",
                    "a whole number of years, 1 or more")
DUE = "while a premium is still to fall due"
BEARS = "while one of the first five premiums is still to fall due"
ACCOUNT = ("av_pp_init", "av_min_pp_init", "guar_locked_init", "prem_paid_init",
           "acq_charge_pp_init", "freq_load_init")
YEAR = ("index_base_pp_init", "elect_index_init", "surplus_rate_init", "index_cap_init",
        "index_quote_init", "index_sum_init", "index_return_year_init")
# Point 14 paid up after its one premium, on a tariff that took the whole charge from it:
# 2,400 less 1,620 and 72, and less 324 and 72 on the five-year spread, the charge on the
# account off each and the year's interest on it.
PAID_UP = {"prem_term_y": 1, "av_pp_init": 713.29, "av_min_pp_init": 2_018.98}


def _blank(*columns):
    """``{column: None}``, what :attr:`Cases.unread` writes."""
    return dict.fromkeys(columns)


CASES = Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).  The
    # acquisition charge above its cap, and taken over three years, so that the § 169 Abs. 3
    # account, which takes it over five, stands above the policy's own and floors its
    # surrender value.  And a current Rentenfaktor above the guaranteed one.
    refs={"exp_infl": 0.0, "acq_cost_rate": 0.03, "zill_years": 3.0,
          "rentenfaktor_curr": 30.0},
    edits={PARAMS: _by_year, SURPLUS: _ten_more_years},
    sec_inputs=_own_paths,
    # Branches S's own points leave: a paying term shorter than either spread, half of each
    # arm under the Quote, and a death benefit its floor sets for years; a single premium
    # part-way to the sichere Verzinsung, taken as an annuity; and a guarantee that binds
    # under a Stornoabzug, on a policy issued at the shortest Aufschubdauer.  And two that
    # S has in force and today's bounds would not issue: one from 22 to a Rente at 60, one
    # from 62 to 72.
    variants={101: (4, {"policy_id": "IDX-V00101", "payoff_form": "quote",
                        "index_id": "houseidx_vol5", "elect_id": "half_half",
                        "prem_term_y": 2, "death_min_rate": 1.25, "surr_charge_on": 0}),
              102: (7, {"policy_id": "IDX-V00102", "elect_id": "switch_at_15",
                        "entry_age": 45, "ann_option": "annuity"}),
              103: (6, {"policy_id": "IDX-V00103", "ann_start_age": 62, "prem_term_y": 12,
                        "guar_level": 1.0, "elect_id": "always_safe", "guar_rate": 0.0}),
              104: (8, {"policy_id": "IDX-V00104", "entry_age": 22, "ann_start_age": 60}),
              105: (13, {"policy_id": "IDX-V00105", "entry_age": 62, "ann_start_age": 72,
                         "prem_term_y": 10})},
    splices=((1, 1), (1, 11), (1, 101), (2, 34), (3, 41), (4, 12), (5, 100), (6, 13),
             (7, 30), (8, 100), (9, 71), (9, 143), (10, 179), (10, 185), (12, 443),
             (13, 150), (101, 7), (101, 25), (102, 185), (103, 71), (105, 65),
             # the full grid's
             (1, 12), (1, 13), (1, 59), (2, 125), (2, 323), (3, 12), (4, 3), (4, 383),
             (5, 263), (6, 179), (7, 1), (7, 12), (7, 143), (8, 323), (9, 60), (10, 180),
             (11, 17), (12, 6), (13, 71), (101, 24), (102, 180), (103, 143), (104, 449)),
    futures=((1, 1), (4, 120), (3, 13), (7, 5), (12, 24), (101, 40)),
    full=frozenset({(1, 12), (1, 13), (1, 59), (2, 125), (2, 323), (3, 12), (4, 3),
                    (4, 383), (5, 263), (6, 179), (7, 1), (7, 12), (7, 143), (8, 323),
                    (9, 60), (10, 180), (11, 17), (12, 6), (13, 71), (101, 24), (102, 180),
                    (103, 143), (104, 449), (7, -5), (12, -24), (101, -40)}),
    coded={"pols_if_at": ("BEF_DECR", "AFT_DEATH", "AFT_LAPSE"),
           "claims": ("DEATH", "LAPSE", "MATURITY")},
    # A restated row has an index path of its own (_own_paths); it opens on S's state at its
    # own month and not at S's month 0, and in a policy year of its own.  The ratio is over
    # the policy years of each model's own frame.  And S's sweep reads the index by policy
    # year in the month after Rentenbeginn too, where SEC has none.  Two tests below compare
    # the last three with S's, year by year.
    splice_exempt=frozenset({"index_id", "av_pp_init", "guar_locked_init", "prem_paid_init",
                             "k_start", "index_budget_ratio", "index_return",
                             "index_return_capped"}),
    policy_years="k",
    # In the policy year under way the premium, the charges on it and the charge on the
    # account are behind the valuation date; the accounts, the premiums paid and the
    # guarantee on them are at that date and no longer at the anniversary; and the policies
    # are those in force at it, their exits those after it.
    # test_the_policy_year_under_way_is_s_s_from_there_on compares each of them.
    year_exempt=frozenset({
        "prem_base_pp", "prem_gross_pp", "prem_charge_acq_pp", "prem_charge_acq_min_pp",
        "prem_charge_adm_pp", "prem_to_av_pp", "prem_to_av", "av_charge_pp", "av_charge",
        "av_pp", "av_pp_at", "av_min_pp", "av_min_pp_at", "prem_paid_pp", "guar_floor_pp",
        "guar_cap_pp", "av", "av_at", "guar_int", "pols_death_year", "pols_lapse_year",
        "av_released"}),
    annual=frozenset({"result_cf_annual", "result_index"}),
    # av_at counts policies too, and no report or check reads it: a test below does.
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_if_y", "pols_death", "pols_lapse", "pols_maturity", "pols_death_year",
        "pols_lapse_year", "pols_surv_year_end", "premiums", "claims", "expenses", "net_cf",
        "liability_cf", "prem_to_av", "av_charge", "guar_int", "surplus_credit",
        "index_credit", "av", "av_released"}),
    valuation_clock=("inflation_factor",),
    held=((FREQ, lambda t: t.assign(freq_load=t["freq_load"] + 0.01),
           ("freq_load", ("prem_gross_pp", (0,)), ("premiums", (0,)))),
          ("acq_expense_rate", 0.03, (("exp_acq_pp", (0,)), ("expenses", (0,)))),
          *((rate, 0.02, ("acq_charge_pp", ("prem_charge_acq_pp", (1,)),
                          ("prem_charge_acq_min_pp", (1,))))
            for rate in ("acq_cost_rate", "zill_cap_rate"))),
    columns={
        "policy_count": ("a number, 0 or more", (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": (YEARS_0, (-1,)),
        "ann_start_age": (YEARS_0, (-1,)),
        "prem_gross_pp": (f"a number above 0 {DUE}", (0.0, -1.0)),
        "prem_term_y": (YEARS_1, (0,)),
        "guar_level": ("a number from 0 to 1", (-0.1, 1.1, 90.0)),
        "guar_rate": ("a number from 0 to 0.1", (-0.01, 0.11, 1.0, 2.75)),
        "death_min_rate": ("a number from 0 to 2", (-0.1, 2.1, 50.0)),
        "surr_charge_on": ("0 or 1", (-1, 2, 0.5)),
        "av_pp_init": (f"a number above 0 {IN_FORCE}", (0.0, -1.0)),
        "av_min_pp_init": (f"a number above 0 {IN_FORCE} before its final policy year",
                           (0.0, -1.0)),
        "guar_locked_init": (f"a number, 0 or more, {IN_FORCE}", (-1.0,)),
        "prem_paid_init": (f"a number above 0 {IN_FORCE} with a guar_level or a "
                           "death_min_rate", (0.0, -1.0)),
        "acq_charge_pp_init": (f"a number, 0 or more, {BEARS}", (-1.0,)),
        "freq_load_init": (f"a number from 1 to 2 {DUE}", (0.0, 0.05, 2.1, 105.0)),
        "index_base_pp_init": (f"a number above 0 {LATER}", (0.0, -1.0)),
        "elect_index_init": (f"a number from 0 to 1 {LATER}", (-0.1, 1.1, 100.0)),
        "surplus_rate_init": (
            "a number from 0 to 0.2 part-way through a policy year with a sichere "
            "Verzinsung", (-0.01, 0.21, 1.0, 2.5)),
        "index_cap_init": (f"a number above 0 and at most 1 {BY_CAP}", (0.0, 1.1, 3.0)),
        "index_quote_init": (f"a number above 0 and at most 10 {BY_QUOTE}",
                             (0.0, 10.1, 60.0)),
        "index_sum_init": (f"a number from -1 to 1 {BY_CAP}", (-1.1, 1.1, 5.85)),
        "index_return_year_init": (f"a number from -1 to 1 {BY_QUOTE}", (-1.1, 1.1, 7.57)),
    },
    read_on={**dict.fromkeys(ACCOUNT, (8, 13)), "acq_charge_pp_init": (13, 14),
             "index_base_pp_init": (15, 16), "elect_index_init": (15, 21),
             "surplus_rate_init": (21, 22), "index_cap_init": (15, 20),
             "index_quote_init": (16, 17), "index_sum_init": (15, 20),
             "index_return_year_init": (16, 17)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a paying term past Rentenbeginn", put(1, prem_term_y=28),
         f"{FILE}: prem_term_y must be at most ann_start_age less entry_age; it is not at "
         "point_id [1]"),
        ("credits the account does not hold", put(8, guar_locked_init=50_501.0),
         f"{FILE}: guar_locked_init must be at most av_pp_init, which holds every credit; "
         "it is not at point_id [8]"),
        *((f"a shadow no spread explains, point {label}",
           put(label, av_min_pp_init=shadow),
           f"{FILE}: av_min_pp_init must be at most half as much again as av_pp_init and "
           f"acq_charge_pp_init together; it is not at point_id [{label}]")
          for label, shadow in ((8, 81_076.0), (13, 15_751.0))),
        ("a shadow of its own under a charge of nothing",
         put(14, acq_charge_pp_init=0.0, av_min_pp_init=3_029.0),
         f"{FILE}: av_min_pp_init must be at most half as much again as av_pp_init and "
         "acq_charge_pp_init together; it is not at point_id [14]"),
        *((f"a charge above its {n} premiums",
           put(14, prem_term_y=term, acq_charge_pp_init=charge),
           f"{FILE}: acq_charge_pp_init must be at most the first five premiums, those "
           "paid and those still to fall due; it is not at point_id [14]")
          for n, term, charge in (("five", 27, 12_121.0), ("two", 2, 4_849.0))),
        *((f"the premiums paid of {case}", put(label, prem_paid_init=paid),
           f"{FILE}: av_pp_init must be at most half as much again as prem_paid_init and "
           "guar_locked_init together, with interest at guar_rate; it is not at point_id "
           f"[{label}]")
          for case, label, paid in (("three instalments of twelve", 18, 630.0),
                                    ("half a year for the first", 18, 1_200.0),
                                    ("one year for nine", 15, 2_400.0))),
        ("an account past what was paid and credited", put(8, av_pp_init=84_280.0),
         f"{FILE}: av_pp_init must be at most half as much again as prem_paid_init and "
         "guar_locked_init together, with interest at guar_rate; it is not at point_id "
         "[8]"),
        *((f"a premium to come of {case}", put(label, prem_gross_pp=premium),
           f"{FILE}: prem_gross_pp must be at most ten times a year's average of "
           f"prem_paid_init; it is not at point_id [{label}]")
          for case, label, premium in (("the whole term", 15, 64_800.0),
                                       ("more than ten times those paid", 14, 24_000.01))),
        *((f"an acquisition charge of {charge}", put(14, acq_charge_pp_init=charge),
           f"{FILE}: acq_charge_pp_init must be 0, or a thousandth of prem_gross_pp or "
           "more; it is not at point_id [14]") for charge in (0.025, 2.39)),
        ("no surcharge for a last premium due at t = 0",
         put(23, duration_mth=132, prem_paid_init=33_000.0, freq_load_init=None),
         f"{FILE}: freq_load_init must be a number from 1 to 2 {DUE}; it is not at "
         "point_id [23]"),
        ("no premium where the last is due at t = 0",
         put(23, duration_mth=132, prem_paid_init=33_000.0, prem_gross_pp=None),
         f"{FILE}: prem_gross_pp must be a number above 0 {DUE}; it is not at point_id "
         "[23]"),
        *((f"no premiums paid under {promise} alone",
           put(8, **{other: 0.0}, prem_paid_init=None),
           f"{FILE}: prem_paid_init must be a number above 0 {IN_FORCE} with a guar_level "
           "or a death_min_rate; it is not at point_id [8]")
          for promise, other in (("a death benefit's floor", "guar_level"),
                                 ("a Garantieniveau", "death_min_rate"))),
        *((f"{case} where nothing is read", put(label, **{column: value}),
           f"{FILE}: {column} must be a number, or blank; it is not at point_id [{label}]")
          for case, label, column, value in (
              ("a text", 15, "index_quote_init", "none"),
              ("an infinity", 23, "prem_gross_pp", math.inf),
              ("a text on new business", 3, "av_pp_init", "-"))),
        ("no shadow in the last month a surrender is paid",
         put(22, duration_mth=431, av_min_pp_init=None),
         f"{FILE}: av_min_pp_init must be a number above 0 {IN_FORCE} before its final "
         "policy year; it is not at point_id [22]"),
        ("a base the account does not hold", put(15, index_base_pp_init=23_051.0),
         f"{FILE}: index_base_pp_init must be at most av_pp_init, which holds it; it is "
         "not at point_id [15]"),
        ("capped months that sum past their Cap", put(15, index_sum_init=0.152),
         f"{FILE}: index_sum_init must be at most index_cap_init for each month of the "
         "Indexjahr behind month 0; it is not at point_id [15]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in ACCOUNT + YEAR),
        *((f"{column} in the first policy year", put(18, **{column: 0.5}),
           f"{FILE}: {column} must be 0 in the first policy year; it is not at point_id "
           "[18]")
          for column in ("guar_locked_init", "index_base_pp_init")),
        ("an anniversary with the Indexjahr it closes",
         put(15, duration_mth=108, index_sum_init=0.089),
         f"{FILE}: index_base_pp_init must be 0 where duration_mth is a multiple of 12 "
         "(give the balances after the close of its Indexjahr, or those before it with "
         "duration_mth one month fewer); it is not at point_id [15]"),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a premium form that is neither", put(5, prem_form="flexible"),
         f"{FILE}: prem_form must be level or single; it is not at point_id [5]"),
        ("a single premium paid twice", put(7, prem_term_y=2),
         f"{FILE}: prem_term_y must be 1 on a single point; it is not at point_id [7]"),
        ("a Zahlweise with no row", put(5, prem_freq="weekly"),
         f"{FREQ} has no row for the prem_freq of point_id [5]"),
        ("a payoff design that is neither", put(5, payoff_form="corridor"),
         f"{FILE}: payoff_form must be cap or quote; it is not at point_id [5]"),
        ("an index with no path", put(5, index_id="eqidx"),
         f"{RETURNS} has no path for the index_id of point_id [5]"),
        ("an election with no path", put(5, elect_id="never"),
         f"{ELECTION} has no election for the elect_id of point_id [5]"),
    ),
    tables=(
        ("returns without a month", RETURNS, lambda t: t.drop(columns="m07"),
         f"{RETURNS} has no m07 column"),
        ("no returns at all", RETURNS, lambda t: t.iloc[:0], f"{RETURNS} has no rows"),
        ("a blank index id", RETURNS, _cell("index_id", None, 5),
         f"{RETURNS}: index_id must not be blank; it is on line [5]"),
        ("a return below -1", RETURNS, _cell("m03", math.nextafter(-1.0, -2.0), 6),
         f"{RETURNS}: m03 must be a number from -1 to 1; it is not on line [6]"),
        ("a return in per cent", RETURNS, _cell("m12", 1.37, 7),
         f"{RETURNS}: m12 must be a number from -1 to 1; it is not on line [7]"),
        ("a year of returns missing", RETURNS, lambda t: t.drop(index=9),
         f"{RETURNS}: the years t of index eqidx_vol17 must run from 0 without a gap or a "
         "repeat"),
        ("returns that stop at year 20", RETURNS, lambda t: t[t["t"] < 20],
         f"point_id 1: {RETURNS} has no return of its index at month t = 240"),
        ("no Quotes", PARAMS, lambda t: t.drop(columns="quote"),
         f"{PARAMS} has no quote column"),
        ("no Caps and Quotes at all", PARAMS, lambda t: t.iloc[:0],
         f"{PARAMS} has no rows"),
        ("Caps for a blank index", PARAMS, _cell("index_id", None),
         f"{PARAMS}: index_id must not be blank; it is on line [2]"),
        ("a Cap of nothing", PARAMS, _cell("cap", 0.0, 3),
         f"{PARAMS}: cap must be a number above 0 and at most 1; it is not on line [3]"),
        ("a Quote in per cent", PARAMS, _cell("quote", 60.0, 4),
         f"{PARAMS}: quote must be a number above 0 and at most 10; it is not on line [4]"),
        ("a year of Caps twice", PARAMS, _cell("t", 2, 5),
         f"{PARAMS}: the years t of index eqidx_vol17 must run from 0 without a gap or a "
         "repeat"),
        ("an index without Caps", PARAMS, lambda t: t[t["index_id"] != "houseidx_vol5"],
         f"{PARAMS} has no Cap and Quote for the index_id of point_id [3, 17]"),
        ("Caps that stop at year 20", PARAMS, lambda t: t[t["t"] < 20],
         f"point_id 1: {PARAMS} has no Cap of its index at t = 20"),
        ("Quotes that stop at year 20", PARAMS,
         lambda t: t[(t["index_id"] != "houseidx_vol5") | (t["t"] < 20)],
         f"point_id 3: {PARAMS} has no Quote of its index at t = 20"),
        ("a declaration without its column", SURPLUS,
         lambda t: t.drop(columns="surplus_rate"), f"{SURPLUS} has no surplus_rate column"),
        ("no declaration at all", SURPLUS, lambda t: t.iloc[:0], f"{SURPLUS} has no rows"),
        ("a declaration in per cent", SURPLUS, _cell("surplus_rate", 1.0, 4),
         f"{SURPLUS}: surplus_rate must be a number from 0 to 0.2; it is not on line [4]"),
        ("a year of the declaration missing", SURPLUS, lambda t: t.drop(index=3),
         f"{SURPLUS}: the years t must run from 0 without a gap or a repeat"),
        ("a declaration that stops at year 20", SURPLUS, lambda t: t.head(20),
         f"point_id 1: {SURPLUS} has no rate at t = 20"),
        ("elections without their share", ELECTION, lambda t: t.drop(columns="w"),
         f"{ELECTION} has no w column"),
        ("no elections at all", ELECTION, lambda t: t.iloc[:0], f"{ELECTION} has no rows"),
        ("a blank election id", ELECTION, _cell("elect_id", None),
         f"{ELECTION}: elect_id must not be blank; it is on line [2]"),
        ("a share past 1", ELECTION, _cell("w", math.nextafter(1.0, 2.0), 3),
         f"{ELECTION}: w must be a number from 0 to 1; it is not on line [3]"),
        ("a year of an election missing", ELECTION, lambda t: t.drop(index=0),
         f"{ELECTION}: the policy years t of election always_index must run from 0 without "
         "a gap or a repeat"),
        ("elections that stop at year 20", ELECTION, lambda t: t[t["t"] < 20],
         f"point_id 1: {ELECTION} has no share of its election at t = 20"),
        ("mortality without a rate column", MORT, lambda t: t.drop(columns="qx"),
         f"{MORT} has no qx column"),
        ("no mortality at all", MORT, lambda t: t.iloc[:0], f"{MORT} has no rows"),
        ("a mortality sex that is neither", MORT, _cell("sex", "X", 6),
         f"{MORT}: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", MORT, _cell("age", 151, 7),
         f"{MORT}: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", MORT, _cell("qx", math.nextafter(1.0, 2.0), 8),
         f"{MORT}: qx must be a number from 0 to 1; it is not on line [8]"),
        ("a gap in the ages", MORT, lambda t: t.drop(index=9),
         f"{MORT}: the ages of sex M must run from 20 to 100 without a gap or a repeat"),
        ("mortality that stops at 60", MORT, lambda t: t[t["age"] <= 60],
         f"point_id 1: {MORT} has no rate at age 61"),
        ("mortality that starts at 31", MORT, lambda t: t[t["age"] > 30],
         f"point_id 12: {MORT} has no rate at age 30"),
        ("surrenders without their column", LAPSE, lambda t: t.drop(columns="lapse_rate"),
         f"{LAPSE} has no lapse_rate column"),
        ("no surrenders at all", LAPSE, lambda t: t.iloc[:0], f"{LAPSE} has no rows"),
        ("a surrender rate below 0", LAPSE, _cell("lapse_rate", -0.01, 4),
         f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a year of surrenders missing", LAPSE, lambda t: t.drop(index=0),
         f"{LAPSE}: the policy years t must run from 0 without a gap or a repeat"),
        ("surrenders that stop at year 20", LAPSE, lambda t: t.head(20),
         f"point_id 1: {LAPSE} has no rate at t = 20"),
        ("surcharges without their column", FREQ, lambda t: t.drop(columns="freq_load"),
         f"{FREQ} has no freq_load column"),
        ("a Zahlweise twice", FREQ, lambda t: pd.concat([t, t.head(1)]),
         f"{FREQ}: prem_freq must appear once; it does not at prem_freq ['annual']"),
        ("a surcharge without its 1", FREQ, _cell("freq_load", 0.02, 3),
         f"{FREQ}: freq_load must be a number from 1 to 2; it is not at prem_freq "
         "['half_yearly']"),
    ),
    # Point 7 pays a single premium, so no paying term is in the way of its ages.
    not_issued=(
        ("a life under 25", 7, {"entry_age": 24},
         "entry_age 24 is below entry_age_min, 25"),
        ("a life past 55", 7, {"entry_age": 56},
         "entry_age 56 is above entry_age_max, 55"),
        ("a life past 55, issued later", 24, {"entry_age": 56, "prem_term_y": 5},
         "entry_age 56 is above entry_age_max, 55"),
        ("a Rentenbeginn before 62", 7, {"ann_start_age": 61},
         "ann_start_age 61 is below ann_start_age_min, 62"),
        ("a Rentenbeginn past 70", 7, {"ann_start_age": 71},
         "ann_start_age 71 is above ann_start_age_max, 70"),
        ("an Aufschubdauer of eleven years", 7, {"ann_start_age": 66},
         "an Aufschubdauer of 11 years is below proj_len_y_min, 12"),
        ("an Aufschubdauer of forty-one", 7, {"entry_age": 25, "ann_start_age": 66},
         "an Aufschubdauer of 41 years is above proj_len_y_max, 40"),
        ("the same on a policy in force", 8, {"entry_age": 25, "ann_start_age": 66},
         "an Aufschubdauer of 41 years is above proj_len_y_max, 40"),
        ("in force past its Rentenbeginn", 8, {"duration_mth": 324},
         "duration_mth 324 is at or past Rentenbeginn, policy month 324"),
        *((f"an acquisition charge of nothing, {case}", label, {"acq_charge_pp_init": 0.0},
           "acq_charge_pp_init must be above 0 while a premium that bears the charge is "
           "still to fall due")
          for case, label in (("four premiums to go", 14), ("one to go", 13))),
    ),
    # At an anniversary and part-way; the Cap, the Quote, both arms and the safe one; the
    # first policy year; a premium that is over; and one issued later.
    sampled=(1, 8, 15, 16, 18, 19, 21, 22, 23, 24),
    # A quarter less of these is no state, or moves nothing where it is: the account may not
    # stand below its shadow by that much, which floors a surrender value only from above;
    # the ledger and the premiums paid matter where the guarantee binds; no surcharge is
    # below 1; and the declared rate is a cash flow's under the sichere Verzinsung alone.
    moves={"av_pp_init": (8, 49_000.0), "av_min_pp_init": (8, 51_000.0),
           "guar_locked_init": (8, 50_000.0), "prem_paid_init": (20, 16_200.0),
           "freq_load_init": (8, 1.1), "surplus_rate_init": (21, 0.02),
           "index_quote_init": (16, 0.45), "index_return_year_init": (16, 0.05)},
    unread=(
        ("what a single premium was, once paid", 19, {},
         _blank("prem_gross_pp", "freq_load_init", "acq_charge_pp_init")),
        ("a premium past the paying term", 23, {},
         _blank("prem_gross_pp", "freq_load_init", "acq_charge_pp_init")),
        ("a premium once the last is paid", 23, {"duration_mth": 133},
         _blank("prem_gross_pp", "freq_load_init")),
        ("an acquisition charge once the fifth premium has fallen due", 17,
         {"duration_mth": 49}, _blank("acq_charge_pp_init")),
        ("a charge of nothing after it", 8, {}, {"acq_charge_pp_init": 0.0}),
        ("a rate for it after it", 8, {}, {"acq_charge_pp_init": 0.025}),
        ("the charge of a policy paid up that bore it at once", 14, PAID_UP,
         _blank("prem_gross_pp", "freq_load_init", "acq_charge_pp_init")),
        ("the same given as nothing", 14, PAID_UP, {"acq_charge_pp_init": 0.0}),
        ("a premium not the contract's once the last is paid", 23, {},
         {"prem_gross_pp": 500_000.0}),
        ("an Indexjahr at an anniversary", 14, {}, _blank(*YEAR)),
        ("an Indexjahr in the first policy year", 18, {}, _blank(*YEAR)),
        ("the Quote of a Cap policy", 15, {},
         _blank("surplus_rate_init", "index_quote_init", "index_return_year_init")),
        ("the Cap of a Quote policy", 16, {},
         _blank("surplus_rate_init", "index_cap_init", "index_sum_init")),
        ("either under the sichere Verzinsung", 21, {}, _blank(*YEAR[3:])),
        ("rates in per cent where nothing is read", 15, {},
         {"surplus_rate_init": 2.5, "index_quote_init": 60.0,
          "index_return_year_init": 0.9826}),
        ("premiums paid without a guarantee or a floor", 8,
         {"guar_level": 0.0, "death_min_rate": 0.0}, _blank("prem_paid_init")),
        ("the same where the charge is more than today's five premiums", 14,
         {"guar_level": 0.0, "death_min_rate": 0.0, "prem_gross_pp": 300.0},
         _blank("prem_paid_init")),
        ("a shadow in the final policy year", 22, {}, _blank("av_min_pp_init")),
        ("one no spread explains in that year", 22, {}, {"av_min_pp_init": 200_000.0}),
        ("a shadow as the final policy year opens", 22,
         {"duration_mth": 432, "prem_paid_init": 64_800.0, "index_base_pp_init": 0.0},
         _blank("av_min_pp_init")),
        ("an opening state on new business", 1, {}, _blank(*ACCOUNT, *YEAR)),
        ("an opening state before issue", 24, {}, _blank(*ACCOUNT, *YEAR)),
        ("a Zahlweise today's tariff has not", 8, {}, {"prem_freq": "weekly"}),
    ),
    past="Rentenbeginn",
    sizes=_sizes,
    extremes=_extremes,
    stale=("exp_infl", 0.5, "expenses", [13]),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The policy year under way


def _restated(spliced, futures=False):
    """``(case, S's ItemSpace, SEC's, S's month at t = 0)`` of the splice's restated rows,
    and of its points issued later: those of the default grid, or of the full one."""
    cases_ = [("derived", p, d) for p, d in CASES.splices]
    cases_ += [("future", p, -k) for p, k in CASES.futures if futures]
    for kind, p, d in cases_:
        if SEC_FULL or (p, d) not in CASES.full:
            yield (p, d), spliced.s_point(p), spliced.row(kind, p, d)[0], d


def test_the_policy_year_under_way_is_s_s_from_there_on(spliced):
    """In the policy year a policy is valued part-way through, what fell due as it began is
    zero, every balance stands where S's stood after it, and what is to come is S's.

    S gives that year whole.  Its premium, the charges on it and the charge on the account
    are behind the valuation date, so both accounts are S's after them at the three instants
    up to them, and S's own at the two still to come; the premiums paid and the guarantee on
    them hold that year's; the interest is the year's whole, on the policies in force at the
    valuation date; and the exits are those of the months left.  These are the cells of
    ``Cases.year_exempt``.
    """
    behind = ("prem_base_pp", "prem_gross_pp", "prem_charge_acq_pp",
              "prem_charge_acq_min_pp", "prem_charge_adm_pp", "prem_to_av_pp", "prem_to_av",
              "av_charge_pp", "av_charge")
    found, years = [], 0
    for case, s, p, d in _restated(spliced):
        k = d // 12
        assert p.k_start() == k and p.is_opening_year_y(k) is (d % 12 > 0), case
        assert not any(p.is_opening_year_y(y) for y in (k - 1, k + 1)), case
        if d % 12 == 0:
            continue
        years += 1
        n, left = s.pols_if(d), range(d, 12 * k + 12)
        deaths, lapses = (sum(s.cells[c](t) for t in left)
                          for c in ("pols_death", "pols_lapse"))
        want = {(name,): 0.0 for name in behind}
        for timing in ("BEF_PREM", "AFT_PREM", "AFT_CHARGE", "AFT_GUAR", "AFT_CREDIT"):
            then = "AFT_CHARGE" if timing in ("BEF_PREM", "AFT_PREM") else timing
            code = getattr(p, timing)
            want["av_pp_at", code] = s.av_pp_at(k, then)
            want["av_at", code] = s.av_pp_at(k, then) * n
            want["av_min_pp_at", code] = s.av_min_pp_at(k, then)
        want |= {
            ("av_pp",): s.av_pp_at(k, "AFT_CHARGE"),
            ("av_min_pp",): s.av_min_pp_at(k, "AFT_CHARGE"),
            ("av",): s.av_pp_at(k, "AFT_CHARGE") * n,
            ("prem_paid_pp",): s.prem_paid_pp(k + 1),
            ("guar_floor_pp",): s.guar_floor_pp(k + 1),
            ("guar_cap_pp",): s.guar_floor_pp(k + 1) + s.credit_cum_pp(k),
            ("pols_if_y",): n, ("guar_int",): s.guar_int_pp(k) * n,
            ("pols_death_year",): deaths, ("pols_lapse_year",): lapses,
            ("av_released",): (s.av_pp_at(k, "AFT_GUAR") * (deaths + lapses)
                               + s.av_pp(k + 1) * s.pols_maturity(12 * k + 11))}
        assert {name for name, *_ in want} - {"pols_if_y"} == CASES.year_exempt
        for (name, *code), value in want.items():
            got = p.cells[name](k, *code)
            if not close(got, value):
                found.append(f"{case}: {name}{(k, *code)} is {got!r}, S's {value!r}")
    assert years > 10 and not found, "\n".join(found)


def test_the_account_in_force_is_the_account_per_policy_on_its_own_count(spliced):
    """``av_at``, which no report reads, is ``av_pp_at`` on the policies the policy year
    opens with, S's at every instant of every later year."""
    for case, s, p, d in _restated(spliced, futures=True):
        for k in range(p.k_start() + (d > 0), p.proj_len_y()):
            for timing in ("BEF_PREM", "AFT_PREM", "AFT_CHARGE", "AFT_GUAR", "AFT_CREDIT"):
                got = p.av_at(k, getattr(p, timing))
                assert got > 0.0 or (k, timing) == (0, "BEF_PREM"), (case, k, timing)
                assert close(got, s.av_at(k, timing)), (case, k, timing)


def test_the_index_months_are_s_s_and_those_behind_are_refused(spliced):
    """By policy year and month of the *Indexjahr*, the index and the capped index are S's
    from month 0 to *Rentenbeginn*; and a month behind it, which the path does not hold, is
    refused by name rather than read from the path's own first year."""
    for case, s, p, d in _restated(spliced, futures=True):
        label = p.point_id()
        for k in range(p.k_start(), p.proj_len_y()):
            for m in range(1, 13):
                if 12 * k + m - 1 < d:
                    for cell in (p.index_return, p.index_return_capped):
                        assert raised(cell, k, m) == (
                            f"ValueError: point_id {label}: month {m} of Indexjahr {k} is "
                            "behind month 0"), (case, k, m)
                    continue
                assert p.index_return(k, m) == s.index_return(k, m), (case, k, m)
                assert p.index_return_capped(k, m) == s.index_return_capped(k, m), (
                    case, k, m)


def test_the_budget_ratio_is_of_the_policy_years_left(spliced, tmp_path):
    """``index_budget_ratio`` divides the credits of the projection's policy years by their
    budgets, the one under way whole; S's by the whole contract's.  A point that leaves the
    surplus of that year unsaid leaves the year out, its credit too."""
    parted = 0
    for case, s, p, d in _restated(spliced, futures=True):
        years = range(p.k_start(), p.proj_len_y())
        budget = sum(s.opt_budget_pp(k) for k in years)
        credit = sum(s.index_credit_pp(k) for k in years)
        want = credit / budget if budget > 0.0 else 0.0
        assert close(p.index_budget_ratio(), want), (case, p.index_budget_ratio(), want)
        parted += not close(want, s.index_budget_ratio(), 1e-3)
    assert parted > 5
    for label, s_point in ((8, 8), (13, 13)):
        twin = spliced.row("twin", s_point, None)[0]
        assert close(twin.index_budget_ratio(),
                     spliced.s_point(s_point).index_budget_ratio()), label
    table = put(15, surplus_rate_init=None)(CASES.committed())
    with reading(CASES.inputs(tmp_path, table), "unsaid") as model:
        p = point(model, 15)
        credit = sum(p.index_credit_pp(k) for k in range(9, 27))
        budget = sum(p.opt_budget_pp(k) for k in range(9, 27))
        assert p.index_credit_pp(8) > 0.0 == p.opt_budget_pp(8)
        assert p.index_budget_ratio() == pytest.approx(credit / budget, rel=1e-12)


@pytest.mark.parametrize("label", (15, 16, 17, 19))
def test_an_opening_state_is_what_the_files_give(label):
    """The opening columns of four rows, worked out here from the input files and the tariff
    of ``technical-notes.md``, no cell of either model read.

    The generator reads them off ``Index_DE_S``, so what the splice compares them with is
    the model they come from.  The four are valued part-way through an *Indexjahr*, under
    the Cap and the Quote, on level premiums and a single one.
    """
    row = CASES.committed().loc[label]
    k0, behind = divmod(int(row["duration_mth"]), 12)
    def path(name, columns):
        table = pd.read_csv(CASES.folder / name)
        return table[table["index_id"] == row["index_id"]].sort_values("t")[columns]
    returns, declared = path(RETURNS, MONTHS), path(PARAMS, ["cap", "quote"])
    elections = pd.read_csv(CASES.folder / ELECTION)
    share = elections.loc[(elections["elect_id"] == row["elect_id"])
                          & (elections["t"] == k0), "w"].item()
    premium, term = row["prem_gross_pp"], int(row["prem_term_y"])
    account = ledger = paid = base = 0.0
    for k in range(k0 + 1):
        base, due = account, premium if k < term else 0.0
        spread = min(5, term)
        charge = 0.025 * premium * term / spread if k < spread else 0.0
        account = (account + due - charge - 0.03 * due) * (1.0 - 0.0025)
        paid += due
        if k < k0:
            months, (cap, quote) = returns.iloc[k], declared.iloc[k]
            rate = (max(sum(min(r, cap) for r in months), 0.0)
                    if row["payoff_form"] == "cap"
                    else max(quote * (math.prod(1.0 + r for r in months) - 1.0), 0.0))
            ledger += rate * base
            account = account * (1.0 + row["guar_rate"]) + rate * base
    months, (cap, quote) = returns.iloc[k0, :behind], declared.iloc[k0]
    want = {"av_pp_init": account, "av_min_pp_init": account, "guar_locked_init": ledger,
            "prem_paid_init": paid, "freq_load_init": 1.0,
            "acq_charge_pp_init": 0.025 * premium * term, "index_base_pp_init": base,
            "elect_index_init": share, "surplus_rate_init": 0.025, "index_cap_init": cap,
            "index_quote_init": quote, "index_sum_init": sum(min(r, cap) for r in months),
            "index_return_year_init": math.prod(1.0 + r for r in months) - 1.0}
    assert behind and ledger > 0.0 and share == 1.0 and set(want) == set(CASES.spec.state)
    for column, value in want.items():
        assert row[column] == pytest.approx(value, rel=1e-12, abs=1e-15), column


def test_no_check_fails_on_what_a_point_may_leave_unsaid(tmp_path):
    """``Cases.unread`` again, for the checks: what no cash flow reads fails none of them.

    Nor does a sum of capped returns left beside a blank Cap on an *Indexjahr* that credits
    nothing, point 21's under the *sichere Verzinsung* and point 18's with its base of zero.
    """
    committed = CASES.committed()
    stale = {"index_cap_init": None, "index_sum_init": 0.3}
    states = [(label, {**given, **unsaid}) for _, label, given, unsaid in CASES.unread]
    rows = [put(label, **values)(committed.loc[[label]])
            for label, values in (*states, (21, stale), (18, stale))]
    table = pd.concat(rows).set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    with reading(CASES.inputs(tmp_path, table), "unsaid") as model:
        for label in table.index:
            p = point(model, label)
            checks = [name for name in p.cells
                      if name.startswith("check_") and not name.endswith("_resid")]
            assert len(checks) == 6
            assert [name for name in checks if not p.cells[name]()] == [], label


def test_each_check_sees_the_fault_it_is_for(tmp_path):
    """A residual that is zero whatever the model does says nothing: with one formula at
    fault, the check that guards it is False, on new business and on point 15, part-way
    through an *Indexjahr*, and on either standing for a million policies.

    The faults: the capital at *Rentenbeginn* left out of the cash flow, and out of the
    count; the year's credit given to the lives that left in it too; a surplus both spent
    and credited; an *Indexjahr* not floored at zero, and its months not capped.  The index
    rises 20 per cent in each month of one year and falls 10 in each of the next, so the
    seven months point 15's *Indexjahr* still has are each 17 points past their Cap.
    """
    wild = {RETURNS: lambda t: t.assign(**dict.fromkeys(MONTHS, 0.2 - 0.3 * (t["t"] % 2)))}
    million = CASES.committed().loc[[1, 15]].assign(policy_count=1e6)
    table = pd.concat([CASES.committed(), million.rename(index={1: 101, 15: 115})])
    labels = (1, 15, 101, 115)
    faults = {
        "check_net_cf": ("net_cf", "lambda t: premiums(t) - claims(t, DEATH) - "
                                   "claims(t, LAPSE) - expenses(t)"),
        "check_pols_roll_fwd": ("pols_maturity", "lambda t: 0.0"),
        "check_av_roll_fwd": ("index_credit",
                              "lambda k: index_credit_pp(k) * pols_if_y(k)"),
        "check_surplus_alloc": ("surplus_credit_pp",
                                "lambda k: surplus_rate(k) * index_base_pp(k)"),
        "check_lock_in": ("index_credit_rate", "lambda k: index_sum(k)"),
        "check_index_credit": ("index_return_capped_mth", "lambda t: index_return_mth(t)")}
    with reading(CASES.inputs(tmp_path, table, wild), "faults") as model:
        for check, (cell, fault) in faults.items():
            cells = model.Projection.cells[cell]
            shipped = cells.formula.source
            assert all(point(model, label).cells[check]() for label in labels), check
            cells.formula = fault
            for label in labels:
                assert point(model, label).cells[check]() is False, (check, label)
            if check == "check_index_credit":
                assert [point(model, label).check_index_credit_resid(8)
                        for label in (15, 115)] == pytest.approx([-7 * 0.17] * 2)
            cells.formula = shipped


@pytest.mark.parametrize("count", (1.0, 1e6), ids=("one-policy", "a-million"))
def test_a_cent_a_policy_fails_every_check(tmp_path, count):
    """A residual of one policy is held to the amounts of one policy, whatever
    ``policy_count`` is, and one of the block to the block's: a cent out per policy, or a
    hundredth of a point of the *Indexrendite*, or one policy in a million, is a check's
    False on one policy and on a million alike."""
    cent = {"check_net_cf": "lambda t: 0.01 * policy_count()",
            "check_av_roll_fwd": "lambda k: 0.01 * policy_count()",
            "check_pols_roll_fwd": "lambda t: 1e-6 * policy_count()",
            "check_surplus_alloc": "lambda k: 0.01", "check_lock_in": "lambda k: -0.01",
            "check_index_credit": "lambda k: -0.0001"}
    rows = CASES.committed().loc[[1, 15]].assign(policy_count=count)
    with reading(CASES.inputs(tmp_path, rows), "cent") as model:
        assert set(cent) == {name for name in model.Projection.cells
                             if name.startswith("check_") and name[-6:] != "_resid"}
        for check, fault in cent.items():
            assert all(point(model, label).cells[check]() for label in rows.index), check
            model.Projection.cells[check + "_resid"].formula = fault
            for label in rows.index:
                assert point(model, label).cells[check]() is False, (check, label)


def test_an_extract_s_amounts_may_be_rounded_to_the_cent(tmp_path):
    """Every restated row runs with its amounts in cents and its rates to six decimals: the
    relations ``Data`` asks for leave a rounded number room.  So does an *Indexjahr* whose
    five months all met a Cap of 3.2155 %, their sum of 16.0775 % given as 16.08 %; and no
    check fails on it where the seven months ahead meet that Cap too.  So do credits given a
    cent above the account, and an acquisition charge a cent above the premiums that bear
    it.  And an account may stand half as much again above the 48,000 paid and the 4,300
    credited, with eight years' interest at 0.9 per cent, 84,279.56, and a charge at a
    thousandth of a premium."""
    table = CASES.committed()
    amounts = [*ACCOUNT[:5], "index_base_pp_init"]
    rounded = table.assign(**{c: table[c].round(2) for c in amounts},
                           **{c: table[c].round(6) for c in YEAR[1:]})
    met = put(15, index_cap_init=0.032155, index_sum_init=0.1608)(table)
    rise = {RETURNS: lambda t: t.assign(**dict.fromkeys(MONTHS, 0.2))}
    with reading(CASES.inputs(tmp_path / "met", met, edits=rise), "met") as model:
        p = point(model, 15)
        assert p.index_sum(8) == pytest.approx(0.1608 + 7 * 0.032155, rel=1e-12)
        assert p.check_index_credit()
    for case, label, up in (
            ("credits", 8, {"guar_locked_init": 50_000.01}),
            ("charge", 14, {"acq_charge_pp_init": 12_000.01}),
            ("account", 8, {"av_pp_init": 84_279.0}),
            ("least", 14, {"acq_charge_pp_init": 2.4})):
        with reading(CASES.inputs(tmp_path / case, put(label, **up)(table)), case) as model:
            assert raised(model.Data.model_point_table) is None, case
    with (reading(model_path(SEC), "whole") as whole,
          reading(CASES.inputs(tmp_path, rounded), "cents") as cents):
        for label in table.index[table["row_kind"] == "derived"]:
            p, was = point(cents, label), point(whole, label)
            assert p.check_av_roll_fwd() and p.check_index_credit(), label
            assert frame_mismatches(was.result_cf(), p.result_cf(), rtol=1e-4) == [], label


def test_what_a_true_contract_might_hold_passes_right_or_wrong(tmp_path):
    """The page names what ``Data`` cannot tell from a true contract, and each runs: a Cap
    of 0.9 % given as 0.9, an instalment of 210 for the year's 2,400, the *Beitragssumme* of
    the whole term for what was paid, for the premiums of whole years the instalments paid
    so far, seven of twelve in a first year or one in a ninth, an *Indexjahr* without the
    month under way, and the balances from before the close of one at a multiple of 12.

    The last two are point 15's.  Given the sum of its four completed months, 3.30 %, and
    not of the five behind month 0, the fifth of which lost 3.70 %, it is credited 10.25 %
    for 6.55 %.  Given at its ninth anniversary the account from before the ninth year's
    close, with no base, it goes on from that, and the year's 1,487.98 is made nowhere.
    """
    table = CASES.committed()
    for i, (label, given) in enumerate((
            (18, {"index_cap_init": 0.9}),
            (18, {"prem_gross_pp": 210.0}),
            (18, {"prem_paid_init": 32 * 2_400.0}),
            (18, {"prem_paid_init": 7 * 210.0}),
            (15, {"prem_paid_init": 8 * 2_400.0 + 210.0}),
            (15, {"index_sum_init": 0.033}),
            (15, {"duration_mth": 108, "index_base_pp_init": 0.0}))):
        folder = CASES.inputs(tmp_path / str(i), put(label, **given)(table))
        with reading(folder, "taken") as model:
            p = point(model, label)
            assert p.result_cf().notna().all(axis=None) and p.check_av_roll_fwd(), i
            if "index_sum_init" in given:
                assert p.index_credit_pp(8) == pytest.approx(0.1025 * 19_407.244973881945)
            if "duration_mth" in given:
                assert p.av_pp(9) == p.av_pp_init() == pytest.approx(21_680.91, abs=0.005)


def test_a_value_no_cash_flow_reads_is_handed_on_as_given(tmp_path):
    """A number no cash flow reads is not replaced, whatever it is: the report shows what
    the extract holds, and a check that reads it reads that.  A blank alone is 0.

    Point 15, under a Cap and wholly in the index arm, gives its declared surplus and its
    Quote in per cent, and its first row shows an option budget of 2.5 times the base; point
    22, in its final policy year, a shadow of twice its account, and is shown a surrender
    value on it that nobody is paid; and point 23, past its paying term, a premium of -1.
    """
    odd = put(15, surplus_rate_init=2.5, index_quote_init=60.0)(CASES.committed())
    odd = put(22, av_min_pp_init=200_000.0)(put(23, prem_gross_pp=-1.0)(odd))
    blank = put(15, surplus_rate_init=None, index_quote_init=None)(CASES.committed())
    blank = put(22, av_min_pp_init=None)(put(23, prem_gross_pp=None)(blank))
    base, account = 19_407.244973881945, 96_460.65899834302
    for case, table, given in (("odd", odd, (2.5, 60.0, 200_000.0, -1.0)),
                               ("blank", blank, (0.0, 0.0, 0.0, 0.0))):
        with reading(CASES.inputs(tmp_path / case, table), case) as model:
            capped, last = point(model, 15), point(model, 22)
            assert (capped.surplus_rate_init(), capped.index_quote_init(),
                    last.av_min_pp_init(), model.Data.prem_gross_pp()[22]) == given
            assert capped.result_index()["opt_budget_pp"].iloc[0] == pytest.approx(
                given[0] * base, rel=1e-12)
            assert last.result_index()["cv_pp"].iloc[0] == pytest.approx(
                0.98 * max(account, given[2]) * 1.01, rel=1e-12)


def test_an_anniversary_less_than_a_month_ahead_is_given_either_way(tmp_path):
    """Two weeks before its ninth anniversary point 15 has begun 108 policy months.  Month 0
    then opens on the anniversary, and the balances are those after the close: no month
    makes the ninth *Indexjahr*'s interest and credit, its base is 0, and nothing else it
    ran on is read.  With the balances from before the close it is given 107 months, and the
    model closes the year in month 0.

    Either way the policy goes on as its row in the table does seven months on, each on the
    index path from its own valuation date: in the premiums and the benefits of every month,
    and in every annual amount from the tenth policy year on.
    """
    def later(months):
        """The index's paths from a valuation date so many months later."""
        def edit(t):
            t = t.sort_values(["index_id", "t"])
            paths = t[MONTHS].to_numpy().reshape(t["index_id"].nunique(), -1)
            moved = np.roll(paths, -months, axis=1).reshape(-1, 12)
            return t.assign(**dict(zip(MONTHS, moved.T)))
        return {RETURNS: edit}
    flows = ["pols_if", "premiums", "claims_death", "claims_lapse", "claims_maturity"]
    with reading(model_path(SEC), "whole") as model:
        p = point(model, 15)
        cash, years = p.result_cf(), p.result_index().loc[10:]
        returns = [p.index_return(8, m) for m in range(6, 12)]
        before = {"duration_mth": 107, "policy_count": p.pols_if(6),
                  "index_sum_init": p.index_sum_init() + sum(
                      min(r, p.index_cap_init()) for r in returns),
                  "index_return_year_init": (1.0 + p.index_return_year_init()) * math.prod(
                      1.0 + r for r in returns) - 1.0}
        after = {**before, "duration_mth": 108, "policy_count": p.pols_if(7),
                 "av_pp_init": p.av_pp(9), "av_min_pp_init": p.av_min_pp(9),
                 "guar_locked_init": p.credit_cum_pp(9), "index_base_pp_init": 0.0}
        close_of_year = (p.av_pp_init(), p.guar_int_pp(8), p.index_credit_pp(8), p.av_pp(9))
        assert [round(x, 2) for x in close_of_year] == [
            21_680.91, 216.81, 1_271.17, 23_168.89]
    for months, given in ((6, before), (7, after)):
        folder = CASES.inputs(tmp_path / str(months), put(15, **given)(CASES.committed()),
                              later(months))
        with reading(folder, "later") as model:
            q = point(model, 15)
            assert frame_mismatches(cash, q.result_cf(), t_offset=months, columns=flows,
                                    rtol=1e-12) == [], months
            assert frame_mismatches(years, q.result_index().loc[10:], rtol=1e-12) == [], (
                months)


def test_a_year_s_premium_is_whole_in_the_columns_whatever_the_zahlweise(sec_model):
    """Point 18 pays 210 a month and has paid three times.  As ``Index_DE_S`` takes a year's
    premium as the year opens, its columns hold all twelve, less the year's charges in the
    account, and no month of the projection shows the nine still to come."""
    p, year = point(sec_model, 18), 12 * 210.0
    charges = 0.03 * year + 0.025 * 2_400.0 * 32 / 5
    assert p.duration_mth_init() == 3 and p.prem_gross_pp(1) == year
    assert p.prem_paid_init() == year / 1.05 == 2_400.0
    assert p.av_pp_init() == pytest.approx((year - charges) * (1.0 - 0.0025), rel=1e-12)
    assert [p.premiums(t) > 0.0 for t in range(10)] == [False] * 9 + [True]


# ---------------------------------------------------------------------------
# A contract that has changed since issue, or is of another day


def test_a_contract_changed_since_issue_is_projected_as_it_stands(tmp_path):
    """What was paid is paid, what is still to come falls due at today's premium, the
    *Beitragssumme* is the two together, and the acquisition charge stays what it was struck
    at.  Each number is worked by hand.

    Point 14 has paid one premium of 2,400 of 27, and 324 of its charge of 1,620.  Its
    premium is cut to 1,200, or raised to 4,800: 26 premiums at the new one are to come, and
    the next four bear 324 each, where today's premium would give 162 or 648.  Cut to 300,
    it brings less than it bears, and the account makes up the rest.  Raised tenfold, it is
    the most ``Data`` takes for a true one.  Made paid-up, it has one premium and bears no
    more.  Its paying term cut to three years, it gives three times what each of the two
    premiums to come bears: 972 where that is the 324 struck, 1,944 where it is half of the
    1,296 left.  Point 8 has paid six premiums of its eight, two having been waived, and has
    the smaller account.  And point 19 has paid 10,000 into its *Einmalbeitrag* of 50,000.

    Point 17's premium was cut to 120 after the first.  Its account then falls in each year
    that bears the charge, part-way through the fourth and the fifth to about a seventh
    below the base that year opened with.
    """
    cut = [((17, {"duration_mth": mth, "prem_gross_pp": 120.0, "prem_paid_init": paid,
                  "guar_locked_init": 0.0, "index_base_pp_init": base,
                  "av_pp_init": account, "av_min_pp_init": account,
                  "acq_charge_pp_init": whole}), 5_520.0, 120.0, charge, 116.4 - charge)
           for mth, paid, base, account, whole, charge in (
               (41, 2_760.0, 1_629.41, 1_418.26, 1_620.0, 324.0),
               (53, 2_880.0, 1_432.44, 1_221.78, None, 0.0))]
    changed = (
        # (point, {column: value}), Beitragssumme, the premium of the next policy year, the
        # acquisition charge on it, and what of it reaches the account
        ((14, {"prem_gross_pp": 1_200.0}), 33_600.0, 1_200.0, 324.0, 840.0),
        ((14, {"prem_gross_pp": 4_800.0}), 127_200.0, 4_800.0, 324.0, 4_332.0),
        ((14, {"prem_gross_pp": 300.0}), 10_200.0, 300.0, 324.0, -33.0),
        ((14, {"prem_gross_pp": 24_000.0}), 626_400.0, 24_000.0, 324.0, 22_956.0),
        ((14, {"prem_term_y": 1, **_blank("prem_gross_pp", "freq_load_init",
                                          "acq_charge_pp_init")}), 2_400.0, 0.0, 0.0, 0.0),
        *(((14, {"prem_term_y": 3, "acq_charge_pp_init": 3 * charge}), 7_200.0, 2_400.0,
           charge, 2_328.0 - charge) for charge in (324.0, 648.0)),
        ((8, {"prem_paid_init": 36_000.0, "av_pp_init": 38_000.0,
              "av_min_pp_init": 38_000.0}), 150_000.0, 6_000.0, 0.0, 5_820.0),
        ((19, {"prem_paid_init": 60_000.0, "av_pp_init": 59_675.9,
               "av_min_pp_init": 59_675.9}), 60_000.0, 0.0, 0.0, 0.0), *cut)
    for i, ((label, given), total, premium, charge, invested) in enumerate(changed):
        folder = CASES.inputs(tmp_path / str(i), put(label, **given)(CASES.committed()))
        with reading(folder, "changed") as model:
            p = point(model, label)
            k, n = p.years_begun(), p.proj_len_y()
            assert p.prem_sum() == total == p.prem_paid_pp(n), i
            assert p.prem_gross_pp(k) == premium, i
            assert p.prem_charge_acq_pp(k) == p.prem_charge_acq_min_pp(k) == charge, i
            assert p.prem_to_av_pp(k) == pytest.approx(invested, rel=1e-12), i
            assert p.guar_floor_pp(n) == pytest.approx(0.9 * total, rel=1e-12), i
            assert p.db_pp(k) == max(p.av_pp_at(k, p.AFT_GUAR), 0.5 * total), i
            bears = range(k, min(5, p.prem_term_y())) if charge else ()
            assert [p.prem_charge_acq_pp(y) for y in range(k, n)] == [
                charge if y in bears else 0.0 for y in range(k, n)], i


def test_the_runner_prints_the_premium_still_to_fall_due(tmp_path):
    """``run_sec.py`` prints ``prem_gross_pp``, today's premium, and no average of those a
    changed contract has paid and will pay: 1,200 on point 14 cut to it, whose
    *Beitragssumme* is 27 times 1,244.44.  Where the table leaves the premium out, the last
    being paid, it says so."""
    table = put(14, prem_gross_pp=1_200.0)(CASES.committed())
    for label in (19, 23):
        table = put(label, prem_gross_pp=None)(table)
    runner = CASES.inputs(tmp_path, table).parent / "run_sec.py"
    shutil.copy(CASES.folder / "run_sec.py", runner)
    for label, pays in ((14, "1,200.00 EUR a year for 27 years, annual"),
                        (19, "a single premium, paid"),
                        (23, "premiums of 12 years, all paid")):
        first = run_sec(runner, str(label)).splitlines()[0]
        assert first.endswith(f" -> Rentenbeginn at 67, {pays}"), first


def test_the_acquisition_charge_is_the_contract_s_whatever_today_s_tariff(tmp_path):
    """The charge struck at issue is borne by the first ``zill_years`` premiums, and is
    asked for while one of them is still to fall due: ``Data`` asks until the fifth has,
    and ``proj_len`` on a tariff that takes more.

    Point 17, moved to 77 months, may leave it blank on the shipped tariff.  On one of eight
    premiums its eighth is still to come, and bears an eighth.  On one of three, point 13's
    fifth bears nothing, but its § 169 account a fifth, and it may not say 0.  And on a
    tariff that charges new business nothing, by its rate or by the cap on it, point 14 goes
    on bearing its 324, or runs on nothing where it says so.
    """
    table = put(17, duration_mth=77)(CASES.committed())
    unsaid = CASES.inputs(tmp_path / "unsaid", put(17, acq_charge_pp_init=None)(table))
    refusal = ("ValueError: point_id 17: acq_charge_pp_init must be above 0 while a "
               "premium that bears the charge is still to fall due")
    for refs, want in ({}, None), ({"zill_years": 7.0}, None), ({"zill_years": 8.0},
                                                               refusal):
        with reading(unsaid, "spread", refs) as model:
            assert raised(point(model, 17).result_cf) == want, refs
    with reading(CASES.inputs(tmp_path / "said", table), "said",
                 {"zill_years": 8.0}) as model:
        p = point(model, 17)
        assert [p.prem_charge_acq_pp(k) for k in (6, 7, 8)] == [0.0, 202.5, 0.0]
        assert p.prem_charge_acq_min_pp(7) == 0.0
    for charge, want in ((900.0, None), (0.0, refusal.replace("17", "13"))):
        folder = CASES.inputs(tmp_path / str(charge),
                              put(13, acq_charge_pp_init=charge)(table))
        with reading(folder, "three", {"zill_years": 3.0}) as model:
            assert raised(point(model, 13).result_cf) == want, charge
            assert want or [point(model, 13).prem_charge_acq_pp(4),
                            point(model, 13).prem_charge_acq_min_pp(4)] == [0.0, 180.0]
    none = CASES.inputs(tmp_path / "none", put(14, acq_charge_pp_init=0.0)(table))
    for rate in ("acq_cost_rate", "zill_cap_rate"):
        for folder, charge in ((model_path(SEC), 324.0), (none, 0.0)):
            with reading(folder, "free", {rate: 0.0}) as model:
                p = point(model, 14)
                assert raised(p.result_cf) is None, (rate, charge)
                assert p.prem_charge_acq_pp(1) == charge, rate
                assert point(model, 1).prem_charge_acq_pp(0) == 0.0, rate


def test_a_contract_longer_than_today_s_runs_once_the_bounds_are_widened(tmp_path):
    """Point 15 written from 20 to 67, forty-seven years: refused by ``proj_len_y_max``;
    with that raised, by the first table to end before its policy years do; and with a row
    in both for each year past the fortieth, projected to its *Rentenbeginn*, as the page
    says.  The index files need none: it has 463 months to go, and they hold 480.

    Its account is point 15's, on the same premiums and path, for as long as both run.
    """
    def seven_more(t):
        last = t[t["t"] == t["t"].max()]
        return pd.concat([t, *(last.assign(t=last["t"] + y) for y in range(1, 8))],
                         ignore_index=True)
    table = put(15, entry_age=20)(CASES.committed())
    wider = {"proj_len_y_max": 47}
    for case, edits, refs, refused in (
            ("shipped", {}, {}, "an Aufschubdauer of 47 years is above proj_len_y_max, 40"),
            ("bound", {}, wider, f"{LAPSE} has no rate at t = 40"),
            ("lapse", {LAPSE: seven_more}, wider,
             f"{ELECTION} has no share of its election at t = 40")):
        with reading(CASES.inputs(tmp_path / case, table, edits), case, refs) as model:
            assert raised(point(model, 15).result_cf) == (
                f"ValueError: point_id 15: {refused}"), case
    rows = CASES.inputs(tmp_path / "rows", table, {LAPSE: seven_more, ELECTION: seven_more})
    with reading(rows, "rows", wider) as model, reading(model_path(SEC), "whole") as whole:
        p, was = point(model, 15), point(whole, 15)
        assert len(p.result_cf()) == p.proj_len() == 47 * 12 - 101
        assert p.claims(p.proj_len() - 1, p.MATURITY) > 0.0
        assert [p.av_pp(k) for k in range(8, 28)] == [was.av_pp(k) for k in range(8, 28)]
        assert all(p.cells[name]() for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))


# ---------------------------------------------------------------------------
# What is declared for a date, and what is the policyholder's own


def test_what_of_today_reaches_a_policy_in_force_and_when(tmp_path):
    """Every table and every Reference of today's basis, by the first policy year of a
    policy in force that a new value moves: the page's own list, held whole.

    Point 17 is five months into its fourth policy year, with its fifth premium, the last to
    bear the acquisition charge, still to come; point 14 is at its first anniversary, so
    what reaches a policy at its next one reaches it in month 0.  What moves neither moves
    or refuses the new business of points 1 and 4.  A Reference the model gains belongs in
    this list, and on the page.
    """
    def by(column, factor):
        return lambda t: t.assign(**{column: t[column] * factor})
    today = {
        "in the policy year under way": {
            RETURNS: lambda t: t.assign(m02=-0.05), MORT: by("qx", 1.1),
            LAPSE: by("lapse_rate", 0.5), "storno_rate": 0.03, "exp_fixed_pp": 40.0},
        "in month 12": {"exp_infl": 0.02},
        "from its next anniversary": {
            ELECTION: by("w", 0.5),
            PARAMS: lambda t: t.assign(cap=t["cap"] / 2, quote=t["quote"] / 2),
            SURPLUS: by("surplus_rate", 0.5), "exp_prem_rate": 0.04, "exp_av_rate": 0.003,
            "zill_years": 6.0},
        "never": {
            FREQ: lambda t: t.assign(freq_load=t["freq_load"] + 0.01),
            "acq_cost_rate": 0.02, "zill_cap_rate": 0.02, "acq_expense_rate": 0.03,
            "entry_age_min": 45, "entry_age_max": 30, "ann_start_age_min": 68,
            "ann_start_age_max": 66, "proj_len_y_min": 35},
        "in a report alone": {"rentenfaktor_guar": 30.0, "rentenfaktor_curr": 30.0}}
    reports = ("result_index", "result_cf_annual", "result_cf")

    def first_moved(p, base):
        """The first policy year, 0-based, whose row of the annual state or cash flow
        moves, and the first month whose cash flow does; None where none does."""
        for name in reports:
            assert p.cells[name]().index.equals(base[name].index)
        moved = [(p.cells[name]() != base[name]).any(axis=1) for name in reports]
        year = (moved[0] | moved[1]).to_numpy().nonzero()[0]
        month = moved[2].to_numpy().nonzero()[0]
        return (int(year[0]) if len(year) else None, int(month[0]) if len(month) else None)

    with reading(model_path(SEC), "today") as model:
        base = {label: {name: point(model, label).cells[name]() for name in reports}
                for label in (1, 4, 14, 17)}
        annuity = {label: point(model, label).ann_monthly_pp() for label in (14, 17)}
        numbers = {name for space in (model.Projection, model.Data)
                   for name, value in space.refs.items()
                   if isinstance(value, (int, float, str)) and not name.startswith("_")}
    codes = {"idx", "BEF_NB", "BEF_DECR", "AFT_DEATH", "AFT_LAPSE", "DEATH", "LAPSE",
             "MATURITY", "ALL", "BEF_PREM", "AFT_PREM", "AFT_CHARGE", "AFT_GUAR",
             "AFT_CREDIT"}
    files = {name for name in numbers if name.endswith("_file")}
    assert len(files) == 8 and sum(name.endswith(".csv") for when in today.values()
                                   for name in when) == 7
    # What limits the frame, or a check's tolerance, is no part of the basis.
    assert {name for when in today.values() for name in when if name[-4:] != ".csv"} == (
        numbers - codes - files - {"proj_len_y_max", "future_horizon_mth", "roll_fwd_tol"})
    for when, inputs in today.items():
        for i, (name, value) in enumerate(inputs.items()):
            folder, refs = model_path(SEC), {name: value}
            if name.endswith(".csv"):
                folder, refs = CASES.inputs(tmp_path / f"{when}{i}", edits=refs), None
            with reading(folder, "changed", refs) as model:
                for label, under_way in ((14, 0), (17, 1)):
                    p = point(model, label)
                    year, month = first_moved(p, base[label])
                    if when == "in month 12":
                        assert month == 12, (name, label)
                    elif when in ("never", "in a report alone"):
                        assert year is month is None, (name, label, year, month)
                        assert (p.ann_monthly_pp() == annuity[label]) is (when == "never")
                    else:
                        want = under_way if when == "from its next anniversary" else 0
                        assert year == want, (name, label, year)
                if when == "never":
                    assert any(
                        raised(point(model, label).result_cf) is not None
                        or first_moved(point(model, label), base[label])[0] == 0
                        for label in (1, 4)), name
    page = (CASES.folder / "model-sec.md").read_text(encoding="utf-8")
    rows = {cells[1].strip(): cells[2] for line in page.splitlines()
            if len(cells := line.split("|")) == 4}
    for when, inputs in today.items():
        for name in inputs:
            assert [w for w in today if f"*{name}*" in rows[w] or f"`{name}`" in rows[w]
                    ] == [when], name


def test_what_is_elected_or_declared_today_reaches_a_policy_at_its_next_anniversary(
        tmp_path):
    """The election, the declared surplus, the Cap and the Quote of an *Indexjahr* are fixed
    as it begins: halved today, they are halved for every *Indexjahr* that begins from the
    valuation date on, and the one under way closes as it would have.

    An exit is paid the balance before the year's credits, so a cash flow moves from the
    second anniversary after the valuation date on, and from the first on a policy whose
    anniversary the valuation date is.  Points 15 and 16 are under a Cap and a Quote, 21 is
    in a year of the *sichere Verzinsung*, and 8 and 14 are at an anniversary.
    """
    halved = {ELECTION: lambda t: t.assign(w=t["w"] / 2),
              SURPLUS: lambda t: t.assign(surplus_rate=t["surplus_rate"] / 2),
              PARAMS: lambda t: t.assign(cap=t["cap"] / 2, quote=t["quote"] / 2)}
    with (reading(model_path(SEC), "declared") as old,
          reading(CASES.inputs(tmp_path, edits=halved), "halved") as new):
        for label in (8, 14, 15, 16, 21):
            was, now = point(old, label), point(new, label)
            k0 = was.k_start()
            begun = was.is_opening_year_y(k0)
            assert begun is (label > 14), label
            for k in range(k0, k0 + 4):
                kept = begun and k == k0
                for cell in ("elect_index", "surplus_rate", "index_cap", "index_quote"):
                    assert now.cells[cell](k) == was.cells[cell](k) * (
                        1.0 if kept else 0.5), (label, cell, k)
                if kept:
                    credit = was.index_credit_pp(k) + was.surplus_credit_pp(k)
                    assert credit > 0.0 and credit == (
                        now.index_credit_pp(k) + now.surplus_credit_pp(k)), label
            before, after = was.result_cf(), now.result_cf()
            first = was.t_year(k0 + 1 + begun)
            assert before.iloc[:first].equals(after.iloc[:first]), label
            assert not before.iloc[first:first + 24].equals(after.iloc[first:first + 24])


def test_a_declaration_is_read_in_the_year_an_indexjahr_begins_in(tmp_path):
    """The surplus, the Cap and the Quote are read by the year from the valuation date the
    *Indexjahr* begins in, whatever the policy's age.

    On a table that gives each year ``y`` its own level: issued at the valuation date, a
    policy's *Indexjahre* read years 0, 1, 2; at its eighth anniversary, the ninth reads
    year 0; five months past one, the next reads year 0 too, seven months on; and issued 11,
    12 and 24 months later, the first reads years 0, 1 and 2.
    """
    by_year = {SURPLUS: lambda t: t.assign(surplus_rate=0.01 + 0.001 * t["t"]),
               PARAMS: lambda t: t.assign(cap=0.02 + 0.001 * t["t"],
                                          quote=0.5 + 0.01 * t["t"])}
    table = CASES.committed()
    for label, mth in ((2, -11), (24, -12), (25, -24)):
        table = put(label, duration_mth=mth)(table)
    with reading(CASES.inputs(tmp_path, table, by_year), "by_year") as model:
        for label, k, y in ((1, 0, 0), (1, 1, 1), (1, 2, 2), (8, 8, 0), (8, 9, 1),
                            (15, 9, 0), (15, 10, 1), (2, 0, 0), (2, 1, 1), (24, 0, 1),
                            (24, 1, 2), (25, 0, 2)):
            p = point(model, label)
            assert p.val_year(k) == y, (label, k)
            assert p.surplus_rate(k) == pytest.approx(0.01 + 0.001 * y), (label, k)
            assert p.index_cap(k) == pytest.approx(0.02 + 0.001 * y), (label, k)
            assert p.index_quote(k) == pytest.approx(0.5 + 0.01 * y), (label, k)


def test_a_declaration_that_changes_each_year_splices_too(tmp_path):
    """The splice on a declared surplus that rises every year.

    The file gives it by year alone, one schedule for every policy, so the splice above
    leaves it level, where its place in the file does not show.  Here each row is run alone,
    on the file moved by its own *Indexjahre* begun before the valuation date: the safe arm,
    the switch to it, and both arms at once.
    """
    def rising(years):
        return lambda t: _ten_more_years(t).assign(
            surplus_rate=lambda t: 0.02 + 0.0005 * (t["t"] + years))
    changing = dataclasses.replace(
        CASES, edits={**CASES.edits, SURPLUS: rising(0)}, variants={}, full=frozenset(),
        splices=((10, 149), (11, 30), (12, 90), (12, 96)), futures=((11, 25),))
    pair = Spliced(changing, tmp_path / "rising")
    try:
        rows = [("derived", *case) for case in changing.splices] + [("future", 11, -25)]
        for i, (kind, s_point, d) in enumerate(rows):
            label = pair.label(kind, s_point, d)
            folder = changing.inputs(
                tmp_path / str(i), pair.table.loc[[label]],
                {**pair.edits, SURPLUS: rising(-(-d // 12))})
            s = pair.s_point(s_point)
            with reading(folder, "moved", changing.refs) as model:
                p = projection(model, 0)
                assert sum(p.surplus_credit_pp(k) for k in range(p.k_start(), 20)) > 0.0
                assert frame_mismatches(s.result_cf(), p.result_cf(), t_offset=d) == []
                more = {"policy_id", "proj_len", *changing.annual}
                assert changing.twin_faults(s, p, d, more) == []
    finally:
        pair.close()


def test_every_policy_reads_one_month_of_the_index_at_one_t(sec_model):
    """The index path is the market's: month ``t`` of the projection is month ``t`` of the
    file for every policy, whatever month of its *Indexjahr* it is in, and past
    *Rentenbeginn* none is read."""
    returns = pd.read_csv(CASES.folder / RETURNS)
    paths = {name: rows.sort_values("t")[MONTHS].to_numpy().ravel()
             for name, rows in returns.groupby("index_id")}
    months = set()
    for label, name in CASES.committed()["index_id"].items():
        p = point(sec_model, label)
        for t in range(p.t_entry(), p.proj_len()):
            assert p.index_return_mth(t) == paths[name][t], (label, t)
        assert p.index_return_mth(p.proj_len()) == 0.0
        months.add(p.index_month(p.t_entry()))
    assert len(months) > 5


def test_the_election_is_by_policy_year_and_made_before_it(sec_model, tmp_path):
    """The *Wahlrecht* is the policyholder's own path: ``switch_at_15`` leaves the index
    after fifteen policy years, whenever the valuation date falls.

    Point 10, issued at it, switches in month 180, and point 21, 185 months in, has.  The
    same policy 170 months in keeps the index for the ten months left of its fifteenth year.

    The election for a year under way is made.  A tenth less elected in every year of the
    file leaves point 15's ninth *Indexjahr* its credit of 1,271.17, and asks for no
    declared surplus, which that year does not read; its tenth has a tenth less.
    """
    fewer = {ELECTION: lambda t: t.assign(w=0.9 * t["w"])}
    bare = put(15, surplus_rate_init=None)(CASES.committed())
    with reading(CASES.inputs(tmp_path / "fewer", bare, fewer), "fewer") as model:
        p, was = point(model, 15), point(sec_model, 15)
        assert [p.elect_index(k) for k in (8, 9)] == [1.0, 0.9]
        assert p.index_credit_pp(8) == was.index_credit_pp(8) == pytest.approx(
            1_271.17, abs=0.005)
        assert p.index_credit_pp(9) == pytest.approx(0.9 * was.index_credit_pp(9))
    table = put(21, duration_mth=170, prem_paid_init=36_000.0, elect_index_init=1.0)(
        CASES.committed())
    with reading(CASES.inputs(tmp_path / "earlier", table), "earlier") as model:
        for p, t in ((point(sec_model, 10), 180), (point(model, 21), 10)):
            assert [p.duration(t - 1), p.duration(t)] == [14, 15]
            assert [p.elect_index(k) for k in (13, 14, 15, 16)][-3:] == [1.0, 0.0, 0.0]
            assert p.opt_budget_pp(14) > 0.0 == p.surplus_credit_pp(14)
            assert p.surplus_credit_pp(15) > 0.0 == p.opt_budget_pp(15)
    p = point(sec_model, 21)
    assert p.duration(0) == 15 and p.elect_index(15) == 0.0
    assert p.index_credit_pp(15) == 0.0 < p.surplus_credit_pp(15)


def test_the_maintenance_expense_is_in_valuation_date_euros(sec_model):
    """36.00 EUR a year at the valuation date for every policy, 1.5 per cent more each year
    after it, whatever its age."""
    for label in (1, 8, 15, 22, 24):
        p = point(sec_model, label)
        for t in range(p.t_entry(), min(p.proj_len(), 40)):
            assert p.exp_maint_pp(t) == pytest.approx(36.0 * 1.015 ** (t // 12), rel=1e-14)
            if p.duration_mth(t) != 0:
                assert p.expenses(t) == pytest.approx(
                    3.0 * 1.015 ** (t // 12) * p.pols_if(t), rel=1e-14)


# ---------------------------------------------------------------------------
# The premium, the floors and the caps


def test_a_single_premium_is_billed_once(sec_model, tmp_path):
    """An *Einmalbeitrag* is due in the first policy year, so a policy in force has paid it,
    also where the valuation date is an anniversary.

    ``Index_DE_S`` bills it in the first year of its frame, so an in-force point of its own
    would pay it, and the charge on it, a second time; none of its points is one.
    """
    new = point(sec_model, 7)
    assert new.premiums(0) == 50_000.0 == new.result_cf()["premiums"].sum()
    table = put(19, duration_mth=24, index_base_pp_init=0.0)(CASES.committed())
    with reading(CASES.inputs(tmp_path, table), "anniversary") as model:
        for p in (point(sec_model, 19), point(model, 19)):
            years = range(p.k_start(), p.proj_len_y())
            assert (p.result_cf()["premiums"] == 0.0).all()
            assert all(p.prem_charge_acq_pp(k) == p.prem_charge_acq_min_pp(k) == 0.0
                       for k in years)
            assert p.prem_paid_pp(p.proj_len_y()) == 50_000.0
            assert p.av_pp(p.k_start()) == p.av_pp_init()


def test_a_rate_of_one_falls_in_the_last_month_of_the_policy_year(tmp_path):
    """A certain death or surrender falls whole in the last month of its policy year, by the
    policy's months and not the projection's.

    Deaths are made certain at age 52, point 1's and point 15's thirteenth policy year,
    whose last month is ``t = 155`` on the one and ``t = 54``, 101 months less, on the
    other; surrenders in the eleventh, which ends at ``t = 131`` and ``t = 30``.
    """
    for case, edits, mth in (
            ("death", {MORT: lambda t: t.assign(qx=t["qx"].mask(t["age"] == 52, 1.0))},
             155),
            ("surrender", {LAPSE: lambda t: t.assign(
                lapse_rate=t["lapse_rate"].mask(t["t"] == 10, 1.0))}, 131)):
        with reading(CASES.inputs(tmp_path / case, edits=edits), case) as model:
            for label, d in ((1, 0), (15, 101)):
                p, last = point(model, label), mth - d
                rate = p.mort_rate_mth if case == "death" else p.lapse_rate_mth
                exits = p.pols_death if case == "death" else p.pols_lapse
                assert [rate(t) for t in range(last - 11, last + 1)] == [0.0] * 11 + [1.0]
                assert exits(last) > 0.0 == p.pols_if(last + 1), (case, label)
                assert p.check_pols_roll_fwd() and p.check_av_roll_fwd(), (case, label)


def test_the_five_year_spread_floors_the_surrender_value(tmp_path):
    """§ 169 Abs. 3 VVG: a surrender is paid on the higher of the policy's account and the
    account with the acquisition cost spread over five years, less the *Stornoabzug*.

    On a tariff that takes the whole charge from the first premium, 2.5 per cent of 64,800,
    point 1's account holds 708.00 after it, less the charge on the account, and the
    statutory one 2,004.00; restated at its first anniversary, the one 2.8 times the other,
    it is paid the same.  Point 15 brings a statutory account 700 above its own, and is paid
    on it; and one 700 below, and is not.
    """
    year_end = 0.9975 * 1.01
    first = put(14, av_pp_init=708.0 * year_end, av_min_pp_init=2_004.0 * year_end)
    with reading(CASES.inputs(tmp_path / "first", first(CASES.committed())), "zillmered",
                 {"zill_years": 1.0}) as model:
        p = point(model, 1)
        assert point(model, 14).cv_pp(1) == pytest.approx(p.cv_pp(1), rel=1e-12)
        assert p.av_pp_at(0, p.AFT_PREM) == pytest.approx(708.0)
        assert p.av_min_pp_at(0, p.AFT_PREM) == pytest.approx(2_004.0)
        assert p.cv_pp(0) == pytest.approx(0.98 * 2_004.0 * 0.9975 * 1.01, rel=1e-12)
        assert p.cv_pp(20) == pytest.approx(0.98 * p.av_min_pp_at(20, p.AFT_GUAR))
    own = CASES.committed().at[15, "av_pp_init"]
    for more, paid in ((700.0, own + 700.0), (-700.0, own)):
        table = put(15, av_min_pp_init=own + more)(CASES.committed())
        with reading(CASES.inputs(tmp_path / str(more), table), "shadow") as model:
            p = point(model, 15)
            assert p.cv_pp(8) == pytest.approx(0.98 * paid * 1.01, rel=1e-12), more
            assert p.db_pp(8) == pytest.approx(max(own * 1.01, 32_400.0), rel=1e-12)


def test_the_guarantee_at_rentenbeginn_holds_the_premiums_and_the_ledger(sec_model,
                                                                         tmp_path):
    """At *Rentenbeginn* the capital is the higher of the account and the guarantee: the
    *Garantieniveau* on every premium paid, before the valuation date and after it, and
    every credit locked in.

    On the flat path of point 20 it binds at the premiums, 12 of 2,400.  Point 8's ledger is
    raised to its whole account, 50,000, and binds with 0.9 of 27 premiums of 6,000.
    """
    p = point(sec_model, 20)
    assert p.mat_pp(11) == p.guar_cap_pp(12) == pytest.approx(28_800.0)
    assert p.av_pp(12) < 28_800.0 and p.credit_cum_pp(12) == 0.0
    with reading(CASES.inputs(tmp_path, put(8, guar_locked_init=50_000.0)(
            CASES.committed())), "locked") as model:
        p = point(model, 8)
        credits = sum(p.index_credit_pp(k) for k in range(8, 27))
        assert credits > 0.0
        assert p.mat_pp(26) == pytest.approx(0.9 * 162_000.0 + 50_000.0 + credits)
        assert p.mat_pp(26) > p.av_pp(27)
        assert p.claims(p.proj_len() - 1, p.MATURITY) == (
            p.mat_pp(26) * p.pols_maturity(p.proj_len() - 1))


def test_a_kapitalwahlrecht_that_is_neither_is_refused_where_it_is_read(tmp_path):
    """``ann_option`` selects a report of the terminal capital and no cash flow, so another
    text in it stops :func:`ann_monthly_pp` alone."""
    table = put(5, ann_option="half")(CASES.committed())
    with reading(CASES.inputs(tmp_path, table), "option") as model:
        assert point(model, 5).check_net_cf()
        assert raised(point(model, 5).ann_monthly_pp) == (
            f"ValueError: {FILE}: ann_option must be annuity or cash; it is not at "
            "point_id [5]")


def test_each_cap_of_the_tariff_binds_past_its_bound_and_not_at_it():
    """The acquisition charge is capped at ``zill_cap_rate``, and the *Rentenfaktor* is the
    greater of the two."""
    for rate, taken in ((0.02, 0.02), (0.025, 0.025), (0.04, 0.025)):
        with reading(model_path(SEC), "alpha", {"acq_cost_rate": rate}) as model:
            p = point(model, 1)
            for cell in (p.prem_charge_acq_pp, p.prem_charge_acq_min_pp):
                assert [cell(k) for k in (0, 4, 5)] == pytest.approx(
                    [taken * 64_800.0 / 5] * 2 + [0.0]), rate
    for curr, factor in ((24.0, 25.0), (25.0, 25.0), (30.0, 30.0)):
        with reading(model_path(SEC), "factor", {"rentenfaktor_curr": curr}) as model:
            p = point(model, 1)
            assert p.rentenfaktor() == factor
            assert p.ann_monthly_pp() == pytest.approx(p.mat_pp(26) / 10_000.0 * factor)
            assert point(model, 7).ann_monthly_pp() == 0.0


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_index_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_index_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 on every committed point where each cap and floor binds: a death certain at 66 for
    a woman, a surrender certain in the sixteenth policy year, the acquisition charge above
    its cap and taken at once, a death benefit above the account to the end, and a current
    *Rentenfaktor* above the guaranteed one."""
    build = sec_build(SEC)
    certain = {
        MORT: lambda t: t.assign(qx=t["qx"].mask((t["sex"] == "F") & (t["age"] == 66),
                                                 1.0)),
        LAPSE: lambda t: t.assign(lapse_rate=t["lapse_rate"].mask(t["t"] == 15, 1.0))}
    refs = {"acq_cost_rate": 0.04, "zill_years": 1.0, "rentenfaktor_curr": 30.0}
    folder = compiled_case(build, tmp_path / "caps", edits=certain,
                           model_points=CASES.committed().assign(death_min_rate=2.0))
    lines = compiled_mismatches(build, folder, refs=refs, also=_index_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: Index_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (209.19132653851494, 1.0, (
                1.0, 0.7747152113022554, 0.608140995491197, 0.5117615679219487,
                0.4254303137748052)),
            "premiums": (42474.93994838799, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3744.93654047943, 33.69630214773427, (
                3.241783367395401, 4.330957330460477, 7.488170085298726, 17.846050746809723,
                33.303681696216756)),
            "claims_lapse": (12507.302320079638, 105.71217462977293, (
                8.438516620784595, 32.5890107745298, 37.85829046331127, 47.71000401436841,
                0.0)),
            "claims_maturity": (31240.67156433541, 31240.67156433541, (
                0.0, 0.0, 0.0, 0.0, 31240.67156433541)),
            "expenses": (2365.4743657375734, 1623.0, (
                1623.0, 2.54132138781705, 2.214032974185845, 2.0678058897467455,
                1.8796058379818028)),
            "liability_cf": (7383.444842244062, 31275.854851869608, (
                -765.3197000118203, 39.461289492807325, 47.560493522795845,
                67.62386065092488, 31275.854851869608)),
            "net_cf": (-7383.444842244062, 31275.854851869608, (
                765.3197000118203, -39.461289492807325, -47.560493522795845,
                -67.62386065092488, -31275.854851869608)),
        },
    },
    2: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (209.19132653851494, 1.0, (
                1.0, 0.7747152113022554, 0.608140995491197, 0.5117615679219487,
                0.4254303137748052)),
            "premiums": (42474.93994838799, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4593.9382242197125, 45.16655233725282, (
                3.241783367395401, 4.330957330460477, 8.294986094245969, 22.04912743641643,
                44.64028354685576)),
            "claims_lapse": (14760.661630888768, 119.22779297557267, (
                8.438516620784595, 35.62340979695191, 41.937347758917, 58.94659683699512,
                0.0)),
            "claims_maturity": (41875.02299436612, 41875.02299436612, (
                0.0, 0.0, 0.0, 0.0, 41875.02299436612)),
            "expenses": (2365.4743657375734, 1623.0, (
                1623.0, 2.54132138781705, 2.214032974185845, 2.0678058897467455,
                1.8796058379818028)),
            "liability_cf": (21120.157266824175, 41921.54288375095, (
                -765.3197000118203, 42.49568851522944, 52.44636682734882, 83.0635301631583,
                41921.54288375095)),
            "net_cf": (-21120.157266824175, 41921.54288375095, (
                765.3197000118203, -42.49568851522944, -52.44636682734882,
                -83.0635301631583, -41921.54288375095)),
        },
    },
    3: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (211.69932397085248, 1.0, (
                1.0, 0.7775772712804371, 0.6145940699093908, 0.5237946574507677,
                0.44578552435481894)),
            "premiums": (42953.728362586306, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3092.4471389720075, 35.256978960552374, (
                2.106753270407058, 2.824583518106226, 5.066483986680768, 14.050634118042433,
                34.99000550345259)),
            "claims_lapse": (14088.25485127367, 106.15728927838644, (
                8.438812266733937, 31.578262102723528, 39.43673679706793, 57.87084808573527,
                0.0)),
            "claims_maturity": (51755.029629766046, 51755.029629766046, (
                0.0, 0.0, 0.0, 0.0, 51755.029629766046)),
            "expenses": (2375.436466558744, 1623.0, (
                1623.0, 2.550709888429478, 2.2375264068810314, 2.11642637037521,
                1.9695377760707162)),
            "liability_cf": (28357.439723984164, 51791.98917304557, (
                -766.4544344628594, 36.95355550925923, 46.740747190629726,
                74.03790857415291, 51791.98917304557)),
            "net_cf": (-28357.439723984164, 51791.98917304557, (
                766.4544344628594, -36.95355550925923, -46.740747190629726,
                -74.03790857415291, -51791.98917304557)),
        },
    },
    4: {"rows": 384, "months": (0, 95, 191, 287, 383),
        "result_cf": {
            "pols_if": (236.194795979381, 1.0, (
                1.0, 0.7473296907557445, 0.5805652812230265, 0.4762718580717323,
                0.3827866610625281)),
            "premiums": (50318.730826193205, 2520.0, (
                2520.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4483.099676053136, 38.046682328668915, (
                2.440126877235116, 3.4431684477302733, 6.465872911951124, 16.60122255899948,
                37.603372391301505)),
            "claims_lapse": (16663.982320400355, 110.86085553417398, (
                8.676324600479699, 37.32926697748473, 42.94122062924997, 53.25067006338664,
                0.0)),
            "claims_maturity": (35274.01616745269, 35274.01616745269, (
                0.0, 0.0, 0.0, 0.0, 35274.01616745269)),
            "expenses": (2788.4723438605006, 1923.0, (
                1923.0, 2.4882601666371693, 2.177523994113716, 2.012311212875472,
                1.8219034573595752)),
            "liability_cf": (8890.839681573474, 35313.44144330135, (
                -585.8835485222849, 43.26069559185217, 51.584617535314806,
                71.86420383526159, 35313.44144330135)),
            "net_cf": (-8890.839681573474, 35313.44144330135, (
                585.8835485222849, -43.26069559185217, -51.584617535314806,
                -71.86420383526159, -35313.44144330135)),
        },
    },
    5: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (181.98733256368803, 1.0, (
                1.0, 0.8066305029758407, 0.6729387471048455, 0.564185957418269,
                0.4955005922437383)),
            "premiums": (57097.841042721935, 3708.0, (
                3708.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3169.8248227393005, 31.90690001844613, (
                4.054372728001843, 5.150026242337451, 7.696392569576093, 17.654768151992666,
                31.66529408241875)),
            "claims_lapse": (14948.57515528032, 165.6790944321149, (
                13.477846093534627, 45.92939378595873, 75.2761950291749, 66.39024983777118,
                0.0)),
            "claims_maturity": (45809.30118843736, 45809.30118843736, (
                0.0, 0.0, 0.0, 0.0, 45809.30118843736)),
            "expenses": (2608.927564542829, 1983.0, (
                1983.0, 2.6069104137032415, 2.3429186662693424, 2.1478314784596653,
                2.0321338956395265)),
            "liability_cf": (9438.78768827788, 45842.998616415425, (
                -1707.4677811784636, 53.686330441999424, 85.31550626502033,
                86.19284946822351, 45842.998616415425)),
            "net_cf": (-9438.78768827788, 45842.998616415425, (
                1707.4677811784636, -53.686330441999424, -85.31550626502033,
                -86.19284946822351, -45842.998616415425)),
        },
    },
    6: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (134.53802479424021, 1.0, (
                1.0, 0.8472392515103133, 0.7424792186825488, 0.6426412211257524,
                0.5659480588009604)),
            "premiums": (69842.72401403234, 6120.0, (
                6120.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4322.595781830492, 53.644980816095135, (
                11.16725355790049, 12.427408406666753, 18.03772495562742, 35.68956088971213,
                53.12372241549951)),
            "claims_lapse": (15218.241898014583, 269.431660872918, (
                23.098912185785625, 48.82085410728643, 95.50595570186229,
                266.30752335128074, 0.0)),
            "claims_maturity": (59819.925795590476, 59819.925795590476, (
                0.0, 0.0, 0.0, 0.0, 59819.925795590476)),
            "expenses": (2694.1363941794025, 2253.0, (
                2253.0, 2.657819291266561, 2.4721103513703446, 2.2709956306645696,
                2.091329294109613)),
            "liability_cf": (12212.175855582609, 59875.140847300085, (
                -3832.7338342563144, 63.90608180521974, 116.01579100886006,
                304.26807987165745, 59875.140847300085)),
            "net_cf": (-12212.175855582609, 59875.140847300085, (
                3832.7338342563144, -63.90608180521974, -116.01579100886006,
                -304.26807987165745, -59875.140847300085)),
        },
    },
    7: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (113.71895275953912, 1.0, (
                1.0, 0.8691464737140164, 0.7829273327437638, 0.7023688399332056,
                0.6444481698196504)),
            "premiums": (50000.0, 50000.0, (
                50000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3128.85820235386, 33.96737570915201, (
                12.08836911907883, 13.361520414403092, 20.751670274691893,
                25.120853051531192, 33.71016740631286)),
            "claims_lapse": (17911.92488781918, 198.93141071742008, (
                198.93141071742008, 108.95701750281984, 128.80729952669077,
                118.66567740016775, 0.0)),
            "claims_maturity": (48767.56261315839, 48767.56261315839, (
                0.0, 0.0, 0.0, 0.0, 48767.56261315839)),
            "expenses": (1618.3487494516573, 1253.0, (
                1253.0, 2.686249277646067, 2.5303052753061475, 2.3736398737209043,
                2.2773811105463126)),
            "liability_cf": (21426.694452783086, 48803.55016167525, (
                -48535.9802201635, 125.004787194869, 152.0892750766888, 146.16017032541987,
                48803.55016167525)),
            "net_cf": (-21426.694452783086, 48803.55016167525, (
                48535.9802201635, -125.004787194869, -152.0892750766888,
                -146.16017032541987, -48803.55016167525)),
        },
    },
    8: {"rows": 228, "months": (0, 56, 113, 170, 227),
        "result_cf": {
            "pols_if": (171.67167192389715, 1.0, (
                1.0, 0.8348144417702105, 0.7422466519092181, 0.6523210382778847,
                0.5735993089461862)),
            "premiums": (87017.1695753448, 6000.0, (
                6000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (14245.003262099854, 141.6762931799659, (
                16.760700637946545, 27.896185595864793, 55.0061339684048, 96.62778674444307,
                140.0255182684113)),
            "claims_lapse": (42641.672773086146, 399.7919112453421, (
                139.54567991081836, 154.4629000729166, 193.2574842444867, 215.2750421488296,
                0.0)),
            "claims_maturity": (131351.58048745763, 131351.58048745763, (
                0.0, 0.0, 0.0, 0.0, 131351.58048745763)),
            "expenses": (583.255000915656, 3.0, (
                3.0, 2.658124860090773, 2.5460321431888038, 2.410500531453052,
                2.249669055811561)),
            "liability_cf": (101804.34194821445, 131493.85567478184, (
                -5840.693619451235, 185.01721052887217, 250.8096503560803,
                314.31332942472574, 131493.85567478184)),
            "net_cf": (-101804.34194821445, 131493.85567478184, (
                5840.693619451235, -185.01721052887217, -250.8096503560803,
                -314.31332942472574, -131493.85567478184)),
        },
    },
    9: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (112.28359625283768, 1.0, (
                1.0, 0.8645901607997126, 0.7733325956885726, 0.6873360095528578,
                0.6229799244032975)),
            "premiums": (22875.401988729016, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1397.2227739152254, 19.16741506498444, (
                5.629994226324975, 5.838922736432373, 6.8625044147845315,
                11.686598538345468, 18.944081385097448)),
            "claims_lapse": (3472.9787997707076, 42.450761540993504, (
                9.19379154113, 14.278066638844155, 26.105314453519206, 35.81707410726365,
                0.0)),
            "claims_maturity": (17922.71556215138, 17922.71556215138, (
                0.0, 0.0, 0.0, 0.0, 17922.71556215138)),
            "expenses": (1083.52240999726, 723.0, (
                723.0, 2.672167195229651, 2.499296505053045, 2.3228367577838847,
                2.201515619918173)),
            "liability_cf": (1001.0375571055592, 17943.861159156397, (
                -1662.1762142325451, 22.78915657050618, 35.46711537335678, 49.826509403393,
                17943.861159156397)),
            "net_cf": (-1001.0375571055592, 17943.861159156397, (
                1662.1762142325451, -22.78915657050618, -35.46711537335678,
                -49.826509403393, -17943.861159156397)),
        },
    },
    10: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (211.69932397085248, 1.0, (
                1.0, 0.7775772712804371, 0.6145940699093908, 0.5237946574507677,
                0.44578552435481894)),
            "premiums": (42953.728362586306, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2771.888783419288, 28.189197143668032, (
                2.106753270407058, 2.824583518106226, 4.91587016414583, 13.141821725659849,
                27.97574245650574)),
            "claims_lapse": (13426.492376107413, 106.52767383557335, (
                8.438812266733937, 32.7113824811769, 38.26438182803509, 54.12769005769509,
                0.0)),
            "claims_maturity": (41450.08875729564, 41450.08875729564, (
                0.0, 0.0, 0.0, 0.0, 41450.08875729564)),
            "expenses": (2375.436466558744, 1623.0, (
                1623.0, 2.550709888429478, 2.2375264068810314, 2.11642637037521,
                1.9695377760707162)),
            "liability_cf": (17070.178020794774, 41480.03403752822, (
                -766.4544344628594, 38.0866758877126, 45.41777839906195, 69.38593815373015,
                41480.03403752822)),
            "net_cf": (-17070.178020794774, 41480.03403752822, (
                766.4544344628594, -38.0866758877126, -45.41777839906195,
                -69.38593815373015, -41480.03403752822)),
        },
    },
    11: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (209.19132653851494, 1.0, (
                1.0, 0.7747152113022554, 0.608140995491197, 0.5117615679219487,
                0.4254303137748052)),
            "premiums": (42474.93994838799, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4258.259205190889, 42.70823581721041, (
                3.241783367395401, 4.330957330460477, 7.444925539497669, 20.381586390284895,
                42.21061068444203)),
            "claims_lapse": (13238.020565943069, 104.44064368745106, (
                8.438516620784595, 30.622830063043214, 37.63965699782621, 54.48855784933381,
                0.0)),
            "claims_maturity": (40553.675385154296, 40553.675385154296, (
                0.0, 0.0, 0.0, 0.0, 40553.675385154296)),
            "expenses": (2365.4743657375734, 1623.0, (
                1623.0, 2.54132138781705, 2.214032974185845, 2.0678058897467455,
                1.8796058379818028)),
            "liability_cf": (17940.48957363784, 40597.76560167672, (
                -765.3197000118203, 37.49510878132074, 47.29861551150972, 76.93795012936545,
                40597.76560167672)),
            "net_cf": (-17940.48957363784, 40597.76560167672, (
                765.3197000118203, -37.49510878132074, -47.29861551150972,
                -76.93795012936545, -40597.76560167672)),
        },
    },
    12: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (263.40999513049917, 1.0, (
                1.0, 0.7223955048297654, 0.5584643598446776, 0.45263551632237264,
                0.36245927875984346)),
            "premiums": (40040.792355184574, 1800.0, (
                1800.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2716.610941323995, 24.578856064100265, (
                0.8735325722699083, 1.4284345876368256, 2.969193447101362,
                8.849416165378505, 24.392739659108997)),
            "claims_lapse": (15922.443983007364, 78.08989120355592, (
                5.95035145157166, 33.12500082835835, 36.40169073949158, 47.88400325260647,
                0.0)),
            "claims_maturity": (35718.22449726595, 35718.22449726595, (
                0.0, 0.0, 0.0, 0.0, 35718.22449726595)),
            "expenses": (2665.5734632102294, 1668.0, (
                1668.0, 2.477939335476636, 2.190309453866606, 2.0297989503373777,
                1.858480452836471)),
            "liability_cf": (16982.060529622962, 35744.47571737789, (
                -125.1761159761586, 37.031374751471816, 41.56119364045954,
                58.763218368322356, 35744.47571737789)),
            "net_cf": (-16982.060529622962, 35744.47571737789, (
                125.1761159761586, -37.031374751471816, -41.56119364045954,
                -58.763218368322356, -35744.47571737789)),
        },
    },
    13: {"rows": 216, "months": (0, 53, 107, 161, 215),
        "result_cf": {
            "pols_if": (161.4969619236727, 1.0, (
                1.0, 0.8618363176383661, 0.7194058788387961, 0.6358274245400252,
                0.5631753943413594)),
            "premiums": (21390.10220153405, 3000.0, (
                3000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3203.5481745849584, 27.635886857979518, (
                2.7940143895819944, 8.775230309364652, 13.53063120463363,
                21.411972673499605, 27.313880771712384)),
            "claims_lapse": (11745.518028724606, 162.39789165629037, (
                31.249871089117207, 68.22463821321092, 48.50842576399744, 48.67682638962195,
                0.0)),
            "claims_maturity": (25804.24749013986, 25804.24749013986, (
                0.0, 0.0, 0.0, 0.0, 25804.24749013986)),
            "expenses": (544.1880667096696, 3.0, (
                3.0, 2.744164962438694, 2.431216167794955, 2.314829775102138,
                2.1761440732705046)),
            "liability_cf": (19907.39955862504, 25833.73751498484, (
                -2962.9561145213006, 79.74403348501427, 64.47027313642602, 72.4036288382237,
                25833.73751498484)),
            "net_cf": (-19907.39955862504, 25833.73751498484, (
                2962.9561145213006, -79.74403348501427, -64.47027313642602,
                -72.4036288382237, -25833.73751498484)),
        },
    },
    14: {"rows": 312, "months": (0, 77, 155, 233, 311),
        "result_cf": {
            "pols_if": (197.475262316495, 0.9488600000000009, (
                0.9488600000000009, 0.7559808233767187, 0.6008524119221813,
                0.5082425760068374, 0.4254303137748052)),
            "premiums": (40074.93994838799, 2277.2640000000024, (
                2277.2640000000024, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3795.2549048169003, 34.49996259346398, (
                3.368394605258053, 4.628133752300065, 7.413978947402569, 18.24846397112579,
                34.097978101771204)),
            "claims_lapse": (12779.725504145215, 110.47829010351273, (
                16.073640976427765, 38.44677812573528, 37.48319887000055,
                48.785823915361696, 0.0)),
            "claims_maturity": (31985.76495542068, 31985.76495542068, (
                0.0, 0.0, 0.0, 0.0, 31985.76495542068)),
            "expenses": (699.8287419423775, 2.846580000000003, (
                2.846580000000003, 2.4798664169732505, 2.1551701861819526,
                2.0232385951823795, 1.851828411804732)),
            "liability_cf": (9185.63415793718, 32021.714761934254, (
                -2254.975384418317, 45.554778295008596, 47.052348003585074,
                69.05752648166987, 32021.714761934254)),
            "net_cf": (-9185.63415793718, 32021.714761934254, (
                2254.975384418317, -45.554778295008596, -47.052348003585074,
                -69.05752648166987, -32021.714761934254)),
        },
    },
    15: {"rows": 223, "months": (0, 55, 111, 166, 222),
        "result_cf": {
            "pols_if": (123.63824640628067, 0.7315746746236534, (
                0.7315746746236534, 0.6142823078496802, 0.5469698669126977,
                0.48264610313415746, 0.4254303137748052)),
            "premiums": (24035.70529881457, 1722.361443256418, (
                0.0, 1474.2775388392324, 0.0, 0.0, 0.0)),
            "claims_death": (4007.2376307837717, 44.008972570180504, (
                4.904681646268082, 8.97061224735604, 14.333862689126212, 27.276826756575858,
                43.49619159482093)),
            "claims_lapse": (11694.37888578005, 113.03802666428314, (
                39.79055288510918, 45.3531423866682, 50.3603151677155, 60.76947664379664,
                0.0)),
            "claims_maturity": (40801.80228444743, 40801.80228444743, (
                0.0, 0.0, 0.0, 0.0, 40801.80228444743)),
            "expenses": (419.0041076605263, 2.19472402387096, (
                2.19472402387096, 1.9559305540363672, 1.8761995880120932,
                1.7571490741850422, 1.6685470107377223)),
            "liability_cf": (32886.717609857216, 40846.967023052996, (
                46.88995855524822, -1417.997853651172, 66.5703774448538, 89.80345247455753,
                40846.967023052996)),
            "net_cf": (-32886.717609857216, 40846.967023052996, (
                -46.88995855524822, 1417.997853651172, -66.5703774448538,
                -89.80345247455753, -40846.967023052996)),
        },
    },
    16: {"rows": 199, "months": (0, 49, 99, 148, 198),
        "result_cf": {
            "pols_if": (106.62503500378592, 0.6846253528819959, (
                0.6846253528819959, 0.5923490757045189, 0.5328309668192971,
                0.4756795057014236, 0.4254303137748052)),
            "premiums": (20647.1906272293, 1611.362351060764, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5563.065856578562, 61.328523975538445, (
                5.5046771336162506, 13.842885720014992, 23.966328485901837,
                38.14130099817037, 60.613940141721606)),
            "claims_lapse": (14571.056714437396, 126.10642756935626, (
                53.155923080268884, 63.901381505842, 76.8752449584905, 84.97421349107455,
                0.0)),
            "claims_maturity": (60895.123205739044, 60895.123205739044, (
                0.0, 0.0, 0.0, 0.0, 60895.123205739044)),
            "expenses": (356.8036307658091, 2.0538760586459874, (
                2.0538760586459874, 1.8860931545975548, 1.8006904020910433,
                1.706193182425387, 1.6195947591426363)),
            "liability_cf": (60738.85878029151, 60957.35674063991, (
                60.71447627253112, 79.63036038045455, 102.64226384648339,
                124.82170767167031, 60957.35674063991)),
            "net_cf": (-60738.85878029151, 60957.35674063991, (
                -60.71447627253112, -79.63036038045455, -102.64226384648339,
                -124.82170767167031, -60957.35674063991)),
        },
    },
    17: {"rows": 283, "months": (0, 70, 141, 211, 282),
        "result_cf": {
            "pols_if": (173.85634958226356, 0.8617978911678695, (
                0.8617978911678695, 0.7158851134024805, 0.5904199655399623,
                0.5129931553297132, 0.44578552435481894)),
            "premiums": (34017.41840455539, 2030.6758631505268, (
                0.0, 0.0, 0.0, 1231.1835727913117, 0.0)),
            "claims_death": (2932.277063599699, 33.970582725469875, (
                2.384021146877107, 3.4149190140849703, 6.6073656419439795,
                16.04248866506096, 33.71335013841073)),
            "claims_lapse": (13418.426691334882, 106.43946585721886, (
                17.68708993789535, 44.57499400809064, 42.88202571852949, 60.32731901793892,
                0.0)),
            "claims_maturity": (53121.57042545269, 53121.57042545269, (
                0.0, 0.0, 0.0, 0.0, 53121.57042545269)),
            "expenses": (608.2075963592822, 2.5853936735036087, (
                2.5853936735036087, 2.313634743862331, 2.0864537130835616,
                1.982236840983922, 1.8835024450713314)),
            "liability_cf": (36063.063372191165, 53157.16727803618, (
                22.656504758276068, 50.303547766037944, 51.57584507355703,
                -1152.831528267328, 53157.16727803618)),
            "net_cf": (-36063.063372191165, 53157.16727803618, (
                -22.656504758276068, -50.303547766037944, -51.57584507355703,
                1152.831528267328, -53157.16727803618)),
        },
    },
    18: {"rows": 381, "months": (0, 95, 190, 285, 380),
        "result_cf": {
            "pols_if": (233.20776302079247, 0.9870703509146129, (
                0.9870703509146129, 0.74137669511151, 0.5783129355251445,
                0.47522646783136446, 0.3827866610625281)),
            "premiums": (47798.730826193205, 2392.175117959201, (
                0.0, 0.0, 0.0, 1197.5706989350385, 0.0)),
            "claims_death": (4762.888965882047, 42.77754425945306, (
                2.4085768929886444, 3.7404711583033206, 7.6829897396021725,
                19.914759712944296, 42.279111562941694)),
            "claims_lapse": (17333.01274575229, 113.91530342415193, (
                8.564142768044585, 42.85035773636466, 46.59042922677817, 58.31870039750514,
                0.0)),
            "claims_maturity": (39660.11477102847, 39660.11477102847, (
                0.0, 0.0, 0.0, 0.0, 39660.11477102847)),
            "expenses": (856.3979623436793, 2.9612110527438387, (
                2.9612110527438387, 2.4684394608403295, 2.169076129663667,
                2.0078943016789133, 1.8219034573595752)),
            "liability_cf": (14813.683618813287, 39704.21578604878, (
                13.933930713777068, 49.05926835550831, 56.442495096044006,
                -1117.32934452291, 39704.21578604878)),
            "net_cf": (-14813.683618813287, 39704.21578604878, (
                -13.933930713777068, -49.05926835550831, -56.442495096044006,
                1117.32934452291, -39704.21578604878)),
        },
    },
    19: {"rows": 114, "months": (0, 28, 56, 84, 113),
        "result_cf": {
            "pols_if": (85.5845818098693, 0.8815890885429329, (
                0.8815890885429329, 0.813356819319136, 0.7487059243360495,
                0.6872578741921659, 0.6444481698196504)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2899.6033334050403, 35.639374173358725, (
                13.55280261719993, 17.394605747870433, 27.711203642083607, 30.9734353719563,
                35.369505137143804)),
            "claims_lapse": (13242.338688720432, 144.24837902753455, (
                110.5168353732208, 118.25357271808055, 143.38023114650682,
                133.5748365529578, 0.0)),
            "claims_maturity": (56094.55878039023, 56094.55878039023, (
                0.0, 0.0, 0.0, 0.0, 56094.55878039023)),
            "expenses": (272.73177950714063, 2.644767265628799, (
                2.644767265628799, 2.51382158754917, 2.383947534681846, 2.2882489665716,
                2.2105667310988504)),
            "liability_cf": (72509.23258202284, 56132.138852258475, (
                126.71440525604953, 138.16200005350015, 173.47538232327227,
                166.8365208914857, 56132.138852258475)),
            "net_cf": (-72509.23258202284, 56132.138852258475, (
                -126.71440525604953, -138.16200005350015, -173.47538232327227,
                -166.8365208914857, -56132.138852258475)),
        },
    },
    20: {"rows": 44, "months": (0, 10, 21, 32, 43),
        "result_cf": {
            "pols_if": (28.890052538491187, 0.7036373471220652, (
                0.7036373471220652, 0.6803605347511775, 0.6551424947797614,
                0.630324297359917, 0.6229799244032975)),
            "premiums": (4734.741989465555, 1644.0918779501953, (
                0.0, 0.0, 0.0, 1512.7783136638009, 0.0)),
            "claims_death": (687.1447646105148, 19.16741506498444, (
                11.963766015622424, 14.182902241407183, 16.567012447098637,
                19.16741506498444, 18.944081385097448)),
            "claims_lapse": (1260.104583910043, 42.450761540993504, (
                36.66653668109803, 39.676636478625305, 42.30198857849206, 0.0, 0.0)),
            "claims_maturity": (17922.71556215138, 17922.71556215138, (
                0.0, 0.0, 0.0, 0.0, 17922.71556215138)),
            "expenses": (88.40654429367932, 2.1109120413661957, (
                2.1109120413661957, 2.0410816042535327, 1.9949088966043733,
                1.948127547742861, 1.9543099050229882)),
            "liability_cf": (15223.629465500064, 17943.6139534415, (
                50.741214738086654, 55.900620324286024, 60.86390992219506,
                -1491.6627710510736, 17943.6139534415)),
            "net_cf": (-15223.629465500064, 17943.6139534415, (
                -50.741214738086654, -55.900620324286024, -60.86390992219506,
                1491.6627710510736, -17943.6139534415)),
        },
    },
    21: {"rows": 139, "months": (0, 34, 69, 103, 138),
        "result_cf": {
            "pols_if": (71.12267123038757, 0.5869980484601761, (
                0.5869980484601761, 0.5489508072492045, 0.5108207905360742,
                0.47453015951496924, 0.44578552435481894)),
            "premiums": (13555.128758269739, 1389.8172076147441, (
                0.0, 0.0, 0.0, 1138.8723828359261, 0.0)),
            "claims_death": (2157.9119815735985, 28.189197143668032, (
                6.417231261166645, 9.973302559944203, 15.004501238959252,
                22.092817209038433, 27.97574245650574)),
            "claims_lapse": (6846.322565858186, 65.2647019591314, (
                41.648047178774966, 49.27412392469674, 56.42399703975825, 63.22122093474841,
                0.0)),
            "claims_maturity": (41450.08875729564, 41450.08875729564, (
                0.0, 0.0, 0.0, 0.0, 41450.08875729564)),
            "expenses": (230.2223728432453, 1.7609941453805282, (
                1.7609941453805282, 1.6966285361949347, 1.6508971994882502,
                1.603664120428503, 1.5753377541668858)),
            "liability_cf": (37129.41691930094, 41479.639837506315, (
                49.82627258532214, 60.944055020835876, 73.07939547820575,
                -1051.954680571711, 41479.639837506315)),
            "net_cf": (-37129.41691930094, 41479.639837506315, (
                -49.82627258532214, -60.944055020835876, -73.07939547820575,
                1051.954680571711, -41479.639837506315)),
        },
    },
    22: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.36245927875984346, 0.36245927875984346, (
                0.36245927875984346,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_death": (24.392739659108997, 24.392739659108997, (
                24.392739659108997,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (35718.22449726595, 35718.22449726595, (
                35718.22449726595,)),
            "expenses": (1.0873778362795303, 1.0873778362795303, (
                1.0873778362795303,)),
            "liability_cf": (35743.70461476134, 35743.70461476134, (
                35743.70461476134,)),
            "net_cf": (-35743.70461476134, 35743.70461476134, (
                -35743.70461476134,)),
        },
    },
    23: {"rows": 114, "months": (0, 28, 56, 84, 113),
        "result_cf": {
            "pols_if": (72.99941605165156, 0.727190863050259, (
                0.727190863050259, 0.6836468195903126, 0.6404665281836646,
                0.5974145080692788, 0.5631753943413594)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2391.9877455229403, 29.244649330890734, (
                11.81098115185049, 14.364592801776126, 22.823743311343947,
                25.547117447402005, 28.903898367345093)),
            "claims_lapse": (4810.4752163922185, 52.138344496243185, (
                42.343338883429844, 42.923982626919326, 51.88626978319431,
                48.39071877763893, 0.0)),
            "claims_maturity": (29925.665362335636, 29925.665362335636, (
                0.0, 0.0, 0.0, 0.0, 29925.665362335636)),
            "expenses": (232.80542843926006, 2.181572589150777, (
                2.181572589150777, 2.112930134137289, 2.039303485228442, 1.9891123580232246,
                1.9317873008358177)),
            "liability_cf": (37360.933752690056, 29956.501048003818, (
                56.33589262443111, 59.40150556283274, 76.7493165797667, 75.92694858306416,
                29956.501048003818)),
            "net_cf": (-37360.933752690056, 29956.501048003818, (
                -56.33589262443111, -59.40150556283274, -76.7493165797667,
                -75.92694858306416, -29956.501048003818)),
        },
    },
    24: {"rows": 327, "months": (0, 81, 163, 244, 326),
        "result_cf": {
            "pols_if": (209.19132653851494, 1.0, (
                0.0, 0.7789268526805754, 0.6093643263700479, 0.5129399713530726,
                0.4254303137748052)),
            "premiums": (42474.93994838799, 2400.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4052.3709931702742, 37.50822769701436, (
                0.0, 4.354502032868017, 8.151236648013285, 18.97356594329912,
                37.07119169141772)),
            "claims_lapse": (13210.370506554573, 106.8071059026183, (
                0.0, 32.8100520216314, 41.21058698459892, 50.72432664036379, 0.0)),
            "claims_maturity": (34774.801617854224, 34774.801617854224, (
                0.0, 0.0, 0.0, 0.0, 34774.801617854224)),
            "expenses": (2368.236029945599, 1623.0, (
                0.0, 2.555136960502848, 2.218486702719518, 2.0725673054295806,
                1.9077999255515299)),
            "liability_cf": (11930.839199136677, 34813.78060947119, (
                -0.0, 39.71969101500227, 51.58031033533172, 71.77045988909249,
                34813.78060947119)),
            "net_cf": (-11930.839199136677, 34813.78060947119, (
                0.0, -39.71969101500227, -51.58031033533172, -71.77045988909249,
                -34813.78060947119)),
        },
    },
    25: {"rows": 391, "months": (0, 97, 195, 292, 390),
        "result_cf": {
            "pols_if": (236.194795979381, 1.0, (
                0.0, 0.7573289637926254, 0.5839395717790867, 0.4783695424740451,
                0.3827866610625281)),
            "premiums": (50318.730826193205, 2520.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4732.729408450781, 41.584872224497076, (
                0.0, 3.4892380497368674, 6.302265748083763, 17.68670432858726,
                41.10033622890036)),
            "claims_lapse": (16893.07518006844, 103.94911282285835, (
                0.0, 36.17688745070651, 41.85467107657185, 56.73249987240909, 0.0)),
            "claims_maturity": (38554.35915533304, 38554.35915533304, (
                0.0, 0.0, 0.0, 0.0, 38554.35915533304)),
            "expenses": (2796.0227929075963, 1923.0, (
                0.0, 2.5593763899788926, 2.2230326318731004, 2.0514918183235413,
                1.849232009219969)),
            "liability_cf": (12657.455710566654, 38597.30872357116, (
                -0.0, 42.22550189042227, 50.37996945652871, 76.47069601931989,
                38597.30872357116)),
            "net_cf": (-12657.455710566654, 38597.30872357116, (
                0.0, -42.22550189042227, -50.37996945652871, -76.47069601931989,
                -38597.30872357116)),
        },
    },
}
# END generated fingerprint: Index_DE_SEC


@pytest.mark.cython
def test_a_month_past_two_tables_is_refused_for_the_first_read_compiled_too(sec_build,
                                                                            tmp_path):
    """Point 24, issued 120 months on for forty years, has *Indexjahre* past the forty years
    of both the returns and the Caps.  The month's return is read first, and is what the
    refusal names, compiled as in modelx: a compiled ``min`` does not evaluate two cells in
    the order they are written.  And the compiled run prints nothing beside: pandas takes a
    write into a DataFrame from compiled code for a chained one, and warns."""
    build = sec_build(SEC)
    late = put(24, duration_mth=-120, entry_age=25, ann_start_age=65)
    folder = compiled_case(build, tmp_path / "past",
                           model_points=late(CASES.committed()).loc[[24]])
    calls = [("index_return_capped_mth", (480,)), ("index_return_capped", (30, 1)),
             ("result_cf", ())]
    want = (f"ValueError: point_id 24: {RETURNS} has no return of its index at month t = "
            "480")
    with reading(folder, "past") as model:
        for name, args in calls:
            assert raised(point(model, 24).cells[name], *args) == want, name
    got = run_compiled(folder.parent, build.package.name, {"refs": {}, "calls": {0: calls}})
    assert got["exit"] == 0 and not got["stderr"], got["stderr"]
    assert got["values"][0] == [("raised", want)] * len(calls)


@pytest.mark.cython
def test_an_int_reference_given_a_fraction_is_cut_on_the_compiled_model(sec_build,
                                                                        tmp_path):
    """``Data.future_horizon_mth`` 90.5, which modelx refuses, is 90 there; and
    ``entry_age_min`` 25.5, which modelx compares as given, is 25."""
    build = sec_build(SEC)
    issued = put(1, entry_age=25, ann_start_age=65)(CASES.committed())
    folder = compiled_case(build, tmp_path / "cut", model_points=put(
        24, duration_mth=-90)(issued).loc[[1, 24]])
    calls = {0: [("proj_len", ())], 1: [("t_entry", ())]}
    asked = "future_horizon_mth must be a whole number of months, 0 or more, not 90.5"
    for refs, want in (({"Data.future_horizon_mth": 90.5}, f"ValueError: {asked}"),
                       ({"entry_age_min": 25.5}, "ValueError: point_id 1: entry_age 25 is "
                                                 "below entry_age_min, 25.5")):
        with reading(folder, "cut", refs) as model:
            assert first_refusal(model) == want
        got = run_compiled(folder.parent, build.package.name,
                           {"refs": refs, "calls": calls})
        assert got["exit"] == 0, got["stderr"]
        assert got["values"] == {0: [("ok", 480)], 1: [("ok", 90)]}, refs
    got = run_compiled(folder.parent, build.package.name, {
        "refs": {"Data.future_horizon_mth": 89.5}, "calls": {0: calls[0]}})
    assert got["values"][0] == [("raised", f"ValueError: {FILE}: duration_mth must be a "
                                 "whole number of months, -89 or more; it is not at "
                                 "point_id [24]")]
