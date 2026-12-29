"""BU_DE_SEC: the Berufsunfaehigkeitsversicherung in force at a valuation date, compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the claims, which this model holds by onset and claim year, against
``BU_DE_S``'s lists by claim duration; the opening state, a share of the policies in force
in each of three ledgers; the claims and the run-off open at the valuation date, in closed
form; what of today's basis reaches them; the checks, each on the error it is there for;
the caps, and the tariff no premium can be struck on; and C4, the compiled model against
modelx, on the splice grid, at the contract's extremes and where the caps bind
(DELIB-SEC-PLAN.md §5, §6.9).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import gc
import math

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    SEC_FULL, Cases, SecTests, cases, close, point, put, raised, reading, s_model,
    sec_model, spliced)
from de_sec_support import (
    _bu_c4_also, compiled_case, compiled_mismatches, frame_mismatches, full_sweep,
    run_compiled, sweep)

SEC = "BU_DE_SEC"
FILE = "model_point_table_sec.csv"
CLAIMS, RUNOFF = "inforce_claims_sec.csv", "inforce_runoff_sec.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    cover = 12 * (proj["cover_end_age_max"] - proj["entry_age_min"])
    t, s, ages = cover + data["future_horizon_mth"] + 2, cover + 2, (
        proj["cover_end_age_max"] + 1)
    return {"t": t, ("t", "timing"): (t, 12), ("t", "kind"): (t, 12), ("t", "k"): (t, 12),
            ("t", "cy", "part"): (t, 12, 4),
            "s": s, ("s", "k"): (s, 12), ("s", "cy", "part"): (s, 12, 4),
            ("onset", "cy"): (s, 12),
            "z": t, "x": ages, ("x", "cy"): (ages, 12), "cy": 12}


def _extremes():
    """The longest frames the contract allows, from entry at 15 to an *Endalter* of 67: a
    level contract issued at the valuation date, and an escalating one, with a *Karenzzeit*
    of ten years and an *AU-Klausel* that costs something, issued 120 months after it."""
    table = CASES.committed()
    level = table.loc[[1]].assign(entry_age=15)
    steep = table.loc[[4]].assign(entry_age=15, karenz_months=120, au_klausel=True,
                                  au_uplift=1.5)
    rows = pd.concat([level, steep.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


NUMBER, WHOLE_YEARS = "a number, 0 or more", "a whole number of years, 1 or more"
DUE = "on a policy in force with an instalment still to come"
OF_ITS_CLAIM = ("rente_pay_pp_init must be from a sixth of to six times the monthly "
                "BU-Rente the point's terms give a claim of that z; it is not")
OF_ITS_RUNOFF = ("rente_pay_pp_init must be from a sixth of to six times the monthly "
                 "BU-Rente the point's terms can give a claim that ended at that k; it is "
                 "not")
SHARES = (f"{FILE}: pols_actv_init and the shares of {CLAIMS} and {RUNOFF} must sum to 1 "
          "on a policy in force; they do not at point_id ")

CASES = Cases(
    sec=SEC,
    # Branches S's own points leave: an escalating contract whose Karenzzeit ends in the
    # second claim year, with an AU-Klausel that costs something, a Risikozuschlag and
    # benefits that end five years before cover; a claim eleven and a half years old at the
    # valuation date, which the ultimate claim year holds beside younger ones; and one still
    # inside its Karenzzeit then, and still paying premium, on a contract without a
    # Wiedereingliederungshilfe whose benefits end seven years before cover.
    variants={101: (4, {"policy_id": "BU-V00101", "karenz_months": 15,
                        "prem_mode": "half_yearly", "beitragsdyn_rate": 0.05,
                        "au_klausel": True, "au_uplift": 1.25, "risk_factor": 1.2,
                        "benefit_end_age": 62}),
              102: (7, {"policy_id": "BU-V00102", "claim_duration_init": 139,
                        "leistungsdyn_rate": 0.03}),
              103: (7, {"policy_id": "BU-V00103", "karenz_months": 24,
                        "prem_mode": "quarterly", "benefit_end_age": 60,
                        "wiedereingliederung_months": 0})},
    splices=((1, 1), (1, 143), (2, 12), (3, 287), (5, 6), (6, 30), (7, 4), (8, 60),
             (9, 215), (9, 263), (10, 200), (12, 443), (13, 12), (13, 24), (101, 16),
             (102, 5), (103, 16), (103, 120),
             # the full grid's
             (1, 443), (2, 299), (3, 132), (4, 35), (4, 36), (4, 503), (5, 7), (5, 215),
             (6, 1), (6, 263), (7, 5), (7, 183), (8, 1), (8, 119), (9, 12), (10, 13),
             (11, 13), (11, 347), (12, 1), (13, 203), (101, 15), (101, 27), (101, 443),
             (101, 444), (102, 2), (102, 100), (103, 15), (103, 99)),
    futures=((1, 1), (8, 5), (13, 11), (4, 120), (9, 13), (101, 40)),
    full=frozenset({(1, 443), (2, 299), (3, 132), (4, 35), (4, 36), (4, 503), (5, 7),
                    (5, 215), (6, 1), (6, 263), (7, 5), (7, 183), (8, 1), (8, 119), (9, 12),
                    (10, 13), (11, 13), (11, 347), (12, 1), (13, 203), (101, 15), (101, 27),
                    (101, 443), (101, 444), (102, 2), (102, 100), (103, 15), (103, 99),
                    (4, -120), (9, -13), (101, -40)}),
    # S's 0 in this column asks for the tariff's premium, which a policy in force brings;
    # and result_states publishes the reactivation rate by claim duration laid out along t,
    # which no restated row moves: the module compares its other columns below.
    splice_exempt=frozenset({"gross_prem_ann", "result_states"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
        "pols_actv", "pols_death_actv", "pols_lapse", "pols_inception", "pols_dis_coh",
        "dis_val_coh", "pols_dis_year", "dis_val_year", "pols_dis", "pols_dis_paid",
        "dis_val_paid", "pols_death_dis", "pols_recovery", "runoff_value_in",
        "pols_runoff_slot", "runoff_val", "pols_runoff", "pols_death_runoff",
        "pols_reactivation", "pols_death", "pols_maturity_actv", "pols_maturity_dis",
        "pols_maturity_runoff", "pols_maturity", "pols_prem", "premiums", "surplus_credit",
        "claims", "expenses", "claim_expenses", "net_cf", "liability_cf"}),
    held=(("rechnungszins", 0.0025, ("prem_gross_level_pp", ("prem_gross_pp", (0,)))),
          ("inc_load_first", 1.5, ("prem_gross_level_pp",)),
          ("acq_rate", 0.02, ("prem_gross_level_pp",)),
          ("admin_flat_ann", 24.0, ("prem_gross_level_pp",)),
          ("inception_table.csv", lambda t: t.assign(inc_rate=1.1 * t["inc_rate"]),
           ("prem_gross_level_pp",)),
          ("freq_loading_table.csv", lambda t: t.assign(freq_load=t["freq_load"] + 0.01),
           ("freq_load", ("prem_gross_pp", (0,)), ("prem_zahl_pp", (0,))))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": ("a whole number of years, 0 or more", (-1,)),
        "bu_rente_mth": ("a number above 0", (0.0, -1.0)),
        "cover_end_age": (WHOLE_YEARS, (0,)),
        "benefit_end_age": (WHOLE_YEARS, (0,)),
        "karenz_months": ("a whole number of months from 0 to 120", (-1, 121)),
        "leistungsdyn_rate": ("a number from 0 to below 1", (-0.01, 1.0, 2.0)),
        "beitragsdyn_rate": ("a number from 0 to below 1", (-0.01, 1.0, 3.0)),
        "gross_prem_ann": (NUMBER, (-1.0,)),
        "beitragsverrechnung": ("a number above 0 and up to 1", (0.0, -0.1, 1.01, 70.0)),
        "risk_factor": ("a number from 1 to 10", (0.0, 0.25, 10.01, 125.0)),
        "au_uplift": ("a number from 1 to 10", (0.0, 0.25, 10.01, 125.0)),
        "wiedereingliederung_months": ("a whole number of months from 0 to 120",
                                       (-1, 121, 9000)),
        "freq_load_init": ("a number from 0 to below 2", (-0.1, 2.0, 105.0)),
        "beitragsverrechnung_init": ("a number from 0 to 1", (-0.1, 1.01, 70.0)),
        "pols_actv_init": ("a number from 0 to 1", (-0.1, 1.01, 99.1)),
    },
    # A level premium has no Beitragsdynamik, and a point without the AU-Klausel no uplift.
    # The premium's columns are asked of a policy in force while a bill reads them: point 14
    # has them to come, and 7 and 15 have one before their next anniversary.
    read_on={"beitragsdyn_rate": (4, 14), "au_uplift": (10, 19), "risk_factor": (4, 14),
             "beitragsverrechnung": (4, 14), "beitragsverrechnung_init": (7, 15)},
    # A quarter less of two of them is not a state: a surcharge is 1 or more, and the shares
    # sum to 1, within 1e-10.  The mixed group below says what the active share does.  Of
    # the points whose year under way has a bill to come, 7 has nobody left to pay it.
    moves={"freq_load_init": (6, 1.05), "pols_actv_init": (6, 1.0 - 5e-11),
           "beitragsverrechnung_init": (15, 0.6)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("benefits that end at entry", put(9, benefit_end_age=45),
         f"{FILE}: benefit_end_age must be above entry_age; it is not at point_id [9]"),
        ("benefits past the cover", put(9, benefit_end_age=68),
         f"{FILE}: benefit_end_age must be cover_end_age or less; it is not at point_id "
         "[9]"),
        ("in force without its premium", put(14, gross_prem_ann=0.0),
         f"{FILE}: gross_prem_ann must be above 0 {DUE}; it is not at point_id [14]"),
        ("the last instalment due in month 0, and no premium",
         put(14, duration_mth=492, gross_prem_ann=0.0),
         f"{FILE}: gross_prem_ann must be above 0 {DUE}; it is not at point_id [14]"),
        ("in force without its surcharge", put(14, freq_load_init=0.0),
         f"{FILE}: freq_load_init must be 1 or more {DUE}; it is not at point_id [14]"),
        ("a surcharge given without its 1", put(15, freq_load_init=0.03),
         f"{FILE}: freq_load_init must be 1 or more {DUE}; it is not at point_id [15]"),
        ("a surcharge on new business", put(3, freq_load_init=1.05),
         f"{FILE}: freq_load_init must be 0 on a policy not in force, duration_mth 0 or "
         "less; it is not at point_id [3]"),
        ("in force without its year's ratio", put(7, beitragsverrechnung_init=0.0),
         f"{FILE}: beitragsverrechnung_init must be above 0 {DUE} in the policy year under "
         "way; it is not at point_id [7]"),
        ("the year's last instalment due in month 0, and no ratio",
         put(15, duration_mth=105, beitragsverrechnung_init=0.0),
         f"{FILE}: beitragsverrechnung_init must be above 0 {DUE} in the policy year under "
         "way; it is not at point_id [15]"),
        ("a year under way on new business", put(3, beitragsverrechnung_init=0.7),
         f"{FILE}: beitragsverrechnung_init must be 0 on a policy not in force, "
         "duration_mth 0 or less; it is not at point_id [3]"),
        ("a share on new business", put(3, pols_actv_init=1.0),
         f"{FILE}: pols_actv_init must be 0 on a policy not in force, duration_mth 0 or "
         "less; it is not at point_id [3]"),
        ("shares that do not sum to 1", put(14, pols_actv_init=0.99),
         f"{SHARES}[14]"),
        ("shares that sum to 1 and a hair", put(6, pols_actv_init=1.0 - 2e-10),
         f"{SHARES}[6]"),
        ("a premium form that is neither", put(5, premium_form="steigend"),
         f"{FILE}: premium_form must be level or dynamik; it is not at point_id [5]"),
        ("a Zahlweise with no row", put(5, prem_mode="weekly"),
         "freq_loading_table.csv has no row for the prem_mode of point_id [5]"),
        ("a Berufsgruppe with no row", put(5, berufsgruppe="BG6"),
         "occupation_table.csv has no row for the berufsgruppe of point_id [5]"),
        ("a clause that is neither", put(5, au_klausel="ja"),
         f"{FILE}: au_klausel must be True or False; it is not at point_id [5]"),
        ("a blank clause", put(5, au_klausel=None),
         f"{FILE}: au_klausel must be True or False; it is not at point_id [5]"),
    ),
    tables=(
        ("claims without their Rente", CLAIMS,
         lambda t: t.drop(columns="rente_pay_pp_init"),
         f"{CLAIMS} has no rente_pay_pp_init column"),
        ("a claim of no point", CLAIMS, _cell("point_id", None),
         f"{CLAIMS}: point_id must be a whole number; it is not on line [2]"),
        ("a claim of half a month", CLAIMS, _cell("z", 1.5, 5),
         f"{CLAIMS}: z must be a whole number; it is not on line [5]"),
        ("a claim of a point the table lacks", CLAIMS, _cell("point_id", 99),
         f"{CLAIMS}: point_id must be one of {FILE}; it is not on line [2]"),
        ("a claim on new business", CLAIMS, _cell("point_id", 1),
         f"{CLAIMS}: point_id must be of a policy in force, duration_mth above 0; it is "
         "not on line [2]"),
        ("two rows for one duration", CLAIMS, _cell("z", 1, 4),
         f"{CLAIMS}: a point must have one row for a z; it has more on line [4]"),
        ("a claim that has not begun", CLAIMS, _cell("z", 0, 3),
         f"{CLAIMS}: z must be from 1 to the point's duration_mth; it is not on line [3]"),
        ("a claim older than its policy", CLAIMS, _cell("z", 201),
         f"{CLAIMS}: z must be from 1 to the point's duration_mth; it is not on line [2]"),
        ("a share above 1", CLAIMS, _cell("pols_dis_init", 100.0),
         f"{CLAIMS}: pols_dis_init must be a number from 0 to 1; it is not on line [2]"),
        ("a claim without a Rente", CLAIMS, _cell("rente_pay_pp_init", 0.0),
         f"{CLAIMS}: {OF_ITS_CLAIM} on line [2]"),
        ("a claim with a blank one", CLAIMS, _cell("rente_pay_pp_init", None, 3),
         f"{CLAIMS}: {OF_ITS_CLAIM} on line [3]"),
        ("a Rente a year", CLAIMS, _cell("rente_pay_pp_init", 21600.0),
         f"{CLAIMS}: {OF_ITS_CLAIM} on line [2]"),
        ("a twelfth of one, on a contract with increases", CLAIMS,
         _cell("rente_pay_pp_init", 1462.79 / 12, 127), f"{CLAIMS}: {OF_ITS_CLAIM} on "
         "line [127]"),
        ("an endless Rente", CLAIMS, _cell("rente_pay_pp_init", math.inf, 3),
         f"{CLAIMS}: {OF_ITS_CLAIM} on line [3]"),
        ("a run-off without its share", RUNOFF,
         lambda t: t.drop(columns="pols_runoff_init"),
         f"{RUNOFF} has no pols_runoff_init column"),
        ("a run-off of no month", RUNOFF, _cell("k", None),
         f"{RUNOFF}: k must be a whole number; it is not on line [2]"),
        ("a run-off of a point the table lacks", RUNOFF, _cell("point_id", 99),
         f"{RUNOFF}: point_id must be one of {FILE}; it is not on line [2]"),
        ("a run-off on new business", RUNOFF, _cell("point_id", 1),
         f"{RUNOFF}: point_id must be of a policy in force, duration_mth above 0; it is "
         "not on line [2]"),
        ("two rows for one month", RUNOFF, _cell("k", 1, 3),
         f"{RUNOFF}: a point must have one row for a k; it has more on line [3]"),
        ("a run-off of a year", RUNOFF, _cell("k", 12, 4),
         f"{RUNOFF}: k must be from 1 to 11 and below the point's duration_mth; it is not "
         "on line [4]"),
        ("a run-off as old as its policy", RUNOFF, _cell("point_id", 19),
         f"{RUNOFF}: k must be from 1 to 11 and below the point's duration_mth; it is not "
         "on line [2]"),
        ("a share below 0", RUNOFF, _cell("pols_runoff_init", -0.1),
         f"{RUNOFF}: pols_runoff_init must be a number from 0 to 1; it is not on line [2]"),
        ("a run-off without a Rente", RUNOFF, _cell("rente_pay_pp_init", 0.0),
         f"{RUNOFF}: {OF_ITS_RUNOFF} on line [2]"),
        ("a run-off a year", RUNOFF, _cell("rente_pay_pp_init", 24000.0, 5),
         f"{RUNOFF}: {OF_ITS_RUNOFF} on line [5]"),
        ("a twelfth of a run-off", RUNOFF, _cell("rente_pay_pp_init", 2000.0 / 12, 5),
         f"{RUNOFF}: {OF_ITS_RUNOFF} on line [5]"),
        ("inception without its rate", "inception_table.csv",
         lambda t: t.drop(columns="inc_rate"),
         "inception_table.csv has no inc_rate column"),
        ("no inception at all", "inception_table.csv", lambda t: t.iloc[:0],
         "inception_table.csv has no rows"),
        ("an inception age past 150", "inception_table.csv", _cell("age", 151, 7),
         "inception_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[7]"),
        ("an inception rate past 1", "inception_table.csv",
         _cell("inc_rate", math.nextafter(1.0, 2.0), 8),
         "inception_table.csv: inc_rate must be a number from 0 to 1; it is not on line "
         "[8]"),
        ("a gap in the inception ages", "inception_table.csv", lambda t: t.drop(index=9),
         "inception_table.csv: the ages must run without a gap or a repeat"),
        ("claim years without their factor", "claim_duration_table.csv",
         lambda t: t.drop(columns="mort_dis_sel_factor"),
         "claim_duration_table.csv has no mort_dis_sel_factor column"),
        ("a reactivation rate past 1", "claim_duration_table.csv",
         _cell("recov_rate", 25.0),
         "claim_duration_table.csv: recov_rate must be a number from 0 to 1; it is not on "
         "line [2]"),
        ("a select factor below 0", "claim_duration_table.csv",
         _cell("mort_dis_sel_factor", -1.0, 3),
         "claim_duration_table.csv: mort_dis_sel_factor must be a number from 0 to 50; it "
         "is not on line [3]"),
        ("a select factor in per cent", "claim_duration_table.csv",
         _cell("mort_dis_sel_factor", 120.0, 12),
         "claim_duration_table.csv: mort_dis_sel_factor must be a number from 0 to 50; it "
         "is not on line [12]"),
        ("ten claim years", "claim_duration_table.csv", lambda t: t.iloc[:10],
         "claim_duration_table.csv: the claim years must run from 1 to 11, each once, the "
         "last the ultimate"),
        ("a twelfth claim year", "claim_duration_table.csv",
         lambda t: pd.concat([t, t.tail(1).assign(dur_year=12)]),
         "claim_duration_table.csv: the claim years must run from 1 to 11, each once, the "
         "last the ultimate"),
        ("mortality without the claims' rate", "mortality_table.csv",
         lambda t: t.drop(columns="mort_rate_dis"),
         "mortality_table.csv has no mort_rate_dis column"),
        ("no mortality at all", "mortality_table.csv", lambda t: t.iloc[:0],
         "mortality_table.csv has no rows"),
        ("half a year of age", "mortality_table.csv", _cell("age", 20.5, 4),
         "mortality_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[4]"),
        ("an active death rate below 0", "mortality_table.csv",
         _cell("mort_rate_actv", -0.001, 5),
         "mortality_table.csv: mort_rate_actv must be a number from 0 to 1; it is not on "
         "line [5]"),
        ("a claims' death rate that is no number", "mortality_table.csv",
         _cell("mort_rate_dis", "x", 6),
         "mortality_table.csv: mort_rate_dis must be a number from 0 to 1; it is not on "
         "line [6]"),
        ("a mortality age twice", "mortality_table.csv", _cell("age", 19, 2),
         "mortality_table.csv: the ages must run without a gap or a repeat"),
        ("occupations without their loading", "occupation_table.csv",
         lambda t: t.drop(columns="occ_factor"),
         "occupation_table.csv has no occ_factor column"),
        ("a Berufsgruppe twice", "occupation_table.csv", _cell("berufsgruppe", "BG1", 3),
         "occupation_table.csv: berufsgruppe must appear once; it does not at berufsgruppe "
         "['BG1']"),
        ("a loading of nothing", "occupation_table.csv", _cell("occ_factor", 0.0, 3),
         "occupation_table.csv: occ_factor must be a number above 0 and up to 50; it is "
         "not at berufsgruppe ['BG2']"),
        ("a loading in per cent", "occupation_table.csv", _cell("occ_factor", 140.0, 3),
         "occupation_table.csv: occ_factor must be a number above 0 and up to 50; it is "
         "not at berufsgruppe ['BG2']"),
        ("lapses without their rate", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("no lapses at all", "lapse_table.csv", lambda t: t.iloc[:0],
         "lapse_table.csv has no rows"),
        ("a lapse rate past 1", "lapse_table.csv", _cell("lapse_rate", 4.0, 3),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [3]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=2),
         "lapse_table.csv: the policy years must run from 1 without a gap or a repeat"),
    ),
    not_issued=(
        ("an Eintrittsalter under 15", 1, {"entry_age": 14},
         "entry_age 14 is below entry_age_min, 15"),
        ("a cover past 67", 1, {"cover_end_age": 68},
         "cover_end_age 68 is above cover_end_age_max, 67"),
        ("in force past its cover", 17, {"duration_mth": 120},
         "duration_mth 120 is at or past the end of cover, policy month 120"),
        ("past it by months, and without its ratios", 17,
         {"duration_mth": 125, "beitragsverrechnung_init": None,
          "beitragsverrechnung": None},
         "duration_mth 125 is at or past the end of cover, policy month 120"),
    ),
    # New business, a claim alone, every state at once, a last month, benefits over before
    # cover, a Karenzzeit of twelve months, and a policy issued later.
    sampled=(8, 7, 14, 17, 18, 22, 24),
    unread=(
        ("a Beitragsdynamik on a level premium", 7, {}, {"beitragsdyn_rate": None}),
        ("the uplift of a clause not elected", 7, {}, {"au_uplift": None}),
        ("a premium with no instalment left", 14, {"duration_mth": 493},
         {"gross_prem_ann": None, "freq_load_init": None, "risk_factor": None,
          "beitragsverrechnung_init": None, "beitragsverrechnung": None}),
        ("one no contract has, with no instalment left", 14, {"duration_mth": 493},
         {"gross_prem_ann": -1.0, "freq_load_init": 105.0, "risk_factor": 0.0,
          "beitragsverrechnung_init": 70.0, "beitragsverrechnung": 70.0}),
        ("the ratio of a year whose instalments are paid", 15, {"duration_mth": 106},
         {"beitragsverrechnung_init": None}),
        ("one no contract has, on an anniversary", 20, {},
         {"beitragsverrechnung_init": -1.0}),
        ("a new ratio in the last policy year", 17, {}, {"beitragsverrechnung": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("claim_maint_cost_mth", 24.0, "claim_expenses", [13]),
)


@pytest.fixture(scope="module", autouse=True)
def _seldom_collected():
    """Fewer passes of the cyclic collector.  A point in modelx is up to 840,000 objects,
    and at the default thresholds the passes over them take as long as the projections."""
    shipped = gc.get_threshold()
    gc.set_threshold(50_000, *shipped[1:])
    yield
    gc.set_threshold(*shipped)
    gc.unfreeze()


@pytest.fixture(autouse=True)
def _release(request):
    """Drop the points a test projected on a model the module shares, up to 250 MB each, but
    not the whole table on ``sec_model``, which three tests read; and collect, then freeze,
    so that no later pass goes over what is left."""
    yield
    for name in ("sec_model", "s_model", "spliced"):
        if name in request.fixturenames:
            model = request.getfixturevalue(name)
            model = model.sec if name == "spliced" else model
            if (name != "sec_model" or len(model.Projection.itemspaces)
                    < len(model.Data.model_point_table())):
                model.Projection.clear_items()
    gc.collect()
    gc.freeze()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="prem_mode_months"), "has no prem_mode_months column"),
    (lambda t: pd.concat([t, t.head(1)]),
     "prem_mode must appear once; it does not at prem_mode ['annual']"),
    (_cell("prem_mode_months", 5),
     "prem_mode_months must divide the 12 months of a year; it does not at prem_mode "
     "['annual']"),
    (_cell("freq_load", 0.05, 5),
     "freq_load must be a number from 1 to below 2; it is not at prem_mode ['monthly']"),
], ids=("no months", "a Zahlweise twice", "a bill every five months",
        "a surcharge without its 1"))
def test_the_payment_frequencies_are_checked_as_the_model_points_are_read(
        tmp_path, edit, message):
    """A policy in force is asked for its premium only while an instalment is still to come,
    which the months between two of them say.  So the model point table reads the payment
    frequencies, and a file that holds none it can run on is refused there."""
    file = "freq_loading_table.csv"
    with reading(CASES.inputs(tmp_path, edits={file: edit}), "frequency") as model:
        text = raised(model.Data.model_point_table)
        colon = "" if message.startswith("has no") else ":"
        assert text == f"ValueError: {file}{colon} {message}", text


# ---------------------------------------------------------------------------
# The claims, by onset and claim year, against S's lists by claim duration


def _year(listed, cy):
    """What one of S's lists by claim duration holds in claim year ``cy``, the eleventh
    being every duration from 121 on."""
    return listed[12 * cy - 12:None if cy == 11 else 12 * cy]


@pytest.mark.parametrize("kind, s_point, month", [
    ("twin", 5, None), ("twin", 7, None), ("twin", 102, None), ("derived", 1, 143),
    ("derived", 101, 16), ("derived", 103, 16)],
    ids=lambda value: str(value))
def test_the_claims_of_a_claim_year_are_s_s_over_its_durations(spliced, kind, s_point,
                                                               month):
    """``BU_DE_S`` lists a month's claims by claim duration, shifting the list each month;
    this model finds them by their onset.

    A claim year's count, and its count times the *BU-Rente* each claim is on, are the sums
    of S's lists over the year's durations; the *Karenzzeit* parts them where S cuts its
    list; and a group of claims enters each claim year as S's list has it there, the
    eleventh with every older group that is as many months from its next increase.
    """
    s = spliced.s_point(s_point)
    p, d = spliced.row(kind, s_point, month)
    karenz, last, found = p.karenz_months(), p.proj_len() - 1, []
    for t in sorted({*range(0, last, 7), last}):
        u, lists = p.duration_mth(t), s.dis_cohorts(t + d)
        for cells, listed in (("pols_dis_", lists[0]), ("dis_val_", lists[1])):
            unpaid = [n if z <= karenz else 0.0 for z, n in enumerate(listed, start=1)]
            paid = [0.0 if z <= karenz else n for z, n in enumerate(listed, start=1)]
            for cy in range(1, 12):
                for part, values in ((p.ALL, listed), (p.UNPAID, unpaid), (p.PAID, paid)):
                    want = sum(_year(values, cy))
                    got = p.cells[cells + "year"](t, cy, part)
                    if not close(want, got):
                        found.append(f"{cells}year({t}, {cy}, {part}): {got}, S's {want}")
                z = 12 * cy - 11
                if z <= u:
                    want = sum(listed[z - 1::12] if cy == 11 else listed[z - 1:z])
                    got = p.cells[cells + "coh"](u - z, cy)
                    if not close(want, got):
                        found.append(f"{cells}coh({u - z}, {cy}): {got}, S's {want}")
    assert not found, f"{len(found)} differ, first:\n  " + "\n  ".join(found[:10])


def test_the_claim_rates_are_s_s_by_claim_year(sec_model, s_model):
    """S returns a month's eleven rates as one tuple, and this model one number for an
    attained age and a claim year: the same, on both bases, at every age point 4 reaches."""
    s, p = projection(s_model, 4), point(sec_model, 4)
    for u in range(0, s.first_len(), 12):
        x = s.age(u)
        assert x == s.age_first(u) == p.age(u) == p.age_first(u)
        for cy in range(1, 12):
            want = (s.mort_rate_dis_mth_year(u)[cy - 1], s.recov_rate_mth_year()[cy - 1],
                    s.mort_rate_dis_first_mth_year(u)[cy - 1],
                    s.recov_rate_first_mth_year()[cy - 1])
            got = (p.mort_rate_dis_mth_year(x, cy), p.recov_rate_mth_year(cy),
                   p.mort_rate_dis_first_mth_year(x, cy), p.recov_rate_first_mth_year(cy))
            assert got == pytest.approx(want, rel=1e-13), (x, cy)
            assert p.dis_surv_mth(x, cy) == (1.0 - got[0]) * (1.0 - got[1])
            assert p.dis_surv_first_mth(x, cy) == (1.0 - got[2]) * (1.0 - got[3])


def test_the_survivors_leave_with_the_last_month(sec_model, s_model):
    """S's frame ends with every ledger still holding lives, which its cells carry one month
    further.  Here they leave each ledger as the last month's :func:`pols_maturity`, and
    the count's instants are S's in every month before."""
    for label in (1, 5, 7, 8):
        s, p = projection(s_model, label), point(sec_model, label)
        n = s.proj_len()
        last = p.proj_len() - 1
        assert last == n - 1
        want = (s.pols_actv(n), s.pols_dis(n), s.pols_runoff(n), s.pols_if(n))
        got = (p.pols_maturity_actv(last), p.pols_maturity_dis(last),
               p.pols_maturity_runoff(last), p.pols_maturity(last))
        assert min(want) > 0.0 and got == pytest.approx(want, rel=1e-9), label
        assert p.pols_if_at(last, p.AFT_DECR) == pytest.approx(0.0, abs=1e-14)
        for t in range(n):
            assert close(p.pols_if_at(t, p.BEF_DECR), s.pols_if_at(t, "BEG")), (label, t)
            if t < last:
                assert p.pols_maturity(t) == 0.0
                assert close(p.pols_if_at(t, p.AFT_DECR), s.pols_if_at(t, "END")), (label,
                                                                                    t)


@pytest.mark.parametrize("months", (1, 5, 11))
def test_a_run_off_of_another_length_is_s_s_too(months):
    """``runoff_months`` counts slots: with one, five or eleven of them the twin is S's, on
    both bases, whole."""
    refs = {"runoff_months": months}
    with (reading(model_path("BU_DE_S"), "slots", refs) as s_model,
          reading(model_path(SEC), "slots", refs) as model):
        s, p = projection(s_model, 8), point(model, 8)
        full_sweep(s)
        assert frame_mismatches(s.result_cf(), p.result_cf(), atol=0.0) == []
        assert CASES.twin_faults(s, p, 0) == []


@pytest.mark.parametrize("kind, s_point, month", [
    ("twin", 7, None), ("derived", 9, 215), ("derived", 101, 16), ("future", 8, -5)],
    ids=lambda value: str(value))
def test_the_transitions_go_on_and_the_profile_by_claim_duration_starts_anew(
        spliced, kind, s_point, month):
    """``result_states`` is S's from month ``d`` on, but for ``recov_rate``, which is no
    rate of a month: it lays the reactivation rates out by claim duration, from the first,
    on either model's frame."""
    s = spliced.s_point(s_point)
    p, d = spliced.row(kind, s_point, month)
    mine, theirs = p.result_states(), s.result_states()
    assert list(mine.columns) == list(theirs.columns)
    moved = [column for column in mine.columns if column != "recov_rate"]
    assert frame_mismatches(theirs, mine, t_offset=d, columns=moved, atol=0.0) == []
    assert mine["recov_rate"].tolist() == [s.recov_rate(t + 1) for t in range(len(mine))]


# ---------------------------------------------------------------------------
# What a policy in force brings with it


def test_in_force_no_cell_of_the_pricing_run_is_read():
    """The guaranteed premium of a policy in force is read, not struck again: neither
    report and no check of it evaluates a cell of the first-order run, whose basis is
    today's.  On new business they evaluate every one."""
    with reading(model_path(SEC), "pricing") as model:
        for label in (7, 14, 18, 22):
            p = point(model, label)
            sweep(p)
            read = [name for name, cells in p.cells.items()
                    if "_first" in name and list(cells.keys())]
            assert read == [], label
        p = point(model, 8)
        sweep(p)
        assert [name for name, cells in p.cells.items()
                if "_first" in name and not list(cells.keys())] == []


def _short(**values):
    """A point in force with two years of cover left, in every state the contract has and on
    an annual premium, and its claims and run-off: every flow and every exit to come."""
    return _in_force(
        [(17, {"duration_mth": 96, "prem_mode": "annual", "freq_load_init": 1.0,
               "pols_actv_init": 0.9, "policy_count": 1.0} | values)],
        claims=[(1, 2, 0.02, 1000.0), (1, 30, 0.06, 1000.0 * 1.02 ** 2)],
        runoff=[(1, 1, 0.02, 1000.0)])


# What of today's basis moves no cash flow of a policy in force: the first-order basis and
# the surcharge, which are new business's, and the bounds and the tolerance, which are the
# model's.  Everything else does.
MOVES_NOTHING_IN_FORCE = {
    "rechnungszins", "acq_rate", "inc_load_first", "recov_load_first",
    "mort_dis_load_first", "mort_actv_load_first", "freq_loading_table.csv freq_load",
    "roll_fwd_tol", "entry_age_min", "cover_end_age_max", "future_horizon_mth"}


def test_what_of_today_reaches_a_policy_in_force(tmp_path):
    """Every Reference and every number of the six assumption tables, moved one at a time:
    those that move a cash flow of a policy in force are those ``model-sec.md`` lists, and
    no other."""
    table, edits = _short()
    folder = CASES.inputs(tmp_path, table, edits)
    still = set()
    with reading(folder, "today") as model:
        space, data = model.Projection, model.Data
        shipped = point(model, 1).result_cf()
        def moved(owner, name, value):
            was = owner.refs[name]
            setattr(owner, name, value)
            frame = point(model, 1).result_cf()
            setattr(owner, name, was)
            return not frame.equals(shipped)
        numbers = [(space, name) for name, value in space.refs.items()
                   if name.islower() and name != "idx"
                   and isinstance(value, (int, float))]
        for owner, name in [*numbers, (data, "future_horizon_mth")]:
            value = owner.refs[name]
            step = 0.97 * value if isinstance(value, float) else value + (
                -1 if name == "entry_age_min" else 1)
            if not moved(owner, name, step):
                still.add(name)
        for name, file in list(data.refs.items()):
            if not name.endswith("_file") or name in ("model_point_file",
                                                      "inforce_claims_file",
                                                      "inforce_runoff_file"):
                continue
            frame = pd.read_csv(data.input_dir() / file)
            for column in frame.select_dtypes("number").columns.drop(
                    ["age", "dur_year", "policy_year"], errors="ignore"):
                other = (frame[column].replace({12: 6, 6: 12})
                         if column == "prem_mode_months" else frame[column]
                         * (1.01 if column == "freq_load" else 0.97))
                frame.assign(**{column: other}).to_csv(data.input_dir() / "other.csv",
                                                       index=False)
                if not moved(data, name, "other.csv"):
                    still.add(f"{file} {column}")
    assert still == MOVES_NOTHING_IN_FORCE


@pytest.mark.parametrize("check, cell, formula", [
    ("check_net_cf", "premiums",
     "lambda t: prem_gross_pp(t) * (pols_prem(t) + 1e-6 * (pols_if(t) - pols_prem(t)))"),
    ("check_prem_split", "surplus_credit",
     "lambda t: surplus_credit_pp(t) * pols_prem(t) * (1.0 - 1e-6)"),
    ("check_states", "pols_reactivation",
     "lambda t: pols_runoff_slot(t, runoff_months) * (1.0 - mort_rate_mth(t)) "
     "+ 1e-6 * pols_recovery(t)"),
    ("check_pols_roll_fwd", "pols_maturity",
     "lambda t: pols_maturity_actv(t) + pols_maturity_dis(t) "
     "+ (1.0 - 1e-6) * pols_maturity_runoff(t)"),
    ("check_dis_roll_fwd", "pols_dis",
     "lambda t: (1.0 - 1e-6 * (age(t) >= benefit_end_age())) "
     "* sum(pols_dis_year(t, cy, ALL) for cy in range(1, 12))"),
    ("check_runoff_roll_fwd", "pols_reactivation",
     "lambda t: (1.0 - 1e-6) * pols_runoff_slot(t, runoff_months) "
     "* (1.0 - mort_rate_mth(t)) + 1e-6 * pols_recovery(t)"),
    ("check_cover_end", "claims",
     "lambda t, kind: 1e-8 * dis_val_paid(t) if kind in (BU_RENTE, ALL) else 0.0"),
])
def test_each_check_sees_its_fault_at_a_million_contracts(tmp_path, check, cell, formula):
    """The checks' tolerances grow with ``policy_count`` as the flows and the counts they
    are held to do, and no faster: on a million contracts each is true of the model, and
    false of a millionth part of the error it is there for.

    The errors are the premium weighted by everyone in force; a credit that is not the rest
    of the *Zahlbeitrag*; a recovery that is active at once and still run off; survivors of
    the run-off forgotten at the end of cover; claims deleted where their benefits end; a
    recovery that skips its run-off; and, a hundredth of a millionth of it, a *BU-Rente*
    paid past the *Leistungsendalter*.
    """
    table, edits = _short(policy_count=1e6, benefit_end_age=59)
    with reading(CASES.inputs(tmp_path, table, edits), "checks") as model:
        assert point(model, 1).cells[check]() is True
        model.Projection.cells[cell].formula = formula
        assert point(model, 1).cells[check]() is False


def _in_force(rows, claims=(), runoff=()):
    """The table of the points ``rows``, each ``(base label, {column: value})``, labelled
    from 1, and the edits that make the companions hold ``claims`` and ``runoff`` alone:
    ``(label, z or k, share, BU-Rente)`` each."""
    table = pd.concat([CASES.committed().loc[[base]].assign(**values)
                       for base, values in rows])
    table = table.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    held = {CLAIMS: pd.DataFrame(claims, columns=["point_id", "z", "pols_dis_init",
                                                  "rente_pay_pp_init"]),
            RUNOFF: pd.DataFrame(runoff, columns=["point_id", "k", "pols_runoff_init",
                                                  "rente_pay_pp_init"])}
    return table, {file: (lambda _, frame=frame: frame) for file, frame in held.items()}


def test_a_mixed_group_is_the_sum_of_its_parts(tmp_path):
    """A group in force opens with a share of its policies in each state, and pays what the
    parts would, each a point of its own.

    Nine tenths active; a claim five months old on 1,700 a month; one of 140 months, held
    with the younger claims of the ultimate year, on 2,000; and a claim that ended two
    months ago, still paid 1,650.  Every column of the cash flows and of the transitions is
    the shares' sum.
    """
    base = {"duration_mth": 200, "policy_count": 1.0}
    shares = {2: 0.90, 3: 0.06, 4: 0.03, 5: 0.01}
    table, edits = _in_force(
        [(14, base | {"pols_actv_init": active}) for active in (0.90, 1.0, 0.0, 0.0, 0.0)],
        claims=[(1, 5, 0.06, 1700.0), (1, 140, 0.03, 2000.0), (3, 5, 1.0, 1700.0),
                (4, 140, 1.0, 2000.0)],
        runoff=[(1, 2, 0.01, 1650.0), (5, 2, 1.0, 1650.0)])
    with reading(CASES.inputs(tmp_path, table, edits), "mixed") as model:
        assert model.Data.pols_dis_init()[3, 128] == 1.0       # 140, folded into the year
        paid = [point(model, label).claims(0, model.Projection.BU_RENTE)
                for label in range(1, 6)]
        assert paid == pytest.approx([178.5, 0.0, 1700.0, 2000.0, 1650.0], rel=1e-14)
        for report in ("result_cf", "result_states"):
            frames = {label: point(model, label).cells[report]() for label in range(1, 6)}
            per_policy = [c for c in frames[1].columns
                          if not c.startswith(("pols_", "premiums", "surplus", "claim",
                                               "expenses", "net_cf", "liability_cf"))]
            total = sum(share * frames[label] for label, share in shares.items())
            total[per_policy] = frames[2][per_policy]
            assert frame_mismatches(total, frames[1], rtol=1e-9, atol=1e-12) == []


def test_a_declared_ratio_is_billed_from_the_next_anniversary(tmp_path, sec_model):
    """A *Beitragsverrechnung* is declared for a policy year.  The one under way keeps the
    ratio it opened on, and today's bills the years after it.

    Point 20's contract, 18 months in force, pays 144.97 a month at 0.70, and 124.26 at the
    0.60 declared since, from month 6, its second anniversary.  On that anniversary, 24
    months in, it pays 124.26 at once; and paid quarterly, 22 months in, it has no bill left
    of the old year.  Neither is asked what that one was billed at.  A policy issued at the
    valuation date or after it opens no such year, nor is it in one before its issue.
    """
    for label in (1, 24):
        p = point(sec_model, label)
        assert not any(p.is_opening_year(t) for t in range(p.t_entry() + 13)), label
    today = {"beitragsverrechnung": 0.60, "pols_actv_init": 1.0}
    asked, not_asked = ({"beitragsverrechnung_init": ratio} for ratio in (0.70, None))
    quarterly = {"prem_mode": "quarterly", "freq_load_init": 1.03}
    table, edits = _in_force([(20, today | {"duration_mth": 18} | asked),
                              (20, today | {"duration_mth": 24} | not_asked),
                              (20, today | {"duration_mth": 22} | not_asked | quarterly)])
    with reading(CASES.inputs(tmp_path, table, edits), "declared") as model:
        for label, bills in ((1, [144.97] * 6 + [124.26] * 6), (2, [124.26] * 12),
                             (3, [0.0, 0.0, 365.67] * 4)):
            p = point(model, label)
            assert [p.is_opening_year(t) for t in range(12)] == [
                t < -p.duration_mth_init() % 12 for t in range(12)]
            assert [p.prem_zahl_pp(t) for t in range(12)] == pytest.approx(bills, abs=5e-3)
            assert [p.premiums(t) - p.surplus_credit(t) for t in range(12)] == (
                pytest.approx([bill * p.pols_prem(t) for t, bill in enumerate(bills)],
                              abs=5e-3))
        assert point(model, 1).check_prem_split() is True


def _nothing_ends():
    """The input files without a claim, a death, a recovery or a lapse to come: what is
    left of a claim is its contract."""
    return {"inception_table.csv": lambda t: t.assign(inc_rate=0.0),
            "claim_duration_table.csv": lambda t: t.assign(recov_rate=0.0),
            "mortality_table.csv": lambda t: t.assign(mort_rate_actv=0.0,
                                                      mort_rate_dis=0.0),
            "lapse_table.csv": lambda t: t.assign(lapse_rate=0.0)}


def test_an_open_claim_is_paid_as_its_contract_says(tmp_path):
    """With nothing to end it, a claim open at the valuation date is a closed form.

    Model point 7's is in its ninth month, on 1,800 a month.  It rises by 2 % in month 4,
    on the first anniversary of its onset, and every twelfth month after, whatever the
    policy's own anniversary, and pays to the end of the *Leistungsdauer*: at an
    *Endalter* of 60 for benefits, to month 99, while the claim is held to the end of cover.

    Under a *Karenzzeit* it is given as what it is on, not as what it will first be paid,
    and pays premium until then.  Under one of 24 months that is in month 16, its
    twenty-fifth; under one of 12 in month 4, its thirteenth, and 1,836 a month, for the
    anniversary inside the *Karenzzeit* has raised it.
    """
    table, edits = _in_force(
        [(7, {}), (7, {"benefit_end_age": 60}), (7, {"karenz_months": 24}),
         (7, {"karenz_months": 12})],
        claims=[(label, 9, 1.0, 1800.0) for label in (1, 2, 3, 4)])
    with reading(CASES.inputs(tmp_path, table, edits | _nothing_ends()), "claim") as model:
        paid = [point(model, 4).claims(t, model.Projection.BU_RENTE) for t in range(5)]
        assert paid == [0.0] * 4 + [pytest.approx(1836.0, rel=1e-14)]
        for label, first, end in ((1, 0, 184), (2, 0, 100), (3, 16, 184), (4, 4, 184)):
            p = point(model, label)
            df = p.result_cf()
            assert len(df) == 184 and (df["pols_dis"] == 1.0).all()
            for t in range(184):
                want = 1800.0 * 1.02 ** ((8 + t) // 12) if first <= t < end else 0.0
                assert df.at[t, "claims_bu_rente"] == pytest.approx(want, rel=1e-13), t
                assert df.at[t, "pols_prem"] == (1.0 if t < first else 0.0), (label, t)


def test_a_run_off_is_paid_to_its_end_and_then_pays_premium_again(tmp_path):
    """A claim that ended two months before the valuation date has two of its three months
    left: it is paid in months 0 and 1, the *Wiedereingliederungshilfe* of six *Renten*
    falls due as the run-off completes, and from month 2 the policy is active and pays
    its premium.  Nothing raises the amount."""
    table, edits = _in_force([(7, {})], runoff=[(1, 2, 1.0, 1836.0)])
    with reading(CASES.inputs(tmp_path, table, edits | _nothing_ends()), "runoff") as model:
        p = point(model, 1)
        df = p.result_cf()
        assert df["pols_runoff"].tolist() == [1.0, 1.0] + [0.0] * 182
        assert df["pols_actv"].tolist() == [0.0, 0.0] + [1.0] * 182
        assert df["claims_bu_rente"].tolist() == [1836.0, 1836.0] + [0.0] * 182
        assert df["claims_reintegration"].tolist() == [0.0, 6 * 1836.0] + [0.0] * 182
        assert df["premiums"].iloc[:2].tolist() == [0.0, 0.0]
        assert df["premiums"].iloc[2] == pytest.approx(2690.9313813791414 * 1.05 / 12)


@pytest.mark.parametrize("mth, z, raises", [(126, 113, 1), (120, 109, 0)],
                         ids=["between-anniversaries", "on-an-anniversary"])
def test_a_contract_changed_since_issue_is_given_by_what_it_is_in_month_0(
        tmp_path, mth, z, raises):
    """The past of a contract need not be the one its columns would give it.

    Point 14's has the right to increases of 3 per cent, and by month 0 has had ten of 5: it
    insures 1,200 raised ten times by 5, for a premium raised with it, and both are given
    divided by the ten increases of 3 that ``dyn_factor`` counts.  One contract in ten has a
    claim that began after ``raises`` of the ten, and that surplus has raised once by 4 per
    cent besides.  From month 0 on, with nothing to end anything, all of it is a closed
    form.

    120 months are also those of a policy whose tenth anniversary is still a week or two
    ahead, and 109 those of a claim whose ninth is.  Month 0 opens on both, so the tenth
    increase and the ninth raise are in the amounts given, though neither had come on the
    valuation date.
    """
    rente, prem = 1200.0 * 1.05 ** 10, 1300.0 * 1.05 ** 10
    claim = 1200.0 * 1.05 ** raises * 1.02 ** 9 * 1.04
    table, edits = _in_force(
        [(14, {"duration_mth": mth, "pols_actv_init": 0.9, "policy_count": 10.0,
               "gross_prem_ann": prem / 1.03 ** 10, "bu_rente_mth": rente / 1.03 ** 10})],
        claims=[(1, z, 0.1, claim)])
    folder = CASES.inputs(tmp_path, table, edits | _nothing_ends())
    with reading(folder, "changed") as model:
        p = point(model, 1)
        assert p.proj_len() == 504 - mth
        assert p.bu_rente_pp(0) == pytest.approx(rente, rel=1e-14)
        df = p.result_cf()
        for t in range(504 - mth):
            years, month = divmod(mth + t, 12)
            due = 0.0 if month else 9.0 * prem * 1.03 ** (years - 10)
            assert df.at[t, "premiums"] == pytest.approx(due, rel=1e-13), t
            assert df.at[t, "claims_bu_rente"] == pytest.approx(
                claim * 1.02 ** ((z - 1 + t) // 12 - 9), rel=1e-13), t


def test_what_nothing_asks_for_is_handed_on_as_it_is_given(tmp_path):
    """The premium of a contract with no instalment left and the amounts of claims past the
    *Leistungsendalter* reach the projection as the files hold them, however wrong, so that
    whatever came to read them would show it; a blank, and what is no finite number, is
    0.  And a level premium's *Beitragsdynamik* is 0, and the uplift of a clause not elected
    1, whatever stands there."""
    given = {"gross_prem_ann": -5.0, "freq_load_init": 105.0, "risk_factor": 0.0,
             "beitragsverrechnung_init": 60.0, "beitragsverrechnung": 70.0}
    source = [7, 14, 14, 18]
    table = CASES.committed().loc[source].set_axis(pd.RangeIndex(1, 5, name="point_id"))
    table = put(4, wiedereingliederung_months=0)(put(2, duration_mth=493, **given)(
        put(3, duration_mth=493, **dict.fromkeys(given))(table)))
    table = put(1, beitragsdyn_rate=5.0, au_uplift=None)(table)
    def odd(frame):
        rente = frame["rente_pay_pp_init"].astype(object)
        for i, value in enumerate((-7.0, None, math.inf), start=len(frame) - 3):
            rente.iloc[i] = value
        return frame.assign(rente_pay_pp_init=rente)
    cuts = CASES.companions(table, source=source)
    folder = CASES.inputs(tmp_path, table, {
        file: (lambda frame, cut=cut: odd(cut(frame))) for file, cut in cuts.items()})
    with reading(folder, "given") as model:
        data = model.Data
        for column, value in given.items():
            assert data.cells[column]()[1:3].tolist() == [value, 0.0], column
        assert (data.beitragsdyn_rate()[0], data.au_uplift()[0]) == (0.0, 1.0)
        assert data.inforce_claims()["rente_pay_pp_init"].tolist()[-3:] == [-7.0, 0.0, 0.0]
        assert data.inforce_runoff()["rente_pay_pp_init"].tolist()[-3:] == [-7.0, 0.0, 0.0]
        assert raised(point(model, 4).result_cf) is None


def test_a_rente_no_payment_reads_is_not_asked_for(tmp_path):
    """Past the *Leistungsendalter* a claim is held and paid nothing.  On a contract without
    a *Wiedereingliederungshilfe* nothing reads what it was paid, so the amounts of point
    18's companions may be blank; on one with it, a run-off still ends in a payment, and
    they may not."""
    def blank(cut):
        return lambda frame: cut(frame).assign(rente_pay_pp_init=None)
    for case, months in (("without", 0), ("with", 6)):
        table = CASES.committed().loc[[18]].assign(wiedereingliederung_months=months)
        edits = {file: blank(cut) for file, cut in CASES.companions(table).items()}
        given = CASES.inputs(tmp_path / f"{case}-given", table)
        blanked = CASES.inputs(tmp_path / f"{case}-blank", table, edits)
        with reading(given, case) as was, reading(blanked, case) as now:
            text = raised(point(now, 18).result_cf)
            if months:
                assert text == f"ValueError: {RUNOFF}: {OF_ITS_RUNOFF} on line [2, 3, 4]", (
                    text)
            else:
                assert text is None
                assert point(now, 18).result_cf().equals(point(was, 18).result_cf())


@pytest.mark.parametrize("file, base, mth, key, least, most", [
    (CLAIMS, 7, 200, 9, 1800.0, 1800.0),
    (CLAIMS, 7, 200, 12, 1800.0, 1800.0),
    (CLAIMS, 7, 200, 13, 1800.0 * 1.02, 1800.0 * 1.02),
    (CLAIMS, 14, 126, 6, 1200.0 * 1.03 ** 10, 1200.0 * 1.03 ** 10),
    (CLAIMS, 14, 126, 7, 1200.0 * 1.03 ** 9, 1200.0 * 1.03 ** 9),
    (CLAIMS, 14, 126, 126, 1200.0 * 1.02 ** 10, 1200.0 * 1.02 ** 10),
    (RUNOFF, 15, 100, 3, 2000.0, 2000.0 * 1.02 ** 8),
    (RUNOFF, 14, 126, 5, 1200.0 * 1.02 ** 10, 1200.0 * 1.03 ** 10),
    (RUNOFF, 14, 126, 6, 1200.0 * 1.02 ** 9, 1200.0 * 1.03 ** 9)],
    ids=lambda value: value.split("_")[1] if isinstance(value, str) else f"{value:.6g}")
def test_a_rente_is_held_to_what_its_contract_gives(tmp_path, file, base, mth, key, least,
                                                    most):
    """What a claim is on passes from a sixth of to six times what the point's own terms
    make of it, and is refused past either.

    They are the *BU-Rente* insured when it began, which on point 14 has ten increases of 3
    per cent behind it by month 120, raised by 2 at each anniversary of the onset.  A
    run-off's row does not say when its claim began.  It is held to what they make of one
    that began at issue and of one that began just before it ended: to a sixth of the
    smaller, and to six times the larger.
    """
    rows = [(label, key, 1.0, rente) for label, rente in enumerate(
        (least * (1 - 1e-9) / 6, least * (1 + 1e-9) / 6, 6 * most * (1 - 1e-9),
         6 * most * (1 + 1e-9)), start=1)]
    table, edits = _in_force(
        [(base, {"duration_mth": mth, "pols_actv_init": 0.0})] * 4,
        **{"claims" if file == CLAIMS else "runoff": rows})
    with reading(CASES.inputs(tmp_path, table, edits), "held") as model:
        read, says = ((model.Data.inforce_claims, OF_ITS_CLAIM) if file == CLAIMS
                      else (model.Data.inforce_runoff, OF_ITS_RUNOFF))
        assert raised(read) == f"ValueError: {file}: {says} on line [2, 5]"


def test_a_true_claim_is_not_refused_for_what_its_row_would_make_of_it(tmp_path):
    """A claim's *BU-Rente* need not be what its row's terms give, and is paid as given.

    A contract may count the anniversaries of its *Leistungsdynamik* from the first payment:
    after a *Karenzzeit* of six months a claim in its fourteenth month, on 2,000, is one
    raise behind its onset's.  A row may stand for contracts of several sizes: two of 1,000
    and 2,000, and the claim, once raised, on the smaller; or many of 1,000 on average, and
    the claim on one of 3,200.
    """
    table, edits = _in_force(
        [(15, {"policy_count": count, "pols_actv_init": 1.0 - 1.0 / count,
               "bu_rente_mth": insured})
         for count, insured in ((1.0, 2000.0), (2.0, 1500.0), (10.0, 1000.0))],
        claims=[(1, 14, 1.0, 2000.0), (2, 14, 0.5, 1020.0), (3, 14, 0.1, 3200.0)])
    with reading(CASES.inputs(tmp_path, table, edits), "true") as model:
        paid = [point(model, label).claims(0, model.Projection.BU_RENTE)
                for label in (1, 2, 3)]
        assert paid == pytest.approx([2000.0, 1020.0, 3200.0], rel=1e-14)


def test_a_run_off_is_no_longer_than_runoff_months(tmp_path):
    """``proj_len()`` refuses policies in a month of the run-off the contract does not have,
    and a Reference that is no count of months; new business, which brings none, runs on
    any it takes."""
    says = "ValueError: point_id {}: {} has policies in month {} of a run-off of " \
           "runoff_months, {}"
    with reading(CASES.inputs(tmp_path, edits={RUNOFF: _cell("k", 4, 4)}), "four") as model:
        assert raised(point(model, 14).proj_len) == says.format(14, RUNOFF, 4, 3)
        assert raised(point(model, 15).proj_len) is None
    with reading(model_path(SEC), "two", {"runoff_months": 2}) as model:
        for label in (14, 22):
            assert raised(point(model, label).proj_len) == says.format(label, RUNOFF, 3, 2)
        assert raised(point(model, 8).result_cf) is None
    for value in (0, 12, 2.5, float("nan"), float("inf")):
        with reading(model_path(SEC), "slots", {"runoff_months": value}) as model:
            assert raised(point(model, 8).proj_len) == (
                "ValueError: runoff_months must be a whole number of months from 1 to 11, "
                f"not {float(value)}")


# ---------------------------------------------------------------------------
# The tariff no premium can be struck on, and the caps


@pytest.mark.parametrize("refs, taken", [
    ({"admin_prem_rate": 1.0}, "acq_rate 0.025 and admin_prem_rate 1.0"),
    ({"acq_rate": 0.9}, "acq_rate 0.9 and admin_prem_rate 0.09"),
], ids=("administration", "acquisition"))
def test_a_tariff_no_premium_can_be_struck_on_is_refused_on_new_business(refs, taken):
    """Loadings that take the whole *Bruttobeitrag* are refused naming the point, where
    ``BU_DE_S`` struck a premium below 0; a policy in force, whose premium was struck long
    ago, and a point that overrides the tariff's still run."""
    with reading(model_path(SEC), "tariff", refs) as model:
        for label in (8, 24):
            assert raised(point(model, label).result_cf) == (
                f"ValueError: point_id {label}: no Bruttobeitrag can be struck, {taken} "
                "taking all of it")
        for label in (7, 13, 17):
            assert raised(point(model, label).result_cf) is None
    with reading(model_path("BU_DE_S"), "tariff", refs) as model:
        assert projection(model, 8).prem_gross_level_pp() < 0.0


# Rates that reach certainty in the last ages of an Endalter of 60, on both bases: annual
# rates of 1 in the tables, which the loadings and the select factors carry past it.
CERTAIN_REFS = {"recov_load_first": 1.2, "mort_actv_load_first": 1.3}


def _certain():
    """The input files :data:`CERTAIN_REFS` belongs with."""
    return {
        "inception_table.csv": lambda t: t.assign(
            inc_rate=t["inc_rate"].where(t["age"] < 58, 1.0)),
        "mortality_table.csv": lambda t: t.assign(
            mort_rate_dis=t["mort_rate_dis"].where(t["age"] < 58, 1.0),
            mort_rate_actv=t["mort_rate_actv"].where(t["age"] != 59, 1.0)),
        "claim_duration_table.csv": lambda t: t.assign(
            recov_rate=t["recov_rate"].where(t["dur_year"] != 1, 0.9))}


def test_each_rate_is_capped_at_certainty(tmp_path):
    """The rates a loading composes are capped at 1.  Past it the monthly root is a complex
    number, which ``BU_DE_S`` would return; and at it a month takes everyone.

    Point 8 is 50 at issue and insured to 60, in a class with a loading above 1.  From 58
    on every active life claims within the month and every claim ends in a death, and at 59
    every active life dies.
    """
    folder = CASES.inputs(tmp_path, edits=_certain())
    with reading(folder, "certain", CERTAIN_REFS) as model:
        p = point(model, 8)
        assert p.occ_factor() * 0.8 > 1.0
        assert [p.inc_rate(t) for t in (95, 96)][1] == 1.0 > p.inc_rate(95)
        assert p.inc_rate_mth(96) == p.inc_rate_first(96) == p.inc_rate_first_mth(96) == 1.0
        assert p.mort_rate_dis_mth_year(58, 1) == 1.0 > p.mort_rate_dis_mth_year(57, 1)
        assert p.mort_rate_dis_first_mth_year(58, 1) == 1.0
        assert p.recov_rate_first_mth_year(1) == 1.0 > p.recov_rate_mth_year(1)
        assert p.mort_rate_first_mth(108) == 1.0 == p.mort_rate_mth(108)
        assert p.pols_actv(97) == pytest.approx(p.pols_reactivation(96), rel=1e-12)
        assert p.pols_dis(98) == pytest.approx(p.pols_inception(97), rel=1e-12)
        assert p.pols_if(110) == pytest.approx(0.0, abs=1e-15)
        assert all(value is True for name, value in sweep(p).items()
                   if name.startswith("check_"))


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_an_int_reference_given_a_fraction_is_cut_compiled(sec_build, tmp_path):
    """``runoff_months`` or ``future_horizon_mth`` 2.5 is refused in modelx.  A compiled int
    Reference is a C integer, and holds 2 from the moment it is set: a run-off of two
    months, whose third point 14 has policies in, and a horizon points 23 and 24, issued
    three and seven months on, are past."""
    build, calls = sec_build(SEC), {13: [("proj_len", ())]}
    folder = CASES.compiled_inputs(build, tmp_path / "whole", CASES.committed())
    for ref, says in (
            ("runoff_months", f"point_id 14: {RUNOFF} has policies in month 3 of a run-off "
                              "of runoff_months, 2"),
            ("Data.future_horizon_mth", f"{FILE}: duration_mth must be a whole number of "
                                        "months, -2 or more; it is not at point_id [23, "
                                        "24]")):
        got = run_compiled(folder.parent, build.package.name,
                           {"refs": {ref: 2.5}, "calls": calls})
        assert got["exit"] == 0, got["stderr"]
        assert got["values"][13] == [("raised", f"ValueError: {says}")], ref


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on the rows of the splice, bit for bit: the full grid's too under
    ``DELIB_SEC_FULL=1``, and not its first thirteen, the committed table's, which
    ``test_compiled_conventions_de.py`` compares.  Eight points at a time, which modelx
    holds in 2 GB."""
    build, lines, table = sec_build(SEC), [], spliced.table.iloc[13:]
    if not SEC_FULL:
        table = table.drop([spliced.label("derived" if month > 0 else "future", p, month)
                            for p, month in CASES.full])
    for first in range(0, len(table), 8):
        rows = table.iloc[first:first + 8]
        folder = compiled_case(build, tmp_path / str(first), model_points=rows, edits={
            file: frame[frame["point_id"].isin(rows.index)]
            for file, frame in spliced.edits.items()})
        lines += compiled_mismatches(build, folder, also=_bu_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end, with the longest *Karenzzeit* and the longest run-off."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = CASES.compiled_inputs(build, tmp_path / "extremes", rows, edits)
    lines = compiled_mismatches(build, folder, refs={"runoff_months": 11},
                                also=_bu_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound, on new business and on points in force, one of them inside
    its *Karenzzeit*: every active life claims from 58 on."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[8, 14, 15, 16]]
    folder = CASES.compiled_inputs(build, tmp_path / "caps", table, _certain())
    with reading(folder, "caps", CERTAIN_REFS) as model:
        rates = [max(p.inc_rate(t) for t in range(p.proj_len()))
                 for p in (projection(model, key) for key in point_keys(model))]
        assert rates == [1.0] * 4, rates
    lines = compiled_mismatches(build, folder, refs=CERTAIN_REFS, also=_bu_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: BU_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (286.9772325670535, 1.0, (
                1.0, 0.7699818339449206, 0.632631393896611, 0.5120845423362145,
                0.3945429070179419)),
            "pols_actv": (279.4455441655389, 1.0, (
                1.0, 0.7644395854726729, 0.6204329526302643, 0.48594980376387853,
                0.3433443204813038)),
            "pols_dis": (7.397639678014497, 0.050262634803029865, (
                0.0, 0.0054225090884363805, 0.012008599062618256, 0.025689519889607052,
                0.050262634803029865)),
            "pols_runoff": (0.13404872350028896, 0.0009359517336085181, (
                0.0, 0.00011973938381202921, 0.00018984220372858166, 0.00044521868272964793,
                0.0009359517336085181)),
            "pols_prem": (279.4455441655389, 1.0, (
                1.0, 0.7644395854726729, 0.6204329526302643, 0.48594980376387853,
                0.3433443204813038)),
            "premiums": (24771.059590588142, 88.64360197460933, (
                88.64360197460933, 67.76267834827496, 54.99741170488879, 43.07634098448476,
                30.4352772849874)),
            "surplus_credit": (7431.317877176443, 26.5930805923828, (
                26.5930805923828, 20.32880350448249, 16.49922351146664, 12.922902295345429,
                9.13058318549622)),
            "claims_bu_rente": (13151.35455152123, 90.70916852463999, (
                0.0, 8.91037851106839, 21.017542865552933, 46.20712944356707,
                90.70916852463999)),
            "claims_reintegration": (409.60953359147584, 2.865105538038674, (
                0.0, 0.3651379347110012, 0.5803524886695608, 1.362391425796696,
                2.865105538038674)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3596.9507185922403, 946.5674307664419, (
                946.5674307664419, 7.253613802262127, 5.8987141442849085, 4.64499750210795,
                3.3309893161757786)),
            "claim_expenses": (182.61480551175984, 1.2494510591842416, (
                0.05848932041446613, 0.14219439822493543, 0.27219267375923417,
                0.6104144055769589, 1.2494510591842416)),
            "liability_cf": (0.7878958050087022, 884.5753987046298, (
                884.5753987046298, -30.762550197526018, -10.729386021155515,
                22.67149408790934, 76.8500203385475)),
            "net_cf": (-0.7878958050087022, 884.5753987046298, (
                -884.5753987046298, 30.762550197526018, 10.729386021155515,
                -22.67149408790934, -76.8500203385475)),
        },
        "result_states": {
            "pols_inception": (0.11529318086697804, 0.0008287964061313327, (
                7.311165051808266e-05, 9.460927069744315e-05, 0.00015726422320384015,
                0.00037099692838614813, 0.0007938350259307262)),
            "pols_recovery": (0.04532883405975233, 0.0003152173188605653, (
                0.0, 4.022521937899306e-05, 6.431803150678517e-05, 0.0001505941397711281,
                0.0003152173188605653)),
            "pols_reactivation": (0.04433526723006525, 0.0003099418633367786, (
                0.0, 3.977237013439073e-05, 6.273487008567061e-05, 0.00014720649825863253,
                0.0003099418633367786)),
            "pols_death": (0.06986488699617847, 0.0005238892896885129, (
                2.9171346532574915e-05, 5.2934928552445815e-05, 0.00010403131198946361,
                0.00022104363806107569, 0.0005238892896885129)),
            "pols_lapse": (0.5366932055312721, 0.0033959541314728505, (
                0.0033959541314728505, 0.0012858114420134094, 0.001043500623650896,
                0.0008171599381762408, 0.0005771102557024713)),
            "inc_rate": (2.9155241664000004, 0.0274611024, (
                0.0008800000000000001, 0.0014867416, 0.003043028, 0.009141384800000001,
                0.0274611024)),
            "recov_rate": (8.844000000000001, 0.25, (
                0.25, 0.008, 0.006, 0.006, 0.006)),
            "mort_rate": (1.2259192319999999, 0.009182826, (
                0.00035, 0.000792128, 0.00179276, 0.004057413, 0.009182826)),
            "lapse_rate": (9.719999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (666000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (39357.75927672653, 88.64360197460933, (
                88.64360197460933, 88.64360197460933, 88.64360197460933, 88.64360197460933,
                88.64360197460933)),
            "prem_zahl_pp": (27550.431493708573, 62.05052138222652, (
                62.05052138222652, 62.05052138222652, 62.05052138222652, 62.05052138222652,
                62.05052138222652)),
        },
    },
    2: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (286.9772325670535, 1.0, (
                1.0, 0.7699818339449206, 0.632631393896611, 0.5120845423362145,
                0.3945429070179419)),
            "pols_actv": (279.4455441655389, 1.0, (
                1.0, 0.7644395854726729, 0.6204329526302643, 0.48594980376387853,
                0.3433443204813038)),
            "pols_dis": (7.397639678014497, 0.050262634803029865, (
                0.0, 0.0054225090884363805, 0.012008599062618256, 0.025689519889607052,
                0.050262634803029865)),
            "pols_runoff": (0.13404872350028896, 0.0009359517336085181, (
                0.0, 0.00011973938381202921, 0.00018984220372858166, 0.00044521868272964793,
                0.0009359517336085181)),
            "pols_prem": (279.4455441655389, 1.0, (
                1.0, 0.7644395854726729, 0.6204329526302643, 0.48594980376387853,
                0.3433443204813038)),
            "premiums": (24771.059590588142, 88.64360197460933, (
                88.64360197460933, 67.76267834827496, 54.99741170488879, 43.07634098448476,
                30.4352772849874)),
            "surplus_credit": (7431.317877176443, 26.5930805923828, (
                26.5930805923828, 20.32880350448249, 16.49922351146664, 12.922902295345429,
                9.13058318549622)),
            "claims_bu_rente": (13151.35455152123, 90.70916852463999, (
                0.0, 8.91037851106839, 21.017542865552933, 46.20712944356707,
                90.70916852463999)),
            "claims_reintegration": (409.60953359147584, 2.865105538038674, (
                0.0, 0.3651379347110012, 0.5803524886695608, 1.362391425796696,
                2.865105538038674)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3596.9507185922403, 946.5674307664419, (
                946.5674307664419, 7.253613802262127, 5.8987141442849085, 4.64499750210795,
                3.3309893161757786)),
            "claim_expenses": (182.61480551175984, 1.2494510591842416, (
                0.05848932041446613, 0.14219439822493543, 0.27219267375923417,
                0.6104144055769589, 1.2494510591842416)),
            "liability_cf": (0.7878958050087022, 884.5753987046298, (
                884.5753987046298, -30.762550197526018, -10.729386021155515,
                22.67149408790934, 76.8500203385475)),
            "net_cf": (-0.7878958050087022, 884.5753987046298, (
                -884.5753987046298, 30.762550197526018, 10.729386021155515,
                -22.67149408790934, -76.8500203385475)),
        },
        "result_states": {
            "pols_inception": (0.11529318086697804, 0.0008287964061313327, (
                7.311165051808266e-05, 9.460927069744315e-05, 0.00015726422320384015,
                0.00037099692838614813, 0.0007938350259307262)),
            "pols_recovery": (0.04532883405975233, 0.0003152173188605653, (
                0.0, 4.022521937899306e-05, 6.431803150678517e-05, 0.0001505941397711281,
                0.0003152173188605653)),
            "pols_reactivation": (0.04433526723006525, 0.0003099418633367786, (
                0.0, 3.977237013439073e-05, 6.273487008567061e-05, 0.00014720649825863253,
                0.0003099418633367786)),
            "pols_death": (0.06986488699617847, 0.0005238892896885129, (
                2.9171346532574915e-05, 5.2934928552445815e-05, 0.00010403131198946361,
                0.00022104363806107569, 0.0005238892896885129)),
            "pols_lapse": (0.5366932055312721, 0.0033959541314728505, (
                0.0033959541314728505, 0.0012858114420134094, 0.001043500623650896,
                0.0008171599381762408, 0.0005771102557024713)),
            "inc_rate": (2.9155241664000004, 0.0274611024, (
                0.0008800000000000001, 0.0014867416, 0.003043028, 0.009141384800000001,
                0.0274611024)),
            "recov_rate": (8.844000000000001, 0.25, (
                0.25, 0.008, 0.006, 0.006, 0.006)),
            "mort_rate": (1.2259192319999999, 0.009182826, (
                0.00035, 0.000792128, 0.00179276, 0.004057413, 0.009182826)),
            "lapse_rate": (9.719999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (666000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (39357.75927672653, 88.64360197460933, (
                88.64360197460933, 88.64360197460933, 88.64360197460933, 88.64360197460933,
                88.64360197460933)),
            "prem_zahl_pp": (27550.431493708573, 62.05052138222652, (
                62.05052138222652, 62.05052138222652, 62.05052138222652, 62.05052138222652,
                62.05052138222652)),
        },
    },
    3: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (287.6415896994962, 1.0, (
                1.0, 0.7709394454560874, 0.6353482884177829, 0.5156234583671389,
                0.3884694481192153)),
            "pols_actv": (266.3352544491938, 1.0, (
                1.0, 0.7544170363602752, 0.5993552915120334, 0.44071858806529424,
                0.2546965037312835)),
            "pols_dis": (20.939905373270953, 0.1315279885001627, (
                0.0, 0.01616654753824288, 0.03543844491112902, 0.07366417487836233,
                0.1315279885001627)),
            "pols_runoff": (0.3664298770311214, 0.00224495588776814, (
                0.0, 0.000355861557568614, 0.0005545519946197521, 0.0012406954234815875,
                0.00224495588776814)),
            "pols_prem": (266.3352544491938, 1.0, (
                1.0, 0.7544170363602752, 0.5993552915120334, 0.44071858806529424,
                0.2546965037312835)),
            "premiums": (69224.68051896541, 259.91557393379446, (
                259.91557393379446, 196.08473699101322, 155.78177458360685,
                114.54962476028248, 66.19958794624738)),
            "surplus_credit": (20767.404155689623, 77.97467218013836, (
                77.97467218013836, 58.82542109730398, 46.73453237508206, 34.36488742808476,
                19.859876383874216)),
            "claims_bu_rente": (37377.2019250337, 240.25269328078403, (
                0.0, 26.56855262270128, 62.078585905325696, 132.96296759857495,
                240.25269328078403)),
            "claims_reintegration": (1121.984106589019, 6.90967249441006, (
                0.0, 1.0853814549654421, 1.6961922481301284, 3.80312508366586,
                6.90967249441006)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (9409.3625556991, 2772.571326097011, (
                2772.571326097011, 18.804035497375317, 14.97338214515129,
                11.082901415976131, 6.5406670873410855)),
            "claim_expenses": (502.6640192486011, 3.1020998590945963, (
                0.1756097671538954, 0.42266050036136804, 0.7975513156029082,
                1.7132743166115239, 3.056339641026697)),
            "liability_cf": (-46.06375670535999, 2590.806034110509, (
                2590.806034110509, -90.37868581830584, -29.50153059431475,
                69.37753108263072, 210.4196609411887)),
            "net_cf": (46.06375670535999, 2590.806034110509, (
                -2590.806034110509, 90.37868581830584, 29.50153059431475,
                -69.37753108263072, -210.4196609411887)),
        },
        "result_states": {
            "pols_inception": (0.3087349953062202, 0.0019557376371321486, (
                0.00021951220894236923, 0.0002804894890145376, 0.00045704419091740367,
                0.001018019841236746, 0.001813830385464409)),
            "pols_recovery": (0.1236921985092794, 0.000752687765228008, (
                0.0, 0.00011951967578500156, 0.00018779399124935594, 0.00041906186005099936,
                0.000752687765228008)),
            "pols_reactivation": (0.12130173419090577, 0.0007450951460826683, (
                0.0, 0.00011821588371071228, 0.0001832986214108356, 0.0004105169192158056,
                0.0007450951460826683)),
            "pols_death": (0.09834857640385926, 0.000857777035326233, (
                2.9171346532574915e-05, 5.712966085622702e-05, 0.00012276399635004716,
                0.0003097274904627792, 0.000857777035326233)),
            "pols_lapse": (0.5144678590968872, 0.0033959541314728505, (
                0.0033959541314728505, 0.0012689531989661267, 0.0010080502942821344,
                0.0007411003593110734, 0.00042810658463444837)),
            "inc_rate": (8.7465724992, 0.0823833072, (
                0.00264, 0.0044602248, 0.009129084, 0.0274241544, 0.0823833072)),
            "recov_rate": (8.844000000000001, 0.25, (
                0.25, 0.008, 0.006, 0.006, 0.006)),
            "mort_rate": (1.2259192319999999, 0.009182826, (
                0.00035, 0.000792128, 0.00179276, 0.004057413, 0.009182826)),
            "lapse_rate": (9.719999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (666000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (115402.51482660472, 259.91557393379446, (
                259.91557393379446, 259.91557393379446, 259.91557393379446,
                259.91557393379446, 259.91557393379446)),
            "prem_zahl_pp": (80781.7603786233, 181.9409017536561, (
                181.9409017536561, 181.9409017536561, 181.9409017536561, 181.9409017536561,
                181.9409017536561)),
        },
    },
    4: {"rows": 504, "months": (0, 125, 251, 377, 503),
        "result_cf": {
            "pols_if": (312.69832001102793, 1.0, (
                1.0, 0.7517960210093716, 0.6038096429313732, 0.4778018431857465,
                0.35536105041184723)),
            "pols_actv": (302.30165368210714, 1.0, (
                1.0, 0.7451297576386092, 0.5890658316380296, 0.4464647730819223,
                0.2913629612750542)),
            "pols_dis": (10.223508897991726, 0.06286780304658907, (
                0.0, 0.006533445981074182, 0.014544023154778561, 0.03083944729174086,
                0.06286780304658907)),
            "pols_runoff": (0.17315743092924576, 0.0011302860902045655, (
                0.0, 0.00013281738968858156, 0.0001997881385653595, 0.0004976228120835955,
                0.0011302860902045655)),
            "pols_prem": (302.30165368210714, 1.0, (
                1.0, 0.7451297576386092, 0.5890658316380296, 0.4464647730819223,
                0.2913629612750542)),
            "premiums": (51825.40144076983, 1314.1650349636507, (
                1162.0706385123583, 0.0, 0.0, 0.0, 0.0)),
            "surplus_credit": (15547.620432230951, 394.24951048909526, (
                348.62119155370755, 0.0, 0.0, 0.0, 0.0)),
            "claims_bu_rente": (28702.78976555523, 238.26483813194622, (
                0.0, 10.18447464787943, 29.60310151198825, 85.10806525995213,
                238.26483813194622)),
            "claims_reintegration": (1000.9410161262743, 8.87542964220228, (
                0.0, 0.41251497557312783, 0.843244414822126, 2.85154780354469,
                8.87542964220228)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (7516.252316503543, 2489.0050642838287, (
                2489.0050642838287, 1.1276940315140573, 0.9057144643970598,
                0.7167027647786197, 0.5330415756177709)),
            "claim_expenses": (242.01901858232986, 1.5270370625668095, (
                0.06119106382642947, 0.1618148699917712, 0.292824570486467,
                0.7142318405686643, 1.526380119326436)),
            "liability_cf": (1184.2211082284994, 1675.6168083890045, (
                1675.6168083890045, 11.886498524958386, 31.644884961693904,
                89.39054766884409, 249.1996894690927)),
            "net_cf": (-1184.2211082284994, 1675.6168083890045, (
                -1675.6168083890045, -11.886498524958386, -31.644884961693904,
                -89.39054766884409, -249.1996894690927)),
        },
        "result_states": {
            "pols_inception": (0.14657377829409773, 0.0009961371821341455, (
                7.648882978303684e-05, 0.00010227463692827255, 0.0001448735437079249,
                0.0004227337491534635, 0.0009480038121061403)),
            "pols_recovery": (0.058499208729269996, 0.0003803118010388996, (
                0.0, 4.4594184447033046e-05, 6.696611272393259e-05, 0.00016856313541337845,
                0.0003803118010388996)),
            "pols_reactivation": (0.05729838132691617, 0.0003744713685191057, (
                0.0, 4.410449095565584e-05, 6.639454924198324e-05, 0.00016441556212835572,
                0.0003744713685191057)),
            "pols_death": (0.07051217540036976, 0.0005456541982512671, (
                1.8529388243648803e-05, 3.622412127652573e-05, 7.70617107497819e-05,
                0.0001987139232707326, 0.0005456541982512671)),
            "pols_lapse": (0.5751621657809859, 0.00339599027212934, (
                0.00339599027212934, 0.001253356907154407, 0.0009907798788602957,
                0.0007507850966708946, 0.0004897373949508273)),
            "inc_rate": (4.14400941696, 0.03844554336, (
                0.00092062208, 0.0016486937600000001, 0.00295255968, 0.01132560912,
                0.03844554336)),
            "recov_rate": (9.204000000000002, 0.25, (
                0.25, 0.006, 0.006, 0.006, 0.006)),
            "mort_rate": (1.24204602, 0.009182826, (
                0.00022233, 0.000550984, 0.001365463, 0.0037054, 0.009182826)),
            "lapse_rate": (10.920000000000002, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (1181134.0288952733, 4031.8787109108603, (
                1200.0, 1612.6996552129467, 2167.333481603298, 3000.0964143904225,
                4031.8787109108603)),
            "prem_gross_pp": (95316.74827270866, 3904.439889993806, (
                1162.0706385123583, 0.0, 0.0, 0.0, 0.0)),
            "prem_zahl_pp": (66721.72379089604, 2733.107922995664, (
                813.4494469586508, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (228.13278779052393, 1.0, (
                1.0, 0.8079614261058641, 0.6961789368438273, 0.5909366284005844,
                0.4789714166763611)),
            "pols_actv": (213.60434732754098, 1.0, (
                1.0, 0.7928973383965762, 0.659879485527931, 0.5198849189456966,
                0.36225084633991006)),
            "pols_dis": (14.234160963945627, 0.1145707463254953, (
                0.0, 0.014662119199026578, 0.03554607625969847, 0.0697004893972784,
                0.1145707463254953)),
            "pols_runoff": (0.29427949903717726, 0.0021498240109550353, (
                0.0, 0.0004019685102608177, 0.0007533750561971547, 0.0013512200576087066,
                0.0021498240109550353)),
            "pols_prem": (215.0107132578953, 1.0, (
                1.0, 0.7947748532114638, 0.6634936967437642, 0.5262207841656551,
                0.3722933676227537)),
            "premiums": (54520.8376932988, 758.4901270570408, (
                758.4901270570408, 0.0, 0.0, 0.0, 0.0)),
            "surplus_credit": (16356.251307989642, 227.54703811711227, (
                227.54703811711227, 0.0, 0.0, 0.0, 0.0)),
            "claims_bu_rente": (29669.55569541687, 248.1409772803365, (
                0.0, 27.852979491091496, 72.19906361351907, 147.35157943178953,
                248.1409772803365)),
            "claims_reintegration": (1192.425729989329, 8.764830236681831, (
                0.0, 1.6226344071068382, 3.0457061502786544, 5.489416181667779,
                8.764830236681831)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (7237.349664426378, 2058.039201778833, (
                2058.039201778833, 1.2119421391587961, 1.044268405265741,
                0.8864049426008765, 0.7184571250145417)),
            "claim_expenses": (363.83877049892897, 2.7288006454393785, (
                0.2202014167651552, 0.42291027895895894, 0.9119943197313518,
                1.7469554520194073, 2.7075515409408717)),
            "liability_cf": (298.5834750223421, 1527.3163142556696, (
                1527.3163142556696, 31.11046631631609, 77.20103248879482,
                155.47435600807762, 260.33181618297374)),
            "net_cf": (-298.5834750223421, 1527.3163142556696, (
                -1527.3163142556696, -31.11046631631609, -77.20103248879482,
                -155.47435600807762, -260.33181618297374)),
        },
        "result_states": {
            "pols_inception": (0.2579673451342341, 0.0018963821457041912, (
                0.000275251770956444, 0.00033083925528270224, 0.0006497142981632546,
                0.0012129566515003305, 0.0017842686903719901)),
            "pols_recovery": (0.09957577812923235, 0.0007222799195344853, (
                0.0, 0.00013579442044123744, 0.00025535518643184855, 0.00045742246817409007,
                0.0007222799195344853)),
            "pols_reactivation": (0.09729234117501256, 0.000712783252619558, (
                0.0, 0.00013303975549267436, 0.00024886418930427235, 0.00044727995346888666,
                0.000712783252619558)),
            "pols_death": (0.09689665610456347, 0.0008717166928805032, (
                7.231041811717187e-05, 0.00011248930665062141, 0.0002128077014462509,
                0.00044004922121139786, 0.0008717166928805032)),
            "pols_lapse": (0.42561253319915016, 0.0033958076288907973, (
                0.0033958076288907973, 0.001333600053589598, 0.001109749964858053,
                0.000874131371378758, 0.0006088892871931051)),
            "inc_rate": (5.830303429440001, 0.05766831504, (
                0.003309485760000001, 0.00500458896, 0.01177382304, 0.027699159600000002,
                0.05766831504)),
            "recov_rate": (8.124, 0.25, (
                0.25, 0.014, 0.006, 0.006, 0.006)),
            "mort_rate": (1.160566008, 0.009182826, (
                0.00086738, 0.001495182, 0.002822232, 0.005327109, 0.009182826)),
            "lapse_rate": (7.32, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (648000.0, 2000.0, (
                2000.0, 2000.0, 2000.0, 2000.0, 2000.0)),
            "prem_gross_pp": (81916.93372216041, 758.4901270570408, (
                758.4901270570408, 0.0, 0.0, 0.0, 0.0)),
            "prem_zahl_pp": (57341.85360551228, 530.9430889399285, (
                530.9430889399285, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (207.21077452261864, 1.0, (
                1.0, 0.8883220228483009, 0.7830748817146264, 0.6820526537411108,
                0.578602831117272)),
            "pols_actv": (199.96758751493928, 1.0, (
                1.0, 0.8785807131621616, 0.7598470626263686, 0.6388331653695212,
                0.5096101872283253)),
            "pols_dis": (7.0801737169652705, 0.06761386600092899, (
                0.0, 0.009426331850373577, 0.022679004539474582, 0.042320340848518455,
                0.06761386600092899)),
            "pols_runoff": (0.163013290714174, 0.0013787778880172926, (
                0.0, 0.00031497783576616724, 0.0005488145487838863, 0.0008991475230714071,
                0.0013787778880172926)),
            "pols_prem": (199.96758751493928, 1.0, (
                1.0, 0.8785807131621616, 0.7598470626263686, 0.6388331653695212,
                0.5096101872283253)),
            "premiums": (17325.86126361596, 516.6655657948659, (
                516.6655657948659, 0.0, 0.0, 0.0, 0.0)),
            "surplus_credit": (5197.758379084789, 154.99966973845977, (
                154.99966973845977, 0.0, 0.0, 0.0, 0.0)),
            "claims_bu_rente": (11884.94055053304, 116.21558593171235, (
                0.0, 15.118727263076575, 37.33949770621936, 71.40456520018877,
                116.21558593171235)),
            "claims_reintegration": (493.41580617564995, 4.197578353847172, (
                0.0, 0.9470070403964057, 1.6626235504583395, 2.7269395726484147,
                4.197578353847172)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1870.1436755093641, 47.99990092153793, (
                47.99990092153793, 1.3324830342724514, 1.1746123225719396,
                1.0230789806116662, 0.8679042466759079)),
            "claim_expenses": (204.86359386398934, 1.7705139881542786, (
                0.1404814352127786, 0.3444677412311481, 0.6418665559455036,
                1.1564039763240896, 1.7705139881542786)),
            "liability_cf": (2325.2607415508696, 313.5255136996554, (
                -313.5255136996554, 17.742685078976585, 40.81860013519515,
                76.31098772977295, 123.05158252038972)),
            "net_cf": (-2325.2607415508696, 313.5255136996554, (
                313.5255136996554, -17.742685078976585, -40.81860013519515,
                -76.31098772977295, -123.05158252038972)),
        },
        "result_states": {
            "pols_inception": (0.14743168721479502, 0.0012302374014557852, (
                0.00017560179401597323, 0.00028446503124683896, 0.00045391590860800247,
                0.000797212644831264, 0.0011782528268586539)),
            "pols_recovery": (0.05528838101006416, 0.0004644137346364033, (
                0.0, 0.00010709513043969491, 0.00018551090748638888, 0.000304461670344549,
                0.0004644137346364033)),
            "pols_reactivation": (0.05382763487002823, 0.00045655469832102846, (
                0.0, 0.00010388878407738103, 0.00018153999843978965, 0.0002970511484041728,
                0.00045655469832102846)),
            "pols_death": (0.08673625237899235, 0.000751381731076877, (
                0.00011385985864942327, 0.00017133881434792727, 0.00026058475791537934,
                0.0004545060505076687, 0.000751381731076877)),
            "pols_lapse": (0.3362688764506627, 0.0016819510242262908, (
                0.0016819510242262908, 0.0014776330060828527, 0.0012778100809131604,
                0.001074084683949874, 0.0008565782158494677)),
            "inc_rate": (2.6697299328, 0.0274611024, (
                0.0021089712, 0.0038856424, 0.0071590448, 0.014904786400000002,
                0.0274611024)),
            "recov_rate": (7.764000000000002, 0.25, (
                0.25, 0.018, 0.006, 0.006, 0.006)),
            "mort_rate": (1.0976502479999999, 0.009182826, (
                0.001365463, 0.002149564, 0.003383927, 0.005833185, 0.009182826)),
            "lapse_rate": (5.279999999999999, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (396000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (22733.2848949741, 516.6655657948659, (
                516.6655657948659, 0.0, 0.0, 0.0, 0.0)),
            "prem_zahl_pp": (15913.299426481868, 361.6658960564061, (
                361.6658960564061, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 184, "months": (0, 45, 91, 137, 183),
        "result_cf": {
            "pols_if": (155.61095824596381, 1.0, (
                1.0, 0.9270714627326611, 0.8546651197288553, 0.768957500775954,
                0.6670157650040919)),
            "pols_actv": (42.76059613899401, 0.27467724146731287, (
                0.0, 0.2674633504913486, 0.26856606341418626, 0.2392497771046491,
                0.19965258637135783)),
            "pols_dis": (111.67685271193693, 1.0, (
                1.0, 0.6551848290831609, 0.5842393682327354, 0.5281091037657091,
                0.46558814431888706)),
            "pols_runoff": (1.1735093950330144, 0.06905351478951219, (
                0.0, 0.004423283158151756, 0.001859688081934932, 0.0015986199055971408,
                0.0017750343138486628)),
            "pols_prem": (42.76059613899401, 0.27467724146731287, (
                0.0, 0.2674633504913486, 0.26856606341418626, 0.2392497771046491,
                0.19965258637135783)),
            "premiums": (10068.26012822864, 64.67454077131671, (
                0.0, 62.97598328052309, 63.23562420128575, 56.33291415490069,
                47.00949837851717)),
            "surplus_credit": (3020.478038468593, 19.40236223139502, (
                0.0, 18.892794984156932, 18.97068726038573, 16.899874246470212,
                14.102849513555155)),
            "claims_bu_rente": (233198.26772477906, 1800.0, (
                1800.0, 1284.3488372285624, 1231.6916466072348, 1196.9260291828302,
                1108.5412789318236)),
            "claims_reintegration": (4404.57389829422, 255.07454675760494, (
                0.0, 17.175759343621404, 7.499093068010581, 6.4448976927616695,
                7.228926012789645)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1139.5598489095232, 7.164152737390137, (
                1.5, 7.058445689346069, 6.9732038577090005, 6.223398525104994,
                5.231378501572683)),
            "claim_expenses": (1434.9692145976828, 12.0, (
                12.0, 8.184701756942808, 7.476153614542172, 7.004479241693176,
                6.395070141455082)),
            "liability_cf": (233129.58859682042, 2055.9096131792317, (
                1813.5, 1272.6845557221066, 1209.3751602065965, 1177.1657647339598,
                1094.4900047226788)),
            "net_cf": (-233129.58859682042, 2055.9096131792317, (
                -1813.5, -1272.6845557221066, -1209.3751602065965, -1177.1657647339598,
                -1094.4900047226788)),
        },
        "result_states": {
            "pols_inception": (0.10095608664255423, 0.001033834442358391, (
                0.0, 0.0003367555125588192, 0.0005537061734576603, 0.000809983197046875,
                0.0009833899973278161)),
            "pols_recovery": (0.3924659338919724, 0.023631931930759322, (
                0.023631931930759322, 0.0014698168294494632, 0.0006221957302585765,
                0.0005356742558112955, 0.0005938928445492409)),
            "pols_reactivation": (0.39035672544880423, 0.023618013588667126, (
                0.0, 0.0014760433898177783, 0.0006183053637049021, 0.0005313992694351656,
                0.0005898030329888628)),
            "pols_death": (0.26341068066300105, 0.0023848058155560015, (
                0.0023848058155560015, 0.0010535827222087442, 0.0012828088993420853,
                0.0016911844388441016, 0.001988766839917243)),
            "pols_lapse": (0.07189790719623904, 0.00046188975881326184, (
                0.0, 0.00044978441365734243, 0.00045158284246196885, 0.0004022169084160102,
                0.0003355860234149649)),
            "inc_rate": (5.090348692800001, 0.05766831504, (
                0.0092206296, 0.015033994080000002, 0.024512530560000002,
                0.03996703536000001, 0.05766831504)),
            "recov_rate": (7.284000000000002, 0.25, (
                0.25, 0.04, 0.011, 0.006, 0.006)),
            "mort_rate": (0.9539808840000001, 0.009182826, (
                0.002353773, 0.003383927, 0.00486494, 0.006994134, 0.009182826)),
            "lapse_rate": (3.6799999999999997, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (331200.0, 1800.0, (
                1800.0, 1800.0, 1800.0, 1800.0, 1800.0)),
            "prem_gross_pp": (43323.99524020419, 235.45649587067487, (
                235.45649587067487, 235.45649587067487, 235.45649587067487,
                235.45649587067487, 235.45649587067487)),
            "prem_zahl_pp": (30326.796668142917, 164.8195471094724, (
                164.8195471094724, 164.8195471094724, 164.8195471094724, 164.8195471094724,
                164.8195471094724)),
        },
    },
    8: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (101.46157110549477, 1.0, (
                1.0, 0.9036500273040267, 0.8336563951113481, 0.7843241963099236,
                0.7350171395064342)),
            "pols_actv": (93.32480012708893, 1.0, (
                1.0, 0.8693322706295312, 0.7682621794910559, 0.6840319665436244,
                0.5966981165068321)),
            "pols_dis": (7.8868067971530165, 0.1350294368472514, (
                0.0, 0.03271760668367807, 0.06320249039298644, 0.0975649218504367,
                0.1350294368472514)),
            "pols_runoff": (0.2499641812528858, 0.0032895861523518045, (
                0.0, 0.0016001499908177013, 0.002191725227306488, 0.0027273079158632034,
                0.0032895861523518045)),
            "pols_prem": (94.01456313705039, 1.0, (
                1.0, 0.8741348574323629, 0.7736921122862012, 0.6910501788251632,
                0.6045596004962956)),
            "premiums": (14721.388535008104, 156.58625689243374, (
                156.58625689243374, 136.8775053445349, 121.14955185009678,
                108.20896082707928, 94.66572491010007)),
            "surplus_credit": (4416.416560502433, 46.97587706773013, (
                46.97587706773013, 41.063251603360484, 36.344865555029045,
                32.46268824812379, 28.399717473030023)),
            "claims_bu_rente": (7806.8903179931185, 139.89197719244012, (
                0.0, 29.943637438816424, 62.02958718554962, 98.34439861756846,
                139.89197719244012)),
            "claims_reintegration": (499.42781081453796, 6.656443445908384, (
                0.0, 3.1665276387511323, 4.403662640884796, 5.494137953439265,
                6.656443445908384)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1924.5066302159253, 462.9820685272726, (
                462.9820685272726, 13.674450521964182, 12.153944259175734,
                10.91529276890202, 9.622440951168658)),
            "claim_expenses": (282.643492837335, 3.7025910756228777, (
                1.1709396176730054, 1.6574373481599978, 2.1956902089665213,
                3.0276514851239584, 3.7025910756228777)),
            "liability_cf": (208.49627735524467, 354.542628320242, (
                354.542628320242, -47.37220079348269, -4.021802000491064, 42.03520824607822,
                93.60744522807)),
            "net_cf": (-208.49627735524467, 354.542628320242, (
                -354.542628320242, 47.37220079348269, 4.021802000491064, -42.03520824607822,
                -93.60744522807)),
        },
        "result_states": {
            "pols_inception": (0.2415992465200021, 0.0028182155169202156, (
                0.0014636745220912568, 0.0016290691371250346, 0.0018451485188309361,
                0.0023854540941335312, 0.002671375759376501)),
            "pols_recovery": (0.08555470994191075, 0.001107583280064811, (
                0.0, 0.0005502073170749086, 0.0007410344130712255, 0.0009226866672247487,
                0.001107583280064811)),
            "pols_reactivation": (0.08217248342148294, 0.0010900941941680879, (
                0.0, 0.0005246113403613115, 0.0007249214242553809, 0.0009016140527394244,
                0.0010900941941680879)),
            "pols_death": (0.04502439917374328, 0.0006385370283255973, (
                0.00017930705830238036, 0.0002568578323766554, 0.0003338274847917807,
                0.00048272651081484973, 0.0006385370283255973)),
            "pols_lapse": (0.22160032180651132, 0.003395444262608623, (
                0.003395444262608623, 0.002576606155162223, 0.0016187665915225209,
                0.0011502495014134404, 0.0010033234583637454)),
            "inc_rate": (3.8649184992000007, 0.0525268512, (
                0.0174853908, 0.022327099200000002, 0.028509469200000005, 0.0411362316,
                0.0525268512)),
            "recov_rate": (6.900000000000002, 0.25, (
                0.25, 0.07, 0.025, 0.011, 0.008)),
            "mort_rate": (0.40137411600000006, 0.00486494, (
                0.002149564, 0.002577381, 0.003090345, 0.004057413, 0.00486494)),
            "lapse_rate": (3.240000000000001, 0.04, (
                0.04, 0.035, 0.025, 0.02, 0.02)),
            "bu_rente_pp": (120000.0, 1000.0, (
                1000.0, 1000.0, 1000.0, 1000.0, 1000.0)),
            "prem_gross_pp": (18790.350827092047, 156.58625689243374, (
                156.58625689243374, 156.58625689243374, 156.58625689243374,
                156.58625689243374, 156.58625689243374)),
            "prem_zahl_pp": (13153.245578964434, 109.61037982470361, (
                109.61037982470361, 109.61037982470361, 109.61037982470361,
                109.61037982470361, 109.61037982470361)),
        },
    },
    9: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (194.36859195470203, 1.0, (
                1.0, 0.8269521844596304, 0.7290540787266192, 0.6345654744235647,
                0.5359728444389191)),
            "pols_actv": (185.0083977657515, 1.0, (
                1.0, 0.8140498244268385, 0.6987677450785457, 0.5788102328113085,
                0.4483544482593985)),
            "pols_dis": (9.151180970865155, 0.08589516263638354, (
                0.0, 0.012490133754116527, 0.029576808321137082, 0.05460610487540818,
                0.08589516263638354)),
            "pols_runoff": (0.20901321808514978, 0.0017232335431350697, (
                0.0, 0.00041222627867523623, 0.0007095253269359272, 0.0011491367368465107,
                0.0017232335431350697)),
            "pols_prem": (185.0083977657515, 1.0, (
                1.0, 0.8140498244268385, 0.6987677450785457, 0.5788102328113085,
                0.4483544482593985)),
            "premiums": (17437.661726422775, 94.25335248025594, (
                94.25335248025594, 76.72692503819327, 65.86120257872179, 54.55480489234326,
                42.258909847883764)),
            "surplus_credit": (5231.298517926833, 28.276005744076787, (
                28.276005744076787, 23.018077511457985, 19.75836077361654,
                16.36644146770298, 12.677672954365132)),
            "claims_bu_rente": (9255.91547023242, 106.38551800048111, (
                0.0, 20.037813401171974, 48.73106553687227, 92.22985519837475, 0.0)),
            "claims_reintegration": (632.903804279037, 5.2509138858822615, (
                0.0, 1.240402424443668, 2.1500950791242497, 3.486713024831002,
                5.2509138858822615)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2453.3920874717114, 602.4324458848318, (
                602.4324458848318, 8.145851530126839, 7.02108935017489, 5.8617806519462405,
                4.607261152967917)),
            "claim_expenses": (219.0913739728809, 1.630634758631112, (
                0.19641244458747414, 0.45023941088725544, 0.8315742666710136,
                1.4802954215015922, 1.1670439489346203)),
            "liability_cf": (354.93952746010837, 536.6515115932402, (
                536.6515115932402, -23.83454076010554, 12.630982427737182, 64.8702808720133,
                -18.55601790573383)),
            "net_cf": (-354.93952746010837, 536.6515115932402, (
                -536.6515115932402, 23.83454076010554, -12.630982427737182,
                -64.8702808720133, 18.55601790573383)),
        },
        "result_states": {
            "pols_inception": (0.1881652536395312, 0.0015330761836710434, (
                0.0002455155557343427, 0.0003692638631171929, 0.0005851728286176719,
                0.0010140406526931698, 0.0014588049361682752)),
            "pols_recovery": (0.07085906034698575, 0.0005799042924023627, (
                0.0, 0.00014001619453585793, 0.00023977260758577658, 0.000388923479494996,
                0.0005799042924023627)),
            "pols_reactivation": (0.06903240171976255, 0.0005708770125861244, (
                0.0, 0.00013604055916132776, 0.0002347315156127669, 0.00037973188651513405,
                0.0005708770125861244)),
            "pols_death": (0.08812928257736732, 0.0007989988231213137, (
                0.00011385985864942327, 0.00016414476080024872, 0.0002571257081577689,
                0.000466187213827588, 0.0007989988231213137)),
            "pols_lapse": (0.3774504883219352, 0.0033956665247803644, (
                0.0033956665247803644, 0.0013691023159838383, 0.0011750949800241254,
                0.0009731667666572721, 0.0007536165150994878)),
            "inc_rate": (3.7376219059199998, 0.03844554336, (
                0.00295255968, 0.00543989936, 0.01002266272, 0.020866700959999998,
                0.03844554336)),
            "recov_rate": (7.764000000000002, 0.25, (
                0.25, 0.018, 0.006, 0.006, 0.006)),
            "mort_rate": (1.0976502479999999, 0.009182826, (
                0.001365463, 0.002149564, 0.003383927, 0.005833185, 0.009182826)),
            "lapse_rate": (6.120000000000001, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (396000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (24882.885054787563, 94.25335248025594, (
                94.25335248025594, 94.25335248025594, 94.25335248025594, 94.25335248025594,
                94.25335248025594)),
            "prem_zahl_pp": (17418.01953835129, 65.97734673617916, (
                65.97734673617916, 65.97734673617916, 65.97734673617916, 65.97734673617916,
                65.97734673617916)),
        },
    },
    10: {"rows": 408, "months": (0, 101, 203, 305, 407),
        "result_cf": {
            "pols_if": (270.45596655427624, 1.0, (
                1.0, 0.7811220519758396, 0.650855330602889, 0.5343797067859137,
                0.4194236347217191)),
            "pols_actv": (262.97400761640347, 1.0, (
                1.0, 0.7750932807379269, 0.6374274079848434, 0.5058403348983823,
                0.3656420451391695)),
            "pols_dis": (7.343400776806704, 0.052785958374364825, (
                0.0, 0.005891217612447523, 0.013197807034999579, 0.028034778982869164,
                0.052785958374364825)),
            "pols_runoff": (0.13855816106558932, 0.0009956312081837574, (
                0.0, 0.00013755362546421566, 0.00023011558304437043, 0.0005045929046612363,
                0.0009956312081837574)),
            "pols_prem": (262.97400761640347, 1.0, (
                1.0, 0.7750932807379269, 0.6374274079848434, 0.5058403348983823,
                0.3656420451391695)),
            "premiums": (24283.360735045928, 92.34129621839936, (
                92.34129621839936, 71.57311823351189, 58.86087309845493, 46.70995220406586,
                33.7638604000974)),
            "surplus_credit": (7285.00822051378, 27.702388865519815, (
                27.702388865519815, 21.47193547005357, 17.658261929536483,
                14.01298566121976, 10.129158120029222)),
            "claims_bu_rente": (12897.049885753346, 94.36728135405136, (
                0.0, 9.632778576853818, 22.791218360259936, 49.70048313869736,
                94.36728135405136)),
            "claims_reintegration": (422.55204692439514, 3.0445035939629337, (
                0.0, 0.41885832739555806, 0.7022002566016751, 1.5396909512834525,
                3.0445035939629337)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3488.21615067857, 906.8404513526783, (
                906.8404513526783, 7.6132637189798285, 6.273761574765277, 5.005465258544797,
                3.667882888091344)),
            "claim_expenses": (185.88317411352367, 1.3216901599737916, (
                0.06966647301212191, 0.15857895284909498, 0.3072205388565452,
                0.6917617223210071, 1.3216901599737916)),
            "liability_cf": (-4.651257062312652, 842.2712104728109, (
                842.2712104728109, -32.27770318738002, -11.12821043843502,
                24.240434528000517, 78.76665571601124)),
            "net_cf": (4.651257062312652, 842.2712104728109, (
                -842.2712104728109, 32.27770318738002, 11.12821043843502,
                -24.240434528000517, -78.76665571601124)),
        },
        "result_states": {
            "pols_inception": (0.12012458357382018, 0.0008826305841954517, (
                8.708309126515238e-05, 0.00010779212249269265, 0.00018260683430002225,
                0.00043661157458830293, 0.0008453888562290107)),
            "pols_recovery": (0.04687310264653138, 0.0003353227858101089, (
                0.0, 4.620261890256952e-05, 7.777207065778301e-05, 0.0001709378707463246,
                0.0003353227858101089)),
            "pols_reactivation": (0.04581639026166002, 0.00032970166184307113, (
                0.0, 4.566584447243981e-05, 7.613949278932001e-05, 0.0001666953053442354,
                0.00032970166184307113)),
            "pols_death": (0.07279654109157498, 0.0005551343036129996, (
                3.8301900999182514e-05, 6.463531798900316e-05, 0.0001182933896569738,
                0.00025594909368499666, 0.0005551343036129996)),
            "pols_lapse": (0.5089495478735648, 0.003395923123624146, (
                0.003395923123624146, 0.0013037141498399782, 0.0010720682015910108,
                0.0008505798741696362, 0.0006145893832466383)),
            "inc_rate": (2.8819053504000003, 0.0274611024, (
                0.0010480944000000002, 0.0016705024, 0.0034386216, 0.010329764800000002,
                0.0274611024)),
            "recov_rate": (8.628000000000002, 0.25, (
                0.25, 0.009, 0.006, 0.006, 0.006)),
            "mort_rate": (1.212084324, 0.009182826, (
                0.000459526, 0.000949781, 0.001963072, 0.004442868, 0.009182826)),
            "lapse_rate": (9.0, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (612000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (37675.24885710695, 92.34129621839936, (
                92.34129621839936, 92.34129621839936, 92.34129621839936, 92.34129621839936,
                92.34129621839936)),
            "prem_zahl_pp": (26372.674199974852, 64.63890735287956, (
                64.63890735287956, 64.63890735287956, 64.63890735287956, 64.63890735287956,
                64.63890735287956)),
        },
    },
    11: {"rows": 348, "months": (0, 86, 173, 260, 347),
        "result_cf": {
            "pols_if": (240.807238084334, 1.0, (
                1.0, 0.800084906718143, 0.6826441442951112, 0.5741107293938781,
                0.4628438765365586)),
            "pols_actv": (230.7358759438722, 1.0, (
                1.0, 0.790549313191287, 0.660127150409463, 0.528429319269353,
                0.3836425933911516)),
            "pols_dis": (9.871811837965193, 0.07772051083943707, (
                0.0, 0.009294816057017737, 0.022071841520549803, 0.044823421855247784,
                0.07772051083943707)),
            "pols_runoff": (0.19955030249678996, 0.0014807723059703654, (
                0.0, 0.00024077746983872802, 0.00044515236509960765, 0.0008579882692779965,
                0.0014807723059703654)),
            "pols_prem": (230.7358759438722, 1.0, (
                1.0, 0.790549313191287, 0.660127150409463, 0.528429319269353,
                0.3836425933911516)),
            "premiums": (47784.81860989338, 207.0974806775055, (
                207.0974806775055, 163.7207711132478, 136.71066977662053,
                109.43638073681221, 79.45141457189212)),
            "surplus_credit": (14335.445582968017, 62.12924420325166, (
                62.12924420325166, 49.11623133397435, 41.013200932986166, 32.83091422104367,
                23.835424371567637)),
            "claims_bu_rente": (17008.73757170535, 136.96940080697848, (
                0.0, 15.074786193350798, 37.28308023598899, 77.74944934932472,
                136.96940080697848)),
            "claims_reintegration": (606.8330564098915, 4.523981322274626, (
                0.0, 0.7321314187417984, 1.3509431605922169, 2.613558659029257,
                4.523981322274626)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (6377.795086201952, 1736.0893274460213, (
                1736.0893274460213, 15.934996760269515, 13.327926496338513,
                10.710440360403917, 7.844893126275128)),
            "claim_expenses": (260.8066901255797, 1.9491227519296832, (
                0.13057318247130686, 0.2699678776357032, 0.576291858007212,
                1.1270184884563434, 1.949017661888575)),
            "liability_cf": (-9195.200622482591, 1591.2516641542388, (
                1591.2516641542388, -82.59265752927561, -43.15922709270744,
                15.595000341445692, 95.67130271709235)),
            "net_cf": (9195.200622482591, 1591.2516641542388, (
                -1591.2516641542388, 82.59265752927561, 43.15922709270744,
                -15.595000341445692, -95.67130271709235)),
        },
        "result_states": {
            "pols_inception": (0.17493793055004492, 0.001311725426584665, (
                0.0001632164780891336, 0.00019442594414178203, 0.0003826099142242739,
                0.0007235519587025424, 0.0012482528301796072)),
            "pols_recovery": (0.0675382598904853, 0.0004982791121042859, (
                0.0, 8.090881073480268e-05, 0.00015093220079715, 0.0002900317699763975,
                0.0004982791121042859)),
            "pols_reactivation": (0.0659665555528117, 0.0004905702977580427, (
                0.0, 7.995422123404363e-05, 0.00014702941904085797, 0.00028374261945464277,
                0.0004905702977580427)),
            "pols_death": (0.08391411304402535, 0.0006995082870828118, (
                6.030366357190342e-05, 9.770660486123833e-05, 0.00017397650203964846,
                0.00033655269335075767, 0.0006995082870828118)),
            "pols_lapse": (0.4545863643088962, 0.0033958484044679794, (
                0.0033958484044679794, 0.0013296652270234758, 0.001110189188055481,
                0.0008885322702439876, 0.0006448456023969176)),
            "inc_rate": (3.9354096633599998, 0.03844554336, (
                0.00196362096, 0.00295255968, 0.00694620864, 0.01634168704, 0.03844554336)),
            "recov_rate": (8.268, 0.25, (
                0.25, 0.011, 0.006, 0.006, 0.006)),
            "mort_rate": (1.178752392, 0.009182826, (
                0.000723404, 0.001365463, 0.002577381, 0.00486494, 0.009182826)),
            "lapse_rate": (7.8, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (522000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (72069.92327577193, 207.0974806775055, (
                207.0974806775055, 207.0974806775055, 207.0974806775055, 207.0974806775055,
                207.0974806775055)),
            "prem_zahl_pp": (50448.946293040346, 144.96823647425384, (
                144.96823647425384, 144.96823647425384, 144.96823647425384,
                144.96823647425384, 144.96823647425384)),
        },
    },
    12: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (286.9772325670535, 1.0, (
                1.0, 0.7699818339449206, 0.632631393896611, 0.5120845423362145,
                0.3945429070179419)),
            "pols_actv": (279.4455441655389, 1.0, (
                1.0, 0.7644395854726729, 0.6204329526302643, 0.48594980376387853,
                0.3433443204813038)),
            "pols_dis": (7.397639678014497, 0.050262634803029865, (
                0.0, 0.0054225090884363805, 0.012008599062618256, 0.025689519889607052,
                0.050262634803029865)),
            "pols_runoff": (0.13404872350028896, 0.0009359517336085181, (
                0.0, 0.00011973938381202921, 0.00018984220372858166, 0.00044521868272964793,
                0.0009359517336085181)),
            "pols_prem": (279.4455441655389, 1.0, (
                1.0, 0.7644395854726729, 0.6204329526302643, 0.48594980376387853,
                0.3433443204813038)),
            "premiums": (21173.793664032753, 75.77073281758878, (
                75.77073281758878, 57.922147586038214, 47.01065948497548,
                36.820772743752535, 26.015450771625446)),
            "surplus_credit": (6352.138099209827, 22.731219845276637, (
                22.731219845276637, 17.37664427581147, 14.103197845492645,
                11.046231823125764, 7.804635231487635)),
            "claims_bu_rente": (11297.532602272178, 76.79787980495759, (
                0.0, 8.313372708372613, 18.29766189952026, 39.20210785850505,
                76.79787980495759)),
            "claims_reintegration": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3137.112168399467, 809.3242557395216, (
                809.3242557395216, 6.36796603366082, 5.179906444492709, 4.08199636044205,
                2.9332049299732033)),
            "claim_expenses": (182.61480551175984, 1.2494510591842416, (
                0.05848932041446613, 0.14219439822493543, 0.27219267375923417,
                0.6104144055769589, 1.2494510591842416)),
            "liability_cf": (-204.3959886395187, 756.343232087624, (
                756.343232087624, -25.721970169968383, -9.15770062171063,
                18.119977703897288, 62.76972025397721)),
            "net_cf": (204.3959886395187, 756.343232087624, (
                -756.343232087624, 25.721970169968383, 9.15770062171063,
                -18.119977703897288, -62.76972025397721)),
        },
        "result_states": {
            "pols_inception": (0.11529318086697804, 0.0008287964061313327, (
                7.311165051808266e-05, 9.460927069744315e-05, 0.00015726422320384015,
                0.00037099692838614813, 0.0007938350259307262)),
            "pols_recovery": (0.04532883405975233, 0.0003152173188605653, (
                0.0, 4.022521937899306e-05, 6.431803150678517e-05, 0.0001505941397711281,
                0.0003152173188605653)),
            "pols_reactivation": (0.04433526723006525, 0.0003099418633367786, (
                0.0, 3.977237013439073e-05, 6.273487008567061e-05, 0.00014720649825863253,
                0.0003099418633367786)),
            "pols_death": (0.06986488699617847, 0.0005238892896885129, (
                2.9171346532574915e-05, 5.2934928552445815e-05, 0.00010403131198946361,
                0.00022104363806107569, 0.0005238892896885129)),
            "pols_lapse": (0.5366932055312721, 0.0033959541314728505, (
                0.0033959541314728505, 0.0012858114420134094, 0.001043500623650896,
                0.0008171599381762408, 0.0005771102557024713)),
            "inc_rate": (2.9155241664000004, 0.0274611024, (
                0.0008800000000000001, 0.0014867416, 0.003043028, 0.009141384800000001,
                0.0274611024)),
            "recov_rate": (8.844000000000001, 0.25, (
                0.25, 0.008, 0.006, 0.006, 0.006)),
            "mort_rate": (1.2259192319999999, 0.009182826, (
                0.00035, 0.000792128, 0.00179276, 0.004057413, 0.009182826)),
            "lapse_rate": (9.719999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (666000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (33642.20537100942, 75.77073281758878, (
                75.77073281758878, 75.77073281758878, 75.77073281758878, 75.77073281758878,
                75.77073281758878)),
            "prem_zahl_pp": (23549.543759706597, 53.039512972312146, (
                53.039512972312146, 53.039512972312146, 53.039512972312146,
                53.039512972312146, 53.039512972312146)),
        },
    },
    13: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (157.55825023205296, 1.0, (
                1.0, 0.8504205292097748, 0.7647681478894252, 0.6839791472713976,
                0.6006025233120915)),
            "pols_actv": (151.45849766585388, 1.0, (
                1.0, 0.8377386023353219, 0.737601926482349, 0.6381182347224027,
                0.5326331392584643)),
            "pols_dis": (5.94759288742115, 0.06653447551768332, (
                0.0, 0.012217807937260058, 0.026453066874593888, 0.04482397540599628,
                0.06653447551768332)),
            "pols_runoff": (0.15215967877795283, 0.0014349085359442945, (
                0.0, 0.000464118937192615, 0.0007131545324823158, 0.0010369371429987141,
                0.0014349085359442945)),
            "pols_prem": (152.82614177795534, 1.0, (
                1.0, 0.8419822528944737, 0.7438526504902944, 0.6471580792696784,
                0.5451898681311242)),
            "premiums": (32093.489773370613, 210.0, (
                210.0, 176.81627310783946, 156.20905660296182, 135.90319664663247,
                114.48987230753609)),
            "surplus_credit": (14442.070398016775, 94.49999999999999, (
                94.49999999999999, 79.56732289852775, 70.2940754713328, 61.1564384909846,
                51.52044253839124)),
            "claims_bu_rente": (12959.177057307006, 155.9963222984308, (
                0.0, 21.906583902736415, 56.09792020315197, 101.44429025222016,
                155.9963222984308)),
            "claims_reintegration": (765.1595138400189, 7.267179291824196, (
                0.0, 2.323061229468734, 3.5888673543017715, 5.236723653187613,
                7.267179291824196)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4144.751454951435, 1040.4, (
                1040.4, 17.189095373520214, 15.205967316100699, 13.257256419104017,
                11.204992292646386)),
            "claim_expenses": (169.81733146240018, 1.6501386072375315, (
                0.2585776426370273, 0.4552810727421403, 0.7603095894225814,
                1.1623410452028793, 1.6501386072375315)),
            "liability_cf": (387.4859822070175, 925.1585776426372, (
                925.1585776426372, -55.37492863084421, -10.261916668651999,
                46.353853214066795, 113.14920272099407)),
            "net_cf": (-387.4859822070175, 925.1585776426372, (
                -925.1585776426372, 55.37492863084421, 10.261916668651999,
                -46.353853214066795, -113.14920272099407)),
        },
        "result_states": {
            "pols_inception": (0.14129003751653546, 0.0012858715587417105, (
                0.0003232220532962842, 0.000442527196198162, 0.0006366545257912646,
                0.0009006102864778095, 0.0012314834313323997)),
            "pols_recovery": (0.051708275021278546, 0.0004833547143840102, (
                0.0, 0.00015791031375592604, 0.0002417849855476001, 0.0003504493236308041,
                0.0004833547143840102)),
            "pols_reactivation": (0.05019096857846685, 0.0004751235198154461, (
                0.0, 0.0001531969459926573, 0.00023549646654865566, 0.00034289012052641127,
                0.0004751235198154461)),
            "pols_death": (0.08025910357923294, 0.0007698273536853453, (
                0.00017930705830238036, 0.00024349367450173824, 0.0003473237064082936,
                0.0005117303326368965, 0.0007698273536853453)),
            "pols_lapse": (0.3208034768040877, 0.003395444262608623, (
                0.003395444262608623, 0.0017651568671355864, 0.0012402912747965684,
                0.0010728328064016168, 0.0008952763417264699)),
            "inc_rate": (2.5057294848000002, 0.0274611024, (
                0.0038856424, 0.0063354376, 0.010329764800000002, 0.016842408,
                0.0274611024)),
            "recov_rate": (7.404000000000002, 0.25, (
                0.25, 0.025, 0.009, 0.006, 0.006)),
            "mort_rate": (0.998605836, 0.009182826, (
                0.002149564, 0.003090345, 0.004442868, 0.006387337, 0.009182826)),
            "lapse_rate": (4.92, 0.04, (
                0.04, 0.025, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (510000.0, 2500.0, (
                2500.0, 2500.0, 2500.0, 2500.0, 2500.0)),
            "prem_gross_pp": (42840.0, 210.0, (
                210.0, 210.0, 210.0, 210.0, 210.0)),
            "prem_zahl_pp": (23562.000000000004, 115.50000000000001, (
                115.50000000000001, 115.50000000000001, 115.50000000000001,
                115.50000000000001, 115.50000000000001)),
        },
    },
    14: {"rows": 378, "months": (0, 94, 188, 282, 377),
        "result_cf": {
            "pols_if": (205.5154944150208, 0.7505064399809406, (
                0.7505064399809406, 0.6377345511039714, 0.5388377736550768,
                0.44853038030722564, 0.35536105041184723)),
            "pols_actv": (195.54898419729648, 0.7437840090613139, (
                0.7437840090613139, 0.6251607681822056, 0.5176640382220141,
                0.4106503922965645, 0.2913629612750542)),
            "pols_dis": (9.805417791810239, 0.06286780304658907, (
                0.006589129936342511, 0.012392367142075965, 0.020865148383250674,
                0.03725822987901127, 0.06286780304658907)),
            "pols_runoff": (0.1610924259142448, 0.0011302860902045655, (
                0.00013330098328465342, 0.0001814157796898155, 0.0003085870498123985,
                0.0006217581316504195, 0.0011302860902045655)),
            "pols_prem": (195.54898419729648, 0.7437840090613139, (
                0.7437840090613139, 0.6251607681822056, 0.5176640382220141,
                0.4106503922965645, 0.2913629612750542)),
            "premiums": (39226.48805298863, 1314.1650349636502, (
                0.0, 0.0, 0.0, 1303.6782206689275, 0.0)),
            "surplus_credit": (11767.94641589659, 394.2495104890951, (
                0.0, 0.0, 0.0, 391.10346620067827, 0.0)),
            "claims_bu_rente": (28101.623940522404, 238.26483813194622, (
                10.292568878350291, 23.595252784230617, 49.250754673509114,
                111.01952870164996, 238.26483813194622)),
            "claims_reintegration": (967.9269728558087, 8.87542964220228, (
                0.41517003602596303, 0.7092913365936917, 1.514100615108742,
                3.8551280141619895, 8.87542964220228)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3838.6571663915074, 119.01589103756103, (
                1.1257596599714108, 0.956601826655957, 0.8082566604826151,
                118.0038354306643, 0.5330415756177709)),
            "claim_expenses": (228.21311877849786, 1.5270370625668095, (
                0.16234110932544216, 0.26034115588684453, 0.46642701323993274,
                0.9043863662829441, 1.526380119326436)),
            "liability_cf": (5677.879561456184, 746.1922868040717, (
                11.995839683673108, 25.52148710336711, 52.0395389623404, -678.7918759554901,
                249.1996894690927)),
            "net_cf": (-5677.879561456184, 746.1922868040717, (
                -11.995839683673108, -25.52148710336711, -52.0395389623404,
                678.7918759554901, -249.1996894690927)),
        },
        "result_states": {
            "pols_inception": (0.1357687452072551, 0.0009961371821341455, (
                0.00010208992286239523, 0.00013681970103206898, 0.0002654277350539698,
                0.0005622831376937548, 0.0009480038121061403)),
            "pols_recovery": (0.054388436379761915, 0.0003803118010388996, (
                4.474738429894131e-05, 6.0895564234159577e-05, 0.00010464697498556432,
                0.0002097094526870108, 0.0003803118010388996)),
            "pols_reactivation": (0.05332129549989993, 0.0003744713685191057, (
                4.426976550196933e-05, 6.024592477243763e-05, 0.00010208625522383779,
                0.0002058256016546591, 0.0003744713685191057)),
            "pols_death": (0.06731082108953013, 0.0005456541982512671, (
                3.6176321304998043e-05, 6.656151950934635e-05, 0.00012700281891799163,
                0.0002641840342363328, 0.0005456541982512671)),
            "pols_lapse": (0.3288699600727658, 0.0012510932701739277, (
                0.0012510932701739277, 0.0010515096796258618, 0.0008706137197138749,
                0.0006904918255640251, 0.0004897373949508273)),
            "inc_rate": (3.98850287808, 0.03844554336, (
                0.0016486937600000001, 0.0026277675199999997, 0.0061470864, 0.01634168704,
                0.03844554336)),
            "recov_rate": (8.448000000000002, 0.25, (
                0.25, 0.011, 0.006, 0.006, 0.006)),
            "mort_rate": (1.1972259360000002, 0.009182826, (
                0.000550984, 0.001138811, 0.002353773, 0.00486494, 0.009182826)),
            "lapse_rate": (7.559999999999999, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (1006377.9688788173, 4031.8787109108603, (
                1612.6996552129467, 2042.9196734878856, 2587.909521052611,
                3278.2863546076032, 4031.8787109108603)),
            "prem_gross_pp": (80433.18495634757, 3904.4398899938046, (
                0.0, 0.0, 0.0, 3174.6669311043393, 0.0)),
            "prem_zahl_pp": (56303.22946944329, 2733.107922995663, (
                0.0, 0.0, 0.0, 2222.266851773037, 0.0)),
        },
    },
    15: {"rows": 224, "months": (0, 55, 111, 167, 223),
        "result_cf": {
            "pols_if": (141.16657714568927, 0.7793560136275657, (
                0.7793560136275657, 0.7041523295926488, 0.631041846845218,
                0.5580039802026413, 0.47897141667636123)),
            "pols_actv": (127.61117247555468, 0.7601239926131036, (
                0.7601239926131036, 0.6699284432873381, 0.5749804012014129,
                0.4733871586745002, 0.36225084633991006)),
            "pols_dis": (13.292514060744143, 0.11457074632549527, (
                0.01876600550742507, 0.03350475232976304, 0.05496696457357364,
                0.08303004388091552, 0.11457074632549527)),
            "pols_runoff": (0.26289060939026926, 0.0021498240109550353, (
                0.00046601550703653544, 0.000719133975546644, 0.001094481070230955,
                0.001586777647224521, 0.0021498240109550353)),
            "pols_prem": (128.853844849051, 0.7623385973266588, (
                0.7623385973266588, 0.6732342678263327, 0.5802197655325756,
                0.4809274757611029, 0.3722933676227537)),
            "premiums": (32291.67600409187, 575.7936033819683, (
                0.0, 0.0, 0.0, 364.7787421952609, 0.0)),
            "surplus_credit": (9687.502801227565, 172.73808101459053, (
                0.0, 0.0, 0.0, 109.43362265857829, 0.0)),
            "claims_bu_rente": (27976.52186225013, 248.14097728033744, (
                36.40765395205168, 68.07603575700722, 114.55391709391066, 176.8177065519982,
                248.14097728033744)),
            "claims_reintegration": (1067.2291590848276, 8.764830236681833, (
                1.8791014181290258, 2.9112507638655485, 4.436837896325401,
                6.439623604631271, 8.764830236681833)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3118.000706086803, 52.98622561424214, (
                1.1690340204413485, 1.0562284943889733, 0.946562770267827,
                33.66709276787744, 0.7184571250145418)),
            "claim_expenses": (329.80131243987796, 2.728800645439378, (
                0.5283975507265436, 0.8377132713786437, 1.350776490054343,
                2.057136202160631, 2.7075515409408717)),
            "liability_cf": (9887.37983699733, 310.3412055525868, (
                39.984186941348604, 72.8812282866404, 121.28809425055823,
                -36.36356041001508, 260.3318161829747)),
            "net_cf": (-9887.37983699733, 310.3412055525868, (
                -39.984186941348604, -72.8812282866404, -121.28809425055823,
                36.36356041001508, -260.3318161829747)),
        },
        "result_states": {
            "pols_inception": (0.22756065610027595, 0.001896382145704191, (
                0.00040523569389458295, 0.0005833706627285767, 0.0009261393928782994,
                0.0014152726860777289, 0.0017842686903719901)),
            "pols_recovery": (0.08880002467848355, 0.0007222799195344853, (
                0.00015810036126182075, 0.00024302467588596002, 0.0003701963858523889,
                0.0005369654325970015, 0.0007222799195344853)),
            "pols_reactivation": (0.08698607156385779, 0.000712783252619558, (
                0.0001538881560634657, 0.00023793283253240656, 0.0003618760171113114,
                0.0005243351936919514, 0.000712783252619558)),
            "pols_death": (0.08728016464656618, 0.0008717166928805032, (
                0.00013385401482661184, 0.0001935804232034983, 0.00032048708769132707,
                0.0005507376931328156, 0.0008717166928805032)),
            "pols_lapse": (0.2145850382847129, 0.0012784457320990648, (
                0.0012784457320990648, 0.0011266728145435487, 0.0009668713629661138,
                0.0007958795820592488, 0.0006088892871931051)),
            "inc_rate": (5.399808052800001, 0.05766831504, (
                0.0063903588, 0.010419312960000001, 0.019196908080000005,
                0.03536905680000001, 0.05766831504)),
            "recov_rate": (7.524000000000002, 0.25, (
                0.25, 0.025, 0.008, 0.006, 0.006)),
            "mort_rate": (1.03650478, 0.009182826, (
                0.00179276, 0.002577381, 0.004057413, 0.006387337, 0.009182826)),
            "lapse_rate": (4.4799999999999995, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (448000.0, 2000.0, (
                2000.0, 2000.0, 2000.0, 2000.0, 2000.0)),
            "prem_gross_pp": (56128.26940222103, 758.4901270570409, (
                0.0, 0.0, 0.0, 758.4901270570409, 0.0)),
            "prem_zahl_pp": (39289.78858155472, 530.9430889399287, (
                0.0, 0.0, 0.0, 530.9430889399287, 0.0)),
        },
    },
    16: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (116.96461749487814, 0.9346056425341063, (
                0.9346056425341063, 0.8812367415522536, 0.8192800768133741,
                0.7482521860116993, 0.6670157650040932)),
            "pols_actv": (35.94624263839923, 0.2746772414673123, (
                0.26172620393355156, 0.27358092352914337, 0.2579496427224259,
                0.23130485505206355, 0.19965258637135735)),
            "pols_dis": (80.69764255040633, 0.6658338386824688, (
                0.6658338386824688, 0.6050789190936211, 0.5595570997842687,
                0.5153088738936296, 0.46558814431888473)),
            "pols_runoff": (0.3207323060721446, 0.007045599918082053, (
                0.007045599918082053, 0.002576898929485716, 0.0017733343066765545,
                0.0016384570660032357, 0.0017750343138486567)),
            "pols_prem": (35.94624263839923, 0.2746772414673123, (
                0.26172620393355156, 0.27358092352914337, 0.2579496427224259,
                0.23130485505206355, 0.19965258637135735)),
            "premiums": (8463.776331354524, 64.67454077131659, (
                61.625134855727694, 64.41640559123516, 60.735918986514925,
                54.46223064843325, 47.00949837851706)),
            "surplus_credit": (2539.132899406358, 19.40236223139498, (
                18.48754045671831, 19.324921677370554, 18.220775695954483,
                16.338669194529977, 14.102849513555121)),
            "claims_bu_rente": (173962.8240407452, 1310.0594647905455, (
                1310.0594647905455, 1229.3829434669094, 1201.1152643603368,
                1166.8177565662593, 1108.5412789318182)),
            "claims_reintegration": (1299.323565790555, 26.949785978713628, (
                26.949785978713628, 10.24410932332616, 7.165145169434282, 6.634422311287264,
                7.228926012789622)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (937.1867960642243, 7.1641527373901255, (
                6.948170600816651, 7.119331615539545, 6.695152824006405, 6.023979037376542,
                5.231378501572675)),
            "claim_expenses": (1047.4271945797614, 8.338178890549727, (
                8.338178890549727, 7.6444022781016425, 7.217428276766875,
                6.8298364205309845, 6.395070141455052)),
            "liability_cf": (171322.1181652316, 1309.158005861616, (
                1309.158005861616, 1209.2993027700122, 1179.6778473399838,
                1148.1824328815508, 1094.4900047226736)),
            "net_cf": (-171322.1181652316, 1309.158005861616, (
                -1309.158005861616, -1209.2993027700122, -1179.6778473399838,
                -1148.1824328815508, -1094.4900047226736)),
        },
        "result_states": {
            "pols_inception": (0.09400837037752437, 0.0010338344423583886, (
                0.0003295320341788962, 0.0004406655772804499, 0.0006018288345944146,
                0.0007830855612692391, 0.0009833899973278137)),
            "pols_recovery": (0.10345229667292904, 0.0014819023469277268, (
                0.0014819023469277268, 0.0008588181254310475, 0.0005928409337446724,
                0.0005484746606833498, 0.0005938928445492389)),
            "pols_reactivation": (0.10857752636839357, 0.002355885131277452, (
                0.002355885131277452, 0.0008585611410727717, 0.0005898010152407953,
                0.000544446836906249, 0.0005898030329888607)),
            "pols_death": (0.2094762695059321, 0.002050577224212314, (
                0.0010675208490440115, 0.001101143815818495, 0.001352875522099131,
                0.0016536708727603537, 0.0019887668399172337)),
            "pols_lapse": (0.06043796088741311, 0.0004618897588132609, (
                0.0004401364409694041, 0.00046004622046498544, 0.00043371497560822114,
                0.0003888602314557664, 0.0003355860234149641)),
            "inc_rate": (4.6274955148800005, 0.05766831504, (
                0.015033994080000002, 0.019196908080000005, 0.027699159600000002,
                0.03996703536000001, 0.05766831504)),
            "recov_rate": (7.0440000000000005, 0.25, (
                0.25, 0.07, 0.018, 0.009, 0.006)),
            "mort_rate": (0.8426862959999999, 0.009182826, (
                0.003383927, 0.004057413, 0.005327109, 0.006994134, 0.009182826)),
            "lapse_rate": (2.88, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (259200.0, 1800.0, (
                1800.0, 1800.0, 1800.0, 1800.0, 1800.0)),
            "prem_gross_pp": (33905.735405377185, 235.45649587067487, (
                235.45649587067487, 235.45649587067487, 235.45649587067487,
                235.45649587067487, 235.45649587067487)),
            "prem_zahl_pp": (23734.014783764025, 164.8195471094724, (
                164.8195471094724, 164.8195471094724, 164.8195471094724, 164.8195471094724,
                164.8195471094724)),
        },
    },
    17: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.7350171395064342, 0.7350171395064342, (
                0.7350171395064342,)),
            "pols_actv": (0.5966981165068321, 0.5966981165068321, (
                0.5966981165068321,)),
            "pols_dis": (0.13502943684725435, 0.13502943684725435, (
                0.13502943684725435,)),
            "pols_runoff": (0.0032895861523522868, 0.0032895861523522868, (
                0.0032895861523522868,)),
            "pols_prem": (0.6045596004962959, 0.6045596004962959, (
                0.6045596004962959,)),
            "premiums": (94.66572491010008, 94.66572491010008, (
                94.66572491010008,)),
            "surplus_credit": (28.399717473030027, 28.399717473030027, (
                28.399717473030027,)),
            "claims_bu_rente": (139.89197719243663, 139.89197719243663, (
                139.89197719243663,)),
            "claims_reintegration": (6.656443445909724, 6.656443445909724, (
                6.656443445909724,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "expenses": (9.622440951168658, 9.622440951168658, (
                9.622440951168658,)),
            "claim_expenses": (3.702591075622916, 3.702591075622916, (
                3.702591075622916,)),
            "liability_cf": (93.60744522806787, 93.60744522806787, (
                93.60744522806787,)),
            "net_cf": (-93.60744522806787, 93.60744522806787, (
                -93.60744522806787,)),
        },
        "result_states": {
            "pols_inception": (0.002671375759376501, 0.002671375759376501, (
                0.002671375759376501,)),
            "pols_recovery": (0.0011075832800648117, 0.0011075832800648117, (
                0.0011075832800648117,)),
            "pols_reactivation": (0.001090094194168143, 0.001090094194168143, (
                0.001090094194168143,)),
            "pols_death": (0.0006385370283256029, 0.0006385370283256029, (
                0.0006385370283256029,)),
            "pols_lapse": (0.0010033234583637454, 0.0010033234583637454, (
                0.0010033234583637454,)),
            "inc_rate": (0.0525268512, 0.0525268512, (
                0.0525268512,)),
            "recov_rate": (0.25, 0.25, (
                0.25,)),
            "mort_rate": (0.00486494, 0.00486494, (
                0.00486494,)),
            "lapse_rate": (0.02, 0.02, (
                0.02,)),
            "bu_rente_pp": (1000.0, 1000.0, (
                1000.0,)),
            "prem_gross_pp": (156.5862568924337, 156.5862568924337, (
                156.5862568924337,)),
            "prem_zahl_pp": (109.61037982470359, 109.61037982470359, (
                109.61037982470359,)),
        },
    },
    18: {"rows": 48, "months": (0, 11, 23, 35, 47),
        "result_cf": {
            "pols_if": (27.45536885203408, 0.6071324019439786, (
                0.6071324019439786, 0.5909473387160861, 0.5730299164100937,
                0.5547347286610492, 0.5359728444389191)),
            "pols_actv": (23.80843891818835, 0.5427964962542606, (
                0.5427964962542606, 0.5212655879308599, 0.49743293591139826,
                0.47313363904447875, 0.44835444825939846)),
            "pols_dis": (3.5744352736944407, 0.08589516263638317, (
                0.06303304108876787, 0.06828323895051583, 0.07409213448999748,
                0.07998755661871848, 0.08589516263638317)),
            "pols_runoff": (0.07249466015118235, 0.0017232335431350677, (
                0.00130286460094797, 0.001398511834708166, 0.0015048460086958034,
                0.0016135329978495237, 0.0017232335431350677)),
            "pols_prem": (23.80843891818835, 0.5427964962542606, (
                0.5427964962542606, 0.5212655879308599, 0.49743293591139826,
                0.47313363904447875, 0.44835444825939846)),
            "premiums": (2244.0251853606505, 51.16038948650077, (
                51.16038948650077, 49.1310291950752, 46.884721843745595, 44.594431651125454,
                42.25890984788377)),
            "surplus_credit": (673.2075556081953, 15.348116845950232, (
                15.348116845950232, 14.739308758522562, 14.065416553123681,
                13.378329495337638, 12.677672954365132)),
            "claims_bu_rente": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_reintegration": (220.5436922587664, 5.250913885882247, (
                3.9634203091794866, 4.255463560097637, 4.581186817135846, 4.91435577875045,
                5.250913885882247)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (243.14531996050968, 5.515133656701037, (
                5.515133656701037, 5.308213635630897, 5.079169840552245, 4.845600941592865,
                4.607261152967918)),
            "claim_expenses": (51.5534687222717, 1.2264609469368346, (
                0.9739435319247578, 0.9353104732319503, 1.0101629129934568,
                1.087659064688119, 1.16704394893462)),
            "liability_cf": (-1055.5751488109076, 25.35977514274526, (
                -25.35977514274526, -23.892732767592154, -22.148785719940363,
                -20.36848637075638, -18.556017905733853)),
            "net_cf": (1055.5751488109076, 25.35977514274526, (
                25.35977514274526, 23.892732767592154, 22.148785719940363,
                20.36848637075638, 18.556017905733853)),
        },
        "result_states": {
            "pols_inception": (0.06444183590283963, 0.0015330761836710432, (
                0.0012174294149059472, 0.0011691380915399379, 0.001262703641241821,
                0.001359573830860149, 0.001458804936168275)),
            "pols_recovery": (0.024466969925201254, 0.0005799042924023619, (
                0.0004389165251476034, 0.0004714060689401864, 0.0005070004509668173,
                0.0005433208665195609, 0.0005799042924023619)),
            "pols_reactivation": (0.02398965660258001, 0.0005708770125861236, (
                0.00043139993849834464, 0.0004630475910738441, 0.0004983353616374043,
                0.0005344248653085588, 0.0005708770125861236)),
            "pols_death": (0.03268982087171102, 0.0007989988231213122, (
                0.0005715291037366144, 0.0005793789386678786, 0.0006448259335541291,
                0.0007178540091781966, 0.0007989988231213122)),
            "pols_lapse": (0.04002235197156942, 0.000912527197577852, (
                0.000912527197577852, 0.0008763303179567737, 0.0008362171966954857,
                0.0007953198823717064, 0.0007536165150994877)),
            "inc_rate": (1.55065604736, 0.03844554336, (
                0.026644690240000005, 0.026644690240000005, 0.030108499679999998,
                0.034022604000000005, 0.03844554336)),
            "recov_rate": (5.880000000000001, 0.25, (
                0.25, 0.25, 0.13, 0.07, 0.04)),
            "mort_rate": (0.3866601479999999, 0.009182826, (
                0.006994134, 0.006994134, 0.007658577, 0.008386142, 0.009182826)),
            "lapse_rate": (0.9600000000000001, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (72000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (4524.160919052287, 94.25335248025597, (
                94.25335248025597, 94.25335248025597, 94.25335248025597, 94.25335248025597,
                94.25335248025597)),
            "prem_zahl_pp": (3166.9126433366005, 65.97734673617917, (
                65.97734673617917, 65.97734673617917, 65.97734673617917, 65.97734673617917,
                65.97734673617917)),
        },
    },
    19: {"rows": 407, "months": (0, 101, 203, 304, 406),
        "result_cf": {
            "pols_if": (269.4559665542763, 0.9965657749753767, (
                0.9965657749753767, 0.7797537025080107, 0.6496649690116411,
                0.5343797067859137, 0.4194236347217191)),
            "pols_actv": (261.97400761640347, 0.9964786918841115, (
                0.9964786918841115, 0.7736660661823858, 0.6361445021774631,
                0.5058403348983823, 0.3656420451391695)),
            "pols_dis": (7.343400776806703, 0.052785958374364825, (
                8.708309126514984e-05, 0.005949556817623409, 0.01328875635163099,
                0.028034778982869164, 0.052785958374364825)),
            "pols_runoff": (0.13855816106558932, 0.0009956312081837574, (
                0.0, 0.00013807950800045078, 0.00023171048254520116, 0.0005045929046612363,
                0.0009956312081837574)),
            "pols_prem": (261.97400761640347, 0.9964786918841115, (
                0.9964786918841115, 0.7736660661823858, 0.6361445021774631,
                0.5058403348983823, 0.3656420451391695)),
            "premiums": (24191.01943882755, 92.01613406259393, (
                92.01613406259393, 71.44132739147152, 58.74240791327537, 46.7099522040659,
                33.76386040009743)),
            "surplus_credit": (7257.305831648266, 27.604840218778186, (
                27.604840218778186, 21.43239821744146, 17.622722373982615,
                14.012985661219773, 10.129158120029231)),
            "claims_bu_rente": (12897.049885753346, 94.36728135405136, (
                0.13062463689772477, 9.733620674197956, 22.957439158887034,
                49.70048313869735, 94.36728135405136)),
            "claims_reintegration": (422.5520469243952, 3.0445035939629337, (
                0.0, 0.4205457654982354, 0.7072331885280656, 1.5396909512834525,
                3.0445035939629337)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2581.375699325894, 9.776300728096519, (
                9.776300728096519, 7.599350018994452, 6.261314165712245, 5.0054652585448025,
                3.6678828880913477)),
            "claim_expenses": (185.81350764051155, 1.3216901599737916, (
                0.07046615299048078, 0.15912654786644448, 0.32702123432565455,
                0.6917617223210071, 1.3216901599737916)),
            "liability_cf": (-846.9224675351379, 78.76665571601123, (
                -54.43390232583102, -32.096286167472975, -10.866677791839761,
                24.24043452800049, 78.76665571601123)),
            "net_cf": (846.9224675351379, 78.76665571601123, (
                54.43390232583102, 32.096286167472975, 10.866677791839761,
                -24.24043452800049, -78.76665571601123)),
        },
        "result_states": {
            "pols_inception": (0.12003750048255504, 0.0008826305841954517, (
                8.677644486912374e-05, 0.00010759363994869772, 0.00020596954039442535,
                0.00043661157458830293, 0.0008453888562290107)),
            "pols_recovery": (0.04687310264653137, 0.0003353227858101089, (
                2.0619108658577636e-06, 4.636960098505253e-05, 7.82649024170238e-05,
                0.0001709378707463246, 0.0003353227858101089)),
            "pols_reactivation": (0.045816390261660025, 0.00032970166184307113, (
                0.0, 4.584536739606422e-05, 7.668340906544848e-05, 0.0001666953053442354,
                0.00032970166184307113)),
            "pols_death": (0.0727582391905758, 0.0005551343036129996, (
                3.8207146645235806e-05, 6.454755527772028e-05, 0.00012942465882342303,
                0.00025594909368499666, 0.0005551343036129996)),
            "pols_lapse": (0.5055536247499407, 0.003383965031967995, (
                0.003383965031967995, 0.0013013135616047854, 0.0010698938628784455,
                0.0008505798741696362, 0.0006145893832466383)),
            "inc_rate": (2.880857256, 0.0274611024, (
                0.0010480944000000002, 0.0016705024, 0.0038856424, 0.010329764800000002,
                0.0274611024)),
            "recov_rate": (8.622000000000002, 0.25, (
                0.25, 0.009, 0.006, 0.006, 0.006)),
            "mort_rate": (1.211624798, 0.009182826, (
                0.000459526, 0.000949781, 0.002149564, 0.004442868, 0.009182826)),
            "lapse_rate": (8.96, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (610500.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (37582.90756088857, 92.34129621839945, (
                92.34129621839945, 92.34129621839945, 92.34129621839945, 92.34129621839945,
                92.34129621839945)),
            "prem_zahl_pp": (26308.03529262201, 64.63890735287961, (
                64.63890735287961, 64.63890735287961, 64.63890735287961, 64.63890735287961,
                64.63890735287961)),
        },
    },
    20: {"rows": 336, "months": (0, 83, 167, 251, 335),
        "result_cf": {
            "pols_if": (229.03264061420992, 0.9593336635912386, (
                0.9593336635912386, 0.7873348991595295, 0.674977183726281,
                0.5704426568730695, 0.4628438765365586)),
            "pols_actv": (218.9715861711243, 0.9575510019176546, (
                0.9575510019176546, 0.7768652391697866, 0.6512747105159898,
                0.5238222019429959, 0.3836425933911516)),
            "pols_dis": (9.861991353680496, 0.07772051083943704, (
                0.0016805305052735842, 0.010220682726213317, 0.023235915381821008,
                0.04574519957766185, 0.07772051083943704)),
            "pols_runoff": (0.19906308940535347, 0.0014807723059703654, (
                0.0001021311683102369, 0.0002489772635300234, 0.000466557828471527,
                0.0008752553524122564, 0.0014807723059703654)),
            "pols_prem": (218.9715861711243, 0.9575510019176546, (
                0.9575510019176546, 0.7768652391697866, 0.6512747105159898,
                0.5238222019429959, 0.3836425933911516)),
            "premiums": (45348.463835997194, 198.30640011736773, (
                198.30640011736773, 160.88683385799075, 134.87735177683334,
                108.4822583453381, 79.4514145718922)),
            "surplus_credit": (13604.539150799163, 59.49192003521033, (
                59.49192003521033, 48.26605015739723, 40.46320553305001, 32.544677503601434,
                23.835424371567665)),
            "claims_bu_rente": (16993.27602564115, 136.9694008069784, (
                2.673992510375733, 16.65395360401735, 39.338806815810635, 79.4067686865892,
                136.9694008069784)),
            "claims_reintegration": (605.6603358117181, 4.523981322274626, (
                0.27978731120963335, 0.7579967400725924, 1.4184798089732873,
                2.6684164701236734, 4.523981322274626)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4424.910706161063, 19.286576505949952, (
                19.286576505949952, 15.66081739595846, 13.151427435504422,
                10.619067236390032, 7.844893126275137)),
            "claim_expenses": (259.1468970019238, 1.9491227519296828, (
                0.1539306612496456, 0.2784843305464968, 0.5864129082360263,
                1.1332403890134346, 1.9490176618885746)),
            "liability_cf": (-9460.930720582182, 116.42019309337243, (
                -116.42019309337243, -79.26953162999862, -39.91901927525896,
                17.88991194037968, 95.67130271709222)),
            "net_cf": (9460.930720582182, 116.42019309337243, (
                116.42019309337243, 79.26953162999862, 39.91901927525896,
                -17.88991194037968, -95.67130271709222)),
        },
        "result_states": {
            "pols_inception": (0.173017804606117, 0.001311725426584665, (
                0.0001656734014582997, 0.0001910605133369709, 0.0003774790371406448,
                0.0007172436623156818, 0.0012482528301796072)),
            "pols_recovery": (0.0673057970527548, 0.0004982791121042859, (
                3.977744738561481e-05, 8.35411809673755e-05, 0.0001576991485470273,
                0.000295429754018885, 0.0004982791121042859)),
            "pols_reactivation": (0.06583625326412579, 0.0004905702977580426, (
                3.10874790232926e-05, 8.269743387998755e-05, 0.00015435078942908337,
                0.00028967837781974714, 0.0004905702977580426)),
            "pols_death": (0.083197521289749, 0.0006995082870828117, (
                6.457531460135522e-05, 9.672046332559268e-05, 0.00017368583865342145,
                0.00033711444644251415, 0.0006995082870828117)),
            "pols_lapse": (0.4146366196544112, 0.0032516794055153153, (
                0.0032516794055153153, 0.001306649284707425, 0.0010953013243286992,
                0.000880785591042068, 0.0006448456023969176)),
            "inc_rate": (3.9118462118400004, 0.03844554336, (
                0.00208143824, 0.00295255968, 0.00694620864, 0.01634168704, 0.03844554336)),
            "recov_rate": (8.196, 0.25, (
                0.25, 0.014, 0.006, 0.006, 0.006)),
            "mort_rate": (1.170071544, 0.009182826, (
                0.000792128, 0.001365463, 0.002577381, 0.00486494, 0.009182826)),
            "lapse_rate": (7.319999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (504000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (69584.75350764193, 207.09748067750573, (
                207.09748067750573, 207.09748067750573, 207.09748067750573,
                207.09748067750573, 207.09748067750573)),
            "prem_zahl_pp": (48709.32745534934, 144.968236474254, (
                144.968236474254, 144.968236474254, 144.968236474254, 144.968236474254,
                144.968236474254)),
        },
    },
    21: {"rows": 294, "months": (0, 73, 146, 219, 293),
        "result_cf": {
            "pols_if": (162.27359771228177, 0.7180030904439525, (
                0.7180030904439525, 0.6303385045060883, 0.549961418335834,
                0.47363330576226037, 0.394542907017942)),
            "pols_actv": (155.31857248993092, 0.7103393864911828, (
                0.7103393864911828, 0.6179744563516282, 0.5295215928991412,
                0.4403051990718537, 0.3433443204813036)),
            "pols_dis": (6.83563284513463, 0.050262634803029754, (
                0.007526470976331441, 0.0121711354848273, 0.02010055525615796,
                0.03274642583066176, 0.050262634803029754)),
            "pols_runoff": (0.11939237721624499, 0.0009359517336085174, (
                0.00013723297643847572, 0.00019291266963269017, 0.0003392701805347326,
                0.0005816808597452531, 0.0009359517336085174)),
            "pols_prem": (155.31857248993092, 0.7103393864911828, (
                0.7103393864911828, 0.6179744563516282, 0.5295215928991412,
                0.4403051990718537, 0.3433443204813036)),
            "premiums": (11768.602057743854, 53.82293586363336, (
                53.82293586363336, 46.824377420313915, 40.12223913670486, 33.36224759706868,
                26.01545077162544)),
            "surplus_credit": (3530.5806173231567, 16.14688075909001, (
                16.14688075909001, 14.047313226094175, 12.03667174101146,
                10.008674279120605, 7.804635231487633)),
            "claims_bu_rente": (10432.537833526312, 76.79787980495742, (
                11.495555929154875, 18.546072231689987, 30.659738155039033,
                49.992160035610524, 76.79787980495742)),
            "claims_reintegration": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1302.5845817653694, 5.9210688633929305, (
                5.9210688633929305, 5.159701724587385, 4.4359436498071885,
                3.7130522423795718, 2.9332049299732024)),
            "claim_expenses": (165.4971547741517, 1.2494510591842398, (
                0.17573889503989013, 0.27368142260291217, 0.46914497844921543,
                0.788646811250546, 1.2494510591842398)),
            "liability_cf": (3662.5981296451373, 62.769720253977056, (
                -20.083691416955656, -8.797608815339455, 7.479259387602035,
                31.140285771292568, 62.769720253977056)),
            "net_cf": (-3662.5981296451373, 62.769720253977056, (
                20.083691416955656, 8.797608815339455, -7.479259387602035,
                -31.140285771292568, -62.769720253977056)),
        },
        "result_states": {
            "pols_inception": (0.10254606513242648, 0.0008287964061313323, (
                0.0001047180595083139, 0.00015664105593674035, 0.00027983384151112896,
                0.0004858869137070773, 0.0007938350259307257)),
            "pols_recovery": (0.040351510527599194, 0.0003152173188605651, (
                4.605886649566996e-05, 6.529055718407172e-05, 0.00011480628281893888,
                0.00019652803413514297, 0.0003152173188605651)),
            "pols_reactivation": (0.03949600595098234, 0.0003099418633367784, (
                4.557703416326273e-05, 6.378420582533864e-05, 0.00011216571172648398,
                0.0001924072234259711, 0.0003099418633367784)),
            "pols_death": (0.06336734511084219, 0.0005238892896885121, (
                6.581944036872556e-05, 0.00010382174757362953, 0.00016982689363848508,
                0.00029147728382151116, 0.0005238892896885121)),
            "pols_lapse": (0.2611938378605596, 0.0011947885011957982, (
                0.0011947885011957982, 0.0010393657007891682, 0.0008905010896684534,
                0.0007403265097021958, 0.0005771102557024708)),
            "inc_rate": (2.7267531936, 0.0274611024, (
                0.0017707328000000002, 0.003043028, 0.0063354376, 0.013190076000000002,
                0.0274611024)),
            "recov_rate": (7.944000000000001, 0.25, (
                0.25, 0.014, 0.006, 0.006, 0.006)),
            "mort_rate": (1.132520016, 0.009182826, (
                0.00104001, 0.00179276, 0.003090345, 0.005327109, 0.009182826)),
            "lapse_rate": (5.88, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (441000.0, 1500.0, (
                1500.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (22276.59544837111, 75.77073281758881, (
                75.77073281758881, 75.77073281758881, 75.77073281758881, 75.77073281758881,
                75.77073281758881)),
            "prem_zahl_pp": (15593.616813859771, 53.03951297231216, (
                53.03951297231216, 53.03951297231216, 53.03951297231216, 53.03951297231216,
                53.03951297231216)),
        },
    },
    22: {"rows": 191, "months": (0, 47, 95, 142, 190),
        "result_cf": {
            "pols_if": (144.83332719748574, 0.9545302647293284, (
                0.9545302647293284, 0.8305546365978149, 0.7537210821199634,
                0.679234611255614, 0.6006025233120915)),
            "pols_actv": (138.7573719688079, 0.9507525553710408, (
                0.9507525553710408, 0.8153944866172018, 0.724354103087713,
                0.6322331795132371, 0.5326331392584643)),
            "pols_dis": (5.924954943822538, 0.06653447551768327, (
                0.0035604531906859417, 0.01465147219580172, 0.02861508694184454,
                0.04594417780127538, 0.06653447551768327)),
            "pols_runoff": (0.15100028485530131, 0.0014349085359442945, (
                0.00021725616760136593, 0.0005086777848112795, 0.0007518920904059403,
                0.001057253941101582, 0.0014349085359442945)),
            "pols_prem": (140.10237813731078, 0.9540768946609657, (
                0.9540768946609657, 0.8199418766328168, 0.7309019717929871,
                0.641430595916581, 0.5451898681311242)),
            "premiums": (29421.499408835254, 200.3561478788028, (
                200.3561478788028, 172.18779409289152, 153.48941407652728, 134.700425142482,
                114.48987230753609)),
            "surplus_credit": (13239.674733975864, 90.16026654546124, (
                90.16026654546124, 77.48450734180118, 69.07023633443727, 60.6151913141169,
                51.52044253839124)),
            "claims_bu_rente": (12956.278572500334, 155.99632229843064, (
                1.1452308659439112, 27.7307556583789, 61.43259632636057, 104.29033468143942,
                155.99632229843064)),
            "claims_reintegration": (760.3954117575058, 7.267179291824196, (
                1.0025174419069156, 2.553155778871512, 3.7925551596498908,
                5.344160373464993, 7.267179291824196)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2865.1849375914016, 19.463848706186244, (
                19.463848706186244, 16.742733423256958, 14.9446288900674, 13.1418901797068,
                11.204992292646386)),
            "claim_expenses": (166.48704700548763, 1.650138607237531, (
                0.28330324098696336, 0.5170320931223648, 0.8393591403604775,
                1.1674916995039255, 1.650138607237531)),
            "liability_cf": (566.521293995339, 113.1492027209939, (
                -88.30098107831752, -47.15960979746061, -3.4100382256516766,
                49.858643105750026, 113.1492027209939)),
            "net_cf": (-566.521293995339, 113.1492027209939, (
                88.30098107831752, 47.15960979746061, 3.4100382256516766,
                -49.858643105750026, -113.1492027209939)),
        },
        "result_states": {
            "pols_inception": (0.13714457285423476, 0.0012858715587417105, (
                0.00034732850020826906, 0.00048709871692798566, 0.0007069122705459523,
                0.0008923043942944117, 0.0012314834313323997)),
            "pols_recovery": (0.05117320074321276, 0.00048335471438401014, (
                8.128055145246328e-05, 0.00017217271631688355, 0.000253877593109213,
                0.0003567711953189184, 0.00048335471438401014)),
            "pols_reactivation": (0.04987336177296601, 0.00047512351981544604, (
                6.683449612712769e-05, 0.00016813097668257892, 0.0002487651717433391,
                0.000349888368726242, 0.00047512351981544604)),
            "pols_death": (0.07791527741047896, 0.0007698273536853451, (
                0.00019503376954691906, 0.00026482354172262994, 0.000380758520923341,
                0.0005124568166385136, 0.0007698273536853451)),
            "pols_lapse": (0.27767756770217, 0.0032281722496982058, (
                0.0032281722496982058, 0.001371222376407084, 0.0012179717744787147,
                0.001062938589386138, 0.0008952763417264699)),
            "inc_rate": (2.454711, 0.0274611024, (
                0.004390776, 0.0071590448, 0.011672633600000001, 0.016842408,
                0.0274611024)),
            "recov_rate": (7.326000000000001, 0.25, (
                0.25, 0.04, 0.011, 0.006, 0.006)),
            "mort_rate": (0.9704572949999999, 0.009182826, (
                0.002353773, 0.003383927, 0.00486494, 0.006387337, 0.009182826)),
            "lapse_rate": (4.3999999999999995, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (477500.0, 2500.0, (
                2500.0, 2500.0, 2500.0, 2500.0, 2500.0)),
            "prem_gross_pp": (40110.0, 210.0, (
                210.0, 210.0, 210.0, 210.0, 210.0)),
            "prem_zahl_pp": (22060.500000000004, 115.50000000000001, (
                115.50000000000001, 115.50000000000001, 115.50000000000001,
                115.50000000000001, 115.50000000000001)),
        },
    },
    23: {"rows": 447, "months": (0, 111, 223, 334, 446),
        "result_cf": {
            "pols_if": (286.97723256705353, 1.0, (
                0.0, 0.7726665835942871, 0.6337811047999751, 0.5131248173440525,
                0.3945429070179419)),
            "pols_actv": (279.44554416553893, 1.0, (
                0.0, 0.7672300557747096, 0.6216668670223933, 0.48715987906266645,
                0.3433443204813038)),
            "pols_dis": (7.397639678014496, 0.050262634803029865, (
                0.0, 0.0053175772500606315, 0.011925990362945536, 0.025523050991185396,
                0.050262634803029865)),
            "pols_runoff": (0.13404872350028896, 0.0009359517336085181, (
                0.0, 0.0001189505695177389, 0.0001882474146364743, 0.00044188729020130425,
                0.0009359517336085181)),
            "pols_prem": (279.44554416553893, 1.0, (
                0.0, 0.7672300557747096, 0.6216668670223933, 0.48715987906266645,
                0.3433443204813038)),
            "premiums": (24771.05959058814, 88.64360197460933, (
                0.0, 68.01003568705067, 55.10679032113541, 43.18360641762982,
                30.4352772849874)),
            "surplus_credit": (7431.317877176443, 26.5930805923828, (
                0.0, 20.403010706115204, 16.532037096340627, 12.955081925288948,
                9.13058318549622)),
            "claims_bu_rente": (13151.354551521232, 90.70916852463999, (
                0.0, 8.727083691321026, 20.86362541673304, 45.902104399061216,
                90.70916852463999)),
            "claims_reintegration": (409.60953359147584, 2.865105538038674, (
                0.0, 0.36271730766430377, 0.5753186962564132, 1.351835223508553,
                2.865105538038674)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3596.95071859224, 946.5674307664419, (
                0.0, 7.279903087225991, 5.91028278610215, 4.656211803602762,
                3.3309893161757786)),
            "claim_expenses": (182.61480551175987, 1.2494510591842416, (
                0.0, 0.1412020357817688, 0.271432445023524, 0.6091158647879025,
                1.2494510591842416)),
            "liability_cf": (0.7878958050096116, 884.5753987046298, (
                -0.0, -31.09611885894238, -10.954093880679661, 22.29074279861956,
                76.8500203385475)),
            "net_cf": (-0.7878958050096116, 884.5753987046298, (
                0.0, 31.09611885894238, 10.954093880679661, -22.29074279861956,
                -76.8500203385475)),
        },
        "result_states": {
            "pols_inception": (0.11529318086697805, 0.0008287964061313327, (
                0.0, 9.495462743353544e-05, 0.00015757698961567487, 0.0003719207567640775,
                0.0007938350259307262)),
            "pols_recovery": (0.04532883405975233, 0.0003152173188605653, (
                0.0, 3.990162281368316e-05, 6.381282534319456e-05, 0.00014954582173864678,
                0.0003152173188605653)),
            "pols_reactivation": (0.044335267230065256, 0.0003099418633367786, (
                0.0, 3.9516493922028385e-05, 6.21898895797351e-05, 0.00014606474070176335,
                0.0003099418633367786)),
            "pols_death": (0.06986488699617846, 0.0005238892896885129, (
                0.0, 5.3080744692387955e-05, 0.00010413497015352222, 0.00022108024003800045,
                0.0005238892896885129)),
            "pols_lapse": (0.5366932055312721, 0.0033959541314728505, (
                0.0, 0.0012905051008860577, 0.0010455759332105507, 0.0008191947677999742,
                0.0005771102557024713)),
            "inc_rate": (2.9155241664000004, 0.0274611024, (
                0.0, 0.0014867416, 0.003043028, 0.009141384800000001, 0.0274611024)),
            "recov_rate": (8.862000000000002, 0.25, (
                0.25, 0.008, 0.006, 0.006, 0.006)),
            "mort_rate": (1.2259192319999999, 0.009182826, (
                0.0, 0.000792128, 0.00179276, 0.004057413, 0.009182826)),
            "lapse_rate": (9.719999999999999, 0.04, (
                0.0, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (666000.0, 1500.0, (
                0.0, 1500.0, 1500.0, 1500.0, 1500.0)),
            "prem_gross_pp": (39357.75927672653, 88.64360197460933, (
                0.0, 88.64360197460933, 88.64360197460933, 88.64360197460933,
                88.64360197460933)),
            "prem_zahl_pp": (27550.431493708573, 62.05052138222652, (
                0.0, 62.05052138222652, 62.05052138222652, 62.05052138222652,
                62.05052138222652)),
        },
    },
    24: {"rows": 331, "months": (0, 82, 165, 247, 330),
        "result_cf": {
            "pols_if": (228.13278779052393, 1.0, (
                0.0, 0.8152342504433526, 0.7001627356431485, 0.5935719981397143,
                0.4789714166763611)),
            "pols_actv": (213.60434732754095, 1.0, (
                0.0, 0.8011180795129891, 0.6649194219965178, 0.5236600080120503,
                0.36225084633991006)),
            "pols_dis": (14.234160963945627, 0.1145707463254953, (
                0.0, 0.013728783197195341, 0.03450911332816503, 0.06857649290400473,
                0.1145707463254953)),
            "pols_runoff": (0.29427949903717726, 0.0021498240109550353, (
                0.0, 0.0003873877331676821, 0.0007342003184649153, 0.0013354972236586135,
                0.0021498240109550353)),
            "pols_prem": (215.01071325789528, 1.0, (
                0.0, 0.8029096153119323, 0.668349892417063, 0.5297615372862359,
                0.3722933676227537)),
            "premiums": (54520.8376932988, 758.4901270570408, (
                0.0, 608.9990161332672, 0.0, 401.8188957261703, 0.0)),
            "surplus_credit": (16356.251307989643, 227.54703811711227, (
                0.0, 182.6997048399802, 0.0, 120.5456687178511, 0.0)),
            "claims_bu_rente": (29669.555695416864, 248.1409772803365, (
                0.0, 25.940559316748622, 70.15402669151328, 145.16246415272295,
                248.1409772803365)),
            "claims_reintegration": (1192.425729989329, 8.764830236681831, (
                0.0, 1.5613592435565238, 2.971833791655213, 5.426987553639213,
                8.764830236681831)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (7237.349664426378, 2058.039201778833, (
                0.0, 56.032762827659084, 1.0502441034647227, 37.054058612564894,
                0.7184571250145417)),
            "claim_expenses": (363.83877049892897, 2.7288006454393785, (
                0.0, 0.41531113275084147, 0.9054953958063159, 1.7431370560556272,
                2.7075515409408717)),
            "liability_cf": (298.5834750223403, 1527.3163142556696, (
                -0.0, -342.3493187725719, 75.08159998243953, -91.8865796333365,
                260.33181618297374)),
            "net_cf": (-298.5834750223403, 1527.3163142556696, (
                0.0, 342.3493187725719, -75.08159998243953, 91.8865796333365,
                -260.33181618297374)),
        },
        "result_states": {
            "pols_inception": (0.25796734513423414, 0.0018963821457041912, (
                0.0, 0.0003342693889672545, 0.0006546765963666235, 0.0012217644072673682,
                0.0017842686903719901)),
            "pols_recovery": (0.09957577812923234, 0.0007222799195344853, (
                0.0, 0.00013117065863906633, 0.00024904008780003695, 0.0004501112449386694,
                0.0007222799195344853)),
            "pols_reactivation": (0.09729234117501256, 0.000712783252619558, (
                0.0, 0.00012805924360291974, 0.00024285302611142125, 0.0004422279547461029,
                0.000712783252619558)),
            "pols_death": (0.09689665610456347, 0.0008717166928805032, (
                0.0, 0.00011281016654001859, 0.00021239873978065298, 0.0004383693634101717,
                0.0008717166928805032)),
            "pols_lapse": (0.42561253319915016, 0.0033958076288907973, (
                0.0, 0.0013474267878495017, 0.0011182258599897624, 0.0008804787833970578,
                0.0006088892871931051)),
            "inc_rate": (5.83030342944, 0.05766831504, (
                0.0, 0.00500458896, 0.01177382304, 0.027699159600000002, 0.05766831504)),
            "recov_rate": (8.166, 0.25, (
                0.25, 0.014, 0.006, 0.006, 0.006)),
            "mort_rate": (1.160566008, 0.009182826, (
                0.0, 0.001495182, 0.002822232, 0.005327109, 0.009182826)),
            "lapse_rate": (7.32, 0.04, (
                0.0, 0.02, 0.02, 0.02, 0.02)),
            "bu_rente_pp": (648000.0, 2000.0, (
                0.0, 2000.0, 2000.0, 2000.0, 2000.0)),
            "prem_gross_pp": (81916.93372216041, 758.4901270570408, (
                0.0, 758.4901270570408, 0.0, 758.4901270570408, 0.0)),
            "prem_zahl_pp": (57341.853605512275, 530.9430889399285, (
                0.0, 530.9430889399285, 0.0, 530.9430889399285, 0.0)),
        },
    },
}
# END generated fingerprint: BU_DE_SEC
