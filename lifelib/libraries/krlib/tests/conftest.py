"""Shared fixtures for the reference-model tests, and the suite's three pytest markers.

The registry these fixtures read — :data:`MODELS`, :data:`LIB` and :func:`model_path` —
lives in :mod:`kr_registry` rather than here, and the test modules import it from there.
``conftest.py`` is a name pytest fixes, so with six in-library suites in one run the
files collide in ``sys.modules`` and each suite can end up locating another library's
models. See :mod:`kr_registry` for the full account.

Each product has two fixtures: the model, read once per module and closed after it, and
an **anchor** — the ItemSpace holding the model point that reproduces that product's
worked example. The anchor is ``Projection[1]`` everywhere, and by library convention
model point 1 is the row the technical notes project, so a reader can find it in
``model_point_table.csv`` without being told which.

A test module needing a second model point takes it from the model fixture inside its own
module (``term_life.Projection[4]``) rather than adding a fixture here, so that the
fixture list stays one line of thought per model.

The markers, the ``sec_build`` fixture and the two hooks below are jplib's
(``jplib/tests/conftest.py``), which are uklib's, and through them uslib's, read here for
krlib: its ``KRLIB_*`` variables, its harness :mod:`kr_sec_support`, and its CI jobs
``cython_kr`` and ``sec_kr`` (KRLIB-SEC-PLAN.md KR3, KR7, §3 item 5).

The ``cython`` marker is registered here rather than in a root ``pytest.ini`` because the
suite ships inside the library, and a copy made by ``lifelib.create()`` carries this file
but no configuration from above it.  The marker is what ``pytest -m cython`` selects the
compile tests by (USLIB-SEC-PLAN.md D13), and registering it keeps them free of pytest's
unknown-mark warning.  The tests themselves skip when modelx-cython or a C compiler is
absent, so a bare ``pytest`` stays green on a machine that has neither.  The ``cython_kr``
CI job, which installs both, sets ``KRLIB_REQUIRE_CYTHON=1``, and there such a skip fails.
That job runs one shard of the compile tests to a leg, named by ``KRLIB_CYTHON_SHARD``:
``toolchain``, or the product directory of an SEC model at stage ``"EC"``, whose shard
holds its product module's compile tests and its cases of
``test_compiled_conventions_kr.py``, so that the model compiles once a leg (D13).
:func:`pytest_collection_modifyitems` deselects the compile tests outside the shard, by
``kr_sec_support.cython_shard``, and fails a shard that selects none under
``KRLIB_REQUIRE_CYTHON=1``.  Unset, it deselects nothing.  ``toolchain``'s test is
``test_cython_toolchain_kr.py``, which compiles ``Term_KR_S`` from M0; from M2, which
compiles ``Term_KR_SEC``, its ``term_life`` shard is the first product's beside it, and
each krlib SEC model at stage ``"EC"`` adds its own.

The ``sec_full`` marker is registered here for the same reason.  It marks the cases of an
SEC model's full splice grid beyond the core that runs by default, which skip, with the
reason shown, unless ``KRLIB_SEC_FULL=1`` is set (KRLIB-SEC-PLAN.md KR6), and
``pytest -m sec_full`` selects them.  CI's ``sec_kr`` job, from M1's first module on, sets
it on its Linux legs, one module to a leg, so they run in every CI run, and the
``cython_kr`` job on its Linux leg, where the compiled grids run at full size.

The ``docutils`` marker is registered here for the same reason.  It marks the tests that
read a model's docstrings through docutils as the docs build does, which skip where
docutils is absent: it is not a requirement of the models, and lifelib's CI does not
install it.  The CI legs that run the full grids install it and set
``KRLIB_REQUIRE_DOCUTILS=1``, under which such a skip fails, as ``KRLIB_REQUIRE_CYTHON=1``
fails a compile test's (USLIB-SEC-PLAN.md §5.4).

**Every library in one process.**  uslib's, uklib's and jplib's ``conftest.py`` register
the same three markers and define the same two hooks, and CI's ``test`` job collects every
suite in one run, frlib's and delib's among them, as lifelib's own CI will.  Each library's
variables govern its own tests alone.  pytest hands :func:`pytest_runtest_makereport` to
the ``conftest.py`` files above a test's own file, so this one never sees another library's
tests, nor theirs these.  But every :func:`pytest_collection_modifyitems` is handed every
item collected, so this one deselects only the compile tests of this directory, and asks
only of those whether the shard kept any: a shard of krlib's that selects none is an error
even where another library's compile tests are collected beside it.
"""
import os
import pathlib

import modelx as mx
import pytest

from kr_registry import LIB, ANNUAL, MONTHLY, BOHEOM, MAN, MODELS, model_path  # noqa: F401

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
        "KRLIB_SEC_FULL=1")
    config.addinivalue_line(
        "markers",
        "docutils: parses docstrings with docutils; skips where docutils is absent")


# ---------------------------------------------------------------------------
# 보장성 — protection


@pytest.fixture(scope="module")
def whole_life():
    """The WholeLife_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("WholeLife_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_whole_life_anchor(whole_life):
    """Model point 1 — the 종신보험 (whole life) worked-example anchor cell."""
    return whole_life.Projection[1]


@pytest.fixture(scope="module")
def term_life():
    """The Term_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Term_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_term_anchor(term_life):
    """Model point 1 — the 정기보험 (term life) worked-example anchor cell."""
    return term_life.Projection[1]


@pytest.fixture(scope="module")
def ci_insurance():
    """The CI_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("CI_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_ci_anchor(ci_insurance):
    """Model point 1 — the CI보험 (critical illness) worked-example anchor cell."""
    return ci_insurance.Projection[1]


# ---------------------------------------------------------------------------
# 제3보험 — third insurance (보험업법 제4조제1항제3호)


@pytest.fixture(scope="module")
def indemnity_medical():
    """The Medical_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Medical_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_medical_anchor(indemnity_medical):
    """Model point 1 — the 실손의료보험 (indemnity medical) worked-example anchor cell."""
    return indemnity_medical.Projection[1]


@pytest.fixture(scope="module")
def cancer():
    """The Cancer_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Cancer_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_cancer_anchor(cancer):
    """Model point 1 — the 암보험 (cancer) worked-example anchor cell."""
    return cancer.Projection[1]


@pytest.fixture(scope="module")
def long_term_care():
    """The LTC_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("LTC_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_ltc_anchor(long_term_care):
    """Model point 1 — the 간병보험 (long-term care) worked-example anchor cell."""
    return long_term_care.Projection[1]


@pytest.fixture(scope="module")
def child():
    """The Child_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Child_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_child_anchor(child):
    """Model point 1 — the 어린이보험 (children's insurance) worked-example anchor cell."""
    return child.Projection[1]


# ---------------------------------------------------------------------------
# 저축·연금 — savings and annuity


@pytest.fixture(scope="module")
def pension_savings():
    """The Pension_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Pension_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_pension_anchor(pension_savings):
    """Model point 1 — the 연금저축보험 (tax-qualified pension savings) worked-example anchor cell."""
    return pension_savings.Projection[1]


@pytest.fixture(scope="module")
def variable_annuity():
    """The VA_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("VA_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_va_anchor(variable_annuity):
    """Model point 1 — the 변액연금보험 (variable annuity) worked-example anchor cell."""
    return variable_annuity.Projection[1]


@pytest.fixture(scope="module")
def immediate_annuity():
    """The Immediate_KR_S model, closed after the module finishes."""
    model = mx.read_model(model_path("Immediate_KR_S"))
    yield model
    model.close()


@pytest.fixture(scope="module")
def kr_immediate_anchor(immediate_annuity):
    """Model point 1 — the 즉시연금 (immediate annuity) worked-example anchor cell."""
    return immediate_annuity.Projection[1]


# ---------------------------------------------------------------------------
# The SEC models' compile tests


@pytest.fixture(scope="session")
def sec_build(tmp_path_factory):
    """The SEC models compiled in this session: ``sec_build(name)`` is ``name``'s build.

    Each model is compiled once per session, into a temporary directory, never into the
    tree (USLIB-SEC-PLAN.md D12), and only when a compile test asks for it, so a session
    that selects none compiles nothing.  Without modelx-cython or a compiler the asking
    test skips, or fails under ``KRLIB_REQUIRE_CYTHON=1``
    (``kr_sec_support.require_cython``).  uslib's, uklib's and jplib's ``conftest.py``
    define a fixture of the same name over their own harnesses; pytest gives each suite the
    one above its files.
    """
    from kr_sec_support import SecBuilds
    return SecBuilds(tmp_path_factory)


def _ours(item):
    """Whether ``item`` is one of this directory's compile tests: marked ``cython``, and
    collected from a file here, not from another library's suite."""
    return (item.get_closest_marker("cython") is not None
            and item.path.resolve().parent == HERE)


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    """Under ``KRLIB_CYTHON_SHARD``, deselect this suite's ``cython`` tests outside that
    shard.

    The shards are ``kr_sec_support.cython_shards``, read from the registry, and a test's
    is ``kr_sec_support.cython_shard``; a name that is no shard is a usage error, which
    lists them.  Run last, after ``-m`` has deselected, so that what is left is what the
    session runs: under ``KRLIB_REQUIRE_CYTHON=1``, a shard left with no compile test of
    this suite is an error too, as a run that selects no test is (D13), and not a green leg
    that compiled nothing.  Tests without the marker are left to ``-m``, and other suites'
    tests are not touched, nor counted: uslib's, uklib's and jplib's compile tests,
    collected beside these, are neither deselected here nor taken for a compile test of
    krlib's shard.
    """
    shard = os.environ.get("KRLIB_CYTHON_SHARD", "")
    if not shard:
        return
    from kr_sec_support import cython_shard, cython_shards
    shards = cython_shards()
    if shard not in shards:
        raise pytest.UsageError(f"KRLIB_CYTHON_SHARD={shard!r} is no shard; the shards are "
                                f"{', '.join(shards)}")
    kept, dropped = [], []
    for item in items:
        (dropped if _ours(item) and cython_shard(item, shards) != shard
         else kept).append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = kept
    if (os.environ.get("KRLIB_REQUIRE_CYTHON") == "1"
            and not any(_ours(item) for item in kept)):
        raise pytest.UsageError(f"KRLIB_REQUIRE_CYTHON=1, and KRLIB_CYTHON_SHARD={shard!r} "
                                f"selects no compile test")


# Each marker whose skip a CI job forbids, with the variable that forbids it.
REQUIRED = (("cython", "KRLIB_REQUIRE_CYTHON"), ("docutils", "KRLIB_REQUIRE_DOCUTILS"))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Under ``KRLIB_REQUIRE_CYTHON=1``, report a ``cython`` test that skips as failed, and
    under ``KRLIB_REQUIRE_DOCUTILS=1`` a ``docutils`` test.

    ``kr_sec_support.require_cython`` fails a compile test that finds the toolchain
    missing, but a test can skip before its body runs: one parametrized over the SEC models
    at stage ``"EC"`` skips, "got empty parameter set", when the registry holds none.  In
    the ``cython_kr`` CI job any such skip is a green run that compiled nothing (D13), so
    it is turned into a failure here, whatever skipped it.  A docstring parse test skips
    where docutils is absent, and on the CI leg that installs docutils such a skip is a
    green run that parsed nothing, so it fails there the same way.  pytest calls this hook
    for the tests below this file alone, so uslib's, uklib's and jplib's variables never
    fail a test of krlib's, nor these one of theirs.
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
