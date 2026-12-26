"""House-style conventions every reference model in this library must satisfy.

Each model has its own test module asserting its product behaviour — the technical
notes' worked example, its recursions, its roll-forward identities. This module asserts
the things that are the *same* for all of them, parametrized over
:data:`kr_registry.MODELS`, so that the house style is enforced once rather than
re-litigated per model. A model registered in ``MODELS`` either conforms or fails here.

What the house style is, and why, is written up in ``products/whole_life/model.md``:

* inputs are **external** CSVs beside ``run.py`` — the ``annuallife/TradLife_A`` layout,
  not ``basiclife/BasicTerm_S``'s embedded IOSpec — so the model folder holds nothing but
  formulas and a diff shows logic changes only;
* the CSV readers live in an unparameterized ``Data`` Space, so each file is read once
  per model rather than once per model point;
* every Space and every cells carries a docstring, and the ``Projection`` docstring
  carries the mapping from the technical notes' actuarial symbols to the cells names.

This module also holds the library's **only** sweep of a model over its whole model point
table. A model point's first evaluation is by far the most expensive thing in this suite —
modelx caches per instance, so a second sweep on a second instance pays full price to
assert what the first one just asserted. :func:`test_every_model_point_projects` below is
therefore also where the ``check_*`` cells are called, on every model point rather than on
the first alone, and where the few product assertions that did not generalise live, in
:data:`EXTRA_POINT_ASSERTIONS`.  A check documented not to close on a point would be
registered there too, in :data:`CHECK_EXEMPTIONS`, and each table is keyed by model name.

**On the time index and ``proj_len()``.** Every library in this repository states and
asserts one convention, and this module asserts it for every model point here. The time
index ``t`` is 0-based: ``t = 0`` is the first period of a policy projected from issue
(the issue year on an annual grid, the issue month on a monthly one), period ``t`` runs
from time ``t`` to time ``t + 1``, and the attained age is ``age_at_entry + t`` on an
annual grid (``age_at_entry + duration(t)``, ``duration(t) = t // 12``, on a monthly
one). ``proj_len()`` is the number of periods from ``t = 0``, i.e. the exclusive end of
the frame: ``result_cf()`` covers ``t = t_first, ..., proj_len() - 1``, where
``t_first`` is 0 for a point projected from issue and the elapsed periods for an
in-force point. This is lifelib's own convention (``basiclife/BasicTerm_S``,
``savings/CashValue_SE``: ``for t in range(proj_len())``). A contractual policy year is
the 1-based label ``t + 1`` (``duration(t) + 1`` on a monthly grid) and is derived,
never indexed by.

.. rubric:: The two rulings this library inherits

delib settled two conventions the sister libraries had held only by habit, and krlib
carries both forward as contract rather than restating them as preference:

**``check_net_cf()`` is mandatory.** Every model must publish the identity that
reconstructs ``net_cf(t)`` from its cash flow statement's own published parts, and its
per-``t`` residual at ``check_net_cf_resid(t)``, so that no model's headline number is
reconciled only in prose. See :func:`test_every_model_publishes_check_net_cf`.

**Every assumption CSV carries a ``provenance`` column.** The library's hard rule is that
every quantitative parameter is either source-tagged or marked ``[std]``, and
:func:`test_every_assumption_csv_carries_provenance` makes that a property of the shipped
data rather than of the review that produced it. ``model_point_table.csv`` is exempt,
because a model point is a *configuration* rather than an assumption, and so, from the SEC
models on, are the generated files that hold the same thing: ``model_point_table_sec.csv``,
and a ``*_sec.csv`` companion keyed by ``point_id``, each row one point's opening state
(KRLIB-SEC-PLAN.md KR5; :func:`provenance_exempt`).

.. rubric:: The two rulings this library added

**A provenance cell must carry a tag, not merely text.** delib's ruling asks that the
column exist and be populated; it does not ask what is in it, so ``interpolated`` or
``see notes`` satisfies it while saying nothing a reader can follow. Here every cell in a
``provenance`` column must name its authority in the library's own citation vocabulary —
a bare ``std``/``[std]``, or an ``[S#]``, ``[R#]`` or ``[REG-R#]`` tag resolving against
that product's ``sources.md``. This is the escalation the Korean data forced. **No Korean
mortality table in this library is a published table**: 경험생명표 (*gyeongheom
saengmyeongpyo*, the industry experience life table, currently the 제10회 applied from
2024-04) is produced by 보험개발원 and is **not** published in full — only its summary
statistics are — so every ``mort_table.csv`` here is a [std] construction rather than a
transcription. When *every* row of a file is a standardization, "the column is populated"
stops being a meaningful check and "the row says which authority it stands on" starts
being one. See :func:`test_provenance_cells_carry_a_citation_tag`.

**The age basis is declared in the registry and named in the model.** Korea uses two age
conventions and this library uses both, because its sources do: 보험나이 (*boheom nai*,
insurance age, six-month rounding) is what every rate basis and the 경험생명표 itself are
graduated on, while 만나이 (*man nai*, age last birthday) is what the public statistical
series are published on — 통계청 완전생명표, 국가암등록통계, and the 국민건강보험공단
노인장기요양보험 통계연보 that the three morbidity models are built from. A 만나이 model
point read against a 보험나이 table understates the rate by about half a year of ageing,
and nothing raises when it happens. :data:`kr_registry.MODELS` records the basis per model
and :func:`test_the_projection_docstring_names_the_age_basis` requires the model to say
which one it is on, so the two cannot be confused silently.

.. rubric:: This module was checked against a library it does not govern

Before any krlib model existed, this suite was run against two jplib models —
``Term_JP_S`` and ``WholeLife_JP_S`` — through a throwaway registry pointing at them, to
establish that the general contract here is the contract the sister libraries already
meet. The failures were the intended differences and nothing else: the ``_KR_`` country
tag, the mandatory ``check_net_cf``, the provenance-tag escalation and the age-basis
docstring requirement. Everything else passed unchanged, so a krlib model that satisfies
this module is conforming rather than merely self-consistent.

.. rubric:: Two families: the S models and the SEC models

The module serves two families (KRLIB-SEC-PLAN.md KR5, which takes JPLIB-SEC-PLAN.md J5,
UKLIB-SEC-PLAN.md U5 and through them USLIB-SEC-PLAN.md D10): the ``_S`` models, and the
``_SEC`` models derived from them, which run in force at ``t = 0`` and then compile.  Every
section but the last holds for both, the four rulings above among them, each applied to an
SEC model as to its twin, and what differs between them is read from the registry rather
than assumed: the name suffix, the ``Projection`` parameter, the files beside the model.
No test indexes ``Projection`` by hand.  The keys come from :func:`kr_registry.point_keys`
and the ItemSpaces from :func:`kr_registry.projection`, so a model indexed by position
(``idx``) is enumerated as correctly as one indexed by label.

The last section holds the conventions of the SEC family alone — the frame on the valuation
clock, the count timings, new business, the in-force columns, the twin identity with S,
and the registry's own consistency — parametrized over the SEC models registered.  They
are registered one product at a time, Term first (KRLIB-SEC-PLAN.md KR2, §7), and until
then each of its tests is one case, skipped for an empty parameter set.
"""
import ast
import csv
import math
import pathlib
import re
from collections import Counter

import modelx as mx
import pytest

from kr_registry import (
    INPUT_FILES, LIB, MODELS, is_sec, meta, model_path, point_keys, projection)


def model_files(folder):
    """The model's own file names, ignoring interpreter caches.

    ``__pycache__`` appears inside a model folder as soon as anything *imports* it, which
    is now routine: the autodoc API pages read the cells docstrings by importing
    ``Projection`` and ``Data`` (USLIB-MERGE-PLAN.md D9, a house decision per D8).  Those
    caches are not part of the model and must not make a round-trip comparison fail for
    anyone who has built the docs.
    """
    return {p.name for p in folder.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts}


ALL = sorted(MODELS)

# The vocabulary every product in the library shares — 보장성 or 저축성, 제3보험 or not,
# cash-value or not. It is deliberately small. Names that are shared only within a family —
# cv_pp and check_cv_roll_fwd across the savings products, the claim-limit ledgers across
# the 제3보험 ones, pols_lapse wherever there is a lapse decrement — are asserted in the
# family's own test modules, because their *absence* elsewhere is a product fact rather
# than a defect: a 무해지환급형 정기보험 has no surrender value at all, and Immediate_KR_S
# has neither premium income nor a lapse decrement, the single premium having been paid
# over at inception.
SHARED_CELLS = {
    "model_point", "proj_len", "age", "pols_if",
    "mort_rate", "claims", "expenses", "net_cf", "result_cf",
}


# The grid suffix each model must carry, from the metadata registered in kr_registry.MODELS.
# lifelib's own libraries use these letters the same way: annuallife/TradLife_A is the
# annual-step model, basiclife/BasicTerm_S and savings/CashValue_SE the monthly ones.
GRID_SUFFIX = {"annual": "_A", "monthly": "_S"}

# The letters an SEC model adds after its grid letter: E, it runs in force at t = 0, as
# basiclife/BasicTerm_SE does; C, it compiles, as basiclife/BasicTerm_SC does.  The family
# decides them and the stage does not (KRLIB-SEC-PLAN.md KR1, after USLIB-SEC-PLAN.md D2): a
# model is _SEC from its first commit, while it is still at stage "E", so its name never
# changes when the stage does.
SEC_LETTERS = "EC"

# The input files that are a configuration rather than an assumption, and so are exempt from
# the provenance rule, by name: the model point table, and the SEC model point table
# generated from it (KRLIB-SEC-PLAN.md KR5). See the module docstring.
PROVENANCE_EXEMPT = {"model_point_table.csv", "model_point_table_sec.csv"}

# And by what a file is: a companion the SEC generator writes beside its table, named
# ``*_sec.csv``, whose first column is ``point_id``, holds one point's opening state on each
# row, a pool, a pipeline or a cohort vector, which is configuration as the point is (KR5).
# A companion keyed otherwise, a rate or return path keyed by a scenario, copies an
# assumption table re-based to each row, and carries that table's provenance cells.
GENERATED_SUFFIX = "_sec.csv"
GENERATED_KEY = "point_id"

# What a provenance cell must name: an authority in the library's own citation vocabulary.
# `[std]` (or a bare `std`) is a standardization introduced for the reference
# implementation; `[S#]`, `[R#]` and `[REG-R#]` resolve against the product's sources.md
# and the shared reference library. Anything else -- "interpolated", "see notes" -- is text
# a reader cannot follow, which is the defect this escalation exists to catch.
PROVENANCE_TAG = re.compile(r"\[?(?:std|unverified|S\d+|R\d+|REG-R\d+)\b")


def _flat(doc):
    """Collapse whitespace, so a phrase split across a line break still matches.

    These docstrings are hard-wrapped prose. Searching the raw text for a sentence
    fragment finds it or not depending on where the wrap fell, which makes the assertions
    below test the line breaks rather than the content.
    """
    return re.sub(r"\s+", " ", doc)


def _points(model):
    """Each model point as ``(key, label)``, in table order.

    The key is what :func:`kr_registry.point_keys` gives, and selects the ItemSpace; the
    label is the table's ``point_id``, which is what a message names and what
    :data:`CHECK_EXEMPTIONS` is keyed by.  On a ``point_id`` model the two coincide.  On an
    ``idx`` model the key is the label's position, and keying by label is what keeps an
    exemption, or a message, meaning the same point when the C step changes the parameter.
    """
    return list(zip(point_keys(model), model.Data.model_point_table().index))


def provenance_exempt(path):
    """Whether the CSV at ``path`` is exempt from the two provenance tests (KR5).

    ``model_point_table.csv`` and ``model_point_table_sec.csv`` by their names
    (:data:`PROVENANCE_EXEMPT`), and a generated companion, ``*_sec.csv``, by its first
    column, ``point_id`` (:data:`GENERATED_KEY`).  An S table keyed by ``point_id``, and a
    generated file keyed otherwise, are held to both tests as every assumption file is.
    The header is read as written, so a column renamed, or a byte-order mark before it,
    leaves the file held.
    """
    path = pathlib.Path(path)
    if path.name in PROVENANCE_EXEMPT:
        return True
    if not path.name.endswith(GENERATED_SUFFIX):
        return False
    with path.open(encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh), [])
    return header[:1] == [GENERATED_KEY]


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

    The name is the product's short name, a country tag and a grid tag — ``Cancer_KR_S``,
    ``Term_KR_S`` — rather than anything derivable from the folder slug, because
    ``indemnity_medical`` spelled out is unusable in a model name. Korea offers almost no
    market short form to borrow — it says CI보험 and writes ``CI``, and after that the
    abbreviations run out — so the short names are chosen rather than found, and the
    pairing lives in :data:`kr_registry.MODELS` and is asserted here instead of being
    recomputed.
    """
    assert model_path(name).name == name
    assert model.name.removesuffix("_conv") == name


def test_the_name_carries_the_right_grid_suffix(name):
    """``_A`` for an annual step, ``_S`` for a monthly one, per the registry's metadata.

    The letters follow lifelib: ``annuallife/TradLife_A`` is annual-step, while
    ``basiclife/BasicTerm_S`` and ``savings/CashValue_SE`` are monthly. All the models
    here are scalar single-model-point projections, which is the other thing lifelib's
    ``S`` denotes.

    An SEC model, registered with a ``"twin"``, carries :data:`SEC_LETTERS` after the grid
    letter, so ``_SEC`` on a monthly grid; an S model must not. The suffix is the family's
    and not the stage's, so it is asserted from :func:`kr_registry.is_sec` and never from
    ``"stage"``.
    """
    grid = meta(name)["grid"]
    suffix = GRID_SUFFIX[grid] + (SEC_LETTERS if is_sec(name) else "")
    family = "an SEC" if is_sec(name) else "an S"
    assert name.endswith(suffix), (
        f"{name} is {family} model on a {grid} step, so its name ends {suffix}")


def test_is_sec_is_the_twin_s_presence(monkeypatch):
    """:func:`kr_registry.is_sec` says an entry registered with a ``"twin"`` is SEC, and
    one without is not (KR5).

    The suffix test asks it of every registered model, but while every one is S an
    ``is_sec`` that never answered true would pass there, and every SEC test of this suite
    would then find no SEC model to run, the SEC section and the compiled conventions
    skipping on empty parameter sets.  So it is asked here of two entries of its own,
    entered for this test alone, an S model and its SEC twin, as the registry would enter
    them.
    """
    path, entry = MODELS["Term_KR_S"]
    monkeypatch.setitem(MODELS, "Probe_KR_S", (path, dict(entry)))
    monkeypatch.setitem(MODELS, "Probe_KR_SEC",
                        (path, {**entry, "twin": "Probe_KR_S", "stage": "E"}))
    assert is_sec("Probe_KR_SEC"), "is_sec says an entry with a twin is not SEC"
    assert not is_sec("Probe_KR_S"), "is_sec says an entry without a twin is SEC"


def test_the_name_carries_the_country_tag(name):
    """Every model in this library is Korea and says so, ahead of the grid tag."""
    assert "_KR_" in name, f"{name} does not carry the _KR country tag"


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
# model point table (KRLIB-SEC-PLAN.md KR1 and KR8, after USLIB-SEC-PLAN.md D8 and D9). They
# share the S model's directory, under names that cannot collide with the S files. At
# stage "EC" it needs mx2cy's two inputs too, the sample run that types its cells and the
# spec that sizes their caches (USLIB-SEC-PLAN.md §6.1; KRLIB-SEC-PLAN.md KR2).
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
# The citation discipline reaches the input files — delib's ruling, and krlib's
# escalation of it


def test_every_assumption_csv_carries_provenance(name):
    """Every input CSV but the model point table has a ``provenance`` column.

    The library's hard rule is that **every quantitative parameter is either source-tagged
    or marked [std]**. In the prose that is enforced by review. In the shipped data it was,
    across the four sister libraries, enforced by habit — and habit is exactly what a table
    added in a hurry escapes. Here it is a property of the library: an assumption file
    without a per-row provenance tag fails.

    The tag is the same vocabulary the documents use — ``[S3]``, ``[R7]``, ``[REG-R21]``,
    ``[std]`` with its rationale — so a reader who wants to know where a number came from
    reads it off the row rather than hunting for the paragraph that introduced the table.

    ``model_point_table.csv`` is exempt. A model point is a *configuration*: its columns
    are one policy's own terms — issue age, sum assured, payment frequency — and tagging
    them row by row would repeat the same provenance once per policy while saying nothing
    about any assumption. Where a model point column *is* an assumption in disguise, the
    technical notes say so and the notes' own parameter table carries the tag.

    The SEC models' generated inputs are the same thing (KRLIB-SEC-PLAN.md KR5):
    ``model_point_table_sec.csv`` is the model points, generated from the S table, and a
    ``*_sec.csv`` companion keyed by ``point_id`` holds one point's opening state on each
    row, so both are exempt as the model point table is (:func:`provenance_exempt`).  A
    companion keyed otherwise copies an assumption table, and is held as that table is.

    The column must also be populated: an empty provenance is the same defect as a missing
    one, with the paperwork done.
    """
    _assert_provenance_column(name, model_path(name).parent)


def _held_to_provenance(parent):
    """The CSVs of the directory ``parent`` the two provenance tests hold, in name order:
    every one but those :func:`provenance_exempt` exempts."""
    return [path for path in sorted(parent.glob("*.csv")) if not provenance_exempt(path)]


def _assert_provenance_column(name, parent):
    """The body of :func:`test_every_assumption_csv_carries_provenance`, on the CSVs of the
    directory ``parent``, ``name`` the model its messages name."""
    for path in _held_to_provenance(parent):
        with path.open(encoding="utf-8", newline="") as fh:
            reader = csv.reader(fh)
            header = next(reader)
            assert "provenance" in header, (
                f"{name}/{path.name}: no provenance column — every assumption file in "
                "this library says where its numbers came from")
            column = header.index("provenance")
            for row_no, row in enumerate(reader, start=2):
                if not row:
                    continue
                assert len(row) > column and row[column].strip(), (
                    f"{name}/{path.name} line {row_no}: empty provenance")


def test_provenance_cells_carry_a_citation_tag(name):
    """krlib's first ruling: a provenance cell names an authority, not merely something.

    delib made the ``provenance`` column mandatory and required it to be populated. That
    is enough where most rows transcribe a published table and a handful are modelled: the
    reader can tell the two apart because the transcribed rows name the table. It is not
    enough here, and the reason is Korean rather than editorial.

    **No mortality or morbidity table in this library is a transcription.** 경험생명표
    (*gyeongheom saengmyeongpyo*), the industry experience life table produced by
    보험개발원 — the 제10회 edition, applied from 2024-04 — is not published in full: what
    is released is the summary, the 평균수명 and the 기대여명, and not the rates. jplib
    could cite a table anyone may read and ship a proxy anchored on quoted rates; here
    there is no published rate to anchor on at all, so every row of every decrement file
    is a [std] construction resting on something else — 통계청 완전생명표, the published
    summary statistics, 국가암등록통계, the 노인장기요양보험 통계연보.

    When every row is a standardization, "the column is populated" degenerates: a file of
    rows reading ``interpolated`` passes it while telling a reader nothing. What has to be
    checkable instead is that each row names **which** authority it stands on, in the same
    vocabulary the prose uses, so that a number can be followed from the CSV to a
    ``sources.md`` entry without going through a paragraph.

    A cell may carry prose as well — a rationale is welcome and often necessary — but it
    must **begin** with a tag, because a tag buried mid-sentence is not something a reader
    scanning a column can rely on.  The files exempt from the previous test are exempt
    from this one, for the same reason (:func:`provenance_exempt`).
    """
    _assert_provenance_tags(name, model_path(name).parent)


def _assert_provenance_tags(name, parent):
    """The body of :func:`test_provenance_cells_carry_a_citation_tag`, on the CSVs of the
    directory ``parent``, ``name`` the model its messages name."""
    for path in _held_to_provenance(parent):
        with path.open(encoding="utf-8", newline="") as fh:
            reader = csv.reader(fh)
            header = next(reader)
            if "provenance" not in header:
                continue        # the missing-column defect is the previous test's to report
            column = header.index("provenance")
            for row_no, row in enumerate(reader, start=2):
                if not row or len(row) <= column:
                    continue
                cell = row[column].strip()
                assert PROVENANCE_TAG.match(cell), (
                    f"{name}/{path.name} line {row_no}: provenance {cell!r} names no "
                    "authority - begin it with [std], [unverified], [S#], [R#] or "
                    "[REG-R#] so the number can be followed to a source entry")


# Files as the SEC models' generator writes them, and as an S model's directory holds them,
# by name: a header and a row, and whether the two provenance tests leave the file out
# (KRLIB-SEC-PLAN.md KR5).
GENERATED = {
    # The model points, and their SEC table: exempt by name, with no provenance at all.
    "model_point_table.csv": ("point_id,policy_id,issue_age\n1,KR-XX-0001,40\n", True),
    "model_point_table_sec.csv": (
        "point_id,policy_id,policy_count,row_kind\n1,KR-XX-0001,1.0,twin\n", True),
    # A companion of one point's state, keyed by point_id: exempt, with no provenance.
    "lapse_pool_sec.csv": ("point_id,lag,lapse_pool_init\n1,0,0.25\n", True),
    # One keyed by point_id that carries a provenance column all the same, as uslib's
    # premium_schedule_sec.csv does, its cell beginning with no tag: exempt from both tests.
    "premium_schedule_sec.csv": (
        "point_id,t,premium,provenance\n1,0,70000.0,the twin's premium at issue\n", True),
    # A companion copying an assumption path, keyed by its scenario: held, as its table is.
    "rate_path_sec.csv": ("scenario_id,t,rate,provenance\n1,0,0.03,[S4] the path\n",
                          False),
    # An S table keyed by point_id, which no generator wrote: held.
    "loading_table.csv": ("point_id,loading,provenance\n1,0.1,[std] a loading\n", False),
}

# Files the two tests must fail, each with its fault: a generated file keyed otherwise, or
# keyed by a point_id that is not its first column as written, and an S table keyed by
# point_id, each with its provenance missing, empty or naming no authority.
HELD = {
    "rate_path_sec.csv": ("scenario_id,t,rate\n1,0,0.03\n", "no provenance column"),
    "fx_path_sec.csv": ("fx_path_id,month,provenance\n1,0,interpolated\n",
                        "names no authority"),
    "ann_cohorts_sec.csv": ("z,point_id\n0,1\n", "no provenance column"),
    "apl_cohort_sec.csv": ("\ufeffpoint_id,s\n1,0\n", "no provenance column"),
    "pricing_table.csv": ("point_id,rate\n1,0.02\n", "no provenance column"),
    "risk_table.csv": ("point_id,q,provenance\n1,0.001,see notes\n", "names no authority"),
    "loading_table.csv": ("point_id,loading,provenance\n1,0.1,\n", "empty provenance"),
}


def test_the_generated_inputs_alone_are_exempt_from_provenance(tmp_path):
    """KR5's exemption, held both ways on files written to ``tmp_path``.

    ``model_point_table_sec.csv``, by its name whatever its first column, and a generated
    companion whose first column is ``point_id`` pass the two provenance tests with no
    provenance column at all, as ``model_point_table.csv`` does, beside an S table and a
    generated path that carry theirs; and such a companion that carries a provenance column,
    its cells beginning with no tag, passes both, the tag test leaving out what the column
    test leaves out, as its docstring says (M0's review found the tag test leaving out the
    two names alone passing every test, its V3).  A generated file keyed otherwise, a path
    keyed by its scenario or a companion whose ``point_id`` is not its first column as
    written, second or behind a byte-order mark, and an S table keyed by ``point_id``, must
    still carry a provenance column, every cell of it populated and beginning with a tag:
    each fails the test it breaks, naming the file, with its provenance missing, empty, or
    naming no authority.
    """
    for filename, (text, exempt) in GENERATED.items():
        (tmp_path / filename).write_text(text, encoding="utf-8")
        assert provenance_exempt(tmp_path / filename) == exempt, filename
    assert [p.name for p in _held_to_provenance(tmp_path)] == [
        "loading_table.csv", "rate_path_sec.csv"]
    _assert_provenance_column("Probe_KR_SEC", tmp_path)
    _assert_provenance_tags("Probe_KR_SEC", tmp_path)

    keyed = tmp_path / "keyed" / "model_point_table_sec.csv"
    keyed.parent.mkdir()
    keyed.write_text("policy_id,point_id\nKR-XX-0001,1\n", encoding="utf-8")
    assert provenance_exempt(keyed) and not _held_to_provenance(keyed.parent)

    for filename, (text, said) in HELD.items():
        folder = tmp_path / filename.removesuffix(".csv")
        folder.mkdir()
        (folder / filename).write_text(text, encoding="utf-8")
        assert not provenance_exempt(folder / filename), filename
        check = (_assert_provenance_tags if said == "names no authority"
                 else _assert_provenance_column)
        with pytest.raises(AssertionError, match=f"Probe_KR_SEC/{filename}.*{said}"):
            check("Probe_KR_SEC", folder)


# ---------------------------------------------------------------------------
# The Data / Projection split


def test_the_model_has_exactly_data_and_projection(model):
    assert set(model.spaces) == {"Data", "Projection"}


def test_projection_is_parameterized_as_registered(name, model):
    """``Projection`` takes the parameter the registry names, ``point_id`` by default.

    That is every S model, and every SEC model at stage ``"E"``; a compiled SEC model takes
    ``idx``, the position of the point in the ``Data`` vectors, as
    ``basiclife/BasicTerm_SC`` does. :func:`kr_registry.point_keys` decides between labels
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


def test_the_projection_docstring_names_the_age_basis(name, model):
    """krlib's second ruling: the model says which of Korea's two ages it is on.

    Korea has two age conventions in simultaneous use and this library uses both.
    **보험나이** (*boheom nai*, insurance age) rounds months of age by the six-month rule,
    so a life 40 years and 7 months old is 41; it is the contractual age, the index of
    every carrier rate card, and the basis 경험생명표 is graduated on. **만나이** (*man
    nai*, age last birthday) is what the public statistical series publish on — 통계청
    완전생명표, 국가암등록통계 연령별 발생률, and the 국민건강보험공단 노인장기요양보험
    통계연보 연령별 인정률 that this library's three morbidity bases are built from.

    The distinction is worth a test because getting it wrong is silent and systematic. A
    model whose points are stated in 만나이 and whose table is graduated on 보험나이 reads
    the rate for a life about half a year younger than the one it is projecting, on every
    row, for the whole projection. Nothing raises; the answer is simply low, by an amount
    that looks like a modelling choice.

    :data:`kr_registry.MODELS` records the basis per model, and the model has to name the
    same one in its ``Projection`` docstring. Registering it makes the two comparable;
    requiring it in the docstring is what puts it in front of the person reading the
    formulas, who is the one who would otherwise assume.
    """
    basis = meta(name)["age_basis"]
    doc = _flat(model.Projection.doc)
    assert basis in doc, (
        f"{name}: the registry records this model as a {basis} model and the Projection "
        f"docstring does not say so - a reader cannot tell which age the tables are "
        f"indexed by, and the two differ by about half a year of ageing on every row")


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
# The register is shared across all five libraries, and the reasons record where each
# collision was found — so some of them name a US, UK, Japanese or French model. That is
# provenance, not a stale reference: the name lost there, and it stays lost here.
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
        "collected after the dividend offset; where the quantity is neither, name it for "
        "what the charge did to it — prem_after_charge_pp"
    ),
    "premium_net_at": "prem_net_level_at",
    "prem_pp_mth": "premium_mth_pp (monthly), with premium_pp for the annual amount",
    "prem_period_m": "prem_mode_months (it is a payment frequency, not a paying term)",
    "check_pols_if": "check_pols_roll_fwd, the name eleven uslib and uklib models already use",
    "check_lives_if": "check_lives_roll_fwd, matching SPIA_US_S / DIA_US_S / PA_UK_S",
    "pols_init": "pols_if_init",
    "sel_lapse_lam": "sel_lapse_lambda",
    "value_tol": "val_tol",
    "loan_bal": "loan_pp, the policy-loan balance on the savings chassis",
    "pols_expiry": (
        "pols_maturity — the count whose cover ends at the scheduled end of the contract, "
        "whether or not anything is paid for it; any payment is claims(t, 'MATURITY'). "
        "BasicTerm_S and Term_UK_S both use it that way"
    ),
    "check_cf_ledger": "check_net_cf, which this library requires of every model",
    "check_cf_ledger_resid": "check_net_cf_resid",
    "laufende_verz": (
        "decl_rate — the declared laufende Verzinsung is one quantity under one "
        "definition, and KLV_DE_S, RV_DE_S and Basis_DE_S already spelled it decl_rate"
    ),
    # Settled in krlib's own cross-model naming review. Every one of these was a real
    # collision found across the ten models, not a matter of taste.
    "gongsi_rate": (
        "decl_rate — 공시이율 is the declared crediting rate under the same definition "
        "delib settled on for the laufende Verzinsung, and a romanized Korean name in a "
        "cells identifier reads as a different concept when it is the same one"
    ),
    "yejeong_rate": (
        "prem_int_rate — 예정이율 is the *pricing* interest rate, which is a different "
        "quantity from the declared crediting rate and must not share a name with it"
    ),
    "surr_charge_pp": (
        "surr_chg_pp, the savings-chassis name; the Korean cap on it is "
        "surr_chg_cap_pp, from the 표준해약공제액"
    ),
    "cv_ratio": (
        "cv_floor_ratio for the 무해지/저해지 suppressed fraction — a bare ratio name "
        "said nothing about which of the two ratios on this chassis it was"
    ),
    "renew_rate": (
        "renewal_decline_rate — the proportion who decline a 갱신 is a decrement, and "
        "renew_rate read as its complement to half the models that used it"
    ),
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

    Three frlib models briefly used ``lapse_rate`` for the *monthly* rate while still
    spelling the monthly mortality rate ``mort_rate_mth``, so one model had two conventions
    in it.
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


def test_every_model_publishes_check_net_cf(name, model):
    """The house contract, settled in delib: the statement reconciles, in code.

    ``check_net_cf()`` reconstructs ``net_cf(t)`` from the statement's own published parts
    and returns a single bool over all ``t``; ``check_net_cf_resid(t)`` is the per-period
    residual. Requiring it of every model is what stops the headline number of a cash flow
    model from being the one quantity nothing checks.

    The *identity* is per product and is not asserted here — 정기보험 reconciles premiums
    less claims less expenses, while 변액연금보험 has to cross the 특별계정 / 일반계정
    boundary to do it, 실손의료보험 reconciles a reimbursement against its 자기부담금 and
    its annual limits, and 즉시연금 has no premium term at all. Each model's ``model.md``
    states its identity
    in one line, and its own test module asserts that the identity is the right one. What
    generalises, and so lives here, is that the cells exists, takes no argument, returns a
    ``bool`` and has a residual companion. That it returns **True** on every model point is
    asserted in the sweep below, with the other ``check_*`` cells.
    """
    cells = model.Projection.cells
    assert "check_net_cf" in cells, (
        f"{name} does not publish check_net_cf() — every model in this library must "
        "reconcile its own cash flow statement in code, not only in prose")
    assert "check_net_cf_resid" in cells, (
        f"{name} publishes check_net_cf() with no per-t residual companion")
    assert cells["check_net_cf"].parameters == ()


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
    survives verbatim as ``liability_cf`` and ``net_cf`` is its negative — so
    ``result_cf()["net_cf"]`` can be compared and summed across the library without
    checking which product it came from.
    """
    proj = projection(model, point_keys(model)[0])
    if "liability_cf" not in model.Projection.cells:
        pytest.skip("no notes-orientation companion cells")
    df = proj.result_cf()
    assert (df["net_cf"] + df["liability_cf"]).abs().max() == pytest.approx(0.0, abs=1e-9)


def test_pols_if_is_the_start_of_period_count(name, model):
    """``pols_if(t)`` is the exposure at the **start** of period t, not the end of it.

    This is the first row of uslib's shared vocabulary table, which the library index
    names as the settled ruling across all five libraries: ``pols_if(t)`` is the count at
    the start of period ``t`` and is the weight on that same ``result_cf()`` row's cash
    flows, with end-of-period state reachable through ``pols_if_at(t, timing)``.

    It is asserted here because breaking it is **silent**. Three of frlib's nine models
    were first written with the notes' own end-of-period ``l(t)`` published under this
    name, so the exposure column was the correct series shifted one period while every
    cash flow beside it was weighted correctly. Nothing raised, nothing went NaN, and a
    reader dividing a cash flow by that row's ``pols_if`` to recover a per-policy amount
    got a one-period-stale answer.

    The checkable consequence is the first row. No decrement has been applied when a period
    opens, so the opening exposure is ``pols_if_init()`` exactly — at ``t = 0`` for a model
    point projected from issue, and on an in-force model point that opens partway through
    the term at ``t_first``, the number of periods already elapsed. The time index is
    0-based throughout the library (see the module docstring), so no model opens at
    ``t = 1``.

    A model whose ``pols_if`` is not a policy count at all — the payout products, where it
    is the probability that a payment obligation remains — is exempt **by docstring**, so
    that a model cannot acquire the exemption by being added to a list.  On an SEC model
    of such a product, ``Immediate_KR_SEC``, ``pols_if`` is the contracts on the books
    times that probability, ``pols_if_at(t, "BEF_DECR") * obligation_if(t)``
    (KRLIB-SEC-PLAN.md §9 item 15), a count weighted by it and not the count that opens the
    period, so it is exempt too, and the skip says so; its own module holds the opening
    obligation.

    An SEC model is held to the same opening, on its valuation clock, as its twin is on
    the policy clock (KRLIB-SEC-PLAN.md KR5): its frame opens at ``t = 0`` for every point,
    and what is in force when it opens, before any decrement, is the count carried in,
    ``pols_if_init()``, the policies in force at the valuation date, plus that month's new
    business, ``pols_new_biz(0)``, the policies a point issued at ``t = 0`` brings in
    (USLIB-SEC-PLAN.md D5).  On a new-business twin the first is 0 and the second its
    count, and on a point issued later both are 0, so each opens as its S twin's would.
    """
    proj_cells = model.Projection.cells
    if "pols_if_init" not in proj_cells:
        pytest.skip(f"{name} has no pols_if_init to compare against")
    doc = _flat(proj_cells["pols_if"].doc or "")
    if "payment obligation remains" in doc:
        if is_sec(name):
            pytest.skip(f"{name}: pols_if is the contracts on the books times the "
                        f"probability that a payment obligation remains, not the count "
                        f"that opens the period")
        pytest.skip(f"{name}: pols_if is the obligation probability, not a policy count")
    for key, point_id in _points(model):
        p = projection(model, key)
        df = p.result_cf()
        if is_sec(name):
            opening = p.pols_if_init() + p.pols_new_biz(0)
            said = f"pols_if_init() + pols_new_biz(0) = {opening}"
        else:
            opening = p.pols_if_init()
            said = f"pols_if_init() = {opening}"
        assert df["pols_if"].iloc[0] == pytest.approx(opening, rel=1e-12), (
            f"{model.name} point {point_id}: result_cf opens at "
            f"pols_if = {df['pols_if'].iloc[0]}, not {said} - "
            "an end-of-period count published under a start-of-period name")


# ---------------------------------------------------------------------------
# Behaviour


# What a product sweep asserts that the generic sweep below cannot say.
#
# Most of what a product module would assert over its own model point table is said
# generically below — the frame spans the projection, is indexed by ``t``, ends at
# ``proj_len() - 1``, is free of NaN, publishes one column vocabulary, keeps ``pols_if``
# non-negative, and every ``check_*`` closes — and a second sweep to re-assert it costs a
# full cold projection of every model point, which is the most expensive thing in this
# suite. These are the residue: assertions that are true of one model and meaningless for
# the rest. They are keyed by model name and called with the ItemSpace and the frame the
# sweep has already computed.
#
# The key is the model's name, so an SEC model inherits no entry of its twin's; a fact that
# holds of the SEC model too is entered under its own name, in the form the valuation clock
# gives it (USLIB-SEC-PLAN.md §4, *Record — M0*, *Carried into Phase 1*).  No krlib model
# has an entry yet, S or SEC.  Term_KR_SEC has none: Term_KR_S has no entry to carry over,
# and test_term_life_kr_sec.py holds its count and its 부활 pool against the roll-forwards
# on every point, the opening count and pool among them.  Nor has Immediate_KR_SEC:
# Immediate_KR_S has no entry to carry over, and test_immediate_annuity_kr_sec.py holds its
# count, its pols_if's definition and its fund against the roll-forwards on every point.
# Nor has Medical_KR_SEC, for the same reasons: Medical_KR_S has no entry, and
# test_indemnity_medical_kr_sec.py holds its count against the roll-forward on every point,
# the opening count among them, and its renewal ledger, read at the valuation date, against
# Medical_KR_S's on every point restated in force.
# Nor has WholeLife_KR_SEC: WholeLife_KR_S has no entry to carry over, and
# test_whole_life_kr_sec.py holds its two strands, its 부활 pipeline, its account and its
# loan against the roll-forwards on every point, the opening count, strand and balances
# among them.
# Nor has VA_KR_SEC: VA_KR_S has no entry to carry over, and test_variable_annuity_kr_sec.py
# holds its count and its account against the roll-forwards on every point, its annuitised
# count by its own test, and its strike and its funds against VA_KR_S, the strike within
# the premiums paid besides.  Nor has Cancer_KR_SEC: Cancer_KR_S has no entry, and
# test_cancer_kr_sec.py holds its count against the roll-forward on every committed point,
# its opening state, each column and cohort, read by value and in its readers, and every
# committed row against Cancer_KR_S from its month on.  Nor has LTC_KR_SEC: LTC_KR_S has
# no entry, and test_long_term_care_kr_sec.py holds its count against the roll-forward on
# every committed point, its voids and its maturity among the outflows, its opening state,
# each compartment, the rider's ledger and each 간병연금 cohort, read by value and in its
# readers, and every committed row against LTC_KR_S from its month on.
# Nor has Pension_KR_SEC: Pension_KR_S has no entry to carry over, and
# test_pension_savings_kr_sec.py holds its count against the roll-forward and the payout's
# closed form, and its fund, its survival, its loan and its dividends against S's, on every
# point, the opening state among them.
# Nor has CI_KR_SEC: CI_KR_S has no entry to carry over, and test_ci_insurance_kr_sec.py
# holds its two states, the pre-CI and the post-CI, the waived count within the first, its
# cohorts and its loan against the roll-forwards on every point, the opening count, share,
# cohorts and balance among them.
# Nor has Child_KR_SEC: Child_KR_S has no entry, and test_child_kr_sec.py holds its two
# strands against the roll-forward on every committed point, the voids and the maturity
# among the exits, its opening state, the waived strand, each ledger and the cap fixed at
# issue, read by value and in each of its readers, and every committed row against
# Child_KR_S from its month on.
EXTRA_POINT_ASSERTIONS = {}


# (model, model point) -> the ``check_*`` cells that are documented *not* to close there.
#
# The model point is its table label, ``point_id``, and never the ItemSpace key: on an
# ``idx`` model the key is a position, and an entry keyed by it would quietly move to the
# next point down when the C step changes the parameter.  The model is named, so an SEC
# model inherits no exemption of its twin's.
#
# krlib registers none: every check holds on every point of every model, the twins of
# Term_KR_SEC, Immediate_KR_SEC, Medical_KR_SEC, WholeLife_KR_SEC, VA_KR_SEC, Cancer_KR_SEC,
# LTC_KR_SEC, Pension_KR_SEC, CI_KR_SEC and Child_KR_SEC, their points restated in force
# and their new business issued after the valuation date among them: Child_KR_S's
# surrender charge, which stood above its cap before the 계약일 on a point issued later,
# is 0 outside the frame in Child_KR_SEC, so its cap's check holds there too.
# Child_KR_S's own check_equiv_premium, which no SEC model carries (KRLIB-SEC-PLAN.md
# §6.7, *Decided* 1), is not exempted: it is not a cell of Child_KR_SEC.  An exemption is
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

    The frame rule is asserted for every point. The time index ``t`` is 0-based and
    ``proj_len()`` is the number of periods from ``t = 0``, the **exclusive** end of the
    frame: ``result_cf()`` covers ``t = t_first, ..., proj_len() - 1`` — lifelib's own
    ``for t in range(proj_len())`` — so ``index[-1] == proj_len() - 1`` and the index is
    exactly ``range(index[0], proj_len())``. Where the frame *starts* is not pinned to 0:
    ``t_first`` is 0 for a point projected from issue and the elapsed periods for an
    in-force point, which is a product fact and not even fixed per model. What is asserted
    instead is that the start is non-negative and that the frame is **contiguous** up to
    its exclusive end, which is the property that actually matters: a gap in ``t`` means a
    period was dropped, and no row count would catch it.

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
            f"{model.name}: point {point_id} starts at t = {df.index[0]}")
        assert list(df.index) == list(range(df.index[0], proj.proj_len())), (
            f"{model.name}: point {point_id} is not the contiguous frame "
            f"range({df.index[0]}, proj_len() = {proj.proj_len()})")
        assert df.index[-1] == proj.proj_len() - 1, (
            f"{model.name}: point {point_id} ends at t = {df.index[-1]} for a projection "
            f"of proj_len() = {proj.proj_len()} periods (exclusive end)")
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

    The expected file set comes from :data:`kr_registry.INPUT_FILES` rather than from the
    log itself. Asserting only that whatever was read was read once is self-fulfilling: a
    file that stops being read drops out of the ``Counter`` instead of failing, and a
    shortened sweep passes with less coverage rather than louder. Registering the set is
    what turns "each file is read once per model" into a statement about *which* files, and
    it is what catches a table that only some model points reach — a scenario path, an
    index cap history — dropping out of the sweep unnoticed.

    The log is filtered by directory, and an SEC model shares its directory with its S twin,
    so no other model may read from it while this window is open. That is why the twin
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

    The model that is *written* is a fresh pristine read and never the shared one:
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

    for csv_path in src.parent.glob("*.csv"):
        shutil.copy(csv_path, tmp_path / csv_path.name)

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
# The SEC family — in force at t = 0, then compiled (KRLIB-SEC-PLAN.md)
#
# Everything above holds for every registered model. What follows holds for the SEC models
# alone (USLIB-SEC-PLAN.md D10, taken by UKLIB-SEC-PLAN.md U5, JPLIB-SEC-PLAN.md J5 and
# KRLIB-SEC-PLAN.md KR5): what a model must meet once it takes points already in force at
# the valuation date, on the valuation clock, which no S model can. Each test is
# parametrized over SEC_MODELS, the models registered with a "twin", so with none
# registered each is one case, skipped for its empty parameter set.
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
# The SEC models are registered one product at a time, Term_KR_SEC first (KRLIB-SEC-PLAN.md
# KR2, §7), and each meets this section from the commit that registers it; until M1
# registers Term_KR_SEC, every test here is one case, skipped for its empty parameter set.
# The conventions of stage "EC" alone — the typing guard, no pandas in Projection, the
# compiled model against modelx — are the C step's and are not here: most need a compiled
# build, and they are test_compiled_conventions_kr.py's, which shares the session's build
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
# SPIA_US_SEC's is in uslib and PA_UK_SEC's in uklib: none in krlib.  The registry flag,
# ``closing_pols_if``, is what makes test_pols_if_is_the_count_before_decrements skip, so
# the registry test at the end confines the flag to the models named here: set on any
# other, it would switch that convention off without a word.  The plan's §6 finds no krlib
# product whose count closes the month.  Term_KR_SEC's is not a closing count: its
# ``pols_if`` is the count before the month's decrements, BEF_DECR, the count carried in
# with the month's new business, that weights row t, as Term_KR_S's is.  Nor is
# Medical_KR_SEC's, for the same reason: its ``pols_if`` is BEF_DECR, as Medical_KR_S's
# is, the count that weights row t's premiums and claims.  Nor is WholeLife_KR_SEC's: its
# ``pols_if`` is BEF_DECR too, the two strands carried in, the paying one with the 부활
# returning at the start of the month, and the month's new business, as WholeLife_KR_S's
# opens the month.
# Nor is VA_KR_SEC's: BEF_DECR too, contracts before the 연금개시 and living annuitants
# after it, as VA_KR_S's is; the count that annuitised, which the 보증기간's instalments
# are owed to, is a count of its own beside it, pols_annuitised, and not pols_if.  Nor is
# Cancer_KR_SEC's: its ``pols_if`` is the healthy and diagnosed lives that weight row t,
# BEF_DECR, as Cancer_KR_S's is, the month's new business in it.  Nor is LTC_KR_SEC's: its
# ``pols_if`` is the three compartments, healthy, light and in care, that weight row t,
# BEF_DECR, as LTC_KR_S's is, the month's new business in it; the 간병연금's lives paid on,
# ann_count, are a count of their own beside it, and not pols_if.
# Nor is Pension_KR_SEC's: BEF_DECR too, the contracts carried in before the month's deaths
# and surrenders through the deferral and, from the 연금개시일, Pension_KR_S's closed form
# on the count there, every contract inside the 보증지급기간 and the survivors past it,
# carried as the month's BEF_NB, the count that weights row t, as Pension_KR_S's is.
# Nor is CI_KR_SEC's: BEF_DECR too, the pre-CI and the post-CI policies carried in and the
# month's new business, as CI_KR_S's pols_if opens the month; an acceleration moves a
# policy from the one state to the other within the count, and no decrement of the month
# has left it.
# Nor is Child_KR_SEC's: its ``pols_if`` is the paying and the waived strands carried in,
# with the month's new business on the paying one, BEF_DECR, the count that weights row t,
# as Child_KR_S's is.
#
# uslib's other flag of the kind, ``survival_pols_if``, marks a model whose ``pols_if`` is
# weighted by survival, and no krlib model is registered with it, so kr_registry has no
# such key and nothing here reads it. Set on a krlib entry it switches nothing off:
# test_pols_if_is_the_count_before_decrements holds that model to the convention as it
# holds every other, so there is nothing to confine.
CLOSING_POLS_IF = frozenset()

# The one SEC model whose ``pols_if`` is the obligation open at the start of the month
# (KRLIB-SEC-PLAN.md §6.10 and §9, item 15): Immediate_KR_SEC, whose ``pols_if`` is
# Immediate_KR_S's IF(t) on SPIA_US_SEC's count, ``pols_if_at(t, "BEF_DECR") *
# obligation_if(t)``, the contracts on the books times the probability that a payment
# obligation remains, which is neither BEF_DECR nor a closing count.  Its registry flag, a
# key of krlib's own, ``obligation_pols_if``, makes
# test_pols_if_is_the_count_before_decrements skip it as ``closing_pols_if`` skips a closing
# count, and the registry test at the end confines this flag to it in the same way.  Its
# module asserts the definition at every month of every committed point.  Pension_KR_SEC is
# not registered: its count from the 연금개시일 is itself the contracts with an obligation
# open, carried as BEF_NB, with no probability multiplying it, so its pols_if is BEF_DECR
# (CLOSING_POLS_IF above).
OBLIGATION_POLS_IF = frozenset({"Immediate_KR_SEC"})


def _base_sweep(model):
    """``result_cf()`` and every ``check_*`` on every point: what INPUT_FILES records.

    ``tools/gen_input_files.py`` records :data:`kr_registry.INPUT_FILES` from exactly this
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
    point 8 does in uklib, at 60; no krlib S model does. An SEC model may not. Every frame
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
    it but those :data:`CLOSING_POLS_IF` names, none in krlib yet.

    ``Immediate_KR_SEC`` is registered ``obligation_pols_if`` and is skipped too. Its
    ``pols_if`` is the contracts on the books times the probability that a payment
    obligation remains at the start of the month, as ``Immediate_KR_S``'s is, and its own
    module asserts that definition; the registry test confines the flag to it in the same
    way (:data:`OBLIGATION_POLS_IF`; KRLIB-SEC-PLAN.md §9, item 15).
    """
    if meta(name).get("closing_pols_if"):
        pytest.skip(f"{name}: pols_if is a closing count (USLIB-SEC-PLAN.md D5)")
    if meta(name).get("obligation_pols_if"):
        pytest.skip(f"{name}: pols_if is the contracts on the books times the probability "
                    f"that a payment obligation remains, pols_if_at(t, BEF_DECR) * "
                    f"obligation_if(t) (KRLIB-SEC-PLAN.md §9, item 15)")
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
    to such a spec's table alone (``kr_sec_support.generated_columns``): each Reference and
    its value, as the spec gives them, in the form ``kr_sec_support`` describes them,
    ``rpi_rate 0.05``.  So the rows that carry it are the spec's ``derived_refs`` rows, the
    table's last, each restated from its S point at its month, and it is blank on every
    other row; and the table of a spec without ``derived_refs`` has no such column.
    """
    from kr_sec_support import SEC_SPECS, _reference_settings, generated_columns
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
# apart, as uslib's DIA and RILA and uklib's Term and IP did, and as jplib's products did
# where sum() adds left to right, on Python 3.11, with the test that holds each floor's
# scope.  Term_KR_SEC takes two where sum() adds left to right, on Python 3.11, and
# WholeLife_KR_SEC one where sum() compensates, from 3.12, each below; and
# Immediate_KR_SEC two where sum() adds left to right, each a residual in money whose
# floor is a function of the twin, the fraction of its single premium its check scales by.
# Term_KR_SEC's twins are Term_KR_S's floats in every cell where sum() compensates, each to
# the bit, its five residuals among them: its sums, over the 부활 pool's vintages, the
# claims' five kinds and the premium scale's table rates, are S's sum() written out as it
# adds floats from Python 3.12, Neumaier's compensation, over the same terms in the same
# order (the C step, M2; at stage "E" they were S's own sum()), the pool's added to an
# opening pool of 0.0, which a twin, issued at the valuation date, does not carry; and its
# count's recursion, one cell a month, forms S's products in S's order.  So are
# Immediate_KR_SEC's where sum() compensates: its sums, the life annuity's factor and the
# inception identity's present value, are S's sum() written out as it adds floats from
# Python 3.12 over the same terms in the same order (the C step, M16; at stage "E" they
# were S's own sum()), and its count, one contract, multiplies S's probabilities in S's
# order.
# And Medical_KR_SEC's, its ten residuals among them: its sums, over the claims' five kinds,
# a stream's severity points, the bands 2 to 5, the shape buckets and the five bands, are
# S's sum() written out as it adds floats from Python 3.12 over the same terms in the same
# order (the C step, M10; at stage "E" they were S's own sum()), where sum() compensates,
# and the claim-shape table's mean is S's pandas sum, its own expression; the renewal
# ledger a twin reads from issue is S's recursion, the opening columns read only on a
# point in force; and its count's recursion, one cell a month, forms S's products in S's
# order, the month's new business added to the count before the four decrements multiply
# it.  Where sum() adds left to right, on Python 3.11, S's sums part from these in their
# last bits, and no cell of a twin by 1e-9, no residual among them: on the shipped tables
# each residual's sums agree in either order, so Medical_KR_SEC takes no floor.
# And VA_KR_SEC's: its sums, over the funds of a set, the account at each instant and at the
# month's end, the 채권형 totals, the investment income and the 운용보수, are S's sum() written out
# as it adds floats from Python 3.12 over the same terms in the same order (the C step, M18;
# at stage "E" they were S's own sum()), the funds opening at 0.0 on a twin; its claims
# total is S's chain of +, no sum; its fund chain reads the month before and then makes S's
# steps on S's operands in S's order, and its count's recursion S's products in S's order.
# Where sum() adds left to right, on Python 3.11, S's sums part from these on a set of three
# funds or more, and every set of S's twins holds two funds and one 채권형, over which a
# compensated sum is the plain one: so VA_KR_SEC takes no floor.  And
# Cancer_KR_SEC's, its ten residuals among them: its sums, the claims' total over its ten
# kinds, the risk premium's seven and each diagnosed state's six buckets, are S's sum()
# written out as it adds floats from Python 3.12 over the same terms in the same order (the
# C step, M12; at stage "E" they were S's own sum()), where sum() compensates; the cash
# flow statement's residual adds the report's ten kinds left to right, as S's sum() adds
# the report's numpy floats on any Python, and the care years' hazard is S's loop; its
# shares, one cell a month, form S's products in S's order, each count policy_count()
# times its share, which at a twin's count of 1.0 is the share itself; and its select
# buckets, read from the month before directly, hold the values S's exposures held, the
# products and sums S formed, in S's order.  And LTC_KR_SEC's, its six residuals among
# them: its loops, over a month's 간병연금 cohorts and their survival tests, add the terms
# S adds in S's order, the claims' total its seven kinds left to right; its shares, one
# cell a month, form S's products in S's order, each count policy_count() times its share,
# which at a twin's count of 1.0 is the share itself; and its rider's ledger, the cohorts'
# survival and the account are S's formulas on S's operands.
# And Pension_KR_SEC's, its nine residuals among them: its sums, the 표준해약공제액's loading
# over the premium term, read from the charge schedules keyed by the policy month, which
# give S's rates, and its 주6 deduction, and a payment year's instalments, written out since
# its C step (M20) as sum()'s loop from Python 3.12, are S's own sum() over the same terms
# in the same order where sum() compensates, and part from it on Python 3.11 in their last
# bits, the cap on two of the nine twins by at most 1.4e-16 relative and the instalments'
# residual at 9 of their 379 anniversaries in payment by at most 3.2e-16 (measured at
# M20), which T1's 1e-9 compares as equal, the residual a headroom of the 연금수령한도 and
# no rounding about zero, so that no floor is needed, on any Python, which
# test_pension_s_twins_take_no_floor_on_any_python holds (M20's review, finding 7); the
# guaranteed instalments'
# total, in a check, and the claims' three kinds are S's own sum(), at most two kinds
# non-zero in a month; the 종신연금형's factor is S's loop in S's order; its fund, its
# survival, its loan and its dividends make S's steps on S's operands in S's order, one
# cell a month, and its count's recursion S's products in S's order, the payout count S's
# closed form on the count at the 연금개시일.  And Child_KR_SEC's, its twelve residuals
# among them: its sums, over the claims' eleven kinds, the seven benefits, the first year's
# benefit cost of the risk premium, the exits of the whole frame and the gate's seven kinds,
# written out since its C step (M8) as sum()'s loop from Python 3.12, are S's own sum()
# over the same terms in the same order where sum() compensates, the exits' opening count
# the twin's 0.0 plus its count issued, S's 1.0; and its two strands, one cell a month,
# form S's products in S's order.  Where sum() adds left to right, on Python 3.11, two of
# its residuals part (CHILD_FLOORS_3_11, below).
TWIN_FLOORS = {}
# WholeLife_KR_SEC's twins are WholeLife_KR_S's floats in every cell on any Python, each to
# the bit, but one: its two strands' recursions, one cell a month, and its value loops form
# S's products in S's order, and its claims' total, sum()'s loop over the same three kinds
# written out since its C step (M4), is S's sum() to the bit where sum() compensates, and
# on Python 3.11, where S's sum() adds left to right, parts from it only in a month all
# three kinds are paid and a plain sum parts, a 감액 month, which on the ten twins none is
# (measured at M4).  The one is check_decrement_sum_resid.  WholeLife_KR_S re-adds every
# exit and every 부활 from issue at every month with sum(), which modelx holds in memory as
# the square of the frame's months, 318 MiB a point; the SEC model carries the two totals as
# running totals, pols_exit_cum and pols_reinstate_cum, one cell a month, each month's
# terms added to the total before it, left to right (KRLIB-SEC-PLAN.md §6.2, *Decided* 6's
# alternative).  That is sum()'s float where it adds left to right, on Python 3.11, where
# the residual is held to the bit; where it compensates, from 3.12, the residual, a
# rounding about zero, parts from S's in its last bits, by at most 2.0e-15 over the 8,700
# months of the ten twins, and is held to 1e-11, a tenth of its check's tolerance,
# roll_fwd_tol a life on the books, 1e-10 on a twin, the parting 5,000 times below it
# (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, as the review of M9 extended it
# to every residual a check holds).  test_whole_life_kr_sec.py holds the running totals to
# their left-to-right sums by float.hex, on any Python.
# CI_KR_SEC's twins are CI_KR_S's floats in every cell where sum() compensates, each to the
# bit, on Python 3.12 and later: its two states' recursions, one cell a month, form S's
# products in S's order; its loops over the cohorts, the payable residual's and the post-CI
# deaths' under the loan, add S's terms in S's order, the 감액 cohorts and then the full
# ones, each by its label, a label S forms with no entrants adding 0.0, which no sum moves;
# its claims' total adds the five kinds left to right, as S's expression does; and the
# decrement sum's total, which CI_KR_S re-adds from issue at every month with sum(), is
# carried one cell a month as sum() carries it, its running sum and its error (pols_exit_run
# and pols_exit_err).  Each of the three sums is written out since its C step (M6) as
# sum()'s loop from 3.12, and the decrement sum's was a left-to-right running total at its
# E step, held here to 1e-11 where sum() compensates; so the floor moved with the C step to
# where sum() adds left to right.  test_ci_insurance_kr_sec.py holds the sums themselves by
# float.hex, on any Python, and against S's where sum() compensates.
SUM_COMPENSATES = sum([0.1] * 10) == 1.0
if SUM_COMPENSATES:
    TWIN_FLOORS["WholeLife_KR_SEC"] = {"check_decrement_sum_resid": 1e-11}
# test_whole_life_s_floor_holds_exactly_where_sum_compensates holds WholeLife_KR_SEC's
# floor's scope (M4's review, finding 4).

# Python 3.11's sum() adds left to right, uncompensated, and there Term_KR_S's sums round
# apart from Term_KR_SEC's loops in their last bits (KRLIB-SEC-PLAN.md, M2): the two
# residuals that are roundings about zero then part, the pool's in the months of all ten
# twins, by at most 5.5e-17, and the count's roll-forward on the 부활 point, twin 8, by at
# most 4.3e-19, and no other cell T1 compares, a premium's whole won among them, moves at
# 1e-9.  There they are held to a tenth of their checks' tolerance, roll_fwd_tol times
# the lives on the books, 1e-12 on every twin, so 1e-13: a floor at or above a check's
# tolerance compares nothing the check's bool does not (KRLIB-SEC-PLAN.md §4, *Decided at
# the review of M15*, extended at the review of M9 to every residual a check holds; M2's
# review, finding 10), and 1e-13 sits 1,800 times above the larger parting.  Wherever sum()
# compensates they are held to the bit, and test_term_life_kr_sec.py holds the sums
# themselves by float.hex.
if not SUM_COMPENSATES:
    TWIN_FLOORS["Term_KR_SEC"] = {"check_lapse_pool_resid": 1e-13,
                                  "check_pols_roll_fwd_resid": 1e-13}
# test_term_s_floors_hold_exactly_where_sum_adds_left_to_right holds the floors' scope.


def immediate_money_floor(proj):
    """The floor of a residual of Immediate_KR_SEC's in money: 1e-13 of the twin's single
    premium, a tenth of its checks' tolerance, ``val_tol`` times the premium
    (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*)."""
    return 1e-13 * proj.prem_pp()


# Immediate_KR_S's two sums part from Immediate_KR_SEC's compensated loops there too
# (KRLIB-SEC-PLAN.md, M16): the life annuity's factor, on the five life twins, and with it
# the monthly annuity struck from it, every flow it pays and the fund it is paid from, by
# a few ulps, at most 1.2e-12 relative, which T1's 1e-9 compares as equal; and the two
# residuals that rebuild them, each a rounding about zero, the fund's roll-forward on the
# five life twins and the inception identity's present value on them and on the two
# certain twins, by at most 3.0e-15 and 2.8e-15 of the twin's premium, 7.2e-7 and 3.8e-6
# won.  A floor in won the same on every twin cannot sit inside each twin's check, val_tol
# times its premium, 1e-5 won at the premium's floor, and above those partings, so each is
# floored at a tenth of its check's tolerance on the twin, immediate_money_floor, the
# floor test_immediate_annuity_kr_sec.py compares them at with S everywhere; wherever
# sum() compensates they are held to the bit, and that module holds the sums themselves by
# float.hex.
if not SUM_COMPENSATES:
    TWIN_FLOORS["Immediate_KR_SEC"] = {"check_annuity_basis_resid": immediate_money_floor,
                                       "check_av_roll_fwd_resid": immediate_money_floor}
# test_immediate_s_floors_hold_exactly_where_sum_adds_left_to_right holds their scope.


def cancer_money_floor(proj):
    """The floor of Cancer_KR_SEC's cash flow statement's residual, in money: a tenth of
    ``check_net_cf``'s tolerance on the twin, ``roll_fwd_tol``, 1e-10, times its sum
    assured and its policies (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*)."""
    return 1e-11 * max(proj.sum_assured(), 1.0) * max(proj.policy_count(), 1.0)


# Cancer_KR_S's four sums part from Cancer_KR_SEC's compensated loops there too
# (KRLIB-SEC-PLAN.md, M12): the claims' total, the risk premium's seven kinds and each
# diagnosed state's six buckets, by an ulp, which T1's 1e-9 compares as equal; and four
# residuals that read them, each a rounding about zero: the count's roll-forward on 334 of
# the ten twins' months and arguments, by at most 1.1e-16; the diagnosed count's, on 1,140,
# by at most 2.8e-17; the duration ledger's, on 224, by at most 3.5e-18; and the cash flow
# statement's, whose net_cf reads the total, on 1,808, by at most 5.8e-11 won.  Each is
# floored at a tenth of its check's tolerance, roll_fwd_tol times the policies, 1e-10 on a
# twin, and the statement's times its sum assured too, cancer_money_floor, 3.0e-4 won on
# the anchor's twin: a floor at or above a check's tolerance compares nothing the check's
# bool does not (§4, *Decided at the review of M15*, extended at the review of M9), and
# each sits 5 million times above its parting.  Wherever sum() compensates they are held
# to the bit, and test_cancer_kr_sec.py holds the sums themselves by float.hex.
if not SUM_COMPENSATES:
    TWIN_FLOORS["Cancer_KR_SEC"] = {"check_pols_roll_fwd_resid": 1e-11,
                                    "check_cancer_roll_fwd_resid": 1e-11,
                                    "check_canc_dur_ledger_resid": 1e-11,
                                    "check_net_cf_resid": cancer_money_floor}
# test_cancer_s_floors_hold_exactly_where_sum_adds_left_to_right holds their scope.


def child_exit_floor(proj):
    """The floor of Child_KR_SEC's exit identity's residual: a tenth of the tolerance of
    ``check_exit_total`` on the twin, ``roll_fwd_tol``, 1e-10, times its frame's months and
    its policies on the books (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*)."""
    return 1e-11 * proj.proj_len() * max(proj.pols_on_books(), 1.0)


def child_money_floor(proj):
    """The floor of Child_KR_SEC's cash flow statement's residual, in money: a tenth of
    ``check_net_cf``'s tolerance on the twin, ``val_tol``, 1e-7, times its 상해후유장해 sum
    assured and its policies on the books (KRLIB-SEC-PLAN.md §4, *Decided at the review of
    M15*)."""
    return 1e-8 * max(proj.sum_assured(proj.SA_DISABILITY), 1.0) * max(
        proj.pols_on_books(), 1.0)


# Child_KR_S's sums part from Child_KR_SEC's compensated loops there (KRLIB-SEC-PLAN.md,
# M8), the claims' total, the benefit cost and the exits by an ulp, which T1's 1e-9 compares
# as equal; and two residuals that read them, each a rounding about zero: the exit
# identity's, on 8 of the ten twins, by at most 1.2e-15, and the cash flow statement's,
# whose net_cf reads the total, in 2,648 of their months, by at most 1.5e-11 won (measured
# at M8).  Each is floored at a tenth of its check's tolerance on the twin,
# child_exit_floor and child_money_floor, 3.6e-9 and 0.2 won at the least on the ten twins
# (8.4e-9 on the eight whose residual parts), each millions of times above its parting;
# wherever sum() compensates they are held to the bit, and test_child_kr_sec.py holds the
# sums themselves by float.hex.
CHILD_FLOORS_3_11 = {"check_exit_total_resid": child_exit_floor,
                     "check_net_cf_resid": child_money_floor}
if not SUM_COMPENSATES:
    TWIN_FLOORS["Child_KR_SEC"] = dict(CHILD_FLOORS_3_11)
# test_child_s_floors_hold_exactly_where_sum_adds_left_to_right holds their scope.


def ci_money_floor(proj):
    """The floor of CI_KR_SEC's cash flow statement's residual, in money: a tenth of
    ``check_net_cf``'s tolerance on the twin, ``val_tol``, 1e-8, times its sum assured and
    the lives on its books (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*)."""
    return 1e-9 * max(proj.sum_assured(), 1.0) * max(proj.pols_on_books(), 1.0)


# CI_KR_S's three sums part from CI_KR_SEC's compensated loops on Python 3.11 (M6): the
# payable post-CI residual's loop over the cohorts, on every twin in the months the floor
# of the account crosses the nominals, and with it the post-CI deaths it weighs, the
# claims' total, net_cf and the average residual, by at most 2.1e-15 relative, which T1's
# 1e-9 compares as equal; the post-CI deaths' loop under the loan on twin 7; and the
# decrement sum's total.  Two residuals that read them, each a rounding about zero, part
# too: the decrement sum's on all nine twins, in 5,825 of their 7,728 months, by at most
# 1.4e-15 of a life, and the cash flow statement's on 278 months, by at most 5.8e-11 won.
# Each is floored at a tenth of its check's tolerance on the twin: roll_fwd_tol times the
# lives on the books, 1e-10 on a twin, so 1e-11, 7,000 times above its parting; and
# val_tol times the sum assured and the lives, ci_money_floor, 0.01 won at the least
# cover, 170 million times above its (KRLIB-SEC-PLAN.md §4, *Decided at the review of
# M15*, extended at the review of M9).  The post-CI floor's residual, a min() of each limb
# against 0, parts on no twin.  Wherever sum() compensates every twin is held to the bit.
if not SUM_COMPENSATES:
    TWIN_FLOORS["CI_KR_SEC"] = {"check_decrement_sum_resid": 1e-11,
                                "check_net_cf_resid": ci_money_floor}
# test_ci_s_floors_hold_exactly_where_sum_adds_left_to_right holds their scope.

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
# first that opens on exactly 0 or less (UKLIB-SEC-PLAN.md §6.6).  No krlib model's frame
# ends apart from its twin's yet, so there is none: Term_KR_SEC's ends at end_mth(),
# Term_KR_S's frame from issue, the maturity at the end of cover, on every twin,
# Immediate_KR_SEC's at its end_mth(), Immediate_KR_S's frame from inception,
# Medical_KR_SEC's at its end_mth(), Medical_KR_S's frame from issue, the end of the last
# 재가입 (*jaegaip*, re-entry) period or of max_cover_age, whichever comes first,
# WholeLife_KR_SEC's at end_mth(), WholeLife_KR_S's, the end of the table's terminal year,
# VA_KR_SEC's at its end_mth(), VA_KR_S's frame from issue to the table's terminal
# age: no frame turns on the account, which may run to 0 and stay there, the 월공제액
# capped at it and the guarantees paying on from the 일반계정 (KRLIB-SEC-PLAN.md §6.9,
# *Decided* 9), Cancer_KR_SEC's at its end_mth(), Cancer_KR_S's frame from issue, the
# 100세 계약해당일, LTC_KR_SEC's at its end_mth(), LTC_KR_S's frame from issue, the 만기
# instant its last row, Pension_KR_SEC's at its end_mth(), Pension_KR_S's frame from issue,
# 12 proj_years(), to the table's terminal age on the 종신연금형 and to the last instalment
# on the 확정기간연금형: no frame turns on the account either, which a 납입유예 may run below
# 0, and CI_KR_SEC's at its end_mth(), CI_KR_S's frame from issue to the end of the table's
# terminal year, whatever its cohorts hold: the post-CI policies die by the same terminal
# age as the pre-CI ones, and Child_KR_SEC's at its end_mth(), Child_KR_S's frame from
# issue, the terminal 계약해당일 its last row.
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


@sec_family
def test_new_business_twins_agree_with_s_cell_by_cell(name, model, twin_model, read_log):
    """T1, the twin identity: on new business the SEC model is its S model (§5.2).

    For every SEC row that is the ``"twin"`` of an S row and issued at ``t = 0``, where the
    two clocks coincide, every cell of the S model must agree with the SEC model's at every
    argument tuple the S cell cached inside its frame in the S model's own sweep, and an S
    cell the SEC model lacks fails. The cells whose meaning SEC changes by design are
    exempt: ``kr_sec_support.TWIN_EXEMPT_DEFAULT``, and the product's own in
    ``kr_sec_support.SEC_SPECS``, where a cell SEC drops is named too. Through this, every
    S worked example, its intermediate cells included, becomes an SEC assertion with no
    golden restated. At stage ``"EC"`` the SEC model spells S's timings and phases as int
    References named as S's strings (R9, R10), and ``kr_sec_support.codes`` maps the one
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
    for :data:`TWIN_FLOORS`, the cells a product names with its floor and its reason, a
    number, or a function of the SEC twin where the floor scales with the twin's money.  And
    a twin whose SEC frame ends before S's, by a design :data:`TWIN_FRAME_ENDS` names point
    by point, is held to the two frames it names and to the cause of the departure, and
    compared over the months before the SEC frame's last, where the two run alike, its
    product module holding the rest.

    At least one pair must be compared. Every S table has new-business points, so an empty
    comparison means the twins have gone missing, and a check that compares nothing is how
    coverage disappears without a failure.

    The comparison evaluates the SEC model beyond its base sweep: at every argument tuple S
    cached, and ``kr_sec_support.sweep`` reaches those through every ``result_*`` cells,
    not ``result_cf()`` alone. It does so inside ``read_log``'s window, whose reads
    ``test_inputs_are_read_once_not_once_per_model_point`` holds to
    :data:`kr_registry.INPUT_FILES`, the base sweep's set, and it runs after that test or
    before it depending on the pytest version (see the section comment). A cell only T1
    reaches that reads an input would then fail the read-once test under one pytest and
    pass it under the other, which was shown on a stand-in. So this runs the base sweep
    first, which on a warm instance evaluates nothing, and then takes whatever the
    comparison read back out of the log, and the read-once test sees the same reads in
    either order.
    """
    from kr_sec_support import SEC_SPECS, TWIN_EXEMPT_DEFAULT, codes, sweep, twin_mismatches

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
                                         codes=codes(sec_proj),
                                         atol=floor(sec_proj) if callable(floor) else floor)
            mismatches += [f"point {point_id}: {m}" for m in found]
            # S's projection of this point is read by nothing after its pair: the copy is
            # this test's alone.  Released here, so the S twins' sweeps are held one at a
            # time and not all ten until the module moves on: WholeLife_KR_S's decrement
            # sum holds the square of its frame, 318 MiB a point (KRLIB-SEC-PLAN.md §6.2,
            # Record — M3, Decided 6).
            del s_proj
            twin_model.Projection.clear_at(s_key)
    finally:
        del read_log[mark:]
    assert pairs, f"{name}: no SEC row is the new-business twin of a {twin} row"
    assert not mismatches, (
        f"{name} differs from {twin} in {len(mismatches)} places, first:\n  "
        + "\n  ".join(mismatches[:20]))


# The floors Term_KR_SEC takes where sum() adds left to right, and nowhere else: a tenth of
# the checks' 1e-12.
TERM_FLOORS_3_11 = {"check_lapse_pool_resid": 1e-13, "check_pols_roll_fwd_resid": 1e-13}


def test_term_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Term_KR_SEC``'s two residuals exactly where ``sum()`` adds
    floats left to right, as on Python 3.11, and nowhere else.

    :data:`SUM_COMPENSATES` must be ``sum()``'s own answer on this interpreter, which
    ``math.fsum``, rounding once, gives too.  Where it compensates, from Python 3.12, the
    twins are ``Term_KR_S``'s bit for bit and T1 holds every cell with no floor: a floor
    there would hide a residual parted by a loop that no longer sums as ``sum`` does, and
    T1 would pass it on every Python.  Where it does not, the two residuals take
    :data:`TERM_FLOORS_3_11`, no more cells and no wider floor.  T1 itself fails only where
    the condition is inverted and on Python 3.11, which one leg of CI runs; this holds the
    scope on every Python.  And on every Python each floor is a tenth of the tolerance its
    check holds the residual to on a twin, ``roll_fwd_tol``, read from the model's source,
    one life on the books: a floor at or above it would compare nothing the check's bool
    does not (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, extended at the review
    of M9; M2's review, finding 10).
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    source = (model_path("Term_KR_SEC") / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    tol = float(re.search(r"^roll_fwd_tol = (\S+)$", source, re.MULTILINE).group(1))
    assert TERM_FLOORS_3_11 == {"check_lapse_pool_resid": tol / 10,
                                "check_pols_roll_fwd_resid": tol / 10}, (tol,
                                                                         TERM_FLOORS_3_11)
    if SUM_COMPENSATES:
        assert "Term_KR_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Term_KR_SEC") == TERM_FLOORS_3_11, TWIN_FLOORS


# The floors Immediate_KR_SEC takes where sum() adds left to right, and nowhere else.
IMMEDIATE_FLOORS_3_11 = {"check_annuity_basis_resid": immediate_money_floor,
                         "check_av_roll_fwd_resid": immediate_money_floor}


def test_immediate_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Immediate_KR_SEC``'s two residuals in money exactly where
    ``sum()`` adds floats left to right, as on Python 3.11, and nowhere else, each at a
    tenth of its check's tolerance on the twin.

    Where ``sum()`` compensates, from Python 3.12, the twins are ``Immediate_KR_S``'s bit
    for bit and T1 holds every cell with no floor, as Term's are held.  Where it does not,
    the two residuals take :data:`IMMEDIATE_FLOORS_3_11`, no more cells and no other
    floor: 1e-13 of the twin's single premium, which on a twin of 1.5bn won is 1.5e-4 won,
    a tenth of its checks' ``val_tol`` times the premium, 1e-12 (KRLIB-SEC-PLAN.md §4,
    *Decided at the review of M15*).  T1 itself fails only where the condition is inverted
    and on Python 3.11, which one leg of CI runs; this holds the scope and the floor on
    every Python.
    """
    class Twin:
        def prem_pp(self):
            return 1.5e9
    assert immediate_money_floor(Twin()) == 1e-13 * 1.5e9
    if SUM_COMPENSATES:
        assert "Immediate_KR_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Immediate_KR_SEC") == IMMEDIATE_FLOORS_3_11, TWIN_FLOORS


CANCER_FLOORS_3_11 = {"check_pols_roll_fwd_resid": 1e-11,
                      "check_cancer_roll_fwd_resid": 1e-11,
                      "check_canc_dur_ledger_resid": 1e-11,
                      "check_net_cf_resid": cancer_money_floor}


def test_cancer_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Cancer_KR_SEC``'s four residuals exactly where ``sum()``
    adds floats left to right, as on Python 3.11, and nowhere else, each at a tenth of its
    check's tolerance on the twin.

    Where ``sum()`` compensates, from Python 3.12, the twins are ``Cancer_KR_S``'s bit for
    bit and T1 holds every cell with no floor, as Term's are held.  Where it does not, the
    four residuals take :data:`CANCER_FLOORS_3_11`, no more cells and no other floor: the
    three of counts 1e-11, a tenth of their checks' ``roll_fwd_tol``, 1e-10, on a twin
    counting 1, and the cash flow statement's 1e-11 of the twin's sum assured, which on the
    anchor's twin of 30,000,000 won is 3e-4 won, a tenth of ``check_net_cf``'s tolerance
    (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*).  T1 itself fails only where
    the condition is inverted and on Python 3.11, which one leg of CI runs; this holds the
    scope and the floor on every Python.
    """
    class Twin:
        def sum_assured(self):
            return 30_000_000.0

        def policy_count(self):
            return 1.0
    assert cancer_money_floor(Twin()) == 1e-11 * 30_000_000.0
    if SUM_COMPENSATES:
        assert "Cancer_KR_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Cancer_KR_SEC") == CANCER_FLOORS_3_11, TWIN_FLOORS


def test_child_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``Child_KR_SEC``'s two residuals exactly where ``sum()`` adds
    floats left to right, as on Python 3.11, and nowhere else, each at a tenth of its
    check's tolerance on the twin.

    Where ``sum()`` compensates, from Python 3.12, the twins are ``Child_KR_S``'s bit for
    bit and T1 holds every cell with no floor.  Where it does not, the exit identity's and
    the cash flow statement's residuals take :data:`CHILD_FLOORS_3_11`, no more cells and
    no other floor: the exit identity's 1e-11 of the frame's months and its lives,
    ``roll_fwd_tol`` a tenth, 1.2e-8 on the anchor's twin of 1,201 months, and the
    statement's 1e-8 of the 상해후유장해 sum assured and its lives, ``val_tol`` a tenth,
    1.0 won on the anchor's twin of 100,000,000 won (KRLIB-SEC-PLAN.md §4, *Decided at the
    review of M15*).  T1 itself fails only where the condition is inverted and on Python
    3.11, which one leg of CI runs; this holds the scope and the floors on every Python.
    """
    class Twin:
        SA_DISABILITY = 0

        def sum_assured(self, cover):
            assert cover == 0
            return 100_000_000.0

        def pols_on_books(self):
            return 1.0

        def proj_len(self):
            return 1201
    assert child_exit_floor(Twin()) == 1e-11 * 1201
    assert child_money_floor(Twin()) == 1e-8 * 100_000_000.0
    if SUM_COMPENSATES:
        assert "Child_KR_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("Child_KR_SEC") == CHILD_FLOORS_3_11, TWIN_FLOORS


CI_FLOORS_3_11 = {"check_decrement_sum_resid": 1e-11, "check_net_cf_resid": ci_money_floor}


def test_ci_s_floors_hold_exactly_where_sum_adds_left_to_right():
    """``TWIN_FLOORS`` floors ``CI_KR_SEC``'s two residuals exactly where ``sum()`` adds
    floats left to right, as on Python 3.11, and nowhere else, each at a tenth of its
    check's tolerance on the twin.

    Where ``sum()`` compensates, from Python 3.12, the twins are ``CI_KR_S``'s bit for bit
    and T1 holds every cell with no floor, the decrement sum's total among them, which the
    C step (M6) carries as ``sum()`` carries it: a floor there would hide a residual parted
    by a loop that no longer sums as ``sum`` does.  Where it does not, the two residuals
    take :data:`CI_FLOORS_3_11`, no more cells and no other floor: the decrement sum's
    1e-11, a tenth of its check's ``roll_fwd_tol``, read from the model's source, on a twin
    counting 1, and the cash flow statement's 1e-9 of the twin's sum assured times the
    lives on its books, which on the least cover, 10,000,000 won, is 0.01 won, a tenth of
    ``check_net_cf``'s ``val_tol`` times them (KRLIB-SEC-PLAN.md §4, *Decided at the review
    of M15*).  T1 itself fails only where the condition is inverted and on Python 3.11,
    which one leg of CI runs; this holds the scope and the floors on every Python.
    """
    source = (model_path("CI_KR_SEC") / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    roll = float(re.search(r"^roll_fwd_tol = (\S+)$", source, re.MULTILINE).group(1))
    val = float(re.search(r"^val_tol = (\S+)$", source, re.MULTILINE).group(1))
    assert math.isclose(CI_FLOORS_3_11["check_decrement_sum_resid"] * 10, roll,
                        rel_tol=1e-12), (roll, CI_FLOORS_3_11)

    class Twin:
        def sum_assured(self):
            return 10_000_000.0

        def pols_on_books(self):
            return 1.0
    assert math.isclose(ci_money_floor(Twin()) * 10, val * 10_000_000.0, rel_tol=1e-12), (
        val, ci_money_floor(Twin()))
    if SUM_COMPENSATES:
        assert "CI_KR_SEC" not in TWIN_FLOORS, TWIN_FLOORS
    else:
        assert TWIN_FLOORS.get("CI_KR_SEC") == CI_FLOORS_3_11, TWIN_FLOORS


# The floor WholeLife_KR_SEC takes where sum() compensates, and nowhere else: a tenth of the
# decrement sum's check's tolerance on a twin, roll_fwd_tol a life on the books.
WHOLE_LIFE_FLOORS = {"check_decrement_sum_resid": 1e-11}


def test_whole_life_s_floor_holds_exactly_where_sum_compensates():
    """``TWIN_FLOORS`` floors ``WholeLife_KR_SEC``'s decrement sum's residual exactly where
    ``sum()`` compensates, from Python 3.12, and nowhere else, at a tenth of its check's
    tolerance on a twin (M4's review, finding 4).

    :data:`SUM_COMPENSATES` must be ``sum()``'s own answer on this interpreter, which
    ``math.fsum``, rounding once, gives too.  ``WholeLife_KR_S`` re-adds every exit and
    every 부활 from issue at every month with ``sum()``, and the SEC model carries the two
    totals as running totals, left to right: ``sum()``'s floats where it adds left to
    right, as on Python 3.11, where T1 holds every twin with no floor, and a rounding apart
    where it compensates, where the residual takes :data:`WHOLE_LIFE_FLOORS`, no more cells
    and no wider floor.  T1 itself fails only where the condition is inverted, and passes
    any wider floor; this holds the scope and the floor on every Python: a tenth of
    ``roll_fwd_tol``, read from the model's source, to the float's rounding, ``1e-10 / 10``
    being a float above 1e-11, one life on the books.  A floor at or above the tolerance
    would compare nothing the check's bool does not (KRLIB-SEC-PLAN.md §4, *Decided at the
    review of M15*, extended at the review of M9).
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    source = (model_path("WholeLife_KR_SEC") / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    tol = float(re.search(r"^roll_fwd_tol = (\S+)$", source, re.MULTILINE).group(1))
    assert set(WHOLE_LIFE_FLOORS) == {"check_decrement_sum_resid"}, WHOLE_LIFE_FLOORS
    floor = WHOLE_LIFE_FLOORS["check_decrement_sum_resid"]
    assert math.isclose(floor, tol / 10, rel_tol=1e-15), (floor, tol)
    if SUM_COMPENSATES:
        assert TWIN_FLOORS.get("WholeLife_KR_SEC") == WHOLE_LIFE_FLOORS, TWIN_FLOORS
    else:
        assert "WholeLife_KR_SEC" not in TWIN_FLOORS, TWIN_FLOORS


def test_pension_s_twins_take_no_floor_on_any_python():
    """``TWIN_FLOORS`` holds no floor for ``Pension_KR_SEC``, where ``sum()`` compensates or
    adds left to right (M20's review, finding 7).

    :data:`SUM_COMPENSATES` must be ``sum()``'s own answer on this interpreter, which
    ``math.fsum``, rounding once, gives too.  ``Pension_KR_SEC``'s three sums are S's
    ``sum()`` written out as it adds floats from Python 3.12, its twins S's bits where it
    compensates, and on Python 3.11, where S's ``sum()`` adds left to right, the cap and the
    연금수령한도's residual part from S's by at most 1.4e-16 and 3.2e-16 relative, which T1's
    1e-9 compares as equal, no residual rounding about zero: so the rule (KRLIB-SEC-PLAN.md
    §4, *Decided at the review of M15*, as refined and extended) asks no floor of it on
    either Python, and T1 holds its twins at atol 0.  A floor would loosen a comparison and
    so fail nothing; this holds its absence on every Python, as the scope tests above hold
    Term's, Immediate's, Cancer's, Child's and CI's floors to their own.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    assert "Pension_KR_SEC" not in TWIN_FLOORS, TWIN_FLOORS


@sec_family
def test_the_sec_entry_agrees_with_its_twin_and_its_stage(name):
    """The registry entry is consistent with itself and with its twin (D1, D2, D10).

    The twin is a registered S model in the same product directory, whose input tables the
    SEC model reads rather than copies (D1, KRLIB-SEC-PLAN.md KR1), and the SEC model
    carries its name with :data:`SEC_LETTERS` after the grid letter. The stage is ``"E"``
    or ``"EC"``, and the parameter follows it: ``point_id`` through the E step, and ``idx``
    once the C step has made the model compilable (R4). And ``closing_pols_if``, which
    switches the ``pols_if`` convention off, is the models' that :data:`CLOSING_POLS_IF`
    names alone, none in krlib yet (D5, KRLIB-SEC-PLAN.md KR5), as ``obligation_pols_if``,
    which switches it off too, is ``Immediate_KR_SEC``'s (:data:`OBLIGATION_POLS_IF`;
    KRLIB-SEC-PLAN.md §9, item 15).
    """
    entry = meta(name)
    if entry.get("closing_pols_if"):
        assert name in CLOSING_POLS_IF, (
            f"{name} is registered closing_pols_if, which skips "
            f"test_pols_if_is_the_count_before_decrements; D5 grants that to "
            f"{', '.join(sorted(CLOSING_POLS_IF)) or 'no krlib model'} alone")
    if entry.get("obligation_pols_if"):
        assert name in OBLIGATION_POLS_IF, (
            f"{name} is registered obligation_pols_if, which skips "
            f"test_pols_if_is_the_count_before_decrements; KRLIB-SEC-PLAN.md §9 item 15 "
            f"grants that to {', '.join(sorted(OBLIGATION_POLS_IF))} alone")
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


# Two rules each SEC model's own files keep, read from its model's code and its module's,
# statically, in seconds: the C step's int References (JPLIB-SEC-PLAN.md §4, *Settled by
# Term's C step*, which KRLIB-SEC-PLAN.md §4 takes whole) and the first CI run's child
# processes writing UTF-8 (KRLIB-SEC-PLAN.md §4, *Decided at the first CI run*). LTC's
# module held both of its own model from M14's review and Child's the first from M8's; the
# Close took them here, over every SEC model (KRLIB-SEC-PLAN.md §6.6, M14's review,
# *Decided* 2): every model kept the first, and the Close gave the env to the three
# children of each module but LTC's and Pension's, which kept the second. The Close's
# review widened both (its findings 1 and 2): the first follows each value through a
# formula's locals, reads Data's formulas and proj_len's frame, and names its one
# exemption; the second holds the reader's half of the pipe too, the rework giving
# encoding="utf-8" to the 27 children read as text without it. The first is a convention
# of stage "EC", here although it needs no build, beside the second, which every SEC
# module keeps.


def _space_references(name, space):
    """The References ``name``'s ``space`` assigns in its ``__init__.py``, a name to a literal
    value, as the model is serialized."""
    source = (model_path(name) / space / "__init__.py").read_text(encoding="utf-8")
    return {node.targets[0].id: node.value.value for node in ast.parse(source).body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and isinstance(node.value, ast.Constant)}


def _sec_module(name):
    """``name``'s own test module, ``test_<product>_kr_sec.py``, parsed."""
    path = LIB / "tests" / f"test_{model_path(name).parent.name}_kr_sec.py"
    return ast.parse(path.read_text(encoding="utf-8"))


def _module_strings(tree, target):
    """The strings of the module-level tuple ``target`` in ``tree``, each starred name in it
    a module-level tuple of the module's own, resolved the same way."""
    assigned = {node.targets[0].id: node.value for node in tree.body
                if isinstance(node, ast.Assign) and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)}

    def strings(value):
        assert isinstance(value, (ast.Tuple, ast.List)), ast.unparse(value)
        found = []
        for element in value.elts:
            if isinstance(element, ast.Constant) and isinstance(element.value, str):
                found.append(element.value)
            elif isinstance(element, ast.Starred) and isinstance(element.value, ast.Name):
                found.extend(strings(assigned[element.value.id]))
            else:
                raise AssertionError(f"{target}: {ast.unparse(element)} is no string")
        return found

    assert target in assigned, f"the module has no {target}"
    return strings(assigned[target])


def _refusal(statement):
    """Whether ``statement`` is a refusal: an ``if`` whose body is only ``raise`` statements
    and which has no ``else``."""
    return (isinstance(statement, ast.If) and bool(statement.body)
            and all(isinstance(s, ast.Raise) for s in statement.body)
            and not statement.orelse)


def _merged(*states):
    """The names any of ``states`` leaves holding an int Reference, and what each holds.
    """
    out = {}
    for state in states:
        for local, refs in state.items():
            out[local] = out.get(local, set()) | refs
    return out


class _IntFlow:
    """Where the int References' values go in one formula, statement by statement, the rule
    :func:`test_every_int_reference_is_a_bound_only_refusals_read` gives.

    ``names`` are the References the formula reads by name, ``attributes`` those it reads
    as ``data.<name>``; ``label`` names a Reference in a fault.  :meth:`block` follows a
    body, the names holding a value in ``held``, a local mapped to the References whose
    values it holds; each fault is ``(what, line, references)``.
    """

    def __init__(self, names, attributes, label):
        self.names, self.attributes, self.label = set(names), set(attributes), label
        self.faults = set()

    def reads(self, node, held):
        """The References ``node`` reads, by name, as ``data.<name>`` or through a local
        that holds one."""
        found = set()
        if node is None:
            return found
        for part in ast.walk(node):
            if isinstance(part, ast.Name) and isinstance(part.ctx, ast.Load):
                if part.id in self.names:
                    found.add(self.label(part.id))
                found |= held.get(part.id, set())
            elif (isinstance(part, ast.Attribute) and isinstance(part.value, ast.Name)
                  and part.value.id == "data" and part.attr in self.attributes):
                found.add(f"Data.{part.attr}")
        return found

    def fault(self, what, node, found):
        self.faults.add((what, node.lineno, frozenset(found)))

    def bind(self, target, found, held, free):
        """``target`` now holds ``found``: a name, each name of a tuple, or the name a
        subscript or an attribute stores into.  A plain assignment of nothing held frees a
        name (``free``); a subscript's index is read as part of what it stores."""
        if isinstance(target, ast.Name):
            if found:
                held[target.id] = (set() if free else held.get(target.id, set())) | found
            elif free:
                held.pop(target.id, None)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for element in target.elts:
                self.bind(element, found, held, free)
        elif isinstance(target, ast.Starred):
            self.bind(target.value, found, held, free)
        elif isinstance(target, (ast.Subscript, ast.Attribute)):
            stored, root = set(found), target
            while isinstance(root, (ast.Subscript, ast.Attribute)):
                if isinstance(root, ast.Subscript):
                    stored |= self.reads(root.slice, held)
                root = root.value
            if isinstance(root, ast.Name) and stored:
                held[root.id] = held.get(root.id, set()) | stored

    def carried(self, node, held, in_refusal=False):
        """Each assignment expression (``:=``) in ``node`` binds its name; in a refusal's
        condition one reading a value carries it out, a fault."""
        for part in ast.walk(node) if node is not None else ():
            if isinstance(part, ast.NamedExpr):
                found = self.reads(part.value, held)
                if found and in_refusal:
                    self.fault("an assignment expression carries it out of a refusal",
                               part, found)
                self.bind(part.target, found, held, free=True)

    def block(self, body, held):
        for statement in body:
            held = self.statement(statement, held)
        return held

    def statement(self, st, held):
        if _refusal(st):
            self.carried(st.test, held, in_refusal=True)
            return held
        if isinstance(st, (ast.Assign, ast.AnnAssign)):
            if st.value is None:
                return held
            self.carried(st.value, held)
            found = self.reads(st.value, held)
            for target in (st.targets if isinstance(st, ast.Assign) else [st.target]):
                self.bind(target, found, held, free=True)
        elif isinstance(st, ast.AugAssign):
            self.carried(st.value, held)
            self.bind(st.target, self.reads(st.value, held), held, free=False)
        elif isinstance(st, ast.Return):
            self.carried(st.value, held)
            found = self.reads(st.value, held)
            if found:
                self.fault("returned", st, found)
        elif isinstance(st, ast.If):
            self.carried(st.test, held)
            found = self.reads(st.test, held)
            if found:
                self.fault("tested by an if that is not a refusal", st, found)
            held = _merged(self.block(st.body, dict(held)),
                           self.block(st.orelse, dict(held)))
        elif isinstance(st, (ast.For, ast.AsyncFor, ast.While)):
            head = st.test if isinstance(st, ast.While) else st.iter
            self.carried(head, held)
            found = self.reads(head, held)
            if found:
                self.fault("a loop runs on it", st, found)
            if not isinstance(st, ast.While):
                self.bind(st.target, found, held, free=True)
            while True:
                settled = _merged(held, self.block(st.body, dict(held)))
                if settled == held:
                    break
                held = settled
            held = self.block(st.orelse, held)
        elif isinstance(st, (ast.With, ast.AsyncWith)):
            for item in st.items:
                found = self.reads(item.context_expr, held)
                if found:
                    self.fault("a with statement reads it", st, found)
            held = self.block(st.body, held)
        elif isinstance(st, ast.Try):
            held = self.block(st.body, held)
            held = _merged(held, *(self.block(h.body, dict(held)) for h in st.handlers))
            held = self.block(st.finalbody, self.block(st.orelse, held))
        else:
            found = self.reads(st, held)
            if found:
                self.fault(f"{type(st).__name__} statement reads it", st, found)
        return held


def _formulas(tree):
    """A space's formulas as modelx serializes them: each ``def``, and each ``name =
    lambda`` at the module's top, by name."""
    found = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            found[node.name] = node
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1
              and isinstance(node.targets[0], ast.Name)
              and isinstance(node.value, ast.Lambda)):
            found[node.targets[0].id] = node.value
    return found


def _frame_reads(function, names, attributes):
    """The int References that reach what ``function`` returns through its assignments, read
    backwards from each ``return``: ``proj_len``'s frame, ``n``."""
    def read(node):
        got = {part.id for part in ast.walk(node) if isinstance(part, ast.Name)}
        return got | {f"data.{part.attr}" for part in ast.walk(node)
                      if isinstance(part, ast.Attribute)
                      and isinstance(part.value, ast.Name) and part.value.id == "data"}

    feeds = {}
    for node in ast.walk(function):
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets, value = [node.target], node.value
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            targets, value = [node.target], node.iter
        elif isinstance(node, ast.NamedExpr):
            targets, value = [node.target], node.value
        else:
            continue
        if value is None:
            continue
        for target in targets:
            for part in ast.walk(target):
                if isinstance(part, ast.Name):
                    feeds.setdefault(part.id, set()).update(read(value))
    todo = [name for node in ast.walk(function)
            if isinstance(node, ast.Return) and node.value is not None
            for name in read(node.value)]
    seen = set()
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            todo.extend(feeds.get(name, ()))
    wanted = set(names) | {f"data.{attr}" for attr in attributes}
    return {name if not name.startswith("data.") else f"Data.{name[5:]}"
            for name in seen & wanted}


# The one int Reference a formula of the ten computes with, by model: (the formula, the
# Reference) -> its guard, (the formula holding the refusal, the Data formula whose value
# that refusal reads).  Pension's Data.read_last_mth, the last month the 공시이율 paths are
# held to: decl_path_last returns it, decl_path_array's width; proj_len refuses a frame
# that reads a path where it moves past it, by decl_path_beyond (M20's review, Decided 5;
# the Close's review, finding 2).
INT_COMPUTED = {
    "Pension_KR_SEC": {("Data.decl_path_last", "Data.read_last_mth"):
                       ("proj_len", "decl_path_beyond")},
}


def _guarded(name, guard):
    """Whether ``guard``, ``(formula, data_formula)``, holds in ``name``'s ``Projection``:
    the formula binds a name from a call of ``data.<data_formula>`` and a refusal's
    condition reads it."""
    formula, data_formula = guard
    source = (model_path(name) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    function = _formulas(ast.parse(source)).get(formula)
    if not isinstance(function, ast.FunctionDef):
        return False
    bound = {part.id for node in ast.walk(function) if isinstance(node, ast.Assign)
             and any(isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                     and isinstance(call.func.value, ast.Name)
                     and call.func.value.id == "data" and call.func.attr == data_formula
                     for call in ast.walk(node.value))
             for target in node.targets for part in ast.walk(target)
             if isinstance(part, ast.Name)}
    return any(_refusal(node) and any(isinstance(part, ast.Name) and part.id in bound
                                      for part in ast.walk(node.test))
               for node in ast.walk(function))


@sec_family
def test_every_int_reference_is_a_bound_only_refusals_read(name):
    """Every int Reference of an EC model's ``Projection`` but the codes and ``idx``, and
    every int Reference of its ``Data``, is a bound that refusals alone read, and its
    module's ``INT_REFERENCES`` names them (JPLIB-SEC-PLAN.md §4, *Settled by Term's C
    step*, which KRLIB-SEC-PLAN.md §4 takes whole; M14's review, finding 1, M8's, finding
    3, and the Close's, finding 2).

    A compiled int Reference truncates a float as it is set, 64.5 to 64, so a parameter a
    formula computes with ships as a float, refused when not whole in both engines, and
    only a bound that refusals alone read stays an int.  So this reads every formula of
    ``Projection`` and of ``Data`` from the model's code, each ``def`` and each ``name =
    lambda`` as modelx writes one, and follows each int Reference's value through it,
    statement by statement, ``Projection``'s Reference by its name and ``Data``'s as
    ``data.<name>`` there, by its name in ``Data``'s own formulas:

    * A *refusal* is an ``if`` whose body is only ``raise`` statements and which has no
      ``else``.  Its condition and its messages may read the value; an assignment
      expression (``:=``) in its condition that reads it carries it out, and fails.
    * An assignment whose value reads it makes each name it binds hold it too
      (``horizon = future_horizon_mth``, then ``bad = table.index[months < -horizon]``),
      a subscript's or an attribute's target the name it stores into, its index read with
      the value.  Such a name may feed only what the value may: refusals and further
      assignments.
    * A plain assignment whose value reads no held value frees the names it binds
      (``bad = []``, after ``bad`` held the horizon's points); an augmented one keeps what
      its name held.
    * Anything else fails: the value returned, or a lambda's body; tested by an ``if`` that
      is not a refusal; a loop run on it; any other statement that reads it, a call's
      argument such as ``np.minimum(values, bound)`` among them.
    * ``Projection.proj_len``, which computes the frame, is read backwards instead: no int
      Reference may reach the frame it returns through its assignments (``n``); its other
      reads, its table checks', pass.

    Both branches of an ``if`` are followed, what either leaves held staying held, and a
    loop's body until what it holds settles.  Each int Reference of ``Projection`` is read
    somewhere.  The one Reference a formula computes with is named with its guard in
    :data:`INT_COMPUTED`, ``Pension_KR_SEC``'s ``Data.read_last_mth``, which
    ``decl_path_last`` returns to size ``decl_path_array``: its guard, ``proj_len``'s
    refusal of a frame that reads a path past it (``decl_path_beyond``), is read here too,
    and nothing else of the formula may read the Reference.  And the module's
    ``INT_REFERENCES``, the values its compiled refusal test sets aside as the compiled
    model cannot hold them, is those int References and every int Reference of ``Data``'s,
    the horizon an int among them.  So ``LTC_KR_SEC``'s ``sub65_age`` shipped as the int
    65, which six of its cells compute with, fails here, where only a build would show the
    cut.  A model at stage ``"E"``, which nothing compiles, is not held.
    """
    stage = meta(name).get("stage")
    if stage != "EC":
        pytest.skip(f"{name} is at stage {stage!r}, which nothing compiles")
    ints = {ref for ref, value in _space_references(name, "Projection").items()
            if type(value) is int and not ref.isupper() and ref != "idx"}
    data_ints = {ref for ref, value in _space_references(name, "Data").items()
                 if type(value) is int and not ref.isupper()}
    assert "future_horizon_mth" in data_ints, (name, sorted(data_ints))
    exempt = INT_COMPUTED.get(name, {})
    computing, readers, used = [], set(), set()
    for space, names, attributes, label in (
            ("Projection", ints, data_ints, lambda ref: ref),
            ("Data", data_ints, (), lambda ref: f"Data.{ref}")):
        source = (model_path(name) / space / "__init__.py").read_text(encoding="utf-8")
        for formula, node in _formulas(ast.parse(source)).items():
            readers |= {part.id for part in ast.walk(node)
                        if isinstance(part, ast.Name) and part.id in names}
            if space == "Projection" and formula == "proj_len":
                computing += [f"{space}.proj_len: {ref} reaches the frame it returns"
                              for ref in sorted(_frame_reads(node, names, attributes))]
                continue
            flow = _IntFlow(names, attributes, label)
            if isinstance(node, ast.Lambda):
                flow.statement(ast.Return(value=node.body, lineno=node.lineno), {})
            else:
                flow.block(node.body, {})
            for what, line, refs in sorted(flow.faults, key=lambda f: (f[1], f[0])):
                key = (f"{space}.{formula}", *refs)
                if what == "returned" and len(refs) == 1 and key in exempt:
                    used.add(key)
                    continue
                computing.append(f"{space}.{formula} line {line}: "
                                 f"{', '.join(sorted(refs))} {what}")
    assert ints <= readers, (
        f"{name}: int References no formula reads: {sorted(ints - readers)}")
    assert not computing, (
        f"{name}: an int Reference a formula computes with ships as a float: "
        + "; ".join(computing))
    assert used == set(exempt), (name, "an exemption names no read:", set(exempt) - used)
    for key, guard in exempt.items():
        assert _guarded(name, guard), (name, key, "its guard is gone:", guard)
    held = _module_strings(_sec_module(name), "INT_REFERENCES")
    assert len(held) == len(set(held)), (name, held)
    assert set(held) == ints | {f"Data.{ref}" for ref in data_ints}, (
        name, sorted(held), sorted(ints), sorted(data_ints))


SUBPROCESS_CALLS = ("run", "Popen", "call", "check_call", "check_output")


@sec_family
def test_every_child_the_module_reads_writes_utf_8(name):
    """Every child process an SEC model's module runs writes UTF-8 to the pipe it is read
    from, and the module reads it as UTF-8 (KRLIB-SEC-PLAN.md §4, *Decided at the first CI
    run*; the Close's review, finding 1).

    A pipe on Windows takes the ANSI code page otherwise, at either end: the child writes a
    refusal's Korean as backslash escapes no message comparison finds (Child's and LTC's
    runner refusals failed so on ``windows-latest``), and a parent that reads text decodes
    the child's UTF-8 in ``locale.getencoding()``, cp1252 there, garbling it or raising
    ``UnicodeDecodeError``.  So the model's module, ``test_<product>_kr_sec.py``, read from
    its code:

    * names ``subprocess`` by that name alone, ``import subprocess``, never with ``as`` or
      ``from subprocess import``;
    * uses of it only ``run``, ``Popen``, ``call``, ``check_call`` and ``check_output``,
      each where a call calls it, and an exception class an ``except`` clause names
      (``subprocess.TimeoutExpired``): any other use fails, an alias such as ``_run =
      subprocess.run``, a function outside the five such as ``getoutput`` or
      ``getstatusoutput``, a constant such as ``subprocess.PIPE``, or the module itself
      passed on, so that no child escapes the read;
    * passes, in every such call, ``env={**os.environ, "PYTHONIOENCODING": "utf-8"}``,
      those two entries exactly, and no ``**`` keywords, as the harness's ``run_compiled``
      does;
    * passes ``encoding="utf-8"`` in every such call that reads text, one that passes
      ``text`` or ``universal_newlines`` as anything but ``False``, or ``encoding`` or
      ``errors``, as ``run_compiled`` does beside ``errors="replace"``; a call that reads
      bytes decodes them itself;
    * and runs one child at least.

    A right env or encoding written another way, built by a helper or with ``PYTHONUTF8``
    beside it, fails too: the rule asks for the one form.
    """
    tree = _sec_module(name)
    hidden = [ast.unparse(node) for node in ast.walk(tree)
              if (isinstance(node, ast.ImportFrom) and node.module == "subprocess")
              or (isinstance(node, ast.Import)
                  and any(a.name == "subprocess" and a.asname for a in node.names))]
    assert not hidden, (name, hidden)
    uses = [node for node in ast.walk(tree) if isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name) and node.value.id == "subprocess"]
    called = {id(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
    caught = {id(part) for handler in ast.walk(tree)
              if isinstance(handler, ast.ExceptHandler) and handler.type is not None
              for part in ast.walk(handler.type)}
    escaped = [f"line {node.lineno}: subprocess.{node.attr}" for node in uses
               if not (node.attr in SUBPROCESS_CALLS and id(node) in called)
               and id(node) not in caught]
    named = {id(node.value) for node in uses}
    escaped += [f"line {node.lineno}: subprocess" for node in ast.walk(tree)
                if isinstance(node, ast.Name) and node.id == "subprocess"
                and id(node) not in named]
    assert not escaped, (name, escaped)
    calls, plain = 0, []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and node.func in uses
                and node.func.attr in SUBPROCESS_CALLS):
            continue
        calls += 1
        keywords = {k.arg: k.value for k in node.keywords}
        if None in keywords:
            plain.append(f"line {node.lineno}: ** keywords")
        env = keywords.get("env")
        pairs = ([(ast.unparse(k) if k is not None else None, ast.unparse(v))
                  for k, v in zip(env.keys, env.values)]
                 if isinstance(env, ast.Dict) else [])
        if pairs != [(None, "os.environ"), ("'PYTHONIOENCODING'", "'utf-8'")]:
            plain.append(f"line {node.lineno}: env "
                         f"{pairs or (ast.unparse(env) if env is not None else None)}")
        text = (any(key in keywords and not (isinstance(keywords[key], ast.Constant)
                                             and keywords[key].value is False)
                    for key in ("text", "universal_newlines"))
                or "encoding" in keywords or "errors" in keywords)
        encoding = keywords.get("encoding")
        if text and not (isinstance(encoding, ast.Constant) and encoding.value == "utf-8"):
            read = ast.unparse(encoding) if encoding is not None else "the locale's"
            plain.append(f"line {node.lineno}: text read in {read} encoding")
    assert calls and not plain, (name, calls, plain)
