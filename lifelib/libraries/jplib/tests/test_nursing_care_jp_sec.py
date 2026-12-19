"""In-force tests for LTC_JP_SEC: the splice, future business, counts, regeneration.

``LTC_JP_SEC`` is ``LTC_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M13, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1), and represented so that it compiles under modelx-cython (milestone M14, the C step,
after their Phase 2).  It runs on two clocks: ``t`` counts months from the valuation date,
the same month for every model point, and ``duration_mth(t)`` counts the months the policy
has been in force, ``duration_mth_init() + t``.  A model point may be a policy already in
force at the valuation date, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  A policy in force opens with seven columns of state beside
its count, each a scalar measured at the valuation instant: the active and the waived
shares of its count, the shares already paid the lump sum and in the annuity ledger, the
share already paid the 認知症一時金特約's benefit, and the issued cohort's lapsed share and
its active share in force; and with a companion, ``ann_cohorts_sec.csv``, the annuity
cohorts in payment by the months since their 介護年金支払基準日.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``LTC_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's eight new-business points (T1), so every
golden of ``test_nursing_care_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (JPLIB-SEC-PLAN.md §6.8): the
  first month, the rider's 認知症診断責任開始期, the anniversary, the 不担保期間's end and
  the month-0 cohort's second instalment, the lapse ratio crossing ``sel_lapse_ref``, age
  65 and the lapse years, the first termination and the window full, the care-state
  mortality's cap first binding and the month before it, and the last months.  Recovery
  under the state test, the selective-lapse loading and the rider, each a column that
  ships off on most points, are switched on on every point but the seventh variant, and
  seven variants of S's points, in a copy of S's table, add ten instalments to the F40
  point, two to the anchor cell, the rider inside the 不担保期間, the female point without
  the company-basis limb, a 要支援 threshold, the rider's point on a heavy lapse table,
  where its ``min`` binds, and the rider's point at a selective-lapse loading of 5, every
  other input shipped, where a column binds it.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the longest cover; and no cell a chain recurses through formats a
  refusal.
* T4, the count algebra: the count rolls forward through new business and decrements,
  ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` by 2.5 with every module that ships off switched on multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value, the shares, the
  ledgers and the cohorts among them, and the checks whose tolerances scale with the count
  close on ten million policies.
* T5, validation: each malformed row of the table or of its companion is refused as it is
  read, naming its point or its line; each assumption table, malformed or holding a value
  that is not a number in its range, is refused before a value of it is read, naming its
  lines, and a read below the mortality table is refused naming the point; each table
  reads the same with its keys written as floats, or its rows in any order; the future
  horizon is a Reference that bounds future business; a point past its cover, one the
  contract does not issue, a companion that does not hold the point's cohorts, an opening
  ledger past the one it nests in by more than half what its check allows and a Reference
  outside its domain are refused by the frame, each value one float past a bound, the
  bounds' References refused when not whole; the edges of the interface, of each range
  ``Data`` holds and of each bound are accepted; and so is every state ``LTC_JP_S``
  reaches, on each set of inputs on which those states differ and on four that take its
  first defect past its cohorts and below 0, but the three that defect leaves no policy in
  force, which are refused by name.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and
  ``ann_cohorts_sec.csv`` are what the generator makes of ``LTC_JP_S`` and its table as
  they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; each opening column read rather than recomputed, read from S
  under References of its own, projected at the shipped ones and asserted by value, and
  worked by hand where it departs from what the References give (UKLIB-SEC-PLAN.md K14):
  the active and waived shares, the lump sum paid, the annuity ledger and each cohort,
  terminating in the month its last instalment falls, the rider's ledger, and the lapse
  ratio and the cohort's share; and the cohorts' loops at their edges; expense inflation
  on the valuation clock; acquisition and the initial commission on new business, renewal
  commission and the waits on the policy clock; the claims' total and the care-state
  survival in S's order, to the last bit; the mortality caps, the entry rate's cap, a NaN
  that reaches a bound, and each check failing a residual that is NaN; the values outside
  cover; the block; an in-force extract; the runner; the docstrings; the shared input
  tables; the names the product has no use for; and what the default grid reaches.
* C4's also: the spec's ``c4_also``, which C4 passes, asks the count at every timing and
  the claims at every kind and their total in every month, which the full sweep leaves
  partly unasked (UKLIB-SEC-PLAN.md, M15); a test of the splice's class, which needs no
  compiler, holds it to the codes each cell takes in modelx, row by row, and runs it on one
  committed row of each kind, and on every committed row with ``JPLIB_SEC_FULL=1``.
* The C step's representation, in modelx: the claims' total, a code of its own, is S's
  explicit ``+`` of its three limbs in S's order, to the last bit, where one limb alone
  pays and where all three do; each decode is S's reading of its text, on every value a
  column can hold; each padded array holds NaN where no file holds a key, and its readers
  read inside what the file holds; the prevalence is S's logistic at every age, past the
  frame and past the shipped settings too; each ``Data`` vector is the int64 or float64
  its docstring states, and the docstring's tables give each vector's shape and source
  and each code; each parameterless cell returns a Python number; the spec's sizes and
  the sample's recursion limit are what their comments derive; the runner rebuilds
  exactly when a source is newer; and what the vectors cannot hold, or a cell cannot
  take, is refused.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen below its test, in a commit of its own, before its C step changed
  anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, the
  rider's ``min`` bit for bit on the two variants where it binds, at the contract's
  extremes, where each bound binds, at the edges of the References' domains, on
  histories of their own, on keys written as floats, on assumption tables past the
  contract and where the cohorts' loops and the readers show their edges, each with the
  model's ``also``; each two-dimensional cache through a pickle; the refusals, message for
  message; every state S reaches, read or refused as modelx reads or refuses it; every
  check failing a residual that is not a number, and a NaN sent to a bound; the deepest
  cold call of each chain, and the cohorts' readers, on a 1 MiB stack and on the main
  thread; a Reference set late; and the runner.  ``test_compiled_conventions_jp.py`` holds
  C3, C4 on the committed points, with the same ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, run by default on a core, chosen so that between them they reach every
branch, every opening-state column, every kind of valuation month and both sides of every
``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  So do the tests that project committed rows one at a
time beyond a core of them (:data:`GRIDS`), and the Reference edges beyond each refused
edge, NaN among them, and one accepted edge compared on a twin (:func:`_domain_params`),
each core a case of every kind, so that the default run holds every kind of case in as
little time as it can.  It stands past J6's five minutes all the same, as
JPLIB-SEC-PLAN.md §4 (*Decided at the review of M11*) has a run stand that five minutes
would cut by a kind of case; and, since the C step, it holds three more of a time of their
own, each on every row its kind needs: the codes the also asks, on each row the default
run compares, the care-state survival against S's at every key on every twin, and the
claims' total against S's in every month of every committed point.  The other cases are
never dropped: one leg of the CI matrix sets it, and ``JPLIB_SEC_FULL=1 python -m pytest
-m sec_full lifelib/libraries/jplib/tests/test_nursing_care_jp_sec.py`` runs them alone.

**What the module holds** (JPLIB-SEC-PLAN.md J6).  The splice's models are read for the
class of tests that read them (``TestTheSplice``), first, and closed as it ends, before the
committed model is swept; the cold chains' calls (``TestTheColdChains``), the malformed
tables' model (``TestMalformed``) and the extract's folder (``TestOnTheExtract``) are each
made for the class that reads them and dropped as it ends.  The committed model, swept
once, serves every test before the last two classes, and none of those releases a point
of it, which would make a later test recompute it.  S as shipped, swept once, is read for
each class that reads it (``s_model``): the splice's every-state test, and
``TestAgainstS``, which holds every other test that reads S and runs after every other
test but ``TestHistory``.  ``TestAgainstS`` releases the committed model's points as it
opens and after each of its tests, so that S's sweep never stands beside the committed
sweep, and its tests and ``TestHistory``'s, last, recompute only the committed points
they read.
Each splice row is released once it has been read (``_release``), as ``run_sec.py
--block`` releases its points.  The splice's S points are swept as the cases first need
them (``_swept``), so the default run sweeps only the core's.  Each swept model is frozen
out of the collector (``_freeze``), so that the collections after it do not scan it, and a
class's fixture releases its models' points as it closes them (``_release_all``), so that
their memory serves the tests after it.  So the default run peaks at about 4.1 GiB, inside
the 7 GB of the smallest runner the CI matrix runs it on.  The compiled tests, marked
``cython``, which ``-m "not cython"`` leaves out, read neither the committed sweep nor
``s_model``: each reads a build (``sec_build``, ``nan_build``) and models of its own,
closed as it ends, and compares :data:`C4_CHUNK` rows at a time
(:func:`_chunked_mismatches`); and they run after the fingerprint and before
``TestAgainstS`` and ``TestHistory``, so that in a run of the whole module no build stands
beside the committed sweep and S's at once.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.nursing_care`` reads S under its default name, and reading a model under a name
in use renames the open one.  No test writes inside the library tree: every changed input
goes through ``jp_sec_support.temp_inputs`` into a temporary directory, because a CSV
added beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``jp_registry.point_keys`` and the ItemSpaces from
``jp_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it does, and the string at stage ``"E"``; every comparison with S passes
``jp_sec_support.codes`` and the splice's argument map, the spec's ``twin_arg_map``
within it, which turns S's ``claims(t, None)``, its total, into ``claims(t, ALL)``, and
S's ``care_surv(s, t)``, from a cohort's entry month, into ``care_surv(t, t - s)``, keyed
by the month and the months survived (:func:`_arg_map`).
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
import unicodedata
import warnings

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from jp_registry import meta, model_path, point_keys, projection
from jp_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    compiled_case, compiled_mismatches, exact_here, fingerprint_mismatches,
    frame_mismatches, full_sweep, generated_columns, reporting_cells, require_cython,
    run_compiled, spec_c4_also, sweep, temp_inputs, twin_mismatches)
from jp_sec_support import (
    _C_FORMULA, _LTC_CODED, _ltc_c4_also, _default_reads, _float_texts)

SEC, TWIN = "LTC_JP_SEC", "LTC_JP_S"
TABLE, COHORTS = "model_point_table_sec.csv", "ann_cohorts_sec.csv"
MORT, LAPSE = "mort_table.csv", "lapse_table.csv"
PREV, GRADES = "prevalence_table.csv", "grade_share_table.csv"
SPEC = SEC_SPECS[SEC]

# S's eight new-business points, each whole of life, monthly premium, the waiver at 要介護1,
# the lump sum at 要介護2 and the annuity at 要介護3 but where said: the anchor cell, M60,
# ten survival-tested instalments (1); F55 (2); M70 with a ¥2,000,000 lump sum (3); M45
# without the company-basis limb, a ¥400,000 annuity (4); F65 state-tested with recovery at
# 5% a year (5); M60 with the 認知症一時金特約 (6); F40, five instalments and the 1-year
# 不担保期間 of the simplified-underwriting design (7); and M79, the oldest, the lump sum
# at 要介護1 with the waiver and the annuity at 要介護2, under the selective-lapse loading
# of 0.3 (8).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8)

# T2's months (JPLIB-SEC-PLAN.md §6.8): 1, a cohort in payment, its second instalment at
# t = 11; 5 to 7, the rider's 認知症診断責任開始期 at policy month 6, where its ledger opens;
# 11 to 13, age, the lapse year, renewal commission, point 7's 不担保期間 and the month-0
# cohort's second instalment; 35 to 37, where the lapse ratio crosses sel_lapse_ref, 0.2,
# under the splice's loading on every point but the oldest, which crosses at 43; 42 to 44,
# that point's crossing, as shipped; 59 to 61, 119 to 121, 239 to 241 and 299 to 301, age 65
# on points 1 and 6, then 2, 4 and 7, lapse years 6 and 21, and point 7's first termination
# at 60, five instalments after its 不担保期間; and 107 to 109, the first termination at ten
# instalments, the window full.  Then each point's own: its last month, cover's end less 1,
# which holds no life; and :data:`POINT_MTHS`.  Not the month after the care-state
# mortality first reaches 1, where S's ledgers are each -pols_term and Data refuses the state
# (S's first defect; the every-state test).  A month at or past a point's cover is left out.
# T3's: issued one month on, which puts the policy anniversaries a month off the valuation
# years, and twelve, which puts them back on; and later, more than a year after the
# valuation date (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 5, 6, 7, 11, 12, 13, 35, 36, 37, 42, 43, 44, 59, 60, 61, 107, 108, 109,
               119, 120, 121, 239, 240, 241, 299, 300, 301)
END_MTHS = (1,)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((7, 13), (6, 25))

# Each point's own months: the care-state mortality's cap first binding, at male age 105
# and female 111, and the month before it; and the first month of the terminal age, 116
# male and 118 female, where the healthy mortality's cap binds and every policy dies, and
# the month before it, 12 (omega - x) - 1 and 12 (omega - x).
POINT_MTHS = {1: (539, 540, 671, 672),
              2: (671, 672, 755, 756),
              3: (419, 420, 551, 552),
              4: (719, 720, 851, 852),
              5: (551, 552, 635, 636),
              6: (539, 540, 671, 672),
              7: (851, 852, 935, 936),
              8: (311, 312, 443, 444)}

# Five more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (JPLIB-SEC-PLAN.md §6.8, *Splice months*):
#
# 9, S point 7 at ten instalments: the F40 simplified-underwriting point with every module
#   on, its window full and its first termination at 120;
# 10, S point 1 at two instalments: twelve cohorts at most, the first termination at 12;
# 11, S point 6 under the 1-year 不担保期間: the rider's wait runs out at policy month 6,
#   inside the 不担保期間, which holds every entry rate, the rider's among them, at 0 to 12;
# 12, S point 2 without the company-basis limb: the state test, which the splice switches
#   on everywhere, without the limb on S point 4 already, and here on the female table, its
#   gate at 0.05 until 65;
# 13, S point 2 with a 要支援 threshold: the waiver at 要支援1, the lump sum at 要支援2 and
#   the annuity at 要介護1.
#
# And a sixth, in a second pair of models of its own, since a lapse table is every point's:
# 14, S point 6 on a lapse table at 0.5 in every year, where the rider's ledger passes the
#   count in force from month 481 to 540 and its min binds (the spec's comment).
#
# And a seventh, in the first pair of models but never switched on (SWITCHED_ON), since its
# own column is what it changes:
# 15, S point 6 at its own sel_lapse_lambda of 5, every other column, Reference and table
#   shipped, where the rider's min binds from month 450 to 508, before the care-state
#   mortality's cap at 540: the binding path through a column (M13's review, finding 2),
#   which C4 is to hold at the C step bit for bit, as C2 holds the committed rows.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    9: (7, {"policy_id": "LTC-009009", "annuity_max": 10}),
    10: (1, {"policy_id": "LTC-009010", "annuity_max": 2}),
    11: (6, {"policy_id": "LTC-009011", "waiting_1y": True}),
    12: (2, {"policy_id": "LTC-009012", "company_limb": False}),
    13: (2, {"policy_id": "LTC-009013", "grade_waiver": "support1",
             "grade_lump": "support2", "grade_annuity": "care1"}),
}
HEAVY = {14: (6, {"policy_id": "LTC-009014"})}
HEAVY_LAPSE = 0.5
BOUND = {15: (6, {"policy_id": "LTC-009015", "sel_lapse_lambda": 5.0})}
VARIANT_MTHS = {9: (12, 13, 119, 120, 121, 852, 936),
                10: (11, 12, 13, 24, 539, 540),
                11: (5, 6, 7, 11, 12, 13),
                12: (59, 60, 61, 119, 120, 121),
                13: (1, 12, 108, 120, 672),
                14: (1, 4, 480, 481, 482, 510, 539, 540),
                15: (444, 450, 480, 508)}

# What the splice switches on in every row of its copy of S's table, the variants' among
# them but the seventh's, in both models alike: the state test with recovery at 5% a year,
# the selective-lapse loading at 0.3 and the rider, each a column that ships off on all
# points but one, each of which hides some of the state from any comparison: recovery the
# annuity ledger's own decrement, the loading the lapse ratio and the cohort's share, and
# the rider its ledger (JPLIB-SEC-PLAN.md §6.8, "T2 switches recovery, the loading and the
# rider on everywhere").  Each differs from the value it ships at on most points
# (UKLIB-SEC-PLAN.md §6.2, *Record — M3*).  The identity does not depend on the values,
# only on both models having the same ones.  The seventh variant is left as it is, since
# its own loading binds its path, and the rider ships on at its S point.
SWITCHED_ON = {"annuity_test": "state", "rec_rate": 0.05, "sel_lapse_lambda": 0.3,
               "dementia_rider": True}


def _s_table():
    """S's committed table, indexed by point_id."""
    return pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                       index_col="point_id")


def _with(table, variants):
    """``table`` with ``variants`` appended, each under its own point_id."""
    rows = []
    for point_id, (base, changes) in variants.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    return pd.concat([table, *rows])


def _switched_on(table):
    """``table`` with :data:`SWITCHED_ON` written into every row."""
    return table.assign(**SWITCHED_ON)


def _s_table_with_variants():
    """S's committed table with the :data:`VARIANTS` appended, under their own point_ids,
    every module switched on, and :data:`BOUND` after them, as it is: the splice's S
    table."""
    return pd.concat([_switched_on(_with(_s_table(), VARIANTS)),
                      _with(_s_table(), BOUND).loc[list(BOUND)]])


def _s_heavy_table():
    """The heavy variant's S table: :data:`HEAVY` alone, every module switched on."""
    return _switched_on(_with(_s_table(), HEAVY).loc[list(HEAVY)])


def _heavy_lapse():
    """The heavy variant's lapse table: S's, at :data:`HEAVY_LAPSE` in every year."""
    table = pd.read_csv(model_path(TWIN).parent / LAPSE)
    return table.assign(lapse_rate=HEAVY_LAPSE)


def _cover(row):
    """The months of cover from issue of an S row: LTC_JP_S's proj_len(), on its columns,
    the terminal ages of its shipped table, 116 male and 118 female."""
    return 12 * ((116 if row["sex"] == "M" else 118) - int(row["issue_age"]) + 1)


COVER = {p: _cover(row) for p, row in pd.concat(
    [_s_table_with_variants(), _s_heavy_table()]).iterrows()}

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last one, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *POINT_MTHS.get(p, ()),
                                  *(COVER[p] - e for e in END_MTHS)})
                 if 0 < d < COVER[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in (*VARIANTS, *HEAVY, *BOUND)) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the first month: one cohort in payment, its second instalment at 11",
    ("derived", 1, 12): "the first anniversary: twelve cohorts, renewal commission",
    ("derived", 1, 108): "the window full: the oldest cohort's last instalment at t = 0",
    ("derived", 1, 540): "the care-state mortality reaching 1 at t = 0",
    ("derived", 1, 672): "the terminal age's first month: every policy dies in month 0",
    ("derived", 2, 36): "female, the lapse ratio crossing sel_lapse_ref",
    ("derived", 4, 240): "no company-basis limb at 65: its gate lifting at t = 0",
    ("derived", 6, 5): "inside the rider's wait: its diagnoses covered from t = 1",
    ("derived", 7, 11): "inside the 不担保期間: cover attaching at t = 1",
    ("derived", 7, 60): "five instalments: the first termination at t = 0",
    ("derived", 8, 120): "the oldest point, its waiver and lump sum at one grade",
    ("derived", 8, 455): "the last covered month, which holds no life",
    ("derived", 9, 120): "F40 at ten instalments: its first termination at t = 0",
    ("derived", 10, 12): "two instalments: the first termination at t = 0",
    ("derived", 11, 7): "the rider's wait run out inside the 不担保期間",
    ("derived", 12, 60): "no company-basis limb on the female table",
    ("derived", 13, 12): "a 要支援 threshold",
    ("derived", 14, 481): "the rider's min binding on a heavy lapse table",
    ("derived", 15, 480): "the rider's min binding at t = 0 through a column",
}
CORE_FUTURES = {
    (1, 12): "the anchor cell issued a year on, on the valuation anniversaries",
    (7, 13): "the 不担保期間 on the female table, more than a year on, off the anniversaries",
    (10, 1): "two instalments, issued a month on",
}

# The splice's future row whose outside-cover values the default run scans, the
# simplified-underwriting point issued 13 months on, the longest wait before issue of the
# core's, every module switched on; the full grid scans every other (J6).
GUARD_FUTURES_CORE = frozenset({(7, 13)})

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)
assert GUARD_FUTURES_CORE <= set(CORE_FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input LTC reads on the valuation clock (D7): S inflates from
# issue and SEC from the valuation date, so at the shipped 1% the expenses of a point opened
# at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.  The clock itself
# is then asserted on its own, at the shipped rate.  There is no scenario table and no
# mortality improvement, so no input table moves with d.  The modules that ship off are
# columns, not References, and the splice switches them on in its tables
# (:data:`SWITCHED_ON`).
SPLICED_REFS = {"inflation_rate": 0.0}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
FUTURE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).  check_nesting_resid is the smallest slack of the
# ledgers' order, rounding about 0 where two ledgers coincide, as the waiver's and the lump
# sum's do on point 8, whose two thresholds are one grade.
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_nesting_resid",
                       "check_ann_ledger_resid", "check_net_cf_resid"})

# The rider's ledger at its bound at the valuation date, as on the heavy variant from S
# month 481 to 540 and on the seventh variant from 450 to 508: S's room, pols_if - care_dem,
# is then exactly 0, so that its first diagnoses of the month are 0, where this model's
# room in month 0 is the opening shares' sum, pols_act_init + care_w_init, less
# care_dem_init, 1, the ulp or two by which the two shares, each read back from the CSV,
# round about 1, either side of it: its first diagnoses of month 0 are that many ulps of
# the count, of either sign, -1.3e-27 on the heavy variant at 481.  From month 1 its min
# binds as S's does, and the room is 0 in both.  So a comparison holds the rider's first
# diagnoses at four ulps of the count in force at the valuation date, and the claims, the
# report and the rider's claim column they reach at four ulps of that count's claims,
# there (_floored).
AT_THE_BOUND = frozenset({"pols_entry_dem", "claims", "result_cf"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "mort_rate_care",
                   "mort_rate_care_mth", "lapse_rate", "lapse_rate_mth", "prev_rate",
                   "prev_slope", "f_age", "inc_rate_w", "inc_rate_l", "inc_rate_n",
                   "inc_rate_w_mth", "inc_rate_l_mth", "inc_rate_n_mth", "dem_inc_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz", "pols_act",
    "care_w", "care_l", "care_n", "care_dem", "pols_entry_w", "pols_entry_l",
    "pols_entry_n", "pols_entry_dem", "pols_death", "pols_lapse", "pols_term", "ann_count",
    "premiums", "claims", "claim_expenses", "expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_nesting_resid", "check_ann_ledger_resid",
    "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the active
# lives, the month's deaths, lapses and terminations, the entrants at each threshold and
# the instalments falling due, then S's three published rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_act", "pols_death", "pols_lapse",
               "pols_term", "pols_entry_w", "pols_entry_l", "pols_entry_n", "ann_count",
               "mort_rate", "lapse_rate", "inc_rate_l"]
OUTFLOWS = ("pols_death", "pols_lapse", "pols_term")
PER_POLICY = {"result_cf": (), "result_pols": tuple(RESULT_POLS[10:])}

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in
# result_cf's order.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("LUMP", "ANNUITY", "DEMENTIA", "LAPSE")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age or a policy year the policy does not
# have.  The type is part of the value.  A count is a float in every branch and a flag a
# bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md F3).
# The guard test also calls pols_if_at at each timing and claims at each kind and at None,
# all 0.0 but BEF_NB and BEF_DECR, which carry the count; the count, BEF_NB and BEF_DECR,
# the states and the cohort's share are 0 before issue, and at t = proj_len(), where every
# life has died by then, as at the shipped rates, S's pols_if(proj_len()) being 0 there;
# and every ledger is 0 before issue.
OUTSIDE_COVER = {
    "is_active": False, "mort_rate_base": 0.0, "mort_rate": 0.0, "mort_rate_care": 0.0,
    "lapse_rate": 0.0, "inc_rate_w": 0.0, "inc_rate_l": 0.0, "inc_rate_n": 0.0,
    "inc_rate_w_mth": 0.0, "inc_rate_l_mth": 0.0, "inc_rate_n_mth": 0.0,
    "dem_inc_rate_mth": 0.0, "pols_entry_w_frac": 0.0, "pols_entry_l_frac": 0.0,
    "pols_entry_n_frac": 0.0, "pols_entry_dem_frac": 0.0, "pols_term_frac": 0.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "ann_count": 0.0, "premiums": 0.0,
    "claim_expenses": 0.0, "expenses": 0.0, "commissions": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have there.  The reads that guard themselves are held by their values in
# OUTSIDE_COVER instead.
IN_COVER_ONLY = ("age", "policy_year", "mort_rate_mth", "mort_rate_care_mth",
                 "lapse_rate_mth", "sel_lapse_factor", "prev_rate", "prev_slope", "f_age")

# The opening state, in the table's order, and the cells running in force and compiling
# add to LTC_JP_S's, each of which the symbol map must name: from stage EC the label and
# the decodes, the sex's row, the annuity test's flag and the three grades' shares.
STATE = ("pols_act_init", "care_w_init", "care_l_init", "care_n_init", "care_dem_init",
         "lapse_cum_init", "cohort_frac_init")
NEW_CELLS = (*STATE[:5], "ann_coh_init", *STATE[5:], "policy_count", "duration_mth_init",
             "duration_mth", "t_entry", "is_active", "end_mth", "cohort_frac",
             "pols_new_biz", "pols_act_frac", "care_w_frac", "care_l_frac", "care_n_frac",
             "pols_if_frac", "pols_entry_w_frac", "pols_entry_l_frac", "pols_entry_n_frac",
             "pols_term_frac", "care_dem_frac", "pols_entry_dem_frac", "point_id",
             "sex_code", "is_state_test", "grade_share_w", "grade_share_l", "grade_share_n")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached; but care_surv(t, k), the
# care-state survival over the k months to month t, is keyed by k too, and the termination
# reads it at k = 12 (n_A - 1) each month, a key no month before asked, so that a cold read
# opens a chain from (t, k) back to (t - k, 0), 12 (n_A - 1) cells, 108 at the product's
# cap of ten, whatever the frame: by design, as LTC_JP_S's care_surv(s, t) runs from t back
# to s.  The committed points' sweep needs a limit of 116 for care_surv's chain and the
# cells above it, passing under 116 and failing under 115, measured at M14, where M13's E
# step passed under 115.  A backward recursion over the frame, through t + 1, opens a chain
# as long as the frame, which fails under this limit on the 22 committed frames longer
# than 140 months, the shortest 144.
CALL_DEPTH = 140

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
    """The registry's key for the row labelled ``point_id`` (``jp_registry.point_keys``)."""
    return dict(zip(model.Data.model_point_table().index, point_keys(model)))[point_id]


def _point(model, point_id):
    """The ItemSpace of the row labelled ``point_id``, through the registry's keys."""
    return projection(model, _key(model, point_id))


def _label(table, kind, s_point, month):
    """The ``point_id`` of the one ``kind`` row generated from S point ``s_point``.

    ``month`` is the row's ``source_mth``: 0 for a new-business twin, ``d`` for a derived
    row, ``-k`` for a future one.  The twins keep S's ``point_id`` and ``policy_id``, so
    the S policy is the twin's; a variant's S policy is its own, which the S table that
    holds it names (:data:`VARIANTS`, :data:`HEAVY`, :data:`BOUND`).
    """
    policy = _policy_of(s_point)
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _policy_of(s_point):
    """The S ``policy_id`` of S point ``s_point``, a variant's among them."""
    variants = {**VARIANTS, **HEAVY, **BOUND}
    if s_point in variants:
        return variants[s_point][1]["policy_id"]
    return _s_table().at[s_point, "policy_id"]


def _row_key(model, kind, s_point, month):
    """The registry's key for that row of ``model``'s table (:func:`_label`)."""
    return _key(model, _label(model.Data.model_point_table(), kind, s_point, month))


def _row(model, kind, s_point, month):
    """The ItemSpace of that row of ``model``'s table (:func:`_label`)."""
    return projection(model, _row_key(model, kind, s_point, month))


def _release(model, key, collect=False):
    """Drop the ItemSpace at ``key``, the registry's key, and every value it has cached.

    Each splice row is needed once, so each is released when read, as ``run_sec.py
    --block`` releases its points (USLIB-SEC-PLAN.md F5).  Asked for again, the ItemSpace
    is made afresh and recomputes.  With ``collect``, the collector runs at once, as it
    does for each splice row; the swept models the module holds are frozen out of it
    (:func:`_freeze`), so the collection scans only what the row made.
    """
    del model.Projection[key]
    if collect:
        gc.collect()


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`).

    A class's fixture does this as it closes its model, so that each point's caches are
    freed as the last reference to them goes, though they are frozen (:func:`_freeze`) and
    though pytest still holds the model while the fixture's teardown runs: closing alone
    leaves them for a collection that the freeze defers to the module's end.

    A test does the same as it closes a model it read, so that what the model's points hold
    is freed then, and not at the collector's next full pass, however many tests later that
    comes (JPLIB-SEC-PLAN.md §7, *Record — M19*, the Close's second part, the third finding
    of its review).  The keys are the ItemSpaces' own, not the table's, so that a model
    whose ``Data`` refused its table is released too.
    """
    for key in list(model.Projection.itemspaces):
        _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector.

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's S
    once more for each point it sweeps (:func:`_swept`), so that the collections after it,
    automatic or :func:`_release`'s, no longer scan the millions of objects a swept model
    holds, as uslib's SEC modules freeze theirs.  The collection first means no garbage is
    frozen with them.  :func:`_collector` undoes the freezes as the module ends; a class's
    fixture that closes its models before then releases their points first
    (:func:`_release_all`).
    """
    gc.collect()
    gc.freeze()


def _code(proj, label):
    """The argument that selects timing or kind ``label``: the model's int Reference of
    that name where it has one, as at stage ``"EC"``, else the string, as at ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


def _committed_cohorts():
    """The committed annuity cohorts as the file holds them, unvalidated, on a default
    index."""
    return pd.read_csv(model_path(SEC).parent / COHORTS)


def _sec_inputs(tmp_path, table, cohorts=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose annuity
    cohorts are ``cohorts``, or where ``None`` the committed cohorts of the points
    ``table`` labels, other inputs changed by ``edits``, as
    :func:`jp_sec_support.temp_inputs` takes them; its SEC folder.  ``table`` is indexed
    by ``point_id``, or holds it as a column on a default index, as the generator writes
    it."""
    edits = dict(edits or {})
    if cohorts is None:
        labels = table["point_id"] if "point_id" in table.columns else table.index
        cohorts = _committed_cohorts()
        cohorts = cohorts[cohorts["point_id"].isin(labels)].reset_index(drop=True)
    edits[COHORTS] = cohorts
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, cohorts_edit=None, edits=None):
    """LTC_JP_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
    annuity cohorts are ``cohorts_edit(_committed_cohorts())``."""
    cohorts = None if cohorts_edit is None else cohorts_edit(_committed_cohorts())
    folder = _sec_inputs(tmp_path, edit(_committed()), cohorts, edits)
    return mx.read_model(folder, name=_name("edited"))


# The labels an extract gives the committed rows, in their order: no row's position plus
# one, so that a refusal naming a point by ``idx + 1`` names another.
EXTRACT_LABELS = tuple(range(125, 102, -1))
assert len(EXTRACT_LABELS) == len(_committed())


def _extract_label(point):
    """The label committed point ``point`` takes in an extract labelled
    :data:`EXTRACT_LABELS`, otherwise than by position."""
    return dict(zip(_committed().index, EXTRACT_LABELS))[point]


def _relabel_cohorts(cohorts):
    """``cohorts`` with each committed label written as the extract's, a label the table
    does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    return cohorts.assign(point_id=[relabel.get(p, p) for p in cohorts["point_id"]])


def _read_extract(tmp_path, edit=None, cohorts_edit=None, edits=None):
    """LTC_JP_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
    annuity cohorts are ``cohorts_edit(_committed_cohorts())``, each edited by its own
    labels and then labelled :data:`EXTRACT_LABELS`, so that a refusal naming a point by
    its position, ``idx + 1``, names another (:func:`_on_extract`)."""
    table = edit(_committed()) if edit is not None else _committed()
    cohorts = (cohorts_edit(_committed_cohorts()) if cohorts_edit is not None
               else _committed_cohorts())
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    folder = _sec_inputs(tmp_path, table.rename(index=labels), _relabel_cohorts(cohorts),
                         edits)
    return mx.read_model(folder, name=_name("extract"))


def _on_extract(message, point):
    """``message``, a refusal naming committed point ``point``, as it names the point on
    the extract :func:`_read_extract` reads, by its label there."""
    prefix = f"point_id {point}: "
    assert message.startswith(prefix), (message, point)
    return f"point_id {_extract_label(point)}: " + message[len(prefix):]


def _relabelled(message):
    """``message`` with each committed label it names after ``point_id`` written as the
    extract's, :data:`EXTRACT_LABELS`, a label it does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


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
    """``call()`` raises ``ValueError`` with ``message``, whole, inside modelx's wrapper.

    modelx re-raises an error inside a formula as ``FormulaError``, with the original type
    and message on a line of its text (:func:`_raised`), so that line is asserted, whole,
    rather than a modelx class: a message that only begins with ``message``, a bound
    printed ``79.0`` where the compiled model will print ``79`` among them, fails
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).
    """
    with pytest.raises(Exception) as excinfo:
        call()
    assert _raised(excinfo.value) == f"ValueError: {message}", str(excinfo.value)


def _raised(err):
    """The line that names an error: modelx's ``FormulaError`` puts it second."""
    lines = [line for line in str(err).splitlines() if line.strip()]
    if type(err).__name__ == "FormulaError" and len(lines) > 1:
        return lines[1]
    return f"{type(err).__name__}: {lines[0] if lines else ''}"


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and six cells more.

    :func:`jp_sec_support.sweep` reaches ``LTC_JP_S``'s ``pols_if_at`` nowhere, since S's
    roll-forward reads ``pols_if(t + 1)``, and its annual entry rates into the waiver and
    the annuity grades, ``inc_rate_w`` and ``inc_rate_n``, nowhere, since the monthly
    rates read ``inc_rate`` by grade; nor, on this model, the rider's ledger as a count,
    ``care_dem``, since its chain runs on the share, ``care_dem_frac``, where S's reads
    the count; a cell a model never evaluates is compared nowhere.  Each is evaluated here
    over the frame, ``pols_if_at`` at S's three timings, so the splice, the future
    comparison and the scaling test see them too.  The timing is passed through
    :func:`_code`, so the same sweep serves both models.
    """
    sweep(proj)
    timings = [_code(proj, timing) for timing in ("BEF_DECR", "BEF_LAPSE", "AFT_DECR")]
    for t in range(proj.proj_len()):
        for timing in timings:
            proj.pols_if_at(t, timing)
        proj.inc_rate_w(t)
        proj.inc_rate_n(t)
        proj.care_dem(t)


def _arg_map(month):
    """The argument map of a comparison with S from S month ``month`` on.

    The spec's ``twin_arg_map``, ``jp_sec_support._ltc_twin_args``, maps S's keys to
    SEC's: S's total, ``claims(t, None)``, to the code ``ALL``, and S's ``care_surv(s,
    t)``, from a cohort's entry month ``s``, to SEC's ``care_surv(t, t - s)``, keyed by the
    month and the months survived; then only the parameter named ``t``, SEC's first,
    moves onto SEC's clock in :func:`jp_sec_support.twin_mismatches`, and the months
    survived do not move.  A cohort that entered before the valuation date, ``s <
    month``, is the companion's, which SEC carries on ``care_surv(t, t - t_entry())``,
    from the valuation date, and never from its entry: S's survival of it is not compared
    cell by cell, and every cell it reaches is, ``pols_term``, ``ann_count`` and the
    ledger's residual among them.
    """
    def arg_map(name, args):
        if name == "care_surv" and args[0] < month:
            return None
        return SPEC.twin_arg_map(name, args)
    return arg_map


def _surv(p, s, t):
    """``LTC_JP_S``'s ``care_surv(s, t)`` on SEC point ``p``, the care-state survival from
    month ``s`` to month ``t``: SEC's ``care_surv(t, t - s)``, keyed by the month and the
    months survived (``jp_sec_support._ltc_twin_args``)."""
    return p.care_surv(t, t - s)


def _mismatches(s_proj, sec_proj, month, **kwargs):
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row from S month
    ``month`` on, the one place this module calls it.

    It passes the SEC Space's :func:`jp_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    splice's argument map (:func:`_arg_map`), the spec's ``twin_arg_map`` within it.  Every
    comparison of a row with S goes through here, so each takes the C step's codes and map
    when they come (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_arg_map(month), t_offset=month, **kwargs)


REPORTS = ("result_cf", "result_pols")


def _floored(s_proj, month):
    """The cells, and ``result_cf``'s columns, a comparison with S point ``s_proj`` from S
    month ``month`` on holds at an absolute floor, each mapped to its floor.

    Where the rider's ledger is at its bound at the valuation date, S's ``care_dem(month)``
    its ``pols_if(month)`` and above 0 on a row in force, :data:`AT_THE_BOUND`: the
    rider's first diagnoses at four ulps of 1 times that count, and the claims, the report
    and the rider's claim column at the same times the rider's benefit per diagnosis, the
    most by which the opening shares' roundings part the two models' rooms in month 0.
    None elsewhere.  Returns ``(cells, columns)``.
    """
    cells, columns = {}, {}
    if month > 0 and s_proj.dementia_rider():
        count = s_proj.pols_if(month)
        if count > 0.0 and s_proj.care_dem(month) == count:
            room = 4 * 2.0 ** -52 * count
            paid = room * (1.0 + s_proj.mci_fraction()) * s_proj.dementia_amount()
            cells = {"pols_entry_dem": room, "claims": paid, "result_cf": paid}
            columns = {"claims_dementia": paid}
    return cells, columns


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the counts late in
    a long frame fall below 1e-8.  Then the cells of :data:`RESIDUALS` alone, at the floor
    of 1e-9: their exact value is 0, and the computed one moves by an ulp of what it closes
    when an opening state comes back from the CSV one ulp off; and the cells, and the claim
    column, :func:`_floored` names on a row whose rider's ledger is at its bound at the
    valuation date, each at its floor.  Returns the mismatch lines, empty when the row is
    S's.
    """
    floored, floored_columns = _floored(s_proj, month)
    found = []
    for report in REPORTS:
        keep = columns if report == "result_cf" else None
        if report == "result_cf" and floored_columns:
            keep = [c for c in (keep or s_proj.result_cf().columns)
                    if c not in floored_columns]
            for column, floor in floored_columns.items():
                found += [f"{report}: {line}" for line in frame_mismatches(
                    s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
                    columns=[column], atol=floor)]
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, month,
                         exempt=exempt | RESIDUALS | set(floored), atol=0.0)
    found += _mismatches(s_proj, sec_proj, month,
                         exempt=exempt | (set(s_proj.cells) - RESIDUALS))
    for cell, floor in sorted(floored.items()):
        found += _mismatches(s_proj, sec_proj, month,
                             exempt=exempt | (set(s_proj.cells) - {cell}), atol=floor)
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), at the assumptions both models are read
    under: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`.  The shipped 1% expense inflation runs from issue in S and from
    the valuation date here (D7), so :data:`INFLATED`'s two columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out; the inflation test holds
    them.  Every other column and cell must agree, to 1e-9 relative, with no absolute floor
    but on the residuals and on the rider's ledger at its bound (:func:`_floored`).
    """
    keep = [c for c in s_proj.result_cf().columns if c not in INFLATED]
    return _compare(s_proj, sec_proj, month, SPLICE_EXEMPT | INFLATION_CELLS, keep)


def _case_id(kind, s_point, month):
    """A case's id: ``point2-d12``, or ``point2-k3`` if issued later."""
    if kind == "future":
        return f"point{s_point}-k{-month}"
    return f"point{s_point}-" + (f"d{month}" if kind == "derived" else f"{kind}{month}")


def _case(case, core, case_id):
    """One parametrized case: run by default if it is in ``core``, else on the full grid."""
    return pytest.param(*case, id=case_id, marks=() if case in core else FULL_ONLY)


def _selected(cases, core):
    """The cases this run makes rows for: the core, or every one under JPLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# The two grids of a test that projects committed rows one at a time: the default run's
# core, and the rest, which run with JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6).
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]


def _rows_of(table, core, grid):
    """The labels of ``table`` a test of :data:`GRIDS` projects in ``grid``: on the core the
    rows ``core`` names, as (row_kind, S point, source_mth) (:func:`_label`), and on the
    full grid every other row, so that the two grids together project every row once."""
    rows = {_label(table, *row) for row in core}
    return [label for label in table.index if (label in rows) == (grid == "core")]


def _s_of(spliced, s_point):
    """The splice's S model that holds S point ``s_point``: the heavy variant's own, on its
    lapse table, or the one every other point is in."""
    return spliced[2] if s_point in HEAVY else spliced[0]


def _sec_of(spliced, s_point):
    """The splice's SEC model that reads S point ``s_point``'s rows, beside its S model
    (:func:`_s_of`)."""
    return spliced[3] if s_point in HEAVY else spliced[1]


# The committed rows C4's also itself is run on by default, one of each kind, as (row_kind,
# S point, source_mth): the rider's twin, which pays the rider's claim kind; the anchor cell
# at its terminal age, in force; and the point issued 13 months on, with months before
# issue; every committed row with JPLIB_SEC_FULL=1 (J6).  The stand-in, which records what
# the also asks, runs on every row of either run (TestTheSplice's codes test).
ALSO_CORE = (("twin", 6, 0), ("derived", 1, 672), ("future", 7, -13))

# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Fixtures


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
    """LTC_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    in table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept:
    the sweep is paid once, not once for each.  The swept model is then frozen out of the
    collector (:func:`_freeze`).  Returns ``(model, record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(500)": first.duration_mth(500),
              "keys": list(first.cells["duration_mth"].keys()), "deep": []}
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
    yield model, record
    _release_all(model)
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """LTC_JP_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """LTC_JP_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  The swept model is then frozen out of the collector (:func:`_freeze`).
    Scoped to a class, so that S's sweep and the committed model's never stand together:
    the every-state test of :class:`TestTheSplice` reads one, and :class:`TestAgainstS`,
    which holds every other test that reads S as shipped, another, each closed as its class
    ends, its points released first (:func:`_release_all`).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    for key in point_keys(model):
        _sweep_s(projection(model, key))
    _freeze()
    yield model
    _release_all(model)
    model.close()


def _splice_pair(root, tag, s_table, edits=None):
    """An S model on ``s_table`` and the assumption tables ``edits`` changes, and the SEC
    model of the splice's rows of its points, the core's or the full grid's: ``(s, sec)``.

    SEC runs on the same assumption tables, and on a model point table and annuity cohorts
    of its own, built by the generator from the registered spec with its rows replaced by
    the cases this run selects on the points ``s_table`` holds (:func:`_selected`), out of
    this S model, so each row opens with the state of the very run it is compared with, its
    cohorts in payment among it.  :data:`SPLICED_REFS` is set in both.
    """
    s_folder = temp_inputs(root / f"s_{tag}", model_path(TWIN), model_points=s_table,
                           edits=edits)
    s = mx.read_model(s_folder, name=_name(f"s_{tag}"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    points = set(s_table.index)
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES) if p in points]
    futures = [(p, k) for p, k in _selected(FUTURES, CORE_FUTURES) if p in points]
    spec = dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(futures),
                               derived_refs={})
    table, companions = build_sec_table(spec, s)
    assert set(companions) == {COHORTS}
    sec_folder = _sec_inputs(root / f"sec_{tag}", table, companions[COHORTS], edits)
    sec = mx.read_model(sec_folder, name=_name(f"sec_{tag}"))
    for ref, value in SPLICED_REFS.items():
        setattr(sec.Projection, ref, value)
    return s, sec


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in each: ``(s, sec,
    s_heavy, sec_heavy)``.

    S is read from a copy of the product directory whose table has the variants appended
    and every module switched on (:func:`_s_table_with_variants`); the heavy variant, whose
    lapse table is its own, from a second copy, beside its own SEC model
    (:func:`_s_heavy_table`, :func:`_heavy_lapse`).  Each SEC model reads the rows of its
    S model's points (:func:`_splice_pair`).  No input table moves with ``d``: LTC's one
    valuation-clock input is the ``inflation_rate`` Reference.  Each S point is swept by
    the first case that compares a row of it (:func:`_swept`), and stays swept, frozen out
    of the collector, so the default run sweeps only the points its core reads; each SEC
    row is projected by the case that compares it and released once compared, and
    collected (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its
    models are closed before the committed model is swept, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    models = []
    try:
        models += _splice_pair(root, "main", _s_table_with_variants())
        models += _splice_pair(root, "heavy", _s_heavy_table(), {LAPSE: _heavy_lapse()})
        _freeze()
        yield tuple(models)
    finally:
        for model in reversed(models):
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
    """The argument tuple of every key ``cells`` has cached (jp_sec_support._args)."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def _month(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole.

    The row's reports and checks are run (:func:`jp_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`jp_sec_support.full_sweep`): no report of a row need read every
    state, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...],
    "ahead": [...], "raised": [...]}``: every cached call with a negative argument, a
    cohort's ``z`` and entry month among them; every precedent keyed by a month before
    ``t_entry()`` of a call keyed by a month at or after it; every precedent keyed by a
    month beyond ``t + 1`` of a call keyed by ``t``, but :data:`LOOK_AHEAD`'s, which is
    empty; and every call the full sweep found raising.  A precedent is a call's as
    modelx's dependency graph records it.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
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


def _excess(x, t):
    """The selective-lapse loading's argument in month ``t``, ``w_cum - w_ref``."""
    return x.lapse_cum(t) - x.sel_lapse_ref


def _window(x):
    """The cohorts a row in force holds, ``min(12 (n_A - 1), d - W)``, 0 on any other."""
    d = x.duration_mth_init()
    return min(12 * (x.annuity_max() - 1), d - x.waiting_mths()) if d > 0 else 0


def _cohorts_at_entry(x):
    """The annuity cohorts a row opens with, summed in ``z``'s order."""
    return sum(x.ann_coh_init(z) for z in range(1, _window(x) + 1))


def _rider_carried(x, t):
    """The rider's ledger carried into month ``t``, before its ``min`` bounds it by the
    count in force: ``(care_dem + entrants) (1 - q_C)`` of month ``t - 1``."""
    return ((x.care_dem_frac(t - 1) + x.pols_entry_dem_frac(t - 1))
            * (1.0 - x.mort_rate_care_mth(t - 1)))


def _companion_paid(x, t):
    """Whether a cohort of the companion has an instalment in month ``t``: a ``z`` with
    ``t + z`` an anniversary of its entry inside its window and a share in force."""
    top = 12 * (x.annuity_max() - 1)
    return any((t + z) % 12 == 0 and t + z <= top and x.ann_coh_init(z) > 0.0
               for z in range(1, _window(x) + 1))


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use: a
# lapse ratio and a cohort's share, a share on waiver and paid the lump sum, the two at one
# share, an annuity ledger and its cohorts, the ledger below them, a window partly filled
# and one full, the rider's ledger, the loading's argument past 0, inside the 不担保期間 and
# inside the rider's wait, the oldest cohort's last instalment, each mortality cap and the
# gate lifting there.  Later in the frame, every branch and both sides of each min and max
# the full grid reaches: the lapse table's last year, the loading's max, cover attaching,
# the rider's wait ending, an instalment after the first, a companion's cohort paid and
# terminating, a termination, the gate either side of 65, recovery, each mortality cap with
# lives, the rider's min binding and not, and S's first defect, the ledgers at -pols_term in
# the month after the care-state mortality first reaches 1.
AT_VALUATION = {
    "a lapse ratio carried": lambda x: x.lapse_cum_init() > 0.0,
    "the cohort's share below 1": lambda x: x.cohort_frac_init() < 1.0,
    "a share on waiver": lambda x: x.care_w_init() > 0.0,
    "a share paid the lump sum": lambda x: x.care_l_init() > 0.0,
    "the waiver and the lump sum at one share": lambda x: (
        x.care_l_init() > 0.0
        and math.isclose(x.care_w_init(), x.care_l_init(), rel_tol=1e-12)),
    "an annuity ledger carried": lambda x: x.care_n_init() > 0.0,
    "the ledger below its cohorts": lambda x: x.care_n_init() < _cohorts_at_entry(x),
    "a window partly filled": lambda x: 0 < _window(x) < 12 * (x.annuity_max() - 1),
    "a window full": lambda x: _window(x) == 12 * (x.annuity_max() - 1),
    "the rider's ledger carried": lambda x: x.care_dem_init() > 0.0,
    "the loading's argument past 0 at t = 0": lambda x: (
        x.duration_mth_init() > 0 and _excess(x, 0) > 0.0),
    "inside the 不担保期間 at t = 0": lambda x: (
        0 < x.duration_mth_init() < x.waiting_mths()),
    "inside the rider's wait at t = 0": lambda x: (
        x.dementia_rider() and 0 < x.duration_mth_init() < x.dementia_wait_mths),
    "the oldest cohort's last instalment at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pols_term(0) > 0.0),
    "the care-state mortality at 1 at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.mort_rate_care(0) == 1.0),
    "every life dying in month 0": lambda x: (
        x.duration_mth_init() > 0 and x.mort_rate(0) == 1.0),
    "the gate lifting at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.duration_mth_init() % 12 == 0
        and x.age(0) == x.sub65_age),
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: (
        x.is_active(t) and x.policy_year(t) <= x.data.lapse_last_year()),
    "past the lapse table's last year": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > x.data.lapse_last_year()),
    "the loading's argument at 0": lambda x, t: _excess(x, t) <= 0.0,
    "the loading's argument past 0": lambda x, t: _excess(x, t) > 0.0,
    "cover attaching": lambda x, t: (
        t > x.t_entry() and x.waiting_mths() > 0
        and x.duration_mth(t) == x.waiting_mths()),
    "the rider's wait ending": lambda x, t: (
        t > x.t_entry() and x.dementia_rider()
        and x.duration_mth(t) == x.dementia_wait_mths),
    "an instalment after the first": lambda x, t: x.ann_count(t) > x.pols_entry_n(t),
    "a companion's cohort paid": lambda x, t: (
        x.duration_mth_init() > 0 and _companion_paid(x, t)),
    "a termination": lambda x, t: x.pols_term(t) > 0.0,
    "a companion's cohort terminating": lambda x, t: (
        x.duration_mth_init() > 0 and t < 12 * (x.annuity_max() - 1)
        and x.pols_term(t) > 0.0),
    "the gate below 65": lambda x, t: x.is_active(t) and x.f_age(t) < 1.0,
    "the gate at 65 or over": lambda x, t: x.is_active(t) and x.f_age(t) == 1.0,
    "recovery": lambda x, t: x.rec_rate_mth() > 0.0 and x.care_n(t) > 0.0,
    "the care-state mortality capped with lives": lambda x, t: (
        x.is_active(t) and x.mort_rate_care(t) == 1.0 and x.care_w(t) > 0.0),
    "the healthy mortality capped with lives": lambda x, t: (
        x.is_active(t) and x.mort_rate(t) == 1.0 and x.pols_act(t) > 0.0),
    "the rider's min binding": lambda x, t: (
        t > x.t_entry() and x.dementia_rider()
        and _rider_carried(x, t) > x.pols_if_frac(t)),
    "the rider's min not binding": lambda x, t: (
        t > x.t_entry() and x.dementia_rider() and x.is_active(t)
        and _rider_carried(x, t) < x.pols_if_frac(t)),
    "the ledgers at -pols_term, S's first defect": lambda x, t: x.care_w(t) < 0.0,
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
    ``model``, the splice's SEC model that reads it.  A T2 or T3 case calls this once it
    has compared the row, whatever the comparison found, so the row is released either way.
    The record is :func:`_rule_breaches`'s, with the row's :func:`_branches`, and a row that
    raises is recorded as raising, which the rules test reports.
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
        _release(model, key, collect=True)
    records[case] = record
    return record


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    if case not in records:
        sec = _sec_of(spliced, case[1])
        _settle(records, case, sec, _row_key(sec, *case))
    return records[case]


# ---------------------------------------------------------------------------
# What the splice's other tests read


# The shares and the ledgers, each 0 before issue, which the guard test asks there.
BEFORE_ISSUE = ("lapse_cum", "cohort_frac", "pols_act_frac", "care_w_frac", "care_l_frac",
                "care_n_frac", "care_dem_frac", "pols_if_frac")

# The counts, the ledgers and the cohort's share, 0 before issue, and at t = proj_len() at
# the shipped mort_be_factor alone, at which the terminal age's rate is 1: below 1, lives
# are left at the frame's end in both models (S's fourth defect, LEFT_AT_END).
CARRIED = ("pols_if", "pols_act", "care_w", "care_l", "care_n", "care_dem", "cohort_frac")


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each of its four timings, and
    ``claims`` at each kind and their total, ``ALL``, in every month before issue and at
    ``t = proj_len()``, the first month after cover, which the count's look-ahead reads,
    against :data:`OUTSIDE_COVER`; :data:`CARRIED`, the counts, the ledgers and the
    cohort's share, 0 there too, every life having died in the terminal age, whose rate is
    1 on the shipped table at the shipped ``mort_be_factor`` alone (below 1, lives are left
    at the frame's end, :data:`LEFT_AT_END`); and every share and ledger of
    :data:`BEFORE_ISSUE` 0 before issue.  Then whether any of :data:`IN_COVER_ONLY` was
    evaluated at a month outside
    cover, by these calls or by whatever the ItemSpace evaluated before them: on a swept
    point its reports and its checks, the nesting's at ``t = proj_len()`` among them.  A
    cell that raises is reported as a fault too, so the scan goes on.
    """
    faults = []

    def ask(name, args, want):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # reported, so the scan goes on
            faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return None
        if got != want or type(got) is not type(want):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")
        return got

    end = p.proj_len()
    for t in range(p.t_entry()):
        for name in BEFORE_ISSUE:
            ask(name, (t,), 0.0)
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [(name, (t,), 0.0) for name in CARRIED]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in (*KINDS, "ALL")]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


def _first_cap(p):
    """The first month of S point ``p``'s frame in which the care-state mortality is 1."""
    return next(t for t in range(p.proj_len()) if p.mort_rate_care(t) == 1.0)


def _every_state_months(end, first_term, cap):
    """The S months a point whose S frame ends at ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month to 24,
    through which the rider's wait, the 不担保期間 and the first two years run out, and
    ``Data``'s rule for a care share inside the 不担保期間 ends; the months either side of
    36 and of 43, where the lapse ratio passes ``sel_lapse_ref``; each anniversary to the
    21st, where the lapse table ends, and every fifth after it, with the month before
    each; the first termination, ``first_term``, where the window fills, and the months
    either side of it; the care-state mortality's cap, ``cap``, and the month before it;
    and the last 13 months, the terminal age's first month among them, and the months
    after it, which hold no policy.  With ``JPLIB_SEC_FULL=1``, every month.  Never ``cap
    + 1``, where S's ledgers are each ``-pols_term`` (S's first defect), which
    :func:`_states` sets aside.
    """
    if SEC_FULL:
        months = set(range(1, end))
    else:
        months = {*range(1, 25), 35, 36, 37, 42, 43, 44, *range(end - 13, end),
                  first_term - 1, first_term, first_term + 1, cap - 1, cap,
                  *(m for a in range(12, end, 12) if a <= 252 or a % 60 == 0
                    for m in (a - 1, a))}
    return sorted(m for m in months if 0 < m < end and m != cap + 1)


def _states(s, points):
    """Each ``(S point, month)`` of :func:`_every_state_months` on ``points`` of ``s``, and
    each ``(S point, cap + 1)``, the month it sets aside: ``(reached, aside)``."""
    labels = s.Data.model_point_table().index
    reached, aside = [], []
    for key, point_id in zip(point_keys(s), labels):
        if point_id not in points:
            continue
        p = projection(s, key)
        cap = _first_cap(p)
        first_term = p.waiting_mths() + 12 * (p.annuity_max() - 1)
        reached += [(point_id, d)
                    for d in _every_state_months(p.proj_len(), first_term, cap)]
        aside.append((point_id, cap + 1))
    return reached, aside


def _restated(root, s, states, points, edits=None):
    """The twins of ``points`` of ``s`` and a row in force at each of ``states``, ``(S
    point, month)``, built by the generator out of ``s`` into a copy of the product
    directory whose other inputs ``edits`` changes, with their annuity cohorts: ``(folder,
    table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=(), derived_refs={})
    table, companions = build_sec_table(spec, s)
    policies = s.Data.model_point_table().loc[list(points), "policy_id"]
    table = table[table["source_policy_id"].isin(policies)]
    cohorts = companions[COHORTS]
    cohorts = cohorts[cohorts["point_id"].isin(table["point_id"])].reset_index(drop=True)
    return _sec_inputs(root, table, cohorts, edits), table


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


def _refusals(model):
    """What ``Data`` and ``proj_len()`` refuse of the table ``model`` reads: ``Data``'s
    refusal of the table or of its annuity cohorts, or each row's ``proj_len()``'s, each
    by the line that names it.  Each row is released once asked (:func:`_release`)."""
    try:
        model.Data.model_point_table()
        model.Data.ann_cohorts()
    except Exception as err:                    # reported, with the rows' states
        return [f"Data: {_raised(err)}"]
    refused = []
    for key in point_keys(model):
        try:
            projection(model, key).proj_len()
        except Exception as err:                # reported, so every row is asked
            refused.append(_raised(err))
        _release(model, key)
    return refused


def _refused_in_force(folder):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``
    (:func:`_refusals`), on a model read for it and closed."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        return _refusals(model)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The splice: T2, T3 and what their rows show
#
# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the four models are closed before the committed model is swept (spliced).


# Four more sets of inputs for the every-state tests, past S's first defect: each one of
# S's points changed in its columns alone, with S's References it names set on both
# models, every other input shipped, as (S point, the columns it changes, the References).
# Each is accepted by Data and by proj_len() as it opens, and on each S's four checks close
# in every month, while its first defect, a terminating cohort's deaths taken out of its
# ledgers twice, takes a ledger below the cohorts it holds, or below 0 (model-sec.md;
# M13's review, finding 1):
#
# lump, S point 1 with its lump sum at its annuity's grade, 要介護3: the lump-sum ledger is
#   the annuity ledger, below the cohorts from the first termination on, by 3.9e-8 of the
#   count at 109;
# lapse, S point 6 at its own selective-lapse loading of 5: the cohorts' sum past the
#   lump-sum share from 473 to 535 and past the waived share from 485 to 529, where the
#   rider's min binds too (T2's seventh variant, BOUND);
# short, S point 1 at two instalments with the care-state mortality at the healthy one, its
#   domain's accepted edge: the annuity ledger below 0 from 490 to its cap;
# collapse, S point 7 with the rider and a loading of 3 under a sel_lapse_ref of 0 and no
#   rider's wait: the cohorts' sum past the lump-sum share from 729 and past the count in
#   force from 738, then each ledger below 0 in turn, and the count, before its cap.
DEFECT_SETS = {
    "lump": (1, {"grade_lump": "care3"}, {}),
    "lapse": (6, {"sel_lapse_lambda": 5.0}, {}),
    "short": (1, {"annuity_max": 2}, {"care_mort_mult": 1.0}),
    "collapse": (7, {"sel_lapse_lambda": 3.0, "dementia_rider": True},
                 {"sel_lapse_ref": 0.0, "dementia_wait_mths": 0}),
}

# Where each set's cohorts' sum first passes its lump-sum share by more than
# Data.state_sum_tol, and the collapse's the count in force, 1: no rule bounds the sum
# above, so each is read, with the month before it.
PAST_LUMP = {"lump": 109, "lapse": 473, "collapse": 729}
PAST_COUNT = {"collapse": 738}
_SUM_TOL = 1e-10                                    # Data.state_sum_tol, as shipped

# The states of S's that Data refuses, each by the first column its rules find out of
# range there.  S's first defect leaves three states no policy in force holds (model-sec.md,
# S's first defect):
#
# (a) the month after the care-state mortality first reaches 1, where each of S's three
#     ledgers is -pols_term: the active share above 1; or the count itself below 0, where
#     the waived ledger's -pols_term outweighs the active lives, -4.3e-17 of a policy at
#     the heavy variant's month 541 and -2.4e-12 at the short set's 673, its cap the
#     terminal age's;
# (b) the annuity ledger below 0, the cohorts' deaths taken out twice outrunning it:
#     -2.7e-7 of a policy at the short set's month 490, and on to its cap, and the
#     collapse's 775 to 781;
# (c) the count collapsing before the cap, past (b): the lump-sum ledger below 0 at the
#     collapse's 782, the waived ledger at 783, the active share above 1 there, and then
#     the count itself, below 0 from 784 to 852.
#
# By the set of inputs the every-state tests restate, each state it reaches as (the state,
# its S months, the refusal), the months None where they are each point's own month after
# its cap.
_SHARE_RANGE = "{} must be a number from 0 to 1"
_COUNT_RANGE = "policy_count must be a number, zero or more"
ASIDE_REFUSED = {
    "shipped": (("a", None, _SHARE_RANGE.format("pols_act_init")),),
    "spliced": (("a", None, _SHARE_RANGE.format("pols_act_init")),),
    "heavy": (("a", None, _COUNT_RANGE),),
    "lump": (("a", (541, 541), _SHARE_RANGE.format("pols_act_init")),),
    "lapse": (("a", (541, 541), _SHARE_RANGE.format("pols_act_init")),),
    "short": (("b", (490, 672), _SHARE_RANGE.format("care_n_init")),
              ("a", (673, 673), _COUNT_RANGE)),
    "collapse": (("b", (775, 781), _SHARE_RANGE.format("care_n_init")),
                 ("c", (782, 782), _SHARE_RANGE.format("care_l_init")),
                 ("c", (783, 783), _SHARE_RANGE.format("pols_act_init")),
                 ("c", (784, 852), _COUNT_RANGE),
                 ("a", (853, 853), _SHARE_RANGE.format("pols_act_init"))),
}
assert set(DEFECT_SETS) == set(ASIDE_REFUSED) - {"shipped", "spliced", "heavy"}


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, the guards on its future rows, the block, the core's reach and
    every state S reaches."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records,
                                                          kind, s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column the SEC row
        did not carry, or carried from the wrong instant, would make SEC part from S here,
        and nowhere else, because on a point issued at ``t = 0`` the two clocks coincide and
        the opening state is the issue value.  For the same reason it is the test that
        catches a policy month passed as ``t`` (R1a) and a recursion based at the wrong
        month.  The frame comparisons read SEC row ``t`` against S row ``t + d`` in every
        column of ``result_cf`` and ``result_pols`` both reports hold, and fail frames that
        end apart.  The cell comparison then evaluates every cell of S's but
        :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month
        ``d`` on, moved onto SEC's clock: the counts at every timing, the active lives and
        the three ledgers, the entrants at each threshold, the instalments falling due and
        the terminations, the care-state survival of every cohort entering from ``d`` on,
        the lapse ratio and its loading, the entry rates and the rider's ledger among them.
        Each compares to 1e-9 relative with no absolute floor, but the residuals, which
        keep the floor of 1e-9 (:func:`_compare`).  An S cell this model lacked would fail
        it.

        The months where a cohort is paid or terminates are the ones that see the companion
        carried wrong: a cohort lost, or carried a month early or late, moves the
        instalments from the month its next anniversary falls, and the count from the month
        its last falls, and no earlier; and from the first termination on S's ledger runs
        below its cohorts, having taken a terminating cohort's deaths out twice (S's first
        defect), so a companion rebuilt from the ledger, or a ledger from the companion,
        fails here.  The months where the rider's ledger meets its bound, on the heavy
        variant's lapse table and on the seventh variant's own loading (:data:`BOUND`),
        are the ones that see that ledger carried wrong, its ``min`` dropped among it.  The
        row is then recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = _s_of(spliced, s_point), _sec_of(spliced, s_point)
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
        finally:
            _settle(splice_records, (kind, s_point, month), sec, key)

    # ---------------------------------------------------------------------------
    # T3 -- future new business

    @pytest.mark.parametrize(
        "s_point, k",
        [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
         for case in FUTURES])
    def test_future_new_business_is_the_s_projection_k_months_on(
            self, spliced, splice_records, s_point, k):
        """Issued k months after the valuation date, the point is S's projection k months
        on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf`` and every column of ``result_pols`` S's has, and every cell of S's
        but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame,
        moved ``k`` later, ``care_surv``'s entry month with it.  Each compares as the
        splice compares, with no absolute floor but on the residuals (:func:`_compare`).
        Before issue every column of ``result_cf`` and ``result_pols`` is an exact zero,
        and the policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age or a policy year has been evaluated
        at a month before issue.  A recursion based at ``t == 0`` rather than at
        ``t_entry()``, or a decrement count that evaluates its rate before asking whether
        the month is in cover, still gives the right numbers.  This is the only test that
        sees the first, and the guard test sees the second too.  The pre-issue rows are
        asserted present before they are asserted zero, in both reports: a frame that opened
        at issue would have none, and its zeros would hold of nothing.
        """
        s, sec = _s_of(spliced, s_point), _sec_of(spliced, s_point)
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
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2 on the splice's rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument, a cohort's ``z`` and ``care_surv``'s entry
          month among them.  modelx evaluates one without complaint, and a compiled cache
          raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy month turned into
          ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on a point in
          force past it, and so does a cohort's entry month before the valuation date.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.  The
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
        assert not early, f"read before issue from the books: {early[:10]}"
        assert not ahead, f"read beyond t + 1: {ahead[:10]}"

    # ---------------------------------------------------------------------------
    # Outside cover and the block, on the splice's rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_the_splice_s_future_rows_hold_their_outside_cover_values(self, spliced, grid):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate,
        on the splice's rows issued after the valuation date
        (:func:`_outside_cover_faults`).

        The committed table's one point issued after the valuation date is the
        simplified-underwriting point, which
        :func:`test_every_guarded_cell_holds_its_outside_cover_value` scans, so the same
        scan runs on the splice's future rows, every module switched on: by default that
        point issued 13 months on with the rider, recovery and the loading, which the
        committed row leaves off (:data:`GUARD_FUTURES_CORE`), and with
        ``JPLIB_SEC_FULL=1`` every other, the rider's point issued 25 months on, the
        variants at two and ten instalments and the heavy lapse table among them.  Each row
        is made afresh, on a model that evaluates nothing else of it, and released after.
        """
        futures = [case for case in _selected(FUTURES, CORE_FUTURES)
                   if (case in GUARD_FUTURES_CORE) == (grid == "core")]
        faults = []
        for s_point, k in futures:
            sec = _sec_of(spliced, s_point)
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

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 1's twin, the point restated at month 12 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..695 and equal S's frame
        added to itself moved 12 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
        """
        s, sec = spliced[0], spliced[1]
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
        sdf = _point(s, 1).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 12).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(696))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # The core grid's reach

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, each
        number of instalments, the company-basis limb and its absence, the 1-year
        不担保期間, each set of thresholds, the heavy lapse table and a column binding the
        rider's ``min`` at the valuation date (:data:`BOUND`); and each kind of
        valuation month: inside the 不担保期間 and inside the rider's wait, the rider's wait
        run out inside the 不担保期間, an anniversary and a month off one, the lapse ratio's
        crossing, age 65, the first termination and a month past it, the care-state
        mortality's cap, the terminal age's first month and the last covered month.  And of
        some core future case: issued off the valuation anniversaries and on them, more
        than a year on, both sexes, the 不担保期間 and two instalments.

        Then, on the splice's models, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the ledger below its cohorts, the window partly filled and full, the oldest
        cohort's last instalment, each mortality cap and the gate lifting at ``t = 0``; and
        every branch and both sides of every ``min`` and ``max`` the full grid reaches: the
        lapse table's last year, the loading's argument either side of 0, cover attaching,
        the rider's wait ending, an instalment after the first, a companion's cohort paid
        and terminating, the gate either side of 65, recovery, each mortality cap with lives,
        the rider's ``min`` binding and not, and S's first defect, the ledgers at
        ``-pols_term`` in the month after the care-state mortality first reaches 1.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = pd.concat([_s_table_with_variants(), _s_heavy_table()])

        def at(p, column):
            return s_table.at[p, column]

        def wait(p):
            return 12 if bool(at(p, "waiting_1y")) else 0

        def first_term(p):
            return wait(p) + 12 * (int(at(p, "annuity_max")) - 1)

        def grades(p):
            return tuple(at(p, c) for c in ("grade_waiver", "grade_lump", "grade_annuity"))

        def cap(p):
            base = {**VARIANTS, **HEAVY, **BOUND}.get(p, (p,))[0]
            return POINT_MTHS[base][1]

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"{n} instalments": (lambda k, p, d, n=n: int(at(p, "annuity_max")) == n)
               for n in (10, 5, 2)},
            "the company-basis limb": lambda k, p, d: bool(at(p, "company_limb")),
            "no company-basis limb": lambda k, p, d: not bool(at(p, "company_limb")),
            "the 1-year 不担保期間": lambda k, p, d: wait(p) == 12,
            **{f"the thresholds {'/'.join(g)}": (lambda k, p, d, g=g: grades(p) == g)
               for g in (("care1", "care2", "care3"), ("care1", "care1", "care2"),
                         ("support1", "support2", "care1"))},
            "the heavy lapse table": lambda k, p, d: p in HEAVY,
            "a column binding the rider's min at t = 0":
                lambda k, p, d: p in BOUND and 450 <= d <= 508,
            "inside the 不担保期間": lambda k, p, d: d < wait(p),
            "inside the rider's wait": lambda k, p, d: d < 6,
            "the rider's wait run out inside the 不担保期間": lambda k, p, d: 6 <= d < wait(p),
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "a month off one": lambda k, p, d: d % 12 != 0,
            "at the lapse ratio's crossing": lambda k, p, d: 35 <= d <= 37 or 42 <= d <= 44,
            "at age 65": lambda k, p, d: d == 12 * (65 - int(at(p, "issue_age"))),
            "at the first termination": lambda k, p, d: d == first_term(p),
            "past the first termination": lambda k, p, d: d > first_term(p),
            "at the care-state mortality's cap": lambda k, p, d: d == cap(p),
            "in the terminal age's first month": lambda k, p, d: d == COVER[p] - 12,
            "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            **{f"sex {x}": (lambda p, k, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "the 1-year 不担保期間": lambda p, k: wait(p) == 12,
            "two instalments": lambda p, k: int(at(p, "annuity_max")) == 2,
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
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, s_model, spliced, tmp_path):
        """Every state ``LTC_JP_S`` reaches is a valid opening state (T5), but the one its
        first defect leaves, which is refused.

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``JPLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside its twins, with its annuity
        cohorts: ``Data`` reads both, and no row's ``proj_len()`` refuses it
        (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  Every module the splice switches on
        moves the states, the loading the active shares and the lapse ratio, recovery the
        annuity ledger and the cohorts, the rider its ledger, and each moves the count; and
        a lapse table moves every state, the rider's ledger to its bound on the heavy one.
        So the test runs on each set of inputs on which those states differ
        (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*), and asserts which states each
        moves:

        * S as shipped, its eight points under its own References, the switches off, as T1
          and the committed rows read it (``s_model``), where the mortality cap takes every
          count to 0 in the terminal age's first month and the months after it hold no
          policy;
        * the splice's, its points and the five variants with every module switched on,
          the seventh, :data:`BOUND`, left to the next test's ``lapse`` set, its own
          inputs;
        * the heavy variant on its lapse table, where the rider's ledger meets the count in
          force and its share is 1.

        One month is set aside on every point: the month after the care-state mortality
        first reaches 1, where each of S's three ledgers is ``-pols_term``, its share of
        the count below 0 and the active share above 1 (``model-sec.md``, S's first
        defect).  No policy in force holds that state, (a) of :data:`ASIDE_REFUSED`, and
        ``Data`` refuses it, naming every point restated there, by the first column its
        rules find out of range: the active share, and on the heavy variant the count
        itself, below 0 there, where the waived ledger's ``-pols_term`` outweighs the
        active lives.  The states the defect leaves on inputs these three sets do not
        reach, the ledgers below the cohorts and below 0, are the next test's
        (:func:`test_every_state_of_s_past_its_first_defect_is_read_or_refused_by_name`).
        """
        s, heavy = spliced[0], spliced[2]
        sets = {"shipped": (s_model, list(S_POINTS), None),
                "spliced": (s, [p for p in s.Data.model_point_table().index
                                if p not in BOUND], None),
                "heavy": (heavy, list(HEAVY), {LAPSE: _heavy_lapse()})}
        found, states, aside = {}, {}, {}
        for tag, (model, points, edits) in sets.items():
            reached, defect = _states(model, points)
            folder, rows = _restated(tmp_path / tag, model, reached, points, edits)
            assert len(rows) == len(points) + len(reached)
            states[tag] = rows.set_index(["source_policy_id", "source_mth"])
            refused = _refused_in_force(folder)
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
            folder, rows = _restated(tmp_path / f"{tag}_aside", model, defect, points,
                                     edits)
            labels = rows.loc[rows["row_kind"] == "derived", "point_id"].tolist()
            assert len(labels) == len(points)
            aside[tag] = (_refused_in_force(folder), labels)
        assert not found, found
        for tag, (refused, labels) in aside.items():
            (state, months, message), = ASIDE_REFUSED[tag]
            assert (state, months) == ("a", None), tag
            assert refused == [f"Data: ValueError: {TABLE}: {message}; it is not at "
                               f"point_id {labels}"], tag
        shipped, splice, loaded = states["shipped"], states["spliced"], states["heavy"]
        assert _states_apart(shipped, splice) == {*STATE, "policy_count"}
        as_six = loaded.rename(index={HEAVY[14][1]["policy_id"]: _policy_of(6)}, level=0)
        assert _states_apart(splice, as_six) == {*STATE, "policy_count"}
        assert (loaded["care_dem_init"] == 1.0).any()
        for table in (shipped, splice):
            assert (table["care_dem_init"] < 1.0).all()
        count = shipped["policy_count"]
        assert (count == 0.0).any() and (count > 0.0).any()

    # ---------------------------------------------------------------------------
    # C4's also, on every row of the splice

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_ltc_c4_also`, a code is simply not compared, and no formula reads the count
        at ``BEF_LAPSE`` or ``AFT_DECR``, only at ``BEF_NB``, the roll-forward's
        look-ahead, and ``BEF_DECR``, the report, nor a kind in the month after the frame.
        So the cells of a code are read from the model, each of a month and a timing or a
        kind (:func:`_coded_cells`), the count and the claims; and what each takes is
        derived in modelx, not read from :data:`CODED`: on a fresh read of the committed
        model, and on every row of the splice grid this run selects, on each of its two SEC
        models, the twins, the rows restated in force and the future rows among them, each
        such cell is asked every code in the caches' one inner width, 0 to 4, in the row's
        first month on the books, and the codes it takes are those it does not refuse,
        ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the count's four
        timings, whose 4, inside the width, the count refuses, and the claims' four kinds
        and their total, ``ALL``, which fill the width.  :data:`CODED` must name exactly the
        codes each takes, by the model's own References, row by row.

        Then :func:`_ltc_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time, which records what the also itself asks: it must
        ask each cell of a code at every code the cell takes on the row, in every month of
        the frame and the month after it, and no other, so that a code left out, or one
        too many, on one kind of row fails here, where a union over the rows would pass
        it.  On one committed row of each kind, :data:`ALSO_CORE`, the also is run on the
        row itself too, and raises nothing, and with ``JPLIB_SEC_FULL=1`` on every committed
        row (J6).  And it must be the spec's ``c4_also``, which the conventions' C4 on the
        committed points passes (``jp_sec_support.spec_c4_also``).  Needs no compiler.
        """
        width, found, rows = _inner_width(), [], 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            table = fresh.Data.model_point_table()
            assert sorted(kind for kind, *_ in ALSO_CORE) == sorted(set(table["row_kind"]))
            also = set(table.index) if SEC_FULL else {_label(table, *row)
                                                      for row in ALSO_CORE}
            for name, model in (("committed", fresh), ("spliced", spliced[1]),
                                ("heavy", spliced[3])):
                for key, label in zip(point_keys(model),
                                      model.Data.model_point_table().index):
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
                    _ltc_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes_}
                            for cell, codes_ in taken.items()}
                    if stand_in.asked != want:
                        apart = {cell: sorted(stand_in.asked.get(cell, set())
                                              ^ want.get(cell, set()))[:4]
                                 for cell in {*want, *stand_in.asked}
                                 if stand_in.asked.get(cell) != want.get(cell)}
                        found.append(f"{where}: asked or missed {apart}")
                    if name == "committed" and label in also:
                        try:
                            _ltc_c4_also(p)
                        except Exception as err:    # reported with the row
                            found.append(f"{where}: the also raised {_raised(err)}")
                    rows += 1
                    if name != "committed":
                        _release(model, key)
        finally:
            _release_all(fresh)
            fresh.close()
        assert rows > len(_committed()) and not found, (rows, found[:10])
        assert SPEC.c4_also is _ltc_c4_also, SPEC.c4_also
        assert spec_c4_also(SEC) is _ltc_c4_also


# ---------------------------------------------------------------------------
# T5 -- every state S reaches past its first defect


def _defect_months(n, runs, edges):
    """The S months a set of :data:`DEFECT_SETS` is restated at, its S frame ending at
    ``n``: by default the months either side of each change of outcome, the first and last
    months of each run :data:`ASIDE_REFUSED` names and the months beside them, and each of
    ``edges`` with the month before it; with ``JPLIB_SEC_FULL=1``, every month."""
    if SEC_FULL:
        return list(range(1, n))
    months = {m for edge in edges for m in (edge - 1, edge)}
    for _, (first, last), _ in runs:
        months |= {first - 1, first, last, last + 1}
    return sorted(m for m in months if 0 < m < n)


@pytest.mark.parametrize("tag", list(DEFECT_SETS))
def test_every_state_of_s_past_its_first_defect_is_read_or_refused_by_name(tmp_path, tag):
    """Every state ``LTC_JP_S`` reaches past its first defect is read in force, or refused
    by name as no state of lives (T5; M13's review, finding 1).

    S's first defect takes a terminating cohort's deaths out of its ledgers twice
    (``model-sec.md``), so they run below the cohorts they hold, and on some inputs below
    0, its four checks closing.  ``Data`` holds what S holds in every state, the cohorts'
    sum at the annuity ledger or above it, and a share of the count in force from 0 to 1,
    which every state of lives is; no rule holds the sum at or below the lump-sum share.
    So on each set of :data:`DEFECT_SETS`, whose columns and References ``Data`` and
    ``proj_len()`` accept and on which S's four checks close, the S point is restated in
    force by the generator, as :func:`_restated` restates it, at the months either side of
    each change of outcome and of where its cohorts' sum first passes the lump-sum share
    (:data:`PAST_LUMP`), and on the collapse the count in force (:data:`PAST_COUNT`), each
    asserted there; with ``JPLIB_SEC_FULL=1`` at every month of its frame
    (:func:`_defect_months`).  The rows of each run of months :data:`ASIDE_REFUSED` names,
    in a table of their own, are refused by ``Data`` by exactly that run's rule, naming
    every row of it; and every other row, beside the twin, is read by ``Data``, its
    annuity cohorts among it, and accepted by its ``proj_len()``, S's References set on
    both models.  On the full grid that is every state of S's on the set, so any other rule
    a state of S's breaks is found.
    """
    s_point, changes, refs = DEFECT_SETS[tag]
    runs = ASIDE_REFUSED[tag]
    edges = [m for m in (PAST_LUMP.get(tag), PAST_COUNT.get(tag)) if m is not None]
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_s_table().loc[[s_point]].assign(**changes))
    s = mx.read_model(s_folder, name=_name(f"s_{tag}"))
    try:
        for ref, value in refs.items():
            setattr(s.Projection, ref, value)
        p = projection(s, _key(s, s_point))
        assert (p.check_pols_roll_fwd(), p.check_nesting(), p.check_ann_ledger(),
                p.check_net_cf()) == (True, True, True, True)
        cap = _first_cap(p)
        assert runs[-1][:2] == ("a", (cap + 1, cap + 1))
        months = _defect_months(p.proj_len(), runs, edges)
        spec = dataclasses.replace(SPEC, derived=tuple((s_point, d) for d in months),
                                   future=(), derived_refs={})
        table, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    cohorts = companions[COHORTS]
    derived = table[table["row_kind"] == "derived"]
    assert sorted(derived["source_mth"]) == months
    sums = (cohorts.groupby("point_id")["ann_coh_init"].sum()
            .reindex(derived["point_id"], fill_value=0.0).to_numpy())
    mth = derived["source_mth"].to_numpy()
    for past, first in ((mth[sums > derived["care_l_init"].to_numpy() + _SUM_TOL],
                         PAST_LUMP.get(tag)), (mth[sums > 1.0], PAST_COUNT.get(tag))):
        assert (int(past.min()) if len(past) else None) == first, tag
    root = tmp_path / "sec"

    def written(name, rows):
        held = cohorts[cohorts["point_id"].isin(rows["point_id"])].reset_index(drop=True)
        files = f"{name}_sec.csv", f"{name}_cohorts_sec.csv"
        for frame, file in zip((rows, held), files):
            temp_inputs(root, model_path(SEC), model_points=frame, model_point_file=file)
        return files

    refused = set()
    expected = []
    for number, (state, (first, last), message) in enumerate(runs):
        rows = derived[derived["source_mth"].between(first, last)]
        refused |= set(rows["point_id"])
        labels = rows["point_id"].tolist()
        assert labels, (tag, state, first)
        files = written(f"refused_{number}", rows)
        expected.append((files, [f"Data: ValueError: {files[0]}: {message}; it is not at "
                                 f"point_id {labels}"]))
    expected.append((written("read", table[~table["point_id"].isin(refused)]), []))
    model = mx.read_model(root / SEC, name=_name(f"defect_{tag}"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        for (table_file, cohorts_file), outcome in expected:
            model.Data.model_point_file = table_file
            model.Data.ann_cohorts_file = cohorts_file
            assert _refusals(model) == outcome, (tag, table_file)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# D3's closed-form clock and R2's recursions on the committed points, and D5's chains


def test_every_guarded_cell_holds_its_outside_cover_value(sec_model):
    """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

    On every committed point, in every month before issue and in the first month after
    cover, ``t = proj_len()``, which the count's look-ahead reads, the counts, the ledgers
    and the cohort's share are 0 before issue and at ``t = proj_len()``, as
    ``LTC_JP_S``'s ``pols_if(proj_len())`` is, and every share and ledger is 0 before
    issue (:func:`_outside_cover_faults`).  So afterwards none of :data:`IN_COVER_ONLY`
    may hold a value from outside cover: ``is_active``'s docstring promises that outside
    cover no cell evaluates a rate, and no table is read at an attained age or a policy
    year the policy does not have.  The scan runs on the committed model as swept, so it
    holds the reports and the checks to that promise too, and asks only what the sweep
    did not; the splice's future rows are scanned afresh
    (:meth:`TestTheSplice.test_the_splice_s_future_rows_hold_their_outside_cover_values`).

    Several of these guards change no number the frame shows: once the counts are zero
    outside cover, every cash flow is too, and an unguarded value multiplies a zero
    count.  They are held here because they are what the docstrings promise a caller,
    and because the C step needs them: a table read at an age or a policy year the
    policy does not have would wrap round in a compiled model rather than fail
    (USLIB-SEC-PLAN.md F4, R1).
    """
    table = sec_model.Data.model_point_table()
    faults = []
    for key, point_id in zip(point_keys(sec_model), table.index):
        faults += _outside_cover_faults(projection(sec_model, key), f"point {point_id}")
    assert not faults, (
        f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))


# The mort_be_factor values below 1, its domain's accepted edge and a half, at which the
# terminal age's rate is below 1, so that lives are left at the frame's end in both models
# (model-sec.md, S's fourth defect; M13's review, finding 6).
LEFT_AT_END = (0.0, 0.5)


@pytest.mark.parametrize("factor", LEFT_AT_END)
def test_the_lives_left_at_the_frame_s_end_are_s_below_the_shipped_factor(tmp_path, factor):
    """At a ``mort_be_factor`` below 1 the frame leaves lives in force at its end, as
    ``LTC_JP_S`` does (``model-sec.md``, S's fourth defect).

    At the shipped factor the terminal age's rate is 1, which takes every life in its first
    month, so the frame ends empty (:data:`CARRIED`).  Below 1, which the factor's domain
    accepts, the rate is below 1 and the last month's survivors are carried out of the
    frame, with no cash flow after it: S keeps them, as M11 kept Cancer's lives at the end
    of cover under ``net_of_cancer``, and so does this model, which keeps every formula of
    S's.  On S point 8, the oldest, and its twin, each read at the factor with
    :data:`SPLICED_REFS` set: the last month's count, deaths, lapses and terminations, its
    ``"AFT_DECR"`` count, and the count, the active lives and the waived lives at ``t =
    proj_len()``, what leaves the frame, are S's bit for bit, the count above 0; and the
    row restated at S month 444, the terminal age's first month, read from S at the factor
    by the generator, continues S as the splice compares it (:func:`_compare`).  Every
    check closes on S and on both rows.
    """
    refs = {**SPLICED_REFS, "mort_be_factor": factor}
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_s_table().loc[[8]])
    s = mx.read_model(s_folder, name=_name("s_end"))
    try:
        for ref, value in refs.items():
            setattr(s.Projection, ref, value)
        s_proj = projection(s, _key(s, 8))
        _sweep_s(s_proj)
        spec = dataclasses.replace(SPEC, derived=((8, 444),), future=(), derived_refs={})
        table, companions = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, companions[COHORTS]),
                            name=_name("sec_end"))
        try:
            for ref, value in refs.items():
                setattr(sec.Projection, ref, value)
            twin, row = _row(sec, "twin", 8, 0), _row(sec, "derived", 8, 444)
            end = s_proj.proj_len()
            last = end - 1
            assert twin.proj_len() == end
            for name, t in (("pols_if", last), ("pols_death", last), ("pols_lapse", last),
                            ("pols_term", last), ("pols_if", end), ("pols_act", end),
                            ("care_w", end)):
                assert twin.cells[name](t) == s_proj.cells[name](t), (name, t)
            aft = (twin.pols_if_at(last, _code(twin, "AFT_DECR")),
                   s_proj.pols_if_at(last, _code(s_proj, "AFT_DECR")))
            assert aft[0] == aft[1] == s_proj.pols_if(end) > 0.0
            assert _compare(s_proj, row, 444, SPLICE_EXEMPT) == []
            for p in (s_proj, twin, row):
                assert (p.check_pols_roll_fwd(), p.check_nesting(), p.check_ann_ledger(),
                        p.check_net_cf()) == (True, True, True, True)
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow, but for ``care_surv``'s chain from a cohort's entry month, which
      :data:`CALL_DEPTH` allows.  A backward recursion over the frame, through ``t + 1``,
      keeps every step within the look-ahead but opens a chain as long as the frame, which
      a compiled model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates and
# Data's first reads of its tables.  Measured at M14 on a model just read, at the longest
# cover with every module on: a cold net_cf in the last month runs 11 cells beyond its
# chain, the count's head 8, the rider's ledger 6, the active share and the three ledgers
# 5, and the cohort's share and the lapse ratio 4, issued now or 120 months on; 10, 9, 7,
# 6 and 5 at M13, before the C step.  Term's 16, as for uslib's and uklib's Term
# (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on an ItemSpace made afresh: (cell, the timing it takes, or None).  The count,
# through the active share and the waived share, each ledger recursing through its own
# carried share and the entrants and terminations the count's shares give; the rider's
# ledger, bounded by the count; the cohort's share in force and the lapse ratio it feeds,
# whose chains run beside the count's; and net_cf over them.  care_surv's chain runs from a
# cohort's entry month, at most 12 (annuity_max - 1) cells, at the foot of each ledger's.
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("pols_act_frac", None),
               ("care_w_frac", None), ("care_l_frac", None), ("care_n_frac", None),
               ("care_dem_frac", None), ("cohort_frac", None), ("lapse_cum", None))

# The contract's longest cover (product-spec.md, held by proj_len()): issued at
# issue_age_min, 40, a female point to the terminal age 118, 79 years, 948 months, with ten
# instalments, the state test with recovery, the loading and the rider on, as S point 7
# has none of but the 不担保期間.  The modules add decrements and benefits, none of which
# shortens or lengthens a chain.
YOUNGEST = 40


def _longest_rows():
    """The longest cover, every module on, issued now and 120 months on, and each row's
    frame and ``t_entry()``.

    S point 7's twin, the female simplified-underwriting point, issued at 40 with ten
    instalments and every module switched on (:data:`SWITCHED_ON`), and issued now and 120
    months on, the shipped ``future_horizon_mth``: frames of 948 and 1,068 months, whose
    chains stop at ``t_entry()``.  The shipped tables serve both.  Returns ``(rows,
    frames)``.
    """
    committed = _committed()
    twin = _label(committed, "twin", 7, 0)
    top = committed.index.max()
    rows = committed.loc[[twin, twin]].assign(
        issue_age=YOUNGEST, annuity_max=10, **SWITCHED_ON,
    ).set_axis([twin, top + 1]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1], -120)(rows)
    frames = ((twin, 948, 0), (top + 1, 1068, 120))
    return rows, frames


# The rows of _longest_rows() the default run calls cold, by months to issue: the row
# issued 120 months on, the longest frame, 1,068 months, and the deepest chain; with
# JPLIB_SEC_FULL=1 the row issued now too (J6, as M10 keeps it).
COLD_CORE = frozenset({120})


def _cold_frames():
    """The frames of :func:`_longest_rows` this run calls cold, as it gives them:
    :data:`COLD_CORE`'s by default, and every one with ``JPLIB_SEC_FULL=1`` (J6)."""
    _, frames = _longest_rows()
    return tuple(f for f in frames if SEC_FULL or f[2] in COLD_CORE)


def _deepest_stack(proj, cell, args):
    """The cells on modelx's stack where ``cell(*args)`` on ``proj`` runs deepest, from the
    call down, each by name, as many as the call runs deep; and the cells the stack held
    twice or more at any point of the call, each by name: ``(deepest, recursed)``.

    A chain's deepest path runs through the chain that recurses deepest, and a chain that
    calls another first finds it cached when it recurses through itself.
    """
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, deepest, recursed = [], [], set()
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            name = re.search(r"\.(\w+)\(", text).group(1)
            if name in stack:
                recursed.add(name)
            stack.append(name)
            if len(stack) > len(deepest):
                deepest = list(stack)
        else:
            stack.pop()
    return deepest, recursed


@pytest.fixture(scope="class")
def cold_calls(tmp_path_factory):
    """Each of :data:`CHAIN_HEADS` called cold in the last month of each row of
    :func:`_longest_rows` this run calls (:func:`_cold_frames`), under modelx's stack
    trace: ``{(label, cell): (proj_len, t_entry, args, stack, recursed)}``, ``stack`` the
    cells on the call's deepest path, from the call down, and ``recursed`` the cells the
    stack held twice or more at any point of the call (:func:`_deepest_stack`).

    One model is read for each row, and each call is made on an ItemSpace of its own, made
    afresh and released once called (:func:`_release`), so that nothing of the row is
    cached as the call starts and its chain runs its whole length; the first call on each
    model pays Data's first reads of its tables too, which :data:`CHAIN_OVERHEAD` allows,
    and the model is closed once its row's calls are made.  Scoped to
    :class:`TestTheColdChains`, whose two tests read the same calls, which are made once
    and dropped as the class ends.
    """
    rows, _ = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows)
    calls = {}
    with warnings.catch_warnings():
        # modelx warns as its stack trace starts and stops, which is all this does with it.
        warnings.filterwarnings("ignore", "call stack trace", UserWarning)
        for label, _, _ in _cold_frames():
            model = mx.read_model(folder, name=_name("cold"))
            try:
                key = _key(model, label)
                for cell, timing in CHAIN_HEADS:
                    p = projection(model, key)
                    last = p.proj_len() - 1
                    args = (last,) if timing is None else (last, _code(p, timing))
                    calls[label, cell] = (p.proj_len(), p.t_entry(), args,
                                          *_deepest_stack(p, cell, args))
                    del p
                    _release(model, key, collect=True)
            finally:
                _release_all(model)
                model.close()
    return calls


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
    the first, and no ``+`` or ``%`` with text either side (:func:`_is_text`).  A ``+`` on
    numbers, ``duration_mth_init() + t``, builds none.  This is uklib's form whole
    (UKLIB-SEC-PLAN.md, M10): at stage E this model's timings and kinds were strings,
    ``"BEF_NB"`` and ``"LUMP"``, which its chain cells compared, and the half that refuses
    every other string constant waited for the C step, which made them int codes.
    """
    func = ast.parse(cells.formula.source).body[0]
    body = func.body
    doc = (body[0].value if body and isinstance(body[0], ast.Expr)
           and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str)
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


# The cells the chains recurse through, one a chain: the active share, the three ledgers'
# shares, the rider's ledger, the cohort's share, the lapse ratio, and the care-state
# survival from a cohort's entry month.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_act_frac", "care_w_frac", "care_l_frac", "care_n_frac",
                         "care_dem_frac", "cohort_frac", "lapse_cum", "care_surv"})


class TestTheColdChains:
    """The chains called cold (:func:`cold_calls`): how deep each runs, and that no cell
    one recurses through formats a refusal."""

    def test_every_chain_runs_one_cell_a_month_from_a_cold_start(self, cold_calls):
        """Called cold, each chain runs one cell a month back to ``t_entry()``, no more
        (D5).

        No number shows how deep a chain runs, and a compiled model runs it on the C stack,
        so a chain of two cells a month, which gives the same numbers, needs twice the stack
        on every platform (F7).  On an ItemSpace made afresh nothing is cached, so modelx's
        stack trace counts how deep a call runs, against one cell a month back to
        ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the
        last month of the frame, each on an ItemSpace of its own, at the longest cover,
        issued at 40 with every module on, now and 120 months on (:func:`_longest_rows`,
        :func:`cold_calls`), each row's frame asserted first, as uslib's §7.5 *Record —
        M5* and uklib's M1 ask: by default the row issued 120 months on, the longest frame
        (:data:`COLD_CORE`).
        """
        found = []
        for label, months, entry in _cold_frames():
            for cell, _ in CHAIN_HEADS:
                frame, first, args, stack, _ = cold_calls[label, cell]
                assert (frame, first) == (months, entry), label
                depth, chain = len(stack), args[0] - first
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to t_entry() {first} "
                                 f"is {chain} and {CHAIN_OVERHEAD} more are allowed")
        assert not found, found

    def test_no_cell_a_chain_recurses_through_formats_a_refusal(self, cold_calls,
                                                                sec_model):
        """No cell a cold call's deepest path holds more than once formats a refusal
        (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

        A compiled cell's C frame holds the code that formats each of its messages, whether
        a run reaches it or not, and a chain holds a frame of each cell it recurses through
        at each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
        recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB
        of C stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So
        every refusal of this model whose message is formatted sits in a cell no chain
        recurses through: ``proj_len()``, which every report reads first; and
        ``mort_rate_base``, which names an age below its table, held once at a chain's foot.
        At the longest cover, each of :data:`CHAIN_HEADS` is called cold in the last month,
        under modelx's stack trace (:func:`cold_calls`).  A cell the stack held twice or
        more at any point of the call is one a chain recurses through, on the deepest path
        or on a chain that runs once the deepest is cached; none of them may raise other
        than one exception on one string constant, nor build text or hold any other string
        constant anywhere in its formula (:func:`_text_faults`): the frame holds a message's
        code whether or not its branch runs.  :data:`CHAIN_CELLS` must be among the cells
        checked, or the test would check less than it says.
        """
        found, checked = [], set()
        for label, _, entry in _cold_frames():
            for cell, _ in CHAIN_HEADS:
                _, _, args, stack, recursed = cold_calls[label, cell]
                assert len(stack) > args[0] - entry, (label, cell, len(stack))
                checked |= recursed
                for name in sorted(recursed):
                    faults = _text_faults(sec_model.Projection.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, which the call "
                                     f"recurses through, formats text: {faults}")
        assert CHAIN_CELLS <= checked, sorted(checked)
        assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, lapses and terminations, and by nothing else.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the three outflows of month ``t``, to 1e-12: an
    entry into a care grade moves a life between the active and the waived, and the
    annuity's last instalment ends a contract.  The count carried into the next month is
    exactly the end-of-month count, ``pols_if_at(t, "AFT_DECR")``, in every month, the
    last among them, where at the shipped References it is 0: the mortality cap binds at
    the terminal age, and every life has died in its first month.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``; and ``pols_if`` is ``pols_act`` plus ``care_w``, D5's row weight,
    each the count times its share, to the ulp a product of the count rounds to.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        last = p.proj_len() - 1
        for t in range(p.proj_len()):
            out = p.pols_death(t) + p.pols_lapse(t) + p.pols_term(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        assert p.pols_if_at(last, aft) == 0.0 and p.pols_if_at(last + 1, bef_nb) == 0.0
        pols, cf = p.result_pols(), p.result_cf()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[list(OUTFLOWS)].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id
        states = cf["pols_act"] + cf["care_w"]
        apart = (cf["pols_if"] - states).abs()
        assert (apart <= 2.0 ** -51 * cf["pols_if"].abs()).all(), point_id


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The rows T4 scales by default, as (row_kind, S point, source_mth), between them nonzero
# in every counted cell with every module switched on: the rider's point at 240, its
# ledger carried, its cohorts in payment and its lapse ratio past sel_lapse_ref, nonzero in
# every one but pols_new_biz, as every row in force but the anchor cell's at 540 and 672
# is; and the simplified-underwriting point issued 13 months on, its terminations from 73,
# nonzero in every one but pols_if_init, as every row issued at or after the valuation
# date is, a twin among them.  Every other row, the twins among them, is scaled on the
# full grid (J6).
COUNT_CORE = (("derived", 6, 240), ("future", 7, -13))

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where claims overtake premiums; and the three
# ledgers, each its carried share less the month's terminations, which cross 0 in the month
# after the care-state mortality first reaches 1 (S's first defect).
CANCELLING = frozenset({"net_cf", "care_w", "care_l", "care_n"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table with every module that ships off switched on in every row
    (:data:`SWITCHED_ON`), and a copy of it with every count multiplied by
    :data:`COUNT_FACTOR`, are read side by side: the modules are columns, so that every
    flow is nonzero on some point, the loading reads the lapse ratio, recovery thins the
    annuity ledger and the rider pays.  On every point ``result_cf`` and the counts of
    ``result_pols`` are 2.5 times the switched table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``jp_sec_support``'s module docstring).  The per-policy columns,
    :data:`PER_POLICY`, are the switched table's exactly: the three rates.  So is every
    other cell of :data:`COUNTED`, at every argument the sweep of the switched table's
    point cached, :data:`CANCELLING`'s to 1e-12 of their largest magnitude on the point,
    where they cross 0: the count at each timing and the claims of each kind, which no
    report shows, the rider's ledger and its entrants among them, and the residuals, a
    rounding about 0 on that many policies, to the residuals' floor of 1e-9.  And every
    cell outside :data:`COUNTED` (the shares, the lapse ratio, the cohort's share and the
    cohorts, the loading and every rate, both clocks, the flags) agrees bit for bit at
    every argument that sweep cached.  So a flow that dropped the count, or read it as
    whole policies, which a table of counts of 1 hides from every comparison with S and a
    count doubled hides here, fails, and so does a share taken over the point's count,
    S's form for the lapse ratio, which a count of 2.5 would move.  Each counted cell but
    the residuals is nonzero on some point of the core.  The default run scales the core's
    rows and ``JPLIB_SEC_FULL=1`` every other (:data:`GRIDS`).
    """
    table = _committed().assign(**SWITCHED_ON)
    rows = _rows_of(table, COUNT_CORE, grid)
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    counted = sorted(COUNTED - set(REPORTS))
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if label not in rows:
                continue
            one, many = projection(base, key), projection(scaled, scaled_key)
            _sweep_s(one)
            for report in REPORTS:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in PER_POLICY[report]]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                rates = list(PER_POLICY[report])
                assert d[rates].equals(b[rates]), (key, report)
            for name in counted:
                floor = 1e-9 if name in RESIDUALS else 0.0
                keys = _cached_args(one.cells[name])
                wants = [COUNT_FACTOR * one.cells[name](*args) for args in keys]
                largest = max((abs(w) for w in wants), default=0.0)
                for args, want in zip(keys, wants):
                    got = many.cells[name](*args)
                    scale = largest if name in CANCELLING else abs(want)
                    assert abs(got - want) <= floor + 1e-12 * scale, (
                        key, name, args, got, want)
                    if want != 0.0 and name not in RESIDUALS:
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == []
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        _release_all(scaled)
        scaled.close()
        _release_all(base)
        base.close()
    if grid == "core":
        want = set(counted) - RESIDUALS
        assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


# The rows the ten-million-policy test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the oldest twin, its waiver and lump sum at one grade;
# the oldest point at 120, where the counts part most, 40% of its count waived and 30% in
# the annuity ledger, its payers 60%, beside the cohorts it carries (JPLIB-SEC-PLAN.md §4,
# *Settled by WholeLife's E step*); and the simplified-underwriting point issued 13 months
# on.  On each of the first two every residual's largest exceeds its unscaled tolerance,
# the nesting's below 0 as on no row of another point.  Every other row runs on the full
# grid (J6).
TEN_MILLION_CORE = (("twin", 8, 0), ("derived", 8, 120), ("future", 7, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_million_policies(tmp_path, grid):
    """The checks scale their tolerances with the count, and close at 1e7.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd``,
    ``check_nesting`` and ``check_ann_ledger`` hold their residuals to ``roll_fwd_tol``,
    1e-12, times ``max(policy_count(), 1)``, and ``check_net_cf`` to ``LTC_JP_S``'s 1e-6
    yen times the same, where ``LTC_JP_S``'s tolerances are a policy's: at the counts the
    other tests use, one policy or less, the two are one.  So the committed points are
    projected from a copy where each counts ten million policies, the core's rows by
    default and every other with ``JPLIB_SEC_FULL=1`` (:data:`TEN_MILLION_CORE`,
    :data:`GRIDS`): every check closes on each, and on some point of the core the largest
    residual of each of the four, the nesting's below 0, exceeds its unscaled tolerance,
    so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).
    """
    table = _committed()
    rows = _rows_of(table, TEN_MILLION_CORE, grid)
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    checks = ("check_pols_roll_fwd", "check_nesting", "check_ann_ledger", "check_net_cf")
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if point_id not in rows:
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e7
            for check in checks:
                assert getattr(p, check)() is True, (point_id, check)
            n, tol = p.proj_len(), p.roll_fwd_tol
            worst = {
                "check_pols_roll_fwd_resid": max(
                    abs(p.check_pols_roll_fwd_resid(t)) for t in range(n)) - tol,
                "check_nesting_resid": max(
                    -p.check_nesting_resid(t) for t in range(n + 1)) - tol,
                "check_ann_ledger_resid": max(
                    abs(p.check_ann_ledger_resid(t)) for t in range(n)) - tol,
                "check_net_cf_resid": max(
                    abs(p.check_net_cf_resid(t)) for t in range(n)) - 1e-6}
            past |= {check for check, over in worst.items() if over > 0.0}
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid == "core":
        assert past == {"check_pols_roll_fwd_resid", "check_nesting_resid",
                        "check_ann_ledger_resid", "check_net_cf_resid"}, past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 8 the twins of S's points; 9 to 13 the anchor
# cell at 12, twelve cohorts in payment; at 108, its window full; at 240; at 540, where the
# care-state mortality first reaches 1; and at 672, the first month of its terminal age,
# its 108 cohorts each 0; 14, point 2 at 120; 15, point 4 at 240, without the company
# limb; 16, point 5 at 240, the state test; 17 and 18, the rider's point at 7 and at 240;
# 19 and 20, the simplified-underwriting point at 13, a month past its 不担保期間, one
# cohort in payment, and at 60, its window of 48 full; 21 and 22, the selective-lapse
# point at 43, its waiver and lump sum at one share, and at 120; and 23, the
# simplified-underwriting point issued 13 months on.  A {file} in a message is the file's
# name: every case is read by one model, from a file of its own, labelled otherwise than by
# position (the malformed fixture).  Each range is held one float past its edge,
# ``math.nextafter``, which pandas' default parser reads back exactly here.  A companion's
# message names the lines at fault, 2 the first after the header, as the assumption
# tables' do.

ALL_POINTS = list(range(1, 24))

# The float next below 0 and next above 1, the first values outside a share's range or a
# domain from 0 (the parser reads each back exactly).
_BELOW = math.nextafter(0.0, -1.0)
_ABOVE = math.nextafter(1.0, 2.0)

SCALE = "support1, support2, care1, care2, care3, care4, care5"


def _drop(column):
    return lambda table: table.drop(columns=column)


def _flag(column, points):
    return (f"{{file}}: {column} must be True or False, or 0 or 1; it is not at point_id "
            f"{points}")


def _state(column, what, points):
    return f"{{file}}: {column} must be {what}; it is not at point_id {points}"


def _issued(column, value, points):
    return (f"{{file}}: {column} must be {value} on a policy not yet in force, "
            f"duration_mth 0 or less; it is not at point_id {points}")


def _waiting(column, points):
    return (f"{{file}}: {column} must be 0 at a duration_mth of the waiting months, 12 "
            f"with waiting_1y and 0 without, or less; it is not at point_id {points}")


_SHARE = "a number from 0 to 1"
_AMOUNT = "a number, zero or more"

MALFORMED = [
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "policy_id", "issue_age",
                     "sex", "lump_amount", "annuity_amount", "grade_lump", "grade_annuity",
                     "grade_waiver", "annuity_max", "annuity_test", "rec_rate",
                     "company_limb", "dementia_rider", "dementia_amount", "mci_fraction",
                     "waiting_1y", "sel_lapse_lambda", "premium", "prem_mode",
                     "prem_period")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[10]].assign(policy_id="LTC-009099")]),
     "{file}: point_id [10] appears more than once"),
    ("a negative count", _set("policy_count", [10], _BELOW),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [10]"),
    ("a blank count", _set("policy_count", [11], float("nan")),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [11]"),
    ("two bad counts", _set("policy_count", [10, 12], -1.0),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [10, 12]"),
    ("a text count", _set("policy_count", [13], "abc"),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [13]"),
    ("an infinite count", _set("policy_count", [13], float("inf")),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [13]"),
    ("a fractional duration", _set("duration_mth", [10], 108.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [10]"),
    ("a blank duration", _set("duration_mth", [23], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [23]"),
    ("a text duration", _set("duration_mth", [12], "x2"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 12], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10, 12]"),
    ("issued beyond the horizon", _set("duration_mth", [23], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [23]"),
    # LTC_JP_S reads each flag with bool(), which reads a blank, NaN, as True and any text,
    # "False" and "0" among it, as True too (S's second defect).  A blank leaves the
    # column's other cells bools as read; a text cell, or a number among bools, makes the
    # whole column text as it is read, every cell of which bool() would misread, so every
    # point is named.
    ("a blank flag", _set("dementia_rider", [8], float("nan")), _flag("dementia_rider", [8])),
    ("a flag written yes", _set("waiting_1y", [3], "yes"), _flag("waiting_1y", ALL_POINTS)),
    ("a flag of 2", _set("company_limb", [4], 2), _flag("company_limb", ALL_POINTS)),
    ("a flag of 1 among bools", _set("dementia_rider", [7], 1),
     _flag("dementia_rider", ALL_POINTS)),
    ("a blank policy_id", _set("policy_id", [5], float("nan")),
     "{file}: policy_id must be text; it is not at point_id [5]"),
    ("policy_ids written as numbers",
     lambda t: t.assign(policy_id=range(1001, 1001 + len(t))),
     f"{{file}}: policy_id must be text; it is not at point_id {ALL_POINTS}"),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    ("an unknown annuity test", _set("annuity_test", [5], "both"),
     "{file}: annuity_test must be survival or state; it is not at point_id [5]"),
    # LTC_JP_S reads neither the premium mode nor the premium period, so it would charge a
    # semi-annual point monthly (S's third defect).
    ("a semi-annual premium", _set("prem_mode", [1], "semiannual"),
     "{file}: prem_mode must be monthly; it is not at point_id [1]"),
    ("a premium period to 65", _set("prem_period", [3], "to_65"),
     "{file}: prem_period must be whole_life; it is not at point_id [3]"),
    ("a grade off the scale", _set("grade_lump", [1], "care6"),
     f"{{file}}: grade_lump must be a grade of the certification scale, {SCALE}; it is "
     f"not at point_id [1]"),
    ("a blank grade", _set("grade_waiver", [6], float("nan")),
     f"{{file}}: grade_waiver must be a grade of the certification scale, {SCALE}; it is "
     f"not at point_id [6]"),
    ("a grade the grade table gives no share for", _set("grade_annuity", [3], "care4"),
     "{file}: grade_annuity must be a grade grade_share_table.csv gives a share for; it is "
     "not at point_id [3]"),
    ("the waiver above the lump sum", _set("grade_waiver", [1], "care3"),
     "{file}: grade_waiver, grade_lump and grade_annuity must lie in that order on the "
     "certification scale, each at or above the one before; they do not at point_id [1]"),
    ("the lump sum above the annuity", _set("grade_lump", [8], "care3"),
     "{file}: grade_waiver, grade_lump and grade_annuity must lie in that order on the "
     "certification scale, each at or above the one before; they do not at point_id [8]"),
    ("a fractional issue age", _set("issue_age", [1], 60.5),
     "{file}: issue_age must be a whole number; it is not at point_id [1]"),
    ("a blank issue age", _set("issue_age", [2], float("nan")),
     "{file}: issue_age must be a whole number; it is not at point_id [2]"),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    ("a fractional annuity_max", _set("annuity_max", [7], 5.5),
     "{file}: annuity_max must be a whole number; it is not at point_id [7]"),
    ("a text annuity_max", _set("annuity_max", [2], "ten"),
     "{file}: annuity_max must be a whole number; it is not at point_id [2]"),
    ("an annuity_max of 2**53", _set("annuity_max", [1], 2.0 ** 53),
     "{file}: annuity_max must be below 2**53 in size; it is not at point_id [1]"),
    ("a negative lump sum", _set("lump_amount", [1], _BELOW),
     _state("lump_amount", _AMOUNT, [1])),
    ("an infinite annuity", _set("annuity_amount", [2], float("inf")),
     _state("annuity_amount", _AMOUNT, [2])),
    ("a negative annuity", _set("annuity_amount", [3], _BELOW),
     _state("annuity_amount", _AMOUNT, [3])),
    ("a text rider amount", _set("dementia_amount", [6], "none"),
     _state("dementia_amount", _AMOUNT, [6])),
    ("a negative rider amount", _set("dementia_amount", [18], _BELOW),
     _state("dementia_amount", _AMOUNT, [18])),
    ("a negative MCI fraction", _set("mci_fraction", [6], _BELOW),
     _state("mci_fraction", _AMOUNT, [6])),
    ("a blank premium", _set("premium", [3], float("nan")), _state("premium", _AMOUNT, [3])),
    ("a negative premium", _set("premium", [4], _BELOW), _state("premium", _AMOUNT, [4])),
    ("a negative loading", _set("sel_lapse_lambda", [8], _BELOW),
     _state("sel_lapse_lambda", _AMOUNT, [8])),
    ("a recovery rate past 1", _set("rec_rate", [5], _ABOVE), _state("rec_rate", _SHARE, [5])),
    ("a negative recovery rate", _set("rec_rate", [16], _BELOW),
     _state("rec_rate", _SHARE, [16])),
    ("an active share past 1", _set("pols_act_init", [10], _ABOVE),
     _state("pols_act_init", _SHARE, [10])),
    ("a negative active share", _set("pols_act_init", [12], _BELOW),
     _state("pols_act_init", _SHARE, [12])),
    ("a negative waived share", _set("care_w_init", [11], _BELOW),
     _state("care_w_init", _SHARE, [11])),
    ("a waived share past 1", _set("care_w_init", [12], _ABOVE),
     _state("care_w_init", _SHARE, [12])),
    ("a blank lump-sum share", _set("care_l_init", [11], float("nan")),
     _state("care_l_init", _SHARE, [11])),
    ("a negative lump-sum share", _set("care_l_init", [12], _BELOW),
     _state("care_l_init", _SHARE, [12])),
    ("a lump-sum share past 1", _set("care_l_init", [13], _ABOVE),
     _state("care_l_init", _SHARE, [13])),
    ("a text annuity ledger", _set("care_n_init", [14], "x"),
     _state("care_n_init", _SHARE, [14])),
    ("a negative annuity ledger", _set("care_n_init", [11], _BELOW),
     _state("care_n_init", _SHARE, [11])),
    ("an annuity ledger past 1", _set("care_n_init", [12], _ABOVE),
     _state("care_n_init", _SHARE, [12])),
    ("a rider's ledger past 1", _set("care_dem_init", [18], _ABOVE),
     _state("care_dem_init", _SHARE, [18])),
    ("a negative rider's ledger", _set("care_dem_init", [17], _BELOW),
     _state("care_dem_init", _SHARE, [17])),
    ("a text lapse ratio", _set("lapse_cum_init", [13], "x"),
     _state("lapse_cum_init", _SHARE, [13])),
    ("a negative lapse ratio", _set("lapse_cum_init", [11], _BELOW),
     _state("lapse_cum_init", _SHARE, [11])),
    ("a lapse ratio past 1", _set("lapse_cum_init", [12], _ABOVE),
     _state("lapse_cum_init", _SHARE, [12])),
    ("a cohort's share past 1", _set("cohort_frac_init", [9], _ABOVE),
     _state("cohort_frac_init", _SHARE, [9])),
    ("a negative cohort's share", _set("cohort_frac_init", [10], _BELOW),
     _state("cohort_frac_init", _SHARE, [10])),
    ("an active and a waived share summing past 1", _set("care_w_init", [10], 0.5),
     "{file}: pols_act_init and care_w_init must sum to 1 within 1e-10; they do not at "
     "point_id [10]"),
    ("an active share lost", _set("pols_act_init", [22], 0.0),
     "{file}: pols_act_init and care_w_init must sum to 1 within 1e-10; they do not at "
     "point_id [22]"),
    # The lapse ratio and the cohort's share are shares of one cohort, summing to 1 or
    # less: 0.5 and the float two above 0.5 sum to the float above 1, the first sum past
    # it, where 0.5 and the float one above 0.5 sum to 1 itself, the tie rounding to even.
    ("a lapse ratio and a cohort's share past 1",
     _then(_set("lapse_cum_init", [10], 0.5),
           _set("cohort_frac_init", [10], math.nextafter(math.nextafter(0.5, 1.0), 1.0))),
     "{file}: lapse_cum_init and cohort_frac_init must sum to 1 or less; they do not at "
     "point_id [10]"),
    # An active share below 1 on new business, the waived share beside it so that the two
    # still sum to 1, which the sum's rule would refuse first; a waived share on future
    # business within the sum's tolerance, for the same reason.
    ("an active share below 1 on new business",
     _then(_set("pols_act_init", [1], 0.9), _set("care_w_init", [1], 0.1)),
     _issued("pols_act_init", 1, [1])),
    ("a waived share on future business", _set("care_w_init", [23], 5e-11),
     _issued("care_w_init", 0, [23])),
    ("a lump-sum share on new business", _set("care_l_init", [2], 0.001),
     _issued("care_l_init", 0, [2])),
    ("an annuity ledger on future business", _set("care_n_init", [23], 0.001),
     _issued("care_n_init", 0, [23])),
    ("a rider's ledger on new business", _set("care_dem_init", [6], 0.001),
     _issued("care_dem_init", 0, [6])),
    ("a lapse ratio on new business",
     _then(_set("lapse_cum_init", [2], 0.1), _set("cohort_frac_init", [2], 0.9)),
     _issued("lapse_cum_init", 0, [2])),
    ("a cohort's share below 1 on future business", _set("cohort_frac_init", [23], 0.9),
     _issued("cohort_frac_init", 1, [23])),
    # The 不担保期間's edge: point 19, the simplified-underwriting point at 13, holds care
    # shares, which a month earlier, at the end of its 12 months, it may not, no life
    # entering a care grade inside it; point 7's twin holds none at 0 either way.
    ("a care share at the end of the 不担保期間", _set("duration_mth", [19], 12),
     _waiting("care_w_init", [19])),
    ("a lump-sum share inside the 不担保期間",
     _then(_set("duration_mth", [20], 11), _set("pols_act_init", [20], 1.0),
           _set("care_w_init", [20], 0.0)),
     _waiting("care_l_init", [20])),
    ("a rider's ledger without the rider", _set("care_dem_init", [9], 0.001),
     "{file}: care_dem_init must be 0 unless dementia_rider is attached; it is not at "
     "point_id [9]"),
]


def _cohort_cell(point_id, z, column, value):
    """An edit of the companion that writes ``value`` into ``column`` on the row of
    ``point_id`` at ``z``, the column made ``object`` first, as :func:`_set` does."""
    def edit(table):
        hit = (table["point_id"] == point_id) & (table["z"] == z)
        assert hit.sum() == 1, (point_id, z)
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~hit, value)})
    return edit


def _append(point_id, z, share):
    """An edit of the companion that appends a row, on a default index."""
    def edit(table):
        row = pd.DataFrame({"point_id": [point_id], "z": [z], "ann_coh_init": [share]})
        return pd.concat([table, row], ignore_index=True)
    return edit


def _line_of(point_id, z):
    """The committed companion's line of ``point_id`` at ``z``, 2 the first after the
    header."""
    table = _committed_cohorts()
    hit = table.index[(table["point_id"] == point_id) & (table["z"] == z)]
    return int(hit[0]) + 2


_APPENDED = len(_committed_cohorts()) + 2      # the line an appended row takes


def _z_rule(line):
    return (f"{{file}}: z must be from 1 to its point's 12 (annuity_max - 1) and "
            f"duration_mth less the waiting months; it is not on line [{line}]")


def _sums(points):
    return (f"{{file}}: a point's ann_coh_init must sum to care_n_init or more, within "
            f"1e-10; they do not at point_id {points}")


COHORTS_MALFORMED = [
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("point_id", "z", "ann_coh_init")],
    ("a fractional z", _cohort_cell(9, 3, "z", 3.5),
     f"{{file}}: z must be a whole number; it is not on line [{_line_of(9, 3)}]"),
    ("a blank point_id", _cohort_cell(10, 1, "point_id", float("nan")),
     f"{{file}}: point_id must be a whole number; it is not on line [{_line_of(10, 1)}]"),
    ("a text z", _cohort_cell(10, 4, "z", "four"),
     f"{{file}}: z must be a whole number; it is not on line [{_line_of(10, 4)}]"),
    ("a z of 2**53", _cohort_cell(10, 1, "z", 2.0 ** 53),
     f"{{file}}: z must be below 2**53 in size; it is not on line [{_line_of(10, 1)}]"),
    ("a point_id of 2**53", _cohort_cell(10, 2, "point_id", 2.0 ** 53),
     f"{{file}}: point_id must be below 2**53 in size; it is not on line "
     f"[{_line_of(10, 2)}]"),
    ("a row on no point", _append(99, 1, 0.0),
     f"{{file}}: point_id [99] on line [{_APPENDED}] is no point of {{table}}"),
    ("a repeated z", _append(9, 1, 0.0),
     f"{{file}}: each point_id and z must have one row; point_id {{p9}} z 1 is on line "
     f"[{_line_of(9, 1)}, {_APPENDED}]"),
    ("a cohort on future business", _append(23, 1, 0.0),
     f"{{file}}: point_id [23] on line [{_APPENDED}] is not yet in force, duration_mth 0 "
     f"or less, and holds no cohort"),
    ("a cohort on new business", _append(1, 1, 0.0),
     f"{{file}}: point_id [1] on line [{_APPENDED}] is not yet in force, duration_mth 0 "
     f"or less, and holds no cohort"),
    ("a z of 0", _cohort_cell(9, 1, "z", 0), _z_rule(_line_of(9, 1))),
    ("a z past duration_mth", _append(9, 13, 0.0), _z_rule(_APPENDED)),
    ("a z inside the 不担保期間", _append(19, 2, 0.0), _z_rule(_APPENDED)),
    ("a z past 12 (annuity_max - 1)", _append(20, 49, 0.0), _z_rule(_APPENDED)),
    ("a z past the product's cap", _append(10, 109, 0.0), _z_rule(_APPENDED)),
    ("a share past 1", _cohort_cell(10, 1, "ann_coh_init", _ABOVE),
     f"{{file}}: ann_coh_init must be a number from 0 to 1; it is not on line "
     f"[{_line_of(10, 1)}]"),
    ("a negative share", _cohort_cell(10, 2, "ann_coh_init", _BELOW),
     f"{{file}}: ann_coh_init must be a number from 0 to 1; it is not on line "
     f"[{_line_of(10, 2)}]"),
    ("a text share", _cohort_cell(10, 3, "ann_coh_init", "abc"),
     f"{{file}}: ann_coh_init must be a number from 0 to 1; it is not on line "
     f"[{_line_of(10, 3)}]"),
    # Point 9's cohorts sum to its annuity ledger, no cohort having terminated yet: a
    # cohort lost takes them below it.  No rule bounds the sum above: S's first defect
    # takes the lump-sum ledger below the cohorts in states S reaches (model-sec.md), held
    # by test_every_state_of_s_past_its_first_defect_is_read_or_refused_by_name.
    ("cohorts summing below the annuity ledger", _cohort_cell(9, 1, "ann_coh_init", 0.0),
     _sums([9])),
]

# The relabelled committed table the companion cases are read beside.
_EXTRACT_TABLE = "extract_sec.csv"


def _committed_text():
    """The committed SEC table read as text, every cell the string the file holds, indexed
    by ``point_id`` as ints.

    Written back through the harness (:func:`jp_sec_support.temp_inputs`), each cell is
    the file's own text, which the models read as they read the committed file.  A float
    read and written again comes back as itself wherever pandas' parser can give it back,
    and four of the committed cohorts' shares it cannot: they come back an ulp apart, so
    a test that holds a copy to the committed numbers exactly writes the files' text.
    """
    table = pd.read_csv(model_path(SEC).parent / TABLE, dtype=str, keep_default_na=False)
    labels = pd.Index(table["point_id"].astype(int), name="point_id")
    return table.drop(columns="point_id").set_index(labels)


def _committed_cohorts_text():
    """The committed annuity cohorts read as text (:func:`_committed_text`), on a default
    index."""
    return pd.read_csv(model_path(SEC).parent / COHORTS, dtype=str, keep_default_na=False)


@pytest.fixture(scope="class")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED` and every companion of
    :data:`COHORTS_MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` or ``Data.ann_cohorts_file`` at its own
    file, which clears what was read from it, and reads it afresh.  Each table is edited by
    its committed labels and then relabelled as an extract is, :data:`EXTRACT_LABELS`, no
    row's position plus one, so that a refusal naming a row by its position names another
    (:func:`_relabelled`); each companion likewise, read beside the committed table so
    relabelled.  Returns ``(model, {case: filename})``.  Scoped to :class:`TestMalformed`,
    which holds the tests that read it, so that the model is closed as the class ends; its
    cases ask ``Data`` alone, so it holds no point to release.
    """
    root = tmp_path_factory.mktemp("malformed")
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:02d}_sec.csv"
        temp_inputs(root, model_path(SEC),
                    model_points=edit(_committed()).rename(index=relabel),
                    model_point_file=files[case])
    temp_inputs(root, model_path(SEC), model_points=_committed().rename(index=relabel),
                model_point_file=_EXTRACT_TABLE)
    for number, (case, edit, _) in enumerate(COHORTS_MALFORMED):
        files[case] = f"cohorts_{number:02d}_sec.csv"
        cohorts = edit(_committed_cohorts())
        if "point_id" in cohorts.columns:
            cohorts = _relabel_cohorts(cohorts)
        temp_inputs(root, model_path(SEC), model_points=cohorts,
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files
    _release_all(model)
    model.close()


class TestMalformed:
    """Each malformed table and companion, refused as it is read (:func:`malformed`)."""

    @pytest.mark.parametrize("case, edit, message", MALFORMED,
                             ids=[c[0] for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                  edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each table is relabelled off its positions (:func:`malformed`), and each message
        names the rows at fault by the labels the file gives them.
        """
        model, files = malformed
        model.Data.model_point_file = files[case]
        _refused(model.Data.model_point_table,
                 _relabelled(message.format(file=files[case])))

    @pytest.mark.parametrize("case, edit, message", COHORTS_MALFORMED,
                             ids=[c[0] for c in COHORTS_MALFORMED])
    def test_malformed_annuity_cohorts_are_refused_naming_their_lines(
            self, malformed, case, edit, message):
        """``Data.ann_cohorts()`` refuses the companion, naming the fault (D8, T5).

        Each row is an annuity cohort in payment at the valuation instant, ``z`` months
        past its 介護年金支払基準日: whole keys below ``2**53``, a point the table holds,
        one row a ``z``, a point in force, a ``z`` from 1 to ``min(12 (annuity_max - 1),
        duration_mth - waiting months)``, the cohorts a point in force can hold, and a
        share of the count in force from 0 to 1, the point's cohorts summing to its
        annuity ledger or more, within ``Data.state_sum_tol``.  The message names the lines
        at fault, or the point whose cohorts sum below its ledger, by the label the
        relabelled table gives it.
        """
        model, files = malformed
        model.Data.model_point_file = _EXTRACT_TABLE
        model.Data.ann_cohorts_file = files[case]
        expected = message.format(file=files[case], table=_EXTRACT_TABLE,
                                  p9=_extract_label(9))
        _refused(model.Data.ann_cohorts, _relabelled(expected))


def _moved_state(point_id, by):
    """An edit of the table that moves ``point_id``'s active share by ``by``."""
    def edit(table):
        return _set("pols_act_init", [point_id],
                    float(table.at[point_id, "pols_act_init"]) + by)(table)
    return edit


def test_the_state_sum_tolerance_is_a_finite_reference(tmp_path):
    """``Data.state_sum_tol`` holds a point's active and waived shares to 1, and is refused
    not finite.

    The active and the waived shares are every policy in force, so they sum to 1 within the
    tolerance, 1e-10 as shipped: the anchor cell's row at 108, its active share moved by
    half the tolerance, reads, and moved by twice it is refused, naming the point by its
    label.  At infinity the rule would pass whatever the shares sum to, and at NaN or minus
    infinity it would fail every point, so each is refused by name, before the shares are
    summed, by the table and by the companion, whose cohorts' sum it holds too
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).  Setting
    the Reference clears both, so each value is read afresh.
    """
    for by, refused in ((5e-11, False), (2e-10, True)):
        model = _read_extract(tmp_path / f"by{by}", _moved_state(10, by))
        try:
            if refused:
                _refused(model.Data.model_point_table,
                         f"{TABLE}: pols_act_init and care_w_init must sum to 1 within "
                         f"1e-10; they do not at point_id [{_extract_label(10)}]")
            else:
                assert len(model.Data.model_point_table()) == len(_committed())
        finally:
            _release_all(model)
            model.close()
    model = _read_extract(tmp_path / "nonfinite")
    try:
        for tol in (math.nan, math.inf, -math.inf):
            model.Data.state_sum_tol = tol
            for reader in (model.Data.model_point_table, model.Data.ann_cohorts):
                _refused(reader, f"state_sum_tol must be a finite number, not {tol}")
        model.Data.state_sum_tol = 1e-10
        assert len(model.Data.ann_cohorts()) == len(_committed_cohorts())
    finally:
        _release_all(model)
        model.close()


# Each horizon the horizon test sets, as (horizon, what modelx does): None, the committed
# table read; or the refusal's kind, "later" the future point issued past it, "no future"
# the future point at 0, and "negative", "not finite" and "not whole" the horizon itself.
# The compiled refusal test sends each refused horizon the compiled model holds as set
# (_held_compiled), and UNHELD holds each other.
HORIZONS = [(13, None), (12, "later"), (0, "no future"), (-1, "negative"), (12.0, "later"),
            (-1.0, "negative"),
            *[(value, "not finite") for value in (math.nan, math.inf, -math.inf)],
            *[(value, "not whole") for value in (12.5, -0.5)], (13.0, None), (120, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, the shortest horizon that admits it, and is refused at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused.
    Setting the Reference clears the table, so each value is read afresh.  A horizon that
    is not a finite number is refused by name, which every point reads alike: at NaN or
    infinity no point would be refused, and at minus infinity the message's ``int()``
    would raise ``OverflowError`` in its place (JPLIB-SEC-PLAN.md §4, *Decided at the
    reviews of M10, M4 and Term's pool*).  And one that is not a whole number of months is
    refused by name, printed as ``float()`` prints it, before its sign is read: 12.5, which
    the compiled model holds as 12, and -0.5, which it holds as 0 (*Decided at the review
    of M12*; :data:`UNHELD`).  The horizons are :data:`HORIZONS`, which the compiled
    refusal test reads too.
    """
    future = _label(_committed(), "future", 7, -13)
    later = (f"{TABLE}: duration_mth must be -12 or more, a policy issued at most 12 "
             f"months after the valuation date; it is not at point_id [{future}]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id [{future}]")
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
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
                assert len(model.Data.model_point_table()) == len(_committed()), horizon
            else:
                _refused(model.Data.model_point_table, refusals[kind].format(horizon))
    finally:
        _release_all(model)
        model.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    With ``check=False`` the finished process is returned instead, whatever its exit code,
    for a test that expects the runner to fail.
    """
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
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

    The anchor cell at 672, the first month of its terminal age, is moved on to
    ``duration_mth`` 684, the month its cover ends.  That is a rule of the product, not of
    the table: it needs the frame the point's own columns give, read where the frame is
    defined, so the table and its cohorts read, and the point is refused on its first
    projection, rather than projecting nothing.  A loop over the block would meet the point
    only when it reached it, after projecting the points before it, so ``run_sec.py
    --block``, run beside the table, asks every point for its frame first: it fails naming
    the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 1, 672)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 684))
    message = (f"point_id {moved}: duration_mth 684 is at or past the end of cover, policy "
               f"month 684")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        assert len(model.Data.ann_cohorts()) == len(_committed_cohorts())
        _refused(_point(model, moved).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert message in done.stderr.decode(errors="replace")


def _mort_to(sex, last):
    """An edit of the mortality table that carries ``sex``'s rows to age ``last``, each
    added age at the rate of the sex's terminal age, 1."""
    def edit(table):
        rows = table[table["sex"] == sex]
        top = int(rows["age"].max())
        added = [rows.iloc[[-1]].assign(age=a) for a in range(top + 1, last + 1)]
        return pd.concat([table, *added], ignore_index=True)
    return edit


def _mort_until(sex, last):
    """An edit of the mortality table that ends ``sex``'s rows at age ``last``."""
    return lambda table: table[(table["sex"] != sex)
                               | (table["age"] <= last)].reset_index(drop=True)


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the References set, the assumption tables' edits, the point,
# the message, and the frame the point projects at the shipped References, or None).  Data
# reads an age and a number of instalments as LTC_JP_S does, so each reads.
# product-spec.md writes issue ages from 40 to 79 and two to ten instalments, and the
# compiled caches will be sized from the ages, the terminal age and the instalments; the
# terminal age is the mortality table's last age for the sex, an input that lengthens
# cover, so a table carried past omega_age_max, 118, is refused by it (JPLIB-SEC-PLAN.md
# §4, *Decided at the review of M12*).  Each bound is refused just past it here, and
# accepted at it in the edges test; and each bound, moved past a committed twin, refuses
# it, which at the shipped bound projects its frame: the Reference is what refuses it.
# Each bound is refused on every point unless whole, printed as float() prints it; each
# not finite is a case of DOMAINS.  Point 1 is the anchor cell, M60; point 2, F55; point
# 3, M70; point 7, F40 at five instalments; point 8, M79.
NOT_ISSUED = [
    ("an issue age of 39", _set("issue_age", [7], 39), {}, {}, 7,
     "point_id 7: the issue age, 39, is outside issue_age_min to issue_age_max, 40 to 79",
     None),
    ("an issue age of 80", _set("issue_age", [8], 80), {}, {}, 8,
     "point_id 8: the issue age, 80, is outside issue_age_min to issue_age_max, 40 to 79",
     None),
    ("an issue age below a bound raised to 41", None, {"issue_age_min": 41}, {}, 7,
     "point_id 7: the issue age, 40, is outside issue_age_min to issue_age_max, 41 to 79",
     948),
    ("an issue age above a bound lowered to 78", None, {"issue_age_max": 78}, {}, 8,
     "point_id 8: the issue age, 79, is outside issue_age_min to issue_age_max, 40 to 78",
     456),
    ("issue_age_min at 40.5", None, {"issue_age_min": 40.5}, {}, 1,
     "point_id 1: issue_age_min must be a whole number of years, not 40.5", 684),
    ("issue_age_max at 79.5", None, {"issue_age_max": 79.5}, {}, 1,
     "point_id 1: issue_age_max must be a whole number of years, not 79.5", 684),
    ("omega_age_max at 118.5", None, {"omega_age_max": 118.5}, {}, 1,
     "point_id 1: omega_age_max must be a whole number of years, not 118.5", 684),
    ("instalments_min at 2.5", None, {"instalments_min": 2.5}, {}, 1,
     "point_id 1: instalments_min must be a whole number, not 2.5", 684),
    ("instalments_max at 10.5", None, {"instalments_max": 10.5}, {}, 1,
     "point_id 1: instalments_max must be a whole number, not 10.5", 684),
    ("a terminal age above a bound lowered to 117", None, {"omega_age_max": 117}, {}, 2,
     "point_id 2: the terminal age for sex F, 118, the last age mort_table.csv holds for "
     "the sex, is above omega_age_max, 117", 768),
    ("a female terminal age of 119", None, {}, {MORT: _mort_to("F", 119)}, 2,
     "point_id 2: the terminal age for sex F, 119, the last age mort_table.csv holds for "
     "the sex, is above omega_age_max, 118", 768),
    ("a male terminal age below the issue age", None, {}, {MORT: _mort_until("M", 69)}, 3,
     "point_id 3: the terminal age for sex M, 69, is below the issue age, 70", 564),
    ("an annuity_max of 1", _set("annuity_max", [1], 1), {}, {}, 1,
     "point_id 1: annuity_max, 1, is outside instalments_min to instalments_max, 2 to 10",
     None),
    ("an annuity_max of 11", _set("annuity_max", [1], 11), {}, {}, 1,
     "point_id 1: annuity_max, 11, is outside instalments_min to instalments_max, 2 to 10",
     None),
    ("an annuity_max above a bound lowered to 4", None, {"instalments_max": 4}, {}, 7,
     "point_id 7: annuity_max, 5, is outside instalments_min to instalments_max, 2 to 4",
     948),
    ("an annuity_max below a bound raised to 6", None, {"instalments_min": 6}, {}, 7,
     "point_id 7: annuity_max, 5, is outside instalments_min to instalments_max, 6 to 10",
     948),
    # Each bound written as a float, which the compiled model will hold as an int, printed
    # as it will.
    ("an issue age below a bound raised to 41, written as a float", None,
     {"issue_age_min": 41.0}, {}, 7,
     "point_id 7: the issue age, 40, is outside issue_age_min to issue_age_max, 41 to 79",
     948),
    ("an issue age above a bound lowered to 78, written as a float", None,
     {"issue_age_max": 78.0}, {}, 8,
     "point_id 8: the issue age, 79, is outside issue_age_min to issue_age_max, 40 to 78",
     456),
    ("a terminal age above a bound lowered to 117, written as a float", None,
     {"omega_age_max": 117.0}, {}, 2,
     "point_id 2: the terminal age for sex F, 118, the last age mort_table.csv holds for "
     "the sex, is above omega_age_max, 117", 768),
    ("an annuity_max below a bound raised to 6, written as a float", None,
     {"instalments_min": 6.0}, {}, 7,
     "point_id 7: annuity_max, 5, is outside instalments_min to instalments_max, 6 to 10",
     948),
    ("an annuity_max above a bound lowered to 4, written as a float", None,
     {"instalments_max": 4.0}, {}, 7,
     "point_id 7: annuity_max, 5, is outside instalments_min to instalments_max, 2 to 4",
     948),
]


@pytest.mark.parametrize("case, edit, refs, edits, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(
        sec_model, tmp_path, case, edit, refs, edits, point, message, frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.8).

    ``LTC_JP_S`` projects an issue age below 40, which its mortality table lacks, raising
    deep in a lookup, and above 79; a terminal age past the shipped table's, wherever the
    table ends; and any number of instalments, its ledger negative at 1 and its
    termination reading ahead at 0 or below.  The contract does not write them, and the
    compiled model's caches will be sized from the contract: a frame of at most 948 months
    and the horizon, ages to 118 and at most 108 cohorts a point.  So the frame refuses such
    a point, naming it, as it refuses a point past its cover, and every report with it
    (:data:`NOT_ISSUED`): each value just past a bound, each bound moved past a committed
    twin, whose frame at the shipped bound is its cover, and a mortality table carried past
    ``omega_age_max`` or ending below the issue age, on a model read afresh.  A bound off by
    one, or a refusal lost, lets a point through.  The table reads either way.  Every
    Reference is set on a model just read, before its projection computes anything (K7).
    The table is the committed one, edited by its own labels and then labelled otherwise
    than by position (:func:`_read_extract`), so that a refusal naming its point by
    ``idx + 1`` names another and fails.
    """
    model = _read_extract(tmp_path, edit, edits=edits)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, _extract_label(point)).result_cf, _on_extract(message, point))
    finally:
        _release_all(model)
        model.close()
    if frame is not None:
        assert _point(sec_model, point).proj_len() == frame


def _moved_cohort_share(point_id, z, by):
    """An edit of the companion that moves the share of ``point_id``'s cohort ``z`` by
    ``by``."""
    def edit(table):
        hit = (table["point_id"] == point_id) & (table["z"] == z)
        return table.assign(ann_coh_init=table["ann_coh_init"].where(
            ~hit, table["ann_coh_init"] + by))
    return edit


def _without(point_id, z):
    """An edit of the companion that drops the row of ``point_id`` at ``z`` and adds its
    share to the point's ``z = 1``, so that its cohorts still sum to what they did."""
    def edit(table):
        hit = (table["point_id"] == point_id) & (table["z"] == z)
        share = float(table.loc[hit, "ann_coh_init"].iloc[0])
        table = _moved_cohort_share(point_id, 1, share)(table)
        return table[~hit].reset_index(drop=True)
    return edit


def _held_text(held, at, cohorts):
    return (f"ann_cohorts_sec.csv holds {held} cohorts, where a point in force {at} months "
            f"holds one for each z from 1 to {cohorts}, min(12 (annuity_max - 1), "
            f"duration_mth - waiting months)")


# Annuity cohorts that hold other cohorts than their point reads, which Data's rules
# admit, each row a valid cohort and the sums still between the ledgers, refused by
# proj_len(), as (case, the table's edit, the companion's edit, the point, the message): a
# cohort missing inside the window, the last cohort missing, and the point moved later than
# its cohorts.  Point 9 is the anchor cell at 12, its cohorts 1 to 12; point 10 the same at
# 108, its cohorts 1 to 108.
COHORT_COUNTS = [
    ("a cohort missing inside the window", None, _without(9, 5), 9,
     "point_id 9: " + _held_text(11, 12, 12)),
    ("the last cohort missing", None, _without(10, 108), 10,
     "point_id 10: " + _held_text(107, 108, 108)),
    ("a point moved later than its cohorts", _set("duration_mth", [9], 13), None, 9,
     "point_id 9: " + _held_text(12, 13, 13)),
]


@pytest.mark.parametrize("case, edit, cohorts_edit, point, message", COHORT_COUNTS,
                         ids=[c[0] for c in COHORT_COUNTS])
def test_cohorts_that_do_not_hold_their_point_s_window_are_refused_by_proj_len(
        tmp_path, case, edit, cohorts_edit, point, message):
    """``proj_len()`` refuses a point whose companion holds other cohorts than it reads
    (§6.8).

    ``ann_coh_init(z)`` reads each cohort of ``1 .. min(12 (n_A - 1), duration_mth -
    W)`` from the companion, and a cohort the companion lacked would be a ``KeyError``
    deep in a chain, or, were it read as 0, an annuity in payment lost without a word.
    ``Data`` holds each row to a cohort its point can have, once each, and the cohorts'
    sum between the ledgers, but not the rows to every cohort: so the frame counts them,
    by ``Data.ann_cohorts_count``, the count of cohorts from 1 to the point's last that
    ``Data`` admits being every cohort only where it is that many, and refuses the point,
    naming it, the cohorts it holds and the cohorts it reads (:data:`COHORT_COUNTS`), on an
    extract labelled otherwise than by position.  The reader itself refuses it too:
    ``ann_coh_init`` asks the frame before it reads, so a call of it, a cohort the
    companion holds or not, is refused the same, whoever asks, and so is ``ann_count(0)``,
    which opens on the cohorts (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).
    """
    model = _read_extract(tmp_path, edit, cohorts_edit)
    try:
        model.Data.ann_cohorts()
        p = _point(model, _extract_label(point))
        _refused(lambda: p.ann_coh_init(1), _on_extract(message, point))
        _refused(lambda: p.ann_coh_init(5), _on_extract(message, point))
        _refused(lambda: p.ann_count(0), _on_extract(message, point))
        _refused(p.result_cf, _on_extract(message, point))
    finally:
        _release_all(model)
        model.close()


def test_more_cohorts_than_the_window_are_refused_past_data_s_checks():
    """``proj_len()`` refuses a point counted more cohorts than it reads, as it refuses one
    counted fewer, though no companion ``Data`` reads reaches it.

    ``Data`` refuses a ``z`` outside its point's window and a ``z`` held twice
    (:data:`COHORTS_MALFORMED`), so the cohorts it admits are at most the window, and a
    count past it meets ``proj_len()`` only past ``Data``'s checks, which a count set as an
    input value reaches: the anchor cell valued at 12, its twelve cohorts counted thirteen,
    is refused, naming the point, the cohorts it holds and the cohorts it reads.
    """
    model = mx.read_model(model_path(SEC), name=_name("count"))
    try:
        count, key = model.Data.ann_cohorts_count().copy(), _key(model, 9)
        assert count[key] == 12
        count[key] += 1
        model.Data.ann_cohorts_count[()] = count
        _refused(_point(model, 9).proj_len, "point_id 9: " + _held_text(13, 12, 12))
    finally:
        _release_all(model)
        model.close()


# The shipped roll_fwd_tol, the tolerance of check_nesting at a count of one policy or
# less, and its half, the most proj_len() lets an opening ledger pass the one it nests in.
_TOL = 1e-12
_HALF = _TOL / 2.0


def _held(x, toward):
    """The float nearest ``x`` toward ``toward``, ``x`` itself first, that a table the tests
    write gives the models back as itself: pandas' default parser, the models' reader, can
    read no text as some doubles, and the writer then writes the text it reads nearest
    (:func:`jp_sec_support._float_texts`)."""
    while _default_reads(_float_texts([x])) != [x]:
        x = math.nextafter(x, toward)
    return x


def _past(base, half):
    """The first float ``m`` past ``base`` by more than ``half``, ``m - base > half``, as
    ``proj_len()`` writes it."""
    m = base + half
    while m - base > half:
        m = math.nextafter(m, -math.inf)
    while not m - base > half:
        m = math.nextafter(m, math.inf)
    return m


def _below(base, half):
    """The last float ``m`` below ``base`` by more than ``half``, ``base - m > half``, as
    ``proj_len()`` writes it of a ledger nesting in ``m``."""
    m = base - half
    while base - m > half:
        m = math.nextafter(m, math.inf)
    while not base - m > half:
        m = math.nextafter(m, -math.inf)
    return m


# An opening ledger past the one it nests in, which proj_len() refuses where the valuation
# month's excursion is more than half what check_nesting allows, and accepts within it, as
# (case, the table edit, the point, and the outcome: the refusal; or "edge", the point
# projected, the valuation month's slack below 0 by half the tolerance or less, and the
# check closing in every month).  S reaches a ledger a few ulps past the one it nests in
# where two coincide, as the waiver's and the lump sum's do on point 8, whose two thresholds
# are one grade, so the refusal is at half the check's tolerance: refused one float past
# it, accepted at it.  The other half is the rounding's.  Point 21 is point 8 at 43, its
# waived and lump-sum shares one value; point 9 the anchor cell at 12, whose annuity
# ledger, with no termination yet, is its cohorts' sum, and below its lump-sum share, which
# is lowered here past the ledger: Data holds the cohorts' sum against the annuity ledger
# alone, so it reads it, and proj_len() holds the nesting.  Each value is the float the
# table gives back nearest the turn on its side (:func:`_held`).
_W21 = float(_committed().at[21, "care_w_init"])
_L21 = _held(_past(_W21, _HALF), math.inf)
_E21 = _held(math.nextafter(_past(_W21, _HALF), 0.0), 0.0)
_N9 = float(_committed().at[9, "care_n_init"])
_L9 = _held(_below(_N9, _HALF), -math.inf)
_E9 = _held(math.nextafter(_below(_N9, _HALF), math.inf), math.inf)
NESTED = [
    ("a lump-sum share past the waived share by more than half the check",
     _set("care_l_init", [21], _L21), 21,
     f"point_id 21: care_l_init, {_L21!r}, is above care_w_init, {_W21!r}, by more than "
     f"roll_fwd_tol / 2, {_HALF!r}, half what check_nesting allows"),
    ("a lump-sum share past the waived share by half the check",
     _set("care_l_init", [21], _E21), 21, "edge"),
    ("an annuity ledger past the lump-sum share by more than half the check",
     _set("care_l_init", [9], _L9), 9,
     f"point_id 9: care_n_init, {_N9!r}, is above care_l_init, {_L9!r}, by more than "
     f"roll_fwd_tol / 2, {_HALF!r}, half what check_nesting allows"),
    ("an annuity ledger past the lump-sum share by half the check",
     _set("care_l_init", [9], _E9), 9, "edge"),
]


@pytest.mark.parametrize("case, edit, point, outcome", NESTED, ids=[c[0] for c in NESTED])
def test_a_ledger_past_the_one_it_nests_in_by_more_than_its_check_allows_is_refused(
        tmp_path, case, edit, point, outcome):
    """``proj_len()`` refuses an opening ledger past the one it nests in by more than half
    what ``check_nesting`` allows in the valuation month, and accepts one within it (§6.8;
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).

    The lump-sum share nests in the waived share, and the annuity ledger in the lump-sum
    share, ``care_n <= care_l <= care_w``, which ``check_nesting`` holds within
    ``roll_fwd_tol`` times ``max(policy_count(), 1)`` in every month.  ``Data`` reads each
    column alone, and the cohorts' sum against the annuity ledger alone, within its own
    tolerance, so the frame holds the order: past by more than ``roll_fwd_tol / 2``, half
    the check's tolerance, and the frame refuses it, naming the point, the two ledgers and
    the half tolerance; the other half is the rounding a frame adds.  Within it, as a
    ledger S reaches a few ulps past the one it nests in is, the point projects, its slack
    below 0 in the valuation month by no more than half the tolerance, and its check
    closing in every month of the frame (:data:`NESTED`).  Each edge is the float where the
    refusal's comparison turns, on an extract labelled otherwise than by position.
    """
    model = _read_extract(tmp_path, edit)
    try:
        p = _point(model, _extract_label(point))
        assert p.roll_fwd_tol == _TOL
        if outcome == "edge":
            assert len(p.result_cf()) == p.proj_len()
            assert -_HALF * max(p.policy_count(), 1.0) <= p.check_nesting_resid(0) < 0.0
            assert p.check_nesting() is True
        else:
            _refused(p.result_cf, _on_extract(outcome, point))
    finally:
        _release_all(model)
        model.close()


def test_a_rider_s_ledger_inside_the_rider_s_wait_is_refused_by_proj_len(tmp_path):
    """``proj_len()`` refuses the rider's ledger above 0 at a ``duration_mth`` no longer than
    ``dementia_wait_mths``, before the rider covers a diagnosis (§6.8).

    ``Data`` holds the ledger to 0 without the rider and inside the 不担保期間, which the
    table can see, but the rider's own wait is a Reference, which it cannot.  The rider's
    point at 7, a month past the shipped wait of 6, holds the diagnoses of its sixth month:
    with the wait at 7, set on a model just read, the frame refuses it, naming the point,
    the wait and the ledger; at 6 it projects; on an extract labelled otherwise than by
    position.
    """
    point = _label(_committed(), "derived", 6, 7)
    for wait, refused in ((7, True), (6, False), (7.0, True)):
        model = _read_extract(tmp_path / f"wait{wait}{type(wait).__name__}")
        try:
            model.Projection.dementia_wait_mths = wait
            p = _point(model, _extract_label(point))
            dem = float(_committed().at[point, "care_dem_init"])
            assert dem > 0.0
            if refused:
                _refused(p.result_cf, _on_extract(
                    f"point_id {point}: care_dem_init must be 0 at a duration_mth of "
                    f"dementia_wait_mths, 7, or less, before the rider covers a "
                    f"diagnosis; it is {dem!r}", point))
            else:
                assert p.proj_len() == 677 and p.check_nesting()
        finally:
            _release_all(model)
            model.close()


def _finite(ref, value, low=0.0, points="all"):
    """Cases of a Reference whose domain is a finite number, ``low`` or more: ``low`` and
    ``value`` accepted, and the float below ``low``, the int below it, NaN and infinity
    refused."""
    more = {0.0: "0 or more", 1.0: "1 or more"}[low]
    below = math.nextafter(low, -math.inf)
    return [*[(f"{ref} at {case}", {ref: v}, points, "accepted", None)
              for case, v in ((f"{low:g}", low), ("a large value", value))],
            *[(f"{ref} at {case}", {ref: v}, points, "refused",
               f"{ref} must be a finite number, {more}, not {float(v)}")
              for case, v in ((f"the float below {low:g}", below),
                              (f"the int {int(low) - 1}", int(low) - 1),
                              ("NaN", math.nan), ("infinity", math.inf))]]


def _ranged(ref, points="all"):
    """Cases of a Reference whose domain is from 0 to 1: each edge accepted, and the float
    next outside each, the int 2 and NaN refused."""
    return [*[(f"{ref} at {case}", {ref: v}, points, "accepted", None)
              for case, v in (("0", 0.0), ("1", 1.0))],
            *[(f"{ref} at {case}", {ref: v}, points, "refused",
               f"{ref} must be a number from 0 to 1, not {float(v)}")
              for case, v in (("the float below 0", _BELOW), ("the float above 1", _ABOVE),
                              ("the int 2", 2), ("NaN", math.nan))]]


def _whole(ref, what, accepted, refused, points="all"):
    """Cases of a Reference whose domain is a whole number, which every point reads in
    ``proj_len()``: ``accepted`` accepted, and compared on the twin of ``points``, and
    ``refused``, each a value not whole or below the domain, refused on every point."""
    return [*[(f"{ref} at {a}", {ref: a}, points, "accepted", None) for a in accepted],
            *[(f"{ref} at {case}", {ref: v}, "all", "refused",
               f"{ref} must be {what}, not {float(v)}") for case, v in refused]]


# The bounds and the tolerance, which every point reads alike, and the three References
# with a range that some points read: each not finite is refused on every point, by name,
# first (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool* and
# *Decided at the review of M5*).  At NaN a bound bounds nothing, no comparison with NaN
# holding, and at an infinity it bounds nothing or its refusal's int() raises
# OverflowError; the tolerance at infinity passes whatever a check compares, and at NaN or
# minus infinity fails whatever it compares; and each of the three is refused on a point
# that does not read it too, so that a value one point refuses every point refuses,
# whatever else the point is: f_sub65 on a point without the company limb,
# f_sub65_no_limb on one with it, and dementia_share on a point without the rider.  Each
# range is refused on the points that read it, and the three References every point reads
# in a domain of its own, mort_be_factor, care_mort_mult and sel_lapse_ref, are refused
# not finite in its words (:data:`DOMAINS`).
NONFINITE_REFS = {"issue_age_min": "a whole number of years",
                  "issue_age_max": "a whole number of years",
                  "omega_age_max": "a whole number of years",
                  "instalments_min": "a whole number",
                  "instalments_max": "a whole number",
                  "sub65_age": "a whole number of years",
                  "dementia_wait_mths": "a whole number of months, 0 or more",
                  "f_sub65": "a finite number",
                  "f_sub65_no_limb": "a finite number",
                  "dementia_share": "a finite number",
                  "roll_fwd_tol": "a finite number"}
NONFINITE_DOMAINS = [
    (f"{ref} at {case}", {ref: value}, "all", "refused", f"{ref} must be {what}, not {value}")
    for ref, what in NONFINITE_REFS.items()
    for case, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The default run asks each of NONFINITE_DOMAINS at one value, and the full grid at every
# one (J6): the tolerance at infinity, the value that would make each check vacuous.
NONFINITE_CORE = frozenset({"issue_age_min at NaN", "issue_age_max at infinity",
                            "omega_age_max at minus infinity", "instalments_min at NaN",
                            "instalments_max at infinity", "sub65_age at minus infinity",
                            "dementia_wait_mths at NaN", "f_sub65 at infinity",
                            "f_sub65_no_limb at minus infinity", "dementia_share at NaN",
                            "roll_fwd_tol at infinity"})


def _ranges(cases):
    """``cases`` but NaN and infinity: the range of a Reference some points read, which
    :data:`NONFINITE_DOMAINS` refuses not finite on every point, first."""
    return [c for c in cases if not c[0].endswith((" at NaN", " at infinity"))]


# Each Reference's domain at its edges, as (case, the References set, the points that read
# them, what the model does, and its refusal, the point's label put before it):
# "accepted", every such point projected and the twin of the S point that reads it S's in
# every report column; "refused", proj_len() refusing on every such point.  Each is a
# Reference with no table to hold it, which LTC_JP_S reads unchecked: a factor below its
# floor projects a mortality or an incidence no policy can have, a gate or a share past
# its range an incidence past the one it scales, and a NaN or an infinity reaching a min
# or a max written with its bound second is carried on, or bounds nothing.  The float
# next outside each edge and NaN are refused, and, where the domain has no upper edge,
# infinity.  A Reference written as an int, which the compiled model will hold as a float,
# is refused in the same words.  "all" reads every point, and is refused first, before the
# frame asks whether the contract issues the point; "limb" the points with the company
# limb, "no_limb" those without it, and "rider" the points with the 認知症一時金特約.  The
# domains are chosen where S has none: mort_be_factor 0 or more, where below 0 a mortality
# is negative; care_mort_mult 1 or more, where below 1 the incidence identity's second term
# turns negative; and sel_lapse_ref a share of the issued cohort, from 0 to 1.  A large
# care_mort_mult is 10, where on the shipped tables the monthly entry rate peaks at 0.51
# in both models, so that the twin is S's: at 20 S's peaks at 1.07, past 1, where this
# model's cap binds (test_the_monthly_entry_rate_is_capped_at_1).  dementia_wait_mths is
# refused on every point, which proj_len() asks it of, and compared on the rider's twin,
# which reads it.
DOMAINS = [
    *_finite("mort_be_factor", 1e9), *_finite("care_mort_mult", 10.0, low=1.0),
    *_ranges(_ranged("f_sub65", "limb")), *_ranges(_ranged("f_sub65_no_limb", "no_limb")),
    *_ranged("sel_lapse_ref"), *_ranges(_ranged("dementia_share", "rider")),
    *_whole("sub65_age", "a whole number of years", (0, 65, 120.0),
            (("a fraction", 64.5),)),
    *_whole("dementia_wait_mths", "a whole number of months, 0 or more", (0, 6.0),
            (("the int -1", -1), ("a fraction", 6.5)), "rider"),
    *NONFINITE_DOMAINS,
]

# The S point whose twin each domain's accepted case is compared on: the shortest frame
# that reads the Reference in a month, the oldest point's 456 months for those every point
# reads, the anchor cell's 684 for the gate below 65 with the company limb, which the
# oldest point, issued at 79, never reaches, the point without the limb's 864, and the
# rider's point's 684, which reads the rider's wait too.
DOMAIN_TWIN = {"all": 8, "limb": 1, "no_limb": 4, "rider": 6}

# The accepted case the default run compares with S: the gate below 65 at 1, on the anchor
# cell's twin, which reads it with the company limb.  Every other accepted edge is compared
# on the full grid (J6), but mort_be_factor's at 0, which the lives' test at the frame's end
# projects in both models by default (LEFT_AT_END).
DOMAIN_CORE = frozenset({"f_sub65 at 1"})


def _domain_params():
    """:data:`DOMAINS` as parametrized cases: by default every refused one but those of
    :data:`NONFINITE_DOMAINS` that :data:`NONFINITE_CORE` leaves to the full grid, and the
    accepted ones of :data:`DOMAIN_CORE`, and every other case on the full grid.

    A refused case reads a model and asks each point that reads the Reference for its
    frame, which costs about a second; an accepted one projects a twin in both models,
    which costs more, so the default run compares one edge on a twin with S, and
    ``JPLIB_SEC_FULL=1`` asks every value of every Reference (JPLIB-SEC-PLAN.md J6).
    """
    assert DOMAIN_CORE <= {case[0] for case in DOMAINS if case[3] == "accepted"}
    nonfinite = {case[0] for case in NONFINITE_DOMAINS}
    assert NONFINITE_CORE <= nonfinite

    def core(case):
        if case[0] in nonfinite:
            return case[0] in NONFINITE_CORE
        if case[3] == "accepted":
            return case[0] in DOMAIN_CORE
        return True

    return [pytest.param(*case, id=case[0], marks=() if core(case) else FULL_ONLY)
            for case in DOMAINS]


def _reading(table, reads):
    """The labels of ``table`` whose module reads a Reference of :data:`DOMAINS`."""
    if reads == "all":
        return list(table.index)
    if reads == "limb":
        return [p for p in table.index if bool(table.at[p, "company_limb"])]
    if reads == "no_limb":
        return [p for p in table.index if not bool(table.at[p, "company_limb"])]
    return [p for p in table.index if bool(table.at[p, "dementia_rider"])]


# The four checks, each with its residual.
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid"),
          ("check_nesting", "check_nesting_resid"),
          ("check_ann_ledger", "check_ann_ledger_resid"),
          ("check_net_cf", "check_net_cf_resid"))

# The committed points on which each of HELD_NONFINITE's References, not finite, changes no
# number, every check True: the points whose frames the value reaches no month of.
HELD_UNCHANGED = {"inflation_rate": (13,)}

# The References every point reads that no point refuses not finite, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): the
# three expenses and the two commission rates reach the cash flow statement in every month
# of cover that incurs them, the acquisition expense and the initial commission times a
# count issued of 0 on a point in force, so that its residual is NaN, NaN itself or
# inf - inf, and check_net_cf fails; the inflation reaches no month before the valuation
# date's first anniversary, NaN or an infinity to the power 0 being 1, so the point whose
# frame ends before it, 13, the anchor cell in its terminal age, changes no number, and
# every other fails check_net_cf (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4
# and Term's pool*).  The default run asks the inflation at NaN, the one case that leaves a
# point's numbers as they are beside the points it fails, and the full grid every Reference
# at NaN and at both infinities (J6, one case of the kind by default, as M10 keeps it).
HELD_CORE = "inflation_rate at NaN"
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, HELD_UNCHANGED.get(ref, ()))
    for ref in ("expense_acq", "expense_maint", "expense_claim", "inflation_rate",
                "comm_init_rate", "comm_renewal_rate")
    for name, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]


def _same_report(a, b):
    """Whether two reports hold the same numbers, NaN for NaN, under the same labels."""
    return (list(a.columns) == list(b.columns) and a.index.equals(b.index)
            and np.array_equal(a.to_numpy(dtype=float), b.to_numpy(dtype=float),
                               equal_nan=True))


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*case, id=case[0], marks=() if case[0] == HELD_CORE else FULL_ONLY)
     for case in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        sec_model, case, ref, value, unchanged):
    """Each value of a Reference every point reads that no point refuses fails a check, or
    changes no number, on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the
    reviews of M10, M4 and Term's pool*).

    A Reference every point reads is held alike on every point: where any point refuses a
    value every point refuses it, and a value no point refuses must show where it reaches a
    number.  One model is read for each value of :data:`HELD_NONFINITE`, the Reference set
    before it computes anything; on each committed point ``check_net_cf`` is the bool
    False, or else every check is True and every report, ``result_cf`` and
    ``result_pols``, is the shipped model's, NaN for NaN: on the points
    :data:`HELD_NONFINITE` names and no other.  So a value read silently as a number on a
    point, a check made vacuous, or a refusal of it on some points alone fails here.  The
    default run asks the inflation at NaN (:data:`HELD_CORE`), and the full grid every
    Reference at NaN and at both infinities.
    """
    model = mx.read_model(model_path(SEC), name=_name("held"))
    left = []
    try:
        setattr(model.Projection, ref, value)
        for key, label in zip(point_keys(model), _committed().index):
            p = projection(model, key)
            if p.check_net_cf() is False:
                _release(model, key)
                continue
            assert all(p.cells[check]() is True for check, _ in CHECKS), (case, label)
            q = projection(sec_model, key)
            for report in REPORTS:
                assert _same_report(q.cells[report](), p.cells[report]()), (case, label,
                                                                            report)
            left.append(label)
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert left == list(unchanged), (case, left)


@pytest.fixture(scope="class")
def extract_folder(tmp_path_factory):
    """A copy of the product directory whose SEC table and cohorts are the committed ones
    labelled :data:`EXTRACT_LABELS`, which each case that needs no other edit reads
    afresh, closing the model it reads.  Scoped to :class:`TestOnTheExtract`, which holds
    the tests that read it."""
    root = tmp_path_factory.mktemp("extract")
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    return _sec_inputs(root, _committed().rename(index=labels),
                       _relabel_cohorts(_committed_cohorts()))


class TestOnTheExtract:
    """The tests that read the committed table labelled as an extract
    (:func:`extract_folder`): a Reference outside its domain."""

    @pytest.mark.parametrize("case, refs, reads, outcome, message", _domain_params())
    def test_a_reference_outside_its_domain_is_refused(self, extract_folder, case, refs,
                                                       reads, outcome, message):
        """A Reference outside its domain is refused on the points that read it, and inside
        it every such point projects (§6.8, T5).

        Each is set in both models as each is read, before either computes anything, the
        form that runs compiled unchanged (K7).  Outside the domain the frame refuses every
        point that reads the Reference, naming the point and the Reference, the float next
        outside either edge, NaN and, where the domain has no upper edge, infinity among
        them, each written as an int too, which the compiled model holds as a float
        (:data:`DOMAINS`); a bound or the tolerance not finite is refused on every point,
        which every point reads, and so is each Reference a kind of point never reads, not
        finite; and a point the range does not reach, without the module, projects
        whatever the Reference is.  A value refused on every point is refused first, on
        every point, whatever else the point is (JPLIB-SEC-PLAN.md §4, *Decided at the
        review of M5*): the case is read with ``issue_age_min`` at 80, or ``issue_age_max``
        at 39 where it sets ``issue_age_min``, so that the frame would otherwise refuse
        every point as one the contract does not issue.  Inside it, at each edge, no such
        point is refused, and the twin of S's point that reads it, the shortest such frame
        (:data:`DOMAIN_TWIN`), is S's in every column of ``result_cf`` and
        ``result_pols``, frames ending together: the Reference reaches the cells it should,
        in both models alike.  The SEC table is labelled otherwise than by position
        (:func:`extract_folder`), so that a refusal naming its point by ``idx + 1`` names
        another and fails.
        """
        sec = mx.read_model(extract_folder, name=_name("domain"))
        s = (mx.read_model(model_path(TWIN), name=_name("domain_s"))
             if outcome == "accepted" else None)
        first = {}
        if outcome == "refused" and reads == "all":
            first = ({"issue_age_max": 39} if "issue_age_min" in refs
                     else {"issue_age_min": 80})
        try:
            for model in (sec, s):
                for ref, value in (refs.items() if model is not None else ()):
                    setattr(model.Projection, ref, value)
            for ref, value in first.items():
                setattr(sec.Projection, ref, value)
            table = sec.Data.model_point_table()
            points = _reading(table, reads)
            others = [p for p in table.index if p not in points]
            assert points
            if outcome == "refused":
                for label in points:
                    _refused(_point(sec, label).result_cf, f"point_id {label}: {message}")
            else:
                for label in points:
                    assert _point(sec, label).proj_len() > 0, label
                twin = DOMAIN_TWIN[reads]
                mine, theirs = _point(sec, _extract_label(twin)), _point(s, twin)
                for report in REPORTS:
                    assert frame_mismatches(theirs.cells[report](), mine.cells[report](),
                                            atol=0.0) == [], (case, report)
            if others:
                assert _point(sec, others[0]).proj_len() > 0
        finally:
            _release_all(sec)
            sec.close()
            if s is not None:
                _release_all(s)
                s.close()


def test_no_frame_outruns_the_contract_s_longest_cover(tmp_path):
    """No frame runs past age ``omega_age_max + 1`` (§6.8, the C step's caches).

    A frame ends at its sex's terminal age plus one, the mortality table's last age for the
    sex, which ``proj_len()`` holds to ``omega_age_max``, 118; from an issue age of
    ``issue_age_min``, 40, it is 948 months at the most, the contract's longest cover, from
    which the C step sizes the ``t`` cache with the horizon.  So the female point issued at
    40 has a frame of 948 months, and so does a male point issued at 40 on a mortality table
    whose male rows are carried to 118, and no further (:data:`NOT_ISSUED`).
    """
    committed = _committed()
    female, male = _label(committed, "twin", 7, 0), _label(committed, "twin", 4, 0)
    model = _read_edited(tmp_path, _set("issue_age", [male], YOUNGEST),
                         edits={MORT: _mort_to("M", 118)})
    try:
        assert _point(model, female).proj_len() == 948
        assert list(model.Data.mort_age_last()) == [118, 118]
        assert _point(model, male).proj_len() == 948
    finally:
        _release_all(model)
        model.close()


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, and a cohort's share of 0 with it, a
    point whose lives have all left; ``108.0`` is a whole number of months, read back as
    the int the policy clock counts in; a policy issued 120 months after the valuation
    date, the shipped ``future_horizon_mth``, is the last one the table admits.  Flags
    written 0 and 1 throughout their columns read as True and False do.  The simplified-
    underwriting point at 13, a month past its 不担保期間, holds care shares and a cohort,
    which a month earlier it may not (:data:`MALFORMED`); the selective-lapse point at 43
    holds its waived and lump-sum shares at one value, and the anchor cell at 12 its annuity
    ledger at its cohorts' sum, each ledger at the one it nests in.  And each bound of the
    contract at its edge has its frame: an issue age of 40 and of 79, and two and ten
    instalments.  The rider's point at 240 and the simplified-underwriting point at 60,
    which between them hold every flag True, project with their flags written as 0 and 1
    what the committed table projects, exactly: every other cell is written as the file's
    own text (:func:`_committed_text`).
    """
    committed = _committed()
    zero = _label(committed, "derived", 1, 672)
    future = _label(committed, "future", 7, -13)
    rider = _label(committed, "derived", 6, 240)
    waiting = _label(committed, "derived", 7, 60)
    flags = ("company_limb", "dementia_rider", "waiting_1y")
    table = _committed_text()
    table = _set("policy_count", [zero], "0")(table)
    table = _set("cohort_frac_init", [zero], "0")(table)
    table = table.assign(duration_mth=[repr(float(v)) for v in table["duration_mth"]])
    table = _set("duration_mth", [future], "-120.0")(table)
    table = table.assign(**{f: table[f].map({"True": "1", "False": "0"}) for f in flags})
    table = _set("annuity_max", [1], "2")(table)
    folder = _sec_inputs(tmp_path, table, _committed_cohorts_text())
    model = mx.read_model(folder, name=_name("edges"))
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        assert all(read[f].dtype == "int64" for f in flags)
        df = _point(model, zero).result_cf()
        assert len(df) == 12 and (df == 0.0).all().all()
        p = _point(model, _label(committed, "derived", 1, 108))
        assert p.duration_mth(0) == 108 and type(p.duration_mth(0)) is int
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 1068, 1.0)
        edge = _point(model, _label(committed, "derived", 7, 13))
        assert edge.waiting_mths() == 12 and edge.duration_mth_init() == 13
        assert edge.care_w_init() > 0.0 and edge.ann_coh_init(1) > 0.0
        assert edge.check_nesting() is True
        shared = _point(model, _label(committed, "derived", 8, 43))
        assert shared.care_w_init() == shared.care_l_init() > 0.0
        nine = _point(model, _label(committed, "derived", 1, 12))
        assert nine.care_n_init() == pytest.approx(_cohorts_at_entry(nine), rel=1e-15)
        for point, months in ((7, 948), (8, 456), (1, 684), (2, 768)):
            assert _point(model, point).proj_len() == months, point
        assert _point(model, 1).annuity_max() == 2
        assert all(bool(read.at[label, f]) for label, f in
                   ((rider, "dementia_rider"), (rider, "company_limb"),
                    (waiting, "waiting_1y")))
        for point in (rider, waiting):
            assert frame_mismatches(_point(sec_model, point).result_cf(),
                                    _point(model, point).result_cf(),
                                    rtol=0, atol=0) == [], point
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# T5 -- the assumption tables
#
# Each case is the shipped tables with one fault, read from a copy, refused by its Data cell
# alone, naming the file, the column and its lines, the header line 1, and through a
# projection of the first point that reads the table.  The lines are the shipped files':
# mort_table.csv holds M at ages 40 to 116 on lines 2 to 78, then F at 40 to 118 on lines 79
# to 157, so M's age a is on line a - 38 and F's on line a + 39; lapse_table.csv policy
# years 1 to 21 on lines 2 to 22; prevalence_table.csv prev_ceil, prev_beta and prev_x_mid
# on lines 2 to 4, then the four anchors on lines 5 to 8; and grade_share_table.csv
# support1, support2 and care1 to care3 on lines 2 to 6.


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


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
VALUE = f"{PREV}: value must be a finite number; it is not on line "
SHARE_GE = f"{GRADES}: share_ge must be a number from 0 to 1; it is not on line "


def _ages_apart(*faults, first=40):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each age below 0 and each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from {first}, the table's first, to "
            f"its own last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap or a "
         f"repeat; ")

# The shipped share of 要介護1 and above, and the first float above it the table gives
# back: care2's share raised to it rises up the scale by the least it can.
_CARE1 = float(pd.read_csv(model_path(SEC).parent / GRADES, index_col="grade")
               .at["care1", "share_ge"])
_RISEN = _held(math.nextafter(_CARE1, 1.0), 1.0)

# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message).  Every table is read by every
# point, so a projection of the anchor cell meets each.  A value no point reads is refused
# too: the prevalence anchors, carried for provenance, which no formula reads.  Each range
# is held one float past its edge, which the next test accepts at it
# (test_each_range_data_holds_is_read_at_its_edge).
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[12]"),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 45)),
     "mort_age_first", RATE + "[7]"),
    ("an infinite mortality rate", MORT,
     _written("mort_rate", float("inf"), _mort("F", 118)), "mort_age_first",
     RATE + "[157]"),
    ("a negative mortality rate", MORT, _written("mort_rate", _BELOW, _mort("F", 50)),
     "mort_age_first", RATE + "[89]"),
    ("a mortality rate past 1", MORT, _written("mort_rate", _ABOVE, _mort("M", 60)),
     "mort_age_first", RATE + "[22]"),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("F", 40)),
        _written("mort_rate", float("nan"), _mort("M", 40))),
     "mort_age_first", RATE + "[2, 79]"),
    ("an age not whole", MORT, _written("age", 45.5, _mort("M", 45)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [7]"),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 40)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [79]"),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 45)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [7]"),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end: the age it left, and
    # the ages between the sex's terminal age and it.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 60)),
     "mort_age_first", _ages_apart("no line holds sex M, age 60",
                                   "no line holds sex M, ages 117 to 999999999999999")),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 40)), "mort_age_first",
     _ages_apart("age -1, below 0, is on lines [2]", "no line holds sex M, age 40")),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 41)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [80]"),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50")),
    ("two ages missing", MORT, _dropped(lambda t: (t["sex"] == "F") & t["age"].isin([70, 71])),
     "mort_age_first", _ages_apart("no line holds sex F, ages 70 to 71")),
    ("an age twice", MORT, _repeated(_mort("F", 60)), "mort_age_first",
     _ages_apart("sex F, age 60 repeats on lines [99, 158]")),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F")),
    ("a sex starting later", MORT, _dropped(_mort("F", 40)), "mort_age_first",
     _ages_apart("no line holds sex F, age 40")),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]"),
    ("a lapse rate past 1", LAPSE,
     _written("lapse_rate", _ABOVE, _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]"),
    ("a negative lapse rate", LAPSE,
     _written("lapse_rate", _BELOW, _key_is("policy_year", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]"),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _key_is("policy_year", 21)),
     "lapse_last_year", LAPSE_RATE + "[22]"),
    ("a policy year not whole", LAPSE, _written("policy_year", 2.5,
                                                _key_is("policy_year", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]"),
    ("a policy year of 2**53", LAPSE, _written("policy_year", 2.0 ** 53,
                                               _key_is("policy_year", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be below 2**53 in size; it is not on line [3]"),
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 3)), "lapse_last_year",
     YEARS + "no line holds policy_year 3"),
    ("two policy years missing", LAPSE,
     _dropped(lambda t: t["policy_year"].isin([3, 4])), "lapse_last_year",
     YEARS + "no line holds policy years 3 to 4"),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 4)), "lapse_last_year",
     YEARS + "policy_year 4 repeats on lines [5, 23]"),
    ("no policy year 1", LAPSE, _dropped(_key_is("policy_year", 1)), "lapse_last_year",
     YEARS + "no line holds policy_year 1"),
    ("a policy year below 1", LAPSE, _written("policy_year", 0, _key_is("policy_year", 1)),
     "lapse_last_year",
     YEARS + "policy_year 0, below 1, is on lines [2]; no line holds policy_year 1"),
    ("a parameter twice", PREV, _repeated(_key_is("param", "prev_beta")),
     "prevalence_params",
     f"{PREV}: each param must have one row; param prev_beta is on lines [3, 9]"),
    ("a parameter missing", PREV, _dropped(_key_is("param", "prev_x_mid")),
     "prevalence_params", f"{PREV}: no line holds param prev_x_mid"),
    ("a blank ceiling", PREV, _written("value", float("nan"), _key_is("param", "prev_ceil")),
     "prevalence_params", VALUE + "[2]"),
    ("an infinite midpoint", PREV,
     _written("value", float("inf"), _key_is("param", "prev_x_mid")),
     "prevalence_params", VALUE + "[4]"),
    ("a text anchor no formula reads", PREV,
     _written("value", "many", _key_is("param", "prev_rate_low")),
     "prevalence_params", VALUE + "[6]"),
    ("a ceiling past 1", PREV, _written("value", _ABOVE, _key_is("param", "prev_ceil")),
     "prevalence_params",
     f"{PREV}: prev_ceil must be a number above 0 and no more than 1; it is not on line "
     f"[2]"),
    ("a ceiling of 0", PREV, _written("value", 0.0, _key_is("param", "prev_ceil")),
     "prevalence_params",
     f"{PREV}: prev_ceil must be a number above 0 and no more than 1; it is not on line "
     f"[2]"),
    ("a negative slope", PREV, _written("value", _BELOW, _key_is("param", "prev_beta")),
     "prevalence_params",
     f"{PREV}: prev_beta must be a number, 0 or more; it is not on line [3]"),
    ("a grade off the scale", GRADES, _written("grade", "care6", _key_is("grade", "care2")),
     "grade_shares",
     f"{GRADES}: grade must be a grade of the certification scale, {SCALE}; it is not on "
     f"line [5]"),
    ("a grade twice", GRADES, _repeated(_key_is("grade", "care1")), "grade_shares",
     f"{GRADES}: each grade must have one row; grade care1 is on lines [4, 7]"),
    ("a blank share", GRADES, _written("share_ge", float("nan"), _key_is("grade", "care3")),
     "grade_shares", SHARE_GE + "[6]"),
    ("a share past 1", GRADES, _written("share_ge", _ABOVE, _key_is("grade", "support2")),
     "grade_shares", SHARE_GE + "[3]"),
    ("a negative share", GRADES, _written("share_ge", _BELOW, _key_is("grade", "care3")),
     "grade_shares", SHARE_GE + "[6]"),
    ("a share rising up the scale", GRADES,
     _written("share_ge", _RISEN, _key_is("grade", "care2")), "grade_shares",
     f"{GRADES}: share_ge must not rise up the certification scale; it does on line [5]"),
]


@pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(
        tmp_path, case, file, edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``LTC_JP_S`` reads a blank mortality rate as NaN, which its cap would keep and every
    flow carry, and an infinite one, which the cap reads as certain death; a key that is
    not whole, gapped or repeated as a ``KeyError`` only where a projection reaches it, or
    as a wrong row; a lapse rate past 1 as a complex monthly rate a month later; a
    prevalence ceiling past 1 as a negative incidence; and a grade share rising up the
    scale as ledgers out of their order.  Here the cell the projection asks first refuses
    each, naming the file, the column and its lines (:data:`UNREADABLE`), and so does a
    projection of the anchor cell, which reads every table, the grade table as the model
    point table is read, which checks each point's grades against it.
    """
    folder = _sec_inputs(tmp_path, _committed(), edits={file: edit})
    model = mx.read_model(folder, name=_name("edited"))
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, 1).result_cf(), message)
    finally:
        _release_all(model)
        model.close()


def _turn(ok, x, toward):
    """The last float at which ``ok`` holds, going from about ``x`` toward ``toward``: back
    from ``x`` while ``ok`` fails, then on while the float past holds."""
    while not ok(x):
        x = math.nextafter(x, -toward)
    while ok(math.nextafter(x, toward)):
        x = math.nextafter(x, toward)
    return x


# A tolerance the active and the waived shares' sum reaches, 2**-33.  Near 1, the sum less
# 1 is a multiple of 2**-53, and the shipped tolerance, 1e-10, is an odd multiple of
# 2**-86, so no two shares sum to 1 and 1e-10 exactly: the rule is held at its tolerance
# exactly at this one.
_SUM_REACHED = 2.0 ** -33


def _sum_edge(w, tol):
    """The active share beside a waived share ``w`` at the last float whose sum ``Data``
    reads within ``tol`` of 1, and the first past it, each held (:func:`_held`)."""
    edge = _turn(lambda a: abs((a + w) - 1.0) <= tol, (1.0 + tol) - w, math.inf)
    return _held(edge, -math.inf), _held(math.nextafter(edge, 2.0), math.inf)


def test_each_range_data_holds_is_read_at_its_edge(tmp_path):
    """Every range ``Data`` holds is read at its edge, and each sum refused one float past
    it (T5; M13's review, finding 3).

    A rule off at an edge, ``<`` for ``<=``, refuses a value its range admits, so each range
    is held at its edge as well as one float past it, which :data:`MALFORMED`,
    :data:`COHORTS_MALFORMED` and :data:`UNREADABLE` refuse.  On one copy of the product
    directory, the model point table holds each amount, the MCI fraction and the premium at
    0, a recovery rate of 1, an active share of 0 beside a waived share of 1, the lump-sum
    share and the annuity ledger at 1, the rider's ledger at 1, a lapse ratio of 1 beside a
    cohort's share of 0, and two sums at their edges: an active and a waived share at the
    last float within ``state_sum_tol`` of 1, and an annuity ledger at its cohorts' sum and
    ``state_sum_tol``, as ``Data`` sums them; the companion a cohort's share of 1; and the
    assumption tables a mortality rate of 0, lapse rates of 0 and of 1, a prevalence ceiling
    of 1 and a slope of 0, the top grade's share 0 and two grades' shares equal.  Each
    reader reads it and gives each edge back as written, and a ceiling at the least float
    above 0, its open edge, read from a file of its own.  Then each sum one float past its
    edge is refused, naming its point.  No two shares sum to 1 and the shipped tolerance
    exactly, so the shares are read again at :data:`_SUM_REACHED`, which their sum reaches:
    at it, and refused one float past.  Each value is the float the table gives back
    nearest the turn on its side (:func:`_held`).
    """
    committed, cohorts = _committed(), _committed_cohorts()
    w10 = float(committed.at[10, "care_w_init"])
    act_at, act_past = _sum_edge(w10, _SUM_TOL)
    reach_at, reach_past = _sum_edge(w10, _SUM_REACHED)
    assert abs((reach_at + w10) - 1.0) == _SUM_REACHED
    held9 = float(cohorts["ann_coh_init"].groupby(cohorts["point_id"]).sum()[9])
    edge = _turn(lambda n: n <= held9 + _SUM_TOL, held9 + _SUM_TOL, math.inf)
    ledger_at, ledger_past = (_held(edge, -math.inf),
                              _held(math.nextafter(edge, 2.0), math.inf))
    z11 = int(cohorts.loc[cohorts["point_id"] == 11, "z"].iloc[0])
    at_edges = {(2, "lump_amount"): 0.0, (2, "annuity_amount"): 0.0, (2, "premium"): 0.0,
                (6, "dementia_amount"): 0.0, (6, "mci_fraction"): 0.0,
                (16, "rec_rate"): 1.0, (11, "pols_act_init"): 0.0,
                (11, "care_w_init"): 1.0, (11, "care_l_init"): 1.0,
                (11, "care_n_init"): 1.0, (18, "care_dem_init"): 1.0,
                (12, "lapse_cum_init"): 1.0, (12, "cohort_frac_init"): 0.0,
                (10, "pols_act_init"): act_at, (9, "care_n_init"): ledger_at}
    table = _then(*[_set(c, [p], v) for (p, c), v in at_edges.items()])(committed)
    least = _held(math.nextafter(0.0, 1.0), 1.0)
    prev = pd.read_csv(model_path(SEC).parent / PREV)
    for file, frame in (
            ("sum_past_sec.csv", _set("pols_act_init", [10], act_past)(table)),
            ("sum_reached_sec.csv", _set("pols_act_init", [10], reach_at)(table)),
            ("sum_reached_past_sec.csv", _set("pols_act_init", [10], reach_past)(table)),
            ("ledger_past_sec.csv", _set("care_n_init", [9], ledger_past)(table)),
            ("least_ceiling.csv",
             _written("value", least, _key_is("param", "prev_ceil"))(prev))):
        temp_inputs(tmp_path, model_path(SEC), model_points=frame, model_point_file=file)
    edits = {
        MORT: _written("mort_rate", 0.0, _mort("M", 40)),
        LAPSE: _then(_written("lapse_rate", 0.0, _key_is("policy_year", 1)),
                     _written("lapse_rate", 1.0, _key_is("policy_year", 2))),
        PREV: _then(_written("value", 1.0, _key_is("param", "prev_ceil")),
                    _written("value", 0.0, _key_is("param", "prev_beta"))),
        GRADES: _then(_written("share_ge", 0.0, _key_is("grade", "care3")),
                      _written("share_ge", _CARE1, _key_is("grade", "care2"))),
    }
    folder = _sec_inputs(tmp_path, table,
                         _cohort_cell(11, z11, "ann_coh_init", 1.0)(cohorts), edits)
    model = mx.read_model(folder, name=_name("ranges"))
    try:
        read = model.Data.model_point_table()
        assert {key: read.at[key] for key in at_edges} == at_edges
        assert model.Data.ann_cohorts().at[(11, z11), "ann_coh_init"] == 1.0
        assert model.Data.mort_age_first() == 40
        assert model.Data.mort_table().at[("M", 40), "mort_rate"] == 0.0
        assert model.Data.lapse_last_year() == 21
        assert list(model.Data.lapse_table()["lapse_rate"][[1, 2]]) == [0.0, 1.0]
        params = model.Data.prevalence_params()["value"]
        assert (params["prev_ceil"], params["prev_beta"]) == (1.0, 0.0)
        shares = model.Data.grade_shares()["share_ge"]
        assert (shares["care3"], shares["care2"], shares["care1"]) == (0.0, _CARE1, _CARE1)
        model.Data.prevalence_file = "least_ceiling.csv"
        assert model.Data.prevalence_params().at["prev_ceil", "value"] == least > 0.0
        model.Data.model_point_file = "sum_past_sec.csv"
        _refused(model.Data.model_point_table,
                 "sum_past_sec.csv: pols_act_init and care_w_init must sum to 1 within "
                 "1e-10; they do not at point_id [10]")
        model.Data.model_point_file = "ledger_past_sec.csv"
        assert len(model.Data.model_point_table()) == len(committed)
        _refused(model.Data.ann_cohorts,
                 f"{COHORTS}: a point's ann_coh_init must sum to care_n_init or more, "
                 f"within 1e-10; they do not at point_id [9]")
        model.Data.state_sum_tol = _SUM_REACHED
        model.Data.model_point_file = "sum_reached_sec.csv"
        assert model.Data.model_point_table().at[10, "pols_act_init"] == reach_at
        model.Data.model_point_file = "sum_reached_past_sec.csv"
        _refused(model.Data.model_point_table,
                 "sum_reached_past_sec.csv: pols_act_init and care_w_init must sum to 1 "
                 "within 1.1641532182693481e-10; they do not at point_id [10]")
    finally:
        _release_all(model)
        model.close()


def test_a_read_below_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read below the first age of the mortality table is refused by the one cell that
    reads it, naming the point and the age, on an extract, so that the point is named by
    its label.

    ``LTC_JP_S``'s lookup raises ``KeyError``, naming no point.  The table is cut to start
    at 41, so that the point issued at 40, the simplified-underwriting twin, has no rate at
    its first attained age; every other point, issued older, reads on.  Above the table
    no read is made: the frame ends at the sex's terminal age, the table's last.  The
    reader, ``mort_rate_base``, is asked first, and then the report.
    """
    youngest, anchor = _extract_label(7), _extract_label(1)
    model = _read_extract(tmp_path, edits={MORT: _dropped(lambda t: t["age"] < 41)})
    try:
        message = f"point_id {youngest}: mort_table.csv has no rate at attained age 40"
        p = _point(model, youngest)
        _refused(lambda: p.mort_rate_base(0), message)
        _refused(p.result_cf, message)
        assert len(_point(model, anchor).result_cf()) == 684
    finally:
        _release_all(model)
        model.close()


# The committed rows the float-key test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the point without the limb issued at 45, on the male
# table, whose frame runs past the lapse table's last year; the anchor cell with its
# window full, its 108 cohorts' keys read as floats; and the point issued at 40, 13 months
# on, its duration a negative float, whose frame reads the first row of the female table
# and the last.  Every other row runs on the full grid (J6).
FLOAT_ROWS = (("twin", 4, 0), ("derived", 1, 108), ("future", 7, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_ltc_jp_s_reads_it(sec_model, tmp_path, grid):
    """A key written ``40.0`` is the key 40, in every table and in every extent.

    ``LTC_JP_S``'s lookups match a float key to the int the projection asks, and read the
    issue age and the instalments with ``int``, so a table written by a tool that writes
    every number with a decimal point reads the same.  Each assumption table's keys, the
    model point table's whole columns and the companion's keys are written as floats, and
    the rows of :data:`FLOAT_ROWS`, which between them read every table at its first and
    last keys read, project what the committed tables project, exactly, and with
    ``JPLIB_SEC_FULL=1`` every other row: the model point table's and the companion's
    other cells are written as the files' own text (:func:`_committed_text`).
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    def floats(table, *columns):
        return table.assign(**{c: [repr(float(v)) for v in table[c]] for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year")}
    folder = _sec_inputs(tmp_path,
                         floats(_committed_text(), "duration_mth", "issue_age", "annuity_max"),
                         floats(_committed_cohorts_text(), "point_id", "z"), edits)
    model = mx.read_model(folder, name=_name("floats"))
    try:
        for point_id in _rows_of(_committed(), FLOAT_ROWS, grid):
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        _release_all(model)
        model.close()


# The cells that read an assumption table, the order test's: the mortality, the lapse year,
# the prevalence and its slope, and each grade's entry rate.
TABLE_CELLS = ("mort_rate", "lapse_rate", "prev_rate", "prev_slope", "inc_rate_w",
               "inc_rate_l", "inc_rate_n")


# The rows in force whose cohorts the order test reads by default, as (row_kind, S point,
# source_mth): the anchor cell with its window full, its 108 cohorts; the
# simplified-underwriting point at 60, its 48, the first terminating at t = 0; and the
# oldest point at 120, its 108 on a waiver and a lump sum at one grade.  Every other row in
# force runs on the full grid (J6).
ORDER_CORE = (("derived", 1, 108), ("derived", 7, 60), ("derived", 8, 120))


@pytest.mark.parametrize("grid", GRIDS)
def test_every_table_reads_the_same_in_any_row_order(tmp_path, grid):
    """Each table ``Data`` accepts in any row order reads the same with its rows reversed
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).

    ``Data`` checks a table's keys as a set, so it accepts its rows in any order, and the
    model reads every row by its key: a table's first and last keys by ``min`` and
    ``max``, each sex's terminal age as its largest age, and each cohort by its point and
    its ``z``, summed in the model's own order, ``z`` by ``z``.  So on a copy whose four
    assumption tables, model point table and companion are each reversed, and on one of the
    committed tables, each of :data:`TABLE_CELLS` takes the same value in every month of
    the twins of the female point issued at 40 and the oldest male point, which between
    them read every row their sexes and ages reach, and each point in force reads every
    cohort, the instalments falling due and the terminations they make the same in every
    month: the rows of :data:`ORDER_CORE` by default, and every other point in force with
    ``JPLIB_SEC_FULL=1``.  A scan that kept the last row it met would read a younger age's
    rate, and a sum of the cohorts in the file's order would part from one in ``z``'s.
    """
    def backwards(table):
        return table.iloc[::-1].reset_index(drop=True)

    edits = {name: backwards for name in (MORT, LAPSE, PREV, GRADES)}
    shipped = _read_edited(tmp_path / "shipped", lambda table: table)
    turned = _read_edited(tmp_path / "turned", lambda table: table.iloc[::-1],
                          cohorts_edit=backwards, edits=edits)
    try:
        assert list(turned.Data.model_point_table().index) == list(range(23, 0, -1))
        assert list(turned.Data.mort_age_last()) == [116, 118]
        found = []
        for row in (("twin", 7, 0), ("twin", 8, 0)) if grid == "core" else ():
            label = _label(_committed(), *row)
            mine, want = _point(turned, label), _point(shipped, label)
            for t in range(want.proj_len()):
                for cell in TABLE_CELLS:
                    a, b = mine.cells[cell](t), want.cells[cell](t)
                    if a != b:
                        found.append(f"point {label}, {cell}({t}): {a!r}, not {b!r}")
        table = _committed()
        in_force = table.loc[table["duration_mth"] > 0]
        rows = _rows_of(in_force, ORDER_CORE, grid)
        assert len(rows) == (3 if grid == "core" else len(in_force) - 3), rows
        for label in rows:
            mine, want = _point(turned, label), _point(shipped, label)
            for z in range(1, _window(want) + 1):
                a, b = mine.ann_coh_init(z), want.ann_coh_init(z)
                if a != b:
                    found.append(f"point {label}, z {z}: {a!r}, not {b!r}")
            for t in range(min(want.proj_len(), 12 * want.annuity_max())):
                for cell in ("ann_count", "pols_term"):
                    a, b = mine.cells[cell](t), want.cells[cell](t)
                    if a != b:
                        found.append(f"point {label}, {cell}({t}): {a!r}, not {b!r}")
        assert not found, found[:10]
    finally:
        _release_all(turned)
        turned.close()
        _release_all(shipped)
        shipped.close()


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 240 is in policy year 21, at attained age 80 at
    ``t = 0``, has 444 months of cover left, and is on the books from ``t = 0`` with no new
    business, its count the active and the waived shares' sum.  The point issued 13 months
    on has nothing in force and nothing to do before ``t = 13``, and a frame of 961 months.
    The anchor cell valued in the first month of its terminal age, 116, loses every life in
    force at ``t = 0`` to the mortality cap, and nothing is carried into ``t = 1``, as S
    carries nothing into its ``pols_if(673)``.  A timing the model does not know is refused
    rather than answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 683)] == [0, 1, 683]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (684, 684)
    old = _row(sec_model, "derived", 1, 240)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (240, 21, 80)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (444, 0, 0.0)
    assert old.is_active(443) and not old.is_active(444)
    assert old.pols_if_init() == old.policy_count()
    assert old.pols_if(0) == pytest.approx(old.policy_count(), rel=1e-15)
    fut = _row(sec_model, "future", 7, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 961)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 672)
    assert (last.proj_len(), last.age(0), last.mort_rate(0)) == (12, 116, 1.0)
    assert last.pols_if(0) > 0.0 and last.pols_death(0) == last.pols_if(0)
    assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0 and last.pols_if(1) == 0.0
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """The acquisition expense and the initial commission fall in the issue month, on the
    policies issued, and on nothing else (§6.8).

    ``LTC_JP_S`` charges them once a point at ``t = 0``, its issue month, which a point
    valued in force would read as a second issue.  Here each is charged on
    ``pols_new_biz(t)``: a twin pays both at ``t = 0``; the anchor cell valued at 108 pays
    neither, its first month's expense the maintenance alone and its commission the
    renewal alone; and the point issued 13 months on pays nothing before ``t = 13`` and
    both there.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert twin.expenses(0) == 20000.0 + 250.0 * twin.pols_if(0)
    assert twin.commissions(0) == twin.comm_init_pp()
    old = _row(sec_model, "derived", 1, 108)
    assert old.pols_new_biz(0) == 0.0
    assert old.expenses(0) == 250.0 * old.pols_if(0)
    assert old.commissions(0) == 0.03 * old.premiums(0) > 0.0
    fut = _row(sec_model, "future", 7, -13)
    assert all(fut.expenses(t) == fut.commissions(t) == 0.0 for t in range(13))
    assert fut.commissions(13) == fut.comm_init_pp() > 0.0
    assert fut.expenses(13) > 20000.0


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts in policy year 2, ``duration_mth(t) >= 12``, on the policy
    clock: at ``t = 0`` on the anchor cell valued at 12; at ``t = 5`` on the rider's point
    valued at 7, none at 4; and at ``t = 25`` on the point issued 13 months on, its twelfth
    policy month, none from its issue month to then."""
    nine = _row(sec_model, "derived", 1, 12)
    assert nine.commissions(0) == 0.03 * nine.premiums(0) > 0.0
    rider = _row(sec_model, "derived", 6, 7)
    assert rider.commissions(4) == 0.0
    assert rider.commissions(5) == 0.03 * rider.premiums(5) > 0.0
    fut = _row(sec_model, "future", 7, -13)
    assert [fut.commissions(t) for t in (12, 14, 24)] == [0.0, 0.0, 0.0]
    assert fut.commissions(25) == 0.03 * fut.premiums(25) > 0.0


def test_the_waiting_periods_run_on_the_policy_clock(sec_model):
    """The 不担保期間 and the rider's wait run from issue, on the policy clock (§6.8).

    The simplified-underwriting point issued 13 months on enters no care grade before its
    twelfth policy month, ``t = 25``, and does from there; valued at 13 it does at ``t =
    0``.  The rider's twin diagnoses nothing before its sixth policy month and does from
    there, and the rider's point valued at 7 diagnoses at ``t = 0`` at the twin's rate at
    ``t = 7``.
    """
    fut = _row(sec_model, "future", 7, -13)
    assert fut.waiting_mths() == 12 and fut.duration_mth(25) == 12
    assert all(fut.inc_rate_w_mth(t) == 0.0 for t in range(25))
    assert fut.inc_rate_w_mth(25) > 0.0
    assert _row(sec_model, "derived", 7, 13).inc_rate_w_mth(0) > 0.0
    twin = _row(sec_model, "twin", 6, 0)
    assert twin.dem_inc_rate_mth(5) == 0.0 < twin.dem_inc_rate_mth(6)
    assert _row(sec_model, "derived", 6, 7).dem_inc_rate_mth(0) == twin.dem_inc_rate_mth(7)


def test_the_monthly_entry_rate_is_capped_at_1(tmp_path):
    """The monthly entry rate into each grade is capped at 1, ``min(r, 1.0)``, where
    ``LTC_JP_S`` leaves it unbounded (§6.8).

    On the shipped tables the rate peaks at 0.10, so the cap moves no number there.  A
    loading of 10^6 on the selective-lapse point, written in both tables, takes the loaded
    rate past 1 once its lapses pass the reference: there S's active lives go below 0,
    more entering the waiver grade than there are, where here the rate is 1, every active
    life entering it, no count goes below 0 and every check closes; the two agree month
    for month until the cap first binds.
    """
    sec = _read_edited(tmp_path / "sec", _set("sel_lapse_lambda", [8], 1e6))
    s_table = pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                          index_col="point_id")
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_set("sel_lapse_lambda", [8], 1e6)(s_table),
                           model_point_file="model_point_table.csv")
    s = mx.read_model(s_folder, name=_name("cap_s"))
    try:
        p, sp = _point(sec, 8), _point(s, 8)
        n = p.proj_len()
        over = [t for t in range(n)
                if p.inc_rate(t, p.grade_waiver()) / 12.0 * p.sel_lapse_factor(t) > 1.0]
        assert over
        assert all(p.inc_rate_w_mth(t) == 1.0 for t in over)
        assert min(p.pols_act(t) for t in range(n)) >= 0.0
        assert all(p.cells[check]() is True for check, _ in CHECKS)
        assert min(sp.pols_act(t) for t in range(n)) < 0.0
        assert [p.pols_act(t) for t in range(over[0] + 1)] == [
            sp.pols_act(t) for t in range(over[0] + 1)]
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# A NaN sent to each bound, as (the bound, the Reference that feeds it, set to NaN on a
# model read for the test before it computes anything, or None, the S point whose twin
# reads it, the calls that must give the float NaN, and the cells whose value at a month is
# set to NaN before any call).  The mortality cap reads mort_be_factor and the care-state
# cap care_mort_mult, each min(q, 1.0), the bound second, as LTC_JP_S writes them; the
# loading's max(0.0, excess) reads sel_lapse_ref, on the selective-lapse twin, whose
# loading is 0.3: S's operands, the bound first, which reads a NaN excess as 0 and is kept
# here wherever the excess is a number; the entry rate's cap, min(r, 1.0), the loaded rate
# that NaN makes NaN; the rider's ledger's min(carried, bound), its bound the count in
# force, kept as S writes it wherever the bound is a number: a NaN bound, written into the
# count's share in month 4, and a NaN ledger carried in from month 3, each stay NaN, where
# min(carried, NaN) would read the first as no bound and min(bound, NaN) the second as the
# bound; and the nesting's residual, S's min of its three slacks wherever they are numbers:
# a NaN lump-sum share in month 3 makes the second and third slacks NaN, which a min would
# pass over for the first.  No call a Reference feeds routes through proj_len(), which
# refuses each of these References at NaN; the nesting's residual reads the frame on the
# shipped References.  The References run compiled unchanged, since a compiled ItemSpace
# takes them when it is made (USLIB-SEC-PLAN.md §5.1, step 6, precised at M12); the values
# set in a cell are the C step's to bring to its form.
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", "mort_be_factor", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (683,)), ("pols_act_frac", (1,))], ()),
    ("the care-state cap, min(k q, 1.0)", "care_mort_mult", 1,
     [("mort_rate_care", (0,)), ("mort_rate_care_mth", (683,)), ("care_w_frac", (1,))],
     ()),
    ("the loading's max and the entry rate's cap", "sel_lapse_ref", 8,
     [("sel_lapse_factor", (0,)), ("inc_rate_w_mth", (0,)), ("inc_rate_l_mth", (0,)),
      ("pols_act_frac", (1,))], ()),
    ("the rider's bound, a NaN count", None, 6, [("care_dem_frac", (4,))],
     (("pols_if_frac", 4),)),
    ("the rider's bound, a NaN ledger", None, 6, [("care_dem_frac", (4,))],
     (("care_dem_frac", 3),)),
    ("the nesting residual's min", None, 1, [("check_nesting_resid", (3,))],
     (("care_l_frac", 3),)),
]


@pytest.mark.parametrize("bound, ref, s_point, calls, put", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, ref, s_point, calls, put):
    """A NaN that reaches a bound stays NaN, and is not read as the bound (§6.8;
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

    ``min`` keeps its first argument unless a later one compares smaller, and ``max`` unless
    a later one compares larger, in modelx and compiled alike, and no comparison with NaN
    holds, so with its bound first each would turn a NaN into the bound.  The two
    mortality caps and the entry rate's cap are written with the bound second; the
    loading's ``max``, the rider's ``min`` and the nesting residual's ``min`` keep
    ``LTC_JP_S``'s operands where the value is a number, and the NaN where it is not
    (:data:`NAN_BOUNDS`).  The Reference that
    feeds each is set to NaN on a model read for the test, or a cell's value in a month,
    and every call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        if ref is not None:
            setattr(model.Projection, ref, float("nan"))
        p = _row(model, "twin", s_point, 0)
        for name, month in put:
            p.cells[name][month] = float("nan")
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN {ref}: {lost}"
    finally:
        _release_all(model)
        model.close()


# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN in some month of their own): a
# NaN and an infinite expense inflation, which no refusal reads.  From the valuation date's
# first anniversary each makes the maintenance expense NaN or infinite, Python's power and
# C's alike from a base that is not a finite number, and so the cash flow statement's
# residual NaN, inf - inf where the expense is infinite; every other check holds.  Before
# it the power is 1, NaN to the power 0 among them.  inflation_factor calls Python's own
# power only where its own is infinite from a finite base (OVERFLOWS): from these it
# carries the NaN or the infinity on (USLIB-SEC-PLAN.md, *Record -- M22*).
NAN_INPUTS = [
    ("a NaN expense inflation", {"inflation_rate": math.nan}, 1, ("check_net_cf",)),
    ("an infinite expense inflation", {"inflation_rate": math.inf}, 1, ("check_net_cf",)),
]


def _check_args(p, check):
    """The arguments ``check`` reads its residual at on ``p``: the frame, ``t = 0 ..
    proj_len() - 1``, and for the nesting's, which holds the closing state of the last
    month too, ``t = 0 .. proj_len()``."""
    n = p.proj_len() + (1 if check == "check_nesting" else 0)
    return [(t,) for t in range(n)]


def test_no_check_passes_a_residual_that_is_not_a_number():
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; UKLIB-SEC-PLAN.md §6.2, CI's *Carried*).

    A check is ``abs(resid) <= tolerance`` over its months, or ``resid >= -tolerance``,
    and no comparison with NaN holds, so a NaN residual would fail it; and the frame comes
    first.  With ``mort_be_factor`` NaN, set on a model read for the test before it
    computes anything, the anchor cell's twin carries a NaN active share from ``t = 1``,
    which no refusal stands between; and each of the four residuals, reading the count in
    force, ``pols_if``, which asks ``proj_len()`` for the frame, is refused the Reference by
    name, as each check is before it compares one.  On the shipped References the share
    and each residual are numbers and each check the bool True.

    And two inputs the frame accepts make a residual NaN (:data:`NAN_INPUTS`), a NaN and an
    infinite expense inflation, each set on a model read for the test: on the twin of S's
    anchor cell the cash flow statement's residual is NaN in some month of its check
    (:func:`_check_args`) and its check the bool False, and every other check, whose
    residual the input does not reach, stays the bool True.
    """
    refusal = "point_id 1: mort_be_factor must be a finite number, 0 or more, not nan"
    for factor, closes in ((math.nan, False), (1.25, True)):
        model = mx.read_model(model_path(SEC), name=_name("nan_check"))
        try:
            model.Projection.mort_be_factor = factor
            p = _row(model, "twin", 1, 0)
            assert math.isnan(p.pols_act_frac(1)) != closes, factor
            for check, resid in CHECKS:
                if closes:
                    assert not math.isnan(p.cells[resid](1)), resid
                    assert p.cells[check]() is True, check
                else:
                    _refused(lambda: p.cells[resid](1), refusal)
                    _refused(p.cells[check], refusal)
        finally:
            _release_all(model)
            model.close()
    for case, refs, s_point, failing in NAN_INPUTS:
        model = mx.read_model(model_path(SEC), name=_name("nan_input"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            p = _row(model, "twin", s_point, 0)
            for check, resid in CHECKS:
                nan = any(math.isnan(p.cells[resid](*args))
                          for args in _check_args(p, check))
                assert nan == (check in failing), (case, check)
                assert p.cells[check]() is (check not in failing), (case, check)
        finally:
            _release_all(model)
            model.close()


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check, and 0 at every other: one
    of the formulas a test puts in place of a residual's, each read in the Space's
    namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_closing_state(t):
    """A residual NaN at ``t = proj_len()``, the closing state of the frame's last month,
    the last index the nesting's check reads, and 0 elsewhere."""
    return float("nan") if t == proj_len() else 0.0                  # noqa: F821


# The committed rows the test below reads by default, a row of each kind, as (row_kind,
# S point, source_mth): the anchor cell's twin; the anchor cell with its window full and
# at its terminal age, its frame twelve months; the simplified-underwriting point a month
# past its 不担保期間; and the point issued 13 months on.  The full grid reads every other
# row (J6).
NAN_RESID_CORE = (("twin", 1, 0), ("derived", 1, 108), ("derived", 1, 672),
                  ("derived", 7, 13), ("future", 7, -13))


@pytest.mark.parametrize("grid", GRIDS)
@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, grid):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*; M10's review, its finding 6).

    No input the frame accepts gives every residual a NaN, so the residual's formula is
    replaced, on a model read for the test, by one that is NaN at one index and 0 at every
    other: the first of the check's own range, then its last (:func:`_check_args`), the
    nesting's the closing state of the frame's last month.  On each committed row the
    residual is NaN at that index and at no other of the range, and the check is the bool
    False each time, where with its own formula it is True: by default on five rows, one
    of each kind (:data:`NAN_RESID_CORE`), and with ``JPLIB_SEC_FULL=1`` on every other.
    A check that asked whether any residual was past its tolerance, ``not abs(r) > tol``,
    would pass NaN, and a loop that stopped a month short, or started a month late, would
    pass the month it skips.
    """
    last = _nan_at_the_closing_state if check == "check_nesting" else _nan_in_the_last_month
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        table = model.Data.model_point_table()
        rows = set(_rows_of(table, NAN_RESID_CORE, grid))
        keys = [key for key, label in zip(point_keys(model), table.index) if label in rows]
        assert len(keys) == (5 if grid == "core" else len(table) - 5), keys
        for n, formula in enumerate((_nan_at_the_first_month, last)):
            model.Projection.cells[resid].formula = formula
            for key in keys:
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, check)
                index = args[0] if n == 0 else args[-1]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](*index)), where
                assert sum(math.isnan(p.cells[resid](*a)) for a in args) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the prevalence's parameters set, the S point and the call that meets it):
# expense inflation of 1e20 a year, past it at t = 192, (1e20)^16, on the twin of the
# oldest point, the shortest frame that reaches it (J6); and the prevalence logistic's
# slope at 16, which Data accepts, any slope 0 or more, on the twin of the female point
# issued at 40, the youngest age the contract issues, where the exponent at t = 0,
# 16 (85.710591 - 40) = 731.4, is past 709.78, the largest exp has a float for.  Python's
# float power raises OverflowError past the largest float, where C's pow gives an
# infinity, so the cell calls Python's own power where its is infinite from a finite base,
# and raises the platform's message in both engines (USLIB-SEC-PLAN.md, *Record -- M22*);
# and prev_rate calls Python's own math.exp in both engines, which raises its own, at E's
# cell.  No other power of the model can leave the floats: each decrement's monthly rate
# raises a number from 0 to 1 to the power 1/12.
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, {}, 8,
     "inflation_factor", (192,)),
    ("the prevalence logistic past the largest float", {}, {"prev_beta": 16.0}, 7,
     "prev_rate", (0,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  The cell calls Python's own power only from a finite base,
# the finite-base half of M22's test, and returns E's values, the infinity LTC_JP_S's
# power gives; without that half it would raise the float Python's power returns, which is
# no exception, a TypeError in both engines.
INFINITE_BASES = [
    ("expense inflation at infinity", {"inflation_rate": math.inf}, {}, 8,
     "inflation_factor", (192,)),
]


def _prevalence_edits(params):
    """An edit of the prevalence table setting ``params``, ``{parameter: value}``, each
    on its one row, as ``temp_inputs`` takes it: ``{file: the edit}``."""
    def edit(table):
        for param, value in params.items():
            assert (table["param"] == param).sum() == 1, param
            table.loc[table["param"] == param, "value"] = value
        return table
    return {PREV: edit}


@pytest.mark.parametrize("case, refs, params, s_point, cell, args",
                         OVERFLOWS + INFINITE_BASES,
                         ids=[c[0] for c in OVERFLOWS + INFINITE_BASES])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, refs,
                                                                 params, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float, and the prevalence
    logistic's exponent, raises what ``LTC_JP_S`` raises: Python's ``OverflowError``, on
    the twin of the S point, through the same call, the logistic's in E's cell,
    ``prev_rate``, with E's message (:data:`OVERFLOWS`), and through its report.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return E's values, ``LTC_JP_S``'s on the twin, the infinity its
    power gives and a report whose every column is S's to T1's 1e-9, each infinity and NaN
    in S's place.  S and SEC each read the S point alone, and its twin, under the
    prevalence's parameters set (:func:`_twins`).
    """
    s, sec = _twins(tmp_path, {1: (s_point, {})},
                    edits=_prevalence_edits(params) if params else None, tag="overflow")
    try:
        for model in (s, sec):
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
        outcomes, values = [], []
        for proj in (s.Projection[1], projection(sec, point_keys(sec)[0])):
            for call in (lambda: proj.cells[cell](*args), proj.result_cf):
                try:
                    values.append(call())
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    values.append(None)
                    outcomes.append(_raised(err))
        if case not in {c[0] for c in INFINITE_BASES}:
            assert outcomes[0].startswith("OverflowError") and len(set(outcomes)) == 1, (
                outcomes)
            return
        assert outcomes == ["returned"] * 4, outcomes
        s_value, s_report, sec_value, sec_report = values
        assert repr(sec_value) == repr(s_value) == "inf", (s_value, sec_value)
        assert list(sec_report.columns) == list(s_report.columns), sec_report.columns
        assert sec_report.index.equals(s_report.index), sec_report.index
        apart = [column for column in s_report.columns
                 if not np.isclose(sec_report[column].to_numpy(dtype=float),
                                   s_report[column].to_numpy(dtype=float),
                                   rtol=1e-9, atol=0.0, equal_nan=True).all()]
        assert not apart, apart
        assert np.isinf(sec_report["expenses"].to_numpy(dtype=float)).any()
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# An extract


# The rows of the extract the test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the twin of the oldest point, the shortest frame; the
# rider's point in force at 240, its ledger and its cohorts carried; and the point issued
# 13 months on.  Every other row is projected on the full grid (J6).
EXTRACT_ROWS = (("twin", 8, 0), ("derived", 6, 240), ("future", 7, -13))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made
    each shipped row, and an administration extract carries none of them.  Read without
    them, with every label changed in the table and its companion, a row of each kind
    (:data:`EXTRACT_ROWS`) projects what the committed table projects, in every report, to
    1e-12, and with ``JPLIB_SEC_FULL=1`` every other row; and ``run_sec.py``, run beside
    that extract, prints the point without saying where it came from.  On every shipped
    row ``source_mth`` equals ``duration_mth``, so a formula that read the one for the
    other would pass every test that leaves ``duration_mth`` as generated.  And a refusal
    names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    committed = _committed()
    assert (committed["source_mth"] == committed["duration_mth"]).all()
    cohorts = _relabel_cohorts(_committed_cohorts())
    folder = _sec_inputs(tmp_path / "extract", extract, cohorts)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        keys, base_keys = point_keys(model), point_keys(sec_model)
        for at in [list(committed.index).index(label)
                   for label in _rows_of(committed, EXTRACT_ROWS, grid)]:
            mine, base = projection(model, keys[at]), projection(sec_model, base_keys[at])
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (keys[at], report)
            _release(model, keys[at])
    finally:
        _release_all(model)
        model.close()
    if grid == "full":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "LTC-000001-M240"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 240).pols_if(0)
    assert out.splitlines()[:2] == [
        f"model point {label}: LTC-000001-M240 - {ANCHOR_PRODUCT}",
        f"at the valuation date: in force 240 months: policy year 21, attained age 80, "
        f"{count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "LTC-000001-M672"][0]
    moved = _set("duration_mth", [last], 685)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, cohorts),
                          name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 685 is at or past the end of cover, "
                 f"policy month 684")
    finally:
        _release_all(model)
        model.close()


# The columns no cell or check reads (JPLIB-SEC-PLAN.md §4, *Decided at the review of the
# Close's first part*, its first item: a column nothing reads is accepted, and the page
# names it; §7, *Record — M19*).  ``Data`` refuses by name a table without any column a
# formula or a check reads, as the malformed cases hold, and accepts one without any other;
# and the page says which of those it names ``run_sec.py``'s report reads.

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


def _page_tables():
    """The model's own tables, ``{file: (the committed table, its malformed cases)}``."""
    return {TABLE: (_committed(), MALFORMED),
            COHORTS: (_committed_cohorts(), COHORTS_MALFORMED)}


def _page_folder(tmp_path, tables, drop):
    """A copy of the product directory whose own tables are the committed ones of
    ``tables`` without the columns ``drop`` names, ``{file: [column]}``, ``run_sec.py``
    beside the model; its SEC folder."""
    reduced = {file: table.drop(columns=drop.get(file, []))
               for file, (table, _) in tables.items()}
    folder = _sec_inputs(tmp_path, reduced[TABLE], reduced[COHORTS])
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own tables that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name, :data:`MALFORMED`'s for the
    model point table and :data:`COHORTS_MALFORMED`'s for the annuity cohorts, each case's
    edit taking its column out of the committed file.  They are the columns the page names,
    table by table, in the file's order, and each count word of a list numbers the names
    after it there.  No formula of the model, the checks' among them, names one of them as a
    string constant, and ``run_sec.py`` names, of them, those the page says its report reads
    and no other, the page saying of each once whether the report reads it.  Read on the
    committed tables without every column the page names, the model answers every ``Data``
    cell that takes no argument and projects its first point in force.

    The full grid, on those tables, projects every committed point with its checks, each
    passing, and runs ``run_sec.py`` as the page says it runs: on the tables without every
    column the page names but those the report names a point by, for the first point in
    force and ``--block``, which it prints without saying where a row came from; on the
    tables without every column the page names, meeting ``KeyError`` where the report names
    a point by one; and on the committed tables without each column the report reads, alone,
    meeting ``KeyError`` naming it, but for the column the report reads the generator's
    others only where the table has, without which the point prints without saying where its
    row came from.
    """
    tables = _page_tables()
    unread = {}
    for file, (table, cases) in tables.items():
        refused = _refused_without(file, table, cases)
        unread[file] = [column for column in _columns(table) if column not in refused]
    assert _page_unread() == unread, (_page_unread(), unread)
    assert _page_miscounts() == [], _page_miscounts()
    listed = [column for columns in unread.values() for column in columns]
    origin, names, not_read, needed = _page_report(listed)
    assert sorted(origin + names + not_read) == sorted(listed), (origin, names, not_read)
    runner = (model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8")
    assert _named_in(runner, listed) == sorted(origin + names), _named_in(runner, listed)
    model = mx.read_model(_page_folder(tmp_path / "unread", tables, unread),
                          name=_name("unread"))
    try:
        assert _formulas_naming(model, listed) == {}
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
    runs = [("named", {file: [column for column in columns if column not in names]
                       for file, columns in unread.items()}, (str(first), "--block"), None)]
    if names:
        runs.append(("unread", unread, (str(first), "--block"), names))
    for column in origin + names:
        drop = {file: [column] for file, columns in unread.items() if column in columns}
        runs.append((column, drop, (str(first),), None if column == needed else [column]))
    for tag, drop, modes, missing in runs:
        script = _page_folder(tmp_path / tag, tables, drop).parent / "run_sec.py"
        for mode in modes:
            done = _run_sec(script, mode, check=False)
            said = done.stderr.decode(errors="replace").strip().splitlines()[-1:]
            if missing is None:
                assert done.returncode == 0, (tag, mode, said)
                head = done.stdout.decode(errors="replace").splitlines()[0]
                assert "(S's " not in head, (tag, mode, head)
            else:
                assert done.returncode != 0, (tag, mode)
                assert said[0] in [f"KeyError: '{c}'" for c in missing], (tag, mode, said)


# ---------------------------------------------------------------------------
# The runner


# How run_sec.py describes the anchor cell's product, S point 1's.
ANCHOR_PRODUCT = ("M60 kaigo hoken (nursing care), whole of life, lump 3,000,000 JPY at "
                  "care2, annuity 600,000 JPY a year at care3 x10 (survival-tested), waiver "
                  "at care1, company-basis limb")

# The decimals run_sec.py prints result_cf's columns to: the counts in force to six, the
# care ledgers to eight, every cash flow to 2; and the counts a projection year takes at
# its first month.
DECIMALS = {"pols_if": 6, "pols_act": 6, "care_w": 8, "care_l": 8, "care_n": 8}
YEAR_COUNTS = ("pols_if", "pols_act", "care_w", "care_l", "care_n")


def _rounded(frame):
    """``frame`` rounded as ``run_sec.py`` prints it (:data:`DECIMALS`)."""
    return frame.round({c: DECIMALS.get(c, 2) for c in frame.columns})


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age "
            f"{p.age(0)}, {p.pols_if(0):.6f} in force")


# The rows the block runs on by default, a copy of the runner beside them, as (row_kind,
# S point, source_mth), a row of each kind: the oldest point's twin, the shortest frame
# issued now; the anchor cell at its terminal age, the shortest frame in force; and the
# point issued 13 months on.  The full grid runs the block on the committed table (J6).
BLOCK_CORE = (("twin", 8, 0), ("derived", 1, 672), ("future", 7, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, grid, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 10, restated in force at
    S's month 108, with its state and its annuity cohorts at ``t = 0``; point 8, the
    selective-lapse point; point 18, the rider's point at 240; and point 23, to be issued
    13 months on: each with the lines that say where its row came from and where it
    stands, which only the committed table's generator columns can say.  And the block: a
    line for each point, in table order, and no more, its first twelve rows, which must be
    the points' frames summed row by row, as this test sums them, and those frames summed
    into projection years, each year's counts those in force in its first month.  The
    default run runs the anchor cell and point 10, and the block on three rows of the
    committed table, a copy of the runner beside them, a row of each kind
    (:data:`BLOCK_CORE`); ``JPLIB_SEC_FULL=1`` runs points 8, 18 and 23, and the block on
    the committed table, its 23 points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    p = _row(sec_model, "derived", 1, 108)
    cohorts = _cohorts_at_entry(p)
    points = {
        "10": [f"model point 10: LTC-000001-M108 (S's LTC-000001 at its month 108) - "
               f"{ANCHOR_PRODUCT}",
               f"at the valuation date: in force 108 months: policy year 10, attained age "
               f"69, {p.pols_if(0):.6f} in force",
               "proj_len = 576 months from the valuation date (t = 0..575); cover ends at "
               "policy month 684",
               f"state at t = 0, shares of the count in force: active "
               f"{p.pols_act_init():.6f}, on waiver {p.care_w_init():.6f}, lump paid "
               f"{p.care_l_init():.6f}, annuity ledger {p.care_n_init():.6f}, dementia "
               f"benefit paid 0.000000",
               f"annuities in payment at t = 0: 108 cohorts, z = 1..108, {cohorts:.6f} of "
               f"the count in force; lapse ratio {p.lapse_cum_init():.6f}; issued cohort "
               f"active {p.cohort_frac_init():.6f}"],
        "8": ["model point 8: LTC-000008 (S's LTC-000008) - M79 kaigo hoken (nursing "
              "care), whole of life, lump 500,000 JPY at care1, annuity 1,200,000 JPY a "
              "year at care2 x10 (survival-tested), waiver at care1, company-basis limb, "
              "anti-selective lapse 0.30",
              "at the valuation date: issued at the valuation date, t = 0"],
        "18": [f"model point 18: LTC-000006-M240 (S's LTC-000006 at its month 240) - M60 "
               f"kaigo hoken (nursing care), whole of life, lump 3,000,000 JPY at care2, "
               f"annuity 600,000 JPY a year at care3 x10 (survival-tested), waiver at "
               f"care1, company-basis limb, dementia rider"],
        "23": ["model point 23: LTC-000007-F13 (S's LTC-000007, issued 13 months on) - F40 "
               "kaigo hoken (nursing care), whole of life, lump 1,000,000 JPY at care2, "
               "annuity 200,000 JPY a year at care3 x5 (survival-tested), waiver at care1, "
               "company-basis limb, 1-year waiting period",
               "at the valuation date: to be issued at t = 13, 13 months after the "
               "valuation date"]}
    for point_id, lines in points.items():
        if (point_id == "10") == (grid == "core"):
            assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    table = sec_model.Data.model_point_table()
    labels = list(table.index)
    if grid == "core":
        out = _run_sec(runner)
        assert out.splitlines()[:3] == [
            f"model point 1: LTC-000001 (S's LTC-000001) - {ANCHOR_PRODUCT}",
            "at the valuation date: issued at the valuation date, t = 0",
            "proj_len = 684 months from the valuation date (t = 0..683); cover ends at "
            "policy month 684"]
        anchor = _row(sec_model, "twin", 1, 0)
        assert _rounded(anchor.result_cf().head(12)).to_string() in out
        assert anchor.result_pols().head(12).round(6).to_string() in out
        labels = _rows_of(table, BLOCK_CORE, "core")
        assert len(labels) == 3, labels
        folder = _sec_inputs(tmp_path, _committed().loc[labels])
        runner = shutil.copy(runner, folder.parent / "run_sec.py")
    out = _run_sec(runner, "--block")
    keys = dict(zip(table.index, point_keys(sec_model)))
    points = [projection(sec_model, keys[label]) for label in labels]
    assert out.splitlines()[:len(points) + 2] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            label, table.at[label, "policy_id"], _standing(p), p.proj_len())
          for label, p in zip(labels, points)), ""]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert _rounded(block.head(12)).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns=list(YEAR_COUNTS)).groupby(years).sum()
    for i, count in enumerate(YEAR_COUNTS):
        annual.insert(i, count, block[count].groupby(years).first())
    assert _rounded(annual.head(12)).to_string() in out


# run_sec.py run as though it sat at /m/products/nursing_care, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/nursing_care/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Carried into Phase 1*; UKLIB-SEC-PLAN.md
    §6.1, *Record — M1*), so that the C step changed nothing in it but the position it
    takes.  ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its
    root, beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the
    library build as the source repository does; at stage E it stopped there with the
    tool's message that the model had no ``sample_sec.py``, and from the C step on it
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


# ---------------------------------------------------------------------------
# The docstrings, the shared tables, the names


def _docs(model):
    """``(where, docstring)`` for the model, each Space and each cells, blanks as ``""``."""
    yield "model", model.doc or ""
    for space in model.spaces.values():
        yield space.name, space.doc or ""
        for cells in space.cells.values():
            yield f"{space.name}.{cells.name}", cells.doc or ""


def _padded(line):
    """``line`` with a NUL after each wide character, so that a character's index is its
    column on the page.

    docutils reads a table's columns on the page, where a wide character, 満年齢 or
    介護一時金額, takes two, and pads each such character before it slices a row by its
    rule's spans; the symbol map holds some.
    """
    return "".join(ch + "\0" if unicodedata.east_asian_width(ch) in "WF" else ch
                   for ch in line)


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans, on the page
    (:func:`_padded`).  A name is an identifier outside the parentheses of the column,
    ``prev_grade`` of ``prev_grade(t, grade)``; a cell of two names maps both.
    """
    lines = doc.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("Notes symbol"))
    start, end = [m.span() for m in re.finditer("=+", lines[head + 1])][1]
    names = set()
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        bare = re.sub(r"\([^)]*\)", "", _padded(line)[start:end].replace("\0", ""))
        names.update(re.findall(r"[a-z_][a-z0-9_]*", bare))
    return names


_RULE = re.compile(r"^\s*=+(?:\s+=+)+\s*$")


def _table_overruns(doc):
    """The rows of the RST simple tables in ``doc`` that put text between two columns.

    A simple table's rule lines, runs of ``=`` apart, give its columns' spans, and a row
    whose text runs into the gap between two spans is what docutils rejects as a
    malformed table, dropping the whole table from the page.  Only the last column may run
    past its rule.  Each table runs from a rule line to the blank line that ends it, and
    each row is read on the page (:func:`_padded`).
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
            taken = {j for j, ch in enumerate(_padded(lines[i])) if ch != " "}
            if not _RULE.match(lines[i]) and taken & gaps:
                found.append(lines[i].strip())
            i += 1
    return found


# What only LTC_JP_S's docstrings may say: a reference into its Spaces, which the SEC pages
# would link to the wrong model; its clock, t counting policy months from issue and t = 0
# the first policy month; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.LTC_JP_S\.|``t = 0`` is the first policy month"
                   r"|``t`` counts \*\*policy months\*\*|in policy month t\b"
                   r"|``t >= 12``|``t == 0``|\bt // 12 \+ 1|0-based policy month")


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent, and fails there
    under ``JPLIB_REQUIRE_DOCUTILS=1``; the column check in the test above runs everywhere.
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


def test_running_in_force_adds_none_of_the_names_the_product_has_no_use_for(sec_model):
    """The cells running in force adds keep ``LTC_JP_S``'s absences
    (``test_nursing_care_jp.py``): no day ledger, the unit of account an annual annuity
    instalment, and no maturity or policy term, the frame of every twin ending at its
    sex's terminal age.

    ``end_mth`` is the policy month cover ends at the terminal age, and the annuity
    cohorts' window is a count of months: neither names a day, a maturity or a term,
    which the product does not have.
    """
    names = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
    for absent in ("d_pay", "d_ben", "agg_days_dis", "agg_days_acc", "daily_amount",
                   "benefit_days", "days_limit"):
        assert absent not in names, absent
    assert not [n for n in names if "days" in n]
    assert not [c for c in sec_model.Projection.cells if "maturity" in c]
    assert "policy_term" not in names
    for s_point, omega in ((1, 116), (2, 118), (7, 118), (8, 116)):
        p = _row(sec_model, "twin", s_point, 0)
        assert p.omega_age() == omega
        assert p.end_mth() == p.proj_len() == 12 * (omega - p.issue_age() + 1)
        assert p.mort_rate(p.proj_len() - 1) == 1.0
        assert p.prem_period_type() == "whole_life"


# ---------------------------------------------------------------------------
# The C step's representation (JPLIB-SEC-PLAN.md §6.8, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); the prevalence
# is S's logistic, computed at the attained age with Python's math.exp, which the registry
# admits in prev_rate alone (R16); a timing and a kind are int codes, and the claims' total
# is a code of its own, S's explicit + in S's order (R9, R12); the care-state survival is
# keyed by the month and the months a cohort has survived (R15); and the grades' engine
# cells are written inline in each limb's cells.  These tests hold the representation in
# modelx, with no compiler, in seconds: the compiled section after the fingerprint holds
# the compiled model to modelx on it.


def _twins(tmp_path, points, edits=None, tag="twins"):
    """S and SEC read on copies of their inputs holding the rows ``points`` names, as
    ``(s, sec)``.

    ``points`` is ``{label: (S point, changes)}``: S's row of each S point, with
    ``changes`` made, goes into S's table under ``label``, and the committed twin of the S
    point, with the same changes, into SEC's, its ``source_policy_id`` the row's
    ``policy_id``.  A twin opens on its issue values whatever the columns it shares with S
    hold, so this is the row the generator makes of the changed S row, as T6 holds of every
    committed twin, read without projecting S to find each row's first month.  ``edits``
    changes the other inputs of both, as :func:`jp_sec_support.temp_inputs` takes them
    (JPLIB-SEC-PLAN.md, *Record -- M10*, *Carried*: a representation test reads twins from
    committed rows).  SEC's annuity cohorts hold no row, a twin holding none, whatever
    labels ``points`` gives.
    """
    s_table, committed = _s_table(), _committed()
    s_rows, sec_rows = [], []
    for label, (base, changes) in points.items():
        index = pd.Index([label], name="point_id")
        s_rows.append(s_table.loc[[base]].assign(**changes).set_axis(index))
        sec_rows.append(committed.loc[[_label(committed, "twin", base, 0)]]
                        .assign(**changes).set_axis(index))
    sec_table = pd.concat(sec_rows)
    sec_table["source_policy_id"] = sec_table["policy_id"]
    s = mx.read_model(temp_inputs(tmp_path / tag / "s", model_path(TWIN),
                                  model_points=pd.concat(s_rows), edits=edits),
                      name=_name(f"{tag}_s"))
    try:
        sec = mx.read_model(_sec_inputs(tmp_path / tag / "sec", sec_table,
                                        _committed_cohorts().iloc[:0], edits=edits),
                            name=_name(tag))
    except BaseException:
        _release_all(s)
        s.close()
        raise
    return s, sec


# The twins of the rider's point, S point 6, that pay one benefit limb alone, as (case, the
# columns changed): the other two limbs' amounts at 0, which Data accepts, an amount being
# a number, zero or more.  No committed point pays one limb alone in any month: the lump
# sum and the annuity are paid together in every month of cover, the month-0 cohort's
# first instalment in advance among them, and the rider's benefit beside them on the
# rider's points (test_the_all_total_is_s_total_bit_for_bit).
ALONE = {"LUMP": {"annuity_amount": 0.0, "dementia_amount": 0.0},
         "ANNUITY": {"lump_amount": 0.0, "dementia_amount": 0.0},
         "DEMENTIA": {"lump_amount": 0.0, "annuity_amount": 0.0}}
ALONE_POINT = 6


def _alone_rows():
    """The twins of :data:`ALONE`, as ``{label: (S point, changes)}``, each under a label
    and a ``policy_id`` of its own, as :func:`_twins` reads them."""
    return {91 + n: (ALONE_POINT, {**changes, "policy_id": f"LTC-0090{91 + n}"})
            for n, changes in enumerate(ALONE.values())}


def test_the_all_total_is_s_total_bit_for_bit(sec_model, tmp_path):
    """``claims(t, ALL)`` is ``LTC_JP_S``'s ``claims(t)``, its explicit ``+``, to the last
    bit, where one limb alone pays and where all three do.

    S totals its three benefit limbs with an explicit left-to-right ``+``, ``(LUMP +
    ANNUITY) + DEMENTIA``, not ``sum``, so its total is one IEEE addition at a time on
    every Python, and ``ALL`` is that expression in S's order, with no compensated loop
    (JPLIB-SEC-PLAN.md §6.8, *C*).  T1 compares the totals to 1e-9, the fingerprint covers
    the reports alone, and C4 compares two engines that run the same expression, so this
    compares the bits.  On every committed point, in every month of the frame and the
    month after it, the total is compared by ``float.hex`` with the three limbs added in
    S's order, and the limbs paying together are counted: two, the lump sum and the
    annuity, and all three, on the rider's points, must each occur, and none, past cover;
    and the three added in another order must part from the total in some month, so that
    the comparison can fail.  No committed point pays one limb alone, so each limb is
    held alone on a twin of the rider's point with the other two limbs' amounts at 0
    (:data:`ALONE`), read with its S row on copies of both models' tables: the limb must
    pay alone in some month, where the total is that limb, and in every month of the
    frame the total must be S's ``claims(t)`` by ``float.hex``.  On every twin of S's new
    business the total is S's ``claims(t)`` itself, by ``float.hex``, in
    :class:`TestAgainstS`, which reads S as shipped
    (:meth:`TestAgainstS.test_the_claims_total_is_s_sum_in_s_order`).  The compiled loops'
    test holds the compiled total on the same rows
    (:func:`test_the_compiled_loops_and_readers_hold_at_their_edges`).
    """
    limbs = ("LUMP", "ANNUITY", "DEMENTIA")
    found, together, apart = [], dict.fromkeys(range(4), 0), 0
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        p = projection(sec_model, key)
        codes_, total = [_code(p, limb) for limb in limbs], _code(p, "ALL")
        for t in range(p.proj_len() + 1):
            lump, annuity, dementia = (p.claims(t, code) for code in codes_)
            want, got = (lump + annuity) + dementia, p.claims(t, total)
            if type(got) is not float or got.hex() != want.hex():
                found.append(f"point {label}, t = {t}: {got!r}, the limbs in S's order "
                             f"{want!r}")
            together[(lump != 0.0) + (annuity != 0.0) + (dementia != 0.0)] += 1
            apart += lump + (annuity + dementia) != got
    assert not found, found[:10]
    assert together[0] and together[2] and together[3] and not together[1], together
    assert apart, "the three limbs added another way are their total in every month"
    rows = _alone_rows()
    s, sec = _twins(tmp_path, rows, tag="alone")
    try:
        for (label, _), limb in zip(rows.items(), ALONE):
            sp, p = _point(s, label), _point(sec, label)
            codes_, total = [_code(p, each) for each in limbs], _code(p, "ALL")
            alone = 0
            for t in range(p.proj_len()):
                values = [p.claims(t, code) for code in codes_]
                got, want = p.claims(t, total), sp.claims(t)
                assert got.hex() == float(want).hex(), (limb, t, got, want)
                if [v != 0.0 for v in values] == [each == limb for each in limbs]:
                    alone += 1
                    assert got == values[limbs.index(limb)], (limb, t)
                else:
                    assert values == [0.0] * 3, (limb, t, values)
            assert alone, f"{limb} pays alone in no month"
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# The grades the grade table holds, in the order of the certification scale: Data refuses
# a grade the table gives no share for, 要介護4 and 5 among them.
HELD_GRADES = ("support1", "support2", "care1", "care2", "care3")

# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex and each annuity test; each grade of HELD_GRADES at the three
# thresholds at once, which keeps their order; and each flag both ways.  Data refuses an
# issue age or an annuity_max that is not whole, a premium mode but monthly and a premium
# period but whole of life, so no fraction is read, no decode can round one, and the two
# texts are labels no formula reads.
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"annuity_test": "survival"}), (5, {"annuity_test": "state"}),
    *[(1, {"grade_waiver": g, "grade_lump": g, "grade_annuity": g}) for g in HELD_GRADES],
    *[(p, {flag: value}) for flag in ("company_limb", "dementia_rider", "waiting_1y")
      for p, value in ((1, True), (4, False))],
]

# The cells each decoded point is compared on, LTC_JP_S's own, which read the text or the
# number themselves, and the decodes here, each against S's reading of the text: the sex's
# row, the annuity test's flag and each threshold's share of the certified, S's
# grade_share at the point's grade.
DECODING_CELLS = ("policy_id", "issue_age", "sex", "lump_amount", "annuity_amount",
                  "grade_lump", "grade_annuity", "grade_waiver", "annuity_max",
                  "annuity_test", "rec_rate", "rec_rate_mth", "company_limb",
                  "dementia_rider", "dementia_amount", "mci_fraction", "waiting_1y",
                  "waiting_mths", "sel_lapse_lambda", "premium_mth_pp", "prem_mode",
                  "prem_period_type", "omega_age", "proj_len", "comm_init_pp")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_state_test": lambda s: s.annuity_test() == "state",
           "grade_share_w": lambda s: s.grade_share(s.grade_waiver()),
           "grade_share_l": lambda s: s.grade_share(s.grade_lump()),
           "grade_share_n": lambda s: s.grade_share(s.grade_annuity())}


def test_every_decode_is_ltc_jp_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``LTC_JP_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin
    into a copy of SEC's, as :func:`_twins` reads them.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels among them;
    each decode of :data:`DECODES` is S's reading of the text, the sex's row, the annuity
    test's flag and each threshold's share of the certified, its float by ``float.hex``;
    and the sex's row of the mortality table holds S's rate for that sex at every age of
    the table, at the age less the table's first, and its terminal age is S's
    ``omega_age``.  T1 and the splice see these through the cells that use them, at the
    values their points carry; this sees every value, on its own.
    """
    points = {i: (base, {**changes, "policy_id": f"LTC-8{i:05d}"})
              for i, (base, changes) in enumerate(DECODED, start=1)}
    s, sec = _twins(tmp_path, points, tag="decoded")
    found = []
    try:
        rates = s.Data.mort_table()["mort_rate"]
        array, last = sec.Data.mort_table_array(), sec.Data.mort_age_last()
        for label, (base, changes) in zip(points, DECODED):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), _point(sec, label)
            for cell in DECODING_CELLS:
                want, got = sp.cells[cell](), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                same = (type(got) is float and got.hex() == want.hex()
                        if type(want) is float else
                        got == want and type(got) is type(want))
                if not same:
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            row = p.sex_code()
            if int(last[row]) != sp.omega_age():
                found.append(f"{case}: row {row} ends at {last[row]}, S's omega_age "
                             f"{sp.omega_age()}")
            first = sec.Data.mort_age_first()
            for a in range(first, sp.omega_age() + 1):
                if float(array[row, a - first]) != float(rates.loc[(sp.sex(), a)]):
                    found.append(f"{case}: row {row} at age {a} is "
                                 f"{array[row, a - first]!r}")
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


def test_every_padded_array_holds_its_padding_and_no_reader_reads_it(sec_model):
    """The padding is NaN, and each array's readers read inside what the file holds alone,
    to the last key and past it.

    ``Data`` tables the mortality rates from the table's first age, 40 as shipped, and pads
    nothing below it (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`),
    to the table's last age, the lapse rates from policy year 0, and the annuity cohorts
    from ``z`` 0, as wide as one more than the most cohorts a point holds, and pads what no
    file holds with NaN, as its docstring says, so that a read past a check, were one
    lost, would make every number after it NaN rather than another key's value: M's ages
    past its own terminal age, 117 and 118; year 0; and each point's ``z`` 0 and each
    ``z`` past its count, every ``z`` of a point not in force.  Inside, nothing is NaN.

    The readers: a cohort is read at its ``z`` after ``proj_len()`` has held the point's
    cohorts to exactly 1 to its count, and 0 is read at every other ``z`` without a read,
    on every committed point at every ``z`` from -1 to 109, the full window's 1 and 108
    among them; the lapse rate is read at the policy year up to the table's last, 21, and
    at the last past it, on every committed point in every month of cover, so that the
    year past the last reads the last; and the mortality rate at the attained age, at most
    the sex's terminal age, in every month of cover.  Below the tables the readers refuse,
    naming the point
    (:func:`test_a_read_below_the_mortality_table_is_refused_naming_its_point`).
    """
    data = sec_model.Data
    mort, last = data.mort_table_array(), data.mort_age_last()
    first = data.mort_age_first()
    assert mort.shape == (2, int(last.max()) - first + 1) == (2, 79)
    assert (first, list(last)) == (40, [116, 118])
    assert np.isnan(mort[0, 117 - first:]).all()
    assert not np.isnan(mort[0, :117 - first]).any() and not np.isnan(mort[1]).any()
    lapse, last_year = data.lapse_table_array(), data.lapse_last_year()
    assert lapse.shape == (last_year + 1,) and last_year == 21 and np.isnan(lapse[0])
    assert not np.isnan(lapse[1:]).any()
    cohorts, held = data.ann_cohorts_array(), data.ann_cohorts_count()
    assert cohorts.shape == (len(held), int(held.max()) + 1) and int(held.max()) == 108
    assert np.isnan(cohorts[:, 0]).all() and int((held == 0).sum()) > 0
    for i, n in enumerate(held):
        assert np.isnan(cohorts[i, n + 1:]).all(), i
        assert not np.isnan(cohorts[i, 1:n + 1]).any(), i
    found, years = [], set()
    for key, label in zip(point_keys(sec_model), data.model_point_table().index):
        p = projection(sec_model, key)
        n = int(held[key])
        for z in range(-1, 110):
            want = float(cohorts[key, z]) if 1 <= z <= n else 0.0
            got = p.ann_coh_init(z)
            if got != want or type(got) is not float:
                found.append(f"point {label}: ann_coh_init({z}) is {got!r}, the array "
                             f"{want!r}")
        row = p.sex_code()
        for t in range(p.proj_len() + 1):
            a = p.age(t)
            if not p.is_active(t):
                continue
            y = p.policy_year(t)
            years.add(min(y, last_year + 1))
            if p.lapse_rate(t) != float(lapse[min(y, last_year)]):
                found.append(f"point {label}: lapse_rate({t}) in year {y}")
            if not first <= a <= int(last[row]) \
                    or p.mort_rate_base(t) != float(mort[row, a - first]):
                found.append(f"point {label}: mort_rate_base({t}) at age {a}")
    assert not found, found[:10]
    assert {last_year, last_year + 1} <= years, sorted(years)[-3:]


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# array, asked directly, is held from the table's first age (JPLIB-SEC-PLAN.md §4, *Decided
# at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, from its first, and pads
    nothing below it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), it is the
    shipped table's array, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first age moved; and the first point's frame is refused by name, as it was
    before, by ``proj_len()``'s check of the terminal age, its whole message held.
    The compiled model's array and the first point's frame are held alike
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
        _refused(p.result_cf, f"point_id {p.point_id()}: the terminal age for sex M, "
                              f"{116 + MOVED_AGES}, the last age mort_table.csv holds for "
                              f"the sex, is above omega_age_max, 118")
    finally:
        _release_all(model)
        model.close()


def _set_reference(model, ref, value):
    """Set ``ref`` on ``model``'s ``Projection``, or, named ``"Data.<name>"``, on its
    ``Data``, as the compiled refusals' child sets it."""
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports, the engine cells and Data's own cells read.  Every other Data cell is a
# vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "ann_cohorts", "mort_table", "lapse_table",
           "prevalence_table", "grade_share_table", "prevalence_params", "grade_shares")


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


def _vector_kinds():
    """The Data docstring's table of its vectors, as {cell: "int64", "float64", "int" or
    "float"}."""
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    kinds = {}
    for cells in _docstring_table(source, ("Cells", "dtype")):
        name = re.match(r"(\w+)\(\)", cells[0]).group(1)
        assert name not in kinds, name
        kinds[name] = cells[1]
    return kinds


def test_each_data_vector_is_the_int64_or_float64_its_docstring_states(sec_model):
    """Every ``Data`` cell but the readers is the int64 or float64 array, or the int or the
    float, that the Data docstring's table of its vectors states.

    That is what compiles to a typed memoryview or a C ``long long`` or ``double`` (the
    Data docstring): an array of bools, objects or text compiles as a Python object, and so
    does a check returned as a numpy int.  The typing guard, C3, finds that in the compiled
    model's declarations; this finds it in seconds, in every run, naming the cell.  And
    each vector is of R5's kind, int64 for ages, months, flags, codes, counts of rows and
    keys, float64 for counts of policies, amounts, rates, factors and shares, as the table
    states it: a month held as a float64 reads the same numbers, and compiled reads a
    double through ``int()``, Python arithmetic, which neither C3 nor C5 sees.  Every cell
    is in the table, and every cell the table names is a cell.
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


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points
    and ``[point, z]`` them by one more than the most cohorts a point holds, ``[sex, age]``
    the two sexes by the mortality table's ages, its first to its last, ``[sex]``,
    ``[policy year]`` the lapse table's last year and one, and ``scalar`` a number, and the
    vector must have that shape.  The From column must name only columns of the table the
    vector reads, the model point table or the annuity cohorts, or their values, and only
    files ``Data`` reads; and where it names one column alone, as read or ``0/1``, on a
    vector by point, the vector must be that column, element by element.  And the *Codes*
    table must list exactly the timings and the kinds, ``ALL`` last, each with the value
    the model's Reference of that name holds and the cell it is a code of.  A table the
    docutils build renders without a fault can still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    cohorts = data.ann_cohorts()
    ages = int(data.mort_age_last().max()) - data.mort_age_first() + 1
    shapes = {"[point]": (len(table),),
              "[point, z]": (len(table), int(data.ann_cohorts_count().max()) + 1),
              "[sex, age]": (2, ages), "[sex]": (2,),
              "[policy year]": (data.lapse_last_year() + 1,), "scalar": ()}
    sources = {"[point]": table, "[point, z]": cohorts}
    files = {data.model_point_file, data.ann_cohorts_file, data.mort_table_file,
             data.lapse_table_file, data.prevalence_file, data.grade_share_file}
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
        source_table = sources.get(shape)
        if source_table is None:
            continue
        known = set(source_table.columns) | {
            v for c in source_table.columns
            if not pd.api.types.is_numeric_dtype(source_table[c])
            for v in source_table[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0/1)?", came)
        if alone and shape == "[point]":
            cells = pd.to_numeric(source_table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes_ = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = sec_model.Projection.refs
    assert [c[0] for c in codes_] == [*TIMINGS, *KINDS, "ALL"], [c[0] for c in codes_]
    for code, value, meaning in codes_:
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
    outside :func:`jp_sec_support.reporting_cells` returns exactly an ``int``, a ``float``
    or a ``bool``.
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cell in space.cells.items()
                   if not cell.parameters and name not in reporting)
    assert {"point_id", "sex_code", "is_state_test", "grade_share_w", "grade_share_l",
            "grade_share_n", "issue_age", "annuity_max", "duration_mth_init", "omega_age",
            "company_limb", "dementia_rider", "waiting_1y", "policy_count",
            "pols_act_init"} <= set(names)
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
    size above the comment's, and the sample can hide one below it, mx2cy raising a size to
    the largest argument the sample passes, plus one (JPLIB-SEC-PLAN.md §4, *Settled by
    IncomeTerm's C step*).  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (omega_age_max + 1 - issue_age_min) +
    future_horizon_mth + 2``, the longest cover issued at the horizon, its month after,
    where C4's full sweep evaluates every cell of ``t``, and the month after that, which
    the roll-forward's residual reads there; ``z`` to ``12 * (instalments_max - 1) + 1``,
    the cohorts in payment at the valuation instant; and the care-state survival's ``k``
    to the same, the months a cohort is carried to its last instalment, beside an outer
    size of ``t`` and one, which no other 2-D cache has.  So ``t`` is 1,070, as
    JPLIB-SEC-PLAN.md §6.8's C list has it.  The two 2-D caches of ``t`` share one inner
    width, the kinds' 5, the wider, since gcc refuses two widths of one outer size and
    MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record --
    M8*); and the codes are dense from 0, ints, as the caches index them.  No cell takes
    an age, so none has a size: an age indexes ``Data``'s mortality table, and the
    prevalence is computed at the age.  A change to a bound or a size is derived again in
    the comment and here.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max + 1 - issue_age_min) + future_horizon_mth + 2",
                    "12 * (instalments_max - 1) + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, (*KINDS, "ALL")):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    years = proj["omega_age_max"] + 1 - proj["issue_age_min"]
    t = 12 * years + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS) + 1)
    z = 12 * (proj["instalments_max"] - 1) + 1
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "z": z, ("t", "k"): (t + 1, z)}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width, z) == (1070, 5, 109)


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the last month of
    the longest cover, a female point issued at 40 with ten instalments and every module
    on, covered to her terminal age, now or 120 months on, needs the limit the comment
    states in the export, and the reports and checks the sample runs in ascending ``t``
    less, from a script's top level (measured at M14).  The limit is four times the first,
    rounded up to the thousand.  No build can tell a lower limit above the reports' need:
    a limit of 1,000 builds the same model.  So this holds the limit, read from the
    sample's code, to the value derived from its comment's need, and holds the call before
    the import of the export.  A change to the need is measured again and written in the
    comment.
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


# What the C step's Data cannot hold, or a cell cannot take, as (case, the table's edit,
# the call, its arguments, the message): a point_id that is not a whole number below 2**53,
# which Data.point_id refuses when a refusal first names a point, here the anchor cell's
# twin moved past its cover; a timing past the codes, inside the caches' width and outside
# it, and a kind past the codes, outside it, each refused by the cell, as LTC_JP_S's are,
# ValueError and its message.
NOT_HELD_POINT = 1
NOT_HELD = [
    ("a label with a fraction",
     lambda t: _set("duration_mth", [NOT_HELD_POINT], 684)(t).rename(
         index={NOT_HELD_POINT: 1.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [1.5] "
     "is not"),
    ("a label of 2**53", lambda t: _set("duration_mth", [NOT_HELD_POINT], 684)(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing inside the width no cell takes", None, "pols_if_at", (0, 4),
     "invalid timing"),
    ("a timing no cell takes", None, "pols_if_at", (0, 5), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 5), "invalid kind"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor cell's twin, the table's first row, moved past its
    cover, a refusal of ``proj_len()``'s, which meets the label's own first.  A projection
    that names no point reads no label, and runs: point 10's.  And a timing or a kind past
    the codes is refused by the cell, as ``LTC_JP_S``'s are (:data:`NOT_HELD`), on point
    1: the timing 4 inside the width the kinds give the caches, in either engine, and
    compiled, a code past a cache raises ``IndexError`` instead, which the compiled
    refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[9]).result_cf()) == 576
    finally:
        _release_all(model)
        model.close()


# Where the incidence divides by zero, as (the S point, the columns changed, the
# prevalence's parameters set, the month): the twin of S point 2 with its waiver grade at
# support1, every certified life, share 1, under a prevalence whose ceiling is 1 at a slope
# of 2, which rounds to its ceiling from attained age 105, 2 (105 - 85.710591) being past
# 36.7, beyond which exp(-z) is below half an ulp of 1: at t = 600 the point is 105, and a
# year before, 104, where the prevalence is below 1.
ZERO_DIVISOR = (2, {"grade_waiver": "support1"}, {"prev_ceil": 1.0, "prev_beta": 2.0}, 600)


def _zero_divisor_edits():
    """The prevalence table of :data:`ZERO_DIVISOR`, as ``temp_inputs`` takes it."""
    return _prevalence_edits(ZERO_DIVISOR[2])


def test_the_incidence_raises_python_s_message_where_it_divides_by_zero(tmp_path):
    """Where a grade's prevalence is 1, each incidence at the grade raises Python's
    ``ZeroDivisionError``, written out, as ``LTC_JP_S``'s division raises it.

    The prevalence-to-incidence identity divides its slope term by ``1 - prev_G(x)``,
    which ``Data``'s ceiling, 1 or below, holds above 0 but at a ceiling of 1, at a grade
    every certified life is at, ``support1``, share 1, and an age where the logistic
    rounds to its ceiling (:data:`ZERO_DIVISOR`).  ``LTC_JP_S`` divides by zero there, and
    Python's words, ``float division by zero`` up to 3.13, were the E model's; a C
    division says ``float division``, so each incidence cell raises Python's words first,
    ``inc_rate``, ``inc_rate_w``, ``inc_rate_l`` and ``inc_rate_n``, and the compiled
    refusal test holds the compiled model to them.  On the twin of S point 2 with its
    waiver grade at ``support1``, read with its S row: at ``t = 600``, age 105, SEC's
    ``inc_rate_w``, the engine cell ``inc_rate`` at the grade, the monthly rate and the
    report raise the message, whole; S's ``inc_rate`` raises ``ZeroDivisionError`` there,
    in whatever words the Python gives it; and a year before, where the prevalence is
    below 1, SEC's ``inc_rate_w`` and ``inc_rate`` are S's ``inc_rate`` at the grade, by
    ``float.hex``.
    """
    s_point, changes, _, month = ZERO_DIVISOR
    s, sec = _twins(tmp_path, {1: (s_point, changes)}, edits=_zero_divisor_edits(),
                    tag="zero")
    try:
        s_p, p = s.Projection[1], projection(sec, point_keys(sec)[0])
        grade = changes["grade_waiver"]
        assert (p.age(month), p.age(month - 12)) == (105, 104)
        for call in (lambda: p.inc_rate_w(month), lambda: p.inc_rate(month, grade),
                     lambda: p.inc_rate_w_mth(month), p.result_cf):
            with pytest.raises(Exception) as excinfo:
                call()
            assert _raised(excinfo.value) == "ZeroDivisionError: float division by zero", (
                str(excinfo.value))
        with pytest.raises(Exception) as excinfo:
            s_p.inc_rate(month, grade)
        assert _raised(excinfo.value).startswith("ZeroDivisionError: "), str(excinfo.value)
        want = s_p.inc_rate(month - 12, grade).hex()
        assert p.inc_rate_w(month - 12).hex() == want
        assert p.inc_rate(month - 12, grade).hex() == want
    finally:
        _release_all(s)
        s.close()
        _release_all(sec)
        sec.close()


# ---------------------------------------------------------------------------
# The prevalence at every age (JPLIB-SEC-PLAN.md §6.8, *C*, as decided at the review of
# M14)
#
# prev_rate computes LTC_JP_S's logistic at the attained age it reads, with Python's own
# math.exp, which the registry admits in that cell alone ("python_calls"), so that the
# model reads the prevalence at every age E reads it at: under an omega_age_max past the
# shipped 118, at a slope the shipped table does not take, and past the frame.


# The terminal age the female table is carried to, and omega_age_max raised to, two years
# past the shipped 118.
OMEGA_PAST = 120

# A slope of the prevalence logistic the shipped table does not take, 10 a year, which
# Data accepts, any slope 0 or more being one: the prevalence goes from nothing to its
# ceiling within a year or two of age, and the exponent at the youngest age a committed
# frame reads, 38, before the issue of the point issued 13 months on, is
# 10 (85.710591 - 38) = 477, inside the floats.
PREV_STEEP = {"prev_beta": 10.0}


def _female_to(table, last=OMEGA_PAST):
    """The mortality table with its female rows carried to ``last``: each age from 118 to
    ``last - 1`` at the rate of 117, below 1, and ``last`` at the shipped terminal age's
    rate, 1, so that lives are in force past 118."""
    female = table["sex"] == "F"
    below = table[female & (table["age"] == 117)]
    end = table[female & (table["age"] == 118)]
    return pd.concat([table[~(female & (table["age"] == 118))],
                      *(below.assign(age=a) for a in range(118, last)),
                      end.assign(age=last)], ignore_index=True)


# The settings under which the prevalence is read where the shipped References and tables
# do not read it, as (case, the References set, the edits of the inputs, the S points whose
# twins are compared): omega_age_max raised to OMEGA_PAST with the female table carried to
# it (_female_to), on the three female points, issued at 40, 55 and 65, whose frames read
# the prevalence to 121 at t = proj_len(); and the slope of PREV_STEEP, on every point.
# The default run compares the first point's twin under each setting, the female point
# issued at 40, the longest frame and the youngest twin, and the full grid every other
# twin (J6).
PREVALENCE_SETTINGS = [
    ("omega_age_max at 120, the female table to 120", {"omega_age_max": OMEGA_PAST},
     {MORT: _female_to}, (7, 2, 5)),
    ("prev_beta at 10", {}, _prevalence_edits(PREV_STEEP), (7, 1, 2, 3, 4, 5, 6, 8)),
]


@pytest.mark.parametrize(
    "case, refs, edits, s_point",
    [pytest.param(case, refs, edits, p, id=f"{case}, point{p}",
                  marks=() if p == points[0] else FULL_ONLY)
     for case, refs, edits, points in PREVALENCE_SETTINGS for p in points])
def test_a_twin_is_s_where_the_prevalence_is_read_past_the_shipped_settings(
        tmp_path, case, refs, edits, s_point):
    """Each twin is ``LTC_JP_S``'s point, in every cell of S's, where the prevalence is read
    past what the shipped settings read: E's values (:data:`PREVALENCE_SETTINGS`).

    ``prev_rate`` computes the logistic at the attained age, as S's does, so neither a
    terminal age past 118 nor a slope the shipped table does not take moves a number.
    Under ``omega_age_max`` at 120, with the female table carried to 120
    (:func:`_female_to`), a female twin runs to her new terminal age, 972 months from 40,
    inside the caches, and reads the prevalence to 121 at ``t = proj_len()``; at a slope
    of 10 a year, which ``Data`` accepts, every twin projects, the exponent at 40 being
    457, inside the floats.  S and SEC each read the S point alone, and its twin, on the
    same tables (:func:`_twins`), the References set on SEC's, which S has none of; SEC's
    twin is S's in every report column and every cell of S's, at every argument S's sweep
    caches, to 1e-9, as the splice compares a twin (:func:`_continues_s`), and its
    ``prev_rate`` is S's by ``float.hex`` in every month of the frame and the month after
    it.  The default run compares the female point issued at 40 under each setting, and
    ``JPLIB_SEC_FULL=1`` every other twin.  The compiled model is held to modelx under
    each, by the compiled test of the same settings.
    """
    s, sec = _twins(tmp_path, {1: (s_point, {})}, edits=edits, tag="settings")
    try:
        for ref, value in refs.items():
            setattr(sec.Projection, ref, value)
        s_p, p = s.Projection[1], projection(sec, point_keys(sec)[0])
        n = p.proj_len()
        assert n == s_p.proj_len(), (n, s_p.proj_len())
        if "omega_age_max" in refs:
            assert p.age(n) == refs["omega_age_max"] + 1 and p.sex() == "F", case
        _sweep_s(s_p)
        found = _continues_s(s_p, p, 0)
        found += [f"prev_rate({t}) at age {p.age(t)}" for t in range(n + 1)
                  if p.prev_rate(t).hex() != s_p.prev_rate(t).hex()]
        assert not found, found[:20]
    finally:
        _release_all(s)
        s.close()
        _release_all(sec)
        sec.close()


def test_the_prevalence_is_s_logistic_at_every_age_a_committed_frame_reads(sec_model,
                                                                         tmp_path):
    """On every committed point, ``prev_rate`` and ``prev_slope`` are ``LTC_JP_S``'s
    logistic and its derivative at the attained age, in every month of the frame and the
    month after it, at the shipped slope and at a slope of 10 a year.

    ``LTC_JP_S`` reads the prevalence at the attained age alone, ``prev_ceil / (1 +
    exp(-prev_beta (x - prev_x_mid)))``, and its slope as ``prev_beta prev (1 - prev /
    prev_ceil)``, and so does this model, from ``Data``'s three floats.  Each is computed
    here in S's operations and order and compared by ``float.hex``, at every age a
    committed frame reads, the ages before issue that a point issued after the valuation
    date reads among them, 38 the youngest, and 119 at ``t = proj_len()`` the oldest: on
    the committed points as shipped, and read again under the slope of
    :data:`PREV_STEEP`, where the exponent reaches 477 at 38 and every frame projects.  A
    clamp, a table or a range on the exponent would part from S's here, at the slope, or
    at an age a twin does not read.
    """
    steep = mx.read_model(_sec_inputs(tmp_path, _committed(),
                                      edits=_prevalence_edits(PREV_STEEP)),
                          name=_name("steep"))
    found, ages = [], set()
    try:
        for model in (sec_model, steep):
            data = model.Data
            ceil, beta, x_mid = data.prev_ceil(), data.prev_beta(), data.prev_x_mid()
            for key, label in zip(point_keys(model), data.model_point_table().index):
                p = projection(model, key)
                for t in range(p.proj_len() + 1):
                    a = p.age(t)
                    ages.add(a)
                    rate = ceil / (1.0 + math.exp(-beta * (a - x_mid)))
                    slope = beta * rate * (1.0 - rate / ceil)
                    if (p.prev_rate(t).hex(), p.prev_slope(t).hex()) != (rate.hex(),
                                                                          slope.hex()):
                        found.append(f"prev_beta {beta}, point {label}: prev_rate({t}), "
                                     f"age {a}")
                if model is steep:
                    _release(model, key)
        assert data.prev_beta() == PREV_STEEP["prev_beta"]
    finally:
        _release_all(steep)
        steep.close()
    assert not found, found[:20]
    assert (min(ages), max(ages)) == (38, 119), (min(ages), max(ages))


# The prevalence's cells asked past the frame, as (the S point, the month, the attained
# age there): the twin of the female point issued at 55, whose frame runs 768 months to
# her terminal age, 118, at t = 780, age 120, a year past 119, the age at t = proj_len(),
# the last a frame reads.
PAST_THE_FRAME = (2, 780, 120)


def _past_the_frame_calls(grades):
    """The calls :data:`PAST_THE_FRAME` asks, as (cell, arguments): ``prev_rate``,
    ``prev_slope``, and ``prev_grade`` at each of ``grades``."""
    _, month, _ = PAST_THE_FRAME
    return [("prev_rate", (month,)), ("prev_slope", (month,)),
            *[("prev_grade", (month, grade)) for grade in grades]]


def test_the_prevalence_answers_past_the_frame_as_s_does(tmp_path):
    """``prev_rate``, ``prev_slope`` and ``prev_grade`` answer past the frame with
    ``LTC_JP_S``'s numbers (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*: no number
    moved on a frame ``proj_len()`` accepts, and a cell called on its own past it is named
    where it moves).

    ``LTC_JP_S`` computes the logistic at any age, its slope and each grade's prevalence
    from it, and so does this model, with no table of ages to run past
    (:data:`PAST_THE_FRAME`).  On the twin of the female point issued at 55, read with the
    S point alone (:func:`_twins`), at ``t = 780``, attained age 120, a year past the
    frame's month after, each is S's by ``float.hex``, ``prev_grade`` at every grade the
    grade table holds.  The compiled model is held to modelx at the same calls
    (:func:`test_the_compiled_prevalence_answers_past_the_frame_as_modelx_does`).
    """
    s_point, month, age = PAST_THE_FRAME
    s, sec = _twins(tmp_path, {1: (s_point, {})}, tag="past_frame")
    try:
        s_p, p = s.Projection[1], projection(sec, point_keys(sec)[0])
        assert p.age(month) == s_p.age(month) == age and month > p.proj_len() + 1
        grades = list(sec.Data.grade_shares().index)
        assert len(grades) == 5, grades
        found = [f"{cell}{args}: {p.cells[cell](*args)!r}, S {s_p.cells[cell](*args)!r}"
                 for cell, args in _past_the_frame_calls(grades)
                 if p.cells[cell](*args).hex() != s_p.cells[cell](*args).hex()]
        assert not found, found
    finally:
        _release_all(s)
        s.close()
        _release_all(sec)
        sec.close()


# ---------------------------------------------------------------------------
# C4's also
#
# The spec's c4_also, _ltc_c4_also, which C4 passes on every compiled comparison, asks
# what the full sweep leaves unasked.  TestTheSplice holds it to what each row takes in
# modelx (test_the_c4_comparisons_ask_every_code_on_every_row), with these.


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _ltc_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that
# (test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _LTC_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code: each of a
    month and a timing or a kind, read from the space, so that such a cell added later,
    under whatever name, is held with the others."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"
            and cells.parameters[1] in ("timing", "kind")}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {size[1] for key, size in sizes.items()
                if isinstance(size, tuple) and key[1] in ("timing", "kind")}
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
    """A stand-in for a point, which records what :func:`_ltc_c4_also` asks of each cell
    of a code, the arguments of each call, over the point's frame; its References and its
    frame are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M13 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    LTC_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# LTC_JP_SEC's fingerprint, frozen from the model as M13 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: LTC_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 684, "months": (0, 170, 341, 512, 683),
        "result_cf": {
            "pols_if": (145.9334385470163, 1.0, (
                1.0, 0.38714113894090063, 0.061132025804850734, 3.076940290766597e-05,
                0.0)),
            "pols_act": (137.86924196994212, 1.0, (
                1.0, 0.3637820203617424, 0.03715065235141826, 2.2925430915677627e-05, 0.0)),
            "care_w": (8.064196577074185, 0.04124937798279367, (
                0.0, 0.023359118579158237, 0.023981373453432476, 7.84397199198834e-06,
                0.0)),
            "care_l": (5.703986155596432, 0.02880361707502231, (
                0.0, 0.016474646102019565, 0.0174100264691369, 6.00982051143738e-06, 0.0)),
            "care_n": (3.7154369809115035, 0.018384215835250704, (
                0.0, 0.010885091904628883, 0.011524645462006013, 4.316376899338437e-06,
                0.0)),
            "premiums": (1585496.2826543346, 11500.0, (
                11500.0, 4183.493234160038, 427.23250204131, 0.2636424555302927, 0.0)),
            "claims_lump": (335571.3817497015, 1712.593544885845, (
                33.511243679118216, 955.5205293951775, 1017.7153085076974,
                1.6238238760869959, 0.0)),
            "claims_annuity": (215272.5922809877, 1144.3222252432631, (
                4.481188417130692, 658.3096258373894, 674.3704970789187,
                0.36347276656992017, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (60115.457763080616, 20250.0, (
                20250.0, 111.25218902400222, 20.193298371035016, 0.01168306455001623, 0.0)),
            "claim_expenses": (2353.2239052577333, 12.390341118503601, (
                0.09319530960795279, 7.07844776430354, 7.315946323170484,
                0.005735312848227662, 0.0)),
            "commissions": (250611.16309123317, 207000.0, (
                207000.0, 125.50479702480114, 12.8169750612393, 0.007909273665908781, 0.0)),
            "net_cf": (721572.4638640737, 215788.08562740585, (
                -215788.08562740585, 2325.827645114364, -1305.1795233007508,
                -1.748981838190776, 0.0)),
        },
        "result_pols": {
            "pols_if": (145.9334385470163, 1.0, (
                1.0, 0.38714113894090063, 0.061132025804850734, 3.076940290766597e-05,
                0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (137.86924196994212, 1.0, (
                1.0, 0.3637820203617424, 0.03715065235141826, 2.2925430915677627e-05, 0.0)),
            "pols_death": (0.3843699221491762, 0.0015613770243535626, (
                0.0005726493079522905, 0.0009220959544256668, 0.0011854377217564134,
                2.0162774994688784e-06, 0.0)),
            "pols_lapse": (0.6040453150052009, 0.007823814363798517, (
                0.007823814363798517, 0.0013884613443930513, 9.209639894210519e-05,
                5.455372665057307e-08, 0.0)),
            "pols_term": (0.011584762845623153, 7.277327621866014e-05, (
                0.0, 4.471268696214372e-05, 3.718995230665353e-05, 1.6153182829195345e-09,
                0.0)),
            "pols_entry_w": (0.15126607813307177, 0.0007731284857005363, (
                1.574191607933737e-05, 0.00044691711465761247, 0.00043383899601412955,
                7.15301882584536e-07, 0.0)),
            "pols_entry_l": (0.11185712724990049, 0.0005708645149619483, (
                1.1170414559706072e-05, 0.0003185068431317258, 0.00033923843616923247,
                5.41274625362332e-07, 0.0)),
            "pols_entry_n": (0.07760876359106615, 0.0003952733422816745, (
                7.468647361884486e-06, 0.00021370898813419158, 0.0002470330585203802,
                3.8482181550438233e-07, 0.0)),
            "ann_count": (0.35878765380164623, 0.001907203708738772, (
                7.468647361884486e-06, 0.0010971827097289823, 0.0011239508284648645,
                6.057879442832003e-07, 0.0)),
            "mort_rate": (140.9806947, 1.0, (
                0.006849999999999999, 0.0254195375, 0.1195666125, 0.3153878625, 1.0)),
            "lapse_rate": (25.32, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.42128557337833, 0.8426947562698015, (
                0.00013404497471647286, 0.010311377454994476, 0.09310784721378357,
                0.26233461455058127, 0.8426947562698015)),
        },
    },
    2: {"rows": 768, "months": (0, 191, 383, 575, 767),
        "result_cf": {
            "pols_if": (181.88113057665444, 1.0, (
                1.0, 0.4094768484437436, 0.1411494725959233, 0.0007345760079849625, 0.0)),
            "pols_act": (170.9923945245426, 1.0, (
                1.0, 0.39805248046079766, 0.08946495600170103, 0.00038834092429294555,
                0.0)),
            "care_w": (10.888736052111842, 0.05367261079708086, (
                0.0, 0.01142436798294593, 0.05168451659422228, 0.000346235083692017, 0.0)),
            "care_l": (7.616092816272311, 0.03699508152728334, (
                0.0, 0.008019577681059589, 0.03588886401421671, 0.0002758485382905324,
                0.0)),
            "care_n": (4.830246043006497, 0.022945963569822328, (
                0.0, 0.005265038579780713, 0.022345333075059228, 0.0002000303043741354,
                0.0)),
            "premiums": (2171603.4104616907, 12700.0, (
                12700.0, 5055.26650185213, 1136.2049412216031, 4.931929738520409, 0.0)),
            "claims_lump": (356027.66518476297, 1699.4751792659686, (
                12.225789732467307, 439.7421097023426, 1447.336025479032,
                19.820591045543345, 0.0)),
            "claims_annuity": (275258.9214104067, 1385.2999910267138, (
                1.6358608674348785, 266.2337405860729, 1194.5329537817775,
                11.763365641079549, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (71564.21909429476, 20250.0, (
                20250.0, 118.84747724648307, 48.03766129340231, 0.29314420695872256, 0.0)),
            "claim_expenses": (2887.2037870613276, 14.376625223999229, (
                0.034008490116069504, 2.951518021054511, 12.366667990646532,
                0.13106236541823515, 0.0)),
            "commissions": (289371.51733931847, 228600.0, (
                228600.0, 151.6579950555639, 34.08614823664809, 0.14795789215561225, 0.0)),
            "net_cf": (1176493.883645847, 236163.89565909002, (
                -236163.89565909002, 4075.8336612406133, -1600.154515559903,
                -27.224191412635054, 0.0)),
        },
        "result_pols": {
            "pols_if": (181.88113057665444, 1.0, (
                1.0, 0.4094768484437436, 0.1411494725959233, 0.0007345760079849625, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (170.9923945245426, 1.0, (
                1.0, 0.39805248046079766, 0.08946495600170103, 0.00038834092429294555,
                0.0)),
            "pols_death": (0.2741301153950919, 0.00136491101229236, (
                0.00014674381061667785, 0.00022910565615322952, 0.0011282512806666737,
                3.084746197352101e-05, 0.0)),
            "pols_lapse": (0.7055907980565707, 0.00782722666333246, (
                0.00782722666333246, 0.0015227969253321237, 0.00022414685343052972,
                9.458333720877612e-07, 0.0)),
            "pols_term": (0.020279086548336864, 0.00011279685182072898, (
                0.0, 5.028141189517658e-06, 9.599932884487197e-05, 6.544888063222125e-07,
                0.0)),
            "pols_entry_w": (0.1582154032057365, 0.00076604443587094, (
                5.738715017862658e-06, 0.00020633379109720278, 0.0006278453064029372,
                8.039965291824084e-06, 0.0)),
            "pols_entry_l": (0.118675888394921, 0.0005664917264219895, (
                4.075263244155769e-06, 0.0001465807032341142, 0.000482445341826344,
                6.606863681847782e-06, 0.0)),
            "pols_entry_n": (0.08341362502640651, 0.00039506572876316115, (
                2.726434779058131e-06, 9.809444299551264e-05, 0.0003441604751824664,
                5.1077817852159035e-06, 0.0)),
            "ann_count": (0.4587648690173446, 0.0023088333183778563, (
                2.726434779058131e-06, 0.0004437229009767881, 0.0019908882563029625,
                1.960560940179925e-05, 0.0)),
            "mort_rate": (106.34355465000002, 1.0, (
                0.0017594875, 0.0063750000000000005, 0.0550188375, 0.2049196, 1.0)),
            "lapse_rate": (27.840000000000003, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (90.74229034041838, 0.8432910140628302, (
                4.890315892986923e-05, 0.004381458667986513, 0.055000100986707254,
                0.17283108036888514, 0.8432910140628302)),
        },
    },
    3: {"rows": 564, "months": (0, 140, 281, 422, 563),
        "result_cf": {
            "pols_if": (108.22819131619339, 1.0, (
                1.0, 0.34552672906573295, 0.01669348879090068, 3.99541134545936e-06, 0.0)),
            "pols_act": (96.3770278877403, 1.0, (
                1.0, 0.2752160028412089, 0.008973976279821253, 3.99541134545936e-06, 0.0)),
            "care_w": (11.851163428453102, 0.07080369285532366, (
                0.0, 0.07031072622452407, 0.007719512511079428, 0.0, 0.0)),
            "care_l": (8.458747969098946, 0.04988993850138057, (
                0.0, 0.049542133448244, 0.005890047484373348, 0.0, 0.0)),
            "care_n": (5.6011066902536495, 0.03251412407427511, (
                0.0, 0.03238172083655414, 0.004114212801572422, 0.0, 0.0)),
            "premiums": (1686597.988035455, 17500.0, (
                17500.0, 4816.280049721156, 157.04458489687192, 0.06991969854553881, 0.0)),
            "claims_lump": (354270.7129366248, 1974.758789386279, (
                799.2434849567929, 1769.851085985827, 259.5763990619906,
                0.21282876305866852, 0.0)),
            "claims_annuity": (325674.94785952126, 2020.485009874942, (
                159.46288217779568, 1795.1364295405033, 244.56864313831235,
                0.042611429197826886, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (48883.101048379634, 20250.0, (
                20250.0, 96.37330863636025, 5.246609188783597, 0.0014149776808640817, 0.0)),
            "claim_expenses": (3599.634681170906, 21.77427205575688, (
                3.3269660638736127, 19.384097961135428, 2.6870130238075793,
                0.0008871671509618953, 0.0)),
            "commissions": (359627.43547758396, 315000.0, (
                315000.0, 144.48840149163468, 4.711337546906157, 0.002097590956366164,
                0.0)),
            "net_cf": (594542.1560321745, 318712.03333319846, (
                -318712.03333319846, 991.0467261056949, -359.7454170629285,
                -0.18992022949914872, 0.0)),
        },
        "result_pols": {
            "pols_if": (108.22819131619339, 1.0, (
                1.0, 0.34552672906573295, 0.01669348879090068, 3.99541134545936e-06, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (96.3770278877403, 1.0, (
                1.0, 0.2752160028412089, 0.008973976279821253, 3.99541134545936e-06, 0.0)),
            "pols_death": (0.5291940361486198, 0.0026514622255222617, (
                0.0014466531075791281, 0.002328963439071203, 0.000566867053108497,
                3.022558946925774e-07, 0.0)),
            "pols_lapse": (0.4562406590179876, 0.007812675162326959, (
                0.007812675162326959, 0.0010442684580090809, 2.1983203599002318e-05,
                9.36232860614974e-09, 0.0)),
            "pols_term": (0.014565304833392198, 0.00013341129905191553, (
                0.0, 0.00011628718335978044, 1.2422542274391295e-05, 0.0, 0.0)),
            "pols_entry_w": (0.23965925658786852, 0.0013490964069120522, (
                0.0005669165936429329, 0.0012081647082793445, 0.00016058087830722484,
                1.5084713118573455e-07, 0.0)),
            "pols_entry_l": (0.17713535646831244, 0.0009873793946931395, (
                0.0003996217424783965, 0.0008849255429929135, 0.0001297881995309953,
                1.0641438152933426e-07, 0.0)),
            "pols_entry_n": (0.12285063022201027, 0.000677424721584464, (
                0.0002657714702963261, 0.000607104179367285, 9.821416057076726e-05,
                7.101904866304482e-08, 0.0)),
            "ann_count": (0.5427915797658688, 0.0033674750164582367, (
                0.0002657714702963261, 0.002991894049234172, 0.00040761440523052057,
                7.101904866304482e-08, 0.0)),
            "mort_rate": (139.71060765, 1.0, (
                0.0172050625, 0.0566115, 0.1767396, 0.38254455, 1.0)),
            "lapse_rate": (21.72, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.24288110088628, 0.8426947562698015, (
                0.004795460909740758, 0.03587722696771151, 0.14416317450912078,
                0.3196097893157469, 0.8426947562698015)),
        },
    },
    4: {"rows": 864, "months": (0, 215, 431, 647, 863),
        "result_cf": {
            "pols_if": (191.52186327372553, 1.0, (
                1.0, 0.36630831587590523, 0.12799790091885338, 0.0003240682407789203, 0.0)),
            "pols_act": (187.01527949853076, 1.0, (
                1.0, 0.3661600716386228, 0.10494763559408818, 0.00019575399886273776, 0.0)),
            "care_w": (4.506583775194738, 0.02397831163359577, (
                0.0, 0.00014824423728242723, 0.023050265324765205, 0.00012831424191618257,
                0.0)),
            "care_l": (3.1944129554499976, 0.01679854467245063, (
                0.0, 0.00010082505158107441, 0.016075373565756536, 0.00010050873584523176,
                0.0)),
            "care_n": (2.0894688793677063, 0.010799466453383009, (
                0.0, 6.240266711998564e-05, 0.01031075002746327, 7.32042406599375e-05,
                0.0)),
            "premiums": (1290405.4285398624, 6900.0, (
                6900.0, 2526.5044943064972, 724.1386855992084, 1.3507025921528906, 0.0)),
            "claims_lump": (193658.20003570116, 1028.1335189842189, (
                0.4395922321491527, 4.551230980295862, 852.165300137622, 11.262311663478494,
                0.0)),
            "claims_annuity": (80897.82768797301, 449.22397985465636, (
                0.03922641617438839, 2.168357858472083, 366.49143631990205,
                3.049495097654944, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (75040.97892257926, 20250.0, (
                20250.0, 108.45514043514791, 45.33054480196623, 0.13728063858157713, 0.0)),
            "claim_expenses": (1333.9865128258311, 7.328855613156903, (
                0.0012229839224284428, 0.03468985819806081, 6.001418454228145,
                0.05688920815981763, 0.0)),
            "commissions": (160534.0446110713, 124200.0, (
                124200.0, 75.79513482919491, 21.724160567976252, 0.040521077764586716,
                0.0)),
            "net_cf": (778940.3907697116, 137550.48004163225, (
                -137550.48004163225, 2335.499940345189, -567.5741746824862,
                -13.19579509348653, 0.0)),
        },
        "result_pols": {
            "pols_if": (191.52186327372553, 1.0, (
                1.0, 0.36630831587590523, 0.12799790091885338, 0.0003240682407789203, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (187.01527949853076, 1.0, (
                1.0, 0.3661600716386228, 0.10494763559408818, 0.00019575399886273776, 0.0)),
            "pols_death": (0.24593249485870128, 0.0009304451067099399, (
                0.00012982082574039663, 0.000249763281859746, 0.0007419254559674596,
                1.6156092342187153e-05, 0.0)),
            "pols_lapse": (0.7479212672259874, 0.007827402436424616, (
                0.007827402436424616, 0.0014012987520531338, 0.0002639167475430229,
                4.7301251186009666e-07, 0.0)),
            "pols_term": (0.006146237915312935, 3.925668097669598e-05, (
                0.0, 2.3774704046935933e-07, 3.207688606058902e-05, 1.1601121357335093e-07,
                0.0)),
            "pols_entry_w": (0.08734233294249717, 0.00046561435388563536, (
                2.0625395421448188e-07, 2.138891102190922e-06, 0.0003892337781324871,
                4.768358728677596e-06, 0.0)),
            "pols_entry_l": (0.06455273334523372, 0.0003427111729947396, (
                1.4653074404971758e-07, 1.517076993431954e-06, 0.000284055100045874,
                3.7541038878261646e-06, 0.0)),
            "pols_entry_n": (0.04477275051104347, 0.00023669435254023905, (
                9.806604043597098e-08, 1.0139684225974756e-06, 0.00019429534809580891,
                2.7818415451578654e-06, 0.0)),
            "ann_count": (0.20224456921993253, 0.0011230599496366408, (
                9.806604043597098e-08, 5.4208946461802074e-06, 0.0009162285907997551,
                7.62373774413736e-06, 0.0)),
            "mort_rate": (141.59251335, 1.0, (
                0.0015567375, 0.0081455625, 0.050575, 0.24381603750000003, 1.0)),
            "lapse_rate": (30.72000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.41373559466344, 0.8426947562698015, (
                1.758368928596611e-06, 4.97120467967616e-05, 0.03045554171410669,
                0.20150897483547536, 0.8426947562698015)),
        },
    },
    5: {"rows": 648, "months": (0, 161, 323, 485, 647),
        "result_cf": {
            "pols_if": (150.56951544106926, 1.0, (
                1.0, 0.4355434603764369, 0.07941608741645771, 0.00022364207197820614, 0.0)),
            "pols_act": (133.60159933636467, 1.0, (
                1.0, 0.37795459683077115, 0.038800107952730555, 0.0001305874340980048,
                0.0)),
            "care_w": (16.967916104704567, 0.08414715699713117, (
                0.0, 0.05758886354566573, 0.04061597946372716, 9.305463788020136e-05, 0.0)),
            "care_l": (12.084946619312877, 0.05917974297315896, (
                0.0, 0.04021409524506149, 0.03010660976520581, 7.490126238936251e-05, 0.0)),
            "care_n": (6.23695016442287, 0.02913020438673257, (
                0.0, 0.020615443640042884, 0.01575605587378916, 4.936279257172436e-05,
                0.0)),
            "premiums": (1857062.230775469, 13900.0, (
                13900.0, 5253.568895947719, 539.3215005429547, 1.8151653339622666, 0.0)),
            "claims_lump": (523661.8338539226, 2419.8756701388133, (
                424.1951060251275, 1794.4956706103746, 1121.6887042979195,
                7.774115057666389, 0.0)),
            "claims_annuity": (360415.82689306885, 1780.602686622157, (
                56.62676399579368, 1192.241260821429, 872.1621515264146, 3.2316871366123228,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (61405.69766668596, 20250.0, (
                20250.0, 123.92227139777137, 25.716047184042605, 0.08324314256821942, 0.0)),
            "claim_expenses": (3876.2349471987786, 18.82190696181747, (
                1.1788815433401598, 12.926169957862532, 9.137499103216655,
                0.039887584567880004, 0.0)),
            "commissions": (301131.5202532879, 250200.0, (
                250200.0, 157.60706687843157, 16.179645016288642, 0.054454960018867994,
                0.0)),
            "net_cf": (606571.1171613049, 257032.00075156425, (
                -257032.00075156425, 1972.3764562818499, -1505.562546584927,
                -9.368222547471413, 0.0)),
        },
        "result_pols": {
            "pols_if": (150.56951544106926, 1.0, (
                1.0, 0.4355434603764369, 0.07941608741645771, 0.00022364207197820614, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (133.60159933636467, 1.0, (
                1.0, 0.37795459683077115, 0.038800107952730555, 0.0001305874340980048,
                0.0)),
            "pols_death": (0.38904321634610484, 0.0020284538883803566, (
                0.00033092574826454313, 0.000822630376526825, 0.0014368137063109846,
                1.1800034410778276e-05, 0.0)),
            "pols_lapse": (0.5911434671760096, 0.007824267884684677, (
                0.007824267884684677, 0.0014420422512578107, 9.635769801243335e-05,
                3.1524217023028305e-07, 0.0)),
            "pols_term": (0.01981331647788617, 0.0001136031856890746, (
                0.0, 6.988478051198138e-05, 5.1957902281415914e-05, 7.974977566000192e-08,
                0.0)),
            "pols_entry_w": (0.23241224251130607, 0.0010896008584177456, (
                0.0001996901754087292, 0.000832874210817271, 0.00045127346720717423,
                3.2371663203388817e-06, 0.0)),
            "pols_entry_l": (0.17455394461797422, 0.0008066252233796045, (
                0.0001413983686750425, 0.0005981652235367915, 0.0003738962347659731,
                2.5913716858887963e-06, 0.0)),
            "pols_entry_n": (0.12722264698270855, 0.0005822207356419462, (
                9.437793999298947e-05, 0.00040916451351491614, 0.0003076323971711639,
                2.0233098325030057e-06, 0.0)),
            "ann_count": (0.6006930448217814, 0.0029676711443702617, (
                9.437793999298947e-05, 0.001987068768035715, 0.0014536035858773576,
                5.3861452276872044e-06, 0.0)),
            "mort_rate": (106.03266855000001, 1.0, (
                0.0039625, 0.0181215625, 0.1009673625, 0.24855387499999998, 1.0)),
            "lapse_rate": (24.240000000000002, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (90.72594771630072, 0.8432910140628302, (
                0.0016967804241005099, 0.018156968127212406, 0.09099173284545561,
                0.20906475039784886, 0.8432910140628302)),
        },
    },
    6: {"rows": 684, "months": (0, 170, 341, 512, 683),
        "result_cf": {
            "pols_if": (145.9334385470163, 1.0, (
                1.0, 0.38714113894090063, 0.061132025804850734, 3.076940290766597e-05,
                0.0)),
            "pols_act": (137.86924196994212, 1.0, (
                1.0, 0.3637820203617424, 0.03715065235141826, 2.2925430915677627e-05, 0.0)),
            "care_w": (8.064196577074185, 0.04124937798279367, (
                0.0, 0.023359118579158237, 0.023981373453432476, 7.84397199198834e-06,
                0.0)),
            "care_l": (5.703986155596432, 0.02880361707502231, (
                0.0, 0.016474646102019565, 0.0174100264691369, 6.00982051143738e-06, 0.0)),
            "care_n": (3.7154369809115035, 0.018384215835250704, (
                0.0, 0.010885091904628883, 0.011524645462006013, 4.316376899338437e-06,
                0.0)),
            "premiums": (1792300.1456092475, 13000.0, (
                13000.0, 4729.1662647026515, 482.9584805684374, 0.29803060190380914, 0.0)),
            "claims_lump": (335571.3817497015, 1712.593544885845, (
                33.511243679118216, 955.5205293951775, 1017.7153085076974,
                1.6238238760869959, 0.0)),
            "claims_annuity": (215272.5922809877, 1144.3222252432631, (
                4.481188417130692, 658.3096258373894, 674.3704970789187,
                0.36347276656992017, 0.0)),
            "claims_dementia": (47672.970538297945, 245.86115459812433, (
                0.0, 126.09500478656285, 159.14384056579198, 0.2378242433933535, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (60115.457763080616, 20250.0, (
                20250.0, 111.25218902400222, 20.193298371035016, 0.01168306455001623, 0.0)),
            "claim_expenses": (2569.9192258863604, 13.507891821222348, (
                0.09319530960795279, 7.651606876969735, 8.039327416651357,
                0.006816332136379269, 0.0)),
            "commissions": (283299.57566835056, 234000.0, (
                234000.0, 141.87498794107952, 14.488754417053121, 0.008940918057114274,
                0.0)),
            "net_cf": (847798.248382943, 241288.08562740585, (
                -241288.08562740585, 2728.46232084147, -1410.9925457887102,
                -1.9545305988899702, 0.0)),
        },
        "result_pols": {
            "pols_if": (145.9334385470163, 1.0, (
                1.0, 0.38714113894090063, 0.061132025804850734, 3.076940290766597e-05,
                0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (137.86924196994212, 1.0, (
                1.0, 0.3637820203617424, 0.03715065235141826, 2.2925430915677627e-05, 0.0)),
            "pols_death": (0.3843699221491762, 0.0015613770243535626, (
                0.0005726493079522905, 0.0009220959544256668, 0.0011854377217564134,
                2.0162774994688784e-06, 0.0)),
            "pols_lapse": (0.6040453150052009, 0.007823814363798517, (
                0.007823814363798517, 0.0013884613443930513, 9.209639894210519e-05,
                5.455372665057307e-08, 0.0)),
            "pols_term": (0.011584762845623153, 7.277327621866014e-05, (
                0.0, 4.471268696214372e-05, 3.718995230665353e-05, 1.6153182829195345e-09,
                0.0)),
            "pols_entry_w": (0.15126607813307177, 0.0007731284857005363, (
                1.574191607933737e-05, 0.00044691711465761247, 0.00043383899601412955,
                7.15301882584536e-07, 0.0)),
            "pols_entry_l": (0.11185712724990049, 0.0005708645149619483, (
                1.1170414559706072e-05, 0.0003185068431317258, 0.00033923843616923247,
                5.41274625362332e-07, 0.0)),
            "pols_entry_n": (0.07760876359106615, 0.0003952733422816745, (
                7.468647361884486e-06, 0.00021370898813419158, 0.0002470330585203802,
                3.8482181550438233e-07, 0.0)),
            "ann_count": (0.35878765380164623, 0.001907203708738772, (
                7.468647361884486e-06, 0.0010971827097289823, 0.0011239508284648645,
                6.057879442832003e-07, 0.0)),
            "mort_rate": (140.9806947, 1.0, (
                0.006849999999999999, 0.0254195375, 0.1195666125, 0.3153878625, 1.0)),
            "lapse_rate": (25.32, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.42128557337833, 0.8426947562698015, (
                0.00013404497471647286, 0.010311377454994476, 0.09310784721378357,
                0.26233461455058127, 0.8426947562698015)),
        },
    },
    7: {"rows": 948, "months": (0, 236, 473, 710, 947),
        "result_cf": {
            "pols_if": (216.30076362959682, 1.0, (
                1.0, 0.3547234113624293, 0.16097241873145995, 0.0026257771604137263, 0.0)),
            "pols_act": (210.77171194360088, 1.0, (
                1.0, 0.35446516621982666, 0.1410838983357475, 0.001405341148152686, 0.0)),
            "care_w": (5.529051685995921, 0.02751099606363015, (
                0.0, 0.00025824514260265786, 0.019888520395712442, 0.0012204360122610404,
                0.0)),
            "care_l": (3.5243499269018086, 0.017192742183503612, (
                0.0, 0.00015894661321286008, 0.01243214853923042, 0.0008767329588546042,
                0.0)),
            "care_n": (1.8188482105437218, 0.00852057639080167, (
                0.0, 7.841476815937019e-05, 0.006344309995591577, 0.0005126248617267854,
                0.0)),
            "premiums": (1138167.2444954447, 5400.0, (
                5400.0, 1914.111897587064, 761.8530510130365, 7.588842200024504, 0.0)),
            "claims_lump": (73296.82560401734, 352.9552692786131, (
                0.0, 3.144332218217013, 263.62101290216, 20.95264196664838, 0.0)),
            "claims_annuity": (38759.54199789592, 191.78629912138422, (
                0.0, 1.587995420080581, 134.96980716831098, 11.60189275649881, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (83953.87282481437, 20250.0, (
                20250.0, 107.13613204970339, 59.32326642506139, 1.180752648140745, 0.0)),
            "claim_expenses": (1335.4726779674847, 6.559433824427671, (
                0.0, 0.05542154659309959, 4.6923502437185745, 0.39481052874571215, 0.0)),
            "commissions": (129483.0236854146, 97200.0, (
                97200.0, 57.42335692761192, 22.855591530391095, 0.2276652660007351, 0.0)),
            "net_cf": (811338.507705335, 112050.0, (
                -112050.0, 1744.764659424858, 276.3910227433945, -26.768920966009873, 0.0)),
        },
        "result_pols": {
            "pols_if": (216.30076362959682, 1.0, (
                1.0, 0.3547234113624293, 0.16097241873145995, 0.0026257771604137263, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (210.77171194360088, 1.0, (
                1.0, 0.35446516621982666, 0.1410838983357475, 0.001405341148152686, 0.0)),
            "pols_death": (0.16054465860903505, 0.0007435694678008646, (
                4.480270507123407e-05, 7.152786260448618e-05, 0.00034443817965438433,
                8.429050351070807e-05, 0.0)),
            "pols_lapse": (0.8116861649233704, 0.007828069608075434, (
                0.007828069608075434, 0.0013571847184179152, 0.0003561024487033904,
                3.4466681053958403e-06, 0.0)),
            "pols_term": (0.027769176467596225, 0.0001439677669132629, (
                0.0, 1.1456077988177087e-06, 9.708952699790439e-05, 7.79391046782453e-06,
                0.0)),
            "pols_entry_w": (0.09775276889795317, 0.00047779902746778114, (
                0.0, 4.4291120455183495e-06, 0.00036670048769665945, 2.4604948463131554e-05,
                0.0)),
            "pols_entry_l": (0.07329682560401733, 0.0003529552692786131, (
                0.0, 3.1443322182170127e-06, 0.00026362101290216, 2.0952641966648377e-05,
                0.0)),
            "pols_entry_n": (0.05150418324793819, 0.00024593515944465086, (
                0.0, 2.1031157699181483e-06, 0.0001781227025801382, 1.666466822563911e-05,
                0.0)),
            "ann_count": (0.19379770998947957, 0.0009589314956069211, (
                0.0, 7.939977100402905e-06, 0.0006748490358415549, 5.800946378249405e-05,
                0.0)),
            "mort_rate": (106.52180505000001, 1.0, (
                0.0005375, 0.0024139125, 0.0207403125, 0.168945425, 1.0)),
            "lapse_rate": (33.24000000000001, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (90.74487464430587, 0.8432910140628302, (
                2.642109869235809e-06, 0.00010641784603342018, 0.021296932816481484,
                0.1437537732755129, 0.8432910140628302)),
        },
    },
    8: {"rows": 456, "months": (0, 113, 227, 341, 455),
        "result_cf": {
            "pols_if": (70.37882712660785, 1.0, (
                1.0, 0.21263336792515208, 0.002990431675152842, 6.292238349549482e-07,
                0.0)),
            "pols_act": (57.86082599614399, 1.0, (
                1.0, 0.1301401808099429, 0.001689425600033216, 6.292238349549482e-07, 0.0)),
            "care_w": (12.518001130463839, 0.111999093301611, (
                0.0, 0.08249318711520919, 0.001301006075119626, 0.0, 0.0)),
            "care_l": (12.518001130463839, 0.111999093301611, (
                0.0, 0.08249318711520919, 0.0013010060751196262, 0.0, 0.0)),
            "care_n": (9.004539494980703, 0.07995512886952022, (
                0.0, 0.060555406168590696, 0.0010170499736265584, 0.0, 0.0)),
            "premiums": (2545876.3438303354, 44000.0, (
                44000.0, 5726.167955637488, 74.33472640146151, 0.027685848738017722, 0.0)),
            "claims_lump": (174569.50245315343, 1555.836402321875, (
                1555.836402321875, 779.4956955138023, 19.95192611915426,
                0.013918040442812968, 0.0)),
            "claims_annuity": (1079947.9789802807, 10262.28551031395, (
                2566.650035493481, 7024.456957285843, 122.56169991046598,
                0.02362765996611748, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (38317.98260464166, 20250.0, (
                20250.0, 58.13849574525349, 0.8942493248618794, 0.00020784694232076228,
                0.0)),
            "claim_expenses": (6245.478270282703, 56.4333029842707, (
                26.252739171108256, 37.063527610495704, 0.7101930108184841,
                0.00023762898762028585, 0.0)),
            "commissions": (853756.1215152292, 792000.0, (
                792000.0, 171.78503866912465, 2.230041792043845, 0.0008305754621405316,
                0.0)),
            "net_cf": (393039.28000674804, 772398.7391769865, (
                -772398.7391769865, -2344.7717591870305, -72.01338375588294,
                -0.011135903062994303, 0.0)),
        },
        "result_pols": {
            "pols_if": (70.37882712660785, 1.0, (
                1.0, 0.21263336792515208, 0.002990431675152842, 6.292238349549482e-07,
                0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (57.86082599614399, 1.0, (
                1.0, 0.1301401808099429, 0.001689425600033216, 6.292238349549482e-07, 0.0)),
            "pols_death": (0.689432342174134, 0.005155763873984467, (
                0.0038467705271742086, 0.00410401005147419, 0.00014156187579358198,
                5.578572475742587e-08, 0.0)),
            "pols_lapse": (0.30141086675129947, 0.0077742130557025965, (
                0.0077742130557025965, 0.000487222243006073, 6.181900039465806e-06,
                1.4536934863773588e-09, 0.0)),
            "pols_term": (0.00915679107456747, 0.0002742413471761107, (
                0.0, 0.00022899494319743131, 2.1959048218578907e-06, 0.0, 0.0)),
            "pols_entry_w": (0.3491390049063069, 0.0031116728046437503, (
                0.0031116728046437503, 0.001558991391027605, 3.990385223830852e-05,
                2.7836080885625936e-08, 0.0)),
            "pols_entry_l": (0.3491390049063069, 0.0031116728046437503, (
                0.0031116728046437503, 0.0015589913910276046, 3.9903852238308516e-05,
                2.7836080885625936e-08, 0.0)),
            "pols_entry_n": (0.2566601202078078, 0.0021683783657343984, (
                0.002138875029577901, 0.0012104350515579447, 3.1963359143046715e-05,
                1.9689716638431233e-08, 0.0)),
            "ann_count": (0.8999566491502339, 0.008551904591928292, (
                0.002138875029577901, 0.005853714131071536, 0.00010213474992538832,
                1.9689716638431233e-08, 0.0)),
            "mort_rate": (136.8239892, 1.0, (
                0.044942562500000005, 0.1195666125, 0.22862123750000002, 0.435084275, 1.0)),
            "lapse_rate": (18.480000000000004, 0.09, (
                0.09, 0.045, 0.045, 0.03, 0.03)),
            "inc_rate_l": (161.50268896485895, 1.1865062817614749, (
                0.037340073655725003, 0.1401339578891892, 0.2750765025982936,
                0.5151912980506527, 1.1865062817614749)),
        },
    },
    9: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (134.47236153403054, 0.9037743194982555, (
                0.9037743194982555, 0.3664550232303079, 0.0536306703173212,
                2.4988517507282065e-05, 0.0)),
            "pols_act": (126.40916838038586, 0.903595790583837, (
                0.903595790583837, 0.34091977154478903, 0.03199571272377107,
                1.881795007384851e-05, 0.0)),
            "care_w": (8.063193153644683, 0.04124937798279367, (
                0.00017852891441851393, 0.025535251685518838, 0.02163495759355013,
                6.170567433433556e-06, 0.0)),
            "care_l": (5.703274118548952, 0.028803617075022304, (
                0.00012668679341479102, 0.017929508339781658, 0.015780231449612422,
                4.712281634401696e-06, 0.0)),
            "care_n": (3.7149609001379647, 0.018384215835250697, (
                8.470576718833215e-05, 0.011747331704374902, 0.010497027557632594,
                3.374881877808518e-06, 0.0)),
            "premiums": (1453705.4363744375, 10391.351591714125, (
                10391.351591714125, 3920.577372765074, 367.95069632336737,
                0.21640642584925787, 0.0)),
            "claims_lump": (335187.330666341, 1712.5935448858427, (
                36.882973366676055, 898.4445341831283, 881.043219767321, 1.3297896305621855,
                0.0)),
            "claims_annuity": (215221.2351688369, 1144.322225243263, (
                9.32802711940413, 616.5481177470638, 576.8874447733135, 0.28578525055630444,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (36881.37476221205, 225.94357987456388, (
                225.94357987456388, 104.2649998798596, 17.540029762122444,
                0.00939413561186347, 0.0)),
            "claim_expenses": (2352.155844184209, 12.390341118503597, (
                0.13920518160616116, 6.635308538197412, 6.2758007393898145,
                0.0045978598055728456, 0.0)),
            "commissions": (43611.163091233124, 311.7405477514237, (
                311.7405477514237, 117.61732118295221, 11.03852088970102,
                0.006492192775477736, 0.0)),
            "net_cf": (820452.1768416299, 9807.317258420451, (
                9807.317258420451, 2177.0670912338724, -1124.8343196084804,
                -1.419652643462146, 0.0)),
        },
        "result_pols": {
            "pols_if": (134.47236153403054, 0.9037743194982555, (
                0.9037743194982555, 0.3664550232303079, 0.0536306703173212,
                2.4988517507282065e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (126.40916838038586, 0.903595790583837, (
                0.903595790583837, 0.34091977154478903, 0.03199571272377107,
                1.881795007384851e-05, 0.0)),
            "pols_death": (0.37780573000758955, 0.0015613770243535618, (
                0.0005647321337991702, 0.00088608642311101, 0.0010530133629176302,
                1.6135067355983715e-06, 0.0)),
            "pols_lapse": (0.5143838266450427, 0.005444550001725313, (
                0.005444550001725313, 0.0013012020876088097, 7.931731307358641e-05,
                4.477949872474706e-08, 0.0)),
            "pols_term": (0.011584762845623152, 7.277327621866018e-05, (
                0.0, 4.145681848166053e-05, 3.076411613655281e-05, 1.0302469198686633e-09,
                0.0)),
            "pols_entry_w": (0.15108567461636188, 0.0007731284857005356, (
                1.7329302592598198e-05, 0.00041883015679835113, 0.0003736404882889609,
                5.871433851653638e-07, 0.0)),
            "pols_entry_l": (0.11172911022211368, 0.0005708645149619476, (
                1.2294324455558684e-05, 0.0002994815113943761, 0.0002936810732557737,
                4.4326321018739514e-07, 0.0)),
            "pols_entry_n": (0.07752316840414815, 0.0003952733422816739, (
                8.218755148468557e-06, 0.00020146977686212294, 0.00021479537162434034,
                3.1442143896754425e-07, 0.0)),
            "ann_count": (0.35870205861472815, 0.0019072037087387716, (
                1.554671186567355e-05, 0.0010275801962451063, 0.0009614790746221893,
                4.7630875092717404e-07, 0.0)),
            "mort_rate": (140.89849470000001, 1.0, (
                0.00746975, 0.0254195375, 0.1195666125, 0.3153878625, 1.0)),
            "lapse_rate": (24.240000000000002, 0.07, (
                0.07, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.41967703368172, 0.8426947562698015, (
                0.00016326263482271822, 0.010311377454994476, 0.09310784721378357,
                0.26233461455058127, 0.8426947562698015)),
        },
    },
    10: {"rows": 576, "months": (0, 143, 287, 431, 575),
        "result_cf": {
            "pols_if": (67.29237654286766, 0.5430090419889773, (
                0.5430090419889773, 0.2146033066512789, 0.013320104152228552,
                3.665485745613039e-06, 0.0)),
            "pols_act": (59.48016870070235, 0.5342176626019651, (
                0.5342176626019651, 0.17426010583135565, 0.0072484493238948785,
                3.2907216312215676e-06, 0.0)),
            "care_w": (7.812207842165317, 0.041249377982793704, (
                0.008791379387012108, 0.04034320081992327, 0.0060716548283336735,
                3.747641143914715e-07, 0.0)),
            "care_l": (5.525315891910153, 0.028803617075022332, (
                0.00623418009039409, 0.0280623026900715, 0.004606123787624686,
                2.736007421392208e-07, 0.0)),
            "care_n": (3.596051863910727, 0.018384215835250718, (
                0.0041659956302571724, 0.017876652210962712, 0.003201618748100522,
                1.880802780075296e-07, 0.0)),
            "premiums": (684021.940058077, 6143.503119922599, (
                6143.503119922599, 2003.9912170605899, 83.3571672247911,
                0.03784329875904803, 0.0)),
            "claims_lump": (315259.3382334423, 1712.5935448858434, (
                529.4130494735418, 1420.3018318829736, 292.65620505771733,
                0.25377312284004844, 0.0)),
            "claims_annuity": (207831.0989557489, 1144.3222252432638, (
                281.72875431608634, 950.3263756782579, 181.0117789203087,
                0.0363651671339237, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (18047.628781136325, 135.75226049724432, (
                135.75226049724432, 59.856529080135566, 4.1863855851827765,
                0.0012981343023571897, 0.0)),
            "claim_expenses": (2257.3580550203114, 12.390341118503603, (
                3.230094701756623, 10.286556183790438, 1.9961918327654347,
                0.0007259982641827781, 0.0)),
            "commissions": (20520.65820174231, 184.30509359767797, (
                184.30509359767797, 60.11973651181769, 2.5007150167437326,
                0.0011352989627714408, 0.0)),
            "net_cf": (120105.85783098689, 5009.073867336291, (
                5009.073867336291, -496.89981227638543, -398.9941091879269,
                -0.2554544227442355, 0.0)),
        },
        "result_pols": {
            "pols_if": (67.29237654286766, 0.5430090419889773, (
                0.5430090419889773, 0.2146033066512789, 0.013320104152228552,
                3.665485745613039e-06, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (59.48016870070235, 0.5342176626019651, (
                0.5342176626019651, 0.17426010583135565, 0.0072484493238948785,
                3.2907216312215676e-06, 0.0)),
            "pols_death": (0.320397734681776, 0.0015613770243535622, (
                0.0007324063024714436, 0.0012575939198860605, 0.0004129328452131864,
                2.633398013460397e-07, 0.0)),
            "pols_lapse": (0.21102654446157806, 0.002042231452535051, (
                0.002042231452535051, 0.0004382200713448472, 1.7796806107663026e-05,
                7.754222679146956e-09, 0.0)),
            "pols_term": (0.011584762845623162, 7.277327621866022e-05, (
                5.805956148750501e-06, 6.049721521082662e-05, 8.576985968733172e-06,
                2.5006542946731155e-12, 0.0)),
            "pols_entry_w": (0.14171803233833852, 0.000773128485700536, (
                0.0002488354661848414, 0.000646302501114436, 0.00012134126943513889,
                1.1654976622115077e-07, 0.0)),
            "pols_entry_l": (0.1050864460778141, 0.0005708645149619478, (
                0.0001764710164911806, 0.0004734339439609912, 9.755206835257244e-05,
                8.459104094668282e-08, 0.0)),
            "pols_entry_n": (0.0730842883126952, 0.0003952733422816741, (
                0.00011793612427481856, 0.00032478544611450456, 7.338060026697133e-05,
                5.783338042839263e-08, 0.0)),
            "ann_count": (0.34638516492624816, 0.0019072037087387729, (
                0.0004695479238601439, 0.0015838772927970965, 0.0003016862982005145,
                6.060861188987283e-08, 0.0)),
            "mort_rate": (139.89787395000002, 1.0, (
                0.015605524999999999, 0.050575, 0.16572505, 0.35870409999999997, 1.0)),
            "lapse_rate": (19.259999999999998, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.2902227857872, 0.8426947562698015, (
                0.003945140408408826, 0.03045554171410669, 0.1343387030094697,
                0.2992709040314106, 0.8426947562698015)),
        },
    },
    11: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (16.78933301273727, 0.23476066392740483, (
                0.23476066392740483, 0.049951377076787956, 0.000741834719747805,
                1.9037373950125407e-07, 0.0)),
            "pols_act": (12.156429343549636, 0.19576537790365686, (
                0.19576537790365686, 0.029541852232136064, 0.00044004382055106865,
                1.9037373950125407e-07, 0.0)),
            "care_w": (4.632903669187634, 0.041249377982793684, (
                0.03899528602374797, 0.020409524844651895, 0.00030179089919673635, 0.0,
                0.0)),
            "care_l": (3.299857192082167, 0.028803617075022308, (
                0.027092794411169633, 0.01492307496481223, 0.00023640794271524156, 0.0,
                0.0)),
            "care_n": (2.1483916983825777, 0.018384215835250718, (
                0.017268882449536564, 0.009952643690041922, 0.00017192602376167734, 0.0,
                0.0)),
            "premiums": (139798.9374508208, 2251.3018458920537, (
                2251.3018458920537, 339.73130066956475, 5.060503936337289,
                0.002189298004264422, 0.0)),
            "claims_lump": (189882.3666285883, 1712.5935448858443, (
                1581.1593656828413, 909.9219353973835, 25.462007923557564,
                0.017343907340831008, 0.0)),
            "claims_annuity": (124964.71845124448, 1144.3222252432631, (
                1078.3028328705905, 602.3156853459232, 10.988364336877478,
                0.0023175549179672117, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4362.774614171018, 58.69016598185121, (
                58.69016598185121, 13.657771364796542, 0.2218359318507654,
                6.226215404397223e-05, 0.0)),
            "claim_expenses": (1357.8432648080177, 12.390341118503601, (
                11.621122550059656, 6.5358339368783325, 0.13400638267990825,
                4.821946988444511e-05, 0.0)),
            "commissions": (4193.968123524624, 67.53905537676161, (
                67.53905537676161, 10.191939020086942, 0.15181511809011866,
                6.567894012793265e-05, 0.0)),
            "net_cf": (-184962.73363151558, 1742.5575650579478, (
                -546.0106965700506, -1202.891864395504, -31.897525756718547,
                -0.01764832481859015, 0.0)),
        },
        "result_pols": {
            "pols_if": (16.78933301273727, 0.23476066392740483, (
                0.23476066392740483, 0.049951377076787956, 0.000741834719747805,
                1.9037373950125407e-07, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (12.156429343549636, 0.19576537790365686, (
                0.19576537790365686, 0.029541852232136064, 0.00044004382055106865,
                1.9037373950125407e-07, 0.0)),
            "pols_death": (0.1970377596299968, 0.0015613770243535629, (
                0.001334329200346005, 0.0011088758219744812, 3.7497426129908795e-05,
                1.6641054163769215e-08, 0.0)),
            "pols_lapse": (0.03039792482386551, 0.0004923003889072302, (
                0.0004923003889072302, 7.304753356684825e-05, 1.0633051385751064e-06,
                4.4042080314291644e-10, 0.0)),
            "pols_term": (0.007324979473542487, 7.27732762186601e-05, (
                7.037815125939856e-05, 3.292815496039774e-05, 3.140783293284797e-07, 0.0,
                0.0)),
            "pols_entry_w": (0.08339542493408277, 0.000773128485700536, (
                0.0007260620712189424, 0.0003848842304795375, 1.0718998359755806e-05,
                8.173241164033992e-09, 0.0)),
            "pols_entry_l": (0.06329412220952943, 0.0005708645149619481, (
                0.0005270531218942805, 0.00030330731179912786, 8.487335974519188e-06,
                5.781302446943669e-09, 0.0)),
            "pols_entry_n": (0.04491805368778858, 0.0003952733422816743, (
                0.00035906758783903534, 0.0002226596601932974, 6.319741719373895e-06,
                3.862591529945353e-09, 0.0)),
            "ann_count": (0.2082745307520741, 0.001907203708738772, (
                0.0017971713881176508, 0.0010038594755765386, 1.8313940561462464e-05,
                3.862591529945353e-09, 0.0)),
            "mort_rate": (136.28467845, 1.0, (
                0.050575, 0.13199375, 0.24381603750000003, 0.435084275, 1.0)),
            "lapse_rate": (13.320000000000004, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (112.69391780150127, 0.8426947562698015, (
                0.03045554171410669, 0.10390705578461855, 0.20150897483547536,
                0.364418062833015, 0.8426947562698015)),
        },
    },
    12: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (3.8003012503407606e-05, 3.394389220933561e-06, (
                3.394389220933561e-06, 1.4358975330448344e-07, 2.8231037143209505e-09,
                1.8514635327997023e-11, 0.0)),
            "pols_act": (3.765967728345493e-05, 3.051052080609562e-06, (
                3.051052080609562e-06, 1.4358975330448344e-07, 2.8231037143209505e-09,
                1.8514635327997023e-11, 0.0)),
            "care_w": (3.4333521995267127e-07, 3.4333714032399927e-07, (
                3.4333714032399927e-07, 0.0, 0.0, 0.0, 0.0)),
            "care_l": (2.5030692383754875e-07, 2.5030884420887675e-07, (
                2.5030884420887675e-07, 0.0, 0.0, 0.0, 0.0)),
            "care_n": (1.7184479905700503e-07, 1.71846719428333e-07, (
                1.71846719428333e-07, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.43308628875973176, 0.03508709892700996, (
                0.03508709892700996, 0.0016512821630015595, 3.246569271469093e-05,
                2.1291830627196576e-07, 0.0)),
            "claims_lump": (3.1252205143268377, 0.25121971669918763, (
                0.25121971669918763, 0.013081674935472593, 0.00031287922344455345,
                2.49389508047653e-06, 0.0)),
            "claims_annuity": (0.4195326568066193, 0.03578987035411941, (
                0.03578987035411941, 0.001748020182890362, 4.18466991081954e-05,
                3.336988572867639e-07, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (0.009549630436278588, 0.0008485973052333903, (
                0.0008485973052333903, 3.661897683647589e-05, 7.417775940564897e-07,
                5.012174254295031e-09, 0.0)),
            "claim_expenses": (0.00870480633059989, 0.0007169484474496412, (
                0.0007169484474496412, 3.636962641654067e-05, 8.70187864975884e-07,
                6.937315611517249e-09, 0.0)),
            "commissions": (0.012992588662791953, 0.0010526129678102988, (
                0.0010526129678102988, 4.9538464890046786e-05, 9.739707814407279e-07,
                6.3875491881589725e-09, 0.0)),
            "net_cf": (-3.142913907803395, 0.2545406468467904, (
                -0.2545406468467904, -0.013300940023504461, -0.00032484616607853103,
                -2.6330126705453e-06, 0.0)),
        },
        "result_pols": {
            "pols_if": (3.8003012503407606e-05, 3.394389220933561e-06, (
                3.394389220933561e-06, 1.4358975330448344e-07, 2.8231037143209505e-09,
                1.8514635327997023e-11, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (3.765967728345493e-05, 3.051052080609562e-06, (
                3.051052080609562e-06, 1.4358975330448344e-07, 2.8231037143209505e-09,
                1.8514635327997023e-11, 0.0)),
            "pols_death": (3.3064297766158097e-06, 5.741515413058501e-07, (
                5.741515413058501e-07, 1.2551546596511692e-08, 3.0927565142073244e-10,
                2.5870429773374896e-12, 0.0)),
            "pols_lapse": (8.79575239464235e-08, 7.149439620430227e-09, (
                7.149439620430227e-09, 3.321882242746892e-10, 6.3726763462789645e-12,
                4.0377220910295284e-14, 0.0)),
            "pols_term": (1.9203713279793157e-12, 1.9203713279793157e-12, (
                1.9203713279793157e-12, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_w": (1.4720682046771725e-06, 1.1519275830791933e-07, (
                1.1519275830791933e-07, 6.164682615975819e-09, 1.4710285791851138e-10,
                1.171207988162926e-12, 0.0)),
            "pols_entry_l": (1.0417401714422791e-06, 8.373990556639588e-08, (
                8.373990556639588e-08, 4.360558311824198e-09, 1.0429307448151781e-10,
                8.312983601588434e-13, 0.0)),
            "pols_entry_n": (6.968524973316694e-07, 5.7281186577503015e-08, (
                5.7281186577503015e-08, 2.9133669714839366e-09, 6.974449851365899e-11,
                5.561647621446065e-13, 0.0)),
            "ann_count": (6.992210946776988e-07, 5.964978392353235e-08, (
                5.964978392353235e-08, 2.9133669714839366e-09, 6.974449851365899e-11,
                5.561647621446065e-13, 0.0)),
            "mort_rate": (83.11119195, 1.0, (
                0.38254455, 0.435084275, 0.5277283625, 0.640099475, 1.0)),
            "lapse_rate": (4.32, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (69.85002712207668, 0.8426947562698015, (
                0.3196097893157469, 0.364418062833015, 0.4433124038020844,
                0.538794318396403, 0.8426947562698015)),
        },
    },
    13: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (2.2763288083684283e-13, 2.2763288083684283e-13, (
                2.2763288083684283e-13, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (2.2763288083684283e-13, 2.2763288083684283e-13, (
                2.2763288083684283e-13, 0.0, 0.0, 0.0, 0.0)),
            "care_w": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "care_l": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "care_n": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (2.6177781296236926e-09, 2.6177781296236926e-09, (
                2.6177781296236926e-09, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (4.795625875894901e-08, 4.795625875894901e-08, (
                4.795625875894901e-08, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (6.418442751746206e-09, 6.418442751746206e-09, (
                6.418442751746206e-09, 0.0, 0.0, 0.0, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5.690822020921071e-11, 5.690822020921071e-11, (
                5.690822020921071e-11, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1.3341412086280005e-10, 1.3341412086280005e-10, (
                1.3341412086280005e-10, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (7.853334388871078e-11, 7.853334388871078e-11, (
                7.853334388871078e-11, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-5.2025779066032245e-08, 5.2025779066032245e-08, (
                -5.2025779066032245e-08, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (2.2763288083684283e-13, 2.2763288083684283e-13, (
                2.2763288083684283e-13, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (2.2763288083684283e-13, 2.2763288083684283e-13, (
                2.2763288083684283e-13, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (2.2763288083684283e-13, 2.2763288083684283e-13, (
                2.2763288083684283e-13, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_w": (2.2507320254031273e-14, 2.2507320254031273e-14, (
                2.2507320254031273e-14, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_l": (1.5985419586316338e-14, 1.5985419586316338e-14, (
                1.5985419586316338e-14, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_n": (1.0697404586243676e-14, 1.0697404586243676e-14, (
                1.0697404586243676e-14, 0.0, 0.0, 0.0, 0.0)),
            "ann_count": (1.0697404586243676e-14, 1.0697404586243676e-14, (
                1.0697404586243676e-14, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (12.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "lapse_rate": (0.3600000000000001, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (10.112337075237619, 0.8426947562698015, (
                0.8426947562698015, 0.8426947562698015, 0.8426947562698015,
                0.8426947562698015, 0.8426947562698015)),
        },
    },
    14: {"rows": 648, "months": (0, 161, 323, 485, 647),
        "result_cf": {
            "pols_if": (94.35243174021632, 0.5529402681886972, (
                0.5529402681886972, 0.27981320281513633, 0.054622464755306195,
                0.00015797506991071345, 0.0)),
            "pols_act": (83.52160019433614, 0.5517264296186555, (
                0.5517264296186555, 0.2446233499561315, 0.02782592428503094,
                9.365221504575303e-05, 0.0)),
            "care_w": (10.830831545880173, 0.05367261079708093, (
                0.0012138385700417482, 0.035189852859004826, 0.02679654047027526,
                6.432285486496041e-05, 0.0)),
            "care_l": (7.575040028514318, 0.03699508152728342, (
                0.0008527348397211223, 0.02419338939129345, 0.019412637492211556,
                5.1308486975394624e-05, 0.0)),
            "care_n": (4.802845849029663, 0.022945963569822352, (
                0.0005603968492716465, 0.01522475616705183, 0.012536835099512023,
                3.770178058037878e-05, 0.0)),
            "premiums": (1060724.322468069, 7006.925656156925, (
                7006.925656156925, 3106.71654444287, 353.38923841989293, 1.1893831310810634,
                0.0)),
            "claims_lump": (353293.94383189676, 1699.4751792659722, (
                234.19282974412008, 1160.3202012551742, 800.9507989645368,
                5.575055634290969, 0.0)),
            "claims_annuity": (273683.8596490513, 1385.2999910267154, (
                59.88103982240254, 870.6909918736035, 683.1809102299512, 2.425841756851327,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (26051.097580988637, 138.2350670471743, (
                138.2350670471743, 79.61338147510597, 17.68752310334873,
                0.05880083810028128, 0.0)),
            "claim_expenses": (2869.522070128589, 14.376625223999248, (
                0.8893300480935546, 9.189625267705319, 7.028092250190489,
                0.029507107364246006, 0.0)),
            "commissions": (31821.729674042064, 210.20776968470773, (
                210.20776968470773, 93.2014963332861, 10.601677152596787,
                0.035681493932431904, 0.0)),
            "net_cf": (373004.1696619614, 6363.519619810428, (
                6363.519619810428, 893.7008482379952, -1166.0597632807307,
                -6.935503699458192, 0.0)),
        },
        "result_pols": {
            "pols_if": (94.35243174021632, 0.5529402681886972, (
                0.5529402681886972, 0.27981320281513633, 0.054622464755306195,
                0.00015797506991071345, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (83.52160019433614, 0.5517264296186555, (
                0.5517264296186555, 0.2446233499561315, 0.02782592428503094,
                9.365221504575303e-05, 0.0)),
            "pols_death": (0.25587902890189396, 0.001364911012292364, (
                0.00018368827922076562, 0.0005235745873665291, 0.0009680761058007487,
                8.241985022738785e-06, 0.0)),
            "pols_lapse": (0.27681153662685826, 0.002111794506680495, (
                0.002111794506680495, 0.000617823270481397, 6.910398322706611e-05,
                2.2607939057704044e-07, 0.0)),
            "pols_term": (0.02024970265994518, 0.00011279685182072903, (
                2.8141666551048584e-06, 6.786237619661033e-05, 5.502144204170849e-05,
                8.298771084207333e-08, 0.0)),
            "pols_entry_w": (0.15693109406829714, 0.0007660444358709416, (
                0.0001101743475081812, 0.0005390607264750764, 0.0003236357317780741,
                2.321569440928911e-06, 0.0)),
            "pols_entry_l": (0.1177646479439656, 0.0005664917264219907, (
                7.806427658137335e-05, 0.0003867734004183914, 0.0002669835996548456,
                1.8583518780969895e-06, 0.0)),
            "pols_entry_n": (0.0828044152089202, 0.00039506572876316207, (
                5.2132474350607555e-05, 0.0002609132155161485, 0.00020337569466631573,
                1.3963227855789168e-06, 0.0)),
            "ann_count": (0.4561397660817521, 0.002308833318377859, (
                9.980173303733757e-05, 0.0014511516531226724, 0.001138634850383252,
                4.043069594752212e-06, 0.0)),
            "mort_rate": (106.03266855000001, 1.0, (
                0.0039625, 0.0181215625, 0.1009673625, 0.24855387499999998, 1.0)),
            "lapse_rate": (21.240000000000002, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (90.72594771630072, 0.8432910140628302, (
                0.0016967804241005099, 0.018156968127212406, 0.09099173284545561,
                0.20906475039784886, 0.8432910140628302)),
        },
    },
    15: {"rows": 624, "months": (0, 155, 311, 467, 623),
        "result_cf": {
            "pols_if": (51.99042124122426, 0.326432392112197, (
                0.326432392112197, 0.1662452690757075, 0.017205204556143612,
                6.03360176310172e-06, 0.0)),
            "pols_act": (47.4984549965849, 0.326233462095504, (
                0.326233462095504, 0.14750024566335343, 0.009695628262664333,
                4.885880355939241e-06, 0.0)),
            "care_w": (4.491966244639367, 0.02397831163359569, (
                0.00019893001669298255, 0.01874502341235407, 0.007509576293479281,
                1.1477214071624796e-06, 0.0)),
            "care_l": (3.1843601840821556, 0.016798544672450573, (
                0.00013487126427639103, 0.013070319918845542, 0.005589697176285351,
                8.623605790669962e-07, 0.0)),
            "care_n": (2.0831163695806705, 0.010799466453382976, (
                8.300469562040139e-05, 0.008435539534074566, 0.00380568730522564,
                6.084927051896303e-07, 0.0)),
            "premiums": (327739.33947643585, 2251.0108884589777, (
                2251.0108884589777, 1017.7516950771387, 66.89983501238389,
                0.03371257445598076, 0.0)),
            "claims_lump": (193134.73988666144, 1028.133518984215, (
                146.43866580562172, 688.5507337749453, 335.5943839909342,
                0.36224976633270256, 0.0)),
            "claims_annuity": (80656.44935426026, 449.2239798546547, (
                15.84579528082957, 297.86567199098647, 141.32247903489738,
                0.042767930330477745, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (14173.477453135854, 81.60809802804924, (
                81.60809802804924, 46.83233258388288, 5.516126200903714,
                0.0022015515263199936, 0.0)),
            "claim_expenses": (1330.096850072689, 7.328855613156875, (
                0.4421368840197391, 4.870905456178907, 2.325854961254441,
                0.001138348739685476, 0.0)),
            "commissions": (9832.180184293073, 67.53032665376932, (
                67.53032665376932, 30.53255085231416, 2.0069950503715166,
                0.0010113772336794228, 0.0)),
            "net_cf": (28612.395748012437, 1939.145865806688, (
                1939.145865806688, -50.90049958116904, -419.8660042259774,
                -0.3756563997068845, 0.0)),
        },
        "result_pols": {
            "pols_if": (51.99042124122426, 0.326432392112197, (
                0.326432392112197, 0.1662452690757075, 0.017205204556143612,
                6.03360176310172e-06, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (47.4984549965849, 0.326233462095504, (
                0.326233462095504, 0.14750024566335343, 0.009695628262664333,
                4.885880355939241e-06, 0.0)),
            "pols_death": (0.20042200367462276, 0.0009304451067099369, (
                0.00028914918758447095, 0.0006049791463925251, 0.00044411770476675597,
                4.129693512410227e-07, 0.0)),
            "pols_lapse": (0.11988779620418785, 0.0008261116547154727, (
                0.0008261116547154727, 0.00037198988023872135, 2.3907532543882178e-05,
                1.157207537739082e-08, 0.0)),
            "pols_term": (0.00612259223338649, 3.925668097669589e-05, (
                3.7481984156082313e-07, 2.6791508001730527e-05, 1.0732251441819371e-05,
                6.727090775701815e-11, 0.0)),
            "pols_entry_w": (0.08709643800845558, 0.0004656143538856334, (
                6.890981964759798e-05, 0.0003189600195006561, 0.00014024467483173008,
                1.6238668797928135e-07, 0.0)),
            "pols_entry_l": (0.06437824662888715, 0.00034271117299473837, (
                4.8812888601873906e-05, 0.00022951691125831512, 0.00011186479466364473,
                1.2074992211090086e-07, 0.0)),
            "pols_entry_n": (0.04465608663289366, 0.00023669435254023815, (
                3.2590789320125534e-05, 0.00015519526722717616, 8.31718091064555e-05,
                8.439645401074238e-08, 0.0)),
            "ann_count": (0.20164112338565066, 0.0011230599496366367, (
                3.9614488202073925e-05, 0.0007446641799774662, 0.00035330619758724345,
                1.0691982582619436e-07, 0.0)),
            "mort_rate": (140.4882867, 1.0, (
                0.010562499999999999, 0.03548965, 0.1457125, 0.3363494, 1.0)),
            "lapse_rate": (18.720000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.40888675208008, 0.8426947562698015, (
                0.0017951551139596092, 0.01798076611260555, 0.11556770548753395,
                0.28020334263355073, 0.8426947562698015)),
        },
    },
    16: {"rows": 408, "months": (0, 101, 203, 305, 407),
        "result_cf": {
            "pols_if": (16.794407419511696, 0.25450994358830276, (
                0.25450994358830276, 0.05326563172123519, 0.0018249702115261323,
                4.217176109220061e-06, 0.0)),
            "pols_act": (9.491439286985626, 0.17038162689541264, (
                0.17038162689541264, 0.02487007321979763, 0.0009002293706973192,
                3.4123088775540343e-06, 0.0)),
            "care_w": (7.302968132526069, 0.08412831669289016, (
                0.08412831669289016, 0.02839555850143756, 0.000924740840828813,
                8.04867231666027e-07, 0.0)),
            "care_l": (5.307497396309583, 0.05917974297315896, (
                0.05917974297315896, 0.021378104665076433, 0.0007454893124568418,
                6.117392717114971e-07, 0.0)),
            "care_n": (2.714303614584352, 0.029129620379051695, (
                0.029129620379051695, 0.011443953818198842, 0.0004608217397214364,
                4.177828593953212e-07, 0.0)),
            "premiums": (131931.00608910024, 2368.3046138462355, (
                2368.3046138462355, 345.6940177551871, 12.513188252692737,
                0.04743109339800108, 0.0)),
            "claims_lump": (204905.51194011953, 2390.1307439796956, (
                2390.1307439796956, 813.9485506191475, 43.82559192481787,
                0.2601242946024329, 0.0)),
            "claims_annuity": (157106.38546626313, 1780.602686622157, (
                1780.602686622157, 664.2511719152626, 27.095776327168902,
                0.046806016749665086, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4353.668584201084, 63.62748589707569, (
                63.62748589707569, 14.419761622213825, 0.534980274414357,
                0.001352060392771525, 0.0)),
            "claim_expenses": (1650.729065452392, 18.82190696181747, (
                18.82190696181747, 6.892007350325767, 0.29884078926777063,
                0.0008235906305845971, 0.0)),
            "commissions": (3957.930182673006, 71.04913841538706, (
                71.04913841538706, 10.370820532655612, 0.3753956475807821,
                0.0014229328019400322, 0.0)),
            "net_cf": (-240043.21914960892, 2411.8734874624542, (
                -1955.9273480298975, -1164.1882942844181, -59.61739671055695,
                -0.2630978017793931, 0.0)),
        },
        "result_pols": {
            "pols_if": (16.794407419511696, 0.25450994358830276, (
                0.25450994358830276, 0.05326563172123519, 0.0018249702115261323,
                4.217176109220061e-06, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (9.491439286985626, 0.17038162689541264, (
                0.17038162689541264, 0.02487007321979763, 0.0009002293706973192,
                3.4123088775540343e-06, 0.0)),
            "pols_death": (0.2211028301973678, 0.0020284538883803566, (
                0.0016930954307371416, 0.0011422518374814628, 7.277038260354281e-05,
                3.088207974777008e-07, 0.0)),
            "pols_lapse": (0.023689388051044976, 0.0004274848648299714, (
                0.0004274848648299714, 6.160034578360651e-05, 2.1980828553445776e-06,
                8.069253881798659e-09, 0.0)),
            "pols_term": (0.009717725339890071, 0.0001136031856890746, (
                0.0001136031856890746, 3.928407618101695e-05, 1.2374302021903837e-06,
                4.599314292426118e-11, 0.0)),
            "pols_entry_w": (0.08540730520753535, 0.0010585581255922849, (
                0.0010585581255922849, 0.0003223349469086638, 1.7596382560042136e-05,
                1.1588039016908623e-07, 0.0)),
            "pols_entry_l": (0.06830183731337318, 0.0007967102479932318, (
                0.0007967102479932318, 0.00027131618353971583, 1.4608530641605956e-05,
                8.670809820081098e-08, 0.0)),
            "pols_entry_n": (0.053933964362154134, 0.0005822207356419461, (
                0.0005822207356419461, 0.000228417835203499, 1.2221437652662771e-05,
                6.107690014541894e-08, 0.0)),
            "ann_count": (0.2618439757771052, 0.0029676711443702617, (
                0.0029676711443702617, 0.0011070852865254378, 4.515962721194817e-05,
                7.801002791610847e-08, 0.0)),
            "mort_rate": (102.3469908, 1.0, (
                0.0480375, 0.1148344875, 0.19214886250000002, 0.34288535000000003, 1.0)),
            "lapse_rate": (12.240000000000004, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (87.21554063269711, 0.8432910140628302, (
                0.04894544185082643, 0.1021024363771654, 0.16239506215479504,
                0.28859115422161663, 0.8432910140628302)),
        },
    },
    17: {"rows": 677, "months": (0, 169, 338, 507, 676),
        "result_cf": {
            "pols_if": (139.10731369803307, 0.9426869022093091, (
                0.9426869022093091, 0.3732238786177058, 0.05602975125222395,
                2.677408325537842e-05, 0.0)),
            "pols_act": (131.04344172653694, 0.9425801352010679, (
                0.9425801352010679, 0.3483762468097678, 0.03362921067468115,
                2.0098055623257583e-05, 0.0)),
            "care_w": (8.063871971496136, 0.04124937798279368, (
                0.000106767008241065, 0.024847631807937982, 0.022400540577542802,
                6.676027632120837e-06, 0.0)),
            "care_l": (5.703755814729408, 0.028803617075022304, (
                7.576258462132788e-05, 0.01746896491865549, 0.01631310697735153,
                5.103767891682853e-06, 0.0)),
            "care_n": (3.7152829718234455, 0.018384215835250708, (
                5.065616553320551e-05, 0.01147401754383334, 0.010833700285412558,
                3.6586803533396467e-06, 0.0)),
            "premiums": (1703564.74244498, 12253.541757613883, (
                12253.541757613883, 4528.891208526981, 437.17973877085495,
                0.26127472310234856, 0.0)),
            "claims_lump": (335342.637535512, 1712.5935448858436, (
                31.588071594614235, 917.0807991549731, 924.4828117472534, 1.421218457031154,
                0.0)),
            "claims_annuity": (215242.0038195243, 1144.322225243263, (
                4.2241306273389245, 630.1624063935228, 607.7404684658787,
                0.3094669282921755, 0.0)),
            "claims_dementia": (47668.88208408886, 245.86115459812413, (
                4.054112387514509, 121.34207963169699, 145.28546496718948,
                0.20750638425915993, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (38190.05761017354, 235.67172555232727, (
                235.67172555232727, 107.25280605889532, 18.50790105177987,
                0.010166051771585147, 0.0)),
            "claim_expenses": (2569.2644978010812, 13.507891821222342, (
                0.10627565813179282, 7.331376292621116, 7.265697067251333,
                0.005890799335028355, 0.0)),
            "commissions": (49299.5756683505, 352.4023583276964, (
                0.0, 135.86673625580943, 13.115392163125648, 0.007838241693070456, 0.0)),
            "net_cf": (1015252.3212295299, 11977.897441793955, (
                11977.897441793955, 2609.855004739463, -1279.2179966916233,
                -1.700812139279825, 0.0)),
        },
        "result_pols": {
            "pols_if": (139.10731369803307, 0.9426869022093091, (
                0.9426869022093091, 0.3732238786177058, 0.05602975125222395,
                2.677408325537842e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (131.04344172653694, 0.9425801352010679, (
                0.9425801352010679, 0.3483762468097678, 0.03362921067468115,
                2.0098055623257583e-05, 0.0)),
            "pols_death": (0.38046061834725803, 0.001561377024353562, (
                0.0005399369287813136, 0.0008979640447543105, 0.0010956965998398548,
                1.7365432277967611e-06, 0.0)),
            "pols_lapse": (0.5506415210164278, 0.007374572000817263, (
                0.007374572000817263, 0.0013296615141097426, 8.336675149353876e-05,
                4.782565861954701e-08, 0.0)),
            "pols_term": (0.011584762845623157, 7.277327621866021e-05, (
                0.0, 4.251477494579263e-05, 3.2772694310599415e-05, 1.1968616800286878e-09,
                0.0)),
            "pols_entry_w": (0.15115862695846574, 0.0007731284857005354, (
                1.4838017386385684e-05, 0.00042799066013391026, 0.0003927161993777034,
                6.270842662230473e-07, 0.0)),
            "pols_entry_l": (0.111780879178504, 0.0005708645149619479, (
                1.0529357198204744e-05, 0.0003056935997183244, 0.00030816093724908447,
                4.7373948567705127e-07, 0.0)),
            "pols_entry_n": (0.07755778282196045, 0.0003952733422816741, (
                7.040217712231541e-06, 0.00020546964594120908, 0.0002250656782561753,
                3.3626819510469406e-07, 0.0)),
            "ann_count": (0.3587366730325405, 0.0019072037087387713, (
                7.040217712231541e-06, 0.001050270677322538, 0.0010129007807764645,
                5.157782138202925e-07, 0.0)),
            "mort_rate": (140.9327447, 1.0, (
                0.006849999999999999, 0.0254195375, 0.1195666125, 0.3153878625, 1.0)),
            "lapse_rate": (24.689999999999998, 0.09, (
                0.09, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (114.4203472585553, 0.8426947562698015, (
                0.00013404497471647286, 0.010311377454994476, 0.09310784721378357,
                0.26233461455058127, 0.8426947562698015)),
        },
    },
    18: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (16.78933301273727, 0.23476066392740483, (
                0.23476066392740483, 0.049951377076787956, 0.000741834719747805,
                1.9037373950125407e-07, 0.0)),
            "pols_act": (12.156429343549636, 0.19576537790365686, (
                0.19576537790365686, 0.029541852232136064, 0.00044004382055106865,
                1.9037373950125407e-07, 0.0)),
            "care_w": (4.632903669187634, 0.041249377982793684, (
                0.03899528602374797, 0.020409524844651895, 0.00030179089919673635, 0.0,
                0.0)),
            "care_l": (3.299857192082167, 0.028803617075022308, (
                0.027092794411169633, 0.01492307496481223, 0.00023640794271524156, 0.0,
                0.0)),
            "care_n": (2.1483916983825777, 0.018384215835250718, (
                0.017268882449536564, 0.009952643690041922, 0.00017192602376167734, 0.0,
                0.0)),
            "premiums": (158033.58146614526, 2544.949912747539, (
                2544.949912747539, 384.0440790177688, 5.720569667163892,
                0.002474858613516303, 0.0)),
            "claims_lump": (189882.3666285883, 1712.5935448858443, (
                1581.1593656828413, 909.9219353973835, 25.462007923557564,
                0.017343907340831008, 0.0)),
            "claims_annuity": (124964.71845124448, 1144.3222252432631, (
                1078.3028328705905, 602.3156853459232, 10.988364336877478,
                0.0023175549179672117, 0.0)),
            "claims_dementia": (28354.58528854933, 245.86115459812427, (
                218.65674536716344, 143.84997833330058, 4.072438159567098,
                0.0022258014420733123, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4362.774614171018, 58.69016598185121, (
                58.69016598185121, 13.657771364796542, 0.2218359318507654,
                6.226215404397223e-05, 0.0)),
            "claim_expenses": (1486.727743392333, 13.507891821222348, (
                12.615016847183126, 7.18969747475697, 0.15251746522339507,
                5.833674916659653e-05, 0.0)),
            "commissions": (4741.007443984357, 76.34849738242617, (
                76.34849738242617, 11.521322370533063, 0.17161709001491676,
                7.424575840548908e-05, 0.0)),
            "net_cf": (-195758.5987037845, 1853.767676316997, (
                -480.82271138451637, -1304.4123112689251, -35.34821123992733,
                -0.019607249748971285, 0.0)),
        },
        "result_pols": {
            "pols_if": (16.78933301273727, 0.23476066392740483, (
                0.23476066392740483, 0.049951377076787956, 0.000741834719747805,
                1.9037373950125407e-07, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (12.156429343549636, 0.19576537790365686, (
                0.19576537790365686, 0.029541852232136064, 0.00044004382055106865,
                1.9037373950125407e-07, 0.0)),
            "pols_death": (0.1970377596299968, 0.0015613770243535629, (
                0.001334329200346005, 0.0011088758219744812, 3.7497426129908795e-05,
                1.6641054163769215e-08, 0.0)),
            "pols_lapse": (0.03039792482386551, 0.0004923003889072302, (
                0.0004923003889072302, 7.304753356684825e-05, 1.0633051385751064e-06,
                4.4042080314291644e-10, 0.0)),
            "pols_term": (0.007324979473542487, 7.27732762186601e-05, (
                7.037815125939856e-05, 3.292815496039774e-05, 3.140783293284797e-07, 0.0,
                0.0)),
            "pols_entry_w": (0.08339542493408277, 0.000773128485700536, (
                0.0007260620712189424, 0.0003848842304795375, 1.0718998359755806e-05,
                8.173241164033992e-09, 0.0)),
            "pols_entry_l": (0.06329412220952943, 0.0005708645149619481, (
                0.0005270531218942805, 0.00030330731179912786, 8.487335974519188e-06,
                5.781302446943669e-09, 0.0)),
            "pols_entry_n": (0.04491805368778858, 0.0003952733422816743, (
                0.00035906758783903534, 0.0002226596601932974, 6.319741719373895e-06,
                3.862591529945353e-09, 0.0)),
            "ann_count": (0.2082745307520741, 0.001907203708738772, (
                0.0017971713881176508, 0.0010038594755765386, 1.8313940561462464e-05,
                3.862591529945353e-09, 0.0)),
            "mort_rate": (136.28467845, 1.0, (
                0.050575, 0.13199375, 0.24381603750000003, 0.435084275, 1.0)),
            "lapse_rate": (13.320000000000004, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (112.69391780150127, 0.8426947562698015, (
                0.03045554171410669, 0.10390705578461855, 0.20150897483547536,
                0.364418062833015, 0.8426947562698015)),
        },
    },
    19: {"rows": 935, "months": (0, 233, 467, 700, 934),
        "result_cf": {
            "pols_if": (203.89746479503629, 0.9039833204335884, (
                0.9039833204335884, 0.34330936285738617, 0.15547042344214868,
                0.00234980678285521, 0.0)),
            "pols_act": (198.36841310904038, 0.903982978129569, (
                0.903982978129569, 0.3430162765498365, 0.13444339777039793,
                0.001262899898283491, 0.0)),
            "care_w": (5.529051685995905, 0.027510996063630087, (
                3.4230401941579726e-07, 0.0002930863075496305, 0.021027025671750764,
                0.001086906884571719, 0.0)),
            "care_l": (3.5243499269017975, 0.017192742183503543, (
                2.4319530547048347e-07, 0.0001801494143248401, 0.013132880336137446,
                0.0007833113434717019, 0.0)),
            "care_n": (1.8188482105437165, 0.008520576390801645, (
                1.627641066584213e-07, 8.85676289544388e-05, 0.006675966532705953,
                0.0004606518160361725, 0.0)),
            "premiums": (1071189.430788818, 4881.508081899672, (
                4881.508081899672, 1852.2878933691172, 725.9943479601488,
                6.8196594507308514, 0.0)),
            "claims_lump": (73296.58237626338, 352.955269278612, (
                0.24174947143991057, 3.694498593389072, 294.5200177148753,
                18.765802519188476, 0.0)),
            "claims_annuity": (38759.50944073112, 191.78629912138368, (
                0.03235929260962518, 1.8546751555725447, 151.92961611793405,
                10.28402142786757, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (60199.37414912739, 225.99583010839712, (
                225.99583010839712, 103.68877850976858, 56.72832935707754,
                1.0461930753545166, 0.0)),
            "claim_expenses": (1335.470647899595, 6.559433824427653, (
                0.0020177296724401823, 0.06483937185625899, 5.270840491522728,
                0.3509295482926316, 0.0)),
            "commissions": (32135.682923664543, 146.44524245699014, (
                146.44524245699014, 55.56863680107352, 21.779830438804463,
                0.20458978352192553, 0.0)),
            "net_cf": (865462.8112511322, 4508.7908828405625, (
                4508.7908828405625, 1687.416464937457, 195.76571383993476,
                -23.83187690349427, 0.0)),
        },
        "result_pols": {
            "pols_if": (203.89746479503629, 0.9039833204335884, (
                0.9039833204335884, 0.34330936285738617, 0.15547042344214868,
                0.00234980678285521, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (198.36841310904038, 0.903982978129569, (
                0.903982978129569, 0.3430162765498365, 0.13444339777039793,
                0.001262899898283491, 0.0)),
            "pols_death": (0.15998560454135505, 0.0007435694678008622, (
                4.383327903369612e-05, 7.494511256199783e-05, 0.000388319502301852,
                7.524842679795865e-05, 0.0)),
            "pols_lapse": (0.7162285394246378, 0.005450125526297994, (
                0.005450125526297994, 0.0008693602061655525, 0.000339101825959122,
                3.0973239525812573e-06, 0.0)),
            "pols_term": (0.02776917646759615, 0.0001439677669132625, (
                0.0, 1.3349010322061003e-06, 0.00011031826208508199, 6.8377370517330245e-06,
                0.0)),
            "pols_entry_w": (0.09775242654826163, 0.00047779902746777973, (
                3.40268931313831e-07, 5.2050065438796995e-06, 0.00040992023862319106,
                2.2111063176514444e-05, 0.0)),
            "pols_entry_l": (0.0732965823762634, 0.000352955269278612, (
                2.417494714399106e-07, 3.694498593389072e-06, 0.0002945200177148753,
                1.8765802519188477e-05, 0.0)),
            "pols_entry_n": (0.05150402046211462, 0.00024593515944465005, (
                1.617964630481259e-07, 2.4707424721009268e-06, 0.000198966003154255,
                1.4898188250993424e-05, 0.0)),
            "ann_count": (0.19379754720365555, 0.0009589314956069185, (
                1.617964630481259e-07, 9.273375777862724e-06, 0.0007596480805896703,
                5.1420107139337846e-05, 0.0)),
            "mort_rate": (106.51477333750002, 1.0, (
                0.0005817125, 0.0026125, 0.0237375, 0.168945425, 1.0)),
            "lapse_rate": (32.09, 0.07, (
                0.07, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (90.74483972986356, 0.8432910140628302, (
                3.2091238545544663e-06, 0.00012920492159734347, 0.024829993095681336,
                0.1437537732755129, 0.8432910140628302)),
        },
    },
    20: {"rows": 888, "months": (0, 221, 443, 665, 887),
        "result_cf": {
            "pols_if": (166.3187450039702, 0.7119223883719101, (
                0.7119223883719101, 0.3113927749533991, 0.13646282725734263,
                0.0014899391999275656, 0.0)),
            "pols_act": (160.79011420575324, 0.7119028927795547, (
                0.7119028927795547, 0.31093372495486843, 0.11188408078356943,
                0.0008148901917910576, 0.0)),
            "care_w": (5.528630798216954, 0.027510996063630052, (
                1.9495592355514095e-05, 0.0004590499985306944, 0.024578746473773207,
                0.0006750490081365079, 0.0)),
            "care_l": (3.524050902164314, 0.017192742183503522, (
                1.3850811726855113e-05, 0.0002818038197729068, 0.015316597827097968,
                0.0004924433391979283, 0.0)),
            "care_n": (1.818648082185379, 0.008520576390801629, (
                9.26990126872707e-06, 0.00013816063822288445, 0.007687607656110427,
                0.0002964768954028609, 0.0)),
            "premiums": (868266.6167110675, 3844.275621009595, (
                3844.275621009595, 1679.0421147562895, 604.174036231275, 4.400407035671711,
                0.0)),
            "claims_lump": (73282.92511872135, 352.95526927861175, (
                0.41445039421522434, 5.987150097698529, 290.76421176396946,
                12.694438096522573, 0.0)),
            "claims_annuity": (38755.20734131587, 191.78629912138345, (
                0.2141326868212194, 2.945001199520609, 151.95931389808936,
                6.662973082483223, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (48736.82705351272, 177.98059709297752, (
                177.98059709297752, 93.11792042689353, 48.81168834011404,
                0.6438491300135741, 0.0)),
            "claim_expenses": (1335.2948091265037, 6.559433824427645, (
                0.007425569141606607, 0.10356078047650788, 5.2528039062720815,
                0.2300465175446934, 0.0)),
            "commissions": (26047.998501332026, 115.32826863028784, (
                115.32826863028784, 50.37126344268868, 18.125221086938247,
                0.13201221107015135, 0.0)),
            "net_cf": (680108.363887059, 3550.3307466361516, (
                3550.3307466361516, 1526.5172188090116, 89.26079723589177,
                -15.9629120019625, 0.0)),
        },
        "result_pols": {
            "pols_if": (166.3187450039702, 0.7119223883719101, (
                0.7119223883719101, 0.3113927749533991, 0.13646282725734263,
                0.0014899391999275656, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (160.79011420575324, 0.7119028927795547, (
                0.7119028927795547, 0.31093372495486843, 0.11188408078356943,
                0.0008148901917910576, 0.0)),
            "pols_death": (0.1579328230254674, 0.0007435694678008611, (
                4.736769836025524e-05, 8.74065057267316e-05, 0.0004192670772081258,
                5.137647454019637e-05, 0.0)),
            "pols_lapse": (0.5262203888788467, 0.0027261503202286835, (
                0.0027261503202286835, 0.0007879900439405747, 0.0002819699564395354,
                1.9943119576101455e-06, 0.0)),
            "pols_term": (0.02776917646759612, 0.00014396776691326225, (
                1.6161162820009034e-07, 2.0631386350317293e-06, 0.00011060943113856452,
                4.2226922545698875e-06, 0.0)),
            "pols_entry_w": (0.09773320338828195, 0.00047779902746777924, (
                5.83368337540256e-07, 8.441505737028362e-06, 0.000398301067479536,
                1.5062087015590001e-05, 0.0)),
            "pols_entry_l": (0.07328292511872135, 0.00035295526927861174, (
                4.1445039421522436e-07, 5.987150097698529e-06, 0.0002907642117639695,
                1.2694438096522573e-05, 0.0)),
            "pols_entry_n": (0.051494880101639155, 0.00024593515944464983, (
                2.7737356287935806e-07, 4.001492691324516e-06, 0.00019883896007335435,
                1.0029014935663697e-05, 0.0)),
            "ann_count": (0.1937760367065794, 0.0009589314956069173, (
                1.070663434106097e-06, 1.4725005997603044e-05, 0.0007597965694904469,
                3.331486541241611e-05, 0.0)),
            "mort_rate": (106.48379430000001, 1.0, (
                0.0007980875, 0.0033543125, 0.0273315375, 0.180174, 1.0)),
            "lapse_rate": (29.340000000000007, 0.045, (
                0.045, 0.03, 0.03, 0.03, 0.03)),
            "inc_rate_l": (90.74463182519787, 0.8432910140628302, (
                6.986016416697701e-06, 0.0002309330362429541, 0.028801313566070817,
                0.15271567848596765, 0.8432910140628302)),
        },
    },
    21: {"rows": 413, "months": (0, 103, 206, 309, 412),
        "result_cf": {
            "pols_if": (35.990292686706695, 0.6263007079125095, (
                0.6263007079125095, 0.08743231462073561, 0.0008507756147810464,
                2.138967270688712e-07, 0.0)),
            "pols_act": (25.652204659808984, 0.5341183479184305, (
                0.5341183479184305, 0.04853088166113226, 0.0005232872194063523,
                2.138967270688712e-07, 0.0)),
            "care_w": (10.338088026897713, 0.11199909330161105, (
                0.09218235999407895, 0.038901432959603355, 0.000327488395374694, 0.0, 0.0)),
            "care_l": (10.338088026897713, 0.11199909330161105, (
                0.09218235999407895, 0.038901432959603355, 0.000327488395374694, 0.0, 0.0)),
            "care_n": (7.4890961548695145, 0.07995512886952018, (
                0.0645323962761653, 0.028941708586711464, 0.0002565851724766189, 0.0, 0.0)),
            "premiums": (1128697.0050315955, 23501.207308410943, (
                23501.207308410943, 2135.3587930898193, 23.024637653879502,
                0.009411455991030333, 0.0)),
            "claims_lump": (112579.31233732941, 1499.347814214543, (
                1379.6127966710997, 389.5194465292099, 6.98102757588419,
                0.005046384936698582, 0.0)),
            "claims_annuity": (867239.6752688648, 10262.285510313948, (
                7443.378598181817, 3477.038018340276, 33.410081311837295,
                0.008575071352088648, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (9283.227046586293, 156.57517697812736, (
                156.57517697812736, 23.669167043911898, 0.2518943326723067,
                6.857700160564731e-05, 0.0)),
            "claim_expenses": (4739.291770326898, 56.4333029842707, (
                44.81020545913523, 18.38285287504325, 0.20901894789149728,
                8.619331333402186e-05, 0.0)),
            "commissions": (33860.91015094786, 705.0362192523282, (
                705.0362192523282, 64.06076379269457, 0.6907391296163851,
                0.00028234367973090996, 0.0)),
            "net_cf": (100994.58845754006, 13771.794311868436, (
                13771.794311868436, -1837.3114554913159, -18.518123644022175,
                -0.004647114292427476, 0.0)),
        },
        "result_pols": {
            "pols_if": (35.990292686706695, 0.6263007079125095, (
                0.6263007079125095, 0.08743231462073561, 0.0008507756147810464,
                2.138967270688712e-07, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (25.652204659808984, 0.5341183479184305, (
                0.5341183479184305, 0.04853088166113226, 0.0005232872194063523,
                2.138967270688712e-07, 0.0)),
            "pols_death": (0.5160063480354609, 0.005155763873984467, (
                0.0043938311583183905, 0.002468568163925502, 4.654024782205707e-05,
                2.0413673452683502e-08, 0.0)),
            "pols_lapse": (0.10113756880248129, 0.002485439693718463, (
                0.002485439693718463, 0.00018031678235045176, 1.2591661970129785e-06,
                4.904889468706063e-10, 0.0)),
            "pols_term": (0.009156791074567471, 0.00027424134717611066, (
                0.0, 0.00010232026337243875, 4.0477705296920665e-07, 0.0, 0.0)),
            "pols_entry_w": (0.22515862467465883, 0.0029986956284290857, (
                0.0027592255933421993, 0.0007790388930584201, 1.3962055151768378e-05,
                1.0092769873397163e-08, 0.0)),
            "pols_entry_l": (0.2251586246746588, 0.0029986956284290857, (
                0.0027592255933421993, 0.0007790388930584199, 1.396205515176838e-05,
                1.0092769873397163e-08, 0.0)),
            "pols_entry_n": (0.1700052871467218, 0.0021421602443014785, (
                0.0019669552527427337, 0.0006261119798238774, 1.098242468123235e-05,
                7.145892793407207e-09, 0.0)),
            "ann_count": (0.7226997293907207, 0.00855190459192829, (
                0.0062028154984848476, 0.00289753168195023, 2.784173442653108e-05,
                7.145892793407207e-09, 0.0)),
            "mort_rate": (134.5548610375, 1.0, (
                0.0633684875, 0.15539694999999998, 0.26002071250000003, 0.4640011625, 1.0)),
            "lapse_rate": (15.455, 0.055, (
                0.055, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (159.45448922206407, 1.1865062817614749, (
                0.061986248450729364, 0.18720320574656407, 0.3107259341638714,
                0.5495052230539853, 1.1865062817614749)),
        },
    },
    22: {"rows": 336, "months": (0, 83, 167, 251, 335),
        "result_cf": {
            "pols_if": (5.834369516815363, 0.181003830026256, (
                0.181003830026256, 0.009880147338639402, 6.707761273869535e-05,
                2.768223966067926e-08, 0.0)),
            "pols_act": (3.2858266100823452, 0.10810193730918163, (
                0.10810193730918163, 0.005302626868774215, 4.998459124208642e-05,
                2.768223966067926e-08, 0.0)),
            "care_w": (2.5485429067330156, 0.07290189271707437, (
                0.07290189271707437, 0.004577520469865186, 1.7093021496608923e-05, 0.0,
                0.0)),
            "care_l": (2.5485429067330156, 0.07290189271707437, (
                0.07290189271707437, 0.0045775204698651865, 1.7093021496608923e-05, 0.0,
                0.0)),
            "care_n": (1.9002814244442976, 0.05356899074807331, (
                0.05356899074807331, 0.0035397067720909377, 1.3083534619843902e-05, 0.0,
                0.0)),
            "premiums": (144576.3708436232, 4756.485241603992, (
                4756.485241603992, 233.31558222606546, 2.1993220146518024,
                0.0012180185450698874, 0.0)),
            "claims_lump": (25750.648373637352, 723.046930199755, (
                723.046930199755, 55.4403534043899, 0.8035140131170541,
                0.000696655659478434, 0.0)),
            "claims_annuity": (222721.95579023715, 6564.11236591249, (
                6564.11236591249, 410.48380550451594, 2.2142526769302093,
                0.0011846889433537392, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1485.182832634573, 45.250957506564, (
                45.250957506564, 2.621993872718142, 0.019085145081353897,
                8.444398279353356e-06, 0.0)),
            "claim_expenses": (1185.5146328623616, 34.58093749329959, (
                34.58093749329959, 2.2647527236460485, 0.017261192951713078,
                1.190276052542492e-05, 0.0)),
            "commissions": (4337.291125308696, 142.69455724811976, (
                142.69455724811976, 6.999467466781963, 0.06597966043955407,
                3.654055635209662e-05, 0.0)),
            "net_cf": (-110904.22191105694, 2753.200506756236, (
                -2753.200506756236, -244.49479074598653, -0.920770673868082,
                -0.0007202137729191606, 0.0)),
        },
        "result_pols": {
            "pols_if": (5.834369516815363, 0.181003830026256, (
                0.181003830026256, 0.009880147338639402, 6.707761273869535e-05,
                2.768223966067926e-08, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (3.2858266100823452, 0.10810193730918163, (
                0.10810193730918163, 0.005302626868774215, 4.998459124208642e-05,
                2.768223966067926e-08, 0.0)),
            "pols_death": (0.1623691231397624, 0.003992900934039353, (
                0.003992900934039353, 0.0004002824706062238, 4.400551053216719e-06,
                2.847555999760538e-09, 0.0)),
            "pols_lapse": (0.012197722821514666, 0.0004036638439906381, (
                0.0004036638439906381, 1.951416756988157e-05, 1.188276013960141e-07,
                6.295713038968465e-11, 0.0)),
            "pols_term": (0.00643698406497894, 0.00021110965456145616, (
                0.00021110965456145616, 9.378206937066443e-06, 4.438226503151227e-09, 0.0,
                0.0)),
            "pols_entry_w": (0.05150129674727469, 0.00144609386039951, (
                0.00144609386039951, 0.00011088070680877981, 1.6070280262341077e-06,
                1.393311318956868e-09, 0.0)),
            "pols_entry_l": (0.05150129674727469, 0.00144609386039951, (
                0.00144609386039951, 0.00011088070680877981, 1.607028026234108e-06,
                1.393311318956868e-09, 0.0)),
            "pols_entry_n": (0.04122469281650384, 0.0011329808723093168, (
                0.0011329808723093168, 8.991523831690821e-05, 1.2162866183137527e-06,
                9.87240786128116e-10, 0.0)),
            "ann_count": (0.18560162982519765, 0.005470093638260408, (
                0.005470093638260408, 0.00034206983792042995, 1.8452105641085076e-06,
                9.87240786128116e-10, 0.0)),
            "mort_rate": (127.45569615000001, 1.0, (
                0.13199375, 0.2010135, 0.3153878625, 0.49483995000000003, 1.0)),
            "lapse_rate": (11.88, 0.045, (
                0.045, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (151.5919322515119, 1.1865062817614749, (
                0.15634127235699383, 0.24354488427446055, 0.37441488548616525,
                0.5861550804150202, 1.1865062817614749)),
        },
    },
    23: {"rows": 961, "months": (0, 240, 480, 720, 960),
        "result_cf": {
            "pols_if": (216.30076362959682, 1.0, (
                0.0, 0.36785020397221296, 0.16578029432356142, 0.0029270831678873347, 0.0)),
            "pols_act": (210.7717119436009, 1.0, (
                0.0, 0.3676202882350899, 0.14694521205499808, 0.0015607860545038322, 0.0)),
            "care_w": (5.529051685995921, 0.02751099606363015, (
                0.0, 0.00022991573712303698, 0.018835082268563348, 0.0013662971133835027,
                0.0)),
            "care_l": (3.524349926901809, 0.017192742183503612, (
                0.0, 0.00014171474069206877, 0.011789060621670329, 0.0009783939257495917,
                0.0)),
            "care_n": (1.8188482105437216, 0.00852057639080167, (
                0.0, 7.017623596703048e-05, 0.00604246088458668, 0.0005688553543268757,
                0.0)),
            "premiums": (1138167.2444954447, 5400.0, (
                0.0, 1985.1495564694856, 793.5041450969896, 8.428244694320695, 0.0)),
            "claims_lump": (73296.82560401734, 352.9552692786131, (
                0.0, 2.6852987516947553, 233.00116018294614, 21.998542841303728, 0.0)),
            "claims_annuity": (38759.54199789591, 191.78629912138422, (
                0.0, 1.3565340312005507, 118.52934913932528, 12.271220769296223, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (84645.85360232728, 20252.5, (
                0.0, 112.21178876993059, 61.70606699048297, 1.3294055818808608, 0.0)),
            "claim_expenses": (1335.4726779674845, 6.559433824427671, (
                0.0, 0.047339844538487545, 4.128239529397862, 0.4167732334389242, 0.0)),
            "commissions": (129483.02368541459, 97200.0, (
                0.0, 59.55448669408457, 23.80512435290969, 0.25284734082962085, 0.0)),
            "net_cf": (810646.5269278222, 112052.5, (
                0.0, 1809.2941083780368, 352.3342049019277, -27.84054507242866, 0.0)),
        },
        "result_pols": {
            "pols_if": (216.30076362959682, 1.0, (
                0.0, 0.36785020397221296, 0.16578029432356142, 0.0029270831678873347, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_act": (210.7717119436009, 1.0, (
                0.0, 0.3676202882350899, 0.14694521205499808, 0.0015607860545038322, 0.0)),
            "pols_death": (0.16054465860903502, 0.0007435694678008646, (
                0.0, 6.851816000331204e-05, 0.0003047195372428824, 8.671603801102144e-05,
                0.0)),
            "pols_lapse": (0.8116861649233702, 0.007828069608075434, (
                0.0, 0.001407578044600794, 0.00037112635204154506, 3.8354144450575546e-06,
                0.0)),
            "pols_term": (0.027769176467596225, 0.0001439677669132629, (
                0.0, 9.788661573150162e-07, 8.459186501901637e-05, 8.336338805045374e-06,
                0.0)),
            "pols_entry_w": (0.09775276889795319, 0.00047779902746778114, (
                0.0, 3.781957314951734e-06, 0.00032381370288897874, 2.5929080556279097e-05,
                0.0)),
            "pols_entry_l": (0.07329682560401735, 0.0003529552692786131, (
                0.0, 2.6852987516947552e-06, 0.00023300116018294613, 2.1998542841303726e-05,
                0.0)),
            "pols_entry_n": (0.05150418324793819, 0.00024593515944465086, (
                0.0, 1.796302162340923e-06, 0.00015751901600442604, 1.746405088663036e-05,
                0.0)),
            "ann_count": (0.19379770998947954, 0.0009589314956069211, (
                0.0, 6.782670156002754e-06, 0.0005926467456966264, 6.135610384648111e-05,
                0.0)),
            "mort_rate": (106.52180505, 1.0, (
                0.0, 0.002230425, 0.0181215625, 0.15841662499999998, 1.0)),
            "lapse_rate": (33.24000000000001, 0.09, (
                0.0, 0.045, 0.03, 0.03, 0.03)),
            "inc_rate_l": (90.74487464430587, 0.8432910140628302, (
                0.0, 8.763350851018312e-05, 0.018156968127212406, 0.13546670674183622,
                0.8432910140628302)),
        },
    },
}
# END generated fingerprint: LTC_JP_SEC


# ---------------------------------------------------------------------------
# Compiled (JPLIB-SEC-PLAN.md J2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_jp CI job, which sets JPLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_jp.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points, where the care-state
# mortality's cap and the healthy mortality's at the terminal age bind and the window of
# annuity cohorts is full, at the shipped References; these hold what is LTC's own: the
# comparison on the splice grid, the rider's binding path bit for bit among it, at the
# contract's longest cover, where each bound binds, at the edges of the References'
# domains, on histories of their own, on keys written as floats and on tables past the
# contract; the loops and the readers at their edges; the refusals, and every state of
# S's read or refused as modelx reads or refuses it; the checks on a residual that is not
# a number and the NaNs sent to a bound; the deepest calls on a 1 MiB stack; a Reference
# set late; and the runner.
#
# Every compiled case carries annuity cohorts of its own, the committed cohorts of the
# case's points or the generator's (_compiled_case): Data refuses a cohort on a point its
# table does not hold.  Every C4 comparison here passes the model's also, _ltc_c4_also,
# the spec's c4_also, which the conventions' C4 passes on the committed points: every cell
# of a code at every code it takes, in every month of the frame and the month after it,
# the count at BEF_LAPSE and AFT_DECR, which no swept cell reads, among them
# (UKLIB-SEC-PLAN.md, M15).  TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row, which needs no compiler, holds it to
# the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (jp_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


def _compiled_case(build, dest, table=None, cohorts=None, edits=None):
    """A directory where modelx and the compiled model read the same inputs
    (``jp_sec_support.compiled_case``); its model folder.

    Its SEC table is ``table``, by default the committed one, and its annuity cohorts the
    rows of ``cohorts``, by default the committed ones, on the points ``table`` labels,
    since ``Data`` refuses a cohort on a point its table does not hold; every other input
    is changed by ``edits``, as :func:`jp_sec_support.temp_inputs` takes them.  ``table``
    is indexed by ``point_id``, or holds it as a column on a default index, as the
    generator writes it.
    """
    table = _committed() if table is None else table
    labels = table["point_id"] if "point_id" in table.columns else table.index
    cohorts = _committed_cohorts() if cohorts is None else cohorts
    held = cohorts[cohorts["point_id"].isin(labels)].reset_index(drop=True)
    return compiled_case(build, dest, model_points=table,
                         edits={**(edits or {}), COHORTS: held})


# How many rows of a grid C4 compares at once, counting both processes, the pytest process
# and its child, which each hold a chunk at once (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*).  compiled_mismatches sweeps every row of its case
# in one modelx read and keeps every value of every row, in the parent and in the child,
# until it compares them.  An LTC row runs at most 1,068 months, and caches about as many
# cells a month as a Cancer row, but the care-state survival, keyed by the month and by
# each month a cohort has survived, 109 values a month at ten instalments: modelx holds
# them in dicts, the compiled model in one C array a point.  Measured at M14, the splice
# grid's core, compared ten rows at a time, peaks at 1,987 MiB in its largest process, far
# inside a runner's 7 GB; the shard's peaks, the process tree's among them, are in the
# record.
C4_CHUNK = 10


def _chunked_mismatches(build, root, table, *, cohorts=None, refs=None, edits=None,
                        exact=None, size=C4_CHUNK):
    """C4 on the rows of ``table``, ``size`` at a time: each chunk beside the build in a
    directory of its own under ``root``, with the rows of ``cohorts`` on its points and
    the other inputs changed by ``edits`` (:func:`_compiled_case`), compared under
    ``refs`` with the model's ``also`` (``jp_sec_support.compiled_mismatches``),
    bit for bit where ``exact`` is True, and removed, and collected, before the next, so
    that no comparison holds more than a chunk's values.  The mismatches, each naming the
    chunk's first row."""
    found = []
    for start in range(0, len(table), size):
        chunk = table.iloc[start:start + size]
        case = _compiled_case(build, root / f"chunk{start}", chunk, cohorts, edits)
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, exact=exact, also=_ltc_c4_also)]
        shutil.rmtree(case.parent)
        gc.collect()
    return found


def _compiled_grid(tmp_path):
    """The splice grid this run selects, built from S as the splice builds it
    (:func:`_splice_pair`), each S closed and its points released before any comparison:
    ``[(tag, the generated SEC table indexed by point_id, its annuity cohorts, the edits of
    its inputs)]``, the main pair's and the heavy variant's, on its own lapse table."""
    grids = []
    for tag, s_table, edits in (("main", _s_table_with_variants(), None),
                                ("heavy", _s_heavy_table(), {LAPSE: _heavy_lapse()})):
        s = mx.read_model(temp_inputs(tmp_path / f"s_{tag}", model_path(TWIN),
                                      model_points=s_table, edits=edits),
                          name=_name(f"grid_s_{tag}"))
        try:
            for ref, value in SPLICED_REFS.items():
                setattr(s.Projection, ref, value)
            points = set(s_table.index)
            derived = [(p, d) for _, p, d in _selected(SPLICES, CORE_SPLICES)
                       if p in points]
            futures = [(p, k) for p, k in _selected(FUTURES, CORE_FUTURES) if p in points]
            spec = dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(futures),
                                       derived_refs={})
            table, companions = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
            gc.collect()
        assert set(companions) == {COHORTS}
        grids.append((tag, table.set_index("point_id"), companions[COHORTS], edits))
    return grids


# The S points whose every row C4 compares bit for bit on every platform, as C2 holds the
# committed rows: T2's sixth and seventh variants, the rider's point on a heavy lapse table
# and at its own selective-lapse loading of 5, where the rider's min binds, a path no
# derived row can bind (JPLIB-SEC-PLAN.md §4, *Decided at the review of M13*; §6.8, *C*,
# *The rider's binding path*).  The rows where it binds at the valuation date, the core's.
BIT_FOR_BIT = (*HEAVY, *BOUND)
BINDING_ROWS = (("derived", 14, 481), ("derived", 15, 480))


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's, and on the
    rider's binding path bit for bit.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the
    others return (``sample_sec.py``).  What the compiled model computes on them is held
    here: the splice grid's rows, S's points and its variants as twins, restated in force
    at T2's months, ten instalments on the female point issued at 40, two on the anchor
    cell, the rider inside the 不担保期間, the state test without the company limb and a
    要支援 threshold among them, each opened with S's state and its annuity cohorts, and
    issued later, under the splice's References, every module that ships off switched on
    in the tables (:data:`SWITCHED_ON`); and the heavy variant's rows on its own lapse
    table.  The grid is the one this run selects, the core by default and the full grid
    under ``JPLIB_SEC_FULL=1``, and the test carries no ``sec_full`` mark, since a skipped
    compile test fails the cython_jp job.  The grid's tables and cohorts are generated
    first, each S released (:func:`_compiled_grid`); they then go beside the build
    :data:`C4_CHUNK` rows at a time, modelx sweeps every point fully, and the compiled
    model must agree at every argument modelx caches, identically on x86-64 and to 1e-12
    relative elsewhere, with every raise and every ``Data`` array
    (``jp_sec_support.compiled_mismatches``).  The rows of T2's sixth and seventh variants,
    where the rider's ``min`` binds (:data:`BIT_FOR_BIT`), the rows of
    :data:`BINDING_ROWS` among them, are compared bit for bit on every platform, as C2
    holds the committed rows: no committed row binds it.
    """
    build = sec_build(SEC)
    policies = [_policy_of(p) for p in BIT_FOR_BIT]
    found, exact_rows = [], set()
    for tag, table, cohorts, edits in _compiled_grid(tmp_path / "grid"):
        exact = table["source_policy_id"].isin(policies).to_numpy()
        exact_rows |= set(zip(table.loc[exact, "source_policy_id"],
                              table.loc[exact, "source_mth"]))
        for part, rows, bits in (("exact", table[exact], True),
                                 ("grid", table[~exact], None)):
            if len(rows):
                found += [f"{tag}, {part}: {line}" for line in _chunked_mismatches(
                    build, tmp_path / f"{tag}_{part}", rows, cohorts=cohorts,
                    refs=SPLICED_REFS, edits=edits, exact=bits)]
    binding = {(_policy_of(p), d) for _, p, d in BINDING_ROWS}
    assert binding <= exact_rows, (binding, exact_rows)
    assert not found, _mismatch_lines(found)


# The contract's extremes (product-spec.md, held by proj_len() and Data): the contract's
# longest cover, 948 months, from the youngest issue age, 40, a female to her terminal age,
# 118, at ten instalments, every module switched on: S point 7, the simplified-
# underwriting point, under a label and a policy_id of its own, as (S point, policy_id).
EXTREMES = {31: (7, "LTC-009031")}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator: ``(rows, cohorts)``.

    Each of :data:`EXTREMES` in a copy of S's table, a female issued at 40 with ten
    instalments and every module switched on (:data:`SWITCHED_ON`), its twin issued at the
    valuation date, the same issued ``future_horizon_mth``, 120 months, after it, and the
    same restated in force in the month before its terminal age, 935, every cohort of the
    window in payment, and in its last covered month, 947, which holds no life, each opened
    with S's state there and its 108 cohorts; so ``t`` reaches 1,069, ``z`` and ``k`` 108,
    the furthest ``spec_sec.py`` sizes for.  S's tables serve: the female mortality runs
    from 40 to 118.  S is closed, its points released, before the rows are returned.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, policy) in EXTREMES.items():
        row = s_table.loc[[base]].assign(issue_age=YOUNGEST, annuity_max=10, **SWITCHED_ON,
                                         policy_id=policy)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=pd.concat(rows)),
                      name=_name("extremes_s"))
    try:
        ends = {p: _point(s, p).proj_len() for p in EXTREMES}
        assert set(ends.values()) == {948}, ends
        spec = dataclasses.replace(
            SPEC, derived=tuple((p, d) for p in EXTREMES for d in (935, 947)),
            future=tuple((p, 120) for p in EXTREMES), derived_refs={})
        table, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return table.set_index("point_id"), companions[COHORTS]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest cover, every cell compiled.

    The rows of :func:`_contract_extremes`, the female point issued at 40, the contract's
    longest cover, at ten instalments with every module on, issued now and 120 months on
    and in force in the month before her terminal age and in her last month, read every
    cache as far as ``spec_sec.py`` sizes it for: ``t`` to 1,069, the count the
    roll-forward's residual reads in the month after the month after the 1,068-month
    frame, beside it the timings and the kinds at every code; ``z`` to 108, the oldest
    cohort of a full window, which the row in force reads; and the care-state survival's
    ``k`` to 108, the months a cohort is carried to its last instalment, and its ``t`` to
    1,068.  The reach is asserted in modelx first, each row released once read.  modelx
    then sweeps every row fully, and the compiled model must agree everywhere.  A cache
    one too small for the contract raises ``IndexError`` compiled where modelx reads on,
    and fails here, though the spec check passes it and the sample, which traces the
    committed points, passes no ``t`` past 961: this holds the caches to the contract, and
    not the contract to the sample.
    """
    build = sec_build(SEC)
    rows, cohorts = _contract_extremes(tmp_path / "rows")
    folder = _compiled_case(build, tmp_path / "extremes", rows, cohorts)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {"t": set(), "z": set(), "k": set(), "surv_t": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _ltc_c4_also(p)
            reach["t"] |= {args[0] for args in _cached_args(p.cells["pols_if_at"])}
            reach["z"] |= {args[0] for args in _cached_args(p.cells["ann_coh_init"])}
            surv = _cached_args(p.cells["care_surv"])
            reach["k"] |= {args[1] for args in surv}
            reach["surv_t"] |= {args[0] for args in surv}
            del p
            _release(model, key, collect=True)
        top = {name: max(values) for name, values in reach.items()}
        assert top == {"t": 1069, "z": 108, "k": 108, "surv_t": 1068}, top
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_ltc_c4_also)
    assert not found, _mismatch_lines(found)


def _bounds_binding():
    """Each row where a bound binds that no committed row reaches, as (case, the rows, the
    References set): the oldest point's twin under a selective-lapse loading of 10^6
    written in its column, where the monthly entry rate into the waiver grade passes 1 and
    its cap binds (:func:`test_the_monthly_entry_rate_is_capped_at_1`); and each opening
    ledger past the one it nests in by half what ``check_nesting`` allows, the edge
    ``proj_len()`` accepts, where the nesting residual's ``min`` takes the negative slack in
    the valuation month (:data:`NESTED`)."""
    committed = _committed()
    cases = [("the entry rate's cap at 1, under a loading of 10^6",
              _set("sel_lapse_lambda", [8], 1e6)(committed).loc[[8]], {})]
    for case, edit, point, outcome in NESTED:
        if outcome == "edge":
            cases.append((case, edit(committed).loc[[point]], {}))
    return cases


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_each_bound_binds(
        sec_build, tmp_path):
    """C4 where a bound binds that no committed row binds, each cell compiled as in modelx.

    The committed rows bind the two mortality caps, the care state's from male age 105 and
    female 111 and the healthy one at the terminal age, which the conventions' C4 holds
    compiled; the splice grid binds the rider's ``min``, bit for bit
    (:func:`test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid`).
    The other bounds are compared here where they bind (:func:`_bounds_binding`): the
    monthly entry rate's cap at 1, written with the bound second, on the oldest point
    under a loading of 10^6, where every active life enters the waiver grade once its
    lapses pass the reference, and no count goes below 0; and the nesting residual's
    ``min`` of its three slacks where an opening ledger passes the one it nests in by
    half what its check allows, the lump-sum share past the waived share and the annuity
    ledger past the lump-sum share, each closing its check.  Each row goes beside the
    build with its cohorts, and the compiled model must agree with modelx everywhere, each
    capped rate, each residual and each check's verdict among it.
    """
    build = sec_build(SEC)
    cases = _bounds_binding()
    assert len(cases) == 3, [case for case, *_ in cases]
    found = []
    for n, (case, rows, refs) in enumerate(cases):
        folder = _compiled_case(build, tmp_path / f"bound{n}", rows)
        found += [f"{case}: {line}" for line in compiled_mismatches(
            build, folder, refs=refs, also=_ltc_c4_also)]
        shutil.rmtree(folder.parent)
    assert not found, _mismatch_lines(found)


# The accepted edges of the References' domains the default run compares compiled, beside
# the lives left at the frame's end (LEFT_AT_END), one of which is mort_be_factor's edge at
# 0: the gate below 65 at 1, as DOMAIN_CORE has the modelx comparison with S.  Every other
# accepted edge of DOMAINS is compared on the full grid (J6).
DOMAIN_EDGES_CORE = DOMAIN_CORE


def _domain_cases(tmp_path):
    """Each set of References at the edges of their domains that the frame accepts, as
    (case, the rows, their cohorts, the References set).

    Each accepted case of :data:`DOMAINS` this run selects, :data:`DOMAIN_EDGES_CORE` by
    default and every one under ``JPLIB_SEC_FULL=1``, on the committed twin of the S point
    that reads it (:data:`DOMAIN_TWIN`); and each ``mort_be_factor`` of
    :data:`LEFT_AT_END`, below 1, at which the terminal age's rate is below 1 and lives are
    left at the frame's end, on the oldest point's twin and its row restated at S month
    444, the terminal age's first month, read from S at the factor by the generator, with
    :data:`SPLICED_REFS`, as the lives' test at the frame's end reads them
    (:func:`test_the_lives_left_at_the_frame_s_end_are_s_below_the_shipped_factor`).  Each
    S is closed, its points released, before the rows are returned.
    """
    committed = _committed()
    cases = []
    for case, refs, reads, outcome, _ in DOMAINS:
        if outcome == "accepted" and (SEC_FULL or case in DOMAIN_EDGES_CORE):
            twin = _label(committed, "twin", DOMAIN_TWIN[reads], 0)
            cases.append((case, committed.loc[[twin]], None, refs))
    for factor in LEFT_AT_END:
        refs = {**SPLICED_REFS, "mort_be_factor": factor}
        s = mx.read_model(temp_inputs(tmp_path / f"s{factor}", model_path(TWIN),
                                      model_points=_s_table().loc[[8]]),
                          name=_name("domain_s"))
        try:
            for ref, value in refs.items():
                setattr(s.Projection, ref, value)
            spec = dataclasses.replace(SPEC, derived=((8, 444),), future=(),
                                       derived_refs={})
            table, companions = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
        cases.append((f"lives left at the frame's end, mort_be_factor at {factor}",
                      table.set_index("point_id"), companions[COHORTS], refs))
    return cases


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_domains_edges(
        sec_build, tmp_path):
    """C4 at the edges of the References' domains, compiled as in modelx, the lives left
    at the frame's end below the shipped ``mort_be_factor`` among them (JPLIB-SEC-PLAN.md
    §4, *Decided at the review of M13*).

    Each Reference with no table to hold it is held to a domain by ``proj_len()``, and its
    edges, which the frame accepts, take the cells where no shipped value takes them: a
    ``mort_be_factor`` of 0, no healthy death, and of 10^9, every rate at its cap; a
    ``care_mort_mult`` of 1, the care states dying as the healthy do; each gate and share
    at 0 and at 1; ``sub65_age`` at 0 and past every age; and the rider's wait at 0
    (:data:`DOMAINS`).  And below the shipped factor, which the domain accepts, the
    terminal age's rate is below 1, and the frame leaves lives in force at its end, as
    ``LTC_JP_S`` does: the count, the deaths, the lapses and the terminations of the last
    month, and the count carried out of it, ``pols_if_at`` at ``AFT_DECR`` and the count
    at ``t = proj_len()``, all above 0 (:data:`LEFT_AT_END`).  Each case of
    :func:`_domain_cases` goes beside the build under its References, and the compiled
    model must agree with modelx everywhere, what the frame leaves at its end among it: by
    default the gate below 65 at 1 and both factors of :data:`LEFT_AT_END`, the factor's
    edge at 0 among them, and with ``JPLIB_SEC_FULL=1`` every accepted edge.
    """
    build = sec_build(SEC)
    cases = _domain_cases(tmp_path / "s")
    accepted = [case for case in DOMAINS if case[3] == "accepted"]
    assert len(cases) == (len(accepted) if SEC_FULL else len(DOMAIN_EDGES_CORE)) + len(
        LEFT_AT_END), [case for case, *_ in cases]
    found = []
    for n, (case, rows, cohorts, refs) in enumerate(cases):
        folder = _compiled_case(build, tmp_path / f"edge{n}", rows, cohorts)
        found += [f"{case}: {line}" for line in compiled_mismatches(
            build, folder, refs=refs, also=_ltc_c4_also)]
        shutil.rmtree(folder.parent)
    assert not found, _mismatch_lines(found)


def _histories(tmp_path):
    """The rows whose history the References they are projected under would not rebuild,
    as (case, the rows, their cohorts): the rows of :data:`HISTORY_ROWS`, read from S under
    :data:`HISTORY_REFS` by the generator and projected at the shipped References
    (:class:`TestHistory`); and the balances :class:`TestHistory` writes into committed
    rows by hand, each under a label of its own with its row's cohorts: the anchor cell at
    108 half on waiver, the rider's point at 240 with its rider's ledger at a tenth, the
    anchor cell at 108 with its lump-sum share at its waived share and its cohort at
    ``z = 5`` moved to ``z = 10``, and the selective-lapse point at 43, :data:`K14_ROW`,
    with its lapsed share and its cohort's share at 0.5 and 0.5, 0.1 and 0.5, and 0 and 1.
    S is closed, its points released, before the rows are returned.
    """
    points = _s_table().loc[sorted({p for p, _ in HISTORY_ROWS})]
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=points),
                      name=_name("histories_s"))
    try:
        for ref, value in HISTORY_REFS.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(SPEC, derived=HISTORY_ROWS, future=(), derived_refs={})
        table, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    table = table[table["row_kind"] == "derived"].set_index("point_id")
    assert len(table) == len(HISTORY_ROWS), list(table.index)
    cases = [("the history rows", table, companions[COHORTS])]
    committed, cohorts = _committed(), _committed_cohorts()
    anchor = _label(committed, "derived", 1, 108)
    rider = _label(committed, "derived", 6, 240)
    lapsed = _label(committed, "derived", *K14_ROW)
    written = [
        (anchor, _then(_set("pols_act_init", [anchor], 0.5),
                       _set("care_w_init", [anchor], 0.5)), None),
        (rider, _set("care_dem_init", [rider], 0.1), None),
        (anchor, _set("care_l_init", [anchor], float(committed.at[anchor, "care_w_init"])),
         _moved_cohort(anchor, 5, 10)),
        *[(lapsed, _then(_set("lapse_cum_init", [lapsed], share),
                         _set("cohort_frac_init", [lapsed], cohort)), None)
          for share, cohort in ((0.5, 0.5), (0.1, 0.5), (0.0, 1.0))]]
    rows, lines = [], []
    for n, (label, edit, cohorts_edit) in enumerate(written):
        new = 201 + n
        row = edit(committed).loc[[label]]
        row.index = pd.Index([new], name="point_id")
        rows.append(row)
        held = cohorts_edit(cohorts) if cohorts_edit is not None else cohorts
        lines.append(held[held["point_id"] == label].assign(point_id=new))
    cases.append(("the balances written by hand", pd.concat(rows),
                  pd.concat(lines, ignore_index=True)))
    return cases


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_histories_of_their_own(
        sec_build, tmp_path):
    """C4 on history the References a row is projected under would not rebuild, each
    opening column read and none recomputed (JPLIB-SEC-PLAN.md §4, *Decided at the review
    of M5*; UKLIB-SEC-PLAN.md K14), compiled as in modelx.

    The rows of :func:`_histories`: the anchor cell at 108, the rider's point at 240, the
    selective-lapse point at 43 and the simplified-underwriting point at 60, read from S
    under the care-state multiple, the mortality factor, the gate below 65, the rider's
    share and the reference lapse ratio of :data:`HISTORY_REFS`, projected at the shipped
    References, their four shares, the rider's ledger, their cohorts and their lapsed and
    cohort's shares all other than the shipped References would rebuild; and the balances
    :class:`TestHistory` writes by hand, which S would not reach: half the anchor cell on
    waiver, a tenth of the rider's point in its ledger, the lump-sum share at the waived
    share with a cohort five months older, and the selective-lapse point's lapsed share
    above, below and at nothing beside its cohort's share.  Each goes beside the build
    with its cohorts, at the shipped References, and the compiled model must agree with
    modelx everywhere.
    """
    build = sec_build(SEC)
    cases = _histories(tmp_path / "s")
    assert [case for case, *_ in cases] == ["the history rows",
                                           "the balances written by hand"]
    found = []
    for n, (case, rows, cohorts) in enumerate(cases):
        found += [f"{case}: {line}" for line in _chunked_mismatches(
            build, tmp_path / f"history{n}", rows, cohorts=cohorts)]
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the age and the instalments, the amounts, the premium, and the flags
# written 0 and 1.  And the assumption tables' keys that are numbers, the mortality's ages
# and the lapse table's policy years; the prevalence's and the grades' keys are names.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "annuity_max", "lump_amount",
                 "annuity_amount", "dementia_amount", "premium", "company_limb",
                 "dementia_rider", "waiting_1y")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``23.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the flags as ``1.0`` and ``0.0``; the annuity cohorts
    with their points and ``z`` as floats; and the two assumption tables' numeric keys as
    floats (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds,
    modelx's ``Data`` on the floats is held to its ``Data`` on the same rows as written:
    every array of the same dtype and values, and every number of the same type, so that a
    key read as a float fails here, naming its cell, and not in the compiled sweep.  Then,
    a chunk at a time (:func:`_chunked_mismatches`), modelx sweeps every point, and the
    compiled model must agree everywhere, every ``Data`` array included, in dtype and
    shape.
    """
    build = sec_build(SEC)
    rows, cohorts = _committed(), _committed_cohorts()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    lines = cohorts.assign(point_id=cohorts["point_id"].astype(float),
                           z=cohorts["z"].astype(float))
    folder = _compiled_case(build, tmp_path / "floats", floats, lines, FLOAT_KEYS)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    written = pd.read_csv(folder.parent / COHORTS)
    assert all(written[c].dtype == float for c in ("point_id", "z"))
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
        _release_all(model)
        model.close()
        _release_all(as_written)
        as_written.close()
    found = _chunked_mismatches(build, tmp_path / "chunks", floats, cohorts=lines,
                                edits=FLOAT_KEYS)
    assert not found, _mismatch_lines(found)


def _tables_past_the_contract(table, file):
    """Each assumption table reshaped past what the contract reads, its rows out of order,
    an edit of ``file``.

    The mortality table from age 0, each sex's ages below 40 at its rate at 40, and the
    male rows carried to 118, the female terminal age and ``omega_age_max``, at the rate
    of the male terminal age, 1: the female rows, which end at 118, can go no further; the
    lapse table to policy year 40, every year past 21 at its rate; the grade table with
    要介護4 and 5 at shares below 要介護3's, which no point reads; and the prevalence's
    parameters as written.  Each table's rows the added ones first, then the rest in
    reverse.
    """
    if file == MORT:
        parts = []
        for sex in ("M", "F"):
            rows = table[table["sex"] == sex]
            first, last = int(rows["age"].min()), int(rows["age"].max())
            parts += [rows[rows["age"] == first].assign(age=a) for a in range(first)]
            parts += [rows[rows["age"] == last].assign(age=a) for a in range(last + 1, 119)]
        return pd.concat([*parts, table.iloc[::-1]], ignore_index=True)
    if file == LAPSE:
        last = table[table["policy_year"] == 21]
        return pd.concat([*(last.assign(policy_year=y) for y in range(40, 21, -1)),
                          table.iloc[::-1]], ignore_index=True)
    if file == GRADES:
        top = table[table["grade"] == "care3"]
        added = top.iloc[[0, 0]].assign(grade=["care5", "care4"], share_ge=[0.12, 0.21])
        return pd.concat([added, table.iloc[::-1]], ignore_index=True)
    return table.iloc[::-1].reset_index(drop=True)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_past_the_contract(
        sec_build, tmp_path):
    """C4 where the assumption tables' keys lie past what the contract reads, and in any
    order: each table's lookup reads the table's own extent, not a cache, and each array
    is built from its table sorted by its key (JPLIB-SEC-PLAN.md §4, *Settled by Term's C
    step*; §6.8, *C*).

    The mortality table from age 0 and the male rows to 118, so that the mortality array
    is held from age 0, the table's first, to the oldest age it holds, every male frame
    two years longer, its last years holding no life; the lapse table to policy
    year 40, read at its own last year and not at 21; and the grade table with two grades
    no point reads; each table's rows added first and the rest in reverse, and the model
    point table and its annuity cohorts in reverse too (:func:`_tables_past_the_contract`).
    No key a file gives sizes a cache: the arrays are ``Data``'s, read by their positions.
    The committed points go beside the build with those tables, and the compiled model
    must agree with modelx everywhere, every ``Data`` array, its padding among it,
    included.
    """
    build = sec_build(SEC)
    edits = {file: (lambda t, f=file: _tables_past_the_contract(t, f))
             for file in (MORT, LAPSE, PREV, GRADES)}
    turned = _committed().iloc[::-1]
    lines = _committed_cohorts().iloc[::-1].reset_index(drop=True)
    folder = _compiled_case(build, tmp_path / "past", turned, lines, edits)
    model = mx.read_model(folder, name=_name("past"))
    try:
        data = model.Data
        facts = (data.mort_age_first(), list(data.mort_age_last()),
                 data.lapse_last_year(), list(data.model_point_table().index[:2]))
        assert facts == (0, [118, 118], 40, [23, 22]), facts
    finally:
        _release_all(model)
        model.close()
    shutil.rmtree(folder.parent)
    found = _chunked_mismatches(build, tmp_path / "chunks", turned, cohorts=lines,
                                edits=edits)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_table_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, and ``Data.mort_age_first()`` the
    shipped first age moved, where an array padded from age 0 raised ``MemoryError``
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`): both read in a
    child, each space's class from an extension module.  Modelx's are read from the shipped
    model read afresh, no point swept, and closed: ``sec_model`` would sweep the committed
    model for them and hold it to the module's end.  And the first point's ``proj_len`` and
    ``result_cf`` on the moved table, asked in the same child, raise modelx's error with
    modelx's words, ``proj_len()``'s refusal, modelx's read from the moved table afresh
    and closed.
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
        _release_all(model)
        model.close()
    moved = mx.read_model(folder, name=_name("moved_mortality"))
    try:
        p = projection(moved, point_keys(moved)[0])
        want = [_did(p.proj_len), _did(p.result_cf)]
    finally:
        _release_all(moved)
        moved.close()
    assert want[1][0] == "raised", want
    assert want[1][1].startswith("ValueError: point_id "), want
    assert got["values"][0] == want, got["values"]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_past_the_shipped_settings(
        sec_build, tmp_path):
    """C4 where the prevalence is read past what the shipped settings read, each cell
    compiled as in modelx, ``prev_rate``'s ``math.exp`` Python's own in both.

    Each setting of :data:`PREVALENCE_SETTINGS`, under which modelx's twins are S's
    (:func:`test_a_twin_is_s_where_the_prevalence_is_read_past_the_shipped_settings`):
    ``omega_age_max`` at 120, with the female table carried to 120, on the female twins,
    whose frames read the prevalence to 121, and whose 972 months from 40 stay inside the
    caches ``spec_sec.py`` sizes for 118; and the slope of :data:`PREV_STEEP`, on every
    twin.  Each twin goes beside the build under its setting, and the compiled model must
    agree with modelx everywhere: by default the female point issued at 40's twin under
    each setting, and with ``JPLIB_SEC_FULL=1`` every twin of each, and every committed
    row under each, the future row reading the prevalence before issue at 38.
    """
    build = sec_build(SEC)
    committed = _committed()
    found = []
    for n, (case, refs, edits, points) in enumerate(PREVALENCE_SETTINGS):
        twins = [_label(committed, "twin", p, 0)
                 for p in (points if SEC_FULL else points[:1])]
        folder = _compiled_case(build, tmp_path / f"setting{n}", committed.loc[twins],
                                edits=edits)
        found += [f"{case}: {line}" for line in compiled_mismatches(
            build, folder, refs=refs, also=_ltc_c4_also)]
        shutil.rmtree(folder.parent)
    if SEC_FULL:
        for n, (case, refs, edits, _) in enumerate(PREVALENCE_SETTINGS):
            found += [f"{case}, every committed row: {line}"
                      for line in _chunked_mismatches(build, tmp_path / f"rows{n}",
                                                      committed, refs=refs, edits=edits)]
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_prevalence_answers_past_the_frame_as_modelx_does(sec_build,
                                                                      tmp_path):
    """Compiled, ``prev_rate``, ``prev_slope`` and ``prev_grade`` answer past the frame
    with modelx's numbers, E's and ``LTC_JP_S``'s
    (:func:`test_the_prevalence_answers_past_the_frame_as_s_does`).

    C4's full sweep asks every cell of ``t`` in the frame and the month after it, and no
    further; past it, the cells of the logistic answer in modelx, with no table of ages to
    run past, and so they must compiled, inside the ``t`` cache.  On the twin of the female
    point issued at 55, at ``t = 780``, attained age 120, a year past the frame's month
    after (:data:`PAST_THE_FRAME`), each is asked in a child of the compiled model, cold,
    ``prev_grade`` at every grade the grade table holds, and each must be modelx's,
    bit for bit where :func:`jp_sec_support.exact_here`.
    """
    build = sec_build(SEC)
    s_point, month, _ = PAST_THE_FRAME
    committed = _committed()
    folder = _compiled_case(build, tmp_path / "past",
                            committed.loc[[_label(committed, "twin", s_point, 0)]])
    model = mx.read_model(folder, name=_name("past_frame"))
    try:
        calls = _past_the_frame_calls(list(model.Data.grade_shares().index))
        p = projection(model, point_keys(model)[0])
        assert month > p.proj_len() + 1
        want = [p.cells[cell](*args) for cell, args in calls]
    finally:
        _release_all(model)
        model.close()
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {}, "calls": {0: calls}})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    found = [f"{cell}{args}: compiled {have}, modelx {value!r}"
             for (cell, args), have, value in zip(calls, got["values"][0], want,
                                                  strict=True)
             if have[0] != "ok" or not _as_modelx(have[1], value)]
    assert not found, found


# The committed rows whose loops over the annuity cohorts show their edges, as (row_kind, S
# point, source_mth): the anchor cell with its window full, 108 cohorts, the oldest
# terminating at t = 0 and the newest at t = 107; the simplified-underwriting point at 60,
# its window of 48 full, the first terminating at t = 0; and the anchor cell at 12, twelve
# cohorts, the oldest terminating at t = 96.  And the row that reads the lapse table past
# its last year, the point without the limb issued at 45, its frame to policy year 72.
LOOP_ROWS = (("derived", 1, 108), ("derived", 7, 60), ("derived", 1, 12))
PAST_THE_LAPSE_TABLE = ("twin", 4, 0)


@pytest.mark.cython
def test_the_compiled_loops_and_readers_hold_at_their_edges(sec_build, tmp_path):
    """C4 where a compiled loop or reader's edges show, each edge asserted in modelx first
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).

    * The loops over the annuity cohorts, ``ann_count``'s, ``pols_term_frac``'s and
      ``check_ann_ledger_resid``'s, on the rows of :data:`LOOP_ROWS`: the oldest cohort of
      a full window, ``z = 12 (n_A - 1)``, 108, terminating whole at ``t = 0``, and the
      newest, ``z = 1``, at ``t = 107``, the first cohort to enter after the valuation date
      terminating at ``t = 108`` in its place; a window of 48 full; and a window of twelve
      of 108, nothing terminating a month before its oldest.
    * The lapse table's reader at its last year, 21, and past it, on the point issued at 45,
      whose frame reads policy years to 72, each past 21 at year 21's rate
      (:data:`PAST_THE_LAPSE_TABLE`).
    * The claims' total, ``claims(t, ALL)``, where one kind alone pays, on the twins of
      the rider's point with the other two limbs' amounts at 0 (:data:`ALONE`), and where
      all three do, on the rider's point's twin.

    The rows go beside the build in one case, and the compiled model must agree with
    modelx at every argument modelx caches, each loop's every iteration and the total in
    every month among them, the kinds of the total asked by the model's also.
    """
    build = sec_build(SEC)
    committed = _committed()
    labels = [_label(committed, *row) for row in (*LOOP_ROWS, PAST_THE_LAPSE_TABLE,
                                                  ("twin", ALONE_POINT, 0))]
    twin = committed.loc[[labels[-1]]]
    alone = []
    for label, (_, changes) in _alone_rows().items():
        row = twin.assign(**changes)
        row.index = pd.Index([label], name="point_id")
        row["source_policy_id"] = row["policy_id"]
        alone.append(row)
    rows = pd.concat([committed.loc[labels], *alone])
    folder = _compiled_case(build, tmp_path / "edges", rows)
    model = mx.read_model(folder, name=_name("edges"))
    try:
        full, waiting, part, past = (_point(model, label) for label in labels[:4])
        assert _window(full) == 108 and full.ann_coh_init(1) > 0.0
        assert full.pols_term_frac(0) == full.ann_coh_init(108) > 0.0
        assert full.pols_term_frac(107) == full.ann_coh_init(1) * _surv(full, 0, 107)
        assert full.pols_term_frac(108) == full.pols_entry_n_frac(0) * _surv(full, 0, 108)
        assert _window(waiting) == 48
        assert waiting.pols_term_frac(0) == waiting.ann_coh_init(48) > 0.0
        assert _window(part) == 12 and part.pols_term_frac(95) == 0.0
        assert part.pols_term_frac(96) == part.ann_coh_init(12) * _surv(part, 0, 96) > 0.0
        last = model.Data.lapse_last_year()
        years = {past.policy_year(t) for t in range(past.proj_len())}
        assert last == 21 and {last, last + 1} <= years and max(years) == 72, sorted(years)
        rates = {past.policy_year(t): past.lapse_rate(t) for t in range(past.proj_len())}
        assert {rates[y] for y in years if y >= last} == {rates[last]}, rates
        assert rates[last] > 0.0, rates
        limbs = [_code(full, limb) for limb in ("LUMP", "ANNUITY", "DEMENTIA")]
        paying = {}
        for label in (labels[-1], *_alone_rows()):
            p = _point(model, label)
            paying[label] = {tuple(p.claims(t, code) != 0.0 for code in limbs)
                             for t in range(p.proj_len())}
        assert (True, True, True) in paying[labels[-1]], paying[labels[-1]]
        for label, alone_limb in zip(_alone_rows(), ((True, False, False),
                                                     (False, True, False),
                                                     (False, False, True))):
            assert alone_limb in paying[label], (label, paying[label])
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_ltc_c4_also)
    assert not found, _mismatch_lines(found)


def _two_d_caches():
    """``{cell: (outer, width)}``: each cell of ``Projection`` whose parameters
    ``spec_sec.py`` sizes in two dimensions, the cells read from the space's own formulas,
    so that a 2-D cache added later is held with the others."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    formulas = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    caches = {}
    for node in ast.parse(formulas).body:
        if isinstance(node, ast.FunctionDef):
            params = tuple(arg.arg for arg in node.args.args)
            if len(params) > 1 and isinstance(sizes.get(params), tuple):
                caches[node.name] = sizes[params]
    return caches


_TWO_D = r"^  \w+(?: \w+)* ({name})\[(\d+)\]\[(\d+)\];$"


def _unpickled_through(source):
    """What the generated C ``source`` declares and its unpickle function,
    ``__pyx_unpickle__c_Projection__set_state``, does, as three dicts: each 2-D C-array
    member of the compiled ``Projection``'s struct, a cache's values or flags, by its
    declared shape, ``{member: (outer, width)}``; each member the function reads back
    through a 2-D temporary, by the length and the inner width the converter is called
    with, ``{member: (outer, width, temporary)}``; and each 2-D temporary of the function
    by its declared shape, ``{temporary: (outer, width)}``."""
    struct = re.search(r"\nstruct __pyx_obj_\w+__c_Projection \{\n(.*?)\n\};\n", source,
                       re.S)
    match = re.search(r"\nstatic PyObject \*__pyx_f_\w+___pyx_unpickle__c_Projection__set_"
                      r"state\(struct \w+ \*__pyx_v___pyx_result, PyObject \*\w+\) \{\n"
                      r"(.*?)\n\}\n", source, re.S)
    assert struct and match, "no Projection struct or unpickle function in the generated C"
    members = {name: (int(outer), int(width)) for name, outer, width in re.findall(
        _TWO_D.format(name=r"_(?:v|has)_\w+"), struct.group(1), re.M)}
    body = match.group(1)
    declared = {name: (int(outer), int(width)) for name, outer, width in re.findall(
        _TWO_D.format(name=r"__pyx_t_\d+"), body, re.M)}
    read, pending = {}, None
    for line in body.splitlines():
        call = re.search(r"__Pyx_carray_from_py_\w+?___5b_(\d+)_5d_\(\w+, (__pyx_t_\d+), "
                         r"(\d+)\)", line)
        if call:
            pending = (int(call.group(3)), int(call.group(1)), call.group(2))
            continue
        copy = re.search(r"memcpy\(&\(__pyx_v___pyx_result->(\w+)\[0\]\), (__pyx_t_\d+), ",
                         line)
        if copy and pending and copy.group(2) == pending[2]:
            read[copy.group(1)], pending = pending, None
    return members, read, declared


def _unpickle_faults(source, caches):
    """Where the generated C ``source`` reads a 2-D cache back other than through a
    temporary of its own shape as a point is unpickled, a line each
    (:func:`_unpickled_through`): every 2-D member of the compiled ``Projection``, and the
    values and flags of each cache of ``caches``, ``{cell: (outer, width)}``, at that
    shape, must be read through a temporary declared with the member's own outer size and
    inner width, by a converter of that width called with that length, and no temporary
    may serve two shapes."""
    members, read, declared = _unpickled_through(source)
    found, temporaries = [], {}
    for cell, shape in caches.items():
        for member in (f"_v_{cell}", f"_has_{cell}"):
            if members.get(member) != shape:
                found.append(f"{member}: declared {members.get(member)}, where "
                             f"spec_sec.py sizes {cell} {shape}")
    for member, shape in sorted(members.items()):
        if member not in read:
            found.append(f"{member}: read back through no 2-D temporary")
            continue
        length, inner, temporary = read[member]
        temporaries.setdefault(shape, set()).add(temporary)
        if (length, inner) != shape or declared.get(temporary) != shape:
            found.append(f"{member}, a {shape[0]} by {shape[1]} cache: read with a "
                         f"converter of width {inner} and length {length} through "
                         f"{temporary}, declared {declared.get(temporary)}")
    found += [f"{a} and {b} share a temporary" for a, ta in temporaries.items()
              for b, tb in temporaries.items() if a < b and ta & tb]
    return found


@pytest.mark.cython
def test_each_2d_cache_is_unpickled_through_a_temporary_of_its_shape(sec_build):
    """As a compiled point is unpickled, each 2-D cache is read back through a temporary
    of its own shape (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*, its review).

    Cython's unpickle code reads each C-array cache back through a temporary, with a
    converter named by the inner type, and pools its temporaries by C type, its C-array
    types comparing equal on the outer size and the element type, the inner size not
    compared: so the caches of one outer size share a temporary of the first one's shape
    for their values, and another for their flags (``spec_sec.py``).  That is why the
    counts' cache of the timings and the claims' cache of the kinds, both 1,070 months
    long, take one inner width, the kinds' 5, and why the care-state survival's, 109
    wide, is 1,071 long, an outer size no other cache has (§6.8, *C*).  Were two widths of
    one outer size apart, a cache would be read into a temporary of another's shape: gcc
    and clang refuse the build under ``-Werror=incompatible-pointer-types``, which the
    library's ``build_sec_cy.py`` passes on Linux and macOS, and the spec test holds the
    sizes, but MSVC, on the ``cython_jp`` job's Windows legs, only warns, and the build
    would write past the narrower array.  So this reads the generated C, which Cython
    writes alike for every compiler: in ``__pyx_unpickle__c_Projection__set_state``, every
    2-D member of the compiled ``Projection``'s struct, values and flags, the caches
    ``spec_sec.py`` sizes in two dimensions among them, at its sizes
    (:func:`_two_d_caches`), is read through a 2-D temporary declared with the member's own
    shape, by a converter of that width called with that length
    (:func:`_unpickle_faults`), and no temporary serves two shapes, so that a 2-D cache
    added later is held too.  A layout this cannot read fails here, rather than passing
    unread.
    """
    build = sec_build(SEC)
    caches = _two_d_caches()
    assert caches == {"pols_if_at": (1070, 5), "care_surv": (1071, 109),
                      "claims": (1070, 5)}, caches
    source = (build.package / "_mx_classes.c").read_text(encoding="utf-8", errors="replace")
    found = _unpickle_faults(source, caches)
    assert not found, found


_C_MEMBER = re.compile(r"__pyx_v_self->(\w+)")
_C_NAME = re.compile(r"__pyx_n_u_(\w+)")
_C_ARITHMETIC = re.compile(
    r"\b((?:__Pyx_)?PyNumber_\w+|__Pyx_Py(?:Float|Int)_\w+?(?:CObj|ObjC))\(")


def _python_in_formulas(source, modules, admitted, reporting):
    """Where the generated C ``source`` runs Python in a ``Projection`` formula outside
    ``reporting`` that C3 does not look for, a line each; and the module functions each
    formula looks up, ``{cell: {"math.exp", ...}}``.

    A formula reads a module Reference of ``Projection``, ``modules`` ``{name: module}``,
    as the Space's member, ``__pyx_v_self->math``, and looks its function up by the
    function's interned name, ``__pyx_n_u_exp``: each function so looked up must be one
    the registry's ``"python_calls"``, ``admitted`` ``{cell: ("math.exp", ...)}``, admits
    in that cell, and a formula that reads a module must look one up.  And no formula may
    compute on a Python object, by ``PyNumber_Add`` or a helper of Cython's mixing a Python
    number with a C one, ``__Pyx_PyFloat_AddCObj``: an admitted call's result is a C double
    at once, as ``float(...)`` makes it.
    """
    found, looked_up = [], {}
    for match in _C_FORMULA.finditer(source):
        cell, body = match.group(1), match.group(2)
        if cell in reporting:
            continue
        for module in sorted(set(_C_MEMBER.findall(body)) & set(modules)):
            names = {f"{module}.{name}" for name in _C_NAME.findall(body)
                     if callable(getattr(modules[module], name, None))}
            looked_up.setdefault(cell, set()).update(names)
            unadmitted = sorted(names - set(admitted.get(cell, ())))
            if unadmitted or not names:
                found.append(f"Projection.{cell} reads the module {module} and calls "
                             f"{', '.join(unadmitted) or 'no function of it'}, which its "
                             f"python_calls do not admit")
        computed = sorted(set(_C_ARITHMETIC.findall(body)))
        if computed:
            found.append(f"Projection.{cell} computes on a Python object: "
                         f"{', '.join(computed)}")
    return found, looked_up


@pytest.mark.cython
def test_the_compiled_projection_calls_python_in_prev_rate_alone(sec_build):
    """Compiled, ``prev_rate`` alone calls Python, ``math.exp``, and only as its
    ``float(...)``, as the registry's ``"python_calls"`` admits it (R16).

    C5 holds the formulas' source to the admission (``_admitted_call``); C3, which reads
    the generated C, faults a Python builtin a cell calls and a Python object a cell keeps
    as a local, but not a module's function, which a formula reaches through the Space's
    member and calls by name, its locals C doubles all the same (USLIB-SEC-PLAN.md §7.8,
    *C3 on module calls*, deferred).  Nor the call's result taken unconverted: ``1.0 +
    math.exp(...)`` adds in Python, through temporaries C3 does not read.  So this reads
    the generated C (:func:`_python_in_formulas`): outside the reporting cells, the
    formulas that read a module Reference of ``Projection`` and the functions they look
    up on it are exactly what the registry admits, ``math.exp`` in ``prev_rate``, and no
    formula computes on a Python object.  A layout this cannot read fails here, rather
    than passing unread, since ``prev_rate``'s call must be found.
    """
    build = sec_build(SEC)
    model = mx.read_model(model_path(SEC), name=_name("calls"))
    try:
        proj = model.Projection
        reporting = reporting_cells(SEC, proj)
        modules = {name: value for name, value in proj.refs.items()
                   if isinstance(value, types.ModuleType) and not name.startswith("_")}
    finally:
        _release_all(model)
        model.close()
    admitted = meta(SEC)["python_calls"]
    assert admitted == {"prev_rate": ("math.exp",)}, admitted
    assert sorted(modules) == ["math", "pd"], sorted(modules)
    source = (build.package / "_mx_classes.c").read_text(encoding="utf-8", errors="replace")
    found, looked_up = _python_in_formulas(source, modules, admitted, reporting)
    assert not found, found
    assert looked_up == {cell: set(names) for cell, names in admitted.items()}, looked_up


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the six files by absolute path.  A refusal names a file by its Reference, so the
# child's names the path, and the test writes each path as the file's name (_named), as
# modelx, reading the files by name, writes it.  Each point's ItemSpace, 2.3 MB of caches
# compiled, is deleted once its calls are made, and collected 25 at a time, as
# run_sec.py --block releases its points, and each case's model once its case is done:
# the every-state cases ask several thousand points on the full grid, which, held, filled
# 12 GB at M14.
REFUSALS_CHILD = '''\
import gc, pickle, sys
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
    values, released = [], 0
    for n, (idx, cell, args) in enumerate(calls):
        values.append(did(lambda: getattr(model.Projection[idx], cell)(*args)))
        if n + 1 == len(calls) or calls[n + 1][0] != idx:
            try:
                del model.Projection[idx]
            except Exception:
                pass
            released += 1
            if released % 25 == 0:
                gc.collect()
    read = [did(lambda: getattr(model.Data, name)()) for name in data]
    results.append((values, read))
    del model
    gc.collect()
with open(result_path, "wb") as f:
    pickle.dump(results, f)
'''


def _run_cases(root, package, jobs, tmp_path, timeout=1800):
    """Run ``jobs``, each ``(files, refs, calls, data)``, in one child of
    :data:`REFUSALS_CHILD` on the compiled ``package`` beside ``root``: what each did,
    ``[(values, read), ...]``."""
    job, result = tmp_path / "cases.pickle", tmp_path / "results.pickle"
    job.write_bytes(pickle.dumps(jobs))
    child = tmp_path / "refusals_child.py"
    child.write_text(REFUSALS_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(root), package,
                           str(job), str(result)],
                          capture_output=True, text=True, timeout=timeout)
    assert done.returncode == 0, done.stderr[-4000:]
    return pickle.loads(result.read_bytes())


# The files a case holds its own copy of, by the Data Reference that names each.
CASE_FILES = {"model_point_file": TABLE, "ann_cohorts_file": COHORTS,
              "mort_table_file": MORT, "lapse_table_file": LAPSE,
              "prevalence_file": PREV, "grade_share_file": GRADES}


def _named(outcome, files):
    """A compiled outcome with each of a case's ``files``, ``{Reference: absolute path}``,
    written as the file's name in its message, as modelx's ``Data`` names it."""
    if outcome[0] != "raised":
        return outcome
    text = outcome[1]
    for path in files.values():
        text = text.replace(path, pathlib.Path(path).name)
    return ("raised", text)


# The int References the compiled model holds as C long long s, and so the values of them
# the refusal test cannot set compiled: a bound is truncated as it is set, 40.5 to 40, and a
# NaN or an infinity cannot be set at all, which raises as it is set.  The Projection and
# Data docstrings and model-sec.md say to set each whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.
INT_REFERENCES = ("issue_age_min", "issue_age_max", "omega_age_max", "instalments_min",
                  "instalments_max", "sub65_age", "dementia_wait_mths",
                  "Data.future_horizon_mth")


def _held_compiled(refs):
    """Whether the compiled model holds every Reference of ``refs`` as set: a value of an
    int Reference (:data:`INT_REFERENCES`) that is a whole, finite number."""
    return all(ref not in INT_REFERENCES
               or (isinstance(value, (int, float)) and math.isfinite(value)
                   and value == int(value))
               for ref, value in refs.items())


# Timings no cell takes, inside the caches spec_sec.py sizes, which pols_if_at refuses by
# its own formula, ValueError("invalid timing"), in both engines, as (call, arguments), on
# the anchor cell's twin: the timing 4, inside the width the kinds' 5 gives every cache of
# t and a code, in the first month and in the cache's last.  Every kind inside its cache is
# a code claims takes.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (1069, 4))]

# Projection's idx past the extract's last row, 23, and -1, beside the last row, 22, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(23, "point_id", ()), (23, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (22, "point_id", ()),
             (22, "proj_len", ()), (22, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (the committed point, call, arguments, what modelx does): a month either side of
# the t cache, on the anchor cell's twin, and the month past the count's; a timing and a
# kind past their codes; a z either side of its cache, on the anchor cell in force at 108;
# the care-state survival's k either side of its cache, its t either side of its own, and a
# k above t, whose product runs back past the cache's first month, on the anchor cell's
# twin; and the month before the valuation date's cash flow residual, on the anchor cell in
# force and on its twin, issued at the valuation date.  modelx answers a month outside cover
# with zero, a z outside the window with zero, without a read, and a survival of no months,
# or of months before issue, with 1; it refuses a code it does not take; and before the
# valuation date it computes the residual of a point in force as of any month on its policy
# clock, 0.
COMPILED_ONLY = [
    (1, "net_cf", (1070,), ("ok", 0.0)), (1, "net_cf", (-1,), ("ok", 0.0)),
    (1, "pols_if_at", (1070, 0), ("ok", 0.0)),
    (1, "pols_if_at", (0, 5), ("raised", "ValueError: invalid timing")),
    (1, "claims", (0, 5), ("raised", "ValueError: invalid kind")),
    (10, "ann_coh_init", (-1,), ("ok", 0.0)), (10, "ann_coh_init", (109,), ("ok", 0.0)),
    (1, "care_surv", (0, -1), ("ok", 1.0)), (1, "care_surv", (0, 109), ("ok", 1.0)),
    (1, "care_surv", (-1, 0), ("ok", 1.0)), (1, "care_surv", (1071, 0), ("ok", 1.0)),
    (1, "care_surv", (0, 1), ("ok", 1.0)),
    (10, "check_net_cf_resid", (-1,), ("ok", 0.0)),
    (1, "check_net_cf_resid", (-1,), ("ok", 0.0)),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    annuity cohorts, the edits of the assumption tables, the References, [(position, cell,
    arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    and its cohorts with it, so that a refusal naming a point by ``idx + 1`` names
    another; a case that edits the committed table or cohorts edits them first, by their
    own labels, and is then relabelled.  A position, not a label, since a table ``Data``
    refuses has no keys to give: each is the row's place in the table written,
    ``Projection``'s ``idx``, which the test indexes ``Projection`` by in modelx too.  A
    case that sets an int Reference to a value the compiled model cannot hold as set is
    left out (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def lines(edit=None):
        cohorts = _committed_cohorts()
        cohorts = edit(cohorts) if edit is not None else cohorts
        return _relabel_cohorts(cohorts) if "point_id" in cohorts.columns else cohorts

    def at(point):
        return list(committed.index).index(point)

    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), lines(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in COHORTS_MALFORMED:
        cases.append((case, extract(), lines(edit), None, {}, [(at(9), "result_cf", ())],
                      ("ann_cohorts",)))
    cases.append(("shares summing past 1 by twice the tolerance",
                  extract(_moved_state(10, 2e-10)), lines(), None, {},
                  [(at(10), "result_cf", ())], ("model_point_table",)))
    for case, edit, cohorts_edit, point, _ in COHORT_COUNTS:
        calls = [(at(point), "ann_coh_init", (1,)), (at(point), "ann_coh_init", (5,)),
                 (at(point), "ann_count", (0,)),
                 *[(at(point), cell, ()) for cell in ("result_cf", "proj_len")]]
        cases.append((case, extract(edit), lines(cohorts_edit), None, {}, calls, ()))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, extract(), lines(), {file: edit}, {},
                      [(at(1), "result_cf", ())], (cell,)))
    for case, edit, refs, edits, point, _, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), lines(), edits or None, refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")],
                          ()))
    for case, edit, point, outcome in NESTED:
        if outcome != "edge":
            cases.append((case, extract(edit), lines(), None, {},
                          [(at(point), "result_cf", ())], ()))
    waiting = _label(committed, "derived", 6, 7)
    for wait in (7, 7.0):
        cases.append((f"the rider's ledger inside a wait of {wait!r}", extract(), lines(),
                      None, {"dementia_wait_mths": wait},
                      [(at(waiting), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, refs, reads, outcome, _ in DOMAINS:
        if outcome == "refused" and _held_compiled(refs):
            first = {}
            if reads == "all":
                first = ({"issue_age_max": 39} if "issue_age_min" in refs
                         else {"issue_age_min": 80})
            cases.append((case, extract(), lines(), None, {**refs, **first},
                          [(at(p), "result_cf", ()) for p in _reading(committed, reads)],
                          ()))
    for case, refs, params, s_point, cell, args in OVERFLOWS:
        twin = at(_label(committed, "twin", s_point, 0))
        edits = _prevalence_edits(params) if params else None
        cases.append((case, extract(), lines(), edits, refs,
                      [(twin, cell, args), (twin, "result_cf", ())], ()))
    for tol in (math.nan, math.inf, -math.inf):
        cases.append((f"state_sum_tol at {tol}", extract(), lines(), None,
                      {"Data.state_sum_tol": tol}, [(at(10), "result_cf", ())],
                      ("model_point_table", "ann_cohorts")))
    future = at(_label(committed, "future", 7, -13))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), lines(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(future, "result_cf", ())], ("model_point_table",)))
    moved = _label(committed, "derived", 1, 672)
    cases.append(("past its cover", extract(_set("duration_mth", [moved], 684)), lines(),
                  None, {}, [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())],
                  ()))
    youngest = at(_label(committed, "twin", 7, 0))
    cases.append(("a read below the mortality table", extract(), lines(),
                  {MORT: _dropped(lambda t: t["age"] < 41)}, {},
                  [(youngest, "mort_rate_base", (0,)), (youngest, "result_cf", ())], ()))
    s_point, changes, _, month = ZERO_DIVISOR
    divides = at(_label(committed, "twin", s_point, 0))
    grade = changes["grade_waiver"]
    cases.append(("the incidence dividing by zero",
                  extract(_set("grade_waiver", [committed.index[divides]], grade)),
                  lines(), _zero_divisor_edits(), {},
                  [(divides, "inc_rate_w", (month,)), (divides, "inc_rate", (month, grade)),
                   (divides, "inc_rate_w_mth", (month,)), (divides, "result_cf", ())], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            table = edit(committed)
            cohorts = _committed_cohorts()
            cases.append((case, table, cohorts[cohorts["point_id"].isin(table.index)],
                          None, {}, [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a timing no cell takes, inside the caches", extract(), lines(), None,
                  {}, [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    return cases


def _unheld(value):
    """What the compiled model does as an int Reference is set to ``value``, NaN or an
    infinity: the error Python's ``int()`` of it raises."""
    if math.isnan(value):
        return ("raised", "ValueError: cannot convert float NaN to integer")
    return ("raised", "OverflowError: cannot convert float infinity to integer")


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each bound written with a fraction, from
# NOT_ISSUED, the age below 65 and the rider's wait written with one, from DOMAINS, and the
# horizon written with one, from HORIZONS, held truncated toward 0, 12.5 as 12 and -0.5 as
# 0, which modelx refuses as not whole; and each not finite, from NONFINITE_DOMAINS and
# HORIZONS, which modelx refuses by name, raising as it is set.  The refusal test holds it
# to every value of an int Reference its cases leave out, and to no other.
UNHELD = [("issue_age_min", 40.5, ("ok", 40)), ("issue_age_max", 79.5, ("ok", 79)),
          ("omega_age_max", 118.5, ("ok", 118)), ("instalments_min", 2.5, ("ok", 2)),
          ("instalments_max", 10.5, ("ok", 10)), ("sub65_age", 64.5, ("ok", 64)),
          ("dementia_wait_mths", 6.5, ("ok", 6)),
          ("Data.future_horizon_mth", 12.5, ("ok", 12)),
          ("Data.future_horizon_mth", -0.5, ("ok", 0)),
          *[(ref, value, _unheld(value)) for ref in INT_REFERENCES
            for value in (math.nan, math.inf, -math.inf)]]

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
    (:func:`_refusal_cases`), on an extract labelled otherwise than by position: every
    case of :data:`MALFORMED` and :data:`COHORTS_MALFORMED`, refused by a projection and by
    the ``Data`` reader that checks the file, the shares summing past
    ``Data.state_sum_tol`` among them; every case of :data:`COHORT_COUNTS`, by the reader
    ``ann_coh_init`` at a cohort the companion holds and at one it lacks, ``ann_count(0)``,
    which opens on the cohorts, ``result_cf`` and ``proj_len``; every case of
    :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks the table, so
    that a compiled ``Data`` cell refuses each value its modelx cell refuses; every case of
    :data:`NOT_ISSUED` the compiled model can hold, by ``result_cf`` and ``proj_len``,
    each bound written as a float among them; each opening ledger past the one it nests in
    by more than half its check (:data:`NESTED`); the rider's ledger inside a wait of 7,
    written as an int and as a float; every Reference of :data:`DOMAINS` outside its
    domain that the compiled model can hold, by the frame on every point that reads it,
    with ``issue_age_min`` at 80 where every point reads it, so that it is refused first,
    the bounds not finite held by :data:`UNHELD` instead; each overflow of
    :data:`OVERFLOWS`, by the cell that meets it and the report: the power past the
    largest float, where the cell calls Python's own power where C's gives an infinity, so
    that it raises the platform's ``OverflowError`` as modelx does, where it would carry an
    infinity on, and the prevalence logistic's exponent past it, where ``prev_rate``'s
    ``math.exp``, Python's own in both engines, raises its own; ``Data``'s
    ``state_sum_tol`` not finite, and ``future_horizon_mth`` below the future point and
    below 0 (:data:`HORIZONS`), by a projection and by the ``Data`` cell that reads each, a
    ``Data`` Reference set as a ``Projection`` one is; a point past its cover; a read
    below the mortality table, by its reader, ``mort_rate_base``, and the report; the
    incidence dividing by zero (:data:`ZERO_DIVISOR`); a label the vectors cannot hold, by
    ``Data.point_id`` (:data:`NOT_HELD`); and the timings of :data:`CODES_IN_CACHE`,
    inside the caches, which ``pols_if_at`` refuses by its own formula.

    And the calls that are the compiled model's alone to refuse (:data:`COMPILED_ONLY`): a
    month past the ``t`` cache either side, a timing and a kind past their codes, a ``z``
    past its cache either side, the care-state survival's ``k`` and ``t`` past theirs and a
    ``k`` above ``t``, and the cash flow residual's month before the valuation date, each
    raising ``IndexError`` compiled, beside what modelx does.  And ``Projection``'s ``idx``
    at the table's edges (:data:`IDX_EDGES`): one past the last row raises ``IndexError`` in
    both engines, compared by its type, the words being each engine's own, and ``-1`` is the
    last row in both, its every outcome the last row's and modelx's, which a build without
    bounds checks, or without Python's negative indices, would part from.  And the bounds
    and the horizon of :data:`UNHELD`, set as the compiled model cannot hold them, which it
    truncates or refuses as they are set, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the six files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    committed = _committed()
    extract = committed.rename(index=dict(zip(committed.index, EXTRACT_LABELS)))
    lines = _relabel_cohorts(_committed_cohorts())
    position = {point: list(committed.index).index(point) for point in committed.index}
    cases.append(("compiled only", extract, lines, None, {},
                  [(position[point], cell, args) for point, cell, args, _ in COMPILED_ONLY],
                  ()))
    cases.append((IDX_CASE, extract, lines, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, cohorts, edits, refs, calls, data) in enumerate(cases):
        folder = temp_inputs(root / f"case{i:03d}", model_path(SEC), model_points=table,
                             model_point_file=TABLE,
                             edits={**(edits or {}), COHORTS: cohorts})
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
    got = _run_cases(root / "base", build.package.name, jobs, tmp_path)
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
                if idx == 23:
                    for engine, did in (("modelx", modelx_did), ("compiled", compiled_did)):
                        if (did[0], str(did[1]).split(":")[0]) != ("raised", "IndexError"):
                            found.append(f"{where}: {engine} {did}, not IndexError")
                elif compiled_did != modelx_did:
                    found.append(f"{where}: compiled {compiled_did}, modelx {modelx_did}")
                continue
            if case == "compiled only":
                *_, does = next(only)
                if modelx_did != does:
                    found.append(f"{where}: modelx {modelx_did}, not {does}")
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
        if idx == -1 and outcomes != edges[22, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[22, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    left_out = {case for case, _, refs, *_ in NOT_ISSUED if not _held_compiled(refs)}
    left_out |= {case for case, refs, *_ in DOMAINS if not _held_compiled(refs)}
    bounds = ("issue_age_min", "issue_age_max", "omega_age_max", "instalments_min",
              "instalments_max")
    assert left_out == {
        *(f"{ref} at {fraction}"
          for ref, fraction in zip(bounds, (40.5, 79.5, 118.5, 2.5, 10.5))),
        "sub65_age at a fraction", "dementia_wait_mths at a fraction",
        *(f"{ref} at {case}" for ref in (*bounds, "sub65_age", "dementia_wait_mths")
          for case in ("NaN", "infinity", "minus infinity"))}, left_out
    unheld = {(ref, repr(value))
              for refs in (*(refs for _, _, refs, *_ in NOT_ISSUED),
                           *(refs for _, refs, *_ in DOMAINS),
                           *({"Data.future_horizon_mth": horizon}
                             for horizon, kind in HORIZONS if kind is not None))
              for ref, value in refs.items() if not _held_compiled({ref: value})}
    assert unheld == {(ref, repr(value)) for ref, value, _ in UNHELD}, unheld
    done = subprocess.run([sys.executable, "-P", "-c", UNHELD_CHILD, str(root / "base"),
                           build.package.name,
                           pickle.dumps([(ref, value) for ref, value, _ in UNHELD]).hex()],
                          capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-4000:]
    held = pickle.loads(bytes.fromhex(done.stdout.split()[-1]))
    assert held == [does for *_, does in UNHELD], held


def _every_state_cases(root):
    """Every state of ``LTC_JP_S``'s the every-state tests restate, each table of them a
    case, as (case, the model folder, the References set, the rows' count, whether
    modelx's ``Data`` refuses the table).

    S as shipped, its eight points restated at the months :func:`_every_state_months`
    gives, by default the edges of its windows and with ``JPLIB_SEC_FULL=1`` every month,
    in one table beside their twins, read; and each point at the month after its
    care-state cap, in another, refused (:func:`_states`, as
    :meth:`TestTheSplice.test_every_state_s_reaches_is_accepted_in_force` restates them).
    And each set of :data:`DEFECT_SETS`, its S point restated at the months of
    :func:`_defect_months`, every month on the full grid, each run of months
    :data:`ASIDE_REFUSED` names in a table of its own, refused, and the rest, beside the
    twin, in another, read, as
    :func:`test_every_state_of_s_past_its_first_defect_is_read_or_refused_by_name`
    restates them.  The generator reads each set's states from S once, each table holding
    the twins and its own rows, with their annuity cohorts; each S is closed, its points
    released, before the cases are returned.
    """
    sets = {"shipped": (_s_table(), list(S_POINTS), {})}
    sets.update({tag: (_s_table().loc[[p]].assign(**changes), [p], refs)
                 for tag, (p, changes, refs) in DEFECT_SETS.items()})
    cases = []
    for tag, (s_table, points, refs) in sets.items():
        s = mx.read_model(temp_inputs(root / f"s_{tag}", model_path(TWIN),
                                      model_points=s_table),
                          name=_name(f"every_s_{tag}"))
        try:
            for ref, value in refs.items():
                setattr(s.Projection, ref, value)
            if tag == "shipped":
                reached, aside = _states(s, points)
                parts = [("read", reached, False), ("aside", aside, True)]
            else:
                p = projection(s, _key(s, points[0]))
                runs = ASIDE_REFUSED[tag]
                edges = [m for m in (PAST_LUMP.get(tag), PAST_COUNT.get(tag))
                         if m is not None]
                months = _defect_months(p.proj_len(), runs, edges)
                del p
                taken, parts = set(), []
                for number, (_, (first, last), _) in enumerate(runs):
                    run = [m for m in months if first <= m <= last]
                    taken |= set(run)
                    parts.append((f"refused {number}", [(points[0], m) for m in run], True))
                parts.append(("read", [(points[0], m) for m in months if m not in taken],
                              False))
            spec = dataclasses.replace(
                SPEC, derived=tuple(state for _, states, _ in parts for state in states),
                future=(), derived_refs={})
            table, companions = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
            gc.collect()
        policy = {p: s_table.at[p, "policy_id"] for p in points}
        twins = table[(table["row_kind"] == "twin")
                      & table["source_policy_id"].isin(policy.values())]
        derived = table[table["row_kind"] == "derived"]
        restated = list(zip(derived["source_policy_id"], derived["source_mth"]))
        cohorts = companions[COHORTS]
        for name, states, refused in parts:
            wanted = {(policy[p], m) for p, m in states}
            rows = pd.concat([twins, derived[[key in wanted for key in restated]]])
            assert len(rows) == len(twins) + len(wanted), (tag, name)
            held = cohorts[cohorts["point_id"].isin(rows["point_id"])]
            folder = _sec_inputs(root / f"{tag}_{name.replace(' ', '_')}", rows,
                                 held.reset_index(drop=True))
            cases.append((f"{tag}, {name}", folder, refs, len(rows), refused))
    return cases


@pytest.mark.cython
def test_the_compiled_model_reads_and_refuses_every_state_modelx_does(sec_build, tmp_path):
    """Compiled, the model reads every state of ``LTC_JP_S``'s that modelx reads, and
    refuses the rest with modelx's message, and nothing more (JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M13*).

    ``Data`` holds what S holds in every state it reaches, and each share's range, and the
    every-state tests hold modelx to it: each state of S's is read in force, or, where S's
    first defect leaves no state of lives, refused by name.  A compiled ``Data`` or frame
    that refused one state more, or one fewer, or in other words, would part from modelx
    on the states no other comparison reaches, so each table of :func:`_every_state_cases`
    goes beside the build, S as shipped and each set of :data:`DEFECT_SETS`, its rows read
    and its rows refused each in a table of its own, under the set's References; and each
    row's frame, ``proj_len()``, which reads the table and its annuity cohorts first and
    then holds the row to the contract, must be modelx's in the compiled model, the same
    number of months, or the same refusal, word for word, in every row: by default at the
    edges of each set's windows and runs, and with ``JPLIB_SEC_FULL=1`` at every month of
    every frame.  The compiled model runs every table in one child
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name.
    """
    build = sec_build(SEC)
    root = tmp_path / "states"
    cases = _every_state_cases(root / "inputs")
    assert {case.split(",")[0] for case, *_ in cases} == {"shipped", *DEFECT_SETS}
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for case, folder, refs, count, _ in cases:
        calls = [(i, "proj_len", ()) for i in range(count)]
        model = mx.read_model(folder, name=_name("states"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            wants.append([_did(lambda: model.Projection[idx].cells[cell](*args))
                          for idx, cell, args in calls])
        finally:
            _release_all(model)
            model.close()
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        jobs.append((files, refs, calls, ()))
    got = _run_cases(root / "base", build.package.name, jobs, tmp_path)
    found, read, refused = [], 0, 0
    for (case, _, _, _, refusing), (files, *_), want, (have, _) in zip(
            cases, jobs, wants, got, strict=True):
        have = [_named(did, files) for did in have]
        kinds = {did[0] for did in want}
        if kinds != ({"raised"} if refusing else {"ok"}):
            found.append(f"{case}: modelx did {sorted(kinds)}")
        for idx, (modelx_did, compiled_did) in enumerate(zip(want, have, strict=True)):
            if compiled_did != modelx_did:
                found.append(f"{case}: row {idx}: compiled {compiled_did}, modelx "
                             f"{modelx_did}")
        read += 0 if refusing else len(want)
        refused += len(want) if refusing else 0
    assert not found, "\n".join(found[:40])
    assert read and refused, (read, refused)


@pytest.mark.cython
def test_no_compiled_check_passes_a_residual_that_is_not_a_number(sec_build, tmp_path):
    """Compiled, a residual NaN reaches its check, and the frame refuses the input first,
    as in modelx (:func:`test_no_check_passes_a_residual_that_is_not_a_number`).

    With ``mort_be_factor`` NaN, set on the base ``Projection`` before any ItemSpace is
    made, the anchor cell's twin's active share is NaN from ``t = 1`` in the compiled model
    as in modelx, the mortality cap's ``min`` keeping the NaN; and each of the four
    residuals, reading the count in force, which asks ``proj_len()`` for the frame, and
    each of the four compiled checks, a ``bint``, is refused the Reference with modelx's
    words, before it compares one.

    And each input of :data:`NAN_INPUTS`, a NaN and an infinite expense inflation, which
    the frame accepts: on the twin of S's anchor cell the inflation factor is E's in the
    last month before the valuation date's first anniversary and in that month, 1 and
    then NaN or an infinity, Python's power of the base, in the compiled model as in
    modelx; each residual is NaN in the months modelx's is, the cash flow statement's
    alone in some month; and each compiled check is modelx's bool, the cash flow
    statement's False and every other True.
    """
    build = sec_build(SEC)
    folder = _compiled_case(build, tmp_path / "nan")
    model = mx.read_model(folder, name=_name("nan_compiled"))
    try:
        model.Projection.mort_be_factor = math.nan
        key = _row_key(model, "twin", 1, 0)
        p = projection(model, key)
        calls = ([("pols_act_frac", (1,))] + [(resid, (1,)) for _, resid in CHECKS]
                 + [(check, ()) for check, _ in CHECKS])
        want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
    finally:
        _release_all(model)
        model.close()
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {"mort_be_factor": math.nan}, "calls": {key: calls}})
    assert got["exit"] == 0, got["stderr"]
    refusal = ("raised", "ValueError: point_id 1: mort_be_factor must be a finite number, "
                         "0 or more, not nan")
    for (cell, args), modelx_did, compiled_did in zip(calls, want, got["values"][key],
                                                      strict=True):
        if cell == "pols_act_frac":
            assert modelx_did[0] == compiled_did[0] == "ok", (cell, compiled_did)
            assert math.isnan(modelx_did[1]) and math.isnan(compiled_did[1]), cell
        else:
            assert compiled_did == modelx_did == refusal, (cell, compiled_did, modelx_did)
    for case, refs, s_point, failing in NAN_INPUTS:
        model = mx.read_model(folder, name=_name("nan_input_compiled"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            rate = refs["inflation_rate"]
            key = _row_key(model, "twin", s_point, 0)
            p = projection(model, key)
            calls = ([("inflation_factor", (t,)) for t in (11, 12)]
                     + [(resid, args) for check, resid in CHECKS
                        for args in _check_args(p, check)]
                     + [(check, ()) for check, _ in CHECKS])
            want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
        finally:
            _release_all(model)
            model.close()
        got = run_compiled(folder.parent, build.package.name,
                           {"refs": refs, "calls": {key: calls}})
        assert got["exit"] == 0, got["stderr"]
        nan = dict.fromkeys((resid for _, resid in CHECKS), False)
        for (cell, args), modelx_did, compiled_did in zip(calls, want, got["values"][key],
                                                          strict=True):
            assert modelx_did[0] == compiled_did[0] == "ok", (case, cell, args, modelx_did,
                                                              compiled_did)
            m, c = modelx_did[1], compiled_did[1]
            if cell == "inflation_factor":
                e = (1.0 + rate) ** (args[0] // 12)
                assert repr(c) == repr(m) == repr(e), (case, args, m, c, e)
            elif cell in nan:
                assert math.isnan(c) == math.isnan(m), (case, cell, args, m, c)
                nan[cell] = nan[cell] or math.isnan(c)
            else:
                assert type(c) is bool and c == m == (cell not in failing), (case, cell, m,
                                                                            c)
        assert [check for check, resid in CHECKS if nan[resid]] == list(failing), (case,
                                                                                   nan)


# Where the NaN build of nan_build makes each residual NaN, by the formula
# test_a_check_fails_a_residual_that_is_not_a_number puts in its place, as an expression of
# the cell's month: the first month of a check's range, the frame's last, and the closing
# state of the frame's last month, the last index the nesting's check reads.  And the index
# each is NaN at on a point.
NAN_WHERE = {_nan_at_the_first_month: "t == 0",
             _nan_in_the_last_month: "t == proj_len() - 1",
             _nan_at_the_closing_state: "t == proj_len()"}
NAN_INDEX = {_nan_at_the_first_month: lambda p: 0,
             _nan_in_the_last_month: lambda p: p.proj_len() - 1,
             _nan_at_the_closing_state: lambda p: p.proj_len()}


def _nan_ends(check):
    """The two formulas that make ``check``'s residual NaN at either end of its range."""
    if check == "check_nesting":
        return (_nan_at_the_first_month, _nan_at_the_closing_state)
    return (_nan_at_the_first_month, _nan_in_the_last_month)


# The cells the NaN build feeds a NaN through, each at a place of its own, from 1: the
# count's share NAN_BOUNDS sets NaN in month 4, and the rider's ledger and the lump-sum
# share it sets NaN in month 3, and each check's residual at either end of its range, as
# (cell, where, as an expression of its month).
NAN_FEEDS = (("pols_if_frac", "t == 4"), ("care_dem_frac", "t == 3"),
             ("care_l_frac", "t == 3"),
             *((resid, formula) for check, resid in CHECKS for formula in _nan_ends(check)))


@pytest.fixture(scope="module")
def nan_build(tmp_path_factory):
    """``LTC_JP_SEC`` compiled with a switch that sends a NaN through one cell of
    :data:`NAN_FEEDS`, in a copy of the product directory of its own: the compiled form of
    :func:`test_a_nan_that_reaches_a_bound_stays_nan`'s and
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`'s models.

    The copy is the product directory's, its sample and spec among them, outside the
    tree, with an int Reference of ``Projection``'s, ``nan_feed``, 0, and at the head of
    each cell of :data:`NAN_FEEDS` a branch that returns NaN where ``nan_feed`` is the
    cell's place there, from 1, in the month its feed names, a residual's at the end of
    its check's range the formula names (:data:`NAN_WHERE`); built by the library's
    ``build_sec_cy.py`` in place.  The sample runs at ``nan_feed`` 0, so no branch is
    taken where the cells are typed, and each returns the float its cell returns.  The
    session's own build is the committed model's and is left as it is.  Returns the copy's
    directory and its package, or skips, as every compile test does, where nothing can
    compile.
    """
    tool = require_cython()
    root = tmp_path_factory.mktemp("nan_build")
    product = root / "products" / "nursing_care"
    shutil.copytree(model_path(SEC).parent, product,
                    ignore=shutil.ignore_patterns("__pycache__", "*_nomx*", "build", "*.so",
                                                  "setup.py"))
    source = product / SEC / "Projection" / "__init__.py"
    text = source.read_text(encoding="utf-8")
    cells = {node.name: node for node in ast.parse(text).body
             if isinstance(node, ast.FunctionDef)}
    branches = {}
    for place, (cell, where) in enumerate(NAN_FEEDS, start=1):
        where = where if isinstance(where, str) else NAN_WHERE[where]
        body = cells[cell].body
        first = body[1] if isinstance(body[0], ast.Expr) else body[0]
        branches.setdefault(first.lineno - 1, []).append(
            f"    if nan_feed == {place} and {where}:\n        return float(\"nan\")\n")
    lines = text.splitlines(keepends=True)
    for line in sorted(branches, reverse=True):
        lines[line:line] = branches[line]
    text = "".join(lines)
    assert text.count("\nidx = 0\n") == 1
    source.write_text(text.replace("\nidx = 0\n", "\nidx = 0\n\nnan_feed = 0\n"),
                      encoding="utf-8")
    package = tool.build(product, model=SEC)
    return product, package


def _fed_compiled(product, package, rows, tmp_path):
    """What the NaN build of :func:`nan_build` gives ``rows`` that is not as each row
    expects, or, compiled, not what modelx computes on the same copy: each row ``(case,
    the feed's place, the References set, the S point whose twin is read, the calls)``, a
    call ``(cell, arguments or a formula of NAN_INDEX, expect)``, ``expect`` None for the
    float NaN or False for the bool.  The compiled calls run in one child
    (:data:`REFUSALS_CHILD`), on a fresh instance of the compiled model a row, its
    References set first; the lines found, in the rows' order.
    """
    committed = _committed()
    position = {p: list(committed.index).index(_label(committed, "twin", p, 0))
                for p in S_POINTS}
    models, jobs, asked, found = [], [], [], []
    try:
        for case, feed, refs, s_point, calls in rows:
            model = mx.read_model(product / SEC, name=_name("nan_build"))
            models.append(model)
            model.Projection.nan_feed = feed
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            p = projection(model, position[s_point])
            these = []
            for name, args, expect in calls:
                args = ((NAN_INDEX[args](p),) if callable(args)
                        else tuple(_code(p, a) if isinstance(a, str) else a for a in args))
                these.append((name, args, expect, _did(lambda: p.cells[name](*args))))
            asked.append((case, these))
            jobs.append(({}, {"nan_feed": feed, **refs},
                         [(position[s_point], name, args) for name, args, *_ in these], ()))
        got = _run_cases(product, package.name, jobs, tmp_path)
        for (case, these), (have, _) in zip(asked, got, strict=True):
            for (name, args, expect, modelx_did), compiled_did in zip(these, have,
                                                                    strict=True):
                where = f"{case}: {name}{args}"
                for engine, (kind, value) in (("modelx", modelx_did),
                                              ("compiled", compiled_did)):
                    if kind != "ok":
                        found.append(f"{where}: {engine} raised {value}")
                    elif expect is False:
                        if value is not False:
                            found.append(f"{where}: {engine} {value!r}, not False")
                    elif not (type(value) is float and math.isnan(value)):
                        found.append(f"{where}: {engine} {value!r}, not NaN")
    finally:
        for model in models:
            _release_all(model)
            model.close()
    return found


@pytest.mark.cython
def test_a_nan_sent_to_a_compiled_bound_or_residual_stays_nan(nan_build, tmp_path):
    """Compiled, a NaN that reaches a bound stays NaN, and a check fails a residual NaN at
    either end of its range, as in modelx
    (:func:`test_a_nan_that_reaches_a_bound_stays_nan`,
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`).

    ``min`` and ``max`` keep their first argument unless a later one compares past it, and
    no comparison with NaN holds, so each bound, written second, keeps a NaN that reaches
    it: the two mortality caps and the entry rate's cap; and the loading's ``max``, the
    rider's ``min`` and the nesting residual's ``min``, ``LTC_JP_S``'s operands, keep the
    NaN where the value is not a number (:data:`NAN_BOUNDS`).  Compiled, each is a C
    comparison of two doubles, which must keep Python's order: a ``fmin`` or a bound first
    would turn the NaN into the bound.  The References that feed a NaN run on a fresh
    instance with the Reference NaN, set before any ItemSpace is made; and no input the
    model accepts sends a NaN into the count's share, the rider's ledger or the lump-sum
    share, nor makes a residual NaN at one index, so the build of :func:`nan_build` feeds
    the count's share NaN in month 4, the rider's ledger and the lump-sum share in month 3,
    and each residual NaN at either end of its check's range (:data:`NAN_FEEDS`), all in
    one child (:func:`_fed_compiled`): every call of each row of :data:`NAN_BOUNDS` must
    give the float NaN, and each check of :data:`CHECKS` must be the bool False with its
    residual NaN at the first and at the last index of its range, the nesting's the
    closing state of the frame's last month, on the twin of S's anchor cell, so that a
    compiled loop a month short, or late, fails; and each in modelx on the same copy at
    the same feed alike.
    """
    product, package = nan_build
    feeds = {feed: place for place, feed in enumerate(NAN_FEEDS, start=1)}
    rows = []
    for bound, ref, s_point, calls, put in NAN_BOUNDS:
        (feed,) = [feeds[(name, f"t == {month}")] for name, month in put] or [0]
        rows.append((bound, feed, {} if ref is None else {ref: math.nan}, s_point,
                     [(name, args, None) for name, args in calls]))
    rows += [(f"{check}, its residual NaN where {NAN_WHERE[formula]}",
              feeds[(resid, formula)], {}, 1, [(resid, formula, None), (check, (), False)])
             for check, resid in CHECKS for formula in _nan_ends(check)]
    assert len(rows) == len(NAN_BOUNDS) + 2 * len(CHECKS)
    found = _fed_compiled(product, package, rows, tmp_path)
    assert not found, "\n".join(found[:40])


# The cold calls the stack test makes compiled, in a thread whose stack is reserved at each
# of these sizes in KiB, and then on the main thread.  1 MiB is the size asserted; the
# others bracket what the calls need, and the test reports the smallest that ran.
STACK_KIB = (128, 192, 256, 288, 320, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300

# The readers of the annuity cohorts beside the chains, each called cold in the last month
# on a row of its own, as (cell, its timing or None): the instalments falling due and the
# cohort taking its last, whose loops reach back over the window, 108 months at ten
# instalments, through the care-state survival's chain.
COHORT_READERS = (("ann_count", None), ("pols_term_frac", None))


def _every_shape_rows():
    """The contract's longest cover, and each chain head and cohorts' reader on a row of
    its own.

    The rows of :func:`_longest_rows`: the female point issued at 40, ten instalments, every
    module on, now and 120 months on, 948 and 1,068 months, each copied once for each of
    :data:`CHAIN_HEADS` and :data:`COHORT_READERS` under a label of its own, so that each
    runs cold on an ItemSpace of its own: the count's chain through the active and waived
    shares, the lump-sum and annuity ledgers, the rider's ledger, the cohort's share and
    the lapse ratio beside it, and ``net_cf`` over them; and the cohorts' readers.
    Returns ``(rows, heads)``, each head ``(label, cell, its timing or None, the row's
    proj_len(), its t_entry())``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry in frames:
        for cell, timing in (*CHAIN_HEADS, *COHORT_READERS):
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, months, entry))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7, K15).

    On the rows of :func:`_every_shape_rows`: the contract's longest cover, 948 months,
    the female point issued at 40 to her terminal age, ten instalments, every module on,
    issued now and 120 months on, its frame 1,068 months, the longest ``proj_len()`` admits
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).  Each
    chain head of :data:`CHAIN_HEADS`, cold in the last month, on a row of its own, runs
    its chain one cell a month from the end of the frame back to ``t_entry()``, as many
    cells deep and at most :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:class:`TestTheColdChains`); and each reader of the cohorts of
    :data:`COHORT_READERS` beside them.  The frame ends where cover ends, so the chains are
    deepest in the frame's last month.  Compiled each runs on the C stack, which the
    interpreter's recursion limit does not count.  1 MiB is the stack MSVC gives an
    executable's main thread unless the executable asks for more: a host that embeds
    Python, where python.exe itself asks for 2,000,000 bytes.  A thread whose stack is
    reserved at 1 MiB stands in for it on every platform (``jp_sec_support.run_compiled``),
    and in one each call runs cold and returns modelx's number, identically on x86-64
    (``jp_sec_support.exact_here``) and to 1e-12 elsewhere.  A stack too small kills the
    child, and the test fails naming the stack.  The thread's stack is read back too, from
    Windows or from glibc, and must be at most 1 MiB and a page: a stand-in larger than
    asked for would stand for nothing.  And the calls run again on the child's main
    thread, which is what ``run_sec.py --cython`` runs on.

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
    folder = _compiled_case(build, tmp_path / "longest", rows)
    model = mx.read_model(folder, name=_name("longest"))
    calls, want = {}, {}
    try:
        for label, cell, timing, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = (months - 1,) if timing is None else (months - 1, _code(proj, timing))
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
            _release(model, key, collect=True)
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, _ in (*CHAIN_HEADS,
                                                                    *COHORT_READERS)}
    assert {months for *_, months, _ in heads} == {948, 1068}
    job = {"refs": {}, "calls": calls}

    def child(timeout, **where):
        """The job in a child, at one stack, or what it did instead of running."""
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
# expenses(12), before inflation_rate is set to 0 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[9]
values = [p.expenses(12), early.expenses(12)]
p.inflation_rate = 0.0
values += [p.expenses(12), early.expenses(12), p[10].expenses(12)]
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
    imported.  This holds the compiled model to what they say, on ``inflation_rate``,
    which moves ``expenses(12)`` on every point on the books then: the base
    ``Projection``, the anchor cell's twin at ``idx`` 0, the anchor cell in force 108
    months, at ``idx`` 9, made before, and the anchor cell in force 240 months, at ``idx``
    10, made after, so that a modelx-cython that began to clear caches would be seen here,
    and the advice changed with it.  A compiled value meets modelx's as C4 holds it
    (:func:`_as_modelx`), and one the compiled model kept, its own value of before,
    identically.
    """
    build = sec_build(SEC)
    folder = _compiled_case(build, tmp_path / "stale")
    child = tmp_path / "stale_child.py"
    child.write_text(STALE_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(folder.parent),
                           build.package.name], capture_output=True, text=True,
                          timeout=300)
    assert done.returncode == 0, done.stderr
    base, early, base_after, early_after, late = json.loads(done.stdout.splitlines()[-1])
    model = mx.read_model(folder, name=_name("stale"))
    try:
        p = model.Projection
        before = (p.expenses(12), projection(model, 9).expenses(12))
        p.inflation_rate = 0.0
        fresh = (p.expenses(12), projection(model, 9).expenses(12),
                 projection(model, 10).expenses(12))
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
    modelx's: point 10's description, the anchor cell in force 108 months with its state
    and its annuity cohorts at the valuation date, its first twelve rows of cash flows,
    counts and ledgers; point 18's, the rider's point in force 240 months; and the block's
    lines for each point, its first twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("10",), ("18",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "10", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr


# ---------------------------------------------------------------------------
# Against LTC_JP_S as shipped (JPLIB-SEC-PLAN.md J6)


@pytest.fixture(scope="class")
def _committed_released(sec_model):
    """Release every committed point and collect as :class:`TestAgainstS` opens, before S
    is read; and again as it ends."""
    _release_all(sec_model)
    gc.collect()
    yield
    _release_all(sec_model)


@pytest.fixture
def _each_releases(sec_model):
    """Release every committed point after each test of :class:`TestAgainstS`, so that the
    next reads only its own."""
    yield
    _release_all(sec_model)


@pytest.mark.usefixtures("_committed_released", "_each_releases")
class TestAgainstS:
    """The tests that read ``LTC_JP_S`` as shipped (:func:`s_model`), after every other test
    of the module but :class:`TestHistory`.

    S is read and swept for this class, as for :class:`TestTheSplice`'s every-state test,
    and closed as the class ends, its points released first.  The committed model is swept
    by then, every test before this class having read it, so its points are released as
    the class opens (:func:`_committed_released`), and again after each of its tests
    (:func:`_each_releases`): S's sweep never stands beside the committed sweep, and each
    test here recomputes only the committed points it reads.
    """

    # ---------------------------------------------------------------------------
    # The count algebra (T4)

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the spec's
        exempt), so it is compared here, on every twin, issued at the valuation date.  Every
        column S's report has agrees, to 1e-9 with no absolute floor, frames ending
        together, the three published rates, which this model reads in cover alone, among
        them; and ``pols_new_biz`` holds the count in the issue month and 0 in every other.
        The counts and rates carry no inflation, so the shipped assumptions serve.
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

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` and ``ann_cohorts_sec.csv`` are what LTC_JP_S and
        its table generate today.

        Every row and column of both, the text cells and the seven opening-state columns
        included, and every annuity cohort of every point in force: an edit to an S row the
        table copies or derives from, or to an S formula a row's state is read from, fails
        here until ``python tools/gen_sec_points.py LTC_JP_SEC`` regenerates them, in the
        same commit.  Text and integers compare exactly, and a float by its value, to 1e-12,
        because the text the writer picks for a computed float depends on the platform's
        parser (§5).
        """
        assert set(SPEC.companions) == {COHORTS}
        assert check_generated(SEC, s_model=s_model) == []

    # ---------------------------------------------------------------------------
    # The product's own facts

    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of itself,
        so each committed row is compared with its S point frame by frame and cell by cell
        (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the fourteen derived rows from
        their months, and the row issued 13 months on from S's issue month, at the shipped
        assumptions, to 1e-9 relative with no absolute floor but on the residuals and the
        rider's ledger at its bound, every cell but those expense inflation moves
        (:func:`_continues_s`), which the inflation test holds.  S is the class's, swept
        once; each committed row is projected again, the class having released the
        committed model's points (:class:`TestAgainstS`), and released after.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found, rows = [], 0
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            month = int(table.at[point_id, "source_mth"])
            if kind == "twin":
                continue
            rows += 1
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), _point(sec_model, point_id), month)]
        assert rows == len(SPEC.derived) + len(SPEC.future) == 15
        assert not found, found[:20]

    def test_the_label_is_s_value_of_its_column_and_refuses_nothing(self, sec_model,
                                                                    s_model):
        """``policy_id()`` returns ``str()`` of its column as read, as ``LTC_JP_S``'s does,
        and refuses nothing: a label's raise is a fault (JPLIB-SEC-PLAN.md §4, *Decided at
        the review of M6*).

        On every committed point it is its column as the table holds it, text, and on each
        twin S's own label of the point it twins, which T1 compares nowhere: no cell of
        either model reads the label, so S's sweep caches it at no argument.  ``Data``
        refuses a ``policy_id`` that is not text (:data:`MALFORMED`), as ``Cancer_JP_SEC``'s
        does, since C5's label check holds a label to its column as the table holds it,
        which ``str()`` of a number or a blank is not.  So the label meets one only past
        ``Data``'s checks, which a table set as an input value reaches: the first point's id
        the number 10001, it returns ``'10001'``, and blank, ``'nan'``.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        labels = [_point(sec_model, point_id).policy_id() for point_id in table.index]
        assert labels == table["policy_id"].tolist() and {type(v) for v in labels} == {str}
        twins = table.index[table["row_kind"] == "twin"].tolist()
        s_points = [
            s_table.index[s_table["policy_id"] == table.at[p, "source_policy_id"]][0]
            for p in twins]
        assert len(twins) == len(s_table) == 8
        assert [_point(sec_model, p).policy_id() for p in twins] == [
            _point(s_model, int(s)).policy_id() for s in s_points]
        model = mx.read_model(model_path(SEC), name=_name("label"))
        try:
            table = model.Data.model_point_table().astype({"policy_id": object})
            for value, want in ((10001, "10001"), (math.nan, "nan")):
                table.iloc[0, table.columns.get_loc("policy_id")] = value
                model.Data.model_point_table[()] = table.copy()
                assert projection(model, point_keys(model)[0]).policy_id() == want, value
        finally:
            _release_all(model)
            model.close()

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance inflates from the valuation date, the one input this model moves off
        LTC_JP_S's clock (D7).

        ``inflation_factor(t)`` is ``1.01^(t // 12)`` on every point, stepping at each
        anniversary of the valuation date, so that maintenance is in valuation-date yen
        alike: on the anchor cell valued at 240, ``expenses(t)`` is ``250 x 1.01^(t // 12) x
        pols_if(t)``, where S's at its month ``240 + t`` carries twenty years more,
        ``1.01^(20 + t // 12)``, on the same count.  On the point issued 13 months on the
        first anniversary of the valuation date has passed before issue, so its maintenance
        in its issue month is ``250 x 1.01``, beside the acquisition expense, where S's at
        issue is ``250``.
        """
        base = 1.0 + INFLATION
        old, s1 = _row(sec_model, "derived", 1, 240), _point(s_model, 1)
        for t in (0, 11, 12, 100, 443):
            assert old.inflation_factor(t) == base ** (t // 12)
            assert old.expenses(t) == 250.0 * old.inflation_factor(t) * old.pols_if(t)
            assert s1.inflation_factor(240 + t) == base ** (20 + t // 12)
            assert s1.expenses(240 + t) / s1.inflation_factor(240 + t) == pytest.approx(
                old.expenses(t) / old.inflation_factor(t), rel=1e-9)
        fut, s7 = _row(sec_model, "future", 7, -13), _point(s_model, 7)
        assert fut.inflation_factor(13) == base and s7.inflation_factor(0) == 1.0
        assert fut.expenses(13) == 20000.0 + 250.0 * base * fut.pols_if(13) == 20252.5
        assert s7.expenses(0) == 20000.0 + 250.0 * s7.pols_if(0) == 20250.0

    def test_the_claims_total_is_s_sum_in_s_order(self, sec_model, s_model):
        """``claims(t, ALL)`` is ``LTC_JP_S``'s ``claims(t)``, its left-to-right sum,
        ``(LUMP + ANNUITY) + DEMENTIA``, bit for bit (JPLIB-SEC-PLAN.md §4, *Decided at the
        review of M12*).

        A float sum depends on its order, so the total is held to S's, by ``float.hex``, on
        every twin of S's new business, in every month of its frame, and to its own three
        kinds added in S's order; and the order shows: on the rider's twin, which pays all
        three in most months, in some months the three added another way part from it.  The
        representation's test holds the total on every committed point and where one limb
        alone pays (:func:`test_the_all_total_is_s_total_bit_for_bit`).
        """
        bits, apart, compared = [], [], 0
        for point in S_POINTS:
            twin, sp = _row(sec_model, "twin", point, 0), _point(s_model, point)
            total = _code(twin, "ALL")
            for t in range(twin.proj_len()):
                lump, annuity, dementia = (twin.claims(t, _code(twin, kind))
                                           for kind in ("LUMP", "ANNUITY", "DEMENTIA"))
                got, compared = twin.claims(t, total), compared + 1
                if not (got.hex() == ((lump + annuity) + dementia).hex()
                        == float(sp.claims(t)).hex()):
                    bits.append(f"point {point}, t = {t}: {got!r}, S {sp.claims(t)!r}")
                if point == ALONE_POINT and lump + (annuity + dementia) != got:
                    apart.append(t)
        assert compared and not bits, bits[:10]
        assert apart

    def test_the_care_state_survival_is_s_product_in_s_order(self, sec_model, s_model):
        """``care_surv(t, k)`` is ``LTC_JP_S``'s ``care_surv(t - k, t)``, bit for bit
        (JPLIB-SEC-PLAN.md §6.8's *C* list).

        Re-keyed by the month and the months survived (USLIB-SEC-PLAN.md R15), the survival
        keeps S's partial product, factor for factor and in its order: the survival to the
        month before, times the month's survival of the care-state mortality, times its
        survival of recovery.  The twin identity compares the two to 1e-9 relative, which a
        product taken in another order passes, so this holds every survival S's sweep
        cached on each twin by ``float.hex``; and the order shows: on the state test's twin,
        whose recovery rate is 0.05, some survivals taken with the month's two factors
        multiplied first part from S's.
        """
        bits, apart, compared = [], 0, 0
        for point in S_POINTS:
            twin, sp = _row(sec_model, "twin", point, 0), _point(s_model, point)
            rec = twin.rec_rate_mth()
            for s, t in _cached_args(sp.cells["care_surv"]):
                got, want, compared = _surv(twin, s, t), sp.care_surv(s, t), compared + 1
                if float(got).hex() != float(want).hex():
                    bits.append(f"point {point}: care_surv({s}, {t}): {got!r}, S {want!r}")
                if t > s:
                    other = _surv(twin, s, t - 1) * (
                        (1.0 - twin.mort_rate_care_mth(t - 1)) * (1.0 - rec))
                    apart += other != got
        assert compared and not bits, bits[:10]
        assert apart

    def test_the_incidence_is_the_identity_at_the_attained_age(self, sec_model, s_model):
        """The entry rates read the attained age and no column (§6.8).

        ``i_G(x)`` is the two-term identity at the attained age, from the prevalence
        logistic and its analytic derivative, with the second term's mortality at that age:
        no difference quotient and no look-back across ages, so a point in force carries no
        incidence history.  On the anchor cell valued at 240, at attained age 80 at ``t =
        0``, each grade's annual rate is the identity worked here from the three parameters
        of the logistic, bit for bit, and is S's at its month 240; and the committed table
        holds no column of prevalence or incidence.
        """
        p, s1 = _row(sec_model, "derived", 1, 240), _point(s_model, 1)
        assert p.age(0) == 80 and p.f_age(0) == 1.0
        ceil, beta, x_mid = (p.prev_param(n)
                             for n in ("prev_ceil", "prev_beta", "prev_x_mid"))
        prev = ceil / (1.0 + math.exp(-beta * (80 - x_mid)))
        slope = beta * prev * (1.0 - prev / ceil)
        assert (p.prev_rate(0), p.prev_slope(0)) == (prev, slope)
        for grade in (p.grade_waiver(), p.grade_lump(), p.grade_annuity()):
            share = p.grade_share(grade)
            held = share * prev
            want = 1.0 * (share * slope / (1.0 - held)
                          + held * (p.care_mort_mult - 1.0) * p.mort_rate(0))
            assert p.inc_rate(0, grade) == want == s1.inc_rate(240, grade), grade
        columns = list(sec_model.Data.model_point_table().columns)
        assert not [c for c in columns if "prev" in c or "inc" in c], columns

    def test_the_mortality_caps_bind_where_they_should_in_both_models(self, sec_model,
                                                                      s_model):
        """Both mortality caps are ``min(q, 1.0)`` and bind where ``LTC_JP_S``'s do (§6.8).

        The healthy rate reaches 1 at the terminal age, 116 on the male anchor cell and 118
        on the female point issued at 40, past it uncapped, ``1.25 x 1.0``; and the
        care-state rate at male age 105 and female age 111, ``2.75 q`` past 1 there: each
        cap binding in the same month in both models, at the same values a month before.
        """
        for s_point, care_cap, terminal in ((1, 540, 672), (7, 852, 936)):
            mine, theirs = _row(sec_model, "twin", s_point, 0), _point(s_model, s_point)
            assert mine.care_mort_mult * mine.mort_rate(care_cap) > 1.0
            assert mine.mort_be_factor * mine.mort_rate_base(terminal) > 1.0
            for p in (mine, theirs):
                assert p.mort_rate_care(care_cap - 1) < 1.0 == p.mort_rate_care(care_cap)
                assert p.mort_rate(terminal - 1) < 1.0 == p.mort_rate(terminal)
            for cell, t in (("mort_rate_care", care_cap - 1), ("mort_rate", terminal - 1)):
                assert mine.cells[cell](t) == theirs.cells[cell](t), (s_point, cell)

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only LTC_JP_S is.

        Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table and its
        companion.  The symbol map in it maps every cell running in force and compiling
        add, which are exactly the cells ``LTC_JP_S`` lacks, and names nothing the model
        lacks: every name
        in it is a cell or a Reference.  No row of a simple table in any docstring puts text
        between two of its columns (:func:`_table_overruns`), which would drop the table
        from the rendered page.  And no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, COHORTS):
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
        overruns = {where: rows
                    for where, rows in ((where, _table_overruns(doc))
                                        for where, doc in _docs(sec_model)) if rows}
        assert not overruns, f"table rows that run into a column gap: {overruns}"
        stale = sorted(where for where, doc in flat.items() if STALE.search(doc))
        assert not stale, f"docstrings that describe LTC_JP_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added,
        its companion's, ``ann_cohorts_sec.csv``: an edit to a table reaches both models,
        and the two can never drift apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "ann_cohorts_file": COHORTS}


# ---------------------------------------------------------------------------
# K14 -- the history a point carries


# The References the K14 tests read their history under, other than the shipped ones, so
# that a model rebuilding the history from the References it projects under fails
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*): the care-state mortality multiple
# moves every entry rate and the care states' survival, the mortality factor the healthy
# survival and the incidence identity's second term, the gate below 65 the entry rates of
# the anchor cell's first five years and the simplified-underwriting point's first
# twenty-five, the rider's share of the lump-sum entry rate its ledger, and a reference
# lapse ratio of 0.1 the loading on the selective-lapse point from its fourth year.  Each
# row of HISTORY_ROWS, as (S point, month), is read from S under them by the generator and
# projected at the shipped References, where every check closes.
HISTORY_REFS = {"care_mort_mult": 3.5, "mort_be_factor": 1.1, "f_sub65": 0.3,
                "dementia_share": 0.5, "sel_lapse_ref": 0.1}
HISTORY_ROWS = ((1, 108), (6, 240), (8, 43), (7, 60))

# The point the lapse-ratio test opens: the selective-lapse point valued at 43, attained
# age 82, its loading 0.3 from a reference lapse ratio of 0.2.
K14_ROW = (8, 43)


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """S under :data:`HISTORY_REFS`, and SEC at the shipped References on the rows the
    generator reads from it at :data:`HISTORY_ROWS`: ``(s, sec)``.

    S holds only the points of :data:`HISTORY_ROWS`, whose twins and rows the generator
    makes, so that it projects no other (J6).  Scoped to :class:`TestHistory`, which holds
    every test that reads it, so that its two models are closed as the class ends, their
    points released first (:func:`_release_all`).
    """
    points = _s_table().loc[sorted({p for p, _ in HISTORY_ROWS})]
    s = mx.read_model(temp_inputs(tmp_path_factory.mktemp("history_s"), model_path(TWIN),
                                  model_points=points),
                      name=_name("history_s"))
    try:
        for ref, value in HISTORY_REFS.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(SPEC, derived=HISTORY_ROWS, future=())
        rows, companions = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("history"), rows,
                                        companions[COHORTS]), name=_name("history"))
        try:
            yield s, sec
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


def _moved_cohort(point_id, z, to):
    """An edit of the companion that moves point ``point_id``'s cohort at ``z`` to ``to``,
    beside the cohort there, leaving 0 at ``z``: the same lives, entering the annuity grade
    ``to - z`` months earlier, so that each instalment and the last fall that much
    sooner."""
    def edit(cohorts):
        at = {k: (cohorts["point_id"] == point_id) & (cohorts["z"] == k) for k in (z, to)}
        share = float(cohorts.loc[at[z], "ann_coh_init"].iloc[0])
        moved = cohorts.copy()
        moved.loc[at[z], "ann_coh_init"] = 0.0
        moved.loc[at[to], "ann_coh_init"] += share
        return moved
    return edit


class TestHistory:
    """The opening columns a point carries, read and not recomputed (UKLIB-SEC-PLAN.md K14;
    JPLIB-SEC-PLAN.md §6.8).

    Each reads a row from S under :data:`HISTORY_REFS` and projects it at the shipped
    References, asserting each balance by value, where a model rebuilding the history from
    the shipped References would hold S's balance under them; or writes a balance S would
    not reach into a committed row, and reads it back through the projection, worked by
    hand; or reads the loops over the annuity cohorts at their edges.
    """

    def test_the_states_and_the_cohorts_are_read_from_the_model_point(self, history,
                                                                      sec_model):
        """The four shares, the rider's ledger and the annuity cohorts are history, read
        and not recomputed (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.8).

        Each row of :data:`HISTORY_ROWS`, read from S under :data:`HISTORY_REFS`, opens with
        S's active, waived, lump-sum and annuity shares there, over its count in force, the
        rider's point its rider's ledger too, and holds S's cohorts, ``z`` by ``z``: the
        lives entering the annuity grade ``z`` months before the valuation date, carried to
        it on S's care-state survival, over the count, where the shipped References give
        other balances, each read here beside the committed row's.  Each state's count in
        month 0 is S's there too, so that the chain reading each column opens on it and no
        reader rebuilds it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M7*): the
        annuity ledger's among them, which is not its cohorts' sum (S's first defect).  The
        cohorts' readers ``ann_count`` and ``pols_term_frac`` are held where a cohort is
        moved by hand, below, and ``check_ann_ledger_resid`` by its check closing here.
        Each projects at the shipped References with every check closing.
        """
        s, sec = history
        committed = _committed()
        for s_point, month in HISTORY_ROWS:
            p, sp = _row(sec, "derived", s_point, month), _point(s, s_point)
            shipped = _point(sec_model, _label(committed, "derived", s_point, month))
            count = sp.pols_if(month)
            assert p.policy_count() == pytest.approx(count, rel=1e-12)
            for state in ("pols_act", "care_w", "care_l", "care_n", "care_dem"):
                theirs = sp.cells[state](month)
                mine = p.cells[f"{state}_init"]()
                assert mine == pytest.approx(theirs / count, rel=1e-12, abs=1e-300), (
                    s_point, state)
                assert p.cells[state](0) == pytest.approx(theirs, rel=1e-12, abs=1e-300), (
                    s_point, state)
            for state in ("pols_act_init", "care_w_init", "care_l_init", "care_n_init"):
                assert p.cells[state]() != pytest.approx(shipped.cells[state](), rel=1e-6), (
                    s_point, state)
            if p.dementia_rider():
                assert p.care_dem_init() > 0.0
                assert p.care_dem_init() != pytest.approx(shipped.care_dem_init(), rel=1e-6)
            window = _window(p)
            assert window == _window(shipped) > 0
            for z in range(1, window + 1):
                want = sp.pols_entry_n(month - z) * sp.care_surv(month - z, month) / count
                assert p.ann_coh_init(z) == pytest.approx(want, rel=1e-12, abs=1e-300), (
                    s_point, z)
            assert _cohorts_at_entry(p) != pytest.approx(_cohorts_at_entry(shipped),
                                                         rel=1e-6)
            assert all(p.cells[check]() is True for check, _ in CHECKS), s_point

    def test_a_balance_written_into_a_row_is_read_back_by_the_projection(self, sec_model,
                                                                         tmp_path):
        """A balance S would not reach, written into a committed row, is what the
        projection reads, worked by hand (UKLIB-SEC-PLAN.md K14).

        * The anchor cell valued at 108, its active and waived shares written 0.5 each, as
          though half its lives were on waiver: ``pols_act(0)`` and ``care_w(0)`` are each
          half its count, the premium half the committed row's, and ``pols_act(1)`` is
          ``count x (0.5 - 0.5 i_W(0)) (1 - q_H(0)) (1 - w(0))``.
        * The rider's point valued at 240, its rider's ledger written 0.1: ``care_dem(0)``
          is a tenth of its count, and the month's first diagnoses are ``count x (l(0) -
          0.1) x`` the rider's rate.
        * The anchor cell valued at 108, its lump-sum share raised to its waived share, as
          though every life on waiver had been paid the lump sum: the month's lump sums are
          ``count x (l(0) - care_w(0)) i_L(0)``.
        * The same row's cohort at ``z = 5`` written at ``z = 10`` beside the cohort there,
          as though five months older: it is paid at ``t = 2`` with the cohort at 10, by
          ``count x share x S_C(0, 2)`` more, and nothing of it at ``t = 7``, and it takes
          its last instalment, and terminates, with that cohort at ``t = 98``, nothing
          terminating at ``t = 103``.
        """
        committed = _committed()
        anchor = _label(committed, "derived", 1, 108)
        rider = _label(committed, "derived", 6, 240)
        c, r = _point(sec_model, anchor), _point(sec_model, rider)
        shares = [c.ann_coh_init(z) for z in (5, 10)]
        model = _read_edited(tmp_path / "written",
                             _then(_set("pols_act_init", [anchor], 0.5),
                                   _set("care_w_init", [anchor], 0.5),
                                   _set("care_dem_init", [rider], 0.1)))
        try:
            p, q = _point(model, anchor), _point(model, rider)
            count = p.policy_count()
            assert (p.pols_act(0), p.care_w(0)) == (count * 0.5, count * 0.5)
            assert p.premiums(0) == p.premium_mth_pp() * count * 0.5
            assert p.pols_act(1) == pytest.approx(
                count * (0.5 - 0.5 * p.inc_rate_w_mth(0)) * (1.0 - p.mort_rate_mth(0))
                * (1.0 - p.lapse_rate_mth(0)), rel=1e-15)
            assert p.pols_act(1) != pytest.approx(c.pols_act(1), rel=1e-3)
            assert q.care_dem(0) == q.policy_count() * 0.1
            assert q.pols_entry_dem(0) == pytest.approx(
                q.policy_count() * (q.pols_if_frac(0) - 0.1) * q.dem_inc_rate_mth(0),
                rel=1e-15)
            assert q.care_dem(0) != pytest.approx(r.care_dem(0), rel=1e-3)
            assert all(x.cells[check]() is True for x in (p, q) for check, _ in CHECKS)
        finally:
            _release_all(model)
            model.close()
        model = _read_edited(tmp_path / "moved",
                             _set("care_l_init", [anchor],
                                  float(committed.at[anchor, "care_w_init"])),
                             cohorts_edit=_moved_cohort(anchor, 5, 10))
        try:
            p = _point(model, anchor)
            count = p.policy_count()
            assert p.care_l(0) == p.care_w(0)
            assert p.pols_entry_l(0) == pytest.approx(
                count * (p.pols_if_frac(0) - p.care_l_frac(0)) * p.inc_rate_l_mth(0),
                rel=1e-15)
            assert p.pols_entry_l(0) != pytest.approx(c.pols_entry_l(0), rel=1e-3)
            assert (p.ann_coh_init(5), p.ann_coh_init(10)) == pytest.approx(
                (0.0, sum(shares)), rel=1e-15)
            assert p.ann_count(2) - c.ann_count(2) == pytest.approx(
                count * shares[0] * _surv(p, 0, 2), rel=1e-9)
            assert c.ann_count(7) - p.ann_count(7) == pytest.approx(
                count * shares[0] * _surv(p, 0, 7), rel=1e-9)
            assert p.pols_term_frac(98) == pytest.approx(sum(shares) * _surv(p, 0, 98),
                                                         rel=1e-15)
            assert p.pols_term_frac(103) == 0.0 < c.pols_term_frac(103)
            assert all(p.cells[check]() is True for check, _ in CHECKS)
        finally:
            _release_all(model)
            model.close()

    def test_the_loops_over_the_cohorts_reach_their_edges(self, sec_model):
        """Each loop over the annuity cohorts runs to its edges (JPLIB-SEC-PLAN.md §4,
        *Decided at the review of M12*).

        The anchor cell valued at 108 holds its window full, 108 cohorts: the oldest, ``z
        = 108``, takes its tenth and last instalment at ``t = 0`` and terminates there,
        whole, no month of care-state survival on it; the newest, ``z = 1``, is paid at
        ``t = 11``, 23 and so on to ``t = 107``, the ``j = 9`` term of ``ann_count``, and
        terminates there; and at ``t = 108`` the first cohort to enter after the valuation
        date, ``s = 0``, terminates in its place.  No cohort is read outside ``1 .. 108``.
        The simplified-underwriting point valued at 60 holds its window full too, 48
        cohorts, its oldest terminating at ``t = 0``; and the anchor cell valued at 12
        holds twelve of its 108, the oldest of them terminating at ``t = 96``, and nothing
        terminating a month before it, where a thirteenth cohort would.
        """
        full = _row(sec_model, "derived", 1, 108)
        assert _window(full) == 108
        assert full.ann_coh_init(108) > 0.0 and full.ann_coh_init(1) > 0.0
        assert full.ann_coh_init(0) == full.ann_coh_init(109) == 0.0
        assert full.pols_term_frac(0) == full.ann_coh_init(108)
        assert full.pols_term_frac(107) == full.ann_coh_init(1) * _surv(full, 0, 107)
        assert full.pols_term_frac(108) == (full.pols_entry_n_frac(0)
                                            * _surv(full, 0, 108))
        for t in (11, 107):
            want = 0.0
            for j in range(10):
                s = t - 12 * j
                want += (full.pols_entry_n(s) * _surv(full, s, t) if s >= 0 else
                         full.pols_if_init() * full.ann_coh_init(-s)
                         * _surv(full, 0, t))
            assert full.ann_count(t) == want, t
        waiting = _row(sec_model, "derived", 7, 60)
        assert _window(waiting) == 48 and waiting.ann_coh_init(49) == 0.0
        assert waiting.pols_term_frac(0) == waiting.ann_coh_init(48) > 0.0
        part = _row(sec_model, "derived", 1, 12)
        assert _window(part) == 12 and part.ann_coh_init(13) == 0.0
        assert part.pols_term_frac(95) == 0.0
        assert part.pols_term_frac(96) == part.ann_coh_init(12) * _surv(part, 0, 96) > 0.0

    def test_the_lapse_ratio_and_the_cohort_s_share_are_read_from_the_model_point(
            self, history, sec_model, tmp_path):
        """The issued cohort's lapsed share and its active share in force are history, read
        and not recomputed (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.8).

        ``LTC_JP_S`` divides each month's lapses by its count at issue, which a point
        counted from its valuation date would read as its count then, the cohort as though
        whole, and load nothing: the selective-lapse loading on incidence reads the lapses
        of the *original* block.  So the selective-lapse point valued at 43, read from S
        under :data:`HISTORY_REFS`, opens with S's lapsed share there and the cohort's
        active share, its lapses and its count over its count at issue, where the shipped
        References give other shares; and a month on its lapsed share adds the cohort's
        share of the month's lapses.  Worked by hand on the committed row:

        * the lapsed share written 0.5, as though half the cohort had lapsed, the cohort's
          active share written 0.5 beside it so that the two sum to no more than 1, as
          ``Data`` holds them, the loading at ``t = 0`` is ``1 + 0.3 x (0.5 - 0.2) =
          1.09``, and the entry rate into the waiver grade the committed row's unloaded
          rate times 1.09; written 0.1, below the reference, it is 1;
        * the cohort's share written 1.0 and the lapsed share 0, as though the cohort were
          whole, as a point counted from its valuation date would be read, the lapsed share
          grows from 0 by the month's whole lapses of the active, ``1.0 x (1 - i_W(0)) (1 -
          q_H(0)) w(0)``.
        """
        s, sec = history
        h, sp = _row(sec, "derived", *K14_ROW), _point(s, K14_ROW[0])
        issued = sp.pols_if_init()
        assert h.lapse_cum_init() == pytest.approx(sp.lapse_cum(43) / issued, rel=1e-15)
        assert h.cohort_frac_init() == pytest.approx(sp.pols_act(43) / issued, rel=1e-12)
        step = ((1.0 - h.inc_rate_w_mth(0)) * (1.0 - h.mort_rate_mth(0))
                * h.lapse_rate_mth(0))
        assert h.lapse_cum(1) == pytest.approx(h.lapse_cum_init()
                                               + h.cohort_frac_init() * step, rel=1e-15)
        row = _label(_committed(), "derived", *K14_ROW)
        p = _point(sec_model, row)
        assert h.lapse_cum_init() != pytest.approx(p.lapse_cum_init(), rel=1e-9)
        assert h.cohort_frac_init() != pytest.approx(p.cohort_frac_init(), rel=1e-9)
        unloaded = p.inc_rate(0, p.grade_waiver()) / 12.0
        for case, (lapsed, share, factor) in enumerate(((0.5, 0.5, 1.09), (0.1, 0.5, 1.0),
                                                        (0.0, 1.0, None))):
            model = _read_edited(tmp_path / f"written{case}",
                                 _then(_set("lapse_cum_init", [row], lapsed),
                                       _set("cohort_frac_init", [row], share)))
            try:
                q = _point(model, row)
                if factor is not None:
                    assert q.sel_lapse_factor(0) == pytest.approx(factor, rel=1e-15)
                    assert q.inc_rate_w_mth(0) == pytest.approx(unloaded * factor,
                                                                rel=1e-15)
                else:
                    step = ((1.0 - q.inc_rate_w_mth(0)) * (1.0 - q.mort_rate_mth(0))
                            * q.lapse_rate_mth(0))
                    assert q.lapse_cum(1) == pytest.approx(1.0 * step, rel=1e-15)
                assert all(q.cells[check]() is True for check, _ in CHECKS)
            finally:
                _release_all(model)
                model.close()
