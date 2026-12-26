"""The S models' caps on their rates, sent a NaN and taken past their bound.

KRLIB-SEC-PLAN.md §9 item 5 puts the bound of every cap of krlib's ten ``_S`` models
second, ``min(q, 1.0)``, as USLIB-SEC-PLAN.md §5.1 step 6 writes it for the ``_SEC``
models and the M0s of uklib and jplib did for theirs (JPLIB-SEC-PLAN.md, *Record — M0
item 0*): the mortality of Term, WholeLife, CI's three bases, Cancer, LTC's light, care
and dementia states and Pension; Term's accidental share and its renewal decline, whose
bound is ``renewal_decline_max``; WholeLife's lapse rates and the fraction of the loan
limit it draws; CI's incidence, annual and monthly, its 감액 share and its three lapse
rates; LTC's forces of mortality, bounded at 0.999999 so that their logarithm is finite,
its progression rate, bounded by ``prog_rate_cap``, and its dementia ledger, held at or
below the in-force.  ``min`` keeps its first argument unless a later one compares
smaller, and no comparison with NaN holds, so with its bound first a cap reads a NaN, a
missing factor or a blank cell, as its bound: certain death, a certain lapse or every
claim paid, with every flow finite and every check passing; and bounded by the int ``1``
it returns an int where the product passes it.  No shipped point sends a cap a NaN, and
where a shipped point takes a rate past its bound, CI's post-CI mortality from 101 and
107, LTC's progression on points 4 and 9 and Pension's mortality in its terminal year,
either order gives the bound, so the products' own test modules cannot see how a cap is
written.

So each case reads its model fresh and, before the model computes anything, feeds the
product a NaN and then a value that takes it past its bound, and every rate it reads, annual
and monthly, must be the float NaN, then the bound as a float: 1.0, or the case's
``capped``, a ``Projection`` Reference (Term's ``renewal_decline_max``, LTC's
``prog_rate_cap``, each set by its case off its shipped value, so that a literal written in
its place fails), a read of the same point (LTC's in-force), a number (LTC's force of
mortality at 0.999999) or a function of the model and the point (WholeLife's loan room,
LTC's dementia incidence at its bound).  A case feeds a Reference on ``Projection``, or a
column of a copy of an input table, written to ``tmp_path`` and read through the ``Data``
filename Reference.  krlib's factors are References, Term's, Cancer's and LTC's, or model
point columns, WholeLife's ``mort_be_factor`` and ``loan_util`` and CI's ``mort_adj``,
``mort_ci_factor`` and ``ci_adj``; a cap on a table's own rate, CI's incidence and its
tabled lapse, Term's accidental share, LTC's healthy force and WholeLife's first-year lapse,
is fed through the table, and so is Pension's mortality, whose factor is a row of its
pricing table.  A case's first read is the cell its cap is written in, and
:func:`test_each_cap_s_writes_is_bound_second_and_has_its_case` holds the cases to the caps
one to one, reading each model's formulas; it refuses a bound written as the int 1, bound
first or second, and a cap :data:`NAMED_BOUNDS` names that no longer reads its Reference.

Two caps lose a NaN all the same, to a floor after them in the same cell: WholeLife's
``loan_draw``, ``max(0.0, min(loan_util(), 1.0) * room)``, and LTC's ``dem_inc_rate_at``,
whose capped rate reaches the floor ``max(0.0, ...)`` of the incidence.  Bound first, the
cap read a NaN as the bound, the whole room drawn and the dementia incidence of a state that
dies at once; bound second, the NaN reaches the floor, which reads it as nothing drawn and
no incidence.  KRLIB-SEC-PLAN.md §6.2 and §6.6 write those floors in the SEC models so that
a NaN reaches a check, §6.2 value first and §6.6 in ``LTC_JP_SEC``'s form, and the SEC
models' ``Data`` refuses the input besides.  So each of the two cases names its floor's
value, ``floored``, which a NaN read must be, to its sign, where the bound first would give
the bound.

So that a factor left outside a cap fails the test, :data:`BACKGROUND` moves off 1 the
factor that the shipped inputs hold at 1 where the reads take it: Term's renewal
elasticity, at which the premium's jump leaves the decline alone as shipped; and every
factor of a product is fed by its case or differs from 1 at one of its reads.  LTC's
dementia ledger is taken past its bound by a level 50% lapse, set in its case's
``settings``, which the in-force takes and the ledger, carried on the dementia mortality
alone, does not (KRLIB-SEC-PLAN.md §6.6, S's fourth defect); its case feeds the dementia
mortality, NaN and then 1.0, the multiple of the healthy rate.  :data:`PREMISES` holds the
reads to the branches and factors they rely on, so that a change to a shipped point or
Reference that would leave a cap unseen fails here.  And every S model registered has a
case or is named in :data:`NO_CAP`, as uslib's, uklib's and jplib's modules hold theirs,
so that a model registered later must say which.

Where a bound is not a literal, putting it second trades one NaN for another: a NaN
bound is lost.  Term's decline then gives the uncapped decline for a NaN
``renewal_decline_max``, LTC's progression the uncapped rate for a NaN
``prog_rate_cap``, and LTC's dementia ledger the carried count for a NaN in-force, a NaN
that only inputs the SEC model refuses can give.  The SEC models refuse a non-finite
``renewal_decline_max`` and ``prog_rate_cap`` (KRLIB-SEC-PLAN.md §6.1, §6.6).

Floors keep S's order, as uslib's, uklib's and jplib's fixes kept theirs: where a value can
be -0.0 against 0.0, or equal its bound as an int, the order is visible.  So does CI's
waiting-period clamp ``min(1.0, max(0.0, ...))``, whose bounds are literals and whose NaN is
lost at the floor, bound first, whichever order the cap takes; Medical's renewal corridor
``max(-renewal_corridor, min(renewal_corridor, ...))`` in ``basis_incr_ge`` and
``basis_incr_np``, a cap inside a floor whose bounds are a Reference, which in S's order
reads a NaN ``trend_mult`` as the corridor and turned would read it at the floor as the
corridor's negative, and which KRLIB-SEC-PLAN.md §6.4 keeps, the SEC model refusing the
input; the mins on integer ages, terms, years and months, which no NaN reaches; the
residuals' ``min(0.0, ...)``, which the SEC models write value first (JPLIB-SEC-PLAN.md §4,
*Settled by Medical's E step*); and the mins written value first already, on money (Term's
acceleration, Cancer's and Child's surrender-charge caps, Pension's loan, VA's deductions).
LTC's dementia mortality reads its capped rate as ``1.0 - (1.0 - min(q, 1.0)) ** (1 / 12)``,
so a bound written as the int ``1`` would show there as the float 1.0 all the same, as
WholeLife's loan room multiplies the int to a float: the static test refuses an int bound
wherever it stands, and each case holds the order and the cap.
"""
import ast
import collections
import csv
import math
from typing import NamedTuple

import modelx as mx
import pytest

from kr_registry import MODELS, is_sec, model_path, projection

#: S model -> what is set when the model is read, before any feed, so that the factors the
#: shipped inputs hold at 1 differ from 1 at the reads: a ``Projection`` Reference by
#: name, or ``(Data filename Reference, column)``, set on every row of a copy.
BACKGROUND = {
    # The renewal elasticity jump^beta, 1 at the shipped beta = 0: at beta = 1 the 갱신형
    # point's first renewal, from KRW 9,000 a month to 21,000, makes it 2.33.
    "Term_KR_S": {"renewal_decline_beta": 1.0},
}

#: The force of mortality at the forces' bound, ``-ln(1 - 0.999999)``.
_FORCE_AT_BOUND = -math.log(1.0 - 0.999999)


def _loan_room(t):
    """WholeLife's loan room at month ``t``, the draw at the cap: the limit, 80% of the
    surrender value, net of the balance."""
    def capped(model, space):
        return model.Projection.loan_limit * space.cv_pp(t) - space.loan_pp(t)
    return capped


def _dem_inc_at_bound(x):
    """LTC's dementia incidence at age ``x`` with the dementia state's mortality at its
    bound, 0.999999: ``dem_inc_rate_at``'s formula on S's own cells, the capped rate
    alone replaced."""
    def capped(model, space):
        xe = max(float(x), float(model.Projection.sub65_age))
        p = space.dem_prev_at(xe)
        mu_d = -math.log(1.0 - 0.999999)
        mu_h = space.mort_force_at(xe)
        mu_bar = (1.0 - p) * mu_h + p * mu_d
        return (max(0.0, space.dem_prev_slope_at(xe) + p * (mu_d - mu_bar)) / (1.0 - p)
                * space.sub65_factor_at(x))
    return capped


class Case(NamedTuple):
    """One cap: the S model; what it feeds, a ``Projection`` Reference by name or ``(Data
    filename Reference, column)``; the value that takes the product past its bound; the
    reads, ``(point, cell, arguments)``, each of which the feed reaches and caps, the
    first in the cell the cap is written in; where the bound is not 1.0, ``capped``: a
    ``Projection`` Reference by name, a read ``(cell, arguments)`` of the same point, a
    number, or a function of the model and the point; ``settings``, what the case sets
    beside :data:`BACKGROUND`, as it does; and where a floor after the cap reads a NaN,
    ``floored``, the floor's value, which each read of a NaN must be."""
    model: str
    feed: object
    past: float
    reads: tuple
    capped: object = 1.0
    settings: dict = None
    floored: float = None


#: Term's mortality at issue on the anchor, ``mort_be_factor`` 0.85 times the table.
_TERM_MORT = ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))

#: Mortality read in the last month of the first policy year, ``t = 11``, where a capped
#: rate of 1 gives the monthly rate 1 / (12 - 11) on the terminal-year spread of
#: WholeLife, CI and Pension, as it gives 1 on the other models' conversion.
_MORT_11 = ((1, "mort_rate", (11,)), (1, "mort_rate_mth", (11,)))

CASES = [
    # --- Term_KR_S
    Case("Term_KR_S", "mort_be_factor", 1e6, _TERM_MORT),
    Case("Term_KR_S", ("mort_table_file", "acc_mort_rate"), 1e6,
         ((1, "acc_mort_share", (0,)),)),
    # The bound set to 0.35, off its shipped 0.4 and below the background's 0.467 at 119.
    Case("Term_KR_S", "renewal_decline_base", 1e6,
         ((3, "renewal_decline_rate", (119,)),), "renewal_decline_max",
         {"renewal_decline_max": 0.35}),
    # --- WholeLife_KR_S
    Case("WholeLife_KR_S", ("model_point_file", "mort_be_factor"), 1e6, _MORT_11),
    # The first-year rate through the table: the monthly rate, 1 - (1 - w)^(1/12), is
    # complex past 1, and is read under the spike below.
    Case("WholeLife_KR_S", ("lapse_table_file", "first_year_rate"), 1e6,
         ((1, "lapse_rate", (0,)),)),
    # The 유지보너스 spike, in the month whose end is point 8's 납입완료.
    Case("WholeLife_KR_S", "lapse_bonus_spike", 1e6,
         ((8, "lapse_rate_mth", (83,)), (8, "lapse_rate", (83,)))),
    # The draw at point 6's tenth anniversary: past the cap, the whole room.
    Case("WholeLife_KR_S", ("model_point_file", "loan_util"), 1e6,
         ((6, "loan_draw", (108,)),), _loan_room(108), floored=0.0),
    # --- CI_KR_S
    Case("CI_KR_S", ("model_point_file", "mort_adj"), 1e6, _MORT_11),
    Case("CI_KR_S", ("model_point_file", "mort_ci_factor"), 1e6,
         ((1, "mort_rate_ci_base", (11,)), (1, "mort_rate_ci_base_mth", (11,)))),
    Case("CI_KR_S", ("model_point_file", "mort_ci_factor"), 1e6,
         ((1, "mort_rate_ci", (11,)), (1, "mort_rate_ci_mth", (11,)))),
    Case("CI_KR_S", ("ci_incidence_file", "ci_rate"), 1e6,
         ((1, "ci_rate_base", (0,)), (1, "ci_rate_mth_base", (0,)))),
    Case("CI_KR_S", ("model_point_file", "ci_adj"), 1e6, ((1, "ci_rate", (0,)),)),
    Case("CI_KR_S", ("model_point_file", "ci_adj"), 1e6, ((1, "ci_rate_mth", (0,)),)),
    # The 감액 share in month 3, the first with the whole of the 중대한 암 covered.
    Case("CI_KR_S", "breast_share_m", 1e6, ((1, "ci_reduced_share", (3,)),)),
    Case("CI_KR_S", ("lapse_table_file", "lapse_rate"), 1e6,
         ((3, "lapse_rate", (0,)), (3, "lapse_rate_mth", (0,)))),
    # The log-linear first-year rate read in policy year 2, where the decay is off 1.
    Case("CI_KR_S", "lapse_ll_first", 1e6,
         ((1, "lapse_rate", (12,)), (1, "lapse_rate_mth", (12,)))),
    Case("CI_KR_S", "lapse_ci_factor", 1e6,
         ((1, "lapse_rate_ci", (0,)), (1, "lapse_rate_ci_mth", (0,)))),
    # --- Cancer_KR_S
    Case("Cancer_KR_S", "mort_be_factor", 1e6,
         ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))),
    # --- LTC_KR_S
    Case("LTC_KR_S", "light_mort_mult", 1e6,
         ((1, "mort_rate_light", (0,)), (1, "mort_rate_light_mth", (0,)))),
    Case("LTC_KR_S", "care_mort_mult", 1e6,
         ((1, "mort_rate_care", (0,)), (1, "mort_rate_care_mth", (0,)))),
    Case("LTC_KR_S", "dem_mort_mult", 1e6, ((1, "mort_rate_dem_mth", (0,)),)),
    Case("LTC_KR_S", ("mort_table_file", "mort_rate"), 1e6,
         ((1, "mort_force_at", (70.0,)),), _FORCE_AT_BOUND),
    Case("LTC_KR_S", "light_mort_mult", 1e6,
         ((1, "mort_force_light_at", (70.0,)),), _FORCE_AT_BOUND),
    Case("LTC_KR_S", "care_mort_mult", 1e6,
         ((1, "mort_force_care_at", (70.0,)),), _FORCE_AT_BOUND),
    # (1 - direct_entry_share) times the inflow: past the cap at a share of -1e6.
    # The cap set to 0.9, off its shipped 1.0.
    Case("LTC_KR_S", "direct_entry_share", -1e6,
         ((1, "prog_rate_at", (70.0,)),), "prog_rate_cap", {"prog_rate_cap": 0.9}),
    Case("LTC_KR_S", "dem_mort_mult", 1e6, ((8, "dem_inc_rate_at", (70,)),),
         _dem_inc_at_bound(70), floored=0.0),
    # Point 8's ledger at month 300 under a level 50% lapse, which drains the in-force and
    # not the ledger: past its bound at the dementia mortality of a healthy life.
    Case("LTC_KR_S", "dem_mort_mult", 1.0, ((8, "pols_dem", (300,)),), ("pols_if", (300,)),
         {("lapse_table_file", "value"): 0.5}),
    # --- Pension_KR_S
    Case("Pension_KR_S", ("mort_table_file", "mort_rate"), 1e6, _MORT_11),
]

#: The S models that cap no rate, and so have no case, each for its reason
#: (KRLIB-SEC-PLAN.md §1 I5 and §6): Medical's mortality, lapse and 중지 rates are read
#: uncapped, VA's and Immediate's mortality and lapse rates likewise, the tables' terminal
#: q of 1 lying past every frame, and Child caps nothing.  The SEC models refuse each rate
#: outside [0, 1] instead.
NO_CAP = frozenset({"Medical_KR_S", "VA_KR_S", "Immediate_KR_S", "Child_KR_S"})

#: The caps whose bound is not a float literal: S model -> cell -> the bound, as written.
#: Every other cap is a ``min`` of a value and a float literal in (0, 1].
NAMED_BOUNDS = {
    "Term_KR_S": {"renewal_decline_rate": "renewal_decline_max"},
    "LTC_KR_S": {"prog_rate_at": "prog_rate_cap", "pols_dem": "pols_if(t)"},
}

#: A premise's value for "greater than 0", where a read is a rate or a value that must not
#: vanish.
POSITIVE = "> 0"

#: S model -> what its reads rely on, each ``(point, cell, arguments, value)``: the
#: branch a read takes; where ``value`` is ``None``, a factor that a case reading it does
#: not feed and that must differ from 1 there; or :data:`POSITIVE`.  A point of ``None``
#: reads the ``Projection`` Reference named ``cell``.
PREMISES = {
    # Point 3 is the 갱신형 anchor on ten-year cycles; its decline at month 119 is
    # 0.2 x 252,000 / 108,000 = 0.467 at the elasticity BACKGROUND sets, past the 0.4
    # bound, where at the shipped elasticity it is 0.2.
    "Term_KR_S": (
        (3, "renewal_type", (), "gaengsin"), (3, "policy_term", (), 10),
        (3, "proj_len", (), 480), (3, "prem_pp", (119,), 108000.0),
        (3, "prem_pp", (120,), 252000.0), (3, "renewal_decline_rate", (119,), 0.4),
        (None, "renewal_decline_max", None, 0.4), (1, "mort_rate_base", (0,), None),
        (1, "mort_rate_at_age", (40,), None)),
    "WholeLife_KR_S": (
        (1, "age", (11,), 40), (1, "omega_age", (), 115),
        (1, "mort_rate_base", (11,), None), (1, "lapse_basis", (), "loglinear"),
        (1, "policy_year", (0,), 1), (1, "prem_period", (), 20),
        (8, "bonus_rate", (), POSITIVE), (8, "prem_period", (), 7),
        (8, "prem_period_mths", (), 84), (8, "policy_year", (83,), 7),
        (8, "lapse_rate_base", (83,), POSITIVE),
        (6, "loan_year", (), 10), (6, "cv_pp", (108,), POSITIVE),
        (6, "loan_pp", (108,), 0.0)),
    "CI_KR_S": (
        (1, "age", (11,), 40), (1, "omega_age", (), 110), (1, "ci_cover_end", (), 720),
        (1, "mort_rate_base", (11,), None), (1, "mort_rate", (11,), None),
        (1, "ci_rate_base", (0,), None), (1, "ci_rate_mth_base", (0,), None),
        (1, "sex", (), "M"), (1, "first_year_scope", (), "breast"),
        (1, "ci_wait_factor_mth", (3,), 1.0), (1, "ci_rate_mth_base", (3,), POSITIVE),
        (3, "lapse_basis", (), "table"), (1, "lapse_basis", (), "log_linear"),
        (1, "prem_end", (), 20), (1, "policy_year", (12,), 2),
        (1, "lapse_rate_ult", (), None)),
    "Cancer_KR_S": ((1, "age", (0,), 40),),
    "LTC_KR_S": (
        (1, "mort_rate", (0,), None), (1, "mort_rate_at_age", (70.0,), None),
        (1, "benefit_grade", (), "g2"), (1, "prev_light_at", (70.0,), POSITIVE),
        (1, "inflow_care_at", (70.0,), POSITIVE),
        (8, "dementia_rider", (), True), (8, "dem_prev_at", (70.0,), POSITIVE),
        (8, "proj_len", (), 481), (8, "mort_rate_dem_mth", (299,), POSITIVE)),
    "Pension_KR_S": (
        (1, "mort_table_name", (), "annuitant_issue"), (1, "age", (11,), 40),
        (1, "omega_age", ("annuitant_issue",), 120), (1, "mort_be_factor", (), None)),
}


def _feed_id(feed):
    return feed if isinstance(feed, str) else ".".join(feed)


def _copy_with_columns(src, dst, columns):
    """Copy the CSV ``src`` to ``dst`` with every row's ``columns`` set as the dict says.

    A NaN is written blank, as a missing input is, and pandas reads it back as NaN.  The
    other cells are copied as text, so every other value is read as the shipped file's.
    """
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    for column, value in columns.items():
        col = rows[0].index(column)
        for row in rows[1:]:
            row[col] = "" if math.isnan(value) else repr(value)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def _read(tmp_path, name, feeds=()):
    """``name`` read for the test, its :data:`BACKGROUND` and ``feeds`` set, nothing
    computed.

    A Reference is set on ``Projection``; a column is set in a copy of its table, which
    the ``Data`` filename Reference then names by its absolute path, so the shipped file
    is never written.  ``feeds`` are ``(feed, value)`` pairs, set after the background.
    """
    model = mx.read_model(model_path(name), name=f"{name}_cap")
    try:
        refs, files = {}, {}
        for feed, value in list(BACKGROUND.get(name, {}).items()) + list(feeds):
            if isinstance(feed, str):
                refs[feed] = value
            else:
                files.setdefault(feed[0], {})[feed[1]] = value
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        for file_ref, columns in files.items():
            shipped = getattr(model.Data, file_ref)
            copy = tmp_path / shipped
            _copy_with_columns(model_path(name).parent / shipped, copy, columns)
            setattr(model.Data, file_ref, str(copy))
    except BaseException:
        model.close()
        raise
    return model


def _rates(tmp_path, case, value):
    """The rates ``case`` reads, on its model read fresh with its ``settings`` set and its
    feed set to ``value``, and the bound each is capped at, as its ``capped`` gives it."""
    model = _read(tmp_path, case.model,
                  list((case.settings or {}).items()) + [(case.feed, value)])
    try:
        rates, bounds = [], []
        for point, cell, args in case.reads:
            space = projection(model, point)
            rates.append(getattr(space, cell)(*args))
            if isinstance(case.capped, str):
                bounds.append(getattr(model.Projection, case.capped))
            elif isinstance(case.capped, tuple):
                bounds.append(getattr(space, case.capped[0])(*case.capped[1]))
            elif callable(case.capped):
                bounds.append(case.capped(model, space))
            else:
                bounds.append(case.capped)
        return rates, bounds
    finally:
        model.close()


def _case_id(case):
    return "-".join([case.model, case.reads[0][1], _feed_id(case.feed),
                     *map(_feed_id, case.settings or {})])


CASE_IDS = [_case_id(case) for case in CASES]


def _is_bound(node):
    """Whether ``node`` is a literal in (0, 1], a rate's bound: a float, or the int 1, which
    the static test refuses wherever it stands."""
    return (isinstance(node, ast.Constant) and type(node.value) in (int, float)
            and 0 < node.value <= 1)


def _caps(name):
    """``name``'s caps, as ``{cell: [(bound, bound second), ...]}``: each ``min`` of two
    arguments one of which is a literal in (0, 1] and the other no ``max`` (a clamp, whose
    floor reads a NaN first), and each ``min`` :data:`NAMED_BOUNDS` names, by its name."""
    path = model_path(name) / "Projection" / "__init__.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    named = NAMED_BOUNDS.get(name, {})
    caps = collections.defaultdict(list)
    for cell in tree.body:
        if not isinstance(cell, ast.FunctionDef):
            continue
        for node in ast.walk(cell):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "min" and len(node.args) == 2):
                continue
            first, last = node.args
            text = [ast.unparse(first), ast.unparse(last)]
            if cell.name in named and named[cell.name] in text:
                caps[cell.name].append((named[cell.name], text[1] == named[cell.name]))
                continue
            clamp = any(isinstance(a, ast.Call) and isinstance(a.func, ast.Name)
                        and a.func.id == "max" for a in node.args)
            if clamp:
                continue
            if _is_bound(last):
                caps[cell.name].append((last.value, True))
            elif _is_bound(first):
                caps[cell.name].append((first.value, False))
    return dict(caps)


def test_every_s_model_has_a_case_or_is_named_without_a_cap():
    """Each S model registered has a case above or is named in ``NO_CAP``, not both."""
    s_models = {name for name in MODELS if not is_sec(name)}
    cased = {case.model for case in CASES}
    assert not NO_CAP & cased, sorted(NO_CAP & cased)
    assert NO_CAP | cased == s_models, (
        f"without a case or a place in NO_CAP: {sorted(s_models - cased - NO_CAP)}; "
        f"not a registered S model: {sorted((NO_CAP | cased) - s_models)}")


@pytest.mark.parametrize("name", sorted(name for name in MODELS if not is_sec(name)))
def test_each_cap_s_writes_is_bound_second_and_has_its_case(name):
    """Every cap in ``name``'s formulas, a ``min`` of a value and a rate's literal bound or
    a bound :data:`NAMED_BOUNDS` names, writes its bound second and as a float, each cap
    :data:`NAMED_BOUNDS` names reads its Reference, and the cases' first reads are the
    caps' cells, one case to a cap: so that a case dropped, a cap added without one, a cap
    put back bound first, bounded by the int 1, or cut off its named bound fails here,
    whatever the reads give.  A model in :data:`NO_CAP` writes none."""
    caps = _caps(name)
    assert [(cell, bound) for cell, sites in sorted(caps.items())
            for bound, second in sites if not second] == []
    assert [(cell, bound) for cell, sites in sorted(caps.items())
            for bound, _ in sites if type(bound) is int] == []
    assert [(cell, bound) for cell, bound in sorted(NAMED_BOUNDS.get(name, {}).items())
            if bound not in [b for b, _ in caps.get(cell, [])]] == []
    found = collections.Counter({cell: len(sites) for cell, sites in caps.items()})
    cased = collections.Counter(case.reads[0][1] for case in CASES if case.model == name)
    assert cased == found, (f"cells capped and not cased: {sorted(found - cased)}; "
                            f"cased and not capped: {sorted(cased - found)}")
    assert (name in NO_CAP) == (not found)


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_a_nan_that_reaches_the_cap_stays_nan(tmp_path, case):
    """With a NaN fed to the product, each rate is the float NaN, not the cap's bound; or,
    where a floor after the cap reads it, the floor's value, ``floored``, to its sign."""
    rates, _ = _rates(tmp_path, case, float("nan"))
    if case.floored is None:
        assert [type(r) is float and math.isnan(r) for r in rates] == [True] * len(rates), (
            list(zip(case.reads, rates)))
    else:
        assert [(type(r), r, math.copysign(1.0, r)) for r in rates] == [
            (float, case.floored, math.copysign(1.0, case.floored))] * len(rates), (
            list(zip(case.reads, rates)))


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_a_product_past_its_bound_is_capped_at_the_float_bound(tmp_path, case):
    """With the product taken past its bound, each rate is the bound, a float: 1.0 and
    not the int 1, unless the case names another."""
    rates, bounds = _rates(tmp_path, case, case.past)
    assert all(type(b) is float and not math.isnan(b) for b in bounds), bounds
    assert [(type(r), r) for r in rates] == [(float, b) for b in bounds], (
        list(zip(case.reads, rates)))


@pytest.mark.parametrize("name", sorted(PREMISES))
def test_the_reads_take_each_branch_with_every_unfed_factor_off_1(tmp_path, name):
    """Each premise of the reads holds on the model as :data:`BACKGROUND` sets it."""
    model = _read(tmp_path, name)
    try:
        for point, cell, args, value in PREMISES[name]:
            if point is None:
                got = getattr(model.Projection, cell)
            else:
                got = getattr(projection(model, point), cell)(*args)
            if value is None:
                assert got != 1.0, (point, cell, args, got)
            elif value == POSITIVE:
                assert got > 0.0, (point, cell, args, got)
            else:
                assert got == value, (point, cell, args, got)
    finally:
        model.close()
