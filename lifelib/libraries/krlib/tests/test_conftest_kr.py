"""Tests of krlib's ``conftest.py`` hooks, run on probes in a pytest of their own.

``conftest.py`` holds jplib's two hooks, which are uklib's and uslib's, read for krlib
(KRLIB-SEC-PLAN.md KR7, §3 item 5).  ``pytest_collection_modifyitems``, under
``KRLIB_CYTHON_SHARD``, deselects krlib's compile tests outside the shard, refuses a name
that is no shard, and under ``KRLIB_REQUIRE_CYTHON=1`` refuses a shard that keeps none of
them.  ``pytest_runtest_makereport`` reports a ``cython`` test that skips as failed under
``KRLIB_REQUIRE_CYTHON=1``, and a ``docutils`` test under ``KRLIB_REQUIRE_DOCUTILS=1``.  The
``cython_kr`` and ``sec_kr`` jobs rely on both, since without them a leg that compiled
nothing, or parsed no docstring, is green.  And CI's ``test`` job collects every library in
one process, where every collection hook is handed every library's items: so the hook
must count krlib's compile tests alone, by the directory they lie in, and both hooks must
read krlib's variables, not uslib's, uklib's or jplib's.  No suite run shows a hook failing
at that, so each fault uklib's M0 review found in uklib's, C1, the directory filter of
``_ours`` removed, and C2, ``REQUIRED`` pointed at another library's variables, would pass
every other test there is.  These are jplib's tests of its hooks, ``test_conftest_jp.py``,
which are uklib's in jplib's spellings, in krlib's.

So the hooks run here on probes.  ``conftest.py`` is copied into ``kr/``, a folder of
``tmp_path``, beside a probe module: a compile test and a docstring test that skip in their
bodies; two compile tests that skip before theirs, one over an empty parameter set, as a
test parametrized over the SEC models at stage ``"EC"`` is while the registry holds none,
and one whose fixture skips; and a plain test.  A second folder, ``elsewhere/``, outside
the copy's, stands for another library: a compile test that passes and one that skips.
Each run is ``python -m pytest`` over both folders in a subprocess, with krlib's ``tests/``
on ``PYTHONPATH`` for ``kr_registry`` and ``kr_sec_support``, and of krlib's, jplib's,
uklib's and uslib's variables those of the run alone:

* the ``toolchain`` shard under ``KRLIB_REQUIRE_CYTHON=1``, ``-m cython`` and ``-k``
  deselecting the krlib probes, is a usage error, though the other library's compile tests
  are kept: counted as krlib's, as without the filter, they would pass the run (C1);
* the same shard without the variable goes on, exit 0, the refusal being the variable's
  alone: krlib's M0 review found a refusal whatever the variable says passing every test
  (its H4);
* a shard that is no shard is a usage error that lists the shards;
* under ``KRLIB_REQUIRE_CYTHON=1`` and ``KRLIB_REQUIRE_DOCUTILS=1``, with the ``toolchain``
  shard keeping the compile probes, the four probes that skip are failed, saying why, the
  two that skip before their bodies as errors, as pytest reports a failed setup, and the
  plain one passes: the report hook fails a skip whatever skipped it, and the review found
  it narrowed to the call phase passing every test (its H2).  The other library's skip is
  still a skip, since pytest hands the report hook the tests below its ``conftest.py``
  alone;
* under uslib's two variables alone, under uklib's alone and under jplib's alone, every
  probe that skips is skipped (C2).

Seven runs, about a second each.
"""
import os
import re
import shutil
import subprocess
import sys

import pytest

from kr_registry import LIB
from kr_sec_support import cython_shards

CONFTEST = LIB / "tests" / "conftest.py"

PROBE_KR = '''\
import pytest


@pytest.mark.cython
def test_compile_probe():
    pytest.skip("the probe finds no compiler")


@pytest.mark.docutils
def test_docstring_probe():
    pytest.skip("the probe finds no docutils")


@pytest.fixture
def no_compiler():
    pytest.skip("the probe's fixture finds no compiler")


@pytest.mark.cython
@pytest.mark.parametrize("model", [])
def test_compile_probe_of_no_model(model):
    pass


@pytest.mark.cython
def test_compile_probe_whose_fixture_skips(no_compiler):
    pass


def test_plain_probe():
    pass
'''

PROBE_ELSEWHERE = '''\
import pytest


@pytest.mark.cython
def test_compile_probe_elsewhere():
    pass


@pytest.mark.cython
def test_compile_probe_elsewhere_skips():
    pytest.skip("another library's compile test, which krlib's variables do not govern")
'''


@pytest.fixture(scope="module")
def probes(tmp_path_factory):
    """The runs' folder: krlib's ``conftest.py`` copied into ``kr/`` beside its probe, and
    ``elsewhere/``, another library's, under a ``pytest.ini`` that makes it the root."""
    root = tmp_path_factory.mktemp("conftest_probes")
    (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    for folder, probe, text in (("kr", "test_probe_kr.py", PROBE_KR),
                                ("elsewhere", "test_probe_elsewhere.py", PROBE_ELSEWHERE)):
        (root / folder).mkdir()
        (root / folder / probe).write_text(text, encoding="utf-8")
    shutil.copyfile(CONFTEST, root / "kr" / "conftest.py")
    return root


def _run(root, variables, *args):
    """``python -m pytest -v`` over both folders, in a subprocess, under ``variables`` and
    no other of krlib's, jplib's, uklib's and uslib's, nor options from ``PYTEST_ADDOPTS``:
    ``(exit code, output)``."""
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("KRLIB_", "JPLIB_", "UKLIB_", "USLIB_"))
           and key != "PYTEST_ADDOPTS"}
    env.update(variables)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(LIB / "tests")] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-v", "kr", "elsewhere",
         *args], cwd=root, env=env, capture_output=True, text=True, timeout=300)
    return done.returncode, done.stdout + done.stderr


def _outcomes(output):
    """Each probe's outcome in a run's ``-v`` output, by its name, without the id of a
    parametrized probe's case."""
    return {found.group(1): found.group(2) for found in re.finditer(
        r"::(test_\w+)(?:\[[^\]]*\])? (PASSED|FAILED|SKIPPED|ERROR)", output)}


def test_a_shard_counts_krlib_s_compile_tests_alone(probes):
    """The ``toolchain`` shard, under ``KRLIB_REQUIRE_CYTHON=1``, with ``-k`` deselecting
    krlib's compile probes, keeps no compile test of krlib's, and is a usage error: the
    other library's compile tests, which the run keeps, are not krlib's.  With ``_ours``
    counting every library's, it would pass on theirs, exit 0."""
    code, output = _run(probes, {"KRLIB_REQUIRE_CYTHON": "1",
                                 "KRLIB_CYTHON_SHARD": "toolchain"},
                        "-m", "cython", "-k", "not probe_kr")
    assert code == pytest.ExitCode.USAGE_ERROR, output
    assert ("KRLIB_REQUIRE_CYTHON=1, and KRLIB_CYTHON_SHARD='toolchain' selects no compile "
            "test") in output, output


def test_a_shard_that_keeps_none_is_refused_under_the_variable_alone(probes):
    """The same shard without ``KRLIB_REQUIRE_CYTHON``, ``-k`` deselecting krlib's compile
    probes, keeps no compile test of krlib's and goes on, exit 0, running the other
    library's: the refusal is the variable's, as the hook's docstring has it, and a shard
    run by hand that selects nothing of krlib's is no error.  Refused whatever the variable
    says, it would be a usage error here."""
    code, output = _run(probes, {"KRLIB_CYTHON_SHARD": "toolchain"},
                        "-m", "cython", "-k", "not probe_kr")
    assert code == pytest.ExitCode.OK, output
    assert _outcomes(output) == {"test_compile_probe_elsewhere": "PASSED",
                                 "test_compile_probe_elsewhere_skips": "SKIPPED"}, output


def test_a_shard_that_is_no_shard_is_a_usage_error_that_lists_the_shards(probes):
    code, output = _run(probes, {"KRLIB_CYTHON_SHARD": "nonesuch"})
    assert code == pytest.ExitCode.USAGE_ERROR, output
    assert (f"KRLIB_CYTHON_SHARD='nonesuch' is no shard; the shards are "
            f"{', '.join(cython_shards())}") in output, output


def test_krlib_s_variables_fail_a_skip_of_krlib_s_tests_alone(probes):
    """Under ``KRLIB_REQUIRE_CYTHON=1`` and ``KRLIB_REQUIRE_DOCUTILS=1``, each krlib probe
    that skips is failed, saying which variable forbids it and why it skipped: in its body,
    a failure, and before it, over an empty parameter set or in its fixture, an error, as
    pytest reports a failed setup.  The other library's compile test that skips is
    skipped.  The ``toolchain`` shard keeps krlib's compile probes, so the collection hook
    lets the run go on."""
    code, output = _run(probes, {"KRLIB_REQUIRE_CYTHON": "1", "KRLIB_REQUIRE_DOCUTILS": "1",
                                 "KRLIB_CYTHON_SHARD": "toolchain"})
    assert code == pytest.ExitCode.TESTS_FAILED, output
    assert _outcomes(output) == {
        "test_compile_probe": "FAILED", "test_docstring_probe": "FAILED",
        "test_compile_probe_of_no_model": "ERROR",
        "test_compile_probe_whose_fixture_skips": "ERROR",
        "test_plain_probe": "PASSED", "test_compile_probe_elsewhere": "PASSED",
        "test_compile_probe_elsewhere_skips": "SKIPPED"}, output
    for variable, reason in (("KRLIB_REQUIRE_CYTHON", "the probe finds no compiler"),
                             ("KRLIB_REQUIRE_DOCUTILS", "the probe finds no docutils"),
                             ("KRLIB_REQUIRE_CYTHON", "got empty parameter set"),
                             ("KRLIB_REQUIRE_CYTHON", "the probe's fixture finds no "
                                                      "compiler")):
        assert re.search(rf"{variable}=1 forbids a skip, and it skipped: .*{reason}",
                         output), (reason, output)


@pytest.mark.parametrize("prefix", ["USLIB", "UKLIB", "JPLIB"])
def test_another_library_s_variables_fail_no_skip_of_krlib_s(probes, prefix):
    """Under ``USLIB_REQUIRE_CYTHON=1`` and ``USLIB_REQUIRE_DOCUTILS=1`` alone, uslib's
    variables, under uklib's two alone and under jplib's two alone, every probe that skips
    is skipped: krlib's hook reads krlib's."""
    code, output = _run(probes, {f"{prefix}_REQUIRE_CYTHON": "1",
                                 f"{prefix}_REQUIRE_DOCUTILS": "1"})
    assert code == pytest.ExitCode.OK, output
    assert _outcomes(output) == {
        "test_compile_probe": "SKIPPED", "test_docstring_probe": "SKIPPED",
        "test_compile_probe_of_no_model": "SKIPPED",
        "test_compile_probe_whose_fixture_skips": "SKIPPED",
        "test_plain_probe": "PASSED", "test_compile_probe_elsewhere": "PASSED",
        "test_compile_probe_elsewhere_skips": "SKIPPED"}, output
