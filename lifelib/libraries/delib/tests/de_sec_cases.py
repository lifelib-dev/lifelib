"""The tests every delib SEC model takes, written once (DELIB-SEC-PLAN.md §5).

uslib, uklib and jplib each give an SEC model a test module of its own, and most of what
those modules hold is one set of tests told again for each product: the splice, the count
algebra, the refusals, the runner, the docstrings, the compiled runs.  delib tells that set
here.  A product's module, ``test_<product>_de_sec.py``, says what its product is, a
:class:`Cases` bound to the name ``CASES``, takes the set by subclassing :class:`SecTests`,
and adds the tests only that product needs::

    from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
        Cases, SecTests, cases, put, reading, s_model, sec_model, spliced)

    CASES = Cases(sec="RLV_DE_SEC", splices=((1, 1), (1, 12)), futures=((1, 3),), ...)


    class TestSec(SecTests):
        \"\"\"The tests every delib SEC model takes, on CASES.\"\"\"

What the harness holds stays in the harness, :mod:`de_sec_support`, uslib's copied: the twin
and frame comparisons, the generator, the build and its guards.  What
:mod:`test_model_conventions_de` and :mod:`test_compiled_conventions_de` ask of every
registered SEC model stays there: T1, the frame and count conventions, C3, C4 on the
committed points, C5 and the block's release.  Three comparisons a product's module makes
itself, C4 on the splice grid, at the contract's extremes and where its caps bind, because
the compiled conventions read each module's own source for the ``also`` it passes
``compiled_mismatches`` (``test_every_c4_comparison_passes_the_model_s_own_also``).

**The splice's oracle is S, swept whole.**  T1 compares what S's reports reach.
:class:`Spliced` evaluates on each S point every cell without parameters, every monthly cell
at every month of the frame, and the cells of :attr:`Cases.coded` at every code, so what T2
and T3 compare is every number S gives, not every number it prints.

**Which cases run when.**  A case named in :attr:`Cases.full` carries the ``sec_full``
marker and is skipped, with the reason shown, unless ``DELIB_SEC_FULL=1``, as CI's
``sec_de`` job sets it on its Linux legs (DELIB-SEC-PLAN.md G6).
"""
import ast
import contextlib
import dataclasses
import inspect
import io
import itertools
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Mapping

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from de_registry import meta, model_path, point_keys, projection
from de_sec_support import (
    GENERATED_COLUMNS, SEC_SPECS, TWIN_EXEMPT_DEFAULT, _error_text, build_sec_table,
    check_generated, codes, compiled_case, exact_here, fingerprint_mismatches,
    frame_mismatches, full_sweep, label_mismatches, reporting_cells, run_compiled, sweep,
    temp_inputs, twin_mismatches)

SEC_FULL = os.environ.get("DELIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="runs with DELIB_SEC_FULL=1 "
                                                     "(DELIB-SEC-PLAN.md G6)"))
"""The marks of a case that runs on the full grid alone."""

NOT_FINITE = (float("nan"), float("inf"), -float("inf"))
"""The three floats no input and no Reference may hold."""

CALL_DEPTH = 60
"""modelx's recursion limit under which the reports must run on a fresh read.  A report
evaluates each column in ascending ``t``, so a recursion through ``t - 1`` finds the month
before cached and stays shallow; one through ``t + 1`` opens a chain as long as the frame,
which compiled runs on the C stack (USLIB-SEC-PLAN.md R2, F7)."""


# ---------------------------------------------------------------------------
# Reading, editing and refusing

_names = itertools.count(1)


@contextlib.contextmanager
def reading(folder, tag="read", refs=None):
    """The model in ``folder``, read under a name of its own, with ``refs`` set, and closed.

    ``refs`` maps a Reference of ``Projection`` to its value, or ``"Data.<name>"`` one of
    ``Data``, and is set before anything is evaluated.
    """
    model = mx.read_model(folder, name=f"{pathlib.Path(folder).name}_{tag}_{next(_names)}")
    try:
        for ref, value in (refs or {}).items():
            space, _, name = ref.rpartition(".")
            setattr(model.Data if space == "Data" else model.Projection, name, value)
        yield model
    finally:
        model.close()


def point(model, point_id):
    """The ItemSpace of the row labelled ``point_id``, through the registry's keys."""
    keys = dict(zip(model.Data.model_point_table().index, point_keys(model)))
    return projection(model, keys[point_id])


def put(point_id, **values):
    """An edit of a model point table that writes ``values``, ``column=value``, into the
    row labelled ``point_id`` alone.

    The columns are made ``object`` first, so a text or a blank goes in beside numbers as
    an extract with a bad cell would hold it.
    """
    def edit(table):
        cells = {}
        for column, value in values.items():
            old = table[column].astype(object)
            cells[column] = old.where(table.index != point_id, value)
        return table.assign(**cells)
    return edit


def raised(call, *args):
    """What ``call(*args)`` raises, ``"Type: message"`` with modelx's wrapper taken off, or
    ``None`` where it returns."""
    try:
        call(*args)
    except Exception as err:
        return _error_text(err)
    return None


def first_refusal(model):
    """What reading the model point table raises, or else the first point in table order
    that cannot be projected, or ``None``."""
    return raised(model.Data.model_point_table) or next(
        filter(None, (raised(projection(model, key).result_cf)
                      for key in point_keys(model))), None)


def cached_args(cells):
    """The argument tuple of every key ``cells`` has cached."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def close(a, b, rtol=1e-9, floor=0.0):
    """Whether two numbers agree to ``rtol`` relative, or to ``floor``."""
    return a == b or abs(a - b) <= floor + rtol * max(abs(a), abs(b))


# ---------------------------------------------------------------------------
# What a product's module says of its product


@dataclasses.dataclass(frozen=True)
class Cases:
    """One SEC model as its tests need it described: a product module's ``CASES``."""

    sec: str
    """The model's name in the registry."""

    splices: tuple
    """T2's months: ``((S point_id, S month d), ...)``, each point restated in force at each
    month.  The twins of S's own points, in force and issued, are cases without being
    named."""

    futures: tuple
    """T3's: ``((S point_id, k), ...)``, each point issued ``k`` months after the valuation
    date."""

    counted: frozenset
    """The cells that scale with ``policy_count``.  Every other cell is per policy."""

    columns: Mapping
    """T5: ``{numeric column of the SEC table: (the rule its refusal states, values the
    rule refuses beside a blank, a text and an infinity)}``."""

    malformed: tuple
    """T5's rules between columns, and the texts ``Data`` decodes: ``((case, edit of the SEC
    table, message), ...)``, the message whole."""

    tables: tuple
    """What the other readers refuse, and the one cell that reads each table: ``((case,
    file, edit, message), ...)``, the message whole."""

    not_issued: tuple
    """What ``proj_len()`` refuses: ``((case, point_id, {column: value}, message), ...)``,
    the message whole after ``point_id <label>:``."""

    held: tuple
    """What a policy in force was written on: ``((Reference, value, cells), ...)``.  Setting
    the Reference moves the cells, ``"name"`` or ``("name", args)``, of a point issued at
    ``t = 0`` and none of a point in force.  Where the tariff lies in a table, the Reference
    is the file's name and the value an edit of it."""

    sizes: Callable
    """``sizes(projection refs, data refs)``: ``spec_sec.py``'s cache sizes, derived."""

    extremes: Callable
    """``extremes()``: ``(rows, edits)``, the committed table's rows edited into the longest
    frames the contract allows, and the edits of the input files they need, for
    ``temp_inputs``."""

    stale: tuple | None
    """``(Reference, value, cell, args)``: a Reference that moves ``cell(*args)`` on every
    committed point, for the compiled model's cache test; ``None`` for a model whose basis
    lies in tables alone."""

    valuation_clock: tuple = ()
    """The monthly cells that read ``t`` itself, months from the valuation date, and give
    every point one value (D7); none for a model that has no such cell."""

    variants: Mapping = dataclasses.field(default_factory=dict)
    """S points the splice adds to a copy of S's table, for the branches its own points
    leave: ``{point_id: (the S point it copies, {column: value})}``."""

    edits: Mapping = dataclasses.field(default_factory=dict)
    """The input files the splice's copies change, S's and SEC's alike, as ``temp_inputs``
    takes them."""

    refs: Mapping = dataclasses.field(default_factory=dict)
    """The References the splice sets in both models before either evaluates anything: the
    valuation-clock ones, such as expense inflation, at values where the two clocks agree,
    and the switches that ship off, on."""

    full: frozenset = frozenset()
    """The members of ``splices`` and ``futures`` that run on the full grid alone."""

    coded: Mapping = dataclasses.field(default_factory=dict)
    """``{S cell of t and a text: the texts it takes}``, swept on S beyond the monthly
    cells."""

    splice_exempt: frozenset = frozenset()
    """The S cells T2 and T3 leave beyond the spec's, each with its reason beside it."""

    first_month_exempt: frozenset = frozenset()
    """The cells the every-month test leaves beyond ``splice_exempt``."""

    sec_inputs: Callable | None = None
    """``sec_inputs(table)``: ``(table, edits)`` where a row of the generated table needs
    inputs of its own, a path on the valuation clock moved by the row's ``source_mth``."""

    policy_years: str = ""
    """The parameter S's cells of a year take, ``"k"``, where a policy in force computes no
    policy year before the one under way: what S computed there is history, which the
    opening columns hold, and is not compared.  S counts its years from the first of its
    frame and SEC from issue, so a year is moved by the policy years completed before S's
    month 0, which is none where S counts from issue.  Blank, the default, compares every
    year S computed, under S's number."""

    year_exempt: frozenset = frozenset()
    """The S cells of a year the splice leaves in the year under way of a row restated
    part-way through it, each with its reason beside it: they read the year's opening, or an
    event of its first month, which the opening state lies past."""

    annual: frozenset = frozenset({"result_cf_annual"})
    """The reports by year, whose rows S totals or labels otherwise than SEC on a row
    restated in force, or numbers from the first year of its own frame."""

    twin_departs: Mapping = dataclasses.field(default_factory=dict)
    """Where the twin of a point S has in force parts from S by design: ``{S point_id:
    {cell: the S months it parts in, or ``None`` for a report by year}}``, each with its
    reason beside it.  T2 leaves the cell there, and its column of ``result_cf``, and a test
    of the product's own says what the difference is."""

    count_columns: tuple = ("policy_count",)
    """The columns that count policies, which T4 scales together: ``policy_count``, and any
    count of its own that a share of it cannot give, such as annuities running on in a
    guarantee period after their lives."""

    sampled: tuple = ()
    """The labels :meth:`sample` gives where a product's kinds of point are more than its
    default's: one of each state a policy in force can be in, and of each kind of flow."""

    moves: Mapping = dataclasses.field(default_factory=dict)
    """``{opening column: (point_id, value)}`` for a column of which a quarter less is not a
    state: a value that is one on that point, and moves its cash flows."""

    diagnostics: Mapping = dataclasses.field(default_factory=dict)
    """``{opening column: read}`` for a column that opens a running total no cash flow
    reads: ``read(point)`` is what it moves instead, and it must move no cash flow."""

    read_on: Mapping = dataclasses.field(default_factory=dict)
    """``{column: (label, label)}`` for a numeric column asked of some points alone: two
    committed ones that are, on which T5 puts what the column refuses.  Any other column is
    asked of every point, and T5 takes the table's second row and its fourth."""

    unread: tuple = ()
    """What a point in some state is not asked for: ``((case, point_id, {column: value} its
    row is given, {column: value} that then moves nothing), ...)``, such as the premium once
    the paying term is over, or a blank second life on a single one."""

    checked: Mapping = dataclasses.field(default_factory=dict)
    """``{check: point_id}`` for a check that says nothing on :meth:`new_business`: a
    committed point on which it reads its residual."""

    past: str = "the end of cover"
    """What a policy may not be at or past at the valuation date, as ``proj_len()`` says
    it."""

    stride: int = 11
    """The every-month test's step by default: prime to 12, so that every month of a policy
    year is met."""

    full_stride: int = 1
    """The same step on the full grid: every month, or, where a product's S sweep makes that
    too long, another number prime to 12."""

    frame_atol: float = 0.0
    """The absolute floor the splice compares the ``result_cf`` columns at: 0 but where a
    column is itself the rounding of a difference."""

    chain_overhead: int = 24
    """How many cells deeper than one a month a cold ``net_cf`` may run."""

    text_columns: tuple = ()
    """Label columns beyond the registry's ``"reporting"`` ones that ``Data`` requires."""

    # -- what follows from the registry and the spec

    @property
    def twin(self):
        """The S model's name."""
        return meta(self.sec)["twin"]

    @property
    def spec(self):
        """The model's ``SecSpec``."""
        return SEC_SPECS[self.sec]

    @property
    def folder(self):
        """The product's directory."""
        return model_path(self.sec).parent

    @property
    def file(self):
        """The SEC model point table's name."""
        return self.spec.model_point_file

    @property
    def exempt(self):
        """The S cells every comparison leaves: T1's, and the splice's own."""
        return TWIN_EXEMPT_DEFAULT | self.spec.exempt | self.splice_exempt

    @property
    def floors(self):
        """The cells T1 compares at an absolute floor, which T2 and T3 share."""
        from test_model_conventions_de import TWIN_FLOORS
        return TWIN_FLOORS.get(self.sec, {})

    def committed(self):
        """The committed SEC table as the file holds it, indexed by ``point_id``."""
        return pd.read_csv(self.folder / self.file, index_col="point_id")

    def of_kind(self, kind):
        """The committed table's rows of one ``row_kind``."""
        table = self.committed()
        return table[table["row_kind"] == kind]

    def sample(self):
        """One committed row of each kind of start, by label: the first point issued at
        ``t = 0``, the first two in force and the first issued later; or :attr:`sampled`."""
        if self.sampled:
            return list(self.sampled)
        table = self.committed()
        mths = table["duration_mth"]
        return [*table.index[mths == 0][:1], *table.index[mths > 0][:2],
                *table.index[mths < 0][:1]]

    def in_force(self):
        """The first point in force of the committed table that the generator derived."""
        table = self.committed()
        held = (table["duration_mth"] > 0) & (table["row_kind"] == "derived")
        return table.index[held][0]

    def new_business(self):
        """The first point of the committed table issued at the valuation date."""
        table = self.committed()
        return table.index[table["duration_mth"] == 0][0]

    def companions(self, table, source=None):
        """The edits that cut each companion of the committed table to the rows of
        ``table``, for ``temp_inputs``.

        Row ``i`` of ``table`` takes the companion's rows of the committed point
        ``source[i]``, its own label by default, under its own label.
        """
        labels = list(table.index)
        source = labels if source is None else list(source)
        def cut(frame):
            parts = [frame[frame["point_id"] == was].assign(point_id=label)
                     for was, label in zip(source, labels)]
            return pd.concat(parts, ignore_index=True)
        return {name: cut for name in self.spec.companions}

    def inputs(self, folder, table=None, edits=None, source=None):
        """A copy of the product's directory whose SEC table is ``table``, and whose
        companions, but for one ``edits`` gives, are cut to it (:meth:`companions`); its
        model."""
        if table is not None:
            edits = {**self.companions(table, source), **(edits or {})}
        return temp_inputs(folder, model_path(self.sec), model_points=table,
                           model_point_file=self.file, edits=edits)

    def compiled_inputs(self, build, folder, table, edits=None, source=None):
        """The same beside the compiled model of ``build`` (``compiled_case``)."""
        return compiled_case(build, folder, model_points=table, edits={
            **self.companions(table, source), **(edits or {})})

    def floor(self, cell):
        """The absolute floor the splice compares ``cell`` at: T1's, 1e-9 for a residual,
        which is the rounding of a sum about zero and rounds anew on a restated row, and
        otherwise none."""
        return self.floors.get(cell, 1e-9 if cell.endswith("_resid") else 0.0)

    def arg_map(self, s_proj, sec_proj, offset):
        """S's arguments as this SEC point takes them: the spec's ``twin_arg_map``, and then
        the year of :attr:`policy_years`, or ``None`` for a key that is history here."""
        spelled, param = self.spec.twin_arg_map, self.policy_years
        if not param:
            return spelled
        held = sec_proj.duration_mth_init()
        moved, now, begun = (held - offset) // 12, held // 12, held % 12 != 0
        def mapped(name, args):
            args = args if spelled is None else spelled(name, args)
            params = s_proj.cells[name].parameters
            if (args is None or param not in params
                    or "t" in sec_proj.cells[name].parameters):
                return args
            at = params.index(param)
            year = args[at] + moved
            if held > 0 and (year < now or (year == now and begun
                                            and name in self.year_exempt)):
                return None
            return (*args[:at], year, *args[at + 1:])
        return mapped

    def twin_faults(self, s_proj, sec_proj, offset, more=frozenset(), departs=None):
        """Where ``sec_proj`` departs from ``s_proj`` moved ``offset`` months, cell by cell:
        to 1e-9 relative, and to :meth:`floor`; but for a point's :attr:`twin_departs`."""
        exempt, at, arg_map = self.exempt | more, {}, self.arg_map(s_proj, sec_proj, offset)
        for cell in set(s_proj.cells) - exempt:
            at.setdefault(self.floor(cell), set()).add(cell)
        def shared(name, args):
            if len(args) == 1 and args[0] in (departs.get(name) or ()):
                return None
            return args if arg_map is None else arg_map(name, args)
        found = []
        for floor, cells in sorted(at.items()):
            found += twin_mismatches(
                s_proj, sec_proj, t_offset=offset, exempt=set(s_proj.cells) - cells,
                arg_map=shared if departs else arg_map, codes=codes(sec_proj), atol=floor)
        return found

    def splice_params(self):
        """T2's cases: the twins of S's points and of the variants, then ``splices``."""
        table = self.of_kind("twin")
        s_ids = _s_ids(self)
        twins = [("twin", s_ids[policy], int(month)) for policy, month in zip(
            table["source_policy_id"], table["source_mth"])]
        twins += [("twin", p, None) for p in self.variants]
        return ([pytest.param(*case, id=f"point{case[1]}-twin") for case in twins]
                + [pytest.param("derived", p, d, id=f"point{p}-d{d}",
                                marks=FULL_ONLY if (p, d) in self.full else ())
                   for p, d in self.splices])

    def future_params(self):
        """T3's cases."""
        return [pytest.param(p, k, id=f"point{p}-k{k}",
                             marks=FULL_ONLY if (p, -k) in self.full else ())
                for p, k in self.futures]


def _s_table(cases):
    """S's committed table with the variants appended, under their own labels."""
    table = pd.read_csv(cases.folder / "model_point_table.csv", index_col="point_id")
    rows = [table]
    for point_id, (base, changes) in cases.variants.items():
        rows.append(table.loc[[base]].assign(**changes).set_axis(
            pd.Index([point_id], name="point_id")))
    return pd.concat(rows)


def _s_ids(cases):
    """``{policy_id: point_id}`` of S's table, the variants among them."""
    table = _s_table(cases)
    return dict(zip(table["policy_id"], table.index))


class Spliced:
    """S and SEC on the splice's inputs, with ``cases.refs`` set in both.

    S is read from a copy of the product's directory whose table has the variants appended
    and whose files carry ``cases.edits``.  SEC runs on the same files, and on a model point
    table the generator builds out of this S model, its derived rows ``cases.splices`` and
    its future ones ``cases.futures``, so that each row opens on the state of the very run
    it is compared with.  :meth:`s_point` sweeps an S point whole the first time it is
    asked for.
    """

    def __init__(self, cases, root):
        self.cases, self.root, self._swept = cases, pathlib.Path(root), {}
        self._open = contextlib.ExitStack()
        s_folder = temp_inputs(self.root / "s", model_path(cases.twin),
                               model_points=_s_table(cases), edits=cases.edits)
        self.s = self._open.enter_context(reading(s_folder, "spliced", cases.refs))
        self.ids = _s_ids(cases)
        self.table, self.edits = self.sec_table(cases.splices, cases.futures)
        folder = cases.inputs(self.root / "sec", self.table, self.edits)
        self.sec = self._open.enter_context(reading(folder, "spliced", cases.refs))

    def close(self):
        """Close both models."""
        self._open.close()

    def sec_table(self, derived, future=()):
        """The SEC table with these derived and future rows, and the edits it needs."""
        spec = dataclasses.replace(self.cases.spec, derived=tuple(derived),
                                   future=tuple(future))
        table, companions = build_sec_table(spec, self.s)
        table = table.set_index("point_id")
        edits = {**self.cases.edits, **companions}
        if self.cases.sec_inputs is not None:
            table, more = self.cases.sec_inputs(table)
            edits.update(more)
        return table, edits

    def s_point(self, point_id):
        """The S point, every cell of it evaluated: :func:`full_sweep`, and the cells of a
        text at every text they take."""
        if point_id not in self._swept:
            proj = projection(self.s, point_id)
            full_sweep(proj)
            for t in range(proj.proj_len()):
                for cell, texts in self.cases.coded.items():
                    for text in texts:
                        raised(proj.cells[cell], t, text)
            self._swept[point_id] = proj
        return self._swept[point_id]

    def label(self, kind, s_point, month):
        """The label of the one ``kind`` row generated from ``s_point`` at ``month``; a
        twin's where ``month`` is ``None``, whatever month S opens it at."""
        policy = next(p for p, i in self.ids.items() if i == s_point)
        table = self.table
        hit = table.index[(table["row_kind"] == kind)
                          & (table["source_policy_id"] == policy)
                          & ((table["source_mth"] == month) | (month is None))].tolist()
        assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
        return hit[0]

    def row(self, kind, s_point, month):
        """The SEC ItemSpace of that row, and the S month its ``t = 0`` is."""
        label = self.label(kind, s_point, month)
        return point(self.sec, label), int(self.table.at[label, "source_mth"])

    def compiled(self, build, dest):
        """A compiled case of ``build`` on the splice's SEC inputs; its model folder."""
        return compiled_case(build, dest, model_points=self.table, edits=self.edits)


# ---------------------------------------------------------------------------
# Fixtures, which a product's module imports by name


@pytest.fixture(scope="module")
def cases(request):
    """The module's ``CASES``."""
    return request.module.CASES


@pytest.fixture(scope="module")
def sec_model(cases):
    """The SEC model read in place, as committed."""
    with reading(model_path(cases.sec), "sec") as model:
        yield model


@pytest.fixture(scope="module")
def s_model(cases):
    """The S model read in place, as committed."""
    with reading(model_path(cases.twin), "s") as model:
        yield model


@pytest.fixture(scope="module")
def spliced(cases, tmp_path_factory):
    """S and SEC on the splice's inputs (:class:`Spliced`)."""
    pair = Spliced(cases, tmp_path_factory.mktemp("spliced"))
    yield pair
    pair.close()


# ---------------------------------------------------------------------------
# Reading formulas and docstrings


def _names_in(cells):
    """The names the formula of ``cells`` loads."""
    return {node.id for node in ast.walk(ast.parse(cells.formula.source))
            if isinstance(node, ast.Name)}


def recursive_cells(space):
    """The cells of ``space`` that can reach themselves, through any chain of calls."""
    calls = {name: _names_in(cells) & set(space.cells)
             for name, cells in space.cells.items()}
    found = set()
    for name in calls:
        seen, todo = set(), list(calls[name])
        while todo:
            other = todo.pop()
            if other == name:
                found.add(name)
                break
            if other not in seen:
                seen.add(other)
                todo += calls[other]
    return found


def text_faults(cells):
    """Each place the formula of ``cells`` builds text or raises other than a constant.

    A compiled cell's C frame holds the code that formats each of its messages, run or not,
    and a chain holds a frame at each level, so no cell a chain recurses through may format
    a refusal (UKLIB-SEC-PLAN.md K12): ``raise ValueError("invalid timing")`` alone.
    """
    func = ast.parse(cells.formula.source).body[0]
    doc = ast.get_docstring(func, clean=False)
    constant, found = set(), []
    for node in ast.walk(func):
        if isinstance(node, ast.Raise):
            args = getattr(node.exc, "args", [])
            if len(args) == 1 and isinstance(args[0], ast.Constant):
                constant.add(args[0])
            else:
                found.append(f"line {node.lineno} raises other than one constant")
    for node in ast.walk(func):
        if isinstance(node, ast.JoinedStr):
            found.append(f"line {node.lineno} formats text")
        elif (isinstance(node, ast.Constant) and isinstance(node.value, str)
              and node not in constant and node.value != doc):
            found.append(f"line {node.lineno} holds the text {node.value!r}")
    return found


def docstrings(model):
    """``(where, docstring)`` for the model, each Space and each cell, blanks as ``""``."""
    yield "model", model.doc or ""
    for space in model.spaces.values():
        yield space.name, space.doc or ""
        for cells in space.cells.values():
            yield f"{space.name}.{cells.name}", cells.doc or ""


def docstring_table(doc, first, last=None):
    """The rows of the simple table in ``doc`` whose header begins ``first``.

    Each row a list of its columns' texts, a line whose first column is blank joined to the
    row above it.  ``last`` names a column to stop at; the last column runs to the line's
    end.
    """
    lines = doc.splitlines()
    head = next(i for i, line in enumerate(lines) if line.strip().startswith(first))
    starts = [m.start() for m in re.finditer("=+", lines[head + 1])]
    rows = []
    for line in lines[head + 2:]:
        if line.strip().startswith("==="):
            break
        texts = [line[a:b].strip() for a, b in zip(starts, [*starts[1:], None])]
        if texts[0]:
            rows.append(texts)
        elif rows:
            rows[-1] = [" ".join(t for t in pair if t) for pair in zip(rows[-1], texts)]
    return rows[:last]


def mapped_names(doc):
    """The cells the symbol map of a ``Projection`` docstring names, its second column."""
    names = set()
    for _, cells, *_ in docstring_table(doc, "Notes symbol"):
        names.update(re.findall(r"[a-z_][a-z0-9_]*", re.sub(r"\([^)]*\)", "", cells)))
    return names


_RULE = re.compile(r"^\s*=+(?:\s+=+)+\s*$")


def table_overruns(doc):
    """The rows of the simple tables in ``doc`` that put text between two columns, which
    docutils rejects, dropping the whole table from the page."""
    lines, found, i = doc.splitlines(), [], 0
    while i < len(lines):
        if not _RULE.match(lines[i]):
            i += 1
            continue
        spans = [m.span() for m in re.finditer("=+", lines[i])]
        gaps = {j for (_, end), (start, _) in zip(spans, spans[1:])
                for j in range(end, start)}
        i += 1
        while i < len(lines) and lines[i].strip():
            taken = {j for j, ch in enumerate(lines[i]) if ch != " "}
            if not _RULE.match(lines[i]) and taken & gaps:
                found.append(lines[i].strip())
            i += 1
    return found


def cold_depth(proj, cell, args):
    """How many cells deep ``cell(*args)`` runs on ``proj``, by modelx's stack trace."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    level = deepest = 0
    for event, *_ in trace:
        level += 1 if event == "ENTER" else -1
        deepest = max(deepest, level)
    return deepest


def run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, in an interpreter of its own; its output, checked
    ASCII, or the finished process where ``check`` is off."""
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
                          timeout=600)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    return done.stdout.decode("ascii").replace("\r\n", "\n")


# run_sec.py run as though it sat in a products/ folder whose parent carries no build tool:
# the source compiled under that name, so that its own __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/x/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""

# A compiled model's Reference set after it has computed, in a child of its own: what an
# ItemSpace made before the change gives before and after it, and one made after it gives.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
ref, value, cell, args = json.loads(sys.argv[3])
p = model.Projection
early = p[1]
values = [getattr(early, cell)(*args)]
setattr(p, ref, value)
values += [getattr(early, cell)(*args), getattr(p[0], cell)(*args)]
print(json.dumps(values))
"""

# A compiled model whose float References are set to NaN one at a time: what the first
# report of a point made then raises for each; and what a month past the caches raises.
REFUSAL_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
shipped, size = json.loads(sys.argv[3])
p, found = model.Projection, {}
def raised(call, *args):
    try:
        call(*args)
    except Exception as err:
        return f"{type(err).__name__}: {err}"
for i, (ref, value) in enumerate(shipped.items()):
    setattr(p, ref, float("nan"))
    found[ref] = raised(p[i].result_cf)
    setattr(p, ref, value)
found["past the caches"] = raised(p[len(shipped)].net_cf, size)
print(json.dumps(found))
"""


def compiled_child(source, folder, package, *job):
    """What ``source``, a child script that prints JSON last, finds on the compiled case in
    ``folder``, given ``job``."""
    script = pathlib.Path(folder).parent / "child.py"
    script.write_text(source, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(script), str(script.parent), package,
                           json.dumps(job)], capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout.splitlines()[-1])


# The domain a Reference's refusal states: "from 0 to 1", or "0 or more".
_DOMAIN = re.compile(r"must be a (?:finite )?number(?:, (-?[\d.]+) or more"
                     r"| from (-?[\d.]+) to (-?[\d.]+))?, not ")


# ---------------------------------------------------------------------------
# The tests


class SecTests:
    """The tests every delib SEC model takes, on its module's ``CASES``.

    Named T1 to T6 and C1 to C6 as USLIB-SEC-PLAN.md §5 names them.
    """

    def pytest_generate_tests(self, metafunc):
        """Parametrize the splice, the future business and the refusals from ``CASES``."""
        cases = metafunc.module.CASES
        if "month" in metafunc.fixturenames:
            metafunc.parametrize("kind, s_point, month", cases.splice_params())
        elif "k" in metafunc.fixturenames:
            metafunc.parametrize("s_point, k", cases.future_params())
        for name, refusals in (("malformed", cases.malformed), ("table", cases.tables),
                               ("not_issued", cases.not_issued)):
            if name in metafunc.fixturenames:
                metafunc.parametrize(name, refusals, ids=[case[0] for case in refusals])

    # -- T2, T3: the splice and the future new business

    def test_an_in_force_point_continues_its_s_projection(self, cases, spliced, kind,
                                                          s_point, month):
        """T2: opened on S's state at month ``d``, the point is S from ``d`` on, whole.

        The test that says the opening state holds what the rest of S's projection reads,
        and that no policy month is passed as ``t``: on a point issued at ``t = 0`` the
        clocks coincide and hide both.  Every ``result_cf`` column is compared row by row,
        both frames ending together, and then every cell S has, at every argument it holds
        from month ``d`` on.  The twin of a point S issues is compared whole, its frame and
        its annual report with it.

        It cannot say that the state is complete.  S's past ran on today's basis, so what
        this model rebuilds from today's inputs, where it should read a column, agrees here
        too: :attr:`Cases.held` is what looks for that.
        """
        s_proj = spliced.s_point(s_point)
        sec_proj, d = spliced.row(kind, s_point, month)
        departs = cases.twin_departs.get(s_point, {}) if kind == "twin" else {}
        s_frame, frame = s_proj.result_cf(), sec_proj.result_cf()
        for name in departs.keys() & set(frame.columns):
            theirs = s_frame[name].reindex(frame.index + d).set_axis(frame.index)
            apart = (frame.index + d).isin(list(departs[name]))
            frame = frame.assign(**{name: frame[name].mask(apart, theirs)})
        assert frame_mismatches(s_frame, frame, t_offset=d, atol=cases.frame_atol) == []
        more = {"proj_len"} if d else set()         # S's own frame may run from issue
        if departs:
            more |= {"result_cf", *(name for name in departs if departs[name] is None)}
        if kind == "derived":
            more |= {"policy_id"}
        if kind == "derived" or sec_proj.duration_mth_init() != d:
            more |= cases.annual                    # part of a year, or S's own numbers
        assert cases.twin_faults(s_proj, sec_proj, d, more, departs) == []

    def test_future_new_business_is_the_s_projection_k_months_on(self, cases, spliced,
                                                                 s_point, k):
        """T3: issued ``k`` months after the valuation date, the point is S ``k`` months on.

        Its policy years are whole, so its annual report is S's.  Before issue every cash
        flow and every count is an exact zero, in rows each monthly report does hold, and
        the policies arrive in month ``k`` as new business.
        """
        s_proj = spliced.s_point(s_point)
        sec_proj, d = spliced.row("future", s_point, -k)
        assert d == -k
        df = sec_proj.result_cf()
        assert frame_mismatches(s_proj.result_cf(), df, t_offset=-k,
                                atol=cases.frame_atol) == []
        assert cases.twin_faults(s_proj, sec_proj, -k, {"policy_id", "proj_len"}) == []
        assert (df.iloc[:k] == 0.0).all().all()
        for name in sec_proj.cells:
            report = sec_proj.cells[name]() if name.startswith("result_") else None
            if report is None or report.index.name != "t":
                continue
            assert list(report.index[:k]) == list(range(k)), name
            counts = [c for c in report.columns if c.startswith("pols_")]
            assert (report[counts].iloc[:k] == 0.0).all().all(), name
        assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() > 0.0

    def test_every_month_s_reaches_opens_on_s_s_month(self, cases, spliced, tmp_path):
        """Restated in force at any month of S's, a point opens on that month of S's.

        The splice compares a few months to the end of the frame.  This compares every
        :attr:`Cases.stride`-th month of every S point, and on the full grid every
        :attr:`Cases.full_stride`-th, at its first row: the state S reaches is one ``Data``
        and ``proj_len()`` take, and every monthly cell of S's at month ``d`` is SEC's at
        ``t = 0``.
        """
        step = cases.full_stride if SEC_FULL else cases.stride
        derived = []
        for s_point in spliced.ids.values():
            s_proj = projection(spliced.s, s_point)
            frame = s_proj.result_cf().index
            months = sorted({*range(frame[0] + step, frame[-1] + 1, step), frame[-1]}
                            - {frame[0]})
            derived += [(s_point, int(d)) for d in months]
        table, edits = spliced.sec_table(derived)
        folder = cases.inputs(tmp_path, table, edits)
        skip = cases.exempt | cases.first_month_exempt | {"result_cf"}
        found, compared = [], 0
        with reading(folder, "every_month", cases.refs) as model:
            rows = model.Data.model_point_table()
            for key, label in zip(point_keys(model), rows.index):
                if rows.at[label, "row_kind"] != "derived":
                    continue
                d = int(rows.at[label, "source_mth"])
                s_proj = spliced.s_point(spliced.ids[rows.at[label, "source_policy_id"]])
                proj = projection(model, key)
                proj.proj_len()
                names = codes(proj)
                for name, cells in s_proj.cells.items():
                    if (tuple(cells.parameters) != ("t",) or name in skip
                            or d not in cells):
                        continue
                    want, got = cells(d), proj.cells[name](0)
                    want = names.get(want, want) if isinstance(want, str) else want
                    compared += 1
                    if not (want == got if isinstance(want, (bool, str))
                            else close(want, got, floor=cases.floor(name))):
                        found.append(f"{label}: {name}(0) {got!r}, S's {name}({d}) "
                                     f"{want!r}")
                del proj, model.Projection[key]
        assert compared > len(derived)
        assert not found, f"{len(found)} differ, first:\n  " + "\n  ".join(found[:10])

    # -- the rules of the two clocks and of the chains

    def test_the_two_clocks_are_what_they_say(self, sec_model):
        """On every committed point ``t`` counts from the valuation date and
        ``duration_mth(t)`` from issue, in closed form, and the frame is the cover left."""
        for key in point_keys(sec_model):
            p = projection(sec_model, key)
            n, d, end = p.proj_len(), p.duration_mth_init(), p.end_mth()
            assert n == end - d >= 1
            assert p.t_entry() == max(0, -d)
            assert [p.duration_mth(t) for t in (0, 1, n)] == [d, d + 1, end]
            assert p.is_active(p.t_entry()) and p.is_active(n - 1) and not p.is_active(n)
            assert not any(p.is_active(t) for t in range(p.t_entry()))
        with reading(model_path(sec_model.path.name), "closed_form") as fresh:
            p = projection(fresh, point_keys(fresh)[0])
            p.duration_mth(500)
            assert list(p.cells["duration_mth"].keys()) == [500]

    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(self, cases,
                                                                            sec_model):
        """R1, R2: no argument is negative, and no month reads a month beyond the next.

        modelx evaluates ``f(-1)`` without complaint, where a compiled cache raises; and a
        cell that reads ahead opens a chain the C stack must hold.
        """
        negative, ahead = set(), set()
        for label in cases.sample():
            p = point(sec_model, label)
            sweep(p)
            for name, cells in p.cells.items():
                params = tuple(cells.parameters)
                at = params.index("t") if "t" in params else None
                for args in cached_args(cells):
                    if any(isinstance(a, (int, np.integer)) and a < 0 for a in args):
                        negative.add(f"{name}{args}")
                    if at is None:
                        continue
                    for node in cells.preds(*args):
                        theirs = getattr(node.obj, "parameters", None) or ()
                        if "t" in theirs and node.args[theirs.index("t")] > args[at] + 1:
                            ahead.add(f"{name}{args} -> {node.obj.name}{node.args}")
        assert not negative, f"called before the valuation date: {sorted(negative)[:10]}"
        assert not ahead, f"read beyond t + 1: {sorted(ahead)[:10]}"

    def test_the_reports_run_forward_on_a_fresh_read(self, cases):
        """R2: under a recursion limit of :data:`CALL_DEPTH`, every report of every
        committed point runs, each column in ascending ``t``."""
        deep, limit = [], mx.get_recursion()
        with reading(model_path(cases.sec), "forward") as model:
            keys = point_keys(model)
            labels = model.Data.model_point_table().index
            mx.set_recursion(CALL_DEPTH)
            try:
                for key, label in zip(keys, labels):
                    text = raised(sweep, projection(model, key))
                    if text is not None:
                        deep.append(f"point {label}: {text}")
                    del model.Projection[key]
            finally:
                mx.set_recursion(limit)
        assert not deep, f"under a recursion limit of {CALL_DEPTH}: {deep}"

    @pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
    def test_the_deepest_cold_call_runs_one_cell_a_month(self, cases, tmp_path):
        """D5, F7: cold, ``net_cf`` in the last month of the contract's longest frames runs
        one cell a month back to ``t_entry()``, and :attr:`Cases.chain_overhead` more.

        No number shows the depth, and a compiled model runs the chain on the C stack.
        """
        rows, edits = cases.extremes()
        folder = cases.inputs(tmp_path, rows, edits)
        found = []
        for i in range(len(rows)):
            with reading(folder, "cold") as fresh:
                p = projection(fresh, i)
                last = p.proj_len() - 1
                depth = cold_depth(p, "net_cf", (last,))
                allowed = last - p.t_entry() + cases.chain_overhead
                if depth > allowed:
                    found.append(f"point {p.point_id()}: net_cf({last}) runs {depth} cells "
                                 f"deep, beyond {allowed}")
        assert not found, found

    def test_no_cell_a_chain_recurses_through_formats_a_refusal(self, sec_model):
        """No cell that can reach itself builds text (:func:`text_faults`)."""
        proj = sec_model.Projection
        chained = recursive_cells(proj)
        assert "pols_if_at" in chained
        found = {name: text_faults(proj.cells[name]) for name in sorted(chained)}
        found = {name: faults for name, faults in found.items() if faults}
        assert not found, found

    def test_outside_cover_nothing_is_counted_and_every_type_holds(self, cases, sec_model):
        """Before issue and in the month after cover, every counted cell is an exact 0.0,
        and every monthly cell returns the type it returns in cover.

        A compiled cell has one type, and the roll-forward reads the month after the frame.
        """
        found = []
        for label in cases.sample():
            p = point(sec_model, label)
            outside = [*range(p.t_entry()), p.proj_len()]
            for name, cells in p.cells.items():
                if (tuple(cells.parameters) != ("t",)
                        or name in reporting_cells(cases.sec, sec_model.Projection)):
                    continue
                kinds = {type(cells(t)) for t in (p.t_entry(), p.proj_len() - 1)}
                assert len(kinds) == 1, (label, name, kinds)
                for t in outside:
                    value = cells(t)
                    if type(value) not in kinds:
                        found.append(f"point {label}: {name}({t}) is a "
                                     f"{type(value).__name__}, not {kinds}")
                    elif name in cases.counted and value != 0.0:
                        found.append(f"point {label}: {name}({t}) is {value}, not 0")
        assert not found, found[:10]

    def test_nothing_is_on_the_books_before_the_valuation_date(self, cases):
        """Month -1 is no part of the projection, nor is the month a policy in force was
        issued in: every counted cell of a month is an exact 0.0 there or has no value.

        A policy in force has a past, and it is its opening state: a count run back to
        issue on today's decrements would be a number of the model's own making.
        """
        found, limit = [], mx.get_recursion()
        with reading(model_path(cases.sec), "before") as model:
            mx.set_recursion(1000)
            try:
                for label in cases.sample():
                    p = point(model, label)
                    for t in {-1, min(-1, -p.duration_mth_init())}:
                        assert not p.is_active(t), (label, t)
                        for name in sorted(cases.counted):
                            cells = p.cells[name]
                            if (tuple(cells.parameters) == ("t",)
                                    and raised(cells, t) is None and cells(t) != 0.0):
                                found.append(f"point {label}: {name}({t}) is {cells(t)}")
            finally:
                mx.set_recursion(limit)
        assert not found, found

    def test_every_value_is_a_python_number(self, cases, sec_model):
        """R11: a projection cell returns a Python int, float or bool, not a numpy scalar,
        as the compiled cell does."""
        found = set()
        reporting = reporting_cells(cases.sec, sec_model.Projection)
        for label in cases.sample():
            p = point(sec_model, label)
            sweep(p)
            for name, cells in p.cells.items():
                if name in reporting:
                    continue
                for args in ([()] if not cells.parameters else cached_args(cells)):
                    kind = type(cells(*args))
                    if kind not in (int, float, bool):
                        found.add(f"{name} returns {kind.__name__}")
        assert not found, sorted(found)

    # -- T4: the count algebra

    def test_scaling_the_count_scales_every_flow_and_nothing_per_policy(self, cases,
                                                                        tmp_path):
        """T4: 2.5 times the count is 2.5 times every cell of :attr:`Cases.counted`, and
        moves no other cell by a bit.

        Not a whole number, so that a flow which read whole policies would not follow it.
        Every counted cell is nonzero on some point, or the test would say nothing of it.
        """
        factor = 2.5
        rows = cases.committed().loc[cases.sample()]
        base = cases.inputs(tmp_path / "base", rows)
        many = cases.inputs(tmp_path / "many", rows.assign(
            **{column: factor * rows[column] for column in cases.count_columns}))
        moved, found = set(), []
        with (reading(base, "one", cases.refs) as one_model,
              reading(many, "many", cases.refs) as many_model):
            frames = reporting_cells(cases.sec, one_model.Projection)
            for key in point_keys(one_model):
                one, more = projection(one_model, key), projection(many_model, key)
                sweep(one)
                for name, cells in one.cells.items():
                    if name in frames or name.endswith("_resid"):
                        continue
                    scale = factor if name in cases.counted else 1.0
                    for args in cached_args(cells):
                        want, got = scale * cells(*args), more.cells[name](*args)
                        if name in cases.counted:
                            same = close(want, got, 1e-12)
                            if want != 0.0:
                                moved.add(name)
                        else:
                            same = want == got
                        if not same:
                            found.append(f"{name}{args}: {got}, not {want}")
        assert not found, found[:10]
        assert moved == set(cases.counted), sorted(set(cases.counted) - moved)

    @pytest.mark.parametrize("count", (0.0, 1e6), ids=("no-policy", "a-million"))
    def test_the_checks_close_whatever_the_count(self, cases, tmp_path, count):
        """Every ``check_*`` holds on a point standing for none of its policies, and for a
        million times as many."""
        rows = cases.committed().loc[cases.sample()]
        rows = rows.assign(**{column: count * rows[column]
                              for column in cases.count_columns})
        with reading(cases.inputs(tmp_path, rows), "count") as model:
            for key in point_keys(model):
                p = projection(model, key)
                failed = [name for name, value in sweep(p).items()
                          if name.startswith("check_") and value is not True]
                assert not failed, (p.point_id(), failed)

    def test_every_check_fails_a_residual_it_should_not_pass(self, cases):
        """A check is False where its residual is NaN at the first index of its range or at
        the last, or is a million there, and 0 at every other.

        NaN compares False with everything, so a check that asked whether a residual was
        past its tolerance would pass it; and a loop a month short passes the month it
        skips.  The residual's formula is replaced, on a model read for the test.
        """
        labels = list(cases.committed().index)
        with reading(model_path(cases.sec), "residuals") as model:
            space = model.Projection
            pairs = [(name, name + "_resid") for name in space.cells
                     if name.startswith("check_") and name + "_resid" in space.cells]
            assert pairs
            for name, resid in pairs:
                key = labels.index(cases.checked.get(name, cases.new_business()))
                assert space[key].cells[name]() is True, name
                ranges = sorted(cached_args(space[key].cells[resid]))
                cells = space.cells[resid]
                names, shipped = ", ".join(cells.parameters), cells.formula.source
                for args, value in ((ranges[0], "nan"), (ranges[-1], "nan"),
                                    (ranges[-1], "1e6")):
                    cells.formula = (f"lambda {names}: float('{value}') if "
                                     f"({names}{',' if names else ''}) == {args} else 0.0")
                    assert space[key].cells[name]() is False, (name, args, value)
                cells.formula = shipped

    # -- T5: what is refused

    def test_a_number_the_table_cannot_hold_is_refused_naming_its_point(self, cases,
                                                                        tmp_path):
        """T5: every numeric column refuses a blank, a text, an infinity, a whole number
        too big for a double where it must be whole, and what its rule excludes; and the
        message states the rule and names every point at fault.

        The table is written with plain ``to_csv``, so a value here is no neighbour of its
        bound: pandas' parser read a text of 17 digits an ulp off before 3.1.  The model is
        given its whole path, since none leads from the library to a temporary folder on
        another drive, where GitHub's Windows runners keep theirs."""
        table = cases.committed()
        found = []
        with reading(model_path(cases.sec), "table") as model:
            path = tmp_path / "table.csv"
            for column, (rule, bad) in cases.columns.items():
                assert column in table.columns, column
                labels = list(cases.read_on.get(column, table.index[[1, 3]]))
                more = (2.0 ** 53, 0.5) if "whole" in rule else ()
                for value in (None, "x1", *NOT_FINITE[1:], *more, *bad):
                    put(labels[0], **{column: value})(
                        put(labels[1], **{column: value})(table)).to_csv(path)
                    model.Data.model_point_file = str(path)
                    got = raised(model.Data.model_point_table)
                    want = f"{column} must be {rule}; it is not at point_id {labels}"
                    if got is None or not (got.startswith("ValueError: ")
                                           and got.endswith(want)):
                        found.append(f"{column} {value!r}: {got}")
        assert not found, "\n".join(found[:10])

    def test_a_column_the_formulas_read_is_required(self, cases, tmp_path):
        """A table without a column is refused by the column's name, and one with a point
        twice by the point's; a column no formula reads is not required."""
        table = cases.committed()
        read = [*cases.columns, *meta(cases.sec)["reporting"], *cases.text_columns]
        path = tmp_path / "table.csv"
        with reading(model_path(cases.sec), "column") as model:
            def read_table(frame):
                frame.to_csv(path)
                model.Data.model_point_file = str(path)
                return raised(model.Data.model_point_table)
            for column in dict.fromkeys(read):
                text = read_table(table.drop(columns=column))
                assert text is not None and text.endswith(f"has no {column} column"), text
            text = read_table(pd.concat([table, table.iloc[[2]]]))
            assert text.endswith(f"[{table.index[2]}] appears more than once"), text
            assert read_table(table.drop(columns=list(GENERATED_COLUMNS))) is None

    def test_what_no_cash_flow_reads_is_not_asked_for(self, cases, tmp_path):
        """A point is refused for what contradicts, not for what nothing reads: with each
        change of :attr:`Cases.unread` it projects as it did, and so does every other point
        of the table, whose readers decode the same columns."""
        committed, source = cases.committed(), list(cases.sample())
        rows = [committed.loc[source]]
        for _, label, given, unread in cases.unread:
            row = put(label, **given)(committed.loc[[label]])
            rows += [row, put(label, **unread)(row)]
            source += [label, label]
        table = pd.concat(rows).set_axis(
            pd.RangeIndex(1, 1 + len(source), name="point_id"))
        folder = cases.inputs(tmp_path, table, source=source)
        with reading(folder, "unread", cases.refs) as model:
            assert first_refusal(model) is None
            first = 1 + len(cases.sample())
            for i, (case, *_) in enumerate(cases.unread):
                as_was, changed = (point(model, first + 2 * i + j).result_cf()
                                   for j in (0, 1))
                assert changed.equals(as_was), case

    def test_a_malformed_row_is_refused(self, cases, tmp_path, malformed):
        """T5: the rules between columns, and the decoding of text, each by its whole
        message.  A table that reads is refused by the first point projected that reads the
        vector a text decodes to, which checks the whole column."""
        _, edit, message = malformed
        folder = cases.inputs(tmp_path, edit(cases.committed()))
        with reading(folder, "malformed") as model:
            text = first_refusal(model)
            assert text == f"ValueError: {message}", text

    def test_a_table_a_projection_cannot_run_on_is_refused(self, cases, tmp_path, table):
        """Every reader checks its whole file, naming the lines or the key at fault, and the
        one cell that reads a table refuses an argument the table lacks, naming the point:
        what the first point to meet it in table order raises."""
        _, file, edit, message = table
        folder = cases.inputs(tmp_path, edits={file: edit})
        with reading(folder, "table") as model:
            text = first_refusal(model)
            assert text == f"ValueError: {message}", text

    def test_a_point_the_contract_does_not_issue_is_refused(self, cases, tmp_path,
                                                            not_issued):
        """``proj_len()``, which every report and check reads first, names the point."""
        _, label, values, message = not_issued
        folder = cases.inputs(tmp_path, put(label, **values)(cases.committed()))
        with reading(folder, "not_issued") as model:
            text = raised(point(model, label).proj_len)
            assert text == f"ValueError: point_id {label}: {message}", text

    def test_a_point_past_its_cover_is_refused_and_its_last_month_is_not(
            self, cases, spliced, tmp_path):
        """An in-force extract carries no policy whose cover has ended.  One in its last
        month, opened on the state S carries into it, runs that month."""
        s_point = next(iter(spliced.ids.values()))
        last = int(projection(spliced.s, s_point).result_cf().index[-1])
        table, edits = spliced.sec_table([(s_point, last)])
        label = table.index[table["row_kind"] == "derived"][0]
        with reading(cases.inputs(tmp_path / "last", table, edits), "last") as model:
            p = point(model, label)
            end = p.end_mth()
            assert p.proj_len() == 1 and p.duration_mth(1) == end
        for d in (end, end + 1):
            folder = cases.inputs(tmp_path / str(d), put(label, duration_mth=d)(table),
                                  edits)
            with reading(folder, "past") as model:
                assert raised(point(model, label).proj_len) == (
                    f"ValueError: point_id {label}: duration_mth {d} is at or past "
                    f"{cases.past}, policy month {end}")

    def test_the_future_horizon_bounds_future_business(self, cases):
        """``Data.future_horizon_mth`` is how late a policy may be issued, and a whole
        number of months itself."""
        table = cases.committed()
        late = table.index[table["duration_mth"] < 0].tolist()
        with reading(model_path(cases.sec), "horizon") as model:
            data = model.Data
            data.future_horizon_mth = 0
            text = raised(data.model_point_table)
            assert text.endswith(f"it is not at point_id {late}"), text
            data.future_horizon_mth = -int(table["duration_mth"].min())
            assert raised(data.model_point_table) is None
            for value in (*NOT_FINITE, -1, 2.5):
                data.future_horizon_mth = value
                assert raised(data.model_point_table) == (
                    "ValueError: future_horizon_mth must be a whole number of months, 0 or "
                    f"more, not {float(value)}")

    def test_a_reference_that_is_no_number_is_refused_by_name(self, cases):
        """Every float Reference is refused by name on every kind of point where it is not
        finite, and one float past either end of the domain its refusal states, and is
        taken at each end."""
        found = []
        with reading(model_path(cases.sec), "references") as model:
            space = model.Projection
            names = [name for name, value in space.refs.items()
                     if isinstance(value, float)]
            keys = [k for k, label in zip(point_keys(model),
                                          model.Data.model_point_table().index)
                    if label in cases.sample()]
            for name in names:
                shipped = space.refs[name]
                domain = None
                for value in NOT_FINITE:
                    setattr(space, name, value)
                    for key in keys:
                        text = raised(model.Projection[key].proj_len)
                        match = _DOMAIN.search(text or "")
                        if not (match and text.startswith(f"ValueError: {name} must be")):
                            found.append(f"{name} = {value}: {text}")
                        else:
                            domain = match
                if domain is not None:
                    low, high = domain.group(1) or domain.group(2), domain.group(3)
                    for end, past in ((low, -math.inf), (high, math.inf)):
                        if end is None:
                            continue
                        end = float(end)
                        setattr(space, name, math.nextafter(end, past))
                        text = raised(model.Projection[keys[0]].proj_len)
                        if not (text or "").startswith(f"ValueError: {name} must be"):
                            found.append(f"{name} just past {end}: {text}")
                        setattr(space, name, end)
                        text = raised(model.Projection[keys[0]].proj_len)
                        if (text or "").startswith(f"ValueError: {name} must be"):
                            found.append(f"{name} at {end}: {text}")
                setattr(space, name, shipped)
        assert not found, "\n".join(found[:10])

    # -- T6 and the inputs

    def test_the_committed_sec_inputs_are_what_s_generates(self, cases, s_model):
        """T6: an S edit that moves an opening state is seen here as a stale table."""
        faults = check_generated(cases.sec, s_model=s_model)
        assert faults == [], "\n".join(faults)

    def test_the_sec_model_reads_the_s_tables_in_place(self, cases, sec_model, s_model):
        """One copy of each assumption table serves both models: every filename Reference
        of S's is SEC's, the model point table's aside."""
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        def files(model):
            return {ref: value for ref, value in model.Data.refs.items()
                    if isinstance(value, str) and value.endswith(".csv")}
        want = {**files(s_model), "model_point_file": cases.file}
        mine = files(sec_model)
        assert {ref: mine.get(ref) for ref in want} == want
        assert set(mine) - set(want) == {ref for ref, value in mine.items()
                                         if value in cases.spec.companions}

    def test_every_reference_s_ships_is_shipped_here_at_its_value(self, sec_model, s_model):
        """One basis: a number S's ``Projection`` holds, SEC's holds, equal, so that an edit
        to one model's pricing or behaviour is not left out of the other's."""
        mine, found = sec_model.Projection.refs, []
        for name, value in s_model.Projection.refs.items():
            if isinstance(value, (int, float, str)) and name != "point_id" and not (
                    name in mine and mine[name] == value):
                found.append(f"{name}: S's {value!r}, here {mine.get(name)!r}")
        assert not found, found

    def test_the_vectors_are_what_the_data_docstring_says(self, sec_model):
        """The ``Data`` docstring's table names every cell that reads no file, each with the
        dtype and the number of dimensions it has: int64 or float64, or an int."""
        data = sec_model.Data
        rows = docstring_table(data.doc, "Cells ", None)
        stated = {re.match(r"\w+", cells).group(): (dtype, shape)
                  for cells, dtype, shape, *_ in rows if cells.endswith("()")}
        found = []
        for name, cells in data.cells.items():
            value = cells()
            if isinstance(value, (pd.DataFrame, pathlib.Path)):
                assert name not in stated, name
                continue
            dtype, shape = stated.pop(name, (None, ""))
            if isinstance(value, np.ndarray):
                got, dims = str(value.dtype), value.ndim
            else:
                got, dims = type(value).__name__, 0
            want = 0 if shape == "scalar" else len(shape.split(","))
            if got not in ("int64", "float64", "int") or (got, dims) != (dtype, want):
                found.append(f"{name}: {got} of {dims} dimensions; the docstring says "
                             f"{dtype} {shape}")
        assert not found, found
        assert not stated, f"the docstring names what Data lacks: {sorted(stated)}"

    # -- D7 and the opening state

    def test_the_valuation_clock_cells_are_one_schedule(self, cases, sec_model, s_model):
        """D7: a cell on the valuation clock gives every point one value at one ``t``, and
        S's on a point issued at ``t = 0``."""
        for name in cases.valuation_clock:
            seen = {}
            for key in point_keys(sec_model):
                p = projection(sec_model, key)
                for t in range(p.t_entry(), p.proj_len()):
                    value = p.cells[name](t)
                    assert seen.setdefault(t, value) == value, (name, t, p.point_id())
            s = projection(s_model, cases.new_business())
            if name in s.cells:
                for t in range(s.proj_len()):
                    assert close(s.cells[name](t), seen[t], 1e-12), (name, t)

    def test_every_opening_column_is_read_and_moves_the_projection(self, cases, tmp_path):
        """K14: each column of the opening state is what the point runs on.

        A quarter less of any one of them, or what :attr:`Cases.moves` gives, on a point in
        force, is what the cell of its name returns, and moves the cash flows, the splice's
        switches on, or of a column of :attr:`Cases.diagnostics` what that reads and nothing
        else.  A state rebuilt from today's References would not answer.
        """
        table, state = cases.committed(), list(cases.spec.state)
        for column in state:
            held = table.index[(table["duration_mth"] > 0) & (table[column] != 0)]
            if column in cases.moves:
                held = [cases.moves[column][0]]
            assert len(held), f"{column} is 0 on every committed point in force"
            moved = []
            for label in held:
                value = (cases.moves[column][1] if column in cases.moves
                         else 0.75 * float(table.at[label, column]))
                folder = cases.inputs(tmp_path / f"{column}{label}",
                                      put(label, **{column: value})(table))
                with (reading(folder, "state", cases.refs) as model,
                      reading(model_path(cases.sec), "base", cases.refs) as base):
                    p = point(model, label)
                    if column in p.cells:
                        assert p.cells[column]() == pytest.approx(value, rel=1e-12)
                    was = point(base, label)
                    same = p.result_cf().equals(was.result_cf())
                    if column in cases.diagnostics:
                        assert same, f"{column} moves a cash flow of point {label}"
                        read = cases.diagnostics[column]
                        same = read(p) == read(was)
                    moved.append(not same)
                if moved[-1]:
                    break
            assert any(moved), f"{column} moves no cash flow of any committed point"

    def test_what_a_policy_was_written_on_does_not_move_with_today_s_basis(self, cases,
                                                                           tmp_path):
        """K14: a Reference of today's tariff, or a table of it, moves a policy issued at
        the valuation date, and none already in force."""
        in_force = cases.committed()
        in_force = in_force.index[in_force["duration_mth"] > 0]
        for i, (ref, value, names) in enumerate(cases.held):
            folder, refs = model_path(cases.sec), {ref: value}
            if ref.endswith(".csv"):
                folder, refs = cases.inputs(tmp_path / str(i), edits=refs), None
            with (reading(model_path(cases.sec), "shipped") as was,
                  reading(folder, "repriced", refs) as now):
                for name in names:
                    cell, args = (name, ()) if isinstance(name, str) else name
                    new = cases.new_business()
                    before = point(was, new).cells[cell](*args)
                    after = point(now, new).cells[cell](*args)
                    assert before != after, (ref, cell, before)
                    for label in in_force:
                        before = point(was, label).cells[cell](*args)
                        after = point(now, label).cells[cell](*args)
                        assert before == after, (ref, cell, label, before, after)

    # -- the runner, the page and the docstrings

    def test_an_extract_needs_none_of_the_generator_columns(self, cases, sec_model,
                                                            tmp_path):
        """An administration extract records no ``row_kind``, ``source_policy_id`` or
        ``source_mth``, and labels its points as it likes: every point projects the same,
        each refusal and the runner name it by its label, never by its position."""
        table = cases.committed().drop(columns=list(GENERATED_COLUMNS))
        extract = table.set_axis(pd.Index(range(900 + len(table), 900, -1),
                                          name="point_id"))
        folder = cases.inputs(tmp_path / "extract", extract, source=table.index)
        with reading(folder, "extract") as model:
            for key in point_keys(model):
                mine, base = projection(model, key), projection(sec_model, key)
                assert mine.point_id() == extract.index[key]
                assert frame_mismatches(base.result_cf(), mine.result_cf(), rtol=0.0,
                                        atol=0.0) == []
                del mine, model.Projection[key]
        runner = folder.parent / "run_sec.py"
        shutil.copy(cases.folder / "run_sec.py", runner)
        label = extract.index[-1]
        out = run_sec(runner, str(label))
        assert out.startswith(f"model point {label}: {extract.at[label, 'policy_id']} - ")

    def test_run_sec_prints_a_point_and_the_block(self, cases, sec_model):
        """The runner prints a point, saying where it came from, and the block, the
        committed points' frames summed row by row, and summed into years, where a count of
        policies is its first month's: twelve months of one are not a year's."""
        label = cases.in_force()
        row = cases.committed().loc[label]
        out = run_sec(cases.folder / "run_sec.py", str(label))
        assert (f"model point {label}: {row['policy_id']} (S's {row['source_policy_id']} "
                f"at its month {row['source_mth']})") in out
        assert f"in force {row['duration_mth']} months" in out
        assert point(sec_model, label).result_cf().head(12).round(2).to_string() in out
        out = run_sec(cases.folder / "run_sec.py", "--block")
        block = pd.concat([projection(sec_model, key).result_cf()
                           for key in point_keys(sec_model)]).groupby(level="t").sum()
        assert block.head(12).round(2).to_string() in out
        years = pd.Index(block.index // 12 + 1, name="proj_year")
        counts = [column for column in block.columns if column.startswith("pols_")]
        annual = pd.concat([block[counts].groupby(years).first(),
                            block.drop(columns=counts).groupby(years).sum()], axis=1)
        assert annual.head(12).round(2).to_string() in out
        assert all(policy in out for policy in cases.committed()["policy_id"])

    def test_run_sec_says_a_product_outside_a_library_cannot_build(self, cases, tmp_path):
        """``--cython`` builds with the library's own tool, and a product directory taken
        out of its library has none above it: the runner stops, printing nothing, and says
        so."""
        runner = cases.folder / "run_sec.py"
        copy = cases.inputs(tmp_path / "copy").parent / "run_sec.py"
        shutil.copy(runner, copy)
        shallow = tmp_path / "shallow.py"
        shallow.write_text(SHALLOW_RUN, encoding="utf-8")
        for args in ((copy, "1", "--cython"), (shallow, str(runner))):
            done = run_sec(*args, check=False)
            stderr = done.stderr.decode(errors="replace")
            assert done.returncode != 0 and done.stdout == b"", stderr
            assert "is in no library that carries one, so it cannot build" in stderr, stderr

    def test_the_page_s_code_runs(self, cases, tmp_path):
        """Every ``python`` block of ``model-sec.md`` runs as it stands, in one interpreter,
        from the product's directory."""
        page = (cases.folder / "model-sec.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```python\n(.*?)```", page, re.S)
        assert blocks, "the page shows no python"
        script = tmp_path / "page.py"
        script.write_text("\n".join(blocks), encoding="utf-8")
        shutil.copy(script, cases.inputs(tmp_path / "copy").parent / "page.py")
        done = subprocess.run([sys.executable, "page.py"], capture_output=True, text=True,
                              cwd=tmp_path / "copy", timeout=600)
        assert done.returncode == 0, done.stderr

    def test_the_page_names_what_running_in_force_adds(self, cases, sec_model, s_model):
        """``model-sec.md`` names every column of the in-force interface, and every cell of
        S's this model drops."""
        page = (cases.folder / "model-sec.md").read_text(encoding="utf-8")
        named = ["policy_count", "duration_mth", *cases.spec.state]
        named += sorted(set(s_model.Projection.cells) - set(sec_model.Projection.cells))
        missing = [name for name in named if f"`{name}" not in page]
        assert not missing, missing

    def test_the_docstrings_describe_this_model(self, cases, sec_model, s_model):
        """The symbol map of the ``Projection`` docstring names every cell this model adds
        to S's and nothing it lacks; no table row runs into the next column; and no
        docstring links into the S model's Spaces, which the SEC pages would resolve to the
        wrong model."""
        proj = sec_model.Projection
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in docstrings(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", cases.file):
            assert phrase in flat["model"] + flat["Projection"], phrase
        blank = [where for where, doc in flat.items() if not doc]
        assert not blank, blank
        added = set(proj.cells) - set(s_model.Projection.cells)
        mapped = mapped_names(proj.doc)
        assert not added - mapped, f"the symbol map leaves out {sorted(added - mapped)}"
        unknown = mapped - set(proj.cells) - set(proj.refs)
        assert not unknown, f"the symbol map names what the model lacks: {sorted(unknown)}"
        overruns = [(where, row) for where, doc in docstrings(sec_model)
                    for row in table_overruns(doc)]
        assert not overruns, overruns
        stale = [where for where, doc in flat.items() if f"~.{cases.twin}." in doc]
        assert not stale, stale

    def test_the_codes_are_what_the_docstring_says(self, sec_model):
        """The *Codes* table of the ``Projection`` docstring gives each int code its
        value."""
        proj, stated = sec_model.Projection, {}
        for names, values, *_ in docstring_table(proj.doc, "Reference "):
            stated.update(zip(re.findall(r"\w+", names),
                              (int(v) for v in re.findall(r"-?\d+", values))))
        assert stated == codes(proj)

    @pytest.mark.docutils
    def test_the_docstrings_parse_as_rst(self, sec_model):
        """docutils reads every docstring, as the docs build does, without a warning."""
        core = pytest.importorskip("docutils.core")
        faults = []
        for where, doc in docstrings(sec_model):
            stream = io.StringIO()
            core.publish_doctree(re.sub(r":[a-z]+:`", "`", inspect.cleandoc(doc)),
                                 settings_overrides={"report_level": 2, "halt_level": 5,
                                                     "warning_stream": stream})
            faults += [f"{where}: {line}" for line in stream.getvalue().splitlines()
                       if re.search(r"\((WARNING|ERROR|SEVERE)/", line)]
        assert not faults, "\n".join(faults[:10])

    # -- C2, C3: the fingerprint and the spec

    def test_the_fingerprint_is_reproduced(self, request, sec_model):
        """C2: every committed point computes what it computed when it was frozen, to
        1e-12 relative (``tools/gen_sec_fingerprint.py``)."""
        assert request.module.FINGERPRINT
        assert fingerprint_mismatches(request.module.FINGERPRINT, sec_model) == []

    def test_the_spec_sizes_each_cache_from_the_contract(self, cases, sec_model):
        """``spec_sec.py`` gives each cache the size :attr:`Cases.sizes` derives from the
        model's own References, and 2-D caches of one outer size one inner width, which
        gcc's type names need."""
        text = (cases.folder / "spec_sec.py").read_text(encoding="utf-8")
        sizes = ast.literal_eval(text)["spaces"]["Projection"]["cells_param_size"]
        assert sizes == cases.sizes(dict(sec_model.Projection.refs),
                                    dict(sec_model.Data.refs))
        inner = {}
        for size in sizes.values():
            if isinstance(size, tuple) and len(size) == 2:
                inner.setdefault(size[0], set()).add(size[1])
        assert all(len(widths) == 1 for widths in inner.values()), inner

    # -- the compiled model, beside C4

    @pytest.mark.cython
    def test_the_compiled_labels_are_modelx_s(self, cases, sec_build, tmp_path):
        """A label that is blank, or a number, comes back compiled as modelx returns it:
        an accessor typed ``str`` would raise ``TypeError``.

        A label that takes a life, whose ``"reporting_columns"`` maps each life to its
        column, is called for each, and returns what the test wrote in that column.
        """
        build = sec_build(cases.sec)
        shapes = meta(cases.sec).get("reporting_columns", {})
        labels = [label for label in meta(cases.sec)["reporting"]
                  if not isinstance(shapes.get(label), dict)]
        by_life = [((label, (life,)), column) for label, shape in shapes.items()
                   if isinstance(shape, dict) for life, column in shape.items()]
        first, found = cases.committed().iloc[[0]], []
        for case, value in (("blank", None), ("numeric", 7)):
            rows = first.assign(**{shapes.get(label, label): value for label in labels},
                                **{column: value for _, column in by_life})
            folder = cases.compiled_inputs(build, tmp_path / case, rows)
            found += [f"{case}: {line}"
                      for line in label_mismatches(build, folder, labels)[1]]
            if by_life:
                got = run_compiled(folder.parent, build.package.name, {
                    "refs": {}, "calls": {0: [call for call, _ in by_life]}})
                assert got["exit"] == 0, got["stderr"]
                found += [f"{case}: {call} is {have!r} compiled"
                          for (call, _), (kind, have) in zip(by_life, got["values"][0])
                          if kind != "ok" or not (have == value or value is None
                                                  and have != have)]
        assert not found, "\n".join(found)

    @pytest.mark.cython
    def test_the_compiled_model_refuses_what_modelx_refuses(self, cases, sec_build,
                                                            tmp_path):
        """Every refusal of ``proj_len()``, of the tables and of a Reference comes out of
        the compiled model with modelx's type and message, naming the point by its label;
        and a month past the caches raises ``IndexError`` rather than reading beyond them.
        """
        build, table = sec_build(cases.sec), cases.committed()
        package, found = build.package.name, []

        def differ(case, want, have):
            if want != have or want is None:
                found.append(f"{case}: compiled {have}, modelx {want}")

        # What the contract does not issue: one table that holds a row of each.
        rows = pd.concat([put(label, **values)(table).loc[[label]]
                          for _, label, values, _ in cases.not_issued])
        rows = rows.set_axis(pd.RangeIndex(101, 101 + len(rows), name="point_id"))
        folder = cases.compiled_inputs(build, tmp_path / "not_issued", rows,
                                       source=[case[1] for case in cases.not_issued])
        got = run_compiled(folder.parent, package, {
            "refs": {}, "calls": {i: [("proj_len", ())] for i in range(len(rows))}})
        assert got["exit"] == 0, got["stderr"]
        for i, (case, *_, message) in enumerate(cases.not_issued):
            status, text = got["values"][i][0]
            differ(case, ("raised", f"ValueError: point_id {101 + i}: {message}"),
                   (status, text))

        # What a table is refused for: a case each, asked for each point's cash flows.
        runs = [(case, {"model_points": edit(table)}, message)
                for case, edit, message in cases.malformed]
        runs += [(case, {"edits": {file: edit}}, message)
                 for case, file, edit, message in cases.tables]
        for n, (case, inputs, message) in enumerate(runs):
            folder = compiled_case(build, tmp_path / f"case{n}", **inputs)
            got = run_compiled(folder.parent, package, {
                "refs": {}, "calls": {i: [("result_cf", ())] for i in range(len(table))}})
            assert got["exit"] == 0, (case, got["stderr"])
            first = next((text for calls in got["values"].values()
                          for status, text in calls if status == "raised"), None)
            differ(case, f"ValueError: {message}", first)

        # What a Reference is refused for: a point of its own each, in one child.
        with reading(model_path(cases.sec), "refs") as model:
            shipped = {name: value for name, value in model.Projection.refs.items()
                       if isinstance(value, float)}
            sizes = cases.sizes(dict(model.Projection.refs), dict(model.Data.refs))
            key, want = list(table.index).index(cases.new_business()), {}
            for name, value in shipped.items():
                setattr(model.Projection, name, float("nan"))
                want[name] = raised(model.Projection[key].result_cf)
                setattr(model.Projection, name, value)
        rows = pd.concat([table.loc[[cases.new_business()]]] * (len(shipped) + 1))
        source = rows.index
        rows = rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
        folder = cases.compiled_inputs(build, tmp_path / "refs", rows, source=source)
        have = compiled_child(REFUSAL_CHILD, folder, package, shipped, sizes["t"])
        for name in shipped:
            differ(name, want[name], have[name])
        assert have["past the caches"].startswith("IndexError"), have["past the caches"]
        assert not found, "\n".join(found)

    @pytest.mark.cython
    def test_the_longest_frames_run_cold_on_a_one_megabyte_stack(self, cases, sec_build,
                                                                 tmp_path):
        """F7: the contract's deepest cold calls run compiled on a thread of 1 MiB, the
        stack Windows gives a host's main thread, and on the main thread, and give modelx's
        numbers.

        And they write nothing on stderr.  A ``Data`` formula that sets a column of the
        DataFrame it has read does, compiled: pandas takes it for a chained assignment, and
        prints a ``ChainedAssignmentError`` a column.
        """
        build = sec_build(cases.sec)
        rows, edits = cases.extremes()
        folder = cases.compiled_inputs(build, tmp_path / "extremes", rows, edits)
        calls, want = {}, {}
        with reading(folder, "extremes") as model:
            for key in point_keys(model):
                p = projection(model, key)
                last = p.proj_len() - 1
                calls[key], want[key] = [("net_cf", (last,))], p.net_cf(last)
        for where, kwargs in (("a 1 MiB thread", {"stack_kib": 1024}),
                              ("the main thread", {"main_thread": True})):
            got = run_compiled(folder.parent, build.package.name,
                               {"refs": {}, "calls": calls}, **kwargs)
            assert got["exit"] == 0, f"{where}: exit {got['exit']}\n{got['stderr']}"
            assert got["stderr"] == "", got["stderr"]
            assert all(got["compiled"].values()), got["compiled"]
            for key, value in want.items():
                status, have = got["values"][key][0]
                assert status == "ok", (where, key, have)
                assert (have == value if exact_here()
                        else have == pytest.approx(value, rel=1e-12, abs=1e-12)), (
                    where, key, have, value)
            reserved = got["stack"]["reserved"]
            if "stack_kib" in kwargs and reserved is not None:
                assert reserved <= (1 << 20) + 4096, reserved

    @pytest.mark.cython
    def test_a_compiled_model_clears_no_cache_when_a_reference_is_set(self, cases,
                                                                      sec_build, tmp_path):
        """Compiled, a point that has computed keeps its values when a Reference is set, and
        one made afterwards takes it, as the page tells a user.

        A model whose basis lies in tables alone has no Reference to show it on, and is held
        to that: no Reference of its two Spaces is a float.  It does not skip, for a skipped
        compile test fails in the ``cython_de`` job.
        """
        if cases.stale is None:
            with reading(model_path(cases.sec), "tables") as model:
                floats = [f"{space.name}.{name}" for space in (model.Projection, model.Data)
                          for name, value in space.refs.items() if isinstance(value, float)]
            assert floats == [], f"{floats} could move a projection: give Cases.stale one"
            return
        ref, value, cell, args = cases.stale
        build = sec_build(cases.sec)
        folder = compiled_case(build, tmp_path / "stale")
        early, kept, late = compiled_child(STALE_CHILD, folder, build.package.name, ref,
                                           value, cell, args)
        with (reading(folder, "was") as was, reading(folder, "now", {ref: value}) as now):
            before = projection(was, 1).cells[cell](*args)
            after = projection(now, 0).cells[cell](*args)
            assert after != projection(was, 0).cells[cell](*args), "the Reference moves it"
        assert early == pytest.approx(before, rel=1e-12) and kept == early
        assert late == pytest.approx(after, rel=1e-12)

    @pytest.mark.cython
    def test_run_sec_prints_the_compiled_model_as_it_prints_modelx(self, cases, sec_build,
                                                                   tmp_path):
        """``run_sec.py --build`` prints, for a point and for the block, what modelx prints,
        line for line; and refuses a directory that holds no build."""
        build, runner = sec_build(cases.sec), cases.folder / "run_sec.py"
        for args in ((str(cases.in_force()),), ("--block",)):
            assert run_sec(runner, *args, "--build", str(build.out)) == run_sec(runner,
                                                                                *args)
        done = run_sec(runner, "1", "--build", str(tmp_path), check=False)
        stderr = done.stderr.decode(errors="replace")
        assert done.returncode != 0 and done.stdout == b"", stderr
        assert f"holds no build of {cases.sec} for this interpreter" in stderr, stderr
