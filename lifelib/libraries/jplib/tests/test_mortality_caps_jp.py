"""The S models' caps on their rates, sent a NaN and taken past their bound.

JPLIB-SEC-PLAN.md §9 item 5 puts the bound of every cap of jplib's nine ``_S`` models
second, ``min(q, 1.0)``, as USLIB-SEC-PLAN.md §5.1 step 6 writes it for the ``_SEC``
models, its §8.2 item 4 did for uslib's and UKLIB-SEC-PLAN.md's M0 for uklib's: the
annual mortality of all nine, Endowment's 契約者 and LTC's care state; the lapse rates of
WholeLife, Endowment, FXWholeLife and Annuity; WholeLife's surrender spike at 払込満了,
Endowment's premium default and its waived strand's surrender; Term's renewal decline,
whose bound is ``decline_max``; and LTC's dementia ledger, held at or below the in-force.
``min`` keeps its first argument unless a later one compares smaller, and no comparison
with NaN holds, so with its bound first a cap reads a NaN, a missing factor or a blank
cell, as its bound: certain death, a certain lapse or a whole block paid, with every flow
finite and every check passing; and bounded by the int ``1`` it returns an int where the
product passes it.  No shipped point sends a cap a NaN, and where a shipped point takes a
rate past 1, at the terminal age of Medical, Cancer, LTC and Annuity's life form and on
FXWholeLife's point 7, either order gives the float 1.0, so the products' own test
modules cannot see how a cap is written.

So each case reads its model fresh and, before the model computes anything, feeds the
product a NaN and then a value that takes it past its bound, and every rate it reads,
annual and monthly, must be the float NaN, then the bound as a float: 1.0, or the case's
``capped``, a ``Projection`` Reference (Term's ``decline_max``), a read of the same point
(LTC's in-force) or a number (0.0 where the read is Endowment's waived strand after the
whole of it has surrendered).  A case feeds a Reference on ``Projection``, or a column of
a copy of an input table, written to ``tmp_path`` and read through the ``Data`` filename
Reference.  Most of jplib's factors are model point columns, ``mort_adj``, ``wv_load``,
``lapse_spike``, ``apl_default_mult`` and ``wv_lapse_mult``, and a lapse rate's product
has no factor to feed beside the dynamic multiplier, which a clamp holds below its own
cap, so those cases feed the lapse table; Annuity's mortality factors are rows of its
pricing table, so its case feeds the mortality table.  So that a factor left outside a cap
fails the test, :data:`BACKGROUND` moves off 1 the factors that the shipped inputs hold at
1 where the reads take them: Term's and IncomeTerm's selective-lapsation loading, Term's
renewal elasticity, Endowment's dynamic surrender multiplier, which no shipped point moves
off 1, and Annuity's; and every factor of a product is fed by its case or differs from 1
at one of its reads.  So that a cap on one branch only fails it, the reads take each
branch a product has: Annuity's deferral and payout, each on its own table and factor;
and Cancer's mortality with ``net_of_cancer`` off and on, the case with it on setting the
switch in its ``settings``.  The cap comes first and the scaling after it (§6.7), so that
case's bound is ``1.0 - cancer_death_share``.  :data:`PREMISES` holds the reads to those
branches and factors, so that a change to a shipped point or Reference that would leave a
cap unseen fails here.  And every S model registered has a case or is named in
:data:`NO_CAP`, as uslib's and uklib's modules hold theirs, so that a model registered
later must say which, and a case dropped is missed.

Where a bound is not a literal, putting it second trades one NaN for another: a NaN
bound is lost.  Term's decline then gives the uncapped decline for a NaN ``decline_max``,
and LTC's dementia ledger gives the carried count for a NaN in-force, a NaN that only
inputs the SEC model refuses can give.

Floors keep S's order, as uslib's and uklib's fixes kept theirs: where a value can be
-0.0 against 0.0, or equal its bound as an int, the order is visible.  So do the clamps
``min(cap, max(floor, x))``: Cancer's sex factor, whose bounds are literals, and the
dynamic surrender multipliers of WholeLife, Endowment, FXWholeLife and Annuity, whose cap
is a Reference or a row of a table.  A NaN in the clamped value is lost at the floor,
bound first, whichever order the cap takes.  A NaN cap stays NaN in S's order and would
be lost with the cap second; FXWholeLife's floor, a Reference too, loses a NaN at the cap
in S's order, which returns the cap, and would keep it with the cap second.  No order of
the cap keeps every NaN, so S's stands, and the SEC models' ``Data`` refuses a non-finite
input wherever a cap or a floor reads it (JPLIB-SEC-PLAN.md §4).  IncomeTerm's
living-needs payout, ``max(0.0, min(ln_cap, gross))``, keeps S's order too: in S's order
the cap, bound first, pays ``ln_cap`` for a NaN gross, and with the cap second the floor
would pay 0, so the NaN is lost either way.  Endowment's waived strand reads its capped
rate as ``1.0 - min(r, 1.0)``, so a bound written as the int ``1`` would show there as the
float 0.0 all the same: its bound is the float 1.0, and its case holds the order and the
cap.
"""
import csv
import math

import modelx as mx
import pytest

from jp_registry import MODELS, is_sec, model_path, projection

#: S model -> what is set when the model is read, before any feed, so that the factors the
#: shipped inputs hold at 1 differ from 1 at the reads: a ``Projection`` Reference by
#: name, or ``(Data filename Reference, column)``, set on every row of a copy.
BACKGROUND = {
    # The selective-lapsation loading 1 + lambda max(0, 1 - l(t)/l_ref): a reference count
    # of 2 applies it from the frame's first month, 1.125 at t = 0; and the renewal
    # elasticity jump^beta, 1.87 at the anchor's first renewal at beta = 1.
    "Term_JP_S": {"sel_lapse_lambda": 0.25, "sel_lapse_ref": 2.0, "decline_beta": 1.0},
    "IncomeTerm_JP_S": {"sel_lapse_lambda": 0.25, "sel_lapse_ref": 2.0},
    # The dynamic surrender multiplier min(cap, max(1, ...)) never leaves 1 as shipped,
    # the value staying below the premiums paid: a cap of 0.5 makes it 0.5 on point 6,
    # the one point with the module on.
    "Endowment_JP_S": {"dyn_lapse_cap": 0.5},
    # The dynamic lapse multiplier min(2, max(1, 1 + 20 max(0, i_new - i_d))): a new
    # business rate of 2% against the 1% at issue makes it 1.2.
    "Annuity_JP_S": {("model_point_file", "rate_new"): 0.02},
}

#: Term's reads: the anchor's mortality at issue, on the loading; and its decline at the
#: close of the first ten-year term, month 119, where the premium steps from JPY 11,688 a
#: year to 21,876.
_TERM_MORT = ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))
_TERM_DECLINE = ((1, "decline_rate", (119,)),)

#: Annuity's mortality at t = 0, deferral, on the death-cover table and the factor 0.85,
#: and at t = 420, the first payout month of the anchor, on the payout table and 1.10.
_ANNUITY_MORT = ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)),
                 (1, "mort_rate", (420,)), (1, "mort_rate_mth", (420,)))

#: Each case: the S model; what it feeds, a ``Projection`` Reference by name or
#: ``(Data filename Reference, column)``; the value that takes the product past its bound;
#: the reads, ``(point, cell, arguments)``, each of which the feed reaches and caps;
#: where the bound is not 1.0, ``capped``: a ``Projection`` Reference by name, a read
#: ``(cell, arguments)`` of the same point, a number, or a function of the model and the
#: point; and ``settings``, what the case sets beside :data:`BACKGROUND`, as it does.
CASES = [
    ("Term_JP_S", "mort_be_factor", 1e6, _TERM_MORT),
    ("Term_JP_S", "decline_base", 1e6, _TERM_DECLINE, "decline_max"),
    ("IncomeTerm_JP_S", "mort_be_factor", 1e6,
     ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))),
    ("WholeLife_JP_S", ("model_point_file", "mort_adj"), 1e6,
     ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))),
    ("WholeLife_JP_S", ("lapse_table_file", "lapse_rate"), 1e6,
     ((8, "lapse_rate", (180,)), (8, "lapse_rate_mth", (180,)))),
    ("WholeLife_JP_S", ("model_point_file", "lapse_spike"), 1e6,
     ((1, "lapse_spike_rate", (180,)),)),
    ("Endowment_JP_S", ("model_point_file", "mort_adj"), 1e6,
     ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))),
    ("Endowment_JP_S", ("model_point_file", "wv_load"), 1e6,
     ((2, "mort_rate_ph", (0,)), (2, "mort_rate_ph_mth", (0,)))),
    ("Endowment_JP_S", ("lapse_table_file", "lapse_rate"), 1e6,
     ((6, "lapse_rate", (0,)), (6, "lapse_rate_mth", (0,)))),
    ("Endowment_JP_S", ("model_point_file", "apl_default_mult"), 1e6,
     ((1, "default_rate", (0,)),)),
    ("Endowment_JP_S", ("model_point_file", "wv_lapse_mult"), 1e6,
     ((2, "pols_wv_at", (0, "AFT_DECR")),), 0.0),
    ("FXWholeLife_JP_S", ("model_point_file", "mort_adj"), 1e6,
     ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))),
    ("FXWholeLife_JP_S", ("lapse_table_file", "lapse_rate"), 1e6,
     ((4, "lapse_rate", (0,)), (4, "lapse_rate_mth", (0,)))),
    ("Medical_JP_S", "mort_be_factor", 1e6,
     ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))),
    ("Cancer_JP_S", "mort_be_factor", 1e6,
     ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)))),
    ("Cancer_JP_S", "mort_be_factor", 1e6, ((1, "mort_rate", (0,)),),
     lambda model, space: 1.0 - model.Projection.cancer_death_share,
     {"net_of_cancer": True}),
    ("LTC_JP_S", "mort_be_factor", 1e6,
     ((1, "mort_rate", (0,)), (1, "mort_rate_mth", (0,)),
      (1, "mort_rate_care", (0,)), (1, "mort_rate_care_mth", (0,)))),
    ("LTC_JP_S", "care_mort_mult", 1e6,
     ((1, "mort_rate_care", (0,)), (1, "mort_rate_care_mth", (0,)))),
    ("LTC_JP_S", "dementia_share", 1e6, ((6, "care_dem", (13,)),), ("pols_if", (13,))),
    ("Annuity_JP_S", ("mort_table_file", "mort_rate"), 1e6, _ANNUITY_MORT),
    ("Annuity_JP_S", ("lapse_table_file", "lapse_rate"), 1e6,
     ((1, "lapse_rate", (0,)), (1, "lapse_rate_mth", (0,)))),
]

#: The S models that cap no rate, and so have no case: none, since each of the nine caps
#: its mortality.  uslib's module names two, whose rate is the table's with no factor.
NO_CAP = frozenset()

#: A premise's value for "greater than 0", where a read is a population or a rate whose
#: complement is the factor, and so must not vanish.
POSITIVE = "> 0"

#: S model -> what its reads rely on, each ``(point, cell, arguments, value)``: the
#: branch a read takes; where ``value`` is ``None``, a factor that a case reading it does
#: not feed and that must differ from 1 there; or :data:`POSITIVE`.  A point of ``None``
#: reads the ``Projection`` Reference named ``cell``.
PREMISES = {
    # The decline at month 119 is 0.15 x 21,876 / 11,688: the jump, raised to the
    # elasticity BACKGROUND sets, is off 1 there.
    "Term_JP_S": (
        (1, "sel_lapse_factor", (0,), None), (1, "term_type", (), "nen"),
        (1, "term_months", (), 120), (1, "proj_len", (), 600),
        (1, "prem_pp", (119,), 11688.0), (1, "prem_pp", (120,), 21876.0),
        (1, "decline_rate", (119,), 0.15 * (21876.0 / 11688.0))),
    "IncomeTerm_JP_S": (
        (1, "class_factor", (), None), (1, "sel_lapse_factor", (0,), None),
        (1, "term_m", (), 420)),
    "WholeLife_JP_S": (
        (1, "age", (0,), 30), (1, "omega_age", (), 109),
        (8, "lapse_dyn_factor", (180,), None), (1, "prem_term", (), 15),
        (1, "prem_period_months", (), 180), (1, "is_paid_up", (180,), False)),
    "Endowment_JP_S": (
        (1, "apl_elected", (), True), (1, "prem_period_months", (), 360),
        (2, "waiver", (), True), (2, "prem_period_months", (), 204),
        (2, "pols_wv_at", (0, "BEF_LAPSE"), POSITIVE),
        (6, "dyn_lapse", (), True), (6, "dyn_lapse_factor", (0,), None),
        (6, "proj_len", (), 240)),
    "FXWholeLife_JP_S": ((4, "dyn_lapse", (), True), (4, "lapse_dyn_factor", (0,), None)),
    "LTC_JP_S": (
        (6, "dementia_rider", (), True), (6, "mort_rate_care_mth", (12,), POSITIVE)),
    # The share netted after the cap, so that the bound of the read with
    # ``net_of_cancer`` on is off 1.
    "Cancer_JP_S": ((None, "cancer_death_share", None, POSITIVE),),
    "Annuity_JP_S": (
        (1, "mort_table_name", (0,), "death_cover_2018"),
        (1, "mort_table_name", (420,), "annuity_payout_2007"),
        (1, "mort_be_factor", (0,), None), (1, "mort_be_factor", (420,), None),
        (1, "apl_on", (), False), (1, "lapse_dyn_factor", (0,), None)),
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


def _rates(tmp_path, name, feed, value, reads, capped=1.0, settings=None):
    """The rates ``reads`` names, on ``name`` read fresh with ``settings`` set and ``feed``
    set to ``value``, and the bound each is capped at, as ``capped`` gives it."""
    model = _read(tmp_path, name, list((settings or {}).items()) + [(feed, value)])
    try:
        rates, bounds = [], []
        for point, cell, args in reads:
            space = projection(model, point)
            rates.append(getattr(space, cell)(*args))
            if isinstance(capped, str):
                bounds.append(getattr(model.Projection, capped))
            elif isinstance(capped, tuple):
                bounds.append(getattr(space, capped[0])(*capped[1]))
            elif callable(capped):
                bounds.append(capped(model, space))
            else:
                bounds.append(capped)
        return rates, bounds
    finally:
        model.close()


def _case_id(case):
    settings = case[5] if len(case) > 5 else {}
    return "-".join([case[0], _feed_id(case[1]), *settings])


CASE_IDS = [_case_id(case) for case in CASES]


def test_every_s_model_has_a_case_or_is_named_without_a_cap():
    """Each S model registered has a case above or is named in ``NO_CAP``, not both."""
    s_models = {name for name in MODELS if not is_sec(name)}
    cased = {case[0] for case in CASES}
    assert not NO_CAP & cased, sorted(NO_CAP & cased)
    assert NO_CAP | cased == s_models, (
        f"without a case or a place in NO_CAP: {sorted(s_models - cased - NO_CAP)}; "
        f"not a registered S model: {sorted((NO_CAP | cased) - s_models)}")


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_a_nan_that_reaches_the_cap_stays_nan(tmp_path, case):
    """With a NaN fed to the product, each rate is the float NaN, not the cap's bound."""
    name, feed, _, reads = case[:4]
    settings = case[5] if len(case) > 5 else None
    rates, _ = _rates(tmp_path, name, feed, float("nan"), reads, settings=settings)
    assert [type(r) is float and math.isnan(r) for r in rates] == [True] * len(rates), (
        list(zip(reads, rates)))


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_a_product_past_its_bound_is_capped_at_the_float_bound(tmp_path, case):
    """With the product taken past its bound, each rate is the bound, a float: 1.0 and
    not the int 1, unless the case names another."""
    name, feed, past, reads = case[:4]
    rates, bounds = _rates(tmp_path, name, feed, past, reads, *case[4:])
    assert all(type(b) is float and not math.isnan(b) for b in bounds), bounds
    assert [(type(r), r) for r in rates] == [(float, b) for b in bounds], (
        list(zip(reads, rates)))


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
