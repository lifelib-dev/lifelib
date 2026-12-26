"""In-force tests for Term_KR_SEC: the splice, future business, counts, regeneration.

``Term_KR_SEC`` is ``Term_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M1, after JPLIB-SEC-PLAN.md's, UKLIB-SEC-PLAN.md's and
USLIB-SEC-PLAN.md's first steps), and represented so that it compiles under modelx-cython
(milestone M2, the C step, after theirs), which left the numbers as the E step made them.
It runs on two clocks: ``t`` counts months from the valuation date, the same month for
every model point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at
the valuation date, in any month of any 보험기간 (policy term), one issued at it, or one to
be issued after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with two
columns of state beside its count, the premium of the term under way, history, and the
share whose premium is waived, and with the 부활 (reinstatement) pool by vintage in a
companion, ``lapse_pool_sec.csv``, each measured at the valuation instant.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Term_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every
golden of ``test_term_life_kr.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (KRLIB-SEC-PLAN.md §6.1): the
  first vintage, the anniversary, the first expiry out of a full pool, the ultimate lapse,
  a share waived, each 갱신 (renewal) and the months either side of it, 납입완료 (the end
  of premium payment) on the shortened-pay points, the 만기환급형's maturity, the
  acceleration's last year and the last covered month.  Every switch that ships off is on,
  and eleven variants of S's points, in a copy of S's table, add every module on the
  갱신형 anchor, on the 만기환급형, on the ``current_term`` point and on the shortened
  세만기 payer, the waiver, the pool and the acceleration at half on the shortened 년만기
  payer, the 갱신형 anchor issued at 45 with its five-year final cycle, a 세만기 to 90, a
  30-year term from 65 to attained age 94, the female 갱신형 ladder, a 만기환급형 off the
  published grid paying over 20 years of its 30, and a one-year 세만기 term from 59 to 60,
  whose one year of payment takes the lapse curve's rate at 납입완료.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the longest cover of each renewal structure; and no cell a chain
  recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, decrements,
  maturities and reinstatements, ``result_pols`` is S's report with the new business
  beside it, multiplying ``policy_count`` by 2.5 with every switch that ships off switched
  on multiplies every flow and every counted cell by 2.5 and moves no per-policy value, and
  the checks, whose tolerances scale with the lives on the books, close on a million
  policies and on a pool carried at a count of 0.
* T5, validation: each malformed row of the table or of the pool is refused as it is read,
  naming its point or its line, an age, a term or a ceiling that is not a whole number, a
  term, an expiry, a payment period or a unit of cover off the contract's menus, a 갱신형
  만기환급형 and a premium of 0 among them, and each threshold at equality; each assumption
  table, malformed or holding a value that is not a number in its range, is refused before a
  value of it is read, naming its lines, and a read beyond the mortality table is refused
  naming the point; the future horizon is a Reference that bounds future business; a point
  past its cover, one the contract does not issue, one whose pool is not exactly its lags,
  and a point under a module rate outside its domain are refused by the frame, each value
  just past a bound; each Reference that some point would read as another is refused on
  every point; the edges of the interface and of each bound are accepted; and so is every
  state ``Term_KR_S`` reaches, on each set of inputs on which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and ``lapse_pool_sec.csv``
  are what the generator makes of ``Term_KR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; the premium of the term under way read rather than
  recomputed, the renewal commission and the acceleration reading it, a scale repriced or
  a pricing rate changed at the valuation date reaching back over no month of it, and the
  elastic decline at its end dividing by it (UKLIB-SEC-PLAN.md K14); a premium at a half
  of 10 won rounded up; a 갱신 in the valuation month made at today's scale, its waiver
  reset and its commission at ``t = 0`` (D6, precised at uslib's M7); the pool measured at
  the valuation instant, a reinstatement rate changed at the valuation date reaching back
  over no month already run; a point counting no policy taking its lapses back; the waived
  share read; the premiums paid to date derived from the premium column (§6.1, *Decided*
  2); ``current_term`` ending at the cycle in force at the valuation date, or at the
  ceiling in a truncated final cycle (*Decided* 1); expense inflation on the valuation
  clock; acquisition and the initial commission on new business, renewal commission and
  the premium's end on the policy clock; the caps on mortality, on the accidental share
  and on the decline, and a NaN that reaches a bound; the values outside cover; the block;
  an in-force extract; the runner; the docstrings; the shared input tables; and what the
  default grid reaches.
* The C step's representation, in modelx: the claims total, a code of its own, is S's total
  to the last bit; the three sums S takes with ``sum``, the pool's, ``qbar`` and the
  anchor's ``qbar``, are S's bits too, written out as ``sum`` compensates from Python 3.12:
  Python 3.11's ``sum`` adds left to right, and there S's sums part from these, so their
  bits skip, naming 3.11, and the rest is held; the total is S's order written out on a row
  where the reverse parts from it, and S's infinity where the death claim passes the largest
  float; each decode is S's reading of its text, on every value a column can hold, and each
  premium anchor its own form's and sex's on a table whose four anchors differ; each padded
  array holds NaN where no file does, and its reader refuses a key outside it at both ends,
  the mortality arrays held from the table's first age; each ``Data`` vector is the int64 or
  float64 its docstring states, of the shape and from the source it states, and each code
  the value the *Codes* table states; each parameterless cell returns a Python number; the
  spec's sizes and the sample's recursion limit are what their comments derive; the runner
  rebuilds exactly when a source is newer; what the vectors cannot hold, or a cell cannot
  take, is refused; a zero divisor and a power past the largest float raise Python's own
  error; and a waiver rate past 1 moves no point without the waiver.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's extremes, where the caps bind, on a point counting no policy, on keys
  written as floats, at a premium anchor past the contract's caches, at a waiver rate past
  1, where the death claim passes the largest float and where the total's order shows, each
  with the model's ``also``, every code no swept cell reads, which a test holds to the codes
  each cell takes in modelx, row by row; the mortality arrays from the table's first age;
  the refusals, message for message, each naming its point's label on an extract; the
  deepest cold call of each chain on a 1 MiB stack; a Reference set late; and the runner.
  ``test_compiled_conventions_kr.py`` holds C3, C4 on the committed points, with the same
  ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
at every month, about 300 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases of T4's two tests over the
committed points and of the float keys' test (``GRIDS``), as in jplib's Term module: the
default run takes four points among which every counted cell is nonzero and each count
check's scaling shows (``CORE_POINTS``), or two where the test asks only how a table is read
(``KEYED_POINTS``), and the full grid the rest.  They are never dropped: one leg of the CI
matrix sets it, and ``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_term_life_kr_sec.py`` runs them alone.  Each splice row
is released once it has been read (``_release``), as ``run_sec.py --block`` releases its
points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.term_life`` reads S under its default name, and reading a model under a name in
use renames the open one.  No test writes inside the library tree: every changed input goes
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
``claims(t, None)``, its total, into ``claims(t, ALL)``.

What jplib's Term module holds that this one does not, and why: the cohort's share of the
issued cohort in force, its chain, its pool per policy issued and the pool's two columns
held to one count issued, since ``Term_KR_S`` has no selective lapsation and its pool has
one column; the half-yearly and annual premiums on the issue clock, since the contract
writes 월납 alone, which ``Data`` holds; and the living-needs bar and its refusals, since
the 선지급서비스특약 has no bar near expiry.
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
from kr_sec_support import _TERM_CODED, _term_c4_also

SEC, TWIN = "Term_KR_SEC", "Term_KR_S"
TABLE, POOL = "model_point_table_sec.csv", "lapse_pool_sec.csv"
MORT, LAPSE, PREM = "mort_table.csv", "lapse_table.csv", "prem_rate_table.csv"
CLASS = "rate_class_table.csv"
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, male 40, a 20년만기 (20-year) term paid
# 전기납 (over the whole term), 100,000,000 won (1); the same cell female (2); the 갱신형
# (renewable) anchor, ten-year cycles to the ceiling of 80, with the waiver (3); the same
# under current_term, its first cycle alone (4); 20년만기 bought 10년납 (shortened pay)
# from 30 (5); the 만기환급형 (return of premium) from female 50, at the sum-assured floor
# (6); a 세만기 (to-age) term from 65 to 80 with the acceleration (7); the youngest issue
# age and the largest cover, a 30-year term with reinstatement (8); a 세만기 term from
# female 45 to 80 bought 20년납, its acceleration at the cap (9); and the 재해사망
# (accidental death) uplift on the 건강체 (preferred) class from 55 (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# T2's months (KRLIB-SEC-PLAN.md §6.1, *Splice months*): 1, the first vintage in the pool;
# 11 to 13, the anniversary and renewal commission's start; 35 to 37, the first expiry out
# of a full pool; 48, the ultimate lapse; 64, a share waived on points 3 and 4; 118 to 121,
# the 갱신형 anchor's first 갱신: the decline at 119 reading the premium of the cycle under
# way over today's next price, today's scale, the waiver's reset and the commission at 갱신
# at 120, and point 5's 납입완료 at 120, its premium stopping and its lapse stepping to the
# post-완납 rate; 125, the pool reinstating on point 8; 130, the premium carried into
# cycle 2; 238 to 241, point 9's 납입완료, the 20-year points' last month, a maturity at
# t = 0, and the 갱신형 anchor's second 갱신; 300, 359 to 361 and 400, the later cycles and
# point 8's last month.  Then each point's own: T - 12, the acceleration's last year, whose
# twelve months of premium deducted outrun the months left (§6.1, *Decided* 6), and T - 1,
# the last covered month.  A month at or past a point's cover is left out.  T3's: issued one
# month on, which puts the policy anniversaries a month off the valuation years, and
# twelve, which puts them back on; and later, more than a year after the valuation date and
# at the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 11, 12, 13, 35, 36, 37, 48, 64, 118, 119, 120, 121, 125, 130, 238, 239,
               240, 241, 300, 359, 360, 361, 400)
END_MTHS = (12, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((3, 13), (8, 13), (11, 120), (12, 7))

# Eleven more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (§6.1, *Splice months*, its variants and the ones it still had to add):
#
# 11, S point 3, the 갱신형 anchor, with every module on: three claim kinds a month, the
#   acceleration at half the cover, exactly the cap;
# 12, S point 6, the 만기환급형, with every module on: four claim kinds at maturity, the
#   acceleration paying the whole cover under the splice's accel_full_limit;
# 13, S point 3 issued at 45: cycles from 45, 55 and 65, and a final cycle of five years;
# 14, S point 5, shortened pay, with the waiver, the pool and the acceleration: the share
#   waived zero from 납입완료, the acceleration at half the cover, below the cap;
# 15, S point 4, current_term, with every module on;
# 16, S point 9, the 세만기 20년납 payer, with the waiver, the pool and the 재해사망
#   uplift beside its acceleration at the cap;
# 17, S point 7, the 세만기 term from 65, to 90, the latest expiry the contract writes;
# 18, S point 8, the 30-year term, issued at 65: to attained age 94, the oldest the
#   contract reaches (§6.1, *Decided* 7);
# 19, S point 3 female: the female 갱신형 ladder [S7], whose first jump under the splice's
#   elasticity takes the decline below its cap, where every male jump is past it;
# 20, S point 6, the 만기환급형, issued at 45 on a 30-year term paid over 20: a cell off the
#   published grid, priced off the form's anchor row, and its premiums paid capped at
#   납입완료, 240 months of premium returned at maturity, not 360 (JPLIB-SEC-PLAN.md §4,
#   *Decided at the review of M17*: each branch of a cap is met by a test input);
# 21, S point 7, the 세만기 term with the acceleration, issued at 59 to the expiry of 60: a
#   one-year term paid 전기납, whose payment period of one year takes the lapse curve's
#   rate at 납입완료 in its only year, lapse_rate's n_p <= 1, a branch the contract reaches
#   and no other point does (§6.1, *Never reached*; M1's review, finding 12, carried to
#   the C step).
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    11: (3, {"policy_id": "KR-TL-9011", "acc_death": 1, "accel": 1, "reinstatement": 1}),
    12: (6, {"policy_id": "KR-TL-9012", "acc_death": 1, "waiver": 1, "accel": 1,
             "reinstatement": 1}),
    13: (3, {"policy_id": "KR-TL-9013", "issue_age": 45}),
    14: (5, {"policy_id": "KR-TL-9014", "waiver": 1, "accel": 1, "reinstatement": 1}),
    15: (4, {"policy_id": "KR-TL-9015", "acc_death": 1, "accel": 1, "reinstatement": 1}),
    16: (9, {"policy_id": "KR-TL-9016", "acc_death": 1, "waiver": 1, "reinstatement": 1}),
    17: (7, {"policy_id": "KR-TL-9017", "expiry_age": 90}),
    18: (8, {"policy_id": "KR-TL-9018", "issue_age": 65}),
    19: (3, {"policy_id": "KR-TL-9019", "sex": "F"}),
    20: (6, {"policy_id": "KR-TL-9020", "issue_age": 45, "term_y": 30, "pay_term_y": 20}),
    21: (7, {"policy_id": "KR-TL-9021", "issue_age": 59, "expiry_age": 60}),
}
VARIANT_MTHS = {11: (1, 12, 36, 119, 120, 121, 130, 359, 360, 468, 479),
                12: (1, 12, 36, 120, 228, 239),
                13: (1, 119, 120, 359, 360, 361, 400, 419),
                14: (1, 36, 64, 108, 119, 120, 121, 239),
                15: (1, 36, 64, 108, 119),
                16: (1, 37, 64, 228, 239, 240, 241, 419),
                17: (1, 12, 130, 288, 299),
                18: (1, 12, 120, 300, 359),
                19: (1, 119, 120, 239, 240, 359, 360, 479),
                20: (1, 12, 239, 240, 241, 348, 359),
                21: (1, 6, 11)}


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
    """The months of cover from issue of an S row: Term_KR_S's proj_len(), on its
    columns."""
    x = int(row["issue_age"])
    if row["renewal_type"] == "gaengsin":
        n, ceiling = int(row["term_y"]), 12 * (int(row["renew_ceiling"]) - x)
        if row["contract_boundary"] == "current_term":
            return min(ceiling, 12 * n)
        return ceiling
    years = int(row["term_y"]) if int(row["term_y"]) > 0 else int(row["expiry_age"]) - x
    return 12 * years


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
    ("derived", 1, 1): "the anchor cell in its second month: the first vintage",
    ("derived", 1, 12): "the first anniversary: renewal commission, lapse year 2",
    ("derived", 1, 36): "a full pool, its oldest vintage expiring at t = 0",
    ("derived", 1, 130): "the anchor cell mid-term, its premium carried, the module off",
    ("derived", 1, 239): "the anchor cell's last month: a maturity at t = 0",
    ("derived", 3, 64): "the 갱신형 anchor in its first cycle, a share waived",
    ("derived", 3, 119): "a cycle's last month: the decline over the premium carried",
    ("derived", 3, 120): "the first 갱신 at t = 0, at today's scale, the waiver reset",
    ("derived", 3, 121): "cycle 2 under way: its premium carried",
    ("derived", 4, 119): "current_term's last month, with no decline",
    ("derived", 5, 119): "a shortened payer's last paying month",
    ("derived", 5, 121): "past 납입완료: no premium, the post-완납 lapse",
    ("derived", 6, 239): "the 만기환급형's maturity at t = 0, its premiums paid derived",
    ("derived", 7, 168): "the 세만기 point from 65 in its last year, the acceleration's",
    ("derived", 8, 125): "the pool reinstating",
    ("derived", 9, 239): "the 20년납 payer's last paying month, its acceleration capped",
    ("derived", 10, 120): "the 재해사망 split mid-term",
    ("derived", 11, 120): "every module on the 갱신형 anchor renewing at t = 0",
    ("derived", 12, 228): "the 만기환급형 with every module in its last year, paid whole",
    ("derived", 13, 360): "the five-year final cycle at t = 0",
    ("derived", 14, 120): "the waiver and the pool at 납입완료, the acceleration at half",
    ("derived", 15, 64): "current_term with every module",
    ("derived", 16, 241): "every module past 납입완료 on a 세만기 term",
    ("derived", 17, 299): "the 세만기 term to 90 in its last month",
    ("derived", 18, 359): "the 30-year term from 65 in its last month, at attained age 94",
    ("derived", 19, 119): "the female 갱신형 ladder: a decline below its cap",
    ("derived", 20, 239): "a 만기환급형 off the grid, paid up a month on: its premiums capped",
    ("derived", 21, 6): "a one-year 세만기 term mid-year: the lapse curve's rate at 납입완료",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (3, 13): "the 갱신형 anchor more than a year on, no decline before issue",
    (7, 1): "a 세만기 point with the acceleration paying the whole cover",
    (11, 120): "every module on the 갱신형 anchor, issued at the horizon",
    (12, 7): "the 만기환급형 with every module",
    (15, 1): "current_term with every module, its frame from issue",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

# The current_term test's rows, as (S point of the splice's table, the ceiling of the S run
# each is restated from, its month), each read under current_term with the ceiling of 80
# (§6.1, *Decided* 1): S's 갱신형 anchor run to a ceiling of 60, which ends with its second
# cycle, at 125, 130 and 239, where the frame ends with that cycle, k0 n, short of the
# ceiling; and the anchor issued at 45 (VARIANTS[13]), run to its ceiling of 80, at 361, in
# its five-year final cycle, where the frame is capped at the ceiling, N_y.  No S row is in
# force under current_term past its first cycle, so the splice cannot hold either side, and
# test_the_core_grid_reaches_every_branch asks this test's rows for both.
CURRENT_TERM_ROWS = ((3, 60, 125), (3, 60, 130), (3, 60, 239), (13, 80, 361))

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), as jplib's Term module's
# do, so that the default run stays within KR6's five minutes: the 갱신형 anchor in its
# second cycle, a share waived, its premium carried and its pool full; the reinstatement
# point at 125, reinstating from its pool; the 세만기 20년납 payer with its acceleration,
# at issue; and the 갱신형 anchor issued 13 months on; each by what it is, among which
# every counted cell is nonzero under the splice's switches and each of the four count
# checks' residuals passes its unscaled tolerance at a million policies (CORE_POINTS, below
# the helpers).
CORE_ROWS = (("derived", 3, 130), ("derived", 8, 125), ("twin", 9, 0), ("future", 3, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Term reads on the valuation clock (D7): S inflates
# from issue and SEC from the valuation date, so at the shipped 2% the expenses of a point
# opened at d differ by 1.02^(d // 12), by design, and at 0 both factors are 1.  The clock
# itself is then asserted on its own, at the shipped rate.  There is no scenario table and
# no mortality improvement, so no input table moves with d.  The rest are switches that
# ship off, each of which hides some of the state from any comparison:
#   renewal_decline_beta, at 1, the elasticity, without which the decline never reads the
#     premium of the cycle under way, and at which it passes its cap at every male 갱신;
#   comm_new_term_rate, at 0.6, the initial rate, without which no commission falls at a
#     갱신;
#   wop_rec_rate, at 0.1, the waiver's recovery, without which the waived share only grows;
#   accel_full_limit, at 30,000,000, the contract's floor, without which the
#     acceleration's full payment is never reached (§6.1, *Never reached*).
# The identity does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "renewal_decline_beta": 1.0,
                "comm_new_term_rate": 0.6, "wop_rec_rate": 0.1,
                "accel_full_limit": 30000000.0}

# The splice's switches, for T4, at the shipped inflation.
SWITCHED_ON = {ref: value for ref, value in SPLICED_REFS.items() if ref != "inflation_rate"}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 2%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_lapse_pool_resid",
                       "check_pols_payer_resid", "check_prem_level_resid",
                       "check_net_cf_resid"})

# The decrement rates and the reads keyed by an attained age, a policy year or a cycle,
# none of which may be evaluated before issue (R1, D4).  Two cells that guard themselves
# are not among them, each held to 0 outside cover by the guard test (OUTSIDE_COVER):
# renewal_decline_rate, which check_decline_timing reads in every month of the frame, the
# months before issue among them, where it must be 0, and whose guard answers before any
# premium is read; and acc_mort_share, which the accidental claims read before the deaths
# they multiply, in Term_KR_S's order, and whose guard answers before any table rate is
# read.  A count recursion that read either before issue reads mort_rate_mth there too.
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate",
                   "lapse_rate_mth", "prem_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_decline", "pols_maturity", "pols_lapse_pool",
    "pols_reinstate", "pols_lapse_expire", "lapse_pool_init", "pols_waived", "pols_payer",
    "premiums", "claims", "claim_expenses", "expenses", "comm_new_term", "commissions",
    "net_cf", "check_pols_roll_fwd_resid", "check_lapse_pool_resid",
    "check_pols_payer_resid", "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths, lapses, declines and maturities in processing order, its reinstatements, the pool,
# the payers and the waived, then S's rates, cycle index and premium, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "pols_decline",
               "pols_maturity", "pols_reinstate", "pols_lapse_pool", "pols_payer",
               "pols_waived", "mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth",
               "renewal_decline_rate", "term_index", "prem_pp"]
OUTFLOWS = RESULT_POLS[2:6]
RATES = RESULT_POLS[10:]

# S's four timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order, and their total, ALL, S's claims(t), its kind None, a code of its own since the C
# step (M2).
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_DECLINE", "AFT_DECR")
KINDS = ("DEATH", "ACC_DEATH", "ACCEL", "MATURITY", "LAPSE", "ALL")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age, a policy year or a cycle the policy
# does not have, no waiver, no reinstatement.  The type is part of the value.  A count is a
# float in every branch and a flag a bool, because the C step types a cell by the values it
# returns (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing but
# BEF_NB and BEF_DECR, and claims at each kind and at None, its total, all 0.0.  The
# counts BEF_NB and BEF_DECR, pols_if and the pool are 0 before issue; at t = proj_len()
# the count is 0.0, every survivor having matured in the frame's last month, as
# Term_KR_S's pols_if(proj_len()) is, and the pool holds the lapses still in the window
# (the guard test asserts each side).
OUTSIDE_COVER = {
    "is_active": False, "term_index": 0, "mort_rate_base": 0.0, "acc_mort_share": 0.0,
    "lapse_rate": 0.0, "renewal_decline_rate": 0.0, "prem_rate_mth": 0.0,
    "premium_mth_pp": 0.0, "prem_pp": 0.0, "prem_payable": 0.0, "cum_prem_pp": 0.0,
    "premium_held": False, "wop_waived_frac": 0.0, "pols_waived": 0.0, "pols_payer": 0.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "pols_decline": 0.0, "pols_maturity": 0.0,
    "pols_reinstate": 0.0, "accel_available": False, "accel_share": 0.0,
    "accel_payout_pp": 0.0, "premiums": 0.0, "claim_expenses": 0.0, "expenses": 0.0,
    "comm_new_term": 0.0, "commissions": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have there.  The reads that guard themselves are held by their values in
# OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age", "mort_rate", "mort_rate_mth", "lapse_rate_mth")

# The opening state, in the table's order, and the cells running in force adds to
# Term_KR_S's, each of which the symbol map must name.
STATE = ("premium_mth_pp_init", "wop_waived_frac_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "end_mth", "pols_new_biz", *STATE, "lapse_pool_init", "premium_held",
             "premium_mth_pp_k", "prem_rate_mth_k",
             "point_id", "sex_code", "is_gaengsin", "form_code", "is_rop", "is_current_term",
             "mort_table_mean_anchor")

INFLATION = 0.02        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about a dozen cells deep, and passes under this limit.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame, and the shortest
# committed frame longer than a month is 10.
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


def _committed_pool():
    """The committed pool as the file holds it, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / POOL)


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the reinstatement point at 125, whose frame reads the mortality
# table to attained age 48, and the point issued 13 months on, whose duration_mth is below 0
# and whose cycles read the premium table four times.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[1], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, pool=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose pool is
    ``pool`` (the committed one where ``None``), other inputs changed by ``edits``, as
    :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if pool is not None:
        edits[POOL] = pool
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, pool_edit=None, edits=None):
    """Term_KR_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
    pool is ``pool_edit(_committed_pool())``."""
    pool = None if pool_edit is None else pool_edit(_committed_pool())
    folder = _sec_inputs(tmp_path, edit(_committed()), pool, edits)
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
    """Evaluate on an S point what the splice compares: the sweep, and two cells more.

    :func:`kr_sec_support.sweep` reaches ``Term_KR_S``'s ``pols_if_at(t, "BEF_DECR")``
    nowhere, since S's ``pols_if`` is a recursion of its own, and ``pols_lapse_expire``
    only through the pool's check; a cell S never evaluates is compared nowhere.  They are
    evaluated here over the frame, so the splice and the future comparison see them too.
    The timing is passed through :func:`_code`, so the same sweep serves an SEC point.
    """
    sweep(proj)
    bef_decr = _code(proj, "BEF_DECR")
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, bef_decr)
        proj.pols_lapse_expire(t)


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step gave them, ``{}`` at stage ``"E"``, and the spec's
    ``twin_arg_map``, which turns S's ``claims(t, None)`` into ``claims(t, ALL)``, ``None``
    at stage ``"E"``.  Every comparison of a row with S goes through here, so each took the
    C step's codes and map when they came (USLIB-SEC-PLAN.md §7.1, *Record -- M14*,
    *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map, **kwargs)


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the counts late in a
    long frame, under the splice's switches, fall below 1e-2.  Then the cells of
    :data:`RESIDUALS` alone, at the floor of 1e-9: their exact value is 0, and the computed
    one moves by an ulp of what it closes when an opening state comes back from the CSV one
    ulp off.  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    return found + _mismatches(s_proj, sec_proj, t_offset=month,
                               exempt=exempt | (set(s_proj.cells) - RESIDUALS))


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, ``result_cf`` and ``result_pols``, then cell by cell over
    every cell of S's but :data:`SPLICE_EXEMPT`.  The shipped 2% expense inflation runs
    from issue in S and from the valuation date here (D7), so :data:`INFLATED`'s two
    columns, and :data:`INFLATION_CELLS`, differ by design and are left out; the inflation
    test holds them.  Every other column and cell must agree, to 1e-9 relative, with no
    absolute floor but on the residuals.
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
    """Term_KR_SEC read in place, as committed, and swept once, cold; what it met.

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
    """Term_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Term_KR_S read in place, as committed, with every point swept.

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
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table and a pool of its
    own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with.  No input
    table moves with ``d``: Term's one valuation-clock input is the ``inflation_rate``
    Reference.  Each S point is swept by the first case that compares a row of it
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
    spec = dataclasses.replace(SPEC, derived=tuple(derived),
                               future=tuple(_selected(FUTURES, CORE_FUTURES)))
    table, companions = build_sec_table(spec, s)
    assert set(companions) == {POOL}
    sec_folder = _sec_inputs(root / "sec", table, companions[POOL])
    sec = mx.read_model(sec_folder, name=_name("sec_spliced"))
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
    """R1 and R2's look-ahead on one row, once it has run whole.

    The row's reports and checks are run (:func:`kr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`kr_sec_support.full_sweep`): no report of a row need read every
    state, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...],
    "ahead": [...], "raised": [...]}``: every cached call with a negative argument; every
    precedent keyed by a month before ``t_entry()`` of a call keyed by a month at or after
    it; every precedent keyed by a month beyond ``t + 1`` of a call keyed by ``t``, but
    :data:`LOOK_AHEAD`'s, which is empty; and every call the full sweep found raising.  A
    precedent is a call's as modelx's dependency graph records it.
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


def _held_premium(x):
    """Whether row ``x`` carries the premium of a term under way at the valuation date."""
    d = x.duration_mth_init()
    return d > 0 and d % (12 * x.policy_term()) != 0


def _decline_at(x, t):
    """Row ``x``'s renewal decline in month ``t``, 0 outside cover."""
    return x.renewal_decline_rate(t)


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use, a
# premium carried and a share waived, the pool both partly and wholly filled and a vintage
# of it holding lives, a 갱신 at t = 0 at today's scale and its commission, a maturity at
# t = 0 and a point past 납입완료.  Later in the frame, every branch and both sides of each
# min and max the full grid reaches: the lapse curve in payment, past it and over a
# payment period of a year or less, its rate at 납입완료 (VARIANTS[21]), the decline
# below its cap and at it, from a carried premium and from today's scale, a pool vintage
# expiring from the opening pool and one from the frame, reinstatements, a 갱신 in the
# frame and a truncated final cycle, the waiver's entrants and its share held at 0 past
# 납입완료, an accidental death, the acceleration paying the whole cover, half of it and
# its cap, and its premium deducted, a 만기환급형 maturity and its premiums paid either side
# of their cap at 납입완료, and the frame's end at a 갱신형 ceiling, at current_term and at
# a 비갱신형 expiry.  The decline passes its cap at every male 갱신 under the splice's
# elasticity of 1, 0.2 x 21,000 / 9,000 = 0.467 on the 갱신형 anchor at 119, and stays below
# it at the female ladder's first, 0.2 x 10,000 / 6,000 = 0.333 (VARIANTS[19]).
AT_VALUATION = {
    "a premium carried": lambda x: _held_premium(x) and x.premium_held(0),
    "a share waived at t = 0": lambda x: x.wop_waived_frac_init() > 0.0,
    "the pool partly filled": lambda x: 0 < x.duration_mth_init() < x.reinstate_window,
    "the pool full": lambda x: x.duration_mth_init() >= x.reinstate_window,
    "a pool vintage in force": lambda x: (
        x.duration_mth_init() > 0 and x.lapse_pool_init(1) > 0.0),
    "a 갱신 at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.renewal_type() == "gaengsin"
        and x.duration_mth_init() % (12 * x.policy_term()) == 0),
    "a commission at 갱신 at t = 0": lambda x: x.comm_new_term(0) > 0.0,
    "a maturity at t = 0": lambda x: x.pols_maturity(0) > 0.0,
    "past 납입완료 at t = 0": lambda x: x.is_active(0) and x.prem_payable(0) == 0.0,
}
IN_FRAME = {
    "the lapse curve in payment": lambda x, t: (
        x.is_active(t) and x.policy_year(t) - 1 < x.pay_term()),
    "the post-완납 lapse": lambda x, t: (
        x.is_active(t) and x.policy_year(t) - 1 >= x.pay_term()),
    "the lapse curve paying over a year or less": lambda x, t: (
        x.is_active(t) and x.policy_year(t) - 1 < x.pay_term() <= 1),
    "a decline from a carried premium": lambda x, t: (
        _decline_at(x, t) > 0.0 and x.premium_held(t)),
    "a decline from today's scale": lambda x, t: (
        _decline_at(x, t) > 0.0 and not x.premium_held(t)),
    "the decline below its cap": lambda x, t: (
        0.0 < _decline_at(x, t) < x.renewal_decline_max),
    "the decline at its cap": lambda x, t: (
        _decline_at(x, t) > 0.0 and _decline_at(x, t) == x.renewal_decline_max),
    "an expiry out of the opening pool": lambda x, t: (
        t < x.reinstate_window and x.pols_lapse_expire(t) > 0.0
        and t - x.reinstate_window < x.t_entry()),
    "an expiry out of the frame's pool": lambda x, t: (
        t - x.reinstate_window >= x.t_entry() and x.pols_lapse_expire(t) > 0.0),
    "a reinstatement": lambda x, t: x.pols_reinstate(t) > 0.0,
    "a 갱신 in the frame": lambda x, t: (
        t > 0 and x.is_active(t) and x.term_index(t) > x.term_index(t - 1) >= 1),
    "a truncated final cycle": lambda x, t: (
        x.is_active(t) and x.renewal_type() == "gaengsin"
        and x.term_len(x.term_index(t)) < x.policy_term()),
    "a waiver entrant": lambda x, t: x.waiver() and x.wop_waived_frac(t) > 0.0,
    "the waiver held at 0 past 납입완료": lambda x, t: (
        x.waiver() and x.is_active(t) and x.prem_payable(t) == 0.0),
    "an accidental death": lambda x, t: (
        x.acc_death() and x.claims(t, _code(x, "ACC_DEATH")) > 0.0),
    "the acceleration paying the whole cover": lambda x, t: (
        x.accel_available(t) and x.accel_amount() == x.sum_assured()),
    "the acceleration at half the cover": lambda x, t: (
        x.accel_available(t) and x.accel_amount() < x.sum_assured()
        and x.accel_amount() == x.accel_share_max * x.sum_assured()),
    "the acceleration at its cap": lambda x, t: (
        x.accel_available(t) and x.accel_amount() == x.accel_cap
        and x.accel_cap < x.accel_share_max * x.sum_assured()),
    "the acceleration deducting premium": lambda x, t: (
        x.accel_available(t) and x.prem_payable(t) > 0.0),
    "a 만기환급형 maturity": lambda x, t: (
        x.claims(t, _code(x, "MATURITY")) > 0.0),
    "the premiums paid below their cap": lambda x, t: (
        x.maturity_form() == "rop" and x.is_active(t)
        and x.duration_mth(t) + 1 < 12 * x.pay_term()),
    "the premiums paid capped at 납입완료": lambda x, t: (
        x.maturity_form() == "rop" and x.is_active(t)
        and x.duration_mth(t) + 1 > 12 * x.pay_term()),
    "the frame's end at a 갱신형 ceiling": lambda x, t: (
        x.contract_boundary() == "ceiling" and x.renewal_type() == "gaengsin"
        and t == x.proj_len() - 1),
    "the frame's end at current_term": lambda x, t: (
        x.contract_boundary() == "current_term" and t == x.proj_len() - 1),
    "the frame's end at a 비갱신형 expiry": lambda x, t: (
        x.renewal_type() == "bi_gaengsin" and t == x.proj_len() - 1),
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


def _every_state_months(end, term, pay):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which the pool fills and ``Data``'s
    rules for a policy not yet in force end; the months either side of the window's end,
    36, where the pool is first full; each anniversary and the month before it; each
    cycle's first month, ``term`` apart, and the months either side of it, between which
    ``Data``'s rules for a premium carried and a share waived turn; 납입완료, ``pay``, and
    the months either side of it, from which the share waived is 0; and the last 13 months
    of the frame, the acceleration's last year among them.  With ``KRLIB_SEC_FULL=1``,
    every month.  Each after the twin's month, 0, and before ``end``.
    """
    if SEC_FULL:
        return list(range(1, end))
    months = {*range(1, 14), 35, 36, 37, *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a)),
              *(m for a in range(term, end, term) for m in (a - 1, a, a + 1)),
              pay - 1, pay, pay + 1}
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        p = projection(s, key)
        end = p.proj_len()
        term = 12 * p.policy_term() if p.renewal_type() == "gaengsin" else end
        found += [(point_id, d) for d in _every_state_months(end, term, 12 * p.pay_term())]
    return found


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table, pool)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    return _sec_inputs(root, table, companions[POOL]), table, companions[POOL]


def _states_apart(a, b, pool_a, pool_b):
    """The state columns, the count's and the pool's among them, in which two tables of
    :func:`_restated` differ on the states, ``(S policy, month)``, they share, of which
    there must be some, the pools ``pool_a`` and ``pool_b`` compared lag by lag on the
    states and lags they share (:func:`_pool_by_state`)."""
    apart = set()
    for one, two, columns in ((a, b, ("policy_count", *STATE)),
                              (pool_a, pool_b, ("lapse_pool_init",))):
        both = one.index.intersection(two.index)
        assert len(both), "the two tables share no state"
        for c in columns:
            x, y = one.loc[both, c], two.loc[both, c]
            if not ((x == y) | (x.isna() & y.isna())).all():
                apart.add(c)
    return apart


def _pool_by_state(rows, pool):
    """``pool`` keyed by the state of its row in ``rows``, ``(S policy, month, lag)``."""
    keys = rows[["point_id", "source_policy_id", "source_mth"]]
    return pool.merge(keys, on="point_id").set_index(
        ["source_policy_id", "source_mth", "lag"])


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
            model.Data.lapse_pool()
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
    carry the count, and ``claims`` at each kind of :data:`KINDS`, their total ``ALL``
    among them, in every month before issue and at ``t = proj_len()``, the first month after cover,
    which the count's look-ahead reads, against :data:`OUTSIDE_COVER`; the counts carried,
    ``pols_if``, ``BEF_NB`` and ``BEF_DECR``, and the pool, 0 before issue, and the
    count 0.0 at ``t = proj_len()``, every survivor having matured, and the pool there a
    number, 0 or more.  Then whether any of :data:`IN_COVER_ONLY` was evaluated at a month
    outside cover on the way, which only a fresh ItemSpace can say.  A cell that raises is
    reported as a fault too, so the scan goes on.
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
        for name in ("pols_if", "pols_lapse_pool"):
            ask(name, (t,), 0.0)
        for timing in ("BEF_NB", "BEF_DECR"):
            ask("pols_if_at", (t, _code(p, timing)), 0.0)
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0)
                  for timing in TIMINGS if timing not in ("BEF_NB", "BEF_DECR")]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        for name, args, want in calls:
            ask(name, args, want)
    for timing in ("BEF_NB", "BEF_DECR"):
        ask("pols_if_at", (end, _code(p, timing)), 0.0)
    ask("pols_if", (end,), 0.0)
    pool = ask("pols_lapse_pool", (end,), None)
    if pool is not None and not (type(pool) is float and pool >= 0.0):
        faults.append(f"{where}: pols_lapse_pool({end}) = {pool!r}, not a number, 0 or "
                      f"more")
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
        here, and nowhere else, because on a point issued at ``t = 0`` the two clocks
        coincide and the opening state is the issue value.  For the same reason it is the
        test that catches a policy month passed as ``t`` (R1a) and a look-back that stops
        at the wrong month.  The frame comparisons read SEC row ``t`` against S row
        ``t + d`` in every column of ``result_cf`` and every column of ``result_pols`` both
        reports hold, and fail frames that end apart.  The cell comparison then evaluates
        every cell of S's but :data:`SPLICE_EXEMPT`, at every argument S cached inside its
        own frame from month ``d`` on, moved onto SEC's clock: the counts at every timing,
        the pool and its expiries, the waived share, the premium of each cycle, the premiums
        paid and the decline among them.  Each compares to 1e-9 relative with no absolute
        floor, but the residuals, which keep the floor of 1e-9 (:func:`_compare`).  An S
        cell this model lacked would fail it.

        The months 1 to 37 are the ones that see the pool read at the wrong lag: the pool
        of the frame's first 36 months holds vintages that lapsed before the valuation date.
        The row is then recorded for the rules test and released (:func:`_settle`).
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
        ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of S's
        but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame,
        moved ``k`` later.  Each compares as the splice compares, with no absolute floor but
        on the residuals (:func:`_compare`).  Before issue every column of ``result_cf``
        and ``result_pols`` is an exact zero, and the policies arrive in month ``k`` as new
        business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age, a policy year or a cycle has been
        evaluated at a month before issue.  A count recursion based at ``t == 0`` rather
        than at ``t_entry()``, or a decrement count that evaluates its rate before asking
        whether the month is in cover, still gives the right numbers.  This is the only test
        that sees the first, and the guard test sees the second too.  The pre-issue rows
        are asserted present before they are asserted zero, in both reports: a frame that
        opened at issue would have none, and its zeros would hold of nothing.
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
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it, and so does a pool vintage read without the
          opening pool's branch.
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
        assert not early, f"read before issue from the books: {early[:10]}"
        assert not ahead, f"read beyond t + 1: {ahead[:10]}"

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Term_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``KRLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table and one pool beside the twins:
        ``Data`` reads both, and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md
        §5.2, T5, precised at M10).  The splice's switches move three of the states S
        reaches: the count, through the elasticity of the decline, the pool's lives with
        it, and the waived share, through the waiver's recovery; they leave alone the
        premium of the term under way, which reads no count.  The cap's References move the
        count, to 0 once the cap binds, and the pool with it.  Expense inflation moves no
        state.  So the test runs on each set of inputs on which those states differ
        (precised at M9), and asserts which states each moves:

        * S as shipped, its ten points under its own References, the switches off, as T1
          and the committed rows read it, read here;
        * the splice's, its points and nine variants under :data:`SPLICED_REFS`, the
          switches on (``spliced``);
        * the caps', its point under :data:`CAPPED_REFS` on :data:`CAPPED`'s table, whose
          count falls to exactly 0 once the mortality cap binds, which neither other set
          reaches.

        ``Term_KR_SEC`` refuses no state ``Term_KR_S`` reaches on these inputs, so none is
        set aside.
        """
        shipped = mx.read_model(model_path(TWIN), name=_name("every_s"))
        capped = _capped_s(tmp_path / "capped")
        try:
            sets = {"shipped": (shipped, {}),
                    "spliced": (spliced[0], SPLICED_REFS),
                    "capped": (capped, CAPPED_REFS)}
            found, states, pools = {}, {}, {}
            for tag, (s, refs) in sets.items():
                reached = _states(s)
                folder, rows, pool = _restated(tmp_path / tag, s, reached)
                assert len(rows) == len(s.Data.model_point_table()) + len(reached)
                states[tag] = rows.set_index(["source_policy_id", "source_mth"])
                pools[tag] = _pool_by_state(rows, pool)
                refused = _refused_in_force(folder, refs)
                if refused:
                    found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
        finally:
            for model in (capped, shipped):
                _release_all(model)
                model.close()
        assert not found, found
        shipped_rows, splice, cap = states["shipped"], states["spliced"], states["capped"]
        apart = _states_apart(shipped_rows, splice, pools["shipped"], pools["spliced"])
        assert apart == {"policy_count", "wop_waived_frac_init", "lapse_pool_init"}, apart
        count = cap["policy_count"]
        assert (count == 0.0).any() and (count > 0.0).any()

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts carried and the pool are 0 before issue, and the
        count is 0.0 at ``t = proj_len()``, every survivor having left through the
        maturity in the frame's last month, as ``Term_KR_S``'s ``pols_if(proj_len())`` is.
        So afterwards none of :data:`IN_COVER_ONLY` may hold a value from before issue:
        ``is_active``'s docstring promises that outside cover no count evaluates a rate,
        and no table is read at an attained age, a policy year or a cycle the policy does
        not have.

        The committed table's one point issued after the valuation date is the 갱신형
        anchor, so the same scan runs on the splice's future rows, the core's or, with
        ``KRLIB_SEC_FULL=1``, all of them: a 세만기 point with the acceleration, every
        module on the 갱신형 anchor at the horizon and the 만기환급형 with every module
        among them.  Each row is made afresh first and released after.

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
        summed as ``run_sec.py --block`` sums them, are indexed 0..251 and equal S's frame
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
        assert list(block.index) == list(range(252))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both renewal
        structures and both term shapes, both sexes, both maturity forms, a 만기환급형 cell
        off the published grid, both contract boundaries, shortened pay, each module, every
        module together, the truncated final cycle and the oldest attained age; and each
        kind of valuation month: the first months, a full pool and its first expiry, an
        anniversary, a cycle's last month, its first and its second, the month before
        납입완료 and the month after it, the acceleration's last year and the last covered
        month.  And of some core future case: issued off the valuation anniversaries and on
        them, more than a year on, each renewal structure, each contract boundary, the
        waiver, the acceleration and the horizon itself.  And of some row of the
        ``current_term`` test, which the default run runs whole, each side of its frame's
        ``min``: ending with the cycle under way short of the ceiling, and capped at the
        ceiling in a truncated final cycle (:data:`CURRENT_TERM_ROWS`).

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the pool partly and wholly filled, a 갱신 and its commission at ``t = 0``, a
        maturity at ``t = 0``; and every branch and both sides of every ``min`` and ``max``
        the full grid reaches: the lapse curve either side of 납입완료, the decline below
        its cap and at it, from a carried premium and from today's scale, an expiry out of
        the opening pool and out of the frame's, a reinstatement, a 갱신 in the frame, a
        truncated cycle, the waiver's entrants and its zero past 납입완료, an accidental
        death, the acceleration whole, at half and at its cap with its premium deducted, a
        만기환급형 maturity, its premiums paid below their cap and capped at 납입완료, and
        the frame's end at each of its three kinds.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()
        published = set(pd.read_csv(model_path(TWIN).parent / PREM)[
            ["form", "sex", "issue_age", "term_y"]].itertuples(index=False, name=None))

        def at(p, column):
            return s_table.at[p, column]

        def term_months(p):
            if at(p, "renewal_type") == "gaengsin":
                return 12 * int(at(p, "term_y"))
            return COVER[p]

        def pay_months(p):
            return 12 * int(at(p, "pay_term_y")) or COVER[p]

        splices = {
            **{f"the {s} structure": (lambda k, p, d, s=s: at(p, "renewal_type") == s)
               for s in ("gaengsin", "bi_gaengsin")},
            "a 세만기 term": lambda k, p, d: int(at(p, "term_y")) == 0,
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {f} form": (lambda k, p, d, f=f: at(p, "maturity_form") == f)
               for f in ("pure", "rop")},
            "a 만기환급형 cell off the published grid": lambda k, p, d: (
                at(p, "maturity_form") == "rop"
                and ("rop", at(p, "sex"), int(at(p, "issue_age")), COVER[p] // 12)
                not in published),
            **{f"the {b} boundary": (lambda k, p, d, b=b: at(p, "contract_boundary") == b)
               for b in ("ceiling", "current_term")},
            "shortened pay": lambda k, p, d: int(at(p, "pay_term_y")) > 0,
            **{f"the {m} module": (lambda k, p, d, m=m: at(p, m) == 1)
               for m in ("acc_death", "waiver", "accel", "reinstatement")},
            "every module together": lambda k, p, d: all(
                at(p, m) == 1 for m in ("acc_death", "waiver", "accel", "reinstatement")),
            "the truncated final cycle": lambda k, p, d: (
                at(p, "renewal_type") == "gaengsin"
                and d >= COVER[p] - COVER[p] % term_months(p) > 0
                and COVER[p] % term_months(p) > 0),
            "the oldest attained age": lambda k, p, d: (
                int(at(p, "issue_age")) + COVER[p] // 12 - 1 == 94),
            "in the second month": lambda k, p, d: d == 1,
            "a full pool": lambda k, p, d: d >= 36,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "in a cycle's last month": lambda k, p, d: (
                at(p, "renewal_type") == "gaengsin" and (d + 1) % term_months(p) == 0),
            "in a 갱신 month": lambda k, p, d: (
                at(p, "renewal_type") == "gaengsin" and d % term_months(p) == 0),
            "in a cycle's second month": lambda k, p, d: (
                at(p, "renewal_type") == "gaengsin" and d % term_months(p) == 1),
            "the month before 납입완료": lambda k, p, d: (
                int(at(p, "pay_term_y")) > 0 and d == pay_months(p) - 1),
            "the month after 납입완료": lambda k, p, d: (
                int(at(p, "pay_term_y")) > 0 and d == pay_months(p) + 1),
            "in the acceleration's last year": lambda k, p, d: (
                at(p, "accel") == 1 and COVER[p] - 12 <= d < COVER[p]),
            "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
            **{f"the {s} structure": (lambda p, k, s=s: at(p, "renewal_type") == s)
               for s in ("gaengsin", "bi_gaengsin")},
            **{f"the {b} boundary": (lambda p, k, b=b: at(p, "contract_boundary") == b)
               for b in ("ceiling", "current_term")},
            "the waiver": lambda p, k: at(p, "waiver") == 1,
            "the acceleration": lambda p, k: at(p, "accel") == 1,
        }

        def current_term_frame(p, d):
            """k0 n and N_y, in years, of S point ``p`` read under current_term at ``d``
            with the ceiling of 80."""
            n = int(at(p, "term_y"))
            return (1 + d // 12 // n) * n, 80 - int(at(p, "issue_age"))

        current_term = {
            "a current_term frame short of the ceiling": lambda p, c, d: (
                current_term_frame(p, d)[0] < current_term_frame(p, d)[1]),
            "a current_term frame capped at the ceiling": lambda p, c, d: (
                current_term_frame(p, d)[0] > current_term_frame(p, d)[1]),
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [what for what, holds in futures.items()
                    if not any(holds(*case) for case in CORE_FUTURES)]
        missing += [what for what, holds in current_term.items()
                    if not any(holds(*row) for row in CURRENT_TERM_ROWS)]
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
        :func:`_term_c4_also`, a code is simply not compared.  So the cells of a code are
        read from the model, each of a month and one more parameter, a timing or a kind
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the
        splice grid this run selects, the twins, the rows restated in force and the future
        rows among them, each such cell is asked every code in the caches' one inner width,
        0 to 5, in the row's first month on the books, and the codes it takes are those it
        does not refuse, ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the
        count's five timings, whose 5, inside the width, the cell refuses, and the claims'
        five kinds and their total, ``ALL``.  :data:`CODED` must name exactly the codes
        each takes, by the model's own References, row by row.  Then
        :func:`_term_c4_also` is run on a stand-in of each of those rows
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
                    _term_c4_also(stand_in)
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
        assert SPEC.c4_also is _term_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, spliced, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the splice grid's rows, S's points and its variants as twins, restated in
        force at T2's months and issued later, every module on the 갱신형 anchor, on the
        만기환급형 and on the ``current_term`` point, a 세만기 term to 90 and a 30-year term
        to attained age 94 among them, under the splice's References, every switch that
        ships off on (:data:`SPLICED_REFS`).  The grid is the one this run's ``spliced``
        selects, the core by default and the full grid under ``KRLIB_SEC_FULL=1``, and the
        test carries no ``sec_full`` mark, since a skipped compile test fails the cython_kr
        job.  The grid's SEC table goes beside the build :data:`C4_CHUNK` rows at a time,
        each chunk with its points' rows of the pool, modelx sweeps every point fully, and
        the compiled model must agree at every argument modelx caches, identically on
        x86-64 and to 1e-12 relative elsewhere, with every raise and every ``Data`` array
        (``kr_sec_support.compiled_mismatches``).
        """
        build = sec_build(SEC)
        folder = spliced[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        pool = pd.read_csv(folder / POOL, dtype={"lapse_pool_init": str})
        found = []
        for start in range(0, len(table), C4_CHUNK):
            chunk = table.iloc[start:start + C4_CHUNK]
            rows = pool[pool["point_id"].isin(chunk.index)]
            case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk,
                                 edits={POOL: rows})
            found += [f"rows {start} on: {line}" for line in compiled_mismatches(
                build, case, refs=SPLICED_REFS, also=_term_c4_also)]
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
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow.  A backward recursion over the frame, through ``t + 1``, keeps every
      step within the look-ahead but opens a chain as long as the frame, which a compiled
      model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates and
# Data's first reads of its tables.  Measured at M1 on a model just read, at the longest
# cover of each renewal structure with every switch and module on: a cold net_cf in the
# last month runs 9 cells beyond its chain, 740 and 860 deep, the count's head 6, and the
# waived share 3 on the 세만기 point and 4 on the 갱신형 one, back to its cycle's first
# month, issued now or 120 months on; KRLIB-SEC-PLAN.md §6.1 measured 860 on its
# prototype.  Term's 16, as for uslib's, uklib's and jplib's Term (USLIB-SEC-PLAN.md D5).
# Any chain of two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest covers (product-spec.md, held by proj_len() and Data): issued at
# issue_age_min, 19, a 갱신형 term renewing to the ceiling at 80, 61 years, 732 months, or a
# 세만기 term to the latest expiry the contract writes, 90: 71 years, 852 months.
YOUNGEST, CEILING, LATEST = 19, 80, 90

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The count and
# the waived share, whose own chain runs beside the count's; and net_cf over them.  With
# every module on, every chain runs back to t_entry(), but the waived share's on a 갱신형
# point, which is based at each cycle's first month too, where the share resets [S6], and
# runs back to the first month of the cycle under way (_chain_base).
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("wop_waived_frac", None))


def _chain_base(p, cell, last):
    """The month the chain ``cell`` heads runs back to from ``last`` on ``p``:
    ``t_entry()``, or for the waived share on a 갱신형 point the first month of the cycle
    under way in ``last``, where the share resets."""
    if cell == "wop_waived_frac" and p.renewal_type() == "gaengsin":
        start = 12 * p.policy_term() * (p.term_index(last) - 1) - p.duration_mth_init()
        return max(p.t_entry(), start)
    return p.t_entry()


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
    """The two renewal structures at their longest cover, every module on, an empty pool,
    and each row's frame and ``t_entry()``.

    S point 3's twin, the 갱신형 anchor, issued at 19 renewing to 80, and S point 7's twin
    made a 세만기 term from 19 to 90, each with the 재해사망 uplift, the waiver, the
    acceleration and reinstatement switched on and issued now and 120 months on, the
    shipped ``future_horizon_mth``: frames of 732 and 972 months, whose chains stop at
    ``t_entry()``.  The shipped tables serve both: the mortality table runs from 19 to 120.
    Returns ``(rows, pool, frames)``.
    """
    committed = _committed()
    gaengsin, sai = _label(committed, "twin", 3, 0), _label(committed, "twin", 7, 0)
    top = committed.index.max()
    rows = committed.loc[[gaengsin, gaengsin, sai, sai]].assign(
        issue_age=YOUNGEST, acc_death=1, waiver=1, accel=1, reinstatement=1,
    ).set_axis([gaengsin, top + 1, sai, top + 2]).rename_axis("point_id")
    rows = _set("expiry_age", [sai, top + 2], LATEST)(rows)
    rows = _set("duration_mth", [top + 1, top + 2], -120)(rows)
    empty = _committed_pool().iloc[0:0]
    frames = ((gaengsin, 12 * (CEILING - YOUNGEST), 0),
              (top + 1, 12 * (CEILING - YOUNGEST) + 120, 120),
              (sai, 12 * (LATEST - YOUNGEST), 0),
              (top + 2, 12 * (LATEST - YOUNGEST) + 120, 120))
    return rows, empty, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``Term_KR_S``'s count chain runs four cells a month, its cold
    ``net_cf`` 3,412 deep at the longest cover (KRLIB-SEC-PLAN.md §6.1, *Measurements*).
    On a model just read, nothing is cached, so modelx's stack trace counts how deep a
    call runs, against one cell a month back to its base, ``t_entry()`` or, for the waived
    share on a 갱신형 point, its cycle's first month (:func:`_chain_base`), and
    :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last month of the
    frame, each on a read of its own, with :data:`SWITCHED_ON` set, at the longest cover of
    each renewal structure, 61 and 71 years from issue age 19, issued now and 120 months
    on, every module on (:func:`_longest_rows`), each row's frame asserted first, as
    uslib's §7.5 *Record — M5* and uklib's M1 ask.
    """
    rows, pool, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, pool)
    found = []
    for label, months, entry in frames:
        for cell, timing in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                for ref, value in SWITCHED_ON.items():
                    setattr(fresh.Projection, ref, value)
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                last = p.proj_len() - 1
                args = (last,) if timing is None else (last, _code(p, timing))
                base = _chain_base(p, cell, last)
                depth, chain = _cold_depth(p, cell, args), last - base
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to its base {base} "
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
    step*; KRLIB-SEC-PLAN.md §6.1, *Record — M1*, *Carried*).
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


# The cells the two chains recurse through, one a chain: the count and the waived share.
# Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_at", "wop_waived_frac"})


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
    through: ``proj_len()``, which every report reads first, ``lapse_pool_init``, which
    names a lag the pool lacks, and ``mort_rate_at_age`` and ``acc_mort_rate_at_age``,
    which name an age outside the table, each held once at a chain's foot.  On a model just
    read, at the longest cover of each renewal structure, issued now
    (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold in the last month,
    under modelx's stack trace, with :data:`SWITCHED_ON` set, and the cells on the stack at
    its deepest point are counted.  A cell held there twice or more is one a chain recurses
    through; none of them may format text anywhere in its formula, at a raise, in an error
    branch or into a local, nor raise other than one exception on one string constant
    (:func:`_text_faults`): the frame holds a message's code whether or not its branch
    runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the test would check less
    than it says.
    """
    rows, pool, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, pool)
    found, checked = [], set()
    for label, months, entry in frames:
        if entry != 0:
            continue
        for cell, timing in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                for ref, value in SWITCHED_ON.items():
                    setattr(fresh.Projection, ref, value)
                p = _point(fresh, label)
                last = months - 1
                args = (last,) if timing is None else (last, _code(p, timing))
                stack = _deepest_stack(p, cell, args)
                assert len(stack) > last - _chain_base(p, cell, last), (
                    label, cell, len(stack))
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


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_decrements_and_reinstatements(
        sec_model):
    """The count leaves month t by its deaths, lapses, declines and maturities, and gains
    its reinstatements.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the four outflows of month ``t`` less its
    reinstatements, to 1e-12.  The count carried into ``t = proj_len()`` is 0.0, every
    survivor of the last month having matured, as S's ``pols_if(proj_len())`` is, and so the
    step from the last row closes too.  And the count carried into the next month is
    exactly the end-of-month count, ``pols_if_at(t, "AFT_DECR")``, plus the month's
    reinstatements less its maturities, one sum in one order.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus its reinstatements and the new business of ``t + 1``, and
    row 0 opens from ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = p.pols_death(t) + p.pols_lapse(t) + p.pols_decline(t) + p.pols_maturity(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out - p.pols_reinstate(t), abs=1e-12), (
                point_id, t)
            assert (p.pols_if_at(t, aft) + p.pols_reinstate(t)) - p.pols_maturity(t) == (
                p.pols_if_at(t + 1, bef_nb)), (point_id, t)
        end = p.proj_len()
        assert p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end), point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)
                   + pols["pols_reinstate"]).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the premium falls behind the claims.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same
    per policy.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`, the
    부활 pool's lives, ``lapse_pool_init``, with it, are each read with :data:`SWITCHED_ON`
    set before either computes anything: the switches that ship off, at the splice's values,
    so that every flow is nonzero on some point, the decline reads the premium carried and
    the commission at 갱신 falls.  On every point ``result_cf`` and the counts of
    ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``kr_sec_support``'s module docstring).  ``result_pols``'s rates, cycle index
    and premium are the committed table's exactly.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the committed table's point cached,
    :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its largest magnitude on the point, where
    it crosses 0: the count at each timing, the pool's expiries and the claims of each
    kind, which no report shows, among them, and the residuals, a rounding about 0 on that
    many policies, to the residuals' floor of 1e-9.  And every cell outside
    :data:`COUNTED` (the premium of each cycle, the waived share, the premiums paid, every
    rate, both clocks, the flags) agrees bit for bit at every argument that sweep cached.
    So a flow that dropped the count, or read it as whole policies, which a table of counts
    of 1 hides from every comparison with S and a count doubled hides here, fails.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    # The pool's lives go back as the committed file writes them, text for text, so that the
    # base copy reads the very floats the committed table reads.
    pool = _committed_pool()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"]), pool.assign(
        lapse_pool_init=COUNT_FACTOR * pool["lapse_pool_init"])), name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for model in (base, scaled):
            for ref, value in SWITCHED_ON.items():
                setattr(model.Projection, ref, value)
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
                floor = 1e-9 if name in residuals else 0.0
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
    """The count checks scale their tolerances with the lives on the books, and close at
    1e6.

    A residual is rounding on that many lives, so ``check_pols_roll_fwd``,
    ``check_lapse_pool`` and ``check_pols_payer`` hold theirs to ``roll_fwd_tol``, 1e-12,
    times ``max(policy_count() + pols_lapse_pool(t_entry()), 1)``, the policies in force
    and the lapses the pool holds at the valuation instant, and ``check_net_cf`` to
    ``cash_tol``, 1e-6, times the same, where ``Term_KR_S``'s tolerances are absolute: at
    the counts the other tests use, one policy or less, the two are one.  So every
    committed point is projected from a copy where each counts a million policies, its
    pool's lives counted with them: every check closes on each, and on some point the
    largest residual of each of the four exceeds its unscaled tolerance, so the scaling is
    what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).  The premium-level check
    holds a per-policy amount, and keeps ``Term_KR_S``'s tolerance.  The default run takes
    :data:`CORE_POINTS`, and the full grid the other committed points, each set showing
    every scaling at work.
    """
    table, pool = _committed(), _committed_pool()
    per_policy = (1e6 / table["policy_count"]).reindex(pool["point_id"]).to_numpy()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e6), pool.assign(
        lapse_pool_init=pool["lapse_pool_init"] * per_policy)), name=_name("million"))
    unscaled = {"check_pols_roll_fwd_resid": 1e-12, "check_lapse_pool_resid": 1e-12,
                "check_pols_payer_resid": 1e-12, "check_net_cf_resid": 1e-6}
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e6
            for check in ("check_pols_roll_fwd", "check_lapse_pool", "check_pols_payer",
                          "check_prem_level", "check_net_cf"):
                assert getattr(p, check)() is True, (point_id, check)
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol:
                    past.add(check)
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past == set(unscaled), past


# The variant every module is on, the waiver among them, whose count-0 row the tolerance
# test reads: each residual it has then rounds on the pool's lives.  The lives are taken a
# hundred million times, where jplib's test takes a million: krlib's cash_tol, 1e-6, is a
# hundred times jplib's, and at a million lives the cash flow statement's residual, 6e-8
# at most, stays below it, so that the scale would close nothing the unscaled tolerance
# does not.
POOL_AT_0_POINT = 11
POOL_LIVES = 1e8


def test_the_count_checks_close_on_a_pool_carried_at_a_count_of_0(tmp_path):
    """The count checks' tolerances scale with the lives the pool holds, where the counts
    part (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*).

    A point counting no policy in force carries its pool, and the residuals of the count,
    the pool, the payers and the cash flows then round on the pool's lives, taken back into
    the count, where ``max(policy_count(), 1)`` is 1.  So each check's tolerance is scaled
    by the lives on the books at the valuation instant, the policies in force and the
    pool's, ``policy_count() + pols_lapse_pool(t_entry())``.  The variant of
    :data:`POOL_AT_0_POINT`, the 갱신형 anchor with every module on, is restated at S's
    month 1 as the count-0 test's row is (:func:`_counting_none`), its pool's lives
    multiplied by :data:`POOL_LIVES` and its count left at 0, and read under
    :data:`SPLICED_REFS` on that table: every check closes, and each of the four residuals
    the scale serves, the count's, the pool's, the payers' and the cash flow statement's,
    exceeds its unscaled tolerance, ``roll_fwd_tol``, 1e-12, or ``cash_tol``, 1e-6, so the
    pool's lives in each scale are what close it.
    """
    s, rows, pool = _counting_none(tmp_path / "s", POOL_AT_0_POINT, (1,))
    s.close()
    row = rows[rows["source_mth"] == 1]
    label = row["point_id"].iloc[0]
    held = pool[pool["point_id"] == label]
    model = mx.read_model(_sec_inputs(tmp_path / "sec", row, held.assign(
        lapse_pool_init=POOL_LIVES * held["lapse_pool_init"]), LAPSE_YEAR_1_AT_1),
        name=_name("pool_at_0"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(model.Projection, ref, value)
        p = _point(model, label)
        assert p.policy_count() == 0.0 and p.pols_lapse_pool(0) > POOL_LIVES / 10
        for check in ("check_pols_roll_fwd", "check_lapse_pool", "check_pols_payer",
                      "check_prem_level", "check_net_cf"):
            assert p.cells[check]() is True, check
        for resid, tol in (("check_pols_roll_fwd_resid", p.roll_fwd_tol),
                           ("check_lapse_pool_resid", p.roll_fwd_tol),
                           ("check_pols_payer_resid", p.roll_fwd_tol),
                           ("check_net_cf_resid", p.cash_tol)):
            assert max(abs(p.cells[resid](t)) for t in range(p.proj_len())) > tol, resid
        del p
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 10 the twins of S's points; 11, the anchor
# cell at 130, its premium carried; 12, the anchor cell in its last month; 13, the 갱신형
# anchor at 119, a share waived; 14, the 갱신형 anchor at 120, a 갱신 at t = 0, no premium
# carried and the share reset; 15, the 갱신형 anchor at 130, in its second cycle, a share
# waived; 16, the current_term point at 64, a share waived; 17, the shortened payer at 130,
# past 납입완료; 18, the 만기환급형 at 120; 19, the 세만기 point from 65 at 170; 20, the
# reinstatement point at 125; 21, the 세만기 20년납 payer at 235; 22, the 재해사망 point at
# 120; 23, the 갱신형 anchor issued 13 months on.  A {file} in a message is the table's
# filename: every case is read by one model, from a file of its own (the malformed
# fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _premium_where(rule):
    return (f"{{file}}: premium_mth_pp_init must be a whole number of won, above 0, on a "
            f"point in force whose term under way began before the valuation month; it is "
            f"not at point_id {rule}")


def _premium_blank(points):
    return (f"{{file}}: premium_mth_pp_init must be blank where no term under way began "
            f"before the valuation month, whose premium is today's scale; it is not at "
            f"point_id {points}")


def _waived_range(points):
    return (f"{{file}}: wop_waived_frac_init must be a number from 0 to 1; it is not at "
            f"point_id {points}")


def _waived_held(points):
    return (f"{{file}}: wop_waived_frac_init must be 0 without the waiver module, in a "
            f"gaengsin cycle's first month and from the end of premium payment on; it is "
            f"not at point_id {points}")


def _count(points):
    return (f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
            f"{points}")


def _whole(column, points):
    return f"{{file}}: {column} must be a whole number; it is not at point_id {points}"


def _below(column, points):
    return f"{{file}}: {column} must be below 2**53 in size; it is not at point_id {points}"


def _term_menu(points):
    return (f"{{file}}: term_y must be 10, 20 or 30, or 0 for a to-age term; it is not at "
            f"point_id {points}")


def _expiry_menu(points):
    return (f"{{file}}: expiry_age must be 60, 65, 70, 80 or 90 where term_y is 0; it is "
            f"not at point_id {points}")


def _pay_menu(points):
    return f"{{file}}: pay_term_y must be 0, 10 or 20; it is not at point_id {points}"


def _sum_assured(points):
    return f"{{file}}: sum_assured must be a number above 0; it is not at point_id {points}"


def _unit(points):
    return (f"{{file}}: sum_assured must be a whole number of 10,000,000 won; it is not at "
            f"point_id {points}")


def _flag(column, points):
    return f"{{file}}: {column} must be 0 or 1; it is not at point_id {points}"


def _not_yet(points):
    return (f"{{file}}: wop_waived_frac_init must be 0 on a policy not yet in force, "
            f"duration_mth 0 or less; it is not at point_id {points}")


MALFORMED = [
    ("a negative count", _set("policy_count", [11], -0.1), _count([11])),
    ("a count one float below 0", _set("policy_count", [12], math.nextafter(0.0, -1.0)),
     _count([12])),
    ("a blank count", _set("policy_count", [12], float("nan")), _count([12])),
    ("two bad counts", _set("policy_count", [11, 13], -1.0), _count([11, 13])),
    ("a text count", _set("policy_count", [14], "abc"), _count([14])),
    ("an infinite count", _set("policy_count", [14], float("inf")), _count([14])),
    ("a fractional duration", _set("duration_mth", [11], 130.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [11]"),
    ("a blank duration", _set("duration_mth", [23], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [23]"),
    ("a text duration", _set("duration_mth", [13], "x119"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [13]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [11], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11, 13]"),
    ("issued beyond the horizon", _set("duration_mth", [23], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [23]"),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "sex", "issue_age",
                     "renewal_type", "term_y", "expiry_age", "pay_term_y", "renew_ceiling",
                     "sum_assured", "rate_class", "maturity_form", "premium_mode",
                     "acc_death", "waiver", "accel", "reinstatement", "contract_boundary")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="KR-TL-9099")]),
     "{file}: point_id [11] appears more than once"),
    # Term_KR_S reads each flag with bool(), which reads a blank, NaN, as True and any
    # text, "0" among it, as True too.
    ("a blank flag", _set("waiver", [3], float("nan")), _flag("waiver", [3])),
    ("a flag written yes", _set("accel", [2], "yes"), _flag("accel", [2])),
    ("a flag of 2", _set("reinstatement", [1], 2), _flag("reinstatement", [1])),
    ("a flag of 0.5", _set("acc_death", [10], 0.5), _flag("acc_death", [10])),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    ("an unknown renewal structure", _set("renewal_type", [3], "both"),
     "{file}: renewal_type must be gaengsin or bi_gaengsin; it is not at point_id [3]"),
    ("an unknown rate class", _set("rate_class", [4], "smoker"),
     "{file}: rate_class must be standard or nonsmoker or preferred or super_preferred; "
     "it is not at point_id [4]"),
    ("an unknown maturity form", _set("maturity_form", [5], "partial"),
     "{file}: maturity_form must be pure or rop; it is not at point_id [5]"),
    # The contract writes 월납 alone, and Term_KR_S projects every point as monthly
    # whatever the column says: an annual payer would be projected as a monthly one.
    ("an annual premium mode", _set("premium_mode", [6], "annual"),
     "{file}: premium_mode must be monthly; it is not at point_id [6]"),
    ("an unknown contract boundary", _set("contract_boundary", [5], "renewal"),
     "{file}: contract_boundary must be ceiling or current_term; it is not at point_id "
     "[5]"),
    ("a blank issue age", _set("issue_age", [1], float("nan")), _whole("issue_age", [1])),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     _whole("issue_age", [2])),
    ("a text issue age", _set("issue_age", [3], "x40"), _whole("issue_age", [3])),
    # Term_KR_S reads each of these columns with int(), which cuts a fraction off without a
    # word: the 갱신형 anchor in force at 130 issued at 40.5 would project from 40, and its
    # twin to a ceiling of 79.5 would end at 79, every check True (JPLIB-SEC-PLAN.md §4,
    # *Decided at the review of M17*).
    ("an issue age of 40.5", _set("issue_age", [15], 40.5), _whole("issue_age", [15])),
    ("a renewal ceiling of 79.5", _set("renew_ceiling", [3], 79.5),
     _whole("renew_ceiling", [3])),
    ("a term of 20.5 years", _set("term_y", [1], 20.5), _whole("term_y", [1])),
    ("a payment period of 10.5 years", _set("pay_term_y", [17], 10.5),
     _whole("pay_term_y", [17])),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age or a term of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("issue_age", [1], 1e19), _below("issue_age", [1])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53), _below("issue_age", [1])),
    ("a blank term", _set("term_y", [1], float("nan")), _whole("term_y", [1])),
    ("a term of 2**53 years", _set("term_y", [7], 2.0 ** 53), _below("term_y", [7])),
    ("a blank payment period", _set("pay_term_y", [5], float("nan")),
     _whole("pay_term_y", [5])),
    ("a payment period of 2**53 years", _set("pay_term_y", [9], 2.0 ** 53),
     _below("pay_term_y", [9])),
    ("a blank renewal ceiling", _set("renew_ceiling", [4], float("nan")),
     _whole("renew_ceiling", [4])),
    ("a renewal ceiling of 2**53", _set("renew_ceiling", [4], 2.0 ** 53),
     _below("renew_ceiling", [4])),
    ("a blank expiry on a to-age point", _set("expiry_age", [7], float("nan")),
     "{file}: expiry_age must be a whole number where term_y is 0, a to-age term; it is "
     "not at point_id [7]"),
    ("a to-age expiry of 80.5", _set("expiry_age", [7], 80.5),
     "{file}: expiry_age must be a whole number where term_y is 0, a to-age term; it is "
     "not at point_id [7]"),
    ("an expiry of 2**53 on a to-age point", _set("expiry_age", [9], 2.0 ** 53),
     "{file}: expiry_age must be below 2**53 in size where term_y is 0, a to-age term; it "
     "is not at point_id [9]"),
    ("a negative sum assured", _set("sum_assured", [1], -1.0), _sum_assured([1])),
    ("a sum assured of 0", _set("sum_assured", [2], 0.0), _sum_assured([2])),
    ("a text sum assured", _set("sum_assured", [9], "30m"), _sum_assured([9])),
    ("an infinite sum assured", _set("sum_assured", [8], float("inf")), _sum_assured([8])),
    # The contract writes a 년만기 term of 10, 20 or 30 years and a 세만기 expiry of 60,
    # 65, 70, 80 or 90 alone (product-spec.md), menus Data holds as it holds a code: point
    # 1 is 20 years from 40, point 8 30 years from 19, point 7 세만기 65 to 80 and point 9
    # 45 to 80.  The menu comes before the issue age, which an expiry at it fails after.
    ("a term of 15 years", _set("term_y", [1], 15), _term_menu([1])),
    ("a term of 37 years", _set("term_y", [8], 37), _term_menu([8])),
    ("a to-age expiry of 75", _set("expiry_age", [7], 75), _expiry_menu([7])),
    ("a to-age expiry of 59", _set("expiry_age", [9], 59), _expiry_menu([9])),
    ("a to-age expiry of 100", _set("expiry_age", [9], 100), _expiry_menu([9])),
    ("a gaengsin cycle of 20 years", _set("term_y", [3], 20),
     "{file}: term_y must be 10 on a gaengsin point, the contract's cycle; it is not at "
     "point_id [3]"),
    ("a payment period of 15 years", _set("pay_term_y", [5], 15), _pay_menu([5])),
    ("a shortened payment on a gaengsin point", _set("pay_term_y", [3], 10),
     "{file}: pay_term_y must be 0, whole-term pay, on a gaengsin point; it is not at "
     "point_id [3]"),
    ("a sum assured off the unit", _set("sum_assured", [1], 105000000), _unit([1])),
    ("a sum assured of 1,000 won", _set("sum_assured", [7], 1000), _unit([7])),
    # The contract writes no 갱신형 만기환급형 (KRLIB-SEC-PLAN.md §6.1, *Decided* 2):
    # Term_KR_S projects one from an extended ten-year cell, a 71.8m won maturity on point
    # 3, every check True.
    ("a renewable return of premium", _set("maturity_form", [3], "rop"),
     "{file}: maturity_form must be pure on a gaengsin point, the contract writing no "
     "renewable return of premium; it is not at point_id [3]"),
    ("a to-age expiry at the issue age", _set("expiry_age", [7], 65),
     "{file}: expiry_age must be above issue_age where term_y is 0; it is not at point_id "
     "[7]"),
    ("a gaengsin ceiling at the issue age", _set("renew_ceiling", [3], 40),
     "{file}: renew_ceiling must be above issue_age on a gaengsin point; it is not at "
     "point_id [3]"),
    ("a payment period as long as the term", _set("pay_term_y", [1], 20),
     "{file}: pay_term_y must be below the term in years where it is not 0; it is not at "
     "point_id [1]"),
    ("a payment period past a to-age term", _set("pay_term_y", [7], 20),
     "{file}: pay_term_y must be below the term in years where it is not 0; it is not at "
     "point_id [7]"),
    ("a negative waived share", _set("wop_waived_frac_init", [13], -0.1),
     _waived_range([13])),
    ("a waived share one float below 0",
     _set("wop_waived_frac_init", [13], math.nextafter(0.0, -1.0)), _waived_range([13])),
    ("a waived share one float past 1",
     _set("wop_waived_frac_init", [13], math.nextafter(1.0, 2.0)), _waived_range([13])),
    ("an infinite waived share", _set("wop_waived_frac_init", [13], float("inf")),
     _waived_range([13])),
    ("a waived share past 1", _set("wop_waived_frac_init", [13], 1.5), _waived_range([13])),
    ("a text waived share", _set("wop_waived_frac_init", [13], "x"), _waived_range([13])),
    ("a blank waived share", _set("wop_waived_frac_init", [16], float("nan")),
     _waived_range([16])),
    ("a waived share on new business", _set("wop_waived_frac_init", [3], 0.01),
     _not_yet([3])),
    ("a waived share on future business", _set("wop_waived_frac_init", [23], 0.01),
     _not_yet([23])),
    ("a waived share without the waiver", _set("wop_waived_frac_init", [11], 0.01),
     _waived_held([11])),
    # Term_KR_S resets the waiver in a 갱신형 cycle's first month [S6], and holds the share
    # at 0 from 납입완료 on, there being no premium left to waive.
    ("a waived share in a cycle's first month", _set("wop_waived_frac_init", [14], 0.01),
     _waived_held([14])),
    ("a waived share past the end of premium payment",
     _then(_set("waiver", [17], 1), _set("wop_waived_frac_init", [17], 0.01)),
     _waived_held([17])),
    # The threshold at equality (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*): the
    # shortened payer restated at 120, 12 pay_term_y, its first month past 납입완료, where
    # Term_KR_S's share is 0; a month earlier a share is read (the edges test).
    ("a waived share at the end of premium payment",
     _then(_set("duration_mth", [17], 120), _set("waiver", [17], 1),
           _set("wop_waived_frac_init", [17], 0.001)),
     _waived_held([17])),
    ("no premium where the term under way began before",
     _set("premium_mth_pp_init", [11], float("nan")), _premium_where([11])),
    ("a premium not in whole won", _set("premium_mth_pp_init", [13], 9000.5),
     _premium_where([13])),
    ("a negative premium", _set("premium_mth_pp_init", [18], -1.0), _premium_where([18])),
    # The decline at the end of the cycle under way divides by this premium: 0 would raise
    # ZeroDivisionError there, unnamed (KRLIB-SEC-PLAN.md §6.1, *Decided* 4).
    ("a premium of 0", _set("premium_mth_pp_init", [15], 0.0), _premium_where([15])),
    ("a text premium", _set("premium_mth_pp_init", [19], "40040 won"),
     _premium_where([19])),
    ("an infinite premium", _set("premium_mth_pp_init", [20], float("inf")),
     _premium_where([20])),
    ("a premium on new business", _set("premium_mth_pp_init", [1], 15080.0),
     _premium_blank([1])),
    ("a premium in a cycle's first month", _set("premium_mth_pp_init", [14], 21000.0),
     _premium_blank([14])),
    ("a premium on future business", _set("premium_mth_pp_init", [23], 9000.0),
     _premium_blank([23])),
    # Data's rules are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    # M12*): each row below breaks two rules, one in each stretch of the list, and is named
    # by the first, as the docstring of Data.model_point_table numbers them.
    ("a repeated point_id whose copy counts below 0 (rules 2, 3)",
     lambda t: pd.concat([t, t.loc[[11]].assign(
         policy_id="KR-TL-9099", policy_count=-1.0)]),
     "{file}: point_id [11] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [16], 64.5)),
     _count([16])),
    ("a fractional duration beyond the horizon (rules 4, 5)",
     _set("duration_mth", [23], -121.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [23]"),
    ("issued beyond the horizon with a flag of 2 (rules 5, 6)",
     _then(_set("duration_mth", [23], -121), _set("waiver", [23], 2)),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [23]"),
    ("a flag of 2 and an unknown sex (rules 6, 7)",
     _then(_set("accel", [9], 2), _set("sex", [9], "X")), _flag("accel", [9])),
    ("an unknown sex and an infinite issue age (rules 7, 8)",
     _then(_set("sex", [8], "X"), _set("issue_age", [8], float("inf"))),
     "{file}: sex must be M or F; it is not at point_id [8]"),
    ("a blank issue age and a term of 15 years (rules 8, 9)",
     _then(_set("issue_age", [2], float("nan")), _set("term_y", [2], 15)),
     _whole("issue_age", [2])),
    ("an issue age of 40.5 and a term of 15 years (rules 8, 9)",
     _then(_set("issue_age", [2], 40.5), _set("term_y", [2], 15)),
     _whole("issue_age", [2])),
    ("a gaengsin cycle of 15 years (rules 9, 10)", _set("term_y", [4], 15),
     _term_menu([4])),
    ("a gaengsin cycle of 20 years paid over 10 (rules 10, 11)",
     _then(_set("term_y", [4], 20), _set("pay_term_y", [4], 10)),
     "{file}: term_y must be 10 on a gaengsin point, the contract's cycle; it is not at "
     "point_id [4]"),
    ("a payment period of 15 years off the unit (rules 11, 12)",
     _then(_set("pay_term_y", [6], 15), _set("sum_assured", [6], 35000000)),
     _pay_menu([6])),
    ("a renewable return of premium off the unit (rules 12, 13)",
     _then(_set("maturity_form", [4], "rop"), _set("sum_assured", [4], 105000000)),
     _unit([4])),
    ("a renewable return of premium at the issue age (rules 13, 14)",
     _then(_set("maturity_form", [3], "rop"), _set("renew_ceiling", [3], 40)),
     "{file}: maturity_form must be pure on a gaengsin point, the contract writing no "
     "renewable return of premium; it is not at point_id [3]"),
    ("an expiry at the issue age and a waived share past 1 (rules 14, 15)",
     _then(_set("expiry_age", [19], 65), _set("wop_waived_frac_init", [19], 1.5)),
     "{file}: expiry_age must be above issue_age where term_y is 0; it is not at point_id "
     "[19]"),
    ("a waived share past 1 on new business (rules 15, 16)",
     _set("wop_waived_frac_init", [4], 1.5), _waived_range([4])),
    ("a waived share on new business without the waiver (rules 16, 17)",
     _set("wop_waived_frac_init", [1], 0.01), _not_yet([1])),
    ("a waived share without the waiver and no premium (rules 17, 18)",
     _then(_set("wop_waived_frac_init", [22], 0.01),
           _set("premium_mth_pp_init", [22], float("nan"))),
     _waived_held([22])),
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
    order, each row breaking two rules and named by the first.
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message.format(file=files[case])))


# Each malformed pool is the committed one with one fault, on the committed table.  The
# lines are the file's, the header line 1: the committed pool holds each of points 11 to 22
# at lags 1 to 36, point 11's on lines 2 to 37, point 12's on 38 to 73, and so on, each
# point's lag k on line 2 + 36 (point - 11) + (k - 1), and a row appended is on line 434.
def _lines(edit_rows):
    """An edit of the pool by ``edit_rows(table)``, on a default index."""
    return lambda table: edit_rows(table.copy()).reset_index(drop=True)


def _cell(row, column, value):
    """An edit of the pool that writes ``value`` into ``column`` at its ``row``."""
    def edit(table):
        cells = table[column].astype(object)
        cells.iloc[row] = value
        return table.assign(**{column: cells})
    return _lines(edit)


def _extra(**row):
    """An edit of the pool that appends a row of its own."""
    return _lines(lambda table: pd.concat([table, pd.DataFrame([row])]))


LAG_RANGE = (f"{POOL}: lag must be from 1 to its point's duration_mth, the months since "
             f"issue at the valuation date; it is not on line ")
LIVES = f"{POOL}: lapse_pool_init must be a number, zero or more; it is not on line "

MALFORMED_POOL = [
    *[(f"no {column} column", _lines(lambda t, c=column: t.drop(columns=c)),
       f"{POOL} has no {column} column")
      for column in ("point_id", "lag", "lapse_pool_init")],
    ("a fractional point_id", _cell(0, "point_id", 11.5),
     f"{POOL}: point_id must be a whole number; it is not on line [2]"),
    ("a text lag", _cell(2, "lag", "three"),
     f"{POOL}: lag must be a whole number; it is not on line [4]"),
    ("a blank lag", _cell(7, "lag", float("nan")),
     f"{POOL}: lag must be a whole number; it is not on line [9]"),
    ("a lag past int64", _cell(1, "lag", 1e19),
     f"{POOL}: lag must be below 2**53 in size; it is not on line [3]"),
    # Each int64 key of a companion is held below 2**53 at the bound itself
    # (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ("a lag of 2**53", _cell(1, "lag", 2.0 ** 53),
     f"{POOL}: lag must be below 2**53 in size; it is not on line [3]"),
    ("a point_id of 2**53 in the pool", _cell(2, "point_id", 2.0 ** 53),
     f"{POOL}: point_id must be below 2**53 in size; it is not on line [4]"),
    ("a point the table lacks", _extra(point_id=99, lag=1, lapse_pool_init=0.0),
     f"{POOL}: point_id [99] on line [434] is no point of {TABLE}"),
    ("a lag twice", _extra(point_id=11, lag=3, lapse_pool_init=0.004),
     f"{POOL}: each point_id and lag must have one row; point_id 11 lag 3 is on line "
     f"[4, 434]"),
    ("a lag of 0", _cell(0, "lag", 0), LAG_RANGE + "[2]"),
    ("a lag before issue", _extra(point_id=16, lag=65, lapse_pool_init=0.0),
     LAG_RANGE + "[434]"),
    ("a lag of a point not yet in force", _extra(point_id=23, lag=1, lapse_pool_init=0.0),
     LAG_RANGE + "[434]"),
    ("a lag of a twin issued at the valuation date",
     _extra(point_id=1, lag=1, lapse_pool_init=0.0), LAG_RANGE + "[434]"),
    ("negative lives", _cell(4, "lapse_pool_init", -0.01), LIVES + "[6]"),
    ("lives one float below 0", _cell(4, "lapse_pool_init", math.nextafter(0.0, -1.0)),
     LIVES + "[6]"),
    ("blank lives", _cell(9, "lapse_pool_init", float("nan")), LIVES + "[11]"),
    ("infinite lives", _cell(3, "lapse_pool_init", float("inf")), LIVES + "[5]"),
    ("text lives", _cell(40, "lapse_pool_init", "many"), LIVES + "[42]"),
    # Data's rules are held in their order: a lag of 0 on a point the table lacks is named
    # by the point (rule 3), and a lag twice of a point not yet in force by the repeat
    # (rule 4).
    ("a lag of 0 on a point the table lacks (rules 3, 5)",
     _extra(point_id=99, lag=0, lapse_pool_init=0.0),
     f"{POOL}: point_id [99] on line [434] is no point of {TABLE}"),
    ("a lag twice before issue (rules 4, 5)",
     _then(_extra(point_id=16, lag=70, lapse_pool_init=0.0),
           _extra(point_id=16, lag=70, lapse_pool_init=0.0)),
     f"{POOL}: each point_id and lag must have one row; point_id 16 lag 70 is on line "
     f"[434, 435]"),
    ("a lag of 0 with negative lives (rules 5, 6)",
     _then(_cell(0, "lag", 0), _cell(0, "lapse_pool_init", -1.0)), LAG_RANGE + "[2]"),
]


@pytest.mark.parametrize("case, edit, message", MALFORMED_POOL,
                         ids=[c[0] for c in MALFORMED_POOL])
def test_a_malformed_pool_is_refused_naming_its_line(tmp_path, case, edit, message):
    """``Data.lapse_pool()`` refuses the companion, naming the fault and its lines, and so
    does a projection of a point in force that reads it (D6, D8, T5)."""
    model = _read_edited(tmp_path, lambda t: t, edit)
    try:
        _refused(model.Data.lapse_pool, message)
        _refused(_row(model, "derived", 1, 130).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# Each horizon the horizon test sets, as (horizon, what modelx does): None, the committed
# table read; or the refusal's kind, "later" the future point issued past it, "no future"
# the future point at 0, and "negative", "not finite" and "not whole" the horizon itself.
HORIZONS = [(13, None), (12, "later"), (0, "no future"), (-1, "negative"), (12.0, "later"),
            (-1.0, "negative"),
            *[(value, "not finite") for value in (math.nan, math.inf, -math.inf)],
            *[(value, "not whole") for value in (12.5, -0.5)], (120, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, the shortest horizon that admits it, and is refused at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused, and
    so is one that is not a finite number, at NaN or plus infinity admitting any issue date
    and at minus infinity raising ``OverflowError`` from the message's ``int()``, as
    jplib's W1 probe found (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()``
    prints it.  And one that is not a whole number of months is refused by name, printed as
    a float, before its sign is read: 12.5, which a compiled model would hold as 12, and
    -0.5, which it would hold as 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).
    Setting the Reference clears the table, so each value is read afresh.
    """
    future = _label(_committed(), "future", 3, -13)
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


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point whose cover has ended has no frame, and ``proj_len()`` refuses it by name.

    The anchor cell in its last covered month is moved on to ``duration_mth`` 240, the
    month its 20-year cover ends.  That is a rule of the product, not of the table: it
    needs the frame the point's own columns and its contract boundary give, read where the
    frame is defined, so the table reads, and the point is refused on its first projection,
    rather than projecting nothing.  A loop over the block would meet the point only when
    it reached it, after projecting the points before it, so ``run_sec.py --block``, run
    beside the table, asks every point for its frame first: it fails naming the point, and
    prints nothing but its header before.  Policy month 240 is a whole number of terms,
    whose premium no term under way carries, so the premium the row carries is blanked
    with the move, as ``Data`` asks.
    """
    moved = _label(_committed(), "derived", 1, 239)
    model = _read_edited(tmp_path, _then(
        _set("duration_mth", [moved], 240), _set("premium_mth_pp_init", [moved], math.nan)))
    message = (f"point_id {moved}: duration_mth 240 is at or past the end of cover, policy "
               f"month 240")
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


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an age and a cover as
# Term_KR_S does, so each reads.  product-spec.md writes issue ages from 19 to 65, a
# 갱신형 ceiling of 80 and cover from 30,000,000 to 500,000,000 won, and the compiled
# caches will be sized from them; each bound is refused just outside it here, and accepted
# at it in the edges test.  And each bound, moved past a committed twin, refuses it, which
# at the shipped bound projects its frame: the Reference is what refuses it.  Point 1 is
# the anchor cell, issued at 40; point 3 the 갱신형 anchor, renewing to 80; point 6 the
# 만기환급형 at the floor of cover; point 7 the 세만기 point issued at 65; point 8 the
# largest cover.  A term, an expiry, a payment period or a unit of cover off the menus is
# Data's, in MALFORMED.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _ceiling(point, ceiling, bound):
    return (f"point_id {point}: the renewal ceiling, attained age {ceiling}, is above "
            f"renew_ceiling_max, {bound}")


def _cover_bounds(point, cover, low, high):
    return (f"point_id {point}: the sum assured, {cover}, is outside sum_assured_min to "
            f"sum_assured_max, {low} to {high}")


NOT_ISSUED = [
    ("an issue age of 18", _set("issue_age", [1], 18), {}, 1, _age_bounds(1, 18, 19, 65),
     None),
    ("an issue age of 66", _set("issue_age", [7], 66), {}, 7, _age_bounds(7, 66, 19, 65),
     None),
    ("an issue age below a bound raised to 41", None, {"issue_age_min": 41}, 1,
     _age_bounds(1, 40, 41, 65), 240),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 7,
     _age_bounds(7, 65, 19, 64), 180),
    ("a ceiling of 81", _set("renew_ceiling", [3], 81), {}, 3, _ceiling(3, 81, 80), None),
    ("a ceiling above a bound lowered to 79", None, {"renew_ceiling_max": 79}, 3,
     _ceiling(3, 80, 79), 480),
    ("a sum assured of 20,000,000", _set("sum_assured", [6], 20000000), {}, 6,
     _cover_bounds(6, 20000000.0, 30000000.0, 500000000.0), None),
    ("a sum assured of 510,000,000", _set("sum_assured", [8], 510000000), {}, 8,
     _cover_bounds(8, 510000000.0, 30000000.0, 500000000.0), None),
    ("a sum assured below a bound raised to 40,000,000", None,
     {"sum_assured_min": 40000000.0}, 6,
     _cover_bounds(6, 30000000.0, 40000000.0, 500000000.0), 240),
    ("a sum assured above a bound lowered to 400,000,000", None,
     {"sum_assured_max": 400000000.0}, 8,
     _cover_bounds(8, 500000000.0, 30000000.0, 400000000.0), 360),
    # Each age bound written as a float too, which a message prints as an int either way:
    # a refusal printing a bound as set would print 41.0 here, and 41 above.  And each
    # cover bound written as an int, which a message prints as the float a compiled model
    # holds.
    ("an issue age below a bound raised to 41, written as a float", None,
     {"issue_age_min": 41.0}, 1, _age_bounds(1, 40, 41, 65), 240),
    ("an issue age above a bound lowered to 64, written as a float", None,
     {"issue_age_max": 64.0}, 7, _age_bounds(7, 65, 19, 64), 180),
    ("a ceiling above a bound lowered to 79, written as a float", None,
     {"renew_ceiling_max": 79.0}, 3, _ceiling(3, 80, 79), 480),
    ("a sum assured below a bound raised to 40,000,000, written as an int", None,
     {"sum_assured_min": 40000000}, 6,
     _cover_bounds(6, 30000000.0, 40000000.0, 500000000.0), 240),
    ("a sum assured above a bound lowered to 400,000,000, written as an int", None,
     {"sum_assured_max": 400000000}, 8,
     _cover_bounds(8, 500000000.0, 30000000.0, 400000000.0), 360),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.1).

    ``Term_KR_S`` enforces none of the product's bounds: issue age 85 on a 20-year point
    projects to 104, every check True, and 18 raises ``KeyError``; a ceiling of 85 projects
    540 months, and a sum assured of 0 projects, every check True (KRLIB-SEC-PLAN.md §6.1,
    *S's own defects met*).  The contract does not write them, and the compiled model's
    caches will be sized from the contract: a cover of at most 71 years and the horizon, at
    most seven cycles, attained ages to 94.  So the frame refuses such a point, naming it,
    as it refuses a point past its cover, and every report with it (:data:`NOT_ISSUED`):
    each value just past a bound, and each bound moved past a committed twin, which
    projects at the shipped bound, on a model read afresh.  A bound off by one, or a
    refusal lost, lets a point through.  The table reads either way.  Each message is
    asserted whole, so that a bound printed as set, ``41.0`` where the message ends ``41``,
    fails, as a substring would not (JPLIB-SEC-PLAN.md §4).  Every Reference is set on a
    model just read, before its projection computes anything (K7).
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


def _drop_lag(point, lag):
    """An edit of the pool that drops ``point``'s row at ``lag``."""
    return _lines(lambda t: t[~((t["point_id"] == point) & (t["lag"] == lag))])


def _move_lag(point, lag, to):
    """An edit of the pool that moves ``point``'s row at ``lag`` to lag ``to``."""
    def edit(table):
        table.loc[(table["point_id"] == point) & (table["lag"] == lag), "lag"] = to
        return table
    return _lines(edit)


def _short(point, held, last, months, lags):
    """What ``proj_len()`` says of a point whose pool holds ``held`` lags, its last
    ``last``, where in force ``months`` it must hold ``lags``."""
    return (f"point_id {point}: lapse_pool_sec.csv holds {held} lags, its last {last}, "
            f"where a point in force {months} months holds one for each of its last "
            f"{lags}, min(reinstate_window, duration_mth), lags 1 to {lags}")


def _window(value):
    return (f"point_id 11: reinstate_window must be a whole number of months, 0 or more, "
            f"not {value}")


# What proj_len() refuses of a point's pool, as (case, the pool's edit, the References
# set, the point, the message).  The committed points in force each hold 36 lags, the
# window's months, in force 64 months or more.  A point's lags are a rule of the product,
# since the window is a Reference: so a window lengthened or shortened refuses a pool Data
# accepts.  The count and the last lag are each checked: a pool with no row is refused by
# its count, and one with lags 1 to 35 and 37, as many lags as it should hold, by its last.
# The window is a float, 36.0, as a compiled model will hold it, so that one that is not a
# whole number of months, 30.5 or -0.5, is refused as set in both engines, the message
# printing it as the float it is (KRLIB-SEC-PLAN.md §6.1, *Decided* 5); a whole number
# written as an int, 48, reads as 48.0.  Its domain is held at its edges (§4, *Settled by
# Medical's E step*): 0 months passes the window's rule and leaves the pool's, a point in
# force then holding no lag, and one float below 0 or past a whole number of months, NaN
# and infinity are refused as the window.
SHORT_POOL = [
    ("a point in force with no pool", _lines(lambda t: t[t["point_id"] != 11]), {}, 11,
     _short(11, 0, 0, 130, 36)),
    ("a pool with a gap, lags 1 to 35 and 37", _move_lag(11, 36, 37), {}, 11,
     _short(11, 36, 37, 130, 36)),
    ("a full pool missing a lag", _drop_lag(11, 3), {}, 11, _short(11, 35, 36, 130, 36)),
    ("a full pool missing its last lag", _drop_lag(16, 36), {}, 16,
     _short(16, 35, 35, 64, 36)),
    ("a window lengthened to 48 months", lambda t: t, {"reinstate_window": 48.0}, 11,
     _short(11, 36, 36, 130, 48)),
    ("a window shortened to 24 months", lambda t: t, {"reinstate_window": 24.0}, 11,
     _short(11, 36, 36, 130, 24)),
    ("a window lengthened past the months in force", lambda t: t,
     {"reinstate_window": 72.0}, 16, _short(16, 36, 36, 64, 64)),
    ("a negative window", lambda t: t, {"reinstate_window": -1}, 11, _window("-1.0")),
    ("a window of 30.5 months", lambda t: t, {"reinstate_window": 30.5}, 11,
     _window("30.5")),
    ("a window of -0.5 months", lambda t: t, {"reinstate_window": -0.5}, 11,
     _window("-0.5")),
    ("a window of 0 months", lambda t: t, {"reinstate_window": 0.0}, 11,
     _short(11, 36, 36, 130, 0)),
    ("a window one float below 0", lambda t: t,
     {"reinstate_window": math.nextafter(0.0, -1.0)}, 11, _window("-5e-324")),
    ("a window one float past 36 months", lambda t: t,
     {"reinstate_window": math.nextafter(36.0, 37.0)}, 11, _window("36.00000000000001")),
    ("a NaN window", lambda t: t, {"reinstate_window": math.nan}, 11, _window("nan")),
    ("an infinite window", lambda t: t, {"reinstate_window": math.inf}, 11, _window("inf")),
    ("a window lengthened to 48 months, written as an int", lambda t: t,
     {"reinstate_window": 48}, 11, _short(11, 36, 36, 130, 48)),
]


@pytest.mark.parametrize("case, edit, refs, point, message", SHORT_POOL,
                         ids=[c[0] for c in SHORT_POOL])
def test_a_pool_the_frame_does_not_read_whole_is_refused_by_proj_len(
        tmp_path, case, edit, refs, point, message):
    """``proj_len()`` refuses a point in force whose pool is not exactly its lags (§6.1).

    A point in force reads its pool at every lag from 1 to ``min(reinstate_window,
    duration_mth)`` in the frame's first months, and a sparse companion would read as a
    ``KeyError`` there, naming nothing.  So the frame refuses it first, naming the point,
    the lags held and the last held, and so does every report and the pool's accessor,
    which asks the frame first (:data:`SHORT_POOL`), each message whole.  ``Data`` reads
    the companion either way.
    """
    model = _read_edited(tmp_path, lambda t: t, edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        model.Data.lapse_pool()
        p = _point(model, point)
        _refused_exactly(p.result_cf, message)
        _refused_exactly(lambda: p.lapse_pool_init(1), message)
    finally:
        _release_all(model)
        model.close()


def test_a_lag_the_pool_does_not_hold_is_refused_naming_its_point(sec_model):
    """``lapse_pool_init`` refuses a lag outside its point's pool by name.

    A point's pool holds lags 1 to its last, which ``proj_len()`` holds whole, and no
    formula reads another; asked for lag 0, or one past the last, the cell names the point
    and the lag, where an array read would find the padding, NaN, or read past the array.
    """
    p = _row(sec_model, "derived", 1, 130)
    assert p.lapse_pool_init(36) > 0.0
    for lag in (0, 37):
        _refused_exactly(lambda: p.lapse_pool_init(lag),
                         f"point_id {p.point_id()}: lapse_pool_sec.csv holds no lag {lag}")


# Each Reference a module, a renewal structure or a payment period reads, at the edges of
# its domain, as (case, the Reference, its value, the points that read it, what the model
# does, and the refusal after the point's label, or None for a rate's): "accepted", every
# such point projected and the twin of the S point that reads it S's in every cell;
# "refused", proj_len() refusing the Reference on every such point.  A rate or a share is
# one Reference with no factor, which Term_KR_S leaves uncapped, so that past 1 its monthly
# rate, 1 - (1 - r)^(1/12), is complex there, and below 0 negative; a decline's share past
# 1 takes more lives than are left, and a take-up past 1 pays negative death claims: 0 and
# 1 are in the range, the float next outside each is not.  An amount is refused below 0, a
# discount rate at or below -1, where its discount has no real value, and the prognosis
# unless a whole number of months, a domain chosen (§6.1, *Decided* 5).  A value written as
# an int, which a compiled model holds as a float, is refused in the same words, and each
# Reference here has a refused case written as an int, the prognosis and the lapse factor
# among them (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*; M2's review, finding
# 6), so that a message printing one as set parts from the compiled model's.  NaN
# and the infinities are refused on every point, whether it reads the Reference or not
# (NONFINITE_DOMAINS).  The readers: "waiver", "reinstatement" and "accel" the points with
# that module; "gaengsin" the 갱신형 points; "shortened" the points paying over fewer years
# than they are covered, whose premium the 적용이율 prices; "all" every point.
def _rate(ref, value):
    return f"{ref} must be a number from 0 to 1, not {float(value)}"


def _rates(ref, module):
    return [(f"{ref} at {case}", ref, value, module, outcome,
             None if outcome == "accepted" else _rate(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
                ("the int 2", 2, "refused"))]


def _amount(ref):
    return [(f"{ref} at {case}", ref, value, "accel", outcome,
             None if outcome == "accepted"
             else f"{ref} must be a number, 0 or more, not {float(value)}")
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 0", 0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the int -1", -1, "refused"))]


MODULE_RATES = [
    *_rates("wop_inc_rate", "waiver"), *_rates("wop_rec_rate", "waiver"),
    *_rates("reinstate_rate", "reinstatement"), *_rates("accel_take_up", "accel"),
    *_rates("accel_share_max", "accel"), *_rates("renewal_decline_base", "gaengsin"),
    *_rates("renewal_decline_max", "gaengsin"),
    *_amount("accel_cap"), *_amount("accel_full_limit"),
    *[(f"accel_disc_rate at {case}", "accel_disc_rate", value, "accel", outcome,
       None if outcome == "accepted"
       else f"accel_disc_rate must be a number above -1, not {float(value)}")
      for case, value, outcome in (("the float above -1", math.nextafter(-1.0, 0.0),
                                    "accepted"),
                                   ("0", 0.0, "accepted"), ("-1", -1.0, "refused"),
                                   ("the int -2", -2, "refused"))],
    *[(f"accel_prognosis_months at {case}", "accel_prognosis_months", value, "accel",
       outcome, None if outcome == "accepted"
       else f"accel_prognosis_months must be a whole number of months, 0 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("0", 0.0, "accepted"), ("the int 24", 24, "accepted"),
                                   ("6.5", 6.5, "refused"),
                                   ("one float past 12", math.nextafter(12.0, 13.0),
                                    "refused"),
                                   ("-1", -1.0, "refused"), ("the int -1", -1, "refused"))],
    *[(f"prem_int_rate at {case}", "prem_int_rate", value, "shortened", outcome,
       None if outcome == "accepted"
       else f"prem_int_rate must be a number above -1 on a shortened-pay point, not "
            f"{float(value)}")
      for case, value, outcome in (("0.05", 0.05, "accepted"), ("-1", -1.0, "refused"),
                                   ("the int -2", -2, "refused"))],
    *[(f"lapse_be_factor at {case}", "lapse_be_factor", value, "all", outcome, message)
      for case, value, outcome, message in (
          ("0", 0.0, "accepted", None), ("21", 21.0, "accepted", None),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused",
           "lapse_be_factor must be a number, 0 or more, not -5e-324"),
          ("the int -1", -1, "refused",
           "lapse_be_factor must be a number, 0 or more, not -1.0"),
          ("22, past 1 at the table's largest rate", 22.0, "refused",
           "lapse_be_factor, 22.0, takes the lapse table's largest rate, 0.046, to 1.012, "
           "past 1, where a year's lapses would pass the lives left"))],
]

# The S point whose twin each reader's value is compared on.
MODULE_TWIN = {"waiver": 3, "reinstatement": 8, "accel": 7, "gaengsin": 3, "shortened": 5,
               "all": 1}


def _readers(table, module):
    """The labels of ``table``'s points that read a Reference of ``module``
    (:data:`MODULE_RATES`)."""
    if module == "all":
        return list(table.index)
    if module == "gaengsin":
        return [label for label in table.index
                if table.at[label, "renewal_type"] == "gaengsin"]
    if module == "shortened":
        return [label for label in table.index if int(table.at[label, "pay_term_y"]) > 0]
    return [label for label in table.index if table.at[label, module] == 1]


@pytest.mark.parametrize("case, ref, value, module, outcome, message", MODULE_RATES,
                         ids=[c[0] for c in MODULE_RATES])
def test_a_module_rate_outside_its_domain_is_refused(case, ref, value, module, outcome,
                                                     message):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.1, T5).

    ``wop_inc_rate``, ``wop_rec_rate``, ``reinstate_rate``, ``accel_take_up`` and
    ``accel_share_max`` are each one Reference, with no factor and no annual-rate cell, so
    the caps never reach them and ``Term_KR_S`` leaves them uncapped: past 1, the monthly
    rate of each of the first three is complex there, every check True, below 0 negative,
    and a take-up below 0 or past 1 pays a death claim past the sum assured or a negative
    one (KRLIB-SEC-PLAN.md §6.1, *E — inputs, counts and caps*).  ``renewal_decline_base``
    and ``renewal_decline_max`` are shares of the survivors.  The acceleration's amounts,
    its discount rate and its prognosis, the 적용이율 on a shortened payer and the lapse
    factor are held to their domains as :data:`MODULE_RATES` says.  This model keeps S's
    formulas, and its frame refuses such a value on every point that reads it, naming the
    point and the Reference, the message whole; the float next outside an edge is refused,
    and so is a value written as an int, which the message prints as the float a compiled
    model holds (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*); NaN and the
    infinities are refused on every point (:data:`NONFINITE_DOMAINS`).  Inside it the frame
    refuses no such point, and the twin of S's point is S's in every cell.  A point that
    does not read the Reference takes whatever finite number it is.  The value is set in
    both models as each is read, before either computes anything, the form that runs
    compiled unchanged (K7).
    """
    sec = mx.read_model(model_path(SEC), name=_name("rates"))
    s = mx.read_model(model_path(TWIN), name=_name("rates_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        reads = _readers(table, module)
        others = [label for label in table.index if label not in reads]
        assert reads and (others or module == "all")
        if outcome == "refused":
            for label in reads:
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: {message}")
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, MODULE_TWIN[module])
            _sweep_s(s_proj)
            twin = _label(table, "twin", MODULE_TWIN[module], 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        for label in others[:1]:
            assert _point(sec, label).proj_len() > 0
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


# The References every point reads, and those a module's points read, refused by name on
# every point, first in the frame, at each value read as another, a check vacuous at, or a
# refusal unformable at (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
# Term's pool*), as (case, the Reference, the value, the message after the point's label).
# A contract bound on an age, which only refusals read, not finite, at NaN bounding nothing
# and at an infinity bounding nothing or its refusal's int() raising OverflowError, or not
# a whole number; a bound on the cover not finite; a tolerance not finite, at infinity
# passing every check and at NaN or minus infinity failing each; an infinity of the
# mortality factor, which the cap absorbs, NaN in it staying accepted, the cap and
# NaN-input tests' route (HELD_NONFINITE); and every module Reference, the elasticity and
# the commission at 갱신 among them, not finite, on every point, its range refused on the
# points that read it (MODULE_RATES).  Data's horizon not finite is Data's, in the
# horizon's own test, and the window not finite is the pool test's.
_BOUNDS = ("issue_age_min", "issue_age_max", "renew_ceiling_max")
_COVER_BOUNDS = ("sum_assured_min", "sum_assured_max")
_INFINITE_ONLY = ("mort_be_factor",)
_FINITE = ("roll_fwd_tol", "cash_tol", "lapse_be_factor", "prem_int_rate",
           "renewal_decline_base", "renewal_decline_beta", "renewal_decline_max",
           "comm_new_term_rate", "accel_cap", "accel_full_limit", "accel_share_max",
           "accel_disc_rate", "accel_prognosis_months", "accel_take_up", "wop_inc_rate",
           "wop_rec_rate", "reinstate_rate")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_COVER_BOUNDS, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip(_BOUNDS, (19.5, 64.5, 79.5))],
    *[(f"{ref} at {name}", ref, value,
       f"{ref} must be a finite number or NaN, not {float(value)}")
      for ref in _INFINITE_ONLY for name, value in _VALUES[1:]],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing, each tolerance
# at infinity, the value at which it would be vacuous, the mortality factor at infinity,
# which its cap would absorb, and the rest at NaN, which only the points reading them would
# otherwise refuse.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity",
    "renew_ceiling_max at minus infinity",
    "sum_assured_min at NaN", "sum_assured_max at infinity", "roll_fwd_tol at infinity",
    "cash_tol at infinity", *[f"{ref} at NaN" for ref in _FINITE[2:]],
    "issue_age_min at 19.5", "mort_be_factor at infinity"})

# The checks, each refused under a tolerance the frame refuses.
CHECK_CELLS = ("check_pols_roll_fwd", "check_lapse_pool", "check_pols_payer",
               "check_prem_level", "check_decline_timing", "check_waiver_reset",
               "check_net_cf")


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
    비갱신형 points the ceiling and the decline, the points without a module its rates.
    Under a tolerance each of the seven checks of every point is refused with the same
    message, each reading ``proj_len()`` first, so that no check answers on a point whose
    reports are refused.  By default each Reference at one value (:data:`NONFINITE_CORE`),
    and every value with the full grid.
    """
    extract, pool = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, extract, pool), name=_name("nonfinite"))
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
# Reference, the value, the committed points whose numbers it leaves as they are): NaN of
# the mortality factor, whose infinities are refused, the route of the cap and NaN-input
# tests; and NaN and the infinities of the expense inflation, the three expenses and the
# initial and renewal commission rates (JPLIB-SEC-PLAN.md §4).  Each fails a check on every
# committed point it reaches, and changes no number on the rest: the inflation on points 12
# and 19, whose frames end within a year, raising 1 + i to the power 0.  Each expense and
# commission rate reaches every point, a NaN or an infinity times a count of 0, or a
# premium of 0, being NaN.  No cap, floor or switch reads any of them as another value.
# The default run asks each Reference at NaN, and the full grid at both infinities too
# (KR6).
HELD_NONFINITE = [
    *[(f"{ref} at NaN", ref, math.nan, ()) for ref in _INFINITE_ONLY],
    *[(f"{ref} at {name}", ref, value, {"inflation_rate": (12, 19)}.get(ref, ()))
      for ref in ("inflation_rate", "expense_acq", "expense_maint", "expense_claim",
                  "comm_init_rate", "comm_renewal_rate")
      for name, value in _VALUES],
]

# The checks in the order the held test asks them, the cash flow statement's first, which
# every value above reaches, so that a point stops at its first failing month.
CHECKS_FIRST_CASH = ("check_net_cf", "check_pols_roll_fwd", "check_lapse_pool",
                     "check_pols_payer", "check_prem_level", "check_decline_timing",
                     "check_waiver_reset")


@pytest.fixture(scope="module")
def held_model():
    """Term_KR_SEC read once for :data:`HELD_NONFINITE`, each case setting its Reference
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
    set; on each committed point some check is the bool False, the cash flow statement's
    asked first (:data:`CHECKS_FIRST_CASH`), or else every check is True and ``result_cf``
    and ``result_pols`` are the shipped model's, bit for bit, on the points the case names
    and no other.  So a value read silently as a number on a point, by a cap that absorbs
    an infinity or a switch that reads NaN as on, a check made vacuous, or a refusal of it
    on some points alone fails here.  The shipped value is then restored.  The default run
    asks each Reference at NaN, and the full grid at both infinities too.
    """
    model = held_model
    shipped = getattr(model.Projection, ref)
    setattr(model.Projection, ref, value)
    try:
        left = []
        for label in _committed().index:
            p = _point(model, label)
            if all(p.cells[check]() is True for check in CHECKS_FIRST_CASH):
                q = _point(sec_model, label)
                for report in ("result_cf", "result_pols"):
                    assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                            atol=0) == [], (case, label, report)
                left.append(label)
            del p
        assert left == list(unchanged), (case, left)
    finally:
        setattr(model.Projection, ref, shipped)
        _release_all(model)


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, here in the last month of cover, where its
    pool has no month left to return lives into and its module is off; ``130.0`` is a whole
    number of months, read back as the int the policy clock counts in; a policy issued 120
    months after the valuation date, the shipped ``future_horizon_mth``, is the last one the
    table admits.  A row valued in its first month, 1, holds a pool of one lag and a premium
    carried, the state a policy in force holds where one not yet in force holds none.  A
    waived share of 1, the whole of the 갱신형 anchor's count in its second cycle, and a lag
    of the pool holding no lives are read too: each range's edge, as one float past it is
    refused (:data:`MALFORMED`, :data:`MALFORMED_POOL`; §4, *Settled by Medical's E step*).
    So is a share waived on the shortened payer in its last paying month, policy month
    ``12 pay_term_y - 1``, 119, as one at 120 is refused, the share falling to 0 at
    납입완료 a month on.
    A row valued in a 세만기 point's first month carries its premium, its one term having
    begun at issue.  The columns a term is read from are read on its own shape alone: a
    년만기 point's ``expiry_age`` may hold anything, here a blank, and a 비갱신형 point's
    ``renew_ceiling`` any finite number, here 85, past the 갱신형 bound.  And each bound of
    the contract at its edge projects: an issue age of 19 and of 65, a 갱신형 ceiling of
    80, a sum assured of 30,000,000 and of 500,000,000, and a 세만기 expiry of 90.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 239)
    future = _label(committed, "future", 3, -13)
    second = _label(committed, "derived", 1, 130)
    mid = _label(committed, "derived", 8, 125)
    sai = _label(committed, "derived", 7, 170)
    waived = _label(committed, "derived", 3, 130)
    empty = _label(committed, "derived", 4, 64)
    paying = _label(committed, "derived", 5, 130)

    def edit(table):
        table = _set("wop_waived_frac_init", [waived], 1.0)(table)
        table = _set("waiver", [paying], 1)(table)
        table = _set("wop_waived_frac_init", [paying], 0.001)(table)
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("duration_mth", [mid], 1.0)(table)
        table = _set("duration_mth", [sai], 1.0)(table)
        table = _set("duration_mth", [paying], 119.0)(table)
        table = _set("expiry_age", [1], float("nan"))(table)
        table = _set("renew_ceiling", [2], 85)(table)
        table = _set("issue_age", [2], 19)(table)
        return _set("expiry_age", [9], 90)(table)

    def pool(t):
        keep = (~t["point_id"].isin([mid, sai])) | (t["lag"] == 1)
        t = t[keep].copy()
        at = (t["point_id"] == empty) & (t["lag"] == 5)
        t.loc[at, "lapse_pool_init"] = 0.0
        return t

    model = _read_edited(tmp_path, edit, _lines(pool))
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, second)
        assert p.duration_mth(0) == 130 and type(p.duration_mth(0)) is int
        assert frame_mismatches(_point(sec_model, second).result_cf(), p.result_cf(),
                                rtol=0, atol=0) == []
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 600, 1.0)
        one = _point(model, mid)
        assert (one.duration_mth_init(), one.proj_len(), one.premium_held(0)) == (
            1, 359, True)
        assert one.lapse_pool_init(1) > 0.0 and one.check_lapse_pool()
        whole = _point(model, waived)
        assert (whole.wop_waived_frac(0), whole.pols_payer(0)) == (1.0, 0.0)
        assert whole.check_pols_payer()
        none = _point(model, empty)
        assert none.lapse_pool_init(5) == 0.0
        assert none.check_lapse_pool()
        first = _point(model, sai)
        assert (first.proj_len(), first.premium_held(0), first.premium_held(178)) == (
            179, True, True)
        last_paying = _point(model, paying)
        assert [last_paying.prem_payable(t) for t in (0, 1)] == [1.0, 0.0]
        assert [last_paying.wop_waived_frac(t) for t in (0, 1)] == [0.001, 0.0]
        assert last_paying.check_pols_payer() and last_paying.check_pols_roll_fwd()
        for point, months in ((1, 240), (2, 240), (3, 480), (6, 240), (7, 180), (8, 360),
                              (9, 540)):
            assert len(_point(model, point).result_cf()) == months, point
            assert _point(model, point).check_pols_roll_fwd(), point
        del p, late, one, whole, none, first, last_paying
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
# holds M at ages 19 to 120 on lines 2 to 103, then F on lines 104 to 205, so age a of M is
# on line a - 17 and of F on line a + 85; lapse_table.csv in_payment_start, in_payment_end
# and post_payment on lines 2 to 4; prem_rate_table.csv the pure form's twenty-year cells
# M 30, M 40, M 50, F 30, F 40 and F 50 on lines 2 to 7, its ten-year cells M 40 to M 70
# and F 40 to F 70 on 8 to 15, and the rop form's twenty-year cells on 16 to 21, the
# anchors on lines 3, 6, 17 and 20; and rate_class_table.csv standard, nonsmoker,
# preferred and super_preferred, M then F, on lines 2 to 9.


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


def _prem(form, sex, age, term):
    return lambda t: ((t["form"] == form) & (t["sex"] == sex) & (t["issue_age"] == age)
                      & (t["term_y"] == term))


def _class(rate_class, sex):
    return lambda t: (t["rate_class"] == rate_class) & (t["sex"] == sex)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number above 0, at most 1; it is not on line "
ACC_RATE = f"{MORT}: acc_mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
PREM_RATE = f"{PREM}: prem_mth_per_100m must be a number, zero or more; it is not on line "
SEGMENTS = (f"{LAPSE}: the segments must be in_payment_start, in_payment_end and "
            f"post_payment, one line each; ")


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 19 to 120, the table's first and "
            f"last, one row an age, none below 0; " + "; ".join(faults))


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point, each Data cell checking its whole table.  A
# value no point reads is refused too: the female rate at 80, which no female point
# reaches, and the premium cells of the rop form's male rows.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[33]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[18]", 1),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _mort("F", 80)),
     "mort_age_first", RATE + "[165]", 1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[125]", 1),
    # The accidental share divides by the table rate, so a rate of 0, a probability S's
    # table holds nowhere below its terminal ages, is refused with the negative ones
    # (KRLIB-SEC-PLAN.md §6.1, *S's own defects met*).
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("F", 40)),
     "mort_age_first", RATE + "[125]", 1),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[43]", 1),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 60)),
     "mort_age_first", RATE + "[43]", 1),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _mort("F", 40)),
     "mort_age_first", RATE + "[125]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("M", 19)),
        _written("mort_rate", float("nan"), _mort("F", 19))),
     "mort_age_first", RATE + "[2, 104]", 1),
    ("a blank accidental rate", MORT,
     _written("acc_mort_rate", float("nan"), _mort("M", 40)), "mort_age_first",
     ACC_RATE + "[23]", 1),
    ("an accidental rate past 1", MORT, _written("acc_mort_rate", 1.5, _mort("F", 60)),
     "mort_age_first", ACC_RATE + "[145]", 1),
    ("an accidental rate one float below 0", MORT,
     _written("acc_mort_rate", math.nextafter(0.0, -1.0), _mort("M", 20)),
     "mort_age_first", ACC_RATE + "[3]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [18]", 1),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole, at the
    # bound itself.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [18]", 1),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 120)),
     "mort_age_first",
     f"{MORT}: the ages of each sex must run from 19 to 1000000000000000, the table's "
     f"first and last, one row an age, none below 0; no line holds sex M, ages 120 to "
     f"999999999999999; no line holds sex F, ages 121 to 1000000000000000", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 19)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [104]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 20)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [105]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [125, 206]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F, ages 19 to 120"), 1),
    ("a sex shorter", MORT, _dropped(_mort("F", 120)), "mort_age_first",
     _ages_apart("no line holds sex F, age 120"), 1),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 19)), "mort_age_first",
     _ages_apart("age -1, below 0, is on lines [2]", "no line holds sex M, age 19"), 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("segment", "in_payment_end")),
     "lapse_rate_start", LAPSE_RATE + "[3]", 1),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5,
                                            _key_is("segment", "post_payment")),
     "lapse_rate_start", LAPSE_RATE + "[4]", 1),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", math.nextafter(1.0, 2.0), _key_is("segment", "post_payment")),
     "lapse_rate_start", LAPSE_RATE + "[4]", 1),
    ("a lapse rate one float below 0", LAPSE,
     _written("lapse_rate", math.nextafter(0.0, -1.0),
              _key_is("segment", "in_payment_end")),
     "lapse_rate_start", LAPSE_RATE + "[3]", 1),
    ("an infinite lapse rate", LAPSE,
     _written("lapse_rate", float("inf"), _key_is("segment", "post_payment")),
     "lapse_rate_start", LAPSE_RATE + "[4]", 1),
    ("a negative lapse rate", LAPSE, _written("lapse_rate", -0.1,
                                              _key_is("segment", "in_payment_start")),
     "lapse_rate_start", LAPSE_RATE + "[2]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high",
                                          _key_is("segment", "in_payment_end")),
     "lapse_rate_start", LAPSE_RATE + "[3]", 1),
    # The log-linear curve divides by the first year's rate (§6.1, *S's own defects met*).
    ("a first-year lapse rate of 0", LAPSE,
     _written("lapse_rate", 0.0, _key_is("segment", "in_payment_start")),
     "lapse_rate_start",
     f"{LAPSE}: in_payment_start's lapse_rate must be above 0, the log-linear curve's "
     f"base, which it divides by; it is not on line [2]", 1),
    ("a segment missing", LAPSE, _dropped(_key_is("segment", "post_payment")),
     "lapse_rate_start", SEGMENTS + "segment post_payment is on 0 lines", 1),
    ("a segment twice", LAPSE, _repeated(_key_is("segment", "in_payment_end")),
     "lapse_rate_start", SEGMENTS + "segment in_payment_end is on 2 lines, [3, 5]", 1),
    ("an unknown segment", LAPSE,
     _written("segment", "mid_payment", _key_is("segment", "in_payment_end")),
     "lapse_rate_start",
     SEGMENTS + "lines [3] name no segment; segment in_payment_end is on 0 lines", 1),
    ("a blank premium rate", PREM,
     _written("prem_mth_per_100m", float("nan"), _prem("pure", "M", 40, 20)),
     "prem_anchor_table", PREM_RATE + "[3]", 1),
    ("a negative premium rate", PREM,
     _written("prem_mth_per_100m", -1.0, _prem("pure", "F", 30, 20)),
     "prem_anchor_table", PREM_RATE + "[5]", 1),
    ("an infinite premium rate", PREM,
     _written("prem_mth_per_100m", float("inf"), _prem("rop", "M", 50, 20)),
     "prem_anchor_table", PREM_RATE + "[18]", 1),
    ("a text premium rate", PREM,
     _written("prem_mth_per_100m", "7430 won", _prem("pure", "M", 30, 20)),
     "prem_anchor_table", PREM_RATE + "[2]", 1),
    ("an issue age not whole", PREM,
     _written("issue_age", 40.5, _prem("pure", "M", 40, 20)),
     "prem_anchor_table",
     f"{PREM}: issue_age must be a whole number, 0 or more; it is not on line [3]", 1),
    ("a negative issue age", PREM, _written("issue_age", -30, _prem("pure", "M", 30, 20)),
     "prem_anchor_table",
     f"{PREM}: issue_age must be a whole number, 0 or more; it is not on line [2]", 1),
    ("a term written as text", PREM,
     _written("term_y", "twenty", _prem("pure", "M", 30, 20)),
     "prem_anchor_table",
     f"{PREM}: term_y must be a whole number, above 0; it is not on line [2]", 1),
    # The extension's mean divides by a cell's term (§6.1, *S's own defects met*).
    ("a term of 0", PREM, _written("term_y", 0, _prem("pure", "M", 40, 10)),
     "prem_anchor_table",
     f"{PREM}: term_y must be a whole number, above 0; it is not on line [8]", 1),
    ("an issue age of 2**53 in the premium table", PREM,
     _written("issue_age", 2.0 ** 53, _prem("pure", "M", 40, 20)), "prem_anchor_table",
     f"{PREM}: issue_age must be below 2**53 in size; it is not on line [3]", 1),
    ("a term of 2**53 in the premium table", PREM,
     _written("term_y", 2.0 ** 53, _prem("pure", "M", 30, 20)), "prem_anchor_table",
     f"{PREM}: term_y must be below 2**53 in size; it is not on line [2]", 1),
    ("an unknown sex in the premium table", PREM,
     _written("sex", "X", _prem("pure", "F", 30, 20)),
     "prem_anchor_table", f"{PREM}: sex must be M or F; it is not on line [5]", 1),
    ("an unknown form", PREM, _written("form", "level", _prem("rop", "M", 30, 20)),
     "prem_anchor_table", f"{PREM}: form must be pure or rop; it is not on line [16]", 1),
    ("a premium cell twice", PREM, _repeated(_prem("pure", "M", 40, 20)),
     "prem_anchor_table",
     f"{PREM}: each form, sex, issue_age and term_y must have one row; form pure, sex M, "
     f"issue_age 40, term_y 20 is on lines [3, 22]", 1),
    ("an anchor flag of 2", PREM, _written("is_anchor", 2, _prem("pure", "M", 30, 20)),
     "prem_anchor_table", f"{PREM}: is_anchor must be 0 or 1; it is not on line [2]", 1),
    ("two male anchors", PREM, _written("is_anchor", 1, _prem("pure", "M", 30, 20)),
     "prem_anchor_table",
     f"{PREM}: each form and sex must have exactly one is_anchor row; form pure, sex M has "
     f"2, on lines [2, 3]", 1),
    ("no female return-of-premium anchor", PREM,
     _written("is_anchor", 0, _prem("rop", "F", 40, 20)), "prem_anchor_table",
     f"{PREM}: each form and sex must have exactly one is_anchor row; form rop, sex F has "
     f"0", 1),
    ("an unknown rate class", CLASS,
     _written("rate_class", "smoker", _class("nonsmoker", "M")), "rate_class_ratios",
     f"{CLASS}: rate_class must be standard or nonsmoker or preferred or super_preferred; "
     f"it is not on line [4]", 1),
    ("an unknown sex in the class table", CLASS,
     _written("sex", "X", _class("preferred", "F")),
     "rate_class_ratios", f"{CLASS}: sex must be M or F; it is not on line [7]", 1),
    ("a class missing", CLASS, _dropped(_class("super_preferred", "F")),
     "rate_class_ratios",
     f"{CLASS}: each rate_class and sex must have exactly one row; rate_class "
     f"super_preferred, sex F has 0", 1),
    ("a class twice", CLASS, _repeated(_class("standard", "M")), "rate_class_ratios",
     f"{CLASS}: each rate_class and sex must have exactly one row; rate_class standard, "
     f"sex M has 2, on lines [2, 10]", 1),
    ("a blank mortality ratio", CLASS,
     _written("mort_ratio", float("nan"), _class("preferred", "M")), "rate_class_ratios",
     f"{CLASS}: mort_ratio must be a number, zero or more; it is not on line [6]", 1),
    ("a text mortality ratio", CLASS,
     _written("mort_ratio", "high", _class("nonsmoker", "F")), "rate_class_ratios",
     f"{CLASS}: mort_ratio must be a number, zero or more; it is not on line [5]", 1),
    ("a negative premium ratio", CLASS,
     _written("prem_ratio", -0.5, _class("super_preferred", "M")), "rate_class_ratios",
     f"{CLASS}: prem_ratio must be a number, zero or more; it is not on line [8]", 1),
    ("an infinite premium ratio", CLASS,
     _written("prem_ratio", float("inf"), _class("standard", "F")), "rate_class_ratios",
     f"{CLASS}: prem_ratio must be a number, zero or more; it is not on line [3]", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message,
                                                                  point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Term_KR_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; an infinite one, which the cap reads as certain death; a mortality rate of 0 or
    a first-year lapse rate of 0 as ``ZeroDivisionError`` where a projection divides by it;
    a key that is not whole, gapped or repeated, as a ``KeyError`` only where a projection
    reaches it, or as a wrong row; and a premium table with two anchors for a form and sex
    as a Series where a number is read.  Here the cell the projection asks first refuses
    each, naming the file, the column and its lines (:data:`UNREADABLE`), and so does a
    projection of a point that reads the table.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# A table's rate at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it): each refused one float past the edge
# (:data:`UNREADABLE`).  The female rate at 40 is read by point 2, issued at 40, and the
# male rate at 60 by point 3, the 갱신형 anchor, from policy month 240; the male
# accidental rate at 55 by point 10, issued at 55 with the 재해사망 uplift, where at 1 the
# share's cap takes every death as accidental; the rate at 납입완료 by point 1, whose curve
# then falls to 0 after its first year, and the post-완납 rate by point 5, past its 10년납.
TABLE_EDGES = [
    ("a mortality rate one float above 0", MORT,
     _written("mort_rate", math.nextafter(0.0, 1.0), _mort("F", 40)), "mort_age_first", 2),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _mort("M", 60)),
     "mort_age_first", 3),
    ("an accidental rate of 0", MORT, _written("acc_mort_rate", 0.0, _mort("M", 55)),
     "mort_age_first", 10),
    ("an accidental rate of 1", MORT, _written("acc_mort_rate", 1.0, _mort("M", 55)),
     "mort_age_first", 10),
    ("a lapse rate of 0", LAPSE,
     _written("lapse_rate", 0.0, _key_is("segment", "in_payment_end")),
     "lapse_rate_start", 1),
    ("a lapse rate of 1", LAPSE,
     _written("lapse_rate", 1.0, _key_is("segment", "post_payment")),
     "lapse_rate_start", 5),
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


def test_a_read_beyond_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read past the mortality table's ages is refused by the cell that reads it.

    ``Term_KR_S``'s lookup raises ``KeyError`` beyond the table, naming no point.  Here the
    mortality rate at an attained age outside the table, above or below it, raises
    ``ValueError`` naming the point and the age: the table cut to ages 41 to 59 leaves the
    anchor cell issued at 40 without its first rate, and the 재해사망 point issued at 55
    without its rate at 60, which the premium extension of its unpublished cell reads
    first.  The lapse table is three rates, which every policy year reads, so no read is
    beyond it.
    """
    cut = {MORT: _dropped(lambda t: (t["age"] > 59) | (t["age"] < 41))}
    model = _read_edited(tmp_path, lambda t: t, edits=cut)
    try:
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 40")
        _refused(_point(model, 10).result_cf,
                 "point_id 10: mort_table.csv has no rate at attained age 60")
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_term_kr_s_reads_it(sec_model, tmp_path, grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``Term_KR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  Each
    assumption table's numeric keys and the model point table's ``duration_mth`` are
    written as floats, and every committed point projects what the committed tables
    project, exactly: :data:`KEYED_POINTS` by default, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), PREM: as_float("issue_age", "term_y")}
    model = _read_edited(tmp_path, as_float("duration_mth"), edits=edits)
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
# The rows S is read beside, outside a class: the counting-none rows and the caps' S, each
# read by the test that needs it


# Every survivor lapsing in policy year 1: the lapse table's first-year rate at 1, on S's
# reinstatement point, under the splice's References.  Month 0's survivors all lapse, so
# entering month 1 S counts no policy and holds every one of them in its pool: the one
# month a reinstatement point counts none while its pool holds lives, since from month 2
# its reinstatements, a share of the pool every month, bring lives back into the count.
# The rows of S's month 1 and month 2, the second counting only the lives the first takes
# back (KRLIB-SEC-PLAN.md §6.1: point 8's pols_if(1) is 0.0 and its pool 0.99999).
LAPSE_YEAR_1_AT_1 = {LAPSE: _written("lapse_rate", 1.0,
                                     _key_is("segment", "in_payment_start"))}
COUNTING_NONE_POINT = 8
COUNTING_NONE_MTHS = (1, 2)


def _counting_none(tmp_path, point=COUNTING_NONE_POINT, months=COUNTING_NONE_MTHS):
    """S on ``point`` alone, :data:`COUNTING_NONE_POINT` or a variant of
    :data:`VARIANTS`, on :data:`LAPSE_YEAR_1_AT_1`'s table under :data:`SPLICED_REFS`, and
    the rows the generator builds of it at ``months``, :data:`COUNTING_NONE_MTHS`, with
    their pool: ``(s, rows, pool)``, S for the caller to close."""
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=_s_table_with_variants().loc[[point]],
                                  edits=LAPSE_YEAR_1_AT_1), name=_name("counting_none_s"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    spec = dataclasses.replace(SPEC, derived=tuple((point, d) for d in months), future=())
    rows, companions = build_sec_table(spec, s)
    return s, rows, companions[POOL]


def test_a_reinstatement_point_counting_no_policy_takes_its_lapses_back(tmp_path):
    """A point counting no policy in force at the valuation instant takes back the lapses
    its 부활 pool holds, as ``Term_KR_S`` does (JPLIB-SEC-PLAN.md §4, *Settled by Term's E
    step*; D6).

    The pool is the lives counted as the policies are, not a ratio to the count in force,
    so a point that counts 0 carries it, where a pool per policy in force would hold 0
    there and drop S's reinstatements and every premium and claim they bring.  The row of
    S's reinstatement point restated at month 1 under :data:`LAPSE_YEAR_1_AT_1`, generated
    from S and read by SEC on the same table under :data:`SPLICED_REFS`, holds that state:
    no policy in force, and month 0's lapses in its pool.  It takes them back, its count
    above 0 from ``t = 1``, and it continues S's projection from month 1 in every cell, as
    T2 compares a row (:func:`_compare`), and so does the row of month 2, which counts only
    the lives month 1 takes back.
    """
    s, rows, pool = _counting_none(tmp_path / "s")
    sec = None
    try:
        sp = _point(s, COUNTING_NONE_POINT)
        _sweep_s(sp)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, pool, LAPSE_YEAR_1_AT_1),
                            name=_name("counting_none"))
        for ref, value in SPLICED_REFS.items():
            setattr(sec.Projection, ref, value)
        table = rows.set_index("point_id")
        for d in COUNTING_NONE_MTHS:
            label = _label(table, "derived", COUNTING_NONE_POINT, d)
            p = _point(sec, label)
            if d == 1:
                held = pool[pool["point_id"] == label]
                assert p.policy_count() == 0.0
                assert len(held) == 1 and (held["lapse_pool_init"] > 0.0).all(), held
                assert p.pols_reinstate(0) > 0.0 and p.pols_if(1) > 0.0
            assert _compare(sp, p, d, SPLICE_EXEMPT) == [], d
            del p
            _release(sec, _key(sec, label))
        del sp
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()


# The mortality cap, min(q, 1.0), the accidental share's, min(acc / q, 1.0), and the
# decline's, min(d_0 jump^beta, d_max), each with its bound second (M0 item 0).  At the
# shipped tables none binds: the largest annual rate on any point read is 0.0220, the
# largest accidental share 0.169 and the elastic decline does not run (§6.1, *E — inputs,
# counts and caps*), and Data refuses a table rate past 1.  So each binds through the
# product: CAPPED's table writes the male rates from attained age 60 at 0.96, a probability
# Data accepts, and the male accidental rates from 50 at 1.0, past every table rate there;
# CAPPED_REFS raise mort_be_factor to 1.25 beside the splice's switches, which takes the
# annual rate to 1.2 from attained age 60, policy month 240 on the 갱신형 anchor, where it
# stays; the accidental share is 1, every death accidental, from attained age 50, policy
# month 120, on the anchor with the 재해사망 uplift switched on, as CAPPED_POINT reads
# it; and the 갱신 before the capped mortality, at policy month 239, jumps the premium from
# the published 21,000 won to 56,000, a decline at the splice's elasticity of 1 of 0.2 x
# 2.667 = 0.533, which the cap takes to 0.4.  S point 3 alone, in a copy of S's table.
CAPPED = {MORT: _then(
    _written("mort_rate", 0.96, lambda t: (t["sex"] == "M") & (t["age"] >= 60)),
    _written("acc_mort_rate", 1.0, lambda t: (t["sex"] == "M") & (t["age"] >= 50)))}
CAPPED_REFS = {**SPLICED_REFS, "mort_be_factor": 1.25}
CAPPED_POINT = 3
CAPPED_MTH = 12 * (60 - 40)     # the first month at attained age 60, where it passes 1
CAPPED_ACC_MTH = 12 * (50 - 40)  # the first month at attained age 50, where its share does


def _capped_s(tmp_path):
    """Term_KR_S on :data:`CAPPED_POINT` alone, its 재해사망 uplift switched on, on
    :data:`CAPPED`'s table, under :data:`CAPPED_REFS`, read from a copy of S's inputs; the
    caller closes it."""
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=_s_table().loc[[CAPPED_POINT]].assign(
                                      acc_death=1),
                                  edits=CAPPED), name=_name("capped_s"))
    for ref, value in CAPPED_REFS.items():
        setattr(s.Projection, ref, value)
    return s


def test_an_annual_mortality_an_accidental_share_and_a_decline_are_capped_in_both_models(
        tmp_path):
    """Where the annual mortality product passes 1, both models' rate is 1; where the
    accidental share passes 1, both models' share is 1; where the elastic decline passes
    ``renewal_decline_max``, both models' decline is ``renewal_decline_max``.

    On :data:`CAPPED_POINT`, on :data:`CAPPED`'s table under :data:`CAPPED_REFS`,
    ``Term_KR_S``'s product of the factor, the table rate and the class ratio passes 1 in
    month :data:`CAPPED_MTH` and stays past it to the end of the frame; its accidental
    rate passes its table rate from month :data:`CAPPED_ACC_MTH`; and its elastic decline
    at the end of the second cycle, in the month before the capped mortality, passes 0.4.
    Both models cap all three: ``mort_rate`` and the monthly rate, ``1 - (1 - q)^(1/12)``,
    are 1.0 in every capped month, the float, not the int 1, which compares equal to it,
    and S's are floats below 1 in every month before; the accidental share is 1.0 from its
    first capped month, and below it before; the decline is 0.4, the float.  So every
    policy in force at the start of the first capped month dies in it, accidentally, none
    is in force after it, and every report holds finite floats alone.

    Four rows of the point, built from S by the generator: issued at the valuation date and
    12 months after it, and restated in force in the month before the cap, opened with S's
    count and state there, each compared with S in every cell, the capped months included,
    as T1, T3 and the splice compare them, to 1e-9 relative with no absolute floor, but for
    the residuals, rounding around 0, which keep the floor of 1e-9 (USLIB-SEC-PLAN.md
    §5.1, step 6); and restated five months into the capped cycle, opened with S's state
    there and one policy, since S's count there is 0.  On each, the rate is 1.0 from its
    first capped month, every policy in force there dies in it, and the count is 0.0 after
    it.
    """
    s = _capped_s(tmp_path / "s")
    sec = None
    try:
        sp = _point(s, CAPPED_POINT)
        end = sp.proj_len()
        product = [sp.mort_be_factor * sp.mort_rate_base(t) for t in range(end)]
        cap = next(t for t in range(end) if product[t] > 1)
        assert (cap, sp.age(cap)) == (CAPPED_MTH, 60)
        after = range(cap, end)
        assert all(product[t] > 1 for t in after)
        for rate in (sp.mort_rate, sp.mort_rate_mth):
            assert all(type(rate(t)) is float and rate(t) < 1.0 for t in range(cap))
            assert [(type(rate(t)), rate(t)) for t in after] == [(float, 1.0)] * len(after)
        share = [sp.acc_mort_rate_at_age(sp.age(t)) / sp.mort_rate_at_age(sp.age(t))
                 for t in range(end)]
        acc = next(t for t in range(end) if share[t] > 1)
        assert (acc, sp.age(acc)) == (CAPPED_ACC_MTH, 50)
        assert all(sp.acc_mort_share(t) < 1.0 for t in range(acc))
        shares = [(type(sp.acc_mort_share(t)), sp.acc_mort_share(t))
                  for t in range(acc, end)]
        assert shares == [(float, 1.0)] * (end - acc)
        jump = sp.prem_pp(cap) / sp.prem_pp(cap - 1)
        assert sp.renewal_decline_base * jump ** sp.renewal_decline_beta > (
            sp.renewal_decline_max)
        decline = sp.renewal_decline_rate(cap - 1)
        assert (type(decline), decline) == (float, 0.4)
        _sweep_s(sp)
        assert sp.pols_if(cap) > 0.0 and sp.pols_death(cap) == sp.pols_if(cap)
        assert [sp.pols_if(t) for t in range(cap + 1, end)] == [0.0] * (len(after) - 1)
        spec = dataclasses.replace(
            SPEC, derived=((CAPPED_POINT, cap - 1), (CAPPED_POINT, cap + 5)),
            future=((CAPPED_POINT, 12),))
        rows, companions = build_sec_table(spec, s)
        at = rows["source_mth"] == cap + 5
        rows.loc[at, "policy_count"] = 1.0
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[POOL],
                                        edits=CAPPED), name=_name("capped"))
        for ref, value in CAPPED_REFS.items():
            setattr(sec.Projection, ref, value)
        # Each row with the month its rate is first capped, on its own clock, and the
        # exemptions of its comparison with S: none for the row S's count does not open.
        cases = ((("twin", CAPPED_POINT, 0), cap, TWIN_EXEMPT_DEFAULT | SPEC.exempt),
                 (("future", CAPPED_POINT, -12), cap + 12, FUTURE_EXEMPT),
                 (("derived", CAPPED_POINT, cap - 1), 1, SPLICE_EXEMPT),
                 (("derived", CAPPED_POINT, cap + 5), 0, None))
        for case, first, exempt in cases:
            p = _row(sec, *case)
            if exempt is not None:
                assert _mismatches(sp, p, t_offset=case[2], exempt=exempt | RESIDUALS,
                                   atol=0.0) == [], case
                others = exempt | (set(sp.cells) - RESIDUALS)
                assert _mismatches(sp, p, t_offset=case[2], exempt=others) == [], case
            capped, later = range(first, p.proj_len()), range(first + 1, p.proj_len())
            for rate in (p.mort_rate, p.mort_rate_mth, p.acc_mort_share):
                assert [(type(rate(t)), rate(t)) for t in capped] == (
                    [(float, 1.0)] * len(capped)), case
            if first > 0:
                assert (type(p.renewal_decline_rate(first - 1)),
                        p.renewal_decline_rate(first - 1)) == (float, 0.4), case
            assert p.pols_if(first) > 0.0 and p.pols_death(first) == p.pols_if(first), case
            assert p.claims(first, _code(p, "ACC_DEATH")) == p.claims(
                first, _code(p, "DEATH")), case
            assert [p.pols_if(t) for t in later] == [0.0] * len(later), case
            for report in ("result_cf", "result_pols"):
                frame = p.cells[report]()
                numbers = frame.drop(columns=[c for c in ("term_index",)
                                              if c in frame.columns])
                assert (numbers.dtypes == "float64").all(), (case, report)
                assert np.isfinite(frame.to_numpy(dtype=float)).all(), (case, report)
            del p
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()


# Each cap at its bound and one float either side of it, as (the cap, the table's edits,
# the Reference moved, the call on the twin of an S point, the S point, and (the
# Reference's value, the call's) one float inside the cap, at it and one float past it).
# The mortality cap: the male rate at attained age 40, point 1's at issue, written at 0.5,
# so that mort_be_factor at 2.0 takes the product to exactly 1.0, the standard class's
# ratio being 1.0, and one float either side of 2.0 takes it one float either side of 1.0,
# a product by 0.5 being exact.  The decline's cap: at the shipped renewal_decline_beta of
# 0 the elastic decline is renewal_decline_base times 1.0, 0.2, at the end of the 갱신형
# anchor's first cycle, policy month 119, and renewal_decline_max is put one float above
# 0.2, at it, and one float below it.
CAP_EDGES = [
    ("the mortality cap, min(q, 1.0)", {MORT: _written("mort_rate", 0.5, _mort("M", 40))},
     "mort_be_factor", ("mort_rate", (0,)), 1,
     ((math.nextafter(2.0, 0.0), math.nextafter(1.0, 0.0)), (2.0, 1.0),
      (math.nextafter(2.0, 3.0), 1.0))),
    ("the decline's cap, min(d_0 jump^beta, d_max)", None, "renewal_decline_max",
     ("renewal_decline_rate", (119,)), 3,
     ((math.nextafter(0.2, 1.0), 0.2), (0.2, 0.2),
      (math.nextafter(0.2, 0.0), math.nextafter(0.2, 0.0)))),
]


@pytest.mark.parametrize("cap, edits, ref, call, s_point, cases", CAP_EDGES,
                         ids=[c[0] for c in CAP_EDGES])
def test_each_cap_is_held_at_its_bound_and_one_float_either_side(tmp_path, cap, edits, ref,
                                                                 call, s_point, cases):
    """A cap keeps a value one float inside it, and gives its bound at the bound and one
    float past it (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    On :data:`CAP_EDGES`' inputs, the value each cap bounds is one float inside the bound,
    exactly the bound, and one float past it, as the Reference moves, set on a model read
    for the test before each read: the mortality rate is the product one float below 1.0,
    and 1.0 at and one float past it; the decline is 0.2 below a cap one float above it,
    and the cap at and one float past it.  Each is the float.  A cap compared with an
    offset, or one that kept the value at the bound only by a strict test that returns
    another number past it, would part at one of the three.
    """
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        cell, args = call
        label = _label(_committed(), "twin", s_point, 0)
        for value, want in cases:
            setattr(model.Projection, ref, value)
            got = _point(model, label).cells[cell](*args)
            assert (type(got), got) == (float, want), (value, got)
    finally:
        _release_all(model)
        model.close()


# The accidental share's cap at its bound and one float either side of it, which no
# Reference moves: the male rates at attained age 55, the 재해사망 point's at issue, the
# table rate written at 0.5 and the accidental rate one float below it, at it and one float
# above it, so that the share is one float below 1.0, exactly 1.0 and one float above it
# before the cap, a division by 0.5 being exact.
ACC_EDGES = [(math.nextafter(0.5, 0.0), math.nextafter(1.0, 0.0)), (0.5, 1.0),
             (math.nextafter(0.5, 1.0), 1.0)]


@pytest.mark.parametrize("acc, want", ACC_EDGES, ids=["below", "at", "past"])
def test_the_accidental_share_s_cap_is_held_at_its_bound_and_one_float_either_side(
        tmp_path, acc, want):
    """The accidental share keeps a value one float below 1, and gives 1.0 at 1 and one
    float past it (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    ``acc_mort_share`` is ``min(acc / q, 1.0)`` on the table basis, its bound second: on
    the 재해사망 point, issued at 55, with the table's rate at 55 written at 0.5 and its
    accidental rate one float below, at and one float above it (:data:`ACC_EDGES`), the
    share at ``t = 0`` is the float one below 1.0, 1.0, and 1.0.
    """
    edits = {MORT: _then(_written("mort_rate", 0.5, _mort("M", 55)),
                         _written("acc_mort_rate", acc, _mort("M", 55)))}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        got = _row(model, "twin", 10, 0).acc_mort_share(0)
        assert (type(got), got) == (float, want), (acc, got)
    finally:
        _release_all(model)
        model.close()


def _nan_rate(x):
    """An accidental rate of NaN at every age: the formula a test puts in place of
    ``acc_mort_rate_at_age``'s, read in the Space's namespace."""
    return float("nan")


# A NaN sent to each bound written with its bound second, as (the bound, the Reference that
# feeds it, set to NaN on a model read for the test before it computes anything, or the
# cell whose formula is replaced by one that returns NaN, the S point whose twin reads it,
# and the calls that must give the float NaN).  The mortality cap reads mort_be_factor; the
# decline's cap reads renewal_decline_beta, through the jump's power, at the 갱신형
# anchor's first boundary month; and the accidental share's cap reads the accidental rate,
# which no accepted input makes NaN, Data refusing a NaN in the table, so its formula is
# replaced, on the 재해사망 point.  A bound written first would turn each NaN into the
# bound: a blank input read as certain death, as every death accidental, or as the
# decline's cap.  This form runs compiled unchanged, since a compiled ItemSpace takes the
# References when it is made (USLIB-SEC-PLAN.md §5.1, step 6, precised at M12).
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", "mort_be_factor", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (239,)), ("pols_if", (1,))]),
    ("the decline's cap, min(d_0 jump^beta, d_max)", "renewal_decline_beta", 3,
     [("renewal_decline_rate", (119,)), ("pols_if", (120,))]),
    ("the accidental share's cap, min(acc / q, 1.0)", _nan_rate, 10,
     [("acc_mort_share", (0,)), ("claims", (0, "ACC_DEATH"))]),
]


@pytest.mark.parametrize("bound, ref, s_point, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, ref, s_point, calls):
    """A NaN that reaches a bound written second stays NaN, and is not read as the bound.

    ``min`` keeps its first argument unless a later one compares smaller, in modelx and
    compiled alike, and no comparison with NaN holds, so with its bound first each would
    turn a NaN into the bound.  Each is written with its bound second (:data:`NAN_BOUNDS`),
    as ``Term_KR_S`` writes them since M0: the Reference that feeds it is set to NaN, or the
    accidental rate's formula replaced by NaN, on a model read for the test, and every call
    must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        if callable(ref):
            model.Projection.cells["acc_mort_rate_at_age"].formula = ref
        else:
            setattr(model.Projection, ref, float("nan"))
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


# Each check, its residual, and the formulas that make the residual NaN at the first and
# at the last index of the check's own range: each of the five reads its residual over the
# frame, t = 0 to proj_len() - 1 (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid"),
          ("check_lapse_pool", "check_lapse_pool_resid"),
          ("check_pols_payer", "check_pols_payer_resid"),
          ("check_prem_level", "check_prem_level_resid"),
          ("check_net_cf", "check_net_cf_resid"))

# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN in some month of their own): a
# NaN best-estimate factor, which the mortality cap keeps NaN (NAN_BOUNDS), so that every
# count is NaN and every check of the counts and the cash flows with it; and a NaN and an
# infinite expense inflation, which no refusal reads and which reach the expenses alone:
# from the valuation date's first anniversary each makes the maintenance expense NaN or
# infinite, and so the cash flow statement's residual NaN, inf - inf where the expense is
# infinite, and every check of the counts holds.  Before it the power is 1, NaN to the
# power 0 among them.  No input the frame accepts reaches the premium level's residual, a
# per-policy premium the tables give.  The infinite inflation, the second value of the
# inflation whose NaN runs by default, runs on the full grid (KR6).
NAN_INPUTS = [
    ("a NaN mortality factor", {"mort_be_factor": math.nan}, 1,
     ("check_pols_roll_fwd", "check_lapse_pool", "check_pols_payer", "check_net_cf")),
    ("a NaN expense inflation", {"inflation_rate": math.nan}, 1, ("check_net_cf",)),
    ("an infinite expense inflation", {"inflation_rate": math.inf}, 1, ("check_net_cf",)),
]
NAN_INPUTS_FULL = frozenset({"an infinite expense inflation"})


def _check_args(p, check):
    """The arguments ``check`` reads its residual at on ``p``: every month of the frame,
    ``t = 0`` to ``proj_len() - 1``, for each of the five."""
    return [(t,) for t in range(p.proj_len())]


@pytest.mark.parametrize(
    "case, refs, s_point, failing",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in NAN_INPUTS_FULL else ())
     for c in NAN_INPUTS])
def test_no_check_passes_a_residual_that_is_not_a_number(case, refs, s_point, failing):
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its months, and no comparison with NaN
    holds, so a NaN residual fails it, as ``Term_KR_S``'s does; none writes a bound first,
    ``max(0.0, ...)``, that would lose a NaN before it.  Three inputs the frame accepts
    make a residual NaN (:data:`NAN_INPUTS`), a NaN mortality factor and a NaN and an
    infinite expense inflation, the last on the full grid, each set on a model read for the
    test before it computes anything.  On the twin of S's point, each check named there
    finds its residual NaN in some month it reads (:func:`_check_args`) and is the bool
    False; every other check, whose residual the input does not reach, stays the bool True,
    the premium level's, which no input the frame accepts reaches, among them, and so does
    every check on the shipped References.
    :func:`test_a_check_fails_a_residual_that_is_not_a_number` holds every check with its
    residual NaN at the first and at the last index of its range, the premium level's among
    them.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_check"))
    shipped = mx.read_model(model_path(SEC), name=_name("nan_check_shipped"))
    try:
        for name, value in refs.items():
            setattr(model.Projection, name, value)
        p = _row(model, "twin", s_point, 0)
        q = _row(shipped, "twin", s_point, 0)
        for check, resid in CHECKS:
            assert q.cells[check]() is True, check
            nan = any(math.isnan(p.cells[resid](*args)) for args in _check_args(p, check))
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


@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its range, which no NaN passes, as
    ``Term_KR_S``'s is; but no input the frame accepts gives the premium level a NaN
    residual, so each residual's formula is replaced, on a model read for the test, by one
    that is NaN at one index and 0 at every other: the first of the check's own range,
    ``t = 0``, then its last, ``proj_len() - 1`` (the range :func:`_check_args`'s).  On
    every committed point the residual is NaN at that index and at no other of the range,
    and the check is the bool False each time, where with its own formula it is True.  A
    check that asked whether any residual was past its tolerance, ``not abs(r) > tol``,
    would pass NaN, and a loop that stopped a month short, or started one late, would pass
    the month it skips.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in (_nan_at_the_first_month, _nan_in_the_last_month):
            model.Projection.cells[resid].formula = formula
            for key in point_keys(model):
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, check)
                index = args[0] if formula is _nan_at_the_first_month else args[-1]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](*index)), where
                assert sum(math.isnan(p.cells[resid](*a)) for a in args) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                del p, shipped
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


def _nan_decline_at_a_boundary(t):
    """A decline of NaN in the 갱신형 anchor's first boundary month, 119, 0.2 in its other
    boundary months, and 0 elsewhere: a formula put in place of
    ``renewal_decline_rate``'s."""
    if t == 119:
        return float("nan")
    return 0.2 if (t + 1) % 120 == 0 and t < 479 else 0.0


def _nan_decline_off_a_boundary(t):
    """The shipped decline, 0.2 in the boundary months, but NaN at ``t = 0``, no
    boundary."""
    if t == 0:
        return float("nan")
    return 0.2 if (t + 1) % 120 == 0 and t < 479 else 0.0


def _nan_waived_at_a_reset(t):
    """A waived share of NaN at ``t = 120``, the second cycle's first month, and 0
    elsewhere: a formula put in place of ``wop_waived_frac``'s."""
    return float("nan") if t == 120 else 0.0


def _nan_waived_at_issue(t):
    """A waived share of NaN at ``t = 0``, the first cycle's first month, and 0
    elsewhere."""
    return float("nan") if t == 0 else 0.0


# The two checks that read no residual, each with the cell whose formula is replaced and
# the formulas that make it NaN in a month the check reads, on the 갱신형 anchor's twin.
NAN_STATES = [
    ("check_decline_timing", "renewal_decline_rate", _nan_decline_at_a_boundary),
    ("check_decline_timing", "renewal_decline_rate", _nan_decline_off_a_boundary),
    ("check_waiver_reset", "wop_waived_frac", _nan_waived_at_a_reset),
    ("check_waiver_reset", "wop_waived_frac", _nan_waived_at_issue),
]


@pytest.mark.parametrize("check, cell, formula", NAN_STATES,
                         ids=[f"{c[0]}-{c[2].__name__}" for c in NAN_STATES])
def test_a_check_with_no_residual_fails_a_state_that_is_not_a_number(check, cell, formula):
    """``check_decline_timing`` and ``check_waiver_reset`` fail a decline or a waived share
    that is NaN in a month they read (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    ``Term_KR_S``'s decline check compared ``d > 0`` with the boundary, which a NaN decline
    passes outside a boundary, and its waiver check failed ``abs(u) > tol``, which a NaN
    share passes; each is written here so that NaN fails it.  On the 갱신형 anchor's twin,
    each cell's formula is replaced by one that is NaN in one month the check reads
    (:data:`NAN_STATES`): a decline NaN in a boundary month and off one, a waived share NaN
    in a cycle's first month, the first's and the second's; with the formulas' other values
    the shipped ones, the check is True, and with the NaN it is the bool False.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_state"))
    try:
        p = _row(model, "twin", 3, 0)
        assert p.cells[check]() is True
        del p
        _release_all(model)
        model.Projection.cells[cell].formula = formula
        p = _row(model, "twin", 3, 0)
        assert p.cells[check]() is False
        del p
    finally:
        _release_all(model)
        model.close()


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 123 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(123, 100, -1))


def _extract():
    """The committed table and pool as an administration extract would hold them: without
    the generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    relabel = dict(zip(extract.index, EXTRACT_LABELS))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    pool = _committed_pool()
    pool["point_id"] = pool["point_id"].map(relabel)
    return extract, pool


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The 갱신형 anchor valued at 130 is in policy year 11, its second cycle,
    at attained 보험나이 50 at ``t = 0``, has 350 months of cover left, and is on the books
    from ``t = 0`` with no new business; its next 갱신 falls at ``t = 110``, policy month
    240.  The same point issued 13 months on has nothing in force and nothing to do before
    ``t = 13``, and a frame of 493 months.  The anchor cell in its last covered month has a
    one-month frame, at whose end every survivor matures, so that nothing is carried into
    ``t = 1``, as S carries nothing into its ``pols_if(240)``.  A timing the model does not
    know is refused rather than answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 239)] == [0, 1, 239]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (240, 240)
    old = _row(sec_model, "derived", 3, 130)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0), old.term_index(0)) == (
        130, 11, 50, 2)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (350, 0, 0.0)
    assert old.is_active(349) and not old.is_active(350)
    assert (old.term_index(109), old.term_index(110)) == (2, 3)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
    fut = _row(sec_model, "future", 3, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 493)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 239)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 59, 20)
    bef_nb, aft = _code(last, "BEF_NB"), _code(last, "AFT_DECR")
    assert last.pols_maturity(0) == last.pols_if_at(0, aft) + last.pols_reinstate(0) > 0.0
    assert last.pols_if_at(1, bef_nb) == 0.0 == last.pols_if(1)
    assert last.pols_if_at(2, bef_nb) == 0.0
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """120,000 won and 60% of the first cycle's annualized premium per policy issued, in
    the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``120,000 * policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every
    other month, to 1e-9, and the commission beyond its renewal part and the commission at
    갱신 is ``comm_init_pp() * policy_count()`` there and 0 elsewhere: the twins of S's new
    business bear both at ``t = 0``, the point issued 13 months on at ``t = 13``, and the
    points already in force never, though on the valuation clock their row 0 is ``t = 0``.
    ``Term_KR_S`` charges both at ``t = 0`` on the count in force there, which on a point
    issued at the valuation date is the issued count, so the twins agree with S at any
    count.  ``comm_init_pp()`` reads the first cycle's premium at today's scale, which on
    the 갱신형 anchor issued 13 months on is its first cycle's, 9,000 won.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -table.at[point_id, "duration_mth"]
        acq = [p.expenses(t) - p.expense_maint * p.inflation_factor(t) * p.pols_if(t)
               for t in ts]
        assert acq == pytest.approx([p.expense_acq * p.policy_count() if t == issue
                                     else 0.0 for t in ts], abs=1e-9), point_id
        renew = [p.comm_renewal_rate * p.premiums(t) if p.duration_mth(t) >= 12 else 0.0
                 for t in ts]
        init = [p.commissions(t) - renew[t] - p.comm_new_term(t) for t in ts]
        assert init == pytest.approx([p.comm_init_pp() * p.policy_count() if t == issue
                                      else 0.0 for t in ts], abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id
    fut = _row(sec_model, "future", 3, -13)
    assert fut.comm_init_pp() == 0.6 * (12.0 * 9000.0) == 0.6 * fut.prem_pp(13)


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts at policy month 12, wherever the frame opens.

    ``Term_KR_S`` tests ``t >= 12``, which is the policy's twelfth month only on a point
    issued at ``t = 0``.  On the anchor cell valued at 130, renewal commission is paid from
    ``t = 0``; on the 갱신형 anchor issued 13 months on, from ``t = 25``, its first
    anniversary, and not at ``t = 14 .. 24``, though they are past the valuation date's
    twelfth month.
    """
    old, fut = _row(sec_model, "derived", 1, 130), _row(sec_model, "future", 3, -13)
    assert old.commissions(0) == pytest.approx(0.03 * old.premiums(0), rel=1e-12)
    assert all(fut.commissions(t) == 0.0 for t in range(14, 25))
    assert fut.premiums(25) > 0.0
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-12)


def test_the_premium_stops_at_the_end_of_payment_on_the_policy_clock(sec_model):
    """The premium is payable to 납입완료, policy month ``12 n_p``, wherever the frame opens.

    ``Term_KR_S``'s ``prem_payable(t)`` tests ``t < 12 n_p``, the policy's months only on a
    point issued at ``t = 0``.  The shortened payer valued at 130, ten months past its
    10년납, pays nothing in its frame, though its premium is carried, and its waived share,
    were the module on, is held at 0 there; the 세만기 20년납 payer valued at 235 pays for
    its last five paying months, ``t = 0 .. 4``, policy months 235 to 239, and nothing from
    ``t = 5``; their twins pay to policy months 119 and 239.
    """
    paid_up = _row(sec_model, "derived", 5, 130)
    assert paid_up.premium_held(0) and paid_up.premium_mth_pp(0) == 6620.0
    assert all(paid_up.prem_payable(t) == 0.0 and paid_up.premiums(t) == 0.0
               for t in range(paid_up.proj_len()))
    paying = _row(sec_model, "derived", 9, 235)
    assert [paying.prem_payable(t) for t in range(7)] == [1.0] * 5 + [0.0] * 2
    assert paying.premiums(4) > 0.0 == paying.premiums(5)
    for s_point, last in ((5, 119), (9, 239)):
        twin = _row(sec_model, "twin", s_point, 0)
        assert (twin.prem_payable(last), twin.prem_payable(last + 1)) == (1.0, 0.0), s_point


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, term {p.term_index(0)}, "
            f"boheom nai {p.age(0)}, {p.pols_if(0):.6f} in force")


HEADER = ("Term_KR_SEC - jeonggi boheom (level term life), KRW, monthly grid, boheom nai, "
          "t = 0 the valuation date")
ANCHOR = ("M40 bi-gaengsin (non-renewable) 20-year term, jeongi-nap (whole-term pay), "
          "sunsu bojanghyeong (pure protection), standard class, cover 100,000,000 KRW, "
          "ceiling boundary")
GAENGSIN = ("M40 gaengsin (renewable) 10-year cycles to boheom nai 80, jeongi-nap "
            "(whole-term pay), sunsu bojanghyeong (pure protection), standard class, cover "
            "100,000,000 KRW, ceiling boundary, waiver")


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed in the table and the pool together, every point projects
    what the committed table projects, in ``result_cf`` and ``result_pols``, to 1e-12, and
    ``run_sec.py``, run beside that extract, prints the point without saying where it came
    from.  On every shipped row in force ``source_mth`` equals ``duration_mth``, so a
    formula that read the one for the other would pass every test that leaves
    ``duration_mth`` as generated.  And a refusal names the extract's label.
    """
    extract, pool = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract, pool)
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
    label = extract.index[extract["policy_id"] == "KR-TL-0001-M130"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 130).pols_if(0)
    assert out.splitlines()[:3] == [
        HEADER,
        f"model point {label}: KR-TL-0001-M130 - {ANCHOR}",
        f"at the valuation date: in force 130 months: policy year 11, term 1, boheom nai "
        f"50, {count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "KR-TL-0001-M239"][0]
    moved = _set("duration_mth", [last], 241)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, pool),
                          name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 241 is at or past the end of cover, "
                 f"policy month 240")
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


def _page_tables():
    """The model's own tables, ``{file: (the committed table, its malformed cases)}``."""
    return {TABLE: (_committed(), MALFORMED),
            POOL: (_committed_pool(), MALFORMED_POOL)}


def _page_folder(tmp_path, tables, drop):
    """A copy of the product directory whose own tables are the committed ones of
    ``tables`` without the columns ``drop`` names, ``{file: [column]}``, ``run_sec.py``
    beside the model; its SEC folder."""
    reduced = {file: table.drop(columns=drop.get(file, []))
               for file, (table, _) in tables.items()}
    folder = _sec_inputs(tmp_path, reduced[TABLE], reduced[POOL])
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own tables that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name, :data:`MALFORMED`'s for the
    model point table and :data:`MALFORMED_POOL`'s for the pool, each case's edit taking its
    column out of the committed file.  They are the columns the page names, table by table,
    in the file's order, and each count word of a list numbers the names after it there.  No
    formula of the model, the checks' among them, names one of them as a string constant,
    and ``run_sec.py`` names, of them, those the page says its report reads and no other,
    the page saying of each once whether the report reads it.  Read on the committed tables
    without every column the page names, the model answers every ``Data`` cell that takes no
    argument and projects its first point in force.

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
                head = done.stdout.decode(errors="replace").splitlines()[1]
                assert "(S's " not in head, (tag, mode, head)
            else:
                assert done.returncode != 0, (tag, mode)
                assert said[0] in [f"KeyError: '{c}'" for c in missing], (tag, mode, said)


def test_run_sec_prints_a_point_and_the_block(sec_model):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "jeonggi boheom", the renewal structures "gaengsin" and "bi-gaengsin", the
    age basis "boheom nai", amounts in KRW, as ``run.py`` prints ``Term_KR_S``.  The
    numbers are the model's.  The anchor cell, the runner's default, with its lines at the
    valuation date, each asserted whole, so that a longer number cannot pass for the one
    asserted, and its first twelve rows of cash flows and counts.  Point 7, the 세만기
    point with the acceleration; point 15, the 갱신형 anchor restated in force at S's
    month 130, with its premium carried; and point 23, to be issued 13 months on: each with
    the lines that say where its row came from and where it stands, which only the
    committed table's generator columns can say.  And the block: a line for each of the 23
    points, in table order, its first twelve rows, which must be the committed points'
    frames summed row by row, as this test sums them, and those frames summed into
    projection years, each year's count the one in force in its first month.  Nothing else
    runs the runner on the committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER,
        f"model point 1: KR-TL-0001 (S's KR-TL-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 240 months from the valuation date (t = 0..239); cover ends at policy "
        "month 240"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    count = _row(sec_model, "derived", 3, 130).pols_if(0)
    for point_id, lines in (
            ("7", [HEADER,
                   "model point 7: KR-TL-0007 (S's KR-TL-0007) - M65 bi-gaengsin "
                   "(non-renewable) 15-year term to boheom nai 80, jeongi-nap (whole-term "
                   "pay), sunsu bojanghyeong (pure protection), standard class, cover "
                   "30,000,000 KRW, ceiling boundary, acceleration",
                   "at the valuation date: issued at the valuation date, t = 0"]),
            ("15", [HEADER,
                    f"model point 15: KR-TL-0003-M130 (S's KR-TL-0003 at its month 130) - "
                    f"{GAENGSIN}",
                    f"at the valuation date: in force 130 months: policy year 11, term 2, "
                    f"boheom nai 50, {count:.6f} in force",
                    "proj_len = 350 months from the valuation date (t = 0..349); cover "
                    "ends at policy month 480",
                    "premium at t = 0: 21,000 KRW/month, the term under way's, carried"]),
            ("23", [HEADER,
                    f"model point 23: KR-TL-0003-F13 (S's KR-TL-0003, issued 13 months on) "
                    f"- {GAENGSIN}",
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


# run_sec.py run as though it sat at /m/products/term_life, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/term_life/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is jplib Term's as it stands, ``--cython``, ``--build`` and ``_tool()``
    included (JPLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changed nothing
    in it.  ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its
    root, beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the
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


# What only Term_KR_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.Term_KR_S\.|``t`` counts \*\*policy months\*\*"
                   r"|``t = 0`` is the first policy month"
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
# Beside S: T6, result_pols, the committed rows, K14's history tests and the clocks of
# inflation and current_term.  Every test that reads S as shipped, swept, is in this class,
# whose fixture it is, so that S is closed as it ends (s_model).

# The K14 premium test's column: the premium of the 갱신형 anchor's second cycle written
# as though that cycle had been priced on a scale 2,000 won dearer than today's, 23,000
# won a month against the 21,000 the shipped tables give it, the published male 50
# ten-year cell [S7] (KRLIB-SEC-PLAN.md §6.1, *E — the opening state*).
HELD_PREMIUM = 23000.0

# The scale the K14 repricing test sets at the valuation date: every rate of the premium
# table raised by a tenth.
REPRICED = 1.10

# The 적용이율 the K14 pricing-rate test sets at the valuation date, where 2.5% ships: the
# shortened payer's premium, its 10년납 uplift priced at it, would be 6,350 won, not the
# 6,620 its policy was priced at (§6.1).
PRICING_RATE = 0.035

# The S point and month restated by the count-issued test: the reinstatement point in its
# eleventh policy year, committed point 20, whose pool reinstates.
ISSUED_TWICE = (8, 125)


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, K14's history tests, the
    premiums paid, ``current_term`` and inflation: the tests that read ``s_model``."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` and ``lapse_pool_sec.csv`` are what Term_KR_S and
        its table generate today.

        Every row and column, the text cells, the two opening-state columns and the pool's
        vintages included: an edit to an S row the table copies or derives from, or to an S
        formula a row's state is read from, fails here until ``python
        tools/gen_sec_points.py Term_KR_SEC`` regenerates them, in the same commit.  Text
        and integers compare exactly, and a float by its value, to 1e-12, because the text
        the writer picks for a computed float depends on the platform's parser (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_the_generator_counts_as_s_counts(self, s_model, tmp_path):
        """Generated from S counting 2 policies issued on a point, the counted columns are
        twice S's at 1, and the per-policy ones the same.

        S counts 1.0 issued on every shipped point, so a generator that wrote a count, or
        the pool's lives, read per policy, or a premium or a share scaled by the count,
        would match every committed row.  Here S's point :data:`ISSUED_TWICE` counts 2.0
        issued, in a copy of S's table, and its row restated at the same month is generated
        from it and from the committed S: its ``policy_count`` and its pool's
        ``lapse_pool_init`` are twice the committed S's, and its premium and its waived
        share the same, bit for bit, a count of 2 scaling S's numbers exactly.
        """
        point, month = ISSUED_TWICE
        table = _s_table().loc[[point]].assign(pols_if_init=2.0)
        twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                              name=_name("issued_twice"))
        try:
            spec = dataclasses.replace(SPEC, derived=((point, month),), future=())
            rows = {}
            for key, s in (("one", s_model), ("two", twice)):
                table, companions = build_sec_table(spec, s)
                row = table[table["source_mth"] == month].iloc[0]
                pool = companions[POOL]
                own = pool[pool["point_id"] == row["point_id"]]
                rows[key] = (row, own.sort_values("lag"))
        finally:
            _release_all(twice)
            twice.close()
        (one, pool_one), (two, pool_two) = rows["one"], rows["two"]
        assert len(pool_one) == 36 and (pool_one["lapse_pool_init"] > 0.0).all()
        assert two["policy_count"] == 2.0 * one["policy_count"]
        assert two["premium_mth_pp_init"] == one["premium_mth_pp_init"] == 15640.0
        assert two["wop_waived_frac_init"] == one["wop_waived_frac_init"]
        assert list(pool_two["lapse_pool_init"]) == list(2.0 * pool_one["lapse_pool_init"])

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the
        spec's exempt), so it is compared here, on every twin, issued at the valuation date.
        Every column S's report has agrees, to 1e-9 with no absolute floor, frames ending
        together, and ``pols_new_biz`` holds the count in the issue month and 0 in every
        other.  The counts and rates carry no inflation, so the shipped assumptions serve.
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
        11): the twelve derived rows from their months, and the row issued 13 months on
        from S's issue month, all to 1e-9 relative with no absolute floor but on the
        residuals, every cell but those expense inflation moves (:func:`_continues_s`),
        which the inflation test holds.
        """
        table = sec_model.Data.model_point_table()
        found = []
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            month = int(table.at[point_id, "source_mth"])
            if kind == "twin":
                continue
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_model.Data.model_point_table().index[
                s_model.Data.model_point_table()["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), _point(sec_model, point_id), month)]
        assert not found, found[:20]

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_the_premium_of_the_term_under_way_is_read_from_the_model_point(self, sec_model,
                                                                            tmp_path):
        """The premium of the 보험기간 under way is history, read and not recomputed
        (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.1, *E — the opening state*).

        ``Term_KR_S`` prices every cycle from today's ``prem_rate_table.csv``,
        ``rate_class_table.csv``, ``prem_int_rate`` and, past the published cells, today's
        ``mort_table.csv``, so a model that dropped the column and did the same would pass
        the splice, since S and the splice recompute alike.  But the premium of a cycle was
        fixed when the cycle began, at the scale then in force, and rate cards are
        repriced.  So the 갱신형 anchor valued at 130, in its second cycle, is projected
        with a premium the shipped scale does not give, :data:`HELD_PREMIUM`, 23,000 won
        against the shipped 21,000, the figures worked by hand:

        * every month of the cycle under way, ``t = 0 .. 109``, policy months 130 to 239,
          pays 23,000 won, 9.52% more than S's 21,000, the annualized 276,000, and
          ``premiums(t)`` is 23,000 won on the payers;
        * the renewal commission, 3% of the premiums, is ``0.03 x 23,000`` won on each
          payer in those months, where today's scale would pay 3% of 21,000, 8.7% short;
        * the next cycle, from ``t = 110``, policy month 240, attained 보험나이 60, is
          priced at today's scale: the published male 60 ten-year cell, 56,000 won [S7],
          and its renewal commission is 3% of 56,000 won on each payer;
        * with the elasticity at 0.5, the decline at the cycle's end, ``t = 109``, divides
          the renewed premium by the one carried: ``0.2 x (56,000 / 23,000)^0.5 =
          0.3120758``, where the shipped column's ``0.2 x (56,000 / 21,000)^0.5 =
          0.3265986`` (§6.1: 0.3121 against 0.3266, both below ``renewal_decline_max``,
          0.4);
        * the commission at issue, charged on new business alone, reads cycle 1's premium
          at today's scale, 9,000 won, and is unmoved, and so is everything before the
          cycle's end but the premiums and what they carry: the counts at ``t = 0 .. 109``.
        """
        row = _label(_committed(), "derived", 3, 130)
        model = _read_edited(tmp_path, _set("premium_mth_pp_init", [row], HELD_PREMIUM))
        shipped = mx.read_model(model_path(SEC), name=_name("beta_shipped"))
        try:
            q, p = _point(model, row), _point(sec_model, row)
            assert p.premium_mth_pp_init() == 21000.0 == p.premium_mth_pp_k(2)
            assert q.comm_renewal_rate == 0.03
            for t in (0, 50, 109):
                assert q.premium_held(t) and q.premium_mth_pp(t) == HELD_PREMIUM, t
                assert q.prem_pp(t) == 276000.0, t
                assert q.premiums(t) == pytest.approx(HELD_PREMIUM * q.pols_payer(t),
                                                      rel=1e-15), t
                assert q.commissions(t) == pytest.approx(
                    0.03 * HELD_PREMIUM * q.pols_payer(t), rel=1e-15), t
                assert q.pols_if(t) == p.pols_if(t), t
            assert HELD_PREMIUM / p.premium_mth_pp(0) == pytest.approx(1.095238, rel=1e-6)
            assert 21000.0 / HELD_PREMIUM - 1.0 == pytest.approx(-0.087, abs=5e-4)
            assert not q.premium_held(110) and q.premium_mth_pp(110) == 56000.0
            for t in (110, 229):
                assert q.premium_mth_pp(t) == 56000.0, t
                assert q.commissions(t) == pytest.approx(
                    0.03 * 56000.0 * q.pols_payer(t), rel=1e-15), t
            assert q.comm_init_pp() == p.comm_init_pp() == 0.6 * (12.0 * 9000.0)
            for each in (model, shipped):
                _release_all(each)
                each.Projection.renewal_decline_beta = 0.5
            q, r = _point(model, row), _point(shipped, row)
            assert q.renewal_decline_rate(109) == pytest.approx(
                0.2 * (56000.0 / HELD_PREMIUM) ** 0.5, rel=1e-12)
            assert q.renewal_decline_rate(109) == pytest.approx(0.3120758, rel=1e-7)
            assert r.renewal_decline_rate(109) == pytest.approx(
                0.2 * (56000.0 / 21000.0) ** 0.5, rel=1e-12)
            assert r.renewal_decline_rate(109) == pytest.approx(0.3265986, rel=1e-7)
            del q, p, r
        finally:
            for each in (shipped, model):
                _release_all(each)
                each.close()

    def test_the_acceleration_deducts_the_premium_carried(self, sec_model, tmp_path):
        """The 선지급 payment deducts the premium the point carries, not today's (K14;
        JPLIB-SEC-PLAN.md §4, *Decided at the review of M7*, its second item).

        Each cell that reads the premium of the term under way is held by value: the
        acceleration's payout deducts twelve months of the month's premium [S2 제4조제6항],
        which on a point in force is the column's.  On the 세만기 20년납 payer valued at 235,
        its acceleration at the cap, 50,000,000 won of its 200,000,000, its carried 109,490
        won is today's scale too, so the column is written 120,000 won: in each of its last
        five paying months, ``t = 0 .. 4``, the payout is ``A v - 12 x 120,000 x (A / SA)
        v^(1/2)``, ``v = 1 / 1.025``, and past 납입완료, from ``t = 5``, ``A v``, no premium
        falling due; the shipped column's payout is the same with 109,490.
        """
        row = _label(_committed(), "derived", 9, 235)
        model = _read_edited(tmp_path, _set("premium_mth_pp_init", [row], 120000.0))
        try:
            q, p = _point(model, row), _point(sec_model, row)
            a, sa, v = 50000000.0, 200000000.0, 1.0 / 1.025
            assert (q.accel_amount(), q.sum_assured()) == (a, sa)
            for t in (0, 4):
                assert q.accel_payout_pp(t) == pytest.approx(
                    a * v - 12.0 * 120000.0 * (a / sa) * v ** 0.5, rel=1e-15), t
                assert p.accel_payout_pp(t) == pytest.approx(
                    a * v - 12.0 * 109490.0 * (a / sa) * v ** 0.5, rel=1e-15), t
            assert q.accel_payout_pp(5) == p.accel_payout_pp(5) == pytest.approx(a * v,
                                                                                rel=1e-15)
            del q, p
        finally:
            _release_all(model)
            model.close()

    def test_a_scale_repriced_at_the_valuation_date_reaches_back_over_no_month_of_the_term(
            self, tmp_path):
        """A rate card repriced at the valuation date prices the renewals from it on alone
        (K14; D6).

        The premium table is today's scale, an assumption from the valuation date on.
        Raised by a tenth, the 갱신형 anchor valued at 130 still pays the premium its second
        cycle was priced at, 21,000 won, to the cycle's end at ``t = 109``, where
        ``Term_KR_S``'s form would pay ``21,000 x 1.1 = 23,100`` from ``t = 0``; and its
        third cycle, from ``t = 110``, is priced on the repriced scale, ``56,000 x 1.1 =
        61,600``.  The anchor valued at 120, in the first month of its second cycle, carries
        no premium, the 갱신 being month 0's event (D6, precised at uslib's M7), and pays
        the repriced 23,100 from ``t = 0``, rounded half up to 10 won.  The anchor cell
        valued at 130, a 비갱신형 term, pays its 15,080 won to its end.
        """
        repriced = {PREM: lambda t: t.assign(
            prem_mth_per_100m=t["prem_mth_per_100m"] * REPRICED)}
        model = _read_edited(tmp_path, lambda t: t, edits=repriced)
        try:
            held = _row(model, "derived", 3, 130)
            assert [held.premium_mth_pp(t) for t in (0, 109)] == [21000.0, 21000.0]
            assert held.premium_mth_pp(110) == float(int(56000 * REPRICED / 10 + 0.5) * 10)
            assert held.premium_mth_pp(110) == 61600.0
            renewed = _row(model, "derived", 3, 120)
            assert not renewed.premium_held(0) and renewed.premium_mth_pp_init() == 0.0
            assert renewed.premium_mth_pp(0) == float(int(21000 * REPRICED / 10 + 0.5) * 10)
            assert renewed.premium_mth_pp(0) == 23100.0
            anchor = _row(model, "derived", 1, 130)
            assert {anchor.premium_mth_pp(t) for t in range(anchor.proj_len())} == {15080.0}
            del held, renewed, anchor
        finally:
            _release_all(model)
            model.close()

    def test_a_premium_at_a_half_of_10_won_is_rounded_up(self, tmp_path):
        """A premium whose figure falls at a half of 10 won is rounded half up, as
        ``Term_KR_S`` rounds it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*).

        The anchor cell female, S point 2, at 50,000,000 won: ``8,010 x 50,000,000 /
        100,000,000 = 4,005.0`` won exactly, the published 8,010 won a month [S12] at half
        its cover, which half up gives 4,010 won and half to even, as Python's ``round``
        rounds, 4,000.  Issued at the valuation date, its twin pays 4,010 won a month from
        ``t = 0``, and its commission at issue is 60% of ``12 x 4,010``; ``Term_KR_S``
        prices the same point at 4,010 too.  The C step rewrites the rounding, where half to
        even is the slip to catch.
        """
        twin = _label(_committed(), "twin", 2, 0)
        model = _read_edited(tmp_path / "sec", _set("sum_assured", [twin], 50000000))
        cut = _s_table().loc[[2]].assign(sum_assured=50000000)
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=cut),
                          name=_name("half_s"))
        try:
            p, sp = _point(model, twin), _point(s, 2)
            raw = (p.prem_rate_mth_k(1) * p.class_prem_ratio() * p.pay_factor(1)
                   * p.sum_assured() / 100000000.0)
            assert (p.prem_rate_mth_k(1), raw, raw / 10.0) == (8010.0, 4005.0, 400.5)
            assert round(raw / 10.0) * 10 == 4000
            assert p.premium_mth_pp_k(1) == p.premium_mth_pp(0) == 4010.0
            assert {p.premium_mth_pp(t) for t in range(p.proj_len())} == {4010.0}
            assert p.comm_init_pp() == 0.6 * (12.0 * 4010.0)
            assert sp.premium_mth_pp(0) == 4010.0
            del p, sp
        finally:
            for each in (s, model):
                _release_all(each)
                each.close()

    def test_a_pricing_rate_changed_at_the_valuation_date_reprices_no_premium_in_force(
            self, s_model, tmp_path):
        """The 적용이율, a ``Projection`` Reference, prices the shortened-pay uplift of the
        cycles priced from the valuation date on, and of none before it (K14; §6.1).

        ``Term_KR_S`` prices a shortened payer's premium with ``pay_factor`` at today's
        ``prem_int_rate``, so a Reference changed at the valuation date would reprice the
        premium its policy was priced at.  The shortened payer restated at 12, generated
        from S as shipped, its premium 6,620 won, is read with :data:`PRICING_RATE` set: it
        pays 6,620 won to 납입완료, ``t = 0 .. 107``, where S read at that rate would pay
        6,350, 4.08% less, from its month 12; and the same point issued at the valuation
        date, which no history prices, pays 6,350, today's.
        """
        rows, companions = build_sec_table(
            dataclasses.replace(SPEC, derived=((5, 12),), future=()), s_model)
        model = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[POOL]),
                              name=_name("pricing_rate"))
        s = mx.read_model(model_path(TWIN), name=_name("pricing_rate_s"))
        try:
            for each in (model, s):
                each.Projection.prem_int_rate = PRICING_RATE
            p = _row(model, "derived", 5, 12)
            assert p.premium_mth_pp_init() == 6620.0
            assert {p.premium_mth_pp(t) for t in range(108)} == {6620.0}
            assert [p.prem_payable(t) for t in (107, 108)] == [1.0, 0.0]
            assert _point(s, 5).premium_mth_pp(12) == 6350.0
            assert 6350.0 / 6620.0 - 1.0 == pytest.approx(-0.0408, abs=5e-5)
            assert _row(model, "twin", 5, 0).premium_mth_pp(0) == 6350.0
            del p
        finally:
            for each in (s, model):
                _release_all(each)
                each.close()

    def test_a_renewal_at_the_valuation_date_is_made_at_today_s_scale(self, sec_model,
                                                                      s_model):
        """A 갱신 in the valuation month is the projection's first event (D6).

        The 갱신형 anchor valued at 120 is in the first month of its second cycle: the
        opening state is measured before any month-0 event, and the 갱신 is one, made at
        today's scale and today's References, as on a point issued then (USLIB-SEC-PLAN.md
        D6, precised at its M7; UKLIB-SEC-PLAN.md §6.1, *Record — the anniversary at the
        valuation date*).  So it carries no premium, its count is S's at month 120, after
        the decline of month 119, its premium from ``t = 0`` is today's, S's 21,000 won,
        and its waived share resets at ``t = 0``, as S's does at 120 [S6]; with the
        commission at 갱신 switched on, that commission falls at ``t = 0``, on the count
        then, where the point valued at 130 pays none until its next 갱신, its own being
        history.
        """
        p, s = _row(sec_model, "derived", 3, 120), _point(s_model, 3)
        assert not p.premium_held(0) and p.premium_mth_pp_init() == 0.0
        assert p.premium_mth_pp(0) == s.premium_mth_pp(120) == 21000.0
        assert p.policy_count() == s.pols_if(120)
        assert p.wop_waived_frac_init() == 0.0 == p.wop_waived_frac(0) == s.wop_waived_frac(
            120)
        assert s.wop_waived_frac(119) > 0.0
        model = mx.read_model(model_path(SEC), name=_name("renewal"))
        try:
            model.Projection.comm_new_term_rate = 0.6
            q = _row(model, "derived", 3, 120)
            assert q.comm_new_term(0) == pytest.approx(0.6 * 12 * 21000.0 * q.pols_if(0),
                                                       rel=1e-15)
            assert all(q.comm_new_term(t) == 0.0 for t in range(1, 120))
            assert q.comm_new_term(120) > 0.0
            later = _row(model, "derived", 3, 130)
            assert all(later.comm_new_term(t) == 0.0 for t in range(110))
            assert later.comm_new_term(110) > 0.0
            del q, later
        finally:
            _release_all(model)
            model.close()

    def test_the_pool_is_measured_at_the_valuation_instant(self, sec_model, s_model):
        """The committed pool is S's pool at the valuation instant, vintage by vintage, and
        a reinstatement rate changed at the valuation date reaches back over no month (K14;
        D6).

        The reinstatement point valued at 125 opens with S's pool of the 36 months before
        it: each vintage ``k`` the lapses of S month ``125 - k`` after the ``k - 1`` months
        of reinstatement since, counted as S counts its policies; summed, at ``t = 0``,
        they are S's pool at 125, its reinstatements S's, and as each vintage leaves the
        window, at ``t = 36 - k``, its expiry is S's.  The vintages are history, not
        recomputed from the rate: with ``reinstate_rate`` raised from 0.10 to 0.30 at the
        valuation date, the pool at ``t = 0`` is the same lives, and from it on each vintage
        is carried at the new rate alone, ``(1 - rho')^t``, as a rebuild from S's lapses,
        the old rate before 125 and the new from it, says; held as the incidence, the months
        already run would be run again at 0.30.
        """
        p, s = _row(sec_model, "derived", 8, 125), _point(s_model, 8)
        assert p.pols_lapse_pool(0) == pytest.approx(s.pols_lapse_pool(125), rel=1e-12)
        assert p.pols_reinstate(0) == pytest.approx(s.pols_reinstate(125), rel=1e-12)
        for t in (0, 1, 20, 35, 36, 40):
            assert p.pols_lapse_expire(t) == pytest.approx(s.pols_lapse_expire(125 + t),
                                                           rel=1e-12), t
        rho = s.reinstate_rate_eff()
        for k in (1, 2, 36):
            assert p.lapse_pool_init(k) == s.pols_lapse(125 - k) * (1.0 - rho) ** (k - 1), k
        model = mx.read_model(model_path(SEC), name=_name("reinstate"))
        try:
            model.Projection.reinstate_rate = 0.3
            q = _row(model, "derived", 8, 125)
            new = 1.0 - (1.0 - 0.3) ** (1.0 / 12.0)
            assert q.pols_lapse_pool(0) == pytest.approx(p.pols_lapse_pool(0), rel=1e-12)
            opening = [s.pols_lapse(125 - k) * (1.0 - rho) ** (k - 1) for k in range(1, 37)]
            for t in (1, 12, 30):
                held = sum(v * (1.0 - new) ** t for k, v in enumerate(opening, 1)
                           if k <= 36 - t)
                frame = sum(q.pols_lapse(u) * (1.0 - new) ** (t - 1 - u) for u in range(t))
                assert q.pols_lapse_pool(t) == pytest.approx(held + frame, rel=1e-12), t
            del q
        finally:
            _release_all(model)
            model.close()

    def test_the_waived_share_is_read_from_the_model_point(self, sec_model, s_model,
                                                           tmp_path):
        """The waived share entering the valuation month is the point's (K14; D6).

        The current_term point valued at 64 opens with S's waived share there, and its
        chain goes on as S's from month 64.  Written 0.1, which no incidence rate gives in
        five years, the share is 0.1 at ``t = 0``, the premium is collected from the other
        90%, and the chain goes on from it: ``u(1) = 0.1 (1 - rec_m) + 0.9 inc_m``.  And
        with the incidence raised at the valuation date the opening share is unmoved: the
        months already run keep theirs.
        """
        p, s = _row(sec_model, "derived", 4, 64), _point(s_model, 4)
        assert p.wop_waived_frac(0) == pytest.approx(s.wop_waived_frac(64), rel=1e-12)
        assert p.wop_waived_frac(10) == pytest.approx(s.wop_waived_frac(74), rel=1e-12)
        row = _label(_committed(), "derived", 4, 64)
        model = _read_edited(tmp_path, _set("wop_waived_frac_init", [row], 0.1))
        try:
            q = _point(model, row)
            assert q.wop_waived_frac(0) == 0.1
            assert q.pols_payer(0) == pytest.approx(0.9 * q.pols_if(0), rel=1e-15)
            inc, rec = q.wop_inc_rate_mth(), q.wop_rec_rate_mth()
            assert q.wop_waived_frac(1) == pytest.approx(0.1 * (1 - rec) + 0.9 * inc,
                                                         rel=1e-15)
            del q
        finally:
            _release_all(model)
            model.close()
        model = mx.read_model(model_path(SEC), name=_name("incidence"))
        try:
            model.Projection.wop_inc_rate = 0.01
            q = _row(model, "derived", 4, 64)
            assert q.wop_waived_frac(0) == p.wop_waived_frac(0)
            assert q.wop_waived_frac(1) > p.wop_waived_frac(1)
            del q
        finally:
            _release_all(model)
            model.close()

    def test_the_premiums_paid_are_derived_from_the_premium_column(self, sec_model, s_model,
                                                                   tmp_path):
        """The 만기환급형's premiums paid to date need no column: they are the premium of
        its one term times the months it has fallen due (KRLIB-SEC-PLAN.md §6.1, *Decided*
        2).

        ``Data`` holds a 만기환급형 point to 비갱신형, whose one term has one premium, so
        ``cum_prem_pp(t)`` is ``premium_mth_pp(t) x min(duration_mth(t) + 1, 12 n_p)``: on
        the 만기환급형 point valued at 120, 44,250 won a month, it is ``Term_KR_S``'s sum
        over the months from issue, ``cum_prem_pp(120 + t)``, exactly, in every month of
        its frame, each premium a whole number of won, and its maturity benefit at
        ``t = 119``, policy month 239, is S's, 240 months of premium on the survivors.
        Written 46,000 won, as though the term had been priced dearer, the premiums paid to
        date are 46,000 won a month from issue, and so is the maturity benefit, where a
        column of premiums paid, or a sum recomputed from today's scale, would not follow
        the premium the point carries.
        """
        p, s = _row(sec_model, "derived", 6, 120), _point(s_model, 6)
        assert p.premium_mth_pp_init() == 44250.0
        assert [p.cum_prem_pp(t) for t in range(p.proj_len())] == [
            s.cum_prem_pp(120 + t) for t in range(p.proj_len())]
        assert p.cum_prem_pp(119) == 44250.0 * 240
        maturity = _code(p, "MATURITY")
        assert p.claims(119, maturity) == pytest.approx(s.claims(239, "MATURITY"),
                                                        rel=1e-12)
        row = _label(_committed(), "derived", 6, 120)
        model = _read_edited(tmp_path, _set("premium_mth_pp_init", [row], 46000.0))
        try:
            q = _point(model, row)
            assert q.cum_prem_pp(0) == 46000.0 * 121 and q.cum_prem_pp(119) == 46000.0 * 240
            assert q.claims(119, maturity) == pytest.approx(
                46000.0 * 240 * q.pols_maturity(119), rel=1e-15)
            assert q.pols_maturity(119) == p.pols_maturity(119)
            del q
        finally:
            _release_all(model)
            model.close()

    def test_current_term_ends_at_the_cycle_in_force_at_the_valuation_date(self, tmp_path):
        """Under ``current_term`` the frame is the cycle in force at the valuation date,
        and 전기납 resolves to it (KRLIB-SEC-PLAN.md §6.1, *Decided* 1).

        ``Term_KR_S``'s ``current_term`` truncates at the end of its first cycle, the cycle
        in force at issue, and no S row is in force in a later one.  A point in force in a
        later cycle is in another: its frame is ``12 min(N_y, k0 n)``, ``k0`` the cycle
        under way, and its 전기납 payment period, which the lapse curve reads, is that
        frame's ``proj_years()``, S's own formula.  So each row of
        :data:`CURRENT_TERM_ROWS` is restated from an S run to a ceiling where the cycle
        under way ends, opened with that run's state, and read here with the ceiling of 80
        under ``current_term``, and continues the run in every cell but those the two spell
        apart, the boundary and, where the run's ceiling is not 80, the ceiling and the
        horizon, at the shipped assumptions with inflation at 0 in both:

        * S's 갱신형 anchor with its ceiling lowered to 60, a ceiling run ending with cycle 2,
          restated at 125, 130 and 239: the frame ends at policy month 240, ``k0 n``, 20
          years, short of the ceiling's 40.  The row at 125 reads its first lapse rate at
          0.61%, where the anchor at its ceiling of 80 reads 1.72% in the same month, the
          40 years of its 전기납 stretching the curve;
        * the anchor issued at 45, run to its ceiling of 80, restated at 361 in cycle 4,
          its five-year final cycle: the frame is capped at the ceiling, ``12 min(35, 40) =
          420``, 59 months to attained age 79, where ``12 k0 n`` would run 119 months to
          attained age 84, past the ceiling (JPLIB-SEC-PLAN.md §4, *Decided at the review of
          M17*: each branch of a cap is met by a test input).

        The last month of each frame declines no one, the cover ending there rather than
        renewing.
        """
        cut = pd.concat([_s_table().loc[[3]].assign(renew_ceiling=60),
                         _s_table_with_variants().loc[[13]]])
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=cut),
                          name=_name("current_s"))
        sec = None
        try:
            s.Projection.inflation_rate = 0.0
            sp = {point: _point(s, point) for point in (3, 13)}
            for each in sp.values():
                _sweep_s(each)
            assert (sp[3].proj_len(), sp[3].pay_term()) == (240, 20)
            assert (sp[13].proj_len(), sp[13].pay_term()) == (420, 35)
            spec = dataclasses.replace(SPEC, future=(), derived=tuple(
                (point, d) for point, _, d in CURRENT_TERM_ROWS))
            rows, companions = build_sec_table(spec, s)
            derived = rows["row_kind"] == "derived"
            rows.loc[derived, "renew_ceiling"] = 80
            rows.loc[derived, "contract_boundary"] = "current_term"
            sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[POOL]),
                                name=_name("current"))
            sec.Projection.inflation_rate = 0.0
            # end_mth(), proj_years() and horizon_ceiling() of each S point's rows
            frames = {3: (240, 20, 40), 13: (420, 35, 35)}
            for point, ceiling, d in CURRENT_TERM_ROWS:
                end, years, horizon = frames[point]
                p = _row(sec, "derived", point, d)
                assert (p.end_mth(), p.proj_len(), p.proj_years(), p.pay_term()) == (
                    end, end - d, years, years), (point, d)
                assert (p.horizon_ceiling(), p.renew_ceiling()) == (horizon, 80), (point, d)
                exempt = SPLICE_EXEMPT | {"contract_boundary"}
                if ceiling != 80:
                    exempt |= {"renew_ceiling", "horizon_ceiling"}
                assert _compare(sp[point], p, d, exempt) == [], (point, d)
                last = p.proj_len() - 1
                assert p.renewal_decline_rate(last) == 0.0 and p.pols_decline(last) == 0.0
                assert p.pols_maturity(last) > 0.0
                if point == 13:
                    assert p.age(last) == 79
                del p
            assert sp[3].lapse_rate(125) == pytest.approx(0.0061, abs=5e-5)
            first = _row(sec, "derived", 3, 125)
            assert first.lapse_rate(0) == sp[3].lapse_rate(125)
            del first
            shipped = mx.read_model(model_path(TWIN), name=_name("ceiling_80"))
            try:
                assert _point(shipped, 3).lapse_rate(125) == pytest.approx(0.0172, abs=5e-5)
            finally:
                _release_all(shipped)
                shipped.close()
            del sp
        finally:
            if sec is not None:
                _release_all(sec)
                sec.close()
            _release_all(s)
            s.close()

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance is in valuation-date won, for every point alike (D7).

        At the shipped 2%, the factor at ``t`` is ``1.02^(t // 12)`` on every point,
        whatever its duration, stepping on the valuation date's anniversaries.  So the
        anchor cell valued at 130 pays S's month-``130 + t`` maintenance deflated by the
        inflation S had applied by then, ``1.02^((130 + t) // 12 - t // 12)``, and the
        갱신형 anchor issued 13 months on pays S's maintenance a year of inflation earlier
        than S's issue month would: its factor at ``t`` is ``1.02^(t // 12)``, where S's at
        ``t - 13`` is ``1.02^((t - 13) // 12)``.  Acquisition is not inflated on either.
        This is the only test that sees inflation run on the policy clock: the splice sets
        the rate to 0, and on a point issued at ``t = 0`` the clocks agree.
        """
        assert sec_model.Projection.inflation_rate == INFLATION
        p, s = _row(sec_model, "derived", 1, 130), _point(s_model, 1)
        fut = _row(sec_model, "future", 3, -13)
        for t in (0, 11, 12, 30):
            assert p.inflation_factor(t) == fut.inflation_factor(t) == (
                1 + INFLATION) ** (t // 12)
        for t in range(p.proj_len()):
            assert p.expenses(t) == pytest.approx(
                s.expenses(130 + t) * (1 + INFLATION) ** (t // 12 - (130 + t) // 12),
                rel=1e-12), t
        s3 = _point(s_model, 3)
        acq = s3.expense_acq
        for t in range(13, fut.proj_len()):
            issued = acq if t == 13 else 0.0
            maint = (fut.expenses(t) - issued) / fut.pols_if(t)
            want = (s3.expenses(t - 13) - issued) / s3.pols_if(t - 13)
            assert maint == pytest.approx(
                want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only Term_KR_S is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table, the pool
        and the 갱신.  The symbol map in it maps every cell running in force adds, which are
        exactly the cells ``Term_KR_S`` lacks, and names nothing the model lacks: every name
        in it is a cell or a Reference.  No row of a simple table in any docstring puts text
        between two of its columns (:func:`_table_overruns`), which would drop the table
        from the rendered page.  And no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, POOL, "갱신"):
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
        assert not stale, f"docstrings that describe Term_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added,
        the pool's: an edit to a table reaches both models, and the two can never drift
        apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "lapse_pool_file": POOL}


# ---------------------------------------------------------------------------
# The C step's representation (KRLIB-SEC-PLAN.md §6.1, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing and a
# kind are int codes, and the claims total is a code of its own (R9, R12); and every sum
# Term_KR_S takes with Python's sum is written out as the loop sum runs.  These tests hold
# the representation in modelx, with no compiler, in seconds: the compiled section after
# the fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The claims total, the pool's sum over its frame vintages, qbar and the anchor's qbar
# sum their terms as Term_KR_S's sum() does, written out, so they are S's bits only where
# sum() compensates.  Python 3.11's sum() adds left to right, and there S's sums part from
# these in many of their months and keys: the bit tests hold the rest and skip the bits
# there, with this reason.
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
    spec = dataclasses.replace(SPEC, derived=(), future=())
    twins, companions = build_sec_table(spec, s)
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, companions[POOL], edits),
                        name=_name("twins"))
    return s, sec


# The kinds Term_KR_S totals, in its order: its claims(t)'s sum runs over these, and
# claims(t, ALL) over their codes.
S_KINDS = KINDS[:-1]

# A row on which the claims total's order shows, of the test's own making, since none of
# the committed points, the twins and the variants is one (M2's review, finding 4;
# JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool* and *at the
# review of M5*): variant 12, the 만기환급형 with every module on, restated at 239, its
# maturity month, by the generator under SPLICED_REFS, on a mortality table whose
# accidental rate is its rate, so that the accidental share is at its cap and the
# accidental claim the death claim; then read under SPLICED_REFS and ORDER_REFS, every
# value inside its domain and every check True.  Its four kinds paid, about 12,718, 12,718,
# 1.2e-25 and 8,589,003 won, sum in S's order to 8,614,438.72515917 and in the reverse to
# 8,614,438.725159168.  The review found three such rows in 60,739 draws of the two
# References.
ORDER_ROW = (12, 239)
ORDER_REFS = {"mort_be_factor": 1.4760408385737431, "accel_take_up": 9.833586427267934e-30}


def _accidental_at_its_rate(table):
    """*mort_table.csv* with every age's accidental rate its rate."""
    return table.assign(acc_mort_rate=table["mort_rate"])


def _order_row(tmp_path):
    """:data:`ORDER_ROW`'s table, the row the generator makes of S's variant at its month
    on the table of :func:`_accidental_at_its_rate`, its pool and that table's edit:
    ``(rows, pool, edits)``."""
    edits = {MORT: _accidental_at_its_rate}
    s_point, _ = ORDER_ROW
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants().loc[[s_point]],
                                  edits=edits), name=_name("order_s"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(SPEC, derived=(ORDER_ROW,), future=())
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    rows = rows[rows["row_kind"] == "derived"]
    assert len(rows) == 1, rows
    return rows, companions[POOL], edits


def test_the_all_total_is_s_total_bit_for_bit(sec_model, tmp_path):
    """``claims(t, ALL)`` is ``Term_KR_S``'s ``claims(t)``, its ``sum``, to the last bit.

    S totals its five kinds with Python's ``sum``, which compensates from Python 3.12, and
    up to four are non-zero in a month, the death claim, the accidental second sum
    assured, the acceleration and, at maturity, the 만기환급형's return, where a total added
    left to right parts from ``sum``'s in its last bit (KRLIB-SEC-PLAN.md §6.1, *C*,
    *Sums*).  So the total here is ``sum``'s loop written out (``Projection.claims``,
    USLIB-SEC-PLAN.md R12).  First what rests on no ``sum``: in every month of every
    committed point's frame and the month after it, and of every twin of S's points and of
    the eleven variants (:func:`_variant_twins`), every module on the 갱신형 anchor and on the
    만기환급형 among them, the kinds non-zero together are counted, the lapse kind being
    0.0 in every month by the product's design, and the total is compared by ``float.hex``
    with the row's own five kinds added as ``sum`` adds them from 3.12, written out in this
    test (:func:`_compensated`): three non-zero in some month and four in some other, which
    is asserted, so that the count is no vacuous one.  And on the row of
    :data:`ORDER_ROW`, where the order shows: its four kinds paid, asserted non-zero, and
    the total, S's order written out, by ``float.hex``, the same kinds in the reverse order
    asserted to part from it, so that a total summed in another order fails here (M2's
    review, finding 4).  Then, where ``sum()`` compensates, the total on every twin is
    compared with S's ``claims(t)`` itself by ``float.hex``, and a plain sum of S's five
    kinds must part from S's total in some month, so that the comparison can fail.  T1
    compares the totals to 1e-9; this compares their bits.

    On Python 3.11 (:data:`SUM_COMPENSATES`) S's ``sum`` adds left to right and parts from
    this model's total where three kinds or more are non-zero: there the count and the
    total against its row's own kinds are held, and the twins' bits skip, naming Python
    3.11 (:data:`SUM_311`).
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in S_KINDS]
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
                    if values[4] != 0.0:
                        found.append(f"{model.name} point {label}, t = {t}: the lapse kind "
                                     f"is {values[4]!r}")
                    if p.claims(t, total).hex() != float(_compensated(values)).hex():
                        found.append(f"{model.name} point {label}, t = {t}: "
                                     f"{p.claims(t, total)!r}, the kinds' sum "
                                     f"{_compensated(values)!r}")
                if model is sec:
                    _release(model, key)
        rows, pool, edits = _order_row(tmp_path / "order")
        order = mx.read_model(_sec_inputs(tmp_path / "order" / "sec", rows, pool, edits),
                              name=_name("order"))
        try:
            for ref, value in {**SPLICED_REFS, **ORDER_REFS}.items():
                setattr(order.Projection, ref, value)
            p = projection(order, point_keys(order)[0])
            paid = [p.claims(0, kind) for kind in kinds]
            in_order, reverse = (float(_compensated(paid)),
                                 float(_compensated(paid[::-1])))
            if p.claims(0, total).hex() != in_order.hex():
                found.append(f"the order's row: {p.claims(0, total)!r}, S's order "
                             f"{in_order!r}")
            checks = [p.cells[c]() for c in p.cells
                      if c.startswith("check_") and not c.endswith("_resid")]
        finally:
            _release_all(order)
            order.close()
        assert (sum(v != 0.0 for v in paid) == 4 and all(checks)
                and reverse.hex() != in_order.hex()), (paid, checks, in_order, reverse)
        assert counts[5] == 0 and counts[4] > 0 and counts[3] > 0 and counts[2] > 0, counts
        assert not found, found[:10]
        _hold_the_sums_bits()
        bits, plain = [], 0
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            for t in range(sp.proj_len()):
                want = sp.claims(t)
                if p.claims(t, total).hex() != float(want).hex():
                    bits.append(f"point {label}, t = {t}: {p.claims(t, total)!r}, S "
                                f"{want!r}")
                plain += float(_plain(sp.claims(t, kind) for kind in S_KINDS)) != want
            _release(sec, key)
        assert not bits, bits[:10]
        assert plain > 0, "a plain sum of S's kinds parts from S's total in no month"
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# The death claim past the largest float: S point 1 and its twin at a count of 1e305, which
# Data accepts, every other column as committed, so that the deaths times the sum assured
# pass the largest float in every month (M2's review, finding 3; JPLIB-SEC-PLAN.md §4,
# *Decided at the review of M8*: a total's compensation is held at an infinite total).
INFINITE_COUNT = 1e305


def _infinite_total_row():
    """S point 1's twin at :data:`INFINITE_COUNT`, as committed but for its count, and an
    empty pool: ``(table, pool)``."""
    return (_committed().loc[[1]].assign(policy_count=INFINITE_COUNT),
            _committed_pool().iloc[0:0])


def test_the_all_total_is_s_total_at_an_infinite_total(tmp_path):
    """Where the death claim passes the largest float, ``claims(t, ALL)`` is
    ``Term_KR_S``'s ``claims(t)``, an infinity, in every month.

    The total adds back its carried error unless that is not a finite number, as Python's
    ``sum`` does: past the largest float the error is NaN, and added back it would turn the
    infinite total into NaN.  So on the twin of :func:`_infinite_total_row`, and on S's
    point at the same count, the total is compared with S's ``claims(t)`` in every month by
    ``float.hex`` and by ``repr``, and the death claim must be infinite in some month, so
    that the case is the one it names.  On any Python: S's ``sum`` gives the infinity
    whether it adds left to right or compensates.  The compiled section holds the compiled
    loop on the same row.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[1]].assign(
                                      pols_if_init=INFINITE_COUNT)),
                      name=_name("infinite_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", *_infinite_total_row()),
                        name=_name("infinite"))
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        total, death = _code(p, "ALL"), _code(p, "DEATH")
        apart, infinite = [], 0
        for t in range(sp.proj_len()):
            want, have = sp.claims(t), p.claims(t, total)
            infinite += math.isinf(p.claims(t, death))
            if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"t = {t}: {have!r}, S {want!r}")
        assert infinite > 0 and not apart, (infinite, apart[:10])
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


def test_the_sums_are_s_sums_bit_for_bit(tmp_path):
    """The three sums ``Term_KR_S`` takes with ``sum`` are S's floats to the last bit.

    S sums with Python's ``sum``, which compensates from Python 3.12, Neumaier's
    improvement of Kahan's summation, and a compiled cell cannot call it, so each sum here
    is that loop written out (``Projection.mort_table_mean``): the 부활 pool's frame
    vintages, ``pols_lapse_pool``; the premium extension's ``qbar``, ``mort_table_mean``;
    and the anchor cell's, ``mort_table_mean_anchor``, S's ``mort_table_mean`` at the
    anchor's ages.  Nothing else sees the loops: T1 and T2 compare to 1e-9, the fingerprint
    covers the reports alone, and C4 compares two engines that run the same loop; and a
    plain sum leaves every check closing.  So, on every twin of S's points and of the
    eleven variants (:func:`_variant_twins`), each sum is compared with S's by
    ``float.hex``: the
    pool in every month of the frame and the month after it, and the anchor's of the
    point's form and sex; and ``qbar`` at every start age and length a cycle can have, 19
    to 79 by 1 to 71 years, within the table's ages, on the anchor cell and its female
    twin, 3,896 keys of each sex, where the twins' own cycles read only a few (§6.1, *C*,
    *Sums*: a plain sum parts from S's on about a third of them).

    First, what rests on no ``sum``: each agrees with S's to 1e-12, and every kind is
    compared.  Then, where ``sum()`` adds left to right, on Python 3.11
    (:data:`SUM_COMPENSATES`), S's sums are plain and these are not, and the bits skip,
    naming Python 3.11 (:data:`SUM_311`).  Elsewhere every bit must agree, S's empty sum,
    the int 0 of the pool in a twin's first month, read as 0.0, and S's sums must part from
    a plain sum of the same terms on some month of the pool and some key of ``qbar``, so
    that the comparison can fail.
    """
    rows, plain_apart = [], {"pool": 0, "qbar": 0}
    s, sec = _variant_twins(tmp_path)
    try:
        anchors = s.Data.prem_anchor_table()
        last = sec.Data.mort_age_last()
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            sp.result_cf()
            rho = sp.reinstate_rate_eff()
            w = int(sp.reinstate_window)
            for t in range(p.proj_len() + 1):
                want = sp.pols_lapse_pool(t)
                rows.append(("pool", label, t, p.pols_lapse_pool(t), want))
                terms = [sp.pols_lapse(u) * (1.0 - rho) ** (t - 1 - u)
                         for u in range(max(0, t - w), t)]
                plain_apart["pool"] += float(_plain(terms)) != want
            anchor = anchors.loc[(sp.maturity_form(), sp.sex())]
            want = sp.mort_table_mean(int(anchor["issue_age"]), int(anchor["term_y"]))
            rows.append(("anchor qbar", label, (sp.maturity_form(), sp.sex()),
                         p.mort_table_mean_anchor(), want))
            if label in (1, 2):
                for x in range(YOUNGEST, CEILING):
                    for m in range(1, min(LATEST - YOUNGEST, last - x + 1) + 1):
                        want = sp.mort_table_mean(x, m)
                        rows.append(("qbar", label, (x, m), p.mort_table_mean(x, m), want))
                        plain = _plain(sp.mort_rate_at_age(a)
                                       for a in range(x, x + m)) / float(m)
                        plain_apart["qbar"] += plain != want
            _release(sec, key)
        kinds = {row[0] for row in rows}
        assert kinds == {"pool", "qbar", "anchor qbar"}, kinds
        assert sum(row[0] == "qbar" for row in rows) == 2 * 3896
        assert all(mine == pytest.approx(want, rel=1e-12, abs=0.0)
                   for _, _, _, mine, want in rows), "a sum parts from S's by more than 1e-12"
        _hold_the_sums_bits()
        apart = [f"{kind}, point {label}, {key}: {mine!r}, S {want!r}"
                 for kind, label, key, mine, want in rows
                 if float(mine).hex() != float(want).hex()]
        assert not apart, f"{len(apart)} sums apart, first: {apart[:10]}"
        assert plain_apart["pool"] and plain_apart["qbar"], plain_apart
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex; each renewal structure; each rate class of each sex, whose pair
# the two relativities are read by; each maturity form; the one premium mode; each
# contract boundary; each module flag both ways; and the numbers Term_KR_S reads with int,
# the issue age, the 년만기 term, the payment period, the ceiling and the 세만기 expiry,
# written as floats, which Data reads by value: a fraction Data refuses since M1's review
# (Data's rule 8), so the decodes meet none.
CLASSES = ("standard", "nonsmoker", "preferred", "super_preferred")
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"renewal_type": "bi_gaengsin"}), (3, {"renewal_type": "gaengsin"}),
    *[(1, {"rate_class": c}) for c in CLASSES], *[(2, {"rate_class": c}) for c in CLASSES],
    (1, {"maturity_form": "pure"}), (6, {"maturity_form": "rop"}),
    (1, {"premium_mode": "monthly"}),
    (3, {"contract_boundary": "ceiling"}), (4, {"contract_boundary": "current_term"}),
    (10, {"acc_death": 1}), (1, {"acc_death": 0}), (3, {"waiver": 1}), (1, {"waiver": 0}),
    (7, {"accel": 1}), (1, {"accel": 0}), (8, {"reinstatement": 1}),
    (1, {"reinstatement": 0}),
    (1, {"issue_age": 30.0}), (3, {"issue_age": 45.0}), (1, {"term_y": 30.0}),
    (5, {"pay_term_y": 10.0}), (9, {"pay_term_y": 20.0}), (7, {"expiry_age": 90.0}),
    (3, {"renew_ceiling": 70.0}),
]

# The cells each decoded point is compared on, Term_KR_S's own, which read the text or
# the number themselves, and their decodes here, each against S's reading of the text.
DECODING_CELLS = ("sex", "renewal_type", "rate_class", "maturity_form", "premium_mode",
                  "contract_boundary", "acc_death", "waiver", "accel", "reinstatement",
                  "age_at_entry", "policy_term", "pay_term", "renew_ceiling",
                  "horizon_ceiling", "sum_assured", "class_mort_ratio", "class_prem_ratio")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_gaengsin": lambda s: s.renewal_type() == "gaengsin",
           "form_code": lambda s: ("pure", "rop").index(s.maturity_form()),
           "is_rop": lambda s: s.maturity_form() == "rop",
           "is_current_term": lambda s: s.contract_boundary() == "current_term"}


def test_every_decode_is_term_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Term_KR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels and the two
    relativities of each class and sex among them; each decode of :data:`DECODES` is S's
    comparison of the text, as an int or a bool; each number S reads with ``int``, the
    issue age, the term, the payment period, the ceiling and the expiry, written as a
    float, is S's ``int`` of its column; and the sex's row of each mortality array,
    ``sex_code()``, holds S's rate and accidental rate for that sex at every age of the
    table, at the age less the table's first, so that ``mort_rate_at_age`` and
    ``acc_mort_rate_at_age`` are S's at every age a frame reads.  T1 and the splice see
    these through the cells that use them, at the values their points carry; this sees
    every value, on its own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"KR-TL-8{i:03d}")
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
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, companions[POOL]),
                            name=_name("decoded"))
        mort = s.Data.mort_table()
        arrays = {"mort_rate": sec.Data.mort_table_array(),
                  "acc_mort_rate": sec.Data.acc_mort_table_array()}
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
            row = p.sex_code()
            for column, array in arrays.items():
                for a in range(first, last + 1):
                    want = mort.loc[(sp.sex(), a), column]
                    if array[row, a - first] != want:
                        found.append(f"{case}: {column} row {row} at age {a} is "
                                     f"{array[row, a - first]!r}, S's rate {want!r}")
            del sp, p
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


# The premium table's anchor of each form and sex moved to a published cell of its own, so
# that the four anchors differ in issue age and in term form by form and sex by sex, and
# no swap of the forms or of the sexes, and no transposition, of an anchor's array leaves
# it as it was: the male 순수보장형 anchor at (50, 20), the female at (60, 10), the male
# 만기환급형 at (30, 20) and the female at (50, 20).  The shipped table's four share (40, 20),
# on which such a decode reads true (M2's review, finding 5).
MOVED_ANCHORS = {("pure", "M"): (50, 20), ("pure", "F"): (60, 10),
                 ("rop", "M"): (30, 20), ("rop", "F"): (50, 20)}


def _moved_anchors(table):
    """*prem_rate_table.csv* with each form's and sex's ``is_anchor`` row moved to the cell
    :data:`MOVED_ANCHORS` names."""
    cells = zip(table["form"], table["sex"], table["issue_age"], table["term_y"])
    return table.assign(is_anchor=[int(MOVED_ANCHORS[(f, x)] == (int(a), int(m)))
                                   for f, x, a, m in cells])


def test_each_premium_anchor_is_its_own_form_s_and_sex_s(sec_model, tmp_path):
    """``Data``'s anchor arrays hold each form's and sex's own anchor, and the twins the
    extension prices off them are ``Term_KR_S``'s, on a table whose four anchors differ.

    ``Term_KR_S`` looks the anchor up by its form and sex; ``Data`` holds its rate, issue
    age and term as three ``[form, sex]`` arrays, pure 0 and rop 1, M 0 and F 1.  On the
    shipped table the four anchors share an issue age and a term, so an array filled with
    the forms or the sexes swapped, or transposed, is equal to the right one element by
    element.  So on the table of :func:`_moved_anchors`: every element of the three arrays
    is the rate, the issue age and the term of the anchor row of its form and sex, read
    from the table as written, each array differing from its forms swapped, its sexes
    swapped and its transposition where its anchors differ; and every twin of S's points
    and of the variants (:func:`_variant_twins`) is priced as S prices it, to 1e-12 in
    every month of its frame, on any Python (on 3.11, where S's mean adds left to right,
    the two part in their last bits, which the sums test holds), the twins whose cycles the
    extension prices off the 순수보장형 anchors of
    both sexes and the female 만기환급형's among them, asserted, and the premium of some twin
    of S's points moved from the committed twin's, so that a wrong anchor shows in a
    premium.  No twin reads the male 만기환급형 anchor, which the arrays' elements hold.
    """
    published = pd.read_csv(model_path(TWIN).parent / PREM)
    moved = _moved_anchors(published)
    anchors = moved[moved["is_anchor"] == 1].set_index(["form", "sex"])
    s, sec = _variant_twins(tmp_path / "moved", edits={PREM: _moved_anchors})
    found, priced = [], set()
    try:
        arrays = {"prem_mth_per_100m": sec.Data.prem_anchor_rate(),
                  "issue_age": sec.Data.prem_anchor_issue_age(),
                  "term_y": sec.Data.prem_anchor_term_y()}
        for column, array in arrays.items():
            for f, form in enumerate(("pure", "rop")):
                for x, sex in enumerate(("M", "F")):
                    if array[f, x] != anchors.at[(form, sex), column]:
                        found.append(f"{column}[{form}, {sex}] is {array[f, x]!r}, the "
                                     f"anchor's {anchors.at[(form, sex), column]!r}")
            if column != "prem_mth_per_100m":
                for name, other in (("forms swapped", array[::-1, :]),
                                    ("sexes swapped", array[:, ::-1]),
                                    ("transposed", array.T)):
                    if (other == array).all():
                        found.append(f"{column}: its anchors read {name} are the same")
        cells = set(zip(moved["form"], moved["sex"], moved["issue_age"], moved["term_y"]))
        table = sec.Data.model_point_table()
        moved_premiums = 0
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            form, sex = p.maturity_form(), p.sex()
            for k in range(1, p.term_index(p.proj_len() - 1) + 1):
                if (form, sex, p.term_start_age(k), p.term_len(k)) not in cells:
                    priced.add((form, sex))
            for t in range(sp.proj_len()):
                want, got = sp.prem_rate_mth(t), p.prem_rate_mth(t)
                if got != pytest.approx(want, rel=1e-12, abs=0.0):
                    found.append(f"twin {label}, t = {t}: prem_rate_mth {got!r}, S "
                                 f"{want!r}")
                    break
            if label in S_POINTS:
                moved_premiums += (_point(sec_model, label).premium_mth_pp(0)
                                   != p.premium_mth_pp(0))
            _release(sec, key)
        assert {("pure", "M"), ("pure", "F"), ("rop", "F")} <= priced, priced
        assert moved_premiums > 0, "no twin's premium moved with its anchor"
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    assert not found, found[:20]


# A point holding fewer lags than the pool's width, which the padding test adds to the
# extract: S point 1 restated in force at its month 20, which holds lags 1 to 20 where the
# committed points in force hold 36, under a label of its own, below the extract's.
YOUNG_POOL = (1, 20)
YOUNG_LABEL = 100

# The anchor cells' ages, the premium table's, both forms and both sexes: 40 to 59, the
# ages of a 20-year term from 40.  The padding test cuts the mortality table on either
# side of them.
ANCHOR_AGES = (40, 59)


def _young_pool_row():
    """The row of :data:`YOUNG_POOL`, generated from S and without the generator's columns,
    labelled :data:`YOUNG_LABEL`, and its pool's rows, labelled with it: ``(row, pool)``."""
    s = mx.read_model(model_path(TWIN), name=_name("young_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=(YOUNG_POOL,), future=())
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    row = rows[rows["row_kind"] == "derived"].set_index("point_id")
    assert len(row) == 1, row
    pool = companions[POOL]
    pool = pool[pool["point_id"] == row.index[0]].assign(point_id=YOUNG_LABEL)
    row = row.drop(columns=list(generated_columns(SPEC)))
    row.index = pd.Index([YOUNG_LABEL], name="point_id")
    return row, pool


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is NaN, and each array's reader refuses a key outside it, by name, at
    both ends.

    ``Data`` tables the pool by point and lag, and pads what no file holds with NaN, as its
    docstring says, so that a read past a check, were one lost, would make every number
    after it NaN rather than another key's value: NaN at lag 0, past a point's last lag and
    on a point not in force.  Inside, nothing is NaN.  The mortality table's two arrays,
    the rate and the accidental rate, it tables from the table's first age, 19 as shipped,
    and pads nothing (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`).

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its array before it reads it, at both ends, naming the point and the key: a lag the
    point's pool does not hold, below 1 or past its last, on a point holding the pool's
    whole width, 36 lags, and on one holding fewer, :data:`YOUNG_POOL`, 20, whose lag 21
    lies inside the width, where the array holds NaN; an attained age below the mortality
    table's first and past its last, in each of its two readers; and an age of the anchor
    cell's term the table lacks on either side of it, on a copy of the table cut below the
    anchor's ages and on one cut inside them (:data:`ANCHOR_AGES`), each refused by
    ``mort_table_mean_anchor``, which reads the table at the anchor's ages itself.
    """
    data = sec_model.Data
    first, last = data.mort_age_first(), data.mort_age_last()
    assert (first, last) == (19, 120)
    for array in (data.mort_table_array(), data.acc_mort_table_array()):
        assert array.shape == (2, last - first + 1) and not np.isnan(array).any()
    held = data.lapse_pool_count()
    pool = data.lapse_pool_init()
    assert pool.shape == (len(_committed()), data.lapse_pool_max() + 1) == (23, 37)
    for i in range(pool.shape[0]):
        assert np.isnan(pool[i, 0]) and np.isnan(pool[i, held[i] + 1:]).all(), i
        assert not np.isnan(pool[i, 1:held[i] + 1]).any(), i
    extract, moved = _extract()
    young, young_pool = _young_pool_row()
    assert YOUNG_LABEL not in extract.index and len(young_pool) == YOUNG_POOL[1]
    extract, moved = pd.concat([extract, young]), pd.concat([moved, young_pool],
                                                            ignore_index=True)
    renewed = extract.index[extract["policy_id"] == "KR-TL-0001-M130"][0]
    model = mx.read_model(_sec_inputs(tmp_path, extract, moved), name=_name("padded"))
    try:
        p, q = _point(model, renewed), _point(model, YOUNG_LABEL)
        position = list(extract.index).index(renewed)
        assert p.point_id() == renewed != point_keys(model)[position] + 1
        width = model.Data.lapse_pool_max() + 1
        row = list(extract.index).index(YOUNG_LABEL)
        assert width == 37 and np.isnan(model.Data.lapse_pool_init()[row, 21:]).all()
        for point, lags in ((p, (0, 37)), (q, (0, 21))):
            for lag in lags:
                _refused_exactly(lambda: point.lapse_pool_init(lag),
                                 f"point_id {point.point_id()}: lapse_pool_sec.csv holds "
                                 f"no lag {lag}")
        for point, lag in ((p, 36), (q, 20)):
            want = moved.loc[(moved["point_id"] == point.point_id())
                             & (moved["lag"] == lag), "lapse_pool_init"]
            assert point.lapse_pool_init(lag) == pytest.approx(want.item(), rel=1e-15)
        for cell in ("mort_rate_at_age", "acc_mort_rate_at_age"):
            for age in (first - 1, last + 1):
                _refused_exactly(lambda: p.cells[cell](age),
                                 f"point_id {renewed}: mort_table.csv has no rate at "
                                 f"attained age {age}")
            assert p.cells[cell](first) > 0.0 or cell == "acc_mort_rate_at_age"
    finally:
        _release_all(model)
        model.close()
    low, high = ANCHOR_AGES
    for cut, age in (((low + 1, last), low), ((first, high - 4), high - 3)):
        edits = {MORT: _dropped(lambda t, c=cut: (t["age"] < c[0]) | (t["age"] > c[1]))}
        model = mx.read_model(_sec_inputs(tmp_path / f"cut{cut[0]}", extract, moved, edits),
                              name=_name("padded_cut"))
        try:
            for label in (renewed, extract.index[extract["policy_id"] == "KR-TL-0002"][0],
                          extract.index[extract["policy_id"] == "KR-TL-0006"][0]):
                _refused_exactly(_point(model, label).mort_table_mean_anchor,
                                 f"point_id {label}: mort_table.csv has no rate at "
                                 f"attained age {age}")
        finally:
            _release_all(model)
            model.close()


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# arrays, asked directly, are held from the table's first age (KRLIB-SEC-PLAN.md §4, after
# JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` and ``Data.acc_mort_table_array()`` hold the table's
    ages alone, from its first, and pad nothing below it (KRLIB-SEC-PLAN.md §4, after
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), each is the
    shipped table's array, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first age moved; and the first point's frame is refused by name, as it was
    before, by the mortality reader, its whole message held.  The compiled model's arrays
    and the first point's frame are held alike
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
        np.testing.assert_array_equal(data.acc_mort_table_array(),
                                      shipped.acc_mort_table_array())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, f"point_id {p.point_id()}: mort_table.csv has no "
                                      f"rate at attained age 40")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports and Data's own cells read.  Every other Data cell is a vector, an int or a
# float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "lapse_pool", "mort_table", "rate_class_table",
           "rate_class_ratios", "prem_rate_table", "prem_anchor_table", "lapse_table")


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
    each vector is of R5's kind, int64 for ages, months, terms, codes, flags and keys,
    float64 for counts, amounts, rates, relativities and shares, as the table states it: a
    month held as a float64 reads the same numbers, and compiled reads a double through
    ``int()``, Python arithmetic, which neither C3 nor C5 sees.  Every cell is in the
    table, and every cell the table names is a cell.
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


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[point, lag]`` those by the pool's width, ``[sex, age]`` the two sexes by the
    mortality table's ages, its first to its last, ``[cell]`` the published premium cells,
    ``[form, sex]`` the two forms by the two sexes, and ``scalar`` an int or a float, and
    the vector must have that shape.  The From column must name only columns of the table
    the vector reads, the model point table, the rate-class table for the relativities,
    the mortality table for its arrays and the premium table for a premium vector, or
    their values, and only files ``Data`` reads; and where it names one column alone, as
    read, ``0/1`` or ``0.0 where blank``, the vector must be that column, element by
    element, the anchor's by form and sex.  And the *Codes* table must list exactly the
    timings and the kinds, each with the value the model's Reference of that name holds
    and the cell it is a code of.  A table the docutils build renders without a fault can
    still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    prem = data.prem_rate_table().reset_index()
    anchors = data.prem_anchor_table()
    mort = data.mort_table().reset_index()
    classes = data.rate_class_table().reset_index()
    n = len(table)
    ages = data.mort_age_last() - data.mort_age_first() + 1
    shapes = {"[point]": (n,), "[point, lag]": (n, data.lapse_pool_max() + 1),
              "[sex, age]": (2, ages), "[cell]": (data.prem_cell_count(),),
              "[form, sex]": (2, 2), "scalar": ()}
    files = {data.model_point_file, data.lapse_pool_file, data.mort_table_file,
             data.rate_class_file, data.prem_rate_file, data.lapse_table_file}
    pairs = [(f, s) for f in ("pure", "rop") for s in ("M", "F")]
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
        sources = ([prem] if shape in ("[cell]", "[form, sex]")
                   else [mort] if shape == "[sex, age]"
                   else [table, classes] if name.startswith("class_") else [table])
        known = set()
        for frame in sources:
            known |= set(frame.columns) | {
                v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
                for v in frame[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"(the anchor's )?``(\w+)``(, 0/1|, 0\.0 where blank)?", came)
        if alone:
            column = alone.group(2)
            if alone.group(1):
                want = np.array([anchors.loc[pair, column] for pair in pairs],
                                dtype=dtype).reshape(2, 2)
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
    or a ``bool``.
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cell in space.cells.items()
                   if not cell.parameters and name not in reporting)
    assert {"point_id", "sex_code", "is_gaengsin", "form_code", "is_rop",
            "is_current_term", "policy_term", "pay_term", "duration_mth_init",
            "class_mort_ratio", "class_prem_ratio", "mort_table_mean_anchor"} <= set(names)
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


def _menu(column):
    """The menu ``Data.model_point_table`` holds ``column`` to, read from its formula: the
    literal tuple of ints its ``isin`` holds the column's numbers to, the numbers bound to
    a local of the column's name's first word (``term``, ``expiry``, ``pay``)."""
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    func = next(node for node in ast.parse(source).body
                if isinstance(node, ast.FunctionDef) and node.name == "model_point_table")
    found = [tuple(e.value for e in node.args[0].elts) for node in ast.walk(func)
             if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "isin"
             and isinstance(node.func.value, ast.Name) and node.func.value.id == column
             and node.args and isinstance(node.args[0], ast.Tuple)
             and all(isinstance(e, ast.Constant) and type(e.value) is int
                     for e in node.args[0].elts)]
    assert len(found) == 1, (column, found)
    return found[0]


def _cycle():
    """The 갱신형 cycle ``Data.model_point_table`` holds a renewable point's term to, read
    from its formula: the int its ``term != n`` compares the term with."""
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    func = next(node for node in ast.parse(source).body
                if isinstance(node, ast.FunctionDef) and node.name == "model_point_table")
    found = [node.comparators[0].value for node in ast.walk(func)
             if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name)
             and node.left.id == "term" and isinstance(node.ops[0], ast.NotEq)
             and isinstance(node.comparators[0], ast.Constant)]
    assert len(found) == 1, found
    return found[0]


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References and ``Data``'s menus, read from its formula,
    and holds each size to the comment's derivation from them: ``t`` to ``12 * (90 -
    issue_age_min) + future_horizon_mth + 2``, 90 the latest 세만기 expiry; ``k`` to
    ``ceil((renew_ceiling_max - issue_age_min) / 10) + 1``, 10 the 갱신형 cycle; ``lag``
    to ``12 * (90 - issue_age_min)``; ``x`` to ``issue_age_max + 30``, 30 the longest
    년만기 term; and ``(x, m)`` to ``renew_ceiling_max`` by ``90 - issue_age_min + 1``.
    The longest cover is the 세만기 point's to its latest expiry, longer than the 갱신형's
    to its ceiling and the longest 년만기 term, which is asserted, and so is that the
    latest expiry lies past the ceiling.  The two 2-D caches of ``t`` share one inner
    width, the kinds' 6, the wider, since gcc refuses two widths of one outer size and
    MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record --
    M8*), and the third 2-D cache, ``(x, m)``'s, has an outer size of its own; and the
    codes are dense from 0, ints, as the caches index them.  A change to a bound, a menu
    or a size is derived again in the comment and here.  And each cell takes the
    parameters the comment sizes it by, read from the model's source: ``lag`` the pool's
    accessor alone, ``k`` the cycle's six cells, ``x`` the mortality table's two readers,
    ``(x, m)`` ``mort_table_mean``, ``(t, timing)`` and ``(t, kind)`` the count and the
    claims, and ``t`` every other cell with a parameter, so that a cell renamed off its
    cache is held here as well as by C3 on a build.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (90 - issue_age_min) + future_horizon_mth + 2",
                    "ceil((renew_ceiling_max - issue_age_min) / 10) + 1",
                    "12 * (90 - issue_age_min)", "issue_age_max + 30",
                    "renew_ceiling_max by 90 - issue_age_min + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    latest, longest, cycle = max(_menu("expiry")), max(_menu("term")), _cycle()
    assert (latest, longest, cycle) == (90, 30, 10), (latest, longest, cycle)
    youngest, oldest, ceiling = (proj["issue_age_min"], proj["issue_age_max"],
                                 proj["renew_ceiling_max"])
    years = latest - youngest
    assert years > ceiling - youngest and years > longest and latest > ceiling
    t = 12 * years + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS))
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "k": -(-(ceiling - youngest) // cycle) + 1, "lag": 12 * years,
                     "x": oldest + longest, ("x", "m"): (ceiling, years + 1)}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (974, 6)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    cells = {"lag": {"lapse_pool_init"},
             "k": {"term_start_age", "term_len", "term_pay_years", "pay_factor",
                   "prem_rate_mth_k", "premium_mth_pp_k"},
             "x": {"mort_rate_at_age", "acc_mort_rate_at_age"},
             ("x", "m"): {"mort_table_mean"},
             ("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims"}}
    assert {key: names for key, names in taking.items() if key != "t"} == cells, taking
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    for names in cells.values():
        assert all(name in comment for name in names), names


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    in the last month of the longest cover, a 세만기 point issued at 19 and covered to 90,
    needs the limit the comment states in the export, each chain head the last month reads
    bisected, and the reports and checks the sample runs in ascending ``t`` less, from a
    script's top level (measured at M2).  The limit is four times the first, rounded up to
    the thousand.  No build can tell a lower limit above the reports' need: a limit of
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


# What the C step's Data cannot hold, or a cell cannot take, as (case, the table's edit,
# the call, its arguments, the message): a point_id that is not a whole number below 2**53,
# which Data.point_id refuses when a refusal first names a point, here a point past its
# cover, whose pool rows go with its label (_not_held_pool); a timing and a kind no cell
# takes, each refused by the cell, as Term_KR_S's are, ValueError and its message.  The
# point moved past its cover is the anchor cell in its last covered month, point 12, moved
# to policy month 240, the end of its 20-year term, where no premium of a term under way
# is read, so its column is blank there.
NOT_HELD_POINT = 12


def _past_its_cover(table):
    """The committed table with :data:`NOT_HELD_POINT` moved to the end of its cover."""
    return _then(_set("duration_mth", [NOT_HELD_POINT], 240),
                 _set("premium_mth_pp_init", [NOT_HELD_POINT], float("nan")))(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_cover(t).rename(index={NOT_HELD_POINT: 12.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [12.5] "
     "is not"),
    ("a label of 2**53", lambda t: _past_its_cover(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 9), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 9), "invalid kind"),
]


def _not_held_pool(pool):
    """The committed pool without the rows of :data:`NOT_HELD_POINT`, whose label the
    cases change: a pool row naming a label the table no longer holds is refused by
    ``Data.lapse_pool``, which every other point reads."""
    return pool[pool["point_id"] != NOT_HELD_POINT].reset_index(drop=True)


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor cell in its last covered month, the table's twelfth
    row, moved past its cover, a refusal of ``proj_len()``'s, which meets the label's own
    first, before ``proj_len()`` reads the pool, which holds none of its rows
    (:func:`_not_held_pool`).  A projection that names no point reads no label, and runs.
    And a timing or a kind no cell takes is refused by the cell, as ``Term_KR_S``'s are
    (:data:`NOT_HELD`), on point 1: compiled, a code past a cache raises ``IndexError``
    instead, which the compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t),
                         _not_held_pool if edit is not None else None)
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 240
        del p
    finally:
        _release_all(model)
        model.close()


# A divisor the inputs the model accepts can bring to 0, as (case, the tables' edits, the
# References, the S point and the call that meets it): the 적용이율, prem_int_rate, at 0 on a
# shortened payer, whose uplift's denominator, 1 - v^m_p, is then 0; and a premium of 0 at
# today's scale under way, which a premium table's rate of 0 gives, here the 갱신형
# anchor's first cycle's published cell, which the decline at the cycle's end divides the
# renewed premium by.  Each raises Python's own ZeroDivisionError, "float division by
# zero", in Term_KR_S as here; compiled, where a division by a C double raises Cython's own
# words, "float division", the model checks each divisor first and raises Python's
# (USLIB-SEC-PLAN.md §7.3, *For M17 and later*, item 8; *Record -- M20*; KRLIB-SEC-PLAN.md
# §6.1, *Record — M1*, *Decided* 5).  Data refuses the other divisors §6.1 names, a table
# rate of 0 and a first-year lapse rate of 0, and the frame a prem_int_rate or an
# accel_disc_rate at -1.
ZERO_DIVISORS = [
    ("a pricing rate of 0 on a shortened payer", {}, {"prem_int_rate": 0.0}, 5,
     "result_cf", ()),
    ("a premium of 0 at today's scale",
     {PREM: _written("prem_mth_per_100m", 0.0, _prem("pure", "M", 40, 10))}, {}, 3,
     "renewal_decline_rate", (119,)),
]


@pytest.mark.parametrize("case, edits, refs, s_point, cell, args", ZERO_DIVISORS,
                         ids=[c[0] for c in ZERO_DIVISORS])
def test_a_divisor_the_inputs_bring_to_0_raises_python_s_zero_division(
        tmp_path, case, edits, refs, s_point, cell, args):
    """Each divisor the accepted inputs can bring to 0 raises what ``Term_KR_S`` raises.

    ``Term_KR_S`` raises ``ZeroDivisionError: float division by zero`` at each of
    :data:`ZERO_DIVISORS`, Python's words, where a compiled division by a C double raises
    Cython's, ``float division``.  So each divisor is checked before the division, and
    raises Python's words in both engines: here S and this model, each read on the same
    edited tables with the same References, must raise the same error on the twin of the
    S point, through the same call, and through its report.  The compiled refusal test
    holds the compiled model to the same.
    """
    folder = _sec_inputs(tmp_path / "sec", _committed(), edits=edits)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("zero_s"))
    sec = mx.read_model(folder, name=_name("zero"))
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
        assert outcomes == ["ZeroDivisionError: float division by zero"] * 4, outcomes
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16; the decline's elasticity at 2,000, the 갱신형 anchor's
# first jump, 21,000 / 9,000, to that power; the 적용이율 just above -1 on the shortened
# 세만기 payer, a discount factor of about 1e9 to the power of its 35-year term in the
# shortened-pay uplift; and the acceleration's discount at -50% over a prognosis of 12,288
# months, a factor of 2 to the power 1,024.  Python's float power raises OverflowError past
# the largest float, where C's pow gives an infinity, so each cell calls Python's own power
# where its is infinite from a finite base and power, and raises the platform's message in
# both engines (USLIB-SEC-PLAN.md, *Record -- M22*).  KRLIB-SEC-PLAN.md §6.1's C list names
# the first two; the 적용이율 and the acceleration's discount reach the other two on
# inputs the frame accepts, which the C step found (M2).
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
    ("the decline's elasticity past the largest float", {"renewal_decline_beta": 2000.0},
     3, "renewal_decline_rate", (119,)),
    ("the pricing rate just above -1 on a shortened payer",
     {"prem_int_rate": -0.999999999}, 9, "pay_factor", (1,)),
    ("the acceleration's discount over a long prognosis",
     {"accel_disc_rate": -0.5, "accel_prognosis_months": 12288.0}, 7, "accel_payout_pp",
     (0,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns E's value, the infinity Term_KR_S's power gives;
# without that half it would raise the float Python's power returns, which is no exception,
# a TypeError in both engines.  It runs on the full grid, the NaN inflation of NAN_INPUTS
# holding the half by default (KR6).
INFINITE_BASES = [
    ("expense inflation at infinity", {"inflation_rate": math.inf}, 1, "inflation_factor",
     (192,)),
]


@pytest.mark.parametrize(
    "case, refs, s_point, cell, args",
    [*[pytest.param(*c, id=c[0]) for c in OVERFLOWS],
     *[pytest.param(*c, id=c[0], marks=FULL_ONLY) for c in INFINITE_BASES]])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Term_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point, through
    the same call and through its report (:data:`OVERFLOWS`).  The compiled refusal test
    holds the compiled model, whose C power gives an infinity there, to the same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return, ``Term_KR_S``'s values on the twin, the infinity its power
    gives and a report whose every column is S's to T1's 1e-9 over the months of cover,
    which are the frame's, each infinity and NaN in S's place, the expenses infinite from
    the first anniversary.  On the full grid; the NaN inflation of :data:`NAN_INPUTS` holds
    the finite-base half by default.
    """
    s = mx.read_model(model_path(TWIN), name=_name("overflow_s"))
    sec = mx.read_model(model_path(SEC), name=_name("overflow"))
    try:
        for model in (s, sec):
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
        outcomes, values = [], []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.result_cf):
                try:
                    values.append(call())
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    values.append(None)
                    outcomes.append(_raised(err))
        if case not in {c[0] for c in INFINITE_BASES}:
            assert outcomes[0].startswith("OverflowError"), outcomes
            assert outcomes == [outcomes[0]] * 4, outcomes
            return
        assert outcomes == ["returned"] * 4, outcomes
        s_value, s_report, sec_value, sec_report = values
        assert repr(sec_value) == repr(s_value) == "inf", (s_value, sec_value)
        assert list(sec_report.columns) == list(s_report.columns), sec_report.columns
        assert sec_report.index.equals(s_report.index), sec_report.index
        assert len(sec_report) == _row(sec, "twin", s_point, 0).proj_len()
        apart = [column for column in s_report.columns
                 if not np.isclose(sec_report[column].to_numpy(dtype=float),
                                   s_report[column].to_numpy(dtype=float),
                                   rtol=1e-9, atol=0.0, equal_nan=True).all()]
        assert not apart, apart
        assert np.isinf(sec_report["expenses"].to_numpy(dtype=float)[12:]).all()
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


# A waiver rate past 1, which the frame refuses on a waiver point alone, the point that
# reads it as a rate (JPLIB-SEC-PLAN.md §4, M5's rule): on a point without the waiver no
# formula reads the two monthly waiver rates, the waived share being 0, so each answers
# 0.0 before its rate is read, as reinstate_rate_eff() does off a reinstatement point;
# past 1 its power would be a complex number in modelx and NaN compiled, where C's pow
# takes a negative base (M2's review, finding 1).
WAIVER_PAST_1 = {"wop_inc_rate": 1.5, "wop_rec_rate": 1.5}


def test_a_waiver_rate_past_1_moves_no_point_without_the_waiver(sec_model, tmp_path):
    """At a waiver rate past 1, a point without the waiver projects as at the shipped rate,
    its two monthly waiver rates 0.0, and a waiver point is refused by its frame.

    On the committed points, at :data:`WAIVER_PAST_1`: each point without the waiver gives
    ``wop_inc_rate_mth()`` and ``wop_rec_rate_mth()`` the float 0.0, every check True and
    ``result_cf()`` and ``result_pols()`` the shipped model's, equal; and each waiver point
    is refused by ``proj_len()``, naming the rate.  C4's full sweep evaluates every
    parameterless cell on every point, so an unguarded rate there is a value the two
    engines part on, which the compiled section's case at the same rates holds.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("waiver_past_1"))
    found, seen = [], set()
    try:
        for ref, value in WAIVER_PAST_1.items():
            setattr(model.Projection, ref, value)
        table = model.Data.model_point_table()
        for key, label in zip(point_keys(model), table.index):
            p = projection(model, key)
            if p.waiver():
                seen.add("waiver")
                _refused(p.proj_len, f"point_id {label}: wop_inc_rate must be a number "
                                     f"from 0 to 1, not 1.5")
            else:
                seen.add("none")
                rates = (p.wop_inc_rate_mth(), p.wop_rec_rate_mth())
                if rates != (0.0, 0.0) or {type(r) for r in rates} != {float}:
                    found.append(f"point {label}: the monthly waiver rates {rates!r}")
                shipped = _point(sec_model, label)
                for report in ("result_cf", "result_pols"):
                    if not p.cells[report]().equals(shipped.cells[report]()):
                        found.append(f"point {label}: {report}() moved")
                checks = {c: p.cells[c]() for c in p.cells
                          if c.startswith("check_") and not c.endswith("_resid")}
                if not all(checks.values()):
                    found.append(f"point {label}: {checks}")
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert seen == {"waiver", "none"} and not found, (seen, found)


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M1 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Term_KR_SEC --check`` runs the same comparison from the command line.  Until the
    freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Term_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Term_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Term_KR_SEC's fingerprint, frozen from the model as M1 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Term_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (196.5791307003656, 1.0, (
                1.0, 0.848525135129227, 0.795507517486397, 0.7729339580288865,
                0.7584718208001523)),
            "premiums": (2964413.290961513, 15080.0, (
                15080.0, 12795.759037748743, 11996.253363694866, 11655.84408707561,
                11437.755057666296)),
            "claims_death": (2063167.168507368, 16666.888717175072, (
                4605.332987672738, 5174.694558630979, 7190.31096419464, 10736.854290107205,
                16611.537844350118)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (6189.501505522104, 50.000666151525216, (
                13.815998963018217, 15.524083675892939, 21.570932892583922,
                32.21056287032162, 49.83461353305035)),
            "expenses": (594050.3133695514, 122000.0, (
                122000.0, 1836.9417896644422, 1901.4102448623526, 2039.7398857384906,
                2209.900445178329)),
            "commissions": (192196.36327656195, 108576.0, (
                108576.0, 383.8727711324623, 359.887600910846, 349.67532261226825,
                343.1326517299889)),
            "net_cf": (108809.94430250954, 220115.14898663576, (
                -220115.14898663576, 5384.725834644965, 2523.0736208344433,
                -1502.635974252676, -7776.65049712519)),
        },
        "result_pols": {
            "pols_if": (196.5791307003656, 1.0, (
                1.0, 0.848525135129227, 0.795507517486397, 0.7729339580288865,
                0.7584718208001523)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.020631671685073683, 0.00016666888717175072, (
                4.605332987672739e-05, 5.1746945586309796e-05, 7.190310964194641e-05,
                0.00010736854290107205, 0.00016611537844350116)),
            "pols_lapse": (0.22112584401691968, 0.003916430249737208, (
                0.003916430249737208, 0.001466509470484121, 0.0004989502442659347,
                0.00017660965616778966, 6.322112370131884e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7582424842980076, 0.7582424842980076, (
                0.0, 0.0, 0.0, 0.0, 0.7582424842980076)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (7.912654706607077, 0.1100131841143048, (
                0.0, 0.06973971328205034, 0.023085763760389656, 0.008097343555803922,
                0.0028924866040493232)),
            "pols_payer": (196.5791307003656, 1.0, (
                1.0, 0.848525135129227, 0.795507517486397, 0.7729339580288865,
                0.7584718208001523)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.31076666399999997, 0.0026249955, (
                0.0005524999999999999, 0.0007315695, 0.0010840985, 0.0016656515000000002,
                0.0026249955)),
            "mort_rate_mth": (0.02591611863427179, 0.00021901324991646653, (
                4.605332987672739e-05, 6.0984575994238455e-05, 9.038646154990726e-05,
                0.0001389103710424111, 0.00021901324991646653)),
            "lapse_rate": (2.970863476467337, 0.046, (
                0.046, 0.020544877274229833, 0.007501285600140841, 0.002738847494867292,
                0.001)),
            "lapse_rate_mth": (0.2505594889486309, 0.003916610622698213, (
                0.003916610622698213, 0.0017284095068951233, 0.0006272666640113611,
                0.00022852430101460985, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (43430400.0, 180960.0, (
                180960.0, 180960.0, 180960.0, 180960.0, 180960.0)),
        },
    },
    2: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (197.3564282049806, 1.0, (
                1.0, 0.8494866112057828, 0.7979690097220026, 0.7779932677803536,
                0.7680887325881475)),
            "premiums": (1580824.9899218949, 8010.0, (
                8010.0, 6804.387755758321, 6391.731767873241, 6231.7260749206325,
                6152.390748031061)),
            "claims_death": (1063462.9677597324, 7106.190155138215, (
                3046.3436930472376, 3190.0739789653144, 3973.9066629870817,
                5236.523167003036, 7092.467844316798)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (3190.3889032791967, 21.318570465414645, (
                9.139031079141713, 9.570221936895944, 11.921719988961245, 15.70956950100911,
                21.277403532950395)),
            "expenses": (596111.6676993945, 122000.0, (
                122000.0, 1839.0232549171114, 1907.29366701934, 2053.091189284126,
                2237.92049425426)),
            "commissions": (102274.93130797293, 57672.0, (
                57672.0, 204.13163267274962, 191.75195303619722, 186.95178224761898,
                184.5717224409318)),
            "net_cf": (-184214.9657484843, 174717.48272412637, (
                -174717.48272412637, 1561.5886672662496, 306.8577648416603,
                -1260.5496331151576, -3383.846716513879)),
        },
        "result_pols": {
            "pols_if": (197.3564282049806, 1.0, (
                1.0, 0.8494866112057828, 0.7979690097220026, 0.7779932677803536,
                0.7680887325881475)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.010634629677597325, 7.106190155138215e-05, (
                3.0463436930472376e-05, 3.1900739789653144e-05, 3.973906662987082e-05,
                5.2365231670030366e-05, 7.092467844316798e-05)),
            "pols_lapse": (0.2214115932494592, 0.0039164913092775274, (
                0.0039164913092775274, 0.001468205597246267, 0.000500514431721014,
                0.00017777840098561262, 6.403083676084538e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7679537770729434, 0.7679537770729434, (
                0.0, 0.0, 0.0, 0.0, 0.7679537770729434)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (7.922404276252104, 0.11004305959246945, (
                0.0, 0.06978891061593823, 0.02314026825429039, 0.008139879109998515,
                0.0029225145385734625)),
            "pols_payer": (197.3564282049806, 1.0, (
                1.0, 0.8494866112057828, 0.7979690097220026, 0.7779932677803536,
                0.7680887325881475)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.158240148, 0.0011075075, (
                0.0003655, 0.0004505425, 0.0005974394999999999, 0.000807398, 0.0011075075)),
            "mort_rate_mth": (0.01319112285774926, 9.233917311113338e-05, (
                3.0463436930472376e-05, 3.755296360041793e-05, 4.9800263100086006e-05,
                6.730807815269468e-05, 9.233917311113338e-05)),
            "lapse_rate": (2.970863476467337, 0.046, (
                0.046, 0.020544877274229833, 0.007501285600140841, 0.002738847494867292,
                0.001)),
            "lapse_rate_mth": (0.2505594889486309, 0.003916610622698213, (
                0.003916610622698213, 0.0017284095068951233, 0.0006272666640113611,
                0.00022852430101460985, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (23068800.0, 96120.0, (
                96120.0, 96120.0, 96120.0, 96120.0, 96120.0)),
        },
    },
    3: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (244.89036195534248, 1.0, (
                1.0, 0.7268743822842945, 0.5080959105773146, 0.37084045462343856,
                0.2533886359518467)),
            "premiums": (11517624.039586559, 59580.7290307819, (
                9000.0, 6490.155325254829, 10585.666620905702, 20602.899783118744,
                50528.50039348098)),
            "claims_death": (7375134.91554273, 47885.98257064023, (
                4605.332987672738, 6569.9603405951975, 11127.973664480403,
                23100.21416488693, 46877.44356932409)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (22125.40474662819, 143.6579477119207, (
                13.815998963018217, 19.70988102178559, 33.38392099344121, 69.30064249466079,
                140.63233070797224)),
            "expenses": (794010.9528127821, 122000.0, (
                122000.0, 1737.3643451797864, 1480.3995984894348, 1317.1101045810194,
                1097.043448021455)),
            "commissions": (407159.560868093, 64800.0, (
                64800.0, 194.70465975764486, 317.56999862717106, 618.0869934935623,
                1515.8550118044293)),
            "net_cf": (2919193.2056163237, 182419.14898663576, (
                -182419.14898663576, -2031.583901299585, -2373.6605616847482,
                -4501.812122337427, 897.5260336230342)),
        },
        "result_pols": {
            "pols_if": (244.89036195534248, 1.0, (
                1.0, 0.7268743822842945, 0.5080959105773146, 0.37084045462343856,
                0.2533886359518467)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.07375134915542732, 0.00047885982570640233, (
                4.605332987672739e-05, 6.569960340595198e-05, 0.00011127973664480404,
                0.0002310021416488693, 0.00046877443569324085)),
            "pols_lapse": (0.35257867924407665, 0.003916430249737208, (
                0.003916430249737208, 0.0011617098719515393, 0.0003025434539355254,
                8.25306485688701e-05, 2.1086321436208733e-05)),
            "pols_decline": (0.3207711964057784, 0.1451293945617874, (
                0.0, 0.1451293945617874, 0.10153641747734686, 0.07410538436664416, 0.0)),
            "pols_maturity": (0.2528987751947172, 0.2528987751947172, (
                0.0, 0.0, 0.0, 0.0, 0.2528987751947172)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (12.677602592916697, 0.1202382574299367, (
                0.0, 0.04839467565852411, 0.012362967265710565, 0.0033702971794966363,
                0.000878027344448198)),
            "pols_payer": (243.9543658027302, 1.0, (
                1.0, 0.7211283694727588, 0.5040793629002716, 0.367908924698549,
                0.2513855740969203)),
            "pols_waived": (0.9359961526122793, 0.005746012811535682, (
                0.0, 0.005746012811535682, 0.0040165476770431235, 0.0029315299248895213,
                0.0020030618549264027)),
            "mort_rate": (2.58911598, 0.0219757555, (
                0.0005524999999999999, 0.0010840985, 0.0026249955, 0.007449425500000001,
                0.0219757555)),
            "mort_rate_mth": (0.21691150396517722, 0.0018500215447007085, (
                4.605332987672739e-05, 9.038646154990726e-05, 0.00021901324991646653,
                0.000622915161409332, 0.0018500215447007085)),
            "lapse_rate": (5.787062696974897, 0.046, (
                0.046, 0.019012730222704256, 0.007123547490240693, 0.0026689974691334367,
                0.001)),
            "lapse_rate_mth": (0.4878081955378799, 0.003916610622698213, (
                0.003916610622698213, 0.0015983709325905204, 0.0005955759988935938,
                0.00022268900055355534, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.6000000000000001, 0.2, (
                0.0, 0.2, 0.2, 0.2, 0.0)),
            "term_index": (1200.0, 4.0, (
                1.0, 1.0, 2.0, 3.0, 4.0)),
            "prem_pp": (413280000.0, 2412000.0, (
                108000.0, 108000.0, 252000.0, 672000.0, 2412000.0)),
        },
    },
    4: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (108.00143786016062, 1.0, (
                1.0, 0.9164127585937581, 0.8858328252314337, 0.8745203320670668,
                0.8689868899833214)),
            "premiums": (968241.6164609744, 9000.0, (
                9000.0, 8231.778280169992, 7941.186035161948, 7824.10329164713,
                7759.057175571265)),
            "claims_death": (700446.1747486487, 7869.492561171581, (
                4605.332987672738, 4836.221552817971, 5402.2139248517315, 6719.617952062929,
                7854.465011885097)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (2101.338524245946, 23.608477683514742, (
                13.815998963018217, 14.508664658453913, 16.206641774555195,
                20.158853856188788, 23.56339503565529)),
            "expenses": (356071.19336881116, 122000.0, (
                122000.0, 1906.871668081892, 1917.7078768283266, 2009.0979430266575,
                2077.0395488985623)),
            "commissions": (90678.0881743255, 64800.0, (
                64800.0, 246.95334840509975, 238.23558105485844, 234.7230987494139,
                232.77171526713795)),
            "net_cf": (-181055.17835505685, 182419.14898663576, (
                -182419.14898663576, 1227.223046206575, 366.8220106524765,
                -1159.4945560480592, -2428.7824955151873)),
        },
        "result_pols": {
            "pols_if": (108.00143786016062, 1.0, (
                1.0, 0.9164127585937581, 0.8858328252314337, 0.8745203320670668,
                0.8689868899833214)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.007004461747486487, 7.86949256117158e-05, (
                4.605332987672739e-05, 4.836221552817971e-05, 5.402213924851732e-05,
                6.719617952062929e-05, 7.854465011885096e-05)),
            "pols_lapse": (0.1241596351567792, 0.003916430249737208, (
                0.003916430249737208, 0.001513858575632875, 0.0006216904149484093,
                0.00017081404183428125, 7.244223746789448e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.8688359030957347, 0.8688359030957347, (
                0.0, 0.0, 0.0, 0.0, 0.8688359030957347)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (4.40520157435525, 0.09279091085300598, (
                0.0, 0.08224794169271747, 0.03899617796996497, 0.01321788936382042,
                0.004444100804211936)),
            "pols_payer": (107.58240182899718, 1.0, (
                1.0, 0.9146420311299991, 0.8823540039068831, 0.8693448101830145,
                0.8621174639523628)),
            "pols_waived": (0.419036031163453, 0.006869426030958639, (
                0.0, 0.0017707274637590977, 0.0034788213245505522, 0.005175521884052381,
                0.006869426030958639)),
            "mort_rate": (0.09399565200000001, 0.0010840985, (
                0.0005524999999999999, 0.000633097, 0.0007315695, 0.0009216634999999999,
                0.0010840985)),
            "mort_rate_mth": (0.007835916307251445, 9.038646154990726e-05, (
                4.605332987672739e-05, 5.277339831277761e-05, 6.0984575994238455e-05,
                7.683775557487671e-05, 9.038646154990726e-05)),
            "lapse_rate": (1.5704655027412389, 0.046, (
                0.046, 0.019645183568823218, 0.008389852988103515, 0.002341540858544163,
                0.001)),
            "lapse_rate_mth": (0.1326052882854536, 0.003916610622698213, (
                0.003916610622698213, 0.001652026837376197, 0.0007018574081679718,
                0.0001953381317123526, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (120.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (12960000.0, 108000.0, (
                108000.0, 108000.0, 108000.0, 108000.0, 108000.0)),
        },
    },
    5: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (208.42445407002253, 1.0, (
                1.0, 0.8870659259637447, 0.8722210579563907, 0.8357228032875073,
                0.7991256514371603)),
            "premiums": (716061.6366612436, 6620.0, (
                6620.0, 5872.37642987999, 5774.103403671306, 0.0, 0.0)),
            "claims_death": (508324.8803992943, 3641.8152644857655, (
                1344.013266413313, 1435.5059968883647, 1882.4909313188655,
                2548.3100403602493, 3611.506998358474)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (3049.9492823957653, 21.850891586914592, (
                8.064079598479879, 8.613035981330189, 11.294945587913192,
                15.289860242161495, 21.669041990150845)),
            "expenses": (623703.4902910969, 122000.0, (
                122000.0, 1920.3773726066727, 2084.769809119145, 2205.4369814904726,
                2328.350354534421)),
            "commissions": (66813.6639881685, 47664.0, (
                47664.0, 176.17129289639968, 173.2231021101392, 0.0, 0.0)),
            "net_cf": (-485830.3472997118, 164396.0773460118, (
                -164396.0773460118, 2331.708731507222, 1622.324615535243,
                -4769.036882092883, -5961.526394883046)),
        },
        "result_pols": {
            "pols_if": (208.42445407002253, 1.0, (
                1.0, 0.8870659259637447, 0.8722210579563907, 0.8357228032875073,
                0.7991256514371603)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.010166497607985886, 7.28363052897153e-05, (
                2.6880265328266262e-05, 2.8710119937767293e-05, 3.764981862637731e-05,
                5.0966200807204984e-05, 7.223013996716948e-05)),
            "pols_lapse": (0.19131474665922069, 0.003916505343165488, (
                0.003916505343165488, 0.0006225736412606681, 7.271528453745547e-05,
                0.0005591678134653288, 0.000534665564399517)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7985187557327936, 0.7985187557327936, (
                0.0, 0.0, 0.0, 0.0, 0.7985187557327936)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (6.5280756105529445, 0.0928186753727316, (
                0.0, 0.03902830023479094, 0.004456488743150449, 0.020403542377355612,
                0.01951957061166324)),
            "pols_payer": (108.16641037178906, 1.0, (
                1.0, 0.8870659259637447, 0.8722210579563907, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.142874664, 0.0010840985, (
                0.0003225155, 0.000388314, 0.0005178625, 0.0007315695, 0.0010840985)),
            "mort_rate_mth": (0.011909945724651205, 9.038646154990726e-05, (
                2.6880265328266262e-05, 3.236526068406409e-05, 4.3165454769678036e-05,
                6.0984575994238455e-05, 9.038646154990726e-05)),
            "lapse_rate": (2.5304655027412393, 0.046, (
                0.046, 0.008389852988103515, 0.001, 0.008, 0.008)),
            "lapse_rate_mth": (0.2129001296788915, 0.003916610622698213, (
                0.003916610622698213, 0.0007018574081679718, 8.337155219761971e-05,
                0.0006691236782786492, 0.0006691236782786492)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (19065600.0, 79440.0, (
                79440.0, 79440.0, 79440.0, 79440.0, 79440.0)),
        },
    },
    6: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (196.38558931612135, 1.0, (
                1.0, 0.8481915031914832, 0.7949927848120282, 0.7719682207992381,
                0.7550970610761023)),
            "premiums": (8690062.32723837, 44250.0, (
                44250.0, 37532.47401622313, 35178.430727932246, 34159.593770366286,
                33413.04495261753)),
            "claims_death": (724366.0511691254, 6854.421560625349, (
                1584.6052641610431, 1712.704199557918, 2202.269291365796,
                3736.7910698568894, 6825.474950769884)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (8016046.204558366, 8016046.204558366, (
                0.0, 0.0, 0.0, 0.0, 8016046.204558366)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (7243.660511691254, 68.54421560625349, (
                15.84605264161043, 17.12704199557918, 22.02269291365796, 37.36791069856889,
                68.25474950769885)),
            "expenses": (593535.0577999486, 122000.0, (
                122000.0, 1836.2195217864082, 1900.179938474422, 2037.19134620805,
                2200.067669837143)),
            "commissions": (563715.0730318634, 318600.0, (
                318600.0, 1125.9742204866939, 1055.3529218379674, 1024.7878131109885,
                1002.3913485785258)),
            "net_cf": (-1214843.7198326243, 7992729.348324441, (
                -397950.45131680265, 32840.44903239654, 29998.605883340406,
                27323.45563049179, -7992729.348324441)),
        },
        "result_pols": {
            "pols_if": (196.38558931612135, 1.0, (
                1.0, 0.8481915031914832, 0.7949927848120282, 0.7719682207992381,
                0.7550970610761023)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.024145535038970843, 0.00022848071868751164, (
                5.282017547203477e-05, 5.709013998526393e-05, 7.340897637885987e-05,
                0.00012455970232856298, 0.00022751583169232947)),
            "pols_lapse": (0.22104785436231314, 0.003916403746637867, (
                0.003916403746637867, 0.0014659235826431243, 0.0004986264250384211,
                0.00017638503314472865, 6.293464569373778e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7548066105987162, 0.7548066105987162, (
                0.0, 0.0, 0.0, 0.0, 0.7548066105987162)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (7.910017161863998, 0.1100008575912029, (
                0.0, 0.06972110470641146, 0.02307207031927511, 0.008090038843403329,
                0.0028836235431935475)),
            "pols_payer": (196.38558931612135, 1.0, (
                1.0, 0.8481915031914832, 0.7949927848120282, 0.7719682207992381,
                0.7550970610761023)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.36514398600000003, 0.003609695, (
                0.0006336579999999999, 0.000807398, 0.0011075075, 0.0019345234999999998,
                0.003609695)),
            "mort_rate_mth": (0.03045692909138964, 0.0003013067371340217, (
                5.282017547203477e-05, 6.730807815269468e-05, 9.233917311113338e-05,
                0.00016135340674983123, 0.0003013067371340217)),
            "lapse_rate": (2.970863476467337, 0.046, (
                0.046, 0.020544877274229833, 0.007501285600140841, 0.002738847494867292,
                0.001)),
            "lapse_rate_mth": (0.2505594889486309, 0.003916610622698213, (
                0.003916610622698213, 0.0017284095068951233, 0.0006272666640113611,
                0.00022852430101460985, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (127440000.0, 531000.0, (
                531000.0, 531000.0, 531000.0, 531000.0, 531000.0)),
        },
    },
    7: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (146.36869491339945, 1.0, (
                1.0, 0.8657636757551842, 0.8011570668767087, 0.751605505987693,
                0.6957021474860976)),
            "premiums": (5860602.544332514, 40040.0, (
                40040.0, 34665.17757723758, 32078.32895774342, 30094.28445974723,
                27855.913985343348)),
            "claims_death": (3645076.94822448, 35498.36720817249, (
                10968.871685455128, 13078.438806865663, 18629.281656849384,
                27015.785477165202, 34750.726961683424)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (194361.6344814868, 1892.832653468449, (
                584.8786896642123, 697.3643572069722, 993.3446353731791, 1440.5271265125768,
                1852.9672178752337)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (40500.85498027199, 394.42630231302763, (
                121.87635206061253, 145.3159867429518, 206.99201840943758,
                300.1753941907245, 386.1191884631491)),
            "expenses": (454827.47838145564, 122000.0, (
                122000.0, 1837.510677641615, 1840.555280514422, 1869.0539523861212,
                1835.92841805028)),
            "commissions": (450029.376414524, 288288.0, (
                288288.0, 1039.9553273171273, 962.3498687323025, 902.8285337924168,
                835.6774195603005)),
            "net_cf": (1075806.2518502956, 381923.62672718, (
                -381923.62672718, 17866.59242146325, 9445.805497864696, -1434.0860242998133,
                -11805.505220289044)),
        },
        "result_pols": {
            "pols_if": (146.36869491339945, 1.0, (
                1.0, 0.8657636757551842, 0.8011570668767087, 0.751605505987693,
                0.6957021474860976)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.13500284993424, 0.0013147543410434255, (
                0.00040625450686870845, 0.000484386622476506, 0.0006899733946981253,
                0.001000584647302415, 0.0012870639615438304)),
            "pols_lapse": (0.17063996100458861, 0.003915019481981093, (
                0.003915019481981093, 0.001473983258971325, 0.0004538318312771712,
                0.00014222893906247228, 5.789446338288179e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.6943571890611708, 0.6943571890611708, (
                0.0, 0.0, 0.0, 0.0, 0.6943571890611708)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (6.095983881925484, 0.10318191031908412, (
                0.0, 0.08424418986743211, 0.02699310408086232, 0.008982790755234633,
                0.002995457439831403)),
            "pols_payer": (146.36869491339945, 1.0, (
                1.0, 0.8657636757551842, 0.8011570668767087, 0.751605505987693,
                0.6957021474860976)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.063056896, 0.0219757555, (
                0.004864176, 0.0066932655, 0.0102858415, 0.015858705, 0.0219757555)),
            "mort_rate_mth": (0.1730241309850098, 0.0018500215447007085, (
                0.00040625450686870845, 0.0005594905816000972, 0.0008612211303183903,
                0.0013312630619802812, 0.0018500215447007085)),
            "lapse_rate": (2.268881814734166, 0.046, (
                0.046, 0.020251284833315723, 0.006782329983125268, 0.0022714608173563704,
                0.001)),
            "lapse_rate_mth": (0.19142733161507808, 0.003916610622698213, (
                0.003916610622698213, 0.0017034768744421669, 0.0005669587606693671,
                0.00018948575344868157, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (180.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (86486400.0, 480480.0, (
                480480.0, 480480.0, 480480.0, 480480.0, 480480.0)),
        },
    },
    8: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (291.8347683271685, 1.0, (
                1.0, 0.8356357177314585, 0.786785397719287, 0.7682510350720984,
                0.7594244825458641)),
            "premiums": (4564295.776636915, 15640.0, (
                15640.0, 13069.34262532001, 12305.32362032965, 12015.446188527618,
                11877.398907017316)),
            "claims_death": (3173412.409606638, 18454.352365362938, (
                5668.955203597115, 5652.932098296701, 7060.127411033358, 11028.466426584419,
                18433.235689701385)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1904.0474457639828, 11.072611419217763, (
                3.401373122158269, 3.3917592589780208, 4.2360764466200145,
                6.617079855950651, 11.059941413820832)),
            "expenses": (901190.9334068317, 122000.0, (
                122000.0, 1919.7655446678914, 2076.2932467571495, 2375.4009645479837,
                2697.2398700218564)),
            "commissions": (244023.12595428902, 112608.0, (
                112608.0, 392.0802787596003, 369.15970860988944, 360.4633856558285,
                356.32196721051946)),
            "net_cf": (243765.26022339333, 224640.35657671926, (
                -224640.35657671926, 5101.17294433684, 2795.507177482632,
                -1755.5016681165635, -9620.458561330266)),
        },
        "result_pols": {
            "pols_if": (291.8347683271685, 1.0, (
                1.0, 0.8356357177314585, 0.786785397719287, 0.7682510350720984,
                0.7594244825458641)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.006346824819213276, 3.6908704730725876e-05, (
                1.133791040719423e-05, 1.1305864196593402e-05, 1.4120254822066716e-05,
                2.2056932853168837e-05, 3.686647137940277e-05)),
            "pols_lapse": (0.320965361600027, 0.003916566216517874, (
                0.003916566216517874, 0.0012820167669293902, 0.00047660748970898206,
                0.00016149789059558282, 6.331132427177991e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7593440756392789, 0.7593440756392789, (
                0.0, 0.0, 0.0, 0.0, 0.7593440756392789)),
            "pols_reinstate": (0.08665626205851959, 0.0008731889104686933, (
                0.0, 0.000437513444987804, 0.00014988793893229338, 5.398524650937851e-05,
                1.9770889065746098e-05)),
            "pols_lapse_pool": (9.913076949730945, 0.09988878651703706, (
                0.0, 0.05004952145036097, 0.01714648932663391, 0.006175663363327001,
                0.0022616985780090715)),
            "pols_payer": (291.8347683271685, 1.0, (
                1.0, 0.8356357177314585, 0.786785397719287, 0.7682510350720984,
                0.7594244825458641)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.096187480391178, 0.0005823878029859999, (
                0.00013604644102499999, 0.000162343796802, 0.0002153399568705,
                0.00034447256236799995, 0.0005823878029859999)),
            "mort_rate_mth": (0.008016828092136219, 4.85452763595573e-05, (
                1.133791040719423e-05, 1.3529656471944485e-05, 1.794676777555626e-05,
                2.8710580065927083e-05, 4.85452763595573e-05)),
            "lapse_rate": (4.378163027938847, 0.046, (
                0.046, 0.018255868256547556, 0.007245146213052623, 0.0025197377278126376,
                0.001)),
            "lapse_rate_mth": (0.3691141860935465, 0.003916610622698213, (
                0.003916610622698213, 0.001534202147187913, 0.00060577642239934,
                0.00021022103460188735, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (360.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (67564800.0, 187680.0, (
                187680.0, 187680.0, 187680.0, 187680.0, 187680.0)),
        },
    },
    9: {"rows": 420, "months": (0, 104, 209, 314, 419),
        "result_cf": {
            "pols_if": (322.94974411388773, 1.0, (
                1.0, 0.8057149929577996, 0.7699643458214606, 0.7141275456900901,
                0.621693863189469)),
            "premiums": (21576403.98212245, 109490.0, (
                109490.0, 88217.73457894947, 84303.39622399172, 0.0, 0.0)),
            "claims_death": (13296645.354877468, 116712.58327868751, (
                6824.228627368978, 8773.007353117693, 16687.744014474833, 47615.60877309636,
                114558.42234431175)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (359874.2323925431, 3162.9426362787945, (
                183.70841763010043, 236.16959318079802, 449.23451632617673,
                1290.3959017099287, 3104.5642911737605)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (22161.075591462446, 194.52097213114584, (
                11.373714378948296, 14.621678921862822, 27.81290669079139, 79.3593479551606,
                190.93070390718626)),
            "expenses": (1024514.838683958, 122000.0, (
                122000.0, 1888.0470598263607, 2156.271936641218, 2390.067941833957,
                2437.880513621532)),
            "commissions": (1397049.789127524, 788328.0, (
                788328.0, 2646.532037368484, 2529.1018867197513, 0.0, 0.0)),
            "net_cf": (5476158.691449495, 807857.310759378, (
                -807857.310759378, 74659.35685653427, 62453.23096313896, -51375.43196459541,
                -120291.79785301424)),
        },
        "result_pols": {
            "pols_if": (322.94974411388773, 1.0, (
                1.0, 0.8057149929577996, 0.7699643458214606, 0.7141275456900901,
                0.621693863189469)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.07387025197154148, 0.0006484032404371528, (
                3.791238126316099e-05, 4.873892973954274e-05, 9.270968896930463e-05,
                0.00026453115985053535, 0.0006364356796906208)),
            "pols_lapse": (0.3054878847489978, 0.003916462134663026, (
                0.003916462134663026, 0.0006186664755883107, 9.6064348812646e-05,
                0.0004776626460695586, 0.0004155642303176184)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.6206418632794607, 0.6206418632794607, (
                0.0, 0.0, 0.0, 0.0, 0.6206418632794607)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (10.715381019309032, 0.1100289678286763, (
                0.0, 0.03032414264166442, 0.004874054571480525, 0.017513672925093697,
                0.015419091636490141)),
            "pols_payer": (197.06278182594258, 1.0, (
                1.0, 0.8057149929577996, 0.7699643458214606, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (1.2641636261118239, 0.012215616426992, (
                0.0004548537221340001, 0.000725656856242, 0.001443936740032,
                0.004436062764704, 0.012215616426992)),
            "mort_rate_mth": (0.10565610642029677, 0.0010237123403881165, (
                3.791238126316099e-05, 6.049152636544708e-05, 0.0001204077688433669,
                0.00037042564937739275, 0.0010237123403881165)),
            "lapse_rate": (4.410863476467338, 0.046, (
                0.046, 0.009175912656807944, 0.0014963291626231198, 0.008, 0.008)),
            "lapse_rate_mth": (0.37100175103878774, 0.003916610622698213, (
                0.003916610622698213, 0.0007678942396993627, 0.00012477969612600948,
                0.0006691236782786492, 0.0006691236782786492)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (420.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (551829600.0, 1313880.0, (
                1313880.0, 1313880.0, 1313880.0, 1313880.0, 1313880.0)),
        },
    },
    10: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (193.33418655705967, 1.0, (
                1.0, 0.8445590994841052, 0.7852711434652043, 0.751732482968884,
                0.7183722562878477)),
            "premiums": (9566175.550843313, 49480.0, (
                49480.0, 41788.78424247353, 38855.21617865831, 37195.72325730038,
                35545.059241122704)),
            "claims_death": (6230303.252213534, 56026.82966898121, (
                10980.177726371832, 13370.265120593866, 20738.35899620302,
                33827.03764455705, 55501.58864234922)),
            "claims_acc_death": (472623.0225764051, 3006.927041664561, (
                1357.3781680482998, 1449.4920269457994, 1807.4544726304719,
                2321.490234708836, 2978.737664259082)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (18690.9097566406, 168.08048900694362, (
                32.94053317911549, 40.1107953617816, 62.215076988609056, 101.48111293367116,
                166.50476592704766)),
            "expenses": (585442.3119747832, 122000.0, (
                122000.0, 1828.3558606044699, 1876.9434158176207, 1983.7900935639295,
                2093.06545798828)),
            "commissions": (625817.6480786703, 356256.0, (
                356256.0, 1253.6635272742058, 1165.6564853597492, 1115.8716977190113,
                1066.351777233681)),
            "net_cf": (1633298.406243279, 441146.4964275992, (
                -441146.4964275992, 23846.896911693402, 13204.587731658841,
                -2153.94752618212, -26261.189066634608)),
        },
        "result_pols": {
            "pols_if": (193.33418655705967, 1.0, (
                1.0, 0.8445590994841052, 0.7852711434652043, 0.751732482968884,
                0.7183722562878477)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.062303032522135336, 0.0005602682966898121, (
                0.00010980177726371831, 0.00013370265120593865, 0.0002073835899620302,
                0.0003382703764455705, 0.0005550158864234922)),
            "pols_lapse": (0.2199395726139669, 0.003916180571890991, (
                0.003916180571890991, 0.0014595128837496703, 0.0004924443256931595,
                0.00017171183721911016, 5.984553752647868e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7177573948638978, 0.7177573948638978, (
                0.0, 0.0, 0.0, 0.0, 0.7177573948638978)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (7.872193805751227, 0.10989058696580478, (
                0.0, 0.06953708642511366, 0.022859929706604006, 0.007919321011052171,
                0.0027669332726697323)),
            "pols_payer": (193.33418655705967, 1.0, (
                1.0, 0.8445590994841052, 0.7852711434652043, 0.751732482968884,
                0.7183722562878477)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.9668456149174438, 0.009231929705197, (
                0.001316825893934, 0.0018980738711535, 0.0031645012981874996,
                0.0053865082422635, 0.009231929705197)),
            "mort_rate_mth": (0.08077116524569483, 0.0007726020619052143, (
                0.00010980177726371831, 0.00015831059222215504, 0.00026409169837426916,
                0.0004499877072088321, 0.0007726020619052143)),
            "lapse_rate": (2.970863476467337, 0.046, (
                0.046, 0.020544877274229833, 0.007501285600140841, 0.002738847494867292,
                0.001)),
            "lapse_rate_mth": (0.2505594889486309, 0.003916610622698213, (
                0.003916610622698213, 0.0017284095068951233, 0.0006272666640113611,
                0.00022852430101460985, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (240.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (142502400.0, 593760.0, (
                593760.0, 593760.0, 593760.0, 593760.0, 593760.0)),
        },
    },
    11: {"rows": 110, "months": (0, 27, 54, 81, 109),
        "result_cf": {
            "pols_if": (84.96240057743915, 0.7900955867395507, (
                0.7900955867395507, 0.779545444511886, 0.7716039246402915,
                0.764931643174603, 0.7584718208001523)),
            "premiums": (1281233.0007077823, 11914.641448032426, (
                11914.641448032426, 11755.545303239242, 11635.787183575596,
                11535.169179073015, 11437.755057666296)),
            "claims_death": (1317099.7508631588, 16666.888717175072, (
                7762.635707880942, 9913.446328357639, 11719.788231630566,
                13929.132227191338, 16611.537844350118)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (3951.299252589476, 50.000666151525216, (
                23.287907123642828, 29.740338985072917, 35.1593646948917,
                41.787396681574016, 49.83461353305035)),
            "expenses": (184406.1815930011, 1813.4363955886213, (
                1580.1911734791015, 1622.0781609403325, 1670.417805625736,
                1722.8745396981958, 1812.8880730953906)),
            "commissions": (38436.99002123348, 357.43924344097275, (
                357.43924344097275, 352.66635909717724, 349.07361550726785,
                346.0550753721904, 343.1326517299889)),
            "net_cf": (-262661.2210222002, 7381.870155599413, (
                2191.087416107766, -162.38588414097984, -2138.6518338828655,
                -4504.680059870283, -7379.638125042251)),
        },
        "result_pols": {
            "pols_if": (84.96240057743915, 0.7900955867395507, (
                0.7900955867395507, 0.779545444511886, 0.7716039246402915,
                0.764931643174603, 0.7584718208001523)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.013170997508631585, 0.00016666888717175072, (
                7.762635707880942e-05, 9.91344632835764e-05, 0.00011719788231630567,
                0.00013929132227191338, 0.00016611537844350116)),
            "pols_lapse": (0.018682104932911243, 0.00040485692143772776, (
                0.00040485692143772776, 0.0002179486465106606, 0.00014409455795312808,
                9.543055726363e-05, 6.322112370131884e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7582424842980076, 0.7582424842980076, (
                0.0, 0.0, 0.0, 0.0, 0.7582424842980076)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (0.9411534336823965, 0.019027672695897238, (
                0.019027672695897238, 0.011846890499596571, 0.007449948330170904,
                0.0046877742828890035, 0.0028924866040493232)),
            "pols_payer": (84.96240057743915, 0.7900955867395507, (
                0.7900955867395507, 0.779545444511886, 0.7716039246402915,
                0.764931643174603, 0.7584718208001523)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.204987462, 0.0026249955, (
                0.001178355, 0.001524968, 0.0018211420000000002, 0.0021829700000000002,
                0.0026249955)),
            "mort_rate_mth": (0.01709770908972552, 0.00021901324991646653, (
                9.824932372948236e-05, 0.00012716957552827424, 0.0001518886550129217,
                0.00018209643111877227, 0.00021901324991646653)),
            "lapse_rate": (0.2881376735118587, 0.0061322821782890564, (
                0.0061322821782890564, 0.003350282435953066, 0.0022390009629164064,
                0.0014963291626231198, 0.001)),
            "lapse_rate_mth": (0.024048240550403, 0.000512465465015155, (
                0.000512465465015155, 0.000279619832310285, 0.00018677516145826356,
                0.00012477969612600948, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (110.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (19905600.0, 180960.0, (
                180960.0, 180960.0, 180960.0, 180960.0, 180960.0)),
        },
    },
    12: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.7584718208001523, 0.7584718208001523, (
                0.7584718208001523,)),
            "premiums": (11437.755057666296, 11437.755057666296, (
                11437.755057666296,)),
            "claims_death": (16611.537844350118, 16611.537844350118, (
                16611.537844350118,)),
            "claims_acc_death": (0.0, 0.0, (
                0.0,)),
            "claims_accel": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (49.83461353305035, 49.83461353305035, (
                49.83461353305035,)),
            "expenses": (1516.9436416003045, 1516.9436416003045, (
                1516.9436416003045,)),
            "commissions": (343.1326517299889, 343.1326517299889, (
                343.1326517299889,)),
            "net_cf": (-7083.693693547165, 7083.693693547165, (
                -7083.693693547165,)),
        },
        "result_pols": {
            "pols_if": (0.7584718208001523, 0.7584718208001523, (
                0.7584718208001523,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.00016611537844350116, 0.00016611537844350116, (
                0.00016611537844350116,)),
            "pols_lapse": (6.322112370131884e-05, 6.322112370131884e-05, (
                6.322112370131884e-05,)),
            "pols_decline": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.7582424842980076, 0.7582424842980076, (
                0.7582424842980076,)),
            "pols_reinstate": (0.0, 0.0, (
                0.0,)),
            "pols_lapse_pool": (0.0028924866040493232, 0.0028924866040493232, (
                0.0028924866040493232,)),
            "pols_payer": (0.7584718208001523, 0.7584718208001523, (
                0.7584718208001523,)),
            "pols_waived": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (0.0026249955, 0.0026249955, (
                0.0026249955,)),
            "mort_rate_mth": (0.00021901324991646653, 0.00021901324991646653, (
                0.00021901324991646653,)),
            "lapse_rate": (0.001, 0.001, (
                0.001,)),
            "lapse_rate_mth": (8.337155219761971e-05, 8.337155219761971e-05, (
                8.337155219761971e-05,)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0,)),
            "term_index": (1.0, 1.0, (
                1.0,)),
            "prem_pp": (180960.0, 180960.0, (
                180960.0,)),
        },
    },
    13: {"rows": 361, "months": (0, 90, 180, 270, 360),
        "result_cf": {
            "pols_if": (145.34090165556677, 0.7268743822842945, (
                0.7268743822842945, 0.5212719213609345, 0.3886216460687336,
                0.2884211485560012, 0.2533886359518467)),
            "premiums": (10625007.33907913, 59580.7290307819, (
                6490.155325254829, 10881.926332828332, 21677.345788294144,
                57860.63390662935, 50528.50039348098)),
            "claims_death": (6739552.487168391, 47885.98257064023, (
                6569.9603405951975, 9492.175652225149, 14201.66208363376,
                24839.438756712774, 46877.44356932409)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (20218.657461505172, 143.6579477119207, (
                19.70988102178559, 28.476526956675446, 42.60498625090128, 74.51831627013831,
                140.63233070797224)),
            "expenses": (375784.65591649775, 1453.748764568589, (
                1453.748764568589, 1197.555170030616, 1046.0671380626293, 891.786464578816,
                917.9568820230505)),
            "commissions": (318750.2201723739, 1787.421870923457, (
                194.70465975764486, 326.45778998484997, 650.3203736488243,
                1735.8190171988804, 1515.8550118044293)),
            "net_cf": (3170701.318360362, 36286.57086833125, (
                -1747.9683206883876, -162.7388063689579, 5736.6912066980285,
                30319.07135186874, 1076.6125996214384)),
        },
        "result_pols": {
            "pols_if": (145.34090165556677, 0.7268743822842945, (
                0.7268743822842945, 0.5212719213609345, 0.3886216460687336,
                0.2884211485560012, 0.2533886359518467)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0673955248716839, 0.00047885982570640233, (
                6.569960340595198e-05, 9.492175652225148e-05, 0.0001420166208363376,
                0.00024839438756712773, 0.00046877443569324085)),
            "pols_lapse": (0.08580888581211402, 0.0011617098719515393, (
                0.0011617098719515393, 0.00037800859855335997, 0.00014144211407329834,
                4.7787184844111055e-05, 2.1086321436208733e-05)),
            "pols_decline": (0.3207711964057784, 0.1451293945617874, (
                0.1451293945617874, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.2528987751947172, 0.2528987751947172, (
                0.0, 0.0, 0.0, 0.0, 0.2528987751947172)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (3.9187969479410785, 0.0483946756585241, (
                0.0483946756585241, 0.016285622461787268, 0.00576643797369093,
                0.0021727440223417104, 0.000878027344448198)),
            "pols_payer": (144.77473241301604, 0.7211283694727588, (
                0.7211283694727588, 0.5181869682299206, 0.38709546050525256,
                0.28786385028173805, 0.2513855740969203)),
            "pols_waived": (0.5661692425507208, 0.005746012811535682, (
                0.005746012811535682, 0.0030849531310138257, 0.001526185563481052,
                0.0005572982742631717, 0.0020030618549264027)),
            "mort_rate": (2.4962044265000003, 0.0219757555, (
                0.0010840985, 0.0021829700000000002, 0.004376437499999999, 0.0102858415,
                0.0219757555)),
            "mort_rate_mth": (0.20916597411947568, 0.0018500215447007085, (
                9.038646154990726e-05, 0.00018209643111877227, 0.0003654367230260247,
                0.0008612211303183903, 0.0018500215447007085)),
            "lapse_rate": (2.114518775990513, 0.019012730222704256, (
                0.019012730222704256, 0.008668939186330625, 0.004360358955717321,
                0.0019881251232685498, 0.001)),
            "lapse_rate_mth": (0.1769914058040919, 0.0015983709325905204, (
                0.0015983709325905204, 0.0007252979291877404, 0.00036409145641513874,
                0.0001658282545898837, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.6000000000000001, 0.2, (
                0.2, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1081.0, 4.0, (
                1.0, 2.0, 3.0, 4.0, 4.0)),
            "prem_pp": (400428000.0, 2412000.0, (
                108000.0, 252000.0, 672000.0, 2412000.0, 2412000.0)),
        },
    },
    14: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (144.6140272732825, 0.5805175782471496, (
                0.5805175782471496, 0.5212719213609345, 0.3886216460687336,
                0.2884211485560012, 0.2533886359518467)),
            "premiums": (10618517.183753876, 59580.7290307819, (
                12190.86914319014, 10881.926332828332, 21677.345788294144,
                57860.63390662935, 50528.50039348098)),
            "claims_death": (6732982.526827795, 47885.98257064023, (
                5703.545947585931, 9492.175652225149, 14201.66208363376, 24839.438756712774,
                46877.44356932409)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (20198.947580483386, 143.6579477119207, (
                17.11063784275779, 28.476526956675446, 42.60498625090128, 74.51831627013831,
                140.63233070797224)),
            "expenses": (373711.6762497204, 1225.3769054935576, (
                1161.0351564942991, 1197.555170030616, 1025.5560177084599, 891.786464578816,
                899.9577274735789)),
            "commissions": (318555.51551261626, 1787.421870923457, (
                365.7260742957042, 326.45778998484997, 650.3203736488243,
                1735.8190171988804, 1515.8550118044293)),
            "net_cf": (3173068.5175832594, 36286.57086833125, (
                4943.451326971449, -162.7388063689579, 5757.202327052198, 30319.07135186874,
                1094.6117541709102)),
        },
        "result_pols": {
            "pols_if": (144.6140272732825, 0.5805175782471496, (
                0.5805175782471496, 0.5212719213609345, 0.3886216460687336,
                0.2884211485560012, 0.2533886359518467)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06732982526827795, 0.00047885982570640233, (
                5.70354594758593e-05, 9.492175652225148e-05, 0.0001420166208363376,
                0.00024839438756712773, 0.00046877443569324085)),
            "pols_lapse": (0.08464717594016248, 0.0008403423401045498, (
                0.0008403423401045498, 0.00037800859855335997, 0.00014144211407329834,
                4.7787184844111055e-05, 2.1086321436208733e-05)),
            "pols_decline": (0.17564180184399103, 0.10153641747734686, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.2528987751947172, 0.2528987751947172, (
                0.0, 0.0, 0.0, 0.0, 0.2528987751947172)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (3.8704022722825546, 0.04788307032110481, (
                0.04788307032110481, 0.016285622461787268, 0.00576643797369093,
                0.0021727440223417104, 0.000878027344448198)),
            "pols_payer": (144.0536040435433, 0.5805175782471496, (
                0.5805175782471496, 0.5181869682299206, 0.38709546050525256,
                0.28786385028173805, 0.2513855740969203)),
            "pols_waived": (0.5604232297391851, 0.0040165476770431235, (
                0.0, 0.0030849531310138257, 0.001526185563481052, 0.0005572982742631717,
                0.0020030618549264027)),
            "mort_rate": (2.495120328, 0.0219757555, (
                0.001178355, 0.0021829700000000002, 0.004376437499999999, 0.0102858415,
                0.0219757555)),
            "mort_rate_mth": (0.20907558765792578, 0.0018500215447007085, (
                9.824932372948236e-05, 0.00018209643111877227, 0.0003654367230260247,
                0.0008612211303183903, 0.0018500215447007085)),
            "lapse_rate": (2.0955060457678085, 0.017234935788431136, (
                0.017234935788431136, 0.008668939186330625, 0.004360358955717321,
                0.0019881251232685498, 0.001)),
            "lapse_rate_mth": (0.17539303487150137, 0.0014477165598005826, (
                0.0014477165598005826, 0.0007252979291877404, 0.00036409145641513874,
                0.0001658282545898837, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.4, 0.2, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1080.0, 4.0, (
                2.0, 2.0, 3.0, 4.0, 4.0)),
            "prem_pp": (400320000.0, 2412000.0, (
                252000.0, 252000.0, 672000.0, 2412000.0, 2412000.0)),
        },
    },
    15: {"rows": 350, "months": (0, 87, 174, 261, 349),
        "result_cf": {
            "pols_if": (138.8490674787322, 0.5716059670764356, (
                0.5716059670764356, 0.5175266443355694, 0.38719601777478774,
                0.2878290895619814, 0.2533886359518467)),
            "premiums": (10497489.2511595, 59580.7290307819, (
                11995.722291401125, 10797.978217047981, 21590.623175395118,
                57734.15851036966, 50528.50039348098)),
            "claims_death": (6676342.1867135735, 47885.98257064023, (
                5615.989970499656, 10331.371397829414, 15730.012726262408,
                24788.449385108284, 46877.44356932409)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (20029.02656014072, 143.6579477119207, (
                16.847969911498968, 30.994114193488244, 47.190038178787226,
                74.36534815532485, 140.63233070797224)),
            "expenses": (356294.97495392524, 1215.4332140455424, (
                1143.2119341528712, 1188.95087794979, 1021.7938451926937, 872.5057276877517,
                899.9577274735789)),
            "commissions": (314924.677534785, 1787.421870923457, (
                359.87166874203376, 323.9393465114394, 647.7186952618536,
                1732.0247553110898, 1515.8550118044293)),
            "net_cf": (3129898.3853970766, 36303.84407663362, (
                4859.8007480950655, -1077.2775194361511, 4143.907870499375,
                30266.813294107207, 1094.6117541709102)),
        },
        "result_pols": {
            "pols_if": (138.8490674787322, 0.5716059670764356, (
                0.5716059670764356, 0.5175266443355694, 0.38719601777478774,
                0.2878290895619814, 0.2533886359518467)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06676342186713574, 0.00047885982570640233, (
                5.615989970499656e-05, 0.00010331371397829415, 0.00015730012726262408,
                0.00024788449385108283, 0.00046877443569324085)),
            "pols_lapse": (0.07630196817059083, 0.0008274421206005829, (
                0.0008274421206005829, 0.0003400675384709865, 0.00012771698267589738,
                4.7689089289303467e-05, 2.1086321436208733e-05)),
            "pols_decline": (0.17564180184399103, 0.10153641747734686, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.2528987751947172, 0.2528987751947172, (
                0.0, 0.0, 0.0, 0.0, 0.2528987751947172)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (3.4215756378149074, 0.04124751828883012, (
                0.04124751828883012, 0.015114328180624005, 0.0055185873779446774,
                0.002102438348663951, 0.000878027344448198)),
            "pols_payer": (138.2903691580969, 0.5712248710191012, (
                0.5712248710191012, 0.5141894389070467, 0.38554684241777,
                0.28723461945457546, 0.2513855740969203)),
            "pols_waived": (0.5586983206352796, 0.0040165476770431235, (
                0.00038109605733443287, 0.0033372054285226967, 0.0016491753570177382,
                0.000594470107405917, 0.0020030618549264027)),
            "mort_rate": (2.483336778, 0.0219757555, (
                0.001178355, 0.0023929284999999996, 0.004864176, 0.0102858415,
                0.0219757555)),
            "mort_rate_mth": (0.20809309442063095, 0.0018500215447007085, (
                9.824932372948236e-05, 0.0001996297487464327, 0.00040625450686870845,
                0.0008612211303183903, 0.0018500215447007085)),
            "lapse_rate": (1.9231566878834974, 0.017234935788431136, (
                0.017234935788431136, 0.007858345880898518, 0.003952641505771585,
                0.0019881251232685498, 0.001)),
            "lapse_rate_mth": (0.16091586927349555, 0.0014477165598005826, (
                0.0014477165598005826, 0.0006572327112935872, 0.0003299850295396256,
                0.0001658282545898837, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.4, 0.2, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1060.0, 4.0, (
                2.0, 2.0, 3.0, 4.0, 4.0)),
            "prem_pp": (397800000.0, 2412000.0, (
                252000.0, 252000.0, 672000.0, 2412000.0, 2412000.0)),
        },
    },
    16: {"rows": 56, "months": (0, 13, 27, 41, 55),
        "result_cf": {
            "pols_if": (48.98011397884991, 0.8833040852053747, (
                0.8833040852053747, 0.8779832617761208, 0.8740443764014277,
                0.8712004906250993, 0.8689868899833214)),
            "premiums": (438141.55791157705, 7915.876630460581, (
                7915.876630460581, 7861.37431197591, 7818.802047824367, 7786.088624262438,
                7759.057175571265)),
            "claims_death": (383273.1080496345, 7869.492561171581, (
                5807.663659854052, 6235.102605961344, 6715.960815552844, 7254.744523941184,
                7854.465011885097)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1149.8193241489037, 23.608477683514742, (
                17.422990979562154, 18.70530781788403, 20.14788244665853, 21.76423357182355,
                23.56339503565529)),
            "expenses": (101654.39518184698, 1883.5283665900645, (
                1766.6081704107494, 1791.0858540232866, 1818.711538416091,
                1849.0498605105608, 1881.238712672658)),
            "commissions": (13144.24673734731, 237.4762989138174, (
                237.4762989138174, 235.8412293592773, 234.564061434731, 233.58265872787314,
                232.77171526713795)),
            "net_cf": (-61080.011381400705, 2232.9816592892826, (
                86.70551030239989, -419.3606851858819, -970.5822500259574,
                -1573.0526524890029, -2232.9816592892826)),
        },
        "result_pols": {
            "pols_if": (48.98011397884991, 0.8833040852053747, (
                0.8833040852053747, 0.8779832617761208, 0.8740443764014277,
                0.8712004906250993, 0.8689868899833214)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0038327310804963455, 7.86949256117158e-05, (
                5.8076636598540515e-05, 6.235102605961344e-05, 6.715960815552844e-05,
                7.254744523941184e-05, 7.854465011885096e-05)),
            "pols_lapse": (0.010635451029143681, 0.0004045737872042172, (
                0.0004045737872042172, 0.0002625675299874355, 0.00017072107668755955,
                0.00011116199971924839, 7.244223746789448e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.8688359030957347, 0.8688359030957347, (
                0.0, 0.0, 0.0, 0.0, 0.8688359030957347)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (0.7952051712706805, 0.0327926861118806, (
                0.0327926861118806, 0.020416862574015548, 0.012310860606621399,
                0.007411146138661187, 0.004444100804211936)),
            "pols_payer": (48.68239532350856, 0.8795418478289534, (
                0.8795418478289534, 0.87348603466399, 0.8687557830915963, 0.865120958251382,
                0.8621174639523628)),
            "pols_waived": (0.29771865534134323, 0.006869426030958639, (
                0.0037622373764213206, 0.004497227112130854, 0.005288593309831435,
                0.0060795323737173135, 0.006869426030958639)),
            "mort_rate": (0.05258695000000001, 0.0010840985, (
                0.0007887065, 0.0008518615, 0.0009216634999999999, 0.000998818,
                0.0010840985)),
            "mort_rate_mth": (0.00438415492936528, 9.038646154990726e-05, (
                6.57493128032316e-05, 7.101618991400827e-05, 7.683775557487671e-05,
                8.327296187282673e-05, 9.038646154990726e-05)),
            "lapse_rate": (0.14532008649135508, 0.0054828135922317355, (
                0.0054828135922317355, 0.003583047871015947, 0.002341540858544163,
                0.001530209416564989, 0.001)),
            "lapse_rate_mth": (0.01212917219259646, 0.00045805334332593706, (
                0.00045805334332593706, 0.00029907879715851404, 0.0001953381317123526,
                0.0001276069727639273, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (56.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (6048000.0, 108000.0, (
                108000.0, 108000.0, 108000.0, 108000.0, 108000.0)),
        },
    },
    17: {"rows": 110, "months": (0, 27, 54, 81, 109),
        "result_cf": {
            "pols_if": (91.56494921224869, 0.8658938594280816, (
                0.8658938594280816, 0.8492188359483868, 0.8326607135616253,
                0.8161823065805979, 0.7991256514371603)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (305545.8518137844, 3641.8152644857655, (
                1993.8647773237028, 2406.418839675587, 2737.3434857462667,
                3135.6808288789534, 3611.506998358474)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1833.275110882706, 21.850891586914592, (
                11.963188663942217, 14.438513038053523, 16.4240609144776, 18.81408497327372,
                21.669041990150845)),
            "expenses": (198613.72077728942, 1911.5099504381783, (
                1731.7877188561633, 1767.0545538414033, 1802.5974694553029,
                1838.307681878556, 1910.0582548560271)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-505992.84770195663, 5551.987457888869, (
                -3737.6156848438086, -4187.911906555044, -4556.365016116048,
                -4992.802595730783, -5543.234295204652)),
        },
        "result_pols": {
            "pols_if": (91.56494921224869, 0.8658938594280816, (
                0.8658938594280816, 0.8492188359483868, 0.8326607135616253,
                0.8161823065805979, 0.7991256514371603)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.006110917036275688, 7.28363052897153e-05, (
                3.987729554647406e-05, 4.812837679351175e-05, 5.474686971492533e-05,
                6.271361657757907e-05, 7.223013996716948e-05)),
            "pols_lapse": (0.061264186659012565, 0.0005793634013767377, (
                0.0005793634013767377, 0.0005682002273367877, 0.0005571163669896414,
                0.0005460849439593592, 0.000534665564399517)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7985187557327936, 0.7985187557327936, (
                0.0, 0.0, 0.0, 0.0, 0.7985187557327936)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (2.059230452265504, 0.020745341059366484, (
                0.008370592245455569, 0.020730430922645936, 0.02032952496643048,
                0.019931177803928883, 0.01951957061166324)),
            "pols_payer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.08847065200000002, 0.0010840985, (
                0.0005524999999999999, 0.0006798724999999999, 0.0007887065,
                0.0009216634999999999, 0.0010840985)),
            "mort_rate_mth": (0.007375383008484171, 9.038646154990726e-05, (
                4.605332987672739e-05, 5.667370382778092e-05, 6.57493128032316e-05,
                7.683775557487671e-05, 9.038646154990726e-05)),
            "lapse_rate": (0.8800000000000003, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.07360360461065141, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (110.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (8738400.0, 79440.0, (
                79440.0, 79440.0, 79440.0, 79440.0, 79440.0)),
        },
    },
    18: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (92.73368217474864, 0.7944207494106109, (
                0.7944207494106109, 0.7817824407690316, 0.7719682207992381,
                0.7635717166088483, 0.7550970610761023)),
            "premiums": (4103465.4362326274, 35153.11816141953, (
                35153.11816141953, 34593.87300402965, 34159.593770366286,
                33788.048459941536, 33413.04495261753)),
            "claims_death": (506913.53743764036, 6854.421560625349, (
                2347.791938195944, 2954.6197128841372, 3736.7910698568894,
                5371.447643041439, 6825.474950769884)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (8016046.204558366, 8016046.204558366, (
                0.0, 0.0, 0.0, 0.0, 8016046.204558366)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (5069.135374376405, 68.54421560625349, (
                23.477919381959442, 29.546197128841374, 37.36791069856889,
                53.714476430414386, 68.25474950769885)),
            "expenses": (202919.29245655535, 1812.475961036838, (
                1588.8414988212219, 1626.732902752201, 1671.2064573821526,
                1754.2077741818835, 1804.8217725611944)),
            "commissions": (123103.96308697882, 1054.593544842586, (
                1054.593544842586, 1037.8161901208896, 1024.7878131109885,
                1013.6414537982461, 1002.3913485785258)),
            "net_cf": (-4750586.69668129, 7992334.102427166, (
                30138.413260177826, 28945.15800114358, 27689.440519317686,
                25595.037112489554, -7992334.102427166)),
        },
        "result_pols": {
            "pols_if": (92.73368217474864, 0.7944207494106109, (
                0.7944207494106109, 0.7817824407690316, 0.7719682207992381,
                0.7635717166088483, 0.7550970610761023)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.016897117914588013, 0.00022848071868751164, (
                7.825973127319813e-05, 9.848732376280458e-05, 0.00012455970232856298,
                0.00017904825476804795, 0.00022751583169232947)),
            "pols_lapse": (0.022717020897306574, 0.0004070730933548178, (
                0.0004070730933548178, 0.0002674619898499627, 0.00017638503314472865,
                9.525590518204566e-05, 6.293464569373778e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7548066105987162, 0.7548066105987162, (
                0.0, 0.0, 0.0, 0.0, 0.7548066105987162)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (1.1502039522723442, 0.022625926219417166, (
                0.022625926219417166, 0.013656194259817704, 0.008090038843403329,
                0.0048429517494340225, 0.0028836235431935475)),
            "pols_payer": (92.73368217474864, 0.7944207494106109, (
                0.7944207494106109, 0.7817824407690316, 0.7719682207992381,
                0.7635717166088483, 0.7550970610761023)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.26336379600000004, 0.003609695, (
                0.0011815, 0.001510688, 0.0019345234999999998, 0.0028102275, 0.003609695)),
            "mort_rate_mth": (0.021971842752912973, 0.0003013067371340217, (
                9.851169085306477e-05, 0.00012597791741897346, 0.00016135340674983123,
                0.00023448780366464028, 0.0003013067371340217)),
            "lapse_rate": (0.34946049529474915, 0.0061322821782890564, (
                0.0061322821782890564, 0.004098217378547205, 0.002738847494867292,
                0.0014963291626231198, 0.001)),
            "lapse_rate_mth": (0.02917289520055455, 0.000512465465015155, (
                0.000512465465015155, 0.00034216128995756545, 0.00022852430101460985,
                0.00012477969612600948, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (120.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (63720000.0, 531000.0, (
                531000.0, 531000.0, 531000.0, 531000.0, 531000.0)),
        },
    },
    19: {"rows": 10, "months": (0, 2, 4, 6, 9),
        "result_cf": {
            "pols_if": (7.017976125516647, 0.707924613209645, (
                0.707924613209645, 0.7051900842747285, 0.7024661181149386,
                0.6997526739290181, 0.6957021474860976)),
            "premiums": (280999.7640656865, 28345.301512914182, (
                28345.301512914182, 28235.81097436013, 28126.743369322143,
                28018.097064117883, 27855.913985343348)),
            "claims_death": (350551.9898748269, 35361.24623446749, (
                35361.24623446749, 35224.654923474016, 35088.59122924254, 34953.05311372656,
                34750.726961683424)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (18692.021784614735, 1885.5211324910995, (
                1885.5211324910995, 1878.2378540205057, 1870.9827089631979,
                1863.7555886471068, 1852.9672178752337)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (3895.0221097202993, 392.90273593852766, (
                392.90273593852766, 391.38505470526684, 389.87323588047275,
                388.3672568191839, 386.1191884631491)),
            "expenses": (14035.952251033292, 1415.8492264192898, (
                1415.8492264192898, 1410.380168549457, 1404.9322362298774,
                1399.5053478580362, 1391.4042949721952)),
            "commissions": (8429.992921970595, 850.3590453874255, (
                850.3590453874255, 847.0743292308039, 843.8023010796643, 840.5429119235365,
                835.6774195603005)),
            "net_cf": (-114605.21487647938, 11560.576861789654, (
                -11560.576861789654, -11515.921355619914, -11471.438342073609,
                -11427.127154856538, -11360.981097210959)),
        },
        "result_pols": {
            "pols_if": (7.017976125516647, 0.707924613209645, (
                0.707924613209645, 0.7051900842747285, 0.7024661181149386,
                0.6997526739290181, 0.6957021474860976)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.012983407032401, 0.001309675786461759, (
                0.001309675786461759, 0.001304616849017556, 0.001299577452934909,
                0.0012945575227306131, 0.0012870639615438304)),
            "pols_lapse": (0.0005840171160730553, 5.89115841389947e-05, (
                5.89115841389947e-05, 5.868402398862862e-05, 5.845734284402669e-05,
                5.8231537309817934e-05, 5.789446338288179e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.6943571890611708, 0.6943571890611708, (
                0.0, 0.0, 0.0, 0.0, 0.6943571890611708)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (0.03367935531260493, 0.0037416374866699265, (
                0.0037416374866699265, 0.0035751051452719263, 0.003408981843169718,
                0.003243266712106772, 0.0029954574398314035)),
            "pols_payer": (7.017976125516647, 0.707924613209645, (
                0.707924613209645, 0.7051900842747285, 0.7024661181149386,
                0.6997526739290181, 0.6957021474860976)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.219757555, 0.0219757555, (
                0.0219757555, 0.0219757555, 0.0219757555, 0.0219757555, 0.0219757555)),
            "mort_rate_mth": (0.018500215447007085, 0.0018500215447007085, (
                0.0018500215447007085, 0.0018500215447007085, 0.0018500215447007085,
                0.0018500215447007085, 0.0018500215447007085)),
            "lapse_rate": (0.010000000000000002, 0.001, (
                0.001, 0.001, 0.001, 0.001, 0.001)),
            "lapse_rate_mth": (0.0008337155219761971, 8.337155219761971e-05, (
                8.337155219761971e-05, 8.337155219761971e-05, 8.337155219761971e-05,
                8.337155219761971e-05, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (10.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (4804800.0, 480480.0, (
                480480.0, 480480.0, 480480.0, 480480.0, 480480.0)),
        },
    },
    20: {"rows": 235, "months": (0, 58, 117, 175, 234),
        "result_cf": {
            "pols_if": (182.40313581483167, 0.8100692719786436, (
                0.8100692719786436, 0.7855880094870352, 0.7722282507384807,
                0.7646251339060287, 0.7594244825458641)),
            "premiums": (2852785.044143968, 12669.483413745987, (
                12669.483413745987, 12286.59646837723, 12077.649841549837,
                11958.737094290289, 11877.398907017316)),
            "claims_death": (2476154.506180935, 18454.352365362938, (
                6097.189099481704, 7412.037987843461, 9717.061017312782, 13592.638033931884,
                18433.235689701385)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1485.692703708561, 11.072611419217763, (
                3.6583134596890226, 4.447222792706077, 5.8302366103876695, 8.15558282035913,
                11.059941413820832)),
            "expenses": (440482.84220789373, 2214.068565724917, (
                1620.1385439572873, 1700.6914519583042, 1845.76848747553,
                2017.8132517862198, 2212.6761417279145)),
            "commissions": (85583.55132431902, 380.0845024123796, (
                380.0845024123796, 368.5978940513169, 362.3294952464951, 358.76211282870867,
                356.32196721051946)),
            "net_cf": (-150921.5482728891, 9141.643997570489, (
                4568.412954434927, 2800.821911731442, 146.66060490464196,
                -4018.6318870768823, -9135.894833036324)),
        },
        "result_pols": {
            "pols_if": (182.40313581483167, 0.8100692719786436, (
                0.8100692719786436, 0.7855880094870352, 0.7722282507384807,
                0.7646251339060287, 0.7594244825458641)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.00495230901236187, 3.6908704730725876e-05, (
                1.2194378198963409e-05, 1.4824075975686922e-05, 1.9434122034625566e-05,
                2.7185276067863768e-05, 3.686647137940277e-05)),
            "pols_lapse": (0.06869540335358165, 0.0008340369417366775, (
                0.0008340369417366775, 0.00041685323544887515, 0.00021146368874908566,
                0.00010812734877479076, 6.331132427177991e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7593440756392789, 0.7593440756392789, (
                0.0, 0.0, 0.0, 0.0, 0.7593440756392789)),
            "pols_reinstate": (0.02292251602657831, 0.0002823820774552321, (
                0.0002823820774552321, 0.00014316977649303164, 7.31294904643154e-05,
                3.8140543555779865e-05, 1.9770889065746098e-05)),
            "pols_lapse_pool": (2.6222301753502792, 0.03230320806069652, (
                0.03230320806069652, 0.016377962510000392, 0.008365676629091363,
                0.004363102379348922, 0.0022616985780090715)),
            "pols_payer": (182.40313581483167, 0.8100692719786436, (
                0.8100692719786436, 0.7855880094870352, 0.7722282507384807,
                0.7646251339060287, 0.7594244825458641)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.07698596500338148, 0.0005823878029859999, (
                0.00018062705075249998, 0.00022641696217800002, 0.00030195371291249996,
                0.0004265613493515, 0.0005823878029859999)),
            "mort_rate_mth": (0.006416588327789352, 4.85452763595573e-05, (
                1.5053500510120443e-05, 1.887003848921598e-05, 2.516629249971203e-05,
                3.555373066144174e-05, 4.85452763595573e-05)),
            "lapse_rate": (1.0455582625015565, 0.012285506389694395, (
                0.012285506389694395, 0.0063490782169623936, 0.0032811666793743865,
                0.0016956878478948043, 0.001)),
            "lapse_rate_mth": (0.08739906079782545, 0.0010296026845506567, (
                0.0010296026845506567, 0.0005306357742222989, 0.000273842624169518,
                0.00014141726245608943, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (235.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (44104800.0, 187680.0, (
                187680.0, 187680.0, 187680.0, 187680.0, 187680.0)),
        },
    },
    21: {"rows": 185, "months": (0, 46, 92, 138, 184),
        "result_cf": {
            "pols_if": (129.71102356315248, 0.7651757442075535, (
                0.7651757442075535, 0.7373369021738065, 0.7044335537608832,
                0.6668199445779817, 0.621693863189469)),
            "premiums": (418696.469022451, 83779.09223328503, (
                83779.09223328503, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10803767.712588485, 116712.58327868751, (
                21240.66871203672, 33712.15813406554, 53290.87812795434, 83788.48306750563,
                114558.42234431175)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (292765.89941939537, 3162.9426362787945, (
                571.7993712643046, 913.6086215193914, 1444.1972392399553,
                2270.6905980353836, 3104.5642911737605)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (18006.27952098081, 194.52097213114584, (
                35.4011145200612, 56.18693022344256, 88.81813021325723, 139.64747177917604,
                190.93070390718626)),
            "expenses": (298869.31466771103, 1684.8110795616783, (
                1530.351488415107, 1564.935638564122, 1618.3454540327502,
                1658.2135748268167, 1673.436173194239)),
            "commissions": (12560.89407067353, 2513.372766998551, (
                2513.372766998551, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-11007273.631244795, 121741.52093679701, (
                57887.498780050286, -36246.889324372496, -56442.238951440304,
                -87857.034712147, -119527.35351258694)),
        },
        "result_pols": {
            "pols_if": (129.71102356315248, 0.7651757442075535, (
                0.7651757442075535, 0.7373369021738065, 0.7044335537608832,
                0.6668199445779817, 0.621693863189469)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.060020931736602695, 0.0006484032404371528, (
                0.00011800371506687067, 0.0001872897674114752, 0.0002960604340441908,
                0.0004654915725972535, 0.0006364356796906208)),
            "pols_lapse": (0.08451294919148987, 0.0005113000037512184, (
                6.378405134566235e-05, 0.0004932442600950476, 0.0004711550695487623,
                0.0004458735426323201, 0.0004155642303176184)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.6206418632794607, 0.6206418632794607, (
                0.0, 0.0, 0.0, 0.0, 0.6206418632794607)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (2.8121225336528024, 0.018133135510086773, (
                0.003127780364422995, 0.018054010061796633, 0.017290195697715758,
                0.016431309361253844, 0.015419091636490141)),
            "pols_payer": (3.8240612752073337, 0.7651757442075535, (
                0.7651757442075535, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (1.0574812909205689, 0.012215616426992, (
                0.001849044644629, 0.003043846076026, 0.0050317370413650005,
                0.00834483448747, 0.012215616426992)),
            "mort_rate_mth": (0.08842443787623899, 0.0010237123403881165, (
                0.0001542177937031708, 0.0002540084008535448, 0.0004202815616370925,
                0.0006980768592514952, 0.0010237123403881165)),
            "lapse_rate": (1.4450000000000003, 0.008, (
                0.001, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.12085911985114495, 0.0006691236782786492, (
                8.337155219761971e-05, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (185.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (243067800.0, 1313880.0, (
                1313880.0, 1313880.0, 1313880.0, 1313880.0, 1313880.0)),
        },
    },
    22: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (90.1712019884971, 0.7845713155495491, (
                0.7845713155495491, 0.7673871236392275, 0.751732482968884,
                0.7359625083678504, 0.7183722562878477)),
            "premiums": (4461671.074390836, 38820.588693391685, (
                38820.588693391685, 37970.31487766898, 37195.72325730038,
                36415.424914041236, 35545.059241122704)),
            "claims_death": (4460710.480659952, 56026.82966898121, (
                23032.76720865533, 27871.954318675813, 33827.03764455705, 45770.30317738815,
                55501.58864234922)),
            "claims_acc_death": (289725.9469514488, 3006.927041664561, (
                1915.0906177567895, 2106.81024670935, 2321.490234708836, 2712.0279236864794,
                2978.737664259082)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (13382.131441979856, 168.08048900694362, (
                69.09830162596599, 83.61586295602744, 101.48111293367116,
                137.31090953216446, 166.50476592704766)),
            "expenses": (197192.31369395275, 1733.291977392678, (
                1569.142631099098, 1596.7791268685046, 1627.3988305643447,
                1690.779170578726, 1717.0426899880983)),
            "commissions": (133850.1322317251, 1164.6176608017504, (
                1164.6176608017504, 1139.1094463300692, 1115.8716977190113,
                1092.462747421237, 1066.351777233681)),
            "net_cf": (-633189.9305882225, 26130.13138258628, (
                11069.872273452755, 5172.045876129216, -1797.556263182535,
                -14987.459014565526, -25885.166298634427)),
        },
        "result_pols": {
            "pols_if": (90.1712019884971, 0.7845713155495491, (
                0.7845713155495491, 0.7673871236392275, 0.751732482968884,
                0.7359625083678504, 0.7183722562878477)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04460710480659952, 0.0005602682966898121, (
                0.0002303276720865533, 0.00027871954318675813, 0.0003382703764455705,
                0.00045770303177388155, 0.0005550158864234922)),
            "pols_lapse": (0.02220681587905181, 0.00040194766908306987, (
                0.00040194766908306987, 0.00026247480108279066, 0.00017171183721911016,
                9.177606610905539e-05, 5.984553752647868e-05)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.7177573948638978, 0.7177573948638978, (
                0.0, 0.0, 0.0, 0.0, 0.7177573948638978)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (1.129995240750297, 0.02241420093324895, (
                0.02241420093324895, 0.013460590332658718, 0.007919321011052171,
                0.004699643775920305, 0.0027669332726697323)),
            "pols_payer": (90.1712019884971, 0.7845713155495491, (
                0.7845713155495491, 0.7673871236392275, 0.751732482968884,
                0.7359625083678504, 0.7183722562878477)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (0.7155959571426058, 0.009231929705197, (
                0.0035171737895519995, 0.0043497749012035, 0.0053865082422635,
                0.0074374554142955, 0.009231929705197)),
            "mort_rate_mth": (0.059811986171003806, 0.0007726020619052143, (
                0.0002935713650520366, 0.00036320591602445607, 0.0004499877072088321,
                0.0006219107992184725, 0.0007726020619052143)),
            "lapse_rate": (0.34946049529474915, 0.0061322821782890564, (
                0.0061322821782890564, 0.004098217378547205, 0.002738847494867292,
                0.0014963291626231198, 0.001)),
            "lapse_rate_mth": (0.02917289520055455, 0.000512465465015155, (
                0.000512465465015155, 0.00034216128995756545, 0.00022852430101460985,
                0.00012477969612600948, 8.337155219761971e-05)),
            "renewal_decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (120.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (71251200.0, 593760.0, (
                593760.0, 593760.0, 593760.0, 593760.0, 593760.0)),
        },
    },
    23: {"rows": 493, "months": (0, 123, 246, 369, 492),
        "result_cf": {
            "pols_if": (244.8903619553425, 1.0, (
                0.0, 0.7380149158539852, 0.5105859430022011, 0.37178264572494807,
                0.2533886359518467)),
            "premiums": (11517624.039586557, 59580.7290307819, (
                0.0, 6593.584070541702, 10641.801511190233, 20659.378506348537,
                50528.50039348098)),
            "claims_death": (7375134.915542731, 47885.98257064023, (
                0.0, 6670.655681509427, 11182.508673857581, 23158.90467709445,
                46877.44356932409)),
            "claims_acc_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_accel": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (22125.40474662819, 143.6579477119207, (
                0.0, 20.01196704452828, 33.54752602157274, 69.47671403128335,
                140.63233070797224)),
            "expenses": (808627.0020675057, 122040.0, (
                0.0, 1799.2721285978166, 1517.4077048545469, 1346.8656042049565,
                1141.3640033215222)),
            "commissions": (407159.5608680929, 64800.0, (
                0.0, 197.80752211625105, 319.25404533570696, 619.7813551904561,
                1515.8550118044293)),
            "net_cf": (2904577.1563615995, 182459.14898663576, (
                0.0, -2094.163228726321, -2410.916438879174, -4535.64984417261,
                853.2054783229671)),
        },
        "result_pols": {
            "pols_if": (244.8903619553425, 1.0, (
                0.0, 0.7380149158539852, 0.5105859430022011, 0.37178264572494807,
                0.2533886359518467)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.07375134915542732, 0.00047885982570640233, (
                0.0, 6.670655681509427e-05, 0.0001118250867385758, 0.00023158904677094452,
                0.00046877443569324085)),
            "pols_lapse": (0.35257867924407665, 0.003916430249737208, (
                0.0, 0.0011795149674978223, 0.00030402613268682777, 8.274033346628065e-05,
                2.1086321436208733e-05)),
            "pols_decline": (0.32077119640577845, 0.1451293945617874, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.2528987751947172, 0.2528987751947172, (
                0.0, 0.0, 0.0, 0.0, 0.2528987751947172)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (12.677602592916697, 0.1202382574299367, (
                0.0, 0.053079074746948465, 0.01306795111583131, 0.003465170256119147,
                0.000878027344448198)),
            "pols_payer": (243.9543658027302, 1.0, (
                0.0, 0.7326204522824113, 0.5067524529138207, 0.36891747332765246,
                0.2513855740969203)),
            "pols_waived": (0.9359961526122793, 0.005746012811535682, (
                0.0, 0.005394463571573806, 0.0038334900883804424, 0.002865172397295588,
                0.0020030618549264027)),
            "mort_rate": (2.58911598, 0.0219757555, (
                0.0, 0.0010840985, 0.0026249955, 0.007449425500000001, 0.0219757555)),
            "mort_rate_mth": (0.21691150396517722, 0.0018500215447007085, (
                0.0, 9.038646154990726e-05, 0.00021901324991646653, 0.000622915161409332,
                0.0018500215447007085)),
            "lapse_rate": (5.787062696974897, 0.046, (
                0.0, 0.019012730222704256, 0.007123547490240693, 0.0026689974691334367,
                0.001)),
            "lapse_rate_mth": (0.4878081955378799, 0.003916610622698213, (
                0.0, 0.0015983709325905204, 0.0005955759988935938, 0.00022268900055355534,
                8.337155219761971e-05)),
            "renewal_decline_rate": (0.6000000000000001, 0.2, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1200.0, 4.0, (
                0.0, 1.0, 2.0, 3.0, 4.0)),
            "prem_pp": (413280000.0, 2412000.0, (
                0.0, 108000.0, 252000.0, 672000.0, 2412000.0)),
        },
    },
}
# END generated fingerprint: Term_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is Term's
# own: the comparison on the splice grid (TestTheSplice, whose fixture builds it), at the
# contract's extremes, where the caps on mortality, on the accidental share and on the
# decline bind, on a point counting no policy, at a premium anchor past the caches and on
# keys written as floats; the refusals; the deepest calls on a 1 MiB stack; a Reference set
# late; and the runner.
#
# Every C4 comparison here passes the model's also, _term_c4_also, the spec's c4_also,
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
# model's own References (_code): the harness's, which its _term_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _TERM_CODED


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
    """A stand-in for a point, which records what :func:`_term_c4_also` asks of each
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
# child, until it compares them.  A Term row runs at most 972 months, so twenty rows hold
# somewhat more than jplib's Term's twenty did, whose shard peaked at about 4 GB here
# (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*).
C4_CHUNK = 20


# The contract's extremes (product-spec.md, held by proj_len() and Data): the longest cover,
# a 세만기 term to the latest expiry, 90, from the youngest issue age, 19, 852 months; the
# 갱신형 term renewing from 19 to the ceiling at 80, seven cycles, the seventh from 79 to 80
# one year long; and a 30-year term from the oldest issue age, 65, to attained age 94, the
# oldest a frame reaches (KRLIB-SEC-PLAN.md §6.1, *Decided* 7), as (the S point it changes,
# its changes), every module on.  Under a reinstatement window of 852 months,
# EXTREME_WINDOW, every vintage a point in force has lapsed stays in its pool; Term_KR_S
# counts its window to the int, SEC to the float.
EXTREMES = {
    31: (7, {"issue_age": YOUNGEST, "expiry_age": LATEST}),
    32: (3, {"issue_age": YOUNGEST}),
    33: (8, {"issue_age": 65}),
}
EXTREME_WINDOW = {"reinstate_window": 852.0}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, and their pool, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, the 재해사망 uplift, the waiver, the
    acceleration and reinstatement on, read with :data:`SWITCHED_ON` and S's window of 852
    months set, its twin issued at the valuation date, the same issued
    ``future_horizon_mth``, 120 months, after it, and the same restated in force in its
    last covered month, opened with S's state there; so ``t`` reaches 973, the renewal
    index 7, the pool's lag 851, the attained age 94, and a cycle's start age 79 and
    length 71, the furthest ``spec_sec.py`` sizes for.  S's tables serve: the mortality
    table runs from 19 to 120.  Returns ``(rows, pool)``.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(**changes, acc_death=1, waiver=1, accel=1,
                                         reinstatement=1, policy_id=f"KR-TL-70{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        for ref, value in SWITCHED_ON.items():
            setattr(s.Projection, ref, value)
        s.Projection.reinstate_window = int(EXTREME_WINDOW["reinstate_window"])
        last = {p: s.Projection[p].proj_len() - 1 for p in EXTREMES}
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES))
        sec_rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return sec_rows, companions[POOL]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, the 세만기 term from 19 to 90, the 갱신형 term
    renewing from 19 to 80 with a one-year last cycle and the 30-year term from 65, issued
    now and 120 months on and in force in their last month, with every switch that ships
    off on (:data:`SWITCHED_ON`) and a window of 852 months, read every cache as far as
    ``spec_sec.py`` sizes it for: ``t`` to 973, the roll-forward's month after the month
    after the 972-month frame; the renewal index ``k`` to 7; the pool's ``lag`` to 851 on
    the point in force 851 months; the attained age ``x`` to 94 in the last year of the
    30-year term from 65; and ``(x, m)`` to a cycle's start age 79 and to a length of 71
    years; and every timing and kind.  modelx sweeps every row fully, and the compiled
    model must agree everywhere.  A cache one too small for the contract raises
    ``IndexError`` compiled where modelx reads on, and fails here, though the spec check
    passes it, which holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows, pool = _contract_extremes(tmp_path / "rows")
    frames = pd.Series({label: _cover(row) - int(row["duration_mth"])
                        for label, row in rows.set_index("point_id").iterrows()})
    assert frames.max() == 972 and pool["lag"].max() == 851, (frames, pool["lag"].max())
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits={POOL: pool})
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in {**SWITCHED_ON, **EXTREME_WINDOW}.items():
            setattr(model.Projection, ref, value)
        reach = {"t": set(), "k": set(), "lag": set(), "x": set(), "xm": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _term_c4_also(p)
            for name, cell in (("t", "pols_if_at"), ("k", "premium_mth_pp_k"),
                               ("lag", "lapse_pool_init"), ("x", "mort_rate_at_age")):
                reach[name] |= {args[0] for args in _cached_args(p.cells[cell])}
            reach["xm"] |= set(_cached_args(p.cells["mort_table_mean"]))
            del p
        assert (max(reach["t"]), max(reach["k"]), max(reach["lag"]), max(reach["x"])) == (
            973, 7, 851, 94), {name: max(args) for name, args in reach.items()
                               if name != "xm"}
        assert max(x for x, _ in reach["xm"]) == 79, reach["xm"]
        assert max(m for _, m in reach["xm"]) == 71, reach["xm"]
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, refs={**SWITCHED_ON, **EXTREME_WINDOW},
                                also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_caps_bind(sec_build,
                                                                              tmp_path):
    """C4 where ``mort_rate`` caps the annual rate at 1, ``acc_mort_share`` the accidental
    share at 1 and ``renewal_decline_rate`` the decline at ``renewal_decline_max``:
    compiled, every cell is modelx's.

    The rows of the caps' test, :data:`CAPPED_POINT`'s twin, its row issued 12 months on
    and its rows restated in force the month before the mortality cap, where the decline at
    ``t = 0`` is capped, and five months into the capped cycle, counting one policy again
    where every policy died at the cap, built by the generator from S on :data:`CAPPED`'s
    table under :data:`CAPPED_REFS`, the 재해사망 uplift on, go beside the build with that
    table.  modelx sweeps them fully, and the compiled model must agree at every argument
    modelx caches, identically on x86-64 and to 1e-12 relative elsewhere
    (``kr_sec_support.compiled_mismatches``, which reads ``exact_here()``).  No other
    compiled test reaches the side of ``min(..., 1.0)`` that returns 1, where the monthly
    rate is exactly 1 and every policy in force dies, the side of the accidental share's
    that returns 1, every death accidental, nor the side of ``min(...,
    renewal_decline_max)`` that returns the cap.
    """
    build = sec_build(SEC)
    s = _capped_s(tmp_path / "s")
    try:
        spec = dataclasses.replace(
            SPEC, derived=((CAPPED_POINT, CAPPED_MTH - 1), (CAPPED_POINT, CAPPED_MTH + 5)),
            future=((CAPPED_POINT, 12),))
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    rows.loc[rows["source_mth"] == CAPPED_MTH + 5, "policy_count"] = 1.0
    folder = compiled_case(build, tmp_path / "capped", model_points=rows,
                           edits={**CAPPED, POOL: companions[POOL]})
    found = compiled_mismatches(build, folder, refs=CAPPED_REFS, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_counting_no_policy(sec_build,
                                                                            tmp_path):
    """C4 on a point counting no policy in force: compiled, its pool brings its lapses back
    as modelx's does.

    The rows of the count-0 test (:func:`_counting_none`), S's reinstatement point restated
    where it counts no policy in force and holds month 0's lapses in its pool, and the row
    of the month after, built by the generator from S on :data:`LAPSE_YEAR_1_AT_1`'s table
    under :data:`SPLICED_REFS`, go beside the build with that table.  The pool's lives,
    counted as the policies are, come back into the count, with no ratio to it.  modelx
    sweeps every row fully, and the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    s, rows, pool = _counting_none(tmp_path / "s")
    _release_all(s)
    s.close()
    held = rows[rows["source_mth"] == 1]
    assert (held["policy_count"] == 0.0).all()
    assert (pool["lapse_pool_init"] > 0.0).any()
    folder = compiled_case(build, tmp_path / "none", model_points=rows,
                           edits={**LAPSE_YEAR_1_AT_1, POOL: pool})
    found = compiled_mismatches(build, folder, refs=SPLICED_REFS, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_a_waiver_rate_past_1(
        sec_build, tmp_path):
    """C4 at a waiver rate past 1 on the committed points without the waiver: compiled, the
    two monthly waiver rates are modelx's 0.0.

    At :data:`WAIVER_PAST_1` the frame refuses every waiver point and accepts every other,
    whose monthly waiver rates answer 0.0 before the rate is read
    (:func:`test_a_waiver_rate_past_1_moves_no_point_without_the_waiver`).  Unguarded,
    each would be a complex number in modelx and NaN compiled, C's ``pow`` taking the
    negative base, at a setting the frame accepts (M2's review, finding 1).  So the
    committed points without the waiver go beside the build, and modelx sweeps every row
    fully at those rates, every parameterless cell among it, and the compiled model must
    agree everywhere.
    """
    build = sec_build(SEC)
    table = _committed()
    table = table[table["waiver"] == 0]
    pool = _committed_pool()
    pool = pool[pool["point_id"].isin(table.index)]
    assert 0 < len(table) < len(_committed())
    folder = compiled_case(build, tmp_path / "waiver", model_points=table,
                           edits={POOL: pool})
    found = compiled_mismatches(build, folder, refs=WAIVER_PAST_1, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_total(
        sec_build, tmp_path):
    """C4 where the death claim passes the largest float: compiled, the claims total is
    modelx's infinity, its carried error, NaN, not added back.

    The twin of :func:`_infinite_total_row`, S point 1's at a count of 1e305, goes beside
    the build.  modelx sweeps the row fully, the total in every month among it, and the
    compiled model must agree everywhere, so that a compiled loop whose finite guard
    compiled otherwise than modelx runs it parts here (M2's review, finding 3).
    """
    build = sec_build(SEC)
    table, pool = _infinite_total_row()
    folder = compiled_case(build, tmp_path / "infinite", model_points=table,
                           edits={POOL: pool})
    found = compiled_mismatches(build, folder, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_total_s_order_shows(
        sec_build, tmp_path):
    """C4 on the row where the claims total's order shows: compiled, the total is
    modelx's, summed in S's order.

    The row of :data:`ORDER_ROW` (:func:`_order_row`), whose four kinds paid sum to one
    float in S's order and to another in the reverse, goes beside the build with its
    mortality table, under :data:`SPLICED_REFS` and :data:`ORDER_REFS`.  modelx sweeps the
    row fully, and the compiled model must agree everywhere (M2's review, finding 4).
    """
    build = sec_build(SEC)
    rows, pool, edits = _order_row(tmp_path / "order")
    folder = compiled_case(build, tmp_path / "compiled", model_points=rows,
                           edits={**edits, POOL: pool})
    found = compiled_mismatches(build, folder, refs={**SPLICED_REFS, **ORDER_REFS},
                                also=_term_c4_also)
    assert not found, _mismatch_lines(found)


# The premium table's male 순수보장형 anchor moved to an issue age of 19 and a term of 72
# years: a cell the contract does not write, no cycle running past the 71 years from 19 to
# 90, and a key past mort_table_mean's cache, sized from the contract to (x, m) 80 by 72.
# The anchor's mean reads the mortality table at its ages, 19 to 90, which it holds, and not
# that cache (model-sec.md, *What compiling changed*).  Every product that reads a key an
# input supplies carries a case whose key lies past the contract's cache
# (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*).
ANCHOR_PAST_THE_CACHE = (19, 72)


def _pure_male_anchor_at(issue_age, term_y):
    """An edit of the premium table that moves the 순수보장형 male anchor's row to
    ``issue_age`` and ``term_y``, its rate as it is."""
    def edit(table):
        at = ((table["form"] == "pure") & (table["sex"] == "M")
              & (table["is_anchor"] == 1))
        return table.assign(issue_age=table["issue_age"].where(~at, issue_age),
                            term_y=table["term_y"].where(~at, term_y))
    return edit


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_anchor_past_its_caches(
        sec_build, tmp_path):
    """C4 where an input's key lies past the contract's caches: the male 순수보장형 anchor
    at (19, 72).

    The anchor's issue age and term are the premium table's, an input the contract does not
    bound.  ``mort_table_mean_anchor`` reads the mortality table itself at the anchor's
    ages, where ``mort_table_mean(x, m)``'s cache, sized from the contract, would raise
    ``IndexError`` compiled at a term of 72 years, one past its inner width, read here from
    ``spec_sec.py``.  So the committed points go beside the build with
    :data:`ANCHOR_PAST_THE_CACHE`'s table, whose ages, 19 to 90, the shipped mortality
    table holds: the male cell at 40 for 20 years is no longer published, so point 1, the
    anchor cell, among others, is priced by the extension, which divides by that anchor's
    mean, as the sweep of point 1 shows first.  Then modelx sweeps every point fully, and
    the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    x, m = ANCHOR_PAST_THE_CACHE
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    assert m >= sizes[("x", "m")][1] and x < sizes[("x", "m")][0], sizes
    folder = compiled_case(build, tmp_path / "anchor",
                           edits={PREM: _pure_male_anchor_at(x, m)})
    model = mx.read_model(folder, name=_name("anchor"))
    try:
        p = _point(model, 1)
        sweep(p)
        assert _cached_args(p.cells["mort_table_mean_anchor"]) == [()]
        assert p.mort_table_mean_anchor() > 0.0
        del p
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the term, the expiry, the payment period, the ceiling, the
# cover and the module flags.  And the assumption tables' keys and the premium table's
# flag; the lapse table is keyed by text.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "term_y", "expiry_age", "pay_term_y",
                 "renew_ceiling", "sum_assured", "acc_death", "waiver", "accel",
                 "reinstatement")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              PREM: lambda t: t.assign(**{c: t[c].astype(float) for c in (
                  "issue_age", "term_y", "is_anchor")})}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``23.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the pool's labels and lags as floats, its lives as
    the committed file writes them, and the assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every check of the same type, so that a key read as a
    float fails here, naming its cell, and not in the compiled sweep.  Then modelx sweeps
    every point, and the compiled model must agree everywhere, every ``Data`` array
    included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    # The pool's lives go back as the committed file writes them, text for text, so that
    # the copy reads the very floats the committed pool reads: pandas' default parser can
    # read a float, written again, to the float an ulp away (T4 keeps them so too).
    pool = pd.read_csv(model_path(SEC).parent / POOL, dtype={"lapse_pool_init": str})
    pool = pool.assign(point_id=pool["point_id"].astype(float),
                       lag=pool["lag"].astype(float))
    folder = compiled_case(build, tmp_path / "floats", model_points=floats,
                           edits={**FLOAT_KEYS, POOL: pool})
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    assert all(pd.read_csv(folder.parent / POOL)[c].dtype == float
               for c in ("point_id", "lag"))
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
    found = compiled_mismatches(build, folder, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_table_array()`` and ``Data.acc_mort_table_array()`` asked
    directly on the table moved whole by ``2**40`` are modelx's, the shipped table's
    arrays, and ``Data.mort_age_first()`` the shipped first age moved, where an array padded
    from age 0 raised ``MemoryError``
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
                        "data": ["mort_age_first", "mort_table_array",
                                 "acc_mort_table_array"]})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    model = mx.read_model(model_path(SEC), name=_name("shipped_mortality"))
    try:
        shipped = model.Data
        assert got["data"]["mort_age_first"] == ("ok",
                                                 shipped.mort_age_first() + MOVED_AGES)
        for name in ("mort_table_array", "acc_mort_table_array"):
            kind, array = got["data"][name]
            assert kind == "ok", array
            np.testing.assert_array_equal(array, shipped.cells[name]())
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
# of the six files by absolute path.  A refusal names a file by its Reference, so the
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
CASE_FILES = {"model_point_file": TABLE, "lapse_pool_file": POOL, "mort_table_file": MORT,
              "rate_class_file": CLASS, "prem_rate_file": PREM,
              "lapse_table_file": LAPSE}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 19.5 to 19, and a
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


def _held_compiled(refs):
    """Whether the compiled model holds every Reference of ``refs`` as set: a value of an
    int Reference (:data:`INT_REFERENCES`) that is a whole, finite number."""
    return all(ref not in INT_REFERENCES
               or (isinstance(value, (int, float)) and math.isfinite(value)
                   and value == int(value))
               for ref, value in refs.items())


# What a cell refuses inside the caches spec_sec.py sizes, by its own formula, in both
# engines, as (call, arguments), on the anchor's twin: the timing 5, inside the width the
# kinds' 6 gives every cache of t and a code, which pols_if_at refuses, ValueError("invalid
# timing"), in the frame's first month and in the cache's last; and a term of no years,
# inside the (x, m) cache, which mort_table_mean refuses with Python's own
# ZeroDivisionError, as Term_KR_S's sum over no rate divided by 0.0 raises it.  Every kind
# inside its cache is a code claims takes.
CODES_IN_CACHE = [("pols_if_at", (0, 5)), ("pols_if_at", (973, 5)),
                  ("mort_table_mean", (30, 0))]

# Projection's idx past the extract's last row, 23, and -1, beside the last row, 22, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(23, "point_id", ()), (23, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (22, "point_id", ()),
             (22, "proj_len", ()), (22, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does): a month either side of the t cache; a
# timing and a kind past their codes; a renewal index past the k cache; a lag past the lag
# cache; an attained age past the x cache, in each of the mortality table's two readers;
# and a start age and a length past the (x, m) cache.  And each cell inside its cache that
# reads past another's (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*; M2's review,
# finding 7): the roll-forward's and the pool's residuals at 973, the t cache's last
# month, which read the count and the pool at 974, past it.  modelx answers a month
# outside cover with zero, the two residuals there among them, refuses a code it does not
# take and a lag the pool does not hold, and computes a premium, a rate the table holds,
# its ages running to 120, and a mean at any term.  None is a number modelx computes.
COMPILED_ONLY = [
    ("net_cf", (974,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (973,), ("ok", 0.0)),
    ("check_lapse_pool_resid", (973,), ("ok", 0.0)),
    ("pols_if_at", (0, 6), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 6), ("raised", "ValueError: invalid kind")),
    ("premium_mth_pp_k", (8,), None),
    ("lapse_pool_init", (852,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"lapse_pool_sec.csv holds no lag 852")),
    ("mort_rate_at_age", (95,), None), ("acc_mort_rate_at_age", (95,), None),
    ("mort_table_mean", (80, 1), None), ("mort_table_mean", (19, 72), None),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    pool, the edits, the References, [(position, cell, arguments)], the Data cells to
    read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    with its pool relabelled with it, so that a refusal naming a point by ``idx + 1`` names
    another; a case that edits the committed table edits it first, by its own labels, and
    is then relabelled.  A position, not a label, since a table ``Data`` refuses has no
    keys to give: each is the row's place in the table written, ``Projection``'s ``idx``,
    which the test indexes ``Projection`` by in modelx too.  A case that sets an int
    Reference to a value the compiled model cannot hold as set is left out
    (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed, pool = _committed(), _committed_pool()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def lags(edit=None):
        table = edit(pool.copy()) if edit is not None else pool
        if "point_id" not in table:          # a pool that lost the column
            return table
        return table.assign(point_id=table["point_id"].map(lambda p: relabel.get(p, p)))

    def at(point):
        return list(committed.index).index(point)

    renewed = _label(committed, "derived", 1, 130)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), lags(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in MALFORMED_POOL:
        cases.append((case, extract(), lags(edit), None, {},
                      [(at(renewed), "result_cf", ())], ("lapse_pool",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (1, 7, renewed, 23)]
            if ref.endswith("_tol"):
                calls += [(at(renewed), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), lags(), None, {ref: value}, calls, ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), lags(), {file: edit}, {},
                      [(at(point), "result_cf", ())], (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        cases.append((case, extract(edit), lags(), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, edit, refs, point, _ in SHORT_POOL:
        cases.append((case, extract(), lags(edit), None, refs,
                      [(at(point), "result_cf", ()), (at(point), "lapse_pool_init", (1,))],
                      ()))
    for case, ref, value, module, outcome, _ in MODULE_RATES:
        if outcome == "refused":
            cases.append((case, extract(), lags(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in _readers(committed, module)],
                          ()))
    moved = _label(committed, "derived", 1, 239)
    cases.append(("past its cover", extract(_then(
        _set("duration_mth", [moved], 240),
        _set("premium_mth_pp_init", [moved], float("nan")))), lags(), None, {},
        [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    cut = {MORT: _dropped(lambda t: (t["age"] > 50) | (t["age"] < 31))}
    cases.append(("an age outside the mortality table", extract(), lags(), cut, {},
                  [(at(1), "result_cf", ()), (at(8), "result_cf", ()),
                   (at(1), "mort_rate_at_age", (30,)), (at(1), "mort_rate_at_age", (51,)),
                   (at(10), "acc_mort_rate_at_age", (30,)),
                   (at(10), "acc_mort_rate_at_age", (51,)),
                   (at(2), "mort_table_mean_anchor", ())], ()))
    cut = {MORT: _dropped(lambda t: t["age"] > 55)}
    cases.append(("the anchor's ages past a table cut at 55", extract(), lags(), cut, {},
                  [(at(p), "mort_table_mean_anchor", ()) for p in (1, 2, 6)], ()))
    cases.append(("a lag the pool does not hold", extract(), lags(), None, {},
                  [(at(point), "lapse_pool_init", (k,))
                   for point, k in ((renewed, 0), (renewed, 37), (1, 0), (1, 1))], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), _not_held_pool(pool), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a code or a term no cell takes, inside the caches", extract(), lags(),
                  None, {}, [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, edits, refs, s_point, cell, args in ZERO_DIVISORS:
        cases.append((case, extract(), lags(), edits, refs,
                      [(at(s_point), cell, args)] + ([(at(s_point), "result_cf", ())]
                                                     if cell != "result_cf" else []), ()))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(), lags(), None, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    future = at(_label(committed, "future", 3, -13))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), lags(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(future, "result_cf", ())], ("model_point_table",)))
    return cases


# A point a refusal names, as each message writes it: a projection names the row it
# projects, ``point_id 108: ...``, and Data the rows at fault, ``point_id [108, 110]``.
NAMED = re.compile(r"point_id (\[[-\d, ]*\]|-?\d+)")


def _refusals_named(cases, tmp_path, read):
    """Run ``cases``, (the case, the table, the inputs ``read`` writes beside it, the
    References, the calls), in modelx, each table and inputs read once for every case that
    differs from another in its References alone, and return each refusal of a call that
    names a point, as (the case, the position called, the labels of the table, the error's
    text).  A companion keys its group by its text, an edit by itself."""
    groups = {}
    for case, table, inputs, refs, calls in cases:
        key = tuple(v.to_csv() if isinstance(v, pd.DataFrame) else repr(v)
                    for v in (table, *inputs))
        groups.setdefault(key, (table, inputs, []))[2].append((case, refs, calls))
    named = []
    for i, (table, inputs, members) in enumerate(groups.values()):
        model = mx.read_model(read(tmp_path / f"case{i:03d}", table, inputs),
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
    return named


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
    the pool's accessor and the mortality table's readers, names that row's label, the
    References held alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    cases = [(case, table, (pool, edits), refs, calls)
             for case, table, pool, edits, refs, calls, cells in _refusal_cases()
             if set(table.index) <= set(EXTRACT_LABELS) and not cells]

    def read(folder, table, inputs):
        pool, edits = inputs
        return temp_inputs(folder, model_path(SEC), model_points=table,
                           model_point_file=TABLE, edits={**(edits or {}), POOL: pool})

    named = _refusals_named(cases, tmp_path, read)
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
# anything computes; and each bound at a value that is not whole, and the horizon at 12.5
# and -0.5, which modelx refuses by name and the compiled model truncates toward 0 as it is
# set, 12.5 to 12 and -0.5 to 0.  The refusal test holds it to every value of an int
# Reference its cases leave out, and to no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half))) for ref, half in zip(_BOUNDS, (19.5, 64.5, 79.5))],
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
    of :data:`MALFORMED` and :data:`MALFORMED_POOL`, refused by a projection and by the
    ``Data`` reader that checks the file; every value of :data:`NONFINITE_DOMAINS` but the
    bounds', by the reports of a twin, an acceleration twin, a point in force and the
    point issued later, and under a tolerance by each check of the point in force, the
    bounds not finite or not whole held by :data:`UNHELD` instead; every case of
    :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks the table, so
    that a compiled ``Data`` cell refuses each value its modelx cell refuses; every case of
    :data:`NOT_ISSUED`, by ``result_cf`` and ``proj_len``, each bound written as a float or
    an int among them; every case of :data:`SHORT_POOL`, by ``result_cf`` and the pool's
    accessor, the windows of 30.5 and -0.5 months among them, which the float window holds
    as set; every module rate of :data:`MODULE_RATES` that is refused, by the frame on
    every point that reads it; a point past its cover; an age outside the mortality table,
    either side, by a report and by each of its two readers, ``mort_rate_at_age`` and
    ``acc_mort_rate_at_age``, which below the table would otherwise read the arrays held
    from its first age at a negative index, and the anchor cell's ages on either side of
    the table, below a table that starts at 31 and above one cut at 55; a lag the pool
    does not hold; a label the vectors cannot hold, by ``Data.point_id``
    (:data:`NOT_HELD`); the timing and the term of :data:`CODES_IN_CACHE`, inside the
    caches, which ``pols_if_at`` and ``mort_table_mean`` refuse by their own formulas; and
    ``Data``'s ``future_horizon_mth`` below the future point, at 0 and below 0
    (:data:`HORIZONS`), by a projection and by the ``Data`` cell that reads it, a ``Data``
    Reference set as a ``Projection`` one is.

    And every zero divisor of :data:`ZERO_DIVISORS`, which the model checks before it
    divides, so that compiled it raises Python's ``float division by zero`` as modelx does,
    where a division by a C double would raise Cython's words; and each power of
    :data:`OVERFLOWS` past the largest float: compiled, each cell calls Python's own power
    where C's gives an infinity, so that it raises the platform's ``OverflowError`` as
    modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, a renewal index
    past the ``k`` cache, a lag past the ``lag`` cache, an age past the ``x`` cache in each
    of the mortality table's two readers, a start age and a length past the ``(x, m)``
    cache, and the roll-forward's and the pool's residuals in the ``t`` cache's last month,
    which read the month after, past it, each raising ``IndexError`` compiled, beside what
    modelx does.  And
    ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the last row
    raises ``IndexError`` in both engines, compared by its type, the words being each
    engine's own, and ``-1`` is the last row in both, its every outcome the last row's and
    modelx's, which a build without bounds checks, or without Python's negative indices,
    would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the six files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract, moved = _extract()
    assert len(extract) == 23
    cases.append(("compiled only", extract, moved, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, moved, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, pool, edits, refs, calls, data) in enumerate(cases):
        folder = temp_inputs(root / f"case{i:03d}", model_path(SEC), model_points=table,
                             model_point_file=TABLE, edits={**(edits or {}), POOL: pool})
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
                if idx == 23:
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
        if idx == -1 and outcomes != edges[22, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[22, cell, args]}")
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


def _every_shape_rows():
    """Each renewal structure at its longest cover, and each chain head on a row of its
    own.

    The rows of :func:`_longest_rows`, the 갱신형 point renewing from 19 to the ceiling at
    80 and the 세만기 point from 19 to 90, every module on, each issued now and 120 months
    on, each copied once for each of :data:`CHAIN_HEADS` under a label of its own, so that
    each head runs cold on an ItemSpace of its own: the count's chain, the waived share,
    whose chain runs beside the count's, and ``net_cf`` over them.  Returns ``(rows, pool,
    heads)``, each head ``(label, cell, its timing or None, the row's proj_len(), its
    t_entry())``.
    """
    rows, pool, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry in frames:
        for cell, timing in CHAIN_HEADS:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, months, entry))
    return pd.concat(copies), pool, heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_shape_rows`: each renewal structure at its longest cover,
    the 갱신형 point renewing every 10 years from 19 to the ceiling at 80, and the 세만기
    point from 19 to 90, every module on, each issued now and 120 months on.  Each chain
    head of :data:`CHAIN_HEADS`, cold in the last month, on a row of its own, runs its
    chain one cell a month from the end of the frame back to its base, 852 months on the
    세만기 point, as many cells deep and at most :data:`CHAIN_OVERHEAD` more in modelx on a
    model just read (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`),
    with every switch that ships off on (:data:`SWITCHED_ON`): the count's, ``net_cf``'s
    over it, and the waived share, whose chain is the second in the C stack.  Compiled each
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
    rows, pool, heads = _every_shape_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows,
                           edits={POOL: pool})
    model = mx.read_model(folder, name=_name("longest"))
    try:
        for ref, value in SWITCHED_ON.items():
            setattr(model.Projection, ref, value)
        calls, want = {}, {}
        for label, cell, timing, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = (months - 1,) if timing is None else (months - 1, _code(proj, timing))
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, _ in CHAIN_HEADS}
    job = {"refs": SWITCHED_ON, "calls": calls}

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
# expenses(12), before inflation_rate is set to 0 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[10]
values = [p.expenses(12), early.expenses(12)]
p.inflation_rate = 0.0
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
    imported.  This holds the compiled model to what they say, on ``inflation_rate``,
    which moves ``expenses(12)`` on every point on the books then: the base
    ``Projection``, the anchor cell's twin at ``idx`` 0, the anchor cell in force 130
    months, at ``idx`` 10, made before, and the 갱신형 anchor in force 130 months, at
    ``idx`` 14, made after, so that a modelx-cython that began to clear caches would be
    seen here, and the advice changed with it.  A compiled value meets modelx's as C4
    holds it (:func:`_as_modelx`), and one the compiled model kept, its own value of
    before, identically.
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
        p.inflation_rate = 0.0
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
    modelx's: point 11's description, the anchor cell in force with its premium carried,
    its first twelve rows and counts; point 7's, whose line names its acceleration; and the
    block's lines for each point, its first twelve rows and its first twelve projection
    years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("11",), ("7",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "11", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
