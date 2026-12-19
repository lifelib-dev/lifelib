"""Shared fixtures for the reference-model tests, and the suite's three pytest markers.

The registry these fixtures read — :data:`MODELS`, :data:`LIB` and :func:`model_path` —
lives in :mod:`jp_registry` rather than here, and the test modules import it from there.
``conftest.py`` is a name pytest fixes, so with three in-library suites in one run the
files collide in ``sys.modules`` and a suite can end up locating another library's models.
See :mod:`jp_registry` for the full account.

Each model gets two fixtures: the model itself, read once per test module and closed
afterwards, and its **anchor cell** — ``Projection[1]``, which is by library convention the
model point the technical notes' worked example projects. A test module needing a second
model point takes it from the model fixture inside its own module
(``term_life.Projection[4]``) rather than adding a fixture here, so that the fixture list
stays one line of thought per model.

The markers, the ``sec_build`` fixture and the two hooks below are uklib's
(``uklib/tests/conftest.py``), which are uslib's read for uklib, read here for jplib: its
``JPLIB_*`` variables, its harness :mod:`jp_sec_support`, and its CI jobs ``cython_jp``
and ``sec_jp`` (JPLIB-SEC-PLAN.md J3, J7, §3 item 5).

The ``cython`` marker is registered here rather than in a root ``pytest.ini`` because the
suite ships inside the library, and a copy made by ``lifelib.create()`` carries this file
but no configuration from above it.  The marker is what ``pytest -m cython`` selects the
compile tests by (USLIB-SEC-PLAN.md D13), and registering it keeps them free of pytest's
unknown-mark warning.  The tests themselves skip when modelx-cython or a C compiler is
absent, so a bare ``pytest`` stays green on a machine that has neither.  The ``cython_jp``
CI job, which installs both, sets ``JPLIB_REQUIRE_CYTHON=1``, and there such a skip fails.
That job runs one shard of the compile tests to a leg, named by ``JPLIB_CYTHON_SHARD``:
``toolchain``, or the product directory of an SEC model at stage ``"EC"``, whose shard
holds its product module's compile tests and its cases of
``test_compiled_conventions_jp.py``, so that the model compiles once a leg (D13).
:func:`pytest_collection_modifyitems` deselects the compile tests outside the shard, by
``jp_sec_support.cython_shard``, and fails a shard that selects none under
``JPLIB_REQUIRE_CYTHON=1``.  Unset, it deselects nothing.  ``toolchain``'s test is
``test_cython_toolchain_jp.py``, and from M2, which compiles ``Term_JP_SEC``, its
``term_life`` shard is the first product's beside it, from M16 ``IncomeTerm_JP_SEC``'s
``income_guarantee`` the second, from M10 ``Medical_JP_SEC``'s ``medical`` the third,
from M4 ``WholeLife_JP_SEC``'s ``whole_life`` the fourth, from M6
``Endowment_JP_SEC``'s ``endowment`` the fifth, from M12 ``Cancer_JP_SEC``'s ``cancer``
the sixth, from M8 ``FXWholeLife_JP_SEC``'s ``fx_whole_life`` the seventh, from M14
``LTC_JP_SEC``'s ``nursing_care`` the eighth, and from M18 ``Annuity_JP_SEC``'s
``individual_annuity`` the ninth.

The ``sec_full`` marker is registered here for the same reason.  It marks the cases of an
SEC model's full splice grid beyond the core that runs by default, which skip, with the
reason shown, unless ``JPLIB_SEC_FULL=1`` is set (JPLIB-SEC-PLAN.md J6), and
``pytest -m sec_full`` selects them.  CI's ``sec_jp`` job, from M1's first module on, sets
it on its Linux legs, one module to a leg, so they run in every CI run, and the
``cython_jp`` job on its Linux leg, where the compiled grids run at full size.

The ``docutils`` marker is registered here for the same reason.  It marks the tests that
read a model's docstrings through docutils as the docs build does, which skip where
docutils is absent: it is not a requirement of the models, and lifelib's CI does not
install it.  The CI legs that run the full grids install it and set
``JPLIB_REQUIRE_DOCUTILS=1``, under which such a skip fails, as ``JPLIB_REQUIRE_CYTHON=1``
fails a compile test's (USLIB-SEC-PLAN.md §5.4).

**Three libraries in one process.**  uslib's and uklib's ``conftest.py`` register the same
three markers and define the same two hooks, and CI's ``test`` job collects every suite in
one run, as lifelib's own CI will.  Each library's variables govern its own tests alone.
pytest hands :func:`pytest_runtest_makereport` to the ``conftest.py`` files above a test's
own file, so this one never sees uslib's or uklib's tests, nor theirs these.  But every
:func:`pytest_collection_modifyitems` is handed every item collected, so this one
deselects only the compile tests of this directory, and asks only of those whether the
shard kept any: a shard of jplib's that selects none is an error even where another
library's compile tests are collected beside it.
"""
import os
import pathlib

import modelx as mx
import pytest

from jp_registry import LIB, ANNUAL, MONTHLY, MODELS, model_path  # noqa: F401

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
        "JPLIB_SEC_FULL=1")
    config.addinivalue_line(
        "markers",
        "docutils: parses docstrings with docutils; skips where docutils is absent")


# ---------------------------------------------------------------------------
# Protection


@pytest.fixture(scope="module")
def term_life():
    """The Term_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Term_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_term_anchor(term_life):
    """Model point 1 — the 定期保険 worked-example anchor cell."""
    return term_life.Projection[1]


@pytest.fixture(scope="module")
def income_guarantee():
    """The IncomeTerm_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("IncomeTerm_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_income_anchor(income_guarantee):
    """Model point 1 — the 収入保障保険 worked-example anchor cell."""
    return income_guarantee.Projection[1]


# ---------------------------------------------------------------------------
# Savings


@pytest.fixture(scope="module")
def whole_life():
    """The WholeLife_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("WholeLife_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_wl_anchor(whole_life):
    """Model point 1 — the 終身保険 worked-example anchor cell."""
    return whole_life.Projection[1]


@pytest.fixture(scope="module")
def endowment():
    """The Endowment_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Endowment_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_endowment_anchor(endowment):
    """Model point 1 — the 養老保険 worked-example anchor cell."""
    return endowment.Projection[1]


@pytest.fixture(scope="module")
def fx_whole_life():
    """The FXWholeLife_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("FXWholeLife_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_fxwl_anchor(fx_whole_life):
    """Model point 1 — the 外貨建終身保険 worked-example anchor cell."""
    return fx_whole_life.Projection[1]


# ---------------------------------------------------------------------------
# Third sector (第三分野)


@pytest.fixture(scope="module")
def medical():
    """The Medical_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Medical_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_medical_anchor(medical):
    """Model point 1 — the 医療保険 worked-example anchor cell."""
    return medical.Projection[1]


@pytest.fixture(scope="module")
def cancer():
    """The Cancer_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Cancer_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_cancer_anchor(cancer):
    """Model point 1 — the がん保険 worked-example anchor cell."""
    return cancer.Projection[1]


@pytest.fixture(scope="module")
def nursing_care():
    """The LTC_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("LTC_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_ltc_anchor(nursing_care):
    """Model point 1 — the 介護保険 worked-example anchor cell."""
    return nursing_care.Projection[1]


# ---------------------------------------------------------------------------
# Annuity


@pytest.fixture(scope="module")
def individual_annuity():
    """The Annuity_JP_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Annuity_JP_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def jp_annuity_anchor(individual_annuity):
    """Model point 1 — the 個人年金保険 worked-example anchor cell."""
    return individual_annuity.Projection[1]


# ---------------------------------------------------------------------------
# The SEC models' compile tests


@pytest.fixture(scope="session")
def sec_build(tmp_path_factory):
    """The SEC models compiled in this session: ``sec_build(name)`` is ``name``'s build.

    Each model is compiled once per session, into a temporary directory, never into the
    tree (USLIB-SEC-PLAN.md D12), and only when a compile test asks for it, so a session
    that selects none compiles nothing.  Without modelx-cython or a compiler the asking
    test skips, or fails under ``JPLIB_REQUIRE_CYTHON=1``
    (``jp_sec_support.require_cython``).  uslib's and uklib's ``conftest.py`` define a
    fixture of the same name over their own harnesses; pytest gives each suite the one above
    its files.
    """
    from jp_sec_support import SecBuilds
    return SecBuilds(tmp_path_factory)


def _ours(item):
    """Whether ``item`` is one of this directory's compile tests: marked ``cython``, and
    collected from a file here, not from another library's suite."""
    return (item.get_closest_marker("cython") is not None
            and item.path.resolve().parent == HERE)


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    """Under ``JPLIB_CYTHON_SHARD``, deselect this suite's ``cython`` tests outside that
    shard.

    The shards are ``jp_sec_support.cython_shards``, read from the registry, and a test's
    is ``jp_sec_support.cython_shard``; a name that is no shard is a usage error, which
    lists them.  Run last, after ``-m`` has deselected, so that what is left is what the
    session runs: under ``JPLIB_REQUIRE_CYTHON=1``, a shard left with no compile test of
    this suite is an error too, as a run that selects no test is (D13), and not a green leg
    that compiled nothing.  Tests without the marker are left to ``-m``, and other suites'
    tests are not touched, nor counted: uslib's and uklib's compile tests, collected beside
    these, are neither deselected here nor taken for a compile test of jplib's shard.
    """
    shard = os.environ.get("JPLIB_CYTHON_SHARD", "")
    if not shard:
        return
    from jp_sec_support import cython_shard, cython_shards
    shards = cython_shards()
    if shard not in shards:
        raise pytest.UsageError(f"JPLIB_CYTHON_SHARD={shard!r} is no shard; the shards are "
                                f"{', '.join(shards)}")
    kept, dropped = [], []
    for item in items:
        (dropped if _ours(item) and cython_shard(item, shards) != shard
         else kept).append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = kept
    if (os.environ.get("JPLIB_REQUIRE_CYTHON") == "1"
            and not any(_ours(item) for item in kept)):
        raise pytest.UsageError(f"JPLIB_REQUIRE_CYTHON=1, and JPLIB_CYTHON_SHARD={shard!r} "
                                f"selects no compile test")


# Each marker whose skip a CI job forbids, with the variable that forbids it.
REQUIRED = (("cython", "JPLIB_REQUIRE_CYTHON"), ("docutils", "JPLIB_REQUIRE_DOCUTILS"))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Under ``JPLIB_REQUIRE_CYTHON=1``, report a ``cython`` test that skips as failed, and
    under ``JPLIB_REQUIRE_DOCUTILS=1`` a ``docutils`` test.

    ``jp_sec_support.require_cython`` fails a compile test that finds the toolchain
    missing, but a test can skip before its body runs: one parametrized over the SEC models
    at stage ``"EC"`` skips, "got empty parameter set", when the registry holds none.  In
    the ``cython_jp`` CI job any such skip is a green run that compiled nothing (D13), so
    it is turned into a failure here, whatever skipped it.  A docstring parse test skips
    where docutils is absent, and on the CI leg that installs docutils such a skip is a
    green run that parsed nothing, so it fails there the same way.  pytest calls this hook
    for the tests below this file alone, so uslib's and uklib's variables never fail a test
    of jplib's, nor these one of theirs.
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
