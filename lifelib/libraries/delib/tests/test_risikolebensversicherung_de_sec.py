"""RLV_DE_SEC: the Risikolebensversicherung in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: what a policy in force keeps of the tariff it was written on and what of
today's basis reaches it, the § 161 window of each tranche, the caps, the tariff no premium
can be struck on; and C4, the compiled model against modelx, on the splice grid, at the
contract's extremes and where the caps bind (DELIB-SEC-PLAN.md §5, §6.1).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, cases, close, point, put, raised, reading, s_model, sec_model, spliced)
from de_sec_support import _rlv_c4_also, compiled_case, compiled_mismatches

SEC = "RLV_DE_SEC"
FILE = "model_point_table_sec.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    t = 12 * proj["policy_term_max"] + data["future_horizon_mth"] + 2
    y = proj["policy_term_max"] + 2
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "y": y, ("y", "timing"): (y, 2),
            ("sex_code", "smoker_code", "x"): (2, 2, proj["end_age_max"] + 1)}


def _extremes():
    """The longest frames the contract allows: forty years of cover, from 18 on one life
    and to 75 on two, each issued at the valuation date and 120 months after it."""
    table = CASES.committed()
    one = table.loc[[1]].assign(issue_age=18, policy_term=40, prem_term=40)
    two = table.loc[[10]].assign(issue_age=35, issue_age2=35, policy_term=40, prem_term=40)
    rows = pd.concat([one, two, one.assign(duration_mth=-120),
                      two.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


NUMBER, WHOLE_YEARS = "a number, 0 or more", "a whole number of years, 1 or more"
STATE = ("prem_gross_level_pp_init", "prem_freq_load_init", "risk_margin_rate_init",
         "prem_paid_pp_init", "lapse_cum_init")
PAYING = "on a policy in force whose paying term runs"
FULL = "the guaranteed premium, prem_gross_level_pp_init times prem_freq_load_init"

CASES = Cases(
    sec=SEC,
    # The behavioural loadings on, so that the splice opens on the lapses the cohort has
    # borne and on the bill before the valuation date; and no expense inflation, whose two
    # clocks part on a policy in force (D7).
    refs={"expense_infl": 0.0, "shock_lapse_lambda": 1.0, "sel_lapse_lambda": 0.5},
    # Branches S's own points leave: a second life who smokes, on a single premium; a sum
    # that falls and is raised; and a paying term that ends inside a rated cover.
    variants={101: (10, {"policy_id": "RLV-V00101", "smoker2": "R", "sex": "F",
                         "prem_freq": "jaehrlich", "premium_form": "einmal",
                         "prem_term": 1}),
              102: (4, {"policy_id": "RLV-V00102", "surplus_form": "keine",
                        "nvg_schedule_id": "nvg_zwei_erhoehungen"}),
              103: (11, {"policy_id": "RLV-V00103", "prem_term": 7,
                         "prem_freq": "vierteljaehrlich"})},
    splices=((1, 1), (1, 11), (1, 36), (4, 35), (5, 100), (6, 143), (6, 144), (7, 11),
             (7, 12), (8, 239), (9, 71), (9, 143), (10, 30), (14, 479), (101, 6), (102, 61),
             (103, 83), (103, 84),
             # the full grid's
             (2, 299), (3, 12), (3, 13), (4, 239), (5, 1), (5, 359), (6, 1), (9, 60),
             (9, 95), (9, 96), (10, 263), (11, 215), (12, 150), (13, 1), (13, 59), (14, 1),
             (101, 12), (102, 72), (103, 7)),
    futures=((1, 1), (4, 120), (6, 13), (10, 5), (7, 3), (102, 40), (103, 11)),
    full=frozenset({(2, 299), (3, 12), (3, 13), (4, 239), (5, 1), (5, 359), (6, 1), (9, 60),
                    (9, 95), (9, 96), (10, 263), (11, 215), (12, 150), (13, 1), (13, 59),
                    (14, 1), (101, 12), (102, 72), (103, 7), (7, -3), (102, -40),
                    (103, -11)}),
    coded={"pols_if_at": ("BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
           "claims": ("DEATH", "LAPSE", "MATURITY")},
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_death", "pols_lapse", "pols_maturity", "premiums", "prem_gross",
        "prem_rebate", "claims", "expenses", "commissions", "net_cf", "liability_cf"}),
    valuation_clock=("inflation_factor",),
    held=(("rechnungszins", 0.0025, ("prem_gross_level_pp", "risk_margin_rate",
                                     ("prem_paid_pp", (0,)))),
          ("sicherheitszuschlag_m", 0.34, ("prem_gross_level_pp", "risk_margin_rate",
                                           "beitragsverrechnung_rate")),
          ("gamma_rate", 0.001, ("prem_gross_level_pp",)),
          ("zillmer_rate", 0.01, ("prem_gross_level_pp",)),
          ("sex_mix_male", 1.0, ("prem_gross_level_pp",)),
          ("freq_loading_table.csv",
           lambda t: t.assign(prem_freq_load=t["prem_freq_load"] + 0.01),
           ("prem_freq_load", ("prem_gross_pp", (0,)), ("prem_gross_inst_pp", (0,))))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "issue_age": ("a whole number of years, 0 or more", (-1,)),
        "sum_assured": ("a number above 0", (0.0, -1.0)),
        "policy_term": (WHOLE_YEARS, (0,)),
        "prem_term": (WHOLE_YEARS, (0,)),
        "lives": ("1 or 2", (0, 3, 1.5)),
        "issue_age2": ("a whole number of years, 0 or more", (-1,)),
        "rating_factor": ("a number from 1 to 10", (0.0, 0.5, 0.999, 10.001, 150.0)),
        "prem_gross_level_pp_init": (NUMBER, (-1.0,)),
        "prem_freq_load_init": ("a number from 0 to below 2", (-0.1, 2.0, 105.0)),
        "risk_margin_rate_init": ("a number from 0 to below 1", (-0.1, 1.0, 46.59)),
        "prem_paid_pp_init": (NUMBER, (-1.0,)),
        "lapse_cum_init": ("a number from 0 to below 1", (-0.1, 1.0, 31.06)),
    },
    read_on={"issue_age2": (10, 21)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a paying term past the cover", put(1, prem_term=26),
         f"{FILE}: prem_term must be policy_term or less; it is not at point_id [1]"),
        ("in force without its premium", put(8, prem_gross_level_pp_init=0.0),
         f"{FILE}: prem_gross_level_pp_init must be above 0 {PAYING}; it is not at "
         "point_id [8]"),
        ("in force without its surcharge", put(18, prem_freq_load_init=0.0),
         f"{FILE}: prem_freq_load_init must be above 0 {PAYING}; it is not at point_id "
         "[18]"),
        ("in force without its bill", put(8, prem_paid_pp_init=0.0),
         f"{FILE}: prem_paid_pp_init must be above 0 and at most {FULL}, {PAYING}; it is "
         "not at point_id [8]"),
        ("a premium given per instalment", put(18, prem_gross_level_pp_init=42.88),
         f"{FILE}: prem_paid_pp_init must be above 0 and at most {FULL}, {PAYING}; it is "
         "not at point_id [18]"),
        ("a surcharge given without its 1", put(18, prem_freq_load_init=0.05),
         f"{FILE}: prem_paid_pp_init must be above 0 and at most {FULL}, {PAYING}; it is "
         "not at point_id [18]"),
        ("a rebate on a policy without surplus", put(8, surplus_form="keine"),
         f"{FILE}: prem_paid_pp_init must be {FULL}, where surplus_form is keine; it is "
         "not at point_id [8]"),
        ("a rebate and no margin", put(18, risk_margin_rate_init=0.0),
         f"{FILE}: risk_margin_rate_init must be above 0 where prem_paid_pp_init is below "
         "the guaranteed premium and the paying term runs past the next anniversary; it is "
         "not at point_id [18]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in STATE),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a blank smoker status", put(5, smoker=None),
         f"{FILE}: smoker must be N or R; it is not at point_id [5]"),
        ("a second life of no status", put(10, smoker2="-"),
         f"{FILE}: smoker2 must be N or R on a point of two lives; it is not at point_id "
         "[10]"),
        ("a premium form that is neither", put(5, premium_form="flexibel"),
         f"{FILE}: premium_form must be laufend or einmal; it is not at point_id [5]"),
        ("a single premium paid twice", put(7, prem_term=2),
         f"{FILE}: prem_term must be 1 on an einmal point; it is not at point_id [7]"),
        ("a surplus form that is neither", put(5, surplus_form="bonus"),
         f"{FILE}: surplus_form must be beitragsverrechnung or keine; it is not at "
         "point_id [5]"),
        ("a Zahlweise with no row", put(5, prem_freq="woechentlich"),
         "freq_loading_table.csv has no row for the prem_freq of point_id [5]"),
        ("a mortality table with no rows", put(5, mort_table_id="dav1994t"),
         "mort_table.csv has no table for the mort_table_id of point_id [5]"),
        ("a sum schedule with no rows", put(5, benefit_schedule_id="steigend"),
         "benefit_schedule.csv has no schedule for the benefit_schedule_id of point_id "
         "[5]"),
        ("an increment schedule with no rows", put(5, nvg_schedule_id="nvg_vier"),
         "nvg_schedule.csv has no schedule for the nvg_schedule_id of point_id [5]"),
    ),
    tables=(
        ("mortality without a rate column", "mort_table.csv",
         lambda t: t.drop(columns="mort_rate"), "mort_table.csv has no mort_rate column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a blank mortality table id", "mort_table.csv", _cell("table_id", None, 5),
         "mort_table.csv: table_id must not be blank; it is on line [5]"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "X", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality status that is neither", "mort_table.csv", _cell("smoker", "-", 6),
         "mort_table.csv: smoker must be N or R; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("mort_rate", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: mort_rate must be a number from 0 to 1; it is not on line [8]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages of table dav2008t_proxy, M, N must run from 18 to 80 "
         "without a gap or a repeat"),
        ("mortality that stops at 60", "mort_table.csv", lambda t: t[t["age"] <= 60],
         "point_id 5: mort_table.csv has no rate at age 61"),
        ("mortality that starts at 31", "mort_table.csv", lambda t: t[t["age"] > 30],
         "point_id 14: mort_table.csv has no rate at age 18"),
        ("sums without a year column", "benefit_schedule.csv",
         lambda t: t.drop(columns="policy_year"),
         "benefit_schedule.csv has no policy_year column"),
        ("a blank sum schedule id", "benefit_schedule.csv", _cell("schedule_id", None),
         "benefit_schedule.csv: schedule_id must not be blank; it is on line [2]"),
        ("a sum below 0", "benefit_schedule.csv", _cell("benefit_factor", -0.1, 3),
         "benefit_schedule.csv: benefit_factor must be a number, 0 or more; it is not on "
         "line [3]"),
        ("a year of sums missing", "benefit_schedule.csv", lambda t: t.drop(index=3),
         "benefit_schedule.csv: the policy years of schedule konstant must run from 1 "
         "without a gap or a repeat"),
        ("sums that stop at year 25", "benefit_schedule.csv",
         lambda t: t[t["policy_year"] <= 25],
         "point_id 5: benefit_schedule.csv has no factor for policy year 26"),
        ("increments without their column", "nvg_schedule.csv",
         lambda t: t.drop(columns="sum_uplift"),
         "nvg_schedule.csv has no sum_uplift column"),
        ("a blank increment schedule id", "nvg_schedule.csv", _cell("nvg_id", None),
         "nvg_schedule.csv: nvg_id must not be blank; it is on line [2]"),
        ("an increment that is no number", "nvg_schedule.csv", _cell("sum_uplift", "x", 4),
         "nvg_schedule.csv: sum_uplift must be a number, 0 or more; it is not on line [4]"),
        ("a year of increments twice", "nvg_schedule.csv", _cell("policy_year", 2, 2),
         "nvg_schedule.csv: the policy years of schedule keine must run from 1 without a "
         "gap or a repeat"),
        ("increments that stop at year 25", "nvg_schedule.csv",
         lambda t: t[t["policy_year"] <= 25],
         "point_id 5: nvg_schedule.csv has no multiplier for policy year 26"),
        ("lapses without their column", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("a lapse rate below 0", "lapse_table.csv", _cell("lapse_rate", -0.01, 4),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=0),
         "lapse_table.csv: the policy years must run from 1 without a gap or a repeat"),
        ("lapses that stop at year 20", "lapse_table.csv", lambda t: t.head(20),
         "point_id 1: lapse_table.csv has no rate for policy year 21"),
        ("instalments without their column", "freq_loading_table.csv",
         lambda t: t.drop(columns="instalments"),
         "freq_loading_table.csv has no instalments column"),
        ("a Zahlweise twice", "freq_loading_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "freq_loading_table.csv: prem_freq must appear once; it does not at prem_freq "
         "['jaehrlich']"),
        ("five instalments a year", "freq_loading_table.csv", _cell("instalments", 5),
         "freq_loading_table.csv: instalments must divide the 12 months of a year; it does "
         "not at prem_freq ['jaehrlich']"),
        ("a surcharge of nothing", "freq_loading_table.csv", _cell("prem_freq_load", 0.0),
         "freq_loading_table.csv: prem_freq_load must be a number above 0; it is not at "
         "prem_freq ['jaehrlich']"),
    ),
    not_issued=(
        ("a cover past forty years", 14, {"policy_term": 41},
         "policy_term 41 is above policy_term_max, 40"),
        ("a life under 18", 14, {"issue_age": 17},
         "issue_age 17 is below issue_age_min, 18"),
        ("a cover past 75", 13, {"issue_age": 71},
         "cover ends at attained age 76, above end_age_max, 75"),
        ("a second life under 18", 10, {"issue_age2": 17},
         "issue_age2 17 is below issue_age_min, 18"),
        ("a second life's cover past 75", 10, {"issue_age2": 54},
         "the second life's cover ends at attained age 76, above end_age_max, 75"),
        ("in force past its cover", 8, {"duration_mth": 360},
         "duration_mth 360 is at or past the end of cover, policy month 360"),
    ),
    # Point 21 is of two lives, so that its reader meets a single life's blank columns.
    sampled=(1, 8, 15, 21, 22),
    unread=(
        ("a second life on a single one", 8, {}, {"issue_age2": None, "smoker2": None}),
        ("a premium once the paying term is over", 19,
         {"duration_mth": 150, "prem_paid_pp_init": 0.0},
         {"prem_gross_level_pp_init": 0.0, "prem_freq_load_init": 0.0,
          "risk_margin_rate_init": 0.0}),
        ("a margin with no bill left to declare", 19, {}, {"risk_margin_rate_init": 0.0}),
        ("a margin without surplus", 18,
         {"surplus_form": "keine", "prem_paid_pp_init": 1.05 * 514.5244497293801},
         {"risk_margin_rate_init": 0.0}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("expense_infl", 0.5, "expenses", [13]),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# What a policy in force keeps, and what of today reaches it


def test_today_s_declaration_reaches_a_policy_at_its_next_anniversary():
    """The *Zahlbeitrag* is a policy year's: the year under way is billed as it opened, and
    from the next anniversary the bill is the policy's own guaranteed premium less today's
    rebate.

    G, its surcharge and the margin are the row's, the rebate ``decl_scale`` × 90 % of that
    margin.  The valuation date is point 8's twelfth anniversary, so its bill is today's
    from month 0; points 16 and 18, 126 and 100 months in, pay the old one to months 5 and
    7; and point 19 pays its last to month 8, when its paying term ends.  Whatever is
    declared, the guarantee stays.
    """
    rows = CASES.committed()
    assert tuple(rows.loc[8, list(STATE[:4])]) == pytest.approx(
        (549.9138829710478, 1.0, 0.46591077851, 319.324158173064), rel=1e-10)
    for scale in (1.0, 0.5, 0.0):
        with reading(model_path(SEC), "declared", {"decl_scale": scale}) as model:
            for label, first in ((8, 0), (16, 6), (18, 8), (19, 9)):
                level, load, margin, paid = rows.loc[label, list(STATE[:4])]
                p = point(model, label)
                assert p.is_opening_year(0) is (first > 0)
                for t in range(first + 13):
                    due = t < first or label != 19
                    want = paid if t < first else due * level * load * (
                        1.0 - scale * 0.9 * margin)
                    assert p.prem_gross_pp(t) == due * level * load, (label, t)
                    assert p.prem_paid_pp(t) == pytest.approx(want, rel=1e-14), (label, t)


def test_a_cut_declaration_shocks_the_lapses_of_the_policy_year_it_raises(tmp_path):
    """A declaration cut to nothing raises the bill of every policy in force at its next
    anniversary, and with the shock lapse on they lapse the more in the policy year that
    opens there: in all twelve months of it, and in no other.

    Point 8, at its anniversary, is shocked at once: its bill goes from 319.32 to its
    guaranteed 549.91, 1.7221 times, and the lapse rate is the table's by that ratio at a
    loading of 1.  Point 16 is shocked from month 6, and a policy in its first policy year,
    five months in, from its first anniversary; one issued now has no bill before today's.
    """
    young = put(15, duration_mth=5)(CASES.committed())
    refs = {"decl_scale": 0.0, "shock_lapse_lambda": 1.0}
    with reading(CASES.inputs(tmp_path, young), "shock", refs) as model:
        ratio = 549.9138829710478 / 319.32415817306435
        for label, first in ((8, 0), (16, 6), (15, 7), (1, None)):
            p = point(model, label)
            for t in range(30):
                want = 1.0
                if first is not None and first <= t < first + 12:
                    row = CASES.committed().loc[label]
                    want = row["prem_gross_level_pp_init"] / row["prem_paid_pp_init"]
                assert p.shock_lapse_factor(t) == pytest.approx(want, rel=1e-14), (label, t)
                assert p.lapse_rate(t) == pytest.approx(
                    p.lapse_rate_base(t) * want, rel=1e-14), (label, t)
        assert point(model, 8).shock_lapse_factor(0) == pytest.approx(ratio, rel=1e-14)


def test_a_bill_rounded_to_the_cent_above_its_guarantee_is_the_guarantee(tmp_path):
    """An extract's amounts are cents: a bill without a rebate may come out a hair above the
    premium it equals, and nothing is then netted off."""
    table = put(16, surplus_form="keine", prem_paid_pp_init=1275.42)(CASES.committed())
    with reading(CASES.inputs(tmp_path, table), "cents") as model:
        p = point(model, 16)
        assert p.prem_rebate_pp(0) == 0.0 and p.prem_paid_pp(0) == p.prem_gross_pp(0)
        assert p.check_prem_split() and p.check_net_cf()


def test_each_tranche_s_suicide_window_goes_on_where_it_stood(sec_model):
    """The § 161 window is each tranche's own, and runs on the policy clock.

    Point 20 is S's point 9 at its month 66, in the sixth policy year, which a 20 %
    increment opened: the first sum's window is over, the increment's runs to month 96, and
    in the twelfth year, from month 132, a second increment opens another.  Of the deaths in
    a window, 3 % are paid nothing for that tranche.
    """
    p = point(sec_model, 20)
    assert p.duration_mth(0) == 66
    for mth, uplift, paid in ((66, 1.2, 1.0 + 0.2 * 0.97), (95, 1.2, 1.0 + 0.2 * 0.97),
                              (96, 1.2, 1.2), (131, 1.2, 1.2),
                              (132, 1.4, 1.2 + 0.2 * 0.97), (167, 1.4, 1.2 + 0.2 * 0.97),
                              (168, 1.4, 1.4)):
        t = mth - 66
        assert p.benefit_pp(t) == pytest.approx(200_000.0 * uplift, rel=1e-14), mth
        assert p.benefit_paid_pp(t) == pytest.approx(200_000.0 * paid, rel=1e-14), mth


def test_the_tariff_of_the_diagnostics_is_today_s_on_every_point(sec_model, s_model):
    """The reserve is struck on today's tariff whatever the policy's age: it enters no cash
    flow, and on a restated row it is S's, whose tariff is today's too."""
    s = projection(s_model, 1)
    p = point(sec_model, 16)
    for y in range(26):
        for sec_code, text in ((p.BEF_PREM, "BEF_PREM"), (p.AFT_PREM, "AFT_PREM")):
            assert close(p.res_pp_at(y, sec_code), s.res_pp_at(y, text), floor=1e-9), y
    assert close(p.prem_net_level_pp(), s.prem_net_level_pp())


# ---------------------------------------------------------------------------
# The caps, and the tariff no premium can be struck on


def test_each_cap_binds_past_its_bound_and_not_at_it(tmp_path):
    """Mortality and lapse are capped at 1, and the declared rate at ``v_max``.

    Point 13 is made a smoker's and rated tenfold, and ``mort_be_factor`` set to the
    reciprocal of its last rate, where the product rounds to 1 or below it, and to half as
    much again; the bill of the year just ended is made a ten-thousandth of today's; and the
    declaration tenfold.  Past the first cap every policy dies in the month, and the checks
    close.
    """
    row = put(13, smoker="R", rating_factor=10.0)(CASES.committed())
    rated = CASES.inputs(tmp_path / "rated", row)
    with reading(rated, "rate") as model:
        q = point(model, 13).mort_rate(48)
    for factor, dead in ((1.0 / q, None), (1.5 / q, True)):
        with reading(rated, "cap", {"mort_be_factor": factor}) as model:
            p = point(model, 13)
            assert p.mort_rate(48) <= 1.0 and p.mort_rate(48) == pytest.approx(1.0)
            if dead:
                assert p.mort_rate_mth(48) == 1.0 and p.pols_if(49) == 0.0
            assert p.check_pols_roll_fwd() and p.check_net_cf()
    table = put(8, prem_paid_pp_init=0.05)(CASES.committed())
    folder = CASES.inputs(tmp_path, table)
    with reading(folder, "lapse", {"shock_lapse_lambda": 1.0}) as model:
        p = point(model, 8)
        assert p.shock_lapse_factor(0) * p.lapse_rate_base(0) > 1.0
        assert p.lapse_rate(0) == p.lapse_rate_mth(0) == 1.0
        assert p.pols_lapse(0) == pytest.approx(1.0 - p.pols_death(0), rel=1e-15)
        assert p.pols_if(1) == pytest.approx(0.0, abs=1e-15) and p.check_pols_roll_fwd()
    with reading(model_path(SEC), "declared", {"decl_scale": 10.0}) as model:
        for label in (1, 8):
            p = point(model, label)
            assert p.beitragsverrechnung_rate() == 0.95
            assert p.prem_paid_pp(0) == pytest.approx(0.05 * p.prem_gross_pp(0), rel=1e-12)


@pytest.mark.parametrize("refs, edits, message", [
    ({"zillmer_rate": 1.0}, None,
     "degenerate premium equivalence: loadings exceed the annuity"),
    ({"gamma_rate": 0.0}, {"benefit_schedule.csv": lambda t: t.assign(benefit_factor=0.0)},
     "the Bruttobeitrag is 0.0, not above 0"),
    ({"sicherheitszuschlag_m": 1.0}, {"mort_table.csv": lambda t: t.assign(mort_rate=0.5)},
     "the first-order death rate of policy year 1, "),
], ids=("loadings past the annuity", "no benefit", "certain death"))
def test_a_tariff_no_premium_can_be_struck_on_is_refused_on_new_business(
        tmp_path, refs, edits, message):
    """Such a tariff is refused naming the point, where ``RLV_DE_S`` raised without one or
    divided by zero; and a policy in force, whose premium was struck long ago, still
    runs."""
    with reading(CASES.inputs(tmp_path, edits=edits), "tariff", refs) as model:
        for label in (1, 22):
            text = raised(point(model, label).result_cf)
            assert text.startswith(f"ValueError: point_id {label}: {message}"), text
        for label in (8, 15):
            assert point(model, label).result_cf()["premiums"].iloc[0] >= 0.0


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_rlv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_rlv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound: deaths certain, a bill of the year just ended next to
    nothing and a declaration past ``v_max``, on points of each kind."""
    build = sec_build(SEC)
    table = put(8, prem_paid_pp_init=0.05)(CASES.committed()).loc[[1, 8, 13, 15, 20, 22]]
    folder = compiled_case(build, tmp_path / "caps", model_points=table, edits={
        "mort_table.csv": lambda t: t.assign(
            mort_rate=(15.0 * t["mort_rate"]).clip(upper=1.0))})
    refs = {"mort_be_factor": 10.0, "shock_lapse_lambda": 1.0, "sel_lapse_lambda": 2.0,
            "decl_scale": 10.0}
    with reading(folder, "caps", refs) as model:
        rates = [p.mort_rate(t) for p in (projection(model, k) for k in point_keys(model))
                 for t in range(p.proj_len())]
        assert max(rates) == 1.0 and point(model, 8).lapse_rate(0) == 1.0
    lines = compiled_mismatches(build, folder, refs=refs, also=_rlv_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: RLV_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (197.292113457665, 1.0, (
                1.0, 0.7827404780360891, 0.6413375791669099, 0.5219330995150494,
                0.4316036257664135)),
            "prem_gross": (21303.653291917955, 1275.4118818400925, (
                1275.4118818400925, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (12243.747303543802, 733.0114030306524, (
                733.0114030306524, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (9059.905988374154, 542.4004788094401, (
                542.4004788094401, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (9768.048760259833, 60.453769610990314, (
                15.274524675665258, 21.251484057566845, 30.02613605104653,
                42.148532032854185, 60.145589168537846)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2367.6611712623426, 188.92994976481063, (
                188.92994976481063, 6.628906398055337, 6.125305197465341,
                5.6259912082057175, 5.256676439491602)),
            "commissions": (752.8132999251776, 637.7059409200463, (
                637.7059409200463, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-644.7759279035513, 638.1403959116518, (
                -108.89901232986972, -27.880390455622184, -36.15144124851187,
                -47.7745232410599, -65.40226560802945)),
            "liability_cf": (644.7759279035513, 638.1403959116518, (
                108.89901232986972, 27.880390455622184, 36.15144124851187, 47.7745232410599,
                65.40226560802945)),
        },
        "result_pols": {
            "age": (14100.0, 59.0, (
                35.0, 41.0, 47.0, 53.0, 59.0)),
            "policy_year": (3900.0, 25.0, (
                1.0, 7.0, 13.0, 19.0, 25.0)),
            "pols_if": (197.292113457665, 1.0, (
                1.0, 0.7827404780360891, 0.6413375791669099, 0.5219330995150494,
                0.4316036257664135)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.032617637460685536, 0.0002015125653699677, (
                5.2489775517750026e-05, 7.083828019188948e-05, 0.00010008712017015511,
                0.00014049510677618062, 0.00020048529722845949)),
            "pols_lapse": (0.53597922207013, 0.005142742876233919, (
                0.005142742876233919, 0.0019841055853552472, 0.0016255682153532018,
                0.0013227696185154282, 0.0)),
            "pols_maturity": (0.43140314046918504, 0.43140314046918504, (
                0.0, 0.0, 0.0, 0.0, 0.43140314046918504)),
            "mort_rate": (0.6894858425239548, 0.0055599315826683, (
                0.0006296954963737, 0.0010854636946948, 0.0018711130050727,
                0.0032254085464705, 0.0055599315826683)),
            "mort_rate_mth": (0.057541809359406226, 0.0004645125417388485, (
                5.2489775517750026e-05, 9.050034101931725e-05, 0.00015605996501899533,
                0.0002691822130206356, 0.0004645125417388485)),
            "mort_rate_tar": (1.163507359259162, 0.009382384545752699, (
                0.0010626111501305625, 0.001831719984797475, 0.0031575031960601255,
                0.005442876922168912, 0.009382384545752699)),
            "lapse_rate": (9.240000000000002, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.7820536814427421, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (90000000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (89676000.0, 300000.0, (
                291000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (298.91999999999996, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (382623.56455202785, 1275.4118818400925, (
                1275.4118818400925, 1275.4118818400925, 1275.4118818400925,
                1275.4118818400925, 1275.4118818400925)),
            "prem_rebate_pp": (162720.14364283197, 542.4004788094401, (
                542.4004788094401, 542.4004788094401, 542.4004788094401, 542.4004788094401,
                542.4004788094401)),
            "prem_paid_pp": (219903.42090919567, 733.0114030306524, (
                733.0114030306524, 733.0114030306524, 733.0114030306524, 733.0114030306524,
                733.0114030306524)),
            "prem_inst_pp": (18325.28507576631, 733.0114030306524, (
                733.0114030306524, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1480520.4908111382, 7553.290695039186, (
                -3.637978807091713e-12, 4279.375423776721, 7089.847366664706,
                7067.386287316792, 1702.0459371591496)),
            "res_zill_pp": (1351010.8422795834, 7209.122130288318, (
                -797.1324261500616, 3656.4042151510184, 6650.186472082805,
                6821.717434233811, 1665.2056070299418)),
        },
    },
    2: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (198.7979251592564, 1.0, (
                1.0, 0.7846925446778915, 0.6457974809755277, 0.5296930536135162,
                0.44411026597595366)),
            "prem_gross": (21456.23407119837, 1275.4118818400925, (
                1275.4118818400925, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (12331.439328910921, 733.0114030306524, (
                733.0114030306524, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (9124.79474228745, 542.4004788094401, (
                542.4004788094401, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4942.771774487088, 30.983645536638843, (
                7.636159893891659, 10.649590226886401, 15.11098145068686, 21.37175794597225,
                30.90468069673105)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2382.1578814957784, 188.92338759575412, (
                188.92338759575412, 6.636559067218995, 6.155297656015047,
                5.6918006697187264, 5.3831801106061645)),
            "commissions": (753.6902201788489, 637.7059409200463, (
                637.7059409200463, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (4252.819452749205, 646.2082090737063, (
                -101.25408537903957, -17.286149294105396, -21.266279106701905,
                -27.063558615690976, -36.28786080733721)),
            "liability_cf": (-4252.819452749205, 646.2082090737063, (
                101.25408537903957, 17.286149294105396, 21.266279106701905,
                27.063558615690976, 36.28786080733721)),
        },
        "result_pols": {
            "age": (14100.0, 59.0, (
                35.0, 41.0, 47.0, 53.0, 59.0)),
            "policy_year": (3900.0, 25.0, (
                1.0, 7.0, 13.0, 19.0, 25.0)),
            "pols_if": (198.7979251592564, 1.0, (
                1.0, 0.7846925446778915, 0.6457974809755277, 0.5296930536135162,
                0.44411026597595366)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.016504652957363558, 0.00010327881845546281, (
                2.6241099291723913e-05, 3.5498634089621336e-05, 5.0369938168956196e-05,
                7.123919315324082e-05, 0.00010301560232243683)),
            "pols_lapse": (0.5394880966690062, 0.0051428778735125675, (
                0.0051428778735125675, 0.0019891437569105304, 0.001637000318724302,
                0.0013426170465040126, 0.0)),
            "pols_maturity": (0.4440072503736312, 0.4440072503736312, (
                0.0, 0.0, 0.0, 0.0, 0.4440072503736312)),
            "mort_rate": (0.3447429212619672, 0.0027799657913341, (
                0.0003148477481868, 0.0005427318473474, 0.0009355565025363,
                0.0016127042732352, 0.0027799657913341)),
            "mort_rate_mth": (0.028749714234061585, 0.00023195951594601194, (
                2.6241099291723913e-05, 4.523890832197619e-05, 7.799649217099525e-05,
                0.00013449146192734407, 0.00023195951594601194)),
            "mort_rate_tar": (1.163507359259162, 0.009382384545752699, (
                0.0010626111501305625, 0.001831719984797475, 0.0031575031960601255,
                0.005442876922168912, 0.009382384545752699)),
            "lapse_rate": (9.240000000000002, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.7820536814427421, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (90000000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (89676000.0, 300000.0, (
                291000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (298.91999999999996, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (382623.56455202785, 1275.4118818400925, (
                1275.4118818400925, 1275.4118818400925, 1275.4118818400925,
                1275.4118818400925, 1275.4118818400925)),
            "prem_rebate_pp": (162720.14364283197, 542.4004788094401, (
                542.4004788094401, 542.4004788094401, 542.4004788094401, 542.4004788094401,
                542.4004788094401)),
            "prem_paid_pp": (219903.42090919567, 733.0114030306524, (
                733.0114030306524, 733.0114030306524, 733.0114030306524, 733.0114030306524,
                733.0114030306524)),
            "prem_inst_pp": (18325.28507576631, 733.0114030306524, (
                733.0114030306524, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1480520.4908111382, 7553.290695039186, (
                -3.637978807091713e-12, 4279.375423776721, 7089.847366664706,
                7067.386287316792, 1702.0459371591496)),
            "res_zill_pp": (1351010.8422795834, 7209.122130288318, (
                -797.1324261500616, 3656.4042151510184, 6650.186472082805,
                6821.717434233811, 1665.2056070299418)),
        },
    },
    3: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (193.76173224484603, 1.0, (
                1.0, 0.7780720281911193, 0.6307480644430346, 0.5037403058612081,
                0.4029304461310934)),
            "prem_gross": (43381.058958636815, 2641.5494217462633, (
                2641.5494217462633, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (24161.25822987316, 1471.2217552512495, (
                1471.2217552512495, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (19219.80072876365, 1170.3276664950138, (
                1170.3276664950138, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (20886.168796743892, 125.31667086716558, (
                33.61560406509467, 46.50221068540308, 65.03384094395938, 89.65421195502918,
                123.91083478364783)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2868.0220071583612, 381.8592097607561, (
                381.8592097607561, 6.610517924458021, 6.053752796198945, 5.4707008552898175,
                4.963921567773285)),
            "commissions": (1547.675075619351, 1320.7747108731317, (
                1320.7747108731317, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1140.607649648442, 1284.0258863475692, (
                -265.0277694477329, -53.1127286098611, -71.08759374015833, -95.124912810319,
                -128.87475635142113)),
            "liability_cf": (1140.607649648442, 1284.0258863475692, (
                265.0277694477329, 53.1127286098611, 71.08759374015833, 95.124912810319,
                128.87475635142113)),
        },
        "result_pols": {
            "age": (14100.0, 59.0, (
                35.0, 41.0, 47.0, 53.0, 59.0)),
            "policy_year": (3900.0, 25.0, (
                1.0, 7.0, 13.0, 19.0, 25.0)),
            "pols_if": (193.76173224484603, 1.0, (
                1.0, 0.7780720281911193, 0.6307480644430346, 0.5037403058612081,
                0.4029304461310934)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06974690637701982, 0.00041772223622388527, (
                0.00011551753974259338, 0.0001550073689513436, 0.0002167794698131979,
                0.0002988473731834306, 0.00041303611594549277)),
            "pols_lapse": (0.5277356836078329, 0.0051424187236337494, (
                0.0051424187236337494, 0.0019720574653152028, 0.0015984274599520304,
                0.0012762485714879874, 0.0)),
            "pols_maturity": (0.4025174100151479, 0.4025174100151479, (
                0.0, 0.0, 0.0, 0.0, 0.4025174100151479)),
            "mort_rate": (1.5168688535527175, 0.0122318494818703, (
                0.0013853300920222, 0.0023880201283287, 0.00411644861116,
                0.0070958988022353, 0.0122318494818703)),
            "mort_rate_mth": (0.1268167095615511, 0.0010250804323957974, (
                0.00011551753974259338, 0.00019921981941917188, 0.00034368630208103657,
                0.0005932568224266133, 0.0010250804323957974)),
            "mort_rate_tar": (2.5597161903702013, 0.020641246000656074, (
                0.0023377445302874625, 0.004029783966554625, 0.006946507031332501,
                0.011974329228772012, 0.020641246000656074)),
            "lapse_rate": (9.240000000000002, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.7820536814427421, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (90000000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (89676000.0, 300000.0, (
                291000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (298.91999999999996, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (792464.8265238788, 2641.5494217462633, (
                2641.5494217462633, 2641.5494217462633, 2641.5494217462633,
                2641.5494217462633, 2641.5494217462633)),
            "prem_rebate_pp": (351098.2999485041, 1170.3276664950138, (
                1170.3276664950138, 1170.3276664950138, 1170.3276664950138,
                1170.3276664950138, 1170.3276664950138)),
            "prem_paid_pp": (441366.5265753749, 1471.2217552512495, (
                1471.2217552512495, 1471.2217552512495, 1471.2217552512495,
                1471.2217552512495, 1471.2217552512495)),
            "prem_inst_pp": (36780.543881281235, 1471.2217552512495, (
                1471.2217552512495, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (3209622.272650744, 16364.719287086005, (
                0.0, 9186.591661367791, 15294.249306154521, 15407.76289571674,
                3790.4078355216775)),
            "res_zill_pp": (2940914.4926745584, 15655.714319147994, (
                -1650.9683885914146, 7897.79999681751, 14382.76952573014,
                14893.894120044055, 3711.5912178527547)),
        },
    },
    4: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (168.7847797133981, 1.0, (
                1.0, 0.8123887296078068, 0.6911171773393138, 0.5847878195780483,
                0.5045219835499946)),
            "prem_gross": (7598.840891663945, 45.02088935132076, (
                45.02088935132076, 36.57446310593311, 31.114709969790372,
                26.327667719223438, 22.71402839671318)),
            "premiums": (4400.2589821556, 26.07023565529652, (
                26.07023565529652, 21.17916562458249, 18.017587678659268,
                15.245556264746742, 13.153007004425993)),
            "prem_rebate": (3198.581909508345, 18.95065369602424, (
                18.95065369602424, 15.395297481350621, 13.097122291131107,
                11.082111454476697, 9.561021392287184)),
            "claims_death": (3674.249365393803, 20.041447171777193, (
                20.041447171777193, 19.30874919592141, 17.78477522550471,
                12.929484849195433, 2.9294598617741685)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (878.9671623254111, 58.505213328340986, (
                58.505213328340986, 5.056289341977546, 3.412063282046446,
                1.9472432998313236, 0.6828648018749877)),
            "commissions": (246.77230095397152, 205.80977989175204, (
                205.80977989175204, 0.21179165624582488, 0.18017587678659266,
                0.15245556264746743, 0.13153007004425993)),
            "net_cf": (-399.72984651758634, 258.2862047365737, (
                -258.2862047365737, -3.397664569562291, -3.3594267056784806,
                0.21637255307251876, 9.409152270732577)),
            "liability_cf": (399.72984651758634, 258.2862047365737, (
                258.2862047365737, 3.397664569562291, 3.3594267056784806,
                -0.21637255307251876, -9.409152270732577)),
        },
        "result_pols": {
            "age": (11880.0, 59.0, (
                40.0, 44.0, 49.0, 54.0, 59.0)),
            "policy_year": (2520.0, 20.0, (
                1.0, 5.0, 10.0, 15.0, 20.0)),
            "pols_if": (168.7847797133981, 1.0, (
                1.0, 0.8123887296078068, 0.6911171773393138, 0.5847878195780483,
                0.5045219835499946)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03424806211213991, 0.00023555761147782186, (
                8.26451429764008e-05, 9.654374597960705e-05, 0.00012934381982185244,
                0.00017239313132260577, 0.00023435678894193347)),
            "pols_lapse": (0.46146431112680797, 0.005142587786792131, (
                0.005142587786792131, 0.0020592001797993986, 0.001751687749541604,
                0.0014820285264413161, 0.0)),
            "pols_maturity": (0.5042876267610527, 0.5042876267610527, (
                0.0, 0.0, 0.0, 0.0, 0.5042876267610527)),
            "mort_rate": (0.6438106152806268, 0.0055599315826683, (
                0.0009912910453834, 0.001425140426652, 0.0022435112709073,
                0.0035318223583853, 0.0055599315826683)),
            "mort_rate_mth": (0.05373418992284096, 0.0004645125417388485, (
                8.26451429764008e-05, 0.00011883934680656516, 0.00018715179431627593,
                0.00029479603635895746, 0.0004645125417388485)),
            "mort_rate_tar": (1.086430413286049, 0.009382384545752699, (
                0.0016728036390844874, 0.00240492446997525, 0.0037859252696560127,
                0.005959950229775138, 0.009382384545752699)),
            "lapse_rate": (7.440000000000003, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.6299507646125408, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (31500000.0, 250000.0, (
                250000.0, 200000.0, 137500.0, 75000.0, 12500.0)),
            "benefit_paid_pp": (31243500.0, 242500.0, (
                242500.0, 200000.0, 137500.0, 75000.0, 12500.0)),
            "suicide_factor": (238.92, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (129660.16133180374, 540.2506722158491, (
                540.2506722158491, 540.2506722158491, 540.2506722158491, 540.2506722158491,
                540.2506722158491)),
            "prem_rebate_pp": (54577.8826445498, 227.40784435229088, (
                227.40784435229088, 227.40784435229088, 227.40784435229088,
                227.40784435229088, 227.40784435229088)),
            "prem_paid_pp": (75082.27868725399, 312.8428278635582, (
                312.8428278635582, 312.8428278635582, 312.8428278635582, 312.8428278635582,
                312.8428278635582)),
            "prem_inst_pp": (6256.856557271166, 26.07023565529652, (
                26.07023565529652, 26.07023565529652, 26.07023565529652, 26.07023565529652,
                26.07023565529652)),
            "res_pp": (-83563.75520851921, 750.9104435333711, (
                0.0, -20.734181255050316, -354.1413397420765, -729.6318457264251,
                -317.03917815051705)),
            "res_zill_pp": (-117118.83118999575, 821.0961988401405, (
                -257.26222486469004, -230.65568027602123, -502.4847597310141,
                -813.2311403544485, -331.56178792873663)),
        },
    },
    5: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (222.99013011386944, 1.0, (
                1.0, 0.7552489669779195, 0.5978379599700271, 0.47079065258588726,
                0.37738099346961806)),
            "prem_gross": (15400.34871735287, 206.61061482360296, (
                206.61061482360296, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (9031.417642095254, 121.16522723017763, (
                121.16522723017763, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (6368.931075257615, 85.44538759342532, (
                85.44538759342532, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3570.5658534442746, 12.45764346788915, (
                8.491318021698557, 10.470562810146433, 11.953096955270967,
                10.877447006369074, 2.2780597539182423)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2176.2036476240883, 133.9961259824677, (
                133.9961259824677, 7.285977497446235, 5.066967223575825, 2.6256392041149024,
                0.3607011411978809)),
            "commissions": (567.001273860793, 481.42279182198746, (
                481.42279182198746, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (2717.6468671660987, 502.74500859597606, (
                -502.74500859597606, -17.75654030759267, -17.02006417884679,
                -13.503086210483977, -2.638760895116123)),
            "liability_cf": (-2717.6468671660987, 502.74500859597606, (
                502.74500859597606, 17.75654030759267, 17.02006417884679,
                13.503086210483977, 2.638760895116123)),
        },
        "result_pols": {
            "age": (17100.0, 62.0, (
                33.0, 40.0, 47.0, 55.0, 62.0)),
            "policy_year": (5580.0, 30.0, (
                1.0, 8.0, 15.0, 23.0, 30.0)),
            "pols_if": (222.99013011386944, 1.0, (
                1.0, 0.7552489669779195, 0.5978379599700271, 0.47079065258588726,
                0.37738099346961806)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.019894809919196517, 0.00011536229670654795, (
                2.1884840262109684e-05, 3.120173617655865e-05, 4.662926376432599e-05,
                7.593023893488242e-05, 0.00011497626473795)),
            "pols_lapse": (0.6028391728759226, 0.005142900277808656, (
                0.005142900277808656, 0.0019145137489209217, 0.0015154300842705006,
                0.001193284704398163, 0.0)),
            "pols_maturity": (0.3772660172048801, 0.3772660172048801, (
                0.0, 0.0, 0.0, 0.0, 0.3772660172048801)),
            "mort_rate": (0.47167096260307073, 0.0036499070888351, (
                0.000262586475, 0.0004956455226917, 0.0009355565025363, 0.0019336727412159,
                0.0036499070888351)),
            "mort_rate_mth": (0.03934259917552341, 0.00030466893332614653, (
                2.1884840262109684e-05, 4.1313179548474466e-05, 7.799649217099525e-05,
                0.0001612823842568334, 0.00030466893332614653)),
            "mort_rate_tar": (1.5918894987853895, 0.012318436424818462, (
                0.0008862293531249998, 0.0016728036390844874, 0.0031575031960601255,
                0.006526145501603775, 0.012318436424818462)),
            "lapse_rate": (11.040000000000003, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.9341565982729434, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (84892444.73721237, 400000.0, (
                400000.0, 335576.2881558108, 256343.24864497987, 143255.79846650484,
                19813.304590389318)),
            "benefit_paid_pp": (84469615.86043899, 388000.0, (
                388000.0, 335576.2881558108, 256343.24864497987, 143255.79846650484,
                19813.304590389318)),
            "suicide_factor": (358.91999999999996, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (297519.28534598823, 826.4424592944118, (
                826.4424592944118, 826.4424592944118, 826.4424592944118, 826.4424592944118,
                826.4424592944118)),
            "prem_rebate_pp": (123041.35813453243, 341.7815503737013, (
                341.7815503737013, 341.7815503737013, 341.7815503737013, 341.7815503737013,
                341.7815503737013)),
            "prem_paid_pp": (174477.92721145577, 484.66090892071054, (
                484.66090892071054, 484.66090892071054, 484.66090892071054,
                484.66090892071054, 484.66090892071054)),
            "prem_inst_pp": (14539.827267621316, 121.16522723017763, (
                121.16522723017763, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (314433.6276084484, 2009.9387665423055, (
                0.0, 1694.5139003589884, 1878.987656763211, 196.45492960653883,
                -422.00108699772545)),
            "res_zill_pp": (197165.05976722162, 1621.013521422233, (
                -601.7784897774843, 1218.8784167751273, 1536.7326335118184,
                16.826735145940944, -445.8851325298116)),
        },
    },
    6: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (167.21659067475736, 1.0, (
                1.0, 0.8096491871650897, 0.6850835116097149, 0.5747769998939112,
                0.4892806633606785)),
            "prem_gross": (23223.779102225613, 1213.5963943962622, (
                1213.5963943962622, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (12962.871475247917, 677.3959575715826, (
                677.3959575715826, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (10260.9076269777, 536.2004368246796, (
                536.2004368246796, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10616.02917408297, 72.24289787688222, (
                25.24661094006575, 30.305459628932173, 40.39198075948396, 53.39822503075011,
                71.66306144466124)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1537.5785811475207, 168.1304594191563, (
                168.1304594191563, 4.419833417062926, 4.14418104400159, 3.8587780055734706,
                3.6535265112340722)),
            "commissions": (687.3964697601515, 571.1041855982411, (
                571.1041855982411, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (121.86725025727719, 607.2258828988128, (
                -87.08529838588049, -34.7252930459951, -44.53616180348555,
                -57.25700303632358, -75.31658795589532)),
            "liability_cf": (-121.86725025727719, 607.2258828988128, (
                87.08529838588049, 34.7252930459951, 44.53616180348555, 57.25700303632358,
                75.31658795589532)),
        },
        "result_pols": {
            "age": (13080.0, 64.0, (
                45.0, 49.0, 54.0, 59.0, 64.0)),
            "policy_year": (2520.0, 20.0, (
                1.0, 5.0, 10.0, 15.0, 20.0)),
            "pols_if": (167.21659067475736, 1.0, (
                1.0, 0.8096491871650897, 0.6850835116097149, 0.5747769998939112,
                0.4892806633606785)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05322244151449886, 0.0003612144893844111, (
                0.00013013716979415335, 0.00015152729814466086, 0.00020195990379741978,
                0.00026699112515375054, 0.0003583153072233062)),
            "pols_lapse": (0.4578552104320435, 0.005142343534688798, (
                0.005142343534688798, 0.0020521159205497417, 0.001736208028294406,
                0.001456410801364542, 0.0)),
            "pols_maturity": (0.4889223480534552, 0.4889223480534552, (
                0.0, 0.0, 0.0, 0.0, 0.4889223480534552)),
            "mort_rate": (1.013511612399565, 0.008752659694381, (
                0.0015605287671839, 0.0022435112709073, 0.0035318223583853,
                0.0055599315826683, 0.008752659694381)),
            "mort_rate_mth": (0.08466605223951928, 0.0007323308155327002, (
                0.00013013716979415335, 0.00018715179431627593, 0.00029479603635895746,
                0.0004645125417388485, 0.0007323308155327002)),
            "mort_rate_tar": (1.7103008459242575, 0.014770113234267938, (
                0.002633392294622775, 0.0037859252696560127, 0.005959950229775138,
                0.009382384545752699, 0.014770113234267938)),
            "lapse_rate": (7.440000000000003, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.6299507646125408, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (48000000.0, 200000.0, (
                200000.0, 200000.0, 200000.0, 200000.0, 200000.0)),
            "benefit_paid_pp": (47784000.0, 200000.0, (
                194000.0, 200000.0, 200000.0, 200000.0, 200000.0)),
            "suicide_factor": (238.92, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (349515.7615861235, 2427.1927887925244, (
                2427.1927887925244, 2427.1927887925244, 2427.1927887925244, 0.0, 0.0)),
            "prem_rebate_pp": (154425.72580550777, 1072.4008736493593, (
                1072.4008736493593, 1072.4008736493593, 1072.4008736493593, 0.0, 0.0)),
            "prem_paid_pp": (195090.03578061576, 1354.7919151431652, (
                1354.7919151431652, 1354.7919151431652, 1354.7919151431652, 0.0, 0.0)),
            "prem_inst_pp": (16257.502981717982, 677.3959575715826, (
                677.3959575715826, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (2148884.689700707, 16114.257804089953, (
                -3.637978807091713e-12, 6213.314497993528, 12949.360922392516,
                13375.608939049303, 2924.774897874839)),
            "res_zill_pp": (2091936.2190809306, 16114.257804089953, (
                -713.880231997805, 5726.119979045313, 12760.281144989984,
                13375.608939049303, 2924.774897874839)),
        },
    },
    7: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (97.6208058728869, 1.0, (
                1.0, 0.881536372231638, 0.8053513479519971, 0.7386178043767009,
                0.6948117691927658)),
            "prem_gross": (6676.929360239725, 6676.929360239725, (
                6676.929360239725, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (3728.9820558146193, 3728.9820558146193, (
                3728.9820558146193, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (2947.9473044251054, 2947.9473044251054, (
                2947.9473044251054, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3010.0664560519635, 32.44025158747303, (
                19.880273514580217, 21.017853885508003, 23.741438525259237,
                28.6025336228028, 32.274878093779776)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (418.47494444085225, 147.80534629397374, (
                147.80534629397374, 2.3470458306835313, 2.238699094119627,
                2.1926055484522466, 2.1565981501184357)),
            "commissions": (133.5385872047945, 133.5385872047945, (
                133.5385872047945, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (166.90206811700955, 3427.757848801271, (
                3427.757848801271, -23.364899716191534, -25.980137619378866,
                -30.795139171255045, -34.43147624389821)),
            "liability_cf": (-166.90206811700955, 3427.757848801271, (
                -3427.757848801271, 23.364899716191534, 25.980137619378866,
                30.795139171255045, 34.43147624389821)),
        },
        "result_pols": {
            "age": (6540.0, 59.0, (
                50.0, 52.0, 54.0, 57.0, 59.0)),
            "policy_year": (660.0, 10.0, (
                1.0, 3.0, 5.0, 8.0, 10.0)),
            "pols_if": (97.6208058728869, 1.0, (
                1.0, 0.881536372231638, 0.8053513479519971, 0.7386178043767009,
                0.6948117691927658)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.030324459378836738, 0.00032440251587473025, (
                0.0002049512733461878, 0.000216678906036165, 0.00023741438525259236,
                0.000286025336228028, 0.00032274878093779775)),
            "pols_lapse": (0.27518652020933587, 0.005141958764794228, (
                0.005141958764794228, 0.0029930085637874526, 0.002041002961268979,
                0.0018717069530081265, 0.0)),
            "pols_maturity": (0.694489020411828, 0.694489020411828, (
                0.0, 0.0, 0.0, 0.0, 0.694489020411828)),
            "mort_rate": (0.4587132936477768, 0.0055599315826683, (
                0.0024566448416435, 0.0029455785812516, 0.0035318223583853,
                0.0046370439170729, 0.0055599315826683)),
            "mort_rate_mth": (0.038297764897108344, 0.0004645125417388485, (
                0.0002049512733461878, 0.00024579689830339646, 0.00029479603635895746,
                0.0003872440313964498, 0.0004645125417388485)),
            "mort_rate_tar": (0.774078683030618, 0.009382384545752699, (
                0.0041455881702733505, 0.004970663855862076, 0.005959950229775138,
                0.007825011610060462, 0.009382384545752699)),
            "lapse_rate": (3.8400000000000016, 0.06, (
                0.06, 0.04, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.3257449309521383, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (12000000.0, 100000.0, (
                100000.0, 100000.0, 100000.0, 100000.0, 100000.0)),
            "benefit_paid_pp": (11892000.0, 100000.0, (
                97000.0, 97000.0, 100000.0, 100000.0, 100000.0)),
            "suicide_factor": (118.91999999999999, 1.0, (
                0.97, 0.97, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (80123.1523228767, 6676.929360239725, (
                6676.929360239725, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate_pp": (35375.36765310126, 2947.9473044251054, (
                2947.9473044251054, 0.0, 0.0, 0.0, 0.0)),
            "prem_paid_pp": (44747.78466977543, 3728.9820558146193, (
                3728.9820558146193, 0.0, 0.0, 0.0, 0.0)),
            "prem_inst_pp": (3728.9820558146193, 3728.9820558146193, (
                3728.9820558146193, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (383258.77505803667, 5563.358129560278, (
                0.0, 5188.603049719299, 4293.872952106717, 2503.9141144005916,
                928.9489649260098)),
            "res_zill_pp": (381255.69624996476, 5563.358129560278, (
                -166.92323400599312, 5188.603049719299, 4293.872952106717,
                2503.9141144005916, 928.9489649260098)),
        },
    },
    8: {"rows": 216, "months": (0, 53, 107, 161, 215),
        "result_cf": {
            "pols_if": (165.19618615764563, 1.0, (
                1.0, 0.8714270391250588, 0.7562387314573408, 0.6547022180316066,
                0.580779549144486)),
            "prem_gross": (7676.605737979094, 549.9138829710478, (
                549.9138829710478, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (4457.653717819938, 319.32415817306435, (
                319.32415817306435, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (3218.9520201591563, 230.58972479798345, (
                230.58972479798345, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2746.099106590482, 20.259234095926075, (
                7.430666369062644, 9.310372863301383, 11.61785445085395, 15.8387902053562,
                20.207601463634703)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (862.958042501064, 13.342109189140368, (
                13.342109189140368, 3.5527447340150333, 3.3420663557110974,
                3.202374721994943, 3.0832977612677683)),
            "commissions": (44.57653717819939, 3.1932415817306437, (
                3.1932415817306437, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (804.0200315501932, 295.35814103313066, (
                295.35814103313066, -12.863117597316418, -14.959920806565046,
                -19.041164927351144, -23.29089922490247)),
            "liability_cf": (-804.0200315501932, 295.35814103313066, (
                -295.35814103313066, 12.863117597316418, 14.959920806565046,
                19.041164927351144, 23.29089922490247)),
        },
        "result_pols": {
            "age": (10908.0, 59.0, (
                42.0, 46.0, 50.0, 55.0, 59.0)),
            "policy_year": (4644.0, 30.0, (
                13.0, 17.0, 21.0, 26.0, 30.0)),
            "pols_if": (165.19618615764563, 1.0, (
                1.0, 0.8714270391250588, 0.7562387314573408, 0.6547022180316066,
                0.580779549144486)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01830732737726988, 0.00013506156063950716, (
                4.953777579375096e-05, 6.206915242200922e-05, 7.7452363005693e-05,
                0.00010559193470237468, 0.00013471734309089802)),
            "pols_lapse": (0.4010478408213351, 0.002534923033166829, (
                0.002534923033166829, 0.00220895255927498, 0.001916905602405071,
                0.0016594342696091295, 0.0)),
            "pols_maturity": (0.5806448318013951, 0.5806448318013951, (
                0.0, 0.0, 0.0, 0.0, 0.5806448318013951)),
            "mort_rate": (0.30944477919983643, 0.0027799657913341, (
                0.0005942913728454, 0.0008543895000332, 0.0012283224208217,
                0.0019336727412159, 0.0027799657913341)),
            "mort_rate_mth": (0.025807617171048403, 0.00023195951594601194, (
                4.953777579375096e-05, 7.122702146622473e-05, 0.00010241787385900647,
                0.0001612823842568334, 0.00023195951594601194)),
            "mort_rate_tar": (1.0443761297994656, 0.009382384545752699, (
                0.0020057333833533374, 0.0028835645626120497, 0.0041455881702733505,
                0.006526145501603775, 0.009382384545752699)),
            "lapse_rate": (6.120000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.5171499172226843, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (32400000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
            "benefit_paid_pp": (32400000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
            "suicide_factor": (216.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (118781.39872174636, 549.9138829710478, (
                549.9138829710478, 549.9138829710478, 549.9138829710478, 549.9138829710478,
                549.9138829710478)),
            "prem_rebate_pp": (49807.38055636441, 230.58972479798345, (
                230.58972479798345, 230.58972479798345, 230.58972479798345,
                230.58972479798345, 230.58972479798345)),
            "prem_paid_pp": (68974.01816538192, 319.32415817306435, (
                319.32415817306435, 319.32415817306435, 319.32415817306435,
                319.32415817306435, 319.32415817306435)),
            "prem_inst_pp": (5747.8348471151585, 319.32415817306435, (
                319.32415817306435, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (801371.1970383513, 4574.60657017072, (
                3746.1645702058513, 4423.723078292874, 4535.425872936958,
                3416.0519167695256, 932.243997793048)),
            "res_zill_pp": (770598.0594196481, 4408.733483311048, (
                3484.743249171037, 4216.159597847444, 4383.720837901808, 3337.5723462757373,
                916.0052585665196)),
        },
    },
    9: {"rows": 336, "months": (0, 83, 167, 251, 335),
        "result_cf": {
            "pols_if": (212.51234751284142, 1.0, (
                1.0, 0.7654959606719945, 0.6133327635080386, 0.4877609893440118,
                0.39329098034553595)),
            "prem_gross": (18817.49976521999, 1046.0356501133417, (
                1046.0356501133417, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (10841.058664601254, 602.6376505715596, (
                602.6376505715596, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (7976.4411006187365, 443.3979995417821, (
                443.3979995417821, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (8332.444824437567, 51.414908270889754, (
                7.755399949367581, 12.598926599233778, 22.25308832780766, 33.56923872236315,
                51.15280601851515)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2193.9230543544354, 169.53411460511427, (
                169.53411460511427, 5.1856265290725085, 5.573833654336083,
                5.103482738402461, 4.744793538387843)),
            "commissions": (688.1641742037685, 585.7799640634714, (
                585.7799640634714, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-373.4733883945173, 530.7784400237609, (
                -160.43182804639366, -17.784553128306285, -27.826921982143745,
                -38.672721460765615, -55.897599556902996)),
            "liability_cf": (373.4733883945173, 530.7784400237609, (
                160.43182804639366, 17.784553128306285, 27.826921982143745,
                38.672721460765615, 55.897599556902996)),
        },
        "result_pols": {
            "age": (15288.0, 59.0, (
                32.0, 38.0, 45.0, 52.0, 59.0)),
            "policy_year": (4872.0, 28.0, (
                1.0, 7.0, 14.0, 21.0, 28.0)),
            "pols_if": (212.51234751284142, 1.0, (
                1.0, 0.7654959606719945, 0.6133327635080386, 0.4877609893440118,
                0.39329098034553595)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.031148310046796072, 0.00018362467239603484, (
                3.997628839880196e-05, 5.2759324117394376e-05, 7.981738998496291e-05,
                0.00011989013829415412, 0.0001826885929232684)),
            "pols_lapse": (0.57574339820059, 0.005142807233258742, (
                0.005142807233258742, 0.0019404357265476527, 0.0015546260309878368,
                0.0012361938925912533, 0.0)),
            "pols_maturity": (0.3931082917526127, 0.3931082917526127, (
                0.0, 0.0, 0.0, 0.0, 0.3931082917526127)),
            "mort_rate": (0.7084440104869536, 0.0055599315826683, (
                0.00047961, 0.0008267476035807, 0.0015605287671839, 0.0029455785812516,
                0.0055599315826683)),
            "mort_rate_mth": (0.05912204023034828, 0.0004645125417388485, (
                3.997628839880196e-05, 6.8921753775264e-05, 0.00013013716979415335,
                0.00024579689830339646, 0.0004645125417388485)),
            "mort_rate_tar": (1.195499267696722, 0.009382384545752699, (
                0.000809341875, 0.0013951365810423752, 0.002633392294622775,
                0.004970663855862076, 0.009382384545752699)),
            "lapse_rate": (10.320000000000002, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.8733154315408629, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (86400000.0, 280000.0, (
                200000.0, 240000.0, 280000.0, 280000.0, 280000.0)),
            "benefit_paid_pp": (86097600.0, 280000.0, (
                194000.0, 238800.0, 278800.0, 280000.0, 280000.0)),
            "suicide_factor": (334.5857142857143, 1.0, (
                0.97, 0.995, 0.9957142857142857, 1.0, 1.0)),
            "prem_gross_pp": (351467.97843808273, 1046.0356501133417, (
                1046.0356501133417, 1046.0356501133417, 1046.0356501133417,
                1046.0356501133417, 1046.0356501133417)),
            "prem_rebate_pp": (148981.72784603876, 443.3979995417821, (
                443.3979995417821, 443.3979995417821, 443.3979995417821, 443.3979995417821,
                443.3979995417821)),
            "prem_paid_pp": (202486.25059204406, 602.6376505715596, (
                602.6376505715596, 602.6376505715596, 602.6376505715596, 602.6376505715596,
                602.6376505715596)),
            "prem_inst_pp": (16873.854216003667, 602.6376505715596, (
                602.6376505715596, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1820985.607062356, 8274.423208015402, (
                0.0, 4214.852528128486, 7670.318653154405, 7815.36845280466,
                1714.2611027092635)),
            "res_zill_pp": (1687813.7305556738, 7961.648454003501, (
                -732.2249550793392, 3623.7738698004455, 7253.2067613472445,
                7583.5847562361805, 1683.6408992561396)),
        },
    },
    10: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (178.3194863775903, 1.0, (
                1.0, 0.7966866372618302, 0.6625156775800701, 0.544898059743411,
                0.4526385261014927)),
            "prem_gross": (38411.8461630997, 215.41025573482685, (
                215.41025573482685, 171.6144722730901, 142.712671535855, 117.37663039873912,
                97.50298066295764)),
            "premiums": (21428.39068644404, 120.16853077441895, (
                120.16853077441895, 95.73666268736659, 79.61353558981568, 65.47959926119727,
                54.39290665351486)),
            "prem_rebate": (16983.455476655658, 95.2417249604079, (
                95.2417249604079, 75.87780958572348, 63.09913594603931, 51.89703113754186,
                43.110074009442776)),
            "claims_death": (18153.75150048639, 116.72569173977925, (
                36.78114091559215, 47.56540604259216, 62.286772284054805, 88.35856737649854,
                115.63692581241119)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2542.53543470982, 281.93811919389873, (
                281.93811919389873, 9.508785886740437, 8.497333567233149, 7.64823212092157,
                6.873518654176072)),
            "commissions": (1283.4801596834695, 1083.2058574094149, (
                1083.2058574094149, 0.9573666268736659, 0.7961353558981569,
                0.6547959926119726, 0.5439290665351486)),
            "net_cf": (-551.3764084356367, 1281.7565867444869, (
                -1281.7565867444869, 37.705104131160326, 8.033294382629572,
                -31.18199622883482, -68.66146687960754)),
            "liability_cf": (551.3764084356367, 1281.7565867444869, (
                1281.7565867444869, -37.705104131160326, -8.033294382629572,
                31.18199622883482, 68.66146687960754)),
        },
        "result_pols": {
            "age": (12804.0, 59.0, (
                38.0, 43.0, 48.0, 54.0, 59.0)),
            "policy_year": (3036.0, 22.0, (
                1.0, 6.0, 11.0, 17.0, 22.0)),
            "pols_if": (178.3194863775903, 1.0, (
                1.0, 0.7966866372618302, 0.6625156775800701, 0.544898059743411,
                0.4526385261014927)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06065071375405682, 0.0003890856391325975, (
                0.00012639567324945755, 0.0001585513534753072, 0.00020762257428018268,
                0.0002945285579216618, 0.00038545641937470397)),
            "pols_lapse": (0.48709621656382496, 0.005142362777253538, (
                0.005142362777253538, 0.0020192374200639655, 0.0016789831167753006,
                0.00138059642682234, 0.0)),
            "pols_maturity": (0.452253069682118, 0.452253069682118, (
                0.0, 0.0, 0.0, 0.0, 0.452253069682118)),
            "mort_rate": (1.2170451248148528, 0.010171193852816446, (
                0.0015156941159392393, 0.002385549072282946, 0.0037541466767432477,
                0.006466997679345256, 0.010171193852816446)),
            "mort_rate_mth": (0.1017025319050271, 0.0008515766934259483, (
                0.00012639567324945755, 0.00019901344651673814, 0.0003133851489198758,
                0.0005405204747110925, 0.0008515766934259483)),
            "mort_rate_tar": (2.0545354624152385, 0.01717476625892402, (
                0.002557974313094408, 0.004026210054500393, 0.006336599528327658,
                0.010917447459330602, 0.01717476625892402)),
            "lapse_rate": (8.160000000000002, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.6907919313446214, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (79200000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (78876000.0, 300000.0, (
                291000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (262.91999999999996, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (682419.6901679316, 2584.9230688179223, (
                2584.9230688179223, 2584.9230688179223, 2584.9230688179223,
                2584.9230688179223, 2584.9230688179223)),
            "prem_rebate_pp": (301725.7846745722, 1142.9006995248947, (
                1142.9006995248947, 1142.9006995248947, 1142.9006995248947,
                1142.9006995248947, 1142.9006995248947)),
            "prem_paid_pp": (380693.9054933592, 1442.0223692930276, (
                1442.0223692930276, 1442.0223692930276, 1442.0223692930276,
                1442.0223692930276, 1442.0223692930276)),
            "prem_inst_pp": (31724.492124446602, 120.16853077441895, (
                120.16853077441895, 120.16853077441895, 120.16853077441895,
                120.16853077441895, 120.16853077441895)),
            "res_pp": (2048203.4151488515, 11829.60307741359, (
                0.0, 6559.485265319581, 10911.561408244983, 10867.344767810322,
                2924.462007091729)),
            "res_zill_pp": (1853872.6246316324, 11233.356019323604, (
                -1354.0073217617687, 5487.732149787777, 10132.992854085489,
                10459.79451113523, 2852.675801065789)),
        },
    },
    11: {"rows": 216, "months": (0, 53, 107, 161, 215),
        "result_cf": {
            "pols_if": (149.0690528845907, 1.0, (
                1.0, 0.8101319657266363, 0.6811243736611312, 0.5620741594878593,
                0.463918249579447)),
            "prem_gross": (60500.27296103188, 4774.88864406461, (
                4774.88864406461, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (33152.511856943296, 2616.509722028797, (
                2616.509722028797, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (27347.76110408859, 2158.378922035813, (
                2158.378922035813, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (31074.283352316914, 213.1293781702707, (
                92.66873385767622, 111.3715395782204, 134.7963933288768, 175.55292086994433,
                208.9436103365184)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2539.56232286737, 514.5808044038516, (
                514.5808044038516, 5.592077124244026, 5.122582406012358, 4.7199457928714414,
                4.268928286463959)),
            "commissions": (2024.3199332124045, 1718.9599118632595, (
                1718.9599118632595, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2485.65375145339, 2249.304278059344, (
                290.3002719040096, -116.96361670246444, -139.91897573488916,
                -180.27286666281577, -213.21253862298235)),
            "liability_cf": (2485.65375145339, 2249.304278059344, (
                -290.3002719040096, 116.96361670246444, 139.91897573488916,
                180.27286666281577, 213.21253862298235)),
        },
        "result_pols": {
            "age": (10908.0, 59.0, (
                42.0, 46.0, 50.0, 55.0, 59.0)),
            "policy_year": (2052.0, 18.0, (
                1.0, 5.0, 9.0, 14.0, 18.0)),
            "pols_if": (149.0690528845907, 1.0, (
                1.0, 0.8101319657266363, 0.6811243736611312, 0.5620741594878593,
                0.463918249579447)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1247130655403608, 0.0008525175126810828, (
                0.0003821391086914483, 0.0004454861583128816, 0.0005391855733155072,
                0.0007022116834797773, 0.0008357744413460736)),
            "pols_lapse": (0.4122044593215386, 0.0051410474854834045, (
                0.0051410474854834045, 0.0020525945876719858, 0.0017253165376597986,
                0.001423105178128294, 0.0)),
            "pols_maturity": (0.4630824751381009, 0.4630824751381009, (
                0.0, 0.0, 0.0, 0.0, 0.4630824751381009)),
            "mort_rate": (2.3827247998388166, 0.021405736593273026, (
                0.004576043570909826, 0.006578799150255675, 0.00945808264032765,
                0.014889280107362674, 0.021405736593273026)),
            "mort_rate_mth": (0.19978949590643635, 0.0018015554294398273, (
                0.0003821391086914483, 0.0005498933225197566, 0.0007916110392839348,
                0.0012493221252505293, 0.0018015554294398273)),
            "mort_rate_tar": (4.020848099727992, 0.036122180501148134, (
                0.007722073525910231, 0.011101723566056352, 0.01596051445555291,
                0.025125660181174417, 0.036122180501148134)),
            "lapse_rate": (6.720000000000002, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.5691095978804603, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (54000000.0, 250000.0, (
                250000.0, 250000.0, 250000.0, 250000.0, 250000.0)),
            "benefit_paid_pp": (53730000.0, 250000.0, (
                242500.0, 250000.0, 250000.0, 250000.0, 250000.0)),
            "suicide_factor": (214.92, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (1031375.9471179558, 4774.88864406461, (
                4774.88864406461, 4774.88864406461, 4774.88864406461, 4774.88864406461,
                4774.88864406461)),
            "prem_rebate_pp": (466209.8471597355, 2158.378922035813, (
                2158.378922035813, 2158.378922035813, 2158.378922035813, 2158.378922035813,
                2158.378922035813)),
            "prem_paid_pp": (565166.0999582203, 2616.509722028797, (
                2616.509722028797, 2616.509722028797, 2616.509722028797, 2616.509722028797,
                2616.509722028797)),
            "prem_inst_pp": (47097.17499651835, 2616.509722028797, (
                2616.509722028797, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (2264636.040144702, 15894.906864847555, (
                -7.275957614183426e-12, 8900.537139760032, 14671.450131508565,
                14613.604475526437, 4624.375943341278)),
            "res_zill_pp": (2008798.061176569, 14982.119252329256, (
                -2148.6998898290817, 7189.452818263324, 13409.366399972814,
                13943.433870188306, 4479.989575551524)),
        },
    },
    12: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (198.653976260371, 1.0, (
                1.0, 0.7845069240745111, 0.645372578965919, 0.5289512513331456,
                0.4429075878276747)),
            "prem_gross": (23291.110750834087, 1385.42306596689, (
                1385.42306596689, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (23291.110750834087, 1385.42306596689, (
                1385.42306596689, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5406.178894308302, 33.84753784177575, (
                8.361709744660995, 11.6588184340345, 16.536312059671683, 23.37094511706298,
                33.75307799564335)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2723.5663214137444, 222.24775882430495, (
                222.24775882430495, 6.63583229861669, 6.152443842868689, 5.685520586602598,
                5.371045532525761)),
            "commissions": (911.768409832117, 692.711532983445, (
                692.711532983445, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (14249.597125279925, 1233.9749736474428, (
                462.10206441447883, -18.29465073265119, -22.688755902540372,
                -29.05646570366558, -39.124123528169115)),
            "liability_cf": (-14249.597125279925, 1233.9749736474428, (
                -462.10206441447883, 18.29465073265119, 22.688755902540372,
                29.05646570366558, 39.124123528169115)),
        },
        "result_pols": {
            "age": (14400.0, 60.0, (
                36.0, 42.0, 48.0, 54.0, 60.0)),
            "policy_year": (3900.0, 25.0, (
                1.0, 7.0, 13.0, 19.0, 25.0)),
            "pols_if": (198.653976260371, 1.0, (
                1.0, 0.7845069240745111, 0.645372578965919, 0.5289512513331456,
                0.4429075878276747)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.018052073329221735, 0.00011282512613925249, (
                2.8734397747975926e-05, 3.886272811344833e-05, 5.5121040198905615e-05,
                7.790315039020993e-05, 0.00011251025998547784)),
            "pols_lapse": (0.5391528491030895, 0.005142865050446614, (
                0.005142865050446614, 0.001988664671515339, 0.001635911127199212,
                0.0013407196482058618, 0.0)),
            "pols_maturity": (0.4427950775676892, 0.4427950775676892, (
                0.0, 0.0, 0.0, 0.0, 0.4427950775676892)),
            "mort_rate": (0.37749349878185645, 0.0030440625415109, (
                0.0003447582842646, 0.0005942913728454, 0.0010244343702773,
                0.0017659111791926, 0.0030440625415109)),
            "mort_rate_mth": (0.03148313892405774, 0.0002540264901247369, (
                2.8734397747975926e-05, 4.953777579375096e-05, 8.540964087322411e-05,
                0.0001472785066560789, 0.0002540264901247369)),
            "mort_rate_tar": (1.274040558388787, 0.010273711077599288, (
                0.0011635592093930248, 0.0020057333833533374, 0.0034574659996858873,
                0.005959950229775138, 0.010273711077599288)),
            "lapse_rate": (9.240000000000002, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.7820536814427421, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (90000000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (89676000.0, 300000.0, (
                291000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (298.91999999999996, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (415626.91979006695, 1385.42306596689, (
                1385.42306596689, 1385.42306596689, 1385.42306596689, 1385.42306596689,
                1385.42306596689)),
            "prem_rebate_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_paid_pp": (415626.91979006695, 1385.42306596689, (
                1385.42306596689, 1385.42306596689, 1385.42306596689, 1385.42306596689,
                1385.42306596689)),
            "prem_inst_pp": (34635.576649172246, 1385.42306596689, (
                1385.42306596689, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1619304.144480397, 8260.976059984023, (
                0.0, 4676.8708317804085, 7751.430523738394, 7733.381012601992,
                1865.5674538645935)),
            "res_zill_pp": (1478602.7356012054, 7886.988234297085, (
                -865.8894162293061, 4000.2226739501175, 7273.80355118373, 7466.306448131798,
                1825.445437113421)),
        },
    },
    13: {"rows": 60, "months": (0, 14, 29, 44, 59),
        "result_cf": {
            "pols_if": (52.83926019082238, 1.0, (
                1.0, 0.9269083314435176, 0.8732312576354477, 0.8275399077592223,
                0.8104345097727631)),
            "prem_gross": (3049.9655342868136, 679.0917526635249, (
                679.0917526635249, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (1674.6819746463668, 372.87723567097447, (
                372.87723567097447, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (1375.283559640447, 306.2145169925504, (
                306.2145169925504, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1585.374072622183, 29.915415583394633, (
                24.675101300604354, 25.05102960465369, 25.849906426385402,
                27.663042469424422, 29.675308273886586)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (143.906340296247, 29.5408021305349, (
                29.5408021305349, 1.3109371411711739, 1.2688841908970923, 1.236055175388808,
                1.244927012559274)),
            "commissions": (80.92722265610642, 67.90917526635249, (
                67.90917526635249, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-135.52566092816937, 307.8643164329546, (
                250.75215697348276, -26.361966745824862, -27.118790617282496,
                -28.89909764481323, -30.92023528644586)),
            "liability_cf": (135.52566092816937, 307.8643164329546, (
                -250.75215697348276, 26.361966745824862, 27.118790617282496,
                28.89909764481323, 30.92023528644586)),
        },
        "result_pols": {
            "age": (3720.0, 64.0, (
                60.0, 61.0, 62.0, 63.0, 64.0)),
            "policy_year": (180.0, 5.0, (
                1.0, 2.0, 3.0, 4.0, 5.0)),
            "pols_if": (52.83926019082238, 1.0, (
                1.0, 0.9269083314435176, 0.8732312576354477, 0.8275399077592223,
                0.8104345097727631)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03225996533032301, 0.0005983083116678926, (
                0.0005087649752701928, 0.0005165160743227565, 0.0005329877613687712,
                0.0005532608493884884, 0.0005935061654777317)),
            "pols_lapse": (0.15789903106239167, 0.00514039624702675, (
                0.00514039624702675, 0.003146075888035599, 0.0029637297510956852,
                0.0020964513529102245, 0.0)),
            "pols_maturity": (0.8098410036072854, 0.8098410036072854, (
                0.0, 0.0, 0.0, 0.0, 0.8098410036072854)),
            "mort_rate": (0.44160470934636953, 0.008752659694381, (
                0.0060881250830218, 0.0066664969659089, 0.0072998141776702,
                0.0079932965245489, 0.008752659694381)),
            "mort_rate_mth": (0.036927186147194035, 0.0007323308155327002, (
                0.0005087649752701928, 0.0005572461232691284, 0.0006103626693483299,
                0.0006685609288458183, 0.0007323308155327002)),
            "mort_rate_tar": (0.7452079470219972, 0.014770113234267938, (
                0.010273711077599288, 0.011249713629971212, 0.012318436424818462,
                0.013488687885176213, 0.014770113234267938)),
            "lapse_rate": (2.04, 0.06, (
                0.06, 0.04, 0.04, 0.03, 0.0)),
            "lapse_rate_mth": (0.17364201412193703, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.003396053198917559,
                0.002535048613836688, 0.0)),
            "benefit_pp": (3000000.0, 50000.0, (
                50000.0, 50000.0, 50000.0, 50000.0, 50000.0)),
            "benefit_paid_pp": (2946000.0, 50000.0, (
                48500.0, 48500.0, 48500.0, 50000.0, 50000.0)),
            "suicide_factor": (58.92, 1.0, (
                0.97, 0.97, 0.97, 1.0, 1.0)),
            "prem_gross_pp": (40745.50515981149, 679.0917526635249, (
                679.0917526635249, 679.0917526635249, 679.0917526635249, 679.0917526635249,
                679.0917526635249)),
            "prem_rebate_pp": (18372.871019553022, 306.2145169925504, (
                306.2145169925504, 306.2145169925504, 306.2145169925504, 306.2145169925504,
                306.2145169925504)),
            "prem_paid_pp": (22372.63414025847, 372.87723567097447, (
                372.87723567097447, 372.87723567097447, 372.87723567097447,
                372.87723567097447, 372.87723567097447)),
            "prem_inst_pp": (1864.3861783548723, 372.87723567097447, (
                372.87723567097447, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (6731.886721138633, 171.33047581757933, (
                0.0, 105.95633521987747, 164.93905857382015, 171.33047581757933,
                118.76469048360912)),
            "res_zill_pp": (3634.776351107117, 136.3260362648574, (
                -84.88646908294061, 37.40190539671511, 112.99999724193333,
                136.3260362648574, 101.0565594383612)),
        },
    },
    14: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (262.10691734587704, 1.0, (
                1.0, 0.70028698162481, 0.5137533468827019, 0.3740431125759157,
                0.2747868839242774)),
            "prem_gross": (5354.788838724802, 241.4592833384422, (
                241.4592833384422, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (3226.137565062363, 145.47368493370746, (
                145.47368493370746, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (2128.651273662439, 95.98559840473473, (
                95.98559840473473, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2017.6469267417567, 10.686390685995335, (
                1.0881978062805553, 1.7781692331057322, 3.233572317867715,
                5.837315506419354, 10.64095807057055)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1061.1659998969885, 55.158871849220986, (
                55.158871849220986, 2.0967148421896624, 1.8791879699503438,
                1.6751994772916856, 1.5137110685733264)),
            "commissions": (223.97406547204034, 193.16742667075377, (
                193.16742667075377, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-76.64942704842258, 127.73828020098581, (
                -103.94081139254786, -3.8748840752953946, -5.112760287818059,
                -7.512514983711039, -12.154669139143877)),
            "liability_cf": (76.64942704842258, 127.73828020098581, (
                103.94081139254786, 3.8748840752953946, 5.112760287818059,
                7.512514983711039, 12.154669139143877)),
        },
        "result_pols": {
            "age": (18000.0, 57.0, (
                18.0, 27.0, 37.0, 47.0, 57.0)),
            "policy_year": (9840.0, 40.0, (
                1.0, 10.0, 20.0, 30.0, 40.0)),
            "pols_if": (262.10691734587704, 1.0, (
                1.0, 0.70028698162481, 0.5137533468827019, 0.3740431125759157,
                0.2747868839242774)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.02018876249689859, 0.00010686390685995335, (
                1.121853408536655e-05, 1.7781692331057323e-05, 3.233572317867715e-05,
                5.837315506419354e-05, 0.00010640958070570549)),
            "pols_lapse": (0.7051307631595302, 0.005142955134758191, (
                0.005142955134758191, 0.0017752164646013572, 0.0013023077372387312,
                0.0009480694952649046, 0.0)),
            "pols_maturity": (0.27468047434357173, 0.27468047434357173, (
                0.0, 0.0, 0.0, 0.0, 0.27468047434357173)),
            "mort_rate": (0.6243725035355292, 0.0046370439170729, (
                0.0001346141028717, 0.0003046615405458, 0.0007550206425395,
                0.0018711130050727, 0.0046370439170729)),
            "mort_rate_mth": (0.05209049543097377, 0.0003872440313964498, (
                1.121853408536655e-05, 2.539200755924398e-05, 6.294017036556632e-05,
                0.00015605996501899533, 0.0003872440313964498)),
            "mort_rate_tar": (1.0536285997161943, 0.007825011610060462, (
                0.00022716129859601144, 0.0005141163496710375, 0.0012740973342853501,
                0.0031575031960601255, 0.007825011610060462)),
            "lapse_rate": (14.640000000000006, 0.06, (
                0.06, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (1.238362431933346, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (48000000.0, 100000.0, (
                100000.0, 100000.0, 100000.0, 100000.0, 100000.0)),
            "benefit_paid_pp": (47892000.0, 100000.0, (
                97000.0, 100000.0, 100000.0, 100000.0, 100000.0)),
            "suicide_factor": (478.91999999999996, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (115900.45600245225, 241.4592833384422, (
                241.4592833384422, 241.4592833384422, 241.4592833384422, 241.4592833384422,
                241.4592833384422)),
            "prem_rebate_pp": (46073.08723427266, 95.98559840473473, (
                95.98559840473473, 95.98559840473473, 95.98559840473473, 95.98559840473473,
                95.98559840473473)),
            "prem_paid_pp": (69827.3687681796, 145.47368493370746, (
                145.47368493370746, 145.47368493370746, 145.47368493370746,
                145.47368493370746, 145.47368493370746)),
            "prem_inst_pp": (5818.947397348298, 145.47368493370746, (
                145.47368493370746, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1011646.9071507603, 3305.4814028392016, (
                0.0, 1506.8365296303837, 2882.116205277753, 3219.576246356531,
                582.7824279489921)),
            "res_zill_pp": (948588.1738207989, 3210.9880258336993, (
                -241.4592833384422, 1312.2539887551054, 2744.200543439087,
                3143.5218200844556, 575.3673055869415)),
        },
    },
    15: {"rows": 288, "months": (0, 71, 143, 215, 287),
        "result_cf": {
            "pols_if": (185.62912975160094, 0.9394080862334082, (
                0.9394080862334082, 0.7644390140358159, 0.6310530464324049,
                0.5175556008386838, 0.4316036257664135)),
            "prem_gross": (20028.24141007787, 1198.1322350787516, (
                1198.1322350787516, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (11510.735900513153, 688.5968393082909, (
                688.5968393082909, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (8517.505509564717, 509.5353957704606, (
                509.5353957704606, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (9589.902227849676, 60.453769610990314, (
                15.71259916808561, 20.754597437613597, 29.544634905411463,
                41.79502859849449, 60.145589168537846)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2064.3974393013823, 27.716964622535443, (
                27.716964622535443, 6.347313802470276, 5.909384117849566, 5.470100108218845,
                5.154587123507591)),
            "commissions": (115.10735900513153, 6.885968393082909, (
                6.885968393082909, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-258.67112564303534, 638.281307124587, (
                638.281307124587, -27.101911240083872, -35.454019023261026,
                -47.265128706713334, -65.30017629204544)),
            "liability_cf": (258.67112564303534, 638.281307124587, (
                -638.281307124587, 27.101911240083872, 35.454019023261026,
                47.265128706713334, 65.30017629204544)),
        },
        "result_pols": {
            "age": (13680.0, 59.0, (
                36.0, 41.0, 47.0, 53.0, 59.0)),
            "policy_year": (3888.0, 25.0, (
                2.0, 7.0, 13.0, 19.0, 25.0)),
            "pols_if": (185.62912975160094, 0.9394080862334082, (
                0.9394080862334082, 0.7644390140358159, 0.6310530464324049,
                0.5175556008386838, 0.4316036257664135)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03200545006408705, 0.0002015125653699677, (
                5.399518614462409e-05, 6.918199145871199e-05, 9.848211635137154e-05,
                0.00013931676199498163, 0.00020048529722845949)),
            "pols_lapse": (0.4759994957001369, 0.0031900964658173555, (
                0.0031900964658173555, 0.00193771468318263, 0.0015995004936633429,
                0.00131167543372514, 0.0)),
            "pols_maturity": (0.43140314046918504, 0.43140314046918504, (
                0.0, 0.0, 0.0, 0.0, 0.43140314046918504)),
            "mort_rate": (0.6819294965674704, 0.0055599315826683, (
                0.0006895165685292, 0.0010854636946948, 0.0018711130050727,
                0.0032254085464705, 0.0055599315826683)),
            "mort_rate_mth": (0.056911932053193226, 0.0004645125417388485, (
                5.747788095067374e-05, 9.050034101931725e-05, 0.00015605996501899533,
                0.0002691822130206356, 0.0004645125417388485)),
            "mort_rate_tar": (1.1507560254575955, 0.009382384545752699, (
                0.0011635592093930248, 0.001831719984797475, 0.0031575031960601255,
                0.005442876922168912, 0.009382384545752699)),
            "lapse_rate": (8.52, 0.04, (
                0.04, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.7203375274608668, 0.003396053198917559, (
                0.003396053198917559, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (86400000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (86184000.0, 300000.0, (
                291000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (287.28, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (367318.6219699468, 1275.411881840093, (
                1275.411881840093, 1275.411881840093, 1275.411881840093, 1275.411881840093,
                1275.411881840093)),
            "prem_rebate_pp": (156211.33789711882, 542.4004788094403, (
                542.4004788094403, 542.4004788094403, 542.4004788094403, 542.4004788094403,
                542.4004788094403)),
            "prem_paid_pp": (211107.28407282796, 733.0114030306527, (
                733.0114030306527, 733.0114030306527, 733.0114030306527, 733.0114030306527,
                733.0114030306527)),
            "prem_inst_pp": (17592.273672735664, 733.0114030306527, (
                733.0114030306527, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1480520.4908111384, 7553.290695039186, (
                777.6920063532234, 4279.375423776721, 7089.847366664706, 7067.386287316792,
                1702.0459371591496)),
            "res_zill_pp": (1360576.431393384, 7209.122130288318, (
                8.980147579794448, 3656.4042151510184, 6650.186472082805, 6821.717434233811,
                1665.2056070299418)),
        },
    },
    16: {"rows": 174, "months": (0, 43, 86, 129, 173),
        "result_cf": {
            "pols_if": (94.55798572485901, 0.6821213576037795, (
                0.6821213576037795, 0.6075654901934832, 0.5397659832856476,
                0.47785264325258914, 0.4316036257664135)),
            "prem_gross": (9758.994656737748, 856.1677094143596, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (5608.740570288066, 492.0611943821015, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (4150.2540864496805, 364.1065150322581, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (7268.302765825059, 60.453769610990314, (
                26.630802880410435, 34.112091496307436, 39.801841350388536,
                50.68803903913987, 60.145589168537846)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (978.5684950876241, 19.820406325794846, (
                5.138102517762021, 4.864076933292934, 4.683329067761655, 4.410987825317502,
                4.321309961255)),
            "commissions": (56.08740570288067, 4.920611943821015, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2694.218096327498, 438.6206539363688, (
                -31.768905398172457, -38.97616842960037, -44.48517041815019,
                -55.09902686445737, -64.46689912979285)),
            "liability_cf": (2694.218096327498, 438.6206539363688, (
                31.768905398172457, 38.97616842960037, 44.48517041815019, 55.09902686445737,
                64.46689912979285)),
        },
        "result_pols": {
            "age": (9090.0, 59.0, (
                45.0, 49.0, 52.0, 56.0, 59.0)),
            "policy_year": (3174.0, 25.0, (
                11.0, 15.0, 18.0, 22.0, 25.0)),
            "pols_if": (94.55798572485901, 0.6821213576037795, (
                0.6821213576037795, 0.6075654901934832, 0.5397659832856476,
                0.47785264325258914, 0.4316036257664135)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.024227675886083527, 0.0002015125653699677, (
                8.876934293470145e-05, 0.00011370697165435813, 0.0001326728045012951,
                0.00016896013013046625, 0.00020048529722845949)),
            "pols_lapse": (0.22649054124851106, 0.0017289857674621031, (
                0.0017289857674621031, 0.0015399198010291213, 0.001367996675715333,
                0.0012109513587519926, 0.0)),
            "pols_maturity": (0.43140314046918504, 0.43140314046918504, (
                0.0, 0.0, 0.0, 0.0, 0.43140314046918504)),
            "mort_rate": (0.5625437304500923, 0.0055599315826683, (
                0.0015605287671839, 0.0022435112709073, 0.0029455785812516,
                0.0042347433032629, 0.0055599315826683)),
            "mort_rate_mth": (0.04695804307356033, 0.0004645125417388485, (
                0.00013013716979415335, 0.00018715179431627593, 0.00024579689830339646,
                0.0003535820770612652, 0.0004645125417388485)),
            "mort_rate_tar": (0.9492925451345233, 0.009382384545752699, (
                0.002633392294622775, 0.0037859252696560127, 0.004970663855862076,
                0.0071461293242560875, 0.009382384545752699)),
            "lapse_rate": (4.860000000000001, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.41067787544154344, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (52200000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (52200000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (174.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (221921.66744017616, 1275.411881840093, (
                1275.411881840093, 1275.411881840093, 1275.411881840093, 1275.411881840093,
                1275.411881840093)),
            "prem_rebate_pp": (94377.68331284262, 542.4004788094403, (
                542.4004788094403, 542.4004788094403, 542.4004788094403, 542.4004788094403,
                542.4004788094403)),
            "prem_paid_pp": (127543.98412733356, 733.0114030306527, (
                733.0114030306527, 733.0114030306527, 733.0114030306527, 733.0114030306527,
                733.0114030306527)),
            "prem_inst_pp": (10262.159642429138, 733.0114030306527, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1061688.495997493, 7553.290695039186, (
                6383.8122128285395, 7489.923875870809, 7354.264232976795, 5279.776278909485,
                1702.0459371591496)),
            "res_zill_pp": (1015147.816866022, 7209.122130288318, (
                5881.969048444648, 7113.612686053921, 7075.396461466944, 5136.223527256019,
                1665.2056070299418)),
        },
    },
    17: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.44411026597595366, 0.44411026597595366, (
                0.44411026597595366,)),
            "prem_gross": (0.0, 0.0, (
                0.0,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "prem_rebate": (0.0, 0.0, (
                0.0,)),
            "claims_death": (30.90468069673105, 30.90468069673105, (
                30.90468069673105,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "expenses": (3.356580895400261, 3.356580895400261, (
                3.356580895400261,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-34.26126159213131, 34.26126159213131, (
                -34.26126159213131,)),
            "liability_cf": (34.26126159213131, 34.26126159213131, (
                34.26126159213131,)),
        },
        "result_pols": {
            "age": (59.0, 59.0, (
                59.0,)),
            "policy_year": (25.0, 25.0, (
                25.0,)),
            "pols_if": (0.44411026597595366, 0.44411026597595366, (
                0.44411026597595366,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.00010301560232243683, 0.00010301560232243683, (
                0.00010301560232243683,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.4440072503736312, 0.4440072503736312, (
                0.4440072503736312,)),
            "mort_rate": (0.0027799657913341, 0.0027799657913341, (
                0.0027799657913341,)),
            "mort_rate_mth": (0.00023195951594601194, 0.00023195951594601194, (
                0.00023195951594601194,)),
            "mort_rate_tar": (0.009382384545752699, 0.009382384545752699, (
                0.009382384545752699,)),
            "lapse_rate": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
            "benefit_pp": (300000.0, 300000.0, (
                300000.0,)),
            "benefit_paid_pp": (300000.0, 300000.0, (
                300000.0,)),
            "suicide_factor": (1.0, 1.0, (
                1.0,)),
            "prem_gross_pp": (1275.411881840093, 1275.411881840093, (
                1275.411881840093,)),
            "prem_rebate_pp": (542.4004788094403, 542.4004788094403, (
                542.4004788094403,)),
            "prem_paid_pp": (733.0114030306527, 733.0114030306527, (
                733.0114030306527,)),
            "prem_inst_pp": (0.0, 0.0, (
                0.0,)),
            "res_pp": (1702.0459371591496, 1702.0459371591496, (
                1702.0459371591496,)),
            "res_zill_pp": (1665.2056070299418, 1665.2056070299418, (
                1665.2056070299418,)),
        },
    },
    18: {"rows": 140, "months": (0, 34, 69, 104, 139),
        "result_cf": {
            "pols_if": (84.58655750305766, 0.7277536808595453, (
                0.7277536808595453, 0.6632417790963655, 0.6015924049108464,
                0.5442338250047364, 0.5045219835499946)),
            "prem_gross": (3808.16204595429, 32.76411794099399, (
                32.76411794099399, 29.859734749870597, 27.084225096086172,
                24.501890816784304, 22.71402839671318)),
            "premiums": (2205.1914873750034, 18.972709959017802, (
                18.972709959017802, 17.290869477480367, 15.68365576446233,
                14.188304069456885, 13.153007004425993)),
            "prem_rebate": (1602.9705585792865, 13.791407981976187, (
                13.791407981976187, 12.568865272390232, 11.400569331623842,
                10.313586747327417, 9.561021392287184)),
            "claims_death": (1741.9430146503423, 18.655922702847413, (
                18.655922702847413, 16.746948748206883, 13.30102923535279,
                7.903173765642904, 2.9294598617741685)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (262.20620376364957, 3.3293508064985744, (
                3.3293508064985744, 2.496669876845446, 1.7602338600760632,
                1.0761400720556908, 0.6492136799827547)),
            "commissions": (22.05191487375003, 0.18972709959017803, (
                0.18972709959017803, 0.17290869477480367, 0.1568365576446233,
                0.14188304069456886, 0.13153007004425993)),
            "net_cf": (178.9903540872615, 9.495050949441953, (
                -3.2022906499183628, -2.125657842346765, 0.46555611138885383,
                5.067107191063721, 9.44280339262481)),
            "liability_cf": (-178.9903540872615, 9.495050949441953, (
                3.2022906499183628, 2.125657842346765, -0.46555611138885383,
                -5.067107191063721, -9.44280339262481)),
        },
        "result_pols": {
            "age": (7512.0, 59.0, (
                48.0, 51.0, 54.0, 57.0, 59.0)),
            "policy_year": (2052.0, 20.0, (
                9.0, 12.0, 15.0, 18.0, 20.0)),
            "pols_if": (84.58655750305766, 0.7277536808595453, (
                0.7277536808595453, 0.6632417790963655, 0.6015924049108464,
                0.5442338250047364, 0.5045219835499946)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.02447706488228405, 0.00023555761147782186, (
                0.00012437281801898275, 0.00014886176665072784, 0.00017734705647137053,
                0.0002107513004171441, 0.00023435678894193347)),
            "pols_lapse": (0.19898898921620856, 0.0018445756687376195, (
                0.0018445756687376195, 0.0016809727809216188, 0.001524616408754245,
                0.0013791249388893088, 0.0)),
            "pols_maturity": (0.5042876267610527, 0.5042876267610527, (
                0.0, 0.0, 0.0, 0.0, 0.5042876267610527)),
            "mort_rate": (0.5020263788231013, 0.0055599315826683, (
                0.0020488687405546, 0.0026900261015997, 0.0035318223583853,
                0.0046370439170729, 0.0055599315826683)),
            "mort_rate_mth": (0.041910783284544006, 0.0004645125417388485, (
                0.00017089960695504391, 0.00022444570191815227, 0.00029479603635895746,
                0.0003872440313964498, 0.0004645125417388485)),
            "mort_rate_tar": (0.8471695142639771, 0.009382384545752699, (
                0.0034574659996858873, 0.0045394190464494374, 0.005959950229775138,
                0.007825011610060462, 0.009382384545752699)),
            "lapse_rate": (3.84, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.32448622257109605, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (11100000.0, 150000.0, (
                150000.0, 112500.0, 75000.0, 37500.0, 12500.0)),
            "benefit_paid_pp": (11100000.0, 150000.0, (
                150000.0, 112500.0, 75000.0, 37500.0, 12500.0)),
            "suicide_factor": (140.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (75635.09411021888, 540.2506722158491, (
                540.2506722158491, 540.2506722158491, 540.2506722158491, 540.2506722158491,
                540.2506722158491)),
            "prem_rebate_pp": (31837.098209320724, 227.40784435229088, (
                227.40784435229088, 227.40784435229088, 227.40784435229088,
                227.40784435229088, 227.40784435229088)),
            "prem_paid_pp": (43797.99590089816, 312.8428278635582, (
                312.8428278635582, 312.8428278635582, 312.8428278635582, 312.8428278635582,
                312.8428278635582)),
            "prem_inst_pp": (3649.8329917415135, 26.07023565529652, (
                26.07023565529652, 26.07023565529652, 26.07023565529652, 26.07023565529652,
                26.07023565529652)),
            "res_pp": (-78310.01357502269, 750.9104435333711, (
                -269.0954305959249, -529.7627737061175, -729.6318457264251,
                -665.5107917461355, -317.03917815051705)),
            "res_zill_pp": (-90518.682451043, 821.0961988401405, (
                -429.9848994415195, -652.6337016274169, -813.2311403544485,
                -708.3037362316949, -331.56178792873663)),
        },
    },
    19: {"rows": 105, "months": (0, 26, 52, 78, 104),
        "result_cf": {
            "pols_if": (59.13015423170783, 0.6543863018188439, (
                0.6543863018188439, 0.6065282054638733, 0.5609597294513737,
                0.5174567460980055, 0.4892806633606785)),
            "prem_gross": (787.3007281134165, 787.3007281134165, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (439.44950156390684, 439.44950156390684, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (347.85122654950965, 347.85122654950965, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (6115.410637626919, 72.24289787688222, (
                46.27585355950937, 51.447927651772474, 57.07933257638044, 63.16725616413593,
                71.66306144466124)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (339.0963548706893, 16.484498065532488, (
                3.3297763260436057, 3.219469634387784, 3.1073534238358054,
                2.9926607754562062, 2.9559302226535786)),
            "commissions": (4.394495015639069, 4.394495015639069, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-6019.45198594934, 372.6943954679675, (
                -49.60562988555298, -54.66739728616026, -60.18668600021624,
                -66.15991693959214, -74.61899166731482)),
            "liability_cf": (6019.45198594934, 372.6943954679675, (
                49.60562988555298, 54.66739728616026, 60.18668600021624, 66.15991693959214,
                74.61899166731482)),
        },
        "result_pols": {
            "age": (6312.0, 64.0, (
                56.0, 58.0, 60.0, 62.0, 64.0)),
            "policy_year": (1692.0, 20.0, (
                12.0, 14.0, 16.0, 18.0, 20.0)),
            "pols_if": (59.13015423170783, 0.6543863018188439, (
                0.6543863018188439, 0.6065282054638733, 0.5609597294513737,
                0.5174567460980055, 0.4892806633606785)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.030577053188134595, 0.0003612144893844111, (
                0.00023137926779754684, 0.00025723963825886236, 0.0002853966628819022,
                0.00031583628082067965, 0.0003583153072233062)),
            "pols_lapse": (0.13488690057725367, 0.001658314529647476, (
                0.001658314529647476, 0.0015369263715256539, 0.001421336690149276,
                0.0013109773465902982, 0.0)),
            "pols_maturity": (0.4889223480534552, 0.4889223480534552, (
                0.0, 0.0, 0.0, 0.0, 0.4889223480534552)),
            "mort_rate": (0.6630118621429677, 0.008752659694381, (
                0.0042347433032629, 0.0050775630891948, 0.0060881250830218,
                0.0072998141776702, 0.008752659694381)),
            "mort_rate_mth": (0.05541992187122391, 0.0007323308155327002, (
                0.0003535820770612652, 0.00042411817940457563, 0.0005087649752701928,
                0.0006103626693483299, 0.0007323308155327002)),
            "mort_rate_tar": (1.1188325173662546, 0.014770113234267938, (
                0.0071461293242560875, 0.008568387713016224, 0.010273711077599288,
                0.012318436424818462, 0.014770113234267938)),
            "lapse_rate": (2.790000000000001, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.23575952108681197, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (21000000.0, 200000.0, (
                200000.0, 200000.0, 200000.0, 200000.0, 200000.0)),
            "benefit_paid_pp": (21000000.0, 200000.0, (
                200000.0, 200000.0, 200000.0, 200000.0, 200000.0)),
            "suicide_factor": (105.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (21844.73509913272, 2427.1927887925244, (
                2427.1927887925244, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate_pp": (9651.607862844234, 1072.4008736493593, (
                1072.4008736493593, 0.0, 0.0, 0.0, 0.0)),
            "prem_paid_pp": (12193.127236288487, 1354.7919151431652, (
                1354.7919151431652, 0.0, 0.0, 0.0, 0.0)),
            "prem_inst_pp": (677.3959575715826, 677.3959575715826, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1123549.7246892313, 16114.257804089953, (
                15153.02457378297, 14826.414929074344, 11743.066081007451,
                7844.927628453559, 2924.774897874839)),
            "res_zill_pp": (1122973.319003601, 16114.257804089953, (
                15088.979497601855, 14826.414929074344, 11743.066081007451,
                7844.927628453559, 2924.774897874839)),
        },
    },
    20: {"rows": 270, "months": (0, 67, 134, 201, 269),
        "result_cf": {
            "pols_if": (154.17249924219112, 0.8001588741415545, (
                0.8001588741415545, 0.6713296490906396, 0.5611926474158313,
                0.4663107541617194, 0.39329098034553595)),
            "prem_gross": (13213.694744625562, 824.0329288987659, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (7612.618131521697, 474.73837838255855, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prem_rebate": (5601.076613103864, 349.2945505162074, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (7755.044122173752, 51.414908270889754, (
                12.026478042887815, 20.311878763791682, 26.85412880343931,
                38.49063737076071, 51.15280601851515)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1495.1863630483604, 18.98233016040397, (
                4.813543778813824, 5.20662891186145, 4.90838453971512, 4.515379802612226,
                4.30181117042682)),
            "commissions": (76.12618131521697, 4.747383783825586, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1713.738535015633, 438.0431807516483, (
                -16.84002182170164, -25.518507675653133, -31.762513343154428,
                -43.00601717337293, -55.45461718894197)),
            "liability_cf": (1713.738535015633, 438.0431807516483, (
                16.84002182170164, 25.518507675653133, 31.762513343154428,
                43.00601717337293, 55.45461718894197)),
        },
        "result_pols": {
            "age": (13026.0, 59.0, (
                37.0, 43.0, 48.0, 54.0, 59.0)),
            "policy_year": (4656.0, 28.0, (
                6.0, 12.0, 17.0, 23.0, 28.0)),
            "pols_if": (154.17249924219112, 0.8001588741415545, (
                0.8001588741415545, 0.6713296490906396, 0.5611926474158313,
                0.4663107541617194, 0.39329098034553595)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.02827668183166036, 0.00018362467239603484, (
                5.0362135857989175e-05, 7.285465840671335e-05, 9.590760286942611e-05,
                0.0001374665620384311, 0.0001826885929232684)),
            "pols_lapse": (0.3787739005572811, 0.002028313974278976, (
                0.002028313974278976, 0.0017016686062538908, 0.0014224075124911338,
                0.001181771946537263, 0.0)),
            "pols_maturity": (0.3931082917526127, 0.3931082917526127, (
                0.0, 0.0, 0.0, 0.0, 0.3931082917526127)),
            "mort_rate": (0.6691251738898831, 0.0055599315826683, (
                0.0007550206425395, 0.0013014981065315, 0.0020488687405546,
                0.0035318223583853, 0.0055599315826683)),
            "mort_rate_mth": (0.05584455645959174, 0.0004645125417388485, (
                6.294017036556632e-05, 0.0001085229268592558, 0.00017089960695504391,
                0.00029479603635895746, 0.0004645125417388485)),
            "mort_rate_tar": (1.1291487309391668, 0.009382384545752699, (
                0.0012740973342853501, 0.00219627805477185, 0.0034574659996858873,
                0.005959950229775138, 0.009382384545752699)),
            "lapse_rate": (7.740000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.6540425423698655, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (72960000.0, 280000.0, (
                240000.0, 280000.0, 280000.0, 280000.0, 280000.0)),
            "benefit_paid_pp": (72880800.0, 280000.0, (
                238800.0, 278800.0, 280000.0, 280000.0, 280000.0)),
            "suicide_factor": (269.6957142857143, 1.0, (
                0.995, 0.9957142857142857, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (282429.62553060206, 1046.0356501133415, (
                1046.0356501133415, 1046.0356501133415, 1046.0356501133415,
                1046.0356501133415, 1046.0356501133415)),
            "prem_rebate_pp": (119717.45987628118, 443.3979995417821, (
                443.3979995417821, 443.3979995417821, 443.3979995417821, 443.3979995417821,
                443.3979995417821)),
            "prem_paid_pp": (162712.16565432106, 602.6376505715593, (
                602.6376505715593, 602.6376505715593, 602.6376505715593, 602.6376505715593,
                602.6376505715593)),
            "prem_inst_pp": (13258.028312574304, 602.6376505715593, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "res_pp": (1712322.7242572994, 8274.423208015402, (
                3583.7641553584945, 6989.272037028541, 8235.88236826171, 6918.009726205767,
                1714.2611027092635)),
            "res_zill_pp": (1623987.7122287524, 7961.648454003501, (
                2968.6631929102114, 6521.387485809916, 7896.654891606264, 6741.744753921871,
                1683.6408992561396)),
        },
    },
    21: {"rows": 235, "months": (0, 58, 117, 175, 234),
        "result_cf": {
            "pols_if": (151.1487543066006, 0.883695904940589, (
                0.883695904940589, 0.7498662374389876, 0.6344675275395386,
                0.5332797754749848, 0.4526385261014927)),
            "prem_gross": (32558.991819185347, 190.35716087507151, (
                190.35716087507151, 161.5288779736447, 136.67081236273532,
                114.87393281327752, 97.50298066295764)),
            "premiums": (18163.323733407822, 106.19243854808118, (
                106.19243854808118, 90.11032403038473, 76.24303060850455, 64.08344711054094,
                54.39290665351486)),
            "prem_rebate": (14395.66808577752, 84.16472232699034, (
                84.16472232699034, 71.41855394325998, 60.42778175423076, 50.79048570273658,
                43.110074009442776)),
            "claims_death": (17083.06409026423, 116.72569173977925, (
                38.97479761117631, 53.6857675330562, 71.53288674906105, 94.70197101098013,
                115.63692581241119)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1900.6597678703295, 9.846975946599237, (
                9.846975946599237, 8.835642843788591, 8.033757361172741, 7.278806761318389,
                6.673717769007898)),
            "commissions": (181.63323733407825, 1.0619243854808118, (
                1.0619243854808118, 0.9011032403038474, 0.7624303060850456,
                0.6408344711054095, 0.5439290665351486)),
            "net_cf": (-1002.0333620608171, 69.00837387093503, (
                56.30874060482482, 26.687810413236093, -4.086043807814281,
                -38.538165132862986, -68.46166599443937)),
            "liability_cf": (1002.0333620608171, 69.00837387093503, (
                -56.30874060482482, -26.687810413236093, 4.086043807814281,
                38.538165132862986, 68.46166599443937)),
        },
        "result_pols": {
            "age": (11680.0, 59.0, (
                40.0, 45.0, 50.0, 55.0, 59.0)),
            "policy_year": (2985.0, 22.0, (
                3.0, 8.0, 13.0, 18.0, 22.0)),
            "pols_if": (151.1487543066006, 0.883695904940589, (
                0.883695904940589, 0.7498662374389876, 0.6344675275395386,
                0.5332797754749848, 0.4526385261014927)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05697137557459925, 0.0003890856391325975, (
                0.00013393401240954057, 0.00017895255844352066, 0.0002384429558302035,
                0.0003156732367032671, 0.00038545641937470397)),
            "pols_lapse": (0.37447145968387163, 0.003000623457812547, (
                0.003000623457812547, 0.0019004937123474135, 0.0016078015617288415,
                0.0013510899086038705, 0.0)),
            "pols_maturity": (0.452253069682118, 0.452253069682118, (
                0.0, 0.0, 0.0, 0.0, 0.452253069682118)),
            "mort_rate": (1.1698551908339179, 0.010171193852816446, (
                0.0018172191014678783, 0.0028599958484797224, 0.004500480239375411,
                0.007080280259731209, 0.010171193852816446)),
            "mort_rate_mth": (0.09776708831155112, 0.0008515766934259483, (
                0.00015156120070347612, 0.00023864597378686625, 0.0003758158542090939,
                0.0005919467626952502, 0.0008515766934259483)),
            "mort_rate_tar": (1.974894373902575, 0.01717476625892402, (
                0.0030669029803269566, 0.004827099833080721, 0.007596683845449274,
                0.011953235309665399, 0.01717476625892402)),
            "lapse_rate": (6.7600000000000025, 0.04, (
                0.04, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.5713428729811475, 0.003396053198917559, (
                0.003396053198917559, 0.002535048613836688, 0.002535048613836688,
                0.002535048613836688, 0.0)),
            "benefit_pp": (70500000.0, 300000.0, (
                300000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (70437000.0, 300000.0, (
                291000.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (234.79, 1.0, (
                0.97, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (607456.9211722119, 2584.9230688179223, (
                2584.9230688179223, 2584.9230688179223, 2584.9230688179223,
                2584.9230688179223, 2584.9230688179223)),
            "prem_rebate_pp": (268581.6643883503, 1142.9006995248947, (
                1142.9006995248947, 1142.9006995248947, 1142.9006995248947,
                1142.9006995248947, 1142.9006995248947)),
            "prem_paid_pp": (338875.25678386143, 1442.0223692930276, (
                1442.0223692930276, 1442.0223692930276, 1442.0223692930276,
                1442.0223692930276, 1442.0223692930276)),
            "prem_inst_pp": (28239.604731988453, 120.16853077441895, (
                120.16853077441895, 120.16853077441895, 120.16853077441895,
                120.16853077441895, 120.16853077441895)),
            "res_pp": (2016904.9485104121, 11829.60307741359, (
                2815.6893581926342, 8637.44229241387, 11702.989332611429,
                10008.777531030964, 2924.462007091729)),
            "res_zill_pp": (1860614.238573606, 11233.356019323604, (
                1573.3656382392471, 7681.542414642362, 11045.34415856975, 9665.912630336337,
                2852.675801065789)),
        },
    },
    22: {"rows": 303, "months": (0, 75, 151, 226, 302),
        "result_cf": {
            "pols_if": (197.292113457665, 1.0, (
                0.0, 0.7868666072596697, 0.6430678902729499, 0.5234004781072996,
                0.4316036257664135)),
            "prem_gross": (21303.653291917955, 1275.4118818400925, (
                0.0, 1003.5790203221844, 0.0, 0.0, 0.0)),
            "premiums": (12243.747303543802, 733.0114030306524, (
                0.0, 576.7821957853798, 0.0, 0.0, 0.0)),
            "prem_rebate": (9059.905988374154, 542.4004788094401, (
                0.0, 426.7968245368045, 0.0, 0.0, 0.0)),
            "claims_death": (9768.048760259833, 60.453769610990314, (
                0.0, 21.363508888113987, 30.107145738250704, 42.2670296978945,
                60.145589168537846)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2376.7084040785307, 188.92994976481063, (
                0.0, 23.967315813156866, 6.141831102005078, 5.641808291021081,
                5.360807541795291)),
            "commissions": (752.8132999251776, 637.7059409200463, (
                0.0, 5.767821957853799, 0.0, 0.0, 0.0)),
            "net_cf": (-653.823160719739, 638.1403959116518, (
                0.0, 525.6835491262551, -36.24897684025578, -47.90883798891558,
                -65.50639671033314)),
            "liability_cf": (653.823160719739, 638.1403959116518, (
                -0.0, -525.6835491262551, 36.24897684025578, 47.90883798891558,
                65.50639671033314)),
        },
        "result_pols": {
            "age": (14202.0, 59.0, (
                34.0, 41.0, 47.0, 53.0, 59.0)),
            "policy_year": (3900.0, 25.0, (
                0.0, 7.0, 13.0, 19.0, 25.0)),
            "pols_if": (197.292113457665, 1.0, (
                0.0, 0.7868666072596697, 0.6430678902729499, 0.5234004781072996,
                0.4316036257664135)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03261763746068553, 0.0002015125653699677, (
                0.0, 7.121169629371329e-05, 0.00010035715246083568, 0.00014089009899298166,
                0.00020048529722845949)),
            "pols_lapse": (0.53597922207013, 0.005142742876233919, (
                0.0, 0.0019945645768960248, 0.0016299539535790904, 0.0013264884932572142,
                0.0)),
            "pols_maturity": (0.43140314046918504, 0.43140314046918504, (
                0.0, 0.0, 0.0, 0.0, 0.43140314046918504)),
            "mort_rate": (0.6894858425239548, 0.0055599315826683, (
                0.0, 0.0010854636946948, 0.0018711130050727, 0.0032254085464705,
                0.0055599315826683)),
            "mort_rate_mth": (0.057541809359406226, 0.0004645125417388485, (
                0.0, 9.050034101931725e-05, 0.00015605996501899533, 0.0002691822130206356,
                0.0004645125417388485)),
            "mort_rate_tar": (1.163507359259162, 0.009382384545752699, (
                0.0, 0.001831719984797475, 0.0031575031960601255, 0.005442876922168912,
                0.009382384545752699)),
            "lapse_rate": (9.240000000000002, 0.06, (
                0.0, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.7820536814427421, 0.005143012831822946, (
                0.0, 0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.0)),
            "benefit_pp": (90000000.0, 300000.0, (
                0.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "benefit_paid_pp": (89676000.0, 300000.0, (
                0.0, 300000.0, 300000.0, 300000.0, 300000.0)),
            "suicide_factor": (301.91999999999996, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (382623.5645520278, 1275.4118818400925, (
                0.0, 1275.4118818400925, 1275.4118818400925, 1275.4118818400925,
                1275.4118818400925)),
            "prem_rebate_pp": (162720.14364283197, 542.4004788094401, (
                0.0, 542.4004788094401, 542.4004788094401, 542.4004788094401,
                542.4004788094401)),
            "prem_paid_pp": (219903.42090919567, 733.0114030306524, (
                0.0, 733.0114030306524, 733.0114030306524, 733.0114030306524,
                733.0114030306524)),
            "prem_inst_pp": (18325.28507576631, 733.0114030306524, (
                0.0, 733.0114030306524, 0.0, 0.0, 0.0)),
            "res_pp": (1480520.4908111384, 7553.290695039186, (
                0.0, 4279.375423776721, 7089.847366664706, 7067.386287316792,
                1702.0459371591496)),
            "res_zill_pp": (1351010.8422795834, 7209.122130288318, (
                0.0, 3656.4042151510184, 6650.186472082805, 6821.717434233811,
                1665.2056070299418)),
        },
    },
    23: {"rows": 247, "months": (0, 61, 123, 184, 246),
        "result_cf": {
            "pols_if": (168.78477971339808, 1.0, (
                0.0, 0.8232537901611032, 0.6967911298761984, 0.5881107576077826,
                0.5045219835499946)),
            "prem_gross": (7598.840891663945, 45.02088935132076, (
                0.0, 37.06361779489847, 31.370156359138104, 26.47726934458141,
                22.71402839671318)),
            "premiums": (4400.2589821556, 26.07023565529652, (
                0.0, 21.462420313615993, 18.165508958392817, 15.332186042249864,
                13.153007004425993)),
            "prem_rebate": (3198.5819095083443, 18.95065369602424, (
                0.0, 15.601197481282474, 13.204647400745285, 11.145083302331543,
                9.561021392287184)),
            "claims_death": (3674.2493653938036, 20.041447171777193, (
                0.0, 19.566988535754913, 17.93078515524942, 13.002954021212844,
                2.9294598617741685)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (886.918828092525, 58.505213328340986, (
                0.0, 5.213024874470748, 3.497325912378723, 1.987408101510952,
                0.6874585097651222)),
            "commissions": (246.77230095397152, 205.80977989175204, (
                0.0, 0.21462420313615993, 0.18165508958392815, 0.15332186042249865,
                0.13153007004425993)),
            "net_cf": (-407.68151228470015, 258.2862047365737, (
                0.0, -3.5322172997458274, -3.4442571988192547, 0.18850205910356974,
                9.404558562842443)),
            "liability_cf": (407.68151228470015, 258.2862047365737, (
                -0.0, 3.5322172997458274, 3.4442571988192547, -0.18850205910356974,
                -9.404558562842443)),
        },
        "result_pols": {
            "age": (12153.0, 59.0, (
                39.0, 44.0, 49.0, 54.0, 59.0)),
            "policy_year": (2520.0, 20.0, (
                0.0, 5.0, 10.0, 15.0, 20.0)),
            "pols_if": (168.78477971339808, 1.0, (
                0.0, 0.8232537901611032, 0.6967911298761984, 0.5881107576077826,
                0.5045219835499946)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03424806211213991, 0.00023555761147782186, (
                0.0, 9.783494267877457e-05, 0.0001304057102199958, 0.0001733727202828379,
                0.00023435678894193347)),
            "pols_lapse": (0.46146431112680797, 0.005142587786792131, (
                0.0, 0.0020867403632478815, 0.0017660688031114265, 0.0014904498525818235,
                0.0)),
            "pols_maturity": (0.5042876267610527, 0.5042876267610527, (
                0.0, 0.0, 0.0, 0.0, 0.5042876267610527)),
            "mort_rate": (0.6438106152806269, 0.0055599315826683, (
                0.0, 0.001425140426652, 0.0022435112709073, 0.0035318223583853,
                0.0055599315826683)),
            "mort_rate_mth": (0.05373418992284096, 0.0004645125417388485, (
                0.0, 0.00011883934680656516, 0.00018715179431627593, 0.00029479603635895746,
                0.0004645125417388485)),
            "mort_rate_tar": (1.086430413286049, 0.009382384545752699, (
                0.0, 0.00240492446997525, 0.0037859252696560127, 0.005959950229775138,
                0.009382384545752699)),
            "lapse_rate": (7.440000000000003, 0.06, (
                0.0, 0.03, 0.03, 0.03, 0.0)),
            "lapse_rate_mth": (0.6299507646125408, 0.005143012831822946, (
                0.0, 0.002535048613836688, 0.002535048613836688, 0.002535048613836688,
                0.0)),
            "benefit_pp": (31500000.0, 250000.0, (
                0.0, 200000.0, 137500.0, 75000.0, 12500.0)),
            "benefit_paid_pp": (31243500.0, 242500.0, (
                0.0, 200000.0, 137500.0, 75000.0, 12500.0)),
            "suicide_factor": (245.92, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_gross_pp": (129660.16133180371, 540.2506722158491, (
                0.0, 540.2506722158491, 540.2506722158491, 540.2506722158491,
                540.2506722158491)),
            "prem_rebate_pp": (54577.88264454981, 227.40784435229088, (
                0.0, 227.40784435229088, 227.40784435229088, 227.40784435229088,
                227.40784435229088)),
            "prem_paid_pp": (75082.27868725397, 312.8428278635582, (
                0.0, 312.8428278635582, 312.8428278635582, 312.8428278635582,
                312.8428278635582)),
            "prem_inst_pp": (6256.856557271166, 26.07023565529652, (
                0.0, 26.07023565529652, 26.07023565529652, 26.07023565529652,
                26.07023565529652)),
            "res_pp": (-83563.75520851921, 750.9104435333711, (
                0.0, -20.734181255050316, -354.1413397420765, -729.6318457264251,
                -317.03917815051705)),
            "res_zill_pp": (-117118.83118999572, 821.0961988401405, (
                0.0, -230.65568027602123, -502.4847597310141, -813.2311403544485,
                -331.56178792873663)),
        },
    },
}
# END generated fingerprint: RLV_DE_SEC
