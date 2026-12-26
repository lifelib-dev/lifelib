"""In-force tests for Medical_KR_SEC: the splice, future business, counts, regeneration.

``Medical_KR_SEC`` is ``Medical_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M9, after Term's M1 and JPLIB-SEC-PLAN.md's Medical), and
represented so that it compiles under modelx-cython (milestone M10, the C step, after
Term's M2), which left the numbers as the E step made them.  It runs on two clocks:
``t`` counts months from the valuation date, the same month for every model point, and
``duration_mth(t)`` counts the months the policy has been in force, ``duration_mth_init() +
t``.  A model point may be a policy already in force at the valuation date, in any month of
any policy year, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  All of this contract's memory is in its premium, every limit
resetting at the anniversary, so a policy in force opens with ten columns of state beside
its count, the renewal ledger of the policy year in force entering the valuation month,
each measured at the valuation instant: its two 기준보험료 (base premiums), its five 요율
상대도 (experience relativity) band shares, its 무사고 (no-claim) share, and, where read,
the office premium of a year under way and the rated 비급여 (non-covered) claim of a year
that closed at the valuation date.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Medical_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every
golden of ``test_indemnity_medical_kr.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's, in
  ``result_pols`` and in the renewal ledger, ``result_prem``.  The months straddle the
  product's events (KRLIB-SEC-PLAN.md §6.4, *Splice months*): the first policy year, each
  renewal and the months either side of it, the first 무사고 year, the relativity's
  commencement, the discount cap's first binding, the 재가입 (re-entry) and the
  utilisation band's step, mid-year, and the last covered month.  Both cost trends are 0 in
  both models, and ``max_cover_age`` 72, so that a frame ends at the age ceiling; and nine
  variants of S's points, in a copy of S's table, lower the annual limit and the per-visit
  cap, take the cell outside 국민건강보험 to 1,000 and 2,000 times the frequencies, put the
  anchor on 중지 (suspension), take the relativity without the 무사고 할인 and the reverse,
  and drive the public truncation deep.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, none reads beyond ``t +
  1``, and no year-keyed cell reads a policy year after its frame, nor one before the first
  it prices, ``entry_year()``, but the ledger's own, which on an anniversary read the year
  just ended; on the committed points no recursion runs backward over the frame; the
  policy clock is a closed form; each chain, called cold, runs one cell a month, or the
  premium's one a year, back to ``t_entry()``, at the contract's longest cover; and no
  cell a chain recurses through builds text.
* T4, the count algebra: the count rolls forward through new business, deaths, lapses,
  suspensions, renewal declines and maturities, ``result_pols`` is S's report with the new
  business beside it, multiplying ``policy_count`` by 2.5 multiplies every flow and every
  counted cell by 2.5 and moves no per-policy value, and the roll-forward, whose tolerance
  scales with the policies, closes on a million.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, an annual limit or a per-visit cap past the 표준약관's ceiling and an opening state
  the year in force cannot hold among them; each assumption table, malformed or holding a
  value that is not a number in its range, is refused before a value of it is read, naming
  its lines, and a read below the mortality table is refused naming the point; the future
  horizon is a Reference that bounds future business; a point past its cover, one the
  contract does not issue, and a point under a Reference outside its domain are refused by
  the frame, each value just past a bound; each Reference that some point would read as
  another is refused on every point; the edges of the interface and of each bound are
  accepted; and so is every state ``Medical_KR_S`` reaches, on each set of inputs on which
  those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``Medical_KR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the medical cost
  trend on the valuation clock, a row restated in force continuing ``Medical_KR_S`` with its
  trend re-based to the valuation date's year, the corridor's two clips among it (§6.4,
  *Decided* 1); the committed rows continuing their S points in every cell the trend does
  not reach; the renewal ledger read rather than recomputed, and a cost trend, an age
  loading or a discount moved at the valuation date reaching back over no renewal already
  made (UKLIB-SEC-PLAN.md K14); a renewal at the valuation date made at today's References,
  its band mix drawn from the year just closed (D6, precised at uslib's M7); the renewal,
  its decline, the relativity's deferral and the 무사고 lookback on the policy clock; the
  uncapped rates refused past 1, each floor and clamp held to its inputs, each value-first
  ``max`` and each check failing a NaN; the values outside cover; the block; an in-force
  extract; the runner; the docstrings; the shared input tables; and what the default grid
  reaches.
* The C step's representation, in modelx: the claims totals, a code of their own, are S's
  totals to the last bit, a month's and a policy year's; the sums S takes with ``sum``,
  each severity stream's mean, the surcharge pool and the two residuals' sums, are S's bits
  too, written out as ``sum`` compensates from Python 3.12: Python 3.11's ``sum`` adds left
  to right, and there S's sums part from these, so their bits skip, naming 3.11, and the
  rest is held; each total and sum is S's order written out on rows where the reverse
  parts from it, and S's infinity where it passes the largest float; the claim-shape
  table's mean is S's pandas sum, in pandas' order; each decode is S's reading of its
  text, on every value a column can hold; each array holds its table as S reads it on
  tables that move every array; the padded severity arrays hold NaN where no file does,
  and each reader refuses a key below its array, the mortality array held from the table's
  first age; each ``Data`` vector is the int64 or float64 its docstring states, of the
  shape and from the source it states, and each code the value the *Codes* table states;
  each parameterless cell returns a Python number; the spec's sizes and the sample's
  recursion limit are what their comments derive; the runner rebuilds exactly when a
  source is newer; what the vectors cannot hold, or a cell cannot take, is refused; and a
  power past the largest float raises Python's own error.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's extremes, where the limits, the caps and the counters bind, at the
  in-force interface's edges, on the rows of the two clocks, where a sum passes the
  largest float and where a sum's order shows, on tables that move every array and on keys
  written as floats, each with the model's ``also``, every code no swept cell reads, which
  a test holds to the codes each cell takes in modelx, row by row; the mortality array from
  the table's first age; a residual NaN reaching its check; the refusals, message for
  message, each naming its point's label on an extract; the deepest cold call of each
  chain on a 1 MiB stack; a Reference set late; and the runner.
  ``test_compiled_conventions_kr.py`` holds C3, C4 on the committed points, with the same
  ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.  A policy year is the same label on both models, so
the year-keyed cells and ``result_prem`` compare at the same years, from the first the
point's ledger holds.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
at every month, about 350 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases of T4's two tests over the
committed points and of the float keys' test (``GRIDS``), as in Term's module, and the
values of the Reference tests beyond one a Reference: the default run takes four points
among which every counted cell is nonzero and the roll-forward's scaling shows
(``CORE_POINTS``), or two where the test asks only how a table is read (``KEYED_POINTS``),
and the full grid the rest.  They are never dropped: one leg of the CI matrix sets it, and
``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_indemnity_medical_kr_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest`` reads S under its default name, and reading a model under a name in use
renames the open one.  No test writes inside the library tree: every changed input goes
through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added
beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it does, and the string at stage ``"E"``; every comparison with S passes
``kr_sec_support.codes`` and the spec's ``twin_arg_map``, which turns S's
``claims(t, None)`` and ``claims_ann_pp(y, None)``, its totals, into ``ALL``, and a
stream's text into its code's name.

What jplib's Medical module holds that this one does not, and why: the 通算 ledgers of days
and of surgeries used across life, their companion and their limits' refusals, since this
contract carries no benefit ledger, every limit resetting at the anniversary and applied to
the year's expectation (§6.4, *Decided* 3); the cohort's share of the issued cohort in
force, since ``Medical_KR_S`` has no selective lapsation; the caps' tests, since
``Medical_KR_S`` writes no cap, its rates refused past 1 instead; and the compiled form of
the NaN tests that replace a residual's formula, which a build of its own would give, the
compiled model running the same value-first source as modelx, which C4 holds, and the
inputs the frame accepts held compiled.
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
from kr_sec_support import _MEDICAL_CODED, _medical_c4_also

SEC, TWIN = "Medical_KR_SEC", "Medical_KR_S"
TABLE = "model_point_table_sec.csv"
MORT, LAPSE, UTIL = "mort_table.csv", "lapse_table.csv", "utilisation_table.csv"
SEV, SHAPE, OOP = "severity_table.csv", "claim_shape_table.csv", "oop_ceiling_table.csv"
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, male 40, every cover at the full limit (1);
# the same cell female (2); the youngest issue age, 0 (3); the oldest, female 65 (4); the
# 급여 (covered) main contract alone, no rider (5); the rider without the 3대비급여 (the
# three sub-limited classes) (6); the lower limit rung, 10,000,000 won a year and 100,000 a
# visit (7); the top decile of use at the lowest 본인부담상한액 (out-of-pocket ceiling), its
# public truncation binding (8); the relativity and the 무사고 할인 off, on 중지 (9); and
# the cell outside 국민건강보험 (National Health Insurance) at four and a half times the
# cost trend, its rider's re-rate clipped by the corridor at every renewal (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# T2's months (KRLIB-SEC-PLAN.md §6.4, *Splice months*): 1 and 6, the first policy year,
# every contract at 2단계 and the bases the issue split; 11 to 13, the first renewal: its
# decline at t = 0, the renewal at t = 0, its band mix drawn from year 1's rated claim, a
# column, and the mix a column; 23 to 25, the renewal into year 3, the first 무사고 year,
# read at 24 from band 1 of year 2, and 30, that year under way, its 무사고 share a column;
# 35 to 37, the relativity's commencement in year 4, live at t = 0 at 36; 47 to 49, the
# year in which the discount cap first binds on the anchor; 59 to 61, the first 재가입, a
# no-op, and the utilisation band's step at age + 5 on every point; 66, mid-year 6, and 71
# and 72 the renewal into year 7; 84, 95 and 96, 107 and 108, 113 and 118; and 119, a frame
# of one month, the maturity at t = 0.  Then each point's
# own: T - 12 and T - 1, the last year's renewal and the last covered month, which differ
# from 108 and 119 on the oldest point alone, whose frame the splice's max_cover_age ends
# at 84.  A month at or past a point's cover is left out.  T3's: issued one month on, which
# puts the policy anniversaries a month off the valuation years, and twelve, which puts them
# back on; and later, more than a year after the valuation date and at the horizon itself
# (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 6, 11, 12, 13, 23, 24, 25, 30, 35, 36, 37, 47, 48, 49, 59, 60, 61, 66, 71,
               72, 84, 95, 96, 107, 108, 113, 118, 119)
END_MTHS = (12, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((1, 13), (8, 60), (10, 120), (4, 119))

# Nine more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed in its columns alone, to reach what S's own points cannot
# (§6.4, *Splice months*, its variants):
#
# 11, S point 1 with an annual limit of 30,000 won: both aggregates bind, on both units;
# 12, S point 1 with a per-visit cap of 20,000 won: the cap binds on every visit stream;
# 13, S point 10, outside 국민건강보험, at 1,000 times the frequencies: the inpatient
#   top-up, the 100-visit cap, both 50-act counters, the physiotherapy gate, the three
#   sub-limits, and the solved band-1 relativity below 0, which the discount cap absorbs;
# 14, the same at 2,000 times with a 10,000,000 won limit: the aggregates beside the rest;
# 15, S point 1 on 중지 at 3% a year: the suspension with the relativity and the 무사고
#   할인 on;
# 16, S point 1 without the 무사고 할인: the relativity alone;
# 17, S point 1 without the relativity: the 무사고 할인 alone;
# 18, S point 8 at 40 times the frequencies: the public truncation deep, on the top decile;
# 19, S point 3 at 300 times: the truncation deep on the youngest cell.
#
# The plan's variant of the corridor's lower clip, trend_mult -4, is the two-clocks test's:
# the splice runs both trends at 0, where no re-rate clips.  And its female cell issued at
# 65 with the rider is S point 4 itself.  Each variant is (the S point it changes, the
# columns it changes); the policy_id keeps the generated ids apart.
VARIANTS = {
    11: (1, {"policy_id": "KR-MED-9011", "annual_limit": 30000}),
    12: (1, {"policy_id": "KR-MED-9012", "visit_cap": 20000}),
    13: (10, {"policy_id": "KR-MED-9013", "util_mult": 1000.0}),
    14: (10, {"policy_id": "KR-MED-9014", "util_mult": 2000.0, "annual_limit": 10000000}),
    15: (1, {"policy_id": "KR-MED-9015", "suspend_rate": 0.03}),
    16: (1, {"policy_id": "KR-MED-9016", "noclaim_on": 0}),
    17: (1, {"policy_id": "KR-MED-9017", "reld_on": 0}),
    18: (8, {"policy_id": "KR-MED-9018", "util_mult": 40.0}),
    19: (3, {"policy_id": "KR-MED-9019", "util_mult": 300.0}),
}
VARIANT_MTHS = {11: (1, 12, 36, 66, 119),
                12: (1, 12, 47, 66),
                13: (1, 6, 12, 13, 48, 61, 66, 119),
                14: (1, 12, 61, 119),
                15: (1, 12, 36, 66, 119),
                16: (12, 24, 36, 48, 66),
                17: (12, 24, 36, 48, 66),
                18: (1, 12, 30, 60, 119),
                19: (1, 12, 30, 60, 119)}

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# The medical cost trend is the one input Medical reads on the valuation clock (D7; §6.4,
# *Decided* 1): S counts its anniversaries from issue and SEC from the valuation date, so
# at the shipped trends the claims of a point opened at d differ by the trend's level
# between the two, by design, and at 0 both levels are 1.  The clock itself is then
# asserted on its own, at the shipped trend, by re-basing S to the valuation date's year
# (test_the_cost_trend_runs_on_the_valuation_clock).  The re-rate of each renewal, the
# trend clipped to the corridor, is a rate on no clock, and at 0 it is 0 in both.  No input
# table moves with d.  And max_cover_age at 72 ends the oldest point's frame at the age
# ceiling, 84 months from 65, which no shipped point reaches at the shipped 100.  Every
# module of the contract is a model point column, so no switch ships off.  The identity
# does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"med_trend_ge": 0.0, "med_trend_np": 0.0, "max_cover_age": 72.0}

# The References the K14 rows were read from S under (SPEC.derived_refs): a 15% 비급여
# trend, a 3% 급여 trend and a 6% age loading, which no row restated at the shipped
# References holds.
K14_REFS = {"med_trend_np": 0.15, "med_trend_ge": 0.03, "age_load": 0.06}
assert all(refs == K14_REFS for refs in SPEC.derived_refs.values())

# The every-state test's third set of inputs: the K14 rows' References, with a renewal
# decline of 5% and the relativity from policy year 2, on which S's count, bases, band mix,
# rated claim and office premium each reach states that neither the shipped References nor
# the splice's do.
MOVED_REFS = {**K14_REFS, "renewal_decline_rate": 0.05, "reld_start_year": 2.0}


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


def _cover(row, max_cover_age=SPLICED_REFS["max_cover_age"]):
    """The months of cover from issue of an S row: Medical_KR_S's proj_len(), on its
    columns, two five-year cycles or the run to ``max_cover_age``, the splice's 72 unless
    another is given."""
    return 12 * int(min(2.0 * 5.0, max_cover_age - int(row["issue_age"])))


COVER = {p: _cover(row) for p, row in _s_table_with_variants().iterrows()}

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last ones, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *(COVER[p] - e for e in END_MTHS)})
                 if 0 < d < COVER[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 6): "the anchor cell mid-year 1: every contract at 2단계, the issue split",
    ("derived", 1, 11): "the first renewal's decline at t = 0, year 1's premium held",
    ("derived", 1, 12): "the first renewal at t = 0, its mix drawn from year 1's claim",
    ("derived", 1, 24): "the renewal into year 3 at t = 0, the first 무사고 year",
    ("derived", 1, 36): "the relativity live at t = 0, its commencement in year 4",
    ("derived", 1, 49): "the anchor in year 5, the relativity in operation",
    ("derived", 1, 60): "the first 재가입 and the utilisation band's step at t = 0",
    ("derived", 1, 66): "mid-year 6, its office premium and 무사고 share carried",
    ("derived", 1, 119): "the anchor's last month: a one-row frame, the maturity at t = 0",
    ("derived", 4, 83): "the oldest cell's last month, its frame ending at the age ceiling",
    ("derived", 5, 24): "the 급여 main contract alone on an anniversary, its rider base 0",
    ("derived", 6, 48): "the rider without the 3대비급여, on an anniversary",
    ("derived", 7, 71): "the lower limit rung in the month before a renewal",
    ("derived", 8, 30): "the top decile mid-year 3, the public truncation binding",
    ("derived", 9, 13): "중지 with the relativity and the 무사고 할인 off",
    ("derived", 10, 61): "outside 국민건강보험, its 60% retention",
    ("derived", 11, 66): "both aggregates binding",
    ("derived", 12, 47): "the per-visit cap binding",
    ("derived", 13, 61): "the heavy cell: the top-up, every counter, gate and sub-limit",
    ("derived", 15, 36): "중지 with the loop on, the relativity live at t = 0",
    ("derived", 16, 36): "the relativity without the 무사고 할인",
    ("derived", 17, 36): "the 무사고 할인 without the relativity",
    ("derived", 19, 60): "the truncation deep on the youngest cell, at its band step",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (1, 13): "the anchor more than a year on, no renewal decline before issue",
    (4, 1): "the oldest cell, its frame ending at the age ceiling",
    (10, 120): "outside 국민건강보험, issued at the horizon",
    (13, 1): "the heavy cell, every counter and sub-limit",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), as Term's module's do,
# so that the default run stays within KR6's five minutes: the suspension point in its
# second year, its office premium carried; the top-decile cell mid-year 3, the truncation
# binding; the cell outside 국민건강보험 at issue, its corridor clipping; and the anchor
# issued 13 months on; each by what it is, among which every counted cell is nonzero and
# the roll-forward's residual passes its unscaled tolerance at a million policies
# (CORE_POINTS, below the helpers).
CORE_ROWS = (("derived", 9, 13), ("derived", 8, 30), ("twin", 10, 0), ("future", 1, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  result_prem is indexed by policy year, the same label on both
# models, and a point in force reports from the year in force, so it is compared as a frame
# on its own years (_compare).  Both tests compare result_pols column by column too.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "result_prem"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The cells the shipped cost trend moves on a row restated in force, and the result_cf
# columns made of them: on the committed rows, at the shipped trends, the only places an
# in-force row departs from S, by design (D7).  The trend's level, the claims made of it,
# and through them the rated claim, the band mix of every renewal after the year in force,
# the relativity, the office premium and every flow on premium or claims.  The bases,
# re-rated by the trend clipped, a rate on no clock, the 무사고 share, band 1's share
# being the no-claim mass at any level, the counts and the rates are not among them
# (_continues_s).
TREND_CELLS = frozenset({
    "trend_ge", "trend_np", "oop_incurred_ge", "oop_trunc", "claims_ge_in_pp",
    "claims_ge_out_pp", "claims_ge_pp", "claims_np_in_pp", "claims_np_out_pp",
    "claims_np_main_pp", "claims_physio_pp", "claims_inject_pp", "claims_mri_pp",
    "claims_np_three_pp", "claims_np_pp", "claims_ann_pp", "loss_incurred_pp",
    "claims_np_rated_pp", "band_share", "reld_surcharge", "reld_solved", "reld_one",
    "reld_avg", "prem_gross_mth", "premiums", "claims", "expenses", "claim_expenses",
    "commissions", "net_cf", "result_cf"})
TREND_COLUMNS = ("premiums", "claims_ge_in", "claims_ge_out", "claims_np_in",
                 "claims_np_out", "claims_np_three", "expenses", "claim_expenses",
                 "commissions", "net_cf")
TREND_PREM = ("claims_np_rated_pp", "band_2", "band_3", "band_4", "band_5",
              "reld_surcharge", "reld_solved", "reld_one", "reld_avg", "prem_gross_mth")

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals, each held by a comparison at an absolute floor of its own, and every other
# cell at none (_compare, and T4's scaling of the count): one tenth of the tolerance its
# check holds it to, so that a residual parting from S's by less than the check's bool can
# see still fails (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, taken for every
# residual, money or not).  check_pols_roll_fwd holds its residual to roll_fwd_tol, 1e-10,
# times max(policy_count(), 1), so its floor is 1e-11 times that; check_net_cf to
# cash_tol, 1e-6, so 1e-7; check_claim_shape to shape_tol, 1e-9, so 1e-10; and the other
# seven checks to roll_fwd_tol, so 1e-11.  The largest parting the full grid measures,
# every comparison with S this module makes under KRLIB_SEC_FULL=1 and T4's count against
# 2.5 times it on every committed point, is the roll-forward's: 3.5e-18 against S, at
# point 4 restated at 1, and 6.2e-16 at 2.5 times the count, on point 9.  The other nine,
# the four in money among them (the cash flow statement, the annual limits, the indemnity
# and the 본인부담상한제), are S's to the bit wherever compared, each an identity on the
# same values or a sum of value-first max terms, 0 off their bounds.  The tolerances are
# the shipped References' (test_each_residual_floor_sits_inside_its_checks_tolerance).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_net_cf_resid",
                       "check_claim_shape_resid", "check_band_shares_resid",
                       "check_relativity_neutral_resid", "check_renewal_corridor_resid",
                       "check_annual_limits_resid", "check_indemnity_resid",
                       "check_oop_ceiling_resid", "check_expense_split_resid"})
RESIDUAL_TOLERANCES = {"check_pols_roll_fwd_resid": "roll_fwd_tol",
                       "check_net_cf_resid": "cash_tol",
                       "check_claim_shape_resid": "shape_tol",
                       **{name: "roll_fwd_tol" for name in (
                           "check_band_shares_resid", "check_relativity_neutral_resid",
                           "check_renewal_corridor_resid", "check_annual_limits_resid",
                           "check_indemnity_resid", "check_oop_ceiling_resid",
                           "check_expense_split_resid")}}
RESIDUAL_FLOORS = {"roll_fwd_tol": 1e-11, "cash_tol": 1e-7, "shape_tol": 1e-10}
assert set(RESIDUAL_TOLERANCES) == RESIDUALS


def _residual_floor(name, proj):
    """The absolute floor at which residual ``name`` of row ``proj`` is compared: one tenth
    of its check's tolerance at the shipped References (:data:`RESIDUAL_FLOORS`), the
    roll-forward's times ``max(policy_count(), 1)``, as its check scales its tolerance."""
    floor = RESIDUAL_FLOORS[RESIDUAL_TOLERANCES[name]]
    if name == "check_pols_roll_fwd_resid":
        floor *= max(proj.policy_count(), 1.0)
    return floor

# The decrement rates, none of which a count may evaluate before issue (R1, D4).  Each
# guards itself, answering 0 outside cover before any table is read, and the guard test
# holds those values (OUTSIDE_COVER); a count recursion based at t == 0 rather than at
# t_entry() would still evaluate them before issue, and give the right numbers.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth",
                   "suspend_rate_mth", "renewal_decline")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a clock or a flag, and must not move when the count does: the whole renewal
# ledger among them, a premium or a share per policy in force.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_suspend", "pols_renewal_decline", "pols_maturity",
    "premiums", "claims", "expenses", "claim_expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths, lapses, suspensions, renewal declines and maturities in processing order, then
# S's rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "pols_suspend",
               "pols_renewal_decline", "pols_maturity", "mort_rate", "lapse_rate"]
OUTFLOWS = RESULT_POLS[2:7]
RATES = RESULT_POLS[7:]

# S's five timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order.  S's total, claims(t), its kind None, is the code ALL from stage "EC" (M10), which
# _MEDICAL_CODED adds to the kinds.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_SUSPEND", "BEF_RENEWAL", "AFT_DECR")
KINDS = ("GE_IN", "GE_OUT", "NP_IN", "NP_OUT", "NP_THREE")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow and no rate read at an age or a policy year the policy does
# not have.  The type is part of the value.  A count is a float in every branch and a flag a
# bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md F3).
# The guard test also calls pols_if_at at each timing but BEF_NB and BEF_DECR, and claims
# at each kind and at ALL, its total, all 0.0.  The counts BEF_NB and BEF_DECR and pols_if
# are 0 before issue; at t = proj_len() the count is 0.0, every survivor having matured in
# the frame's last month, as Medical_KR_S's pols_if(proj_len()) is (the guard test asserts
# each side).  suspend_rate_mth is a rate of the point, read at no age and no year, and is
# not among them.
OUTSIDE_COVER = {
    "is_active": False, "mort_rate": 0.0, "mort_rate_mth": 0.0, "lapse_rate": 0.0,
    "lapse_rate_mth": 0.0, "renewal_decline": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_suspend": 0.0, "pols_renewal_decline": 0.0, "pols_maturity": 0.0,
    "premiums": 0.0, "expenses": 0.0, "claim_expenses": 0.0, "commissions": 0.0,
    "net_cf": 0.0}

# The clocks of the contract, which no guarded cell may evaluate at a month outside cover:
# the policy year and the attained age the policy does not have there, at which a compiled
# model would read a table by an index past its bounds.  The reads that guard themselves
# are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state, in the table's order, and the cells running in force adds to
# Medical_KR_S's, each of which the symbol map must name.
STATE = ("prem_ge_base_init", "prem_np_base_init", "band_share_1_init",
         "band_share_2_init", "band_share_3_init", "band_share_4_init",
         "band_share_5_init", "noclaim_share_init", "claims_np_rated_init",
         "prem_gross_mth_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "end_mth",
             "entry_year", "policy_year_init", "is_active", "pols_new_biz", *STATE,
             "prem_gross_held", "point_id", "sex_code", "paid_clinic_visit",
             "paid_hospital_visit", "paid_np_visit", "paid_physio_act", "paid_inject_act",
             "paid_mri_act")

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached, and the premium's, a
# year a cell, finds the year before: the committed points' sweep runs about two dozen
# cells deep, the claim of a year read through the band mix and the relativity into the
# office premium, and passes under this limit.  A backward recursion over the frame,
# through t + 1, opens a chain as long as the frame, and every committed frame but two runs
# 48 months or more.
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
    the S policy is the twin's.  A row read from S under References of its own, a K14
    row, is not among them: it records them in ``source_refs``, and :func:`_k14_label`
    finds it.
    """
    policy = table.at[s_point, "policy_id"]
    plain = (table["source_refs"].isna() if "source_refs" in table.columns
             else pd.Series(True, index=table.index))
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month) & plain].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _k14_label(table, s_point, month):
    """The ``point_id`` of the row generated from S point ``s_point`` at ``month`` under
    :data:`K14_REFS`, the spec's ``derived_refs``."""
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == "derived")
                      & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)
                      & table["source_refs"].notna()].tolist()
    assert len(hit) == 1, f"K14 rows of S point {s_point} at month {month}: {hit}"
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


def _spec(derived=(), future=(), derived_refs=None):
    """The registered spec with its rows replaced: ``derived`` and ``future`` as given, and
    no row read under References of its own unless ``derived_refs`` names some.

    ``build_sec_table`` reads a ``derived_refs`` row by setting its References on S's
    ``Projection``, which drops every ItemSpace S holds, a swept point among them, and
    names a point S's table must have: a test that builds rows of its own builds none of
    the committed table's K14 rows unless it asks.
    """
    return dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(future),
                               derived_refs=dict(derived_refs or {}))


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the top-decile cell mid-year 3, whose frame reads the mortality
# table from attained age 47 and every utilisation band from 45, and the anchor issued 13
# months on, whose duration_mth is below 0 and whose policy years read every table from its
# issue.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[1], CORE_POINTS[3]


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
    """Medical_KR_SEC read from a copy whose SEC table is ``edit(_committed())``, other
    inputs changed by ``edits``."""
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


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the counts more.

    :func:`kr_sec_support.sweep` reaches ``Medical_KR_S``'s ``pols_if_at(t, "BEF_DECR")``
    nowhere, since S's ``pols_if`` is a recursion of its own, nor its ``"AFT_DECR"`` count
    in the frame's last month, which no S formula reads; a cell S never evaluates is
    compared nowhere.  They are evaluated here over the frame, so the splice and the
    future comparison see them too.  The timing is passed through :func:`_code`, so the
    same sweep serves an SEC point.
    """
    sweep(proj)
    bef_decr, aft = _code(proj, "BEF_DECR"), _code(proj, "AFT_DECR")
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, bef_decr)
        proj.pols_if_at(t, aft)


# The renewal ledger's own year-keyed cells, the history a point in force carries: its two
# bases, its band mix and its rated claim.  On a point valued on an anniversary they hold
# the year just ended, policy_year_init(), which the renewal at t = 0 reads, re-rating the
# bases, drawing the next year's mix from the claim and its 무사고 share from band 1.
# Every other year-keyed cell runs from entry_year(), the first year the frame prices,
# the years before it being history: the checks, result_prem and everything they read
# (KRLIB-SEC-PLAN.md §4, *Settled by Medical's E step*, as M9's review sharpened it,
# finding 2).  On every other point the two years are one, or no year precedes the first.
LEDGER = frozenset({"band_share", "prem_ge_base", "prem_np_base", "claims_np_rated_pp"})


def _first_years(proj):
    """``(ledger, priced)``: the first policy year row ``proj`` reads of the ledger's own
    cells, :data:`LEDGER`, ``max(1, policy_year_init())``, and of every other year-keyed
    cell, ``entry_year()``; on a point valued on an anniversary the year just ended and the
    year renewing at ``t = 0``, on every other the same year."""
    return max(1, proj.policy_year_init()), proj.entry_year()


def _ledger_map(sec_proj):
    """The ``arg_map`` a comparison of SEC row ``sec_proj`` with S takes: each key of a
    cell of the policy year at a year before the first the row reads of that cell skipped
    (:func:`_first_years`: for the ledger's own cells, :data:`LEDGER`, the year in force
    at the valuation date, on a point valued on an anniversary the year just ended; for
    every other, the year renewing at ``t = 0`` there), and every other key as the spec's
    ``twin_arg_map`` maps it, ``None`` at stage ``"E"``.

    The years before are history: S rebuilds each from issue, where the row has no state
    for them, answering the ledger's cells there with the year in force's or not at all,
    and no formula of the row reads one of them, which the rules test holds
    (:func:`_rule_breaches`).  So they are no part of the row to compare, and a comparison
    that evaluated the row there would leave years in its caches the row never computes:
    on an anniversary the year just ended, which S's checks and report reach and the row's
    do not.  From those years on, every cell of the policy year is S's.
    """
    (ledger, priced), base = _first_years(sec_proj), SPEC.twin_arg_map
    yearly = {name for name, cells in sec_proj.cells.items()
              if tuple(cells.parameters[:1]) == ("y",)}

    def amap(name, args):
        if name in yearly and args and args[0] < (ledger if name in LEDGER else priced):
            return None
        return args if base is None else base(name, args)
    return amap


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    row's :func:`_ledger_map`, which carries the spec's ``twin_arg_map``, ``None`` at stage
    ``"E"``.  Every comparison of a row with S goes through here, so each takes the C
    step's codes and map when they come (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried
    into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_ledger_map(sec_proj), **kwargs)


def _compare(s_proj, sec_proj, month, exempt, columns=None, prem_columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together, and
    ``result_prem`` (over ``prem_columns``, or every column), SEC's policy years against
    S's same years, from the first SEC reports, its year in force or renewing at the
    valuation date; then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every
    argument S cached inside its frame from ``month`` on, moved onto SEC's clock, a year
    before the first the row reads skipped (:func:`_ledger_map`).  Both to 1e-9
    relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor
    of 1e-9 passes an error of 1% in any value below 1e-7.  Then the cells of
    :data:`RESIDUALS` alone, each at its floor, one tenth of its check's tolerance
    (:func:`_residual_floor`): their exact value is 0, and the computed one moves by an
    ulp of what it closes when an opening state comes back from the CSV one ulp off.
    Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += [f"result_prem: {line}" for line in frame_mismatches(
        s_proj.result_prem(), sec_proj.result_prem(), columns=prem_columns, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    for name in sorted(RESIDUALS - exempt):
        found += _mismatches(s_proj, sec_proj, t_offset=month,
                             exempt=exempt | (set(s_proj.cells) - {name}),
                             atol=_residual_floor(name, sec_proj))
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, ``result_cf``, ``result_pols`` and ``result_prem``, then
    cell by cell over every cell of S's but :data:`SPLICE_EXEMPT`.  The shipped cost trend
    runs from issue in S and from the valuation date here (D7), so :data:`TREND_COLUMNS`,
    :data:`TREND_PREM` and :data:`TREND_CELLS` differ by design and are left out; the
    two-clocks test holds them.  Every other column and cell must agree, to 1e-9 relative,
    with no absolute floor but on the residuals.
    """
    keep = [c for c in s_proj.result_cf().columns if c not in TREND_COLUMNS]
    prem = [c for c in s_proj.result_prem().columns if c not in TREND_PREM]
    return _compare(s_proj, sec_proj, month, SPLICE_EXEMPT | TREND_CELLS, keep, prem)


def _case_id(kind, s_point, month):
    """A case's id: ``point2-d12``, or ``point2-k3`` if issued later."""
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
    """Medical_KR_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    in table order and each column in ascending ``t``, under a recursion limit lowered to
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
                sweep(projection(model, key))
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
    """Medical_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Medical_KR_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  T6 reads the K14 rows under their References too, which drops S's
    ItemSpaces (:func:`_spec`), so it runs after every other test of the class that reads
    a swept point (:class:`TestBesideS`).  Scoped to :class:`TestBesideS`, which holds
    every test that reads it, so that S is closed as the class ends, its points released
    first (:func:`_release_all`).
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
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table of its own, built
    by the generator from the registered spec with its rows replaced by the cases this run
    selects, the core or the full grid (:func:`_selected`), out of this S model, so each
    row opens with the state of the very run it is compared with.  No input table moves
    with ``d``: Medical's one valuation-clock input is the cost trend, a pair of
    References.  Each S point is swept by the first case that compares a row of it
    (:func:`_swept`), and stays swept, frozen out of the collector; each SEC row is
    projected by the case that compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed as the class ends, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(root / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = mx.read_model(s_folder, name=_name("s_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = _spec(derived, _selected(FUTURES, CORE_FUTURES))
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    sec = mx.read_model(_sec_inputs(root / "sec", table), name=_name("sec_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(sec.Projection, ref, value)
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


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole, and its policy years.

    The row's reports and checks are run (:func:`kr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`kr_sec_support.full_sweep`), and C4's also, every timing and every
    kind at every month (``SPEC.c4_also``): no report of a row need read every state, and a
    base at ``t == 0`` would hide in a cell the reports leave unread (USLIB-SEC-PLAN.md
    §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...], "ahead": [...],
    "years": [...], "raised": [...]}``: every cached call with a negative argument; every
    precedent keyed by a month before ``t_entry()`` of a call keyed by a month at or after
    it; every precedent keyed by a month beyond ``t + 1`` of a call keyed by ``t``, but
    :data:`LOOK_AHEAD`'s, which is empty; every cached call of a year-keyed cell at a policy
    year before the first the row reads of it, or after the frame's last, ``policy_year(
    proj_len() - 1)``, years the row has no state for or does not price: for the ledger's
    own cells (:data:`LEDGER`) a year before ``max(1, policy_year_init())``, which on a
    point valued on an anniversary is the year just ended, and for every other a year
    before ``entry_year()``, the first year the frame prices (:func:`_first_years`); and
    every call the full sweep found raising.  A precedent is a call's as modelx's
    dependency graph records it.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    try:
        SPEC.c4_also(proj)
    except Exception as err:                    # reported, so the scan goes on
        raised.append(f"c4_also: {_raised(err)}")
    entry = proj.t_entry()
    (ledger, priced), last = _first_years(proj), proj.policy_year(proj.proj_len() - 1)
    negative, early, ahead, years = [], [], [], []
    for name, cells in proj.cells.items():
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        y_pos = cells.parameters.index("y") if "y" in cells.parameters else None
        first = ledger if name in LEDGER else priced
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if y_pos is not None and not first <= args[y_pos] <= last:
                years.append(f"{name}{args}")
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
    return {"negative": negative, "early": early, "ahead": ahead, "years": years,
            "raised": raised}


def _active_years(x):
    """The policy years of row ``x``'s frame on the books, each with its first month."""
    found = {}
    for t in range(x.t_entry(), x.proj_len()):
        found.setdefault(x.policy_year(t), t)
    return found


def _costs(x, stream):
    """The cost points of severity stream ``stream``, a code, on row ``x``: ``Data``'s
    array to the stream's count, in the file's order."""
    return [float(x.data.sev_cost()[stream, i]) for i in range(x.data.sev_count()[stream])]


def _visit_cap_binds(x, y):
    """Whether the per-visit cap binds on some cost point of a visit stream in year ``y``:
    the payment before the cap, the cost less ``max(floor, retain x cost)``, above it."""
    tr_ge = x.trend_ge(y) * x.oop_trunc(y)
    streams = [(x.SEV_GE_OUT, x.ded_clinic, x.retain_rate_ge(), tr_ge),
               (x.SEV_GE_OUT, x.ded_hospital, x.retain_rate_ge(), tr_ge)]
    if x.np_rider():
        streams.append((x.SEV_NP_OUT, x.ded_np_out, x.retain_rate_np(), x.trend_np(y)))
    return any(c * tr - max(floor, r * c * tr) > x.visit_cap()
               for stream, floor, r, tr in streams for c in _costs(x, stream))


def _room_cap_binds(x, y):
    """Whether the 상급병실료 daily cap binds on some cost point in year ``y``."""
    return x.np_rider() and any(
        x.room_rate * c * x.trend_np(y) > x.room_cap_day * x.los_days(y)
        for c in _costs(x, x.SEV_NP_ROOM))


def _top_up(x, y):
    """Whether the inpatient retention passes the annual cap in year ``y``, the top-up."""
    retained = (x.adm_rate(y) * x.sev_mean(x.SEV_GE_IN) * x.trend_ge(y) * x.oop_trunc(y)
                * x.retain_rate_ge())
    return retained > x.cap_inpatient_retain


def _anniversary(x):
    """Whether row ``x`` is valued on a policy anniversary, a renewal at ``t = 0``."""
    d = x.duration_mth_init()
    return d > 0 and d % 12 == 0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some year of its frame.  At the valuation date, every opening-state column in use: the
# first year's mix all 2단계, a renewal at t = 0 drawing its mix from the year just closed,
# on a point with the rider and without it, the office premium of a year under way, a
# 무사고 share and a band above 2단계 carried, the relativity commencing at t = 0, a decline
# and a maturity at t = 0.  Later in the frame, every branch and both sides of each min and
# max the full grid reaches: a renewal and its decline, a suspension, the frame's end at the
# re-entry horizon and at the age ceiling, the relativity deferred and in operation, the
# discount cap binding and slack, the solved band-1 relativity below 0, the 무사고 할인
# earned, a band above 2단계 drawn, the public truncation, both aggregates, the per-visit
# and the room cap, the inpatient top-up, the 비급여 visit count, the act counters, the
# physiotherapy gate and the three sub-limits each binding, and each unit's scheme and
# elections.  The corridor's clips are not among them: the splice runs both trends at 0,
# where no re-rate clips, and T1, on the twin of the cell outside 국민건강보험, and the
# two-clocks test hold them.
AT_VALUATION = {
    "year 1 mid-year, every contract at 2단계": lambda x: (
        0 < x.duration_mth_init() < 12 and x.band_share_2_init() == 1.0),
    "a renewal at t = 0 drawing its mix from the year closed": lambda x: (
        _anniversary(x) and x.claims_np_rated_init() > 0.0),
    "a renewal at t = 0 without the rider": lambda x: (
        _anniversary(x) and not x.np_rider()),
    "the office premium of a year under way carried": lambda x: (
        x.prem_gross_held(x.entry_year())),
    "a 무사고 share carried": lambda x: (
        x.duration_mth_init() > 0 and x.noclaim_share_init() > 0.0),
    "a band above 2단계 carried": lambda x: (
        x.duration_mth_init() > 0 and x.band_share_3_init() + x.band_share_4_init()
        + x.band_share_5_init() > 0.0),
    "the relativity commencing at t = 0": lambda x: (
        _anniversary(x) and x.reld_active(x.entry_year())
        and not x.reld_active(x.entry_year() - 1)),
    "a decline at t = 0": lambda x: x.pols_renewal_decline(0) > 0.0,
    "a maturity at t = 0": lambda x: x.pols_maturity(0) > 0.0,
}
IN_FRAME = {
    "a renewal in the frame": lambda x, t, y: (
        t > x.t_entry() and x.duration_mth(t) % 12 == 0),
    "a renewal declined": lambda x, t, y: x.pols_renewal_decline(t) > 0.0,
    "a suspension": lambda x, t, y: x.pols_suspend(t) > 0.0,
    "the frame's end at the re-entry horizon": lambda x, t, y: (
        t == x.proj_len() - 1 and x.end_mth() == 12 * x.reentry_cycles * x.reentry_period),
    "the frame's end at the age ceiling": lambda x, t, y: (
        t == x.proj_len() - 1 and x.end_mth() == 12 * (x.max_cover_age - x.issue_age())),
    "the relativity deferred": lambda x, t, y: (
        x.reld_on() and x.np_rider() and not x.reld_active(y)),
    "the relativity in operation": lambda x, t, y: x.reld_active(y),
    "the discount cap binding": lambda x, t, y: (
        x.reld_active(y) and x.reld_one(y) > x.reld_solved(y)),
    "the discount cap slack": lambda x, t, y: (
        x.reld_active(y) and x.reld_one(y) == x.reld_solved(y)),
    "the solved band-1 relativity below 0": lambda x, t, y: (
        x.reld_active(y) and x.reld_solved(y) < 0.0),
    "the 무사고 할인 earned": lambda x, t, y: x.noclaim_share(y) > 0.0,
    "a band above 2단계 drawn": lambda x, t, y: (
        y > x.policy_year_init()
        and sum(x.band_share(y, b) for b in (3, 4, 5)) > 0.0),
    "the public truncation binding": lambda x, t, y: (
        x.nhi_covered() and x.oop_trunc(y) < 1.0),
    "the 급여 aggregate binding": lambda x, t, y: x.ge_limit_factor(y) < 1.0 - 1e-9,
    "the 비급여 aggregate binding": lambda x, t, y: (
        x.np_rider() and x.np_limit_factor(y) < 1.0 - 1e-9),
    "the per-visit cap binding": lambda x, t, y: _visit_cap_binds(x, y),
    "the room cap binding": lambda x, t, y: _room_cap_binds(x, y),
    "the inpatient top-up": lambda x, t, y: _top_up(x, y),
    "the 비급여 visit count binding": lambda x, t, y: (
        x.np_rider() and x.visit_rate_np(y) > x.visit_limit_np),
    "an act counter binding": lambda x, t, y: (
        x.three_np() and max(x.act_rate_physio(y), x.act_rate_inject(y))
        > x.act_limit_three),
    "the physiotherapy gate": lambda x, t, y: (
        x.three_np() and min(x.act_rate_physio(y), x.act_limit_three)
        > x.physio_gate_acts),
    "a 3대비급여 sub-limit binding": lambda x, t, y: (
        x.three_np() and (x.claims_physio_pp(y) == x.limit_physio
                          or x.claims_inject_pp(y) == x.limit_inject
                          or x.claims_mri_pp(y) == x.limit_mri)),
    "outside 국민건강보험": lambda x, t, y: not x.nhi_covered(),
    "the rider without the 3대비급여": lambda x, t, y: x.np_rider() and not x.three_np(),
    "the 급여 main contract alone": lambda x, t, y: not x.np_rider(),
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``, the
    latter in some month of its frame on the books, each in its policy year."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = [(t, x.policy_year(t)) for t in range(x.t_entry(), x.proj_len())]
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t, y) for t, y in frame)}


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
        record = {"negative": [], "early": [], "ahead": [], "years": [], "raised": [],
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


def _every_state_months(end):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which ``Data``'s rules for the
    first year's mix hold; each anniversary and the months either side of it, between which
    a row turns from the year under way, its office premium carried, to a renewal at
    ``t = 0``, its rated claim carried, and from which the 무사고 share and the relativity
    begin; and the last 13 months of the frame.  With ``KRLIB_SEC_FULL=1``, every month.
    Each after the twin's month, 0, and before ``end``.
    """
    if SEC_FULL:
        return list(range(1, end))
    months = {*range(1, 14), *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a, a + 1))}
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        end = projection(s, key).proj_len()
        found += [(point_id, d) for d in _every_state_months(end)]
    return found


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table)``."""
    table, _ = build_sec_table(_spec(states), s)
    return _sec_inputs(root, table), table


def _states_apart(a, b):
    """The state columns, the count's among them, in which two tables of :func:`_restated`
    differ on the states, ``(S policy, month)``, they share, of which there must be some."""
    both = a.index.intersection(b.index)
    assert len(both), "the two tables share no state"
    apart = set()
    for c in ("policy_count", *STATE):
        x, y = a.loc[both, c], b.loc[both, c]
        if not ((x == y) | (x.isna() & y.isna())).all():
            apart.add(c)
    return apart


def _refused_in_force(folder, refs):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``, read with
    ``refs`` set first: ``Data``'s refusal, or each row's ``proj_len()``'s, each by the line
    that names it.  Each row is released once asked (:func:`_release`)."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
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

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing but the two that
    carry the count, and ``claims`` at each kind of :data:`KINDS` and at ``ALL``, its total,
    in every month before issue and at ``t = proj_len()``, the first month after cover,
    which the count's look-ahead reads, against :data:`OUTSIDE_COVER`; the counts carried,
    ``pols_if``, ``"BEF_NB"`` and ``"BEF_DECR"``, 0 before issue, and the count 0.0 at
    ``t = proj_len()``, every survivor having matured.  Then whether any of
    :data:`IN_COVER_ONLY` was evaluated at a month outside cover on the way, and whether
    any year-keyed cell was evaluated at all, which only a fresh ItemSpace can say.  A
    cell that raises is reported as a fault too, so the scan goes on.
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
    for t in range(p.t_entry()):
        ask("pols_if", (t,), 0.0)
        for timing in ("BEF_NB", "BEF_DECR"):
            ask("pols_if_at", (t, _code(p, timing)), 0.0)
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0)
                  for timing in TIMINGS if timing not in ("BEF_NB", "BEF_DECR")]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in (*KINDS, "ALL")]
        for name, args, want in calls:
            ask(name, args, want)
    for timing in ("BEF_NB", "BEF_DECR"):
        ask("pols_if_at", (end, _code(p, timing)), 0.0)
    ask("pols_if", (end,), 0.0)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    yearly = sorted(name for name, cells in p.cells.items()
                    if "y" in cells.parameters and len(cells))
    if yearly:
        faults.append(f"{where}: a year read outside cover: {yearly}")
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
        here, and nowhere else, because on a point issued at ``t = 0`` the two clocks
        coincide and the opening state is the issue value.  For the same reason it is the
        test that catches a policy month passed as ``t`` (R1a) and a recursion that opens at
        the wrong year.  The frame comparisons read SEC row ``t`` against S row ``t + d``
        in every column of ``result_cf`` and every column of ``result_pols`` both reports
        hold, failing frames that end apart, and ``result_prem`` at the policy years SEC
        reports, from the year in force or renewing at the valuation date.  The cell
        comparison then evaluates every cell of S's but :data:`SPLICE_EXEMPT`, at every
        argument S cached inside its own frame from month ``d`` on, moved onto SEC's clock,
        a year before the first the row reads skipped (:func:`_ledger_map`): the counts
        at every timing, the bases, the band mix, the 무사고 share, the relativity, the
        office premium and every limit among them.  Each compares to 1e-9 relative with no
        absolute floor, but the residuals, each at one tenth of its check's tolerance
        (:func:`_compare`).  An S cell this model lacked would fail it.

        The months either side of each anniversary are the ones that see a column read in
        the wrong case: mid-year the year under way's office premium is the row's, and on
        an anniversary the renewal at ``t = 0`` draws its band mix from the rated claim of
        the year just closed.  The row is then recorded for the rules test and released
        (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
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
        """Issued k months after the valuation date, the point is S's projection k months
        on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf`` and in every column of ``result_pols`` S's has, ``result_prem`` is
        S's, year for year, and every cell of S's but :data:`FUTURE_EXEMPT` agrees at every
        argument S cached inside its own frame, moved ``k`` later.  Each compares as the
        splice compares, with no absolute floor but on the residuals (:func:`_compare`).
        Before issue every column of ``result_cf`` and ``result_pols`` is an exact zero,
        and the policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate has been evaluated at a month before issue.  A count recursion based
        at ``t == 0`` rather than at ``t_entry()`` still gives the right numbers, each rate
        answering 0 outside cover, and this is the only test that sees it.  The pre-issue
        rows are asserted present before they are asserted zero, in both reports: a frame
        that opened at issue would have none, and its zeros would hold of nothing.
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
            assert not any(early.values()), f"rates evaluated before issue: {early}"
        finally:
            del sec_proj
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, and the years read, on the rows T2 and T3
        compare: core or rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks, the full sweep
        and C4's also are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * The years: no year-keyed cell was evaluated at a policy year before
          ``entry_year()``, the first the frame prices, or after the frame's last, but the
          ledger's own cells (:data:`LEDGER`), the bases, the band mix and the rated claim,
          which on a point valued on an anniversary read the year just ended,
          ``policy_year_init()``, and before it no year either (:func:`_first_years`;
          KRLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).  A recursion that opened
          below the year in force would read a year whose history the row does not have,
          a check or the report run from the year in force would price, on an
          anniversary, the year just ended at today's References, and a compiled cache
          sized from the contract would meet a year it does not hold.
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``KRLIB_SEC_FULL=1``.  The
        new-business twins in the splice's table are no case's, and are left out: on them
        the clocks coincide, and T1 compares them with S cell by cell.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        found = {what: [] for what in ("negative", "early", "ahead", "years", "raised")}
        failed = []
        for case in cases:
            record, where = _record_of(spliced, splice_records, case), _case_id(*case)
            for what, lines in found.items():
                lines += [f"{where}: {line}" for line in record[what]]
            if record["failed"]:
                failed.append(f"{where}: {record['failed']}")
        assert cases, f"the {grid} grid has no rows"
        assert not failed, f"rows that raised: {failed[:10]}"
        said = {"raised": "calls the full sweep found raising",
                "negative": "called before the valuation date",
                "early": "read before issue from the books",
                "ahead": "read beyond t + 1",
                "years": "years read before the first the row reads, or past its frame"}
        for what, lines in found.items():
            assert not lines, f"{said[what]}: {lines[:10]}"

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Medical_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``KRLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside the twins: ``Data`` reads it,
        and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at
        M10).  The inputs move the states S reaches: the cost trends move the claims, and
        with them the rated claim, the band mix and the office premium, and the re-rate,
        and with it the bases; the age loading moves the bases; the renewal decline moves
        the count; and none moves the 무사고 share, band 1's share being the no-claim mass
        at any level.  So the test runs on each set of inputs on which those states differ
        (precised at M9), and asserts which states each moves:

        * S as shipped, its ten points under its own References, as T1 and the committed
          rows read it, read here;
        * the splice's, its points and nine variants under :data:`SPLICED_REFS`, both
          trends at 0 (``spliced``);
        * the moved References', its points under :data:`K14_REFS`, from which the K14
          rows are read, with a renewal decline of 5% and the relativity from year 2
          (:data:`MOVED_REFS`), on which the count falls faster and the relativity runs
          from the first renewal;
        * the discount without the rider's, S as shipped with its one point without the
          rider, point 5, holding the 무사고 할인, restated at its own months: its band mix
          is all 1단계 from the second year, its rated claim being 0, and its 무사고 share
          band 1's square from the third, the two states ``Data``'s rules 17 and 18 hold
          on such a point (M9's review, finding 1); the 무사고 share moves, and with it the
          office premium of a year under way, and no other state.

        ``Medical_KR_SEC`` refuses no state ``Medical_KR_S`` reaches on these inputs, so
        none is set aside.
        """
        shipped = mx.read_model(model_path(TWIN), name=_name("every_s"))
        moved = mx.read_model(model_path(TWIN), name=_name("every_moved"))
        for ref, value in MOVED_REFS.items():
            setattr(moved.Projection, ref, value)
        discounted = _s_table().assign(noclaim_on=lambda t: t["noclaim_on"].where(
            t.index != 5, 1))
        unridden = mx.read_model(
            temp_inputs(tmp_path / "unridden_s", model_path(TWIN), model_points=discounted),
            name=_name("every_unridden"))
        try:
            sets = {"shipped": (shipped, {}), "spliced": (spliced[0], SPLICED_REFS),
                    "moved": (moved, MOVED_REFS), "unridden": (unridden, {})}
            found, states = {}, {}
            for tag, (s, refs) in sets.items():
                reached = _states(s)
                if tag == "unridden":
                    reached = [(point, d) for point, d in reached if point == 5]
                folder, rows = _restated(tmp_path / tag, s, reached)
                assert len(rows) == len(s.Data.model_point_table()) + len(reached)
                states[tag] = rows.set_index(["source_policy_id", "source_mth"])
                refused = _refused_in_force(folder, refs)
                if refused:
                    found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
        finally:
            for model in (unridden, moved, shipped):
                _release_all(model)
                model.close()
        assert not found, found
        priced = {"prem_ge_base_init", "prem_np_base_init", "band_share_2_init",
                  "band_share_3_init", "band_share_4_init", "band_share_5_init",
                  "claims_np_rated_init", "prem_gross_mth_init"}
        assert _states_apart(states["shipped"], states["spliced"]) == priced
        assert _states_apart(states["shipped"], states["moved"]) == {"policy_count",
                                                                     *priced}
        assert _states_apart(states["shipped"], states["unridden"]) == {
            "noclaim_share_init", "prem_gross_mth_init"}
        five = states["unridden"].loc["KR-MED-0005"]
        later = five[five.index > 12]
        assert len(later) and (later["band_share_1_init"] == 1.0).all()
        assert (later[[f"band_share_{b}_init" for b in range(2, 6)]] == 0.0).all().all()
        assert (later.loc[later.index > 24, "noclaim_share_init"] == 1.0).all()

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts carried are 0 before issue, and the count is
        0.0 at ``t = proj_len()``, every survivor having left through the maturity in the
        frame's last month, as ``Medical_KR_S``'s ``pols_if(proj_len())`` is.  So
        afterwards none of :data:`IN_COVER_ONLY` may hold a value from outside cover, and
        no year-keyed cell may hold a value at all: ``is_active``'s docstring promises that
        outside cover no count evaluates a rate, and no table is read at an attained age or
        a policy year the policy does not have.

        The committed table's points issued after the valuation date are two, the anchor
        and the cell outside 국민건강보험, so the same scan runs on the splice's future
        rows, the core's or, with ``KRLIB_SEC_FULL=1``, all of them: the oldest cell, its
        frame ending at the age ceiling, and the heavy cell among them.  Each row is made
        afresh first and released after.

        Several of these guards change no number the frame shows: once the counts are zero
        outside cover, every cash flow is too, and an unguarded value multiplies a zero
        count.  They are held here because they are what the docstrings promise a caller,
        and because the C step needs them: a table read at an age or a policy year the
        policy does not have would wrap round in a compiled model rather than fail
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

        S point 1's twin, the point restated at month 12 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..131 and equal S's frame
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
        assert list(block.index) == list(range(132))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, both
        envelope ages, each unit and election and the scheme's two branches, each module on
        and off, the lower limit rung, the heavy cell and the deep truncation; and each kind
        of valuation month: the first year, an anniversary, the month before one and the
        months between, the first 무사고 year, the relativity's commencement, the
        re-entry, and the last covered month at the re-entry horizon and at the age
        ceiling.  And of some core future case: issued off the valuation anniversaries and
        on them, more than a year on, the horizon itself, the scheme's two branches, and a
        frame ending at each of its two ends, the re-entry horizon and the age ceiling.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the renewal at ``t = 0`` in each case, the relativity commencing at ``t =
        0``, a decline and a maturity at ``t = 0``; and every branch and both sides of
        every ``min`` and ``max`` the full grid reaches: the relativity deferred and in
        operation, the discount cap binding and slack, the solved relativity below 0, the
        무사고 할인, the truncation, the aggregates, every cap and counter, the gate and
        the sub-limits, and the frame's end at each of its two kinds.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "issue age 0": lambda k, p, d: at(p, "issue_age") == 0,
            "issue age 65": lambda k, p, d: at(p, "issue_age") == 65,
            **{f"{m} {v}": (lambda k, p, d, m=m, v=v: at(p, m) == v)
               for m in ("np_rider", "three_np", "nhi_covered", "reld_on", "noclaim_on")
               for v in (0, 1)},
            "중지": lambda k, p, d: at(p, "suspend_rate") > 0.0,
            "the lower limit rung": lambda k, p, d: at(p, "annual_limit") < 50000000,
            "the heavy cell": lambda k, p, d: at(p, "util_mult") >= 1000.0,
            "the deep truncation": lambda k, p, d: 40.0 <= at(p, "util_mult") < 1000.0,
            "in the first year": lambda k, p, d: d < 12,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "in the month before one": lambda k, p, d: (d + 1) % 12 == 0,
            "between them": lambda k, p, d: d % 12 not in (0, 11),
            "in the first 무사고 year": lambda k, p, d: d // 12 + 1 == 3,
            "at the relativity's commencement": lambda k, p, d: d == 36,
            "at the re-entry": lambda k, p, d: d == 60,
            "in the last month at the re-entry horizon": lambda k, p, d: (
                d == COVER[p] - 1 and COVER[p] == 120),
            "in the last month at the age ceiling": lambda k, p, d: (
                d == COVER[p] - 1 and COVER[p] < 120),
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
            **{f"nhi_covered {v}": (lambda p, k, v=v: at(p, "nhi_covered") == v)
               for v in (0, 1)},
            "a frame ending at the re-entry horizon": lambda p, k: COVER[p] == 120,
            "a frame ending at the age ceiling": lambda p, k: COVER[p] < 120,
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
        :func:`_medical_c4_also`, a code is simply not compared.  So the cells of a code
        beside a month are read from the model, each of a month and one more parameter, a
        timing or a kind (:func:`_coded_cells`); and what each takes is derived in modelx,
        not read from :data:`CODED`: on a fresh read of the committed model, and on every
        row of the splice grid this run selects, the twins, the rows restated in force and
        the future rows among them, each such cell is asked every code in the caches' one
        inner width, 0 to 5, in the row's first month on the books, and the codes it takes
        are those it does not refuse, ``invalid timing`` or ``invalid kind``
        (:func:`_codes_taken`): the count's six timings, and the claims' five kinds and
        their total, ``ALL``.  :data:`CODED` must name exactly the codes each takes, by the
        model's own References, row by row.  Then :func:`_medical_c4_also` is run on a
        stand-in of each of those rows (:class:`_Asked`), one at a time: it must ask each
        cell of a code at every code the cell takes on the row, in every month of the frame
        and the month after it, and no other, so that a code left out on one kind of row
        fails here, where a union over the rows would pass it.  And it must be the spec's
        ``c4_also``, which the conventions' C4 on the committed points passes
        (``kr_sec_support.spec_c4_also``).  The cells of a policy year and a code, the
        annual claims and the band shares, and of a stream are evaluated at every code a
        swept month reaches, each kind of each year in cover and each stream of every
        claim, so C4 compares them there.  Needs no compiler.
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
                    _medical_c4_also(stand_in)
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
        assert SPEC.c4_also is _medical_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, spliced, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the splice grid's rows, S's points and its variants as twins, restated in
        force at T2's months and issued later, under the splice's References
        (:data:`SPLICED_REFS`): the aggregates, the per-visit cap, the top-up, the visit and
        act counters, the gate and the three sub-limits binding, the corridor's clips, the
        relativity's commencement and a frame ending at the age ceiling among them.  The
        grid is the one this run's ``spliced`` selects, the core by default and the full
        grid under ``KRLIB_SEC_FULL=1``, and the test carries no ``sec_full`` mark, since a
        skipped compile test fails the cython_kr job.  The grid's SEC table goes beside the
        build :data:`C4_CHUNK` rows at a time, modelx sweeps every point fully, and the
        compiled model must agree at every argument modelx caches, identically on x86-64
        and to 1e-12 relative elsewhere, with every raise and every ``Data`` array
        (``kr_sec_support.compiled_mismatches``).
        """
        build = sec_build(SEC)
        folder = spliced[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        found = []
        for start in range(0, len(table), C4_CHUNK):
            chunk = table.iloc[start:start + C4_CHUNK]
            case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk)
            found += [f"rows {start} on: {line}" for line in compiled_mismatches(
                build, case, refs=SPLICED_REFS, also=_medical_c4_also)]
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
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, or the premium's, through ``y - 1``, finds
      the month or the year before already cached and stays shallow.  A backward recursion
      over the frame, through ``t + 1``, keeps every step within the look-ahead but opens a
      chain as long as the frame, which a compiled model would run on the C stack (F7), and
      fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry(), or one a year back to the year the ledger opens (D5): the cells above the
# chain and those below it, the first month's rates and Data's first reads of its tables.
# Measured at M9 on a model just read, at the contract's longest cover, issued at age 0 and
# run to max_cover_age_max, 100, a frame of 1,200 months: a cold net_cf in the last month
# runs 9 cells beyond its chain, 1,208 deep, the count's head 5, and each base premium's 2,
# issued now or 120 months on; KRLIB-SEC-PLAN.md §6.4 measured 1,206 on its prototype.
# With the count's chain read through pols_if (the review of M10, finding 1), net_cf runs
# 1,208 deep still, the count's head 7 beyond its chain and the maturity, the deepest, 11,
# 1,210.
# Term's 16, as for uslib's, uklib's and jplib's Term (USLIB-SEC-PLAN.md D5).  Any chain of
# two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len()): issued at
# issue_age_min, 0, and covered to max_cover_age_max, 100, which the frame reaches with
# reentry_cycles raised to 20 five-year cycles, 100 years, 1,200 months.
YOUNGEST, LONGEST_CYCLES = 0, 20.0

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, or its last policy year, each on a read of its own: (cell, the timing it takes, or
# "year" for a cell of the policy year, or None).  The count, one cell a month, through
# pols_if, and the two base premiums, one cell a year; net_cf over them; and the maturity,
# which reads the count at its month's end, the deepest cold call of all (the review of
# M10, finding 1).  Each runs back to t_entry(), or the first year on the books
# (_chain_base).
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("pols_maturity", None),
               ("prem_ge_base", "year"), ("prem_np_base", "year"))


def _chain_args(p, cell, timing):
    """The arguments the chain head ``cell`` is called at on ``p``: the last month of the
    frame, with ``timing`` where it takes one, or the frame's last policy year."""
    last = p.proj_len() - 1
    if timing == "year":
        return (p.policy_year(last),)
    return (last,) if timing is None else (last, _code(p, timing))


def _chain_base(p, cell, timing):
    """The month or year the chain ``cell`` heads runs back to on ``p``: ``t_entry()``, or
    for a base premium the year its recursion opens at, the year in force at the valuation
    date or the first, ``max(1, policy_year_init())``.  Returns ``(base, args)``, so that
    the chain is ``args[0] - base`` steps."""
    args = _chain_args(p, cell, timing)
    if timing == "year":
        return max(1, p.policy_year_init()), args
    return p.t_entry(), args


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
    """The contract's longest cover, every module on, issued now and 120 months on, and
    each row's frame and ``t_entry()``.

    S point 3's twin, issued at 0, which holds the rider and the 3대비급여, the relativity
    and the 무사고 할인, read with ``reentry_cycles`` at :data:`LONGEST_CYCLES` so that its
    frame runs to ``max_cover_age``, 100, and issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 1,200 and 1,320 months, whose chains stop at
    ``t_entry()``.  The shipped tables serve both: the mortality table runs from 0 to 110.
    Returns ``(rows, frames)``.
    """
    committed = _committed()
    youngest = _label(committed, "twin", 3, 0)
    top = committed.index.max()
    rows = committed.loc[[youngest, youngest]].set_axis(
        [youngest, top + 1]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1], -120)(rows)
    frames = ((youngest, 1200, 0), (top + 1, 1320, 120))
    return rows, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month, or a year, back to its base, no more
    (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``Medical_KR_S``'s count chain runs five cells a month, its cold
    ``net_cf`` 6,000 deep at a 1,200-month cover (KRLIB-SEC-PLAN.md §6.4,
    *Measurements*).  On a model just read, nothing is cached, so modelx's stack trace
    counts how deep a call runs, against one cell a month back to ``t_entry()``, or one a
    year back to the first year the ledger holds (:func:`_chain_base`), and
    :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last month or year of
    the frame, each on a read of its own, at the contract's longest cover, 100 years from
    issue age 0, issued now and 120 months on, every module on (:func:`_longest_rows`),
    each row's frame asserted first, as uslib's §7.5 *Record — M5* and uklib's M1 ask.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found = []
    for label, months, entry in frames:
        for cell, timing in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                fresh.Projection.reentry_cycles = LONGEST_CYCLES
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                assert p.age(p.proj_len() - 1) == 99, label
                base, args = _chain_base(p, cell, timing)
                depth, chain = _cold_depth(p, cell, args), args[0] - base
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a step back to its base {base} "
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
    its chain cells compared, and the half that refuses every other string constant waited
    for the C step, which made them int codes (JPLIB-SEC-PLAN.md §4, *Settled by Term's E
    step*; KRLIB-SEC-PLAN.md §6.4, *Record — M9*, *Carried*).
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


# The cells the chains recurse through: the count's, pols_if, a call a month, and pols_if_at
# at its foot, and the two base premiums.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if", "pols_if_at", "prem_ge_base", "prem_np_base"})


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
    through: ``proj_len()``, which every report reads first, and ``mort_rate``, which names
    an age below the table, held once at a chain's foot.  On a model just read, at the
    contract's longest cover, issued now (:func:`_longest_rows`), each of
    :data:`CHAIN_HEADS` is called cold in the last month or year, under modelx's stack
    trace, and the cells on the stack at its deepest point are counted.  A cell held there
    twice or more is one a chain recurses through; none of them may format text anywhere
    in its formula, at a raise, in an error branch or into a local, nor raise other than
    one exception on one string constant (:func:`_text_faults`): the frame holds a
    message's code whether or not its branch runs.  :data:`CHAIN_CELLS` must be among the
    cells checked, or the test would check less than it says.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found, checked = [], set()
    for label, months, entry in frames:
        if entry != 0:
            continue
        for cell, timing in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                fresh.Projection.reentry_cycles = LONGEST_CYCLES
                p = _point(fresh, label)
                base, args = _chain_base(p, cell, timing)
                stack = _deepest_stack(p, cell, args)
                assert len(stack) > args[0] - base, (label, cell, len(stack))
                held = {name for name in stack if stack.count(name) > 1}
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, held "
                                     f"{stack.count(name)} times on the deepest path, "
                                     f"formats text: {faults}")
                del p
            finally:
                _release_all(fresh)
                fresh.close()
    assert CHAIN_CELLS <= checked, sorted(checked)
    assert not found, found


# The most pols_if_at may be held above the count's chain on a cold call's deepest path: the
# head's own month's steps, one a timing, BEF_NB to AFT_DECR.
COUNT_STEPS = 6


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_the_count_s_chain_runs_through_pols_if(tmp_path):
    """Called cold, the count's chain runs through ``pols_if``, a call a month, and holds
    ``pols_if_at`` only above it, in the head's own month, and at its foot (the review of
    M10, finding 1; KRLIB-SEC-PLAN.md §8, K22).

    ``pols_if`` and ``pols_if_at``'s ``BEF_NB`` branch each read ``pols_if(t - 1)`` first
    and drop what it returns, so that the chain a cold call opens runs through ``pols_if``,
    whose C frames are the smaller, and each month's steps through ``pols_if_at`` are taken
    above it from caches: the same numbers on about two thirds of the C stack, compiled.
    No number shows either read, and an edit dropping one as dead code would leave every
    value as it is, the chain running through ``pols_if_at`` again, two cells a month and
    ``pols_if`` between them, or ``pols_if_at`` alone.  So on a model just read, at the
    contract's longest cover, issued now and 120 months on (:func:`_longest_rows`), each
    head of :data:`CHAIN_HEADS` that reads the count, a cell of the month, is called cold
    in the frame's last month, each on a read of its own, under modelx's stack trace, and
    of the cells on the stack at its deepest point (:func:`_deepest_stack`): ``pols_if`` is
    held in one unbroken run, a call a month from the head's month, or the month before
    it, back to the month after ``t_entry()``; and ``pols_if_at`` nowhere inside that run,
    at most :data:`COUNT_STEPS` times above it, the head's own month's steps, and at most
    twice below it, at the chain's foot, the first month after ``t_entry()`` read through
    its two counts.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found, heads = [], [(cell, timing) for cell, timing in CHAIN_HEADS if timing != "year"]
    assert {cell for cell, _ in heads} == {"net_cf", "pols_if_at", "pols_maturity"}
    for label, months, entry in frames:
        for cell, timing in heads:
            fresh = mx.read_model(folder, name=_name("through"))
            try:
                fresh.Projection.reentry_cycles = LONGEST_CYCLES
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                base, args = _chain_base(p, cell, timing)
                stack, chain = _deepest_stack(p, cell, args), args[0] - base
                run = [i for i, name in enumerate(stack) if name == "pols_if"]
                at = [i for i, name in enumerate(stack) if name == "pols_if_at"]
                where = f"point {label}: {cell}{args}"
                if not run or run != list(range(run[0], run[0] + len(run))):
                    found.append(f"{where}: pols_if held {len(run)} times, not in one run, "
                                 f"pols_if_at at {at[:6]}")
                elif len(run) < chain - 1:
                    found.append(f"{where}: pols_if held {len(run)} times, where the chain "
                                 f"back to the month after t_entry() is {chain - 1} months "
                                 f"or more")
                else:
                    above = [i for i in at if i < run[0]]
                    below = [i for i in at if i > run[-1]]
                    if len(above) > COUNT_STEPS or len(below) > 2:
                        found.append(f"{where}: pols_if_at held {len(above)} times above "
                                     f"pols_if's run and {len(below)} below it")
                del p
            finally:
                _release_all(fresh)
                fresh.close()
    assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, lapses, suspensions, renewal declines and
    maturities.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the five outflows of month ``t``, to 1e-12.  The
    count carried into ``t = proj_len()`` is 0.0, every survivor of the last month having
    matured, as S's ``pols_if(proj_len())`` is, and so the step from the last row closes
    too.  And the count carried into the next month is exactly the end-of-month count,
    ``pols_if_at(t, "AFT_DECR")``, the same products in the same order, which is 0 in the
    frame's last month, its survivors leaving through the maturity.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = (p.pols_death(t) + p.pols_lapse(t) + p.pols_suspend(t)
                   + p.pols_renewal_decline(t) + p.pols_maturity(t))
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        end = p.proj_len()
        assert p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end), point_id
        assert p.pols_if_at(end - 1, aft) == 0.0 < p.pols_maturity(end - 1), point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the claims pass the premium.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same
    per policy.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`,
    are each read at the shipped References, every module of the contract a model point
    column, on some point on.  On every point ``result_cf`` and the counts of
    ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``kr_sec_support``'s module docstring).  ``result_pols``'s rates are the
    committed table's exactly.  So is every other cell of :data:`COUNTED`, at every argument
    the sweep of the committed table's point cached, :data:`CANCELLING`'s ``net_cf`` to
    1e-12 of its largest magnitude on the point, where it crosses 0: the count at each
    timing and the claims of each kind, which no report shows, among them, and the
    residuals, a rounding about 0 on that many policies, each to its floor on the scaled
    point, one tenth of its check's tolerance there (:func:`_residual_floor`).
    And every cell outside :data:`COUNTED` (the whole renewal ledger, the bases, the band
    mix, the 무사고 share, the relativity and the office premium, every rate, both clocks,
    the flags) agrees bit for bit at every argument that sweep cached.  So a flow that
    dropped the count, or read it as whole policies, which a table of counts of 1 hides from
    every comparison with S and a count doubled hides here, fails, and so does a premium or
    a share that read the count.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the residuals
    is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if not _on_grid(grid, label):
                continue
            one, many = projection(base, key), projection(scaled, scaled_key)
            sweep(one)
            _sweep_s(one)
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in RATES]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                rates = [c for c in b.columns if c in RATES]
                assert d[rates].equals(b[rates]), (key, report)
            residuals = {c for c in RESIDUALS if c in COUNTED}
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
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_million_policies(tmp_path, grid):
    """The roll-forward scales its tolerance with the policies, and closes at 1e6.

    A residual is rounding on that many lives, so ``check_pols_roll_fwd`` holds its residual
    to ``roll_fwd_tol``, 1e-10, times ``max(policy_count(), 1)``, where ``Medical_KR_S``'s
    tolerance is absolute: at the counts the other tests use, one policy or less, the two
    are one.  So every committed point is projected from a copy where each counts a million
    policies: every check closes on each, and on some point the largest roll-forward
    residual exceeds its unscaled tolerance, so the scaling is what closes it
    (USLIB-SEC-PLAN.md §5.2, T4, precised at M10; KRLIB-SEC-PLAN.md §6.4, *Counts*:
    1.49e-10 on every row tried).  ``check_net_cf`` keeps ``Medical_KR_S``'s unscaled
    ``cash_tol``: its residual recomputes ``net_cf``'s own expression, and is exactly 0 at
    every count, which is asserted.  The other checks hold per-policy amounts and shares,
    and keep ``Medical_KR_S``'s tolerances.  The default run takes :data:`CORE_POINTS`,
    and the full grid the other committed points, each set showing the scaling at work.
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e6)),
                          name=_name("million"))
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e6
            for check in CHECK_CELLS:
                assert getattr(p, check)() is True, (point_id, check)
            frame = range(p.proj_len())
            if max(abs(p.check_pols_roll_fwd_resid(t)) for t in frame) > p.roll_fwd_tol:
                past.add(point_id)
            assert all(p.check_net_cf_resid(t) == 0.0 for t in frame), point_id
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past, "no point's roll-forward residual passes its unscaled tolerance"


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 10 the twins of S's points; 11, the anchor cell
# mid-year 1, at 6; 12, at its first renewal, 12, a renewal at t = 0; 13, mid-year 3, at
# 30, its 무사고 share carried; 14, at 36, a renewal at t = 0; 15, mid-year 4, at 47; 16, at
# 60, a renewal at t = 0; 17, mid-year 6, at 65; 18, in its last month, 119; 19, the
# top-decile cell at 30; 20, the cell outside 국민건강보험 at 61; 21, the suspension point at
# 13, the 무사고 할인 off; 22, the 급여-only point at 24, a renewal at t = 0 without the
# rider; 23, the point without the 3대비급여 at 48; 24, the lower limit rung at 72; 25, the
# point issued at 0 at 60; 26, the point issued at 65 at 100; 27, the anchor issued 13
# months on; 28, the cell outside 국민건강보험 issued 120 months on; and the K14 rows, 29,
# the anchor at 66, and 30, at 48.  A {file} in a message is the table's filename: every
# case is read by one model, from a file of its own (the malformed fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _count(points):
    return (f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
            f"{points}")


def _whole(column, points):
    return f"{{file}}: {column} must be a whole number; it is not at point_id {points}"


def _below(column, points):
    return f"{{file}}: {column} must be below 2**53 in size; it is not at point_id {points}"


def _flag(column, points):
    return f"{{file}}: {column} must be 0 or 1; it is not at point_id {points}"


def _unit(column, points):
    return (f"{{file}}: {column} must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _ceiling(column, ceiling, points):
    return (f"{{file}}: {column} must be a number above 0, at most {ceiling} won; it is "
            f"not at point_id {points}")


def _not_yet(points):
    return (f"{{file}}: the opening state must be blank on a policy not yet in force, "
            f"duration_mth 0 or less; it is not at point_id {points}")


def _base_ge(points):
    return (f"{{file}}: prem_ge_base_init must be a number above 0 on a point in force; it "
            f"is not at point_id {points}")


def _base_np(points):
    return (f"{{file}}: prem_np_base_init must be a number above 0 on a point in force "
            f"holding the rider; it is not at point_id {points}")


def _base_np_off(points):
    return (f"{{file}}: prem_np_base_init must be 0 on a point in force without the rider; "
            f"it is not at point_id {points}")


def _bands(points):
    return (f"{{file}}: each band_share_b_init must be a number from 0 to 1 on a point in "
            f"force; it is not at point_id {points}")


def _band_sum(points):
    return (f"{{file}}: the five band_share_b_init must sum to 1 within band_share_tol, "
            f"1e-12, on a point in force; they do not at point_id {points}")


def _year_one(points):
    return (f"{{file}}: the band shares must be 0, 1, 0, 0 and 0, every contract at 2단계, "
            f"in the first policy year; they are not at point_id {points}")


def _unridden(points):
    return (f"{{file}}: band_share_2_init to band_share_5_init must be 0 on a point without "
            f"the rider past its first policy year, whose rated claim is 0, every contract "
            f"at 1단계; they are not at point_id {points}")


def _noclaim(points):
    return (f"{{file}}: noclaim_share_init must be a number from 0 to band_share_1_init "
            f"on a point in force; it is not at point_id {points}")


def _noclaim_off(points):
    return (f"{{file}}: noclaim_share_init must be 0 without the noclaim discount and "
            f"before the third policy year; it is not at point_id {points}")


def _noclaim_square(points):
    return (f"{{file}}: noclaim_share_init must be band_share_1_init squared, within "
            f"band_share_tol, 1e-12, on a point without the rider holding the noclaim "
            f"discount from the third policy year, two years at 1단계; it is not at point_id "
            f"{points}")


# Point 22, S point 5 without the rider at 24, an anniversary of its second year, moved to
# 36, the third's, with the 무사고 할인 elected: band 1's share is 1, and the 무사고 share
# from the third year its square, 1.
_UNRIDDEN_36 = _then(_set("duration_mth", [22], 36), _set("noclaim_on", [22], 1))


def _rated(points):
    return (f"{{file}}: claims_np_rated_init must be a number, zero or more, on a point in "
            f"force valued on a policy anniversary; it is not at point_id {points}")


def _rated_off(points):
    return (f"{{file}}: claims_np_rated_init must be 0 on a point without the rider; it is "
            f"not at point_id {points}")


def _rated_blank(points):
    return (f"{{file}}: claims_np_rated_init must be blank where no year closed at the "
            f"valuation date, the only one whose claim a renewal at t = 0 reads; it is not "
            f"at point_id {points}")


def _gross(points):
    return (f"{{file}}: prem_gross_mth_init must be a number above 0 on a point in force "
            f"valued in the middle of a policy year; it is not at point_id {points}")


def _gross_blank(points):
    return (f"{{file}}: prem_gross_mth_init must be blank where no policy year under way "
            f"began before the valuation month, whose premium is priced at the valuation "
            f"date; it is not at point_id {points}")


HORIZON_121 = ("{file}: duration_mth must be -120 or more, a policy issued at most 120 "
               "months after the valuation date; it is not at point_id [27]")
NAN = float("nan")

MALFORMED = [
    ("a negative count", _set("policy_count", [11], -0.1), _count([11])),
    ("a count one float below 0", _set("policy_count", [12], math.nextafter(0.0, -1.0)),
     _count([12])),
    ("a blank count", _set("policy_count", [12], NAN), _count([12])),
    ("two bad counts", _set("policy_count", [11, 13], -1.0), _count([11, 13])),
    ("a text count", _set("policy_count", [14], "abc"), _count([14])),
    ("an infinite count", _set("policy_count", [14], float("inf")), _count([14])),
    ("a fractional duration", _set("duration_mth", [11], 6.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [11]"),
    ("a blank duration", _set("duration_mth", [27], NAN),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [27]"),
    ("a text duration", _set("duration_mth", [13], "x30"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [13]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [11], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11, 13]"),
    ("issued beyond the horizon", _set("duration_mth", [27], -121), HORIZON_121),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "sex", "issue_age",
                     "premium", "np_share", "np_rider", "three_np", "annual_limit",
                     "visit_cap", "oop_decile", "clinic_share", "nhi_covered", "trend_mult",
                     "util_mult", "reld_on", "noclaim_on", "suspend_rate")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="KR-MED-9099")]),
     "{file}: point_id [11] appears more than once"),
    # Medical_KR_S reads each flag with bool(int(...)), which raises an unnamed ValueError
    # at a blank, reads 0.5 as off and 2 and -1 as on.
    ("a blank flag", _set("np_rider", [3], NAN), _flag("np_rider", [3])),
    ("a flag written yes", _set("three_np", [2], "yes"), _flag("three_np", [2])),
    ("a flag of 2", _set("nhi_covered", [1], 2), _flag("nhi_covered", [1])),
    ("a flag of 0.5", _set("reld_on", [10], 0.5), _flag("reld_on", [10])),
    ("a flag of -1", _set("noclaim_on", [4], -1), _flag("noclaim_on", [4])),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    # Medical_KR_S reads an issue age and a decile with int(), which truncates 40.5 to 40.
    ("a blank issue age", _set("issue_age", [1], NAN), _whole("issue_age", [1])),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     _whole("issue_age", [2])),
    ("a text issue age", _set("issue_age", [3], "x0"), _whole("issue_age", [3])),
    ("an issue age of 40.5", _set("issue_age", [1], 40.5), _whole("issue_age", [1])),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age or a decile of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("issue_age", [1], 1e19), _below("issue_age", [1])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53), _below("issue_age", [1])),
    ("a decile of 6.5", _set("oop_decile", [1], 6.5), _whole("oop_decile", [1])),
    ("a decile of 2**53", _set("oop_decile", [2], 2.0 ** 53), _below("oop_decile", [2])),
    # Medical_KR_S raises an unnamed KeyError at a decile the 본인부담상한제 lacks.
    ("a decile of 0", _set("oop_decile", [1], 0),
     "{file}: oop_decile must be from 1 to 10; it is not at point_id [1]"),
    ("a decile of 11", _set("oop_decile", [2], 11),
     "{file}: oop_decile must be from 1 to 10; it is not at point_id [2]"),
    *[(f"a premium {case}", _set("premium", [p], value),
       f"{{file}}: premium must be a number above 0; it is not at point_id [{p}]")
      for case, p, value in (("of 0", 1, 0.0), ("of -1", 2, -1.0), ("blank", 3, NAN),
                             ("infinite", 4, float("inf")), ("as text", 5, "11982 won"))],
    # The rider's share of the first-year premium: at 0 with the rider its premium would be
    # nothing, and without it the share would take the main contract's away (§6.4, *Caches
    # and bounds*).
    *[(f"a rider's share {case}", _set("np_share", [p], value),
       f"{{file}}: np_share must be a number above 0 and below 1 on a point holding the "
       f"rider; it is not at point_id [{p}]")
      for case, p, value in (("of 0 with the rider", 1, 0.0),
                             ("of 1 with the rider", 2, 1.0), ("of 1.5", 3, 1.5),
                             ("blank with the rider", 4, NAN))],
    ("a rider's share without the rider", _set("np_share", [5], 0.6),
     "{file}: np_share must be 0 on a point without the rider; it is not at point_id [5]"),
    ("a blank rider's share without the rider", _set("np_share", [5], NAN),
     "{file}: np_share must be 0 on a point without the rider; it is not at point_id [5]"),
    # The 표준약관's ceilings [S1 제5조], which Medical_KR_S accepts past, or at 0 or -1.
    ("an annual limit of 0", _set("annual_limit", [1], 0),
     _ceiling("annual_limit", "50,000,000", [1])),
    ("an annual limit one float past the ceiling",
     _set("annual_limit", [2], math.nextafter(50000000.0, math.inf)),
     _ceiling("annual_limit", "50,000,000", [2])),
    ("a blank annual limit", _set("annual_limit", [3], NAN),
     _ceiling("annual_limit", "50,000,000", [3])),
    ("a per-visit cap one float past the ceiling",
     _set("visit_cap", [4], math.nextafter(200000.0, math.inf)),
     _ceiling("visit_cap", "200,000", [4])),
    ("a per-visit cap of -1", _set("visit_cap", [5], -1),
     _ceiling("visit_cap", "200,000", [5])),
    ("a clinic share one float below 0",
     _set("clinic_share", [1], math.nextafter(0.0, -1.0)), _unit("clinic_share", [1])),
    ("a clinic share past 1", _set("clinic_share", [2], math.nextafter(1.0, 2.0)),
     _unit("clinic_share", [2])),
    # Past 1, Medical_KR_S's monthly 중지 rate has no real value, and its counts go complex
    # with every check True (§6.4, *Caps*).
    ("a suspension rate one float past 1",
     _set("suspend_rate", [9], math.nextafter(1.0, 2.0)), _unit("suspend_rate", [9])),
    ("a suspension rate one float below 0",
     _set("suspend_rate", [4], math.nextafter(0.0, -1.0)), _unit("suspend_rate", [4])),
    ("a blank suspension rate", _set("suspend_rate", [3], NAN), _unit("suspend_rate", [3])),
    ("an infinite trend multiplier", _set("trend_mult", [1], float("inf")),
     "{file}: trend_mult must be a finite number; it is not at point_id [1]"),
    # A blank trend multiplier reads as a re-rate of renewal_corridor while the claims go
    # NaN (§6.4, *Bound first in projection cells*).
    ("a blank trend multiplier", _set("trend_mult", [2], NAN),
     "{file}: trend_mult must be a finite number; it is not at point_id [2]"),
    ("a utilisation multiplier one float below 0",
     _set("util_mult", [1], math.nextafter(0.0, -1.0)),
     "{file}: util_mult must be a number, zero or more; it is not at point_id [1]"),
    ("an infinite utilisation multiplier", _set("util_mult", [2], float("inf")),
     "{file}: util_mult must be a number, zero or more; it is not at point_id [2]"),
    # A policy not yet in force has no year in force, and holds no opening state.
    ("a base on new business", _set("prem_ge_base_init", [1], 4792.8), _not_yet([1])),
    ("a band share on future business", _set("band_share_2_init", [27], 1.0),
     _not_yet([27])),
    ("a rated claim on new business", _set("claims_np_rated_init", [5], 0.0),
     _not_yet([5])),
    ("an office premium on future business", _set("prem_gross_mth_init", [28], 10300.0),
     _not_yet([28])),
    ("a base of 0", _set("prem_ge_base_init", [17], 0.0), _base_ge([17])),
    ("a blank base", _set("prem_ge_base_init", [13], NAN), _base_ge([13])),
    ("an infinite base", _set("prem_ge_base_init", [14], float("inf")), _base_ge([14])),
    ("a rider's base of 0 with the rider", _set("prem_np_base_init", [17], 0.0),
     _base_np([17])),
    ("a blank rider's base with the rider", _set("prem_np_base_init", [12], NAN),
     _base_np([12])),
    ("a rider's base without the rider", _set("prem_np_base_init", [22], 100.0),
     _base_np_off([22])),
    ("a blank rider's base without the rider", _set("prem_np_base_init", [22], NAN),
     _base_np_off([22])),
    *[(f"band {b}'s share one float below 0",
       _set(f"band_share_{b}_init", [17], math.nextafter(0.0, -1.0)), _bands([17]))
      for b in range(1, 6)],
    *[(f"band {b}'s share one float past 1",
       _set(f"band_share_{b}_init", [13], math.nextafter(1.0, 2.0)), _bands([13]))
      for b in range(1, 6)],
    ("a blank band share", _set("band_share_4_init", [14], NAN), _bands([14])),
    ("band shares summing past 1", _set("band_share_2_init", [17], 0.253988),
     _band_sum([17])),
    # The tolerance, 1e-12, pinned from the other side by the edges test, which reads a mix
    # off 1 by half of it.
    ("band shares off 1 by twice the tolerance",
     _set("band_share_2_init", [16], 0.252988 + 2e-12), _band_sum([16])),
    ("a year-1 mix off 2단계 mid-year", _then(_set("band_share_1_init", [11], 0.5),
                                            _set("band_share_2_init", [11], 0.5)),
     _year_one([11])),
    ("a year-1 mix off 2단계 at the first renewal",
     _then(_set("band_share_1_init", [12], 0.729012),
           _set("band_share_2_init", [12], 0.270988)),
     _year_one([12])),
    # Without the rider the rated claim is 0 in every year, so from the second year every
    # contract is in 1단계 and the 무사고 share, with the discount, band 1's square from the
    # third (M9's review, finding 1): the mix it found read, and the discount priced off it.
    ("a 2단계 share on a point without the rider",
     _then(_set("band_share_1_init", [22], 0.5), _set("band_share_2_init", [22], 0.5)),
     _unridden([22])),
    ("a 5단계 share one float above 0 without the rider",
     _set("band_share_5_init", [22], math.nextafter(0.0, 1.0)), _unridden([22])),
    ("a 무사고 share off band 1's square without the rider",
     _then(_UNRIDDEN_36, _set("noclaim_share_init", [22], 0.5)), _noclaim_square([22])),
    # The tolerance, pinned from the other side by the edges test, which reads a share off
    # the square by half of it.
    ("a 무사고 share off band 1's square by twice the tolerance",
     _then(_UNRIDDEN_36, _set("noclaim_share_init", [22], 1.0 - 2e-12)),
     _noclaim_square([22])),
    ("a 무사고 share one float past band 1's",
     _set("noclaim_share_init", [17], math.nextafter(0.729012, 1.0)), _noclaim([17])),
    ("a 무사고 share one float below 0",
     _set("noclaim_share_init", [13], math.nextafter(0.0, -1.0)), _noclaim([13])),
    ("a blank 무사고 share", _set("noclaim_share_init", [15], NAN), _noclaim([15])),
    ("a 무사고 share without the discount", _set("noclaim_share_init", [21], 0.1),
     _noclaim_off([21])),
    ("a 무사고 share before the third policy year",
     _then(_set("noclaim_on", [22], 1), _set("noclaim_share_init", [22], 0.1)),
     _noclaim_off([22])),
    ("no rated claim on an anniversary", _set("claims_np_rated_init", [14], NAN),
     _rated([14])),
    ("a rated claim one float below 0",
     _set("claims_np_rated_init", [16], math.nextafter(0.0, -1.0)), _rated([16])),
    ("an infinite rated claim", _set("claims_np_rated_init", [24], float("inf")),
     _rated([24])),
    ("a rated claim without the rider", _set("claims_np_rated_init", [22], 100.0),
     _rated_off([22])),
    ("a rated claim mid-year", _set("claims_np_rated_init", [17], 60000.0),
     _rated_blank([17])),
    ("no office premium mid-year", _set("prem_gross_mth_init", [17], NAN), _gross([17])),
    # The year under way's premiums are its office premium times the count: at 0 the year
    # would collect nothing.
    ("an office premium of 0", _set("prem_gross_mth_init", [13], 0.0), _gross([13])),
    ("an infinite office premium", _set("prem_gross_mth_init", [18], float("inf")),
     _gross([18])),
    ("a text office premium", _set("prem_gross_mth_init", [19], "15902 won"),
     _gross([19])),
    ("an office premium on an anniversary", _set("prem_gross_mth_init", [16], 18000.0),
     _gross_blank([16])),
    # Data's rules are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    # M12*): each case below breaks two rules, one in each stretch of the list, and is named
    # by the first, as the docstring of Data.model_point_table numbers them.
    ("a repeated point_id whose copy counts below 0 (rules 2, 3)",
     lambda t: pd.concat([t, t.loc[[11]].assign(
         policy_id="KR-MED-9099", policy_count=-1.0)]),
     "{file}: point_id [11] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [15], -1.0), _set("duration_mth", [15], 47.5)),
     _count([15])),
    ("a fractional duration beyond the horizon (rules 4, 5)",
     _set("duration_mth", [27], -121.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [27]"),
    ("issued beyond the horizon with a flag of 2 (rules 5, 6)",
     _then(_set("duration_mth", [27], -121), _set("np_rider", [27], 2)), HORIZON_121),
    ("a flag of 2 and an unknown sex (rules 6, 7)",
     _then(_set("np_rider", [9], 2), _set("sex", [9], "X")), _flag("np_rider", [9])),
    ("an unknown sex and an infinite issue age (rules 7, 8)",
     _then(_set("sex", [8], "X"), _set("issue_age", [8], float("inf"))),
     "{file}: sex must be M or F; it is not at point_id [8]"),
    ("a blank issue age and a decile of 0 (rules 8, 9)",
     _then(_set("issue_age", [2], NAN), _set("oop_decile", [2], 0)),
     _whole("issue_age", [2])),
    ("a decile of 11 and a premium of 0 (rules 9, 10)",
     _then(_set("oop_decile", [3], 11), _set("premium", [3], 0.0)),
     "{file}: oop_decile must be from 1 to 10; it is not at point_id [3]"),
    ("a premium of 0 and a rider's share of 0 (rules 10, 11)",
     _then(_set("premium", [4], 0.0), _set("np_share", [4], 0.0)),
     "{file}: premium must be a number above 0; it is not at point_id [4]"),
    ("a rider's share of 1.5 and an annual limit of 0 (rules 11, 12)",
     _then(_set("np_share", [6], 1.5), _set("annual_limit", [6], 0)),
     "{file}: np_share must be a number above 0 and below 1 on a point holding the rider; "
     "it is not at point_id [6]"),
    ("a per-visit cap of 0 and a clinic share of 2 (rules 12, 13)",
     _then(_set("visit_cap", [7], 0), _set("clinic_share", [7], 2.0)),
     _ceiling("visit_cap", "200,000", [7])),
    ("a negative suspension rate and utilisation multiplier (rules 13, 14)",
     _then(_set("suspend_rate", [9], -0.1), _set("util_mult", [9], -1.0)),
     _unit("suspend_rate", [9])),
    ("a blank trend multiplier and a state on new business (rules 14, 15)",
     _then(_set("trend_mult", [1], NAN), _set("prem_ge_base_init", [1], 4792.8)),
     "{file}: trend_mult must be a finite number; it is not at point_id [1]"),
    ("a state on new business and a base of 0 in force (rules 15, 16)",
     _then(_set("noclaim_share_init", [2], 0.0), _set("prem_ge_base_init", [17], 0.0)),
     _not_yet([2])),
    ("a rider's base of 0 and a negative band share (rules 16, 17)",
     _then(_set("prem_np_base_init", [13], 0.0), _set("band_share_3_init", [13], -0.1)),
     _base_np([13])),
    ("a band share past 1 and a 무사고 share of 2 (rules 17, 18)",
     _then(_set("band_share_1_init", [17], 1.5), _set("noclaim_share_init", [17], 2.0)),
     _bands([17])),
    # Rule 17's refusal of a mix off 1단계 without the rider, and rule 18's of a 무사고 share
    # off band 1's square there, each the last of its rule: held after the refusals before
    # them in the rule, on a second row where the two cannot meet on one, and before the
    # next rule's first.
    ("a mix without the rider summing past 1 (rule 17's sum, then its rider's)",
     _set("band_share_2_init", [22], 0.5), _band_sum([22])),
    ("a year-1 mix off 2단계 and one without the rider off 1단계 (rule 17's first year, "
     "then its rider's)",
     _then(_set("band_share_1_init", [11], 0.5), _set("band_share_2_init", [11], 0.5),
           _set("band_share_1_init", [22], 0.5), _set("band_share_2_init", [22], 0.5)),
     _year_one([11])),
    ("a mix without the rider off 1단계 and a 무사고 share past band 1 (rules 17, 18)",
     _then(_set("band_share_1_init", [22], 0.5), _set("band_share_2_init", [22], 0.5),
           _set("noclaim_share_init", [22], 0.9)),
     _unridden([22])),
    ("a 무사고 share without the discount and one off band 1's square (rule 18's last two)",
     _then(_set("noclaim_share_init", [21], 0.1), _UNRIDDEN_36,
           _set("noclaim_share_init", [22], 0.5)),
     _noclaim_off([21])),
    ("a 무사고 share off band 1's square and no rated claim (rules 18, 19)",
     _then(_UNRIDDEN_36, _set("noclaim_share_init", [22], 0.5),
           _set("claims_np_rated_init", [22], NAN)),
     _noclaim_square([22])),
    ("a negative 무사고 share and no rated claim (rules 18, 19)",
     _then(_set("noclaim_share_init", [14], -0.1),
           _set("claims_np_rated_init", [14], NAN)),
     _noclaim([14])),
    ("a rated claim mid-year and no office premium (rules 19, 20)",
     _then(_set("claims_np_rated_init", [13], 60000.0),
           _set("prem_gross_mth_init", [13], NAN)),
     _rated_blank([13])),
]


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
    order, each breaking two rules and named by the first.
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message.format(file=files[case])))


# Each horizon the horizon test sets, as (horizon, what modelx does, the future points it
# refuses): None, the committed table read; or the refusal's kind, "later" the future
# points issued past it, "no future" every future point at 0, and "negative", "not finite"
# and "not whole" the horizon itself.  The committed future points are issued 13 and 120
# months on, points 27 and 28.
HORIZONS = [(120, None, []), (119, "later", [28]), (13, "later", [28]),
            (12, "later", [27, 28]), (0, "no future", [27, 28]), (-1, "negative", []),
            (119.0, "later", [28]), (-1.0, "negative", []),
            *[(value, "not finite", []) for value in (math.nan, math.inf, -math.inf)],
            *[(value, "not whole", []) for value in (12.5, -0.5)]]


def _horizon_refusal(horizon, kind, points):
    """What ``Data`` says of ``horizon``, a refusal of ``kind`` naming ``points``
    (:data:`HORIZONS`)."""
    if kind == "later":
        return (f"{TABLE}: duration_mth must be -{int(horizon)} or more, a policy issued "
                f"at most {int(horizon)} months after the valuation date; it is not at "
                f"point_id {points}")
    if kind == "no future":
        return (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                f"business; it is not at point_id {points}")
    if kind == "negative":
        return f"future_horizon_mth must be 0 months or more, not {int(horizon)}"
    if kind == "not finite":
        return (f"future_horizon_mth must be a finite number of months, not "
                f"{float(horizon)}")
    return f"future_horizon_mth must be a whole number of months, not {float(horizon)}"


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's future points are issued 13 and 120 months on.  They read at the
    shipped 120 months, the shortest horizon that admits both, and the later is refused at
    119 and at 13, the earlier with it at 12, each by name.  At 0 the model takes no future
    new business, D4's fallback for a product that cannot support it, and the message says
    so.  A negative horizon is itself refused, and so is one that is not a finite number, at
    NaN or plus infinity admitting any issue date and at minus infinity raising
    ``OverflowError`` from the message's ``int()``, as jplib's W1 probe found
    (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints it.  And one
    that is not a whole number of months is refused by name, printed as a float, before its
    sign is read: 12.5, which a compiled model would hold as 12, and -0.5, which it would
    hold as 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).  Setting the
    Reference clears the table, so each value is read afresh.
    """
    committed = _committed()
    assert [_label(committed, "future", 1, -13), _label(committed, "future", 10, -120)] == [
        27, 28]
    model = mx.read_model(_sec_inputs(tmp_path, committed), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        for horizon, kind, points in HORIZONS:
            model.Data.future_horizon_mth = horizon
            if kind is None:
                assert len(model.Data.model_point_table()) == len(committed), horizon
                continue
            _refused(model.Data.model_point_table, _horizon_refusal(horizon, kind, points))
    finally:
        model.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    With ``check=False`` the finished process is returned instead, whatever its exit code,
    for a test that expects the runner to fail.  The runner writes UTF-8 on every platform,
    as the harness's own runs do: a pipe on Windows takes the ANSI code page otherwise,
    which writes a refusal's Korean as backslash escapes no message test finds.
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


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point whose cover has ended has no frame, and ``proj_len()`` refuses it by name.

    The anchor cell in its last covered month is moved on to ``duration_mth`` 120, the
    month its cover ends.  That is a rule of the product, not of the table: it needs the
    frame the point's own columns and the References give, read where the frame is defined,
    so the table reads, and the point is refused on its first projection, rather than
    projecting nothing.  A loop over the block would meet the point only when it reached
    it, after projecting the points before it, so ``run_sec.py --block``, run beside the
    table, asks every point for its frame first: it fails naming the point, and prints
    nothing but its header before.  Policy month 120 is an anniversary, whose renewal
    would be month 0's event, so the row's office premium is blanked with the move, and its
    rated claim written, as ``Data`` asks.
    """
    moved = _label(_committed(), "derived", 1, 119)
    model = _read_edited(tmp_path, _then(
        _set("duration_mth", [moved], 120), _set("prem_gross_mth_init", [moved], NAN),
        _set("claims_np_rated_init", [moved], 70000.0)))
    message = (f"point_id {moved}: duration_mth 120 is at or past the end of cover, policy "
               f"month 120")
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


# What the contract does not issue, or the frame's References do not cover, refused by
# proj_len() as a point past its cover is, as (case, the table's edit, the References set,
# the point, the message, and the frame the point projects at the shipped References, or
# None).  Data reads an issue age as Medical_KR_S does, so each reads.  product-spec.md
# writes issue ages from 0 to 65 and cover to 100 [std] (3), and the compiled caches will be
# sized from them; each bound is refused just outside it here, and accepted at it in the
# edges test.  And each bound, moved past a committed twin, refuses it, which at the
# shipped bound projects its frame: the Reference is what refuses it.  Point 1 is the
# anchor cell, issued at 40; point 3 the youngest, issued at 0; point 4 the oldest, female
# 65.  The frame's References are refused unless whole and, for the cycles and the period,
# 1 or more, a domain chosen (§6.4, *Decided* 4), the cover age at or below its bound and
# above the issue age; and a cover age that ends a frame before a point in force refuses it
# as past its cover.  An annual limit or a per-visit cap off the 표준약관's ceilings is
# Data's, in MALFORMED.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _cover_age(point, value, bound):
    return (f"point_id {point}: max_cover_age, {value}, is above max_cover_age_max, "
            f"{bound}: a frame would outrun the contract's longest cover")


def _no_cover(point, value, age):
    return (f"point_id {point}: max_cover_age, {value}, is at or below the issue age, "
            f"{age}, which leaves no cover")


NOT_ISSUED = [
    ("an issue age of -1", _set("issue_age", [3], -1), {}, 3, _age_bounds(3, -1, 0, 65),
     None),
    ("an issue age of 66", _set("issue_age", [4], 66), {}, 4, _age_bounds(4, 66, 0, 65),
     None),
    ("an issue age below a bound raised to 1", None, {"issue_age_min": 1}, 3,
     _age_bounds(3, 0, 1, 65), 120),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 4,
     _age_bounds(4, 65, 0, 64), 120),
    ("a cover age past its bound", None, {"max_cover_age": 101.0}, 1,
     _cover_age(1, 101.0, 100), 120),
    ("a cover age past a bound lowered to 99", None, {"max_cover_age_max": 99}, 1,
     _cover_age(1, 100.0, 99), 120),
    ("a cover age at the issue age", None, {"max_cover_age": 65.0}, 4,
     _no_cover(4, 65.0, 65), 120),
    ("a cover age of 71.5", None, {"max_cover_age": 71.5}, 1,
     "point_id 1: max_cover_age must be a whole number of years, not 71.5", 120),
    ("a cover age ending the frame before a point in force", None,
     {"max_cover_age": 72.0}, 26,
     "point_id 26: duration_mth 100 is at or past the end of cover, policy month 84", 20),
    ("two and a half cycles", None, {"reentry_cycles": 2.5}, 1,
     "point_id 1: reentry_cycles must be a whole number, 1 or more, not 2.5", 120),
    ("no cycle", None, {"reentry_cycles": 0.0}, 1,
     "point_id 1: reentry_cycles must be a whole number, 1 or more, not 0.0", 120),
    ("a cycle of half a year", None, {"reentry_period": 0.5}, 1,
     "point_id 1: reentry_period must be a whole number of years, 1 or more, not 0.5", 120),
    # Each age bound written as a float too, which a message prints as an int either way:
    # a refusal printing a bound as set would print 1.0 here, and 1 above.  And each
    # computation parameter written as an int, which a message prints as the float a
    # compiled model holds.
    ("an issue age below a bound raised to 1, written as a float", None,
     {"issue_age_min": 1.0}, 3, _age_bounds(3, 0, 1, 65), 120),
    ("an issue age above a bound lowered to 64, written as a float", None,
     {"issue_age_max": 64.0}, 4, _age_bounds(4, 65, 0, 64), 120),
    ("a cover age past a bound lowered to 99, written as a float", None,
     {"max_cover_age_max": 99.0}, 1, _cover_age(1, 100.0, 99), 120),
    ("a cover age at the issue age, written as an int", None, {"max_cover_age": 65}, 4,
     _no_cover(4, 65.0, 65), 120),
    ("a cover age past its bound, written as an int", None, {"max_cover_age": 101}, 1,
     _cover_age(1, 101.0, 100), 120),
    ("no cycle, written as an int", None, {"reentry_cycles": 0}, 1,
     "point_id 1: reentry_cycles must be a whole number, 1 or more, not 0.0", 120),
    ("a negative period, written as an int", None, {"reentry_period": -5}, 1,
     "point_id 1: reentry_period must be a whole number of years, 1 or more, not -5.0",
     120),
    # proj_len()'s stretches are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the
    # review of M11*; M9's review, finding 5): each case below breaks two, one each side of
    # a boundary, and is named by the first.  A Reference not finite, on every point,
    # before the issue age; the issue age before the frame's References; those before a
    # point past its cover, point 26, S point 4 at 100, whose cover max_cover_age 72 ends
    # at policy month 84; and that before the other References' domains.
    ("an issue age of 66 under a renewal decline not a number (not finite, issue age)",
     _set("issue_age", [4], 66), {"renewal_decline_rate": math.nan}, 4,
     "point_id 4: renewal_decline_rate must be a finite number, not nan", None),
    ("an issue age of 66 under two and a half cycles (issue age, the frame's)",
     _set("issue_age", [4], 66), {"reentry_cycles": 2.5}, 4, _age_bounds(4, 66, 0, 65),
     None),
    ("two and a half cycles on a point past its cover (the frame's, past cover)", None,
     {"reentry_cycles": 2.5, "max_cover_age": 72.0}, 26,
     "point_id 26: reentry_cycles must be a whole number, 1 or more, not 2.5", 20),
    ("a point past its cover under a renewal decline of 1.5 (past cover, the domains)",
     None, {"max_cover_age": 72.0, "renewal_decline_rate": 1.5}, 26,
     "point_id 26: duration_mth 100 is at or past the end of cover, policy month 84", 20),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.4).

    ``Medical_KR_S`` enforces none of the product's bounds: issue age 95 projects 60
    months, and 100 and 101 an empty frame, every check True; ``reentry_cycles`` 20
    lengthens the frame to 720 months on the anchor without a word, and 2.5 cycles are
    truncated to 144 months; and ``max_cover_age`` below an issue age gives an empty frame
    (KRLIB-SEC-PLAN.md §6.4, *Caches and bounds*).  The contract does not write them, and
    the compiled model's caches will be sized from the contract: a cover of at most 100
    years from issue at 0, and policy years to 100.  So the frame refuses such a point,
    naming it, as it refuses a point past its cover, and every report with it
    (:data:`NOT_ISSUED`): each value just past a bound, and each bound moved past a
    committed twin, which projects at the shipped bound, on a model read afresh.  A bound
    off by one, or a refusal lost, lets a point through.  The table reads either way.  Each
    message is asserted whole, so that a bound printed as set, ``1.0`` where the message
    ends ``1``, fails, as a substring would not (JPLIB-SEC-PLAN.md §4).  The last cases
    hold the order of ``proj_len()``'s refusals, each breaking two, one each side of a
    boundary between the stretches its docstring lists, and named by the first.  Every
    Reference is set on a model just read, before its projection computes anything (K7).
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


# Each Reference the frame holds to a domain, at the edges of it, as (case, the Reference,
# its value, the points that read it, what the model does, and the refusal after the
# point's label, or None): "accepted", every such point projected and the twin of the S
# point that reads it S's in every cell; "refused", proj_len() refusing the Reference on
# every such point.  A rate or a share is one Reference with no factor, which Medical_KR_S
# leaves uncapped: the renewal decline past 1 takes more lives than are left, and below 0
# adds lives, with every check True; a 자기부담률 (retention) past 1 pays a negative claim; a
# probability or a share past 1 is no probability: 0 and 1 are in the range, the float next
# outside each is not.  An amount, a count, a sub-limit, a relativity or the corridor's
# half-width is refused below 0; the age loading at or below -1, at which a base premium
# would fall to nothing or below, a domain chosen; a band threshold out of the bands'
# order; the relativity's deferral unless a whole number of policy years, 1 or more, a
# domain chosen; and a cost trend that a point's trend_mult takes to -1 or below, at which
# that point's cost of care would fall to nothing (§6.4, *Caps*).  A value written as an
# int, which a compiled model will hold as a float, is refused in the same words: each
# Reference a refusal prints has a refused case written as an int (JPLIB-SEC-PLAN.md §4,
# *Settled by IncomeTerm's C step*), a band threshold too where the next one's refusal
# prints it, and each cost trend at the int -1, which every point's trend_mult, 1.0 or
# 4.5, takes to -1 or below, its message printing the point's own (_trend_each; the
# review of M10, finding 3).  NaN and the infinities are refused on every point, whether
# it reads the Reference or not (NONFINITE_DOMAINS).  The readers: "nhi" and "nonhi" the
# points inside and outside 국민건강보험, which read a 급여 retention of their own; "rider"
# the points holding the 비급여 rider, which read its room charge; "stressed" the points
# whose trend_mult, 4.5, takes the cost trend below -1; "all" every point.
def _rate(ref, value):
    return f"{ref} must be a number from 0 to 1, not {float(value)}"


def _amount(ref, value):
    return f"{ref} must be a number, 0 or more, not {float(value)}"


def _rates(ref, readers):
    return [(f"{ref} at {case}", ref, value, readers, outcome,
             None if outcome == "accepted" else _rate(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
                ("the int 2", 2, "refused"))]


def _amounts(ref, readers="all"):
    return [(f"{ref} at {case}", ref, value, readers, outcome,
             None if outcome == "accepted" else _amount(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 0", 0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the int -1", -1, "refused"))]


def _trend(ref, value, mult=4.5):
    return (f"{ref}, {float(value)}, times trend_mult, {mult}, is -1 or below, at which "
            f"the cost of care would fall to nothing")


def _trend_each(ref, value):
    """The refusal of the cost trend ``ref`` at ``value`` on each point, as a function of
    the table and the point's label: the message prints the point's own trend_mult."""
    return lambda table, label: _trend(ref, value, float(table.at[label, "trend_mult"]))


DOMAINS = [
    *_rates("renewal_decline_rate", "all"), *_rates("retain_rate_ge_base", "nhi"),
    *_rates("retain_rate_np_base", "nhi"), *_rates("retain_rate_nonhi", "nonhi"),
    *_rates("room_rate", "rider"), *_rates("physio_cont_prob", "all"),
    *_rates("inject_carve_share", "all"), *_rates("share_injury", "all"),
    *_rates("reld_disc_cap", "all"), *_rates("reld_exempt_share", "all"),
    *_rates("noclaim_disc", "all"),
    *_amounts("ded_clinic"), *_amounts("ded_hospital"), *_amounts("ded_np_out"),
    *_amounts("cap_inpatient_retain"), *_amounts("room_cap_day", "rider"),
    *_amounts("visit_limit_np"), *_amounts("act_limit_three"),
    *_amounts("physio_gate_acts"), *_amounts("limit_physio"), *_amounts("limit_inject"),
    *_amounts("limit_mri"), *_amounts("renewal_corridor"), *_amounts("reld_r2"),
    *_amounts("reld_r3"), *_amounts("reld_r4"), *_amounts("reld_r5"),
    *[(f"age_load at {case}", "age_load", value, "all", outcome,
       None if outcome == "accepted"
       else f"age_load must be a number above -1, not {float(value)}")
      for case, value, outcome in (("the float above -1", math.nextafter(-1.0, 0.0),
                                    "accepted"),
                                   ("0", 0.0, "accepted"), ("-1", -1.0, "refused"),
                                   ("the int -2", -2, "refused"))],
    *[(f"band_thr_3 at {case}", "band_thr_3", value, "all", outcome,
       None if outcome == "accepted"
       else f"band_thr_3 must be a number above 0, not {float(value)}")
      for case, value, outcome in (("the float above 0", math.nextafter(0.0, 1.0),
                                    "accepted"),
                                   ("0", 0.0, "refused"), ("the int -1", -1, "refused"))],
    ("band_thr_3 at the int 2000000, above band_thr_4", "band_thr_3", 2000000, "all",
     "refused", "band_thr_4, 1500000.0, must be at or above band_thr_3, 2000000.0"),
    *[(f"band_thr_4 at {case}", "band_thr_4", value, "all", outcome,
       None if outcome == "accepted"
       else f"band_thr_4, {float(value)}, must be at or above band_thr_3, 1000000.0")
      for case, value, outcome in (("band_thr_3", 1000000.0, "accepted"),
                                   ("the float below band_thr_3",
                                    math.nextafter(1000000.0, 0.0), "refused"),
                                   ("the int 0", 0, "refused"))],
    ("band_thr_4 at the int 3500000, above band_thr_5", "band_thr_4", 3500000, "all",
     "refused", "band_thr_5, 3000000.0, must be at or above band_thr_4, 3500000.0"),
    *[(f"band_thr_5 at {case}", "band_thr_5", value, "all", outcome,
       None if outcome == "accepted"
       else f"band_thr_5, {float(value)}, must be at or above band_thr_4, 1500000.0")
      for case, value, outcome in (("band_thr_4", 1500000.0, "accepted"),
                                   ("the float below band_thr_4",
                                    math.nextafter(1500000.0, 0.0), "refused"),
                                   ("the int 1000000", 1000000, "refused"))],
    *[(f"reld_start_year at {case}", "reld_start_year", value, "all", outcome,
       None if outcome == "accepted"
       else f"reld_start_year must be a whole number of policy years, 1 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("the int 2", 2, "accepted"),
                                   ("0", 0.0, "refused"), ("the int 0", 0, "refused"),
                                   ("4.5", 4.5, "refused"),
                                   ("the float past 4", math.nextafter(4.0, 5.0),
                                    "refused"))],
    # The cost trends against each point's trend_mult: at -0.2 every point's 비급여 cost
    # still grows by a factor above 0, 1 - 0.2 x 4.5 = 0.1 on the stressed cell; at -1 / 4.5
    # the stressed cell's factor is exactly 0 and it alone is refused, and at the float
    # above it, 2.2e-16, read; at -0.25 the stressed cell's falls to -0.125; and the 급여
    # trend the same at its edge and past it.  At the int -1 every point is refused, the
    # unstressed at -1 exactly.
    ("med_trend_np at -0.2", "med_trend_np", -0.2, "all", "accepted", None),
    ("med_trend_np at the float above -1 / 4.5", "med_trend_np",
     math.nextafter(-1.0 / 4.5, 0.0), "stressed", "accepted", None),
    ("med_trend_np at -1 / 4.5", "med_trend_np", -1.0 / 4.5, "stressed", "refused",
     _trend("med_trend_np", -1.0 / 4.5)),
    ("med_trend_np at -0.25", "med_trend_np", -0.25, "stressed", "refused",
     _trend("med_trend_np", -0.25)),
    ("med_trend_ge at -1 / 4.5", "med_trend_ge", -1.0 / 4.5, "stressed", "refused",
     _trend("med_trend_ge", -1.0 / 4.5)),
    ("med_trend_ge at -0.5", "med_trend_ge", -0.5, "stressed", "refused",
     _trend("med_trend_ge", -0.5)),
    ("med_trend_np at the int -1", "med_trend_np", -1, "all", "refused",
     _trend_each("med_trend_np", -1)),
    ("med_trend_ge at the int -1", "med_trend_ge", -1, "all", "refused",
     _trend_each("med_trend_ge", -1)),
]

# The S point whose twin each reader's value is compared on.
DOMAIN_TWIN = {"all": 1, "nhi": 1, "nonhi": 10, "rider": 1, "stressed": 10}



def _later_accepted(cases):
    """The accepted cases of ``cases`` but the first of each Reference."""
    seen, later = set(), set()
    for case, ref, _, _, outcome, _ in cases:
        if outcome == "accepted":
            if ref in seen:
                later.add(case)
            seen.add(ref)
    return frozenset(later)


# The default run asks every refusal and, of the values accepted, the first of each
# Reference (KR6): each takes a twin's comparison with S, which costs most.  The full grid
# asks the rest.
DOMAINS_FULL = _later_accepted(DOMAINS)


def _readers(table, readers):
    """The labels of ``table``'s points that read a Reference of ``readers``
    (:data:`DOMAINS`)."""
    if readers == "all":
        return list(table.index)
    if readers in ("nhi", "nonhi"):
        return [label for label in table.index
                if (table.at[label, "nhi_covered"] == 1) == (readers == "nhi")]
    if readers == "rider":
        return [label for label in table.index if table.at[label, "np_rider"] == 1]
    return [label for label in table.index if table.at[label, "trend_mult"] == 4.5]


@pytest.mark.parametrize(
    "case, ref, value, readers, outcome, message",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in DOMAINS_FULL else ())
     for c in DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, readers, outcome,
                                                   message):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.4, T5).

    Each is one Reference with no factor and no annual-rate cell, which ``Medical_KR_S``
    leaves unbounded: the renewal decline at 1.5 takes the count below 0 and at -0.5 above
    1, every check True; a retention past 1 pays a negative claim; a deductible, a cap or a
    sub-limit below 0 pays more than the loss; and a NaN in any of them reads as no bound
    (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*).  This model keeps S's formulas, and its
    frame refuses such a value on every point that reads it, naming the point and the
    Reference, the message whole; the float next outside an edge is refused, and so is a
    value written as an int, which the message prints as the float a compiled model holds
    (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*); NaN and the infinities are
    refused on every point (:data:`NONFINITE_DOMAINS`).  Inside it the frame refuses no
    such point, and the twin of S's point is S's in every cell.  A point that does not read
    the Reference takes whatever finite number it is.  The value is set in both models as
    each is read, before either computes anything, the form that runs compiled unchanged
    (K7).  By default every refusal and the first accepted edge of each Reference, and
    every value with the full grid.
    """
    sec = mx.read_model(model_path(SEC), name=_name("domain"))
    s = mx.read_model(model_path(TWIN), name=_name("domain_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        reads = _readers(table, readers)
        others = [label for label in table.index if label not in reads]
        assert reads and (others or readers == "all")
        if outcome == "refused":
            for label in reads:
                want = message(table, label) if callable(message) else message
                _refused_exactly(_point(sec, label).result_cf, f"point_id {label}: {want}")
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, DOMAIN_TWIN[readers])
            _sweep_s(s_proj)
            twin = _label(table, "twin", DOMAIN_TWIN[readers], 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        for label in others[:1]:
            assert _point(sec, label).proj_len() > 0
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


# The References every point reads, refused by name on every point, first in the frame, at
# each value read as another, a check vacuous at, or a refusal unformable at
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), as (case, the
# Reference, the value, the message after the point's label).  A contract bound, which only
# refusals read, not finite, at NaN bounding nothing and at an infinity bounding nothing or
# its refusal's int() raising OverflowError, or not a whole number; a tolerance not finite,
# at infinity passing every check and at NaN or minus infinity failing each; the frame's
# References, whose int() would raise unnamed; and every other Reference the projection
# reads but the four expense and commission rates, not finite, on every point, its range
# refused on the points that read it (DOMAINS): a NaN cap, deductible, limit or counter
# bounding nothing and an infinite one bounding nothing either, a NaN trend read by the
# corridor's clamp as a re-rate of renewal_corridor, a NaN threshold putting every claimant
# in band 5 and a NaN deferral keeping the relativity off (§6.4, *S's own defects met*).
# Data's horizon and its tolerances not finite are Data's, in their own tests.
_BOUNDS = ("issue_age_min", "issue_age_max", "max_cover_age_max")
_TOLERANCES = ("roll_fwd_tol", "cash_tol", "shape_tol")
_FINITE = ("reentry_cycles", "reentry_period", "max_cover_age", "renewal_decline_rate",
           "retain_rate_ge_base", "retain_rate_np_base", "retain_rate_nonhi", "ded_clinic",
           "ded_hospital", "ded_np_out", "cap_inpatient_retain", "room_rate",
           "room_cap_day", "visit_limit_np", "act_limit_three", "physio_gate_acts",
           "physio_cont_prob", "limit_physio", "limit_inject", "limit_mri",
           "inject_carve_share", "share_injury", "med_trend_ge", "med_trend_np",
           "age_load", "renewal_corridor", "band_thr_3", "band_thr_4", "band_thr_5",
           "reld_r2", "reld_r3", "reld_r4", "reld_r5", "reld_disc_cap", "reld_start_year",
           "reld_exempt_share", "noclaim_disc")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_TOLERANCES, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip(_BOUNDS, (0.5, 64.5, 99.5))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing, each tolerance
# at infinity, the value at which it would be vacuous, and the rest at NaN, which only the
# points reading them would otherwise refuse.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity",
    "max_cover_age_max at minus infinity",
    *[f"{ref} at infinity" for ref in _TOLERANCES], *[f"{ref} at NaN" for ref in _FINITE],
    "issue_age_min at 0.5"})

# The checks, each refused under a tolerance the frame refuses, and each reading
# proj_len() first.
CHECK_CELLS = ("check_pols_roll_fwd", "check_net_cf", "check_claim_shape",
               "check_band_shares", "check_relativity_neutral", "check_renewal_corridor",
               "check_annual_limits", "check_indemnity", "check_oop_ceiling",
               "check_expense_split")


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
    (:data:`NONFINITE_DOMAINS`), whether the point reads the Reference or not: the points
    outside 국민건강보험 the 급여 retention inside it, the points without the rider its
    room charge.  Under a tolerance each of the ten checks of every point is refused with
    the same message, each reading ``proj_len()`` first, so that no check answers on a
    point whose reports are refused.  By default each Reference at one value
    (:data:`NONFINITE_CORE`), and every value with the full grid.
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


# The values of the References every point reads that no point refuses, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): NaN and
# the infinities of the commission rate, the maintenance and claim expense rates and the
# published aggregate they are a split of (JPLIB-SEC-PLAN.md §4).  Each fails a check on
# every committed point, the expense split's, which reads all four, and, but for the
# aggregate, the cash flow statement's too: a NaN or an infinity times a premium or a claim,
# or an infinity less itself, is NaN in the statement's residual.  No cap, floor or switch
# reads any of them as another value.  The default run asks each Reference at NaN, and the
# full grid at both infinities too (KR6).
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, ())
    for ref in ("comm_rate", "expense_maint_rate", "expense_claim_rate",
                "expense_total_rate")
    for name, value in _VALUES]

# The checks in the order the held test asks them, the expense split's first, which every
# value above reaches, so that a point stops at its first failing check.
CHECKS_FIRST_SPLIT = ("check_expense_split", *(c for c in CHECK_CELLS
                                               if c != "check_expense_split"))


@pytest.fixture(scope="module")
def held_model():
    """Medical_KR_SEC read once for :data:`HELD_NONFINITE`, each case setting its Reference
    and restoring the shipped value after it, modelx clearing every value as each is set."""
    model = mx.read_model(model_path(SEC), name=_name("held"))
    try:
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*c, id=c[0], marks=() if c[0].endswith(" NaN") else FULL_ONLY)
     for c in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        held_model, sec_model, case, ref, value, unchanged):
    """Each value of a Reference that no point refuses fails a check, or changes no number,
    on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
    Term's pool*).

    A Reference is held alike on every point: where any point refuses a value every point
    refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses must show where it
    reaches a number.  On the model read once, each value of :data:`HELD_NONFINITE` is
    set; on each committed point some check is the bool False, the expense split's asked
    first (:data:`CHECKS_FIRST_SPLIT`), or else every check is True and ``result_cf`` and
    ``result_pols`` are the shipped model's, bit for bit, on the points the case names and
    no other.  So a value read silently as a number on a point, a check made vacuous, or a
    refusal of it on some points alone fails here.  The cash flow statement's check is
    False too, but for the aggregate's, which no flow reads.  The shipped value is then
    restored.  The default run asks each Reference at NaN, and the full grid at both
    infinities too.
    """
    model = held_model
    shipped = getattr(model.Projection, ref)
    setattr(model.Projection, ref, value)
    try:
        left = []
        for label in _committed().index:
            p = _point(model, label)
            if all(p.cells[check]() is True for check in CHECKS_FIRST_SPLIT):
                q = _point(sec_model, label)
                for report in ("result_cf", "result_pols"):
                    assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                            atol=0) == [], (case, label, report)
                left.append(label)
            else:
                assert p.check_net_cf() is (ref == "expense_total_rate"), (case, label)
            del p
        assert left == list(unchanged), (case, left)
    finally:
        setattr(model.Projection, ref, shipped)
        _release_all(model)


def _interface_edges():
    """The edit of the committed table that the edges test reads, and its rows' labels:
    ``(edit, labels)``, ``labels`` naming ``"last"``, the anchor in its last covered month
    at a count of 0, ``"year_6"``, ``"first"``, its first month, and ``"future"``, issued at
    the horizon, and under ``"edited"`` every row an edge of a range moves
    (:func:`test_the_edges_of_the_in_force_interface_are_accepted`)."""
    committed = _committed()
    last = _label(committed, "derived", 1, 119)
    year_6 = _label(committed, "derived", 1, 65)
    first = _label(committed, "derived", 1, 6)
    future = _label(committed, "future", 1, -13)
    year_3 = _label(committed, "derived", 1, 30)
    renewal = _label(committed, "derived", 1, 36)
    sixty = _label(committed, "derived", 1, 60)
    edges = {
        year_6: _then(*[_set(f"band_share_{b}_init", [year_6], 1.0 if b == 1 else 0.0)
                        for b in range(1, 6)]),
        year_3: _set("noclaim_share_init", [year_3], 0.729012),
        sixty: _set("band_share_2_init", [sixty], 0.252988 + 5e-13),
        renewal: _set("claims_np_rated_init", [renewal], 0.0),
        22: _then(_UNRIDDEN_36, _set("noclaim_share_init", [22], 1.0 - 5e-13)),
        1: _set("np_share", [1], 1e-300),
        2: _set("np_share", [2], math.nextafter(1.0, 0.0)),
        5: _set("clinic_share", [5], 0.0),
        6: _set("clinic_share", [6], 1.0),
        9: _set("suspend_rate", [9], 1.0),
        7: _set("util_mult", [7], 0.0),
        8: _set("trend_mult", [8], -4.0),
    }

    def edit(table):
        for each in edges.values():
            table = each(table)
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        return _set("duration_mth", [first], 1.0)(table)

    return edit, {"last": last, "year_6": year_6, "first": first, "future": future,
                  "edited": tuple(edges)}


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each range's edge are read.

    A count of 0 is a point that projects zeros, here in the last month of cover; ``65.0``
    is a whole number of months, read back as the int the policy clock counts in; a policy
    issued 120 months after the valuation date, the shipped ``future_horizon_mth``, is the
    last one the table admits.  A row valued in its first month, 1, holds the ledger of a
    year under way, its first, every contract at 2단계, the bases the issue split and the
    office premium the first year's.  Each range's edge is read too, as one float past it
    is refused (:data:`MALFORMED`; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*): a
    band mix all in 1단계, its other four shares 0; a 무사고 share equal to band 1's; a
    mix off 1 by half its tolerance; a rated claim of 0, a year closed without one; on the
    point without the rider valued in its third year with the 무사고 할인, its band mix all
    in 1단계, a 무사고 share off band 1's square by half the tolerance, its renewal at
    ``t = 0`` pricing the next year's at 1, the square; a rider's share of 1e-300, a
    premium of its own still a normal float, and one float below 1; a clinic share of 0 and
    of 1; a suspension rate of 1, every policy suspended in its first month; a utilisation
    multiplier of 0, the truncation's empty branch; and a trend multiplier of -4, the
    corridor's lower clip.  Each such point projects, every check True.  And each bound of
    the contract at its edge projects: an issue age of 0 and of 65, and the 표준약관's
    ceilings, an annual limit of 50,000,000 won and a per-visit cap of 200,000 won, the
    shipped points'.
    """
    edit, edges = _interface_edges()
    last, year_6, first, future = (edges[name] for name in ("last", "year_6", "first",
                                                             "future"))
    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, 15)
        assert p.duration_mth(0) == 47 and type(p.duration_mth(0)) is int
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 240, 1.0)
        one = _point(model, first)
        assert (one.duration_mth_init(), one.proj_len(), one.prem_gross_held(1)) == (
            1, 119, True)
        assert one.premiums(0) == pytest.approx(11982.0 * one.pols_if(0), rel=1e-15)
        assert frame_mismatches(_point(sec_model, 15).result_cf(), p.result_cf(),
                                rtol=0, atol=0) == []
        assert _point(model, year_6).band_share(6, 1) == 1.0
        unridden = _point(model, 22)
        assert (unridden.entry_year(), unridden.noclaim_share(3)) == (4, 1.0 - 5e-13)
        assert unridden.noclaim_share(4) == 1.0 == unridden.band_share(4, 1)
        assert _point(model, 7).oop_trunc(1) == 1.0 == _point(model, 7).band_share(2, 1)
        assert _point(model, 8).basis_incr_np(2) == -0.25
        for label in (*edges["edited"], 3, 4, 10, one.point_id()):
            q = _point(model, label)
            assert np.isfinite(q.result_cf().to_numpy(dtype=float)).all(), label
            failed = [c for c in CHECK_CELLS if q.cells[c]() is not True]
            assert not failed, (label, failed)
        for point, months in ((3, 120), (4, 120)):
            assert len(_point(model, point).result_cf()) == months, point
        del p, late, one, q, unridden
    finally:
        _release_all(model)
        model.close()


def test_the_data_tolerances_are_finite_numbers(tmp_path):
    """``Data.band_share_tol`` and ``Data.sev_prob_tol`` are each refused unless a finite
    number (T5; JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).

    Each holds a sum to 1, the band mix of a point in force and each severity stream's
    probabilities: at infinity no sum could fail its rule, and at NaN or minus infinity
    every sum would, each then named as off 1.  So each value not finite is refused by name,
    before the sums are compared, by the cell that reads it, and every point reads it
    alike.  Each tolerance is pinned from both sides as well: a sum off 1 by twice it is
    refused (:data:`MALFORMED`, :data:`UNREADABLE`), and one off by half of it read (the
    edges tests).  Restored, each reads the shipped tables again.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("tolerances"))
    try:
        for ref, cell in (("band_share_tol", "model_point_table"),
                          ("sev_prob_tol", "sev_table")):
            assert getattr(model.Data, ref) == 1e-12
            for _, value in _VALUES:
                setattr(model.Data, ref, value)
                _refused(model.Data.cells[cell],
                         f"{ref} must be a finite number, not {float(value)}")
            setattr(model.Data, ref, 1e-12)
            model.Data.cells[cell]()
        assert _point(model, 1).check_claim_shape()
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
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds M at ages 0 to 110 on lines 2 to 112, then F on lines 113 to 223, so age a of M is
# on line a + 2 and of F on line a + 113; lapse_table.csv policy years 1 to 10 on lines 2 to
# 11; utilisation_table.csv the bands 0 to 85 of M on lines 2 to 19 and of F on 20 to 37, so
# band b of M is on line b / 5 + 2 and of F on b / 5 + 20; severity_table.csv the streams
# ge_in on lines 2 to 6, ge_out 7 to 11, np_in 12 to 15, np_room 16 to 18, np_out 19 to 23,
# physio 24 to 27, inject 28 to 31 and mri 32 to 34, each point k of a stream on its first
# line + k - 1; claim_shape_table.csv buckets 0 to 9 on lines 2 to 11; and
# oop_ceiling_table.csv deciles 1 to 10 on lines 2 to 11.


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


def _band(sex, start):
    return lambda t: (t["sex"] == sex) & (t["age_start"] == start)


def _sev(stream, point):
    return lambda t: (t["stream"] == stream) & (t["point"] == point)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
COST = f"{SEV}: cost must be a number, zero or more; it is not on line "
PROB = f"{SEV}: prob must be a number from 0 to 1; it is not on line "
AMOUNT = f"{SHAPE}: claim_amount must be a number, zero or more; it is not on line "
SHARE = f"{SHAPE}: share must be a number from 0 to 1; it is not on line "
CEILING = f"{OOP}: ceiling must be a number above 0; it is not on line "
STREAMS = (f"{SEV}: the streams must be ge_in, ge_out, np_in, np_room, np_out, physio, "
           f"inject, mri, each on a line; ")
DECILES = f"{OOP}: the deciles must be 1 to 10, one row each; "
YEARS = (f"{LAPSE}: the policy years must run from 1 to 10, the table's last, one row a "
         f"year; ")
BANDS = (f"{UTIL}: each sex must hold the bands 0, 5, 10, ... to 85, the table's last, one "
         f"row a band; ")


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 0 to 110, the table's first and "
            f"last, one row an age, none below 0; " + "; ".join(faults))


def _util(column, line):
    return f"{UTIL}: {column} must be a number, zero or more; it is not on line [{line}]"


# A ge_out stream whose probabilities sum to 0.95 (§6.4, *S's own defects met*: +16.3% on
# point 1, every check passing), the sum written as the check finds it.
GE_OUT_95 = sum([0.25, 0.30, 0.25, 0.12, 0.03])

# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point, but the 본인부담상한제's, which only points
# inside 국민건강보험 read, each Data cell checking its whole table.  A value no point reads
# is refused too: the female rate at 100, past every point's cover, and the utilisation
# rows of the last band.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", NAN, _mort("M", 50)),
     "mort_age_first", RATE + "[52]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[37]", 1),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _mort("F", 100)),
     "mort_age_first", RATE + "[213]", 1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[153]", 1),
    # Past 1, Medical_KR_S's monthly rate 1 - (1 - q)^(1/12) has no real value, and its
    # counts go complex with every check True (§6.4, *Caps*): q = 1.2 at M 41.
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.2, _mort("M", 41)),
     "mort_age_first", RATE + "[43]", 1),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 60)),
     "mort_age_first", RATE + "[62]", 1),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _mort("F", 40)),
     "mort_age_first", RATE + "[153]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", NAN, _mort("M", 19)),
        _written("mort_rate", NAN, _mort("F", 19))),
     "mort_age_first", RATE + "[21, 132]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [37]", 1),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole, at the
    # bound itself.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [37]", 1),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 110)),
     "mort_age_first",
     f"{MORT}: the ages of each sex must run from 0 to 1000000000000000, the table's "
     f"first and last, one row an age, none below 0; no line holds sex M, ages 110 to "
     f"999999999999999; no line holds sex F, ages 111 to 1000000000000000", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 19)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [132]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 20)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [133]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [153, 224]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F, ages 0 to 110"), 1),
    ("a sex shorter", MORT, _dropped(_mort("F", 110)), "mort_age_first",
     _ages_apart("no line holds sex F, age 110"), 1),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 0)), "mort_age_first",
     _ages_apart("age -1, below 0, is on lines [2]", "no line holds sex M, age 0"), 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", NAN, _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]", 1),
    # A lapse rate of 1.2 in year 2 makes the counts complex, every check True (§6.4).
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.2, _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", math.nextafter(1.0, 2.0), _key_is("policy_year", 10)),
     "lapse_last_year", LAPSE_RATE + "[11]", 1),
    ("a lapse rate one float below 0", LAPSE,
     _written("lapse_rate", math.nextafter(0.0, -1.0), _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("an infinite lapse rate", LAPSE,
     _written("lapse_rate", math.inf, _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _key_is("policy_year", 4)),
     "lapse_last_year", LAPSE_RATE + "[5]", 1),
    ("a policy year not whole", LAPSE,
     _written("policy_year", 2.5, _key_is("policy_year", 2)), "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]", 1),
    ("a policy year of 2**53", LAPSE,
     _written("policy_year", 2.0 ** 53, _key_is("policy_year", 2)), "lapse_last_year",
     f"{LAPSE}: policy_year must be below 2**53 in size; it is not on line [3]", 1),
    # A gap reads as pandas' KeyError only where a projection reaches it (§6.4).
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 5)),
     "lapse_last_year", YEARS + "no line holds policy year 5", 1),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 3)), "lapse_last_year",
     YEARS + "policy_year 3 repeats on lines [4, 12]", 1),
    ("a policy year 0", LAPSE, _written("policy_year", 0, _key_is("policy_year", 1)),
     "lapse_last_year",
     YEARS + "policy_year 0, below 1, is on lines [2]; no line holds policy year 1", 1),
    ("an unknown sex in the utilisation table", UTIL, _written("sex", "X", _band("F", 0)),
     "util_band_last", f"{UTIL}: sex must be M or F; it is not on line [20]", 1),
    ("a band start not whole", UTIL, _written("age_start", 40.5, _band("M", 40)),
     "util_band_last", f"{UTIL}: age_start must be a whole number; it is not on line [10]",
     1),
    ("a band start of 2**53", UTIL, _written("age_start", 2.0 ** 53, _band("M", 40)),
     "util_band_last",
     f"{UTIL}: age_start must be below 2**53 in size; it is not on line [10]", 1),
    ("a band start off a band's edge", UTIL, _written("age_start", 42, _band("M", 40)),
     "util_band_last",
     BANDS + "age_start 42, not a band's edge 0, 5, 10, ..., is on lines [10]; no line "
     "holds sex M, age_start 40", 1),
    ("a band twice", UTIL, _repeated(_band("F", 30)), "util_band_last",
     BANDS + "sex F, age_start 30 repeats on lines [26, 38]", 1),
    ("a band missing", UTIL, _dropped(_band("M", 85)), "util_band_last",
     BANDS + "no line holds sex M, age_start 85", 1),
    ("bands missing", UTIL, _dropped(lambda t: (t["sex"] == "F")
                                     & t["age_start"].isin((20, 25, 30, 50))),
     "util_band_last",
     BANDS + "no line holds sex F, age_start 20 to 30; no line holds sex F, age_start 50",
     1),
    # A band far past the rest is named at once, each span a sex lacks found from the
    # bands it holds rather than counted out over the table's extent, which at 10**15
    # would exhaust memory naming nothing (the review of M10, finding 6); and the last
    # band's edge below 2**53.
    ("a band far past the table", UTIL, _written("age_start", 10 ** 15, _band("M", 85)),
     "util_band_last",
     f"{UTIL}: each sex must hold the bands 0, 5, 10, ... to 1000000000000000, the "
     f"table's last, one row a band; no line holds sex M, age_start 85 to "
     f"999999999999995; no line holds sex F, age_start 90 to 1000000000000000", 1),
    ("a band just below 2**53", UTIL, _written("age_start", 2 ** 53 - 2, _band("M", 85)),
     "util_band_last",
     f"{UTIL}: each sex must hold the bands 0, 5, 10, ... to {2 ** 53 - 2}, the table's "
     f"last, one row a band; no line holds sex M, age_start 85 to {2 ** 53 - 7}; no line "
     f"holds sex F, age_start 90 to {2 ** 53 - 2}", 1),
    ("an admission rate one float below 0", UTIL,
     _written("adm_rate", math.nextafter(0.0, -1.0), _band("M", 40)),
     "util_band_last", _util("adm_rate", 10), 1),
    ("a blank length of stay", UTIL, _written("los_days", NAN, _band("F", 50)),
     "util_band_last", _util("los_days", 30), 1),
    ("an infinite visit rate", UTIL, _written("visit_rate_np", math.inf, _band("M", 0)),
     "util_band_last", _util("visit_rate_np", 2), 1),
    ("a text act rate", UTIL, _written("act_rate_mri", "often", _band("F", 85)),
     "util_band_last", _util("act_rate_mri", 37), 1),
    ("an unknown stream", SEV, _written("stream", "np_mid", _sev("np_out", 3)),
     "sev_table", STREAMS + "lines [21] name no stream", 1),
    ("a stream missing", SEV, _dropped(lambda t: t["stream"] == "mri"), "sev_table",
     STREAMS + "no line holds stream ['mri']", 1),
    ("a severity point not whole", SEV, _written("point", 2.5, _sev("ge_in", 2)),
     "sev_table",
     f"{SEV}: point must be a whole number, 1 or more; it is not on line [3]", 1),
    ("a severity point of 0", SEV, _written("point", 0, _sev("ge_in", 1)), "sev_table",
     f"{SEV}: point must be a whole number, 1 or more; it is not on line [2]", 1),
    ("a severity point of 2**53", SEV, _written("point", 2.0 ** 53, _sev("ge_in", 2)),
     "sev_table", f"{SEV}: point must be below 2**53 in size; it is not on line [3]", 1),
    ("a severity point twice", SEV, _repeated(_sev("ge_out", 3)), "sev_table",
     f"{SEV}: each stream and point must have one row; stream ge_out, point 3 is on lines "
     f"[9, 35]", 1),
    # A negative severity cost passes every check in Medical_KR_S, +32.6% on point 1.
    ("a negative severity cost", SEV, _written("cost", -1.0, _sev("np_in", 1)),
     "sev_table", COST + "[12]", 1),
    ("a severity cost one float below 0", SEV,
     _written("cost", math.nextafter(0.0, -1.0), _sev("ge_in", 2)), "sev_table",
     COST + "[3]", 1),
    ("an infinite severity cost", SEV, _written("cost", math.inf, _sev("mri", 3)),
     "sev_table", COST + "[34]", 1),
    ("a blank probability", SEV, _written("prob", NAN, _sev("physio", 2)), "sev_table",
     PROB + "[25]", 1),
    ("a probability one float past 1", SEV,
     _written("prob", math.nextafter(1.0, 2.0), _sev("inject", 1)), "sev_table",
     PROB + "[28]", 1),
    ("a probability one float below 0", SEV,
     _written("prob", math.nextafter(0.0, -1.0), _sev("np_room", 2)), "sev_table",
     PROB + "[17]", 1),
    ("a stream summing to 0.95", SEV, _written("prob", 0.25, _sev("ge_out", 1)),
     "sev_table",
     f"{SEV}: each stream's prob must sum to 1 within sev_prob_tol, 1e-12; stream ge_out "
     f"sums to {GE_OUT_95!r} on lines [7, 8, 9, 10, 11]", 1),
    ("a bucket not whole", SHAPE, _written("bucket", 3.5, _key_is("bucket", 3)),
     "shape_table", f"{SHAPE}: bucket must be a whole number; it is not on line [5]", 1),
    ("a bucket of 2**53", SHAPE, _written("bucket", 2.0 ** 53, _key_is("bucket", 3)),
     "shape_table", f"{SHAPE}: bucket must be below 2**53 in size; it is not on line [5]",
     1),
    ("a bucket twice", SHAPE, _repeated(_key_is("bucket", 4)), "shape_table",
     f"{SHAPE}: each bucket must have one row; bucket 4 is on lines [6, 12]", 1),
    # A negative amount would sit in 1단계 as no claim at all.
    ("a claim amount one float below 0", SHAPE,
     _written("claim_amount", math.nextafter(0.0, -1.0), _key_is("bucket", 7)),
     "shape_table", AMOUNT + "[9]", 1),
    ("an infinite claim amount", SHAPE,
     _written("claim_amount", math.inf, _key_is("bucket", 9)), "shape_table",
     AMOUNT + "[11]", 1),
    ("a share one float past 1", SHAPE,
     _written("share", math.nextafter(1.0, 2.0), _key_is("bucket", 0)), "shape_table",
     SHARE + "[2]", 1),
    ("a share one float below 0", SHAPE,
     _written("share", math.nextafter(0.0, -1.0), _key_is("bucket", 5)),
     "shape_table", SHARE + "[7]", 1),
    ("a blank share", SHAPE, _written("share", NAN, _key_is("bucket", 8)), "shape_table",
     SHARE + "[10]", 1),
    ("a decile not whole", OOP, _written("decile", 3.5, _key_is("decile", 3)),
     "oop_ceilings", f"{OOP}: decile must be a whole number; it is not on line [4]", 1),
    ("a decile of 2**53", OOP, _written("decile", 2.0 ** 53, _key_is("decile", 3)),
     "oop_ceilings", f"{OOP}: decile must be below 2**53 in size; it is not on line [4]",
     1),
    ("a decile of 11", OOP, _written("decile", 11, _key_is("decile", 10)), "oop_ceilings",
     DECILES + "decile 11, outside 1 to 10, is on lines [11]; no line holds decile 10", 1),
    ("a decile twice", OOP, _repeated(_key_is("decile", 5)), "oop_ceilings",
     DECILES + "decile 5 repeats on lines [6, 12]", 1),
    # A decile the table lacks raises an unnamed KeyError in Medical_KR_S.
    ("a decile missing", OOP, _dropped(_key_is("decile", 6)), "oop_ceilings",
     DECILES + "no line holds decile 6", 1),
    # A negative 본인부담상한액 truncates the 급여 claim below nothing, every check passing
    # (§6.4: -33.7% on point 8).
    ("a ceiling of 0", OOP, _written("ceiling", 0, _key_is("decile", 1)), "oop_ceilings",
     CEILING + "[2]", 1),
    ("a negative ceiling", OOP, _written("ceiling", -900000, _key_is("decile", 1)),
     "oop_ceilings", CEILING + "[2]", 1),
    ("a blank ceiling", OOP, _written("ceiling", NAN, _key_is("decile", 6)),
     "oop_ceilings", CEILING + "[7]", 1),
    ("a text ceiling", OOP, _written("ceiling", "high", _key_is("decile", 9)),
     "oop_ceilings", CEILING + "[10]", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message,
                                                                  point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Medical_KR_S`` reads a blank rate as NaN, which every flow would carry; a rate past
    1 as a complex count; a severity distribution summing to 0.95, a negative cost or a
    negative 본인부담상한액 with every check passing; and a key that is not whole, gapped or
    repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong row.  Here
    the cell the projection asks first refuses each, naming the file, the column and its
    lines (:data:`UNREADABLE`), and so does a projection of a point that reads the table,
    each message whole.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused_exactly(model.Data.cells[cell], message)
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# Each Data tolerance written as the int 0 under a sum off 1 by less than the shipped
# tolerance, as (case, the Reference, the SEC table's edit or None, the input files' edits
# or None, the Data cell that refuses it, the message, or a function that makes it): the
# ge_out stream's first probability 5e-13 above its shipped 0.30, the stream summing to
# 1 + 5e-13, and point 16's 2단계 share 5e-13 above its shipped 0.252988, its mix summing
# to 1 + 5e-13, each within the shipped 1e-12 (JPLIB-SEC-PLAN.md §4, *Settled by
# IncomeTerm's C step*; the review of M10, finding 3).  At 0 a sum off 1 by any amount is
# refused, and Data sums each stream with sum(), so the severity table's message names each
# stream this Python's sum() takes off 1 (_sev_sums_at_0).
_GE_OUT_OFF = _written("prob", 0.30 + 5e-13, _sev("ge_out", 1))


def _sev_sums_at_0():
    """``sev_table``'s refusal at ``sev_prob_tol`` 0 of the severity table of
    :data:`_GE_OUT_OFF`: each stream, in the codes' order, whose probabilities summed by this
    Python's ``sum()``, as ``Data`` sums them, are not 1 exactly, with its lines.  The
    edited ge_out sums to 1 + 5e-13 on any Python, and is named first; on Python 3.11, whose
    ``sum()`` adds left to right, the shipped np_out, physio and inject sum to 1 - 2**-53
    and are named after it, where from 3.12 each sums to 1."""
    table = _GE_OUT_OFF(pd.read_csv(model_path(SEC).parent / SEV))
    faults = []
    for stream in S_STREAMS:
        at = (table["stream"] == stream).to_numpy()
        total = sum(pd.to_numeric(table["prob"])[at].tolist())
        if not total == 1.0:
            faults.append(f"stream {stream} sums to {total!r} on lines "
                          f"{(table.index[at] + 2).tolist()}")
    assert faults[0].startswith("stream ge_out sums to 1.000000000000"), faults
    return (f"{SEV}: each stream's prob must sum to 1 within sev_prob_tol, 0.0; "
            + "; ".join(faults))


TOLERANCES_AT_0 = [
    ("sev_prob_tol at the int 0", "sev_prob_tol", None, {SEV: _GE_OUT_OFF}, "sev_table",
     _sev_sums_at_0),
    ("band_share_tol at the int 0", "band_share_tol",
     _set("band_share_2_init", [16], 0.252988 + 5e-13), None, "model_point_table",
     f"{TABLE}: the five band_share_b_init must sum to 1 within band_share_tol, 0.0, on a "
     f"point in force; they do not at point_id [16]"),
]


@pytest.mark.parametrize("case, ref, edit, edits, cell, message", TOLERANCES_AT_0,
                         ids=[c[0] for c in TOLERANCES_AT_0])
def test_a_data_tolerance_written_as_an_int_is_printed_as_a_float(tmp_path, case, ref,
                                                                  edit, edits, cell,
                                                                  message):
    """A ``Data`` tolerance written as the int 0 is refused under a sum off 1, the message
    printing it as ``float()`` does (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C
    step*; the review of M10, finding 3).

    The compiled model holds each tolerance as a C ``double`` and prints ``0.0`` whatever
    the formula, so a refusal printing the tolerance as set would print ``0`` in modelx
    alone and pass every case at a float.  So on a copy whose table sums off 1 by 5e-13,
    within the shipped 1e-12 (:data:`TOLERANCES_AT_0`), the tolerance set to the int 0 is
    refused by the ``Data`` cell that checks the sum and by the first point's report, at
    ``idx`` 0, which reads no label first, the message whole; and restored to 1e-12, the
    same copy reads.  The compiled refusal test compares each case with the compiled
    model's.
    """
    want = message() if callable(message) else message
    model = _read_edited(tmp_path, edit or (lambda t: t), edits)
    try:
        assert getattr(model.Data, ref) == 1e-12
        setattr(model.Data, ref, 0)
        _refused_exactly(model.Data.cells[cell], want)
        _refused_exactly(model.Projection[0].result_cf, want)
        setattr(model.Data, ref, 1e-12)
        model.Data.cells[cell]()
        first = model.Projection[0]
        assert len(first.result_cf()) == first.proj_len() > 0
        del first
    finally:
        _release_all(model)
        model.close()


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it): each refused one float past the edge
# (UNREADABLE).  The male rate at 40, point 1's at issue, at 0 and at 1, where every policy
# in force dies in the year; the lapse rate of year 2 at 0 and of year 10 at 1; the male
# admission rate at 40 at 0; a severity cost of 0 and a stream all at one cost, its
# probabilities 1 and 0; a claim amount of 0 beside the no-claim mass, and a share of 0, its
# mass moved to the bucket below; and point 1's 본인부담상한액 one float above 0, the 급여
# claim truncated to nothing.  And a severity stream summing to 1 within half the
# tolerance.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("M", 40)),
     "mort_age_first", 1),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _mort("M", 40)),
     "mort_age_first", 1),
    ("a lapse rate of 0", LAPSE, _written("lapse_rate", 0.0, _key_is("policy_year", 2)),
     "lapse_last_year", 1),
    ("a lapse rate of 1", LAPSE, _written("lapse_rate", 1.0, _key_is("policy_year", 10)),
     "lapse_last_year", 1),
    ("an admission rate of 0", UTIL, _written("adm_rate", 0.0, _band("M", 40)),
     "util_band_last", 1),
    ("a severity cost of 0", SEV, _written("cost", 0.0, _sev("ge_in", 1)), "sev_table", 1),
    ("a stream at one cost", SEV, _then(
        _written("prob", 1.0, _sev("np_out", 1)),
        _written("prob", 0.0, lambda t: (t["stream"] == "np_out") & (t["point"] > 1))),
     "sev_table", 1),
    ("a stream off 1 by half the tolerance", SEV,
     _written("prob", 0.30 + 5e-13, _sev("ge_out", 1)), "sev_table", 1),
    ("a claim amount of 0", SHAPE, _written("claim_amount", 0.0, _key_is("bucket", 1)),
     "shape_table", 1),
    ("a share of 0", SHAPE, _then(_written("share", 0.0, _key_is("bucket", 9)),
                                  _written("share", 0.010, _key_is("bucket", 8))),
     "shape_table", 1),
    ("a ceiling one float above 0", OOP,
     _written("ceiling", math.nextafter(0.0, 1.0), _key_is("decile", 6)), "oop_ceilings",
     1),
]


@pytest.mark.parametrize("case, file, edit, cell, point", TABLE_EDGES,
                         ids=[c[0] for c in TABLE_EDGES])
def test_a_table_value_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell,
                                                        point):
    """A value at the edge of its range is read, and a point projects on it (§4, *Settled
    by Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's value, and the
    point of :data:`TABLE_EDGES` that reads that row projects on it, every number finite
    and every check closing.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        model.Data.cells[cell]()
        p = _point(model, point)
        assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all()
        failed = [check for check in CHECK_CELLS if p.cells[check]() is not True]
        assert not failed, failed
        del p
    finally:
        _release_all(model)
        model.close()


def test_a_read_beyond_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read below the mortality table's ages is refused by the cell that reads it, and
    one past its last age reads the last, as ``Medical_KR_S`` reads it.

    ``Medical_KR_S``'s lookup raises ``KeyError`` below the table, naming no point.  Here
    the mortality rate at an attained age below the table raises ``ValueError`` naming the
    point and the age: the table cut to ages 41 to 110 leaves the anchor cell issued at 40
    without its first rate, and the youngest point without its rate at 0.  Past the last
    age both models hold the last age's rate, which a frame of the shipped tables never
    reaches, the cover ending by 100 and the table running to 110: the table cut to ages 0
    to 50 is read by the oldest point, issued at 65, at 50's rate in every month, and the
    twin is ``Medical_KR_S``'s on the same table, in every cell.  The lapse table and the
    utilisation table hold their last row past it too, as ``Medical_KR_S`` does, and no
    read is below either.
    """
    cut = {MORT: _dropped(lambda t: t["age"] < 41)}
    model = _read_edited(tmp_path / "below", lambda t: t, edits=cut)
    try:
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 40")
        _refused(_point(model, 3).result_cf,
                 "point_id 3: mort_table.csv has no rate at attained age 0")
    finally:
        _release_all(model)
        model.close()
    short = {MORT: _dropped(lambda t: t["age"] > 50)}
    sec = _read_edited(tmp_path / "past", lambda t: t, edits=short)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=short),
                      name=_name("past_s"))
    try:
        p, sp = _row(sec, "twin", 4, 0), _point(s, 4)
        _sweep_s(sp)
        assert {p.mort_rate(t) for t in range(p.proj_len())} == {
            float(sec.Data.mort_table().loc[("F", 50), "mort_rate"])}
        assert _compare(sp, p, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt) == []
        del p, sp
    finally:
        for each in (s, sec):
            _release_all(each)
            each.close()


# The tables' last rows, which a point reads past once its frame outruns them, each held as
# Medical_KR_S holds it: the lapse table's tenth policy year, read for every year after it,
# and the utilisation table's band from 85, read for every attained age past 89.  No
# shipped point reads past either, every frame ending after ten years, by 75; the contract
# reaches them, reentry_cycles bounded by the cover alone (§6.4, *Decided* 4).  The oldest
# point, issued at 65, with seven re-entry cycles, 35 years, runs to 99, both cost trends at
# 0 in both models as in the splice; restated in its eleventh policy year, 125, past the
# lapse table; on the anniversary at 90, 300, the first band past the utilisation table's,
# and the month before it, 299; and in its last month, 419 (KRLIB-SEC-PLAN.md §6.1,
# *Review and rework*, finding 5: a table cell off the published grid that a point can
# read, reached by a row of its own).
PAST_GRID_REFS = {"reentry_cycles": 7.0, "med_trend_ge": 0.0, "med_trend_np": 0.0}
PAST_GRID_POINT = 4
PAST_GRID_MTHS = (125, 299, 300, 419)


def test_a_frame_past_the_tables_last_rows_continues_s(tmp_path):
    """A frame that outruns the lapse and utilisation tables reads their last rows, as
    ``Medical_KR_S`` does, and continues S there in every cell.

    ``Medical_KR_S`` holds the lapse rate past its table's last policy year and the
    utilisation band past its table's last band, ``min(y, last)`` and ``min(5 (x // 5),
    top)``, which this model keeps, reading the last of each from ``Data``, which checks the
    table first.  No row of the splice reaches either, every frame there ending after ten
    years; the contract's longest covers do.  So S's oldest point, issued at 65, is run to
    99 under :data:`PAST_GRID_REFS`, seven re-entry cycles, a frame of 420 months, and
    restated at :data:`PAST_GRID_MTHS` by the generator, each row read under the same
    References: each continues S from its month in every cell, as the splice compares
    (:func:`_compare`); in policy year 11 the lapse rate is year 10's, and at attained age
    90 the band is 85's, each the table's last.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[PAST_GRID_POINT]]),
                      name=_name("past_grid_s"))
    sec = None
    try:
        for ref, value in PAST_GRID_REFS.items():
            setattr(s.Projection, ref, value)
        sp = _point(s, PAST_GRID_POINT)
        _sweep_s(sp)
        assert (sp.proj_len(), sp.age(sp.proj_len() - 1)) == (420, 99)
        rows, _ = build_sec_table(_spec([(PAST_GRID_POINT, d) for d in PAST_GRID_MTHS]), s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows), name=_name("past_grid"))
        for ref, value in PAST_GRID_REFS.items():
            setattr(sec.Projection, ref, value)
        for d in PAST_GRID_MTHS:
            p = _row(sec, "derived", PAST_GRID_POINT, d)
            assert _compare(sp, p, d, SPLICE_EXEMPT) == [], d
            del p
        late = _row(sec, "derived", PAST_GRID_POINT, 125)
        last_year = sec.Data.lapse_last_year()
        assert (late.policy_year(0), last_year) == (11, 10)
        assert late.lapse_rate(0) == float(sec.Data.lapse_table().loc[last_year,
                                                                      "lapse_rate"])
        old = _row(sec, "derived", PAST_GRID_POINT, 300)
        y = old.policy_year(0)
        assert (old.age(0), sec.Data.util_band_last()) == (90, 85)
        assert old.util_band(y) == 85 and old.util_band(y - 1) == 85
        assert 5 * (old.age(0) // 5) > old.util_band(y)
        del late, old
    finally:
        for model in (sec, s):
            if model is not None:
                _release_all(model)
                model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_medical_kr_s_reads_it(sec_model, tmp_path,
                                                                 grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``Medical_KR_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    Each assumption table's numeric keys and the model point table's ``duration_mth`` are
    written as floats, and every committed point projects what the committed tables
    project, exactly: :data:`KEYED_POINTS` by default, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year"),
             UTIL: as_float("age_start"), SEV: as_float("point"), SHAPE: as_float("bucket"),
             OOP: as_float("decile")}
    model = _read_edited(tmp_path, as_float("duration_mth"), edits=edits)
    try:
        for point_id in _committed().index:
            if not _on_grid(grid, point_id, KEYED_POINTS):
                continue
            for report in ("result_cf", "result_pols", "result_prem"):
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The floors and the maxes: S's order kept where the inputs are refused, value first
# where a NaN must reach a check


def _code_of(source):
    """``source``, a cell's formula, as its code alone: its docstring dropped, the rest as
    the parser reads it, so that two formulas that differ in their words alone compare
    equal."""
    func = ast.parse(textwrap.dedent(source)).body[0]
    body = func.body
    if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)):
        body = body[1:]
    return ast.dump(ast.Module(body, []))


def _shape(node):
    """A ``max`` or ``min`` argument by what it is, not by what it names: a constant by its
    value, a negated constant likewise, a call by the function it calls if a builtin of the
    two, and anything else by its kind and, for arithmetic, its operator."""
    if isinstance(node, ast.Constant):
        return f"constant {node.value!r}"
    if isinstance(node, ast.UnaryOp) and isinstance(node.operand, ast.Constant):
        return f"constant -{node.operand.value!r}"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        return f"call {node.func.id}" if node.func.id in ("max", "min") else "call"
    if isinstance(node, ast.BinOp):
        return f"arithmetic {type(node.op).__name__}"
    return type(node).__name__


def _floors_of(source):
    """Each ``max`` and ``min`` of a formula, in the order its source writes them, as the
    function and the shapes of its arguments in their order (:func:`_shape`): what a floor
    or a clamp is, bound first or value first, whatever the names it reads."""
    calls = [node for node in ast.walk(ast.parse(textwrap.dedent(source)))
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
             and node.func.id in ("max", "min")]
    calls.sort(key=lambda node: (node.lineno, node.col_offset))
    return [(node.func.id, tuple(_shape(arg) for arg in node.args)) for node in calls]


# The floors and the clamp in the projection's cells that keep Medical_KR_S's order, bound
# first, a NaN input read as the bound (KRLIB-SEC-PLAN.md §6.4, *Bound first in projection
# cells*), each with the S cell it is written from, the References and the model point
# columns that reach it: the inpatient top-up's floor, max(0.0, retained - cap); a visit's
# two floors, max(floor, retain x cost) and max(0.0, cost - ded), and its cap, at the clinic,
# at the hospital and on the rider; an act's two, of the three 3대비급여 classes; the
# physiotherapy gate's floor; and the corridor's clamp on each unit's re-rate, max(-c,
# min(c, g k)).  From the C step (M10) a visit's are three cells keyed by the year, and an
# act's three, where Medical_KR_S's were one cell of a text and floats each (R14).  A table
# value that reaches one, a cost, a frequency or a ceiling, is Data's, refused before it is
# read (UNREADABLE).
_VISIT_REFS = ("ded_clinic", "ded_hospital", "ded_np_out", "retain_rate_ge_base",
               "retain_rate_np_base", "retain_rate_nonhi", "med_trend_ge", "med_trend_np")
_ACT_REFS = ("ded_np_out", "retain_rate_np_base", "retain_rate_nonhi", "med_trend_np")
FLOORS = {
    "claims_ge_in_pp": ("claims_ge_in_pp", ("cap_inpatient_retain", "retain_rate_ge_base",
                                            "retain_rate_nonhi", "med_trend_ge"),
                        ("trend_mult", "util_mult", "oop_decile")),
    "paid_clinic_visit": ("paid_out_per_visit", _VISIT_REFS, ("visit_cap", "trend_mult")),
    "paid_hospital_visit": ("paid_out_per_visit", _VISIT_REFS, ("visit_cap", "trend_mult")),
    "paid_np_visit": ("paid_out_per_visit", _VISIT_REFS, ("visit_cap", "trend_mult")),
    "paid_physio_act": ("paid_per_act", _ACT_REFS, ("trend_mult",)),
    "paid_inject_act": ("paid_per_act", _ACT_REFS, ("trend_mult",)),
    "paid_mri_act": ("paid_per_act", _ACT_REFS, ("trend_mult",)),
    "acts_physio_eff": ("acts_physio_eff", ("act_limit_three", "physio_gate_acts",
                                            "physio_cont_prob"), ("util_mult",)),
    "basis_incr_ge": ("basis_incr_ge", ("renewal_corridor", "med_trend_ge"),
                      ("trend_mult",)),
    "basis_incr_np": ("basis_incr_np", ("renewal_corridor", "med_trend_np"),
                      ("trend_mult",)),
}


def test_each_floor_keeps_s_order_and_its_inputs_are_refused_not_finite(sec_model,
                                                                       tmp_path):
    """The floors and the clamp that keep ``Medical_KR_S``'s order, bound first, read no
    NaN, every input that reaches one refused unless a finite number (KRLIB-SEC-PLAN.md
    §4's M0 note; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A bound written first turns a NaN into the bound: a NaN ``cap_inpatient_retain`` loses
    the top-up, 9.4% on the heavy variant, a NaN ``ded_clinic`` pays nothing at the clinic
    tier, and a blank ``trend_mult`` reads as a re-rate of the corridor while the claims go
    NaN (§6.4).  S's order is kept, so that the twins stay S's to the bit, and what reaches
    each is refused instead: each cell of :data:`FLOORS` writes its ``max`` and ``min``
    calls as the ``Medical_KR_S`` cell it is written from writes them, in the same order,
    each argument in its place (:func:`_floors_of`), and the cells this model keeps from it
    are its code word for word but their docstrings and a stream's code for its text; each
    of its References is held finite on every point (:data:`NONFINITE_DOMAINS`); and each
    of its model point columns, written blank on the anchor's twin, is refused by ``Data``,
    naming the column.
    """
    s = mx.read_model(model_path(TWIN), name=_name("floors_s"))
    try:
        for name, (s_name, refs, _) in FLOORS.items():
            mine = sec_model.Projection.cells[name].formula.source
            theirs = s.Projection.cells[s_name].formula.source
            assert _floors_of(mine) == _floors_of(theirs), name
            assert _floors_of(mine), name
            if s_name == name:
                stream = re.sub(r'"(ge_in|ge_out|np_in|np_room|np_out|physio|inject|mri)"',
                                lambda m: "SEV_" + m.group(1).upper(), theirs)
                assert _code_of(mine) == _code_of(stream), name
            unrefused = [ref for ref in refs if ref not in _FINITE]
            assert not unrefused, (name, unrefused)
    finally:
        _release_all(s)
        s.close()
    columns = sorted({column for _, _, cs in FLOORS.values() for column in cs})
    files = {column: f"floor_{column}_sec.csv" for column in columns}
    for column, file in files.items():
        temp_inputs(tmp_path, model_path(SEC),
                    model_points=_set(column, [1], NAN)(_committed()),
                    model_point_file=file)
    model = mx.read_model(tmp_path / SEC, name=_name("floors"))
    try:
        for column, file in files.items():
            model.Data.model_point_file = file
            _refused(model.Data.model_point_table, f"{file}: {column} must be")
    finally:
        model.close()


def _nan_at_year_5(y):
    """NaN in policy year 5 and 0 in every other: a formula put in place of a cell's."""
    return float("nan") if y == 5 else 0.0


def _zero(y):
    """0 in every policy year: a formula put in place of a cell's, so that a NaN reaches a
    check's term through no other."""
    return 0.0


def _nan_relativity_at_year_5(y):
    """An average relativity of NaN in policy year 5, the first in which the discount cap
    binds on the anchor, and 1 in every other: a formula put in place of ``reld_avg``'s."""
    return float("nan") if y == 5 else 1.0


def _nan_solved_at_year_5(y):
    """A solved band-1 relativity of NaN in policy year 5 and 1 in every other: a formula
    put in place of ``reld_solved``'s."""
    return float("nan") if y == 5 else 1.0


def _nan_base_at_year_5(y):
    """A 급여 base premium of NaN in policy year 5 and, in every other, the anchor's issue
    split re-rated at the shipped age loading and trend, ``4,792.8 x (1.04 x 1.01)^(y -
    1)``: a formula put in place of ``prem_ge_base``'s, inside the corridor."""
    return float("nan") if y == 5 else 4792.8 * (1.04 * 1.01) ** (y - 1)


def _nan_rider_base_at_year_5(y):
    """The rider's base premium of NaN in policy year 5 and, in every other, the anchor's
    issue split re-rated at the shipped age loading and trend, ``7,189.2 x (1.04 x
    1.081)^(y - 1)``: a formula put in place of ``prem_np_base``'s."""
    return float("nan") if y == 5 else 7189.2 * (1.04 * 1.081) ** (y - 1)


def _nan_base_renewing_at_t0(y):
    """A 급여 base premium of NaN in the year renewing at ``t = 0`` on a point valued on an
    anniversary, ``entry_year()``, and, in every other, the point's own base re-rated at
    the shipped age loading and trend, ``prem_ge_base_init() x (1.04 x 1.01)^(y -
    policy_year_init())``: a formula put in place of ``prem_ge_base``'s, inside the
    corridor."""
    if y == entry_year():                                            # noqa: F821
        return float("nan")
    return prem_ge_base_init() * (1.04 * 1.01) ** (y - policy_year_init())  # noqa: F821


def _nan_rider_base_renewing_at_t0(y):
    """The rider's base premium of NaN in the year renewing at ``t = 0`` and, in every
    other, the point's own re-rated, ``prem_np_base_init() x (1.04 x 1.081)^(y -
    policy_year_init())``: a formula put in place of ``prem_np_base``'s."""
    if y == entry_year():                                            # noqa: F821
        return float("nan")
    return prem_np_base_init() * (1.04 * 1.081) ** (y - policy_year_init())  # noqa: F821


def _nan_loss(y):
    """A covered loss of NaN in every policy year: a formula put in place of
    ``loss_incurred_pp``'s, which only the indemnity check reads."""
    return float("nan")


# Each max written value first, max(x, 0.0), so that a NaN in x reaches its check, as (the
# max, the formulas put in place of cells', the calls that must give the float NaN, the
# check that must then fail, and the row that reads them, as (row_kind, S point, month)):
# every term of the residuals a NaN can reach alone, and the discount cap's floor.  A
# bound written first, max(0.0, x), would turn each NaN into 0, and a check that compares
# its residual with no abs, as four do, would pass it (§6.4, *Residuals*).  The annual
# limits' eleven terms read the two aggregates, the three sub-limits, the visit count, the
# two act counters and the per-visit cap at the clinic, at the hospital and on the rider,
# each made NaN in policy year 5 with whatever else reads it zeroed, so that the NaN
# reaches the residual through the one term; the indemnity's reads the covered loss, the
# 본인부담상한제's the 급여 loss incurred, the relativity's shortfall the average
# relativity in a year the cap binds, the corridor's each unit's base, and the cap's floor
# the solved relativity.  The year is the anchor's fifth, the first in which its discount
# cap binds, on its twin.  And the corridor's two terms once more on the anchor valued at 60, an
# anniversary, at the year renewing at t = 0, its sixth: each unit's base NaN there and
# the point's own, re-rated inside the corridor, in every other year, so that the renewal
# at t = 0 is measured against the bases the point carries (M9's review, finding 3).
# Sixteen of the residuals' eighteen max terms, the band shares' and the claim shape's
# reached through their sums, the cap's floor, and the corridor's two again.
_LIMITS = [("check_annual_limits_resid", (5,))]
_ON_THE_TWIN = [
    ("the 급여 aggregate's term", {"claims_ge_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the 비급여 aggregate's term", {"claims_np_main_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the physiotherapy sub-limit's term", {"claims_physio_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the injection sub-limit's term", {"claims_inject_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the MRI sub-limit's term", {"claims_mri_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the visit count's term",
     {"visits_np_eff": _nan_at_year_5, "claims_np_main_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the physiotherapy counter's term",
     {"acts_physio_eff": _nan_at_year_5, "claims_physio_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the injection counter's term",
     {"acts_inject_eff": _nan_at_year_5, "claims_inject_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the clinic's per-visit cap term",
     {"paid_clinic_visit": _nan_at_year_5, "claims_ge_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the hospital's per-visit cap term",
     {"paid_hospital_visit": _nan_at_year_5, "claims_ge_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the rider's per-visit cap term",
     {"paid_np_visit": _nan_at_year_5, "claims_np_main_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("check_indemnity_resid's max", {"loss_incurred_pp": _nan_loss},
     [("check_indemnity_resid", (1,))], "check_indemnity"),
    ("check_oop_ceiling_resid's max", {"oop_incurred_ge": _nan_at_year_5},
     [("check_oop_ceiling_resid", (5,))], "check_oop_ceiling"),
    ("check_relativity_neutral_resid's shortfall, the cap binding",
     {"reld_avg": _nan_relativity_at_year_5}, [("check_relativity_neutral_resid", (5,))],
     "check_relativity_neutral"),
    ("check_renewal_corridor_resid's 급여 term", {"prem_ge_base": _nan_base_at_year_5},
     [("check_renewal_corridor_resid", (5,))], "check_renewal_corridor"),
    ("check_renewal_corridor_resid's 비급여 term",
     {"prem_np_base": _nan_rider_base_at_year_5}, [("check_renewal_corridor_resid", (5,))],
     "check_renewal_corridor"),
    ("reld_one's floor, max(reld_solved(y), 1 - reld_disc_cap)",
     {"reld_solved": _nan_solved_at_year_5},
     [("reld_one", (5,)), ("reld_avg", (5,)), ("prem_gross_mth", (5,))],
     "check_relativity_neutral"),
]
_TWIN_ROW, _RENEWING_ROW = ("twin", 1, 0), ("derived", 1, 60)
NAN_MAXES = [
    *[(*case, _TWIN_ROW) for case in _ON_THE_TWIN],
    ("check_renewal_corridor_resid's 급여 term at the renewal at t = 0",
     {"prem_ge_base": _nan_base_renewing_at_t0},
     [("check_renewal_corridor_resid", (6,))], "check_renewal_corridor", _RENEWING_ROW),
    ("check_renewal_corridor_resid's 비급여 term at the renewal at t = 0",
     {"prem_np_base": _nan_rider_base_renewing_at_t0},
     [("check_renewal_corridor_resid", (6,))], "check_renewal_corridor", _RENEWING_ROW),
]


@pytest.mark.parametrize("bound, formulas, calls, check, row", NAN_MAXES,
                         ids=[c[0] for c in NAN_MAXES])
def test_a_nan_that_reaches_a_value_first_max_stays_nan(bound, formulas, calls, check,
                                                         row):
    """A NaN that reaches a ``max`` written value first stays NaN, and fails its check.

    ``max`` keeps its first argument unless a later one compares larger, in modelx and
    compiled alike, and no comparison with NaN holds, so with its bound first each would
    turn a NaN into the bound.  ``Medical_KR_S`` writes its residuals' 18 ``max`` terms
    bound first, and four of its checks compare a residual with no ``abs``, so a NaN term
    read as 0 passes them (KRLIB-SEC-PLAN.md §6.4, *Residuals*); this model writes them
    value first (:data:`NAN_MAXES`).  On a model read for the test, on the anchor's twin,
    the cells that feed a ``max`` have their formulas replaced, so that a NaN reaches it
    and through no other term, and every call must give the float NaN, and the check the
    bool False, where the shipped model's is True: the year is the anchor's fifth, the
    first in which its discount cap binds.  A term of the band shares' and the claim
    shape's residuals reads the shares their sums read, so a NaN reaches them through the
    sum whichever way the ``max`` is written, and is held by the residuals' own NaN test.
    The corridor's two terms are held once more on the anchor valued at 60, at the year
    renewing at ``t = 0``, where the check measures that renewal against the bases the
    point carries: a residual that skipped it, as it skips a renewal made before the
    valuation date, would leave the NaN unread and the check True.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_max"))
    try:
        p = _row(model, *row)
        assert p.cells[check]() is True
        if row == _TWIN_ROW:
            assert p.reld_one(5) > p.reld_solved(5), "the cap binds in year 5"
        else:
            assert (p.policy_year_init(), p.entry_year()) == (5, 6), "renewing at t = 0"
        del p
        _release_all(model)
        for cell, formula in formulas.items():
            model.Projection.cells[cell].formula = formula
        p = _row(model, *row)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN: {lost}"
        assert p.cells[check]() is False, check
        del p
    finally:
        _release_all(model)
        model.close()


# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN somewhere in its range): the
# expense and commission rates, held rather than refused (HELD_NONFINITE), each NaN in the
# expense split's residual, and, but for the aggregate, which no flow reads, in the cash
# flow statement's, where it reaches every flow on premium or claims.  No input the frame
# accepts reaches the other eight checks' residuals: Data and proj_len() refuse every other
# value not a number.  The default run asks the commission's and the aggregate's, and the
# full grid the other two (KR6).
NAN_INPUTS = [
    ("a NaN commission rate", {"comm_rate": math.nan}, 1,
     ("check_net_cf", "check_expense_split")),
    ("a NaN maintenance rate", {"expense_maint_rate": math.nan}, 1,
     ("check_net_cf", "check_expense_split")),
    ("a NaN claim expense rate", {"expense_claim_rate": math.nan}, 1,
     ("check_net_cf", "check_expense_split")),
    ("a NaN expense aggregate", {"expense_total_rate": math.nan}, 1,
     ("check_expense_split",)),
]
NAN_INPUTS_FULL = frozenset({"a NaN maintenance rate", "a NaN claim expense rate"})

# Each check, its residual, and the kind of index it reads its residual at: "t" every month
# of the frame, t = 0 to proj_len() - 1; "y" every policy year from entry_year() to the
# frame's last; and "one" a residual of no argument, read once.
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid", "t"),
          ("check_net_cf", "check_net_cf_resid", "t"),
          ("check_claim_shape", "check_claim_shape_resid", "one"),
          ("check_band_shares", "check_band_shares_resid", "y"),
          ("check_relativity_neutral", "check_relativity_neutral_resid", "y"),
          ("check_renewal_corridor", "check_renewal_corridor_resid", "y"),
          ("check_annual_limits", "check_annual_limits_resid", "y"),
          ("check_indemnity", "check_indemnity_resid", "y"),
          ("check_oop_ceiling", "check_oop_ceiling_resid", "y"),
          ("check_expense_split", "check_expense_split_resid", "one"))
assert [c[0] for c in CHECKS] == list(CHECK_CELLS)


def _check_args(p, kind):
    """The arguments a check of ``kind`` reads its residual at on ``p``
    (:data:`CHECKS`)."""
    if kind == "t":
        return [(t,) for t in range(p.proj_len())]
    if kind == "y":
        return [(y,) for y in range(p.entry_year(), p.policy_year(p.proj_len() - 1) + 1)]
    return [()]


@pytest.mark.parametrize(
    "case, refs, s_point, failing",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in NAN_INPUTS_FULL else ())
     for c in NAN_INPUTS])
def test_no_check_passes_a_residual_that_is_not_a_number(case, refs, s_point, failing):
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its range, or ``resid <= tolerance`` where
    the residual is a sum of value-first ``max`` terms, and no comparison with NaN holds,
    so a NaN residual fails it.  The inputs the frame accepts that make a residual NaN are
    the expense and commission rates (:data:`NAN_INPUTS`), each set on a model read for the
    test before it computes anything.  On the twin of S's point, each check named there
    finds its residual NaN at some index it reads (:func:`_check_args`) and is the bool
    False; every other check, whose residual the input does not reach, stays the bool True,
    and so does every check on the shipped References.
    :func:`test_a_check_fails_a_residual_that_is_not_a_number` holds every check with its
    residual NaN at the first and at the last index of its range.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_check"))
    shipped = mx.read_model(model_path(SEC), name=_name("nan_check_shipped"))
    try:
        for name, value in refs.items():
            setattr(model.Projection, name, value)
        p = _row(model, "twin", s_point, 0)
        q = _row(shipped, "twin", s_point, 0)
        for check, resid, kind in CHECKS:
            assert q.cells[check]() is True, check
            nan = any(math.isnan(p.cells[resid](*args)) for args in _check_args(p, kind))
            assert nan == (check in failing), (case, check)
            assert p.cells[check]() is (check not in failing), (case, check)
        del p, q
    finally:
        for each in (shipped, model):
            _release_all(each)
            each.close()


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check's range, and 0 at every
    other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_first_year(y):
    """A residual NaN at the first policy year of a check's range, ``entry_year()``, and 0
    at every other."""
    return float("nan") if y == entry_year() else 0.0                # noqa: F821


def _nan_in_the_last_year(y):
    """A residual NaN in the frame's last policy year, ``policy_year(proj_len() - 1)``,
    and 0 elsewhere."""
    return float("nan") if y == policy_year(proj_len() - 1) else 0.0  # noqa: F821


def _nan_before_the_first_year(y):
    """A residual NaN in the policy year before the first of a check's range, ``entry_year()
    - 1``, and 0 elsewhere: on a point valued on an anniversary the year just ended,
    ``policy_year_init()``, which the point carries the ledger of and does not price."""
    return float("nan") if y == entry_year() - 1 else 0.0           # noqa: F821


def _nan_once():
    """A residual of no argument, NaN."""
    return float("nan")


# The formulas that make each kind of residual NaN at the first and at the last index of
# its check's range, or at its one value; and, for a check over policy years, NaN in the
# year before its range alone, which the check must not read (NAN_OUTSIDE).
NAN_RESIDUALS = {"t": (_nan_at_the_first_month, _nan_in_the_last_month),
                 "y": (_nan_at_the_first_year, _nan_in_the_last_year),
                 "one": (_nan_once,)}
NAN_OUTSIDE = {"y": _nan_before_the_first_year}


@pytest.mark.parametrize("check, resid, kind", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, kind):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance``, or ``resid <= tolerance`` over value-first
    ``max`` terms, over its range, which no NaN passes; but no input the frame accepts
    gives most residuals a NaN, so each residual's formula is replaced, on a model read for
    the test, by one that is NaN at one index and 0 at every other (:data:`NAN_RESIDUALS`):
    the first of the check's own range, ``t = 0`` or the year the books open at,
    ``entry_year()``, then its last, the frame's last month or policy year (the range
    :func:`_check_args`'s); or a residual of no argument NaN.  On every committed point the
    residual is NaN at that index and at no other of the range, and the check is the bool
    False each time, where with its own formula it is True.  A check that asked whether any
    residual was past its tolerance, ``not abs(r) > tol``, would pass NaN, and a loop that
    stopped a month or a year short, or started one late, would pass the index it skips.
    And a check over policy years must not read the year before its range: a range from
    policy year 1 would read the years before the books, and one from the year in force,
    ``max(1, policy_year_init())``, on a point valued on an anniversary the year just
    ended, a year it does not price (M9's review, finding 2).  So each such check is given
    a residual NaN in the year before its range alone, ``entry_year() - 1``
    (:data:`NAN_OUTSIDE`), and is the bool True on every committed point, the eight
    valued on an anniversary among them, the NaN there in the year just ended.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in NAN_RESIDUALS[kind]:
            model.Projection.cells[resid].formula = formula
            for key in point_keys(model):
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, kind)
                index = args[-1] if formula.__name__.startswith("_nan_in_") else args[0]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](*index)), where
                assert sum(math.isnan(p.cells[resid](*a)) for a in args) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                del p, shipped
                _release(model, key)
        if kind in NAN_OUTSIDE:
            model.Projection.cells[resid].formula = NAN_OUTSIDE[kind]
            ended = 0
            for key in point_keys(model):
                p = projection(model, key)
                before = p.entry_year() - 1
                where = (key, NAN_OUTSIDE[kind].__name__, before)
                assert p.cells[check]() is True, where
                assert not any(math.isnan(p.cells[resid](*a))
                               for a in _check_args(p, kind)), where
                assert math.isnan(p.cells[resid](before)), where
                ended += before == p.policy_year_init() >= 1
                del p
                _release(model, key)
            assert ended == 8, f"{ended} committed points valued on an anniversary, not 8"
    finally:
        _release_all(model)
        model.close()


def test_each_residual_floor_sits_inside_its_checks_tolerance(sec_model):
    """Each residual's floor in a comparison is one tenth of its check's tolerance
    (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, taken for every residual).

    The shipped tolerances are ``roll_fwd_tol`` 1e-10, ``cash_tol`` 1e-6 and ``shape_tol``
    1e-9, and each floor of :data:`RESIDUAL_FLOORS` a tenth of its own, so that a residual
    parting from S's by less than its check's bool can see is still compared; a floor at or
    above the tolerance would compare nothing the bool does not.  On a point of one policy
    or fewer, every row a comparison with S reads, each residual's floor is its check's
    (:func:`_residual_floor`); the roll-forward's scales with ``max(policy_count(), 1)``,
    as its check's tolerance does, which T4's 2.5 times the count reads.
    """
    proj = sec_model.Projection
    assert (proj.roll_fwd_tol, proj.cash_tol, proj.shape_tol) == (1e-10, 1e-06, 1e-09)
    for ref, floor in RESIDUAL_FLOORS.items():
        assert floor == pytest.approx(getattr(proj, ref) / 10.0, rel=1e-15), ref
    p = _row(sec_model, "derived", 1, 60)
    assert p.policy_count() <= 1.0
    assert {name: _residual_floor(name, p) for name in RESIDUALS} == {
        name: RESIDUAL_FLOORS[ref] for name, ref in RESIDUAL_TOLERANCES.items()}


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 130 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(130, 100, -1))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 65 is in policy year 6, mid-year, at attained
    만나이 45 at ``t = 0``, the year it carries the ledger of, ``policy_year_init()``, and
    the year its books open at, ``entry_year()``, both 6; it has 55 months of cover left
    and is on the books from ``t = 0`` with no new business; its next renewal falls at
    ``t = 7``, policy month 72, and its decline at the end of ``t = 6``.  Valued at 60, on
    its fifth anniversary, it carries year 5's ledger and opens its books at year 6, the
    renewal at ``t = 0``.  The same cell issued 13 months on has nothing in force and
    nothing to do before ``t = 13``, and a frame of 133 months.  In its last covered month
    it has a one-month frame, at whose end every survivor matures, so that nothing is
    carried into ``t = 1``, as S carries nothing into its ``pols_if(120)``.  A timing the
    model does not know is refused rather than answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 119)] == [0, 1, 119]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (120, 120)
    assert (twin.entry_year(), twin.policy_year_init()) == (1, 0)
    mid = _row(sec_model, "derived", 1, 65)
    assert (mid.duration_mth(0), mid.policy_year(0), mid.age(0)) == (65, 6, 45)
    assert (mid.policy_year_init(), mid.entry_year()) == (6, 6) and mid.prem_gross_held(6)
    assert (mid.proj_len(), mid.t_entry(), mid.pols_new_biz(0)) == (55, 0, 0.0)
    assert mid.is_active(54) and not mid.is_active(55)
    assert (mid.policy_year(6), mid.policy_year(7)) == (6, 7)
    assert mid.renewal_decline(6) == mid.renewal_decline_rate > 0.0
    assert mid.renewal_decline(7) == 0.0
    assert mid.pols_if(0) == mid.pols_if_init() == mid.policy_count()
    renewing = _row(sec_model, "derived", 1, 60)
    assert (renewing.policy_year_init(), renewing.entry_year()) == (5, 6)
    assert renewing.policy_year(0) == 6
    assert not renewing.prem_gross_held(6) and renewing.prem_gross_mth_init() == 0.0
    fut = _row(sec_model, "future", 1, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 133)
    assert (fut.entry_year(), fut.policy_year_init()) == (1, 0)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 119)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 49, 10)
    bef_nb, aft = _code(last, "BEF_NB"), _code(last, "AFT_DECR")
    assert last.pols_if_at(0, aft) == 0.0 < last.pols_maturity(0)
    assert last.pols_if_at(1, bef_nb) == 0.0 == last.pols_if(1)
    assert last.pols_if_at(2, bef_nb) == 0.0
    _refused(lambda: mid.pols_if_at(0, len(TIMINGS)), "invalid timing")
    _refused(lambda: mid.claims(0, len(KINDS) + 1), "invalid kind")


def test_the_renewal_and_its_ledger_run_on_the_policy_clock(sec_model):
    """The renewal, its decline, the relativity's deferral and the 무사고 lookback fall on
    policy months and policy years, wherever the frame opens.

    ``Medical_KR_S`` tests ``(t + 1) % 12`` for the decline and reads ``y = t // 12 + 1``,
    which are the policy's only on a point issued at ``t = 0``.  On the anchor issued 13
    months on, the decline falls at the end of ``t = 24``, its twelfth policy month, and not
    at ``t = 11`` or ``t = 23``, the valuation year's; its premium is level through its
    first policy year, ``t = 13 .. 24``, and renews at ``t = 25``; it earns no 무사고 할인 in its
    first two policy years and some from its third, from ``t = 37``; and its relativity runs
    from its fourth, ``reld_start_year``, from ``t = 49``, not from the valuation date's
    fourth year.  On the anchor valued at 65, the year under way's office premium is level
    to ``t = 6`` and renews at ``t = 7``, policy month 72, from the bases the row carries.
    """
    fut = _row(sec_model, "future", 1, -13)
    declines = [t for t in range(fut.proj_len()) if fut.renewal_decline(t) > 0.0]
    assert declines[:3] == [24, 36, 48] and 11 not in declines and 23 not in declines
    per_policy = [fut.premiums(t) / fut.pols_if(t) for t in range(13, 26)]
    assert len(set(per_policy[:12])) == 1 and per_policy[12] != per_policy[11]
    assert [fut.noclaim_share(fut.policy_year(t)) > 0.0 for t in (36, 37)] == [False, True]
    assert [fut.reld_active(fut.policy_year(t)) for t in (48, 49)] == [False, True]
    assert fut.policy_year(49) == fut.reld_start_year == 4.0
    mid = _row(sec_model, "derived", 1, 65)
    gross = mid.prem_gross_mth_init()
    assert all(mid.premiums(t) == pytest.approx(gross * mid.pols_if(t), rel=1e-15)
               for t in range(7))
    renewed = mid.prem_gross_mth(7)
    assert renewed != gross
    assert mid.premiums(7) == pytest.approx(renewed * mid.pols_if(7), rel=1e-15)
    assert mid.prem_ge_base(7) == pytest.approx(
        mid.prem_ge_base_init() * (1.0 + mid.age_load) * (1.0 + mid.basis_incr_ge(7)),
        rel=1e-15)


def test_a_point_valued_on_an_anniversary_prices_from_the_year_it_renews():
    """On a point valued on an anniversary the report and the checks run from the year
    renewing at ``t = 0``, and the year just ended is the ledger's alone (KRLIB-SEC-PLAN.md
    §4, *Settled by Medical's E step*; M9's review, findings 2 and 3).

    On each committed row valued on an anniversary, eight, the anchor at 60 among them,
    read afresh: ``policy_year_init()`` is the year just ended and ``entry_year()`` the
    next; ``result_prem()``'s first row is ``entry_year()``; and once the report and every
    check have run, each True, no year-keyed cell outside the ledger's own (:data:`LEDGER`)
    holds a year before ``entry_year()``, no check's residual among them, while the
    ledger's bases hold the year just ended, which the renewal at ``t = 0`` re-rated.  A
    check or the report run from the year in force, ``max(1, policy_year_init())``, would
    price the year just ended at today's References, a year the point does not price.  And
    the corridor check measures that renewal against the bases the point carries: its
    residual at ``entry_year()`` read ``prem_ge_base`` and ``prem_np_base`` at the year
    just ended, as modelx's dependency graph records the call's precedents; a residual
    that skipped the renewal at ``t = 0``, as it skips a renewal made before the valuation
    date, would read neither (and :data:`NAN_MAXES` holds its two terms to a NaN there).
    """
    model = mx.read_model(model_path(SEC), name=_name("anniversary"))
    try:
        table = model.Data.model_point_table()
        months = table["duration_mth"]
        rows = [(key, label) for key, label in zip(point_keys(model), table.index)
                if months[label] > 0 and months[label] % 12 == 0]
        assert len(rows) == 8 and _label(table, "derived", 1, 60) in dict(rows).values()
        for key, label in rows:
            p = projection(model, key)
            ended, renewing = p.policy_year_init(), p.entry_year()
            assert (ended, renewing) == (months[label] // 12, months[label] // 12 + 1)
            assert p.result_prem().index[0] == renewing, label
            assert all(p.cells[c]() is True for c in CHECK_CELLS), label
            early = {name: sorted(args[0] for args in _cached_args(cells)
                                  if args[0] < renewing)
                     for name, cells in p.cells.items()
                     if tuple(cells.parameters[:1]) == ("y",)}
            outside = {name: ys for name, ys in early.items() if ys and name not in LEDGER}
            assert not outside, (label, outside)
            assert early["prem_ge_base"] == early["prem_np_base"] == [ended], label
            read = {(node.obj.name, node.args)
                    for node in p.cells["check_renewal_corridor_resid"].preds(renewing)}
            assert {("prem_ge_base", (ended,)), ("prem_np_base", (ended,))} <= read, (
                label, read)
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, man nai {p.age(0)}, "
            f"{p.pols_if(0):.6f} in force")


HEADER = ("Medical_KR_SEC - silson uiryo boheom (4th-generation indemnity medical), KRW, "
          "monthly grid, man nai, t = 0 the valuation date")
COVERS = ("annual limit 50,000,000 KRW per bojang jongmok, per-visit cap 200,000 KRW, "
          "bigeubyeo rider, 3-dae bigeubyeo")
ANCHOR = (f"M40 (man nai), inside National Health Insurance, {COVERS}, yoyul sangdaedo "
          f"(relativity), musago halin (no-claim discount)")
OUTSIDE = (f"M35 (man nai), outside National Health Insurance (40 pct reimbursement), "
           f"{COVERS}, yoyul sangdaedo (relativity), musago halin (no-claim discount)")


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed, every point projects what the
    committed table projects, in ``result_cf``, ``result_pols`` and ``result_prem``, to
    1e-12, and ``run_sec.py``, run beside that extract, prints the point without saying
    where it came from.  On every shipped row in force ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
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
            for report in ("result_cf", "result_pols", "result_prem"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            del mine, base
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "KR-MED-0001-M65"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 65).pols_if(0)
    assert out.splitlines()[:3] == [
        HEADER,
        f"model point {label}: KR-MED-0001-M65 - {ANCHOR}",
        f"at the valuation date: in force 65 months: policy year 6, man nai 45, "
        f"{count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "KR-MED-0001-M119"][0]
    moved = _then(_set("duration_mth", [last], 121))(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 121 is at or past the end of cover, "
                 f"policy month 120")
    finally:
        _release_all(model)
        model.close()


# The columns no cell or check reads (JPLIB-SEC-PLAN.md §4, *Decided at the review of the
# Close's first part*, its first item: a column nothing reads is accepted, and the page
# names it).  ``Data`` refuses by name a table without any column a formula or a check
# reads, as the malformed cases hold, and accepts one without any other; and the page says
# which of those it names ``run_sec.py``'s report reads.

# The count words that number a page's list, "five" before five names, "the three" before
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


def _page_folder(tmp_path, table, drop):
    """A copy of the product directory whose model point table is the committed one
    without the columns ``drop`` names, ``run_sec.py`` beside the model; its SEC folder."""
    folder = _sec_inputs(tmp_path, table.drop(columns=drop))
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own table that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those
    :data:`MALFORMED` holds it refused without, by name, each case's edit taking its column
    out of the committed file.  They are the columns the page names, in the file's order,
    and each count word of a list numbers the names after it there.  No formula of the
    model, the checks' among them, names one of them as a string constant, and
    ``run_sec.py`` names, of them, those the page says its report reads and no other, the
    page saying of each once whether the report reads it.  Read on the committed table
    without every column the page names, the model answers every ``Data`` cell that takes
    no argument and projects its first point in force.

    The full grid, on that table, projects every committed point with its checks, each
    passing, and runs ``run_sec.py`` as the page says it runs: on the table without every
    column the page names but those the report names a point by, for the first point in
    force and ``--block``, which it prints without saying where a row came from; on the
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
    model = mx.read_model(_page_folder(tmp_path / "unread", committed, unread),
                          name=_name("unread"))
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
        script = _page_folder(tmp_path / tag, committed, drop).parent / "run_sec.py"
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
    romanized "silson uiryo boheom", the two units "geubyeo" and "bigeubyeo", the age basis
    "man nai", amounts in KRW, as ``run.py`` prints ``Medical_KR_S``.  The numbers are the
    model's.  The anchor cell, the runner's default, with its lines at the valuation date,
    each asserted whole, so that a longer number cannot pass for the one asserted, and its
    first twelve rows of cash flows and counts, and its renewal ledger.  Point 10, the cell
    outside 국민건강보험; point 17, the anchor restated in force at S's month 65, with its
    office premium carried; point 16, at its fifth anniversary, renewed at ``t = 0``; and
    point 27, to be issued 13 months on: each with the lines that say where its row came
    from and where it stands, which only the committed table's generator columns can say.
    And the block: a line for each of the 30 points, in table order, its first twelve rows,
    which must be the committed points' frames summed row by row, as this test sums them,
    and those frames summed into projection years, each year's count the one in force in
    its first month.  Nothing else runs the runner on the committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER,
        f"model point 1: KR-MED-0001 (S's KR-MED-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 120 months from the valuation date (t = 0..119); cover ends at policy "
        "month 120"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    assert anchor.result_prem().round(6).to_string() in out
    mid, renewed = _row(sec_model, "derived", 1, 65), _row(sec_model, "derived", 1, 60)
    for point_id, lines in (
            ("10", [HEADER, f"model point 10: KR-MED-0010 (S's KR-MED-0010) - {OUTSIDE}",
                    "at the valuation date: issued at the valuation date, t = 0"]),
            ("17", [HEADER,
                    f"model point 17: KR-MED-0001-M65 (S's KR-MED-0001 at its month 65) - "
                    f"{ANCHOR}",
                    f"at the valuation date: {_standing(mid)}",
                    "proj_len = 55 months from the valuation date (t = 0..54); cover ends "
                    "at policy month 120",
                    f"premium at t = 0: {mid.prem_gross_mth_init():,.2f} KRW/month, the "
                    f"year under way's, carried"]),
            ("16", [HEADER,
                    f"model point 16: KR-MED-0001-M60 (S's KR-MED-0001 at its month 60) - "
                    f"{ANCHOR}",
                    f"at the valuation date: {_standing(renewed)}",
                    "proj_len = 60 months from the valuation date (t = 0..59); cover ends "
                    "at policy month 120",
                    f"premium at t = 0: {renewed.prem_gross_mth(6):,.2f} KRW/month, "
                    f"renewed at t = 0 at the valuation date's References"]),
            ("27", [HEADER,
                    f"model point 27: KR-MED-0001-F13 (S's KR-MED-0001, issued 13 months "
                    f"on) - {ANCHOR}",
                    "at the valuation date: to be issued at t = 13, 13 months after the "
                    "valuation date"])):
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


# run_sec.py run as though it sat at /m/products/indemnity_medical, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/indemnity_medical/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changed nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root,
    beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the library
    build as the source repository does; at stage ``"E"`` it stopped there with the tool's
    message that the model had no ``sample_sec.py``, and from the C step on it builds and
    runs (:func:`test_run_sec_prints_the_compiled_model_as_it_prints_modelx`).  A product
    directory taken out of its library has no tool above it, wherever it is put: beside a
    copy of the model and its inputs, and in a ``products/`` folder whose parent carries no
    tool.  Each must exit nonzero having printed nothing, and say why.  Neither needs
    modelx-cython, since neither gets as far as building.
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
    outside the parentheses of the column, ``oop_incurred_ge`` of ``oop_incurred_ge(y)``.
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


# What only Medical_KR_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month, the policy year read off t; and its cells' months named as
# policy months t.
STALE = re.compile(r"~\.Medical_KR_S\.|``t`` counts \*\*policy months\*\*"
                   r"|``t = 0`` is the first policy month|``t`` is the policy month"
                   r"|policy month t\b|= t // 12 \+ 1``|``t == 0``")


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
# Beside S: T6, result_pols, the committed rows, K14's history tests and the cost trend's
# clock.  Every test that reads S as shipped, swept, is in this class, whose fixture it
# is, so that S is closed as it ends (s_model).

# The S point and month restated by the count-issued test: the anchor cell mid-year 6,
# committed point 17, every state column but the rated claim held.
ISSUED_TWICE = (1, 65)

# The rows of the two-clocks test, as (S point, month), each restated from S re-based to
# its own valuation date's year, and the variant it adds: the anchor at 13, a year and a
# month on; the top-decile cell mid-year 3, its truncation binding; the anchor on its
# fifth anniversary, 48, its renewal at t = 0; the anchor mid-year 6; the cell outside
# 국민건강보험 at 61, its rider's re-rate clipped above at 25%; and the anchor with its
# trend multiplier at -4, mid-year 3, its rider's re-rate clipped below at -25%
# (KRLIB-SEC-PLAN.md §6.4, *Splice months*, variant 105).
CLOCK_ROWS = ((1, 13), (8, 30), (1, 48), (1, 66), (10, 61), (11, 30))
CLOCK_VARIANT = {11: (1, {"policy_id": "KR-MED-9105", "trend_mult": -4.0})}


def _trend_from(base):
    """The trend formulas of ``Medical_KR_S`` re-based to a valuation date's policy year,
    ``trend_year0``, a Reference the test sets: ``(1 + g k)^(y - trend_year0)`` in place of
    S's ``(1 + g k)^(y - 1)``, each read in the Space's namespace.  ``base`` names the
    trend's Reference."""
    if base == "med_trend_ge":
        def trend_ge(y):
            return (1.0 + med_trend_ge * trend_mult()) ** (y - trend_year0)  # noqa: F821
        return trend_ge

    def trend_np(y):
        return (1.0 + med_trend_np * trend_mult()) ** (y - trend_year0)      # noqa: F821
    return trend_np


def _rebased_s(tmp_path, year0):
    """Medical_KR_S on its table with :data:`CLOCK_VARIANT` appended, its cost trends
    re-based to policy year ``year0`` (:func:`_trend_from`), read from a copy of S's
    inputs; the caller closes it."""
    table = _s_table()
    rows = [table]
    for point_id, (base, changes) in CLOCK_VARIANT.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=pd.concat(rows)), name=_name("rebased_s"))
    s.Projection.trend_year0 = year0
    for base, cell in (("med_trend_ge", "trend_ge"), ("med_trend_np", "trend_np")):
        s.Projection.cells[cell].formula = _trend_from(base)
    return s


class TestBesideS:
    """``result_pols``, the committed rows against S, K14's history tests, the cost trend's
    clock and T6: the tests that read ``s_model``.  T6 runs last, since it reads the K14
    rows under their References, which drops S's swept points (:func:`_spec`)."""

    def test_the_generator_counts_as_s_counts(self, s_model, tmp_path):
        """Generated from S counting 2 policies issued on a point, the count is twice S's
        at 1, and the renewal ledger the same.

        S counts 1.0 issued on every shipped point, so a generator that wrote a count read
        per policy, or a base, a share, a rated claim or an office premium scaled by the
        count, would match every committed row.  Here S's point of :data:`ISSUED_TWICE`
        counts 2.0 issued, in a copy of S's table, and its row restated at the same month
        is generated from it and from the committed S: its ``policy_count`` is twice the
        committed S's, and every opening-state column the same, bit for bit, a count of 2
        scaling S's numbers exactly.
        """
        point, month = ISSUED_TWICE
        table = _s_table().loc[[point]].assign(pols_if_init=2.0)
        twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                              name=_name("issued_twice"))
        try:
            rows = {}
            for key, s in (("one", s_model), ("two", twice)):
                built, _ = build_sec_table(_spec(((point, month),)), s)
                rows[key] = built[built["source_mth"] == month].iloc[0]
        finally:
            _release_all(twice)
            twice.close()
        one, two = rows["one"], rows["two"]
        assert two["policy_count"] == 2.0 * one["policy_count"]
        held = [c for c in STATE if not pd.isna(one[c])]
        assert held == [c for c in STATE if c != "claims_np_rated_init"], held
        for column in STATE:
            assert (two[column] == one[column]) or (pd.isna(two[column])
                                                    and pd.isna(one[column])), column
        assert one["prem_gross_mth_init"] == _point(s_model, point).prem_gross_mth(6)

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the
        spec's exempt), so it is compared here, on every twin, issued at the valuation
        date.  Every column S's report has agrees, to 1e-9 with no absolute floor, frames
        ending together, and ``pols_new_biz`` holds the count in the issue month and 0 in
        every other.  The counts and rates read no cost trend, so the shipped assumptions
        serve.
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
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of
        itself, so each committed row is compared with its S point frame by frame and cell
        by cell, at the shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item
        11): the sixteen derived rows from their months, every cell but those the cost
        trend moves (:func:`_continues_s`), which the two-clocks test holds; and the two
        rows issued later from S's issue month, every cell, the trend's among them, their
        first year being at the tables' level on either clock.  All to 1e-9 relative with
        no absolute floor but on the residuals.  The K14 rows are read from S under
        References of their own, and their tests hold them.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found, seen = [], {"derived": 0, "future": 0}
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            if kind == "twin" or not pd.isna(table.at[point_id, "source_refs"]):
                continue
            month = int(table.at[point_id, "source_mth"])
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            s_proj, sec_proj = _point(s_model, s_point), _point(sec_model, point_id)
            if kind == "derived":
                lines = _continues_s(s_proj, sec_proj, month)
            else:
                lines = _compare(s_proj, sec_proj, month, FUTURE_EXEMPT)
            found += [f"point {point_id}: {line}" for line in lines]
            seen[kind] += 1
        assert seen == {"derived": 16, "future": 2}, seen
        assert not found, found[:20]

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_the_renewal_ledger_is_read_from_the_model_point(self, sec_model, s_model):
        """The renewal ledger of the year in force is history, read and not recomputed
        (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.4, *E — the opening state*).

        ``Medical_KR_S`` rebuilds every year's bases, band mix, 무사고 share and office
        premium from the issue premium and today's tables and References, so a model that
        dropped the columns and did the same would pass the splice, since S and the splice
        recompute alike.  But each was set at a renewal, at the References then in force.
        So the K14 rows, read from S run at a 15% 비급여 trend, a 3% 급여 trend and a 6% age
        loading (:data:`K14_REFS`), are projected at the shipped References, the figures
        worked by hand:

        * the anchor mid-year 6, at 66: its bases, 21.3% and 49.9% above S's, its band
          mix, bands 4 and 5 at 0.008 and 0.010 against S's 0.015 and 0.003, and its
          office premium, 25,537.61 won against S's 18,059.36, 41.4% higher, are the
          columns', and every month of the year under way, ``t = 0 .. 5``, collects the
          column's premium and pays the commission and the maintenance expense on it,
          each reader of the column held (KRLIB-SEC-PLAN.md §4, *Settled by Term's E
          step*), and the ledger reports it; the renewal into year 7 re-rates the
          columns' bases at today's age loading and clipped trend, ``x 1.04 x 1.01`` and
          ``x 1.04 x 1.081``;
        * the anchor on its fifth anniversary, at 48: the renewal at ``t = 0`` re-rates the
          columns' bases at today's References, ``x 1.04 x 1.01``, and draws its band mix
          from the rated claim of the year just closed, 80,441.86 won against S's
          67,434.77, so the year renewed costs 20,198.41 won a month against S's 16,426.46,
          22.96% more (§6.4).
        """
        table = sec_model.Data.model_point_table()
        mid = _point(sec_model, _k14_label(table, 1, 66))
        s = _point(s_model, 1)
        assert mid.prem_ge_base(6) == mid.prem_ge_base_init()
        assert mid.prem_np_base(6) == mid.prem_np_base_init()
        above = (mid.prem_ge_base(6) / s.prem_ge_base(6) - 1.0,
                 mid.prem_np_base(6) / s.prem_np_base(6) - 1.0)
        assert above == pytest.approx((0.2132, 0.4987), abs=5e-5)
        bands = [mid.band_share(6, b) for b in range(1, 6)]
        assert bands == [mid.cells[f"band_share_{b}_init"]() for b in range(1, 6)]
        assert bands[3:] == pytest.approx([0.008, 0.010], abs=1e-15)
        assert [s.band_share(6, b) for b in (4, 5)] == pytest.approx([0.015, 0.003],
                                                                    abs=1e-15)
        assert mid.noclaim_share(6) == mid.noclaim_share_init()
        assert mid.prem_gross_mth(6) == mid.prem_gross_mth_init() == pytest.approx(
            25537.61, abs=0.005)
        assert s.prem_gross_mth(6) == pytest.approx(18059.36, abs=0.005)
        for t in range(6):
            assert mid.premiums(t) == pytest.approx(
                mid.prem_gross_mth_init() * mid.pols_if(t), rel=1e-15), t
            assert mid.commissions(t) == mid.comm_rate * mid.premiums(t), t
            assert mid.expenses(t) == mid.expense_maint_rate * mid.premiums(t), t
        assert mid.result_prem().at[6, "prem_gross_mth"] == mid.prem_gross_mth_init()
        assert mid.prem_ge_base(7) == pytest.approx(
            mid.prem_ge_base_init() * 1.04 * 1.01, rel=1e-15)
        assert mid.prem_np_base(7) == pytest.approx(
            mid.prem_np_base_init() * 1.04 * 1.081, rel=1e-15)
        renewed = _point(sec_model, _k14_label(table, 1, 48))
        assert renewed.prem_ge_base(5) == pytest.approx(
            renewed.prem_ge_base_init() * 1.04 * 1.01, rel=1e-15)
        assert renewed.claims_np_rated_pp(4) == renewed.claims_np_rated_init()
        assert renewed.claims_np_rated_init() == pytest.approx(80441.86, abs=0.005)
        assert s.claims_np_rated_pp(4) == pytest.approx(67434.77, abs=0.005)
        data, m = renewed.data, renewed.shape_mean()
        claims = [float(data.shape_amount()[i]) / m * renewed.claims_np_rated_init()
                  for i in range(data.shape_count())]
        bands = [1 if c <= 0.0 else 2 if c < renewed.band_thr_3 else 3
                 if c < renewed.band_thr_4 else 4 if c < renewed.band_thr_5 else 5
                 for c in claims]
        drawn = [sum(float(data.shape_share()[i]) for i in range(len(bands))
                     if bands[i] == b) for b in range(1, 6)]
        assert [renewed.band_share(5, b) for b in range(1, 6)] == drawn
        assert renewed.prem_gross_mth(5) == pytest.approx(20198.41, abs=0.005)
        assert s.prem_gross_mth(5) == pytest.approx(16426.46, abs=0.005)
        assert renewed.prem_gross_mth(5) / s.prem_gross_mth(5) - 1.0 == pytest.approx(
            0.2296, abs=5e-5)

    # Each Reference the history test moves at the valuation date, which the year under way
    # must not read and the year renewed after it must: the 무사고 할인; the discount cap,
    # at 1%, which binds on the next renewal's mix at the valuation date's cost level, where
    # the shipped 5% does not; band 2's relativity, the one band every year's mix holds
    # beside the no-claim mass; the age loading; and the 비급여 trend.
    MOVED = (("noclaim_disc", 0.05), ("reld_disc_cap", 0.01), ("reld_r2", 1.5),
             ("age_load", 0.10), ("med_trend_np", 0.15))

    @pytest.mark.parametrize("ref, value", MOVED, ids=[m[0] for m in MOVED])
    def test_a_reference_moved_at_the_valuation_date_reprices_no_renewal_already_made(
            self, sec_model, ref, value):
        """A Reference moved at the valuation date reprices the renewals from it on alone
        (K14; KRLIB-SEC-PLAN.md §6.4, *Decided* 2).

        The year under way on the anchor valued at 65 was renewed before the valuation
        date, at the References then in force, and its office premium is the column's.  So
        with :data:`MOVED`'s Reference moved at the valuation date, every month of it,
        ``t = 0 .. 6``, still collects the column's premium, and its bases, its band mix and
        its 무사고 share are the columns', where ``Medical_KR_S``'s form, recomputing the
        year from the carried ledger at today's References, would reprice it: by 2.8% for a
        무사고 할인 of 5% (§6.4).  The renewal into year 7, at ``t = 7``, is made at the
        moved value, and so differs from the shipped model's.
        """
        model = mx.read_model(model_path(SEC), name=_name("moved"))
        try:
            setattr(model.Projection, ref, value)
            label = _label(sec_model.Data.model_point_table(), "derived", 1, 65)
            p, q = _point(model, label), _point(sec_model, label)
            assert p.prem_gross_mth(6) == p.prem_gross_mth_init() == q.prem_gross_mth(6)
            for t in range(7):
                assert p.premiums(t) == q.premiums(t), t
            for cell in ("prem_ge_base", "prem_np_base", "noclaim_share"):
                assert p.cells[cell](6) == q.cells[cell](6), cell
            assert [p.band_share(6, b) for b in range(1, 6)] == [
                q.band_share(6, b) for b in range(1, 6)]
            assert p.prem_gross_mth(7) != q.prem_gross_mth(7)
            if ref == "noclaim_disc":
                recomputed = ((p.prem_ge_base(6) + p.prem_np_base(6) * p.reld_avg(6))
                              * (1.0 - value * p.noclaim_share(6)))
                assert recomputed / p.prem_gross_mth(6) - 1.0 == pytest.approx(0.0281,
                                                                              abs=5e-5)
            del p, q
        finally:
            _release_all(model)
            model.close()

    def test_a_renewal_at_the_valuation_date_is_made_at_today_s_references(self, sec_model,
                                                                          s_model):
        """A renewal in the valuation month is the projection's first event (D6).

        The anchor valued at 60, its fifth anniversary: the opening state is measured
        before any month-0 event, and the renewal is one, made at today's References, as on
        a point issued then (USLIB-SEC-PLAN.md D6, precised at its M7;
        UKLIB-SEC-PLAN.md §6.1, *Record — the anniversary at the valuation date*).  So its
        count is S's at month 60, after the decline of month 59; it carries no office
        premium, year 5's ledger instead, and the rated claim of year 5, S's; and at the
        shipped References the year it renews into is S's year 6, its bases, band mix and
        office premium S's to the bit.  The blank office premium reads 0.0 beside its flag,
        0, which ``prem_gross_held`` asks (USLIB-SEC-PLAN.md R8).  With the 무사고 할인
        moved to 5% at the valuation date, the year renewed at ``t = 0`` is priced at it,
        where the point valued at 65, mid-year 6, keeps the column's premium; and with the
        rated claim of the year just closed written 0, every contract renews into 1단계.
        """
        p, s = _row(sec_model, "derived", 1, 60), _point(s_model, 1)
        assert p.policy_count() == s.pols_if(60)
        assert p.prem_gross_mth_init() == 0.0 and not p.prem_gross_held(6)
        assert p.data.has_prem_gross_mth_init()[p.idx] == 0
        assert p.claims_np_rated_init() == s.claims_np_rated_pp(5)
        assert p.claims_np_rated_pp(5) == p.claims_np_rated_init()
        for cell in ("prem_ge_base", "prem_np_base", "noclaim_share", "reld_avg",
                     "prem_gross_mth"):
            assert p.cells[cell](6) == s.cells[cell](6), cell
        assert [p.band_share(6, b) for b in range(1, 6)] == [
            s.band_share(6, b) for b in range(1, 6)]
        label = _label(sec_model.Data.model_point_table(), "derived", 1, 60)
        model = mx.read_model(model_path(SEC), name=_name("renewal"))
        try:
            model.Projection.noclaim_disc = 0.05
            q = _point(model, label)
            assert q.prem_gross_mth(6) == pytest.approx(
                (q.prem_ge_base(6) + q.prem_np_base(6) * q.reld_avg(6))
                * (1.0 - 0.05 * q.noclaim_share(6)), rel=1e-15)
            assert q.prem_gross_mth(6) > p.prem_gross_mth(6)
            del q
        finally:
            _release_all(model)
            model.close()

    def test_the_rated_claim_of_the_year_closed_is_read_from_the_model_point(
            self, sec_model, tmp_path):
        """The renewal at ``t = 0`` draws its band mix from the rated claim the point
        carries, and a year under way expects its own from the tables (K14; §6.4).

        The band mix of a renewal is memoryless: it is drawn from the rated 비급여 claim of
        the year before alone.  On an anniversary that year closed before the valuation
        date, and its claim is history, read from the column, where ``Medical_KR_S``
        expects it from today's tables.  On the anchor valued at 60, the column written 0,
        a year with no rated claim, every contract renews into 1단계: band 1's share is 1,
        the 무사고 share of year 6 is year 5's band 1 alone, and the renewed premium moves,
        2.2 to 13.9% across §6.4's rows.  On the anchor valued at 65, mid-year, the column
        is blank and no formula reads it: the claim of the year under way, from which the
        renewal into year 7 draws its mix, is expected from the tables, at the valuation
        date's cost level, the blank read as 0.0 beside its flag, 0, which
        ``claims_np_rated_pp`` asks first (USLIB-SEC-PLAN.md R8).
        """
        label = _label(_committed(), "derived", 1, 60)
        model = _read_edited(tmp_path, _set("claims_np_rated_init", [label], 0.0))
        try:
            p, q = _point(model, label), _point(sec_model, label)
            assert p.claims_np_rated_pp(5) == 0.0
            assert [p.band_share(6, b) for b in range(1, 6)] == [1.0, 0.0, 0.0, 0.0, 0.0]
            assert p.noclaim_share(6) == p.band_share_1_init()
            assert p.prem_ge_base(6) == q.prem_ge_base(6)
            assert p.prem_gross_mth(6) != q.prem_gross_mth(6)
            del p, q
        finally:
            _release_all(model)
            model.close()
        mid = _row(sec_model, "derived", 1, 65)
        assert mid.claims_np_rated_init() == 0.0
        assert mid.data.has_claims_np_rated_init()[mid.idx] == 0
        assert mid.claims_np_rated_pp(6) == pytest.approx(
            (1.0 - mid.reld_exempt_share) * mid.claims_np_pp(6), rel=1e-15)
        assert mid.trend_np(6) == 1.0

    def test_the_noclaim_share_of_the_year_under_way_is_read_from_the_model_point(
            self, sec_model, s_model, tmp_path):
        """The 무사고 share of the year under way is the point's, read and not recomputed
        (K14; KRLIB-SEC-PLAN.md §4, *Settled by Term's E step*: each reader of a history
        column held by a K14 test).

        ``Medical_KR_S`` rebuilds each year's share from the two years' band-1 shares, the
        no-claim mass of its claim-shape table, which no Reference moves, so the column on
        every committed row is the share ``Medical_KR_S`` gives, 0.531458 from year 3, and
        a model that rebuilt it would pass every test that reads it as written.  Written
        0.3 on the anchor valued at 65, mid-year 6, the year under way reports 0.3 in
        ``result_prem``, where ``Medical_KR_S``'s year 6 holds 0.531458; its office premium
        is the column's, fixed at the renewal that opened the year, which no share moves;
        and the next year's share is drawn from the band-1 shares, the column's year 6 and
        year 7's, as ``Medical_KR_S`` draws it, unmoved.
        """
        label = _label(_committed(), "derived", 1, 65)
        model = _read_edited(tmp_path, _set("noclaim_share_init", [label], 0.3))
        try:
            p, q = _point(model, label), _point(sec_model, label)
            assert p.noclaim_share(6) == 0.3 == p.result_prem().at[6, "noclaim_share"]
            assert q.noclaim_share(6) == _point(s_model, 1).noclaim_share(6) != 0.3
            assert p.prem_gross_mth(6) == q.prem_gross_mth(6) == p.prem_gross_mth_init()
            assert p.noclaim_share(7) == q.noclaim_share(7) == (
                p.band_share_1_init() * p.band_share(7, 1))
            del p, q
        finally:
            _release_all(model)
            model.close()

    # ---------------------------------------------------------------------------
    # The cost trend's clock

    def test_the_cost_trend_runs_on_the_valuation_clock(self, sec_model, s_model,
                                                        tmp_path):
        """The tables are the valuation date's cost level, for every point alike (D7;
        KRLIB-SEC-PLAN.md §6.4, *Decided* 1).

        ``trend_ge(y)`` and ``trend_np(y)`` are ``(1 + g k)^(y - entry_year())`` on every
        committed point and in every year of its frame, 1 in the year its books open at,
        the year under way or renewing at the valuation date, where ``Medical_KR_S``'s is
        ``(1 + g k)^(y - 1)``, its tables each contract's first-year level.  So a row
        restated in force departs from S by design: the anchor valued at 65 claims 21.4%
        less over its remaining frame than S from month 65, and collects 0.35% less in
        premium, through the band mix alone (§6.4, *D7*).

        The identity that holds it is S re-based: ``Medical_KR_S`` with its trends'
        exponents counted from the policy year the row's books open at (:func:`_rebased_s`)
        is what this model computes at the shipped trends.  Each of :data:`CLOCK_ROWS` is
        restated by the generator from S so re-based, opened with the state that run
        carries into its month, and read here at the shipped References: it continues the
        re-based S from its month in every cell, the trends', the claims', the band mix's
        and the office premium's among them, frame by frame and cell by cell, as the splice
        compares (:func:`_compare`).  Among them the corridor's two clips: the cell outside
        국민건강보험 re-rates its rider by 25%, its trend of 36.45% clipped above, and the
        anchor at a trend multiplier of -4 by -25%, its -32.4% clipped below.  A future row
        is ``Medical_KR_S`` itself at the shipped trend, which the committed rows' test
        holds.
        """
        for p in (projection(sec_model, key) for key in point_keys(sec_model)):
            e = p.entry_year()
            for y in range(e, p.policy_year(p.proj_len() - 1) + 1):
                for cell, g in (("trend_ge", p.med_trend_ge), ("trend_np", p.med_trend_np)):
                    assert p.cells[cell](y) == (1.0 + g * p.trend_mult()) ** (y - e), (
                        p.point_id(), cell, y)
            assert p.trend_ge(e) == 1.0 == p.trend_np(e)
        mid, s = _row(sec_model, "derived", 1, 65), _point(s_model, 1)
        frame = range(mid.proj_len())
        claims = (sum(mid.claims(t, mid.ALL) for t in frame)
                  / sum(s.claims(65 + t) for t in frame))
        premiums = (sum(mid.premiums(t) for t in frame)
                    / sum(s.premiums(65 + t) for t in frame))
        assert claims - 1.0 == pytest.approx(-0.21435, abs=5e-6)
        assert premiums - 1.0 == pytest.approx(-0.00353, abs=5e-6)
        by_year = {}
        for p, d in CLOCK_ROWS:
            by_year.setdefault(d // 12 + 1, []).append((p, d))
        clipped = set()
        for year0, rows in sorted(by_year.items()):
            s = _rebased_s(tmp_path / f"s{year0}", year0)
            sec = None
            try:
                built, _ = build_sec_table(_spec(rows), s)
                sec = mx.read_model(_sec_inputs(tmp_path / f"sec{year0}", built),
                                    name=_name("clock"))
                for p, d in rows:
                    sp = projection(s, _key(s, p))
                    _sweep_s(sp)
                    q = _row(sec, "derived", p, d)
                    assert q.entry_year() == year0, (p, d)
                    assert _compare(sp, q, d, SPLICE_EXEMPT) == [], (p, d)
                    clipped.add(q.basis_incr_np(year0 + 1))
                    del sp, q
            finally:
                for model in (sec, s):
                    if model is not None:
                        _release_all(model)
                        model.close()
        assert {0.25, -0.25} <= clipped, clipped

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only Medical_KR_S is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table, the
        계약해당일 (policy anniversary) and the year the books open at.  The symbol map in
        it maps every cell running in force adds, which are exactly the cells
        ``Medical_KR_S`` lacks, and names nothing the model lacks: every name in it is a
        cell or a Reference.  No row of a simple table in any docstring puts text between
        two of its columns (:func:`_table_overruns`), which would drop the table from the
        rendered page.  And no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, "계약해당일",
                       "entry_year"):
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
        assert not stale, f"docstrings that describe Medical_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a
        table reaches both models, and the two can never drift apart.  There is no
        companion.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE}

    # ---------------------------------------------------------------------------
    # T6 -- regeneration, last: the K14 rows are read under their References

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` is what Medical_KR_S and its table generate today.

        Every row and column, the text cells and the ten opening-state columns included,
        the K14 rows read under their References among them: an edit to an S row the table
        copies or derives from, or to an S formula a row's state is read from, fails here
        until ``python tools/gen_sec_points.py Medical_KR_SEC`` regenerates it, in the same
        commit.  Text and integers compare exactly, and a float by its value, to 1e-12,
        because the text the writer picks for a computed float depends on the platform's
        parser (§5).  It runs last in its class: reading the K14 rows sets their References
        on S, which drops every point S had swept.
        """
        assert check_generated(SEC, s_model=s_model) == []


# ---------------------------------------------------------------------------
# The C step's representation (KRLIB-SEC-PLAN.md §6.4, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing, a kind
# and a severity stream are int codes, and the claims totals are a code of their own (R9,
# R12); every cell of a text or a float Medical_KR_S kept is written out where it is read
# (R14); and every sum Medical_KR_S takes with Python's sum is written out as the loop sum
# runs, its pandas sum computed in Data in pandas' order.  These tests hold the
# representation in modelx, with no compiler: the compiled section after the fingerprint
# holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The claims totals, the severity means, the surcharge pool and the two residuals'
# sums sum their terms as Medical_KR_S's sum() does, written out, so they are S's bits only
# where sum() compensates.  Python 3.11's sum() adds left to right, and there S's sums part
# from these in many of their months and years: the bit tests hold the rest and skip the
# bits there, with this reason.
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


def _variant_twins(tmp_path, edits=None):
    """S on its table with the :data:`VARIANTS` appended, read from a copy, and SEC on the
    twins the generator builds of it, each S point's issued at the valuation date under
    its own ``point_id``, the other inputs changed by ``edits`` in both, as
    :func:`kr_sec_support.temp_inputs` takes them: ``(s, sec)``, both for the caller to
    release and close."""
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants(), edits=edits),
                      name=_name("twins_s"))
    twins, companions = build_sec_table(_spec(), s)
    assert companions == {}
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, edits), name=_name("twins"))
    return s, sec


# The kinds Medical_KR_S totals, in its order: its claims(t)'s and claims_ann_pp(y)'s sums
# run over these, and claims(t, ALL) and claims_ann_pp(y, ALL) over their codes.
S_STREAMS = ("ge_in", "ge_out", "np_in", "np_room", "np_out", "physio", "inject", "mri")

# Rows on which a claims total's order shows, of the test's own making, since none of the
# committed points, the twins and the variants is one (JPLIB-SEC-PLAN.md §4, *Decided at
# the reviews of M10, M4 and Term's pool* and *at the review of M5*; M2's review, finding
# 4): the twin of S point 1 under References every point accepts, the clinic tier's
# deductible a few ulps below the top 급여 visit cost, 250,000, which moves the last bits of
# the 급여 outpatient kind, the injection and MRI sub-limits at 0 and the physiotherapy
# sub-limit so small that the 3대비급여 kind, that limit, is near 2^-106 of the total, a
# term whose half ulps the compensation carries.  In the valuation month the five kinds,
# about 1,116, 1,128, 1,574, 1,717 and 5.1e-29 won, sum in S's order to
# 0x1.59fd25c518145p+12 and in the reverse to ...44p+12; and in policy year 1 the annual
# kinds, at a physiotherapy limit of 8.2e-28, to 0x1.037ddc53d20f3p+16 and ...f2p+16
# (M10's search, on the compiled model).  Every check is True on each.
ORDER_MONTH_REFS = {"ded_clinic": 249999.99999999948, "limit_physio": 6.153115060723892e-28,
                    "limit_inject": 0.0, "limit_mri": 0.0}
ORDER_YEAR_REFS = {"ded_clinic": 249999.99999999983, "limit_physio": 8.204153414298523e-28,
                   "limit_inject": 0.0, "limit_mri": 0.0}


def test_the_claims_totals_are_s_totals_bit_for_bit(sec_model, tmp_path):
    """``claims(t, ALL)`` and ``claims_ann_pp(y, ALL)`` are ``Medical_KR_S``'s ``claims(t)``
    and ``claims_ann_pp(y)``, its ``sum``, to the last bit.

    S totals its five kinds with Python's ``sum``, which compensates from Python 3.12, and
    five are non-zero in most months, where a total added left to right parts from ``sum``'s
    in its last bit (KRLIB-SEC-PLAN.md §6.4, *C*, *Sums*).  So each total here is ``sum``'s
    loop written out (``Projection.claims``, ``Projection.claims_ann_pp``,
    USLIB-SEC-PLAN.md R12).  First what rests on no ``sum``: in every month of every
    committed point's frame and the month after it, and of every twin of S's points and of
    the nine variants (:func:`_variant_twins`), the kinds non-zero together are counted,
    and the month's total is compared by ``float.hex`` with the row's own five kinds added
    as ``sum`` adds them from 3.12, written out in this test (:func:`_compensated`); and so
    is the annual total in every policy year of each frame.  None, two, four and five
    kinds are non-zero in some month each, which is asserted, so that the count is no
    vacuous one.  And on the rows of :data:`ORDER_MONTH_REFS` and :data:`ORDER_YEAR_REFS`,
    where the order shows: the five kinds, asserted non-zero, every check True, and each
    total S's order written out, by ``float.hex``, the same kinds in the reverse order
    asserted to part from it, so that a total summed in another order fails here.  Then,
    where ``sum()`` compensates, each total on every twin is compared with S's own by
    ``float.hex``, and a plain sum of S's kinds must part from S's total in some month and
    in some year, so that the comparison can fail.  T1 compares the totals to 1e-9; this
    compares their bits.

    On Python 3.11 (:data:`SUM_COMPENSATES`) S's ``sum`` adds left to right and parts from
    this model's totals where three kinds or more are non-zero: there the counts and the
    totals against their rows' own kinds are held, and the twins' bits skip, naming Python
    3.11 (:data:`SUM_311`).
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS]
    assert kinds == list(range(5)) and total == 5, (kinds, total)
    found, counts = [], {n: 0 for n in range(6)}
    s, sec = _variant_twins(tmp_path)
    try:
        for model in (sec_model, sec):
            table = model.Data.model_point_table()
            for key, label in zip(point_keys(model), table.index):
                p = projection(model, key)
                for t in range(p.proj_len() + 1):
                    values = [p.claims(t, kind) for kind in kinds]
                    counts[sum(v != 0.0 for v in values)] += 1
                    if p.claims(t, total).hex() != float(_compensated(values)).hex():
                        found.append(f"{model.name} point {label}, t = {t}: "
                                     f"{p.claims(t, total)!r}, the kinds' sum "
                                     f"{_compensated(values)!r}")
                for y in range(p.entry_year(), p.policy_year(p.proj_len() - 1) + 1):
                    values = [p.claims_ann_pp(y, kind) for kind in kinds]
                    if p.claims_ann_pp(y, total).hex() != float(_compensated(values)).hex():
                        found.append(f"{model.name} point {label}, y = {y}: "
                                     f"{p.claims_ann_pp(y, total)!r}, the kinds' sum "
                                     f"{_compensated(values)!r}")
                if model is sec:
                    _release(model, key)
        order = mx.read_model(model_path(SEC), name=_name("order"))
        try:
            for refs, kind in ((ORDER_MONTH_REFS, "claims"), (ORDER_YEAR_REFS, "claims_ann_pp")):
                for ref, value in refs.items():
                    setattr(order.Projection, ref, value)
                p = _row(order, "twin", 1, 0)
                paid = [p.cells[kind](0 if kind == "claims" else 1, k) for k in kinds]
                in_order, reverse = (float(_compensated(paid)),
                                     float(_compensated(paid[::-1])))
                have = p.cells[kind](0 if kind == "claims" else 1, total)
                if have.hex() != in_order.hex():
                    found.append(f"the order's row, {kind}: {have!r}, S's order "
                                 f"{in_order!r}")
                checks = [p.cells[c]() for c in CHECK_CELLS]
                assert (all(v != 0.0 for v in paid) and all(checks)
                        and reverse.hex() != in_order.hex()), (kind, paid, checks)
                del p
                _release_all(order)
        finally:
            _release_all(order)
            order.close()
        assert all(counts[n] > 0 for n in (0, 2, 4, 5)), counts
        assert not found, found[:10]
        _hold_the_sums_bits()
        bits, plain = [], {"claims": 0, "claims_ann_pp": 0}
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            sp.result_cf()
            sp.result_prem()
            for t in range(sp.proj_len()):
                want = sp.claims(t)
                if p.claims(t, total).hex() != float(want).hex():
                    bits.append(f"point {label}, t = {t}: {p.claims(t, total)!r}, S "
                                f"{want!r}")
                plain["claims"] += float(_plain(sp.claims(t, k) for k in KINDS)) != want
            for y in range(1, sp.policy_year(sp.proj_len() - 1) + 1):
                want = sp.claims_ann_pp(y)
                if p.claims_ann_pp(y, total).hex() != float(want).hex():
                    bits.append(f"point {label}, y = {y}: {p.claims_ann_pp(y, total)!r}, S "
                                f"{want!r}")
                plain["claims_ann_pp"] += (float(_plain(sp.claims_ann_pp(y, k)
                                                        for k in KINDS)) != want)
            _release(sec, key)
        assert not bits, bits[:10]
        assert all(plain.values()), f"a plain sum of S's kinds parts from S's in none: {plain}"
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# Rows on which a sum passes the largest float, as (case, S's table and SEC's, each changed
# at S point 1 and its twin, point 1, the input files' edits, the References, the cells
# compared), every value accepted (M2's review, finding 3; JPLIB-SEC-PLAN.md §4, *Decided
# at the review of M8*: a total's compensation is held at an infinite total).  The
# physiotherapy and MRI streams at a cost of 1e308 a point on the point at a utilisation
# 1,000 times the table's, their sub-limits at 1e308: each class's claim passes the largest
# float and is held at its sub-limit, and the 3대비급여 kind, their plain sum, is infinite
# in most months and policy years, the other kinds finite; the injection stream is left as
# shipped, whose carve-out into the 비급여 outpatient kind would make it infinite too and
# the main limit's factor NaN.  And the ge_in stream's costs at the largest float, its
# first probability 5e-13 above its shipped 0.40, within sev_prob_tol, so that its mean
# passes the largest float, each of its terms finite.  A count large enough to take the
# claims past the largest float takes each kind there first: a kind is the count times the
# annual claim, divided by 12, so the kinds of a finite product sum to a quarter of the
# largest float at most.  Past the largest float the carried error is NaN or infinite,
# and added back it would turn the infinite sum into NaN.
def _three_at_1e308(table):
    """*severity_table.csv* with every point of the physiotherapy and MRI streams at a cost
    of 1e308."""
    two = table["stream"].isin(("physio", "mri"))
    return table.assign(cost=table["cost"].astype(float).where(~two, 1e308))


def _overflowing_mean(table):
    """*severity_table.csv* with the ge_in stream's costs at the largest float and its
    first probability 5e-13 above its shipped 0.40."""
    stream = table["stream"] == "ge_in"
    first = stream & (table["point"] == 1)
    return table.assign(cost=table["cost"].astype(float).where(~stream, sys.float_info.max),
                        prob=table["prob"].where(~first, 0.40 + 5e-13))


def _pool_shape(table):
    """*claim_shape_table.csv* of two buckets, no claim-free one: shares 0.3 and
    0.7000000005, summing to 1 + 5e-10 within ``shape_tol``, at claims of 1,000 and 2,000
    won, which the model reads as multiples of their mean."""
    return pd.DataFrame({
        "bucket": [0, 1], "claim_amount": [1000.0, 2000.0], "share": [0.3, 0.7000000005],
        "provenance": ["[std] a claim-shape table of the test's own making"] * 2,
    })[list(table.columns)]


# The surcharge pool's row: the claim-shape table of _pool_shape, the thresholds at 1, 1
# and 50,000 won, which put its two buckets in bands 4 and 5 in policy years 2 to 6, and
# every relativity at the largest float, each a value the frame accepts.  In those years
# the pool's two terms are finite, about 5.4e307 and 1.3e308, and their sum, S's
# reld_surcharge, infinite (the review of M10, finding 4).
POOL_INF_REFS = {"reld_r2": sys.float_info.max, "reld_r3": sys.float_info.max,
                 "reld_r4": sys.float_info.max, "reld_r5": sys.float_info.max,
                 "band_thr_3": 1.0, "band_thr_4": 1.0, "band_thr_5": 50000.0}


INFINITE = [
    ("the 3대비급여 past the largest float", {"util_mult": 1000.0},
     {SEV: _three_at_1e308}, {"limit_physio": 1e308, "limit_mri": 1e308},
     ("claims", "claims_ann_pp")),
    ("a stream's mean past the largest float", {}, {SEV: _overflowing_mean}, {},
     ("sev_mean",)),
    ("the surcharge pool past the largest float", {}, {SHAPE: _pool_shape}, POOL_INF_REFS,
     ("reld_surcharge",)),
]


def _at_point_1(table, changes):
    """``table`` with ``changes``, {column: value}, written at the row labelled 1."""
    table = table.copy()
    for column, value in changes.items():
        table[column] = table[column].astype(object)
        table.at[1, column] = value
    return table


def _infinite_pair(tmp_path, changes, edits, refs):
    """S and SEC on their committed tables with ``changes`` at S point 1 and its twin, the
    inputs changed by ``edits`` and the References set to ``refs`` in both: ``(s, sec)``,
    for the caller to release and close."""
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_at_point_1(_s_table(), changes),
                                  edits=edits), name=_name("infinite_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _at_point_1(_committed(), changes),
                                    edits), name=_name("infinite"))
    for model in (s, sec):
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
    assert _label(_committed(), "twin", 1, 0) == 1
    return s, sec


def _infinite_rows(sp, p, cells):
    """The values the infinite case compares, as (what, S's, this model's, the terms
    finite): each month's claims total, each policy year's, the ge_in stream's mean, and
    each policy year's surcharge pool."""
    rows = []
    if "claims" in cells:
        for t in range(sp.proj_len()):
            kinds = [p.claims(t, _code(p, kind)) for kind in KINDS]
            rows.append((f"t = {t}", sp.claims(t), p.claims(t, p.ALL),
                         all(math.isfinite(k) for k in kinds)))
    if "claims_ann_pp" in cells:
        for y in range(1, sp.policy_year(sp.proj_len() - 1) + 1):
            kinds = [p.claims_ann_pp(y, _code(p, kind)) for kind in KINDS]
            rows.append((f"y = {y}", sp.claims_ann_pp(y), p.claims_ann_pp(y, p.ALL),
                         all(math.isfinite(k) for k in kinds)))
    if "sev_mean" in cells:
        code = p.SEV_GE_IN
        terms = [float(p.data.sev_cost()[code, i]) * float(p.data.sev_prob()[code, i])
                 for i in range(p.data.sev_count()[code])]
        rows.append(("sev_mean(ge_in)", sp.sev_mean("ge_in"), p.sev_mean(code),
                     all(math.isfinite(x) for x in terms)))
    if "reld_surcharge" in cells:
        for y in range(1, sp.policy_year(sp.proj_len() - 1) + 1):
            terms = [p.band_share(y, b) * p.band_relativity(b) for b in (2, 3, 4, 5)]
            rows.append((f"pool y = {y}", sp.reld_surcharge(y), p.reld_surcharge(y),
                         all(math.isfinite(x) for x in terms)))
    return rows


@pytest.mark.parametrize("case, changes, edits, refs, cells", INFINITE,
                         ids=[c[0] for c in INFINITE])
def test_the_sums_are_s_sums_at_an_infinite_total(tmp_path, case, changes, edits, refs,
                                                  cells):
    """Where a sum passes the largest float, it is ``Medical_KR_S``'s ``sum``, an infinity.

    Each sum written out adds back its carried error unless that is not a finite number, as
    Python's ``sum`` does: past the largest float the error is NaN or infinite, and added
    back it would turn the infinite sum into NaN.  So on the twin of S point 1, and on S's
    point, on the rows of :data:`INFINITE`: the month's and the year's claims totals are
    compared with S's ``claims(t)`` and ``claims_ann_pp(y)`` in every month and year of the
    frame, by ``float.hex`` and by ``repr`` where either is not a finite number, an
    infinite total in some month and some year asserted, so that the case is the one it
    names, and to 1e-12 elsewhere, which the totals' bit test holds to the bit; the ge_in
    stream's mean with S's, infinite, each of its terms finite; and the surcharge pool
    with S's ``reld_surcharge(y)`` in every policy year, alike, infinite in some year whose
    four terms are each finite.  On any Python: S's ``sum`` gives the infinity whether it
    adds left to right or compensates.  The compiled section holds the compiled loops on
    the same rows.
    """
    s, sec = _infinite_pair(tmp_path, changes, edits, refs)
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        rows = _infinite_rows(sp, p, cells)
        apart = [f"{what}: {have!r}, S {want!r}" for what, want, have, _ in rows
                 if (math.isfinite(want) and math.isfinite(have)
                     and have != pytest.approx(want, rel=1e-12))
                 or (not (math.isfinite(want) and math.isfinite(have))
                     and (float(want).hex(), repr(want)) != (float(have).hex(),
                                                              repr(have)))]
        infinite = {what.split(" ")[0] for what, _, have, _ in rows if math.isinf(have)}
        assert not apart, (case, apart[:10])
        if "sev_mean" in cells:
            assert rows[-1][3] and math.isinf(rows[-1][2]), rows[-1]
        elif "reld_surcharge" in cells:
            assert any(math.isinf(have) and finite for _, _, have, finite in rows), rows
        else:
            assert infinite == {"t", "y"}, (case, infinite)
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# The severity table of the sums' test, the mean's order and compensation showing on
# streams of the test's own making, since every shipped stream sums alike in either order,
# compensated or not: the mri stream four points of probability 0.25 at costs 4, 2^-51,
# 2^-104 and 2^-104, products 1, 2^-53, 2^-106 and 2^-106, which sum in S's order,
# compensated, to 1.0 and in the reverse to 1 + 2^-52 (JPLIB-SEC-PLAN.md §4, *Decided at
# the reviews of M10, M4 and Term's pool*); and the physio stream four points of
# probability 0.25 at costs 4, 2^-51, 2^-51 and 0, products 1, 2^-53, 2^-53 and 0, which
# sum compensated to 1 + 2^-52 and plain to 1.0.  Each cost is zero or more and each
# stream's probabilities sum to 1, as Data holds them.
_STREAMS_APART = {"mri": (4.0, 2.0 ** -51, 2.0 ** -104, 2.0 ** -104),
                  "physio": (4.0, 2.0 ** -51, 2.0 ** -51, 0.0)}


def _streams_apart(table):
    """*severity_table.csv* with the mri and physio streams of :data:`_STREAMS_APART`."""
    kept = table[~table["stream"].isin(tuple(_STREAMS_APART))]
    rows = [{"stream": stream, "point": i + 1, "cost": cost, "prob": 0.25,
             "provenance": "[std] a stream of the test's own making"}
            for stream, costs in _STREAMS_APART.items() for i, cost in enumerate(costs)]
    return pd.concat([kept, pd.DataFrame(rows)], ignore_index=True)[list(table.columns)]


# The claim-shape table of the sums' test: the shipped table with each share moved by 50
# ulps or fewer, so that its shares' sum and their relative amounts' sum, both
# check_claim_shape_resid's, part from a plain sum, and so do the five band shares'
# sum, check_band_shares_resid's, in policy years 2 to 6 of the twin of S point 1, the
# residuals within their tolerances (M10's search; JPLIB-SEC-PLAN.md §4, *Decided at the
# review of M5*: a compensated sum is searched for on rows of the test's own making).  As
# shipped, no residual's sum parts from a plain sum on any twin.
_SHARES_APART = ("0x1.75410f94c87b0p-1", "0x1.69b9d7fd82751p-7", "0x1.254a3c64345dfp-6",
                 "0x1.8e5c4eb56fb8dp-5", "0x1.b0941c8216c4bp-5", "0x1.cde7ea5f84cb7p-5",
                 "0x1.0f47304039a9ep-4", "0x1.0624dd2f1a9f1p-7", "0x1.cac083126e96bp-8",
                 "0x1.89374bc6a7f0ep-9")


def _shares_apart(table):
    """*claim_shape_table.csv* with the shares of :data:`_SHARES_APART`, each within 50
    ulps of the shipped one."""
    shares = [float.fromhex(h) for h in _SHARES_APART]
    assert all(abs(a - b) <= 50 * math.ulp(b) for a, b in zip(shares, table["share"]))
    return table.assign(share=shares)


# The relativities under which the surcharge pool's order shows, on the twin of S point 1
# in policy year 4, its bands 2 to 5 all occupied, the 5단계 relativity near 2^-106 of the
# pool: the four products sum in S's order to 0x1.28f29d7bb4d9dp-2 and in the reverse to
# ...9cp-2 (M10's search).  Each is zero or more and finite, as the frame holds them.
ORDER_POOL_REFS = {"reld_r2": 1.0, "reld_r3": 2.000000108379936,
                   "reld_r4": 3.0000003648874554, "reld_r5": 5.17689969051289e-31}
ORDER_POOL_YEAR = 4


# The claim-shape table and thresholds on which the residuals' sums' order shows, on the
# twin of S point 1 (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's
# pool*; the review of M10, finding 8): shares 1, 2^-53, 2^-106 and 2^-106 in the file's
# order, at claims of 0, 1,000, 2,000 and 3,000 won, and the thresholds at 8e20, 1.3e21
# and 2e21, which put the last three buckets in bands 2, 3 and 4 in policy years 2 to 5
# (ORDER_RESID_YEARS), every value accepted and every check True.  The claim-shape
# residual's sums, and the band shares' sum in each of those years, compensated in S's
# order, come to 1 and the residual to 0.0; in the reverse, from the last bucket or band 5
# down, to 1 + 2^-52 and the residual to 2^-52.  S's plain sum, on Python 3.11, gives 0.0
# there too, so the two hold on any Python.
_ORDER_SHARES = (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)
ORDER_RESID_REFS = {"band_thr_3": 8e20, "band_thr_4": 1.3e21, "band_thr_5": 2e21}
ORDER_RESID_YEARS = (2, 3, 4, 5)


def _order_shape(table):
    """*claim_shape_table.csv* of the four buckets of :data:`_ORDER_SHARES`."""
    return pd.DataFrame({
        "bucket": [0, 1, 2, 3], "claim_amount": [0.0, 1000.0, 2000.0, 3000.0],
        "share": list(_ORDER_SHARES),
        "provenance": ["[std] a claim-shape table of the test's own making"] * 4,
    })[list(table.columns)]


def _reversed_residual(p, y=None):
    """This model's residual of the claim shape on ``p``, or of the band shares in policy
    year ``y``, each of its sums compensated (:func:`_compensated`) but taken in the
    reverse of S's order: from the last bucket back, or from band 5 down."""
    if y is None:
        n, mean = p.data.shape_count(), p.shape_mean()
        shares = [float(p.data.shape_share()[i]) for i in range(n)][::-1]
        rels = [0.0 if mean <= 0.0 else float(p.data.shape_amount()[i]) / mean
                for i in range(n)][::-1]
        s = _compensated(shares)
        m = _compensated(x * rel for x, rel in zip(shares, rels))
        neg = _compensated(max(-x, 0.0) for x in shares)
        return abs(s - 1.0) + abs(m - 1.0) + neg
    bands = [p.band_share(y, b) for b in (5, 4, 3, 2, 1)]
    return (_compensated(bands) - 1.0) + _compensated(max(-x, 0.0) for x in bands)


def _plain_residuals(sp, y=None):
    """S's residual of the claim shape, or of the band shares in policy year ``y``, its
    sums taken left to right (:func:`_plain`), as Python 3.11's ``sum`` takes them."""
    if y is None:
        ks = sp.shape_buckets()
        s = _plain(sp.shape_share(k) for k in ks)
        m = _plain(sp.shape_share(k) * sp.shape_rel(k) for k in ks)
        neg = _plain(max(0.0, -sp.shape_share(k)) for k in ks)
        return abs(s - 1.0) + abs(m - 1.0) + neg
    s = _plain(sp.band_share(y, b) for b in (1, 2, 3, 4, 5))
    neg = _plain(max(0.0, -sp.band_share(y, b)) for b in (1, 2, 3, 4, 5))
    return (s - 1.0) + neg


def test_the_sums_are_s_sums_bit_for_bit(tmp_path):
    """The sums ``Medical_KR_S`` takes with ``sum`` are S's floats to the last bit.

    S sums with Python's ``sum``, which compensates from Python 3.12, Neumaier's
    improvement of Kahan's summation, and a compiled cell cannot call it, so each sum here
    is that loop written out (``Projection.sev_mean``): each severity stream's mean,
    ``sev_mean``; the surcharge pool, ``reld_surcharge``; and the two residuals' sums,
    ``check_claim_shape_resid``'s three over the claim-shape table's buckets and
    ``check_band_shares_resid``'s two over the bands.  Nothing else sees the loops: T1 and
    T2 compare to 1e-9, the fingerprint covers the reports alone, and C4 compares two
    engines that run the same loop; and a plain sum leaves every check closing.  So each is
    compared with S's: on every twin of S's points and of the nine variants
    (:func:`_variant_twins`), on the claim-shape table of :func:`_shares_apart`, every
    stream's mean, the pool and the bands' residual in every policy year of the frame, and
    the shapes' residual; on S point 1's twin, on the severity table of
    :func:`_streams_apart`, every stream's mean.  And on the rows whose order shows: the
    mri stream's mean, S's order written out, by ``float.hex``, and the reverse asserted
    to part from it; on the twin of S point 1 under :data:`ORDER_POOL_REFS`, every check
    True, the pool in policy year 4 likewise; and on the twin of S point 1 on the
    claim-shape table of :func:`_order_shape` under :data:`ORDER_RESID_REFS`, every check
    True, the claim shape's residual and the band shares' in each year of
    :data:`ORDER_RESID_YEARS` S's own, by ``float.hex``, and the same sums taken in the
    reverse asserted to part from each (:func:`_reversed_residual`), on any Python, and
    the band shares' residual in every year among the rows.

    First, what rests on no ``sum``: each agrees with S's to 1e-12, a residual, a rounding
    about 0, at its floor, a tenth of its check's tolerance (:func:`_residual_floor`), and
    every kind is compared.  Then, where ``sum()`` adds left to right, on Python 3.11
    (:data:`SUM_COMPENSATES`), S's sums are plain and these are not, and the bits skip,
    naming Python 3.11 (:data:`SUM_311`).  Elsewhere every bit must agree, and S's sums must
    part from the same terms summed left to right, written out here (:func:`_plain`), on
    some row of each: the physio stream's mean, some year's pool, the shapes' residual and
    some year's bands' residual, so that each comparison can fail.
    """
    rows, plain_apart = [], {"sev_mean": 0, "reld_surcharge": 0,
                             "check_claim_shape_resid": 0, "check_band_shares_resid": 0}
    s, sec = _variant_twins(tmp_path / "twins", {SHAPE: _shares_apart})
    try:
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            sp.result_cf()
            sp.result_prem()
            for stream in S_STREAMS:
                rows.append(("sev_mean", label, stream,
                             p.sev_mean(_code(p, "SEV_" + stream.upper())),
                             sp.sev_mean(stream)))
            for y in range(1, sp.policy_year(sp.proj_len() - 1) + 1):
                want = sp.reld_surcharge(y)
                rows.append(("reld_surcharge", label, y, p.reld_surcharge(y), want))
                plain_apart["reld_surcharge"] += float(_plain(
                    sp.band_share(y, b) * sp.band_relativity(b) for b in (2, 3, 4, 5))) != want
                want = sp.check_band_shares_resid(y)
                rows.append(("check_band_shares_resid", label, y,
                             p.check_band_shares_resid(y), want))
                plain_apart["check_band_shares_resid"] += float(_plain_residuals(sp, y)) != want
            want = sp.check_claim_shape_resid()
            rows.append(("check_claim_shape_resid", label, (), p.check_claim_shape_resid(),
                         want))
            plain_apart["check_claim_shape_resid"] += float(_plain_residuals(sp)) != want
            assert p.check_claim_shape() and p.check_band_shares(), label
            _release(sec, key)
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  edits={SEV: _streams_apart}), name=_name("streams_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t, edits={SEV: _streams_apart})
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        for stream in S_STREAMS:
            want = sp.sev_mean(stream)
            rows.append(("sev_mean", "streams", stream,
                         p.sev_mean(_code(p, "SEV_" + stream.upper())), want))
            plain_apart["sev_mean"] += float(_plain(
                c * q for c, q in sp.sev_points(stream))) != want
        code = p.SEV_MRI
        terms = [float(p.data.sev_cost()[code, i]) * float(p.data.sev_prob()[code, i])
                 for i in range(p.data.sev_count()[code])]
        in_order, reverse = float(_compensated(terms)), float(_compensated(terms[::-1]))
        assert p.sev_mean(code).hex() == in_order.hex() != reverse.hex(), (
            p.sev_mean(code), in_order, reverse)
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    pool = mx.read_model(model_path(SEC), name=_name("pool_order"))
    try:
        for ref, value in ORDER_POOL_REFS.items():
            setattr(pool.Projection, ref, value)
        p, y = _point(pool, 1), ORDER_POOL_YEAR
        terms = [p.band_share(y, b) * p.band_relativity(b) for b in (2, 3, 4, 5)]
        in_order, reverse = float(_compensated(terms)), float(_compensated(terms[::-1]))
        assert all(x != 0.0 for x in terms) and all(p.cells[c]() for c in CHECK_CELLS), terms
        assert p.reld_surcharge(y).hex() == in_order.hex() != reverse.hex(), (
            p.reld_surcharge(y), in_order, reverse)
        del p
    finally:
        _release_all(pool)
        pool.close()
    s = mx.read_model(temp_inputs(tmp_path / "resid_s", model_path(TWIN),
                                  edits={SHAPE: _order_shape}), name=_name("resid_s"))
    sec = _read_edited(tmp_path / "resid", lambda t: t, edits={SHAPE: _order_shape})
    try:
        for model in (s, sec):
            for ref, value in ORDER_RESID_REFS.items():
                setattr(model.Projection, ref, value)
        sp, p = _point(s, 1), _point(sec, 1)
        assert all(p.cells[c]() for c in CHECK_CELLS), "a check fails on the order's row"
        order = [("check_claim_shape_resid", (), p.check_claim_shape_resid(),
                  sp.check_claim_shape_resid(), _reversed_residual(p))]
        order += [("check_band_shares_resid", y, p.check_band_shares_resid(y),
                   sp.check_band_shares_resid(y), _reversed_residual(p, y))
                  for y in ORDER_RESID_YEARS]
        parted = [(kind, key, mine.hex(), want.hex(), reverse.hex())
                  for kind, key, mine, want, reverse in order
                  if not mine.hex() == want.hex() != reverse.hex()]
        assert not parted, f"(the residual, S's, in the reverse): {parted}"
        rows.append(("check_claim_shape_resid", "resid order", (), order[0][2],
                     order[0][3]))
        for y in range(1, sp.policy_year(sp.proj_len() - 1) + 1):
            rows.append(("check_band_shares_resid", "resid order", y,
                         p.check_band_shares_resid(y), sp.check_band_shares_resid(y)))
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    kinds = {row[0] for row in rows}
    assert kinds == set(plain_apart), kinds
    floors = {kind: RESIDUAL_FLOORS[RESIDUAL_TOLERANCES[kind]]
              for kind in kinds if kind in RESIDUALS}
    far = [row for row in rows if row[3] != pytest.approx(row[4], rel=1e-12,
                                                          abs=floors.get(row[0], 1e-300))]
    assert not far, f"a sum parts from S's by more than 1e-12, or its floor: {far[:5]}"
    _hold_the_sums_bits()
    apart = [f"{kind}, point {label}, {key}: {mine!r}, S {want!r}"
             for kind, label, key, mine, want in rows
             if float(mine).hex() != float(want).hex()]
    assert not apart, f"{len(apart)} sums apart, first: {apart[:10]}"
    assert all(plain_apart.values()), plain_apart


# A claim-shape table on which pandas' sum, numpy's pairwise order over the buckets, parts
# from a sum left to right of the same products, of the test's own making, the shipped
# table's two agreeing: the shipped shares and claims, each claim but the first moved by
# a quarter, a half or three quarters of a won, the buckets' ids not their positions and
# out of order, the no-claim bucket first (M10's search; the orders part on about a third
# of random ten-bucket tables).
_PAIRWISE = pd.DataFrame({
    "bucket": [10, 30, 20, 40, 50, 60, 70, 80, 90, 95],
    "claim_amount": [0.0, 2184.75, 6551.25, 15285.75, 32753.0, 65506.25, 152847.0,
                     1200000.25, 2000000.75, 4500000.5],
    "share": [0.729012, 0.011039, 0.017901, 0.048628, 0.052805, 0.056385, 0.066230, 0.008,
              0.007, 0.003]})


def _pairwise(table):
    """*claim_shape_table.csv* replaced by :data:`_PAIRWISE`, each row cited."""
    return _PAIRWISE.assign(provenance="[std] a claim-shape table of the test's own making")


def test_the_shape_mean_is_s_pandas_sum_in_its_order(tmp_path):
    """``shape_mean()`` is ``Medical_KR_S``'s pandas sum, in pandas' order, to the last
    bit.

    ``Medical_KR_S`` takes the claim-shape table's mean with pandas, ``(share x
    claim_amount).sum()``, which numpy adds pairwise and not left to right; a compiled
    cell calls no pandas, so ``Data`` computes the mean once, with S's own expression, and
    ``Projection.shape_mean`` reads it (KRLIB-SEC-PLAN.md §6.4, *Sums*).  On the shipped
    table the two orders agree, so the table here is one whose ids are not their positions
    and whose pandas sum parts from a sum left to right (:data:`_PAIRWISE`): the mean of
    every twin of S's points is S's by ``float.hex``, the left-to-right sum asserted to part
    from it, and each bucket's share and claim in ``Data``'s vectors are the table's, in
    its order, its ids read by no cell.  On any Python: pandas' order is numpy's.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits={SHAPE: _pairwise}),
                      name=_name("pairwise_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t, edits={SHAPE: _pairwise})
    try:
        data = sec.Data
        assert data.shape_count() == len(_PAIRWISE)
        np.testing.assert_array_equal(data.shape_share(), _PAIRWISE["share"].to_numpy())
        np.testing.assert_array_equal(data.shape_amount(),
                                      _PAIRWISE["claim_amount"].to_numpy())
        left = float(_plain((_PAIRWISE["share"] * _PAIRWISE["claim_amount"]).tolist()))
        for label in S_POINTS:
            want, have = _point(s, label).shape_mean(), _row(sec, "twin", label, 0).shape_mean()
            assert have.hex() == float(want).hex() != left.hex(), (label, have, want, left)
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex; each of the five flags both ways, the 3대비급여 and the relativity
# read with the rider; and the numbers Medical_KR_S reads with int, the issue age and the
# decile, written as floats, which Data reads by value, every decile among them: a fraction
# Data refuses since M9 (Data's rule 8), so the decodes meet none.
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"np_rider": 1}), (5, {"np_rider": 0, "three_np": 0, "reld_on": 0, "noclaim_on": 0,
                               "np_share": 0.0}),
    (1, {"three_np": 1}), (6, {"three_np": 0}), (1, {"nhi_covered": 1}),
    (10, {"nhi_covered": 0}), (1, {"reld_on": 1}), (1, {"reld_on": 0}),
    (1, {"noclaim_on": 1}), (1, {"noclaim_on": 0}),
    (1, {"issue_age": 40.0}), (3, {"issue_age": 0.0}),
    *[(1, {"oop_decile": float(k)}) for k in range(1, 11)],
]

# The cells each decoded point is compared on, Medical_KR_S's own, which read the text or
# the number themselves, and their decodes here, each against S's reading of the text.
DECODING_CELLS = ("sex", "np_rider", "three_np", "nhi_covered", "reld_on", "noclaim_on",
                  "issue_age", "oop_decile", "oop_ceiling", "premium_mth_pp", "np_share",
                  "annual_limit", "visit_cap", "clinic_share", "trend_mult", "util_mult",
                  "suspend_rate")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex())}


def test_every_decode_is_medical_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Medical_KR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the label and each flag,
    read as ``bool(int(...))`` by S and as ``bool`` of ``Data``'s int here, among them; the
    sex's decode is S's comparison of the text, as an int; each number S reads with
    ``int``, the issue age and the decile, written as a float, is S's ``int`` of its
    column, every decile's 본인부담상한액 S's; and the sex's row of the mortality array,
    ``sex_code()``, holds S's rate for that sex at every age of the table, at the age less
    the table's first, and of each utilisation array S's value at every band, at the band's
    edge over 5, so that the mortality rate and each frequency are S's at every age and band
    a frame reads.  T1 and the splice see these through the cells that use them, at the
    values their points carry; this sees every value, on its own.
    """
    s_table = _s_table_with_variants()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"KR-MED-8{i:03d}")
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
        util = s.Data.utilisation_table()
        array = sec.Data.mort_table_array()
        first, last = sec.Data.mort_age_first(), sec.Data.mort_age_last()
        columns = ("adm_rate", "los_days", "visit_rate_ge", "visit_rate_np",
                   "act_rate_physio", "act_rate_inject", "act_rate_mri")
        arrays = {c: sec.Data.cells[f"util_{c}"]() for c in columns}
        top = sec.Data.util_band_last()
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
            row = p.sex_code()
            for a in range(first, last + 1):
                want = mort.loc[(sp.sex(), a), "mort_rate"]
                if array[row, a - first] != want:
                    found.append(f"{case}: mort_rate row {row} at age {a} is "
                                 f"{array[row, a - first]!r}, S's rate {want!r}")
            for column, values in arrays.items():
                for band in range(0, top + 1, 5):
                    want = util.loc[(sp.sex(), band), column]
                    if values[row, band // 5] != want:
                        found.append(f"{case}: {column} row {row} at band {band} is "
                                     f"{values[row, band // 5]!r}, S's {want!r}")
            del sp, p
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


# Tables on which each array is read as Medical_KR_S reads its table, each moved so that an
# array filled in another order, by another key or by position where S reads by key, would
# hold another value (M2's review, finding 5; M16's moved tables): the mortality, lapse,
# utilisation and 본인부담상한제 tables with their rows reversed, every key read by value;
# the severity table with its rows reversed, so that each stream's points come in the file
# in the reverse of their numbers, its streams in the reverse order and each stream read
# by S in the file's order, the order of its sum, and the ge_out stream given a sixth point,
# the widest; and the claim-shape table with its ids moved off their positions and its rows
# reversed, the no-claim bucket last.
def _reversed(table):
    """A table with its rows in the reverse order."""
    return table.iloc[::-1].reset_index(drop=True)


def _sixth_point(table):
    """*severity_table.csv* reversed, the ge_out stream given a sixth point of cost 500,000
    taking 0.01 of its first point's probability."""
    table = table.copy()
    first = (table["stream"] == "ge_out") & (table["point"] == 1)
    table.loc[first, "prob"] = table.loc[first, "prob"] - 0.01
    extra = pd.DataFrame([{"stream": "ge_out", "point": 6, "cost": 500000, "prob": 0.01,
                           "provenance": table.loc[first, "provenance"].item()}])
    return _reversed(pd.concat([table, extra], ignore_index=True))


def _moved_buckets(table):
    """*claim_shape_table.csv* with each bucket's id ten times its position plus 7, and its
    rows reversed."""
    return _reversed(table.assign(bucket=[10 * i + 7 for i in range(len(table))]))


MOVED_TABLES = {MORT: _reversed, LAPSE: _reversed, UTIL: _reversed, OOP: _reversed,
                SEV: _sixth_point, SHAPE: _moved_buckets}


def test_each_array_is_s_reading_on_tables_that_move_it(tmp_path):
    """Each ``Data`` array holds its table as ``Medical_KR_S`` reads it, on tables that
    move every array (:data:`MOVED_TABLES`), and the twins on them are S's.

    The shipped tables are in key order, each stream's points and the claim-shape buckets
    numbered by their positions, so an array filled by position where S reads by key, or a
    stream's points in another order than the file's, passes on them.  On the moved
    tables: the mortality array at each sex and age is S's ``loc`` of the table, the lapse
    vector at each year, each utilisation array at each sex and band, and the
    본인부담상한제 vector at each decile; each stream's costs and probabilities are S's
    ``sev_points``, point by point in S's order, and NaN past its count; and the claim-shape
    vectors hold S's ``shape_share`` and ``shape_rel`` of each id of ``shape_buckets()``, in
    that order, the means of the streams, read in the file's order, S's to the bit.  And
    every twin of S's points and the nine variants on the same tables is S's in every cell
    and report, as the splice compares a row (:func:`_compare`).  The compiled section holds
    the compiled model on the same tables.
    """
    s, sec = _variant_twins(tmp_path, MOVED_TABLES)
    found = []
    try:
        data, sd = sec.Data, s.Data
        mort, first = sd.mort_table(), data.mort_age_first()
        for (sex, age), rate in mort["mort_rate"].items():
            if data.mort_table_array()[("M", "F").index(sex), age - first] != rate:
                found.append(f"mort_table_array at {sex}, {age}")
        for year, rate in sd.lapse_table()["lapse_rate"].items():
            if data.lapse_table_array()[year - 1] != rate:
                found.append(f"lapse_table_array at {year}")
        util = sd.utilisation_table()
        for column in ("adm_rate", "los_days", "visit_rate_ge", "visit_rate_np",
                       "act_rate_physio", "act_rate_inject", "act_rate_mri"):
            for (sex, band), value in util[column].items():
                if data.cells[f"util_{column}"]()[("M", "F").index(sex), band // 5] != value:
                    found.append(f"util_{column} at {sex}, {band}")
        for decile, ceiling in sd.oop_ceiling_table()["ceiling"].items():
            if data.oop_ceiling_array()[decile - 1] != ceiling:
                found.append(f"oop_ceiling_array at {decile}")
        sp, p = _point(s, 1), _row(sec, "twin", 1, 0)
        for stream in S_STREAMS:
            code = _code(p, "SEV_" + stream.upper())
            pairs = sp.sev_points(stream)
            count = data.sev_count()[code]
            held = [(data.sev_cost()[code, i], data.sev_prob()[code, i]) for i in range(count)]
            if held != [(float(c), float(q)) for c, q in pairs]:
                found.append(f"the {stream} stream: {held}, S {pairs}")
            if not np.isnan(data.sev_cost()[code, count:]).all():
                found.append(f"the {stream} stream: a cost past its count is not NaN")
            if p.sev_mean(code).hex() != float(sp.sev_mean(stream)).hex():
                found.append(f"sev_mean({stream}): {p.sev_mean(code)!r}, S "
                             f"{sp.sev_mean(stream)!r}")
        assert data.sev_count()[_code(p, "SEV_GE_OUT")] == 6
        buckets = sp.shape_buckets()
        assert buckets != list(range(len(buckets))), buckets
        shares = [data.shape_share()[i] for i in range(data.shape_count())]
        rels = [data.shape_amount()[i] / p.shape_mean() for i in range(data.shape_count())]
        if shares != [sp.shape_share(k) for k in buckets]:
            found.append(f"shape_share: {shares}")
        if rels != [sp.shape_rel(k) for k in buckets]:
            found.append(f"the claims relative to the mean: {rels}")
        del sp, p
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            _sweep_s(sp)
            lines = _compare(sp, p, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt)
            found += [f"twin {label}: {line}" for line in lines[:5]]
            del p, sp
            _release(sec, key)
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    assert not found, found[:20]


# A point whose attained age runs below the mortality table's first, which the padding test
# adds to the extract: S point 3, issued at 0, on a mortality table cut to ages 1 and up, so
# that its first month reads age 0.  And a point issued below 0 under an issue_age_min of
# -1, whose policy year 1 reads the utilisation table at attained age -1, below its first
# band.
YOUNGEST_POINT = 3


def test_every_array_s_reader_refuses_a_key_outside_it(sec_model, tmp_path):
    """Each array's reader refuses a key outside it, by name, or holds it at the edge
    ``Medical_KR_S`` holds it at; the one padded array holds NaN, which no reader reads.

    ``Data`` holds each table from its first key, so that no element is padding but the
    severity arrays' past each stream's count, NaN, as its docstring says, so that a read
    past a stream's count, were the count lost, would make every number after it NaN rather
    than another point's value; inside, nothing is NaN, and no other array holds a NaN.  On
    the extract labelled otherwise than by position (:func:`_extract`), where a label read
    as ``idx + 1`` would name another point, each reader refuses a key below its array
    before it reads it, naming the point and the key: the mortality rate at an attained age
    below the table's first, on a table cut to ages 1 and up, on the point issued at 0; and
    the utilisation band at an attained age below 0, on a point issued at -1 under an
    ``issue_age_min`` of -1, which its first band, 0, lies above.  Past their last keys the
    mortality and utilisation readers and the lapse reader hold the last, as
    ``Medical_KR_S`` does (:func:`test_a_frame_past_the_tables_last_rows_continues_s`).
    And ``sev_mean`` refuses a stream code outside its eight, ``invalid stream``, in modelx;
    compiled, a code past the cache raises ``IndexError`` first, which the compiled refusal
    test holds.
    """
    data = sec_model.Data
    cost, prob, count = data.sev_cost(), data.sev_prob(), data.sev_count()
    assert cost.shape == prob.shape == (8, 5) and list(count) == [5, 5, 4, 3, 5, 4, 4, 3]
    for s in range(8):
        for array in (cost, prob):
            assert not np.isnan(array[s, :count[s]]).any() and np.isnan(
                array[s, count[s]:]).all(), s
    for name in ("mort_table_array", "lapse_table_array", "util_adm_rate", "util_los_days",
                 "util_visit_rate_ge", "util_visit_rate_np", "util_act_rate_physio",
                 "util_act_rate_inject", "util_act_rate_mri", "oop_ceiling_array",
                 "shape_share", "shape_amount"):
        assert not np.isnan(data.cells[name]()).any(), name
    extract = _extract()
    young = list(_committed().index).index(_label(_committed(), "twin", YOUNGEST_POINT, 0))
    label = EXTRACT_LABELS[young]
    cut = {MORT: _dropped(lambda t: t["age"] < 1)}
    model = mx.read_model(_sec_inputs(tmp_path / "cut", extract, cut), name=_name("padded"))
    try:
        p = _point(model, label)
        assert p.point_id() == label != young + 1
        _refused_exactly(lambda: p.mort_rate(0),
                         f"point_id {label}: mort_table.csv has no rate at attained age 0")
        assert p.mort_rate(12) == float(model.Data.mort_table().loc[("M", 1), "mort_rate"])
        for stream in (-1, 8):
            _refused_exactly(lambda: p.sev_mean(stream), "invalid stream")
        del p
    finally:
        _release_all(model)
        model.close()
    below = _set("issue_age", [label], -1)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "below", below), name=_name("padded_below"))
    try:
        model.Projection.issue_age_min = -1
        p = _point(model, label)
        _refused_exactly(lambda: p.util_band(1),
                         f"point_id {label}: utilisation_table.csv has no band at attained "
                         f"age -1")
        for cell in ("adm_rate", "visit_rate_ge", "los_days"):
            _refused_exactly(lambda: p.cells[cell](1),
                             f"point_id {label}: utilisation_table.csv has no band at "
                             f"attained age -1")
        assert p.util_band(2) == 0
        del p
    finally:
        _release_all(model)
        model.close()


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# array, asked directly, is held from the table's first age (KRLIB-SEC-PLAN.md §4,
# *Decided at M2*, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, from its first, and pads
    nothing below it (KRLIB-SEC-PLAN.md §4, *Decided at M2*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), it is the
    shipped table's array, every rate in its place, where an array padded from age 0 would
    ask for 16 TiB and raise an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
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
        np.testing.assert_array_equal(data.mort_table_array(), shipped.mort_table_array())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, f"point_id {p.point_id()}: mort_table.csv has no "
                                      f"rate at attained age 40")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessor, the
# reports and Data's own cells read.  Every other Data cell is a vector, an int or a float
# in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_table", "lapse_table",
           "utilisation_table", "severity_table", "sev_table", "claim_shape_table",
           "shape_table", "oop_ceiling_table", "oop_ceilings")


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
    does a check returned as a numpy int.  The typing guard, C3, finds that in the compiled
    model's declarations; this finds it in seconds, in every run, naming the cell.  And
    each vector is of R5's kind, int64 for ages, months, deciles, codes, flags and counts,
    float64 for counts of policies, amounts, rates and shares, as the table states it.
    Every cell is in the table, and every cell the table names is a cell.
    """
    data = sec_model.Data
    kinds = _vector_kinds()
    vectors = {name for name, cells in data.cells.items()
               if not cells.parameters and name not in READERS}
    assert set(kinds) == vectors, set(kinds) ^ vectors
    assert set(kinds.values()) == {"int64", "float64", "int", "float"}, set(kinds.values())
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


# The severity streams' codes, in the order Data numbers its arrays' rows by, which is
# Projection's SEV_ References.
STREAM_CODES = tuple("SEV_" + stream.upper() for stream in S_STREAMS)


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[sex, age]`` the two sexes by the mortality table's ages, ``[policy year]`` the lapse
    table's years, ``[sex, band]`` the two sexes by the utilisation table's bands,
    ``[stream]`` the eight streams, ``[stream, point]`` those by the widest stream's points,
    ``[bucket]`` the claim-shape table's buckets, ``[decile]`` the ten deciles, and
    ``scalar`` an int or a float, and the vector must have that shape.  The From column must
    name only columns of the table the vector reads, or their values, and only files
    ``Data`` reads; and where it names one column of the model point table alone, as read,
    ``0/1`` or ``0.0 where blank``, the vector must be that column, element by element.  And
    the *Codes* table must list exactly the timings, the kinds and the streams, each with
    the value the model's Reference of that name holds and the cell it is a code of, the
    streams numbered as ``Data``'s severity arrays number their rows.  A table the docutils
    build renders without a fault can still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    n = len(table)
    sources = {"[point]": table, "[sex, age]": data.mort_table().reset_index(),
               "[policy year]": data.lapse_table().reset_index(),
               "[sex, band]": data.utilisation_table().reset_index(),
               "[stream]": data.severity_table().reset_index(),
               "[stream, point]": data.severity_table().reset_index(),
               "[bucket]": data.claim_shape_table().reset_index(),
               "[decile]": data.oop_ceiling_table().reset_index()}
    shapes = {"[point]": (n,), "[sex, age]": (2, data.mort_age_last() - data.mort_age_first()
                                             + 1),
              "[policy year]": (data.lapse_last_year(),),
              "[sex, band]": (2, data.util_band_last() // 5 + 1), "[stream]": (8,),
              "[stream, point]": (8, int(max(data.sev_count()))),
              "[bucket]": (data.shape_count(),), "[decile]": (10,), "scalar": ()}
    files = {data.model_point_file, data.mort_table_file, data.lapse_table_file,
             data.utilisation_table_file, data.severity_table_file, data.claim_shape_file,
             data.oop_ceiling_file}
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
        frame = sources.get(shape, table)
        known = set(frame.columns) | {
            v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
            for v in frame[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0/1|, 0\.0 where blank)?", came)
        if alone and shape == "[point]":
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.fillna(0.0).to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes_table = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes_table] == [*TIMINGS, *KINDS, "ALL", *STREAM_CODES], [
        c[0] for c in codes_table]
    for code, value, meaning in codes_table:
        cell = ("pols_if_at" if code in TIMINGS else "sev_mean" if code in STREAM_CODES
                else "claims")
        if int(value) != refs[code] or not meaning.startswith(f":func:`{cell}`"):
            found.append(f"*Codes*: {code} {value} {meaning!r}, the model's {code} "
                         f"{refs[code]}, a code of {cell}")
    assert [refs[code] for code in STREAM_CODES] == list(range(8))
    assert not found, found


def test_every_parameterless_cell_returns_a_python_number(sec_model):
    """Every parameterless cell but the reporting ones returns a Python int, float or bool.

    R11: a ``Projection`` cell that reads a ``Data`` vector converts the element, ``int()``,
    ``float()`` or ``bool()``, so that modelx returns a Python number, as the compiled cell
    does, and not a numpy scalar, whose arithmetic and printing differ, and which C4
    compares as a kind of its own.  A conversion left out moves no number and still
    compiles, so it is asserted here: on every committed point, each parameterless cell
    outside :func:`kr_sec_support.reporting_cells` returns exactly an ``int``, a ``float``
    or a ``bool``.
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cell in space.cells.items()
                   if not cell.parameters and name not in reporting)
    assert {"point_id", "sex_code", "issue_age", "duration_mth_init", "np_rider",
            "oop_decile", "oop_ceiling", "shape_mean", *STATE} <= set(names)
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        found += [f"{key}: {name} {type(value).__name__}" for name in names
                  if type(value := proj.cells[name]()) not in (int, float, bool)]
    assert not found, found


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


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (max_cover_age_max - issue_age_min) +
    future_horizon_mth + 2``; ``y`` to ``max_cover_age_max - issue_age_min + 1``, the
    policy years of the longest cover; ``b`` to the five bands' 6; and ``stream`` to the
    eight streams.  The two 2-D caches of ``t`` share one inner width, and so do the two of
    ``y``, each the codes' 6, since gcc refuses two widths of one outer size and MSVC, which
    builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*); and the
    codes are dense from 0, ints, as the caches index them.  A change to a bound or a size
    is derived again in the comment and here.  And each cell takes the parameters the
    comment sizes it by, read from the model's source: ``(t, timing)`` and ``(t, kind)`` the
    count and the claims, ``(y, kind)`` and ``(y, b)`` the annual claims and the band
    shares, ``b`` the relativity, ``stream`` the severity mean, ``y`` every other cell of a
    policy year and ``t`` every other cell of a month, so that a cell renamed off its cache
    is held here as well as by C3 on a build.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (max_cover_age_max - issue_age_min) + future_horizon_mth + 2",
                    "max_cover_age_max - issue_age_min + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, (*KINDS, "ALL"), STREAM_CODES):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, ceiling = proj["issue_age_min"], proj["max_cover_age_max"]
    years = ceiling - youngest
    t = 12 * years + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS) + 1)
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "y": years + 1, ("y", "kind"): (years + 1, width),
                     ("y", "b"): (years + 1, width), "b": 6,
                     "stream": len(STREAM_CODES)}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, years + 1, width) == (1322, 101, 6)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    cells = {("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims"},
             ("y", "kind"): {"claims_ann_pp"}, ("y", "b"): {"band_share"},
             "b": {"band_relativity"}, "stream": {"sev_mean"}}
    assert {key: names for key, names in taking.items() if key not in ("t", "y")} == cells, (
        taking)
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    for names in cells.values():
        assert all(name in comment for name in names), names


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    in the last month of the longest cover, a point issued at 0 and covered to 100, needs
    the limit the comment states in the export, every cell the last month reads bisected,
    and the reports and checks the sample runs in ascending ``t`` less, from a script's top
    level (measured at M10).  The limit is four times the first, rounded up to the
    thousand.  No build can tell a lower limit above the reports' need: a limit of 1,000
    builds the same model.  So this holds the limit, read from the sample's code, to the
    value derived from its comment's need, and holds the call before the import of the
    export.  A change to the need is measured again and written in the comment.
    """
    source, comment = _comment("sample_sec.py")
    need = re.search(r"needs? a limit of ([\d,]+) in the export", comment)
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


# What the C step's Data cannot hold, or a cell cannot take, as (case, the table's edit,
# the call, its arguments, the message): a point_id that is not a whole number below 2**53,
# which Data.point_id refuses when a refusal first names a point, here a point past its
# cover; a timing, a kind and a stream no cell takes, each the first past its codes,
# refused by the cell, ValueError and its message.  The point moved past its cover is the
# anchor cell in its last covered month, point 18, moved to policy month 120, the end of
# its frame, a whole number of years, so its office premium of a year under way is blank
# there and its rated claim is S's of year 10, already present.
NOT_HELD_POINT = 18


def _past_its_cover(table):
    """The committed table with :data:`NOT_HELD_POINT` moved to the end of its cover, an
    anniversary: its office premium blank and its rated claim of the year closed
    given."""
    return _then(_set("duration_mth", [NOT_HELD_POINT], 120),
                 _set("prem_gross_mth_init", [NOT_HELD_POINT], NAN),
                 _set("claims_np_rated_init", [NOT_HELD_POINT], 50000.0))(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_cover(t).rename(index={NOT_HELD_POINT: 18.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [18.5] "
     "is not"),
    ("a label of 2**53", lambda t: _past_its_cover(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 6), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 6), "invalid kind"),
    ("a kind no annual cell takes", None, "claims_ann_pp", (1, 6), "invalid kind"),
    ("a stream no cell takes", None, "sev_mean", (8,), "invalid stream"),
    # The bands no relativity is tabulated for, inside the b cache, which band_relativity
    # refuses by its own formula in both engines (CODES_IN_CACHE): asked here in modelx
    # too (JPLIB-SEC-PLAN.md §4, *Decided at the review of the Close's first part*; the
    # review of M10, finding 5).
    ("band 0, no relativity tabulated", None, "band_relativity", (0,),
     "band 1 is solved, not tabulated"),
    ("band 1, solved, not tabulated", None, "band_relativity", (1,),
     "band 1 is solved, not tabulated"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor cell in its last covered month, the table's eighteenth
    row, moved past its cover, a refusal of ``proj_len()``'s, which meets the label's own
    first.  A projection that names no point reads no label, and runs.  And a timing, a
    kind or a stream no cell takes is refused by the cell, as ``Medical_KR_S``'s are, by
    ``ValueError`` and its message (:data:`NOT_HELD`), on point 1: compiled, a code past a
    cache raises ``IndexError`` instead, which the compiled refusal test holds.  And the
    bands 0 and 1, which ``band_relativity`` refuses inside its cache, as the compiled
    refusal test asks them (:data:`CODES_IN_CACHE`).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 120
        del p
    finally:
        _release_all(model)
        model.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): each cost trend at 1e35 a year on
# the point issued at 0, whose cost level (1 + 1e35)^9 in its tenth policy year passes the
# largest float.  Python's float power raises OverflowError past the largest float, where
# C's pow gives an infinity, so each cell calls Python's own power where its is infinite
# from a finite base and power, and raises the platform's message in both engines
# (USLIB-SEC-PLAN.md, *Record -- M22*; KRLIB-SEC-PLAN.md §6.4, *C*, its trend's integer
# exponent).  No other power of this model can pass the largest float: the monthly
# conversions raise a share from 0 to 1, which Data and the frame hold, to the twelfth.
OVERFLOWS = [
    ("the 급여 trend past the largest float", {"med_trend_ge": 1e35}, 3, "trend_ge", (10,)),
    ("the 비급여 trend past the largest float", {"med_trend_np": 1e35}, 3, "trend_np",
     (10,)),
]


def _infinite_trend_mult():
    """A trend multiplier of infinity: a formula put in place of ``trend_mult``'s, in S
    and here alike."""
    return float("inf")


def _nan_trend_mult():
    """A trend multiplier of NaN: a formula put in place of ``trend_mult``'s."""
    return float("nan")


# A power from a base that is not finite, which no input the frame accepts gives, Data
# holding trend_mult finite and the frame each trend: the trend multiplier replaced by an
# infinity and by NaN, in S and here alike, (1 + 0.01 x inf)^n and (1 + 0.01 x NaN)^n in
# the point's later years, an infinity and NaN in Python's power as in C's, so no overflow.
# trend_ge and trend_np call Python's own power only from a finite base, the finite-base
# half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*; JPLIB-SEC-PLAN.md §4), and
# return S's value; without that half each would raise the float Python's power returns,
# which is no exception, a TypeError in both engines.
INFINITE_BASES = [
    ("an infinite trend multiplier", _infinite_trend_mult),
    ("a trend multiplier not a number", _nan_trend_mult),
]


@pytest.mark.parametrize("case, refs, s_point, cell, args", OVERFLOWS,
                         ids=[c[0] for c in OVERFLOWS])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Medical_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point, through
    the same call and through its report (:data:`OVERFLOWS`).  The compiled refusal test
    holds the compiled model, whose C power gives an infinity there, to the same.
    """
    s = mx.read_model(model_path(TWIN), name=_name("overflow_s"))
    sec = mx.read_model(model_path(SEC), name=_name("overflow"))
    try:
        for model in (s, sec):
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.result_cf):
                try:
                    call()
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    outcomes.append(_raised(err))
        assert outcomes[0].startswith("OverflowError"), outcomes
        assert outcomes == [outcomes[0]] * 4, outcomes
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


@pytest.mark.parametrize("case, formula", INFINITE_BASES, ids=[c[0] for c in INFINITE_BASES])
def test_a_power_from_a_base_not_finite_returns_what_s_returns(case, formula):
    """A cost trend from a base that is not finite returns what ``Medical_KR_S`` returns,
    in every policy year of the anchor's frame: the infinity or the NaN Python's power
    gives, which C's gives too (:data:`INFINITE_BASES`).  ``trend_mult`` is replaced by
    the same formula in S and here, on models read for the test, since no input the frame
    accepts reaches such a base, ``Data`` holding the column finite; the two trends must be
    S's by ``repr`` in every year, and an infinity or a NaN in the years after the first,
    so that the case is the one it names.
    """
    s = mx.read_model(model_path(TWIN), name=_name("base_s"))
    sec = mx.read_model(model_path(SEC), name=_name("base"))
    try:
        for model in (s, sec):
            model.Projection.cells["trend_mult"].formula = formula
        sp, p = _point(s, 1), _row(sec, "twin", 1, 0)
        for cell in ("trend_ge", "trend_np"):
            mine = [repr(p.cells[cell](y)) for y in range(1, 11)]
            theirs = [repr(sp.cells[cell](y)) for y in range(1, 11)]
            assert mine == theirs, (cell, mine, theirs)
            assert mine[0] == "1.0" and set(mine[1:]) <= {"inf", "nan"}, (cell, mine)
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M9 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Medical_KR_SEC --check`` runs the same comparison from the command line.  Until the
    freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Medical_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Medical_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Medical_KR_SEC's fingerprint, frozen from the model as M9 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Medical_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (88.99812240607098, 1.0, (
                1.0, 0.810751764061413, 0.7232591473897884, 0.6565759441046386,
                0.6075906434073505)),
            "premiums": (1558165.4328114488, 16605.840682497186, (
                11982.0, 11034.881712399449, 11880.589367902712, 14445.893407173671,
                16271.519530383484)),
            "claims_ge_in": (115320.66880193292, 1116.1173333333334, (
                1116.1173333333334, 923.0824682472006, 840.0193360126165, 982.0415821058131,
                927.0405589053997)),
            "claims_ge_out": (357128.9114465473, 3556.900778383333, (
                3556.900778383333, 2942.2469970169955, 2677.95399251011, 2956.3121981061104,
                2791.198198828908)),
            "claims_np_in": (222875.2985325976, 2407.1382826990493, (
                1574.4889999999996, 1491.6911771694101, 1546.1595897550649,
                2198.438316864481, 2358.6759820329244)),
            "claims_np_out": (223623.9771214716, 2182.533139611395, (
                1717.4122149999996, 1604.831194574094, 1638.0968638399918,
                2108.813110721367, 2138.5927569645655)),
            "claims_np_three": (282146.3146810323, 3089.8129807636774, (
                1956.2860950000002, 1872.5042254277748, 1963.6508117531387,
                2799.7673190719765, 3027.606564642055)),
            "expenses": (109071.58029680142, 1162.4088477748032, (
                838.7400000000001, 772.4417198679615, 831.64125575319, 1011.212538502157,
                1139.006367126844)),
            "claim_expenses": (36032.85511750745, 344.22358747078476, (
                297.63616265149994, 265.0306818730643, 259.97641781612765,
                331.3611758060924, 337.2934218412156)),
            "commissions": (93489.92596868692, 996.3504409498312, (
                718.92, 662.0929027439669, 712.8353620741627, 866.7536044304203,
                976.291171823009)),
            "net_cf": (118475.90084487112, 2628.738223942273, (
                205.49841563183384, 500.96034547898, 1410.2557383883109, 1191.1935615652542,
                2575.8145082185624)),
        },
        "result_pols": {
            "pols_if": (88.99812240607098, 1.0, (
                1.0, 0.810751764061413, 0.7232591473897884, 0.6565759441046386,
                0.6075906434073505)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01164664085720999, 0.00011008245869525979, (
                0.00011008245869525979, 9.529856819132343e-05, 9.198030084090531e-05,
                9.65947855632962e-05, 0.00010046630425351872)),
            "pols_lapse": (0.3155404525344768, 0.008740648656669871, (
                0.008740648656669871, 0.003104524871696232, 0.0018332639245010407,
                0.0012158545829808764, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07240929750275044, 0.008988118289999994, (
                0.0, 0.0, 0.007213339031644465, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.19154364000000002, 0.00198242, (
                0.00132019, 0.00140961, 0.00152503, 0.001764, 0.00198242)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    2: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (89.30136638300864, 1.0, (
                1.0, 0.8120327022221139, 0.7257590963773358, 0.6603089729521993,
                0.612673419167181)),
            "premiums": (1564695.3483310295, 16727.3018802941, (
                11982.0, 11052.316150054476, 11921.654686563312, 14528.026993245432,
                16407.638290509276)),
            "claims_ge_in": (109963.26691476945, 1060.3114666666668, (
                1060.3114666666668, 878.3138379424622, 800.7767238368192, 938.2829408538222,
                888.0929201211015)),
            "claims_ge_out": (412196.8880466563, 4090.4359894666673, (
                4090.4359894666673, 3388.929980401313, 3090.291978764959,
                3419.0891688884785, 3236.7304796775893)),
            "claims_np_in": (213029.71361475432, 2309.0115442117035, (
                1495.76455, 1419.3455600260747, 1478.4986043731606, 2106.195301047178,
                2264.885663997462)),
            "claims_np_out": (258198.6614758579, 2528.2760323598727, (
                1975.0241633333335, 1848.4718700548756, 1890.3229590254152,
                2438.9276390615064, 2479.9599441912724)),
            "claims_np_three": (322246.203957566, 3538.6660957503937, (
                2225.5027575, 2134.3448554169486, 2242.7928640194204, 3201.301188350673,
                3471.041160461217)),
            "expenses": (109528.67438317207, 1170.9111316205872, (
                838.7400000000001, 773.6621305038134, 834.5158280594319, 1016.9618895271803,
                1148.5346803356495)),
            "claim_expenses": (39469.04202028812, 377.4341817205824, (
                325.411167809, 290.08218311525025, 285.0804939005932, 363.1138871460497,
                370.2213050534593)),
            "commissions": (93881.72089986176, 1003.638112817646, (
                718.92, 663.1389690032685, 715.2992811937987, 871.6816195947259,
                984.4582974305565)),
            "net_cf": (6181.177018103331, 1594.1790634492058, (
                -748.1100947756668, -343.9732364095313, 584.0759533897143,
                172.4733587758186, 1563.7138392409681)),
        },
        "result_pols": {
            "pols_if": (89.30136638300864, 1.0, (
                1.0, 0.8120327022221139, 0.7257590963773358, 0.6603089729521993,
                0.612673419167181)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.005573200652508586, 5.7830056856555956e-05, (
                5.7830056856555956e-05, 4.819159714151042e-05, 4.4575453644385964e-05,
                4.3601726479539515e-05, 4.32255621050698e-05)),
            "pols_lapse": (0.31625247202215057, 0.008741105426838194, (
                0.008741105426838194, 0.0031096108104603747, 0.00183972159030876,
                0.0012228666117541109, 0.0010305313177561817)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07269066166089548, 0.00899375634, (
                0.0, 0.0, 0.007238747993333828, 0.0, 0.006115996622873197)),
            "pols_maturity": (0.6054836656644464, 0.6054836656644464, (
                0.0, 0.0, 0.0, 0.0, 0.6054836656644464)),
            "mort_rate": (0.09055932, 0.0008463, (
                0.00069374, 0.00071193, 0.00073678, 0.0007921, 0.0008463)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    3: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (89.33056209113649, 1.0, (
                1.0, 0.8110547396333755, 0.7258917748074376, 0.6615339194705462,
                0.6149393756577576)),
            "premiums": (1106805.194239025, 11818.981166656788, (
                8500.0, 7831.042065775175, 8444.46151647464, 10256.018047484937,
                11601.22831580789)),
            "claims_ge_in": (72132.95176010297, 1004.5055999999998, (
                1004.5055999999998, 831.0846793284198, 758.7692682522379, 356.2247580308521,
                337.79019032787994)),
            "claims_ge_out": (347048.4584728872, 3974.775003999999, (
                3974.775003999999, 3288.75491127106, 3002.766048730495, 2435.198422506367,
                2309.3064841285345)),
            "claims_np_in": (127070.53848360368, 1409.6062912281786, (
                1405.109475, 1320.2988703463823, 1370.6277528975988, 775.7548531162774,
                839.2663376993554)),
            "claims_np_out": (122815.08046164407, 1162.3399291666667, (
                1162.3399291666667, 1085.4952033656743, 1110.2959302935362,
                950.4856337707206, 965.5620808586451)),
            "claims_np_three": (69118.85645971069, 699.8441843526458, (
                533.34252, 511.18091364852745, 538.9109120422479, 632.4027036071914,
                686.9502585443255)),
            "expenses": (77476.36359673177, 827.3286816659752, (
                595.0, 548.1729446042623, 591.1123061532248, 717.9212633239456,
                812.0859821065524)),
            "claim_expenses": (22145.576569138455, 242.40217584499996, (
                242.40217584499996, 211.1044373388019, 203.44109736648346,
                154.50199113094226, 154.1662605467622)),
            "commissions": (66408.3116543415, 709.1388699994072, (
                510.0, 469.86252394651046, 506.66769098847834, 615.3610828490962,
                696.0736989484734)),
            "net_cf": (202589.05678086472, 4890.122617689569, (
                -927.4747040116655, -434.9124180744635, 361.87050975033645,
                3618.167339149544, 4800.027022647362)),
        },
        "result_pols": {
            "pols_if": (89.33056209113649, 1.0, (
                1.0, 0.8110547396333755, 0.7258917748074376, 0.6615339194705462,
                0.6149393756577576)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0033617108049865336, 0.00020857243058891584, (
                0.00020857243058891584, 1.540827053569718e-05, 7.961698311200684e-06,
                5.0422023912811816e-06, 4.286804254568157e-06)),
            "pols_lapse": (0.31614899683560793, 0.008739787695652637, (
                0.008739787695652637, 0.0031059911112999955, 0.0018401507542287804,
                0.0012252067304705828, 0.0010344084801331684)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07272761878976917, 0.008977499999999992, (
                0.0, 0.0, 0.007240436623548976, 0.0, 0.006139006803733699)),
            "pols_maturity": (0.6077616735696362, 0.6077616735696362, (
                0.0, 0.0, 0.0, 0.0, 0.6077616735696362)),
            "mort_rate": (0.045491880000000005, 0.0025, (
                0.0025, 0.00022795, 0.00013161, 9.146e-05, 8.365e-05)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    4: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (87.71270867483727, 1.0, (
                1.0, 0.8067011610693692, 0.7139093366446968, 0.6400214479460079,
                0.5811939251579689)),
            "premiums": (4238767.994365515, 44353.540239992166, (
                33000.0, 30239.672715277764, 32618.425056075677, 39000.64358034823,
                43117.05063404049)),
            "claims_ge_in": (370912.8660791259, 3604.9642666666673, (
                3604.9642666666673, 2966.5822496102132, 2678.1168449693055,
                3164.866091473443, 2931.7344150657063)),
            "claims_ge_out": (1022475.1048494566, 10359.564831, (
                10359.564831, 8526.99259496753, 7699.56137792915, 8369.595101915293,
                7754.7169376374695)),
            "claims_np_in": (722801.740457085, 7841.019415430564, (
                5085.4658500000005, 4793.964483470034, 4957.6581810422595,
                7183.156996425551, 7622.427191342368)),
            "claims_np_out": (490449.5184691192, 4415.515911602547, (
                4128.976020833333, 3841.14792246664, 3892.124182369831, 4306.714974143287,
                4292.4199986253925)),
            "claims_np_three": (690433.8256830852, 6882.701292314411, (
                5395.8213875, 5136.336918765096, 5342.406083528545, 6305.241872619522,
                6690.825095673328)),
            "expenses": (296713.7596055861, 3104.747816799452, (
                2310.0, 2116.7770900694436, 2283.2897539252976, 2730.0450506243765,
                3018.1935443828347)),
            "claim_expenses": (98912.19166613615, 903.9644632945383, (
                857.24377068, 757.9507250783854, 737.0960000951727, 879.8872510973129,
                878.7637091503279)),
            "commissions": (254326.0796619309, 2661.2124143995297, (
                1980.0, 1814.3803629166657, 1957.1055033645405, 2340.0386148208936,
                2587.023038042429)),
            "net_cf": (291742.90789399017, 7551.466769014036, (
                -722.0361266800019, 285.54036793375576, 3071.067128851575,
                3721.0976272285543, 7340.946704120632)),
        },
        "result_pols": {
            "pols_if": (87.71270867483727, 1.0, (
                1.0, 0.8067011610693692, 0.7139093366446968, 0.6400214479460079,
                0.5811939251579689)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.042233243505321025, 0.000529951321246978, (
                0.0002582857644035652, 0.00026878266124062336, 0.0003109116660868064,
                0.00042452535111326713, 0.0005151773190627871)),
            "pols_lapse": (0.3126720302435679, 0.00873935312102917, (
                0.00873935312102917, 0.0030883481260905532, 0.001809006698078069,
                0.0011845869186960444, 0.0009767844312113568)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.071189782477493, 0.008972144730000003, (
                0.0, 0.0, 0.00711789418280532, 0.0, 0.005797019634076947)),
            "pols_maturity": (0.5739049437736177, 0.5739049437736177, (
                0.0, 0.0, 0.0, 0.0, 0.5739049437736177)),
            "mort_rate": (0.73077984, 0.01058524, (
                0.00309503, 0.00399093, 0.00521357, 0.00793061, 0.01058524)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    5: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (88.99812240607098, 1.0, (
                1.0, 0.810751764061413, 0.7232591473897884, 0.6565759441046386,
                0.6075906434073505)),
            "premiums": (527522.9577354431, 4793.0, (
                4793.0, 4287.50616431549, 4220.075456669853, 4439.922478854045,
                4533.263087696192)),
            "claims_ge_in": (115320.66880193292, 1116.1173333333334, (
                1116.1173333333334, 923.0824682472006, 840.0193360126165, 982.0415821058131,
                927.0405589053997)),
            "claims_ge_out": (357128.9114465473, 3556.900778383333, (
                3556.900778383333, 2942.2469970169955, 2677.95399251011, 2956.3121981061104,
                2791.198198828908)),
            "claims_np_in": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_np_out": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_np_three": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (36926.607041481024, 335.51000000000005, (
                335.51000000000005, 300.1254315020844, 295.4052819668898,
                310.79457351978317, 317.3284161387335)),
            "claim_expenses": (14173.487407454406, 140.1905433515, (
                140.1905433515, 115.95988395792588, 105.53919985568179, 118.1506134063577,
                111.54716273202924)),
            "commissions": (31651.37746412659, 287.58, (
                287.58, 257.2503698589294, 253.20452740019118, 266.3953487312427,
                271.9957852617715)),
            "net_cf": (-27678.09442609906, 643.2986550681667, (
                -643.2986550681667, -251.15898626764542, 47.95311892436439,
                -193.77183701526207, 114.15296582934997)),
        },
        "result_pols": {
            "pols_if": (88.99812240607098, 1.0, (
                1.0, 0.810751764061413, 0.7232591473897884, 0.6565759441046386,
                0.6075906434073505)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01164664085720999, 0.00011008245869525979, (
                0.00011008245869525979, 9.529856819132343e-05, 9.198030084090531e-05,
                9.65947855632962e-05, 0.00010046630425351872)),
            "pols_lapse": (0.3155404525344768, 0.008740648656669871, (
                0.008740648656669871, 0.003104524871696232, 0.0018332639245010407,
                0.0012158545829808764, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07240929750275044, 0.008988118289999994, (
                0.0, 0.0, 0.007213339031644465, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.19154364000000002, 0.00198242, (
                0.00132019, 0.00140961, 0.00152503, 0.001764, 0.00198242)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    6: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (89.32769317253967, 1.0, (
                1.0, 0.8121200055337068, 0.7259541139510558, 0.6606453503020238,
                0.6132010610946864)),
            "premiums": (1198015.8715018467, 12441.531316928409, (
                9500.0, 8646.534597189475, 9190.516197519373, 10936.698441177112,
                12205.558412900155)),
            "claims_ge_in": (87069.63147660773, 901.2608, (
                901.2608, 746.6437575935674, 680.8401329529161, 690.9182007882368,
                654.1899921188309)),
            "claims_ge_out": (347258.2698189131, 3615.9289148333337, (
                3615.9289148333337, 2996.021494333266, 2732.357279034299, 2737.127654403297,
                2591.9713341090796)),
            "claims_np_in": (165230.57223518164, 1685.4151317393216, (
                1271.3943, 1198.3227185983062, 1240.7371426207533, 1534.8539649306397,
                1653.4486243216577)),
            "claims_np_out": (197681.3838129103, 1797.2064508137157, (
                1641.1671683333332, 1530.4565923309135, 1558.2376626398118,
                1751.5769304085197, 1763.1196479488792)),
            "claims_np_three": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (83861.11100512928, 870.9071921849887, (
                665.0000000000001, 605.2574218032634, 643.3361338263562, 765.5688908823979,
                854.3890889030109)),
            "claim_expenses": (23917.19572030838, 222.892535495, (
                222.892535495, 194.1433368856816, 186.3651665174334, 201.4343025159208,
                199.8818879549534)),
            "commissions": (71880.95229011078, 746.4918790157045, (
                570.0, 518.7920758313685, 551.4309718511623, 656.2019064706267,
                732.3335047740093)),
            "net_cf": (221116.7551426855, 3828.844292791264, (
                612.356281338333, 856.8971998131083, 1597.2117080766411, 2599.0165907774726,
                3756.2243327697333)),
        },
        "result_pols": {
            "pols_if": (89.32769317253967, 1.0, (
                1.0, 0.8121200055337068, 0.7259541139510558, 0.6606453503020238,
                0.6132010610946864)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.004959549024092293, 5.455803487519617e-05, (
                5.455803487519617e-05, 4.456702928318454e-05, 4.0154451212356096e-05,
                3.718271850904331e-05, 3.509483264797418e-05)),
            "pols_lapse": (0.31631169197065273, 0.008741134029581389, (
                0.008741134029581389, 0.0031099590317789022, 0.0018402271767947798,
                0.0012235014992385178, 0.0010314325637410528)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07271557064393977, 0.008994109499999998, (
                0.0, 0.0, 0.007240737323230487, 0.0, 0.006121345336982974)),
            "pols_maturity": (0.6060131883613145, 0.6060131883613145, (
                0.0, 0.0, 0.0, 0.0, 0.6060131883613145)),
            "mort_rate": (0.08007695999999997, 0.00068657, (
                0.0006545, 0.00065833, 0.00066355, 0.00067518, 0.00068657)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    7: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (88.52058197403426, 1.0, (
                1.0, 0.8090288734471409, 0.7195739739644353, 0.6505332086756411,
                0.5986110303991222)),
            "premiums": (2205281.2146482184, 23401.273558815115, (
                17000.0, 15622.963114068334, 16847.94613029464, 20421.220689947117,
                22877.453235261288)),
            "claims_ge_in": (185762.1061923389, 1785.7088000000003, (
                1785.7088000000003, 1473.7282473418957, 1337.1236830559756,
                1595.760898444274, 1497.9103114404606)),
            "claims_ge_out": (442607.99553761806, 4347.067121666667, (
                4347.067121666667, 3599.4201431152937, 3276.298224096154,
                3713.7892753051706, 3496.663405740031)),
            "claims_np_in": (362017.9155709197, 3948.325009558816, (
                2519.07105, 2381.528736299788, 2475.247552704814, 3621.8281377414464,
                3859.944653728837)),
            "claims_np_out": (231606.32411146967, 2142.513937214238, (
                1903.3717875, 1734.6622363875633, 1724.4060380886742, 2111.308669146823,
                2094.5553361154793)),
            "claims_np_three": (425708.63188922696, 4590.051029580025, (
                3014.6059599999994, 2878.425376816438, 3008.939128883469, 4173.102624696991,
                4487.306108052561)),
            "expenses": (154369.68502537534, 1638.0891491170582, (
                1190.0, 1093.6074179847835, 1179.356229120625, 1429.4854482962983,
                1601.4217264682902)),
            "claim_expenses": (49431.0891990472, 473.69470250337287, (
                407.094741575, 362.03294219882935, 354.66043880487257, 456.47368816004115,
                463.0913944523211)),
            "commissions": (132316.8728788931, 1404.0764135289069, (
                1020.0, 937.3777868441, 1010.8767678176783, 1225.273241396827,
                1372.6471941156772)),
            "net_cf": (221460.59424332978, 4095.5898768866805, (
                813.0805392583331, 1162.1802270796431, 2481.038067722378,
                2094.1987067592454, 4003.9131051476306)),
        },
        "result_pols": {
            "pols_if": (88.52058197403426, 1.0, (
                1.0, 0.8090288734471409, 0.7195739739644353, 0.6505332086756411,
                0.5986110303991222)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.022181519298755434, 0.0002292669715017517, (
                0.00017636931654052557, 0.00016431988818961605, 0.00017098658808285214,
                0.00020107542685169006, 0.0002241349987101677)),
            "pols_lapse": (0.31445115124301476, 0.008740069202747178, (
                0.008740069202747178, 0.003097662488671325, 0.0018237215459383945,
                0.0012044694254136458, 0.0010065720597547574)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.0719608093509794, 0.008980970579999994, (
                0.0, 0.0, 0.007175792658304141, 0.0, 0.0059738032334065725)),
            "pols_maturity": (0.5914065201072507, 0.5914065201072507, (
                0.0, 0.0, 0.0, 0.0, 0.5914065201072507)),
            "mort_rate": (0.37226808, 0.00448386, (
                0.00211438, 0.00243457, 0.00284774, 0.00370282, 0.00448386)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    8: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (89.2620135781302, 1.0, (
                1.0, 0.8119021359749994, 0.725467509806936, 0.6598061767570733,
                0.6118850599450203)),
            "premiums": (2087405.5663215243, 24071.99392480714, (
                14000.0, 12911.663058549839, 15802.850634041426, 20767.37295169791,
                23606.796533759807)),
            "claims_ge_in": (970426.4814893106, 10627.178709695048, (
                10627.178709695048, 8628.229093789447, 7709.672874795752, 7374.975134459939,
                6839.337461830873)),
            "claims_ge_out": (3092197.379995602, 36081.00588441863, (
                36081.00588441863, 29294.245745686, 26175.597490298587, 21669.031737906615,
                20095.22985836067)),
            "claims_np_in": (2709650.8605822027, 29721.131964994784, (
                18696.7785, 17738.70269362009, 18521.984910830717, 27147.55464783865,
                29146.763547809343)),
            "claims_np_out": (3065180.9628639566, 30061.965043151446, (
                23396.877841666665, 21896.60249188532, 22389.99322359359,
                29002.631110257124, 29481.009940241656)),
            "claims_np_three": (3993727.0703126043, 43900.147765026246, (
                27538.1198, 26401.976617144053, 27734.44830258242, 39727.03137416143,
                43051.766269472755)),
            "expenses": (146118.38964250672, 1685.0395747364998, (
                980.0000000000001, 903.8164140984888, 1106.1995443828998, 1453.716106618854,
                1652.4757573631866)),
            "claim_expenses": (414935.4826573102, 3934.4576039256826, (
                3490.19882207341, 3118.792699263747, 3075.950904063032, 3747.6367201387125,
                3858.4232123314587)),
            "commissions": (125244.33397929146, 1444.3196354884283, (
                840.0, 774.6997835129903, 948.1710380424855, 1246.0423771018745,
                1416.4077920255884)),
            "net_cf": (-12430075.39520126, 114140.40968686622, (
                -107650.15955785375, -95845.4024804503, -91859.16765454806,
                -110601.24625678529, -111934.61730567571)),
        },
        "result_pols": {
            "pols_if": (89.2620135781302, 1.0, (
                1.0, 0.8119021359749994, 0.725467509806936, 0.6598061767570733,
                0.6118850599450203)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.006490116366448556, 6.272413421992695e-05, (
                6.272413421992695e-05, 5.361177314108452e-05, 5.1183452585549734e-05,
                5.3190759453453905e-05, 5.536081605897406e-05)),
            "pols_lapse": (0.3161639440837979, 0.0087410626447179, (
                0.0087410626447179, 0.003109090031004784, 0.0018389656525790983,
                0.0012219176315181248, 0.0010291847719346766)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07265343033629687, 0.008993228130000004, (
                0.0, 0.0, 0.007235773607017713, 0.0, 0.0061080051435702665)),
            "pols_maturity": (0.6046925092134564, 0.6046925092134564, (
                0.0, 0.0, 0.0, 0.0, 0.6046925092134564)),
            "mort_rate": (0.106236, 0.00108517, (
                0.00075243, 0.0007921, 0.0008463, 0.00096696, 0.00108517)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    9: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (76.87072859076048, 1.0, (
                1.0, 0.7496373620955971, 0.615585308506915, 0.5130804873733114,
                0.43446419019055416)),
            "premiums": (2337465.536500812, 22022.816439190574, (
                20500.0, 18436.24463359382, 18240.644534854095, 20261.14600111424,
                20877.452581409198)),
            "claims_ge_in": (204945.53067144702, 2287.9616, (
                2287.9616, 1749.6158425178621, 1465.6236784384716, 1626.9689005938492,
                1405.3693798472268)),
            "claims_ge_out": (533682.5924221708, 6117.869791583334, (
                6117.869791583334, 4679.192677934022, 3920.359571900031, 4111.385308053257,
                3551.983484558303)),
            "claims_np_in": (393090.40058113297, 3852.354479131574, (
                3227.5911, 2827.3600739872295, 2713.123302812061, 3692.6595639395837,
                3652.0010138996)),
            "claims_np_out": (303965.32265846, 2814.0796733333336, (
                2814.0796733333336, 2432.170292134719, 2286.1516124177783,
                2617.9509826991534, 2431.483973877747)),
            "claims_np_three": (427089.9040684946, 4029.122194262724, (
                3648.0549250000004, 3227.1098552192198, 3114.369829163599, 3860.07026327594,
                3819.5753839064855)),
            "expenses": (163622.58755505685, 1541.5971507433403, (
                1435.0000000000002, 1290.5371243515674, 1276.8451174397867,
                1418.280220077997, 1461.421680698644)),
            "claim_expenses": (55883.21251205116, 542.8667126975, (
                542.8667126975, 447.46346225379153, 404.9888398419582, 477.2710505568535,
                445.81239708268083)),
            "commissions": (140247.93219004868, 1321.3689863514344, (
                1230.0, 1106.174678015629, 1094.4386720912457, 1215.6687600668545,
                1252.6471548845518)),
            "net_cf": (114938.0538419497, 3013.9054756495143, (
                -803.4238026141671, 676.6206271797782, 1964.7439107491623,
                1240.8909518507533, 2857.1581126539586)),
        },
        "result_pols": {
            "pols_if": (76.87072859076048, 1.0, (
                1.0, 0.7496373620955971, 0.615585308506915, 0.5130804873733114,
                0.43446419019055416)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.02985068197633102, 0.0002902693013596084, (
                0.00025847797667089, 0.00023170785220052252, 0.00023049059459562856,
                0.00026152087856443773, 0.0002751729594489928)),
            "pols_lapse": (0.28671387601596343, 0.008739351440784308, (
                0.008739351440784308, 0.002869956130150503, 0.0015599543781663525,
                0.0009497835557186766, 0.000730367821816618)),
            "pols_suspend": (0.19406852741469538, 0.002512238678844429, (
                0.002512238678844429, 0.0018925042866815886, 0.0015559998179823333,
                0.0012976132626753014, 0.0010988387483405397)),
            "pols_renewal_decline": (0.06133070203867079, 0.008702960309099998, (
                0.0, 0.0, 0.006122388637161706, 0.0, 0.00432359810660948)),
            "pols_maturity": (0.4280362125543385, 0.4280362125543385, (
                0.0, 0.0, 0.0, 0.0, 0.4280362125543385)),
            "mort_rate": (0.59571936, 0.00757392, (
                0.00309733, 0.00370282, 0.00448386, 0.00609937, 0.00757392)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    10: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (89.08575955827874, 1.0, (
                1.0, 0.8110667179919518, 0.7239340089395361, 0.6576852593858161,
                0.6092446127133756)),
            "premiums": (2576905.489120288, 44370.984063172065, (
                10300.0, 11757.859806696279, 16069.523745816174, 29167.040152758003,
                43495.93929234009)),
            "claims_ge_in": (57667.08388752295, 515.4286031007206, (
                513.3824000000001, 454.70542672562783, 443.2054754139608, 499.4729791722002,
                505.2637822520691)),
            "claims_ge_out": (212448.98683431448, 1948.220358856726, (
                1872.8558838, 1658.798069117449, 1634.2360991374633, 1852.1210785950077,
                1909.7993034431513)),
            "claims_np_in": (401557.8740641383, 8489.480854054635, (
                890.3976000000001, 1286.2770442345666, 2069.1085445184863,
                4946.2159036627245, 8322.058923140452)),
            "claims_np_out": (279978.6367836952, 3657.798956286912, (
                1151.7562, 1535.3522519722885, 2085.2697313162294, 3091.6456425642878,
                3585.663124345557)),
            "claims_np_three": (531644.4393119541, 11623.58930918581, (
                1065.10425, 1608.406346861424, 2672.915669727195, 6606.466553291284,
                11394.359300925898)),
            "expenses": (180383.38423842017, 3105.968884422045, (
                721.0000000000001, 823.0501864687395, 1124.8666622071323,
                2041.6928106930604, 3044.7157504638067)),
            "claim_expenses": (44498.91062644875, 787.035542444544, (
                164.804890014, 196.30617416734066, 267.1420656034, 509.87766471856514,
                771.5143330232138)),
            "commissions": (154614.32934721728, 2662.2590437903236, (
                618.0, 705.4715884017767, 964.1714247489704, 1750.0224091654802,
                2609.756357540405)),
            "net_cf": (714111.8440265767, 11581.20251103035, (
                3302.698776186, 3489.4927187470657, 4808.608073143338, 7869.525110895391,
                11352.808417205533)),
        },
        "result_pols": {
            "pols_if": (89.08575955827874, 1.0, (
                1.0, 0.8110667179919518, 0.7239340089395361, 0.6576852593858161,
                0.6092446127133756)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.009707132307917778, 9.797944927480984e-05, (
                9.797944927480984e-05, 8.266428220429443e-05, 7.746669886962525e-05,
                7.73066015003574e-05, 7.748053096226672e-05)),
            "pols_lapse": (0.31574022551951575, 0.008740754456469605, (
                0.008740754456469605, 0.003105779417621873, 0.0018350115240238192,
                0.0012179448508575492, 0.0010247059547743703)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.0724916402072032, 0.008989423919999998, (
                0.0, 0.0, 0.007220215307166426, 0.0, 0.00608142426227639)),
            "pols_maturity": (0.6020610019653626, 0.6020610019653626, (
                0.0, 0.0, 0.0, 0.0, 0.6020610019653626)),
            "mort_rate": (0.15851388, 0.00152503, (
                0.00117512, 0.00122236, 0.00128334, 0.00140961, 0.00152503)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.1, 0.045, 0.03, 0.022, 0.02)),
        },
    },
    11: {"rows": 114, "months": (0, 28, 56, 84, 113),
        "result_cf": {
            "pols_if": (83.12932702710049, 0.9480568701296349, (
                0.9480568701296349, 0.7948784380111192, 0.7108028712184274,
                0.6552634947360944, 0.6075906434073505)),
            "premiums": (1487845.5265806243, 16605.840682497186, (
                11359.617417893285, 10818.8349726799, 12836.644166808956,
                14417.017077100147, 16271.519530383484)),
            "claims_ge_in": (108770.4045536774, 1058.1427057374344, (
                1058.1427057374344, 905.0098723685342, 1042.2006419293637,
                980.0785497012729, 927.0405589053997)),
            "claims_ge_out": (336254.1885949147, 3372.144219315765, (
                3372.144219315765, 2884.642132033179, 3136.886331399685, 2950.402736889228,
                2791.198198828908)),
            "claims_np_in": (213634.94476515774, 2407.1382826990493, (
                1492.7051133935383, 1462.4860598065534, 2055.3877953352367,
                2194.0437925041847, 2358.6759820329244)),
            "claims_np_out": (213544.8362502921, 2182.533139611395, (
                1628.2044492753032, 1573.410962221411, 2042.7269194671323,
                2104.5977408766526, 2138.5927569645655)),
            "claims_np_three": (270665.2718867521, 3089.8129807636774, (
                1854.6704723038256, 1835.8433491666208, 2587.923797220977,
                2794.1707801140988, 3027.606564642055)),
            "expenses": (104149.18686064372, 1162.4088477748032, (
                795.1732192525301, 757.3184480875931, 898.5650916766269, 1009.1911953970103,
                1139.006367126844)),
            "claim_expenses": (34286.08938152382, 344.22358747078476, (
                282.176008800776, 259.84177126788893, 325.95376456057187, 330.6988080025631,
                337.2934218412156)),
            "commissions": (89270.73159483745, 996.3504409498312, (
                681.5770450735971, 649.130098360794, 770.1986500085374, 865.0210246260087,
                976.291171823009)),
            "net_cf": (117269.87269282526, 2628.738223942273, (
                194.82418474051474, 491.15227936732606, -23.198824789175774,
                1188.8124489891277, 2575.8145082185624)),
        },
        "result_pols": {
            "pols_if": (83.12932702710049, 0.9480568701296349, (
                0.9480568701296349, 0.7948784380111192, 0.7108028712184274,
                0.6552634947360944, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01100058943231354, 0.00010436443124680281, (
                0.00010436443124680281, 9.343276251308571e-05, 9.453304211724084e-05,
                9.640169934614871e-05, 0.00010046630425351872)),
            "pols_lapse": (0.26424337408900817, 0.008286632008345235, (
                0.008286632008345235, 0.0030437428448119243, 0.0015585288750120478,
                0.0012134241747485874, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07240929750275042, 0.008988118289999994, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.18362250000000005, 0.00198242, (
                0.00132019, 0.00140961, 0.00159477, 0.001764, 0.00198242)),
            "lapse_rate": (3.9960000000000013, 0.1, (
                0.1, 0.045, 0.026, 0.022, 0.02)),
        },
    },
    12: {"rows": 108, "months": (0, 26, 53, 80, 107),
        "result_cf": {
            "pols_if": (77.56537524868249, 0.8898237107099994, (
                0.8898237107099994, 0.7759187311680317, 0.7058552097396595,
                0.6526464612381726, 0.6075906434073505)),
            "premiums": (1420934.083124178, 16605.840682497186, (
                11671.589220551588, 11585.978819096654, 12747.292572390235,
                14359.437466860945, 16271.519530383484)),
            "claims_ge_in": (101544.93220985567, 1036.6981618834595, (
                993.1476671344159, 883.4232736514515, 1024.6992388205288, 966.4992563779256,
                917.8619395102969)),
            "claims_ge_out": (313303.72178305016, 3165.014649248343, (
                3165.014649248343, 2815.8366813438715, 3083.94639062569, 2909.2807882172024,
                2763.3361620480687)),
            "claims_np_in": (190150.92212504672, 2235.238331059674, (
                1401.017644452076, 1427.6023522733437, 1896.8957885422635,
                2030.4498643215109, 2190.236848245483)),
            "claims_np_out": (192158.93242468472, 2083.3383783062673, (
                1528.194109969979, 1535.881436748233, 1894.318721159736, 2006.1783827216113,
                2041.3950584710863)),
            "claims_np_three": (239862.5106019875, 2858.291379059831, (
                1740.7497522632746, 1792.0541984668953, 2373.5269579157252, 2572.472614874,
                2800.74612825352)),
            "expenses": (99465.38581869248, 1162.4088477748032, (
                817.0112454386112, 811.0185173367659, 892.3104800673166, 1005.1606226802662,
                1139.006367126844)),
            "claim_expenses": (31110.630574338746, 328.01104678169355, (
                264.8437146920426, 253.64393827451386, 308.2016129119183,
                314.54642719536747, 321.40728409585364)),
            "commissions": (85256.04498745069, 996.3504409498312, (
                700.2953532330953, 695.1587291457992, 764.8375543434141, 861.5662480116567,
                976.291171823009)),
            "net_cf": (168081.00259907154, 3185.3687876010736, (
                1061.315084119751, 1371.3596918557791, 508.55582800364266,
                1693.2832624614057, 3121.2385708093243)),
        },
        "result_pols": {
            "pols_if": (77.56537524868249, 0.8898237107099994, (
                0.8898237107099994, 0.7759187311680317, 0.7058552097396595,
                0.6526464612381726, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.010388095940483424, 0.00010253052514720503, (
                0.00010106180443787075, 9.470235409543607e-05, 9.38750291717494e-05,
                9.601668403784581e-05, 0.00010046630425351872)),
            "pols_lapse": (0.21561082645120283, 0.004575855000084805, (
                0.004575855000084805, 0.0022999524844549537, 0.001547680475841647,
                0.0012085779232207435, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.06342117921275044, 0.008352950227453372, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.17570136000000008, 0.00198242, (
                0.00136205, 0.00146364, 0.00159477, 0.001764, 0.00198242)),
            "lapse_rate": (3.3960000000000012, 0.06, (
                0.06, 0.035, 0.026, 0.022, 0.02)),
        },
    },
    13: {"rows": 90, "months": (0, 22, 44, 66, 89),
        "result_cf": {
            "pols_if": (62.27786917361337, 0.8075519406215255, (
                0.8075519406215255, 0.7368805052086991, 0.6845306598618964,
                0.6409692716410768, 0.6075906434073505)),
            "premiums": (1217721.4135137245, 16605.840682497186, (
                10991.329943874345, 12083.911670660167, 13670.608273638472,
                15551.585268606686, 16271.519530383484)),
            "claims_ge_in": (83591.532050383, 1026.4338236469898, (
                901.3227184946553, 838.9762510584756, 993.7421108905761, 949.206593761222,
                908.7741975349472)),
            "claims_ge_out": (256167.45985283665, 3088.900708598671, (
                2872.382126181675, 2674.1655704204336, 2990.7774691247764,
                2857.227762003362, 2735.749987017534)),
            "claims_np_in": (153481.31346695422, 2076.218949339622, (
                1271.4816474372446, 1355.776449676268, 1839.5887823779149,
                1994.1209336657032, 2034.418963150718)),
            "claims_np_out": (155464.7541415179, 1991.5763419462971, (
                1386.8995670703623, 1458.6077685584423, 1837.089570625237,
                1970.2837188691612, 1951.480443768515)),
            "claims_np_three": (193064.29097209597, 2644.117834467929, (
                1579.8026324281561, 1701.8918993485213, 2301.820475762031,
                2526.4457806822825, 2590.8844849708785)),
            "expenses": (85240.49894596072, 1162.4088477748032, (
                769.3930960712042, 845.8738169462118, 956.9425791546931, 1088.610968802468,
                1139.006367126844)),
            "claim_expenses": (25253.08051451363, 312.9395748820895, (
                240.3566607483628, 240.8825381718642, 298.89055226341605,
                308.91854366945194, 306.63924229327773)),
            "commissions": (73063.28481082348, 996.3504409498312, (
                659.4797966324606, 725.03470023961, 820.2364964183083, 933.0951161164012,
                976.291171823009)),
            "net_cf": (192395.19875863893, 3702.822656154145, (
                1310.2116988102239, 2242.70267624034, 1631.5202370215193, 2923.675851036634,
                3628.274672697762)),
        },
        "result_pols": {
            "pols_if": (62.27786917361337, 0.8075519406215255, (
                0.8075519406215255, 0.7368805052086991, 0.6845306598618964,
                0.6409692716410768, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.008632319682974815, 0.00010253052514720503, (
                9.49224498702744e-05, 9.371259360839628e-05, 9.556537176250188e-05,
                9.976997835438912e-05, 0.00010046630425351872)),
            "pols_lapse": (0.14344778284769102, 0.0030922721306051682, (
                0.0030922721306051682, 0.001867790337312065, 0.0013841627617646713,
                0.0011324633565423633, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.05506822898529706, 0.007886164684014048, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.1508991, 0.00198242, (
                0.00140961, 0.00152503, 0.001674, 0.00186626, 0.00198242)),
            "lapse_rate": (2.406, 0.045, (
                0.045, 0.03, 0.024, 0.021, 0.02)),
        },
    },
    14: {"rows": 84, "months": (0, 20, 41, 62, 83),
        "result_cf": {
            "pols_if": (57.48011461177473, 0.7807303037173907, (
                0.7807303037173907, 0.7290657658867135, 0.6801010645904129,
                0.6385071738820233, 0.6075906434073505)),
            "premiums": (1151636.3627683923, 16605.840682497186, (
                11657.824974375702, 11955.759793892354, 13516.713947781098,
                15491.848359313777, 16271.519530383484)),
            "claims_ge_in": (77462.0544780553, 1016.2711125217719, (
                871.3866246375775, 821.860167830564, 977.5362470364416, 936.1985065643566,
                899.7764332029183)),
            "claims_ge_out": (236714.57819529873, 3058.0514251743098, (
                2776.980224999843, 2619.379273364174, 2941.750687271018, 2817.8338993170287,
                2708.436942432847)),
            "claims_np_in": (135295.0373096568, 1929.114988451508, (
                1229.2512751696904, 1240.8864169870872, 1690.7352547926548,
                1846.3344839638587, 1890.276608761481)),
            "claims_np_out": (138019.33685866694, 1906.054838201535, (
                1340.8357602249064, 1347.1205805688098, 1705.596440518697,
                1834.961344663567, 1867.6807226307956)),
            "claims_np_three": (169476.3101739098, 2444.0866853872126, (
                1527.3318371074583, 1550.0391321330007, 2111.8857717647284,
                2324.706296069281, 2394.880511960193)),
            "expenses": (80614.54539378747, 1162.4088477748032, (
                816.0477482062993, 836.9031855724648, 946.1699763446769, 1084.4293851519644,
                1139.006367126844)),
            "claim_expenses": (22709.019510467628, 298.84817051083394, (
                232.37357166418425, 227.37856712650907, 282.82513204150615,
                292.80103591734274, 292.8315365696471)),
            "commissions": (69098.18176610355, 996.3504409498312, (
                699.4694984625421, 717.3455876335412, 811.0028368668659, 929.5109015588266,
                976.291171823009)),
            "net_cf": (222247.2990824462, 4186.627539567254, (
                2164.1484339032017, 2594.8468826762028, 2049.2116011445096,
                3425.072506107551, 4102.339235875749)),
        },
        "result_pols": {
            "pols_if": (57.48011461177473, 0.7807303037173907, (
                0.7807303037173907, 0.7290657658867135, 0.6801010645904129,
                0.6385071738820233, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.008068375007743768, 0.00010253052514720503, (
                9.528961565907862e-05, 9.271875609327655e-05, 9.49469686087817e-05,
                9.93867408873289e-05, 0.00010046630425351872)),
            "pols_lapse": (0.1250762553028014, 0.0023142147877020665, (
                0.0023142147877020665, 0.0018479821126527853, 0.0013752058498482445,
                0.0011281133266490201, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.04718206430128302, 0.0075230202976910975, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.14244144000000003, 0.00198242, (
                0.00146364, 0.00152503, 0.001674, 0.00186626, 0.00198242)),
            "lapse_rate": (2.1359999999999997, 0.035, (
                0.035, 0.03, 0.024, 0.021, 0.02)),
        },
    },
    15: {"rows": 73, "months": (0, 18, 36, 54, 72),
        "result_cf": {
            "pols_if": (49.02338457145363, 0.7546309859719811, (
                0.7546309859719811, 0.7058552097396595, 0.6713276802454761,
                0.6348317485765552, 0.6075906434073505)),
            "premiums": (1025360.9022205012, 16605.840682497186, (
                11268.111296325953, 12725.293091910627, 13342.346735731708,
                15402.67296110781, 16271.519530383484)),
            "claims_ge_in": (68023.3514967322, 1016.2711125217719, (
                842.2567237137515, 1004.5086156460434, 964.925913583247, 930.8094869531161,
                899.7764332029183)),
            "claims_ge_out": (206634.82853230287, 3058.0514251743098, (
                2684.1475413959215, 3022.65701133018, 2903.8017547223612, 2801.613661794577,
                2708.436942432847)),
            "claims_np_in": (121980.00888520168, 1929.114988451508, (
                1188.158186472038, 1623.2749411817304, 1668.9245696046173,
                1835.7064679253533, 1890.276608761481)),
            "claims_np_out": (123495.64538846207, 1906.054838201535, (
                1296.0124731257738, 1655.3510827385526, 1683.5940442733115,
                1824.3987955856483, 1867.6807226307956)),
            "claims_np_three": (152932.52678686084, 2444.0866853872126, (
                1476.2741047131267, 2019.2846029451603, 2084.6421949891883,
                2311.3246385126304, 2394.880511960193)),
            "expenses": (71775.26315543508, 1162.4088477748032, (
                788.7677907428168, 890.770516433744, 933.9642715012196, 1078.1871072775468,
                1139.006367126844)),
            "claim_expenses": (20191.990832686788, 298.84817051083394, (
                224.60547088261833, 279.75228761525, 279.1766543151818, 291.11559152313976,
                292.8315365696471)),
            "commissions": (61521.65413323007, 996.3504409498312, (
                676.0866777795571, 763.5175855146376, 800.5408041439024, 924.1603776664685,
                976.291171823009)),
            "net_cf": (198805.63300958954, 4186.627539567254, (
                2091.8023275003493, 1466.1764485053286, 2022.776528598678,
                3405.3568338693294, 4102.339235875749)),
        },
        "result_pols": {
            "pols_if": (49.02338457145363, 0.7546309859719811, (
                0.7546309859719811, 0.7058552097396595, 0.6713276802454761,
                0.6348317485765552, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.007036215052586602, 0.00010253052514720503, (
                9.210414438291243e-05, 9.38750291717494e-05, 9.37221414597562e-05,
                9.88146430982557e-05, 0.00010046630425351872)),
            "pols_lapse": (0.10000909751254917, 0.002236852058488439, (
                0.002236852058488439, 0.001547680475841647, 0.0013574655313833848,
                0.001121619591828481, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.04718206430128302, 0.0075230202976910975, (
                0.0075230202976910975, 0.0, 0.006698764925726329, 0.0,
                0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.1263414, 0.00198242, (
                0.00146364, 0.00159477, 0.001674, 0.00186626, 0.00198242)),
            "lapse_rate": (1.7509999999999994, 0.035, (
                0.035, 0.026, 0.024, 0.021, 0.02)),
        },
    },
    16: {"rows": 60, "months": (0, 14, 29, 44, 59),
        "result_cf": {
            "pols_if": (39.46109823721953, 0.714120564132802, (
                0.714120564132802, 0.6845306598618964, 0.6565759441046386,
                0.6311774800438354, 0.6075906434073505)),
            "premiums": (867859.5313066116, 16605.840682497186, (
                12896.55957390849, 13580.764736382947, 14374.876804508927,
                15237.259631935682, 16271.519530383484)),
            "claims_ge_in": (56124.315463969055, 996.2465567314694, (
                996.2465567314694, 964.516302411214, 934.3788691767269, 907.2164376445339,
                882.0472828182709)),
            "claims_ge_out": (168882.25082096562, 2997.2661495317607, (
                2997.2661495317607, 2902.0614525050864, 2811.6302798850193,
                2730.13362628269, 2654.6194543285214)),
            "claims_np_in": (90811.31034203211, 1666.3709285302855, (
                1405.3891988012977, 1456.275928037713, 1509.946037574613,
                1569.1109352754618, 1632.8223079378802)),
            "claims_np_out": (92373.23854852443, 1664.1070455099073, (
                1452.8838554881838, 1498.4361715816847, 1539.7827840281416,
                1582.9030703644955, 1630.6040030965353)),
            "claims_np_three": (112895.14413240869, 2085.0783393816196, (
                1730.6858837770553, 1802.8020965262224, 1878.3082936848741,
                1959.9656712280969, 2043.0999893542028)),
            "expenses": (60750.16719146282, 1162.4088477748032, (
                902.7591701735944, 950.6535315468064, 1006.241376315625, 1066.608174235498,
                1139.006367126844)),
            "claim_expenses": (15632.587779236996, 270.74666462159325, (
                257.474149329893, 258.7227585318576, 260.2213879304813, 262.4798922238583,
                265.29579112606234)),
            "commissions": (52071.57187839669, 996.3504409498312, (
                773.7935744345093, 814.8458841829768, 862.4926082705356, 914.2355779161409,
                976.291171823009)),
            "net_cf": (218318.94514961517, 5151.445908431183, (
                2380.061035640725, 2932.4506110593857, 3571.8751676429106,
                4244.606246764906, 5047.733162772159)),
        },
        "result_pols": {
            "pols_if": (39.46109823721953, 0.714120564132802, (
                0.714120564132802, 0.6845306598618964, 0.6565759441046386,
                0.6311774800438354, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.00582399954623905, 0.00010253052514720503, (
                9.497427781943916e-05, 9.556537176250188e-05, 9.65947855632962e-05,
                9.824583846355437e-05, 0.00010046630425351872)),
            "pols_lapse": (0.07544725050905302, 0.0015658033535135376, (
                0.0015658033535135376, 0.0013841627617646713, 0.0012158545829808764,
                0.0011151632367559898, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.03244570497194746, 0.006944441817226401, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.10657739999999999, 0.00198242, (
                0.00159477, 0.001674, 0.001764, 0.00186626, 0.00198242)),
            "lapse_rate": (1.3559999999999999, 0.026, (
                0.026, 0.024, 0.022, 0.021, 0.02)),
        },
    },
    17: {"rows": 55, "months": (0, 13, 27, 40, 54),
        "result_cf": {
            "pols_if": (35.90706461427694, 0.7058552097396595, (
                0.7058552097396595, 0.6786309117719558, 0.6526464612381726,
                0.629964070968616, 0.6075906434073505)),
            "premiums": (803675.9625255995, 16605.840682497186, (
                12747.292572390235, 13463.716522896682, 14288.845885133856,
                15207.966715595285, 16271.519530383484)),
            "claims_ge_in": (51166.19783342009, 984.7158275130314, (
                984.7158275130314, 956.2034487341922, 928.7867883364446, 905.4723566317739,
                882.0472828182709)),
            "claims_ge_out": (153965.46336606386, 2962.5752749361895, (
                2962.5752749361895, 2877.0495246028927, 2794.803204341289,
                2724.885072550286, 2654.6194543285214)),
            "claims_np_in": (83816.97252748445, 1666.3709285302855, (
                1389.122982182129, 1443.724757390951, 1500.9092960716498,
                1566.0943931631589, 1632.8223079378802)),
            "claims_np_out": (85142.52943303225, 1664.1070455099073, (
                1436.0679275331224, 1485.5216354483134, 1530.5674752398052,
                1579.8600135199456, 1630.6040030965353)),
            "claims_np_three": (104281.87050519536, 2085.0783393816196, (
                1710.6546273042811, 1787.2643290467242, 1867.066973736668,
                1956.1977292343145, 2043.0999893542028)),
            "expenses": (56257.31737679196, 1162.4088477748032, (
                892.3104800673166, 942.4601566027678, 1000.21921195937, 1064.55767009167,
                1139.006367126844)),
            "claim_expenses": (14351.191009955879, 270.74666462159325, (
                254.4940991840626, 256.49291085669216, 258.6640121317757,
                261.97528695298433, 265.29579112606234)),
            "commissions": (48220.557751535955, 996.3504409498312, (
                764.8375543434141, 807.822991373801, 857.3307531080313, 912.4780029357171,
                976.291171823009)),
            "net_cf": (206473.86272211958, 5151.445908431183, (
                2352.5137993266885, 2907.1767688403484, 3550.498170208822,
                4236.446190515435, 5047.733162772159)),
        },
        "result_pols": {
            "pols_if": (35.90706461427694, 0.7058552097396595, (
                0.7058552097396595, 0.6786309117719558, 0.6526464612381726,
                0.629964070968616, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.005351331773263105, 0.00010253052514720503, (
                9.38750291717494e-05, 9.474172476963521e-05, 9.601668403784581e-05,
                9.805696545118716e-05, 0.00010046630425351872)),
            "pols_lapse": (0.0676545638888866, 0.001547680475841647, (
                0.001547680475841647, 0.001372233111146048, 0.0012085779232207435,
                0.0011130193877838482, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.03244570497194746, 0.006944441817226401, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.09860355, 0.00198242, (
                0.00159477, 0.001674, 0.001764, 0.00186626, 0.00198242)),
            "lapse_rate": (1.2260000000000002, 0.026, (
                0.026, 0.024, 0.022, 0.021, 0.02)),
        },
    },
    18: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.6075906434073505, 0.6075906434073505, (
                0.6075906434073505,)),
            "premiums": (16271.519530383484, 16271.519530383484, (
                16271.519530383484,)),
            "claims_ge_in": (847.630101692834, 847.630101692834, (
                847.630101692834,)),
            "claims_ge_out": (2550.144835093154, 2550.144835093154, (
                2550.144835093154,)),
            "claims_np_in": (1195.7383254666013, 1195.7383254666013, (
                1195.7383254666013,)),
            "claims_np_out": (1236.1479011939707, 1236.1479011939707, (
                1236.1479011939707,)),
            "claims_np_three": (1472.508428513155, 1472.508428513155, (
                1472.508428513155,)),
            "expenses": (1139.006367126844, 1139.006367126844, (
                1139.006367126844,)),
            "claim_expenses": (219.06508775879144, 219.06508775879144, (
                219.06508775879144,)),
            "commissions": (976.291171823009, 976.291171823009, (
                976.291171823009,)),
            "net_cf": (6634.9873117151255, 6634.9873117151255, (
                6634.9873117151255,)),
        },
        "result_pols": {
            "pols_if": (0.6075906434073505, 0.6075906434073505, (
                0.6075906434073505,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.00010046630425351872, 0.00010046630425351872, (
                0.00010046630425351872,)),
            "pols_lapse": (0.0010218850772764194, 0.0010218850772764194, (
                0.0010218850772764194,)),
            "pols_suspend": (0.0, 0.0, (
                0.0,)),
            "pols_renewal_decline": (0.006064682920258206, 0.006064682920258206, (
                0.006064682920258206,)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.6004036091055623,)),
            "mort_rate": (0.00198242, 0.00198242, (
                0.00198242,)),
            "lapse_rate": (0.02, 0.02, (
                0.02,)),
        },
    },
    19: {"rows": 90, "months": (0, 22, 44, 66, 89),
        "result_cf": {
            "pols_if": (62.52382176264679, 0.8087394341708535, (
                0.8087394341708535, 0.7388375282039312, 0.6872373774251023,
                0.644422680087455, 0.6118850599450203)),
            "premiums": (1662268.4074728722, 24071.99392480714, (
                12861.366676460928, 15564.778450805545, 18939.535286972485,
                22447.18741437724, 23606.796533759807)),
            "claims_ge_in": (686274.9386920631, 8594.618496511313, (
                8594.618496511313, 7851.758449652531, 7681.5870304403825, 7203.026296428289,
                6839.337461830873)),
            "claims_ge_out": (2127456.5237624324, 29180.132283279952, (
                29180.132283279952, 26658.00120275535, 22569.913813315336,
                21163.814464536543, 20095.22985836067)),
            "claims_np_in": (1870377.210874015, 25671.970014475984, (
                15120.82206490778, 16142.363310770068, 22458.285626401153,
                24608.890495197524, 25175.852679489773)),
            "claims_np_out": (2133904.7205947223, 27426.215210242033, (
                18921.977747034078, 19926.085847453363, 25236.367755451298,
                27107.088392042657, 26896.196641694663)),
            "claims_np_three": (2735937.4087886927, 37567.69887496353, (
                22271.163425181177, 24026.012839692008, 32631.591167688282,
                35865.79054446984, 36841.69356111727)),
            "expenses": (116358.78852310106, 1685.0395747364998, (
                900.295667352265, 1089.5344915563883, 1325.767470088074, 1571.3031190064069,
                1652.4757573631866)),
            "claim_expenses": (286618.52408135775, 3543.9367837209543, (
                2822.661420507429, 2838.1266495096997, 3317.3323617988935,
                3478.4583057802456, 3475.4493060747973)),
            "commissions": (99736.10444837232, 1444.3196354884283, (
                771.6820005876557, 933.8867070483326, 1136.372117218349, 1346.8312448626343,
                1416.4077920255884)),
            "net_cf": (-8394395.812291883, 100732.52819317055, (
                -85721.98642890072, -83900.9910476322, -97417.68205542928,
                -99898.0154479469, -98785.84652419701)),
        },
        "result_pols": {
            "pols_if": (62.52382176264679, 0.8087394341708535, (
                0.8087394341708535, 0.7388375282039312, 0.6872373774251023,
                0.644422680087455, 0.6118850599450203)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.004780875729899117, 5.645176065876574e-05, (
                5.340293263663979e-05, 5.212673907796984e-05, 5.272934384344423e-05,
                5.4880567968209136e-05, 5.536081605897406e-05)),
            "pols_lapse": (0.14396849488769334, 0.00309697881191247, (
                0.00309697881191247, 0.0018728569079062573, 0.0013897233031848135,
                0.0011386451051242162, 0.0010291847719346766)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.055297554339804794, 0.007900202714111496, (
                0.0, 0.0, 0.0, 0.0, 0.0061080051435702665)),
            "pols_maturity": (0.6046925092134564, 0.6046925092134564, (
                0.0, 0.0, 0.0, 0.0, 0.6046925092134564)),
            "mort_rate": (0.08320559999999999, 0.00108517, (
                0.0007921, 0.0008463, 0.00092033, 0.00102147, 0.00108517)),
            "lapse_rate": (2.406, 0.045, (
                0.045, 0.03, 0.024, 0.021, 0.02)),
        },
    },
    20: {"rows": 59, "months": (0, 14, 29, 43, 58),
        "result_cf": {
            "pols_if": (38.814348737309274, 0.7131552964177852, (
                0.7131552964177852, 0.6839435140194858, 0.6563900079334581,
                0.6325448506984322, 0.6092446127133756)),
            "premiums": (1785871.2005631132, 43792.49515476302, (
                19860.33654783123, 23713.955378125265, 28686.63834717712, 34995.75333411983,
                42928.85882358988)),
            "claims_ge_in": (23664.776516583206, 413.60622195455903, (
                397.9824938451806, 398.8562327569352, 400.01327044692584, 402.8283738111049,
                405.44945082706664)),
            "claims_ge_out": (84749.45258347233, 1492.5538734056026, (
                1420.890540459023, 1424.009992630268, 1428.1408876673293, 1444.159530528599,
                1463.119063930809)),
            "claims_np_in": (72634.87420981977, 1939.1629537926117, (
                690.2508877627351, 894.9630880889584, 1140.2643808465848,
                1468.8048184096915, 1900.9205204021)),
            "claims_np_out": (77874.38404041166, 1839.7605595902635, (
                842.4505691706951, 1067.5477915505542, 1275.2868753853927,
                1558.6729806350947, 1803.4784511078294)),
            "claims_np_three": (89592.32332170515, 2457.381343686297, (
                813.4305222316497, 1064.4619155265095, 1393.9442144593202,
                1832.9402034450522, 2408.9190717729384)),
            "expenses": (125010.98403941793, 3065.4746608334117, (
                1390.2235583481863, 1659.9768764687688, 2008.0646843023985,
                2449.7027333883884, 3005.020117651292)),
            "claim_expenses": (10455.474320159761, 244.27394857288, (
                124.95015040407851, 145.49517061659674, 169.1294888641666,
                201.22217720488624, 239.4565967412223)),
            "commissions": (107152.2720337868, 2627.549709285781, (
                1191.6201928698738, 1422.8373226875158, 1721.198300830627,
                2099.7452000471894, 2575.7315294153927)),
            "net_cf": (1194736.6594977565, 29712.731883641613, (
                12988.537632739808, 15635.806987799162, 19150.596244374374,
                23537.67731664982, 29126.764021741226)),
        },
        "result_pols": {
            "pols_if": (38.814348737309274, 0.7131552964177852, (
                0.7131552964177852, 0.6839435140194858, 0.6563900079334581,
                0.6325448506984322, 0.6092446127133756)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.004577619978683869, 7.903927264167118e-05, (
                7.850588846121659e-05, 7.767894340018809e-05, 7.715435316205085e-05,
                7.720329981196842e-05, 7.748053096226672e-05)),
            "pols_lapse": (0.07400867643672039, 0.001563722709364314, (
                0.001563722709364314, 0.0013830115237743158, 0.0012155462189672157,
                0.0011176166645771209, 0.0010247059547743703)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.03250799803701736, 0.006952973431725019, (
                0.0, 0.0, 0.0, 0.0, 0.00608142426227639)),
            "pols_maturity": (0.6020610019653626, 0.6020610019653626, (
                0.0, 0.0, 0.0, 0.0, 0.6020610019653626)),
            "mort_rate": (0.08364605, 0.00152503, (
                0.00132019, 0.00136205, 0.00140961, 0.00146364, 0.00152503)),
            "lapse_rate": (1.33, 0.026, (
                0.026, 0.024, 0.022, 0.021, 0.02)),
        },
    },
    21: {"rows": 107, "months": (0, 26, 53, 79, 106),
        "result_cf": {
            "pols_if": (64.74039514392335, 0.8547476849597722, (
                0.8547476849597722, 0.6959011404161477, 0.5876823904023474,
                0.5055904794406142, 0.43446419019055416)),
            "premiums": (2087120.976482408, 22022.816439190574, (
                19181.76204918215, 18776.1048111758, 19144.15956999475, 19965.371462794163,
                20877.452581409198)),
            "claims_ge_in": (175417.9016151331, 1955.629880876856, (
                1955.629880876856, 1624.198207910388, 1808.724032358766, 1587.3447738264813,
                1391.454831531908)),
            "claims_ge_out": (454830.0471431671, 5229.235041241179, (
                5229.235041241179, 4343.774317355759, 4569.526765068187, 4010.9189981457152,
                3516.5272082776646)),
            "claims_np_in": (327231.3226884763, 3565.5686740780397, (
                2758.776020721765, 2624.686547578834, 3348.2614894548983,
                3366.0996254932047, 3380.130380887754)),
            "claims_np_out": (253724.10361236442, 2581.9555804802158, (
                2405.3280860740188, 2257.8251372788227, 2503.429439451387,
                2467.794245718098, 2319.973093764935)),
            "claims_np_three": (353202.81180909026, 3727.2175710108445, (
                3118.1665017498453, 2995.7810830256567, 3486.863965852293,
                3516.0306271696277, 3533.3722330309756)),
            "expenses": (146098.46835376855, 1541.5971507433403, (
                1342.7233434427508, 1314.327336782306, 1340.0911698996326,
                1397.5760023955916, 1461.421680698644)),
            "claim_expenses": (46932.185606046936, 486.29404357992877, (
                464.01406591990985, 415.38795879448384, 471.5041707655659,
                448.44564811059377, 424.2437324247971)),
            "commissions": (125227.25858894447, 1321.3689863514344, (
                1150.905722950929, 1126.566288670548, 1148.649574199685, 1197.9222877676498,
                1252.6471548845518)),
            "net_cf": (204456.87706541683, 3795.055734873299, (
                756.9833862048979, 2073.5579337790005, 467.1089629443354,
                1973.2392541672011, 3597.682265907967)),
        },
        "result_pols": {
            "pols_if": (64.74039514392335, 0.8547476849597722, (
                0.8547476849597722, 0.6959011404161477, 0.5876823904023474,
                0.5055904794406142, 0.43446419019055416)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.02669484288867534, 0.0002902693013596084, (
                0.00024118629595812433, 0.00023638233899158918, 0.00024324327077351296,
                0.0002577031667176249, 0.0002751729594489928)),
            "pols_lapse": (0.18380245971352266, 0.004394737887504093, (
                0.004394737887504093, 0.0020623180376784025, 0.001288208993672851,
                0.0009359185061957503, 0.000730367821816618)),
            "pols_suspend": (0.16358642807366425, 0.0021550746407622504, (
                0.0021550746407622504, 0.0017583159041758224, 0.00148592112322556,
                0.001278670555107591, 0.0010988387483405397)),
            "pols_renewal_decline": (0.0526277417295708, 0.007829445876826437, (
                0.0, 0.0, 0.0, 0.0, 0.00432359810660948)),
            "pols_maturity": (0.4280362125543385, 0.4280362125543385, (
                0.0, 0.0, 0.0, 0.0, 0.4280362125543385)),
            "mort_rate": (0.55517058, 0.00757392, (
                0.00338082, 0.00406853, 0.00495554, 0.00609937, 0.00757392)),
            "lapse_rate": (3.336000000000001, 0.06, (
                0.06, 0.035, 0.026, 0.022, 0.02)),
        },
    },
    22: {"rows": 96, "months": (0, 23, 47, 71, 95),
        "result_cf": {
            "pols_if": (67.19082263360438, 0.8269420725178837, (
                0.8269420725178837, 0.7546309859719811, 0.6960629641228057,
                0.6487404955835943, 0.6075906434073505)),
            "premiums": (420494.41829953366, 4626.405325302405, (
                4373.125524502327, 4191.854521934143, 4266.085163497702, 4386.93731493987,
                4533.263087696192)),
            "claims_ge_in": (89074.96456493894, 1026.4338236469898, (
                922.9643807998003, 850.6792909508891, 1000.4789186140329, 951.2029119744884,
                908.7741975349472)),
            "claims_ge_out": (273642.34783883975, 3088.900708598671, (
                2941.350901416787, 2711.229708185919, 3010.793262506282, 2862.995178583456,
                2735.749987017534)),
            "claims_np_in": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_np_out": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_np_three": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (29434.60928096736, 323.8483727711684, (
                306.1187867151629, 293.42981653539005, 298.62596144483916,
                307.0856120457909, 317.3284161387335)),
            "claim_expenses": (10881.519372113358, 123.46003596736982, (
                115.92945846649762, 106.85726997410424, 120.33816543360945,
                114.42594271673833, 109.33572553657443)),
            "commissions": (25229.66509797202, 277.5843195181443, (
                262.3875314701396, 251.51127131604858, 255.9651098098621,
                263.21623889639216, 271.9957852617715)),
            "net_cf": (-7768.687855297702, 431.0151121284847, (
                -175.625534366061, -21.852835028207977, -420.11625431092415,
                -111.98856927699603, 190.07897620663158)),
        },
        "result_pols": {
            "pols_if": (67.19082263360438, 0.8269420725178837, (
                0.8269420725178837, 0.7546309859719811, 0.6960629641228057,
                0.6487404955835943, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.009209805235374163, 0.00010253052514720503, (
                9.720163307859347e-05, 9.210414438291243e-05, 9.257271202475527e-05,
                9.54420423407058e-05, 0.00010046630425351872)),
            "pols_lapse": (0.16226042919164987, 0.0031665206853491758, (
                0.0031665206853491758, 0.002236852058488439, 0.001526209688140809,
                0.0012013448128932532, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.05506822898529706, 0.007886164684014048, (
                0.0, 0.0075230202976910975, 0.006944441817226401, 0.0064744370872836035,
                0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.15935676, 0.00198242, (
                0.00140961, 0.00146364, 0.00159477, 0.001764, 0.00198242)),
            "lapse_rate": (2.6760000000000006, 0.045, (
                0.045, 0.035, 0.026, 0.022, 0.02)),
        },
    },
    23: {"rows": 72, "months": (0, 17, 35, 53, 71),
        "result_cf": {
            "pols_if": (48.54502283686653, 0.7469634128540918, (
                0.7469634128540918, 0.7088105563842498, 0.6751252438900872,
                0.6394890133584397, 0.6132010610946864)),
            "premiums": (771388.0897868257, 12441.531316928409, (
                9456.492101720802, 9801.784211500673, 10209.168449756839,
                11602.097332986223, 12205.558412900155)),
            "claims_ge_in": (47848.95963593319, 706.232980966408, (
                673.2088430396092, 698.3291724397172, 671.7933940156777, 649.1233279006499,
                628.6637239835651)),
            "claims_ge_out": (189915.63798744886, 2796.634128689359, (
                2700.9666028617, 2765.3355894422643, 2660.4449294772908, 2571.0268596994406,
                2490.1629638137397)),
            "claims_np_in": (79922.70078456055, 1252.5715472132426, (
                949.685025411239, 1054.3730169496755, 1085.6107804070177,
                1190.7169682654787, 1228.8145885262595)),
            "claims_np_out": (97741.8233713458, 1494.610476374951, (
                1225.8918291223524, 1302.7173624234917, 1326.4274940992627,
                1431.053843846218, 1466.2628746596083)),
            "claims_np_three": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (53997.166285077816, 870.9071921849887, (
                661.9544471204562, 686.1248948050472, 714.6417914829788, 812.1468133090357,
                854.3890889030109)),
            "claim_expenses": (12462.873653378652, 177.78917142773318, (
                166.49256901304702, 174.62265423765447, 172.32829793997746,
                175.2576299913536, 174.41712452949517)),
            "commissions": (46283.285387209544, 746.4918790157045, (
                567.389526103248, 588.1070526900404, 612.5501069854103, 696.1258399791733,
                732.3335047740093)),
            "net_cf": (243215.64268187137, 4720.03736004221, (
                2510.9032590491497, 2532.1744685127824, 2965.3716553492227,
                4076.6460499948735, 4630.514543710467)),
        },
        "result_pols": {
            "pols_if": (48.54502283686653, 0.7469634128540918, (
                0.7469634128540918, 0.7088105563842498, 0.6751252438900872,
                0.6394890133584397, 0.6132010610946864)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0027250904236262984, 4.131653136535134e-05, (
                4.131653136535134e-05, 3.940064628516931e-05, 3.7744353712125226e-05,
                3.627193907310139e-05, 3.509483264797418e-05)),
            "pols_lapse": (0.0983161230784579, 0.001893483824926921, (
                0.001893483824926921, 0.0015542807825046842, 0.0013652587152725916,
                0.00112995983740712, 0.0010314325637410528)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.03990901099069303, 0.007240737323230487, (
                0.0, 0.0, 0.006737222408211024, 0.0, 0.006121345336982974)),
            "pols_maturity": (0.6060131883613145, 0.6060131883613145, (
                0.0, 0.0, 0.0, 0.0, 0.6060131883613145)),
            "mort_rate": (0.04851900000000001, 0.00068657, (
                0.00066355, 0.00066684, 0.00067068, 0.00068043, 0.00068657)),
            "lapse_rate": (1.7159999999999995, 0.03, (
                0.03, 0.026, 0.024, 0.021, 0.02)),
        },
    },
    24: {"rows": 48, "months": (0, 11, 23, 35, 47),
        "result_cf": {
            "pols_if": (30.679763754741813, 0.6828919397029652, (
                0.6828919397029652, 0.6657831359200954, 0.6421453609408301,
                0.6198077355661651, 0.5986110303991222)),
            "premiums": (1009040.5451449801, 23265.541924738536, (
                19455.888370374196, 18968.451109517173, 20045.292355071015,
                21336.0516734071, 22744.759854137046)),
            "claims_ge_in": (71222.26855957028, 1562.4305349898998, (
                1562.4305349898998, 1523.286248912759, 1483.8959667252666,
                1446.6000339553427, 1411.099271730631)),
            "claims_ge_out": (164305.1723003768, 3595.7413526065197, (
                3595.7413526065197, 3505.655601583518, 3420.661021828812,
                3340.1473452715436, 3263.4511282118856)),
            "claims_np_in": (111326.41450541808, 2496.50317954511, (
                2204.0959468470273, 2148.8757240257905, 2240.4618466811025,
                2337.68984004393, 2440.6207892138423)),
            "claims_np_out": (74279.05807861152, 1615.7055418610018, (
                1513.2250521944434, 1475.313533560062, 1514.2568100356323,
                1547.651225907158, 1579.5391598229382)),
            "claims_np_three": (126766.18855845345, 2860.8809285155617, (
                2491.2273038762055, 2428.8134479752484, 2545.266106870735,
                2668.2069930388643, 2796.842209859607)),
            "expenses": (70632.83816014862, 1628.5879347316977, (
                1361.9121859261938, 1327.7915776662023, 1403.1704648549712,
                1493.523617138497, 1592.1331897895934)),
            "claim_expenses": (16436.973060072905, 352.64016795856384, (
                341.00160571542284, 332.45833668172133, 336.13625256424643,
                340.20886314650517, 344.7465767651671)),
            "commissions": (60542.4327086988, 1395.932515484312, (
                1167.3533022224517, 1138.1070665710304, 1202.7175413042607,
                1280.163100404426, 1364.6855912482226)),
            "net_cf": (313529.1992136296, 8133.7090412785, (
                5218.901085996032, 5088.14957254084, 5898.726344205989, 6881.860654500832,
                7951.64193749516)),
        },
        "result_pols": {
            "pols_if": (30.679763754741813, 0.6828919397029652, (
                0.6828919397029652, 0.6657831359200954, 0.6421453609408301,
                0.6198077355661651, 0.5986110303991222)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.009969868907808745, 0.0002292669715017517, (
                0.00019269332970977114, 0.0001878656956777949, 0.00019848279969422692,
                0.00021053507998362641, 0.0002241349987101677)),
            "pols_lapse": (0.056306652716413594, 0.0013806522808691053, (
                0.0013806522808691053, 0.0013460621684480455, 0.001188939232631985,
                0.0010948736420540559, 0.0010065720597547574)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.025208897971492582, 0.006642492080559697, (
                0.0, 0.006642492080559697, 0.0064075793890850385, 0.006185023268441274,
                0.0059738032334065725)),
            "pols_maturity": (0.5914065201072507, 0.5914065201072507, (
                0.0, 0.0, 0.0, 0.0, 0.5914065201072507)),
            "mort_rate": (0.18763236, 0.00448386, (
                0.00338082, 0.00338082, 0.00370282, 0.00406853, 0.00448386)),
            "lapse_rate": (1.044, 0.024, (
                0.024, 0.024, 0.022, 0.021, 0.02)),
        },
    },
    25: {"rows": 60, "months": (0, 14, 29, 44, 59),
        "result_cf": {
            "pols_if": (39.761206679384124, 0.7168032257313486, (
                0.7168032257313486, 0.6883120683305252, 0.6615339194705462,
                0.6373210659738103, 0.6149393756577576)),
            "premiums": (618908.5579449498, 11818.981166656788, (
                9167.306059314218, 9687.379551906577, 10256.018047484937,
                10894.462552855066, 11601.22831580789)),
            "claims_ge_in": (20360.24503329631, 360.0164271726018, (
                360.0164271726018, 349.16373022872557, 338.9356343423724,
                329.79552756411607, 321.39577570713084)),
            "claims_ge_out": (139164.879741078, 2460.614855414308, (
                2460.614855414308, 2386.5115265671125, 2316.6722723241005,
                2254.2649594766026, 2196.914041081577)),
            "claims_np_in": (32036.28130349903, 585.8551339845111, (
                497.17956922909747, 514.2595388058124, 532.5291587009989, 552.900387277991,
                575.0613418791908)),
            "claims_np_out": (41807.802557869436, 754.1532782687837, (
                655.6521016026562, 677.0969192085372, 696.7709496593885, 717.367982384637,
                740.2587619814275)),
            "claims_np_three": (25439.71788690606, 471.4240283793117, (
                388.1522637404523, 405.13253303810694, 423.04172036896557,
                442.5150194426231, 462.7385144005037)),
            "expenses": (43323.5990561465, 827.3286816659752, (
                641.7114241519953, 678.1165686334605, 717.9212633239456, 762.6123786998547,
                812.0859821065524)),
            "claim_expenses": (7764.267795679465, 131.3103136234669, (
                130.84845651477346, 129.96492743544883, 129.23849206187478,
                128.90531628437907, 128.89105305149488)),
            "commissions": (37134.513476697, 709.1388699994072, (
                550.0383635588531, 581.2427731143946, 615.3610828490962, 653.667753171304,
                696.0736989484734)),
            "net_cf": (271877.2510937781, 5774.192847252376, (
                3483.092597929481, 3965.8910348749787, 4485.547473854193, 5052.433228553558,
                5667.80914665154)),
        },
        "result_pols": {
            "pols_if": (39.761206679384124, 0.7168032257313486, (
                0.7168032257313486, 0.6883120683305252, 0.6615339194705462,
                0.6373210659738103, 0.6149393756577576)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0003045623988522535, 5.9736340109277884e-06, (
                5.9736340109277884e-06, 5.4860876713776485e-06, 5.0422023912811816e-06,
                4.645725722071502e-06, 4.286804254568157e-06)),
            "pols_lapse": (0.07601457653665743, 0.00157188139622734, (
                0.00157188139622734, 0.001391992239275515, 0.0012252067304705828,
                0.001126184801400567, 0.0010344084801331684)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.03272241322620249, 0.006980965252281471, (
                0.0, 0.0, 0.0, 0.0, 0.006139006803733699)),
            "pols_maturity": (0.6077616735696362, 0.6077616735696362, (
                0.0, 0.0, 0.0, 0.0, 0.6077616735696362)),
            "mort_rate": (0.005498640000000001, 0.0001, (
                0.0001, 9.564e-05, 9.146e-05, 8.747e-05, 8.365e-05)),
            "lapse_rate": (1.3559999999999999, 0.026, (
                0.026, 0.024, 0.022, 0.021, 0.02)),
        },
    },
    26: {"rows": 20, "months": (0, 4, 9, 14, 19),
        "result_cf": {
            "pols_if": (11.96061510853842, 0.6162727763726403, (
                0.6162727763726403, 0.6100550826156573, 0.5963263716583251,
                0.5887115292053585, 0.5811939251579689)),
            "premiums": (853204.0481950308, 44353.540239992166, (
                41416.70288978141, 40998.84186319454, 44239.68188280213, 43674.75934420959,
                43117.05063404049)),
            "claims_ge_in": (55491.40292542926, 2842.39334859355, (
                2842.39334859355, 2813.715899165289, 2777.8998507656233, 2742.4272124268646,
                2707.407545087175)),
            "claims_ge_out": (146644.76916468094, 7510.961279528091, (
                7510.961279528091, 7435.181756487104, 7341.379083499818, 7247.632692655333,
                7155.083404657112)),
            "claims_np_in": (81548.66269187107, 4205.009464230996, (
                4009.7191642638313, 3969.264341706777, 4194.214937639087, 4140.656538276028,
                4087.782057640307)),
            "claims_np_out": (53131.53433026953, 2734.9428070331455, (
                2619.5525304033085, 2593.1233645552797, 2727.922034997079,
                2693.087592806116, 2658.697972111951)),
            "claims_np_three": (70437.5777207683, 3638.9988741779775, (
                3453.056236508404, 3418.2176925593726, 3629.6573327499787,
                3583.3081017570844, 3537.5507313771063)),
            "expenses": (59724.28337365215, 3104.747816799452, (
                2899.1692022846987, 2869.918930423618, 3096.777731796149,
                3057.2331540946716, 3018.1935443828347)),
            "claim_expenses": (12217.618404990573, 621.728213033416, (
                613.0704767789155, 606.8850916342146, 620.1321971895476, 612.2133641376428,
                604.3956513262095)),
            "commissions": (51192.24289170184, 2661.2124143995297, (
                2485.0021733868844, 2459.9305117916724, 2654.3809129681276,
                2620.4855606525753, 2587.023038042429)),
            "net_cf": (322815.9566916669, 17241.578027979238, (
                14983.778478033728, 14832.604274871212, 17197.317801196717,
                16977.715127403273, 16760.916689415368)),
        },
        "result_pols": {
            "pols_if": (11.96061510853842, 0.6162727763726403, (
                0.6162727763726403, 0.6100550826156573, 0.5963263716583251,
                0.5887115292053585, 0.5811939251579689)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01001448391904652, 0.000529951321246978, (
                0.0004721745975412131, 0.0004674107378350969, 0.0005285909025182501,
                0.0005218410141415976, 0.0005151773190627871)),
            "pols_lapse": (0.02051732784231233, 0.0010881647740104967, (
                0.0010881647740104967, 0.0010771860717518028, 0.001002216799837146,
                0.0009894189035890677, 0.0009767844312113568)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.011836020837663441, 0.006039001203586495, (
                0.0, 0.0, 0.0, 0.0, 0.005797019634076947)),
            "pols_maturity": (0.5739049437736177, 0.5739049437736177, (
                0.0, 0.0, 0.0, 0.0, 0.5739049437736177)),
            "mort_rate": (0.20026679999999997, 0.01058524, (
                0.00915549, 0.00915549, 0.01058524, 0.01058524, 0.01058524)),
            "lapse_rate": (0.4080000000000001, 0.021, (
                0.021, 0.021, 0.02, 0.02, 0.02)),
        },
    },
    27: {"rows": 133, "months": (0, 33, 66, 99, 132),
        "result_cf": {
            "pols_if": (88.99812240607096, 1.0, (
                0.0, 0.8530894812594155, 0.7349190022777786, 0.6605290857764685,
                0.6075906434073505)),
            "premiums": (1558165.4328114486, 16605.840682497186, (
                0.0, 11189.75576149642, 12072.11953867688, 14532.869885260432,
                16271.519530383484)),
            "claims_ge_in": (115320.6688019329, 1116.1173333333334, (
                0.0, 961.6694364871552, 853.5615132479284, 987.9543017790662,
                927.0405589053997)),
            "claims_ge_out": (357128.91144654725, 3556.900778383333, (
                0.0, 3064.9702812724413, 2721.1260077719567, 2974.1116941890946,
                2791.198198828908)),
            "claims_np_in": (222875.2985325976, 2407.1382826990493, (
                0.0, 1451.977584603607, 1571.0856435979797, 2211.6747721464303,
                2358.6759820329244)),
            "claims_np_out": (223623.97712147157, 2182.533139611395, (
                0.0, 1576.2835824195047, 1664.5050631607708, 2121.509946572492,
                2138.5927569645655)),
            "claims_np_three": (282146.3146810324, 3089.8129807636774, (
                0.0, 1813.7212595010344, 1995.3073536694853, 2816.624282778657,
                3027.606564642055)),
            "expenses": (109071.5802968014, 1162.4088477748032, (
                0.0, 783.2829033047495, 845.0483677073817, 1017.3008919682303,
                1139.006367126844)),
            "claim_expenses": (36032.85511750745, 344.22358747078476, (
                0.0, 266.0586643285123, 264.1675674434436, 333.3562499239722,
                337.2934218412156)),
            "commissions": (93489.9259686869, 996.3504409498312, (
                0.0, 671.3853456897853, 724.3271723206127, 871.9721931156259,
                976.291171823009)),
            "net_cf": (118475.90084487111, 2628.738223942273, (
                0.0, 600.4067038896303, 1432.9908497573215, 1198.3655527868636,
                2575.8145082185624)),
        },
        "result_pols": {
            "pols_if": (88.99812240607096, 1.0, (
                0.0, 0.8530894812594155, 0.7349190022777786, 0.6605290857764685,
                0.6075906434073505)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01164664085720999, 0.00011008245869525979, (
                0.0, 9.688971117015079e-05, 9.346313996465392e-05, 9.717636774814532e-05,
                0.00010046630425351872)),
            "pols_lapse": (0.3155404525344768, 0.008740648656669871, (
                0.0, 0.004386951843782535, 0.0018628184644031123, 0.0012231750543780146,
                0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.07240929750275044, 0.008988118289999994, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.19154364000000002, 0.00198242, (
                0.0, 0.00136205, 0.00152503, 0.001764, 0.00198242)),
            "lapse_rate": (4.596, 0.1, (
                0.0, 0.06, 0.03, 0.022, 0.02)),
        },
    },
    28: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (89.08575955827874, 1.0, (
                0.0, 0.0, 0.0, 0.7239340089395361, 0.6092446127133756)),
            "premiums": (2576905.489120288, 44370.984063172065, (
                0.0, 0.0, 0.0, 16069.523745816174, 43495.93929234009)),
            "claims_ge_in": (57667.08388752295, 515.4286031007206, (
                0.0, 0.0, 0.0, 443.2054754139608, 505.2637822520691)),
            "claims_ge_out": (212448.98683431448, 1948.220358856726, (
                0.0, 0.0, 0.0, 1634.2360991374633, 1909.7993034431513)),
            "claims_np_in": (401557.8740641383, 8489.480854054635, (
                0.0, 0.0, 0.0, 2069.1085445184863, 8322.058923140452)),
            "claims_np_out": (279978.6367836952, 3657.798956286912, (
                0.0, 0.0, 0.0, 2085.2697313162294, 3585.663124345557)),
            "claims_np_three": (531644.4393119541, 11623.58930918581, (
                0.0, 0.0, 0.0, 2672.915669727195, 11394.359300925898)),
            "expenses": (180383.38423842017, 3105.968884422045, (
                0.0, 0.0, 0.0, 1124.8666622071323, 3044.7157504638067)),
            "claim_expenses": (44498.91062644875, 787.035542444544, (
                0.0, 0.0, 0.0, 267.1420656034, 771.5143330232138)),
            "commissions": (154614.32934721728, 2662.2590437903236, (
                0.0, 0.0, 0.0, 964.1714247489704, 2609.756357540405)),
            "net_cf": (714111.8440265767, 11581.20251103035, (
                0.0, 0.0, 0.0, 4808.608073143338, 11352.808417205533)),
        },
        "result_pols": {
            "pols_if": (89.08575955827874, 1.0, (
                0.0, 0.0, 0.0, 0.7239340089395361, 0.6092446127133756)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.009707132307917778, 9.797944927480984e-05, (
                0.0, 0.0, 0.0, 7.746669886962525e-05, 7.748053096226672e-05)),
            "pols_lapse": (0.31574022551951575, 0.008740754456469605, (
                0.0, 0.0, 0.0, 0.0018350115240238192, 0.0010247059547743703)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.0724916402072032, 0.008989423919999998, (
                0.0, 0.0, 0.0, 0.007220215307166426, 0.00608142426227639)),
            "pols_maturity": (0.6020610019653626, 0.6020610019653626, (
                0.0, 0.0, 0.0, 0.0, 0.6020610019653626)),
            "mort_rate": (0.15851388, 0.00152503, (
                0.0, 0.0, 0.0, 0.00128334, 0.00152503)),
            "lapse_rate": (4.596000000000002, 0.1, (
                0.0, 0.0, 0.0, 0.03, 0.02)),
        },
    },
    29: {"rows": 54, "months": (0, 13, 26, 39, 53),
        "result_cf": {
            "pols_if": (35.20120940453728, 0.7042136542346461, (
                0.7042136542346461, 0.67716393693604, 0.6526464612381726, 0.629964070968616,
                0.6075906434073505)),
            "premiums": (1120922.489772339, 23637.065157341658, (
                17983.931153453963, 18956.41960255481, 20222.108606407768,
                21583.04687395688, 23161.18615747155)),
            "claims_ge_in": (50181.482005907055, 982.4257463955114, (
                982.4257463955114, 954.1364541824022, 928.7867883364446, 905.4723566317739,
                882.0472828182709)),
            "claims_ge_out": (151002.8880911277, 2955.6854316872013, (
                2955.6854316872013, 2870.8302982442583, 2794.803204341289,
                2724.885072550286, 2654.6194543285214)),
            "claims_np_in": (82427.84954530232, 1666.3709285302855, (
                1385.892401112418, 1440.6039035478052, 1500.9092960716498,
                1566.0943931631589, 1632.8223079378802)),
            "claims_np_out": (83706.46150549913, 1664.1070455099073, (
                1432.7281700595115, 1482.3104306245884, 1530.5674752398052,
                1579.8600135199456, 1630.6040030965353)),
            "claims_np_three": (102571.21587789108, 2085.0783393816196, (
                1706.6762837546687, 1783.4008566490472, 1867.066973736668,
                1956.1977292343145, 2043.0999893542028)),
            "expenses": (78464.57428406372, 1654.5945610139163, (
                1258.8751807417775, 1326.949372178837, 1415.547602448544,
                1510.8132811769817, 1621.2830310230088)),
            "claim_expenses": (14096.696910771818, 270.74666462159325, (
                253.90224099027932, 255.93845829744302, 258.6640121317757,
                261.97528695298433, 265.29579112606234)),
            "commissions": (67255.34938634034, 1418.2239094404995, (
                1079.0358692072377, 1137.3851761532887, 1213.326516384466,
                1294.9828124374126, 1389.671169448293)),
            "net_cf": (491215.9721654356, 11268.611201545873, (
                6928.709829505357, 7704.864652677142, 8712.436737717126, 9782.765928290022,
                11041.743128338776)),
        },
        "result_pols": {
            "pols_if": (35.20120940453728, 0.7042136542346461, (
                0.7042136542346461, 0.67716393693604, 0.6526464612381726, 0.629964070968616,
                0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.005257456744091356, 0.00010253052514720503, (
                9.365671092631628e-05, 9.45369245995613e-05, 9.601668403784581e-05,
                9.805696545118716e-05, 0.00010046630425351872)),
            "pols_lapse": (0.06610688341304496, 0.001544081149279962, (
                0.001544081149279962, 0.0013692667985184587, 0.0012085779232207435,
                0.0011130193877838482, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.03244570497194746, 0.006944441817226401, (
                0.0, 0.0, 0.0, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.09700877999999999, 0.00198242, (
                0.00159477, 0.001674, 0.001764, 0.00186626, 0.00198242)),
            "lapse_rate": (1.2000000000000002, 0.026, (
                0.026, 0.024, 0.022, 0.021, 0.02)),
        },
    },
    30: {"rows": 72, "months": (0, 17, 35, 53, 71),
        "result_cf": {
            "pols_if": (48.26875358548166, 0.7447790094714186, (
                0.7447790094714186, 0.7058552097396595, 0.6713276802454761,
                0.6348317485765552, 0.6075906434073505)),
            "premiums": (1247116.688726244, 20503.73473596174, (
                15043.350641184603, 15600.069995836093, 16387.2855914817, 18986.80561877656,
                20090.938277738125)),
            "claims_ge_in": (66515.93541883015, 1006.2090222987841, (
                831.2607619738811, 994.5629857881619, 955.372191666581, 921.5935514387285,
                890.8677556464539)),
            "claims_ge_out": (201913.88122442627, 3027.507580199696, (
                2649.1050385124568, 2992.4666860774782, 2874.801080440336,
                2773.638350561092, 2681.394324032166)),
            "claims_np_in": (111935.82999728667, 1793.0336185272583, (
                1172.6463578436442, 1501.6419437388813, 1543.8710172105618,
                1706.0293013236203, 1756.9349303255547)),
            "claims_np_out": (114099.2315746671, 1781.9888044425234, (
                1279.0925683418147, 1545.1155663161508, 1574.3781260417188,
                1703.7115395927788, 1746.112478663794)),
            "claims_np_three": (139687.39176104806, 2257.5955647567243, (
                1457.0008200768095, 1858.9631211249823, 1920.5095174555245,
                2134.7016331337713, 2212.1439694627998)),
            "expenses": (87298.16821083709, 1435.261431517322, (
                1053.0345448829223, 1092.0048997085266, 1147.1099914037193,
                1329.0763933143594, 1406.3656794416688)),
            "claim_expenses": (19024.568099287746, 284.34831581127503, (
                221.67316640245818, 266.7825090913696, 266.0679579844417, 277.1902312814997,
                278.62360374392307)),
            "commissions": (74827.00132357464, 1230.2240841577045, (
                902.6010384710761, 936.0041997501655, 983.237135488902, 1139.2083371265937,
                1205.4562966642875)),
            "net_cf": (431814.6811162863, 8075.623710766273, (
                5476.93634467954, 4412.528084240377, 5121.938573789915, 7001.656281004119,
                7913.039239757476)),
        },
        "result_pols": {
            "pols_if": (48.26875358548166, 0.7447790094714186, (
                0.7447790094714186, 0.7058552097396595, 0.6713276802454761,
                0.6348317485765552, 0.6075906434073505)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.006944110908203689, 0.00010253052514720503, (
                9.471708390886473e-05, 9.38750291717494e-05, 9.37221414597562e-05,
                9.88146430982557e-05, 0.00010046630425351872)),
            "pols_lapse": (0.09777224545406073, 0.0018878108831629115, (
                0.0018878108831629115, 0.001547680475841647, 0.0013574655313833848,
                0.001121619591828481, 0.0010218850772764194)),
            "pols_suspend": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_renewal_decline": (0.03965904400359192, 0.007213339031644465, (
                0.0, 0.0, 0.006698764925726329, 0.0, 0.006064682920258206)),
            "pols_maturity": (0.6004036091055623, 0.6004036091055623, (
                0.0, 0.0, 0.0, 0.0, 0.6004036091055623)),
            "mort_rate": (0.12487775999999999, 0.00198242, (
                0.00152503, 0.00159477, 0.001674, 0.00186626, 0.00198242)),
            "lapse_rate": (1.7159999999999995, 0.03, (
                0.03, 0.026, 0.024, 0.021, 0.02)),
        },
    },
}
# END generated fingerprint: Medical_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# Medical's own: the comparison on the splice grid (TestTheSplice, whose fixture builds
# it), at the contract's extremes, on the rows of the two clocks, where a sum passes the
# largest float, where the totals' and the sums' order and compensation show, on tables
# that move every array and on keys written as floats; the residuals NaN; the mortality
# array from the table's first age; the refusals; the deepest calls on a 1 MiB stack; a
# Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _medical_c4_also, the spec's c4_also,
# which the conventions' C4 passes on the committed points: every cell of a code at every
# code it takes, in every month of the frame and the month after it, the count at AFT_DECR,
# which no swept cell reads outside the last month, among them (UKLIB-SEC-PLAN.md, M15).
# TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _medical_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _MEDICAL_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code beside a
    month: each of a month and one more parameter, a timing or a kind, read from the space,
    so that such a cell added later, under whatever name, is held with the others."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {size[1] for key, size in sizes.items()
                if isinstance(size, tuple) and key[0] == "t"}
    return width


def _codes_taken(proj, width):
    """``({cell: codes}, lines)``: the codes each cell of :func:`_coded_cells` takes on
    point ``proj``, in modelx, and a line for each other raise.

    Each such cell is asked every code of the caches' inner width, ``width``, in the
    point's first month on the books, and the codes it takes are those it does not refuse
    by its parameter's name, ``invalid timing`` or ``invalid kind``.  A refused call caches
    nothing.
    """
    taken, lines, t = {}, [], proj.t_entry()
    for cell, parameters in sorted(_coded_cells(proj).items()):
        taken[cell] = set()
        for code in range(width):
            try:
                proj.cells[cell](t, code)
            except Exception as err:            # a code the cell does not take
                if _raised(err) != f"ValueError: invalid {parameters[-1]}":
                    lines.append(f"{cell}{(t, code)} raised {_raised(err)}")
                continue
            taken[cell].add(code)
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_medical_c4_also` asks of each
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
# child, until it compares them.  A Medical row runs at most 120 months on the splice
# grid, each with a ledger of ten policy years, so twenty rows hold far less than Term's
# twenty of up to 972 months did (KRLIB-SEC-PLAN.md §6.1, *Record — M2*).
C4_CHUNK = 20


# The contract's extremes (product-spec.md, held by proj_len() and Data): the longest
# cover, a point issued at issue_age_min, 0, and covered to max_cover_age_max, 100, under
# reentry_cycles of 20, 1,200 months, every module on, the 중지 among them, as S point 3
# with a suspension rate of 3%; its twin issued at the valuation date, the same issued
# future_horizon_mth, 120 months, after it, and the same restated in force in its last
# covered month, 1,199, opened with S's state there, S's frame run to 100 years too.
EXTREME_POINT = 3
EXTREME_REFS = {"reentry_cycles": LONGEST_CYCLES}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator from S (:data:`
    EXTREME_POINT`, :data:`EXTREME_REFS`): ``t`` reaches 1,321, the roll-forward's month
    after the month after the 1,320-month frame, and the policy year 100."""
    row = _s_table().loc[[EXTREME_POINT]].assign(suspend_rate=0.03)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=row),
                      name=_name("extremes_s"))
    try:
        s.Projection.reentry_cycles = int(LONGEST_CYCLES)
        last = _point(s, EXTREME_POINT).proj_len() - 1
        rows, companions = build_sec_table(
            _spec(((EXTREME_POINT, last),), ((EXTREME_POINT, 120),)), s)
    finally:
        _release_all(s)
        s.close()
    assert last == 1199 and companions == {}, (last, companions)
    return rows


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest cover, every cell compiled.

    The rows of :func:`_contract_extremes`, the point issued at 0 and covered to 100 under
    20 re-entry cycles, issued now and 120 months on and in force in its last month, with
    the rider, the 3대비급여, the relativity, the 무사고 할인 and the 중지 on, read every
    cache as far as ``spec_sec.py`` sizes it for: ``t`` to 1,321, the roll-forward's month
    after the month after the 1,320-month frame; the policy year ``y`` to 100, the last
    of the longest cover, in every cell of a year, the annual claims' kinds and the band
    shares among them; the band ``b`` to 5; the stream to 7; and every timing and kind.
    modelx sweeps every row fully, and the compiled model must agree everywhere.  A cache
    one too small for the contract raises ``IndexError`` compiled where modelx reads on,
    and fails here, though the spec check passes it, which holds the caches to the spec
    and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows = _contract_extremes(tmp_path / "rows")
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in EXTREME_REFS.items():
            setattr(model.Projection, ref, value)
        reach = {"t": set(), "y": set(), "b": set(), "stream": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _medical_c4_also(p)
            for name, cells in p.cells.items():
                params = tuple(cells.parameters)
                for args in _cached_args(cells):
                    for param, arg in zip(params, args):
                        if param in reach:
                            reach[param].add(arg)
            del p
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 1321, "y": 100, "b": 5, "stream": 7}, {
                name: max(args) for name, args in reach.items()}
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, refs=EXTREME_REFS, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_caps_bind(sec_build,
                                                                              tmp_path):
    """C4 where the limits, the caps and the counters bind: compiled, every cell is
    modelx's.

    The sample traces the committed points alone, at the shipped References, and no
    committed point binds the lower annual limit, the per-visit cap, the visit and act
    counters, the gate or the three sub-limits, or truncates deep: the nine variants do
    (:data:`VARIANTS`), the annual limit of 30,000 won, the per-visit cap of 20,000, the
    heavy cells at 1,000 and 2,000 times the utilisation, the second under a limit of
    10,000,000, the 중지 at 3% a year, the relativity and the 무사고 할인 off, and the
    deep truncations at 40 and 300 times.  S's ten points and the nine variants, as twins
    the generator builds of them, go beside the build; modelx sweeps every row fully, and
    the compiled model must agree everywhere.  The splice grid holds them restated in
    force and issued later (TestTheSplice).
    """
    build = sec_build(SEC)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants()),
                      name=_name("caps_s"))
    try:
        twins, companions = build_sec_table(_spec(), s)
    finally:
        _release_all(s)
        s.close()
    assert companions == {} and len(twins) == len(S_POINTS) + len(VARIANTS)
    folder = compiled_case(build, tmp_path / "caps", model_points=twins)
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_interface_s_edges(
        sec_build, tmp_path):
    """C4 at the in-force interface's edges, counting no policy among them: compiled,
    every cell is modelx's.

    The committed table with the edits of the edges test (:func:`_interface_edges`): the
    anchor in its last covered month counting no policy, a band mix all in 1단계, a 무사고
    share at band 1's and off its square by half the tolerance, a rated claim of 0, a
    rider's share of 1e-300 and one float below 1, a clinic share of 0 and of 1, a
    suspension rate of 1, a utilisation multiplier of 0, a trend multiplier of -4, a row
    in its first month and one issued at the horizon, the months written as floats, each
    of which the frame accepts.  modelx sweeps every row fully, and the compiled model
    must agree everywhere.
    """
    build = sec_build(SEC)
    edit, _ = _interface_edges()
    folder = compiled_case(build, tmp_path / "edges", model_points=edit(_committed()))
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_two_clocks_rows(
        sec_build, tmp_path):
    """C4 on the rows of the two clocks: compiled, each is modelx's, and modelx's is S
    re-based to its valuation date's year.

    The two-clocks test replaces ``Medical_KR_S``'s trend formulas, re-basing them to the
    policy year a row's books open at, which no compiled model can, and holds each row of
    :data:`CLOCK_ROWS`, restated from S so re-based, to it in modelx
    (:func:`test_the_cost_trend_runs_on_the_valuation_clock`; KRLIB-SEC-PLAN.md §6.4,
    *Record — M9*, *Carried*).  The same rows, built the same way, the corridor's two clips
    among them, go beside the build at the shipped References; modelx sweeps every row
    fully, and the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    by_year = {}
    for p, d in CLOCK_ROWS:
        by_year.setdefault(d // 12 + 1, []).append((p, d))
    tables = []
    for year0, rows in sorted(by_year.items()):
        s = _rebased_s(tmp_path / f"s{year0}", year0)
        try:
            built, companions = build_sec_table(_spec(rows), s)
        finally:
            _release_all(s)
            s.close()
        assert companions == {}
        tables.append(built[built["row_kind"] == "derived"])
    table = pd.concat(tables, ignore_index=True)
    table["point_id"] = range(1, len(table) + 1)
    assert len(table) == len(CLOCK_ROWS), table
    folder = compiled_case(build, tmp_path / "clocks", model_points=table)
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
@pytest.mark.parametrize("case, changes, edits, refs, cells", INFINITE,
                         ids=[c[0] for c in INFINITE])
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_total(
        sec_build, tmp_path, case, changes, edits, refs, cells):
    """C4 where a sum passes the largest float: compiled, each total is modelx's infinity,
    its carried error, NaN or infinite, not added back.

    The twin of S point 1 on the inputs of :data:`INFINITE` goes beside the build: the
    3대비급여 past the largest float, which takes the month's and the year's claims totals
    there, a severity stream's mean past it, each of its terms finite, and the surcharge
    pool past it, each of its terms finite in some year.  modelx sweeps
    the row fully, the totals in every month and year and the means among it, and the
    compiled model must agree everywhere, so that a compiled loop whose finite guard
    compiled otherwise than modelx runs it parts here (M2's review, finding 3).
    """
    build = sec_build(SEC)
    table = _at_point_1(_committed(), changes).loc[[1]]
    folder = compiled_case(build, tmp_path / "infinite", model_points=table, edits=edits)
    found = compiled_mismatches(build, folder, refs=refs, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


# The rows on which an order or a compensation shows, each the twin of S point 1, as (case,
# the input files' edits, the References): the claims totals' order in a month and in a
# year (ORDER_MONTH_REFS, ORDER_YEAR_REFS), the surcharge pool's (ORDER_POOL_REFS), the
# severity means' order and compensation (_streams_apart), the residuals' sums'
# compensation (_shares_apart) and their order (_order_shape, ORDER_RESID_REFS).
ORDER_ROWS = [
    ("the month's claims total", {}, ORDER_MONTH_REFS),
    ("the year's claims total", {}, ORDER_YEAR_REFS),
    ("the surcharge pool", {}, ORDER_POOL_REFS),
    ("the severity means", {SEV: _streams_apart}, {}),
    ("the residuals' sums", {SHAPE: _shares_apart}, {}),
    ("the residuals' sums' order", {SHAPE: _order_shape}, ORDER_RESID_REFS),
]


@pytest.mark.cython
@pytest.mark.parametrize("case, edits, refs", ORDER_ROWS, ids=[c[0] for c in ORDER_ROWS])
def test_the_compiled_model_computes_what_modelx_computes_where_a_sum_s_order_shows(
        sec_build, tmp_path, case, edits, refs):
    """C4 on the rows where a sum's order or its compensation shows: compiled, each sum is
    modelx's, in S's order.

    The twin of S point 1 on each row of :data:`ORDER_ROWS`, on which the representation
    tests hold each sum to S's order written out, the reverse parting from it, or to S's
    compensated sum, a plain one parting from it, goes beside the build.  modelx sweeps
    the row fully, and the compiled model must agree everywhere (M2's review, finding 4).
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "order", model_points=_committed().loc[[1]],
                           edits=edits)
    found = compiled_mismatches(build, folder, refs=refs, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_that_move_it(
        sec_build, tmp_path):
    """C4 on tables that move every array: compiled, each ``Data`` array and every cell is
    modelx's.

    The committed points go beside the build with the tables of :data:`MOVED_TABLES`, each
    in another order than its keys', the severity table's streams reversed and the ge_out
    stream six points wide, and the claim-shape table's ids off their positions, on which
    modelx's arrays are S's (:func:`test_each_array_is_s_reading_on_tables_that_move_it`).
    modelx sweeps every point fully, and the compiled model must agree everywhere, every
    ``Data`` array exactly, in dtype and shape too.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "moved", edits=MOVED_TABLES)
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the decile, the flags, the limit and the cap.  And every
# assumption table's numeric key.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "oop_decile", "np_rider", "three_np",
                 "nhi_covered", "reld_on", "noclaim_on", "annual_limit", "visit_cap")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float)),
              UTIL: lambda t: t.assign(age_start=t["age_start"].astype(float)),
              SEV: lambda t: t.assign(point=t["point"].astype(float)),
              SHAPE: lambda t: t.assign(bucket=t["bucket"].astype(float)),
              OOP: lambda t: t.assign(decile=t["decile"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``30.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), and the assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every number of the same type, so that a key read as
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
    found = compiled_mismatches(build, folder, also=_medical_c4_also)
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
    assert want[1] == ("raised", "ValueError: point_id 1: mort_table.csv has no rate at "
                                 "attained age 40"), want
    assert got["values"][0] == want, got["values"]


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


@pytest.mark.cython
def test_no_compiled_check_passes_a_residual_that_is_not_a_number(sec_build, tmp_path):
    """Compiled, a residual NaN reaches its check as in modelx, and the check fails it
    (:func:`test_no_check_passes_a_residual_that_is_not_a_number`).

    The NaN tests replace residuals' and caps' formulas, which no compiled model can, and
    stay on modelx (KRLIB-SEC-PLAN.md §6.4, *Record — M9*, *Carried*); the compiled model
    runs the same source, each ``max`` in it written value first, which C4 holds.  What an
    input the frame accepts does compiled is held here: each input of :data:`NAN_INPUTS`,
    a NaN commission, maintenance or claim expense rate, or a NaN aggregate, set on the
    base ``Projection`` before any ItemSpace is made.  On the twin of the case's S point,
    each residual is NaN at each index modelx's is, and each check is the bool modelx's
    is, the cash flow statement's and the expense split's False where their residuals are
    NaN, every other True.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "nan")
    for case, refs, s_point, failing in NAN_INPUTS:
        model = mx.read_model(folder, name=_name("nan_compiled"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            key = _row_key(model, "twin", s_point, 0)
            p = projection(model, key)
            calls = ([(resid, args) for check, resid, kind in CHECKS
                      for args in _check_args(p, kind)]
                     + [(check, ()) for check, _, _ in CHECKS])
            want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
            del p
        finally:
            _release_all(model)
            model.close()
        got = run_compiled(folder.parent, build.package.name,
                           {"refs": refs, "calls": {key: calls}})
        assert got["exit"] == 0, got["stderr"]
        nan = dict.fromkeys((resid for _, resid, _ in CHECKS), False)
        for (cell, args), modelx_did, compiled_did in zip(calls, want, got["values"][key],
                                                          strict=True):
            assert modelx_did[0] == compiled_did[0] == "ok", (case, cell, args, modelx_did,
                                                              compiled_did)
            m, c = modelx_did[1], compiled_did[1]
            if cell in nan:
                assert math.isnan(c) == math.isnan(m), (case, cell, args, m, c)
                nan[cell] = nan[cell] or math.isnan(c)
            else:
                assert type(c) is bool and c == m == (cell not in failing), (case, cell, m,
                                                                            c)
        assert [check for check, resid, _ in CHECKS if nan[resid]] == list(failing), (
            case, nan)


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the seven files by absolute path.  A refusal names a file by its Reference, so the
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
CASE_FILES = {"model_point_file": TABLE, "mort_table_file": MORT, "lapse_table_file": LAPSE,
              "utilisation_table_file": UTIL, "severity_table_file": SEV,
              "claim_shape_file": SHAPE, "oop_ceiling_file": OOP}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 0.5 to 0, and a
# NaN or an infinity cannot be set at all, which raises as it is set.  The Projection
# docstring and model-sec.md say to set each bound whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.
INT_REFERENCES = (*_BOUNDS, "Data.future_horizon_mth")


def _set_reference(model, ref, value):
    """Set ``ref`` on ``model``'s ``Projection``, or, named ``"Data.<name>"``, on its
    ``Data``, as the compiled refusals' child sets it."""
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)


def _get_reference(model, ref):
    """The value of ``ref`` on ``model``, as :func:`_set_reference` names it."""
    if ref.startswith("Data."):
        return getattr(model.Data, ref[len("Data."):])
    return getattr(model.Projection, ref)


def _held_compiled(refs):
    """Whether the compiled model holds every Reference of ``refs`` as set: a value of an
    int Reference (:data:`INT_REFERENCES`) that is a whole, finite number."""
    return all(ref not in INT_REFERENCES
               or (isinstance(value, (int, float)) and math.isfinite(value)
                   and value == int(value))
               for ref, value in refs.items())


# What a cell refuses inside the caches spec_sec.py sizes, by its own formula, in both
# engines, as (call, arguments), on the anchor's twin: the bands 0 and 1, inside the b
# cache's width of 6, which band_relativity refuses, ValueError("band 1 is solved, not
# tabulated"), Medical_KR_S's own words.  Every timing, kind and stream inside its cache is
# a code its cell takes.
CODES_IN_CACHE = [("band_relativity", (0,)), ("band_relativity", (1,))]

# Projection's idx past the extract's last row, 30, and -1, beside the last row, 29, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(30, "point_id", ()), (30, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (29, "point_id", ()),
             (29, "proj_len", ()), (29, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first row, the anchor's
# twin: each cache passed at either end, a month either side of the t cache, in a cell of
# t alone and in the count and the claims; a timing and a kind past their codes; a policy
# year either side of the y cache, in a cell of y alone, the trend, the 급여 base premium
# and the bands' residual, and past it in the annual claims and the band shares; a kind
# past its codes in the annual claims and a band past the band shares' width; a band
# either side of the b cache; and a stream either side of the stream cache.  And each cell
# inside its cache that reads past another's (JPLIB-SEC-PLAN.md §4, *Decided at the review
# of M18*; M2's review, finding 7): the roll-forward's residual at 1,321, the t cache's
# last month, which reads the count at 1,322, past it; no cell of a year reads the year
# after.  modelx answers a month outside cover with zero, refuses a code it does not
# take, ``band 1 is solved, not tabulated`` for a band no relativity is tabulated for, and
# computes a trend, a base premium, an annual claim and a band share at any policy year,
# the anchor's frame and its tables reaching them, and the bands' residual at 101.  None
# is a number modelx computes in a projection.
COMPILED_ONLY = [
    ("net_cf", (1322,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (1322, 0), ("ok", 0.0)), ("claims", (1322, 0), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (1321,), ("ok", 0.0)),
    ("pols_if_at", (0, 6), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 6), ("raised", "ValueError: invalid kind")),
    ("trend_ge", (101,), None), ("trend_ge", (-1,), None), ("prem_ge_base", (101,), None),
    ("check_band_shares_resid", (101,), None),
    ("claims_ann_pp", (101, 0), None), ("claims_ann_pp", (-1, 0), None),
    ("claims_ann_pp", (1, 6), ("raised", "ValueError: invalid kind")),
    ("band_share", (101, 2), None), ("band_share", (1, 6), ("ok", 0.0)),
    ("band_relativity", (6,), ("raised", "ValueError: band 1 is solved, not tabulated")),
    ("band_relativity", (-1,), ("raised", "ValueError: band 1 is solved, not tabulated")),
    ("sev_mean", (8,), ("raised", "ValueError: invalid stream")),
    ("sev_mean", (-1,), ("raised", "ValueError: invalid stream")),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits, the References, [(position, cell, arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another; a case that edits the
    committed table edits it first, by its own labels, and is then relabelled.  A position,
    not a label, since a table ``Data`` refuses has no keys to give: each is the row's place
    in the table written, ``Projection``'s ``idx``, which the test indexes ``Projection``
    by in modelx too.  A case that sets an int Reference to a value the compiled model
    cannot hold as set is left out (:func:`_held_compiled`), and held by itself instead
    (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def at(point):
        return list(committed.index).index(point)

    in_force = _label(committed, "derived", 1, 65)
    future = _label(committed, "future", 1, -13)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (1, 10, in_force, future)]
            if ref.endswith("_tol"):
                calls += [(at(in_force), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), None, {ref: value}, calls, ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(at(point), "result_cf", ())],
                      (cell,)))
    for case, ref, edit, edits, cell, _ in TOLERANCES_AT_0:
        cases.append((case, extract(edit), edits, {f"Data.{ref}": 0},
                      [(at(1), "result_cf", ())], (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        cases.append((case, extract(edit), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, ref, value, readers, outcome, _ in DOMAINS:
        if outcome == "refused":
            cases.append((case, extract(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in _readers(committed, readers)],
                          ()))
    moved = _label(committed, "derived", 1, 119)
    cases.append(("past its cover", extract(_then(
        _set("duration_mth", [moved], 120), _set("prem_gross_mth_init", [moved], NAN),
        _set("claims_np_rated_init", [moved], 70000.0))), None, {},
        [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    young = _label(committed, "twin", YOUNGEST_POINT, 0)
    cut = {MORT: _dropped(lambda t: t["age"] < 41)}
    cases.append(("an age below the mortality table", extract(), cut, {},
                  [(at(1), "result_cf", ()), (at(young), "result_cf", ()),
                   (at(1), "mort_rate", (0,)), (at(young), "mort_rate", (0,))], ()))
    cases.append(("an attained age below the utilisation table's first band",
                  extract(_set("issue_age", [young], -1)), None, {"issue_age_min": -1},
                  [(at(young), "util_band", (1,)), (at(young), "adm_rate", (1,)),
                   (at(young), "result_cf", ())], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a band no relativity is tabulated for, inside the caches", extract(),
                  None, {}, [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(), None, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    for horizon, kind, _ in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(at(future), "result_cf", ())], ("model_point_table",)))
    return cases


def _grouped(cases):
    """``cases`` grouped by the inputs they read, each table and edits once: ``[(table,
    edits, [(position in cases, case)...])]``, so that the cases that differ in their
    References alone share one copy of the files and, in modelx, one read."""
    groups = {}
    for i, case in enumerate(cases):
        table, edits = case[1], case[2]
        key = (table.to_csv(), repr(sorted((edits or {}).items(), key=lambda kv: kv[0])))
        groups.setdefault(key, (table, edits, []))[2].append((i, case))
    return list(groups.values())


def _outcomes_in_modelx(model, refs, calls, data):
    """What modelx does on ``model`` under ``refs``: each call's outcome, and each ``Data``
    cell's, :func:`_did`'s.  The References are set before anything is asked and set back
    after, so that the next case on the same read starts from the shipped values."""
    kept = {ref: _get_reference(model, ref) for ref in refs}
    try:
        for ref, value in refs.items():
            _set_reference(model, ref, value)
        want = [_did(lambda: model.Projection[idx].cells[cell](*args))
                for idx, cell, args in calls]
        want_data = [_did(model.Data.cells[name]) for name in data]
    finally:
        for ref, value in kept.items():
            _set_reference(model, ref, value)
        _release_all(model)
    return want, want_data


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
    call that names the point it projects, ``point_id 108: ...``, from :func:`proj_len`,
    the mortality reader and the utilisation band, names that row's label, the References
    held alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    cases = [case for case in _refusal_cases()
             if set(case[1].index) <= set(EXTRACT_LABELS) and not case[5]]
    named, by_row = [], 0
    for i, (table, edits, members) in enumerate(_grouped(cases)):
        model = mx.read_model(_sec_inputs(tmp_path / f"case{i:03d}", table, edits),
                              name=_name("named"))
        try:
            for _, (case, _, _, refs, calls, _) in members:
                want, _ = _outcomes_in_modelx(model, refs, calls, ())
                named += [(case, idx, list(table.index), text)
                          for (idx, _, _), (did, text) in zip(calls, want)
                          if did == "raised" and NAMED.search(text)]
        finally:
            _release_all(model)
            model.close()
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
# anything computes; and each bound at a value that is not whole, and the horizon at 12.5
# and -0.5, which modelx refuses by name and the compiled model truncates toward 0 as it is
# set, 0.5 to 0 and -0.5 to 0.  The refusal test holds it to every value of an int
# Reference its cases leave out, and to no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half))) for ref, half in zip(_BOUNDS, (0.5, 64.5, 99.5))],
    ("Data.future_horizon_mth", 12.5, ("ok", 12)),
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
    of :data:`MALFORMED`, refused by a projection and by the ``Data`` reader that checks
    the file; every value of :data:`NONFINITE_DOMAINS` but the bounds', by the reports of
    the anchor's twin, the cell outside 국민건강보험, a point in force and the point issued
    later, and under a tolerance by each check of the point in force, the bounds not finite
    or not whole held by :data:`UNHELD` instead; every case of :data:`UNREADABLE`, by a
    projection and by the ``Data`` cell that checks the table, so that a compiled ``Data``
    cell refuses each value its modelx cell refuses; each ``Data`` tolerance written as the
    int 0 under a sum off 1 (:data:`TOLERANCES_AT_0`), by point 1's report and the ``Data``
    cell that checks the sum; every case of :data:`NOT_ISSUED`, by
    ``result_cf`` and ``proj_len``, each bound written as a float or an int among them;
    every value of :data:`DOMAINS` that is refused, by the frame on every point that reads
    it; a point past its cover; an attained age below the mortality table, by a report and
    by the reader, ``mort_rate``, which would otherwise read the array held from the table's
    first age at a negative index; an attained age below the utilisation table's first
    band, by ``util_band``, a frequency and a report, which would otherwise read the
    arrays at a negative band; a label the vectors cannot hold, by ``Data.point_id``
    (:data:`NOT_HELD`), whose codes no cell takes lie past the caches, and are held below;
    the bands of :data:`CODES_IN_CACHE`, inside the caches, which
    ``band_relativity`` refuses by its own formula; each power of :data:`OVERFLOWS` past the
    largest float: compiled, each cell calls Python's own power where C's gives an
    infinity, so that it raises the platform's ``OverflowError`` as modelx does, where it
    would carry an infinity on; and ``Data``'s ``future_horizon_mth`` below the future
    points, at 0 and below 0 (:data:`HORIZONS`), by a projection and by the ``Data`` cell
    that reads it, a ``Data`` Reference set as a ``Projection`` one is.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): each
    cache passed at either end, ``t``, a policy year, a timing, a kind, a band and a
    stream, and the roll-forward's residual in the ``t`` cache's last month, which reads
    the month after, past it, each raising ``IndexError`` compiled, beside what modelx
    does.  And ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past
    the last row raises ``IndexError`` in both engines, compared by its type, the words
    being each engine's own, and ``-1`` is the last row in both, its every outcome the last
    row's and modelx's, which a build without bounds checks, or without Python's negative
    indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the seven files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`).  modelx reads the files of each case once for every case
    that differs from another in its References alone, which it sets before each case
    asks anything and sets back after (:func:`_outcomes_in_modelx`).
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract = _extract()
    assert len(extract) == 30
    cases.append(("compiled only", extract, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [None] * len(cases), [None] * len(cases)
    for g, (table, edits, members) in enumerate(_grouped(cases)):
        folder = _sec_inputs(root / f"case{g:03d}", table, edits)
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        model = mx.read_model(folder, name=_name("refused"))
        try:
            for i, (_, _, _, refs, calls, data) in members:
                wants[i] = _outcomes_in_modelx(model, refs, calls, data)
                jobs[i] = (files, refs, calls, data)
        finally:
            _release_all(model)
            model.close()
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
                if idx == 30:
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
        if idx == -1 and outcomes != edges[29, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[29, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    unheld = {(ref, repr(value))
              for refs in (*({ref: value} for _, ref, value, _ in NONFINITE_DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *({ref: value} for _, ref, value, *_ in DOMAINS),
                           *({"Data.future_horizon_mth": horizon}
                             for horizon, kind, _ in HORIZONS if kind is not None))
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
# others bracket what the calls need, and the test reports the smallest that ran.  The
# deepest, the maturity, ran with gcc on 212 KiB and not on 208 once the count's chain ran
# through pols_if (the review of M10, finding 1), so 208 and 224 bracket it there, and 288
# and 320 a compiler whose frames are larger; each a multiple of 16 KiB, a page anywhere.
STACK_KIB = (64, 96, 128, 160, 192, 208, 224, 256, 288, 320, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300


def _every_head_rows():
    """The contract's longest cover, every module on, issued now and 120 months on
    (:func:`_longest_rows`), each copied once for each of :data:`CHAIN_HEADS` under a label
    of its own, so that each head runs cold on an ItemSpace of its own: the count's chain,
    the two base premiums', and ``net_cf`` and the maturity over them.  Returns ``(rows, heads)``, each head
    ``(label, cell, timing, months, entry)``: the row's label, the head's cell, its timing,
    ``"year"`` for a cell of the policy year or None, and the row's ``proj_len()`` and
    ``t_entry()``."""
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry in frames:
        for cell, timing in CHAIN_HEADS:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, months, entry))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_head_rows`: the contract's longest cover, issued at 0 and
    covered to 100 under 20 re-entry cycles, 1,200 months, every module on, issued now and
    120 months on.  Each chain head of :data:`CHAIN_HEADS`, cold in the last month or the
    last policy year, on a row of its own, runs its chain one cell a month, or a year,
    from the end of the frame back to its base, 1,200 months on the point issued now, as
    many cells deep and at most :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): the count's,
    through ``pols_if`` (:func:`test_the_count_s_chain_runs_through_pols_if`), ``net_cf``'s
    and the maturity's over it, and the two base premiums', a year at a time.  Compiled
    each runs on the C stack, which the interpreter's recursion limit does not count.  1 MiB is the
    stack MSVC gives an executable's main thread unless the executable asks for more: a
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
    rows, heads = _every_head_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows)
    refs = {"reentry_cycles": LONGEST_CYCLES}
    model = mx.read_model(folder, name=_name("longest"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        calls, want = {}, {}
        for label, cell, timing, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = _chain_args(proj, cell, timing)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, _ in CHAIN_HEADS}
    job = {"refs": refs, "calls": calls}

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
    record = (f"the compiled cold chains at the longest cover ran on a thread of "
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
# expenses(12), before expense_maint_rate is set to 0 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[10]
values = [p.expenses(12), early.expenses(12)]
p.expense_maint_rate = 0.0
values += [p.expenses(12), early.expenses(12), p[14].expenses(12)]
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
    imported.  This holds the compiled model to what they say, on ``expense_maint_rate``,
    which moves ``expenses(12)`` on every point on the books then: the base
    ``Projection``, the anchor's twin at ``idx`` 0, the anchor restated in force 6 months,
    at ``idx`` 10, made before, and the anchor restated in force 47 months, at ``idx`` 14,
    made after, so that a modelx-cython that began to clear caches would be seen here, and
    the advice changed with it.  A compiled value meets modelx's as C4 holds it
    (:func:`_as_modelx`), and one the compiled model kept, its own value of before,
    identically.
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
        before = (p.expenses(12), projection(model, 10).expenses(12))
        p.expense_maint_rate = 0.0
        fresh = (p.expenses(12), projection(model, 10).expenses(12),
                 projection(model, 14).expenses(12))
    finally:
        _release_all(model)
        model.close()
    assert _as_modelx(base, before[0]) and _as_modelx(early, before[1]), (base, early,
                                                                          before)
    assert fresh[0] != base and fresh[1] != early
    assert (base_after, early_after) == (base, early), "the compiled model cleared a cache"
    assert _as_modelx(late, fresh[2]), (late, fresh[2])


@pytest.mark.cython
def test_run_sec_prints_the_compiled_model_as_it_prints_modelx(sec_build, tmp_path):
    """``run_sec.py --cython`` prints, for a point and for the block, what modelx prints.

    Each run in an interpreter of its own, as a user runs it.  With ``--build`` it runs the
    session's build, so nothing is built in the tree, and it checks for itself that the
    package it imported is compiled.  Line for line, the compiled model's output is
    modelx's: point 17's description, the anchor in force 65 months with its office premium
    carried, its first twelve rows, counts and renewal ledger; point 10's, the cell outside
    국민건강보험; and the block's lines for each point, its first twelve rows and its
    first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("17",), ("10",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "17", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
