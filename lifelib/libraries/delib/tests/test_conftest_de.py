"""Tests of delib's ``conftest.py`` hooks, run on probes in a pytest of their own.

``conftest.py`` holds delib's two hooks, which are uslib's, read for delib
(DELIB-SEC-PLAN.md G7, §3 item 5).  ``pytest_collection_modifyitems``, under
``DELIB_CYTHON_SHARD``, deselects delib's compile tests outside the shard, refuses a name
that is no shard, and under ``DELIB_REQUIRE_CYTHON=1`` refuses a shard that keeps none of
them.  ``pytest_runtest_makereport`` reports a ``cython`` test that skips as failed under
``DELIB_REQUIRE_CYTHON=1``, and a ``docutils`` test under ``DELIB_REQUIRE_DOCUTILS=1``.  The
``cython_de`` and ``sec_de`` jobs rely on both, since without them a leg that compiled
nothing, or parsed no docstring, is green.  And CI's ``test`` job collects every library in
one process, where every collection hook is handed every library's items: so the hook
must count delib's compile tests alone, by the directory they lie in, and both hooks must
read delib's variables, not another library's.  No suite run shows a hook failing at that,
so each fault uklib's M0 review found in uklib's, C1, the directory filter of ``_ours``
removed, and C2, ``REQUIRED`` pointed at another library's variables, would pass every
other test there is.  These are jplib's tests of its hooks, ``test_conftest_jp.py``, in
delib's spellings.

So the hooks run here on probes.  ``conftest.py`` is copied into ``de/``, a folder of
``tmp_path``, beside a probe module: a compile test and a docstring test that skip, and a
plain test.  A second folder, ``elsewhere/``, outside the copy's, stands for another
library: a compile test that passes and one that skips.  Each run is ``python -m pytest``
over both folders in a subprocess, with delib's ``tests/`` on ``PYTHONPATH`` for
``de_registry`` and ``de_sec_support``, and of the five libraries' variables those of the
run alone:

* the ``toolchain`` shard under ``DELIB_REQUIRE_CYTHON=1``, ``-m cython`` and ``-k``
  deselecting the delib probe, is a usage error, though the other library's compile tests
  are kept: counted as delib's, as without the filter, they would pass the run (C1);
* a shard that is no shard is a usage error that lists the shards;
* under ``DELIB_REQUIRE_CYTHON=1`` and ``DELIB_REQUIRE_DOCUTILS=1``, with the ``toolchain``
  shard keeping the compile probe, the two probes that skip are failed, saying why, and
  the plain one passes; the other library's skip is still a skip, since pytest hands the
  report hook the tests below its ``conftest.py`` alone;
* under uslib's two variables alone, under uklib's alone and under delib's alone, every
  probe that skips is skipped (C2).

Six runs, about a second each.
"""
import os
import re
import shutil
import subprocess
import sys

import pytest

from de_registry import LIB
from de_sec_support import cython_shards

CONFTEST = LIB / "tests" / "conftest.py"

PROBE_DE = '''\
import pytest


@pytest.mark.cython
def test_compile_probe():
    pytest.skip("the probe finds no compiler")


@pytest.mark.docutils
def test_docstring_probe():
    pytest.skip("the probe finds no docutils")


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
    pytest.skip("another library's compile test, which delib's variables do not govern")
'''


@pytest.fixture(scope="module")
def probes(tmp_path_factory):
    """The runs' folder: delib's ``conftest.py`` copied into ``de/`` beside its probe, and
    ``elsewhere/``, another library's, under a ``pytest.ini`` that makes it the root."""
    root = tmp_path_factory.mktemp("conftest_probes")
    (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    for folder, probe, text in (("de", "test_probe_de.py", PROBE_DE),
                                ("elsewhere", "test_probe_elsewhere.py", PROBE_ELSEWHERE)):
        (root / folder).mkdir()
        (root / folder / probe).write_text(text, encoding="utf-8")
    shutil.copyfile(CONFTEST, root / "de" / "conftest.py")
    return root


def _run(root, variables, *args):
    """``python -m pytest -v`` over both folders, in a subprocess, under ``variables`` and
    no other of the five libraries', nor options from ``PYTEST_ADDOPTS``: ``(exit code,
    output)``."""
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("DELIB_", "JPLIB_", "KRLIB_", "UKLIB_", "USLIB_"))
           and key != "PYTEST_ADDOPTS"}
    env.update(variables, PYTHONIOENCODING="utf-8")
    env["PYTHONPATH"] = os.pathsep.join(
        [str(LIB / "tests")] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-v", "de", "elsewhere",
         *args], cwd=root, env=env, capture_output=True, encoding="utf-8", errors="replace",
        timeout=300)
    return done.returncode, done.stdout + done.stderr


def _outcomes(output):
    """Each probe's outcome in a run's ``-v`` output, by its name."""
    return {found.group(1): found.group(2) for found in re.finditer(
        r"::(test_\w+) (PASSED|FAILED|SKIPPED|ERROR)", output)}


def test_a_shard_counts_delib_s_compile_tests_alone(probes):
    """The ``toolchain`` shard, under ``DELIB_REQUIRE_CYTHON=1``, with ``-k`` deselecting
    delib's compile probe, keeps no compile test of delib's, and is a usage error: the
    other library's compile tests, which the run keeps, are not delib's.  With ``_ours``
    counting every library's, it would pass on theirs, exit 0."""
    code, output = _run(probes, {"DELIB_REQUIRE_CYTHON": "1",
                                 "DELIB_CYTHON_SHARD": "toolchain"},
                        "-m", "cython", "-k", "not probe_de")
    assert code == pytest.ExitCode.USAGE_ERROR, output
    assert ("DELIB_REQUIRE_CYTHON=1, and DELIB_CYTHON_SHARD='toolchain' selects no compile "
            "test") in output, output


def test_a_shard_that_is_no_shard_is_a_usage_error_that_lists_the_shards(probes):
    code, output = _run(probes, {"DELIB_CYTHON_SHARD": "nonesuch"})
    assert code == pytest.ExitCode.USAGE_ERROR, output
    assert (f"DELIB_CYTHON_SHARD='nonesuch' is no shard; the shards are "
            f"{', '.join(cython_shards())}") in output, output


def test_delib_s_variables_fail_a_skip_of_delib_s_tests_alone(probes):
    """Under ``DELIB_REQUIRE_CYTHON=1`` and ``DELIB_REQUIRE_DOCUTILS=1``, each delib probe
    that skips is failed, saying which variable forbids it and why it skipped; the other
    library's compile test that skips is skipped.  The ``toolchain`` shard keeps delib's
    compile probe, so the collection hook lets the run go on."""
    code, output = _run(probes, {"DELIB_REQUIRE_CYTHON": "1", "DELIB_REQUIRE_DOCUTILS": "1",
                                 "DELIB_CYTHON_SHARD": "toolchain"})
    assert code == pytest.ExitCode.TESTS_FAILED, output
    assert _outcomes(output) == {
        "test_compile_probe": "FAILED", "test_docstring_probe": "FAILED",
        "test_plain_probe": "PASSED", "test_compile_probe_elsewhere": "PASSED",
        "test_compile_probe_elsewhere_skips": "SKIPPED"}, output
    for variable, reason in (("DELIB_REQUIRE_CYTHON", "the probe finds no compiler"),
                             ("DELIB_REQUIRE_DOCUTILS", "the probe finds no docutils")):
        assert re.search(rf"{variable}=1 forbids a skip, and it skipped: .*{reason}",
                         output), output


@pytest.mark.parametrize("prefix", ["USLIB", "UKLIB", "JPLIB"])
def test_another_library_s_variables_fail_no_skip_of_delib_s(probes, prefix):
    """Under ``USLIB_REQUIRE_CYTHON=1`` and ``USLIB_REQUIRE_DOCUTILS=1`` alone, uslib's
    variables, and under uklib's two alone or jplib's, every probe that skips is skipped:
    delib's hook reads delib's."""
    code, output = _run(probes, {f"{prefix}_REQUIRE_CYTHON": "1",
                                 f"{prefix}_REQUIRE_DOCUTILS": "1"})
    assert code == pytest.ExitCode.OK, output
    assert _outcomes(output) == {
        "test_compile_probe": "SKIPPED", "test_docstring_probe": "SKIPPED",
        "test_plain_probe": "PASSED", "test_compile_probe_elsewhere": "PASSED",
        "test_compile_probe_elsewhere_skips": "SKIPPED"}, output
