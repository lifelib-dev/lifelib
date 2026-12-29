"""Shared fixtures for the reference-model tests, and the suite's three pytest markers.

The registry these fixtures read — :data:`MODELS`, :data:`LIB` and :func:`model_path` —
lives in :mod:`de_registry` rather than here, and the test modules import it from there.
``conftest.py`` is a name pytest fixes, so with five in-library suites in one run the
files collide in ``sys.modules`` and each suite can end up locating another library's
models. See :mod:`de_registry` for the full account.

Each product has two fixtures: the model, read once per module and closed after it, and
an **anchor** — the ItemSpace holding the model point that reproduces that product's
worked example. The anchor is ``Projection[1]`` everywhere, and the docstring says which
model point it is so a reader can find the row in ``model_point_table.csv``.

The markers, the ``sec_build`` fixture and the two hooks below are jplib's
(``jplib/tests/conftest.py``), which are uslib's read for each library in turn, read here
for delib: its ``DELIB_*`` variables, its harness :mod:`de_sec_support`, and its CI jobs
``cython_de`` and ``sec_de`` (DELIB-SEC-PLAN.md G3, G7).

The ``cython`` marker is registered here rather than in a root ``pytest.ini`` because the
suite ships inside the library, and a copy made by ``lifelib.create()`` carries this file
but no configuration from above it.  The marker is what ``pytest -m cython`` selects the
compile tests by (USLIB-SEC-PLAN.md D13), and registering it keeps them free of pytest's
unknown-mark warning.  The tests themselves skip when modelx-cython or a C compiler is
absent, so a bare ``pytest`` stays green on a machine that has neither.  The ``cython_de``
CI job, which installs both, sets ``DELIB_REQUIRE_CYTHON=1``, and there such a skip fails.
That job runs one shard of the compile tests to a leg, named by ``DELIB_CYTHON_SHARD``:
``toolchain``, whose test is ``test_cython_toolchain_de.py``, or the product directory of an
SEC model at stage ``"EC"``, whose shard holds its product module's compile tests and its
cases of ``test_compiled_conventions_de.py``, so that the model compiles once a leg (D13).
:func:`pytest_collection_modifyitems` deselects the compile tests outside the shard, by
``de_sec_support.cython_shard``, and fails a shard that selects none under
``DELIB_REQUIRE_CYTHON=1``.  Unset, it deselects nothing.

The ``sec_full`` marker is registered here for the same reason.  It marks the cases of an
SEC model's full splice grid beyond the core that runs by default, which skip, with the
reason shown, unless ``DELIB_SEC_FULL=1`` is set (DELIB-SEC-PLAN.md G6), and
``pytest -m sec_full`` selects them.  CI's ``sec_de`` job sets it on its Linux legs, one
module to a leg, so they run in every CI run, and the ``cython_de`` job on its Linux leg,
where the compiled grids run at full size.

The ``docutils`` marker is registered here for the same reason.  It marks the tests that
read a model's docstrings through docutils as the docs build does, which skip where
docutils is absent: it is not a requirement of the models, and lifelib's CI does not
install it.  The CI legs that run the full grids install it and set
``DELIB_REQUIRE_DOCUTILS=1``, under which such a skip fails, as ``DELIB_REQUIRE_CYTHON=1``
fails a compile test's (USLIB-SEC-PLAN.md §5.4).

**Four libraries in one process.**  uslib's, uklib's and jplib's ``conftest.py`` register
the same three markers and define the same two hooks, and CI's ``test`` job collects every
suite in one run, as lifelib's own CI will.  Each library's variables govern its own tests
alone.  pytest hands :func:`pytest_runtest_makereport` to the ``conftest.py`` files above a
test's own file, so this one never sees another library's tests, nor theirs these.  But
every :func:`pytest_collection_modifyitems` is handed every item collected, so this one
deselects only the compile tests of this directory, and asks only of those whether the
shard kept any: a shard of delib's that selects none is an error even where another
library's compile tests are collected beside it.
"""
import os
import pathlib

import modelx as mx
import pytest

from de_registry import LIB, ANNUAL, MONTHLY, MODELS, model_path  # noqa: F401

# The tests every SEC model takes are written in a module of their own, whose name pytest
# does not collect: registered here, before any test module imports it, so that a failing
# assert there shows the values it compared.
pytest.register_assert_rewrite("de_sec_cases")

# This suite's directory, whose compile tests alone pytest_collection_modifyitems shards.
HERE = pathlib.Path(__file__).resolve().parent


def pytest_configure(config):
    """Register the ``cython`` marker the compile tests carry, ``sec_full`` and
    ``docutils``."""
    config.addinivalue_line(
        "markers",
        "cython: compiles a model with modelx-cython; skips without modelx-cython or a C "
        "compiler")
    config.addinivalue_line(
        "markers",
        "sec_full: a case of an SEC model's full splice grid; skips unless "
        "DELIB_SEC_FULL=1")
    config.addinivalue_line(
        "markers",
        "docutils: parses docstrings with docutils; skips where docutils is absent")


# ---------------------------------------------------------------------------
# Kapitalbildende Lebensversicherung und private Rentenversicherung (Schicht 3)


@pytest.fixture(scope="module")
def kapitallebensversicherung():
    """The KLV_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("KLV_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_klv_anchor(kapitallebensversicherung):
    """Model point 1 — the Kapitallebensversicherung worked-example anchor cell."""
    return kapitallebensversicherung.Projection[1]


@pytest.fixture(scope="module")
def klassische_rentenversicherung():
    """The RV_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("RV_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_rv_anchor(klassische_rentenversicherung):
    """Model point 1 — the klassische Rentenversicherung worked-example anchor cell."""
    return klassische_rentenversicherung.Projection[1]


@pytest.fixture(scope="module")
def fondsgebundene_rentenversicherung():
    """The FRV_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("FRV_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_frv_anchor(fondsgebundene_rentenversicherung):
    """Model point 1 — the fondsgebundene Rentenversicherung worked-example anchor cell."""
    return fondsgebundene_rentenversicherung.Projection[1]


@pytest.fixture(scope="module")
def indexpolice():
    """The Index_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Index_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_index_anchor(indexpolice):
    """Model point 1 — the Indexpolice worked-example anchor cell."""
    return indexpolice.Projection[1]


# ---------------------------------------------------------------------------
# Geförderte Altersvorsorge (Schicht 1 und Schicht 2)


@pytest.fixture(scope="module")
def basisrente():
    """The Basis_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Basis_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_basis_anchor(basisrente):
    """Model point 1 — the Basisrente worked-example anchor cell."""
    return basisrente.Projection[1]


@pytest.fixture(scope="module")
def riester_rente():
    """The Riester_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Riester_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_riester_anchor(riester_rente):
    """Model point 1 — the Riester-Rente worked-example anchor cell."""
    return riester_rente.Projection[1]


# ---------------------------------------------------------------------------
# Rentenbezug


@pytest.fixture(scope="module")
def sofortrente():
    """The Sofort_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Sofort_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_sofort_anchor(sofortrente):
    """Model point 1 — the Sofortrente worked-example anchor cell."""
    return sofortrente.Projection[1]


# ---------------------------------------------------------------------------
# Biometrie


@pytest.fixture(scope="module")
def risikolebensversicherung():
    """The RLV_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("RLV_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_rlv_anchor(risikolebensversicherung):
    """Model point 1 — the Risikolebensversicherung worked-example anchor cell."""
    return risikolebensversicherung.Projection[1]


@pytest.fixture(scope="module")
def berufsunfaehigkeit():
    """The BU_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("BU_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_bu_anchor(berufsunfaehigkeit):
    """Model point 1 — the Berufsunfähigkeitsversicherung worked-example anchor cell."""
    return berufsunfaehigkeit.Projection[1]


@pytest.fixture(scope="module")
def pflegerentenversicherung():
    """The Pflege_DE_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Pflege_DE_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def de_pflege_anchor(pflegerentenversicherung):
    """Model point 1 — the Pflegerentenversicherung worked-example anchor cell."""
    return pflegerentenversicherung.Projection[1]


# ---------------------------------------------------------------------------
# The SEC models' compile tests


@pytest.fixture(scope="session")
def sec_build(tmp_path_factory):
    """The SEC models compiled in this session: ``sec_build(name)`` is ``name``'s build.

    Each model is compiled once per session, into a temporary directory, never into the
    tree (USLIB-SEC-PLAN.md D12), and only when a compile test asks for it, so a session
    that selects none compiles nothing.  Without modelx-cython or a compiler the asking
    test skips, or fails under ``DELIB_REQUIRE_CYTHON=1``
    (``de_sec_support.require_cython``).  The other libraries' ``conftest.py`` define
    a fixture of the same name over their own harnesses; pytest gives each suite the one
    above its files.
    """
    from de_sec_support import SecBuilds
    return SecBuilds(tmp_path_factory)


def _ours(item):
    """Whether ``item`` is one of this directory's compile tests: marked ``cython``, and
    collected from a file here, not from another library's suite."""
    return (item.get_closest_marker("cython") is not None
            and item.path.resolve().parent == HERE)


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    """Under ``DELIB_CYTHON_SHARD``, deselect this suite's ``cython`` tests outside that
    shard.

    The shards are ``de_sec_support.cython_shards``, read from the registry, and a test's
    is ``de_sec_support.cython_shard``; a name that is no shard is a usage error, which
    lists them.  Run last, after ``-m`` has deselected, so that what is left is what the
    session runs: under ``DELIB_REQUIRE_CYTHON=1``, a shard left with no compile test of
    this suite is an error too, as a run that selects no test is (D13), and not a green leg
    that compiled nothing.  Tests without the marker are left to ``-m``, and other suites'
    tests are not touched, nor counted: another library's compile tests, collected beside
    these, are neither deselected here nor taken for a compile test of delib's shard.
    """
    shard = os.environ.get("DELIB_CYTHON_SHARD", "")
    if not shard:
        return
    from de_sec_support import cython_shard, cython_shards
    shards = cython_shards()
    if shard not in shards:
        raise pytest.UsageError(f"DELIB_CYTHON_SHARD={shard!r} is no shard; the shards are "
                                f"{', '.join(shards)}")
    kept, dropped = [], []
    for item in items:
        (dropped if _ours(item) and cython_shard(item, shards) != shard
         else kept).append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = kept
    if (os.environ.get("DELIB_REQUIRE_CYTHON") == "1"
            and not any(_ours(item) for item in kept)):
        raise pytest.UsageError(f"DELIB_REQUIRE_CYTHON=1, and DELIB_CYTHON_SHARD={shard!r} "
                                f"selects no compile test")


# Each marker whose skip a CI job forbids, with the variable that forbids it.
REQUIRED = (("cython", "DELIB_REQUIRE_CYTHON"), ("docutils", "DELIB_REQUIRE_DOCUTILS"))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Under ``DELIB_REQUIRE_CYTHON=1``, report a ``cython`` test that skips as failed, and
    under ``DELIB_REQUIRE_DOCUTILS=1`` a ``docutils`` test.

    ``de_sec_support.require_cython`` fails a compile test that finds the toolchain
    missing, but a test can skip before its body runs: one parametrized over the SEC models
    at stage ``"EC"`` skips, "got empty parameter set", when the registry holds none.  In
    the ``cython_de`` CI job any such skip is a green run that compiled nothing (D13), so
    it is turned into a failure here, whatever skipped it.  A docstring parse test skips
    where docutils is absent, and on the CI leg that installs docutils such a skip is a
    green run that parsed nothing, so it fails there the same way.  pytest calls this hook
    for the tests below this file alone, so another library's variables never fail a
    test of delib's, nor these one of theirs.
    """
    report = yield
    if report.skipped and not hasattr(report, "wasxfail"):
        for marker, variable in REQUIRED:
            if (item.get_closest_marker(marker) is not None
                    and os.environ.get(variable) == "1"):
                given = report.longrepr
                reason = given[-1] if isinstance(given, tuple) else given
                report.outcome = "failed"
                report.longrepr = f"{variable}=1 forbids a skip, and it skipped: {reason}"
                break
    return report
