"""House-style conventions every reference model in this library must satisfy.

Each model has its own test module asserting its product behaviour — the technical
notes' worked example, its recursions, its roll-forward identities. This module asserts
the things that are the *same* for all of them, parametrized over
:data:`conftest.MODELS`, so that the house style is enforced once rather than
re-litigated per model. A model registered in ``MODELS`` either conforms or fails here.

What the house style is, and why, is written up in ``products/term_life/model.md``:

* inputs are **external** CSVs beside ``run.py`` — the ``annuallife/TradLife_A`` layout,
  not ``basiclife/BasicTerm_S``'s embedded IOSpec — so the model folder holds nothing but
  formulas and a diff shows logic changes only;
* the CSV readers live in an unparameterized ``Data`` Space, so each file is read once
  per model rather than once per model point;
* every Space and every cells carries a docstring, and the ``Projection`` docstring
  carries the mapping from the technical notes' actuarial symbols to the cells names.

``Term_JP_S`` also asserts several of these for itself, in more specific form (it names
its own input files, its own docstring phrases). That overlap is deliberate: the checks
here are the general contract, the ones there are that model's particulars.

This module also holds the library's **only** sweep of a model over its whole model point
table. Five of the nine product modules used to run a second one on their own instance of
the same model, and a model point's first evaluation is by far the most expensive thing in
this suite — modelx caches per instance, so the second sweep pays full price to assert what
the first one just asserted. ``test_every_model_point_projects`` below is therefore where
the ``check_*`` cells are called, on every model point rather than on the first alone, and
where the few product assertions that did not generalise live, in
:data:`EXTRA_POINT_ASSERTIONS`. It is also what now covers the four modules that never had
a sweep of their own — 養老保険, 個人年金保険, 医療保険 and 介護保険.  A check documented
not to close on a point would be registered there too, in :data:`CHECK_EXEMPTIONS`, and
each table is keyed by model name.

The module serves two families (JPLIB-SEC-PLAN.md J5, which takes UKLIB-SEC-PLAN.md U5 and
through it USLIB-SEC-PLAN.md D10): the ``_S`` models, and the ``_SEC`` models derived from
them, which run in force at ``t = 0`` and then compile.  Every section but the last holds
for both, and what differs between them is read from the registry rather than assumed: the
name suffix, the ``Projection`` parameter, the files beside the model.  No test indexes
``Projection`` by hand.  The keys come from :func:`jp_registry.point_keys` and the
ItemSpaces from :func:`jp_registry.projection`, so a model indexed by position (``idx``) is
enumerated as correctly as one indexed by label.

The last section holds the conventions of the SEC family alone — the frame on the valuation
clock, the count timings, new business, the in-force columns, the twin identity with S,
and the registry's own consistency — parametrized over the SEC models registered.  They
are registered one product at a time, Term first (JPLIB-SEC-PLAN.md J2, §7), and until
then each of its tests is one case, skipped for an empty parameter set.
"""
import math
import re
from collections import Counter

import modelx as mx
import pytest

from jp_registry import (
    INPUT_FILES, MODELS, is_sec, meta, model_path, point_keys, projection)

def model_files(folder):
    """The model's own file names, ignoring interpreter caches.

    ``__pycache__`` appears inside a model folder as soon as anything *imports* it, which
    is now routine: the autodoc API pages read the cells docstrings by importing
    ``Projection`` and ``Data`` (USLIB-MERGE-PLAN.md D9, a house decision per D8).  Those caches are not part of the
    model and must not make a round-trip comparison fail for anyone who has built the docs.
    """
    return {p.name for p in folder.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts}


ALL = sorted(MODELS)

# The vocabulary every product in the library shares, protection or savings or third
# sector or annuity, cash-value or not. It is deliberately small. Names that are shared only
# within a family — cv_pp and check_cv_roll_fwd across the savings products, the benefit-day
# ledgers across the third-sector ones, pols_lapse wherever there is a lapse decrement — are
# asserted in the family's own test modules, because their *absence* elsewhere is a product
# fact rather than a defect: 定期保険 and 収入保障保険 are 無解約返戻金型 and have no cash
# value at all, and 個人年金保険 has no premium income once the annuity is in payment.
SHARED_CELLS = {
    "model_point", "proj_len", "age", "pols_if",
    "mort_rate", "claims", "expenses", "net_cf", "result_cf",
}


# The grid suffix each model must carry, from the metadata registered in conftest.MODELS.
# lifelib's own libraries use these letters the same way: annuallife/TradLife_A is the
# annual-step model, basiclife/BasicTerm_S and savings/CashValue_SE the monthly ones.
GRID_SUFFIX = {"annual": "_A", "monthly": "_S"}

# The letters an SEC model adds after its grid letter: E, it runs in force at t = 0, as
# basiclife/BasicTerm_SE does; C, it compiles, as basiclife/BasicTerm_SC does.  The family
# decides them and the stage does not (JPLIB-SEC-PLAN.md J1, after USLIB-SEC-PLAN.md D2): a
# model is _SEC from its first commit, while it is still at stage "E", so its name never
# changes when the stage does.
SEC_LETTERS = "EC"


def _flat(doc):
    """Collapse whitespace, so a phrase split across a line break still matches.

    These docstrings are hard-wrapped prose. Searching the raw text for a sentence
    fragment finds it or not depending on where the wrap fell, which makes the assertions
    below test the line breaks rather than the content.
    """
    return re.sub(r"\s+", " ", doc)


def _points(model):
    """Each model point as ``(key, label)``, in table order.

    The key is what :func:`jp_registry.point_keys` gives, and selects the ItemSpace; the
    label is the table's ``point_id``, which is what a message names and what
    :data:`CHECK_EXEMPTIONS` is keyed by.  On a ``point_id`` model the two coincide.  On an
    ``idx`` model the key is the label's position, and keying by label is what keeps an
    exemption, or a message, meaning the same point when the C step changes the parameter.
    """
    return list(zip(point_keys(model), model.Data.model_point_table().index))


@pytest.fixture(scope="module", params=ALL)
def name(request):
    """Each registered model name in turn."""
    return request.param


@pytest.fixture(scope="module")
def read_log(name):
    """The path of every CSV pandas reads while this model is alive.

    ``model`` requests this fixture, and that dependency is the whole trick: it forces the
    counting window open *before* ``mx.read_model``, so the window spans the model's entire
    life and catches every read its formulas trigger, the sweep's included. A counter
    installed after the model has been warmed instead sees nothing, and
    ``test_inputs_are_read_once_not_once_per_model_point`` below then passes vacuously.

    With the window over the sweep the module already runs, the read-once check no longer
    needs an instance of its own: it used to build a second ``<name>_reads`` model and
    re-project every model point purely to count reads, which was the single most expensive
    line in all three suites — a fifth of this one.

    ``name`` is requested so the window is per model rather than per module.
    """
    import pandas as pd

    reads = []
    original = pd.read_csv

    def counting(*args, **kwargs):
        reads.append(str(args[0]).replace("\\", "/"))
        return original(*args, **kwargs)

    pd.read_csv = counting
    try:
        yield reads
    finally:
        pd.read_csv = original


@pytest.fixture(scope="module")
def model(name, read_log):
    """The model itself, read under a distinct instance name and closed afterwards.

    Read inside ``read_log``'s counting window, so that the reads it provokes are counted.
    """
    m = mx.read_model(model_path(name), name=name + "_conv")
    yield m
    m.close()


# ---------------------------------------------------------------------------
# Layout — the model folder holds formulas, the parent holds data


def test_the_model_name_matches_its_folder(name, model):
    """The registry name, the folder on disk and the model's own ``_name`` agree.

    The name is the product's market short name, a country tag and a grid tag —
    ``LTC_JP_S``, ``Term_JP_S`` — rather than anything derivable from the folder slug,
    because ``individual_annuity`` spelled out is unusable in a model name. Japanese products
    carry no settled Latin abbreviation to borrow either, so the short names are chosen
    rather than found; the pairing lives in :data:`jp_registry.MODELS` and is asserted here
    instead of being recomputed.
    """
    assert model_path(name).name == name
    assert model.name.removesuffix("_conv") == name


def test_the_name_carries_the_right_grid_suffix(name):
    """``_A`` for an annual step, ``_S`` for a monthly one, per conftest's metadata.

    The letters follow lifelib: ``annuallife/TradLife_A`` is annual-step, while
    ``basiclife/BasicTerm_S`` and ``savings/CashValue_SE`` are monthly. All the models
    here are scalar single-model-point projections, which is the other thing lifelib's
    ``S`` denotes.

    An SEC model, registered with a ``"twin"``, carries :data:`SEC_LETTERS` after the grid
    letter, so ``_SEC`` on a monthly grid; an S model must not. The suffix is the family's
    and not the stage's, so it is asserted from :func:`jp_registry.is_sec` and never from
    ``"stage"``.
    """
    grid = meta(name)["grid"]
    suffix = GRID_SUFFIX[grid] + (SEC_LETTERS if is_sec(name) else "")
    family = "an SEC" if is_sec(name) else "an S"
    assert name.endswith(suffix), (
        f"{name} is {family} model on a {grid} step, so its name ends {suffix}")


def test_is_sec_is_the_twin_s_presence(monkeypatch):
    """:func:`jp_registry.is_sec` says an entry registered with a ``"twin"`` is SEC, and
    one without is not (J5).

    The suffix test asks it of every registered model, but while every one is S an
    ``is_sec`` that never answered true would pass there, and every SEC test of this suite
    would then find no SEC model to run, the SEC section and the compiled conventions
    skipping on empty parameter sets.  So it is asked here of two entries of its own,
    entered for this test alone, an S model and its SEC twin, as the registry would enter
    them.
    """
    path, entry = MODELS["Term_JP_S"]
    monkeypatch.setitem(MODELS, "Probe_JP_S", (path, dict(entry)))
    monkeypatch.setitem(MODELS, "Probe_JP_SEC",
                        (path, {**entry, "twin": "Probe_JP_S", "stage": "E"}))
    assert is_sec("Probe_JP_SEC"), "is_sec says an entry with a twin is not SEC"
    assert not is_sec("Probe_JP_S"), "is_sec says an entry without a twin is SEC"


def test_the_name_carries_the_country_tag(name):
    """Every model in this library is Japan and says so, ahead of the grid tag."""
    assert "_JP_" in name, f"{name} does not carry the _JP country tag"


def test_model_folder_holds_formulas_only(name):
    """Inputs are external: the model folder carries no data of any kind.

    No IOSpec (``_data/``), no embedded CSVs, no pickles — only the serialized formulas.
    This is the ``annuallife/TradLife_A`` layout, as opposed to ``basiclife/BasicTerm_S``,
    which stores its inputs inside the model.
    """
    folder = model_path(name)
    assert not (folder / "_data").exists()
    for pattern in ("*.pickle", "*.csv", "*.xlsx", "*.xls"):
        assert not list(folder.rglob(pattern)), f"{name}: data inside the model folder"
    assert {p.name for p in folder.iterdir() if p.is_file()} == {
        "__init__.py", "_system.json"}


# What an SEC model needs beside it on top of what its twin does: its own runner, notes and
# model point table (JPLIB-SEC-PLAN.md J1 and J8, after USLIB-SEC-PLAN.md D8 and D9). They
# share the S model's directory, under names that cannot collide with the S files. At
# stage "EC" it needs mx2cy's two inputs too, the sample run that types its cells and the
# spec that sizes their caches (USLIB-SEC-PLAN.md §6.1; JPLIB-SEC-PLAN.md J2).
SEC_COMPANION_FILES = ("run_sec.py", "model-sec.md", "model_point_table_sec.csv")
EC_COMPANION_FILES = ("sample_sec.py", "spec_sec.py")


def test_the_model_ships_with_its_inputs_and_a_runner(name):
    """Every model directory carries its CSVs, a run.py and a model.md beside the model.

    An SEC model lives in its twin's directory, so it has those already, and needs
    :data:`SEC_COMPANION_FILES` beside them as well, and :data:`EC_COMPANION_FILES` from
    stage ``"EC"`` on.
    """
    parent = model_path(name).parent
    csvs = {p.name for p in parent.iterdir() if p.suffix == ".csv"}
    assert "model_point_table.csv" in csvs, f"{name}: no model point table"
    assert (parent / "run.py").is_file()
    assert (parent / "model.md").is_file()
    if is_sec(name):
        needed = SEC_COMPANION_FILES + (
            EC_COMPANION_FILES if meta(name).get("stage") == "EC" else ())
        missing = [f for f in needed if not (parent / f).is_file()]
        assert not missing, f"{name}: no {', '.join(missing)} beside the model"


def test_input_dir_resolves_to_the_parent(name, model):
    """``input_dir()`` is derived from where the model was read, not hard-coded.

    This is what lets the model work from any checkout location.
    """
    assert model.Data.input_dir() == model_path(name).parent


def _filenames(model):
    """The filename References of a model's ``Data``: every one whose value is a str."""
    return {value for value in model.Data.refs.values() if isinstance(value, str)}


def _siblings(name):
    """The other registered models whose folders sit in ``name``'s product directory."""
    parent = model_path(name).parent
    return [n for n in ALL if n != name and model_path(n).parent == parent]


def test_every_csv_beside_the_model_is_actually_read(name, model):
    """No orphan input files: each CSV in the directory backs a filename Reference.

    A CSV nobody reads is either dead weight or a wiring bug, and both look identical
    from the outside.

    "Nobody" is every registered model in the directory, not this one alone. An SEC model
    shares its twin's directory and reads its own ``model_point_table_sec.csv`` beside the
    S table, so each of the two models leaves a CSV the other never opens, and neither is
    an orphan. The siblings are read only for their References — none is evaluated, so the
    read-once count below sees nothing of them — and closed straight away.
    """
    parent = model_path(name).parent
    on_disk = {p.name for p in parent.iterdir() if p.suffix == ".csv"}
    referenced = _filenames(model)
    for sibling in _siblings(name):
        other = mx.read_model(model_path(sibling), name=sibling + "_sibling")
        try:
            referenced |= _filenames(other)
        finally:
            other.close()
    assert on_disk <= referenced, (
        f"{name}: CSVs no model in {parent.name}/ references "
        f"{sorted(on_disk - referenced)}")


# ---------------------------------------------------------------------------
# The Data / Projection split


def test_the_model_has_exactly_data_and_projection(model):
    assert set(model.spaces) == {"Data", "Projection"}


def test_projection_is_parameterized_as_registered(name, model):
    """``Projection`` takes the parameter the registry names, ``point_id`` by default.

    That is every S model, and every SEC model at stage ``"E"``; a compiled SEC model takes
    ``idx``, the position of the point in the ``Data`` vectors, as
    ``basiclife/BasicTerm_SC`` does. :func:`jp_registry.point_keys` decides between labels
    and positions from the model itself, so this is what holds the registry to the model,
    and the other way round.
    """
    expected = meta(name).get("param", "point_id")
    assert model.Projection.parameters == (expected,), (
        f"{name}: Projection takes {model.Projection.parameters}, registered {expected!r}")


def test_projection_shares_one_data_space(model):
    """``data`` resolves to the single Data Space from every ItemSpace."""
    keys = point_keys(model)
    assert projection(model, keys[0]).data is model.Data
    if len(keys) > 1:
        assert projection(model, keys[0]).data is projection(model, keys[1]).data


def test_readers_and_filenames_belong_to_data_alone(model):
    """The CSV readers and their filename References live in Data, not Projection.

    Projection is parameterized, so a reader placed there would be re-evaluated for every
    model point. Keeping them in Data is what makes the read-once property below hold.
    """
    assert "input_dir" in model.Data.cells
    files = {r for r in model.Data.refs if r.endswith("_file")}
    assert files, f"{model.name}: Data holds no filename References"
    assert not (files & set(model.Projection.refs))
    assert "input_dir" not in model.Projection.cells


# The read-once property this arrangement buys is asserted under *Behaviour* below, after
# the sweep whose reads it counts.


# ---------------------------------------------------------------------------
# Documentation


def test_every_space_is_documented(model):
    """Each Space carries a docstring, and the model docstring names every one of them.

    This is the guard against the docstrings describing a structure the model no longer
    has: adding or removing a Space without saying so in the model docstring fails here.
    """
    assert model.doc
    for space in model.spaces:
        assert model.spaces[space].doc, f"{model.name}.{space} has no docstring"
        assert space in model.doc, f"{model.name} docstring does not name Space {space}"


def test_every_cells_is_documented(model):
    """No undocumented cells anywhere in the library."""
    undocumented = [
        f"{space}.{cells}"
        for space in model.spaces
        for cells in model.spaces[space].cells
        if not model.spaces[space].cells[cells].doc
    ]
    assert not undocumented, f"{model.name}: undocumented cells {undocumented}"


def test_the_model_docstring_carries_the_house_disclaimers(model):
    """Claims a reader relies on, asserted so they cannot go stale silently."""
    doc = _flat(model.doc)
    assert "mechanics demonstration" in doc, "missing the not-a-pricing-result warning"
    assert "external" in doc, "does not say the inputs are external files"
    assert "once per model" in doc, "does not say why the Data Space exists"


def test_the_projection_docstring_carries_the_symbol_map(model):
    """Projection holds the technical notes' symbol-to-cells mapping table.

    The notes use compact actuarial symbols; the cells use lifelib names. For a reader
    holding the notes next to the model that mapping is the most useful thing in the
    file, so its absence is a defect rather than a matter of taste.
    """
    doc = _flat(model.Projection.doc)
    assert "Notes symbol" in doc
    for cells in ("proj_len", "model_point"):
        assert cells in doc, f"{cells} missing from the Projection symbol map"


def test_the_data_docstring_explains_the_input_arrangement(model):
    doc = _flat(model.Data.doc)
    assert "TradLife_A" in doc, "does not name the layout it follows"
    for cells in ("input_dir", "model_point_table"):
        assert cells in doc


# ---------------------------------------------------------------------------
# Naming


def test_the_shared_cells_names_are_present(model):
    """The vocabulary common to every product must not drift apart between models."""
    names = set(model.Projection.cells) | set(model.Projection.refs)
    assert SHARED_CELLS <= names, f"{model.name} missing: {sorted(SHARED_CELLS - names)}"


def test_cells_names_are_lower_snake_case(model):
    """lifelib names are lower snake case; a CamelCase cells is a naming slip."""
    bad = [
        f"{space}.{cells}"
        for space in model.spaces
        for cells in model.spaces[space].cells
        if not re.fullmatch(r"[a-z][a-z0-9_]*", cells)
    ]
    assert not bad, bad


# Names a cross-model review retired because they gave one concept two spellings, or one
# spelling two concepts. Each maps to the name that won and why it won. Reintroducing one
# is how the library drifts back apart, so it fails here.
#
# The register is shared across all three libraries, and the reasons record where each
# collision was found — so some of them name a US or UK model. That is provenance, not a
# stale reference: the name lost there, and it stays lost here.
RETIRED_NAMES = {
    # Inherited from the shared register.
    "lapse_rate_ann": "lapse_rate (annual), with lapse_rate_mth for the monthly rate",
    "free_wd_used_pp": "wd_free_pp, the fixed-deferred-annuity chassis name",
    "free_wd_taken_pp": "wd_free_pp",
    "prem_net_pp": "prem_to_av_pp (prem_net_pp collided with WholeLife_US_S.premium_net_pp)",
    "mort_a_e_factor": "mort_be_factor in this library — see mort_ae_factor below",
    "ae_factor": "mort_be_factor in this library — see mort_ae_factor below",
    "omega": "omega_age",
    "check_tol": "roll_fwd_tol (it is a tolerance, not a check)",
    # Settled by the jplib cross-model review. Every one of these was a real collision
    # found across the nine models, not a matter of taste: one concept under two names, or
    # one name over two concepts.
    "mort_ae_factor": (
        "mort_be_factor — this library adjusts a *valuation* table to a best estimate, "
        "which is not an actual-to-expected ratio; mort_ae_factor stays live in uslib for "
        "that different quantity"
    ),
    "mort_adj": "mort_be_factor (attested in neither sister library)",
    "mort_rate_table": "mort_rate_at_age for a lookup keyed by age, mort_rate_base(t) for the rate in period t",
    "mort_table_rate": "mort_rate_at_age (the word order was the only difference)",
    "mort_rate_tab": "mort_rate_at_age",
    "premium_net_pp": (
        "prem_net_level_pp — a net *level* premium is a pricing quantity that never "
        "becomes a cash flow, while WholeLife_US_S.premium_net_pp is the premium actually "
        "collected after the dividend offset"
    ),
    "premium_net_at": "prem_net_level_at",
    "prem_pp_mth": "premium_mth_pp (monthly), with premium_pp for the annual amount",
    "prem_period_m": "prem_mode_months (it is a payment frequency, not a paying term)",
    "check_pols_if": "check_pols_roll_fwd, the name eleven uslib and uklib models already use",
    "check_lives_if": "check_lives_roll_fwd, matching SPIA_US_S / DIA_US_S / PA_UK_S",
    "pols_init": "pols_if_init",
    "sel_lapse_lam": "sel_lapse_lambda",
    "value_tol": "val_tol",
    "loan_bal": "loan_pp, the 契約者貸付 balance on the savings chassis",
    "pols_expiry": (
        "pols_maturity — the count whose cover ends at the scheduled end of the contract, "
        "whether or not anything is paid for it; any payment is claims(t, 'MATURITY'). "
        "BasicTerm_S and Term_UK_S both use it that way"
    ),
    "check_cf_ledger": "check_net_cf, the spelling five of the nine already used",
    "check_cf_ledger_resid": "check_net_cf_resid",
}

RETIRED_COLUMNS = {
    "claims_surr": "claims_lapse, matching the kind argument that produces it",
    "claims_wd": "withdrawals - a withdrawal is an owner election, not a claim",
    "claims_commute": "claims_commutation, matching the COMMUTATION kind that produces it",
    "claims": (
        "the claims_* split columns — a cash flow statement must not publish its own "
        "subtotal beside its parts, or the columns stop summing to net_cf without knowing "
        "which to skip. The claims(t) cells stays; only the column goes"
    ),
}


def test_no_retired_names(model):
    """Names the cross-model review settled against must not come back."""
    present = (set(model.Projection.cells) | set(model.Projection.refs)) & set(RETIRED_NAMES)
    assert not present, {n: f"use {RETIRED_NAMES[n]}" for n in present}


def test_lapse_rate_is_the_annual_rate(name, model):
    """``lapse_rate`` is annual and ``lapse_rate_mth`` monthly, as for mort_rate.

    Three models briefly used ``lapse_rate`` for the *monthly* rate while still spelling
    the monthly mortality rate ``mort_rate_mth``, so one model had two conventions in it.

    The sample is the first month of the first three policy years on the library's 0-based
    monthly frame — ``t = 0, 12, 24`` — and each is guarded by ``t < proj_len()``, the
    exclusive end of the frame.
    """
    cells = set(model.Projection.cells)
    if "lapse_rate_mth" not in cells:
        pytest.skip(f"{name} has no monthly lapse rate")
    assert "lapse_rate" in cells, "lapse_rate_mth exists without an annual lapse_rate"
    proj = projection(model, point_keys(model)[0])
    for t in (0, 12, 24):
        if t < proj.proj_len():
            ann, mth = proj.lapse_rate(t), proj.lapse_rate_mth(t)
            if ann > 0:
                assert mth < ann, f"t={t}: monthly {mth} not below annual {ann}"


# ``check_*`` takes no argument and returns a bool, as in CashValue_SE, with the per-``t``
# residual under ``<name>_resid(t)``. That contract is asserted inside the sweep under
# *Behaviour* below rather than in a test of its own: run separately it was the first test
# to touch the shared instance, and so paid a model point's cold projection to assert one
# bool. *Which* checks each model must publish is a product fact and stays in the product
# module, because generic discovery cannot notice a check that has disappeared.


def test_result_cf_column_conventions(model):
    """One column vocabulary across the library, so two models can be read side by side."""
    proj = projection(model, point_keys(model)[0])
    columns = list(proj.result_cf().columns)
    for col in columns:
        assert re.fullmatch(r"[a-z][a-z0-9_]*", col), f"{col} is not lower_snake_case"
        assert col not in RETIRED_COLUMNS, f"{col}: use {RETIRED_COLUMNS.get(col)}"
    assert columns[0] == "pols_if", f"{columns[0]!r} precedes pols_if"
    assert "net_cf" in columns


def test_net_cf_is_income_positive(model):
    """``net_cf`` carries one sign across every model in the library: income less outgo.

    Where a product's technical notes print the stream outgo-positive, that orientation
    survives verbatim as ``liability_cf`` and
    ``net_cf`` is its negative - so ``result_cf()["net_cf"]`` can be compared and summed
    across the library without checking which product it came from.
    """
    proj = projection(model, point_keys(model)[0])
    if "liability_cf" not in model.Projection.cells:
        pytest.skip("no notes-orientation companion cells")
    df = proj.result_cf()
    assert (df["net_cf"] + df["liability_cf"]).abs().max() == pytest.approx(0.0, abs=1e-9)


# ---------------------------------------------------------------------------
# Behaviour


# What the five product sweeps asserted that the generic sweep below cannot say.
#
# 定期保険, 収入保障保険, 終身保険, 外貨建終身保険 and がん保険 each ran their own sweep over their own
# instance of the same model, under four different names; 養老保険, 個人年金保険, 医療保険 and
# 介護保険 never had one. Most of what the five asserted is said generically below — the
# frame spans the projection, is indexed by ``t``, is free of NaN, publishes one column
# vocabulary, keeps ``pols_if`` non-negative, and every ``check_*`` closes — and a second
# sweep to re-assert it cost a full cold projection of every model point. These two are the
# residue. They are keyed by model name and called with the ItemSpace and the frame the
# sweep has already computed.
#
# This table stays inside jplib because its entries are product facts of Japanese models; the
# frame rule the sweep asserts is the same in every library. The time index ``t`` is 0-based:
# ``t = 0`` is the first period of a policy projected from issue (the issue year on an annual
# grid, the issue month on a monthly one), period ``t`` runs from time ``t`` to time ``t + 1``,
# and the attained age is ``age_at_entry + t`` on an annual grid (``age_at_entry +
# duration(t)``, ``duration(t) = t // 12``, on a monthly one). ``proj_len()`` is the number of
# periods from ``t = 0``, i.e. the exclusive end of the frame: ``result_cf()`` covers
# ``t = t_first, ..., proj_len() - 1``, where ``t_first`` is 0 for a point projected from issue
# and the elapsed periods for an in-force point. This is lifelib's own convention
# (basiclife/BasicTerm_S, savings/CashValue_SE, annuallife/TradLife_A: ``for t in
# range(proj_len())``). A contractual policy year is the 1-based label ``t + 1``
# (``duration(t) + 1`` on a monthly grid) and is derived, never indexed by.


def _income_term_ledgers_stay_non_negative(proj, df):
    """IncomeTerm_JP_S: the annuities-in-payment ledger never goes negative.

    ``annuities_if`` counts the monthly instalments still owed, so a negative value is an
    instalment un-owed rather than a small number.
    """
    assert (df["pols_if"] >= 0.0).all()
    assert (df["annuities_if"] >= 0.0).all()


def _income_term_sec_ledgers_stay_non_negative(proj, df):
    """IncomeTerm_JP_SEC: the policies in cover and the streams in payment never go
    negative.

    IncomeTerm_JP_S's fact on the valuation clock: ``annuities_if`` counts the instalments
    still owed, so a negative value is an instalment un-owed.  With both settlement modules
    on, every claim settled by a lump sum one way or the other, S's ledger is rounding noise
    of either sign, to -3.7e-20 a policy issued (JPLIB-SEC-PLAN.md §6.2), which its
    ledger check passes; so the ledger is held to -1e-15 times the count on the books, the
    policies in cover and the streams carried in, which the model's checks scale by.
    """
    scale = max(proj.policy_count() + proj.annuities_if_init(), 1.0)
    assert (df["pols_if"] >= 0.0).all()
    assert (df["annuities_if"] >= -1e-15 * scale).all()


def _whole_life_opens_on_one_policy(proj, df):
    """WholeLife_JP_S: the frame opens with the whole policy in force."""
    assert (df["pols_if"] >= 0.0).all()
    assert df["pols_if"].iloc[0] == 1.0


def _whole_life_sec_opens_on_its_count(proj, df):
    """WholeLife_JP_SEC: the frame opens, at ``t_entry()``, with the point's whole count in
    force, its paying policies and every APL cohort carried in, or the policies it issues
    then."""
    assert (df["pols_if"] >= 0.0).all()
    carried = sum(proj.pols_apl_init(s) for s in range(proj.apl_cohorts_held()))
    assert df["pols_if"].iloc[proj.t_entry()] == proj.policy_count() + carried


# The key is the model's name, so an SEC model inherits no entry of its twin's; a fact that
# holds of the SEC model too is entered under its own name, in the form the valuation clock
# gives it (USLIB-SEC-PLAN.md §4, *Record — M0*, *Carried into Phase 1*).  Term_JP_SEC has
# none: Term_JP_S has no entry to carry over, and its own facts are held in
# test_term_life_jp_sec.py, its counts and pool against the roll-forwards on every point.
# IncomeTerm_JP_SEC carries IncomeTerm_JP_S's fact under its own name, the ledger held to
# a tolerance where both settlement modules make it noise.
# WholeLife_JP_SEC carries WholeLife_JP_S's: its frame opens on the count on the books, at
# t_entry(), the paying cohort and each APL cohort carried in.
# Endowment_JP_SEC has none: Endowment_JP_S has no entry, and test_endowment_jp_sec.py
# holds its two strands against the roll-forward on every point.
# FXWholeLife_JP_SEC has none: FXWholeLife_JP_S has no entry, and
# test_fx_whole_life_jp_sec.py holds its two strands and its ledgers against the
# roll-forwards on every point.
# Medical_JP_SEC has none: Medical_JP_S has no entry, and test_medical_jp_sec.py
# holds its counts and ledgers against the roll-forwards on every point.
# Cancer_JP_SEC has none: Cancer_JP_S has no entry, and test_cancer_jp_sec.py holds its
# three states, its pipeline and its ledgers against the roll-forwards on every point.
# LTC_JP_SEC has none: LTC_JP_S has no entry, and test_nursing_care_jp_sec.py holds its
# count, its ledgers and its annuity cohorts against the roll-forwards on every point.
# Annuity_JP_SEC has none: Annuity_JP_S has no entry, and test_individual_annuity_jp_sec.py
# holds its count, the annuitant's survival and its balances against the roll-forwards on
# every point.
EXTRA_POINT_ASSERTIONS = {
    "IncomeTerm_JP_S": _income_term_ledgers_stay_non_negative,
    "IncomeTerm_JP_SEC": _income_term_sec_ledgers_stay_non_negative,
    "WholeLife_JP_S": _whole_life_opens_on_one_policy,
    "WholeLife_JP_SEC": _whole_life_sec_opens_on_its_count,
}


# (model, model point) -> the ``check_*`` cells that are documented *not* to close there.
#
# The model point is its table label, ``point_id``, and never the ItemSpace key: on an
# ``idx`` model the key is a position, and an entry keyed by it would quietly move to the
# next point down when the C step changes the parameter.  The model is named, so an SEC
# model inherits no exemption of its twin's.
#
# jplib registers none: every check holds on every point of every model.  An exemption is
# registered rather than skipped, and the sweep asserts the check is actually ``False``
# there. An exemption nobody can see is how a check quietly stops being run; one that has
# silently started passing should be deleted, and this is what says so.
CHECK_EXEMPTIONS = {}


def test_every_model_point_projects(name, model):
    """No model point may sit in the table that the input tables cannot serve.

    A model point the shipped rate tables cannot price raises deep inside a lookup, so
    without this the table quietly documents a capability the model does not have.

    This is the one place in the suite where a model is projected over its whole model point
    table, so it is also where the ``check_*`` cells are called — on every model point rather
    than on the first alone — and where :data:`EXTRA_POINT_ASSERTIONS` and
    :data:`CHECK_EXEMPTIONS` are applied. ``notna`` admits an infinity, so ``net_cf`` is
    checked for one separately; and every point must publish the same columns, or two rows
    of one model's output cannot be read together.

    The frame rule is asserted for every point, and it is one rule for all nine models.
    The time index ``t`` is 0-based: ``t = 0`` is the first period of a policy projected
    from issue (the issue year on an annual grid, the issue month on a monthly one),
    period ``t`` runs from time ``t`` to time ``t + 1``, and the attained age is
    ``age_at_entry + t`` on an annual grid (``age_at_entry + duration(t)``,
    ``duration(t) = t // 12``, on a monthly one). ``proj_len()`` is the number of
    periods from ``t = 0``, i.e. the exclusive end of the frame: ``result_cf()`` covers
    ``t = t_first, ..., proj_len() - 1``, where ``t_first`` is 0 for a point projected
    from issue and the elapsed periods for an in-force point. This is lifelib's own
    convention (``basiclife/BasicTerm_S``, ``savings/CashValue_SE``:
    ``for t in range(proj_len())``). A contractual policy year is the 1-based label
    ``t + 1`` (``duration(t) + 1`` on a monthly grid) and is derived, never indexed by.
    So the index is contiguous from a non-negative ``t_first`` to ``proj_len() - 1``
    inclusive, and ``len(result_cf()) == proj_len() - t_first``.

    The SEC family amends that convention for itself (USLIB-SEC-PLAN.md D3). There ``t``
    counts months from the valuation date, shared by every point however old the policy,
    the months a policy has been in force are ``duration_mth(t)``, and ``t_first`` is 0 for
    every point, which the SEC section at the end of this module asserts. Everything this
    test asserts holds under both conventions, so it runs unchanged over both families.
    """
    checks = [c for c in model.Projection.cells
              if c.startswith("check_") and not c.endswith("_resid")]
    extra = EXTRA_POINT_ASSERTIONS.get(name)
    columns = None
    for key, point_id in _points(model):
        proj = projection(model, key)
        exempt = CHECK_EXEMPTIONS.get((name, point_id), frozenset())
        df = proj.result_cf()
        assert len(df) > 0, f"{model.name}: model point {point_id} projects nothing"
        assert df.index.name == "t", f"{model.name}: result_cf is not indexed by t"
        assert df.index[0] >= 0, (
            f"{model.name}: point {point_id} opens the frame at t = {df.index[0]} < 0")
        assert list(df.index) == list(range(df.index[0], proj.proj_len())), (
            f"{model.name}: point {point_id} does not cover t = {df.index[0]}, ..., "
            f"proj_len() - 1 = {proj.proj_len() - 1} contiguously ({len(df)} rows)")
        assert df.index[-1] == proj.proj_len() - 1, (
            f"{model.name}: point {point_id} ends at t = {df.index[-1]}, not "
            f"proj_len() - 1 = {proj.proj_len() - 1}")
        assert df.notna().all().all(), f"{model.name}: NaN in point {point_id} cash flows"
        assert math.isfinite(df["net_cf"].sum()), (
            f"{model.name}: point {point_id} has an infinite net_cf")
        assert (df["pols_if"] >= -1e-15).all(), (
            f"{model.name}: negative pols_if in point {point_id}")
        if columns is None:
            columns = list(df.columns)
        else:
            assert list(df.columns) == columns, (
                f"{model.name}: point {point_id} publishes different columns")
        for c in checks:
            value = getattr(proj, c)()
            assert isinstance(value, bool), (
                f"{model.name} point {point_id}: {c}() returned "
                f"{type(value).__name__}, not bool")
            if c in exempt:
                assert value is False, (
                    f"{model.name} point {point_id}: {c}() now closes - the exemption in "
                    f"CHECK_EXEMPTIONS is stale and should be deleted")
                continue
            assert value is True, (
                f"{model.name} point {point_id}: {c}() is False - a roll-forward "
                f"identity does not close")
        if extra is not None:
            extra(proj, df)


def test_inputs_are_read_once_not_once_per_model_point(name, model, read_log):
    """N model points must not cause N reads of each input file.

    Projection is parameterized by ``point_id`` (by ``idx`` on a compiled SEC model), so
    every ``Projection[N]`` is a separate ItemSpace with its own cells cache. Readers placed
    there would re-read every file for every policy; in ``Data`` they are evaluated once per
    model.

    Two things make this safe to assert off the shared instance rather than off one built
    for the purpose. The sweep is repeated below, which costs nothing once
    ``test_every_model_point_projects`` has warmed this instance — and is what keeps the
    count complete when it has not, because ``-n`` can put the two tests in different
    workers. And the log is filtered to this model's own input directory, so the copies
    ``test_round_trip_is_stable`` re-reads out of ``tmp_path`` are not miscounted as second
    reads of the same file names.

    The expected file set comes from :data:`jp_registry.INPUT_FILES` rather than from the
    log itself. Asserting only that whatever was read was read once is self-fulfilling: a
    file that stops being read drops out of the ``Counter`` instead of failing, and a
    shortened sweep passes with less coverage rather than louder. ``FXWholeLife_JP_S`` is
    the case in point — it first reads ``fx_path_table.csv`` at model point 7 of 8, so a
    check over the first two points would silently stop covering it.

    The filter is by directory, and an SEC model shares its directory with its S twin, so
    no other model may read from it while this window is open. That is why the twin
    identity reads its S model out of a copy (``twin_model``), and why
    ``test_every_csv_beside_the_model_is_actually_read`` reads its siblings without
    evaluating them. The twin identity also evaluates this model beyond the base sweep,
    and pytest 8 runs it before this test; it takes those reads back out of the log, so
    what is asserted here does not depend on the order (see the SEC section below).
    """
    for key in point_keys(model):
        projection(model, key).result_cf()

    parent = str(model_path(name).parent).replace("\\", "/")
    counts = Counter(path.rsplit("/", 1)[-1] for path in read_log
                     if path.rsplit("/", 1)[0] == parent)
    assert set(counts) == INPUT_FILES[name], (
        f"{name}: read {sorted(counts)}, registered {sorted(INPUT_FILES[name])}")
    assert all(n == 1 for n in counts.values()), counts


def test_round_trip_is_stable(name, model, tmp_path):
    """read -> write -> re-read reproduces the same file set and the same numbers.

    Inputs are external, so they must travel with the model: the CSVs are copied to the
    new parent directory before re-reading. Without that the re-read model loads and then
    fails on first evaluation — which is exactly the trade-off this layout makes, and the
    reason it is worth asserting in both directions.

    ``before`` is taken from the warm ``model`` fixture, which the sweep above has already
    projected, rather than from a third instance projected cold for the purpose. The model
    that is *written*, though, is a fresh pristine read and never the shared one:
    ``mx.write_model`` rebinds ``model.path`` to the destination, which would repoint
    ``Data.input_dir()`` at ``tmp_path`` and clear the cache of an instance every later test
    in this module shares.
    """
    import shutil

    src = model_path(name)
    key = point_keys(model)[0]
    before = projection(model, key).result_cf()
    before_doc = model.Projection.doc

    pristine = mx.read_model(src, name=name + "_rt_src")
    try:
        dest = tmp_path / src.name
        mx.write_model(pristine, str(dest), backup=False)
    finally:
        pristine.close()

    for csv in src.parent.glob("*.csv"):
        shutil.copy(csv, tmp_path / csv.name)

    reread = mx.read_model(dest, name=name + "_rt")
    try:
        after = projection(reread, key).result_cf()
        assert list(after.columns) == list(before.columns)
        assert (after - before).abs().max().max() == pytest.approx(0.0, abs=1e-9)
        assert reread.Projection.doc == before_doc
    finally:
        reread.close()

    assert model_files(dest) == model_files(src)


# ===========================================================================
# The SEC family — in force at t = 0, then compiled (JPLIB-SEC-PLAN.md)
#
# Everything above holds for every registered model. What follows holds for the SEC models
# alone (USLIB-SEC-PLAN.md D10, taken by UKLIB-SEC-PLAN.md U5 and JPLIB-SEC-PLAN.md J5):
# what a model must meet once it takes points already in force at the valuation date, on
# the valuation clock, which no S model can. Each test is parametrized over SEC_MODELS, the
# models registered with a "twin", so with none registered each is one case, skipped for
# its empty parameter set.
#
# They reach their model through the same module-scoped ``name`` and ``model`` fixtures as
# the tests above, by parametrizing ``name`` indirectly at module scope; a fixture of their
# own would pay for a second cold sweep of every SEC point. Where pytest runs them depends
# on its version, and requirements.txt admits any from 8 (both orders were checked on a
# stand-in library at uslib's M0). pytest 9.2 groups module-scoped parameters by value, so
# each test runs after its model's generic tests, on the instance their sweep has warmed.
# Every earlier release groups them by position in their parameter list, and an SEC
# model's position in SEC_MODELS is lower than its position in ALL, so there the section
# runs before its model's generic tests and pays the cold sweep itself, on an instance that
# is read again for those tests unless they follow at once. Each test gets the right model
# either way, because pytest compares the parameter itself before it reuses a fixture.
# Only the read-once window can tell the two orders apart, and only through T1, which
# evaluates the model beyond the base sweep; T1 takes those reads back out of the log (see
# there).
#
# The SEC models are registered one product at a time, Term_JP_SEC first (JPLIB-SEC-PLAN.md
# J2, §7), and each meets this section from the commit that registers it; until M1
# registers Term_JP_SEC, every test here is one case, skipped for its empty parameter set.
# The conventions of stage "EC" alone — the typing guard, no pandas in Projection, the
# compiled model against modelx — are the C step's and are not here: most need a compiled
# build, and they are test_compiled_conventions_jp.py's, which shares the session's build
# through conftest.sec_build.

SEC_MODELS = sorted(n for n in MODELS if is_sec(n))

sec_family = pytest.mark.parametrize("name", SEC_MODELS, indirect=True, scope="module")

# The columns every SEC model point table adds to the S columns it carries over (D5, D6,
# D8): BasicTerm_SE's count and policy clock, then where the generator took the row from.
# And the three kinds of row a generated table holds: the twin of an S row, an S point
# restated in force at a month d, and new business issued after the valuation date.
SEC_COLUMNS = ("policy_count", "duration_mth", "row_kind", "source_policy_id", "source_mth")
ROW_KINDS = {"twin", "derived", "future"}

# The SEC models whose ``pols_if`` is a closing count (USLIB-SEC-PLAN.md D5), as
# SPIA_US_SEC's is in uslib and PA_UK_SEC's in uklib: none in jplib yet.  The registry flag,
# ``closing_pols_if``, is what makes test_pols_if_is_the_count_before_decrements skip, so
# the registry test at the end confines the flag to the models named here: set on any
# other, it would switch that convention off without a word.  A product whose analysis
# finds its count a closing one (JPLIB-SEC-PLAN.md §6) is entered here with its E step.
# Term_JP_SEC is not: its ``pols_if`` is the count before the month's decrements, BEF_DECR,
# that weights row t, as Term_JP_S's is.
# Nor is IncomeTerm_JP_SEC: its ``pols_if`` is BEF_DECR too, and its streams in payment are
# a count of their own, ``annuities_if``, beside it and never summed with it, as
# IncomeTerm_JP_S's are.
# Nor is WholeLife_JP_SEC: its ``pols_if`` is BEF_DECR too, the paying cohort and every APL
# cohort entered at an earlier anniversary, with the month's new business, as
# WholeLife_JP_S's is.
# Nor is Endowment_JP_SEC: its ``pols_if`` is BEF_DECR too, the paying strand with the
# month's new business and the waived strand, as Endowment_JP_S's is.
# Nor is FXWholeLife_JP_SEC: its ``pols_if`` is BEF_DECR too, the paying strand with the
# month's new business and the APL cohort, as FXWholeLife_JP_S's is.
# Nor is Medical_JP_SEC: its ``pols_if`` is BEF_DECR, as Medical_JP_S's is.
# Nor is Cancer_JP_SEC: its ``pols_if`` is BEF_DECR, the never-diagnosed, locked and open
# lives together, as Cancer_JP_S's is.
# Nor is LTC_JP_SEC: its ``pols_if`` is BEF_DECR, the active and the waived lives
# together, as LTC_JP_S's is.
# Nor is Annuity_JP_SEC: its ``pols_if`` is BEF_DECR on both payout forms, the deferral's
# count and the payout's closed form on the count at the switch, as Annuity_JP_S's is.
#
# uslib's other flag of the kind, ``survival_pols_if``, marks a model whose ``pols_if`` is
# weighted by survival, and no jplib model's is, so jp_registry has no such key and nothing
# here reads it. Set on a jplib entry it switches nothing off:
# test_pols_if_is_the_count_before_decrements holds that model to the convention as it
# holds every other, so there is nothing to confine.
CLOSING_POLS_IF = frozenset()


def _base_sweep(model):
    """``result_cf()`` and every ``check_*`` on every point: what INPUT_FILES records.

    ``tools/gen_input_files.py`` records :data:`jp_registry.INPUT_FILES` from exactly this
    sweep, and ``test_every_model_point_projects`` performs it, with its assertions in
    between. On an instance that sweep has already warmed it evaluates nothing.
    """
    checks = [c for c in model.Projection.cells
              if c.startswith("check_") and not c.endswith("_resid")]
    for key in point_keys(model):
        proj = projection(model, key)
        proj.result_cf()
        for c in checks:
            getattr(proj, c)()


def _timing(model, label):
    """The argument that selects timing ``label``: at stage ``"E"``, the string itself.

    The C step turns the timing strings into int References of the same names
    (USLIB-SEC-PLAN.md R9: ``pols_if_at(t, BEF_DECR)``, with ``BEF_NB = 0`` and
    ``BEF_DECR = 1`` in every SEC model), and this passes whichever the model defines, so
    the conventions below read the same at both stages.
    """
    value = model.Projection.refs.get(label)
    return value if isinstance(value, int) else label


@sec_family
def test_every_sec_frame_starts_at_the_valuation_date(name, model):
    """Row 0 of every SEC frame is the valuation month, however old the policy (D3).

    The generic sweep admits any first row ``t_first >= 0``, because an S model on the
    policy clock may open an in-force frame late, on an anniversary, as ``Term_UK_S``'s
    point 8 does in uklib, at 60; no jplib S model does. An SEC model may not. Every frame
    starts at ``t = 0``, so the frames of a block line up row by row and sum into one, and
    a point issued after the valuation date carries zero rows up to its issue month
    instead of starting late.
    """
    late = {}
    for key, point_id in _points(model):
        first = projection(model, key).result_cf().index[0]
        if first != 0:
            late[point_id] = first
    assert not late, f"{name}: frames that open after t = 0, by point: {late}"


@sec_family
def test_pols_if_is_the_count_before_decrements(name, model):
    """``pols_if(t)`` is ``pols_if_at(t, "BEF_DECR")``, at every ``t`` of every frame (D5).

    The library settled ``pols_if(t)`` as the count that weights row ``t``, and this is the
    definition under which an SEC model's ``pols_if`` equals its S twin's on every
    new-business point: the count after the month's new business, before its decrements.
    BasicTerm_SE's own ``pols_if``, its ``BEF_MAT`` count, is not adopted.

    A model registered ``closing_pols_if`` is skipped, as uklib's ``PA_UK_SEC`` is, whose
    ``pols_if`` counts the contracts with an obligation still open at the end of the month,
    which differs from the opening count even in S (UKLIB-SEC-PLAN.md §6.7). The flag would
    skip this test on any model it was set on, so
    ``test_the_sec_entry_agrees_with_its_twin_and_its_stage`` fails any model that carries
    it but those :data:`CLOSING_POLS_IF` names, none in jplib yet.
    """
    if meta(name).get("closing_pols_if"):
        pytest.skip(f"{name}: pols_if is a closing count (USLIB-SEC-PLAN.md D5)")
    bef_decr = _timing(model, "BEF_DECR")
    bad = []
    for key, point_id in _points(model):
        proj = projection(model, key)
        for t in range(proj.proj_len()):
            pols_if, before = proj.pols_if(t), proj.pols_if_at(t, bef_decr)
            if pols_if != before:
                bad.append((point_id, t, pols_if, before))
    assert not bad, (
        f"{name}: pols_if(t) != pols_if_at(t, BEF_DECR) in {len(bad)} months; "
        f"(point, t, pols_if, BEF_DECR) first: {bad[:5]}")


@sec_family
def test_new_business_joins_the_count_before_decrements(name, model):
    """At every ``t``, ``BEF_DECR`` is ``BEF_NB`` plus that month's ``pols_new_biz`` (D5).

    ``pols_if_at(t, "BEF_NB")`` is the count carried in from ``t - 1`` (``pols_if_init()``
    at ``t = 0``), and the month's new business joins it before the month's decrements.
    There is no exception: ``closing_pols_if`` exempts a model from what its ``pols_if``
    means, not from how its timings add up.
    """
    bef_nb, bef_decr = _timing(model, "BEF_NB"), _timing(model, "BEF_DECR")
    bad = []
    for key, point_id in _points(model):
        proj = projection(model, key)
        for t in range(proj.proj_len()):
            before = proj.pols_if_at(t, bef_decr)
            carried, new = proj.pols_if_at(t, bef_nb), proj.pols_new_biz(t)
            if before != carried + new:
                bad.append((point_id, t, before, carried, new))
    assert not bad, (
        f"{name}: BEF_DECR != BEF_NB + pols_new_biz in {len(bad)} months; "
        f"(point, t, BEF_DECR, BEF_NB, pols_new_biz) first: {bad[:5]}")


@sec_family
def test_new_business_enters_once_at_its_policy_count(name, model):
    """Over the frame ``pols_new_biz`` sums to ``policy_count`` if issued in it, else to 0.

    ``duration_mth`` is the policy's age in months at ``t = 0`` (D4): positive in force, 0
    for a policy issued at ``t = 0``, ``-k`` for one issued ``k`` months later. A point
    enters the books once. Issued at or after the valuation date, its whole count is new
    business in its issue month; already in force, it is on the books from the start, as
    ``pols_if_init()``, and has no new business at all. Both are read from the SEC table.
    """
    table = model.Data.model_point_table()
    bad = []
    for key, point_id in _points(model):
        proj = projection(model, key)
        total = sum(proj.pols_new_biz(t) for t in range(proj.proj_len()))
        duration = table.at[point_id, "duration_mth"]
        expected = table.at[point_id, "policy_count"] if duration <= 0 else 0.0
        if not math.isclose(total, expected, rel_tol=1e-12, abs_tol=1e-12):
            bad.append((point_id, duration, total, expected))
    assert not bad, (
        f"{name}: new business over the frame is not the issued count; "
        f"(point, duration_mth, sum of pols_new_biz, expected): {bad}")


@sec_family
def test_nothing_happens_before_issue(name, model):
    """Before issue every ``result_cf`` column is zero, and no row anywhere is NaN (D4).

    A point issued ``k`` months after the valuation date still opens its frame at
    ``t = 0``, and rows ``0 .. k-1`` are the months before the policy exists. Every state
    variable is zero there, so every cash flow is, and they must be zeros rather than NaN:
    a block sums its points row by row, and one NaN would blank that row for all of them.
    """
    table = model.Data.model_point_table()
    bad = {}
    for key, point_id in _points(model):
        df = projection(model, key).result_cf()
        issue = -table.at[point_id, "duration_mth"]
        before = df[df.index < issue]
        live = [c for c in df.columns if not (before[c] == 0).all()]
        nan = [c for c in df.columns if df[c].isna().any()]
        if live or nan:
            bad[point_id] = {"nonzero before issue": live, "NaN": nan}
    assert not bad, f"{name}: by point, the columns at fault: {bad}"


@sec_family
def test_the_sec_table_carries_the_in_force_columns(name, model):
    """The SEC table has the in-force interface and every row's provenance (D5, D8).

    ``policy_count`` and ``duration_mth`` are BasicTerm_SE's two columns. ``row_kind``,
    ``source_policy_id`` and ``source_mth`` record where the generator took the row from:
    the ``"twin"`` of an S row, an S point restated in force at a month ``d``
    (``"derived"``), or new business issued after the valuation date (``"future"``). SEC
    month ``t`` corresponds to month ``t + source_mth`` of the source policy in S.

    A row the generator read from S under References of its own, a row of the spec's
    ``derived_refs``, records them in ``source_refs``, a fourth column the generator writes
    to such a spec's table alone (``jp_sec_support.generated_columns``): each Reference and
    its value, as the spec gives them, in the form ``jp_sec_support`` describes them,
    ``rpi_rate 0.05``.  So the rows that carry it are the spec's ``derived_refs`` rows, the
    table's last, each restated from its S point at its month, and it is blank on every
    other row; and the table of a spec without ``derived_refs`` has no such column.
    """
    from jp_sec_support import SEC_SPECS, _reference_settings, generated_columns
    table = model.Data.model_point_table()
    missing = [c for c in SEC_COLUMNS if c not in table.columns]
    assert not missing, f"{name}: the model point table has no {missing}"
    unknown = sorted({str(k) for k in table["row_kind"] if k not in ROW_KINDS})
    assert not unknown, f"{name}: row_kind {unknown} is none of {sorted(ROW_KINDS)}"
    spec = SEC_SPECS.get(name)
    if spec is None:
        return
    carried = "source_refs" in table.columns
    written = "source_refs" in generated_columns(spec)
    assert carried == written == bool(spec.derived_refs), (name, list(table.columns))
    if not spec.derived_refs:
        return
    named = table["source_refs"]
    read = named[named.notna()]
    want = [_reference_settings(refs) for refs in spec.derived_refs.values()]
    assert list(read) == want, f"{name}: source_refs {list(read)}, the spec's {want}"
    assert list(read.index) == list(table.index[-len(want):]), list(read.index)
    for (p, d), label in zip(spec.derived_refs, read.index):
        row = table.loc[label]
        assert (row["row_kind"], row["source_policy_id"], int(row["source_mth"])) == (
            "derived", table.at[p, "policy_id"], d), (name, label)


@pytest.fixture(scope="module")
def twin_model(name, tmp_path_factory):
    """The S twin of SEC model ``name``, read out of a copy of their product directory.

    Out of a copy, because the twin reads the same CSVs from the same directory as the SEC
    model, and ``read_log`` attributes a read to a model by its directory alone. Read in
    place, the twin's reads would count against the SEC model, whose read-once assertion
    would then see ``model_point_table.csv``, which the SEC model never opens, and every
    shared table twice. Read out of ``tmp_path`` they are not counted at all, as
    ``test_round_trip_is_stable``'s are not. The copy holds the same formulas and the same
    CSVs, so it projects the same numbers; only its ``input_dir()`` differs.
    """
    import shutil

    twin = meta(name)["twin"]
    src = model_path(twin)
    dest = tmp_path_factory.mktemp(twin)
    shutil.copytree(src, dest / src.name, ignore=shutil.ignore_patterns("__pycache__"))
    for csv in src.parent.glob("*.csv"):
        shutil.copy(csv, dest / csv.name)
    m = mx.read_model(dest / src.name, name=twin + "_twin")
    yield m
    m.close()


# The cells T1 compares at an absolute floor, by SEC model, each with its reason.  Every
# other cell is held to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T1,
# precised at uslib's M13): twin_mismatches' default floor of 1e-9 passes any error in a
# count below 1e-9, and uslib's twins held counts in force down to 1e-13.  A product that
# needs a floor enters the cell here with its floor and the reason its two models round
# apart, as uslib's DIA and RILA and uklib's Term and IP did.  jplib's need none where
# sum() compensates: Term_JP_SEC's twins are Term_JP_S's floats in every cell, its five
# residuals among them, since each is S's own expression on the same values, and each of
# its sums, the 復活 pool's, the cohort's share of it and the premium extension's means,
# is S's sum() written out as it adds floats from Python 3.12, Neumaier's compensation,
# over the same terms in the same order.
# IncomeTerm_JP_SEC's twins are IncomeTerm_JP_S's floats in every cell where sum()
# compensates, its seven residuals among them: its two sums, the streams ending at expiry
# and the claims total, are S's sum() written out as it adds floats from Python 3.12,
# Neumaier's compensation, over the same terms in the same order, the first after an
# opening column of 0.0 on a twin (the C step, M16; at stage "E" they were S's own sum()).
# WholeLife_JP_SEC's twins are WholeLife_JP_S's floats in every cell where sum()
# compensates, its six residuals among them: its cohort sums are S's sum() written out as it
# adds floats from Python 3.12, Neumaier's compensation, over the same terms in the same
# order, and its claims total S's two kinds left to right, sum()'s float on any Python (the
# C step, M4; at stage "E" the cohort sums were S's own sum()); and its value loops S's
# recursions' products in S's order.
# Endowment_JP_SEC's twins are Endowment_JP_S's floats in every cell where sum()
# compensates, its six residuals among them: its sums, the claims' total and the value
# construction's, are S's sum() written out as it adds floats from Python 3.12, Neumaier's
# compensation, over the same terms in the same order (the C step, M6; at stage "E" they
# were S's own sum()); and its survival loop S's recursion's products in S's order.
# FXWholeLife_JP_SEC's twins are FXWholeLife_JP_S's floats in every cell under either
# sum(), each to the bit, its five residuals among them: its one sum, the count's
# roll-forward's total, is S's sum() written out as it adds floats from Python 3.12,
# Neumaier's compensation, over the same terms in the same order (the C step, M8; at stage
# "E" it was S's own sum()), and S holds it in no cell, only in its check's verdict, the
# same bool under either sum(); and its account value, written one cell a month, forms S's
# five cells' floats in S's order (stage "E").
# Medical_JP_SEC's twins equal Medical_JP_S's in value in every cell where sum()
# compensates, each float to the bit, prem_end_month and expiry_age floats where S's are
# ints, its seven residuals among them: its sums, a stay band's four expectations and the
# claims' total, are S's sum() written out as it adds floats from Python 3.12, Neumaier's
# compensation, over the same terms in the same order (the C step, M10; at stage "E" they
# were S's own sum()).
# Cancer_JP_SEC's twins are Cancer_JP_S's floats in every cell at the shipped References
# where sum() compensates, each to the bit, its seven residuals among them: the claims'
# total is S's sum() written out as it adds floats from Python 3.12, Neumaier's
# compensation, over the nine kinds in S's order (the C step, M12; at stage "E" it was S's
# own sum()), and the cash flow residual's claims are added left to right, as S's sum()
# adds the numpy floats of result_cf()'s row on any Python.  With void_adjust on, they part
# from month 3 by an ulp in lapse_cum, which SEC adds on the cohort's share where S adds
# its counts over pols_if_init(): at most 1.2e-15 of a cell, net_cf 4.5e-13 by
# cancellation, which T2's 1e-9 holds (M11's review).
# LTC_JP_SEC's twins are LTC_JP_S's floats in every cell on any Python, each to the bit,
# its four residuals among them: LTC_JP_S calls no sum(), its claims' total an explicit
# left-to-right + of three kinds, which SEC keeps in S's order (JPLIB-SEC-PLAN.md §6.8),
# and SEC's recursions on the shares form S's products in S's order, the count 1.
# Annuity_JP_SEC's twins are Annuity_JP_S's floats in every cell on any Python, each to the
# bit, its seven residuals among them: at stage "E" its three sums, the claims' total over
# four kinds, check_annuity_total's instalments and lapse_rate_mean's weights, are S's own
# sum() over the same terms in the same order, and its recursions form S's products in S's
# order, the count 1.
TWIN_FLOORS = {}

# Python 3.11's sum() adds left to right, uncompensated, and there Term_JP_S's sums round
# apart from Term_JP_SEC's loops in their last bits (JPLIB-SEC-PLAN.md, M2): the two
# residuals that are roundings about zero then part, the pool's in the months of every
# twin and the count's roll-forward on the reinstatement point, by at most 1.2e-16, and no
# other cell T1 compares, a premium's whole yen among them, moves at 1e-9.  There they are
# held to the floor uklib's IP takes (UKLIB-SEC-PLAN.md §6.3, Record -- M8); wherever
# sum() compensates they are held to the bit, and test_term_life_jp_sec.py holds the sums
# themselves by float.hex.
SUM_COMPENSATES = sum([0.1] * 10) == 1.0
if not SUM_COMPENSATES:
    TWIN_FLOORS["Term_JP_SEC"] = {"check_lapse_pool_resid": 1e-9,
                                  "check_pols_roll_fwd_resid": 1e-9}
# test_term_s_floors_hold_exactly_where_sum_adds_left_to_right holds the floors' scope.
# IncomeTerm_JP_S's sums part from IncomeTerm_JP_SEC's loops there too (JPLIB-SEC-PLAN.md,
# M16): the streams ending together at expiry, on seven of the nine twins, and with them
# the three residuals that rebuild the ledger, the instalments to date and the cash flow
# statement out of those streams, each a rounding about zero, by at most 2.1e-17, 4.4e-16
# and 1.2e-13; no other cell T1 compares moves at 1e-9.  They take Term's floor, and
# test_income_guarantee_jp_sec.py holds the sums themselves by float.hex.
if not SUM_COMPENSATES:
    TWIN_FLOORS["IncomeTerm_JP_SEC"] = {"check_annuity_ledger_resid": 1e-9,
                                        "check_annuity_total_resid": 1e-9,
                                        "check_net_cf_resid": 1e-9}
# test_income_term_s_floors_hold_exactly_where_sum_adds_left_to_right holds their scope.
# WholeLife_JP_S's cohort sums part from WholeLife_JP_SEC's loops there too
# (JPLIB-SEC-PLAN.md, M4): on the twins of S's two APL points, 5 and 6, and with them the
# three residuals that rebuild the decrements, the count and the cash flow statement out of
# those sums, each a rounding about zero, by at most 1.1e-16, 1.1e-16 and 9.1e-13; no other
# cell T1 compares moves at 1e-9.  They take Term's floor, and test_whole_life_jp_sec.py
# holds the sums themselves by float.hex.
if not SUM_COMPENSATES:
    TWIN_FLOORS["WholeLife_JP_SEC"] = {"check_decrement_sum_resid": 1e-9,
                                       "check_net_cf_resid": 1e-9,
                                       "check_pols_roll_fwd_resid": 1e-9}
# test_whole_life_s_floors_hold_exactly_where_sum_adds_left_to_right holds their scope.
# Endowment_JP_S's sums part from Endowment_JP_SEC's loops there too (JPLIB-SEC-PLAN.md,
# M6): the claims' total, in the months of seven of the nine twins, and the value's two
# sums, the annuity-due and the education EPV, on every twin.  With them part the two
# residuals that rebuild the cash flow statement and the value's roll-forward out of those
# sums, each a rounding about zero, by at most 2.9e-11 and 1.5e-9, and the value at issue,
# W(0), on the three twins that pay premiums to maturity, 1, 8 and 9, where S's is 0.0 and
# SEC's -2**-31, half the last bit of the sum assured: pol_val_at, pol_val_pp,
# pol_val_pre_pp, reserve_pp and result_val's three value columns at k = 0.  No other cell
# T1 compares moves at 1e-9.  They take Term's floor but the roll-forward, which rounds on
# values of the sum assured's size, 5,000,000 yen on twins 1, 7, 8 and 9, whose last bit
# is 9.3e-10, and takes ten times it; test_endowment_jp_sec.py holds the sums themselves
# by float.hex.
if not SUM_COMPENSATES:
    TWIN_FLOORS["Endowment_JP_SEC"] = {"check_net_cf_resid": 1e-9,
                                       "check_pol_val_roll_fwd_resid": 1e-8,
                                       "pol_val_at": 1e-9, "pol_val_pp": 1e-9,
                                       "pol_val_pre_pp": 1e-9, "reserve_pp": 1e-9,
                                       "result_val": 1e-9}
# test_endowment_s_floors_hold_exactly_where_sum_adds_left_to_right holds their scope.
# Medical_JP_S's claims' total parts from Medical_JP_SEC's loop there too (JPLIB-SEC-PLAN.md,
# M10), in its last bits, in a quarter to a third of the months of eight of the nine twins,
# and with it the residual that rebuilds the cash flow statement out of it, a rounding about
# zero, by at most 1.8e-12; the four stay sums part on no twin, and no other cell T1
# compares moves at 1e-9.  It takes Term's floor, and test_medical_jp_sec.py holds the sums
# themselves by float.hex, on a point whose stay sums part there among them.
if not SUM_COMPENSATES:
    TWIN_FLOORS["Medical_JP_SEC"] = {"check_net_cf_resid": 1e-9}
# test_medical_s_floors_hold_exactly_where_sum_adds_left_to_right holds its scope.
# Cancer_JP_S's claims' total parts from Cancer_JP_SEC's loop there too (JPLIB-SEC-PLAN.md,
# M12), in its last bits, in 2,631 of the 6,744 months of the eight twins, on every twin,
# and with it the residual that rebuilds the cash flow statement out of it, a rounding
# about zero, by at most 1.8e-12; net_cf parts by at most 8.3e-13 of itself, and no other
# cell T1 compares moves at 1e-9.  It takes Term's floor, and test_cancer_jp_sec.py holds
# the total itself by float.hex, on the committed points and on a row where the kinds'
# order shows.
if not SUM_COMPENSATES:
    TWIN_FLOORS["Cancer_JP_SEC"] = {"check_net_cf_resid": 1e-9}
# test_cancer_s_floors_hold_exactly_where_sum_adds_left_to_right holds its scope.

# The new-business twins whose SEC frame ends before their S twin's, by design, each keyed
# by its point_id with the two frames it must have, (SEC's, S's), and by model the cells
# that hold where a frame ends, the cell of the fund that runs out, and the Reference of
# the threshold it is exhausted at.  On such a twin T1 asserts the two frames, and that
# S's first month past the SEC frame opens on a fund above 0 and at or below the threshold,
# the departure's one cause; then compares the twin, cell by cell, at every argument S
# cached before the SEC frame's last month, the months the two frames run alike, and leaves
# those cells, and the months from that one on, to the product module, which compares them
# and states the departure on each S point.  Every other twin, of the same model or
# another, is compared whole, its frames ending together, so a frame cut short anywhere
# else fails here.
#
# An entry is ``{model: {"points": {point_id: (SEC's proj_len(), S's)}, "cells": ...,
# "fund": ..., "threshold": ...}}``, as uklib's ULB_UK_SEC has it, whose frame ends at the
# first month its fund opens at or below a threshold, where its S model ends it at the
# first that opens on exactly 0 or less (UKLIB-SEC-PLAN.md §6.6).  No jplib model's frame
# ends apart from its twin's, so there is none: Term_JP_SEC's ends at end_mth(), Term_JP_S's
# frame from issue, on every twin.
# IncomeTerm_JP_SEC's ends at end_mth() too, IncomeTerm_JP_S's frame from issue, the end of
# the run-off past expiry, on every twin.
# WholeLife_JP_SEC's ends at end_mth() too, WholeLife_JP_S's frame from issue, the first
# month of the terminal age, on every twin.
# Endowment_JP_SEC's ends at end_mth() too, Endowment_JP_S's frame from issue, the end of
# the maturity month, on every twin.
# FXWholeLife_JP_SEC's ends at end_mth() too, FXWholeLife_JP_S's frame from issue, the end
# of the terminal age, on every twin.
# Medical_JP_SEC's ends at end_mth() too, Medical_JP_S's frame from issue, on every
# twin.
# Cancer_JP_SEC's ends at end_mth() too, Cancer_JP_S's frame from issue, the end of the
# terminal age, on every twin.
# LTC_JP_SEC's ends at end_mth() too, LTC_JP_S's frame from issue, the end of the terminal
# age, on every twin.
# Annuity_JP_SEC's ends at end_mth() too, Annuity_JP_S's frame from issue, the certain
# form's last instalment or the life form's first month of the payout table's terminal age,
# on every twin.
TWIN_FRAME_ENDS = {}


def _frame_end_faults(name, point_id, s_proj, sec_proj):
    """Where a twin :data:`TWIN_FRAME_ENDS` names departs from the frames it names.

    Its two frames, ``(SEC's proj_len(), S's)``, must be the entry's, and S's first month
    past the SEC frame must open on a fund above 0 and at or below the SEC model's
    threshold: on a new-business twin that month is the SEC frame's length.
    """
    ends = TWIN_FRAME_ENDS[name]
    frames = (sec_proj.proj_len(), s_proj.proj_len())
    want = ends["points"][point_id]
    if frames != want:
        return [f"the frames are {frames}, (SEC's, S's), not {want}"]
    opened = s_proj.cells[ends["fund"]](frames[0])
    threshold = getattr(sec_proj, ends["threshold"])
    if not 0.0 < opened <= threshold:
        return [f"S's month {frames[0]}, past the SEC frame, opens on {ends['fund']} "
                f"{opened!r}, which is not above 0 and at or below {ends['threshold']}, "
                f"{threshold}"]
    return []


def _before_month(s_proj, last, arg_map):
    """An ``arg_map`` that skips every key S cached at month ``last`` or later, the month
    passed as ``t``, and maps the rest as ``arg_map`` does, the identity where ``None``."""
    def mapped(name, args):
        params = s_proj.cells[name].parameters
        if "t" in params and params.index("t") < len(args):
            t = args[params.index("t")]
            if isinstance(t, int) and not isinstance(t, bool) and t >= last:
                return None
        return args if arg_map is None else arg_map(name, args)
    return mapped


# The floors Term_JP_SEC takes where sum() adds left to right, and nowhere else.
TERM_FLOORS_3_11 = {"check_lapse_pool_resid": 1e-9, "check_pols_roll_fwd_resid": 1e-9}


def test_term_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Term_JP_SEC``'s two residuals exactly where ``sum()`` adds
    floats left to right, as on Python 3.11, and nowhere else.

    :data:`SUM_COMPENSATES` must be ``sum()``'s own answer on this interpreter, which
    ``math.fsum``, rounding once, gives too.  Where it compensates, from Python 3.12, the
    twins are ``Term_JP_S``'s bit for bit and T1 holds every cell with no floor: a floor
    there would hide a residual parted by a loop that no longer sums as ``sum`` does, and
    T1 would pass it on every Python.  Where it does not, the two residuals take
    :data:`TERM_FLOORS_3_11`, no more cells and no wider floor.  T1 itself fails only where
    the condition is inverted and on Python 3.11, which one leg of CI runs; this holds the
    scope on every Python.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    if SUM_COMPENSATES:
        assert "Term_JP_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Term_JP_SEC") == TERM_FLOORS_3_11, TWIN_FLOORS


# The floors IncomeTerm_JP_SEC takes where sum() adds left to right, and nowhere else.
INCOME_FLOORS_3_11 = {"check_annuity_ledger_resid": 1e-9, "check_annuity_total_resid": 1e-9,
                      "check_net_cf_resid": 1e-9}


def test_income_term_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``IncomeTerm_JP_SEC``'s three residuals exactly where
    ``sum()`` adds floats left to right, as on Python 3.11, and nowhere else.

    As :func:`test_term_s_floors_hold_exactly_where_sum_adds_left_to_right` holds Term's:
    where ``sum()`` compensates, from Python 3.12, the twins are ``IncomeTerm_JP_S``'s bit
    for bit and T1 holds every cell with no floor, and where it does not, the three
    residuals take :data:`INCOME_FLOORS_3_11`, no more cells and no wider floor.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    if SUM_COMPENSATES:
        assert "IncomeTerm_JP_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("IncomeTerm_JP_SEC") == INCOME_FLOORS_3_11, TWIN_FLOORS


# The floors WholeLife_JP_SEC takes where sum() adds left to right, and nowhere else.
WHOLE_LIFE_FLOORS_3_11 = {"check_decrement_sum_resid": 1e-9, "check_net_cf_resid": 1e-9,
                          "check_pols_roll_fwd_resid": 1e-9}


def test_whole_life_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``WholeLife_JP_SEC``'s three residuals exactly where
    ``sum()`` adds floats left to right, as on Python 3.11, and nowhere else.

    As :func:`test_term_s_floors_hold_exactly_where_sum_adds_left_to_right` holds Term's:
    where ``sum()`` compensates, from Python 3.12, the twins are ``WholeLife_JP_S``'s bit
    for bit and T1 holds every cell with no floor, and where it does not, the three
    residuals take :data:`WHOLE_LIFE_FLOORS_3_11`, no more cells and no wider floor.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    if SUM_COMPENSATES:
        assert "WholeLife_JP_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("WholeLife_JP_SEC") == WHOLE_LIFE_FLOORS_3_11, TWIN_FLOORS


# The floors Endowment_JP_SEC takes where sum() adds left to right, and nowhere else.
ENDOWMENT_FLOORS_3_11 = {"check_net_cf_resid": 1e-9, "check_pol_val_roll_fwd_resid": 1e-8,
                         "pol_val_at": 1e-9, "pol_val_pp": 1e-9, "pol_val_pre_pp": 1e-9,
                         "reserve_pp": 1e-9, "result_val": 1e-9}


def test_endowment_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Endowment_JP_SEC``'s two residuals and its value at issue
    exactly where ``sum()`` adds floats left to right, as on Python 3.11, and nowhere else.

    As :func:`test_term_s_floors_hold_exactly_where_sum_adds_left_to_right` holds Term's:
    where ``sum()`` compensates, from Python 3.12, the twins are ``Endowment_JP_S``'s bit
    for bit and T1 holds every cell with no floor, and where it does not, the seven cells
    take :data:`ENDOWMENT_FLOORS_3_11`, no more cells and no wider floor.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    if SUM_COMPENSATES:
        assert "Endowment_JP_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Endowment_JP_SEC") == ENDOWMENT_FLOORS_3_11, TWIN_FLOORS


# The floor Medical_JP_SEC takes where sum() adds left to right, and nowhere else.
MEDICAL_FLOORS_3_11 = {"check_net_cf_resid": 1e-9}


def test_medical_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Medical_JP_SEC``'s cash flow residual exactly where
    ``sum()`` adds floats left to right, as on Python 3.11, and nowhere else.

    As :func:`test_term_s_floors_hold_exactly_where_sum_adds_left_to_right` holds Term's:
    where ``sum()`` compensates, from Python 3.12, the twins are ``Medical_JP_S``'s bit for
    bit and T1 holds every cell with no floor, and where it does not, the residual takes
    :data:`MEDICAL_FLOORS_3_11`, no more cells and no wider floor.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    if SUM_COMPENSATES:
        assert "Medical_JP_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Medical_JP_SEC") == MEDICAL_FLOORS_3_11, TWIN_FLOORS


# The floor Cancer_JP_SEC takes where sum() adds left to right, and nowhere else.
CANCER_FLOORS_3_11 = {"check_net_cf_resid": 1e-9}


def test_cancer_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Cancer_JP_SEC``'s cash flow residual exactly where
    ``sum()`` adds floats left to right, as on Python 3.11, and nowhere else.

    As :func:`test_term_s_floors_hold_exactly_where_sum_adds_left_to_right` holds Term's:
    where ``sum()`` compensates, from Python 3.12, the twins are ``Cancer_JP_S``'s bit for
    bit and T1 holds every cell with no floor, and where it does not, the residual takes
    :data:`CANCER_FLOORS_3_11`, no more cells and no wider floor.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    if SUM_COMPENSATES:
        assert "Cancer_JP_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Cancer_JP_SEC") == CANCER_FLOORS_3_11, TWIN_FLOORS


@sec_family
def test_new_business_twins_agree_with_s_cell_by_cell(name, model, twin_model, read_log):
    """T1, the twin identity: on new business the SEC model is its S model (§5.2).

    For every SEC row that is the ``"twin"`` of an S row and issued at ``t = 0``, where the
    two clocks coincide, every cell of the S model must agree with the SEC model's at every
    argument tuple the S cell cached inside its frame in the S model's own sweep, and an S
    cell the SEC model lacks fails. The cells whose meaning SEC changes by design are
    exempt: ``jp_sec_support.TWIN_EXEMPT_DEFAULT``, and the product's own in
    ``jp_sec_support.SEC_SPECS``, where a cell SEC drops is named too. Through this, every
    S worked example, its intermediate cells included, becomes an SEC assertion with no
    golden restated. At stage ``"EC"`` the SEC model spells S's timings and phases as int
    References named as S's strings (R9, R10), and ``jp_sec_support.codes`` maps the one
    onto the other, in S's arguments and in S's values; an argument SEC takes otherwise, a
    total's code for S's ``None`` or a slot for S's month, goes through the spec's
    ``twin_arg_map`` first (R12, R15).

    The identity presumes what every S table in the library holds: each S point counts one
    policy. An SEC model charges per policy issued what its S model may charge once per
    model point, as uslib's Term does its acquisition (USLIB-SEC-PLAN.md §7.1), and on a
    point counting any other number the two then differ by design, in cells no exemption
    can drop without dropping most of what is compared. A product whose S model does so
    says it in its ``SecSpec`` comment, and its module asserts the count.

    The twin of an S row already in force, on the policy clock or in claim, as uklib's
    ``Term_UK_S`` point 8 and ``IP_UK_S`` points in claim are, is not compared here. Its
    SEC frame starts at the valuation date, so it is a splice case, which the product
    module asserts (T2).

    Every cell is compared to 1e-9 relative with no absolute floor, so that an error in a
    count below 1e-9, which late in a long frame is most of what is in force, fails: but
    for :data:`TWIN_FLOORS`, the cells a product names with its floor and its reason.  And
    a twin whose SEC frame ends before S's, by a design :data:`TWIN_FRAME_ENDS` names point
    by point, is held to the two frames it names and to the cause of the departure, and
    compared over the months before the SEC frame's last, where the two run alike, its
    product module holding the rest.

    At least one pair must be compared. Every S table has new-business points, so an empty
    comparison means the twins have gone missing, and a check that compares nothing is how
    coverage disappears without a failure.

    The comparison evaluates the SEC model beyond its base sweep: at every argument tuple S
    cached, and ``jp_sec_support.sweep`` reaches those through every ``result_*`` cells,
    not ``result_cf()`` alone. It does so inside ``read_log``'s window, whose reads
    ``test_inputs_are_read_once_not_once_per_model_point`` holds to
    :data:`jp_registry.INPUT_FILES`, the base sweep's set, and it runs after that test or
    before it depending on the pytest version (see the section comment). A cell only T1
    reaches that reads an input would then fail the read-once test under one pytest and
    pass it under the other, which was shown on a stand-in. So this runs the base sweep
    first, which on a warm instance evaluates nothing, and then takes whatever the
    comparison read back out of the log, and the read-once test sees the same reads in
    either order.
    """
    from jp_sec_support import SEC_SPECS, TWIN_EXEMPT_DEFAULT, codes, sweep, twin_mismatches

    twin = meta(name)["twin"]
    spec = SEC_SPECS.get(name)
    exempt = TWIN_EXEMPT_DEFAULT | (spec.exempt if spec is not None else frozenset())
    arg_map = spec.twin_arg_map if spec is not None else None
    floors = TWIN_FLOORS.get(name, {})
    _base_sweep(model)
    mark = len(read_log)
    try:
        sec_table = model.Data.model_point_table()
        s_table = twin_model.Data.model_point_table()
        s_keys = {point_id: key for key, point_id in _points(twin_model)}
        pairs = [
            (point_id, s_keys[point_id], key)
            for key, point_id in _points(model)
            if sec_table.at[point_id, "row_kind"] == "twin"
            and sec_table.at[point_id, "duration_mth"] == 0
            and point_id in s_keys
            and s_table.at[point_id, "policy_id"] == sec_table.at[point_id, "policy_id"]
        ]
        mismatches = []
        for point_id, s_key, sec_key in pairs:
            s_proj = projection(twin_model, s_key)
            sweep(s_proj)
            sec_proj = projection(model, sec_key)
            pair_map, pair_exempt, found = arg_map, exempt, []
            if point_id in TWIN_FRAME_ENDS.get(name, {}).get("points", {}):
                found += _frame_end_faults(name, point_id, s_proj, sec_proj)
                pair_map = _before_month(s_proj, sec_proj.proj_len() - 1, arg_map)
                pair_exempt = exempt | TWIN_FRAME_ENDS[name]["cells"]
            found += twin_mismatches(s_proj, sec_proj, exempt=pair_exempt | set(floors),
                                     arg_map=pair_map, codes=codes(sec_proj), atol=0.0)
            for cell, floor in floors.items():
                others = set(s_proj.cells) - {cell}
                found += twin_mismatches(s_proj, sec_proj, exempt=others, arg_map=pair_map,
                                         codes=codes(sec_proj), atol=floor)
            mismatches += [f"point {point_id}: {m}" for m in found]
    finally:
        del read_log[mark:]
    assert pairs, f"{name}: no SEC row is the new-business twin of a {twin} row"
    assert not mismatches, (
        f"{name} differs from {twin} in {len(mismatches)} places, first:\n  "
        + "\n  ".join(mismatches[:20]))


@sec_family
def test_the_sec_entry_agrees_with_its_twin_and_its_stage(name):
    """The registry entry is consistent with itself and with its twin (D1, D2, D10).

    The twin is a registered S model in the same product directory, whose input tables the
    SEC model reads rather than copies (D1, JPLIB-SEC-PLAN.md J1), and the SEC model carries
    its name with :data:`SEC_LETTERS` after the grid letter. The stage is ``"E"`` or
    ``"EC"``, and the parameter follows it: ``point_id`` through the E step, and ``idx``
    once the C step has made the model compilable (R4). And ``closing_pols_if``, which
    switches the ``pols_if`` convention off, is the models' that :data:`CLOSING_POLS_IF`
    names alone, none in jplib yet (D5, JPLIB-SEC-PLAN.md J5).
    """
    entry = meta(name)
    if entry.get("closing_pols_if"):
        assert name in CLOSING_POLS_IF, (
            f"{name} is registered closing_pols_if, which skips "
            f"test_pols_if_is_the_count_before_decrements; D5 grants that to "
            f"{', '.join(sorted(CLOSING_POLS_IF)) or 'no jplib model'} alone")
    twin = entry["twin"]
    assert twin in MODELS and not is_sec(twin), (
        f"{name}: its twin {twin!r} is not a registered S model")
    assert model_path(twin).parent == model_path(name).parent, (
        f"{name} is not in {twin}'s product directory, {model_path(twin).parent.name}/")
    assert name == twin + SEC_LETTERS, f"{name} is not named after its twin, {twin}"
    stage = entry.get("stage")
    assert stage in ("E", "EC"), f"{name}: stage {stage!r} is neither 'E' nor 'EC'"
    param = entry.get("param", "point_id")
    expected = {"E": "point_id", "EC": "idx"}[stage]
    assert param == expected, (
        f"{name}: param {param!r} at stage {stage!r}, which takes {expected!r}")
