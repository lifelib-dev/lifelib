"""Pflege_DE_SEC: the Pflegerentenversicherung in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the opening state, a share of the policies in force in each of three
ledgers, and what each share brings; the lives inside the Karenzzeit at the valuation date
and when their annuity begins; the premiums a policy has paid, whatever its Beitrag is now;
a contract paid up, in its first policy year too, and an Einmalbeitrag, whose premium term
ends its lapses alone; the guaranteed premium, for which no policy in force consults today's
tariff; each check on the fault it is for; the lives that outlast the last month of cover;
the caps, against ``Pflege_DE_S`` on the same tables; the tariff no premium can be struck
on; and C4, the compiled model against modelx, on the splice grid, at the contract's
extremes and where the caps bind (DELIB-SEC-PLAN.md §5, §6.10).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.

The default run is longer than the five minutes of G6.  In modelx a point takes a second or
two, for its annuities run by Pflegegrad and the lives inside its Karenzzeit by the month as
well.  Half of the run is S's own sweeps and four of the tests every product takes, each of
which projects most of the points of a table.
"""
import gc
import math
import shutil
import types

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, Spliced, cases, close, point, put, raised, reading, run_sec, s_model,
    sec_model)
from de_sec_support import (
    _pflege_c4_also, codes, compiled_case, compiled_mismatches, full_sweep, sweep,
    temp_inputs, twin_mismatches)

SEC = "Pflege_DE_SEC"
FILE, KARENZ = "model_point_table_sec.csv", "inforce_karenz_sec.csv"
GRADES = (1, 2, 3, 4, 5)
SHARES = ("pols_act_init", *(f"pols_pg{g}_init" for g in GRADES))
UNITS = tuple(f"esc_pg{g}_init" for g in GRADES)


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    omega = proj["omega_age_max"]
    t = 12 * (omega - proj["age_at_entry_min"]) + data["future_horizon_mth"] + 2
    s, y, x, z = 12 * omega + 2, omega + 2, omega + 1, proj["karenz_months_max"] + 1
    return {"t": t, ("t", "g"): (t, 6), ("t", "timing"): (t, 6), ("t", "kind"): (t, 6),
            ("t", "g", "z"): (t, 6, z),
            "s": s, ("s", "g"): (s, 6), ("s", "g", "z"): (s, 6, z),
            "y": y, ("y", "g"): (y, 6), ("x", "g"): (x, 6), ("sex_code", "x"): (2, x),
            "g": 6, ("g", "z"): (6, z)}


def _extremes():
    """The longest frames the contract allows, cover from 18 to 110: issued at the valuation
    date, issued 120 months after it with a *Karenzzeit* of a year and every option, and in
    force, taken on at birth, whose policy months are the most there can be."""
    table = CASES.committed()
    plain = table.loc[[14]]
    born = table.loc[[15]].assign(age_at_entry=0, duration_mth=216)
    late = table.loc[[7]].assign(
        age_at_entry=18, wartezeit_months=60, karenz_months=12, leistungsdynamik=0.05,
        beitragsrueckgewaehr=True, staffel_id="bahr", duration_mth=-120)
    rows = pd.concat([plain, late, born])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


def _item(key, **values):
    """An edit of a table of named items that gives each its value: ``key`` is the column of
    the names."""
    return lambda t: t.assign(value=[values.get(name, value) for name, value in
                                     zip(t[key], t["value"])])


def _committed(label, column):
    """A number of the committed table."""
    table = pd.read_csv(model_path(SEC).parent / FILE, index_col="point_id")
    return float(table.at[label, column])


NUMBER, SHARE = "a number, 0 or more", "a number from 0 to 1"
MONTHS = "a whole number of months, 0 or more"
DUE = ("premium_mth must be above 0 on a policy in force with an instalment still to fall "
       "due")
BEHIND = ("cum_prem_max_pp_init must be above 0 on a policy in force whose premium term "
          "runs or whose beitragsrueckgewaehr is True")
SUM = (f"{FILE}: pols_act_init, pols_pg1_init to pols_pg5_init and the shares of {KARENZ} "
       "must sum to 1 on a policy in force; they do not at point_id ")
NEW = "must be 0 on a policy not in force, duration_mth 0 or less; it is not at point_id"
TERM = ("prem_end_age must be above age_at_entry, or equal to it on a policy in force; it "
        "is not at point_id ")
MODE = ("prem_mode must be monthly, quarterly, half_yearly, annual or single; it is not at "
        "point_id ")
AGES = "must run from 18 to 109 without a gap or a repeat"

CASES = Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).
    edits={"expense_table.csv": _item("item", expense_infl=0.0)},
    # Branches S's own points leave, on short frames: a Karenzzeit under a Leistungsdynamik
    # and a refund, on the schedule that pays grade 1, with a deduction from the
    # Rueckkaufswert and a premium term that ends inside the cover; and a year of Karenzzeit
    # after five years of Wartezeit, from the oldest entry age.
    variants={101: (13, {"policy_id": "PFL-V00101", "sex": "F", "age_at_entry": 55,
                         "staffel_id": "bahr", "karenz_months": 3,
                         "leistungsdynamik": 0.03, "beitragsrueckgewaehr": True,
                         "prem_end_age": 65, "prem_mode": "half_yearly",
                         "stornoabzug_rate": 0.25}),
              102: (7, {"policy_id": "PFL-V00102", "age_at_entry": 75,
                        "wartezeit_months": 60, "karenz_months": 12,
                        "prem_mode": "annual", "prem_end_age": 85})},
    splices=((1, 1), (3, 101), (4, 299), (5, 12), (6, 1), (7, 37), (8, 360), (9, 239),
             (10, 200), (12, 400), (13, 539), (101, 30), (101, 120), (102, 70),
             # the full grid's
             (1, 345), (1, 779), (2, 120), (2, 479), (3, 12), (3, 659), (4, 300), (4, 839),
             (5, 11), (5, 401), (6, 599), (7, 1), (7, 30), (7, 36), (7, 42), (7, 500),
             (8, 1), (8, 779), (9, 240), (9, 600), (10, 1), (11, 500), (13, 1), (13, 300),
             (14, 600), (14, 1103), (101, 3), (101, 4), (101, 119), (101, 500), (102, 5),
             (102, 60), (102, 419)),
    futures=((3, 1), (6, 13), (9, 5), (101, 40), (102, 120)),
    full=frozenset({(1, 345), (1, 779), (2, 120), (2, 479), (3, 12), (3, 659), (4, 300),
                    (4, 839), (5, 11), (5, 401), (6, 599), (7, 1), (7, 30), (7, 36),
                    (7, 42), (7, 500), (8, 1), (8, 779), (9, 240), (9, 600), (10, 1),
                    (11, 500), (13, 1), (13, 300), (14, 600), (14, 1103), (101, 3),
                    (101, 4), (101, 119), (101, 500), (102, 5), (102, 60), (102, 419),
                    (6, -13), (9, -5), (102, -120)}),
    coded={"pols_if_at": ("BEG", "END"), "claims": ("ANNUITY", "LAPSE", "DEATH")},
    # What a policy in force brings instead of S's: its policy month and its guaranteed
    # premium, and with that no equivalence to check.  And the dead and the lapsed, which
    # both count from their own frame's start: the module compares them below.
    splice_exempt=frozenset({"duration_mth_init", "premium_mth", "check_prem_equiv_resid",
                             "pols_dead_cum", "pols_lapse_cum"}),
    # S keys its tariff by t; here it is by the policy month or year, which 0 is not.
    first_month_exempt=frozenset({
        "disc_factor", "prem_units_at", "tar_mort_rate", "tar_inc_rate", "tar_pols_act",
        "tar_pols_if", "tar_pols_prem", "tar_pols_death"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_act", "pols_entry",
        "pols_karenz", "pols_grad", "pols_reactiv", "pols_pg", "esc_pg", "pols_care",
        "pols_if", "pols_if_at", "pols_in_term", "pols_waived", "pols_prem", "pols_death",
        "pols_lapse", "pols_maturity", "pols_dead_cum", "pols_lapse_cum", "premiums",
        "claims", "expenses", "claim_expenses", "net_cf", "liability_cf"}),
    valuation_clock=("expense_infl_factor",),
    held=(("basis_table.csv", _item("param", rechnungszins=0.0025),
           ("premium_mth_pp", ("premium_pp", (0,)))),
          ("basis_table.csv", _item("param", inc_margin=1.5), ("premium_mth_pp",)),
          ("expense_table.csv", _item("item", admin_prem_pct=0.1), ("premium_mth_pp",)),
          ("incidence_table.csv", lambda t: t.assign(inc_rate=0.9 * t["inc_rate"]),
           ("premium_mth_pp",))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "age_at_entry": ("a whole number of years, 0 or more", (-1,)),
        "rente_mth": ("a number above 0", (0.0, -1.0)),
        "prem_end_age": ("a whole number of years, 1 or more", (0,)),
        "premium_mth": (NUMBER, (-1.0,)),
        "cum_prem_max_pp_init": (NUMBER, (-1.0,)),
        "rating_factor": ("a number from 1 to 10", (0.0, 0.5, 0.999, 10.001, 150.0)),
        "wartezeit_months": (MONTHS, (-1,)),
        "karenz_months": (MONTHS, (-1,)),
        "leistungsdynamik": ("a number from 0 to 0.2", (-0.01, 0.5, 2.0)),
        "stornoabzug_rate": (SHARE, (-0.01, 1.01, 5.0)),
        **{column: (SHARE, (-0.1, 1.01, 98.6)) for column in SHARES},
        **{column: (NUMBER, (-0.1,)) for column in UNITS},
    },
    text_columns=("beitragsrueckgewaehr",),
    # A quarter less of a share is not a state, for the shares sum to 1, within 5e-11; nor
    # of the units, which are no less than the lives.  What each brings is tested below.
    moves={**{column: (21, _committed(21, column) - 4e-11) for column in SHARES},
           **{column: (21, 0.99 * _committed(21, column)) for column in UNITS}},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a premium term that ends at entry", put(9, prem_end_age=45),
         f"{FILE}: {TERM}[9]"),
        ("a premium term over before entry", put(15, prem_end_age=44),
         f"{FILE}: {TERM}[15]"),
        ("in force without its premium", put(15, premium_mth=0.0),
         f"{FILE}: {DUE}; it is not at point_id [15]"),
        ("in force without the premiums it has paid", put(15, cum_prem_max_pp_init=0.0),
         f"{FILE}: {BEHIND}; it is not at point_id [15]"),
        ("a refund of no premium", put(22, cum_prem_max_pp_init=0.0),
         f"{FILE}: {BEHIND}; it is not at point_id [22]"),
        ("an unread premium that is no number", put(19, premium_mth="x1"),
         f"{FILE}: premium_mth must be {NUMBER}; it is not at point_id [19]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} {NEW} [3]")
          for column in ("cum_prem_max_pp_init", *SHARES, *UNITS)),
        ("an annuity before the first Karenzzeit can end", put(20, duration_mth=6),
         f"{FILE}: pols_pg1_init must be 0 on a policy that is not older than its "
         "karenz_months; it is not at point_id [20]"),
        ("fewer units than lives", put(12, esc_pg3_init=0.9),
         f"{FILE}: esc_pg3_init must be pols_pg3_init where leistungsdynamik is 0 and no "
         "less than it anywhere; it is not at point_id [12]"),
        ("units that rose without a Dynamik", put(12, esc_pg3_init=1.1),
         f"{FILE}: esc_pg3_init must be pols_pg3_init where leistungsdynamik is 0 and no "
         "less than it anywhere; it is not at point_id [12]"),
        ("units in euros", put(21, esc_pg5_init=63.44),
         f"{FILE}: esc_pg5_init must be no more than pols_pg5_init raised by "
         "leistungsdynamik once for each year begun since the first annuity can have "
         "begun, karenz_months + 1 months after issue; it is not at point_id [21]"),
        ("shares that do not sum to 1", put(15, pols_act_init=0.5), f"{SUM}[15]"),
        ("shares that sum to 1 and a hair", put(11, pols_act_init=1.0 - 1e-10),
         f"{SUM}[11]"),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a Leistungsstaffel with no rows", put(5, staffel_id="linear"),
         "benefit_scale_table.csv has no schedule for the staffel_id of point_id [5]"),
        ("a blank Leistungsstaffel", put(5, staffel_id=None),
         "benefit_scale_table.csv has no schedule for the staffel_id of point_id [5]"),
        ("a Zahlweise that is none", put(5, prem_mode="weekly"),
         f"{FILE}: {MODE}[5]"),
        ("a blank Zahlweise on a policy that still pays", put(15, prem_mode=None),
         f"{FILE}: {MODE}[15]"),
        ("a Zahlweise that is none on a policy paid up", put(17, prem_mode="weekly"),
         f"{FILE}: {MODE}[17]"),
        ("a refund that is neither", put(5, beitragsrueckgewaehr="ja"),
         f"{FILE}: beitragsrueckgewaehr must be True or False; it is not at point_id [5]"),
        ("a blank refund", put(5, beitragsrueckgewaehr=None),
         f"{FILE}: beitragsrueckgewaehr must be True or False; it is not at point_id [5]"),
    ),
    tables=(
        ("a Karenzzeit without its share", KARENZ,
         lambda t: t.drop(columns="pols_karenz_init"),
         f"{KARENZ} has no pols_karenz_init column"),
        ("a Karenzzeit of no point", KARENZ, _cell("point_id", None),
         f"{KARENZ}: point_id must be a whole number; it is not on line [2]"),
        ("a Karenzzeit of half a month", KARENZ, _cell("z", 1.5, 5),
         f"{KARENZ}: z must be a whole number; it is not on line [5]"),
        ("a Karenzzeit of a point the table lacks", KARENZ, _cell("point_id", 99),
         f"{KARENZ}: point_id must be one of {FILE}; it is not on line [2]"),
        ("a Karenzzeit on new business", KARENZ, _cell("point_id", 7),
         f"{KARENZ}: point_id must be of a policy in force, duration_mth above 0; it is "
         "not on line [2]"),
        ("two rows for one month", KARENZ, _cell("z", 1, 4),
         f"{KARENZ}: a point must have one row for a pflegegrad and z; it has more on line "
         "[4]"),
        ("a sixth Pflegegrad", KARENZ, _cell("pflegegrad", 6, 3),
         f"{KARENZ}: pflegegrad must be from 1 to 5; it is not on line [3]"),
        ("a Karenzzeit past its end", KARENZ, _cell("z", 7, 7),
         f"{KARENZ}: z must be from 1 to the point's karenz_months and at most its "
         "duration_mth; it is not on line [7]"),
        ("a Karenzzeit that has not begun", KARENZ, _cell("z", 0),
         f"{KARENZ}: z must be from 1 to the point's karenz_months and at most its "
         "duration_mth; it is not on line [2]"),
        ("a share above 1", KARENZ, _cell("pols_karenz_init", 1.27),
         f"{KARENZ}: pols_karenz_init must be a number from 0 to 1; it is not on line [2]"),
        ("a share left out", KARENZ, lambda t: t.iloc[1:], f"{SUM}[20]"),
        ("schedules without their percentages", "benefit_scale_table.csv",
         lambda t: t.drop(columns="benefit_pct"),
         "benefit_scale_table.csv has no benefit_pct column"),
        ("no schedule at all", "benefit_scale_table.csv", lambda t: t.iloc[:0],
         "benefit_scale_table.csv has no rows"),
        ("a schedule of no name", "benefit_scale_table.csv", _cell("staffel_id", None, 7),
         "benefit_scale_table.csv: staffel_id must not be blank; it is on line [7]"),
        ("percentages given as such", "benefit_scale_table.csv",
         _cell("benefit_pct", 30.0, 3),
         "benefit_scale_table.csv: benefit_pct must be a number from 0 to 1; it is not on "
         "line [3]"),
        ("a schedule without grade 1", "benefit_scale_table.csv", lambda t: t.iloc[1:],
         "benefit_scale_table.csv: the schedule delib_std must give the pflegegrad 1 to 5, "
         "each once"),
        ("mortality without its rate", "mort_table.csv",
         lambda t: t.drop(columns="mort_rate"), "mort_table.csv has no mort_rate column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "X", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality of 0", "mort_table.csv", _cell("mort_rate", 0.0, 8),
         "mort_table.csv: mort_rate must be a number from 1e-9 to 1; it is not on line "
         "[8]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("mort_rate", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: mort_rate must be a number from 1e-9 to 1; it is not on line "
         "[8]"),
        ("a gap in the mortality ages", "mort_table.csv", lambda t: t.drop(index=9),
         f"mort_table.csv: the ages of sex F {AGES}"),
        ("lives that outlast the cover", "mort_table.csv", _cell("mort_rate", 0.99, 93),
         "mort_table.csv: the mort_rate of sex F must be 1 at age 109, the last before "
         "omega_age"),
        ("mortality from 46", "mort_table.csv", lambda t: t[t["age"] > 45],
         "point_id 1: mort_table.csv has no rate at age 45"),
        ("mortality to 100", "mort_table.csv", lambda t: t[t["age"] <= 100],
         "point_id 1: mort_table.csv has no rate at age 101"),
        ("incidence without its rate", "incidence_table.csv",
         lambda t: t.drop(columns="inc_rate"),
         "incidence_table.csv has no inc_rate column"),
        ("no incidence at all", "incidence_table.csv", lambda t: t.iloc[:0],
         "incidence_table.csv has no rows"),
        ("an incidence sex that is neither", "incidence_table.csv", _cell("sex", None, 6),
         "incidence_table.csv: sex must be M or F; it is not on line [6]"),
        ("half a year of age", "incidence_table.csv", _cell("age", 20.5, 4),
         "incidence_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[4]"),
        ("an incidence below 0", "incidence_table.csv", _cell("inc_rate", -0.001, 5),
         "incidence_table.csv: inc_rate must be a number from 0 to 1; it is not on line "
         "[5]"),
        ("an incidence age twice", "incidence_table.csv", _cell("age", 19, 2),
         f"incidence_table.csv: the ages of sex F {AGES}"),
        ("incidence from 46", "incidence_table.csv", lambda t: t[t["age"] > 45],
         "point_id 1: incidence_table.csv has no rate at age 45"),
        ("incidence to 100", "incidence_table.csv", lambda t: t[t["age"] <= 100],
         "point_id 1: incidence_table.csv has no rate at age 101"),
        ("care without its multiples", "care_table.csv",
         lambda t: t.drop(columns="mort_mult"), "care_table.csv has no mort_mult column"),
        ("an entry share past 1", "care_table.csv", _cell("entry_share", 20.0),
         "care_table.csv: entry_share must be a number from 0 to 1; it is not on line [2]"),
        ("a deterioration below 0", "care_table.csv", _cell("det_rate", -0.1, 3),
         "care_table.csv: det_rate must be a number from 0 to 1; it is not on line [3]"),
        ("a recovery that is no number", "care_table.csv", _cell("rec_rate", "x", 4),
         "care_table.csv: rec_rate must be a number from 0 to 1; it is not on line [4]"),
        ("care nobody dies in", "care_table.csv", _cell("mort_mult", 0.0, 5),
         "care_table.csv: mort_mult must be a number from 0.001 to 50; it is not on line "
         "[5]"),
        ("a multiple in per cent", "care_table.csv", _cell("mort_mult", 150.0),
         "care_table.csv: mort_mult must be a number from 0.001 to 50; it is not on line "
         "[2]"),
        ("four grades", "care_table.csv", lambda t: t.iloc[:4],
         "care_table.csv: the pflegegrad must run from 1 to 5, each once"),
        ("entrants of no grade", "care_table.csv", _cell("entry_share", 0.1),
         "care_table.csv: the entry_share of the five grades must sum to 1, not 0.9"),
        ("a deterioration out of the last grade", "care_table.csv",
         _cell("det_rate", 0.1, 6),
         "care_table.csv: det_rate must be 0 at pflegegrad 5, which has no grade above it"),
        ("lapses without their rate", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("a lapse rate past 1", "lapse_table.csv", _cell("lapse_rate", 6.0),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [2]"),
        ("thirty-nine years of lapses", "lapse_table.csv", lambda t: t.iloc[:39],
         "lapse_table.csv: the policy years must run from 1 to 40, each once, the last the "
         "ultimate"),
        ("surrender without its ratio", "surrender_table.csv",
         lambda t: t.drop(columns="rkw_prem_ratio"),
         "surrender_table.csv has no rkw_prem_ratio column"),
        ("a surrender value below 0", "surrender_table.csv",
         _cell("rkw_prem_ratio", -0.1, 4),
         "surrender_table.csv: rkw_prem_ratio must be a number from 0 to 5; it is not on "
         "line [4]"),
        ("surrender values in per cent", "surrender_table.csv",
         _cell("rkw_prem_ratio", 70.0, 41),
         "surrender_table.csv: rkw_prem_ratio must be a number from 0 to 5; it is not on "
         "line [41]"),
        ("a year of surrender values twice", "surrender_table.csv",
         _cell("policy_year", 2),
         "surrender_table.csv: the policy years must run from 1 to 40, each once, the last "
         "the ultimate"),
        ("expenses without their value", "expense_table.csv",
         lambda t: t.drop(columns="value"), "expense_table.csv has no value column"),
        ("expenses without the claims cost", "expense_table.csv",
         lambda t: t[t["item"] != "claim_expense_pp"],
         "expense_table.csv: claim_expense_pp must be given once, not 0 times"),
        ("a charge of the whole premium", "expense_table.csv",
         _item("item", admin_prem_pct=1.0),
         "expense_table.csv: admin_prem_pct must be a number from 0 to below 1, not 1.0"),
        ("a charge of the whole Beitragssumme", "expense_table.csv",
         _item("item", acq_permille=1000.0),
         "expense_table.csv: acq_permille must be a number from 0 to below 1000, not "
         "1000.0"),
        ("an inflation in per cent", "expense_table.csv", _item("item", expense_infl=0.5),
         "expense_table.csv: expense_infl must be a number from -0.2 to 0.2, not 0.5"),
        ("a basis without its value", "basis_table.csv", lambda t: t.drop(columns="value"),
         "basis_table.csv has no value column"),
        ("a basis given twice", "basis_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "basis_table.csv: rechnungszins must be given once, not 2 times"),
        ("half a terminal age", "basis_table.csv", _item("param", omega_age=109.5),
         "basis_table.csv: omega_age must be a whole number of years from 1 to 150, not "
         "109.5"),
        ("a margin of nothing", "basis_table.csv", _item("param", care_mort_margin=0.0),
         "basis_table.csv: care_mort_margin must be a number from 0.001 to 10, not 0.0"),
        ("a margin in per cent", "basis_table.csv", _item("param", inc_margin=125.0),
         "basis_table.csv: inc_margin must be a number from 0 to 10, not 125.0"),
        ("a Rechnungszins in per cent", "basis_table.csv",
         _item("param", rechnungszins=0.25),
         "basis_table.csv: rechnungszins must be a number from 0 to 0.1, not 0.25"),
    ),
    not_issued=(
        ("a life under 18", 14, {"age_at_entry": 17},
         "age_at_entry 17 is below age_at_entry_min, 18"),
        ("a life past 75", 13, {"age_at_entry": 76},
         "age_at_entry 76 is above age_at_entry_max, 75"),
        ("in force on a life not yet 18", 15, {"age_at_entry": 7},
         "attained age 17 at the valuation date is below age_at_entry_min, 18"),
        ("a Karenzzeit past a year", 7, {"karenz_months": 13},
         "karenz_months 13 is above karenz_months_max, 12"),
        ("in force past its cover", 12, {"duration_mth": 660},
         "duration_mth 660 is at or past the end of cover, policy month 660"),
    ),
    # Every state a policy in force can be in, among them the Karenzzeit, with a
    # Leistungsdynamik, a refund and a premium term that is over; new business, and one
    # issued later.
    sampled=(13, 12, 17, 20, 21, 22, 24),
    # All but the last on point 21, 480 months in at 85.
    unread=(
        ("the premium terms of a contract made beitragsfrei", 21, {"prem_end_age": 85},
         {"premium_mth": None, "cum_prem_max_pp_init": None, "stornoabzug_rate": None,
          "rating_factor": None}),
        ("the premium of a refund that is paid up", 21,
         {"prem_end_age": 85, "beitragsrueckgewaehr": True}, {"premium_mth": None}),
        ("an Einmalbeitrag paid long ago", 21, {"prem_mode": "single"},
         {"premium_mth": None}),
        # In month 478 of 480: the last instalment fell due in 477.
        ("the premium of a policy in its last quarter", 21,
         {"duration_mth": 478, "prem_end_age": 85, "prem_mode": "quarterly"},
         {"premium_mth": None}),
        ("the loading of a premium the point gives", 13,
         {"age_at_entry": 75, "premium_mth": 300.0}, {"rating_factor": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=None,
)


class Swept:
    """An S point as the splice reads it: every value its sweep left, by cell, and none of
    modelx's record of which value read which, nine tenths of the 130 to 340 megabytes a
    swept point holds."""

    class Cell(dict):
        """The values of one cell, keyed as modelx keys them: by the argument where there is
        one, and otherwise by the tuple of them."""

        def __call__(self, *args):
            return self[args[0] if len(args) == 1 else args]

    def __init__(self, proj):
        self.cells = {}
        for name, cells in proj.cells.items():
            self.cells[name] = kept = self.Cell(cells)
            kept.parameters = tuple(cells.parameters)

    def __getattr__(self, name):
        return self.cells[name]


class SweptPoints(dict):
    """The points of S by label, in the place of its ``Projection``."""

    parameters = ("point_id",)


class SweptOnce(Spliced):
    """The splice, whose S points are swept once, one at a time, and kept as :class:`Swept`.

    The splice's rows, and every month's, are generated from them and compared with them.
    """

    def sec_table(self, derived, future=()):
        """The base's, the first of whose calls precedes every reading of S."""
        if not self._swept:
            for s_point in self.ids.values():
                self._swept[s_point] = Swept(self.s_point(s_point))
                self.s.Projection.clear_items()
            self.s = types.SimpleNamespace(Data=self.s.Data,
                                           Projection=SweptPoints(self._swept))
        return super().sec_table(derived, future)


@pytest.fixture(scope="module")
def spliced(cases, tmp_path_factory):  # noqa: F811 -- the fixture of the harness's name
    """S and SEC on the splice's inputs (:class:`SweptOnce`)."""
    pair = SweptOnce(cases, tmp_path_factory.mktemp("spliced"))
    yield pair
    pair.close()


@pytest.fixture(scope="module", autouse=True)
def _seldom_collected():
    """Fewer passes of the cyclic collector: a point in modelx is some 500,000 objects, and
    at the default threshold the passes over them take a third of the splice's time."""
    shipped = gc.get_threshold()
    gc.set_threshold(50_000, *shipped[1:])
    yield
    gc.set_threshold(*shipped)
    gc.unfreeze()


@pytest.fixture(autouse=True)
def _release(request):
    """Drop the points a test projected on a model the module shares, up to 140 megabytes
    each in modelx, and collect what the test left.

    ``sec_model`` alone keeps its points once every one has run to its end, until the
    fingerprint, the last of three tests that read the whole table.  They are frozen then,
    so that no later pass of the collector goes over them.
    """
    yield
    names, held = request.fixturenames, False
    if "s_model" in names:
        request.getfixturevalue("s_model").Projection.clear_items()
    if "spliced" in names:
        request.getfixturevalue("spliced").sec.Projection.clear_items()
    if "sec_model" in names:
        model = request.getfixturevalue("sec_model")
        points = model.Projection.itemspaces.values()
        held = (request.node.name != "test_the_fingerprint_is_reproduced"
                and len(points) == len(model.Data.model_point_table())
                and all(len(p.cells["result_cf"]) for p in points))
        if not held:
            gc.unfreeze()
            model.Projection.clear_items()
    gc.collect()
    if held:
        gc.freeze()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# Where the policies in force are, and what each state brings

PAID = {1: (0.05, 1.1), 2: (0.10, 1.2), 3: (0.15, 1.3), 4: (0.08, 1.4), 5: (0.02, 1.5)}
WAITING = {(1, 1): 0.02, (2, 3): 0.05, (3, 6): 0.08, (4, 2): 0.03, (5, 5): 0.02}


@pytest.fixture(scope="module")
def states(tmp_path_factory):
    """``(model, shares)``: a group in every state, its first point, and beside it a point
    whole in each of those states, with its share of the group.

    S's point 7 at age 100, whose *Karenzzeit* is six months, with a *Leistungsdynamik* and
    a refund: active; paid at each *Pflegegrad*, on units of its own (:data:`PAID`, the
    share and the units a life); and in a month of the *Karenzzeit* at each
    (:data:`WAITING`).
    """
    row = CASES.committed().loc[[20]].assign(
        duration_mth=600, leistungsdynamik=0.02, beitragsrueckgewaehr=True,
        policy_count=1.0, **dict.fromkeys((*SHARES, *UNITS), 0.0))

    def paid(g, share):
        return {f"pols_pg{g}_init": share, f"esc_pg{g}_init": share * PAID[g][1]}

    group = {"pols_act_init": 0.4}
    for g, (share, _) in PAID.items():
        group |= paid(g, share)
    rows = [row.assign(**group), row.assign(pols_act_init=1.0),
            *(row.assign(**paid(g, 1.0)) for g in PAID), *([row] * len(WAITING))]
    table = pd.concat(rows).set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    karenz = [(1, *at, share) for at, share in WAITING.items()]
    karenz += [(3 + len(PAID) + i, *at, 1.0) for i, at in enumerate(WAITING)]
    folder = CASES.inputs(tmp_path_factory.mktemp("states"), table, edits={
        KARENZ: pd.DataFrame(karenz, columns=["point_id", "pflegegrad", "z",
                                              "pols_karenz_init"])})
    with reading(folder, "states") as model:
        yield model, [0.4, *(share for share, _ in PAID.values()), *WAITING.values()]


def test_a_group_in_force_is_the_sum_of_its_states(states):
    """The opening state is a share of one count in each state, so a mixed group projects as
    its states do apart, each weighted by its share: every count and every flow of both
    reports, in every month to the end of cover.

    No share is another's, and none is scaled twice.
    """
    model, shares = states
    assert sum(shares) == pytest.approx(1.0, abs=1e-15)
    for report in ("result_cf", "result_states"):
        group, *parts = [point(model, label).cells[report]()
                         for label in range(1, 2 + len(shares))]
        for column in group.columns:
            want = sum(share * part[column] for share, part in zip(shares, parts))
            assert abs(group[column] - want).max() <= 1e-12 * abs(want).max(), column


def test_each_state_opens_on_its_own_annuity_premium_and_transitions(states):
    """Month 0 in closed form: a life past its *Karenzzeit* is paid 1,000 EUR times its
    grade's percentage times its units, and pays no *Beitrag* where that is above 0; an
    active one, one at a grade that pays nothing and one inside the *Karenzzeit* are paid
    nothing and pay.  Each opens in the ledger, and at the grade, its column names.
    """
    model, _ = states
    percentages = dict(zip(GRADES, (0.0, 0.3, 0.5, 0.75, 1.0)))
    premium = CASES.committed().at[20, "premium_mth"]
    places = [("act", None)] + [("pg", (g,)) for g in PAID] + [("karenz", at)
                                                               for at in WAITING]
    for label, (ledger, at) in enumerate(places, start=2):
        p = point(model, label)
        assert p.pols_act(0) == (ledger == "act"), label
        for g in GRADES:
            assert p.pols_pg(0, g) == (ledger == "pg" and at == (g,)), (label, g)
            for z in range(1, 7):
                assert p.pols_karenz(0, g, z) == (at == (g, z)), (label, g, z)
        annuity = 0.0
        if ledger == "pg":
            annuity = 1000.0 * percentages[at[0]] * PAID[at[0]][1]
        assert p.claims(0, p.ANNUITY) == pytest.approx(annuity, rel=1e-14), label
        assert p.premiums(0) == (0.0 if annuity else premium), label
        assert p.pols_if(0) == 1.0 and p.pols_prem(0) == (annuity == 0.0), label


def test_a_life_in_its_karenzzeit_is_paid_once_it_has_served_the_rest(states):
    """Month ``z`` of a *Karenzzeit* of six at the valuation date leaves ``6 - z`` more:
    nothing is paid in months 0 to ``6 - z``, the annuity begins in month ``7 - z``, and
    until then every life in care pays its *Beitrag*."""
    model, _ = states
    for label, (_, z) in enumerate(WAITING, start=3 + len(PAID)):
        annuity = point(model, label).result_cf()["claims_annuity"]
        assert (annuity.iloc[:7 - z] == 0.0).all() and annuity.iloc[7 - z] > 0.0, (label, z)
        frame = point(model, label).result_cf().iloc[:7 - z]
        assert abs(frame["pols_prem"] - frame["pols_if"]).max() < 1e-14, (label, z)


def test_a_companion_without_a_row_is_a_group_without_a_life_in_its_karenzzeit(tmp_path):
    """*inforce_karenz_sec.csv* may hold no row at all: a point with a *Karenzzeit* then
    opens with none of its lives in it, and runs."""
    table = CASES.committed().loc[[20]]
    table = table.assign(pols_act_init=1.0 - table[list(SHARES[1:])].sum(axis=1))
    folder = CASES.inputs(tmp_path, table, edits={KARENZ: lambda t: t.iloc[:0]})
    with reading(folder, "empty") as model:
        p = point(model, 20)
        assert model.Data.karenz_z_last() == 0 and p.karenz_months() == 6
        assert not any(p.pols_karenz(0, g, z) for g in GRADES for z in range(1, 7))
        assert p.pols_karenz(1, 2, 1) == p.pols_entry(0, 2) > 0.0
        assert p.check_states() and p.check_pols_roll_fwd()


def test_the_units_are_held_to_what_the_dynamik_can_have_raised(tmp_path):
    """The most a life can draw is an annuity begun as early as its contract allows, in
    policy month ``karenz_months + 1``, 393 and 479 months ago, raised at once, as a step on
    a fixed day of the year may be, and every twelve months after: units within 1 % of that
    are taken for rounded, and any beyond it are refused."""
    table = CASES.committed().loc[[20, 21]].assign(leistungsdynamik=0.02)
    most = pd.Series({20: 1.02 ** 33, 21: 1.02 ** 40})
    for factor, refused in ((1.009, False), (1.011, True)):
        rows = table.assign(**{f"esc_pg{g}_init": factor * most * table[f"pols_pg{g}_init"]
                               for g in GRADES})
        with reading(CASES.inputs(tmp_path / str(factor), rows), "units") as model:
            assert raised(model.Data.model_point_table) == (
                f"ValueError: {FILE}: esc_pg1_init must be no more than pols_pg1_init "
                "raised by leistungsdynamik once for each year begun since the first "
                "annuity can have begun, karenz_months + 1 months after issue; it is not "
                "at point_id [20, 21]"
                if refused else None), factor


def test_what_a_policy_has_paid_is_its_own_whatever_its_beitrag_is_now(tmp_path):
    """The *Rückkaufswert* and the *Beitragsrückgewähr* are struck on the 9,000 EUR a policy
    has paid, which 30 EUR a month, its *Beitrag* now, do not make; and each instalment from
    the valuation date on adds today's.

    One pays monthly to 60, and its tenth anniversary is at 55; the other quarterly to 70,
    issued at 55 and 100 months before the valuation date, so that its next instalment falls
    due in policy month 102.
    """
    rows = put(16, prem_end_age=70)(put(15, prem_end_age=60)(CASES.committed()))
    rows = rows.loc[[15, 16]].assign(
        premium_mth=30.0, cum_prem_max_pp_init=9000.0, beitragsrueckgewaehr=True)
    with reading(CASES.inputs(tmp_path, rows), "paid") as model:
        table = model.Data.surrender_table()
        ratio = dict(zip(table["policy_year"], table["rkw_prem_ratio"]))
        for label, due in ((15, range(60)), (16, range(2, 80, 3))):
            p = point(model, label)
            assert p.proj_len() > 80
            for t in range(p.proj_len()):
                paid = 9000.0 + p.prem_mode_months() * 30.0 * sum(m <= t for m in due)
                assert p.cum_prem_max_pp(t) == paid, (label, t)
                assert p.brg_pp(t) == paid, (label, t)
                year = min(p.duration_mth(t) // 12 + 1, 40)
                assert p.rkw_pp(t) == pytest.approx(ratio[year] * paid, rel=1e-14)


def test_a_number_no_cash_flow_reads_is_handed_on_as_it_is_given(tmp_path):
    """0 stands for a blank alone.  A number out of its column's range, on a point no cash
    flow of which reads it, comes back from its cell as the table has it, so that whoever
    reads the cell sees it, and moves no cash flow; point 17's *Beitrag* has ended."""
    odd = {"premium_mth": -76.11, "cum_prem_max_pp_init": -1.0, "stornoabzug_rate": 5.0,
           "rating_factor": 150.0}
    row = CASES.committed().loc[[17]]
    frames = []
    for values in (odd, dict.fromkeys(odd)):
        folder = CASES.inputs(tmp_path / str(len(frames)), row.assign(**values))
        with reading(folder, "handed_on") as model:
            p = point(model, 17)
            for column, value in values.items():
                assert p.cells[column]() == (0.0 if value is None else value), column
            frames.append(p.result_cf())
    assert frames[0].equals(frames[1])


def test_a_contract_paid_up_needs_no_zahlweise(tmp_path):
    """No instalment falls due once the premium term is over, so point 17's cash flows are
    the same on any *Zahlweise* and on none, and the runner prints it without one."""
    frames = []
    for mode in ("half_yearly", "monthly", "single", None):
        row = put(17, prem_mode=mode)(CASES.committed()).loc[[17]]
        folder = CASES.inputs(tmp_path / str(mode), row)
        with reading(folder, "zahlweise") as model:
            frames.append(point(model, 17).result_cf())
    assert all(frame.equals(frames[0]) for frame in frames)
    runner = folder.parent / "run_sec.py"
    shutil.copy(CASES.folder / "run_sec.py", runner)
    assert "premiums paid to age 65" in run_sec(runner, "17")


def test_a_contract_can_be_made_beitragsfrei_in_its_first_policy_year(tmp_path):
    """Six months in force, it has its age at issue as its ``prem_end_age``.  It pays
    nothing and nobody surrenders it, and its annuities are those of the same contract
    paying on where nobody lapses."""
    paying = put(15, duration_mth=6, cum_prem_max_pp_init=385.0)(
        CASES.committed()).loc[[15]]
    free = put(15, prem_end_age=45, premium_mth=None, cum_prem_max_pp_init=None)(paying)
    frames = []
    for row, edits in ((free, None),
                       (paying, {"lapse_table.csv": lambda t: t.assign(lapse_rate=0.0)})):
        folder = CASES.inputs(tmp_path / str(len(frames)), row, edits)
        with reading(folder, "beitragsfrei") as model:
            p = point(model, 15)
            frames.append(p.result_cf())
            assert all(value is True for name, value in sweep(p).items()
                       if name.startswith("check_"))
    free, paying = frames
    assert (free[["premiums", "claims_lapse", "pols_prem"]] == 0.0).all(axis=None)
    assert paying["premiums"].iloc[0] > 0.0 and free["claims_annuity"].sum() > 0.0
    assert free["claims_annuity"].equals(paying["claims_annuity"])


def test_the_prem_end_age_of_an_einmalbeitrag_ends_its_lapses(tmp_path):
    """Point 19 has paid its *Einmalbeitrag* and can be surrendered for life, at 110.  At
    61, which it was four years before the valuation date, nobody surrenders it, and more
    lives draw the annuity.  The four sums are the page's."""
    page = (CASES.folder / "model-sec.md").read_text(encoding="utf-8")
    for age, annuities, surrenders in ((110, 14041.57, 1542.41), (61, 17093.21, 0.0)):
        row = put(19, prem_end_age=age)(CASES.committed()).loc[[19]]
        with reading(CASES.inputs(tmp_path / str(age), row), "single") as model:
            cf = point(model, 19).result_cf()
            assert round(cf["claims_annuity"].sum(), 2) == annuities, age
            assert round(cf["claims_lapse"].sum(), 2) == surrenders, age
            assert (cf["premiums"] == 0.0).all()
        assert f"{annuities:,.2f} €" in page and (not surrenders or
                                                  f"{surrenders:,.2f} €" in page)


@pytest.mark.parametrize("entry, mth", ((80, 100), (8, 120)), ids=("at 80", "at 8"))
def test_a_life_no_tariff_of_today_takes_is_in_force_all_the_same(tmp_path, entry, mth):
    """The entry ages bound what is issued: a policy in force that an older tariff wrote on
    a life of 80, or on one of 8 who is 18 now, runs to the end of its cover, and its checks
    close."""
    row = put(12, age_at_entry=entry, duration_mth=mth)(CASES.committed()).loc[[12]]
    with reading(CASES.inputs(tmp_path, row), "entry") as model:
        p = point(model, 12)
        assert p.proj_len() == 12 * (110 - entry) - mth
        assert all(value is True for name, value in sweep(p).items()
                   if name.startswith("check_"))


def test_the_dead_and_the_lapsed_are_counted_from_the_valuation_date(spliced):
    """The two counts of exits open at 0 on a policy in force, whose dead and lapsed are no
    part of ``policy_count``: S's since the valuation date, S's at ``d + t`` less S's at
    ``d``."""
    for s_point, d in ((8, 360), (10, 200), (101, 30)):
        s = spliced.s_point(s_point)
        p, _ = spliced.row("derived", s_point, d)
        for cell in ("pols_dead_cum", "pols_lapse_cum"):
            assert p.cells[cell](0) == 0.0, cell
            for t in range(p.proj_len()):
                want = s.cells[cell](d + t) - s.cells[cell](d)
                assert close(p.cells[cell](t), want, floor=1e-12), (s_point, cell, t)


def test_the_costs_of_a_policy_in_force_are_in_the_euros_of_the_valuation_date(
        sec_model, s_model):
    """Two euros a month and 1.50 EUR an annuity payment, inflated from the valuation date:
    a claim 28 years after issue costs what a new one does, where S, whose clock runs from
    issue, has raised both by half."""
    p, s = point(sec_model, 12), projection(s_model, 12)
    assert (p.duration_mth(0), p.expenses(0), p.claim_expenses(0)) == (336, 2.0, 1.5)
    assert s.claim_expenses(336) == pytest.approx(1.5 * 1.015 ** 28, rel=1e-12)
    for t in range(p.proj_len()):
        factor = 1.015 ** (t / 12)
        admin = p.expenses(t) - 0.03 * p.premiums(t)
        assert admin == pytest.approx(2.0 * factor * p.pols_if(t), rel=1e-12), t
        paid = sum(p.pols_pg(t, g) for g in (2, 3, 4, 5))
        assert p.claim_expenses(t) == pytest.approx(1.5 * factor * paid, rel=1e-12), t
        assert s.expense_infl_factor(336 + t) == pytest.approx(
            factor * 1.015 ** 28, rel=1e-12), t


def test_a_policy_issued_later_is_priced_as_one_issued_today(sec_model):
    """The tariff inflates its costs from issue, whenever that is, so a policy issued months
    after the valuation date is charged today's premium, while its own costs, inflated from
    the valuation date, open that much higher.  The splice levels the inflation, and cannot
    tell the two apart."""
    for now, later, k in ((1, 24, 3), (7, 25, 5)):
        p, q = point(sec_model, now), point(sec_model, later)
        assert q.duration_mth(0) == -k
        assert q.premium_mth_pp() == p.premium_mth_pp() > 0.0
        assert q.expenses(k) - p.expenses(0) == pytest.approx(
            2.0 * (1.015 ** (k / 12) - 1.0), rel=1e-9)


# ---------------------------------------------------------------------------
# The first-order tariff


def test_no_policy_in_force_consults_the_tariff():
    """The guaranteed premium is read, and no cell of the pricing engine: today's basis
    prices new business alone.  Each point's reports and checks leave the engine empty."""
    engine = ("tar_", "epv_", "disc_factor", "prem_net_level_pp")
    with reading(model_path(SEC), "engine") as model:
        for label in (12, 17, 20, 22, 23):
            p = point(model, label)
            sweep(p)
            ran = [name for name, cells in p.cells.items()
                   if name.startswith(engine) and len(cells)]
            assert not ran, (label, ran)


def test_what_of_today_reaches_a_policy_in_force_is_what_the_page_lists(tmp_path):
    """Each column or item of the assumption files that reaches a policy in force, moved
    alone, moves its cash flows; the others, moved at once, move none; and the page names
    all of them, the five margins as such.

    The policy is point 20's group in its last forty months, with a refund: it pays, lapses,
    dies and is paid.
    """
    def rate(column, factor):
        return lambda t: t.assign(**{column: t[column].where(t[column] == 1.0,
                                                             factor * t[column])})

    home = model_path(SEC).parent
    given = [*pd.read_csv(home / "expense_table.csv")["item"],
             *pd.read_csv(home / "basis_table.csv")["param"]]
    reaches = {
        "mort_rate": {"mort_table.csv": rate("mort_rate", 0.9)},
        "inc_rate": {"incidence_table.csv": rate("inc_rate", 0.9)},
        "entry_share": {"care_table.csv": lambda t: t.assign(
            entry_share=t["entry_share"].tolist()[::-1])},
        **{column: {"care_table.csv": rate(column, 0.9)}
           for column in ("det_rate", "rec_rate", "mort_mult")},
        "lapse_rate": {"lapse_table.csv": rate("lapse_rate", 0.9)},
        "rkw_prem_ratio": {"surrender_table.csv": rate("rkw_prem_ratio", 0.9)},
        "benefit_pct": {"benefit_scale_table.csv": rate("benefit_pct", 0.9)},
        "omega_age": {"basis_table.csv": _item("param", omega_age=109),
                      "mort_table.csv": _rate("mort_rate", 1.0, 108)},
        "rec_age_ref": {"basis_table.csv": _item("param", rec_age_ref=90.0)},
        "rec_age_decay": {"basis_table.csv": _item("param", rec_age_decay=0.05)},
        **{item: {"expense_table.csv": _item("item", **{item: value})} for item, value in
           (("admin_mth_pp", 3.0), ("admin_prem_pct", 0.05), ("claim_expense_pp", 2.0),
            ("expense_infl", 0.03))}}
    priced = {"acq_permille": 10.0, "rechnungszins": 0.02, "unisex_mix_male": 0.4,
              "inc_cap": 0.4, "beitragssumme_cap_age": 80, "inc_margin": 1.5,
              "det_margin": 1.5, "rec_margin": 0.5, "care_mort_margin": 0.5,
              "act_mort_margin": 0.5}
    assert set(given) - set(reaches) == {*priced, "roll_fwd_tol"}
    row = put(20, duration_mth=680, beitragsrueckgewaehr=True)(CASES.committed()).loc[[20]]

    def flows(label, edits):
        with reading(CASES.inputs(tmp_path / label, row, edits=edits), "today") as model:
            return point(model, 20).result_cf()

    shipped = flows("shipped", {})
    for name, edits in reaches.items():
        assert not flows(name, edits).equals(shipped), name
    assert flows("priced", {
        "expense_table.csv": _item("item", **priced),
        "basis_table.csv": _item("param", **priced)}).equals(shipped)
    page = (home / "model-sec.md").read_text(encoding="utf-8")
    said = page.partition("**Today's assumptions project everyone.**")[2]
    said = said.partition("\n## ")[0]
    files = {file for edits in reaches.values() for file in edits}
    items = {item for item in given if not item.endswith("_margin")}
    assert [name for name in sorted(files | items) if f"`{name}`" not in said] == []


def test_each_number_of_s_s_tuples_has_a_cell_of_its_own(s_model, sec_model):
    """``Pflege_DE_S`` returns a month's first-order transitions as a tuple, which no
    compiled cell can: the cells that replace them are its elements, in every month."""
    s, p = projection(s_model, 7), point(sec_model, 7)
    for t in range(s.proj_len()):
        assert s.tar_p_act(t) == (
            p.tar_p_act_stay(t), p.tar_p_act_death(t), p.tar_p_act_care(t)), t
        y = t // 12
        for g in GRADES:
            assert s.tar_p_pg(t, g) == (
                p.tar_p_pg_stay(y, g), p.tar_p_pg_death(y, g), p.tar_p_pg_worse(y, g),
                p.tar_p_pg_better(y, g)), (t, g)


@pytest.mark.parametrize("edits, message", [
    ({"expense_table.csv": _item("item", admin_prem_pct=0.97)},
     "degenerate premium equivalence: the loadings exceed the premium"),
    ({"benefit_scale_table.csv": lambda t: t.assign(benefit_pct=0.0),
      "expense_table.csv": _item("item", admin_mth_pp=0.0, claim_expense_pp=0.0)},
     "the Beitrag is 0.0, not above 0"),
    ({"basis_table.csv": _item("param", rec_margin=10.0)},
     "the first-order recovery rate of pflegegrad 1 in policy year 1, 1.0, is not below 1"),
], ids=("loadings past the premium", "no benefit", "certain recovery"))
def test_a_tariff_no_premium_can_be_struck_on_is_refused_on_new_business(
        tmp_path, edits, message):
    """Such a tariff is refused naming the point, where ``Pflege_DE_S`` returns a premium
    below 0, or 0, or stops without naming one; and a policy in force, whose premium was
    struck long ago, still runs."""
    with reading(CASES.inputs(tmp_path, edits=edits), "tariff") as model:
        for label in (13, 24):
            text = raised(point(model, label).result_cf)
            assert text == f"ValueError: point_id {label}: {message}", text
        for label in (12, 23):
            assert raised(sweep, point(model, label)) is None, label


# ---------------------------------------------------------------------------
# The end of cover, the terminal age and the caps


def test_the_lives_that_outlast_the_last_month_are_counted_and_paid_nothing(
        tmp_path, sec_model, s_model):
    """The capped force of the last year of age lets a tenth of the active lives outlive a
    month, so a group in its last month at the valuation date leaves a tenth of itself, less
    the month's lapses: ``pols_maturity``, with which the exits make up ``policy_count``.

    ``Pflege_DE_S`` leaves the same lives past its frame, where nothing counts them.  One
    issued at the valuation date ends with 1e-23 of itself, so the group is a thousand
    policies in the state S reaches there.
    """
    s = projection(s_model, 13)
    row = CASES.committed().loc[[13]].assign(
        duration_mth=539, policy_count=1000.0,
        **{column: read(s, 539) for column, read in CASES.spec.state.items()})
    with reading(CASES.inputs(tmp_path, row), "last_month") as model:
        p = point(model, 13)
        assert p.proj_len() == 1 and p.duration_mth(0) == 539
        left = p.pols_maturity(0)
        assert left == pytest.approx(100.0 * (1.0 - p.lapse_rate_mth(0)), rel=1e-4)
        assert p.pols_if_at(0, p.AFT_DECR) == left == pytest.approx(
            1000.0 * s.pols_if(540) / s.pols_if(539), rel=1e-9)
        assert p.pols_death(0) + p.pols_lapse(0) + left == pytest.approx(
            1000.0, rel=1e-14)
        paid = (p.claims(0, p.ANNUITY) + p.rkw_pp(0) * p.pols_lapse(0)
                + p.brg_pp(0) * p.pols_death(0))
        assert p.net_cf(0) == pytest.approx(
            p.premiums(0) - paid - p.expenses(0) - p.claim_expenses(0), rel=1e-12)
        assert p.check_pols_roll_fwd() and p.check_states()
    new = point(sec_model, 13)
    assert 0.0 < new.pols_maturity(539) < 1e-22
    assert not any(new.pols_maturity(t) for t in range(539))


def _rate(column, value, from_age):
    """An edit of a biometric table: ``value`` in ``column`` from an attained age on."""
    return lambda t: t.assign(**{column: t[column].where(t["age"] < from_age, value)})


def _grades(**values):
    """An edit of *care_table.csv*: ``column=(grade, value)``."""
    return lambda t: t.assign(**{column: t[column].where(t["pflegegrad"] != g, value)
                                 for column, (g, value) in values.items()})


CAPPED = {
    "mort_table.csv": _rate("mort_rate", 1.0, 104),
    "incidence_table.csv": _rate("inc_rate", 1.0, 95),
    "care_table.csv": _grades(det_rate=(2, 1.0), rec_rate=(1, 1.0)),
    "basis_table.csv": _item("param", inc_cap=1.0, act_mort_margin=1.5,
                             care_mort_margin=1.2)}
"""Every rate at 1 somewhere, and every first-order one past it by its margin."""

NINETY = {"mort_table.csv": _rate("mort_rate", 1.0, 89),
          "basis_table.csv": _item("param", omega_age=90, beitragssumme_cap_age=70)}
"""A terminal age of 90."""

LEAST = {
    "mort_table.csv": lambda t: t.assign(
        mort_rate=t["mort_rate"].where(t["age"] == 109, 1e-9)),
    "incidence_table.csv": lambda t: t.assign(inc_rate=0.0),
    "care_table.csv": lambda t: t.assign(det_rate=0.0, rec_rate=0.0, mort_mult=0.001),
    "basis_table.csv": _item("param", act_mort_margin=0.001, care_mort_margin=0.001)}
"""The least death rates ``Data`` accepts, and no other way out of any state."""

FLOORED = {"check_net_cf_resid", "check_waiver_resid", "check_pols_roll_fwd_resid"}
"""The residuals in which the two models round apart, by design: ``TWIN_FLOORS`` in
*test_model_conventions_de.py* gives the reasons."""


@pytest.mark.parametrize("edits", (CAPPED, NINETY, LEAST), ids=(
    "the caps", "a cover to 90", "the least forces"))
def test_the_caps_and_the_terminal_age_are_pflege_de_s_s(tmp_path, edits):
    """On tables where every cap binds, on ones whose lives end at 90, and on ones where
    next to nothing leaves a state, a new-business point is still S's, cell by cell: a man
    of 65 on a *Risikozuschlag*.

    No committed input reaches a cap but the last year's certain death.  The caps are shown
    to bind: a rate of 1 is a force of 27.63 a year, ``-ln 1e-12``, and a margin takes no
    first-order rate past ``1 - 1e-12``, nor the incidence past ``inc_cap``.  The three
    residuals of :data:`FLOORED` are held to T1's floor on them, and every other cell to
    none.
    """
    s_folder = temp_inputs(tmp_path / "s", model_path(CASES.twin), edits=edits)
    folder = CASES.inputs(tmp_path / "sec", CASES.committed().loc[[13]], edits=edits)
    with reading(s_folder, "s") as s_model, reading(folder, "sec") as model:
        s, p = projection(s_model, 13), point(model, 13)
        full_sweep(s)
        for exempt, floor in ((CASES.exempt | FLOORED, 0.0),
                              (set(s.cells) - FLOORED, 1e-9)):
            assert twin_mismatches(s, p, exempt=exempt, codes=codes(p), atol=floor,
                                   arg_map=CASES.spec.twin_arg_map) == []
        assert all(value is True for name, value in sweep(p).items()
                   if name.startswith("check_"))
        if edits is NINETY:
            assert p.proj_len() == 12 * (90 - 65)
        if edits is LEAST:
            assert 0.0 < p.tar_mort_force_care(0, 5) < 2e-15
        if edits is not CAPPED:
            return
        most = 1.0 - 1e-12
        old, very = 12 * (95 - 65), 12 * (104 - 65)
        for force in (p.mort_force(very), p.inc_force(old), p.det_force(0, 2),
                      p.rec_force(0, 1), p.tar_mort_force(39), p.tar_inc_force(old),
                      p.tar_mort_force_care(39, 5), p.tar_det_force(0, 2)):
            assert force == pytest.approx(27.6310, abs=1e-3)
        assert p.tar_mort_rate(39) == p.tar_mort_rate_care(39, 5) == most
        assert p.tar_det_rate(2) == most and p.tar_inc_rate(30) == p.inc_cap() == 1.0


def test_each_check_sees_the_fault_it_is_for(tmp_path):
    """With one formula a millionth out, the check that guards it is False, for one policy
    and for a million, on new business and on policies in force; with none out it is True.

    A check whose residual is 0 whatever the model does would say nothing, and one whose
    tolerance outgrew its block, or did not grow with it, would pass a faulty model or fail
    a right one.  The first-order equivalence says nothing of a policy in force; and with a
    *Leistungsdynamik*, point 21's, the units are held to no more than being no less than
    the lives.  The covers end at 90.
    """
    faults = {"check_net_cf": ("net_cf", "t", (13, 20, 21)),
              "check_pols_roll_fwd": ("pols_death", "t", (13, 20, 21)),
              "check_states": ("pols_dead_cum", "t", (13, 20, 21)),
              "check_waiver": ("pols_waived", "t", (13, 20, 21)),
              "check_esc_ledger": ("esc_pg", "t, g", (13, 20)),
              "check_prem_equiv": ("premium_mth_pp", "", (13,))}
    rows = CASES.committed().loc[[13, 20, 21]]
    folder = CASES.inputs(tmp_path, pd.concat([
        rows.assign(policy_count=1.0),
        rows.assign(policy_count=1e6).set_axis(rows.index + 1000)]), edits={
            **NINETY, KARENZ: lambda t: pd.concat([
                t[t["point_id"] == 20],
                t[t["point_id"] == 20].assign(point_id=1020)])})
    with reading(folder, "faults") as model:
        space = model.Projection
        for label in (13, 20, 21, 1013, 1020, 1021):
            p = point(model, label)
            assert all(p.cells[check]() is True for check in faults), label
        for check, (cell, names, seen) in faults.items():
            cells = space.cells[cell]
            shipped = cells.formula.source
            space.new_cells("shipped", formula=shipped)
            cells.formula = f"lambda {names}: 1.000001 * shipped({names})"
            for label in seen:
                for count in (0, 1000):
                    got = point(model, label + count).cells[check]()
                    assert got is False, (check, label + count)
            cells.formula = shipped
            del space.shipped


def test_a_terminal_age_past_the_caches_is_refused(tmp_path):
    """The compiled caches hold a cover to 110, which ``omega_age_max`` states."""
    edits = {"basis_table.csv": _item("param", omega_age=111)}
    with reading(CASES.inputs(tmp_path, edits=edits), "omega") as model:
        assert raised(point(model, 13).proj_len) == (
            "ValueError: point_id 13: omega_age 111 is above omega_age_max, 110")


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, on its inputs: every value, bit for bit.

    A dozen rows at a time, since a comparison holds each of its rows to its end, up to 140
    megabytes apiece, and the splice has sixty-eight.
    """
    build, karenz, lines = sec_build(SEC), spliced.edits[KARENZ], []
    for i in range(0, len(spliced.table), 12):
        rows = spliced.table.iloc[i:i + 12]
        folder = compiled_case(build, tmp_path / f"splice{i}", model_points=rows, edits={
            **spliced.edits, KARENZ: karenz[karenz["point_id"].isin(rows.index)]})
        lines += compiled_mismatches(build, folder, also=_pflege_c4_also)
        gc.collect()
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = CASES.compiled_inputs(build, tmp_path / "extremes", rows, edits)
    lines = compiled_mismatches(build, folder, also=_pflege_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound, on new business and on policies in force in each ledger."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[13, 12, 20, 21, 22]]
    folder = CASES.compiled_inputs(build, tmp_path / "caps", table, CAPPED)
    lines = compiled_mismatches(build, folder, also=_pflege_c4_also)
    assert not lines, "\n".join(lines)



# BEGIN generated fingerprint: Pflege_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (268.9561312879407, 1.0, (
                1.0, 0.6046379974753948, 0.33954478254318116, 0.007336382024793916,
                1.5232769853756292e-22)),
            "pols_act": (244.71434726729876, 1.0, (
                1.0, 0.5816278445259877, 0.25079728097729914, 0.0007168270919324325,
                1.5232394144974868e-22)),
            "pols_care": (24.24178402064194, 0.09212026128203019, (
                0.0, 0.02301015294940706, 0.08874750156588203, 0.006619554932861483,
                3.757087814243442e-27)),
            "pols_prem": (247.01474037073314, 1.0, (
                1.0, 0.5834485264700411, 0.25898818324651984, 0.0016763120946210281,
                1.523276985375629e-22)),
            "premiums": (15857.95331032743, 64.19840891489696, (
                64.19840891489696, 37.45646708311778, 16.626629292186347,
                0.10761656931946821, 9.779195879779614e-21)),
            "claims_annuity": (13200.11266127851, 49.82417104220032, (
                0.0, 13.72434037197155, 49.23859122980078, 2.699062724173514,
                5.286165431308282e-36)),
            "claims_lapse": (2191.718140244965, 7.437745427438581, (
                0.0, 6.41222614502346, 5.162861181452736, 0.022099105247523853,
                6.720453464371538e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1941.0969073822828, 774.3068592462104, (
                774.3068592462104, 2.662060397694594, 1.5991583688267057,
                0.03351106197400722, 1.0942472777674446e-21)),
            "claim_expenses": (52.671941822269005, 0.21100219765807157, (
                0.0, 0.040433908451339616, 0.1957942436765149, 0.01752240761060781,
                6.948077660047333e-38)),
            "net_cf": (-1527.6463404005945, 710.1084503313134, (
                -710.1084503313134, 14.617406259976836, -39.56977573157039,
                -2.664578729686185, 8.012903255575011e-21)),
            "liability_cf": (1527.6463404005945, 710.1084503313134, (
                710.1084503313134, -14.617406259976836, 39.56977573157039,
                2.664578729686185, -8.012903255575011e-21)),
        },
        "result_states": {
            "pols_pg1": (2.300393103434358, 0.00901533705152081, (
                0.0, 0.0018206819440534155, 0.008190902269220727, 0.0009594850026885957,
                3.757087814225822e-27)),
            "pols_pg2": (5.879287915252238, 0.023176435392423114, (
                0.0, 0.0047321463216019105, 0.020800723769434766, 0.0022910803751714525,
                1.7620551437632977e-38)),
            "pols_pg3": (6.701376612123324, 0.02624788906725512, (
                0.0, 0.005698531591970191, 0.023937148926766422, 0.0022668271310871757,
                3.677254245510407e-50)),
            "pols_pg4": (5.100353636763387, 0.019635779956754917, (
                0.0, 0.0052134496491026425, 0.01915570785949188, 0.0008953495113430692,
                1.1654128169894683e-78)),
            "pols_pg5": (4.260372753068637, 0.017030304347881012, (
                0.0, 0.0055453434426789, 0.01666301874096822, 0.00020681291257118999,
                1.4172619133320053e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.3352770638741779, 0.0014417100332730659, (
                5.5757843601980936e-05, 0.0003053649564011223, 0.0012666670872238063,
                3.9936073292905184e-05, 0.0)),
            "pols_grad": (0.3352770638741779, 0.0014417100332730659, (
                5.5757843601980936e-05, 0.0003053649564011223, 0.0012666670872238063,
                3.9936073292905184e-05, 0.0)),
            "pols_reactiv": (0.013768143823795764, 6.463795559581344e-05, (
                0.0, 1.5695473749483756e-05, 5.7207066856020363e-05, 1.2991926697810078e-06,
                0.0)),
            "pols_death": (0.49396805992802123, 0.002238226545539432, (
                6.498481943143201e-05, 0.0002772217476752405, 0.001603103942211326,
                0.00033110941851487754, 1.3709521366421605e-22)),
            "pols_lapse": (0.5060319400719796, 0.005142391850757617, (
                0.005142391850757617, 0.0009775042797254842, 0.0003133831795816076,
                8.406138079225767e-07, 1.917262909869899e-26)),
            "mort_rate": (98.8362578856, 1.0, (
                0.0007795609, 0.0047668866, 0.0288524512, 0.1642128564, 1.0)),
            "mort_rate_care_pg5": (309.1708012242791, 1.0, (
                0.006994210101501364, 0.04209297795914346, 0.23163607740650038,
                0.8009962879908317, 1.0)),
            "inc_rate": (146.21816599320002, 0.5, (
                0.0006689107, 0.0062832997, 0.0590211157, 0.5, 0.5)),
            "lapse_rate": (14.580000000000004, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (50074.75895361963, 64.19840891489696, (
                64.19840891489696, 64.19840891489696, 64.19840891489696, 64.19840891489696,
                64.19840891489696)),
        },
    },
    2: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (251.39780447317614, 1.0, (
                1.0, 0.5837874220994819, 0.27648491692560695, 0.0037674482756421663,
                1.5479149511514675e-23)),
            "pols_act": (237.83593952165558, 1.0, (
                1.0, 0.567135361732812, 0.22834102904631845, 0.0011361301339016783,
                1.5479036074040088e-23)),
            "pols_care": (13.561864951520551, 0.048276604073251836, (
                0.0, 0.016652060366669927, 0.04814388787928853, 0.002631318141740488,
                1.1343747458669576e-28)),
            "pols_prem": (239.32656728819788, 1.0, (
                1.0, 0.5685138596913824, 0.23365958569536635, 0.0016706488583489894,
                1.5479149511514675e-23)),
            "premiums": (15364.384830966328, 64.19840891489696, (
                64.19840891489696, 36.497685238253716, 15.000573629356538,
                0.10725299856149419, 9.937367699950466e-22)),
            "claims_annuity": (6936.342271056739, 24.418688971810624, (
                0.0, 9.729824148853123, 24.306957552081563, 0.9259571794573388,
                1.411963674124009e-37)),
            "claims_lapse": (2086.288465219792, 7.1651237462974215, (
                0.0, 6.250979094350463, 4.6989672888048455, 0.03526334557014902,
                6.829270607026192e-23)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1871.1253761678447, 774.3068592462104, (
                774.3068592462104, 2.580247308676401, 1.346019202842009,
                0.018768579055823947, 1.1119459807865086e-22)),
            "claim_expenses": (28.294853661895512, 0.10587508916199061, (
                0.0, 0.02914512702931031, 0.10408772728280641, 0.006491257973975903,
                1.8558695123075074e-39)),
            "net_cf": (4442.3338648600575, 710.1084503313134, (
                -710.1084503313134, 17.90748955934442, -15.455458141654685,
                -0.8792273634957934, 8.142494658461337e-22)),
            "liability_cf": (-4442.3338648600575, 710.1084503313134, (
                710.1084503313134, -17.90748955934442, 15.455458141654685,
                0.8792273634957934, -8.142494658461337e-22)),
        },
        "result_states": {
            "pols_pg1": (1.4906277665423002, 0.005593959310196257, (
                0.0, 0.00137849795857037, 0.0053185566490479095, 0.0005345187244473109,
                1.134374745862251e-28)),
            "pols_pg2": (3.6259273032103776, 0.013610204318539394, (
                0.0, 0.0035575330152674183, 0.012997170803628725, 0.001033151780236405,
                4.706545580396418e-40)),
            "pols_pg3": (3.8538185889486876, 0.01429749562009626, (
                0.0, 0.004231134941419513, 0.013985220664568674, 0.0007744624324997968,
                1.0167312239752924e-51)),
            "pols_pg4": (2.6793460287996114, 0.009745547114164251, (
                0.0, 0.003751590711397937, 0.009710975133338432, 0.00024161910168182514,
                5.022441474907796e-80)),
            "pols_pg5": (1.9121452640195742, 0.007431135549972551, (
                0.0, 0.003733303740014688, 0.006131964628704784, 4.756610287515e-05,
                1.0372812089519081e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.23602229311839068, 0.0009645223995487197, (
                4.483961393151778e-05, 0.00023174397420721885, 0.0008633293134303362,
                4.761115646662725e-05, 0.0)),
            "pols_grad": (0.23602229311839068, 0.0009645223995487197, (
                4.483961393151778e-05, 0.00023174397420721885, 0.0008633293134303362,
                4.761115646662725e-05, 0.0)),
            "pols_reactiv": (0.009259860137701711, 4.2766124854126126e-05, (
                0.0, 1.1880493381596368e-05, 3.710306069394533e-05, 7.20302530617651e-07,
                0.0)),
            "pols_death": (0.5038147799186077, 0.0019390809212644561, (
                0.00013874038895435694, 0.000482200898631874, 0.0017024890593748544,
                0.00018602497900322137, 1.39312451704658e-23)),
            "pols_lapse": (0.4961852200813915, 0.005142068677512438, (
                0.005142068677512438, 0.0009529231625656822, 0.00028522504440091725,
                1.3413599721705518e-06, 1.9483071054254293e-27)),
            "mort_rate": (123.71849940839999, 1.0, (
                0.0016636521, 0.0088901599, 0.0467640561, 0.2265222307, 1.0)),
            "mort_rate_care_pg5": (358.16181213839855, 1.0, (
                0.014873616139749135, 0.07722442223991588, 0.35016411476551357,
                0.9009098411718726, 1.0)),
            "inc_rate": (133.24654995359998, 0.5, (
                0.00053798, 0.004894275, 0.0445256828, 0.4050725405, 0.5)),
            "lapse_rate": (14.580000000000004, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (50074.75895361963, 64.19840891489696, (
                64.19840891489696, 64.19840891489696, 64.19840891489696, 64.19840891489696,
                64.19840891489696)),
        },
    },
    3: {"rows": 660, "months": (0, 164, 329, 494, 659),
        "result_cf": {
            "pols_if": (213.26287915457175, 1.0, (
                1.0, 0.6085640081818603, 0.2536988159554357, 0.0017454577630246855,
                1.819217986372659e-22)),
            "pols_act": (186.3036646703269, 1.0, (
                1.0, 0.5512538644875179, 0.1490079091355962, 9.289434656956094e-05,
                1.8191731153363667e-22)),
            "pols_care": (26.959214484244825, 0.11012254519130696, (
                0.0, 0.05731014369434244, 0.1046909068198395, 0.0016525634164551246,
                4.487103629239737e-27)),
            "pols_prem": (188.98055887188065, 1.0, (
                1.0, 0.5562526168124976, 0.15966496479413014, 0.0003701566988277631,
                1.8192179863726588e-22)),
            "premiums": (16727.893031760326, 264.1438841430517, (
                264.1438841430517, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (14265.06577776494, 59.316466908728415, (
                0.0, 32.57304905732375, 53.8972597728762, 0.6241610863962225,
                6.313279317573478e-36)),
            "claims_lapse": (1676.878625186303, 7.661360782587297, (
                0.0, 6.505846845328646, 3.3514009763767674, 0.003307622057243598,
                9.314269757894338e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1812.5807560892765, 802.3559689534467, (
                802.3559689534467, 1.4917824835744702, 0.7631778566726849,
                0.006443543217384119, 8.241537208418032e-22)),
            "claim_expenses": (51.13018518815211, 0.21738803553453, (
                0.0, 0.09617379965835536, 0.2121547731126467, 0.003807802757445717,
                7.150205032134489e-38)),
            "net_cf": (-1077.7623124683423, 538.212084810395, (
                -538.212084810395, -40.66685218588522, -58.22399337903829,
                -0.6377200544282959, -1.7555806966312433e-21)),
            "liability_cf": (1077.7623124683423, 538.212084810395, (
                538.212084810395, 40.66685218588522, 58.22399337903829, 0.6377200544282959,
                1.7555806966312433e-21)),
        },
        "result_states": {
            "pols_pg1": (2.6768942015537234, 0.010781853763294911, (
                0.0, 0.00499875232497975, 0.010657055658533955, 0.0002772623522582021,
                4.487103629218693e-27)),
            "pols_pg2": (6.812642060061697, 0.027737351071303123, (
                0.0, 0.012836865766397042, 0.027454579278684638, 0.0006112850205554489,
                2.1044264391838396e-38)),
            "pols_pg3": (7.673144198088782, 0.031469446807175436, (
                0.0, 0.015066869280568242, 0.03095935489604568, 0.0005584784670657777,
                4.391743615599308e-50)),
            "pols_pg4": (5.647331855354326, 0.023592369731492303, (
                0.0, 0.012876406541107551, 0.021754833781309043, 0.0001760049195159871,
                1.3918441093694538e-78)),
            "pols_pg5": (4.149202169186295, 0.01929771846991015, (
                0.0, 0.01153124978128985, 0.013865083205266174, 2.9532657059708716e-05,
                1.6926112344914093e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.3933848035771182, 0.001721703437878511, (
                0.00022630590853091909, 0.0007746958872325161, 0.0015595841473086815,
                5.159918957017719e-06, 0.0)),
            "pols_grad": (0.3933848035771182, 0.001721703437878511, (
                0.00022630590853091909, 0.0007746958872325161, 0.0015595841473086815,
                5.159918957017719e-06, 0.0)),
            "pols_reactiv": (0.015828338330751656, 7.789701778185558e-05, (
                0.0, 4.307705231505378e-05, 4.438363639250313e-05, 2.7632589389713195e-07,
                0.0)),
            "pols_death": (0.5747682295039749, 0.0026743697003296075, (
                0.00020173351537664777, 0.0007229153146108498, 0.0025265955245942413,
                0.00010623289590660771, 1.637299591259911e-22)),
            "pols_lapse": (0.425231770496025, 0.005140811419573264, (
                0.005140811419573264, 0.0009252417566191126, 0.00018484536168143263,
                1.0841598889159361e-07, 2.2897471713712978e-26)),
            "mort_rate": (98.6721842424, 1.0, (
                0.0024183914, 0.010505187, 0.0502790651, 0.2227491806, 1.0)),
            "mort_rate_care_pg5": (307.703015713905, 1.0, (
                0.021556156206297916, 0.09066962678311985, 0.3714148711705636,
                0.8964736989700698, 1.0)),
            "inc_rate": (146.05497140399999, 0.5, (
                0.0027125666, 0.0167415771, 0.1188539315, 0.5, 0.5)),
            "lapse_rate": (12.780000000000001, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (58111.65451147137, 264.1438841430517, (
                264.1438841430517, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 840, "months": (0, 209, 419, 629, 839),
        "result_cf": {
            "pols_if": (287.62228915063145, 1.0, (
                1.0, 0.5813965051449554, 0.3539678351039539, 0.010392155662487575,
                2.723846717355267e-23)),
            "pols_act": (273.33627582362914, 1.0, (
                1.0, 0.5708984955272298, 0.3080765947722341, 0.003945826578533764,
                2.723829791041367e-23)),
            "pols_care": (14.286013327002324, 0.0514218172226061, (
                0.0, 0.01049800961772566, 0.04589124033171979, 0.006446329083953811,
                1.6926313900307786e-28)),
            "pols_prem": (200.61300867832387, 1.0, (
                1.0, 0.5717288582692948, 0.0, 0.0, 0.0)),
            "premiums": (15372.512197428849, 456.6555990911983, (
                456.6555990911983, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (7247.0151230222, 25.09463046198186, (
                0.0, 6.2727265213199415, 23.976503875146747, 2.3529840838360374,
                2.1663273299405155e-37)),
            "claims_lapse": (1569.6421872940516, 9.224177682506836, (
                0.0, 8.22118195440135, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1795.6342603680662, 586.5191668367338, (
                586.5191668367338, 1.5070210376715236, 1.1906015324597314,
                0.045359057323755655, 1.5427543532513518e-22)),
            "claim_expenses": (32.24261693801952, 0.12286732708478343, (
                0.0, 0.01879442054278555, 0.10360474668746908, 0.017090473908222745,
                3.0674550237477486e-39)),
            "net_cf": (4727.978009806511, 427.1987365846531, (
                -129.86356774553548, -16.0197239339356, -25.270710154293948,
                -2.415433615068016, -1.542754353251354e-22)),
            "liability_cf": (-4727.978009806511, 427.1987365846531, (
                129.86356774553548, 16.0197239339356, 25.270710154293948, 2.415433615068016,
                1.542754353251354e-22)),
        },
        "result_states": {
            "pols_pg1": (1.6083124391141808, 0.00627425037679568, (
                0.0, 0.0008303627420649277, 0.004822086752192468, 0.001225560232660067,
                1.6926313900235575e-28)),
            "pols_pg2": (3.8765471408107954, 0.015104186525624555, (
                0.0, 0.002153944899190968, 0.01182269507433396, 0.0024757397383585377,
                7.22109109977462e-40)),
            "pols_pg3": (4.051981047988726, 0.015450114504803693, (
                0.0, 0.0025902278899162046, 0.012890589391418324, 0.0019380694674234404,
                1.625994268393856e-51)),
            "pols_pg4": (2.7644489692160974, 0.010000930090312398, (
                0.0, 0.0023681799197960403, 0.009485873826550554, 0.0006629288675800421,
                8.46312762785539e-80)),
            "pols_pg5": (1.9847237298725253, 0.007076583625050663, (
                0.0, 0.0025552941667575193, 0.0068699952872244814, 0.00014403077793172394,
                1.790051066038262e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.261097408367546, 0.0011227989555208705, (
                2.2488350118949128e-05, 0.00013421185884469628, 0.0007648712208782116,
                0.0001391974882625245, 0.0)),
            "pols_grad": (0.261097408367546, 0.0011227989555208705, (
                2.2488350118949128e-05, 0.00013421185884469628, 0.0007648712208782116,
                0.0001391974882625245, 0.0)),
            "pols_reactiv": (0.009587905148094473, 4.454583782074162e-05, (
                0.0, 7.157787491977278e-06, 4.149173076960448e-05, 1.8295967667308926e-06,
                0.0)),
            "pols_death": (0.5485920962077151, 0.0022066166692885423, (
                8.208716998850361e-05, 0.0003047418938159966, 0.0014702530686951359,
                0.0004435033740428103, 2.451463705132328e-23)),
            "pols_lapse": (0.45140790379228435, 0.005142474998581139, (
                0.005142474998581139, 0.0009596494954594395, 0.0, 0.0, 0.0)),
            "mort_rate": (123.7921726872, 1.0, (
                0.0009846125, 0.0058508347, 0.0343506876, 0.2064686605, 1.0)),
            "mort_rate_care_pg5": (358.82155364703544, 1.0, (
                0.008826691939500697, 0.05144182804298947, 0.26991248751415564,
                0.8752396024454967, 1.0)),
            "inc_rate": (133.2682947984, 0.5, (
                0.0002698379, 0.0028181092, 0.0294315187, 0.3528581601, 0.5)),
            "lapse_rate": (7.380000000000003, 0.06, (
                0.06, 0.02, 0.0, 0.0, 0.0)),
            "premium_pp": (22832.779954559915, 456.6555990911983, (
                456.6555990911983, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 720, "months": (0, 179, 359, 539, 719),
        "result_cf": {
            "pols_if": (241.7356170505085, 1.0, (
                1.0, 0.6096757684593481, 0.30361890727249463, 0.003761641916055925,
                1.6579938172918844e-22)),
            "pols_act": (216.04905003194725, 1.0, (
                1.0, 0.5728538086994827, 0.2033833150947517, 0.000260835775924275,
                1.657952923538654e-22)),
            "pols_care": (25.68656701856126, 0.10026660629581083, (
                0.0, 0.03682195975986545, 0.10023559217774294, 0.00350080614013165,
                4.089375323040508e-27)),
            "pols_prem": (216.04905003194725, 1.0, (
                1.0, 0.5728538086994827, 0.2033833150947517, 0.000260835775924275,
                1.657952923538654e-22)),
            "premiums": (12289.299038946083, 665.3357271079079, (
                665.3357271079079, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (10110.364518506663, 39.762824619269054, (
                0.0, 16.236778898063257, 39.091556854013845, 0.9192784071515773,
                4.0893753230596874e-25)),
            "claims_lapse": (1482.0179949126878, 6.030252189106723, (
                0.0, 4.80217396342929, 3.239053617349311, 0.006404086775561822,
                5.831440276065603e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1556.499670182806, 604.1288330326568, (
                604.1288330326568, 1.5225821249745999, 0.9479845059298685,
                0.01468386933241351, 8.091640891984352e-22)),
            "claim_expenses": (57.73739513501265, 0.23640701514562437, (
                0.0, 0.06896836889045976, 0.23472300156012124, 0.01024925705322767,
                1.4968281052142617e-26)),
            "net_cf": (-917.3205397910892, 602.7332493298169, (
                61.20689407525117, -22.630503355357607, -43.513317978853145,
                -0.9506156203127802, -1.3927320226183536e-21)),
            "liability_cf": (917.3205397910892, 602.7332493298169, (
                -61.20689407525117, 22.630503355357607, 43.513317978853145,
                0.9506156203127802, 1.3927320226183536e-21)),
        },
        "result_states": {
            "pols_pg1": (2.482045704352064, 0.009814987209334455, (
                0.0, 0.003036671735269028, 0.009660459824954734, 0.0005392109203306021,
                4.089375323021329e-27)),
            "pols_pg2": (6.334279614555214, 0.025235927198950656, (
                0.0, 0.007860587213909765, 0.024776172668163152, 0.0012498648636166338,
                1.9178959067529993e-38)),
            "pols_pg3": (7.189699251274989, 0.028592905718375323, (
                0.0, 0.009374804148909871, 0.028296401960023643, 0.0012003259519755443,
                4.002478680515265e-50)),
            "pols_pg4": (5.403580331001797, 0.021408500187363115, (
                0.0, 0.008335572707825582, 0.02136866995787129, 0.00042686307901057167,
                1.268483162108092e-78)),
            "pols_pg5": (4.276962117377196, 0.01823543936432631, (
                0.0, 0.008214323953951205, 0.016133887766730123, 8.45413251982984e-05,
                1.5426036912115968e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.3627549719205422, 0.0015691969368737473, (
                0.00011231465643052767, 0.00045839892733482194, 0.0013713444018897591,
                1.4518892404405193e-05, 0.0)),
            "pols_grad": (0.3627549719205422, 0.0015691969368737473, (
                0.00011231465643052767, 0.00045839892733482194, 0.0013713444018897591,
                1.4518892404405193e-05, 0.0)),
            "pols_reactiv": (0.014796717459143773, 7.045301620135112e-05, (
                0.0, 2.6174959190606466e-05, 5.481598921218993e-05, 6.592773486781989e-07,
                0.0)),
            "pols_death": (0.5326724928319564, 0.0024362074734879226, (
                0.00011449995616280136, 0.00042062684264624717, 0.0019714976444046716,
                0.000188023937641811, 1.4921975374104257e-22)),
            "pols_lapse": (0.46732750716804294, 0.005141846321359934, (
                0.005141846321359934, 0.0009623560492892728, 0.0002535572679529089,
                3.055665490339055e-07, 2.0868233951651537e-26)),
            "mort_rate": (98.7768402108, 1.0, (
                0.0013732116, 0.006689984, 0.0360563203, 0.1820059793, 1.0)),
            "mort_rate_care_pg5": (308.6382091310258, 1.0, (
                0.012291235905264264, 0.05862354435608663, 0.2814368505385615,
                0.8360349967216899, 1.0)),
            "inc_rate": (146.16401603280002, 0.5, (
                0.0013470207, 0.0095629406, 0.0780925977, 0.5, 0.5)),
            "lapse_rate": (13.680000000000003, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (39920.14362647447, 665.3357271079079, (
                665.3357271079079, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (183.8915819067882, 1.0, (
                1.0, 0.597499436924327, 0.19391107498391236, 0.0007399972389613611,
                2.0268286152762912e-22)),
            "pols_act": (155.99277333039274, 1.0, (
                1.0, 0.5119773506007408, 0.09551283162733248, 3.248542157798963e-05,
                2.0267786193686656e-22)),
            "pols_care": (27.898808576395442, 0.12313200723004722, (
                0.0, 0.08552208632358627, 0.09839824335657989, 0.0007075118173833715,
                4.999590762568139e-27)),
            "pols_prem": (158.8739704676936, 1.0, (
                1.0, 0.5199521595371224, 0.10609995255566698, 0.00016501742055586498,
                2.026828615276291e-22)),
            "premiums": (19456.85631665347, 19456.85631665347, (
                19456.85631665347, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (14414.513550002714, 65.6841577636963, (
                0.0, 46.97530045499543, 48.55743280719278, 0.25366044735889326,
                7.034306732932548e-36)),
            "claims_lapse": (1734.853481758546, 10.707960889188893, (
                0.0, 7.812907000712638, 1.3766783890660743, 0.0005066284997114382,
                3.474485695655275e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1504.014612979157, 1072.1270974159409, (
                1072.1270974159409, 1.437653371853077, 0.562011016941932,
                0.0025834368050004896, 8.523349526621167e-22)),
            "claim_expenses": (49.622033373258134, 0.225628458348935, (
                0.0, 0.13994084921772948, 0.1908767390624995, 0.0015055029398685544,
                7.395279318423317e-38)),
            "net_cf": (1753.8526385397981, 18384.729219237528, (
                18384.729219237528, -56.365801676778865, -50.68699895226329,
                -0.2582560156034738, -1.1997835222276513e-21)),
            "liability_cf": (-1753.8526385397981, 18384.729219237528, (
                -18384.729219237528, 56.365801676778865, 50.68699895226329,
                0.2582560156034738, 1.1997835222276513e-21)),
        },
        "result_states": {
            "pols_pg1": (2.8811971373008665, 0.012090218997315378, (
                0.0, 0.007974808936381573, 0.010587120928334495, 0.00013253199897787535,
                4.999590762544692e-27)),
            "pols_pg2": (7.296048360547546, 0.031142662198151837, (
                0.0, 0.02027130981620379, 0.02732287381343195, 0.00027156332870838343,
                2.3447689109693607e-38)),
            "pols_pg3": (8.106347559636328, 0.035417989567993836, (
                0.0, 0.023309979924391443, 0.030420084311046546, 0.0002305602874569704,
                4.893273201271871e-50)),
            "pols_pg4": (5.770761027561667, 0.02641354302178224, (
                0.0, 0.018908280394683577, 0.019670543184507863, 6.377958888899696e-05,
                1.5507539226454193e-78)),
            "pols_pg5": (3.844454491349034, 0.019996487754291133, (
                0.0, 0.01505770725192588, 0.010397621119259032, 9.076613351145319e-06,
                1.8857952087919966e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.42801187406104946, 0.0019177080551523481, (
                0.0004562657307420206, 0.0012667052925332304, 0.0013485277000483645,
                1.8021974775964037e-06, 0.0)),
            "pols_grad": (0.42801187406104946, 0.0019177080551523481, (
                0.0004562657307420206, 0.0012667052925332304, 0.0013485277000483645,
                1.8021974775964037e-06, 0.0)),
            "pols_reactiv": (0.016727687796178795, 8.863201699006986e-05, (
                0.0, 6.869756461905424e-05, 3.591608169708233e-05, 1.1922723593660426e-07,
                0.0)),
            "pols_death": (0.6208215458957096, 0.0029841309603118146, (
                0.0003553948713998632, 0.0012458797252924367, 0.002632403574530715,
                4.870608129397583e-05, 1.8241495459700786e-22)),
            "pols_lapse": (0.3791784541042912, 0.005138838450931046, (
                0.005138838450931046, 0.0008580135175141091, 0.00011792572985251055,
                3.7846742624666945e-08, 2.551054966441243e-26)),
            "mort_rate": (98.48790165, 1.0, (
                0.0042573817, 0.0164780261, 0.0626574248, 0.2458934902, 1.0)),
            "mort_rate_care_pg5": (306.06520997974496, 1.0, (
                0.037670365290121244, 0.13889401737892015, 0.44142037162977477,
                0.9211332020448522, 1.0)),
            "inc_rate": (145.83538248600001, 0.5, (
                0.0054624383, 0.0293090187, 0.1572591801, 0.5, 0.5)),
            "lapse_rate": (11.88, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (19456.85631665347, 19456.85631665347, (
                19456.85631665347, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 720, "months": (0, 179, 359, 539, 719),
        "result_cf": {
            "pols_if": (224.03063705338064, 1.0, (
                1.0, 0.580401663001448, 0.2370752871280435, 0.0017883322569184703,
                1.6982440304226157e-23)),
            "pols_act": (210.1978450490438, 1.0, (
                1.0, 0.5564515176326108, 0.18514880498023292, 0.0004145436147974543,
                1.6982315849971606e-23)),
            "pols_care": (13.832792004336863, 0.052897735982905474, (
                0.0, 0.023950145368837213, 0.05192648214781056, 0.001373788642121016,
                1.244542545520179e-28)),
            "pols_prem": (212.96083960420683, 1.0, (
                1.0, 0.5603578694921374, 0.1957385342287204, 0.0008234662945456673,
                1.6982440304226157e-23)),
            "premiums": (14305.305717806716, 67.17340964842876, (
                67.17340964842876, 37.641148717116124, 13.14842474372883,
                0.0553150387351898, 1.1407684193857708e-21)),
            "claims_annuity": (6314.092257477307, 24.644982035322577, (
                0.0, 12.362245760363704, 22.913868829116133, 0.4135551419491405,
                1.549090122432391e-37)),
            "claims_lapse": (1663.3130547853666, 6.658956585415612, (
                0.0, 5.649802872007471, 3.571662435001026, 0.012292089969895403,
                7.236662948430434e-23)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1687.8905710339707, 709.3360035979549, (
                709.3360035979549, 2.578708498549056, 1.134669156879733,
                0.00864034880450438, 1.1710382510207036e-22)),
            "claim_expenses": (24.488438622865374, 0.09752607753447909, (
                0.0, 0.03754248154442575, 0.09679881671245918, 0.002824823447635082,
                1.890037352566653e-39)),
            "net_cf": (4615.521395887208, 642.1625939495261, (
                -642.1625939495261, 17.01284910465147, -14.568574493980522,
                -0.38199736543598556, 9.51297964799396e-22)),
            "liability_cf": (-4615.521395887208, 642.1625939495261, (
                642.1625939495261, -17.01284910465147, 14.568574493980522,
                0.38199736543598556, -9.51297964799396e-22)),
        },
        "result_states": {
            "pols_pg1": (1.3059667837578148, 0.005050318483381426, (
                0.0, 0.001842671007490636, 0.005045719170511086, 0.00027413655746326177,
                1.2445425455150152e-28)),
            "pols_pg2": (3.290049557235794, 0.012836475497057402, (
                0.0, 0.004909146330050219, 0.012826553997168252, 0.0004987147312760651,
                5.163633741422712e-40)),
            "pols_pg3": (3.6554104469014206, 0.014317678348124462, (
                0.0, 0.005983321987368179, 0.014258098876569524, 0.00035705605900603695,
                1.115473523290874e-51)),
            "pols_pg4": (2.4998611127231527, 0.009993801315050673, (
                0.0, 0.005013937296910597, 0.009260987335617414, 9.472991610959198e-05,
                5.5102070892452155e-80)),
            "pols_pg5": (1.6244763323134932, 0.007394477768926584, (
                0.0, 0.0041373878949816, 0.004991112689967836, 1.4365255981108601e-05,
                1.1380190079717304e-113)),
            "pols_karenz": (1.4570277714051887, 0.00587021971614863, (
                0.0, 0.0020636808520359835, 0.005544010077976439, 0.00013478612228495147,
                0.0)),
            "pols_entry": (0.25372280115637397, 0.0010581924446318117, (
                0.0, 0.00034434148425733694, 0.0009283649245072723, 2.0808867182483748e-05,
                0.0)),
            "pols_grad": (0.22817701815095795, 0.0009442685910852588, (
                0.0, 0.0003407142337013741, 0.000893503751244716, 2.095890590669224e-05,
                0.0)),
            "pols_reactiv": (0.009733933789979665, 4.6956207701296255e-05, (
                0.0, 1.9242675627993425e-05, 3.4624767606237666e-05, 3.673403197497673e-07,
                0.0)),
            "pols_death": (0.5412542463343011, 0.002126543483516834, (
                0.0002344966263955195, 0.0006782182249179255, 0.0019129544924474944,
                0.00010063022118136629, 1.5284207914332852e-23)),
            "pols_lapse": (0.458745753665699, 0.005141806812664375, (
                0.005141806812664375, 0.000934530311849639, 0.00023077594508739106,
                4.841016215242166e-07, 2.1375211272082004e-27)),
            "mort_rate": (123.59402885280001, 1.0, (
                0.0028103331, 0.0121607383, 0.0573696547, 0.2482018675, 1.0)),
            "mort_rate_care_pg5": (357.0510283588889, 1.0, (
                0.025010527523967707, 0.10427117771133487, 0.41241222883494644,
                0.9232795426426464, 1.0)),
            "inc_rate": (133.2031969188, 0.5, (
                0.0010725791, 0.0074043389, 0.0586780759, 0.4650133726, 0.5)),
            "lapse_rate": (13.680000000000003, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (48364.85494686872, 67.17340964842876, (
                67.17340964842876, 67.17340964842876, 67.17340964842876, 67.17340964842876,
                67.17340964842876)),
        },
    },
    8: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (268.9561312879407, 1.0, (
                1.0, 0.6046379974753948, 0.33954478254318116, 0.007336382024793916,
                1.5232769853756292e-22)),
            "pols_act": (244.71434726729876, 1.0, (
                1.0, 0.5816278445259877, 0.25079728097729914, 0.0007168270919324325,
                1.5232394144974868e-22)),
            "pols_care": (24.24178402064194, 0.09212026128203019, (
                0.0, 0.02301015294940706, 0.08874750156588203, 0.006619554932861483,
                3.757087814243442e-27)),
            "pols_prem": (247.01474037073314, 1.0, (
                1.0, 0.5834485264700411, 0.25898818324651984, 0.0016763120946210281,
                1.523276985375629e-22)),
            "premiums": (17794.54113046655, 72.03837756305367, (
                72.03837756305367, 42.03068523845614, 18.657088529082127,
                0.12075880358582297, 1.0973440260559975e-20)),
            "claims_annuity": (15101.443876904294, 57.19833238551797, (
                0.0, 15.632911177837814, 56.7829989454969, 3.0488791891021667,
                7.363951925887462e-36)),
            "claims_lapse": (2459.3727721205787, 8.346049728895473, (
                0.0, 7.195293090008283, 5.793354529832004, 0.02479786827329565,
                7.541161412631031e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2093.274165764337, 868.6216820835357, (
                868.6216820835357, 2.799286942354745, 1.660072145933579,
                0.03390532900199786, 1.1300746091908554e-21)),
            "claim_expenses": (52.671941822269005, 0.21100219765807157, (
                0.0, 0.040433908451339616, 0.1957942436765149, 0.01752240761060781,
                6.948077660047333e-38)),
            "net_cf": (-1912.2216261449303, 796.583304520482, (
                -796.583304520482, 16.362760119803955, -45.77513133585686,
                -3.004345990402245, 9.08924951010601e-21)),
            "liability_cf": (1912.2216261449303, 796.583304520482, (
                796.583304520482, -16.362760119803955, 45.77513133585686, 3.004345990402245,
                -9.08924951010601e-21)),
        },
        "result_states": {
            "pols_pg1": (2.300393103434358, 0.00901533705152081, (
                0.0, 0.0018206819440534155, 0.008190902269220727, 0.0009594850026885957,
                3.757087814225822e-27)),
            "pols_pg2": (5.879287915252238, 0.023176435392423114, (
                0.0, 0.0047321463216019105, 0.020800723769434766, 0.0022910803751714525,
                1.7620551437632977e-38)),
            "pols_pg3": (6.701376612123324, 0.02624788906725512, (
                0.0, 0.005698531591970191, 0.023937148926766422, 0.0022668271310871757,
                3.677254245510407e-50)),
            "pols_pg4": (5.100353636763387, 0.019635779956754917, (
                0.0, 0.0052134496491026425, 0.01915570785949188, 0.0008953495113430692,
                1.1654128169894683e-78)),
            "pols_pg5": (4.260372753068637, 0.017030304347881012, (
                0.0, 0.0055453434426789, 0.01666301874096822, 0.00020681291257118999,
                1.4172619133320053e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.3352770638741779, 0.0014417100332730659, (
                5.5757843601980936e-05, 0.0003053649564011223, 0.0012666670872238063,
                3.9936073292905184e-05, 0.0)),
            "pols_grad": (0.3352770638741779, 0.0014417100332730659, (
                5.5757843601980936e-05, 0.0003053649564011223, 0.0012666670872238063,
                3.9936073292905184e-05, 0.0)),
            "pols_reactiv": (0.013768143823795764, 6.463795559581344e-05, (
                0.0, 1.5695473749483756e-05, 5.7207066856020363e-05, 1.2991926697810078e-06,
                0.0)),
            "pols_death": (0.49396805992802123, 0.002238226545539432, (
                6.498481943143201e-05, 0.0002772217476752405, 0.001603103942211326,
                0.00033110941851487754, 1.3709521366421605e-22)),
            "pols_lapse": (0.5060319400719796, 0.005142391850757617, (
                0.005142391850757617, 0.0009775042797254842, 0.0003133831795816076,
                8.406138079225767e-07, 1.917262909869899e-26)),
            "mort_rate": (98.8362578856, 1.0, (
                0.0007795609, 0.0047668866, 0.0288524512, 0.1642128564, 1.0)),
            "mort_rate_care_pg5": (309.1708012242791, 1.0, (
                0.006994210101501364, 0.04209297795914346, 0.23163607740650038,
                0.8009962879908317, 1.0)),
            "inc_rate": (146.21816599320002, 0.5, (
                0.0006689107, 0.0062832997, 0.0590211157, 0.5, 0.5)),
            "lapse_rate": (14.580000000000004, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (56189.93449918188, 72.03837756305367, (
                72.03837756305367, 72.03837756305367, 72.03837756305367, 72.03837756305367,
                72.03837756305367)),
        },
    },
    9: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (262.16002023892617, 1.0, (
                1.0, 0.5837874220994819, 0.32982502450438883, 0.005585193240229858,
                2.960762319801243e-23)),
            "pols_act": (246.90453776142672, 1.0, (
                1.0, 0.567135361732812, 0.2753444773565649, 0.001747343103608642,
                2.9607439212628087e-23)),
            "pols_care": (15.255482477499463, 0.05590219313595926, (
                0.0, 0.016652060366669927, 0.054480547147823896, 0.003837850136621216,
                1.83985384348193e-28)),
            "pols_prem": (167.84664237615263, 1.0, (
                1.0, 0.5685138596913824, 0.0, 0.0, 0.0)),
            "premiums": (104555.13559316086, 622.9206263110563, (
                622.9206263110563, 354.1390095454719, 0.0, 0.0, 0.0)),
            "claims_annuity": (7666.562414583454, 27.279508399916956, (
                0.0, 9.729824148853123, 27.222664558673056, 1.3492549132328644,
                2.354751060769446e-37)),
            "claims_lapse": (8707.432058978835, 69.52358239215056, (
                0.0, 60.6535875004615, 0.0, 0.0, 0.0)),
            "claims_death": (84405.8580602257, 358.6019825418795, (
                0.08642424998208757, 58.572712727786616, 296.75272876888187,
                40.834769989438975, 3.983733720974335e-18)),
            "expenses": (7549.3342358718755, 3758.211376655669, (
                3758.211376655669, 12.109487037892945, 1.068860764270143,
                0.023054139789006608, 1.5566373620553351e-22)),
            "claim_expenses": (32.09324545156409, 0.12398882059465886, (
                0.0, 0.02914512702931031, 0.1174418112761349, 0.009459070520282003,
                3.0950588764025773e-39)),
            "net_cf": (-3806.1444219505647, 3135.377174594595, (
                -3135.377174594595, 213.04425300344838, -325.1616959031012,
                -42.21653811298112, -3.983889384710541e-18)),
            "liability_cf": (3806.1444219505647, 3135.377174594595, (
                3135.377174594595, -213.04425300344838, 325.1616959031012,
                42.21653811298112, 3.983889384710541e-18)),
        },
        "result_states": {
            "pols_pg1": (1.7394627715267674, 0.006820206336356148, (
                0.0, 0.00137849795857037, 0.006160878734709514, 0.0007823909891681429,
                1.839853843474081e-28)),
            "pols_pg2": (4.187706654017665, 0.016418862041711318, (
                0.0, 0.0035575330152674183, 0.014948299125697345, 0.0015085687998382372,
                7.849170202535362e-40)),
            "pols_pg3": (4.362812547486493, 0.016796815244255102, (
                0.0, 0.004231134941419513, 0.015843364321130794, 0.001124192296103226,
                1.7674206188767756e-51)),
            "pols_pg4": (2.9466254393345186, 0.01087688803986278, (
                0.0, 0.003751590711397937, 0.010846049223551158, 0.00035243970512731913,
                9.199236398913776e-80)),
            "pols_pg5": (2.0188750651340173, 0.0076314443623608855, (
                0.0, 0.003733303740014688, 0.006681955742735086, 7.025834638429092e-05,
                1.9457466987375843e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.2829315114418004, 0.001220457692355623, (
                4.483961393151778e-05, 0.00023174397420721885, 0.0010410435635939015,
                7.322490921096607e-05, 0.0)),
            "pols_grad": (0.2829315114418004, 0.001220457692355623, (
                4.483961393151778e-05, 0.00023174397420721885, 0.0010410435635939015,
                7.322490921096607e-05, 0.0)),
            "pols_reactiv": (0.010346369888735201, 4.843168513308735e-05, (
                0.0, 1.1880493381596368e-05, 4.297922776903849e-05, 1.054328283846326e-06,
                0.0)),
            "pols_death": (0.5916425736490047, 0.002398660221136606, (
                0.00013874038895435694, 0.000482200898631874, 0.0019849554678034397,
                0.0002731405379263098, 2.664687891675472e-23)),
            "pols_lapse": (0.40835742635099537, 0.005142068677512438, (
                0.005142068677512438, 0.0009529231625656822, 0.0, 0.0, 0.0)),
            "mort_rate": (123.71849940839999, 1.0, (
                0.0016636521, 0.0088901599, 0.0467640561, 0.2265222307, 1.0)),
            "mort_rate_care_pg5": (358.16181213839855, 1.0, (
                0.014873616139749135, 0.07722442223991588, 0.35016411476551357,
                0.9009098411718726, 1.0)),
            "inc_rate": (133.24654995359998, 0.5, (
                0.00053798, 0.004894275, 0.0445256828, 0.4050725405, 0.5)),
            "lapse_rate": (6.480000000000001, 0.06, (
                0.06, 0.02, 0.0, 0.0, 0.0)),
            "premium_pp": (149500.9503146535, 622.9206263110563, (
                622.9206263110563, 622.9206263110563, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 744, "months": (0, 185, 371, 557, 743),
        "result_cf": {
            "pols_if": (252.78847257747086, 1.0, (
                1.0, 0.6081869764603731, 0.31971830417799196, 0.004948600768379847,
                1.6016112636673747e-22)),
            "pols_act": (227.66625272810666, 1.0, (
                1.0, 0.5775437904548206, 0.22348885622720974, 0.0003911267083684172,
                1.6015717606514237e-22)),
            "pols_care": (25.122219849364235, 0.09685181133473622, (
                0.0, 0.030643186005552436, 0.0962294479507822, 0.00455747406001143,
                3.9503015950903015e-27)),
            "pols_prem": (230.07400237939106, 1.0, (
                1.0, 0.5800328289588306, 0.23259035555346255, 0.0010764222037710118,
                1.6016112636673745e-22)),
            "premiums": (17255.55017845433, 75.0, (
                75.0, 43.50246217191229, 17.44427666650969, 0.08073166528282588,
                1.2012084477505309e-20)),
            "claims_annuity": (13591.806463600791, 52.35151458235511, (
                0.0, 18.050739842521665, 52.35151458235511, 1.8198731361825078,
                5.558013802033493e-36)),
            "claims_lapse": (2073.714164939982, 7.797493097265098, (
                0.0, 6.584345235706262, 4.776520834514316, 0.012746571991847028,
                7.480243731419726e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1991.3543566451917, 836.75, (
                836.75, 2.83528701494152, 1.536553468894783, 0.022175472014104556,
                1.1656350796718401e-21)),
            "claim_expenses": (52.357186530466684, 0.21216049022670763, (
                0.0, 0.05312738729447691, 0.20708909055409014, 0.011592544275552008,
                6.986270674665395e-38)),
            "net_cf": (-453.68199326210106, 761.75, (
                -761.75, 15.978962691448366, -41.4274013098086, -1.7856560591811854,
                1.0098425024691491e-20)),
            "liability_cf": (453.68199326210106, 761.75, (
                761.75, -15.978962691448366, 41.4274013098086, 1.7856560591811854,
                -1.0098425024691491e-20)),
        },
        "result_states": {
            "pols_pg1": (2.407749651284446, 0.009479893117833019, (
                0.0, 0.0024890385040099816, 0.009101499326252822, 0.0006852954954025948,
                3.950301595071775e-27)),
            "pols_pg2": (6.148982376075372, 0.024372288184128812, (
                0.0, 0.006447539877188588, 0.023260969186144415, 0.0016082876205665523,
                1.8526712673380535e-38)),
            "pols_pg3": (6.993350645515704, 0.027607689109113428, (
                0.0, 0.0077114806727193435, 0.026664764987883092, 0.001563663563006796,
                3.8663615047588275e-50)),
            "pols_pg4": (5.286802993873543, 0.020661715959361757, (
                0.0, 0.00693755763451644, 0.020645492471726534, 0.0005786892501053668,
                1.225345046237563e-78)),
            "pols_pg5": (4.28533418261517, 0.017760026462289434, (
                0.0, 0.007057569317118086, 0.016556721978775335, 0.00012153813093011896,
                1.4901447069710091e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.351426649117074, 0.0015158431567826934, (
                8.487377101703665e-05, 0.0004015558632819457, 0.0013037554552834507,
                2.1771271886180394e-05, 0.0)),
            "pols_grad": (0.351426649117074, 0.0015158431567826934, (
                8.487377101703665e-05, 0.0004015558632819457, 0.0013037554552834507,
                2.1771271886180394e-05, 0.0)),
            "pols_reactiv": (0.014381359245307628, 6.800071773509049e-05, (
                0.0, 2.14555265229319e-05, 5.7286004327209e-05, 8.378906662222773e-07,
                0.0)),
            "pols_death": (0.5168133201573123, 0.002353282513873711, (
                9.128717407927867e-05, 0.0003636035015808035, 0.001787211664691819,
                0.00024828229897922517, 1.4414531336596505e-22)),
            "pols_lapse": (0.48318667984268754, 0.00514210683382185, (
                0.00514210683382185, 0.0009703866657980602, 0.00027896604791048337,
                4.5801140815648545e-07, 2.0158578520008962e-26)),
            "mort_rate": (98.8046940864, 1.0, (
                0.0010949427, 0.0059755482, 0.0322572471, 0.1820059793, 1.0)),
            "mort_rate_care_pg5": (308.88772970785163, 1.0, (
                0.009811434005511432, 0.05251223883544598, 0.2555434600968016,
                0.8360349967216899, 1.0)),
            "inc_rate": (146.19028523160003, 0.5, (
                0.0010180564, 0.0083136212, 0.0678904429, 0.5, 0.5)),
            "lapse_rate": (14.040000000000003, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (55800.0, 75.0, (
                75.0, 75.0, 75.0, 75.0, 75.0)),
        },
    },
    11: {"rows": 576, "months": (0, 143, 287, 431, 575),
        "result_cf": {
            "pols_if": (182.478608024448, 1.0, (
                1.0, 0.6465352312742771, 0.1478024229260441, 0.00022918232472963763,
                2.846640606552587e-23)),
            "pols_act": (163.48899457088976, 1.0, (
                1.0, 0.5732194569723745, 0.09313049407699313, 3.060916401308248e-05,
                2.846619745377846e-23)),
            "pols_care": (18.98961345355822, 0.08657137061713475, (
                0.0, 0.07331577430190259, 0.05467192884905096, 0.00019857316071655515,
                2.086117474113228e-28)),
            "pols_prem": (165.85945171564347, 1.0, (
                1.0, 0.581175845492313, 0.10088262013048571, 8.710574660105778e-05,
                2.846640606552587e-23)),
            "premiums": (9752.535760879835, 58.8, (
                58.8, 34.17313971494801, 5.93189806367256, 0.005121817900142197,
                1.673824676652921e-21)),
            "claims_annuity": (8958.940696470945, 42.35246306495954, (
                0.0, 37.31907412371581, 23.428949303802533, 0.05767127113755076,
                2.596607863668365e-37)),
            "claims_lapse": (2662.3319489343176, 11.506922800120742, (
                10.117987502729331, 10.572180053094353, 2.4945654664671935,
                0.000975351766484691, 1.2033957804108226e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (715.8185017960922, 3.764, (
                3.764, 2.5692957503333567, 0.6000009378388353, 0.000936092295395476,
                1.6641144905231818e-22)),
            "claim_expenses": (31.838360842977544, 0.1481366775801762, (
                0.0, 0.11707196057372846, 0.10048323634347935, 0.0003637914031174536,
                2.649766245383905e-39)),
            "net_cf": (-2616.393747164496, 44.91801249727066, (
                44.91801249727066, -16.404482172769242, -20.69210088077948,
                -0.054824688702406185, 1.3870736495595204e-21)),
            "liability_cf": (2616.393747164496, 44.91801249727066, (
                -44.91801249727066, 16.404482172769242, 20.69210088077948,
                0.054824688702406185, -1.3870736495595204e-21)),
        },
        "result_states": {
            "pols_pg1": (2.3704571447536966, 0.010263561404834913, (
                0.0, 0.007956388519938485, 0.007752126053492583, 5.6496582587975294e-05,
                2.0861174741045726e-28)),
            "pols_pg2": (5.638705784923122, 0.024931280994050047, (
                0.0, 0.019547322990903535, 0.018144344287158054, 8.263256320526687e-05,
                8.655359545530055e-40)),
            "pols_pg3": (5.676133148980522, 0.025986776581774687, (
                0.0, 0.021140812971425466, 0.01728901380154568, 4.811056829279161e-05,
                1.8697775806998027e-51)),
            "pols_pg4": (3.5002199535885428, 0.017064953970704212, (
                0.0, 0.015147116315612403, 0.008581222359889458, 1.002891440378598e-05,
                9.23633847098811e-80)),
            "pols_pg5": (1.8040974213123393, 0.010071451998474472, (
                0.0, 0.00952413350402271, 0.0029052223469651834, 1.3045322267354116e-06,
                1.9075766073208865e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.3922179968311547, 0.001773815582103676, (
                0.000469225138155612, 0.0012376795710589985, 0.0011074229146043192,
                1.6905464965449275e-06, 0.0)),
            "pols_grad": (0.3922179968311547, 0.001773815582103676, (
                0.000469225138155612, 0.0012376795710589985, 0.0011074229146043192,
                1.6905464965449275e-06, 0.0)),
            "pols_reactiv": (0.013841275486171313, 7.785442779040282e-05, (
                0.0, 6.847569138106268e-05, 2.3684326924641932e-05, 5.048495719185345e-08,
                0.0)),
            "pols_death": (0.795221086300319, 0.003534989400034268, (
                0.0008259876218057497, 0.002304110504714511, 0.002602492239787349,
                1.7233583043564836e-05, 2.5619784971013898e-23)),
            "pols_lapse": (0.20477891369968154, 0.0012570467637291508, (
                0.0012570467637291508, 0.0007181388216337629, 0.00011478512652339696,
                3.526278715193507e-08, 3.582968248045715e-27)),
            "mort_rate": (122.82612787320001, 1.0, (
                0.0098692521, 0.0309812312, 0.1049833018, 0.3235423538, 1.0)),
            "mort_rate_care_pg5": (350.30353704832874, 1.0, (
                0.0853963563481619, 0.24666230252384558, 0.6314637251820814,
                0.97034038625661, 1.0)),
            "inc_rate": (132.8345471856, 0.5, (
                0.0056185081, 0.0256377574, 0.1342986651, 0.5, 0.5)),
            "lapse_rate": (8.64, 0.015, (
                0.015, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (33868.8, 58.8, (
                58.8, 58.8, 58.8, 58.8, 58.8)),
        },
    },
    12: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (37.528336641219425, 1.0, (
                1.0, 0.07847746642286477, 0.00032471492573867596, 8.915735919621767e-08,
                3.9847861059287295e-24)),
            "pols_act": (0.0021703938505958226, 3.125524733707123e-05, (
                0.0, 2.4400496333177764e-05, 5.230646155305454e-07, 1.2384895090809616e-09,
                3.984624735168757e-24)),
            "pols_care": (37.52616624736883, 1.0, (
                1.0, 0.07845306592653159, 0.00032419186112314543, 8.791886968713671e-08,
                1.6137075997218483e-28)),
            "pols_prem": (0.0363470319598572, 0.0005048952890185165, (
                0.0, 0.00029118037220238674, 9.8517704259901e-06, 2.6803612179956046e-08,
                3.984786105928729e-24)),
            "premiums": (3.21489497684937, 0.04465798831368779, (
                0.0, 0.025754903921301107, 0.0008713890941788244, 2.3707794973171125e-06,
                3.524543310693961e-22)),
            "claims_annuity": (21748.407277305607, 500.0, (
                500.0, 51.126089108492444, 0.17505398605098926, 2.5072953381579164e-05,
                2.2387205496457164e-37)),
            "claims_lapse": (0.06493224731392257, 0.0009127261003324237, (
                0.0, 0.0007452002123927364, 1.9123252794038496e-05, 5.0913232363255666e-08,
                2.0494661108973123e-23)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (77.84687386487032, 2.0, (
                2.0, 0.17410591214389443, 0.0008191632076011836, 3.1188414777950485e-07,
                2.247177648565961e-23)),
            "claim_expenses": (58.254120715244014, 1.5, (
                1.5, 0.12951760096726528, 0.0005767210933615304, 1.2628516451828915e-07,
                1.6711452311407608e-39)),
            "net_cf": (-21881.35830915619, 503.5, (
                -503.5, -51.404702917894696, -0.1755976045105672, -2.3191256428923104e-05,
                3.0948789347476313e-22)),
            "liability_cf": (21881.35830915619, 503.5, (
                503.5, 51.404702917894696, 0.1755976045105672, 2.3191256428923104e-05,
                -3.0948789347476313e-22)),
        },
        "result_states": {
            "pols_pg1": (0.03417663810926139, 0.0004782889625084297, (
                0.0, 0.00026677987586920895, 9.328705810459555e-06, 2.5565122670875085e-08,
                1.613707599714386e-28)),
            "pols_pg2": (0.8349878513333971, 0.014351803865849213, (
                0.0, 0.003604287887651935, 5.045216932241345e-05, 3.57337392750416e-08,
                7.462401832127332e-40)),
            "pols_pg3": (25.915959918625393, 1.0, (
                1.0, 0.034623415651644486, 0.00016956141058883662, 2.271443034742988e-08,
                1.5033414954797562e-51)),
            "pols_pg4": (8.804443506831529, 0.16747083777074118, (
                0.0, 0.028901950379965406, 7.884778176635564e-05, 3.639843873753579e-09,
                4.201462579642362e-80)),
            "pols_pg5": (1.9365983324692462, 0.03437964540609146, (
                0.0, 0.01105663213140056, 1.600179363508017e-05, 2.657335200365587e-10,
                4.06401236979744e-114)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (6.272205548824104e-05, 8.823392518218282e-07, (
                0.0, 7.585495779382478e-07, 2.9054201090700478e-08, 6.793784814736942e-11,
                0.0)),
            "pols_grad": (6.272205548824104e-05, 8.823392518218282e-07, (
                0.0, 7.585495779382478e-07, 2.9054201090700478e-08, 6.793784814736942e-11,
                0.0)),
            "pols_reactiv": (8.452307284461088e-05, 1.4190652067628003e-06, (
                0.0, 5.431423564390296e-07, 9.297197946218277e-09, 1.2381286394963878e-11,
                0.0)),
            "pols_death": (0.9999972647323211, 0.017049115680930753, (
                0.01654361938029632, 0.0037049717701911323, 2.677231037865532e-05,
                9.964893060235214e-09, 3.586319263998197e-24)),
            "pols_lapse": (2.7352676788924248e-06, 3.938984061045423e-08, (
                0.0, 3.015534316626021e-08, 6.202068321428652e-10, 1.420221978604175e-12,
                5.015346334777916e-28)),
            "mort_rate": (93.212676456, 1.0, (
                0.0561382556, 0.1077559088, 0.2227491806, 0.4270415777, 1.0)),
            "mort_rate_care_pg5": (263.6006936463123, 1.0, (
                0.4054676963953927, 0.6416122760848912, 0.8964736989700698,
                0.9933456142936685, 1.0)),
            "inc_rate": (135.3543438, 0.5, (
                0.1367145633, 0.3166810997, 0.5, 0.5, 0.5)),
            "lapse_rate": (4.86, 0.015, (
                0.015, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (28657.800000000007, 88.45, (
                88.45, 88.45, 88.45, 88.45, 88.45)),
        },
    },
    13: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (138.21034963511883, 1.0, (
                1.0, 0.5016858605567898, 0.08694771733556525, 9.173849706004283e-05,
                2.4521927953118192e-23)),
            "pols_act": (122.40511860081195, 1.0, (
                1.0, 0.4282837832740413, 0.05023210228476817, 1.1414427870795028e-05,
                2.4521748213495365e-23)),
            "pols_care": (15.80523103430686, 0.07751423393143783, (
                0.0, 0.07340207728274845, 0.036715615050797075, 8.032406918924781e-05,
                1.7973962282828953e-28)),
            "pols_prem": (124.42623853951643, 1.0, (
                1.0, 0.4366383197701526, 0.05574050147145594, 3.6170115942681136e-05,
                2.4521927953118192e-23)),
            "premiums": (35228.83650962325, 283.1302860484282, (
                283.1302860484282, 123.62553237622838, 15.781824126096154,
                0.010240855273256124, 6.942900475825301e-21)),
            "claims_annuity": (11013.96135883418, 56.529195749388904, (
                0.0, 54.518814797692954, 22.839799639980278, 0.03325755893208291,
                3.3557292348020084e-37)),
            "claims_lapse": (2239.482556237298, 14.385869484396952, (
                0.0, 12.363082773835405, 2.746498083570962, 0.0009977295636814489,
                3.3032622818158902e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3069.2912487660233, 1709.2756248720225, (
                1709.2756248720225, 4.893623125619179, 0.7162472390108549,
                0.0006101064315989619, 3.0401031645977557e-22)),
            "claim_expenses": (25.501408884975547, 0.12668896263927915, (
                0.0, 0.11521957782590306, 0.06535719394162334, 0.00013759704040988273,
                2.1832261327338374e-39)),
            "net_cf": (18880.599936900773, 1426.1453388235943, (
                -1426.1453388235943, 51.73479210125494, -10.586078030407565,
                -0.02476213669451708, 6.3085639311839366e-21)),
            "liability_cf": (-18880.599936900773, 1426.1453388235943, (
                1426.1453388235943, -51.73479210125494, 10.586078030407565,
                0.02476213669451708, -6.3085639311839366e-21)),
        },
        "result_states": {
            "pols_pg1": (2.0211199387044627, 0.009161585242530086, (
                0.0, 0.00835453649611129, 0.005508399186687772, 2.475568807188611e-05,
                1.7973962282754382e-28)),
            "pols_pg2": (4.784176718323276, 0.02231287867133298, (
                0.0, 0.020318290685242105, 0.01261608540358228, 3.347951004141889e-05,
                7.457176077310946e-40)),
            "pols_pg3": (4.7567315335117915, 0.02333057694461662, (
                0.0, 0.021594044971004974, 0.011627038545767606, 1.8178600323491087e-05,
                1.6108523322445748e-51)),
            "pols_pg4": (2.8567228805230256, 0.015209753585170535, (
                0.0, 0.014727353158679563, 0.005343614861590881, 3.486871887603954e-06,
                7.956764823197548e-80)),
            "pols_pg5": (1.386479963244305, 0.00846292455787211, (
                0.0, 0.008407851971710512, 0.0016204770531685398, 4.233988648477633e-07,
                1.643257570345957e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.33754506485922053, 0.0015667924920399659, (
                0.0007107055113272806, 0.0014070021768401737, 0.0008041927865112836,
                6.293017600554206e-07, 0.0)),
            "pols_grad": (0.33754506485922053, 0.0015667924920399659, (
                0.0007107055113272806, 0.0014070021768401737, 0.0008041927865112836,
                6.293017600554206e-07, 0.0)),
            "pols_reactiv": (0.011636897267877878, 7.088110923079309e-05, (
                0.0, 6.470568836259053e-05, 1.3713332580577912e-05, 1.995329878777571e-08,
                0.0)),
            "pols_death": (0.67817579862102, 0.0031296184177618874, (
                0.0011314138201946157, 0.002603123351766836, 0.001966416992032908,
                7.481337695786592e-06, 2.2069751968491363e-23)),
            "pols_lapse": (0.3218242013789797, 0.00513353878846318, (
                0.00513353878846318, 0.0007155965629084698, 6.152000489198586e-05,
                1.3103985705548312e-08, 3.0864904024567373e-27)),
            "mort_rate": (122.4303010704, 1.0, (
                0.0134975662, 0.0422038147, 0.1278756605, 0.3521840438, 1.0)),
            "mort_rate_care_pg5": (346.89487111523135, 1.0, (
                0.11512189484556712, 0.3216435994936253, 0.7081191087525649,
                0.9799060754464571, 1.0)),
            "inc_rate": (132.6008741028, 0.5, (
                0.0085, 0.038786264, 0.1769852089, 0.5, 0.5)),
            "lapse_rate": (10.980000000000002, 0.06, (
                0.06, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (152890.35446615127, 283.1302860484282, (
                283.1302860484282, 283.1302860484282, 283.1302860484282, 283.1302860484282,
                283.1302860484282)),
        },
    },
    14: {"rows": 1104, "months": (0, 275, 551, 827, 1103),
        "result_cf": {
            "pols_if": (389.8451970340237, 1.0, (
                1.0, 0.5508565483682263, 0.3696320058317521, 0.0634513073594582,
                1.0025348686436002e-22)),
            "pols_act": (373.27605246444415, 1.0, (
                1.0, 0.5494418193226295, 0.348128640001214, 0.02592130893754647,
                1.0025101416415214e-22)),
            "pols_care": (16.569144569579624, 0.060666735749282594, (
                0.0, 0.0014147290455967644, 0.021503365830538086, 0.03752999842191173,
                2.472700207880537e-27)),
            "pols_prem": (374.80406564178173, 1.0, (
                1.0, 0.549541420036345, 0.34971658439587, 0.030193138294556887,
                1.0025348686436e-22)),
            "premiums": (6910.697465194131, 18.43816035816169, (
                18.43816035816169, 10.132532826082018, 6.448130462999637,
                0.5567059255911924, 1.848489867269926e-21)),
            "claims_annuity": (4598.910791016106, 16.42785375227144, (
                0.0, 0.4465839466604061, 6.686010232535337, 8.914648105126442,
                1.7395259070008272e-36)),
            "claims_lapse": (1688.0575996248645, 3.167878794306256, (
                0.0, 2.0551719716642167, 3.118220404373873, 0.33981298726835163,
                1.7979887826830597e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1768.0861020677928, 373.16016800979486, (
                373.16016800979486, 1.8536796031542326, 1.6579752591830168,
                0.37077078465545754, 8.433464083753776e-22)),
            "claim_expenses": (53.28922212451444, 0.2076813467173004, (
                0.0, 0.0027748501046826095, 0.059180668517743354, 0.13918988437745344,
                6.835463226377099e-38)),
            "net_cf": (-1197.646249639146, 354.7220076516332, (
                -354.7220076516332, 5.77432245449848, -5.073256101610333,
                -9.207715835836511, 8.253445806262406e-22)),
            "liability_cf": (1197.646249639146, 354.7220076516332, (
                354.7220076516332, -5.77432245449848, 5.073256101610333, 9.207715835836511,
                -8.253445806262406e-22)),
        },
        "result_states": {
            "pols_pg1": (1.5280131773376253, 0.005932968206025667, (
                0.0, 9.96007137155407e-05, 0.0015879443946559958, 0.004271829357010417,
                2.4727002078689403e-27)),
            "pols_pg2": (3.911263215066128, 0.01525159177122407, (
                0.0, 0.00026119128791659505, 0.0041216910996367696, 0.010952731651414412,
                1.1596839379965176e-38)),
            "pols_pg3": (4.4787427843859495, 0.01727006130683561, (
                0.0, 0.0003212622931474822, 0.004978446729499612, 0.011962762029671925,
                2.4201587553157454e-50)),
            "pols_pg4": (3.4642166698820978, 0.012916180796053283, (
                0.0, 0.0003139815617802156, 0.004675975345263478, 0.007122318735289508,
                7.670084085424543e-79)),
            "pols_pg5": (3.186908722907824, 0.011387786053076387, (
                0.0, 0.00041869318903693073, 0.0061393082614822295, 0.0032203566485254713,
                9.327615902806028e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.22207138807510007, 0.0009488550617451154, (
                1.272198628022119e-06, 1.5211097855452717e-05, 0.00024204761418830068,
                0.0004973817173437277, 0.0)),
            "pols_grad": (0.22207138807510007, 0.0009488550617451154, (
                1.272198628022119e-06, 1.5211097855452717e-05, 0.00024204761418830068,
                0.0004973817173437277, 0.0)),
            "pols_reactiv": (0.009182558507295782, 4.2524694397306984e-05, (
                0.0, 8.588548333167993e-07, 1.3688090008086967e-05, 1.1811595672893287e-05,
                0.0)),
            "pols_death": (0.3290082463160457, 0.001473494426363108, (
                3.050340901067001e-06, 2.0542191212315073e-05, 0.00023001360828461714,
                0.0011453505442757179, 9.022832573574278e-23)),
            "pols_lapse": (0.6709917536839549, 0.005142990600946682, (
                0.005142990600946682, 0.0006915262199343097, 0.00043767536597955395,
                3.179757559977981e-05, 1.2618341496709474e-26)),
            "mort_rate": (98.91059319, 1.0, (
                3.66035e-05, 0.0004424935, 0.0059755482, 0.0779559403, 1.0)),
            "mort_rate_care_pg5": (309.83878980493176, 1.0, (
                0.00032938327073572804, 0.003975399955057912, 0.05251223883544598,
                0.5183128419124489, 1.0)),
            "inc_rate": (146.2703622636, 0.5, (
                1.52663e-05, 0.0003321712, 0.0083136212, 0.2080743094, 0.5)),
            "lapse_rate": (19.44, 0.06, (
                0.06, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (20355.72903541051, 18.43816035816169, (
                18.43816035816169, 18.43816035816169, 18.43816035816169, 18.43816035816169,
                18.43816035816169)),
        },
    },
    15: {"rows": 660, "months": (0, 164, 329, 494, 659),
        "result_cf": {
            "pols_if": (171.03774134700862, 0.6982838378745312, (
                0.6982838378745312, 0.49791174198803206, 0.21231709685955025,
                0.0014614159551695146, 1.5232769853756292e-22)),
            "pols_act": (147.2915905725, 0.688419926322132, (
                0.688419926322132, 0.44704347006755485, 0.12477376761903666,
                7.778451793016767e-05, 1.5232394144974868e-22)),
            "pols_care": (23.746150774508585, 0.09212026128203019, (
                0.009863911552399152, 0.050868271920477194, 0.08754332924051358,
                0.001383631437239347, 3.757087814243442e-27)),
            "pols_prem": (149.53867455156563, 0.6893056914245237, (
                0.6893056914245237, 0.4510870434129376, 0.13368824659667164,
                0.0003099364859380347, 1.523276985375629e-22)),
            "premiums": (9600.144977453107, 44.25232864543735, (
                44.25232864543735, 28.959070469235645, 8.582572722128708,
                0.019897429261896162, 9.779195879779614e-21)),
            "claims_annuity": (12943.27446742311, 49.82417104220032, (
                5.516304246598141, 30.458575751383222, 45.09967427302689,
                0.5225774869393394, 5.286165431308282e-36)),
            "claims_lapse": (1976.7966937188828, 7.437745427438581, (
                3.9204077487287217, 6.081288180137161, 3.0764340167988413,
                0.002508964777177362, 6.720453464371538e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (705.7638824363646, 2.724137535112183, (
                2.724137535112183, 2.0893109646786803, 0.8961703750317851,
                0.005991895512079419, 9.834605197808377e-22)),
            "claim_expenses": (44.751326567505686, 0.18181367954332772, (
                0.013467219675011124, 0.08608658768081395, 0.17739873121875954,
                0.0031881068169187067, 5.986930843123737e-38)),
            "net_cf": (-6070.441392692759, 42.49074595005436, (
                32.078011895323286, -9.756191014644237, -40.66710467394757,
                -0.5143690247836187, 8.123690013561618e-21)),
            "liability_cf": (6070.441392692759, 42.49074595005436, (
                -32.078011895323286, 9.756191014644237, 40.66710467394757,
                0.5143690247836187, -8.123690013561618e-21)),
        },
        "result_states": {
            "pols_pg1": (2.247083979065614, 0.00901533705152081, (
                0.0008857651023917361, 0.004043573345382717, 0.008914478977634976,
                0.000232151968007867, 3.757087814225822e-27)),
            "pols_pg2": (5.748638951962713, 0.023176435392423114, (
                0.0022762457889718415, 0.010434376468038332, 0.022952544190324983,
                0.0005118174189645391, 1.7620551437632977e-38)),
            "pols_pg3": (6.564763041586981, 0.02624788906725512, (
                0.0026305197071522252, 0.012482127747134687, 0.02584970167267148,
                0.0004675820996488892, 3.677254245510407e-50)),
            "pols_pg4": (4.997454163409868, 0.019635779956754917, (
                0.002212841190211497, 0.011283981690068327, 0.018150176881153904,
                0.00014735495677007477, 1.1654128169894683e-78)),
            "pols_pg5": (4.188210638483408, 0.017030304347881012, (
                0.001858539763671853, 0.012624212669853132, 0.011676427518728237,
                2.472499384797694e-05, 1.4172619133320053e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.32465276432684886, 0.0014417100332730659, (
                0.00015579349687711846, 0.0006282454600068005, 0.0013059386653197487,
                4.320626856767972e-06, 0.0)),
            "pols_grad": (0.32465276432684886, 0.0014417100332730659, (
                0.00015579349687711846, 0.0006282454600068005, 0.0013059386653197487,
                4.320626856767972e-06, 0.0)),
            "pols_reactiv": (0.013308493548779332, 6.463795559581344e-05, (
                7.63699480526013e-06, 3.484573933946886e-05, 3.712629512778511e-05,
                2.3136787074507886e-07, 0.0)),
            "pols_death": (0.48291018882118186, 0.002238226545539432, (
                0.000148135845075992, 0.0006173016622472216, 0.0021149631071854,
                8.894396266049408e-05, 1.3709521366421605e-22)),
            "pols_lapse": (0.21537364905335052, 0.0011575376203269959, (
                0.0011575376203269959, 0.0005614418123854898, 0.00015478268928773137,
                9.078145599869205e-08, 1.917262909869899e-26)),
            "mort_rate": (98.6721842424, 1.0, (
                0.0024183914, 0.010505187, 0.0502790651, 0.2227491806, 1.0)),
            "mort_rate_care_pg5": (307.703015713905, 1.0, (
                0.021556156206297916, 0.09066962678311985, 0.3714148711705636,
                0.8964736989700698, 1.0)),
            "inc_rate": (146.05497140399999, 0.5, (
                0.0027125666, 0.0167415771, 0.1188539315, 0.5, 0.5)),
            "lapse_rate": (10.5, 0.02, (
                0.02, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (42370.94988383199, 64.19840891489696, (
                64.19840891489696, 64.19840891489696, 64.19840891489696, 64.19840891489696,
                64.19840891489696)),
        },
    },
    16: {"rows": 560, "months": (0, 139, 279, 419, 559),
        "result_cf": {
            "pols_if": (130.30436156708362, 0.7159219312221359, (
                0.7159219312221359, 0.4691089963433742, 0.12409699831130694,
                0.0003302551941712002, 1.819217986372659e-22)),
            "pols_act": (104.60730388140264, 0.6874721667239947, (
                0.6874721667239947, 0.373958004478632, 0.05240272171746651,
                1.3208719831620696e-05, 1.8191731153363667e-22)),
            "pols_care": (25.697057685680996, 0.11012254519130696, (
                0.028449764498141135, 0.09515099186474224, 0.07169427659384042,
                0.0003170464743395795, 4.487103629239737e-27)),
            "pols_prem": (107.13639896631709, 0.6902852284657927, (
                0.6902852284657927, 0.38243123844370186, 0.060510582689196166,
                7.78008348399552e-05, 1.8192179863726588e-22)),
            "premiums": (9372.58949063321, 181.16654435917368, (
                0.0, 0.0, 0.0, 0.020550614704197827, 0.0)),
            "claims_annuity": (13638.058864830455, 59.316466908728415, (
                15.195147244994104, 53.68798944242944, 34.24153330026663,
                0.10924202340704445, 6.313279317573478e-36)),
            "claims_lapse": (1502.1426054186431, 7.661360782587297, (
                4.887035846563236, 7.408046425964568, 1.4059516431893613,
                0.0004938662490744747, 9.314269757894338e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (583.5879466305762, 6.86297581948606, (
                1.4318438624442718, 1.1148131428652872, 0.35085426060746705,
                0.0017273604479075418, 7.279885325994344e-22)),
            "claim_expenses": (43.556091099628986, 0.19202242614619408, (
                0.03845505413451483, 0.15448888923554172, 0.13483141297549456,
                0.0006368641101407858, 6.315893670675828e-38)),
            "net_cf": (-6394.75601734609, 153.60622632044897, (
                -21.552482008136128, -62.36533790049484, -36.13317061703896,
                -0.09154949950996943, -1.6594155083888746e-21)),
            "liability_cf": (6394.75601734609, 153.60622632044897, (
                21.552482008136128, 62.36533790049484, 36.13317061703896,
                0.09154949950996943, 1.6594155083888746e-21)),
        },
        "result_states": {
            "pols_pg1": (2.5290950849144402, 0.010781853763294911, (
                0.0028130617417979134, 0.008473233965069854, 0.008107860971729653,
                6.45921150083345e-05, 4.487103629218693e-27)),
            "pols_pg2": (6.458289977123395, 0.027737351071303123, (
                0.0070951995092298666, 0.02159388985306563, 0.0207836962492523,
                0.0001245381368992736, 2.1044264391838396e-38)),
            "pols_pg3": (7.3195846890208855, 0.031469446807175436, (
                0.007866418817975103, 0.025240449280203525, 0.022736199627174686,
                9.946561115434451e-05, 4.391743615599308e-50)),
            "pols_pg4": (5.397233629757136, 0.023592369731492303, (
                0.006166825783602633, 0.021015283679980915, 0.013712780535120764,
                2.5211338070147397e-05, 1.3918441093694538e-78)),
            "pols_pg5": (3.992854304865141, 0.01929771846991015, (
                0.004508258645535621, 0.018828135086422306, 0.006353739210563024,
                3.239273207479566e-06, 1.6926112344914093e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.36169607320852293, 0.001721703437878511, (
                0.00047798709630964085, 0.0012294564597801019, 0.0010055107858988389,
                7.317629194981176e-07, 0.0)),
            "pols_grad": (0.36169607320852293, 0.001721703437878511, (
                0.00047798709630964085, 0.0012294564597801019, 0.0010055107858988389,
                7.317629194981176e-07, 0.0)),
            "pols_reactiv": (0.014554178399476923, 7.789701778185558e-05, (
                2.4248608735683946e-05, 7.297200744307509e-05, 2.2418211863482166e-05,
                5.244256784705819e-08, 0.0)),
            "pols_death": (0.5475649192702553, 0.0026743697003296075, (
                0.00040606150334360176, 0.0014210164176231492, 0.0022178456045078496,
                2.366819958425431e-05, 1.637299591259911e-22)),
            "pols_lapse": (0.16835701195188046, 0.0014472321540056688, (
                0.0014472321540056688, 0.00062601555090877, 6.428039062667155e-05,
                1.535046371465457e-08, 2.2897471713712978e-26)),
            "mort_rate": (98.2916617992, 1.0, (
                0.0059755482, 0.0206251477, 0.0779559403, 0.2709970761, 1.0)),
            "mort_rate_care_pg5": (304.33373676855, 1.0, (
                0.05251223883544598, 0.171026715167357, 0.5183128419124489,
                0.9418481639013575, 1.0)),
            "inc_rate": (145.57444896520002, 0.5, (
                0.0083136212, 0.0387796364, 0.2080743094, 0.5, 0.5)),
            "lapse_rate": (9.2, 0.025, (
                0.025, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (49130.76245060761, 264.1438841430517, (
                0.0, 0.0, 0.0, 264.1438841430517, 0.0)),
        },
    },
    17: {"rows": 530, "months": (0, 132, 264, 396, 529),
        "result_cf": {
            "pols_if": (80.20712637043903, 0.4696151610480996, (
                0.4696151610480996, 0.31603891166291764, 0.06167626285150375,
                6.94520130821122e-05, 2.723846717355267e-23)),
            "pols_act": (68.41284305757897, 0.44529446059061994, (
                0.44529446059061994, 0.26673519613854885, 0.035655019847016085,
                9.102099524361194e-06, 2.723829791041367e-23)),
            "pols_care": (11.794283312860063, 0.0514218172226061, (
                0.024320700457479662, 0.04930371552436882, 0.026021243004487663,
                6.0349913557751e-05, 1.6926313900307786e-28)),
            "pols_prem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5783.496435922973, 25.09463046198186, (
                14.287096712652, 24.911277399359165, 10.648952045256761,
                0.016532944000211294, 2.1663273299405155e-37)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (183.28191926561792, 0.9392303220961992, (
                0.9392303220961992, 0.7445554003411051, 0.17115948686063354,
                0.00022703573947221883, 1.0501645545831071e-22)),
            "claim_expenses": (18.838807475145753, 0.08363671867065299, (
                0.03344718064583903, 0.07743096430721376, 0.04580643679318376,
                0.00010178749818540498, 2.0880398307927745e-39)),
            "net_cf": (-5985.617162663736, 25.87340809679246, (
                -15.259774215394037, -25.733263764007486, -10.865917968910578,
                -0.01686176723786892, -1.0501645545831092e-22)),
            "liability_cf": (5985.617162663736, 25.87340809679246, (
                15.259774215394037, 25.733263764007486, 10.865917968910578,
                0.01686176723786892, 1.0501645545831092e-22)),
        },
        "result_states": {
            "pols_pg1": (1.4019567241505548, 0.00627425037679568, (
                0.002022580026920308, 0.005481236270394343, 0.004013154620444727,
                1.8833121696392934e-05, 1.6926313900235575e-28)),
            "pols_pg2": (3.3464800549509297, 0.015104186525624555, (
                0.0051765003347899454, 0.013318529230007432, 0.009074302372871863,
                2.5144807424831363e-05, 7.22109109977462e-40)),
            "pols_pg3": (3.42727633679921, 0.015450114504803693, (
                0.006099920527550492, 0.014218304765300283, 0.008179128497962814,
                1.3475821606676249e-05, 1.625994268393856e-51)),
            "pols_pg4": (2.2106237836851186, 0.010000930090312398, (
                0.005350052879116595, 0.00991631604383988, 0.0036702417151778526,
                2.578287441706769e-06, 8.46312762785539e-80)),
            "pols_pg5": (1.4079464132742496, 0.007076583625050662, (
                0.005671646689102323, 0.006369329214826885, 0.0010844157980304063,
                3.1787538814368187e-07, 1.790051066038262e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.22684834904753062, 0.0011227989555208705, (
                0.00031647322730526213, 0.000876281139430142, 0.0005708204208005372,
                5.018181651956199e-07, 0.0)),
            "pols_grad": (0.22684834904753062, 0.0011227989555208705, (
                0.00031647322730526213, 0.000876281139430142, 0.0005708204208005372,
                5.018181651956199e-07, 0.0)),
            "pols_reactiv": (0.007809311647674932, 4.454583782074162e-05, (
                1.7426428099955332e-05, 4.2452045797986286e-05, 9.990874325238133e-06,
                1.517965904334644e-08, 0.0)),
            "pols_death": (0.46961516104809975, 0.0022066166692885423, (
                0.0006389076232416888, 0.0016898529027809285, 0.0013834827617990215,
                5.6208896763355446e-06, 2.451463705132328e-23)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (122.2953254084, 1.0, (
                0.0134975662, 0.0422038147, 0.1278756605, 0.3521840438, 1.0)),
            "mort_rate_care_pg5": (345.74365216677575, 1.0, (
                0.11512189484556712, 0.3216435994936253, 0.7081191087525649,
                0.9799060754464571, 1.0)),
            "inc_rate": (132.51587410279998, 0.5, (
                0.0085, 0.038786264, 0.1769852089, 0.5, 0.5)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premium_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 570, "months": (0, 142, 284, 426, 569),
        "result_cf": {
            "pols_if": (124.0284970862667, 0.6499969051729118, (
                0.6499969051729118, 0.43991622245248174, 0.12397527894424154,
                0.00037679232816654063, 1.6579938172918844e-22)),
            "pols_act": (100.01183030479169, 0.6226236555976181, (
                0.6226236555976181, 0.3555931248412629, 0.05467596480526271,
                1.5358652400176038e-05, 1.657952923538654e-22)),
            "pols_care": (24.016666781475006, 0.10026660629581083, (
                0.02737324957529369, 0.0843230976112189, 0.06929931413897883,
                0.0003614336757663646, 4.089375323040508e-27)),
            "pols_prem": (100.01183030479169, 0.6226236555976181, (
                0.6226236555976181, 0.3555931248412629, 0.05467596480526271,
                1.5358652400176038e-05, 1.657952923538654e-22)),
            "premiums": (5530.877850924145, 407.5954662963905, (
                0.0, 0.0, 0.0, 0.01021866016206874, 0.0)),
            "claims_annuity": (9455.511114625171, 39.762824619269054, (
                11.731874033246642, 36.281972857587924, 23.113096998445666,
                0.08592273396005742, 4.0893753230596874e-25)),
            "claims_lapse": (1171.559795667925, 6.030252189106723, (
                4.235223824240149, 4.445204337525355, 1.1259827654117696,
                0.000407245246290432, 5.831440276065601e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (455.40334697036957, 13.520949104064519, (
                1.2999938103458235, 1.0493365647249586, 0.352691307714505,
                0.0015849886089177108, 6.717552547769837e-22)),
            "claim_expenses": (45.56347665905467, 0.1962613724584977, (
                0.041059874362940535, 0.15085254599337058, 0.14785971406275664,
                0.000919738515053839, 1.2426430665893924e-26)),
            "net_cf": (-5597.159882998376, 376.80163838647024, (
                -17.308151542195557, -41.92736630583161, -24.7396307856347,
                -0.07861604616825067, -1.2553206463465157e-21)),
            "liability_cf": (5597.159882998376, 376.80163838647024, (
                17.308151542195557, 41.92736630583161, 24.7396307856347,
                0.07861604616825067, 1.2553206463465157e-21)),
        },
        "result_states": {
            "pols_pg1": (2.315115611022344, 0.009814987209334455, (
                0.002342889015491722, 0.007345289710047223, 0.007735469367662092,
                7.137282754063582e-05, 4.089375323021329e-27)),
            "pols_pg2": (5.918230719600328, 0.025235927198950656, (
                0.006043284183050964, 0.018713771216956117, 0.019868855966595537,
                0.00014078630236742982, 1.9178959067529993e-38)),
            "pols_pg3": (6.736608980036929, 0.028592905718375323, (
                0.0071195124710277, 0.02190913188371146, 0.02183128013220672,
                0.00011504216706166156, 4.002478680515265e-50)),
            "pols_pg4": (5.045567925372687, 0.021408500187363115, (
                0.006190815586573894, 0.018538257870709264, 0.013412189739693608,
                3.019473030438005e-05, 1.268483162108092e-78)),
            "pols_pg5": (4.001143545442716, 0.01823543936432631, (
                0.005676748319149411, 0.017816646929794837, 0.0064515189328208855,
                4.0376484922573865e-06, 1.5426036912115968e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.33162255755250364, 0.0015691969368737473, (
                0.00037616594429475423, 0.0011690785038790733, 0.0010491300936148194,
                8.508691578879971e-07, 0.0)),
            "pols_grad": (0.33162255755250364, 0.0015691969368737473, (
                0.00037616594429475423, 0.0011690785038790733, 0.0010491300936148194,
                8.508691578879971e-07, 0.0)),
            "pols_reactiv": (0.013357557324914105, 7.045301620135112e-05, (
                2.0196522434247757e-05, 6.325808275833324e-05, 2.138855016784167e-05,
                5.7947852462382e-08, 0.0)),
            "pols_death": (0.5040205087598222, 0.0024362074734879226, (
                0.0003358188022069076, 0.0013128949691492665, 0.002187110802316249,
                2.7256015543311824e-05, 1.4921975374104257e-22)),
            "pols_lapse": (0.1459763964130894, 0.0010462761288264019, (
                0.0010462761288264019, 0.00044540965374456805, 6.706636985832968e-05,
                1.7845185169989042e-08, 2.0868233951651537e-26)),
            "mort_rate": (98.34758721120001, 1.0, (
                0.0053372032, 0.0206251477, 0.0779559403, 0.2709970761, 1.0)),
            "mort_rate_care_pg5": (304.8259177923228, 1.0, (
                0.04702201140516471, 0.171026715167357, 0.5183128419124489,
                0.9418481639013575, 1.0)),
            "inc_rate": (145.65106853999998, 0.5, (
                0.007227515, 0.0387796364, 0.2080743094, 0.5, 0.5)),
            "lapse_rate": (9.0, 0.02, (
                0.02, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (31270.77917407167, 665.3357271079079, (
                0.0, 0.0, 0.0, 665.3357271079079, 0.0)),
        },
    },
    19: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (131.35097852332532, 0.7823868364565989, (
                0.7823868364565989, 0.49456452407707413, 0.11350770608018433,
                0.0002542015344989193, 2.0268286152762912e-22)),
            "pols_act": (104.26975960426203, 0.7535387881917631, (
                0.7535387881917631, 0.3830252483734325, 0.04363759389744437,
                9.819262329050906e-06, 2.0267786193686656e-22)),
            "pols_care": (27.08121891906327, 0.1231320072300472, (
                0.028848048264835807, 0.11153927570364165, 0.06987011218273996,
                0.0002443822721698684, 4.999590762568139e-27)),
            "pols_prem": (107.03698285412874, 0.7569980691079989, (
                0.7569980691079989, 0.39348882200639523, 0.051724712583606204,
                6.19748808015354e-05, 2.026828615276291e-22)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (14041.569373701119, 65.68415776369629, (
                14.051898553491426, 61.12285005692324, 32.830320329706524,
                0.08233566929258312, 7.034306732932548e-36)),
            "claims_lapse": (1542.4095485320001, 10.707960889188891, (
                7.528348802288223, 6.5273115473420456, 0.6472153634358174,
                0.00015414615458453836, 3.474485695655275e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (301.7111038498668, 1.5647736729131978, (
                1.5647736729131978, 1.1680383297654278, 0.31695853901034404,
                0.0008392633391239518, 7.911887205127369e-22)),
            "claim_expenses": (45.03207673956213, 0.20944194616775522, (
                0.038083151022899955, 0.17903674113123144, 0.12939196837786088,
                0.0004759868490822659, 6.864744386585226e-38)),
            "net_cf": (-15930.722102822547, 71.97800490828689, (
                -23.183104179715745, -68.99723667516194, -33.923886200530546,
                -0.08380506563537388, -1.1386372900782715e-21)),
            "liability_cf": (15930.722102822547, 71.97800490828689, (
                23.183104179715745, 68.99723667516194, 33.923886200530546,
                0.08380506563537388, 1.1386372900782715e-21)),
        },
        "result_states": {
            "pols_pg1": (2.7672232498667144, 0.012090218997315376, (
                0.0034592809162358367, 0.010463573632962762, 0.008087118686161833,
                5.215561847248449e-05, 4.999590762544692e-27)),
            "pols_pg2": (7.037948236963997, 0.03114266219815183, (
                0.008312961506250454, 0.02651348416200818, 0.020667060185009658,
                9.706816617806324e-05, 2.3447689109693607e-38)),
            "pols_pg3": (7.8780453143713, 0.03541798956799383, (
                0.008231905791475798, 0.03055526730922524, 0.022446451023353388,
                7.482728531725719e-05, 4.893273201271871e-50)),
            "pols_pg4": (5.627359489739952, 0.026413543021782237, (
                0.005607371379981308, 0.024463117782949184, 0.013050022102752535,
                1.811850168611185e-05, 1.5507539226454193e-78)),
            "pols_pg5": (3.770642628121306, 0.01999648775429113, (
                0.00323652867089241, 0.01954383281649628, 0.005619460185462535,
                2.2127005159516672e-06, 1.8857952087919966e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.39663547001993216, 0.0019177080551523481, (
                0.0006940336751259848, 0.0016757710060367871, 0.000979879244365034,
                5.439870147009197e-07, 0.0)),
            "pols_grad": (0.39663547001993216, 0.0019177080551523481, (
                0.0006940336751259848, 0.0016757710060367871, 0.000979879244365034,
                5.439870147009197e-07, 0.0)),
            "pols_reactiv": (0.015745223642990674, 8.863201699006985e-05, (
                2.9816198776003924e-05, 8.112560908870591e-05, 2.0190580104732312e-05,
                4.2345332088841216e-08, 0.0)),
            "pols_death": (0.5962185148069263, 0.0029841309603118146, (
                0.0005446191293310227, 0.0019312495658811346, 0.002326028764712342,
                1.7981080793787574e-05, 1.8241495459700786e-22)),
            "pols_lapse": (0.18616832164967317, 0.0015857591808168792, (
                0.0015857591808168792, 0.0006402216896448665, 5.330789780168438e-05,
                1.1415647577405257e-08, 2.551054966441243e-26)),
            "mort_rate": (98.1635776056, 1.0, (
                0.0074895154, 0.0258022298, 0.086889757, 0.2709970761, 1.0)),
            "mort_rate_care_pg5": (303.2101563255934, 1.0, (
                0.06542119192225648, 0.20964140452050373, 0.5587253985703047,
                0.9418481639013575, 1.0)),
            "inc_rate": (145.3931847084, 0.5, (
                0.011, 0.051310493, 0.2393424264, 0.5, 0.5)),
            "lapse_rate": (9.3, 0.025, (
                0.025, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 320, "months": (0, 79, 159, 239, 319),
        "result_cf": {
            "pols_if": (6.921696510370231, 0.14723350489523, (
                0.14723350489523, 0.026429575501957417, 0.00046701853396770743,
                2.201897499118577e-07, 1.6982440304226157e-23)),
            "pols_act": (4.221674576981278, 0.10345210113056984, (
                0.10345210113056984, 0.012812057419033438, 7.587752889434887e-05,
                2.5595462156030477e-08, 1.6982315849971606e-23)),
            "pols_care": (2.7000219333889537, 0.043781403764660144, (
                0.043781403764660144, 0.01361751808292398, 0.0003911410050733586,
                1.9459428775582723e-07, 1.244542545520179e-28)),
            "pols_prem": (4.89282872876593, 0.11339215008997039, (
                0.11339215008997039, 0.01643774374247247, 0.0001957247156560522,
                1.2661743530681563e-07, 1.6982440304226157e-23)),
            "premiums": (328.6679885369947, 7.6169373489096985, (
                7.6169373489096985, 1.1041792941089996, 0.013147496503086232,
                8.505324850498153e-06, 1.1407684193857708e-21)),
            "claims_annuity": (1005.010168576887, 17.749438269762, (
                17.749438269762, 4.6889716669364265, 0.11227590279520172,
                3.3593908074747445e-05, 1.549090122432391e-37)),
            "claims_lapse": (102.25301978313313, 2.2914527477034894, (
                2.2914527477034894, 0.3511650044971042, 0.0023083252022069165,
                8.625356098666384e-07, 7.236662948430434e-23)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (24.337261338783904, 0.5229751302577509, (
                0.5229751302577509, 0.09142802881601442, 0.0015321547950775376,
                8.475516323836523e-07, 8.467977647563303e-23)),
            "claim_expenses": (3.206066174672845, 0.050762032207889315, (
                0.050762032207889315, 0.016531203929566352, 0.0004956855022732314,
                1.8880810765399784e-07, 1.150629874067967e-39)),
            "net_cf": (-806.1385273364822, 12.997690831021428, (
                -12.997690831021428, -4.043916610070111, -0.10346457179167318,
                -2.698747857415358e-05, 9.837220134258333e-22)),
            "liability_cf": (806.1385273364822, 12.997690831021428, (
                12.997690831021428, 4.043916610070111, 0.10346457179167318,
                2.698747857415358e-05, -9.837220134258333e-22)),
        },
        "result_states": {
            "pols_pg1": (0.33719945926501543, 0.004682279718951732, (
                0.004682279718951732, 0.001929915719065104, 9.277833845510349e-05,
                9.298499761871247e-08, 1.2445425455150152e-28)),
            "pols_pg2": (0.7894089328652857, 0.011691024757684115, (
                0.011691024757684115, 0.004299964754486701, 0.00015041578525789128,
                6.92596762592789e-08, 5.163633741422712e-40)),
            "pols_pg3": (0.7630126449706202, 0.012348140467517206, (
                0.012348140467517206, 0.0038385650568371708, 9.667103684663497e-05,
                2.1811346684900846e-08, 1.115473523290874e-51)),
            "pols_pg4": (0.35906015014561815, 0.006936515885440229, (
                0.006936515885440229, 0.0014944089439569933, 2.1565389650448782e-05,
                2.363839225395776e-09, 5.5102070892452155e-80)),
            "pols_pg5": (0.11738605362277753, 0.0028656736946179946, (
                0.0028656736946179946, 0.000358893004204085, 2.6416065566802648e-06,
                1.374524354665167e-10, 1.1380190079717304e-113)),
            "pols_karenz": (0.33395469251963644, 0.005313662742028504, (
                0.005257769240448857, 0.001695770604373925, 2.7068848306599864e-05,
                8.03697553207267e-09, 0.0)),
            "pols_entry": (0.05763700143969277, 0.0009238865062340997, (
                0.0009190262553676512, 0.0002784825668345864, 4.197428140822317e-06,
                1.3939313949222056e-09, 0.0)),
            "pols_grad": (0.05086881661789221, 0.00084639785726499, (
                0.0007576131247466684, 0.00026425294973813935, 4.092840485913433e-06,
                9.911724710853173e-10, 0.0)),
            "pols_reactiv": (0.0010760601295590902, 2.1390767447316678e-05, (
                2.1390767447316678e-05, 4.600489708226004e-06, 9.755992808315558e-08,
                4.5446603878971437e-11, 0.0)),
            "pols_death": (0.14204346031894702, 0.001979560386491062, (
                0.001968406640559167, 0.0007841697104746109, 3.2346719271832285e-05,
                2.5481891825425704e-08, 1.5284207914332852e-23)),
            "pols_lapse": (0.00519004457628298, 0.00012811531858400137, (
                0.00012811531858400137, 1.5558744857908428e-05, 8.766243563229901e-08,
                2.866167893920819e-11, 2.1375211272082004e-27)),
            "mort_rate": (114.0107467628, 1.0, (
                0.0859858333, 0.1553108318, 0.2966730709, 0.5199232478, 1.0)),
            "mort_rate_care_pg5": (284.1492927282788, 1.0, (
                0.5547782791443714, 0.7810866103055053, 0.9578870936397902,
                0.9986454467543401, 1.0)),
            "inc_rate": (124.6184062396, 0.5, (
                0.1019075636, 0.2332395795, 0.5, 0.5, 0.5)),
            "lapse_rate": (4.800000000000001, 0.015, (
                0.015, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (21495.49108749721, 67.17340964842876, (
                67.17340964842876, 67.17340964842876, 67.17340964842876, 67.17340964842876,
                67.17340964842876)),
        },
    },
    21: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (6.260914037679378, 0.1433829683857276, (
                0.1433829683857276, 0.024991239270174936, 0.000556006823092022,
                8.336286167843269e-07, 1.5232769853756292e-22)),
            "pols_act": (2.3014573301458334, 0.0703385921934029, (
                0.0703385921934029, 0.005137282031810979, 2.4417082811114398e-05,
                3.325872241856918e-08, 1.5232394144974868e-22)),
            "pols_care": (3.959456707533544, 0.07304437619232469, (
                0.07304437619232469, 0.01985395723836396, 0.0005315897402809076,
                8.003698943657577e-07, 3.757087814243442e-27)),
            "pols_prem": (2.7744169714414113, 0.07821758221195454, (
                0.07821758221195454, 0.007733805244142059, 0.00012400875509121964,
                3.549213143051541e-07, 1.523276985375629e-22)),
            "premiums": (199.8644973060403, 5.634667719453972, (
                5.634667719453972, 0.5571307821766301, 0.008933389520385535,
                2.5567955645089935e-05, 1.0973440260559975e-20)),
            "claims_annuity": (2048.695426437445, 40.42334380434874, (
                40.42334380434874, 9.619942350756029, 0.22376772398304623,
                0.00022902703293188915, 7.363951925887462e-36)),
            "claims_lapse": (71.77942980402054, 2.1000185144632137, (
                2.1000185144632137, 0.17106454876153324, 0.0009037241334420606,
                1.3479705931782407e-06, 7.541161412631031e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (19.05129108073139, 0.45580596835507436, (
                0.45580596835507436, 0.07150271424407273, 0.001605818986505189,
                2.968454400803502e-06, 7.706934361115077e-22)),
            "claim_expenses": (5.480967426100593, 0.09774807926065956, (
                0.09774807926065956, 0.028375361822068696, 0.0007795783234863857,
                9.481144527851599e-07, 3.830213423878955e-38)),
            "net_cf": (-1945.1426174422568, 37.44224864697372, (
                -37.44224864697372, -9.333754193407072, -0.21812345590609433,
                -0.0002087236167335661, 9.448630683185357e-21)),
            "liability_cf": (1945.1426174422568, 37.44224864697372, (
                37.44224864697372, 9.333754193407072, 0.21812345590609433,
                0.0002087236167335661, -9.448630683185357e-21)),
        },
        "result_states": {
            "pols_pg1": (0.47295964129557805, 0.007878990018551652, (
                0.007878990018551652, 0.0025965232123310797, 9.959167228010523e-05,
                3.2166259188658495e-07, 3.757087814225822e-27)),
            "pols_pg2": (1.194980029596355, 0.020319772173035003, (
                0.020319772173035003, 0.006447582508605975, 0.00020405029653184926,
                3.2315288820784497e-07, 1.7620551437632977e-38)),
            "pols_pg3": (1.2795890357560507, 0.022575970844226145, (
                0.022575970844226145, 0.006678556262779823, 0.0001732160741319629,
                1.3550451966309548e-07, 3.677254245510407e-50)),
            "pols_pg4": (0.7128575584762055, 0.014548622172002175, (
                0.014548622172002175, 0.0031675403121813814, 4.791321739108147e-05,
                1.8596793430895637e-08, 1.1654128169894683e-78)),
            "pols_pg5": (0.29907044240935526, 0.007721020984509713, (
                0.007721020984509713, 0.0009637549424656996, 6.818479945908765e-06,
                1.4531011773365202e-09, 1.4172619133320053e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.0516969766711955, 0.0011564470727834597, (
                0.0011564470727834597, 0.0002259511765841856, 1.3545893177593202e-06,
                1.8244208099307812e-09, 0.0)),
            "pols_grad": (0.0516969766711955, 0.0011564470727834597, (
                0.0011564470727834597, 0.0002259511765841856, 1.3545893177593202e-06,
                1.8244208099307812e-09, 0.0)),
            "pols_reactiv": (0.001110425699829544, 2.4129425331264192e-05, (
                2.4129425331264192e-05, 4.311275396408919e-06, 8.959375773275184e-08,
                1.5578241982117858e-10, 0.0)),
            "pols_death": (0.1405711713609539, 0.0021805063236391333, (
                0.0021805063236391333, 0.0008771383696889185, 3.659419211670321e-05,
                8.292183389873288e-08, 1.3709521366421605e-22)),
            "pols_lapse": (0.0028117970247737334, 8.657970148699978e-05, (
                8.657970148699978e-05, 6.112305742135462e-06, 2.8446796594927316e-08,
                3.7916595698515843e-11, 1.917262909869899e-26)),
            "mort_rate": (91.78712829119999, 1.0, (
                0.0699052076, 0.133255801, 0.2458934902, 0.4270415777, 1.0)),
            "mort_rate_care_pg5": (253.43803683001033, 1.0, (
                0.47911132540146306, 0.7239304591269671, 0.9211332020448522,
                0.9933456142936685, 1.0)),
            "inc_rate": (131.8266588792, 0.5, (
                0.1808911145, 0.419010204, 0.5, 0.5, 0.5)),
            "lapse_rate": (4.5, 0.015, (
                0.015, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (21611.513268916104, 72.03837756305367, (
                72.03837756305367, 72.03837756305367, 72.03837756305367, 72.03837756305367,
                72.03837756305367)),
        },
    },
    22: {"rows": 490, "months": (0, 122, 244, 366, 489),
        "result_cf": {
            "pols_if": (67.39417388475115, 0.4761136620760613, (
                0.4761136620760613, 0.28216470611930916, 0.03956390123697366,
                3.0454827047572944e-05, 2.960762319801243e-23)),
            "pols_act": (55.790694842833, 0.44141392330226564, (
                0.44141392330226564, 0.22627713425060655, 0.020322478318055358,
                3.813412209816571e-06, 2.9607439212628087e-23)),
            "pols_care": (11.603479041918147, 0.05590219313595926, (
                0.03469973877379569, 0.055887571868702614, 0.019241422918918307,
                2.664141483775637e-05, 1.83985384348193e-28)),
            "pols_prem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (5579.810692873558, 27.279508399916956, (
                19.631800056590368, 26.998954876181806, 7.572390512757238,
                0.006863239143764351, 2.354751060769446e-37)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (71179.44493816109, 358.6019825418795, (
                155.58085207216772, 327.92162796461747, 170.89492511228354,
                0.3974747189298904, 3.983733720974335e-18)),
            "expenses": (151.00024325357575, 0.9522273241521226, (
                0.9522273241521226, 0.6565544995494705, 0.1071039029452484,
                9.591806782829827e-05, 1.0862374264468974e-22)),
            "claim_expenses": (17.857744391112345, 0.08652066349807984, (
                0.04736467322912835, 0.08595989185181083, 0.03260203560316539,
                4.1460495957291186e-05, 2.1597636485906538e-39)),
            "net_cf": (-76928.11361867933, 383.7499058575633, (
                -176.21224412613935, -355.6630972322006, -178.6070215635892,
                -0.4044753366374403, -3.98384234471698e-18)),
            "liability_cf": (76928.11361867933, 383.7499058575633, (
                176.21224412613935, 355.6630972322006, 178.6070215635892,
                0.4044753366374403, 3.98384234471698e-18)),
        },
        "result_states": {
            "pols_pg1": (1.4193508605533711, 0.006820206336356148, (
                0.0031232899543767833, 0.006630736599007983, 0.0031839474985337532,
                9.089320468407818e-06, 1.839853843474081e-28)),
            "pols_pg2": (3.3722985525312623, 0.016418862041711318, (
                0.00788581318973916, 0.01605519102982363, 0.006963469852033124,
                1.1041978067985367e-05, 7.849170202535362e-40)),
            "pols_pg3": (3.4176908390029066, 0.016796815244255102, (
                0.0090717740045082, 0.01667544956433969, 0.005994965652351476,
                5.440107187083976e-06, 1.7674206188767756e-51)),
            "pols_pg4": (2.139452328871529, 0.01087688803986278, (
                0.007554770111028082, 0.010726087561865754, 0.0024526927401135614,
                9.57667937809827e-07, 9.199236398913776e-80)),
            "pols_pg5": (1.2546864609590795, 0.0076314443623608855, (
                0.0070640915141434585, 0.005800107113665557, 0.0006463471758863928,
                1.1234117646938388e-07, 1.9457466987375843e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.22905691249802806, 0.001220457692355623, (
                0.0005462563850037473, 0.0011345887686324185, 0.0004417288918830995,
                2.0982775349951994e-07, 0.0)),
            "pols_grad": (0.22905691249802806, 0.001220457692355623, (
                0.0005462563850037473, 0.0011345887686324185, 0.0004417288918830995,
                2.0982775349951994e-07, 0.0)),
            "pols_reactiv": (0.00758786895200463, 4.843168513308735e-05, (
                2.6898231432141266e-05, 3.757234508165007e-05, 6.4602824965461955e-06,
                6.606391443548012e-09, 0.0)),
            "pols_death": (0.47611366207606204, 0.002398660221136606, (
                0.0010406679806698076, 0.0021934417625737047, 0.0011431026007032215,
                2.6586768719083616e-06, 2.664687891675472e-23)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.6267710458, 1.0, (
                0.0204680231, 0.0573696547, 0.1553108318, 0.3825765667, 1.0)),
            "mort_rate_care_pg5": (340.11750149736827, 1.0, (
                0.1698289904900967, 0.41241222883494644, 0.7810866103055053,
                0.9869608892055012, 1.0)),
            "inc_rate": (132.0635243968, 0.5, (
                0.0147621454, 0.0586780759, 0.2332395795, 0.5, 0.5)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premium_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    23: {"rows": 181, "months": (0, 45, 90, 135, 180),
        "result_cf": {
            "pols_if": (0.038815940484109974, 0.0025835578293009363, (
                0.0025835578293009363, 9.173849706004283e-05, 1.0198912274163267e-06,
                2.9775098511655657e-09, 2.4521927953118192e-23)),
            "pols_act": (0.007337910003758269, 0.0005985313954537956, (
                0.0005985313954537956, 1.1414427870795028e-05, 1.1533559531882023e-07,
                4.352202301922415e-10, 2.4521748213495365e-23)),
            "pols_care": (0.03147803048035171, 0.0019850264338471405, (
                0.0019850264338471405, 8.032406918924781e-05, 9.045556320975065e-07,
                2.5422896209733243e-09, 1.7973962282828953e-28)),
            "pols_prem": (0.014955156906842612, 0.0010348509746027012, (
                0.0010348509746027012, 3.6170115942681136e-05, 5.253669440680206e-07,
                1.9455410005889937e-09, 2.4521927953118192e-23)),
            "premiums": (4.234257852933475, 0.2929976524567575, (
                0.2929976524567575, 0.010240855273256124, 0.00014874729315436725,
                5.50841580015707e-07, 6.942900475825301e-21)),
            "claims_annuity": (15.130138582278551, 1.0040319532744781, (
                1.0040319532744781, 0.03325755893208291, 0.0002740566477152351,
                5.444469256139004e-07, 3.3557292348020084e-37)),
            "claims_lapse": (0.578390016604458, 0.04559553278244777, (
                0.04559553278244777, 0.0009977295636814487, 1.1391650291200072e-05,
                4.671375196517854e-08, 3.30326228181589e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (0.2059139217531534, 0.013957045232304597, (
                0.013957045232304597, 0.0005012379629953053, 6.743176594447778e-06,
                2.3566115005254074e-08, 2.6960321560111197e-22)),
            "claim_expenses": (0.0363712713762866, 0.0023230602820473525, (
                0.0023230602820473525, 8.813870436036122e-05, 8.294194170853212e-07,
                1.8302095741997177e-09, 1.3984800987843171e-39)),
            "net_cf": (-11.716555939078974, 0.7729099391145203, (
                -0.7729099391145203, -0.024603809889863902, -0.00014427360086360103,
                -6.571542214282566e-08, 6.3429710320425996e-21)),
            "liability_cf": (11.716555939078974, 0.7729099391145203, (
                0.7729099391145203, 0.024603809889863902, 0.00014427360086360103,
                6.571542214282566e-08, -6.3429710320425996e-21)),
        },
        "result_states": {
            "pols_pg1": (0.007617246903084344, 0.0004363195791489056, (
                0.0004363195791489056, 2.475568807188611e-05, 4.1003134874920037e-07,
                1.5103207703967521e-09, 1.7973962282754382e-28)),
            "pols_pg2": (0.012825178007397086, 0.0007961856969857113, (
                0.0007961856969857113, 3.347951004141889e-05, 3.494485106460758e-07,
                8.058862887079488e-10, 7.457176077310946e-40)),
            "pols_pg3": (0.008503743293529386, 0.0005641416142234266, (
                0.0005641416142234266, 1.8178600323491087e-05, 1.256984908021153e-07,
                1.972584594014759e-10, 1.6108523322445748e-51)),
            "pols_pg4": (0.0021781130818893874, 0.00015980569672081866, (
                0.00015980569672081866, 3.486871887603954e-06, 1.7426594739354907e-08,
                2.5018406817343776e-11, 7.956764823197548e-80)),
            "pols_pg5": (0.00035374919445150724, 2.8573846768278297e-05, (
                2.8573846768278297e-05, 4.233988648477633e-07, 1.950687160760145e-09,
                3.805695649803328e-12, 1.643257570345957e-113)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.00040309354275241683, 3.072471507739844e-05, (
                3.0044511284126465e-05, 6.293017600554206e-07, 6.299984367013284e-09,
                2.3441159161441637e-11, 0.0)),
            "pols_grad": (0.00040309354275241683, 3.072471507739844e-05, (
                3.0044511284126465e-05, 6.293017600554206e-07, 6.299984367013284e-09,
                2.3441159161441637e-11, 0.0)),
            "pols_reactiv": (7.831216088868526e-06, 5.306964115752832e-07, (
                5.306964115752832e-07, 1.995329878777571e-08, 2.1813504951624447e-10,
                5.268223150307176e-13, 0.0)),
            "pols_death": (0.0025750644378927105, 0.00015193039719457608, (
                0.00014539763391133227, 7.481337695786592e-06, 1.0995612583927079e-07,
                4.2211058935552957e-10, 2.2069751968491363e-23)),
            "pols_lapse": (8.493391408224677e-06, 6.989618824026009e-07, (
                6.989618824026009e-07, 1.3103985705548312e-08, 1.2995690639889368e-10,
                4.761624934906066e-13, 3.0864904024567373e-27)),
            "mort_rate": (92.2086795259, 1.0, (
                0.2482018675, 0.3521840438, 0.4835024347, 0.6341112222, 1.0)),
            "mort_rate_care_pg5": (178.75690203461278, 1.0, (
                0.9232795426426464, 0.9799060754464571, 0.9973841399342156,
                0.9998824718757853, 1.0)),
            "inc_rate": (90.4650133726, 0.5, (
                0.4650133726, 0.5, 0.5, 0.5, 0.5)),
            "lapse_rate": (2.715, 0.015, (
                0.015, 0.015, 0.015, 0.015, 0.015)),
            "premium_pp": (51246.58177476552, 283.1302860484282, (
                283.1302860484282, 283.1302860484282, 283.1302860484282, 283.1302860484282,
                283.1302860484282)),
        },
    },
    24: {"rows": 783, "months": (0, 195, 391, 586, 782),
        "result_cf": {
            "pols_if": (268.9561312879407, 1.0, (
                0.0, 0.6071553318902767, 0.3414679149022512, 0.007684015682833197,
                1.5232769853756292e-22)),
            "pols_act": (244.71434726729876, 1.0, (
                0.0, 0.5846374471375948, 0.2529487447113333, 0.0007704068215943934,
                1.5232394144974868e-22)),
            "pols_care": (24.24178402064194, 0.09212026128203019, (
                0.0, 0.02251788475268194, 0.08851917019091791, 0.006913608861238803,
                3.757087814243442e-27)),
            "pols_prem": (247.01474037073314, 1.0, (
                0.0, 0.5864173803349468, 0.26110393382271346, 0.0017692231058483157,
                1.523276985375629e-22)),
            "premiums": (15857.95331032743, 64.19840891489696, (
                0.0, 37.64706277754557, 16.762457112838753, 0.1135813084109342,
                9.779195879779614e-21)),
            "claims_annuity": (13200.112661278508, 49.82417104220032, (
                0.0, 13.42701768289499, 49.169564019214675, 2.8245388872637682,
                5.286165431308282e-36)),
            "claims_lapse": (2191.718140244965, 7.437745427438581, (
                0.0, 6.379294420767246, 5.193783793058559, 0.023708869492562575,
                6.720453464371538e-22)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1943.688539920926, 774.3143174240867, (
                0.0, 2.6761008783385387, 1.6122148256179563, 0.03520374282621518,
                1.0972337984511435e-21)),
            "claim_expenses": (52.86836017786631, 0.21178904361927162, (
                0.0, 0.03962144417376306, 0.19581137259942125, 0.018356470247830322,
                6.973987659590426e-38)),
            "net_cf": (-1530.4343912948361, 710.1159085091897, (
                0.0, 15.125028351371034, -39.40891689765186, -2.788226661419442,
                8.009916734891312e-21)),
            "liability_cf": (1530.4343912948361, 710.1159085091897, (
                -0.0, -15.125028351371034, 39.40891689765186, 2.788226661419442,
                -8.009916734891312e-21)),
        },
        "result_states": {
            "pols_pg1": (2.300393103434358, 0.00901533705152081, (
                0.0, 0.0017799331973520833, 0.008155189111380192, 0.0009988162842539223,
                3.757087814225822e-27)),
            "pols_pg2": (5.879287915252237, 0.023176435392423114, (
                0.0, 0.004631607075767413, 0.020706543835686375, 0.002388348085087471,
                1.7620551437632977e-38)),
            "pols_pg3": (6.701376612123323, 0.02624788906725512, (
                0.0, 0.005583831905720169, 0.023841368209202383, 0.0023665206608776634,
                3.677254245510407e-50)),
            "pols_pg4": (5.100353636763387, 0.019635779956754917, (
                0.0, 0.005107571866150372, 0.019116609082965644, 0.0009405987988842008,
                1.1654128169894683e-78)),
            "pols_pg5": (4.260372753068637, 0.017030304347881012, (
                0.0, 0.005414940707691902, 0.01669945995168333, 0.00021932503213554632,
                1.4172619133320053e-112)),
            "pols_karenz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry": (0.33527706387417794, 0.0014417100332730659, (
                0.0, 0.0003069450512657811, 0.00127753318708995, 4.2921122316409176e-05,
                0.0)),
            "pols_grad": (0.33527706387417794, 0.0014417100332730659, (
                0.0, 0.0003069450512657811, 0.00127753318708995, 4.2921122316409176e-05,
                0.0)),
            "pols_reactiv": (0.01376814382379576, 6.463795559581344e-05, (
                0.0, 1.534419279881357e-05, 5.695763828990252e-05, 1.3524492736461852e-06,
                0.0)),
            "pols_death": (0.49396805992802123, 0.002238226545539432, (
                0.0, 0.0002774221351114186, 0.0016070617544546738, 0.00034673026717527806,
                1.3709521366421605e-22)),
            "pols_lapse": (0.5060319400719796, 0.005142391850757617, (
                0.0, 0.0009825615965555023, 0.0003160706046153726, 9.033908640033102e-07,
                1.917262909869899e-26)),
            "mort_rate": (98.8362578856, 1.0, (
                0.0, 0.0047668866, 0.0288524512, 0.1642128564, 1.0)),
            "mort_rate_care_pg5": (309.17080122427905, 1.0, (
                0.0, 0.04209297795914346, 0.23163607740650038, 0.8009962879908317, 1.0)),
            "inc_rate": (146.2181659932, 0.5, (
                0.0, 0.0062832997, 0.0590211157, 0.5, 0.5)),
            "lapse_rate": (14.580000000000004, 0.06, (
                0.0, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (50074.75895361963, 64.19840891489696, (
                0.0, 64.19840891489696, 64.19840891489696, 64.19840891489696,
                64.19840891489696)),
        },
    },
    25: {"rows": 725, "months": (0, 181, 362, 543, 724),
        "result_cf": {
            "pols_if": (224.03063705338067, 1.0, (
                0.0, 0.5852630242755879, 0.2414104140612109, 0.0018953202972887206,
                1.6982440304226157e-23)),
            "pols_act": (210.19784504904382, 1.0, (
                0.0, 0.5619684853553867, 0.18928087760214576, 0.00044738023370744607,
                1.6982315849971606e-23)),
            "pols_care": (13.832792004336863, 0.052897735982905474, (
                0.0, 0.023294538920201217, 0.05212953645906513, 0.0014479400635812746,
                1.244542545520179e-28)),
            "pols_prem": (212.9608396042068, 1.0, (
                0.0, 0.5658425241383939, 0.19997907935437645, 0.0008796009328852746,
                1.6982440304226157e-23)),
            "premiums": (14305.305717806716, 67.17340964842876, (
                0.0, 38.00957167044927, 13.433276618587172, 0.059085793791842645,
                1.1407684193857708e-21)),
            "claims_annuity": (6314.092257477307, 24.644982035322577, (
                0.0, 11.963051638138836, 23.021039922562135, 0.4358742416713093,
                1.549090122432391e-37)),
            "claims_lapse": (1663.3130547853666, 6.658956585415612, (
                0.0, 5.610715047427058, 3.6310738347402944, 0.013240845312693391,
                7.236662948430434e-23)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1691.3343736009592, 709.3484493392481, (
                0.0, 2.605533180243013, 1.1595610192157295, 0.009207917040293934,
                1.1761958142855373e-22)),
            "claim_expenses": (24.640827008752083, 0.09813296969964411, (
                0.0, 0.03646541326146615, 0.09738209750041638, 0.0029885009833106545,
                1.9017988105288728e-39)),
            "net_cf": (4611.925204934332, 642.1750396908193, (
                0.0, 17.793806391378894, -14.475780255431404, -0.4022257112157646,
                9.507822084729125e-22)),
            "liability_cf": (-4611.925204934332, 642.1750396908193, (
                -0.0, -17.793806391378894, 14.475780255431404, 0.4022257112157646,
                -9.507822084729125e-22)),
        },
        "result_states": {
            "pols_pg1": (1.305966783757815, 0.005050318483381426, (
                0.0, 0.0017898890542109892, 0.005030382031746471, 0.0002867448114977529,
                1.2445425455150152e-28)),
            "pols_pg2": (3.290049557235794, 0.012836475497057402, (
                0.0, 0.00476952821955464, 0.012794585520360034, 0.0005236726196541931,
                5.163633741422712e-40)),
            "pols_pg3": (3.6554104469014215, 0.014317678348124462, (
                0.0, 0.00580861675363502, 0.014253409938287429, 0.00037636066975814316,
                1.115473523290874e-51)),
            "pols_pg4": (2.4998611127231523, 0.009993801315050673, (
                0.0, 0.004857881474196178, 0.009309519803506302, 0.00010037581638052034,
                5.5102070892452155e-80)),
            "pols_pg5": (1.624476332313493, 0.007394477768926584, (
                0.0, 0.0039844736898078, 0.005073819444680685, 1.5310258610589592e-05,
                1.1380190079717304e-113)),
            "pols_karenz": (1.4570277714051887, 0.00587021971614863, (
                0.0, 0.0020841497287965834, 0.005667819720484201, 0.00014547588768007547,
                0.0)),
            "pols_entry": (0.2537228011563739, 0.0010581924446318117, (
                0.0, 0.0003477554759422598, 0.0009490837797443354, 2.245716863311328e-05,
                0.0)),
            "pols_grad": (0.22817701815095795, 0.0009442685910852588, (
                0.0, 0.00034409468767666483, 0.0009134674330743343, 2.2622560921115075e-05,
                0.0)),
            "pols_reactiv": (0.009733933789979665, 4.6956207701296255e-05, (
                0.0, 1.8821247123060616e-05, 3.467260674624953e-05, 3.853649692511298e-07,
                0.0)),
            "pols_death": (0.5412542463343011, 0.002126543483516834, (
                0.0, 0.0006805229687986634, 0.0019396098525306744, 0.00010646560627344568,
                1.5284207914332852e-23)),
            "pols_lapse": (0.45874575366569903, 0.005141806812664375, (
                0.0, 0.0009437947317581438, 0.00023592539248264578, 5.224340968047943e-07,
                2.1375211272082004e-27)),
            "mort_rate": (123.5940288528, 1.0, (
                0.0, 0.0121607383, 0.0573696547, 0.2482018675, 1.0)),
            "mort_rate_care_pg5": (357.05102835888897, 1.0, (
                0.0, 0.10427117771133487, 0.41241222883494644, 0.9232795426426464, 1.0)),
            "inc_rate": (133.2031969188, 0.5, (
                0.0, 0.0074043389, 0.0586780759, 0.4650133726, 0.5)),
            "lapse_rate": (13.680000000000003, 0.06, (
                0.0, 0.02, 0.015, 0.015, 0.015)),
            "premium_pp": (48364.85494686872, 67.17340964842876, (
                0.0, 67.17340964842876, 67.17340964842876, 67.17340964842876,
                67.17340964842876)),
        },
    },
}
# END generated fingerprint: Pflege_DE_SEC
