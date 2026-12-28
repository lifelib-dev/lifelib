"""Sofort_DE_SEC: the Sofortrente in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: which contracts this product refuses, which months of which S points the
splice restates in force, and which cells count contracts.  Below them are the tests only
this product needs: the *Überschussrente* a contract has been granted and what today's scale
adds to it; the lives, one or both of which may be dead while a contract pays; the
instalments and the refund already behind it; the *Höchstrechnungszins* of its vintage; the
tariff, struck to S's last bit; its checks, each on the fault it is for, on a million
contracts; and C4, the compiled model against modelx, on the splice grid, at the contract's
extremes and where the caps bind (DELIB-SEC-PLAN.md §5, §6.8).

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
    Cases, SecTests, cached_args, cases, close, point, put, raised, reading, s_model,
    sec_model, spliced)
from de_sec_support import (
    _sofort_c4_also, compiled_case, compiled_mismatches, run_compiled, sweep)

SEC = "Sofort_DE_SEC"
FILE = "model_point_table_sec.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    omega = proj["omega_age"]
    t, k = 12 * omega + data["future_horizon_mth"] + 2, 12 * omega + 2
    return {"t": t, ("t", "life"): (t, 5), ("t", "timing"): (t, 5), ("t", "kind"): (t, 5),
            "k": k, ("k", "life"): (k, 3), "life": 3, ("y", "life"): (omega + 1, 3),
            ("x", "basis"): (2 * omega, 2), ("x", "table_sex", "basis"): (2 * omega, 3, 2),
            ("x", "table_sex", "life", "basis"): (2 * omega, 3, 3, 2)}


def _extremes():
    """The longest frames a contract can have, a life insured from birth: alone, with a
    refund, and as the second life of an annuitant in the last year of the table; each
    issued at the valuation date and 120 months after it."""
    table = CASES.committed()
    one = table.loc[[3]].assign(entry_age=0, birth_year=2025)
    two = table.loc[[4]].assign(entry_age=120, birth_year=1905, surv_age=0,
                                surv_birth_year=2025)
    rows = pd.concat([one, two, one.assign(duration_mth=-120),
                      two.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


def _each(column, values):
    """An edit of the model point table that writes ``values``, keyed by point, into
    ``column``."""
    def edit(table):
        for label, value in values.items():
            table = put(label, **{column: value})(table)
        return table
    return edit


def _first_order(column, factor):
    """An edit of a table of rates that multiplies its first-order rows, the tariff's."""
    return lambda t: t.assign(**{column: t[column].where(
        t["basis"] != "FIRST", (factor * t[column]).clip(upper=1.0))})


NUMBER, YEARS = "a number, 0 or more", "a whole number of years, 0 or more"
SHARE, CALENDAR = "a number from 0 to 1", "a whole number from 1800 to 2200"
STRUCK = " on a policy whose annuity the tariff strikes"
DATED = CALENDAR + ", or blank where the annuity is given"
JOINT = " on a policy with a second life"
SECOND_LIFE = ("surv_age", "surv_birth_year", "surv_sex", "lives_if_init_2")
NOTHING_LEFT = ("the loadings and the refund leave nothing of the Einmalbeitrag on the "
                "tariff basis, so no annuity can be struck")
GUAR, SURP = ("annuity_guar_pp", (0,)), ("annuity_surp_pp", (0,))

CASES = Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a contract in force (D7).
    refs={"expense_infl": 0.0},
    # Branches S's own points leave: an annual annuity in arrears behind an Aufschubzeit and
    # inside a guarantee; a quoted annuity; a guarantee beside a survivor's annuity, in
    # arrears; and a second life under the table's first age beside an annuitant whose age
    # runs past its last.
    variants={101: (1, {"policy_id": "SOF-V00101", "defer_years": 2, "payment_freq": 1,
                        "payment_timing": "arrears"}),
              102: (1, {"policy_id": "SOF-V00102", "annuity_pp_init": 380.0,
                        "surplus_form": "konstant", "payment_freq": 2}),
              103: (4, {"policy_id": "SOF-V00103", "guar_years": 8, "payment_freq": 2,
                        "payment_timing": "arrears", "sex": "F", "surv_sex": "M",
                        "surplus_form": "volldynamisch"}),
              104: (4, {"policy_id": "SOF-V00104", "entry_age": 80, "birth_year": 1945,
                        "surv_age": 45, "surv_birth_year": 1980, "payment_freq": 4})},
    splices=((1, 1), (1, 11), (1, 119), (1, 121), (3, 100), (3, 334), (4, 13), (5, 239),
             (5, 240), (6, 59), (6, 60), (6, 61), (7, 33), (8, 121), (9, 13), (10, 180),
             (101, 24), (101, 25), (101, 36), (101, 37), (102, 12), (103, 100), (104, 490),
             # the full grid's
             (1, 671), (2, 60), (2, 300), (3, 1), (3, 335), (4, 400), (5, 1), (6, 12),
             (6, 200), (7, 120), (8, 12), (8, 179), (9, 120), (9, 121), (11, 5), (11, 200),
             (12, 359), (12, 360), (13, 119), (14, 60), (101, 12), (101, 35), (101, 156),
             (102, 1), (103, 6), (103, 102), (104, 60), (104, 700)),
    futures=((1, 1), (4, 120), (9, 5), (11, 7), (101, 40), (6, 13), (102, 3), (103, 11)),
    full=frozenset({(1, 671), (2, 60), (2, 300), (3, 1), (3, 335), (4, 400), (5, 1),
                    (6, 12), (6, 200), (7, 120), (8, 12), (8, 179), (9, 120), (9, 121),
                    (11, 5), (11, 200), (12, 359), (12, 360), (13, 119), (14, 60),
                    (101, 12), (101, 35), (101, 156), (102, 1), (103, 6), (103, 102),
                    (104, 60), (104, 700), (6, -13), (102, -3), (103, -11)}),
    coded={"annuity_payments": ("ANNUITANT", "SURVIVOR"), "claims": ("GUARANTEE", "REFUND")}
    | dict.fromkeys(("age", "mort_rate", "mort_rate_mth", "lives_if", "lives_death",
                     "mort_rate_tariff", "mort_rate_tariff_mth"), (1, 2)),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at", "premiums",
        "annuity_payments", "claims", "expenses", "net_cf", "liability_cf"}),
    # duration_mth_init: S's own column is the month S opens at, 0 on all its points but
    # one, where a restated row's is the month it is restated at.  annuity_pp_init: 0 in S
    # where the tariff strikes the annuity, which a restated row carries.
    # check_equivalence_resid: what is left of the solve where the annuity is struck, up to
    # solve_tol times the annuity factor, and 0 on a restated row, whose annuity is given.
    splice_exempt=frozenset({"duration_mth_init", "annuity_pp_init",
                             "check_equivalence_resid"}),
    valuation_clock=("infl_factor",),
    held=(("expense_load_alpha", 0.05, (GUAR,)),
          ("expense_load_beta", 0.05, (GUAR,)),
          ("mix_male", 1.0, (GUAR,)),
          ("mort_table.csv", _first_order("mort_rate", 1.1), (GUAR,)),
          ("improvement_table.csv", _first_order("improve_rate", 0.5), (GUAR,)),
          ("surplus_scale_table.csv",
           lambda t: t.assign(surplus_init_pct=2.0 * t["surplus_init_pct"]), (SURP,))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "annuity_pp_init": (NUMBER, (-1.0,)),
        "surv_pct": (SHARE, (-0.1, 60.0)),
        "single_prem": ("a number above 0 on a policy not in force and on one with a "
                        "refund", (0.0, -1.0)),
        "entry_age": (YEARS, (-1,)),
        "entry_year": (DATED, (1799, 2201)),
        "birth_year": (CALENDAR, (1799, 2201)),
        "defer_years": (YEARS, (-1,)),
        "guar_years": (YEARS, (-1,)),
        "surv_age": (YEARS + "," + JOINT, (-1,)),
        "surv_birth_year": (CALENDAR + JOINT, (0, 1799, 2201)),
        "payment_freq": ("1, 2, 4 or 12", (0, 3, 13, 1.5)),
        "tariff_int_rate": ("a number from 0 to 0.2" + STRUCK, (-0.01, 0.25, 1.0)),
        "annuity_surp_pp_init": (NUMBER, (-1.0,)),
        "lives_if_init_1": (SHARE, (-0.1, 98.0)),
        "lives_if_init_2": (SHARE + JOINT, (-0.1, 63.0)),
    },
    read_on={"surv_age": (4, 18), "surv_birth_year": (5, 19), "lives_if_init_2": (18, 19)},
    text_columns=("surv_sex",),
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("in force without its annuity", put(16, annuity_pp_init=0.0),
         f"{FILE}: annuity_pp_init must be above 0 on a policy in force; it is not at "
         "point_id [16]"),
        *((f"{column} on new business", put(4, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [4]")
          for column in ("annuity_surp_pp_init", "lives_if_init_1", "lives_if_init_2")),
        *((case, put(20, duration_mth=mth, annuity_surp_pp_init=34.0),
           f"{FILE}: annuity_surp_pp_init must be 0 where the Rentenbezug has not begun "
           "before the valuation date; it is not at point_id [20]")
          for case, mth in (("a surplus annuity before Rentenbeginn", 30),
                            ("a surplus annuity on the day of Rentenbeginn", 60))),
        ("a surplus annuity without surplus", put(15, surplus_form="none"),
         f"{FILE}: annuity_surp_pp_init must be 0 where surplus_form is none; it is not at "
         "point_id [15]"),
        *((case, put(20, lives_if_init_1=0.0, **second),
           f"{FILE}: lives_if_init_1 must be above 0 where the Rentenbezug has not begun "
           "before the valuation date and no second life is alive; it is not at point_id "
           "[20]")
          for case, second in (
              ("a single life dead before Rentenbeginn", {"lives_if_init_2": 1.0}),
              ("two lives dead before Rentenbeginn", {
                  "surv_pct": 0.6, "surv_age": 60, "surv_birth_year": 1965}),
              # S pays a guarantee for a life that died before it began; in force that
              # death has ended the contract all the same (DELIB-SEC-PLAN.md §6.8).
              ("a life dead before the guarantee it bought", {
                  "refund_form": "none", "guar_years": 10}))),
        # A year either way is a birthday; two are another generation.
        ("an annuitant of another generation",
         _each("birth_year", {1: 1958, 2: 1959, 3: 1961, 7: 1962, 15: 1958, 16: 1959,
                              17: 1961, 21: 1962}),
         f"{FILE}: birth_year must be entry_year less entry_age, to within a year; it is "
         "not at point_id [1, 7, 15, 21]"),
        ("a year of entry that is none, on rows that may leave it blank",
         _each("entry_year", {15: 202, 16: "2O16", 17: 2010.5}),
         f"{FILE}: entry_year must be {DATED}; it is not at point_id [15, 16, 17]"),
        ("a second life of another generation",
         _each("surv_birth_year", {4: 1961, 5: 1954, 18: 1964, 19: 1957}),
         f"{FILE}: surv_birth_year must be entry_year less surv_age, to within a year; it "
         "is not at point_id [4, 19]"),
        ("a refund that leaves nothing for an annuity",
         put(3, tariff_int_rate=0.0025, entry_age=85, birth_year=1940),
         f"point_id 3: {NOTHING_LEFT}"),
        ("in force with a refund of nothing", put(17, single_prem=None),
         f"{FILE}: single_prem must be a number above 0 on a policy not in force and on "
         "one with a refund; it is not at point_id [17]"),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a second life of no sex", put(4, surv_sex=None),
         f"{FILE}: surv_sex must be M or F where surv_pct is above 0; it is not at "
         "point_id [4]"),
        ("a refund that is neither", put(5, refund_form="halb"),
         f"{FILE}: refund_form must be none or full; it is not at point_id [5]"),
        ("a timing that is neither", put(5, payment_timing="mid"),
         f"{FILE}: payment_timing must be advance or arrears; it is not at point_id [5]"),
        ("a surplus form with no row", put(5, surplus_form="flexibel"),
         "surplus_scale_table.csv has no row for the surplus_form of point_id [5]"),
    ),
    tables=(
        ("mortality without a rate column", "mort_table.csv",
         lambda t: t.drop(columns="mort_rate"), "mort_table.csv has no mort_rate column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality basis that is neither", "mort_table.csv", _cell("basis", "BEST", 6),
         "mort_table.csv: basis must be FIRST or SECOND; it is not on line [6]"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "U", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("mort_rate", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: mort_rate must be a number from 0 to 1; it is not on line [8]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages of FIRST, M must run from 50 to 120 without a gap or a "
         "repeat"),
        ("improvement without a rate column", "improvement_table.csv",
         lambda t: t.drop(columns="improve_rate"),
         "improvement_table.csv has no improve_rate column"),
        ("no improvement at all", "improvement_table.csv", lambda t: t.iloc[:0],
         "improvement_table.csv has no rows"),
        ("an improvement basis that is neither", "improvement_table.csv",
         _cell("basis", None, 3),
         "improvement_table.csv: basis must be FIRST or SECOND; it is not on line [3]"),
        ("an improvement age that is no whole number", "improvement_table.csv",
         _cell("age", 51.5, 3),
         "improvement_table.csv: age must be a whole number from 0 to 150; it is not on "
         "line [3]"),
        ("an improvement in per cent", "improvement_table.csv",
         _cell("improve_rate", 1.875, 4),
         "improvement_table.csv: improve_rate must be a number from -0.5 to 0.5; it is not "
         "on line [4]"),
        ("an age improved twice", "improvement_table.csv", _cell("age", 51, 2),
         "improvement_table.csv: the ages of FIRST must run from 50 to 120 without a gap "
         "or a repeat"),
        ("a scale without its share", "surplus_scale_table.csv",
         lambda t: t.drop(columns="surplus_init_pct"),
         "surplus_scale_table.csv has no surplus_init_pct column"),
        ("a surplus form twice", "surplus_scale_table.csv",
         lambda t: pd.concat([t, t.tail(1)]),
         "surplus_scale_table.csv: surplus_form must appear once; it does not at "
         "surplus_form ['volldynamisch']"),
        ("a share in per cent", "surplus_scale_table.csv",
         _cell("surplus_init_pct", 20.0, 3),
         "surplus_scale_table.csv: surplus_init_pct must be a number from 0 to 1; it is "
         "not at surplus_form ['konstant']"),
        ("a growth in per cent", "surplus_scale_table.csv", _cell("surplus_growth", 1.0, 4),
         "surplus_scale_table.csv: surplus_growth must be a number from -0.2 to 0.2; it is "
         "not at surplus_form ['teildynamisch']"),
    ),
    not_issued=(
        ("an annuitant past the table", 1, {"entry_age": 121, "birth_year": 1904},
         "entry_age 121 is not below omega_age, 121"),
        ("a second life past the table", 4, {"surv_age": 121, "surv_birth_year": 1904},
         "surv_age 121 is not below omega_age, 121"),
        ("a guarantee past every life", 1, {"guar_years": 122},
         "the Aufschubzeit and the guarantee run to policy month 1464, past the longest "
         "horizon, 1452"),
        ("an Aufschubzeit past every life", 6, {"defer_years": 122},
         "the Aufschubzeit and the guarantee run to policy month 1464, past the longest "
         "horizon, 1452"),
        ("in force past its frame", 15, {"duration_mth": 672},
         "duration_mth 672 is at or past the end of the contract, policy month 672"),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("expense_infl", 0.5, "expenses", [13]),
    # One of each: the guarantee, the refund and the second life issued now; in force in the
    # guarantee, on the refund's last instalment, on two lives and in the Aufschubzeit; and
    # one issued later.
    sampled=(1, 3, 4, 15, 17, 18, 20, 24),
    unread=(
        ("a blank second life on a single one, issued now", 1, {},
         dict.fromkeys(SECOND_LIFE)),
        ("a blank second life on a single one, in force", 15, {},
         dict.fromkeys(SECOND_LIFE)),
        ("anything for a second life on a single one", 15, {},
         {"surv_age": -1, "surv_birth_year": "-", "surv_sex": "-",
          "lives_if_init_2": 98.0}),
        ("what struck an annuity in force without a refund", 15, {},
         {"single_prem": None, "tariff_int_rate": None, "entry_year": None}),
        ("the tariff of an annuity in force with a refund", 17, {},
         {"tariff_int_rate": 1.75, "entry_year": None}),
        ("the tariff of a quoted annuity", 2, {"annuity_pp_init": 380.0},
         {"tariff_int_rate": None, "entry_year": None}),
    ),
    checked={"check_refund_run_off": 3},
    past="the end of the contract",
)


@pytest.fixture(autouse=True)
def splice_released(request):
    """Release the splice's rows after each test that read them.  A row compared whole
    holds some 45 MB, the splice has seventy-seven, and no test reads another's."""
    rows = (request.getfixturevalue("spliced").sec.Projection
            if "spliced" in request.fixturenames else None)
    yield
    if rows is not None:
        rows.clear_items()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


@pytest.fixture
def edited(tmp_path):
    """``edited(edit, refs=None, edits=None)``: the model on a copy of the inputs whose
    model point table is ``edit`` of the committed one, closed after the test."""
    opened = []

    def read(edit=lambda table: table, refs=None, edits=None):
        folder = CASES.inputs(tmp_path / str(len(opened)), edit(CASES.committed()), edits)
        opened.append(reading(folder, "edited", refs))
        return opened[-1].__enter__()
    yield read
    for model in opened:
        model.__exit__(None, None, None)


def _scale(**values):
    """An edit of the surplus scale that sets ``column=value`` on every form."""
    return {"surplus_scale_table.csv": lambda t: t.assign(**values)}


# ---------------------------------------------------------------------------
# The Ueberschussrente: what has been granted, and what is declared next


def test_a_grant_holds_to_the_anniversary_and_then_steps_by_today_s_growth(edited):
    """What a contract in force has been granted is history; what is declared next is
    today's.

    Point 15 is the anchor thirty months in.  Granted 50 a month, where today's scale would
    have given 37.00, it is paid 50 to the end of the policy year under way and steps by
    today's growth from its third anniversary, ``t = 6``, on.  A new scale, a share of 30 %
    and a growth of 3 %, moves nothing before that anniversary, and its share nothing ever.
    """
    grant = put(15, annuity_surp_pp_init=50.0)
    for edits, growth in ((None, 0.01),
                          (_scale(surplus_init_pct=0.3, surplus_growth=0.03), 0.03)):
        p = point(edited(grant, edits=edits), 15)
        assert p.duration_mth(6) == 36
        for t in range(p.proj_len()):
            years = (30 + t) // 12 - 2
            assert p.annuity_surp_pp(t) == 50.0 * (1.0 + growth) ** years, t
        assert p.annuity_surp_pp(5) == 50.0 < p.annuity_surp_pp(6)
        assert p.annuity_payments(0, p.ANNUITANT) + p.claims(0, p.GUARANTEE) == (
            pytest.approx(362.66582416839447 + 50.0, rel=1e-14))
        assert p.check_annuity_roll_fwd()


@pytest.mark.parametrize("mth, first_step", ((119, 1), (120, 0), (121, 11), (132, 0)))
def test_an_anniversary_on_the_valuation_date_is_month_0_s(edited, mth, first_step):
    """The step of an anniversary that falls on the date is still to come, and the step of
    one two weeks before it, ``duration_mth`` 121, is behind the contract."""
    p = point(edited(put(16, duration_mth=mth, annuity_surp_pp_init=40.0)), 16)
    steps = [t for t in range(24)
             if p.annuity_surp_pp(t) > (p.annuity_surp_pp(t - 1) if t else 40.0)]
    assert steps == [first_step, first_step + 12]
    assert p.annuity_surp_pp(first_step) == 40.0 * 1.01
    assert p.check_annuity_roll_fwd()


def test_a_grant_of_nothing_stays_nothing_and_any_other_grows(edited):
    """The *volldynamische* form opens at nothing on today's scale.  A contract on it that
    was granted 12.50 goes on from there; and one of a form that opens at a share, but was
    granted nothing when it began, is granted nothing now."""
    def edit(table):
        table = put(15, surplus_form="volldynamisch", annuity_surp_pp_init=12.5)(table)
        return put(16, annuity_surp_pp_init=0.0)(table)
    model = edited(edit)
    p, q = point(model, 15), point(model, 16)
    assert p.surplus_init_pct() == 0.0 and q.surplus_init_pct() == 0.1
    assert p.annuity_surp_pp(6) == 12.5 * 1.02
    assert all(q.annuity_surp_pp(t) == 0.0 for t in range(q.proj_len()))
    assert p.check_annuity_roll_fwd() and q.check_annuity_roll_fwd()


def test_a_contract_whose_rentenbezug_has_not_begun_takes_today_s_share(edited):
    """The opening share is granted at *Rentenbeginn*, on the scale of that day.

    Point 20 is five years deferred and thirty months in, here on a form with a share.
    Valued on the date the *Rentenbezug* begins, or before it, it is granted today's 10 %;
    valued a month after, it brings what it was granted.
    """
    for mth, grant in ((30, 0.0), (60, 0.0), (61, 29.0)):
        p = point(edited(put(20, duration_mth=mth, surplus_form="teildynamisch",
                             annuity_surp_pp_init=grant)), 20)
        begin = max(60 - mth, 0)
        want = 29.0 if grant else 0.1 * p.annuity_guar_pp(0)
        assert [p.annuity_surp_pp(t) for t in range(begin)] == [0.0] * begin
        assert p.annuity_surp_pp(begin) == pytest.approx(want, rel=1e-15), mth
        assert p.annuity_surp_pp(72 - mth) == pytest.approx(1.01 * want, rel=1e-15), mth
        assert p.check_annuity_roll_fwd()


def test_a_grant_reaches_the_first_instalment_of_a_contract_in_arrears(edited):
    """An annuity in arrears is granted its surplus at *Rentenbeginn* and paid it at the end
    of its first period.

    Here the anchor is paid once a year in arrears and valued five months in: its first
    instalment, at policy month 12 and ``t = 7``, carries the 45 a year it was granted,
    stepped at the first anniversary, whatever share today's scale gives.
    """
    edit = put(15, duration_mth=5, payment_freq=1, payment_timing="arrears",
               annuity_pp_init=4300.0, annuity_surp_pp_init=45.0)
    for edits in (None, _scale(surplus_init_pct=0.4)):
        p = point(edited(edit, edits=edits), 15)
        assert [t for t in range(30) if p.is_payment_mth(t)] == [7, 19]
        assert [p.annuity_surp_pp(t) for t in range(7)] == [0.0] * 7
        assert p.annuity_surp_pp(7) == pytest.approx(45.0 * 1.01, rel=1e-15)
        assert p.annuity_surp_pp(19) == pytest.approx(45.0 * 1.01 ** 2, rel=1e-15)
        assert p.check_annuity_roll_fwd()


@pytest.mark.parametrize("count", (1.0, 1e6), ids=("one", "a-million"))
def test_a_scale_that_takes_a_grant_back_fails_the_ratchet(edited, count):
    """A growth below 0 lowers an annuity in payment, which the *Bonusrente* mechanic does
    not allow: the check says so in force as at issue, and of a million contracts as of one.

    Point 16 at policy month 660, its last anniversary, takes the step in month 0 and no
    other, so that only the annuity it was paid before the valuation date can show it.
    """
    model = edited(lambda table: put(16, duration_mth=660)(table).assign(
        policy_count=count), edits=_scale(surplus_growth=-0.1))
    for label in (1, 15, 16):
        p = point(model, label)
        assert not p.check_annuity_roll_fwd(), label
        assert all(abs(p.check_annuity_roll_fwd_resid(t)) < 1e-9 for t in range(12))
    assert p.annuity_pp(0) < p.annuity_pp_init() + p.annuity_surp_pp_init()
    assert {p.annuity_pp(t) for t in range(p.proj_len())} == {p.annuity_pp(0)}


# ---------------------------------------------------------------------------
# The lives


def test_a_guarantee_runs_on_with_the_annuitant_dead(edited):
    """The *Rentengarantiezeit* pays with nobody alive, in full and to its end.

    Point 15, thirty months into a ten-year guarantee, its annuitant dead at the valuation
    date: the beneficiaries are paid ninety instalments, nothing goes to a living payee, and
    from policy month 120 the contract owes nothing and costs nothing.

    The guarantee's months run from the first instalment's, as in S.  Paid once a year in
    arrears and valued five months in, the same contract counts for nothing until ``t = 7``,
    though its guarantee is owed, and in full from there.
    """
    p = point(edited(put(15, lives_if_init_1=0.0)), 15)
    n = p.proj_len()
    paid = [p.claims(t, p.GUARANTEE) for t in range(n)]
    assert paid == [p.annuity_pp(t) for t in range(90)] + [0.0] * (n - 90)
    assert all(p.annuity_payments(t, p.ALL) == 0.0 for t in range(n))
    assert [p.pols_if(t) for t in (0, 89, 90, n - 1)] == [1.0, 1.0, 0.0, 0.0]
    assert [p.expenses(t) for t in (0, 89)] == pytest.approx(
        [5.0 + 1.5, (5.0 + 1.5) * 1.015 ** 7], rel=1e-14)
    assert p.expenses(90) == 0.0
    assert p.check_payment_factor() and p.check_guarantee_certain() and p.check_net_cf()
    q = point(edited(put(15, lives_if_init_1=0.0, duration_mth=5, payment_freq=1,
                         payment_timing="arrears")), 15)
    assert [q.pols_if(t) for t in (0, 6, 7, 126, 127)] == [0.0, 0.0, 1.0, 1.0, 0.0]
    assert q.expenses(6) == 0.0 and q.claims(7, q.GUARANTEE) == q.annuity_pp(7) > 0.0


def test_a_survivor_is_paid_from_the_valuation_date_on(edited):
    """The *Hinterbliebenenrente* in payment: the annuitant dead, the second life alive.

    Point 18 pays 60 % of the instalment to the second life for as long as it lives, and
    the payment run costs 60 % of what a whole one costs, as in S.  With the annuitant alive
    and the second life dead it is a single life's annuity, and with both dead it owes
    nothing: a frame of zeros, not a refusal.
    """
    row = CASES.committed().loc[18]
    whole = row["annuity_pp_init"] + row["annuity_surp_pp_init"] * 1.01
    for first, second, want in ((0.0, 1.0, 0.6 * whole), (1.0, 0.0, whole),
                                (0.0, 0.0, 0.0), (1.0, 1.0, whole)):
        p = point(edited(put(18, lives_if_init_1=first, lives_if_init_2=second)), 18)
        kinds = [p.annuity_payments(0, kind) for kind in (p.ANNUITANT, p.SURVIVOR)]
        assert sum(kinds) == pytest.approx(want, rel=1e-14), (first, second)
        assert (kinds[1] > 0.0) == (first == 0.0 and second == 1.0)
        assert p.pols_if(0) == float(first + second > 0.0)
        assert p.expenses(0) == pytest.approx(5.0 * p.pols_if(0) + 1.5 * want / whole)
        assert p.lives_if(1, 2) == second * (1.0 - p.mort_rate_mth(0, 2))
        if first + second == 0.0:
            assert (p.result_cf() == 0.0).all().all()
        assert p.check_lives_roll_fwd() and p.check_payment_factor() and p.check_net_cf()


def test_a_survivor_of_the_aufschubzeit_is_paid_from_rentenbeginn(edited):
    """An annuitant who died in the *Aufschubzeit* leaves the contract on the books while
    the second life is alive, whose annuity begins at *Rentenbeginn*.  With no life alive
    the contract ended, and ``Data`` refuses it."""
    p = point(edited(put(20, lives_if_init_1=0.0, lives_if_init_2=1.0, surv_pct=0.6,
                         surv_age=60, surv_birth_year=1965, surv_sex="F")), 20)
    paid = p.result_cf()["annuity_payments"]
    assert (paid.iloc[:30] == 0.0).all() and p.annuity_payments(30, p.ANNUITANT) == 0.0
    assert paid.iloc[30] == pytest.approx(
        0.6 * p.annuity_guar_pp(30) * p.lives_if(30, 2), rel=1e-14)
    assert p.claims(0, p.REFUND) == 0.0 and p.pols_if(0) == 1.0
    assert p.check_net_cf() and p.check_payment_factor()


def test_a_group_on_two_lives_is_a_row_for_each_state_of_its_lives(edited):
    """The deaths of a group are in its shares or in its count, and the shares of two lives
    are multiplied as independent.

    Of 100 contracts like point 18's that still owe something, 40 have both lives alive, 20
    the annuitant alone and 40 the second life alone: three rows, paid 84 whole instalments
    in month 0.  One row of 100 with the shares 0.6 and 0.8 is another group, 100 contracts
    concluded, eight of them ended, and is paid 79.2.
    """
    states = ((40.0, 1.0, 1.0), (20.0, 1.0, 0.0), (40.0, 0.0, 1.0), (100.0, 0.6, 0.8))
    rows = [CASES.committed().loc[[18]].assign(
        policy_count=count, lives_if_init_1=first, lives_if_init_2=second)
        for count, first, second in states]
    model = edited(lambda _: pd.concat(rows).set_axis(
        pd.RangeIndex(1, 5, name="point_id")))
    points = [point(model, label) for label in range(1, 5)]
    paid = [p.annuity_payments(0, p.ALL) for p in points]
    whole = points[0].annuity_pp(0)
    assert sum(paid[:3]) == pytest.approx(84.0 * whole, rel=1e-14)
    assert paid[3] == pytest.approx(79.2 * whole, rel=1e-14)
    assert (round(sum(paid[:3])), round(paid[3])) == (30128, 28406)
    assert [p.pols_if(0) for p in points] == pytest.approx([40.0, 20.0, 40.0, 92.0])


def test_a_guarantee_behind_an_aufschubzeit_is_paid_as_s_pays_it(edited):
    """An instalment of the guarantee is paid whoever is alive, for an annuitant who died in
    the *Aufschubzeit* too: S's result, which the splice holds on variant 101.

    No shipped point has both.  Point 6 with ten years of guarantee in place of its refund
    pays 6,184 of guarantee claims, 2,513 of them for annuitants dead by *Rentenbeginn*.
    """
    p = point(edited(put(6, guar_years=10, refund_form="none")), 6)
    paid = [p.claims(t, p.GUARANTEE) for t in range(p.proj_len())]
    assert [t for t, claim in enumerate(paid) if claim > 0.0] == list(range(60, 180))
    dead = 1.0 - p.lives_if(60, 1)
    assert paid[60] == pytest.approx(dead * p.annuity_pp(60), rel=1e-14)
    never = dead * sum(p.annuity_pp(t) for t in range(60, 180))
    assert (round(sum(paid)), round(never)) == (6184, 2513)


# ---------------------------------------------------------------------------
# What is behind a contract at the valuation date


def test_an_instalment_due_before_the_valuation_date_is_not_paid_again(edited):
    """``duration_mth`` counts the policy months begun, so month 0 holds the first event
    that is not behind the contract.

    An annuity paid once a year: on its tenth anniversary, 120, that anniversary's
    instalment is month 0's; two weeks after it, 121, the next falls at ``t = 11``; a month
    before it, 119, at ``t = 1``.  A contract concluded two weeks before the date, 1, brings
    neither its *Einmalbeitrag* nor its acquisition cost.
    """
    for mth, due in ((119, 1), (120, 0), (121, 11), (1, 11)):
        p = point(edited(put(15, duration_mth=mth, payment_freq=1)), 15)
        flows = p.result_cf()
        assert [t for t in range(20) if p.is_payment_mth(t)][0] == due, mth
        paid = flows["annuity_payments"] + flows["claims_guarantee"]
        assert (paid.iloc[:due] == 0.0).all() and paid.iloc[due] > 0.0
        assert (flows["premiums"] == 0.0).all()
        assert p.expenses(0) <= 5.0 + 1.5


def test_nothing_is_paid_and_no_life_counted_before_the_valuation_date(sec_model):
    """The past of a contract in force is not projected again, by kind, by timing or by
    life: at ``t = -1`` and in the month it was issued in."""
    for label in (10, 15, 17, 18, 20, 24):
        p = point(sec_model, label)
        for t in (-1, min(-1, -p.duration_mth_init())):
            values = [p.annuity_payments(t, kind) for kind in (p.ANNUITANT, p.SURVIVOR)]
            values += [p.claims(t, kind) for kind in (p.GUARANTEE, p.REFUND)]
            values += [p.pols_if_at(t, timing) for timing in (p.BEF_NB, p.BEF_DECR)]
            values += [p.lives_if(t, life) for life in (1, 2)]
            values += [p.annuity_guar_pp(t), p.annuity_surp_pp(t), p.refund_pp(t),
                       p.cum_annuity_guar_pp(t), p.payment_factor(t)]
            assert values == [0.0] * len(values), (label, t)


def test_the_instalments_already_paid_follow_from_the_calendar(sec_model, s_model, edited):
    """The refund opens on the guaranteed annuity times the instalments fallen due, which is
    S's running total: 334 instalments of 298.83 on point 17, whose refund is an instalment
    from its end.  A contract whose instalments came to its *Einmalbeitrag* before the
    valuation date has no refund left, and its checks close.
    """
    p, s = point(sec_model, 17), projection(s_model, 3)
    assert p.instalments_paid_pm(333) == 334
    for t in range(3):
        assert close(p.cum_annuity_guar_pp(t), s.cum_annuity_guar_pp(333 + t), 1e-12)
        assert close(p.refund_pp(t), s.refund_pp(333 + t), 1e-9), t
    assert p.refund_pp(0) > 0.0 == p.refund_pp(1)
    q = point(edited(put(17, annuity_pp_init=400.0)), 17)
    assert q.cum_annuity_guar_pp(0) == 334 * 400.0
    assert all(q.refund_pp(t) == q.claims(t, q.REFUND) == 0.0 for t in range(q.proj_len()))
    assert q.check_refund_run_off() and q.check_net_cf()


def test_a_changed_annuity_is_entered_by_the_refund_still_owed(edited):
    """The guaranteed annuity is the one the contract was written at, § 163 VVG apart.
    Where that changed it, the refund runs off from what is owed if ``single_prem`` is that
    plus the annuity as it now stands times the instalments behind the contract.

    Point 17's contract 200 months in, paid its own annuity for 150 of them and 250 since.
    """
    owed = 100000.0 - 150 * CASES.committed().loc[17, "annuity_pp_init"] - 50 * 250.0
    p = point(edited(put(17, duration_mth=200, annuity_pp_init=250.0,
                         single_prem=owed + 200 * 250.0)), 17)
    last = math.ceil(owed / 250.0) - 1
    assert p.refund_pp(0) == pytest.approx(owed - 250.0, rel=1e-12)
    assert p.refund_pp(last - 1) > 0.0 and p.refund_pp(last) == 0.0
    assert p.check_refund_run_off() and p.check_net_cf()


def test_a_refund_the_frame_does_not_exhaust_is_no_fault(edited):
    """An annuity too small to repay the *Einmalbeitrag* before the contract's frame ends
    still owes a refund after its last instalment, and its check closes.

    At 0.25 %, the cap of 2022 to 2024, a life of 76 is struck an annuity whose refund takes
    637 instalments to run off, and its frame has 540: concluded now, and two years in.
    """
    low = {"tariff_int_rate": 0.0025, "entry_age": 76, "birth_year": 1949}
    issued = point(edited(put(3, **low)), 3)
    annuity = issued.annuity_guar_pp(0)
    held = point(edited(put(17, **low, duration_mth=24, lives_if_init_1=1.0,
                            annuity_pp_init=annuity)), 17)
    assert (math.ceil(100000.0 / annuity), issued.proj_len()) == (637, 540)
    for p in (issued, held):
        last = p.proj_len() - 1
        assert p.refund_pp(last) == pytest.approx(100000.0 - 540 * annuity, rel=1e-12)
        assert p.check_refund_run_off() and p.check_net_cf() and p.check_equivalence()


# ---------------------------------------------------------------------------
# The vintage of a contract


def test_a_contract_is_held_to_the_cap_of_its_own_vintage(edited, sec_model):
    """The *Höchstrechnungszins* is the one in force at *Vertragsbeginn*, whatever the
    valuation date, and a tariff above it fails its check.

    A contract whose annuity is given and whose year the file has no band for, one of 1985,
    is held to no cap, and does not stop its neighbours' check; nor is one that leaves the
    rate and the year blank.  A tariff struck today in such a year is refused by the check,
    which alone reads the file, and by no cash flow.
    """
    for label, cap in {1: 0.01, 10: 0.0175, 13: 0.0025, 23: 0.0175}.items():
        p = point(sec_model, label)
        assert p.max_tariff_int_rate() == cap and p.check_tariff_int_rate()
    def edit(table):
        table = put(10, entry_year=1985, birth_year=1920, tariff_int_rate=0.03)(table)
        table = put(15, entry_year=None, tariff_int_rate=None)(table)
        return put(1, tariff_int_rate=0.0101)(table)
    model = edited(edit)
    for label in (10, 15):
        p = point(model, label)
        assert p.max_tariff_int_rate() == math.inf and p.check_tariff_int_rate()
    assert not point(model, 1).check_tariff_int_rate()
    for label, year in ((1, 1986), (24, 2150)):
        model = edited(put(label, entry_year=year, birth_year=year - 65), edits={
            "hoechstrechnungszins_table.csv": _cell("year_to", 2100, 11)})
        assert raised(point(model, 1).check_tariff_int_rate) == (
            "ValueError: hoechstrechnungszins_table.csv has no band for the entry_year of "
            f"point_id [{label}]")
        assert point(model, 1).result_cf()["premiums"].iloc[0] == 100000.0


def test_a_rate_is_held_to_its_cap_wherever_a_row_gives_it(edited):
    """No cash flow asks a contract in force for its *Rechnungszins*, and one that is given
    is not made 0 for being no rate: 1.75, written for 1.75 %, is above the cap as 0.09 is,
    and a text is within none.  Only a blank has nothing to hold."""
    rates = {10: 0.0175, 15: None, 16: 0.0101, 18: 0.09, 19: 1.75, 21: "1,75 %", 22: 0.01}
    model = edited(_each("tariff_int_rate", rates))
    assert {label: point(model, label).check_tariff_int_rate() for label in rates} == {
        10: True, 15: True, 16: False, 18: False, 19: False, 21: False, 22: True}
    assert [point(model, label).tariff_int_rate() for label in (15, 19)] == [0.0, 1.75]
    assert all(point(model, label).check_net_cf() for label in rates)


def test_a_row_without_its_year_of_entry_is_taken_at_its_year_of_birth(edited):
    """The year a contract in force was concluded in is not asked for, and without it there
    is nothing for the year of birth to contradict."""
    p = point(edited(put(16, entry_year=None, birth_year=1950)), 16)
    assert (p.entry_year(), p.birth_year(1), p.age(0, 1)) == (0, 1950, 75)
    assert p.check_net_cf() and p.check_lives_roll_fwd()


@pytest.mark.parametrize("edit, message", (
    (lambda t: t.drop(columns="max_rate"), " has no max_rate column"),
    (lambda t: t.iloc[:0], " has no rows"),
    (_cell("year_from", 1987.5), ": year_from must be a whole number from 0 to 9999; it is "
                                 "not on line [2]"),
    (_cell("year_to", 1986), ": year_to must be a whole number from year_from to 9999; it "
                             "is not on line [2]"),
    (_cell("max_rate", 3.5), ": max_rate must be a number from 0 to 1; it is not on line "
                             "[2]"),
    (_cell("year_from", 1997, 3), ": a band must begin in the year after the band before "
                                  "it; it does not on line [3]"),
), ids=("no column", "no rows", "half a year", "a band that ends first", "per cent",
        "a gap"))
def test_a_history_of_caps_that_does_not_run_is_refused(edited, edit, message):
    """The *Höchstrechnungszins* history is checked whole; only its own check reads it."""
    p = point(edited(edits={"hoechstrechnungszins_table.csv": edit}), 1)
    assert raised(p.check_tariff_int_rate) == (
        f"ValueError: hoechstrechnungszins_table.csv{message}")
    assert p.check_net_cf()


# ---------------------------------------------------------------------------
# The tariff


def test_the_tariff_is_struck_to_s_s_last_bit(spliced):
    """The bisection ends on the bits of S's: the same sums in the same order.

    1e-9 of the annuity would hide a root found by another path.  C4 then holds the compiled
    model to these bits.
    """
    for policy, s_point in spliced.ids.items():
        s = spliced.s_point(s_point)
        p = point(spliced.sec, spliced.label("twin", s_point, None))
        for cell in ("annuity_factor", "annuity_pp_derived", "refund_pv"):
            assert p.cells[cell]().hex() == s.cells[cell]().hex(), (policy, cell)


def test_the_generational_surface_is_s_s_at_every_key(spliced):
    """``mort_rate_gen`` takes the life where S's takes its cohort, so T1 leaves it: every
    rate S read, at the age, sex and basis it read it, is the same number here."""
    compared = 0
    for policy, s_point in spliced.ids.items():
        s = spliced.s_point(s_point)
        p = point(spliced.sec, spliced.label("twin", s_point, None))
        sexes = {"M": p.M, "F": p.F, "U": p.U}
        bases = {"FIRST": p.FIRST, "SECOND": p.SECOND}
        for x, table_sex, cohort, basis in cached_args(s.cells["mort_rate_gen"]):
            lives = [life for life in (1, 2)
                     if (life == 1 or p.surv_pct() > 0.0) and p.birth_year(life) == cohort]
            assert lives, (policy, cohort)
            for life in lives:
                got = p.mort_rate_gen(x, sexes[table_sex], life, bases[basis])
                assert got == s.mort_rate_gen(x, table_sex, cohort, basis), (policy, x)
                compared += 1
    assert compared > 1000


def test_a_life_under_the_table_reads_its_first_age(spliced):
    """The table begins at 50: a second life of 45 reads the rate of 50 for five years, as S
    reads it, and the annuitant beside it the closing rate past 120."""
    p = point(spliced.sec, spliced.label("twin", 104, None))
    assert [p.age(t, 2) for t in (0, 59, 60)] == [45, 49, 50]
    first = p.mort_rate_at_age(50, p.F, p.SECOND)
    assert [p.mort_rate_at_age(x, p.F, p.SECOND) for x in (0, 45, 49)] == [first] * 3
    last = p.proj_len() - 1
    assert p.age(last, 1) == 155 and p.mort_rate(last, 1) == 1.0


def test_an_annuity_cannot_be_struck_on_no_instalment(edited):
    """An *Aufschubzeit* past every survivor leaves nothing to strike an annuity on: what
    reads the annuity is refused by name, where S divides by zero.

    The cash flows read none before an instalment falls due, and are S's: a premium, its
    costs and no payment.  Quoted, or in force, the annuity is given and nothing is refused.
    """
    p = point(edited(put(2, defer_years=60)), 2)
    for cell in ("annuity_pp_derived", "result_pols", "check_equivalence",
                 "check_annuity_roll_fwd"):
        assert raised(p.cells[cell]) == (
            "ValueError: point_id 2: no instalment is ever paid on the tariff basis, so no "
            "annuity can be struck"), cell
    totals = p.result_cf().sum()
    assert (totals["premiums"], totals["annuity_payments"]) == (100000.0, 0.0)
    assert totals["net_cf"] == pytest.approx(96286.75382944431, rel=1e-12)
    for given in ({}, {"duration_mth": 7, "lives_if_init_1": 1.0}):
        q = point(edited(put(2, defer_years=60, annuity_pp_init=300.0, **given)), 2)
        assert (q.result_cf()["annuity_payments"] == 0.0).all()
        assert q.result_pols()["pols_if"].iloc[0] == 1.0
        assert q.check_equivalence() and q.check_annuity_roll_fwd()


def test_an_annuity_is_not_struck_where_the_refund_leaves_nothing(edited):
    """The loadings and the refund of the whole *Einmalbeitrag* can cost all of it: at a
    *Rechnungszins* of 0.25 % an annuitant of 85 is left nothing, and S strikes an annuity
    of 0.

    Refused by name, by the cash flows too, whose first instalment falls due in month 0.  A
    life of 80 is left something, and its equivalence holds.  A loading that takes the
    premium whole leaves nothing without a refund; and an annuity that is given is not
    struck.
    """
    def old(age, **values):
        return put(3, tariff_int_rate=0.0025, entry_age=age, birth_year=2025 - age,
                   **values)
    p = point(edited(old(85)), 3)
    for cell in ("result_cf", "result_pols", "check_equivalence", "refund_pv"):
        assert raised(p.cells[cell]) == f"ValueError: point_id 3: {NOTHING_LEFT}", cell
    q = point(edited(old(80)), 3)
    assert q.annuity_guar_pp(0) > 1.0 and q.check_equivalence()
    whole = edited(refs={"expense_load_alpha": 1.0})
    assert raised(point(whole, 2).result_cf) == f"ValueError: point_id 2: {NOTHING_LEFT}"
    for given in ({}, {"duration_mth": 7, "lives_if_init_1": 1.0}):
        r = point(edited(old(85, annuity_pp_init=300.0, **given)), 3)
        assert r.result_cf()["annuity_payments"].iloc[0] > 0.0 and r.check_equivalence()


LATE = {"mort_base_year": 2200.0}
IMPROVED = {"improvement_table.csv": lambda t: t.assign(
    improve_rate=t["improve_rate"].clip(lower=0.02))}
"""A generational surface that binds the cap: improved 2 % a year or more at every age, and
read a lifetime and more before its base year."""


def test_mortality_is_capped_at_1(edited):
    """A rate improved backwards from its base year is capped at certain death, which the
    shipped surface never meets, and the checks close: here from an age of 80 or so on."""
    model = edited(refs=LATE, edits=IMPROVED)
    for label in (1, 4, 15, 18):
        p = point(model, label)
        raw = [p.mort_rate_at_age(x, p.M, p.SECOND)
               * (1.0 - p.improve_rate_at_age(x, p.SECOND))
               ** (p.birth_year(1) + x - 2200.0) for x in range(65, 121)]
        capped = [p.mort_rate_gen(x, p.M, 1, p.SECOND) for x in range(65, 121)]
        assert max(raw) > 2.0 and capped == [min(q, 1.0) for q in raw]
        assert min(capped) < 1.0
        assert p.check_lives_roll_fwd() and p.check_payment_factor() and p.check_net_cf()


# ---------------------------------------------------------------------------
# The expenses


def test_inflation_reaches_the_maintenance_and_the_payment_run_alone(edited):
    """A contract concluded three years on costs today's euros to acquire, and inflated ones
    to keep and to pay from its first month on."""
    p = point(edited(put(24, duration_mth=-36)), 24)
    assert p.expenses(36) == pytest.approx(
        0.02 * 100000.0 + 200.0 + (60.0 / 12.0 + 1.5) * 1.015 ** 3, rel=1e-14)
    assert p.expenses(48) == pytest.approx(
        (60.0 / 12.0 + 1.5) * 1.015 ** 4 * p.lives_if(48, 1), rel=1e-14)


# ---------------------------------------------------------------------------
# The checks, on a million contracts


def test_the_checks_close_on_a_million_contracts_without_their_premium(edited):
    """The *Einmalbeitrag* of a contract in force may be blank where it has no refund, and
    is then no scale to hold a flow to: every check of every point in force closes on a
    million contracts without it."""
    def edit(table):
        table = table[table["duration_mth"] > 0].assign(policy_count=1e6)
        return table.assign(single_prem=table["single_prem"].where(
            table["refund_form"] == "full"))
    model = edited(edit)
    assert (model.Data.single_prem() == 0.0).sum() == 8
    for key in point_keys(model):
        p = projection(model, key)
        failed = [name for name, value in sweep(p).items()
                  if name.startswith("check_") and value is not True]
        assert not failed, (p.point_id(), failed)


_ON_TOP = ("annuity_payments", "\n            * (1.0 - certain_floor(t))", "")
_NET_OF_ALL = ("refund_pp", "- cum_annuity_guar_pp(t), 0.0)",
               "- 1.1 * cum_annuity_guar_pp(t), 0.0)")
_PAID = "instalments_paid_pm(duration_mth(t))"
_FAULTS = (
    # The statement leaves out the refund; a survivor is paid beside the beneficiaries.
    ("check_net_cf", 17, "liability_cf", "claims(t, ALL) + expenses(t)  #",
     "claims(t, GUARANTEE) + expenses(t)  #"),
    ("check_net_cf", 19, *_ON_TOP),
    # The same survivor; the beneficiaries are paid beside a living annuitant.
    ("check_payment_factor", 19, *_ON_TOP),
    ("check_payment_factor", 15, "claims", "* (1.0 - lives_if(t, 1))", "* 1.0"),
    # A guaranteed instalment is decremented for survival.
    ("check_guarantee_certain", 16, "payment_factor", "max(la, g)", "la"),
    # A life dies at the rate of the month after; its deaths are counted a month late.
    ("check_lives_roll_fwd", 18, "lives_if", "mort_rate_mth(t - 1, life)",
     "mort_rate_mth(t, life)"),
    ("check_lives_roll_fwd", 18, "lives_death",
     "lives_if(t, life) - lives_if(t + 1, life)",
     "lives_if(t + 1, life) - lives_if(t + 2, life)"),
    # The Ueberschussrente never steps.
    ("check_annuity_roll_fwd", 15, "annuity_surp_pp",
     "duration(t) - (duration_mth_init() - 1) // 12", "0"),
    # The refund is net of the surplus too, where it is exhausted and where the frame ends
    # before it is; it opens an instalment short, and one over.
    ("check_refund_run_off", 3, *_NET_OF_ALL), ("check_refund_run_off", 24, *_NET_OF_ALL),
    ("check_refund_run_off", 17, "cum_annuity_guar_pp", _PAID, f"({_PAID} - 1)"),
    ("check_refund_run_off", 17, "cum_annuity_guar_pp", _PAID, f"({_PAID} + 1)"),
    # The tariff forgets its running loading, without a refund and with one.
    ("check_equivalence", 1, "annuity_pp_derived", "1.0 + expense_load_beta", "1.0"),
    ("check_equivalence", 3, "annuity_pp_derived", "1.0 + expense_load_beta", "1.0"),
)
"""``(check, point, cell, right, wrong)``: a fault each check is for, as the text of one
formula."""


def test_a_check_is_false_on_its_fault_for_a_million_contracts(edited):
    """A flow is held to the flows of its month and what is per contract to one contract's,
    so a million contracts hide no fault that one of them shows.

    Each fault of :data:`_FAULTS` is written into the formula of its cell, on a model read
    for the test.  Point 16 stands in the last three months of its guarantee, its annuitant
    alive, where the instalments are short by less than a hundredth of one; and the frame of
    point 24 ends before its refund, so that no date by which it is exhausted can be missed.
    The cap and the exclusivity compare what a table says, and have tests of their own.
    """
    def edit(table):
        table = put(16, duration_mth=117, lives_if_init_1=1.0)(table)
        table = put(24, tariff_int_rate=0.0025, entry_age=76, birth_year=1949)(table)
        return table.assign(policy_count=1e6)
    model = edited(edit)
    for check, label, name, right, wrong in _FAULTS:
        assert point(model, label).cells[check]() is True, (check, label)
        cells = model.Projection.cells[name]
        shipped = cells.formula.source
        assert shipped.count(right) == 1, (name, right)
        cells.formula = shipped.replace(right, wrong)
        assert point(model, label).cells[check]() is False, (check, name, wrong)
        cells.formula = shipped
    assert {check for check, *_ in _FAULTS} == {
        name for name in model.Projection.cells
        if name.startswith("check_") and not name.endswith("_resid")
    } - {"check_tariff_int_rate", "check_death_option_xor"}


def test_a_refund_beside_another_death_benefit_fails_the_exclusivity(edited):
    """The refund's equivalence is written against a plain annuity, so it stands beside
    neither a *Rentengarantiezeit* nor a second life, on a contract issued now, in force or
    issued later.  Those two may stand together, as point 5's do."""
    two = {"surv_pct": 0.6, "surv_age": 60, "surv_birth_year": 1965}
    def edit(table):
        table = put(3, guar_years=10)(put(17, guar_years=30)(table))
        table = put(20, lives_if_init_2=1.0, **two)(put(24, **two)(table))
        return table.assign(policy_count=1e6)
    model = edited(edit)
    got = {label: point(model, label).check_death_option_xor()
           for label in (1, 3, 4, 5, 6, 17, 18, 20, 24)}
    assert got == {1: True, 3: False, 4: True, 5: True, 6: True, 17: False, 18: True,
                   20: False, 24: False}


# ---------------------------------------------------------------------------
# The codes


_REFUSED = (("pols_if_at", (0, 2), "invalid timing"),
            ("annuity_payments", (1, 2), "invalid kind"),
            ("annuity_payments", (0, 3), "invalid kind"),
            ("claims", (0, 0), "invalid kind"), ("claims", (1, 1), "invalid kind"),
            ("lives_if", (0, 0), "invalid life"), ("lives_if", (0, 3), "invalid life"),
            ("tariff_lives", (0, 0), "invalid life"), ("entry_age", (0,), "invalid life"),
            ("birth_year", (0,), "invalid life"), ("sex_code", (0,), "invalid life"),
            ("lives_if_init", (0,), "invalid life"))
"""Calls with a code the cell does not take, each inside its cache."""


def test_a_code_a_cell_does_not_take_is_refused(sec_model):
    """The four kinds have four codes, so that a kind of the one flow is refused by the
    other, in every month and not only where an instalment falls due (point 7 is paid
    quarterly); and a life that is neither is refused by every cell of a life."""
    for label in (1, 7, 18):
        p = point(sec_model, label)
        for cell, args, message in _REFUSED:
            assert raised(p.cells[cell], *args) == f"ValueError: {message}", (cell, args)
        assert raised(p.sex, 3) == "ValueError: invalid life"
        assert raised(p.mort_rate_at_age, 60, 3, p.SECOND) == (
            "ValueError: invalid table_sex")
        assert raised(p.mort_rate_at_age, 60, p.M, 2) == "ValueError: invalid basis"
        assert raised(p.improve_rate_at_age, 60, 2) == "ValueError: invalid basis"


@pytest.mark.cython
def test_the_compiled_model_refuses_the_same_codes(sec_build, tmp_path):
    """The same calls, compiled: the same messages."""
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "codes", model_points=CASES.committed())
    calls = [(cell, args) for cell, args, _ in _REFUSED]
    got = run_compiled(folder.parent, build.package.name, {"refs": {}, "calls": {0: calls}})
    assert got["exit"] == 0, got["stderr"]
    assert got["values"][0] == [("raised", f"ValueError: {m}") for *_, m in _REFUSED]


@pytest.mark.cython
def test_an_int_reference_given_a_fraction_is_cut_compiled(sec_build, tmp_path):
    """``omega_age`` 121.5 raises in modelx.  A compiled int Reference is a C integer, and
    holds 121 from the moment it is set."""
    build, refs = sec_build(SEC), {"omega_age": 121.5}
    folder = compiled_case(build, tmp_path / "whole", model_points=CASES.committed())
    with reading(folder, "whole", refs) as model:
        assert raised(point(model, 1).result_cf).startswith("TypeError: ")
    got = run_compiled(folder.parent, build.package.name, {
        "refs": refs, "calls": {0: [("proj_len", ())]}})
    assert got["exit"] == 0, got["stderr"]
    assert got["values"][0] == [("ok", 672)]


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit.

    A dozen rows at a time, since a comparison holds each of its rows to its end, some
    60 MB apiece, and the splice has seventy-seven.
    """
    build, table, lines = sec_build(SEC), spliced.table, []
    for i in range(0, len(table), 12):
        folder = compiled_case(build, tmp_path / f"splice{i}", edits=spliced.edits,
                               model_points=table.iloc[i:i + 12])
        lines += compiled_mismatches(build, folder, refs=dict(CASES.refs),
                                     also=_sofort_c4_also)
        gc.collect()
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames a contract can have, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_sofort_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap and floor bound: death certain long before the table's end, a
    bisection run to its last step, a refund exhausted before the valuation date, lives dead
    at it, columns left blank, and a scale that takes back what it granted."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[1, 3, 4, 6, 15, 17, 18, 24]]
    for label, values in ((15, {"lives_if_init_1": 0.0, "single_prem": None,
                                "tariff_int_rate": None, "entry_year": None}),
                          (17, {"annuity_pp_init": 400.0, **dict.fromkeys(SECOND_LIFE)}),
                          (18, {"lives_if_init_1": 0.0, "tariff_int_rate": 1.75})):
        table = put(label, **values)(table)
    folder = compiled_case(build, tmp_path / "caps", model_points=table,
                           edits=_scale(surplus_growth=-0.1) | IMPROVED)
    refs = LATE | {"solve_tol": 0.0}
    with reading(folder, "caps", refs) as model:
        for key in point_keys(model):
            p = projection(model, key)
            assert p.mort_rate(p.t_entry() + 300, 1) == 1.0, p.point_id()
        assert point(model, 17).refund_pp(0) == 0.0
        assert not point(model, 1).check_annuity_roll_fwd()
        assert not point(model, 18).check_tariff_int_rate()
    lines = compiled_mismatches(build, folder, refs=refs, also=_sofort_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: Sofort_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (101091.33347107697, 398.93240658523393, (
                398.93240658523393, 301.0212294510245, 107.01924540483971,
                1.0009439622166485, 0.0)),
            "claims_guarantee": (3428.027006096193, 63.748021339662756, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4228.277297831468, 2206.5, (
                2206.5, 5.878297319892795, 2.5354667998896137, 0.02871340500699022, 0.0)),
            "liability_cf": (8747.637775004601, 97394.56759341477, (
                -97394.56759341477, 306.8995267709173, 109.55471220472933,
                1.0296573672236387, 0.0)),
            "net_cf": (-8747.637775004601, 97394.56759341477, (
                97394.56759341477, -306.8995267709173, -109.55471220472933,
                -1.0296573672236387, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (120.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "annuity_guar_pp": (243711.43384116108, 362.66582416839447, (
                362.66582416839447, 362.66582416839447, 362.66582416839447,
                362.66582416839447, 362.66582416839447)),
            "annuity_surp_pp": (32457.56793066684, 62.68767890336156, (
                36.26658241683945, 41.27475375288506, 47.44426509667417, 54.535959294636726,
                62.68767890336156)),
            "annuity_pp": (276169.0017718279, 425.353503071756, (
                398.93240658523393, 403.94057792127956, 410.1100892650686,
                417.2017834630312, 425.353503071756)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (82008897.48755011, 243711.43384115899, (
                362.66582416839447, 60927.858460289994, 121855.71692057965,
                182783.57538086933, 243711.43384115899)),
            "pols_if": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (103181.9706274761, 407.182598599344, (
                407.182598599344, 307.24655209290376, 109.23247578978827,
                1.0216441604139768, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4167.220021722352, 2206.5, (
                2206.5, 5.878297319892795, 2.5354667998896137, 0.02871340500699022, 0.0)),
            "liability_cf": (7349.190649198455, 97386.31740140065, (
                -97386.31740140065, 313.12484941279655, 111.76794258967789,
                1.050357565420967, 0.0)),
            "net_cf": (-7349.190649198455, 97386.31740140065, (
                97386.31740140065, -313.12484941279655, -111.76794258967789,
                -1.050357565420967, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "annuity_guar_pp": (248751.55114432645, 370.1659987266763, (
                370.1659987266763, 370.1659987266763, 370.1659987266763, 370.1659987266763,
                370.1659987266763)),
            "annuity_surp_pp": (33128.81239042674, 63.984102506293674, (
                37.01659987266763, 42.128343579570796, 48.42544459113139,
                55.663799822072825, 63.984102506293674)),
            "annuity_pp": (281880.3635347532, 434.15010123297, (
                407.182598599344, 412.29434230624713, 418.5914433178077, 425.8297985487491,
                434.15010123297)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (83704896.96006575, 248751.55114432613, (
                370.1659987266763, 62187.88778608155, 124375.77557216308, 186563.6633582446,
                248751.55114432613)),
            "pols_if": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (83298.73960400648, 328.71825422354885, (
                328.71825422354885, 248.03994710874835, 88.18330859336757,
                0.8247726843047533, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (29587.010764572093, 119.51813457412665, (
                98.82030887662374, 107.29489328338241, 0.0, 0.0, 0.0)),
            "expenses": (4167.220021722352, 2206.5, (
                2206.5, 5.878297319892795, 2.5354667998896137, 0.02871340500699022, 0.0)),
            "liability_cf": (17052.9703903009, 97365.96143689983, (
                -97365.96143689983, 361.2131377120236, 90.71877539325719,
                0.8534860893117435, 0.0)),
            "net_cf": (-17052.9703903009, 97365.96143689983, (
                97365.96143689983, -361.2131377120236, -90.71877539325719,
                -0.8534860893117435, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "annuity_guar_pp": (200816.96985293174, 298.8347765668626, (
                298.8347765668626, 298.8347765668626, 298.8347765668626, 298.8347765668626,
                298.8347765668626)),
            "annuity_surp_pp": (26744.869282088468, 51.654325470389445, (
                29.883477656686264, 34.010185117052984, 39.093830779490375,
                44.937350377699445, 51.654325470389445)),
            "annuity_pp": (227561.83913502016, 350.48910203725205, (
                328.71825422354885, 332.8449616839156, 337.928607346353, 343.77212694456205,
                350.48910203725205)),
            "refund_pp": (16681688.424966844, 99701.16522343314, (
                99701.16522343314, 49795.75753676692, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (67574910.35551126, 200816.96985293023, (
                298.8347765668626, 50204.24246323308, 100408.48492646571,
                150612.72738969798, 200816.96985293023)),
            "pols_if": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 708, "months": (0, 176, 353, 530, 707),
        "result_cf": {
            "pols_if": (369.43033420171264, 1.0, (
                1.0, 0.9609907579502326, 0.5927100302189058, 0.03701392992398987, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (114218.6073104202, 349.687064237053, (
                349.687064237053, 307.07983772363036, 158.12537121062854, 8.214916637272825,
                0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5182.496062616655, 2206.5, (
                2206.5, 7.519288113608501, 5.577530952468534, 0.4209392371737522, 0.0)),
            "liability_cf": (19401.103373036865, 97443.81293576295, (
                -97443.81293576295, 314.5991258372389, 163.70290216309706,
                8.635855874446577, 0.0)),
            "net_cf": (-19401.103373036865, 97443.81293576295, (
                97443.81293576295, -314.5991258372389, -163.70290216309706,
                -8.635855874446577, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.37930871698796, 1.0, (
                1.0, 0.7244719171944155, 0.20804999677305958, 0.0004162073199828089, 0.0)),
            "lives_if_2": (331.7869677927123, 1.0, (
                1.0, 0.858420086792776, 0.4857125221017499, 0.03661296118645912, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (321.80992400782276, 1.0, (
                1.0, 0.8663832216479057, 0.4388460168405673, 0.02237484088238705, 0.0)),
            "annuity_guar_pp": (225071.31043621228, 317.8973311245936, (
                317.8973311245936, 317.8973311245936, 317.8973311245936, 317.8973311245936,
                317.8973311245936)),
            "annuity_surp_pp": (30468.918118876656, 56.61435466487452, (
                31.789733112459363, 36.541478458478224, 42.42352207361477,
                49.252392104920624, 56.61435466487452)),
            "annuity_pp": (255540.22855508892, 374.5116857894681, (
                349.687064237053, 354.4388095830718, 360.3208531982084, 367.1497232295142,
                374.5116857894681)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (79787779.5496366, 225071.31043620798, (
                317.8973311245936, 56267.82760905307, 112535.65521810614,
                168803.48282715748, 225071.31043620798)),
            "pols_if": (369.43033420171264, 1.0, (
                1.0, 0.9609907579502326, 0.5927100302189058, 0.03701392992398987, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 636, "months": (0, 158, 317, 476, 635),
        "result_cf": {
            "pols_if": (318.4451751754641, 1.0, (
                1.0, 1.0, 0.4641958576992022, 0.020297831114974796, 0.0)),
            "premiums": (150000.0, 150000.0, (
                150000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (167238.1437810344, 595.4614266553983, (
                595.4614266553983, 474.3924862271741, 276.4107276730932, 12.086575473733227,
                0.0)),
            "claims_guarantee": (22383.67454047565, 232.89903231542985, (
                0.0, 121.06894042822421, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5750.135264475968, 3206.5, (
                3206.5, 7.888090886217469, 4.443566825565971, 0.23579719747883177, 0.0)),
            "liability_cf": (45371.953585986084, 146198.0385733446, (
                -146198.0385733446, 603.3495175416158, 280.8542944986592,
                12.322372671212058, 0.0)),
            "net_cf": (-45371.953585986084, 146198.0385733446, (
                146198.0385733446, -603.3495175416158, -280.8542944986592,
                -12.322372671212058, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (266.79501283344706, 1.0, (
                1.0, 0.7966804649156755, 0.3738099748540897, 0.020048742144284933, 0.0)),
            "lives_if_2": (201.57721300536602, 1.0, (
                1.0, 0.6459880283295567, 0.14434257847536205, 0.0002541850614436775, 0.0)),
            "certain_floor": (240.0, 1.0, (
                1.0, 1.0, 0.0, 0.0, 0.0)),
            "payment_factor": (318.4451751754641, 1.0, (
                1.0, 1.0, 0.4641958576992022, 0.020297831114974796, 0.0)),
            "annuity_guar_pp": (315594.556127361, 496.21785554616525, (
                496.21785554616525, 496.21785554616525, 496.21785554616525,
                496.21785554616525, 496.21785554616525)),
            "annuity_surp_pp": (63118.91122547221, 99.24357110923306, (
                99.24357110923306, 99.24357110923306, 99.24357110923306, 99.24357110923306,
                99.24357110923306)),
            "annuity_pp": (378713.46735283325, 595.4614266553983, (
                595.4614266553983, 595.4614266553983, 595.4614266553983, 595.4614266553983,
                595.4614266553983)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (100516866.12656438, 315594.5561273593, (
                496.21785554616525, 78898.63903184044, 157797.27806368106,
                236695.91709552016, 315594.5561273593)),
            "pols_if": (318.4451751754641, 1.0, (
                1.0, 1.0, 0.4641958576992022, 0.020297831114974796, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 708, "months": (0, 176, 353, 530, 707),
        "result_cf": {
            "pols_if": (281.82649921170633, 1.0, (
                1.0, 0.786077069484777, 0.31743270512377664, 0.0040481670706302595, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (75930.9406526959, 322.56194626021573, (
                0.0, 267.33960978853827, 107.95676253160825, 1.376754833632839, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (30809.608536826083, 117.81154186405794, (
                75.06307774428622, 110.5284379683552, 0.03883077232545799, 0.0, 0.0)),
            "expenses": (4370.787206199525, 2205.0, (
                2205.0, 6.293657078182415, 3.1774611701016964, 0.050661453232096504, 0.0)),
            "liability_cf": (11111.336395721508, 97719.93692225571, (
                -97719.93692225571, 384.1617048350759, 111.1730544740354,
                1.4274162868649356, 0.0)),
            "net_cf": (-11111.336395721508, 97719.93692225571, (
                97719.93692225571, -384.1617048350759, -111.1730544740354,
                -1.4274162868649356, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (281.82649921170633, 1.0, (
                1.0, 0.786077069484777, 0.31743270512377664, 0.0040481670706302595, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (281.82649921170633, 1.0, (
                1.0, 0.786077069484777, 0.31743270512377664, 0.0040481670706302595, 0.0)),
            "annuity_guar_pp": (240786.11509981283, 340.0933829093402, (
                340.0933829093402, 340.0933829093402, 340.0933829093402, 340.0933829093402,
                340.0933829093402)),
            "annuity_surp_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (240786.11509981283, 340.0933829093402, (
                340.0933829093402, 340.0933829093402, 340.0933829093402, 340.0933829093402,
                340.0933829093402)),
            "refund_pp": (20651850.45013643, 100000.0, (
                100000.0, 60209.07419960712, 12.54542465377017, 0.0, 0.0)),
            "cum_annuity_guar_pp": (71513476.18464458, 220380.51212525295, (
                0.0, 39790.92580039288, 99987.45457534623, 160183.9833502996,
                220380.51212525295)),
            "pols_if": (281.82649921170633, 1.0, (
                1.0, 0.786077069484777, 0.31743270512377664, 0.0040481670706302595, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (101152.7517002385, 1192.6901413471476, (
                1192.6901413471476, 0.0, 0.0, 0.0, 0.0)),
            "claims_guarantee": (3352.223377945746, 186.43888954116244, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3916.836504750275, 2206.5, (
                2206.5, 4.521767169148304, 1.9503590768381645, 0.022087234620761707, 0.0)),
            "liability_cf": (8421.811582934533, 96600.80985865285, (
                -96600.80985865285, 4.521767169148304, 1.9503590768381645,
                0.022087234620761707, 0.0)),
            "net_cf": (-8421.811582934533, 96600.80985865285, (
                96600.80985865285, -4.521767169148304, -1.9503590768381645,
                -0.022087234620761707, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (120.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "annuity_guar_pp": (728625.2499866211, 1084.2637648610432, (
                1084.2637648610432, 1084.2637648610432, 1084.2637648610432,
                1084.2637648610432, 1084.2637648610432)),
            "annuity_surp_pp": (97038.5474932348, 187.41765616877896, (
                108.42637648610433, 123.39933050056537, 141.84434834118673,
                163.04642071168888, 187.41765616877896)),
            "annuity_pp": (825663.7974798558, 1271.681421029822, (
                1192.6901413471476, 1207.6630953616086, 1226.10811320223, 1247.310185572732,
                1271.681421029822)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (81970340.62349467, 242875.08332887304, (
                1084.2637648610432, 60718.77083221834, 121437.54166443658,
                182156.3124966548, 242875.08332887304)),
            "pols_if": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 588, "months": (0, 146, 293, 440, 587),
        "result_cf": {
            "pols_if": (222.4884278392525, 1.0, (
                1.0, 1.0, 0.14584227346259415, 0.0006141242667093832, 0.0)),
            "premiums": (200000.0, 200000.0, (
                200000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (189547.47685274048, 12027.98772089737, (
                12027.98772089737, 0.0, 0.0, 0.0, 0.0)),
            "claims_guarantee": (36379.67055736676, 5365.528436369917, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5518.127846648211, 4206.5, (
                4206.5, 5.97809085730767, 1.0424097000644985, 0.0052481203276913135, 0.0)),
            "liability_cf": (31445.27525675546, 183765.51227910264, (
                -183765.51227910264, 5.97809085730767, 1.0424097000644985,
                0.0052481203276913135, 0.0)),
            "net_cf": (-31445.27525675546, 183765.51227910264, (
                183765.51227910264, -5.97809085730767, -1.0424097000644985,
                -0.0052481203276913135, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (183.4899222209202, 1.0, (
                1.0, 0.6271310028386893, 0.14584227346259415, 0.0006141242667093832, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (180.0, 1.0, (
                1.0, 1.0, 0.0, 0.0, 0.0)),
            "payment_factor": (222.4884278392525, 1.0, (
                1.0, 1.0, 0.14584227346259415, 0.0006141242667093832, 0.0)),
            "annuity_guar_pp": (5893713.98323971, 10023.323100747808, (
                10023.323100747808, 10023.323100747808, 10023.323100747808,
                10023.323100747808, 10023.323100747808)),
            "annuity_surp_pp": (1178742.7966479422, 2004.6646201495616, (
                2004.6646201495616, 2004.6646201495616, 2004.6646201495616,
                2004.6646201495616, 2004.6646201495616)),
            "annuity_pp": (7072456.779887654, 12027.98772089737, (
                12027.98772089737, 12027.98772089737, 12027.98772089737, 12027.98772089737,
                12027.98772089737)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (147342849.58099282, 491142.83193664305, (
                10023.323100747808, 130303.20030972148, 250583.07751869512,
                370862.9547276691, 491142.83193664305)),
            "pols_if": (222.4884278392525, 1.0, (
                1.0, 1.0, 0.14584227346259415, 0.0006141242667093832, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (259.08168427401563, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (101038.39339929487, 399.9064242825494, (
                0.0, 302.0555779907556, 107.38697760900847, 1.0043833373316848, 0.0)),
            "claims_guarantee": (3504.5310847561236, 64.7249269556448, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4227.9855155397845, 2205.0, (
                2205.0, 5.878297319892795, 2.5354667998896137, 0.02871340500699022, 0.0)),
            "liability_cf": (8770.909999590796, 97795.0, (
                -97795.0, 307.9338753106484, 109.92244440889809, 1.033096742338675, 0.0)),
            "net_cf": (-8770.909999590796, 97795.0, (
                97795.0, -307.9338753106484, -109.92244440889809, -1.033096742338675,
                -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (120.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (259.08168427401563, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "annuity_guar_pp": (244548.85838483556, 363.9119916441006, (
                363.9119916441006, 363.9119916441006, 363.9119916441006, 363.9119916441006,
                363.9119916441006)),
            "annuity_surp_pp": (32532.705204273385, 62.90308201380354, (
                0.0, 41.41657923592463, 47.60728983220812, 54.72335202425289,
                62.90308201380354)),
            "annuity_pp": (277081.56358910905, 426.8150736579042, (
                363.9119916441006, 405.32857088002527, 411.5192814763087, 418.6353436683535,
                426.8150736579042)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (82046141.98811188, 244184.9463931899, (
                0.0, 60773.302604564626, 121910.51720077304, 183047.73179698148,
                244184.9463931899)),
            "pols_if": (259.08168427401563, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 516, "months": (0, 128, 257, 386, 515),
        "result_cf": {
            "pols_if": (135.64891489888885, 1.0, (
                1.0, 0.5051994992295067, 0.07573861381520762, 0.0001662954512167065, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (69516.79374753663, 516.0, (
                516.0, 260.68294160242544, 39.08112472864713, 0.08580845282782056, 0.0)),
            "claims_guarantee": (478.0463402900306, 40.124961288914285, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (982.9359781105209, 6.597499999999999, (
                6.5, 3.8109801836476747, 0.6730039236327292, 0.0017406324612653794, 0.0)),
            "liability_cf": (70977.77606593719, 522.5975, (
                522.5, 264.49392178607314, 39.75412865227986, 0.08754908528908593, 0.0)),
            "net_cf": (-70977.77606593719, 522.5975, (
                -522.5, -264.49392178607314, -39.75412865227986, -0.08754908528908593,
                -0.0)),
        },
        "result_pols": {
            "lives_if_1": (134.72246850297796, 1.0, (
                1.0, 0.5051994992295067, 0.07573861381520762, 0.0001662954512167065, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (24.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (135.64891489888885, 1.0, (
                1.0, 0.5051994992295067, 0.07573861381520762, 0.0001662954512167065, 0.0)),
            "annuity_guar_pp": (221880.0, 430.0, (
                430.0, 430.0, 430.0, 430.0, 430.0)),
            "annuity_surp_pp": (44376.0, 86.0, (
                86.0, 86.0, 86.0, 86.0, 86.0)),
            "annuity_pp": (266256.0, 516.0, (
                516.0, 516.0, 516.0, 516.0, 516.0)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (91969260.0, 288960.0, (
                67510.0, 122550.0, 178020.0, 233490.0, 288960.0)),
            "pols_if": (135.64891489888885, 1.0, (
                1.0, 0.5051994992295067, 0.07573861381520762, 0.0001662954512167065, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 432, "months": (0, 107, 215, 323, 431),
        "result_cf": {
            "pols_if": (119.22878247048476, 1.0, (
                1.0, 0.5242844285450067, 0.11572625678177854, 0.0029720386850981646, 0.0)),
            "premiums": (25000.0, 25000.0, (
                25000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (31308.669999576177, 1542.7662261278995, (
                1542.7662261278995, 0.0, 0.0, 0.0, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1391.1313690693958, 706.5, (
                706.5, 2.9530126101165326, 0.7452888577514838, 0.021884748541039438, 0.0)),
            "liability_cf": (7699.801368645569, 22750.7337738721, (
                -22750.7337738721, 2.9530126101165326, 0.7452888577514838,
                0.021884748541039438, 0.0)),
            "net_cf": (-7699.801368645569, 22750.7337738721, (
                22750.7337738721, -2.9530126101165326, -0.7452888577514838,
                -0.021884748541039438, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (119.22878247048476, 1.0, (
                1.0, 0.5242844285450067, 0.11572625678177854, 0.0029720386850981646, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (119.22878247048476, 1.0, (
                1.0, 0.5242844285450067, 0.11572625678177854, 0.0029720386850981646, 0.0)),
            "annuity_guar_pp": (555395.8414060439, 1285.6385217732495, (
                1285.6385217732495, 1285.6385217732495, 1285.6385217732495,
                1285.6385217732495, 1285.6385217732495)),
            "annuity_surp_pp": (111079.16828120872, 257.1277043546499, (
                257.1277043546499, 257.1277043546499, 257.1277043546499, 257.1277043546499,
                257.1277043546499)),
            "annuity_pp": (666475.0096872528, 1542.7662261278995, (
                1542.7662261278995, 1542.7662261278995, 1542.7662261278995,
                1542.7662261278995, 1542.7662261278995)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (20271948.21132058, 92565.9735676738, (
                1285.6385217732495, 23141.49339191849, 46282.986783836954,
                69424.48017575538, 92565.9735676738)),
            "pols_if": (119.22878247048476, 1.0, (
                1.0, 0.5242844285450067, 0.11572625678177854, 0.0029720386850981646, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (411.5341239410672, 1.0, (
                1.0, 1.0, 0.5222148274634422, 0.04412017888170585, 0.0)),
            "premiums": (500000.0, 500000.0, (
                500000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (487803.26036566054, 1376.0327918749751, (
                1376.0327918749751, 1204.087514581838, 718.5847269930288, 60.71081292461702,
                0.0)),
            "claims_guarantee": (78481.1891527882, 633.9728535021665, (
                0.0, 171.9452772931373, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (13694.314223790516, 10206.5, (
                10206.5, 8.126508433253392, 5.305713839758469, 0.5604314804969658, 0.0)),
            "liability_cf": (79978.76374223926, 488417.46720812505, (
                -488417.46720812505, 1384.1593003082285, 723.8904408327872,
                61.27124440511398, 0.0)),
            "net_cf": (-79978.76374223926, 488417.46720812505, (
                488417.46720812505, -1384.1593003082285, -723.8904408327872,
                -61.27124440511398, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (354.49973521414586, 1.0, (
                1.0, 0.8750427473033942, 0.5222148274634422, 0.04412017888170585, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (360.0, 1.0, (
                1.0, 1.0, 0.0, 0.0, 0.0)),
            "payment_factor": (411.5341239410672, 1.0, (
                1.0, 1.0, 0.5222148274634422, 0.04412017888170585, 0.0)),
            "annuity_guar_pp": (1007256.0036524818, 1376.0327918749751, (
                1376.0327918749751, 1376.0327918749751, 1376.0327918749751,
                1376.0327918749751, 1376.0327918749751)),
            "annuity_surp_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (1007256.0036524818, 1376.0327918749751, (
                1376.0327918749751, 1376.0327918749751, 1376.0327918749751,
                1376.0327918749751, 1376.0327918749751)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (369159325.33863163, 1007256.0036524705, (
                1376.0327918749751, 251814.00091312078, 503628.0018262375, 755442.002739354,
                1007256.0036524705)),
            "pols_if": (411.5341239410672, 1.0, (
                1.0, 1.0, 0.5222148274634422, 0.04412017888170585, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (212.6066462568165, 1.0, (
                1.0, 0.6535940324459144, 0.16799312088752355, 0.0008677548193253101, 0.0)),
            "premiums": (250000.0, 250000.0, (
                250000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (234807.98161895384, 1181.3525060223715, (
                1181.3525060223715, 772.1249481512482, 198.45909435499513,
                1.0251243304229452, 0.0)),
            "claims_guarantee": (16355.4127335482, 297.9777934659196, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (6807.571446046358, 5206.5, (
                5206.5, 5.079417862682505, 1.5843674487800163, 0.009931617760234407, 0.0)),
            "liability_cf": (7970.965798548399, 243612.14749397762, (
                -243612.14749397762, 777.2043660139307, 200.04346180377516,
                1.0350559481831796, 0.0)),
            "net_cf": (-7970.965798548399, 243612.14749397762, (
                243612.14749397762, -777.2043660139307, -200.04346180377516,
                -1.0350559481831796, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (198.761995612601, 1.0, (
                1.0, 0.6535940324459144, 0.16799312088752355, 0.0008677548193253101, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (120.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (212.6066462568165, 1.0, (
                1.0, 0.6535940324459144, 0.16799312088752355, 0.0008677548193253101, 0.0)),
            "annuity_guar_pp": (602489.7780714096, 984.4604216853096, (
                984.4604216853096, 984.4604216853096, 984.4604216853096, 984.4604216853096,
                984.4604216853096)),
            "annuity_surp_pp": (120497.95561428192, 196.89208433706193, (
                196.89208433706193, 196.89208433706193, 196.89208433706193,
                196.89208433706193, 196.89208433706193)),
            "annuity_pp": (722987.7336856911, 1181.3525060223715, (
                1181.3525060223715, 1181.3525060223715, 1181.3525060223715,
                1181.3525060223715, 1181.3525060223715)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (184663116.97888643, 602489.7780714112, (
                984.4604216853096, 150622.44451785198, 301244.8890357035, 451867.333553555,
                602489.7780714112)),
            "pols_if": (212.6066462568165, 1.0, (
                1.0, 0.6535940324459144, 0.16799312088752355, 0.0008677548193253101, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (90804.01835055932, 362.66582416839447, (
                362.66582416839447, 270.2628016052262, 94.63854670383431,
                0.8701021457542398, 0.0)),
            "claims_guarantee": (3097.9673237034494, 57.463340425410784, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4228.277297831468, 2206.5, (
                2206.5, 5.878297319892795, 2.5354667998896137, 0.02871340500699022, 0.0)),
            "liability_cf": (-1869.7370279057768, 97430.83417583161, (
                -97430.83417583161, 276.14109892511897, 97.17401350372393,
                0.8988155507612301, 0.0)),
            "net_cf": (1869.7370279057768, 97430.83417583161, (
                97430.83417583161, -276.14109892511897, -97.17401350372393,
                -0.8988155507612301, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.379308716988, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (120.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "annuity_guar_pp": (243711.43384116108, 362.66582416839447, (
                362.66582416839447, 362.66582416839447, 362.66582416839447,
                362.66582416839447, 362.66582416839447)),
            "annuity_surp_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (243711.43384116108, 362.66582416839447, (
                362.66582416839447, 362.66582416839447, 362.66582416839447,
                362.66582416839447, 362.66582416839447)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (82008897.48755011, 243711.43384115899, (
                362.66582416839447, 60927.858460289994, 121855.71692057965,
                182783.57538086933, 243711.43384115899)),
            "pols_if": (258.92151787277817, 1.0, (
                1.0, 0.7452116620719593, 0.2609524813120835, 0.0023991842841806633, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 642, "months": (0, 160, 320, 480, 641),
        "result_cf": {
            "pols_if": (228.9215178727781, 1.0, (
                1.0, 0.6909886343245989, 0.21673681456830496, 0.0015789145127589456, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (89290.55405499069, 387.18274060915115, (
                387.18274060915115, 279.69160803924274, 89.09264103925457,
                0.6595870268346704, 0.0)),
            "claims_guarantee": (3252.1084848959567, 63.7480213396628, (
                12.478624282661217, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1764.200419013192, 7.213991933861568, (
                6.5, 5.450581148895725, 2.0747374262840577, 0.018617169947085347, 0.0)),
            "liability_cf": (94306.86295889983, 409.54404318214694, (
                406.16136489181235, 285.14218918813845, 91.16737846553863,
                0.6782041967817558, 0.0)),
            "net_cf": (-94306.86295889983, 409.54404318214694, (
                -406.16136489181235, -285.14218918813845, -91.16737846553863,
                -0.6782041967817558, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (220.81979050584783, 0.9687770062887135, (
                0.9687770062887135, 0.6909886343245989, 0.21673681456830496,
                0.0015789145127589456, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (90.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (228.9215178727781, 1.0, (
                1.0, 0.6909886343245989, 0.21673681456830496, 0.0015789145127589456, 0.0)),
            "annuity_guar_pp": (232831.45911610924, 362.66582416839447, (
                362.66582416839447, 362.66582416839447, 362.66582416839447,
                362.66582416839447, 362.66582416839447)),
            "annuity_surp_pp": (31360.844718432163, 62.687678903361544, (
                36.99554072341792, 42.10437630331805, 48.39789482511732, 55.08131888758309,
                62.687678903361544)),
            "annuity_pp": (264192.3038345414, 425.353503071756, (
                399.66136489181235, 404.77020047171254, 411.06371899351177,
                417.7471430559776, 425.353503071756)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (81840257.8793118, 243711.43384115899, (
                11242.640549220228, 69269.17241616298, 127295.70428310552,
                185322.23615004806, 243711.43384115899)),
            "pols_if": (228.9215178727781, 1.0, (
                1.0, 0.6909886343245989, 0.21673681456830496, 0.0015789145127589456, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 552, "months": (0, 137, 275, 413, 551),
        "result_cf": {
            "pols_if": (138.92151787277814, 0.8398335987625569, (
                0.8398335987625569, 0.5046601419869926, 0.10464043289070167,
                0.00033085461394673156, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (56446.31725634539, 338.2234083358779, (
                338.2234083358779, 205.57859164239437, 43.1673411784841,
                0.13857987030390967, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1028.3696893427461, 5.45891839195662, (
                5.45891839195662, 3.8640152070128475, 0.9437692299077706,
                0.003567762928855016, 0.0)),
            "liability_cf": (57474.68694568813, 343.6823267278345, (
                343.6823267278345, 209.4426068494072, 44.11111040839187, 0.1421476332327647,
                0.0)),
            "net_cf": (-57474.68694568813, 343.6823267278345, (
                -343.6823267278345, -209.4426068494072, -44.11111040839187,
                -0.1421476332327647, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (138.92151787277814, 0.8398335987625569, (
                0.8398335987625569, 0.5046601419869926, 0.10464043289070167,
                0.00033085461394673156, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (138.92151787277814, 0.8398335987625569, (
                0.8398335987625569, 0.5046601419869926, 0.10464043289070167,
                0.00033085461394673156, 0.0)),
            "annuity_guar_pp": (200191.53494095374, 362.66582416839447, (
                362.66582416839447, 362.66582416839447, 362.66582416839447,
                362.66582416839447, 362.66582416839447)),
            "annuity_surp_pp": (27904.423610046408, 62.687678903361544, (
                40.060869350689806, 44.69464387445935, 49.86439943621319, 56.18845339722351,
                62.687678903361544)),
            "annuity_pp": (228095.95855100016, 425.353503071756, (
                402.7266935190843, 407.3604680428538, 412.53022360460767,
                418.85427756561796, 425.353503071756)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (79375943.6040876, 243711.43384115907, (
                43882.56472437573, 93567.78263544527, 143615.6663706832, 193663.55010592114,
                243711.43384115907)),
            "pols_if": (138.92151787277814, 0.8398335987625569, (
                0.8398335987625569, 0.5046601419869926, 0.10464043289070167,
                0.00033085461394673156, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 339, "months": (0, 84, 169, 253, 338),
        "result_cf": {
            "pols_if": (15.18799158098669, 0.2667927280900325, (
                0.2667927280900325, 0.064540369205127, 0.0025330375791978036,
                1.4878949595873454e-06, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (5155.896173729925, 90.15689505359892, (
                90.15689505359892, 21.992043973701488, 0.8707877162313334,
                0.0005163199329606873, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.5554993251070091, 0.5554993251070091, (
                0.5554993251070091, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (103.51087339582284, 1.7341527325852113, (
                1.7341527325852113, 0.4655937028542336, 0.0202805431025603,
                1.3221249971630464e-05, 0.0)),
            "liability_cf": (5259.962546450855, 92.44654711129114, (
                92.44654711129114, 22.45763767655572, 0.8910682593338938,
                0.0005295411829323177, 0.0)),
            "net_cf": (-5259.962546450855, 92.44654711129114, (
                -92.44654711129114, -22.45763767655572, -0.8910682593338938,
                -0.0005295411829323177, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (15.18799158098669, 0.2667927280900325, (
                0.2667927280900325, 0.064540369205127, 0.0025330375791978036,
                1.4878949595873454e-06, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (15.18799158098669, 0.2667927280900325, (
                0.2667927280900325, 0.064540369205127, 0.0025330375791978036,
                1.4878949595873454e-06, 0.0)),
            "annuity_guar_pp": (101304.98925616645, 298.8347765668626, (
                298.8347765668626, 298.8347765668626, 298.8347765668626, 298.8347765668626,
                298.8347765668626)),
            "annuity_surp_pp": (15340.601057708132, 51.654325470389445, (
                39.093830779490375, 41.91387802798078, 44.93735037769945,
                48.178921969950885, 51.654325470389445)),
            "annuity_pp": (116645.59031387456, 350.48910203725205, (
                337.928607346353, 340.7486545948434, 343.77212694456205, 347.0136985368135,
                350.48910203725205)),
            "refund_pp": (189.18462666789128, 189.18462666789128, (
                189.18462666789128, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (50956409.59585148, 200816.96985293034, (
                99810.81537333211, 124912.93660494823, 150313.89261313123,
                175416.01384474736, 200816.96985293034)),
            "pols_if": (15.18799158098669, 0.2667927280900325, (
                0.2667927280900325, 0.064540369205127, 0.0025330375791978036,
                1.4878949595873454e-06, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 408, "months": (0, 101, 203, 305, 407),
        "result_cf": {
            "pols_if": (85.33435279855703, 0.7670283789085115, (
                0.7670283789085115, 0.40030414660079705, 0.07652413390593812,
                0.0018273846473446475, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (22198.675513337927, 218.1852711951219, (
                218.1852711951219, 100.34248809429198, 17.141935215677325,
                0.40588700427634616, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (566.6476441383721, 4.747629727871886, (
                4.747629727871886, 2.723019454724155, 0.5747640359526653,
                0.015643530042060316, 0.0)),
            "liability_cf": (22765.323157476298, 222.9329009229938, (
                222.9329009229938, 103.06550754901613, 17.71669925162999,
                0.4215305343184065, 0.0)),
            "net_cf": (-22765.323157476298, 222.9329009229938, (
                -222.9329009229938, -103.06550754901613, -17.71669925162999,
                -0.4215305343184065, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (25.733196546030143, 0.3702704871861136, (
                0.3702704871861136, 0.09243365890071362, 0.0023991842841806633,
                7.119850733897684e-08, 0.0)),
            "lives_if_2": (72.16702528762495, 0.6300449377853088, (
                0.6300449377853088, 0.33922642759886446, 0.07430321673160399,
                0.0018273135789393078, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (61.49389029754629, 0.6083252222195523, (
                0.6083252222195523, 0.27715595152076367, 0.046874154057235135,
                0.0010964592678097242, 0.0)),
            "annuity_guar_pp": (129702.1110988342, 317.8973311245936, (
                317.8973311245936, 317.8973311245936, 317.8973311245936, 317.8973311245936,
                317.8973311245936)),
            "annuity_surp_pp": (19694.792826055887, 56.61435466487453, (
                40.768170856476694, 44.146087188127055, 47.80388653890526,
                52.28240668467486, 56.61435466487453)),
            "annuity_pp": (149396.9039248901, 374.5116857894682, (
                358.6655019810703, 362.0434183127207, 365.7012176634989, 370.1797378092685,
                374.5116857894682)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (65434715.049361214, 225071.31043620798, (
                95687.09666850268, 127794.72711208664, 160220.25488679385,
                192645.7826615009, 225071.31043620798)),
            "pols_if": (85.33435279855703, 0.7670283789085115, (
                0.7670283789085115, 0.40030414660079705, 0.07652413390593812,
                0.0018273846473446475, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 536, "months": (0, 133, 267, 401, 535),
        "result_cf": {
            "pols_if": (218.44517517546404, 1.0, (
                1.0, 1.0, 0.25850668154990086, 0.007914828272106269, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (110568.78408382894, 531.3219074160576, (
                531.3219074160576, 372.0446719606815, 153.9307573956567, 4.71297493464088,
                0.0)),
            "claims_guarantee": (19506.891572141292, 232.89903231542985, (
                64.13951923934073, 223.4167546947168, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1645.8573152847946, 7.65666809310342, (
                6.5, 7.65666809310342, 2.3315141674460946, 0.08408804341126118, 0.0)),
            "liability_cf": (131721.53297125502, 603.1180947485018, (
                601.9614266553983, 603.1180947485018, 156.26227156310281, 4.797062978052141,
                0.0)),
            "net_cf": (-131721.53297125502, 603.1180947485018, (
                -601.9614266553983, -603.1180947485018, -156.26227156310281,
                -4.797062978052141, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (171.626195576035, 0.8922860216158734, (
                0.8922860216158734, 0.6248006257103684, 0.22036656172495836,
                0.00788763043377215, 0.0)),
            "lives_if_2": (110.51162209384849, 0.8041029918269841, (
                0.8041029918269841, 0.4018248265823543, 0.048920579791098304,
                2.7414070390040478e-05, 0.0)),
            "certain_floor": (140.0, 1.0, (
                1.0, 1.0, 0.0, 0.0, 0.0)),
            "payment_factor": (218.44517517546404, 1.0, (
                1.0, 1.0, 0.25850668154990086, 0.007914828272106269, 0.0)),
            "annuity_guar_pp": (265972.77057274454, 496.21785554616525, (
                496.21785554616525, 496.21785554616525, 496.21785554616525,
                496.21785554616525, 496.21785554616525)),
            "annuity_surp_pp": (53194.55411454891, 99.24357110923306, (
                99.24357110923306, 99.24357110923306, 99.24357110923306, 99.24357110923306,
                99.24357110923306)),
            "annuity_pp": (319167.32468729344, 595.4614266553983, (
                595.4614266553983, 595.4614266553983, 595.4614266553983, 595.4614266553983,
                595.4614266553983)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (98010965.95605627, 315594.5561273593, (
                50118.00341016269, 116114.97819780339, 182608.17084098898,
                249101.36348417413, 315594.5561273593)),
            "pols_if": (218.44517517546404, 1.0, (
                1.0, 1.0, 0.25850668154990086, 0.007914828272106269, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 678, "months": (0, 169, 338, 507, 677),
        "result_cf": {
            "pols_if": (252.16076613163168, 0.9762809492135953, (
                0.9762809492135953, 0.740615916548438, 0.27170379073185685,
                0.0027682942662379563, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (75930.9406526959, 322.56194626021573, (
                0.0, 251.87857249545988, 92.40466133928864, 0.9414785618933963, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (28437.703458185617, 117.81154186405794, (
                85.54094803333578, 108.27271531408505, 0.0, 0.0, 0.0)),
            "expenses": (1946.9270611983407, 6.410605330984753, (
                4.881404746067977, 5.92967634643603, 2.6795276151469647,
                0.033627871895320904, 0.0)),
            "liability_cf": (106315.57117207986, 433.54522755148565, (
                90.42235277940375, 366.08096415598095, 95.0841889544356, 0.9751064337887172,
                0.0)),
            "net_cf": (-106315.57117207986, 433.54522755148565, (
                -90.42235277940375, -366.08096415598095, -95.0841889544356,
                -0.9751064337887172, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (252.16076613163168, 0.9762809492135953, (
                0.9762809492135953, 0.740615916548438, 0.27170379073185685,
                0.0027682942662379563, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (252.16076613163168, 0.9762809492135953, (
                0.9762809492135953, 0.740615916548438, 0.27170379073185685,
                0.0027682942662379563, 0.0)),
            "annuity_guar_pp": (230583.31361253263, 340.0933829093402, (
                340.0933829093402, 340.0933829093402, 340.0933829093402, 340.0933829093402,
                340.0933829093402)),
            "annuity_surp_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (230583.31361253263, 340.0933829093402, (
                340.0933829093402, 340.0933829093402, 340.0933829093402, 340.0933829093402,
                340.0933829093402)),
            "refund_pp": (17651850.450136434, 100000.0, (
                100000.0, 52386.92639269228, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (71513476.18464458, 220380.51212525295, (
                0.0, 47613.07360730772, 105088.85531898635, 162564.63703066498,
                220380.51212525295)),
            "pols_if": (252.16076613163168, 0.9762809492135953, (
                0.9762809492135953, 0.740615916548438, 0.27170379073185685,
                0.0027682942662379563, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 641, "months": (0, 160, 320, 480, 640),
        "result_cf": {
            "pols_if": (227.92151787277817, 1.0, (
                1.0, 0.6885981735502261, 0.21380163820482428, 0.0014859497465228879, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (88222.47582060212, 1153.5432192854034, (
                0.0, 0.0, 262.7534869551763, 0.0, 0.0)),
            "claims_guarantee": (3152.0325372019415, 186.43888954116244, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1484.72934269503, 7.213991933861568, (
                5.0, 4.178249982344257, 2.0466401218820014, 0.013477700972747352, 0.0)),
            "liability_cf": (92859.23770049908, 1210.062087928287, (
                5.0, 4.178249982344257, 264.8001270770583, 0.013477700972747352, 0.0)),
            "net_cf": (-92859.23770049908, 1210.062087928287, (
                -5.0, -4.178249982344257, -264.8001270770583, -0.013477700972747352, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (219.85101349955917, 0.9676545548579524, (
                0.9676545548579524, 0.6885981735502261, 0.21380163820482428,
                0.0014859497465228879, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (89.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (227.92151787277817, 1.0, (
                1.0, 0.6885981735502261, 0.21380163820482428, 0.0014859497465228879, 0.0)),
            "annuity_guar_pp": (695013.0732759287, 1084.2637648610432, (
                1084.2637648610432, 1084.2637648610432, 1084.2637648610432,
                1084.2637648610432, 1084.2637648610432)),
            "annuity_surp_pp": (93649.06306581563, 187.41765616877893, (
                110.60574665347502, 125.87965704362672, 144.6954197428446,
                164.67688491880574, 187.41765616877893)),
            "annuity_pp": (788662.1363417443, 1271.681421029822, (
                1194.8695115145183, 1210.14342190467, 1228.959184603888, 1248.940649779849,
                1271.681421029822)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (81779510.20087913, 242875.08332887304, (
                11926.901413471476, 69392.88095110666, 127943.12425360281,
                185409.10379123793, 242875.08332887304)),
            "pols_if": (227.92151787277817, 1.0, (
                1.0, 0.6885981735502261, 0.21380163820482428, 0.0014859497465228879, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 671, "months": (0, 167, 335, 502, 670),
        "result_cf": {
            "pols_if": (258.0816842740156, 1.0, (
                1.0, 0.7430569625836714, 0.2580804766789157, 0.0023991842841806633, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (101038.39339929487, 399.9064242825494, (
                399.9064242825494, 301.48996550216845, 106.32795744650352,
                1.0043833373316848, 0.0)),
            "claims_guarantee": (3504.531084756124, 64.7249269556448, (
                0.3967665259612993, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2020.5119472715414, 7.432034840062531, (
                6.5, 5.861300854496694, 2.5075618251604506, 0.02871340500699022, 0.0)),
            "liability_cf": (106563.43643132254, 411.5425502514163, (
                406.8031908085107, 307.3512663566651, 108.83551927166397, 1.033096742338675,
                0.0)),
            "net_cf": (-106563.43643132254, 411.5425502514163, (
                -406.8031908085107, -307.3512663566651, -108.83551927166397,
                -1.033096742338675, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (249.379308716988, 0.9990088349654173, (
                0.9990088349654173, 0.7430569625836714, 0.2580804766789157,
                0.0023991842841806633, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (120.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (258.0816842740156, 1.0, (
                1.0, 0.7430569625836714, 0.2580804766789157, 0.0023991842841806633, 0.0)),
            "annuity_guar_pp": (244184.94639319147, 363.9119916441006, (
                363.9119916441006, 363.9119916441006, 363.9119916441006, 363.9119916441006,
                363.9119916441006)),
            "annuity_surp_pp": (32532.70520427338, 62.90308201380354, (
                36.39119916441006, 41.83074502828388, 48.0833627305302, 54.72335202425289,
                62.90308201380354)),
            "annuity_pp": (276717.6515974649, 426.8150736579042, (
                400.3031908085107, 405.7427366723845, 411.99535437463084, 418.6353436683535,
                426.8150736579042)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (82046141.98811188, 244184.9463931899, (
                363.9119916441006, 61137.21459620872, 122274.42919241714,
                183047.73179698148, 244184.9463931899)),
            "pols_if": (258.0816842740156, 1.0, (
                1.0, 0.7430569625836714, 0.2580804766789157, 0.0023991842841806633, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    23: {"rows": 472, "months": (0, 117, 235, 353, 471),
        "result_cf": {
            "pols_if": (93.96076012065808, 0.8457991669563877, (
                0.8457991669563877, 0.3694470257167538, 0.04197687839698197,
                6.351613937924008e-05, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (48483.75222225958, 436.432370149496, (
                436.432370149496, 190.63466526984496, 21.660069252842696,
                0.03277432791968788, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (669.1919872513591, 5.49769458521652, (
                5.49769458521652, 2.745743166684392, 0.36205812550154354,
                0.0006357885097996025, 0.0)),
            "liability_cf": (49152.944209510926, 441.9300647347125, (
                441.9300647347125, 193.38040843652936, 22.02212737834424,
                0.033410116429487484, 0.0)),
            "net_cf": (-49152.944209510926, 441.9300647347125, (
                -441.9300647347125, -193.38040843652936, -22.02212737834424,
                -0.033410116429487484, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (93.96076012065808, 0.8457991669563877, (
                0.8457991669563877, 0.3694470257167538, 0.04197687839698197,
                6.351613937924008e-05, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (93.96076012065808, 0.8457991669563877, (
                0.8457991669563877, 0.3694470257167538, 0.04197687839698197,
                6.351613937924008e-05, 0.0)),
            "annuity_guar_pp": (202960.0, 430.0, (
                430.0, 430.0, 430.0, 430.0, 430.0)),
            "annuity_surp_pp": (40592.0, 86.0, (
                86.0, 86.0, 86.0, 86.0, 86.0)),
            "annuity_pp": (243552.0, 516.0, (
                516.0, 516.0, 516.0, 516.0, 516.0)),
            "refund_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cum_annuity_guar_pp": (88592040.0, 288960.0, (
                86430.0, 136740.0, 187480.0, 238220.0, 288960.0)),
            "pols_if": (93.96076012065808, 0.8457991669563877, (
                0.8457991669563877, 0.3694470257167538, 0.04197687839698197,
                6.351613937924008e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    24: {"rows": 676, "months": (0, 168, 337, 506, 675),
        "result_cf": {
            "pols_if": (250.37930871698796, 1.0, (
                0.0, 0.7517133219503879, 0.2667927280900325, 0.0025330375791978036, 0.0)),
            "premiums": (100000.0, 100000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (83298.73960400648, 328.71825422354885, (
                0.0, 250.20399184186576, 90.15689505359892, 0.8707877162313334, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (29587.010764572093, 119.51813457412665, (
                0.0, 110.17954699609794, 0.5554993251073509, 0.0, 0.0)),
            "expenses": (4176.878758623157, 2206.5, (
                0.0, 6.018526748983989, 2.6310949895548106, 0.03077008981962598, 0.0)),
            "liability_cf": (17062.62912720171, 97365.96143689983, (
                0.0, 366.4020655869477, 93.34348936826107, 0.9015578060509595, 0.0)),
            "net_cf": (-17062.62912720171, 97365.96143689983, (
                -0.0, -366.4020655869477, -93.34348936826107, -0.9015578060509595, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (250.37930871698796, 1.0, (
                0.0, 0.7517133219503879, 0.2667927280900325, 0.0025330375791978036, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (250.37930871698796, 1.0, (
                0.0, 0.7517133219503879, 0.2667927280900325, 0.0025330375791978036, 0.0)),
            "annuity_guar_pp": (200816.96985293174, 298.8347765668626, (
                0.0, 298.8347765668626, 298.8347765668626, 298.8347765668626,
                298.8347765668626)),
            "annuity_surp_pp": (26744.86928208847, 51.654325470389445, (
                0.0, 34.010185117052984, 39.093830779490375, 44.937350377699445,
                51.654325470389445)),
            "annuity_pp": (227561.83913502013, 350.48910203725205, (
                0.0, 332.8449616839156, 337.928607346353, 343.77212694456205,
                350.48910203725205)),
            "refund_pp": (16681688.424966846, 99701.16522343314, (
                0.0, 50692.26186646752, 189.1846266680077, 0.0, 0.0)),
            "cum_annuity_guar_pp": (67574910.35551128, 200816.96985293023, (
                0.0, 49307.73813353248, 99810.81537333199, 150313.89261313112,
                200816.96985293023)),
            "pols_if": (250.37930871698796, 1.0, (
                0.0, 0.7517133219503879, 0.2667927280900325, 0.0025330375791978036, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    25: {"rows": 715, "months": (0, 178, 357, 535, 714),
        "result_cf": {
            "pols_if": (281.8264992117064, 1.0, (
                0.0, 0.7953204466331139, 0.32690241755311417, 0.004512471559584229, 0.0)),
            "premiums": (100000.0, 100000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (75930.9406526959, 322.56194626021573, (
                0.0, 270.48322119242306, 111.17734906688028, 1.534661717981187, 0.0)),
            "claims_guarantee": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_refund": (30809.608536826083, 117.81154186405794, (
                0.0, 114.9864558008534, 3.292184054318061, 0.0, 0.0)),
            "expenses": (4389.579352077079, 2205.0, (
                0.0, 6.367663366209706, 3.272251792021125, 0.05647206819491517, 0.0)),
            "liability_cf": (11130.12854159905, 97719.93692225571, (
                0.0, 391.8373403594862, 117.74178491321946, 1.5911337861761021, 0.0)),
            "net_cf": (-11130.12854159905, 97719.93692225571, (
                -0.0, -391.8373403594862, -117.74178491321946, -1.5911337861761021, -0.0)),
        },
        "result_pols": {
            "lives_if_1": (281.8264992117064, 1.0, (
                0.0, 0.7953204466331139, 0.32690241755311417, 0.004512471559584229, 0.0)),
            "lives_if_2": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "certain_floor": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (281.8264992117064, 1.0, (
                0.0, 0.7953204466331139, 0.32690241755311417, 0.004512471559584229, 0.0)),
            "annuity_guar_pp": (240786.11509981283, 340.0933829093402, (
                0.0, 340.0933829093402, 340.0933829093402, 340.0933829093402,
                340.0933829093402)),
            "annuity_surp_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (240786.11509981283, 340.0933829093402, (
                0.0, 340.0933829093402, 340.0933829093402, 340.0933829093402,
                340.0933829093402)),
            "refund_pp": (20651850.450136434, 100000.0, (
                0.0, 61909.54111415383, 1032.8255733817932, 0.0, 0.0)),
            "cum_annuity_guar_pp": (71513476.18464456, 220380.51212525295, (
                0.0, 38090.45888584617, 98967.1744266182, 159503.7965844809,
                220380.51212525295)),
            "pols_if": (281.8264992117064, 1.0, (
                0.0, 0.7953204466331139, 0.32690241755311417, 0.004512471559584229, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Sofort_DE_SEC
