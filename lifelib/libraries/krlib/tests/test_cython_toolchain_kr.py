"""The compile toolchain end to end: export, trace, translate, compile, run, compare.

KRLIB-SEC-PLAN.md compiles each SEC model at its C step and runs the compile tests in a
``cython_kr`` CI job of their own, on Linux and Windows (KR7, after USLIB-SEC-PLAN.md D13).
This module gives that job a test before any krlib model is written for the compiler
(§3 item 4), so that its ``toolchain`` shard proves something real from the start: that
the library's ``build_sec_cy.py``, modelx-cython and the platform's C compiler together
turn a krlib model into a compiled package, and that the package computes what modelx
computes.  It is jplib's ``test_cython_toolchain_jp.py``, which is uklib's
``test_cython_toolchain_uk.py`` and uslib's ``test_cython_toolchain.py`` read for jplib,
read for this library; each SEC model's own compile tests will stand beside it, from
``Term_KR_SEC``'s at M2.

**What it compiles.**  ``Term_KR_S``, an S model, which mx2cy compiles as it compiles any
export (F2): one whose cells still read pandas, the shape mx2cy handles least well, where
the SEC models' compile tests compile the shape the C step writes for it.  mx2cy's two
inputs are written by the test rather than added to the product directory.  The sample
runs ``result_cf()`` on every point of the shipped table, all ten.  The spec sizes every
cache of integer parameters for the longest frame, and the oldest age, any contract can
have, because a compiled cache raises ``IndexError`` past its end (F4), and the test reads
the generated declarations to see that it did, since the numbers cannot show it: mx2cy
ignores a spec key or space name it does not know and sizes each cache from the sample
instead, and the sample's own points then fit.  The build goes into ``tmp_path``, and the
compiled package runs in a child process, which raises the recursion limit, as modelx does
and the export does not (F7); a compiled model that overflows the C stack then takes down
the child, not the test session.  Its ``result_cf()`` must equal modelx's on every point
to 1e-12 relative, the tolerance of C4 where it is not exact.  With gcc on Linux it is
exact.  The tool tells gcc and clang to fuse no multiply and add into a single rounding,
whatever ``-march`` the interpreter's flags give, and to fail on a pointer of the wrong
type, as gcc 14 does, and the test reads the compiler's command lines in the build's log
for both.

**The sizes, read off the model.**  ``Term_KR_S``'s frame is ``proj_len() = 12 *
proj_years()`` months from issue, ``proj_years()`` being ``horizon_ceiling()`` on the
``ceiling`` boundary, a year count that is ``renew_ceiling() - age_at_entry()`` on a 갱신형
point and the term itself on a 비갱신형 one, its ``term_y`` on a 년만기 point and
``expiry_age - age_at_entry()`` on a 세만기 one; the ``current_term`` boundary only shortens
it.  The model bounds neither the age nor the term, so the sizes are the contract's that
``product-spec.md`` admits: a 가입나이 of 19 to 65 in 보험나이, a 년만기 term of 10, 20 or 30
years, a 세만기 term to 60, 65, 70, 80 or 90, and a 갱신형 one renewed on 10-year cycles to
the ceiling at 80.  The longest frame is the 90세만기 term from 19, 71 years, 852 months,
``t = 0 .. 851``; the oldest attained age is 94, in the last year of a 30-year term issued
at 65.  The cells compile to C arrays by four parameter tuples:

* ``t``, the policy month: 852, one more for the roll-forward's look-ahead ``pols_if(t +
  1)`` and ``pols_lapse_pool(t + 1)``, which the checks read, and one of headroom, 854, as
  uslib's sized its ``t`` (USLIB-SEC-PLAN.md §6.1, step 6);
* ``k``, the cycle index ``term_start_age``, ``term_len``, ``term_pay_years`` and
  ``pay_factor`` take, ``1 + (t // 12) // n`` on a 갱신형 point and 1 on a 비갱신형 one: a
  10-year cycle from 19 renews to the ceiling at 80 in seven cycles, the last one year
  long, 1 to 7 in a 61-year frame, so 7, one to hold it, and one of headroom, 9;
* ``x``, ``mort_rate_at_age``'s and ``acc_mort_rate_at_age``'s, the attained age: at most
  94, in a 30-year term's last year from 65, and in ``mort_table_mean`` the last age of a
  term, the same 94, no cell reading the age past the frame, so 94, one to hold it, and
  one of headroom, 96;
* ``(x, m)``, ``mort_table_mean``'s, a term's start age and its length in years, the
  premium scale's shape: a term starts at its issue age, 65 at the latest, or a 갱신형
  cycle before the ceiling, at 79 at the latest, or at the premium anchor's issue age, so
  ``x`` takes the attained age's size, 96; and ``m`` is at most 30 on a 년만기 point, 10 on
  a 갱신형 one, and on a 세만기 one the 71 years from 19 to 90: 71, one to hold it, and one
  of headroom, 73.  ``(96, 73)`` is the model's one C-array cache of two dimensions, so its
  inner width is the one width (USLIB-SEC-PLAN.md §6.1, uslib's M15).

Each cell that takes C integers alone and returns a C scalar must keep its cache at its
tuple's size, and each size must be taken, since a spec key no cell takes is a misspelt
one; a cell taking a text or ``None``, as ``pols_if_at(t, timing)`` and ``claims(t,
kind=None)`` do, keeps a dict, which no spec sizes.  The sizes rest on the contract
product-spec states, so every shipped point is asserted inside it first: an issue age of
19 to 65, the ceiling at 80, a 10-year cycle on a 갱신형 point, a 년만기 term of 10, 20 or 30
years or a 세만기 expiry age of 60, 65, 70, 80 or 90 on a 비갱신형 one, a 납입기간 of the
whole term, 10 or 20 years, a frame of at most 852 months, and a last attained age of at
most 94.  The test reads the declarations itself rather than through
``kr_sec_support.spec_faults``, as jplib's does, because the harness, written for SEC
models, which default no integer, would read an integer parameter's default, ``long long
life=*``, as part of its name; no cell of ``Term_KR_S`` defaults an integer, ``claims``'
``kind=None`` being an object, and the parser here holds either way.

Neither the shipped points nor the compiled caches hold the contract's constants, or the
sizes computed from them, to the derivation above: the points lie well inside it, 480
months at most, and each cache is held to the size the same constants give.  So
:func:`test_the_spec_s_sizes_are_the_contract_s` holds the constants to product-spec.md's
menu written out, and the sizes to the derivation's numbers written out, and a change to
either is a reviewed change of both; it needs no compiler, and runs in the ``test`` job.
M0's review found a 90세만기 dropped from the contract, ``t``'s look-ahead dropped, and a
40-year term admitted each compiling green without it (its TC1, TC2 and TC3).

**When it skips.**  Without modelx-cython, which no model requires, because it needs a C
compiler; without a C compiler, on a POSIX system; and without the library's
``build_sec_cy.py``, which only a copy that left it behind lacks: it sits at the library's
root, so lifelib and every ``lifelib.create()`` copy carry it.  So the ``test`` CI job and
lifelib's own bare ``pytest`` skip it and stay green (D13).  The compiler is probed on
POSIX only.  There setuptools runs ``CC``, or the compiler the interpreter was built with,
from ``PATH``; on Windows it finds MSVC through vswhere at build time, and ``cl.exe`` is on
no ``PATH`` outside a developer prompt, so a ``PATH`` probe would skip on exactly the
runner the job exists for.  On Windows a missing MSVC fails the build instead, and the
error quotes setuptools saying so.

**In the cython_kr job a skip is a failure.**  A skip there would be a green job that
compiled nothing, so the job sets ``KRLIB_REQUIRE_CYTHON=1``, and each condition above then
fails the test instead of skipping it.  The conditions and the choice between skipping and
failing are ``kr_sec_support.cython_missing`` and ``kr_sec_support.require_cython``, which
every compile test shares.
"""
import os
import pickle
import re
import subprocess
import sys

import modelx as mx
import numpy as np
import pytest

from kr_sec_support import require_cython
from kr_registry import model_path, point_keys, projection

MODEL = "Term_KR_S"

# The contract product-spec.md admits: a 가입나이 of 19 (만19세) to 65 in 보험나이; on a
# 비갱신형 point a 년만기 (nyeon) term of 10, 20 or 30 years or a 세만기 (se) term to an
# expiry age of 60, 65, 70, 80 or 90; on a 갱신형 (gaengsin) point a 10-year cycle, renewed
# at attained 보험나이 to the ceiling at 80; and a 납입기간 of the whole term (전기납, 0 in
# the table), 10 or 20 years.  The youngest issue age and the oldest expiry make the longest
# frame, 71 years; the oldest issue age and the longest 년만기 term the oldest age, 94; and
# the youngest issue age and the ceiling the most cycles.
MIN_ISSUE_AGE, MAX_ISSUE_AGE = 19, 65
CEILING = 80
CYCLE_YEARS = 10
TERM_YEARS = (10, 20, 30)
EXPIRY_AGES = (60, 65, 70, 80, 90)
PAY_YEARS = (0, 10, 20)
MAX_FRAME_YEARS = max(max(TERM_YEARS), max(EXPIRY_AGES) - MIN_ISSUE_AGE,
                      CEILING - MIN_ISSUE_AGE)
MAX_AGE = max(MAX_ISSUE_AGE + max(TERM_YEARS), max(EXPIRY_AGES), CEILING) - 1

# Raised in both children, the sample run and the compiled run, because the export leaves
# the interpreter's default of 1,000 in place (F7).
RECURSION_LIMIT = 100_000

SAMPLE = '''\
"""mx2cy's sample run: result_cf() on every point of {model}'s shipped table.

mx2cy types each cell from what this run passes it and gets back.  The export does not
raise the recursion limit as modelx does, so the sample does.
"""
import sys

sys.setrecursionlimit({limit})

from {model}_nomx import mx_model  # noqa: E402

for point_id in {keys!r}:
    mx_model.Projection[point_id].result_cf()
'''

SPEC = '''\
# mx2cy's spec: the length of each C-array cache in Projection, by parameter.  The longest
# {model} frame is its longest cover, {years} years from issue at {young} to an expiry at
# {expiry}: {frame} months, t = 0 .. {last}, plus one for the roll-forward's t + 1 and one
# of headroom.  k, the cycle index, is at most {cycles} on {cycle}-year cycles to the
# ceiling at {ceiling}, plus one and one of headroom; x, the attained age, at most {age},
# plus one and one of headroom, and a term's start age, in (x, m), takes x's size; m, a
# term's length, at most {years} years, plus one and one of headroom.  An argument past the
# end raises IndexError in the compiled model, so the sizes come from the contract, not
# from the points the sample happens to run.
{spec!r}
'''

RUNNER = '''\
"""Run a compiled package on model points, and pickle what it computed.

    python runner.py <out> <package> <recursion limit> <result file> <point_id> ...
"""
import importlib
import importlib.machinery
import pickle
import sys

out, package, limit, dest, *keys = sys.argv[1:]
sys.setrecursionlimit(int(limit))
sys.path.insert(0, out)
mx_model = importlib.import_module(package).mx_model

# Whether each space's class came from an extension module.  A package whose build lost an
# extension still imports, from the translated .py beside it, and computes the same numbers
# uncompiled, so the numbers alone cannot show that anything was compiled.
suffixes = tuple(importlib.machinery.EXTENSION_SUFFIXES)
compiled = {}
for space in (mx_model.Data, mx_model.Projection):
    cls = type(space)
    compiled[cls.__name__] = sys.modules[cls.__module__].__file__.endswith(suffixes)

frames = {int(key): mx_model.Projection[int(key)].result_cf() for key in keys}
with open(dest, "wb") as f:
    pickle.dump({"compiled": compiled, "frames": frames}, f)
'''


def max_cycles():
    """The most cycles a 갱신형 point has in the longest renewable frame: ``1 + (frame - 1)
    // n`` in years, the cycle index of its last year."""
    return 1 + (CEILING - MIN_ISSUE_AGE - 1) // CYCLE_YEARS


def cache_sizes():
    """The spec's sizes, ``{parameters: sizes}``, from the contract (module docstring)."""
    t = 12 * MAX_FRAME_YEARS + 2
    x = MAX_AGE + 2
    return {("t",): (t,), ("k",): (max_cycles() + 2,), ("x",): (x,),
            ("x", "m"): (x, MAX_FRAME_YEARS + 2)}


# product-spec.md's menu, written out, and the sizes the module docstring derives from it:
# the constants above and cache_sizes() must give these, so that a change to the contract,
# or to a size, is made in both places, and reviewed.
CONTRACT = {
    "가입나이, in 보험나이": (19, 65),
    "년만기 terms, in years": (10, 20, 30),
    "세만기 expiry ages": (60, 65, 70, 80, 90),
    "갱신형 cycle, in years, and its ceiling": (10, 80),
    "납입기간, in years, 0 the whole term": (0, 10, 20),
}
DERIVED = {"longest frame, in years": 71, "oldest attained age": 94, "most cycles": 7}
SIZES = {("t",): (854,), ("k",): (9,), ("x",): (96,), ("x", "m"): (96, 73)}


def test_the_spec_s_sizes_are_the_contract_s():
    """The contract's constants are product-spec.md's menu, :data:`CONTRACT`, and the sizes
    are the module docstring's derivation, :data:`DERIVED` and :data:`SIZES`.

    The 90세만기 from 19 is the longest frame, 71 years, 852 months, and ``t`` takes one
    more for the roll-forward's look-ahead and one of headroom, 854; a 30-year term from 65
    reaches 94, and ``x`` 96; ten-year cycles from 19 to the ceiling at 80 number 7, and
    ``k`` 9; and ``(x, m)`` takes ``x``'s 96 and the longest frame's 71 years, with one to
    hold it and one of headroom, 73.  The compile test holds neither: a cache smaller than
    the contract needs compiles and passes on the shipped points, which it raises
    ``IndexError`` past only on a point outside them (F4).
    """
    assert {"가입나이, in 보험나이": (MIN_ISSUE_AGE, MAX_ISSUE_AGE),
            "년만기 terms, in years": TERM_YEARS,
            "세만기 expiry ages": EXPIRY_AGES,
            "갱신형 cycle, in years, and its ceiling": (CYCLE_YEARS, CEILING),
            "납입기간, in years, 0 the whole term": PAY_YEARS} == CONTRACT
    assert {"longest frame, in years": MAX_FRAME_YEARS, "oldest attained age": MAX_AGE,
            "most cycles": max_cycles()} == DERIVED
    assert cache_sizes() == SIZES


# The C scalars a cell of C integers returns where mx2cy caches it in a C array.  One that
# takes or returns text or an object, as Term_KR_S's pols_if_at(t, timing) and claims(t,
# kind=None) take, keeps a dict, which no spec sizes.
C_SCALARS = ("bint", "long long", "double")


def compiled_caches(pxd):
    """What the generated declarations give ``Projection``'s cells of C integers alone
    that return a C scalar.

    ``{cell: (parameters, sizes)}``: the names of its parameters, without the ``=*`` the
    declaration writes after one with a default, and the dimensions of its C-array cache,
    ``None`` where it keeps none.
    """
    blocks = re.split(r"^cdef class _c_(\w+)\(", pxd, flags=re.M)
    body = dict(zip(blocks[1::2], blocks[2::2])).get("Projection", "")
    caches = {name: tuple(int(n) for n in re.findall(r"\[(\d+)\]", dims))
              for dims, name in re.findall(r"cdef [\w ]+?((?:\[\d+\])+) _v_(\w+)\b", body)}
    cells = {}
    declared = re.findall(r"cpdef ([\w ]+?) (\w+)\(_c_Projection self([^)]*)\)", body)
    for returns, name, params in declared:
        parts = [part.strip() for part in params.split(",") if part.strip()]
        if (returns in C_SCALARS and parts
                and all(part.startswith("long long ") for part in parts)):
            names = tuple(part.removeprefix("long long ").split("=")[0] for part in parts)
            cells[name] = (names, caches.get(name))
    return cells


def contract_faults(proj):
    """How the point ``proj`` departs from the contract the sizes rest on, or ``[]``.

    Its issue age, ceiling, term and 납입기간 must be the contract's (:data:`MIN_ISSUE_AGE`
    to :data:`MAX_ISSUE_AGE`, :data:`CEILING`, a :data:`CYCLE_YEARS` cycle on a 갱신형 point,
    :data:`TERM_YEARS` or :data:`EXPIRY_AGES` on a 비갱신형 one, :data:`PAY_YEARS`), its
    frame inside the longest, ``12 * MAX_FRAME_YEARS`` months, and its last attained age at
    most :data:`MAX_AGE`.
    """
    row = proj.model_point()
    age, term_y, expiry = proj.age_at_entry(), int(row["term_y"]), int(row["expiry_age"])
    faults = []
    if not MIN_ISSUE_AGE <= age <= MAX_ISSUE_AGE:
        faults.append(f"issue age {age}")
    if proj.renew_ceiling() != CEILING:
        faults.append(f"ceiling {proj.renew_ceiling()}")
    if proj.renewal_type() == "gaengsin":
        if term_y != CYCLE_YEARS:
            faults.append(f"a {term_y}-year cycle")
    elif term_y > 0:
        if term_y not in TERM_YEARS:
            faults.append(f"a {term_y}-year term")
    elif expiry not in EXPIRY_AGES or expiry <= age:
        faults.append(f"an expiry at {expiry} from {age}")
    if int(row["pay_term_y"]) not in PAY_YEARS:
        faults.append(f"a {int(row['pay_term_y'])}-year 납입기간")
    if not 0 < proj.proj_len() <= 12 * MAX_FRAME_YEARS:
        faults.append(f"a frame of {proj.proj_len()} months")
    if age + proj.proj_years() - 1 > MAX_AGE:
        faults.append(f"a last attained age of {age + proj.proj_years() - 1}")
    return faults


@pytest.fixture(scope="module")
def build_sec_cy():
    """The library's ``build_sec_cy.py`` as a module, or a skip, which the cython_kr job
    fails."""
    return require_cython()


@pytest.mark.cython
def test_compiled_term_reproduces_modelx(build_sec_cy, tmp_path):
    """``Term_KR_S``, compiled, computes modelx's ``result_cf()`` on every model point.

    The reference is read under a name of its own: reading the model under its saved name
    would rename any instance of it that the session already holds open, which is also why
    the build tool exports in a child process.  The compiled package must be loaded from its
    extension modules, not merely importable; every cache of C integers must have the
    spec's size, not the sample's; and every column of every frame must agree.
    """
    reference = mx.read_model(model_path(MODEL), name=MODEL + "_cy_reference")
    try:
        keys = [int(key) for key in point_keys(reference)]
        expected, outside = {}, {}
        for key in keys:
            proj = projection(reference, key)
            expected[key] = proj.result_cf()
            faults = contract_faults(proj)
            if faults:
                outside[key] = faults
    finally:
        reference.close()
    # The comparisons below run over these points, so with none they would all pass.
    assert keys, f"{MODEL}'s model point table has no points to compile a sample from"
    assert not outside, (
        f"{MODEL}: the spec's sizes take the contract product-spec.md admits: an issue age "
        f"of {MIN_ISSUE_AGE} to {MAX_ISSUE_AGE}, the ceiling at {CEILING}, a "
        f"{CYCLE_YEARS}-year cycle, a {TERM_YEARS}-year term or an expiry at "
        f"{EXPIRY_AGES}, a 납입기간 of {PAY_YEARS} years, a frame of at most "
        f"{12 * MAX_FRAME_YEARS} months and a last attained age of at most {MAX_AGE}; "
        f"points at odds, with how: {outside}")
    frame = 12 * MAX_FRAME_YEARS
    sizes = cache_sizes()

    sample = tmp_path / "sample.py"
    sample.write_text(
        SAMPLE.format(model=MODEL, limit=RECURSION_LIMIT, keys=keys), encoding="utf-8")
    spec = tmp_path / "spec.py"
    given = {(params[0] if len(params) == 1 else params):
             (size[0] if len(size) == 1 else size) for params, size in sizes.items()}
    spec.write_text(
        SPEC.format(model=MODEL, years=MAX_FRAME_YEARS, young=MIN_ISSUE_AGE,
                    expiry=max(EXPIRY_AGES), frame=frame, last=frame - 1,
                    cycles=max_cycles(), cycle=CYCLE_YEARS, ceiling=CEILING, age=MAX_AGE,
                    spec={"spaces": {"Projection": {"cells_param_size": given}}}),
        encoding="utf-8")

    out = tmp_path / "out"
    compiled = build_sec_cy.build(
        model_path(MODEL).parent, model=MODEL, out=out, sample=sample, spec=spec)
    assert compiled == (out / f"{MODEL}_nomx_cy").resolve()

    # Off Windows every command that compiles a C file ends its flags with the tool's
    # NO_CONTRACT, so that no -march before it makes gcc or clang fuse a multiply and an
    # add, and the compiled model rounds where modelx rounds; and carries its
    # NO_INCOMPATIBLE_POINTERS, so that a pointer of the wrong type fails the build under
    # any gcc, as gcc 14 fails it.  Each is read as written, -ffp-contract=off and
    # -Werror=incompatible-pointer-types, not as the tool's constant: the tool passing a
    # warning in the second's place compiled green (M0's review, B1).  MSVC reads no
    # CFLAGS.
    if os.name != "nt":
        log = out / "build" / build_sec_cy.LOG
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        compiles = [line for line in lines if re.search(r" -c \S+\.c\b", line)]
        assert compiles, f"no command compiling a C file in {log}"
        for line in compiles:
            assert re.findall(r"-ffp-contract=(\w+)", line)[-1:] == ["off"], line
            assert "-Werror=incompatible-pointer-types" in line.split(), line

    # The spec reached the C: each Projection cell compiled with C integers alone keeps
    # its values in a C array of the spec's size for its parameters, and each size is
    # some cell's.  The sample alone would have sized them to its own frames, and the
    # comparison below would pass all the same.
    cells = compiled_caches((compiled / "_mx_classes.pxd").read_text(encoding="utf-8"))
    assert cells, f"no Projection cell of the compiled {MODEL} takes C integers alone"
    wrong = {cell: (params, cache) for cell, (params, cache) in sorted(cells.items())
             if cache != sizes.get(params)}
    assert not wrong, (
        f"caches not of the spec's sizes {sizes}, by cell, (parameters, cache): {wrong}")
    untaken = set(sizes) - {params for params, _ in cells.values()}
    assert not untaken, f"the spec sizes {sorted(untaken)}, which no compiled cell takes"

    runner = tmp_path / "runner.py"
    runner.write_text(RUNNER, encoding="utf-8")
    result = tmp_path / "result.pickle"
    done = subprocess.run(
        [sys.executable, "-P", str(runner), str(out), compiled.name, str(RECURSION_LIMIT),
         str(result), *(str(key) for key in keys)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, (
        f"the compiled {MODEL} failed with exit code {done.returncode}:\n"
        f"{done.stdout[-2000:]}\n{done.stderr[-4000:]}")
    with result.open("rb") as stream:
        got = pickle.load(stream)

    assert got["compiled"] and all(got["compiled"].values()), (
        f"not every space was loaded from an extension module: {got['compiled']}")
    assert list(got["frames"]) == keys
    for key in keys:
        actual, wanted = got["frames"][key], expected[key]
        assert list(actual.columns) == list(wanted.columns), f"point {key}"
        assert actual.index.equals(wanted.index), f"point {key}"
        for column in wanted.columns:
            np.testing.assert_allclose(
                actual[column].to_numpy(dtype=float), wanted[column].to_numpy(dtype=float),
                rtol=1e-12, atol=0, err_msg=f"{MODEL} point {key}, column {column}")
