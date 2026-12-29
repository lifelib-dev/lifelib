"""The S models' caps, sent a NaN and taken past their bound.

DELIB-SEC-PLAN.md §3 puts the bound of every cap of delib's S models second,
``min(q, 1.0)``, as USLIB-SEC-PLAN.md §5.1 step 6 writes it for the SEC models and as
uslib's, uklib's and jplib's S models already hold it: the annual mortality of six
products, Riester's on both sides of the conversion and Pflege's first-order rates among
them; FRV's surrender rate; the share of the *Mindesteigenbeitrag* behind Riester's
*Zulage*; RLV's *Beitragsverrechnung*; and Sofort's payable count.

``min`` keeps its first argument unless a later one compares smaller, and no comparison
with NaN holds, so with its bound first a cap reads a NaN, a missing factor or a blank
cell, as its bound: certain death, a certain surrender or a full state subsidy, with every
flow finite and every check passing.  Bounded by the int ``1`` it also returns an int where
the product passes it.  No shipped point sends a cap a NaN, and either order gives the
bound where a shipped rate passes it, so the products' own test modules can't see how a cap
is written.

So each case reads its model fresh and, before the model computes anything, feeds the
product a NaN and then a value that takes it past its bound.  Every rate it reads must be
the float NaN, then the bound as a float.  A case feeds a Reference on ``Projection``, or a
column of a copy of an input table, written to ``tmp_path`` and named by its absolute path
in the ``Data`` filename Reference, so no shipped file is written.  Every S model registered
has a case or is named in :data:`NO_CAP`, so a model registered later must say which.

Floors keep S's order, and so does every ``min`` whose value already comes first.  Sofort's
``max(certain_floor(t), lives_if(t, 1))`` is one of them: for a single life it reads a NaN as
the floor before the cap is reached, so the NaN case of ``pols_if`` reads a joint point,
whose second life carries the NaN past the floor.  The SEC models' ``Data`` refuses a
non-finite input wherever a cap or a floor reads it (DELIB-SEC-PLAN.md §4).
"""
import csv
import dataclasses
import math

import modelx as mx
import pytest

from de_registry import MODELS, is_sec, model_path, projection


@dataclasses.dataclass(frozen=True)
class Case:
    """One cap: the S model, what feeds it, and the reads the feed reaches.

    ``feed`` is a ``Projection`` Reference by name or ``(Data filename Reference, column)``.
    ``reads`` are ``(point, cell, arguments)``.  ``past`` takes the capped value past its
    bound and ``bound`` is what it is then held to: a number, the name of a ``Projection``
    Reference, or a read ``(cell, arguments)`` of the same point.  ``nan`` and ``past`` turn
    off, as ``False`` and ``None``, the half of a case its reads can't show.
    """

    name: str
    feed: object
    reads: tuple
    past: object = 1e6
    bound: object = 1.0
    nan: bool = True

    @property
    def id(self):
        feed = self.feed if isinstance(self.feed, str) else ".".join(self.feed)
        return "-".join([self.name, feed, self.reads[0][1]])


def _mort(t=11):
    """Point 1's annual and monthly mortality, in the last month of a policy year.

    RV, Basis and Riester put a certain death there: an annual rate of 1 is a monthly 0 in
    the year's other months, so that the annuity is paid for the whole terminal year.
    """
    return ((1, "mort_rate", (t,)), (1, "mort_rate_mth", (t,)))


CASES = [
    Case("KLV_DE_S", "mort_be_factor", _mort()),
    Case("RV_DE_S", ("mort_file", "q_base"),
         ((1, "mort_rate_guar", (0,)),) + _mort()),
    Case("FRV_DE_S", ("lapse_file", "lapse_rate"), ((1, "lapse_rate", (0,)),),
         bound="lapse_cap"),
    Case("Basis_DE_S", "mort_be_factor", _mort()),
    # The accumulation reads one table and factor, the payout phase another.
    Case("Riester_DE_S", "mort_be_factor", _mort()),
    Case("Riester_DE_S", "annuity_mort_be_factor", _mort(t=251)),
    Case("Riester_DE_S", ("model_point_file", "contrib_ratio"),
         ((1, "zulage_granted_pp", (1,)),), bound=("zulage_entitlement_pp", (1,))),
    Case("Sofort_DE_S", ("mort_table_file", "mort_rate"),
         ((1, "mort_rate_tariff", (0,)),) + _mort()),
    Case("Sofort_DE_S", ("mort_table_file", "mort_rate"), ((3, "pols_if", (12,)),),
         past=-0.5, nan=False),
    Case("Sofort_DE_S", ("mort_table_file", "mort_rate"), ((4, "pols_if", (300,)),),
         past=None),
    Case("RLV_DE_S", "decl_scale", ((1, "beitragsverrechnung_rate", ()),), bound="v_max"),
    Case("Pflege_DE_S", ("mort_table_file", "mort_rate"),
         ((1, "tar_mort_rate", (0,)),), bound=1.0 - 1e-12),
    Case("Pflege_DE_S", ("care_file", "mort_mult"),
         ((1, "tar_mort_rate_care", (0, 1)),), past=None),
    Case("Pflege_DE_S", ("care_file", "det_rate"),
         ((1, "tar_det_rate", (0, 1)),), bound=1.0 - 1e-12),
]

#: The S models that cap no rate: BU's and Index's rates are their tables' own, or products
#: that nothing bounds.
NO_CAP = frozenset({"BU_DE_S", "Index_DE_S"})


def _copy_with_column(src, dst, column, value):
    """Copy the CSV ``src`` to ``dst`` with every row's ``column`` set to ``value``.

    A NaN is written blank, as a missing input is, and pandas reads it back as NaN.  The
    other cells are copied as text, so every other value is read as the shipped file's.
    """
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    col = rows[0].index(column)
    for row in rows[1:]:
        row[col] = "" if math.isnan(value) else repr(value)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def _rates(tmp_path, case, value):
    """The rates ``case`` reads with its feed set to ``value``, and the bound of each."""
    model = mx.read_model(model_path(case.name), name=f"{case.name}_cap")
    try:
        if isinstance(case.feed, str):
            setattr(model.Projection, case.feed, value)
        else:
            file_ref, column = case.feed
            shipped = getattr(model.Data, file_ref)
            _copy_with_column(model_path(case.name).parent / shipped, tmp_path / shipped,
                              column, value)
            setattr(model.Data, file_ref, str(tmp_path / shipped))
        rates, bounds = [], []
        for point, cell, args in case.reads:
            space = projection(model, point)
            rates.append(getattr(space, cell)(*args))
            if isinstance(case.bound, str):
                bounds.append(getattr(model.Projection, case.bound))
            elif isinstance(case.bound, tuple):
                bounds.append(getattr(space, case.bound[0])(*case.bound[1]))
            else:
                bounds.append(case.bound)
        return rates, bounds
    finally:
        model.close()


def test_every_s_model_has_a_case_or_is_named_without_a_cap():
    """Each S model registered has a case above or is named in ``NO_CAP``, not both."""
    s_models = {name for name in MODELS if not is_sec(name)}
    cased = {case.name for case in CASES}
    assert not NO_CAP & cased, sorted(NO_CAP & cased)
    assert NO_CAP | cased == s_models, (
        f"without a case or a place in NO_CAP: {sorted(s_models - cased - NO_CAP)}; "
        f"not a registered S model: {sorted((NO_CAP | cased) - s_models)}")


@pytest.mark.parametrize("case", [c for c in CASES if c.nan], ids=lambda c: c.id)
def test_a_nan_that_reaches_the_cap_stays_nan(tmp_path, case):
    """With a NaN fed to the product, each rate is the float NaN, not the cap's bound."""
    rates, _ = _rates(tmp_path, case, float("nan"))
    assert [type(r) is float and math.isnan(r) for r in rates] == [True] * len(rates), (
        list(zip(case.reads, rates)))


@pytest.mark.parametrize("case", [c for c in CASES if c.past is not None],
                         ids=lambda c: c.id)
def test_a_value_past_its_bound_is_capped_at_the_float_bound(tmp_path, case):
    """With the value taken past its bound, each rate is the bound, as a float."""
    rates, bounds = _rates(tmp_path, case, case.past)
    assert [(type(r), r) for r in rates] == [(float, b) for b in bounds], (
        list(zip(case.reads, rates, bounds)))
