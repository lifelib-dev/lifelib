"""KLV_DE_SEC: the kapitalbildende Lebensversicherung in force at a valuation date, and
compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the declaration and the expenses on the valuation clock, and when the
first reaches a policy; an anniversary, or the *Ablauf*, less than a month ahead; what the
contract keeps of the tariff it was written on, its reserve compared with one formed here,
and what of today reaches it; the parts a changed contract is stated in; the net premium its
own is held to; the bounds on what is issued, widened; the paid-up sum already bought; the
one flow in which the twin of S's in-force point parts from S; the caps, the floors and the
checks; five things S does that a reader would not expect; and C4, the compiled model
against modelx, on the splice grid, at the contract's extremes and where the caps bind
(DELIB-SEC-PLAN.md §5, §6.2).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import dataclasses
import math

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, cases, close, point, put, raised, reading, s_model, sec_model, spliced)
from de_sec_support import (SEC_SPECS, _klv_c4_also, build_sec_table, compiled_case,
                            compiled_mismatches, frame_mismatches, temp_inputs)

SEC, S = "KLV_DE_SEC", "KLV_DE_S"
FILE = "model_point_table_sec.csv"
RATES = "surplus_rate_table.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    t = 12 * proj["policy_term_max"] + data["future_horizon_mth"] + 2
    k = proj["policy_term_max"] + 2
    x = proj["issue_age_max"] + proj["policy_term_max"] + 1
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "k": k, ("k", "timing"): (k, 5), "x": x, ("sex_code", "x"): (2, x)}


def _extremes():
    """The longest frames the contract allows: forty years of cover, from 25 on a monthly
    payer who saves the surplus up, and from 60 on one who buys a bonus with it and is made
    paid-up a year before the end, each issued at the valuation date and 120 months after
    it."""
    table, term = CASES.committed(), {"policy_term": 40, "prem_term": 40}
    young = table.loc[[4]].assign(issue_age=25, **term)
    old = table.loc[[8]].assign(issue_age=60, bfz_year=39, **term)
    rows = pd.concat([young, old, young.assign(duration_mth=-120),
                      old.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


# ---------------------------------------------------------------------------
# The splice's inputs


def _uneven(rates):
    """The declarations of the splice: no two years of a path alike, so that a rate read a
    year early or late shows, and in some years below the guarantee, so that the interest
    surplus is floored; and a path of 9 per cent, whose credit outgrows the premium."""
    high = rates[rates["scenario_id"] == "base"].assign(
        scenario_id="high", decl_rate=0.09, term_rate=0.01, ans_rate=0.03)
    rates = pd.concat([rates, high], ignore_index=True)
    factor = 0.2 + 0.05 * ((7 * rates["policy_year"]) % 23)
    return rates.assign(**{column: rates[column] * factor
                           for column in ("decl_rate", "term_rate", "ans_rate")})


def _level_costs(costs):
    """The tariff's row with expenses that do not inflate, whose two clocks part on a policy
    in force (D7), and beside it one of 40 per mille *Zillmersatz*, the ceiling to 2014."""
    costs = costs.assign(expense_infl=0.0)
    return pd.concat([costs, costs.assign(cost_id="std_40", alpha_rate=0.04)],
                     ignore_index=True)


def _moved(rates, path, years):
    """The path ``path`` as a policy finds it on the valuation clock ``years`` policy years
    after S's first, or, below 0, that many before it.

    Year ``v`` of the valuation clock is S's policy year ``v + years``, held at the path's
    ends as S holds it.  A row restated from S's month ``d`` has ``d // 12`` whole years
    behind it, and the credit that closes the year under way falls in valuation year 1.  One
    issued ``j`` months later has its first credit in month ``j + 11``, of valuation year
    ``1 + ceil(j / 12)``, and ``-j // 12`` is less by that ceiling.
    """
    was = rates[rates["scenario_id"] == path].set_index("policy_year").sort_index()
    last = int(was.index.max())
    years_now = range(1, last + max(-years, 0) + 1)
    now = was.loc[[min(max(v + years, 1), last) for v in years_now]]
    return now.assign(scenario_id=f"{path}{years:+d}", policy_year=list(years_now))


def _own_paths(table):
    """The splice's table and paths on the valuation clock (DELIB-SEC-PLAN.md §4).

    S reads a declaration by the policy year and this model by the year counted from the
    valuation date, so a row restated in force, the twin of a point S has in force, and one
    issued later each read S's path moved by their ``source_mth``: :func:`_moved`.
    """
    years = table["source_mth"] // 12
    ids = [path if move == 0 else f"{path}{move:+d}"
           for path, move in zip(table["scenario_id"], years)]
    moves = sorted({(path, int(move)) for path, move in zip(table["scenario_id"], years)
                    if move != 0})
    def paths(rates):
        rates = _uneven(rates)
        return pd.concat([rates, *(_moved(rates, *move) for move in moves)],
                         ignore_index=True)
    return table.assign(scenario_id=ids), {RATES: paths}


# ---------------------------------------------------------------------------
# What the tests every SEC model takes need to know of this one

NUMBER, WHOLE_YEARS = "a number, 0 or more", "a whole number of years, 1 or more"
MULTIPLE = "a number above 0, at most 10"
IN_FORCE = "on a policy in force"
PAYING = f"{IN_FORCE} whose premiums run"
STATE = ("prem_gross_pp_init", "prem_freq_load_init", "unisex_share_1st_init",
         "av_sur_pp_init", "bonus_si_init", "term_bonus_pp_init", "surplus_credit_pp_init",
         "bfz_si_pp_init")
BALANCES = STATE[3:6]
NO_BALANCES = dict.fromkeys(BALANCES, 0.0)

FULL = frozenset({
    (1, 1), (1, 299), (2, 11), (2, 13), (3, 36), (3, 191), (4, 1), (5, 35), (5, 200),
    (6, 5), (6, 150), (7, 100), (8, 12), (8, 239), (9, 1), (9, 299), (10, 180), (11, 108),
    (11, 299), (12, 34), (13, 60), (14, 35), (14, 143), (101, 12), (101, 299), (102, 41),
    (102, 200), (103, 1), (103, 13), (103, 479), (104, 180), (104, 299),
    (9, -13), (102, -40), (103, -12)})

CASES = Cases(
    sec=SEC,
    # What ships off, on: a share of the terminal bonus paid on surrender and of the
    # Bewertungsreserven at the Ablauf, and the parameters of the two lapse constructions
    # no cell reads.  The declarations and the expenses are the edited files'.
    refs={"term_surr_share": 0.4, "bwr_rate": 0.05, "beta_shock": 1.5, "lapse_gap_a": 3.0},
    edits={RATES: _uneven, "cost_table.csv": _level_costs},
    sec_inputs=_own_paths,
    # Branches S's own points leave: Beitragsverrechnung in monthly bills, on a credit that
    # outgrows them; a woman's Bonussystem made paid-up, on two unequal sums and a loaded
    # death leg; a tariff of 2011, whose 40 per mille over forty premiums leave the first
    # year's reserve below 0, where the surplus and the § 169 value are both floored; and an
    # election after the last premium, which buys the whole sum.
    variants={101: (9, {"policy_id": "DE-KLV-V101", "prem_freq": "monthly",
                        "scenario_id": "high"}),
              102: (8, {"policy_id": "DE-KLV-V102", "sex": "F", "death_ratio": 0.8,
                        "prem_freq": "quarterly", "bfz_year": 8, "rating_factor": 1.25}),
              103: (1, {"policy_id": "DE-KLV-V103", "issue_year": 2011,
                        "rechnungszins": 0.0225, "cost_id": "std_40",
                        "policy_term": 40, "prem_term": 40}),
              104: (3, {"policy_id": "DE-KLV-V104", "bfz_year": 18})},
    splices=((1, 11), (1, 12), (1, 126), (2, 60), (3, 179), (3, 180), (4, 30), (5, 100),
             (6, 77), (7, 299), (8, 90), (9, 108), (9, 113), (9, 288), (10, 200), (11, 119),
             (11, 120), (11, 125), (12, 30), (12, 35), (13, 40), (14, 100), (101, 100),
             (101, 252), (102, 40), (102, 95), (102, 96), (102, 101), (103, 5), (103, 12),
             (104, 215), (104, 216),
             *sorted(case for case in FULL if case[1] > 0)),
    futures=((1, 3), (5, 7), (8, 1), (11, 12), (101, 25),
             *sorted((p, -d) for p, d in FULL if d < 0)),
    full=FULL,
    coded={"pols_if_at": ("BEF_DECR", "AFT_MORT", "AFT_LAPSE"),
           "claims": ("DEATH", "MATURITY", "LAPSE")},
    policy_years="k",
    annual=frozenset({"result_cf_annual", "result_surplus"}),
    # k_start is the year S's frame opens in, and here the one the policy is in.
    # av_sur_pp_init and bonus_si_init are the balances where the frame opens, S's at issue
    # and a restated row's at its own month.  scenario_id names the moved path.
    splice_exempt=frozenset({"k_start", "av_sur_pp_init", "bonus_si_init", "scenario_id"}),
    # S counts the renewal commission's policy years from the first of its frame, so its
    # in-force point pays none on the premium of month 168, the only one its first projected
    # year bills; here it is due (§6.2).  What the difference is,
    # test_a_policy_in_force_owes_the_renewal_commission_of_the_year_under_way says.
    twin_departs={10: {"commissions": (168,), "net_cf": (168,), "liability_cf": (168,),
                       "result_cf_annual": None}},
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_death", "pols_lapse", "pols_maturity", "pols_exit_cum", "premiums", "claims",
        "claim_expenses", "expenses", "commissions", "net_cf", "liability_cf"}),
    held=(("unisex_share", 0.9, ("unisex_share_1st", ("mort_rate_at_age", (60,)),
                                 "prem_gross_pp", "prem_net_level_pp", "prem_zill_pp",
                                 ("res_zill_pp", (15,)), ("surr_value_pp", (11,)))),
          ("freq_loading_table.csv",
           lambda t: t.assign(prem_freq_load=t["prem_freq_load"] + 0.01),
           ("prem_freq_load", ("prem_charged_pp", (0,)), ("prem_charged_inst_pp", (0,)),
            ("premiums", (0,)))),
          ("cost_table.csv", lambda t: t.assign(beta_rate=0.05, gamma_rate=0.002),
           ("prem_gross_pp", "beitragssumme", "alpha_cost", "prem_zill_pp",
            ("premiums", (0,))))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "issue_year": ("a whole number", ()),
        "issue_age": ("a whole number of years, 0 or more", (-1,)),
        "policy_term": (WHOLE_YEARS, (0,)),
        "prem_term": (WHOLE_YEARS, (0,)),
        "sum_assured": ("a number above 0", (0.0, -1.0)),
        "death_ratio": (MULTIPLE, (0.0, -0.1, 10.001, 100.0)),
        "rechnungszins": ("a number from 0 to 0.1", (-0.01, 0.1001, 0.25, 1.0)),
        "zillmer_on": ("0 or 1", (-1, 0.5, 2)),
        "rating_factor": ("a number from 1 to 10", (0.0, 0.5, 0.999, 10.001, 150.0)),
        "bfz_year": ("a whole number of years, 0 or more", (-1,)),
        "prem_gross_pp_init": (f"a number above 0 {PAYING}", (0.0, -1.0)),
        "prem_freq_load_init": (f"a number from 1 to below 2 {PAYING}",
                                (0.0, 0.05, 0.99, 2.0, 105.0)),
        "unisex_share_1st_init": (f"a number from 0 to 1 {IN_FORCE}", (-0.1, 1.01, 50.0)),
        "av_sur_pp_init": (f"{NUMBER}, {IN_FORCE}", (-1.0,)),
        "bonus_si_init": (f"{NUMBER}, {IN_FORCE}", (-1.0,)),
        "term_bonus_pp_init": (f"{NUMBER}, {IN_FORCE}", (-1.0,)),
        "surplus_credit_pp_init": (f"{NUMBER}, where beitragsverrechnung takes it off a "
                                   "bill to come", (-1.0,)),
        "bfz_si_pp_init": (f"a number above 0 {IN_FORCE} past its bfz_year", (0.0, -1.0)),
    },
    read_on={**dict.fromkeys(STATE[:6], (10, 15)), "surplus_credit_pp_init": (21, 22),
             "bfz_si_pp_init": (23, 24)},
    # Three quarters of a premium are less than its net premium, and of no surcharge none.
    moves={"prem_gross_pp_init": (10, 1_900.0), "prem_freq_load_init": (18, 1.1)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a paying term past the cover", put(1, prem_term=26),
         f"{FILE}: prem_term must be policy_term or less; it is not at point_id [1]"),
        ("an election past the cover", put(1, bfz_year=26),
         f"{FILE}: bfz_year must be policy_term or less; it is not at point_id [1]"),
        *((f"a premium of {value} once the premiums are over",
           put(label, prem_gross_pp_init=value),
           f"{FILE}: prem_gross_pp_init must be {NUMBER}, {IN_FORCE}; it is not at "
           f"point_id [{label}]")
          for label, value in ((17, -2_800.0), (24, math.inf))),
        ("a surcharge on an annual payer", put(15, prem_freq_load_init=1.05),
         f"{FILE}: prem_freq_load_init must be 1 where prem_freq is one premium a year or "
         "unterjaehrig_form is echt; it is not at point_id [15]"),
        ("a surcharge on an echt payer", put(18, unterjaehrig_form="echt"),
         f"{FILE}: prem_freq_load_init must be 1 where prem_freq is one premium a year or "
         "unterjaehrig_form is echt; it is not at point_id [18]"),
        *((f"{case} on women's rates alone", put(label, unisex_share_1st_init=0.0),
           f"{FILE}: unisex_share_1st_init must be above 0 {IN_FORCE}, but a woman's of an "
           f"issue_year before 2013; it is not at point_id [{label}]")
          for case, label in (("a man's tariff", 10), ("a unisex tariff", 19))),
        *((f"{column} before the first anniversary",
           put(15, **{"duration_mth": 11, **NO_BALANCES, column: 1.0}),
           f"{FILE}: {column} must be 0 before the first anniversary, duration_mth 12; it "
           "is not at point_id [15]")
          for column in BALANCES),
        *((f"a paid-up sum {case}", put(label, bfz_si_pp_init=900.0),
           f"{FILE}: bfz_si_pp_init must be 0 on a policy whose bfz_year is 0 or lies "
           f"ahead; it is not at point_id [{label}]")
          for case, label in (("without an election", 15), ("before its election", 25))),
        *((f"no last credit with {case}",
           put(21, duration_mth=months, prem_freq=freq, prem_freq_load_init=load,
               surplus_credit_pp_init=None),
           f"{FILE}: surplus_credit_pp_init must be {NUMBER}, where beitragsverrechnung "
           "takes it off a bill to come; it is not at point_id [21]")
          for case, months, freq, load in (
              ("a monthly bill of the year to come", 119, "monthly", 1.05),
              ("the year's last quarterly bill due", 117, "quarterly", 1.03))),
        ("a paid-up sum above the one it replaces", put(24, bfz_si_pp_init=50_501.0),
         f"{FILE}: bfz_si_pp_init must be sum_assured or less; it is not at point_id [24]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in STATE),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a surplus use that is none of the three", put(5, surplus_use="fonds"),
         f"{FILE}: surplus_use must be ansammlung, bonus or beitragsverrechnung; it is not "
         "at point_id [5]"),
        ("a legal form that is neither", put(5, unterjaehrig_form=None),
         f"{FILE}: unterjaehrig_form must be echt or unecht; it is not at point_id [5]"),
        ("a Zahlweise with no row", put(5, prem_freq="weekly"),
         "freq_loading_table.csv has no row for the prem_freq of point_id [5]"),
        ("a Zahlweise with no row, in force", put(15, prem_freq="weekly"),
         "freq_loading_table.csv has no row for the prem_freq of point_id [15]"),
        ("a tariff with no row", put(5, cost_id="std_40"),
         "cost_table.csv has no row for the cost_id of point_id [5]"),
        ("a declaration with no rows", put(5, scenario_id="high"),
         "surplus_rate_table.csv has no scenario for the scenario_id of point_id [5]"),
    ),
    tables=(
        ("mortality without a rate column", "mort_table.csv",
         lambda t: t.drop(columns="mort_rate_1st"),
         "mort_table.csv has no mort_rate_1st column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "X", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("mort_rate_1st", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: mort_rate_1st must be a number from 0 to 1; it is not on line "
         "[8]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages of sex M must run from 0 to 120 without a gap or a "
         "repeat"),
        ("mortality that stops at 60", "mort_table.csv", lambda t: t[t["age"] <= 60],
         "point_id 1: mort_table.csv has no rate at age 61"),
        ("mortality that starts at 38", "mort_table.csv", lambda t: t[t["age"] > 37],
         "point_id 1: mort_table.csv has no rate at age 37"),
        ("certain death on the first order", "mort_table.csv",
         lambda t: t.assign(mort_rate_1st=t["mort_rate_1st"].where(t["age"] != 50, 1.0)),
         "point_id 1: the first-order death rate at age 50, 1.0, is not below 1"),
        ("lapses without the Stornoabzug", "lapse_table.csv",
         lambda t: t.drop(columns="storno_rate"),
         "lapse_table.csv has no storno_rate column"),
        ("no lapses at all", "lapse_table.csv", lambda t: t.iloc[:0],
         "lapse_table.csv has no rows"),
        ("a lapse rate below 0", "lapse_table.csv", _cell("lapse_rate", -0.01, 4),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a Stornoabzug in per cent", "lapse_table.csv", _cell("storno_rate", 7.5, 7),
         "lapse_table.csv: storno_rate must be a number from 0 to 1; it is not on line "
         "[7]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=0),
         "lapse_table.csv: the policy years must run from 1 without a gap or a repeat"),
        ("declarations without a rate column", RATES, lambda t: t.drop(columns="ans_rate"),
         f"{RATES} has no ans_rate column"),
        ("a blank scenario", RATES, _cell("scenario_id", None, 3),
         f"{RATES}: scenario_id must not be blank; it is on line [3]"),
        *((f"a declared {column} in per cent", RATES, _cell(column, value, 4),
           f"{RATES}: {column} must be a number from 0 to 0.2; it is not on line [4]")
          for column, value in (("decl_rate", 2.7), ("term_rate", 0.4),
                                ("ans_rate", 0.9))),
        ("a year of a path missing", RATES, lambda t: t.drop(index=3),
         f"{RATES}: the years of scenario base must run from 1 without a gap or a repeat"),
        ("costs without a loading", "cost_table.csv",
         lambda t: t.drop(columns="gamma_rate"), "cost_table.csv has no gamma_rate column"),
        ("a blank cost_id", "cost_table.csv", _cell("cost_id", None),
         "cost_table.csv: cost_id must not be blank; it is on line [2]"),
        ("a tariff twice", "cost_table.csv", lambda t: pd.concat([t, t]),
         "cost_table.csv: cost_id must appear once; it does not at cost_id ['std_2026']"),
        ("a Zillmersatz in per mille", "cost_table.csv", _cell("alpha_rate", 25.0),
         "cost_table.csv: alpha_rate must be a number from 0 to 1; it is not at cost_id "
         "['std_2026']"),
        ("an expense below 0", "cost_table.csv", _cell("maint_expense", -45.0),
         "cost_table.csv: maint_expense must be a number, 0 or more; it is not at cost_id "
         "['std_2026']"),
        ("an inflation in per cent", "cost_table.csv", _cell("expense_infl", 0.9),
         "cost_table.csv: expense_infl must be a number from -0.2 to 0.2; it is not at "
         "cost_id ['std_2026']"),
        ("loadings past the annuity", "cost_table.csv", _cell("alpha_rate", 1.0),
         "point_id 1: degenerate premium equivalence: loadings exceed the annuity"),
        ("instalments without their column", "freq_loading_table.csv",
         lambda t: t.drop(columns="instalments"),
         "freq_loading_table.csv has no instalments column"),
        ("a Zahlweise twice", "freq_loading_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "freq_loading_table.csv: prem_freq must appear once; it does not at prem_freq "
         "['annual']"),
        ("five instalments a year", "freq_loading_table.csv", _cell("instalments", 5),
         "freq_loading_table.csv: instalments must divide the 12 months of a year; it does "
         "not at prem_freq ['annual']"),
        *((f"a surcharge {case}", "freq_loading_table.csv",
           _cell("prem_freq_load", value, 5),
           "freq_loading_table.csv: prem_freq_load must be a number from 1 to below 2; it "
           "is not at prem_freq ['monthly']")
          for case, value in (("without its 1", 0.05), ("in per cent", 105.0))),
    ),
    not_issued=(
        ("a cover past forty years", 1, {"policy_term": 41},
         "policy_term 41 is above policy_term_max, 40"),
        ("a life under 18", 1, {"issue_age": 17},
         "issue_age 17 is below issue_age_min, 18"),
        ("a life past 60", 1, {"issue_age": 61},
         "issue_age 61 is above issue_age_max, 60"),
        ("in force past its cover", 10, {"duration_mth": 360},
         "duration_mth 360 is at or past the end of cover, policy month 360"),
        ("a premium given per instalment", 18, {"prem_gross_pp_init": 167.0},
         "prem_gross_pp_init 167.0 is below the net premium of its basis, 1811.15 a year"),
        ("half a year's premium, on a man's contract of 1999", 10,
         {"issue_year": 1999, "rechnungszins": 0.04, "sum_assured": 50_000.0,
          "issue_age": 25, "policy_term": 40, "prem_term": 40, "duration_mth": 324,
          "unisex_share_1st_init": 1.0, "prem_gross_pp_init": 356.26},
         "prem_gross_pp_init 356.26 is below the net premium of its basis, 559.54 a year"),
        ("the premiums of the whole term", 15, {"prem_gross_pp_init": 50_101.0},
         "prem_gross_pp_init 50101.0 is above twice the net premium of its basis, 1811.15 "
         "a year"),
    ),
    # New business, and one issued later; the paying term over; monthly bills inside the
    # § 161 window; the Bonussystem; Beitragsverrechnung; a contract paid up; and one whose
    # election lies ahead and fails.
    sampled=(1, 17, 18, 20, 21, 24, 25, 26),
    unread=(
        ("a premium once the paying term is over", 17, {},
         {"prem_gross_pp_init": None, "prem_freq_load_init": None, "prem_freq": None,
          "unterjaehrig_form": None}),
        ("a single premium two years ago", 16, {"duration_mth": 24},
         {"prem_gross_pp_init": 0.0, "prem_freq_load_init": 0.0}),
        ("a premium on a contract paid up", 24, {},
         {"prem_gross_pp_init": None, "prem_freq_load_init": 1.05, "prem_freq": None}),
        ("the last credit where it went into an account", 15, {},
         {"surplus_credit_pp_init": 301.25}),
        ("no last credit where it went into an account", 20, {},
         {"surplus_credit_pp_init": None}),
        ("the last credit once the year's bill is paid", 21, {"duration_mth": 113},
         {"surplus_credit_pp_init": None}),
        ("the last credit once the year's last quarterly bill is paid", 21,
         {"duration_mth": 118, "prem_freq": "quarterly", "prem_freq_load_init": 1.03},
         {"surplus_credit_pp_init": None}),
        *(("the paid-up sum of a contract no one holds", 25,
           {"duration_mth": 40, "policy_count": 0.0}, {"bfz_si_pp_init": value})
          for value in (None, "offen")),
        ("a smoker status", 15, {}, {"smoker": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("mort_be_factor", 0.5, "mort_rate", [13]),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The declaration and the expenses, on the valuation clock


def test_a_policy_is_credited_the_declaration_of_the_year_its_credit_falls_in(tmp_path):
    """Two policies credited in one month are credited one declaration, whatever their ages.

    Each path is given a rate of its own for every year of the valuation clock.  Policy year
    k closes in month ``anniv_mth(k)``, and the three rates are those of the year that month
    lies in, 1 for months 0 to 11.  Point 15, 126 months in, closes its eleventh policy year
    in month 5 and its twelfth in month 17; point 21, on its ninth anniversary, closes its
    tenth in month 11; and point 26, issued three months on, its first in month 14, so the
    declaration of the first twelve months credits it nothing.  Past the last year of a path
    its last rate is held.
    """
    def paths(rates):
        rates = rates[rates["policy_year"] <= 20]
        year = rates["policy_year"]
        return rates.assign(decl_rate=0.02 + 0.001 * year, term_rate=0.0001 * year,
                            ans_rate=0.01 + 0.001 * year)
    folder = CASES.inputs(tmp_path, edits={RATES: paths})
    with reading(folder, "paths") as model:
        credited = {15: (10, 5, 1), 21: (9, 11, 1), 26: (0, 14, 2)}
        for label, (k, month, year) in credited.items():
            p = point(model, label)
            assert (p.anniv_mth(k), p.decl_year(k)) == (month, year), label
            assert p.is_anniv(month) and p.duration(month) == k
            assert p.decl_rate(k) == pytest.approx(0.02 + 0.001 * year, rel=1e-14)
            assert p.decl_rate(k + 1) == pytest.approx(0.021 + 0.001 * year, rel=1e-14)
        for key in point_keys(model):
            p = projection(model, key)
            for k in range(p.k_start(), p.policy_term()):
                year = min(p.anniv_mth(k) // 12 + 1, 20)
                got = (p.decl_rate(k), p.term_rate(k), p.ans_rate(k))
                assert got == pytest.approx((0.02 + 0.001 * year, 0.0001 * year,
                                             0.01 + 0.001 * year), rel=1e-14), (key, k)
            if p.k_start() > 0:
                assert p.decl_rate(p.k_start() - 1) == 0.0


def test_the_splice_reads_s_s_path_moved_to_the_valuation_clock():
    """:func:`_moved`, on its own: the first year of the valuation clock is the S policy
    year whose credit falls in it, and past S's last year S's last rate is held.

    At S's month 126 the policy year under way is the eleventh, and its credit is the first;
    at month 108, the ninth anniversary, the tenth's.  A policy issued three or twelve
    months on is credited first in valuation year 2, and one issued thirteen in year 3.
    """
    rates = pd.DataFrame({"scenario_id": "p", "policy_year": range(1, 41),
                          "decl_rate": [0.001 * year for year in range(1, 41)]})
    for d, first in ((126, 11), (108, 10), (11, 1), (12, 2), (479, 40)):
        moved = _moved(rates, "p", d // 12).set_index("policy_year")["decl_rate"]
        assert moved[1] == 0.001 * first, d
        assert moved[2] == 0.001 * min(first + 1, 40) and moved[40] == 0.001 * 40, d
    for late, year in ((3, 2), (12, 2), (13, 3)):
        moved = _moved(rates, "p", -late // 12).set_index("policy_year")["decl_rate"]
        assert moved[year] == 0.001 and moved[year + 1] == 0.002, late
        assert moved.index[-1] == 39 + year and moved.iloc[-1] == 0.001 * 40, late


def test_today_s_declaration_reaches_a_policy_at_its_next_anniversary(tmp_path):
    """What the policy year under way fixed when it began holds until it ends.

    A declaration of nothing and one of twice today's are read beside today's.  Point 15,
    six months short of its anniversary, is paid the balances it brought, whatever is
    declared, on every claim before the anniversary month, and today's credit from it on.
    And a bill is net of the credit already made: point 21, on its anniversary, pays its
    2,004.04 € less the 267.70 € credited that day, and point 21 as a quarterly payer five
    months later still pays two instalments net of it, in months 1 and 4; today's
    declaration is in the bills of the next policy year.
    """
    table = put(22, duration_mth=113, prem_freq="quarterly", prem_freq_load_init=1.03)(
        CASES.committed().loc[[15, 21, 21]].set_axis(
            pd.Index([15, 21, 22], name="point_id")))
    paid, annual, quarterly = {}, {}, {}
    for scale in (0.0, 1.0, 2.0):
        folder = CASES.inputs(tmp_path / str(scale), table, {RATES: lambda t: t.assign(
            **{rate: scale * t[rate] for rate in ("decl_rate", "term_rate", "ans_rate")})})
        with reading(folder, "declared") as model:
            p = point(model, 15)
            paid[scale] = [(p.benefit_full_pp(t), p.surr_value_pp(t)) for t in range(12)]
            annual[scale], quarterly[scale] = (
                [point(model, label).prem_inst_pp(t) for t in range(20)]
                for label in (21, 22))
    row = table.loc[15]
    assert paid[1.0][0][0] == pytest.approx(
        50_000.0 + row["av_sur_pp_init"] + row["term_bonus_pp_init"], rel=1e-14)
    for scale in (0.0, 2.0):
        assert paid[scale][:5] == paid[1.0][:5]
        assert all(a != b for a, b in zip(paid[scale][5:], paid[1.0][5:]))
    charge, credit = table.loc[21, ["prem_gross_pp_init", "surplus_credit_pp_init"]]
    assert (charge, credit) == pytest.approx((2004.04, 267.70), abs=0.005)
    for scale in paid:
        assert annual[scale][0] == pytest.approx(charge - credit, rel=1e-14)
        assert [t for t in range(20) if quarterly[scale][t]] == [1, 4, 7, 10, 13, 16, 19]
        for t in (1, 4):
            assert quarterly[scale][t] == pytest.approx((1.03 * charge - credit) / 4,
                                                        rel=1e-14)
    assert annual[0.0][12] == pytest.approx(charge, rel=1e-14)
    assert annual[2.0][12] < annual[1.0][12] < annual[0.0][12]
    assert quarterly[2.0][7] < quarterly[1.0][7] < quarterly[0.0][7]


def test_expenses_inflate_from_the_valuation_date_for_every_policy_alike(s_model,
                                                                        sec_model):
    """The splice levels the expenses, whose two clocks part, so their clock is held here.

    A month's maintenance is a twelfth of 45 €, 1.8 per cent more for each whole year since
    the valuation date, on a policy issued that day and on point 10 alike, whose own
    ``KLV_DE_S`` has inflated for fourteen years by then.  The 300 € of acquisition fall in
    the issue month alone, uninflated.  On new business the schedule is S's, a policy year
    being a year of ``t``.
    """
    for key in point_keys(sec_model):
        p = projection(sec_model, key)
        for t in range(p.proj_len()):
            want = 45.0 / 12.0 * 1.018 ** (t // 12) if t >= p.t_entry() else 0.0
            assert p.expenses_pp(t) == pytest.approx(
                want + 300.0 * (p.duration_mth(t) == 0), rel=1e-13), (key, t)
    s, p = projection(s_model, 1), point(sec_model, 1)
    assert [p.inflation_factor(12 * k + 11) for k in range(25)] == [
        s.inflation_factor(k) for k in range(25)]
    s, p = projection(s_model, 10), point(sec_model, 10)
    assert s.expenses_pp(168) == pytest.approx(1.018 ** 14 * p.expenses_pp(0), rel=1e-13)


# ---------------------------------------------------------------------------
# An anniversary, or the Ablauf, less than a month ahead


def _in_force(s_model, pairs):
    """S's points in force at the months of ``pairs``, as the generator restates them,
    numbered from 1."""
    spec = dataclasses.replace(SEC_SPECS[SEC], derived=tuple(pairs), future=())
    table, _ = build_sec_table(spec, s_model)
    rows = table.loc[table["row_kind"] == "derived"].drop(columns="point_id")
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))


def test_an_anniversary_less_than_a_month_ahead_is_in_the_opening_balances(tmp_path,
                                                                           s_model):
    """Two weeks before its tenth anniversary a policy has begun 120 months, and month 0 is
    that anniversary's.  The year that closes with it is no month of the model, so the
    columns hold its interest and its credit.

    They are what the model itself makes of the policy given one month fewer, on the
    balances of the anniversary before: month 0 closes the year, and from month 1 on the
    flows are those of the policy given with 120.  That is held on each
    *Überschussverwendung* and each *Zahlweise*, and where the election falls on that day;
    and a monthly payer alone is billed again for the month under way.  Given with 120
    months and the balances before the close, the policy loses the year's credit: point 1
    is paid 573.33 € less at the *Ablauf*.
    """
    pairs = ((1, 120), (8, 96), (9, 108), (11, 120), (4, 36), (6, 60), (7, 24))
    n = len(pairs)
    ahead = _in_force(s_model, pairs)
    before = _in_force(s_model, [(label, d - 1) for label, d in pairs])
    unclosed = ahead.assign(**{column: before[column] for column in STATE[3:7]})
    folder = CASES.inputs(tmp_path, pd.concat([ahead, before, unclosed]).set_axis(
        pd.RangeIndex(1, 1 + 3 * n, name="point_id")), {"cost_table.csv": _level_costs})
    with reading(folder, "closing") as model:
        for i, (label, d) in enumerate(pairs, 1):
            p, early, short = (point(model, i + j * n) for j in range(3))
            k, last = d // 12, p.proj_len() - 1
            assert (p.k_start(), early.k_start(), early.is_anniv(0)) == (k, k - 1, True)
            closed = (early.av_sur_pp(k), early.bonus_si_pp(k), early.term_bonus_pp(k),
                      early.surplus_credit_pp(k - 1) if label == 9 else 0.0,
                      early.bfz_si_pp())
            held = ahead.loc[i, list(STATE[3:])].astype(float).tolist()
            assert held == pytest.approx(closed, rel=1e-12), label
            assert frame_mismatches(early.result_cf(), p.result_cf(), t_offset=1) == []
            assert (early.premiums(0) > 0.0) == (label == 4), label
            lost = p.benefit_maturity_pp(last) - short.benefit_maturity_pp(last)
            assert lost > 0.0, label
            if label == 1:
                assert lost == pytest.approx(573.33, abs=0.005)


def test_a_contract_whose_ablauf_is_less_than_a_month_ahead_is_in_its_last_month(tmp_path,
                                                                                 s_model):
    """It has begun every month of its cover, which is refused, and is given one month
    fewer: month 0 closes its last year and pays it out, as S's last month does.

    One that has paid monthly to the end owes no bill in that month.  Given as an annual
    payer it has none, and is paid the same.
    """
    row = _in_force(s_model, [(4, 299)])
    rows = [row, row.assign(prem_freq="annual", prem_freq_load_init=1.0),
            row.assign(duration_mth=300)]
    folder = CASES.inputs(tmp_path, pd.concat(rows).set_axis(
        pd.RangeIndex(1, 4, name="point_id")))
    paid = ["claims_death", "claims_maturity", "claims_lapse"]
    theirs = projection(s_model, 4).result_cf().loc[299]
    with reading(folder, "last") as model:
        monthly, annual = (point(model, label).result_cf() for label in (1, 2))
        for flows in (monthly, annual):
            assert flows.index.tolist() == [0]
            assert flows.loc[0, paid].tolist() == pytest.approx(theirs[paid].tolist(),
                                                                rel=1e-12)
        assert monthly.at[0, "premiums"] == pytest.approx(theirs["premiums"], rel=1e-12)
        assert monthly.at[0, "premiums"] > 0.0
        assert annual.at[0, "premiums"] == annual.at[0, "commissions"] == 0.0
        assert raised(point(model, 3).result_cf) == (
            "ValueError: point_id 3: duration_mth 300 is at or past the end of cover, "
            "policy month 300")


# ---------------------------------------------------------------------------
# What the contract keeps of the tariff it was written on


def _first_order(share, x0, years, interest):
    """The worth of a contract from its last year back, on the first-order table and
    nothing of the model's: a function of what is paid at the end, on a death and as a
    premium, the last in the first ``m`` years, that returns the value at every year.

    ``V(k) = v (q D + (1 - q) V(k + 1)) + P``, the recursion a *Deckungskapital* follows, on
    ``share`` of the men's rates and the rest of the women's from age ``x0`` on.
    """
    rates = pd.read_csv(CASES.folder / "mort_table.csv").set_index(["sex", "age"])
    q = [share * rates.at[("M", x0 + k), "mort_rate_1st"]
         + (1.0 - share) * rates.at[("F", x0 + k), "mort_rate_1st"] for k in range(years)]

    def back(end, claim, premium=0.0, m=0):
        values = [end]
        for k in range(years - 1, -1, -1):
            values.append((q[k] * claim + (1.0 - q[k]) * values[-1]) / (1.0 + interest)
                          + premium * (k < m))
        return values[::-1]
    return back


@pytest.mark.parametrize("label, share, sex, year, d", [
    (10, 1.0, "M", 2012, 168), (15, 0.5, "M", 2012, 126), (19, 0.0, "F", 2012, 299),
    (10, 1.0, "M", 2007, 13)],
    ids=("a man's tariff", "a unisex tariff", "a woman's tariff", "before the VVG of 2008"))
def test_a_reserve_in_force_is_struck_on_the_contract_s_own_basis(tmp_path, label, share,
                                                                  sex, year, d):
    """The § 169 value of a policy in force, against one formed here.

    By the recursion of :func:`_first_order`: on the men's rates alone or the women's, as
    tariffs priced before 21 December 2012, and on the blend; at the policy's own
    *Rechnungszins*; and with the acquisition cost of the premium the policy was written at
    spread over all its premiums, or, where that leaves more, over five years.  A contract
    of 2007 has half the net reserve in the place of the second, which leaves it more at the
    end of its first year and at no other.
    """
    table = put(label, unisex_share_1st_init=share, issue_year=year, duration_mth=d,
                rechnungszins=0.0175)(CASES.committed())
    row = table.loc[label]
    assert row["sex"] == sex
    n, m, total = int(row["policy_term"]), int(row["prem_term"]), row["sum_assured"]
    back = _first_order(share, int(row["issue_age"]), n, 0.0175)
    benefit, annuity = back(total, total), back(0.0, 0.0, 1.0, m)
    net = [b - benefit[0] / annuity[0] * a for b, a in zip(benefit, annuity)]
    cost = 0.025 * row["prem_gross_pp_init"] * m
    zillmer = [net[k] - cost * annuity[k] / annuity[0] for k in range(n + 1)]
    floor = [net[k] / 2.0 if year < 2008 else net[k] - cost * max(1.0 - k / 5.0, 0.0)
             for k in range(n + 1)]
    want = [max(*both, 0.0) for both in zip(zillmer, floor)]
    with reading(CASES.inputs(tmp_path, table), "basis") as model:
        p = point(model, label)
        assert p.res_guar_close_pp(0) == pytest.approx(
            want[p.k_start() + p.is_anniv(0)], rel=1e-10)
        for k in range(p.k_start(), n):
            assert p.res_guar_pp(k) == pytest.approx(want[k + 1], rel=1e-10), k
            assert p.res_net_pp(k) == pytest.approx(net[k], rel=1e-10), k
    if year < 2008:
        assert [k for k in range(1, n) if floor[k] > zillmer[k]] == [1]


def test_the_floor_under_the_surrender_value_is_that_of_the_year_of_conclusion(tmp_path):
    """§ 169 Abs. 3 VVG is the law of the contracts concluded since 2008.

    Point 10, of 2012, is surrendered for 25,279.28 € in month 0, and for as much as a
    contract of 2008.  As one of 2007 it is worth its *gezillmerte Deckungskapital*, and
    fetches 648.18 € less; and what it pays on a death and at the *Ablauf* is the same.
    ``KLV_DE_S`` gives the contract of 2007 the floor of the others.
    """
    paid = {}
    for year in (2012, 2008, 2007):
        folder = CASES.inputs(tmp_path / str(year), put(10, issue_year=year)(
            CASES.committed()))
        with reading(folder, "year") as model:
            p = point(model, 10)
            paid[year] = p.surr_value_pp(0), p.result_cf()
            assert p.check_surr_floor() and p.check_surr_nonneg()
            if year == 2007:
                assert p.res_guar_close_pp(0) == p.res_zill_pp(14) > 0.5 * p.res_net_pp(14)
                old = p.surr_value_pp(0) - p.surr_value_pp(12)
    assert paid[2012][0] == paid[2008][0] == pytest.approx(25_279.28, abs=0.005)
    assert paid[2012][1].equals(paid[2008][1])
    assert paid[2012][0] - paid[2007][0] == pytest.approx(648.18, abs=0.005)
    moved = [column for column in paid[2007][1]
             if not paid[2007][1][column].equals(paid[2012][1][column])]
    assert moved == ["claims_lapse", "net_cf", "liability_cf"]
    table = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    folder = temp_inputs(tmp_path / "s", model_path(S),
                         model_points=put(10, issue_year=2007)(table))
    with reading(folder, "theirs") as theirs:
        s = projection(theirs, 10)
        assert s.surr_value_pp(168) == pytest.approx(paid[2012][0], rel=1e-12)
        assert s.surr_value_pp(168) - s.surr_value_pp(180) != pytest.approx(old, rel=1e-3)


LIVES = frozenset({"pols_if", "premiums", "claims_death", "claims_maturity", "claims_lapse",
                   "expenses", "commissions"})
CLAIMS = frozenset({"claims_death", "claims_maturity", "claims_lapse"})
#: Every number of today's basis, as the page sorts them: what reaches a policy in force, by
#: the flows it moves and the value it is given here, a Reference's own or, for a column,
#: 1.1 times the table's; and what does not.
REACHES = {
    "mort_be_factor": (LIVES, 0.8), "suicide_share": ({"claims_death"}, 0.05),
    "bfz_min_si": (LIVES - {"premiums", "commissions"}, 800.0),
    "term_surr_share": ({"claims_death", "claims_lapse"}, 0.4),
    "bwr_rate": ({"claims_maturity"}, 0.05),
    "mort_rate_1st": (LIVES, None), "lapse_rate": (LIVES, None),
    "storno_rate": ({"claims_death", "claims_lapse"}, None),
    "decl_rate": (CLAIMS | {"premiums"}, None),
    "term_rate": ({"claims_death", "claims_maturity"}, None), "ans_rate": (CLAIMS, None),
    "alpha_rate": (CLAIMS | {"premiums"}, None), "maint_expense": ({"expenses"}, None),
    "expense_infl": ({"expenses"}, None), "claim_expense": ({"expenses"}, None),
    "comm_renew_rate": ({"commissions"}, None)}
KEPT = {
    "unisex_share": 0.9, "beta_shock": 2.0, "lapse_gap_a": 2.0, "ref_rate": 0.05,
    "issue_age_min": 30, "issue_age_max": 65, "policy_term_max": 45, "roll_fwd_tol": 1e-9,
    **dict.fromkeys(("beta_rate", "gamma_rate", "acq_expense", "comm_init_rate",
                     "prem_freq_load", "hoechstrechnungszins", "hoechstzillmersatz"))}


def test_what_of_today_reaches_a_policy_in_force_is_what_the_page_lists(tmp_path,
                                                                        sec_model):
    """Each Reference and each column of the six tables is moved, and the flows of three
    policies in force compared: a monthly payer 30 months in, whose surrender value serves
    the § 161 window; one on *Beitragsverrechnung*; and one whose election lies ahead.

    What the page says reaches a policy moves the flows it says, and what it says does not
    is moved all at once and moves none.  And the two lists together are every number there
    is, so that a new one cannot be left out.  The keys of the tables, the codes and the
    instalments a *Zahlweise* stands for are no assumptions.
    """
    files = {}
    for path in CASES.folder.glob("*_table.csv"):
        for column, kind in pd.read_csv(path).dtypes.items():
            if kind.kind in "if" and not path.name.startswith("model_point"):
                files[column] = path.name
    keys = {"age", "policy_year", "issue_year", "instalments"}
    refs = {name for name, value in sec_model.Projection.refs.items()
            if isinstance(value, (int, float)) and name == name.lower() and name != "idx"}
    assert set(files) - keys | refs == set(REACHES) | set(KEPT)
    assert not set(REACHES) & set(KEPT)

    def flows(tag, values):
        edits = {}
        for column in (name for name, value in values.items() if value is None):
            edits.setdefault(files[column], []).append(column)
        def up(columns):
            return lambda t: t.assign(**{c: (1.1 * t[c]).clip(upper=1.0) for c in columns})
        folder = CASES.inputs(tmp_path / tag, edits={
            name: up(columns) for name, columns in edits.items()})
        with reading(folder, "today", {name: value for name, value in values.items()
                                       if value is not None}) as model:
            return [point(model, label).result_cf()[sorted(LIVES)]
                    for label in (18, 21, 25)]
    was = flows("was", {})
    def moved(now):
        return {column for a, b in zip(was, now) for column in a
                if not a[column].equals(b[column])}
    assert moved(flows("kept", KEPT)) == set()
    for name, (columns, value) in REACHES.items():
        assert moved(flows(name, {name: value})) == columns, name
    folder = CASES.inputs(tmp_path / "row", edits={
        "cost_table.csv": lambda t: t.assign(alpha_rate=0.04)})
    with reading(folder, "row") as model:
        assert point(sec_model, 18).surr_value_pp(0) == pytest.approx(2_590.38, abs=0.005)
        assert point(model, 18).surr_value_pp(0) == pytest.approx(2_184.56, abs=0.005)


def test_what_no_flow_reads_reaches_the_model_as_the_table_gives_it(tmp_path):
    """An opening column no flow of its point reads is neither refused nor mended.

    Point 21, five months past its ninth anniversary, has paid the year's bill, which was
    net of the last credit.  A blank there is 0 and a credit below 0 stands; and a text is
    NaN, which the one check that reads the credit does not pass.  The flows are the same
    each time.
    """
    row = put(21, duration_mth=113)(CASES.committed()).loc[[21]]
    was = row.at[21, "surplus_credit_pp_init"]
    table = pd.concat([put(21, surplus_credit_pp_init=value)(row)
                       for value in (was, None, -50.0, "offen")])
    folder = CASES.inputs(tmp_path, table.set_axis(
        pd.RangeIndex(1, 5, name="point_id")), source=[21] * 4)
    with reading(folder, "unread") as model:
        points = [point(model, label) for label in range(1, 5)]
        held = [p.surplus_credit_pp_init() for p in points]
        assert held[:3] == [was, 0.0, -50.0] and math.isnan(held[3])
        assert all(p.result_cf().equals(points[0].result_cf()) for p in points)
        assert [p.check_surplus_roll_fwd() for p in points] == [True, True, True, False]


def test_a_contract_pays_what_its_parts_pay(tmp_path):
    """The page states a contract whose terms have changed as its parts, each a point.

    Here one that has not is cut in two, 0.3 and 0.7 of its sum, its premium and every
    balance, the second part on a tariff of the same loadings and no expenses: what the
    whole pays and is paid is what the two do, on each *Überschussverwendung*, inside the
    § 161 window, once the premiums are over, and paid up.
    """
    table = CASES.committed().loc[[10, 17, 18, 20, 21, 24]]
    amounts = ["sum_assured", *(column for column in STATE if column not in
                                ("prem_freq_load_init", "unisex_share_1st_init"))]
    parts = [table, table.assign(**(0.3 * table[amounts])),
             table.assign(cost_id="shared", **(0.7 * table[amounts]))]
    folder = CASES.inputs(tmp_path, pd.concat(parts).set_axis(
        pd.RangeIndex(1, 1 + 3 * len(table), name="point_id")), {
            "cost_table.csv": lambda costs: pd.concat([costs, costs.assign(
                cost_id="shared", acq_expense=0.0, maint_expense=0.0, claim_expense=0.0)],
                ignore_index=True)})
    with reading(folder, "parts") as model:
        for n in range(1, 1 + len(table)):
            whole, *cut = (point(model, n + i * len(table)).result_cf().drop(
                columns="pols_if") for i in range(3))
            assert frame_mismatches(whole, cut[0] + cut[1], rtol=1e-12, atol=1e-9) == [], n


def test_ten_increases_are_ten_contracts_and_not_one_of_today_s_sum(tmp_path):
    """A *Dynamik* of 5 per cent on the anchor cell, at each of its first ten
    anniversaries, 126 months after its issue.

    Each increase is struck at the age and for the years left on its day, so each is a
    contract of its own.  ``KLV_DE_S`` has the eleven at 27,568.63 € together at the end of
    the policy year under way, and so has this model, each in force for as long as it has
    run.  One point of today's sum, 81,444.73 €, and of today's premium, 3,723.56 €, is
    5,746.26 € above them, and nothing refuses it: its premium could be a contract's.  The
    residual of the equivalence says that it is not one the point's own basis strikes.  The
    expenses are those of eleven policies, or of one where ten take a tariff without any.
    """
    steps = range(1, 11)
    sums = [50_000.0, *(0.05 * 50_000.0 * 1.05 ** (j - 1) for j in steps)]
    ages, terms = [37 + j for j in range(11)], [25 - j for j in range(11)]
    theirs = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    labels = pd.RangeIndex(1, 12, name="point_id")

    def eleven(row, **columns):
        return pd.concat([row] * 11).set_axis(labels).assign(
            sum_assured=sums, issue_age=ages, policy_term=terms, prem_term=terms, **columns)
    folder = temp_inputs(tmp_path / "s", model_path(S),
                         model_points=eleven(theirs.loc[[1]]))
    with reading(folder, "increases") as model:
        parts = [projection(model, label) for label in labels]
        premiums = [p.prem_gross_pp() for p in parts]
        worth = [p.res_guar_pp(10 - j) for j, p in enumerate(parts)]
    assert sum(worth) == pytest.approx(27_568.63, abs=0.005)
    assert sum(sums) == pytest.approx(81_444.73, abs=0.005)
    assert sum(premiums) == pytest.approx(3_723.56, abs=0.005)
    held = eleven(CASES.committed().loc[[1]], prem_gross_pp_init=premiums,
                  prem_freq_load_init=1.0, unisex_share_1st_init=0.5,
                  duration_mth=[126 - 12 * j for j in range(11)])
    one = held.loc[[1]].assign(sum_assured=sum(sums), prem_gross_pp_init=sum(premiums))
    table = pd.concat([held, one, held.assign(cost_id=["std_2026"] + ["shared"] * 10)])
    folder = CASES.inputs(tmp_path / "sec", table.set_axis(
        pd.RangeIndex(1, 24, name="point_id")), {
            "cost_table.csv": lambda costs: pd.concat([costs, costs.assign(
                cost_id="shared", acq_expense=0.0, maint_expense=0.0, claim_expense=0.0)],
                ignore_index=True)})
    with reading(folder, "increases") as model:
        points = [point(model, label) for label in range(1, 24)]
        assert [p.res_guar_close_pp(5) for p in points[:11]] == pytest.approx(worth,
                                                                              rel=1e-10)
        assert points[11].res_guar_close_pp(5) == pytest.approx(33_314.89, abs=0.005)
        assert points[11].proj_len() == 174
        assert max(abs(p.check_equivalence_resid(0)) for p in points[:11]) < 1e-9
        assert points[11].check_equivalence_resid(0) == pytest.approx(9_369.79, abs=0.005)
        assert sum(p.expenses_pp(0) for p in points[:11]) == pytest.approx(
            11 * points[0].expenses_pp(0), rel=1e-12)
        assert sum(p.expenses_pp(0) for p in points[12:]) == points[0].expenses_pp(0) > 3.0


def test_a_premium_that_runs_is_held_to_the_net_premium_of_its_basis(tmp_path):
    """It lies from that premium, less a cent, since one without loadings may be rounded, to
    twice it; and one no bill is to come of may be anything from 0.

    The net premiums are formed here, from the mortality table alone.  Point 18 pays by the
    month, and its surcharge is no part of the comparison.  Point 17's last bill is behind
    it at month 180, the end of its paying term, and point 23's at month 120, where it went
    *beitragsfrei*; a month before, the premium of either still runs.
    """
    table, nets = CASES.committed(), {}
    for label in (15, 17, 18, 23):
        row = table.loc[label]
        back = _first_order(row["unisex_share_1st_init"], int(row["issue_age"]),
                            int(row["policy_term"]), row["rechnungszins"])
        nets[label] = (back(row["sum_assured"], row["sum_assured"])[0]
                       / back(0.0, 0.0, 1.0, int(row["prem_term"]))[0])
    net = nets[15]
    under, over = "below the net premium", "above twice the net premium"
    asked = (
        (15, net - 0.0099, {}, None), (15, net - 0.0101, {}, under),
        (15, 2.0 * net - 0.0001, {}, None), (15, 2.0 * net + 0.0001, {}, over),
        (18, nets[18] - 0.0101, {}, under), (18, 2.0 * nets[18] - 0.0001, {}, None),
        (17, 1.0, {"duration_mth": 179}, under), (17, 1.0, {"duration_mth": 180}, None),
        (17, 1e6, {"duration_mth": 180}, None),
        (23, 1.0, {"duration_mth": 119, "bfz_si_pp_init": 0.0}, under),
        (23, 1.0, {"duration_mth": 120}, None))
    rows = pd.concat([put(label, prem_gross_pp_init=premium, **values)(table).loc[[label]]
                      for label, premium, values, _ in asked])
    rows = rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    folder = CASES.inputs(tmp_path, rows, source=[case[0] for case in asked])
    with reading(folder, "premiums") as model:
        for n, (label, premium, values, bound) in enumerate(asked, start=1):
            want = None if bound is None else (
                f"ValueError: point_id {n}: prem_gross_pp_init {premium} is {bound} of its "
                f"basis, {nets[label]:.2f} a year")
            assert raised(point(model, n).proj_len) == want, (label, premium, values)


def test_a_bound_widened_takes_the_contract_it_kept_out(tmp_path):
    """The three bounds on what is issued are References, and modelx needs no more than one
    to be set: ``KLV_DE_S``, which has none, projects a life of 17, one of 61 and a cover of
    45 years, whose forty-first to forty-fourth lapse at the table's last row, and so does
    this model."""
    theirs = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    for name, bound, values in (
            ("issue_age_min", 17, {"issue_age": 17}),
            ("issue_age_max", 61, {"issue_age": 61}),
            ("policy_term_max", 45, {"policy_term": 45, "prem_term": 45})):
        edit = put(1, **values)
        folder = temp_inputs(tmp_path / f"s_{name}", model_path(S),
                             model_points=edit(theirs))
        ours = CASES.inputs(tmp_path / name, edit(CASES.committed()))
        with (reading(folder, "wide") as s_read,
              reading(ours, "wide", {name: bound}) as model):
            want, have = projection(s_read, 1).result_cf(), point(model, 1).result_cf()
            assert frame_mismatches(want, have, rtol=1e-11, atol=1e-9) == [], name
    assert have.loc[40 * 12:44 * 12 - 1, "claims_lapse"].min() > 0.0


def test_the_equivalence_is_asserted_where_this_model_strikes_the_premium(tmp_path):
    """The premium of a policy in force is given, and rounded to the cent: the check says
    nothing of it, and the residual says how far it lies from the contract's own basis.

    A cent on the year's premium of point 15 is a cent times ``(1 - β) ä - α m`` in present
    value at issue.  The amounts of an extract are cents throughout, and every check of
    every point still closes; on point 17 too, once its last premium is paid made paid-up
    at a sum a cent above the 50,000 € it replaces, as a rounding may leave it.
    """
    table = CASES.committed()
    amounts = [column for column in STATE if column.endswith(("pp_init", "si_init"))]
    cents = table.assign(**{column: table[column].round(2) for column in amounts})
    folder = CASES.inputs(tmp_path, put(17, bfz_year=15, bfz_si_pp_init=50_000.01)(cents))
    with reading(folder, "cents") as model:
        p = point(model, 15)
        rounding = cents.at[15, "prem_gross_pp_init"] - table.at[15, "prem_gross_pp_init"]
        assert 0.0 < abs(rounding) < 0.005
        assert p.check_equivalence_resid(0) == pytest.approx(
            rounding * ((1.0 - 0.03) * p.ann_due_prem_1st() - 0.025 * 25), rel=1e-6)
        for key in point_keys(model):
            p = projection(model, key)
            for name in p.cells:
                if name.startswith("check_") and not name.endswith("_resid"):
                    assert p.cells[name]() is True, (name, p.point_id())
    with reading(model_path(SEC), "own") as model:
        assert abs(point(model, 1).check_equivalence_resid(0)) < 1e-9


def test_today_s_minimum_sum_tests_no_contract_already_paid_up():
    """The *Mindestversicherungsleistung* is asked when the election falls, and once.

    Raised to 30,000 €, it lets points 23 and 24 run on the 21,403.08 € they bought, and
    turns the election point 11 has ahead of it, which would buy the same sum, into a
    surrender at the end of the tenth policy year.  An election that buys the minimum
    exactly succeeds, and one a hair short of it does not.  Lowered to nothing, it lets the
    897.49 € of point 25's election stand, which fails as shipped.
    """
    with reading(model_path(SEC), "shipped") as was:
        bought = point(was, 11).bfz_si_pp()
        assert bought == pytest.approx(21_403.0767, abs=1e-4)
        assert bought == pytest.approx(
            CASES.committed().at[24, "bfz_si_pp_init"], rel=1e-12)
        assert point(was, 25).bfz_fails() and point(was, 25).pols_if(6) == 0.0
        with reading(model_path(SEC), "raised", {"bfz_min_si": 30_000.0}) as model:
            for label in (23, 24):
                p = point(model, label)
                assert p.is_paid_up(p.k_start()) and p.premiums(0) == 0.0
                assert p.result_cf().equals(point(was, label).result_cf())
            p = point(model, 11)
            assert p.bfz_fails() and p.pols_if(119) > 0.0 and p.pols_if(120) == 0.0
            assert p.pols_lapse(119) == pytest.approx(
                p.pols_if(119) - p.pols_death(119), rel=1e-14)
    for least, paid_up in ((bought, True), (math.nextafter(bought, math.inf), False)):
        with reading(model_path(SEC), "bound", {"bfz_min_si": least}) as model:
            p = point(model, 11)
            assert p.is_paid_up(10) is paid_up and p.bfz_fails() is not paid_up
    with reading(model_path(SEC), "none", {"bfz_min_si": 0.0}) as model:
        p = point(model, 25)
        assert p.bfz_si_pp() == pytest.approx(897.49, abs=0.005)
        assert p.is_paid_up(3) and p.pols_if(6) > 0.0 == p.premiums(6)
        assert p.benefit_full_pp(6) == pytest.approx(
            p.bfz_si_pp() + p.av_sur_pp(3) + p.term_bonus_pp(3), rel=1e-14)


def test_the_suicide_window_runs_on_the_policy_clock(sec_model):
    """§ 161 VVG's three years are counted from issue: point 18, 30 months in, serves six
    more, and point 26 is inside it for 36 months from its issue in month 3."""
    for label, inside in ((18, range(6)), (26, range(3, 39)), (15, ())):
        p = point(sec_model, label)
        for t in range(p.t_entry(), min(p.proj_len(), 45)):
            full, value = p.benefit_full_pp(t), p.surr_value_pp(t)
            want = 0.98 * full + 0.02 * value if t in inside else full
            assert p.benefit_death_pp(t) == pytest.approx(want, rel=1e-14), (label, t)


# ---------------------------------------------------------------------------
# Where the twin of S's in-force point parts from S


def test_a_policy_in_force_owes_the_renewal_commission_of_the_year_under_way(spliced,
                                                                             tmp_path):
    """What :attr:`CASES.twin_departs` leaves out, stated whole.

    The *Bestandsprovision* is owed on every instalment from the second policy year on.
    ``KLV_DE_S`` counts that year from the first of its frame, so its point 10, which opens
    in its fifteenth, pays none on that year's premium.  Here the policy clock says it is
    due, 1.5 per cent of 1,531.21 €, 22.97 €, and the net cash flow of month 0 is less by
    it, and the total of the year's row.  The same point paying monthly would pay none in S
    for twelve months, and pays it here in each.
    """
    s, (p, d) = spliced.s_point(10), spliced.row("twin", 10, None)
    due = 0.015 * p.prem_charged_inst_pp(0) * p.pols_if(0)
    assert d == 168 and due == pytest.approx(22.9682, abs=1e-4)
    assert s.commissions(168) == 0.0 and p.commissions(0) == pytest.approx(due, rel=1e-14)
    assert p.net_cf(0) == pytest.approx(s.net_cf(168) - due, rel=1e-13)
    assert p.liability_cf(0) == pytest.approx(s.liability_cf(168) + due, rel=1e-13)
    apart = s.result_cf_annual() - p.result_cf_annual()
    assert apart.index[0] == 15 and apart.iloc[1:].abs().max().max() < 1e-9
    first = apart.iloc[0].abs()
    assert first.drop(["commissions", "net_cf", "liability_cf"]).max() < 1e-9
    assert first[["commissions", "net_cf", "liability_cf"]].tolist() == pytest.approx(
        [due] * 3, rel=1e-9)
    table = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    folder = temp_inputs(tmp_path / "s", model_path(S),
                         model_points=put(10, prem_freq="monthly")(table))
    monthly = put(10, prem_freq="monthly", prem_freq_load_init=1.05)(CASES.committed())
    with (reading(folder, "monthly") as theirs,
          reading(CASES.inputs(tmp_path / "sec", monthly), "monthly") as mine):
        s, p = projection(theirs, 10), point(mine, 10)
        for t in range(24):
            due = 0.015 * p.prem_charged_inst_pp(t) * p.pols_if(t)
            assert due > 0.0 and p.commissions(t) == pytest.approx(due, rel=1e-14), t
            assert s.commissions(168 + t) == pytest.approx(0.0 if t < 12 else due,
                                                           rel=1e-12), t


# ---------------------------------------------------------------------------
# The caps, the floors and the tables' ends


def test_each_cap_and_floor_binds_past_its_bound_and_not_at_it(tmp_path):
    """Mortality is capped at 1; the interest surplus and the premium are floored at 0.

    ``mort_be_factor`` is set to the reciprocal of point 19's rate, where the product rounds
    to 1 or below it, and to twice that, where every policy dies in the month and the checks
    still close.  The declaration is set to the guarantee, a hair above it and below it: at
    the guarantee nothing is credited, and the reserve goes on at the full *Rechnungszins*.
    And a credit of the bill itself leaves no bill, and one above it pays nothing back.
    """
    with reading(model_path(SEC), "rate") as model:
        q = point(model, 19).mort_rate_base(0)
    for factor, dead in ((1.0 / q, False), (2.0 / q, True)):
        with reading(model_path(SEC), "cap", {"mort_be_factor": factor}) as model:
            p = point(model, 19)
            assert p.mort_rate(0) == pytest.approx(1.0) and p.mort_rate(0) <= 1.0
            if dead:
                assert p.mort_rate_mth(0) == 1.0 and p.pols_maturity(0) == 0.0
            assert p.check_pols_roll_fwd() and p.check_decrement_closure()
    for n, (rate, credited) in enumerate(((0.01, False), (0.005, False),
                                          (math.nextafter(0.01, 1.0), True))):
        folder = CASES.inputs(tmp_path / str(n), edits={
            RATES: lambda t: t.assign(decl_rate=rate)})
        with reading(folder, "floor") as model:
            p = point(model, 1)
            assert [p.surplus_credit_pp(k) > 0.0 for k in range(25)] == [credited] * 25
            assert p.check_res_roll_fwd() and p.check_surplus_roll_fwd()
    charge = CASES.committed().at[21, "prem_gross_pp_init"]
    for n, (credit, bill) in enumerate(((charge - 1.0, 1.0), (charge, 0.0),
                                        (charge + 1000.0, 0.0))):
        folder = CASES.inputs(tmp_path / f"credit{n}", put(
            21, surplus_credit_pp_init=credit)(CASES.committed()))
        with reading(folder, "offset") as model:
            p = point(model, 21)
            assert p.prem_paid_pp(9) == pytest.approx(bill, abs=1e-9), credit
            assert p.premiums(0) >= 0.0 and p.check_surplus_roll_fwd()


def test_a_reserve_below_zero_earns_nothing_and_is_worth_nothing(spliced):
    """At 40 per mille over forty premiums the *Zillmerung* outweighs the first year's
    savings: the reserve that year closes at is below 0.  A rate on it would be a charge,
    so the surplus is struck on 0; and the § 169 value, which both of the statute's
    constructions leave below 0 here, is 0 too, in the anniversary month and before it."""
    p, _ = spliced.row("twin", 103, 0)
    assert p.res_pp_at(0, p.AFT_INT) < 0.0 == p.surplus_base_pp(0)
    assert p.surplus_credit_pp(0) == p.term_bonus_pp(1) == 0.0 < p.term_rate(0)
    assert max(p.res_zill_pp(1), p.res_min_pp(1)) < 0.0 == p.res_guar_pp(0)
    assert [p.res_guar_close_pp(t) for t in range(13)] == [0.0] * 13
    assert p.res_guar_close_pp(23) > 0.0 < p.surplus_base_pp(1)
    p, _ = spliced.row("derived", 103, 5)
    assert [p.surr_value_pp(t) for t in range(7)] == [0.0] * 7


def test_a_table_is_held_at_its_ends_where_s_holds_it(tmp_path, s_model):
    """The surrender table is read at its last policy year past its end, a declared path at
    its last year, and the DeckRV ceilings at the file's first and last issue years."""
    table = put(2, issue_year=1950)(put(3, issue_year=2080)(CASES.committed()))
    folder = CASES.inputs(tmp_path, table, {
        "lapse_table.csv": lambda t: t.head(12), RATES: lambda t: t[t["policy_year"] <= 3]})
    with reading(folder, "short") as model:
        p = point(model, 1)
        assert [p.lapse_rate(12 * k) for k in (10, 11, 12, 23)] == [0.02] + [0.06] * 3
        assert p.storno_rate(24) == p.storno_rate(11) == 0.05
        assert p.decl_rate(24) == p.decl_rate(2) == 0.027
        assert (point(model, 2).hrz_max(), point(model, 2).zillmer_max()) == (0.035, 0.04)
        ends = pd.read_csv(CASES.folder / "deckrv_table.csv").iloc[-1]
        assert point(model, 3).hrz_max() == ends["hoechstrechnungszins"]
        assert point(model, 3).zillmer_max() == ends["hoechstzillmersatz"]


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="hoechstzillmersatz"), "has no hoechstzillmersatz column"),
    (lambda t: t.iloc[:0], "has no rows"),
    (_cell("hoechstrechnungszins", 3.5),
     ": hoechstrechnungszins must be a number from 0 to 1; it is not on line [2]"),
    (lambda t: t.drop(index=20),
     ": the issue years must be whole numbers that run without a gap or a repeat"),
], ids=("a column missing", "no rows", "a ceiling in per cent", "a year missing"))
def test_the_ceilings_are_refused_by_the_checks_that_read_them(tmp_path, edit, message):
    """No cash flow reads a DeckRV ceiling, so a ``deckrv_table.csv`` the model cannot read
    stops the two checks on it and no projection."""
    folder = CASES.inputs(tmp_path, edits={"deckrv_table.csv": edit})
    want = f"ValueError: deckrv_table.csv{message if message[0] == ':' else ' ' + message}"
    with reading(folder, "ceilings") as model:
        p = point(model, 1)
        assert raised(p.result_cf) is None
        assert raised(p.check_rechnungszins_cap) == raised(p.check_zillmer_cap) == want


def test_a_guarantee_or_a_zillmersatz_above_its_ceiling_is_reported(tmp_path):
    """A contract of 2026 that guarantees 4 per cent, and one zillmered at 40 per mille, run
    and fail their check, as in ``KLV_DE_S``; the same two contracts of 1995 pass."""
    table = put(2, rechnungszins=0.04)(put(3, cost_id="std_40")(CASES.committed()))
    for year, within in ((2026, False), (1995, True)):
        folder = CASES.inputs(tmp_path / str(year), table.assign(issue_year=year),
                              {"cost_table.csv": _level_costs})
        with reading(folder, "caps") as model:
            assert point(model, 2).check_rechnungszins_cap() is within
            assert point(model, 3).check_zillmer_cap() is within
            assert point(model, 1).check_zillmer_cap()


#: A fault of the kind each check is for: the point it shows on, the cell, what is taken out
#: of its formula and what is put in.  It is of a euro or so on a contract, or of a contract
#: or so in the count of a million.
FAULTS = (
    ("check_net_cf", 10, "net_cf", "(premiums(t)", "(pols_if(t) + premiums(t)"),
    ("check_pols_roll_fwd", 10, "pols_lapse", "return pols_if_at(t, AFT_MORT)",
     "return pols_if(t)"),
    ("check_decrement_closure", 10, "pols_maturity", "return pols_if_at(t, AFT_MORT)",
     "return pols_if(t)"),
    ("check_res_roll_fwd", 10, "prem_zill_pp", "return ", "return 1.0 + "),
    ("check_surplus_roll_fwd", 15, "av_sur_pp", "return av_sur_pp_at(",
     "return -1.0 + av_sur_pp_at("),
    ("check_surplus_roll_fwd", 20, "bonus_si_pp", "return bonus_si_pp(k - 1)",
     "return -1.0 + bonus_si_pp(k - 1)"),
    ("check_surplus_roll_fwd", 21, "prem_offset_pp", "return min(", "return 1.0 + min("),
    ("check_surr_floor", 10, "res_guar_pp", "return max(max(", "return -1.0 + max(max("),
    ("check_surr_nonneg", 1, "surr_value_pp", "return (", "return -1.0 + ("),
    ("check_equivalence", 1, "prem_gross_pp", "return (", "return 0.01 + ("),
    ("check_rechnungszins_cap", 1, "rechnungszins", "return ", "return 0.00005 + "),
    ("check_zillmer_cap", 1, "alpha_rate", "return ", "return 0.00001 + "))


@pytest.mark.parametrize("count", (1.0, 1e6, 1e9))
def test_each_check_is_false_on_the_fault_it_is_for_whatever_the_count(tmp_path, count):
    """A residual of a contract is held to its sum insured, whatever the point stands for,
    and one of the whole point to a tolerance that grows with it.

    On a sum of 50,000 € the first is five millionths of a euro.  Multiplied by a million
    contracts it would be 5 €, and would pass every fault here that is one of a contract.
    The cash flow of a thousand million rounds by more than those millionths, and fails a
    tolerance that does not grow.
    """
    folder = CASES.inputs(tmp_path, CASES.committed().assign(policy_count=count))
    with reading(folder, "faults") as model:
        space = model.Projection
        checks = {name for name in space.cells
                  if name.startswith("check_") and not name.endswith("_resid")}
        assert checks == {fault[0] for fault in FAULTS}
        for name, label, cell, was, now in FAULTS:
            assert point(model, label).cells[name]() is True, (name, label)
            shipped = space.cells[cell].formula.source
            assert shipped.count(was) == 1, (name, cell)
            space.cells[cell].formula = shipped.replace(was, now)
            assert point(model, label).cells[name]() is False, (name, label)
            space.cells[cell].formula = shipped


# ---------------------------------------------------------------------------
# What S publishes beside the cash flows, and five things it does


def test_the_account_of_the_whole_point_is_weighted_at_the_anniversary(s_model, sec_model,
                                                                       spliced):
    """``av_sur`` and ``av_sur_at``, which no report reads: on new business S's, and on a
    policy in force S's from its next anniversary on, the year under way weighted by the
    policies in force at the valuation date and a year behind it by none."""
    s, p = projection(s_model, 1), point(sec_model, 1)
    for k in range(25):
        assert close(s.av_sur(k), p.av_sur(k), 1e-12), k
        for text in ("BEF_INT", "AFT_INT", "AFT_CREDIT"):
            assert close(s.av_sur_at(k, text), p.av_sur_at(k, p.refs[text]), 1e-12), k
    s, (p, d) = spliced.s_point(1), spliced.row("derived", 1, 126)
    assert d == 126 and p.av_sur(9) == p.pols_if_y(9) == 0.0
    assert p.av_sur(10) == p.av_sur_pp_init() * p.policy_count() > 0.0
    for k in range(11, 25):
        assert close(s.av_sur(k), p.av_sur(k), 1e-12), k


def test_a_credit_that_finds_no_bill_is_paid_nowhere(tmp_path):
    """Under *Beitragsverrechnung* both models drop it: the credit of the last policy year,
    1.7 per cent of the 50,000 € its reserve has reached, and on a paying term of 15 years
    every one from the fifteenth on.  The *Ablauf* pays the sum insured and the terminal
    bonus, and the surplus ledger closes on what was offset."""
    edit = put(9, prem_term=15)
    theirs = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    folder = temp_inputs(tmp_path / "s", model_path(S), model_points=edit(theirs))
    with (reading(folder, "bills") as s_read,
          reading(CASES.inputs(tmp_path / "sec", edit(CASES.committed())), "bills") as c):
        for p in (projection(s_read, 9), point(c, 9)):
            credits = [p.surplus_credit_pp(k) for k in range(25)]
            offsets = [p.prem_offset_pp(k) for k in range(25)]
            assert credits[24] == pytest.approx(0.017 * 50_000.0, rel=1e-12)
            assert offsets[1:15] == credits[:14] and not any(offsets[15:])
            assert sum(credits) == pytest.approx(14_009.81, abs=0.005)
            assert sum(credits[14:]) == pytest.approx(8_907.87, abs=0.005)
            assert p.benefit_maturity_pp(299) == pytest.approx(
                50_000.0 + p.term_bonus_pp(25), rel=1e-14)
            assert p.check_surplus_roll_fwd()


def test_a_surrender_pays_no_bonus_sum_and_is_held_to_no_death_benefit(
        s_model, sec_model, tmp_path):
    """Two things § 169 VVG says that neither model does: Abs. 7 adds the surplus already
    allocated to the *Rückkaufswert*, and Abs. 2 holds the whole to what a claim that day
    would pay.  Point 8's *Bonussumme* is surrendered for nothing, and point 14, whose death
    benefit is 0.6 of its sum, for more than a death pays.  Point 20, point 8 in force, is
    paid the same with a *Bonussumme* and without one."""
    def worth(p, t):
        return p.bonus_si_close_pp(t) * p.pu_single_prem(p.duration(t) + p.is_anniv(t))
    for p in (projection(s_model, 8), point(sec_model, 8)):
        assert worth(p, 239) == pytest.approx(6_860.32, abs=0.005)
        assert p.surr_value_pp(239) == pytest.approx(37_870.06, abs=0.005)
        assert p.surr_value_pp(239) == p.res_guar_close_pp(239) * (1.0 - p.storno_rate(19))
        assert p.result_cf()["claims_lapse"].sum() == pytest.approx(7_967.46, abs=0.005)
        assert sum(p.pols_lapse(t) * worth(p, t) for t in range(300)) == pytest.approx(
            1_046.39, abs=0.005)
    folder = CASES.inputs(tmp_path, put(20, bonus_si_init=0.0)(CASES.committed()))
    with reading(folder, "none") as none:
        has, has_none = point(sec_model, 20), point(none, 20)
        assert worth(has, 0) == pytest.approx(747.07, abs=0.005) and worth(has_none, 0) == 0
        assert has.surr_value_pp(0) == has_none.surr_value_pp(0) == pytest.approx(
            11_825.72, abs=0.005)
    for p in (projection(s_model, 14), point(sec_model, 14)):
        assert p.benefit_death_pp(107) == 18_000.0
        assert p.surr_value_pp(107) == pytest.approx(20_279.67, abs=0.005)


@pytest.mark.parametrize("name", ("beta_shock", "lapse_gap_a", "ref_rate"))
def test_the_parameters_of_the_dynamic_lapses_move_nothing_in_either_model(name):
    """``KLV_DE_S`` ships the parameters of a premium-shock and of a rate-gap lapse, and no
    cell of either model reads them: point 9, whose bills move with the declaration, lapses
    at the table's rates whatever they are."""
    for model_name in (S, SEC):
        with (reading(model_path(model_name), "was") as was,
              reading(model_path(model_name), "now", {name: 0.9}) as now):
            frames = [(projection(model, 9) if model_name == S
                       else point(model, 9)).result_cf() for model in (was, now)]
            assert frames[0].equals(frames[1]), model_name


def test_an_election_that_fails_at_the_ablauf_counts_the_cohort_out_twice(tmp_path):
    """``KLV_DE_S`` surrenders a failed election's cohort at the end of the election year,
    and pays the *Ablauf* to the survivors of the last month's deaths.  Where the two fall
    in one month, ``bfz_year`` equal to ``policy_term``, it pays both, and its count does
    not close.  This model computes the same, and says so: two of its checks are False."""
    edit = put(1, sum_assured=2000.0, bfz_year=25)
    theirs = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    folder = temp_inputs(tmp_path / "s", model_path(S), model_points=edit(theirs))
    with (reading(folder, "ablauf") as s_read,
          reading(CASES.inputs(tmp_path / "sec", edit(CASES.committed())), "ablauf") as c):
        s, p = projection(s_read, 1), point(c, 1)
        assert p.pols_lapse(299) == p.pols_maturity(299) > 0.44
        assert p.claims(299, p.LAPSE) == pytest.approx(1085.17, abs=0.005)
        assert p.claims(299, p.MATURITY) == pytest.approx(1150.04, abs=0.005)
        assert frame_mismatches(s.result_cf(), p.result_cf(), atol=0.0) == []
        assert not s.check_decrement_closure()
        assert not p.check_decrement_closure() and not p.check_pols_roll_fwd()


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_klv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months and last policy years
    read each cache at its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_klv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap, floor and table's end met: death certain from 57 on, a credit
    above the bill, a declaration below the guarantee, a first reserve below 0, a minimum
    sum that fails one election and finds another behind it, tables that end after twelve
    years and after three, an issue year before the first ceiling, the floor of contracts
    older than 2008, and each share paid whole."""
    build = sec_build(SEC)
    table = CASES.committed()
    for label, values in ((2, {"issue_year": 1950}),
                          (3, {"issue_year": 2008, "rechnungszins": 0.0225,
                               "cost_id": "std_40", "policy_term": 40, "prem_term": 40}),
                          (21, {"surplus_credit_pp_init": 5000.0})):
        table = put(label, **values)(table)
    folder = compiled_case(
        build, tmp_path / "caps", model_points=table.loc[[1, 2, 3, 8, 11, 15, 21, 24, 25]],
        edits={"cost_table.csv": _level_costs, "lapse_table.csv": lambda t: t.head(12),
               RATES: lambda t: _uneven(t)[lambda rates: rates["policy_year"] <= 3]})
    refs = {"mort_be_factor": 150.0, "suicide_share": 1.0, "bfz_min_si": 21_500.0,
            "term_surr_share": 1.0, "bwr_rate": 1.0}
    with reading(folder, "caps", refs) as model:
        assert point(model, 1).mort_rate(299) == 1.0
        assert point(model, 21).prem_paid_pp(9) == 0.0
        assert point(model, 3).zins_ueberschuss_rate(0) == 0.0
        assert point(model, 3).surplus_base_pp(0) == point(model, 3).res_guar_pp(0) == 0.0
        assert point(model, 2).res_min_pp(1) == 0.5 * point(model, 2).res_net_pp(1) > 0.0
        assert point(model, 11).bfz_fails() and point(model, 24).is_paid_up(10)
    lines = compiled_mismatches(build, folder, refs=refs, also=_klv_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: KLV_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (33365.25809820776, 2004.0420347833337, (
                2004.0420347833337, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2446.0915080317195, 17.812156380831226, (
                3.6765168097344647, 4.790487489360832, 6.842336697974602,
                10.642035422240415, 17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (9112.987089170594, 77.79307346914575, (
                0.0, 24.38137483860898, 31.34382289669134, 43.86461414402539, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1722.94451269095, 1252.5262717395835, (
                1252.5262717395835, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-9981.786533012348, 28824.180359921447, (
                443.5684426697853, -32.68277450950463, -41.26869906084117,
                -57.36845827822347, -28824.180359921447)),
            "liability_cf": (9981.786533012348, 28824.180359921447, (
                -443.5684426697853, 32.68277450950463, 41.26869906084117, 57.36845827822347,
                28824.180359921447)),
        },
    },
    2: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (43273.05125431744, 43273.05125431744, (
                43273.05125431744, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2894.4827856164143, 22.037149260545345, (
                3.6765168097344647, 5.237174287989665, 7.992798483217389, 12.95208012129453,
                22.037149260545345)),
            "claims_maturity": (35570.53738559065, 35570.53738559065, (
                0.0, 0.0, 0.0, 0.0, 35570.53738559065)),
            "claims_lapse": (22825.768524589377, 174.96232538870473, (
                0.0, 98.29315076484176, 68.3028119004823, 68.51273249253805, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1081.826281357936, 1081.826281357936, (
                1081.826281357936, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-20413.680716022245, 41883.277652585544, (
                41883.277652585544, -107.04123723436624, -79.37814984987492,
                -84.32662132579024, -35648.03821025028)),
            "liability_cf": (20413.680716022245, 41883.277652585544, (
                -41883.277652585544, 107.04123723436624, 79.37814984987492,
                84.32662132579024, 35648.03821025028)),
        },
    },
    3: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (36089.52114532264, 3129.7392604067895, (
                3129.7392604067895, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2229.0433642317957, 14.43038011309878, (
                3.6765168097344647, 4.741913523842114, 6.543696708297865, 9.576664604782508,
                14.378971769419605)),
            "claims_maturity": (23209.342862064703, 23209.342862064703, (
                0.0, 0.0, 0.0, 0.0, 23209.342862064703)),
            "claims_lapse": (11668.225940982871, 112.51843865044671, (
                0.0, 36.893733485509884, 45.33511605079612, 51.367637734400894, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1668.048950926284, 1173.6522226525462, (
                1173.6522226525462, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3999.2569660683293, 23279.1855092332, (
                1648.1397173802784, -45.14655919088682, -54.961352225269216,
                -63.806111051141066, -23279.1855092332)),
            "liability_cf": (3999.2569660683293, 23279.1855092332, (
                -1648.1397173802784, 45.14655919088682, 54.961352225269216,
                63.806111051141066, 23279.1855092332)),
        },
    },
    4: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (34490.50108720261, 175.3536780435417, (
                175.3536780435417, 135.48519191262065, 109.80212824174221,
                91.81872551554784, 77.33949772834806)),
            "claims_death": (2446.0915080317195, 17.812156380831226, (
                3.6765168097344647, 4.790487489360832, 6.842336697974602,
                10.642035422240415, 17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (9112.987089170594, 77.79307346914575, (
                0.0, 24.38137483860898, 31.34382289669134, 43.86461414402539, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1739.0627617780508, 1252.5262717395835, (
                1252.5262717395835, 2.0322778786893094, 1.647031923626133,
                1.3772808827332175, 1.160092465925221)),
            "net_cf": (-8872.661793104598, 28748.000954659026, (
                -1385.1199140700066, 100.77013952442671, 66.88639725727491,
                33.07298635459116, -28748.000954659026)),
            "liability_cf": (8872.661793104598, 28748.000954659026, (
                1385.1199140700066, -100.77013952442671, -66.88639725727491,
                -33.07298635459116, 28748.000954659026)),
        },
    },
    5: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (32848.0962735263, 167.00350289861115, (
                167.00350289861115, 129.03351610725775, 104.57345546832592,
                87.44640525290271, 73.65666450318864)),
            "claims_death": (2446.0915080317195, 17.812156380831226, (
                3.6765168097344647, 4.790487489360832, 6.842336697974602,
                10.642035422240415, 17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (9112.987089170594, 77.79307346914575, (
                0.0, 24.38137483860898, 31.34382289669134, 43.86461414402539, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1715.8943574905043, 1252.5262717395835, (
                1252.5262717395835, 1.9355027416088664, 1.5686018320248887,
                1.3116960787935406, 1.1048499675478296)),
            "net_cf": (-10491.898202493361, 28751.628545385807, (
                -1393.4700892149372, 94.41523885614426, 61.73615457545986, 28.7662508958857,
                -28751.628545385807)),
            "liability_cf": (10491.898202493361, 28751.628545385807, (
                1393.4700892149372, -94.41523885614426, -61.73615457545986,
                -28.7662508958857, 28751.628545385807)),
        },
    },
    6: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (33744.08357116091, 1022.0614377395002, (
                1022.0614377395002, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2446.0915080317195, 17.812156380831226, (
                3.6765168097344647, 4.790487489360832, 6.842336697974602,
                10.642035422240415, 17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (9112.987089170594, 77.79307346914575, (
                0.0, 24.38137483860898, 31.34382289669134, 43.86461414402539, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1728.4205955227105, 1252.5262717395835, (
                1252.5262717395835, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-9608.43714289096, 28824.180359921447, (
                -538.4121543740481, -32.68277450950463, -41.26869906084117,
                -57.36845827822347, -28824.180359921447)),
            "liability_cf": (9608.43714289096, 28824.180359921447, (
                538.4121543740481, 32.68277450950463, 41.26869906084117, 57.36845827822347,
                28824.180359921447)),
        },
    },
    7: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (197.70661343046862, 1.0, (
                1.0, 0.7739878486734888, 0.6291335069407183, 0.5288162120544806,
                0.44951654603253166)),
            "premiums": (34103.150774831454, 516.0408239567084, (
                516.0408239567084, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1849.8862089176273, 13.618164537054154, (
                2.745729606293379, 3.5918611150394657, 5.152538592560821, 8.060898375097462,
                13.618164537054154)),
            "claims_maturity": (29307.44434157245, 29307.44434157245, (
                0.0, 0.0, 0.0, 0.0, 29307.44434157245)),
            "claims_lapse": (9185.268049878263, 78.14040825961713, (
                0.0, 24.424672408477253, 31.493529906906065, 44.3038273067694, 0.0)),
            "expenses": (1319.29324331835, 304.2685338080687, (
                304.2685338080687, 3.514189336050666, 3.0932108644995924,
                2.8845877540140408, 56.528551865153155)),
            "commissions": (1733.7054097219134, 1252.5262717395835, (
                1252.5262717395835, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-9292.446478577152, 29377.591057974656, (
                -1043.499711197237, -31.530722859567387, -39.739279363966475,
                -55.2493134358809, -29377.591057974656)),
            "liability_cf": (9292.446478577152, 29377.591057974656, (
                1043.499711197237, 31.530722859567387, 39.739279363966475, 55.2493134358809,
                29377.591057974656)),
        },
    },
    8: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (33365.25809820776, 2004.0420347833337, (
                2004.0420347833337, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2433.705515977075, 17.357425106548593, (
                3.6765168097344647, 4.799479162750111, 6.863852918910734,
                10.610580921289165, 17.357425106548593)),
            "claims_maturity": (28016.915045153968, 28016.915045153968, (
                0.0, 0.0, 0.0, 0.0, 28016.915045153968)),
            "claims_lapse": (7967.463231014837, 69.72917275297155, (
                0.0, 23.112121183455603, 28.094774303637436, 37.21190558843116, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1722.94451269095, 1252.5262717395835, (
                1252.5262717395835, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-8089.887199814377, 28089.736145659594, (
                443.5684426697853, -31.422512527740533, -38.04116668872341,
                -50.684295221677985, -28089.736145659594)),
            "liability_cf": (8089.887199814377, 28089.736145659594, (
                -443.5684426697853, 31.422512527740533, 38.04116668872341,
                50.684295221677985, 28089.736145659594)),
        },
    },
    9: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (28016.10373850534, 2004.0420347833337, (
                2004.0420347833337, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2220.242134787049, 14.359944615832998, (
                3.6765168097344647, 4.738101420884497, 6.524375683019708, 9.521105152114862,
                14.317061301038985)),
            "claims_maturity": (23109.412122201044, 23109.412122201044, (
                0.0, 0.0, 0.0, 0.0, 23109.412122201044)),
            "claims_lapse": (7967.463231014837, 69.72917275297155, (
                0.0, 23.112121183455603, 28.094774303637436, 37.21190558843116, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1722.94451269095, 1252.5262717395835, (
                1252.5262717395835, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-8318.075255373846, 23179.192858901162, (
                443.5684426697853, -31.36113478587492, -37.701689452832376,
                -49.594819452503685, -23179.192858901162)),
            "liability_cf": (8318.075255373846, 23179.192858901162, (
                -443.5684426697853, 31.36113478587492, 37.701689452832376,
                49.594819452503685, 23179.192858901162)),
        },
    },
    10: {"rows": 192, "months": (0, 47, 95, 143, 191),
        "result_cf": {
            "pols_if": (150.9306720972503, 1.0, (
                1.0, 0.8898729348679004, 0.7836883986959772, 0.6821326833996094,
                0.5973018051854293)),
            "premiums": (19543.75479558333, 1531.2123246457934, (
                1531.2123246457934, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (6208.775624155542, 53.27498540358149, (
                18.139113405425178, 22.026758084183893, 29.38534761145834,
                39.22034585763729, 53.27498540358149)),
            "claims_maturity": (40415.122754021235, 40415.122754021235, (
                0.0, 0.0, 0.0, 0.0, 40415.122754021235)),
            "claims_lapse": (12039.865764096234, 78.37523191031238, (
                53.26117648091622, 63.417774340416095, 70.58480903422516, 75.82443982307586,
                0.0)),
            "expenses": (761.1196709591842, 74.60334496579496, (
                4.041698795393476, 3.7910253726832823, 3.5860382067964673,
                3.3587729359344194, 74.60334496579496)),
            "commissions": (293.15632193374995, 22.9681848696869, (
                22.9681848696869, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-40174.28533958262, 40543.001084390606, (
                1432.8021510943715, -89.23555779728326, -103.55619485247998,
                -118.40355861664757, -40543.001084390606)),
            "liability_cf": (40174.28533958262, 40543.001084390606, (
                -1432.8021510943715, 89.23555779728326, 103.55619485247998,
                118.40355861664757, 40543.001084390606)),
        },
    },
    11: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (16666.47443192186, 2004.0420347833337, (
                2004.0420347833337, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1445.283070217542, 8.63494536930965, (
                3.6765168097344647, 4.790487489360832, 3.141411469527165, 5.082451713423773,
                8.63494536930965)),
            "claims_maturity": (13937.812166634154, 13937.812166634154, (
                0.0, 0.0, 0.0, 0.0, 13937.812166634154)),
            "claims_lapse": (6757.2138570351235, 68.72588251004872, (
                0.0, 24.38137483860898, 26.83097914778507, 26.966516005750876, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1472.4627576966616, 1252.5262717395835, (
                1252.5262717395835, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-8260.414412846929, 14001.910787402541, (
                443.5684426697853, -32.68277450950463, -33.05493008348747,
                -34.91077643113231, -14001.910787402541)),
            "liability_cf": (8260.414412846929, 14001.910787402541, (
                -443.5684426697853, 32.68277450950463, 33.05493008348747, 34.91077643113231,
                14001.910787402541)),
        },
    },
    12: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (33.600928792294184, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (877.6766645928712, 308.2199975337363, (
                308.2199975337363, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (31.34094194305086, 0.9179725087052027, (
                0.853544636397281, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (642.8161408009382, 634.7179014775252, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (548.2216795352995, 304.2791832328263, (
                304.2791832328263, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (162.6518487727552, 154.10999876686816, (
                154.10999876686816, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-507.3539464591727, 746.8251826221822, (
                -151.0227291023554, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (507.3539464591727, 746.8251826221822, (
                151.0227291023554, -0.0, -0.0, -0.0, -0.0)),
        },
    },
    13: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                1.0, 0.7726395786176701, 0.626175221796474, 0.5236201860148524,
                0.4410486200873646)),
            "premiums": (33365.25809820776, 2004.0420347833337, (
                2004.0420347833337, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2459.9412938645905, 17.942758032413945, (
                3.6765168097344647, 4.8042953312441234, 6.877899410981039,
                10.713442797711968, 17.942758032413945)),
            "claims_maturity": (28961.710874975168, 28961.710874975168, (
                0.0, 0.0, 0.0, 0.0, 28961.710874975168)),
            "claims_lapse": (9281.999904805663, 78.54513668553342, (
                0.0, 24.65577588880959, 31.646838772146115, 44.2243107059457, 0.0)),
            "expenses": (1314.1169931853055, 304.2708035642303, (
                304.2708035642303, 3.510912181534819, 3.082539466175235, 2.8618087119576625,
                55.463675399077516)),
            "commissions": (1722.94451269095, 1252.5262717395835, (
                1252.5262717395835, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-10375.455481313918, 29035.11730840666, (
                443.5684426697853, -32.97098340158853, -41.60727764930239,
                -57.79956221561533, -29035.11730840666)),
            "liability_cf": (10375.455481313918, 29035.11730840666, (
                -443.5684426697853, 32.97098340158853, 41.60727764930239, 57.79956221561533,
                29035.11730840666)),
        },
    },
    14: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (111.39143022118884, 1.0, (
                1.0, 0.8616790287684746, 0.7602005037968336, 0.67618317055316,
                0.6276937411189827)),
            "premiums": (24690.98510139187, 2611.452693774169, (
                2611.452693774169, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1191.4151308842722, 11.316645422551776, (
                6.261974269716912, 6.531974584345536, 7.716829445937607, 9.08950128985173,
                11.193923509570308)),
            "claims_maturity": (18812.155694386864, 18812.155694386864, (
                0.0, 0.0, 0.0, 0.0, 18812.155694386864)),
            "claims_lapse": (2533.0999244909253, 36.947008831624714, (
                0.0, 15.432820124914834, 29.815551966970094, 23.04960961502759, 0.0)),
            "expenses": (877.7388661342413, 304.3042550216969, (
                304.3042550216969, 3.6992085570298796, 3.4384531026440937,
                3.121663713145364, 78.18745739940147)),
            "commissions": (1114.628794246516, 783.4358081322507, (
                783.4358081322507, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (161.94669124904613, 18901.537075295837, (
                1517.4506563505042, -25.66400326629025, -40.9708345155518,
                -35.26077461802469, -18901.537075295837)),
            "liability_cf": (-161.94669124904613, 18901.537075295837, (
                -1517.4506563505042, 25.66400326629025, 40.9708345155518, 35.26077461802469,
                18901.537075295837)),
        },
    },
    15: {"rows": 174, "months": (0, 43, 86, 129, 173),
        "result_cf": {
            "pols_if": (94.48303941523267, 0.6829957446517315, (
                0.6829957446517315, 0.5976692260268814, 0.5392723097833665,
                0.4843187011895274, 0.4410486200873646)),
            "premiums": (15314.700928831633, 1353.591432541797, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1872.0201114724227, 17.812156380831226, (
                6.138810336963148, 7.987404490208389, 9.85021778440563, 13.659545890431952,
                17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (7182.128941556633, 77.79307346914574, (
                22.103518109697326, 35.91954047979377, 42.04433122201423, 49.51455631282816,
                0.0)),
            "expenses": (479.0370621036296, 55.049013495372506, (
                2.713238794318438, 2.533291187584264, 2.448562241062896, 2.320546682825875,
                55.049013495372506)),
            "commissions": (229.7205139324745, 20.303871488126955, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-23199.11022837506, 28823.76569801774, (
                -30.95556724097891, -46.44023615758642, -54.34311124748275,
                -65.49464888608598, -28823.76569801774)),
            "liability_cf": (23199.11022837506, 28823.76569801774, (
                30.95556724097891, 46.44023615758642, 54.34311124748275, 65.49464888608598,
                28823.76569801774)),
        },
    },
    16: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (143.09869070750358, 0.8067162925573184, (
                0.8067162925573184, 0.6919188229694926, 0.5837496315088345,
                0.5044240564759728, 0.4410486200873646)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2651.3246276443347, 22.037149260545345, (
                4.938530983236205, 6.52878307916882, 9.448641881146212, 14.252105854611589,
                22.037149260545345)),
            "claims_maturity": (35570.53738559065, 35570.53738559065, (
                0.0, 0.0, 0.0, 0.0, 35570.53738559065)),
            "claims_lapse": (17435.060050722575, 174.96232538870473, (
                99.8214523619909, 55.7918324537856, 69.08408520864327, 69.64188797551591,
                0.0)),
            "expenses": (724.3515521647865, 55.24710365547789, (
                3.3230249545949855, 2.9394098701611093, 2.7352045044534714,
                2.5793466049652283, 55.24710365547789)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-56381.27361612236, 35647.82163850668, (
                -108.08300829982208, -65.26002540311553, -81.26793159424297,
                -86.47334043509272, -35647.82163850668)),
            "liability_cf": (56381.27361612236, 35647.82163850668, (
                108.08300829982208, 65.26002540311553, 81.26793159424297, 86.47334043509272,
                35647.82163850668)),
        },
    },
    17: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (60.6309091042677, 0.5823756281808923, (
                0.5823756281808923, 0.5432241336469694, 0.5044240564759728,
                0.46704291330971376, 0.4410486200873646)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1299.2095999981034, 14.43038011309878, (
                8.031312423075084, 9.038894201802343, 10.175174383599144,
                12.514707810040703, 14.378971769419605)),
            "claims_maturity": (23209.342862064703, 23209.342862064703, (
                0.0, 0.0, 0.0, 0.0, 23209.342862064703)),
            "claims_lapse": (5486.104382792371, 55.17066331170075, (
                55.17066331170075, 52.67341412460168, 50.65611941840173, 48.014836970795656,
                0.0)),
            "expenses": (315.5058404871515, 54.86782775581859, (
                2.350027612196016, 2.2695436019543425, 2.1825886163881956, 2.13122450072174,
                54.86782775581859)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-30310.16268534233, 23278.58966158994, (
                -65.55200334697186, -63.98185192835836, -63.013882418389066,
                -62.6607692815581, -23278.58966158994)),
            "liability_cf": (30310.16268534233, 23278.58966158994, (
                65.55200334697186, 63.98185192835836, 63.013882418389066, 62.6607692815581,
                23278.58966158994)),
        },
    },
    18: {"rows": 270, "months": (0, 67, 134, 201, 269),
        "result_cf": {
            "pols_if": (168.48822548450087, 0.8844387551608467, (
                0.8844387551608467, 0.7204279362332526, 0.6047017076741521,
                0.5146102880622839, 0.4410486200873646)),
            "premiums": (29545.030045736836, 155.08958872170598, (
                155.08958872170598, 126.32968838381903, 106.03666855987318,
                90.23880677076802, 77.3394977283481)),
            "claims_death": (2335.593859245401, 17.812156380831226, (
                3.8183995729810687, 5.360013750113072, 7.3021904227951575,
                11.651960331928775, 17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (9028.041813269636, 77.79307346914574, (
                6.791234104147627, 17.69195605221115, 33.263760340851775, 46.18489111071533,
                0.0)),
            "expenses": (858.8380084096268, 55.37472200605595, (
                3.6405805363791677, 3.1116130929598818, 2.9285574756377564,
                2.7214188286665393, 55.37472200605595)),
            "commissions": (443.17545068605256, 2.3263438308255897, (
                2.3263438308255897, 1.8949453257572855, 1.5905500283980978,
                1.3535821015615204, 1.1600924659252216)),
            "net_cf": (-11871.52361401542, 28747.912001266006, (
                138.51303067737254, 98.27116016277763, 60.95161029219038,
                28.326954397895857, -28747.912001266006)),
            "liability_cf": (11871.52361401542, 28747.912001266006, (
                -138.51303067737254, -98.27116016277763, -60.95161029219038,
                -28.326954397895857, 28747.912001266006)),
        },
    },
    19: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.44951654603253166, 0.44951654603253166, (
                0.44951654603253166,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_death": (13.618164537054152, 13.618164537054152, (
                13.618164537054152,)),
            "claims_maturity": (29307.444341572445, 29307.444341572445, (
                29307.444341572445,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "expenses": (55.62767257152579, 55.62767257152579, (
                55.62767257152579,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-29376.690178681023, 29376.690178681023, (
                -29376.690178681023,)),
            "liability_cf": (29376.690178681023, 29376.690178681023, (
                29376.690178681023,)),
        },
    },
    20: {"rows": 210, "months": (0, 52, 104, 156, 209),
        "result_cf": {
            "pols_if": (119.94775261810489, 0.7353061935636312, (
                0.7353061935636312, 0.640276743977242, 0.5632627703020731,
                0.49556469577488066, 0.4410486200873646)),
            "premiums": (19560.209363208436, 1446.4105446821177, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2058.5030060634026, 17.357425106548593, (
                5.001387793749608, 6.361253690377537, 9.260699073861907, 12.421556805415232,
                17.357425106548593)),
            "claims_maturity": (28016.915045153968, 28016.915045153968, (
                0.0, 0.0, 0.0, 0.0, 28016.915045153968)),
            "claims_lapse": (6838.784145019101, 69.72917275297155, (
                25.77468904178576, 63.96942229700798, 35.23403964912831, 39.536458263831534,
                0.0)),
            "expenses": (604.3398632139317, 55.16574127840744, (
                3.0306974314349397, 2.988214366329302, 2.5986633598584588,
                2.4940958689055606, 55.16574127840744)),
            "commissions": (293.40314044812646, 21.69615817023176, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-18251.735836690095, 28089.438211538923, (
                -33.80677426697031, -73.31889035371482, -47.09340208284868,
                -54.45211093815233, -28089.438211538923)),
            "liability_cf": (18251.735836690095, 28089.438211538923, (
                33.80677426697031, 73.31889035371482, 47.09340208284868, 54.45211093815233,
                28089.438211538923)),
        },
    },
    21: {"rows": 192, "months": (0, 47, 95, 143, 191),
        "result_cf": {
            "pols_if": (106.99548237177177, 0.7060805749982157, (
                0.7060805749982157, 0.6175338795307066, 0.5511993002101692,
                0.48931884921329755, 0.4410486200873646)),
            "premiums": (13522.526713320327, 1225.9981406688407, (
                1225.9981406688407, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1755.5676129615865, 14.359944615832998, (
                5.621573424293152, 6.4464363973808085, 8.325609008993416,
                10.794224153181883, 14.317061301038985)),
            "claims_maturity": (23109.412122201044, 23109.412122201044, (
                0.0, 0.0, 0.0, 0.0, 23109.412122201044)),
            "claims_lapse": (6483.701514114875, 69.72917275297155, (
                18.217193416202132, 30.15415860302514, 36.81369512529029, 41.21317436746977,
                0.0)),
            "expenses": (539.648311973433, 55.08723071890051, (
                2.8037207032848945, 2.6144972772137463, 2.500852672765256,
                2.381557516402602, 55.08723071890051)),
            "commissions": (271.70698227789467, 21.225227283606163, (
                21.225227283606163, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-18637.509830208513, 23178.816414220986, (
                1178.1304258414543, -39.215092277619696, -47.64015680704896,
                -54.38895603705425, -23178.816414220986)),
            "liability_cf": (18637.509830208513, 23178.816414220986, (
                -1178.1304258414543, 39.215092277619696, 47.64015680704896,
                54.38895603705425, 23178.816414220986)),
        },
    },
    22: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (5.310654873595923, 0.4440636377209887, (
                0.4440636377209887, 0.44351392378073, 0.44269062854501756,
                0.4418688615928804, 0.4410486200873646)),
            "premiums": (530.3139091529513, 530.3139091529513, (
                530.3139091529513, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (171.78835631671686, 14.359944615832998, (
                14.359944615832998, 14.342168195819912, 14.315544818035628,
                14.288970861247872, 14.317061301038985)),
            "claims_maturity": (23109.412122201044, 23109.412122201044, (
                0.0, 0.0, 0.0, 0.0, 23109.412122201044)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (73.20259230250335, 54.57976673581137, (
                1.6982316916958793, 1.696129421761089, 1.6929808954190435,
                1.6898382136888532, 54.57976673581137)),
            "commissions": (13.348832941674894, 13.348832941674894, (
                13.348832941674894, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-22837.43799460899, 23178.308950237897, (
                500.90689990374744, -16.038297617581, -16.00852571345467,
                -15.978809074936725, -23178.308950237897)),
            "liability_cf": (22837.43799460899, 23178.308950237897, (
                -500.90689990374744, 16.038297617581, 16.00852571345467, 15.978809074936725,
                23178.308950237897)),
        },
    },
    23: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (98.60774682514638, 0.690645562034785, (
                0.690645562034785, 0.6047017076741521, 0.5432241336469694,
                0.48556895657243454, 0.4410486200873646)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (908.2829984901675, 8.63494536930965, (
                2.797064516812032, 3.3805705731631788, 4.715964409777672, 6.608517431195349,
                8.63494536930965)),
            "claims_maturity": (13937.812166634154, 13937.812166634154, (
                0.0, 0.0, 0.0, 0.0, 13937.812166634154)),
            "claims_lapse": (4959.826359475395, 68.7258825100487, (
                22.366663260157562, 26.62610436677508, 27.23542997711016,
                27.105091800900887, 0.0)),
            "expenses": (498.85451525733913, 55.049013495372506, (
                2.743628121712763, 2.5615640569206297, 2.466505470337243, 2.365714226506251,
                55.049013495372506)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-20304.776039857054, 14001.496125498836, (
                -27.907355898682358, -32.56823899685889, -34.41789985722508,
                -36.07932345860248, -14001.496125498836)),
            "liability_cf": (20304.776039857054, 14001.496125498836, (
                27.907355898682358, 32.56823899685889, 34.41789985722508, 36.07932345860248,
                14001.496125498836)),
        },
    },
    24: {"rows": 175, "months": (0, 43, 87, 130, 174),
        "result_cf": {
            "pols_if": (95.16730421979005, 0.6842648045573951, (
                0.6842648045573951, 0.5990793116586148, 0.5392723097833665,
                0.4843187011895274, 0.4410486200873646)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (894.3494550598459, 8.63494536930965, (
                2.7712229110572535, 3.7348900260720854, 4.681656912116728,
                6.591501651295188, 8.63494536930965)),
            "claims_maturity": (13937.812166634154, 13937.812166634154, (
                0.0, 0.0, 0.0, 0.0, 13937.812166634154)),
            "claims_lapse": (4848.407094008476, 68.7258825100487, (
                22.160021443158058, 27.10636642337098, 27.03729882745661,
                27.035300916476395, 0.0)),
            "expenses": (482.32364830214556, 55.049013495372506, (
                2.7182802057698616, 2.5392680010942312, 2.448562241062896,
                2.320546682825875, 55.049013495372506)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-20162.89236400462, 14001.496125498836, (
                -27.649524559985174, -33.380524450537294, -34.167517980636234,
                -35.94734925059746, -14001.496125498836)),
            "liability_cf": (20162.89236400462, 14001.496125498836, (
                27.649524559985174, 33.380524450537294, 34.167517980636234,
                35.94734925059746, 14001.496125498836)),
        },
    },
    25: {"rows": 210, "months": (0, 52, 104, 156, 209),
        "result_cf": {
            "pols_if": (5.3873963195874115, 0.8982873142757715, (
                0.8982873142757715, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5.494509041229948, 0.9179725087052026, (
                0.9156236562603526, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (634.7179014775252, 634.7179014775252, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (127.99721391154539, 111.06705410040196, (
                3.387202247197926, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-768.2096244303006, 746.7029280866324, (
                -4.302825903458278, 0.0, 0.0, 0.0, 0.0)),
            "liability_cf": (768.2096244303006, 746.7029280866324, (
                4.302825903458278, -0.0, -0.0, -0.0, -0.0)),
        },
    },
    26: {"rows": 303, "months": (0, 75, 151, 226, 302),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                0.0, 0.7774312653480141, 0.6276271563069713, 0.5249124323780893,
                0.4410486200873646)),
            "premiums": (33365.25809820776, 2004.0420347833337, (
                0.0, 1558.004934912216, 0.0, 0.0, 0.0)),
            "claims_death": (2446.091508031719, 17.812156380831226, (
                0.0, 4.820196704329754, 6.858202264733582, 10.668298984912614,
                17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (9112.987089170594, 77.79307346914575, (
                0.0, 24.532581058837472, 31.416500921260976, 43.972867969252825, 0.0)),
            "expenses": (1318.0902742444123, 304.2708035642303, (
                0.0, 3.5326858413074156, 3.0896870588539573, 2.8688713921198863,
                55.509356536872204)),
            "commissions": (1722.94451269095, 1252.5262717395835, (
                0.0, 23.37007402368324, 0.0, 0.0, 0.0)),
            "net_cf": (-9985.759814071453, 28824.226041059243, (
                0.0, 1501.7493972840582, -41.364390244848515, -57.51003834628533,
                -28824.226041059243)),
            "liability_cf": (9985.759814071453, 28824.226041059243, (
                -0.0, -1501.7493972840582, 41.364390244848515, 57.51003834628533,
                28824.226041059243)),
        },
    },
    27: {"rows": 307, "months": (0, 76, 153, 229, 306),
        "result_cf": {
            "pols_if": (196.69106158490928, 1.0, (
                0.0, 0.784651318349583, 0.6305411330891895, 0.5262078678862597,
                0.4410486200873646)),
            "premiums": (32848.0962735263, 167.00350289861115, (
                0.0, 131.03951871839365, 105.30257794755401, 87.87855718981497,
                73.65666450318864)),
            "claims_death": (2446.091508031719, 17.812156380831226, (
                0.0, 4.452893820220909, 6.890043847696278, 10.694627363637085,
                17.812156380831226)),
            "claims_maturity": (28750.90452814154, 28750.90452814154, (
                0.0, 0.0, 0.0, 0.0, 28750.90452814154)),
            "claims_lapse": (9112.98708917059, 77.79307346914575, (
                0.0, 20.346407020440175, 31.56236292443139, 44.081388954944444, 0.0)),
            "expenses": (1323.439820191911, 304.2708035642303, (
                0.0, 3.564566862099509, 3.1040320027642823, 2.924920488670085,
                55.509356536872204)),
            "commissions": (1715.8943574905045, 1252.5262717395835, (
                0.0, 1.9655927807759046, 1.57953866921331, 1.3181783578472244,
                1.1048499675478296)),
            "net_cf": (-10501.221029499968, 28751.674226523603, (
                0.0, 100.71005823485714, 62.16660050344875, 28.859442024716135,
                -28751.674226523603)),
            "liability_cf": (10501.221029499968, 28751.674226523603, (
                -0.0, -100.71005823485714, -62.16660050344875, -28.859442024716135,
                28751.674226523603)),
        },
    },
}
# END generated fingerprint: KLV_DE_SEC
