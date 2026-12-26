"""In-force tests for Immediate_KR_SEC: the splice, future business, counts, regeneration.

``Immediate_KR_SEC`` is ``Immediate_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M15, after Term's M1 and after USLIB-SEC-PLAN.md's
``SPIA_US_SEC`` and UKLIB-SEC-PLAN.md's ``PA_UK_SEC``), and represented so that it compiles
under modelx-cython (milestone M16, the C step, after Term's M2 and ``SPIA_US_SEC``'s and
``PA_UK_SEC``'s), which left the numbers as the E step made them.  It runs on two clocks:
``t`` counts months from the valuation date, the same month for every model point, and
``duration_mth(t)`` counts the months since inception, ``duration_mth_init() + t``.  A
model point may be a contract already in payment at the valuation date, in any month of
its payout, one bought at it, or one to be bought after it, as in
``basiclife/BasicTerm_SE``.  Its count is
``SPIA_US_SEC``'s chassis, the contracts a point stands for, never decremented; and a
contract in payment opens with four columns of state per contract: the annuitant's
survival, the contract's persistency, the 계약자적립액 (account value), and on the
종신연금형 (life shape) the 연금월액 (monthly annuity) struck at commencement, history.

The worked example is not restated here.  On a point bought at the valuation date the two
clocks coincide and the model is ``Immediate_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every
golden of ``test_immediate_annuity_kr.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``BEF_DECR`` is ``BEF_NB`` plus the month's new business, new business enters once, and
nothing happens before inception; and they skip, for this model alone, the rule that
``pols_if`` is ``BEF_DECR``, since its ``pols_if`` is the obligation on the count
(``obligation_pols_if``), whose definition this module asserts.  It holds the rest of the
plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``, to 1e-9 relative with no floor, but each residual, a rounding about
  zero, at a tenth of its check's tolerance, the fund's at ten times its largest parting,
  where a tenth lies less than ten times above it (KRLIB-SEC-PLAN.md §4, *Decided at the
  review of M15*, taken for every residual at the review of M9 and refined at
  ``d1ee7aa``).  The months straddle the
  product's events (KRLIB-SEC-PLAN.md §6.10): the first month and the first anniversary on
  every shape; on the 종신연금형 the
  보증지급기간's (guarantee period's) last month, its end and the month after, a fund below
  0, the floor's first step and the limiting age's year and five months into it; on the
  상속연금형 (inheritance shape) and the 확정기간연금형 (certain shape) the floor's steps,
  the final policy year, whose surrender is suppressed, and the last month, its 만기보험금
  (maturity benefit) or its last instalment at ``t = 0``; and the frame's last month on
  every point.  Ten variants of S's points, in a copy of S's table, add the certain shape on
  the floor-only basis with surrender, the retention as ordered on it, a female life with a
  20-year guarantee and at 45, the inheritance shape for 30 years from 45, the certain
  shape for 5 years, a guarantee ending with the frame at 75, the 100세 guarantee at 60,
  the inheritance shape to 109 from female 80, and the certain shape for 30 years at 80.
  No Reference ships at 0 or off and no input runs on the valuation clock, so the splice
  sets none.
* T3, future new business: a point bought ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before inception and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, none reads beyond
  ``t + 1``, and no call of the pricing at inception, keyed by the policy month, reads a
  cell of ``t``; on the committed points no recursion runs backward over the frame; the
  policy clock is a closed form; each chain, called cold, runs one cell a month back to its
  base, at the longest frame of each shape; and no cell a chain recurses through formats a
  refusal.
* T4, the count algebra: the count is the contracts on the books, carried unchanged from
  the valuation date or the month of sale to the frame's end, ``pols_if`` is the
  obligation on it and rolls forward through its exits, ``result_pols`` is S's report with
  the new business beside it, multiplying ``policy_count`` by 2.5 multiplies every flow and
  every counted cell by 2.5 and moves no per-contract value, and the checks whose residuals
  carry the count close on a million contracts.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, a term off the contract's menus, a surrender rate on the life shape, a contract
  owing nothing and a state no contract holds among them; each assumption table, malformed
  or holding a value that is not a number in its range, is refused before a value of it is
  read, naming its lines, and a read beyond the mortality table, a crediting basis the
  table lacks and a policy year past a basis's bands are refused naming the point; the
  future horizon is a Reference that bounds future business; a point past its frame and
  one the contract does not issue are refused by the frame, each value one float past a
  bound; each Reference not a finite number is refused on every point; the edges of the
  interface, of each bound and of each range are accepted, and every member of the term
  menus; and so is every state ``Immediate_KR_S`` reaches, on each set of inputs on which
  those states differ, but a contract owing nothing after the valuation date, which
  ``Data`` refuses and the test sets aside by name.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``Immediate_KR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the single premium,
  the commission and the acquisition on new business alone; the guarantee, the floor, the
  final year's surrender, the maturity and the limiting age's certain death on the policy
  clock; the statements about inception on the policy clock, and the inception identity's
  residual 0.0 on a contract in payment; the committed rows continuing their S points; the
  life strike, the fund, the survival and the persistency read rather than recomputed, each
  reader held by value, a declared rate or a mortality table changed at the valuation date
  reaching back over no month already run (UKLIB-SEC-PLAN.md K14); the count entering
  once, where ``Immediate_KR_S`` squares it; the ``max`` written value first and a NaN that
  reaches one; each check failing a residual or a state that is not a number, the cash
  flow residual's own guard read at either end of its range; the values
  outside cover; the block; an in-force extract; the runner; the docstrings; the shared
  input tables; and what the default grid reaches.
* The C step's representation, in modelx: the two sums S takes with ``sum``, the life
  annuity's factor and the inception identity's present value, are S's bits, written out
  as ``sum`` compensates from Python 3.12: Python 3.11's ``sum`` adds left to right, and
  there S's sums part from these, so their bits skip, naming 3.11, and the rest is held;
  the factor summed to an infinity is S's infinity, and so is the inception identity's
  present value on a crediting basis that steps from 0% to a rate near -1, each loop's
  finite guard holding; each charge, rate and band vector is the file's on tables whose
  shapes and bases differ in every value and whose crediting lines are out of their
  sorted order, a third basis among them, a basis's declared rate its first line's, and
  the twins S's there, their crediting rates and life factors by their bits; each decode
  is S's reading of its text, on every value a column can hold; the mortality
  array is held from the table's first age, its reader refusing an age outside it at both
  ends, and the crediting table's bands are scanned as S scans them, a basis the table
  lacks and a year past its bands refused by name; each ``Data`` vector is the int64 or
  float64 its docstring states, of the shape and from the source it states, and each code
  the value the *Codes* table states; each parameterless cell returns a Python number, and
  the life factor raises S's own refusal off the life shape; the residuals' floors are
  what their comment derives, the fund's from its largest parting; the spec's sizes and
  the sample's recursion limit are what their comments derive; the runner
  rebuilds exactly when a source is newer; what the vectors cannot hold, or a cell cannot
  take, is refused; and a power past the largest float raises Python's own error, and one
  from a base that is not finite returns what S's returns.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's extremes, on a crediting basis of 0%, which takes the certain annuity's
  and the retention's rate-0 branches, on a point counting no contract, on keys written
  as floats, at a life factor and an inception identity summed to an infinity and on
  tables that move every vector, each with the model's ``also``, every code no swept cell
  reads, which a test
  holds to the codes each cell takes in modelx, row by row; the mortality array from the
  table's first age; the refusals, message for message, each naming its point's label on
  an extract; the deepest cold call of each chain on a 1 MiB stack; a Reference set late;
  and the runner.  ``test_compiled_conventions_kr.py`` holds C3, C4 on the committed
  points, with the same ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one bought ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
at every month, about 210 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases of T4's two tests over the
committed points and of the float keys' test (``GRIDS``), as in Term's module: the default
run takes four points among which every counted cell is nonzero and each count check's
scaling shows (``CORE_POINTS``), or two where the test asks only how a table is read
(``KEYED_POINTS``), and the full grid the rest.  They are never dropped: one leg of the CI
matrix sets it, and ``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_immediate_annuity_kr_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.immediate_annuity`` reads S under its default name, and reading a model under a
name in use renames the open one.  No test writes inside the library tree: every changed
input goes through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV
added beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it does, and the string at stage ``"E"``; every comparison with S passes
``kr_sec_support.codes``, which turns S's strings into the codes, and the spec's
``twin_arg_map``, ``None``, S having no total of its kinds to turn into a code.

What Term's module holds that this one does not, and why: the 부활 pool, the waived share,
the premium of the term under way and the renewal decline, which this product has none of;
the caps' tests, since ``Immediate_KR_S`` writes no ``min`` and scales no rate by a factor a
cap would bound (KRLIB-SEC-PLAN.md §6.10), so that its ``max`` es, each written value
first, are held instead; the expense inflation's clock, since the model has no expense
inflation, nor any input on the valuation clock; the test of a Reference held where no
point refuses it, since every Reference of this model's ``Projection`` is refused on every
point when it is not finite, three of them S's own (``omega_age`` and the two tolerances)
and five the contract's bounds; and the C step's zero divisors, since no input the frame
accepts brings a divisor of this model to 0.
"""
import ast
import dataclasses
import gc
import importlib.machinery
import inspect
import io
import itertools
import json
import math
import os
import pathlib
import pickle
import re
import shutil
import subprocess
import sys
import textwrap
import types
import warnings

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from kr_registry import model_path, point_keys, projection
from kr_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from kr_sec_support import (
    compiled_case, compiled_mismatches, exact_here, reporting_cells, run_compiled)
from kr_sec_support import _IMMEDIATE_CODED, _immediate_c4_also

SEC, TWIN = "Immediate_KR_SEC", "Immediate_KR_S"
TABLE = "model_point_table_sec.csv"
MORT, CHARGE, CREDIT = "mort_table.csv", "charge_table.csv", "crediting_table.csv"
SPEC = SEC_SPECS[SEC]

# The limiting age S's life frame runs to, its omega_age Reference, and the table's last.
OMEGA = 110

# S's ten new-business points: the worked-example anchor, the 종신연금형 (life shape) of
# male 60 with a ten-year 보증지급기간 (guarantee period), 100,000,000 won (1); the same
# female (2); with a twenty-year guarantee (3); from 45, at the premium's floor of
# 10,000,000, the longest frame, 792 months (4); female 80 at 1,500,000,000 (5); the
# 상속연금형 만기형 (inheritance shape) for ten years, its retention as designed (6) and
# as ordered (7); the same from female 70 for twenty years on the floor-only basis (8); the
# 확정기간연금형 (certain shape) for ten years (9); and for thirty years from female 55, at
# the premium's ceiling of 5,000,000,000, without surrender (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# Ten more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed in its columns alone, to reach what S's own points cannot
# (KRLIB-SEC-PLAN.md §6.10, *Splice months*, its variants):
#
# 11, S point 10, the 30-year certain shape, on the floor-only basis with surrender: the
#   floor's steps re-striking the annuity on the certain shape;
# 12, S point 8, the inheritance shape on the floor-only basis, as ordered: the fund
#   standing still under a stepping floor;
# 13, S point 2, the female life, with a 20-year guarantee;
# 14, S point 2, the female life, from 45: the longest female frame, 792 months;
# 15, S point 6, the inheritance shape, for 30 years from 45: its retention over the
#   longest term from the youngest age;
# 16, S point 9, the certain shape, for 5 years, the shortest menu term: surrender
#   suppressed from policy month 48;
# 17, S point 1, the life shape, from 75 with a 36-year guarantee, omega_age - x + 1: the
#   guarantee ending in the frame's last month;
# 18, S point 1, with the 100세 guarantee at 60, 41 years;
# 19, S point 8, the inheritance shape, for 30 years from female 80, as ordered, at
#   1,500,000,000 on the representative basis: to attained age 109;
# 20, S point 10, the 30-year certain shape, from 80, without surrender.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    11: (10, {"policy_id": "IA-009011", "crediting_basis": "min_guar", "lapse_rate": 0.02}),
    12: (8, {"policy_id": "IA-009012", "retention_basis": "as_ordered"}),
    13: (2, {"policy_id": "IA-009013", "annuity_term": 20}),
    14: (2, {"policy_id": "IA-009014", "age_at_entry": 45}),
    15: (6, {"policy_id": "IA-009015", "age_at_entry": 45, "annuity_term": 30}),
    16: (9, {"policy_id": "IA-009016", "annuity_term": 5}),
    17: (1, {"policy_id": "IA-009017", "age_at_entry": 75, "annuity_term": 36}),
    18: (1, {"policy_id": "IA-009018", "annuity_term": 41}),
    19: (8, {"policy_id": "IA-009019", "age_at_entry": 80, "annuity_term": 30,
             "retention_basis": "as_ordered", "prem_pp": 1500000000,
             "crediting_basis": "decl_2017"}),
    20: (10, {"policy_id": "IA-009020", "age_at_entry": 80}),
}


def _s_table():
    """S's committed table, indexed by point_id."""
    return pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                       index_col="point_id")


def _s_table_with_variants():
    """S's committed table with the :data:`VARIANTS` appended, under their own point_ids."""
    table = _s_table()
    rows = []
    for point_id, (base, changes) in VARIANTS.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    return pd.concat([table, *rows])


def _cover(row):
    """The months of an S row's frame from inception: Immediate_KR_S's proj_len(), on its
    columns."""
    x, n = int(row["age_at_entry"]), int(row["annuity_term"])
    if row["shape"] == "life":
        return 12 * max(n, OMEGA - x + 1)
    return 12 * n


S_ROWS = _s_table_with_variants()
COVER = {p: _cover(row) for p, row in S_ROWS.iterrows()}


def _splice_mths(p):
    """T2's months for S point ``p`` (KRLIB-SEC-PLAN.md §6.10, *Splice months*): on every
    shape 1 and the first anniversary, 11 to 13, and the frame's last month, ``N - 1``; on
    the life shape the guarantee's last month, its end and the month after, ``12g - 1`` to
    ``12g + 1``, the floor's first step, 60, inert on the representative basis, and the
    limiting age's year and five months into it, ``12 (ω - x)`` and five more, and on the
    anchor its fund crossing 0, 324 and 330; on the inheritance shape the floor's steps, 59
    to 61 and 119 to 121, and the final policy year's first month and either side,
    ``N - 13`` to ``N - 11``; and on the certain shape the floor's steps, 59 to 61 and 119
    to 121, and the final policy year's first month, ``N - 12``.  Each inside S's
    frame."""
    row, n = S_ROWS.loc[p], COVER[p]
    months = {1, 11, 12, 13, n - 1}
    if row["shape"] == "life":
        g, x = 12 * int(row["annuity_term"]), int(row["age_at_entry"])
        months |= {g - 1, g, g + 1, 60, 12 * (OMEGA - x), 12 * (OMEGA - x) + 5}
        if p == 1:
            months |= {324, 330}
    elif row["shape"] == "inheritance":
        months |= {59, 60, 61, 119, 120, 121, n - 13, n - 12, n - 11}
    else:
        months |= {59, 60, 61, 119, 120, 121, n - 12}
    return sorted(d for d in months if 0 < d < n)


# Each variant's months, the events it is there for: the floor's steps, the final year and
# the last month on the shapes with a term; the guarantee's end and the limiting age's
# year on the life shape.
VARIANT_MTHS = {11: (1, 59, 60, 61, 119, 120, 121, 347, 348, 359),
                12: (1, 60, 121, 227, 228, 239),
                13: (1, 239, 240, 241, 600, 611),
                14: (1, 119, 120, 780, 785, 791),
                15: (1, 59, 60, 61, 119, 120, 347, 348, 359),
                16: (1, 11, 12, 13, 47, 48, 59),
                17: (1, 12, 60, 420, 425, 430, 431),
                18: (1, 491, 492, 493, 600, 611),
                19: (1, 13, 347, 348, 359),
                20: (1, 120, 348, 359)}

# T3's months: bought one month on, which puts the policy anniversaries a month off the
# valuation years, and twelve, which puts them back on; and later, more than a year after
# the valuation date and at the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record — M14*,
# *Splice grid*).
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((4, 120), (6, 13), (9, 13), (17, 13))

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months, then each variant at its months.  T3's cases, as (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS for d in _splice_mths(p))
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the anchor in its second month, inside the guarantee",
    ("derived", 1, 12): "the first anniversary, at an attained age a year on",
    ("derived", 1, 119): "the guarantee's last month: the cohort dead inside it exits",
    ("derived", 1, 120): "the guarantee's end at t = 0: the weight turns to survival",
    ("derived", 1, 330): "a fund below 0 in payment",
    ("derived", 1, 605): "five months into the limiting age's year",
    ("derived", 1, 611): "the anchor's last month, a one-row frame at q = 1",
    ("derived", 4, 60): "the youngest issue age, the floor's first step, inert",
    ("derived", 5, 360): "female 80 entering the limiting age's year",
    ("derived", 6, 13): "the inheritance shape as designed, off an anniversary",
    ("derived", 6, 108): "the final policy year's first month: no surrender",
    ("derived", 6, 119): "the 만기보험금 at t = 0",
    ("derived", 7, 60): "the inheritance shape as ordered, its fund standing",
    ("derived", 8, 60): "the floor's first step on the inheritance shape",
    ("derived", 8, 121): "the floor's second step, a month past it",
    ("derived", 9, 60): "the certain shape mid-term",
    ("derived", 9, 119): "the certain shape's last instalment at t = 0",
    ("derived", 10, 120): "the 30-year certain shape without surrender",
    ("derived", 11, 60): "the floor's step re-striking the certain annuity",
    ("derived", 12, 121): "as ordered under a stepping floor",
    ("derived", 13, 240): "a female life's 20-year guarantee at its end",
    ("derived", 15, 348): "the inheritance shape's final year from 45",
    ("derived", 16, 48): "the 5-year certain shape's final year",
    ("derived", 17, 431): "the guarantee ending with the frame, at 110",
    ("derived", 18, 492): "the 100세 guarantee at its end",
    ("derived", 19, 359): "the inheritance shape to 109, as ordered, its maturity",
    ("derived", 20, 359): "the certain shape at 109 in its last month",
}
CORE_FUTURES = {
    (1, 1): "bought a month off the valuation anniversaries",
    (1, 12): "bought on them, a year on",
    (4, 120): "the longest life frame, bought at the horizon, 912 months",
    (6, 13): "the inheritance shape more than a year on",
    (9, 13): "the certain shape more than a year on",
    (16, 1): "the 5-year certain shape a month on",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), as Term's module's do,
# so that the default run stays within KR6's five minutes: the anchor in its guarantee's
# last month, its dead cohort exiting at t = 0; the inheritance shape a month past its
# anniversary, every counted cell of the shape nonzero in its frame, the maturity among
# them; the certain shape at its sale, the premium, the commission and the acquisition at
# t = 0; and the certain shape bought 13 months on; each by what it is (CORE_POINTS, below
# the helpers).
CORE_ROWS = (("derived", 1, 119), ("derived", 6, 13), ("twin", 9, 0), ("future", 9, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 skips beyond T1's, which already drops result_pols as a whole, each with its
# reason.  proj_len counts from the valuation date on SEC and from inception on S, so it
# differs by d by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  av_pp_init is S's issue value, V(0), and SEC's the fund at the
# valuation date (KRLIB-SEC-PLAN.md §6.10, *Decided* 3): on a point in payment the second is
# S's av_pp(d), which av_pp(0) compares.  check_annuity_basis_resid is 0.0 on a point in
# payment, the exchange having closed before the valuation date (*Decided* 2), where S's is
# a rounding about 0; test_the_inception_identities_keep_the_policy_clock holds both.  Both
# tests compare result_pols column by column instead.
SPLICE_EXEMPT = (TWIN_EXEMPT_DEFAULT | SPEC.exempt
                 | {"proj_len", "av_pp_init", "check_annuity_basis_resid"})
FUTURE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals, each held by a comparison at an absolute floor of its own, and every other
# cell at none (_compare, and T4's scaling of the count): one tenth of the tolerance its
# check holds it to, so that a residual parting from S's by less than the check's bool can
# see still fails (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, taken for every
# residual at the review of M9, which this model takes at its C step, M16).  The checks
# hold the count's roll-forward and the payment weight's to roll_fwd_tol, 1e-10, times
# max(policy_count(), 1), and the survival's to roll_fwd_tol, a probability per contract,
# so their floors are 1e-11, the first two's times max(policy_count(), 1); and the cash
# flow statement's to val_tol, 1e-12, of the single premium times max(policy_count(), 1),
# and the fund's and the inception identity's to val_tol of the single premium, the
# point's money, so their floors are 1e-13 of the premium, the first's times
# max(policy_count(), 1).  The life fund's closed form is rebuilt from the opening fund here
# and from inception in S, so the two round apart by ulps of a fund of 10**8 won, which an
# absolute floor would read as a difference.  The largest partings every comparison with S
# this module makes under KRLIB_SEC_FULL=1 measures (M16): the fund's, 5.38e-14 of the
# premium, S's own rounding of 5.4e-6 won at month 791 of variant 14, the female life from
# 45, against this model's 0.0 at its opening, and 1.3e-5 won the largest in won, 8.9e-15
# of S point 5's ₩1.5bn, at 360; the count's and the payment weight's, 1.1e-16, ninety
# thousand times inside their floors; and the survival's, the cash flow statement's and the
# inception identity's S's to the bit wherever compared.  So the fund's two conditions
# part: a tenth of its check's tolerance, 1e-13 of the premium, lies less than ten times
# above its largest parting, 5.38e-14, and its floor is ten times that parting rounded up
# to one significant figure, 6e-13 of the premium, which lies below the check's
# tolerance, 1e-12 (§4 as refined at d1ee7aa: where the two conditions part, the floor is
# ten times the largest parting, below the check's tolerance; PARTED_FLOORS).  The
# tolerances are the shipped References', and the floors' test reads the parting and the
# figure here (test_each_residual_floor_sits_inside_its_checks_tolerance).
RESIDUAL_TOLERANCES = {"check_pols_roll_fwd_resid": "roll_fwd_tol",
                       "check_lives_roll_fwd_resid": "roll_fwd_tol",
                       "check_payment_factor_resid": "roll_fwd_tol",
                       "check_net_cf_resid": "val_tol",
                       "check_av_roll_fwd_resid": "val_tol",
                       "check_annuity_basis_resid": "val_tol"}
RESIDUAL_FLOORS = {"roll_fwd_tol": 1e-11, "val_tol": 1e-13}
PARTED_FLOORS = {"check_av_roll_fwd_resid": 6e-13}
RESIDUALS = frozenset(RESIDUAL_TOLERANCES)
MONEY_RESIDUALS = frozenset(name for name, ref in RESIDUAL_TOLERANCES.items()
                            if ref == "val_tol")


def _residual_floor(name, proj):
    """The absolute floor at which residual ``name`` of row ``proj`` is compared: one tenth
    of its check's tolerance at the shipped References (:data:`RESIDUAL_FLOORS`), or, where
    that lies less than ten times above the residual's largest parting, ten times the
    parting (:data:`PARTED_FLOORS`), times the single premium for a residual in money, and
    times ``max(policy_count(), 1)`` for a residual of :data:`COUNTED`, as its check scales
    its tolerance."""
    floor = PARTED_FLOORS.get(name, RESIDUAL_FLOORS[RESIDUAL_TOLERANCES[name]])
    if name in MONEY_RESIDUALS:
        floor *= proj.prem_pp()
    if name in COUNTED:
        floor *= max(proj.policy_count(), 1.0)
    return floor


# The rates and the reads keyed by an attained age or a policy year, none of which may be
# evaluated before inception (R1, D4), though each answers 0 there.  crediting_rate, which
# result_pols publishes in every month of the frame, the months before inception among
# them, guards itself, and is held to 0 there by the guard test (OUTSIDE_COVER).
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth",
                   "min_guar_rate", "crediting_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-contract amount, a
# probability, a rate, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_exit", "premiums", "annuity_payments", "claims",
    "claims_death", "claims_lapse", "claims_maturity", "commissions", "expenses",
    "net_cf", "liability_cf", "check_net_cf_resid", "check_pols_roll_fwd_resid",
    "check_payment_factor_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the obligations, the new business within the count,
# the annuitant's survival and the persistency per contract, the month's deaths and
# surrenders, the payment weight per contract, then S's rate and amounts per contract.
RESULT_POLS = ["pols_if", "pols_new_biz", "lives_if", "surr_if", "pols_death",
               "pols_lapse", "payment_factor", "crediting_rate", "av_pp", "cv_pp",
               "annuity_pp", "retention_pp"]
POLS_COUNTED = ("pols_if", "pols_new_biz", "pols_death", "pols_lapse")
PER_CONTRACT = tuple(c for c in RESULT_POLS if c not in POLS_COUNTED)

# The count's two timings, BEF_NB the one running in force adds; and the kinds, in
# result_cf's order.  S has no total of the kinds.
TIMINGS = ("BEF_NB", "BEF_DECR")
KINDS = ("DEATH", "LAPSE", "MATURITY")

# What each cell holds outside cover, before inception and from the month the frame has
# ended, as its docstring says: no flow, no rate read at an age or a policy year the
# contract does not have, no payment weight.  The type is part of the value.  The guard
# test also calls pols_if_at at both timings, 0.0 outside cover, and claims at each kind,
# 0.0; and the cells on the books, the survival, the persistency, the fund, the surrender
# value and the obligation per contract, 0 before inception and, at t = proj_len(), the
# state the frame closes on, a number (the guard test asserts each side).
OUTSIDE_COVER = {
    "is_active": False, "mort_rate": 0.0, "mort_rate_mth": 0.0, "lapse_rate": 0.0,
    "lapse_rate_mth": 0.0, "min_guar_rate": 0.0, "crediting_rate": 0.0,
    "crediting_rate_mth": 0.0, "retention_pp": 0.0, "annuity_pp": 0.0,
    "annuity_pp_annual": 0.0, "surr_chg_pp": 0.0, "pols_if": 0.0, "pols_new_biz": 0.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "pols_exit": 0.0, "payment_factor": 0.0,
    "premiums": 0.0, "annuity_payments": 0.0, "claims_death": 0.0, "claims_lapse": 0.0,
    "claims_maturity": 0.0, "commissions": 0.0, "expenses": 0.0, "net_cf": 0.0,
    "liability_cf": 0.0, "check_net_cf_resid": 0.0, "check_pols_roll_fwd_resid": 0.0,
    "check_payment_factor_resid": 0.0}

# The cells on the books, each 0 before inception and a number at the frame's closing
# time.
ON_THE_BOOKS = ("lives_if", "surr_if", "av_pp", "cv_pp", "obligation_if")

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract, keyed by a policy year or an attained age the contract does not have there.
# The rates that guard themselves are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The cells keyed by a policy month or a policy year from inception, or by an age, that
# the pricing at inception reads, and the pricing's own cells: none may read a cell keyed
# by t, itself or through cells without a t (USLIB-SEC-PLAN.md §5.2, T2, precised at M4:
# a recursion keyed by policy month from issue reads no balance of the books).
INCEPTION_CELLS = ("annuity_factor", "pricing_factor", "lives_if_pm", "mort_rate_mth_pm",
                   "disc_factor", "crediting_rate_mth_py", "crediting_rate_py",
                   "min_guar_rate_py", "mort_rate_at_age", "retention_shortfall_pp")

# The opening state, in the table's order, and the cells running in force adds to
# Immediate_KR_S's, each of which the symbol map must name.
STATE = ("lives_if_init", "surr_if_init", "av_pp_init", "annuity_pp_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "end_mth", "pols_new_biz", "pols_if_at", "lives_if_init", "surr_if_init",
             "annuity_pp_init", "av_pp_issue", "obligation_if", "min_guar_rate_py",
             "crediting_rate_py", "crediting_rate_mth_py", "mort_rate_at_age",
             "mort_rate_mth_pm", "lives_if_pm",
             "point_id", "shape_code", "is_life", "is_inheritance", "is_certain",
             "sex_code", "is_as_ordered", "basis_code")

# What the full sweep may raise, by cell: Immediate_KR_S's annuity factor is defined on the
# life shape alone and raises elsewhere, S's own message, which this model keeps; no
# formula reads it off the life shape.
ADMITTED_RAISES = {("annuity_factor", ()):
                   "ValueError: only 종신연금형 converts the fund through an annuity factor"}

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached, and the pricing at
# inception reads its survival and its discount in ascending policy months: the committed
# points' sweep runs about a dozen cells deep, and passes under this limit.  A backward
# recursion over the frame, through t + 1, opens a chain as long as the frame.
CALL_DEPTH = 40

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The rules test
# admits no other.
LOOK_AHEAD = frozenset()


# ---------------------------------------------------------------------------
# Helpers

_names = itertools.count(1)


def _name(tag):
    """A model name that no other read in this session uses."""
    return f"{SEC}_{tag}_{next(_names)}"


def _key(model, point_id):
    """The registry's key for the row labelled ``point_id`` (``kr_registry.point_keys``)."""
    return dict(zip(model.Data.model_point_table().index, point_keys(model)))[point_id]


def _point(model, point_id):
    """The ItemSpace of the row labelled ``point_id``, through the registry's keys."""
    return projection(model, _key(model, point_id))


def _label(table, kind, s_point, month):
    """The ``point_id`` of the one ``kind`` row generated from S point ``s_point``.

    ``month`` is the row's ``source_mth``: 0 for a new-business twin, ``d`` for a derived
    row, ``-k`` for a future one.  The twins keep S's ``point_id`` and ``policy_id``, so
    the S policy is the twin's.
    """
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _row_key(model, kind, s_point, month):
    """The registry's key for that row of ``model``'s table (:func:`_label`)."""
    return _key(model, _label(model.Data.model_point_table(), kind, s_point, month))


def _row(model, kind, s_point, month):
    """The ItemSpace of that row of ``model``'s table (:func:`_label`)."""
    return projection(model, _row_key(model, kind, s_point, month))


def _release(model, key):
    """Drop the ItemSpace at ``key``, the registry's key, and every value it has cached.

    Each splice row is needed once, so each is released when read, as ``run_sec.py
    --block`` releases its points (USLIB-SEC-PLAN.md F5).  Asked for again, the ItemSpace
    is made afresh and recomputes.
    """
    del model.Projection[key]


def _code(proj, label):
    """The argument that selects timing or kind ``label``: the model's int Reference of
    that name where it has one, as at stage ``"EC"``, else the string, as at ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the anchor in its guarantee's last month, whose frame reads the
# mortality table to attained age 110 and the crediting bands to policy year 51, and the
# certain shape bought 13 months on, whose duration_mth is below 0.  The full grid compares
# the rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed
    by ``edits``, as :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=dict(edits or {}))


def _read_edited(tmp_path, edit, edits=None):
    """Immediate_KR_SEC read from a copy whose SEC table is ``edit(_committed())``."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits)
    return mx.read_model(folder, name=_name("edited"))


def _set(column, points, value):
    """An edit of the table that writes ``value`` into ``column`` at ``points`` alone.

    The column is made ``object`` first, so a text or a number of another type can go in
    beside the numbers it holds: the file then carries what an extract with a bad cell
    would.
    """
    def edit(table):
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~table.index.isin(points), value)})
    return edit


def _then(*edits):
    """One edit made of ``edits``, applied in turn."""
    def edit(table):
        for each in edits:
            table = each(table)
        return table
    return edit


def _refused(call, message):
    """``call()`` raises ``ValueError`` with ``message``, inside modelx's wrapper.

    modelx re-raises an error inside a formula as ``FormulaError``, with the original type
    and message in its text, so the text is asserted rather than a modelx class.
    """
    with pytest.raises(Exception) as excinfo:
        call()
    text = str(excinfo.value)
    assert "ValueError" in text and message in text, text


def _raised(err):
    """The line that names an error: modelx's ``FormulaError`` puts it second."""
    lines = [line for line in str(err).splitlines() if line.strip()]
    if type(err).__name__ == "FormulaError" and len(lines) > 1:
        return lines[1]
    return f"{type(err).__name__}: {lines[0] if lines else ''}"


def _refused_exactly(call, message):
    """``call()`` raises ``ValueError`` with exactly ``message``, modelx's ``FormulaError``
    unwrapped to the line that names it."""
    with pytest.raises(Exception) as excinfo:
        call()
    assert _raised(excinfo.value) == f"ValueError: {message}", _raised(excinfo.value)


# The statement cells no report or check reads (KRLIB-SEC-PLAN.md §6.10, *C*, *Never
# reached by a report or check*): the 연금연액, the three kinds of claim as statement
# columns, which result_cf reads through claims(t, kind), and the policy year.  _sweep_s
# evaluates them over the frame, so that T2 and T3, which compare the cells S's sweep
# caches, compare them too.
STATEMENT_CELLS = ("annuity_pp_annual", "claims_death", "claims_lapse", "claims_maturity",
                   "policy_year")


def _sweep_s(proj):
    """Evaluate on a point what the splice compares: the sweep, and the statement cells no
    report or check reads.

    :func:`kr_sec_support.sweep` reaches every cell the reports and the checks read; then
    each of :data:`STATEMENT_CELLS` is evaluated at every month of the frame in cover, from
    ``t = 0`` on S and from ``t_entry()`` on this model, so that the comparisons, which
    read the cells S's sweep caches, see them too, as ``SPIA_US_SEC``'s and
    ``Term_KR_SEC``'s sweeps do.  It is this module's one sweep of S's points and of the
    committed rows, so that a test that adds a cell here adds it everywhere.
    ``Immediate_KR_S``'s quadratic survival check is in it: each of its calls is a product
    over the months before it, which caches nothing new.
    """
    sweep(proj)
    start = proj.t_entry() if "t_entry" in proj.cells else 0
    for name in STATEMENT_CELLS:
        for t in range(start, proj.proj_len()):
            proj.cells[name](t)


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's kind strings to
    the int codes the C step gave them, ``{}`` at stage ``"E"``, and the spec's
    ``twin_arg_map``, ``None``, S having no total of its kinds.  Every comparison of a row
    with S goes through here, so each took the C step's codes when they came
    (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map, **kwargs)


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in three passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the anchor's survival
    falls to 2.8e-8 in its last month.  Then the residuals alone, each a rounding about 0
    whose exact value is 0, each at its floor, one tenth of its check's tolerance
    (:func:`_residual_floor`; KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*).
    Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    for name in sorted(RESIDUALS - exempt):
        found += _mismatches(s_proj, sec_proj, t_offset=month,
                             exempt=exempt | (set(s_proj.cells) - {name}),
                             atol=_residual_floor(name, sec_proj))
    return found


def _case_id(kind, s_point, month):
    """A case's id: ``point2-d12``, or ``point2-k3`` if bought later."""
    if kind == "future":
        return f"point{s_point}-k{-month}"
    return f"point{s_point}-" + (f"d{month}" if kind == "derived" else f"{kind}{month}")


def _case(case, core, case_id):
    """One parametrized case: run by default if it is in ``core``, else on the full grid."""
    return pytest.param(*case, id=case_id, marks=() if case in core else FULL_ONLY)


def _selected(cases, core):
    """The cases this run makes rows for: the core, or every one under KRLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Memory: models scoped to the classes that read them
#
# A module's models are scoped to classes, each fixture releasing its points as it closes,
# since pytest holds a fixture's value through its teardown (JPLIB-SEC-PLAN.md §4, *Settled
# by WholeLife's E step*): the splice's two models are read for the class of tests that
# read them (TestTheSplice) and closed as it ends, and S as shipped, swept, for its own
# class (TestBesideS).  The committed model is the module's, swept once, cold (sec_read).


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`).

    A fixture does this as it closes its model, so that each point's caches are freed as
    the last reference to them goes, though they are frozen (:func:`_freeze`) and though
    pytest still holds the model while the fixture's teardown runs: closing alone leaves
    them for a collection that the freeze defers to the module's end.  The keys are the
    ItemSpaces' own, not the table's, so that a model whose ``Data`` refused its table is
    released too.
    """
    for key in list(model.Projection.itemspaces):
        _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector.

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's
    S once more for each point it sweeps (:func:`_swept`), so that the collections after it
    no longer scan the objects a swept model holds.  The collection first means no garbage
    is frozen with them.  :func:`_collector` undoes the freezes as the module ends; a
    fixture that closes its models before then releases their points first
    (:func:`_release_all`).
    """
    gc.collect()
    gc.freeze()


@pytest.fixture(scope="module", autouse=True)
def _collector():
    """Undo, as the module ends, the freezes its fixtures made (:func:`_freeze`).

    Set up before every other fixture of the module, it is torn down after them all, once
    every model the module read is closed, and then returns what was frozen to the
    collector and collects it, so that nothing frozen here outlives the module.
    """
    yield
    gc.unfreeze()
    gc.collect()


@pytest.fixture(scope="module")
def sec_read():
    """Immediate_KR_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`_sweep_s`: ``result_cf``, the other reports, the checks and the statement
    cells), in table order and each column in ascending ``t``, under a recursion limit
    lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept:
    the sweep is paid once, not once for each.  The model is then frozen out of the
    collector (:func:`_freeze`).  Returns ``(model, record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(500)": first.duration_mth(500),
              "keys": list(first.cells["duration_mth"].keys()), "deep": []}
    del first
    labels = model.Data.model_point_table().index
    limit = mx.get_recursion()
    mx.set_recursion(CALL_DEPTH)
    try:
        for key, point_id in zip(point_keys(model), labels):
            try:
                _sweep_s(projection(model, key))
            except Exception as err:            # kept, so every point is swept
                record["deep"].append(f"point {point_id}: the sweep raised {_raised(err)}")
    finally:
        mx.set_recursion(limit)
    _freeze()
    try:
        yield model, record
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Immediate_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Immediate_KR_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  Scoped to :class:`TestBesideS`, which holds every test that reads it,
    so that S is closed as the class ends, its points released first
    (:func:`_release_all`).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    try:
        for key in point_keys(model):
            _sweep_s(projection(model, key))
        _freeze()
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs: S's table with the variants appended.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table of its own, built by
    the generator from the registered spec with its rows replaced by the cases this run
    selects, the core or the full grid (:func:`_selected`), out of this S model, so each
    row opens with the state of the very run it is compared with.  No input table moves
    with ``d`` and no Reference is set: the model has no valuation-clock input, and none of
    its References ships at 0 or off (KRLIB-SEC-PLAN.md §6.10).  Each S point is swept by
    the first case that compares a row of it (:func:`_swept`), and stays swept, frozen out
    of the collector; each SEC row is projected by the case that compares it and released
    once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed as the class ends, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(root / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = mx.read_model(s_folder, name=_name("s_spliced"))
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = dataclasses.replace(SPEC, derived=tuple(derived),
                               future=tuple(_selected(FUTURES, CORE_FUTURES)))
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    sec_folder = _sec_inputs(root / "sec", table)
    sec = mx.read_model(sec_folder, name=_name("sec_spliced"))
    try:
        _freeze()
        yield s, sec
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


@pytest.fixture(scope="class")
def splice_records():
    """What each splice row was found to do once compared, by case (:func:`_settle`)."""
    return {}


# The splice's S points swept so far, as (model name, S point) (_swept).
_SWEPT = set()


def _swept(model, s_point):
    """The ItemSpace of S point ``s_point`` in ``model``, the splice's S, swept.

    The first case to ask for a point sweeps it (:func:`_sweep_s`), and the heap is then
    frozen out of the collector (:func:`_freeze`), so that the point stays swept for every
    case after it and the collections its rows trigger do not scan it.  A case asks before
    it projects its SEC row, so no row is frozen with the point.
    """
    proj = projection(model, _key(model, s_point))
    if (model.name, s_point) not in _SWEPT:
        _sweep_s(proj)
        _SWEPT.add((model.name, s_point))
        _freeze()
    return proj


# ---------------------------------------------------------------------------
# The splice's records
#
# Each T2 and T3 case compares its row with S, then records what the rules test and the
# core grid's reach need of the row, and releases it (_settle).  So each of the two tests
# reads the records, and computes any case no earlier test has recorded, which keeps it
# whole when run alone.


def _cached_args(cells):
    """The argument tuple of every key ``cells`` has cached (kr_sec_support._args)."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def _month(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _admitted(proj, name, args, text):
    """Whether the full sweep's raise of ``name(*args)`` on ``proj`` is one
    :data:`ADMITTED_RAISES` names, off the life shape."""
    return proj.shape() != "life" and ADMITTED_RAISES.get((name, args)) == text


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole.

    The row's reports and checks are run (:func:`kr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`kr_sec_support.full_sweep`): no report of a row need read every
    state, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...],
    "ahead": [...], "raised": [...]}``: every cached call with a negative argument; every
    precedent keyed by a month before ``t_entry()`` of a call keyed by a month at or after
    it; every precedent keyed by a month beyond ``t + 1`` of a call keyed by ``t``, but
    :data:`LOOK_AHEAD`'s, which is empty; and every call the full sweep found raising but
    :data:`ADMITTED_RAISES`'.  A precedent is a call's as modelx's dependency graph records
    it.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()
              if not _admitted(proj, name, args, text)]
    entry = proj.t_entry()
    negative, early, ahead = [], [], []
    for name, cells in proj.cells.items():
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if t_pos is None:
                continue
            t = args[t_pos]
            for node in cells.preds(*args):
                params = getattr(node.obj, "parameters", None) or ()
                u = node.args[params.index("t")] if "t" in params else None
                if not _month(u):
                    continue
                if u < entry <= t:
                    early.append(f"{name}{args} -> {node.obj.name}{node.args}")
                if u <= t + 1 or (name, node.obj.name) in LOOK_AHEAD:
                    continue
                ahead.append(f"{name}{args} -> {node.obj.name}{node.args}")
    return {"negative": negative, "early": early, "ahead": ahead, "raised": raised}


def _guaranteed(x, t):
    """Whether the payment at the end of month ``t`` of life row ``x`` is inside its
    보증지급기간, on the policy clock."""
    return x.duration_mth(t) + 1 <= x.annuity_term_mths()


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use, a
# survival and a persistency below 1 and a fund below 0 among them, the guarantee running,
# in its last month and past, the final policy year, a 만기보험금 and a last instalment at
# t = 0, and the limiting age.  Later in the frame, every branch and both sides of each max
# the full grid reaches: the declared rate above the floor and the floor above it, the
# floor's step, the payment weight and the obligation at the guarantee and at survival, the
# guarantee's dead exiting at once and the deaths after it, the fund below 0, the surrender
# value at the fund and nil on the life shape, a surrender and the final year's suppressed,
# a death benefit and a maturity, the retention as designed and the fund as ordered, the
# certain annuity re-struck, the limiting age's year, a single premium, and a life annuity
# struck at its inception.
AT_VALUATION = {
    "a life strike carried": lambda x: x.duration_mth_init() > 0 and x.shape() == "life",
    "a fund carried below 0": lambda x: (
        x.duration_mth_init() > 0 and x.av_pp_init() < 0.0),
    "a survival below 1 carried": lambda x: (
        x.duration_mth_init() > 0 and x.lives_if_init() < 1.0),
    "a persistency below 1 carried": lambda x: (
        x.duration_mth_init() > 0 and x.surr_if_init() < 1.0),
    "the guarantee running at t = 0": lambda x: (
        x.shape() == "life" and 0 < x.duration_mth_init() < x.annuity_term_mths()),
    "the guarantee's last month at t = 0": lambda x: (
        x.shape() == "life" and x.duration_mth_init() == x.annuity_term_mths() - 1),
    "past the guarantee at t = 0": lambda x: (
        x.shape() == "life" and x.duration_mth_init() >= x.annuity_term_mths()),
    "the final policy year at t = 0": lambda x: (
        x.shape() != "life" and x.duration_mth_init() >= x.end_mth() - 12),
    "a 만기보험금 at t = 0": lambda x: x.claims(0, _code(x, "MATURITY")) > 0.0,
    "a last instalment at t = 0": lambda x: (
        x.shape() == "certain" and x.duration_mth_init() == x.end_mth() - 1),
    "the limiting age at t = 0": lambda x: x.is_active(0) and x.mort_rate(0) == 1.0,
}
IN_FRAME = {
    "the declared rate above the floor": lambda x, t: (
        x.is_active(t) and x.crediting_rate(t) == x.decl_rate() > x.min_guar_rate(t)),
    "the floor above the declared rate": lambda x, t: (
        x.is_active(t) and x.crediting_rate(t) == x.min_guar_rate(t) > x.decl_rate()),
    "a floor step": lambda x, t: (
        t > x.t_entry() and x.is_active(t)
        and x.min_guar_rate(t) != x.min_guar_rate(t - 1)),
    "the guarantee weighting a payment": lambda x, t: (
        x.shape() == "life" and x.is_active(t) and _guaranteed(x, t)
        and x.payment_factor(t) == 1.0 > x.lives_if(t + 1)),
    "survival weighting a payment": lambda x, t: (
        x.shape() == "life" and x.is_active(t) and not _guaranteed(x, t)
        and x.payment_factor(t) == x.lives_if(t + 1) > 0.0),
    "the obligation at the guarantee": lambda x, t: (
        x.shape() == "life" and x.is_active(t)
        and x.obligation_if(t) == 1.0 > x.lives_if(t)),
    "the obligation at survival": lambda x, t: (
        x.shape() == "life" and x.is_active(t)
        and x.duration_mth(t) >= x.annuity_term_mths()
        and x.obligation_if(t) == x.lives_if(t)),
    "the guarantee's dead exiting at once": lambda x, t: (
        x.shape() == "life" and x.is_active(t)
        and x.duration_mth(t) == x.annuity_term_mths() - 1 and x.pols_exit(t) > 0.0),
    "a death exiting past the guarantee": lambda x, t: (
        x.shape() == "life" and x.duration_mth(t) >= x.annuity_term_mths()
        and x.pols_exit(t) > 0.0),
    "a fund below 0": lambda x, t: x.is_active(t) and x.av_pp(t) < 0.0,
    "the surrender value at the fund": lambda x, t: (
        x.shape() != "life" and x.is_active(t) and x.cv_pp(t) == x.av_pp(t) > 0.0),
    "the surrender value nil on the life shape": lambda x, t: (
        x.shape() == "life" and x.is_active(t) and x.cv_pp(t) == 0.0),
    "a surrender": lambda x, t: x.pols_lapse(t) > 0.0,
    "the final year's surrender suppressed": lambda x, t: (
        x.shape() != "life" and x.is_active(t)
        and float(x.model_point()["lapse_rate"]) > 0.0
        and x.duration_mth(t) >= x.end_mth() - 12 and x.lapse_rate(t) == 0.0),
    "a death benefit": lambda x, t: x.claims(t, _code(x, "DEATH")) > 0.0,
    "a 만기보험금": lambda x, t: x.claims(t, _code(x, "MATURITY")) > 0.0,
    "the retention as designed": lambda x, t: (
        x.shape() == "inheritance" and x.retention_basis() == "as_designed"
        and x.retention_pp(t) != 0.0),
    "the fund as ordered": lambda x, t: (
        x.shape() == "inheritance" and x.retention_basis() == "as_ordered"
        and x.is_active(t) and x.av_pp(t + 1) == x.av_pp(t)),
    "the certain annuity re-struck": lambda x, t: (
        x.shape() == "certain" and t > x.t_entry() and x.is_active(t)
        and x.annuity_pp(t) != x.annuity_pp(t - 1)),
    "the limiting age's year": lambda x, t: x.is_active(t) and x.mort_rate(t) == 1.0,
    "a single premium": lambda x, t: x.premiums(t) > 0.0,
    "a life annuity struck at inception": lambda x, t: (
        x.shape() == "life" and x.duration_mth_init() <= 0 and t == x.t_entry()
        and x.annuity_pp(t) == x.av_pp_issue() / x.annuity_factor()),
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t) for t in frame)}


def _settle(records, case, model, key):
    """Record what the rules and the core grid's reach need of a row, and release it.

    ``case`` is the row's (row_kind, S point, source_mth) and ``key`` its registry key in
    ``model``, the splice's SEC model.  A T2 or T3 case calls this once it has compared
    the row, whatever the comparison found, so the row is released either way.  The record
    is :func:`_rule_breaches`'s, with the row's :func:`_branches`, and a row that raises is
    recorded as raising, which the rules test reports.
    """
    try:
        proj = projection(model, key)
        record = _rule_breaches(proj)
        record["branches"] = _branches(proj)
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {"negative": [], "early": [], "ahead": [], "raised": [],
                  "branches": set(), "failed": _raised(err)}
    finally:
        _release(model, key)
    records[case] = record
    return record


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    if case not in records:
        sec = spliced[1]
        _settle(records, case, sec, _row_key(sec, *case))
    return records[case]


# ---------------------------------------------------------------------------
# Helpers of the every-state test, which TestTheSplice holds


def _every_state_months(end, guarantee):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary; each anniversary and the month before it,
    on which the floor, the attained age and the policy year turn; the floor's steps and
    the months either side of them, 59 to 61 and 119 to 121; on the life shape the
    guarantee's last month, its end and the month after it, ``guarantee - 1`` to
    ``guarantee + 1``, between which ``Data``'s rule of a contract owing a payment turns;
    and the last 13 months of the frame, the final policy year and the limiting age's
    among them.  With ``KRLIB_SEC_FULL=1``, every month.  Each after the twin's month, 0,
    and before ``end``.
    """
    if SEC_FULL:
        return list(range(1, end))
    months = {*range(1, 14), 59, 60, 61, 119, 120, 121, *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a))}
    if guarantee:
        months |= {guarantee - 1, guarantee, guarantee + 1}
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        p = projection(s, key)
        guarantee = 12 * p.annuity_term() if p.shape() == "life" else None
        found += [(point_id, d) for d in _every_state_months(p.proj_len(), guarantee)]
    return found


def _restated(root, s, states, edits=None):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory whose
    assumption tables are changed by ``edits``, as ``s``'s are: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    return _sec_inputs(root, table, edits), table


# The second set of inputs the every-state test reads: two the module itself accepts and
# projects with every check True, on which Immediate_KR_S reaches contracts that owe nothing
# after some month (KRLIB-SEC-PLAN.md §6.10, Data's rule 15): S point 9, the certain shape,
# at a surrender rate of 1, the edges test's, every contract surrendered in its first month;
# and the mortality table with the male rate at 100 set to 1, TABLE_EDGES's, every male
# annuitant dead by attained age 101.  OWING_NOTHING names, by S policy, each point whose
# rows Data refuses there, and why: an extract carries no contract that has ended.
OWING_EDITS = {MORT: lambda t: t.assign(mort_rate=t["mort_rate"].where(
    ~((t["sex"] == "M") & (t["age"] == 100)), 1.0))}
OWING_NOTHING = {
    "IA-000001": "the anchor, dead from month 492, at 101, past its ten-year guarantee",
    "IA-000003": "the 20-year guarantee, dead from month 492, past it",
    "IA-000004": "the life shape from 45, dead from month 672, at 101",
    "IA-000009": "the certain shape at a surrender rate of 1, surrendered from month 1",
}


def _owes_nothing(row):
    """Whether a generated row is a contract in payment owing nothing after the valuation
    date, as rule 15 defines it: on the life shape its annuitant dead past the guarantee,
    on the inheritance shape dead or surrendered, on the certain shape surrendered."""
    if row["duration_mth"] <= 0:
        return False
    if row["shape"] == "life":
        return (row["lives_if_init"] == 0.0
                and row["duration_mth"] >= 12 * row["annuity_term"])
    if row["shape"] == "inheritance":
        return row["lives_if_init"] == 0.0 or row["surr_if_init"] == 0.0
    return row["surr_if_init"] == 0.0


def _refused_in_force(folder):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``: ``Data``'s
    refusal, or each row's ``proj_len()``'s, each by the line that names it.  Each row is
    released once asked (:func:`_release`)."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        try:
            model.Data.model_point_table()
        except Exception as err:                # reported, with the rows' states
            return [f"Data: {_raised(err)}"]
        refused = []
        for key in point_keys(model):
            try:
                projection(model, key).proj_len()
            except Exception as err:            # reported, so every row is asked
                refused.append(_raised(err))
            _release(model, key)
        return refused
    finally:
        _release_all(model)
        model.close()


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at both timings and ``claims`` at
    each kind of :data:`KINDS`, in every month before inception and at ``t =
    proj_len()``, the frame's closing time, which the roll-forward and the maturity read,
    against :data:`OUTSIDE_COVER`; the cells on the books, :data:`ON_THE_BOOKS`, 0.0
    before inception and a number at ``t = proj_len()``, the state the frame closes on.
    Then whether any of :data:`IN_COVER_ONLY` was evaluated at a month outside cover on the
    way, which only a fresh ItemSpace can say.  A cell that raises is reported as a fault
    too, so the scan goes on.
    """
    faults = []

    def ask(name, args, want):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # reported, so the scan goes on
            faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return None
        if want is not None and (got != want or type(got) is not type(want)):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")
        return got

    end = p.proj_len()
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        for name, args, want in calls:
            ask(name, args, want)
    for t in range(p.t_entry()):
        for name in ON_THE_BOOKS:
            ask(name, (t,), 0.0)
    for name in ON_THE_BOOKS:
        value = ask(name, (end,), None)
        if value is not None and not (type(value) is float and math.isfinite(value)):
            faults.append(f"{where}: {name}({end}) = {value!r}, not a number")
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed as it ends (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, every state S reaches, the guards on its future rows, the block and
    the core's reach."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records,
                                                          kind, s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column the SEC
        row did not carry, or carried from the wrong instant, would make SEC part from S
        here, and nowhere else, because on a point bought at ``t = 0`` the two clocks
        coincide and the opening state is the state at inception.  For the same reason it
        is the test that catches a policy month passed as ``t`` (R1a): a floor, an attained
        age, a guarantee or a final year read on the valuation clock.  The frame comparisons
        read SEC row ``t`` against S row ``t + d`` in every column of ``result_cf`` and
        every column of ``result_pols`` both reports hold, and fail frames that end apart.
        The cell comparison then evaluates every cell of S's but :data:`SPLICE_EXEMPT`, at
        every argument S cached inside its own frame from month ``d`` on, moved onto SEC's
        clock: the survival, the persistency, the fund, the annuity, the retention and the
        claims of each kind among them.  Each compares to 1e-9 relative with no absolute
        floor, but the residuals, which keep a floor of their own (:func:`_compare`).  An S
        cell this model lacked would fail it.

        The row is then recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
            assert sec_proj.av_pp(0) == pytest.approx(s_proj.av_pp(month), rel=1e-9,
                                                      abs=0.0)
        finally:
            del sec_proj
            _settle(splice_records, (kind, s_point, month), sec, key)

    # ---------------------------------------------------------------------------
    # T3 -- future new business

    @pytest.mark.parametrize(
        "s_point, k",
        [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
         for case in FUTURES])
    def test_future_new_business_is_the_s_projection_k_months_on(self, spliced,
                                                                 splice_records, s_point,
                                                                 k):
        """Bought k months after the valuation date, the point is S's projection k months
        on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of the frame, in
        ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of
        S's but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own
        frame, moved ``k`` later, the strike at inception and its basis identity among
        them.  Each compares as the splice compares (:func:`_compare`).  Before inception
        every column of ``result_cf`` and ``result_pols`` is an exact zero, and the
        contracts arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        rate or read keyed by an attained age or a policy year has been evaluated at a month
        before inception.  A recursion based at ``t == 0`` rather than at ``t_entry()``, or
        a decrement that evaluates its rate before asking whether the month is in cover,
        still gives the right numbers.  This is the only test that sees the first, and the
        guard test sees the second too.  The rows before inception are asserted present
        before they are asserted zero, in both reports: a frame that opened at inception
        would have none, and its zeros would hold of nothing.
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, "future", s_point, -k)
        sec_proj = projection(sec, key)
        try:
            df, pols = sec_proj.result_cf(), sec_proj.result_pols()
            assert _compare(s_proj, sec_proj, -k, FUTURE_EXEMPT) == []
            for report, frame in (("result_cf", df), ("result_pols", pols)):
                assert list(frame.index[:k]) == list(range(k)), report
                assert (frame.loc[:k - 1] == 0.0).all().all(), report
            assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == 1.0
            early = {name: sorted(args[0] for args in _cached_args(sec_proj.cells[name])
                                  if args[0] < k)
                     for name in DECREMENT_RATES}
            assert not any(early.values()), f"rates evaluated before inception: {early}"
        finally:
            del sec_proj
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point bought at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in payment at every month T2 names, the variants among
        them, and points bought later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in payment past it, and so does a pricing recursion keyed by
          the policy month read from a month of the valuation clock.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point bought later a recursion
          based at ``t == 0`` reads the zeros before inception, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised, but :data:`ADMITTED_RAISES`: the annuity
          factor, ``Immediate_KR_S``'s, defined on the life shape alone and asked off it by
          the sweep alone, raising S's own message.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``KRLIB_SEC_FULL=1``.  The
        new-business twins in the splice's table are no case's, and are left out: on them
        the clocks coincide, and T1 compares them with S cell by cell.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        negative, early, ahead, raised, failed = [], [], [], [], []
        for case in cases:
            record, where = _record_of(spliced, splice_records, case), _case_id(*case)
            negative += [f"{where}: {call}" for call in record["negative"]]
            early += [f"{where}: {read}" for read in record["early"]]
            ahead += [f"{where}: {read}" for read in record["ahead"]]
            raised += [f"{where}: {call}" for call in record["raised"]]
            if record["failed"]:
                failed.append(f"{where}: {record['failed']}")
        assert cases, f"the {grid} grid has no rows"
        assert not failed, f"rows that raised: {failed[:10]}"
        assert not raised, f"calls the full sweep found raising: {raised[:10]}"
        assert not negative, f"called before the valuation date: {negative[:10]}"
        assert not early, f"read before inception from the books: {early[:10]}"
        assert not ahead, f"read beyond t + 1: {ahead[:10]}"

    def test_no_call_of_the_pricing_at_inception_reads_the_valuation_clock(self, spliced):
        """The pricing at inception, keyed by the policy month, reads no cell keyed by
        ``t`` (USLIB-SEC-PLAN.md §5.2, T2, precised at M4; KRLIB-SEC-PLAN.md §6.10).

        ``Immediate_KR_S`` priced its annuity, discounted its retention and stated its
        basis identity with cells keyed by ``t``, which on its frame are policy months; here
        each is keyed by the policy month or the policy year from inception
        (:data:`INCEPTION_CELLS`), so that the strike is the same at whatever month of the
        valuation clock its inception falls, and a contract in payment never asks it.  On
        the twins of the anchor and of point 4, the longest life frame, the anchor bought a
        month on and the inheritance shape bought 13 months on, each made afresh, every
        call of those cells the reports and the checks made, and every call it made in
        turn, is keyed by no ``t``: modelx's dependency graph is walked from each to its
        foot.  So a strike read off the projection's survival, or a discount read off its
        crediting path, fails, though on a twin the two coincide.
        """
        sec = spliced[1]
        found, asked = [], set()
        for case in (("twin", 1, 0), ("twin", 4, 0), ("future", 1, -1),
                     ("future", 6, -13)):
            key = _row_key(sec, *case)
            if key in sec.Projection.itemspaces:
                _release(sec, key)
            try:
                proj = projection(sec, key)
                sweep(proj)
                seen, todo = set(), []
                for name in INCEPTION_CELLS:
                    cells = proj.cells[name]
                    todo += [(cells, args) for args in _cached_args(cells)]
                    if _cached_args(cells):
                        asked.add(name)
                while todo:
                    cells, args = todo.pop()
                    if (cells.fullname, args) in seen:
                        continue
                    seen.add((cells.fullname, args))
                    for node in cells.preds(*args):
                        params = getattr(node.obj, "parameters", None) or ()
                        if "t" in params:
                            found.append(f"{_case_id(*case)}: {cells.name}{args} -> "
                                         f"{node.obj.name}{node.args}")
                        else:
                            todo.append((node.obj, tuple(node.args)))
                del proj
            finally:
                _release(sec, key)
        assert {"annuity_factor", "pricing_factor", "lives_if_pm", "disc_factor",
                "retention_shortfall_pp"} <= asked, sorted(asked)
        assert not found, f"the pricing reads the valuation clock: {found[:10]}"

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Immediate_KR_S`` reaches is a valid opening state, but a contract
        owing nothing, which is set aside by name (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a contract in
        payment can be, so they must accept each state the S model reaches: a rule
        exercised only on the rows the other tests choose could refuse a state S reaches
        elsewhere (D6).  So each point of S is restated in force by the generator at the
        edges of its windows, or with ``KRLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside the twins, which ``Data``
        reads, and no row's ``proj_len()`` refuses (USLIB-SEC-PLAN.md §5.2, T5, precised at
        M10), on each set of inputs that reaches states the other does not
        (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M13 and M18*: the sets reach the
        assumption tables as well as the points):

        * the splice's, S's ten points and the ten variants on the shipped tables, which
          reach the certain shape on the floor, a survival below 1 at the guarantee's end
          on a female life, a fund that stands under a stepping floor, the life fund below
          0 and the certain shape's fund a rounding below 0 in its last month, none
          refused;
        * :data:`OWING_EDITS`' and point 9's surrender rate of 1, each an input the module
          accepts and projects, on which S reaches contracts that owe nothing after the
          valuation date, every annuitant dead past the guarantee or every contract
          surrendered.  ``Data``'s rule 15 refuses those rows, rightly, an extract carrying
          no contract that has ended, with its message naming each, and the points they
          come from are exactly :data:`OWING_NOTHING`'s; without them the table reads, and
          no row's ``proj_len()`` refuses it.

        ``Immediate_KR_SEC`` refuses no other state ``Immediate_KR_S`` reaches.
        """
        s = spliced[0]
        reached = _states(s)
        folder, rows = _restated(tmp_path / "every", s, reached)
        assert len(rows) == len(s.Data.model_point_table()) + len(reached)
        refused = _refused_in_force(folder)
        assert not refused, f"{len(refused)} refused, first: {refused[:5]}"
        derived = rows[rows["row_kind"] == "derived"]
        assert (derived["av_pp_init"] < 0.0).any()
        assert (derived["lives_if_init"] < 1.0).any()
        assert (derived["surr_if_init"] < 1.0).any()

        nine = _s_table().index[_s_table()["policy_id"] == "IA-000009"]
        owing = mx.read_model(temp_inputs(
            tmp_path / "owing_s", model_path(TWIN),
            model_points=_set("lapse_rate", nine, 1.0)(_s_table()), edits=OWING_EDITS),
            name=_name("owing_s"))
        try:
            folder, rows = _restated(tmp_path / "owing", owing, _states(owing), OWING_EDITS)
        finally:
            _release_all(owing)
            owing.close()
        table = rows.set_index("point_id")
        gone = [label for label, row in table.iterrows() if _owes_nothing(row)]
        assert set(table.loc[gone, "source_policy_id"]) == set(OWING_NOTHING), gone[:5]
        refused = _refused_in_force(folder)
        assert refused == [f"Data: ValueError: {_owing(gone).format(file=TABLE)}"], (
            refused[:1])
        kept = _sec_inputs(tmp_path / "kept", table.drop(index=gone), OWING_EDITS)
        refused = _refused_in_force(kept)
        assert not refused, f"{len(refused)} refused, first: {refused[:5]}"

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the committed points and the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before inception and at the frame's
        closing time, ``t = proj_len()``, which the roll-forward and the maturity read, on a
        model that evaluates nothing else; the cells on the books are 0.0 before inception
        and a number at the closing time.  So afterwards none of :data:`IN_COVER_ONLY` may
        hold a value from outside cover: ``is_active``'s docstring promises that outside
        cover no cell reads a rate, a band or an attained age the contract does not have.

        The committed table's points bought after the valuation date are three, one of each
        shape, so the same scan runs on the splice's future rows, the core's or, with
        ``KRLIB_SEC_FULL=1``, all of them.  Each row is made afresh first and released
        after.

        Several of these guards change no number the frame shows: once the count is zero
        outside cover, every cash flow is too, and an unguarded value multiplies a zero
        count.  They are held here because they are what the docstrings promise a caller,
        and because the C step needs them: a table read at an age or a policy year the
        contract does not have would wrap round in a compiled model rather than fail
        (USLIB-SEC-PLAN.md F4, R1).
        """
        faults = []
        model = mx.read_model(model_path(SEC), name=_name("cover"))
        try:
            table = model.Data.model_point_table()
            for key, point_id in zip(point_keys(model), table.index):
                faults += _outside_cover_faults(projection(model, key), f"point {point_id}")
                _release(model, key)
        finally:
            _release_all(model)
            model.close()
        sec = spliced[1]
        futures = _selected(FUTURES, CORE_FUTURES)
        for s_point, k in futures:
            key = _row_key(sec, "future", s_point, -k)
            if key in sec.Projection.itemspaces:
                _release(sec, key)
            try:
                faults += _outside_cover_faults(projection(sec, key),
                                                _case_id("future", s_point, -k))
            finally:
                _release(sec, key)
        assert futures and not faults, (
            f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))

    # ---------------------------------------------------------------------------
    # The block

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 1's twin, the point restated at month 12 and the point bought 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..623 and equal S's frame
        added to itself moved 12 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
        """
        s, sec = spliced
        cases = (("derived", 1, 12), ("future", 1, -12))
        keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
        assert len(keys) == 2, "the block's rows are the core's"
        twin = _row_key(sec, "twin", 1, 0)
        try:
            frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
        finally:
            for key in (twin, *keys):
                _release(sec, key)
        block = pd.concat(frames).groupby(level="t").sum()
        sdf = _swept(s, 1).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 12).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(624))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: each shape, both
        sexes, both crediting bases, both retention bases, the certain shape with and
        without surrender, the youngest and the oldest issue age, a guarantee ending with
        the frame and the oldest attained age; and each kind of valuation month: the second
        month, an anniversary and a month off one, the guarantee's last month, its end and a
        month inside it, the floor's first step and a month past its second, the final
        policy year's first month, the limiting age's year and five months into it, and the
        frame's last month.  And of some core future case: bought off the valuation
        anniversaries and on them, more than a year on, at the horizon, and each shape.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use and each kind of state at the valuation date, and every branch and both sides of
        every ``max`` the full grid reaches.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        def guarantee(p):
            return 12 * int(at(p, "annuity_term")) if at(p, "shape") == "life" else None

        def oldest(p):
            return int(at(p, "age_at_entry")) + COVER[p] // 12 - 1

        splices = {
            **{f"the {s} shape": (lambda k, p, d, s=s: at(p, "shape") == s)
               for s in ("life", "inheritance", "certain")},
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {b} basis": (lambda k, p, d, b=b: at(p, "crediting_basis") == b)
               for b in ("decl_2017", "min_guar")},
            **{f"the retention {r}": (lambda k, p, d, r=r: at(p, "shape") == "inheritance"
                                      and at(p, "retention_basis") == r)
               for r in ("as_designed", "as_ordered")},
            "the certain shape with surrender": lambda k, p, d: (
                at(p, "shape") == "certain" and at(p, "lapse_rate") > 0),
            "the certain shape without surrender": lambda k, p, d: (
                at(p, "shape") == "certain" and at(p, "lapse_rate") == 0),
            "the youngest issue age": lambda k, p, d: int(at(p, "age_at_entry")) == 45,
            "the oldest issue age": lambda k, p, d: int(at(p, "age_at_entry")) == 80,
            "a guarantee ending with the frame": lambda k, p, d: (
                guarantee(p) == COVER[p]),
            "the oldest attained age": lambda k, p, d: oldest(p) == OMEGA,
            "in the second month": lambda k, p, d: d == 1,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "off an anniversary": lambda k, p, d: d % 12 not in (0, 11),
            "inside the guarantee": lambda k, p, d: (
                guarantee(p) is not None and 0 < d < guarantee(p) - 1),
            "in the guarantee's last month": lambda k, p, d: (
                guarantee(p) is not None and d == guarantee(p) - 1),
            "at the guarantee's end": lambda k, p, d: (
                guarantee(p) is not None and d == guarantee(p)),
            "at the floor's first step": lambda k, p, d: d == 60,
            "a month past the floor's second step": lambda k, p, d: d == 121,
            "in the final policy year's first month": lambda k, p, d: (
                at(p, "shape") != "life" and d == COVER[p] - 12),
            "in the limiting age's year": lambda k, p, d: (
                at(p, "shape") == "life"
                and d == 12 * (OMEGA - int(at(p, "age_at_entry")))),
            "five months into it": lambda k, p, d: (
                at(p, "shape") == "life"
                and d == 12 * (OMEGA - int(at(p, "age_at_entry"))) + 5),
            "in the frame's last month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "bought off the anniversaries": lambda p, k: k % 12 != 0,
            "bought on them": lambda p, k: k % 12 == 0,
            "bought more than a year on": lambda p, k: k > 12,
            "bought at the horizon": lambda p, k: k == 120,
            **{f"the {s} shape": (lambda p, k, s=s: at(p, "shape") == s)
               for s in ("life", "inheritance", "certain")},
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [what for what, holds in futures.items()
                    if not any(holds(*case) for case in CORE_FUTURES)]
        assert not missing, f"no core case reaches: {missing}"

        reached = set()
        for case in sorted(CORE_GRID):
            reached |= _record_of(spliced, splice_records, case)["branches"]
        missing = [what for what in (*AT_VALUATION, *IN_FRAME) if what not in reached]
        assert not missing, f"no core row reaches: {missing}"
        if SEC_FULL:
            beyond = set()
            for case in GRID:
                if case not in CORE_GRID:
                    beyond |= _record_of(spliced, splice_records, case)["branches"]
            assert beyond <= reached, (
                f"the full grid alone reaches: {sorted(beyond - reached)}")

    # ---------------------------------------------------------------------------
    # C4 on the splice grid (the compiled section, after the fingerprint, holds the rest)

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_immediate_c4_also`, a code is simply not compared.  So the cells of a code
        are read from the model, each of a month and one more parameter, a timing or a kind
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the
        splice grid this run selects, the twins, the rows restated in payment and the
        future rows among them, each such cell is asked every code in the caches' one inner
        width, 0 to 2, in the row's first month on the books, and the codes it takes are
        those it does not refuse, ``invalid timing`` or ``Immediate_KR_S``'s ``unknown
        claim kind`` (:func:`_codes_taken`): the count's two timings, whose 2, inside the
        width, the cell refuses, and the claims' three kinds.  :data:`CODED` must name
        exactly the codes each takes, by the model's own References, row by row.  Then
        :func:`_immediate_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time: it must ask each cell of a code at every code the
        cell takes on the row, in every month of the frame and the month after it, and no
        other, so that a code left out on one kind of row fails here, where a union over
        the rows would pass it.  And it must be the spec's ``c4_also``, which the
        conventions' C4 on the committed points passes (``kr_sec_support.spec_c4_also``).
        Needs no compiler.
        """
        width, found, rows = _inner_width(), [], 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            for name, model in (("committed", fresh), ("spliced", spliced[1])):
                labels = model.Data.model_point_table().index
                for key, label in zip(point_keys(model), labels):
                    p = projection(model, key)
                    where = f"{name} row {label}"
                    taken, lines = _codes_taken(p, width)
                    found += [f"{where}: {line}" for line in lines]
                    named = {cell: {_code(p, n) for n in names}
                             for cell, names in CODED.items()}
                    if named != taken:
                        found.append(f"{where}: the cells of a code take {taken} in "
                                     f"modelx, CODED names {named}")
                    stand_in = _Asked(p)
                    _immediate_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes}
                            for cell, codes in taken.items()}
                    if stand_in.asked != want:
                        apart = {cell: sorted(stand_in.asked.get(cell, set())
                                              ^ want.get(cell, set()))[:4]
                                 for cell in {*want, *stand_in.asked}
                                 if stand_in.asked.get(cell) != want.get(cell)}
                        found.append(f"{where}: asked or missed {apart}")
                    rows += 1
                    del p
                    if name != "committed":
                        _release(model, key)
        finally:
            _release_all(fresh)
            fresh.close()
        assert rows > len(_committed()) and not found, (rows, found[:10])
        assert SPEC.c4_also is _immediate_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, spliced, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the splice grid's rows, S's points and its variants as twins, restated in
        payment at T2's months and bought later, every shape on both crediting bases, the
        guarantee's end, the limiting age's year, the final policy year and the maturity
        among them.  The grid is the one this run's ``spliced`` selects, the core by
        default and the full grid under ``KRLIB_SEC_FULL=1``, and the test carries no
        ``sec_full`` mark, since a skipped compile test fails the cython_kr job.  The
        grid's SEC table goes beside the build :data:`C4_CHUNK` rows at a time, modelx
        sweeps every point fully, and the compiled model must agree at every argument
        modelx caches, identically on x86-64 and to 1e-12 relative elsewhere, with every
        raise and every ``Data`` array (``kr_sec_support.compiled_mismatches``).  Each
        chunk counts its rows, so that a chunk read short fails.
        """
        build = sec_build(SEC)
        folder = spliced[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        found, counted = [], 0
        for start in range(0, len(table), C4_CHUNK):
            chunk = table.iloc[start:start + C4_CHUNK]
            counted += len(chunk)
            case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk)
            found += [f"rows {start} on: {line}" for line in compiled_mismatches(
                build, case, also=_immediate_c4_also)]
        assert counted == len(table) > len(_committed()), counted
        assert not found, _mismatch_lines(found)


# ---------------------------------------------------------------------------
# D3's closed-form clock, R2's forward recursions and D5's chains


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate it
      at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``,
      and the pricing at inception in ascending policy months.  A forward recursion,
      through ``t - 1``, finds the month before already cached and stays shallow.  A
      backward recursion over the frame, through ``t + 1``, keeps every step within the
      look-ahead but opens a chain as long as the frame, which a compiled model would run
      on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates and
# Data's first reads of its tables.  Measured at M15 on a model just read, at the longest
# frame of each shape, bought now or 120 months on, proj_len() asked first, as the test
# asks it: a cold net_cf in the last month runs 7 cells beyond its chain on the life shape,
# 798 deep, and 11 on the other two, 370 deep; the survival's head alone 5, the
# persistency's 4 and the fund's 8.  On a model asked nothing, proj_len() not either, the
# persistency's runs 6 beyond, the frame's own cells met at the chain's foot (M15's
# review).  Term's 16, as for uslib's, uklib's and jplib's Term (USLIB-SEC-PLAN.md D5),
# holds them.  Any chain of two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest frames (product-spec.md, held by proj_len() and Data): the life
# shape bought at issue_age_min, 45, run to the limiting age, 110, 66 years, 792 months;
# and the inheritance and certain shapes for the longest term their menus write, 30 years,
# 360 months.
YOUNGEST, LONGEST_TERM = 45, 30

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: the annuitant's survival, the persistency and the fund,
# each one cell a month back to t_entry(), and net_cf over them, through the payment weight
# and the annuity.  The count is a closed form, and heads no chain.
CHAIN_HEADS = ("net_cf", "lives_if", "surr_if", "av_pp")


def _cold_depth(proj, cell, args):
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


def _longest_rows():
    """Each shape at its longest frame, bought now and 120 months on, and each row's frame
    and ``t_entry()``.

    S point 4's twin, the life shape from 45; S point 6's twin, the inheritance shape as
    designed, made 30 years from 45; and S point 9's twin, the certain shape with
    surrender, made 30 years from 45: each bought at the valuation date and 120 months on,
    the shipped ``future_horizon_mth``: frames of 792, 912, 360 and 480 months, whose
    chains stop at ``t_entry()``.  Returns ``(rows, frames)``.
    """
    committed = _committed()
    life, inherit, certain = (_label(committed, "twin", p, 0) for p in (4, 6, 9))
    top = committed.index.max()
    rows = committed.loc[[life, life, inherit, inherit, certain, certain]].set_axis(
        [life, top + 1, inherit, top + 2, certain, top + 3]).rename_axis("point_id")
    long_terms = [inherit, top + 2, certain, top + 3]
    rows = _set("age_at_entry", long_terms, YOUNGEST)(rows)
    rows = _set("annuity_term", long_terms, LONGEST_TERM)(rows)
    rows = _set("duration_mth", [top + 1, top + 2, top + 3], -120)(rows)
    life_mths, term_mths = 12 * (OMEGA - YOUNGEST + 1), 12 * LONGEST_TERM
    frames = ((life, life_mths, 0), (top + 1, life_mths + 120, 120),
              (inherit, term_mths, 0), (top + 2, term_mths + 120, 120),
              (certain, term_mths, 0), (top + 3, term_mths + 120, 120))
    return rows, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7): a fund read through the annuity it pays, or a survival through
    the payment weight, would be one.  On a model just read, nothing is cached, so
    modelx's stack trace counts how deep a call runs, against one cell a month back to
    ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last
    month of the frame, each on a read of its own, at the longest frame of each shape, 66
    years from issue age 45 on the life shape and 30 years on the other two, bought now and
    120 months on (:func:`_longest_rows`), each row's frame asserted first, as uslib's §7.5
    *Record — M5* and uklib's M1 ask.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found = []
    for label, months, entry in frames:
        for cell in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                last = p.proj_len() - 1
                depth, chain = _cold_depth(p, cell, (last,)), last - entry
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}({last}) cold runs {depth} cells "
                                 f"deep, where one cell a month back to its base {entry} "
                                 f"is {chain} and {CHAIN_OVERHEAD} more are allowed")
                del p
            finally:
                _release_all(fresh)
                fresh.close()
    assert not found, found


# The builtins that make text of what they are given, and the methods that make text of
# what they are called on, or join or format it (_text_faults), as uklib's have them
# (UKLIB-SEC-PLAN.md, M10).
TEXT_CALLS = frozenset({"str", "repr", "ascii", "format", "chr", "hex", "oct", "bin"})
TEXT_METHODS = frozenset({"format", "format_map", "join", "hex", "__str__", "__repr__",
                          "__format__", "__mod__", "__add__"})


def _is_text(node):
    """Whether ``node`` is text by its form: a string constant, an f-string, a call of
    :data:`TEXT_CALLS` or :data:`TEXT_METHODS`, or a ``+`` or ``%`` with text either
    side."""
    if isinstance(node, ast.Constant):
        return isinstance(node.value, str)
    if isinstance(node, ast.JoinedStr):
        return True
    if isinstance(node, ast.Call):
        func = node.func
        return ((isinstance(func, ast.Name) and func.id in TEXT_CALLS)
                or (isinstance(func, ast.Attribute) and func.attr in TEXT_METHODS))
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return _is_text(node.left) or _is_text(node.right)
    return False


def _text_faults(cells):
    """Each place ``cells``' formula builds text, or raises other than a constant, as
    ``(line, what)``.

    Every ``raise`` must call one exception on one string constant, ``raise
    ValueError("invalid timing")``, nothing else: a message built anywhere, at the raise
    or into a local before it, is code in the cell's frame.  And nothing else in the
    formula may build text, the docstring and those constants apart: no f-string, no other
    string constant, no call of :data:`TEXT_CALLS` or :data:`TEXT_METHODS` and no name of
    the first, and no ``+`` or ``%`` with text either side (:func:`_is_text`).  A ``%``
    or ``+`` on numbers, ``duration_mth(t) % 12``, builds none.  This is uklib's form whole
    (UKLIB-SEC-PLAN.md, M10): at stage E this model's timings and kinds were strings, which
    its cells compared, and the half that refuses every other string constant waited for
    the C step, which made them int codes (JPLIB-SEC-PLAN.md §4, *Settled by Term's E
    step*; KRLIB-SEC-PLAN.md §6.10, *Record — M15*, *Carried*).
    """
    func = ast.parse(cells.formula.source).body[0]
    body = func.body
    doc = (body[0].value if body and isinstance(body[0], ast.Expr)
           and isinstance(body[0].value, ast.Constant)
           and isinstance(body[0].value.value, str)
           else None)
    raised, faults = set(), []
    for node in ast.walk(func):
        if isinstance(node, ast.Raise):
            exc = node.exc
            if (isinstance(exc, ast.Call) and not exc.keywords and len(exc.args) == 1
                    and isinstance(exc.args[0], ast.Constant)
                    and isinstance(exc.args[0].value, str)):
                raised.add(exc.args[0])
            else:
                faults.append((node.lineno, "raises other than one string constant"))
    for node in ast.walk(func):
        if node is doc or node in raised:
            continue
        if isinstance(node, ast.JoinedStr):
            faults.append((node.lineno, "an f-string"))
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            faults.append((node.lineno, f"the text {node.value!r}"))
        elif isinstance(node, ast.Name) and node.id in TEXT_CALLS:
            faults.append((node.lineno, f"{node.id}, which makes text"))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in TEXT_METHODS):
            faults.append((node.lineno, f".{node.func.attr}(), which makes text"))
        elif (isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod))
                and (_is_text(node.left) or _is_text(node.right))):
            faults.append((node.lineno, "a + or % on text"))
    return sorted(set(faults))


def _deepest_stack(proj, cell, args):
    """The cells on modelx's stack where ``cell(*args)`` on ``proj`` runs deepest, from the
    call down, each by name."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, deepest = [], []
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            stack.append(re.search(r"\.(\w+)\(", text).group(1))
            if len(stack) > len(deepest):
                deepest = list(stack)
        else:
            stack.pop()
    return deepest


# The cells the chains recurse through, one a chain: the survival, the persistency and the
# fund.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"lives_if", "surr_if", "av_pp"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path):
    """No cell a cold call's deepest path holds more than once formats text
    (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §0 and UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, ``decl_rate`` and
    ``min_guar_rate_py``, which name a basis or a policy year the crediting table lacks,
    and ``mort_rate_at_age``, which names an age outside the table, each held once at a
    chain's foot.  On a model just read, at the longest frame of each shape, bought now
    (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold in the last month,
    under modelx's stack trace, and the cells on the stack at its deepest point are
    counted.  A cell held there twice or more is one a chain recurses through; none of them
    may format text anywhere in its formula, at a raise, in an error branch or into a
    local, nor raise other than one exception on one string constant
    (:func:`_text_faults`): the frame holds a message's code whether or not its branch
    runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the test would check less
    than it says.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found, checked = [], set()
    for label, months, entry in frames:
        if entry != 0:
            continue
        for cell in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                p = _point(fresh, label)
                last = months - 1
                stack = _deepest_stack(p, cell, (last,))
                assert len(stack) > last, (label, cell, len(stack))
                held = {name for name in stack if stack.count(name) > 1}
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}({last}): {name}, held "
                                     f"{stack.count(name)} times on the deepest path, "
                                     f"formats text: {faults}")
                del p
            finally:
                _release_all(fresh)
                fresh.close()
    assert CHAIN_CELLS <= checked, sorted(checked)
    assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.

# The exits each shape's pols_exit is, of the decrements result_pols shows: the certain
# shape's surrenders, the inheritance shape's deaths and surrenders, and the life shape's
# deaths past the guarantee; inside it nothing exits but in its last month, when the
# cohort dead inside it exits at once.
EXITS = {"certain": ("pols_lapse",), "inheritance": ("pols_death", "pols_lapse"),
         "life": ("pols_death",)}


def test_the_count_is_carried_and_the_obligations_roll_forward_through_their_exits(
        sec_model):
    """The count is carried unchanged; the obligations on it leave month t by its exits.

    On every committed point and at every ``t`` of its frame: the count weighting month
    ``t``, ``pols_if_at(t, BEF_DECR)``, is the count carried into ``t + 1``,
    ``pols_if_at(t + 1, BEF_NB)``, but in the frame's last month, from which nothing is
    carried: mortality and surrender decrement the probabilities per contract, never the
    count (``SPIA_US_SEC``'s chassis).  ``pols_if(t)`` is the obligation measure on that
    count, ``pols_if_at(t, BEF_DECR) * obligation_if(t)``, exactly, which the registry's
    ``obligation_pols_if`` stands for, and the obligations carried into ``t + 1``,
    ``pols_if_at(t, BEF_DECR) * obligation_if(t + 1)``, are ``pols_if(t)`` less the
    month's exits, ``pols_exit(t)``, to 1e-12 of the count.  ``pols_exit`` is the
    decrements :data:`EXITS` names, exactly, but on the life shape inside the guarantee,
    where it is 0 but in the guarantee's last month.  At ``t = proj_len()`` the count and
    ``pols_if`` are 0.0, the frame having ended.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the exits at ``t``, on the new business of ``t + 1`` times its opening obligation, 1,
    and row 0 opens from ``pols_if_init()`` times ``obligation_if(0)``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr = _code(p, "BEF_NB"), _code(p, "BEF_DECR")
        end, tol = p.proj_len(), 1e-12 * max(p.policy_count(), 1.0)
        for t in range(end):
            count = p.pols_if_at(t, bef_decr)
            assert p.pols_if(t) == count * p.obligation_if(t), (point_id, t)
            if p.t_entry() <= t < end - 1:
                assert p.pols_if_at(t + 1, bef_nb) == count, (point_id, t)
            assert p.pols_if(t) - p.pols_exit(t) == pytest.approx(
                count * p.obligation_if(t + 1), abs=tol), (point_id, t)
            if p.shape() == "life" and p.duration_mth(t) < p.annuity_term_mths():
                if p.duration_mth(t) < p.annuity_term_mths() - 1:
                    assert p.pols_exit(t) == 0.0, (point_id, t)
            else:
                assert p.pols_exit(t) == sum(p.cells[c](t) for c in EXITS[p.shape()]), (
                    point_id, t)
        assert p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end), point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(end))
        exits = pd.Series([p.pols_exit(t) for t in range(end)], index=pols.index)
        carried = (pols["pols_if"] - exits).shift(1)
        expected = (carried.fillna(p.pols_if_init() * p.obligation_if(0))
                    + pols["pols_new_biz"])
        assert ((pols["pols_if"] - expected).abs() <= tol).all(), point_id


# What T4 multiplies policy_count by: not a whole number, because a count of contracts need
# not be one, so that a flow which read the count as whole contracts would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf
# and its negation, the single premium less the outgo of the month of sale.
CANCELLING = frozenset({"net_cf", "liability_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_contract_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same
    per contract.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`,
    are each read.  On every point ``result_cf`` and the counts of ``result_pols`` are 2.5
    times the committed table's, element by element, to 1e-12 relative, :data:`CANCELLING`'s
    to 1e-12 of the column's largest magnitude: a scaled count is a computed float, which
    may come back from the CSV within two ulps (``kr_sec_support``'s module docstring).
    ``result_pols``'s probabilities, rate and amounts per contract are the committed
    table's exactly.  So is every other cell of :data:`COUNTED`, at every argument the
    sweep of the committed table's point cached: the count at each timing, the exits and
    the claims of each kind, which no report shows, among them, and the residuals, a
    rounding about 0 on that many contracts, each to its floor on the scaled point, one
    tenth of its check's tolerance there (:func:`_residual_floor`).
    And every cell outside :data:`COUNTED` (the survival, the persistency, the fund, the
    annuity, every rate, both clocks, the flags) agrees bit for bit at every argument that
    sweep cached.  So a flow that dropped the count, read it as whole contracts, or met it
    twice, as ``Immediate_KR_S``'s squared count does, which a table of counts of 1 hides
    from every comparison with S and a count doubled hides here, fails.

    The sweep is the reports' and the checks', and every counted cell of ``t`` over the
    frame, the claims of each kind among them, which the reports read through ``claims``.
    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    residuals = RESIDUALS & COUNTED
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if not _on_grid(grid, label):
                continue
            one, many = projection(base, key), projection(scaled, scaled_key)
            sweep(one)
            for name in counted:
                if tuple(one.cells[name].parameters) == ("t",):
                    for t in range(one.proj_len()):
                        one.cells[name](t)
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in PER_CONTRACT]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                per = [c for c in b.columns if c in PER_CONTRACT]
                assert d[per].equals(b[per]), (key, report)
            for name in counted:
                floor = _residual_floor(name, many) if name in residuals else 0.0
                keys = _cached_args(one.cells[name])
                wants = [COUNT_FACTOR * one.cells[name](*args) for args in keys]
                largest = max((abs(w) for w in wants), default=0.0)
                for args, want in zip(keys, wants):
                    got = many.cells[name](*args)
                    scale = largest if name in CANCELLING else abs(want)
                    assert abs(got - want) <= floor + 1e-12 * scale, (
                        key, name, args, got, want)
                    if want != 0.0 and name not in residuals:
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == []
            del one, many
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        for model in (scaled, base):
            _release_all(model)
            model.close()
    want = set(counted) - residuals
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


def _comment_above(name):
    """The comment right above this module's assignment of ``name``, its lines joined into
    one line."""
    lines = pathlib.Path(__file__).read_text(encoding="utf-8").splitlines()
    at = next(i for i, line in enumerate(lines) if line.startswith(f"{name} = "))
    block = []
    for line in reversed(lines[:at]):
        if not line.startswith("#"):
            break
        block.insert(0, line.lstrip("# "))
    return " ".join(block)


def _stub_residual():
    """A residual's formula, in place of its own, of no month: the Reference
    ``residual_stub``, read in the Space's namespace."""
    return residual_stub                                             # noqa: F821


def _stub_residual_of(t):
    """A residual's formula, in place of its own, of a month: ``residual_stub`` in every
    month."""
    return residual_stub                                             # noqa: F821


def test_each_residual_floor_sits_inside_its_checks_tolerance(sec_model, tmp_path):
    """Each residual's floor in a comparison is one tenth of its check's tolerance, or ten
    times its largest parting where that tenth lies less than ten times above it, and
    always below the tolerance (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*,
    taken for every residual at the review of M9 and refined at ``d1ee7aa``).

    The shipped tolerances are ``roll_fwd_tol`` 1e-10 and ``val_tol`` 1e-12, and each
    floor of :data:`RESIDUAL_FLOORS` a tenth of its own, so that a residual parting from
    S's by less than its check's bool can see is still compared; a floor at or above the
    tolerance would compare nothing the bool does not.  The fund's roll-forward parts from
    S's by up to 5.38e-14 of the premium on the full grid, the largest parting the comment
    on :data:`RESIDUAL_TOLERANCES` states, which this reads from it, as the sample's test
    reads its comment's need: a tenth of the fund's tolerance lies less than ten times
    above it, so its floor, :data:`PARTED_FLOORS`' 6e-13 and the figure the comment
    states, is ten times the parting rounded up to one significant figure, as the comment
    says, and lies below the tolerance.  A floor anywhere else between a tenth of the
    tolerance and the tolerance fails here.  On a point of one contract, every
    row a comparison with S reads, each residual's floor is that figure, times the single
    premium for a residual in money (:func:`_residual_floor`).  And each check is read at
    the edge of its own tolerance on the twin of S point 5, at 1.5bn and 2.5 contracts,
    the count T4 reads: its residual, replaced by a constant in every month, passes at
    0.99 of the tolerance :func:`_residual_floor` scales as the check does and fails at
    1.01 of it, so that a check scaling its tolerance otherwise, by the premium or by the
    count, fails here.
    """
    proj = sec_model.Projection
    assert (proj.roll_fwd_tol, proj.val_tol) == (1e-10, 1e-12)
    for ref, floor in RESIDUAL_FLOORS.items():
        assert floor == pytest.approx(getattr(proj, ref) / 10.0, rel=1e-15), ref
    comment = _comment_above("RESIDUAL_TOLERANCES")
    parted = re.search(r"the fund's, ([\d.]+e-\d+) of the premium", comment)
    figure = re.search(r"ten times that parting rounded up to one significant figure, "
                       r"([\d.]+e-\d+) of the premium", comment)
    assert parted and figure, comment
    parting = float(parted.group(1))
    tolerance = getattr(proj, RESIDUAL_TOLERANCES["check_av_roll_fwd_resid"])
    assert parting == 5.38e-14 and tolerance / 10.0 < 10.0 * parting, (parting, tolerance)
    exponent = math.floor(math.log10(10.0 * parting))
    ten = float(f"{math.ceil(round(10.0 * parting / 10.0 ** exponent, 9))}e{exponent}")
    assert PARTED_FLOORS == {"check_av_roll_fwd_resid": ten}, (PARTED_FLOORS, ten)
    assert float(figure.group(1)) == ten < tolerance, (figure.group(1), ten, tolerance)
    p = _row(sec_model, "twin", 5, 0)
    assert p.policy_count() == 1.0 and p.prem_pp() == 1.5e9
    want = {name: PARTED_FLOORS.get(name, RESIDUAL_FLOORS[ref])
            * (p.prem_pp() if name in MONEY_RESIDUALS else 1.0)
            for name, ref in RESIDUAL_TOLERANCES.items()}
    assert {name: _residual_floor(name, p) for name in RESIDUALS} == want
    assert RESIDUALS == {name for name in p.cells if name.endswith("_resid")}
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("floors"))
    try:
        space = model.Projection
        key = _row_key(model, "twin", 5, 0)
        assert projection(model, key).policy_count() == COUNT_FACTOR
        found = []
        for name in sorted(RESIDUALS):
            cells = space.cells[name]
            kept = cells.formula
            cells.formula = _stub_residual_of if cells.parameters else _stub_residual
            try:
                floor = _residual_floor(name, projection(model, key))
                tolerance = floor / PARTED_FLOORS.get(
                    name, RESIDUAL_FLOORS[RESIDUAL_TOLERANCES[name]]) * getattr(
                    space, RESIDUAL_TOLERANCES[name])
                for factor, passes in ((0.99, True), (1.01, False)):
                    space.residual_stub = factor * tolerance
                    got = projection(model, key).cells[name[:-len("_resid")]]()
                    if got is not passes:
                        found.append(f"{name} at {factor} of its tolerance {tolerance!r}: "
                                     f"its check is {got}")
            finally:
                cells.formula = kept
        assert not found, found
    finally:
        _release_all(model)
        model.close()


# The count the scaled-tolerance test projects every committed point at: a million
# contracts, at which each count check's residual passes its unscaled tolerance on some
# point of the core and of the rest, and the net cash flow's does where this machine's
# `pow` rounds as on the machines it was measured on (_pow_as_measured).
MANY = 1e6


def _pow_as_measured():
    """Whether this machine is one the net cash flow's residual at :data:`MANY` contracts
    was measured on: x86-64 Linux, whose C ``pow`` is glibc's, or x64 Windows, whose is the
    UCRT's.

    ``check_net_cf_resid`` subtracts the outgo, summed, from ``premiums``, and ``net_cf``
    subtracts it from ``premiums`` amount by amount, the same floats.  So in a month
    without a premium it is 0, round to nearest being symmetric, and in a premium month it
    is one ulp of the inflow or 0, as the outgo's last bits fall; and each outgo, an
    instalment, a death or a lapse, rests on a power: a rate made monthly, an annuity
    factor, a discount.  On these two machines it is one ulp, 156 times the unscaled
    tolerance, on two of :data:`CORE_POINTS` and on three more committed points; on
    ``macos-latest``'s arm64 it was 0 on both of the core's, every check closing
    (KRLIB-SEC-PLAN.md §7, *The run on the final tree*).  No other machine has run it.
    """
    import platform
    return (sys.platform, platform.machine().lower()) in {("linux", "x86_64"),
                                                          ("win32", "amd64")}


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_million_contracts(tmp_path, grid):
    """The count checks scale their tolerances with the contracts on the books, and close
    at 1e6.

    A residual that weighs the count is rounding on that many contracts, so
    ``check_pols_roll_fwd`` and ``check_payment_factor`` hold theirs to ``roll_fwd_tol``,
    1e-10, times ``max(policy_count(), 1)``, and ``check_net_cf`` to ``val_tol``, 1e-12,
    times the single premium times the same, where ``Immediate_KR_S``'s tolerances are
    absolute: at the counts the other tests use, one contract, the two are one.  So every
    committed point is projected from a copy where each counts :data:`MANY` contracts:
    every check closes on each, and on some point the largest residual of each count check
    exceeds its unscaled tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md
    §5.2, T4, precised at M10).  The net cash flow's residual is one ulp of a premium
    month's inflow or 0, as the platform's ``pow`` leaves the outgo's last bits
    (:func:`_pow_as_measured`): on every machine some premium month's inflow has an ulp
    past ``check_net_cf``'s unscaled tolerance, so that a residual there would fail it
    unscaled, and where the residual was measured it is past it on some point.  The
    checks of a per-contract probability or amount, the survival's, the fund's and the
    rest, keep ``Immediate_KR_S``'s tolerances, and close too.  The default run takes
    :data:`CORE_POINTS`, and the full grid the other committed points, each set showing
    every scaling at work.
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=MANY)),
                          name=_name("many"))
    past, inflows = set(), []
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            assert p.policy_count() == MANY
            unscaled = {"check_pols_roll_fwd_resid": p.roll_fwd_tol,
                        "check_payment_factor_resid": p.roll_fwd_tol,
                        "check_net_cf_resid": p.val_tol * p.prem_pp()}
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (point_id, check)
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol:
                    past.add(check)
            inflow = max(p.premiums(t) for t in range(p.proj_len()))
            if inflow > 0.0 and math.ulp(inflow) > unscaled["check_net_cf_resid"]:
                inflows.append(point_id)
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert inflows, ("no premium month's inflow at a million contracts has an ulp past "
                     "check_net_cf's unscaled tolerance")
    shown = {"check_pols_roll_fwd_resid", "check_payment_factor_resid"}
    if _pow_as_measured():
        shown.add("check_net_cf_resid")
    assert shown <= past, past


# The checks, each read by the tests that ask every check of a point.
CHECK_CELLS = ("check_net_cf", "check_pols_roll_fwd", "check_lives_roll_fwd",
               "check_av_roll_fwd", "check_av_terminal", "check_annuity_basis",
               "check_premium_split", "check_rate_level", "check_guarantee_certain",
               "check_payment_factor", "check_surr_value")


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another contract under the same label, as
# a bad extract would, so that the check must look at the labels and not at whole rows.
# The point_ids are the committed table's: 1 to 10 the twins of S's points, 1 to 5 the
# life shape, 6 to 8 the inheritance shape and 9 and 10 the certain shape; 11 to 15 the
# anchor in payment at 14, 119, 120, 330 and 611; 16, S point 3 at 240, at its 20-year
# guarantee's end; 17, female 80 at 360, entering the limiting age's year; 18 to 20 the
# inheritance shape as designed at 13, 108 and 119; 21, as ordered at 60; 22 and 23 the
# female inheritance shape on the floor at 60 and 121; 24 and 25 the certain shape at 60
# and 119; 26, the 30-year certain shape at 120; and 27 to 29 the life, inheritance and
# certain shapes bought 120, 13 and 13 months on.  A {file} in a message is the table's
# filename: every case is read by one model, from a file of its own (the malformed
# fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _count(points):
    return (f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
            f"{points}")


def _whole(column, points):
    return f"{{file}}: {column} must be a whole number; it is not at point_id {points}"


def _below(column, points):
    return f"{{file}}: {column} must be below 2**53 in size; it is not at point_id {points}"


def _premium(points):
    return f"{{file}}: prem_pp must be a number above 0; it is not at point_id {points}"


def _menu(shape, points):
    terms = {"certain": "5, 10, 15, 20 or 30 years",
             "inheritance": "10, 15, 20 or 30 years", "life": "5 years or more"}[shape]
    return (f"{{file}}: annuity_term must be {terms} on the {shape} shape; it is not at "
            f"point_id {points}")


def _lapse(points):
    return (f"{{file}}: lapse_rate must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _lapse_on_life(points):
    return (f"{{file}}: lapse_rate must be 0 on the life shape, which cannot be "
            f"surrendered; it is not at point_id {points}")


def _probability(column, points):
    return (f"{{file}}: {column} must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _kept_on_life(points):
    return (f"{{file}}: surr_if_init must be 1 on the life shape, which cannot be "
            f"surrendered; it is not at point_id {points}")


def _not_yet(points):
    return (f"{{file}}: lives_if_init and surr_if_init must be 1 on a contract not yet in "
            f"payment, duration_mth 0 or less, the state at inception; it is not at "
            f"point_id {points}")


def _owing(points):
    return (f"{{file}}: a contract in payment must owe a payment after the valuation date: "
            f"its annuitant alive, or on the life shape its guarantee running, and not "
            f"surrendered; it is not at point_id {points}")


def _fund(points):
    return (f"{{file}}: av_pp_init must be a finite number on a contract in payment; it is "
            f"not at point_id {points}")


def _fund_below(points):
    return (f"{{file}}: av_pp_init must be 0 or more, within a cent, on the inheritance "
            f"and certain shapes; it is not at point_id {points}")


def _fund_blank(points):
    return (f"{{file}}: av_pp_init must be blank on a contract not yet in payment, whose "
            f"fund opens at the issue value; it is not at point_id {points}")


def _struck(points):
    return (f"{{file}}: annuity_pp_init must be a number above 0 on a life contract in "
            f"payment, the annuity struck at commencement; it is not at point_id {points}")


def _struck_blank(points):
    return (f"{{file}}: annuity_pp_init must be blank but on a life contract in payment; "
            f"it is not at point_id {points}")


MALFORMED = [
    ("a negative count", _set("policy_count", [11], -0.1), _count([11])),
    ("a count one float below 0", _set("policy_count", [12], math.nextafter(0.0, -1.0)),
     _count([12])),
    ("a blank count", _set("policy_count", [12], float("nan")), _count([12])),
    ("two bad counts", _set("policy_count", [11, 13], -1.0), _count([11, 13])),
    ("a text count", _set("policy_count", [14], "abc"), _count([14])),
    ("an infinite count", _set("policy_count", [14], float("inf")), _count([14])),
    ("a fractional duration", _set("duration_mth", [11], 14.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [11]"),
    ("a blank duration", _set("duration_mth", [27], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [27]"),
    ("a text duration", _set("duration_mth", [12], "x119"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    # numpy casts a float past int64 to the least int64, a contract bought 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [11], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11, 13]"),
    ("bought beyond the horizon", _set("duration_mth", [27], -121),
     "{file}: duration_mth must be -120 or more, a contract bought at most 120 months "
     "after the valuation date; it is not at point_id [27]"),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "shape", "sex",
                     "age_at_entry", "prem_pp", "annuity_term", "retention_basis",
                     "crediting_basis", "lapse_rate")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="IA-009099")]),
     "{file}: point_id [11] appears more than once"),
    ("an unknown shape", _set("shape", [1], "both"),
     "{file}: shape must be life or inheritance or certain; it is not at point_id [1]"),
    ("a blank shape", _set("shape", [24], float("nan")),
     "{file}: shape must be life or inheritance or certain; it is not at point_id [24]"),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    # Immediate_KR_S reads the retention basis on the inheritance shape alone, so text on
    # another shape projected without a word.
    ("an unknown retention basis off the inheritance shape",
     _set("retention_basis", [9], "neither"),
     "{file}: retention_basis must be as_designed or as_ordered; it is not at point_id "
     "[9]"),
    ("an unknown retention basis", _set("retention_basis", [21], "as_agreed"),
     "{file}: retention_basis must be as_designed or as_ordered; it is not at point_id "
     "[21]"),
    ("a blank issue age", _set("age_at_entry", [1], float("nan")),
     _whole("age_at_entry", [1])),
    ("a fractional issue age", _set("age_at_entry", [2], 60.5),
     _whole("age_at_entry", [2])),
    ("a text issue age", _set("age_at_entry", [3], "x60"), _whole("age_at_entry", [3])),
    ("an infinite issue age", _set("age_at_entry", [5], float("inf")),
     _whole("age_at_entry", [5])),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age or a term of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("age_at_entry", [1], 1e19),
     _below("age_at_entry", [1])),
    ("an issue age of 2**53", _set("age_at_entry", [4], 2.0 ** 53),
     _below("age_at_entry", [4])),
    ("a blank term", _set("annuity_term", [6], float("nan")), _whole("annuity_term", [6])),
    ("a fractional term", _set("annuity_term", [9], 10.5), _whole("annuity_term", [9])),
    ("a term of 2**53 years", _set("annuity_term", [7], 2.0 ** 53),
     _below("annuity_term", [7])),
    ("a negative premium", _set("prem_pp", [1], -1.0), _premium([1])),
    ("a premium of 0", _set("prem_pp", [2], 0.0), _premium([2])),
    ("a text premium", _set("prem_pp", [9], "100m"), _premium([9])),
    ("an infinite premium", _set("prem_pp", [8], float("inf")), _premium([8])),
    ("a blank premium", _set("prem_pp", [3], float("nan")), _premium([3])),
    # The contract writes a 연금지급기간 of 5, 10, 15, 20 or 30 years on the certain shape,
    # a 보험기간 of 10, 15, 20 or 30 on the inheritance shape and a 보증지급기간 of 5 years
    # or more on the life shape (product-spec.md), menus Data holds as it holds a code.
    ("a certain term of 25 years", _set("annuity_term", [9], 25), _menu("certain", [9])),
    ("a certain term of 3 years", _set("annuity_term", [10], 3), _menu("certain", [10])),
    ("an inheritance term of 5 years", _set("annuity_term", [6], 5),
     _menu("inheritance", [6])),
    ("an inheritance term of 25 years", _set("annuity_term", [8], 25),
     _menu("inheritance", [8])),
    ("a guarantee of 4 years", _set("annuity_term", [1], 4), _menu("life", [1])),
    ("no guarantee", _set("annuity_term", [2], 0), _menu("life", [2])),
    ("a surrender rate one float below 0",
     _set("lapse_rate", [6], math.nextafter(0.0, -1.0)), _lapse([6])),
    ("a surrender rate one float past 1", _set("lapse_rate", [9], math.nextafter(1.0, 2.0)),
     _lapse([9])),
    ("a blank surrender rate", _set("lapse_rate", [7], float("nan")), _lapse([7])),
    ("a text surrender rate", _set("lapse_rate", [8], "2%"), _lapse([8])),
    ("an infinite surrender rate", _set("lapse_rate", [24], float("inf")), _lapse([24])),
    # Immediate_KR_S never reads a surrender rate on the life shape (KRLIB-SEC-PLAN.md
    # §6.10, *Decided* 8).
    ("a surrender rate on the life shape", _set("lapse_rate", [1], 0.02),
     _lapse_on_life([1])),
    ("a surrender rate on a life point in payment", _set("lapse_rate", [11], 0.02),
     _lapse_on_life([11])),
    ("a survival one float below 0",
     _set("lives_if_init", [11], math.nextafter(0.0, -1.0)),
     _probability("lives_if_init", [11])),
    ("a survival one float past 1", _set("lives_if_init", [18], math.nextafter(1.0, 2.0)),
     _probability("lives_if_init", [18])),
    ("a blank survival", _set("lives_if_init", [18], float("nan")),
     _probability("lives_if_init", [18])),
    ("a text survival", _set("lives_if_init", [19], "alive"),
     _probability("lives_if_init", [19])),
    ("a persistency one float past 1",
     _set("surr_if_init", [18], math.nextafter(1.0, 2.0)),
     _probability("surr_if_init", [18])),
    ("a persistency one float below 0",
     _set("surr_if_init", [24], math.nextafter(0.0, -1.0)),
     _probability("surr_if_init", [24])),
    ("a blank persistency", _set("surr_if_init", [24], float("nan")),
     _probability("surr_if_init", [24])),
    ("a persistency below 1 on the life shape", _set("surr_if_init", [11], 0.9),
     _kept_on_life([11])),
    ("a survival below 1 on new business", _set("lives_if_init", [6], 0.9), _not_yet([6])),
    ("a persistency below 1 on future business", _set("surr_if_init", [28], 0.9),
     _not_yet([28])),
    ("a survival of 0 on future business", _set("lives_if_init", [29], 0.0),
     _not_yet([29])),
    # A contract owing nothing after the valuation date: its last payment, or its death
    # benefit, was paid before it, and an extract should not carry it.
    ("a dead annuitant past the guarantee", _set("lives_if_init", [13], 0.0), _owing([13])),
    ("a dead annuitant on the inheritance shape", _set("lives_if_init", [18], 0.0),
     _owing([18])),
    ("a surrendered inheritance contract", _set("surr_if_init", [19], 0.0), _owing([19])),
    ("a surrendered certain contract", _set("surr_if_init", [24], 0.0), _owing([24])),
    ("a blank fund in payment", _set("av_pp_init", [11], float("nan")), _fund([11])),
    ("an infinite fund in payment", _set("av_pp_init", [14], float("inf")), _fund([14])),
    ("a text fund in payment", _set("av_pp_init", [22], "96m"), _fund([22])),
    ("a fund one float below a cent below 0 on the certain shape",
     _set("av_pp_init", [25], math.nextafter(-0.01, -1.0)), _fund_below([25])),
    ("a fund below 0 on the inheritance shape", _set("av_pp_init", [18], -1.0),
     _fund_below([18])),
    ("a fund on new business", _set("av_pp_init", [1], 95000000.0), _fund_blank([1])),
    ("a fund on future business", _set("av_pp_init", [29], 95000000.0), _fund_blank([29])),
    ("no strike on a life point in payment", _set("annuity_pp_init", [12], float("nan")),
     _struck([12])),
    ("a strike of 0", _set("annuity_pp_init", [16], 0.0), _struck([16])),
    ("a negative strike", _set("annuity_pp_init", [17], -1.0), _struck([17])),
    ("a text strike", _set("annuity_pp_init", [11], "403k"), _struck([11])),
    ("an infinite strike", _set("annuity_pp_init", [15], float("inf")), _struck([15])),
    ("a strike on new business", _set("annuity_pp_init", [1], 400000.0),
     _struck_blank([1])),
    ("a strike on future business", _set("annuity_pp_init", [27], 40000.0),
     _struck_blank([27])),
    ("a strike on the inheritance shape", _set("annuity_pp_init", [18], 200000.0),
     _struck_blank([18])),
    ("a strike on the certain shape", _set("annuity_pp_init", [24], 900000.0),
     _struck_blank([24])),
    # Data's rules are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    # M12*): each row below breaks two rules, one in each stretch of the list, and is named
    # by the first, as the docstring of Data.model_point_table numbers them.
    ("a repeated point_id whose copy counts below 0 (rules 2, 3)",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="IA-009099", policy_count=-1.0)]),
     "{file}: point_id [11] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [16], 240.5)),
     _count([16])),
    ("a fractional duration beyond the horizon (rules 4, 5)",
     _set("duration_mth", [27], -121.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [27]"),
    ("bought beyond the horizon with an unknown shape (rules 5, 6)",
     _then(_set("duration_mth", [27], -121), _set("shape", [27], "both")),
     "{file}: duration_mth must be -120 or more, a contract bought at most 120 months "
     "after the valuation date; it is not at point_id [27]"),
    ("an unknown sex and a fractional issue age (rules 6, 7)",
     _then(_set("sex", [8], "X"), _set("age_at_entry", [8], 70.5)),
     "{file}: sex must be M or F; it is not at point_id [8]"),
    ("a fractional issue age and a premium of 0 (rules 7, 8)",
     _then(_set("age_at_entry", [2], 60.5), _set("prem_pp", [2], 0.0)),
     _whole("age_at_entry", [2])),
    ("a premium of 0 and a certain term of 25 years (rules 8, 9)",
     _then(_set("prem_pp", [9], 0.0), _set("annuity_term", [9], 25)), _premium([9])),
    ("a guarantee of 4 years and a negative surrender rate (rules 9, 10)",
     _then(_set("annuity_term", [3], 4), _set("lapse_rate", [3], -1.0)),
     _menu("life", [3])),
    ("a surrender rate past 1 on the life shape (rules 10, 11)",
     _set("lapse_rate", [4], 1.5), _lapse([4])),
    ("a surrender rate on the life shape and a survival past 1 (rules 11, 12)",
     _then(_set("lapse_rate", [11], 0.02), _set("lives_if_init", [11], 1.5)),
     _lapse_on_life([11])),
    ("a survival past 1 and a persistency below 1 on the life shape (rules 12, 13)",
     _then(_set("lives_if_init", [12], 1.5), _set("surr_if_init", [12], 0.9)),
     _probability("lives_if_init", [12])),
    ("a persistency below 1 on a life point not yet in payment (rules 13, 14)",
     _set("surr_if_init", [2], 0.9), _kept_on_life([2])),
    ("a survival below 1 and a fund on new business (rules 14, 18)",
     _then(_set("lives_if_init", [6], 0.9), _set("av_pp_init", [6], 95000000.0)),
     _not_yet([6])),
    ("a surrendered certain contract with no fund (rules 15, 16)",
     _then(_set("surr_if_init", [24], 0.0), _set("av_pp_init", [24], float("nan"))),
     _owing([24])),
    ("a fund at minus infinity on the certain shape (rules 16, 17)",
     _set("av_pp_init", [25], -math.inf), _fund([25])),
    ("a fund below 0 and a strike on the inheritance shape (rules 17, 19)",
     _then(_set("av_pp_init", [18], -1.0), _set("annuity_pp_init", [18], 200000.0)),
     _fund_below([18])),
    ("a fund and a strike on new business (rules 18, 19)",
     _then(_set("av_pp_init", [1], 95000000.0), _set("annuity_pp_init", [1], 400000.0)),
     _fund_blank([1])),
]


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 129 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(129, 100, -1))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


@pytest.fixture(scope="module")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` at its own file, which clears the table, and
    reads it afresh.  Each table is edited by its committed labels and then relabelled as
    an extract is, :data:`EXTRACT_LABELS`, no row's position plus one, so that a refusal
    naming a row by its position names another (:func:`_relabelled`).  Returns ``(model,
    {case: filename})``.
    """
    root = tmp_path_factory.mktemp("malformed")
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:03d}_sec.csv"
        temp_inputs(root, model_path(SEC),
                    model_points=edit(_committed()).rename(index=relabel),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    try:
        yield model, files
    finally:
        model.close()


def _relabelled(message):
    """``message`` with each committed label it names after ``point_id`` written as the
    extract's, :data:`EXTRACT_LABELS`, a label it does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_in_force_row_is_refused_naming_its_point(malformed, case, edit,
                                                               message):
    """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

    Each table is relabelled off its positions (:func:`malformed`), and each message names
    the rows at fault by the labels the file gives them.  The last cases hold the rules'
    order, each row breaking two rules and named by the first.
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message.format(file=files[case])))


# Each horizon the horizon test sets, as (horizon, what modelx does): None, the committed
# table read; or the refusal's kind, "later" the point bought 120 months on past it, "no
# future" the three future points at 0, and "negative", "not finite" and "not whole" the
# horizon itself.
HORIZONS = [(120, None), (119, "later"), (0, "no future"), (-1, "negative"),
            (119.0, "later"), (-1.0, "negative"),
            *[(value, "not finite") for value in (math.nan, math.inf, -math.inf)],
            *[(value, "not whole") for value in (119.5, -0.5)], (120.0, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a contract bought later than it, and 0 refuses
    all.

    The committed table's future points are bought 120, 13 and 13 months on.  They read at
    the shipped 120 months, the shortest horizon that admits them all, and the first is
    refused at 119, by name.  At 0 the model takes no future new business, D4's fallback
    for a product that cannot support it, and the message says so, naming all three.  A
    negative horizon is itself refused, and so is one that is not a finite number, at NaN
    or plus infinity admitting any date of purchase and at minus infinity raising
    ``OverflowError`` from the message's ``int()``, as jplib's W1 probe found
    (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints it.  And one
    that is not a whole number of months is refused by name, printed as a float, before its
    sign is read: 119.5, which a compiled model would hold as 119, and -0.5, which it would
    hold as 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).  Setting the
    Reference clears the table, so each value is read afresh.
    """
    committed = _committed()
    futures = [_label(committed, "future", p, k)
               for p, k in ((4, -120), (6, -13), (9, -13))]
    later = (f"{TABLE}: duration_mth must be -119 or more, a contract bought at most 119 "
             f"months after the valuation date; it is not at point_id [{futures[0]}]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id {futures}")
    model = mx.read_model(_sec_inputs(tmp_path, committed), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        refusals = {
            "later": later, "no future": no_future,
            "negative": "future_horizon_mth must be 0 months or more, not -1",
            "not finite": "future_horizon_mth must be a finite number of months, not {}",
            "not whole": "future_horizon_mth must be a whole number of months, not {}"}
        for horizon, kind in HORIZONS:
            model.Data.future_horizon_mth = horizon
            if kind is None:
                assert len(model.Data.model_point_table()) == len(committed), horizon
            else:
                _refused(model.Data.model_point_table, refusals[kind].format(horizon))
    finally:
        model.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    With ``check=False`` the finished process is returned instead, whatever its exit code,
    for a test that expects the runner to fail.  The runner writes UTF-8 on every platform,
    as the harness's own runs do: a pipe on Windows takes the ANSI code page otherwise, which
    writes a refusal's Korean as backslash escapes no message test finds.
    """
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"},
                          timeout=300)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_frame_is_refused_by_proj_len(tmp_path):
    """A point whose frame has ended has no projection, and ``proj_len()`` refuses it by
    name.

    The anchor in its last month is moved on to ``duration_mth`` 612, the month its frame
    ends, at the limiting age.  That is a rule of the product, not of the table: it needs
    the frame the point's own columns and the limiting age give, read where the frame is
    defined, so the table reads, and the point is refused on its first projection, rather
    than projecting nothing.  A loop over the block would meet the point only when it
    reached it, after projecting the points before it, so ``run_sec.py --block``, run
    beside the table, asks every point for its frame first: it fails naming the point, and
    prints nothing but its header before.
    """
    moved = _label(_committed(), "derived", 1, 611)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 612))
    message = (f"point_id {moved}: duration_mth 612 is at or past the end of the frame, "
               f"policy month 612")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, moved).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0
    assert done.stdout.decode(errors="replace").splitlines()[1:] == []
    assert message in done.stderr.decode(errors="replace")


# What the contract does not issue, refused by proj_len() as a point past its frame is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an age and a premium as
# Immediate_KR_S does, so each reads.  product-spec.md writes issue ages from 45 to 80 and
# single premiums from 10,000,000 to 5,000,000,000 won, and the compiled caches will be
# sized from them and from the limiting age; each bound is refused just outside it here,
# and accepted at it in the edges test.  And each bound, moved past a committed twin,
# refuses it, which at the shipped bound projects its frame: the Reference is what refuses
# it.  Point 4 is the life shape from 45 at the premium's floor; point 5 female 80; point
# 10 the certain shape at the premium's ceiling; point 1 the anchor.  A term off the menus
# is Data's, in MALFORMED.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _premium_bounds(point, premium, low, high):
    return (f"point_id {point}: the single premium, {premium}, is outside prem_pp_min to "
            f"prem_pp_max, {low} to {high}")


# The single premium one float either side of the contract's bounds, which the refusal
# prints as the float it is, 9999999.999999998 and 5000000000.000001.
FLOOR_LESS = math.nextafter(10000000.0, 0.0)
CEILING_MORE = math.nextafter(5000000000.0, math.inf)


def _past_omega(point, term, age, omega):
    return (f"point_id {point}: the term, {term} years from issue age {age}, runs past "
            f"omega_age, {omega}, the limiting age")


NOT_ISSUED = [
    ("an issue age of 44", _set("age_at_entry", [4], 44), {}, 4, _age_bounds(4, 44, 45, 80),
     None),
    ("an issue age of 81", _set("age_at_entry", [5], 81), {}, 5, _age_bounds(5, 81, 45, 80),
     None),
    ("an issue age below a bound raised to 46", None, {"issue_age_min": 46}, 4,
     _age_bounds(4, 45, 46, 80), 792),
    ("an issue age above a bound lowered to 79", None, {"issue_age_max": 79}, 5,
     _age_bounds(5, 80, 45, 79), 372),
    ("a premium one float below 10,000,000", _set("prem_pp", [4], FLOOR_LESS), {}, 4,
     _premium_bounds(4, FLOOR_LESS, 10000000.0, 5000000000.0), None),
    ("a premium one float past 5,000,000,000", _set("prem_pp", [10], CEILING_MORE), {}, 10,
     _premium_bounds(10, CEILING_MORE, 10000000.0, 5000000000.0), None),
    ("a premium below a bound raised to 20,000,000", None, {"prem_pp_min": 20000000.0}, 4,
     _premium_bounds(4, 10000000.0, 20000000.0, 5000000000.0), 792),
    ("a premium above a bound lowered to 4,000,000,000", None,
     {"prem_pp_max": 4000000000.0}, 10,
     _premium_bounds(10, 5000000000.0, 10000000.0, 4000000000.0), 360),
    # A guarantee or a term that runs past the limiting age, whose frame would read the
    # mortality table past its last age: a 32-year guarantee from 80 on the shipped
    # limiting age, and point 5's ten years under a limiting age lowered to 88.
    ("a guarantee past the limiting age", _set("annuity_term", [5], 32), {}, 5,
     _past_omega(5, 32, 80, 110), None),
    ("a term past a limiting age lowered to 88", None, {"omega_age": 88}, 5,
     _past_omega(5, 10, 80, 88), 372),
    ("a limiting age above omega_age_max", None, {"omega_age_max": 109}, 1,
     "point_id 1: omega_age, 110, is above omega_age_max, 109", 612),
    # Each age bound written as a float too, which a message prints as an int either way:
    # a refusal printing a bound as set would print 46.0 here, and 46 above.  And each
    # premium bound written as an int, which a message prints as the float a compiled
    # model holds.
    ("an issue age below a bound raised to 46, written as a float", None,
     {"issue_age_min": 46.0}, 4, _age_bounds(4, 45, 46, 80), 792),
    ("an issue age above a bound lowered to 79, written as a float", None,
     {"issue_age_max": 79.0}, 5, _age_bounds(5, 80, 45, 79), 372),
    ("a premium below a bound raised to 20,000,000, written as an int", None,
     {"prem_pp_min": 20000000}, 4,
     _premium_bounds(4, 10000000.0, 20000000.0, 5000000000.0), 792),
    ("a premium above a bound lowered to 4,000,000,000, written as an int", None,
     {"prem_pp_max": 4000000000}, 10,
     _premium_bounds(10, 5000000000.0, 10000000.0, 4000000000.0), 360),
    ("a term past a limiting age lowered to 88, written as a float", None,
     {"omega_age": 88.0}, 5, _past_omega(5, 10, 80, 88), 372),
    ("a limiting age above omega_age_max lowered to 109.0", None, {"omega_age_max": 109.0},
     1, "point_id 1: omega_age, 110, is above omega_age_max, 109", 612),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.10).

    ``Immediate_KR_S`` enforces none of the product's bounds: an issue age of 85 projects,
    every check True, and a single premium of 1 won projects (KRLIB-SEC-PLAN.md §6.10,
    *S's own defects met*); a guarantee past the limiting age reads the mortality table
    past its last age, and raises ``KeyError``.  The contract does not write them, and the
    compiled model's caches will be sized from the contract: a frame of at most 66 years
    from inception and the horizon, attained ages to 110.  So the frame refuses such a
    point, naming it, as it refuses a point past its frame, and every report with it
    (:data:`NOT_ISSUED`): each value just past a bound, and each bound moved past a
    committed twin, which projects at the shipped bound, on a model read afresh.  A bound
    off by one, or a refusal lost, lets a point through.  The table reads either way.  Each
    message is asserted whole, so that a bound printed as set, ``46.0`` where the message
    ends ``46``, fails, as a substring would not (JPLIB-SEC-PLAN.md §4).  Every Reference
    is set on a model just read, before its projection computes anything (K7).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    if frame is not None:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert len(_point(shipped, point).result_cf()) == frame
        finally:
            _release_all(shipped)
            shipped.close()


# The References of the frame, refused by name on every point, first in the frame, at each
# value read as another, a check vacuous at, or a refusal unformable at (JPLIB-SEC-PLAN.md
# §4, *Decided at the reviews of M10, M4 and Term's pool*), as (case, the Reference, the
# value, the message after the point's label).  A contract bound on an age or on the
# limiting age, which only refusals read, not finite, at NaN bounding nothing and at an
# infinity bounding nothing or its refusal's int() raising OverflowError, or not a whole
# number; a bound on the premium not finite; the limiting age, a parameter the frame
# counts its years with, not finite or not whole; and a tolerance not finite, at infinity
# passing every check and at NaN or minus infinity failing each.  Data's horizon not finite
# is Data's, in the horizon's own test.  No Reference of the model is left that a point
# reads and no point refuses, so no value of one is held to fail a check instead.
_BOUNDS = ("issue_age_min", "issue_age_max", "omega_age_max")
_PREMIUM_BOUNDS = ("prem_pp_min", "prem_pp_max")
_FINITE = ("omega_age", "roll_fwd_tol", "val_tol")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_PREMIUM_BOUNDS, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip((*_BOUNDS, "omega_age"), (45.5, 79.5, 109.5, 109.5))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing, the limiting
# age at NaN, each tolerance at infinity, the value at which it would be vacuous, and the
# whole numbers at a half.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity", "omega_age_max at minus infinity",
    "prem_pp_min at NaN", "prem_pp_max at infinity", "omega_age at NaN",
    "roll_fwd_tol at infinity", "val_tol at infinity", "issue_age_min at 45.5",
    "omega_age at 109.5"})


@pytest.mark.parametrize(
    "case, ref, value, message",
    [pytest.param(*c, id=c[0], marks=() if c[0] in NONFINITE_CORE else FULL_ONLY)
     for c in NONFINITE_DOMAINS])
def test_a_reference_not_finite_is_refused_on_every_point(tmp_path, case, ref, value,
                                                         message):
    """A value of a Reference that some point would read as another, a check would pass
    every residual at, or a refusal could not be formed at, is refused by name on every
    point, before anything else the frame refuses (T5; JPLIB-SEC-PLAN.md §4).

    On a model read for the value, on the extract labelled otherwise than by position
    (:func:`_extract`), every point's report is refused, naming the point by its label and
    the Reference, its value printed as ``float()`` prints it, by the whole message
    (:data:`NONFINITE_DOMAINS`), whether the point reads the Reference or not: the
    inheritance and certain shapes the limiting age, a point bought at the valuation date
    the bounds.  Under a tolerance each check of every point is refused with the same
    message, each reading ``proj_len()`` first, so that no check answers on a point whose
    reports are refused.  By default each Reference at one value (:data:`NONFINITE_CORE`),
    and every value with the full grid.
    """
    extract = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, extract), name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(extract.index):
            assert label != position + 1, label
            p = _point(model, label)
            _refused_exactly(p.result_cf, f"point_id {label}: {message}")
            for check in (CHECK_CELLS if ref.endswith("_tol") else ()):
                _refused_exactly(p.cells[check], f"point_id {label}: {message}")
            del p
    finally:
        _release_all(model)
        model.close()


# The menu members no committed point and no variant reads, each read by the edges test in a
# row of its own appended to the table, as (S point whose twin it copies, term in years):
# the certain shape for 15 and for 20 years, and the inheritance shape for 15 (rule 9).
MENU_ROWS = ((9, 15), (9, 20), (6, 15))


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, here in the anchor's last month;
    ``14.0`` is a whole number of months, read back as the int the policy clock counts in;
    a contract bought 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits.  Each range's edge is read,
    as one float past it is refused (:data:`MALFORMED`): an annuitant dead inside the
    guarantee, a survival of 0, whose instalments run to the guarantee's end and stop,
    every obligation exiting in its last month; the same in the guarantee's last month,
    rule 15's edge, which still owes that month's instalment, where the month after,
    :data:`MALFORMED`'s, owes nothing; an annuitant dead on the certain shape, whose
    instalments run to the term's end; a fund a cent below 0 on the certain shape, a
    rounding ``Immediate_KR_S`` reaches in its last month; and a surrender rate of 1.  And
    each bound of the contract at its edge projects: a guarantee of 5 years, the menu's
    shortest, and of 51 years from 60, to the limiting age; the certain shape for 30 years
    from 80 and the inheritance shape for 30 years from 45; an issue age of 45 and of 80,
    and a single premium of 10,000,000 and of 5,000,000,000, which the committed twins
    hold.  And every member of the menus the committed points and the variants leave
    unread is read: the certain shape for 15 and for 20 years, and the inheritance shape
    for 15, in rows appended to the table (:data:`MENU_ROWS`).
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 611)
    first = _label(committed, "derived", 1, 14)
    owed = _label(committed, "derived", 1, 119)
    late = _label(committed, "future", 6, -13)
    certain = _label(committed, "derived", 9, 60)
    rounding = _label(committed, "derived", 9, 119)
    top = committed.index.max()
    menus = {top + n: (s_point, term) for n, (s_point, term) in enumerate(MENU_ROWS, 1)}

    def edit(table):
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [late], -120.0)(table)
        table = _set("lives_if_init", [first, owed], 0.0)(table)
        table = _set("lives_if_init", [certain], 0.0)(table)
        table = _set("av_pp_init", [rounding], -0.01)(table)
        table = _set("lapse_rate", [9], 1.0)(table)
        table = _set("annuity_term", [1], 5)(table)
        table = _set("annuity_term", [3], 51)(table)
        table = _then(_set("age_at_entry", [10], 80), _set("annuity_term", [7], 30),
                      _set("age_at_entry", [7], 45))(table)
        rows = [committed.loc[[_label(committed, "twin", s_point, 0)]].assign(
            annuity_term=term, policy_id=f"IA-0095{label:02d}").set_axis([label])
            for label, (s_point, term) in menus.items()]
        return pd.concat([table, *rows]).rename_axis("point_id")

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        dead = _point(model, first)
        assert dead.duration_mth(0) == 14 and type(dead.duration_mth(0)) is int
        assert [dead.payment_factor(t) for t in (0, 105, 106)] == [1.0, 1.0, 0.0]
        assert dead.pols_exit(105) == dead.policy_count() == 1.0
        assert dead.annuity_payments(106) == 0.0 and dead.pols_if(106) == 0.0
        assert all(dead.cells[check]() for check in CHECK_CELLS)
        bought = _point(model, late)
        assert (bought.t_entry(), bought.proj_len(), bought.pols_new_biz(120)) == (
            120, 240, 1.0)
        orphan = _point(model, certain)
        assert orphan.annuity_payments(0) > 0.0 and orphan.lives_if(0) == 0.0
        assert all(orphan.cells[check]() for check in CHECK_CELLS)
        cent = _point(model, rounding)
        assert cent.av_pp(0) == -0.01 and abs(cent.av_pp(1)) < 1e-9
        assert all(cent.cells[check]() for check in CHECK_CELLS)
        last_due = _point(model, owed)
        assert (last_due.payment_factor(0), last_due.payment_factor(1)) == (1.0, 0.0)
        assert last_due.annuity_payments(0) > 0.0 == last_due.annuity_payments(1)
        assert last_due.pols_exit(0) == last_due.policy_count() == 1.0
        assert all(last_due.cells[check]() for check in CHECK_CELLS)
        frames = [(1, 612), (3, 612), (4, 792), (5, 372), (7, 360), (9, 120), (10, 360),
                  *((label, 12 * term) for label, (_, term) in menus.items())]
        for point, months in frames:
            p = _point(model, point)
            assert len(p.result_cf()) == months, point
            assert all(p.cells[check]() for check in CHECK_CELLS), point
        del dead, bought, orphan, cent, last_due, p
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point that reads the table.  The lines are the shipped files':
# mort_table.csv holds M at ages 40 to 110 on lines 2 to 72, then F on lines 73 to 143, so
# age a of M is on line a - 38 and of F on line a + 33; charge_table.csv the life,
# inheritance and certain shapes on lines 2 to 4; and crediting_table.csv decl_2017's bands
# from 0, 5 and 10 years on lines 2 to 4, then min_guar's on lines 5 to 7.


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        cells[where(table)] = value
        return table.assign(**{column: cells})
    return edit


def _mort(sex, age):
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _key_is(column, value):
    return lambda t: t[column] == value


def _band(basis, start):
    return lambda t: (t["basis_id"] == basis) & (t["dur_from"] == start)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
AGES = (f"{MORT}: the ages of each sex must run from 40 to 110, the table's first and "
        f"last, one row an age, none below 0; ")
SHAPES = f"{CHARGE}: the shapes must be life, inheritance and certain, one line each; "
BANDS = f"{CREDIT}: each basis's bands must run from 0 without a gap or an overlap; "


def _share(column, line):
    return f"{CHARGE}: {column} must be a number from 0 to 1; it is not on line [{line}]"


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point, each Data cell checking its whole table.  A
# value no point reads is refused too: the female rate at 41, which no female point
# reaches, and the floor-only basis' rates on the anchor, which reads the other.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[12]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 45)),
     "mort_age_first", RATE + "[7]", 1),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _mort("F", 80)),
     "mort_age_first", RATE + "[113]", 1),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _mort("F", 41)),
     "mort_age_first", RATE + "[74]", 1),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 110)),
     "mort_age_first", RATE + "[72]", 1),
    ("a fractional age", MORT, _written("age", 60.5, _mort("M", 60)), "mort_age_first",
     f"{MORT}: age must be a whole number; it is not on line [22]", 1),
    ("a text age", MORT, _written("age", "x40", _mort("F", 40)), "mort_age_first",
     f"{MORT}: age must be a whole number; it is not on line [73]", 1),
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 70)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [32]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 60)), "mort_age_first",
     f"{MORT}: sex must be M or F; it is not on line [93]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 75)), "mort_age_first",
     AGES + "no line holds sex M, age 75", 1),
    ("an age twice", MORT, _repeated(_mort("F", 90)), "mort_age_first",
     AGES + "sex F, age 90 repeats on lines [123, 144]", 1),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 40)), "mort_age_first",
     AGES + "age -1, below 0, is on lines [2]; no line holds sex M, age 40", 1),
    ("an unknown shape", CHARGE, _written("shape", "both", _key_is("shape", "inheritance")),
     "charge_rates", SHAPES + "lines [3] name no shape; shape inheritance is on 0 lines",
     1),
    ("a shape twice", CHARGE, _repeated(_key_is("shape", "certain")), "charge_rates",
     SHAPES + "shape certain is on 2 lines, [4, 5]", 1),
    ("a shape missing", CHARGE, _dropped(_key_is("shape", "life")), "charge_rates",
     SHAPES + "shape life is on 0 lines", 1),
    ("a blank load", CHARGE,
     _written("acq_charge_rate", float("nan"), _key_is("shape", "life")), "charge_rates",
     _share("acq_charge_rate", 2), 1),
    ("a text administration charge", CHARGE,
     _written("admin_charge_rate", "1.3%", _key_is("shape", "certain")), "charge_rates",
     _share("admin_charge_rate", 4), 1),
    ("a risk premium one float past 1", CHARGE,
     _written("risk_prem_rate", math.nextafter(1.0, 2.0), _key_is("shape", "inheritance")),
     "charge_rates", _share("risk_prem_rate", 3), 1),
    ("a commission one float below 0", CHARGE,
     _written("comm_rate", math.nextafter(0.0, -1.0), _key_is("shape", "life")),
     "charge_rates", _share("comm_rate", 2), 1),
    ("an infinite acquisition expense", CHARGE,
     _written("acq_expense_rate", math.inf, _key_is("shape", "inheritance")),
     "charge_rates", _share("acq_expense_rate", 3), 1),
    ("an annuity charge one float past 1", CHARGE,
     _written("annuity_charge_rate", math.nextafter(1.0, 2.0), _key_is("shape", "certain")),
     "charge_rates", _share("annuity_charge_rate", 4), 1),
    ("a death benefit one float below 0", CHARGE,
     _written("db_rate", math.nextafter(0.0, -1.0), _key_is("shape", "inheritance")),
     "charge_rates",
     f"{CHARGE}: db_rate must be a number, zero or more; it is not on line [3]", 1),
    ("an infinite death benefit", CHARGE,
     _written("db_rate", math.inf, _key_is("shape", "certain")), "charge_rates",
     f"{CHARGE}: db_rate must be a number, zero or more; it is not on line [4]", 1),
    # The load and the 위험보험료 taking the whole premium leave no fund at inception, on
    # which Immediate_KR_S's life strike divides 0 by its factor and the retention runs on.
    ("charges leaving no fund", CHARGE,
     _then(_written("acq_charge_rate", 0.6, _key_is("shape", "life")),
           _written("admin_charge_rate", 0.4, _key_is("shape", "life"))), "charge_rates",
     f"{CHARGE}: acq_charge_rate, admin_charge_rate and risk_prem_rate must leave a fund "
     f"at inception above 0, their sum below 1; they do not on line [2]", 1),
    ("a blank basis", CREDIT, _written("basis_id", float("nan"), _band("decl_2017", 5)),
     "crediting_rates", f"{CREDIT}: basis_id must be text; it is not on line [3]", 1),
    ("a fractional band start", CREDIT, _written("dur_from", 5.5, _band("decl_2017", 5)),
     "crediting_rates", f"{CREDIT}: dur_from must be a whole number; it is not on line [3]",
     1),
    ("a text band end", CREDIT, _written("dur_to", "ten", _band("min_guar", 5)),
     "crediting_rates", f"{CREDIT}: dur_to must be a whole number; it is not on line [6]",
     1),
    ("a band end of 2**53", CREDIT, _written("dur_to", 2.0 ** 53, _band("decl_2017", 10)),
     "crediting_rates", f"{CREDIT}: dur_to must be below 2**53 in size; it is not on line "
     f"[4]", 1),
    ("a band ending before it starts", CREDIT, _written("dur_to", 4, _band("decl_2017", 5)),
     "crediting_rates", f"{CREDIT}: each band must run from a dur_from of 0 or more to a "
     f"dur_to above it; it does not on line [3]", 1),
    ("a band from below 0", CREDIT, _written("dur_from", -1, _band("decl_2017", 0)),
     "crediting_rates", f"{CREDIT}: each band must run from a dur_from of 0 or more to a "
     f"dur_to above it; it does not on line [2]", 1),
    ("a gap in a basis's bands", CREDIT, _written("dur_from", 6, _band("decl_2017", 5)),
     "crediting_rates", BANDS + "basis decl_2017 has no band from 5 to 6", 1),
    ("an overlap in a basis's bands", CREDIT, _written("dur_from", 4, _band("min_guar", 5)),
     "crediting_rates",
     BANDS + "basis min_guar's band on line 6 overlaps the band before it, to 5", 1),
    ("a basis not from 0", CREDIT, _dropped(_band("decl_2017", 0)), "crediting_rates",
     BANDS + "basis decl_2017 has no band from 0 to 5", 1),
    ("a declared rate of -1", CREDIT, _written("decl_rate", -1.0, _band("min_guar", 0)),
     "crediting_rates",
     f"{CREDIT}: decl_rate must be a number above -1; it is not on line [5]", 1),
    ("a blank floor", CREDIT,
     _written("min_guar_rate", float("nan"), _band("min_guar", 10)), "crediting_rates",
     f"{CREDIT}: min_guar_rate must be a number above -1; it is not on line [7]", 1),
    ("a declared rate that varies within a basis", CREDIT,
     _written("decl_rate", 0.03, _band("decl_2017", 5)), "crediting_rates",
     f"{CREDIT}: decl_rate must be the same on every band of a basis; it is not on basis "
     f"decl_2017, lines [2, 3, 4]", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message,
                                                                  point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Immediate_KR_S`` reads a blank rate as NaN, which every flow carries; a mortality
    rate past 1 as certain death and below 0 as survival grown; a declared rate that
    varies within a basis on every read, but no other fault of the crediting table, a gap
    in a basis's bands raising only in the month a projection reaches it; and a key that
    is not whole, gapped or repeated as a ``KeyError`` only where a projection reaches it,
    or as a wrong row.  Here the cell the projection asks first refuses each, naming the
    file, the column and its lines (:data:`UNREADABLE`), and so does a projection of a
    point that reads the table.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it): each refused one float past the edge
# (:data:`UNREADABLE`).  The female rate at 60 is read by point 2, female 60, and the male
# rate at 100 by point 1, the anchor, from policy month 480; the risk premium of 0 and the
# annuity charge of 1 by the certain shape's point 9 and the anchor, and the death benefit
# of 0 by the inheritance shape's point 6.  The crediting table's rates are held above -1, a
# domain chosen, and read one float above it: the floor-only basis's declared rate by point
# 8, whose floor the max then credits, and the representative basis's floor by the anchor,
# whose declared rate it credits.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("F", 60)),
     "mort_age_first", 2),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _mort("M", 100)),
     "mort_age_first", 1),
    ("a risk premium of 0", CHARGE,
     _written("risk_prem_rate", 0.0, _key_is("shape", "certain")), "charge_rates", 9),
    ("an annuity charge of 1", CHARGE,
     _written("annuity_charge_rate", 1.0, _key_is("shape", "life")), "charge_rates", 1),
    ("a death benefit of 0", CHARGE,
     _written("db_rate", 0.0, _key_is("shape", "inheritance")), "charge_rates", 6),
    ("a declared rate one float above -1", CREDIT,
     _written("decl_rate", math.nextafter(-1.0, 0.0), _key_is("basis_id", "min_guar")),
     "crediting_rates", 8),
    ("a floor one float above -1", CREDIT,
     _written("min_guar_rate", math.nextafter(-1.0, 0.0), _key_is("basis_id", "decl_2017")),
     "crediting_rates", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, point", TABLE_EDGES,
                         ids=[c[0] for c in TABLE_EDGES])
def test_a_table_rate_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell,
                                                       point):
    """A rate at the edge of its range is read, and a point projects on it (§4, *Settled by
    Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's rate, and the
    point of :data:`TABLE_EDGES` that reads that row projects on it, every number finite
    and every check closing.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        model.Data.cells[cell]()
        p = _point(model, point)
        assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all()
        assert all(p.cells[check]() for check in CHECK_CELLS)
        del p
    finally:
        _release_all(model)
        model.close()


def test_charges_leaving_a_fund_one_float_above_0_are_read(tmp_path):
    """The charge table's sum is held at its edge: a fund at inception of 0 is refused, and
    one a float above 0 read (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    ``Data.charge_rates`` refuses a line whose load and 위험보험료 take the whole premium,
    ``1 - (acq_charge_rate + admin_charge_rate) - risk_prem_rate``, 0, as
    :data:`UNREADABLE`'s "charges leaving no fund" holds, 0.6 and 0.4 on the life line.
    The same line with the administration charge stepped down a float at a time to the
    first that leaves the sum above 0 is read.  The rule is ``Data``'s alone: no point is
    projected on it, as the premium's split, which ties the commission and the acquisition
    expense to the load, would then fail its check, as it should.
    """
    acq, admin = 0.6, 0.4
    while not 1.0 - (acq + admin) - 0.0 > 0.0:
        admin = math.nextafter(admin, 0.0)
    assert 1.0 - (acq + math.nextafter(admin, 1.0)) - 0.0 <= 0.0
    edit = {CHARGE: _then(_written("acq_charge_rate", acq, _key_is("shape", "life")),
                          _written("admin_charge_rate", admin, _key_is("shape", "life")))}
    model = _read_edited(tmp_path, lambda t: t, edits=edit)
    try:
        assert model.Data.charge_rates().at["life", "admin_charge_rate"] == admin
    finally:
        _release_all(model)
        model.close()


def test_a_read_beyond_a_table_is_refused_naming_its_point(tmp_path):
    """A read past the mortality table's ages, of a basis the crediting table lacks, or of
    a policy year past a basis's bands, is refused by the cell that reads it.

    ``Immediate_KR_S``'s lookups raise ``KeyError`` beyond the mortality table and a
    ``ValueError`` naming no point for the crediting table.  Here each raises
    ``ValueError`` naming the point: the mortality table cut to ages 46 to 109 leaves the
    life shape from 45 without its first rate, and the anchor without its rate at the
    limiting age, which the pricing of its annuity reads first; a point on a basis the
    table lacks is refused as it reads the declared rate, and no other point is; and the
    representative basis's last band ended at 20 years leaves the 30-year certain shape
    without its floor in policy year 21, which its fund is credited at.  A compiled cell
    holds no text, so the two crediting refusals name the point, whose row names its
    basis, where ``Immediate_KR_S`` named the basis.
    """
    cut = {MORT: _dropped(lambda t: (t["age"] > 109) | (t["age"] < 46))}
    model = _read_edited(tmp_path / "cut", lambda t: t, edits=cut)
    try:
        _refused(_point(model, 4).result_cf,
                 "point_id 4: mort_table.csv has no rate at attained age 45")
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 110")
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path / "basis", _set("crediting_basis", [1], "decl_2030"))
    try:
        _refused_exactly(_point(model, 1).result_cf,
                         "point_id 1: crediting_table.csv has no basis_id for its "
                         "crediting_basis")
        _refused_exactly(lambda: _point(model, 1).min_guar_rate_py(1),
                         "point_id 1: crediting_table.csv has no choejeo bojeung iyul "
                         "band for its crediting_basis in policy year 1")
        assert len(_point(model, 2).result_cf()) == COVER[2]
    finally:
        _release_all(model)
        model.close()
    ended = {CREDIT: _written("dur_to", 20, _band("decl_2017", 10))}
    model = _read_edited(tmp_path / "bands", lambda t: t, edits=ended)
    try:
        _refused_exactly(_point(model, 10).result_cf,
                         "point_id 10: crediting_table.csv has no choejeo bojeung iyul "
                         "band for its crediting_basis in policy year 21")
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_immediate_kr_s_reads_it(sec_model, tmp_path,
                                                                   grid):
    """A key written ``60.0`` is the key 60, in every table and in every extent.

    ``Immediate_KR_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    The mortality table's ages, the crediting table's bands and the model point table's
    ``duration_mth``, ``age_at_entry`` and ``annuity_term`` are written as floats, and
    every committed point projects what the committed tables project, exactly:
    :data:`KEYED_POINTS` by default, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), CREDIT: as_float("dur_from", "dur_to")}
    model = _read_edited(tmp_path, as_float("duration_mth", "age_at_entry", "annuity_term"),
                         edits=edits)
    try:
        for point_id in _committed().index:
            if not _on_grid(grid, point_id, KEYED_POINTS):
                continue
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# A NaN that reaches a max, and the checks' NaN


def _nan_rate(x):
    """A mortality rate of NaN at every age: the formula a test puts in place of
    ``mort_rate_at_age``'s, read in the Space's namespace."""
    return float("nan")


def _nan_declared():
    """A declared rate of NaN, in place of ``decl_rate``'s."""
    return float("nan")


def _nan_credited(t):
    """A monthly rate of NaN in every month, in place of ``crediting_rate_mth``'s."""
    return float("nan")


# A NaN sent to each max written with its value first, as (the max, the cell whose formula
# is replaced by one that returns NaN, the S point whose twin reads it, and the calls that
# must give the float NaN).  No input the frame accepts makes any of them NaN, Data and
# proj_len() refusing a NaN in every table and Reference, so the formula is replaced: the
# mortality rate, which reaches the pricing survival and the projection's, and with them
# the guarantee's two maxes and the pricing's, inside the guarantee, where the bound is 1;
# the declared rate, against the floor; and the crediting, which reaches the fund, against
# the surrender value's floor of 0.  A bound written first would turn each NaN into the
# bound: a blank survival read as a guaranteed payment, a blank rate as the floor, a blank
# fund as a surrender value of 0.  This form runs compiled unchanged.
NAN_MAXES = [
    ("the guarantee's, max(l, 1{guaranteed})", "mort_rate_at_age", _nan_rate, 1,
     [("payment_factor", (5,)), ("obligation_if", (6,)), ("pricing_factor", (5,)),
      ("annuity_payments", (5,))]),
    ("the crediting rate's, max(decl_rate, floor)", "decl_rate", _nan_declared, 1,
     [("crediting_rate_py", (1,)), ("crediting_rate", (0,)), ("av_pp", (1,))]),
    ("the surrender value's, max(av - charge, 0)", "crediting_rate_mth", _nan_credited, 9,
     [("cv_pp", (1,)), ("claims", (0, "LAPSE"))]),
]


@pytest.mark.parametrize("bound, cell, formula, s_point, calls", NAN_MAXES,
                         ids=[c[0] for c in NAN_MAXES])
def test_a_nan_that_reaches_a_max_stays_nan(bound, cell, formula, s_point, calls):
    """A NaN that reaches a ``max`` written value first stays NaN, and is not read as the
    bound.

    ``max`` keeps its first argument unless a later one compares greater, in modelx and
    compiled alike, and no comparison with NaN holds, so with its bound first each would
    turn a NaN into the bound.  Each is written with its value first (:data:`NAN_MAXES`),
    as ``Immediate_KR_S`` writes them: the cell that feeds it has its formula replaced by
    NaN on a model read for the test, and every call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        model.Projection.cells[cell].formula = formula
        p = _row(model, "twin", s_point, 0)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*(_code(p, a) if isinstance(a, str) else a
                                              for a in args))]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN: {lost}"
        del p
    finally:
        _release_all(model)
        model.close()


# Each check that reads a residual over months, its residual, and the range it reads: each
# of the counted three over the frame, t = 0 to proj_len() - 1, and the survival's and the
# fund's over its time points, t = 0 to proj_len() (JPLIB-SEC-PLAN.md §4, *Settled by
# Medical's E step*).
CHECKS = (("check_net_cf", "check_net_cf_resid", 0),
          ("check_pols_roll_fwd", "check_pols_roll_fwd_resid", 0),
          ("check_lives_roll_fwd", "check_lives_roll_fwd_resid", 1),
          ("check_av_roll_fwd", "check_av_roll_fwd_resid", 1),
          ("check_payment_factor", "check_payment_factor_resid", 0))


def _check_args(p, extra):
    """The months a check reads its residual at on ``p``: ``t = 0`` to ``proj_len() - 1``,
    and ``proj_len()`` too where the check reads the frame's closing time, ``extra``."""
    return [(t,) for t in range(p.proj_len() + extra)]


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check's range, and 0 at every
    other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_frame_s_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_closing_time(t):
    """A residual NaN at the frame's closing time, ``proj_len()``, and 0 elsewhere."""
    return float("nan") if t == proj_len() else 0.0                  # noqa: F821


def _nan_net_cf_at_the_first_month(t):
    """``net_cf``'s own formula, but NaN at ``t = 0``: a cell the cash flow residual
    reads, in place of its own formula, read in the Space's namespace."""
    if t == 0:
        return float("nan")
    return (premiums(t)                                              # noqa: F821
            - annuity_payments(t)                                    # noqa: F821
            - claims(t, DEATH)                                       # noqa: F821
            - claims(t, LAPSE)                                       # noqa: F821
            - claims(t, MATURITY)                                    # noqa: F821
            - commissions(t)                                         # noqa: F821
            - expenses(t))                                           # noqa: F821


def _nan_net_cf_in_the_frame_s_last_month(t):
    """``net_cf``'s own formula, but NaN in the frame's last month, ``proj_len() - 1``."""
    if t == proj_len() - 1:                                          # noqa: F821
        return float("nan")
    return (premiums(t)                                              # noqa: F821
            - annuity_payments(t)                                    # noqa: F821
            - claims(t, DEATH)                                       # noqa: F821
            - claims(t, LAPSE)                                       # noqa: F821
            - claims(t, MATURITY)                                    # noqa: F821
            - commissions(t)                                         # noqa: F821
            - expenses(t))                                           # noqa: F821


# The checks whose residual answers a month of its range by a guard of its own, as (check,
# the cell the test replaces in place of the residual, its formula NaN at the range's
# first index, and at its last): the cash flow residual returns 0.0 at and past
# proj_len(), where result_cf() has no row, so that its own formula, its guard among it,
# must be what the check reads at the range's last index (M16's review, finding 6); and
# it is S's to the bit in every month, so that no comparison with S sees its guard moved
# a month.  So net_cf, which the residual subtracts, is replaced by its own formula but NaN
# at one month, the residual's formula left as it is.
REPLACED_FOR = {"check_net_cf": ("net_cf", _nan_net_cf_at_the_first_month,
                                 _nan_net_cf_in_the_frame_s_last_month)}


@pytest.mark.parametrize("check, resid, extra", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, extra):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) < tolerance`` over its range, which no NaN passes, as
    ``Immediate_KR_S``'s is; but no input the frame accepts gives a residual NaN, Data and
    ``proj_len()`` refusing a NaN in every table and Reference, so each residual's formula
    is replaced, on a model read for the test, by one that is NaN at one index and 0 at
    every other: the first of the check's own range, ``t = 0``, then its last,
    ``proj_len() - 1`` or, on the checks that read the frame's closing time,
    ``proj_len()`` (:func:`_check_args`).  On every committed point the residual is NaN at
    that index and at no other of the range, and the check is the bool False each time,
    where with its own formula it is True.  A check that asked whether any residual was
    past its tolerance, ``not abs(r) > tol``, would pass NaN, and a loop that stopped a
    month short, or started one late, would pass the month it skips.  Where a residual
    answers a month by a guard of its own, the cash flow residual's, a cell it reads is
    replaced instead, by its own formula but NaN at that index (:data:`REPLACED_FOR`),
    every other month of it asserted the shipped value bit for bit, so that the
    residual's own formula is what the check reads at either end of its range, and a guard
    that answered the frame's last month with 0.0 fails here; each point then projects
    in full, so this reads the default run's core rows (:data:`CORE_POINTS`), every
    shape, in payment, new and future, among them.
    """
    last = _nan_at_the_closing_time if extra else _nan_in_the_frame_s_last_month
    formulas = ((resid, _nan_at_the_first_month), (resid, last))
    keys = point_keys(sec_model)
    if check in REPLACED_FOR:
        cell, first, final = REPLACED_FOR[check]
        formulas = ((cell, first), (cell, final))
        keys = [_key(sec_model, label) for label in CORE_POINTS]
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for at_first, (cell, formula) in zip((True, False), formulas):
            model.Projection.cells[cell].formula = formula
            for key in keys:
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, extra)
                index = args[0] if at_first else args[-1]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](*index)), where
                assert sum(math.isnan(p.cells[resid](*a)) for a in args) == 1, where
                if cell != resid:
                    assert all(p.cells[cell](*a) == shipped.cells[cell](*a)
                               for a in args if a != index), where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                del p, shipped
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


def _nan_basis():
    """The inception identity's residual, NaN: in place of
    ``check_annuity_basis_resid``'s."""
    return float("nan")


def _nan_fund_at_the_close(t):
    """``av_pp``'s own formula, but NaN at the frame's closing time, ``t = proj_len()``:
    the fund of every other month the shipped one, bit for bit."""
    if t == proj_len():                                              # noqa: F821
        return float("nan")
    if t < t_entry():                                                # noqa: F821
        return 0.0
    if t == t_entry():                                               # noqa: F821
        return av_pp_init()                                          # noqa: F821
    return (av_pp(t - 1) * (1.0 + crediting_rate_mth(t - 1))         # noqa: F821
            - annuity_pp(t - 1))                                     # noqa: F821


def _nan_rate_at_the_first_month(t):
    """``crediting_rate``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if not is_active(t):                                             # noqa: F821
        return 0.0
    return crediting_rate_py(policy_year(t))                         # noqa: F821


def _nan_weight_at_the_first_month(t):
    """``payment_factor``'s own formula, but NaN at ``t = 0``, inside the guarantee."""
    if t == 0:
        return float("nan")
    if not is_active(t):                                             # noqa: F821
        return 0.0
    if is_life():                                                    # noqa: F821
        guaranteed = (1.0 if duration_mth(t) + 1 <= annuity_term_mths()  # noqa: F821
                      else 0.0)
        return max(lives_if(t + 1), guaranteed)                      # noqa: F821
    if is_certain():                                                 # noqa: F821
        return surr_if(t)                                            # noqa: F821
    return obligation_if(t) * (1.0 - mort_rate_mth(t))               # noqa: F821


def _nan_issue_value():
    """A fund at inception of NaN, in place of ``av_pp_issue``'s."""
    return float("nan")


def _nan_surrender_value(t):
    """``cv_pp``'s own formula, but NaN at ``t = 0``: 0 on the life shape, and the fund
    floored at 0 on the others, in every other month."""
    if t == 0:
        return float("nan")
    if is_life():                                                    # noqa: F821
        return 0.0
    return max(av_pp(t) - surr_chg_pp(t), 0.0)                       # noqa: F821


# The checks that read no residual over months, each with the cell whose formula is
# replaced, the formula, which is the cell's own but NaN at one month, the month, and the
# S point whose twin is read, the anchor, 1, or the certain shape, 9: the inception
# identity's own residual; the fund at the frame's closing time; the crediting rate in the
# first month; the payment weight inside the guarantee; the fund at inception; and the
# surrender value, on the life shape, where it is 0, and on the certain one, where it is
# the fund.  A replacement whose other months were not the cell's own could fail the check
# without its NaN, as one that was 0 where the certain shape's surrender value is the fund
# did: the test holds each to the shipped cell, bit for bit, in every other month.
NAN_STATES = [
    ("check_annuity_basis", "check_annuity_basis_resid", _nan_basis, None, 1),
    ("check_av_terminal", "av_pp", _nan_fund_at_the_close, "close", 9),
    ("check_rate_level", "crediting_rate", _nan_rate_at_the_first_month, "first", 1),
    ("check_guarantee_certain", "payment_factor", _nan_weight_at_the_first_month, "first",
     1),
    ("check_premium_split", "av_pp_issue", _nan_issue_value, None, 1),
    ("check_surr_value", "cv_pp", _nan_surrender_value, "first", 1),
    ("check_surr_value", "cv_pp", _nan_surrender_value, "first", 9),
]


@pytest.mark.parametrize("check, cell, formula, at, s_point", NAN_STATES,
                         ids=[f"{c[0]}-{c[1]}-point{c[4]}" for c in NAN_STATES])
def test_a_check_with_no_residual_over_months_fails_a_state_that_is_not_a_number(
        check, cell, formula, at, s_point):
    """Each check that reads no residual over months fails a value that is NaN where it
    reads it, and that alone (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    Each compares with ``abs(...) < tolerance``, or with ``==``, which no NaN passes, so
    that none writes a comparison a NaN would pass, ``not abs(...) > tolerance``, nor reads
    a ``max`` that would lose it.  On the twin of the S point :data:`NAN_STATES` names, the
    check is True on the shipped model; the cell's formula is then replaced by its own but
    NaN at one month, the first or the frame's closing time, and every other month of the
    cell, ``t = 0`` to ``proj_len()``, is asserted the shipped value, bit for bit, so that
    the check, now the bool False, fails the NaN and nothing else.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_state"))
    try:
        p = _row(model, "twin", s_point, 0)
        assert p.cells[check]() is True
        months = range(p.proj_len() + 1) if at else ()
        shipped = {t: p.cells[cell](t) for t in months}
        nan_at = p.proj_len() if at == "close" else 0
        del p
        _release_all(model)
        model.Projection.cells[cell].formula = formula
        p = _row(model, "twin", s_point, 0)
        for t, want in shipped.items():
            got = p.cells[cell](t)
            if t == nan_at:
                assert math.isnan(got), (cell, t, got)
            else:
                assert got == want and type(got) is type(want), (cell, t, got, want)
        assert p.cells[check]() is False
        del p
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from inception (D3, D4).

    On a twin of S's new business the two coincide, and its contracts enter as new
    business at ``t = 0``.  The anchor in payment 14 months is in policy year 2, at
    attained 보험나이 61 at ``t = 0``, has 598 months of its frame left, and is on the
    books from ``t = 0`` with no new business, its obligation 1 inside the guarantee.  The
    life shape bought 120 months on has nothing on the books and nothing to do before
    ``t = 120``, and a frame of 912 months.  The anchor in its last month, at the limiting
    age, has a one-month frame, its certain death in that month spread over none other,
    so that nothing is carried into ``t = 1``.  A timing the model does not know is
    refused rather than answered with another count.
    """
    bef_nb = _code(sec_model.Projection, "BEF_NB")
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 611)] == [0, 1, 611]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (612, 612)
    old = _row(sec_model, "derived", 1, 14)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (14, 2, 61)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (598, 0, 0.0)
    assert old.is_active(597) and not old.is_active(598)
    assert old.pols_if_init() == old.policy_count() == 1.0 == old.obligation_if(0)
    assert old.pols_if(0) == old.pols_if_at(0, bef_nb) * old.obligation_if(0)
    fut = _row(sec_model, "future", 4, -120)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-120, 120, 912)
    assert not fut.is_active(119) and fut.is_active(120)
    assert (fut.pols_if_init(), fut.pols_new_biz(120), fut.pols_if(120)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 611)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 110, 51)
    assert last.mort_rate(0) == 1.0 == last.mort_rate_mth(0) and last.lives_if(1) == 0.0
    assert last.pols_if_at(1, bef_nb) == 0.0 == last.pols_if(1)
    _refused(lambda: old.pols_if_at(0, len(TIMINGS)), "invalid timing")


def test_the_premium_commission_and_acquisition_fall_on_new_business_only(sec_model):
    """The single premium, the 2.00% commission and the 1.50% acquisition expense, in the
    month of sale, on the contracts bought.

    On every committed point, ``premiums(t)`` is ``prem_pp() * policy_count()`` in the
    month of sale, ``t = -duration_mth``, and 0 in every other; ``commissions(t)`` is
    ``comm_rate()`` of it, and what ``expenses(t)`` holds beyond the annuity-period charge
    on the payments is ``acq_expense_rate()`` of it, each to 1e-6 won: the twins of S's
    new business bear all three at ``t = 0``, the points bought later in their month of
    sale, and the points already in payment never, though on the valuation clock their
    row 0 is ``t = 0``.  ``Immediate_KR_S`` charges all three at ``t = 0`` on its count,
    which on a point bought at the valuation date is the count bought, so the twins agree
    with S at any count.
    """
    table = sec_model.Data.model_point_table()
    bef_decr = _code(sec_model.Projection, "BEF_DECR")
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        sale = -table.at[point_id, "duration_mth"]
        premium = p.prem_pp() * p.policy_count()
        assert [p.premiums(t) for t in ts] == pytest.approx(
            [premium if t == sale else 0.0 for t in ts], abs=1e-6), point_id
        assert [p.commissions(t) for t in ts] == pytest.approx(
            [p.comm_rate() * premium if t == sale else 0.0 for t in ts], abs=1e-6)
        acq = [p.expenses(t) - p.pols_if_at(t, bef_decr) * p.annuity_charge_rate()
               * p.annuity_pp(t) * p.payment_factor(t) for t in ts]
        assert acq == pytest.approx([p.acq_expense_rate() * premium if t == sale else 0.0
                                     for t in ts], abs=1e-6), point_id
        assert (sale in ts) == (sum(p.premiums(t) for t in ts) > 0.0), point_id


def test_the_contract_s_events_fall_on_the_policy_clock(sec_model):
    """The floor's steps, the guarantee's end, the final year, the maturity and the
    limiting age fall on the policy clock, wherever the frame opens (R1a).

    ``Immediate_KR_S`` reads each at a ``t`` that is a policy month only on a point bought
    at ``t = 0``.  On the female inheritance shape on the floor-only basis in payment 60
    months, the floor of policy year 6, 1.00%, is credited from ``t = 0`` and the floor
    steps to 0.75% at ``t = 60``, policy month 120; in payment 121 months, 0.75% from
    ``t = 0``.  The anchor in the guarantee's last month weights its payment at 1 and lets
    the cohort dead inside the guarantee exit at once at ``t = 0``, and from its end, in
    payment 120 months, weights it at survival, its exits the deaths.  The inheritance
    shape in payment 13 months surrenders at 2% a year to policy month 107, ``t = 94``,
    and not from 108, its final policy year, where the point in payment 108 months never
    surrenders.  Its 만기보험금 falls in policy month 119: at ``t = 0`` on the point in
    payment 119 months, and at ``t = 132`` on the point bought 13 months on.  And the
    female life in payment 360 months, at the limiting age, dies with certainty within
    its last policy year, the twelve months of the frame.
    """
    floor = _row(sec_model, "derived", 8, 60)
    assert [floor.crediting_rate(t) for t in (0, 59, 60)] == [0.01, 0.01, 0.0075]
    assert _row(sec_model, "derived", 8, 121).crediting_rate(0) == 0.0075
    end = _row(sec_model, "derived", 1, 119)
    assert end.payment_factor(0) == 1.0 > end.lives_if(1)
    assert end.pols_exit(0) == end.policy_count() * (1.0 - end.lives_if(1)) > 0.0
    past = _row(sec_model, "derived", 1, 120)
    assert past.payment_factor(0) == past.lives_if(1) < 1.0
    assert past.pols_exit(0) == past.pols_death(0) > 0.0
    lapsing = _row(sec_model, "derived", 6, 13)
    assert [lapsing.lapse_rate(t) for t in (0, 94, 95)] == [0.02, 0.02, 0.0]
    final = _row(sec_model, "derived", 6, 108)
    assert {final.pols_lapse(t) for t in range(final.proj_len())} == {0.0}
    maturity = _code(sec_model.Projection, "MATURITY")
    due = _row(sec_model, "derived", 6, 119)
    assert due.claims(0, maturity) == (due.pols_if_at(0, _code(due, "BEF_DECR"))
                                       * due.obligation_if(1) * due.maturity_benefit())
    assert due.claims(0, maturity) > 0.0
    late = _row(sec_model, "future", 6, -13)
    assert late.claims(132, maturity) > 0.0 == late.claims(131, maturity)
    oldest = _row(sec_model, "derived", 5, 360)
    assert (oldest.proj_len(), oldest.age(0), oldest.mort_rate(0)) == (12, 110, 1.0)
    assert [oldest.mort_rate_mth(t) for t in (0, 11)] == [1.0 / 12.0, 1.0]
    assert oldest.lives_if(12) == 0.0 < oldest.lives_if(11)


def test_the_inception_identities_keep_the_policy_clock(sec_model):
    """The statements about inception hold on the policy clock, and the basis identity's
    residual is 0.0 on a contract in payment (KRLIB-SEC-PLAN.md §6.10, *Decided* 2).

    The exchange of the fund for the annuity is inception's event.  On a point bought at
    or after the valuation date it is the model's to state, its strike its own month's,
    and ``check_annuity_basis_resid`` is ``Immediate_KR_S``'s identity, a rounding about 0
    within ``val_tol`` of the premium.  On a point in payment it closed before the
    valuation date, where look-back stops, so the residual is exactly 0.0, as
    ``DIA_US_SEC``'s commutation residual is after its exercise, and the strike is the one
    the point carries, on every month of the frame on the life shape.  The premium's split
    at inception, a statement about inception too, holds on every point.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        resid = p.check_annuity_basis_resid()
        if p.duration_mth_init() > 0:
            assert resid == 0.0 and type(resid) is float, point_id
            if p.shape() == "life":
                assert {p.annuity_pp(t) for t in range(p.proj_len())} == {
                    p.annuity_pp_init()}, point_id
        else:
            assert abs(resid) < p.val_tol * p.prem_pp(), point_id
        assert p.check_annuity_basis() and p.check_premium_split(), point_id


HEADER = ("Immediate_KR_SEC - jeuksi yeongeum (single-premium immediate annuity), KRW, "
          "monthly grid, boheom nai, t = 0 the valuation date")
ANCHOR = ("M60 jongsin yeongeum-hyeong (life annuity), bojeung jigeup gigan (guaranteed "
          "period) 10 years, single premium 100,000,000 KRW, crediting basis decl_2017")
INHERITANCE = ("M60 sangsok yeongeum-hyeong mangi-hyeong (inheritance, term), boheom gigan "
               "(benefit term) 10 years, single premium 100,000,000 KRW, crediting basis "
               "decl_2017, retention as {}, lapse 2.00% p.a.")


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be bought at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "bought at the valuation date, t = 0"
    return (f"in payment {d} months: policy year {p.policy_year(0)}, boheom nai "
            f"{p.age(0)}, {p.pols_if(0):.6f} obligations open")


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed, every point projects what the committed table projects,
    in ``result_cf`` and ``result_pols``, to 1e-12, and ``run_sec.py``, run beside that
    extract, prints the point without saying where it came from.  On every shipped row in
    payment ``source_mth`` equals ``duration_mth``, so a formula that read the one for the
    other would pass every test that leaves ``duration_mth`` as generated.  And a refusal
    names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for key, base_key in zip(point_keys(model), point_keys(sec_model)):
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            del mine, base
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "IA-000001-M14"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 14).pols_if(0)
    assert out.splitlines()[:3] == [
        HEADER,
        f"model point {label}: IA-000001-M14 - {ANCHOR}",
        f"at the valuation date: in payment 14 months: policy year 2, boheom nai 61, "
        f"{count:.6f} obligations open"]
    last = extract.index[extract["policy_id"] == "IA-000001-M611"][0]
    moved = _set("duration_mth", [last], 612)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 612 is at or past the end of the frame, "
                 f"policy month 612")
    finally:
        _release_all(model)
        model.close()


# The columns no cell or check reads (JPLIB-SEC-PLAN.md §4, *Decided at the review of the
# Close's first part*, its first item: a column nothing reads is accepted, and the page
# names it).  ``Data`` refuses by name a table without any column a formula or a check
# reads, as the malformed cases hold, and accepts one without any other; and the page says
# which of those it names ``run_sec.py``'s report reads.

# The count words that number a page's list, "four" before four names, "the three" before
# the generator's three.
COUNT_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
               "eight": 8, "nine": 9}

# The words before the generator's columns in a page's list, which its sentences on
# run_sec.py's report then call "them", "those three" or "the first three of those".
GENERATOR_WORDS = "that record where the generator took each shipped row from"


def _page_paragraph():
    """``model-sec.md``'s paragraph that opens "The model reads every column", its lines
    joined."""
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    (paragraph,) = [p for p in page.split("\n\n")
                    if p.startswith("The model reads every column")]
    return " ".join(paragraph.split())


def _page_lists():
    """Each "every column" of the paragraph, as ``(file, list)``: the file named after it,
    or :data:`TABLE` where it names none, and the text between the "but" that follows it
    and the next colon, empty where no "but" follows."""
    return [(found.group(1) or TABLE, found.group(2) or "")
            for found in re.finditer(r"every column(?: of `([^`]+)`)?(?: but ([^:]*):)?",
                                     _page_paragraph())]


def _page_unread():
    """The columns ``model-sec.md`` names as read by no cell or check, ``{file: [column]}``,
    each list's names in backticks, in the page's order (:func:`_page_lists`)."""
    return {file: re.findall(r"`([^`]+)`", listed) for file, listed in _page_lists()}


def _page_miscounts():
    """Each count word of a list that does not number the names after it there, as
    ``(file, word, names)``."""
    wrong = []
    for file, listed in _page_lists():
        for word in re.finditer(r"\b(" + "|".join(COUNT_WORDS) + r")\b", listed):
            names = re.findall(r"`([^`]+)`", listed[word.end():])
            if len(names) != COUNT_WORDS[word.group(1)]:
                wrong.append((file, word.group(1), names))
    return wrong


def _page_report(listed):
    """What the paragraph says ``run_sec.py``'s report does with each of ``listed``:
    ``(origin, names, not read, needed)``.

    Each clause of it, a full stop or a semicolon ending one, may say one of three things.
    That the report reads "them", "those three" or "the first three of those" "where the
    table has" a column, ``needed``: so many of the generator's columns, the names after
    :data:`GENERATOR_WORDS` in a list, from the first, ``origin``.  That the report names
    each point by a column: the listed columns it names, ``names``.  Or that the report
    "does not read" them, or "nor does the report": the listed columns it names.
    """
    generator = []
    for _, text in _page_lists():
        if GENERATOR_WORDS in text:
            generator = re.findall(r"`([^`]+)`", text.split(GENERATOR_WORDS, 1)[1])
    origin, names, unread, needed = [], [], [], None
    for clause in re.split(r"(?<=\.) |; ", _page_paragraph()):
        named = [column for column in re.findall(r"`([^`]+)`", clause) if column in listed]
        said = re.search(r"report reads (them|those (\w+)|the first (\w+) of those) "
                         r"where the table has `([^`]+)`", clause)
        if said is not None:
            count = said.group(2) or said.group(3)
            origin += generator[:COUNT_WORDS[count] if count else len(generator)]
            needed = said.group(4)
        elif "report names each point by" in clause:
            names += named
        elif "does not read" in clause or "nor does the report" in clause:
            unread += named
    return origin, names, unread, needed


def _named_in(source, columns):
    """Which of ``columns`` the Python ``source`` names as a string constant, sorted."""
    tree = ast.parse(textwrap.dedent(source))
    return sorted({node.value for node in ast.walk(tree)
                   if isinstance(node, ast.Constant) and isinstance(node.value, str)
                   and node.value in columns})


def _formulas_naming(model, columns):
    """``{"Space.cells": [column]}``: each formula of ``model`` that names one of
    ``columns`` as a string constant (:func:`_named_in`), every cells' of every space, the
    checks among them, and each space's own."""
    found, spaces = {}, list(model.spaces.values())
    while spaces:
        space = spaces.pop()
        spaces += space.spaces.values()
        formulas = {name: cells.formula for name, cells in space.cells.items()}
        formulas["its formula"] = space.formula
        for name, formula in formulas.items():
            named = [] if formula is None else _named_in(formula.source, columns)
            if named:
                found[f"{space.name}.{name}"] = named
    return found


def _columns(table):
    """A table's columns as its file holds them, a named index first."""
    return [*(name for name in table.index.names if name is not None), *table.columns]


def _refused_without(file, committed, cases):
    """The columns of ``file`` that ``cases`` hold a table refused without, by name.

    A case holds one where its message is that the file has no such column, the file
    named by ``{file}`` or by its own name; its edit, applied to the ``committed`` file,
    must take out that column and no other; and no column is held twice.
    """
    refused = []
    for case, edit, message in cases:
        found = re.fullmatch(r"(?:\{file\}|" + re.escape(file) + r") has no (\w+) column",
                             message)
        if found is not None:
            gone = set(_columns(committed)) - set(_columns(edit(committed.copy())))
            assert gone == {found.group(1)}, (case, gone)
            refused.append(found.group(1))
    assert len(refused) == len(set(refused)), refused
    return refused


def _page_folder(tmp_path, drop):
    """A copy of the product directory whose table is the committed one without the
    columns ``drop`` names, ``run_sec.py`` beside the model; its SEC folder."""
    folder = _sec_inputs(tmp_path, _committed().drop(columns=drop))
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own table that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name (:data:`MALFORMED`), each
    case's edit taking its column out of the committed file.  They are the columns the page
    names, in the file's order, and each count word of a list numbers the names after it
    there.  No formula of the model, the checks' among them, names one of them as a string
    constant, and ``run_sec.py`` names, of them, those the page says its report reads and
    no other, the page saying of each once whether the report reads it.  Read on the
    committed table without every column the page names, the model answers every ``Data``
    cell that takes no argument and projects its first point in payment.

    The full grid, on that table, projects every committed point with its checks, each
    passing, and runs ``run_sec.py`` as the page says it runs: on the table without every
    column the page names but those the report names a point by, for the first point in
    payment and ``--block``, which it prints without saying where a row came from; on the
    table without every column the page names, meeting ``KeyError`` where the report names
    a point by one; and on the committed table without each column the report reads, alone,
    meeting ``KeyError`` naming it, but for the column the report reads the generator's
    others only where the table has, without which the point prints without saying where
    its row came from.
    """
    committed = _committed()
    refused = _refused_without(TABLE, committed, MALFORMED)
    unread = [column for column in _columns(committed) if column not in refused]
    assert _page_unread() == {TABLE: unread}, (_page_unread(), unread)
    assert _page_miscounts() == [], _page_miscounts()
    origin, names, not_read, needed = _page_report(unread)
    assert sorted(origin + names + not_read) == sorted(unread), (origin, names, not_read)
    runner = (model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8")
    assert _named_in(runner, unread) == sorted(origin + names), _named_in(runner, unread)
    model = mx.read_model(_page_folder(tmp_path / "unread", unread), name=_name("unread"))
    try:
        assert _formulas_naming(model, unread) == {}
        for cell in model.Data.cells.values():
            if not cell.parameters:
                cell()
        table = model.Data.model_point_table()
        first = table.index[table["duration_mth"] > 0][0]
        if grid == "core":
            _point(model, first).result_cf()
        else:
            for key, label in zip(point_keys(model), table.index):
                found = sweep(projection(model, key))
                failed = [name for name, value in found.items()
                          if name.startswith("check_") and value is not True]
                assert not failed, (label, failed)
                _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid == "core":
        return
    runs = [("named", [column for column in unread if column not in names],
             (str(first), "--block"), None)]
    if names:
        runs.append(("unread", unread, (str(first), "--block"), names))
    for column in origin + names:
        runs.append((column, [column], (str(first),),
                     None if column == needed else [column]))
    for tag, drop, modes, missing in runs:
        script = _page_folder(tmp_path / tag, drop).parent / "run_sec.py"
        for mode in modes:
            done = _run_sec(script, mode, check=False)
            said = done.stderr.decode(errors="replace").strip().splitlines()[-1:]
            if missing is None:
                assert done.returncode == 0, (tag, mode, said)
                head = done.stdout.decode(errors="replace").splitlines()[1]
                assert "(S's " not in head, (tag, mode, head)
            else:
                assert done.returncode != 0, (tag, mode)
                assert said[0] in [f"KeyError: '{c}'" for c in missing], (tag, mode, said)


def test_run_sec_prints_a_point_and_the_block(sec_model):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "jeuksi yeongeum", the shapes "jongsin yeongeum-hyeong", "sangsok
    yeongeum-hyeong" and "hwakjeong-gigan yeongeum-hyeong", the age basis "boheom nai",
    amounts in KRW, as ``run.py`` prints ``Immediate_KR_S``.  The numbers are the model's.
    The anchor, the runner's default, with its lines at the valuation date, each asserted
    whole, so that a longer number cannot pass for the one asserted, and its first twelve
    rows of cash flows and of counts, probabilities and the fund.  Point 11, the anchor in
    payment 14 months, with its fund and its strike carried; point 21, the inheritance
    shape as ordered in payment 60 months, its annuity re-struck from the fund carried; and
    point 28, the inheritance shape to be bought 13 months on: each with the lines that say
    where its row came from and where it stands, which only the committed table's
    generator columns can say.  And the block: a line for each of the 29 points, in table
    order, its first twelve rows, which must be the committed points' frames summed row by
    row, as this test sums them, and those frames summed into projection years, each
    year's obligations those open in its first month.  Nothing else runs the runner on the
    committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER,
        f"model point 1: IA-000001 (S's IA-000001) - {ANCHOR}",
        "at the valuation date: bought at the valuation date, t = 0",
        "proj_len = 612 months from the valuation date (t = 0..611); the frame ends at "
        "policy month 612"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    paying, ordered = _row(sec_model, "derived", 1, 14), _row(sec_model, "derived", 7, 60)
    for point_id, lines in (
            ("11", [HEADER,
                    f"model point 11: IA-000001-M14 (S's IA-000001 at its month 14) - "
                    f"{ANCHOR}",
                    f"at the valuation date: in payment 14 months: policy year 2, boheom "
                    f"nai 61, {paying.pols_if(0):.6f} obligations open",
                    "proj_len = 598 months from the valuation date (t = 0..597); the frame "
                    "ends at policy month 612",
                    f"gyeyakja jeongnimaek (account value) at t = 0: "
                    f"{paying.av_pp_init():,.0f} KRW, carried",
                    f"yeongeum wolaek (monthly annuity) at t = 0: "
                    f"{paying.annuity_pp_init():,.0f} KRW, struck at commencement, "
                    f"carried"]),
            ("21", [HEADER,
                    f"model point 21: IA-000007-M60 (S's IA-000007 at its month 60) - "
                    f"{INHERITANCE.format('ordered')}",
                    f"at the valuation date: in payment 60 months: policy year 6, boheom "
                    f"nai 65, {ordered.pols_if(0):.6f} obligations open",
                    "proj_len = 60 months from the valuation date (t = 0..59); the frame "
                    "ends at policy month 120",
                    f"gyeyakja jeongnimaek (account value) at t = 0: "
                    f"{ordered.av_pp_init():,.0f} KRW, carried",
                    f"yeongeum wolaek (monthly annuity) at t = 0: "
                    f"{ordered.annuity_pp(0):,.0f} KRW, re-struck from the fund carried"]),
            ("28", [HEADER,
                    f"model point 28: IA-000006-F13 (S's IA-000006, bought 13 months on) - "
                    f"{INHERITANCE.format('designed')}",
                    "at the valuation date: to be bought at t = 13, 13 months after the "
                    "valuation date",
                    "proj_len = 133 months from the valuation date (t = 0..132); the frame "
                    "ends at policy month 120"])):
        assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [projection(sec_model, key) for key in point_keys(sec_model)]
    assert out.splitlines()[:len(points) + 2] == [
        HEADER, "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<16} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(table.index, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", [block.at[12 * (y - 1), "pols_if"] for y in annual.index])
    assert annual.head(12).round(2).to_string() in out


# run_sec.py run as though it sat at /m/products/immediate_annuity, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/immediate_annuity/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changed nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root,
    beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the
    library build as the source repository does; at stage ``"E"`` it stopped there with
    the tool's message that the model had no ``sample_sec.py``, and from the C step on it
    builds and runs (:func:`test_run_sec_prints_the_compiled_model_as_it_prints_modelx`).
    A product directory taken out of its library has no tool above it, wherever it is put:
    beside a copy of the model and its inputs, and in a ``products/`` folder whose parent
    carries no tool.  Each must exit nonzero having printed nothing, and say why.  Neither
    needs modelx-cython, since neither gets as far as building.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    copy = _sec_inputs(tmp_path / "copy", _committed()).parent / "run_sec.py"
    shutil.copy(runner, copy)
    shallow = tmp_path / "shallow.py"
    shallow.write_text(SHALLOW_RUN, encoding="utf-8")
    for args in ((copy, "1", "--cython"), (shallow, runner)):
        done = _run_sec(*args, check=False)
        stderr = done.stderr.decode(errors="replace")
        assert done.returncode != 0 and done.stdout == b"", stderr
        assert "is in no library that carries one, so it cannot build" in stderr, stderr


def test_the_runner_sums_the_block_as_groupby_does(sec_model):
    """``run_sec.py``'s running sum of the block is pandas' ``groupby`` sum, bit for bit.

    A block run keeps one point's frame at a time, so it sums the frames as it goes,
    compensated, with ``add``, so that the block is the frames concatenated and summed by
    ``t``, as a runner that kept every point would, to the last bit.  The printed block, to
    two decimals, cannot show a last bit, so ``add`` itself is read from the runner, which
    runs the model when imported, and run here on the committed points' frames.  A plain
    running sum differs from ``groupby``'s on them, so the comparison can fail.
    """
    tree = ast.parse((model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8"))
    found = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name == "add"]
    assert len(found) == 1
    space = {}
    exec(compile(ast.Module(found, []), "run_sec.py", "exec"), space)
    frames = [projection(sec_model, key).result_cf() for key in point_keys(sec_model)]
    columns = list(frames[0].columns)
    rows = max(len(frame) for frame in frames)
    total, compensation = np.zeros((rows, len(columns))), np.zeros((rows, len(columns)))
    plain = np.zeros((rows, len(columns)))
    for frame in frames:
        space["add"](total, compensation, frame[columns].to_numpy())
        plain[:len(frame)] += frame[columns].to_numpy()
    want = pd.concat(frames).groupby(level="t").sum()[columns].to_numpy()
    assert np.array_equal(total, want)
    assert not np.array_equal(plain, want)


def _docs(model):
    """``(where, docstring)`` for the model, each Space and each cells, blanks as ``""``."""
    yield "model", model.doc or ""
    for space in model.spaces.values():
        yield space.name, space.doc or ""
        for cells in space.cells.values():
            yield f"{space.name}.{cells.name}", cells.doc or ""


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans.  A name is an identifier
    outside the parentheses of the column, ``mort_rate_at_age`` of ``mort_rate_at_age(x)``.
    """
    lines = doc.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("Notes symbol"))
    start, end = [m.span() for m in re.finditer("=+", lines[head + 1])][1]
    names = set()
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        bare = re.sub(r"\([^)]*\)", "", line[start:end])
        names.update(re.findall(r"[a-z_][a-z0-9_]*", bare))
    return names


_RULE = re.compile(r"^\s*=+(?:\s+=+)+\s*$")


def _table_overruns(doc):
    """The rows of the RST simple tables in ``doc`` that put text between two columns.

    A simple table's rule lines, runs of ``=`` apart, give its columns' spans, and a row
    whose text runs into the gap between two spans is what docutils rejects as a
    malformed table, dropping the whole table from the page.  Only the last column may run
    past its rule.  Each table runs from a rule line to the blank line that ends it.
    """
    lines, found, i = doc.splitlines(), [], 0
    while i < len(lines):
        if not _RULE.match(lines[i]):
            i += 1
            continue
        spans = [m.span() for m in re.finditer("=+", lines[i])]
        gaps = set()
        for (_, end), (start, _) in zip(spans, spans[1:]):
            gaps.update(range(end, start))
        i += 1
        while i < len(lines) and lines[i].strip():
            taken = {j for j, ch in enumerate(lines[i]) if ch != " "}
            if not _RULE.match(lines[i]) and taken & gaps:
                found.append(lines[i].strip())
            i += 1
    return found


# What only Immediate_KR_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from inception
# and t = 0 the first policy month; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.Immediate_KR_S\.|``t`` counts \*\*completed policy months"
                   r"|``t = 0`` is the\s+first policy month"
                   r"|first projected (?:year|period|month)|``t >= 12``|``t == 0``")


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent, and fails there
    under ``KRLIB_REQUIRE_DOCUTILS=1``; the column check in the docstrings' test runs
    everywhere.
    """
    core = pytest.importorskip("docutils.core")
    faults = []
    for where, doc in _docs(sec_model):
        stream = io.StringIO()
        core.publish_doctree(re.sub(r":[a-z]+:`", "`", inspect.cleandoc(doc)),
                             settings_overrides={"report_level": 2, "halt_level": 5,
                                                 "warning_stream": stream})
        faults += [f"{where}: {line}" for line in stream.getvalue().splitlines()
                   if re.search(r"\((WARNING|ERROR|SEVERE)/", line)]
    assert not faults, f"{len(faults)} docutils messages, first:\n  " + "\n  ".join(
        faults[:10])


# ---------------------------------------------------------------------------
# Beside S: T6, result_pols, the committed rows, the count and K14's history tests.
# Every test that reads S as shipped, swept, is in this class, whose fixture it is, so that
# S is closed as it ends (s_model).

# The tables the K14 tests set at the valuation date: the representative basis's declared
# rate raised from 2.50% to 3.00% on every band, and every mortality rate but the limiting
# age's certain death 15% lighter, as a revision of the 개인연금사망률 would make it.
DECLARED = 0.03
LIGHTER = 0.85
REVISED = {
    CREDIT: _written("decl_rate", DECLARED, _key_is("basis_id", "decl_2017")),
    MORT: lambda t: t.assign(mort_rate=t["mort_rate"].where(
        t["mort_rate"] >= 1.0, t["mort_rate"] * LIGHTER)),
}

# The S point and month restated by the count-issued test: the inheritance shape as
# designed in payment 13 months, committed point 18, every opening column of its shape
# below 1.
ISSUED_TWICE = (6, 13)


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, the count S squares, and K14's
    history tests: the tests that read ``s_model``."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` is what Immediate_KR_S and its table generate
        today.

        Every row and column, the text cells and the four opening-state columns included:
        an edit to an S row the table copies or derives from, or to an S formula a row's
        state is read from, fails here until ``python tools/gen_sec_points.py
        Immediate_KR_SEC`` regenerates it, in the same commit.  Text and integers compare
        exactly, and a float by its value, to 1e-12, because the text the writer picks for
        a computed float depends on the platform's parser (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_the_generator_counts_as_s_counts(self, s_model, tmp_path):
        """Generated from S counting 2 contracts on a point, the count is twice S's at 1,
        and the state per contract the same.

        S counts 1.0 on every shipped point, so a generator that wrote a count read per
        contract, or a state scaled by the count, which ``Immediate_KR_S``'s survival and
        persistency, opened at its count, would give, would match every committed row.
        Here S's point :data:`ISSUED_TWICE` counts 2.0, in a copy of S's table, and its row
        restated at the same month is generated from it and from the committed S: its
        ``policy_count`` is twice the committed S's, and its survival, its persistency and
        its fund the same, bit for bit, a count of 2 scaling S's numbers exactly.
        """
        point, month = ISSUED_TWICE
        table = _s_table().loc[[point]].assign(pols_if_init=2.0)
        twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                              name=_name("issued_twice"))
        try:
            spec = dataclasses.replace(SPEC, derived=((point, month),), future=())
            rows = {}
            for key, s in (("one", s_model), ("two", twice)):
                built, companions = build_sec_table(spec, s)
                assert companions == {}
                rows[key] = built[built["source_mth"] == month].iloc[0]
        finally:
            _release_all(twice)
            twice.close()
        one, two = rows["one"], rows["two"]
        assert two["policy_count"] == 2.0 * one["policy_count"] == 2.0
        for column in ("lives_if_init", "surr_if_init", "av_pp_init"):
            assert two[column] == one[column] < (1.0 if column != "av_pp_init" else 1e8), (
                column)
        assert math.isnan(two["annuity_pp_init"]) and math.isnan(one["annuity_pp_init"])

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the
        spec's exempt), so it is compared here, on every twin, bought at the valuation
        date.  Every column S's report has agrees, to 1e-9 with no absolute floor, frames
        ending together, and ``pols_new_biz`` holds the count in the month of sale and 0 in
        every other.
        """
        table = sec_model.Data.model_point_table()
        twins = table.index[table["row_kind"] == "twin"].tolist()
        assert twins == sorted(s_model.Data.model_point_table().index)
        for point_id in twins:
            p = _point(sec_model, point_id)
            mine, theirs = p.result_pols(), _point(s_model, point_id).result_pols()
            assert list(mine.columns) == [theirs.columns[0], "pols_new_biz",
                                          *theirs.columns[1:]], point_id
            assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
            assert list(mine["pols_new_biz"]) == [
                p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id

    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model):
        """Each committed row in payment, or bought later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small survival only to that much of
        itself, so each committed row is compared with its S point frame by frame and cell
        by cell, at the shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item
        11): the sixteen rows in payment from their months, as the splice compares them,
        and the three bought later from S's month of sale, all to 1e-9 relative with no
        absolute floor but on the residuals (:func:`_compare`).
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found = []
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            month = int(table.at[point_id, "source_mth"])
            if kind == "twin":
                continue
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            exempt = SPLICE_EXEMPT if kind == "derived" else FUTURE_EXEMPT
            found += [f"point {point_id}: {line}" for line in _compare(
                _point(s_model, s_point), _point(sec_model, point_id), month, exempt)]
        assert not found, found[:20]

    def test_the_count_enters_once_where_immediate_kr_s_squares_it(self, sec_model,
                                                                   s_model, tmp_path):
        """The count weights every flow once, where ``Immediate_KR_S`` squares it
        (KRLIB-SEC-PLAN.md §6.10, *Decided* 7: S left as it is, SEC linear).

        ``Immediate_KR_S`` opens both its survival and its persistency at its count, so
        each product of the two meets the count twice: on the inheritance shape the
        obligation itself, and with it the payments.  Here the count enters once, through
        ``pols_if_at``, and the survival and the persistency are per contract.  S's
        inheritance point counting 2.0, read from a copy of S's table, pays four times its
        annuity at 1; its twin here counting 2.0 pays twice the committed twin's, and its
        obligations are twice too, at every month of the frame.
        """
        point = 6
        s_two = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                          model_points=_s_table().assign(
                                              pols_if_init=lambda t: t.index.map(
                                                  {point: 2.0}).fillna(1.0))),
                              name=_name("s_two"))
        sec_two = _read_edited(tmp_path / "sec", _set("policy_count", [point], 2.0))
        try:
            s_one, s_many = _point(s_model, point), _point(s_two, point)
            assert s_many.pols_if_init() == 2.0
            one, many = _point(sec_model, point), _point(sec_two, point)
            assert many.policy_count() == 2.0
            for column in ("pols_if", "annuity_payments"):
                theirs = s_many.result_cf()[column], s_one.result_cf()[column]
                mine = many.result_cf()[column], one.result_cf()[column]
                assert (theirs[0] == 4.0 * theirs[1]).all(), column
                assert (mine[0] == 2.0 * mine[1]).all(), column
                assert (mine[1] == theirs[1]).all(), column
            del s_one, s_many, one, many
        finally:
            for model in (sec_two, s_two):
                _release_all(model)
                model.close()

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_the_life_strike_is_read_from_the_model_point(self, tmp_path):
        """The 연금월액 the 종신연금형 struck at commencement is history, read and not
        recomputed, by every cell that pays it (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md
        §6.10 and §4, *Settled by Term's E step*: each reader of a history column is held
        by a K14 test).

        ``Immediate_KR_S`` strikes the life annuity from today's ``mort_table.csv`` and
        ``crediting_table.csv``, so a model that dropped the column and did the same would
        pass every test at the shipped tables, where the strike carried is the one today's
        tables give, to the bit.  With the declared rate raised to :data:`DECLARED` and the
        mortality table made :data:`LIGHTER` at the valuation date (:data:`REVISED`), on
        which today's tables strike the anchor 3.8% higher, the anchor in payment 14
        months, inside its guarantee, and in payment 330 months, past it, each pays the
        strike it carries, 403,369.60 won, in every month of its frame: ``annuity_pp(t)``
        is the strike, ``annuity_payments(t)`` the contracts on the books times the strike
        times the payment's weight, and the annuity-period charge in ``expenses(t)``,
        0.80% of the annuity, that payment's 0.80%, each exactly; where
        ``Immediate_KR_S`` read on the revised tables pays another from its month.  And the
        anchor bought at the valuation date strikes at the revised tables, as
        ``Immediate_KR_S`` does.  The revisions reach the fund from the valuation date on,
        credited at the revised rate, and the survival, decremented by the revised table,
        and reach back over no month already run: the opening state is the shipped tables'.
        """
        model = _read_edited(tmp_path / "sec", lambda t: t, edits=REVISED)
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=REVISED),
                          name=_name("revised_s"))
        try:
            committed = _committed()
            restruck = _point(s, 1)
            for month in (14, 330):
                p = _row(model, "derived", 1, month)
                carried = committed.at[_label(committed, "derived", 1, month),
                                       "annuity_pp_init"]
                assert restruck.annuity_pp(month) / carried - 1.0 == pytest.approx(
                    0.03835, abs=5e-6), month
                assert p.annuity_charge_rate() == 0.008
                bef_decr = _code(p, "BEF_DECR")
                ts = range(p.proj_len())
                assert {p.annuity_pp(t) for t in ts} == {carried}, month
                for t in ts:
                    count, weight = p.pols_if_at(t, bef_decr), p.payment_factor(t)
                    assert p.annuity_payments(t) == count * carried * weight, (month, t)
                    assert p.expenses(t) == (count * p.annuity_charge_rate() * carried
                                             * weight), (month, t)
                assert p.annuity_payments(0) > 0.0, month
                del p
            paying, bought = _row(model, "derived", 1, 14), _row(model, "twin", 1, 0)
            carried = paying.annuity_pp_init()
            assert bought.annuity_pp(0) == pytest.approx(restruck.annuity_pp(0), rel=1e-12)
            assert bought.annuity_pp(0) != carried
            j = (1.0 + DECLARED) ** (1.0 / 12.0) - 1.0
            assert paying.crediting_rate(0) == DECLARED
            assert paying.av_pp(1) == pytest.approx(
                paying.av_pp_init() * (1.0 + j) - carried, rel=1e-15)
            assert paying.lives_if(0) == paying.lives_if_init()
            assert paying.check_rate_level() and paying.check_av_roll_fwd()
            del paying, bought, restruck
        finally:
            for each in (s, model):
                _release_all(each)
                each.close()

    def test_the_fund_survival_and_persistency_are_read_from_the_model_point(self,
                                                                            tmp_path):
        """The fund, the survival and the persistency at the valuation date are history,
        read and not recomputed (K14; D6).

        On the revised tables (:data:`REVISED`), the certain shape in payment 60 months
        opens on the fund it carries and re-strikes its annuity from it at the revised
        rate, over the 60 months left of its term, where ``Immediate_KR_S`` read on the
        revised tables would have credited the fund at the revised rate from inception; and
        the inheritance shape in payment 13 months opens on the survival and the
        persistency it carries, where ``Immediate_KR_S`` read on the revised tables would
        have decremented the survival by the lighter table from inception.
        """
        model = _read_edited(tmp_path / "sec", lambda t: t, edits=REVISED)
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=REVISED),
                          name=_name("revised_s"))
        try:
            certain = _row(model, "derived", 9, 60)
            j = (1.0 + DECLARED) ** (1.0 / 12.0) - 1.0
            assert certain.av_pp(0) == certain.av_pp_init() != _point(s, 9).av_pp(60)
            assert certain.annuity_pp(0) == pytest.approx(
                certain.av_pp_init() / certain.annuity_factor_certain(60, j), rel=1e-15)
            inherit = _row(model, "derived", 6, 13)
            assert inherit.lives_if(0) == inherit.lives_if_init()
            assert inherit.lives_if_init() != _point(s, 6).lives_if(13)
            assert inherit.surr_if(0) == inherit.surr_if_init() < 1.0
            assert inherit.av_pp(0) == inherit.av_pp_init() != _point(s, 6).av_pp(13)
            del certain, inherit
        finally:
            for each in (s, model):
                _release_all(each)
                each.close()

    def test_each_opening_state_is_read_by_value(self, tmp_path):
        """Each opening-state column is read as the table holds it, at ``t_entry()`` (D6).

        The shipped columns are what S reaches, so a reader that recomputed one from S's
        formulas, or read another column, would pass on them.  Written with values no
        formula gives, on the anchor in payment 14 months and the inheritance shape in
        payment 13 months, each is read back exactly at ``t = 0``: a survival of 0.5, a
        fund of 10,000,000 and a strike of 123,456 won, paid in every month of the frame;
        and a persistency of 0.5.  And on the inheritance shape as ordered in payment 60
        months, whose fund the shipped state holds at the issue value, 95,030,000 won, a
        fund of 90,000,000 stands still at itself to the term's end, where the terminal
        check holds it to the fund carried: a check that held it to the issue value, as
        ``Immediate_KR_S``'s does, fails it.
        """
        committed = _committed()
        life = _label(committed, "derived", 1, 14)
        inherit = _label(committed, "derived", 6, 13)
        ordered = _label(committed, "derived", 7, 60)
        edit = _then(_set("lives_if_init", [life], 0.5),
                     _set("av_pp_init", [life], 10000000.0),
                     _set("annuity_pp_init", [life], 123456.0),
                     _set("surr_if_init", [inherit], 0.5),
                     _set("av_pp_init", [ordered], 90000000.0))
        model = _read_edited(tmp_path, edit)
        try:
            p, q, r = (_point(model, label) for label in (life, inherit, ordered))
            assert (p.lives_if(0), p.av_pp(0), p.surr_if(0)) == (0.5, 10000000.0, 1.0)
            assert {p.annuity_pp(t) for t in range(p.proj_len())} == {123456.0}
            assert q.surr_if(0) == 0.5 and q.lives_if(0) == committed.at[
                inherit, "lives_if_init"]
            assert r.av_pp(0) == 90000000.0 != r.av_pp_issue()
            assert r.av_pp(r.proj_len()) == pytest.approx(90000000.0, rel=1e-12)
            assert r.check_av_terminal() and r.check_av_roll_fwd()
            del p, q, r
        finally:
            _release_all(model)
            model.close()

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only Immediate_KR_S
        is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table and the
        obligation measure.  The symbol map in it maps every cell running in force adds,
        which are exactly the cells ``Immediate_KR_S`` lacks, and names nothing the model
        lacks: every name in it is a cell or a Reference.  No row of a simple table in any
        docstring puts text between two of its columns (:func:`_table_overruns`), which
        would drop the table from the rendered page.  And no docstring says what
        :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE,
                       "obligation"):
            assert phrase in flat["Projection"], phrase
        for phrase in ("mechanics demonstration", "external", "once per model"):
            assert phrase in flat["model"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s_model.Projection.cells))
        mapped = _mapped_cells(sec_model.Projection.doc)
        missing = [cells for cells in NEW_CELLS if cells not in mapped]
        assert not missing, f"the symbol map does not map {missing}"
        known = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
        unknown = sorted(mapped - known)
        assert not unknown, f"the symbol map names what the model lacks: {unknown}"
        overruns = {where: rows for where, rows in ((where, _table_overruns(doc))
                                                    for where, doc in _docs(sec_model))
                    if rows}
        assert not overruns, f"table rows that run into a column gap: {overruns}"
        stale = sorted(where for where, doc in flat.items() if STALE.search(doc))
        assert not stale, f"docstrings that describe Immediate_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a
        table reaches both models, and the two can never drift apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE}


# ---------------------------------------------------------------------------
# The C step's representation (KRLIB-SEC-PLAN.md §6.10, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array or a vector indexed by integers (USLIB-SEC-PLAN.md R5-R8); a
# timing and a kind are int codes (R9); and every sum Immediate_KR_S takes with Python's sum
# is written out as the loop sum runs (R12).  These tests hold the representation in
# modelx, with no compiler, in seconds: the compiled section after the fingerprint holds
# the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The life annuity's factor and the inception identity's present value sum their
# terms as Immediate_KR_S's sum() does, written out, so they are S's bits only where sum()
# compensates.  Python 3.11's sum() adds left to right, and there S's sums part from these
# on most points: the bit test holds the rest and skips the bits there, with this reason.
SUM_COMPENSATES = sum([0.1] * 10) == 1.0
SUM_311 = ("Python 3.11's sum() adds floats left to right, without the compensation it has "
           "from 3.12, so the sum written out here is not its bits; the rest was held")


def _hold_the_sums_bits():
    """Skip the rest of the calling test, naming Python 3.11 (:data:`SUM_311`), where
    ``sum()`` adds floats left to right (:data:`SUM_COMPENSATES`); return where it
    compensates, so that the test goes on to hold the bits."""
    if not SUM_COMPENSATES:
        pytest.skip(SUM_311)


def test_the_sums_bits_skip_only_where_sum_adds_left_to_right(monkeypatch):
    """The guard of the sums' bits skips where, and only where, ``sum()`` adds left to
    right.

    :data:`SUM_COMPENSATES` must be ``sum()``'s own answer on this interpreter, which
    ``math.fsum``, rounding once, gives too: 1.0 for ten tenths where ``sum()``
    compensates, as from Python 3.12, and not on Python 3.11.  So the bits are held
    wherever ``sum()`` compensates; inverted, the guard would skip them there without a
    word, CI running this module on Python 3.13 alone.  And :func:`_hold_the_sums_bits`
    goes on where :data:`SUM_COMPENSATES` holds, and skips, naming Python 3.11, where it
    does not.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    module = sys.modules[__name__]
    monkeypatch.setattr(module, "SUM_COMPENSATES", True)
    try:
        _hold_the_sums_bits()
    except pytest.skip.Exception as err:
        pytest.fail(f"the guard skips where sum() compensates: {err}")
    monkeypatch.setattr(module, "SUM_COMPENSATES", False)
    with pytest.raises(pytest.skip.Exception, match="Python 3.11's sum"):
        _hold_the_sums_bits()


def _plain(terms):
    """``terms`` added left to right from ``0``, as Python 3.11's ``sum`` adds them."""
    total = 0
    for x in terms:
        total = total + x
    return total


def _compensated(terms):
    """``terms`` added as Python's ``sum`` adds floats from 3.12, written out here, so that
    it is the same on any Python: the int 0 plus the first term, then Neumaier's loop, the
    rounding error of each addition carried and added back once at the end, unless it is
    not a finite number (CPython's ``builtin_sum_impl``)."""
    terms = iter(terms)
    total = 0
    for x in terms:
        total = total + x
        break
    c = 0.0
    for x in terms:
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c and math.isfinite(c):
        total = total + c
    return total


def _variant_twins(tmp_path):
    """S on its table with the :data:`VARIANTS` appended, read from a copy, and SEC on the
    twins the generator builds of it, each S point's bought at the valuation date under
    its own ``point_id``: ``(s, sec)``, both for the caller to release and close."""
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants()),
                      name=_name("twins_s"))
    spec = dataclasses.replace(SPEC, derived=(), future=())
    twins, companions = build_sec_table(spec, s)
    assert companions == {}
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins), name=_name("twins"))
    return s, sec


def _annuity_terms(sp):
    """The terms ``Immediate_KR_S``'s ``annuity_factor`` sums on S point ``sp``, in its
    order; and on a twin of this model, ``sp`` the twin's ItemSpace, the terms its loop
    adds, keyed by the policy month from inception."""
    rate = (sp.crediting_rate_mth_py(1) if "crediting_rate_mth_py" in sp.cells
            else sp.crediting_rate_mth(0))
    v = 1.0 / (1.0 + rate)
    months = sp.end_mth() if "end_mth" in sp.cells else sp.proj_len()
    return [v ** (k + 1) * sp.pricing_factor(k) for k in range(months)]


def _basis_terms(sp):
    """The terms ``Immediate_KR_S``'s ``check_annuity_basis_resid`` sums on S point ``sp``,
    in its order; and on a twin of this model, the terms its loop adds."""
    months = sp.end_mth() if "end_mth" in sp.cells else sp.proj_len()
    return [sp.annuity_pp(k) * sp.pricing_factor(k) * sp.disc_factor(k + 1)
            for k in range(months)]


def _basis_resid(sp, total):
    """``Immediate_KR_S``'s inception identity's residual on point ``sp``, its sum
    ``total``, the rest of the residual S's own arithmetic in S's order: S's
    ``av_pp_init()``, the issue value, is this model's ``av_pp_issue()``."""
    built = total
    if sp.shape() == "inheritance":
        built += sp.maturity_benefit() * sp.disc_factor(sp.annuity_term_mths())
    issued = sp.av_pp_issue() if "av_pp_issue" in sp.cells else sp.av_pp_init()
    return built - issued - sp.retention_shortfall_pp()


def test_the_sums_are_s_sums_bit_for_bit(tmp_path):
    """The two sums ``Immediate_KR_S`` takes with ``sum`` are S's floats to the last bit.

    S sums with Python's ``sum``, which compensates from Python 3.12, Neumaier's
    improvement of Kahan's summation, and a compiled cell cannot call it, so each sum here
    is that loop written out (``Projection.annuity_factor``): the life annuity's factor,
    which strikes every life annuity bought at or after the valuation date, and the
    inception identity's present value, ``check_annuity_basis_resid``, on every shape.
    Nothing else sees the loops bit for bit: T1 and T2 compare to 1e-9, the fingerprint
    covers the reports alone, and C4 compares two engines that run the same loop; and a
    plain sum leaves every check closing.  So, on every twin of S's points and of the ten
    variants (:func:`_variant_twins`), each is compared with S's by ``float.hex``: the
    factor on every life twin, and the identity's residual on every twin.

    First, what rests on no ``sum``: each agrees with S's to 1e-12 of its sum, and both
    kinds are compared; and each is the sum of the twin's own terms, in their order, added
    as ``sum`` adds floats from 3.12, written out in this test (:func:`_compensated`), on
    any Python, so that the loop's order is the terms' and its compensation ``sum``'s.
    Then, where ``sum()`` adds left to right, on Python 3.11 (:data:`SUM_COMPENSATES`),
    S's sums are plain and these are not, and the bits skip, naming Python 3.11
    (:data:`SUM_311`).  Elsewhere every bit must agree with S's, and each sum S takes must
    part from a plain sum of the same terms on some twin, so that the comparison can fail
    (KRLIB-SEC-PLAN.md §6.10, *C*, *Sums*: a plain loop parts from the factor on every
    life point and from the identity on most).
    """
    rows, apart_plainly = [], {"annuity_factor": 0, "check_annuity_basis_resid": 0}
    s, sec = _variant_twins(tmp_path)
    try:
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            terms = _basis_terms(sp)
            rows.append(("check_annuity_basis_resid", label,
                         p.check_annuity_basis_resid(), sp.check_annuity_basis_resid(),
                         _basis_resid(p, _compensated(_basis_terms(p))),
                         sum(abs(x) for x in terms)))
            apart_plainly["check_annuity_basis_resid"] += (
                _basis_resid(sp, _plain(terms)) != sp.check_annuity_basis_resid())
            if sp.shape() == "life":
                terms = _annuity_terms(sp)
                rows.append(("annuity_factor", label, p.annuity_factor(),
                             sp.annuity_factor(), float(_compensated(_annuity_terms(p))),
                             sp.annuity_factor()))
                apart_plainly["annuity_factor"] += _plain(terms) != sp.annuity_factor()
            del p, sp
            _release(sec, key)
        assert {row[0] for row in rows} == set(apart_plainly), rows[:2]
        assert all(abs(mine - want) <= 1e-12 * scale
                   for _, _, mine, want, _, scale in rows), "a sum parts from S's"
        assert all(written == mine for _, _, mine, _, written, _ in rows), (
            "a sum here is not its terms added as sum() adds them from 3.12")
        _hold_the_sums_bits()
        apart = [f"{kind}, point {label}: {mine!r}, S {want!r}"
                 for kind, label, mine, want, _, _ in rows
                 if float(mine).hex() != float(want).hex()]
        assert not apart, f"{len(apart)} sums apart: {apart[:10]}"
        assert all(apart_plainly.values()), apart_plainly
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each payout shape; each sex, on the life shape, whose mortality the sex's
# row is read by; each retention basis, on the inheritance shape, which reads it; each
# crediting basis; and the numbers Immediate_KR_S reads with int, the issue age and the
# term, written as floats, which Data reads by value: a fraction Data refuses (its rule 7),
# so the decodes meet none.
DECODED = [
    (1, {"shape": "life"}), (6, {"shape": "inheritance"}), (9, {"shape": "certain"}),
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (6, {"retention_basis": "as_designed"}), (7, {"retention_basis": "as_ordered"}),
    (6, {"crediting_basis": "decl_2017"}), (8, {"crediting_basis": "min_guar"}),
    (1, {"age_at_entry": 75.0}), (9, {"annuity_term": 20.0}),
]

# The cells each decoded point is compared on, Immediate_KR_S's own, which read the text or
# the number themselves, and their decodes here, each against S's reading of the text.
DECODING_CELLS = ("shape", "sex", "retention_basis", "crediting_basis", "age_at_entry",
                  "annuity_term", "prem_pp", "acq_charge_rate", "admin_charge_rate",
                  "risk_prem_rate", "comm_rate", "acq_expense_rate", "annuity_charge_rate",
                  "db_rate", "decl_rate", "maturity_benefit", "retention_shortfall_pp")
DECODES = {"shape_code": lambda s: ("life", "inheritance", "certain").index(s.shape()),
           "is_life": lambda s: s.shape() == "life",
           "is_inheritance": lambda s: s.shape() == "inheritance",
           "is_certain": lambda s: s.shape() == "certain",
           "sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_as_ordered": lambda s: s.retention_basis() == "as_ordered",
           "basis_code": lambda s: sorted(set(s.data.crediting_table()["basis_id"])).index(
               s.crediting_basis())}


def test_every_decode_is_immediate_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Immediate_KR_S``'s cells read
    it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels, the charges
    of each shape and the declared rate of each basis among them; each decode of
    :data:`DECODES` is S's comparison of the text, as an int or a bool, the basis's
    number its place among the table's bases in their sorted order; each number S reads
    with ``int``, the issue age and the term, written as a float, is S's ``int`` of its
    column; the floor of every policy year a frame reads, 1 to 66, is S's band scan's for
    the point's basis, ``min_guar_rate_py``; and the sex's row of the mortality array,
    ``sex_code()``, holds S's rate for that sex at every age of the table, at the age less
    the table's first, so that ``mort_rate_at_age`` is S's at every age a frame reads.  T1
    and the splice see these through the cells that use them, at the values their points
    carry; this sees every value, on its own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"IA-8{i:05d}")
        row.index = pd.Index([i], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("decoded_s"))
    sec = None
    found = []
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=())
        twins, companions = build_sec_table(spec, s)
        assert companions == {}
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins), name=_name("decoded"))
        mort = s.Data.mort_table()
        array = sec.Data.mort_table_array()
        first, last = sec.Data.mort_age_first(), sec.Data.mort_age_last()
        for (base, changes), key, label in zip(DECODED, point_keys(sec), table.index):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), projection(sec, key)
            for cell in DECODING_CELLS:
                want, got = sp.cells[cell](), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            for y in range(1, 67):
                want = sp.min_guar_rate(12 * (y - 1))
                if p.min_guar_rate_py(y) != want:
                    found.append(f"{case}: min_guar_rate_py({y}) is "
                                 f"{p.min_guar_rate_py(y)!r}, S's {want!r}")
            row = p.sex_code()
            for a in range(first, last + 1):
                want = mort.loc[(sp.sex(), a), "mort_rate"]
                if array[row, a - first] != want:
                    found.append(f"{case}: mort_rate row {row} at age {a} is "
                                 f"{array[row, a - first]!r}, S's rate {want!r}")
            del sp, p
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


def test_each_reader_refuses_a_key_outside_its_table_at_both_ends(sec_model, tmp_path):
    """Each table is held whole, and its one reader refuses a key outside it, by name, at
    both ends.

    ``Data`` holds the mortality table by sex and age from its first age, 40 as shipped,
    to its last, 110, padding nothing (:func:`test_the_mortality_array_is_held_from_the_
    table_s_first_age`), so nothing in it is NaN; the crediting table's bands line by line,
    each band's basis, ends and floor, and its declared rate by basis; and the charge
    table's rates by shape, three each.  None holds a cell no file does.

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its table before it reads it, at both ends, naming the point and the key: an attained
    age below the mortality table's first and past its last, which below the first would
    otherwise read the array held from its first age at a negative index; a policy year
    whose floor no band holds, 0, below the first band, and one past the basis's last band,
    on a copy of the table whose last band ends at 20; and the declared rate of a basis the
    table lacks, whose number is -1, on the point that names it, every other point
    projecting.
    """
    data = sec_model.Data
    first, last = data.mort_age_first(), data.mort_age_last()
    assert (first, last) == (40, 110)
    array = data.mort_table_array()
    assert array.shape == (2, last - first + 1) and not np.isnan(array).any()
    n = data.band_count()
    assert n == len(data.crediting_table()) == 6
    for name in ("band_basis", "band_from", "band_to", "band_floor"):
        assert data.cells[name]().shape == (n,) and not np.isnan(
            data.cells[name]().astype(float)).any(), name
    assert data.decl_rate().shape == (2,) and not np.isnan(data.decl_rate()).any()
    for name in ("acq_charge_rate", "admin_charge_rate", "risk_prem_rate", "comm_rate",
                 "acq_expense_rate", "annuity_charge_rate", "db_rate"):
        assert data.cells[name]().shape == (3,), name
    extract = _extract()
    anchor = extract.index[extract["policy_id"] == "IA-000001-M14"][0]
    certain = extract.index[extract["policy_id"] == "IA-000010"][0]
    model = mx.read_model(_sec_inputs(tmp_path / "extract", extract), name=_name("ends"))
    try:
        p = _point(model, anchor)
        position = list(extract.index).index(anchor)
        assert p.point_id() == anchor != point_keys(model)[position] + 1
        for age in (first - 1, last + 1):
            _refused_exactly(lambda: p.mort_rate_at_age(age),
                             f"point_id {anchor}: mort_table.csv has no rate at attained "
                             f"age {age}")
        assert p.mort_rate_at_age(first) > 0.0 and p.mort_rate_at_age(last) == 1.0
        _refused_exactly(lambda: p.min_guar_rate_py(0),
                         f"point_id {anchor}: crediting_table.csv has no choejeo bojeung "
                         f"iyul band for its crediting_basis in policy year 0")
        assert p.min_guar_rate_py(66) == 0.0075
        del p
    finally:
        _release_all(model)
        model.close()
    ended = {CREDIT: _written("dur_to", 20, _band("decl_2017", 10))}
    model = mx.read_model(_sec_inputs(tmp_path / "ended", extract, ended),
                          name=_name("ended"))
    try:
        p = _point(model, certain)
        assert p.min_guar_rate_py(20) == 0.0075
        _refused_exactly(lambda: p.min_guar_rate_py(21),
                         f"point_id {certain}: crediting_table.csv has no choejeo bojeung "
                         f"iyul band for its crediting_basis in policy year 21")
        del p
    finally:
        _release_all(model)
        model.close()
    lacking = _set("crediting_basis", [anchor], "decl_2030")(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "lacking", lacking), name=_name("lacking"))
    try:
        p = _point(model, anchor)
        assert p.basis_code() == -1
        _refused_exactly(p.decl_rate, f"point_id {anchor}: crediting_table.csv has no "
                                      f"basis_id for its crediting_basis")
        _refused_exactly(lambda: p.min_guar_rate_py(1),
                         f"point_id {anchor}: crediting_table.csv has no choejeo bojeung "
                         f"iyul band for its crediting_basis in policy year 1")
        del p
        assert len(_point(model, certain).result_cf()) == 360
    finally:
        _release_all(model)
        model.close()


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# array, asked directly, is held from the table's first age (KRLIB-SEC-PLAN.md §4, *Decided
# at M2*, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, from its first, and pads
    nothing below it (KRLIB-SEC-PLAN.md §4, *Decided at M2*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), it is the
    shipped table's array, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first age moved; and the first point's frame is refused by name, by the
    mortality reader, its whole message held.  The compiled model's array and the first
    point's frame are held alike
    (:func:`test_the_compiled_mortality_array_is_held_from_the_table_s_first_age`).
    """
    shipped = sec_model.Data
    model = mx.read_model(temp_inputs(tmp_path, model_path(SEC),
                                      edits={MORT: _moved_mortality}),
                          name=_name("moved_mortality"))
    try:
        data = model.Data
        assert data.mort_age_first() == shipped.mort_age_first() + MOVED_AGES
        assert data.mort_age_last() == shipped.mort_age_last() + MOVED_AGES
        np.testing.assert_array_equal(data.mort_table_array(), shipped.mort_table_array())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, f"point_id {p.point_id()}: mort_table.csv has no "
                                      f"rate at attained age 60")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports and Data's own cells read.  Every other Data cell is a vector, an int or a
# float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_lines", "mort_table", "charge_table",
           "charge_rates", "crediting_table", "crediting_rates")


def _vector_kinds():
    """The Data docstring's table of its vectors, as {cell: "int64", "float64", "int" or
    "float"}.

    The table's first two columns, by the widths its rules give: every cell a row names,
    one to a row, and the dtype beside it.
    """
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    lines = ast.get_docstring(ast.parse(source)).splitlines()
    head = next(i for i, line in enumerate(lines) if line.split()[:2] == ["Cells", "dtype"])
    widths = [len(rule) for rule in lines[head - 1].split()]
    first, dtype = widths[0], slice(widths[0] + 2, widths[0] + 2 + widths[1])
    kinds = {}
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        for name in re.findall(r"(\w+)\(\)", line[:first]):
            assert name not in kinds, name
            kinds[name] = line[dtype].strip()
    return kinds


def test_each_data_vector_is_the_int64_or_float64_its_docstring_states(sec_model):
    """Every ``Data`` cell but the readers is the int64 or float64 array, the int or the
    float, that the Data docstring's table of its vectors states.

    That is what compiles to a typed memoryview or a C ``long long`` or ``double`` (the
    Data docstring): an array of bools, objects or text compiles as a Python object, and so
    does a count returned as a numpy int.  The typing guard, C3, finds that in the compiled
    model's declarations; this finds it in seconds, in every run, naming the cell.  And
    each vector is of R5's kind, int64 for ages, months, terms, codes, flags and keys,
    float64 for counts, amounts, rates and probabilities, as the table states it: a month
    held as a float64 reads the same numbers, and compiled reads a double through
    ``int()``, Python arithmetic, which neither C3 nor C5 sees.  Every cell is in the
    table, and every cell the table names is a cell.
    """
    data = sec_model.Data
    kinds = _vector_kinds()
    vectors = {name for name, cells in data.cells.items()
               if not cells.parameters and name not in READERS}
    assert set(kinds) == vectors, set(kinds) ^ vectors
    assert set(kinds.values()) == {"int64", "float64", "int"}, set(kinds.values())
    found = []
    for name, kind in kinds.items():
        value = data.cells[name]()
        if kind in ("int", "float"):
            if type(value) is not {"int": int, "float": float}[kind]:
                found.append(f"{name}: {type(value).__name__}, not an {kind}")
        elif not (isinstance(value, np.ndarray) and value.dtype == np.dtype(kind)):
            found.append(f"{name}: {getattr(value, 'dtype', type(value).__name__)}, not "
                         f"{kind}")
    assert not found, found
    assert set(READERS) < set(data.cells)


def _docstring_table(source, head_words):
    """A docstring's table, row by row: ``[[column text, ...], ...]``, the columns cut by
    the widths of the rule above the header that starts with ``head_words``, the last
    column running to the line's end, and a line whose first column is blank joined to the
    row above it, column by column."""
    lines = ast.get_docstring(ast.parse(source)).splitlines()
    head = next(i for i, line in enumerate(lines)
                if line.split()[:len(head_words)] == list(head_words))
    starts = [m.start() for m in re.finditer(r"=+", lines[head - 1])]
    rows = []
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        cells = [line[a:b].strip() for a, b in zip(starts, starts[1:] + [None])]
        if cells[0]:
            rows.append(cells)
        else:
            rows[-1] = [" ".join(x for x in (old, new) if x)
                        for old, new in zip(rows[-1], cells)]
    return rows


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[sex, age]`` the two sexes by the mortality table's ages, its first to its last,
    ``[shape]`` the three payout shapes, ``[basis]`` the crediting table's bases, ``[band]``
    its lines, and ``scalar`` an int, and the vector must have that shape.  The From
    column must name only columns of the table the vector reads, the model point table, or
    the mortality, charge or crediting table for theirs, or their values, and only files
    ``Data`` reads; and where it names one column alone, as read, or ``0.0 where blank``,
    the vector must be that column, element by element, the charge table's by shape in the
    shapes' order.  And the *Codes* table must list exactly the timings and the kinds, each
    with the value the model's Reference of that name holds and the cell it is a code of.
    A table the docutils build renders without a fault can still say what the model does
    not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    mort = data.mort_lines()
    charges = data.charge_table()
    credit = data.crediting_table()
    n = len(table)
    ages = data.mort_age_last() - data.mort_age_first() + 1
    shapes = {"[point]": (n,), "[sex, age]": (2, ages), "[shape]": (3,),
              "[basis]": (len(set(credit["basis_id"])),), "[band]": (len(credit),),
              "scalar": ()}
    files = {data.model_point_file, data.mort_table_file, data.charge_table_file,
             data.crediting_table_file}
    found = []
    for name, (dtype, shape, came) in rows.items():
        value = data.cells[name]()
        if shape not in shapes:
            found.append(f"{name}: the Shape {shape!r} is none this test knows")
        elif np.shape(value) != shapes[shape]:
            found.append(f"{name}: the Shape {shape} is {shapes[shape]}, the vector "
                         f"{np.shape(value)}")
        if not came:
            found.append(f"{name}: no From")
        for file in re.findall(r"\*([\w.]+\.csv)\*", came):
            if file not in files:
                found.append(f"{name}: From names {file}, which Data does not read")
        sources = ([charges.reset_index()] if shape == "[shape]"
                   else [credit] if shape in ("[basis]", "[band]")
                   else [mort] if shape == "[sex, age]" else [table])
        known = set()
        for frame in sources:
            known |= set(frame.columns) | {
                v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
                for v in frame[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"(\*charge_table\.csv\*'s )?``(\w+)``(, 0\.0 where blank)?",
                             came)
        if alone:
            column = alone.group(2)
            if alone.group(1):
                want = np.array([charges.loc[s, column]
                                 for s in ("life", "inheritance", "certain")],
                                dtype=dtype)
            else:
                cells = pd.to_numeric(sources[0][column], errors="coerce")
                want = cells.fillna(0.0).to_numpy(dtype=dtype)
            if not np.array_equal(value, want):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes] == [*TIMINGS, *KINDS], [c[0] for c in codes]
    for code, value, meaning in codes:
        cell = "pols_if_at" if code in TIMINGS else "claims"
        if int(value) != refs[code] or not meaning.startswith(f":func:`{cell}`"):
            found.append(f"*Codes*: {code} {value} {meaning!r}, the model's {code} "
                         f"{refs[code]}, a code of {cell}")
    assert not found, found


def test_every_parameterless_cell_returns_a_python_number(sec_model):
    """Every parameterless cell but the reporting ones returns a Python int, float or bool.

    R11: a ``Projection`` cell that reads a ``Data`` vector converts the element, ``int()``,
    ``float()`` or ``bool()``, so that modelx returns a Python number, as the compiled cell
    does, and not a numpy scalar, whose arithmetic and printing differ, and which C4
    compares as a kind of its own.  A conversion left out moves no number and still
    compiles, so it is asserted here: on every committed point, each parameterless cell
    outside :func:`kr_sec_support.reporting_cells` returns exactly an ``int``, a ``float``
    or a ``bool``, but ``annuity_factor`` off the life shape.  That one does what
    ``Immediate_KR_S``'s does on the S point the row was made from, and must: it raises
    S's own message off the life shape (:data:`ADMITTED_RAISES`), compared with S's
    outcome, and returns a float on every life point, so that the factor computed off its
    shape, which C4's full sweep asks on every row and no formula reads there, fails here
    (M16's review, finding 8).
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cell in space.cells.items()
                   if not cell.parameters and name not in reporting)
    assert {"point_id", "shape_code", "is_life", "is_inheritance", "is_certain",
            "sex_code", "is_as_ordered", "basis_code", "age_at_entry", "annuity_term",
            "prem_pp", "duration_mth_init", "policy_count", "lives_if_init",
            "surr_if_init", "av_pp_init", "annuity_pp_init", "decl_rate",
            "annuity_factor"} <= set(names)
    s_points = _s_table()
    s = mx.read_model(model_path(TWIN), name=_name("factor_s"))
    try:
        s_factor = {}
        for point_id, policy in s_points["policy_id"].items():
            outcome = _did(_point(s, point_id).annuity_factor)
            s_factor[policy] = (outcome if outcome[0] == "raised"
                                else ("ok", type(outcome[1]).__name__))
    finally:
        _release_all(s)
        s.close()
    raised = {text for kind, text in s_factor.values() if kind == "raised"}
    assert raised == {ADMITTED_RAISES[("annuity_factor", ())]}, s_factor
    assert ("ok", "float") in s_factor.values(), s_factor
    table = sec_model.Data.model_point_table()
    found, shapes = [], set()
    for key, label in zip(point_keys(sec_model), table.index):
        proj = projection(sec_model, key)
        for name in names:
            if name == "annuity_factor":
                outcome = _did(proj.annuity_factor)
                if outcome[0] == "ok":
                    outcome = ("ok", type(outcome[1]).__name__)
                want = s_factor[table.at[label, "source_policy_id"]]
                shapes.add((proj.shape(), outcome[0]))
                if outcome != want:
                    found.append(f"{key}: {name} {outcome}, S {want}")
                continue
            try:
                value = proj.cells[name]()
            except Exception as err:            # no raise but the factor's
                found.append(f"{key}: {name} raised {_raised(err)}")
                continue
            if type(value) not in (int, float, bool):
                found.append(f"{key}: {name} {type(value).__name__}")
    assert not found, found
    assert shapes == {("life", "ok"), ("inheritance", "raised"), ("certain", "raised")}, (
        shapes)


def _references(space):
    """The References a space's ``__init__.py`` assigns, a name to a literal value."""
    source = (model_path(SEC) / space / "__init__.py").read_text(encoding="utf-8")
    return {node.targets[0].id: node.value.value for node in ast.parse(source).body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and isinstance(node.value, ast.Constant)}


def _comment(file):
    """``file`` beside the model, and its comment lines joined into one line."""
    source = (model_path(SEC).parent / file).read_text(encoding="utf-8")
    return source, " ".join(line.lstrip("# ") for line in source.splitlines()
                            if line.startswith("#"))


def _longest_term():
    """The longest term ``Data.model_point_table`` holds the inheritance and certain shapes
    to, read from its formula: the largest of the literal tuples of ints its ``isin``
    holds the term to."""
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    func = next(node for node in ast.parse(source).body
                if isinstance(node, ast.FunctionDef) and node.name == "model_point_table")
    found = [tuple(e.value for e in node.args[0].elts) for node in ast.walk(func)
             if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "isin"
             and isinstance(node.func.value, ast.Name) and node.func.value.id == "term"
             and node.args and isinstance(node.args[0], ast.Tuple)
             and all(isinstance(e, ast.Constant) and type(e.value) is int
                     for e in node.args[0].elts)]
    assert len(found) == 2, found
    return max(max(menu) for menu in found)


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References and ``Data``'s menus, read from its formula,
    and holds each size to the comment's derivation from them: ``t`` to ``12 *
    (omega_age_max - issue_age_min + 1) + future_horizon_mth + 2``; ``k`` to ``12 *
    (omega_age_max - issue_age_min + 1) + 1``; ``y`` to ``omega_age_max - issue_age_min +
    2``; and ``x`` to ``omega_age_max + 1``.  The longest frame is the life shape's from
    ``issue_age_min`` to the limiting age, longer than the longest term the other shapes'
    menus write, 30 years, which is asserted.  The two 2-D caches of ``t`` share one inner
    width, the kinds' 3, the wider, since gcc refuses two widths of one outer size and
    MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record --
    M8*), and take ``t``'s outer size, one row past their own largest argument, 912,
    which the compiled refusal test reads (:data:`CODES_IN_CACHE`); and the codes are
    dense from 0, ints, as the caches index them.  A change to a bound, a menu or a size
    is derived again in the comment and here.  And each cell takes the parameters the
    comment sizes it by, read from the model's source: ``k`` the pricing's four cells,
    ``y`` the floor's and the crediting rate's three, ``x`` the mortality table's reader,
    ``(t, timing)`` and ``(t, kind)`` the count and the claims, ``(m, i)`` the two engine
    cells, which the spec sizes not, and ``t`` every other cell with a parameter, so that
    a cell renamed off its cache is held here as well as by C3 on a build.  The one return
    type the spec gives is the raw key's, ``crediting_basis``, ``object``.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max - issue_age_min + 1) + future_horizon_mth + 2",
                    "12 * (omega_age_max - issue_age_min + 1) + 1",
                    "omega_age_max - issue_age_min + 2", "omega_age_max + 1"):
        assert formula in comment, formula
    spec = ast.literal_eval(source)["spaces"]["Projection"]
    sizes = spec["cells_param_size"]
    assert spec["cells"] == {"crediting_basis": {"return_type": "object"}}, spec["cells"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, oldest = proj["issue_age_min"], proj["omega_age_max"]
    years = oldest - youngest + 1
    assert years > _longest_term() == 30, (years, _longest_term())
    t = 12 * years + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS))
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "k": 12 * years + 1, "y": years + 1, "x": oldest + 1}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (914, 3)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    cells = {"k": {"mort_rate_mth_pm", "lives_if_pm", "pricing_factor", "disc_factor"},
             "y": {"min_guar_rate_py", "crediting_rate_py", "crediting_rate_mth_py"},
             "x": {"mort_rate_at_age"},
             ("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims"},
             ("m", "i"): {"annuity_factor_certain", "accum_factor"}}
    assert {key: names for key, names in taking.items() if key != "t"} == cells, taking
    assert set(taking) - {("m", "i")} == set(sizes), (set(taking), set(sizes))
    for key in ("k", "y", "x"):
        assert all(name in comment for name in cells[key]), cells[key]


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    in the last month of the longest frame, the life shape from 45 to the limiting age,
    needs the limit the comment states in the export, each chain head the last month reads
    bisected, and the reports and checks the sample runs in ascending ``t`` less, from a
    script's top level (measured at M16).  The limit is four times the first, rounded up
    to the thousand.  No build can tell a lower limit above the reports' need: a limit of
    1,000 builds the same model.  So this holds the limit, read from the sample's code, to
    the value derived from its comment's need, and holds the call before the import of the
    export.  A change to the need is measured again and written in the comment.
    """
    source, comment = _comment("sample_sec.py")
    need = re.search(r"needs a limit of ([\d,]+) in the export", comment)
    reports = re.search(r"ascending t, need ([\d,]+)", comment)
    assert need and reports, comment
    need, reports = (int(m.group(1).replace(",", "")) for m in (need, reports))
    tree = ast.parse(source)
    calls = [(node.lineno, node.args[0].value) for node in ast.walk(tree)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr == "setrecursionlimit"
             and isinstance(node.args[0], ast.Constant)]
    imports = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
               and node.module == f"{SEC}_nomx"]
    assert len(calls) == 1 and len(imports) == 1, (calls, imports)
    (line, limit), = calls
    assert reports < need and line < imports[0], (reports, need, line, imports)
    assert limit == -(-4 * need // 1000) * 1000, (limit, need)


def test_run_sec_rebuilds_in_place_exactly_when_a_source_is_newer(tmp_path):
    """``run_sec.py --cython`` rebuilds its package where, and only where, it is stale.

    ``compiled_model`` builds in place when no build for this interpreter is there, or
    when the model, ``sample_sec.py``, ``spec_sec.py`` or the tool is newer than it, and
    otherwise imports what is there.  So its three functions are read from the runner,
    which runs the model when imported, and run here on a fake product in a fake library:
    empty sources, the library's tool at its root, where ``_tool`` finds it, and an empty
    file standing for the extension module, their times set by ``os.utime``, with the build
    and the import stubbed, so that nothing is built or imported.  Built after every
    source, it must not build; with any one source newer than the build, or no build, it
    must, and say so on stderr.
    """
    tree = ast.parse((model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8"))
    found = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name in ("_built", "_tool", "compiled_model")]
    assert len(found) == 3
    here = tmp_path / "products" / "product"
    tool = tmp_path / "build_sec_cy.py"
    sources = [here / SEC / "Projection" / "__init__.py",
               here / SEC / "Data" / "__init__.py", here / SEC / "__init__.py",
               here / "sample_sec.py", here / "spec_sec.py", tool]
    for path in sources:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    suffix = importlib.machinery.EXTENSION_SUFFIXES[0]
    built = here / f"{SEC}_nomx_cy" / f"_mx_classes{suffix}"
    built.parent.mkdir()
    builds = []

    class Imported(Exception):
        """Raised by the stubbed import, once the runner has decided."""

    def run(args, **kwargs):
        builds.append(args)
        return types.SimpleNamespace(returncode=0)

    def import_module(name):
        raise Imported(name)

    stub = types.SimpleNamespace(path=[], modules={}, executable=sys.executable,
                                 exit=sys.exit, stderr=None)
    space = {"HERE": here, "NAME": SEC, "SUFFIXES": (suffix,), "Path": pathlib.Path,
             "sys": stub, "subprocess": types.SimpleNamespace(run=run, DEVNULL=None),
             "importlib": types.SimpleNamespace(import_module=import_module)}
    exec(compile(ast.Module(found, []), "run_sec.py", "exec"), space)

    def rebuilt(newer=None):
        base = 1_000_000_000
        for path in sources:
            os.utime(path, (base, base))
        if built.exists():
            os.utime(built, (base + 10, base + 10))
        if newer is not None:
            os.utime(newer, (base + 20, base + 20))
        builds.clear()
        said = []
        stub.stderr = types.SimpleNamespace(write=said.append, flush=lambda: None)
        with pytest.raises(Imported):
            space["compiled_model"](None)
        assert ("building" in "".join(said)) == bool(builds)
        return builds == [[sys.executable, str(tool), str(here)]]

    built.write_bytes(b"")
    assert not rebuilt(), "built after every source, the runner rebuilt"
    for source in sources:
        assert rebuilt(source), f"{source.name} newer than the build, the runner did not"
    built.unlink()
    assert rebuilt(), "with no build, the runner did not build"


# What the C step's Data cannot hold, or a cell cannot take, as (case, the table's edit, the
# call, its arguments, the message): a point_id that is not a whole number below 2**53,
# which Data.point_id refuses when a refusal first names a point, here a point past its
# frame; a timing and a kind no cell takes, inside the caches' width, each refused by the
# cell, as Immediate_KR_S's are, ValueError and its message.  The point moved past its
# frame is the anchor in its last month, point 15, moved to policy month 612, the end of
# its frame.
NOT_HELD_POINT = 15


def _past_its_frame(table):
    """The committed table with :data:`NOT_HELD_POINT` moved to the end of its frame."""
    return _set("duration_mth", [NOT_HELD_POINT], 612)(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_frame(t).rename(index={NOT_HELD_POINT: 15.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [15.5] "
     "is not"),
    ("a label of 2**53", lambda t: _past_its_frame(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 2), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 3), "unknown claim kind: 3"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor in its last month, the table's fifteenth row, moved past
    its frame, a refusal of ``proj_len()``'s, which meets the label's own first.  A
    projection that names no point reads no label, and runs.  And a timing or a kind no
    cell takes is refused by the cell, as ``Immediate_KR_S``'s are (:data:`NOT_HELD`), on
    point 1: the timing 2, inside the caches' width, which the kinds' three set, and the
    kind 3, past it, ``Immediate_KR_S``'s own message naming it; compiled, a code past a
    cache raises ``IndexError`` instead, which the compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 612
        del p
    finally:
        _release_all(model)
        model.close()


def _rates_at(rate):
    """An edit of the crediting table that credits ``rate`` on the representative basis in
    every policy year: its declared rate, and every band's floor, at ``rate``, so that
    ``Max[공시이율, 최저보증이율]`` is ``rate`` throughout."""
    def edit(table):
        at = table["basis_id"] == "decl_2017"
        return table.assign(decl_rate=table["decl_rate"].where(~at, rate),
                            min_guar_rate=table["min_guar_rate"].where(~at, rate))
    return edit


# A power an input the model accepts pushes past the largest float, as (case, the crediting
# table's rate on the representative basis, the S point and the call that meets it, its
# arguments, and the report that meets it first): a declared rate a little above -1, which
# takes the life annuity's discount factor v past 2.45 and v to the power of a 612-month
# frame past it, in the factor's sum; one closer still, which takes the 30-year certain
# annuity's (1 + j)^(-360) past it; one of 1e31 a year, which takes the 10-year
# inheritance shape's accumulation (1 + j)^120 past it, in its retention; and one of 1e7 a
# year, which takes the life fund's closed form (1 + j0)^(t - e) past it at t = 611, in
# its roll-forward's residual, which no report reads, so its check is the report.  These
# are the cases' rates, past where each power starts to overflow: on the longest frames,
# 66 years for the life shape and 30 for the others, about 2.1e-5 above -1 a year for the
# life annuity's discount, 5.3e-11 above -1 for the certain annuity's, 1.9e10 a year for
# the accumulation and 4.7e4 a year for the life fund's closed form.  Python's float power
# raises OverflowError past the largest float, where C's pow gives an infinity, so each
# cell calls Python's own power where its is infinite from a finite base, and raises the
# platform's message in both engines (USLIB-SEC-PLAN.md, *Record -- M22*).
# KRLIB-SEC-PLAN.md §6.10's C list names the accumulation and the fund's closed form; the
# annuity factor's and the certain annuity's discount reach it on inputs the crediting
# table accepts, which the C step found (M16).  The certain and inheritance branches of the
# fund's residual take M22's form too, and a point in payment reaches them first: its
# fund's check asks the residual at t = 1 before any annuity is struck, and the residual
# reads the opening fund and raises the power itself, of the months left, as the certain
# shape's 30-year term in payment at month 10 does at -0.99999999999 a year, and the
# inheritance shape's 10-year term in payment at month 10 at 1e35 a year (M16's review,
# finding 7).  Without M22's form there, the residual would go on to read
# av_pp(1), and through it annuity_pp(0) or retention_pp(0), whose power of the same base
# is in M22's form, and raise the same OverflowError one call later, compiled as in
# modelx; so neither branch needs a case of its own here, and INFINITE_BASES holds each
# from a base that is not finite.  The fund's check reads its residual until the first that
# fails, which at 1e7 a year comes before the power past the largest float: there the
# check returns False, in both models.
OVERFLOWS = [
    ("the life annuity's discount past the largest float", -0.9999999, 1,
     "annuity_factor", (), "result_cf"),
    ("the certain annuity's discount past the largest float", -0.99999999999, 10,
     "annuity_pp", (0,), "result_cf"),
    ("the retention's accumulation past the largest float", 1e31, 6, "retention_pp", (0,),
     "result_cf"),
    ("the life fund's closed form past the largest float", 1e7, 1,
     "check_av_roll_fwd_resid", (611,), "check_av_roll_fwd"),
]


@pytest.mark.parametrize("case, rate, s_point, cell, args, report", OVERFLOWS,
                         ids=[c[0] for c in OVERFLOWS])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, rate,
                                                                 s_point, cell, args,
                                                                 report):
    """Each power an accepted input pushes past the largest float raises what
    ``Immediate_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call, and its report does what S's does, the overflow or a check's
    False (:data:`OVERFLOWS`), S and this model each read on the same crediting table, the
    representative basis crediting the case's rate.  The compiled refusal test holds the
    compiled model, whose C power gives an infinity there, to the same.
    """
    edits = {CREDIT: _rates_at(rate)}
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("overflow_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), edits),
                        name=_name("overflow"))
    try:
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.cells[report]):
                try:
                    call()
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    outcomes.append(_raised(err))
        assert outcomes[0].startswith("OverflowError"), outcomes
        assert outcomes[2:] == outcomes[:2], outcomes
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


def _infinite_rate(t):
    """A monthly crediting rate of infinity in every month: the formula a test puts in
    place of ``crediting_rate_mth``'s, read in the Space's namespace, S's and this
    model's alike."""
    return float("inf")


def _nan_rate_month(t):
    """A monthly crediting rate of NaN in every month, in place of
    ``crediting_rate_mth``'s."""
    return float("nan")


def _nan_rate_year(y):
    """A monthly crediting rate of NaN in every policy year, in place of this model's
    ``crediting_rate_mth_py``, which its life annuity's factor reads where S's read
    ``crediting_rate_mth(0)``."""
    return float("nan")


# The powers of M22's form, each from a base that is not finite, which no accepted input
# gives, Data refusing a rate that is not finite: so the monthly crediting rate is replaced,
# as (case, the row's kind, its S point and month, the cell whose power it reaches, its
# arguments, the cell replaced in S and its formula, the cell replaced here and its
# formula): an infinite rate, whose base's power is an infinity, in the inheritance shape's
# retention and in the life fund's closed form in its residual; and a rate of NaN, whose
# base's power is NaN, in the certain annuity's discount, in the life annuity's factor,
# and in the fund residual's certain and inheritance branches, the certain annuity's
# discount of the months left and of one fewer, and the accumulation over the months left
# (M16's review, finding 4).  Each of the seven powers in M22's form has a case.  Python's
# power of a base that is not finite raises nothing, so a cell must return what Python's
# arithmetic gives, NaN in every case here, and not raise: M22's finite-base half
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), without
# which each would raise the float Python's power returns, which is no exception, a
# TypeError.  Each is compared with S's value where S's formula meets the same power: on a
# twin, but for the fund's closed form, which is read on the anchor in payment 14 months,
# so that its level annuity is the strike it carries, where S's, and a twin's, divides by
# the annuity factor of the same infinite rate, 0, and raises ZeroDivisionError first;
# there the residual is NaN.  An infinite rate on the certain shape divides by zero first
# in both models, so its branches take NaN.
INFINITE_BASES = [
    ("the retention's accumulation from an infinite base", ("twin", 6, 0), "retention_pp",
     (1,), ("crediting_rate_mth", _infinite_rate), ("crediting_rate_mth", _infinite_rate)),
    ("the life fund's closed form from an infinite base", ("derived", 1, 14),
     "check_av_roll_fwd_resid", (2,), None, ("crediting_rate_mth", _infinite_rate)),
    ("the certain annuity's discount from a base of NaN", ("twin", 9, 0), "annuity_pp",
     (1,), ("crediting_rate_mth", _nan_rate_month),
     ("crediting_rate_mth", _nan_rate_month)),
    ("the life annuity's factor from a base of NaN", ("twin", 1, 0), "annuity_factor", (),
     ("crediting_rate_mth", _nan_rate_month), ("crediting_rate_mth_py", _nan_rate_year)),
    ("the fund residual's certain discounts from a base of NaN", ("twin", 9, 0),
     "check_av_roll_fwd_resid", (2,), ("crediting_rate_mth", _nan_rate_month),
     ("crediting_rate_mth", _nan_rate_month)),
    ("the fund residual's accumulation from a base of NaN", ("twin", 6, 0),
     "check_av_roll_fwd_resid", (2,), ("crediting_rate_mth", _nan_rate_month),
     ("crediting_rate_mth", _nan_rate_month)),
]


@pytest.mark.parametrize("case, row, cell, args, s_formula, formula", INFINITE_BASES,
                         ids=[c[0] for c in INFINITE_BASES])
def test_a_power_from_a_base_not_finite_returns_what_s_returns(case, row, cell, args,
                                                               s_formula, formula):
    """Each power written in M22's form returns ``Immediate_KR_S``'s value from a base
    that is not finite, and raises nothing (:data:`INFINITE_BASES`).

    No accepted input gives such a base, so the monthly crediting rate is replaced, by an
    infinity or by NaN, in both models, each read afresh, and the cell's value on the row
    is S's on its S point, by ``repr``, NaN as S's power and arithmetic give it, where
    without M22's finite-base half the cell would raise; on the fund's closed form, read
    on a contract in payment, the residual is NaN.
    """
    s = mx.read_model(model_path(TWIN), name=_name("infinite_s"))
    sec = mx.read_model(model_path(SEC), name=_name("infinite"))
    try:
        for model, replaced in ((s, s_formula), (sec, formula)):
            if replaced is not None:
                model.Projection.cells[replaced[0]].formula = replaced[1]
        projs = [_row(sec, *row)]
        if s_formula is not None:
            projs.insert(0, _point(s, row[1]))
        values = []
        for proj in projs:
            try:
                values.append(("ok", repr(proj.cells[cell](*args))))
            except Exception as err:            # the outcome compared
                values.append(("raised", _raised(err)))
        assert values == [("ok", "nan")] * (2 if s_formula is not None else 1), values
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# A declared rate a little above -1 at which Immediate_KR_S's life annuity factor sums to an
# infinity and no power of it passes the largest float: S point 4, from 45, its guarantee as
# long as its frame, 66 years (INFINITE_FACTOR_ROW), so that every pricing weight is 1 and
# the sum of the last months' discounts, v^(k+1) for v of 2.448, passes the largest float
# where v^792 does not.  A compensated loop's carried error is NaN there, which CPython's
# sum leaves out as not finite, and a loop that added it back would give NaN where S gives
# an infinity (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a total's compensation
# is held at an infinite total; Term's C step's review, finding 3).  The window is narrow:
# at -0.999979 the last power passes the largest float, and at -0.999975 the sum is
# finite, 9.3e303.
INFINITE_FACTOR_RATE = -0.9999785
INFINITE_FACTOR_ROW = (4, {"annuity_term": 66})


def _unguarded(terms):
    """``terms`` added as :func:`_compensated` adds them, but the carried error added back
    whatever it is: a loop without CPython's finite guard."""
    terms = iter(terms)
    total = 0
    for x in terms:
        total = total + x
        break
    c = 0.0
    for x in terms:
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c:
        total = total + c
    return total


def _twin_of(tmp_path, row, edits, tag):
    """S on its table with ``row`` alone, ``(S point, the columns it changes)``, and SEC on
    its twin, each on the inputs ``edits`` changes: ``(s, sec, the twin's table)``, the
    models for the caller to release and close."""
    base, changes = row
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[base]].assign(**changes),
                                  edits=edits), name=_name(f"{tag}_s"))
    spec = dataclasses.replace(SPEC, derived=(), future=())
    twins, companions = build_sec_table(spec, s)
    assert companions == {}
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, edits), name=_name(tag))
    return s, sec, twins


def _infinite_factor_twin(tmp_path):
    """S on its table with :data:`INFINITE_FACTOR_ROW` alone, and SEC on its twin, each on
    the crediting table at :data:`INFINITE_FACTOR_RATE` (:func:`_twin_of`)."""
    return _twin_of(tmp_path, INFINITE_FACTOR_ROW,
                    {CREDIT: _rates_at(INFINITE_FACTOR_RATE)}, "infinite_factor")


def test_an_infinite_life_factor_is_s_infinity(tmp_path):
    """The life annuity's factor, summed to an infinity, is ``Immediate_KR_S``'s infinity,
    and its compensation's finite guard is what keeps it one.

    On :data:`INFINITE_FACTOR_ROW` at :data:`INFINITE_FACTOR_RATE`, a declared rate and
    floor the crediting table accepts: S's ``annuity_factor()`` is an infinity, and so is
    this model's on the twin, by ``repr``, every term of it finite and the last power,
    ``v^792``, finite too, so that no ``OverflowError`` is met; the strike is S's, 0.0, and
    ``result_cf()`` S's, by ``repr`` of every column.  The terms added with the carried
    error put back whatever it is give NaN (:func:`_unguarded`), so a loop without the
    guard would part from S here and nowhere the committed points reach.
    """
    s, sec, twins = _infinite_factor_twin(tmp_path)
    try:
        sp = _point(s, INFINITE_FACTOR_ROW[0])
        p = projection(sec, point_keys(sec)[0])
        assert p.end_mth() == 792 and p.annuity_term() == 66
        terms = _annuity_terms(p)
        assert all(math.isfinite(x) for x in terms)
        rate = p.crediting_rate_mth_py(1)
        assert math.isfinite((1.0 / (1.0 + rate)) ** 792)
        assert repr(sp.annuity_factor()) == repr(p.annuity_factor()) == "inf"
        assert math.isnan(_unguarded(terms))
        assert repr(sp.annuity_pp(0)) == repr(p.annuity_pp(0)) == "0.0"
        want, got = sp.result_cf(), p.result_cf()
        assert list(got.columns) == list(want.columns)
        assert all(want[c].map(repr).tolist() == got[c].map(repr).tolist()
                   for c in want.columns)
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# A crediting basis on which the inception identity's present value sums to an infinity
# where the life factor does not (M16's review, finding 2): the floor-only basis rewritten
# to credit 0%, its floor, in policy years 1 to 5 and STEPPING_RATE a year after, its
# declared rate STEPPING_RATE on both lines, which Data and Immediate_KR_S accept, read on
# S point 4 with a guarantee as long as its 792-month frame (STEPPING_ROW), so that every
# pricing weight is 1.  The factor, struck at policy year 1's 0%, is 792.0, finite; the
# discount from inception follows the crediting path, and past year 5 grows by about 2.77
# a month, so that the identity's terms, the annuity times its weight times that
# discount, pass the largest float from policy month 748, and the discount itself from
# 758, a product that raises nothing.  The sum is an infinity and its carried error NaN,
# which CPython's sum leaves out as not finite (JPLIB-SEC-PLAN.md §4, *Decided at the
# review of M8*).
STEPPING_RATE = -0.999995
STEPPING_ROW = (4, {"annuity_term": 66, "crediting_basis": "min_guar"})


def _stepping(table):
    """The crediting table with the floor-only basis's lines replaced by two, written last:
    0% from policy year 1 to 5, its floor, and :data:`STEPPING_RATE` after, its declared
    rate :data:`STEPPING_RATE` on both."""
    at = table.index[table["basis_id"] == "min_guar"].tolist()
    first = table.loc[[at[0]]].copy()
    first[["dur_from", "dur_to", "decl_rate", "min_guar_rate"]] = [0, 5, STEPPING_RATE, 0.0]
    later = first.copy()
    later[["dur_from", "dur_to", "min_guar_rate"]] = [5, 999, STEPPING_RATE]
    return pd.concat([table.drop(index=at), first, later], ignore_index=True)


def test_an_infinite_present_value_at_inception_is_s_infinity(tmp_path):
    """The inception identity's present value, summed to an infinity, is
    ``Immediate_KR_S``'s infinity, and its compensation's finite guard is what keeps it
    one.

    On :data:`STEPPING_ROW` on the stepping basis :func:`_stepping` writes, which the
    crediting table accepts: the life factor is S's, 792.0, finite; the identity's terms
    are S's by ``repr``, finite to policy month 747 and an infinity from 748 on, no power
    among them; S's ``check_annuity_basis_resid()`` is an infinity, and so is this
    model's on the twin, by ``repr``; and the terms added with the carried error put back
    whatever it is give NaN (:func:`_unguarded`), so a loop without the guard would part
    from S here and nowhere the committed points reach.  The check is False in both, and
    ``result_cf()`` is S's, by ``repr`` of every column.
    """
    s, sec, twins = _twin_of(tmp_path, STEPPING_ROW, {CREDIT: _stepping}, "stepping")
    try:
        sp = _point(s, STEPPING_ROW[0])
        p = projection(sec, point_keys(sec)[0])
        assert p.end_mth() == 792 and p.annuity_term() == 66
        assert p.crediting_basis() == "min_guar" and p.duration_mth_init() == 0
        assert repr(sp.annuity_factor()) == repr(p.annuity_factor()) == "792.0"
        terms = _basis_terms(p)
        assert [repr(x) for x in _basis_terms(sp)] == [repr(x) for x in terms]
        assert all(math.isfinite(x) for x in terms[:748])
        assert all(x == math.inf for x in terms[748:]) and len(terms) == 792
        assert repr(sp.check_annuity_basis_resid()) == repr(
            p.check_annuity_basis_resid()) == "inf"
        assert math.isnan(_unguarded(terms))
        assert sp.check_annuity_basis() is False and p.check_annuity_basis() is False
        want, got = sp.result_cf(), p.result_cf()
        assert list(got.columns) == list(want.columns)
        assert all(want[c].map(repr).tolist() == got[c].map(repr).tolist()
                   for c in want.columns)
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# A charge table whose three shapes differ in every rate, and a crediting table whose bases
# differ in every band, its ends and its floor: the shipped charge table gives five of its
# seven rates to every shape and its other two to the inheritance and certain shapes
# alike, and the shipped crediting table gives both bases the same bands and floors, so
# that a vector filled in another shape's or basis's order reads the shipped tables as
# they are (Term's C step's review, finding 5: an array is held on inputs that move it).
# The life shape keeps no 위험보험료 and no 사망보험금, as shipped.  And the crediting table
# is written out of every order a reading of it could lean on, as Data accepts it and
# Immediate_KR_S reads it alike (M16's review, finding 1; JPLIB-SEC-PLAN.md §4, *Decided at
# the reviews of M10, M4 and Term's pool*: a table Data accepts out of order is read out
# of order): the bases' lines out of their sorted order and interleaved, so that bases
# numbered by their first appearance number every basis otherwise; a third basis,
# a_basis, sorted first and written last, its floor above its declared rate in its first
# band; each basis's bands out of dur_from's order; and the representative basis's later
# lines declaring 2e-13 and 4e-13 above its first, which Data's and S's test of the
# rate's uniformity, to 12 decimal places, accepts, so that a declared rate read from a
# line other than the basis's first, its last or its band from 0, parts from S's in its
# last bits.
CHARGES_APART = {"life": (0.021, 0.012, 0.0, 0.019, 0.014, 0.007, 0.0),
                 "inheritance": (0.022, 0.013, 0.0147, 0.02, 0.015, 0.008, 0.1),
                 "certain": (0.024, 0.015, 0.0152, 0.022, 0.017, 0.009, 0.12)}
CHARGE_COLUMNS = ("acq_charge_rate", "admin_charge_rate", "risk_prem_rate", "comm_rate",
                  "acq_expense_rate", "annuity_charge_rate", "db_rate")
BANDS_APART = [("decl_2017", 12, 999, 0.0275, 0.006), ("min_guar", 7, 999, 0.0, 0.009),
               ("decl_2017", 0, 3, 0.0275000000002, 0.015), ("min_guar", 0, 7, 0.0, 0.013),
               ("decl_2017", 3, 12, 0.0275000000004, 0.011),
               ("a_basis", 8, 999, 0.031, 0.005), ("a_basis", 0, 2, 0.031, 0.034),
               ("a_basis", 2, 8, 0.031, 0.021)]

# The points S's table and its variants leave off a basis, each one of S's points changed
# in its columns alone, as VARIANTS are: each shape on a_basis, and the life shape on the
# floor-only basis, so that every shape is read on every basis of BANDS_APART; the life
# shape's from S point 5, female 80, whose frame, 372 months, is the shortest of the life
# points'.
APART_VARIANTS = {
    21: (5, {"policy_id": "IA-009021", "crediting_basis": "a_basis"}),
    22: (6, {"policy_id": "IA-009022", "crediting_basis": "a_basis"}),
    23: (9, {"policy_id": "IA-009023", "crediting_basis": "a_basis"}),
    24: (5, {"policy_id": "IA-009024", "crediting_basis": "min_guar"}),
}

# One twin of each shape on each basis S's table and its variants ship, which the default
# run compares in every cell: the life shape on the representative basis, from female 80,
# S point 5, its frame the shortest of the life points'; the inheritance shape on each
# basis, S points 6 and 8; and the certain shape on each, S point 9 and variant 11.  The
# full grid compares every other twin, the anchor and APART_VARIANTS among them; the
# default run holds those by their bits (_bits_apart).
APART_TWINS = (5, 6, 8, 9, 11)


def _apart_s_table():
    """S's table with the :data:`VARIANTS` and the :data:`APART_VARIANTS` appended, each
    under its own point_id."""
    table = _s_table_with_variants()
    rows = []
    for point_id, (base, changes) in APART_VARIANTS.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    return pd.concat([table, *rows])


def _charges_apart(table):
    """The charge table with each shape's rates :data:`CHARGES_APART`'s."""
    table = table.copy()
    for column, i in zip(CHARGE_COLUMNS, range(len(CHARGE_COLUMNS))):
        table[column] = table["shape"].map({shape: rates[i]
                                            for shape, rates in CHARGES_APART.items()})
    return table


def _bands_apart(table):
    """The crediting table with :data:`BANDS_APART`'s lines, in its order, each line's
    provenance its basis's first line's, or the table's first line's for a_basis, which
    the shipped table lacks."""
    lines = []
    for basis, start, end, declared, floor in BANDS_APART:
        shipped = table[table["basis_id"] == basis]
        line = (shipped if len(shipped) else table).iloc[[0]].copy()
        line[["basis_id", "dur_from", "dur_to", "decl_rate", "min_guar_rate"]] = [
            basis, start, end, declared, floor]
        lines.append(line)
    return pd.concat(lines, ignore_index=True)


def _bits_apart(sp, p):
    """Where twin ``p`` parts from S point ``sp`` by ``float.hex`` in what the crediting
    table gives it: the declared rate; the crediting rate and the monthly crediting rate of
    each policy year of the frame, S's at the year's first policy month; and on the life
    shape each term of the annuity factor, and the factor against S's terms added as
    ``sum`` adds them from Python 3.12, written out in this module, so on any Python
    (:func:`_compensated`).  The mismatch lines."""
    pairs = [("decl_rate()", p.decl_rate(), sp.decl_rate())]
    for y in range(1, p.end_mth() // 12 + 1):
        t = 12 * (y - 1)
        pairs += [(f"crediting_rate_py({y})", p.crediting_rate_py(y), sp.crediting_rate(t)),
                  (f"crediting_rate_mth_py({y})", p.crediting_rate_mth_py(y),
                   sp.crediting_rate_mth(t))]
    if sp.shape() == "life":
        terms = _annuity_terms(sp)
        pairs += [(f"the factor's term {k}", x, w)
                  for k, (x, w) in enumerate(zip(_annuity_terms(p), terms))]
        pairs.append(("annuity_factor()", p.annuity_factor(), float(_compensated(terms))))
    return [f"{name} {mine!r}, S {want!r}" for name, mine, want in pairs
            if float(mine).hex() != float(want).hex()]


@pytest.mark.parametrize("grid", GRIDS)
def test_each_table_vector_is_s_reading_on_tables_that_move_it(tmp_path, grid):
    """Each charge, rate and band vector is the file's, element by element, on tables whose
    shapes and bases differ in every value and whose crediting lines are out of every
    order, and the twins are ``Immediate_KR_S``'s there.

    On the charge table of :data:`CHARGES_APART` and the crediting table of
    :data:`BANDS_APART`, three bases written out of their sorted order, a basis's bands
    out of ``dur_from``'s and a basis's later lines declaring other rates than its first
    inside the 12 decimal places Data's and S's test reads: each charge vector holds its
    shape's rate at the shape's code; ``basis_code`` each point's basis by its place among
    the bases in sorted order, which numbers every basis otherwise than its first
    appearance; ``decl_rate`` each basis's declared rate, its first line's in the file, at
    that number; and the band vectors the file's lines in the file's order, each line's
    basis at its number.  On S's table with its variants and :data:`APART_VARIANTS`, every
    shape on every basis among them, every twin's declared rate, its crediting rate and
    its monthly crediting rate in every policy year of its frame are S's by ``float.hex``,
    and on a life twin every term of its annuity factor and the factor, on any Python
    (:func:`_bits_apart`); and each twin of :data:`APART_TWINS` by default, one of each
    shape on each basis S's table and its variants ship, and every other on the full grid,
    is S's point in every cell T1 compares, to 1e-9 relative, its residuals at their
    floors (:func:`_compare`), the floors of each year and the charges of each shape among
    them.  So a vector filled in another shape's or basis's order,
    bases numbered by their first appearance, a declared rate read from another of a
    basis's lines, or bands checked in the file's order, none of which the shipped tables
    can tell, fails here.
    """
    edits = {CHARGE: _charges_apart, CREDIT: _bands_apart}
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_apart_s_table(), edits=edits),
                      name=_name("apart_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=())
        twins, _ = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, edits),
                            name=_name("apart"))
        try:
            data = sec.Data
            for column in CHARGE_COLUMNS:
                held = data.cells[column]()
                for code, shape in enumerate(("life", "inheritance", "certain")):
                    want = CHARGES_APART[shape][CHARGE_COLUMNS.index(column)]
                    assert held[code] == want, (column, shape)
            bases = sorted({line[0] for line in BANDS_APART})
            written = list(dict.fromkeys(line[0] for line in BANDS_APART))
            assert all(written.index(b) != bases.index(b) for b in bases), written
            table = data.model_point_table()
            assert data.basis_code().tolist() == [
                bases.index(b) for b in table["crediting_basis"]]
            assert [float(r).hex() for r in data.decl_rate().tolist()] == [
                float(next(d for b, _, _, d, _ in BANDS_APART if b == basis)).hex()
                for basis in bases]
            assert data.band_count() == len(BANDS_APART)
            assert [(bases[b], f, t, g) for b, f, t, g in zip(
                data.band_basis().tolist(), data.band_from().tolist(),
                data.band_to().tolist(), data.band_floor().tolist())] == [
                (basis, start, end, floor) for basis, start, end, _, floor in BANDS_APART]
            found, shapes, compared = [], set(), set()
            for key, label in zip(point_keys(sec), table.index):
                sp, p = _point(s, label), projection(sec, key)
                if grid == "core":
                    found += [f"twin {label}: {line}" for line in _bits_apart(sp, p)]
                    shapes.add((p.shape(), p.crediting_basis()))
                if _on_grid(grid, label, APART_TWINS):
                    sweep(sp)
                    compared.add((p.shape(), p.crediting_basis()))
                    found += [f"twin {label}: {line}"
                              for line in _compare(sp, p, 0, FUTURE_EXEMPT)]
                del sp, p
                _release(sec, key)
                _release(s, _key(s, label))
            assert not found, found[:10]
            if grid == "core":
                assert shapes == {(shape, basis) for basis in bases
                                  for shape in ("life", "inheritance", "certain")}, shapes
                assert compared == {("life", "decl_2017"), ("inheritance", "decl_2017"),
                                    ("inheritance", "min_guar"), ("certain", "decl_2017"),
                                    ("certain", "min_guar")}, compared
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M15 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Immediate_KR_SEC --check`` runs the same comparison from the command line.  Until the
    freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Immediate_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Immediate_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Immediate_KR_SEC's fingerprint, frozen from the model as M15 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Immediate_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (341.11621673251534, 1.0, (
                1.0, 0.9332255054278469, 0.6879406749915651, 0.08969946841774643,
                2.8126829879857872e-08)),
            "premiums": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (137211311.88040617, 403369.6023698977, (
                403369.6023698977, 376150.70862899284, 276283.40581783233,
                35039.22095840341, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (2000000.0, 2000000.0, (
                2000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2597690.49504325, 1503226.9568189592, (
                1503226.9568189592, 3009.205669031943, 2210.2672465426585,
                280.31376766722735, 0.0)),
            "liability_cf": (41809002.375449456, 96093403.44081114, (
                -96093403.44081114, 379159.9142980248, 278493.673064375, 35319.53472607064,
                -0.0)),
            "net_cf": (-41809002.375449456, 96093403.44081114, (
                96093403.44081114, -379159.9142980248, -278493.673064375,
                -35319.53472607064, 0.0)),
        },
        "result_pols": {
            "pols_if": (341.11621673251534, 1.0, (
                1.0, 0.9332255054278469, 0.6879406749915651, 0.08969946841774643,
                2.8126829879857872e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (338.64923707228826, 1.0, (
                1.0, 0.9332255054278469, 0.6879406749915651, 0.08969946841774643,
                2.8126829879857872e-08)),
            "surr_if": (612.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.9999999999999996, 0.004839864509327731, (
                0.0002946436799603491, 0.0007042980314219295, 0.003002087168888547,
                0.0028331781654835093, 2.8126829879857872e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (340.1627467073753, 1.0, (
                1.0, 0.932521207396425, 0.6849385878226766, 0.08686629025226292, 0.0)),
            "crediting_rate": (15.299999999999999, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-1816187634.1205215, 153383930.42650697, (
                96500000.0, 60026355.09967837, 9776733.527154438, -59066629.74694645,
                -153383930.42650697)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (246862196.65037736, 403369.6023698977, (
                403369.6023698977, 403369.6023698977, 403369.6023698977, 403369.6023698977,
                403369.6023698977)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (384.04290822500127, 1.0, (
                1.0, 0.9769501057160356, 0.8445740502589708, 0.17111059288249922,
                2.7372674644888584e-09)),
            "premiums": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (141464738.54335433, 369303.149138457, (
                369303.149138457, 360693.0007057506, 311134.9538319419, 61328.8625175363,
                0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (2000000.0, 2000000.0, (
                2000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2631717.908346835, 1502954.4251931077, (
                1502954.4251931077, 2885.5440056460047, 2489.0796306555353,
                490.6309001402904, 0.0)),
            "liability_cf": (46096456.45170117, 96127742.42566845, (
                -96127742.42566845, 363578.5447113966, 313624.0334625974, 61819.49341767659,
                -0.0)),
            "net_cf": (-46096456.45170117, 96127742.42566845, (
                96127742.42566845, -363578.5447113966, -313624.0334625974,
                -61819.49341767659, 0.0)),
        },
        "result_pols": {
            "pols_if": (384.04290822500127, 1.0, (
                1.0, 0.9769501057160356, 0.8445740502589708, 0.17111059288249922,
                2.7372674644888584e-09)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (383.2198548201461, 1.0, (
                1.0, 0.9769501057160356, 0.8445740502589708, 0.17111059288249922,
                2.7372674644888584e-09)),
            "surr_if": (612.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.999999999999999, 0.006325018458749945, (
                9.838655540561625e-05, 0.00026468738909457795, 0.0020820364275563543,
                0.0050441440568943586, 2.7372674644888584e-09)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (383.058576330518, 1.0, (
                1.0, 0.976685418326941, 0.8424920138314145, 0.16606644882560487, 0.0)),
            "crediting_rate": (15.299999999999999, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (8319756978.625116, 111776645.35452422, (
                96500000.0, 66099452.0707081, 24216716.379795473, -33163783.171254463,
                -111776645.35452422)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (226013527.27273574, 369303.149138457, (
                369303.149138457, 369303.149138457, 369303.149138457, 369303.149138457,
                369303.149138457)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (352.4416251804763, 1.0, (
                1.0, 1.0, 0.6879406749915651, 0.08969946841774643, 2.8126829879857872e-08)),
            "premiums": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (137395420.97702613, 390765.321036233, (
                390765.321036233, 390765.321036233, 267650.2471606323, 33944.333797652114,
                0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (2000000.0, 2000000.0, (
                2000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2599163.367816208, 1503126.1225682897, (
                1503126.1225682897, 3126.122568289864, 2141.201977285058, 271.5546703812169,
                0.0)),
            "liability_cf": (41994584.344842374, 96106108.55639547, (
                -96106108.55639547, 393891.44360452285, 269791.4491379173,
                34215.88846803333, -0.0)),
            "net_cf": (-41994584.344842374, 96106108.55639547, (
                96106108.55639547, -393891.44360452285, -269791.4491379173,
                -34215.88846803333, 0.0)),
        },
        "result_pols": {
            "pols_if": (352.4416251804763, 1.0, (
                1.0, 1.0, 0.6879406749915651, 0.08969946841774643, 2.8126829879857872e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (338.64923707228826, 1.0, (
                1.0, 0.9332255054278469, 0.6879406749915651, 0.08969946841774643,
                2.8126829879857872e-08)),
            "surr_if": (612.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.9999999999999996, 0.004839864509327731, (
                0.0002946436799603491, 0.0007042980314219295, 0.003002087168888547,
                0.0028331781654835093, 2.8126829879857872e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (351.60597315207093, 1.0, (
                1.0, 1.0, 0.6849385878226766, 0.08686629025226292, 0.0)),
            "crediting_rate": (15.299999999999999, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (1934020719.344818, 137989609.1270638, (
                96500000.0, 62273346.36317859, 15119397.322867576, -49482809.46003035,
                -137989609.1270638)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (239148376.47417462, 390765.321036233, (
                390765.321036233, 390765.321036233, 390765.321036233, 390765.321036233,
                390765.321036233)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 792, "months": (0, 197, 395, 593, 791),
        "result_cf": {
            "pols_if": (502.18626717044134, 1.0, (
                1.0, 0.9526521614174533, 0.8350283849952286, 0.24264445221405848,
                2.6931550305551196e-08)),
            "premiums": (10000000.0, 10000000.0, (
                10000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (15831852.18947516, 31587.047384349044, (
                31587.047384349044, 30082.179702247216, 26339.167333227077,
                7533.331034820335, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (200000.0, 200000.0, (
                200000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (276654.8175158014, 150252.6963790748, (
                150252.6963790748, 240.65743761797773, 210.71333866581662,
                60.266648278562684, 0.0)),
            "liability_cf": (6308507.00699097, 9618160.256236576, (
                -9618160.256236576, 30322.837139865194, 26549.880671892894,
                7593.5976830988975, -0.0)),
            "net_cf": (-6308507.00699097, 9618160.256236576, (
                9618160.256236576, -30322.837139865194, -26549.880671892894,
                -7593.5976830988975, 0.0)),
        },
        "result_pols": {
            "pols_if": (502.18626717044134, 1.0, (
                1.0, 0.9526521614174533, 0.8350283849952286, 0.24264445221405848,
                2.6931550305551196e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (500.5940998536765, 1.0, (
                1.0, 0.9526521614174533, 0.8350283849952286, 0.24264445221405848,
                2.6931550305551196e-08)),
            "surr_if": (792.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.9999999999999984, 0.004634189315389368, (
                0.0002196477707731015, 0.00029408450670888884, 0.0011686382220059263,
                0.004150143355263429, 2.6931550305551196e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (501.21342450385634, 1.0, (
                1.0, 0.9523580769107445, 0.8338597467732226, 0.23849430885879505, 0.0)),
            "crediting_rate": (19.8, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (823286603.9045525, 13611481.450643517, (
                9650000.0, 6808439.151461404, 2520159.9092605133, -3924898.191258846,
                -13611481.450643517)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (25016941.52840444, 31587.047384349044, (
                31587.047384349044, 31587.047384349044, 31587.047384349044,
                31587.047384349044, 31587.047384349044)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 372, "months": (0, 92, 185, 278, 371),
        "result_cf": {
            "pols_if": (170.75949440207486, 1.0, (
                1.0, 1.0, 0.37528924865213403, 0.010664632925113096,
                2.932003727499108e-09)),
            "premiums": (1500000000.0, 1500000000.0, (
                1500000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (1735419978.5332453, 10206698.827517169, (
                10206698.827517169, 10206698.827517169, 3766867.0289005595,
                100592.26305210295, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (30000000.0, 30000000.0, (
                30000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (36383359.828265965, 22581653.590620138, (
                22581653.590620138, 81653.59062013734, 30134.936231204476,
                804.7381044168235, 0.0)),
            "liability_cf": (301803338.3615115, 1437211647.5818627, (
                -1437211647.5818627, 10288352.418137306, 3797001.965131764,
                101397.00115651978, -0.0)),
            "net_cf": (-301803338.3615115, 1437211647.5818627, (
                1437211647.5818627, -10288352.418137306, -3797001.965131764,
                -101397.00115651978, 0.0)),
        },
        "result_pols": {
            "pols_if": (170.75949440207486, 1.0, (
                1.0, 1.0, 0.37528924865213403, 0.010664632925113096,
                2.932003727499108e-09)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (158.75940755975967, 1.0, (
                1.0, 0.8335545990348059, 0.37528924865213403, 0.010664632925113096,
                2.932003727499108e-09)),
            "surr_if": (372.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (1.0, 0.006774996575286616, (
                0.0009835924993615297, 0.0029972306029804846, 0.006230937776425647,
                0.0008091189384647286, 2.932003727499108e-09)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (170.02754836407718, 1.0, (
                1.0, 1.0, 0.3690583108757084, 0.009855513986648367, 0.0)),
            "crediting_rate": (9.299999999999999, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-114996558237.11978, 2570763993.657437, (
                1447500000.0, 716461236.7507201, -177487927.06593984, -1259975150.9520597,
                -2570763993.657437)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (3796891963.836386, 10206698.827517169, (
                10206698.827517169, 10206698.827517169, 10206698.827517169,
                10206698.827517169, 10206698.827517169)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (106.68227878026198, 1.0, (
                1.0, 0.9439421402163585, 0.8881249516838903, 0.8339153763946097,
                0.795391887285533)),
            "premiums": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (16976657.346816383, 159148.2774351536, (
                159148.2774351536, 150222.18271282784, 141333.3463888833,
                132694.25872634674, 126552.76809458938)),
            "claims_death": (4494012.508201682, 48291.7452952898, (
                30957.195244304072, 32582.021603457266, 34980.0147420804, 41664.27460387241,
                48222.632348806335)),
            "claims_lapse": (15854560.387612402, 159868.37278718365, (
                159868.37278718365, 152637.42812215912, 145400.55803602136,
                138305.33171563246, 0.0)),
            "claims_maturity": (79495349.97187257, 79495349.97187257, (
                0.0, 0.0, 0.0, 0.0, 79495349.97187257)),
            "commissions": (2000000.0, 2000000.0, (
                2000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1635813.258774531, 1501273.1862194813, (
                1501273.1862194813, 1201.777461702623, 1130.6667711110665,
                1061.554069810774, 1012.422144756715)),
            "liability_cf": (20456393.473277584, 96148752.96831389, (
                -96148752.96831389, 336643.4099001468, 322844.58593809616,
                313725.4191156624, 79671137.79446071)),
            "net_cf": (-20456393.473277584, 96148752.96831389, (
                96148752.96831389, -336643.4099001468, -322844.58593809616,
                -313725.4191156624, -79671137.79446071)),
        },
        "result_pols": {
            "pols_if": (106.68227878026198, 1.0, (
                1.0, 0.9439421402163585, 0.8881249516838903, 0.8339153763946097,
                0.795391887285533)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (117.53302033977289, 1.0, (
                1.0, 0.9911720001443964, 0.980872441533934, 0.9687132805454827,
                0.9539958287304812)),
            "surr_if": (108.83859316135154, 1.0, (
                1.0, 0.9523494812997568, 0.9054438824838417, 0.8608485019685409,
                0.8337477621301463)),
            "pols_death": (0.04175740272037598, 0.0004410542119913649, (
                0.0002946436799603491, 0.000306914523800351, 0.0003258143719954615,
                0.0003835069987967478, 0.00043838756680733034)),
            "pols_lapse": (0.1632890975608979, 0.001681646920067617, (
                0.001681646920067617, 0.0015873289674014637, 0.0014934047071578221,
                0.001402119426575262, 0.0)),
            "payment_factor": (106.6405213775416, 0.9997053563200397, (
                0.9997053563200397, 0.9436352256925581, 0.8877991373118949,
                0.8335318693958129, 0.7949534997187256)),
            "crediting_rate": (3.0000000000000004, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (11687056076.84668, 99953307.73472705, (
                95029999.99999999, 96121122.41900133, 97320522.5504626, 98596296.57544968,
                99953307.73472705)),
            "cv_pp": (11687056076.84668, 99953307.73472705, (
                95029999.99999999, 96121122.41900133, 97320522.5504626, 98596296.57544968,
                99953307.73472705)),
            "annuity_pp": (19103421.994774666, 159195.1832897986, (
                159195.18328979006, 159195.18328978863, 159195.1832897886,
                159195.1832897888, 159195.1832897986)),
            "retention_pp": (4970000.000000142, 46692.265272945166, (
                36551.05743336559, 38798.59096686451, 41269.15885970261, 43897.044468494045,
                46692.265272945166)),
        },
    },
    7: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (106.68227878026198, 1.0, (
                1.0, 0.9439421402163585, 0.8881249516838903, 0.8339153763946097,
                0.795391887285533)),
            "premiums": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (20874481.168411084, 195688.56533045057, (
                195688.56533045057, 184713.04804326477, 173783.34364606408,
                163160.7299571747, 155609.15911965672)),
            "claims_death": (4385780.007721089, 46323.92388545305, (
                30946.425706235463, 32235.232434750862, 34220.283490683316,
                40279.74008362242, 46043.8461417739)),
            "claims_lapse": (15517362.941212125, 159806.9068140256, (
                159806.9068140256, 150843.87177216107, 141918.2493212078, 133243.4091074471,
                0.0)),
            "claims_maturity": (79495349.97187257, 79495349.97187257, (
                0.0, 0.0, 0.0, 0.0, 79495349.97187257)),
            "commissions": (2000000.0, 2000000.0, (
                2000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1666995.8493472887, 1501565.5085226437, (
                1501565.5085226437, 1477.704384346118, 1390.2667491685127,
                1305.2858396573977, 1244.8732729572537)),
            "liability_cf": (23939969.938564166, 96111992.59362665, (
                -96111992.59362665, 369269.85663452285, 351312.14320712374,
                337989.1649879017, 79698247.85040696)),
            "net_cf": (-23939969.938564166, 96111992.59362665, (
                96111992.59362665, -369269.85663452285, -351312.14320712374,
                -337989.1649879017, -79698247.85040696)),
        },
        "result_pols": {
            "pols_if": (106.68227878026198, 1.0, (
                1.0, 0.9439421402163585, 0.8881249516838903, 0.8339153763946097,
                0.795391887285533)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (117.53302033977289, 1.0, (
                1.0, 0.9911720001443964, 0.980872441533934, 0.9687132805454827,
                0.9539958287304812)),
            "surr_if": (108.83859316135154, 1.0, (
                1.0, 0.9523494812997568, 0.9054438824838417, 0.8608485019685409,
                0.8337477621301463)),
            "pols_death": (0.04175740272037598, 0.0004410542119913649, (
                0.0002946436799603491, 0.000306914523800351, 0.0003258143719954615,
                0.0003835069987967478, 0.00043838756680733034)),
            "pols_lapse": (0.1632890975608979, 0.001681646920067617, (
                0.001681646920067617, 0.0015873289674014637, 0.0014934047071578221,
                0.001402119426575262, 0.0)),
            "payment_factor": (106.6405213775416, 0.9997053563200397, (
                0.9997053563200397, 0.9436352256925581, 0.8877991373118949,
                0.8335318693958129, 0.7949534997187256)),
            "crediting_rate": (3.0000000000000004, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (11403599999.999998, 95029999.99999999, (
                95029999.99999999, 95029999.99999999, 95029999.99999999, 95029999.99999999,
                95029999.99999999)),
            "cv_pp": (11403599999.999998, 95029999.99999999, (
                95029999.99999999, 95029999.99999999, 95029999.99999999, 95029999.99999999,
                95029999.99999999)),
            "annuity_pp": (23489548.88677867, 195746.24072315564, (
                195746.24072315564, 195746.24072315564, 195746.24072315564,
                195746.24072315564, 195746.24072315564)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (182.9896299069329, 1.0, (
                1.0, 0.8907746194424115, 0.7768928449135369, 0.6439719987507075,
                0.4754188209782308)),
            "premiums": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (10555264.877781484, 80158.45889212535, (
                80158.45889212535, 71392.24710545315, 46555.57808358206, 25441.698003126574,
                18722.0577336278)),
            "claims_death": (24890429.29680776, 290886.9884839511, (
                21997.91089294801, 34200.05632825872, 68745.37702433825, 143064.17184560111,
                275112.10116796585)),
            "claims_lapse": (28885717.432756428, 159851.227654367, (
                159851.227654367, 144033.8493178735, 127150.88412082141, 106659.18490435397,
                0.0)),
            "claims_maturity": (47291780.18767038, 47291780.18767038, (
                0.0, 0.0, 0.0, 0.0, 47291780.18767038)),
            "commissions": (2000000.0, 2000000.0, (
                2000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1584442.1190222516, 1500641.2676711371, (
                1500641.2676711371, 571.1379768436252, 372.4446246686565, 203.5335840250126,
                149.77646186902243)),
            "liability_cf": (15207633.914038308, 96237351.13488942, (
                -96237351.13488942, 250197.290728429, 242824.28385341036,
                275368.58833710663, 47585764.123033844)),
            "net_cf": (-15207633.914038308, 96237351.13488942, (
                96237351.13488942, -250197.290728429, -242824.28385341036,
                -275368.58833710663, -47585764.123033844)),
        },
        "result_pols": {
            "pols_if": (182.9896299069329, 1.0, (
                1.0, 0.8907746194424115, 0.7768928449135369, 0.6439719987507075,
                0.4754188209782308)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (220.1033331537605, 1.0, (
                1.0, 0.98379881588996, 0.9492250798978504, 0.870451720422835,
                0.6978802894366659)),
            "surr_if": (197.67560118204437, 1.0, (
                1.0, 0.9054438824838417, 0.8184495557124778, 0.7398135745402266,
                0.6812326242398855)),
            "pols_death": (0.22948237911370833, 0.0026504206134611084, (
                0.00020940768206878513, 0.00032215806806613976, 0.0006402282662413508,
                0.001316577704958126, 0.0025010191015269623)),
            "pols_lapse": (0.297599819009586, 0.0016817902991666954, (
                0.0016817902991666954, 0.0014978679764694781, 0.0013057675581378558,
                0.0010810380304898226, 0.0)),
            "payment_factor": (182.76014752781919, 0.9997905923179312, (
                0.9997905923179312, 0.8904524613743454, 0.7762526166472956,
                0.6426554210457495, 0.47291780187670385)),
            "crediting_rate": (2.2500000000000004, 0.0125, (
                0.0125, 0.0125, 0.01, 0.0075, 0.0075)),
            "av_pp": (23379228068.380016, 99977316.34576331, (
                95029999.99999999, 96139840.8476033, 97355568.72833437, 98641823.17480129,
                99977316.34576331)),
            "cv_pp": (23379228068.380016, 99977316.34576331, (
                95029999.99999999, 96139840.8476033, 97355568.72833437, 98641823.17480129,
                99977316.34576331)),
            "annuity_pp": (13159609.202604312, 80175.24820501328, (
                80175.24820501124, 80175.24820501328, 59974.77764990959, 39588.397094242246,
                39588.3970942352)),
            "retention_pp": (4969999.999999352, 22683.65423668921, (
                18251.695571773664, 19401.208806626215, 20785.3772540911,
                21851.826554824504, 22683.65423668921)),
        },
    },
    9: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (108.83859316135154, 1.0, (
                1.0, 0.9523494812997568, 0.9054438824838417, 0.8608485019685409,
                0.8337477621301463)),
            "premiums": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (97370154.62851664, 894628.9344641458, (
                894628.9344641458, 851999.4016926845, 810036.2958035994, 770139.9780511721,
                745894.8720463618)),
            "claims_death": (417574.0272037599, 4410.542119913649, (
                2946.4367996034916, 3069.14523800351, 3258.143719954615, 3835.069987967479,
                4383.875668073303)),
            "claims_lapse": (9187258.643794056, 158678.38646832673, (
                158678.38646832673, 117626.08573702506, 76831.22494539624, 37650.5166685413,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (2000000.0, 2000000.0, (
                2000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2278961.237028133, 1507157.0314757132, (
                1507157.0314757132, 6815.995213541476, 6480.290366428795, 6161.119824409377,
                5967.158976370894)),
            "liability_cf": (11253948.536542594, 95436589.21079223, (
                -95436589.21079223, 979510.6278812544, 896605.9548353791, 817786.6845320902,
                756245.906690806)),
            "net_cf": (-11253948.536542594, 95436589.21079223, (
                95436589.21079223, -979510.6278812544, -896605.9548353791,
                -817786.6845320902, -756245.906690806)),
        },
        "result_pols": {
            "pols_if": (108.83859316135154, 1.0, (
                1.0, 0.9523494812997568, 0.9054438824838417, 0.8608485019685409,
                0.8337477621301463)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (117.53302033977289, 1.0, (
                1.0, 0.9911720001443964, 0.980872441533934, 0.9687132805454827,
                0.9539958287304812)),
            "surr_if": (108.83859316135154, 1.0, (
                1.0, 0.9523494812997568, 0.9054438824838417, 0.8608485019685409,
                0.8337477621301463)),
            "pols_death": (0.04175740272037598, 0.0004410542119913649, (
                0.0002946436799603491, 0.000306914523800351, 0.0003258143719954615,
                0.0003835069987967478, 0.00043838756680733034)),
            "pols_lapse": (0.16625223786985366, 0.001682142552739574, (
                0.001682142552739574, 0.001601987587573782, 0.0015230856838438001,
                0.0014480698966233996, 0.0)),
            "payment_factor": (108.83859316135154, 1.0, (
                1.0, 0.9523494812997568, 0.9054438824838417, 0.8608485019685409,
                0.8337477621301463)),
            "crediting_rate": (3.0000000000000004, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (5983714490.39418, 95029999.99999999, (
                95029999.99999999, 74166948.99844913, 51233549.70413091, 26839826.244469486,
                892789.9333780262)),
            "cv_pp": (5983714490.39418, 95029999.99999999, (
                95029999.99999999, 74166948.99844913, 51233549.70413091, 26839826.244469486,
                892789.9333780262)),
            "annuity_pp": (107355472.13569754, 894628.9344641493, (
                894628.9344641458, 894628.934464147, 894628.9344641467, 894628.934464146,
                894628.9344641493)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (360.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "premiums": (5000000000.0, 5000000000.0, (
                5000000000.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (6733651366.604443, 18704587.129456855, (
                18704587.129456796, 18704587.12945682, 18704587.12945676,
                18704587.129456762, 18704587.129456855)),
            "claims_death": (74786447.90020368, 890947.905374203, (
                43421.2084123864, 53156.042895832165, 91322.2403385741, 277500.35819870356,
                871114.8528548548)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (100000000.0, 100000000.0, (
                100000000.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (128869210.93283555, 75149636.69703566, (
                75149636.69703566, 149636.69703565456, 149636.69703565407,
                149636.6970356541, 149636.69703565486)),
            "liability_cf": (2037307025.4374847, 4806102354.9650955, (
                -4806102354.9650955, 18907379.86938831, 18945546.06683099,
                19131724.18469112, 19725338.679347366)),
            "net_cf": (-2037307025.4374847, 4806102354.9650955, (
                4806102354.9650955, -18907379.86938831, -18945546.06683099,
                -19131724.18469112, -19725338.679347366)),
        },
        "result_pols": {
            "pols_if": (360.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (347.28684035728475, 1.0, (
                1.0, 0.9916548652746039, 0.9791793124306779, 0.9494626475571365,
                0.8521693339053029)),
            "surr_if": (360.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.14957289580040736, 0.0017818958107484058, (
                8.684241682477278e-05, 0.00010631208579166432, 0.0001826444806771482,
                0.000555000716397407, 0.0017422297057097093)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (360.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "crediting_rate": (9.0, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (962285884380.4003, 4751500000.0, (
                4751500000.0, 3881439053.458269, 2823652484.8087206, 1550656485.8629258,
                18666137.94150704)),
            "cv_pp": (962285884380.4003, 4751500000.0, (
                4751500000.0, 3881439053.458269, 2823652484.8087206, 1550656485.8629258,
                18666137.94150704)),
            "annuity_pp": (6733651366.604443, 18704587.129456855, (
                18704587.129456796, 18704587.12945682, 18704587.12945676,
                18704587.129456762, 18704587.129456855)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 598, "months": (0, 149, 298, 447, 597),
        "result_cf": {
            "pols_if": (327.11621673251534, 1.0, (
                1.0, 0.9249108599165374, 0.6671991879708081, 0.08146556720265477,
                2.8126829879857872e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (131564137.44722763, 403369.6023698977, (
                403369.6023698977, 372765.02823785594, 267764.4155520263, 31822.81968965093,
                0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1052513.099577821, 3226.956818959182, (
                3226.956818959182, 2982.120225902848, 2142.1153244162106,
                254.58255751720745, 0.0)),
            "liability_cf": (132616650.54680544, 406596.5591888569, (
                406596.5591888569, 375747.14846375876, 269906.5308764425,
                32077.402247168135, -0.0)),
            "net_cf": (-132616650.54680544, 406596.5591888569, (
                -406596.5591888569, -375747.14846375876, -269906.5308764425,
                -32077.402247168135, 0.0)),
        },
        "result_pols": {
            "pols_if": (327.11621673251534, 1.0, (
                1.0, 0.9249108599165374, 0.6671991879708081, 0.08146556720265477,
                2.8126829879857872e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (324.67603207965345, 0.9958548727406795, (
                0.9958548727406795, 0.9249108599165374, 0.6671991879708081,
                0.08146556720265477, 2.8126829879857872e-08)),
            "surr_if": (598.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.9958548727406793, 0.004839864509327731, (
                0.0003074212192704531, 0.0007831466536445159, 0.003380164477607036,
                0.002573108517905414, 2.8126829879857872e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (326.1627467073753, 1.0, (
                1.0, 0.9241277132628929, 0.6638190234932011, 0.07889245868474935, 0.0)),
            "crediting_rate": (14.95, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-3148415178.34342, 153383930.42650697, (
                93596996.18209521, 56917491.5916993, 7077481.313596555, -60644988.01255285,
                -153383930.42650697)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (241215022.2171988, 403369.6023698977, (
                403369.6023698977, 403369.6023698977, 403369.6023698977, 403369.6023698977,
                403369.6023698977)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 493, "months": (0, 123, 246, 369, 492),
        "result_cf": {
            "pols_if": (222.11621673251537, 1.0, (
                1.0, 0.8321271587158309, 0.4669747359940153, 0.02922186197839149,
                2.8126829879857872e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (89210329.19838837, 403369.6023698977, (
                403369.6023698977, 334946.1391026802, 186616.23651225326,
                11281.807638463202, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (713682.6335871071, 3226.956818959182, (
                3226.956818959182, 2679.5691128214416, 1492.9298920980264,
                90.25446110770562, 0.0)),
            "liability_cf": (89924011.83197549, 406596.5591888569, (
                406596.5591888569, 337625.7082155016, 188109.1664043513, 11372.062099570909,
                -0.0)),
            "net_cf": (-89924011.83197549, 406596.5591888569, (
                -406596.5591888569, -337625.7082155016, -188109.1664043513,
                -11372.062099570909, 0.0)),
        },
        "result_pols": {
            "pols_if": (222.11621673251537, 1.0, (
                1.0, 0.8321271587158309, 0.4669747359940153, 0.02922186197839149,
                2.8126829879857872e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (222.07021256124582, 0.9539958287304812, (
                0.9539958287304812, 0.8321271587158309, 0.4669747359940153,
                0.02922186197839149, 2.8126829879857872e-08)),
            "surr_if": (493.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.9539958287304814, 0.004839864509327731, (
                0.0005258035903896063, 0.001756855314713095, 0.004331454458083935,
                0.001252953136030171, 2.8126829879857872e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (221.16274670737525, 1.0, (
                1.0, 0.8303703034011177, 0.46264328153593137, 0.02796890884236132, 0.0)),
            "crediting_rate": (12.325, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-11740593918.091568, 153383930.42650697, (
                68941669.33836012, 32397553.55405176, -14671674.787645034,
                -75297365.38471012, -153383930.42650697)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (198861213.9683596, 403369.6023698977, (
                403369.6023698977, 403369.6023698977, 403369.6023698977, 403369.6023698977,
                403369.6023698977)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 492, "months": (0, 122, 245, 368, 491),
        "result_cf": {
            "pols_if": (221.11621673251537, 0.9534700251400916, (
                0.9534700251400916, 0.8321271587158309, 0.4669747359940153,
                0.02922186197839149, 2.8126829879857872e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (88806959.59601846, 384366.718245502, (
                384366.718245502, 334946.1391026802, 186616.23651225326, 11281.807638463202,
                0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (710455.6767681477, 3074.9337459640165, (
                3074.9337459640165, 2679.5691128214416, 1492.9298920980264,
                90.25446110770562, 0.0)),
            "liability_cf": (89517415.27278662, 387441.651991466, (
                387441.651991466, 337625.7082155016, 188109.1664043513, 11372.062099570909,
                -0.0)),
            "net_cf": (-89517415.27278662, 387441.651991466, (
                -387441.651991466, -337625.7082155016, -188109.1664043513,
                -11372.062099570909, 0.0)),
        },
        "result_pols": {
            "pols_if": (221.11621673251537, 0.9534700251400916, (
                0.9534700251400916, 0.8321271587158309, 0.4669747359940153,
                0.02922186197839149, 2.8126829879857872e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (221.11621673251537, 0.9534700251400916, (
                0.9534700251400916, 0.8321271587158309, 0.4669747359940153,
                0.02922186197839149, 2.8126829879857872e-08)),
            "surr_if": (492.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.9534700251400917, 0.004839864509327731, (
                0.000580377563152197, 0.001756855314713095, 0.004331454458083935,
                0.001252953136030171, 2.8126829879857872e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (220.1627467073753, 0.9528896475769394, (
                0.9528896475769394, 0.8303703034011177, 0.46264328153593137,
                0.02796890884236132, 0.0)),
            "crediting_rate": (12.3, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-11809535587.429932, 153383930.42650697, (
                68680308.28699687, 32397553.55405176, -14671674.787645034,
                -75297365.38471012, -153383930.42650697)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (198457844.36598969, 403369.6023698977, (
                403369.6023698977, 403369.6023698977, 403369.6023698977, 403369.6023698977,
                403369.6023698977)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 282, "months": (0, 70, 140, 210, 281),
        "result_cf": {
            "pols_if": (46.130643214625536, 0.6058990816681854, (
                0.6058990816681854, 0.31091894342668097, 0.06037137484118599,
                0.0010460862682624866, 2.8126829879857872e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (18363297.93890234, 242962.48565571074, (
                242962.48565571074, 123575.07804743343, 23455.667923535093,
                383.4695601386171, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (146906.38351121874, 1943.6998852456861, (
                1943.6998852456861, 988.6006243794675, 187.64534338828076,
                3.0677564811089373, 0.0)),
            "liability_cf": (18510204.32241356, 244906.18554095642, (
                244906.18554095642, 124563.6786718129, 23643.313266923375, 386.537316619726,
                -0.0)),
            "net_cf": (-18510204.32241356, 244906.18554095642, (
                -244906.18554095642, -124563.6786718129, -23643.313266923375,
                -386.537316619726, 0.0)),
        },
        "result_pols": {
            "pols_if": (46.130643214625536, 0.6058990816681854, (
                0.6058990816681854, 0.31091894342668097, 0.06037137484118599,
                0.0010460862682624866, 2.8126829879857872e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (46.130643214625536, 0.6058990816681854, (
                0.6058990816681854, 0.31091894342668097, 0.06037137484118599,
                0.0010460862682624866, 2.8126829879857872e-08)),
            "surr_if": (282.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.6058990816681854, 0.004839864509327731, (
                0.0035669172506260795, 0.0045620010061346436, 0.002222055245145151,
                9.54207796246785e-05, 2.8126829879857872e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (45.524744132957345, 0.6023321644175593, (
                0.6023321644175593, 0.30635694242054634, 0.05814931959604084,
                0.000950665488637808, 0.0)),
            "crediting_rate": (7.049999999999999, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-19568726484.36364, 153383930.42650697, (
                -44645.3765438862, -30391006.382701878, -65438946.76489182,
                -105916884.95274536, -153383930.42650697)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (113750227.86831114, 403369.6023698977, (
                403369.6023698977, 403369.6023698977, 403369.6023698977, 403369.6023698977,
                403369.6023698977)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (2.8126829879857872e-08, 2.8126829879857872e-08, (
                2.8126829879857872e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "annuity_payments": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.0, 0.0, (
                0.0,)),
            "liability_cf": (0.0, 0.0, (
                -0.0,)),
            "net_cf": (0.0, 0.0, (
                0.0,)),
        },
        "result_pols": {
            "pols_if": (2.8126829879857872e-08, 2.8126829879857872e-08, (
                2.8126829879857872e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (2.8126829879857872e-08, 2.8126829879857872e-08, (
                2.8126829879857872e-08,)),
            "surr_if": (1.0, 1.0, (
                1.0,)),
            "pols_death": (2.8126829879857872e-08, 2.8126829879857872e-08, (
                2.8126829879857872e-08,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "payment_factor": (0.0, 0.0, (
                0.0,)),
            "crediting_rate": (0.025, 0.025, (
                0.025,)),
            "av_pp": (-153383930.42650697, 153383930.42650697, (
                -153383930.42650697,)),
            "cv_pp": (0.0, 0.0, (
                0.0,)),
            "annuity_pp": (403369.6023698977, 403369.6023698977, (
                403369.6023698977,)),
            "retention_pp": (0.0, 0.0, (
                0.0,)),
        },
    },
    16: {"rows": 372, "months": (0, 92, 185, 278, 371),
        "result_cf": {
            "pols_if": (112.44162518047631, 0.8356520284053757, (
                0.8356520284053757, 0.5987862455461316, 0.20307085769289812,
                0.005621679923649226, 2.8126829879857872e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (43611743.928330205, 325854.4069498226, (
                325854.4069498226, 232607.43447986987, 77770.78154306108, 2048.279376093706,
                0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (348893.9514266416, 2606.835255598581, (
                2606.835255598581, 1860.859475838959, 622.1662523444887, 16.386235008749647,
                0.0)),
            "liability_cf": (43960637.87975684, 328461.2422054212, (
                328461.2422054212, 234468.29395570882, 78392.94779540556, 2064.665611102456,
                -0.0)),
            "net_cf": (-43960637.87975684, 328461.2422054212, (
                -328461.2422054212, -234468.29395570882, -78392.94779540556,
                -2064.665611102456, 0.0)),
        },
        "result_pols": {
            "pols_if": (112.44162518047631, 0.8356520284053757, (
                0.8356520284053757, 0.5987862455461316, 0.20307085769289812,
                0.005621679923649226, 2.8126829879857872e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (112.44162518047631, 0.8356520284053757, (
                0.8356520284053757, 0.5987862455461316, 0.20307085769289812,
                0.005621679923649226, 2.8126829879857872e-08)),
            "surr_if": (372.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.835652028405376, 0.004839864509327731, (
                0.0017642973095847738, 0.003525044109318821, 0.004049149889277719,
                0.00037996765844086275, 2.8126829879857872e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (111.60597315207093, 0.8338877310957908, (
                0.8338877310957908, 0.5952612014368127, 0.1990217078036204,
                0.005241712265208363, 0.0)),
            "crediting_rate": (9.299999999999999, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-14698449951.020828, 137989609.1270638, (
                36976489.29521849, 5145081.402887524, -33779886.600147374,
                -80914312.42539816, -137989609.1270638)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (145364699.4254787, 390765.321036233, (
                390765.321036233, 390765.321036233, 390765.321036233, 390765.321036233,
                390765.321036233)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (2.286962907449304e-07, 3.518404472998929e-08, (
                3.518404472998929e-08, 2.9320037274991075e-08, 2.0524026092493752e-08,
                1.1728014909996432e-08, 2.932003727499108e-09)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (1.9751212145109136, 0.3291868690851522, (
                0.3291868690851522, 0.26933471106967, 0.17955647404644667,
                0.08977823702322334, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (0.015800969716087306, 0.0026334949526812174, (
                0.0026334949526812174, 0.00215467768855736, 0.0014364517923715731,
                0.0007182258961857866, 0.0)),
            "liability_cf": (1.9909221842270006, 0.33182036403783344, (
                0.33182036403783344, 0.27148938875822737, 0.18099292583881824,
                0.09049646291940912, -0.0)),
            "net_cf": (-1.9909221842270006, 0.33182036403783344, (
                -0.33182036403783344, -0.27148938875822737, -0.18099292583881824,
                -0.09049646291940912, 0.0)),
        },
        "result_pols": {
            "pols_if": (2.286962907449304e-07, 3.518404472998929e-08, (
                3.518404472998929e-08, 2.9320037274991075e-08, 2.0524026092493752e-08,
                1.1728014909996432e-08, 2.932003727499108e-09)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (2.286962907449304e-07, 3.518404472998929e-08, (
                3.518404472998929e-08, 2.9320037274991075e-08, 2.0524026092493752e-08,
                1.1728014909996432e-08, 2.932003727499108e-09)),
            "surr_if": (12.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (3.518404472998929e-08, 2.932003727499108e-09, (
                2.9320037274991076e-09, 2.9320037274991076e-09, 2.932003727499107e-09,
                2.932003727499108e-09, 2.932003727499108e-09)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (1.935122460149411e-07, 3.2252041002490184e-08, (
                3.2252041002490184e-08, 2.638803354749197e-08, 1.7592022364994646e-08,
                8.796011182497323e-09, 0.0)),
            "crediting_rate": (0.30000000000000004, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (-29835099536.563564, 2570763993.657437, (
                -2402330239.3303084, -2432671667.9401402, -2478418582.311555,
                -2524448772.845395, -2570763993.657437)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (122480385.93020602, 10206698.827517169, (
                10206698.827517169, 10206698.827517169, 10206698.827517169,
                10206698.827517169, 10206698.827517169)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 107, "months": (0, 26, 53, 79, 106),
        "result_cf": {
            "pols_if": (93.83531790924116, 0.9745969677117139, (
                0.9745969677117139, 0.9251164662894567, 0.8753302174222645,
                0.8285699593821121, 0.795391887285533)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (14932087.839248003, 155103.24762296118, (
                155103.24762296118, 147223.36879244694, 139293.5687195291,
                131843.68543301927, 126552.76809458938)),
            "claims_death": (4094023.965711667, 48291.7452952898, (
                31755.241153124887, 33945.58939911078, 37047.89631021098, 41447.59338063952,
                48222.632348806335)),
            "claims_lapse": (13795978.319281103, 156595.11041436676, (
                156595.11041436676, 150200.84723669436, 143730.7930434711,
                137603.0112667498, 0.0)),
            "claims_maturity": (79495349.97187257, 79495349.97187257, (
                0.0, 0.0, 0.0, 0.0, 79495349.97187257)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (119456.70271398402, 1240.8259809836893, (
                1240.8259809836893, 1177.7869503395757, 1114.348549756233,
                1054.7494834641543, 1012.422144756715)),
            "liability_cf": (112436896.79882732, 79671137.79446071, (
                344694.4251714365, 332547.59237859165, 321186.6066229674,
                311949.03956387274, 79671137.79446071)),
            "net_cf": (-112436896.79882732, 79671137.79446071, (
                -344694.4251714365, -332547.59237859165, -321186.6066229674,
                -311949.03956387274, -79671137.79446071)),
        },
        "result_pols": {
            "pols_if": (93.83531790924116, 0.9745969677117139, (
                0.9745969677117139, 0.9251164662894567, 0.8753302174222645,
                0.8285699593821121, 0.795391887285533)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (104.55597773602857, 0.9961623888904386, (
                0.9961623888904386, 0.9878969966108578, 0.9782019061656604,
                0.9673773986045799, 0.9539958287304812)),
            "surr_if": (95.9689944068179, 0.9783515002983147, (
                0.9783515002983147, 0.9364503277803454, 0.8948359351019559,
                0.8565115957611844, 0.8337477621301463)),
            "pols_death": (0.03795839952167578, 0.0004410542119913649, (
                0.0003008588864827901, 0.00031858139082180923, 0.00034414158121199944,
                0.0003810487099897431, 0.00043838756680733034)),
            "pols_lapse": (0.14168506847131207, 0.001638904943623508, (
                0.001638904943623508, 0.0015556418748715482, 0.0014718513112268502,
                0.0013931318083486108, 0.0)),
            "payment_factor": (93.79735950971948, 0.9742961088252311, (
                0.9742961088252311, 0.9247978848986348, 0.8749860758410525,
                0.8281889106721223, 0.7949534997187256)),
            "crediting_rate": (2.675, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (10448793450.360556, 99953307.73472705, (
                95511080.8868595, 96512724.49791871, 97611197.96560389, 98728259.15728006,
                99953307.73472705)),
            "cv_pp": (10448793450.360556, 99953307.73472705, (
                95511080.8868595, 96512724.49791871, 97611197.96560389, 98728259.15728006,
                99953307.73472705)),
            "annuity_pp": (17033884.6120074, 159195.1832897986, (
                159195.1832897893, 159195.18328978855, 159195.1832897885, 159195.1832897891,
                159195.1832897986)),
            "retention_pp": (4488919.113140547, 46692.265272945166, (
                37542.00529284766, 39605.22713236444, 41867.90262256238, 44168.86578081006,
                46692.265272945166)),
        },
    },
    19: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (9.5737054640665, 0.8002301356900147, (
                0.8002301356900147, 0.7993482703571244, 0.7980272942015328,
                0.7967085010468538, 0.7953918872855331)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (1523247.7810839186, 127322.56941906559, (
                127322.56941906559, 127182.25808229299, 126972.08094602876,
                126762.25114145203, 126552.7680945894)),
            "claims_death": (579082.5174738946, 48291.74529528981, (
                48291.74529528981, 48278.872905192235, 48259.81924413218,
                48241.072145562575, 48222.63234880634)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (79495349.97187258, 79495349.97187258, (
                0.0, 0.0, 0.0, 0.0, 79495349.97187258)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (12185.98224867135, 1018.5805553525248, (
                1018.5805553525248, 1017.4580646583439, 1015.77664756823,
                1014.0980091316162, 1012.4221447567152)),
            "liability_cf": (81609866.25267906, 79671137.79446073, (
                176632.89526970792, 176478.58905214356, 176247.67683772917,
                176017.42129614623, 79671137.79446073)),
            "net_cf": (-81609866.25267906, 79671137.79446073, (
                -176632.89526970792, -176478.58905214356, -176247.67683772917,
                -176017.42129614623, -79671137.79446073)),
        },
        "result_pols": {
            "pols_if": (9.5737054640665, 0.8002301356900147, (
                0.8002301356900147, 0.7993482703571244, 0.7980272942015328,
                0.7967085010468538, 0.7953918872855331)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (11.48273602510979, 0.9597988408934408, (
                0.9597988408934408, 0.9587411285097371, 0.9571567450599794,
                0.9555749799091985, 0.9539958287304813)),
            "surr_if": (10.004973145561756, 0.8337477621301463, (
                0.8337477621301463, 0.8337477621301463, 0.8337477621301463,
                0.8337477621301463, 0.8337477621301463)),
            "pols_death": (0.005276635971288832, 0.00044105421199136497, (
                0.00044105421199136497, 0.0004405681637883127, 0.00043984009560969875,
                0.0004391132306121502, 0.0004383875668073304)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (9.568428828095211, 0.7997890814780233, (
                0.7997890814780233, 0.7989077021933361, 0.7975874541059231,
                0.7962693878162416, 0.7949534997187258)),
            "crediting_rate": (0.30000000000000004, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (1196385313.2461145, 99953307.73472705, (
                99445984.33854595, 99537372.88871406, 99675162.84688738, 99813806.0344229,
                99953307.73472705)),
            "cv_pp": (1196385313.2461145, 99953307.73472705, (
                99445984.33854595, 99537372.88871406, 99675162.84688738, 99813806.0344229,
                99953307.73472705)),
            "annuity_pp": (1910342.1994774689, 159195.1832897986, (
                159195.1832897886, 159195.18328978986, 159195.1832897892, 159195.1832897857,
                159195.1832897986)),
            "retention_pp": (554015.6614540465, 46692.265272945166, (
                45647.2621409615, 45835.50759124488, 46119.332344711074, 46404.91461096684,
                46692.265272945166)),
        },
    },
    20: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.795391887285533, 0.795391887285533, (
                0.795391887285533,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "annuity_payments": (126552.76809458938, 126552.76809458938, (
                126552.76809458938,)),
            "claims_death": (48222.632348806335, 48222.632348806335, (
                48222.632348806335,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (79495349.97187257, 79495349.97187257, (
                79495349.97187257,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "expenses": (1012.422144756715, 1012.422144756715, (
                1012.422144756715,)),
            "liability_cf": (79671137.79446071, 79671137.79446071, (
                79671137.79446071,)),
            "net_cf": (-79671137.79446071, 79671137.79446071, (
                -79671137.79446071,)),
        },
        "result_pols": {
            "pols_if": (0.795391887285533, 0.795391887285533, (
                0.795391887285533,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (0.9539958287304812, 0.9539958287304812, (
                0.9539958287304812,)),
            "surr_if": (0.8337477621301463, 0.8337477621301463, (
                0.8337477621301463,)),
            "pols_death": (0.00043838756680733034, 0.00043838756680733034, (
                0.00043838756680733034,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "payment_factor": (0.7949534997187256, 0.7949534997187256, (
                0.7949534997187256,)),
            "crediting_rate": (0.025, 0.025, (
                0.025,)),
            "av_pp": (99953307.73472705, 99953307.73472705, (
                99953307.73472705,)),
            "cv_pp": (99953307.73472705, 99953307.73472705, (
                99953307.73472705,)),
            "annuity_pp": (159195.1832897986, 159195.1832897986, (
                159195.1832897986,)),
            "retention_pp": (46692.265272945166, 46692.265272945166, (
                46692.265272945166,)),
        },
    },
    21: {"rows": 60, "months": (0, 14, 29, 44, 59),
        "result_cf": {
            "pols_if": (50.0804288980496, 0.8863057326047369, (
                0.8863057326047369, 0.8608543482520444, 0.8339153763946097,
                0.8072568749935158, 0.795391887285533)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (9798505.691763649, 173422.80620476004, (
                173422.80620476004, 168437.5690457651, 163160.7299571747,
                157938.18049406668, 155609.15911965672)),
            "claims_death": (2441356.6035734154, 46323.92388545305, (
                36598.4044751629, 38328.46865710078, 40279.74008362242, 42559.07196257576,
                46043.8461417739)),
            "claims_lapse": (6472289.827808285, 141623.82039947627, (
                141623.82039947627, 137552.68150197342, 133243.4091074471,
                128978.47173630742, 0.0)),
            "claims_maturity": (79495349.97187257, 79495349.97187257, (
                0.0, 0.0, 0.0, 0.0, 79495349.97187257)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (78388.04553410917, 1387.3824496380803, (
                1387.3824496380803, 1347.5005523661207, 1305.2858396573977,
                1263.5054439525334, 1244.8732729572537)),
            "liability_cf": (98285890.14055203, 79698247.85040696, (
                353032.4135290373, 345666.21975720546, 337989.1649879017, 330739.2296369024,
                79698247.85040696)),
            "net_cf": (-98285890.14055203, 79698247.85040696, (
                -353032.4135290373, -345666.21975720546, -337989.1649879017,
                -330739.2296369024, -79698247.85040696)),
        },
        "result_pols": {
            "pols_if": (50.0804288980496, 0.8863057326047369, (
                0.8863057326047369, 0.8608543482520444, 0.8339153763946097,
                0.8072568749935158, 0.795391887285533)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (58.0841260433305, 0.9805126021465369, (
                0.9805126021465369, 0.9750694372124106, 0.9687132805454827,
                0.9617283749245357, 0.9539958287304812)),
            "surr_if": (51.72143442618639, 0.9039207967999978, (
                0.9039207967999978, 0.882864661119016, 0.8608485019685409,
                0.8393813638459603, 0.8337477621301463)),
            "pols_death": (0.023244374022407085, 0.0004410542119913649, (
                0.0003484566740470618, 0.00036492876946682645, 0.0003835069987967478,
                0.0004052087209613993, 0.00043838756680733034)),
            "pols_lapse": (0.06810785886360399, 0.0014903064337522497, (
                0.0014903064337522497, 0.0014474658686938172, 0.001402119426575262,
                0.0013572395215858933, 0.0)),
            "payment_factor": (50.057184524027186, 0.8859572759306898, (
                0.8859572759306898, 0.8604894194825776, 0.8335318693958129,
                0.8068516662725544, 0.7949534997187256)),
            "crediting_rate": (1.4999999999999996, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (5701799999.999999, 95029999.99999999, (
                95029999.99999999, 95029999.99999999, 95029999.99999999, 95029999.99999999,
                95029999.99999999)),
            "cv_pp": (5701799999.999999, 95029999.99999999, (
                95029999.99999999, 95029999.99999999, 95029999.99999999, 95029999.99999999,
                95029999.99999999)),
            "annuity_pp": (11744774.443389338, 195746.24072315564, (
                195746.24072315564, 195746.24072315564, 195746.24072315564,
                195746.24072315564, 195746.24072315564)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (126.27932638188756, 0.8889545933978759, (
                0.8889545933978759, 0.8062520303274664, 0.7140549095692603,
                0.6047262306299913, 0.4754188209782308)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (6009759.121258974, 53292.35092721719, (
                53292.35092721719, 48321.289656370485, 28228.36312082242,
                23868.899042850404, 18722.0577336278)),
            "claims_death": (23234175.33887966, 290886.9884839511, (
                39839.464706490115, 59797.78306804502, 108935.63569696393,
                196143.49537465625, 275112.10116796585)),
            "claims_lapse": (19769722.36639923, 143760.4571616966, (
                143760.4571616966, 131553.21990737514, 117562.46973441765,
                100399.63859512642, 0.0)),
            "claims_maturity": (47291780.18767038, 47291780.18767038, (
                0.0, 0.0, 0.0, 0.0, 47291780.18767038)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (48078.07297007181, 426.3388074177375, (
                426.3388074177375, 386.5703172509639, 225.82690496657938,
                190.95119234280324, 149.77646186902243)),
            "liability_cf": (96353515.08717832, 47585764.123033844, (
                237318.61160282165, 240058.86294904162, 254952.29545717058,
                320602.9842049759, 47585764.123033844)),
            "net_cf": (-96353515.08717832, 47585764.123033844, (
                -237318.61160282165, -240058.86294904162, -254952.29545717058,
                -320602.9842049759, -47585764.123033844)),
        },
        "result_pols": {
            "pols_if": (126.27932638188756, 0.8889545933978759, (
                0.8889545933978759, 0.8062520303274664, 0.7140549095692603,
                0.6047262306299913, 0.4754188209782308)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (160.53895881111902, 0.9834430146367864, (
                0.9834430146367864, 0.9605312496256783, 0.9176445783219944,
                0.8383085905937306, 0.6978802894366659)),
            "surr_if": (140.5584424468792, 0.9039207967999978, (
                0.9039207967999978, 0.8393813638459603, 0.7781388638234878,
                0.7213647067623332, 0.6812326242398855)),
            "pols_death": (0.21380541636370126, 0.0026504206134611084, (
                0.00037521027285022, 0.0005585113212606645, 0.0010085325304518258,
                0.001799595686188947, 0.0025010191015269623)),
            "pols_lapse": (0.20223137515746967, 0.0014947171918416866, (
                0.0014947171918416866, 0.0013552913527868293, 0.0011994456528937661,
                0.001014208548819049, 0.0)),
            "payment_factor": (126.06552096552385, 0.8885793831250256, (
                0.8885793831250256, 0.8056935190062058, 0.7130463770388085,
                0.6029266349438024, 0.47291780187670385)),
            "crediting_rate": (1.5, 0.01, (
                0.01, 0.01, 0.0075, 0.0075, 0.0075)),
            "av_pp": (17644466008.551918, 99977316.34576331, (
                96159242.05640994, 97045847.45111656, 97992555.50523447, 98971033.55777821,
                99977316.34576331)),
            "cv_pp": (17644466008.551918, 99977316.34576331, (
                96159242.05640994, 97045847.45111656, 97992555.50523447, 98971033.55777821,
                99977316.34576331)),
            "annuity_pp": (8349094.310303576, 59974.77764990974, (
                59974.777649909534, 59974.7776499097, 39588.397094241256,
                39588.397094242115, 39588.3970942352)),
            "retention_pp": (3840757.943589787, 22683.65423668921, (
                19792.97868252095, 20528.451649814837, 21447.422524745845,
                22056.879126915213, 22683.65423668921)),
        },
    },
    23: {"rows": 119, "months": (0, 29, 59, 88, 118),
        "result_cf": {
            "pols_if": (75.48876882563442, 0.7728823282927533, (
                0.7728823282927533, 0.7118469313859148, 0.6415743830152596,
                0.5621159989731698, 0.4754188209782308)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (2981229.9889424047, 30567.07737018199, (
                30567.07737018199, 28141.076262225102, 25336.288294654543,
                22173.25480308817, 18722.0577336278)),
            "claims_death": (19955154.928216375, 290886.9884839511, (
                81659.67493821472, 108620.36531231049, 171897.42633463844,
                220970.3025782329, 275112.10116796585)),
            "claims_lapse": (11507090.46809157, 126529.03887301711, (
                126529.03887301711, 117224.60819998202, 106240.81540775133,
                93580.53231872997, 0.0)),
            "claims_maturity": (47291780.18767038, 47291780.18767038, (
                0.0, 0.0, 0.0, 0.0, 47291780.18767038)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (23849.839911539235, 244.5366189614559, (
                244.5366189614559, 225.12861009780082, 202.69030635723632,
                177.38603842470536, 149.77646186902243)),
            "liability_cf": (81759105.41283226, 47585764.123033844, (
                239000.32780037526, 254211.1783846154, 303677.22034340154,
                336901.4757384757, 47585764.123033844)),
            "net_cf": (-81759105.41283226, 47585764.123033844, (
                -239000.32780037526, -254211.1783846154, -303677.22034340154,
                -336901.4757384757, -47585764.123033844)),
        },
        "result_pols": {
            "pols_if": (75.48876882563442, 0.7728823282927533, (
                0.7728823282927533, 0.7118469313859148, 0.6415743830152596,
                0.5621159989731698, 0.4754188209782308)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (101.48330094379679, 0.9475099534031414, (
                0.9475099534031414, 0.9163484953510241, 0.8686721130321807,
                0.7991686913469394, 0.6978802894366659)),
            "surr_if": (88.11198200514924, 0.8156983739503911, (
                0.8156983739503911, 0.7768299233287099, 0.7385691026453981,
                0.7033759018083717, 0.6812326242398855)),
            "pols_death": (0.18311848961602564, 0.0026504206134611084, (
                0.0007602012609978275, 0.0010054139778102997, 0.0015816034556297037,
                0.0020212128593594158, 0.0025010191015269623)),
            "pols_lapse": (0.11684603680002287, 0.0012988194857919068, (
                0.0012988194857919068, 0.0011957367646861412, 0.0010765590879433312,
                0.0009421592732896105, 0.0)),
            "payment_factor": (75.3056503360184, 0.7721221270317554, (
                0.7721221270317554, 0.7108415174081045, 0.6399927795596299,
                0.5600947861138104, 0.47291780187670385)),
            "crediting_rate": (0.8925, 0.0075, (
                0.0075, 0.0075, 0.0075, 0.0075, 0.0075)),
            "av_pp": (11741932995.70894, 99977316.34576331, (
                97397417.71979958, 98014002.92775922, 98663675.00135612, 99303333.17613868,
                99977316.34576331)),
            "cv_pp": (11741932995.70894, 99977316.34576331, (
                97397417.71979958, 98014002.92775922, 98663675.00135612, 99303333.17613868,
                99977316.34576331)),
            "annuity_pp": (4711019.254214758, 39588.39709424469, (
                39588.397094239524, 39588.39709424133, 39588.39709424236, 39588.39709424219,
                39588.3970942352)),
            "retention_pp": (2602582.280200176, 22683.65423668921, (
                21076.733931793115, 21460.78130496906, 21865.437222870238,
                22263.85586572083, 22683.65423668921)),
        },
    },
    24: {"rows": 60, "months": (0, 14, 29, 44, 59),
        "result_cf": {
            "pols_if": (51.72143442618639, 0.9039207967999978, (
                0.9039207967999978, 0.882864661119016, 0.8608485019685409,
                0.8393813638459603, 0.8337477621301463)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (46271491.769656315, 808673.6992811647, (
                808673.6992811647, 789836.2710529544, 770139.9780511721, 750934.8551465721,
                745894.8720463618)),
            "claims_death": (232443.74022407088, 4410.542119913649, (
                3484.5667404706182, 3649.2876946682645, 3835.069987967479,
                4052.087209613993, 4383.875668073303)),
            "claims_lapse": (2154307.506335616, 75499.67296004386, (
                75499.67296004386, 57044.4474746205, 37650.5166685413, 18639.06995771005,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (370171.9341572506, 6469.389594249317, (
                6469.389594249317, 6318.690168423635, 6161.119824409377, 6007.478841172577,
                5967.158976370894)),
            "liability_cf": (49028414.95037326, 894127.3285759285, (
                894127.3285759285, 856848.6963906668, 817786.6845320902, 779633.4911550687,
                756245.906690806)),
            "net_cf": (-49028414.95037326, 894127.3285759285, (
                -894127.3285759285, -856848.6963906668, -817786.6845320902,
                -779633.4911550687, -756245.906690806)),
        },
        "result_pols": {
            "pols_if": (51.72143442618639, 0.9039207967999978, (
                0.9039207967999978, 0.882864661119016, 0.8608485019685409,
                0.8393813638459603, 0.8337477621301463)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (58.0841260433305, 0.9805126021465369, (
                0.9805126021465369, 0.9750694372124106, 0.9687132805454827,
                0.9617283749245357, 0.9539958287304812)),
            "surr_if": (51.72143442618639, 0.9039207967999978, (
                0.9039207967999978, 0.882864661119016, 0.8608485019685409,
                0.8393813638459603, 0.8337477621301463)),
            "pols_death": (0.023244374022407085, 0.0004410542119913649, (
                0.0003484566740470618, 0.00036492876946682645, 0.0003835069987967478,
                0.0004052087209613993, 0.00043838756680733034)),
            "pols_lapse": (0.07017303466985153, 0.001520523636603538, (
                0.001520523636603538, 0.0014851042147783003, 0.0014480698966233996,
                0.0014119591101018688, 0.0)),
            "payment_factor": (51.72143442618639, 0.9039207967999978, (
                0.9039207967999978, 0.882864661119016, 0.8608485019685409,
                0.8393813638459603, 0.8337477621301463)),
            "crediting_rate": (1.4999999999999996, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (1569679406.8567023, 50444453.49358012, (
                50444453.49358012, 39224905.77012924, 26839826.244469486,
                14066510.980903164, 892789.9333780262)),
            "cv_pp": (1569679406.8567023, 50444453.49358012, (
                50444453.49358012, 39224905.77012924, 26839826.244469486,
                14066510.980903164, 892789.9333780262)),
            "annuity_pp": (53677736.06784874, 894628.9344641493, (
                894628.9344641468, 894628.9344641458, 894628.934464146, 894628.9344641448,
                894628.9344641493)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    25: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.8337477621301463, 0.8337477621301463, (
                0.8337477621301463,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "annuity_payments": (745894.8720463618, 745894.8720463618, (
                745894.8720463618,)),
            "claims_death": (4383.875668073303, 4383.875668073303, (
                4383.875668073303,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "expenses": (5967.158976370894, 5967.158976370894, (
                5967.158976370894,)),
            "liability_cf": (756245.906690806, 756245.906690806, (
                756245.906690806,)),
            "net_cf": (-756245.906690806, 756245.906690806, (
                -756245.906690806,)),
        },
        "result_pols": {
            "pols_if": (0.8337477621301463, 0.8337477621301463, (
                0.8337477621301463,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (0.9539958287304812, 0.9539958287304812, (
                0.9539958287304812,)),
            "surr_if": (0.8337477621301463, 0.8337477621301463, (
                0.8337477621301463,)),
            "pols_death": (0.00043838756680733034, 0.00043838756680733034, (
                0.00043838756680733034,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "payment_factor": (0.8337477621301463, 0.8337477621301463, (
                0.8337477621301463,)),
            "crediting_rate": (0.025, 0.025, (
                0.025,)),
            "av_pp": (892789.9333780262, 892789.9333780262, (
                892789.9333780262,)),
            "cv_pp": (892789.9333780262, 892789.9333780262, (
                892789.9333780262,)),
            "annuity_pp": (894628.9344641493, 894628.9344641493, (
                894628.9344641493,)),
            "retention_pp": (0.0, 0.0, (
                0.0,)),
        },
    },
    26: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (4489100911.069624, 18704587.129456855, (
                18704587.129456792, 18704587.12945676, 18704587.129456762,
                18704587.129456773, 18704587.129456855)),
            "claims_death": (68856717.88250284, 890947.905374203, (
                63674.44846117468, 91322.2403385741, 174164.120654705, 382907.7400085231,
                871114.8528548548)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (35912807.28855699, 149636.69703565486, (
                149636.69703565433, 149636.69703565407, 149636.6970356541,
                149636.6970356542, 149636.69703565486)),
            "liability_cf": (4593870436.2406845, 19745171.731866617, (
                18917898.274953622, 18945546.06683099, 19028387.947147124,
                19237131.56650095, 19725338.679347366)),
            "net_cf": (-4593870436.2406845, 19745171.731866617, (
                -18917898.274953622, -18945546.06683099, -19028387.947147124,
                -19237131.56650095, -19725338.679347366)),
        },
        "result_pols": {
            "pols_if": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (227.95154163229003, 0.9881405399645979, (
                0.9881405399645979, 0.9791793124306779, 0.9631357626894281,
                0.9292881903545703, 0.8521693339053029)),
            "surr_if": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.13771343576500567, 0.0017818958107484058, (
                0.00012734889692234935, 0.0001826444806771482, 0.00034832824130941,
                0.0007658154800170462, 0.0017422297057097093)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "crediting_rate": (6.000000000000001, 0.025, (
                0.025, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (461259993497.9618, 3538980846.6351004, (
                3538980846.6351004, 2823652484.8087206, 2001435775.9969556,
                1071173038.8714316, 18666137.94150704)),
            "cv_pp": (461259993497.9618, 3538980846.6351004, (
                3538980846.6351004, 2823652484.8087206, 2001435775.9969556,
                1071173038.8714316, 18666137.94150704)),
            "annuity_pp": (4489100911.069624, 18704587.129456855, (
                18704587.129456792, 18704587.12945676, 18704587.129456762,
                18704587.129456773, 18704587.129456855)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    27: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (502.18626717044134, 1.0, (
                0.0, 1.0, 0.8915455162637076, 0.3717138035449679, 2.6931550305551196e-08)),
            "premiums": (10000000.0, 10000000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (15831852.189475162, 31587.047384349044, (
                0.0, 31587.047384349044, 28140.037360615035, 11614.4850266213, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (200000.0, 200000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (276654.8175158014, 150252.6963790748, (
                0.0, 252.69637907479236, 225.12029888492032, 92.91588021297041, 0.0)),
            "liability_cf": (6308507.006990973, 9618160.256236576, (
                -0.0, 31839.743763423838, 28365.157659499957, 11707.40090683427, -0.0)),
            "net_cf": (-6308507.006990973, 9618160.256236576, (
                0.0, -31839.743763423838, -28365.157659499957, -11707.40090683427, 0.0)),
        },
        "result_pols": {
            "pols_if": (502.18626717044134, 1.0, (
                0.0, 1.0, 0.8915455162637076, 0.3717138035449679, 2.6931550305551196e-08)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (500.5940998536765, 1.0, (
                0.0, 0.9759308716490688, 0.8915455162637076, 0.3717138035449679,
                2.6931550305551196e-08)),
            "surr_if": (792.0, 1.0, (
                0.0, 1.0, 1.0, 1.0, 1.0)),
            "pols_death": (0.9999999999999986, 0.004634189315389368, (
                0.0, 0.0002336710871248538, 0.0006728424677374238, 0.0040160923503431995,
                2.6931550305551196e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "payment_factor": (501.21342450385634, 1.0, (
                0.0, 1.0, 0.8908726737959701, 0.3676977111946247, 0.0)),
            "crediting_rate": (19.800000000000004, 0.025, (
                0.0, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (823286603.9045522, 13611481.450643517, (
                0.0, 8249873.135559515, 4008518.090119503, -2771924.940677134,
                -13611481.450643517)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_pp": (25016941.52840444, 31587.047384349044, (
                0.0, 31587.047384349044, 31587.047384349044, 31587.047384349044,
                31587.047384349044)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    28: {"rows": 133, "months": (0, 33, 66, 99, 132),
        "result_cf": {
            "pols_if": (106.68227878026195, 1.0, (
                0.0, 0.9610994284225644, 0.8991189511606779, 0.839295278706404,
                0.795391887285533)),
            "premiums": (100000000.0, 100000000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (16976657.346816383, 159148.2774351536, (
                0.0, 152955.1677006714, 143082.89608153174, 133550.31938848496,
                126552.76809458938)),
            "claims_death": (4494012.508201681, 48291.7452952898, (
                0.0, 31394.06555188677, 35331.77181817058, 41882.34065895786,
                48222.632348806335)),
            "claims_lapse": (15854560.387612402, 159868.37278718365, (
                0.0, 154854.61270879366, 146828.00697812613, 139012.13534906702, 0.0)),
            "claims_maturity": (79495349.97187257, 79495349.97187257, (
                0.0, 0.0, 0.0, 0.0, 79495349.97187257)),
            "commissions": (2000000.0, 2000000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1635813.258774531, 1501273.1862194813, (
                0.0, 1223.641341605371, 1144.6631686522542, 1068.4025551078798,
                1012.422144756715)),
            "liability_cf": (20456393.47327757, 96148752.96831389, (
                -0.0, 340427.4873029572, 326387.3380464807, 315513.1979516177,
                79671137.79446071)),
            "net_cf": (-20456393.47327757, 96148752.96831389, (
                0.0, -340427.4873029572, -326387.3380464807, -315513.1979516177,
                -79671137.79446071)),
        },
        "result_pols": {
            "pols_if": (106.68227878026195, 1.0, (
                0.0, 0.9610994284225644, 0.8991189511606779, 0.839295278706404,
                0.795391887285533)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (117.53302033977292, 1.0, (
                0.0, 0.9940117683570241, 0.983034252770001, 0.9700510072478639,
                0.9539958287304812)),
            "surr_if": (108.83859316135153, 1.0, (
                0.0, 0.9668893860393024, 0.9146364418402858, 0.8652073678966351,
                0.8337477621301463)),
            "pols_death": (0.04175740272037598, 0.0004410542119913649, (
                0.0, 0.0002966921849894273, 0.00032984759167750796, 0.00038598114695112795,
                0.00043838756680733034)),
            "pols_lapse": (0.1632890975608979, 0.001681646920067617, (
                0.0, 0.0016162071674138418, 0.0015118913970520716, 0.0014111650273136208,
                0.0)),
            "payment_factor": (106.64052137754159, 0.9997053563200397, (
                0.0, 0.960802736237575, 0.8987891035690003, 0.8389092975594529,
                0.7949534997187256)),
            "crediting_rate": (2.999999999999999, 0.025, (
                0.0, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (11687056076.846684, 99953307.73472705, (
                0.0, 95775504.44855194, 97074682.99876884, 98465146.1096095,
                99953307.73472705)),
            "cv_pp": (11687056076.846684, 99953307.73472705, (
                0.0, 95775504.44855194, 97074682.99876884, 98465146.1096095,
                99953307.73472705)),
            "annuity_pp": (19103421.994774662, 159195.1832897986, (
                0.0, 159195.18328978884, 159195.18328978855, 159195.18328978866,
                159195.1832897986)),
            "retention_pp": (4970000.000000141, 46692.265272945166, (
                0.0, 38086.67453582323, 40762.76963456199, 43626.89598214984,
                46692.265272945166)),
        },
    },
    29: {"rows": 133, "months": (0, 33, 66, 99, 132),
        "result_cf": {
            "pols_if": (108.83859316135153, 1.0, (
                0.0, 0.9668893860393024, 0.9146364418402858, 0.8652073678966351,
                0.8337477621301463)),
            "premiums": (100000000.0, 100000000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_payments": (97370154.62851664, 894628.9344641458, (
                0.0, 865007.2211770341, 818260.2253856536, 774039.5456318951,
                745894.8720463618)),
            "claims_death": (417574.0272037599, 4410.542119913649, (
                0.0, 2966.9218498942732, 3298.47591677508, 3859.8114695112795,
                4383.875668073303)),
            "claims_lapse": (9187258.643794056, 158678.38646832673, (
                0.0, 130192.3820715886, 84858.30390462054, 41498.3762161741, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (2000000.0, 2000000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2278961.237028133, 1507157.0314757132, (
                0.0, 6920.057769416272, 6546.081803085228, 6192.3163650551605,
                5967.158976370894)),
            "liability_cf": (11253948.536542572, 95436589.21079223, (
                -0.0, 1005086.5828679331, 912963.0870101345, 825590.0496826356,
                756245.906690806)),
            "net_cf": (-11253948.536542572, 95436589.21079223, (
                0.0, -1005086.5828679331, -912963.0870101345, -825590.0496826356,
                -756245.906690806)),
        },
        "result_pols": {
            "pols_if": (108.83859316135153, 1.0, (
                0.0, 0.9668893860393024, 0.9146364418402858, 0.8652073678966351,
                0.8337477621301463)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (117.53302033977292, 1.0, (
                0.0, 0.9940117683570241, 0.983034252770001, 0.9700510072478639,
                0.9539958287304812)),
            "surr_if": (108.83859316135153, 1.0, (
                0.0, 0.9668893860393024, 0.9146364418402858, 0.8652073678966351,
                0.8337477621301463)),
            "pols_death": (0.04175740272037598, 0.0004410542119913649, (
                0.0, 0.0002966921849894273, 0.00032984759167750796, 0.00038598114695112795,
                0.00043838756680733034)),
            "pols_lapse": (0.16625223786985366, 0.001682142552739574, (
                0.0, 0.0016264457800489514, 0.0015385488791058591, 0.0014554021304827335,
                0.0)),
            "payment_factor": (108.83859316135153, 1.0, (
                0.0, 0.9668893860393024, 0.9146364418402858, 0.8652073678966351,
                0.8337477621301463)),
            "crediting_rate": (2.999999999999999, 0.025, (
                0.0, 0.025, 0.025, 0.025, 0.025)),
            "av_pp": (5983714490.394179, 95029999.99999999, (
                0.0, 80775414.94046237, 55934180.005430155, 29347518.149658833,
                892789.9333780262)),
            "cv_pp": (5983714490.394179, 95029999.99999999, (
                0.0, 80775414.94046237, 55934180.005430155, 29347518.149658833,
                892789.9333780262)),
            "annuity_pp": (107355472.13569754, 894628.9344641493, (
                0.0, 894628.9344641466, 894628.9344641468, 894628.934464146,
                894628.9344641493)),
            "retention_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Immediate_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# Immediate's own: the comparison on the splice grid (TestTheSplice, whose fixture builds
# it), at the contract's extremes, on a crediting basis of 0%, on points counting no
# contract and on keys written as floats; the refusals; the deepest calls on a 1 MiB stack;
# a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _immediate_c4_also, the spec's c4_also,
# which the conventions' C4 passes on the committed points: every cell of a code at every
# code it takes, in every month of the frame and the month after it (UKLIB-SEC-PLAN.md,
# M15).  TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _immediate_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _IMMEDIATE_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code: each of a
    month and one more parameter, a timing or a kind, read from the space, so that such a
    cell added later, under whatever name, is held with the others."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {size[1] for key, size in sizes.items()
                if isinstance(size, tuple) and key[0] == "t"}
    return width


def _refused_code(parameter, code):
    """What a cell of a code refuses a code it does not take with, by its parameter's name:
    ``invalid timing``, the count's, and ``Immediate_KR_S``'s ``unknown claim kind``,
    naming the code, the claims'."""
    if parameter == "timing":
        return "ValueError: invalid timing"
    return f"ValueError: unknown claim kind: {code}"


def _codes_taken(proj, width):
    """``({cell: codes}, lines)``: the codes each cell of :func:`_coded_cells` takes on
    point ``proj``, in modelx, and a line for each other raise.

    Each such cell is asked every code of the caches' inner width, ``width``, in the
    point's first month on the books, and the codes it takes are those it does not refuse
    by its parameter's message (:func:`_refused_code`).  A refused call caches nothing.
    """
    taken, lines, t = {}, [], proj.t_entry()
    for cell, parameters in sorted(_coded_cells(proj).items()):
        taken[cell] = set()
        for code in range(width):
            try:
                proj.cells[cell](t, code)
            except Exception as err:            # a code the cell does not take
                if _raised(err) != _refused_code(parameters[-1], code):
                    lines.append(f"{cell}{(t, code)} raised {_raised(err)}")
                continue
            taken[cell].add(code)
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_immediate_c4_also` asks of each
    cell of a code, the arguments of each call, over the point's frame; its References are
    the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  An Immediate row runs at most 912 months, shorter than
# Term's 972, whose twenty rows peaked at 1.2 GB here (KRLIB-SEC-PLAN.md §6.1, *Record --
# M2*).
C4_CHUNK = 20


# The contract's extremes (product-spec.md, held by proj_len() and Data): the longest frame,
# the life shape from the youngest issue age, 45, to the limiting age, 110, 792 months, with
# the shipped 10-year guarantee and with a guarantee as long as the frame, 66 years; the
# inheritance and certain shapes for the longest term their menus write, 30 years, from 45;
# and the certain shape for 30 years from the oldest issue age, 80, to attained age 109.
# Each as (the S point it changes, its changes).
EXTREMES = {
    31: (4, {}),
    32: (4, {"annuity_term": 66}),
    33: (6, {"age_at_entry": YOUNGEST, "annuity_term": LONGEST_TERM}),
    34: (7, {"age_at_entry": YOUNGEST, "annuity_term": LONGEST_TERM}),
    35: (9, {"age_at_entry": YOUNGEST, "annuity_term": LONGEST_TERM}),
    36: (9, {"age_at_entry": 80, "annuity_term": LONGEST_TERM}),
}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, its twin bought at the valuation date,
    the same bought ``future_horizon_mth``, 120 months, after it, and the same restated in
    payment in its last month, opened with S's state there; so ``t`` reaches 913, the
    pricing's policy month ``k`` 792, the policy year ``y`` 66, and the attained age ``x``
    110, the furthest ``spec_sec.py`` sizes for.  S's tables serve: the mortality table runs
    from 40 to 110.  Returns the rows.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(**changes, policy_id=f"IA-0070{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        last = {p: s.Projection[p].proj_len() - 1 for p in EXTREMES}
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES))
        sec_rows, companions = build_sec_table(spec, s)
        assert companions == {}
    finally:
        _release_all(s)
        s.close()
    return sec_rows


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest frames, every cell compiled.

    The rows of :func:`_contract_extremes`, the life shape from 45 to the limiting age with
    the shipped guarantee and with one as long as its frame, the inheritance shape, as
    designed and as ordered, and the certain shape for 30 years from 45, and the certain
    shape for 30 years from 80, bought now and 120 months on and in payment in their last
    month, read every cache as far as ``spec_sec.py`` sizes it for: ``t`` to 913, the
    obligation at the end of the month after the 912-month frame, which the roll-forward
    reads there; the pricing's policy month ``k`` to 792, the survival and the discount at
    the end of the frame from inception; the policy year ``y`` to 66; and the attained age
    ``x`` to 110; and every timing and kind.  modelx sweeps every row fully, and the
    compiled model must agree everywhere.  A cache one too small for the contract raises
    ``IndexError`` compiled where modelx reads on, and fails here, though the spec check
    passes it, which holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows = _contract_extremes(tmp_path / "rows")
    frames = pd.Series({label: _cover(row) - int(row["duration_mth"])
                        for label, row in rows.set_index("point_id").iterrows()})
    assert frames.max() == 912, frames
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {"t": set(), "k": set(), "y": set(), "x": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _immediate_c4_also(p)
            for name, cell in (("t", "obligation_if"), ("k", "lives_if_pm"),
                               ("y", "crediting_rate_py"), ("x", "mort_rate_at_age")):
                reach[name] |= {args[0] for args in _cached_args(p.cells[cell])}
            del p
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 913, "k": 792, "y": 66, "x": 110}, {name: max(args)
                                                    for name, args in reach.items()}
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_immediate_c4_also)
    assert not found, _mismatch_lines(found)


def _at_zero(table):
    """The crediting table with the floor-only basis's floors at 0, so that it credits 0%
    in every policy year, its declared rate being 0 already."""
    at = table["basis_id"] == "min_guar"
    return table.assign(min_guar_rate=table["min_guar_rate"].where(~at, 0.0))


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_a_basis_of_zero(sec_build,
                                                                           tmp_path):
    """C4 where the crediting rate is 0: the certain annuity's and the retention's rate-0
    branches, ``a(m, 0) = m`` and ``s(m, 0) = m``, which no committed row and no row of the
    splice grid reaches (KRLIB-SEC-PLAN.md §6.10, *Splice months*: they need a 0% floor
    under a 0% declared rate, a crediting table of the case's own).

    On the crediting table whose floor-only basis credits 0% in every year
    (:func:`_at_zero`), S's point 8, the inheritance shape as designed on that basis, its
    as-ordered copy, the certain shape for 30 years on it and the anchor moved onto it, the
    life shape at 0%, each bought now, restated in payment at 60 and at 121 and bought 13
    months on, built by the generator from S on that table.  In modelx every row's
    crediting rate is 0 in every month of its frame, so that each formula takes its
    rate-0 branch, which is asserted first; then modelx sweeps every row, and the compiled
    model must agree everywhere.
    """
    build = sec_build(SEC)
    s_table = _s_table()
    changed = {41: (8, {}), 42: (8, {"retention_basis": "as_ordered"}),
               43: (10, {"crediting_basis": "min_guar", "lapse_rate": 0.02}),
               44: (1, {"crediting_basis": "min_guar"})}
    rows = []
    for point_id, (base, changes) in changed.items():
        row = s_table.loc[[base]].assign(**changes, policy_id=f"IA-0080{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    edits = {CREDIT: _at_zero}
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=pd.concat(rows), edits=edits),
                      name=_name("zero_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=tuple((p, d) for p in changed
                                                       for d in (60, 121)),
                                   future=tuple((p, 13) for p in changed))
        table, _ = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    folder = compiled_case(build, tmp_path / "zero", model_points=table, edits=edits)
    model = mx.read_model(folder, name=_name("zero"))
    try:
        for key in point_keys(model):
            p = projection(model, key)
            assert all(p.crediting_rate_mth(t) == 0.0
                       for t in range(p.t_entry(), p.proj_len())), key
            del p
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_immediate_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_counting_no_contract(sec_build,
                                                                             tmp_path):
    """C4 on points counting no contract: compiled, a count of 0 projects as modelx's does.

    The committed table with ``policy_count`` 0 on a point of each kind, the anchor bought
    at the valuation date, in payment at 14 and in its guarantee's last month, the
    inheritance shape in payment at 13 and the certain shape bought 13 months on: each
    projects zeros of every counted cell and its probabilities per contract unchanged, and
    each check's tolerance, ``max(policy_count(), 1)``, at one contract.  modelx sweeps
    every point fully, and the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    committed = _committed()
    none = [_label(committed, *row) for row in (("twin", 1, 0), ("derived", 1, 14),
                                                ("derived", 1, 119), ("derived", 6, 13),
                                                ("future", 9, -13))]
    table = _set("policy_count", none, 0.0)(committed)
    folder = compiled_case(build, tmp_path / "none", model_points=table)
    found = compiled_mismatches(build, folder, also=_immediate_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the age, the term and the count.  And the assumption tables' keys:
# the mortality table's ages and the crediting table's bands; the charge table is keyed by
# text.
FLOAT_COLUMNS = ("duration_mth", "age_at_entry", "annuity_term", "policy_count")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              CREDIT: lambda t: t.assign(dur_from=t["dur_from"].astype(float),
                                         dur_to=t["dur_to"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``29.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), and the assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every count of the same type, so that a key read as
    a float fails here, naming its cell, and not in the compiled sweep.  Then modelx sweeps
    every point, and the compiled model must agree everywhere, every ``Data`` array
    included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    folder = compiled_case(build, tmp_path / "floats", model_points=floats,
                           edits=FLOAT_KEYS)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    model = mx.read_model(folder, name=_name("floats"))
    try:
        apart = []
        for name, cells in as_written.Data.cells.items():
            if cells.parameters or name in READERS:
                continue
            want, got = cells(), model.Data.cells[name]()
            if isinstance(want, np.ndarray):
                if not (isinstance(got, np.ndarray) and got.dtype == want.dtype
                        and np.array_equal(got, want, equal_nan=want.dtype.kind == "f")):
                    apart.append(f"{name}: {getattr(got, 'dtype', type(got))}")
            elif type(got) is not type(want) or got != want:
                apart.append(f"{name}: {got!r}, not {want!r}")
        assert not apart, apart
    finally:
        model.close()
        as_written.close()
    found = compiled_mismatches(build, folder, also=_immediate_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_factor(sec_build,
                                                                                tmp_path):
    """C4 where the life factor sums to an infinity: the compiled loop's finite guard.

    The twin of :data:`INFINITE_FACTOR_ROW`, read on the crediting table at
    :data:`INFINITE_FACTOR_RATE` (:func:`_infinite_factor_twin`), where the factor's last
    terms add past the largest float and its carried error is NaN, which the loop leaves
    out: modelx sweeps the row fully, and the compiled model must agree everywhere, the
    factor's infinity, the strike's 0.0 and every flow after them, identically on x86-64.
    """
    build = sec_build(SEC)
    s, sec, twins = _infinite_factor_twin(tmp_path / "rows")
    for model in (sec, s):
        _release_all(model)
        model.close()
    folder = compiled_case(build, tmp_path / "infinite", model_points=twins,
                           edits={CREDIT: _rates_at(INFINITE_FACTOR_RATE)})
    found = compiled_mismatches(build, folder, also=_immediate_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_present_value(
        sec_build, tmp_path):
    """C4 where the inception identity's present value sums to an infinity: the compiled
    loop's finite guard.

    The twin of :data:`STEPPING_ROW`, read on the stepping basis :func:`_stepping` writes,
    where the identity's terms pass the largest float from policy month 748 and its
    carried error is NaN, which the loop leaves out, the life factor finite: modelx
    sweeps the row fully, and the compiled model must agree everywhere, the identity's
    infinity and its check's False among them, identically on x86-64.
    """
    build = sec_build(SEC)
    s, sec, twins = _twin_of(tmp_path / "rows", STEPPING_ROW, {CREDIT: _stepping},
                             "stepping_compiled")
    for model in (sec, s):
        _release_all(model)
        model.close()
    folder = compiled_case(build, tmp_path / "stepping", model_points=twins,
                           edits={CREDIT: _stepping})
    found = compiled_mismatches(build, folder, also=_immediate_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_that_move_every_vector(
        sec_build, tmp_path):
    """C4 on the charge and crediting tables whose shapes and bases differ in every value
    and whose crediting lines are out of every order (:data:`CHARGES_APART`,
    :data:`BANDS_APART`): the twins of S's points, of the variants and of
    :data:`APART_VARIANTS`, every shape on every basis among them.  modelx sweeps every row
    fully, and the compiled model must agree everywhere, every ``Data`` vector included, in
    dtype and values, so that a compiled vector filled in another shape's or basis's order,
    or read from another of a basis's lines, fails here, as the modelx test holds modelx's
    to the files and to S.
    """
    build = sec_build(SEC)
    edits = {CHARGE: _charges_apart, CREDIT: _bands_apart}
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_apart_s_table(), edits=edits),
                      name=_name("apart_compiled_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=())
        twins, companions = build_sec_table(spec, s)
        assert companions == {}
    finally:
        _release_all(s)
        s.close()
    folder = compiled_case(build, tmp_path / "apart", model_points=twins, edits=edits)
    found = compiled_mismatches(build, folder, also=_immediate_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_table_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, and ``Data.mort_age_first()`` the
    shipped first age moved, where an array padded from age 0 raised ``MemoryError``
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`): read in a child,
    each space's class from an extension module.  Modelx's are read from the shipped model
    read afresh, no point swept, and closed: ``sec_model`` would sweep the committed model
    for them and hold it to the module's end.  And the first point's ``proj_len`` and
    ``result_cf`` on the moved table, asked in the same child, are modelx's, modelx's read
    from the moved table afresh and closed: ``proj_len`` the same frame, and ``result_cf``
    the mortality reader's refusal, in modelx's words.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "moved", edits={MORT: _moved_mortality})
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {}, "calls": {0: [("proj_len", ()), ("result_cf", ())]},
                        "data": ["mort_age_first", "mort_table_array"]})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    model = mx.read_model(model_path(SEC), name=_name("shipped_mortality"))
    try:
        shipped = model.Data
        assert got["data"]["mort_age_first"] == ("ok",
                                                 shipped.mort_age_first() + MOVED_AGES)
        kind, array = got["data"]["mort_table_array"]
        assert kind == "ok", array
        np.testing.assert_array_equal(array, shipped.mort_table_array())
    finally:
        model.close()
    moved = mx.read_model(folder, name=_name("moved_mortality"))
    try:
        p = projection(moved, point_keys(moved)[0])
        want = [_did(p.proj_len), _did(p.result_cf)]
        del p
    finally:
        _release_all(moved)
        moved.close()
    assert want[1][0] == "raised", want
    assert want[1][1].startswith("ValueError: point_id "), want
    assert got["values"][0] == want, got["values"]


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the four files by absolute path.  A refusal names a file by its Reference, so the
# child's names the path, and the test writes each path as the file's name (_named), as
# modelx, reading the files by name, writes it.
REFUSALS_CHILD = '''\
import pickle, sys
case_root, package, job_path, result_path = sys.argv[1:5]
sys.path.insert(0, case_root)
import importlib
module = importlib.import_module(package + "._mx_model")
with open(job_path, "rb") as f:
    cases = pickle.load(f)


def did(call):
    try:
        value = call()
    except Exception as err:
        return ("raised", f"{type(err).__name__}: {err}")
    return ("ok", value)


results = []
for files, refs, calls, data in cases:
    model = getattr(module, "_c_" + module.mx_model._name)()
    for ref, path in files.items():
        setattr(model.Data, ref, path)
    for ref, value in refs.items():
        if ref.startswith("Data."):
            setattr(model.Data, ref[len("Data."):], value)
        else:
            setattr(model.Projection, ref, value)
    values = [did(lambda: getattr(model.Projection[idx], cell)(*args))
              for idx, cell, args in calls]
    read = [did(lambda: getattr(model.Data, name)()) for name in data]
    results.append((values, read))
    del model
with open(result_path, "wb") as f:
    pickle.dump(results, f)
'''

# The files a case holds its own copy of, by the Data Reference that names each.
CASE_FILES = {"model_point_file": TABLE, "mort_table_file": MORT,
              "charge_table_file": CHARGE, "crediting_table_file": CREDIT}


def _named(outcome, files):
    """A compiled outcome with each of a case's ``files``, ``{Reference: absolute path}``,
    written as the file's name in its message, as modelx's ``Data`` names it."""
    if outcome[0] != "raised":
        return outcome
    text = outcome[1]
    for path in files.values():
        text = text.replace(path, pathlib.Path(path).name)
    return ("raised", text)


# The int References the compiled model holds as C long longs, and so the values of them
# the refusal test cannot set compiled: a bound is truncated as it is set, 45.5 to 45, and a
# NaN or an infinity cannot be set at all, which raises as it is set.  The Projection
# docstring and model-sec.md say to set each bound whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.
# omega_age, which the frame counts its years with, is a float since the C step, held as
# set, so every case of it is compared.
INT_REFERENCES = (*_BOUNDS, "Data.future_horizon_mth")


def _set_reference(model, ref, value):
    """Set ``ref`` on ``model``'s ``Projection``, or, named ``"Data.<name>"``, on its
    ``Data``, as the compiled refusals' child sets it."""
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)


def _held_compiled(refs):
    """Whether the compiled model holds every Reference of ``refs`` as set: a value of an
    int Reference (:data:`INT_REFERENCES`) that is a whole, finite number."""
    return all(ref not in INT_REFERENCES
               or (isinstance(value, (int, float)) and math.isfinite(value)
                   and value == int(value))
               for ref, value in refs.items())


# What a cell refuses inside the caches spec_sec.py sizes, by its own formula, in both
# engines, as (call, arguments), on the anchor's twin: the timing 2, inside the width the
# kinds' 3 gives every cache of t and a code, which pols_if_at refuses, ValueError("invalid
# timing"), in the frame's first month and in the cache's last.  Every kind inside its
# cache is a code claims takes.  The cache's last row, 913, lies one past the largest t
# any formula or C4 passes the two 2-D caches, proj_len(), 912 at most: spec_sec.py gives
# them t's outer size, one row past their own largest argument (M16's review, finding 5),
# and this case alone reads that row.
CODES_IN_CACHE = [("pols_if_at", (0, 2)), ("pols_if_at", (913, 2))]

# Projection's idx past the extract's last row, 29, and -1, beside the last row, 28, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(29, "point_id", ()), (29, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (28, "point_id", ()),
             (28, "proj_len", ()), (28, "net_cf", (0,))]

# The anchor's twin, the extract's first row, as the refusals of COMPILED_ONLY name it.
_ANCHOR = EXTRACT_LABELS[0]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, on the anchor's twin, as (call, arguments, what modelx does): a month either side
# of the t cache; a timing and a kind past their codes; a policy month past the k cache in
# each of the pricing's recursions; a policy year past the y cache in each of the
# crediting's three cells; and an attained age past the x cache.  modelx answers a month
# outside the frame with zero, refuses a code it does not take, and computes the pricing's
# discount and the crediting of any policy year, its last band holding to the end; the
# survival from inception, past the frame from inception, reads the mortality table past
# its last age, and modelx refuses it by name, at the first age past the table its
# recursion reaches, 111 on the anchor, as it refuses an attained age the table lacks.
# And the cells inside their caches that read past another cell's (JPLIB-SEC-PLAN.md
# §4, *Decided at the review of M18*): the pricing weight of the frame's last policy month
# from inception, whose survival at the end of the month lies past the k cache; the monthly
# mortality of that month, whose attained age lies past the x cache; and the roll-forward
# residual of the t cache's last month, whose obligation at the end of the month lies past
# it.  None is a number modelx computes but those it returns.
COMPILED_ONLY = [
    ("net_cf", (914,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (0, 3), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 3), ("raised", "ValueError: unknown claim kind: 3")),
    ("lives_if_pm", (793,), ("raised", f"ValueError: point_id {_ANCHOR}: mort_table.csv "
                                       f"has no rate at attained age 111")),
    ("lives_if_pm", (792,), ("raised", f"ValueError: point_id {_ANCHOR}: mort_table.csv "
                                       f"has no rate at attained age 111")),
    ("disc_factor", (793,), None),
    ("mort_rate_mth_pm", (793,), ("raised", f"ValueError: point_id {_ANCHOR}: "
                                            f"mort_table.csv has no rate at attained age "
                                            f"126")),
    ("min_guar_rate_py", (67,), None), ("crediting_rate_py", (67,), None),
    ("crediting_rate_mth_py", (67,), None),
    ("mort_rate_at_age", (111,), ("raised", f"ValueError: point_id {_ANCHOR}: "
                                            f"mort_table.csv has no rate at attained age "
                                            f"111")),
    ("pricing_factor", (792,), ("raised", f"ValueError: point_id {_ANCHOR}: mort_table.csv "
                                          f"has no rate at attained age 111")),
    ("mort_rate_mth_pm", (792,), ("raised", f"ValueError: point_id {_ANCHOR}: "
                                            f"mort_table.csv has no rate at attained age "
                                            f"126")),
    ("check_pols_roll_fwd_resid", (913,), ("ok", 0.0)),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits, the References, [(position, cell, arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another; a case that edits the
    committed table edits it first, by its own labels, and is then relabelled.  A position,
    not a label, since a table ``Data`` refuses has no keys to give: each is the row's
    place in the table written, ``Projection``'s ``idx``, which the test indexes
    ``Projection`` by in modelx too.  A case that sets an int Reference to a value the
    compiled model cannot hold as set is left out (:func:`_held_compiled`), and held by
    itself instead (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def at(point):
        return list(committed.index).index(point)

    paying = _label(committed, "derived", 1, 14)
    inherit = _label(committed, "derived", 6, 13)
    future = _label(committed, "future", 9, -13)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (1, 9, paying, inherit, future)]
            if ref.endswith("_tol"):
                calls += [(at(paying), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), None, {ref: value}, calls, ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(at(point), "result_cf", ())],
                      (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        cases.append((case, extract(edit), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    moved = _label(committed, "derived", 1, 611)
    cases.append(("past its frame", extract(_set("duration_mth", [moved], 612)), None, {},
                  [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    cut = {MORT: _dropped(lambda t: (t["age"] > 109) | (t["age"] < 46))}
    cases.append(("an age outside the mortality table", extract(), cut, {},
                  [(at(4), "result_cf", ()), (at(1), "result_cf", ()),
                   (at(4), "mort_rate_at_age", (45,)), (at(1), "mort_rate_at_age", (110,))],
                  ()))
    cases.append(("a basis the crediting table lacks",
                  extract(_set("crediting_basis", [1], "decl_2030")), None, {},
                  [(at(1), "result_cf", ()), (at(1), "decl_rate", ()),
                   (at(1), "min_guar_rate_py", (1,))], ()))
    ended = {CREDIT: _written("dur_to", 20, _band("decl_2017", 10))}
    cases.append(("a policy year past a basis's bands", extract(), ended, {},
                  [(at(10), "result_cf", ()), (at(10), "min_guar_rate_py", (21,)),
                   (at(1), "min_guar_rate_py", (0,))], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a code no cell takes, inside the caches", extract(), None, {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, rate, s_point, cell, args, report in OVERFLOWS:
        calls = [(at(s_point), cell, args)]
        if report == "result_cf":
            calls.append((at(s_point), report, ()))
        cases.append((case, extract(), {CREDIT: _rates_at(rate)}, {}, calls, ()))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(at(_label(committed, "future", 4, -120)), "result_cf", ())],
                          ("model_point_table",)))
    return cases


# A point a refusal names, as each message writes it: a projection names the row it
# projects, ``point_id 108: ...``, and Data the rows at fault, ``point_id [108, 110]``.
NAMED = re.compile(r"point_id (\[[-\d, ]*\]|-?\d+)")


def test_every_refusal_naming_a_point_names_its_label_on_an_extract(tmp_path):
    """Every refusal of a projection naming its point names its label, in modelx, on an
    extract whose labels are no row's position plus one (JPLIB-SEC-PLAN.md §4, *Decided at
    the reviews of M10, M4 and Term's pool*).

    The compiled refusal test runs :func:`_refusal_cases` on such an extract, but holds the
    compiled model to modelx alone, both running this source, and the tests of each
    refusal of the frame and the readers read the committed table, whose labels are its
    positions plus one.  So a refusal that named its point by ``idx + 1``, the position
    ``Projection`` is keyed by, and not by :func:`point_id`, would pass both.  Here modelx
    runs every case of :func:`_refusal_cases` whose table is the extract,
    :data:`EXTRACT_LABELS`, and that reads no ``Data`` cell, cases that differ in their
    References alone on one model read for them; :data:`NOT_HELD`'s, whose labels are the
    vectors' bounds, are another test's, and ``Data``'s refusals are held to their labels
    by T5's tables, relabelled as the extract is (:func:`malformed`).  Every refusal of a
    call that names the point it projects, ``point_id 108: ...``, from :func:`proj_len`
    and the readers of the mortality and crediting tables, names that row's label, the
    References held alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    groups = {}
    for case, table, edits, refs, calls, cells in _refusal_cases():
        if set(table.index) <= set(EXTRACT_LABELS) and not cells:
            key = (table.to_csv(), repr(edits))
            groups.setdefault(key, (table, edits, []))[2].append((case, refs, calls))
    named = []
    for i, (table, edits, members) in enumerate(groups.values()):
        model = mx.read_model(_sec_inputs(tmp_path / f"case{i:03d}", table, edits),
                              name=_name("named"))
        try:
            for case, refs, calls in members:
                kept = {ref: getattr(model.Projection, ref) for ref in refs}
                for ref, value in refs.items():
                    setattr(model.Projection, ref, value)
                for idx, cell, args in calls:
                    did, text = _did(lambda: model.Projection[idx].cells[cell](*args))
                    if did == "raised" and NAMED.search(text):
                        named.append((case, idx, list(table.index), text))
                for ref, value in kept.items():
                    setattr(model.Projection, ref, value)
        finally:
            _release_all(model)
            model.close()
    by_row = 0
    for case, idx, labels, text in named:
        ids = {int(n) for found in NAMED.findall(text) for n in re.findall(r"-?\d+", found)}
        assert not ids & positions, (case, idx, text)
        head = re.match(r"\w+: point_id (-?\d+): ", text)
        if head:
            by_row += 1
            assert int(head.group(1)) == labels[idx], (case, idx, text)
    assert named and by_row == len(named), (len(named), by_row)


# The int References set as the compiled model cannot hold them, as (Reference, value,
# what the compiled model does as it is set): each bound of NONFINITE_DOMAINS and Data's
# horizon at NaN and at either infinity, from HORIZONS, which modelx refuses by name on
# every point and a C long long cannot hold, so that each raises as it is set, before
# anything computes; and each bound at a value that is not whole, and the horizon at 119.5
# and -0.5, which modelx refuses by name and the compiled model truncates toward 0 as it is
# set, 119.5 to 119 and -0.5 to 0.  The refusal test holds it to every value of an int
# Reference its cases leave out, and to no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half))) for ref, half in zip(_BOUNDS, (45.5, 79.5, 109.5))],
    ("Data.future_horizon_mth", 119.5, ("ok", 119)),
    ("Data.future_horizon_mth", -0.5, ("ok", 0)),
]

UNHELD_CHILD = '''\
import pickle, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
results = []
for ref, value in pickle.loads(bytes.fromhex(sys.argv[3])):
    space, name = ((model.Data, ref[len("Data."):]) if ref.startswith("Data.")
                   else (model.Projection, ref))
    try:
        setattr(space, name, value)
        results.append(("ok", getattr(space, name)))
    except Exception as err:
        results.append(("raised", f"{type(err).__name__}: {err}"))
print(pickle.dumps(results).hex())
'''


@pytest.mark.cython
def test_the_compiled_model_refuses_what_modelx_refuses(sec_build, tmp_path):
    """Compiled, the model refuses what modelx refuses, with modelx's error and message.

    A ``ValueError`` raised in a cell typed ``long long`` or ``double`` propagates out of
    the compiled model as out of modelx.  So, each on its own inputs and References
    (:func:`_refusal_cases`), on an extract labelled otherwise than by position: every case
    of :data:`MALFORMED`, refused by a projection and by the ``Data`` reader that checks the
    table; every value of :data:`NONFINITE_DOMAINS` but the bounds' that the compiled model
    cannot hold, by the reports of a life twin, a certain twin, points in payment on the
    life and inheritance shapes and the point bought later, and under a tolerance by each
    check of the point in payment, the limiting age, a float since the C step, among them,
    the bounds not finite or not whole held by :data:`UNHELD` instead; every case of
    :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks the table, so
    that a compiled ``Data`` cell refuses each value its modelx cell refuses; every case of
    :data:`NOT_ISSUED`, by ``result_cf`` and ``proj_len``, each bound written as a float or
    an int among them; a point past its frame; an age outside the mortality table, either
    side, by a report and by its reader, ``mort_rate_at_age``, which below the table would
    otherwise read the array held from its first age at a negative index; a basis the
    crediting table lacks and a policy year past a basis's bands, either side, by a report
    and by the readers, ``decl_rate`` and ``min_guar_rate_py``; a label the vectors cannot
    hold, by ``Data.point_id`` (:data:`NOT_HELD`); the timing of :data:`CODES_IN_CACHE`,
    inside the caches, which ``pols_if_at`` refuses by its own formula; and ``Data``'s
    ``future_horizon_mth`` below the future point, at 0 and below 0 (:data:`HORIZONS`), by
    a projection and by the ``Data`` cell that reads it, a ``Data`` Reference set as a
    ``Projection`` one is.

    And each power of :data:`OVERFLOWS` past the largest float: compiled, each cell calls
    Python's own power where C's gives an infinity, so that it raises the platform's
    ``OverflowError`` as modelx does, where it would carry an infinity on.  No input the
    frame accepts brings a divisor of this model to 0, so there is no zero divisor to hold.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, a policy month
    past the ``k`` cache, a policy year past the ``y`` cache and an attained age past the
    ``x`` cache, each raising ``IndexError`` compiled, beside what modelx does, and the
    cells inside their caches that read past another's.  And ``Projection``'s ``idx`` at
    the table's edges (:data:`IDX_EDGES`): one past the last row raises ``IndexError`` in
    both engines, compared by its type, the words being each engine's own, and ``-1`` is
    the last row in both, its every outcome the last row's and modelx's, which a build
    without bounds checks, or without Python's negative indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the four files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract = _extract()
    assert len(extract) == 29
    cases.append(("compiled only", extract, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, edits, refs, calls, data) in enumerate(cases):
        folder = temp_inputs(root / f"case{i:03d}", model_path(SEC), model_points=table,
                             model_point_file=TABLE, edits=dict(edits or {}))
        model = mx.read_model(folder, name=_name("refused"))
        try:
            for ref, value in refs.items():
                _set_reference(model, ref, value)
            want = [_did(lambda: model.Projection[idx].cells[cell](*args))
                    for idx, cell, args in calls]
            want_data = [_did(model.Data.cells[name]) for name in data]
        finally:
            _release_all(model)
            model.close()
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        jobs.append((files, refs, calls, data))
        wants.append((want, want_data))
    job, result = tmp_path / "cases.pickle", tmp_path / "results.pickle"
    job.write_bytes(pickle.dumps(jobs))
    child = tmp_path / "refusals_child.py"
    child.write_text(REFUSALS_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(root / "base"),
                           build.package.name, str(job), str(result)],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=1800,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stderr[-4000:]
    got = pickle.loads(result.read_bytes())
    found, refused, edges = [], 0, {}
    only = iter(COMPILED_ONLY)
    for (case, *_, calls, data), (files, *_), (want, want_data), (have, have_data) in zip(
            cases, jobs, wants, got, strict=True):
        have = [_named(did, files) for did in have]
        have_data = [_named(did, files) for did in have_data]
        for (idx, cell, args), modelx_did, compiled_did in zip(calls, want, have,
                                                              strict=True):
            where = f"{case}: idx {idx}: {cell}{args}"
            if case == IDX_CASE:
                edges[idx, cell, args] = (modelx_did, compiled_did)
                if idx == 29:
                    for engine, did in (("modelx", modelx_did), ("compiled", compiled_did)):
                        if (did[0], str(did[1]).split(":")[0]) != ("raised", "IndexError"):
                            found.append(f"{where}: {engine} {did}, not IndexError")
                elif compiled_did != modelx_did:
                    found.append(f"{where}: compiled {compiled_did}, modelx {modelx_did}")
                continue
            if case == "compiled only":
                _, _, does = next(only)
                if does is not None and modelx_did != does:
                    found.append(f"{where}: modelx {modelx_did}, not {does}")
                if does is None and (modelx_did[0] != "ok" or type(modelx_did[1]) is not
                                     float):
                    found.append(f"{where}: modelx {modelx_did}, not a number")
                if (compiled_did[0], str(compiled_did[1]).split(":")[0]) != (
                        "raised", "IndexError"):
                    found.append(f"{where}: compiled {compiled_did}, not IndexError")
                continue
            if modelx_did[0] != "raised":
                found.append(f"{where}: modelx returned, where a refusal was meant")
            elif compiled_did != modelx_did:
                found.append(f"{where}: compiled {compiled_did}, modelx {modelx_did}")
            refused += 1
        for name, modelx_did, compiled_did in zip(data, want_data, have_data, strict=True):
            if modelx_did[0] != "raised":
                found.append(f"{case}: Data.{name}: modelx returned, where a refusal was "
                             f"meant")
            elif compiled_did != modelx_did:
                found.append(f"{case}: Data.{name}: compiled {compiled_did}, modelx "
                             f"{modelx_did}")
            refused += 1
    for (idx, cell, args), outcomes in edges.items():
        if idx == -1 and outcomes != edges[28, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[28, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    unheld = {(ref, repr(value))
              for refs in (*({ref: value} for _, ref, value, _ in NONFINITE_DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *({"Data.future_horizon_mth": horizon}
                             for horizon, kind in HORIZONS if kind is not None))
              for ref, value in refs.items() if not _held_compiled({ref: value})}
    assert unheld == {(ref, repr(value)) for ref, value, _ in UNHELD}, unheld
    done = subprocess.run([sys.executable, "-P", "-c", UNHELD_CHILD, str(root / "base"),
                           build.package.name,
                           pickle.dumps([(ref, value) for ref, value, _ in UNHELD]).hex()],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=300,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stderr[-4000:]
    held = pickle.loads(bytes.fromhex(done.stdout.split()[-1]))
    assert held == [does for *_, does in UNHELD], held


# The cold calls the stack test makes compiled, in a thread whose stack is reserved at each
# of these sizes in KiB, and then on the main thread.  1 MiB is the size asserted; the
# others bracket what the calls need, and the test reports the smallest that ran.
STACK_KIB = (64, 96, 128, 160, 192, 256, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300

# The chain heads the stack test calls cold, as (cell, the argument it is called at): the
# projection's, each in the last month of the frame, net_cf over the payment weight and
# the annuity, the survival, the persistency and the fund (CHAIN_HEADS); the fund at the
# frame's closing time, and the check that reads it there, check_av_terminal, the deepest
# cold call the export measures (sample_sec.py); the pricing at inception's, each at the
# end of the frame from inception, the survival and the discount, each one cell a policy
# month from inception, which the life annuity's factor and the inception identity read in
# ascending months and a call cold runs whole; and the dispute's shortfall, which reads the
# discount at the end of the 보험기간 cold on the inheritance shape as ordered
# (KRLIB-SEC-PLAN.md §6.10, *Record -- M15*, *Carried*).
STACK_HEADS = (*((cell, "last") for cell in CHAIN_HEADS), ("av_pp", "closing"),
               ("check_av_terminal", "all"), ("lives_if_pm", "end"), ("disc_factor", "end"),
               ("retention_shortfall_pp", None))


def _every_shape_rows():
    """Each shape at its longest frame, and each chain head on a row of its own.

    The rows of :func:`_longest_rows`, the life shape from 45 to the limiting age and the
    inheritance and certain shapes for 30 years from 45, each bought now and 120 months
    on, and the inheritance shape as ordered beside them, its dispute's shortfall reading
    the discount cold, each copied once for each head of :data:`STACK_HEADS` it reads
    under a label of its own, so that each head runs cold on an ItemSpace of its own: the
    pricing's on the life shape and the shortfall on the as-ordered row.  Returns
    ``(rows, heads)``, each head ``(label, cell, its arguments' kind, the row's proj_len(),
    its t_entry())``.
    """
    rows, frames = _longest_rows()
    inherit = next(label for label, months, entry in frames
                   if rows.loc[label, "shape"] == "inheritance" and entry == 0)
    as_ordered = int(_committed().index.max()) + 100
    ordered = _set("retention_basis", [inherit], "as_ordered")(rows.loc[[inherit]])
    ordered.index = pd.Index([as_ordered], name="point_id")
    rows = pd.concat([rows, ordered])
    frames = (*frames, (as_ordered, 12 * LONGEST_TERM, 0))
    copies, heads, top = [], [], as_ordered
    for label, months, entry in frames:
        shape = rows.loc[label, "shape"]
        for cell, kind in STACK_HEADS:
            if kind == "end" and shape != "life":
                continue
            if kind is None and label != as_ordered:
                continue
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, kind, months, entry))
    return pd.concat(copies), heads


def _head_args(proj, kind):
    """The argument a stack head is called at on ``proj``: the frame's last month, its
    closing time, the policy month the frame from inception ends at, or none."""
    if kind == "last":
        return (proj.proj_len() - 1,)
    if kind == "closing":
        return (proj.proj_len(),)
    if kind == "end":
        return (proj.end_mth(),)
    return ()


@pytest.mark.cython
def test_the_longest_frame_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_shape_rows`: each shape at its longest frame, the life
    shape from 45 to the limiting age, 792 months, and the inheritance and certain shapes
    for 30 years from 45, each bought now and 120 months on, and the inheritance shape as
    ordered.  Each chain head of :data:`STACK_HEADS`, cold, on a row of its own, runs its
    chain one cell a month back to its base, 791 months on the life shape, as many cells
    deep and at most :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): the survival's,
    ``net_cf``'s over it, the persistency's and the fund's, in the frame's last month; the
    fund at the frame's closing time, and ``check_av_terminal()``, which reads it there,
    the deepest cold call of the export (``sample_sec.py``); the pricing's survival and
    discount at the end of the frame from inception, 792 policy months; and the dispute's
    shortfall, the discount over the 30-year term.  Compiled each
    runs on the C stack, which the interpreter's recursion limit does not count.  1 MiB is
    the stack MSVC gives an executable's main thread unless the executable asks for more: a
    host that embeds Python, where python.exe itself asks for 2,000,000 bytes.  A thread
    whose stack is reserved at 1 MiB stands in for it on every platform
    (``kr_sec_support.run_compiled``), and in one each call runs cold and returns modelx's
    number, identically on x86-64 (``kr_sec_support.exact_here``) and to 1e-12 elsewhere.
    A stack too small kills the child, and the test fails naming the stack.  The thread's
    stack is read back too, from Windows or from glibc, and must be at most 1 MiB and a
    page: a stand-in larger than asked for would stand for nothing.  And the calls run
    again on the child's main thread, which is what ``run_sec.py --cython`` runs on.

    The calls run first at each size of :data:`STACK_KIB`, before anything is asserted,
    and every size's outcome goes into a warning, which the job's summary shows, and into
    the failure, if there is one: the smallest size that ran bounds the stack the chains
    need on the compiler at hand.  A size below the need kills its child on a stack
    overflow, by design.  Each bracketing child is waited for :data:`BRACKET_TIMEOUT`
    seconds and the two asserted runs :data:`ASSERTED_TIMEOUT`, so that an overflow that
    hangs, rather than ends its child, costs minutes, not the job's hour, and a bracketing
    size that timed out is recorded as such.
    """
    build = sec_build(SEC)
    rows, heads = _every_shape_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows)
    model = mx.read_model(folder, name=_name("longest"))
    try:
        calls, want = {}, {}
        for label, cell, kind, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = _head_args(proj, kind)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, _ in STACK_HEADS}
    job = {"refs": {}, "calls": calls}

    def child(timeout, **where):
        try:
            return run_compiled(folder.parent, build.package.name, job, timeout=timeout,
                                **where)
        except subprocess.TimeoutExpired:
            return {"exit": f"none, timed out after {timeout} s", "stderr": ""}

    runs = {f"a {kib} KiB thread": child(ASSERTED_TIMEOUT if kib == 1024
                                         else BRACKET_TIMEOUT, stack_kib=kib)
            for kib in STACK_KIB}
    runs["the main thread"] = child(ASSERTED_TIMEOUT, main_thread=True)
    ran = [kib for kib in STACK_KIB if runs[f"a {kib} KiB thread"]["exit"] == 0]
    late = [kib for kib in STACK_KIB
            if str(runs[f"a {kib} KiB thread"]["exit"]).startswith("none")]
    record = (f"the compiled cold chains at the longest frame ran on a thread of "
              f"{ran or 'no size'} KiB and not of "
              f"{[kib for kib in STACK_KIB if kib not in ran]} KiB"
              f"{f', timed out at {late} KiB' if late else ''}; on the main thread "
              f"{'they ran' if runs['the main thread']['exit'] == 0 else 'they failed'}")
    warnings.warn(record, UserWarning)
    for where in ("a 1024 KiB thread", "the main thread"):
        got = runs[where]
        assert got["exit"] == 0, (
            f"the compiled model's deepest cold calls failed on {where}, exit code "
            f"{got['exit']} ({record}):\n{got['stderr']}")
        assert all(got["compiled"].values()), got["compiled"]
        for key, value in want.items():
            assert got["values"][key][0][0] == "ok", (where, got["values"][key])
            have = got["values"][key][0][1]
            assert _as_modelx(have, value), (where, have, value)
        reserved = got["stack"]["reserved"]
        if where == "a 1024 KiB thread" and reserved is not None:
            assert reserved <= (1 << 20) + 4096, (
                f"the thread has {reserved} bytes of stack, not 1 MiB")


# A compiled model's Reference set after it has computed, in a child of its own: what the
# base Projection, an ItemSpace made before the change and one made after give for
# proj_len(), the life frame from inception to the limiting age, before omega_age is set to
# 100 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[1]
values = [p.proj_len(), early.proj_len()]
p.omega_age = 100.0
values += [p.proj_len(), early.proj_len(), p[2].proj_len()]
print(json.dumps(values))
"""


@pytest.mark.cython
def test_a_compiled_model_clears_no_cache_when_a_reference_is_set(sec_build, tmp_path):
    """Compiled, a Reference set after a Space has computed leaves its values as they were.

    modelx recomputes what a Reference reaches when it is set.  The compiled model clears
    no cache: the base ``Projection``, and an ItemSpace made before the Reference was set,
    keep the values they computed, and only an ItemSpace made afterwards, which takes the
    References when it is made, computes with the new value.  The Projection docstring
    and ``model-sec.md`` say so, and tell a user to set every Reference on a model just
    imported.  This holds the compiled model to what they say, on ``omega_age``, which
    moves ``proj_len()`` on every life point bought at the valuation date: the base
    ``Projection``, the anchor's twin at ``idx`` 0, the female twin at ``idx`` 1, made
    before, and the 20-year guarantee's twin at ``idx`` 2, made after, so that a
    modelx-cython that began to clear caches would be seen here, and the advice changed
    with it.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "stale")
    child = tmp_path / "stale_child.py"
    child.write_text(STALE_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(folder.parent),
                           build.package.name], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stderr
    base, early, base_after, early_after, late = json.loads(done.stdout.splitlines()[-1])
    model = mx.read_model(folder, name=_name("stale"))
    try:
        p = model.Projection
        before = (p.proj_len(), projection(model, 1).proj_len())
        p.omega_age = 100.0
        fresh = (p.proj_len(), projection(model, 1).proj_len(),
                 projection(model, 2).proj_len())
    finally:
        _release_all(model)
        model.close()
    assert (base, early) == before == (612, 612), (base, early, before)
    assert fresh == (492, 492, 492), fresh
    assert (base_after, early_after) == (base, early), "the compiled model cleared a cache"
    assert late == fresh[2], (late, fresh[2])


@pytest.mark.cython
def test_run_sec_prints_the_compiled_model_as_it_prints_modelx(sec_build, tmp_path):
    """``run_sec.py --cython`` prints, for a point and for the block, what modelx prints.

    Each run in an interpreter of its own, as a user runs it.  With ``--build`` it runs the
    session's build, so nothing is built in the tree, and it checks for itself that the
    package it imported is compiled.  Line for line, the compiled model's output is
    modelx's: point 11's description, the anchor in payment 14 months with its fund and
    strike carried, its first twelve rows and counts; point 18's, the inheritance shape in
    payment, whose line names its retention and its surrender rate; and the block's lines
    for each point, its first twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("11",), ("18",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "11", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
