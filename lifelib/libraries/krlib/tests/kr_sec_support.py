"""Support for the SEC models' tests: the twin and splice comparisons, and the generator.

KRLIB-SEC-PLAN.md puts a ``<Name>_KR_SEC`` model beside each ``<Name>_KR_S``, as
USLIB-SEC-PLAN.md put a ``<Name>_US_SEC`` beside each uslib ``<Name>_US_S`` (its D1),
UKLIB-SEC-PLAN.md a ``<Name>_UK_SEC`` beside each uklib ``<Name>_UK_S`` and
JPLIB-SEC-PLAN.md a ``<Name>_JP_SEC`` beside each jplib ``<Name>_JP_S``: the S model taught
to run in force at a valuation date, and then to compile.  The S model is not touched.  It
stays the reference, and this module is how the SEC suites lean on it rather than restate
it: every S worked example, its intermediate cells included, becomes an SEC assertion
through a comparison instead of through a second copy of the golden.

This is uslib's harness, ``uslib/tests/sec_support.py``, under a name of this library's
own, so that the four libraries' suites can run in one process (KRLIB-SEC-PLAN.md KR3).
It was generated at krlib's M0 from jplib's copy, ``jplib/tests/jp_sec_support.py``, which
is uslib's outside the two libraries' product specs, as uklib's is.  It differs from
uslib's in three spellings, ``kr_registry``, ``KRLIB_`` and ``_kr_sec``, in this paragraph,
in the few sentences of prose those spellings make krlib's, which name krlib's jobs and
modules where uslib's name its own, ``cython_kr`` and ``test_compiled_conventions_kr.py``
among them, in the prose uklib's copy gave the fields uslib's specs leave unset, and in its
product specs, which are krlib's; ``tools/check_sec_harness.py`` holds everything else to
uslib's, function by function.  The docstrings keep uslib's examples and cite
USLIB-SEC-PLAN.md, whose design UKLIB-SEC-PLAN.md, JPLIB-SEC-PLAN.md and KRLIB-SEC-PLAN.md
adopt by reference: they are the record of why each function is as it is.

What is here, by the plan's tests (its §5.2):

T1, the twin identity
    :func:`sweep` evaluates on an S model point what the conventions suite's sweep
    evaluates and every other ``result_*`` report, and :func:`twin_mismatches` then
    compares every cell of the S model, at every argument tuple the S cell cached inside
    its frame, less :data:`TWIN_EXEMPT_DEFAULT`; an S cell the SEC model lacks is a
    mismatch.  At stage ``"EC"``, and at stage ``"E"`` for a code a product brings
    forward, as ``FIA_US_SEC`` does its phases, :func:`codes` turns S's timing and phase
    strings into the SEC model's int References for the comparison.
T2 and T3, the splice and the future new business
    :func:`temp_inputs` writes a temporary input directory -- the model, its CSVs, extra
    model points and edited tables; :func:`shift_months` re-bases a month-keyed table for
    a point whose valuation date is a later S month; and :func:`frame_mismatches` compares
    two ``result_cf()`` frames on an offset.
T6, regeneration
    :class:`SecSpec` says how one product's SEC model point table derives from its S model,
    :data:`SEC_SPECS` holds one per product, :func:`build_sec_table` builds the table and
    its companions, and :func:`write_generated` and :func:`check_generated` write them, or
    report cell by cell where the committed files have drifted from S.
C2, the Phase 1 fingerprint
    :func:`fingerprint` takes, in brief, what an SEC model computes on every point,
    :func:`fingerprint_text` writes it out as the literal a product module freezes, and
    :func:`fingerprint_mismatches` holds a later version of the model to it (§5.4).
Compiling, for Phase 2's compile tests
    :func:`require_cython` skips a compile test, or fails it in the ``cython_kr`` job,
    where :func:`cython_missing` finds the toolchain missing; :class:`SecBuilds` compiles
    each SEC model once a session, into a temporary directory; :func:`compiled_case` puts
    a build beside a copy of its inputs; and :func:`run_compiled` runs calls on it in a
    child process, on a stack of a given size.  :func:`cython_shards` and
    :func:`cython_shard` split the compile tests among the ``cython_kr`` job's legs.
C3, C4 and C5, and the release
    :func:`reporting_cells` is R17's allowlist, the cells that may stay Python, and
    :func:`data_readers` the ``Data`` cells that read a file, which stay Python too.
    :func:`typing_faults`, :func:`spec_faults` and :func:`c_faults` read a build's
    declarations, its caches against the spec, and its generated C (C3);
    :func:`compiled_mismatches` holds the compiled model to modelx, cell by cell, after a
    :func:`full_sweep` of every point, bit for bit where :func:`exact_here` (C4);
    :func:`static_faults` reads the formulas, and needs no compiler (C5); and
    :func:`release_faults` runs a product's ``run_sec.py --block`` on a compiled block and
    counts the ItemSpaces it keeps (F5).  :func:`object_return_faults` holds the reporting
    cells of :func:`object_cells` to ``object`` in a build's declarations (C3);
    :func:`sample_engine_faults` reads a ``sample_sec.py`` for a call of every engine
    cell; and :func:`block_sum_faults` holds a runner's running sum, :func:`runner_add`,
    to ``groupby``'s, bit for bit.

**Why the generator lives in the tests.**  ``tools/gen_sec_points.py`` is only a command
line over :func:`write_generated` and :func:`check_generated`.  The logic is here because
``lifelib.create()`` copies a library, this ``tests/`` folder with it, but not the
repository's ``tools/``, and T6 has to regenerate inside such a copy too.  A user who edits
an S row in their copy must hear that the SEC table has gone stale from the suite that
ships with the copy, not from a tool they do not have.

**Two clocks, and which way an offset runs.**  Every SEC model point carries
``source_mth``, and SEC month ``t`` is S month ``t + source_mth``: 0 for the twin of an S
new-business row; 108 for the twin of ``WholeLife_US_S`` point 1, which S opens at its own
policy month 108; ``d`` for a row derived from S month ``d``; ``-k`` for a future row
issued ``k`` months after the valuation date.  Both comparisons take their ``t_offset`` in
that one sense, SEC ``t`` against S ``t + t_offset``, so a test passes the row's
``source_mth`` to either: :func:`twin_mismatches` evaluates the SEC cells at S's cached
``t - t_offset``, and :func:`frame_mismatches` reads SEC row ``t`` against S row
``t + t_offset``.  A wrong sign cannot pass quietly: it compares the wrong months, and those
differ.

**What the generator writes.**  The SEC model point table and its companions are input
files as ``CLAUDE.md`` defines them, so none of their cells may name a company or a
product.  The generator copies every text cell from S, where the T6 check keeps it current,
or composes it from S's own keys and a month (``TL-000001-M12``), and it adds no word of its
own beyond a fixed template (D8).  It cannot vouch for S: a name in an S cell is copied.
That is why ``CLAUDE.md``'s pre-commit search still applies to every file it writes.

**Floats in CSV.**  Every file this module writes goes through one writer, for two
properties.  It is deterministic: the same values give the same bytes, so a regeneration
with no S change leaves the committed files alone.  And its floats come back from
``pd.read_csv``, as the models call it, exactly wherever that parser can produce the double
at all, which plain ``repr`` falls well short of.  pandas' default parser keeps at most 17
digits, counts a leading ``0`` among them, and accumulates them in floating point, so it
misreads about a third of the shortest round-trip strings of random doubles (31 to 40 %
over four samples of 20,000 to 30,000) and nearly half of those of counts between 0.9 and
1 (pandas 3.0.5; ``float_precision="round_trip"`` is exact, but no model reader passes it).
So a float is written as its shortest ``repr`` when the default parser reads that back
exactly, and otherwise as the nearest 17-digit string that both the default parser and a
correctly rounding one read as the same double.  For some doubles no such string exists:
the default parser produces them from no text near them.  That is 6 to 9 % of random
doubles, and about one count in six between 0.9 and 1.  Those get the correctly rounded
text the default parser reads closest, which a correct parser reads exactly and the
default parser to within two ulps.  That is far inside the 1e-9 every comparison here
uses, and it never touches a value typed into a table: a short decimal such as ``0.0445``
reads back exactly, so only computed values, a count or a balance carried over from S,
are ever at stake.

**Why T6 reads a float by its value.**  The text chosen for a computed float depends on the
parser it was chosen for, and the float itself on the platform that computed it.  pandas'
parser is C code: a build that contracts its digit loop into fused multiply-adds, as
compilers for arm64 may, reads 15 % of the texts this writer weighs differently and would
pick another text for 7 % of random doubles (measured on a Python model of the parser that
reproduces pandas 3.0.5 on all of 55,000 texts), and a pandas that parses correctly would
pick ``repr`` for every one of them.  And
``pow``, which turns annual rates monthly in every model here, is not rounded alike by
every platform's libm.  So :func:`check_generated` compares a float cell by value, to
1e-12, and :func:`write_generated` leaves a file alone when only such spellings differ: the
suite runs on Linux, Windows and macOS against whichever pandas they install, and a
committed file written on one of them must check clean on the others.
"""
import csv
import dataclasses
import io
import itertools
import math
import numbers
import pathlib
import re
import shutil
from collections.abc import Callable, Mapping

import modelx as mx
import numpy as np
import pandas as pd

from kr_registry import MODELS, model_path


# ---------------------------------------------------------------------------
# T1 -- the twin identity


TWIN_EXEMPT_DEFAULT = frozenset({"model_point", "pols_if_init", "input_dir"})
"""The cells whose meaning SEC changes by design, which the twin identity (T1) skips.

``model_point``
    The SEC row carries columns its S twin does not: ``policy_count``, ``duration_mth``,
    ``row_kind``, ``source_policy_id``, ``source_mth`` and any opening state (D5, D6, D8),
    and a renamed column such as ``pols_if_init`` turned ``policy_count``.  The Series
    cannot agree, and nothing is lost by skipping it: whatever the projection reads from it
    reaches T1 through the cells that read it, whether an accessor (``sum_assured``,
    ``age_at_entry``, ...) or a per-``t`` formula that subscripts ``model_point()`` itself,
    as ``WholeLife_US_S.premium_pp_ann(t)`` and ``VUL_US_S.coi_rate(t)`` do.
``pols_if_init``
    SEC's is the count in force *at* the valuation date (D5), so it is 0 for a policy issued
    at ``t = 0``, whose count enters through ``pols_new_biz(0)`` instead.  S's is the count
    at issue.  ``pols_if(0)``, the count that weights row 0, still agrees, and T1 compares
    it.
``input_dir``
    A ``Data`` cell, which T1 meets when it compares two ``Data`` Spaces: two models read
    from two folders resolve it to two directories by construction.  The conventions suite
    asserts it elsewhere, that each model's resolves to its own parent.

A product adds its own exemptions in its :class:`SecSpec`'s ``exempt``, and T1 skips the
union.  Every name added there is a cell T1 no longer checks, so each needs a reason as
specific as these three.  That includes an S cell the SEC model drops or renames, which
:func:`twin_mismatches` otherwise reports as missing.
"""


def codes(proj):
    """The codes an SEC ``Projection`` names, ``{name: int}``: timings, kinds, categories.

    At stage ``"EC"`` an SEC model spells what its S twin spells as text as an int
    Reference named as the text it replaces (USLIB-SEC-PLAN.md R9, R10): a timing,
    ``pols_if_at(t, BEF_DECR)``, and a phase, ``LEVEL``, or a categorical column decoded,
    ``WholeLife_US_SEC``'s premium period, ``TO_100``.  Those are its References whose
    names are all capitals and whose values are ints, bools excepted, and they are what
    this returns.  Passed to :func:`twin_mismatches` as ``codes``, they turn S's strings
    into SEC's ints, in the arguments S cached and in the values S returned.  At stage
    ``"E"`` there are none unless a product brings a code forward, as ``FIA_US_SEC`` does
    its phases (``PRE_ISSUE`` to ``MATURED``, M8); for an S model there are none, and it
    returns ``{}``.

    So every other Reference an SEC model holds is named in lower case, however constant:
    an all-capital int Reference is read as a code.
    """
    return {name: value for name, value in proj.refs.items()
            if name.isupper() and isinstance(value, int) and not isinstance(value, bool)}


def sweep(proj):
    """Evaluate on one model point what T1 compares, and return it.

    That is ``result_cf()`` first, then every other ``result_*`` cells, then every
    ``check_*`` cells except the per-``t`` ``*_resid`` ones.  It is the conventions sweep,
    the ``result_cf()`` and checks that
    ``test_model_conventions_kr.test_every_model_point_projects`` calls on every point, plus
    every other ``result_*`` report, such as ``result_cf_annual()``.

    It exists for T1.  :func:`twin_mismatches` enumerates the argument tuples each S cell
    has cached, so what the S sweep evaluates inside its frame is what T1 covers.  A cell
    the sweep never reaches, such as ``Term_US_S.pols_lapse``, which no result column
    reads, holds no keys and is compared nowhere.  A test that wants more calls the extra
    cells on the S side before it compares.

    Returns ``{name: value}`` in evaluation order, so a caller can assert on the checks
    without calling them a second time.
    """
    names = ["result_cf"]
    names += [c for c in proj.cells if c.startswith("result_") and c != "result_cf"]
    names += [c for c in proj.cells
              if c.startswith("check_") and not c.endswith("_resid")]
    return {name: proj.cells[name]() for name in names}


def _args(key, n_params):
    """The argument tuple behind one modelx cache key.

    ``Cells.keys()`` does not give tuples throughout (found by experiment, modelx 0.33): a
    cells with no parameter is cached under ``()``, a cells with one under the bare argument
    (``5``, not ``(5,)``), and a cells with two or more under the full tuple, defaults
    filled in, so ``claims(3)`` on ``claims(t, kind=None)`` is cached as ``(3, None)``.

    The bare argument of a one-parameter cells may itself be a tuple: ``f(("call",
    "put"))`` is cached under ``("call", "put")``.  Only the parameter count tells that key
    from a two-argument one, which is why the count is passed in, and why the cached value
    is read by calling the cells with these arguments rather than through
    ``Cells.items()``: that looks each key up again by ``cells[key]``, which takes such a
    tuple for two arguments and raises ``TypeError``.
    """
    if n_params == 0:
        return ()
    if n_params == 1:
        return (key,)
    return tuple(key)


def _py(x):
    """A numpy scalar as the Python scalar it holds, so messages read ``1.5``, not
    ``np.float64(1.5)``."""
    return x.item() if isinstance(x, np.generic) else x


def _call(name, args):
    return f"{name}({', '.join(repr(_py(a)) for a in args)})"


def _typed(x):
    return f"{_py(x)!r} ({type(x).__name__})"


def _error_text(err):
    """One line for an exception, unwrapping modelx's ``FormulaError``.

    modelx re-raises any error inside a formula as ``FormulaError``, whose first line is
    always "Error raised during formula execution" and whose second line is the original
    error, ``ValueError: ...``.  The second line is the informative one.
    """
    lines = [line for line in str(err).splitlines() if line.strip()]
    if type(err).__name__ == "FormulaError" and len(lines) > 1:
        return lines[1]
    return f"{type(err).__name__}: {lines[0] if lines else ''}".rstrip(": ")


def _is_bool(x):
    return isinstance(x, (bool, np.bool_))


def _is_number(x):
    """A real number, Python or numpy, that is not a bool.

    ``bool`` is a ``numbers.Real``, and ``True == 1``.  A cells that returned ``True`` in S
    and ``1`` in SEC has changed type, and the house's ``check_*`` contract is that a check
    returns a bool, so bools are compared as bools, never as numbers.
    """
    return isinstance(x, numbers.Real) and not _is_bool(x)


def _close(a, b, rtol, atol):
    """Whether two numbers agree: symmetric, so S against SEC reads as SEC against S.

    Equal values, infinities included, agree, and so do two NaNs.  An infinity agrees with
    nothing else, which the tolerance alone would get wrong: ``|inf - 5| <= rtol * inf``.
    """
    if a == b or (a != a and b != b):
        return True
    if not (math.isfinite(a) and math.isfinite(b)):
        return False
    return abs(a - b) <= atol + rtol * max(abs(a), abs(b))


def _close_arrays(x, y, rtol, atol):
    """:func:`_close`, element by element, on two float arrays of one shape."""
    with np.errstate(invalid="ignore", over="ignore"):
        same = (x == y) | (np.isnan(x) & np.isnan(y))
        finite = np.isfinite(x) & np.isfinite(y)
        near = np.abs(x - y) <= atol + rtol * np.maximum(np.abs(x), np.abs(y))
    return same | (finite & near)


def _numeric(series):
    dtype = series.dtype
    return pd.api.types.is_numeric_dtype(dtype) and not pd.api.types.is_bool_dtype(dtype)


def _few(labels, show):
    """Up to five labels, and how many more there are."""
    labels = list(labels)
    text = ", ".join(show(v) for v in labels[:5])
    return text + (f" and {len(labels) - 5} more" if len(labels) > 5 else "")


def _column_summary(x, y, rtol, atol, show):
    """How two aligned Series differ, in one line, or ``None`` where they agree.

    Numeric Series compare as arrays.  Anything else (a str column, an object column of
    mixed values such as a ``model_point()`` row) compares element by element, as single
    values do.
    """
    xv, yv = x.to_numpy(), y.to_numpy()
    if not len(xv):
        return None
    if _numeric(x) and _numeric(y):
        xf = x.to_numpy(dtype=float, na_value=np.nan)
        yf = y.to_numpy(dtype=float, na_value=np.nan)
        bad = ~_close_arrays(xf, yf, rtol, atol)
        with np.errstate(invalid="ignore", over="ignore"):
            gap = np.abs(yf - xf)
        gap[np.isnan(gap)] = np.inf      # a NaN against a number is the largest gap
    else:
        bad = np.array([bool(_value_diffs(p, q, rtol, atol)) for p, q in zip(xv, yv)],
                       dtype=bool)
        gap = None
    n = int(bad.sum())
    if not n:
        return None
    i = int(np.flatnonzero(bad)[0])
    text = (f"{n} of {len(xv)} differ, first at {show(x.index[i])}: "
            f"S {_py(xv[i])!r}, SEC {_py(yv[i])!r}")
    if gap is not None and n > 1:
        gap[~bad] = -1.0
        j = int(np.argmax(gap))
        text += f"; largest |diff| {gap[j]:.3g} at {show(x.index[j])}"
    return text


def _on_sec_clock(a, b, t_offset):
    """Relabel S's ``t``-indexed pandas value on SEC's clock, and say how to show a label.

    Under an offset an S row ``t`` is SEC row ``t - t_offset``.  Only SEC months at or
    after ``max(0, -t_offset)`` have a counterpart on both sides: none precedes the
    valuation date, and a future point's months before its issue have none in S.  Both
    sides are cut to those months, so the label sets compare like for like.
    """
    name = a.index.name
    if t_offset and name == "t" and b.index.name == "t":
        start = max(0, -t_offset)
        a = a.copy(deep=False)
        a.index = a.index - t_offset
        a, b = a[a.index >= start], b[b.index >= start]
        return a, b, lambda v: f"t={_py(v)} (S t={_py(v) + t_offset})"
    if name is None:
        return a, b, lambda v: repr(_py(v))
    return a, b, lambda v: f"{name}={_py(v)!r}"


def _pandas_diffs(a, b, rtol, atol, t_offset):
    """How two Series, or two DataFrames, differ: label sets first, then values.

    The values compare on the labels both sides hold, with tolerance.  A label or a
    column present on one side only is reported too, rather than dropped from the
    comparison: on a new-business twin the SEC frame must be the S frame, so a row SEC
    never projects is a difference, not a smaller comparison.
    """
    a, b, show = _on_sec_clock(a, b, t_offset)
    lines = []
    frame = isinstance(a, pd.DataFrame)
    if frame:
        only_s = [c for c in a.columns if c not in b.columns]
        only_sec = [c for c in b.columns if c not in a.columns]
        if only_s:
            lines.append(f"columns only in S: {only_s}")
        if only_sec:
            lines.append(f"columns only in SEC: {only_sec}")
        if not only_s and not only_sec and list(a.columns) != list(b.columns):
            lines.append("the same columns in a different order")
        columns = [c for c in a.columns if c in b.columns]
    if a.index.is_unique and b.index.is_unique:
        only_s = a.index.difference(b.index, sort=False)
        only_sec = b.index.difference(a.index, sort=False)
        if len(only_s):
            lines.append(f"{len(only_s)} labels only in S: {_few(only_s, show)}")
        if len(only_sec):
            lines.append(f"{len(only_sec)} labels only in SEC: {_few(only_sec, show)}")
        shared = a.index.intersection(b.index, sort=False)
        a, b = a.loc[shared], b.loc[shared]
    elif not a.index.equals(b.index):
        return lines + ["cannot align: duplicate labels, and the two indexes differ"]
    if frame:
        for c in columns:
            text = _column_summary(a[c], b[c], rtol, atol, show)
            if text:
                lines.append(f"column {c!r}: {text}")
    else:
        text = _column_summary(a, b, rtol, atol, show)
        if text:
            lines.append(text)
    return lines


def _value_diffs(a, b, rtol, atol, t_offset=0):
    """How S's value ``a`` and SEC's value ``b`` differ: descriptions, empty if they agree.

    Numbers, Python or numpy, compare with tolerance; bools, strings, ``None`` and paths
    compare exactly; Series and DataFrames compare on their shared labels with tolerance
    (:func:`_pandas_diffs`); arrays, lists, tuples, dicts and sets compare element by
    element.  Those are every kind of value the twelve S models cache (surveyed over the
    first point of each: floats, ints, bools and strings, Series and DataFrames, one dict
    in ``DIA_US_S``, one tuple in ``RILA_US_S``, a list in ``VA_US_S`` and ``VUL_US_S``).

    Two values of different known kinds, a ``str`` against an ``int``, simply differ.  A
    value of a kind not listed is reported as *uncomparable* rather than passed: a check
    that cannot look at a value has not shown it equal.
    """
    if _is_bool(a) or _is_bool(b):
        if _is_bool(a) and _is_bool(b) and bool(a) == bool(b):
            return []
        return [f"S {_typed(a)}, SEC {_typed(b)}"]
    if _is_number(a) and _is_number(b):
        if _close(a, b, rtol, atol):
            return []
        with np.errstate(invalid="ignore", over="ignore"):
            return [f"S {_py(a)!r}, SEC {_py(b)!r}, diff {_py(b) - _py(a):+.3g}"]
    if isinstance(a, str) and isinstance(b, str):
        return [] if a == b else [f"S {a!r}, SEC {b!r}"]
    if a is None and b is None:
        return []
    if isinstance(a, pathlib.PurePath) and isinstance(b, pathlib.PurePath):
        return [] if a == b else [f"S {str(a)!r}, SEC {str(b)!r}"]
    if isinstance(a, pd.DataFrame) and isinstance(b, pd.DataFrame):
        return _pandas_diffs(a, b, rtol, atol, t_offset)
    if isinstance(a, pd.Series) and isinstance(b, pd.Series):
        return _pandas_diffs(a, b, rtol, atol, t_offset)
    if isinstance(a, np.ndarray) and isinstance(b, np.ndarray):
        if a.shape != b.shape:
            return [f"shape: S {a.shape}, SEC {b.shape}"]
        # As nested lists, or as the scalar a 0-d array holds, each compared as its kind.
        return _value_diffs(a.tolist(), b.tolist(), rtol, atol)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            return [f"length: S {len(a)}, SEC {len(b)}"]
        return [f"[{i}] {line}" for i, (x, y) in enumerate(zip(a, b))
                for line in _value_diffs(x, y, rtol, atol)]
    if isinstance(a, Mapping) and isinstance(b, Mapping):
        lines = []
        only_s = [k for k in a if k not in b]
        only_sec = [k for k in b if k not in a]
        if only_s:
            lines.append(f"keys only in S: {_few(only_s, repr)}")
        if only_sec:
            lines.append(f"keys only in SEC: {_few(only_sec, repr)}")
        return lines + [f"[{k!r}] {line}" for k in a if k in b
                        for line in _value_diffs(a[k], b[k], rtol, atol)]
    if isinstance(a, (set, frozenset)) and isinstance(b, (set, frozenset)):
        return [] if a == b else [f"S {a!r}, SEC {b!r}"]
    if _known(a) and _known(b):
        return [f"S {_typed(a)}, SEC {_typed(b)}"]
    return [f"uncomparable: S {type(a).__name__}, SEC {type(b).__name__}"]


_KNOWN_KINDS = (str, pathlib.PurePath, pd.DataFrame, pd.Series, np.ndarray, list, tuple,
                Mapping, set, frozenset)


def _known(x):
    """Whether :func:`_value_diffs` knows how to compare a value of this kind."""
    return x is None or _is_bool(x) or _is_number(x) or isinstance(x, _KNOWN_KINDS)


def _frame_end(space):
    """S's ``proj_len()``, the exclusive end of its frame, or ``None`` if it has none.

    Every model's ``Projection`` has the cell, and a ``Data`` Space or a synthetic one need
    not.  It is read, never compared here: a comparison may exempt it, as the splice does.
    """
    cells = space.cells
    if "proj_len" not in cells or cells["proj_len"].parameters:
        return None
    return cells["proj_len"]()


def _is_month(x):
    return isinstance(x, numbers.Integral) and not _is_bool(x)


def _twin_lines(s_proj, sec_proj, exempt, arg_map, t_offset, rtol, atol, codes=None):
    """Every mismatch line, lazily, so :func:`twin_mismatches` can stop at its limit."""
    sec_cells = sec_proj.cells
    end = _frame_end(s_proj)
    for name in list(s_proj.cells):
        if name in exempt:
            continue
        if name not in sec_cells:
            yield (f"{name}: a cell of S that SEC lacks; a cell SEC drops by design is "
                   f"named in the spec's exempt, with its reason")
            continue
        s_cells, cells = s_proj.cells[name], sec_cells[name]
        n_params = len(s_cells.parameters)
        s_t_pos = s_cells.parameters.index("t") if "t" in s_cells.parameters else None
        params = cells.parameters
        t_pos = params.index("t") if "t" in params else None
        for key in list(s_cells.keys()):
            args = _args(key, n_params)
            if (end is not None and s_t_pos is not None and s_t_pos < len(args)
                    and _is_month(args[s_t_pos]) and args[s_t_pos] >= end):
                continue                        # read ahead of S's frame: not compared
            expected = s_cells(*args)           # a cached key: the cache, not a new value
            sec_args = args if arg_map is None else arg_map(name, args)
            if sec_args is None:
                continue
            sec_args = tuple(codes.get(a, a) if codes and isinstance(a, str) else a
                             for a in sec_args)
            if t_pos is not None and t_pos < len(sec_args):
                t = sec_args[t_pos]
                if _is_month(t):
                    t = int(t) - t_offset
                    if t < 0:
                        continue
                    sec_args = sec_args[:t_pos] + (t,) + sec_args[t_pos + 1:]
            label = _call(name, args)
            if sec_args != args:
                label += f" [SEC {_call(name, sec_args)}]"
            try:
                actual = cells(*sec_args)
            except Exception as err:            # reported, so the sweep goes on
                yield f"{label}: SEC raised {_error_text(err)}"
                continue
            if (codes and isinstance(expected, str) and expected in codes
                    and _is_month(actual)):
                code = codes[expected]          # S's label against SEC's code (R10)
                for line in _value_diffs(code, actual, rtol, atol, t_offset):
                    yield f"{label}: S {expected!r} is code {code}; {line}"
                continue
            for line in _value_diffs(expected, actual, rtol, atol, t_offset):
                yield f"{label}: {line}"


def twin_mismatches(s_proj, sec_proj, *, exempt=TWIN_EXEMPT_DEFAULT, arg_map=None,
                    t_offset=0, rtol=1e-9, atol=1e-9, limit=50, codes=None):
    """Where the SEC model differs from its S twin, cell by cell: T1 (§5.2).

    For every cells name of the S Space not in ``exempt``, and for every argument tuple the
    S cells has cached inside S's frame, the SEC cells is evaluated at the same arguments
    and its value compared with the value S cached.  So the S Space must be swept first
    (:func:`sweep`), and what the sweep reached inside the frame is what is compared.  The
    S cache is read, never re-evaluated.  Through this, the S goldens are asserted on the
    SEC model too, with no number restated, wherever they sit on a cells the sweep
    reaches: ``result_cf()``, and intermediate cells such as MYGA's surrender trace.  An S
    cells the SEC Space lacks is reported, one line for the cells, rather than left out of
    the comparison: a cells renamed or dropped would otherwise take its goldens with it
    without a word.  One the SEC model drops by design is named in ``exempt``, with its
    reason, as any other exemption is.

    Only S's own frame is compared.  Where S has a ``proj_len()`` cell, as every model's
    ``Projection`` does, a key whose S ``t`` is at or past it is skipped.  S evaluates such
    a month only when a formula reads ahead of its frame, as ``Term_US_S.jump_ratio()``
    reads ``premium_pp_ann(12n)`` on a point whose cover ends with the level period, or
    ``conv_rate`` reads ``conv_elig(t + 12)`` near expiry, and it answers from its tables
    as though cover went on, where an SEC model answers that the month is outside cover
    (R1).  S's frame ends where cover ends, on either clock, and :func:`frame_mismatches`
    holds the two frames' ends together.

    ``s_proj`` and ``sec_proj`` are usually ItemSpaces, ``Projection[1]`` of each model, but
    any two Spaces work, ``Data`` against ``Data`` included.

    The arguments are mapped before the SEC call.  ``arg_map(name, args)`` returns SEC's
    arguments for S's (the default is the identity); returning ``None`` skips that key.
    Then, with ``codes``, :func:`codes` of the SEC Space, each string argument that names
    a code is passed as that code: S's ``pols_if_at(t, "BEF_DECR")`` is SEC's
    ``pols_if_at(t, BEF_DECR)`` (R9).  And a string S returned that names a code is
    compared with SEC's value as that code, where SEC returned an int: S's ``"LEVEL"``
    against SEC's ``LEVEL`` (R10).  A string SEC still returns, such as a label accessor's
    ``"M"``, is compared as a string.  Then the argument named ``t``, if the SEC cells has
    one, moves to SEC's clock: SEC month ``t`` is S month ``t + t_offset``, as in
    :func:`frame_mismatches`, so the SEC cells is called at S's ``t - t_offset``, and a
    row passes its ``source_mth`` (``d`` for a row derived from S month ``d``; see the
    module docstring).  A key whose SEC ``t`` falls below 0 is
    skipped: no month precedes the valuation date, and R1 forbids evaluating one.  Under an
    offset a ``t``-indexed Series or DataFrame, such as ``result_cf()``, is relabelled the
    same way before it is compared.  Only the
    parameter named ``t`` moves.  Another that holds a month, such as the creation month
    ``m`` of ``IUL_US_S``'s ``seg_bal_pp(t, m)``, which ``IUL_US_SEC`` keys by slot,
    moves through ``arg_map``.

    Values compare by kind (:func:`_value_diffs`): numbers with ``rtol`` and ``atol``,
    symmetrically; bools and strings exactly; pandas values on their shared labels, with
    any label or column found on one side only reported too; containers element by
    element; anything else as *uncomparable*.  An exception the SEC cells raises is
    reported, not propagated, so one broken cells does not hide the rest.

    Returns readable lines, in cells and cache order, empty when the twins agree:
    ``"expenses(0): S 302.5, SEC 302.5833333333333, diff +0.0833"``.  At most ``limit``
    are returned.  When more were found, the scan stops there, so a model that differs
    everywhere fails fast, and the last line says so, unless ``limit`` is 1: then the one
    line is the first mismatch.
    """
    if limit < 1:
        raise ValueError(f"limit must be at least 1, not {limit}")
    found = []
    for line in _twin_lines(s_proj, sec_proj, exempt, arg_map, t_offset, rtol, atol,
                            codes):
        found.append(line)
        if len(found) > limit:
            break
    if len(found) > limit:
        found = found[:limit]
        if limit > 1:
            found[-1] = (f"(more than {limit - 1} mismatches; the scan stopped, and the "
                         f"rest are not listed)")
    return found


def frame_mismatches(s_df, sec_df, *, t_offset=0, columns=None, rtol=1e-9, atol=1e-9):
    """Where two ``result_cf()`` frames differ, SEC row ``t`` being S row ``t + t_offset``.

    The splice (T2) and future new business (T3) compare whole frames on an offset: a row
    derived from S month ``d`` reproduces S from ``d`` on, so its row ``t`` is S's row
    ``t + d``, and ``t_offset=d``.  That is the direction of ``source_mth``, and the one
    :func:`twin_mismatches` takes too, so a test passes a row's ``source_mth`` to both.

    The comparison runs over ``columns``, or by default every column both frames hold, and
    over the shared ``t`` range: from the later first row to the earlier last row, on SEC's
    labels.  Rows before that range are not compared, because they are the part one side
    does not project by design: S's months before the splice, or the pre-issue zeros of a
    future point.  The two frames' *ends* have no such excuse.  Each runs to the end of
    cover, which is one instant on both clocks: S's last row ``L - 1`` is SEC's ``L - 1 -
    d`` for a row derived at ``d``, and ``L - 1 + k`` for one issued ``k`` months late.  So
    frames that end apart are reported, as an SEC ``proj_len()`` that is wrong, even though
    the rows they share agree.  So is a row *inside* the range that one frame lacks, an
    empty range, an explicitly named column either frame lacks, or a comparison left with
    no column at all: a comparison that compares less than the whole splice cannot pass.
    To compare part of a frame, cut both frames to it.

    Returns one line per column that differs, with the count, the first differing row and
    the largest gap, after any line about the frames' shape; empty when the frames agree.
    """
    s_view = s_df.copy(deep=False)
    s_view.index = s_df.index - t_offset
    lines = []
    if columns is None:
        columns = [c for c in s_df.columns if c in sec_df.columns]
    else:
        columns = list(columns)
        for side, df in (("S", s_df), ("SEC", sec_df)):
            missing = [c for c in columns if c not in df.columns]
            if missing:
                lines.append(f"columns missing from {side}: {missing}")
        columns = [c for c in columns if c in s_df.columns and c in sec_df.columns]
    if not columns:
        return lines + ["no column to compare"]
    if not len(s_view) or not len(sec_df):
        return lines + [f"no rows to compare: S has {len(s_df)}, SEC {len(sec_df)}"]
    lo = max(s_view.index.min(), sec_df.index.min())
    hi = min(s_view.index.max(), sec_df.index.max())
    if lo > hi:
        return lines + [
            f"no shared rows: S rows {s_df.index.min()}..{s_df.index.max()} are SEC "
            f"t = {s_view.index.min()}..{s_view.index.max()}, and SEC has "
            f"t = {sec_df.index.min()}..{sec_df.index.max()}"]

    def show(t):
        t = _py(t)
        return f"t={t} (S t={t + t_offset})" if t_offset else f"t={t}"

    if s_view.index.max() != sec_df.index.max():
        lines.append(f"the frames end apart: S ends at {show(s_view.index.max())}, SEC at "
                     f"t={_py(sec_df.index.max())}")
    a = s_view[(s_view.index >= lo) & (s_view.index <= hi)]
    b = sec_df[(sec_df.index >= lo) & (sec_df.index <= hi)]
    for side, mine, other in (("S", a, b), ("SEC", b, a)):
        gaps = mine.index.difference(other.index, sort=False)
        if len(gaps):
            lines.append(f"{len(gaps)} rows inside the shared range only in {side}: "
                         f"{_few(gaps, show)}")
    shared = a.index.intersection(b.index, sort=False)
    for c in columns:
        text = _column_summary(a.loc[shared, c], b.loc[shared, c], rtol, atol, show)
        if text:
            lines.append(f"column {c!r}: {text}")
    return lines


# ---------------------------------------------------------------------------
# Writing CSV -- deterministic, and exact for the models' own reader


def _default_reads(texts):
    """The doubles ``pd.read_csv``'s default parser makes of some float texts.

    The models read every input with a plain ``pd.read_csv(path, index_col=...)``, the C
    parser at its default ``float_precision``, so this is the reading that matters.
    """
    if not texts:
        return []
    buf = io.StringIO("v\n" + "\n".join(texts) + "\n")
    return pd.read_csv(buf, dtype={"v": "float64"})["v"].tolist()


def _candidates(v):
    """17-digit texts near ``v`` that a correctly rounding parser reads as ``v``.

    The nearest first.  Each keeps all 17 digits and no leading zero, so pandas' parser,
    which counts at most 17 digits, leading zeros included, sees every one of them: fixed
    notation from 1 up to 1e16, scientific otherwise.  Which of them the default parser
    also reads as ``v`` is for :func:`_float_texts` to find out.
    """
    sign = "-" if v < 0 else ""
    mantissa, exponent = f"{abs(v):.16e}".split("e")
    n0, e10 = int(mantissa.replace(".", "")), int(exponent)
    out = []
    for j in sorted(range(-12, 13), key=lambda j: (abs(j), j)):
        digits = str(n0 + j)
        if len(digits) != 17:
            continue
        if 0 <= e10 < 16:
            body = digits[:e10 + 1] + "." + digits[e10 + 1:]
        else:
            body = f"{digits[0]}.{digits[1:]}e{e10:+03d}"
        if float(sign + body) == v:
            out.append(sign + body)
    return out


def _float_texts(values):
    """The text written for each float: exact for the models' reader wherever possible.

    The shortest ``repr`` where pandas' default parser reads it back exactly, which covers
    every value that came from a short decimal.  Otherwise the nearest 17-digit text that
    both that parser and a correctly rounding one read as the same double, found by
    asking pandas.  Where none exists, whichever of these correctly rounded texts the
    default parser reads closest.  That is rarely the ``repr``: a fixed-notation ``repr``
    such as ``0.00012345678901234567`` spends four of pandas' 17 digits on leading zeros,
    and reads thousands of ulps off, where its 17-digit scientific form reads within a
    few.
    """
    values = [float(v) for v in values]
    texts = [repr(v) for v in values]
    probe = [i for i, v in enumerate(values) if math.isfinite(v) and v != 0.0]
    first = dict(zip(probe, _default_reads([texts[i] for i in probe])))
    misread = [i for i in probe if first[i] != values[i]]
    if misread:
        options = {i: _candidates(values[i]) for i in misread}
        reads = iter(_default_reads([c for i in misread for c in options[i]]))
        for i in misread:
            v = values[i]
            read = [(texts[i], first[i])] + [(c, next(reads)) for c in options[i]]
            exact = [c for c, r in read[1:] if r == v]
            texts[i] = exact[0] if exact else min(read, key=lambda cr: abs(cr[1] - v))[0]
    return texts


def _csv_text(df):
    """The CSV text of ``df``, exactly as every file this module writes is written.

    The index is written as leading columns when it is named, as a table the models read
    with ``index_col="point_id"`` is, and left out when it is a default, unnamed one.  The
    rest is the house's CSV dialect: a header, ``\\n`` line ends, a blank for a missing
    value, ``True`` and ``False``, integers as integers, and floats from
    :func:`_float_texts`.
    """
    frame = df.reset_index() if any(n is not None for n in df.index.names) else df
    cells = frame.to_numpy(dtype=object)
    rows = [["" for _ in range(cells.shape[1])] for _ in range(cells.shape[0])]
    floats = []
    for i, j in itertools.product(range(cells.shape[0]), range(cells.shape[1])):
        v = cells[i, j]
        if v is None or v is pd.NA or v is pd.NaT:
            continue
        if _is_bool(v):
            rows[i][j] = "True" if v else "False"
        elif isinstance(v, numbers.Integral):
            rows[i][j] = str(int(v))
        elif isinstance(v, numbers.Real):
            if v == v:                          # a NaN stays blank
                floats.append((i, j))
        else:
            rows[i][j] = str(v)
    for (i, j), text in zip(floats, _float_texts([cells[i, j] for i, j in floats])):
        rows[i][j] = text
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([str(c) for c in frame.columns])
    writer.writerows(rows)
    return buf.getvalue()


def _write_csv(df, path):
    """Write ``df`` as :func:`_csv_text` renders it, byte for byte on every platform."""
    pathlib.Path(path).write_bytes(_csv_text(df).encode("utf-8"))


# ---------------------------------------------------------------------------
# T2 and T3 -- the splice harness


def temp_inputs(tmp_dir, model_dir, *, model_points=None,
                model_point_file="model_point_table.csv", edits=None):
    """Copy a model and its inputs into ``tmp_dir``, with changes; return the model folder.

    The uslib layout puts a model's inputs beside it, as CSVs in the model folder's parent,
    and ``Data.input_dir()`` resolves to wherever the model was read from.  So a model read
    from a temporary folder reads that folder's CSVs, and a test can project against
    changed inputs without touching the tree.  The splice (T2) needs exactly that: extra
    model points opened with S's state at ``d``, and valuation-clock inputs shifted by
    ``d`` (:func:`shift_months`).

    The model folder is copied without ``__pycache__``, and every CSV in its parent
    directory beside it, byte for byte.  Then:

    ``model_points``
        a DataFrame written over ``model_point_file`` (which may be new: an SEC test can
        write an SEC table that is not committed yet).  Index it by ``point_id``, as the
        models' readers do, or give ``point_id`` as a column on a default index; a named
        index is written as columns, a default one is left out.
    ``edits``
        ``{filename: DataFrame}`` written over that file, or ``{filename: callable}``,
        which receives the file as ``pd.read_csv(path)`` reads it, a plain table on a
        default index, and returns the table to write.  An edit must name a file the copy
        holds, so a misspelt name raises instead of writing a file no model reads.  Edits
        apply after ``model_points``.

    What is written comes back as the models read it.  The writer chooses float texts that
    pandas' default parser reads as the same double wherever that parser can produce it,
    and within two ulps where it cannot, which for a computed count just below 1 is about
    one value in six (module docstring).  It writes integers, bools, blanks and strings as
    plain text, which reads back as itself.  The one exception is a string pandas takes for
    a missing value, such as ``NA`` or the empty string, which it takes for one in any CSV.
    A file that is not written is a byte copy.

    Returns the copied model folder, ready for ``mx.read_model``.  modelx keeps models in
    one registry, so read it under a name of its own, and close it.
    """
    tmp_dir, model_dir = pathlib.Path(tmp_dir), pathlib.Path(model_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    dest = tmp_dir / model_dir.name
    shutil.copytree(model_dir, dest, ignore=shutil.ignore_patterns("__pycache__"),
                    dirs_exist_ok=True)
    for csv_path in sorted(model_dir.parent.glob("*.csv")):
        if csv_path.is_file():
            shutil.copy2(csv_path, tmp_dir / csv_path.name)
    if model_points is not None:
        _write_csv(model_points, tmp_dir / model_point_file)
    for name, edit in (edits or {}).items():
        path = tmp_dir / name
        if not path.is_file():
            raise FileNotFoundError(
                f"edits names {name!r}, but the copy of {model_dir.parent} holds no such "
                f"file")
        frame = edit(pd.read_csv(path)) if callable(edit) else edit
        if not isinstance(frame, pd.DataFrame):
            raise TypeError(f"the edit for {name!r} produced a "
                            f"{type(frame).__name__}, not a DataFrame")
        _write_csv(frame, path)
    return dest


def shift_months(df, month_col, d, *, by=(), step=True):
    """Re-base a month-keyed table for a point whose SEC ``t = 0`` is S month ``d``.

    S reads such a table at its own month ``m``; the SEC point reads it at ``t = m - d``.
    So rows at months ``m >= d`` move to ``m - d``.  What happens to the rows before ``d``
    depends on how the model reads the table, and there are two readings.

    ``step=True``, a step function
        The row in force at ``t`` is the last one at or before ``t``: a rate or return
        scenario declared from a month on, a step-filled schedule.  Then the row in force at
        month ``d`` must survive the cut, or the re-based table holds nothing in force from
        month 0 up to its next row.  So where no row sits at exactly ``d``, the last rows
        before ``d`` become month 0.  "Rows", because several share that month when the
        table has another key not named in ``by``, and all of them were in force.  That
        holds only while those keys step on the same months: "a row at exactly ``d``" is
        asked of the whole group, so a scenario with a row at ``d`` would cost another
        scenario, which has none there, its row in force.  A key that steps on months of
        its own is named in ``by``.
    ``step=False``, exact months
        A row applies in its own month only: a transaction schedule, a premium or a
        withdrawal at month ``m``.  Rows before ``d`` have already happened, and their
        effect is in the opening state, not the table, so they are dropped.

    ``by`` names grouping columns, such as a scenario id or a subaccount, whose rows are
    re-based separately, each with its own row in force.  The month column must be a
    column, not the index; rows keep their order and their index labels.

    A negative ``d`` re-bases for a future point issued ``-d`` months after the valuation
    date (T3): every row moves later by ``-d``, and months ``0 .. -d - 1`` are left without
    a row.  They are the point's pre-issue months, which no formula may read (D4), so a read
    there fails loudly rather than finding a value invented for it.
    """
    by = [by] if isinstance(by, str) else list(by)
    months = df[month_col]
    if months.isna().any():
        raise ValueError(f"{month_col!r} has a blank month; a month-keyed table cannot "
                         f"be re-based around one")
    m = months.to_numpy()
    keep = m >= d
    new = m - d
    if step:
        groups = (df.groupby(by, sort=False, dropna=False).indices.values() if by
                  else [np.arange(len(df))])
        for positions in groups:
            mine = m[positions]
            if (mine == d).any():
                continue
            before = positions[mine < d]
            if len(before):
                carried = before[m[before] == m[before].max()]
                keep[carried] = True
                new[carried] = 0
    out = df.iloc[np.flatnonzero(keep)].copy()
    out[month_col] = new[keep]
    return out


# ---------------------------------------------------------------------------
# T6 -- the generated SEC inputs


# The columns the generator writes, and only the generator: neither an S table nor a spec's
# state may supply them.  ``duration_mth`` is the twin's, from ``duration_of``, moved on by
# ``d - source_mth`` for a derived row and set to ``-k`` for a future one.  ``provenance``
# is S's on a twin and composed from S's keys on the other rows (D8), so no extractor may
# write one either: that is the text ``CLAUDE.md`` holds to citing by key.  The three of
# GENERATED_COLUMNS are on every table, and SOURCE_REFS on a table whose spec has
# ``derived_refs`` alone (generated_columns).
GENERATED_COLUMNS = ("row_kind", "source_policy_id", "source_mth")
SOURCE_REFS = "source_refs"
_RESERVED = frozenset({"point_id", "policy_id", "duration_mth", "provenance",
                       *GENERATED_COLUMNS, SOURCE_REFS})


def _issued_at_valuation(row):
    """The default ``duration_of``: the S row is new business, issued at ``t = 0``."""
    return 0


def _reference_settings(refs):
    """``refs``, ``{reference: value}``, as a row of ``derived_refs`` is described: each
    name and its value, ``review_prem_shock 0.1, ci_trend 0.02``, in the spec's order."""
    return ", ".join(f"{name} {_py(value)!r}" for name, value in refs.items())


def generated_columns(spec):
    """The columns the generator writes to ``spec``'s table, in the order it writes them:
    :data:`GENERATED_COLUMNS`, then :data:`SOURCE_REFS` where the spec has
    ``derived_refs``.

    ``source_refs`` records, on each row read from S under References of its own, each
    Reference and its value, in the spec's order and as :func:`_reference_settings`
    describes them, ``review_prem_shock 0.1``; it is blank on every other row.  So such a
    row does not read in its table as a restatement at the shipped References.  No model
    reads it, and an in-force extract needs it no more than the other three.  A spec
    without ``derived_refs`` has no such row, and its table no such column.
    """
    return GENERATED_COLUMNS + ((SOURCE_REFS,) if spec.derived_refs else ())


@dataclasses.dataclass(frozen=True)
class SecSpec:
    """How one product's SEC model point table and its companions derive from S (D6, D8).

    The SEC table has three kinds of row, all generated, none typed (D8), and each row says
    which it is in ``row_kind``:

    ``"twin"``
        every S row, under its own ``point_id`` and ``policy_id``.  A new-business twin is
        what T1 compares; the twin of an S row already in force is a splice case.
    ``"derived"``
        an S row restated in force at S month ``d``, opened with S's own state there, from
        S as it ships or, for a row of ``derived_refs``, from S run under References of the
        row's own.  T2 projects it against S from ``d`` on.
    ``"future"``
        an S new-business row issued ``k`` months after the valuation date (D4), T3's case.

    Every row carries ``policy_count``, ``duration_mth`` (months in force at ``t = 0``,
    negative for future new business), ``row_kind``, ``source_policy_id`` (the S policy it
    comes from) and ``source_mth``, where SEC ``t`` is S ``t + source_mth``; and the table
    of a spec with ``derived_refs`` carries ``source_refs`` too, the References a row was
    read under, blank where they are S's own (:func:`generated_columns`).

    Fields:

    ``twin``
        the S model's name, as registered in ``kr_registry.MODELS``.
    ``column_map``
        S column to SEC column, merged over the default ``{"pols_if_init":
        "policy_count"}`` (D5).  ``None`` drops a column whose meaning an SEC column takes
        over, such as ``Term_US_S``'s ``duration_inforce``, a count of years that
        ``duration_mth`` replaces (D6).  ``point_id`` and ``policy_id`` are never renamed.
    ``duration_of``
        S row (a Series, S column names, named by its ``point_id``) to its twin's
        ``duration_mth``: ``12 * row["duration_inforce"]`` on WholeLife,
        ``row["duration_mth"]`` on UL.  The default says every S row is new business.
    ``derived``
        ``(S point_id, d)`` pairs, in the order the rows are written.
    ``derived_refs``
        ``{(S point_id, d): {reference: value}}``, more derived rows, written after every
        other row in the spec's order, each restated from S run under References of its
        own: for a history S reaches only under another assumption, such as a review
        change that has moved premiums where S ships it at 0.  Each row is the one
        ``derived`` would make of its pair had S shipped those References, which are set on
        S's ``Projection`` while the row is read and restored after it.  Its
        ``source_refs``, a column the table of such a spec alone carries, names each
        Reference and its value, and so does its ``provenance``, where the S table has
        one.  A pair may not be one of ``derived``'s, whose row would take its
        ``policy_id``; and a name must be one of the References of S's ``Projection``.
        Each companion's rows for such a row are built under the row's References too,
        from the row alone (:func:`build_sec_table`), so that a companion holds the state
        of the run its row was read from; its builder must then be row-local, writing rows
        keyed by the ``point_id`` of the rows it is given and no others, which
        :func:`build_sec_table` checks.  Empty by default.
    ``future``
        ``(S point_id, k)`` pairs; each S point must be new business.
    ``state``
        SEC column to ``callable(s_proj, d)``, the opening-state extractors of D6, for the
        derived rows.  Each returns the value S carries into month ``d``, before any
        month-``d`` event.  ``policy_count`` may be among them: its default,
        ``s_proj.pols_if(d)``, is the wrong count for SPIA, whose ``pols_if`` is a closing
        measure (D5).  The columns the generator owns may not: the two ids,
        ``duration_mth``, ``provenance`` and the four it adds, ``row_kind``,
        ``source_policy_id``, ``source_mth`` and ``source_refs``.
    ``twin_state``
        SEC column to ``callable(s_proj, d)`` for the twin rows, called with ``d`` the
        twin's ``source_mth``: the opening state S itself assumes, so the twin reproduces S.
        UL is the use: S restarts ``cum_prem`` at 0 on its in-force point 3, so that
        point's twin opens with ``cum_prem_init = 0``.  A future row copies its twin's
        values, but for those ``future_state`` sets.  A state column with no
        ``twin_state`` entry is blank on the twins.  And a
        ``twin_state`` column with no ``state`` entry is copied to the derived rows from
        their twin, which is right only for a quantity fixed at issue (a locked rate, a
        solved premium: D6); anything that moves after issue needs a ``state`` entry.
    ``exempt``
        extra cells T1 skips, beyond :data:`TWIN_EXEMPT_DEFAULT`, each for a stated reason,
        an S cell the SEC model drops or renames among them.
    ``twin_arg_map``
        ``callable(name, args)``, or ``None``: the ``arg_map`` T1 passes to
        :func:`twin_mismatches`, for an SEC cell that takes S's arguments otherwise than
        by :func:`codes`, which maps S's strings alone.  At stage ``"EC"``: S's ``None``
        for a total, where SEC's cell takes a code for it, ``claims(t, None)`` as
        ``claims(t, "ALL")``, which ``codes`` then maps (R12); or S's ``(t, m)`` keys
        re-keyed by slot, ``(t, t - m)`` (R15).  ``None``, the default, leaves S's
        arguments as they are.
    ``future_state``
        SEC column to ``callable(s_proj, k)`` for the future rows: S point ``p``'s
        projection and the months ``k`` after the valuation date the row is issued.  A
        future row copies its twin's values, but for these.  FIA is the use: a future
        row's scenario is a copy of S's moved ``k`` months later, ``{id}-F{k}``, which its
        twin's id cannot name.  A column S lacks, and neither ``state`` nor
        ``twin_state`` sets, is blank on the twins and the derived rows.  It may not set
        ``policy_count``, or any column the generator owns.
    ``model_state``
        ``callable(s_model)``, or ``None``: more state columns, whose names the S model's
        inputs give, as SEC column to ``callable(s_proj, d)``.  It is called as the table
        is built, with the S model the generator reads, and each column it gives is set
        on the twins at their ``source_mth`` and on the derived rows at ``d``, as
        ``twin_state`` and ``state`` set theirs, a future row copying its twin's.  Its
        columns come before ``twin_state``'s.  VA is the use: a subaccount value for each
        subaccount S's fund table holds, so that a fund table given a subaccount gives
        the table its column.  It may not set ``policy_count``, a column the generator
        owns, or one ``state`` or ``twin_state`` sets, which is checked as it is called.
    ``companions``
        companion filename to ``callable(s_model, table)``, which builds that file from the
        S model and the finished SEC table (a copy, free to modify): DIA's premium schedule,
        FIA's rate scenarios and RILA's market scenarios re-based to each row, and VA's
        two re-based scenarios (D8).
    ``model_point_file``
        the SEC table's own filename.
    ``c4_also``
        ``callable(proj)``, or ``None``: what C4 compares of a point beyond its full sweep,
        the ``also`` :func:`compiled_mismatches` takes, which the conventions' C4 on the
        committed points passes it (:func:`spec_c4_also`).  The sweep reaches a cell of a
        code only at the codes some swept cell asks of it, so a product whose sweep leaves
        a code unasked, such as a count at the end of the month that no formula reads,
        calls it here, at every month of the frame and the month after it; and its module
        passes the same to its own comparisons.  It is called on a modelx point whose
        ``proj_len()`` has not raised, and must not raise.  ``None``, the default, adds
        nothing.

    Every file the spec writes ends ``_sec.csv``, which is checked here.  The SEC model
    shares its directory with the S model's inputs, and the suffix is what guarantees the
    generator can never write over one of them (D8: "never into the shared S inputs").
    And no companion may take the table's own name, which would silently replace the
    table with the companion.
    """
    twin: str
    column_map: Mapping[str, str | None] = dataclasses.field(default_factory=dict)
    duration_of: Callable[[pd.Series], int] = _issued_at_valuation
    derived: tuple[tuple[int, int], ...] = ()
    future: tuple[tuple[int, int], ...] = ()
    state: Mapping[str, Callable] = dataclasses.field(default_factory=dict)
    twin_state: Mapping[str, Callable] = dataclasses.field(default_factory=dict)
    exempt: frozenset[str] = frozenset()
    companions: Mapping[str, Callable] = dataclasses.field(default_factory=dict)
    model_point_file: str = "model_point_table_sec.csv"
    twin_arg_map: Callable | None = None
    future_state: Mapping[str, Callable] = dataclasses.field(default_factory=dict)
    model_state: Callable | None = None
    derived_refs: Mapping[tuple[int, int], Mapping[str, object]] = dataclasses.field(
        default_factory=dict)
    c4_also: Callable | None = None

    def __post_init__(self):
        if self.c4_also is not None and not callable(self.c4_also):
            raise TypeError(f"c4_also is {self.c4_also!r}: C4's also is a callable of one "
                            f"point, or None")
        for filename in (self.model_point_file, *self.companions):
            if not str(filename).endswith("_sec.csv"):
                raise ValueError(
                    f"{filename!r}: a generated SEC input is named *_sec.csv, so that it "
                    f"can never overwrite an S input in the same directory")
        if self.model_point_file in self.companions:
            raise ValueError(
                f"{self.model_point_file!r} is both the SEC table and a companion; the "
                f"companion would replace the table")
        for field_name, extractors, reserved in (
                ("state", self.state, _RESERVED),
                ("twin_state", self.twin_state, _RESERVED | {"policy_count"}),
                ("future_state", self.future_state, _RESERVED | {"policy_count"})):
            clash = sorted(set(extractors) & reserved)
            if clash:
                raise ValueError(
                    f"{field_name} may not set {clash}: the generator owns them")
        object.__setattr__(self, "derived",
                           tuple((int(p), int(d)) for p, d in self.derived))
        object.__setattr__(self, "future",
                           tuple((int(p), int(k)) for p, k in self.future))
        object.__setattr__(self, "exempt", frozenset(self.exempt))
        object.__setattr__(self, "derived_refs", {
            (int(p), int(d)): dict(refs) for (p, d), refs in self.derived_refs.items()})
        for (p, d), refs in self.derived_refs.items():
            if not refs:
                raise ValueError(f"derived_refs row ({p}, {d}) sets no Reference: a row "
                                 f"read from S at its own References is a derived row")
            if (p, d) in self.derived:
                raise ValueError(
                    f"derived_refs row ({p}, {d}), under {_reference_settings(refs)}, "
                    f"repeats derived row ({p}, {d}), read from S at its own References: "
                    f"the two would take one policy_id")


# >>> product specs: this library's own.  tools/check_sec_harness.py compares the rest.
#
# Each krlib SEC model's SecSpec, and the opening-state extractors it names, are entered
# here with the model's Phase 1 step (KRLIB-SEC-PLAN.md §7).  Everything outside this block
# is uslib's harness, held to uslib/tests/sec_support.py by tools/check_sec_harness.py
# (KRLIB-SEC-PLAN.md KR3).


def _term_premium_held(s, d):
    """``Term_KR_S``'s monthly premium of the 보험기간 under way entering month ``d``,
    where that term began before month ``d``; NaN, a blank cell, elsewhere.

    S prices every cycle from its tables and its References as they stand, so the premium
    of the term under way is S's ``premium_mth_pp(d)``, the same in every month of the
    term: one cycle on a 갱신형 point, the whole term on a 비갱신형 one.  The column is
    present only where the term began before month ``d`` (DIA's frozen-weight shape,
    KRLIB-SEC-PLAN.md §6.1): blank on new business, ``d = 0``, and in a cycle's first
    month, ``d`` a whole number of terms, ``12 n``, whose 갱신 is the restated row's month
    0's event, priced at its own valuation date's scale.
    """
    if d <= 0 or d % (12 * s.policy_term()) == 0:
        return float("nan")
    return s.premium_mth_pp(d)


# Term_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.1): what Term_KR_S carries into
# month d, before any month-d event and after month d - 1's reinstatements, each read as
# S's own formulas read it.  The premium of the term under way, where that term began
# before month d, history (_term_premium_held); and the share of the policies in force
# whose premium is waived, S's wop_waived_frac(d), which S holds 0 in a 갱신형 cycle's
# first month and from 납입완료 on.  At a twin's source_mth, 0, these are what S assumes at
# issue: no premium carried, nothing waived.  Term_KR_S has no selective lapsation, so no
# share of the issued cohort is read and none is carried.  The 부활 pool goes in a
# companion, built by _term_pool.
_TERM_STATE = {
    "premium_mth_pp_init": _term_premium_held,
    "wop_waived_frac_init": lambda s, d: s.wop_waived_frac(d),
}

_TERM_POOL = ("point_id", "lag", "lapse_pool_init")


def _term_claims_total(name, args):
    """``Term_KR_S``'s ``claims`` keys as ``Term_KR_SEC`` takes them at stage ``"EC"`` (R9,
    R12).

    S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for the total,
    which its ``net_cf`` does: SEC's code ``ALL``, so ``None`` is mapped to ``"ALL"``, which
    :func:`codes` then turns into the int, as it turns S's kinds and timings.  Every other
    key, and every other cell's arguments, pass as they are, SEC's own codes among them,
    where a comparison of two SEC models passes it SEC's keys.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    return args


def _term_pool(s_model, table):
    """``lapse_pool_sec.csv``: each in-force row's 부활 pool, vintage by vintage.

    For each row of the table in force, in the table's order, with the module on or off:
    one row for each of its last ``min(W, duration_mth)`` policy months, ``W`` S's
    ``reinstate_window``, 36 months.  ``lag`` ``k`` is S's month ``d - k``, ``d`` the
    row's ``source_mth``, and ``lapse_pool_init`` the lives of that month's lapses still in
    S's pool at the start of month ``d``, the valuation instant: S's ``pols_lapse(d - k)``
    after the ``k - 1`` months of reinstatement since, ``(1 - rho)^(k - 1)``, at S's own
    monthly ``reinstate_rate_eff()``, S's own product in S's order, the lives counted as S
    counts its policies, as ``policy_count`` is.  So the SEC row's pool at ``t``, the
    vintages still in the window, each carried on at ``(1 - rho)^t``, is S's at ``d + t``,
    and so are the window expiries it reads.  Measured at the instant, not at incidence: a
    reinstatement rate changed at the valuation date then reaches back over no month
    already run.  One column, where jplib's Term writes the same lives per policy issued
    beside it: no share of the issued cohort reads the pool here.  The lives are not taken
    per policy in force, so a row that counts no policy in force entering ``d``, every
    policy having died, lapsed or declined, carries the lapses it may yet take back, as S
    does (KRLIB-SEC-PLAN.md §6.1).  The future rows hold none, nor do the new-business
    twins.  ``point_id`` is the only key to a point.

    It reads only the S cells it needs, and releases nothing: the caller owns the S model,
    and one T6 passes in may be one it still compares against.
    """
    point_of = {pol: pid
                for pid, pol in s_model.Data.model_point_table()["policy_id"].items()}
    rows = []
    for row in table.to_dict("records"):
        if row["row_kind"] not in ("derived", "twin") or int(row["duration_mth"]) <= 0:
            continue
        s = s_model.Projection[point_of[row["source_policy_id"]]]
        d = int(row["source_mth"])
        rho = s.reinstate_rate_eff()
        for k in range(1, min(int(s.reinstate_window), int(row["duration_mth"])) + 1):
            lives = s.pols_lapse(d - k) * (1.0 - rho) ** (k - 1)
            rows.append({"point_id": row["point_id"], "lag": k, "lapse_pool_init": lives})
    return pd.DataFrame(rows, columns=list(_TERM_POOL))


# C4's also, each model's SecSpec c4_also (UKLIB-SEC-PLAN.md, M15; JPLIB-SEC-PLAN.md §0;
# KRLIB-SEC-PLAN.md §0).  full_sweep evaluates every cell without parameters and every
# cell of t alone, at every month of the frame and the month after it, but it reaches a
# cell of a code only at the codes some swept cell asks of it: no formula reads the count
# at AFT_DECR, the end of the month, outside the decrements' chain.  So each model's also
# asks every cell of a code at every code it takes, in every month of the frame and the
# month after it, on every row.  A model's spec gives its also with its E step, where the
# conventions ask every SEC model's spec for one; C4 passes it from the C step on, which
# compiles the model.  The codes are S's strings at stage "E" and the model's int
# References of the same names from "EC" (_code_of).


def _code_of(proj, label):
    """The argument that selects timing or kind ``label`` on ``proj``: the model's int
    Reference of that name where it has one, as at stage ``"EC"``, else the string, as at
    ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


# Term_KR_SEC's cells of a code: the count's five timings and the claims' five kinds and
# their total.  No formula reads the count at AFT_DECR outside cover, nor at BEF_LAPSE or
# BEF_DECLINE in the month after the frame and those before issue; the reports reach every
# kind, and net_cf the total, ALL, which S, and this model at stage "E", spell claims(t),
# its kind None, and which the C step made a code of its own (M2).
_TERM_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_DECLINE", "AFT_DECR"),
               "claims": ("DEATH", "ACC_DEATH", "ACCEL", "MATURITY", "LAPSE", "ALL")}


def _term_c4_also(proj):
    """What C4 compares of a ``Term_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_TERM_CODED` at every code it takes, in every month ``t = 0 .. proj_len()``,
    the count at ``AFT_DECR`` among them."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _TERM_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))


def _immediate_survival(s, d):
    """``Immediate_KR_S``'s survival of its annuitant to time ``d``, per contract: its
    ``lives_if(d)`` over its count, ``pols_if_init()``.

    S opens its survival at its count, so that ``lives_if`` is the count times the
    probability; the SEC column is the probability, which a point counting one contract,
    as every S point does, holds bit for bit, and a point counting two holds exactly,
    the count being a power of two (KRLIB-SEC-PLAN.md §6.10, *Decided* 7).
    """
    return s.lives_if(d) / s.pols_if_init()


def _immediate_persistency(s, d):
    """``Immediate_KR_S``'s persistency to time ``d``, per contract: its ``surr_if(d)`` over
    its count, as :func:`_immediate_survival` takes the survival."""
    return s.surr_if(d) / s.pols_if_init()


def _immediate_fund(s, d):
    """``Immediate_KR_S``'s 계약자적립액 entering month ``d``, before its crediting, where
    the contract is in payment, ``d > 0``; NaN, a blank cell, at inception, where the fund
    opens at the issue value, which the SEC model computes (``av_pp_issue``)."""
    if d <= 0:
        return float("nan")
    return s.av_pp(d)


def _immediate_struck(s, d):
    """``Immediate_KR_S``'s 연금월액 on the 종신연금형 where the contract is in payment,
    ``d > 0``: the annuity it struck at commencement, level since, which S recomputes from
    today's tables.  NaN, a blank cell, at inception, whose strike is its own month's event,
    and on the other two shapes, which re-strike from the fund every month (DIA's
    frozen-weight shape, KRLIB-SEC-PLAN.md §6.10)."""
    if d <= 0 or s.shape() != "life":
        return float("nan")
    return s.annuity_pp(d)


# Immediate_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.10): what Immediate_KR_S
# carries into month d, per contract, before the month's crediting, annuity and decrements,
# each read as S's own formulas read it.  The annuitant's survival and the contract's
# persistency, S's lives_if(d) and surr_if(d) over its count; the 계약자적립액, S's
# av_pp(d); and on the 종신연금형 the 연금월액 struck at commencement, S's annuity_pp(d).
# At a twin's source_mth, 0, these are the state at inception: survival and persistency 1,
# and the two amounts blank, each its inception's event in the SEC model.  The count is
# S's pols_if_init, the contracts the point stands for, and not S's pols_if, which is the
# probability that an obligation remains, on the count (D5).
_IMMEDIATE_STATE = {
    "lives_if_init": _immediate_survival,
    "surr_if_init": _immediate_persistency,
    "av_pp_init": _immediate_fund,
    "annuity_pp_init": _immediate_struck,
}

# Immediate_KR_SEC's cells of a code: the count's two timings and the claims' three kinds.
# No formula reads the count at either timing in the month after the frame, nor the claims
# of a kind there.
_IMMEDIATE_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR"),
                    "claims": ("DEATH", "LAPSE", "MATURITY")}


def _immediate_c4_also(proj):
    """What C4 compares of an ``Immediate_KR_SEC`` point beyond its full sweep: every cell
    of :data:`_IMMEDIATE_CODED` at every code it takes, in every month ``t = 0 ..
    proj_len()``."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _IMMEDIATE_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))


def _medical_year_held(d):
    """The policy year in force entering ``Medical_KR_S``'s month ``d``, the year of month
    ``d - 1``, whose renewal ledger a row restated at ``d`` carries; 0 at ``d = 0``, where
    no year is in force."""
    return (d - 1) // 12 + 1 if d > 0 else 0


def _medical_ledger(cell, *args):
    """An extractor of ``Medical_KR_S``'s ``cell`` at the policy year in force entering
    month ``d`` (:func:`_medical_year_held`), with ``args`` after the year; NaN, a blank
    cell, at ``d = 0``, a point not yet in force carrying no opening state."""
    def extract(s, d):
        if d <= 0:
            return float("nan")
        return s.cells[cell](_medical_year_held(d), *args)
    return extract


def _medical_rated_claim(s, d):
    """``Medical_KR_S``'s rated 비급여 claim of the policy year that closed at month ``d``,
    ``claims_np_rated_pp(d / 12)``, where ``d`` is a whole number of years above 0, the
    renewal at ``d`` drawing its band mix from it; NaN, a blank cell, elsewhere, where no
    formula reads it."""
    if d <= 0 or d % 12 != 0:
        return float("nan")
    return s.claims_np_rated_pp(d // 12)


def _medical_gross_held(s, d):
    """``Medical_KR_S``'s office premium a month of the policy year under way at month
    ``d``, ``prem_gross_mth(d // 12 + 1)``, where that year began before month ``d``, ``d``
    above 0 and not a whole number of years; NaN, a blank cell, elsewhere, where the year at
    ``d``, if any, is renewed at ``d`` and priced at its own valuation date's References."""
    if d <= 0 or d % 12 == 0:
        return float("nan")
    return s.prem_gross_mth(d // 12 + 1)


# Medical_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.4): what Medical_KR_S carries
# into month d, before any month-d event and after month d - 1's renewal decline, each read
# as S's own formulas read it.  All of the contract's memory is in its premium, every
# limit resetting at the anniversary, so the state is the renewal ledger of the policy year
# in force entering month d, the year of month d - 1 (_medical_year_held): its two
# 기준보험료, prem_ge_base and prem_np_base; its five 요율 상대도 band shares; and its 무사고
# share, noclaim_share, each S's value of that year (_medical_ledger).  Then, where read:
# on a row restated on an anniversary, d a whole number of years, whose renewal at t = 0
# draws its band mix from the year just ended, that year's rated 비급여 claim,
# claims_np_rated_pp (_medical_rated_claim); and on a row restated mid-year, the office
# premium of the year under way, prem_gross_mth, fixed at its renewal (_medical_gross_held,
# §6.4, *Decided* 2).  At a twin's source_mth, 0, every column is blank: a policy not yet
# in force has no year in force, and its year-keyed recursions open at issue, on the issue
# premium.  No companion: every state is a scalar, and the band mix is five columns
# (*Decided* 7).
_MEDICAL_STATE = {
    "prem_ge_base_init": _medical_ledger("prem_ge_base"),
    "prem_np_base_init": _medical_ledger("prem_np_base"),
    "band_share_1_init": _medical_ledger("band_share", 1),
    "band_share_2_init": _medical_ledger("band_share", 2),
    "band_share_3_init": _medical_ledger("band_share", 3),
    "band_share_4_init": _medical_ledger("band_share", 4),
    "band_share_5_init": _medical_ledger("band_share", 5),
    "noclaim_share_init": _medical_ledger("noclaim_share"),
    "claims_np_rated_init": _medical_rated_claim,
    "prem_gross_mth_init": _medical_gross_held,
}


# Medical_KR_SEC's cells of a code: the count's six timings and the claims' five kinds and
# their total.  No formula reads the count at AFT_DECR in the frame's last month or outside
# cover, nor at BEF_LAPSE, BEF_SUSPEND or BEF_RENEWAL outside cover; the reports reach
# every kind, and net_cf the total, ALL, which S, and this model at stage "E", spell
# claims(t), its kind None, and which the C step made a code of its own (M10).
_MEDICAL_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_SUSPEND",
                                 "BEF_RENEWAL", "AFT_DECR"),
                  "claims": ("GE_IN", "GE_OUT", "NP_IN", "NP_OUT", "NP_THREE", "ALL")}


def _medical_args(name, args):
    """``Medical_KR_S``'s keys as ``Medical_KR_SEC`` takes them at stage ``"EC"`` (R9,
    R12).

    S's ``claims(t, kind=None)`` and ``claims_ann_pp(y, kind=None)`` are cached under ``(t,
    None)`` and ``(y, None)`` where S asks for the total, which its ``net_cf``,
    ``claim_expenses`` and ``check_indemnity_resid`` do: SEC's code ``ALL``, so ``None`` is
    mapped to ``"ALL"``, which :func:`codes` then turns into the int, as it turns S's kinds
    and timings.  S's ``sev_mean(stream)`` is keyed by the stream's text, ``"ge_in"`` to
    ``"mri"``, SEC's by its code, ``SEV_GE_IN`` to ``SEV_MRI``, so each is mapped to the
    code's name.  Every other key, and every other cell's arguments, pass as they are, SEC's
    own codes among them, where a comparison of two SEC models passes it SEC's keys.
    """
    if name in ("claims", "claims_ann_pp") and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    if name == "sev_mean" and len(args) == 1 and isinstance(args[0], str):
        return ("SEV_" + args[0].upper(),)
    return args


def _medical_c4_also(proj):
    """What C4 compares of a ``Medical_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_MEDICAL_CODED` at every code it takes, in every month ``t = 0 ..
    proj_len()``, the count at ``AFT_DECR`` among them."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _MEDICAL_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))


def _whole_life_paying(s, d):
    """``WholeLife_KR_S``'s paying strand entering month ``d``, before month ``d``'s 부활.

    S's ``pols_pay_exp(d - 1) (1 - q^m(d - 1)) (1 - w^m(d - 1))``, the first term of its
    ``pols_if_pay(d)`` before it adds ``pols_reinstate(d)``, written in S's order, so that
    the SEC row's paying strand at ``t = 0``, this plus the 부활 its pipeline returns then,
    is S's ``pols_if_pay(d)`` (KRLIB-SEC-PLAN.md §6.2, after JPLIB-SEC-PLAN.md §6.2's
    IncomeTerm, *Record — M15*).  The waived strand is a column of its own, and the lapses
    still to return the pipeline's.
    """
    return (s.pols_pay_exp(d - 1) * (1.0 - s.mort_rate_mth(d - 1))
            * (1.0 - s.lapse_rate_mth(d - 1)))


# WholeLife_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.2): what WholeLife_KR_S carries
# into month d, before any month-d event, month d's 부활 among them, each read as S's own
# formulas read it.  The waived strand, a second count, S's pols_waived(d); the 보험계약대출
# balance at the month-end opening month d, before month d's draw, S's loan_pp(d); and the
# 계약자적립액 at that month-end on the issue sum assured, before any 감액, S's
# pol_val_base_pp(d).  At a twin's source_mth, 0, these are what S assumes at issue: nothing
# waived, no loan, no account.  The paying strand is policy_count, a derived row's alone
# (_whole_life_paying); a twin's is S's count column.  WholeLife_KR_S reads no share of the
# issued cohort, so none is carried.  The 부활 pipeline goes in a companion, built by
# _whole_life_pipeline.
_WHOLE_LIFE_STATE = {
    "pols_waived_init": lambda s, d: s.pols_waived(d),
    "loan_pp_init": lambda s, d: s.loan_pp(d),
    "pol_val_init": lambda s, d: s.pol_val_base_pp(d),
}

# The basis WholeLife_KR_S fixes at issue and holds as one Reference each for the whole
# block (KRLIB-SEC-PLAN.md §6.2, *Decided* 2; §9 item 11): the 예정이율, the 최저보증이율 and
# the loan's 가산금리, each a column of the point named for the Reference it replaces,
# S's value on every generated row.  Fixed at issue, so a derived row copies its twin's.
_WHOLE_LIFE_BASIS = {
    "prem_int_rate": lambda s, d: s.prem_int_rate,
    "min_guar_rate": lambda s, d: s.min_guar_rate,
    "loan_spread": lambda s, d: s.loan_spread,
}

_WHOLE_LIFE_PIPELINE = ("point_id", "lag", "pols_lapse_init")


def _whole_life_pipeline(s_model, table):
    """``reinstate_pipeline_sec.csv``: each in-force reinstatement row's 부활 pipeline.

    For each row of the table in force on a point with the 부활 module, ``reinstate_rate``
    above 0, in the table's order: one row for each of its last ``min(12, duration_mth)``
    policy months, 12 being S's literal lag.  ``lag`` ``k`` is S's month ``d - k``, ``d``
    the row's ``source_mth``, and ``pols_lapse_init`` S's ``pols_lapse(d - k)``, both
    strands' lapses, counted as S counts its policies, as ``policy_count`` is, measured at
    the valuation instant, before month ``d``'s 부활: at the instant they are the lapses
    themselves, nothing having decremented them, and the rate applies when they return, at
    the SEC row's month ``12 - k``, a future event (KRLIB-SEC-PLAN.md §6.2, *Decided* 5).
    The lives are not taken per policy in force, so a row that counts no policy in force
    entering ``d`` carries the lapses it may yet take back.  The rows without the module,
    the future rows and the new-business twins hold none.  ``point_id`` is the only key to
    a point.

    It reads only the S cells it needs, and releases nothing: the caller owns the S model,
    and one T6 passes in may be one it still compares against.
    """
    point_of = {pol: pid
                for pid, pol in s_model.Data.model_point_table()["policy_id"].items()}
    rows = []
    for row in table.to_dict("records"):
        if row["row_kind"] not in ("derived", "twin") or int(row["duration_mth"]) <= 0:
            continue
        if not float(row["reinstate_rate"]) > 0.0:
            continue
        s = s_model.Projection[point_of[row["source_policy_id"]]]
        d = int(row["source_mth"])
        for k in range(1, min(12, int(row["duration_mth"])) + 1):
            rows.append({"point_id": row["point_id"], "lag": k,
                         "pols_lapse_init": s.pols_lapse(d - k)})
    return pd.DataFrame(rows, columns=list(_WHOLE_LIFE_PIPELINE))


# WholeLife_KR_SEC's cells of a code: the count's four timings and the claims' three kinds
# and their total.  No formula reads the count at AFT_DECR but the 감액's month, nor any
# timing outside cover; the reports reach every kind, and net_cf the total, ALL, which S,
# and this model at stage "E", spell claims(t), its kind None, and which the C step made a
# code of its own (M4).  And the premiums paid, a loop over the policy months from issue
# at every month-end of the frame, d_base() to end_mth(), which the reports read at the
# month-ends closing each month alone.
_WHOLE_LIFE_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
                     "claims": ("DEATH", "LAPSE", "REDUCTION", "ALL")}


def _whole_life_twin_args(name, args):
    """``WholeLife_KR_S``'s keys as ``WholeLife_KR_SEC`` takes them at stage ``"EC"`` (R12,
    R15).

    S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for the total,
    which its ``net_cf`` does: SEC's code ``ALL``, so ``None`` is mapped to ``"ALL"``, which
    :func:`codes` then turns into the int, as it turns S's kinds and timings.  S's
    ``annuity_due_mth(u, n)`` and ``annuity_due_acc_mth(u, n)``, asked along the one band
    ``u + n = 12m``, or at ``n = 0`` past it, are SEC's cells of the month alone, their term
    formed from it, so ``(u, n)`` is ``(u,)``.  Every other key, and every other cell's
    arguments, pass as they are, SEC's own codes among them, where a comparison of two SEC
    models passes it SEC's keys.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    if name in ("annuity_due_mth", "annuity_due_acc_mth") and len(args) == 2:
        return (args[0],)
    return args


def _whole_life_c4_also(proj):
    """What C4 compares of a ``WholeLife_KR_SEC`` point beyond its full sweep: every cell
    of :data:`_WHOLE_LIFE_CODED` at every code it takes, in every month ``t = 0 ..
    proj_len()``, the count at ``AFT_DECR`` among them, and the premiums paid at every
    month-end of the frame, ``d = d_base() .. end_mth()``."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _WHOLE_LIFE_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))
    for d in range(proj.d_base(), proj.end_mth() + 1):
        proj.cum_prem_pp(d)


def _va_fund(j):
    """Fund ``j`` of ``VA_KR_S`` entering month ``d``: S's ``fund_pp(d - 1, j)``, its value
    at the close of month ``d - 1``, before month ``d``'s premium, 0.0 from S's ``t_ann()``,
    the account having moved to the 일반계정; NaN, a blank cell, at ``d = 0``, where the
    funds open at nil at issue, which the SEC model computes, and on a point whose fund set
    holds no fund ``j``, which no projection reads."""
    def extract(s, d):
        if d <= 0 or j not in s.fund_ids():
            return float("nan")
        return s.fund_pp(d - 1, j)
    return extract


def _va_funds(s_model):
    """VA's fund values, ``fund_pp_init_<j>``, a column for each fund the fund table of
    ``s_model`` holds, two as shipped (``SecSpec.model_state``): read from the S model the
    generator reads, so that a fund table given a fund gives the table its column, as
    uslib's VA takes its subaccounts."""
    ids = s_model.Data.fund_table().index.get_level_values("fund_id")
    return {f"fund_pp_init_{j}": _va_fund(j) for j in sorted({int(i) for i in ids})}


def _va_entering(name):
    """What ``VA_KR_S`` carries into month ``d`` in cells ``name``: its close of month
    ``d - 1``; NaN, a blank cell, at ``d = 0``, where it opens at nil at issue."""
    def extract(s, d):
        if d <= 0:
            return float("nan")
        return getattr(s, name)(d - 1)
    return extract


def _va_struck(s, d):
    """``VA_KR_S``'s 연금 연액, ``annuity_ann_pp()``, struck at its ``t_ann()``, on a row
    valued after it, ``d > t_ann()``: history, which S recomputes from today's tables.  NaN,
    a blank cell, on every other row, whose annuity is struck in the SEC model's projection,
    in month 0 on a row valued at the 연금개시 (DIA's frozen-weight shape, KRLIB-SEC-PLAN.md
    §6.9)."""
    if d <= s.t_ann():
        return float("nan")
    return s.annuity_ann_pp()


def _va_annuitised(s, d):
    """``VA_KR_S``'s count that annuitised, ``pols_annuitised()``, its ``pols_if(t_ann())``,
    on a row valued after it: a count beside ``policy_count``, never a ratio to it
    (KRLIB-SEC-PLAN.md §9 item 13).  NaN, a blank cell, on every other row, whose count at
    the 연금개시 the SEC model's projection carries."""
    if d <= s.t_ann():
        return float("nan")
    return s.pols_annuitised()


# VA_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.9): what VA_KR_S carries into month d,
# per contract, before any month-d event, each read as S's own formulas read it.  The
# fund values are model_state's (_va_funds above); these four are the strike of both
# guarantees, S's prem_paid_pp(d - 1), the 이미 납입한 보험료 re-based by every 중도인출; the
# 중도인출 to date, S's wd_cum_pp(d - 1), which the ten-year cap reads; and on a row valued
# after the 연금개시 the payout pair, the 연금 연액 struck then and the count that annuitised.
# At a twin's source_mth, 0, these are what S assumes at issue, nil, and the SEC model
# computes them, so the twins carry none (no twin_state), and a future row copies its
# twin's blanks.
_VA_STATE = {
    "prem_paid_pp_init": _va_entering("prem_paid_pp"),
    "wd_cum_pp_init": _va_entering("wd_cum_pp"),
    "annuity_ann_pp_init": _va_struck,
    "pols_annuitised_init": _va_annuitised,
}

# VA_KR_SEC's cells of a code: the count's four timings, the funds' and the account's
# four instants, the claims' four kinds and their total, and the claim per contract, the
# decrement and the account released at each kind.  No formula reads the count at
# AFT_DECR outside the reports, nor a fund at an instant outside the 연금개시 전
# 보험기간, nor the account released at ANNUITY or MATURITY, which S's claims_from_av
# answers with 0.0 as it answers any kind but DEATH and LAPSE; the reports reach every kind,
# and net_cf the total, ALL, which S, and this model at stage "E", spell claims(t), its kind
# None, and which the C step made a code of its own (M18).
_VA_KINDS = ("DEATH", "LAPSE", "ANNUITY", "MATURITY")
_VA_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
             "av_pp_at": ("BEF_PREM", "BEF_DEDUCT", "AFT_DEDUCT", "AFT_DERISK"),
             "claims": (*_VA_KINDS, "ALL"), "claim_pp": _VA_KINDS,
             "pols_decr": _VA_KINDS, "claims_from_av": _VA_KINDS}


def _va_args(name, args):
    """``VA_KR_S``'s ``claims`` keys as ``VA_KR_SEC`` takes them at stage ``"EC"`` (R9,
    R12).

    S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for the total,
    which its ``net_cf`` does: SEC's code ``ALL``, so ``None`` is mapped to ``"ALL"``, which
    :func:`codes` then turns into the int, as it turns S's kinds, timings and instants.
    Every other key, and every other cell's arguments, pass as they are, SEC's own codes
    among them, where a comparison of two SEC models passes it SEC's keys.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    return args


def _va_c4_also(proj):
    """What C4 compares of a ``VA_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_VA_CODED` at every code it takes, and each fund of the point's set at each of
    the account's instants, in every month ``t = 0 .. proj_len()``, the count at
    ``AFT_DECR``, a fund at ``BEF_PREM`` and the claims' total among them; and the payout's
    crediting rate at every year of the annuity factor, ``credit_rate(k)``, which no formula
    reads past ``k = 0``."""
    instants = _VA_CODED["av_pp_at"]
    for t in range(proj.proj_len() + 1):
        for cell, names in _VA_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))
        for j in proj.fund_ids():
            for name in instants:
                proj.cells["fund_pp_at"](t, j, _code_of(proj, name))
    for k in range(int(proj.omega_age) - proj.annuity_age()):
        proj.cells["credit_rate"](k)
def _ci_waived_share(s, d):
    """``CI_KR_S``'s 장해 50%+ waived share of the pre-CI count entering month ``d``.

    S's ``pols_waived(d) / pols_if_pre(d)``, 0 where the pre-CI count is 0, so that the SEC
    row's waived subset at ``t = 0``, this times its ``policy_count``, is S's
    ``pols_waived(d)`` (KRLIB-SEC-PLAN.md §6.3, *E -- the opening state*).
    """
    pre = s.pols_if_pre(d)
    return s.pols_waived(d) / pre if pre > 0.0 else 0.0


# CI_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.3): what CI_KR_S carries into month d,
# before any month-d event.  The waived share of the pre-CI count, _ci_waived_share; and the
# 보험계약대출 balance with the interest accrued to it before any draw at month-end d,
# S's loan_pp(d - 1), the balance from which S forms the one month d's benefits are netted
# by, 0 for d of 1 or less.  At a twin's source_mth, 0, these are what S assumes at issue:
# nothing waived, no loan.  The pre-CI count is policy_count, a derived row's alone (S's
# pols_if_pre(d), not its pols_if(d), which counts the post-CI policies too); a twin's is
# S's count column.  The post-CI cohorts go in a companion, built by _ci_cohorts.
_CI_STATE = {
    "waived_frac_init": _ci_waived_share,
    "loan_pp_init": lambda s, d: s.loan_pp(d - 1) if d >= 1 else 0.0,
}

# The basis CI_KR_S fixes at issue and holds as one Reference each for the whole block
# (KRLIB-SEC-PLAN.md §6.3, *Decided* 4; §9 item 11): the 예정이율 and the 보험계약대출이율 that
# moves with it, each a column of the point named for the Reference it replaces, S's value
# on every generated row.  Fixed at issue, so a derived row copies its twin's.
_CI_BASIS = {
    "prem_int_rate": lambda s, d: s.prem_int_rate,
    "i_loan": lambda s, d: s.i_loan,
}

_CI_COHORTS = ("point_id", "s", "reduced", "pols_if_ci_init", "resid_nominal_pp_init")


def _ci_cohorts(s_model, table):
    """``ci_cohort_sec.csv``: each in-force row's post-CI cohorts holding lives.

    For each row of the table in force, in the table's order: one row for each post-CI
    cohort ``CI_KR_S`` holds at a count above 0 entering month ``d``, the row's
    ``source_mth``, in S's order, ``ci_cohort_ids(d)``'s, the first year's 감액 cohorts
    first and then the full ones, each by its label (KRLIB-SEC-PLAN.md §6.3, *Decided* 1).
    ``s`` is the policy month-end the cohort's acceleration was paid at, S's label without
    its sign, and ``reduced`` 1 where S's label was negative, a 감액 cohort, 0 otherwise
    (*Decided* 7); ``pols_if_ci_init`` is S's ``pols_if_ci_at(d, label)``, counted as S
    counts its policies, as ``policy_count`` is, a stock beside it; and
    ``resid_nominal_pp_init`` S's ``resid_nominal_pp(label)``, the nominal residual the
    claim fixed.  A cohort S holds at 0, a label that took no entrants or one whose lives
    have all left, is not written.  The future rows and the new-business twins hold none.
    ``point_id`` is the only key to a point.

    It reads only the S cells it needs, and releases nothing: the caller owns the S model,
    and one T6 passes in may be one it still compares against.
    """
    point_of = {pol: pid
                for pid, pol in s_model.Data.model_point_table()["policy_id"].items()}
    rows = []
    for row in table.to_dict("records"):
        if row["row_kind"] not in ("derived", "twin") or int(row["duration_mth"]) <= 0:
            continue
        s = s_model.Projection[point_of[row["source_policy_id"]]]
        d = int(row["source_mth"])
        for label in s.ci_cohort_ids(d):
            count = s.pols_if_ci_at(d, label)
            if not count > 0.0:
                continue
            rows.append({"point_id": row["point_id"], "s": abs(label),
                         "reduced": int(label < 0), "pols_if_ci_init": count,
                         "resid_nominal_pp_init": s.resid_nominal_pp(label)})
    return pd.DataFrame(rows, columns=list(_CI_COHORTS))


def _ci_labels(name, args):
    """T1's argument map for ``CI_KR_SEC``: S's signed cohort label to SEC's label and flag,
    and S's total and causes to SEC's codes' names (R9, R12).

    ``CI_KR_S`` keys a post-CI cohort by the policy month-end its acceleration was paid at,
    negative for a first-year 감액 cohort; ``CI_KR_SEC`` by that month-end, positive, and a
    flag, ``reduced``, ``FULL`` 0 or ``REDUCED`` 1 (KRLIB-SEC-PLAN.md §6.3, *Decided* 7).  So
    S's ``accel_benefit_pp(s)`` and ``resid_nominal_pp(s)`` are SEC's ``(abs(s), s < 0)``,
    and S's ``pols_ci_in(t, s)``, the entrants of month ``t`` into the cohort ``t + 1`` or
    ``-(t + 1)``, SEC's ``(t, s < 0)``, the month ``t`` moving to SEC's clock after this; a
    key of S's for any other label, which S answers with 0 and SEC has no argument for, is
    skipped.  S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for
    the total, which its ``net_cf`` does: SEC's code ``ALL`` since the C step (M6), so
    ``None`` is mapped to ``"ALL"``, which :func:`codes` then turns into the int, as it
    turns S's kinds and timings.  S spells a cause in lower case, ``ci_rate_at_age(y,
    "cancer")``, and ``codes`` maps all-capital names alone, so each is mapped to its code's
    name, the text in capitals, ``"CANCER"``.  Every other cell's arguments are S's, SEC's
    own codes among them, where a comparison of two SEC models passes it SEC's keys.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    if name == "ci_rate_at_age" and len(args) == 2 and isinstance(args[1], str):
        return (args[0], args[1].upper())
    if name == "pols_ci_in":
        t, s = args
        if abs(s) != t + 1:
            return None
        return (t, 1 if s < 0 else 0)
    if name in ("accel_benefit_pp", "resid_nominal_pp"):
        (s,) = args
        return (abs(s), 1 if s < 0 else 0)
    return args


# CI_KR_SEC's cells of a code: the count's four timings, the claims' five kinds and their
# total, and a month's entrants' two flags.  No formula reads the count at BEF_LAPSE or
# AFT_DECR, nor BEF_NB but the roll-forward, nor any timing outside cover; the reports
# reach every kind, and net_cf the total, ALL, which S, and this model at stage "E", spell
# claims(t), its kind None, and which the C step made a code of its own (M6).  The
# entrants are read at both flags in every month of the frame, outside cover too, by
# check_accel_complement_resid, which has no guard of its own (before issue on a point
# issued later, each 0.0 by the entrants' guard), and C4's full sweep reads them in the
# month after the frame: so asking them here at both flags in every month adds no key the
# sweep did not compare (M6's review, finding 9), and the codes test holds the also to
# every code each cell takes either way.
_CI_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
             "claims": ("CI", "DEATH", "DEATH_CI", "LAPSE", "LAPSE_CI", "ALL"),
             "pols_ci_in": ("FULL", "REDUCED")}


def _ci_c4_also(proj):
    """What C4 compares of a ``CI_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_CI_CODED` at every code it takes, in every month ``t = 0 .. proj_len()``, the
    count at ``AFT_DECR`` and the entrants outside cover among them."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _CI_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))


def _cancer_healthy_share(s, d):
    """The share of ``Cancer_KR_S``'s policies in force entering month ``d`` never
    diagnosed with an invasive cancer, ``pols_healthy(d) / pols_if(d)``, 1 at issue.
    Where no policy is in force, every life having died or lapsed, it is 0, as are the
    cohorts and the ultimates: S holds no life there, in any state, and its values per
    policy read that, the account charged no risk premium and no 유사암 tier used, which a
    row with every share 0 reproduces and a split as at issue would not
    (KRLIB-SEC-PLAN.md §6.5, *Review and rework*, finding 1; ``Data``'s rule 7 admits it on
    a point counting 0).  jplib's Cancer harness splits such a row as at issue."""
    n = s.pols_if(d)
    return s.pols_healthy(d) / n if n > 0.0 else 0.0


def _cancer_ultimate(cell):
    """An extractor of ``Cancer_KR_S``'s ultimate bucket of the diagnosed state ``cell``,
    ``pols_waived_dur`` or ``pols_minor_dur``, entering month ``d``, ``cell(d, 6)``, over
    its ``pols_if(d)``: the lives more than 60 months from their diagnosis, as a share of
    the count in force; 0 where no policy is in force (:func:`_cancer_healthy_share`)."""
    def extract(s, d):
        n = s.pols_if(d)
        return s.cells[cell](d, 6) / n if n > 0.0 else 0.0
    return extract


def _cancer_premium_held(s, d):
    """The repricing ``Cancer_KR_S``'s 갱신형 renewals before month ``d`` have given, its
    ``premium_factor(d - 1)``, 1 at issue: history, which a renewal at the valuation
    instant, month ``d`` itself, multiplies on the restated row's month 0."""
    return s.premium_factor(d - 1) if d >= 1 else 1.0


# Cancer_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.5): what Cancer_KR_S carries into
# month d, before any month-d event, each read as S's own formulas read it.  The share of
# the count in force never diagnosed with an invasive cancer (_cancer_healthy_share); each
# diagnosed state's ultimate bucket, the lives more than 60 months from their diagnosis, a
# share of the count too (_cancer_ultimate); the 유사암 tier unused per policy, Z, S's
# similar_avail(d); the 계약자적립액 per policy, S's av_pp(d); and the 갱신 repricing so far
# (_cancer_premium_held).  At a twin's source_mth, 0, these are what S assumes at issue:
# every policy never diagnosed, no ultimate, the 유사암 tier whole, no account, no
# repricing.  The diagnosed cohorts of the first five select years go in a companion,
# built by _cancer_cohorts.
_CANCER_STATE = {
    "pols_healthy_init": _cancer_healthy_share,
    "pols_waived_ult_init": _cancer_ultimate("pols_waived_dur"),
    "pols_minor_ult_init": _cancer_ultimate("pols_minor_dur"),
    "similar_avail_init": lambda s, d: s.similar_avail(d),
    "av_pp_init": lambda s, d: s.av_pp(d),
    "premium_factor_init": _cancer_premium_held,
}

_CANCER_COHORTS = ("point_id", "lag", "pols_waived_init", "pols_minor_init")


def _cancer_cohort(d, lag, entry, grad, surv):
    """The lives ``Cancer_KR_S`` diagnosed ``lag`` months before month ``d`` in one state,
    carried to the start of month ``d`` on that state's own buckets.

    The cohort is in bucket ``k = ceil(lag / 12)`` at ``d``.  In bucket 1 it is the month's
    diagnoses, ``entry(d - lag)``, carried over the ``lag`` months from its entry, its
    entry month among them, on bucket 1's ``surv``; in a later bucket it is the cohort
    ``grad`` hands that bucket at month ``e = d - lag + 12(k - 1) + 1``, ``grad(e, k - 1)``,
    carried from ``e`` on bucket ``k``'s.  The products are S's own, in S's order, as
    ``waived_grad`` and ``minor_grad`` take them; a cohort entering its bucket at ``d``
    itself, ``e = d``, is carried over no month.
    """
    k = (lag + 11) // 12
    if k == 1:
        e = d - lag
        cohort = entry(e)
    else:
        e = d - lag + 12 * (k - 1) + 1
        cohort = grad(e, k - 1)
    factor = 1.0
    for u in range(e, d):
        factor = factor * surv(u, k)
    return cohort * factor


def _cancer_cohorts(s_model, table):
    """``diag_cohorts_sec.csv``: each in-force row's diagnosed cohorts, lag by lag.

    For each row of the table in force, in the table's order: one row for each lag ``1 ..
    min(60, d - W)``, ``W`` S's ``tier_wait_months("general")`` and ``d`` the row's
    ``source_mth``, the months since a cohort's diagnosis at the start of month ``d``, the
    valuation instant, and two shares of S's ``pols_if(d)``: ``pols_waived_init``, the
    cohort's 일반암 / 고액암 lives, from S's ``diag_gen``, ``waived_grad`` and
    ``surv_waived``, and ``pols_minor_init``, its 특정소액암 lives, from S's ``diag_minor``,
    ``minor_grad`` and ``surv_minor`` (:func:`_cancer_cohort`).  Nothing is diagnosed inside
    the 면책기간, so a row ``d - W`` months into cover holds that many lags; at ``d >= W +
    60`` it holds 60, the five select years, and the cohorts older than that are in the
    ultimate columns.  A cohort graduating at the instant is in the bucket it enters.
    Where no policy is in force every lag holds 0, as every share of such a row does
    (:func:`_cancer_healthy_share`).  The future rows hold none, nor do the new-business
    twins.  ``point_id`` is the only key to a point.

    It reads only the S cells it needs, and releases nothing: the caller owns the S model,
    and one T6 passes in may be one it still compares against.
    """
    point_of = {pol: pid
                for pid, pol in s_model.Data.model_point_table()["policy_id"].items()}
    rows = []
    for row in table.to_dict("records"):
        if row["row_kind"] not in ("derived", "twin") or int(row["duration_mth"]) <= 0:
            continue
        s = s_model.Projection[point_of[row["source_policy_id"]]]
        d = int(row["source_mth"])
        n = s.pols_if(d)
        for lag in range(1, min(60, d - s.tier_wait_months("general")) + 1):
            waived = minor = 0.0
            if n > 0.0:
                waived = _cancer_cohort(d, lag, s.diag_gen, s.waived_grad,
                                        s.surv_waived) / n
                minor = _cancer_cohort(d, lag, s.diag_minor, s.minor_grad,
                                       s.surv_minor) / n
            rows.append({"point_id": row["point_id"], "lag": lag,
                         "pols_waived_init": waived, "pols_minor_init": minor})
    return pd.DataFrame(rows, columns=list(_CANCER_COHORTS))


# Cancer_KR_SEC's cells of a code: the count's four timings, the claims' ten kinds and
# their total, and the seven the account's 위험보험료 reads per policy.  No formula reads the
# count at a timing; the reports reach every kind, and net_cf the total, ALL, which S, and
# this model at stage "E", spell claims(t), its kind None, and which the C step made a code
# of its own (M12).
_CANCER_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
                 "claims": ("DIAG_GEN", "DIAG_HIGH", "DIAG_MINOR", "DIAG_SIMILAR", "HOSP",
                            "SURGERY", "TREAT", "DEATH", "LAPSE", "MATURITY", "ALL"),
                 "claims_frac": ("DIAG_GEN", "DIAG_HIGH", "DIAG_MINOR", "DIAG_SIMILAR",
                                 "HOSP", "SURGERY", "TREAT")}

# The cells of Cancer_KR_SEC's that no swept cell reaches, beyond its codes': the counts of
# the graduations out of the buckets that graduate, 1 to 5, a month at a time, whose shares
# the buckets read instead; the excess hazard of each diagnosed state at each bucket, whose
# month's survival the diagnosed mortality reads instead; and the 면책기간 of the two tiers
# no formula asks, 고액암 and 특정소액암.
_CANCER_GRADUATIONS = ("waived_grad", "minor_grad")
_CANCER_TIERS = ("HIGH", "GENERAL", "MINOR", "SIMILAR")


def _cancer_args(name, args):
    """``Cancer_KR_S``'s keys as ``Cancer_KR_SEC`` takes them at stage ``"EC"`` (R9, R12).

    S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for the total,
    which its ``net_cf`` does: SEC's code ``ALL``, so ``None`` is mapped to ``"ALL"``,
    which :func:`codes` then turns into the int, as it turns S's kinds and timings.  S
    spells two families in lower case, a tier, ``excess_hazard("general", k)``,
    ``benefit_ratio("high")`` and ``tier_wait_months("similar")``, and a tier share's
    column, ``tier_share("minor_share", t)``; ``codes`` maps all-capital names alone, so
    each is mapped to its code's name, the text in capitals, ``"GENERAL"`` and
    ``"MINOR_SHARE"``.  Every other key, and every other cell's arguments, pass as they
    are, SEC's own codes among them, where a comparison of two SEC models passes it SEC's
    keys.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    if (name in ("excess_hazard", "benefit_ratio", "tier_wait_months", "tier_share")
            and args and isinstance(args[0], str)):
        return (args[0].upper(),) + tuple(args[1:])
    return args


def _cancer_c4_also(proj):
    """What C4 compares of a ``Cancer_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_CANCER_CODED` at every code it takes, in every month ``t = 0 ..
    proj_len()``, the count at ``AFT_DECR`` among them; the counts graduating out of each
    bucket that graduates, in every month; each diagnosed state's excess hazard at each
    bucket; and each tier's 면책기간."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _CANCER_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))
        for cell in _CANCER_GRADUATIONS:
            for k in range(1, 6):
                proj.cells[cell](t, k)
    for name in ("GENERAL", "MINOR"):
        for k in range(1, 7):
            proj.cells["excess_hazard"](_code_of(proj, name), k)
    for name in _CANCER_TIERS:
        proj.cells["tier_wait_months"](_code_of(proj, name))


def _ltc_share(cell):
    """An extractor of ``LTC_KR_S``'s compartment or ledger ``cell`` entering month ``d``
    over its ``pols_if(d)``: a share of the count in force.  Where no policy is in force,
    every life having died, lapsed or matured, a count of 0 is split as at issue, every
    life healthy and none paid the rider."""
    issued = 1.0 if cell == "pols_healthy" else 0.0

    def extract(s, d):
        n = s.pols_if(d)
        return s.cells[cell](d) / n if n > 0.0 else issued
    return extract


# LTC_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.6): what LTC_KR_S carries into month
# d, before any month-d certification, death, lapse, void or maturity, each read as S's own
# formulas read it.  The three compartments and the rider's ledger, each a share of the
# count in force (_ltc_share); at a twin's source_mth, 0, these are what S assumes at issue:
# every policy healthy, none paid the rider.  The annuity cohorts in payment go in a
# companion, built by _ltc_cohorts.
_LTC_STATE = {
    "pols_healthy_init": _ltc_share("pols_healthy"),
    "pols_light_init": _ltc_share("pols_light"),
    "pols_care_init": _ltc_share("pols_care"),
    "pols_dem_init": _ltc_share("pols_dem"),
}

# The basis LTC_KR_S fixes at issue and holds as one Reference each for the whole block
# (KRLIB-SEC-PLAN.md §6.6, *Decided* 4; §9 item 11): the 예정이율 the 계약자적립액 accumulates
# at and the 표준형's 해약공제 ratio and period cap, each a column of the point named for the
# Reference it replaces, S's value where the row is read: the shipped value on every row
# read from S as it ships, and on a row read under References of its own (derived_refs),
# the value S priced its whole history on, so that the row carries the basis its account
# and its charge were struck on.  Fixed at issue, so a twin and its derived rows hold one
# value.
_LTC_BASIS = {
    "prem_int_rate": lambda s, d: s.prem_int_rate,
    "surr_chg_ratio": lambda s, d: s.surr_chg_ratio,
    "surr_chg_years": lambda s, d: s.surr_chg_years,
}

_LTC_COHORTS = ("point_id", "z", "ann_live_init", "ann_paid_init", "ann_amount_init")


def _ltc_cohorts(s_model, table):
    """``ann_cohorts_sec.csv``: each in-force row's annuity cohorts in payment, ``z`` by
    ``z``.

    For each row of the table in force with the 간병연금 attached, in the table's order: one
    row for each ``z`` from 1 to ``min(n_A - 1, d - W)``, ``n_A`` S's
    ``annuity_max_mths()``, ``W`` its ``wait_mths()`` and ``d`` the row's ``source_mth``,
    the months since a cohort's 진단확정일 at the start of month ``d``, the valuation
    instant; and three columns of the cohort certified in month ``s = d - z``, each S's own
    product in S's order:

    ``ann_live_init``
        ``pols_entry_care(s) x care_surv(s, d)``, its lives alive in care at the instant;
    ``ann_paid_init``
        ``pols_entry_care(s) x w``, the lives its block under way is paid on: ``w`` 1.0
        inside the guarantee, ``z < annuity_guar_mths()``, and after it
        ``care_surv(s, s + 12 (z // 12))``, the survivors of its last test; blank, NaN,
        where ``z`` is a whole number of years at or past the guarantee, its test month 0's
        event, read nowhere (§6.6, *Decided* 3);
    ``ann_amount_init``
        ``ann_amount_at(s)``, its monthly amount, the grade blend and the 감액 factor frozen
        at certification.

    The two counts are counted as S counts its policies, a count beside ``pols_if(d)`` and
    never a ratio to it (KRLIB-SEC-PLAN.md §9 item 13), so they are S's floats: inside the
    guarantee a cohort's paid lives include those who have died.  A cohort certified at or
    before the 보장개시일 voided its cover, and one ``n_A`` months or more past its
    진단확정일 has had its last instalment, so the window holds neither.  The future rows
    hold none, nor do the new-business twins, nor a row without the annuity.  ``point_id``
    is the only key to a point.

    It reads only the S cells it needs, and releases nothing: the caller owns the S model,
    and one T6 passes in may be one it still compares against.
    """
    point_of = {pol: pid
                for pid, pol in s_model.Data.model_point_table()["policy_id"].items()}
    rows = []
    for row in table.to_dict("records"):
        if row["row_kind"] not in ("derived", "twin") or int(row["duration_mth"]) <= 0:
            continue
        s = s_model.Projection[point_of[row["source_policy_id"]]]
        if not s.annuity_on():
            continue
        d = int(row["source_mth"])
        guar = s.annuity_guar_mths()
        for z in range(1, min(s.annuity_max_mths() - 1, d - s.wait_mths()) + 1):
            src = d - z
            entrants = s.pols_entry_care(src)
            if z < guar:
                paid = entrants * 1.0
            elif z % 12 == 0:
                paid = float("nan")
            else:
                paid = entrants * s.care_surv(src, src + 12 * (z // 12))
            rows.append({"point_id": row["point_id"], "z": z,
                         "ann_live_init": entrants * s.care_surv(src, d),
                         "ann_paid_init": paid,
                         "ann_amount_init": s.ann_amount_at(src)})
    return pd.DataFrame(rows, columns=list(_LTC_COHORTS))


# The cells of LTC_KR_SEC's age-keyed basis, each keyed by the whole age it reads, an int,
# where LTC_KR_S passes some of them the float of one, max(float(x), float(sub65_age))
# (KRLIB-SEC-PLAN.md §6.6, *C*): mort_rate_at_age and the _at(x) cells but the grade
# shares' two, which take a grade's text and stay S's formulas, engine cells.
_LTC_AGED = frozenset({
    "mort_rate_at_age", "prev_rate_at", "prev_slope_at", "prev_care_at",
    "prev_care_slope_at", "prev_light_at", "prev_light_slope_at", "mort_force_at",
    "mort_force_light_at", "mort_force_care_at", "mort_force_avg_at", "inflow_care_at",
    "prog_rate_at", "inc_rate_direct_at", "inc_rate_light_at", "disclosed_inc_at",
    "sub65_factor_at", "disclosed_inc_ratio_at", "dem_prev_at", "dem_prev_slope_at",
    "dem_inc_rate_at"})


def _ltc_twin_args(name, args):
    """``LTC_KR_S``'s keys as ``LTC_KR_SEC`` takes them at stage ``"EC"`` (R9, R12, R14,
    R15).

    S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for the total,
    which its ``net_cf`` does: SEC's code ``ALL``, so ``None`` is mapped to ``"ALL"``, which
    :func:`codes` then turns into the int, as it turns S's kinds and timings.  S's
    ``care_surv(s, t)``, the care-state survival from a cohort's month ``s`` to month
    ``t``, is SEC's ``care_surv(t, k)``, keyed by the month and the months survived, ``k =
    t - s``, so ``(s, t)`` is mapped to ``(t, t - s)``, whose ``t`` then moves onto SEC's
    clock as every ``t`` does, and whose ``k`` does not move.  A cell of the age-keyed basis
    S passed a whole float, ``65.0``, takes its int, ``65``, the same number, which SEC's
    arrays read as an index.  Every other key, and every other cell's arguments, pass as
    they are, SEC's own codes among them.  The map takes S's keys: no comparison of two
    SEC models passes it, since it would read SEC's ``care_surv(t, k)`` as S's ``(s, t)``.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    if name == "care_surv" and len(args) == 2:
        return (args[1], args[1] - args[0])
    if (name in _LTC_AGED and len(args) == 1 and isinstance(args[0], float)
            and args[0].is_integer()):
        return (int(args[0]),)
    return args


# LTC_KR_SEC's cells of a code: the count's four timings and the claims' seven kinds and
# their total.  No formula reads the count at AFT_DECR or BEF_LAPSE; the reports reach every
# kind, and net_cf the total, ALL, which S, and this model at stage "E", spell claims(t),
# its kind None, and which the C step made a code of its own (M14).
_LTC_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
              "claims": ("LUMP", "ANNUITY", "DEMENTIA", "DEATH", "LAPSE", "VOID",
                         "MATURITY", "ALL")}


def _ltc_c4_also(proj):
    """What C4 compares of an ``LTC_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_LTC_CODED` at every code it takes, in every month ``t = 0 .. proj_len()``, the
    count at ``BEF_LAPSE`` and ``AFT_DECR`` among them."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _LTC_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))


def _pension_switch(s):
    """``Pension_KR_S``'s 연금개시일, its policy month ``n``, ``annuitisation_t()``."""
    return s.annuitisation_t()


def _pension_in_force(name, last=None):
    """What ``Pension_KR_S`` carries into month ``d`` in cell ``name``, on a row in force,
    ``d`` above 0, and at or before ``last(s)``, the 연금개시일 where given; NaN, a blank
    cell, elsewhere, where the SEC model opens it at nil at issue or reads no such state."""
    def extract(s, d):
        if d <= 0 or (last is not None and d > last(s)):
            return float("nan")
        return getattr(s, name)(d)
    return extract


def _pension_loan(s, d):
    """``Pension_KR_S``'s 보험계약대출 balance entering month ``d``, ``loan_pp(d)``, on a loan
    point valued after the draw, ``12 loan_draw_year < d``, and at or before its 연금개시일;
    NaN, a blank cell, elsewhere: a valuation in the draw month draws in month 0."""
    draw = 12 * int(s.pricing_basis("loan_draw_year"))
    if not s.loan_on() or d <= draw or d > _pension_switch(s):
        return float("nan")
    return s.loan_pp(d)


def _pension_dividends(s, d):
    """``Pension_KR_S``'s accumulated 계약자배당 entering month ``d``, ``div_acc_pp(d)``, on a
    배당 point in force at or before its 연금개시일; NaN, a blank cell, elsewhere: a 무배당
    point accumulates none, and past the 연금개시일 the dividends are inside the 평가액, where
    S's compounding on is read by nothing (KRLIB-SEC-PLAN.md §6.8, *Decided* 4)."""
    if not s.par() or d <= 0 or d > _pension_switch(s):
        return float("nan")
    return s.div_acc_pp(d)


def _pension_struck(name):
    """What ``Pension_KR_S`` struck at its 연금개시일 in cell ``name``, a cell of no month,
    on a row valued after it, ``d > n``: history no table of today rebuilds; NaN, a blank
    cell, elsewhere, where the SEC model strikes it in its projection."""
    def extract(s, d):
        if d <= _pension_switch(s):
            return float("nan")
        return getattr(s, name)()
    return extract


def _pension_surv_at_switch(s, d):
    """``Pension_KR_S``'s ``lives_if(n)``, the annuitant's survival to the 연금개시일, on a
    종신연금형 row valued inside its 보증지급기간, ``n < d < n + 12 g``, where the count
    after the guarantee divides by it; NaN, a blank cell, elsewhere."""
    n = _pension_switch(s)
    if s.payout_form() != "life_guar" or not n < d < n + 12 * s.guar_term_y():
        return float("nan")
    return s.lives_if(n)


def _pension_table_struck(s, d):
    """The 연금사망률 vintage ``Pension_KR_S`` struck its 연금연액 on, ``mort_table_name()``,
    on a ``ratchet`` 종신연금형 row valued after its 연금개시일, where S re-runs the ratchet
    from today's tables and the 공시이율 of a month before the valuation date; ``None``, a
    blank cell, elsewhere."""
    if (s.mort_vintage() != "ratchet" or s.payout_form() != "life_guar"
            or d <= _pension_switch(s)):
        return None
    return s.mort_table_name()


# Pension_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.8): what Pension_KR_S carries
# into month d, per policy, before any month-d event, each read as S's own formulas read it.
# On every row in force, the annuitant's survival, S's lives_if(d), and the premiums paid,
# S's cum_prem_pp(d), in both phases; in the deferral, at or before the 연금개시일 n, the
# 계약자적립액 entering month d, S's av_pp(d), the loan on a loan row valued after its draw,
# S's loan_pp(d), and the dividends on a 배당 row, S's div_acc_pp(d); and on a row valued
# after n, what S struck there: the 연금연액 B, annuity_amount_pp(), the 평가액 it was bought
# with, annuity_fund_net_pp(), the survival to n on a 종신연금형 row inside its guarantee,
# S's lives_if(n), and the vintage struck on a ratchet row, mort_table_name().  At a twin's
# source_mth, 0, the survival is S's lives_if(0), 1, and every other state is blank, the SEC
# model opening it at nil at issue.  The count is the default, S's pols_if(d), the
# contracts with an obligation open.
_PENSION_STATE = {
    "lives_if_init": lambda s, d: s.lives_if(d),
    "cum_prem_pp_init": _pension_in_force("cum_prem_pp"),
    "av_pp_init": _pension_in_force("av_pp", _pension_switch),
    "loan_pp_init": _pension_loan,
    "div_acc_pp_init": _pension_dividends,
    "annuity_amount_pp_init": _pension_struck("annuity_amount_pp"),
    "annuity_fund_net_pp_init": _pension_struck("annuity_fund_net_pp"),
    "surv_to_payout_init": _pension_surv_at_switch,
    "mort_table_struck": _pension_table_struck,
}

# The basis Pension_KR_S fixes at issue and holds for the whole block (KRLIB-SEC-PLAN.md
# §6.8, *Decided* 2; §9 item 11): the 연금사망률 filed at 가입, the literal
# "annuitant_issue" Pension_KR_S's mort_table_name() strikes the issue vintage on, and the
# 최저보증이율 ladder, Pension_KR_S's guar_rate_table.csv, which the ladders' companion
# keys as _PENSION_LADDER.  Fixed at issue, so a derived and a future row copy the twin's.
_PENSION_LADDER = "modal"
_PENSION_BASIS = {
    "mort_table_issue": lambda s, d: "annuitant_issue",
    "guar_ladder": lambda s, d: _PENSION_LADDER,
}

_PENSION_PATH = ("decl_path_id", "from_mth", "decl_rate", "provenance")


def _pension_paths(s_model, table):
    """``decl_rate_table_sec.csv``: S's 공시이율 scenarios on the valuation clock, and each
    row's copy re-based.

    S keys a scenario's declared rate by the 0-based policy year from issue,
    ``from_year``; on the valuation clock policy year ``y`` of a contract issued at the
    valuation date opens at month ``12 y``.  S's scenarios are kept at that base under
    their own names, ``base``, ``floor`` and ``hybrid``, which the twins read; each row of
    the table whose ``decl_path_id`` is another gets its scenario re-based to its
    ``source_mth`` by :func:`shift_months`, a step function: ``d`` for a row restated at
    ``d``, the rate in force at ``d`` becoming month 0, and ``-k`` for one issued ``k``
    months on, which holds no rate before its issue month.  Each copy is made once.  S's
    scenarios are read through S's reader, so the companion follows S's
    ``decl_rate_file``, and each row keeps S's ``provenance`` verbatim, an assumption
    table's (KRLIB-SEC-PLAN.md KR5), so that the companion passes both provenance tests as
    the table it copies does.  It reads only the S cells it needs, and releases nothing.
    """
    s_rates = s_model.Data.decl_rate_table().reset_index()
    base = pd.DataFrame({"decl_path_id": s_rates["scenario"],
                         "from_mth": 12 * s_rates["from_year"],
                         "decl_rate": s_rates["decl_rate"],
                         "provenance": s_rates["provenance"]})
    scenario_of = dict(zip(s_model.Data.model_point_table()["policy_id"],
                           s_model.Data.model_point_table()["rate_scenario"]))
    out, made = [base], set(base["decl_path_id"])
    for row in table.to_dict("records"):
        path_id = row["decl_path_id"]
        if path_id in made:
            continue
        scenario = scenario_of[row["source_policy_id"]]
        out.append(shift_months(base[base["decl_path_id"] == scenario], "from_mth",
                                int(row["source_mth"])).assign(decl_path_id=path_id))
        made.add(path_id)
    return pd.concat(out, ignore_index=True)[list(_PENSION_PATH)]


def _pension_ladders(s_model, table):
    """``guar_rate_table_sec.csv``: S's 최저보증이율 ladder under :data:`_PENSION_LADDER`.

    S reads one ladder, ``guar_rate_table.csv`` keyed by the 0-based policy year from issue,
    for the whole block; the SEC model reads the ladder a point names, ``guar_ladder``, so
    S's is written under a key of its own, described by design, ``modal``, the modal current
    ladder its ``provenance`` names, with each row's ``provenance`` kept verbatim (KR5).
    Every generated row names it.  Read through S's reader, so the companion follows S's
    ``guar_rate_file``; ``table`` is not read.
    """
    s_ladder = s_model.Data.guar_rate_table().reset_index()
    return pd.DataFrame({"guar_ladder": _PENSION_LADDER,
                         "from_year": s_ladder["from_year"],
                         "min_guar_rate": s_ladder["min_guar_rate"],
                         "provenance": s_ladder["provenance"]})


# Pension_KR_SEC's cells of a code: the count's four timings, the fund's three instants and
# the claims' three kinds and their total.  No formula reads the count at AFT_DECR outside
# the decrements' roll-forward, nor the fund at AFT_INT outside the fund's check; the
# reports reach every kind, and net_cf the total, which S, and this model at stage "E",
# spell claims(t), its kind None, and which the C step made a code of its own, ALL (M20).
# And the two schedules keyed by the policy month, the 계약체결비용 and 계약관리비용 rates, at
# every month of the premium term from issue, which surr_chg_cap_pp() sums.
_PENSION_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
                  "av_pp_at": ("BEF_PREM", "AFT_PREM", "AFT_INT"),
                  "claims": ("ANNUITY", "DEATH", "LAPSE", "ALL")}

# The cells Pension_KR_S keys by an annuitant table's key, its first argument, which
# Pension_KR_SEC keys by the table's code from its C step (M20).
_PENSION_TABLE_CELLS = ("omega_age", "mort_anchor", "mort_rate_law", "mort_rate_at_age",
                        "annuity_due_factor_on")


def _pension_args(name, args):
    """``Pension_KR_S``'s keys as ``Pension_KR_SEC`` takes them at stage ``"EC"`` (R9, R10,
    R12).

    S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for the total,
    which its ``net_cf`` does: SEC's code ``ALL``, so ``None`` is mapped to ``"ALL"``, which
    :func:`codes` then turns into the int, as it turns S's kinds, timings and instants.  S
    names an annuitant table by its key, ``"annuitant_issue"`` or ``"annuitant_revised"``,
    in the cells of :data:`_PENSION_TABLE_CELLS`, and SEC by its code, the key in capitals,
    ``ANNUITANT_ISSUE`` standing for the point's issue table, which the generator writes
    ``annuitant_issue`` on every row, so the key is mapped to its capitals, which
    :func:`codes` turns into the int.  Every other key, and every other cell's arguments,
    pass as they are, SEC's own codes among them, where a comparison of two SEC models
    passes it SEC's keys; ``mort_anchor``'s item, an engine cell's text, keeps S's.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    if name in _PENSION_TABLE_CELLS and args and isinstance(args[0], str):
        return (args[0].upper(), *args[1:])
    return args


def _pension_c4_also(proj):
    """What C4 compares of a ``Pension_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_PENSION_CODED` at every code it takes, in every month ``t = 0 .. proj_len()``,
    the count at ``AFT_DECR`` and the fund at ``AFT_INT`` among them; and the two charge
    schedules at every policy month of the premium term, ``m = 0 .. 12 premium_term_y() -
    1``, which the statutory cap sums."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _PENSION_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))
    for m in range(12 * proj.premium_term_y()):
        proj.cells["acq_charge_rate_pm"](m)
        proj.cells["maint_charge_rate_pm"](m)


def _child_ledger(cause):
    """An extractor of ``Child_KR_S``'s once-only ledger of ``cause`` entering month ``d``:
    S's ``frac_open(d, cause)``, the share of the policies in force whose line is still
    open, 1 at issue and before the birth (KRLIB-SEC-PLAN.md §6.7, *Decided* 5)."""
    def extract(s, d):
        return s.frac_open(d, cause)
    return extract


# Child_KR_SEC's opening state (D6; KRLIB-SEC-PLAN.md §6.7): what Child_KR_S carries into
# month d, before any month-d event, each read as S's own formulas read it.  The waived
# strand, a second count beside the paying one, S's pols_waived(d), counted as the policies
# are (§9 item 13); and the four 최초 1회한 ledgers, each S's frac_open(d, cause), a share
# per policy in force, four columns rather than a (point_id, cause) companion, the set of
# causes being the model's (*Decided* 5).  At a twin's source_mth, 0, these are what S
# assumes at issue: nothing waived, every line open.  The paying strand is policy_count, a
# derived row's S's pols_pay(d), a twin's S's count column.  Child_KR_S reads no share of
# the issued cohort, so none is carried; and it has no pool, pipeline or cohort, lapse
# being absorbing, so no companion.
_CHILD_STATE = {
    "pols_waived_init": lambda s, d: s.pols_waived(d),
    "frac_open_cancer_init": _child_ledger("cancer"),
    "frac_open_minor_cancer_init": _child_ledger("minor_cancer"),
    "frac_open_cerebral_init": _child_ledger("cerebral"),
    "frac_open_cardiac_init": _child_ledger("cardiac"),
}

# The 표준해약공제액 fixed at issue, S's surr_chg_cap_pp(), on every row in force (§6.7,
# *Decided* 2): history, the first policy year's benefit cost on the tables of the 계약일,
# which a point in force cannot read back.  Blank on the twins and the future rows, whose
# cap the SEC model computes by S's rule, so it has no twin_state entry.
_CHILD_CAP = {"surr_chg_cap_pp_init": lambda s, d: s.surr_chg_cap_pp()}

# Child_KR_SEC's cells of a code: each strand's count and the total at the four timings,
# the claims at the eleven kinds and their total, the seven benefits per policy, the
# incidence at each of the incidence table's eleven causes and its monthly probability at
# the nine that are probabilities, the four ledgers, and whether each of the eleven covers
# is open.  No report reads the count at BEF_LAPSE or AFT_DECR, nor either strand's at any
# timing but BEF_DECR; the reports reach every kind of claim, and net_cf the total, which
# S and this model at stage "E" spell claims(t), its kind None, and which the C step made a
# code of its own, ALL (M8); and the benefits, the incidence, the ledgers and the covers
# are read only where a claim of theirs is, in cover after the birth.  The causes and the
# covers are the C step's codes, INC_ and SA_ before the name in capitals, which S and the
# model at stage "E" spell in lower case; the monthly probability refuses the two day
# counts, INC_HOSP_ACC and INC_HOSP_DIS, from the C step (M8).
_CHILD_CODED = {"pols_if_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
                "pols_pay_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
                "pols_waived_at": ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
                "claims": ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL", "EVENT",
                           "LIABILITY", "NEONATAL", "DEATH", "LAPSE", "MATURITY", "VOID",
                           "ALL"),
                "benefit_pp": ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL", "EVENT",
                               "LIABILITY", "NEONATAL"),
                "inc_rate": ("INC_DISABILITY", "INC_DISEASE_DISAB", "INC_CANCER",
                             "INC_MINOR_CANCER", "INC_CEREBRAL", "INC_CARDIAC",
                             "INC_FRACTURE", "INC_BURN", "INC_LIABILITY", "INC_HOSP_ACC",
                             "INC_HOSP_DIS"),
                "inc_rate_mth": ("INC_DISABILITY", "INC_DISEASE_DISAB", "INC_CANCER",
                                 "INC_MINOR_CANCER", "INC_CEREBRAL", "INC_CARDIAC",
                                 "INC_FRACTURE", "INC_BURN", "INC_LIABILITY"),
                "frac_open": ("INC_CANCER", "INC_MINOR_CANCER", "INC_CEREBRAL",
                              "INC_CARDIAC"),
                "cover_open": ("SA_DISABILITY", "SA_DISEASE_DISAB", "SA_CANCER",
                               "SA_MINOR_CANCER", "SA_CEREBRAL", "SA_CARDIAC",
                               "SA_SURGERY", "SA_FRACTURE", "SA_BURN", "SA_LIABILITY",
                               "SA_NEONATAL")}

# The cells Child_KR_S keys by a cause's name, the incidence table's, and those it keys by
# a cover's, a sa_ column's, which Child_KR_SEC keys by the cause's or the cover's code
# from its C step (M8): INC_ and SA_ before the name in capitals, two families, since a
# cause and a cover share names with each other and with the claims' kinds, disability and
# liability among them, each numbered in its own table's order.
_CHILD_CAUSE_CELLS = ("inc_rate", "inc_rate_mth", "frac_open")
_CHILD_COVER_CELLS = ("cover_open",)


def _child_args(name, args):
    """``Child_KR_S``'s keys as ``Child_KR_SEC`` takes them at stage ``"EC"`` (R9, R12).

    S's ``claims(t, kind=None)`` is cached under ``(t, None)`` where S asks for the total,
    which its ``net_cf`` does: SEC's code ``ALL``, so ``None`` is mapped to ``"ALL"``, which
    :func:`codes` then turns into the int, as it turns S's kinds and timings.  S spells a
    cause and a cover in lower case, ``inc_rate_mth(t, "cancer")``,
    ``cover_open(t, "cancer")`` and ``sum_assured("liability")``, and the module's two terms
    too, ``neonatal_cost_pp("birth")``; ``codes`` maps all-capital names alone, so each is
    mapped to its code's name, a cause's text in capitals after ``INC_``, a cover's after
    ``SA_`` and a term's in capitals, ``"INC_CANCER"``, ``"SA_LIABILITY"`` and
    ``"BIRTH"``.  S names a sex by its letter, ``mort_rate_at_age(x, "M")``, and SEC by its
    code, 0 for M and 1 for F, as ``Data.sex_code`` numbers it, a code no Reference names.
    The engine cells, S's cells of a text kept for a reader, ``inc_pivots`` and
    ``inc_rate_at`` among them, take S's text as S does.  Every other key, and every other
    cell's arguments, pass as they are, SEC's own codes among them, where a comparison of
    two SEC models passes it SEC's keys.
    """
    if name == "claims" and len(args) == 2 and args[1] is None:
        return (args[0], "ALL")
    if name in _CHILD_CAUSE_CELLS and len(args) == 2 and isinstance(args[1], str):
        return (args[0], "INC_" + args[1].upper())
    if name in _CHILD_COVER_CELLS and len(args) == 2 and isinstance(args[1], str):
        return (args[0], "SA_" + args[1].upper())
    if name == "sum_assured" and len(args) == 1 and isinstance(args[0], str):
        return ("SA_" + args[0].upper(),)
    if name == "neonatal_cost_pp" and len(args) == 1 and isinstance(args[0], str):
        return (args[0].upper(),)
    if name == "mort_rate_at_age" and len(args) == 2 and isinstance(args[1], str):
        return (args[0], ("M", "F").index(args[1]))
    return args


def _child_c4_also(proj):
    """What C4 compares of a ``Child_KR_SEC`` point beyond its full sweep: every cell of
    :data:`_CHILD_CODED` at every code it takes, in every month ``t = 0 .. proj_len()``,
    each strand's count and the total at ``AFT_DECR``, the seven benefits, the incidence,
    the four ledgers and the covers among them."""
    for t in range(proj.proj_len() + 1):
        for cell, names in _CHILD_CODED.items():
            for name in names:
                proj.cells[cell](t, _code_of(proj, name))


SEC_SPECS: dict[str, SecSpec] = {
    # Term's state is two columns (_TERM_STATE above) and the 부활 pool, a long companion,
    # lapse_pool_sec.csv, keyed (point_id, lag), lag the months before the valuation date of
    # a vintage of lapses still in the 36-month window there, measured at the valuation
    # instant, the lives counted as the policies are, built by _term_pool, on every point
    # in force whether the module is on or off (KRLIB-SEC-PLAN.md §6.1, §9 item 12).  One
    # column, where jplib's Term carries two: Term_KR_S has no selective lapsation, so no
    # share of the issued cohort reads the pool, and the lives per policy issued would
    # have no reader.  pols_if_init becomes policy_count (the default), and every S point
    # is new business, so duration_of is the default too.  The derived rows, each with what
    # it is there for: the anchor cell mid-term, 130, its 15,080 won carried and its pool
    # full, the module off, and in its last month, 239, a one-row frame and a maturity at
    # t = 0; the 갱신형 anchor in the first cycle's last month, 119, the first decline at
    # t = 0 dividing by the premium carried, at its first 갱신, 120, a renewal at the
    # valuation date at today's scale, the column blank and the waiver reset, and in its
    # second cycle, 130, 21,000 won carried, a share waived and the pool full; the
    # current_term point mid-cycle, 64, a share waived; the shortened-pay point past
    # 납입완료, 130, its premium carried and stopped; the 만기환급형 point mid-term, 120, its
    # premiums paid derived from the column; the oldest 세만기 point in its last year, 170;
    # the reinstatement point, 125, the pool reinstating; the binding acceleration point
    # inside the deduction's last months, 235; and the 재해사망 point mid-term, 120, the
    # accidental split.  The future row is the 갱신형 anchor issued 13 months after the
    # valuation date: more than a year on and off a valuation anniversary, so that the
    # months before issue read policy years -1 and 0, where a missing guard would show,
    # and S's decline would fire at policy month -1.  T2's splice grid is built from this
    # spec in a temporary table, not committed.
    #
    # T1 holds on Term at any count: S charges acquisition and the initial commission on
    # the count at t = 0, which on a point issued then is the count issued, as SEC charges
    # them on pols_new_biz.  It skips one S cell besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_term_life_kr_sec.py compares the report
    #     itself with S's, on every column both hold.
    # At stage EC (M2), S's timings and kinds are SEC's int codes, BEF_NB to AFT_DECR and
    # DEATH to LAPSE, which codes maps, and S's claims(t, None) keys, the kind=None total
    # its net_cf caches, are SEC's code ALL: the spec's twin_arg_map, _term_claims_total,
    # maps None to "ALL", and codes maps it and the rest.  S's label accessors stay S's,
    # called by reporting and T1 alone: sex(), renewal_type(), rate_class(),
    # maturity_form(), premium_mode() and contract_boundary() each return the column of its
    # own name.  Every other S cell is SEC's, at S's arguments.  C4's also, _term_c4_also,
    # asks the count at every timing and the claims at every kind and their total.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..973: the 세만기 90 from issue_age_min, 19, 852 months, issued
    #     future_horizon_mth, 120 months, after the valuation date, its month after, and the
    #     roll-forward's t + 1 there;
    #   k 1..7, the renewal index, seven cycles of 10 years from 19 to the ceiling at 80;
    #   lag 1..851, a vintage of the pool, fewer than the months in force;
    #   x to 94, a 30년만기 from 65, and (x, m) to 79 by 71, each cycle's start age and
    #     length.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, a 갱신형
    # ceiling above renew_ceiling_max and a sum assured outside sum_assured_min to
    # sum_assured_max, each naming the point, and Data a term, an expiry, a payment period
    # or a unit of cover off the contract's menus.
    "Term_KR_SEC": SecSpec(
        twin="Term_KR_S",
        derived=((1, 130), (1, 239), (3, 119), (3, 120), (3, 130), (4, 64), (5, 130),
                 (6, 120), (7, 170), (8, 125), (9, 235), (10, 120)),
        future=((3, 13),),
        state=_TERM_STATE,
        twin_state=_TERM_STATE,
        exempt=frozenset({"result_pols"}),
        companions={"lapse_pool_sec.csv": _term_pool},
        twin_arg_map=_term_claims_total,
        c4_also=_term_c4_also,
    ),
    # Immediate's state is four columns per contract (_IMMEDIATE_STATE above), and no
    # companion: no pipeline, cohort or ladder (KRLIB-SEC-PLAN.md §6.10).  The count is
    # SPIA_US_SEC's chassis: the contracts the point stands for, never decremented, so a
    # derived row's policy_count is S's pols_if_init, the count S weights every flow by,
    # and not S's pols_if, the probability that an obligation remains, on that count, which
    # build_sec_table's default would read.  pols_if_init becomes policy_count (the
    # default), and every S point is new business, so duration_of is the default too.  The
    # derived rows, each with what it is there for: the anchor cell in payment inside its
    # guarantee, off an anniversary, 14; in the guarantee's last month, 119, the cohort that
    # died inside it exiting at t = 0; at its end, 120; with its fund below 0, 330; and in
    # its last month, 611, a one-row frame in the year its rate is 1; the 20-year guarantee
    # at its end, 240; the female point at 80 entering its rate-1 year, 360; the
    # 상속연금형 point as designed a month past its anniversary, 13, at the first month of
    # its final policy year, 108, no surrender, and in its last month, 119, the 만기보험금 at
    # t = 0; the same contract as ordered, 60, its fund standing; the floor-only basis at
    # the floor's steps, 60 and 121; the 확정기간연금형 point mid-term, 60, and in its last
    # month, 119, the last instalment at t = 0; and the 30-year certain point without
    # surrender, 120.  The future rows are the longest life cover bought at the horizon,
    # 120 months on, a 912-month frame, and the 상속연금형 and 확정기간연금형 points 13
    # months on: more than a year on and off a valuation anniversary, so that the months
    # before inception read policy years -1 and 0, where a missing guard would show.  T2's
    # splice grid is built from this spec in a temporary table, not committed.
    #
    # T1 holds on Immediate at any count: S charges the premium, the commission and the
    # acquisition on its count at t = 0, which on a point bought then is the count bought,
    # as SEC charges them on pols_new_biz; and SEC's survival and persistency are S's on its
    # one contract, which every S point counts, where S opens both at its count, so that the
    # count enters S squared wherever the two meet (KRLIB-SEC-PLAN.md §6.10, *Decided* 7;
    # the S module's count test holds those cells by name).  It skips two S cells besides
    # the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_immediate_annuity_kr_sec.py compares
    #     the report itself with S's, on every column both hold.
    #   charge_basis: S's row of the charge table for the point's shape, a Series, which no
    #     compiled cell can return; from the C step (M16) SEC reads each charge from Data's
    #     vector of it by shape, at the shape's code, and has no such cell.  Each of the
    #     seven rates S read from the Series is a cell T1 compares.
    # S's pricing_factor(t) and disc_factor(t), whose t was a policy month from inception,
    # are SEC's pricing_factor(k) and disc_factor(k), keyed by the policy month: the
    # comparison moves only a parameter named t, so S's keys reach them unmoved.  At stage
    # "EC" (M16) S's kinds are SEC's int codes, DEATH to MATURITY, which codes maps; S has
    # no claims total and no pols_if_at, so no twin_arg_map is needed.  S's label
    # accessors stay S's, called by reporting and T1 alone: shape(), sex(),
    # retention_basis() and crediting_basis() each return the column of its own name; and
    # S's two cells of a float rate, annuity_factor_certain(m, i) and accum_factor(m, i),
    # are SEC's engine cells, which T1 compares at S's arguments.  Every other S cell is
    # SEC's, at S's arguments.  C4's also, _immediate_c4_also, asks the count at both
    # timings and the claims at every kind.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..913: the life shape from issue_age_min, 45, to the limiting age, 110, 792
    #     months, bought future_horizon_mth, 120 months, after the valuation date, and the
    #     states read at t = proj_len(), 912, and the month after;
    #   k 0..792, the policy months the pricing at inception reads, the survival and the
    #     discount to the frame's end from inception;
    #   y 1..66, the policy years; x to 110, the attained ages, the table held from its
    #     first age.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, a premium
    # outside prem_pp_min to prem_pp_max, a term past the limiting age and omega_age above
    # omega_age_max, each naming the point, and Data a term off the contract's menus.
    "Immediate_KR_SEC": SecSpec(
        twin="Immediate_KR_S",
        derived=((1, 14), (1, 119), (1, 120), (1, 330), (1, 611), (3, 240), (5, 360),
                 (6, 13), (6, 108), (6, 119), (7, 60), (8, 60), (8, 121), (9, 60),
                 (9, 119), (10, 120)),
        future=((4, 120), (6, 13), (9, 13)),
        state={"policy_count": lambda s, d: s.pols_if_init(), **_IMMEDIATE_STATE},
        twin_state=_IMMEDIATE_STATE,
        exempt=frozenset({"result_pols", "charge_basis"}),
        c4_also=_immediate_c4_also,
    ),
    # Medical's state is ten columns (_MEDICAL_STATE above) and no companion
    # (KRLIB-SEC-PLAN.md §6.4): the renewal ledger of the policy year in force entering the
    # valuation month, read from S at that year, its office premium where the year is under
    # way and the rated claim of a year that closed at the valuation date.  pols_if_init
    # becomes policy_count (the default), and every S point is new business, so duration_of
    # is the default too.  The derived rows, each with what it is there for: the anchor cell
    # mid-year 1, 6, the mix all 2단계 and the bases the issue split; at its first renewal,
    # 12, made at t = 0, re-rating the year-1 bases and drawing the mix from year 1's rated
    # claim, a column; mid-year 3, 30, the first 무사고 year, its share a column; at 36, the
    # relativity live at t = 0, the 무사고 share of year 4 from band 1 of year 3, a column;
    # at 47, the decline at t = 0 and the renewal into year 5 at t = 1; at 60, the first
    # 재가입 and the utilisation band's step at t = 0; mid-year 6, 65, bands 4 and 5 held
    # and the discount cap binding in the year under way; and in its last month, 119, a
    # one-month frame and the maturity at t = 0.  Then the top-decile cell at 30, the public
    # truncation binding; the cell outside 국민건강보험 at 61, its rider's re-rate clipped
    # by the corridor at every renewal; the suspension point at 13, 중지 with the loop off;
    # the 급여-only point at 24, on an anniversary, its rider base 0 and its mix all
    # 1단계; the point without the 3대비급여 at 48, on an anniversary; the lower limit rung
    # at 72, on an anniversary; the point issued at 0 at 60, at its band step; and the point
    # issued at 65 at 100, late.  The future rows are the anchor cell issued 13 months after
    # the valuation date, more than a year on and off a valuation anniversary, so that the
    # months before issue read policy years -1 and 0, where a missing guard would show; and
    # the cell outside 국민건강보험 issued at the horizon, the longest frame, 240 months.
    #
    # Two more are read from S under References of its own (derived_refs), a 15% 비급여
    # trend, a 3% 급여 trend and a 6% age loading, which no row restated at the shipped
    # References holds: the anchor cell mid-year 6, 66, its bases, band mix, 무사고 share and
    # office premium carried from that history, and at its fifth renewal, 48, on an
    # anniversary, its bases and rated claim carried.  C2 projects them at the shipped
    # References, so the fingerprint freezes the premium path each carries, mid-year and on
    # an anniversary: the K14 rows (§4, after JPLIB-SEC-PLAN.md §4, *Settled by Medical's E
    # step*).  T2's splice grid is built from this spec in a temporary table, not
    # committed.
    #
    # T1 holds on Medical at any count: S charges nothing on the count at t = 0, its
    # commission a level rate on every premium.  It skips one S cell besides the default
    # three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_indemnity_medical_kr_sec.py compares the
    #     report itself with S's, on every column both hold.
    # From the C step (M10) it skips eight more, S's cells that a compiled model cannot hold
    # and SEC writes out where they are read, each reached by T1 through the cells that read
    # it, which T1 compares at every argument S evaluates:
    #   util_value(y, column): the utilisation table at a column named by text, SEC's seven
    #     readers, adm_rate to act_rate_mri, each reading its own array;
    #   sev_points(stream): a list of (cost, probability) pairs, which no C type holds, SEC's
    #     severity arrays read point by point, in sev_mean, the payments and the room charge;
    #   paid_out_per_visit(stream, floor, retain, trend) and paid_per_act(stream, trend):
    #     cells of a text and floats, which compile with a dict for a cache (R14), SEC's
    #     paid_clinic_visit(y), paid_hospital_visit(y), paid_np_visit(y), paid_physio_act(y),
    #     paid_inject_act(y) and paid_mri_act(y), each keyed by the year at whose trend its
    #     readers, the claims and check_annual_limits_resid, read it;
    #   shape_buckets(), shape_share(bucket) and shape_rel(bucket): a list, and two cells
    #     keyed by a bucket id the file gives, by which no cache can be sized, SEC's
    #     claim-shape vectors read by position in band_share and check_claim_shape_resid;
    #   band_of(amount): a cell of a float, written out in band_share's loop.
    # result_prem, which a point in force reports from the policy year under way at the
    # valuation date, is S's on a twin, whose years run from 1.  At stage EC (M10), S's
    # timings and kinds are SEC's int codes, BEF_NB to AFT_DECR and GE_IN to NP_THREE, which
    # codes maps, S's claims(t, None) and claims_ann_pp(y, None), the kind=None totals its
    # net_cf and check_indemnity_resid cache, are SEC's code ALL, and S's severity streams,
    # sev_mean("ge_in") to sev_mean("mri"), are SEC's codes SEV_GE_IN to SEV_MRI: the
    # spec's twin_arg_map, _medical_args, maps None to "ALL" and each stream to its code's
    # name, and codes maps them and the rest.  S's label accessor stays S's, called by
    # reporting and T1 alone: sex() returns the column of its own name.  Every other S cell
    # is SEC's, at S's arguments.  C4's also, _medical_c4_also, asks the count at every
    # timing and the claims at every kind and their total.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..1321: a cover of 100 years from issue_age_min, 0, to max_cover_age_max, 100,
    #     every frame ending by that age, issued future_horizon_mth, 120 months, after the
    #     valuation date, its month after, and the roll-forward's t + 1 there;
    #   y 1..100, the policy years of the longest cover, and its two 2-D caches of a kind
    #     and a band; b 1..5, a band's relativity; and stream 0..7, a severity stream.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max and a
    # max_cover_age above max_cover_age_max, each naming the point, and Data an annual limit
    # or a per-visit cap past the 표준약관's ceilings.
    "Medical_KR_SEC": SecSpec(
        twin="Medical_KR_S",
        derived=((1, 6), (1, 12), (1, 30), (1, 36), (1, 47), (1, 60), (1, 65), (1, 119),
                 (8, 30), (10, 61), (9, 13), (5, 24), (6, 48), (7, 72), (3, 60),
                 (4, 100)),
        future=((1, 13), (10, 120)),
        state=_MEDICAL_STATE,
        twin_state=_MEDICAL_STATE,
        exempt=frozenset({"result_pols", "util_value", "sev_points", "paid_out_per_visit",
                           "paid_per_act", "shape_buckets", "shape_share", "shape_rel",
                           "band_of"}),
        derived_refs={(1, 66): {"med_trend_np": 0.15, "med_trend_ge": 0.03,
                                "age_load": 0.06},
                      (1, 48): {"med_trend_np": 0.15, "med_trend_ge": 0.03,
                                "age_load": 0.06}},
        twin_arg_map=_medical_args,
        c4_also=_medical_c4_also,
    ),
    # WholeLife's state is the paying strand, policy_count (_whole_life_paying), measured
    # before the month's 부활; three columns (_WHOLE_LIFE_STATE above), the waived strand, a
    # second count beside policy_count, the loan and the account, each history where a
    # 가산금리 or a declared rate has moved since; the basis fixed at issue, three columns
    # (_WHOLE_LIFE_BASIS), each a Reference of S's the point now holds; and the 부활
    # pipeline, a long companion, reinstate_pipeline_sec.csv, keyed (point_id, lag), lag the
    # months before the valuation date of a month's lapses, at most S's literal 12, measured
    # before month d's 부활, the lives counted as the policies are, built by
    # _whole_life_pipeline, on the reinstatement points in force alone (KRLIB-SEC-PLAN.md
    # §6.2, *Decided* 1, 2 and 5).  pols_if_init becomes policy_count (the default), and
    # every S point is new business, so duration_of is the default too.  The derived rows,
    # each with what it is there for: the anchor cell at 15, the value first payable inside
    # policy year 2; at 84, the surrender charge's last month-end; at 239, the last premium,
    # the cliff at the close of t = 0; at 240, 납입완료, the full value and the 0.8%
    # ultimate lapse; at 911, a one-row frame, the terminal year's rate of 1; the 무해지
    # loan point at 108, a draw of 0 at t = 0; the 30년납 point at 360, its cliff; the
    # 전기납 point at 300, premiums for life and no cliff; the 저해지 loan point at 108, the
    # draw at t = 0, month 0 un-netted, at 300, the balance carried, and at 871, the loan
    # past the sum assured, every benefit 0 from t = 0; the waiver point at 120, the waived
    # strand carried, and at 240, the waiver's end at 납입완료; the bonus point at 83, the
    # 30-point spike at t = 0 and the bonus at its close, and at 85, the bonus carried as a
    # closed form; the 금리연동형 point at 240, its account carried; and the 부활 point at
    # 12, the first 부활, lag 12 returning at t = 0, at 30, twelve lags carried, at 179, the
    # 감액 at t = 0, three kinds of claim non-zero, at 180, the reduced contract, and at 191,
    # the reduction month's lapses returning at t = 0.  The future row is the 부활 point
    # issued 13 months after the valuation date: 부활, the 감액 and the flat lapse basis,
    # more than a year on and off a valuation anniversary, so that the months before issue
    # read policy years -1 and 0, where a missing guard would show.  T2's splice grid is
    # built from this spec in a temporary table, not committed.
    #
    # T1 holds on WholeLife at any count: S charges acquisition and the initial commission
    # on the count at t = 0, which on a point issued then is the count issued, as SEC
    # charges them on pols_new_biz.  It skips two S cells besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_whole_life_kr_sec.py compares the
    #     report itself with S's, on every column both hold.
    #   annuity_due: S's a-due(y, n), which S asks along two bands, n = m from the issue
    #     age, y + n = x + m, which its 연납순보험료 reads, and n = 20 from it, y + n = x + 20,
    #     which its 20년납 연납순보험료 reads, the two coinciding only at m = 20.  From the C
    #     step (M4) SEC holds each band as a cell of the age (R15), annuity_due(y) and
    #     annuity_due_20yr(y), and an arg map, which sees no point, cannot route one S
    #     cell's keys to two SEC cells by the point's band.  T1 compares prem_net_level_pp
    #     and prem_net_20yr_pp, which read them, and test_whole_life_kr_sec.py holds each
    #     SEC cell to S's annuity_due at every key of its band, by float.hex.
    # S's three References of the basis, prem_int_rate, min_guar_rate and loan_spread, are
    # cells of SEC's, which T1 does not see, S holding no cell of those names; every cell
    # that reads them T1 compares.  At stage "EC" (M4), S's timings and kinds are SEC's int
    # codes, BEF_NB to AFT_DECR and DEATH to REDUCTION, which codes maps, and S's
    # claims(t, None) keys, the kind=None total its net_cf caches, are SEC's code ALL; S's
    # annuity_due_mth(u, n) and annuity_due_acc_mth(u, n), asked along one band each, are
    # SEC's cells of u alone: the spec's twin_arg_map, _whole_life_twin_args, maps None to
    # "ALL" and (u, n) to (u,), and codes maps the strings.  S's label accessors stay S's,
    # called by reporting and T1 alone: sex(), int_basis() and lapse_basis() each return
    # the column of its own name.  Every other S cell is SEC's, at S's arguments.  C4's
    # also, _whole_life_c4_also, asks the count at every timing, the claims at every kind
    # and their total, and the premiums paid at every month-end.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..1,333: a 1,212-month cover from issue_age_min, 15, to omega_age_max, 115,
    #     issued future_horizon_mth, 120 months, after the valuation date, its month after,
    #     and the roll-forward's t + 1 there;
    #   d and u 0..1,212, the policy month-end and month; y 0..115, the attained age, to
    #     the terminal age, the EPV loops reading no age past it; and lag 0..12, the
    #     pipeline.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, a sum assured
    # outside sum_assured_min to sum_assured_max and a table whose terminal age passes
    # omega_age_max, each naming the point, and Data a payment term or a unit of cover off
    # the contract's menus.
    "WholeLife_KR_SEC": SecSpec(
        twin="WholeLife_KR_S",
        derived=((1, 15), (1, 84), (1, 239), (1, 240), (1, 911), (3, 108), (4, 360),
                 (5, 300), (6, 108), (6, 300), (6, 871), (7, 120), (7, 240), (8, 83),
                 (8, 85), (9, 240), (10, 12), (10, 30), (10, 179), (10, 180), (10, 191)),
        future=((10, 13),),
        state={"policy_count": _whole_life_paying, **_WHOLE_LIFE_STATE},
        twin_state={**_WHOLE_LIFE_BASIS, **_WHOLE_LIFE_STATE},
        exempt=frozenset({"result_pols", "annuity_due"}),
        companions={"reinstate_pipeline_sec.csv": _whole_life_pipeline},
        twin_arg_map=_whole_life_twin_args,
        c4_also=_whole_life_c4_also,
    ),
    # VA's state is a fund value for each fund the S model's fund table holds, a column
    # fund_pp_init_<j> built from the S model the generator reads (model_state, _va_funds),
    # as uslib's VA takes its subaccounts; and four columns per contract (_VA_STATE above),
    # the strike of both guarantees, the 중도인출 to date and, on a row valued after the
    # 연금개시, the payout pair, the 연금 연액 struck then and the count that annuitised, a
    # count beside policy_count (KRLIB-SEC-PLAN.md §6.9; §9 items 10 and 13).  No companion:
    # the funds are a row's few columns, and return_scenario.csv has no month to re-base,
    # so every row keeps S's scenario_id (§6.9, *Decided* 1).  The gross premiums paid,
    # which the ten-year cap reads beside the withdrawals, are summed from issue in S's
    # order and take no column (*Decided* 3).  pols_if_init becomes policy_count (the
    # default), S's pols_if(d) on a derived row, BEF_DECR, and every S point is new
    # business, so duration_of is the default too.  The derived rows, each with what it is there for: the
    # anchor cell at its first anniversary, 12; at 84, the GMAB premium charge's first month
    # off and the surrender charge run off; at 120, 납입완료 in month 0, the deduction
    # stepping up; at 205, the month after the de-risking at T - 36, the funds 80/20
    # against a 50/50 allocation; at 240, the 연금개시 in month 0, the transfer and the
    # annuity struck from the opening funds and strike; at 300, inside the 보증기간, the
    # annuity and the annuitised count carried; at 361, past it, the survivors alone owed;
    # and in its last month, 959, a one-row frame, the survivors carried out at t = 0; the
    # low path's point at its 연금개시, 240, the GMAB in the money struck in month 0; the
    # 5년납 point at 60, paid up, its surrender charge at the statutory cap; the =12년
    # rung's point in payout, 145; the 추가납입 point at 121, paid up; the 중도인출 point a
    # month after its first withdrawal, 133, the strike re-based, and at its second, 144, a
    # withdrawal in month 0; and the min_guar point in payout inside its 보증기간, 200, at
    # its floor.  The future rows are the anchor issued 13 months after the valuation date,
    # more than a year on and off a valuation anniversary, so that the months before issue
    # read policy years -1 and 0, where a missing guard would show, and the 중도인출 point
    # 25 months on.  T2's splice grid is built from this spec in a temporary table, not
    # committed, with its variants: no row of the committed table reads the withdrawals to
    # date or the gross premiums at the shipped References, point 9's first withdrawal
    # falling after the ten-year window closes, so the cap is held by T2's variants, which
    # read it and bind it, and at C by C4 on them (JPLIB-SEC-PLAN.md §4, *Decided at the
    # review of M13*); a derived_refs row would freeze no path, the fingerprint projecting
    # it at the shipped References, at which the window is closed.
    #
    # T1 holds on VA at any count: S charges its acquisition expense on its count at t = 0,
    # which on a point issued then is the count issued, as SEC charges it on pols_new_biz.
    # It skips one S cell besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_variable_annuity_kr_sec.py compares the
    #     report itself with S's, on every column both hold.
    # At stage EC (M18), S's timings, instants and kinds are SEC's int codes, BEF_NB to
    # AFT_DERISK and DEATH to MATURITY, which codes maps, and S's claims(t, None) keys, the
    # kind=None total its net_cf caches, are SEC's code ALL: the spec's twin_arg_map,
    # _va_args, maps None to "ALL", and codes maps it and the rest.  S's label accessors
    # stay S's, called by reporting and T1 alone: policy_id(), sex(), fund_set(),
    # scenario_id() and crediting_basis() each return the column of its own name; and S's
    # fund_ids(), a tuple, and charge_rate(line), of a line's name, are SEC's engine cells,
    # fund_ids a list of the same ids, which T1 compares element by element, at S's
    # arguments.  Every other S cell is SEC's, at S's arguments.  C4's also, _va_c4_also,
    # asks the count at every timing, the account and each fund at every instant, the
    # claims at every kind and their total, and the payout's crediting rate at every year of
    # the factor.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..1,381: the frame from issue_age_min, 15, to omega_age_max, 120, 1,260 months,
    #     issued future_horizon_mth, 120 months, after the valuation date, its month after,
    #     and the roll-forward's t + 1 there;
    #   m 0..1,259, the policy months the premiums paid to date read from issue;
    #   k 0..74, the years of the payout from annuity_age_min, 45, to omega_age_max;
    #   x 15..119, the attained ages a frame reads; y 1..105, the policy years;
    #   j 1..7 and pos 0..6, a fund's id and its position in its set, to fund_id_max, 7.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, a 연금개시나이
    # outside annuity_age_min to annuity_age_max or at omega_age, a 기본보험료 above
    # basic_prem_pp_max, a 추가납입 ratio above addl_prem_cap_ratio, a fund set holding a
    # fund id past fund_id_max and a fund set below the ladder at issue, each naming the
    # point, and Data a 납입기간 off the menu and a deferral after 납입완료 below the
    # contract's minimum.
    "VA_KR_SEC": SecSpec(
        twin="VA_KR_S",
        derived=((1, 12), (1, 84), (1, 120), (1, 205), (1, 240), (1, 300), (1, 361),
                 (1, 959), (4, 240), (6, 60), (7, 145), (8, 121), (9, 133), (9, 144),
                 (10, 200)),
        future=((1, 13), (9, 25)),
        state=_VA_STATE,
        exempt=frozenset({"result_pols"}),
        model_state=_va_funds,
        twin_arg_map=_va_args,
        c4_also=_va_c4_also,
    ),
    # Cancer's state is six columns (_CANCER_STATE above) and the diagnosed cohorts, a
    # long companion, diag_cohorts_sec.csv, keyed (point_id, lag), lag the months since a
    # cohort's diagnosis, 1 to 60, two shares of the count in force, the 일반암 / 고액암 and
    # the 특정소액암 lives, each carried to the valuation instant on its own buckets'
    # survival, built by _cancer_cohorts (KRLIB-SEC-PLAN.md §6.5, *Decided* 1): a vector
    # whose length S's formulas fix, five select years of twelve months, sparse to
    # min(60, d - W) while it fills.  pols_if_init becomes policy_count (the default), and
    # every S point is new business, so duration_of is the default too.  The derived rows,
    # each with what it is there for: the anchor cell inside its 면책기간, 2, cover attaching
    # at t = 1; at its first anniversary, 12, the 감액기간 ending at t = 0, nine lags; at 16,
    # the first graduation, of the month-3 cohort, at the valuation instant, held in bucket
    # 2; at 63, the companion full and its oldest cohort leaving for the ultimate at t = 1;
    # at 64, the ultimate opened; at 240, the 20년납 end at t = 0, premiums stopping, the
    # lapse stepping and the 미지급형 value jumping from nil; at 447, the account exhausted
    # at t = 0; and in its last row, 720, the 100세 계약해당일 alone.  Then the female anchor
    # at 64; the 갱신형 point at 120, its first renewal at t = 0, its 전기납 payment on the
    # cover from issue; the 24-month 감액기간's end at 24; the longest cover's last row,
    # 1020; the 10년납 end at 120; the diagnosis-only 전기납 point's last row, 540; the
    # point without the diagnosis module at 64; the 표준형 surrender charge run off at 84 and
    # the no-waiver 표준형 point's payment end, its diagnosed lives paying and lapsing, at
    # 240; and the 30년납 end at the 70% 유사암 ratio, 360.  The future row is the no-waiver
    # 표준형 point issued 13 months after the valuation date, more than a year on and off a
    # valuation anniversary, so that the months before issue read policy years -1 and 0,
    # where a missing guard would show.
    #
    # At the shipped References the repricing rate is 0, so one more row is read from S
    # under a References of its own (derived_refs): the 갱신형 point at 245 under
    # renew_reprice_rate 0.05, its two renewals' factor, 1.1025, carried.  C2 projects it at
    # the shipped References, so the fingerprint freezes the repricing that history gives
    # and no Reference rebuilds (§4, after JPLIB-SEC-PLAN.md §4, *Settled by Medical's E
    # step*).  T2's splice grid is built from this spec in a temporary table, not committed.
    #
    # T1 holds on Cancer at any count: S charges acquisition and the initial commission on
    # the count at t = 0, unscaled by the validity adjustment, which on a point issued then
    # is the count issued, as SEC charges them on pols_new_biz; and every count of lives is
    # policy_count() times a share, the shares S's own recursions on S's own products, so
    # that at the count every S point carries, one policy, every cell is S's float.  It
    # skips one S cell besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_cancer_kr_sec.py compares the report
    #     itself with S's, on every column both hold.
    # At stage EC (M12), S's timings and kinds are SEC's int codes, BEF_NB to AFT_DECR and
    # DIAG_GEN to MATURITY, which codes maps, and S's claims(t, None) keys, the kind=None
    # total its net_cf caches, are SEC's code ALL; S's two lower-case families, the tier of
    # excess_hazard, benefit_ratio and tier_wait_months, "high" to "similar", and the column
    # of tier_share, "minor_share" to "similar_share", are SEC's codes HIGH to SIMILAR and
    # MINOR_SHARE to SIMILAR_SHARE: the spec's twin_arg_map, _cancer_args, maps None to
    # "ALL" and each lower-case name to its code's, and codes maps them and the rest.  S's
    # label accessors stay S's, called by reporting and T1 alone: policy_id(), sex(),
    # chassis(), waiver_trigger() and cv_form() each return the column of its own name.
    # Every other S cell is SEC's, at S's arguments.  C4's also, _cancer_c4_also, asks the
    # count at every timing, the claims at every kind and their total and claims_frac at the
    # seven it takes, the graduations' counts at each bucket that graduates, the excess
    # hazard at each diagnosed state and bucket, and each tier's 면책기간.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..1142: the 100세 계약해당일 from issue_age_min, 15, a frame of 1,021 months,
    #     issued future_horizon_mth, 120 months, after the valuation date, its month after,
    #     and the roll-forwards' t + 1 there;
    #   k 1..6, the select buckets, the ultimate the sixth, beside t in the buckets' cells
    #     and the tier in the survival's, and alone in the care table's; lag 1..60, the
    #     companion; the tier 0..3 and the tier share 0..2, codes;
    #   attained ages 15 to 100, the mortality table held to them, read by no cache.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, an expiry
    # above expiry_age_max and a mortality table that does not hold every age between,
    # each naming the point, and Data a 보험기간, a 납입기간, a 면책기간 or a 감액기간 off the
    # contract's menus.
    "Cancer_KR_SEC": SecSpec(
        twin="Cancer_KR_S",
        derived=((1, 2), (1, 12), (1, 16), (1, 63), (1, 64), (1, 240), (1, 447), (1, 720),
                 (2, 64), (3, 120), (4, 24), (5, 1020), (6, 120), (7, 540), (8, 64),
                 (9, 84), (9, 240), (10, 360)),
        future=((9, 13),),
        state=_CANCER_STATE,
        twin_state=_CANCER_STATE,
        exempt=frozenset({"result_pols"}),
        companions={"diag_cohorts_sec.csv": _cancer_cohorts},
        derived_refs={(3, 245): {"renew_reprice_rate": 0.05}},
        twin_arg_map=_cancer_args,
        c4_also=_cancer_c4_also,
    ),
    # LTC's state is four shares (_LTC_STATE above), the three compartments and the rider's
    # ledger, the basis fixed at issue (_LTC_BASIS above), and the annuity cohorts in
    # payment, a long companion, ann_cohorts_sec.csv, keyed (point_id, z), z the months
    # since a cohort's 진단확정일, 1 to min(n_A - 1, d - W), two counts and an amount a
    # cohort, the lives alive in care, the lives its block under way is paid on and its
    # frozen monthly amount, built by _ltc_cohorts (KRLIB-SEC-PLAN.md §6.6): a vector whose
    # length the point decides, its 간병연금 cap and its 보장개시일.  The counts are counts
    # beside policy_count, never a ratio to it (§9 item 13): inside the guarantee a cohort's
    # paid lives include those who have died.  pols_if_init becomes policy_count (the
    # default), and every S point is new business, so duration_of is the default too.  The
    # derived rows, each with what it is there for: the anchor cell a month into cover, 4,
    # one cohort in its guarantee and its 감액; at 16, the first cohort's first test a month
    # old, its paid lives past its live ones, the cohort certified at 4 tested at the
    # valuation instant, and the cohorts halved across the 감액's end; at 122, the window
    # full, the oldest cohort's last instalment at t = 0; at 130, mid-year, every residue of
    # z; at 240, the 20년납 end at t = 0, the premium stopping, the account's branch, the
    # 미지급형 cliff and the ultimate lapse; at 300, age 65, the sub-65 carry-down ending; and
    # at its 만기 instant, 600, a frame of one row (§6.6, *Decided* 1).  Then the point
    # without the annuity at 120, the progression's cap binding and age 65; the rider's g6
    # point at 16, its ledger a month old, and at 420, the longest cover at 65; the g1
    # half_during point at its 10년납 end, 120, every cohort since cover attached in the
    # window; the 60-month cap's point at 63, its window full, on the level lapse, and at
    # 84, its 해약공제 run off; the loaded rider's point on g3 a month past 65, 181; and the
    # 180-day point inside its 보장개시일, 3, voids in months 0 to 2, at 25, its two-year
    # 감액 just ended, and at 500, the progression's cap binding.  The future rows are the
    # anchor and the 180-day point issued 13 months after the valuation date, more than a
    # year on and off a valuation anniversary, so that the months before issue read policy
    # years -1 and 0, where a missing guard would show, and the second's wait is rebased.
    #
    # No row is read from S under References of its own: every path a ledger decides binds
    # at the shipped References but one, the rider's min, which binds only on a heavy lapse
    # table, a file no derived row can set.  T2's heavy-lapse variant holds it, and at C, C4
    # bit for bit on it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M13*).  T2's splice
    # grid is built from this spec in a temporary table, not committed.
    #
    # T1 holds on LTC at any count: S charges acquisition and the initial commission once at
    # t = 0, which on a point issued then is the count issued, as SEC charges them on
    # pols_new_biz; and every count of lives is policy_count() times a share, the shares S's
    # own recursions on S's own products, so that at the count every S point carries, one
    # policy, every cell is S's float.  It skips one S cell besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_long_term_care_kr_sec.py compares the
    #     report itself with S's, on every column both hold.
    # At stage "EC" S's timings and kinds are SEC's int codes, which codes() maps; S's
    # kind=None total its net_cf caches, claims(t, None), is SEC's code ALL, S's
    # care_surv(s, t) SEC's care_surv(t, t - s), and a whole-float age S passes a cell of
    # the age-keyed basis its int: the spec's twin_arg_map, _ltc_twin_args (M14).  S's
    # prev_param(name), lapse_param(name), dem_param(name), share_ge_at(grade, x),
    # share_slope_at(grade, x) and av_ratio_at(fraction), of a text or fractional
    # parameter, are SEC's engine cells, which no compiled cell calls, Data holding their
    # values and the projection reading the grade shares and the run-off at int keys of its
    # own: T1 compares each at every argument S's sweep asks.  S's label accessors stay
    # S's, called by reporting and T1 alone.  Every other S cell is SEC's, at S's
    # arguments.  C4's also, _ltc_c4_also, asks the count at every timing and the claims at
    # every kind and their total.
    #
    # The C step sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..962: the 100세만기 from issue_age_min, 30, a frame of 841 rows, issued
    #     future_horizon_mth, 120 months, after the valuation date, the month after it and
    #     the roll-forward's t + 1 there;
    #   z 1..instalments_max - 1, the companion; (t, k), care_surv, k 0..108, in an outer
    #     size of its own, 964; (t, z), ann_carried, 119 by 120, t at most 118 where a
    #     cohort carried in is paid;
    #   x 0..100, the ages a frame reads, the mortality table held from its first age in
    #     Data; m 0..840, the policy months of the account's accumulation and run-off.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, a term age
    # above term_age_max, a cap off whole years or past instalments_max and a guarantee off
    # whole years or past the cap, each naming the point, and Data a term at or below the
    # issue age and a 납입기간 of 0 or past the cover.
    "LTC_KR_SEC": SecSpec(
        twin="LTC_KR_S",
        derived=((1, 4), (1, 16), (1, 122), (1, 130), (1, 240), (1, 300), (1, 600),
                 (4, 120), (5, 16), (5, 420), (6, 120), (7, 63), (7, 84), (8, 181),
                 (9, 3), (9, 25), (9, 500)),
        future=((1, 13), (9, 13)),
        state={**_LTC_BASIS, **_LTC_STATE},
        twin_state={**_LTC_BASIS, **_LTC_STATE},
        exempt=frozenset({"result_pols"}),
        companions={"ann_cohorts_sec.csv": _ltc_cohorts},
        twin_arg_map=_ltc_twin_args,
        c4_also=_ltc_c4_also,
    ),
    # Pension's state is nine columns per policy (_PENSION_STATE above): on every row in
    # force the annuitant's survival and the premiums paid; in the deferral the
    # 계약자적립액, the loan after its draw and the dividends on a 배당 row; and in payment
    # what S struck at its 연금개시일, the 연금연액 B, the 평가액 it was bought with, on a
    # 종신연금형 row inside its guarantee the survival to the 연금개시일, and on a ratchet row
    # the vintage struck (KRLIB-SEC-PLAN.md §6.8, *Decided* 3; §9 item 10).  Two columns
    # are the basis fixed at issue (_PENSION_BASIS), the 연금사망률 filed at 가입 and the
    # 최저보증이율 ladder, each S's on every row (*Decided* 2; §9 item 11).  S's
    # rate_scenario is renamed decl_path_id, the path of 공시이율 the row reads on the
    # valuation clock in a companion, decl_rate_table_sec.csv, keyed (decl_path_id,
    # from_mth): S's scenario itself on a twin, re-based to d on a row restated at d,
    # "{scenario}-M{d}", and to -k on a row issued k months on, "{scenario}-F{k}", the
    # copy keeping S's provenance (*Decided* 1; KR5).  A second companion,
    # guar_rate_table_sec.csv, keyed (guar_ladder, from_year), holds S's ladder under its
    # key, modal, its provenance kept.  pols_if_init becomes policy_count (the default),
    # S's pols_if(d) on a derived row, the contracts with an obligation open, and every S
    # point is new business, so duration_of is the default too.  The derived rows, each
    # with what it is there for: the anchor cell at its first anniversary, 12; at 84, the
    # 계약체결비용's end in month 0; at 125, past the ladder's last step; at 240, 납입완료 in
    # month 0; at 299, the last surrender month, paid CV(300); at 300, the 연금개시일 in
    # month 0, B struck from the opening fund; at 301, in payment inside the guarantee, B
    # and the survival to the switch carried; at 420, the first month past the guarantee,
    # the ratio from the valuation date; and at 965, in the terminal year's spread.  The
    # female life form in payment, 301; the point with no gap at 240, 납입완료 and the
    # switch at once, and at 481, past its 20-year guarantee; the 20-year certain point in
    # payment, 421, and at its last instalment, 659, the maturity at t = 0; the savings
    # vector at 125, and the 10-year certain point in payment at 361, the 연금수령한도
    # binding in its sixth payment year; the floor scenario's point at 30, credited at the
    # 1.25% floor, at 60, the 100.1% floor binding in month 0, and at 61, the limit at 12%;
    # the commencement vintage in payment, 301; the hybrid point at 30, inside its 3.5%
    # 확정이율 and the 해약공제액's run-off, and at 61, past both; and the every-module point
    # in its 납입유예, 100, at the loan's draw in month 0, 180, with the loan and the
    # dividends carried, 200, at its 연금개시일, 324, the loan and dividends netted and no
    # floor, in payment under the ratchet, 325, and at its guarantee's end, 444.  The
    # future rows are the hybrid point issued 13 months after the valuation date, its path
    # re-based, more than a year on and off a valuation anniversary, so that the months
    # before issue read policy years -1 and 0, where a missing guard would show; and the
    # every-module point 25 months on.  T2's splice grid is built from this spec in a
    # temporary table, not committed.
    #
    # T1 holds on Pension at any count: S charges acquisition and the initial commission
    # on the count at t = 0, which on a point issued then is the count issued, as SEC
    # charges them on pols_new_biz.  It skips two S cells besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_pension_savings_kr_sec.py compares the
    #     report itself with S's, on every column both hold.
    #   rate_scenario: SEC's column and cell are decl_path_id, renamed for the path they
    #     name on the valuation clock; on a twin its value is S's scenario, and every cell
    #     that reads it, decl_rate first, T1 compares.
    #   mort_table_name: S's names the annuitant table the annuity is struck on by its key,
    #     text; from the C step (M20) SEC's names it by its code, ANNUITANT_ISSUE or
    #     ANNUITANT_REVISED, which no comparison of S's text can map (R10), and
    #     test_pension_savings_kr_sec.py holds each code to the key S names on every twin.
    # At stage EC (M20), S's timings, instants and kinds are SEC's int codes, BEF_NB to
    # AFT_INT and ANNUITY to LAPSE, which codes maps; S's claims(t, None) keys, the
    # kind=None total its net_cf caches, are SEC's code ALL; and S's table keys are SEC's
    # table codes: the spec's twin_arg_map, _pension_args, maps None to "ALL" and each
    # table's key to its capitals, and codes maps them and the rest.  S's label accessors
    # stay S's, called by reporting and T1 alone: sex(), payout_form(), mort_vintage() and
    # lapse_basis() each validate and return the column of its own name.  S's
    # pricing_basis(item), expense_basis(item), tax_basis(item) and mort_anchor(table,
    # item), of an item's name, are SEC's engine cells, which no compiled cell calls, Data
    # holding each item and each table's parameters as numbers: T1 compares each at every
    # argument S's sweep asks.  Every other S cell is SEC's, at S's arguments.  C4's also,
    # _pension_c4_also, asks the count at every timing, the fund at every instant, the
    # claims at every kind and their total and the two charge schedules at every policy
    # month of the premium term.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..1,573: the 종신연금형 from issue_age_min, 0, to the terminal age omega_age_max,
    #     120, 1,452 months, issued future_horizon_mth, 120 months, after the valuation
    #     date, its month after, and the roll-forward's t + 1 there;
    #   (t, timing) and (t, kind) one inner width, 7; m 0..1,451, the policy months of the
    #     longest frame from issue, which the charge schedules are asked at in cover;
    #   table 0..1, the two table codes, and (table, x) 2 by 121, the ages 0 to 120.
    # proj_len() refuses an issue age below issue_age_min, a 연금개시나이 outside
    # annuity_start_age_min to annuity_start_age_max, a table whose terminal age passes
    # omega_age_max and a guarantee past the terminal age, each naming the point, and Data
    # a 납입기간, a certain period or a guarantee off the contract's menus, and a pricing
    # table's holiday_max_years past Data.holiday_max_years_max, 3, the longest 납입유예
    # the caches are sized for, which lengthens the 확정기간연금형's frame (M20's review,
    # finding 1).
    "Pension_KR_SEC": SecSpec(
        twin="Pension_KR_S",
        column_map={"rate_scenario": "decl_path_id"},
        derived=((1, 12), (1, 84), (1, 125), (1, 240), (1, 299), (1, 300), (1, 301),
                 (1, 420), (1, 965), (2, 301), (3, 240), (3, 481), (4, 421), (4, 659),
                 (5, 125), (5, 361), (6, 30), (6, 60), (6, 61), (7, 301), (8, 30),
                 (8, 61), (9, 100), (9, 180), (9, 200), (9, 324), (9, 325), (9, 444)),
        future=((8, 13), (9, 25)),
        state={**_PENSION_STATE,
               "decl_path_id": lambda s, d: f"{s.rate_scenario()}-M{d}"},
        twin_state={**_PENSION_BASIS, "lives_if_init": _PENSION_STATE["lives_if_init"]},
        future_state={"decl_path_id": lambda s, k: f"{s.rate_scenario()}-F{k}"},
        exempt=frozenset({"result_pols", "rate_scenario", "mort_table_name"}),
        companions={"decl_rate_table_sec.csv": _pension_paths,
                    "guar_rate_table_sec.csv": _pension_ladders},
        twin_arg_map=_pension_args,
        c4_also=_pension_c4_also,
    ),
    # CI's state is the pre-CI count, policy_count, S's pols_if_pre(d) and not its pols_if(d),
    # which counts the post-CI policies too; two columns (_CI_STATE above), the 장해 50%+
    # waived share of that count and the loan, history where a rate has moved since; the
    # basis fixed at issue, two columns (_CI_BASIS), each a Reference of S's the point now
    # holds; and the post-CI cohorts, a long companion, ci_cohort_sec.csv, keyed (point_id,
    # s, reduced), s the policy month-end a cohort's acceleration was paid at and reduced its
    # 감액 flag, one row for each cohort holding lives at the valuation instant, its count, a
    # stock beside policy_count, and the nominal residual its claim fixed, built by
    # _ci_cohorts, as many rows as the point's duration decides, up to 1,032
    # (KRLIB-SEC-PLAN.md §6.3, *Decided* 1, 4 and 7).  pols_if_init becomes policy_count (the
    # default), and every S point is new business, so duration_of is the default too.  The
    # derived rows, each with what it is there for: the anchor cell past its first
    # anniversary, 13, a waived share carried, renewal commission at t = 0, 23 cohorts,
    # the ten 감액 ones among them; the female all-trigger point at 98, the cohort loop's
    # first month, twelve 감액 cohorts at 60% beside full ones at 20%; the anchor at 211,
    # where the 감액 cohorts cross the floor and the loop closes; at 240, 납입완료 at the
    # valuation date, its step at month 0's close, 250 cohorts; the loan point at 145, a
    # month after its draw, a balance carried, and at 425, where the loan passes the least
    # nominal and the post-CI deaths are netted cohort by cohort; the best-estimate point at
    # 840, CI cover ending at the valuation date, its latest cohorts' nominals off the 110%
    # floor of the account; the youngest point at 1,020, the longest companion, at CI
    # cover's end; and the anchor in its last month, 851, a one-row frame whose post-CI
    # policies have all left, so that it carries no cohort.  The future row is the loan
    # point issued 13 months after the valuation date: more than a year on and off a
    # valuation anniversary, so that the months before issue read policy years -1 and 0,
    # where a missing guard would show, its draw 157 months on.  T2's splice grid is built
    # from this spec in a temporary table, not committed.
    #
    # One more is read from S under a Reference of its own (derived_refs): the loan point at
    # 300 from S at a 6% 보험계약대출이율, its balance carried from that history, which no row
    # restated at the shipped References holds.  Its i_loan column is its twin's, 4%, so C2
    # projects the balance from the valuation date at 4% and freezes the history it carries:
    # the K14 row (§4, after JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).
    #
    # T1 holds on CI at any count: S charges acquisition and the initial commission on the
    # count at t = 0, which on a point issued then is the count issued, as SEC charges them
    # on pols_new_biz.  It skips five S cells besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_ci_insurance_kr_sec.py compares the
    #     report itself with S's, on every column both hold;
    #   ci_cohort_ids: a list of S's signed labels (R10), which SEC drops: its loops run over
    #     the cohorts carried and the months since, in S's order;
    #   pols_if_ci_at, resid_db_pp and ci_cohort_entrants: S's cells keyed by a month and a
    #     signed label, which SEC drops, a cohort's count and payable residual formed inside
    #     the loops that read them, so that no cache is keyed by a month and a cohort
    #     (§6.3, *C*); every cell that reads them, the loops' totals among them, T1
    #     compares.
    # S's two References of the basis, prem_int_rate and i_loan, are cells of SEC's, which
    # T1 does not see, S holding no cell of those names; every cell that reads them T1
    # compares.  SEC's twin_arg_map, _ci_labels, reads S's signed label as SEC's label and
    # flag.  At stage EC (M6), S's timings, kinds and causes are SEC's int codes, BEF_NB to
    # AFT_DECR, CI to LAPSE_CI and CANCER to LTC, the flag FULL or REDUCED, which codes maps,
    # the causes once _ci_labels has put them in capitals, and S's claims(t, None) keys,
    # the kind=None total its net_cf caches, are SEC's code ALL, which _ci_labels maps to
    # "ALL".  S's label accessors stay S's, called by reporting and T1 alone: sex(),
    # first_year_scope() and lapse_basis() each return the column of its own name.  Every
    # other S cell is SEC's, at S's arguments.  C4's also, _ci_c4_also, asks the count at
    # every timing and the claims at every kind and their total.
    #
    # Phase 2 sizes its caches from the contract (spec_sec.py holds each derivation):
    #   t 0..1,273: a 1,152-month cover from issue_age_min, 15, to omega_age_max, 110,
    #     issued future_horizon_mth, 120 months, after the valuation date, its month after,
    #     and the roll-forward's t + 1 there;
    #   u and d 0..1,152, the policy month and month-end; s 1..1,152, a cohort's label,
    #     which result_val reads to the last month-end, with its flag; y 0..110, the
    #     attained age, with the cause; and j 1..1,032, a point's carried cohorts, CI cover
    #     from 15 to ci_cover_end_age, 100, and the twelve 감액 labels.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, a sum assured
    # outside sum_assured_min to sum_assured_max and a table whose terminal age passes
    # omega_age_max, each naming the point, and Data a payment term, a 선지급 비율 or a floor
    # multiple off the contract's menus.
    "CI_KR_SEC": SecSpec(
        twin="CI_KR_S",
        derived=((1, 13), (4, 98), (1, 211), (1, 240), (7, 145), (7, 425), (9, 840),
                 (5, 1020), (1, 851)),
        future=((7, 13),),
        state={"policy_count": lambda s, d: s.pols_if_pre(d), **_CI_STATE},
        twin_state={**_CI_BASIS, "waived_frac_init": lambda s, d: 0.0,
                    "loan_pp_init": lambda s, d: 0.0},
        exempt=frozenset({"result_pols", "ci_cohort_ids", "pols_if_ci_at", "resid_db_pp",
                          "ci_cohort_entrants"}),
        companions={"ci_cohort_sec.csv": _ci_cohorts},
        twin_arg_map=_ci_labels,
        derived_refs={(7, 300): {"i_loan": 0.06}},
        c4_also=_ci_c4_also,
    ),
    # Child's state is the paying strand, policy_count, S's pols_pay(d); five columns
    # (_CHILD_STATE above), the waived strand, a second count beside policy_count, and the
    # four once-only ledgers, each history S rebuilds from today's 계약자 mortality and
    # incidences; and the 표준해약공제액 fixed at issue (_CHILD_CAP), on every row in force
    # (KRLIB-SEC-PLAN.md §6.7, *Decided* 2, 5 and 6).  No companion: lapse is absorbing,
    # with no 부활, and no selective lapse reads a share of the issued cohort.
    # pols_if_init becomes policy_count (the default), and every S point is new business,
    # so duration_of is the default too.  The derived rows, each with what it is there for:
    # the anchor cell in utero, 3, the void and both premium streams at t = 0, the waived
    # strand 0.00021 of the block from the 계약자's limb alone; at its birth month, 5, the
    # module's birth limb and its block's first month at t = 0, cover attaching; at 17, the
    # P코드 carve-out lifting at t = 0, the module's premium ended a month before; at 36, the
    # 누수 gate shut at t = 0 to 2; at 83, the surrender charge's last month in the account;
    # at 240, 납입완료 at t = 0, the premium, both waivers and renewal commission ending and
    # the ultimate lapse; at 900, the ledgers draining; at 1020, the taper's first node; and
    # at 1200, the terminal 계약해당일, a frame of one row maturing at nil.  Then the
    # 미지급형 point at its cliff, 240; the graded point at the ladder's first step, 264,
    # the 계약자's waiver on a point issued at 0; the female 110세만기 태아 point at its
    # module's last premium month, 14, the block's last month; the point issued at 15 in the
    # 면책기간's last month, 2, the 감액기간 open; the point issued at 30 on the broad
    # definitions and the flat lapse basis, 300, its ledgers 4.4% of its diagnoses if
    # dropped; the 30세만기 point in its last month of cover, 359; and the 30년납 태아 point
    # at the 2026 discount's last month, 11, at a mortality factor of 1.1, and at its
    # 납입완료, 360.  The future rows are the anchor issued 13 months after the valuation
    # date, more than a year on and off a valuation anniversary, so that its pre-birth
    # months and the months before issue run on the valuation clock and read policy years
    # -1 and 0, where a missing guard would show; and the female 110세만기 태아 point issued
    # at the horizon, 120 months on, the longest frame, 1,441 months.
    #
    # At the shipped References the 13-month limb of the cap binds on every point, so one
    # more row is read from S under a Reference of its own (derived_refs): the point issued
    # at 30 at 24, under surr_chg_cap_months 100, where the formula limb binds and the
    # account reads the cap from month 22.  C2 projects it at the shipped References, and
    # the cap carried is read whatever the Reference, so the fingerprint freezes the path
    # that history gives and no Reference rebuilds (§4, after JPLIB-SEC-PLAN.md §4,
    # *Settled by Medical's E step*).  T2's splice grid is built from this spec in a
    # temporary table, not committed.
    #
    # T1 holds on Child at any count: S charges acquisition and the initial commission on
    # its count at t = 0, which on a point issued then is the count issued, as SEC charges
    # them on pols_new_biz; and every flow reads the two strands, which S's own recursions
    # run from the count issued.  It skips seven S cells besides the default three:
    #   result_pols: SEC's gains pols_new_biz, the count D5 puts there, so the frame has a
    #     column S's lacks and cannot agree as a whole.  Each column it shares with S is a
    #     cell T1 compares at every month, and test_child_kr_sec.py compares the report
    #     itself with S's, on every column both hold.
    #   pv_factor, epv_outgo_pp, epv_prem_unit_pp, equiv_premium_mth_pp,
    #   check_equiv_premium_resid and check_equiv_premium: S's pricing diagnostics, an
    #     equivalence calculation at issue that no projection cell reads, which SEC drops
    #     (§6.7, *Decided* 1), as ULSG_US_SEC dropped its funding-premium solve: kept on the
    #     valuation clock they would discount from the valuation date, read a future row's
    #     premium term short and fail on a row in force past 납입완료.  Child_KR_S's own tests
    #     keep their goldens.
    # At stage "E" S's timings and kinds were SEC's strings, and no twin_arg_map was needed.
    # The C step (M8) made them int codes, the total claims(t, None) a code of its own, ALL,
    # and S's text keys of the incidence, the covers, the module's two terms and a sex codes
    # of their own, and gave the spec its twin_arg_map, _child_args, which maps S's keys
    # onto them.  C4's also, _child_c4_also, asks each strand's count and the total at every
    # timing, the claims and the benefits at every kind, the incidence and its monthly
    # probability at every cause each takes, the four ledgers and every cover.
    #
    # The C step sized its caches from the contract (spec_sec.py, KRLIB-SEC-PLAN.md §6.7,
    # *C*):
    #   t 0..1,442: 태아 or 0 to the 만기 ladder's top, 110, a frame of 1,321 rows, issued
    #     future_horizon_mth, 120 months, after the valuation date, and the roll-forward's
    #     t + 1 there;
    #   the policy month u 0..1,320; the mortality age 0..120, the clamp's, every life's;
    #   the insured's 만나이 at the incidence 0..110, which the array holds to 0..100 as it
    #   reads; and the child's waiver's 만나이 0..109.
    # proj_len() refuses an issue age outside issue_age_min to issue_age_max, a term age
    # above term_age_max, a birth month past birth_month_max and a 계약자 outside
    # payer_age_min to payer_age_max, each naming the point, and Data a term, a 납입기간
    # or a 면책기간 off the contract's menus.
    "Child_KR_SEC": SecSpec(
        twin="Child_KR_S",
        derived=((1, 3), (1, 5), (1, 17), (1, 36), (1, 83), (1, 240), (1, 900),
                 (1, 1020), (1, 1200), (4, 240), (5, 264), (6, 14), (7, 2), (8, 300),
                 (9, 359), (10, 11), (10, 360)),
        future=((1, 13), (6, 120)),
        state={"policy_count": lambda s, d: s.pols_pay(d), **_CHILD_STATE, **_CHILD_CAP},
        twin_state=_CHILD_STATE,
        exempt=frozenset({"result_pols", "pv_factor", "epv_outgo_pp", "epv_prem_unit_pp",
                          "equiv_premium_mth_pp", "check_equiv_premium_resid",
                          "check_equiv_premium"}),
        derived_refs={(8, 24): {"surr_chg_cap_months": 100.0}},
        twin_arg_map=_child_args,
        c4_also=_child_c4_also,
    ),
}


# <<< product specs


def _derived_policy_id(policy_id, d):
    return f"{policy_id}-M{d}"


def _future_policy_id(policy_id, k):
    return f"{policy_id}-F{k}"


def _derived_provenance(point_id, policy_id, d):
    return f"S point {point_id} ({policy_id}) restated in force at S month {d}"


def _future_provenance(point_id, policy_id, k):
    months = "month" if k == 1 else "months"
    return f"S point {point_id} ({policy_id}) issued {k} {months} after the valuation date"


def _sec_columns(spec, s_table, rename, added=()):
    """The SEC table's columns, in order.

    S's columns in S's order, renamed or dropped by ``rename``; then ``policy_count`` and
    ``duration_mth``, each where S has no column of that name; then the state columns S
    lacks, in the order the spec names them: ``added``, those ``model_state`` gave, then
    ``twin_state``'s, ``state``'s and ``future_state``'s; then the generator's own columns,
    :func:`generated_columns`; and ``provenance`` last, where the S table has one, as every
    table in the library keeps it.
    """
    columns = [rename.get(c, c) for c in ["point_id", *s_table.columns]]
    columns = [c for c in columns if c is not None]
    provenance = "provenance" in columns
    if provenance:
        columns.remove("provenance")
    for c in ("policy_count", "duration_mth", *added, *spec.twin_state, *spec.state,
              *spec.future_state):
        if c not in columns:
            columns.append(c)
    for c in (*GENERATED_COLUMNS, SOURCE_REFS):
        if c in columns:
            raise ValueError(f"{spec.twin}'s table has a {c!r} column, which the generator "
                             f"writes itself")
    columns += generated_columns(spec)
    if provenance:
        columns.append("provenance")
    if len(set(columns)) != len(columns):
        dupes = sorted({c for c in columns if columns.count(c) > 1})
        raise ValueError(f"column_map gives two columns one name: {dupes}")
    return columns


def _model_state(spec, s_model):
    """The columns ``spec.model_state`` gives for ``s_model``, checked; ``{}`` if none."""
    if spec.model_state is None:
        return {}
    added = dict(spec.model_state(s_model))
    clash = sorted(set(added) & (_RESERVED | {"policy_count"}))
    if clash:
        raise ValueError(f"model_state may not set {clash}: the generator owns them")
    twice = sorted(set(added) & (set(spec.state) | set(spec.twin_state)))
    if twice:
        raise ValueError(f"model_state sets {twice}, which state or twin_state sets too")
    return added


def build_sec_table(spec, s_model):
    """Build the SEC model point table and its companions from the S model as it stands.

    ``s_model`` is the S model, read from the product directory whose files are wanted; its
    ``Data.model_point_table()`` is the S table, and its ``Projection`` supplies the
    counts and the opening state.

    The rows, in order (see :class:`SecSpec` for the kinds):

    twins
        every S row, with the same ``point_id`` and ``policy_id``, renamed by
        ``column_map``.  ``policy_count`` is the S count; ``duration_mth`` comes from
        ``duration_of``; ``source_mth`` is the first row of the S point's own
        ``result_cf()``: 0 when S projects it from the valuation date, its entry month (108
        for WholeLife point 1) when S keeps the policy clock.  Any other first row means
        ``duration_of`` is wrong, and raises here, before a misaligned twin can reach T1.
    derived rows, for each ``(p, d)``
        the twin of S point ``p``, opened at S month ``d``: ``policy_count`` is
        ``pols_if(d)``, the count S carries into month ``d``; ``duration_mth`` is the twin's
        moved on by ``d - source_mth``, which is ``d`` on new business; ``source_mth`` is
        ``d``; and then ``model_state`` and ``state`` set the opening state.  ``d`` must
        fall inside S's frame, after the twin's own entry month.
    future rows, for each ``(p, k)``
        the twin of new-business point ``p``, issued ``k`` months after the valuation
        date: ``duration_mth`` and ``source_mth`` are ``-k``, and the count is S's; then
        ``future_state`` sets the columns it names.
    derived rows under References of their own, for each ``(p, d)`` of ``derived_refs``
        made as a derived row is, from S run under the row's References: each is set on
        S's ``Projection`` before the row is read, and restored after it in a ``finally``,
        whatever the row raised.  Setting a Reference drops every ItemSpace of S's
        ``Projection`` and every value they hold, each made afresh when next asked, so
        these rows are read after every other, and written after them, so that adding one
        renumbers no row before it.  A caller that swept S, to spare this function
        projecting it, sweeps it again.

    Derived, future and ``derived_refs`` rows take fresh ``point_id`` s after the largest
    S one, in that order and each in the order the spec gives, so the numbering is fixed
    by the spec, never by a hash or a filesystem.  Their ``policy_id`` is composed from S's
    and the month (``TL-000001-M120``, ``TL-000001-F3``), and where the S table has a
    ``provenance`` column theirs is composed the same way, citing S's point and policy and
    the month, and for a ``derived_refs`` row each Reference and its value.  A
    ``derived_refs`` row names its References in ``source_refs`` too, as
    :func:`_reference_settings` describes them, a column the table carries only where the
    spec has such rows, blank on every other row (:func:`generated_columns`), so that the
    table records them whether or not S's has a ``provenance``.  Every other text cell is
    copied from S.  That is D8's rule under ``CLAUDE.md``: the generator adds no name, and
    a reworded S cell reaches the SEC table through T6.

    Returns ``(table, companions)``: the table on a default index, ``point_id`` its first
    column, exactly as the file is written; and ``{filename: DataFrame}`` from the spec's
    companion builders.  Each builder is given the rows read from S as it ships, and then
    each ``derived_refs`` row alone, under that row's References, set on S's
    ``Projection`` and restored after it in a ``finally`` as for the row itself; its
    frames are joined in that order, an empty one left out, on a default index.  So a
    companion gives each row the state of the run the row was read from.  Joined, the
    frames must hold no row twice, so each builder must be row-local: every row it writes
    carries the ``point_id`` of a row it was given (:func:`_check_row_local`).  A builder
    that writes rows of its own on every call, as uslib's re-based scenario sets write
    every scenario, would write them again for each ``derived_refs`` row, and is refused,
    by its name, rather than joined.  A spec with no ``derived_refs`` calls each builder
    once, on the whole table, as it always has, and holds it to nothing more.

    Every S point's ``result_cf()`` is projected, to find its first row.  Pass a model whose
    points are already swept, the instance T1 swept, and that costs nothing.
    """
    s_table = s_model.Data.model_point_table()
    if s_table.index.name != "point_id" or "policy_id" not in s_table.columns:
        raise ValueError(f"{spec.twin}: the S table is not indexed by point_id with a "
                         f"policy_id column")
    ids = [int(i) for i in s_table.index]
    if len(set(ids)) != len(ids):
        raise ValueError(f"{spec.twin}: the S table repeats a point_id")
    rename = {"pols_if_init": "policy_count", **spec.column_map}
    unknown = [c for c in rename if c not in s_table.columns]
    if unknown:
        raise ValueError(f"column_map names {unknown}, which {spec.twin}'s table lacks")
    if "point_id" in rename or "policy_id" in rename:
        raise ValueError("point_id and policy_id carry over unchanged")
    if "policy_count" not in rename.values():
        raise ValueError("no S column becomes policy_count")
    added = _model_state(spec, s_model)
    columns = _sec_columns(spec, s_table, rename, added)
    projs = {pid: s_model.Projection[pid] for pid in ids}
    provenance = "provenance" in columns

    twins = {}
    for record in s_table.reset_index().to_dict("records"):
        pid = int(record["point_id"])
        duration = int(spec.duration_of(s_table.loc[pid]))
        source = int(projs[pid].result_cf().index[0])
        if duration < 0:
            raise ValueError(f"{spec.twin} point {pid}: duration_of gives {duration}; an S "
                             f"row is in force or new business, never future business")
        if source not in (0, duration):
            raise ValueError(
                f"{spec.twin} point {pid}: S opens its frame at t = {source}, which is "
                f"neither the valuation date (0) nor its duration_mth ({duration}); "
                f"duration_of does not describe this row")
        row = {rename.get(c, c): v for c, v in record.items()
               if rename.get(c, c) is not None}
        row["point_id"] = pid
        row["duration_mth"] = duration
        for column, extract in {**added, **spec.twin_state}.items():
            row[column] = extract(projs[pid], source)
        row.update(row_kind="twin", source_policy_id=record["policy_id"],
                   source_mth=source)
        twins[pid] = row

    def twin_of(p, kind):
        if p not in twins:
            raise ValueError(f"a {kind} row names point {p}, which {spec.twin}'s table "
                             f"lacks")
        return twins[p]

    rows = list(twins.values())
    fresh = itertools.count(max(ids) + 1)
    for p, d in spec.derived:
        twin = twin_of(p, "derived")
        proj, source = projs[p], twin["source_mth"]
        if not source < d < proj.proj_len():
            raise ValueError(
                f"derived row ({p}, {d}): d must fall after the twin's entry month "
                f"({source}) and inside S's frame, which ends at {proj.proj_len() - 1}")
        row = dict(twin, point_id=next(fresh),
                   policy_id=_derived_policy_id(twin["policy_id"], d),
                   policy_count=proj.pols_if(d),
                   duration_mth=twin["duration_mth"] + d - source)
        if provenance:
            row["provenance"] = _derived_provenance(p, twin["policy_id"], d)
        for column, extract in {**added, **spec.state}.items():
            row[column] = extract(proj, d)
        row.update(row_kind="derived", source_policy_id=twin["policy_id"], source_mth=d)
        rows.append(row)
    for p, k in spec.future:
        twin = twin_of(p, "future")
        if twin["duration_mth"] != 0 or twin["source_mth"] != 0:
            raise ValueError(f"future row ({p}, {k}): point {p} is in force in S, and only "
                             f"new business can be written later")
        if k < 1:
            raise ValueError(f"future row ({p}, {k}): k counts months after the valuation "
                             f"date, so it is at least 1")
        row = dict(twin, point_id=next(fresh),
                   policy_id=_future_policy_id(twin["policy_id"], k), duration_mth=-k)
        if provenance:
            row["provenance"] = _future_provenance(p, twin["policy_id"], k)
        for column, extract in spec.future_state.items():
            row[column] = extract(projs[p], k)
        row.update(row_kind="future", source_policy_id=twin["policy_id"], source_mth=-k)
        rows.append(row)
    space = s_model.Projection
    for (p, d), refs in spec.derived_refs.items():
        twin_of(p, "derived_refs")
        unknown = [name for name in refs if name not in space.refs]
        if unknown:
            raise ValueError(f"derived_refs row ({p}, {d}) sets {unknown}, which "
                             f"{spec.twin}'s Projection has no Reference of")
    for (p, d), refs in spec.derived_refs.items():
        twin, shipped = twins[p], {name: space.refs[name] for name in refs}
        try:
            for name, value in refs.items():
                setattr(space, name, value)
            proj, source = space[p], twin["source_mth"]
            if not source < d < proj.proj_len():
                raise ValueError(
                    f"derived_refs row ({p}, {d}), under {_reference_settings(refs)}: d "
                    f"must fall after the twin's entry month ({source}) and inside S's "
                    f"frame, which ends at {proj.proj_len() - 1}")
            row = dict(twin, point_id=next(fresh),
                       policy_id=_derived_policy_id(twin["policy_id"], d),
                       policy_count=proj.pols_if(d),
                       duration_mth=twin["duration_mth"] + d - source)
            if provenance:
                row["provenance"] = (f"{_derived_provenance(p, twin['policy_id'], d)} "
                                     f"under {_reference_settings(refs)}")
            for column, extract in {**added, **spec.state}.items():
                row[column] = extract(proj, d)
        finally:
            for name, value in shipped.items():
                setattr(space, name, value)
        row.update(row_kind="derived", source_policy_id=twin["policy_id"], source_mth=d)
        row[SOURCE_REFS] = _reference_settings(refs)
        rows.append(row)

    table = pd.DataFrame(rows, columns=columns)
    for key in ("point_id", "policy_id"):
        dupes = sorted(table.loc[table[key].duplicated(), key].astype(str))
        if dupes:
            raise ValueError(f"the SEC table repeats {key} {dupes}; is a (point, month) "
                             f"pair listed twice?")
    companions = {}
    shipped = len(table) - len(spec.derived_refs)
    for filename, build in spec.companions.items():
        parts = [build(s_model, table.iloc[:shipped].copy())]
        for i, refs in enumerate(spec.derived_refs.values()):
            saved = {name: space.refs[name] for name in refs}
            try:
                for name, value in refs.items():
                    setattr(space, name, value)
                parts.append(build(s_model, table.iloc[[shipped + i]].copy()))
            finally:
                for name, value in saved.items():
                    setattr(space, name, value)
        for frame in parts:
            if not isinstance(frame, pd.DataFrame):
                raise TypeError(f"the builder of {filename} returned a "
                                f"{type(frame).__name__}, not a DataFrame")
        if spec.derived_refs:
            _check_row_local(filename, build, parts, table, shipped)
        kept = [frame for frame in parts if len(frame)]
        frame = parts[0]
        if len(parts) > 1 and kept:
            frame = pd.concat(kept, ignore_index=True)
        companions[filename] = frame
    return table, companions


def _check_row_local(filename, build, parts, table, shipped):
    """Refuse a companion builder that writes rows beyond those it is given.

    ``parts`` are the frames ``build`` wrote for ``filename``: the first for the rows read
    from S as it ships, ``table.iloc[:shipped]``, then one for each ``derived_refs`` row
    alone, in the table's order (:func:`build_sec_table`).  Joined, they must hold no row
    twice.  So each row of each frame must carry a ``point_id``, and it must be one of the
    rows that frame was built for: the frames' rows then belong to different points.  A
    builder that writes rows of its own on every call, keyed by anything else or by points
    it was not given, would write them once more for each ``derived_refs`` row; it raises
    ``ValueError``, naming the file, the builder and the rows at fault.  An empty frame
    holds nothing to repeat.
    """
    name = getattr(build, "__name__", repr(build))
    given = [table.iloc[:shipped]] + [table.iloc[[i]] for i in range(shipped, len(table))]
    for frame, rows in zip(parts, given):
        if not len(frame):
            continue
        if "point_id" not in frame.columns:
            raise ValueError(
                f"{filename}: its builder {name} is not row-local: it wrote rows without "
                f"a point_id.  A spec with derived_refs builds each such row's companion "
                f"rows from that row alone, under its References, and joins them to the "
                f"rest, so a builder must write rows only for the point_ids it is given; "
                f"one that writes rows of its own on every call would write them again "
                f"for each derived_refs row")
        stray = sorted(set(frame["point_id"].tolist()) - set(rows["point_id"].tolist()))
        if stray:
            raise ValueError(
                f"{filename}: its builder {name} is not row-local: given {len(rows)} "
                f"rows, it wrote rows of point_id {stray}, which it was not given.  A spec "
                f"with derived_refs builds each such row's companion rows from that row "
                f"alone, under its References, and joins them to the rest, so a builder "
                f"must write rows only for the point_ids it is given")


_read_names = itertools.count(1)


def _spec(spec_name):
    try:
        return SEC_SPECS[spec_name]
    except KeyError:
        known = ", ".join(sorted(SEC_SPECS)) or "none yet"
        raise KeyError(f"no SecSpec is registered for {spec_name!r} "
                       f"(registered: {known})") from None


def _generated_texts(spec_name, product_dir, s_model):
    """Build one spec's files and render them: ``(product_dir, {filename: text})``."""
    spec = _spec(spec_name)
    if product_dir is None:
        if spec.twin not in MODELS:
            raise ValueError(f"{spec.twin} is not a registered model, so its product "
                             f"directory is unknown; pass product_dir")
        product_dir = model_path(spec.twin).parent
    product_dir = pathlib.Path(product_dir)
    own = s_model is None
    if own:
        s_model = mx.read_model(product_dir / spec.twin,
                                name=f"{spec.twin}_secgen_{next(_read_names)}")
    try:
        table, companions = build_sec_table(spec, s_model)
    finally:
        if own:
            s_model.close()
    texts = {spec.model_point_file: _csv_text(table)}
    texts.update({name: _csv_text(frame) for name, frame in companions.items()})
    return product_dir, texts


def write_generated(spec_name, product_dir=None, *, s_model=None):
    """Write one SEC model's generated input files from its S model as it stands.

    ``spec_name`` is the SEC model's name in :data:`SEC_SPECS`.  ``product_dir`` is the
    product directory the S model and its inputs are read from, and the files written to,
    by default the S model's own in the registry.  ``s_model`` may pass an S model already
    read from that directory, and swept, to save reading and projecting it again; one read
    here is read under a name of its own and closed.

    The writing is deterministic, so a rewrite with no S change is a no-op: a file that
    :func:`check_generated` finds current is not touched, its bytes and its modification
    time left alone.  That includes a file whose floats are spelled otherwise but agree in
    value, as a file written on another platform may (module docstring), so regenerating
    on a second platform does not churn the committed files.

    Returns ``{path: changed}`` for every file the spec generates.
    """
    product_dir, texts = _generated_texts(spec_name, product_dir, s_model)
    changed = {}
    for name, text in texts.items():
        path = product_dir / name
        changed[path] = bool(_file_drift(name, path, text))
        if changed[path]:
            path.write_bytes(text.encode("utf-8"))
    return changed


# T6 reads a float cell by its value, to these tolerances, not by its spelling (module
# docstring).  Far tighter than the 1e-9 of every comparison above, so nothing T2 could see
# passes here; far looser than the last-bit differences between platforms' parsers and
# libms, so none of those fails here.
_DRIFT_RTOL = 1e-12
_DRIFT_ATOL = 1e-12

# A float as the writer spells one: with a decimal point or an exponent, so that ``1`` and
# ``1.0``, which pandas reads into columns of different dtypes, stay different cells.
_FLOAT_TEXT = re.compile(r"[+-]?(?:\d+\.\d*|\.\d+|\d+(?=[eE]))(?:[eE][+-]?\d+)?")


def _same_cell(committed, generated):
    """Whether a committed cell says what the generated one says.

    The same text, or two float spellings whose values agree to ``_DRIFT_RTOL`` and
    ``_DRIFT_ATOL``.  ``None`` stands for a cell a committed row is missing, and matches
    nothing.
    """
    if committed == generated:
        return True
    if committed is None or generated is None:
        return False
    if _FLOAT_TEXT.fullmatch(committed) and _FLOAT_TEXT.fullmatch(generated):
        return _close(float(committed), float(generated), _DRIFT_RTOL, _DRIFT_ATOL)
    return False


def _rows_text(rows):
    """The CSV text of parsed rows, in the dialect :func:`_csv_text` writes."""
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue()


def _file_drift(name, path, generated):
    """:func:`_csv_drift` against the committed file at ``path``, which may be missing."""
    if not path.is_file():
        return [f"{name}: generated, but not committed"]
    try:
        committed = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return [f"{name}: the committed file is not UTF-8; regenerate it"]
    return _csv_drift(name, committed, generated)


def _csv_drift(name, committed, generated):
    """The cell-by-cell differences between a committed CSV text and the generated one.

    Cells compare by :func:`_same_cell`: as text, but a float by its value.  So two files
    that differ only in how their floats are spelled have no drift.  A file whose cells
    agree but whose text is not what the writer writes (other quoting, CRLF line ends, no
    final newline) is reported, so that it is rewritten.
    """
    if committed == generated:
        return []
    old = list(csv.reader(io.StringIO(committed)))
    new = list(csv.reader(io.StringIO(generated)))
    old_head, old_rows = (old[0], old[1:]) if old else ([], [])
    new_head, new_rows = (new[0], new[1:]) if new else ([], [])
    lines = []
    added = [c for c in new_head if c not in old_head]
    removed = [c for c in old_head if c not in new_head]
    if added:
        lines.append(f"{name}: columns the generator now writes: {added}")
    if removed:
        lines.append(f"{name}: columns the generator no longer writes: {removed}")
    if not added and not removed and old_head != new_head:
        lines.append(f"{name}: the columns are in a different order")
    key = new_head[0] if new_head else "row"

    def ident(row):
        return f"{key} {row[0]}" if row else "a blank line"

    for i in range(max(len(old_rows), len(new_rows))):
        if i >= len(old_rows):
            lines.append(f"{name}: row {i + 1} ({ident(new_rows[i])}) is generated but "
                         f"not committed")
            continue
        if i >= len(new_rows):
            lines.append(f"{name}: committed row {i + 1} ({ident(old_rows[i])}) is no "
                         f"longer generated")
            continue
        if len(old_rows[i]) > len(old_head):
            lines.append(f"{name}: committed row {i + 1} ({ident(old_rows[i])}) has cells "
                         f"beyond its header: {old_rows[i][len(old_head):]}")
        # zip_longest, not zip: a committed row cut short must show its missing cells as
        # missing (None), not drop them from the comparison.
        was = dict(itertools.zip_longest(old_head, old_rows[i]))
        now = dict(itertools.zip_longest(new_head, new_rows[i]))
        for c in new_head:
            if c in old_head and not _same_cell(was.get(c), now.get(c)):
                lines.append(f"{name}: row {i + 1} ({ident(new_rows[i])}), {c}: "
                             f"committed {was.get(c)!r}, generated {now.get(c)!r}")
    if not lines and _rows_text(old) != committed:
        lines.append(f"{name}: the cells agree, but the text differs (quoting or line "
                     f"ends); regenerate it")
    return lines


def check_generated(spec_name, product_dir=None, *, s_model=None):
    """T6: where the committed generated files differ from what S now generates.

    Builds the files as :func:`write_generated` would and compares each with the committed
    one, cell by cell: ``"model_point_table_sec.csv: row 3 (point_id 3), policy_id:
    committed 'TL-000001-M12', generated 'TL-900001-M12'"``.  A cell compares as text,
    except that a float compares by value, to 1e-12 relative or absolute.  The spelling
    the writer picks, and the last bits of a computed value, can differ from one platform
    or pandas to another (module docstring), and a file committed from one must check
    clean on the rest.  ``1`` against ``1.0`` is still drift, since it changes the column's
    dtype.  A file whose cells agree but whose text is not the writer's (quoting, line
    ends) is reported, and so is a missing file.

    So an edit to an S row that an SEC file copies or derives from, such as a reworded
    ``provenance`` cell or a renamed lookup key, fails T6 until the files are regenerated,
    in the same commit (§5.2).  The fix is ``python tools/gen_sec_points.py <name>``, or
    :func:`write_generated` where ``tools/`` is absent, as in a ``lifelib.create()`` copy.

    Takes the same arguments as :func:`write_generated`, and returns the drift lines, empty
    when the committed files are current.
    """
    product_dir, texts = _generated_texts(spec_name, product_dir, s_model)
    lines = []
    for name, text in texts.items():
        lines += _file_drift(name, product_dir / name, text)
    return lines


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


FINGERPRINT_REPORTS = ("result_cf", "result_pols")
"""The reports a fingerprint freezes: the cash flows, and the counts behind them (§5.4).

``result_pols`` carries what no ``result_cf`` column shows, the decrements one by one and
the expiries, and it is cheap, so it is frozen beside the cash flows.
"""

FINGERPRINT_RTOL = 1e-10
"""C2's tolerance: relative, floored at the same fraction of the column's own magnitude.

krlib's is 1e-10 where uslib's is 1e-12, the one deliberate divergence of this copy
(``tools/check_sec_harness.py``'s ``DIVERGENCES``; KRLIB-SEC-PLAN.md §4, *Decided at the
first CI run*): a decrement count is the count times ``1 - (1 - q) ** (1/12)``, whose
subtraction magnifies the last bits a platform's ``pow`` returns, and on ``macos-latest``
Medical_KR_SEC's monthly deaths part from the fingerprint frozen on Linux by 2e-12 of the
column's largest value.  T2 compares at 1e-9, so nothing it sees passes here.
"""


def fingerprint_months(rows):
    """The months a fingerprint holds a column's values at, for a frame of ``rows`` months.

    The first and the last month of the frame and the three quartiles between them,
    ``(k * (rows - 1)) // 4`` for ``k = 0 .. 4``, without repeats: ``(0, 179, 359, 539,
    719)`` for a 720-month frame, ``(0,)`` for a one-month frame.  The rule knows nothing
    of the product, so every SEC model freezes its points the same way.
    """
    return tuple(sorted({(k * (rows - 1)) // 4 for k in range(5)}))


def _report_print(df, months):
    """``{column: (sum, scale, values)}`` for one report frame, at ``months``."""
    return {column: (float(df[column].sum()), float(df[column].abs().max()),
                     tuple(float(df[column].iloc[t]) for t in months))
            for column in df.columns}


def _point_frames(model):
    """``(label, {report: frame})`` for every model point of ``model``, in table order."""
    from kr_registry import point_keys, projection
    labels = model.Data.model_point_table().index
    for key, label in zip(point_keys(model), labels):
        proj = projection(model, key)
        yield int(label), {name: proj.cells[name]() for name in FINGERPRINT_REPORTS}


def fingerprint(model):
    """What ``model`` computes on each model point, in brief: ``{point_id: {...}}`` (§5.4).

    Each point is keyed by its table label, which names the same point whether
    ``Projection`` is indexed by label or by position.  Its entry holds ``"rows"``, the
    frame's length; ``"months"``, :func:`fingerprint_months` of it; and, for each report
    of :data:`FINGERPRINT_REPORTS`, ``{column: (sum, scale, values)}`` in the report's
    column order: the column's sum over the frame, its largest absolute value, which is the
    magnitude its tolerance is measured against, and its values at the months, each a
    Python float.  A report must be indexed ``t = 0 .. rows - 1``, as every SEC frame is.
    """
    out = {}
    for label, frames in _point_frames(model):
        rows = len(frames[FINGERPRINT_REPORTS[0]])
        months = fingerprint_months(rows)
        entry = {"rows": rows, "months": months}
        for name, df in frames.items():
            if list(df.index) != list(range(rows)):
                raise ValueError(f"{model.name} point {label}: {name}() is not indexed "
                                 f"t = 0 .. {rows - 1}")
            entry[name] = _report_print(df, months)
        out[label] = entry
    return out


def _wrapped(text, indent, width=92):
    """``text`` wrapped at its spaces alone, within ``width`` columns, under ``indent``.

    Never inside a word: ``textwrap`` would break ``1.99e-05`` at its hyphen, and the
    literal would no longer read back as the number.
    """
    import textwrap
    return textwrap.wrap(text, width=width, initial_indent=indent,
                         subsequent_indent=indent, break_long_words=False,
                         break_on_hyphens=False)


def fingerprint_text(name, frozen):
    """``frozen`` written out as the literal a product module holds, its markers included.

    One entry per point, one item per column: ``(sum, scale, (values at the months))``,
    the values wrapped beneath within the house's 92 columns.  Every float is its shortest
    ``repr``, which Python reads back as the same double, so the literal is the freeze
    exactly; that is checked here, by reading the text back, before it is returned.
    """
    out = [f"# BEGIN generated fingerprint: {name} -- tools/gen_sec_fingerprint.py",
           "FINGERPRINT = {"]
    for label, entry in frozen.items():
        out.append(f"    {label}: {{\"rows\": {entry['rows']}, "
                   f"\"months\": {entry['months']!r},")
        for report in (k for k in entry if k not in ("rows", "months")):
            out.append(f"        \"{report}\": {{")
            for column, (total, scale, values) in entry[report].items():
                out.append(f"            \"{column}\": ({total!r}, {scale!r}, (")
                text = ", ".join(repr(v) for v in values)
                out += _wrapped(text + (",)),"  if len(values) == 1 else ")),"), " " * 16)
            out.append("        },")
        out.append("    },")
    out += ["}", f"# END generated fingerprint: {name}"]
    text = "\n".join(out) + "\n"
    long = [line for line in out if len(line) > 92]
    namespace = {}
    exec(text, namespace)                       # the text this function has just written
    if long or namespace["FINGERPRINT"] != frozen:
        raise ValueError(f"the fingerprint of {name} does not write out exactly: "
                         f"{len(long)} lines over 92 columns, or a value that reads back "
                         f"as another")
    return text


def _fp_close(a, b, floor):
    """C2's comparison: within :data:`FINGERPRINT_RTOL` of the larger, or of ``floor``."""
    return abs(a - b) <= FINGERPRINT_RTOL * max(abs(a), abs(b), floor)


def fingerprint_mismatches(frozen, model):
    """C2: where ``model`` departs from the fingerprint ``frozen``, a line per departure.

    The same points in the same order, frames of the same length, and the same reports
    with the same columns in the same order, exactly.  Then each column, at the months the
    freeze names: its values, each held to ``FINGERPRINT_RTOL * scale``, its scale held the
    same way, so that a spike in a month the freeze does not name is still seen, and its
    sum to ``FINGERPRINT_RTOL * rows * scale``; and each to :data:`FINGERPRINT_RTOL`, 1e-10,
    of the larger of the two where that is larger still.  So a frozen zero is compared as finely as
    the column's own magnitude allows and no finer, and a column whose scale is 0, such as
    the conversion credits at the shipped zero conversion rates, must stay exactly 0.

    Returns readable lines, empty when the model reproduces the freeze.
    """
    lines = []
    found = list(_point_frames(model))
    if [label for label, _ in found] != list(frozen):
        return [f"points: frozen {list(frozen)}, now {[label for label, _ in found]}"]
    for label, frames in found:
        entry = frozen[label]
        rows = len(frames[FINGERPRINT_REPORTS[0]])
        if rows != entry["rows"]:
            lines.append(f"point {label}: {rows} rows, frozen {entry['rows']}")
            continue
        for report in (k for k in entry if k not in ("rows", "months")):
            df = frames.get(report)
            if df is None or list(df.columns) != list(entry[report]):
                got = None if df is None else list(df.columns)
                lines.append(f"point {label}: {report} columns {got}, frozen "
                             f"{list(entry[report])}")
                continue
            if list(df.index) != list(range(rows)):
                lines.append(f"point {label}: {report} is not indexed t = 0 .. {rows - 1}")
                continue
            now = _report_print(df, entry["months"])
            for column, (total, scale, values) in entry[report].items():
                where = f"point {label}: {report}[{column!r}]"
                n_total, n_scale, n_values = now[column]
                if not _fp_close(total, n_total, rows * scale):
                    lines.append(f"{where} sums to {n_total!r}, frozen {total!r}")
                if not _fp_close(scale, n_scale, scale):
                    lines.append(f"{where} reaches {n_scale!r}, frozen {scale!r}")
                for t, want, have in zip(entry["months"], values, n_values):
                    if not _fp_close(want, have, scale):
                        lines.append(f"{where} at t={t} is {have!r}, frozen {want!r}")
    return lines


# ---------------------------------------------------------------------------
# Compiling an SEC model, for the compile tests (Phase 2, D12, D13)
#
# A compile test builds the model with the library's build_sec_cy.py into a temporary
# directory, never into the tree (D12), and runs the compiled package in a child process
# only: a compiled model that overflows the C stack takes down the child and not the
# session, and on Windows a .pyd that a process holds open cannot be deleted.


def _tool():
    """The library's build tool, ``build_sec_cy.py`` at its root, beside ``tests/``.

    The library carries it, so lifelib has it and so does every ``lifelib.create()`` copy,
    wherever it is put, as each product's ``run_sec.py`` finds it there.
    """
    return pathlib.Path(__file__).resolve().parents[1] / "build_sec_cy.py"


def cython_missing():
    """What this machine lacks to compile a model, or ``None`` when it lacks nothing.

    The library's build tool, which only a copy that left it behind lacks; modelx-cython,
    which no model requires, because it needs a C compiler; and, on POSIX, the C
    compiler setuptools would run, ``CC`` or the one the interpreter was built with, on
    ``PATH``.  On Windows setuptools finds MSVC through vswhere at build time, and
    ``cl.exe`` is on no ``PATH`` outside a developer prompt, so no probe is made there: a
    missing MSVC fails the build instead, and the error quotes setuptools saying so.
    """
    import importlib.util
    import os
    import shlex
    import shutil as _shutil
    import sysconfig
    if not _tool().is_file():
        return "the library's build_sec_cy.py is absent, which it carries at its root"
    if importlib.util.find_spec("modelx_cython") is None:
        return ("modelx-cython is not installed, and it needs a C compiler: pip install "
                "modelx-cython")
    if os.name == "posix":
        command = os.environ.get("CC") or sysconfig.get_config_var("CC") or "cc"
        compiler = (shlex.split(command) or ["cc"])[0]
        if _shutil.which(compiler) is None:
            return f"no C compiler: setuptools would run {compiler!r}, which is not on PATH"
    return None


def require_cython():
    """The library's ``build_sec_cy.py`` as a module, or a skip, which
    ``KRLIB_REQUIRE_CYTHON=1`` turns into a failure.

    The compile tests skip where :func:`cython_missing` finds something missing, so the
    ``test`` CI job and lifelib's own bare ``pytest`` stay green without modelx-cython or a
    compiler (D13).  The ``cython_kr`` job installs both and sets
    ``KRLIB_REQUIRE_CYTHON=1``, and there a skip would be a green run that compiled
    nothing, so it fails instead.
    ``pytest`` is imported here, not at the top, because ``tools/gen_sec_points.py``
    imports this module without it.
    """
    import importlib.util
    import os
    import pytest
    missing = cython_missing()
    if missing is not None:
        if os.environ.get("KRLIB_REQUIRE_CYTHON") == "1":
            pytest.fail(f"KRLIB_REQUIRE_CYTHON=1 forbids a skip, and {missing}")
        pytest.skip(missing)
    spec = importlib.util.spec_from_file_location("build_sec_cy", _tool())
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The cython_kr CI job's shards (D13, decided at M16)
#
# The job runs one shard to a leg, chosen by KRLIB_CYTHON_SHARD, so that no leg compiles
# every model: "toolchain", test_cython_toolchain_kr.py and any compile test tied to no one
# SEC model, and one shard for each SEC model at stage "EC", its product module's compile
# tests with its cases of test_compiled_conventions_kr.py, in one session, so that it
# compiles once.  conftest.py deselects the compile tests outside the shard.

CYTHON_SHARD = "KRLIB_CYTHON_SHARD"
TOOLCHAIN_SHARD = "toolchain"


def cython_shards():
    """The ``cython_kr`` job's shards, ``{shard: model}``: ``"toolchain"``, to ``None``,
    first.

    Then, in the registry's order, the product directory of each SEC model at stage
    ``"EC"``, to the model: ``"term_life"`` to ``"Term_KR_SEC"``.  The directory names the
    product's test module, ``test_term_life_kr_sec.py``, as it does in the ``sec_kr`` job's
    matrix.  Read from the registry, so a model gains its shard in the commit that moves it
    to stage ``"EC"``, and ``test_compiled_conventions_kr.py`` holds the workflow's matrix
    to these.
    """
    from kr_registry import is_sec, meta
    shards = {TOOLCHAIN_SHARD: None}
    for name in MODELS:
        if is_sec(name) and meta(name).get("stage") == "EC":
            shards[model_path(name).parent.name] = name
    return shards


def cython_shard(item, shards):
    """The shard among ``shards`` (:func:`cython_shards`) that runs the test ``item``.

    A test parametrized over a stage-``"EC"`` model is that model's, as each case of
    ``test_compiled_conventions_kr.py`` is; else a test in a shard's product module,
    ``test_<shard>_kr_sec.py``, is that shard's; and every other is ``"toolchain"``'s.  So
    no compile test falls outside every shard: one tied to no model, or to a model not yet
    at stage ``"EC"``, runs in the toolchain's.
    """
    by_model = {model: shard for shard, model in shards.items() if model is not None}
    params = getattr(item, "callspec", None)
    for value in (params.params.values() if params is not None else ()):
        if isinstance(value, str) and value in by_model:
            return by_model[value]
    found = re.fullmatch(r"test_(\w+)_kr_sec\.py", item.path.name)
    if found and found.group(1) in by_model.values():
        return found.group(1)
    return TOOLCHAIN_SHARD


@dataclasses.dataclass(frozen=True)
class Build:
    """One compiled SEC model: its name, the directory it was built in, its compiled
    package, ``<name>_nomx_cy``, and the text of that package's ``_mx_classes.pxd``, the
    declarations a typing guard reads."""
    name: str
    out: pathlib.Path
    package: pathlib.Path
    pxd: str


class SecBuilds:
    """The SEC models compiled in this test session, each once: ``builds(name)``.

    Each is built by the library's ``build_sec_cy.py`` into a directory of the session's
    own (``tmp_path_factory.mktemp``), from the committed model, sample and spec, and kept
    as a :class:`Build` for the rest of the session.  A build that fails is kept too, and
    its error raised again to every test that asks for it, so a broken build reports itself
    in each test that needs it without being compiled again.  Without the toolchain,
    :func:`require_cython` skips, or fails in the ``cython_kr`` job.
    ``conftest.sec_build`` is the session's one instance.
    """

    def __init__(self, tmp_path_factory):
        self._factory = tmp_path_factory
        self._done = {}

    def __call__(self, name):
        if name not in self._done:
            tool = require_cython()
            try:
                out = self._factory.mktemp(name)
                package = tool.build(model_path(name).parent, model=name, out=out)
                pxd = (package / "_mx_classes.pxd").read_text(encoding="utf-8")
                self._done[name] = Build(name, out, package, pxd)
            except Exception as err:            # kept, and raised to every asker
                self._done[name] = err
        built = self._done[name]
        if isinstance(built, Exception):
            raise built
        return built


def compiled_case(build, dest, *, model_points=None, model_point_file=None, edits=None):
    """A directory where modelx and the compiled model read the same inputs; its model.

    :func:`temp_inputs` copies the model and its CSVs into ``dest``, with
    ``model_points`` and ``edits`` as it takes them, and the compiled package of ``build``
    is copied beside them.  The package reads the CSVs of the directory that holds it
    (USLIB-SEC-PLAN.md F6), so it reads the copies, as the model folder returned does.
    ``model_point_file`` defaults to the SEC table's name in the model's spec.
    """
    if model_point_file is None:
        spec = SEC_SPECS.get(build.name)
        model_point_file = (spec.model_point_file if spec is not None
                            else "model_point_table_sec.csv")
    folder = temp_inputs(dest, model_path(build.name), model_points=model_points,
                         model_point_file=model_point_file, edits=edits)
    shutil.copytree(build.package, pathlib.Path(dest) / build.package.name,
                    ignore=shutil.ignore_patterns("__pycache__", "*.c", "*.html"))
    return folder


COMPILED_RUNNER = '''\
"""Run calls on a compiled SEC package in a child process, and pickle what they returned.

    python runner.py <case dir> <package> <job> <result> <stack KiB> <thread | main>
"""
import ctypes
import importlib
import importlib.machinery
import os
import pickle
import sys
import threading

import numpy as np

case, package, job_path, result_path, kib, where = sys.argv[1:7]
sys.path.insert(0, case)
with open(job_path, "rb") as f:
    job = pickle.load(f)
model = importlib.import_module(package).mx_model
for ref, value in job["refs"].items():
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)

# Whether each space's class came from an extension module: a package whose build lost one
# still imports, from the translated .py beside it, and computes the same numbers.
suffixes = tuple(importlib.machinery.EXTENSION_SUFFIXES)
compiled = {type(space).__name__: sys.modules[type(space).__module__].__file__.endswith(
    suffixes) for space in (model.Data, model.Projection)}
values, stack = {}, {}


def reservation():
    """The calling thread's stack in bytes, as reserved: from Windows, or from glibc's
    pthread_getattr_np; None elsewhere, as on macOS."""
    if os.name == "nt":
        low, high = ctypes.c_size_t(), ctypes.c_size_t()
        ctypes.windll.kernel32.GetCurrentThreadStackLimits(ctypes.byref(low),
                                                            ctypes.byref(high))
        return high.value - low.value
    try:
        libc = ctypes.CDLL(None)
        libc.pthread_self.restype = ctypes.c_ulong
        attr, size = ctypes.create_string_buffer(256), ctypes.c_size_t()
        if libc.pthread_getattr_np(ctypes.c_ulong(libc.pthread_self()), attr):
            return None
        libc.pthread_attr_getstacksize(attr, ctypes.byref(size))
        libc.pthread_attr_destroy(attr)
        return size.value
    except (AttributeError, OSError):       # no glibc
        return None


def called(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, a memoryview as an array."""
    try:
        value = call()
    except Exception as err:
        return ("raised", f"{type(err).__name__}: {err}")
    if type(value).__name__ == "_memoryviewslice":
        value = np.asarray(value)
    return ("ok", value)


def run():
    stack["reserved"] = reservation()
    for idx, calls in job["calls"].items():
        proj = model.Projection[idx]
        values[idx] = [called(lambda: getattr(proj, name)(*args)) for name, args in calls]
        del proj
        del model.Projection[idx]
    for name in job.get("data", ()):
        data[name] = called(getattr(model.Data, name))


def on_stack(kib):
    """Run :func:`run` in a thread whose stack is ``kib`` KiB, reserved.

    The reservation is what bounds a recursion.  On Windows ``threading.stack_size`` sets
    the stack a thread commits, and the thread reserves the executable's own, 2,000,000
    bytes for python.exe, so the thread is made by CreateThread with
    STACK_SIZE_PARAM_IS_A_RESERVATION instead.
    """
    if os.name != "nt":
        threading.stack_size(kib * 1024)
        thread = threading.Thread(target=run)
        thread.start()
        thread.join()
        return
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    start = ctypes.WINFUNCTYPE(wintypes.DWORD, wintypes.LPVOID)
    kernel32.CreateThread.argtypes = (wintypes.LPVOID, ctypes.c_size_t, start,
                                      wintypes.LPVOID, wintypes.DWORD, wintypes.LPDWORD)
    kernel32.CreateThread.restype = wintypes.HANDLE
    kernel32.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    failed = []

    def body(_):
        try:
            run()
        except BaseException as err:
            failed.append(err)
        return 0

    entry = start(body)
    handle = kernel32.CreateThread(None, kib * 1024, entry, None, 0x00010000, None)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    kernel32.WaitForSingleObject(handle, 0xFFFFFFFF)
    kernel32.CloseHandle(handle)
    if failed:
        raise failed[0]


data = {}
if where == "main":
    run()
else:
    on_stack(int(kib))
with open(result_path, "wb") as f:
    pickle.dump({"compiled": compiled, "values": values, "data": data, "stack": stack}, f)
'''
"""The child that :func:`run_compiled` starts: it imports the compiled package, sets the
References, and makes the calls, in a thread of the stack asked for or on its main
thread."""


def run_compiled(case_dir, package, job, *, stack_kib=1024, main_thread=False,
                 timeout=600):
    """Run ``job`` on the compiled ``package`` in ``case_dir``, in a child; what it found.

    ``job`` is ``{"refs": {name: value}, "calls": {idx: [(cell, args), ...]}}``, and may
    name ``"data"``, a list of ``Data`` cells to read once the calls are made.  The child
    sets each Reference on the base ``Projection``, or one named ``"Data.<name>"`` on
    ``Data``, before any ItemSpace is made or any cell computed, then makes each point's
    calls in order, on ``Projection[idx]``, in a thread whose stack is ``stack_kib`` KiB or,
    with ``main_thread``, on its main thread, which is what ``run_sec.py --cython`` runs on.
    A compiled chain of cells runs on the C stack, which the interpreter's recursion limit
    does not count (F7).  The thread's stack is reserved at that size on every platform:
    ``threading.stack_size`` sets it on POSIX, and on Windows, where that sets only the
    stack a thread commits, the child makes the thread itself (``COMPILED_RUNNER``).

    Returns ``{"exit": code, "stderr": its last lines}``, and when the child exited 0:
    ``"compiled"``, whether each space's class came from an extension module; ``"values"``,
    ``{idx: [("ok", value) or ("raised", "Type: message"), ...]}`` in the calls' order,
    an array returned as a numpy array; ``"data"``, ``{cell: ("ok", value) or ("raised",
    ...)}`` for the ``Data`` cells named; and ``"stack"``, ``{"reserved": bytes}``, the
    stack the thread that made the calls has, read back from Windows or glibc, ``None``
    where neither tells.  A child that dies on its stack has a nonzero exit and no values.
    """
    import os
    import pickle
    import subprocess
    import sys
    import tempfile
    case_dir = pathlib.Path(case_dir)
    work = pathlib.Path(tempfile.mkdtemp(prefix="run_", dir=case_dir.parent))
    runner, job_path, result = work / "runner.py", work / "job.pickle", work / "got.pickle"
    runner.write_text(COMPILED_RUNNER, encoding="utf-8")
    job_path.write_bytes(pickle.dumps(job))
    done = subprocess.run(
        [sys.executable, "-P", str(runner), str(case_dir), package, str(job_path),
         str(result), str(stack_kib), "main" if main_thread else "thread"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=timeout)
    found = {"exit": done.returncode, "stderr": done.stderr[-4000:]}
    if done.returncode == 0:
        found.update(pickle.loads(result.read_bytes()))
    return found


# ---------------------------------------------------------------------------
# What may stay Python (R17)


def reporting_cells(name, space):
    """The cells of SEC model ``name``'s ``Projection`` that may stay Python (R17).

    ``model_point``, every ``result_*`` report, every ``check_*`` check but the per-``t``
    ``*_resid`` cells a check reads, and the label accessors the registry entry names
    under ``"reporting"`` (:mod:`kr_registry`): cells that hand a reader a table row, text,
    a DataFrame or a verdict.  And the engine cells it names under ``"engine"``: S's cells
    of float parameters, or of no parameter returning a list, a dict or a DataFrame (M24),
    kept for a reader and for T1, which no compiled cell calls (R14).
    They are the typing guard's allowlist (:func:`typing_faults`), and no other cell may
    call one (:func:`static_faults`), so every cell a projection runs compiles to C; an
    engine cell may call another.  ``space`` is the model's ``Projection``.
    """
    from kr_registry import meta
    declared = set(meta(name).get("reporting", ())) | set(meta(name).get("engine", ()))
    return frozenset(
        cell for cell in space.cells
        if cell == "model_point" or cell.startswith("result_") or cell in declared
        or (cell.startswith("check_") and not cell.endswith("_resid")))


def engine_faults(space, declared, sized, reporting=()):
    """Where the cells an entry's ``"engine"`` names are not what R14 admits, a line each.

    Each must be a cell of ``space``, the model's ``Projection``, and none a reporting
    cell, ``reporting`` being the entry's ``"reporting"``.  Each must take a parameter
    that no ``spec_sec.py`` size names, ``sized`` holding the names it sizes, since a cell
    keyed by sized ints compiles to C and needs no admission; or take none and return
    what no C type holds, a list, a dict or a DataFrame, found by calling it on the
    space's first point, as ``DIA_US_SEC``'s ``qlac_flags`` and premium schedule do (M24).
    And no other formula of ``space`` may call one, an engine cell excepted, so that every
    cell a projection runs is C.
    """
    import ast
    import textwrap
    point = space[0] if space.parameters else space
    found = []
    for cell in declared:
        if cell not in space.cells:
            found.append(f"{cell} is not a Projection cell")
        elif cell in reporting:
            found.append(f"{cell} is a reporting cell too")
        elif not set(space.cells[cell].parameters) - sized:
            if not space.cells[cell].parameters and isinstance(
                    point.cells[cell](), (list, dict, pd.DataFrame)):
                continue
            found.append(f"{cell} takes only parameters spec_sec.py sizes, "
                         f"{space.cells[cell].parameters}, so it compiles to C")
    for name, cells in space.cells.items():
        if name in declared:
            continue
        tree = ast.parse(textwrap.dedent(cells.formula.source))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in declared):
                found.append(f"{name} calls the engine cell {node.func.id}")
    return found


def _names_bound(node, tree):
    """The text constants a sample's loop variable ``node`` can take, or ``None``.

    ``node`` is the name a ``getattr`` call reads its attribute from, as in ``for label in
    LABELS: getattr(p, label)()``.  It is resolved through the ``for`` loop that binds it:
    over a literal tuple, list or set of text, or a module-level name assigned one; or,
    where the loop binds it first of a pair, over ``.items()`` of a dict literal, or of a
    module-level name assigned one, its keys.  Any other loop, one over names the sample
    computes, is not resolved.
    """
    import ast
    assigned = {}
    for statement in tree.body:
        if isinstance(statement, ast.Assign):
            for target in statement.targets:
                if isinstance(target, ast.Name):
                    assigned[target.id] = statement.value

    def texts(value):
        if isinstance(value, ast.Name):
            value = assigned.get(value.id)
        if isinstance(value, (ast.Tuple, ast.List, ast.Set)):
            found = [e.value for e in value.elts
                     if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            return set(found) if len(found) == len(value.elts) else None
        return None

    def keys(value):
        if isinstance(value, ast.Name):
            value = assigned.get(value.id)
        if isinstance(value, ast.Dict):
            found = [k.value for k in value.keys
                     if isinstance(k, ast.Constant) and isinstance(k.value, str)]
            return set(found) if len(found) == len(value.keys) else None
        return None

    for loop in ast.walk(tree):
        if not isinstance(loop, ast.For):
            continue
        if isinstance(loop.target, ast.Name) and loop.target.id == node.id:
            if any(child is node for child in ast.walk(loop)):
                return texts(loop.iter)
        if (isinstance(loop.target, ast.Tuple) and loop.target.elts
                and isinstance(loop.target.elts[0], ast.Name)
                and loop.target.elts[0].id == node.id
                and any(child is node for child in ast.walk(loop))):
            it = loop.iter
            if (isinstance(it, ast.Call) and isinstance(it.func, ast.Attribute)
                    and it.func.attr == "items" and not it.args):
                return keys(it.func.value)
            return None
    return None


def sample_engine_faults(source, engine, parameterless=()):
    """Where a ``sample_sec.py`` calls an ``"engine"`` cell of the registry's nowhere.

    No compiled cell calls an engine cell (:func:`engine_faults`), so the sample's own
    call is the only trace mx2cy types it from: one the sample stops calling compiles with
    object parameters, and C3 still passes, since it admits an engine cell's dict cache by
    name (R14, M25).  So each cell of ``engine`` must be called in ``source``, the
    sample's code, read statically: as an attribute, ``p.bs_call(...)``, through
    ``getattr`` with its name as text, or through ``getattr`` with a loop variable that
    :func:`_names_bound` resolves to a set of names holding it.  A cell of
    ``parameterless``, the engine cells taking no parameter, is called too by a loop that
    calls ``getattr(p, name)()`` over names the sample computes, as a sample that calls
    every cell of no parameter does: such a cell returns a list, a dict or a DataFrame,
    an object traced or not.  Returns a line per cell not called.
    """
    import ast
    tree = ast.parse(source)
    parents = {child: node for node in ast.walk(tree)
               for child in ast.iter_child_nodes(node)}
    called, computed = set(), False
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if isinstance(node.func, ast.Attribute):
            called.add(node.func.attr)
        if not (isinstance(node.func, ast.Name) and node.func.id == "getattr"
                and len(node.args) >= 2):
            continue
        name = node.args[1]
        if isinstance(name, ast.Constant) and isinstance(name.value, str):
            called.add(name.value)
        elif isinstance(name, ast.Name):
            bound = _names_bound(name, tree)
            if bound is not None:
                called |= bound
            else:
                up = parents.get(node)
                if (isinstance(up, ast.Call) and up.func is node and not up.args
                        and not up.keywords):
                    computed = True
    return [f"sample_sec.py calls no engine cell {cell}(): untraced, it compiles taking "
            f"objects, which C3 admits in an engine cell (R14)"
            for cell in engine
            if cell not in called and not (computed and cell in parameterless)]


def reporting_columns_faults(entry):
    """Where a registry entry's ``"reporting_columns"`` is not what R17 lets it say (M23).

    The key says what a label accessor returns where that is not its point's column of
    the label's own name (:mod:`kr_registry`).  It is a stage-``"EC"`` key, as
    ``"reporting"`` is, a dict whose every key is a label ``"reporting"`` names, each
    mapped to one of three shapes: a column name; a non-empty dict of argument to column
    name, for a label taking one argument; or a pair of a column name and a non-empty
    dict of value to label, for a label returning the column's value through the dict.
    ``entry`` is a :func:`kr_registry.meta` dict.  Returns a line per fault.
    """
    if "reporting_columns" not in entry:
        return []
    columns = entry["reporting_columns"]
    if entry.get("stage") != "EC":
        return [f"reporting_columns is declared at stage {entry.get('stage')!r}; it widens "
                f"the compiled model's label check, and the key belongs to stage 'EC'"]
    if not (isinstance(columns, dict) and columns):
        return [f"reporting_columns is {columns!r}, not a non-empty dict of labels"]
    lines = []
    reporting = entry.get("reporting", ())
    for label, shape in columns.items():
        if label not in reporting:
            lines.append(f"reporting_columns names {label!r}, which reporting does not")
        if isinstance(shape, str):
            continue
        if isinstance(shape, dict):
            if not (shape and all(isinstance(c, str) for c in shape.values())):
                lines.append(f"reporting_columns[{label!r}] is {shape!r}, not a non-empty "
                             f"dict of argument to column")
            continue
        if (isinstance(shape, tuple) and len(shape) == 2 and isinstance(shape[0], str)
                and isinstance(shape[1], dict) and shape[1]):
            continue
        lines.append(f"reporting_columns[{label!r}] is {shape!r}: neither a column, a dict "
                     f"of argument to column, nor a pair of a column and a dict of value "
                     f"to label")
    return lines


def _label_calls(shape):
    """``[(args, column, mapping)]``: how :func:`label_faults` calls a label of ``shape``,
    its ``"reporting_columns"`` entry or its own name."""
    if isinstance(shape, dict):
        return [((arg,), column, None) for arg, column in shape.items()]
    if isinstance(shape, tuple):
        return [((), shape[0], shape[1])]
    return [((), shape, None)]


def label_faults(model, name, entry=None):
    """C5's check of the label accessors: each returns its point's column (R17), a line
    per fault.

    For each label SEC model ``name``'s registry entry names under ``"reporting"`` and
    ``model``'s ``Projection`` holds, on every point of the table: called as the entry's
    ``"reporting_columns"`` says (:func:`reporting_columns_faults`), or bare where it says
    nothing, the label must return its point's column as the table holds it, through the
    pair's dict where the shape is a pair, a value the dict lacks as it is.  Text must
    equal the column's text; a blank column, NaN, is the label's value where the label
    returns NaN, as ``SPIA_US_SEC``'s ``sex(2)`` does on a single-life point; anything else,
    a raise among them, is a fault, as is a column the table lacks.  And an entry must be
    needed: a label the entry names as a column or a pair, whose own name is also a
    column, must not return that column, its default, on every point, which would leave
    the entry stale.  ``entry`` stands in for the registry's, as a harness test's does.
    """
    from kr_registry import meta, point_keys, projection
    entry = meta(name) if entry is None else entry
    columns = entry.get("reporting_columns", {})
    labels = [cell for cell in entry.get("reporting", ()) if cell in model.Projection.cells]
    found, own, points = [], {cell: 0 for cell in columns}, 0
    table = model.Data.model_point_table()
    for key, point_id in zip(point_keys(model), table.index):
        points += 1
        proj = projection(model, key)
        row = proj.model_point()
        for cell in labels:
            for args, column, mapping in _label_calls(columns.get(cell, cell)):
                call = f"Projection.{cell}({', '.join(repr(a) for a in args)})"
                try:
                    got = proj.cells[cell](*args)
                except Exception as err:            # reported, so the scan goes on
                    found.append(f"{call} raised {_error_text(err)} at point {point_id}, "
                                 f"where the label returns the point's {column!r} column "
                                 f"(R17)")
                    continue
                if column not in row.index:
                    found.append(f"{call}: the table has no {column!r} column, which the "
                                 f"registry says it returns (R17)")
                    continue
                want = row[column]
                if mapping is not None and isinstance(want, str):
                    want = mapping.get(want, want)
                blank = (isinstance(want, float) and want != want
                         and isinstance(got, float) and got != got)
                if not ((isinstance(got, str) and got == want) or blank):
                    found.append(f"{call} returns {got!r} at point {point_id}, where the "
                                 f"label returns the point's {column!r} column, {want!r} "
                                 f"(R17)")
            if (cell in own and not isinstance(columns[cell], dict) and cell in row.index
                    and isinstance(row[cell], str)):
                try:
                    if proj.cells[cell]() == row[cell]:
                        own[cell] += 1
                except Exception:                   # a fault above already
                    pass
    for cell, n in own.items():
        if points and n == points:
            found.append(f"reporting_columns[{cell!r}] is stale: {cell}() returns its own "
                         f"{cell!r} column on every point, its default without the entry")
    return found


# ---------------------------------------------------------------------------
# C3 -- the typing guard, read from what the compiler generated


C_SCALARS = frozenset({"bint", "long long", "double"})
"""The C types a compiled cell returns and takes: a flag, an integer, a real (F3)."""

_MEMORYVIEW = re.compile(r"const (?:double|long long)\[:(?:, :)*\]")
_PXD_CLASS = re.compile(r"^cdef class _c_(\w+)\(", re.M)
_PXD_CPDEF = re.compile(r"\s+cpdef (.+?) (\w+)\(_c_\w+ self((?:, [^)]*)?)\)\s*")
_PXD_CACHE = re.compile(r"\s+cdef (.+?)((?:\[\d+\])*) _v_(\w+)\s*")


def pxd_declarations(pxd, space):
    """What a generated ``_mx_classes.pxd`` declares for the cells of one space.

    Returns ``(cells, caches)``: ``{cell: (return type, ((type, parameter), ...))}`` for
    each cell compiled to a ``cpdef`` method, and ``{cell: (type, sizes)}`` for each cell's
    cache, ``sizes`` being the dimensions of its C array, ``()`` for a single value.  A
    cell missing from ``cells`` stayed a Python method.  ``space`` is the space's name,
    ``"Projection"``; a space the file does not declare has neither.
    """
    blocks = _PXD_CLASS.split(pxd)
    body = dict(zip(blocks[1::2], blocks[2::2])).get(space, "")
    cells, caches = {}, {}
    for line in body.splitlines():
        found = _PXD_CPDEF.fullmatch(line)
        if found and not found.group(2).startswith("_mx"):
            params = tuple(tuple(part.strip().rsplit(" ", 1))
                           for part in found.group(3).split(",") if part.strip())
            cells[found.group(2)] = (found.group(1), params)
            continue
        found = _PXD_CACHE.fullmatch(line)
        if found:
            sizes = tuple(int(n) for n in re.findall(r"\[(\d+)\]", found.group(2)))
            caches[found.group(3)] = (found.group(1), sizes)
    return cells, caches


def data_readers(model):
    """The ``Data`` cells of ``model`` that read an input file: its readers (R5).

    A reader is a cell whose formula names a ``Data`` Reference ending ``_file`` outside
    its ``raise`` statements, as ``model_point_table()`` names ``model_point_file``.  R5
    keeps the S model's readers as they are, Python objects returning DataFrames, and a
    reader of an SEC-only companion file is one too (D8): IUL's in-force ladder, DIA's
    premium schedule.  A cell that only quotes a file's name in a refusal is not one.
    """
    import ast
    files = {ref for ref in model.Data.refs if ref.endswith("_file")}
    found = set()
    for name, cells in model.Data.cells.items():
        tree, _, _, exempt = _syntax(cells)
        if any(isinstance(node, ast.Name) and node.id in files and node not in exempt
               for node in ast.walk(tree)):
            found.add(name)
    return frozenset(found)


def typing_faults(build, model, *, reporting, new_data):
    """C3: what the compiled model holds as Python objects, from its declarations.

    Every ``Projection`` cell of ``model`` outside ``reporting`` (:func:`reporting_cells`)
    must compile to a method returning one of :data:`C_SCALARS` and taking only them, and
    none of their caches may be a Python dict.  Every ``Data`` cell of ``new_data``, the
    ones the S twin lacks, must return a typed memoryview of int64 or float64, or a C
    scalar (R5), but for the readers among them (:func:`data_readers`), which stay
    Python, as the S model's own do.  ``model`` is the modelx model ``build`` was
    compiled from.  Returns a line per fault, empty when the declarations are all C.
    """
    lines = []
    cells, caches = pxd_declarations(build.pxd, "Projection")
    for name in sorted(set(model.Projection.cells) - set(reporting)):
        if name not in cells:
            lines.append(f"Projection.{name} did not compile: it stays a Python method, as "
                         f"one does whose name a call with keywords uses, and an uncached "
                         f"one whose formula holds a generator, a lambda or a nested def "
                         f"(F3)")
            continue
        returns, params = cells[name]
        if returns not in C_SCALARS:
            lines.append(f"Projection.{name} returns {returns}, not a C scalar: a cell "
                         f"mx2cy has no trace of, one the sample never calls or an "
                         f"uncached one, whose formula modelx-cython 0.1.0 never traces "
                         f"(R14), or one returning what mx2cy cannot type, a numpy bool, "
                         f"text, a tuple or a DataFrame (F3)")
        for kind, param in params:
            if kind not in C_SCALARS:
                lines.append(f"Projection.{name} takes {param} as {kind}: a timing or a "
                             f"kind passed as text, not as an int code (R9), or a cell "
                             f"mx2cy has no trace of, as above")
        if caches.get(name, ("",))[0] == "dict":
            lines.append(f"Projection.{name} caches its values in a Python dict")
    data_cells, _ = pxd_declarations(build.pxd, "Data")
    for name in sorted(set(new_data) - data_readers(model)):
        if name not in data_cells:
            lines.append(f"Data.{name} did not compile: it stays a Python method")
            continue
        returns = data_cells[name][0]
        if returns not in C_SCALARS and not _MEMORYVIEW.fullmatch(returns):
            lines.append(f"Data.{name} returns {returns}, not a typed memoryview or a C "
                         f"scalar: an array of bools, objects or text, or one a cell uses "
                         f"whole (R5, R13)")
    return lines


def object_cells(name, space):
    """The cells of SEC model ``name``'s ``Projection`` that must compile to ``object``.

    ``model_point``, every ``result_*`` report and the label accessors the registry entry
    names under ``"reporting"``: the reporting cells that hand a reader a table row, a
    DataFrame or a point's column as read, which ``Data`` may hold as text, a number or a
    blank.  The other reporting cells of :func:`reporting_cells` are typed: a ``check_*``
    returns a ``bint``, and an ``"engine"`` cell a C scalar.  ``space`` is the model's
    ``Projection``.
    """
    from kr_registry import meta
    labels = set(meta(name).get("reporting", ()))
    return frozenset(cell for cell in space.cells
                     if cell == "model_point" or cell.startswith("result_")
                     or cell in labels)


def object_return_faults(build, cells, refusing=frozenset()):
    """C3 of the reporting cells: each of ``cells`` that compiled returns ``object``.

    A label accessor returns its point's column as read, and ``Data`` accepts a label that
    is not text, a blank or a number.  mx2cy types a cell from what the sample's calls
    return, so an accessor the sample traces on text alone compiles to ``str``, and the
    compiled model raises ``TypeError`` where modelx returns the value.  The sample
    therefore calls each on a point whose label is not text too, and this holds what it
    makes of that: every cell of ``cells`` (:func:`object_cells`) that ``build``'s
    ``_mx_classes.pxd`` declares returns ``object``, but a label of ``refusing``, which
    modelx refuses wherever its column is not text (:func:`labels_refusing_non_text`), as
    a label validating its column does: it returns text or raises, in either engine.  One
    left a Python method is not declared, and returns what modelx does.  Returns a line
    per fault.
    """
    declared, _ = pxd_declarations(build.pxd, "Projection")
    return [f"Projection.{name} returns {declared[name][0]}, where a reporting cell "
            f"returns object: a label the sample traced on text alone, which raises "
            f"TypeError compiled on a label Data holds as a number or a blank, where "
            f"modelx returns it (R17)"
            for name in sorted(cells)
            if name in declared and declared[name][0] != "object" and name not in refusing]


def labels_refusing_non_text(name, labels):
    """The labels of ``labels`` that SEC model ``name`` refuses, in their own formula,
    wherever they are not text.

    Each label is called, in modelx, on the committed model whose table,
    ``Data.model_point_table()``, is replaced by an input value holding the first point's
    column blank, and then the number 7, past every check ``Data``'s reader makes; called
    as the registry's ``"reporting_columns"`` says (:func:`label_faults`), at each
    argument.  A label is refusing where every such call raises, as a label validating
    its column does.  A refusal of ``Data``'s is not the label's, and is not sought: a
    key label returns a number where its tables are keyed by numbers.  A refusing label
    returns text or raises, so it may compile to ``str`` (:func:`object_return_faults`).
    """
    from kr_registry import meta, point_keys, projection
    columns = meta(name).get("reporting_columns", {})
    refusing = set()
    for label in sorted(labels):
        refused = True
        for args, column, _ in _label_calls(columns.get(label, label)):
            for value in (None, 7):
                if not refused:
                    break
                model = mx.read_model(model_path(name),
                                      name=f"{name}_text_{next(_c4_names)}")
                try:
                    table = model.Data.model_point_table().astype({column: object})
                    table.iloc[0, table.columns.get_loc(column)] = value
                    model.Data.model_point_table[()] = table
                    proj = projection(model, point_keys(model)[0])
                    try:
                        proj.cells[label](*args)
                        refused = False
                    except Exception:       # the label's own refusal, which is sought
                        pass
                finally:
                    model.close()
        if refused:
            refusing.add(label)
    return frozenset(refusing)


def spec_faults(build, spec_path):
    """C3's check of the spec: each C-array cache is the size ``spec_path`` gives (F4).

    mx2cy sizes the cache of every cell with integer parameters from the spec's
    ``cells_param_size``, keyed by the parameters' names, and it ignores without a word a
    key that no cell takes, a misspelt one, sizing those caches from the sample's largest
    argument instead, which the committed points fit.  So the spec is read here as mx2cy
    reads it, with ``ast.literal_eval``, and every compiled ``Projection`` cell taking
    only C integers must have a size for its parameters and a cache of exactly that size,
    and every size must be taken by some cell.  A sample argument beyond the size, which
    enlarges the cache, is reported too.  Returns a line per fault.
    """
    import ast
    spec = ast.literal_eval(pathlib.Path(spec_path).read_text(encoding="utf-8"))
    given = spec.get("spaces", {}).get("Projection", {}).get("cells_param_size", {})
    sizes = {(key if isinstance(key, tuple) else (key,)):
             (tuple(size) if isinstance(size, (tuple, list)) else (size,))
             for key, size in given.items()}
    cells, caches = pxd_declarations(build.pxd, "Projection")
    lines, taken, spec_name = [], set(), pathlib.Path(spec_path).name
    for name, (_, params) in sorted(cells.items()):
        if not params or any(kind != "long long" for kind, _ in params):
            continue
        key = tuple(param for _, param in params)
        kind, cache = caches.get(name, ("", ()))
        if key in sizes:
            taken.add(key)
        if kind == "dict":
            continue                        # typing_faults reports a dict cache
        if key not in sizes:
            lines.append(f"Projection.{name}: {spec_name} gives no size for {key}, so the "
                         f"sample sized its cache, {cache}")
        elif cache != sizes[key]:
            lines.append(f"Projection.{name}: a cache of {cache}, where {spec_name} gives "
                         f"{sizes[key]}")
    for key in sorted(set(sizes) - taken):
        lines.append(f"{spec_name} sizes {key}, which no compiled cell takes: mx2cy "
                     f"ignores the size, as it ignores a misspelt name")
    return lines


# The C function Cython writes for one Projection formula, and its body: the definition at
# the start of a line, up to the closing brace that ends its own line.
_C_FORMULA = re.compile(
    r"^static [^\n;{]*?__pyx_f_\w+?_c_Projection__f_(\w+)\([^)]*\) \{\n(.*?)\n\}\n",
    re.S | re.M)

REQUIRED_DIRECTIVES = {"infer_types": "True", "cpow": "True"}
"""The directives the library's ``build_sec_cy.py`` puts at the top of each translated
space module, which C3 requires: without ``infer_types`` an integer local stays a Python
object, and without ``cpow`` a power is complex, and drifts from modelx in its last bits
(M14)."""

# What a formula's C does that is Python's work: a builtin it looks up and calls, other
# than an exception a refusal raises, and a list, dict or set it builds.
_C_BUILTIN = re.compile(r"__pyx_builtin_(\w+)")
_C_CONTAINER = re.compile(r"\b(PyList_New|PyDict_New|__Pyx_PyDict_NewPresized|PySet_New)\b")


def _directives(line):
    """The directives of a ``# cython: a=b, c=d`` line, ``{name: value}``, or ``None``."""
    head, _, body = line.partition(":")
    if head.replace(" ", "") != "#cython":
        return None
    pairs = [part.split("=", 1) for part in body.split(",") if part.strip()]
    return {k.strip(): v.strip() for k, v in (p for p in pairs if len(p) == 2)}


def c_faults(build, *, reporting, python_calls=None):
    """C3 on the generated C: the Python a compiled formula still runs.

    A cell typed ``double`` can compute in Python all the same, and its declaration does
    not show it.  So the C of every ``Projection`` formula outside ``reporting`` must
    declare no ``PyObject`` local, which turns every operation on it into a call into the
    interpreter; call no Python builtin, such as ``round`` or ``sum``, but the exceptions a
    refusal raises and those ``python_calls``, the registry's ``"python_calls"``
    (:mod:`kr_registry`), admits in that cell, ``{cell: (builtin, ...)}``; and build no
    list, dict or set.  Under Cython's default inference an
    integer local used in arithmetic, and any loop counter, is a Python object, and a
    power of two doubles is complex, so every translated space module must begin with the
    directives of :data:`REQUIRED_DIRECTIVES`, which the library's ``build_sec_cy.py``
    writes.
    An uncached cell has no ``_f_`` formula, its public method being its formula, so its
    body is not read here; mx2cy types no such cell, and :func:`typing_faults` and
    :func:`static_faults` refuse it.  Returns a line per fault.
    """
    lines, python_calls = [], python_calls or {}
    for module in sorted(build.package.rglob("_mx_classes.py")):
        first = module.read_text(encoding="utf-8").split("\n", 1)[0]
        given = _directives(first) or {}
        missing = [f"{k}={v}" for k, v in REQUIRED_DIRECTIVES.items() if given.get(k) != v]
        if missing:
            lines.append(f"{module.name} begins {first!r}, without {', '.join(missing)}: "
                         f"build_sec_cy.py puts them on its first line")
    source = build.package / "_mx_classes.c"
    if not source.is_file():
        return lines + [f"no generated C at {source}"]
    found = 0
    for match in _C_FORMULA.finditer(source.read_text(encoding="utf-8", errors="replace")):
        found += 1
        name, body = match.group(1), match.group(2)
        if name in reporting:
            continue
        objects = sorted(set(re.findall(r"PyObject \*__pyx_v_(\w+)", body)))
        if objects:
            lines.append(f"Projection.{name} keeps Python objects in its C locals: "
                         f"{', '.join(objects)}")
        builtins = sorted({b for b in _C_BUILTIN.findall(body)
                           if not b.endswith(("Error", "Exception", "Warning"))}
                          - set(python_calls.get(name, ())))
        if builtins:
            lines.append(f"Projection.{name} calls the Python builtin "
                         f"{', '.join(builtins)} (R12, R16)")
        built = sorted({kind for kind in _C_CONTAINER.findall(body)})
        if built:
            lines.append(f"Projection.{name} builds a Python list, dict or set "
                         f"({', '.join(built)}) (R10, R12)")
    if not found:
        lines.append(f"no Projection formula in {source.name}: its layout has changed "
                     f"under this check")
    return lines


# ---------------------------------------------------------------------------
# C4 -- the compiled model against modelx, cell by cell


COMPILED_RTOL = 1e-12
"""C4's tolerance where it is not exact: relative, floored at the same fraction of the
cell's magnitude (:func:`exact_here`)."""


def exact_here():
    """Whether C4 holds the compiled model to modelx bit for bit on this machine.

    On x86-64 it does.  The library's ``build_sec_cy.py`` compiles with
    ``-ffp-contract=off`` there, after any ``-march`` the interpreter's flags or ``CFLAGS``
    give, so that gcc and clang fuse no multiply and add into one rounding, which they do
    by default wherever the target has fused multiply-add; MSVC, on Windows, emits none for
    x64 without ``/arch:AVX2``, which setuptools does not pass.  And with ``cpow=True`` the
    compiled power is the C ``pow`` that Python's float power calls.  So a compiled cell
    does modelx's arithmetic in modelx's order, and every value Term's tables reach is
    identical (M14).  Elsewhere, on arm64 among others, no run has shown it yet, and C4
    compares to :data:`COMPILED_RTOL` instead.
    """
    import platform
    return platform.machine().lower() in ("x86_64", "amd64")

_c4_names = itertools.count(1)


def full_sweep(proj):
    """Evaluate on one point every value C4 compares, and return what raised.

    Every cell without parameters, the reports among them, and then, for ``t = 0 ..
    proj_len()`` in ascending order, every cell whose one parameter is ``t``: the frame,
    and the month after it, which the count's roll-forward reads.  What those reach is
    evaluated with them: a cell keyed by a timing, a policy year or a duration, at every
    argument the frame asks of it.  A call that raises is recorded, ``{(cell, args):
    "Type: message"}``, and the sweep goes on, unless it is ``proj_len()`` itself.
    """
    raised = {}

    def call(name, args):
        try:
            proj.cells[name](*args)
        except Exception as err:            # recorded, for a raise to meet a raise
            raised[(name, args)] = _error_text(err)

    for name, cells in proj.cells.items():
        if not cells.parameters:
            call(name, ())
    if "proj_len" not in proj.cells or ("proj_len", ()) in raised:
        return raised
    monthly = [name for name, cells in proj.cells.items()
               if tuple(cells.parameters) == ("t",)]
    for t in range(proj.proj_len() + 1):
        for name in monthly:
            call(name, (t,))
    return raised


def _cached_values(proj):
    """``{(cell, args): value}`` for every value ``proj`` has cached, in cache order."""
    found = {}
    for name, cells in proj.cells.items():
        n_params = len(cells.parameters)
        for key in list(cells.keys()):
            args = _args(key, n_params)
            found[(name, args)] = cells(*args)
    return found


# The kinds of value most cells return, which C4 compares at once when they are identical.
_PLAIN = (float, int, bool, str)


def _kind(x):
    """C4's kind of a value: a bool, an int and a real stay apart, numpy's or Python's."""
    kind = type(x)
    if kind is float:
        return "float"
    if kind is bool or isinstance(x, np.bool_):
        return "bool"
    if isinstance(x, numbers.Integral):
        return "int"
    if isinstance(x, numbers.Real):
        return "float"
    return kind.__name__


def _scaled_close(a, b, scale, rtol=COMPILED_RTOL):
    """Within ``rtol`` of the larger of the two, or of ``scale``; at 0, identical."""
    if a == b or (a != a and b != b):
        return True
    if not (math.isfinite(a) and math.isfinite(b)):
        return False
    return abs(a - b) <= rtol * max(abs(a), abs(b), scale)


def _magnitude(values):
    """The largest finite absolute value among the numbers of ``values``; 0.0 if none."""
    found = [abs(float(v)) for v in values if _kind(v) in ("int", "float")]
    return max((v for v in found if math.isfinite(v)), default=0.0)


def _series_text(want, have, rtol=COMPILED_RTOL):
    """How two Series on the same labels differ, value by value, or ``None``."""
    a, b = want.tolist(), have.tolist()
    scale = _magnitude(a)
    bad = [i for i, (x, y) in enumerate(zip(a, b)) if _value_text(x, y, scale, rtol)]
    if not bad:
        return None
    first = bad[0]
    return (f"{len(bad)} of {len(a)} differ, first at {_py(want.index[first])!r}: "
            f"{_value_text(a[first], b[first], scale, rtol)}")


def _value_text(want, have, scale, rtol=COMPILED_RTOL):
    """Why ``have``, a compiled value, is not ``want``, modelx's; ``None`` when it is.

    A bool, an int and a real must stay what they are, and ints compare exactly; reals
    compare within ``rtol``, floored at ``scale``, the cell's magnitude, and at ``rtol``
    0 must be identical, NaN meeting NaN.  A DataFrame compares column by column on the
    same labels, a Series value by value, each against its own magnitude, an array
    exactly, and anything else by equality.
    """
    kind = _kind(want)
    if kind != _kind(have):
        return f"modelx {_typed(want)}, compiled {_typed(have)}"
    if kind in ("bool", "int", "float"):
        same = (_scaled_close(float(want), float(have), scale, rtol) if kind == "float"
                else want == have)
        return None if same else f"modelx {_py(want)!r}, compiled {_py(have)!r}"
    if isinstance(want, pd.DataFrame):
        if list(want.columns) != list(have.columns) or not want.index.equals(have.index):
            return (f"modelx's frame has columns {list(want.columns)} and {len(want)} "
                    f"rows, the compiled one {list(have.columns)} and {len(have)}")
        parts = [f"column {column!r}: {text}" for column in want.columns
                 if (text := _series_text(want[column], have[column], rtol))]
        return "; ".join(parts) or None
    if isinstance(want, pd.Series):
        if not want.index.equals(have.index):
            return "the two Series have different labels"
        return _series_text(want, have, rtol)
    if isinstance(want, np.ndarray):
        same = (want.shape == have.shape and want.dtype == have.dtype
                and np.array_equal(want, have, equal_nan=want.dtype.kind == "f"))
        return None if same else f"modelx {want!r}, compiled {have!r}"
    return None if want == have else f"modelx {want!r}, compiled {have!r}"


def _outcome_text(want, have, scale, rtol=COMPILED_RTOL):
    """Why the compiled outcome is not modelx's, each ``("ok", value)`` or ``("raised",
    "Type: message")``; ``None`` when they agree.  A raise must meet the same raise."""
    if have is None:
        return "the compiled run returned nothing for it"
    if want[0] == have[0] == "ok":
        return _value_text(want[1], have[1], scale, rtol)
    if want[0] == have[0] == "raised" and want[1] == have[1]:
        return None
    show = {"ok": lambda v: f"returned {_typed(v)}" if _kind(v) in ("bool", "int", "float")
            else f"returned a {type(v).__name__}", "raised": lambda v: f"raised {v}"}
    return f"modelx {show[want[0]](want[1])}, compiled {show[have[0]](have[1])}"


def c4_expected(proj, also=None):
    """What C4 expects of one modelx point: ``{(cell, args): ("ok", value) | ("raised",
    "Type: message")}``.

    :func:`full_sweep` first, then, unless the point's ``proj_len()`` raised, ``also(proj)``
    where it is given, a product's calls of the cells and codes no swept cell reaches, the
    pricing path's closes or a timing no formula passes; then every value the point has
    cached, at every argument, and every raise the sweep recorded.  So what ``also`` calls
    enters the expectation, and the compiled run, which repeats every expected call, makes
    it too.  ``also`` must not raise: it calls only what the point computes.
    """
    raised = full_sweep(proj)
    if also is not None and ("proj_len", ()) not in raised:
        also(proj)
    found = {call: ("ok", value) for call, value in _cached_values(proj).items()}
    found.update((call, ("raised", text)) for call, text in raised.items())
    return found


def compiled_mismatches(build, folder, *, refs=None, stack_kib=65536, limit=50,
                        exact=None, also=None):
    """C4: where the compiled model departs from modelx on the model in ``folder``, cell
    by cell.

    ``folder`` is the model folder of a case :func:`compiled_case` made, so modelx and the
    compiled package beside it read the same CSVs.  The model is read from it afresh, under
    a name of its own, ``refs`` are set on its ``Projection``, a name ``"Data.<name>"`` on
    its ``Data``, and every point is swept (:func:`full_sweep`): every value modelx then
    holds in a cache, at every argument, is the expectation, and so is every raise.  A fresh
    read, because the sweep evaluates what no projection asks for, a rate before issue among
    them, which a test of the same model's instance may forbid.  The compiled package then
    makes the same calls on the same points with the same ``refs``, in a child
    (:func:`run_compiled`), on a thread of ``stack_kib`` KiB, and reads every ``Data`` cell
    whose modelx value is an array or a number.  ``also``, a callable of one modelx point,
    adds what it calls to the expectation, and so to the compiled run's calls
    (:func:`c4_expected`); a model's spec gives its own as ``c4_also``
    (:func:`spec_c4_also`).

    They must agree: a number identical where ``exact`` holds, by default where
    :func:`exact_here` does, and elsewhere within :data:`COMPILED_RTOL` relative, floored
    at the cell's largest magnitude on the point; a bool and an int keeping their kind, a
    frame column by column, text exactly, a raise with the same type and message, and
    every ``Data`` array exactly, in dtype and shape too.  Both spaces must come from
    extension modules.  Returns readable lines, ``"point 4: premiums(6): modelx 89.6,
    compiled 89.7"``, empty when the compiled model computes what modelx computes; at
    most ``limit``, the last saying when more were found.
    """
    from kr_registry import point_keys, projection
    folder, refs = pathlib.Path(folder), dict(refs or {})
    rtol = 0.0 if (exact_here() if exact is None else exact) else COMPILED_RTOL
    model = mx.read_model(folder, name=f"{build.name}_c4_{next(_c4_names)}")
    try:
        for ref, value in refs.items():
            if ref.startswith("Data."):
                setattr(model.Data, ref[len("Data."):], value)
            else:
                setattr(model.Projection, ref, value)
        labels = list(model.Data.model_point_table().index)
        keys, expected = point_keys(model), {}
        for key in keys:
            expected[key] = c4_expected(projection(model, key), also)
        data = {}
        for name, cells in model.Data.cells.items():
            try:
                value = cells()
            except Exception as err:            # a raise must meet the same raise
                data[name] = ("raised", _error_text(err))
                continue
            if isinstance(value, np.ndarray) or _kind(value) in ("int", "float"):
                data[name] = ("ok", value)
    finally:
        model.close()
    job = {"refs": refs, "calls": {key: list(found) for key, found in expected.items()},
           "data": list(data)}
    got = run_compiled(folder.parent, build.package.name, job, stack_kib=stack_kib)
    if got["exit"]:
        return [f"the compiled run failed with exit code {got['exit']}:\n{got['stderr']}"]
    lines = [f"{space} was not loaded from an extension module"
             for space, compiled in got["compiled"].items() if not compiled]
    compared = 0
    for key, label in zip(keys, labels):
        found, scales = expected[key], {}
        for (name, _), (status, value) in found.items():
            if status == "ok" and _kind(value) == "float":
                scales[name] = max(scales.get(name, 0.0), _magnitude([value]))
        for ((name, args), want), have in zip(found.items(), got["values"][key]):
            compared += 1
            if (have is not None and want[0] == have[0] == "ok"
                    and type(want[1]) is type(have[1]) and type(want[1]) in _PLAIN
                    and want[1] == have[1]):
                continue                        # identical, the usual case
            text = _outcome_text(want, have, scales.get(name, 0.0), rtol)
            if text:
                lines.append(f"point {label}: {_call(name, args)}: {text}")
    for name, want in data.items():
        compared += 1
        text = _outcome_text(want, got["data"].get(name), 0.0)
        if text:
            lines.append(f"Data.{name}(): {text}")
    if not compared:
        lines.append(f"nothing was compared: {folder} holds no model point")
    if len(lines) > limit:
        lines = lines[:limit - 1] + [f"(and {len(lines) - limit + 1} more)"]
    return lines


def spec_c4_also(name):
    """The ``also`` of SEC model ``name``'s spec, its :class:`SecSpec` ``c4_also``:
    ``None`` where the model has no spec or its spec gives none.

    The conventions' C4 on the committed points passes it to :func:`compiled_mismatches`,
    so that every cell of a code no swept cell reads is compared there too, as each
    product's own comparisons compare it.
    """
    spec = SEC_SPECS.get(name)
    return None if spec is None else spec.c4_also


# ---------------------------------------------------------------------------
# C5 -- what a compiled Projection formula may not hold


PANDAS_ATTRIBUTES = frozenset({
    "loc", "iloc", "at", "iat", "iterrows", "itertuples", "apply", "values", "to_numpy"})
"""The pandas reads C5 looks for in a ``Projection`` formula, beside the modules."""

C_CALLS = frozenset({"int", "float", "bool", "abs", "min", "max", "range"})
"""The builtins a compiled formula may call, beside cells and ``Data`` vectors: Cython
turns each into C on C numbers, where any other builtin, ``round`` and ``sum`` among them,
is a call into the interpreter, which no declaration shows (R12, R16).  But for ``int`` of
a double: Cython makes it a Python int, converted back to a C integer where it is
returned or used, exact below ``2**63`` and raising ``OverflowError`` past it, a call into
Python that :func:`c_faults` sees only when the int is held in a local, and not as the
temporary of an expression.  A model records each such call (UL's and VUL's
``model-sec.md``, *No Python call kept*), and holds its input below ``2**53`` in
``Data``."""


def _spaces(model):
    """``(name, space)`` for every space of ``model``, the spaces within them included."""
    pending = list(model.spaces.items())
    while pending:
        name, space = pending.pop(0)
        yield name, space
        pending += [(f"{name}.{child}", sub) for child, sub in space.spaces.items()]


def _syntax(cells):
    """A cell's formula parsed: ``(tree, top, parents, exempt)``.

    ``top`` is the formula's own ``def`` or ``lambda``; ``parents`` maps every node to the
    node holding it; ``exempt`` holds the nodes that may hold text, the docstring and
    whatever a ``raise`` holds, its message.
    """
    import ast
    import textwrap
    tree = ast.parse(textwrap.dedent(cells.formula.source))
    first = tree.body[0] if tree.body else None
    top = first.value if isinstance(first, ast.Expr) else first
    parents = {child: node for node in ast.walk(tree)
               for child in ast.iter_child_nodes(node)}
    exempt = set()
    if isinstance(top, ast.FunctionDef) and top.body:
        head = top.body[0]
        if (isinstance(head, ast.Expr) and isinstance(head.value, ast.Constant)
                and isinstance(head.value.value, str)):
            exempt.add(head.value)
    for node in ast.walk(tree):
        if isinstance(node, ast.Raise):
            exempt.update(ast.walk(node))
    return tree, top, parents, exempt


def _element_read(call, parents, ndim):
    """Whether ``call``'s array is read as one element: subscripted at once, by ``ndim``
    indices in all, none a slice, and not written to (mx2cy's usage analysis, F3)."""
    import ast
    remaining, node = ndim, call
    while remaining > 0:
        up = parents.get(node)
        if not (isinstance(up, ast.Subscript) and up.value is node):
            return False
        index = up.slice
        items = index.elts if isinstance(index, ast.Tuple) else [index]
        if len(items) > remaining or any(isinstance(i, (ast.Slice, ast.Starred))
                                         for i in items):
            return False
        remaining -= len(items)
        node = up
    return not isinstance(getattr(node, "ctx", None), (ast.Store, ast.Del))


def _negative_index(call, parents, ndim):
    """The first negative literal among the indices ``call``'s array is read at, as
    written, ``"-1"``, or ``None``: Python and compiled Cython both wrap it to the end of
    the array, so a fault that reads one passes C4 (M23)."""
    import ast
    remaining, node = ndim, call
    while remaining > 0:
        up = parents.get(node)
        if not (isinstance(up, ast.Subscript) and up.value is node):
            return None
        items = up.slice.elts if isinstance(up.slice, ast.Tuple) else [up.slice]
        for item in items:
            value = item
            sign = 1
            while isinstance(value, ast.UnaryOp) and isinstance(value.op,
                                                                (ast.USub, ast.UAdd)):
                sign *= -1 if isinstance(value.op, ast.USub) else 1
                value = value.operand
            if (isinstance(value, ast.Constant) and isinstance(value.value, numbers.Real)
                    and not isinstance(value.value, bool) and sign * value.value < 0):
                return ast.unparse(item)
        remaining -= len(items)
        node = up
    return None


def _vector_text(value):
    """What is wrong with a ``Data`` value a compiled cell reads, or ``None``: it must be
    an int64 or float64 array, a memoryview compiled, or a Python int or float (R5)."""
    if isinstance(value, np.ndarray):
        if value.dtype in (np.dtype("int64"), np.dtype("float64")):
            return None
        return f"an array of {value.dtype}"
    if _kind(value) in ("int", "float") and not isinstance(value, np.generic):
        return None
    return f"a {type(value).__module__.split('.')[0]} {type(value).__name__}"


def _admitted_call(node, parents, cell, python_calls):
    """Whether module name ``node`` heads a call ``python_calls`` admits in ``cell``.

    ``math.erf(x)`` is admitted where the cell's admission names ``"math.erf"``, and only
    as the one argument of a ``float(...)``, which Cython turns into a C double at once, so
    that the call keeps no Python object among the cell's locals or temporaries (R16,
    M25).  A module attribute read but not called, ``math.inf``, is no call, and stays a
    fault; so does an admitted call left unwrapped.
    """
    import ast
    attr = parents.get(node)
    call = parents.get(attr)
    wrap = parents.get(call)
    return (isinstance(attr, ast.Attribute) and attr.value is node
            and isinstance(call, ast.Call) and call.func is attr
            and f"{node.id}.{attr.attr}" in python_calls.get(cell, ())
            and isinstance(wrap, ast.Call) and isinstance(wrap.func, ast.Name)
            and wrap.func.id == "float" and wrap.args == [call] and not wrap.keywords)


def static_faults(model, *, reporting, python_calls=None):
    """C5: what a formula of ``model`` holds that a compiled cell cannot run in C.

    Read from the formulas, so it needs no compiler and runs in the default suite.  Every
    ``Projection`` formula outside ``reporting`` (:func:`reporting_cells`) may refer to no
    module, ``pd`` and ``np`` among them, read no pandas attribute
    (:data:`PANDAS_ATTRIBUTES`), refer to no reporting cell, ``model_point`` among them,
    hold no text outside its docstring and its ``raise`` messages, read no Reference that
    holds text, call ``len()`` nowhere, and hold no generator, comprehension, ``lambda`` or
    nested ``def`` (R10-R13).  Outside its ``raise`` statements it calls no function but
    a cell, a ``Data`` vector and the builtins of :data:`C_CALLS`, and no method, and it
    builds no list, dict, set or tuple, but the index of a table read, ``[s, y]``: each is
    a call into Python inside a cell its declaration types as C (R10, R12).  Every
    ``Data`` cell it calls must return an int64 or float64 array or a Python int or float,
    found by evaluating it, and an array must be read at once by element (R5, R13), at no
    negative literal index, ``[-1]``, which C wraps as Python does, so that C4 cannot see
    a read from the wrong end (:func:`_negative_index`, M23); every ``Data`` array another
    ``Data`` cell calls must be read by element too.  No ``Projection`` cell outside
    the allowlist may be uncached, ``is_cached`` False: mx2cy traces a cell's ``_f_``
    formula, which an uncached cell has none of, so it compiles untyped (R14).  And no
    cell outside the allowlist, in any space, may share its name with a function or a
    method that a call with keywords calls anywhere in the model, the reporting cells
    included, because mx2cy keeps every cell of such a name a Python method (R12).  The
    registry's ``reporting`` must name ``Projection`` cells.  ``python_calls``, the
    registry's ``"python_calls"``, ``{cell: (builtin, ...)}``, admits each builtin it names
    in that cell's formula alone, R16's ``round`` of a projected amount, and each module's
    function it names by its dotted name, ``"math.erf"``, where the call is the one
    argument of a ``float(...)`` (:func:`_admitted_call`, M25).  Returns a line
    per fault, ``"Projection.mort_rate_base, line 9: reads .loc"``, the line counted in the
    formula.
    """
    import ast
    import types
    proj, data = model.Projection, model.Data
    python_calls = python_calls or {}
    lines = [f"the registry's reporting names {name}, which is not a Projection cell"
             for name in sorted(set(reporting) - set(proj.cells))]
    values = {}
    for name, cells in data.cells.items():
        try:
            values[name] = cells()
        except Exception as err:            # reported, and the formulas still read
            lines.append(f"Data.{name} raised {_error_text(err)}")
    arrays = {name: value.ndim for name, value in values.items()
              if isinstance(value, np.ndarray)}
    trees = {(space_name, name): _syntax(cells) for space_name, space in _spaces(model)
             for name, cells in space.cells.items()}
    keyworded = {}
    for (space_name, name), (tree, _, _, _) in trees.items():
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and node.keywords:
                func = node.func
                callee = (func.id if isinstance(func, ast.Name)
                          else getattr(func, "attr", ""))
                keyworded.setdefault(callee, f"{space_name}.{name}, line {node.lineno}")
    for space_name, name in trees:
        if name in keyworded and not (space_name == "Projection" and name in reporting):
            lines.append(f"{space_name}.{name} shares its name with what a call with "
                         f"keywords calls, at {keyworded[name]}: mx2cy keeps every cell "
                         f"of that name a Python method (R12)")
    refs = {ref: value for ref, value in proj.refs.items() if not ref.startswith("__")}
    modules = {ref for ref, value in refs.items() if isinstance(value, types.ModuleType)}
    modules |= {"pd", "np"}
    texts = {ref for ref, value in refs.items() if isinstance(value, str)}
    interfaces = {ref for ref, value in refs.items() if value is data} or {"data"}
    banned = (ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp, ast.Yield,
              ast.YieldFrom, ast.Lambda, ast.FunctionDef)
    displays = {ast.List: "list", ast.Dict: "dict", ast.Set: "set", ast.Tuple: "tuple"}
    for name in proj.cells:
        if name in reporting:
            continue
        if not proj.cells[name].is_cached:
            lines.append(f"Projection.{name} is uncached: modelx-cython 0.1.0 traces only "
                         f"a cached cell's formula, so an uncached one compiles taking and "
                         f"returning Python objects (R14)")
        tree, top, parents, exempt = trees[("Projection", name)]
        for node in ast.walk(tree):
            where = f"Projection.{name}, line {getattr(node, 'lineno', '?')}"
            kind = displays.get(type(node))
            if kind and node not in exempt and not (
                    isinstance(parents.get(node), ast.Subscript)
                    and parents[node].slice is node):
                lines.append(f"{where}: builds a {kind}, a Python object")
            if isinstance(node, ast.Name):
                if node.id in modules and not _admitted_call(node, parents, name,
                                                             python_calls):
                    lines.append(f"{where}: refers to the module {node.id}")
                elif node.id in reporting:
                    lines.append(f"{where}: refers to the reporting cell {node.id}")
                elif node.id in texts:
                    lines.append(f"{where}: reads {node.id}, a Reference holding text")
            elif isinstance(node, ast.Attribute) and node.attr in PANDAS_ATTRIBUTES:
                lines.append(f"{where}: reads .{node.attr}")
            elif (isinstance(node, ast.Constant) and isinstance(node.value, str)
                  and node not in exempt):
                lines.append(f"{where}: holds the text {node.value!r}")
            elif isinstance(node, banned) and node is not top:
                lines.append(f"{where}: holds a {type(node).__name__}")
            elif isinstance(node, ast.Call) and node not in exempt:
                func = node.func
                if isinstance(func, ast.Name) and func.id == "len":
                    lines.append(f"{where}: calls len()")
                elif isinstance(func, ast.Name):
                    if (func.id not in proj.cells and func.id not in C_CALLS
                            and func.id not in python_calls.get(name, ())):
                        lines.append(f"{where}: calls {func.id}(), a call into Python: a "
                                     f"compiled formula calls cells, Data vectors and "
                                     f"{', '.join(sorted(C_CALLS))} alone")
                elif not (isinstance(func, ast.Attribute)
                          and isinstance(func.value, ast.Name)
                          and func.value.id in interfaces | modules):
                    lines.append(f"{where}: calls the method "
                                 f".{getattr(func, 'attr', '?')}(), a call into Python")
                elif (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                      and func.value.id in interfaces and func.attr in values):
                    text = _vector_text(values[func.attr])
                    if text:
                        lines.append(f"{where}: reads data.{func.attr}(), {text}, where a "
                                     f"Data vector is an int64 or float64 array or an int")
                    elif (func.attr in arrays
                          and not _element_read(node, parents, arrays[func.attr])):
                        lines.append(f"{where}: uses data.{func.attr}() other than by one "
                                     f"element")
                    elif func.attr in arrays:
                        negative = _negative_index(node, parents, arrays[func.attr])
                        if negative:
                            lines.append(f"{where}: reads data.{func.attr}() at the "
                                         f"negative index {negative}, which wraps to the "
                                         f"array's end in Python and in C alike")
    for name in data.cells:
        tree, _, parents, _ = trees[("Data", name)]
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in arrays
                    and not _element_read(node, parents, arrays[node.func.id])):
                lines.append(f"Data.{name}, line {node.lineno}: uses {node.func.id}() "
                             f"other than by one element, which compiles it as a Python "
                             f"object (R13)")
    return lines


# ---------------------------------------------------------------------------
# A compiled block run, and what it keeps (F5, K2)


RELEASE_RUNNER = '''\
"""Run an SEC model's run_sec.py over a block, compiled, counting its ItemSpaces.

    python probe.py <run_sec.py> <case dir> <package> <result>

After each collection the runner makes once it has frozen what was alive, the Projection
ItemSpaces still alive are counted.  When the runner is done, what it froze is unfrozen
and they are counted again, so that one kept since before the freeze is seen too.  Then,
if none is, a control: an ItemSpace made and deleted, counted before a collection and
after it.
"""
import contextlib
import gc
import io
import pickle
import runpy
import sys

runner, case, package, result_path = sys.argv[1:5]
collect, after = gc.collect, []


def alive():
    """The ItemSpaces of the base Projection's class alive and not frozen, less the base."""
    module = sys.modules.get(package)
    if module is None:
        return 0
    base = module.mx_model.Projection
    return sum(1 for o in gc.get_objects() if type(o) is type(base) and o is not base)


def counted(*args, **kwargs):
    found = collect(*args, **kwargs)
    if gc.get_freeze_count():
        after.append(alive())
    return found


gc.collect = counted
sys.argv = [runner, "--block", "--build", case]
printed, stopped = io.StringIO(), None
try:
    with contextlib.redirect_stdout(printed):
        runpy.run_path(runner, run_name="__main__")
except SystemExit as stop:
    stopped = stop.code
gc.collect = collect
gc.unfreeze()
kept = alive()
held = freed = None
if stopped in (None, 0) and not kept:
    gc.disable()
    model = sys.modules[package].mx_model
    proj = model.Projection[0]
    proj.proj_len()
    del proj
    del model.Projection[0]
    held = alive()
    collect()
    freed = alive()
    gc.enable()
with open(result_path, "wb") as f:
    pickle.dump({"stopped": stopped, "printed": printed.getvalue(), "after": after,
                 "kept": kept, "held": held, "freed": freed}, f)
'''
"""The child that :func:`release_faults` starts around the product's own runner."""


def release_faults(case_dir, package, runner, *, points, timeout=600):
    """Where a compiled block run keeps what it has released (F5, K2), a line each.

    ``runner`` is a product's ``run_sec.py``, run with ``--block --build case_dir`` on
    the compiled ``package`` there, in a child, as a user runs it, ``points`` the number
    of points in the case's table.  A compiled ItemSpace holds every cell's cache in its
    C struct, about 430 KB for Term, and a deleted one is not freed: it refers to
    itself, as its own ``_space`` and in its own ``_mx_roots``, cycles only the cyclic
    collector frees.  So the runner releases each point once read, deleting it and
    collecting, in its frame pass and in its projections, after freezing what was alive
    before the block.  So, counting the ``Projection`` ItemSpaces alive besides the
    base: none may be alive after any collection the runner makes once frozen, and there
    must be at least one such collection for every point; none may be alive when the
    block ends, frozen or not; and then the control must still find the cycle, a deleted
    ItemSpace alive until a collection frees it.  If the control fails, modelx-cython
    frees an ItemSpace on its own, and the collection can go.
    """
    import os
    import pickle
    import subprocess
    import sys
    import tempfile
    case_dir = pathlib.Path(case_dir)
    work = pathlib.Path(tempfile.mkdtemp(prefix="release_", dir=case_dir.parent))
    probe, result = work / "probe.py", work / "found.pickle"
    probe.write_text(RELEASE_RUNNER, encoding="utf-8")
    done = subprocess.run(
        [sys.executable, "-P", str(probe), str(runner), str(case_dir), package,
         str(result)], capture_output=True, text=True, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=timeout)
    if done.returncode:
        return [f"the block run failed with exit code {done.returncode}:\n"
                f"{done.stderr[-4000:]}"]
    found = pickle.loads(result.read_bytes())
    if found["stopped"] not in (None, 0):
        return [f"run_sec.py --block stopped: {found['stopped']}"]
    lines, after = [], found["after"]
    if len(after) < points:
        lines.append(f"the runner collected {len(after)} times once frozen, over "
                     f"{points} points: it does not collect after each release")
    worst = max(after, default=0)
    if worst:
        first = next(i for i, n in enumerate(after) if n) + 1
        lines.append(f"up to {worst} ItemSpaces were alive after a release and its "
                     f"collection, the first time at collection {first}: the runner keeps "
                     f"a point it has read")
    if found["kept"]:
        lines.append(f"{found['kept']} ItemSpaces were still alive when the block ended")
    if found["held"] not in (None, 1):
        lines.append(f"the control: a deleted ItemSpace left {found['held']} alive before "
                     f"a collection, not 1; if modelx-cython no longer holds it in a "
                     f"cycle, the runner's collection can go")
    if found["freed"]:
        lines.append(f"the control: a collection left {found['freed']} deleted ItemSpaces "
                     f"alive")
    return lines


def runner_add(runner):
    """The running sum ``add(total, compensation, frame)`` of a product's ``run_sec.py``.

    The runner runs the model when imported, so the function is read from its source and
    run alone, as every product's runner defines it, at the module's top level.
    """
    import ast
    tree = ast.parse(pathlib.Path(runner).read_text(encoding="utf-8"))
    found = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name == "add"]
    if len(found) != 1:
        raise ValueError(f"{runner} defines add() {len(found)} times, not once")
    space = {}
    exec(compile(ast.Module(found, []), str(runner), "exec"), space)
    return space["add"]


def block_sum_faults(add, frames):
    """Where a runner's running sum of ``frames`` is not pandas' ``groupby`` sum, a line.

    A block run keeps one point's frame at a time, so it sums the frames as it goes, with
    ``add``, compensated, so that its block is the frames concatenated and summed by
    ``t``, bit for bit; the printed block, to two decimals, cannot show a last bit.  So
    ``add`` (:func:`runner_add`) sums ``frames``, each a ``result_cf()`` indexed by ``t``
    from 0, into arrays as long as the longest, as the runner does, and the sum must equal
    ``pd.concat(frames).groupby(level=0).sum()`` by ``np.array_equal``.  The frames must
    be finite: ``groupby`` skips a NaN, which the runner's sum carries.  Returns a line
    per fault.
    """
    if not frames:
        return ["no frames to sum"]
    columns = list(frames[0].columns)
    lines = []
    for i, frame in enumerate(frames):
        if list(frame.index) != list(range(len(frame))):
            lines.append(f"frame {i} is not indexed by t = 0, 1, ...")
        if list(frame.columns) != columns:
            lines.append(f"frame {i} has the columns {list(frame.columns)}, not {columns}")
        elif not np.isfinite(frame.to_numpy(dtype=float)).all():
            lines.append(f"frame {i} is not finite, where groupby skips a NaN")
    if lines:
        return lines
    rows = max(len(frame) for frame in frames)
    total = np.zeros((rows, len(columns)))
    compensation = np.zeros_like(total)
    for frame in frames:
        add(total, compensation, frame[columns].to_numpy())
    want = pd.concat(frames).groupby(level=0).sum()[columns].to_numpy()
    if want.shape != total.shape:
        return [f"the sum is {total.shape}, groupby's {want.shape}"]
    if not np.array_equal(total, want):
        bad = np.argwhere(total != want)
        t, c = bad[0]
        lines.append(f"the running sum departs from groupby's in {len(bad)} values, first "
                     f"{columns[c]} at t = {t}: {float(total[t, c])!r}, where groupby "
                     f"gives {float(want[t, c])!r}")
    return lines


def label_mismatches(build, folder, labels):
    """C4 on label accessors alone: ``(modelx's values, a line per mismatch)``.

    ``folder`` is a :func:`compiled_case` of ``build``, and ``labels`` names label
    accessors of no parameter.  Each is called on every point, in modelx and, in a child,
    compiled (:func:`run_compiled`), and the two must agree: a value of the same kind,
    equal, or NaN on both sides, or the same raise.  A label that is not text, a blank or
    a number ``Data`` accepts, is where an accessor typed ``str`` compiled departs, raising
    ``TypeError`` where modelx returns the value (C3, M22).  The values modelx returned
    are ``{point_id: {label: ("ok", value) or ("raised", text)}}``, for the caller's
    assertions on what the case holds.
    """
    from kr_registry import point_keys, projection
    model = mx.read_model(folder, name=f"{build.name}_labels_{next(_c4_names)}")
    try:
        ids = list(model.Data.model_point_table().index)
        keys = point_keys(model)
        want = {}
        for point_id, key in zip(ids, keys):
            proj = projection(model, key)
            want[point_id] = {}
            for label in labels:
                try:
                    want[point_id][label] = ("ok", proj.cells[label]())
                except Exception as err:            # compared with the compiled raise
                    want[point_id][label] = ("raised", _error_text(err))
    finally:
        model.close()
    job = {"refs": {}, "calls": {i: [(label, ()) for label in labels]
                                 for i in range(len(ids))}}
    got = run_compiled(folder.parent, build.package.name, job)
    if got["exit"]:
        return want, [f"the compiled run failed: {got['stderr']}"]
    lines = [f"{space} is not compiled" for space, done in got["compiled"].items()
             if not done]
    for i, point_id in enumerate(ids):
        for label, have in zip(labels, got["values"][i]):
            mine = want[point_id][label]
            same = mine[0] == have[0] and (
                (mine[0] == "raised" and mine[1] == have[1])
                or (mine[0] == "ok" and _kind(mine[1]) == _kind(have[1])
                    and (mine[1] == have[1]
                         or (_kind(mine[1]) == "float" and mine[1] != mine[1]
                             and have[1] != have[1]))))
            if not same:
                lines.append(f"point {point_id}: {label}() is {have!r} compiled, "
                             f"{mine!r} in modelx")
    return want, lines
