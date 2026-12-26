"""In-force tests for LTC_KR_SEC: the splice, future business, counts, regeneration.

``LTC_KR_SEC`` is ``LTC_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M13, after Term's M1, Medical's M9, Cancer's M11 and
JPLIB-SEC-PLAN.md's LTC), and represented so that it compiles under modelx-cython
(milestone M14, the C step, after Term's M2, Medical's M10 and jplib's LTC), which left the
numbers as the E step made them.  It runs on two clocks: ``t`` counts months from the
valuation date, the same month for every model point, and ``duration_mth(t)`` counts the
months the policy has been in force, ``duration_mth_init() + t``.  A model point may be a
policy already in force at the valuation date, in any month, one issued at it, or one to be
issued after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with its state
beside its count, each measured at the valuation instant: the healthy, light and care
shares of the count; the rider's ledger; the **annuity cohorts in payment**, by the months
since their 진단확정일 (the date a certification is confirmed), two counts a cohort, its
lives alive in care and the lives its block of monthly instalments under way is paid on,
and its amount, the grade blend and the 감액 (reduction) frozen at certification, in the
companion ``ann_cohorts_sec.csv``; and the basis the contract fixed at issue, the 예정이율
and the 해약공제 (surrender charge), the point's own.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``LTC_KR_S``, and ``test_model_conventions_kr.py`` asserts
that cell by cell on the twins of S's nine new-business points (T1), so every golden of
``test_long_term_care_kr.py`` holds on this model with no number copied.  The conventions
also hold the SEC family's other rules: every frame opens at ``t = 0``, ``pols_if`` is the
``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new business, new business
enters once, and nothing happens before issue.  This module holds the rest of the plan's
tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (KRLIB-SEC-PLAN.md §6.6,
  *Splice months*): the 보장개시일 (the waiting period) and its void, the 감액기간 and the
  anniversary, the first cohort's first test, the rider's wait, the 간병연금's cap filling
  the window, the 납입기간's end and the cliff, the 해약공제's run-off, age 65, mid-year, the
  last anniversary and the frame's last two rows.  Every module that ships off is switched
  on in both models (:data:`SWITCHED_ON`), and the variants reach what the shipped points do
  not: guarantees of 0, 24 and 36 months, no wait and no 감액, a 24-month cap, a female life
  to 100세만기 on a gate with a light state, 85세만기 15년납, the rider's point on the level
  lapse vector, the rider's ``min`` binding on a heavy lapse table, and the care-state, the
  light-grade and the rider's mortality caps binding under multiples of 6.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the contract's longest cover, where ``LTC_KR_S``'s compartments ran two;
  and no cell a chain recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, certifications,
  deaths, lapses, voids and the maturity at the 만기, ``result_pols`` is S's report with the
  new business beside it, multiplying ``policy_count`` and the cohorts' counts by 2.5
  multiplies every flow and every counted cell by 2.5 and moves no value per policy, and the
  checks, whose tolerances scale with the policies and the cohorts, close on ten million.
* T5, validation: each malformed row of the table and each malformed cohort is refused as it
  is read, naming its point or its lines, a code, a flag or a state no policy can hold among
  them; each assumption table, malformed or holding a value that is not a number in its
  range, is refused before a value of it is read, naming its lines; the future horizon and
  the state sum's tolerance are References held to their domains; a point past its frame,
  one the contract does not issue, a table whose logistic overflows, whose prevalence rounds
  to 1 or whose month's entry rate passes 1 at an age of the contract, cohorts that do not
  hold their point's window, a rider's ledger past its bound, and a point under a Reference
  outside its domain are refused by the frame, each Reference a refusal prints refused in
  the form the compiled model does not hold, an int for a float and a float for an int
  bound; each rule's threshold is held at its edge and at the next value past it a table
  holds, a float or for the contract's bounds a year, and ``Data``'s rules and
  ``proj_len()``'s refusals in their order, each pair of neighbours broken together; each
  Reference that some point would read as another is refused on every point; the edges of
  the interface are accepted; and so is every state ``LTC_KR_S`` reaches, on each set of
  inputs on which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and ``ann_cohorts_sec.csv``
  are what the generator makes of ``LTC_KR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; expense inflation on
  the valuation clock; acquisition and the initial commission on new business alone, renewal
  commission, the 보장개시일, the 감액기간 and the premium's end on the policy clock; the committed
  rows continuing their S points; the state read rather than recomputed, each column by
  value and in each of its readers, from rows read from ``LTC_KR_S`` under References and
  tables of their own (UKLIB-SEC-PLAN.md K14), the basis fixed at issue among them; the
  claims' total in S's explicit order; the caps and floors keeping a NaN, and each check
  failing one; the values outside cover; the block; an in-force extract; the runner; the
  docstrings; the shared input tables; the disclosed incidence by sex on a table whose sexes
  hold different ages; the rider's-bound floor against the parting it covers; and what the
  default grid reaches.
* The C step's representation, in modelx: the claims total, a code of its own, is its seven
  kinds chained in S's order to the last bit, on rows where three, four and five are
  non-zero together and the reverse order parts from it, and S's infinity where the kinds
  pass the largest float; the four cohort loops add their terms in S's order, each held
  where the reverse parts; each decode is S's reading of its text, on every value a column
  can hold; each array is its table read by its keys, on the tables written in the reverse
  order; each padded array holds NaN where no file does, and its reader keeps inside it at
  both ends, the mortality array held from the table's first age; each ``Data`` vector is
  the int64 or float64 its docstring states, of the shape and from the source it states, and
  each code the value the *Codes* table states; each parameterless cell returns a Python
  number; the spec's sizes and the sample's recursion limit are what their comments derive;
  every int Reference is a bound only refusals read, ``sub65_age`` and
  ``dementia_wait_mths``, which the projection computes with, floats; every child process
  the module reads writes UTF-8; the runner rebuilds exactly when a source is newer; what
  the vectors cannot hold, or a cell cannot take, is refused; and a zero divisor and a power
  past the largest float raise Python's own error.  ``LTC_KR_S`` sums nothing with ``sum``,
  so no total here is a compensated loop and no test guards a sum's bits on Python 3.11.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``: C4 on the splice grid, its three pairs of models
  with the heavy lapse table, where the rider's ``min`` binds, bit for bit, and the capped
  References; at the contract's extremes, every cache to its last index, at the edges of the
  interface and on a point counting no policy, on keys written as floats, on tables that
  move every array and where the kinds pass the largest float, each with the model's
  ``also``, every code no swept cell reads, which a test holds to the codes each cell takes
  in modelx, row by row; the mortality array from the table's first age; the refusals,
  message for message, each naming its point's label on an extract, and every ``IndexError``
  of the compiled model alone; the deepest cold call of each chain, and of the count at the
  만기 instant, the deepest compiled, on a 1 MiB stack; a Reference set late; and the runner.
  ``test_compiled_conventions_kr.py`` holds C3, C4 on the committed points, where the
  total's order shows, with the same ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
and variant at every month, about 300 cases, run by default on a core, chosen so that
between them they reach every branch, every opening-state column, every kind of valuation
month and both sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The core's rows are taken where the
frames are short, on the oldest point and late in cover, as far as each event allows
(KRLIB-SEC-PLAN.md §6.6, *Decided* 8).  The other cases, and the rules test's scan of their
rows, carry the ``sec_full`` marker and are skipped, with the reason shown, unless
``KRLIB_SEC_FULL=1`` is set.  So do the other cases of the tests over the committed points
and of the Reference tests beyond one a Reference (``GRIDS``).  They are never dropped: one
leg of the CI matrix sets it, and ``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_long_term_care_kr_sec.py`` runs them alone.

**Memory.**  A point of this model holds about 190 cached values a month, its cohorts'
survivals ``care_surv(t, k)`` half of them, and its committed points run 1 to 841 months.
So no fixture holds the committed model swept: one pass, ``committed``, sweeps each
committed point once, in table order, records what the tests over the committed points read
of it, its reports among them, and its comparison with S, and releases it before the next;
the tests assert on the record (KRLIB-SEC-PLAN.md §6.5, *Decided* 7).  The splice's models,
the cold chains' and the history's are scoped to the classes that read them, and each row is
released once read (``_release``), as ``run_sec.py --block`` releases its points.  A compiled
comparison holds modelx's values of every row it compares until it compares them, so each
compares :data:`C4_CHUNK` rows at a time, and the splice grid's makes its own pairs and
closes each S model first, holding none of the class's beside it.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest`` reads S under its default name, and reading a model under a name in use renames
the open one.  No test writes inside the library tree: every changed input goes through
``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added beside the
models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions can
point a test at the wrong row.  And a timing or a kind is passed through ``_code``, which
gives the model's int Reference of its name where the model has one, as at stage ``"EC"`` it
does, and the string at stage ``"E"``; every comparison with S passes
``kr_sec_support.codes`` and the spec's ``twin_arg_map``, which turns S's
``claims(t, None)``, its total, into ``claims(t, ALL)``, S's ``care_surv(s, t)`` into
``care_surv(t, t - s)``, and S's ages, floats, into the whole ages the age-keyed basis
takes.

What jplib's LTC module holds that this one does not, and why: the terminating cohort and
its first defect, the lump-sum, waiver and annuity ledgers nested in one another, the state
test and recovery, and the selective lapse and the issued cohort's share it reads, none of
which ``LTC_KR_S`` has.  What it holds in their place: the three compartments; the 간병연금
paid monthly on an annual test, two counts and a frozen amount a cohort, the counts beside
``policy_count``; the void inside the 보장개시일 and its refund; the 계약자적립액 and its
basis fixed at issue; and the 만기 instant, a frame of one row.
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

import kr_registry
from kr_registry import model_path, point_keys, projection
from kr_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, _float_texts, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from kr_sec_support import (
    compiled_case, compiled_mismatches, exact_here, reporting_cells, run_compiled)
from kr_sec_support import _LTC_AGED, _LTC_CODED, _ltc_c4_also

SEC, TWIN = "LTC_KR_SEC", "LTC_KR_S"
TABLE, COHORTS = "model_point_table_sec.csv", "ann_cohorts_sec.csv"
MORT, PREV, GRADE = "mort_table.csv", "prevalence_table.csv", "grade_share_table.csv"
INC, DEM, LAPSE, AV = ("incidence_table.csv", "dementia_table.csv", "lapse_table.csv",
                       "av_table.csv")
SPEC = SEC_SPECS[SEC]

# S's nine new-business points: the anchor cell, male 40 to 90세만기, 20년납, 1~2등급, the
# 미지급형 (1); its female twin (2); male 60, 10년납 (3); female 55 to 95 on the 1~5등급 gate,
# the annuity off, the progression's cap binding in every month (4); male 30 to 100세만기, the
# longest cover, 30년납, on the 1~인지지원등급 gate, which leaves no light state, the rider on
# (5); female 65, 10년납, the 1등급 gate, half_during (6); male 70, the oldest, 10년납, a
# 60-month cap, the 표준형 surrender form and the level lapse vector (7); female 50, 3등급
# gate, the 간편심사 loading and the rider (8); and male 45 on the 1~4등급 gate, the 180-day
# 보장개시일 and the two-year 감액, the progression's cap binding from policy month 492 (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# What the splice switches on in every row of its copies of S's table, in both models alike:
# the 간병연금, off on point 4, and the rider, off on seven points (KRLIB-SEC-PLAN.md §6.6:
# "no Reference of S's ships at 0 or off: the modules that ship off are columns").  Each hides
# a state from any comparison where it is off, the rider its ledger and the annuity its
# cohorts.  The committed rows hold each off, at the shipped columns, against S.
SWITCHED_ON = {"annuity_on": True, "dementia_rider": True}

# The variants, each an S point with columns of its own, under its own point_id, in the
# splice's copy of S's table, every module switched on (SWITCHED_ON), for what the shipped
# points leave unreached (§6.6, *Splice months*): guarantees of 0, which is 12's to the bit,
# 24 and 36 (10, 11, 12); no 보장개시일 and no 감액 (13); a 24-month cap, its window full at
# 26 (14); female 30 to 100세만기 on the 1~2등급 gate, the longest cover with a light state
# (15); 85세만기 15년납 (16); and the rider's point on the level lapse vector (17).  Each is
# (the S point it changes, the columns it changes); the policy_id keeps the generated ids
# apart.
VARIANTS = {
    10: (7, {"policy_id": "LTC-009010", "annuity_guar_mths": 0}),
    11: (7, {"policy_id": "LTC-009011", "annuity_guar_mths": 24}),
    12: (6, {"policy_id": "LTC-009012", "annuity_guar_mths": 36}),
    13: (7, {"policy_id": "LTC-009013", "wait_mths": 0, "red_mths": 0}),
    14: (7, {"policy_id": "LTC-009014", "annuity_max_mths": 24}),
    15: (5, {"policy_id": "LTC-009015", "sex": "F", "benefit_grade": "g2"}),
    16: (1, {"policy_id": "LTC-009016", "term_age": 85, "prem_period_years": 15}),
    17: (8, {"policy_id": "LTC-009017", "lapse_form": "pyojun"}),
}

# And two more pairs of models, since a lapse table and a Reference are every point's:
# 18 and 19, S points 7 and 1 on a lapse table at 50% in every year, the rider on, where the
# rider's ledger reaches the count in force, its min binding from policy month 100 on point
# 7 and from 157 on point 1, which no derived row can set (§6.6, *Decided* 5: the heavy
# variant); and 20 and 21, S point 5 under care_mort_mult, light_mort_mult and
# dem_mort_mult of 6, the care-state, the light-grade and the rider's mortality caps
# binding from age 99, policy month 828, References no committed row moves: on 20 its gate,
# g6, the care cap and the rider's, and on 21 the gate made g2, which holds a light state,
# the light-grade cap too (finding 6 of M13's review: "each branch of a cap is met by a
# test input").
HEAVY = {18: (7, {"policy_id": "LTC-009018"}), 19: (1, {"policy_id": "LTC-009019"})}
HEAVY_LAPSE = 0.5
CAPPED = {20: (5, {"policy_id": "LTC-009020"}),
          21: (5, {"policy_id": "LTC-009021", "benefit_grade": "g2"})}
CAPPED_REFS = {"care_mort_mult": 6.0, "light_mort_mult": 6.0, "dem_mort_mult": 6.0}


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
    """The splice's S table: S's committed table with the :data:`VARIANTS` appended, every
    module switched on."""
    return _switched_on(_with(_s_table(), VARIANTS))


def _s_heavy_table():
    """The heavy pair's S table: :data:`HEAVY` alone, every module switched on."""
    return _switched_on(_with(_s_table(), HEAVY).loc[list(HEAVY)])


def _s_capped_table():
    """The capped pair's S table: :data:`CAPPED` alone, every module switched on."""
    return _switched_on(_with(_s_table(), CAPPED).loc[list(CAPPED)])


def _heavy_lapse():
    """The heavy pair's lapse table: S's, every value :data:`HEAVY_LAPSE`, so that both the
    log-linear and the level vector run at 50% a year."""
    table = pd.read_csv(model_path(TWIN).parent / LAPSE)
    return table.assign(value=HEAVY_LAPSE)


def _frame(row):
    """The frame from issue of an S row: ``LTC_KR_S``'s ``proj_len()``, ``12 (term_age -
    issue_age) + 1``, its last row the 만기 instant."""
    return 12 * (int(row["term_age"]) - int(row["issue_age"])) + 1


FRAME = {p: _frame(row) for p, row in pd.concat(
    [_s_table_with_variants(), _s_heavy_table(), _s_capped_table()]).iterrows()}

# T2's months (KRLIB-SEC-PLAN.md §6.6, *Splice months*), on every S point: 1; 2 to 4, the
# 보장개시일 W = 3 and its void, the first paying certification at 3; 11 to 13, the first
# anniversary, age, the lapse year and renewal commission, the 감액 ending at 12; 14 to 17,
# the first cohort's first test, W + 12, the guarantee ending, the rider's wait ending at 15
# and its ledger first non-zero at 16; 121 to 123, W + n_A - 2 to W + n_A, the first cohort's
# last instalment and the window full; and 130, mid-year, every residue of z in payment.
# Then each point's own (POINT_MTHS): the 납입기간's end either side, the premium's end, the
# account's branch, the cliff and the ultimate lapse; the month of age 65 either side, the
# sub-65 carry-down ending; and on point 7 the window full at 62, and the 해약공제 run off at
# 84, on point 9 its 보장개시일, W = 6, and its two-year 감액 and its window, and the
# progression's cap from 492.  Then each point's last ones (END_MTHS): the last anniversary,
# T - 13 and T - 12, the last covered month and the 만기 instant, a frame of one row.  A month
# at or past a point's frame is left out.  T3's: issued one month on, which puts the policy
# anniversaries a month off the valuation years, and twelve, which puts them back on; and
# later, more than a year after the valuation date and at the horizon itself
# (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 2, 3, 4, 11, 12, 13, 14, 15, 16, 17, 121, 122, 123, 130)
POINT_MTHS = {1: (239, 240, 241, 299, 300, 301), 2: (239, 240, 241, 299, 300, 301),
              3: (59, 60, 61, 119, 120, 121), 4: (119, 120, 121, 239, 240, 241),
              5: (359, 360, 361, 419, 420, 421), 6: (119, 120, 121),
              7: (61, 62, 63, 83, 84, 85, 119, 120, 121),
              8: (179, 180, 181, 239, 240, 241),
              9: (5, 6, 7, 17, 18, 19, 23, 24, 25, 124, 125, 126, 239, 240, 241, 491,
                  492, 493)}
END_MTHS = (13, 12, 2, 1)
VARIANT_MTHS = {10: (14, 15, 16, 130),
                11: (15, 16, 26, 27, 28, 130),
                12: (16, 38, 39, 40, 130),
                13: (1, 2, 12, 13, 130),
                14: (25, 26, 27, 37, 38),
                15: (16, 420, 421, 839, 840),
                16: (179, 180, 181, 539, 540),
                17: (15, 16, 17, 181, 300),
                18: (1, 99, 100, 101, 120, 239),
                19: (156, 157, 158, 300, 599),
                20: (827, 828, 829, 839, 840),
                21: (827, 828, 829, 839, 840)}
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((7, 13), (7, 120), (9, 13), (3, 13))

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last ones, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *POINT_MTHS.get(p, ()),
                                  *(FRAME[p] - e for e in END_MTHS)})
                 if 0 < d < FRAME[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in (*VARIANTS, *HEAVY, *CAPPED)) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for, on the
# shortest frames each event allows: point 7, the oldest, M70 to 90, 241 months, and the
# variants built on it.  The rest of SPLICES and FUTURES run with KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 7, 2): "inside the 보장개시일: voids at t = 0, cover attaching at t = 1",
    ("derived", 7, 16): "the first cohort tested a month ago, paid past live; one tested "
                        "at the instant, its paid blank; the cohorts halved across the 감액",
    ("derived", 7, 62): "the 60-month cap's window full: the oldest cohort's last "
                        "instalment at t = 0",
    ("derived", 7, 84): "the 표준형's 해약공제 run off at t = 0, on the level lapse",
    ("derived", 7, 120): "the 10년납 end at t = 0: premiums stopping, the account's run-off",
    ("derived", 7, 239): "the last covered month",
    ("derived", 7, 240): "the 만기 instant, a frame of one row",
    ("derived", 3, 59): "age 64 at t = 0, the sub-65 carry-down in its last year",
    ("derived", 3, 60): "age 65 at t = 0, the sub-65 carry-down ending",
    ("derived", 6, 119): "half_during in its 10년납's last month, half the account paid "
                         "while paying, the month before an anniversary",
    ("derived", 6, 120): "half_during at its 10년납 end on the 1등급 gate",
    ("derived", 4, 479): "the progression's cap binding, the 1~5등급 gate",
    ("derived", 10, 16): "a guarantee of 0: each cohort paid on its live lives from its "
                         "certification, the cohort at 12 tested at the instant",
    ("derived", 11, 27): "a guarantee of 24: the first cohort's first test at t = 0, the "
                         "cohorts at 12 to 23 paid on their entrants",
    ("derived", 13, 1): "no 보장개시일 and no 감액: a cohort at t = 0's first instalment",
    ("derived", 14, 26): "a 24-month cap, the window full",
    ("derived", 18, 100): "the rider's min binding at the valuation date, on a heavy lapse "
                          "table",
    ("derived", 18, 99): "the rider's min binding in month 1",
    ("derived", 20, 839): "the care-state cap binding, under care_mort_mult 6",
    ("derived", 21, 839): "the light-grade and the rider's mortality caps binding, the "
                          "multiples 6, on a gate with a light state",
}
CORE_FUTURES = {
    (7, 1): "issued a month off the valuation anniversaries",
    (7, 12): "issued on them, a year on",
    (7, 13): "more than a year on, no renewal commission before issue",
    (7, 120): "issued at the horizon",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input LTC reads on the valuation clock (D7): S steps it on
# the policy anniversaries from issue and SEC on the valuation date's, so at the shipped 2%
# the maintenance expense of a point opened at d differs between the two by design, and at 0
# both factors are 1; the inflation test holds the clock on its own.  No Reference of S's
# ships at 0 or off: the modules that ship off are columns, which the splice's tables switch
# on (SWITCHED_ON).  The identity does not depend on the values, only on both models having
# the same ones.
SPLICED_REFS = {"inflation_rate": 0.0}

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), so that the default run
# stays near KR6's five minutes: the oldest point at 84, its 해약공제 run off, its cohorts
# full on a 60-month cap; the loaded rider's point a month past 만나이 65, 181, its ledger
# paying; the 180-day point inside its 보장개시일, 3, voiding; and the 180-day point issued
# 13 months on; each by what it is, among which every counted cell is nonzero (CORE_POINTS,
# below the helpers), the shortest frames that hold them.
CORE_ROWS = (("derived", 7, 84), ("derived", 8, 181), ("derived", 9, 3),
             ("future", 9, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  prem_accum_factor is keyed by the policy month, a clock no
# valuation date moves, and is compared at its own months (_clockless_steps).  Both tests
# compare result_pols column by column too.
CLOCKLESS = frozenset({"prem_accum_factor"})
FUTURE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"} | CLOCKLESS
SPLICE_EXEMPT = FUTURE_EXEMPT

# The cells the shipped expense inflation moves on a row restated in force, and the
# result_cf columns made of them: at the shipped References the only places a committed row
# departs from S, by design (D7).  The factor, the expenses and the net cash flow; every
# count is not among them (_continues_s).
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf"})
INFLATED = ("expenses", "net_cf")

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at a floor, a tenth of their check's tolerance,
# and every other cell at none (_compare).  check_nesting_resid is the smallest slack of the
# compartments, rounding about 0 where a compartment is empty, as the light state of a g6
# point is and the care state inside the 보장개시일.
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_nesting_resid",
                       "check_ann_ledger_resid", "check_av_continuity_resid",
                       "check_cv_form_resid", "check_net_cf_resid"})

# Each residual's check and the tolerance it holds the residual to, as the check states it,
# by what it scales with: the count's roll-forward and the nesting, roll_fwd_tol times the
# policies, max(policy_count(), 1); the annuity ledger, roll_fwd_tol times the policies and
# the cohorts carried in, max(policy_count() + ann_held_init(), 1); the cash-flow statement,
# a residual of money, val_tol times the same; and the account's continuity and the
# surrender value's bounds, money per policy, val_tol, as LTC_KR_S holds them.  A comparison
# with S holds each residual to a floor of FLOOR_SHARE of that tolerance, ten times inside
# it, so that the floor compares what the check would not (KRLIB-SEC-PLAN.md §4, *Decided at
# the review of M15*, refined), and the splice's floor test holds it at least ten times above
# the largest parting the grid it runs measures.  The full grid's figures are the record's.
RESIDUAL_SCALES = {
    "check_pols_roll_fwd_resid": "count", "check_nesting_resid": "count",
    "check_ann_ledger_resid": "cohorts", "check_net_cf_resid": "money",
    "check_av_continuity_resid": "per policy", "check_cv_form_resid": "per policy"}
assert set(RESIDUAL_SCALES) == RESIDUALS
FLOOR_SHARE = 0.1

# The rider's ledger at its bound at the valuation date, as on the heavy variant from policy
# month 100 on point 7 and 157 on point 1: S's room, pols_if - pols_dem, is then exactly 0,
# so that its first diagnoses of the month are 0, where this model's room in month 0 is the
# opening shares' sum, healthy, light and care, less pols_dem_init, 1, the ulp or two by
# which the three shares, each read back from the CSV, round about 1, either side of it: its
# first diagnoses of month 0 are that many ulps of the count, of either sign
# (KRLIB-SEC-PLAN.md §6.6, *Decided* 5, jplib's AT_THE_BOUND).  From month 1 its min binds
# as S's does, and the room is 0 in both.  So a comparison holds the rider's first
# diagnoses at four ulps of the count in force at the valuation date, and the claims, the
# claim expense, the net cash flow, the reports and the rider's columns they reach at four
# ulps of that count's flows, there (_floored).
AT_THE_BOUND = frozenset({"pols_entry_dem", "claims", "claim_expenses", "net_cf",
                          "result_cf"})

# The most by which the opening shares' sum parts from 1 on a row at the rider's bound, in
# ulps of 1, 2**-52, the comment above's "ulp or two": measured on every row of the heavy
# pair, the eight at the bound part by 0, half an ulp (point 1's variant at policy month
# 599) and one (point 7's at 101).  _floored's floor, four, is held to it, at most a few
# times it (test_the_rider_s_bound_floor_is_a_few_times_the_parting_it_covers).
BOUND_PARTING = 2

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which a count may evaluate before issue (R1, D4).  Each guards itself, answering 0 outside
# the frame before any table is read, and the guard test holds those values (OUTSIDE_COVER);
# a recursion based at t == 0 rather than at t_entry() would still evaluate them before
# issue, and give the right numbers.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "mort_rate_light", "mort_rate_care",
                   "mort_rate_care_mth", "mort_rate_dem_mth", "lapse_rate",
                   "lapse_rate_mth", "inc_rate_direct", "inc_rate_light", "prog_rate",
                   "inc_rate_direct_mth", "inc_rate_light_mth", "prog_rate_mth",
                   "dem_inc_rate_mth")

# The cells that scale with policy_count and the cohorts' counts.  Every other cell is a
# value per policy, a share per policy counted, a rate, a clock or a flag, and must not move
# when the count does: the account, the surrender value, the cohorts' amounts and every
# *_frac share among them.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_new_biz", "pols_healthy", "pols_light",
    "pols_care", "pols_healthy_mid", "pols_light_mid", "pols_care_mid", "pols_act",
    "pols_if", "pols_if_at", "pols_entry_light", "pols_entry_care_direct",
    "pols_entry_care_prog", "pols_entry_care", "pols_void", "pols_death_act",
    "pols_death_care", "pols_death", "pols_lapse", "pols_maturity", "pols_dem",
    "pols_entry_dem", "ann_live_init", "ann_paid_init", "ann_held_init", "ann_carried",
    "ann_count", "ann_pay", "ann_tests", "premiums", "claims", "expenses",
    "claim_expenses", "commissions", "net_cf", "check_pols_roll_fwd_resid",
    "check_nesting_resid", "check_ann_ledger_resid", "check_net_cf_resid", "result_cf",
    "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the three
# compartments, the rider's ledger, the month's certifications, deaths and lapses, the
# instalments, S's rates and the two values per policy; and the outflows the count leaves
# by.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_healthy", "pols_light", "pols_care",
               "pols_dem", "pols_entry_light", "pols_entry_care", "pols_death",
               "pols_lapse", "ann_count", "mort_rate", "lapse_rate", "inc_rate_direct",
               "inc_rate_light", "prog_rate", "av_pp", "cv_pp"]
OUTFLOWS = ["pols_death", "pols_lapse", "pols_void", "pols_maturity"]
PER_POLICY = ["mort_rate", "lapse_rate", "inc_rate_direct", "inc_rate_light", "prog_rate",
              "av_pp", "cv_pp"]

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order.  S's total, claims(t), its kind None, is the code ALL here, which the C step made a
# code of its own (M14).
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("LUMP", "ANNUITY", "DEMENTIA", "DEATH", "LAPSE", "VOID", "MATURITY")

# What each cell holds outside the frame, before issue and from t = proj_len() on, as its
# docstring says: no flow, no count and no rate read at an age or a policy year the policy
# does not have.  The type is part of the value: a count is a float in every branch and a
# flag a bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md
# F3).  The guard test also calls pols_if_at at each timing, and claims at each kind and at
# ALL, their total, all 0.0.
OUTSIDE_COVER = {
    "is_active": False, "in_cover": False, "mort_rate": 0.0, "mort_rate_mth": 0.0,
    "mort_rate_light": 0.0, "mort_rate_light_mth": 0.0, "mort_rate_care": 0.0,
    "mort_rate_care_mth": 0.0, "mort_rate_dem_mth": 0.0, "lapse_rate": 0.0,
    "lapse_rate_mth": 0.0, "inc_rate_direct": 0.0, "inc_rate_light": 0.0, "prog_rate": 0.0,
    "inc_rate_direct_mth": 0.0, "inc_rate_light_mth": 0.0, "prog_rate_mth": 0.0,
    "dem_inc_rate_mth": 0.0, "pols_healthy_frac": 0.0, "pols_light_frac": 0.0,
    "pols_care_frac": 0.0, "pols_if_frac": 0.0, "pols_dem_frac": 0.0, "pols_healthy": 0.0,
    "pols_light": 0.0, "pols_care": 0.0, "pols_act": 0.0, "pols_if": 0.0, "pols_dem": 0.0,
    "pols_entry_light": 0.0, "pols_entry_care_direct": 0.0, "pols_entry_care_prog": 0.0,
    "pols_entry_care": 0.0, "pols_void": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_maturity": 0.0, "pols_entry_dem": 0.0, "ann_count": 0.0, "ann_pay": 0.0,
    "ann_tests": 0.0, "ann_amount_at": 0.0, "av_pp": 0.0, "surr_chg_pp": 0.0, "cv_pp": 0.0,
    "premiums": 0.0, "expenses": 0.0, "claim_expenses": 0.0, "commissions": 0.0,
    "net_cf": 0.0, "check_ann_ledger_resid": 0.0}

# The clocks of the contract, which no guarded cell may evaluate at a month outside the
# frame: the policy year and the attained age the policy does not have there, at which a
# compiled model would read a table by an index past its bounds.  The reads that guard
# themselves are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state's scalars, in the table's order; the basis fixed at issue; the
# companion's columns; and the cells running in force adds to LTC_KR_S's, each of which the
# symbol map must name.
STATE = ("pols_healthy_init", "pols_light_init", "pols_care_init", "pols_dem_init")
BASIS = ("prem_int_rate", "surr_chg_ratio", "surr_chg_years")
COHORT_COLUMNS = ("ann_live_init", "ann_paid_init", "ann_amount_init")
FRACS = ("pols_healthy_frac", "pols_light_frac", "pols_care_frac", "pols_if_frac",
         "pols_dem_frac", "pols_entry_light_frac", "pols_entry_care_direct_frac",
         "pols_entry_care_prog_frac", "pols_entry_care_frac", "pols_entry_dem_frac")
# And the cells the C step adds (M14): the point's label, the decodes of its text, the
# grade shares at the two grades the projection reads them at, and the run-off's ratio at
# the policy month; and its rework's, sub65_age's whole age, the int every cell of an age
# reads it as.
C_CELLS = ("point_id", "sex_code", "grade_code", "cv_form_code", "is_level_lapse",
           "share_ge_g1", "share_ge_gb", "share_slope_gb", "av_ratio_m", "sub65_age_int")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "end_mth",
             "is_active", "in_cover", "pols_new_biz", *STATE, *BASIS, *COHORT_COLUMNS,
             "ann_window", "ann_carried", "ann_held_init", *FRACS, *C_CELLS)

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about three dozen cells deep, the morbidity basis below the first month's
# entries and the cohorts' loops among them, and passes under this limit.  A backward
# recursion over the frame, through t + 1, opens a chain as long as the frame, and every
# committed frame but the one-row 만기 frame runs 41 months or more.
CALL_DEPTH = 60

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  care_surv(s, t)'s
# t is its own month, read from s up, and the rules test reads its t as every cell's.
LOOK_AHEAD = frozenset()

# The cells whose argument is not a month from the valuation date, each admitted by name by
# the rules test: prem_accum_factor's is the policy month, which av_pp passes as
# duration_mth(t) and net_prem_ratio as the 납입기간, read by no chain of the frame.
OWN_CLOCK = frozenset({"prem_accum_factor"})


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
    row, ``-k`` for a future one.  The twins keep S's ``point_id`` and ``policy_id``, so the
    S policy is the twin's.  A variant's twin is the twin of its own S row, under its own
    ``policy_id``.
    """
    policy = table.at[s_point, "policy_id"]
    plain = (table["source_refs"].isna() if "source_refs" in table.columns
             else pd.Series(True, index=table.index))
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month) & plain].tolist()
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

    Each row is needed once, so each is released when read, as ``run_sec.py --block``
    releases its points (USLIB-SEC-PLAN.md F5).  Asked for again, the ItemSpace is made
    afresh and recomputes.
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


def _committed_cohorts():
    """The committed cohorts as the file holds them, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / COHORTS)


def _spec(derived=(), future=(), derived_refs=None):
    """The registered spec with its rows replaced: ``derived`` and ``future`` as given, and
    no row read under References of its own unless ``derived_refs`` names some."""
    return dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(future),
                               derived_refs=dict(derived_refs or {}))


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is
# read, not how a flow is made: the oldest point at 84, whose frame reads the mortality
# table from attained age 77, and the 180-day point issued 13 months on, whose duration_mth
# is below 0 and whose policy years read every table from its issue.  The full grid compares
# the rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None, cohorts=None):
    """A copy of the product directory whose SEC table is ``table``, its cohorts
    ``cohorts`` where given, other inputs changed by ``edits``, as
    :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if cohorts is not None:
        edits[COHORTS] = lambda _: cohorts
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None, cohorts=None):
    """LTC_KR_SEC read from a copy whose SEC table is ``edit(_committed())``, other inputs
    changed by ``edits`` and its cohorts ``cohorts`` where given."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits, cohorts)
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


def _read_back(x):
    """``x`` as ``Data`` reads it back from a table ``kr_sec_support.temp_inputs`` writes:
    the house writer's text for it (``_float_texts``), read by pandas' default parser,
    which ``LTC_KR_S`` reads its tables with and which cannot produce every double, so that
    the writer gives the nearest it can where it cannot."""
    text = _float_texts([x])[0]
    return float(pd.read_csv(io.StringIO(f"x\n{text}\n"))["x"].iloc[0])


def _held_below(edge):
    """The largest float below ``edge`` that a table holds as a float below it, through
    :func:`_read_back`: pandas' parser produces no text of the float just below this edge,
    reading the nearest as the edge itself."""
    x = math.nextafter(edge, 0.0)
    while not _read_back(x) < edge:
        x = math.nextafter(x, 0.0)
    return x


def _held_above(edge):
    """The smallest float above ``edge`` that a table holds as a float above it, through
    :func:`_read_back`."""
    x = math.nextafter(edge, math.inf)
    while not _read_back(x) > edge:
        x = math.nextafter(x, math.inf)
    return x


def _edge_of(holds, start, toward):
    """``(edge, past)``: the float nearest ``toward`` from ``start`` at which ``holds`` is
    still true, and the first past it at which it is false, each a float a table holds
    through :func:`_read_back`, found float by float in the rule's own arithmetic, the
    edge the last held value the rule accepts and the past the first held value it
    refuses."""
    x = start
    while not holds(x):
        x = math.nextafter(x, -toward)
    while holds(math.nextafter(x, toward)):
        x = math.nextafter(x, toward)
    edge = x
    while _read_back(edge) != edge:
        edge = math.nextafter(edge, -toward)
    past = math.nextafter(x, toward)
    while _read_back(past) != past:
        past = math.nextafter(past, toward)
    assert holds(edge) and not holds(past)
    return edge, past


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, the count at its timings
    over the frame, and the two published cells at each attained age the frame reads.

    :func:`kr_sec_support.sweep` reaches ``LTC_KR_S``'s ``pols_if_at`` nowhere, no S
    formula reading it, so a cell S never evaluates would be compared nowhere.  It is
    evaluated here, at ``"BEF_DECR"``, ``"BEF_LAPSE"`` and ``"AFT_DECR"``, over the frame,
    so the splice and the future comparison see it too.  So are ``disclosed_inc_at`` and
    ``disclosed_inc_ratio_at``, the published incidence and the model's ratio to it, which
    no report or check reads, at each attained age of the frame from the month on the books
    (finding 8 of M13's review): T2, T3 and the committed rows compare them with S.  The
    timing is passed through :func:`_code`, so the same sweep serves an SEC point.  The two
    labels, ``policy_id`` and ``prem_mode``, stay unread, as in S.
    """
    sweep(proj)
    for timing in ("BEF_DECR", "BEF_LAPSE", "AFT_DECR"):
        code = _code(proj, timing)
        for t in range(proj.proj_len()):
            proj.pols_if_at(t, code)
    start = proj.t_entry() if "t_entry" in proj.cells else 0
    for x in sorted({proj.age(t) for t in range(start, proj.proj_len())}):
        proj.disclosed_inc_at(x)
        proj.disclosed_inc_ratio_at(x)


# The cells of S's that take a month from the valuation date as an argument not named
# ``t``: a cohort's certification month ``s``, of its survival, S's care_surv(s, t), and of
# its amount ann_amount_at(s).
COHORT_MONTH = frozenset({"care_surv", "ann_amount_at"})


def _clock_map(sec_proj, month):
    """The ``arg_map`` a comparison of SEC row ``sec_proj`` with S from S month ``month``
    takes: every key as the spec's ``twin_arg_map`` maps it, a cohort S certified before
    ``t_entry()`` skipped, since this model carries it in the companion, from the valuation
    instant, and never evaluates it; and the certification month ``s`` of
    ``ann_amount_at(s)`` moved onto SEC's clock with ``t``.  S's ``care_surv(s, t)`` is
    SEC's ``care_surv(t, t - s)``, the twin map's on S's own months, whose ``t``
    ``kr_sec_support.twin_mismatches`` then moves onto SEC's clock as every ``t``, and whose
    months survived no clock moves."""
    base = SPEC.twin_arg_map
    entry = sec_proj.t_entry()

    def amap(name, args):
        if name in COHORT_MONTH:
            s = args[0] - month
            if s < entry:
                return None
            if name == "ann_amount_at":
                args = (s, *args[1:])
        return args if base is None else base(name, args)
    return amap


def _mismatches(s_proj, sec_proj, month=0, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    row's :func:`_clock_map`, which carries the spec's ``twin_arg_map``, ``None`` at stage
    ``"E"``.  Every comparison of a row with S goes through here, so each takes the C step's
    codes and map when they come (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into
    Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_clock_map(sec_proj, month), t_offset=month, **kwargs)


def _close(a, b, rtol=1e-9):
    """Whether two numbers agree to ``rtol`` relative with no absolute floor, NaNs
    together."""
    return a == b or (a != a and b != b) or abs(a - b) <= rtol * max(abs(a), abs(b))


def _tolerance(proj, name):
    """The tolerance the check of residual ``name`` holds it to on ``proj``
    (:data:`RESIDUAL_SCALES`)."""
    scale = RESIDUAL_SCALES[name]
    if scale == "count":
        return proj.roll_fwd_tol * max(proj.policy_count(), 1.0)
    if scale == "cohorts":
        return proj.roll_fwd_tol * max(proj.policy_count() + proj.ann_held_init(), 1.0)
    if scale == "money":
        return proj.val_tol * max(proj.policy_count() + proj.ann_held_init(), 1.0)
    return proj.val_tol


def _floor(proj, name):
    """The floor a comparison holds residual ``name`` to on ``proj``: :data:`FLOOR_SHARE`
    of its check's tolerance (:func:`_tolerance`)."""
    return FLOOR_SHARE * _tolerance(proj, name)


def _clockless_steps(s_proj, sec_proj, month):
    """Where :data:`CLOCKLESS`'s cells depart from S's at their own months.

    ``prem_accum_factor(m)`` takes the policy month, a clock no valuation date moves: it is
    compared at every policy month S cached it at, in both models, exactly.
    """
    found = []
    for name in sorted(CLOCKLESS):
        for (m,) in _cached_args(s_proj.cells[name]):
            a, b = s_proj.cells[name](m), sec_proj.cells[name](m)
            if a != b:
                found.append(f"{name}({m}): S {a!r}, SEC {b!r}")
    return found[:20]


def _floored(s_proj, month):
    """The cells, and ``result_cf``'s columns, a comparison with S point ``s_proj`` from S
    month ``month`` on holds at an absolute floor, each mapped to its floor.

    Where the rider's ledger is at its bound at the valuation date, S's ``pols_dem(month)``
    its ``pols_if(month)`` and above 0 on a row in force, :data:`AT_THE_BOUND`: the rider's
    first diagnoses at four ulps of 1 times that count, and the claims, the claim expense,
    the net cash flow and the reports at the same times the rider's benefit and the claim
    expense per diagnosis, the most by which the opening shares' roundings part the two
    models' rooms in month 0.  None elsewhere.  Returns ``(cells, columns)``.
    """
    cells, columns = {}, {}
    if month > 0 and s_proj.dementia_rider():
        count = s_proj.pols_if(month)
        if count > 0.0 and s_proj.pols_dem(month) == count:
            room = 4 * 2.0 ** -52 * count
            paid = room * s_proj.dementia_amount()
            handled = room * s_proj.expense_claim
            cells = {"pols_entry_dem": room, "claims": paid, "claim_expenses": handled,
                     "net_cf": paid + handled, "result_cf": paid + handled}
            columns = {"claims_dementia": paid, "claim_expenses": handled,
                       "net_cf": paid + handled}
    assert set(cells) <= AT_THE_BOUND
    return cells, columns


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together; then
    every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the care lives of a
    young point fall below 1e-8.  Then the cells of :data:`RESIDUALS` alone: their exact
    value is 0, and the computed one moves by an ulp of what it closes when an opening state
    comes back from the CSV one ulp off, each to its floor, a tenth of the tolerance its
    check holds it to (:func:`_floor`), as KRLIB-SEC-PLAN.md §4's *Decided at the review of
    M15* has it.  Then the cells and columns :func:`_floored` names on a row whose rider's
    ledger is at its bound at the valuation date, each at its floor; and the cells on the
    policy clock at their own months (:func:`_clockless_steps`).  Returns the mismatch
    lines, empty when the row is S's.
    """
    floored, floored_columns = _floored(s_proj, month)
    found = []
    for report in ("result_cf", "result_pols"):
        keep = columns if report == "result_cf" else None
        if report == "result_cf" and floored_columns:
            whole = list(keep if keep is not None else s_proj.result_cf().columns)
            keep = [c for c in whole if c not in floored_columns]
            for column, floor in floored_columns.items():
                if column in whole:
                    found += [f"{report}: {line}" for line in frame_mismatches(
                        s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
                        columns=[column], atol=floor)]
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, month,
                         exempt=exempt | RESIDUALS | set(floored), atol=0.0)
    for name in sorted(RESIDUALS - exempt):
        found += _mismatches(s_proj, sec_proj, month,
                             exempt=set(s_proj.cells) - {name},
                             atol=_floor(sec_proj, name))
    for cell, floor in sorted(floored.items()):
        if cell not in exempt:
            found += _mismatches(s_proj, sec_proj, month,
                                 exempt=exempt | (set(s_proj.cells) - {cell}), atol=floor)
    return found + _clockless_steps(s_proj, sec_proj, month)


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`.  The shipped 2% expense inflation runs from issue in S and from
    the valuation date here (D7), so :data:`INFLATED`'s two columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out; the inflation test holds
    them.  Every other column and cell must agree, to 1e-9 relative, with no absolute floor
    but on the residuals.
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
# by WholeLife's E step*): the splice's three pairs of models are read for the class of
# tests that read them (TestTheSplice) and closed as it ends.  The committed model is the
# module's, read once and never held swept (the module docstring's *Memory*): the committed
# pass sweeps each point and releases it.


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`).

    A fixture does this as it closes its model, so that each point's caches are freed as the
    last reference to them goes, though they are frozen (:func:`_freeze`) and though pytest
    still holds the model while the fixture's teardown runs: closing alone leaves them for a
    collection that the freeze defers to the module's end.  The keys are the ItemSpaces'
    own, not the table's, so that a model whose ``Data`` refused its table is released too.
    """
    for key in list(model.Projection.itemspaces):
        _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector.

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's S
    once more for each point it sweeps (:func:`_swept`), so that the collections after it no
    longer scan the objects a swept model holds.  The collection first means no garbage is
    frozen with them.  :func:`_collector` undoes the freezes as the module ends; a fixture
    that closes its models before then releases their points first (:func:`_release_all`).
    """
    gc.collect()
    gc.freeze()


@pytest.fixture(scope="module", autouse=True)
def _collector():
    """Undo, as the module ends, the freezes its fixtures made (:func:`_freeze`).

    Set up before every other fixture of the module, it is torn down after them all, once
    every model the module read is closed, and then returns what was frozen to the collector
    and collects it, so that nothing frozen here outlives the module.
    """
    yield
    gc.unfreeze()
    gc.collect()


@pytest.fixture(scope="module")
def sec_model():
    """LTC_KR_SEC read in place, as committed, and never held swept.

    The committed pass (:func:`committed`) sweeps its points one at a time, and every other
    test that reads a point releases it once read, so that the model holds one point at a
    time (the module docstring's *Memory*).
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    try:
        yield model
    finally:
        _release_all(model)
        model.close()


def _splice_pair(root, tag, s_table, edits=None, refs=None, whole=False):
    """An S model on ``s_table``, the assumption tables ``edits`` changes and the
    References ``refs`` sets, and the SEC model of the splice's rows of its points, the
    core's or the full grid's, every row of them where ``whole``: ``(s, sec)``.

    SEC runs on the same assumption tables and References, and on a model point table and
    annuity cohorts of its own, built by the generator from the registered spec with its
    rows replaced by the cases this run selects on the points ``s_table`` holds
    (:func:`_selected`), out of this S model, so each row opens with the state of the very
    run it is compared with, its cohorts in payment among it.  :data:`SPLICED_REFS` is set
    in both, before either computes anything.
    """
    refs = {**SPLICED_REFS, **(refs or {})}
    s_folder = temp_inputs(root / f"s_{tag}", model_path(TWIN), model_points=s_table,
                           edits=edits)
    s = mx.read_model(s_folder, name=_name(f"s_{tag}"))
    for ref, value in refs.items():
        setattr(s.Projection, ref, value)
    points = set(s_table.index)
    derived = [(p, d) for kind, p, d in (SPLICES if whole
                                         else _selected(SPLICES, CORE_SPLICES))
               if p in points]
    futures = [(p, k) for p, k in (FUTURES if whole else _selected(FUTURES, CORE_FUTURES))
               if p in points]
    table, companions = build_sec_table(_spec(derived, futures), s)
    assert set(companions) == {COHORTS}
    sec_folder = _sec_inputs(root / f"sec_{tag}", table, edits, companions[COHORTS])
    sec = mx.read_model(sec_folder, name=_name(f"sec_{tag}"))
    for ref, value in refs.items():
        setattr(sec.Projection, ref, value)
    return s, sec


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs: ``(s, sec, s_heavy, sec_heavy, s_capped,
    sec_capped)``.

    S is read from a copy of the product directory whose table has the variants appended
    and every module switched on (:func:`_s_table_with_variants`); the heavy variants, whose
    lapse table is their own, from a second copy, beside their own SEC model
    (:func:`_s_heavy_table`, :func:`_heavy_lapse`); and the capped variant, under
    :data:`CAPPED_REFS`, from a third.  Each SEC model reads the rows of its S model's points
    (:func:`_splice_pair`).  No input table moves with ``d``: LTC's one valuation-clock
    input is the ``inflation_rate`` Reference.  Each S point is swept by the first case that
    compares a row of it (:func:`_swept`), and stays swept, frozen out of the collector, so
    the default run sweeps only the points its core reads; each SEC row is projected by the
    case that compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its
    models are closed as the class ends, their points released first (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    models = []
    try:
        models += _splice_pair(root, "main", _s_table_with_variants())
        models += _splice_pair(root, "heavy", _s_heavy_table(), {LAPSE: _heavy_lapse()})
        models += _splice_pair(root, "capped", _s_capped_table(), refs=CAPPED_REFS)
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


def _pair_of(s_point):
    """The index of the splice's pair that holds S point ``s_point``: the heavy pair's, the
    capped pair's, or the main one every other point is in."""
    return 2 if s_point in HEAVY else 4 if s_point in CAPPED else 0


def _s_of(spliced, s_point):
    """The splice's S model that holds S point ``s_point`` (:func:`_pair_of`)."""
    return spliced[_pair_of(s_point)]


def _sec_of(spliced, s_point):
    """The splice's SEC model that reads S point ``s_point``'s rows, beside its S model."""
    return spliced[_pair_of(s_point) + 1]


# The splice's S points swept so far, as (model name, S point) (_swept).
_SWEPT = set()


def _swept(model, s_point):
    """The ItemSpace of S point ``s_point`` in ``model``, a splice's S, swept.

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
    runs them (:func:`kr_sec_support.full_sweep`), and C4's also, every timing and every
    kind at every month (``SPEC.c4_also``): no report of a row need read every state, and a
    base at ``t == 0`` would hide in a cell the reports leave unread (USLIB-SEC-PLAN.md
    §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...], "ahead": [...],
    "raised": [...]}``: every cached call with a negative argument; every precedent keyed
    by a month before ``t_entry()`` of a call keyed by a month at or after it; every
    precedent keyed by a month beyond ``t + 1`` of a call keyed by ``t``, but
    :data:`LOOK_AHEAD`'s, which is empty; and every call the full sweep found raising.  A
    precedent is a call's as modelx's dependency graph records it.  :data:`OWN_CLOCK`'s
    cells, whose argument is the policy month, are no month from the valuation date, and are
    admitted by name: neither their arguments nor their precedents are read.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    try:
        SPEC.c4_also(proj)
    except Exception as err:                    # reported, so the scan goes on
        raised.append(f"c4_also: {_raised(err)}")
    entry = proj.t_entry()
    negative, early, ahead = [], [], []
    for name, cells in proj.cells.items():
        if name in OWN_CLOCK:
            continue
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if t_pos is None:
                continue
            t = args[t_pos]
            for node in cells.preds(*args):
                if node.obj.name in OWN_CLOCK:
                    continue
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


def _carried_kinds(x):
    """How the cohorts row ``x`` carries in are paid over its frame: each of
    ``"guaranteed"``, a cohort paid on its entrants inside its guarantee; ``"last test"``, one
    paid on the survivors of a test before the valuation instant; and ``"tested"``, one paid
    on its live lives carried from the instant to a test at or after it, that some cohort
    meets in some month of cover, ``ann_carried``'s three branches."""
    kinds = set()
    if x.duration_mth_init() <= 0 or not x.annuity_on():
        return kinds
    guar, cap = x.annuity_guar_mths(), x.annuity_max_mths()
    for z in range(1, x.ann_window() + 1):
        for t in range(0, min(x.proj_len() - 1, cap - z)):
            u = t + z
            if u < guar:
                kinds.add("guaranteed")
            elif 12 * (u // 12) < z:
                kinds.add("last test")
            else:
                kinds.add("tested")
    return kinds


def _pyojun_floor(x, t):
    """Whether the 표준형's ``max(AV - charge, 0)`` binds in month ``t``: the charge above the
    account while it runs."""
    return (x.cv_form() == "pyojun" and x.is_active(t)
            and x.av_pp(t) - x.surr_chg_pp(t) < 0.0)


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use: a
# point inside its 보장개시일 and one without one, inside its 감액기간, the window sparse and
# full, a cohort tested at the instant, its paid blank, one past its last test, paid past
# live, and one inside its guarantee, the light, care and rider's states held, the rider's
# ledger at its bound, the 납입완료 at t = 0, age 65 at t = 0 and the 만기 instant alone.  In
# the frame, every branch and both sides of each min and max the full grid reaches: cover
# attaching, the 감액 ending and the rider's wait ending inside the frame, a void, each of the
# carried cohorts' three branches, a survival test, the progression's cap binding and slack,
# the care cap binding, the rider's min binding and slack, premiums payable and stopped, the
# lapse past the payment term and the level lapse, each surrender form's branches and the
# 표준형's floor binding and slack, the account accumulating and running off, renewal
# commission's start in the frame, the light state's entries and the maturity.
AT_VALUATION = {
    "inside the 보장개시일": lambda x: 0 < x.duration_mth_init() < x.wait_mths(),
    "no 보장개시일": lambda x: x.duration_mth_init() > 0 and x.wait_mths() == 0,
    "inside the 감액기간": lambda x: 0 < x.duration_mth_init() < x.red_mths(),
    "the window sparse": lambda x: 0 < x.ann_window() < x.annuity_max_mths() - 1,
    "the window full": lambda x: x.ann_window() == x.annuity_max_mths() - 1,
    "a cohort tested at the instant": lambda x: any(
        z % 12 == 0 and z >= x.annuity_guar_mths() for z in range(1, x.ann_window() + 1)),
    "a cohort past its last test": lambda x: any(
        z % 12 != 0 and z >= x.annuity_guar_mths()
        and x.ann_paid_init(z) > x.ann_live_init(z) for z in range(1, x.ann_window() + 1)),
    "a cohort inside its guarantee": lambda x: any(
        z < x.annuity_guar_mths() for z in range(1, x.ann_window() + 1)),
    "the light state held": lambda x: x.pols_light_init() > 0.0,
    "the care state held": lambda x: x.pols_care_init() > 0.0,
    "the rider's ledger held": lambda x: x.pols_dem_init() > 0.0,
    "the rider's ledger at its bound": lambda x: (
        x.duration_mth_init() > 0 and x.pols_dem_init() == 1.0),
    "the 납입완료 at t = 0": lambda x: x.duration_mth_init() == x.prem_period_mths(),
    "age 65 at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.duration_mth_init() % 12 == 0 and x.age(0) == 65),
    "the 만기 instant alone": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "cover attaching in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.wait_mths() > 0),
    "a void": lambda x, t: x.pols_void(t) > 0.0,
    "the 감액 ending in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.red_mths() > 0),
    "the rider's wait ending in the frame": lambda x, t: (
        x.dementia_rider() and t > x.t_entry()
        and x.duration_mth(t) == x.dementia_wait_mths),
    "a survival test": lambda x, t: x.ann_tests(t) > 0.0,
    "the progression's cap binding": lambda x, t: (
        x.pols_light(t) > 0.0 and x.prog_rate(t) == x.prog_rate_cap),
    "the progression below its cap": lambda x, t: 0.0 < x.prog_rate(t) < x.prog_rate_cap,
    "the care cap binding": lambda x, t: x.mort_rate_care(t) == 1.0,
    "the light mortality's cap binding": lambda x, t: x.mort_rate_light(t) == 1.0,
    "the rider's mortality's cap binding": lambda x, t: (
        x.dementia_rider() and x.dem_mort_mult * x.mort_rate(t) >= 1.0),
    "an age below sub65_age": lambda x, t: x.is_active(t) and x.age(t) < x.sub65_age,
    "a gate without a light state": lambda x, t: (
        x.is_active(t) and x.prev_light_at(x.age(t)) <= 1e-12),
    "the rider's min binding in the frame": lambda x, t: (
        t > x.t_entry() and x.dementia_rider() and 0.0 < x.pols_if(t) == x.pols_dem(t)),
    "the rider's min slack": lambda x, t: 0.0 < x.pols_dem(t) < x.pols_if(t),
    "premiums payable": lambda x, t: x.premiums(t) > 0.0,
    "premiums stopped in cover": lambda x, t: (
        x.in_cover(t) and x.duration_mth(t) >= x.prem_period_mths()),
    "the lapse past the payment term": lambda x, t: (
        x.lapse_form() == "mujihae" and x.is_active(t)
        and x.policy_year(t) > x.prem_period_years()),
    "the level lapse": lambda x, t: x.lapse_form() == "pyojun" and x.lapse_rate(t) > 0.0,
    "the 미지급형's nil value while paying": lambda x, t: (
        x.cv_form() == "mijigeup" and x.duration_mth(t) < x.prem_period_mths()
        and x.av_pp(t) > 0.0),
    "the 미지급형's value after paying": lambda x, t: (
        x.cv_form() == "mijigeup" and x.cv_pp(t) > 0.0),
    "half_during's half while paying": lambda x, t: (
        x.cv_form() == "half_during" and x.duration_mth(t) < x.prem_period_mths()
        and x.cv_pp(t) > 0.0),
    "half_during's whole after paying": lambda x, t: (
        x.cv_form() == "half_during" and x.duration_mth(t) >= x.prem_period_mths()
        and x.cv_pp(t) > 0.0),
    "the 표준형's charge running off": lambda x, t: (
        x.cv_form() == "pyojun" and x.surr_chg_pp(t) > 0.0),
    "the 표준형's floor binding": lambda x, t: _pyojun_floor(x, t),
    "the 표준형's value above its floor": lambda x, t: (
        x.cv_form() == "pyojun" and x.cv_pp(t) > 0.0),
    "the account accumulating": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) <= x.prem_period_mths() and x.av_pp(t) > 0.0),
    "the account running off": lambda x, t: (
        x.duration_mth(t) > x.prem_period_mths() and x.av_pp(t) > 0.0),
    "renewal commission starting in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == 12),
    "light entries": lambda x, t: x.pols_entry_light(t) > 0.0,
    "the maturity": lambda x, t: x.pols_maturity(t) > 0.0,
}
CARRIED = ("guaranteed", "last test", "tested")


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``, the
    latter in some month of its frame on the books, and the carried cohorts' branches
    (:func:`_carried_kinds`), each as ``"a carried cohort: <kind>"``."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    reached |= {what for what, holds in IN_FRAME.items()
                if any(holds(x, t) for t in frame)}
    return reached | {f"a carried cohort: {kind}" for kind in _carried_kinds(x)}


def _partings(s_proj, sec_proj, month):
    """``{residual: (parting, tolerance)}``: the largest absolute parting of each residual
    of :data:`RESIDUALS` between S point ``s_proj`` and SEC row ``sec_proj``, at every
    argument S cached inside the row's frame, on SEC's clock; and the tolerance the row's
    check holds the residual to (:func:`_tolerance`)."""
    found = {}
    end = sec_proj.proj_len()
    for name in sorted(RESIDUALS):
        parting = 0.0
        for (t_s,) in _cached_args(s_proj.cells[name]):
            t = t_s - month
            if 0 <= t < end:
                parting = max(parting, abs(s_proj.cells[name](t_s)
                                           - sec_proj.cells[name](t)))
        found[name] = (parting, _tolerance(sec_proj, name))
    return found


def _settle(records, case, model, key, s_proj=None):
    """Record what the rules and the core grid's reach need of a row, and release it.

    ``case`` is the row's (row_kind, S point, source_mth) and ``key`` its registry key in
    ``model``, a splice's SEC model, and ``s_proj`` the S point it was compared with.  A T2
    or T3 case calls this once it has compared the row, whatever the comparison found, so the
    row is released either way.  The record is :func:`_rule_breaches`'s, with the row's
    :func:`_branches` and its residuals' :func:`_partings` from S, and a row that raises is
    recorded as raising, which the rules test reports.
    """
    try:
        proj = projection(model, key)
        record = _rule_breaches(proj)
        record["branches"] = _branches(proj)
        record["partings"] = (_partings(s_proj, proj, case[2]) if s_proj is not None
                              else {})
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {"negative": [], "early": [], "ahead": [], "raised": [],
                  "branches": set(), "partings": {}, "failed": _raised(err)}
    finally:
        _release(model, key)
    records[case] = record
    return record


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    if case not in records:
        s, sec = _s_of(spliced, case[1]), _sec_of(spliced, case[1])
        _settle(records, case, sec, _row_key(sec, *case), _swept(s, case[1]))
    return records[case]


# ---------------------------------------------------------------------------
# Helpers of the every-state test, which TestTheSplice holds


def _every_state_months(end):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first 30, through which the 보장개시일, the 감액, the rider's wait and the first cohort's
    first test end and ``Data``'s rules for each hold; each anniversary and the months either
    side of it, where each cohort's test falls and the paid column turns blank; and the last
    13 months of the frame.  With ``KRLIB_SEC_FULL=1``, every month.  Each after the twin's
    month, 0, and before ``end``.
    """
    if SEC_FULL:
        return list(range(1, end))
    months = {*range(1, 31), *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a, a + 1))}
    return sorted(m for m in months if 0 < m < end)


def _states(s, points=None):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``, or
    on ``points``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        if points is not None and point_id not in points:
            continue
        end = projection(s, key).proj_len()
        found += [(point_id, d) for d in _every_state_months(end)]
    return found


def _refused_in_force(folder, refs):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``, read with ``refs``
    set first: ``Data``'s refusal, or each row's ``proj_len()``'s, each by the line that
    names it.  Each row is released once asked (:func:`_release`)."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        try:
            model.Data.model_point_table()
            model.Data.ann_cohorts()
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

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing, ``claims`` at each
    kind of :data:`KINDS` and at ``ALL``, their total, and ``ann_carried`` at each ``z`` the
    point holds, in every month before issue and at ``t = proj_len()``, the first month
    after the frame, which the count's look-ahead reads, against :data:`OUTSIDE_COVER`, the
    counts all 0.0.  Then whether any of :data:`IN_COVER_ONLY` was evaluated at a month
    outside the frame on the way.  A cell that raises is reported as a fault too, so the
    scan goes on.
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
    window = p.ann_window()
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        calls += [("claims", (t, _code(p, "ALL")), 0.0)]
        calls += [("ann_carried", (t, z), 0.0) for z in range(1, window + 1)]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside the frame: {read}")
    return faults


# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that its models are closed as it ends (spliced).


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
        the wrong month.  The frame comparisons read SEC row ``t`` against S row ``t + d`` in
        every column of ``result_cf`` and every column of ``result_pols`` both reports hold,
        failing frames that end apart.  The cell comparison then evaluates every cell of S's
        but :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month
        ``d`` on, moved onto SEC's clock: the counts at every timing, the three
        compartments, the month's certifications, deaths, lapses and voids, the rider's
        ledger, the instalments, the survival tests and each cohort's survival
        ``care_surv``, the account and the surrender value among them.  Each compares to
        1e-9 relative with no absolute floor, but the residuals, at a tenth of their checks'
        tolerances; where the rider's ledger is at its bound at the valuation date, its first
        diagnoses at four ulps of the count, :data:`AT_THE_BOUND`; and
        ``prem_accum_factor`` at its own policy months (:func:`_compare`).  An S cell this
        model lacked would fail it.

        The months straddle each event the cohorts carry: a cohort held at each ``z`` is
        tested on its own anniversary, its block paid on its entrants inside the guarantee,
        on the survivors of its last test before the valuation instant, or on its live
        lives carried from the instant, and the companion read a month early or late, or a
        cohort's paid lives read as its live ones, parts from S in its first year.  The row
        is then recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = _s_of(spliced, s_point), _sec_of(spliced, s_point)
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
        finally:
            del sec_proj
            _settle(splice_records, (kind, s_point, month), sec, key, s_proj)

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

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the 만기 instant, in
        ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of S's
        but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame,
        moved ``k`` later.  Each compares as the splice compares (:func:`_compare`).  Before
        issue every column of ``result_cf`` and ``result_pols`` is an exact zero, and the
        policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate has been evaluated at a month before issue.  A recursion based at
        ``t == 0`` rather than at ``t_entry()`` still gives the right numbers, each rate
        answering 0 outside the frame, and this is the only test that sees it.  The
        pre-issue rows are asserted present before they are asserted zero, in both reports:
        a frame that opened at issue would have none, and its zeros would hold of nothing.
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
            del sec_proj
            _settle(splice_records, ("future", s_point, -k), sec, key, s_proj)

    def test_each_residual_floor_is_inside_its_check_and_above_its_partings(
            self, spliced, splice_records):
        """Each residual's floor in the comparisons with S is ten times inside its check's
        tolerance and at least ten times above the largest parting the grid measures
        (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, refined).

        A floor looser than the check's tolerance compares nothing the check's bool does
        not, and one tighter than the parting the two models' roundings leave fails rows that
        continue S.  So on every row this run compares, the core by default and the full grid
        under ``KRLIB_SEC_FULL=1``, each residual's largest parting from S is recorded with
        the tolerance its check holds it to (:func:`_partings`), and the floor,
        :data:`FLOOR_SHARE` of that tolerance (:func:`_floor`), is held to at least ten times
        the parting, for the row where the parting is the largest share of its tolerance.
        The three figures, the tolerance, the floor and the largest parting, are printed, a
        line a residual, which ``pytest -rP`` shows.
        """
        worst = {}
        for case in sorted(_selected(GRID, CORE_GRID)):
            record = _record_of(spliced, splice_records, case)
            for name, (parting, tol) in record["partings"].items():
                if name not in worst or parting * worst[name][1] > worst[name][0] * tol:
                    worst[name] = (parting, tol, case)
        assert set(worst) == RESIDUALS, sorted(RESIDUALS - set(worst))
        for name, (parting, tol, case) in sorted(worst.items()):
            floor = FLOOR_SHARE * tol
            print(f"{name}: tolerance {float(tol):.3e}, floor {float(floor):.3e}, largest "
                  f"parting {float(parting):.3e} at {_case_id(*case)}")
            assert floor * 10.0 <= tol * (1.0 + 1e-12), (name, floor, tol)
            assert parting * 10.0 <= floor, (name, _case_id(*case), parting, floor)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names and points issued
        later, and on each the reports, the checks, the full sweep and C4's also are run
        first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint, and
          a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy
          month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative
          on a point in force past it, and a cohort's look-back, ``n_A - 1`` months, goes
          negative in the first ten years of a point in force, where the cohorts held are
          the companion's.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion based
          at ``t == 0`` reads the pre-issue zeros, so no number shows it and no argument goes
          negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised.

        :data:`OWN_CLOCK`'s cell, ``prem_accum_factor``, takes the policy month, not a month
        from the valuation date, and is admitted by name.  Each row was scanned by the T2 or
        T3 case that compared it (:func:`_settle`), and a row no case has scanned is scanned
        here.  The core case covers the core's rows, the full case every other row of the
        full grid, with ``KRLIB_SEC_FULL=1``.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        found = {what: [] for what in ("negative", "early", "ahead", "raised")}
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
                "ahead": "read beyond t + 1"}
        for what, lines in found.items():
            assert not lines, f"{said[what]}: {lines[:10]}"

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``LTC_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
        can be, so they must accept each state the S model reaches: a rule exercised only on
        the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So
        each point of S is restated in force by the generator, its cohorts with it, at the
        edges of its windows, or with ``KRLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside the twins: ``Data`` reads it and
        its cohorts, and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5,
        precised at M10).  The inputs move the states S reaches: the modules switched on
        move the rider's ledger and the cohorts, a guarantee or a cap each column the paid
        lives are blank at, a heavy lapse table takes the rider's ledger to its bound,
        where it equals the count and the three compartments' shares round about 1 either
        side of it, and the care cap empties the care state at 99 each month.  So the test
        runs on each set of inputs on which those states differ (precised at M9):

        * the splice's main pair, every module on and the variants beside S's points, its
          short points by default (the points the default run's core sweeps anyway, 3, 4, 6,
          7 and the variants on 7), every point with ``KRLIB_SEC_FULL=1``;
        * the heavy pair, the rider's ledger at its bound;
        * and with ``KRLIB_SEC_FULL=1``: S as shipped, the rider and the annuity off where
          they ship off; and the capped pair, under ``care_mort_mult`` 6.

        ``LTC_KR_SEC`` refuses no state ``LTC_KR_S`` reaches on these inputs, so none is set
        aside.
        """
        short = (3, 4, 6, 7, *(p for p, (base, _) in VARIANTS.items() if base == 7))
        sets = {"spliced": (spliced[0], SPLICED_REFS, None if SEC_FULL else short, {}),
                "heavy": (spliced[2], SPLICED_REFS, None, {LAPSE: _heavy_lapse()})}
        if SEC_FULL:
            sets["shipped"] = (None, {}, None, {})
            sets["capped"] = (spliced[4], {**SPLICED_REFS, **CAPPED_REFS}, None, {})
        found, states = {}, {}
        for tag, (s, refs, points, edits) in sets.items():
            own = s is None
            if own:
                s = mx.read_model(model_path(TWIN), name=_name(f"every_{tag}"))
                for ref, value in refs.items():
                    setattr(s.Projection, ref, value)
            try:
                reached = _states(s, points)
                table, companions = build_sec_table(_spec(reached), s)
                assert len(table) == len(s.Data.model_point_table()) + len(reached)
                folder = _sec_inputs(tmp_path / tag, table, edits,
                                     cohorts=companions[COHORTS])
                states[tag] = table
                refused = _refused_in_force(folder, refs)
                if refused:
                    found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
            finally:
                if own:
                    _release_all(s)
                    s.close()
        assert not found, found
        heavy = states["heavy"]
        in_force = heavy["duration_mth"] > 0
        assert (heavy.loc[in_force, "pols_dem_init"] == 1.0).any(), "no row at the bound"

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the committed points and the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside the frame each cell holds :data:`OUTSIDE_COVER`'s value, and reads no
        rate.

        On every committed point, in every month before issue and in the first month after
        the frame, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts, the shares and the instalments are 0.  So
        afterwards none of :data:`IN_COVER_ONLY` may hold a value from outside the frame:
        ``is_active``'s docstring promises that outside it no count evaluates a rate, and no
        table is read at an attained age or a policy year the policy does not have.  The
        committed table's points issued after the valuation date are two, so the same scan
        runs on the splice's future rows, the core's or, with ``KRLIB_SEC_FULL=1``, all of
        them.  Each row is made afresh first and released after.

        Several of these guards change no number the frame shows: once the counts are zero
        outside the frame, every cash flow is too, and an unguarded value multiplies a zero
        count.  They are held here because they are what the docstrings promise a caller,
        and because the C step needs them: a table read at an age or a policy year the policy
        does not have would wrap round in a compiled model rather than fail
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
        futures = _selected(FUTURES, CORE_FUTURES)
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
            f"{len(faults)} faults outside the frame, first:\n  "
            + "\n  ".join(faults[:20]))

    # ---------------------------------------------------------------------------
    # The block

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 7's twin, the point restated at month 120 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..252 and equal S's frame
        added to itself moved 120 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
        """
        s, sec = spliced[0], spliced[1]
        cases = (("derived", 7, 120), ("future", 7, -12))
        keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
        assert len(keys) == 2, "the block's rows are the core's"
        twin = _row_key(sec, "twin", 7, 0)
        try:
            frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
        finally:
            for key in (twin, *keys):
                _release(sec, key)
        block = pd.concat(frames).groupby(level="t").sum()
        sdf = _swept(s, 7).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 120).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(253))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over the splice's
        S table, each property below holds of some core case: both sexes; the oldest point;
        each 납입기간 of the shipped points, gate, surrender form, lapse form, 보장개시일 and
        감액기간; a guarantee of 0 and of more than a year, a cap below the product's; the
        heavy lapse table, the capped care mortality, and the capped light-grade and rider
        mortality on a gate with a light state; and each kind of valuation month:
        inside the 보장개시일, an anniversary, the month before one and the months between,
        the frame's last covered month and its 만기 instant alone.  And of some core future
        case: issued off the valuation anniversaries and on them, more than a year on, and
        the horizon itself.

        Then, on the splice's models, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the window sparse and full, each kind of cohort carried in, the rider's ledger
        at its bound; and every branch and both sides of every ``min`` and ``max`` the full
        grid reaches, the carried cohorts' three branches among them.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = pd.concat([_s_table_with_variants(), _s_heavy_table(),
                             _s_capped_table()])

        def at(p, column):
            return s_table.at[p, column]

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "issue age 70": lambda k, p, d: at(p, "issue_age") == 70,
            **{f"prem_period_years {v}": (lambda k, p, d, v=v:
                                          at(p, "prem_period_years") == v)
               for v in (10, 20)},
            **{f"benefit_grade {v}": (lambda k, p, d, v=v: at(p, "benefit_grade") == v)
               for v in ("g1", "g2", "g5")},
            **{f"{c} {v}": (lambda k, p, d, c=c, v=v: at(p, c) == v)
               for c, vs in (("cv_form", ("mijigeup", "half_during", "pyojun")),
                             ("lapse_form", ("mujihae", "pyojun")),
                             ("wait_mths", (0, 3)), ("red_mths", (0, 12)))
               for v in vs},
            "a guarantee of 0": lambda k, p, d: at(p, "annuity_guar_mths") == 0,
            "a guarantee past a year": lambda k, p, d: at(p, "annuity_guar_mths") > 12,
            "a cap below 120": lambda k, p, d: at(p, "annuity_max_mths") < 120,
            "the heavy lapse table": lambda k, p, d: p in HEAVY,
            "the capped care mortality": lambda k, p, d: p in CAPPED,
            "the capped light-grade and rider mortality on a gate with a light state": (
                lambda k, p, d: p in CAPPED and at(p, "benefit_grade") != "g6"
                and bool(at(p, "dementia_rider"))),
            "inside the 보장개시일": lambda k, p, d: d < at(p, "wait_mths"),
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "in the month before one": lambda k, p, d: (d + 1) % 12 == 0,
            "between them": lambda k, p, d: d % 12 not in (0, 11),
            "in the last covered month": lambda k, p, d: d == FRAME[p] - 2,
            "at the 만기 instant alone": lambda k, p, d: d == FRAME[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [what for what, holds in futures.items()
                    if not any(holds(*case) for case in CORE_FUTURES)]
        assert not missing, f"no core case reaches: {missing}"

        reached = set()
        for case in sorted(CORE_GRID):
            reached |= _record_of(spliced, splice_records, case)["branches"]
        wanted = (*AT_VALUATION, *IN_FRAME, *(f"a carried cohort: {k}" for k in CARRIED))
        missing = [what for what in wanted if what not in reached]
        assert not missing, f"no core row reaches: {missing}"
        if SEC_FULL:
            beyond = set()
            for case in GRID:
                if case not in CORE_GRID:
                    beyond |= _record_of(spliced, splice_records, case)["branches"]
            assert beyond <= reached, (
                f"the full grid alone reaches: {sorted(beyond - reached)}")

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_ltc_c4_also`, a code is simply not compared.  So the cells of a code are read
        from the model, each of a month and one more parameter, a timing or a kind
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the three
        splice models this run selects, the twins, the rows restated in force and the future
        rows among them, each such cell is asked every code in the caches' one inner width,
        0 to 7, in the row's first month on the books, and the codes it takes are those it
        does not refuse, ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the
        count's four timings, whose 4 to 7, inside the width, the cell refuses, and the
        claims' seven kinds and their total, ``ALL``.  :data:`CODED` must name exactly the
        codes each takes, by the model's own References, row by row.  Then
        :func:`_ltc_c4_also` is run on a stand-in of each of those rows (:class:`_Asked`),
        one at a time: it must ask each cell of a code at every code the cell takes on the
        row, in every month of the frame and the month after it, and no other, so that a
        code left out on one kind of row fails here, where a union over the rows would pass
        it.  And it must be the spec's ``c4_also``, which the conventions' C4 on the
        committed points passes (``kr_sec_support.spec_c4_also``).  Needs no compiler.
        """
        width, found, rows = _inner_width(), [], 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            for name, model in (("committed", fresh), ("spliced", spliced[1]),
                                ("heavy", spliced[3]), ("capped", spliced[5])):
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
                    _ltc_c4_also(stand_in)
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
        assert SPEC.c4_also is _ltc_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the splice grid's rows of its three pairs, S's points and the variants as
        twins, restated in force at T2's months and issued later, every module on, under the
        splice's References (:data:`SPLICED_REFS`): guarantees of 0, 24 and 36 months, no
        wait and no 감액, a 24-month cap, a female life to 100세만기 on a gate with a light
        state, 85세만기 15년납; the heavy lapse table, on which the rider's ``min`` binds,
        and the rows where it binds at the valuation date, which T2 holds to S at four ulps
        of the count and this holds bit for bit (``AT_THE_BOUND``, JPLIB-SEC-PLAN.md §4,
        *Decided at the review of M13*); and :data:`CAPPED_REFS`, where the care-state, the
        light-grade and the rider's mortality caps bind.  The grid is the one this run's
        ``spliced`` selects, the core by default and the full grid under
        ``KRLIB_SEC_FULL=1``, and the test carries no ``sec_full`` mark, since a skipped
        compile test fails the cython_kr job.  Each pair is made afresh, as ``spliced``
        makes it (:func:`_splice_pair`), and its S model closed before anything is
        compared, so that no S model is held beside the comparison: ``spliced``'s six
        models, which T2 holds for the class, took the shard's run to 4 GB beside it.  Each
        pair's SEC table goes beside the build :data:`C4_CHUNK` rows at a time, each chunk
        with its points' annuity cohorts, the heavy pair's with its lapse table, modelx
        sweeps every point fully, and the compiled model must agree at every argument
        modelx caches, identically on x86-64 and to 1e-12 relative elsewhere, with every
        raise and every ``Data`` array (``kr_sec_support.compiled_mismatches``).
        """
        build = sec_build(SEC)
        found = []
        for tag, s_table, edits, capped in (
                ("main", _s_table_with_variants(), None, {}),
                ("heavy", _s_heavy_table(), {LAPSE: _heavy_lapse()}, {}),
                ("capped", _s_capped_table(), None, CAPPED_REFS)):
            s, sec = _splice_pair(tmp_path / "pairs", tag, s_table, edits, capped)
            folder = sec.Data.input_dir()
            for model in (s, sec):
                _release_all(model)
                model.close()
            refs = {**SPLICED_REFS, **capped}
            table = pd.read_csv(folder / TABLE, index_col="point_id")
            cohorts = pd.read_csv(folder / COHORTS, dtype={c: str for c in COHORT_COLUMNS})
            lapse = pd.read_csv(folder / LAPSE, dtype={"value": str})
            for start in range(0, len(table), C4_CHUNK):
                chunk = table.iloc[start:start + C4_CHUNK]
                rows = cohorts[cohorts["point_id"].isin(chunk.index)]
                # Each chunk in a folder of its own: the copy of the package and the inputs,
                # 16 MB, and the comparison's run beside the copy, up to 21 MB, since
                # run_compiled makes it in the copy's parent.  The folder is removed once
                # compared, so that the full grid's 70 chunks do not hold 1.7 GB of disk.
                chunk_dir = tmp_path / f"{tag}{start}"
                case = compiled_case(build, chunk_dir / "case", model_points=chunk,
                                     edits={COHORTS: rows, LAPSE: lapse})
                found += [f"{tag} rows {start} on: {line}" for line in compiled_mismatches(
                    build, case, refs=refs, also=_ltc_c4_also)]
                shutil.rmtree(chunk_dir)
        assert not found, _mismatch_lines(found)


def test_the_rider_s_bound_floor_is_a_few_times_the_parting_it_covers(tmp_path):
    """The floor the comparisons with S hold a row at the rider's bound to is at least the
    parting it covers and at most a few times it (M14's review, finding 6; KRLIB-SEC-PLAN.md
    §4, a floor set from a measured parting read from the comment that records it).

    On a row whose rider's ledger is at its bound at the valuation date, S's room in the
    month is exactly 0, and this model's the opening shares' sum less the ledger, 1, the
    ulps by which the three shares, read back from the CSV, round about 1
    (:data:`AT_THE_BOUND`).  So on every row of the heavy pair, where the rider's ``min``
    binds, made as the splice makes it but every month of the pair at once, each row at the
    bound is read: its room in month 0 is at most :data:`BOUND_PARTING` ulps of 1, the
    comment's record, and somewhere more than 0, and :func:`_floored`'s floor there, the
    same ulps of the count on every such row, is at least the record and at most four times
    it, so that a floor widened past what the parting asks fails here, where every
    comparison under it would pass.
    """
    s, sec = _splice_pair(tmp_path, "bound", _s_heavy_table(), {LAPSE: _heavy_lapse()},
                          whole=True)
    try:
        table = sec.Data.model_point_table()
        partings, floors = {}, set()
        for label in table.index:
            if table.at[label, "row_kind"] != "derived":
                continue
            s_point, month = _s_point(table, label), int(table.at[label, "source_mth"])
            s_proj = s.Projection[s_point]
            cells, _ = _floored(s_proj, month)
            if cells:
                p = _point(sec, label)
                partings[(s_point, month)] = (abs(p.pols_if_frac(0) - p.pols_dem_frac(0))
                                              / 2.0 ** -52)
                floors.add(cells["pols_entry_dem"] / (2.0 ** -52 * s_proj.pols_if(month)))
                del p
                _release(sec, _key(sec, label))
        assert len(partings) >= 2 and len(floors) == 1, (partings, floors)
        (floor,) = floors
        largest = max(partings.values())
        assert 0.0 < largest <= BOUND_PARTING, partings
        assert BOUND_PARTING <= floor <= 4 * BOUND_PARTING, (floor, partings)
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


def _cohorts_for(table):
    """The committed cohorts of the points ``table`` holds, those of every other point
    dropped, so that a table of the test's own making reads with the cohorts its rows
    have."""
    cohorts = _committed_cohorts()
    return cohorts[cohorts["point_id"].isin(table.index)].reset_index(drop=True)


# ---------------------------------------------------------------------------
# D5's chains, called cold at the contract's longest cover
#
# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's morbidity
# basis and Data's first reads of its tables.  KRLIB-SEC-PLAN.md §6.6 measured 854 for a
# cold net_cf in the last month of cover on its prototype at the longest cover, issued at 30
# and run to the 100세만기 with every module on, 839 months of chain and 15 beyond, and the
# same issued 120 months on; LTC_KR_S's ran 1,692 there, its compartments two cells a month.
# Term's 16, as for uslib's, uklib's and jplib's Term (USLIB-SEC-PLAN.md D5).  Any chain of
# two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold in the last month of
# cover, each on a read of its own: (cell, the timing it takes, or None, and the months
# before its own its deepest chain starts).  The count's head; the three compartments'
# shares and the rider's ledger, each one cell a month; the annuity's outgo, from the
# month's certifications; its survival tests, which read a cohort first a year back, each
# cohort's survival a chain of its own from its certification; the ledger check's rebuild,
# which reads its oldest cohort in payment first, annuity_max_mths - 1 months back; and
# net_cf over them all.  Each runs back to t_entry() from where it starts.
CHAIN_HEADS = (("net_cf", None, 0), ("pols_if_at", "BEF_NB", 0),
               ("pols_healthy_frac", None, 0), ("pols_light_frac", None, 0),
               ("pols_care_frac", None, 0), ("pols_dem_frac", None, 0),
               ("ann_pay", None, 0), ("ann_tests", None, 12),
               ("check_ann_ledger_resid", None, "the cap"))


def _chain_start(p, args, back):
    """The month the deepest chain of a head called at ``args`` starts from: its own, or
    ``back`` months before it, ``"the cap"`` the oldest cohort in payment's,
    ``annuity_max_mths() - 1`` back."""
    return args[0] - (p.annuity_max_mths() - 1 if back == "the cap" else back)

# The rows the default run calls cold, of the two the full grid does (_longest_rows): the
# longest cover issued 120 months on, whose frame is the longest proj_len() admits.
COLD_CORE = ("longest later",)


# The heads the compiled stack test runs cold at the 만기 instant, the frame's last row, as
# (cell, the timing it takes, or None), beside CHAIN_HEADS in the last month of cover: the
# count before lapses there, whose chain reads the light grade's count after the month's
# certifications at that instant, and that count.  On the C step's build the light grade's
# count at the 만기 instant, pols_light_mid(T - 1), was the deepest call compiled the
# contract allows, on 182 KiB and not 180, where the last month of cover's deepest ran on
# 180 (KRLIB-SEC-PLAN.md §6.6, M14's review, finding 3); on its rework's, which reads
# sub65_age's whole age through one cell, each runs on 180 and not 178.  No head of
# CHAIN_HEADS reads it at the 만기 instant, where each answers outside cover first.
MATURITY_HEADS = (("pols_if_at", "BEF_LAPSE"), ("pols_light_mid", None))

# The deepest call compiled, as (cell, timing, months before proj_len()), which the stack
# test runs among its calls: the count before lapses at the 만기 instant.
DEEPEST_COMPILED = ("pols_if_at", "BEF_LAPSE", 1)


def _chain_args(p, cell, timing, back=2):
    """The arguments the chain head ``cell`` is called at on ``p``: ``back`` months before
    ``proj_len()``, by default 2, the last month of cover, the month before the 만기
    instant, whose flows are the last a frame holds, and 1 the 만기 instant itself; with
    the timing where it takes one."""
    month = p.proj_len() - back
    if timing is None:
        return (month,)
    return (month, _code(p, timing))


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
    """The contract's longest cover, every module on, issued now and 120 months on, and each
    row's frame and ``t_entry()``.

    S point 5's twin, issued at 30, the youngest age the contract issues, to the 100세만기,
    the longest term it issues, made female on the 1~2등급 gate, which holds a light state,
    every module on, the rider and the annuity, each issued now and 120 months on, the
    shipped ``future_horizon_mth``: frames of 841 and 961 months, the longest ``proj_len()``
    admits, whose chains stop at ``t_entry()``.  Returns ``(rows, frames)``, ``frames`` as
    ``(name, label, months, t_entry)``.
    """
    committed = _committed()
    youngest = _label(committed, "twin", 5, 0)
    top = committed.index.max()
    labels = [youngest, top + 1]
    rows = committed.loc[[youngest] * 2].set_axis(labels).rename_axis("point_id")
    rows = _then(_set("sex", labels, "F"), _set("benefit_grade", labels, "g2"),
                 _set("annuity_on", labels, True), _set("dementia_rider", labels, True),
                 _set("duration_mth", [top + 1], -120),
                 _set("policy_id", [top + 1], "LTC-COLD"))(rows)
    frames = (("longest now", youngest, 841, 0),
              ("longest later", top + 1, 961, 120))
    return rows, frames


@pytest.fixture(scope="class")
def cold_folder(tmp_path_factory):
    """The inputs of :func:`_longest_rows`'s rows, in a folder of their own."""
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows,
                         cohorts=_cohorts_for(rows))
    return folder, frames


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
    step*; KRLIB-SEC-PLAN.md §6.6, *Record — M13*).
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
    """``(deepest, held)``: the cells on modelx's stack where ``cell(*args)`` on ``proj``
    runs deepest, from the call down, each by name; and every cell some stack of the call
    held twice or more, a cell a chain recurses through, whichever path is the deepest."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, deepest, counts, held = [], [], {}, set()
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            name = re.search(r"\.(\w+)\(", text).group(1)
            stack.append(name)
            counts[name] = counts.get(name, 0) + 1
            if counts[name] > 1:
                held.add(name)
            if len(stack) > len(deepest):
                deepest = list(stack)
        else:
            counts[stack.pop()] -= 1
    return deepest, held


# The cells the chains recurse through, one a chain: the three compartments' shares, the
# rider's ledger, and a cohort's survival.  Each must be among those the chain-refusal test
# checks.
CHAIN_CELLS = frozenset({"pols_healthy_frac", "pols_light_frac", "pols_care_frac",
                         "pols_dem_frac", "care_surv"})


class TestTheColdChains:
    """D5's chains, called cold, each head on a model read for it: their depth, and what the
    cells they recurse through hold."""

    # modelx warns as its stack trace starts and stops, which is all the test does with it.
    @pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
    @pytest.mark.parametrize("grid", GRIDS)
    def test_every_chain_runs_one_cell_a_month_from_a_cold_start(self, cold_folder, grid):
        """Called cold, each chain runs one cell a month back to ``t_entry()``, no more
        (D5).

        No number shows how deep a chain runs, and a compiled model runs it on the C stack,
        so a chain of two cells a month, which gives the same numbers, needs twice the stack
        on every platform (F7); ``LTC_KR_S``'s compartments run two cells a month, through
        their month's certifications, its cold ``net_cf`` ``2T + 10`` deep, 1,692 at the
        longest cover (KRLIB-SEC-PLAN.md §6.6, *Measurements*).  On a model just read,
        nothing is cached, so modelx's stack trace counts how deep a call runs, against one
        cell a month back to ``t_entry()`` from the month its deepest chain starts, and
        :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last month of
        cover, each on a read of its own, at the
        contract's longest cover, issued at 30 and run to the 100세만기, issued now and 120
        months on, every module on (:func:`_longest_rows`), each row's frame asserted first,
        as uslib's §7.5 *Record — M5* and uklib's M1 ask.  The default run takes
        :data:`COLD_CORE`'s row, the full grid the other.
        """
        folder, frames = cold_folder
        found = []
        for name, label, months, entry in frames:
            if (name in COLD_CORE) != (grid == "core"):
                continue
            for cell, timing, back in CHAIN_HEADS:
                fresh = mx.read_model(folder, name=_name("cold"))
                try:
                    p = _point(fresh, label)
                    assert p.proj_len() == months and p.t_entry() == entry, label
                    assert p.age(p.proj_len() - 1) == 100, label
                    args = _chain_args(p, cell, timing)
                    depth = _cold_depth(p, cell, args)
                    chain = _chain_start(p, args, back) - entry
                    if not chain <= depth <= chain + CHAIN_OVERHEAD:
                        found.append(f"{name}: {cell}{args} cold runs {depth} cells deep, "
                                     f"where one cell a month back to t_entry(), {entry}, "
                                     f"is {chain} and {CHAIN_OVERHEAD} more are allowed")
                    del p
                finally:
                    _release_all(fresh)
                    fresh.close()
        assert not found, found

    # modelx warns as its stack trace starts and stops, which is all the test does with it.
    @pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
    def test_no_cell_a_chain_recurses_through_formats_a_refusal(self, cold_folder):
        """No cell a cold call's deepest path holds more than once formats text
        (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §0 and UKLIB-SEC-PLAN.md's M10).

        A compiled cell's C frame holds the code that formats each of its messages, whether
        a run reaches it or not, and a chain holds a frame of each cell it recurses through
        at each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
        recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of
        C stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
        refusal of this model whose message is formatted sits in a cell no chain recurses
        through: ``proj_len()``, which every report reads first, and ``mort_rate_at_age``,
        which names an age below the table, held once at a chain's foot.  On a model just
        read, at the contract's longest cover, issued 120 months on (:func:`_longest_rows`),
        each of :data:`CHAIN_HEADS` is called cold in the last month of cover, under modelx's
        stack trace, and the cells on each stack it builds are counted.  A cell some stack
        holds twice or more is one a chain recurses through; none of them may format text
        anywhere in its formula, at a raise, in an error branch or into a local, nor raise
        other than one exception on one string constant (:func:`_text_faults`): the frame
        holds a message's code whether or not its branch runs.  :data:`CHAIN_CELLS` must be
        among the cells checked, or the test would check less than it says.
        """
        folder, frames = cold_folder
        found, checked = [], set()
        for name, label, months, entry in frames:
            if name != "longest later":
                continue
            for cell, timing, back in CHAIN_HEADS:
                fresh = mx.read_model(folder, name=_name("deepest"))
                try:
                    p = _point(fresh, label)
                    args = _chain_args(p, cell, timing)
                    stack, held = _deepest_stack(p, cell, args)
                    start = _chain_start(p, args, back)
                    assert len(stack) > start - entry, (label, cell, len(stack))
                    checked |= held
                    for n in sorted(held):
                        faults = _text_faults(p.cells[n])
                        if faults:
                            found.append(f"{cell}{args}: {n}, held twice or more on a "
                                         f"path of the call, formats text: {faults}")
                    del p
                finally:
                    _release_all(fresh)
                    fresh.close()
        assert CHAIN_CELLS <= checked, sorted(checked)
        assert not found, found


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that is
# not a number.  The repeated point_id holds another policy under the same label, as a bad
# extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 9 the twins of S's points; 10 to 16, the anchor
# cell at 4, 16, 122, 130, 240, 300 and 600; 17, the point without the annuity at 120; 18
# and 19, the rider's g6 point at 16 and 420; 20, the g1 half_during point at 120; 21 and 22,
# the oldest point at 63 and 84; 23, the loaded rider's point at 181; 24, 25 and 26, the
# 180-day point at 3, 25 and 500; and 27 and 28, the anchor and the 180-day point issued 13
# months on.  A {file} in a message is the table's filename: every case is read by one model,
# from a file of its own (the malformed fixture).


def _drop(column):
    if column == "point_id":
        return lambda table: table.reset_index(drop=True)
    return lambda table: table.drop(columns=column)


def _count(points):
    return (f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
            f"{points}")


def _whole(column, points):
    return f"{{file}}: {column} must be a whole number; it is not at point_id {points}"


def _below(column, points):
    return f"{{file}}: {column} must be below 2**53 in size; it is not at point_id {points}"


def _flag(column, points):
    return f"{{file}}: {column} must be True or False; it is not at point_id {points}"


def _code_set(column, codes, points):
    return (f"{{file}}: {column} must be {' or '.join(codes)}; it is not at point_id "
            f"{points}")


def _zero_up(column, points):
    return f"{{file}}: {column} must be 0 or more; it is not at point_id {points}"


def _amount(column, points):
    return f"{{file}}: {column} must be a number, 0 or more; it is not at point_id {points}"


def _unit(column, points):
    return (f"{{file}}: {column} must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _issued(column, value, points):
    return (f"{{file}}: {column} must be {value} on a policy not yet in force, "
            f"duration_mth 0 or less; it is not at point_id {points}")


NAN = float("nan")
GRADES = ("g1", "g2", "g3", "g4", "g5", "g6")
PAYING = ("{file}: prem_period_years must be 1 or more, at most the years of cover, "
          "term_age - issue_age; it is not at point_id {points}")
SUMS = ("{file}: pols_healthy_init, pols_light_init and pols_care_init must sum to 1 within "
        "1e-10; they do not at point_id {points}")
def _sum_edge(point):
    """``(edge, past)``: the largest healthy share of committed ``point`` at which its three
    compartments, as ``Data`` reads them back, sum to 1 within ``state_sum_tol``, and the
    first float past it, each found float by float in ``Data``'s own arithmetic,
    ``((h + l) + c - 1).abs() <= tol`` (finding 5 of M13's review)."""
    table = _committed()
    light = _read_back(float(table.at[point, "pols_light_init"]))
    care = _read_back(float(table.at[point, "pols_care_init"]))

    def holds(h):
        return abs(((h + light) + care) - 1.0) <= 1e-10
    return _edge_of(holds, float(table.at[point, "pols_healthy_init"]), math.inf)


HORIZON_121 = ("{file}: duration_mth must be -120 or more, a policy issued at most 120 "
               "months after the valuation date; it is not at point_id [28]")


def _sum_kept(point, column, value):
    """An edit that writes ``value`` into ``column`` at ``point`` and takes the difference
    off the point's healthy share, so that its three compartments still sum to 1 and the
    rule the case is for is the one that speaks."""
    def edit(table):
        moved = float(value) - float(table.at[point, column])
        healthy = float(table.at[point, "pols_healthy_init"]) - moved
        return _then(_set(column, [point], value),
                     _set("pols_healthy_init", [point], healthy))(table)
    return edit


MALFORMED = [
    ("no point_id column", _drop("point_id"), "{file} has no point_id column"),
    ("no policy_count column", _drop("policy_count"), "{file} has no policy_count column"),
    ("no duration_mth column", _drop("duration_mth"), "{file} has no duration_mth column"),
    *[(f"no {c} column", _drop(c), f"{{file}} has no {c} column")
      for c in ("pols_healthy_init", "pols_light_init", "pols_care_init", "pols_dem_init",
                "prem_int_rate", "surr_chg_ratio", "surr_chg_years", "policy_id",
                "annuity_on", "dementia_rider", "annuity_guar_mths", "prem_mode")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[16]]]),
     "{file}: point_id [16] appears more than once"),
    ("a negative count", _set("policy_count", [16], -0.1), _count([16])),
    ("a count one float below 0", _set("policy_count", [17], math.nextafter(0.0, -1.0)),
     _count([17])),
    ("a blank count", _set("policy_count", [17], NAN), _count([17])),
    ("two bad counts", _set("policy_count", [16, 18], -1.0), _count([16, 18])),
    ("a text count", _set("policy_count", [19], "abc"), _count([19])),
    ("an infinite count", _set("policy_count", [19], float("inf")), _count([19])),
    ("a fractional duration", _set("duration_mth", [16], 600.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [16]"),
    ("a blank duration", _set("duration_mth", [28], NAN),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [28]"),
    ("a duration at 2**53", _set("duration_mth", [16], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [16]"),
    ("a policy issued 121 months on", _set("duration_mth", [28], -121), HORIZON_121),
    *[(f"{flag} at {name}", _set(flag, [p], value), _flag(flag, [p]))
      for flag, p in (("annuity_on", 17), ("dementia_rider", 1))
      for name, value in (("a blank", NAN), ("the text 0", "0"), ("the text on", "on"),
                          ("1", 1))],
    ("a flag column of 1 and 0",
     lambda t: t.assign(annuity_on=t["annuity_on"].map(
         lambda v: 1 if v in (True, "True") else 0)),
     _flag("annuity_on", list(range(1, 29)))),
    ("a blank policy_id", _set("policy_id", [16], NAN),
     "{file}: policy_id must be text; it is not at point_id [16]"),
    ("an unknown sex", _set("sex", [16], "X"), _code_set("sex", ("M", "F"), [16])),
    ("a blank sex", _set("sex", [2], NAN), _code_set("sex", ("M", "F"), [2])),
    ("grade g7", _set("benefit_grade", [16], "g7"),
     _code_set("benefit_grade", GRADES, [16])),
    ("an unknown surrender form", _set("cv_form", [22], "standard"),
     _code_set("cv_form", ("mijigeup", "half_during", "pyojun"), [22])),
    ("an unknown lapse form", _set("lapse_form", [22], "level"),
     _code_set("lapse_form", ("mujihae", "pyojun"), [22])),
    ("a quarterly premium", _set("prem_mode", [16], "quarterly"),
     _code_set("prem_mode", ("monthly",), [16])),
    *[(f"{c} of {value}", _set(c, [p], value), _whole(c, [p]))
      for c, p, value in (("issue_age", 16, 40.5), ("issue_age", 1, NAN),
                          ("issue_age", 1, "forty"), ("issue_age", 1, float("inf")),
                          ("term_age", 16, 90.5), ("prem_period_years", 16, 19.5),
                          ("annuity_max_mths", 12, 119.5), ("annuity_guar_mths", 12, 12.5),
                          ("wait_mths", 24, 2.5), ("red_mths", 25, 23.5),
                          ("surr_chg_years", 22, 6.5))],
    *[(f"{c} at 2**53", _set(c, [p], 2.0 ** 53), _below(c, [p]))
      for c, p in (("issue_age", 1), ("term_age", 16), ("prem_period_years", 16),
                   ("annuity_max_mths", 12), ("annuity_guar_mths", 12), ("wait_mths", 24),
                   ("red_mths", 25), ("surr_chg_years", 22))],
    ("a term at the issue age", _set("term_age", [7], 70),
     "{file}: term_age must be above issue_age, which leaves no cover at or below it; it is "
     "not at point_id [7]"),
    ("a term below the issue age", _set("term_age", [1], 39),
     "{file}: term_age must be above issue_age, which leaves no cover at or below it; it is "
     "not at point_id [1]"),
    ("a paying period of 0", _set("prem_period_years", [1], 0),
     PAYING.replace("{points}", "[1]")),
    ("a paying period past the cover", _set("prem_period_years", [7], 21),
     PAYING.replace("{points}", "[7]")),
    ("a wait of -3", _set("wait_mths", [24], -3), _zero_up("wait_mths", [24])),
    ("a 감액 of -1", _set("red_mths", [25], -1), _zero_up("red_mths", [25])),
    ("a 해약공제기간 of -1", _set("surr_chg_years", [22], -1),
     _zero_up("surr_chg_years", [22])),
    *[(f"{c} one float below 0", _set(c, [p], math.nextafter(0.0, -1.0)), _amount(c, [p]))
      for c, p in (("lump_amount", 16), ("annuity_high", 12), ("annuity_low", 12),
                   ("dementia_amount", 18), ("premium", 1), ("surr_chg_ratio", 22))],
    ("a blank lump sum", _set("lump_amount", [16], NAN), _amount("lump_amount", [16])),
    ("an infinite premium", _set("premium", [16], float("inf")), _amount("premium", [16])),
    ("a 간편심사 loading below 1", _set("uw_loading", [23], math.nextafter(1.0, 0.0)),
     "{file}: uw_loading must be a number, 1 or more; it is not at point_id [23]"),
    ("a blank 간편심사 loading", _set("uw_loading", [23], NAN),
     "{file}: uw_loading must be a number, 1 or more; it is not at point_id [23]"),
    *[(f"a 예정이율 of {name}", _set("prem_int_rate", [p], value),
       f"{{file}}: prem_int_rate must be a number at most 1 at which the monthly rate, "
       f"(1 + i)^(1/12) - 1, the account's divisor, is above 0; it is not at point_id "
       f"[{p}]")
      for name, p, value in (("0", 14, 0.0), ("one float past 1", 14,
                                               math.nextafter(1.0, 2.0)),
                             ("-0.01", 1, -0.01), ("a blank", 13, NAN),
                             ("one float above 0", 13, math.nextafter(0.0, 1.0)))],
    *[(f"{c} one float past 1", _set(c, [16], math.nextafter(1.0, 2.0)), _unit(c, [16]))
      for c in ("pols_healthy_init", "pols_light_init", "pols_care_init", "pols_dem_init")],
    *[(f"{c} one float below 0", _set(c, [16], math.nextafter(0.0, -1.0)), _unit(c, [16]))
      for c in ("pols_healthy_init", "pols_light_init", "pols_care_init", "pols_dem_init")],
    ("a blank healthy share", _set("pols_healthy_init", [16], NAN),
     _unit("pols_healthy_init", [16])),
    ("a twin partly light", _set("pols_light_init", [1], 0.01),
     _issued("pols_light_init", 0, [1])),
    ("a twin partly in care", _set("pols_care_init", [2], 0.01),
     _issued("pols_care_init", 0, [2])),
    ("a twin partly healthy", _set("pols_healthy_init", [3], 0.99),
     _issued("pols_healthy_init", 1, [3])),
    ("a future point with the rider paid", _set("pols_dem_init", [28], 0.01),
     _issued("pols_dem_init", 0, [28])),
    ("the compartments off 1 one float past the tolerance",
     _set("pols_healthy_init", [13], _sum_edge(13)[1]), SUMS.replace("{points}", "[13]")),
    ("care lives at the 보장개시일",
     _then(_set("duration_mth", [10], 3), _sum_kept(10, "pols_care_init", 1e-9)),
     "{file}: pols_care_init must be 0 at a duration_mth of wait_mths or less, no "
     "certification paying before the 보장개시일; it is not at point_id [10]"),
    ("care lives inside the 180-day 보장개시일", _sum_kept(24, "pols_care_init", 1e-9),
     "{file}: pols_care_init must be 0 at a duration_mth of wait_mths or less, no "
     "certification paying before the 보장개시일; it is not at point_id [24]"),
    ("a light state on a g6 point", _sum_kept(18, "pols_light_init", 1e-9),
     "{file}: pols_light_init must be 0 on a g6 point, whose gate leaves no light state; "
     "it is not at point_id [18]"),
    ("the rider paid without the rider", _set("pols_dem_init", [12], 1e-9),
     "{file}: pols_dem_init must be 0 without the rider; it is not at point_id [12]"),
    # Each row below breaks two rules and is named by the first, one in each stretch of the
    # list (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*).
    ("a missing column and a repeated point_id (rules 1, 2)",
     lambda t: pd.concat([t, t.loc[[16]]]).drop(columns="pols_dem_init"),
     "{file} has no pols_dem_init column"),
    ("a repeated point_id and a negative count (rules 2, 3)",
     lambda t: pd.concat([_set("policy_count", [17], -1.0)(t), t.loc[[16]]]),
     "{file}: point_id [16] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [17], 0.5)),
     _count([16])),
    ("a fractional duration and a point issued 121 months on (rules 4, 5)",
     _then(_set("duration_mth", [16], 600.5), _set("duration_mth", [28], -121)),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [16]"),
    ("a point issued 121 months on and a flag of 2 (rules 5, 6)",
     _then(_set("duration_mth", [28], -121), _set("annuity_on", [17], 2)), HORIZON_121),
    ("a blank flag and an unknown sex (rules 6, 7)",
     _then(_set("annuity_on", [16], NAN), _set("sex", [17], "X")),
     _flag("annuity_on", [16])),
    ("an unknown code and an issue age of 40.5 (rules 7, 8)",
     _then(_set("cv_form", [16], "x"), _set("issue_age", [17], 40.5)),
     _code_set("cv_form", ("mijigeup", "half_during", "pyojun"), [16])),
    ("a wait of 2.5 and a term at the issue age (rules 8, 9)",
     _then(_set("wait_mths", [16], 2.5), _set("term_age", [7], 70)),
     _whole("wait_mths", [16])),
    ("a term at the issue age and a paying period of 0 (rules 9, 10)",
     _then(_set("term_age", [7], 70), _set("prem_period_years", [1], 0)),
     "{file}: term_age must be above issue_age, which leaves no cover at or below it; it is "
     "not at point_id [7]"),
    ("a paying period of 0 and a negative lump sum (rules 10, 11)",
     _then(_set("prem_period_years", [1], 0), _set("lump_amount", [16], -1.0)),
     PAYING.replace("{points}", "[1]")),
    ("a negative lump sum and a healthy share past 1 (rules 11, 12)",
     _then(_set("lump_amount", [16], -1.0), _set("pols_healthy_init", [17], 1.1)),
     _amount("lump_amount", [16])),
    ("a healthy share past 1 and a twin partly light (rules 12, 13)",
     _then(_set("pols_healthy_init", [16], 1.1), _set("pols_light_init", [1], 0.01)),
     _unit("pols_healthy_init", [16])),
    ("a twin partly light and the compartments off 1 (rules 13, 14)",
     _then(_set("pols_light_init", [1], 0.01), _set("pols_healthy_init", [13], 0.5)),
     _issued("pols_light_init", 0, [1])),
    ("the compartments off 1 and the rider paid without it (rules 14, 15)",
     _then(_set("pols_healthy_init", [13], 0.5), _set("pols_dem_init", [12], 1e-9)),
     SUMS.replace("{points}", "[13]")),
]


def _cohort_set(column, lines, value):
    """An edit of the cohorts that writes ``value`` into ``column`` on ``lines``, the file's
    lines, the header line 1."""
    def edit(cohorts):
        cells = cohorts[column].astype(object)
        at = cohorts.index.isin([line - 2 for line in lines])
        return cohorts.assign(**{column: cells.where(~at, value)})
    return edit


def _lines_of(point, zs):
    """The committed cohorts' lines, the header line 1, of ``point``'s ``zs``."""
    cohorts = _committed_cohorts()
    at = cohorts.index[(cohorts["point_id"] == point) & cohorts["z"].isin(zs)]
    return (at + 2).tolist()


def _z_range(line):
    return (f"{{file}}: z must be from 1 to its point's min(annuity_max_mths - 1, "
            f"duration_mth - wait_mths) on a point in force with the annuity, and none on "
            f"another; it is not on line [{line}]")


AMOUNT = ("{file}: ann_amount_init must be a number from 0 to its point's "
          "max(annuity_high, annuity_low), within 2**-51 of it, the rounding of the grade "
          "blend; it is not on line {lines}")

# The largest amount Data accepts on a point whose larger annuity is the shipped 500,000,
# in its own arithmetic: one float past it is refused (COHORTS_MALFORMED), and at it a
# point projects (the edges test).
AMOUNT_EDGE = 500000.0 * (1.0 + 2.0 ** -51)

# And the least it accepts on a cohort certified at or after the point's red_mths, whose
# 감액 factor is 1, on a point whose smaller annuity is the shipped 300,000 (finding 1 of
# M13's review): one float below it is refused, and at it a point projects.
AMOUNT_LOW_EDGE = 300000.0 * (1.0 - 2.0 ** -51)
AMOUNT_LOW = ("{file}: ann_amount_init must be at least its point's min(annuity_high, "
              "annuity_low), within 2**-51 of it, on a cohort certified at or after "
              "red_mths, whose 감액 factor is 1; it is not on line {lines}")

BLANK_AT_TEST = ("{file}: ann_paid_init must be blank at a z that is a whole number of "
                 "years at or past annuity_guar_mths, its survival test the valuation "
                 "month's event; it is not on line {lines}")
PAID_READ = ("{file}: ann_paid_init must be a number, at least ann_live_init, wherever it "
             "is read; it is not on line {lines}")
LIVE_SUM = ("{file}: the cohorts' ann_live_init must sum to at most the care lives, "
            "policy_count x pols_care_init, within state_sum_tol times max(policy_count, "
            "1), and to them where every cohort since cover attached is in the window; "
            "they do not at point_id {points}")

# The cohorts' faults, each read with the committed table, as (case, the edit of the
# cohorts, the message after the file's name).  The committed cohorts hold point 10's z 1
# on line 2, then point 11's z 1 to 13 on lines 3 to 15, point 12's 1 to 119 and so on.
COHORTS_MALFORMED = [
    ("no z column", lambda c: c.drop(columns="z"), "{file} has no z column"),
    ("no ann_paid_init column", lambda c: c.drop(columns="ann_paid_init"),
     "{file} has no ann_paid_init column"),
    ("a fractional z", _cohort_set("z", [2], 1.5),
     "{file}: z must be a whole number; it is not on line [2]"),
    ("a blank point_id", _cohort_set("point_id", [3], NAN),
     "{file}: point_id must be a whole number; it is not on line [3]"),
    ("a z at 2**53", _cohort_set("z", [2], 2.0 ** 53),
     "{file}: z must be below 2**53 in size; it is not on line [2]"),
    ("a point_id at 2**53", _cohort_set("point_id", [2], 2.0 ** 53),
     "{file}: point_id must be below 2**53 in size; it is not on line [2]"),
    ("a point the table lacks", _cohort_set("point_id", [2], 99),
     "{file}: point_id [99] on line [2] is no point of model_point_table_sec.csv"),
    ("a z twice", _cohort_set("z", [4], 1),
     "{file}: each point_id and z must have one row; point_id 11 z 1 is on line [3, 4]"),
    ("a z of 0", _cohort_set("z", [2], 0), _z_range(2)),
    ("a z certified inside the 보장개시일", _cohort_set("z", [2], 2), _z_range(2)),
    ("a z past the cap", lambda c: _cohort_set("z", _lines_of(12, [119]), 120)(c),
     _z_range(_lines_of(12, [119])[0])),
    ("a cohort on a twin", _cohort_set("point_id", [2], 1), _z_range(2)),
    ("a cohort on the point without the annuity", _cohort_set("point_id", [2], 17),
     _z_range(2)),
    ("live lives one float below 0",
     _cohort_set("ann_live_init", [2], math.nextafter(0.0, -1.0)),
     "{file}: ann_live_init must be a number, 0 or more; it is not on line [2]"),
    ("blank live lives", _cohort_set("ann_live_init", [4], NAN),
     "{file}: ann_live_init must be a number, 0 or more; it is not on line [4]"),
    ("text live lives", _cohort_set("ann_live_init", [4], "some"),
     "{file}: ann_live_init must be a number, 0 or more; it is not on line [4]"),
    ("an amount past the larger annuity", _cohort_set("ann_amount_init", [2], 500000.5),
     AMOUNT.replace("{lines}", "[2]")),
    ("an amount one float past the blend's rounding",
     _cohort_set("ann_amount_init", [2], math.nextafter(AMOUNT_EDGE, math.inf)),
     AMOUNT.replace("{lines}", "[2]")),
    ("a blank amount", _cohort_set("ann_amount_init", [3], NAN),
     AMOUNT.replace("{lines}", "[3]")),
    ("an amount one float below 0",
     _cohort_set("ann_amount_init", [3], math.nextafter(0.0, -1.0)),
     AMOUNT.replace("{lines}", "[3]")),
    # Point 11, the anchor at 16, whose red_mths is 12: its z 4 certified at policy month
    # 12, the first whose 감액 factor is 1, and its z 5 at 11, inside the 감액기간, read at
    # an amount of 0 in the edges test.
    ("an amount one float below the smaller annuity's rounding, certified at red_mths",
     lambda c: _cohort_set("ann_amount_init", _lines_of(11, [4]),
                           _held_below(AMOUNT_LOW_EDGE))(c),
     AMOUNT_LOW.replace("{lines}", str(_lines_of(11, [4])))),
    ("an amount of 1 won past the 감액, the anchor at 130's z 1",
     lambda c: _cohort_set("ann_amount_init", _lines_of(13, [1]), 1.0)(c),
     AMOUNT_LOW.replace("{lines}", str(_lines_of(13, [1])))),
    ("paid lives at a test month", lambda c: _cohort_set(
        "ann_paid_init", _lines_of(11, [12]), 1e-9)(c),
     BLANK_AT_TEST.replace("{lines}", str(_lines_of(11, [12])))),
    ("blank paid lives inside the guarantee", _cohort_set("ann_paid_init", [2], NAN),
     PAID_READ.replace("{lines}", "[2]")),
    ("paid lives below the live ones", _cohort_set("ann_paid_init", [3], 0.0),
     PAID_READ.replace("{lines}", "[3]")),
    ("paid lives one float below the live ones",
     lambda c: _cohort_set("ann_paid_init", [3],
                           _held_below(float(c.at[1, "ann_live_init"])))(c),
     PAID_READ.replace("{lines}", "[3]")),
    ("infinite paid lives", _cohort_set("ann_paid_init", [3], float("inf")),
     PAID_READ.replace("{lines}", "[3]")),
    ("the live lives past the care lives",
     lambda c: c.assign(ann_live_init=c["ann_live_init"].where(c.index != 0, 1.0)).assign(
         ann_paid_init=c["ann_paid_init"].where(c.index != 0, 1.0)),
     LIVE_SUM.replace("{points}", "[10]")),
    ("the live lives short of the care lives in a whole window",
     _cohort_set("ann_live_init", [3], 0.0), LIVE_SUM.replace("{points}", "[11]")),
    # Rules held in their order, each case breaking two and named by the first, one in each
    # stretch of the list (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*).
    ("a missing column and a fractional z (rules 1, 2)",
     _then(lambda c: c.drop(columns="ann_paid_init"), _cohort_set("z", [2], 1.5)),
     "{file} has no ann_paid_init column"),
    ("a fractional z and an unknown point (rules 2, 3)",
     _then(_cohort_set("z", [2], 1.5), _cohort_set("point_id", [3], 99)),
     "{file}: z must be a whole number; it is not on line [2]"),
    ("an unknown point and a z twice (rules 3, 4)",
     _then(_cohort_set("point_id", [2], 99), _cohort_set("z", [4], 1)),
     "{file}: point_id [99] on line [2] is no point of model_point_table_sec.csv"),
    ("a z twice and a z of 0 (rules 4, 5)",
     _then(_cohort_set("z", [4], 1), _cohort_set("z", [2], 0)),
     "{file}: each point_id and z must have one row; point_id 11 z 1 is on line [3, 4]"),
    ("a fractional z and a z twice (rules 2, 4)",
     _then(_cohort_set("z", [2], 1.5), _cohort_set("z", [4], 1)),
     "{file}: z must be a whole number; it is not on line [2]"),
    ("a z of 0 and blank live lives (rules 5, 6)",
     _then(_cohort_set("z", [2], 0), _cohort_set("ann_live_init", [3], NAN)),
     _z_range(2)),
    ("blank live lives and paid lives at a test month (rules 6, 7)",
     lambda c: _then(_cohort_set("ann_live_init", [3], NAN), _cohort_set(
         "ann_paid_init", _lines_of(11, [12]), 1e-9))(c),
     "{file}: ann_live_init must be a number, 0 or more; it is not on line [3]"),
    # Rule 6's two sides, the amount's range and its lower side past the 감액기간, and that
    # side before rule 7 (finding 1 of M13's review, its stretch held as finding 4 asks).
    ("an amount past the larger annuity and one below the smaller (rule 6's two sides)",
     lambda c: _then(_cohort_set("ann_amount_init", _lines_of(11, [4]), 1.0),
                     _cohort_set("ann_amount_init", _lines_of(11, [3]), 500000.5))(c),
     AMOUNT.replace("{lines}", str(_lines_of(11, [3])))),
    ("an amount below the smaller annuity and paid lives at a test month (rules 6, 7)",
     lambda c: _then(_cohort_set("ann_amount_init", _lines_of(11, [4]), 1.0), _cohort_set(
         "ann_paid_init", _lines_of(11, [12]), 1e-9))(c),
     AMOUNT_LOW.replace("{lines}", str(_lines_of(11, [4])))),
    ("paid lives below the live ones and the live sum past the care lives (rules 7, 8)",
     lambda c: _then(_cohort_set("ann_paid_init", [3], 0.0), _cohort_set(
         "ann_live_init", [2], 1.0), _cohort_set("ann_paid_init", [2], 1.0))(c),
     PAID_READ.replace("{lines}", "[3]")),
]


# Point labels as an extract would give them, no row's position plus one, so that a refusal
# naming a row by its position names another (JPLIB-SEC-PLAN.md §4, *Decided at the reviews
# of M10, M4 and Term's pool*): the committed points relabelled 128 down to 101.
EXTRACT_LABELS = tuple(range(128, 100, -1))


def _relabel(table):
    """``table``, the committed one or an edit of it, relabelled as an extract is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    return table.rename(index=relabel), relabel


def _relabelled(message):
    """``message`` with each committed label it names after ``point_id`` written as the
    extract's, :data:`EXTRACT_LABELS`, a label it does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


@pytest.fixture(scope="class")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED` and every cohorts file of
    :data:`COHORTS_MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file``, or ``Data.ann_cohorts_file``, at its own
    file, which clears the table, and reads it afresh.  Each table is edited by its
    committed labels and then relabelled as an extract is, :data:`EXTRACT_LABELS`, no row's
    position plus one, so that a refusal naming a row by its position names another
    (:func:`_relabelled`); the cohorts, each a file of the model point table's kind, keep the
    committed labels, read with the committed table.  Returns ``(model, {case:
    filename})``.
    """
    root = tmp_path_factory.mktemp("malformed")
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:03d}_sec.csv"
        table = edit(_committed())
        if table.index.name == "point_id":
            table = _relabel(table)[0]
        temp_inputs(root, model_path(SEC), model_points=table,
                    model_point_file=files[case])
    for number, (case, edit, _) in enumerate(COHORTS_MALFORMED):
        files[case] = f"cohorts_{number:03d}_sec.csv"
        temp_inputs(root, model_path(SEC), model_points=edit(_committed_cohorts()),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    try:
        yield model, files
    finally:
        model.close()


class TestMalformed:
    """T5's malformed tables and cohorts, on the one model the class's fixture reads."""

    @pytest.mark.parametrize("case, edit, message", MALFORMED,
                             ids=[c[0] for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                   edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each table is relabelled off its positions (:func:`malformed`), and each message
        names the rows at fault by the labels the file gives them.  The last cases hold the
        rules' order, each breaking two rules and named by the first.
        """
        model, files = malformed
        model.Data.ann_cohorts_file = COHORTS
        model.Data.model_point_file = files[case]
        _refused_exactly(model.Data.model_point_table,
                         _relabelled(message.format(file=files[case])))

    @pytest.mark.parametrize("case, edit, message", COHORTS_MALFORMED,
                             ids=[c[0] for c in COHORTS_MALFORMED])
    def test_malformed_cohorts_are_refused_naming_their_lines(self, malformed, case, edit,
                                                              message):
        """``Data.ann_cohorts()`` refuses the cohorts, naming the lines or the points.

        Each file is the committed cohorts with one fault, read with the committed table: a
        column missing; a key that is not whole or not below ``2**53``; a point the table
        lacks; a ``z`` held twice; a ``z`` outside 1 to its point's window, a cohort on a
        point not in force or without the annuity among them; live lives not a number 0 or
        more; an amount below 0 or past the point's larger annuity, one float past the
        rounding the grade blend may add among them (:data:`AMOUNT_EDGE`); paid lives present
        at a test month,
        blank where they are read, or below the live ones; and the live lives past the care
        lives, or short of them on a point whose window holds every cohort since its cover
        attached, the anchor at 16, whose care lives are its cohorts' alone.  The last cases
        hold the rules' order.
        """
        model, files = malformed
        model.Data.model_point_file = TABLE
        model.Data.ann_cohorts_file = files[case]
        _refused_exactly(model.Data.ann_cohorts, message.format(file=files[case]))


def _cohorts_sum_edge(label, count, z):
    """``(edge, past)``: the live lives of ``label``'s cohort ``z``, its count ``count``
    and its cohorts' lives scaled with it, at the largest value at which the cohorts sum to
    its care lives within ``state_sum_tol`` times the count, and at the first value past
    it, each a value the table holds, found float by float in ``Data``'s own arithmetic:
    the read-back lives summed by ``pandas``' ``groupby`` in the file's order, the care
    lives the count times the read-back share (finding 5 of M13's review)."""
    table = _committed()
    cohorts = _committed_cohorts()
    mine = cohorts[cohorts["point_id"] == label]
    factor = count / float(table.at[label, "policy_count"])
    lives = [_read_back(factor * v) for v in mine["ann_live_init"]]
    at = list(mine["z"]).index(z)
    care = count * _read_back(float(table.at[label, "pols_care_init"]))
    room = 1e-10 * max(count, 1.0)

    def held(v):
        each = pd.Series([*lives[:at], v, *lives[at + 1:]])
        return float(each.groupby(np.zeros(len(each))).sum().iloc[0])

    def holds(v):
        return held(v) - care <= room and abs(held(v) - care) <= room

    return _edge_of(holds, lives[at] + (care - held(lives[at])) + room, math.inf)


def test_the_cohorts_sum_is_held_within_a_tolerance_scaled_by_the_count(tmp_path):
    """The cohorts' live lives meet the care lives within ``state_sum_tol`` times
    ``max(policy_count, 1)``, a count's rounding (T5; §6.6).

    Both sides are counts, their rounding as large as the lives counted, so the anchor at
    16, whose window holds every cohort since cover attached, is read at ten million
    policies, its cohorts' lives scaled with its count, and its oldest cohort's lives moved
    to the largest value at which the cohorts sum to the care lives within the scaled
    tolerance, found float by float in ``Data``'s own arithmetic
    (:func:`_cohorts_sum_edge`): the table and the cohorts read.  Moved one float past it,
    they are refused, naming the point (finding 5 of M13's review).  An unscaled
    tolerance, 1e-10 lives, would refuse the first.  The paid lives move with the live
    ones, ``ann_paid_init`` at least ``ann_live_init``.
    """
    label = _label(_committed(), "derived", 1, 16)
    table = _committed()
    factor = 1e7 / float(table.at[label, "policy_count"])
    edge, past = _cohorts_sum_edge(label, 1e7, 13)
    assert past - edge < 1e-12 * 1e7
    for value, refused in ((edge, False), (past, True)):
        cohorts = _committed_cohorts()
        mine = cohorts["point_id"] == label
        oldest = mine & (cohorts["z"] == 13)
        live = cohorts["ann_live_init"].where(~mine, factor * cohorts["ann_live_init"])
        paid = cohorts["ann_paid_init"].where(~mine, factor * cohorts["ann_paid_init"])
        shift = value - float(live[oldest].iloc[0])
        cohorts = cohorts.assign(ann_live_init=live.where(~oldest, value),
                                 ann_paid_init=paid.where(~oldest, paid + shift))
        assert float(cohorts.loc[oldest, "ann_paid_init"].iloc[0]) > value
        model = _read_edited(tmp_path / str(refused), _set("policy_count", [label], 1e7),
                             cohorts=cohorts)
        try:
            assert len(model.Data.model_point_table()) == len(table)
            if refused:
                _refused_exactly(model.Data.ann_cohorts,
                                 LIVE_SUM.replace("{file}", COHORTS).replace(
                                     "{points}", f"[{label}]"))
            else:
                assert model.Data.ann_cohorts().at[(label, 13), "ann_live_init"] == value
        finally:
            _release_all(model)
            model.close()


def test_the_state_sum_tolerance_is_a_finite_reference(tmp_path):
    """``Data.state_sum_tol`` is refused unless a finite number (T5; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    It holds a point's three compartments to a sum of 1 and its cohorts' live lives to its
    care lives: at infinity no sum could fail either rule, and at NaN or minus infinity
    every sum would, each then named as off.  So each value not finite is refused by name,
    before the sums are compared, by the cell that reads it, and every point reads it alike.
    The tolerance is held at its edge as well: compartments at the largest healthy share at
    which they sum to 1 within it are read (the edges test), and one float past it refused
    (:data:`MALFORMED`), each found float by float in ``Data``'s arithmetic
    (:func:`_sum_edge`; finding 5 of M13's review).  Restored, the table and the cohorts
    read again.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("tolerance"))
    try:
        assert model.Data.state_sum_tol == 1e-10
        for value in (math.nan, math.inf, -math.inf):
            model.Data.state_sum_tol = value
            _refused_exactly(model.Data.model_point_table,
                             f"state_sum_tol must be a finite number, not {float(value)}")
            _refused_exactly(model.Data.ann_cohorts,
                             f"state_sum_tol must be a finite number, not {float(value)}")
        model.Data.state_sum_tol = 1e-10
        assert len(model.Data.ann_cohorts()) == len(_committed_cohorts())
    finally:
        _release_all(model)
        model.close()


# Each horizon the horizon test sets, as (horizon, what modelx does, the future points it
# refuses): None, the committed table read; or the refusal's kind, "later" the future points
# issued past it, "no future" every future point at 0, and "negative", "not finite" and "not
# whole" the horizon itself.  The committed future points are issued 13 months on, points
# 27 and 28.
HORIZONS = [(120, None, []), (13, None, []), (12, "later", [27, 28]),
            (0, "no future", [27, 28]), (-1, "negative", []), (12.0, "later", [27, 28]),
            (-1.0, "negative", []),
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

    The committed table's future points are issued 13 months on.  They read at the shipped
    120 months and at 13, and are refused at 12, by name.  At 0 the model takes no future new
    business, D4's fallback for a product that cannot support it, and the message says so.
    A negative horizon is itself refused, and so is one that is not a finite number, at NaN
    or plus infinity admitting any issue date and at minus infinity raising
    ``OverflowError`` from the message's ``int()``, as jplib's W1 probe found
    (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints it.  And one that
    is not a whole number of months is refused by name, printed as a float, before its sign
    is read: 12.5, which a compiled model would hold as 12, and -0.5, which it would hold as
    0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).  Setting the Reference clears
    the table, so each value is read afresh.
    """
    committed = _committed()
    assert [_label(committed, "future", p, -13) for p in (1, 9)] == [27, 28]
    model = mx.read_model(_sec_inputs(tmp_path, committed), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        for horizon, kind, points in HORIZONS:
            model.Data.future_horizon_mth = horizon
            if kind is None:
                assert len(model.Data.model_point_table()) == len(committed), horizon
                continue
            _refused_exactly(model.Data.model_point_table,
                             _horizon_refusal(horizon, kind, points))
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
                          timeout=900)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_frame_is_refused_by_proj_len(tmp_path):
    """A point whose frame has ended has none, and ``proj_len()`` refuses it by name; one at
    its 만기 instant is a frame of one row (KRLIB-SEC-PLAN.md §6.6, *Decided* 1).

    The anchor cell at its 만기 instant, policy month 600, the frame's last row, projects one
    row whose count matures with no cash flow, every check closing; moved on to
    ``duration_mth`` 601, the month after it, it is refused.  That is a rule of the product,
    not of the table: it needs the frame the point's own columns and the References give,
    read where the frame is defined, so the table reads, and the point is refused on its
    first projection, rather than projecting nothing.  A loop over the block would meet the
    point only when it reached it, after projecting the points before it, so ``run_sec.py
    --block``, run beside the table, asks every point for its frame first: it fails naming
    the point, and prints nothing but its header before.  The point's cohorts read as they
    are, its window still ``min(n_A - 1, duration_mth - W)``.
    """
    moved = _label(_committed(), "derived", 1, 600)
    model = _read_edited(tmp_path / "at", lambda t: t)
    try:
        p = _point(model, moved)
        df = p.result_cf()
        assert len(df) == 1 and p.pols_maturity(0) == p.pols_if(0) > 0.0
        assert (df.drop(columns=["pols_if", "pols_act", "pols_healthy", "pols_light",
                                 "pols_care"]) == 0.0).all().all()
        assert all(p.cells[c]() is True for c in CHECK_CELLS)
        del p
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 601))
    message = (f"point_id {moved}: duration_mth 601 is past the end of the frame, whose last "
               f"row, the 만기 instant, is policy month 600")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        assert len(model.Data.ann_cohorts()) == len(_committed_cohorts())
        _refused_exactly(_point(model, moved).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0
    assert done.stdout.decode(errors="replace").splitlines()[1:] == []
    assert message in done.stderr.decode(errors="replace")


# What the contract does not issue refused by proj_len() as a point past its frame is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an issue age as LTC_KR_S
# does, but whole, so each reads.  product-spec.md writes issue ages from 30 to 70 and terms
# to the 100세만기, and a 간병연금 cap of whole years to 120 months with a guarantee of whole
# years inside it (KRLIB-SEC-PLAN.md §6.6, *Decided* 2), and the compiled caches will be
# sized from them.  Each bound is refused here at the next value past it the contract's unit
# allows, a year of age or of months, the issue ages at 29 and 71, the term at 101, the cap
# at 132 and at 0, the guarantee at 72 over a cap of 60, and accepted at it: the issue ages
# and the 100세만기 on the committed twins 5 and 7, the cap of 120 on the committed points,
# and the cap's least, 12, and a guarantee at the cap, 12 and 60, in the edges test (finding
# 5 of M13's review).  And each bound, moved past a committed twin, refuses it, which at
# the shipped bound projects its frame: the Reference is what refuses it.  Point 5 is the
# youngest, issued at 30, to the 100세만기; point 7 the oldest, 70, its cap 60 months;
# point 1 the anchor at 40.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _term(point, age, bound):
    return (f"point_id {point}: the term age, {age}, is above term_age_max, {bound}: a "
            f"frame would outrun the contract's longest cover")


def _cap(point, cap, bound=120):
    return (f"point_id {point}: annuity_max_mths, {cap}, must be a whole number of years "
            f"from 12 months to instalments_max, {bound}")


def _guar(point, guar, cap):
    return (f"point_id {point}: annuity_guar_mths, {guar}, must be a whole number of years, "
            f"0 to annuity_max_mths, {cap}")


NOT_ISSUED = [
    ("an issue age of 29", _set("issue_age", [5], 29), {}, 5, _age_bounds(5, 29, 30, 70),
     None),
    ("an issue age of 71", _set("issue_age", [7], 71), {}, 7, _age_bounds(7, 71, 30, 70),
     None),
    ("an issue age below a bound raised to 31", None, {"issue_age_min": 31}, 5,
     _age_bounds(5, 30, 31, 70), 841),
    ("an issue age above a bound lowered to 69", None, {"issue_age_max": 69}, 7,
     _age_bounds(7, 70, 30, 69), 241),
    ("a term age of 101", _set("term_age", [5], 101), {}, 5, _term(5, 101, 100), None),
    ("a term past a bound lowered to 99", None, {"term_age_max": 99}, 5,
     _term(5, 100, 99), 841),
    ("a cap of 30 months", _set("annuity_max_mths", [1], 30), {}, 1, _cap(1, 30), None),
    ("a cap of 0", _set("annuity_max_mths", [1], 0), {}, 1, _cap(1, 0), None),
    ("a cap of 132", _set("annuity_max_mths", [1], 132), {}, 1, _cap(1, 132), None),
    ("a cap past a bound lowered to 108", None, {"instalments_max": 108}, 1,
     _cap(1, 120, 108), 601),
    ("a guarantee of 18", _set("annuity_guar_mths", [1], 18), {}, 1, _guar(1, 18, 120),
     None),
    ("a guarantee past the cap", _set("annuity_guar_mths", [7], 72), {}, 7,
     _guar(7, 72, 60), None),
    ("a negative guarantee", _set("annuity_guar_mths", [7], -12), {}, 7,
     _guar(7, -12, 60), None),
    # Each bound written as a float too, which a message prints as an int either way: a
    # refusal printing a bound as set would print 31.0 here, and 31 above.
    ("an issue age below a bound raised to 31, written as a float", None,
     {"issue_age_min": 31.0}, 5, _age_bounds(5, 30, 31, 70), 841),
    ("an issue age above a bound lowered to 69, written as a float", None,
     {"issue_age_max": 69.0}, 7, _age_bounds(7, 70, 30, 69), 241),
    ("a term past a bound lowered to 99, written as a float", None,
     {"term_age_max": 99.0}, 5, _term(5, 100, 99), 841),
    ("a cap past a bound lowered to 108, written as a float", None,
     {"instalments_max": 108.0}, 1, _cap(1, 120, 108), 601),
    ("a bound of half a year", None, {"issue_age_min": 30.5}, 1,
     "point_id 1: issue_age_min must be a whole number of years, not 30.5", 601),
]

# The refusals that need a stretch of the table: a term at or below the issue age is
# Data's, a column's rule, in MALFORMED.


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.6).

    ``LTC_KR_S`` enforces none of them: an issue age below 30 raises a bare ``KeyError`` in
    its mortality table and above 70 projects, a term past 100세만기 projects on a table
    clamped at 120, a cap of 30 months pays its last part-year on a test it never counts, a
    cap of 0 empties its loops, a second switch beside ``annuity_on``, and a guarantee of 18
    pays months 18 to 23 on the test at 12, which two counts a cohort cannot carry
    (KRLIB-SEC-PLAN.md §6.6, *S's own defects met*, 6; *Decided* 2).  The compiled model's
    caches will be sized from the contract.  So the frame refuses such a point, naming it,
    as it refuses a point past its frame, and every report with it (:data:`NOT_ISSUED`):
    each value just past a bound, and each bound moved past a committed twin, which projects
    at the shipped bound, on a model read afresh.  A bound off by one, or a refusal lost,
    lets a point through.  The table reads either way.  Each message is asserted whole, so
    that a bound printed as set, ``31.0`` where the message ends ``31``, fails, as a
    substring would not (JPLIB-SEC-PLAN.md §4).  Every Reference is set on a model just
    read, before its projection computes anything (K7).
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
            assert _point(shipped, point).proj_len() == frame
        finally:
            _release_all(shipped)
            shipped.close()


def test_a_mortality_table_short_of_the_contract_s_ages_is_refused(tmp_path):
    """The mortality table is held to every age of the contract, 30 to 100 for each sex.

    ``LTC_KR_S`` reads the rate at ``min(age, 120)``, so a table cut at 90 raises a bare
    ``KeyError`` at 91 on a point to the 100세만기, and one starting at 35 raises at 34 on a
    point issued below it.  This model's ``Data`` checks the table's ages, each sex from the
    first to the last, and ``proj_len()`` refuses, on every point whatever its ages, a table
    that does not hold every age from ``issue_age_min`` to ``term_age_max``, naming both
    ends, a year short at either end among them, cut at 99 and from 31, the bound held one
    past its edge (finding 5 of M13's review); ``mort_rate_at_age``'s own refusal of an age
    below the table, asked directly, names the point and the age.
    """
    def cut(low, high):
        return lambda m: m[(m["age"] >= low) & (m["age"] <= high)]

    for low, high in ((30, 90), (35, 120), (30, 99), (31, 120)):
        model = _read_edited(tmp_path / f"m{low}_{high}", lambda t: t,
                             {MORT: cut(low, high)})
        try:
            for point in (1, 7, 16):
                _refused_exactly(
                    _point(model, point).result_cf,
                    f"point_id {point}: mort_table.csv holds ages {low} to {high}, where a "
                    f"frame of the contract reads every age from issue_age_min, 30, to "
                    f"term_age_max, 100")
            if low > 30:
                _refused_exactly(
                    lambda: _point(model, 5).mort_rate_at_age(30),
                    "point_id 5: mort_table.csv has no rate at age 30")
        finally:
            _release_all(model)
            model.close()


def _without(point, zs):
    """The committed cohorts without ``point``'s ``zs``, and an edit of the table that holds
    the point's care lives at the cohorts' sum left, so that ``Data`` reads both: ``(table
    edit, cohorts)``.  The lives dropped go to the healthy share."""
    cohorts = _committed_cohorts()
    gone = (cohorts["point_id"] == point) & cohorts["z"].isin(zs)
    kept = cohorts[~gone].reset_index(drop=True)
    table = _committed()
    count = float(table.at[point, "policy_count"])
    moved = float(cohorts.loc[gone, "ann_live_init"].sum()) / count
    care = float(table.at[point, "pols_care_init"]) - moved
    healthy = float(table.at[point, "pols_healthy_init"]) + moved
    return (_then(_set("pols_care_init", [point], care),
                  _set("pols_healthy_init", [point], healthy)), kept)


def test_cohorts_that_do_not_hold_their_point_s_window_are_refused_by_proj_len(tmp_path):
    """A point in force with the annuity must hold each ``z`` of its window once, 1 to
    ``min(n_A - 1, duration_mth - W)``, and ``proj_len()`` refuses one that does not, naming
    it (D8, R7).

    ``Data`` refuses a ``z`` outside that range or held twice (:data:`COHORTS_MALFORMED`),
    so the count of the cohorts a point holds is the one thing left to hold: the anchor at
    16 without its z 13, the oldest, or its z 5, one inside the range, and the anchor at 4
    without its one cohort, each cohort's lives moved out of the care share so that the
    cohorts' sum still meets it (:func:`_without`).  Each reads, and the frame refuses it,
    by the whole message.  The cohort the accessor reads, ``ann_live_init(z)``, asks
    ``proj_len()`` first, so a reader's own refusal is held by asking the reader
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).
    """
    at_16 = _label(_committed(), "derived", 1, 16)
    at_4 = _label(_committed(), "derived", 1, 4)
    cases = ((at_16, (13,), 12, 13), (at_16, (5,), 12, 13), (at_4, (1,), 0, 1))
    for number, (point, zs, held, most) in enumerate(cases):
        edit, cohorts = _without(point, zs)
        model = _read_edited(tmp_path / str(number), edit, cohorts=cohorts)
        message = (f"point_id {point}: ann_cohorts_sec.csv holds {held} cohorts, where the "
                   f"point holds one for each z from 1 to {most}: min(annuity_max_mths - 1, "
                   f"duration_mth - wait_mths) on a point in force with the annuity, and "
                   f"none on any other")
        try:
            assert len(model.Data.ann_cohorts()) == len(cohorts)
            _refused_exactly(_point(model, point).result_cf, message)
            for cell in COHORT_COLUMNS:
                _refused_exactly(lambda: _point(model, point).cells[cell](1), message)
        finally:
            _release_all(model)
            model.close()


def _ledger_above_the_sum():
    """The rider's g6 point at 16 and its ledger at the edge of the nesting rule and one
    float past it, at the shipped ``roll_fwd_tol``, 1e-12: ``(label, healthy, held, edge,
    past)``.

    The point's healthy share is moved 1e-11 down first, inside the sum's tolerance, so that
    the edge lies below 1, where ``Data`` holds the share; and the sum and the edge are
    taken in the values ``Data`` reads back from the table's text (:func:`_read_back`), the
    ledger at the float nearest each side of the edge that the text holds.
    """
    at_16 = _label(_committed(), "derived", 5, 16)
    table = _committed()
    healthy = float(table.at[at_16, "pols_healthy_init"]) - 1e-11
    held = ((_read_back(healthy) + _read_back(float(table.at[at_16, "pols_light_init"])))
            + _read_back(float(table.at[at_16, "pols_care_init"])))
    edge = held + 1e-12 / 2.0
    while not edge - held <= 1e-12 / 2.0:
        edge = math.nextafter(edge, 0.0)
    while math.nextafter(edge, 2.0) - held <= 1e-12 / 2.0:
        edge = math.nextafter(edge, 2.0)
    past = math.nextafter(edge, 2.0)
    while _read_back(edge) != edge:
        edge = math.nextafter(edge, 0.0)
    while _read_back(past) != past:
        past = math.nextafter(past, 2.0)
    assert past < 1.0 and edge - held <= 1e-12 / 2.0 < past - held
    return at_16, healthy, held, edge, past


def _nesting_refusal(value, held, tol):
    """The nesting rule's refusal of a ledger ``value`` above the compartments' sum
    ``held`` at ``roll_fwd_tol`` ``tol``, as written after the point's label."""
    return (f"pols_dem_init, {value!r}, is above the three compartments' sum, {held!r}, by "
            f"more than half roll_fwd_tol, {float(tol)}, where check_nesting would fail")


def test_the_rider_s_ledger_past_its_bounds_is_refused_by_proj_len(tmp_path):
    """The rider's ledger is 0 until a diagnosis can reach it, and never above the count it
    nests in by more than half ``check_nesting``'s tolerance (§6.6; JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M11*).

    ``LTC_KR_S``'s first diagnoses are the rider's first month past ``dementia_wait_mths``,
    15, in the ledger from the month after: the rider's g6 point at 16 restated at 15, its
    cohort certified first, z 13, moved back to the healthy share so that its cohorts hold
    its window (:func:`_without`), and its ledger kept, is refused, and at 16 it reads.  The
    refusal prints the wait as its whole months, an int, from the shipped float, 15.0, so
    that one printing it as set fails here, and the compiled refusal test compares it at the
    int 16 (:data:`ORDER`; M14's review, finding 2).  And its ``min`` holds the ledger at
    the count: S never brings it above the three compartments' sum, so a ledger above it by
    more than ``roll_fwd_tol / 2`` is refused, its edge found float by float in the rule's
    own arithmetic, the other half of the tolerance bounding the rounding the frame adds,
    and at the edge the point projects with ``check_nesting`` closing in every month
    (:func:`_ledger_above_the_sum`).  At ``roll_fwd_tol`` the int 0, which its domain
    admits, the ledger past that edge is refused, the message printing the tolerance as the
    float a compiled model holds, ``0.0``, so that a refusal printing it as set fails here;
    the compiled refusal test compares the same case.  Each message is asserted whole.
    """
    at_16 = _label(_committed(), "derived", 5, 16)
    edit, cohorts = _without(at_16, (13,))
    model = _read_edited(tmp_path / "wait", _then(edit, _set("duration_mth", [at_16], 15)),
                         cohorts=cohorts)
    try:
        dem = float(_committed().at[at_16, "pols_dem_init"])
        assert dem > 0.0
        _refused_exactly(_point(model, at_16).result_cf,
                         f"point_id {at_16}: pols_dem_init, {dem!r}, must be 0 at a "
                         f"duration_mth of dementia_wait_mths, 15, or less: no diagnosis "
                         f"has reached the rider's ledger")
    finally:
        _release_all(model)
        model.close()
    _, healthy, held, edge, past = _ledger_above_the_sum()
    for value, tol, refused in ((edge, None, False), (past, None, True), (past, 0, True)):
        model = _read_edited(tmp_path / f"bound_{refused}_{tol}",
                             _then(_set("pols_healthy_init", [at_16], healthy),
                                   _set("pols_dem_init", [at_16], value)))
        try:
            if tol is not None:
                model.Projection.roll_fwd_tol = tol
            p = _point(model, at_16)
            if refused:
                _refused_exactly(p.result_cf, f"point_id {at_16}: " + _nesting_refusal(
                    value, held, 1e-12 if tol is None else tol))
            else:
                assert p.check_nesting() is True
            del p
        finally:
            _release_all(model)
            model.close()


# Each Reference the frame holds to a domain, at the edges of it, as (case, the Reference,
# its value, what the model does, and the refusal after the point's label, or None):
# "accepted", every point projected and the twin of S's oldest point S's in every cell;
# "refused", proj_len() refusing the Reference on every point.  LTC_KR_S takes each without
# a word: a negative mortality multiple, which adds lives, a negative progression cap, a
# share past 1 or below 0, which takes an entry rate or the 감액 factor out of its range, a
# wait or an age that is not whole, at which a lookup raises a bare KeyError, and a term
# bound past the table's clamp (KRLIB-SEC-PLAN.md §6.6, *S's own defects met*).  A value
# written as an int, which a compiled model will hold as a float, is refused in the same
# words.  NaN and the infinities are refused on every point (NONFINITE_DOMAINS).  Every
# point reads each, by proj_len(), which refuses on every point a value any point would.
def _from_0(ref, value):
    return f"{ref} must be a finite number, 0 or more, not {float(value)}"


def _share(ref, value):
    return f"{ref} must be a number from 0 to 1, not {float(value)}"


def _zero_or_more(ref):
    return [(f"{ref} at {case}", ref, value, outcome,
             None if outcome == "accepted" else _from_0(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 0", 0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the int -1", -1, "refused"))]


def _zero_to_one(ref):
    return [(f"{ref} at {case}", ref, value, outcome,
             None if outcome == "accepted" else _share(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 1", 1, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the float past 1", math.nextafter(1.0, 2.0), "refused"),
                ("the int 2", 2, "refused"))]


DOMAINS = [
    *_zero_or_more("care_mort_mult"), *_zero_or_more("light_mort_mult"),
    *_zero_or_more("dem_mort_mult"), *_zero_or_more("prog_rate_cap"),
    *_zero_to_one("direct_entry_share"), *_zero_to_one("disease_share"),
    *_zero_to_one("red_fraction"),
    *[(f"dementia_wait_mths at {case}", "dementia_wait_mths", value, outcome,
       None if outcome == "accepted"
       else f"dementia_wait_mths must be a whole number of months, 0 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("0", 0, "accepted"), ("14.5", 14.5, "refused"),
                                   ("the int -1", -1, "refused"))],
    *[(f"sub65_age at {case}", "sub65_age", value, outcome,
       None if outcome == "accepted"
       else f"sub65_age must be a whole number of years, at most term_age_max, 100, not "
            f"{float(value)}")
      for case, value, outcome in (("100, term_age_max", 100, "accepted"),
                                   ("64.5", 64.5, "refused"),
                                   ("101", 101, "refused"))],
    *[(f"term_age_max at {case}", "term_age_max", value, outcome,
       None if outcome == "accepted"
       else f"term_age_max must be at most 120, the age mort_rate_at_age clamps to, not "
            f"{int(value)}")
      for case, value, outcome in (("120", 120, "accepted"), ("121", 121, "refused"),
                                   ("121.0, written as a float", 121.0, "refused"))],
]

# The twin of S's point every case compares with S at an accepted value: the oldest point,
# the shortest frame.
DOMAIN_TWIN = 7

# The accepted cases whose twin the default run compares with S, one: a twin's comparison
# costs most, and the frame's acceptance, asked of every point, costs little.  The full grid
# compares every accepted case's twin (KR6).
DOMAINS_COMPARED = frozenset({"care_mort_mult at 0"})


@pytest.mark.parametrize("case, ref, value, outcome, message", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, outcome, message):
    """A Reference outside its domain is refused on every point, and inside it every point
    projects (§6.6, T5).

    This model keeps S's formulas, and its frame refuses such a value on every point, naming
    the point and the Reference, the message whole; the float next outside an edge is
    refused, and so is a value written as an int, which the message prints as the float a
    compiled model holds (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*); NaN and
    the infinities are refused on every point (:data:`NONFINITE_DOMAINS`).  Inside it the
    frame refuses no point, and the twin of S's oldest point is S's in every cell.  The
    value is set in both models as each is read, before either computes anything, the form
    that runs compiled unchanged (K7).  Every case runs by default; the twin's comparison
    with S runs by default on :data:`DOMAINS_COMPARED`, and on every accepted case with the
    full grid.
    """
    sec = mx.read_model(model_path(SEC), name=_name("domain"))
    s = mx.read_model(model_path(TWIN), name=_name("domain_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        for label in table.index:
            if outcome == "refused":
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: {message}")
            else:
                assert _point(sec, label).proj_len() > 0, label
            _release(sec, _key(sec, label))
        if outcome == "accepted" and (SEC_FULL or case in DOMAINS_COMPARED):
            s_proj = _point(s, DOMAIN_TWIN)
            _sweep_s(s_proj)
            twin = _label(table, "twin", DOMAIN_TWIN, 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
            del s_proj
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


# proj_len()'s refusals in the order it makes them, each as (case, the References that break
# it, the point it is asked of, the message after the point's label).  A pair of consecutive
# refusals broken together must give the first's message, so that the order the docstring
# states is the order the frame keeps (§6.4's review: proj_len()'s order of refusals held by
# no test).  The References each refusal reads are disjoint from its neighbour's, but
# term_age_max's two and sub65_age's, which reads it.  The rider's ledger at its wait is
# asked of the rider's g6 point at 16, and the rest of the anchor.
_RIDER = _label(_committed(), "derived", 5, 16)
ORDER = [
    ("issue_age_min not whole", {"issue_age_min": 30.5}, 1,
     "issue_age_min must be a whole number of years, not 30.5"),
    ("issue_age_max not whole", {"issue_age_max": 69.5}, 1,
     "issue_age_max must be a whole number of years, not 69.5"),
    ("term_age_max not whole", {"term_age_max": 99.5}, 1,
     "term_age_max must be a whole number of years, not 99.5"),
    ("instalments_max not whole", {"instalments_max": 119.5}, 1,
     "instalments_max must be a whole number of months, not 119.5"),
    ("term_age_max past 120", {"term_age_max": 121}, 1,
     "term_age_max must be at most 120, the age mort_rate_at_age clamps to, not 121"),
    ("sub65_age not whole", {"sub65_age": 64.5}, 1,
     "sub65_age must be a whole number of years, at most term_age_max, 100, not 64.5"),
    ("dementia_wait_mths not whole", {"dementia_wait_mths": 14.5}, 1,
     "dementia_wait_mths must be a whole number of months, 0 or more, not 14.5"),
    ("roll_fwd_tol not finite", {"roll_fwd_tol": math.nan}, 1,
     "roll_fwd_tol must be a finite number, not nan"),
    ("val_tol not finite", {"val_tol": math.inf}, 1,
     "val_tol must be a finite number, not inf"),
    *[(f"{ref} below 0", {ref: -1.0}, 1, _from_0(ref, -1.0))
      for ref in ("care_mort_mult", "light_mort_mult", "dem_mort_mult", "prog_rate_cap")],
    *[(f"{ref} past 1", {ref: 1.5}, 1, _share(ref, 1.5))
      for ref in ("direct_entry_share", "disease_share", "red_fraction")],
    ("the issue age above its bound", {"issue_age_max": 39}, 1,
     "the issue age, 40, is outside issue_age_min to issue_age_max, 30 to 39"),
    ("the term above its bound", {"term_age_max": 89}, 1,
     "the term age, 90, is above term_age_max, 89: a frame would outrun the contract's "
     "longest cover"),
    ("the cap above its bound", {"instalments_max": 108}, 1,
     "annuity_max_mths, 120, must be a whole number of years from 12 months to "
     "instalments_max, 108"),
    ("the rider's ledger inside its wait", {"dementia_wait_mths": 16}, _RIDER,
     f"pols_dem_init, {float(_committed().at[_RIDER, 'pols_dem_init'])!r}, must be 0 at a "
     f"duration_mth of dementia_wait_mths, 16, or less: no diagnosis has reached the "
     f"rider's ledger"),
]

# The pairs of consecutive refusals that can be broken together: not those reading the same
# References, nor sub65_age beside term_age_max, which it is bounded by; and each pair on one
# point, the first refusal's.
ORDER_PAIRS = [(a, b) for a, b in zip(ORDER, ORDER[1:])
               if not set(a[1]) & set(b[1]) and (a[2] == b[2] or b[2] == 1 or a[2] == 1)
               and not ({"sub65_age", "term_age_max"} <= set(a[1]) | set(b[1]))]


@pytest.mark.parametrize("first, second", ORDER_PAIRS,
                         ids=[f"{a[0]} before {b[0]}" for a, b in ORDER_PAIRS])
def test_proj_len_refuses_in_the_order_it_states(first, second):
    """``proj_len()``'s refusals come in the order its docstring states, each pair of
    consecutive ones broken together giving the first's message, whole (§6.4's review).

    A refusal moved later would let the one after it speak first: so each pair of
    :data:`ORDER`'s neighbours is broken at once, on the point that reads the first, and its
    message is the first's.  The References are set on a model read for the test, and
    restored after it.
    """
    case, refs, point, message = first
    model = mx.read_model(model_path(SEC), name=_name("order"))
    try:
        for ref, value in {**second[1], **refs}.items():
            setattr(model.Projection, ref, value)
        label = point if point != 1 or second[2] == 1 else second[2]
        _refused_exactly(_point(model, label).result_cf, f"point_id {label}: {message}")
    finally:
        _release_all(model)
        model.close()


# Tables on which a formula of LTC_KR_S's would raise without a name or an entry rate leave
# its range, which proj_len() refuses on the points that read them (finding 2 of M13's
# review), as edits of the shipped tables: the male prevalence logistic with a slope of 40
# about 50, its exponent at 30 past what exp() takes; the male incidence at 60 all but 0,
# the sub-65 gradient so steep a fall that the carry-down's exponent at 30 passes it; the
# dementia logistic with a slope of 40 about 90, past it at 65; a prevalence at a ceiling of
# 1 with a slope of 3 about 70, and the dementia's with both factors and the ceiling 1, each
# rounding to 1 by 83; a male prevalence just short of 1 with a slope of 15.7 about 75, the
# month's entry rate from health past 1 at 82, the exponent at 30 inside the bound; and the
# dementia's at 0.999999 with a slope of 30 about 85, its month's rate past 1 at 85.  The
# female sets the same where a rider point with a light state reads them, point 8.
def _prevalence(sex, **values):
    def edit(t):
        cells = t["value"].astype(object)
        for name, value in values.items():
            cells = cells.where(~((t["sex"] == sex) & (t["param"] == name)), value)
        return t.assign(value=cells)
    return edit


def _dementia(**values):
    def edit(t):
        cells = t["value"].astype(object)
        for name, value in values.items():
            cells = cells.where(~(t["param"] == name), value)
        return t.assign(value=cells)
    return edit


def _carry_down(sex):
    def edit(t):
        at = (t["sex"] == sex) & (t["age"] == 60)
        return t.assign(rate_g1=t["rate_g1"].astype(object).where(~at, 1e-300),
                        rate_g2=t["rate_g2"].astype(object).where(~at, 0.0))
    return edit


def _cut(low, high):
    return lambda m: m[(m["age"] >= low) & (m["age"] <= high)]


EXP_MAX = 709.782712893384
OVERFLOW = {"M": _prevalence("M", prev_beta=40.0, prev_x_mid=50.0),
            "F": _prevalence("F", prev_beta=40.0, prev_x_mid=50.0)}
ROUND_TO_1 = {s: _prevalence(s, prev_ceil=1.0, prev_beta=3.0, prev_x_mid=70.0)
              for s in ("M", "F")}
PAST_1 = {s: _prevalence(s, prev_ceil=0.9999, prev_beta=15.7, prev_x_mid=75.0)
          for s in ("M", "F")}
DEM_OVERFLOW = _dementia(dem_beta=40.0, dem_x_mid=90.0)
DEM_ROUND_TO_1 = _dementia(dem_ceil=1.0, dem_factor_m=1.0, dem_factor_f=1.0, dem_beta=3.0,
                           dem_x_mid=70.0)
DEM_PAST_1 = _dementia(dem_ceil=0.999999, dem_factor_m=1.0, dem_factor_f=1.0,
                       dem_beta=30.0, dem_x_mid=85.0)


# Each exponent as the refusal names it.
EXPONENTS = {PREV: "-prev_beta (x - prev_x_mid)", DEM: "-dem_beta (x - dem_x_mid)",
             INC: "-sub65_gradient() (sub65_age - x)"}


def _overflows(point, file, what, age, arg):
    return (f"point_id {point}: {file}'s {what} overflows at age {age}: its exponent, "
            f"{EXPONENTS[file]}, is {arg!r}, past 709.782712893384, the largest exp() "
            f"takes")


def _rounds(point, file, age):
    reader = ("the entry rates divide" if file == PREV else "the dementia rate divides")
    return (f"point_id {point}: {file}'s prevalence rounds to 1 at age {age}, where "
            f"{reader} by 1 less it")


def _entry_past(point, value, age):
    return (f"point_id {point}: the month's entry rate from health, (inc_rate_direct_at + "
            f"inc_rate_light_at) / 12, is {value!r} at age {age}, past 1")


def _dementia_past(point, value, age):
    return (f"point_id {point}: the month's dementia rate, dem_inc_rate_at / 12, is "
            f"{value!r} at age {age}, past 1")


RATE_TABLES = [
    ("the prevalence logistic overflowing", {PREV: OVERFLOW["M"]}, 1, 2,
     _overflows(1, PREV, "logistic", 30, 800.0)),
    ("the carry-down below sub65_age overflowing", {INC: _carry_down("M")}, 1, 2,
     _overflows(1, INC, "carry-down below sub65_age", 30, 1191.3801527892924)),
    ("the dementia logistic overflowing", {DEM: DEM_OVERFLOW}, 5, 1,
     _overflows(5, DEM, "logistic", 65, 1000.0)),
    ("the prevalence rounding to 1", {PREV: ROUND_TO_1["M"]}, 1, 2, _rounds(1, PREV, 83)),
    ("the dementia prevalence rounding to 1", {DEM: DEM_ROUND_TO_1}, 5, 1,
     _rounds(5, DEM, 83)),
    ("the month's entry rate from health past 1", {PREV: PAST_1["M"]}, 1, 2,
     _entry_past(1, 1.7420366720909184, 82)),
    ("the month's dementia rate past 1", {DEM: DEM_PAST_1}, 5, 1,
     _dementia_past(5, 1.253304096899111, 85)),
]


@pytest.mark.parametrize("case, edits, point, other, message", RATE_TABLES,
                         ids=[c[0] for c in RATE_TABLES])
def test_a_table_whose_entry_rates_leave_their_range_is_refused_by_proj_len(
        tmp_path, case, edits, point, other, message):
    """``proj_len()`` refuses, by name, a prevalence, incidence or dementia table on which
    a formula of ``LTC_KR_S``'s would raise without a name, or an entry rate leave its range
    without a word, at a whole age of the contract (finding 2 of M13's review, its option
    (a)).

    ``LTC_KR_S`` met each of :data:`RATE_TABLES` with a bare ``OverflowError`` or
    ``ZeroDivisionError``, or with a healthy share below 0 and ``check_nesting`` alone
    failing: a logistic whose exponent passes 709.782712893384, the largest ``math.exp``
    takes, the carry-down below ``sub65_age`` the same, a prevalence rounding to 1 where the
    entry rates divide by ``1 - P``, and a month's entry rate past 1.  ``Data`` holds each
    table's ceilings and ranges, and accepts each of these; the frame, which holds the
    contract's ages, refuses it on the point that reads it, the message whole, and a point
    that reads it not, of the other sex or without the rider, projects.
    """
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        _refused_exactly(_point(model, point).result_cf, message)
        assert _point(model, other).proj_len() > 0
    finally:
        _release_all(model)
        model.close()


# proj_len()'s refusals from the cap on, each row breaking the two refusals either side of a
# boundary and named by the earlier, on a model read for it (finding 3 of M13's review;
# JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*), as (case, the table's edit, the
# other files' edits, the References, the cohorts, the point, the message): the cap before
# the guarantee; the guarantee, and the issue age, before the mortality table; the table
# before the logistics; each of finding 2's refusals before the next; the dementia rate
# before the frame; the table before the frame; the frame before the cohorts; the cohorts
# before the rider's ledger inside its wait; and the ledger inside its wait before the
# ledger above the compartments.
_RIDER_AT_15, _RIDER_COHORTS = _without(18, (13,))
_RIDER_SHORT, _RIDER_SHORT_COHORTS = _without(18, (13, 5))
PAST_THE_CAP = [
    ("the cap, then the guarantee",
     _then(_set("annuity_max_mths", [1], 30), _set("annuity_guar_mths", [1], 18)), {}, {},
     None, 1, _cap(1, 30)),
    ("the guarantee, then the mortality table", _set("annuity_guar_mths", [1], 18),
     {MORT: _cut(30, 99)}, {}, None, 1, _guar(1, 18, 120)),
    ("the issue age, then the mortality table", None, {MORT: _cut(30, 90)},
     {"issue_age_max": 39}, None, 1, _age_bounds(1, 40, 30, 39)),
    ("the mortality table, then the prevalence logistic", None,
     {MORT: _cut(30, 90), PREV: OVERFLOW["M"]}, {}, None, 1,
     "point_id 1: mort_table.csv holds ages 30 to 90, where a frame of the contract reads "
     "every age from issue_age_min, 30, to term_age_max, 100"),
    ("the prevalence logistic, then the carry-down", None,
     {PREV: OVERFLOW["M"], INC: _carry_down("M")}, {}, None, 1,
     _overflows(1, PREV, "logistic", 30, 800.0)),
    ("the carry-down, then the dementia logistic", None,
     {INC: _carry_down("F"), DEM: DEM_OVERFLOW}, {}, None, 8,
     _overflows(8, INC, "carry-down below sub65_age", 30, 1189.6381536975348)),
    ("the dementia logistic, then the prevalence rounding to 1", None,
     {DEM: DEM_OVERFLOW, PREV: ROUND_TO_1["F"]}, {}, None, 8,
     _overflows(8, DEM, "logistic", 65, 1000.0)),
    ("the prevalence rounding to 1, then the dementia's", None,
     {PREV: ROUND_TO_1["F"], DEM: DEM_ROUND_TO_1}, {}, None, 8, _rounds(8, PREV, 83)),
    ("the dementia's rounding to 1, then the entry rate from health", None,
     {DEM: DEM_ROUND_TO_1, PREV: PAST_1["F"]}, {}, None, 8, _rounds(8, DEM, 83)),
    ("the entry rate from health, then the dementia rate", None,
     {PREV: PAST_1["F"], DEM: DEM_PAST_1}, {}, None, 8,
     _entry_past(8, 1.084180200423426, 81)),
    ("the dementia rate, then the frame", _set("duration_mth", [23], 481),
     {DEM: DEM_PAST_1}, {}, None, 23, _dementia_past(23, 1.2522111657502513, 85)),
    ("the mortality table, then the frame", _set("duration_mth", [16], 601),
     {MORT: _cut(30, 90)}, {}, None, 16,
     "point_id 16: mort_table.csv holds ages 30 to 90, where a frame of the contract reads "
     "every age from issue_age_min, 30, to term_age_max, 100"),
    ("the frame, then the cohorts", _set("duration_mth", [16], 601), {}, {},
     lambda c: c[~((c["point_id"] == 16) & (c["z"] == 50))], 16,
     "point_id 16: duration_mth 601 is past the end of the frame, whose last row, the 만기 "
     "instant, is policy month 600"),
    ("the cohorts, then the rider's ledger inside its wait",
     _then(_RIDER_SHORT, _set("duration_mth", [18], 15)), {}, {},
     lambda c: _RIDER_SHORT_COHORTS, 18,
     "point_id 18: ann_cohorts_sec.csv holds 11 cohorts, where the point holds one for "
     "each z from 1 to 12: min(annuity_max_mths - 1, duration_mth - wait_mths) on a point "
     "in force with the annuity, and none on any other"),
    ("the rider's ledger inside its wait, then above the compartments",
     lambda t: _then(_RIDER_AT_15, _set("duration_mth", [18], 15),
                     _set("pols_healthy_init", [18],
                          float(_RIDER_AT_15(t).at[18, "pols_healthy_init"]) - 1e-11),
                     _set("pols_dem_init", [18], 1.0))(t), {}, {},
     lambda c: _RIDER_COHORTS, 18,
     "point_id 18: pols_dem_init, 1.0, must be 0 at a duration_mth of dementia_wait_mths, "
     "15, or less: no diagnosis has reached the rider's ledger"),
]


@pytest.mark.parametrize("case, edit, edits, refs, cohorts, point, message", PAST_THE_CAP,
                         ids=[c[0] for c in PAST_THE_CAP])
def test_proj_len_refuses_past_the_cap_in_the_order_it_states(
        tmp_path, case, edit, edits, refs, cohorts, point, message):
    """``proj_len()``'s refusals from the 간병연금's cap on come in the order its docstring
    states, each pair either side of a boundary broken together and named by the earlier,
    the message whole (finding 3 of M13's review; JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M11*: "a refusal decided first is held first, each case setting a later
    refusal's input at fault too").

    :data:`ORDER` holds the References' domains and the contract's bounds as far as the
    cap with References alone; past it each refusal reads a column, a table or the
    cohorts, so each row of :data:`PAST_THE_CAP` is read from a copy of its own, its
    References set on the model just read.  The rider's two rows restate its g6 point at
    15, inside its wait, its cohorts held to the window of 12 with their lives moved to the
    healthy share (:func:`_without`).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), edits=edits,
                         cohorts=None if cohorts is None else cohorts(_committed_cohorts()))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


def _float_edge(holds, start, far):
    """``(edge, past)``: the last float from ``start`` toward ``far`` at which ``holds`` is
    true, and the next, the first at which it is not, found by bisection down to adjacent
    floats in the rule's own arithmetic; ``holds`` true at ``start``, false at ``far`` and
    monotone between."""
    lo, hi = start, far
    assert holds(lo) and not holds(hi)
    while math.nextafter(lo, hi) != hi:
        mid = lo + (hi - lo) / 2.0
        if mid in (lo, hi):
            mid = math.nextafter(lo, hi)
        lo, hi = (mid, hi) if holds(mid) else (lo, mid)
    return lo, hi


def _with_formula(model, cell, at, value):
    """Give ``cell`` of ``model``'s ``Projection`` its own formula but ``value`` at the
    age ``at``, on a model read for the test."""
    cells = model.Projection.cells[cell]
    lines = cells.formula.source.splitlines()
    cells.formula = "\n".join([lines[0], f"    if x == {at!r}:",
                               f"        return {value!r}", *lines[1:]])


def test_each_rate_refusal_is_held_at_its_edge(tmp_path):
    """Each of finding 2's refusals is held at its edge and one float past it, in the
    cells' own arithmetic (finding 5 of M13's review; JPLIB-SEC-PLAN.md §4, *Settled by
    Medical's E step*).

    The logistics' exponents at 709.782712893384, the largest ``math.exp`` takes: the male
    prevalence's with a slope of that much about 31, at 30, read, the anchor projecting,
    and refused at the float past; the dementia's about 66, at 65, past its refusal, the
    rider's month's rate refusing next, and refused at the float past; the carry-down's,
    its gradient set on a model read for the test (``sub65_gradient`` its own formula but
    the edge's value, which no table writes), at 30, past it, the month's entry rate
    refusing next, and refused at the float past.  The prevalence's rounding to 1: the
    largest slope about 70 at a ceiling of 1 at which ``1 - P(100)`` is above 0, past it,
    the entry rate refusing next, and the float past refused; the dementia's the same, the
    rider's point projecting.  And the two months' rates at 1: ``inc_rate_light_at`` at 70
    and ``dem_inc_rate_at`` at 85 given the largest value at which the month's rate is at
    most 1, read, and the float past, refused.  Each table value is one a table holds
    (:func:`_read_back`).
    """
    def logistic(beta, mid, x):
        return 1.0 / (1.0 + math.exp(-beta * (x - mid)))

    beta_edge, beta_past = _float_edge(lambda b: 1.0 - logistic(b, 70.0, 100.0) > 0.0, 1.0,
                                       3.0)
    for value in (EXP_MAX, math.nextafter(EXP_MAX, math.inf), beta_edge, beta_past):
        assert _read_back(value) == value
    past = math.nextafter(EXP_MAX, math.inf)
    cases = [
        ({PREV: _prevalence("M", prev_beta=EXP_MAX, prev_x_mid=31.0)}, 1, None),
        ({PREV: _prevalence("M", prev_beta=past, prev_x_mid=31.0)}, 1,
         _overflows(1, PREV, "logistic", 30, past)),
        ({DEM: _dementia(dem_beta=EXP_MAX, dem_x_mid=66.0)}, 5,
         _dementia_past(5, 19.46945367493277, 66)),
        ({DEM: _dementia(dem_beta=past, dem_x_mid=66.0)}, 5,
         _overflows(5, DEM, "logistic", 65, past)),
        ({PREV: _prevalence("M", prev_ceil=1.0, prev_beta=beta_edge, prev_x_mid=70.0)}, 1,
         _entry_past(1, 3.0287192399070264, 79)),
        ({PREV: _prevalence("M", prev_ceil=1.0, prev_beta=beta_past, prev_x_mid=70.0)}, 1,
         _rounds(1, PREV, 100)),
        ({DEM: _dementia(dem_ceil=1.0, dem_factor_m=1.0, dem_factor_f=1.0,
                         dem_beta=beta_edge, dem_x_mid=70.0)}, 5, None),
        ({DEM: _dementia(dem_ceil=1.0, dem_factor_m=1.0, dem_factor_f=1.0,
                         dem_beta=beta_past, dem_x_mid=70.0)}, 5, _rounds(5, DEM, 100)),
    ]
    for number, (edits, point, message) in enumerate(cases):
        model = _read_edited(tmp_path / str(number), lambda t: t, edits=edits)
        try:
            if message is None:
                assert _point(model, point).proj_len() > 0, number
            else:
                _refused_exactly(_point(model, point).result_cf, message)
        finally:
            _release_all(model)
            model.close()
    gradient_edge, gradient_past = _float_edge(lambda g: -g * (65 - 30) <= EXP_MAX,
                                               -EXP_MAX / 36.0, -EXP_MAX / 34.0)
    for gradient, refused in ((gradient_edge, False), (gradient_past, True)):
        model = mx.read_model(model_path(SEC), name=_name("carry_down"))
        try:
            model.Projection.cells["sub65_gradient"].formula = (
                f"def sub65_gradient():\n    return {gradient!r}\n")
            with pytest.raises(Exception) as excinfo:
                _point(model, 1).proj_len()
            text = _raised(excinfo.value)
            if refused:
                assert text == "ValueError: " + _overflows(
                    1, INC, "carry-down below sub65_age", 30, -gradient * 35), text
            else:
                assert text.startswith("ValueError: point_id 1: the month's entry rate "
                                       "from health, ") and text.endswith(
                    " at age 30, past 1"), text
        finally:
            _release_all(model)
            model.close()
    for cell, point, at, other in (("inc_rate_light_at", 1, 70, "inc_rate_direct_at"),
                                   ("dem_inc_rate_at", 5, 85, None)):
        shipped = mx.read_model(model_path(SEC), name=_name("rate_edge"))
        try:
            base = (_point(shipped, point).cells[other](at) / 12.0 if other else 0.0)
        finally:
            _release_all(shipped)
            shipped.close()
        edge, over = _float_edge(lambda v: base + v / 12.0 <= 1.0, 0.0, 24.0)
        for value, refused in ((edge, False), (over, True)):
            model = mx.read_model(model_path(SEC), name=_name("rate_edge"))
            try:
                _with_formula(model, cell, at, value)
                p = _point(model, point)
                if refused:
                    v = base + value / 12.0
                    _refused_exactly(p.result_cf, _entry_past(point, v, at) if other
                                     else _dementia_past(point, v, at))
                else:
                    assert p.proj_len() > 0
                del p
            finally:
                _release_all(model)
                model.close()


# The References refused by name on every point, first in the frame, at each value read as
# another, a check vacuous at, or a refusal unformable at (JPLIB-SEC-PLAN.md §4, *Decided at
# the reviews of M10, M4 and Term's pool*, *of M5* and *of M7*; KRLIB-SEC-PLAN.md §4,
# *Settled by Term's E step*), as (case, the Reference, the value, the message after the
# point's label).  A contract bound, which only refusals read, not finite, at NaN bounding
# nothing and at an infinity bounding nothing or its refusal's int() raising OverflowError;
# the two tolerances not finite, at infinity passing every check and at NaN or minus
# infinity failing each; and every other Reference the projection reads but the expenses,
# the two commission rates and the inflation, not finite, on every point, a NaN dementia
# multiple on the points without the rider among them.  Data's horizon and tolerance not
# finite are Data's, in their own tests.
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
_NONFINITE_MESSAGES = {
    **{ref: f"{ref} must be a whole number of years, not {{}}"
       for ref in ("issue_age_min", "issue_age_max", "term_age_max")},
    "instalments_max": "instalments_max must be a whole number of months, not {}",
    "sub65_age": "sub65_age must be a whole number of years, at most term_age_max, 100, "
                 "not {}",
    "dementia_wait_mths": "dementia_wait_mths must be a whole number of months, 0 or more, "
                          "not {}",
    "roll_fwd_tol": "roll_fwd_tol must be a finite number, not {}",
    "val_tol": "val_tol must be a finite number, not {}",
    **{ref: f"{ref} must be a finite number, 0 or more, not {{}}"
       for ref in ("care_mort_mult", "light_mort_mult", "dem_mort_mult", "prog_rate_cap")},
    **{ref: f"{ref} must be a number from 0 to 1, not {{}}"
       for ref in ("direct_entry_share", "disease_share", "red_fraction")},
}
NONFINITE_DOMAINS = [
    (f"{ref} at {name}", ref, value, message.format(float(value)))
    for ref, message in _NONFINITE_MESSAGES.items() for name, value in _VALUES]

# The default run asks each Reference of NONFINITE_DOMAINS at two values, NaN and infinity,
# and the full grid at every one (KR6): NaN, which only a refusal that read it as a number
# would let through, and infinity, which a range's bound alone, ``x >= 0``, admits, so that
# a refusal that dropped its finiteness, refusing NaN by the bound, fails by default.
NONFINITE_CORE = frozenset(f"{ref} at {name}" for ref in _NONFINITE_MESSAGES
                           for name in ("NaN", "infinity"))

# The checks, each reading proj_len() first.
CHECK_CELLS = ("check_pols_roll_fwd", "check_nesting", "check_ann_ledger",
               "check_av_continuity", "check_cv_form", "check_net_cf")


def _extract():
    """The committed table relabelled as an extract is, :data:`EXTRACT_LABELS`, and its
    cohorts with it: ``(table, cohorts)``."""
    table, relabel = _relabel(_committed())
    cohorts = _committed_cohorts()
    return table, cohorts.assign(point_id=cohorts["point_id"].map(relabel))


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
    without the rider its multiple, the 1등급 point the progression.  Under each tolerance
    each of the six checks of every point is refused with the same message, each reading
    ``proj_len()`` first, so that no check answers on a point whose reports are refused.  By
    default each Reference at NaN and at infinity (:data:`NONFINITE_CORE`), and every value
    with the full grid.
    """
    table, cohorts = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, table, cohorts=cohorts),
                          name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(table.index):
            assert label != position + 1, label
            p = _point(model, label)
            _refused_exactly(p.result_cf, f"point_id {label}: {message}")
            for check in (CHECK_CELLS if ref in ("roll_fwd_tol", "val_tol") else ()):
                _refused_exactly(p.cells[check], f"point_id {label}: {message}")
            del p
    finally:
        _release_all(model)
        model.close()


# The values of the References every point reads that no point refuses, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): NaN and
# the infinities of the three expenses, the two commission rates and the inflation
# (JPLIB-SEC-PLAN.md §4).  Each fails check_net_cf on every committed point it reaches: a
# NaN or an infinity times a count, a premium or a factor, or an infinity less itself, is
# NaN in the statement's residual, and the expenses and commissions are read on every point
# in cover, a point in force reading the acquisition expense and the initial commission
# times a new business of 0.  Each leaves the one-row frame, the anchor at its 만기 instant,
# as it is: no flow is read outside cover, and the inflation's power there is 0.  No cap,
# floor or switch reads any of them as another value.  The default run asks each Reference
# at NaN on the oldest point at 84 and the one-row frame, and the full grid every value on
# the core's points and the one-row frame (KR6).
_HELD = ("expense_acq_mths", "expense_maint", "expense_claim", "comm_init_mths",
         "comm_renewal_rate", "inflation_rate")
ONE_ROW = (_label(_committed(), "derived", 1, 600),)
HELD_NONFINITE = [(f"{ref} at {name}", ref, value, ONE_ROW)
                  for ref in _HELD for name, value in _VALUES]


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*c, id=c[0]) for c in HELD_NONFINITE if c[0].endswith(" NaN")]
    + [pytest.param(*c, id=f"{c[0]}, full", marks=FULL_ONLY) for c in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        sec_model, case, ref, value, unchanged, request):
    """Each value of a Reference that no point refuses fails a check, or changes no number,
    on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
    Term's pool*).

    A Reference is held alike on every point: where any point refuses a value every point
    refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses must show where it
    reaches a number.  On a model read for the case, the value is set; on each point
    ``check_net_cf`` is the bool False, or else every check is True and ``result_cf`` and
    ``result_pols`` are the shipped model's, bit for bit, on the points the case names and no
    other.  So a value read silently as a number on a point, a check made vacuous, or a
    refusal of it on some points alone fails here.  By default each Reference at NaN on the
    oldest point at 84 and the one-row frame, and on the full grid every value on
    :data:`CORE_POINTS` and the one-row frame, each case a sweep of five points; each point
    is released once read.
    """
    full = request.node.callspec.id.endswith(", full")
    points = sorted({*CORE_POINTS, *ONE_ROW} if full else {KEYED_POINTS[0], *ONE_ROW})
    model = mx.read_model(model_path(SEC), name=_name("held"))
    try:
        setattr(model.Projection, ref, value)
        left = []
        for label in points:
            p = _point(model, label)
            if p.check_net_cf() is False:
                pass
            else:
                assert all(p.cells[c]() is True for c in CHECK_CELLS), (case, label)
                q = _point(sec_model, label)
                for report in ("result_cf", "result_pols"):
                    assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                            atol=0) == [], (case, label, report)
                del q
                _release(sec_model, _key(sec_model, label))
                left.append(label)
            del p
            _release(model, _key(model, label))
        assert left == [label for label in points if label in unchanged], (case, left)
    finally:
        _release_all(model)
        model.close()


def _smallest_rate():
    """The smallest 예정이율 ``Data`` accepts, found float by float in the account's own
    arithmetic: the least float at which ``(1 + i)^(1/12) - 1`` is above 0."""
    def holds(r):
        return (1.0 + r) ** (1.0 / 12.0) - 1.0 > 0.0
    low, high = 0.0, 1e-14
    assert not holds(low) and holds(high)
    while math.nextafter(low, 1.0) != high:
        mid = (low + high) / 2.0
        low, high = (low, mid) if holds(mid) else (mid, high)
    return high


SMALLEST_RATE = _smallest_rate()


def _interface_edges():
    """The committed table and cohorts at the edges of the interface, as
    :func:`test_the_edges_of_the_in_force_interface_are_accepted` reads them: ``(edit,
    cohorts, labels)``, the edit of the committed table, the committed cohorts edited, and
    the labels of the points the edges move, each of ``edges`` and then the count of 0 at
    the 만기 instant and the point issued 120 months on, which the compiled C4 at the edges
    reads too."""
    committed = _committed()
    zero = _label(committed, "derived", 1, 600)
    late = _label(committed, "derived", 7, 84)
    future = _label(committed, "future", 9, -13)
    pyojun = _label(committed, "derived", 7, 63)
    rider = _label(committed, "derived", 8, 181)
    first = 6
    edges = {
        late: _then(_set("pols_healthy_init", [late], _sum_edge(late)[0]),
                    _set("prem_int_rate", [late], 1.0)),
        7: _then(_set("prem_int_rate", [7], SMALLEST_RATE),
                 _set("annuity_guar_mths", [7], 60)),
        first: _then(_set("term_age", [first], 66), _set("prem_period_years", [first], 1),
                     _set("annuity_max_mths", [first], 12),
                     _set("annuity_guar_mths", [first], 12),
                     *[_set(c, [first], 0.0) for c in ("lump_amount", "annuity_high",
                                                       "annuity_low", "dementia_amount",
                                                       "premium")]),
        pyojun: _then(_set("surr_chg_years", [pyojun], 0),
                      _set("surr_chg_ratio", [pyojun], 0.0)),
        3: _set("prem_period_years", [3], 30),
        rider: _then(_set("uw_loading", [rider], 1.0), _set("pols_dem_init", [rider], 0.0)),
    }

    def edit(table):
        for each in edges.values():
            table = each(table)
        table = _set("policy_count", [zero], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        return _set("duration_mth", [first], 1.0)(table)

    cohorts = _committed_cohorts()
    oldest = (cohorts["point_id"] == late) & (cohorts["z"] == 59)
    youngest = (cohorts["point_id"] == late) & (cohorts["z"] == 1)
    second = (cohorts["point_id"] == late) & (cohorts["z"] == 2)
    reduced = (cohorts["point_id"] == pyojun) & (cohorts["z"] == 59)
    anchor = _label(committed, "derived", 1, 16)
    last_reduced = (cohorts["point_id"] == anchor) & (cohorts["z"] == 5)
    none = cohorts["point_id"] == zero
    amounts = cohorts["ann_amount_init"].where(~youngest, AMOUNT_EDGE)
    amounts = amounts.where(~second, AMOUNT_LOW_EDGE).where(~(reduced | last_reduced), 0.0)
    cohorts = cohorts.assign(
        ann_live_init=cohorts["ann_live_init"].where(~(oldest | none), 0.0),
        ann_paid_init=cohorts["ann_paid_init"].where(~none | cohorts["ann_paid_init"].isna(),
                                                     0.0),
        ann_amount_init=amounts)
    return edit, cohorts, [*edges, zero, future]


def test_the_edges_of_the_in_force_interface_are_accepted(tmp_path):
    """A zero count, whole numbers in any type, the horizon and each range's edge are read.

    A count of 0 is a point that projects zeros, here the anchor's one-row frame at its 만기
    instant, its cohorts' lives 0 with it; ``84.0`` is a whole number of months, read back as
    the int the policy clock counts in; a policy issued 120 months after the valuation date,
    the shipped ``future_horizon_mth``, is the last one the table admits.  A row valued in
    its first month, 1, inside the 보장개시일, holds no cohort, ``min(n_A - 1, 1 - W)``
    below 1: the 1등급 point's twin moved to 1.  Each range's edge is read too, each a value
    a table holds through the writer (:func:`_read_back`), as the float past it is refused
    (:data:`MALFORMED`, :data:`COHORTS_MALFORMED`; JPLIB-SEC-PLAN.md §4, *Settled by
    Medical's E step*): on the oldest point at 84, the largest healthy share at which its
    compartments sum to 1 within ``state_sum_tol``, found float by float in ``Data``'s own
    arithmetic (:func:`_sum_edge`), a 예정이율 of 1, a cohort's amount at :data:`AMOUNT_EDGE`
    and another at :data:`AMOUNT_LOW_EDGE`, each certified past the 감액기간, and its oldest
    cohort of no live lives, its window short of the cohorts since cover attached, so that
    its cohorts' lives fall short of its care lives, which ``Data`` accepts there and refuses
    where the window holds every cohort; on the 표준형 point at 63, a 해약공제 of 0 over 0
    years and an amount of 0 on its cohort certified inside the 감액기간, where the factor
    may be 0; on the oldest point's twin the smallest 예정이율 at which the account's monthly
    rate is above 0, :data:`SMALLEST_RATE`, one float below which ``Data`` refuses
    (:func:`test_the_smallest_rate_is_refused_one_float_below`), and a guarantee at the
    cap, 60 months; on the 1등급 twin, amounts of 0, one year of cover and a 납입기간 of all
    of it, and a cap of 12 months, the contract's least, with a guarantee of 12; a 납입기간
    of all of a 30-year cover; and on the loaded rider's point, a loading of 1 and the
    ledger at 0.  Each such point projects, every number finite and every check True.  And
    ``Data`` reads an amount of 0 on the anchor at 16's cohort certified in policy month 11,
    the 감액기간's last, the month before the first whose amount it holds to the smaller
    annuity (:data:`COHORTS_MALFORMED`).  The contract's bounds at their edges, issue ages
    of 30 and 70 and the 100세만기, are the committed twins 5 and 7, which the committed
    pass projects.
    """
    committed = _committed()
    edit, cohorts, labels = _interface_edges()
    zero = _label(committed, "derived", 1, 600)
    late = _label(committed, "derived", 7, 84)
    future = _label(committed, "future", 9, -13)
    pyojun = _label(committed, "derived", 7, 63)
    anchor = _label(committed, "derived", 1, 16)
    first = 6
    assert _read_back(AMOUNT_EDGE) == AMOUNT_EDGE
    assert _read_back(AMOUNT_LOW_EDGE) == AMOUNT_LOW_EDGE
    assert 63 - 59 < int(committed.at[pyojun, "red_mths"]) <= 84 - 2
    assert int(committed.at[anchor, "red_mths"]) == 16 - 4 == 16 - 5 + 1
    model = _read_edited(tmp_path, edit, cohorts=cohorts)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, zero).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, late)
        assert p.duration_mth(0) == 84 and type(p.duration_mth(0)) is int
        assert (p.ann_amount_init(1), p.ann_amount_init(2)) == (AMOUNT_EDGE, AMOUNT_LOW_EDGE)
        assert p.ann_live_init(59) == 0.0
        assert _point(model, pyojun).ann_amount_init(59) == 0.0
        assert model.Data.ann_cohorts().at[(anchor, 5), "ann_amount_init"] == 0.0
        q = _point(model, future)
        assert (q.t_entry(), q.proj_len()) == (120, 661)
        assert q.pols_new_biz(120) == 1.0
        one = _point(model, first)
        assert (one.duration_mth_init(), one.proj_len(), one.ann_window()) == (1, 12, 0)
        assert model.Data.ann_cohorts_count()[_key(model, first)] == 0
        for label in labels:
            x = _point(model, label)
            assert np.isfinite(x.result_cf().to_numpy(dtype=float)).all(), label
            failed = [c for c in CHECK_CELLS if x.cells[c]() is not True]
            assert not failed, (label, failed)
            del x
            _release(model, _key(model, label))
        del p, q, one
    finally:
        _release_all(model)
        model.close()


def test_the_smallest_rate_is_refused_one_float_below(tmp_path):
    """One float below :data:`SMALLEST_RATE`, as a table holds it, the account's monthly
    rate rounds to 0, and ``Data`` refuses the 예정이율 by name, where ``LTC_KR_S`` divided
    by zero (§6.6, *S's own defects met*, 3; JPLIB-SEC-PLAN.md §4, *Decided at the review of
    M11*: a bound on a computed value takes the cell's own arithmetic).  The edge is a tie,
    13 times ``2**-53``, and pandas reads the text of the float just below it as the edge
    itself, so the float below is the largest a table holds below it (:func:`_held_below`).
    """
    assert _read_back(SMALLEST_RATE) == SMALLEST_RATE
    below = _read_back(_held_below(SMALLEST_RATE))
    assert below < SMALLEST_RATE and (1.0 + below) ** (1.0 / 12.0) - 1.0 == 0.0
    model = _read_edited(tmp_path, _set("prem_int_rate", [1], _held_below(SMALLEST_RATE)))
    try:
        _refused_exactly(model.Data.model_point_table,
                         f"{TABLE}: prem_int_rate must be a number at most 1 at which the "
                         f"monthly rate, (1 + i)^(1/12) - 1, the account's divisor, is "
                         f"above 0; it is not at point_id [1]")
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
# the anchor, which reads every table but the rider's, or of the rider's g6 point for the
# rider's table.  The lines are the shipped files': mort_table.csv holds M at ages 30 to 120
# on lines 2 to 92, then F on lines 93 to 183, so age a of M is on line a - 28 and of F on
# line a + 63; prevalence_table.csv M's prev_ceil, prev_beta and prev_x_mid on lines 2 to 4
# and its five anchors on 5 to 9, then F's on 10 to 17; grade_share_table.csv g1's six band
# ages on lines 2 to 7, then g2 to g6 six lines each, g6 on 32 to 37; incidence_table.csv M
# at 40, 50 and 60 on lines 2 to 4 and F on 5 to 7; dementia_table.csv dem_ceil, dem_beta,
# dem_x_mid, the two sex factors and the five anchors on lines 2 to 11; lapse_table.csv
# lapse_year1, lapse_completion, lapse_ultimate and lapse_level_std on lines 2 to 5; and
# av_table.csv its four anchors on lines 2 to 5.


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~where(table), value)})
    return edit


def _key_is(column, value):
    """The rows whose ``column`` is ``value``."""
    return lambda t: t[column] == value


def _line(n):
    """The row on line ``n`` of a file, the header line 1."""
    return lambda t: t.index == n - 2


def _sex_age(sex, age):
    """The row of ``sex`` at ``age``."""
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _dropped(where):
    """An edit that drops the rows ``where`` picks."""
    return lambda t: t[~where(t)].reset_index(drop=True)


MORT_AGES = (f"{MORT}: the ages of each sex must run from 30 to 120, the table's first and "
             f"last, one row an age, none below 0; ")
GRADE_ORDER = (f"{GRADE}: share_ge must be cumulative from the top at each age, g1 at most "
               f"g2 through g6, and g6 1; ")
DEM_PARAMS = (f"{DEM}: dem_ceil and each factor must be above 0, and each factor times "
              f"dem_ceil at most 1; ")
LAPSE_FIRST = (f"{LAPSE}: lapse_year1 must be above 0, the log-linear curve's divisor, and "
               f"lapse_completion over it a finite number; it is not on line [2]")
RIDER_POINT = 5


def _factor_edge(ceil):
    """The largest sex factor whose product with the dementia ceiling ``ceil`` is at most 1,
    found float by float in ``Data``'s own product."""
    f = 1.0 / ceil
    while f * ceil > 1.0:
        f = math.nextafter(f, 0.0)
    while math.nextafter(f, 2.0) * ceil <= 1.0:
        f = math.nextafter(f, 2.0)
    return f


# The dementia table's ceiling as Data reads it, and the female factor at its edge, the
# largest whose product with the ceiling is at most 1, and one float past it, each a float a
# table holds (finding 5 of M13's review): read in TABLE_EDGES, refused in UNREADABLE.
DEM_CEIL = float(pd.read_csv(model_path(SEC).parent / DEM).at[0, "value"])
FACTOR_EDGE, FACTOR_PAST = _edge_of(lambda f: f * DEM_CEIL <= 1.0, 1.0 / DEM_CEIL, math.inf)

UNREADABLE = [
    ("a mortality age not whole", MORT, _written("age", 40.5, _sex_age("M", 40)),
     "mort_age_first", 1, f"{MORT}: age must be a whole number; it is not on line [12]"),
    ("a mortality age of 2**53", MORT, _written("age", 2.0 ** 53, _sex_age("M", 40)),
     "mort_age_first", 1, f"{MORT}: age must be below 2**53 in size; it is not on line [12]"),
    ("a mortality sex code", MORT, _written("sex", "X", _sex_age("F", 40)),
     "mort_age_first", 1, f"{MORT}: sex must be M or F; it is not on line [103]"),
    ("a mortality age twice", MORT, _written("age", 40, _sex_age("M", 41)),
     "mort_age_first", 1,
     MORT_AGES + "sex M, age 40 repeats on lines [12, 13]; no line holds sex M, age 41"),
    # A rate the table lacks raises an unnamed KeyError in LTC_KR_S where a frame reads it.
    ("a mortality age missing", MORT, _dropped(_sex_age("F", 50)), "mort_age_first", 1,
     MORT_AGES + "no line holds sex F, age 50"),
    ("a negative mortality age", MORT, _written("age", -1, _sex_age("M", 30)),
     "mort_age_first", 1,
     MORT_AGES + "age -1, below 0, is on lines [2]; no line holds sex M, age 30"),
    # A rate past 1 gives LTC_KR_S a complex monthly rate.
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _sex_age("M", 40)),
     "mort_age_first", 1,
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [12]"),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _sex_age("M", 40)),
     "mort_age_first", 1,
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [12]"),
    ("a blank mortality rate", MORT, _written("mort_rate", NAN, _sex_age("F", 70)),
     "mort_age_first", 1,
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [133]"),
    ("a prevalence sex code", PREV, _written("sex", "X", _line(2)), "prevalence_params", 1,
     f"{PREV}: sex must be M or F; it is not on line [2]"),
    ("a prevalence parameter twice", PREV, _written("param", "prev_ceil", _line(3)),
     "prevalence_params", 1,
     f"{PREV}: each sex and param must have one row; sex M param prev_ceil is on line "
     f"[2, 3]"),
    ("a prevalence parameter missing", PREV, _dropped(_line(12)), "prevalence_params", 1,
     f"{PREV}: each sex must hold prev_ceil, prev_beta and prev_x_mid; no line holds "
     f"['F prev_x_mid']"),
    ("a blank prevalence anchor", PREV, _written("value", NAN, _line(5)),
     "prevalence_params", 1, f"{PREV}: value must be a finite number; it is not on line [5]"),
    ("an infinite prevalence slope", PREV, _written("value", math.inf, _line(3)),
     "prevalence_params", 1, f"{PREV}: value must be a finite number; it is not on line [3]"),
    # A ceiling past 1 lets the prevalence pass 1: LTC_KR_S's incidence turns negative with
    # every check passing.  At 0 its slope divides by zero.
    ("a prevalence ceiling of 1.2", PREV, _written("value", 1.2, _line(10)),
     "prevalence_params", 1,
     f"{PREV}: prev_ceil must be above 0 and at most 1; it is not on line [10]"),
    ("a prevalence ceiling one float past 1", PREV,
     _written("value", _held_above(1.0), _line(10)), "prevalence_params", 1,
     f"{PREV}: prev_ceil must be above 0 and at most 1; it is not on line [10]"),
    ("a prevalence ceiling of 0", PREV, _written("value", 0.0, _line(2)),
     "prevalence_params", 1,
     f"{PREV}: prev_ceil must be above 0 and at most 1; it is not on line [2]"),
    ("a grade code", GRADE, _written("grade", "g7", _line(2)), "grade_shares", 1,
     f"{GRADE}: grade must be g1 to g6; it is not on line [2]"),
    ("a text band age", GRADE, _written("age", "sixty", _line(2)), "grade_shares", 1,
     f"{GRADE}: age must be a finite number; it is not on line [2]"),
    ("a grade's band age twice", GRADE, _written("age", 60.0, _line(3)), "grade_shares", 1,
     f"{GRADE}: each grade and age must have one row; grade g1 age 60.0 is on line [2, 3]"),
    ("a grade without a band age", GRADE, _dropped(_line(3)), "grade_shares", 1,
     f"{GRADE}: each grade must hold every band's age, [60.0, 67.0, 72.0, 77.0, 82.0, "
     f"88.5]; no line holds grade g1 at age [67.0]"),
    # The blend divides by the share at the gate: ZeroDivisionError in LTC_KR_S.
    ("a grade share of 0", GRADE, _written("share_ge", 0.0, _line(8)), "grade_shares", 1,
     f"{GRADE}: share_ge must be a number above 0 and at most 1; it is not on line [8]"),
    ("a grade share one float past 1", GRADE,
     _written("share_ge", math.nextafter(1.0, 2.0), _line(32)), "grade_shares", 1,
     f"{GRADE}: share_ge must be a number above 0 and at most 1; it is not on line [32]"),
    ("the 1등급 share above the 1~2등급 share", GRADE, _written("share_ge", 0.3, _line(2)),
     "grade_shares", 1, GRADE_ORDER + "age 60.0: g1 0.3 above g2 0.222"),
    ("the 1등급 share one float above the 1~2등급 share", GRADE,
     _written("share_ge", _held_above(0.222), _line(2)), "grade_shares", 1,
     GRADE_ORDER + f"age 60.0: g1 {_held_above(0.222)!r} above g2 0.222"),
    ("the g6 share below 1", GRADE, _written("share_ge", 0.99, _line(32)), "grade_shares",
     1, GRADE_ORDER + "age 60.0: g6 0.99 not 1"),
    ("an incidence sex code", INC, _written("sex", "X", _line(2)), "incidence_rates", 1,
     f"{INC}: sex must be M or F; it is not on line [2]"),
    ("an incidence age not whole", INC, _written("age", 40.5, _line(2)), "incidence_rates",
     1, f"{INC}: age must be a whole number; it is not on line [2]"),
    ("an incidence age at 2**53", INC, _written("age", 2.0 ** 53, _line(2)),
     "incidence_rates", 1,
     f"{INC}: age must be 0 or more, below 2**53 in size; it is not on line [2]"),
    ("an incidence age twice", INC, _written("age", 40, _line(3)), "incidence_rates", 1,
     f"{INC}: each sex and age must have one row; sex M age 40 is on line [2, 3]"),
    ("an incidence sex with one age", INC, _dropped(lambda t: t.index.isin([4, 5])),
     "incidence_rates", 1,
     f"{INC}: each sex must hold two ages or more, which the sub-65 gradient spans; sex F "
     f"does not"),
    ("a negative incidence rate", INC, _written("rate_g1", -1e-6, _line(2)),
     "incidence_rates", 1,
     f"{INC}: rate_g1 must be a finite number, 0 or more; it is not on line [2]"),
    ("an incidence rate one float below 0", INC,
     _written("rate_g1", math.nextafter(0.0, -1.0), _line(2)), "incidence_rates", 1,
     f"{INC}: rate_g1 must be a finite number, 0 or more; it is not on line [2]"),
    # The gradient takes the combined rate's logarithm: ZeroDivisionError in LTC_KR_S.
    ("a combined incidence rate of 0", INC,
     _then(_written("rate_g1", 0.0, _line(2)), _written("rate_g2", 0.0, _line(2))),
     "incidence_rates", 1,
     f"{INC}: rate_g1 and rate_g2 must sum to a rate above 0; they do not on line [2]"),
    ("a dementia parameter twice", DEM, _written("param", "dem_ceil", _line(3)),
     "dementia_params", RIDER_POINT,
     f"{DEM}: each param must have one row; param dem_ceil is on line [2, 3]"),
    ("a dementia parameter missing", DEM, _dropped(_line(4)), "dementia_params",
     RIDER_POINT, f"{DEM}: it must hold dem_ceil, dem_beta, dem_x_mid, dem_factor_m, "
                  f"dem_factor_f; no line holds ['dem_x_mid']"),
    ("a blank dementia anchor", DEM, _written("value", NAN, _line(7)), "dementia_params",
     RIDER_POINT, f"{DEM}: value must be a finite number; it is not on line [7]"),
    # A ceiling of 1.1 takes the prevalence past 1, where LTC_KR_S projected with every check
    # passing; a factor of 0 its slope divides by.
    ("a dementia ceiling of 1.1", DEM, _written("value", 1.1, _line(2)), "dementia_params",
     RIDER_POINT, DEM_PARAMS + "dem_factor_m 0.9568 times dem_ceil 1.1 is above 1; "
                               "dem_factor_f 1.0346 times dem_ceil 1.1 is above 1"),
    ("a dementia factor one float past its edge", DEM,
     _written("value", FACTOR_PAST, _line(6)), "dementia_params", RIDER_POINT,
     DEM_PARAMS + f"dem_factor_f {FACTOR_PAST!r} times dem_ceil {DEM_CEIL!r} is above 1"),
    ("a dementia sex factor of 0", DEM, _written("value", 0.0, _line(5)),
     "dementia_params", RIDER_POINT, DEM_PARAMS + "dem_factor_m 0.0 is not above 0"),
    ("a lapse parameter twice", LAPSE, _written("param", "lapse_year1", _line(3)),
     "lapse_params", 1,
     f"{LAPSE}: each param must have one row; param lapse_year1 is on line [2, 3]"),
    ("a lapse parameter missing", LAPSE, _dropped(_line(4)), "lapse_params", 1,
     f"{LAPSE}: it must hold lapse_year1, lapse_completion, lapse_ultimate, "
     f"lapse_level_std; no line holds ['lapse_ultimate']"),
    # A rate past 1 gives LTC_KR_S a complex monthly rate.
    ("a lapse rate one float past 1", LAPSE,
     _written("value", math.nextafter(1.0, 2.0), _line(4)), "lapse_params", 1,
     f"{LAPSE}: value must be a number from 0 to 1; it is not on line [4]"),
    ("a lapse rate one float below 0", LAPSE,
     _written("value", math.nextafter(0.0, -1.0), _line(5)), "lapse_params", 1,
     f"{LAPSE}: value must be a number from 0 to 1; it is not on line [5]"),
    # The log-linear curve divides by the first year's rate: ZeroDivisionError in S; and at
    # the smallest float its ratio passes the largest one.
    ("a first-year lapse rate of 0", LAPSE, _written("value", 0.0, _line(2)),
     "lapse_params", 1, LAPSE_FIRST),
    ("a first-year lapse rate of the smallest float", LAPSE,
     _written("value", 5e-324, _line(2)), "lapse_params", 1, LAPSE_FIRST),
    ("a 계약자적립액 anchor twice", AV, _written("runoff_fraction", 0.0, _line(3)),
     "av_anchors", 1,
     f"{AV}: each runoff_fraction must have one row; runoff_fraction 0.0 is on line [2, 3]"),
    ("a text 계약자적립액 anchor", AV, _written("runoff_fraction", "third", _line(3)),
     "av_anchors", 1, f"{AV}: runoff_fraction must be a finite number; it is not on line [3]"),
    ("a negative 계약자적립액 ratio", AV, _written("av_ratio", -0.001, _line(3)),
     "av_anchors", 1,
     f"{AV}: av_ratio must be a finite number, 0 or more; it is not on line [3]"),
    ("a 계약자적립액 ratio one float below 0", AV,
     _written("av_ratio", math.nextafter(0.0, -1.0), _line(3)), "av_anchors", 1,
     f"{AV}: av_ratio must be a finite number, 0 or more; it is not on line [3]"),
]


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the points projected): each refused one float past the edge, or past the
# same rule's edge on another line of the table (UNREADABLE; finding 5 of M13's review).
# The male rate at 60, point 3's at issue, at 0 and at 1, where every policy in force dies
# in the year; the male prevalence ceiling at 1; the 1등급 share at the 1~2등급 share, every
# certified life at the gate a 1등급 one; a 1등급 rate of 0 beside a 2등급 rate above it; the
# female dementia factor at 1 over the ceiling, its product with it exactly 1 or the float
# below; the first-year lapse rate at 1 and the completion rate at 0; and a 계약자적립액 ratio
# of 0.  A twin projects on each, every number finite and every check closing, and with
# the full grid a row in force (EDGE_GRIDS).
_BOTH = (3, None)


TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _sex_age("M", 60)),
     "mort_age_first", _BOTH),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _sex_age("M", 60)),
     "mort_age_first", _BOTH),
    ("a prevalence ceiling of 1", PREV, _written("value", 1.0, _line(2)),
     "prevalence_params", _BOTH),
    ("the 1등급 share at the 1~2등급 share", GRADE, _written("share_ge", 0.222, _line(2)),
     "grade_shares", _BOTH),
    ("a 1등급 rate of 0", INC, _written("rate_g1", 0.0, _line(2)), "incidence_rates",
     _BOTH),
    ("a dementia factor at the ceiling's edge", DEM,
     _written("value", FACTOR_EDGE, _line(6)), "dementia_params", (8, "rider")),
    ("lapse rates of 1 and 0", LAPSE,
     _then(_written("value", 1.0, _line(2)), _written("value", 0.0, _line(3))),
     "lapse_params", _BOTH),
    ("a 계약자적립액 ratio of 0", AV, _written("av_ratio", 0.0, _line(3)), "av_anchors",
     _BOTH),
]


# The Data Reference that names each table's file.
TABLE_REFS = {MORT: "mort_table_file", PREV: "prevalence_file", GRADE: "grade_share_file",
              INC: "incidence_file", DEM: "dementia_file", LAPSE: "lapse_table_file",
              AV: "av_table_file"}

# The rows the edges test projects on an edge: by default a twin that reads every value an
# edge moves, point 3's, issued at 60, or for the rider's female factor the loaded rider's
# female twin; and with the full grid a row in force, the anchor at 130 or the loaded
# rider's point at 181.
EDGE_GRIDS = [pytest.param("core", id="core"),
              pytest.param("full", id="full", marks=FULL_ONLY)]


@pytest.fixture(scope="class")
def tables(tmp_path_factory):
    """One model, and beside it every table of :data:`UNREADABLE` and :data:`TABLE_EDGES`,
    each the shipped one with its edit, in a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points its table's ``Data`` Reference (:data:`TABLE_REFS`) at its own file,
    which clears every value read from the table, and restores it after.  Returns
    ``(model, {case: filename})``.
    """
    root = tmp_path_factory.mktemp("tables")
    files = {}
    for number, (case, file, edit, *_) in enumerate((*UNREADABLE, *TABLE_EDGES)):
        files[case] = f"case_{number:03d}_{file}"
        shipped = pd.read_csv(model_path(SEC).parent / file)
        temp_inputs(root, model_path(SEC), model_points=edit(shipped),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("tables"))
    try:
        yield model, files
    finally:
        _release_all(model)
        model.close()


class TestTheTables:
    """The assumption tables' refusals and edges, on the one model the class's fixture
    reads."""

    @pytest.mark.parametrize("case, file, edit, cell, point, message", UNREADABLE,
                             ids=[c[0] for c in UNREADABLE])
    def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(
            self, tables, case, file, edit, cell, point, message):
        """``Data`` refuses an assumption table before a value of it is read (§6.6, T5).

        ``LTC_KR_S`` reads a blank rate as NaN, which every flow would carry; a rate past 1
        as a complex count; a prevalence ceiling past 1 as a negative incidence and a
        dementia ceiling of 1.1 with every check passing; a first-year lapse rate, a
        combined disclosed incidence or a grade share at the gate of 0 as
        ``ZeroDivisionError``; and a key that is not whole, missing or repeated, as a
        ``KeyError`` only where a projection reaches it, or as a wrong row
        (KRLIB-SEC-PLAN.md §6.6, *S's own defects met*, 3).  Here the cell the projection
        asks first refuses each, naming the file, the column and its lines
        (:data:`UNREADABLE`), the message whole, the file the case's own, and so does a
        projection of the anchor, which reads every table but the rider's, or of the
        rider's g6 point for the rider's table.
        """
        model, files = tables
        message = message.replace(f"{file}:", f"{files[case]}:", 1)
        setattr(model.Data, TABLE_REFS[file], files[case])
        try:
            _refused_exactly(model.Data.cells[cell], message)
            _refused_exactly(lambda: _point(model, point).result_cf(), message)
        finally:
            setattr(model.Data, TABLE_REFS[file], file)
            _release_all(model)

    @pytest.mark.parametrize("grid", EDGE_GRIDS)
    @pytest.mark.parametrize("case, file, edit, cell, points", TABLE_EDGES,
                             ids=[c[0] for c in TABLE_EDGES])
    def test_a_table_value_at_the_edge_of_its_range_is_read(self, tables, case, file, edit,
                                                            cell, points, grid):
        """A value at the edge of its range is read, and a point projects on it (§4,
        *Settled by Medical's E step*).

        Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge
        too: the cell that checks the table reads a copy of it holding the edge's value,
        and a point projects on it, every number finite and every check closing: by default
        a twin that reads every value an edge moves, and with the full grid a row in force
        (:data:`EDGE_GRIDS`).
        """
        model, files = tables
        setattr(model.Data, TABLE_REFS[file], files[case])
        try:
            model.Data.cells[cell]()
            twin, kind = points
            in_force = (_label(_committed(), "derived", 8, 181) if kind == "rider"
                        else _label(_committed(), "derived", 1, 130))
            label = twin if grid == "core" else in_force
            p = _point(model, label)
            assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), label
            failed = [check for check in CHECK_CELLS if p.cells[check]() is not True]
            assert not failed, (label, failed)
            del p
        finally:
            setattr(model.Data, TABLE_REFS[file], file)
            _release_all(model)


def test_a_key_written_as_a_float_reads_as_ltc_kr_s_reads_it(committed, tmp_path):
    """A table's key written as a float, ``40.0`` for 40, reads as the whole number it is.

    ``LTC_KR_S`` looks an age up in a float index as it would in an int one, and the checks
    of ``Data`` read a key by its value, so a table an extract writes with float keys, every
    age of the mortality and the disclosed incidence, reads as the shipped one: on the points
    the default run compares, :data:`KEYED_POINTS`, the oldest point at 84, whose frame reads
    the mortality table from attained age 77, and the 180-day point issued 13 months on, both
    reports are the committed pass's, bit for bit.
    """
    def floated(column):
        return lambda t: t.assign(**{column: t[column].astype(float)})

    edits = {MORT: floated("age"), INC: floated("age")}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        assert model.Data.mort_table().index.get_level_values("age").dtype == float
        for label in KEYED_POINTS:
            p = _point(model, label)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(committed[label]["frames"][report],
                                        p.cells[report](), rtol=0, atol=0) == [], (
                    label, report)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()


def test_a_table_read_out_of_order_reads_as_s_reads_it(committed, tmp_path):
    """A table whose rows come in another order reads as the shipped one (JPLIB-SEC-PLAN.md
    §4, *Decided at the reviews of M10, M4 and Term's pool*).

    Each table this model reads by key, or scans in order, the grade shares by band age and
    the 계약자적립액's anchors by fraction, sorted as ``LTC_KR_S`` sorts them, and the
    mortality, prevalence, incidence, dementia and lapse tables by their keys, is read with
    its lines reversed: on :data:`KEYED_POINTS` and the loaded rider's point at 181, both
    reports are the committed pass's, bit for bit.
    """
    edits = {name: (lambda t: t.iloc[::-1].reset_index(drop=True))
             for name in (MORT, PREV, GRADE, INC, DEM, LAPSE, AV)}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        for label in (*KEYED_POINTS, _label(_committed(), "derived", 8, 181)):
            p = _point(model, label)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(committed[label]["frames"][report],
                                        p.cells[report](), rtol=0, atol=0) == [], (
                    label, report)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The bounds written value first, and the checks that NaN fails


def _nan_mortality_at_the_first_month(t):
    """``mort_rate``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if not is_active(t):                                             # noqa: F821
        return 0.0
    return mort_rate_at_age(age(t))                                  # noqa: F821


def _nan_mortality_at_77(x):
    """``mort_rate_at_age``'s own formula, but NaN at age 77, the oldest point's at 84."""
    if x == 77:
        return float("nan")
    first = data.mort_age_first()                                    # noqa: F821
    if x < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age "  # noqa: F821
                         f"{x}")
    if min(x, 120) > data.mort_age_last():                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age "  # noqa: F821
                         f"{min(x, 120)}")
    return float(data.mort_table_array()[sex_code(), int(min(x, 120)) - first])  # noqa: F821


def _nan_care_slope_at_77(x):
    """``prev_care_slope_at``'s own formula, but NaN at age 77."""
    if x == 77:
        return float("nan")
    return (share_slope_gb(x) * prev_rate_at(x)                      # noqa: F821
            + share_ge_gb(x) * prev_slope_at(x))                     # noqa: F821


def _nan_light_slope_at_77(x):
    """``prev_light_slope_at``'s own formula, but NaN at age 77."""
    if x == 77:
        return float("nan")
    return prev_slope_at(x) - prev_care_slope_at(x)                  # noqa: F821


def _nan_rider_slope_at_65(x):
    """``dem_prev_slope_at``'s own formula, but NaN at age 65, the rider's g6 point's age at
    420, where the sub-65 basis ends."""
    if x == 65:
        return float("nan")
    ceil = data.dem_ceil()                                           # noqa: F821
    beta = data.dem_beta()                                           # noqa: F821
    factor = float(data.dem_factor()[sex_code()])                    # noqa: F821
    p = dem_prev_at(x) / factor                                      # noqa: F821
    return factor * beta * p * (1.0 - p / ceil)


def _nan_count_at_the_second_month(t):
    """``pols_if_frac``'s own formula, but NaN at ``t = 1``: the bound of the rider's
    ``min`` there."""
    if t == 1:
        return float("nan")
    return (pols_healthy_frac(t) + pols_light_frac(t)) + pols_care_frac(t)  # noqa: F821


def _nan_ledger_in_the_last_month(t):
    """``pols_dem_frac``'s own formula, but NaN in the frame's last month: a recursion, so
    that no other month it holds reads the NaN."""
    if t == proj_len() - 1:                                          # noqa: F821
        return float("nan")
    if t < t_entry() or not is_active(t) or not dementia_rider():    # noqa: F821
        return 0.0
    if t == t_entry():                                               # noqa: F821
        return pols_dem_init()                                       # noqa: F821
    s = t - 1
    carried = ((pols_dem_frac(s) + pols_entry_dem_frac(s))           # noqa: F821
               * (1.0 - mort_rate_dem_mth(s)))                       # noqa: F821
    bound = pols_if_frac(t)                                          # noqa: F821
    return bound if bound != bound else min(carried, bound)


def _nan_account_at_the_first_month(t):
    """``av_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if not is_active(t):                                             # noqa: F821
        return 0.0
    n = prem_period_mths()                                           # noqa: F821
    m = duration_mth(t)                                              # noqa: F821
    if m <= n:
        return net_prem_ratio() * premium_mth_pp() * prem_accum_factor(m)  # noqa: F821
    return av_ratio_m(m) * premium_mth_pp() * n                      # noqa: F821


def _nan_diagnoses_at_the_second_month(t):
    """``pols_entry_dem_frac``'s own formula, but NaN at ``t = 1``: the ledger carries the
    NaN into month 2 through ``carried``, the ``min``'s first operand."""
    if t == 1:
        return float("nan")
    if not in_cover(t):                                              # noqa: F821
        return 0.0
    return (pols_if_frac(t) - pols_dem_frac(t)) * dem_inc_rate_mth(t)  # noqa: F821


def _nan_mortality_at_65(x):
    """``mort_rate_at_age``'s own formula, but NaN at age 65, the rider's g6 point's at
    420."""
    if x == 65:
        return float("nan")
    first = data.mort_age_first()                                    # noqa: F821
    if x < first:
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age "  # noqa: F821
                         f"{x}")
    if min(x, 120) > data.mort_age_last():                           # noqa: F821
        raise ValueError(f"point_id {point_id()}: mort_table.csv has no rate at age "  # noqa: F821
                         f"{min(x, 120)}")
    return float(data.mort_table_array()[sex_code(), int(min(x, 120)) - first])  # noqa: F821


def _force_from_the_table(x):
    """``mort_force_at``'s own value, its rate read from the table, not through
    ``mort_rate_at_age``: so that a NaN rate at an age reaches the rider's cap in
    ``dem_inc_rate_at`` alone, and not its ``mu_h`` too."""
    q = float(data.mort_table_array()[sex_code(), x - data.mort_age_first()])  # noqa: F821
    return -float(math.log(1.0 - min(q, 0.999999)))                  # noqa: F821


_RIDER_ROW = ("derived", 5, 420)

# Each bound written value first that a NaN can reach, as (case, the row, the cell made
# NaN, its formula, which is the cell's own but NaN at one month or age, the calls whose
# value must then be NaN, the check that must fail): the three mortality caps, min(m q,
# 1.0), reached by a NaN rate; the forces' caps, min(q, 0.999999), and the progression's cap,
# min(raw, cap), reached by a NaN rate at an age; the care and light inflows' floors and the
# rider's, max(0.0, inflow), each reached by a NaN slope; the rider's min, min(carried,
# bound), by a NaN bound, which LTC_KR_S's reads as no bound; the 표준형's floor, max(a -
# charge, 0.0), by a NaN account; and the checks' own: the nesting's min of five slacks, by a
# NaN ledger in its fourth, and the surrender form's, by a NaN account on the 미지급형 in its
# 납입기간, the first slack NaN and the second, the value, 0.  And two each reached by a NaN of
# its own (finding 7 of M13's review): the rider's min by a NaN carried, its first operand,
# the month's diagnoses NaN in month 1, the ledger the month after asserted NaN, which a min
# with its operands swapped would read as the bound; and dem_inc_rate_at's cap, min(m q,
# 0.999999), by a NaN rate at 65 with mort_force_at given its own value from the table, so
# that the NaN reaches the inflow through the cap alone.  Each row is (case, the row, the
# cell, its formula, the calls, the check, the month from which the cell's own recursion
# carries the NaN, or None, and other cells given formulas of their own).  On numbers the
# two orders agree bit for bit, which T1 and T2 assert.
FLOORS = [
    ("the three mortality caps", ("derived", 7, 84), "mort_rate",
     _nan_mortality_at_the_first_month,
     (("mort_rate_light", 0), ("mort_rate_care", 0), ("mort_rate_dem_mth", 0)),
     "check_pols_roll_fwd", None, {}),
    ("the forces' caps and the progression's", ("derived", 7, 84), "mort_rate_at_age",
     _nan_mortality_at_77,
     (("mort_force_at", 77), ("mort_force_light_at", 77), ("mort_force_care_at", 77),
      ("inflow_care_at", 77), ("prog_rate_at", 77)), "check_pols_roll_fwd", None, {}),
    ("the care inflow's floor", ("derived", 7, 84), "prev_care_slope_at",
     _nan_care_slope_at_77, (("inflow_care_at", 77), ("inc_rate_direct", 0)),
     "check_pols_roll_fwd", None, {}),
    ("the light inflow's floor", ("derived", 7, 84), "prev_light_slope_at",
     _nan_light_slope_at_77, (("inc_rate_light_at", 77), ("inc_rate_light", 0)),
     "check_pols_roll_fwd", None, {}),
    ("the rider's inflow's floor", _RIDER_ROW, "dem_prev_slope_at", _nan_rider_slope_at_65,
     (("dem_inc_rate_at", 65), ("dem_inc_rate_mth", 0)), "check_net_cf", None, {}),
    ("the rider's min", _RIDER_ROW, "pols_if_frac", _nan_count_at_the_second_month,
     (("pols_dem_frac", 1), ("pols_entry_dem", 1)), "check_nesting", None, {}),
    ("the rider's min, its carried operand", _RIDER_ROW, "pols_entry_dem_frac",
     _nan_diagnoses_at_the_second_month, (("pols_dem_frac", 2),), "check_nesting", 1, {}),
    ("the rider's mortality cap in its inflow", _RIDER_ROW, "mort_rate_at_age",
     _nan_mortality_at_65, (("dem_inc_rate_at", 65), ("mort_force_at", 65)), "check_net_cf",
     None, {"mort_force_at": _force_from_the_table}),
    ("the 표준형's floor", ("derived", 7, 84), "av_pp", _nan_account_at_the_first_month,
     (("cv_pp", 0), ("check_cv_form_resid", 0)), "check_cv_form", None, {}),
    ("the nesting check's slacks", _RIDER_ROW, "pols_dem_frac",
     _nan_ledger_in_the_last_month, (("check_nesting_resid", "last"),), "check_nesting",
     None, {}),
    ("the surrender form check's slacks", ("twin", 3, 0), "av_pp",
     _nan_account_at_the_first_month, (("check_cv_form_resid", 0),), "check_cv_form", None,
     {}),
]

# The calls of FLOORS asserted a number, not NaN: mort_force_at at 65 on the rider's
# mortality cap's row, its own value from the table, so that dem_inc_rate_at's NaN is the
# cap's alone.
FLOORS_NUMBERS = {("the rider's mortality cap in its inflow", "mort_force_at", 65)}


@pytest.mark.parametrize("case, row, cell, formula, calls, check, carried, also", FLOORS,
                         ids=[c[0] for c in FLOORS])
def test_a_nan_that_reaches_a_bound_written_value_first_stays_nan(case, row, cell, formula,
                                                                   calls, check, carried,
                                                                   also):
    """Each ``max`` and ``min`` that a NaN can reach keeps it, so that a check fails, and
    that alone (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step* and *Decided at the
    review of M5*; KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 2).

    Python's ``max(0.0, nan)`` is 0.0 and ``max(nan, 0.0)`` NaN: a bound written bound first
    reads a NaN as the bound, and every check passes on numbers no input gave.
    ``LTC_KR_S``'s caps are bound second since M0, and its three floors and the rider's
    ``min`` keep its operands where each is a number and the NaN where not, here.  On the
    oldest point at 84, point 3's twin or the rider's g6 point at 420, the check is True
    on the shipped model; on a model read for the case, the cell of :data:`FLOORS` takes
    its own formula but NaN at one month or one age, a recursion's in the frame's last
    month, which no other month reads, and every other key the shipped point's sweep cached
    is asserted the shipped value, bit for bit and in type, so that the check's False is
    the NaN's alone; where the cell's own recursion carries the NaN on (the ledger's
    diagnoses), every key before the NaN's month is the shipped value.  Another cell may be
    given its own value by another route (:data:`FLOORS_NUMBERS`), so that the NaN reaches a
    bound by that one route alone.  Each call named is then NaN, but those, and the check is
    the bool False.
    """
    model = mx.read_model(model_path(SEC), name=_name("floor"))
    try:
        label = _label(model.Data.model_point_table(), *row)
        p = _point(model, label)
        assert p.cells[check]() is True
        _sweep_s(p)
        shipped = {args: p.cells[cell](*args) for args in _cached_args(p.cells[cell])}
        del p
        _release_all(model)
        model.Projection.cells[cell].formula = formula
        for other, other_formula in also.items():
            model.Projection.cells[other].formula = other_formula
        p = _point(model, label)
        nan_keys = [args for args, want in shipped.items()
                    if math.isnan(p.cells[cell](*args))]
        if carried is None:
            assert len(nan_keys) == 1, (cell, nan_keys)
        else:
            assert min(nan_keys) == (carried,), (cell, nan_keys)
        for args, want in shipped.items():
            if args not in nan_keys:
                got = p.cells[cell](*args)
                assert got == want and type(got) is type(want), (cell, args, got, want)
        for name, arg in calls:
            arg = p.proj_len() - 1 if arg == "last" else arg
            value = p.cells[name](arg)
            if (case, name, arg) in FLOORS_NUMBERS:
                assert not math.isnan(value), (name, arg)
            else:
                assert math.isnan(value), (name, arg)
        assert p.cells[check]() is False
        del p
    finally:
        _release_all(model)
        model.close()


def _nan_on_the_books(t):
    """A residual NaN in the first month on the books, ``t_entry()``, and 0 in every
    other."""
    return float("nan") if t == t_entry() else 0.0               # noqa: F821


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month and 0 in every other."""
    return float("nan") if t == proj_len() - 1 else 0.0          # noqa: F821


# The checks and their residuals.
CHECKS = [(check, f"{check}_resid") for check in CHECK_CELLS]


@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(committed, check, resid):
    """Each check returns False where its residual is NaN in one month of its range, either
    end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4).

    A check is ``abs(resid) <= tolerance`` over every month of the frame, which no NaN
    passes; but no input the frame accepts gives most residuals a NaN, so each residual's
    formula is replaced, on a model read for the test, by one that is NaN in one month and 0
    in every other: the first month on the books, then the frame's last month.  On every
    committed point the residual is NaN in that month and no other of the frame, and the
    check is the bool False each time, where the committed pass found it True with its own
    formula.  A check that asked whether any residual was past its tolerance, ``not abs(r) >
    tol``, would pass NaN, and a loop that stopped a month short, or started one late, would
    pass the month it skips.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in (_nan_on_the_books, _nan_in_the_last_month):
            model.Projection.cells[resid].formula = formula
            labels = model.Data.model_point_table().index
            for key, label in zip(point_keys(model), labels):
                p = projection(model, key)
                months = list(range(p.proj_len()))
                assert committed[label]["checks"][check] is True, label
                month = p.t_entry() if formula is _nan_on_the_books else months[-1]
                where = (key, formula.__name__, month)
                assert month in months, where
                assert math.isnan(p.cells[resid](month)), where
                assert sum(math.isnan(p.cells[resid](t)) for t in months) == 1, where
                assert p.cells[check]() is False, where
                del p
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The committed pass
#
# The committed model swept whole would hold some 2.3 million cached values, about 190 a
# month over its 11,930 rows (the module docstring's *Memory*), so one pass sweeps each
# committed point once, cold, and keeps what the tests over the committed points read: its checks, its two reports, where its count fails to roll
# forward, and, on the rows the run compares, where it departs from its S point.  The
# tests assert on the record.


class _Pass(dict):
    """The committed pass's record: ``{point_id: entry}``, with ``cold``, what the first
    calls on the model just read met."""
    cold = None


def _s_point(table, label):
    """The point_id of S's point that committed row ``label`` was generated from."""
    policy = table.at[label, "source_policy_id"]
    (s_point,) = table.index[(table["row_kind"] == "twin")
                             & (table["policy_id"] == policy)].tolist()
    return s_point


def _roll_faults(p):
    """Where SEC point ``p``'s count fails to roll forward, a line a fault (T4).

    At every ``t`` of the frame the count weighting month ``t``, ``pols_if_at(t,
    BEF_DECR)``, less the count carried into ``t + 1``, ``pols_if_at(t + 1, BEF_NB)``, is
    the month's deaths, lapses, voids and maturities, to 1e-12 of the larger of the count
    and 1; and the count carried is exactly the end-of-month count, ``pols_if_at(t,
    AFT_DECR)``.  The count carried into ``t = proj_len()`` is 0.0, the survivors of the
    frame's last row, the 만기 instant, having matured there; and ``result_pols()`` sets the
    same movement out row by row, in :data:`RESULT_POLS`'s columns, row 0 opening from
    ``pols_if_init()``, its deaths and lapses beside the void and the maturity, which S's
    report leaves out.
    """
    found = []
    bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
    tol = 1e-12 * max(p.policy_count(), 1.0)
    end = p.proj_len()
    for t in range(end):
        out = p.pols_death(t) + p.pols_lapse(t) + p.pols_void(t) + p.pols_maturity(t)
        moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
        if not abs(moved - out) <= tol:
            found.append(f"t = {t}: {moved!r} left, the outflows {out!r}")
        if p.pols_if_at(t, aft) != p.pols_if_at(t + 1, bef_nb):
            found.append(f"t = {t}: AFT_DECR is not the count carried")
    if not p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end):
        found.append(f"the count carried into t = {end} is not 0.0")
    if not (p.pols_if_at(end - 1, aft) == 0.0
            and p.pols_maturity(end - 1) == p.pols_if(end - 1)):
        found.append("the 만기 row's count does not mature")
    pols = p.result_pols()
    if list(pols.columns) != RESULT_POLS or list(pols.index) != list(range(end)):
        found.append(f"result_pols is {list(pols.columns)} over {len(pols)} rows")
    else:
        left = pd.Series([p.pols_void(t) + p.pols_maturity(t) for t in range(end)],
                         index=pols.index)
        carried = (pols["pols_if"] - (pols["pols_death"] + pols["pols_lapse"])
                   - left).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        if not ((pols["pols_if"] - expected).abs() <= tol).all():
            found.append("result_pols does not roll forward")
    return found[:20]


def _compared(table, label):
    """Whether the pass compares committed row ``label`` with its S point: the core's rows
    by default, and every row with the full grid."""
    return label in CORE_POINTS or SEC_FULL


def _representation(p, parameterless):
    """What the C step's representation tests read of a committed point the pass has swept,
    from its own cells: ``{"claims": [(t, kinds, total)], "loops": [(t, cell, got, want,
    back)], "types": {cell: type name}}``.

    The seven kinds and their total, ``ALL``, in every month of the frame and the month
    after it; each cohort loop of :data:`LOOPS` in every month of the frame on a point with
    the annuity, its value, its terms chained in ``LTC_KR_S``'s order and in the reverse
    (:func:`_loop_terms`), the ledger check's as ``ann_count`` less its rebuild; and the
    type of each parameterless cell of ``parameterless``, the reporting cells apart.  Read
    after the sweep, so every value is one the point has cached, or a month outside cover.
    """
    kinds = [_code(p, kind) for kind in KINDS]
    total = _code(p, "ALL")
    claims = [(t, tuple(p.claims(t, kind) for kind in kinds), p.claims(t, total))
              for t in range(p.proj_len() + 1)]
    loops = []
    if p.annuity_on():
        for t in range(p.proj_len()):
            for cell in LOOPS:
                terms = _loop_terms(p, cell, t)
                if cell == "check_ann_ledger_resid":
                    want = p.ann_count(t) - _chained(terms)
                    back = p.ann_count(t) - _chained(terms[::-1])
                else:
                    want, back = _chained(terms), _chained(terms[::-1])
                loops.append((t, cell, p.cells[cell](t), want, back))
    types = {name: type(p.cells[name]()).__name__ for name in parameterless}
    return {"claims": claims, "loops": loops, "types": types}


@pytest.fixture(scope="module")
def committed(sec_model):
    """Each committed point swept once, cold, and released; what the tests read of it.

    First ``duration_mth(500)`` is asked of the anchor's twin on the model just read, and
    the keys it leaves in ``duration_mth`` kept (D3).  Then every committed point is swept
    (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks) under a
    recursion limit lowered to :data:`CALL_DEPTH`, whatever that raises kept rather than
    raised (R2); the counts at every timing are evaluated over the frame, what the C
    step's representation tests read of it is taken (:func:`_representation`), its
    roll-forward is read (:func:`_roll_faults`), and on the rows :func:`_compared` names,
    the point is compared with its S point from its month on (:func:`_continues_s`), S's
    point swept once for all its rows and released after them.  The points are taken
    grouped by S point, each released once read.  Returns a :class:`_Pass`.
    """
    model = sec_model
    table = model.Data.model_point_table()
    record = _Pass()
    reporting = reporting_cells(SEC, model.Projection)
    parameterless = sorted(name for name, cell in model.Projection.cells.items()
                           if not cell.parameters and name not in reporting)
    first = _row(model, "twin", 1, 0)
    record.cold = {"duration_mth(500)": first.duration_mth(500),
                   "keys": list(first.cells["duration_mth"].keys()), "deep": []}
    del first
    _release(model, _row_key(model, "twin", 1, 0))
    s = mx.read_model(model_path(TWIN), name=_name("pass_s"))
    order = sorted(table.index, key=lambda label: (_s_point(table, label), label))
    held = None
    limit = mx.get_recursion()
    try:
        for label in order:
            key = _key(model, label)
            p = projection(model, key)
            entry = {"checks": None}
            mx.set_recursion(CALL_DEPTH)
            try:
                entry["checks"] = {name: value for name, value in sweep(p).items()
                                   if name.startswith("check_")}
            except Exception as err:            # kept, so every point is swept
                record.cold["deep"].append(f"point {label}: the sweep raised "
                                           f"{_raised(err)}")
            finally:
                mx.set_recursion(limit)
            _sweep_s(p)
            entry["frames"] = {name: p.cells[name]() for name in ("result_cf",
                                                                  "result_pols")}
            entry["representation"] = _representation(p, parameterless)
            entry["roll"] = _roll_faults(p)
            entry["vs_s"] = None
            if _compared(table, label):
                s_point = _s_point(table, label)
                if held != s_point:
                    if held is not None:
                        _release(s, _key(s, held))
                    _sweep_s(_point(s, s_point))
                    held = s_point
                s_proj = _point(s, s_point)
                month = int(table.at[label, "source_mth"])
                entry["vs_s"] = _continues_s(s_proj, p, month)
                if month == 0:
                    entry["s_pols"] = s_proj.result_pols()
                del s_proj
            record[label] = entry
            del p
            _release(model, key)
            gc.collect()
    finally:
        _release_all(s)
        s.close()
    return record


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(committed):
    """D3 and R2's recursions, on the committed model as the pass first swept it, cold.

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate it
      at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow.  A backward recursion over the frame, through ``t + 1``, opens a chain
      as long as the frame, which a compiled model would run on the C stack (F7), and fails
      here.
    """
    assert committed.cold["duration_mth(500)"] == 500
    assert committed.cold["keys"] == [500]
    assert not committed.cold["deep"], (f"under a recursion limit of {CALL_DEPTH}: "
                                        f"{committed.cold['deep']}")
    assert set(committed) == set(_committed().index)


def test_the_count_rolls_forward_through_new_business_and_decrements(committed):
    """The count leaves month t by its deaths, lapses, voids and maturities, on every
    committed point, and every check closes (T4).

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t`` less the count carried into ``t + 1`` is the month's four outflows, the count
    carried is exactly the end-of-month count, and nothing is carried past the 만기
    instant, where every survivor matures (:func:`_roll_faults`); ``result_pols`` sets the
    movement out row by row.  And each of the six checks is the bool True.
    """
    for label, entry in committed.items():
        assert entry["roll"] == [], (label, entry["roll"])
        assert entry["checks"] is not None, label
        failed = [c for c in CHECK_CELLS if entry["checks"][c] is not True]
        assert not failed, (label, failed)


def test_result_pols_is_s_report_with_the_new_business_beside_it(committed):
    """``result_pols`` is ``LTC_KR_S``'s report with ``pols_new_biz`` beside the count.

    On the twins the pass compares, S's report is SEC's without its ``pols_new_biz``
    column, bit for bit, and the new business is the count at ``t = 0`` and 0.0 after it:
    the twin is issued at the valuation date.  The full grid compares every twin.
    """
    table = _committed()
    twins = [label for label, entry in committed.items() if "s_pols" in entry]
    assert twins or not SEC_FULL
    for label in twins:
        mine = committed[label]["frames"]["result_pols"]
        theirs = committed[label]["s_pols"]
        assert list(mine.columns) == RESULT_POLS
        assert frame_mismatches(theirs, mine.drop(columns="pols_new_biz"), rtol=0,
                                atol=0) == [], label
        assert mine["pols_new_biz"].tolist() == (
            [float(table.at[label, "policy_count"])] + [0.0] * (len(mine) - 1)), label


@pytest.mark.parametrize("grid", GRIDS)
def test_the_committed_rows_continue_their_s_points(committed, grid):
    """Every committed row continues its S point from its month on, in every cell but the
    expense inflation, which runs on the valuation clock by design (D7).

    The splice's comparison at the shipped References (:func:`_continues_s`): each row the
    generator restated in force, or issued later, is S's projection from its month on, to
    1e-9 relative with no absolute floor but on the residuals and, at the rider's bound at
    the valuation date, the rider's first diagnoses and what they reach
    (:data:`AT_THE_BOUND`).  The default run compares :data:`CORE_POINTS`; the full grid
    every row.
    """
    rows = [label for label in _committed().index if _on_grid(grid, label)]
    for label in rows:
        assert committed[label]["vs_s"] == [], (label, committed[label]["vs_s"])


# What T4 multiplies policy_count and the cohorts' counts by: not a whole number, because a
# count of policies need not be one, so that a flow which read the count as whole policies
# would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value: net_cf, premiums less outgo, and the healthy count
# before its decrements, the count less the month's certifications.
CANCELLING = frozenset({"net_cf", "pols_healthy_mid"})


def _scaled_cohorts(cohorts, factor):
    """``cohorts`` with each cohort's live and paid lives times ``factor``, a blank paid
    cell left blank, and each amount as it is."""
    return cohorts.assign(ann_live_init=factor * cohorts["ann_live_init"],
                          ann_paid_init=factor * cohorts["ann_paid_init"])


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(sec_model, tmp_path,
                                                                     grid):
    """``policy_count`` and the cohorts' counts are weights: 2.5 times them, 2.5 times every
    flow, the same per policy (T4).

    The committed table and cohorts, and a copy with every count multiplied by
    :data:`COUNT_FACTOR`, ``policy_count`` and each cohort's live and paid lives, are each
    read at the shipped References.  On every point ``result_cf`` and the counts of
    ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps.  ``result_pols``'s values per policy, :data:`PER_POLICY`, are the committed
    table's exactly.  So is every other cell of :data:`COUNTED`, at every argument the sweep
    of the committed table's point cached, :data:`CANCELLING`'s to 1e-12 of their largest
    magnitude on the point: the count at each timing, the claims of each kind, the
    instalments and their tests among them, and the residuals to their floor, a tenth of the
    scaled point's check tolerance (:func:`_floor`).  And every cell outside
    :data:`COUNTED`, every ``*_frac`` share, the cohorts' amounts and survivals, the
    account, the surrender value, every rate, both clocks and the flags, agrees bit for bit
    at every argument that sweep cached.  The sweep is the reports' and the checks', then
    every cell of a month at every month of the frame (``kr_sec_support.full_sweep``), so
    that a count no report reads, the voids and the rider's diagnoses among them, is
    compared too.  So a flow that dropped the count, or read it as whole policies, fails,
    and so does a share or a value per policy that read it, and an instalment that read the
    cohorts' lives as shares of the count.  The default run takes :data:`CORE_POINTS`, on
    which each counted cell but the residuals is nonzero somewhere, and the full grid the
    other committed points.
    """
    table = _committed()
    scaled = mx.read_model(_sec_inputs(
        tmp_path, table.assign(policy_count=COUNT_FACTOR * table["policy_count"]),
        cohorts=_scaled_cohorts(_committed_cohorts(), COUNT_FACTOR)), name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for label in table.index:
            if not _on_grid(grid, label):
                continue
            one, many = _point(sec_model, label), _point(scaled, label)
            sweep(one)
            _sweep_s(one)
            full_sweep(one)
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in PER_POLICY]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (label, report, list(bad[bad].index))
                rates = [c for c in b.columns if c in PER_POLICY]
                assert d[rates].equals(b[rates]), (label, report)
            for name in counted:
                floor = _floor(many, name) if name in RESIDUALS else 0.0
                keys = _cached_args(one.cells[name])
                wants = [COUNT_FACTOR * one.cells[name](*args) for args in keys]
                largest = max((abs(w) for w in wants), default=0.0)
                for args, want in zip(keys, wants):
                    got = many.cells[name](*args)
                    scale = largest if name in CANCELLING else abs(want)
                    assert abs(got - want) <= floor + 1e-12 * scale, (
                        label, name, args, got, want)
                    if want != 0.0 and name not in RESIDUALS:
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == [], label
            del one, many
            _release(sec_model, _key(sec_model, label))
            _release(scaled, _key(scaled, label))
    finally:
        _release_all(scaled)
        scaled.close()
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_million_policies(tmp_path, grid):
    """The checks scale their tolerances with the policies, and close at 1e7 (T4).

    A residual is rounding on that many lives, so each check whose residual carries a
    count holds it to ``roll_fwd_tol`` times ``max(policy_count(), 1)``, the annuity
    ledger's to ``roll_fwd_tol`` times ``max(policy_count() + ann_held_init(), 1)``, and
    ``check_net_cf`` to ``val_tol`` times the same, where ``LTC_KR_S``'s tolerances are
    absolute (§6.6): at the counts the other tests use, one policy or less, the two are
    one.  So every committed point is projected from a copy where each counts ten million
    policies, its cohorts' lives scaled with it: every check closes on each, and on some
    point the largest roll-forward residual exceeds its unscaled tolerance, so the scaling
    is what closes it.  The default run takes :data:`CORE_POINTS`, and the full grid the
    other committed points.
    """
    table = _committed()
    cohorts = _committed_cohorts()
    factor = 1e7 / cohorts["point_id"].map(table["policy_count"])
    cohorts = cohorts.assign(ann_live_init=factor * cohorts["ann_live_init"],
                             ann_paid_init=factor * cohorts["ann_paid_init"])
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7),
                                      cohorts=cohorts), name=_name("ten_million"))
    past = set()
    try:
        for label in table.index:
            if not _on_grid(grid, label):
                continue
            p = _point(model, label)
            assert p.policy_count() == 1e7
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (label, check)
            frame = range(p.proj_len())
            resid = ("check_pols_roll_fwd_resid", "check_ann_ledger_resid")
            if max(abs(p.cells[r](t)) for r in resid for t in frame) > p.roll_fwd_tol:
                past.add(label)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()
    assert past, "no point's roll-forward residual passes its unscaled tolerance"


def test_the_annuity_checks_scale_with_the_lives_carried_in(tmp_path):
    """The annuity ledger's and the statement's tolerances scale with the cohorts' lives
    carried in, ``ann_held_init()``, beside the count (§6.6; KRLIB-SEC-PLAN.md §9 item 13).

    Inside the guarantee a cohort's paid lives are its certified lives, the dead among them,
    which a heavy lapse table can make many times the count left in force: ``Data`` bounds
    them below by the live lives and nowhere above.  So the anchor at 16 is read with its
    paid lives 1e12 times the committed ones, a million times its count, its live lives and
    its count as they are: every check closes, and in some month the ledger's residual passes ``roll_fwd_tol``
    times ``max(policy_count(), 1)``, and the statement's ``val_tol`` times it, so that the
    cohorts' lives in each tolerance are what close them.
    """
    label = _label(_committed(), "derived", 1, 16)
    cohorts = _committed_cohorts()
    mine = cohorts["point_id"] == label
    cohorts = cohorts.assign(ann_paid_init=cohorts["ann_paid_init"].where(
        ~mine, 1e12 * cohorts["ann_paid_init"]))
    model = _read_edited(tmp_path, lambda t: t, cohorts=cohorts)
    try:
        p = _point(model, label)
        assert p.ann_held_init() > 1e6 * p.policy_count()
        for check in CHECK_CELLS:
            assert p.cells[check]() is True, check
        frame = range(p.proj_len())
        unscaled = max(p.policy_count(), 1.0)
        assert max(abs(p.check_ann_ledger_resid(t)) for t in frame) > p.roll_fwd_tol * unscaled
        assert max(abs(p.check_net_cf_resid(t)) for t in frame) > p.val_tol * unscaled
        del p
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On each kind of committed row: the anchor's twin, issued at ``t = 0``; the anchor in
    force 240 months; and the 180-day point issued 13 months on.  ``duration_mth(t)`` is
    ``duration_mth_init() + t``, an int; ``t_entry()`` is 0 on a point in force or issued
    now and ``-duration_mth_init()`` on one issued later; the frame runs from the valuation
    date to the 만기 instant, ``end_mth() - duration_mth_init()`` months, ``end_mth()``
    the policy months from issue to it and the instant's own; and the policy year and the
    attained 만나이 read the policy clock, the age stepping on the policy's own
    anniversaries, which on the point in force fall on the valuation date's.  The frame's
    rows are each active, the last the 만기 instant alone, outside cover.
    """
    table = sec_model.Data.model_point_table()
    for kind, s_point, month, entry, frame in (("twin", 1, 0, 0, 601),
                                               ("derived", 1, 240, 0, 361),
                                               ("future", 9, -13, 13, 554)):
        label = _label(table, kind, s_point, month)
        p = _point(sec_model, label)
        d0 = p.duration_mth_init()
        assert d0 == month and type(d0) is int
        assert [p.duration_mth(t) for t in (0, 1, 12)] == [d0, d0 + 1, d0 + 12]
        assert (p.t_entry(), p.proj_len()) == (entry, frame)
        assert p.end_mth() == 12 * (p.term_age() - p.issue_age()) + 1
        assert p.proj_len() == p.end_mth() - d0
        t = max(entry, 0)
        assert p.policy_year(t) == p.duration_mth(t) // 12 + 1
        assert p.age(t) == p.issue_age() + p.duration_mth(t) // 12
        last = frame - 1
        assert (p.is_active(last), p.in_cover(last)) == (True, False)
        assert (p.is_active(last - 1), p.in_cover(last - 1)) == (True, True)
        assert p.is_active(frame) is False
        if entry > 0:
            assert (p.is_active(entry - 1), p.is_active(entry)) == (False, True)
        del p
        _release(sec_model, _key(sec_model, label))


def test_expense_inflation_runs_on_the_valuation_clock(sec_model):
    """The maintenance expense inflates from the valuation date, every point alike (D7).

    ``inflation_factor(t)`` is ``(1 + 0.02)^(t // 12)`` on every point, whatever its
    duration: on the anchor in force 240 months as on its twin, so that a block's
    maintenance charge is in valuation-date won, the rate times that factor times the count
    in force.  ``LTC_KR_S`` inflates from issue, so its factor at its month 240 + t is
    ``1.02^((240 + t) // 12)``, and the committed rows depart from S there alone, by design
    (:data:`INFLATION_CELLS`).
    """
    table = sec_model.Data.model_point_table()
    twin, late = (_point(sec_model, _label(table, *row))
                  for row in (("twin", 1, 0), ("derived", 1, 240)))
    for t in (0, 11, 12, 13, 120):
        want = 1.02 ** (t // 12)
        assert twin.inflation_factor(t) == want == late.inflation_factor(t), t
        assert late.expenses(t) == late.expense_maint * want * late.pols_if(t), t
    del twin, late
    _release_all(sec_model)


def test_acquisition_and_the_initial_commission_are_paid_on_new_business_alone(sec_model):
    """The acquisition expense and the initial commission are paid on the policies issued
    in the month, ``pols_new_biz(t)``, and never on a point already in force (D4).

    On the anchor's twin both fall at ``t = 0``, the issue month, as S pays them; on the
    180-day point issued 13 months on at ``t = 13`` and nowhere before; and on every point
    in force they are 0 in every month, ``pols_new_biz`` being 0 there: its commission is
    the renewal commission alone, which starts at policy month 12 on the policy clock, so
    the anchor in force at 4 months pays none until ``t = 8``, and the point issued later
    pays none until its own policy month 12, ``t = 25``.
    """
    table = sec_model.Data.model_point_table()
    twin, early, future = (_point(sec_model, _label(table, *row)) for row in
                           (("twin", 1, 0), ("derived", 1, 4), ("future", 9, -13)))
    p0 = twin.premium_mth_pp()
    acq = twin.expense_acq_mths * p0
    assert twin.pols_new_biz(0) == 1.0 and twin.expenses(0) == (
        acq + twin.expense_maint * 1.0 * twin.pols_if(0))
    assert twin.commissions(0) == twin.comm_init_mths * p0 + 0.0
    assert future.pols_new_biz(13) == 1.0 and future.expenses(12) == 0.0
    assert future.commissions(12) == 0.0
    assert future.commissions(13) == future.comm_init_mths * future.premium_mth_pp() + 0.0
    assert future.commissions(24) == 0.0
    assert future.commissions(25) == 0.0 + future.comm_renewal_rate * future.premiums(25)
    assert future.premiums(25) > 0.0
    for t in range(0, 14):
        assert early.pols_new_biz(t) == 0.0
        assert early.expenses(t) == (0.0 + early.expense_maint * early.inflation_factor(t)
                                     * early.pols_if(t)), t
        assert early.commissions(t) == (0.0 + early.comm_renewal_rate * early.premiums(t)
                                        if t >= 8 else 0.0), t
    del twin, early, future
    _release_all(sec_model)


def test_the_contract_s_months_run_on_the_policy_clock(sec_model):
    """The 보장개시일, the 감액기간, the premium's end, the rider's wait and the 만기 read the
    policy clock (D3).

    The 180-day point in force 3 months is inside its 보장개시일 until policy month 6: its
    certifications are voids, refunded, until ``t = 2`` and claims from ``t = 3``, the first
    month the 간병연금 can start; it is inside its two-year 감액기간 until policy month 24,
    so its lump sum is reduced until ``t = 20``; and its 20년납 premium stops at policy
    month 240, ``t = 237``.  The oldest point at 120, its 10년납 ended, pays no premium from
    ``t = 0``.  The rider's g6 twin's first diagnoses are at its policy month 15, the first
    past ``dementia_wait_mths``, and its point in force 16 months diagnoses from ``t = 0``,
    its wait behind it on the policy clock and 15 months ahead on the valuation clock (the
    twin alone, where the two clocks coincide, held nothing of which clock the wait reads:
    finding 10 of M13's review).  And the anchor in force 600 months is at its 만기 instant,
    policy month 600, its count maturing there.
    """
    table = sec_model.Data.model_point_table()
    early = _point(sec_model, _label(table, "derived", 9, 3))
    assert [early.pols_void(t) > 0.0 for t in (0, 1, 2, 3)] == [True, True, True, False]
    assert [early.pols_entry_care(t) > 0.0 for t in (2, 3)] == [False, True]
    void = _code(early, "VOID")
    assert early.claims(2, void) == early.cum_prem_pp(3) * early.pols_void(2) > 0.0
    assert early.claims(3, void) == 0.0
    shrunk = 1.0 - (1.0 - early.red_fraction) * early.disease_share
    assert [early.red_factor(t) for t in (20, 21)] == [shrunk, 1.0]
    assert early.premiums(236) > 0.0 and early.premiums(237) == 0.0
    ended = _point(sec_model, _label(table, "derived", 6, 120))
    assert ended.premiums(0) == 0.0 and ended.pols_act(0) > 0.0
    rider = _point(sec_model, _label(table, "twin", 5, 0))
    assert [rider.dem_inc_rate_mth(t) > 0.0 for t in (14, 15)] == [False, True]
    waited = _point(sec_model, _label(table, "derived", 5, 16))
    assert waited.duration_mth(0) == 16 and waited.dem_inc_rate_mth(0) > 0.0
    at_end = _point(sec_model, _label(table, "derived", 1, 600))
    assert at_end.pols_maturity(0) == at_end.pols_if(0) > 0.0
    del early, ended, rider, waited, at_end
    _release_all(sec_model)


# The S point the claims' total test reads the order on: the rider's loaded point, whose
# twin pays every kind but the maturity in most months of its cover.
ALONE_POINT = 8


@pytest.mark.parametrize("grid", GRIDS)
def test_the_claims_total_is_s_sum_in_s_order(sec_model, grid):
    """``claims(t, ALL)`` is ``LTC_KR_S``'s ``claims(t, None)``, its left-to-right sum of
    the seven kinds, bit for bit (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

    A float sum depends on its order, so the total is held to S's, by ``float.hex``, on a
    twin of S's new business, in every month of its frame, and to its own seven kinds added
    in S's order, ``LUMP``, ``ANNUITY``, ``DEMENTIA``, ``DEATH``, ``LAPSE``, ``VOID`` and
    ``MATURITY``; and the order shows: on the rider's loaded twin, in some months the seven
    added another way part from it.  ``net_cf`` reads the total, and is S's.  By default the
    rider's loaded twin, :data:`ALONE_POINT`, which pays every kind but the maturity; with
    the full grid every other twin.  T1 holds the total on every twin too, as one of S's
    cells.
    """
    s = mx.read_model(model_path(TWIN), name=_name("claims_s"))
    bits, apart, compared = [], [], 0
    points = [p for p in S_POINTS if (p == ALONE_POINT) == (grid == "core")]
    try:
        for point in points:
            twin, sp = _row(sec_model, "twin", point, 0), _point(s, point)
            for t in range(twin.proj_len()):
                parts = [twin.claims(t, _code(twin, kind)) for kind in KINDS]
                ordered = parts[0]
                for part in parts[1:]:
                    ordered = ordered + part
                got, compared = twin.claims(t, _code(twin, "ALL")), compared + 1
                if not (got.hex() == ordered.hex() == float(sp.claims(t, None)).hex()
                        and twin.net_cf(t).hex() == float(sp.net_cf(t)).hex()):
                    bits.append(f"point {point}, t = {t}: {got!r}, S "
                                f"{sp.claims(t, None)!r}")
                if point == ALONE_POINT and math.fsum(parts[::-1]) != got:
                    apart.append(t)
            del twin, sp
            _release_all(sec_model)
            _release_all(s)
    finally:
        s.close()
    assert compared and not bits, bits[:10]
    assert apart or grid == "full"


# ---------------------------------------------------------------------------
# K14: the state read, not recomputed
#
# Each opening-state column is history: set at the valuation date by everything the
# policy met before it, at the References then in force.  A model that recomputed a column
# from today's References would pass the splice, since S and the splice recompute alike.
# So rows are read from S under References of their own and projected at the shipped
# References (UKLIB-SEC-PLAN.md K14): the anchor at 16 under a care-state mortality of 2
# and a 감액 of 0.3 on half the certifications, which moves the three compartments and
# every cohort's lives, and the frozen amounts of the cohorts certified inside the
# 감액기간; the anchor at 130 under the care-state mortality alone, which moves the paid
# lives of every cohort between its tests; the rider's loaded point at 181 under a
# dementia mortality of 1.5, which moves the rider's ledger; and the oldest point at 63
# under a 예정이율 of 3%, a 해약공제 ratio of 10 and a 해약공제기간 of 9 years, the basis
# fixed at issue, which moves the account and the 표준형 surrender value.
HISTORY_REFS = {
    (1, 16): {"care_mort_mult": 2.0, "disease_share": 0.5, "red_fraction": 0.3},
    (1, 130): {"care_mort_mult": 2.0},
    (8, 181): {"dem_mort_mult": 1.5},
    (7, 63): {"prem_int_rate": 0.03, "surr_chg_ratio": 10.0, "surr_chg_years": 9},
}


def _k14_label(table, s_point, month):
    """The ``point_id`` of the row generated from S point ``s_point`` at ``month`` under
    :data:`HISTORY_REFS`, the spec's ``derived_refs``."""
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == "derived")
                      & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)
                      & table["source_refs"].notna()].tolist()
    assert len(hit) == 1, f"K14 rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """The K14 rows of :data:`HISTORY_REFS`, read from S under their References with
    their cohorts, and the model reading them at the shipped References.  Returns
    ``(model, {(s_point, month): label})``."""
    root = tmp_path_factory.mktemp("history")
    s = mx.read_model(model_path(TWIN), name=_name("history_s"))
    try:
        table, companions = build_sec_table(_spec(derived_refs=HISTORY_REFS), s)
    finally:
        _release_all(s)
        s.close()
    built = table.set_index("point_id")
    labels = {row: _k14_label(built, *row) for row in HISTORY_REFS}
    folder = _sec_inputs(root, built, cohorts=companions[COHORTS])
    model = mx.read_model(folder, name=_name("history"))
    try:
        yield model, labels
    finally:
        _release_all(model)
        model.close()


class TestHistory:
    def test_each_column_is_read_by_value_and_in_each_of_its_readers(self, history,
                                                                      sec_model):
        """Each opening-state column, and each cohort, is read as the row holds it, and
        each reader reads it, at the shipped References (UKLIB-SEC-PLAN.md K14;
        KRLIB-SEC-PLAN.md §6.6).

        On each row of :data:`HISTORY_REFS`, projected at the shipped References: each
        compartment at ``t = 0`` is its column, and its count the count times it; the
        rider's ledger is ``pols_dem_init``, and the month's first diagnoses read the room
        it leaves; and each cohort of the companion is read by each of its readers, at the
        months it reads it (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 1): its
        paid lives by ``ann_carried`` in every month before its next survival test, and its
        live lives times the care-state survival from the valuation date from that test
        on, to its last instalment; the instalments of the month, ``ann_pay(t)``, as its
        frozen amount times what ``ann_carried`` carries, added to the month's new
        certifications in S's order, and the 간병연금 claim the same; the month's survival
        tests, ``ann_tests(t)``, as the live lives of the cohorts tested in the month times
        their survival; and the lives held at the valuation date, ``ann_held_init()``, as
        the paid lives where present and the live ones at a test month, in order of ``z``.
        Each column, and each cohort's live and paid lives and the amounts of the cohorts
        certified inside the 감액기간, differs from what the same S point carries at the same
        month under the shipped References, the committed row's, so a model that
        recomputed it would fail; and every check closes on each row.
        """
        model, labels = history
        shipped = sec_model.Data.model_point_table()
        shipped_cohorts = sec_model.Data.ann_cohorts()
        mine_cohorts = model.Data.ann_cohorts()
        moved = {(1, 16): ("pols_healthy_init", "pols_light_init", "pols_care_init"),
                 (1, 130): ("pols_healthy_init", "pols_light_init", "pols_care_init"),
                 (8, 181): ("pols_dem_init",),
                 (7, 63): ()}
        for (s_point, month), label in labels.items():
            p = _point(model, label)
            base = _point(sec_model, _label(shipped, "derived", s_point, month))
            for column in moved[(s_point, month)]:
                assert p.cells[column]() != base.cells[column](), (label, column)
            for frac, column in zip(("pols_healthy_frac", "pols_light_frac",
                                     "pols_care_frac", "pols_dem_frac"), STATE):
                assert p.cells[frac](0) == p.cells[column](), (label, frac)
            assert p.pols_care(0) == p.policy_count() * p.pols_care_init()
            assert p.pols_entry_dem_frac(0) == (
                (p.pols_if_frac(0) - p.pols_dem_init()) * p.dem_inc_rate_mth(0))
            window = p.ann_window()
            assert window == min(p.annuity_max_mths() - 1, month - p.wait_mths()), label
            for z in range(1, window + 1):
                held = mine_cohorts.loc[(label, z)]
                for column in COHORT_COLUMNS:
                    want = float(held[column])
                    got = p.cells[column](z)
                    assert got == want or (math.isnan(want) and math.isnan(got)), (
                        label, column, z)
                self._carried_by_each_reader(p, label, z)
            if (s_point, month) in ((1, 16), (1, 130)):
                theirs = shipped_cohorts.loc[_label(shipped, "derived", s_point, month)]
                ours = mine_cohorts.loc[label]
                assert (ours["ann_live_init"] != theirs["ann_live_init"]).all(), label
                paid = ours["ann_paid_init"].notna()
                assert (ours.loc[paid, "ann_paid_init"]
                        != theirs.loc[paid, "ann_paid_init"]).all(), label
            if (s_point, month) == (1, 16):
                reduced = mine_cohorts.loc[label].index > month - 12
                amounts = mine_cohorts.loc[label, "ann_amount_init"]
                theirs = shipped_cohorts.loc[_label(shipped, "derived", 1, 16),
                                             "ann_amount_init"]
                assert reduced.sum() == 9
                assert (amounts[reduced] != theirs[reduced]).all()
                assert (amounts[~reduced] == theirs[~reduced]).all()
            for t in (0, 1, 11, 12, 13):
                pay = 0.0
                for u in range(0, min(p.duration_mth(t), p.annuity_max_mths() - 1) + 1):
                    s = t - u
                    if s < p.t_entry():
                        z = p.t_entry() - s
                        if z <= window:
                            pay += p.ann_amount_init(z) * p.ann_carried(t, z)
                        continue
                    w = (1.0 if u < p.annuity_guar_mths()
                         else p.care_surv(s + 12 * (u // 12), 12 * (u // 12)))
                    pay += p.ann_amount_at(s) * p.pols_entry_care(s) * w
                assert p.ann_pay(t) == pay == p.claims(t, _code(p, "ANNUITY")), (label, t)
                tested = 0.0
                for k in range(1, p.annuity_max_mths() // 12):
                    s = t - 12 * k
                    if s < p.t_entry():
                        z = p.t_entry() - s
                        if z <= window:
                            tested += p.ann_live_init(z) * p.care_surv(t, t - p.t_entry())
                        continue
                    tested += p.pols_entry_care(s) * p.care_surv(t, t - s)
                assert p.ann_tests(t) == tested, (label, t)
            held = 0.0
            for z in range(1, window + 1):
                test_month = z >= p.annuity_guar_mths() and z % 12 == 0
                held += p.ann_live_init(z) if test_month else p.ann_paid_init(z)
            assert p.ann_held_init() == held, label
            assert all(p.cells[c]() is True for c in CHECK_CELLS), label
            del p, base
            _release(model, _key(model, label))
            _release_all(sec_model)

    @staticmethod
    def _carried_by_each_reader(p, label, z):
        """Cohort ``z`` of point ``p``, as ``ann_carried`` carries it in each month of its
        instalments: its paid lives before its next test, its live lives times the
        care-state survival from the valuation date from it on, and none past its last."""
        last = p.annuity_max_mths() - 1 - z + p.t_entry()
        for t in range(p.t_entry(), min(last + 2, p.proj_len() - 1)):
            u = t - p.t_entry() + z
            if u > p.annuity_max_mths() - 1:
                want = 0.0
            elif u < p.annuity_guar_mths() or 12 * (u // 12) < z:
                want = p.ann_paid_init(z)
            else:
                a = 12 * (u // 12)
                want = p.ann_live_init(z) * p.care_surv(p.t_entry() + a - z, a - z)
            assert p.ann_carried(t, z) == want, (label, z, t)

    def test_the_basis_fixed_at_issue_is_the_point_s_and_continues_its_s_point(
            self, history, sec_model):
        """The 예정이율, the 해약공제 ratio and its years are the point's columns, read by
        every cell that reads them, and fixed at issue (KRLIB-SEC-PLAN.md §6.6, *Decided*
        4; K17).

        The oldest point's row at 63, read from S under a 예정이율 of 3%, a ratio of 10 and
        nine years, carries them in its columns, and projected at the shipped References,
        where this model has no such Reference, it is S's projection under its own
        References from its month on, in every cell but the expense inflation, which runs
        on the valuation clock (:func:`_continues_s`): the account, its run-off's anchor,
        the 표준형 charge, its surrender value and the death and lapse claims on them among
        them.  The committed row at 63 carries the shipped 2%, 13 and seven years, and its
        account and its charge part from this row's in every month the charge runs, so a
        model that read a Reference in place of a column, or a column in one reader alone,
        fails one or the other.  Each column is read by each of its readers: the 예정이율 by
        the accumulation factor, the ratio and the years by the charge.
        """
        model, labels = history
        label = labels[(7, 63)]
        p = _point(model, label)
        base = _point(sec_model, _label(sec_model.Data.model_point_table(), "derived", 7,
                                        63))
        assert (p.prem_int_rate(), p.surr_chg_ratio(), p.surr_chg_years()) == (0.03, 10.0,
                                                                                9)
        assert (base.prem_int_rate(), base.surr_chg_ratio(), base.surr_chg_years()) == (
            0.02, 13.0, 7)
        j = (1.0 + 0.03) ** (1.0 / 12.0) - 1.0
        assert p.prem_accum_factor(120) == (1.0 + j) * ((1.0 + j) ** 120 - 1.0) / j
        for t in range(0, 108 - 63):
            assert p.surr_chg_pp(t) == (10.0 * p.premium_mth_pp()
                                        * (1.0 - p.duration_mth(t) / 108)), t
            assert p.av_pp(t) != base.av_pp(t) and p.cv_pp(t) != base.cv_pp(t), t
        assert p.surr_chg_pp(108 - 63) == 0.0
        s = mx.read_model(model_path(TWIN), name=_name("history_basis_s"))
        try:
            for ref, value in HISTORY_REFS[(7, 63)].items():
                setattr(s.Projection, ref, value)
            s_proj = _point(s, 7)
            _sweep_s(s_proj)
            assert _continues_s(s_proj, p, 63) == []
            del s_proj
        finally:
            _release_all(s)
            s.close()
        del p, base
        _release(model, _key(model, label))
        _release_all(sec_model)


# Each code the contract takes and its members, every member of which a committed point
# holds, so that the committed pass projects it, every check True (KRLIB-SEC-PLAN.md
# §6.10, *Review and rework*, finding 3: a menu member no test accepts).  The contract's
# numbers are ranges, not menus (§6.6, *Decided* 7), each held at its edges by the edges
# tests and NOT_ISSUED.
MENUS = {"sex": ("M", "F"), "benefit_grade": GRADES,
         "cv_form": ("mijigeup", "half_during", "pyojun"),
         "lapse_form": ("mujihae", "pyojun"), "prem_mode": ("monthly",),
         "annuity_on": (True, False), "dementia_rider": (True, False)}


def test_every_menu_member_is_a_committed_point_that_projects(committed):
    """Each member of each code the contract takes is a committed point's, and projects
    with every check True, so that ``Data``'s codes refuse no member the contract sells
    (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 3).

    ``MALFORMED`` refuses a value outside each code; this holds every value on it: both
    sexes, the six 등급 gates, the three surrender forms, both lapse forms, the monthly
    premium, the annuity on and off and the rider on and off, each on a point the committed
    pass swept.
    """
    table = _committed()
    flags = {"annuity_on", "dementia_rider"}
    for column, members in MENUS.items():
        values = table[column]
        if column in flags:
            values = values.map(lambda v: {"True": True, "False": False}.get(str(v), v))
        assert set(values) == set(members), column
        for member in members:
            held = table.index[values == member].tolist()
            assert held, (column, member)
            for label in held:
                checks = committed[label]["checks"]
                assert checks and all(v is True for v in checks.values()), (column, label)


# ---------------------------------------------------------------------------
# The extract, the page, the runner and the docstrings


def _plain_extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`; its cohorts relabelled."""
    table, cohorts = _extract()
    return table.drop(columns=list(generated_columns(SPEC))), cohorts


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(committed, tmp_path,
                                                                 grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made
    each shipped row, and an administration extract carries none of them.  Read without
    them, and with every label changed, its cohorts' with it, every point projects what the
    committed pass recorded, in ``result_cf`` and ``result_pols``, to 1e-12: by default the
    core's points, and every point on the full grid.  On every shipped row in force
    ``source_mth`` equals ``duration_mth``, so a formula that read the one for the other
    would pass every test that leaves ``duration_mth`` as generated.
    """
    extract, cohorts = _plain_extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    model = mx.read_model(_sec_inputs(tmp_path, extract, cohorts=cohorts),
                          name=_name("extract"))
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    try:
        table = model.Data.model_point_table()
        assert list(table.index) == list(EXTRACT_LABELS)
        for label in _committed().index:
            if not _on_grid(grid, label):
                continue
            mine = _point(model, relabel[label])
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(committed[label]["frames"][report],
                                        mine.cells[report](), rtol=1e-12,
                                        atol=1e-12) == [], (label, report)
            del mine
            _release(model, _key(model, relabel[label]))
    finally:
        _release_all(model)
        model.close()


def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path):
    """``Data`` accepts a table without the columns nothing reads, and the page names them
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of the Close's first part*).

    The three columns that record where the generator took each shipped row from are read
    by no cell and no check: an extract without them reads and projects, and
    ``model-sec.md`` names each.  ``run_sec.py`` reads ``policy_id`` and the generator's
    columns where the table carries them.  ``LTC_KR_S``'s table has no note column.
    """
    unread = generated_columns(SPEC)
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    for column in unread:
        assert f"`{column}`" in page, column
    table = _committed().drop(columns=list(unread))
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("unread"))
    try:
        assert not set(unread) & set(model.Data.model_point_table().columns)
        assert len(_point(model, CORE_POINTS[1]).result_cf()) == 300
    finally:
        _release_all(model)
        model.close()


HEADER = ("LTC_KR_SEC - ganbyeong boheom (long-term-care insurance), KRW, monthly grid, man "
          "nai, t = 0 the valuation date")
ANCHOR = ("M40 (man nai), to man nai 90, 20-year pay, benefit grade g2 (1~2deunggeup), lump "
          "sum 10,000,000 KRW, ganbyeong yeongeum 500,000 / 300,000 KRW a month for up to "
          "120 months (12 guaranteed), no dementia rider, mijigeuphyeong (no surrender value "
          "while paying)")


def test_run_sec_prints_a_point(sec_model, committed):
    """The runner prints one point, saying where it came from (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "ganbyeong boheom", its monthly benefit "ganbyeong yeongeum", the end of cover
    "man-gi", the age basis "man nai", the grades as the tables' codes, amounts in KRW, as
    ``run.py`` prints ``LTC_KR_S``.  The numbers are the model's.  The anchor cell, the
    runner's default, with its lines at the valuation date, each asserted whole, and its
    first twelve rows of cash flows and counts, the committed pass's; the anchor in force 240
    months, with its opening state, its compartments, the rider's ledger and its cohorts;
    and the point issued 13 months on.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER, f"model point 1: LTC-000001 (S's LTC-000001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 601 months from the valuation date (t = 0..600); the frame ends at the "
        "man-gi instant, policy month 600"]
    frames = committed[1]["frames"]
    assert frames["result_cf"].head(12).round(2).to_string() in out
    assert frames["result_pols"].head(12).round(6).to_string() in out
    table = sec_model.Data.model_point_table()
    late = _label(table, "derived", 1, 240)
    p = _point(sec_model, late)
    lines = _run_sec(runner, str(late)).splitlines()
    assert lines[:5] == [
        HEADER, f"model point {late}: LTC-000001-M240 (S's LTC-000001 at its month 240) - "
                f"{ANCHOR}",
        f"at the valuation date: in force 240 months: policy year 21, man nai 60, "
        f"{p.pols_if(0):.6f} in force",
        "proj_len = 361 months from the valuation date (t = 0..360); the frame ends at the "
        "man-gi instant, policy month 600",
        f"opening state: healthy {p.pols_healthy_init():.6f}, light "
        f"{p.pols_light_init():.6f}, at the benefit grade {p.pols_care_init():.6f} of the "
        f"count; dementia rider paid 0.000000; ganbyeong yeongeum cohorts 119, "
        f"{p.ann_held_init():.6f} lives held"]
    del p
    _release_all(sec_model)
    future = _label(table, "future", 9, -13)
    assert _run_sec(runner, str(future)).splitlines()[2] == (
        "at the valuation date: to be issued at t = 13, 13 months after the valuation date")


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_the_block(committed, tmp_path, grid):
    """The runner prints the block (D8): a line for each point, in table order, its first
    twelve rows, which must be the points' frames summed row by row, as the committed pass
    recorded them, and those frames summed into projection years, each year's count the one
    in force in its first month.

    By default the runner runs beside a copy of the inputs holding the core's points,
    :data:`CORE_POINTS`, and their cohorts, the block's kinds, a point in force, a point
    issued later, the rider and the 보장개시일, 1,549 of the shipped block's 11,930 rows,
    13% of them; with the full grid it runs the shipped block, all 28 points.
    """
    table = _committed()
    if grid == "core":
        table = table.loc[list(CORE_POINTS)]
        folder = _sec_inputs(tmp_path, table, cohorts=_cohorts_for(table))
        runner = folder.parent / "run_sec.py"
        shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    else:
        runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner, "--block")
    assert out.splitlines()[:2] == [HEADER,
                                    "model points, t = 0 the valuation date for each:"]
    assert len([line for line in out.splitlines() if "; proj_len " in line]) == len(table)
    block = pd.concat([committed[label]["frames"]["result_cf"]
                       for label in table.index]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", block["pols_if"].groupby(years).first())
    assert annual.head(12).round(2).to_string() in out


# run_sec.py run as though it sat at /m/products/long_term_care, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/long_term_care/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changed nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root, beside
    ``products/``, so that lifelib and every ``lifelib.create()`` copy of the library build
    as the source repository does; at stage ``"E"`` it stopped there with the tool's message
    that the model had no ``sample_sec.py``, and from the C step on it builds and runs
    (:func:`test_run_sec_prints_the_compiled_model_as_it_prints_modelx`).  A product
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
    outside the parentheses of the column, ``ann_live_init`` of ``ann_live_init(z)``.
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
    """The rows of the RST simple tables in ``doc`` that put text between two columns,
    which docutils rejects, dropping the whole table from the page."""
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


# What only LTC_KR_S's docstrings may say: a reference into its Spaces, which the SEC pages
# would link to the wrong model; its clock, t counting policy months from issue and t = 0
# the first projected month; and its policy year and age read off t.
STALE = re.compile(r"~\.LTC_KR_S\.|``t`` counts \*\*policy months\*\*"
                   r"|``t = 0`` is the first projected month"
                   r"|policy month t\b|``t == 0``|``t // 12 \+ 1``|floor\(t / 12\)")


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read.  Each
    docstring, dedented as autodoc dedents it and its Sphinx roles read as plain
    interpreted text, is parsed here, and any warning or error is a fault.  docutils comes
    with the docs build, so the test is skipped where it is absent, and fails there under
    ``KRLIB_REQUIRE_DOCUTILS=1``.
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


def test_the_docstrings_describe_the_valuation_clock(sec_model):
    """The docstrings say what this model is, and none says what only LTC_KR_S is.

    Whitespace is collapsed first, so that a phrase split across a line break still
    matches.  The Projection docstring names the valuation date, BasicTerm_SE, the policy
    clock, the SEC table and its companion, and the 만기 instant.  The symbol map in it maps
    every cell running in force adds, which are exactly the cells ``LTC_KR_S`` lacks, and
    names nothing the model lacks.  No row of a simple table in any docstring puts text
    between two of its columns.  And no docstring says what :data:`STALE` matches.
    """
    s = mx.read_model(model_path(TWIN), name=_name("doc_s"))
    try:
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, COHORTS,
                       "만기"):
            assert phrase in flat["Projection"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s.Projection.cells))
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
        assert not stale, f"docstrings that describe LTC_KR_S: {stale}"
    finally:
        s.close()


def test_the_sec_model_reads_the_s_tables_in_place(sec_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's
    with ``model_point_file`` changed, to ``model_point_table_sec.csv``, and the
    companion's added, ``ann_cohorts_sec.csv``: an edit to a table reaches both models,
    and the two can never drift apart, ``av_table.csv`` among them, the one file the basis
    reads (KRLIB-SEC-PLAN.md §6.6, *Decided* 4).
    """
    s = mx.read_model(model_path(TWIN), name=_name("tables_s"))
    try:
        assert sec_model.Data.input_dir() == s.Data.input_dir()
        files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
        assert "av_table.csv" in files.values()
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "ann_cohorts_file": COHORTS}
    finally:
        s.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """``model_point_table_sec.csv`` and ``ann_cohorts_sec.csv`` are what LTC_KR_S and its
    table generate today (T6).

    Every row and column of both, the text cells and the opening state included:
    ``kr_sec_support.check_generated`` rebuilds them from S as it stands, writes them as the
    generator writes them, and compares the text, so that a change to S or to its table
    that the committed inputs do not follow fails here, and ``python tools/gen_sec_points.py
    LTC_KR_SEC --check`` says the same from the command line.  It reads S afresh, and runs
    alone.
    """
    assert check_generated(SEC) == []


# ---------------------------------------------------------------------------
# The C step's representation (KRLIB-SEC-PLAN.md §6.6, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing and a
# kind are int codes, and the claims total is a code of its own (R9, R12); the age-keyed
# basis is keyed by the whole age, the care-state survival by the month and the months
# survived, and the account's run-off by the policy month (R14, R15).  LTC_KR_S sums nothing
# with Python's sum: its claims total is a chain of +, kept in its order, and its cohort
# loops accumulate in its order, so no total here is a compensated loop, none parts from
# Python 3.11's, and no test of this module guards a sum's bits.  These tests hold the
# representation in modelx, with no compiler, in seconds: the compiled section after the
# fingerprint holds the compiled model to modelx on it.


def _chained(terms):
    """``terms`` added left to right, one IEEE addition at a time, as ``LTC_KR_S`` writes
    its claims total and its cohort loops: ``terms[0] + terms[1] + ...``, an empty chain
    0.0."""
    total = 0.0
    for i, x in enumerate(terms):
        total = x if i == 0 else total + x
    return total


def test_the_all_total_is_its_kinds_in_s_order_on_every_committed_row(committed):
    """``claims(t, ALL)`` is its row's seven kinds added in ``LTC_KR_S``'s order, bit for
    bit, on every committed row, in every month of its frame and the month after it.

    S adds its seven kinds with an explicit chain of ``+``, ``LUMP``, ``ANNUITY``,
    ``DEMENTIA``, ``DEATH``, ``LAPSE``, ``VOID`` and ``MATURITY``, left to right, not a
    ``sum``, and up to five are non-zero together (KRLIB-SEC-PLAN.md §6.6, *C*, *Sums*):
    so the total here is that chain, in that order, which is one IEEE addition at a time
    on every Python.  On every committed point, the twins, the rows in force with their
    cohorts and the rows issued later, as the committed pass read them
    (:func:`_representation`), the kinds non-zero together in a month are counted, the
    maturity being 0.0 in every month by the product's design, and three, four and five
    together must each occur, so that the count is no vacuous one; and the total is
    compared by ``float.hex`` with the row's own seven kinds chained in S's order, and in
    some month the same kinds chained in the reverse order must part from it, so that a
    total chained in another order fails here.  :func:`test_the_claims_total_is_s_sum_in_s_order`
    holds the total to S's on the twins, and the compiled model's C4 on the committed
    points holds the compiled chain to this one.
    """
    found, counts, apart = [], {n: 0 for n in range(8)}, 0
    for label in _committed().index:
        for t, values, total in committed[label]["representation"]["claims"]:
            counts[sum(v != 0.0 for v in values)] += 1
            if values[6] != 0.0:
                found.append(f"point {label}, t = {t}: the maturity is {values[6]!r}")
            in_order = _chained(values)
            if float(total).hex() != float(in_order).hex():
                found.append(f"point {label}, t = {t}: {total!r}, the kinds chained in "
                             f"S's order {in_order!r}")
            apart += float(_chained(values[::-1])).hex() != float(in_order).hex()
    assert counts[6] == counts[7] == 0 and all(counts[n] > 0 for n in (3, 4, 5)), counts
    assert apart > 0, "the kinds chained in reverse part from S's order in no month"
    assert not found, found[:10]


# The claims past the largest float: S point 1 and its twin at a count of 1e305, which
# Data accepts, every other column as committed, so that the lump sum and the annuity, the
# count times their amounts, pass the largest float in the months they pay (M2's review,
# finding 3; JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a total is held at an
# infinite total).
INFINITE_COUNT = 1e305


def _infinite_total_row():
    """S point 1's twin at :data:`INFINITE_COUNT`, as committed but for its count: a
    table of one row; a twin holds no cohort."""
    return _committed().loc[[1]].assign(policy_count=INFINITE_COUNT)


def test_the_all_total_is_s_total_at_an_infinite_total(tmp_path):
    """Where a kind passes the largest float, ``claims(t, ALL)`` is ``LTC_KR_S``'s
    ``claims(t)``, an infinity, in every month it pays one.

    The total is S's chain of ``+``, which an infinite kind takes to infinity, and so does
    an addition of finite kinds past the largest float, and a compiled chain must take it
    there too, not to NaN.  So on the twin of :func:`_infinite_total_row`, and on S's point
    at the same count, the total is compared with S's ``claims(t)`` in every month: by
    ``float.hex`` and by ``repr`` in each month either total is not finite, of which there
    must be some where a kind of the twin's is infinite and some where every kind is
    finite and the chain's addition passes the largest float, so that the case is the one
    it names; and to T1's 1e-9 in every other, where the twin is S's to T1's tolerance and
    no closer, its compartments summing in an order of their own.  On any Python: S's
    chain gives the infinity however ``sum`` adds.  The compiled section holds the
    compiled chain on the same row.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[1]].assign(
                                      pols_if_init=INFINITE_COUNT)),
                      name=_name("infinite_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _infinite_total_row(),
                                    cohorts=_committed_cohorts().iloc[0:0]),
                        name=_name("infinite"))
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        total = _code(p, "ALL")
        apart, infinite = [], {"a kind": 0, "the chain": 0}
        for t in range(sp.proj_len()):
            want, have = sp.claims(t), p.claims(t, total)
            if math.isfinite(want) and math.isfinite(have):
                if not _close(have, want):
                    apart.append(f"t = {t}: {have!r}, S {want!r}")
                continue
            kinds = [p.claims(t, _code(p, kind)) for kind in KINDS]
            infinite["a kind" if any(map(math.isinf, kinds)) else "the chain"] += 1
            if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"t = {t}: {have!r}, S {want!r}")
        assert all(infinite.values()) and not apart, (infinite, apart[:10])
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


def _loop_terms(p, cell, t):
    """The terms ``LTC_KR_S``'s loop of ``cell`` adds in month ``t`` on ``p``, in its
    order, each read from ``p``'s own cells, so that a loop of the model's that adds the
    same terms in another order parts from their chain.

    ``ann_count`` and ``ann_pay``: the cohorts certified in month ``t`` and each month
    before it, ``u`` from 0 up, the newest first, each its entrants times its weight, or,
    on a point in force, a cohort certified before the valuation instant the companion's,
    ``ann_carried(t, z)``, ``z = t_entry() - s``, the oldest last; ``ann_pay``'s each
    valued at its amount.  ``ann_tests``: the cohorts a year old, two years and on, ``k``
    from 1 up.  ``check_ann_ledger_resid``'s rebuild: the window's months ``s`` from the
    oldest up, in the other order.  Each in cover, on the annuity, as the cell reads it.
    """
    if not p.annuity_on() or not p.in_cover(t):
        return []
    guar, cap, entry, window = (p.annuity_guar_mths(), p.annuity_max_mths(), p.t_entry(),
                                p.ann_window())
    terms = []
    if cell in ("ann_count", "ann_pay"):
        for u in range(0, min(p.duration_mth(t), cap - 1) + 1):
            s = t - u
            if s < entry:
                z = entry - s
                if z <= window:
                    carried = p.ann_carried(t, z)
                    terms.append(carried if cell == "ann_count"
                                 else p.ann_amount_init(z) * carried)
                continue
            w = 1.0 if u < guar else p.care_surv(s + 12 * (u // 12), 12 * (u // 12))
            terms.append(p.pols_entry_care(s) * w if cell == "ann_count"
                         else p.ann_amount_at(s) * p.pols_entry_care(s) * w)
    elif cell == "ann_tests":
        if p.duration_mth(t) <= 0:
            return []
        for k in range(1, cap // 12):
            s = t - 12 * k
            if s < entry:
                z = entry - s
                if z <= window:
                    terms.append(p.ann_live_init(z) * p.care_surv(t, t - entry))
                continue
            terms.append(p.pols_entry_care(s) * p.care_surv(t, t - s))
    else:
        for s in range(max(t - p.duration_mth(t), t - cap + 1), t + 1):
            u = t - s
            if s < entry:
                z = entry - s
                if z <= window:
                    a = 12 * (u // 12)
                    terms.append(p.ann_paid_init(z) if u < guar or a < z
                                 else p.ann_live_init(z) * p.care_surv(entry + a - z, a - z))
            elif u < guar:
                terms.append(p.pols_entry_care(s))
            else:
                terms.append(p.pols_entry_care(s)
                             * p.care_surv(s + 12 * (u // 12), 12 * (u // 12)))
    return terms


# The four cohort loops, each with the value its terms chain to: the cell itself, or the
# ledger check's residual, ann_count less the rebuild.
LOOPS = ("ann_count", "ann_pay", "ann_tests", "check_ann_ledger_resid")


def test_the_cohort_loops_add_in_s_order(committed):
    """The four cohort loops are ``LTC_KR_S``'s, term for term and in its order, bit for
    bit (KRLIB-SEC-PLAN.md §6.6, *C*, *Sums*).

    ``ann_count``, ``ann_pay``, ``ann_tests`` and ``check_ann_ledger_resid``'s rebuild each
    accumulate their cohorts in a loop of their own, which a compiled cell runs as written:
    a loop that took the companion's cohorts first, or ran its months the other way,
    computes the same total to a rounding, which T1, T2 and the checks, each to a
    tolerance, cannot see.  So on every committed point that pays the annuity, the twins
    and the rows in force with their cohorts carried in, in every month of the frame, as
    the committed pass read them (:func:`_representation`), each loop is compared by
    ``float.hex`` with its terms chained in S's order (:func:`_loop_terms`), each term
    read from the point's own cells, the ledger check as ``ann_count`` less its rebuild;
    and in some month of each loop the same terms chained in the reverse order must part
    from it, so that a loop in another order fails here.
    """
    found, apart = [], {cell: 0 for cell in LOOPS}
    for label in _committed().index:
        for t, cell, got, want, back in committed[label]["representation"]["loops"]:
            if float(got).hex() != float(want).hex():
                found.append(f"point {label}: {cell}({t}) is {got!r}, its terms in S's "
                             f"order {want!r}")
            apart[cell] += float(back).hex() != float(want).hex()
    assert all(apart.values()), apart
    assert not found, found[:10]


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex; each benefit grade, g1 to g6; each surrender-value form; each
# lapse form; each module flag both ways; and the numbers LTC_KR_S reads with int, the issue
# age, the term, the payment period, the cap, the guarantee and the two windows, written as
# floats, which Data reads by value: a fraction Data refuses (Data's rule 8), so the decodes
# meet none.
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    *[(1, {"benefit_grade": g}) for g in GRADES],
    (1, {"cv_form": "mijigeup"}), (6, {"cv_form": "half_during"}), (7, {"cv_form": "pyojun"}),
    (1, {"lapse_form": "mujihae"}), (7, {"lapse_form": "pyojun"}),
    (4, {"annuity_on": True}), (1, {"annuity_on": False}),
    (5, {"dementia_rider": True}), (1, {"dementia_rider": False}),
    (1, {"issue_age": 45.0}), (1, {"term_age": 95.0}), (1, {"prem_period_years": 15.0}),
    (1, {"annuity_max_mths": 60.0}), (1, {"annuity_guar_mths": 24.0}),
    (9, {"wait_mths": 6.0}), (9, {"red_mths": 24.0}),
]

# The cells each decoded point is compared on, LTC_KR_S's own, which read the text or the
# number themselves, and their decodes here, each against S's reading of the text.
DECODING_CELLS = ("sex", "benefit_grade", "cv_form", "lapse_form", "prem_mode", "annuity_on",
                  "dementia_rider", "issue_age", "term_age", "prem_period_years",
                  "annuity_max_mths", "annuity_guar_mths", "wait_mths", "red_mths",
                  "lump_amount", "annuity_high", "annuity_low", "dementia_amount",
                  "uw_loading", "premium_mth_pp")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "grade_code": lambda s: GRADES.index(s.benefit_grade()) + 1,
           "cv_form_code": lambda s: ("mijigeup", "half_during", "pyojun").index(s.cv_form()),
           "is_level_lapse": lambda s: s.lapse_form() == "pyojun"}


def test_every_decode_is_ltc_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``LTC_KR_S``'s cells read it.

    Each case of :data:`DECODED` changes an S point in a copy of S's table and its twin, the
    committed row of the same label, alike in a copy of SEC's, every other column as
    committed: the columns the cases change are S's own, under the same names in both
    tables.  On each pair every cell of :data:`DECODING_CELLS` agrees exactly, in value and
    in type, the labels among them; each decode of :data:`DECODES` is S's comparison or
    index of the text, as an int or a bool; each number S reads with ``int``, the issue
    age, the term, the payment period, the cap, the guarantee and the two windows, written
    as a float, is S's ``int`` of its column; and the sex's row of the mortality array,
    ``sex_code()``, holds S's rate for that sex at every age of the table, at the age less
    the table's first, so that ``mort_rate_at_age`` is S's at every age a frame reads.  T1
    and the splice see these through the cells that use them, at the values their points
    carry; this sees every value, on its own.  No point is projected: each cell read is
    parameterless.
    """
    s_table, twins = _s_table(), _committed()
    s_rows, sec_rows = [], []
    for i, (base, changes) in enumerate(DECODED, start=1):
        for table, rows in ((s_table, s_rows), (twins, sec_rows)):
            row = table.loc[[_label(twins, "twin", base, 0) if table is twins else base]]
            row = row.assign(**changes)
            row.index = pd.Index([i], name="point_id")
            rows.append(row)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=pd.concat(s_rows)),
                      name=_name("decoded_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", pd.concat(sec_rows),
                                    cohorts=_committed_cohorts().iloc[0:0]),
                        name=_name("decoded"))
    found = []
    try:
        mort = s.Data.mort_table()
        array = sec.Data.mort_table_array()
        first, last = sec.Data.mort_age_first(), sec.Data.mort_age_last()
        for i, (base, changes) in enumerate(DECODED, start=1):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, i), _point(sec, i)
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
            del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    assert not found, found[:20]


# The assumption tables and the cohorts, which Data reads by their keys, each written in the
# reverse order of its lines: each array is the same, element for element.
REVERSED = (MORT, PREV, GRADE, INC, DEM, LAPSE, AV, COHORTS)


def _reversed_lines(file):
    """*file* beside the model with its lines in the reverse order, each cell as the file
    writes it, so that no number is read and written again: pandas' default parser can
    read a float, written again, as the float an ulp away (T4 keeps them so too)."""
    table = pd.read_csv(model_path(SEC).parent / file, dtype=str)
    return table.iloc[::-1].reset_index(drop=True)


def _arrays_from_the_tables(data):
    """Each ``Data`` array and parameter, rebuilt here from ``data``'s readers as
    ``LTC_KR_S``'s formulas read each value, by its keys: ``{cell: value}``."""
    sexes = ("M", "F")
    prev = data.prevalence_params()
    grades = data.grade_shares()
    ages = sorted(float(a) for a in grades.loc["g1"].index)
    inc = data.incidence_rates()
    dem = data.dementia_params()
    lapse = data.lapse_params()
    av = data.av_anchors()
    fractions = sorted(float(v) for v in av.index)
    width = max(len(inc.loc[s].index) for s in sexes)
    inc_ages = np.full((2, width), -1, dtype="int64")
    inc_rates = np.full((2, width), np.nan)
    for i, s in enumerate(sexes):
        held = sorted(int(a) for a in inc.loc[s].index)
        for k, a in enumerate(held):
            inc_ages[i, k] = a
            inc_rates[i, k] = (float(inc.loc[(s, a), "rate_g1"])
                               + float(inc.loc[(s, a), "rate_g2"]))
    share = np.full((7, len(ages)), np.nan)
    for g in range(1, 7):
        for k, a in enumerate(ages):
            share[g, k] = float(grades.loc[(f"g{g}", a), "share_ge"])
    return {
        **{name: np.array([float(prev.loc[(s, name), "value"]) for s in sexes])
           for name in ("prev_ceil", "prev_beta", "prev_x_mid")},
        "grade_band_count": len(ages), "grade_band_age": np.array(ages),
        "grade_share_array": share,
        "inc_table_count": np.array([len(inc.loc[s].index) for s in sexes], dtype="int64"),
        "inc_table_age": inc_ages, "inc_table_rate": inc_rates,
        **{name: float(dem.loc[name, "value"]) for name in ("dem_ceil", "dem_beta",
                                                             "dem_x_mid")},
        "dem_factor": np.array([float(dem.loc[f"dem_factor_{s.lower()}", "value"])
                                for s in sexes]),
        **{name: float(lapse.loc[name, "value"])
           for name in ("lapse_year1", "lapse_completion", "lapse_ultimate",
                        "lapse_level_std")},
        "av_count": len(fractions), "av_fraction": np.array(fractions),
        "av_ratio": np.array([float(av.loc[f, "av_ratio"]) for f in fractions]),
    }


def _cohort_arrays_from_the_file(data):
    """The three cohort arrays rebuilt from ``data.ann_cohorts()`` by its keys, ``(point,
    z)``, each ``z`` at its own column: ``{cell: array}``."""
    labels = list(data.model_point_table().index)
    cohorts = data.ann_cohorts()
    width = max([1] + [int(z) + 1 for _, z in cohorts.index])
    out = {name: np.full((len(labels), width), np.nan) for name in COHORT_COLUMNS}
    for (point, z), row in cohorts.iterrows():
        for name in COHORT_COLUMNS:
            out[name][labels.index(point), z] = row[name]
    return out


def test_each_array_is_its_table_read_by_its_keys(sec_model, tmp_path):
    """Each ``Data`` array is its table read by its keys, as ``LTC_KR_S`` reads each value,
    on the shipped tables and on the same tables written in the reverse order.

    ``Data`` places each value of an assumption table by its keys, a sex, a grade, a band
    age, an incidence age, a parameter's name or a run-off fraction, and each cohort by its
    point and ``z``, whatever the order of the file's lines: a placement by line, or one
    that sorted a key wrongly, gives a row of another sex, a share of another grade or a
    cohort of another point, which a test on the shipped files, written in key order, can
    miss.  So each array and parameter is held to its table as the readers give it, the
    value at each key as ``LTC_KR_S``'s formulas read it (:func:`_arrays_from_the_tables`,
    :func:`_cohort_arrays_from_the_file`), element for element, on the committed model and
    on a copy whose seven assumption tables and companion are written with their lines
    reversed, each cell as the file writes it (:data:`REVERSED`), where the arrays must be
    the committed ones, exactly; the shipped tables differ wherever a reader could take one
    key for another: the two sexes' logistics, dementia factors and incidence rates, each
    grade's shares, at each band but g6's, which is 1 at every band, the four lapse values
    and the four run-off anchors, and each cohort of a point from its others.  And
    ``Data``'s two numbers computed as ``LTC_KR_S`` computes them, each sex's sub-65
    gradient and the account's ratio at the run-off's fraction 0, are S's cells' floats, by
    ``float.hex``, on an S point of each sex.
    """
    want = _arrays_from_the_tables(sec_model.Data)
    cohorts = _cohort_arrays_from_the_file(sec_model.Data)
    model = mx.read_model(temp_inputs(tmp_path, model_path(SEC),
                                      edits={file: _reversed_lines(file)
                                             for file in REVERSED}),
                          name=_name("reversed"))
    found = []
    try:
        for data in (sec_model.Data, model.Data):
            for name, value in {**want, **cohorts}.items():
                got = data.cells[name]()
                same = (np.array_equal(got, value, equal_nan=True)
                        and np.asarray(got).dtype == np.asarray(value).dtype
                        if isinstance(value, np.ndarray)
                        else type(got) is type(value) and got == value)
                if not same:
                    found.append(f"{data.parent.name}: Data.{name}() is {got!r}, its table "
                                 f"read by its keys {value!r}")
        for name in (*want, *cohorts):
            a, b = sec_model.Data.cells[name](), model.Data.cells[name]()
            if not np.array_equal(a, b, equal_nan=True):
                found.append(f"Data.{name}() moves with its table's order")
    finally:
        model.close()
    s = mx.read_model(model_path(TWIN), name=_name("arrays_s"))
    try:
        for point, sex in ((1, 0), (2, 1)):
            sp = _point(s, point)
            assert ("M", "F").index(sp.sex()) == sex
            if sec_model.Data.sub65_gradient()[sex].hex() != float(sp.sub65_gradient()).hex():
                found.append(f"sub65_gradient of sex {sex}: "
                             f"{sec_model.Data.sub65_gradient()[sex]!r}, S "
                             f"{sp.sub65_gradient()!r}")
            if sec_model.Data.av_ratio_start().hex() != float(sp.av_ratio_at(0.0)).hex():
                found.append(f"av_ratio_start: {sec_model.Data.av_ratio_start()!r}, S "
                             f"{sp.av_ratio_at(0.0)!r}")
            del sp
    finally:
        _release_all(s)
        s.close()
    assert not found, found[:20]


# An incidence table on which the women hold two ages where the men hold three, so that the
# incidence arrays hold padding past the women's count: the female rates at 50 dropped.
def _women_at_two_ages(table):
    """*incidence_table.csv* without its female row at 50, its ages read as numbers or as the
    file writes them."""
    at_50 = pd.to_numeric(table["age"]) == 50
    return table[~((table["sex"] == "F") & at_50)].reset_index(drop=True)


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is NaN, or -1 for an age, and each array's reader keeps inside what its
    file holds, at both ends.

    ``Data`` tables the cohorts by point and ``z``, the grade shares by grade from row 1,
    and the disclosed incidence by sex and its rows, and pads what no file holds, as its
    docstring says, so that a read past a check, were one lost, would make every number
    after it NaN rather than another key's value: the cohorts at ``z`` 0, past a point's
    count and on a point holding none, NaN; the grade shares' row 0, NaN; and the incidence
    past a sex's count of ages, NaN, its ages -1, on a table whose women hold two ages
    where the men hold three (:func:`_women_at_two_ages`).  Inside, nothing is NaN but
    the paid lives the file holds blank, at a test month, where no formula reads them.  The
    mortality array is held from the table's first age and pads nothing
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`).

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader keeps to its array:
    each cohort's three readers answer 0.0 at ``z`` 0 and past the point's window, without a
    read, on a point in force holding the most cohorts, whose window ends at the array's
    last column, and on one holding fewer, past whose window the array runs on; and
    ``mort_rate_at_age`` refuses an age below the table's first and
    past its last, by name, on a table cut at 110, which every frame of the contract
    accepts.
    """
    data = sec_model.Data
    labels = list(data.model_point_table().index)
    held = data.ann_cohorts_count()
    blanks = data.ann_cohorts()["ann_paid_init"].isna()
    for name in COHORT_COLUMNS:
        array = data.cells[name]()
        assert array.shape == (len(labels), held.max() + 1), (name, array.shape)
        for i in range(len(labels)):
            assert np.isnan(array[i, 0]) and np.isnan(array[i, held[i] + 1:]).all(), (name, i)
            inside = np.isnan(array[i, 1:held[i] + 1])
            if name == "ann_paid_init":
                zs = [z for (p, z), blank in blanks.items() if p == labels[i] and blank]
                assert sorted(np.flatnonzero(inside) + 1) == sorted(zs), (i, zs)
            else:
                assert not inside.any(), (name, i)
    share = data.grade_share_array()
    assert np.isnan(share[0]).all() and not np.isnan(share[1:]).any()
    model = mx.read_model(temp_inputs(tmp_path / "women", model_path(SEC),
                                      edits={INC: _women_at_two_ages}),
                          name=_name("women"))
    try:
        assert list(model.Data.inc_table_count()) == [3, 2]
        assert model.Data.inc_table_age()[1, 2] == -1
        assert np.isnan(model.Data.inc_table_rate()[1, 2])
        assert not np.isnan(model.Data.inc_table_rate()[0]).any()
    finally:
        model.close()
    extract, cohorts = _extract()
    cut = {MORT: _dropped(lambda t: t["age"] > 110)}
    model = mx.read_model(_sec_inputs(tmp_path / "extract", extract, cut, cohorts),
                          name=_name("padded"))
    try:
        width = model.Data.ann_cohorts_count().max() + 1
        most = extract.index[extract["policy_id"] == "LTC-000001-M130"][0]
        fewer = extract.index[extract["policy_id"] == "LTC-000001-M16"][0]
        for label in (most, fewer):
            p = _point(model, label)
            window = p.ann_window()
            assert p.point_id() == label and 0 < window < width
            for cell in COHORT_COLUMNS:
                for z in sorted({0, window + 1, width - 1} - {window}):
                    assert p.cells[cell](z) == 0.0, (label, cell, z)
                assert p.cells[cell](window) == p.cells[cell](window) or cell == (
                    "ann_paid_init")
            first = model.Data.mort_age_first()
            for age in (first - 1, 111):
                _refused_exactly(lambda: p.mort_rate_at_age(age),
                                 f"point_id {label}: mort_table.csv has no rate at age "
                                 f"{age}")
            assert p.mort_rate_at_age(110) > 0.0 and p.result_cf() is not None
            del p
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


def test_the_disclosed_incidence_is_s_for_each_sex_on_a_table_that_moves_it(tmp_path):
    """A woman's and a man's disclosed incidence and its ratio are ``LTC_KR_S``'s at every
    age of the contract, bit for bit, on an incidence table whose sexes hold different ages
    (M14's review, finding 5; Term's C-step review, finding 5).

    ``Data`` tables the disclosed incidence by sex and row, its ages, its combined rate and
    each sex's count of ages, and :func:`disclosed_inc_at` scans the point's sex's row.  The
    shipped table gives both sexes the ages 40, 50 and 60, so a scan reading the other
    sex's ages or count reads the same numbers there.  On the table without the women's row
    at 50 (:func:`_women_at_two_ages`), which ``Data`` and ``LTC_KR_S`` both accept, the
    twins of S's first woman and first man are held to S's points, both cells at every whole
    age from ``issue_age_min`` to ``term_age_max``, by ``float.hex``, NaN to NaN: a scan
    that read the men's count runs into the women's padding, and one that read the men's
    ages interpolates between the wrong pair.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  edits={INC: _women_at_two_ages}), name=_name("inc_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(),
                                    {INC: _women_at_two_ages}), name=_name("inc_sec"))
    try:
        assert list(sec.Data.inc_table_count()) == [3, 2]
        table, found, sexes = sec.Data.model_point_table(), [], {}
        for s_point in s.Data.model_point_table().index:
            s_proj = s.Projection[s_point]
            if s_proj.sex() in sexes:
                continue
            sexes[s_proj.sex()] = s_point
            p = _point(sec, _label(table, "twin", s_point, 0))
            assert p.sex() == s_proj.sex()
            for x in range(sec.Projection.issue_age_min, sec.Projection.term_age_max + 1):
                for cell in ("disclosed_inc_at", "disclosed_inc_ratio_at"):
                    want, have = s_proj.cells[cell](float(x)), p.cells[cell](x)
                    if want.hex() != have.hex():
                        found.append(f"S point {s_point}, {cell}({x}): S {want!r}, "
                                     f"SEC {have!r}")
            del p
        assert set(sexes) == {"M", "F"}, sexes
        assert not found, f"{len(found)} apart, first: {found[:6]}"
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, from its first, and pads
    nothing below it (KRLIB-SEC-PLAN.md §4, *Decided at M2*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), it is the
    shipped table's array, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` and
    ``Data.mort_age_last()`` are the shipped ages moved; and the first point's frame is
    refused by name, as it was before, by ``proj_len()``'s refusal of a table that does
    not hold the contract's ages, its whole message held.  The compiled model's array and
    the first point's frame are held alike
    (:func:`test_the_compiled_mortality_array_is_held_from_the_table_s_first_age`).
    """
    shipped = sec_model.Data
    model = mx.read_model(temp_inputs(tmp_path, model_path(SEC),
                                      edits={MORT: _moved_mortality}),
                          name=_name("moved_mortality"))
    try:
        data = model.Data
        first, last = data.mort_age_first(), data.mort_age_last()
        assert (first, last) == (shipped.mort_age_first() + MOVED_AGES,
                                 shipped.mort_age_last() + MOVED_AGES)
        np.testing.assert_array_equal(data.mort_table_array(), shipped.mort_table_array())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf,
                         f"point_id {p.point_id()}: mort_table.csv holds ages {first} to "
                         f"{last}, where a frame of the contract reads every age from "
                         f"issue_age_min, 30, to term_age_max, 100")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the engine cells, the reports and Data's own cells read.  Every other Data cell is a
# vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "ann_cohorts", "mort_table", "prevalence_table",
           "prevalence_params", "grade_share_table", "grade_shares", "incidence_table",
           "incidence_rates", "dementia_table", "dementia_params", "lapse_table",
           "lapse_params", "av_table", "av_anchors")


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
    each vector is of R5's kind, int64 for ages, months, terms, codes, flags and counts of
    rows, float64 for counts of lives, amounts, rates, ratios and shares, as the table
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
    ``[point, z]`` those by the most cohorts a point holds and one, ``[sex, age]`` the two
    sexes by the mortality table's ages, its first to its last, ``[sex]`` the two sexes,
    ``[band]`` the grade shares' band ages, ``[grade, band]`` the six grades and a row 0 by
    them, ``[sex, row]`` the two sexes by the most incidence ages a sex holds,
    ``[anchor]`` the run-off's anchors, and ``scalar`` an int or a float, and the vector
    must have that shape.  The From column must name only columns of the table the vector
    reads, or their values, the model point table's where it names no file, and only files
    ``Data`` reads; and where it names one column of the model point table alone, as read or
    ``0/1``, the vector must be that column, element by element.  And the *Codes* table
    must list exactly the timings, the kinds and their total, each with the value the
    model's Reference of that name holds and the cell it is a code of.  A table the
    docutils build renders without a fault can still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    frames = {data.model_point_file: table, data.ann_cohorts_file: data.ann_cohorts(),
              data.mort_table_file: data.mort_table(),
              data.prevalence_file: data.prevalence_table(),
              data.grade_share_file: data.grade_share_table(),
              data.incidence_file: data.incidence_table(),
              data.dementia_file: data.dementia_table(),
              data.lapse_table_file: data.lapse_table(), data.av_table_file: data.av_table()}
    frames = {name: frame.reset_index() for name, frame in frames.items()}
    n = len(table)
    inc = data.incidence_rates()
    shapes = {"[point]": (n,), "[point, z]": (n, data.ann_cohorts_count().max() + 1),
              "[sex, age]": (2, data.mort_age_last() - data.mort_age_first() + 1),
              "[sex]": (2,), "[band]": (data.grade_band_count(),),
              "[grade, band]": (7, data.grade_band_count()),
              "[sex, row]": (2, max(len(inc.loc[s].index) for s in ("M", "F"))),
              "[anchor]": (data.av_count(),), "scalar": ()}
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
        named = re.findall(r"\*([\w.]+\.csv)\*", came)
        for file in named:
            if file not in frames:
                found.append(f"{name}: From names {file}, which Data does not read")
        sources = [frames[f] for f in named if f in frames] or [frames[data.model_point_file]]
        known = set()
        for frame in sources:
            known |= set(frame.columns) | {
                v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
                for v in frame[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0/1)?", came)
        if alone and not named:
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes] == [*TIMINGS, *KINDS, "ALL"], [c[0] for c in codes]
    for code, value, meaning in codes:
        cell = "pols_if_at" if code in TIMINGS else "claims"
        if int(value) != refs[code] or not meaning.startswith(f":func:`{cell}`"):
            found.append(f"*Codes*: {code} {value} {meaning!r}, the model's {code} "
                         f"{refs[code]}, a code of {cell}")
    assert not found, found


def test_every_parameterless_cell_returns_a_python_number(committed):
    """Every parameterless cell but the reporting ones returns a Python int, float or bool.

    R11: a ``Projection`` cell that reads a ``Data`` vector converts the element, ``int()``,
    ``float()`` or ``bool()``, so that modelx returns a Python number, as the compiled cell
    does, and not a numpy scalar, whose arithmetic and printing differ, and which C4
    compares as a kind of its own.  A conversion left out moves no number and still
    compiles, so it is asserted here: on every committed point, as the committed pass read
    it (:func:`_representation`), each parameterless cell outside
    :func:`kr_sec_support.reporting_cells` returns exactly an ``int``, a ``float`` or a
    ``bool``.
    """
    names = set(committed[1]["representation"]["types"])
    assert {"point_id", "sex_code", "grade_code", "cv_form_code", "is_level_lapse",
            "issue_age", "term_age", "duration_mth_init", "policy_count", "annuity_on",
            "dementia_rider", "prem_int_rate", "surr_chg_years", "sub65_gradient",
            "net_prem_ratio", "ann_window", "ann_held_init"} <= names, names
    found = [f"{label}: {name} {kind}" for label in _committed().index
             for name, kind in committed[label]["representation"]["types"].items()
             if kind not in ("int", "float", "bool")]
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


# The cells of the age-keyed basis, each keyed by the whole age it reads (the harness's
# _LTC_AGED), and the grade shares' three at the two grades the projection reads.
AGED_CELLS = frozenset({*_LTC_AGED, "share_ge_g1", "share_ge_gb", "share_slope_gb"})


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t``, and ``s`` on its size, to ``12 * (term_age_max -
    issue_age_min) + 1 + future_horizon_mth + 2``; the two 2-D caches of ``t`` and a code
    to the eight kinds' width, the wider; ``(t, k)`` to an outer size of its own, ``t``'s
    and one more, by ``12 * (instalments_max // 12 - 1) + 1``; ``(t, z)`` to
    ``instalments_max - 1 by instalments_max``; ``z`` to ``instalments_max``; ``x`` to
    ``term_age_max + 1``; and ``m`` to ``12 * (term_age_max - issue_age_min) + 1``.  Each
    2-D cache's outer size has one inner width, since gcc refuses two widths of one outer
    size and MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3,
    *Record -- M8*); and the codes are dense from 0, ints, as the caches index them.  A
    change to a bound or a size is derived again in the comment and here.  And each cell
    takes the parameters the comment sizes it by, read from the model's source: ``s`` the
    amount alone, ``(t, timing)`` and ``(t, kind)`` the count and the claims, ``(t, k)``
    the survival, ``(t, z)`` the cohorts' instalments, ``z`` the cohorts' three readers,
    ``x`` the age-keyed basis (:data:`AGED_CELLS`), ``m`` the account's two cells of a
    policy month, ``t`` every other cell with a parameter but the engine cells, which no
    size names, so that a cell renamed off its cache is held here as well as by C3 on a
    build.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (term_age_max - issue_age_min) + 1 + future_horizon_mth + 2",
                    "12 * (instalments_max // 12 - 1) + 1",
                    "instalments_max - 1 by instalments_max", "which is instalments_max",
                    "which is term_age_max + 1",
                    "which is 12 * (term_age_max - issue_age_min) + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, (*KINDS, "ALL")):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, oldest, cap = (proj["issue_age_min"], proj["term_age_max"],
                             proj["instalments_max"])
    t = 12 * (oldest - youngest) + 1 + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS) + 1)
    assert sizes == {"t": t, "s": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     ("t", "k"): (t + 1, 12 * (cap // 12 - 1) + 1),
                     ("t", "z"): (cap - 1, cap), "z": cap, "x": oldest + 1,
                     "m": 12 * (oldest - youngest) + 1}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (963, 8)
    engine = set(kr_registry.meta(SEC)["engine"])
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if (isinstance(node, ast.FunctionDef) and node.args.args
                and node.name not in engine):
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    cells = {"s": {"ann_amount_at"}, ("t", "timing"): {"pols_if_at"},
             ("t", "kind"): {"claims"}, ("t", "k"): {"care_surv"},
             ("t", "z"): {"ann_carried"},
             "z": {"ann_live_init", "ann_paid_init", "ann_amount_init"},
             "x": set(AGED_CELLS), "m": {"prem_accum_factor", "av_ratio_m"}}
    assert {key: names for key, names in taking.items() if key != "t"} == cells, taking
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    for key, names in cells.items():
        if key != "x":
            assert all(name in comment for name in names), names


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    in the last month of the longest cover, a point issued at 30 and covered to the
    100세만기, needs the limit the comment states in the export, every cell the last month
    and the closing time read bisected, and the reports and checks the sample runs in
    ascending ``t`` less, from a script's top level (measured at M14).  The limit is four
    times the first, rounded up to the thousand.  No build can tell a lower limit above the
    reports' need: a limit of 1,000 builds the same model.  So this holds the limit, read
    from the sample's code, to the value derived from its comment's need, and holds the call
    before the import of the export.  A change to the need is measured again and written in
    the comment.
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
# frame, whose cohorts go with its label (_not_held_cohorts); a timing and a kind no cell
# takes, each refused by the cell, as LTC_KR_S's are, ValueError and its message.  The point
# moved past its frame is the anchor cell at its 만기 instant, point 16, moved a month on,
# where its frame has ended.
NOT_HELD_POINT = 16


def _past_its_frame(table):
    """The committed table with :data:`NOT_HELD_POINT` moved past its frame's end."""
    return _set("duration_mth", [NOT_HELD_POINT], 601)(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_frame(t).rename(index={NOT_HELD_POINT: 16.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [16.5] "
     "is not"),
    ("a label of 2**53", lambda t: _past_its_frame(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 9), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 9), "invalid kind"),
]


def _not_held_cohorts(cohorts):
    """The committed cohorts without the rows of :data:`NOT_HELD_POINT`, whose label the
    cases change: a cohort naming a label the table no longer holds is refused by
    ``Data.ann_cohorts``, which every point in force reads."""
    return cohorts[cohorts["point_id"] != NOT_HELD_POINT].reset_index(drop=True)


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor cell at its 만기 instant, the table's sixteenth row,
    moved past its frame, a refusal of ``proj_len()``'s, which meets the label's own first,
    its cohorts dropped with its label (:func:`_not_held_cohorts`).  A projection that names
    no point reads no label, and runs.  And a timing or a kind no cell takes is refused by
    the cell, as ``LTC_KR_S``'s are (:data:`NOT_HELD`), on point 1: compiled, a code past a
    cache raises ``IndexError`` instead, which the compiled refusal test holds.
    """
    cohorts = _not_held_cohorts(_committed_cohorts()) if edit is not None else None
    model = _read_edited(tmp_path, edit or (lambda t: t), cohorts=cohorts)
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 601
        del p
    finally:
        _release_all(model)
        model.close()


# A divisor the inputs the model accepts can bring to 0, as (case, the tables' edits, the
# References, the S point and the call that meets it), each at an age no frame of the
# contract reads, which proj_len() does not hold, asked of the cell itself: the prevalence
# rounding to 1 at 96 on a male table whose logistic stays below 1 to 90, under a
# term_age_max of 90, which the frame accepts with every age it reads short of it, divided
# by in both entry rates; the dementia prevalence the same, in the rider's rate; and the
# disclosed incidence underflowing to 0 at 100 on a male table that falls steeply from 50
# to 60, divided by in its ratio to the model's rate.  Each raises Python's own
# ZeroDivisionError, "float division by zero", in LTC_KR_S as here; compiled, where a
# division by a C double raises Cython's own words, "float division", the model checks each
# divisor first and raises Python's (USLIB-SEC-PLAN.md §7.3, *For M17 and later*, item 8;
# KRLIB-SEC-PLAN.md §6.1, *Record — M2*).  Data refuses the other divisors §6.6 names, a
# paying period of 0, a first-year lapse rate of 0, a disclosed rate of 0, a grade share of
# 0 and a 예정이율 whose monthly rate is 0; and the frame each prevalence rounding to 1 at an
# age of the contract.
def _prevalence_to_1_at_96(table):
    """*prevalence_table.csv* with the male logistic at a ceiling of 1, a slope of 11 and a
    midpoint of 92.5: below 1 to 95, its exponent 687.5 at 30, and 1 at 96."""
    return _prevalence("M", prev_ceil=1.0, prev_beta=11.0, prev_x_mid=92.5)(table)


def _dementia_to_1_at_96(table):
    """*dementia_table.csv* at a ceiling and factors of 1, a slope of 11 and a midpoint of
    92.5, as :func:`_prevalence_to_1_at_96`'s."""
    return _dementia(dem_ceil=1.0, dem_factor_m=1.0, dem_factor_f=1.0, dem_beta=11.0,
                     dem_x_mid=92.5)(table)


def _incidence_falling(table):
    """*incidence_table.csv* with the male combined rates 1e-300 at 40, 1 at 50 and 1e-150
    at 60: the gradient over 40 to 60 rises, and the graduation past 60 falls at a slope
    that underflows to 0 by 100."""
    rates = {40: 1e-300, 50: 1.0, 60: 1e-150}
    male = table["sex"] == "M"
    return table.assign(
        rate_g1=table["rate_g1"].where(~male, table["age"].map(rates)),
        rate_g2=table["rate_g2"].where(~male, 0.0))


ZERO_DIVISORS = [
    ("the prevalence at 1 in the direct entry rate", {PREV: _prevalence_to_1_at_96},
     {"term_age_max": 90}, 1, "inc_rate_direct_at", (96,)),
    ("the prevalence at 1 in the light entry rate", {PREV: _prevalence_to_1_at_96},
     {"term_age_max": 90}, 1, "inc_rate_light_at", (96,)),
    ("the prevalence at 1 in the disclosed ratio", {PREV: _prevalence_to_1_at_96},
     {"term_age_max": 90}, 1, "disclosed_inc_ratio_at", (96,)),
    ("the dementia prevalence at 1 in the rider's rate", {DEM: _dementia_to_1_at_96},
     {"term_age_max": 90}, 8, "dem_inc_rate_at", (96,)),
    ("the disclosed incidence underflowing to 0", {INC: _incidence_falling}, {}, 1,
     "disclosed_inc_ratio_at", (100,)),
]


@pytest.mark.parametrize("case, edits, refs, s_point, cell, args", ZERO_DIVISORS,
                         ids=[c[0] for c in ZERO_DIVISORS])
def test_a_divisor_the_inputs_bring_to_0_raises_python_s_zero_division(
        tmp_path, case, edits, refs, s_point, cell, args):
    """Each divisor the accepted inputs can bring to 0 raises what ``LTC_KR_S`` raises.

    ``LTC_KR_S`` raises ``ZeroDivisionError: float division by zero`` at each of
    :data:`ZERO_DIVISORS`, Python's words, where a compiled division by a C double raises
    Cython's, ``float division``.  So each divisor is checked before the division, and
    raises Python's words in both engines: here S and this model, each read on the same
    edited tables, this model under the References too, must raise the same error on the
    twin of the S point, through the same call; and the twin's frame must be accepted, its
    report closing every check, so that the input is one the model accepts.  The compiled
    refusal test holds the compiled model to the same.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("zero_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), edits=edits),
                        name=_name("zero"))
    try:
        for ref, value in refs.items():
            setattr(sec.Projection, ref, value)
        twin = _row(sec, "twin", s_point, 0)
        assert twin.result_cf() is not None
        assert all(twin.cells[c]() is True for c in CHECK_CELLS), case
        outcomes = []
        for proj in (_point(s, s_point), twin):
            try:
                proj.cells[cell](*args)
                outcomes.append("returned")
            except Exception as err:            # the outcome compared
                outcomes.append(_raised(err))
        assert outcomes == ["ZeroDivisionError: float division by zero"] * 2, outcomes
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# A power an input the model accepts pushes past the largest float, as (case, the tables'
# edits, the References, the S point and the call that meets it): expense inflation of 1e20
# a year, past it at t = 192, (1e20)^16, through the twin's report too; and the logistics'
# and the disclosed incidence's exponentials at an age no frame of the contract reads,
# which proj_len() does not hold: the male prevalence at a slope of 40 about 47, its
# exponent 680 at 30 and 1,480 at 10, and the disclosed incidence graduated past 60 on a
# rate rising from 1e-300 at 50 to 1 at 60, its exponent 3,454 at 100.  Python's float
# power raises OverflowError past the largest float, where C's pow gives an infinity, so
# expense inflation calls Python's own power where its is infinite from a finite base, and
# raises the platform's message in both engines (USLIB-SEC-PLAN.md, *Record -- M22*); the
# exponentials are Python's own math.exp, kept in their cells (python_calls), which raise
# OverflowError: math range error in both.  Every other power of the model is a monthly root
# of a rate from 0 to 1, the lapse curve's ratio to a power from 0 to 1, or the account's
# accumulation at a monthly rate at most 2 ** (1/12) - 1 over at most 840 months, none of
# which an accepted input takes past the largest float (KRLIB-SEC-PLAN.md §4, *Decided at
# M2*: every ** read against the frame's domains).
def _incidence_rising(table):
    """*incidence_table.csv* with the male combined rates 1e-300 at 40 and 50 and 1 at
    60."""
    rates = {40: 1e-300, 50: 1e-300, 60: 1.0}
    male = table["sex"] == "M"
    return table.assign(
        rate_g1=table["rate_g1"].where(~male, table["age"].map(rates)),
        rate_g2=table["rate_g2"].where(~male, 0.0))


OVERFLOWS = [
    ("expense inflation past the largest float", {}, {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
    ("the prevalence logistic past the largest float below the contract's ages",
     {PREV: _prevalence("M", prev_beta=40.0, prev_x_mid=47.0)}, {}, 1, "prev_rate_at",
     (10,)),
    ("the disclosed incidence past the largest float", {INC: _incidence_rising}, {}, 1,
     "disclosed_inc_at", (100,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns E's value, the infinity LTC_KR_S's power gives; without
# that half it would raise the float Python's power returns, which is no exception, a
# TypeError in both engines.  It runs on the full grid, the NaN inflation of the floors'
# tests holding the half by default (KR6).
INFINITE_BASES = [
    ("expense inflation at infinity", {}, {"inflation_rate": math.inf}, 1,
     "inflation_factor", (192,)),
]


@pytest.mark.parametrize(
    "case, edits, refs, s_point, cell, args",
    [*[pytest.param(*c, id=c[0]) for c in OVERFLOWS],
     *[pytest.param(*c, id=c[0], marks=FULL_ONLY) for c in INFINITE_BASES]])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, edits,
                                                                 refs, s_point, cell, args):
    """Each power an accepted input pushes past the largest float raises what
    ``LTC_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point, through
    the same call, and, for expense inflation, which a report reads, through its report
    (:data:`OVERFLOWS`).  The compiled refusal test holds the compiled model, whose C power
    gives an infinity there, to the same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return, ``LTC_KR_S``'s values on the twin, the infinity its power
    gives and a report whose every column is S's to T1's 1e-9 over the frame, each infinity
    and NaN in S's place, the expenses infinite from the first anniversary.  On the full
    grid.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("overflow_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), edits=edits),
                        name=_name("overflow"))
    reported = cell == "inflation_factor"
    try:
        for model in (s, sec):
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
        outcomes, values = [], []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            calls = [lambda: proj.cells[cell](*args)] + ([proj.result_cf] if reported
                                                         else [])
            for call in calls:
                try:
                    values.append(call())
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    values.append(None)
                    outcomes.append(_raised(err))
        if case not in {c[0] for c in INFINITE_BASES}:
            assert outcomes[0].startswith("OverflowError"), outcomes
            assert outcomes == [outcomes[0]] * len(outcomes), outcomes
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
        assert np.isinf(sec_report["expenses"].to_numpy(dtype=float)[12:-1]).all()
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


class _Recorded:
    """A model whose points are the committed pass's frames, for
    ``kr_sec_support.fingerprint_mismatches``: its ``Data`` gives the committed table, and
    each point's ``cells`` its two recorded reports."""

    def __init__(self, record):
        table = _committed()
        self.name = SEC
        self.Data = type("Data", (), {"model_point_table": staticmethod(lambda: table)})
        self.record = record


def test_the_phase_1_fingerprint_is_reproduced(committed, monkeypatch):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2), so before it changes anything the model as M13 commits it is
    frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each column of ``result_cf()``
    and ``result_pols()``, its sum, its largest absolute value and its values at five fixed
    months.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  The comparison reads the committed pass's frames
    (:class:`_Recorded`), so that no point is projected twice and none held swept;
    ``python tools/gen_sec_fingerprint.py LTC_KR_SEC --check`` runs the same comparison on
    the model itself.  Until the freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("LTC_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py LTC_KR_SEC in a commit of its own")
    recorded = _Recorded(committed)

    def keys(model):
        return list(_committed().index)

    def proj(model, key):
        frames = model.record[key]["frames"]
        return type("Point", (), {"cells": {name: (lambda f=frame: f)
                                            for name, frame in frames.items()}})
    monkeypatch.setattr(kr_registry, "point_keys", keys)
    monkeypatch.setattr(kr_registry, "projection", proj)
    assert fingerprint_mismatches(FINGERPRINT, recorded) == []


# LTC_KR_SEC's fingerprint, frozen from the model as M13 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: LTC_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 601, "months": (0, 150, 300, 450, 600),
        "result_cf": {
            "pols_if": (343.131321964273, 1.0, (
                1.0, 0.6738177294567067, 0.6015907786603037, 0.4548413655844674,
                0.21015642463627787)),
            "pols_act": (341.39532557551325, 1.0, (
                1.0, 0.6734882305400031, 0.5999189280759509, 0.4502700450467024,
                0.19992266122190086)),
            "pols_healthy": (330.60765681689804, 1.0, (
                1.0, 0.6718264198340679, 0.591948595689562, 0.41817846695174254,
                0.14331491272386035)),
            "pols_light": (10.787668758615231, 0.058003788758721454, (
                0.0, 0.0016618107059352169, 0.007970332386388914, 0.03209157809495989,
                0.056607748498040504)),
            "pols_care": (1.7359963887597425, 0.01043181925429523, (
                0.0, 0.0003294989167036734, 0.0016718505843527649, 0.004571320537764997,
                0.010233763414377015)),
            "premiums": (973533.0572109318, 5600.0, (
                5600.0, 3771.534091024017, 0.0, 0.0, 0.0)),
            "claims_lump": (268065.6927420289, 2152.150596681257, (
                0.0, 53.25429655174147, 124.660910959728, 592.3545719305574, 0.0)),
            "claims_annuity": (546912.140206663, 3766.2633180625858, (
                0.0, 126.92402881941446, 493.37058956084843, 1320.4145791967044, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (326783.9322765257, 1546.9335560646318, (
                0.0, 103.0872673881429, 534.0717073847298, 1279.6499407974952, 0.0)),
            "claims_lapse": (70149.77986107246, 281.9020008148449, (
                0.0, 0.0, 277.93214980836945, 207.9815917719696, 0.0)),
            "claims_void": (0.0072710046851263335, 0.00389105143306567, (
                0.0010403383415660053, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (135756.250292762, 29320.0, (
                29320.0, 170.9127612828467, 197.39468753695988, 189.2763295910412, 0.0)),
            "claim_expenses": (3774.5847365738787, 26.42385900625367, (
                0.0, 0.8638397959335135, 3.083101282899558, 9.062022287154676, 0.0)),
            "commissions": (70945.88263283457, 43680.0, (
                43680.0, 113.1460227307205, 0.0, 0.0, 0.0)),
            "net_cf": (-448855.21280853334, 67400.00104033833, (
                -67400.00104033833, 3203.3458744552177, -1630.5131465335353,
                -3598.739035574923, 0.0)),
        },
        "result_pols": {
            "pols_if": (343.131321964273, 1.0, (
                1.0, 0.6738177294567067, 0.6015907786603037, 0.4548413655844674,
                0.21015642463627787)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (330.60765681689804, 1.0, (
                1.0, 0.6718264198340679, 0.591948595689562, 0.41817846695174254,
                0.14331491272386035)),
            "pols_light": (10.787668758615231, 0.058003788758721454, (
                0.0, 0.0016618107059352169, 0.007970332386388914, 0.03209157809495989,
                0.056607748498040504)),
            "pols_care": (1.7359963887597425, 0.01043181925429523, (
                0.0, 0.0003294989167036734, 0.0016718505843527649, 0.004571320537764997,
                0.010233763414377015)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1454952447216318, 0.0008098229346160178, (
                8.689145343537096e-06, 2.5301423915911035e-05, 0.00010918390017189379,
                0.0004384282669270722, 0.0)),
            "pols_entry_care": (0.02680801454446142, 0.0002152150596681257, (
                0.0, 5.325429655174147e-06, 1.24660910959728e-05, 5.9235457193055744e-05,
                0.0)),
            "pols_death": (0.3543080721591923, 0.0018451794953420633, (
                8.137135190442993e-05, 0.00013645559920661188, 0.0003886609055788804,
                0.0009523864556671257, 0.0)),
            "pols_lapse": (0.4355348769254338, 0.006923817895548719, (
                0.006923817895548719, 0.00028261693439162144, 0.00040115372044386224,
                0.0003006278820814684, 0.0)),
            "ann_count": (1.4538795428996525, 0.01030587154656756, (
                0.0, 0.0003211396763663634, 0.0012483126554836993, 0.0034710293583879257,
                0.0)),
            "mort_rate": (9.52508223896, 0.076619291, (
                0.00097601273, 0.00242018, 0.0076005319, 0.023033884, 0.076619291)),
            "lapse_rate": (7.502630737871346, 0.08, (
                0.08, 0.00502502719266524, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.23769697341807977, 0.0034299302274682507, (
                2.2292964462128687e-06, 9.662258371356226e-06, 4.732224842452512e-05,
                0.00033445391467750845, 0.0034299302274682507)),
            "inc_rate_light": (5.891980261866399, 0.06515531402388164, (
                0.00010426974412244515, 0.0004519278760515577, 0.002213379356929571,
                0.012581085873395768, 0.06515531402388164)),
            "prog_rate": (15.876131073865633, 0.03529594845265381, (
                0.03396845379835368, 0.034548938220156075, 0.015254163660668545,
                0.017791710314815953, 0.03271881098903088)),
            "av_pp": (563653697.6979005, 1462271.89516821, (
                0.0, 756590.8138657486, 1385664.0766080767, 1383648.0524158953, 0.0)),
            "cv_pp": (208781708.94206098, 731135.947584105, (
                0.0, 0.0, 692832.0383040383, 691824.0262079476, 0.0)),
        },
    },
    2: {"rows": 601, "months": (0, 150, 300, 450, 600),
        "result_cf": {
            "pols_if": (355.2030267920993, 1.0, (
                1.0, 0.6771613482106362, 0.6146196911880178, 0.4907284366854344,
                0.26565777717737166)),
            "pols_act": (352.1288822356187, 1.0, (
                1.0, 0.6769529480089863, 0.6130077831079827, 0.48281262210601467,
                0.24464945534850596)),
            "pols_healthy": (333.23606872015256, 1.0, (
                1.0, 0.676169653060044, 0.6068574642206302, 0.42838672154279767,
                0.1307200597508499)),
            "pols_light": (18.892813515466134, 0.12130918123835552, (
                0.0, 0.0007832949489423647, 0.006150318887352452, 0.05442590056321699,
                0.11392939559765607)),
            "pols_care": (3.0741445564805834, 0.021732441164189244, (
                0.0, 0.00020840020164986634, 0.0016119080800352443, 0.007915814579419743,
                0.021008321828865705)),
            "premiums": (1466353.3987100811, 8400.0, (
                8400.0, 5686.404763275485, 0.0, 0.0, 0.0)),
            "claims_lump": (432550.34042831714, 2971.971271201517, (
                0.0, 37.67876987891385, 166.52247529658763, 1195.8857894567302, 0.0)),
            "claims_annuity": (986134.6232562684, 7126.57988493525, (
                0.0, 81.0442280169062, 522.1044281627362, 2510.582517611932, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (376250.68273002305, 1828.491458810533, (
                0.0, 111.9592035283383, 566.8191118748392, 1457.0246241524515, 0.0)),
            "claims_lapse": (110416.59370987318, 428.3580843763896, (
                0.0, 0.0, 426.07549747098454, 334.681909705728, 0.0)),
            "claims_void": (0.004796632260099571, 0.0026075640021674417, (
                0.0006589439215635946, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (155441.6307156007, 43880.0, (
                43880.0, 171.76086469261003, 201.66974993582474, 204.21026834798639, 0.0)),
            "claim_expenses": (6837.764434043971, 49.25724398866827, (
                0.0, 0.5588943451739674, 3.3638412090167407, 17.590639985409066, 0.0)),
            "commissions": (106600.15314415138, 65520.0, (
                65520.0, 170.59214289826454, 0.0, 0.0, 0.0)),
            "net_cf": (-707878.3945048288, 101000.00065894393, (
                -101000.00065894393, 5112.810659915278, -1886.555103949989,
                -5719.975749260237, 0.0)),
        },
        "result_pols": {
            "pols_if": (355.2030267920993, 1.0, (
                1.0, 0.6771613482106362, 0.6146196911880178, 0.4907284366854344,
                0.26565777717737166)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (333.23606872015256, 1.0, (
                1.0, 0.676169653060044, 0.6068574642206302, 0.42838672154279767,
                0.1307200597508499)),
            "pols_light": (18.892813515466134, 0.12130918123835552, (
                0.0, 0.0007832949489423647, 0.006150318887352452, 0.05442590056321699,
                0.11392939559765607)),
            "pols_care": (3.0741445564805834, 0.021732441164189244, (
                0.0, 0.00020840020164986634, 0.0016119080800352443, 0.007915814579419743,
                0.021008321828865705)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.24162822527432382, 0.0013765717356869576, (
                3.096556015690114e-06, 1.5127002358236088e-05, 0.00011565657945781556,
                0.0009491344431243569, 0.0)),
            "pols_entry_care": (0.04325572354008726, 0.0002971971271201517, (
                0.0, 3.7678769878913845e-06, 1.6652247529658763e-05, 0.00011958857894567303,
                0.0)),
            "pols_death": (0.29172227418929286, 0.0017893708451628624, (
                6.34264276433009e-05, 9.874517950430934e-05, 0.0002748727814082797,
                0.0007345843278684511, 0.0)),
            "pols_lapse": (0.4426196756340395, 0.006923942896257595, (
                0.006923942896257595, 0.00028408758016816154, 0.00040998440595016493,
                0.000322511599315411, 0.0)),
            "ann_count": (2.632808659280997, 0.01945572270411633, (
                0.0, 0.00020505587002553422, 0.0013210142212565772, 0.006604449187305495,
                0.0)),
            "mort_rate": (6.588962547, 0.052978566, (
                0.00076084985, 0.0017457276, 0.0052823095, 0.01585355, 0.052978566)),
            "lapse_rate": (7.502630737871346, 0.08, (
                0.08, 0.00502502719266524, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.3973225194953822, 0.004390372841345852, (
                9.413484593765637e-07, 6.800935791964768e-06, 5.793688231746439e-05,
                0.0006606363218008818, 0.004109150787856181)),
            "inc_rate_light": (9.834372282518656, 0.06906614776046857, (
                3.715867218828137e-05, 0.0002684592949082169, 0.0022869932979669287,
                0.0265872230504101, 0.06863571491639231)),
            "prog_rate": (21.394980025926618, 0.05230819215895941, (
                0.05144396741083408, 0.051852673778378607, 0.026773821631672277,
                0.021167405727748393, 0.01812548913075974)),
            "av_pp": (845480546.5468508, 2193407.8427523146, (
                0.0, 1134886.220798623, 2078496.1149121148, 2075472.078623843, 0.0)),
            "cv_pp": (313172563.4130914, 1096703.9213761573, (
                0.0, 0.0, 1039248.0574560574, 1037736.0393119215, 0.0)),
        },
    },
    3: {"rows": 361, "months": (0, 90, 180, 270, 360),
        "result_cf": {
            "pols_if": (230.80848445183375, 1.0, (
                1.0, 0.7729756841757741, 0.6678786200692778, 0.5050384064191886,
                0.2871562402825773)),
            "pols_act": (229.08952949627994, 1.0, (
                1.0, 0.7722220758362196, 0.6645750114893813, 0.49711634072376987,
                0.27357821345353706)),
            "pols_healthy": (215.92019109661118, 1.0, (
                1.0, 0.7621750942700718, 0.6336593311623041, 0.43245958914262794,
                0.19656259027610465)),
            "pols_light": (13.16933839966878, 0.0786981308892438, (
                0.0, 0.010046981566147814, 0.03091568032707718, 0.06465675158114191,
                0.0770156231774324)),
            "pols_care": (1.7189549555537957, 0.013752190780312831, (
                0.0, 0.0007536083395545223, 0.0033036085798965097, 0.007922065695418713,
                0.013578026829040257)),
            "premiums": (1535484.4358186284, 15600.0, (
                15600.0, 12046.664383045027, 0.0, 0.0, 0.0)),
            "claims_lump": (333436.8122229281, 2926.052916440281, (
                0.0, 205.28907063127156, 545.9286109288471, 1643.3403551196852, 0.0)),
            "claims_annuity": (615700.0132591737, 5100.856710751153, (
                0.0, 303.2917844731712, 1211.8193622745362, 2747.4941920077067, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (590105.5784661858, 3497.87064484928, (
                0.0, 794.6366773853565, 2200.6285863758944, 3268.207076013675, 0.0)),
            "claims_lapse": (75513.64356294178, 456.2298166203086, (
                0.0, 0.0, 440.21601419165495, 316.29453303149063, 0.0)),
            "claims_void": (0.22329161569994133, 0.11734344308516555, (
                0.033390983726971, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (140628.46254428336, 81320.0, (
                81320.0, 177.58121797082163, 179.77533771897035, 156.1558218570225, 0.0)),
            "claim_expenses": (4319.439067982232, 35.793647307927074, (
                0.0, 2.239276229726035, 8.47915373954724, 19.513806619184983, 0.0)),
            "commissions": (162349.4616016825, 121680.0, (
                121680.0, 361.3999314913508, 0.0, 0.0, 0.0)),
            "net_cf": (-386569.1981981647, 187400.0333909837, (
                -187400.0333909837, 10202.22642486333, -4586.84706522945,
                -8151.005784648764, 0.0)),
        },
        "result_pols": {
            "pols_if": (230.80848445183375, 1.0, (
                1.0, 0.7729756841757741, 0.6678786200692778, 0.5050384064191886,
                0.2871562402825773)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (215.92019109661118, 1.0, (
                1.0, 0.7621750942700718, 0.6336593311623041, 0.43245958914262794,
                0.19656259027610465)),
            "pols_light": (13.16933839966878, 0.0786981308892438, (
                0.0, 0.010046981566147814, 0.03091568032707718, 0.06465675158114191,
                0.0770156231774324)),
            "pols_care": (1.7189549555537957, 0.013752190780312831, (
                0.0, 0.0007536083395545223, 0.0033036085798965097, 0.007922065695418713,
                0.013578026829040257)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1916231872598488, 0.0011107071181059248, (
                0.00010011406591466652, 0.00018767179871317165, 0.0005014013778034559,
                0.0008887349925406901, 0.0)),
            "pols_entry_care": (0.03335803595018103, 0.0002926052916440281, (
                0.0, 2.0528907063127155e-05, 5.459286109288471e-05, 0.00016433403551196853,
                0.0)),
            "pols_death": (0.4374163965374859, 0.0025116495165509855, (
                0.00040420676795058203, 0.0005978668674998832, 0.001126027639534216,
                0.0017901537989144357, 0.0)),
            "pols_lapse": (0.2754203898428078, 0.006921568924698485, (
                0.006921568924698485, 0.0001704710309254948, 0.0004439039325384045,
                0.00033137679849328216, 0.0)),
            "ann_count": (1.6518987468630684, 0.01396099963722055, (
                0.0, 0.000783252055067585, 0.003159098728907579, 0.007365343714128474,
                0.0)),
            "mort_rate": (8.9888593454, 0.076619291, (
                0.0048393345, 0.0091268663, 0.019125736, 0.036658259, 0.076619291)),
            "lapse_rate": (4.399357637572214, 0.08, (
                0.08, 0.002647944547540092, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.2355316870578003, 0.0034299302274682507, (
                2.5685372097670004e-05, 7.898607115053638e-05, 0.00023092742310873004,
                0.0009267891408810075, 0.0034299302274682507)),
            "inc_rate_light": (5.790704428801803, 0.06515531402388164, (
                0.0012013687909759982, 0.0029547824397421945, 0.009495349058625853,
                0.024660847344446225, 0.06515531402388164)),
            "prog_rate": (7.604008390368801, 0.03519818629245, (
                0.024278313376908042, 0.018527521654816238, 0.016457183256448998,
                0.02430078122753447, 0.03271881098903088)),
            "av_pp": (492921303.007483, 2036735.8539842926, (
                0.0, 1333108.6755979222, 1983384.1600561603, 1908972.1095117813, 0.0)),
            "cv_pp": (194020673.55656958, 1018367.9269921463, (
                0.0, 0.0, 991692.0800280801, 954486.0547558906, 0.0)),
        },
    },
    4: {"rows": 481, "months": (0, 120, 240, 360, 480),
        "result_cf": {
            "pols_if": (270.73962099972164, 1.0, (
                1.0, 0.675555523493524, 0.5993976302972235, 0.43414149329308604,
                0.18470455416004466)),
            "pols_act": (257.80045316294616, 1.0, (
                1.0, 0.6730885449198445, 0.5831664295194317, 0.3713646500703553,
                0.1419791942519018)),
            "pols_healthy": (256.9251448441823, 1.0, (
                1.0, 0.6728855550698802, 0.5815749878790581, 0.3671504705084972,
                0.13963916245804)),
            "pols_light": (0.8753083187639247, 0.004266362837444083, (
                0.0, 0.00020298984996422177, 0.0015914416403735073, 0.004214179561858094,
                0.0023400317938618007)),
            "pols_care": (12.93916783677544, 0.06828062614884824, (
                0.0, 0.0024669785736795057, 0.01623120077779187, 0.06277684322273076,
                0.042725359908142864)),
            "premiums": (2737424.767038743, 16200.0, (
                16200.0, 10904.034427701481, 0.0, 0.0, 0.0)),
            "claims_lump": (1743281.6558282853, 8471.622132658411, (
                0.0, 429.6043638886734, 3220.2336984604412, 8471.622132658411, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (911272.699723804, 4414.371253359241, (
                0.0, 506.9644463441563, 2442.991756803514, 4304.706915091075, 0.0)),
            "claims_lapse": (108902.87768468566, 737.6210274744553, (
                0.0, 0.0, 737.6210274744553, 504.1362850080821, 0.0)),
            "claims_void": (0.7811550863367859, 0.40425707978577663, (
                0.12067293572868171, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (160081.9377149939, 84440.0, (
                84440.0, 164.69968270704857, 178.13466957915116, 157.27744460327204, 0.0)),
            "claim_expenses": (5231.086115806635, 25.41486639797523, (
                0.0, 1.28881309166602, 9.660701095381324, 25.41486639797523, 0.0)),
            "commissions": (202873.71082989956, 126360.0, (
                126360.0, 327.12103283104443, 0.0, 0.0, 0.0)),
            "net_cf": (-394219.98201381834, 194600.12067293574, (
                -194600.12067293574, 9474.356088838893, -6588.6418534129425,
                -13463.157643758816, 0.0)),
        },
        "result_pols": {
            "pols_if": (270.73962099972164, 1.0, (
                1.0, 0.675555523493524, 0.5993976302972235, 0.43414149329308604,
                0.18470455416004466)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (256.9251448441823, 1.0, (
                1.0, 0.6728855550698802, 0.5815749878790581, 0.3671504705084972,
                0.13963916245804)),
            "pols_light": (0.8753083187639247, 0.004266362837444083, (
                0.0, 0.00020298984996422177, 0.0015914416403735073, 0.004214179561858094,
                0.0023400317938618007)),
            "pols_care": (12.93916783677544, 0.06828062614884824, (
                0.0, 0.0024669785736795057, 0.01623120077779187, 0.06277684322273076,
                0.042725359908142864)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.08018335151369968, 0.0003907209316843144, (
                6.192378214823231e-06, 2.165112969358689e-05, 0.00018547509920317516,
                0.00037139153817875834, 0.0)),
            "pols_entry_care": (0.17436953719355452, 0.000847162213265841, (
                0.0, 4.296043638886734e-05, 0.00032202336984604415, 0.000847162213265841,
                0.0)),
            "pols_death": (0.4349101712841565, 0.0021561665077976366, (
                0.00018550681808234172, 0.00030040184680582744, 0.0007006355623961628,
                0.0016118248721114932, 0.0)),
            "pols_lapse": (0.3803615993810417, 0.0069230465287540765, (
                0.0069230465287540765, 0.00044846324015441693, 0.0003895633315347467,
                0.0002472157909590959, 0.0)),
            "ann_count": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (10.242381307799999, 0.083765211, (
                0.0022238175, 0.0052823095, 0.013171627, 0.033344088, 0.083765211)),
            "lapse_rate": (6.542630737871348, 0.08, (
                0.08, 0.007970098303771087, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (3.795040827156667, 0.02800610848343991, (
                8.938735979902349e-05, 0.0004644703461790453, 0.003908075218413059,
                0.01621070235614543, 0.02800610848343991)),
            "inc_rate_light": (2.842150154602452, 0.018061742298332458, (
                7.430853857787877e-05, 0.000386118492759234, 0.00382702357705409,
                0.01213861567975835, 0.018061742298332458)),
            "prog_rate": (481.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "av_pp": (1228550338.0808847, 4230143.696736608, (
                0.0, 1706589.2396470902, 3786912.0, 4078512.0, 0.0)),
            "cv_pp": (402966014.30979836, 2115071.848368304, (
                0.0, 0.0, 1893456.0, 2039256.0, 0.0)),
        },
    },
    5: {"rows": 841, "months": (0, 210, 420, 630, 840),
        "result_cf": {
            "pols_if": (373.36990197009965, 1.0, (
                1.0, 0.5718776534117455, 0.4971800908708179, 0.2993889301120537,
                0.008473297250081457)),
            "pols_act": (359.5985177439701, 1.0, (
                1.0, 0.5707069220544463, 0.48849202950544746, 0.25322480187353436,
                0.00356707448480194)),
            "pols_healthy": (359.5985177439701, 1.0, (
                1.0, 0.5707069220544463, 0.48849202950544746, 0.25322480187353436,
                0.00356707448480194)),
            "pols_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_care": (13.771384226129548, 0.05356976386478381, (
                0.0, 0.0011707313572991182, 0.008688061365370437, 0.04616412823851933,
                0.004906222765279518)),
            "premiums": (6667999.831950396, 29400.0, (
                29400.0, 16778.78350840072, 0.0, 0.0, 0.0)),
            "claims_lump": (1021222.7175282697, 4480.555268818817, (
                0.0, 62.57046631096987, 483.2590185592626, 3362.539379765062, 0.0)),
            "claims_annuity": (3761506.0802747933, 15088.468310290296, (
                0.0, 286.4403092872509, 2004.3427950035368, 12205.152646093897, 0.0)),
            "claims_dementia": (1414010.9466204538, 4947.233982496653, (
                0.0, 183.42738065426195, 1405.7953203409747, 4149.2965569827875, 0.0)),
            "claims_death": (2534018.695666266, 9074.774650663723, (
                0.0, 404.9730912631433, 3340.534386432402, 8591.691902055813, 0.0)),
            "claims_lapse": (475896.4168349949, 1820.1509831895091, (
                0.0, 0.0, 1757.2593197361768, 922.1550402285144, 0.0)),
            "claims_void": (0.4798971634659018, 0.23882850474550316, (
                0.08073154155563206, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (282762.0438858266, 153080.0, (
                153080.0, 160.15335540353922, 198.8610539048639, 167.67745188079195, 0.0)),
            "claim_expenses": (34680.49148952279, 145.48191349685996, (
                0.0, 2.9154043499067943, 21.80412455486295, 113.71684927960064, 0.0)),
            "commissions": (419172.6477299787, 229320.0, (
                229320.0, 503.3635052520216, 0.0, 0.0, 0.0)),
            "net_cf": (-3275270.6879768735, 353000.08073154156, (
                -353000.08073154156, 15174.939995879626, -9211.85601853208,
                -29512.229826286464, 0.0)),
        },
        "result_pols": {
            "pols_if": (373.36990197009965, 1.0, (
                1.0, 0.5718776534117455, 0.4971800908708179, 0.2993889301120537,
                0.008473297250081457)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (359.5985177439701, 1.0, (
                1.0, 0.5707069220544463, 0.48849202950544746, 0.25322480187353436,
                0.00356707448480194)),
            "pols_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_care": (13.771384226129548, 0.05356976386478381, (
                0.0, 0.0011707313572991182, 0.008688061365370437, 0.04616412823851933,
                0.004906222765279518)),
            "pols_dem": (13.393469338430785, 0.043161632223849056, (
                0.0, 0.0016781040928556046, 0.012875523838937083, 0.04173018841636438,
                0.004716601474132341)),
            "pols_entry_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_care": (0.20425572316919183, 0.0008961110537637634, (
                0.0, 1.2514093262193974e-05, 9.665180371185252e-05, 0.0006725078759530124,
                0.0)),
            "pols_death": (0.46653455158173396, 0.001765040811549482, (
                4.673344027872264e-05, 7.74364439756256e-05, 0.00032729074021437086,
                0.0012373120086629085, 0.0)),
            "pols_lapse": (0.5249839705694862, 0.006924040013924879, (
                0.006924040013924879, 0.00029232950298631745, 0.00032658920114738153,
                0.00016846360151937342, 0.0)),
            "ann_count": (12.143297048926716, 0.0489276472453833, (
                0.0, 0.0009065386404786854, 0.0063434304932746, 0.03957681114749495, 0.0)),
            "mort_rate": (23.956152447879994, 0.18639361, (
                0.0005606587, 0.0016169776, 0.0076005319, 0.036658259, 0.18639361)),
            "lapse_rate": (10.619742129535473, 0.08, (
                0.08, 0.006130353408405402, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (32.06698636766079, 0.4005245333653596, (
                3.295164961454369e-05, 0.00026312825960782954, 0.0023742898030832587,
                0.03186928946820351, 0.4005245333653596)),
            "inc_rate_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prog_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (6050475879.043519, 11515391.174449652, (
                0.0, 5262325.611702832, 10761282.452466452, 10947825.309581382, 0.0)),
            "cv_pp": (2191348876.883009, 5757695.587224826, (
                0.0, 0.0, 5380641.226233226, 5473912.654790691, 0.0)),
        },
    },
    6: {"rows": 301, "months": (0, 75, 150, 225, 300),
        "result_cf": {
            "pols_if": (204.3742015301, 1.0, (
                1.0, 0.7820313208464298, 0.7014249076304054, 0.5679652471431091,
                0.38607826181977273)),
            "pols_act": (203.23060078173074, 1.0, (
                1.0, 0.7813555767154607, 0.6984979725820326, 0.561160902039566,
                0.3768108688380598)),
            "pols_healthy": (175.74932106649248, 1.0, (
                1.0, 0.7607182582015906, 0.6196122811157114, 0.3925704785712555,
                0.1920305888133051)),
            "pols_light": (27.48127971523829, 0.19309904654809235, (
                0.0, 0.020637318513870153, 0.07888569146632114, 0.1685904234683106,
                0.18478028002475475)),
            "pols_care": (1.1436007483692476, 0.009498796663006182, (
                0.0, 0.0006757441309690553, 0.0029269350483727952, 0.0068043451035430715,
                0.009267392981712929)),
            "premiums": (1609004.8991901535, 16400.0, (
                16400.0, 12814.231458133556, 0.0, 0.0, 0.0)),
            "claims_lump": (369762.16784989485, 2626.0521181646186, (
                0.0, 386.0301320036942, 1122.6720748218215, 2319.629332921132, 0.0)),
            "claims_annuity": (537080.4873102097, 4341.237035358043, (
                0.0, 346.0876553623657, 1477.8147827543337, 3186.306857690149, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (506912.8555739284, 3805.21244194223, (
                0.0, 701.8714954896604, 2061.59765032477, 3317.433631863614, 0.0)),
            "claims_lapse": (156021.4591319895, 950.840562923857, (
                0.0, 161.9635836487404, 946.8652472938744, 758.3787796226611, 0.0)),
            "claims_void": (0.20571869898705383, 0.10733771609948631, (
                0.03128165253135116, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (135988.89885943625, 85480.0, (
                85480.0, 176.13885684492737, 177.91527672081062, 162.23884659717527, 0.0)),
            "claim_expenses": (2803.7929509887845, 21.913881962755383, (
                0.0, 2.051060510751134, 7.952308864360737, 16.517433385744443, 0.0)),
            "commissions": (170519.53666752635, 127920.0, (
                127920.0, 384.4269437440067, 0.0, 0.0, 0.0)),
            "net_cf": (-270084.50487251964, 197000.03128165254, (
                -197000.03128165254, 10655.66173052941, -5794.817340779971,
                -9760.504882080475, 0.0)),
        },
        "result_pols": {
            "pols_if": (204.3742015301, 1.0, (
                1.0, 0.7820313208464298, 0.7014249076304054, 0.5679652471431091,
                0.38607826181977273)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (175.74932106649248, 1.0, (
                1.0, 0.7607182582015906, 0.6196122811157114, 0.3925704785712555,
                0.1920305888133051)),
            "pols_light": (27.48127971523829, 0.19309904654809235, (
                0.0, 0.020637318513870153, 0.07888569146632114, 0.1685904234683106,
                0.18478028002475475)),
            "pols_care": (1.1436007483692476, 0.009498796663006182, (
                0.0, 0.0006757441309690553, 0.0029269350483727952, 0.0068043451035430715,
                0.009267392981712929)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.3412404406855326, 0.0020179393383004856, (
                0.00019301961212571506, 0.0005367701648380266, 0.0013862195569357932,
                0.0018794409238444224, 0.0)),
            "pols_entry_care": (0.018500163862568215, 0.00013130260590823092, (
                0.0, 1.9301506600184708e-05, 5.6133603741091076e-05, 0.00011598146664605661,
                0.0)),
            "pols_death": (0.35578594579855066, 0.0024634816912696735, (
                0.0004413293957023513, 0.0006102298746807769, 0.001028150704565046,
                0.0016872151236473534, 0.0)),
            "pols_lapse": (0.2581296575916518, 0.006921313487007523, (
                0.006921313487007523, 0.00028089295577402707, 0.0004666641013467221,
                0.0003743128279245294, 0.0)),
            "ann_count": (1.0754743680990866, 0.008682474070716088, (
                0.0, 0.000703033309594512, 0.0029556295655086664, 0.006372613715380294,
                0.0)),
            "mort_rate": (5.9556249804000005, 0.052978566, (
                0.0052823095, 0.009109523, 0.01585355, 0.027688519, 0.052978566)),
            "lapse_rate": (3.9193576375722143, 0.08, (
                0.08, 0.0043088693800637685, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.12602136140796494, 0.001347135627059577, (
                2.2889014047330116e-05, 7.746142808923024e-05, 0.00022759460188457033,
                0.0006971121270900847, 0.0013428964535284512)),
            "inc_rate_light": (9.754747247805991, 0.0684212047533246, (
                0.0023162353455085808, 0.00846731613000064, 0.02684684469661606,
                0.0574502982705548, 0.06760746637887918)),
            "prog_rate": (2.2075293202715187, 0.010617415042192706, (
                0.009567522918420505, 0.008367935806791224, 0.0067513236500836024,
                0.006632120231984984, 0.00529574272094781)),
            "av_pp": (416453696.4259862, 2141183.8464963073, (
                0.0, 1153205.022193842, 2029008.1121761121, 2026056.0767518466, 0.0)),
            "cv_pp": (361324488.84049773, 2141183.8464963073, (
                0.0, 576602.511096921, 2029008.1121761121, 2026056.0767518466, 0.0)),
        },
    },
    7: {"rows": 241, "months": (0, 60, 120, 180, 240),
        "result_cf": {
            "pols_if": (135.8194754596454, 1.0, (
                1.0, 0.7568824594562488, 0.5456833660221315, 0.36053213266234346,
                0.2020650841130305)),
            "pols_act": (134.67464512821667, 1.0, (
                1.0, 0.7554801813452623, 0.5414506928834476, 0.3523391041705792,
                0.19194788861571005)),
            "pols_healthy": (125.50987406047403, 1.0, (
                1.0, 0.7335321081672088, 0.49788752825598187, 0.2951998988291937,
                0.13914178606795938)),
            "pols_light": (9.164771067742617, 0.05801928899251253, (
                0.0, 0.021948073178053484, 0.04356316462746578, 0.05713920534138548,
                0.05280610254775066)),
            "pols_care": (1.1448303314287487, 0.010399686606188114, (
                0.0, 0.0014022781109864378, 0.004232673138683863, 0.008193028491764294,
                0.010117195497320458)),
            "premiums": (1134375.364076666, 12400.0, (
                12400.0, 9367.954248681252, 0.0, 0.0, 0.0)),
            "claims_lump": (122446.15924841461, 1068.2029292025024, (
                0.0, 221.0817258015612, 440.1696954486982, 895.9209324713006, 0.0)),
            "claims_annuity": (338686.5372953721, 3005.841468756689, (
                0.0, 546.5981471812092, 1290.7676819912847, 2343.0152256945275, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (344331.3831454413, 2605.294955814705, (
                0.0, 856.960540286121, 2154.476605500513, 2578.7726073475565, 0.0)),
            "claims_lapse": (376838.6232800593, 2657.2381623554234, (
                0.0, 1646.2673575639767, 2657.2381623554234, 1858.0210244802277, 0.0)),
            "claims_void": (0.7564218951013736, 0.3904123227556716, (
                0.11789904535494179, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (95912.11328986267, 64680.0, (
                64680.0, 167.13187875288932, 133.036995652987, 97.0457564597446, 0.0)),
            "claim_expenses": (2404.549519421092, 21.20238272005599, (
                0.0, 4.2463757775548245, 9.292635825114486, 17.60312741435279, 0.0)),
            "commissions": (126394.04015809357, 96720.0, (
                96720.0, 281.0386274604375, 0.0, 0.0, 0.0)),
            "net_cf": (-272638.7982818936, 149000.11789904535, (
                -149000.11789904535, 5644.629595857503, -6684.98177677402,
                -7790.378673867709, 0.0)),
        },
        "result_pols": {
            "pols_if": (135.8194754596454, 1.0, (
                1.0, 0.7568824594562488, 0.5456833660221315, 0.36053213266234346,
                0.2020650841130305)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (125.50987406047403, 1.0, (
                1.0, 0.7335321081672088, 0.49788752825598187, 0.2951998988291937,
                0.13914178606795938)),
            "pols_light": (9.164771067742617, 0.05801928899251253, (
                0.0, 0.021948073178053484, 0.04356316462746578, 0.05713920534138548,
                0.05280610254775066)),
            "pols_care": (1.1448303314287487, 0.010399686606188114, (
                0.0, 0.0014022781109864378, 0.004232673138683863, 0.008193028491764294,
                0.010117195497320458)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1616545403952561, 0.0008894631386396714, (
                0.00038326973187476424, 0.0005804286177297786, 0.0007903727889151385,
                0.0008894631386396714, 0.0)),
            "pols_entry_care": (0.024544126373283782, 0.0002136405858405005, (
                0.0, 4.4216345160312236e-05, 8.803393908973963e-05, 0.00017918418649426012,
                0.0)),
            "pols_death": (0.34239175538520195, 0.0018256389276865542, (
                0.0010084886614695136, 0.001251222523721016, 0.0015208992571507439,
                0.0017608372547424605, 0.0)),
            "pols_lapse": (0.45551315310259277, 0.0033925960281412414, (
                0.0033925960281412414, 0.0025612756367694805, 0.0018334479824602457,
                0.0011903432252940768, 0.0)),
            "ann_count": (0.9186910051238476, 0.008238880673762362, (
                0.0, 0.0014805346670309439, 0.0034443799171526893, 0.006366095499273722,
                0.0)),
            "mort_rate": (8.086114571000001, 0.076619291, (
                0.012031372, 0.019125736, 0.030444349, 0.048399177, 0.076619291)),
            "lapse_rate": (9.64, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "inc_rate_direct": (0.22914250586929724, 0.0034299302274682507, (
                0.00011409585034349206, 0.00023092742310873004, 0.0005256336066092926,
                0.0016417255167705553, 0.0034299302274682507)),
            "inc_rate_light": (5.5156826338290355, 0.06515531402388164, (
                0.004599236782497171, 0.009495349058625853, 0.01904942969791634,
                0.03615705054781171, 0.06515531402388164)),
            "prog_rate": (5.374013989468642, 0.03519818629245, (
                0.017059644805689465, 0.016457183256448998, 0.018242495895554232,
                0.029149390887114535, 0.03271881098903088)),
            "av_pp": (237950007.40182838, 1618943.8839362324, (
                0.0, 688810.0484524198, 1449311.9999999998, 1560911.9999999998, 0.0)),
            "cv_pp": (232187180.44379207, 1618943.8839362324, (
                0.0, 642752.905595277, 1449311.9999999998, 1560911.9999999998, 0.0)),
        },
    },
    8: {"rows": 481, "months": (0, 120, 240, 360, 480),
        "result_cf": {
            "pols_if": (288.5763679189619, 1.0, (
                1.0, 0.6834291040086463, 0.6256583895805502, 0.49898447895057324,
                0.27891488426900163)),
            "pols_act": (278.97509382852945, 1.0, (
                1.0, 0.6817782900832207, 0.6175019927984116, 0.46328215786593074,
                0.21471392137035214)),
            "pols_healthy": (264.91367168786655, 1.0, (
                1.0, 0.6801911053100856, 0.6069072489918063, 0.4031155722020042,
                0.13635844273655442)),
            "pols_light": (14.061422140662893, 0.08846625672961597, (
                0.0, 0.0015871847731350516, 0.010594743806605331, 0.060166585663926526,
                0.07835547863379771)),
            "pols_care": (9.601274090432456, 0.06694627253719285, (
                0.0, 0.0016508139254256826, 0.008156396782138631, 0.035702321084642503,
                0.06420096289864949)),
            "premiums": (11778151.547301833, 68600.0, (
                68600.0, 46769.990699708935, 0.0, 0.0, 0.0)),
            "claims_lump": (1350440.4113172474, 8574.822772315702, (
                0.0, 278.0403542455078, 1263.3028837530655, 5386.756954162691, 0.0)),
            "claims_annuity": (2732483.5533105293, 19031.774360481744, (
                0.0, 562.278518805515, 2303.3174459961265, 10229.408292486683, 0.0)),
            "claims_dementia": (1499232.98255118, 7378.128418111624, (
                0.0, 902.8248926588157, 2878.7410397647536, 5496.3599769237935, 0.0)),
            "claims_death": (3166236.593906704, 18010.442502232778, (
                0.0, 1399.3344529839267, 6980.911888850097, 15602.01529463325, 0.0)),
            "claims_lapse": (547648.8329385532, 3309.892439620702, (
                0.0, 0.0, 3309.892439620702, 2668.571787253248, 0.0)),
            "claims_void": (0.6573250474451855, 0.3615666171044582, (
                0.087351280672537, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (438975.1950715117, 356920.0, (
                356920.0, 166.6192528497113, 185.93909095384592, 180.76826324697947, 0.0)),
            "claim_expenses": (26327.175180506194, 172.36731201448535, (
                0.0, 7.266448670043619, 27.203112901932737, 99.83310166324931, 0.0)),
            "commissions": (864664.0180466889, 535080.0, (
                535080.0, 1403.099720991268, 0.0, 0.0, 0.0)),
            "net_cf": (1152142.1276538642, 823400.0873512807, (
                -823400.0873512807, 42050.52705850414, -16949.307901840526,
                -39663.71367036989, 0.0)),
        },
        "result_pols": {
            "pols_if": (288.5763679189619, 1.0, (
                1.0, 0.6834291040086463, 0.6256583895805502, 0.49898447895057324,
                0.27891488426900163)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (264.91367168786655, 1.0, (
                1.0, 0.6801911053100856, 0.6069072489918063, 0.4031155722020042,
                0.13635844273655442)),
            "pols_light": (14.061422140662893, 0.08846625672961597, (
                0.0, 0.0015871847731350516, 0.010594743806605331, 0.060166585663926526,
                0.07835547863379771)),
            "pols_care": (9.601274090432456, 0.06694627253719285, (
                0.0, 0.0016508139254256826, 0.008156396782138631, 0.035702321084642503,
                0.06420096289864949)),
            "pols_dem": (14.859013141000435, 0.07424224693563278, (
                0.0, 0.004869833410123211, 0.024105381309276967, 0.056870677627664845,
                0.07284166926118883)),
            "pols_entry_light": (0.2551351443048357, 0.0014558966719380932, (
                1.5353699623027585e-05, 5.4265757588602335e-05, 0.00032847413702439556,
                0.0013685702941064579, 0.0)),
            "pols_entry_care": (0.13505607169661546, 0.0008574822772315702, (
                0.0, 2.7804035424550778e-05, 0.00012633028837530656, 0.0005386756954162691,
                0.0)),
            "pols_death": (0.326967341082733, 0.00213836284534883, (
                0.00012466668348197797, 0.00019506687650468717, 0.00045274038018604007,
                0.001098872495752222, 0.0)),
            "pols_lapse": (0.3941132254199663, 0.0069235105713728, (
                0.0069235105713728, 0.0004543349915720484, 0.0004128093850737122,
                0.00030902814880075154, 0.0)),
            "ann_count": (8.425922282636666, 0.05917878270225972, (
                0.0, 0.0016856084404507027, 0.0069202549429990485, 0.031504748056169554,
                0.0)),
            "mort_rate": (6.464836677600001, 0.052978566, (
                0.0014949584, 0.0033965343, 0.0083118714, 0.020948299, 0.052978566)),
            "lapse_rate": (6.542630737871348, 0.08, (
                0.08, 0.007970098303771087, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (1.1386885216403955, 0.011629901751714635, (
                1.5280107406274693e-05, 7.939776711833179e-05, 0.0005342626553381662,
                0.003459972841572471, 0.0111230909780631)),
            "inc_rate_light": (9.681890476438515, 0.07247931264660128, (
                0.00018424439547633104, 0.0009573619619244562, 0.006494715050513366,
                0.04073978943449966, 0.07247931264660128)),
            "prog_rate": (63.24817368720485, 0.20260779208559898, (
                0.2004644588781681, 0.17618791135885223, 0.1124817743464788,
                0.08425506212829227, 0.07424963896462407)),
            "av_pp": (5202379826.68819, 17912830.71581057, (
                0.0, 7226668.014801877, 16035936.0, 17270736.0, 0.0)),
            "cv_pp": (1706386949.4847014, 8956415.357905285, (
                0.0, 0.0, 8017968.0, 8635368.0, 0.0)),
        },
    },
    9: {"rows": 541, "months": (0, 135, 270, 405, 540),
        "result_cf": {
            "pols_if": (308.95022878405325, 1.0, (
                1.0, 0.6754208056415482, 0.6043821523153448, 0.45298307388135356,
                0.19849361887491015)),
            "pols_act": (297.9157837766296, 1.0, (
                1.0, 0.6725736725990518, 0.5926107252406546, 0.4162366672763986,
                0.1457882388606972)),
            "pols_healthy": (296.1201797315358, 1.0, (
                1.0, 0.6721759046128483, 0.5910319545736807, 0.4091665769227622,
                0.13884273957720256)),
            "pols_light": (1.795604045093734, 0.009288837852177304, (
                0.0, 0.00039776798620350616, 0.0015787706669738318, 0.007070090353636348,
                0.006945499283494628)),
            "pols_care": (11.03444500742365, 0.059112233621087994, (
                0.0, 0.0028471330424963705, 0.011771427074690142, 0.036746406604955,
                0.05270538001421296)),
            "premiums": (6291044.180182456, 36600.0, (
                36600.0, 24616.196417125295, 0.0, 0.0, 0.0)),
            "claims_lump": (1572908.2192547335, 9493.595185004884, (
                0.0, 391.2979823930879, 1364.1987349981132, 5115.539660946956, 0.0)),
            "claims_annuity": (2931792.0887848344, 16786.98652473616, (
                0.0, 876.7642401937327, 2898.0612764977213, 9395.77697324389, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1973136.1037544906, 9437.880192556913, (
                0.0, 839.5531722654911, 4016.212514631194, 8186.720644797925, 0.0)),
            "claims_lapse": (349936.5864735812, 1775.5627638386177, (
                0.0, 0.0, 1754.0921578084242, 1264.5608697942077, 0.0)),
            "claims_void": (4.637926050662532, 1.6166444165595963, (
                0.107941287272554, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (281577.76714601676, 190520.0, (
                190520.0, 167.96017541798378, 186.87250417185894, 174.14765801388785, 0.0)),
            "claim_expenses": (24219.2591435387, 138.98808950711347, (
                0.0, 7.410676874801282, 24.03118011935885, 78.27084821533869, 0.0)),
            "commissions": (461534.0843131852, 285480.0, (
                285480.0, 738.4858925137588, 0.0, 0.0, 0.0)),
            "net_cf": (-1304064.566613975, 439400.1079412873, (
                -439400.1079412873, 21594.72427746644, -10243.46836822667,
                -24215.01665501221, 0.0)),
        },
        "result_pols": {
            "pols_if": (308.95022878405325, 1.0, (
                1.0, 0.6754208056415482, 0.6043821523153448, 0.45298307388135356,
                0.19849361887491015)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (296.1201797315358, 1.0, (
                1.0, 0.6721759046128483, 0.5910319545736807, 0.4091665769227622,
                0.13884273957720256)),
            "pols_light": (1.795604045093734, 0.009288837852177304, (
                0.0, 0.00039776798620350616, 0.0015787706669738318, 0.007070090353636348,
                0.006945499283494628)),
            "pols_care": (11.03444500742365, 0.059112233621087994, (
                0.0, 0.0028471330424963705, 0.011771427074690142, 0.036746406604955,
                0.05270538001421296)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.14226999047765052, 0.0008360542993327459, (
                1.4098805102707119e-05, 3.634964453363234e-05, 0.00013039801870270176,
                0.00047764768298696667, 0.0)),
            "pols_entry_care": (0.1573906511913149, 0.0009493595185004884, (
                0.0, 3.912979823930879e-05, 0.0001364198734998113, 0.0005115539660946957,
                0.0)),
            "pols_death": (0.3947393047925031, 0.0021516932739496586, (
                0.00011578533729326206, 0.00019355644156206504, 0.00048101776523230014,
                0.0011425516279078157, 0.0)),
            "pols_lapse": (0.4067352756989916, 0.0069235604648246836, (
                0.0069235604648246836, 0.00035560999509187446, 0.00039613513865409557,
                0.00027757031602545324, 0.0)),
            "ann_count": (9.417405184980726, 0.05419671080863891, (
                0.0, 0.002802823286347741, 0.009122473749614534, 0.030181029818991522,
                0.0)),
            "mort_rate": (9.457560209, 0.076619291, (
                0.001388528, 0.0034026481, 0.0091268663, 0.025278646, 0.076619291)),
            "lapse_rate": (7.022630737871347, 0.08, (
                0.08, 0.006328503828288704, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (1.3965507537488453, 0.01820795054204217, (
                3.539058599100131e-05, 0.0001357446351347669, 0.0005447303044944986,
                0.00291324528500618, 0.01820795054204217)),
            "inc_rate_light": (5.668996658512441, 0.05928431882325443, (
                0.00016918566123248543, 0.000648930929255524, 0.002647532358146549,
                0.01400840762447119, 0.05928431882325443)),
            "prog_rate": (469.5298932558538, 1.0, (
                0.9298310604903333, 0.9510903820200848, 0.8329806810621682,
                0.6996579597585755, 1.0)),
            "av_pp": (3229746625.5075912, 9556991.314849373, (
                0.0, 4393504.28144126, 8856029.100413099, 9111643.40554519, 0.0)),
            "cv_pp": (1137471148.3623405, 4778495.6574246865, (
                0.0, 0.0, 4428014.550206549, 4555821.702772595, 0.0)),
        },
    },
    10: {"rows": 597, "months": (0, 149, 298, 447, 596),
        "result_cf": {
            "pols_if": (339.173158355713, 0.9722716862212577, (
                0.9722716862212577, 0.6725612840642979, 0.6000121307868831,
                0.4535883512467193, 0.2101564246362781)),
            "pols_act": (337.4371619669532, 0.9722714323553345, (
                0.9722714323553345, 0.6722162635954078, 0.5983217308780721,
                0.4489853439652272, 0.19992266122190105)),
            "pols_healthy": (326.64954439344046, 0.9722377886316164, (
                0.9722377886316164, 0.6704971160161346, 0.5901830194605417,
                0.4166389965551837, 0.14331491272386046)),
            "pols_light": (10.787617573512737, 0.05800378875872157, (
                3.36437237181966e-05, 0.0017191475792732044, 0.008138711417530283,
                0.03234634741004349, 0.05660774849804059)),
            "pols_care": (1.735996388759742, 0.010431819254295243, (
                2.538659232481151e-07, 0.0003450204688900055, 0.001690399908810972,
                0.004603007281492189, 0.010233763414377027)),
            "premiums": (951367.3410029943, 5444.7200211898735, (
                5444.7200211898735, 3764.4110761342836, 0.0, 0.0, 0.0)),
            "claims_lump": (268064.35962020885, 2152.150596681261, (
                1.44822629078595, 54.89436656653159, 126.73168617733894, 595.7028218892343,
                0.0)),
            "claims_annuity": (546912.0875176922, 3766.2633180625953, (
                0.10992721665926208, 132.1461971965742, 496.4736383976271,
                1330.8180046966813, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (326781.7930467229, 1546.933556064634, (
                1.411483116474115, 105.22889882211116, 533.7656975825357,
                1275.9478155153386, 0.0)),
            "claims_lapse": (70149.77986107256, 281.90200081484494, (
                0.0, 0.0, 277.7028691691954, 207.256758169219, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (105156.29972711627, 198.35624506482796, (
                194.45433724425155, 170.59406597099903, 193.01637225892478,
                188.7549039408716, 0.0)),
            "claim_expenses": (3774.57711873491, 26.423859006253718, (
                0.008275578804491143, 0.8942670514562354, 3.13728805187785,
                9.108024286723182, 0.0)),
            "commissions": (27265.88263283456, 154.4085482843587, (
                0.0, 112.9323322840285, 0.0, 0.0, 0.0)),
            "net_cf": (-396737.43852138787, 6347.983007748972, (
                5247.287771742898, 3187.720948242583, -1630.8275516375, -3607.5883284980678,
                0.0)),
        },
        "result_pols": {
            "pols_if": (339.173158355713, 0.9722716862212577, (
                0.9722716862212577, 0.6725612840642979, 0.6000121307868831,
                0.4535883512467193, 0.2101564246362781)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (326.64954439344046, 0.9722377886316164, (
                0.9722377886316164, 0.6704971160161346, 0.5901830194605417,
                0.4166389965551837, 0.14331491272386046)),
            "pols_light": (10.787617573512737, 0.05800378875872157, (
                3.36437237181966e-05, 0.0017191475792732044, 0.008138711417530283,
                0.03234634741004349, 0.05660774849804059)),
            "pols_care": (1.735996388759742, 0.010431819254295243, (
                2.538659232481151e-07, 0.0003450204688900055, 0.001690399908810972,
                0.004603007281492189, 0.010233763414377027)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.14546085210749848, 0.0008098229346160188, (
                8.447915453899214e-06, 2.5251361461655552e-05, 0.00010885824267369388,
                0.00043681424948885074, 0.0)),
            "pols_entry_care": (0.026807760616495667, 0.00021521505966812612, (
                2.7585262681637143e-07, 5.4894366566531584e-06, 1.2673168617733895e-05,
                5.957028218892343e-05, 0.0)),
            "pols_death": (0.35398598765985556, 0.0018451794953420655, (
                7.911734818235648e-05, 0.00013621751592442533, 0.0003877675041387943,
                0.0009504839324334979, 0.0)),
            "pols_lapse": (0.4081292739251254, 0.0067318296681887855, (
                0.0067318296681887855, 0.00028208309974537605, 0.000400085481315719,
                0.0002997694346250543, 0.0)),
            "ann_count": (1.4538792889716885, 0.010305871546567579, (
                5.297805926025192e-07, 0.0003343526627344357, 0.0012561639040491689,
                0.0034994886346607443, 0.0)),
            "mort_rate": (9.52117818804, 0.076619291, (
                0.00097601273, 0.00242018, 0.0076005319, 0.023033884, 0.076619291)),
            "lapse_rate": (7.182630737871347, 0.08, (
                0.08, 0.00502502719266524, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.23768805623229494, 0.0034299302274682507, (
                2.2292964462128687e-06, 9.662258371356226e-06, 4.732224842452512e-05,
                0.00033445391467750845, 0.0034299302274682507)),
            "inc_rate_light": (5.891563182889909, 0.06515531402388164, (
                0.00010426974412244515, 0.0004519278760515577, 0.002213379356929571,
                0.012581085873395768, 0.06515531402388164)),
            "prog_rate": (15.74025725867222, 0.03529594845265381, (
                0.03396845379835368, 0.034548938220156075, 0.015254163660668545,
                0.017791710314815953, 0.03271881098903088)),
            "av_pp": (563626973.893146, 1462271.89516821, (
                17840.403627370084, 773714.9787445102, 1388217.6791616792,
                1382774.4541630917, 0.0)),
            "cv_pp": (208781708.94206095, 731135.947584105, (
                0.0, 0.0, 694108.8395808396, 691387.2270815459, 0.0)),
        },
    },
    11: {"rows": 585, "months": (0, 146, 292, 438, 584),
        "result_cf": {
            "pols_if": (327.9370788079778, 0.8989002232916423, (
                0.8989002232916423, 0.6690821054037438, 0.5952996777961188,
                0.4498458626055544, 0.21015642463627923)),
            "pols_act": (326.20110834528407, 0.8988952167431719, (
                0.8988952167431719, 0.6686872681679246, 0.5935516076065236,
                0.44514694991109627, 0.19992266122190214)),
            "pols_healthy": (315.41440369733033, 0.8987688998864023, (
                0.8987688998864023, 0.66678074965659, 0.5849178245816493,
                0.4120545061646446, 0.14331491272386127)),
            "pols_light": (10.786704647953744, 0.058003788758721864, (
                0.00012631685676954595, 0.001906518511334637, 0.008633783024874256,
                0.03309244374645164, 0.05660774849804088)),
            "pols_care": (1.735970462693749, 0.010431819254295288, (
                5.006548470497588e-06, 0.0003948372358190871, 0.0017480701895952655,
                0.004698912694458126, 0.01023376341437707)),
            "premiums": (888445.4407216435, 5033.813213761762, (
                5033.813213761762, 3744.6487017403774, 0.0, 0.0, 0.0)),
            "claims_lump": (268030.0014873419, 2152.150596681272, (
                5.465364985190556, 61.08669245370841, 132.81730489576617, 605.4870128279026,
                0.0)),
            "claims_annuity": (546904.8095347947, 3766.263318062612, (
                1.6263045989295826, 148.6965609217369, 505.8435357416204, 1362.115135053252,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (326741.91815172404, 1546.9335560646407, (
                5.637615056153437, 121.51040410301495, 532.8310698455206,
                1264.8658750594436, 0.0)),
            "claims_lapse": (70149.77986107279, 281.9020008148456, (
                0.0, 0.0, 277.0086879158616, 205.09402185456608, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (100891.25864467584, 194.46690692630273, (
                179.78004465832845, 169.71157801338606, 191.50043527357553,
                183.52697635038894, 0.0)),
            "claim_expenses": (3774.426709554569, 26.423859006253842, (
                0.024646883242207603, 1.0082363299151922, 3.2958097572403915,
                9.241718448391293, 0.0)),
            "commissions": (26653.363221649306, 151.01439641285285, (
                151.01439641285285, 112.33946105221132, 0.0, 0.0, 0.0)),
            "net_cf": (-454700.11688916944, 6345.437198491681, (
                4690.264841167065, 3130.2957688664046, -1643.296843429585,
                -3630.3307395939446, 0.0)),
        },
        "result_pols": {
            "pols_if": (327.9370788079778, 0.8989002232916423, (
                0.8989002232916423, 0.6690821054037438, 0.5952996777961188,
                0.4498458626055544, 0.21015642463627923)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (315.41440369733033, 0.8987688998864023, (
                0.8987688998864023, 0.66678074965659, 0.5849178245816493,
                0.4120545061646446, 0.14331491272386127)),
            "pols_light": (10.786704647953744, 0.058003788758721864, (
                0.00012631685676954595, 0.001906518511334637, 0.008633783024874256,
                0.03309244374645164, 0.05660774849804088)),
            "pols_care": (1.735970462693749, 0.010431819254295288, (
                5.006548470497588e-06, 0.0003948372358190871, 0.0017480701895952655,
                0.004698912694458126, 0.01023376341437707)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1453591106041781, 0.0008098229346160222, (
                8.824721325167135e-06, 2.8375716690399093e-05, 0.00010788708653576455,
                0.00043200776054808993, 0.0)),
            "pols_entry_care": (0.026803000148734185, 0.0002152150596681272, (
                5.465364985190556e-07, 6.108669245370841e-06, 1.3281730489576618e-05,
                6.0548701282790265e-05, 0.0)),
            "pols_death": (0.35305107357743404, 0.0018451794953420742, (
                7.822163584673463e-05, 0.0001474432412181087, 0.0003850996711479667,
                0.0009447830428704328, 0.0)),
            "pols_lapse": (0.33569272507793313, 0.004902340048118593, (
                0.004902340048118593, 0.00022269658080777496, 0.0003968951316764417,
                0.00029720461987258986, 0.0)),
            "ann_count": (1.4538485750047847, 0.010305871546567633, (
                5.5593494930711975e-06, 0.0003762279364700846, 0.0012798713598290146,
                0.0035851293068210844, 0.0)),
            "mort_rate": (9.5091957126, 0.076619291, (
                0.0010435934, 0.002631955, 0.0076005319, 0.023033884, 0.076619291)),
            "lapse_rate": (6.2885408699842475, 0.06352246697177472, (
                0.06352246697177472, 0.003990026548479343, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.23766014549975759, 0.0034299302274682507, (
                2.519090241903594e-06, 1.0918288063206563e-05, 4.732224842452512e-05,
                0.00033445391467750845, 0.0034299302274682507)),
            "inc_rate_light": (5.890257728451635, 0.06515531402388164, (
                0.00011782412132350169, 0.0005106755113433617, 0.002213379356929571,
                0.012581085873395768, 0.06515531402388164)),
            "prog_rate": (15.332522773430915, 0.03529594845265381, (
                0.03399671371361846, 0.03463062448760559, 0.015254163660668545,
                0.017791710314815953, 0.03271881098903088)),
            "av_pp": (563115672.6326983, 1462271.89516821, (
                72073.6605021368, 825599.0789452841, 1395878.4868224869, 1380153.6594046813,
                0.0)),
            "cv_pp": (208781708.94206098, 731135.947584105, (
                0.0, 0.0, 697939.2434112434, 690076.8297023406, 0.0)),
        },
    },
    12: {"rows": 479, "months": (0, 119, 239, 358, 478),
        "result_cf": {
            "pols_if": (247.5581964735708, 0.6879087039981836, (
                0.6879087039981836, 0.6443398213579258, 0.550343431259725,
                0.4151360476456173, 0.2101564246362783)),
            "pols_act": (245.83049262922998, 0.6877013196515199, (
                0.6877013196515199, 0.6432396928142807, 0.5478343023411771,
                0.40958401804399724, 0.19992266122190122)),
            "pols_healthy": (235.1057863034506, 0.6865164788538612, (
                0.6865164788538612, 0.6388321129660786, 0.5334892200394615,
                0.36945424949886596, 0.14331491272386065)),
            "pols_light": (10.724706325779362, 0.058003788758721565, (
                0.0011848407976586533, 0.0044075798482021466, 0.0143450823017156,
                0.04012976854513131, 0.05660774849804058)),
            "pols_care": (1.7277038443408284, 0.01043181925429524, (
                0.00020738434666371126, 0.0011001285436450356, 0.0025091289185478175,
                0.005552029601620011, 0.010233763414377027)),
            "premiums": (438369.9927117436, 3851.1273900485116, (
                3851.1273900485116, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (265971.1652770173, 2152.150596681261, (
                38.29971524386062, 102.84770443155915, 254.65909582094926,
                771.8872563460981, 0.0)),
            "claims_annuity": (543608.6950132202, 3766.2633180625944, (
                83.14403797481883, 366.450621107394, 656.4490851757078, 1656.5014915821555,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (323440.52868792426, 1546.933556064635, (
                70.83426676841242, 342.55515823554583, 824.4184578423116, 1546.933556064635,
                0.0)),
            "claims_lapse": (70149.77986107259, 281.902000814845, (
                0.0, 281.869030959771, 267.56331566210537, 185.45902253194035, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (70150.22789925235, 163.27749702902742, (
                137.58174079963672, 154.0091464344569, 160.34929187729037,
                147.44342919250414, 0.0)),
            "claim_expenses": (3750.316901591324, 26.42385900625371, (
                0.5811951041653078, 2.3661849794397747, 4.383220541245918,
                11.646454751109548, 0.0)),
            "commissions": (13151.099781352308, 115.53382170145534, (
                115.53382170145534, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-851851.8207096865, 6324.657700724137, (
                3405.1526124561624, -1250.0978461481666, -2167.82246691961,
                -4319.871210468443, 0.0)),
        },
        "result_pols": {
            "pols_if": (247.5581964735708, 0.6879087039981836, (
                0.6879087039981836, 0.6443398213579258, 0.550343431259725,
                0.4151360476456173, 0.2101564246362783)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (235.1057863034506, 0.6865164788538612, (
                0.6865164788538612, 0.6388321129660786, 0.5334892200394615,
                0.36945424949886596, 0.14331491272386065)),
            "pols_light": (10.724706325779362, 0.058003788758721565, (
                0.0011848407976586533, 0.0044075798482021466, 0.0143450823017156,
                0.04012976854513131, 0.05660774849804058)),
            "pols_care": (1.7277038443408284, 0.01043181925429524, (
                0.00020738434666371126, 0.0011001285436450356, 0.0025091289185478175,
                0.005552029601620011, 0.010233763414377027)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.14399869574152577, 0.0008098229346160187, (
                2.024822914590697e-05, 6.395608026589168e-05, 0.00020447027032260154,
                0.0005864910627020909, 0.0)),
            "pols_entry_care": (0.026597116527701727, 0.0002152150596681261, (
                3.829971524386062e-06, 1.0284770443155915e-05, 2.5465909582094927e-05,
                7.71887256346098e-05, 0.0)),
            "pols_death": (0.34347006703696936, 0.0018451794953420662, (
                0.00011801099058601441, 0.00026277851111910605, 0.0005718826579068866,
                0.0011843463251033598, 0.0)),
            "pols_lapse": (0.13428221232493734, 0.0004583498287291323, (
                0.0004583498287291323, 0.0004302251011118932, 0.000366174390960842,
                0.00027324818512699216, 0.0)),
            "ann_count": (1.4453582373027638, 0.010305871546567579, (
                0.00021176094773167912, 0.000927183252543277, 0.0016780638565389498,
                0.004396102902073239, 0.0)),
            "mort_rate": (9.355718246600002, 0.076619291, (
                0.0020525298, 0.0048393345, 0.012031372, 0.030444349, 0.076619291)),
            "lapse_rate": (3.2901457362902025, 0.008, (
                0.007970098303771087, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.2371890981472959, 0.0034299302274682507, (
                7.5670541650625775e-06, 2.5685372097670004e-05, 0.00011409585034349206,
                0.0005256336066092926, 0.0034299302274682507)),
            "inc_rate_light": (5.86822567121036, 0.06515531402388164, (
                0.00035392995978266465, 0.0012013687909759982, 0.004599236782497171,
                0.01904942969791634, 0.06515531402388164)),
            "prog_rate": (11.71131689539978, 0.03529594845265381, (
                0.03440525595716502, 0.024278313376908042, 0.017059644805689465,
                0.018242495895554232, 0.03271881098903088)),
            "av_pp": (528534827.8001556, 1462271.89516821, (
                600787.8151468799, 1310332.8012768012, 1461398.2969154064,
                1357440.1048317903, 0.0)),
            "cv_pp": (208781708.94206095, 731135.947584105, (
                0.0, 655166.4006384006, 730699.1484577032, 678720.0524158952, 0.0)),
        },
    },
    13: {"rows": 471, "months": (0, 117, 235, 352, 470),
        "result_cf": {
            "pols_if": (242.071037984908, 0.6833112892945101, (
                0.6833112892945101, 0.6401926833341791, 0.5465997647550241,
                0.41222478442583443, 0.21015642463627812)),
            "pols_act": (240.34509978217474, 0.683072954321828, (
                0.683072954321828, 0.6390376806106959, 0.5440189208743613,
                0.4066077492915561, 0.1999226612219011)),
            "pols_healthy": (229.63030688349335, 0.681764835100158, (
                0.681764835100158, 0.634340895848985, 0.5290882679644674,
                0.3658670971717222, 0.14331491272386057)),
            "pols_light": (10.71479289868138, 0.058003788758721544, (
                0.0013081192216700967, 0.004696784761710912, 0.014930652909893887,
                0.040740652119833846, 0.056607748498040546)),
            "pols_care": (1.7259382027332473, 0.01043181925429524, (
                0.00023833497268217405, 0.0011550027234832412, 0.002580843880662823,
                0.005617035134278337, 0.010233763414377026)),
            "premiums": (407651.7927682351, 3825.2085442022367, (
                3825.2085442022367, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (265652.40923862613, 2152.1505966812597, (
                41.80427339923751, 108.60274521279533, 262.56534266666233,
                779.6026840869305, 0.0)),
            "claims_annuity": (542902.4166990455, 3766.263318062593, (
                95.04199460690019, 380.68877550311385, 676.078968594818, 1680.6878712091059,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (322857.5386285635, 1546.9335560646339, (
                75.49644413974178, 342.44247374230866, 817.5305193504144,
                1512.6314147283408, 0.0)),
            "claims_lapse": (70149.77986107253, 281.90200081484494, (
                0.0, 281.66454198667884, 265.063809641622, 181.04157450895306, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (68150.75618452426, 161.14204715487782, (
                136.66225785890202, 153.0179036678108, 159.25852883923713,
                146.40943892632222, 0.0)),
            "claim_expenses": (3745.427531112796, 26.423859006253707, (
                0.6488776917936158, 2.505072132324424, 4.511827654885169,
                11.747053117463382, 0.0)),
            "commissions": (12229.553783047053, 114.7562563260671, (
                114.7562563260671, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-878036.0891577567, 6324.657700724135, (
                3360.7984401795943, -1268.9215122450319, -2185.008996747639,
                -4312.120036577116, 0.0)),
        },
        "result_pols": {
            "pols_if": (242.071037984908, 0.6833112892945101, (
                0.6833112892945101, 0.6401926833341791, 0.5465997647550241,
                0.41222478442583443, 0.21015642463627812)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (229.63030688349335, 0.681764835100158, (
                0.681764835100158, 0.634340895848985, 0.5290882679644674,
                0.3658670971717222, 0.14331491272386057)),
            "pols_light": (10.71479289868138, 0.058003788758721544, (
                0.0013081192216700967, 0.004696784761710912, 0.014930652909893887,
                0.040740652119833846, 0.056607748498040546)),
            "pols_care": (1.7259382027332473, 0.01043181925429524, (
                0.00023833497268217405, 0.0011550027234832412, 0.002580843880662823,
                0.005617035134278337, 0.010233763414377026)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.14383720105728431, 0.0008098229346160182, (
                2.010808338901949e-05, 6.350644625939388e-05, 0.00020278351860082483,
                0.0005807966288627873, 0.0)),
            "pols_entry_care": (0.026565240923862615, 0.00021521505966812598, (
                4.180427339923751e-06, 1.0860274521279533e-05, 2.625653426666623e-05,
                7.796026840869305e-05, 0.0)),
            "pols_death": (0.34252864100636504, 0.0018451794953420653, (
                0.0001172514828427117, 0.00026124101652994294, 0.0005687320284828671,
                0.0011784853438175191, 0.0)),
            "pols_lapse": (0.13062622365186766, 0.00045526478137820805, (
                0.00045526478137820805, 0.0004274141241302669, 0.000363623156412154,
                0.0002712604485822444, 0.0)),
            "ann_count": (1.4435638984462802, 0.010305871546567575, (
                0.00024066407127705929, 0.0009632082380186541, 0.0017302438782301093,
                0.004463199034302858, 0.0)),
            "mort_rate": (9.339298008200004, 0.076619291, (
                0.0020525298, 0.0048393345, 0.012031372, 0.030444349, 0.076619291)),
            "lapse_rate": (3.2263849498600337, 0.008, (
                0.007970098303771087, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.23712856171397542, 0.0034299302274682507, (
                7.5670541650625775e-06, 2.5685372097670004e-05, 0.00011409585034349206,
                0.0005256336066092926, 0.0034299302274682507)),
            "inc_rate_light": (5.865394231532099, 0.06515531402388164, (
                0.00035392995978266465, 0.0012013687909759982, 0.004599236782497171,
                0.01904942969791634, 0.06515531402388164)),
            "prog_rate": (11.436074847742457, 0.03529594845265381, (
                0.03440525595716502, 0.024278313376908042, 0.017059644805689465,
                0.018242495895554232, 0.03271881098903088)),
            "av_pp": (523575664.1116806, 1462271.89516821, (
                644570.8113501689, 1317993.608937609, 1457903.9039041924,
                1334817.3348173348, 0.0)),
            "cv_pp": (208781708.94206095, 731135.947584105, (
                0.0, 658996.8044688045, 728951.9519520962, 667408.6674086674, 0.0)),
        },
    },
    14: {"rows": 361, "months": (0, 90, 180, 270, 360),
        "result_cf": {
            "pols_if": (169.21208791769817, 0.6450335522121518, (
                0.6450335522121518, 0.5774309026310792, 0.4905726369532508,
                0.37041131772130387, 0.21015642463627843)),
            "pols_act": (167.55013678784712, 0.6439422692740239, (
                0.6439422692740239, 0.5754413089899254, 0.48679667557658685,
                0.3637339460991809, 0.19992266122190136)),
            "pols_healthy": (157.11793448613395, 0.6395837346038022, (
                0.6395837346038022, 0.5647399875079634, 0.46200465518196265,
                0.3153087685073445, 0.1433149127238607)),
            "pols_light": (10.4322023017132, 0.058003788758721614, (
                0.0043585346702216515, 0.010701321481962022, 0.02479202039462417,
                0.04842517759183642, 0.05660774849804065)),
            "pols_care": (1.6619511298510123, 0.010431819254295255, (
                0.0010912829381278478, 0.001989593641153759, 0.0037759613766639804,
                0.006677371622122869, 0.010233763414377034)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (256554.8563229823, 2152.150596681263, (
                101.87151399889657, 202.39629860588212, 428.91363951446584,
                1224.1619910340762, 0.0)),
            "claims_annuity": (520112.3753380565, 3766.263318062598, (
                364.13395318591114, 546.649636001813, 1041.8112680037605, 2089.681270805771,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (303431.9771038711, 1546.9335560646348, (
                342.5723767934886, 635.3101284363842, 1149.7656743668647,
                1278.2140417803762, 0.0)),
            "claims_lapse": (70149.77986107257, 281.9020008148449, (
                281.9020008148449, 273.9211492437287, 229.20931215909332,
                123.42246618764499, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (43653.05354043871, 134.4021602312017, (
                129.00671044243035, 132.65732038202154, 132.04923594471165,
                114.52967340448828, 0.0)),
            "claim_expenses": (3591.7907671782677, 26.423859006253743, (
                2.342609076984222, 3.5910383190883426, 7.183153142674516, 14.78570520122772,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1197493.8329335996, 6307.270346544987, (
                -1221.8291643125558, -1794.5255709889177, -2988.932283131571,
                -4844.795148413586, 0.0)),
        },
        "result_pols": {
            "pols_if": (169.21208791769817, 0.6450335522121518, (
                0.6450335522121518, 0.5774309026310792, 0.4905726369532508,
                0.37041131772130387, 0.21015642463627843)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (157.11793448613395, 0.6395837346038022, (
                0.6395837346038022, 0.5647399875079634, 0.46200465518196265,
                0.3153087685073445, 0.1433149127238607)),
            "pols_light": (10.4322023017132, 0.058003788758721614, (
                0.0043585346702216515, 0.010701321481962022, 0.02479202039462417,
                0.04842517759183642, 0.05660774849804065)),
            "pols_care": (1.6619511298510123, 0.010431819254295255, (
                0.0010912829381278478, 0.001989593641153759, 0.0037759613766639804,
                0.006677371622122869, 0.010233763414377034)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.13975698224400507, 0.0008098229346160196, (
                6.403132816407363e-05, 0.00013905698317572972, 0.00036557462230523417,
                0.0006479817838770797, 0.0)),
            "pols_entry_care": (0.025655485632298233, 0.0002152150596681263, (
                1.0187151399889657e-05, 2.0239629860588213e-05, 4.289136395144658e-05,
                0.00012241619910340762, 0.0)),
            "pols_death": (0.3231214624103714, 0.0018451794953420675, (
                0.0002630357566677933, 0.0004507991903269448, 0.0008342780904397766,
                0.001321211355408497, 0.0)),
            "pols_lapse": (0.11175566516550338, 0.00043069509755861454, (
                0.00043069509755861454, 0.00038472932978648143, 0.0003251527988093725,
                0.00024246099081639714, 0.0)),
            "ann_count": (1.3859009730471312, 0.010305871546567586, (
                0.0009213216832764217, 0.001386414593855733, 0.0027132722650666137,
                0.005600722386536061, 0.0)),
            "mort_rate": (8.9888593454, 0.076619291, (
                0.0048393345, 0.0091268663, 0.019125736, 0.036658259, 0.076619291)),
            "lapse_rate": (2.888000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.2355316870578003, 0.0034299302274682507, (
                2.5685372097670004e-05, 7.898607115053638e-05, 0.00023092742310873004,
                0.0009267891408810075, 0.0034299302274682507)),
            "inc_rate_light": (5.790704428801803, 0.06515531402388164, (
                0.0012013687909759982, 0.0029547824397421945, 0.009495349058625853,
                0.024660847344446225, 0.06515531402388164)),
            "prog_rate": (7.604008390368801, 0.03519818629245, (
                0.024278313376908042, 0.018527521654816238, 0.016457183256448998,
                0.02430078122753447, 0.03271881098903088)),
            "av_pp": (417563417.8841219, 1462271.89516821, (
                1309056.0, 1423968.1149121148, 1409856.0, 1018081.018081018, 0.0)),
            "cv_pp": (208781708.94206095, 731135.947584105, (
                654528.0, 711984.0574560574, 704928.0, 509040.509040509, 0.0)),
        },
    },
    15: {"rows": 301, "months": (0, 75, 150, 225, 300),
        "result_cf": {
            "pols_if": (131.76629004313935, 0.6015907786603037, (
                0.6015907786603037, 0.537175643224312, 0.4548413655844661,
                0.34633741826899606, 0.21015642463627734)),
            "pols_act": (130.18668536181264, 0.5999189280759509, (
                0.5999189280759509, 0.5344083613970836, 0.45027004504670104,
                0.3387993500122046, 0.19992266122190033)),
            "pols_healthy": (120.11333566355249, 0.591948595689562, (
                0.591948595689562, 0.5179950937767177, 0.4181784669517412,
                0.28695032535200377, 0.14331491272385993)),
            "pols_light": (10.073349698260165, 0.05800378875872132, (
                0.007970332386388914, 0.016413267620365917, 0.032091578094959834,
                0.05184902466020083, 0.056607748498040386)),
            "pols_care": (1.5796046813266873, 0.010431819254295203, (
                0.0016718505843527649, 0.002767281827228259, 0.004571320537764993,
                0.007538068256791434, 0.01023376341437699)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (249508.00460139208, 2152.1505966812524, (
                124.66091095972801, 282.44071923054116, 592.3545719305563,
                1383.9973726200872, 0.0)),
            "claims_annuity": (494251.1138023705, 3766.263318062579, (
                493.37058956084843, 727.3585333415356, 1320.414579196703, 2432.226988642554,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (278702.74814480107, 1546.9335560646277, (
                534.0717073847298, 878.3993620818435, 1279.6499407974914,
                1106.9776859423139, 0.0)),
            "claims_lapse": (53329.462867821916, 277.93214980836945, (
                277.93214980836945, 258.7929919542855, 207.98159177196894,
                95.75603460065996, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (32481.831126408473, 121.7321774290962, (
                120.31815573206075, 120.98940438863731, 115.36976594602442,
                98.93102360758958, 0.0)),
            "claim_expenses": (3423.6324820014397, 26.423859006253608, (
                3.083101282899558, 4.875098553552744, 9.062022287154663, 16.793888198886588,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1111696.7930247954, 6298.868735918558, (
                -1553.4366147286362, -2272.856109550396, -3524.8324719298985,
                -5134.682993612091, 0.0)),
        },
        "result_pols": {
            "pols_if": (131.76629004313935, 0.6015907786603037, (
                0.6015907786603037, 0.537175643224312, 0.4548413655844661,
                0.34633741826899606, 0.21015642463627734)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (120.11333566355249, 0.591948595689562, (
                0.591948595689562, 0.5179950937767177, 0.4181784669517412,
                0.28695032535200377, 0.14331491272385993)),
            "pols_light": (10.073349698260165, 0.05800378875872132, (
                0.007970332386388914, 0.016413267620365917, 0.032091578094959834,
                0.05184902466020083, 0.056607748498040386)),
            "pols_care": (1.5796046813266873, 0.010431819254295203, (
                0.0016718505843527649, 0.002767281827228259, 0.004571320537764993,
                0.007538068256791434, 0.01023376341437699)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1349735750379559, 0.0008098229346160155, (
                0.00010918390017189379, 0.0002298992488953956, 0.0004384282669270708,
                0.0006716026270787059, 0.0)),
            "pols_entry_care": (0.024950800460139207, 0.00021521505966812522, (
                1.2466091095972802e-05, 2.8244071923054114e-05, 5.923545719305563e-05,
                0.00013839973726200873, 0.0)),
            "pols_death": (0.30466672193450856, 0.0018451794953420583, (
                0.0003886609055788804, 0.0006155352941290557, 0.0009523864556671229,
                0.0013865992062155569, 0.0)),
            "pols_lapse": (0.08676763208951735, 0.00040115372044386224, (
                0.00040115372044386224, 0.00035716080674561283, 0.00030062788208146747,
                0.0002257330005766745, 0.0)),
            "ann_count": (1.320467522523649, 0.010305871546567537, (
                0.0012483126554836993, 0.0018669292640895415, 0.0034710293583879214,
                0.006551940326770801, 0.0)),
            "mort_rate": (8.638485383, 0.076619291, (
                0.0076005319, 0.013196915, 0.023033884, 0.040220554, 0.076619291)),
            "lapse_rate": (2.4080000000000004, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.2335343353317165, 0.0034299302274682507, (
                4.732224842452512e-05, 0.00012882143892980436, 0.00033445391467750845,
                0.0011228704462626705, 0.0034299302274682507)),
            "inc_rate_light": (5.6972833166141035, 0.06515531402388164, (
                0.002213379356929571, 0.005325901769899633, 0.012581085873395768,
                0.028085807238790058, 0.06515531402388164)),
            "prog_rate": (6.369093912677745, 0.03519818629245, (
                0.015254163660668545, 0.016584143756969046, 0.017791710314815953,
                0.0258170489422606, 0.03271881098903088)),
            "av_pp": (336760119.62418365, 1462271.89516821, (
                1385664.0766080767, 1449167.921376157, 1383648.0524158953,
                848400.8484008487, 0.0)),
            "cv_pp": (168380059.81209183, 731135.947584105, (
                692832.0383040383, 724583.9606880785, 691824.0262079476, 424200.42420042434,
                0.0)),
        },
    },
    16: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.21015642463627787, 0.21015642463627787, (
                0.21015642463627787,)),
            "pols_act": (0.19992266122190086, 0.19992266122190086, (
                0.19992266122190086,)),
            "pols_healthy": (0.14331491272386035, 0.14331491272386035, (
                0.14331491272386035,)),
            "pols_light": (0.056607748498040504, 0.056607748498040504, (
                0.056607748498040504,)),
            "pols_care": (0.010233763414377015, 0.010233763414377015, (
                0.010233763414377015,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_lump": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (0.0, 0.0, (
                0.0,)),
            "claims_dementia": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_void": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (0.0, 0.0, (
                0.0,)),
        },
        "result_pols": {
            "pols_if": (0.21015642463627787, 0.21015642463627787, (
                0.21015642463627787,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_healthy": (0.14331491272386035, 0.14331491272386035, (
                0.14331491272386035,)),
            "pols_light": (0.056607748498040504, 0.056607748498040504, (
                0.056607748498040504,)),
            "pols_care": (0.010233763414377015, 0.010233763414377015, (
                0.010233763414377015,)),
            "pols_dem": (0.0, 0.0, (
                0.0,)),
            "pols_entry_light": (0.0, 0.0, (
                0.0,)),
            "pols_entry_care": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "ann_count": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (0.076619291, 0.076619291, (
                0.076619291,)),
            "lapse_rate": (0.008, 0.008, (
                0.008,)),
            "inc_rate_direct": (0.0034299302274682507, 0.0034299302274682507, (
                0.0034299302274682507,)),
            "inc_rate_light": (0.06515531402388164, 0.06515531402388164, (
                0.06515531402388164,)),
            "prog_rate": (0.03271881098903088, 0.03271881098903088, (
                0.03271881098903088,)),
            "av_pp": (0.0, 0.0, (
                0.0,)),
            "cv_pp": (0.0, 0.0, (
                0.0,)),
        },
    },
    17: {"rows": 361, "months": (0, 90, 180, 270, 360),
        "result_cf": {
            "pols_if": (177.2679552646744, 0.675555523493524, (
                0.675555523493524, 0.61912842293518, 0.5277746417110266,
                0.37696133309195917, 0.18470455416004414)),
            "pols_act": (164.44145589615445, 0.6730885449198445, (
                0.6730885449198445, 0.6090110274633879, 0.49000735767973225,
                0.3088333153484792, 0.14197919425190134)),
            "pols_healthy": (163.57878271597318, 0.6728855550698802, (
                0.6728855550698802, 0.6080432386131245, 0.4866043879526845,
                0.3051879617803865, 0.13963916245803953)),
            "pols_light": (0.8626731801812847, 0.00426636283744408, (
                0.0002029898499642218, 0.0009677888502633865, 0.0034029697270477437,
                0.003645353568092727, 0.0023400317938617934)),
            "pols_care": (12.826499368519926, 0.06828062614884821, (
                0.0024669785736795053, 0.01011739547179223, 0.03776728403129432,
                0.06812801774347997, 0.042725359908142795)),
            "premiums": (1225009.0113167185, 10904.034427701481, (
                10904.034427701481, 9865.978644906883, 0.0, 0.0, 0.0)),
            "claims_lump": (1717872.075016443, 8471.622132658405, (
                429.6043638886734, 1887.4048551908586, 6620.9866616827285,
                7723.9005692742685, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (888571.7191493083, 4414.371253359234, (
                506.9644463441563, 1644.943357914176, 3573.662972151803, 4203.829922863774,
                0.0)),
            "claims_lapse": (108902.87768468558, 737.6210274744546, (
                0.0, 0.0, 673.206684875262, 407.22616138983045, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (45526.468246782475, 146.13247333807905, (
                135.1111046987048, 142.23678917198862, 142.06303600984648,
                116.5549115257488, 0.0)),
            "claim_expenses": (5153.616225049329, 25.414866397975214, (
                1.28881309166602, 5.662214565572576, 19.862959985048185, 23.171701707822805,
                0.0)),
            "commissions": (36750.270339501556, 327.12103283104443, (
                327.12103283104443, 295.97935934720647, 0.0, 0.0, 0.0)),
            "net_cf": (-1577768.0153450512, 13434.902483444539, (
                9503.944666847237, 5889.75206871708, -11029.782314704687,
                -12474.683266761444, 0.0)),
        },
        "result_pols": {
            "pols_if": (177.2679552646744, 0.675555523493524, (
                0.675555523493524, 0.61912842293518, 0.5277746417110266,
                0.37696133309195917, 0.18470455416004414)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (163.57878271597318, 0.6728855550698802, (
                0.6728855550698802, 0.6080432386131245, 0.4866043879526845,
                0.3051879617803865, 0.13963916245803953)),
            "pols_light": (0.8626731801812847, 0.00426636283744408, (
                0.0002029898499642218, 0.0009677888502633865, 0.0034029697270477437,
                0.003645353568092727, 0.0023400317938617934)),
            "pols_care": (12.826499368519926, 0.06828062614884821, (
                0.0024669785736795053, 0.01011739547179223, 0.03776728403129432,
                0.06812801774347997, 0.042725359908142795)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.0788922645353174, 0.00039072093168431395, (
                2.165112969358689e-05, 9.741099729422576e-05, 0.00034658702807670213,
                0.00030062681970444605, 0.0)),
            "pols_entry_care": (0.17178720750164428, 0.0008471622132658405, (
                4.296043638886734e-05, 0.00018874048551908586, 0.0006620986661682729,
                0.0007723900569274268, 0.0)),
            "pols_death": (0.4092535809598423, 0.0021561665077976322, (
                0.00030040184680582744, 0.0005357395153621837, 0.0010748322002183679,
                0.0017931535054444346, 0.0)),
            "pols_lapse": (0.08159738837363693, 0.00044846324015441693, (
                0.00044846324015441693, 8.04612493812812e-05, 0.0003268520123381442,
                0.0002054213935416141, 0.0)),
            "ann_count": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (9.8387015694, 0.083765211, (
                0.0052823095, 0.0099861987, 0.020948299, 0.04014336, 0.083765211)),
            "lapse_rate": (2.3460859328977435, 0.008, (
                0.007970098303771087, 0.0015860806316440649, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (3.7699163226205274, 0.02800610848343991, (
                0.0004644703461790453, 0.002133231476965635, 0.009334511523996362,
                0.018425782859295567, 0.02800610848343991)),
            "inc_rate_light": (2.8212639217080984, 0.018061742298332458, (
                0.000386118492759234, 0.0019224487557774777, 0.008547075283104177,
                0.01182065575394264, 0.018061742298332458)),
            "prog_rate": (361.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "av_pp": (1130385332.0128877, 4230143.696736608, (
                1706589.2396470902, 3227597.1547727725, 4119336.3324243333,
                3964788.2274475456, 0.0)),
            "cv_pp": (402966014.3097983, 2115071.848368304, (
                0.0, 0.0, 2059668.1662121667, 1982394.1137237728, 0.0)),
        },
    },
    18: {"rows": 825, "months": (0, 206, 412, 618, 824),
        "result_cf": {
            "pols_if": (358.1744172632081, 0.8977190588301175, (
                0.8977190588301175, 0.5676636545509861, 0.4919715092147806,
                0.2937901343722267, 0.008473297250081432)),
            "pols_act": (344.40323933783714, 0.8976842471519688, (
                0.8976842471519688, 0.5663399305023629, 0.4826534889713852,
                0.24678413352638756, 0.003567074484801932)),
            "pols_healthy": (344.40323933783714, 0.8976842471519688, (
                0.8976842471519688, 0.5663399305023629, 0.4826534889713852,
                0.24678413352638756, 0.003567074484801932)),
            "pols_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_care": (13.771177925370969, 0.05356976386478365, (
                3.481167814868603e-05, 0.0013237240486231989, 0.009318020243395394,
                0.047006000845839085, 0.0049062227652795)),
            "premiums": (6221258.646810101, 26391.916866267882, (
                26391.916866267882, 16650.39395676947, 0.0, 0.0, 0.0)),
            "claims_lump": (1021104.3843283642, 4480.555268818799, (
                13.92725172673899, 70.16319167711767, 477.4830238697158, 3277.0145781300967,
                0.0)),
            "claims_annuity": (3761461.7992894687, 15088.468310290242, (
                8.356589236236935, 319.14274295397007, 2149.551941203523,
                12472.720352157396, 0.0)),
            "claims_dementia": (1413969.8351081759, 4947.233982496635, (
                40.86592382839883, 205.65777452273568, 1387.9282653249177,
                4054.352907659607, 0.0)),
            "claims_death": (2533906.004965327, 9074.774650663687, (
                14.924322508619033, 464.2869594730039, 3319.1112941523916,
                8357.380734003484, 0.0)),
            "claims_lapse": (475896.4168349933, 1820.150983189504, (
                0.0, 0.0, 1745.9898867018946, 897.0061839770951, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (123528.3155264223, 195.8333451389255, (
                179.5438117660235, 158.97323225448622, 192.91934931102375,
                161.31544978218724, 0.0)),
            "claim_expenses": (34679.24223544142, 145.48191349685936, (
                0.2861296181216996, 3.2538917063235355, 21.524534692324494,
                110.57710808938646, 0.0)),
            "commissions": (186637.75940430304, 791.7575059880364, (
                791.7575059880364, 499.51181870308403, 0.0, 0.0, 0.0)),
            "net_cf": (-3329925.110882394, 33606.510907208925, (
                25342.25533159571, 14929.404345478748, -9294.50829525579,
                -29330.367313799255, 0.0)),
        },
        "result_pols": {
            "pols_if": (358.1744172632081, 0.8977190588301175, (
                0.8977190588301175, 0.5676636545509861, 0.4919715092147806,
                0.2937901343722267, 0.008473297250081432)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (344.40323933783714, 0.8976842471519688, (
                0.8976842471519688, 0.5663399305023629, 0.4826534889713852,
                0.24678413352638756, 0.003567074484801932)),
            "pols_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_care": (13.771177925370969, 0.05356976386478365, (
                3.481167814868603e-05, 0.0013237240486231989, 0.009318020243395394,
                0.047006000845839085, 0.0049062227652795)),
            "pols_dem": (13.393469338430739, 0.04316163222384889, (
                4.110648364884145e-06, 0.0019040501549701574, 0.013822245318769943,
                0.04202710557163983, 0.004716601474132326)),
            "pols_entry_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_care": (0.2042208768656728, 0.0008961110537637597, (
                2.785450345347798e-06, 1.4032638335423533e-05, 9.549660477394316e-05,
                0.0006554029156260194, 0.0)),
            "pols_death": (0.46581646750499567, 0.0017650408115494755, (
                4.390836432398989e-05, 8.317480200083427e-05, 0.0003247880103764533,
                0.0012253200690426418, 0.0)),
            "pols_lapse": (0.4234292940750379, 0.005314705656319623, (
                0.005314705656319623, 0.0002493072767620436, 0.00032268575099116006,
                0.00016417879932810125, 0.0)),
            "ann_count": (12.143055770226843, 0.04892764724538314, (
                3.7622617819412376e-05, 0.0010100367124865675, 0.006802994659745305,
                0.04045476012000821, 0.0)),
            "mort_rate": (23.947077642159993, 0.18639361, (
                0.00058672533, 0.0017485844, 0.0076005319, 0.036658259, 0.18639361)),
            "lapse_rate": (9.384619581098976, 0.0687806371091242, (
                0.0687806371091242, 0.005270620164177682, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (32.06644200728079, 0.4005245333653596, (
                3.7235146155477754e-05, 0.00029733319329208036, 0.0023742898030832587,
                0.03186928946820351, 0.4005245333653596)),
            "inc_rate_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prog_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (6047938251.442383, 11515391.174449652, (
                339939.75752127875, 5621683.637273878, 10821611.312795313, 10927186.5508589,
                0.0)),
            "cv_pp": (2191348876.883009, 5757695.587224826, (
                0.0, 0.0, 5410805.656397657, 5463593.27542945, 0.0)),
        },
    },
    19: {"rows": 421, "months": (0, 105, 210, 315, 420),
        "result_cf": {
            "pols_if": (115.1301729827013, 0.4971800908708179, (
                0.4971800908708179, 0.4181585275761179, 0.2993889301120541,
                0.12639088786639352, 0.008473297250081493)),
            "pols_act": (102.25173008428274, 0.48849202950544746, (
                0.48849202950544746, 0.3963410489256493, 0.25322480187353474,
                0.0808227976558444, 0.0035670744848019555)),
            "pols_healthy": (102.25173008428274, 0.48849202950544746, (
                0.48849202950544746, 0.3963410489256493, 0.25322480187353474,
                0.0808227976558444, 0.0035670744848019555)),
            "pols_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_care": (12.87844289841856, 0.05356976386478389, (
                0.008688061365370437, 0.02181747865046857, 0.04616412823851935,
                0.045568090210549146, 0.004906222765279538)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (973030.7465181401, 4480.5552688188245, (
                483.2590185592626, 1335.2064133338533, 3362.5393797650668,
                3870.202808168472, 0.0)),
            "claims_annuity": (3551221.652686133, 15088.468310290325, (
                2004.3427950035368, 5262.757461341465, 12205.15264609391,
                13618.880371890062, 0.0)),
            "claims_dementia": (1273491.4197486485, 4947.233982496663, (
                1405.795320340975, 2447.6935191955113, 4149.296556982794, 4300.394785132283,
                0.0)),
            "claims_death": (2191822.641138495, 9074.774650663743, (
                3340.534386432402, 6067.977144556581, 8591.691902055825, 4087.012118598543,
                0.0)),
            "claims_lapse": (368375.75007053756, 1757.2593197361768, (
                1757.2593197361768, 1520.4701625139826, 922.1550402285159,
                186.50892134732808, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (29134.99873854586, 100.56148341324632, (
                99.43601817416358, 97.98787231613062, 83.84335607812086, 42.30096024898226,
                0.0)),
            "claim_expenses": (32505.66910527255, 145.4819134968602, (
                21.80412455486295, 49.81662489568769, 113.71684927960077,
                122.61189742357423, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-8419582.878005773, 33540.7199634329, (
                -9112.43098280138, -16781.90919815321, -29428.395730483833,
                -26227.91186280925, 0.0)),
        },
        "result_pols": {
            "pols_if": (115.1301729827013, 0.4971800908708179, (
                0.4971800908708179, 0.4181585275761179, 0.2993889301120541,
                0.12639088786639352, 0.008473297250081493)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (102.25173008428274, 0.48849202950544746, (
                0.48849202950544746, 0.3963410489256493, 0.25322480187353474,
                0.0808227976558444, 0.0035670744848019555)),
            "pols_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_care": (12.87844289841856, 0.05356976386478389, (
                0.008688061365370437, 0.02181747865046857, 0.04616412823851935,
                0.045568090210549146, 0.004906222765279538)),
            "pols_dem": (12.09113155846297, 0.043161632223849056, (
                0.012875523838937083, 0.0274304805633648, 0.04173018841636434,
                0.03457014883319656, 0.004716601474132357)),
            "pols_entry_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_care": (0.19460614930362802, 0.0008961110537637649, (
                9.665180371185252e-05, 0.00026704128266677067, 0.0006725078759530134,
                0.0007740405616336944, 0.0)),
            "pols_death": (0.42056900885480586, 0.001765040811549485, (
                0.00032729074021437086, 0.0006178019185342844, 0.0012373120086629098,
                0.0016892696771385477, 0.0)),
            "pols_lapse": (0.06813778476593073, 0.00032658920114738153, (
                0.00032658920114738153, 0.0002646691138263107, 0.0001684636015193737,
                5.3172692279852515e-05, 0.0)),
            "ann_count": (11.476450222654078, 0.048927647245383385, (
                0.0063434304932746, 0.01687380949179586, 0.03957681114749499,
                0.04408159932593303, 0.0)),
            "mort_rate": (22.983706269999995, 0.18639361, (
                0.0076005319, 0.015884066, 0.036658259, 0.083923156, 0.18639361)),
            "lapse_rate": (3.368000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (31.850851851220796, 0.4005245333653596, (
                0.0023742898030832587, 0.008085196829063213, 0.03186928946820351,
                0.11492409331283117, 0.4005245333653596)),
            "inc_rate_light": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "prog_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (3750821033.4182577, 11515391.174449652, (
                10761282.452466452, 11489592.726046547, 10947825.309581382,
                7015214.515214516, 0.0)),
            "cv_pp": (1875410516.7091289, 5757695.587224826, (
                5380641.226233226, 5744796.363023274, 5473912.654790691, 3507607.257607258,
                0.0)),
        },
    },
    20: {"rows": 181, "months": (0, 45, 90, 135, 180),
        "result_cf": {
            "pols_if": (106.1941742614888, 0.7438069828189694, (
                0.7438069828189694, 0.6782809308452161, 0.5984279590291244,
                0.500601373506001, 0.3860782618197727)),
            "pols_act": (105.12054595306287, 0.741987025019717, (
                0.741987025019717, 0.6746738570753412, 0.5926336490970557,
                0.4920725938542142, 0.37681086883805975)),
            "pols_healthy": (79.7673963212725, 0.6924816555920292, (
                0.6924816555920292, 0.5784868786549876, 0.44010155059480094,
                0.3023552701766856, 0.19203058881330481)),
            "pols_light": (25.3531496317904, 0.19309904654809254, (
                0.04950536942768784, 0.09618697842035365, 0.15253209850225483,
                0.1897173236775286, 0.18478028002475494)),
            "pols_care": (1.0736283084259077, 0.009498796663006176, (
                0.0018199577992523014, 0.0036070737698748767, 0.005794309932068585,
                0.008528779651786755, 0.009267392981712924)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (329910.58754221565, 2626.0521181646195, (
                765.3849258737764, 1275.129359613405, 2137.8247537195293,
                2566.8982737777437, 0.0)),
            "claims_annuity": (501244.04378074576, 4341.2370353580445, (
                939.4247676717358, 1784.9074632428017, 2739.780146187227,
                3943.2144944525417, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (436838.9667916595, 3805.212441942229, (
                1657.1203932797634, 2297.07775516455, 3156.113169810003, 3004.456103538822,
                0.0)),
            "claims_lapse": (125102.41561153173, 950.8405629238571, (
                950.5129332148624, 939.6703601640883, 816.3811297295108, 488.7059109565865,
                0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (24032.210951138513, 148.76139656379388, (
                148.76139656379388, 143.95943001207806, 137.48112393147315,
                124.4869773128874, 0.0)),
            "claim_expenses": (2595.0425495106097, 21.913881962755394, (
                5.182962140250849, 9.494203292135094, 14.508186295603776, 20.41243005370588,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1419723.2672268017, 10747.60552816539, (
                -4466.3873787441835, -6450.238571489059, -9002.088509673345,
                -10148.174190092286, 0.0)),
        },
        "result_pols": {
            "pols_if": (106.1941742614888, 0.7438069828189694, (
                0.7438069828189694, 0.6782809308452161, 0.5984279590291244,
                0.500601373506001, 0.3860782618197727)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (79.7673963212725, 0.6924816555920292, (
                0.6924816555920292, 0.5784868786549876, 0.44010155059480094,
                0.3023552701766856, 0.19203058881330481)),
            "pols_light": (25.3531496317904, 0.19309904654809254, (
                0.04950536942768784, 0.09618697842035365, 0.15253209850225483,
                0.1897173236775286, 0.18478028002475494)),
            "pols_care": (1.0736283084259077, 0.009498796663006176, (
                0.0018199577992523014, 0.0036070737698748767, 0.005794309932068585,
                0.008528779651786755, 0.009267392981712924)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.28582681940057286, 0.0020179393383004877, (
                0.0010848233476056627, 0.0015236199852272701, 0.0019320612568331722,
                0.0016856423853567866, 0.0)),
            "pols_entry_care": (0.016495529377110782, 0.00013130260590823098, (
                3.826924629368882e-05, 6.375646798067025e-05, 0.00010689123768597647,
                0.00012834491368888718, 0.0)),
            "pols_death": (0.2878397913781807, 0.002463481691269674, (
                0.0008707426494950053, 0.0011180242308245628, 0.0015673837711127512,
                0.0020988573922590004, 0.0)),
            "pols_lapse": (0.06988892962101596, 0.0004958770164598997, (
                0.0004958770164598997, 0.00045066044169385193, 0.0003954507243297483,
                0.00032782300454176094, 0.0)),
            "ann_count": (1.0025581071445084, 0.008682474070716088, (
                0.001888466426563774, 0.0035698149264856032, 0.005479560292374456,
                0.007886428988905085, 0.0)),
            "mort_rate": (4.968448638000001, 0.052978566, (
                0.013171627, 0.017395538, 0.025229969, 0.036587822, 0.052978566)),
            "lapse_rate": (1.4480000000000004, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.11782628262765435, 0.001347135627059577, (
                0.0001567149395033696, 0.00026343623925424205, 0.0005939367741133728,
                0.0010581871374917959, 0.0013428964535284512)),
            "inc_rate_light": (8.8810357464175, 0.0684212047533246, (
                0.018798880903405975, 0.03160562580993574, 0.05268042125882925,
                0.06690046650240655, 0.06760746637887918)),
            "prog_rate": (1.1380563344108148, 0.00708425649208104, (
                0.00708425649208104, 0.006369710516528724, 0.006695655321191629,
                0.006431624075020346, 0.00529574272094781)),
            "av_pp": (306195281.2550093, 2141183.8464963073, (
                1916832.0, 2085096.1682641683, 2064431.9999999998, 1490761.4907614908,
                0.0)),
            "cv_pp": (306195281.2550093, 2141183.8464963073, (
                1916832.0, 2085096.1682641683, 2064431.9999999998, 1490761.4907614908,
                0.0)),
        },
    },
    21: {"rows": 178, "months": (0, 44, 88, 132, 177),
        "result_cf": {
            "pols_if": (80.9189581129156, 0.7455004799972128, (
                0.7455004799972128, 0.5890407756058967, 0.4467239925036745,
                0.31797514402891286, 0.2020650841130303)),
            "pols_act": (79.81040820570709, 0.7439859969653266, (
                0.7439859969653266, 0.5855025445955565, 0.44068210231052896,
                0.30882884516455866, 0.19194788861570986)),
            "pols_healthy": (71.35837826952839, 0.7208316155728389, (
                0.7208316155728389, 0.5463100001201212, 0.3881052015840795,
                0.25083439204547614, 0.13914178606795924)),
            "pols_light": (8.452029936178718, 0.05801928899251251, (
                0.02315438139248768, 0.03919254447543531, 0.052576900726449424,
                0.057994453119082544, 0.052806102547750616)),
            "pols_care": (1.1085499072085094, 0.010399686606188114, (
                0.0015144830318861893, 0.003538231010340144, 0.0060418901931454955,
                0.009146298864354184, 0.01011719549732046)),
            "premiums": (454058.8262375478, 9225.42636237005, (
                9225.42636237005, 7260.231552984901, 0.0, 0.0, 0.0)),
            "claims_lump": (114352.17020123254, 1068.2029292025018, (
                228.13153551892538, 381.2433891545814, 682.2297702178353, 956.2349216751525,
                0.0)),
            "claims_annuity": (324973.25983275945, 3005.8414687566874, (
                589.5204266124167, 1130.1489089353095, 1730.187773191017, 2645.256048912019,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (319539.6430371835, 2605.2949558147056, (
                889.8061170407276, 1683.3310338165923, 2380.003152216316,
                2462.0759712816816, 0.0)),
            "claims_lapse": (330772.79534534796, 2657.2381623554215, (
                1727.1994762746879, 2535.299138519204, 2356.943809805411, 1582.088531199091,
                0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (18029.10396738486, 149.10009599944257, (
                149.10009599944257, 125.0189566798365, 102.62908951680707,
                79.07242495872791, 0.0)),
            "claim_expenses": (2285.3444698282274, 21.202382720055976, (
                4.435888077169868, 7.772326760475666, 12.26322802385151, 19.179985024372563,
                0.0)),
            "commissions": (13621.76478712643, 276.76279087110146, (
                276.76279087110146, 217.80694658954704, 0.0, 0.0, 0.0)),
            "net_cf": (-669515.2554033152, 7818.8640551428225, (
                5360.470031975579, 1179.6108525293548, -7264.256822971236,
                -7743.907883051044, 0.0)),
        },
        "result_pols": {
            "pols_if": (80.9189581129156, 0.7455004799972128, (
                0.7455004799972128, 0.5890407756058967, 0.4467239925036745,
                0.31797514402891286, 0.2020650841130303)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (71.35837826952839, 0.7208316155728389, (
                0.7208316155728389, 0.5463100001201212, 0.3881052015840795,
                0.25083439204547614, 0.13914178606795924)),
            "pols_light": (8.452029936178718, 0.05801928899251251, (
                0.02315438139248768, 0.03919254447543531, 0.052576900726449424,
                0.057994453119082544, 0.052806102547750616)),
            "pols_care": (1.1085499072085094, 0.010399686606188114, (
                0.0015144830318861893, 0.003538231010340144, 0.0060418901931454955,
                0.009146298864354184, 0.01011719549732046)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.133192856434824, 0.0008894631386396715, (
                0.0005703789835297757, 0.0006587824014781931, 0.0007975835941542094,
                0.0008540489583122854, 0.0)),
            "pols_entry_care": (0.022870434040246506, 0.00021364058584050035, (
                4.5626307103785076e-05, 7.624867783091628e-05, 0.00013644595404356706,
                0.00019124698433503048, 0.0)),
            "pols_death": (0.2740066253772585, 0.0018256389276865537, (
                0.0012348577696060115, 0.0013407470168127881, 0.0015652846861911839,
                0.0017565697943953107, 0.0)),
            "pols_lapse": (0.26942877050692426, 0.002522293457658628, (
                0.002522293457658628, 0.0019836660050469306, 0.0014910034191991863,
                0.0010426393515960335, 0.0)),
            "ann_count": (0.8799557556895021, 0.008238880673762359, (
                0.0015898582489510395, 0.003004046263832987, 0.004662556433426947,
                0.0072103515205278095, 0.0)),
            "mort_rate": (7.152511415000001, 0.076619291, (
                0.019125736, 0.025278646, 0.036658259, 0.053079936, 0.076619291)),
            "lapse_rate": (7.119999999999999, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "inc_rate_direct": (0.21911623819679205, 0.0034299302274682507, (
                0.00023092742310873004, 0.00038881702956717484, 0.0009267891408810075,
                0.0019818057816392387, 0.0034299302274682507)),
            "inc_rate_light": (5.110150598361832, 0.06515531402388164, (
                0.009495349058625853, 0.014470518233237726, 0.024660847344446225,
                0.04085798369264037, 0.06515531402388164)),
            "prog_rate": (4.310443363208913, 0.03519818629245, (
                0.016457183256448998, 0.017926100790465287, 0.02430078122753447,
                0.031000529653052437, 0.03271881098903088)),
            "av_pp": (215868313.1543787, 1618943.8839362324, (
                725073.4037569114, 1278087.708348474, 1580776.9314649317, 1517388.087047826,
                0.0)),
            "cv_pp": (215425013.1543787, 1618943.8839362324, (
                684773.4037569114, 1278087.708348474, 1580776.9314649317, 1517388.087047826,
                0.0)),
        },
    },
    22: {"rows": 157, "months": (0, 39, 78, 117, 156),
        "result_cf": {
            "pols_if": (66.03610131511576, 0.6689971010354824, (
                0.6689971010354824, 0.5356776116037207, 0.41325409944558944,
                0.3015037877852686, 0.2020650841130301)),
            "pols_act": (64.96766291780058, 0.6666336108064053, (
                0.6666336108064053, 0.5312840056011622, 0.40636511243387996,
                0.2920326843090852, 0.19194788861570966)),
            "pols_healthy": (57.08035662226351, 0.635717347018844, (
                0.635717347018844, 0.48664825508455845, 0.35159293883163795,
                0.2340777702473143, 0.1391417860679591)),
            "pols_light": (7.887306295537076, 0.05801928899251246, (
                0.030916263787561245, 0.044635750516603685, 0.054772173602242034,
                0.057954914061770876, 0.05280610254775055)),
            "pols_care": (1.0684383973151772, 0.01039968660618811, (
                0.0023634902290771485, 0.0043936060025586195, 0.006888987011709481,
                0.009471103476183395, 0.010117195497320455)),
            "premiums": (270008.78466750734, 8266.256773999425, (
                8266.256773999425, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (109032.43980442388, 1068.2029292025013, (
                317.77973527649027, 445.86090544347536, 753.6871694549008,
                941.8873793089095, 0.0)),
            "claims_annuity": (309967.3674056531, 3005.8414687566865, (
                841.4136794295915, 1327.67986825179, 1963.5147588295883, 2755.5396265122668,
                0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (297501.2840825416, 2605.294955814704, (
                1321.6102272743058, 2138.3900940839467, 2490.950605448027,
                2265.449454482478, 0.0)),
            "claims_lapse": (289324.12274207594, 2657.2381623554215, (
                2223.014397328836, 2630.1981580809297, 2216.9095297584104,
                1444.602160013771, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (14517.756192358902, 133.7994202070965, (
                133.7994202070965, 113.69307337095228, 93.07824728048213, 72.06498723873057,
                0.0)),
            "claim_expenses": (2177.704016726374, 21.202382720055965, (
                6.183840743058934, 9.428937478493879, 14.010935686070356,
                18.848478347452534, 0.0)),
            "commissions": (8100.263540025219, 247.98770321998273, (
                247.98770321998273, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-760612.1531162977, 7817.3032421685475, (
                3174.467770520063, -6665.251036709588, -7532.151246457479,
                -7498.392085903608, 0.0)),
        },
        "result_pols": {
            "pols_if": (66.03610131511576, 0.6689971010354824, (
                0.6689971010354824, 0.5356776116037207, 0.41325409944558944,
                0.3015037877852686, 0.2020650841130301)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (57.08035662226351, 0.635717347018844, (
                0.635717347018844, 0.48664825508455845, 0.35159293883163795,
                0.2340777702473143, 0.1391417860679591)),
            "pols_light": (7.887306295537076, 0.05801928899251246, (
                0.030916263787561245, 0.044635750516603685, 0.054772173602242034,
                0.057954914061770876, 0.05280610254775055)),
            "pols_care": (1.0684383973151772, 0.01039968660618811, (
                0.0023634902290771485, 0.0043936060025586195, 0.006888987011709481,
                0.009471103476183395, 0.010117195497320455)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1209317010578349, 0.0008894631386396705, (
                0.000666501211170951, 0.0007725309769039128, 0.000822897625545424,
                0.0007969954766311989, 0.0)),
            "pols_entry_care": (0.021806487960884774, 0.00021364058584050026, (
                6.355594705529806e-05, 8.917218108869507e-05, 0.00015073743389098016,
                0.0001883774758617819, 0.0)),
            "pols_death": (0.24781817839849607, 0.0018256389276865527, (
                0.0013575303198560186, 0.0014982490791076327, 0.001619193210840282,
                0.0016846698936038539, 0.0)),
            "pols_lapse": (0.21911383852395566, 0.0022591461585624935, (
                0.0022591461585624935, 0.0017989988027595823, 0.0013742815712752896,
                0.0009858683057839112, 0.0)),
            "ann_count": (0.8402491744304811, 0.008238880673762354, (
                0.002221559455039519, 0.0035462113703766743, 0.0053098727329887775,
                0.007519326793822364, 0.0)),
            "mort_rate": (6.7285153310000005, 0.076619291, (
                0.023033884, 0.030444349, 0.040220554, 0.053079936, 0.076619291)),
            "lapse_rate": (6.279999999999999, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "inc_rate_direct": (0.21387622832557085, 0.0034299302274682507, (
                0.00033445391467750845, 0.0005256336066092926, 0.0011228704462626705,
                0.0019818057816392387, 0.0034299302274682507)),
            "inc_rate_light": (4.893276787293576, 0.06515531402388164, (
                0.012581085873395768, 0.01904942969791634, 0.028085807238790058,
                0.04085798369264037, 0.06515531402388164)),
            "prog_rate": (3.9677116341407634, 0.03519818629245, (
                0.017791710314815953, 0.018242495895554232, 0.0258170489422606,
                0.031000529653052437, 0.03271881098903088)),
            "av_pp": (198068108.40116265, 1618943.8839362324, (
                984006.4525720424, 1462034.4127224127, 1613140.695542609, 1465309.465309465,
                0.0)),
            "cv_pp": (198068108.40116265, 1618943.8839362324, (
                984006.4525720424, 1462034.4127224127, 1613140.695542609, 1465309.465309465,
                0.0)),
        },
    },
    23: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (154.02641918612193, 0.6515325069837269, (
                0.6515325069837269, 0.6126482508514624, 0.5367147125280216,
                0.4300343410603486, 0.2789148842690028)),
            "pols_act": (144.65155727494243, 0.6476721054189376, (
                0.6476721054189376, 0.602694606742355, 0.5110790815782005,
                0.37692594803599155, 0.21471392137035314)),
            "pols_healthy": (130.83483059774932, 0.6436279409757635, (
                0.6436279409757635, 0.5890423017548123, 0.46844569227865035,
                0.2932195590522308, 0.13635844273655506)),
            "pols_light": (13.816726677193103, 0.08846625672961633, (
                0.004044164443174075, 0.013652304987542678, 0.04263338929955013,
                0.08370638898376073, 0.07835547863379808)),
            "pols_care": (9.374861911179533, 0.06694627253719306, (
                0.003860401564789291, 0.009953644109107367, 0.025635630949821162,
                0.05310839302435703, 0.06420096289864968)),
            "premiums": (2563556.939725741, 44430.30643173912, (
                44430.30643173912, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (1309778.3903182158, 8574.822772315734, (
                520.3179683567539, 1560.375984162466, 4150.389330284783, 7985.237792775129,
                0.0)),
            "claims_annuity": (2658224.46097477, 19031.77436048181, (
                1184.0760667934483, 2798.1280671507325, 7327.248956900228,
                15235.951073463088, 0.0)),
            "claims_dementia": (1372592.7005563425, 7378.128418111659, (
                1939.3012254471669, 3070.40001072847, 4523.997490621645, 6090.854463276934,
                0.0)),
            "claims_death": (2972318.097952701, 18010.442502232847, (
                3299.3502459463484, 7667.541557527911, 12893.981580525744,
                16223.243387285907, 0.0)),
            "claims_lapse": (547648.8329385547, 3309.8924396207058, (
                0.0, 3301.0034898393637, 3028.6447679516145, 1956.305081973364, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (38197.75107726287, 138.85308136016812, (
                130.30650139674538, 137.98828726734817, 136.13680603693177,
                122.83898678967564, 0.0)),
            "claim_expenses": (25341.806148066193, 172.36731201448595, (
                15.04118551254711, 31.94674033034296, 73.63375005294972, 139.96515240008966,
                0.0)),
            "commissions": (76906.70819177222, 1332.9091929521735, (
                1332.9091929521735, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-6437451.808431946, 49488.708465860625, (
                36009.00404533393, -18567.384137006633, -32134.03268237389,
                -47754.39593796418, 0.0)),
        },
        "result_pols": {
            "pols_if": (154.02641918612193, 0.6515325069837269, (
                0.6515325069837269, 0.6126482508514624, 0.5367147125280216,
                0.4300343410603486, 0.2789148842690028)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (130.83483059774932, 0.6436279409757635, (
                0.6436279409757635, 0.5890423017548123, 0.46844569227865035,
                0.2932195590522308, 0.13635844273655506)),
            "pols_light": (13.816726677193103, 0.08846625672961633, (
                0.004044164443174075, 0.013652304987542678, 0.04263338929955013,
                0.08370638898376073, 0.07835547863379808)),
            "pols_care": (9.374861911179533, 0.06694627253719306, (
                0.003860401564789291, 0.009953644109107367, 0.025635630949821162,
                0.05310839302435703, 0.06420096289864968)),
            "pols_dem": (14.165180746095217, 0.07424224693563303, (
                0.012109005733557124, 0.027751575329687167, 0.048313178921982475,
                0.06817170491119828, 0.0728416692611891)),
            "pols_entry_light": (0.24729104618513847, 0.0014558966719380997, (
                0.00011704982057574411, 0.00039439892425399985, 0.0010043381502685051,
                0.0013527331850484677, 0.0)),
            "pols_entry_care": (0.13097783903182159, 0.0008574822772315734, (
                5.203179683567539e-05, 0.0001560375984162466, 0.00041503893302847827,
                0.0007985237792775128, 0.0)),
            "pols_death": (0.29601386679381037, 0.0021383628453488387, (
                0.00029243496988600105, 0.0004911966443111393, 0.000831897530890465,
                0.0014288208554696002, 0.0)),
            "pols_lapse": (0.07660375592091448, 0.00041280938507371265, (
                0.0001358620555609382, 0.0004028597544196444, 0.00034121139992266265,
                0.0002509794347638974, 0.0)),
            "ann_count": (8.203397559729797, 0.059178782702259895, (
                0.003525784814273295, 0.00843705876059259, 0.022456599754710527,
                0.047222339464805946, 0.0)),
            "mort_rate": (5.9503426709000005, 0.052978566, (
                0.0052823095, 0.009109523, 0.01585355, 0.027688519, 0.052978566)),
            "lapse_rate": (2.025787961202872, 0.008, (
                0.002515651770076436, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (1.1274077957238233, 0.011629901751714635, (
                0.00018098777045268933, 0.0006513393622856978, 0.002116079371438838,
                0.006362052888776451, 0.0111230909780631)),
            "inc_rate_light": (9.545869801205594, 0.07247931264660128, (
                0.0021823133482668693, 0.008034715124785742, 0.025727758845635863,
                0.05536055736885576, 0.07247931264660128)),
            "prog_rate": (29.660954775869534, 0.1255865786682069, (
                0.1255865786682069, 0.10905006481829639, 0.09356982862053607,
                0.0921889846438512, 0.07424963896462407)),
            "av_pp": (4220242511.4129972, 17912830.71581057, (
                11486772.927773736, 16387854.35191835, 17752307.03685793, 15589365.58936559,
                0.0)),
            "cv_pp": (1706386949.4847016, 8956415.357905285, (
                0.0, 8193927.175959175, 8876153.518428965, 7794682.794682795, 0.0)),
        },
    },
    24: {"rows": 538, "months": (0, 134, 268, 402, 537),
        "result_cf": {
            "pols_if": (305.97130715336783, 0.97901841874457, (
                0.97901841874457, 0.6743229166406162, 0.6035049994114577,
                0.45298307388135356, 0.1984936188749103)),
            "pols_act": (294.93686214594413, 0.97901841874457, (
                0.97901841874457, 0.6714021467978248, 0.5916246698538861,
                0.4162366672763986, 0.1457882388606973)),
            "pols_healthy": (293.14129882009405, 0.9789801426495296, (
                0.9789801426495296, 0.670995954720464, 0.5900283669975395,
                0.4091665769227622, 0.13884273957720267)),
            "pols_light": (1.79556332585013, 0.009288837852177316, (
                3.827609504041904e-05, 0.00040619207736075646, 0.001596302856346546,
                0.0070700903536363505, 0.006945499283494632)),
            "pols_care": (11.034445007423649, 0.059112233621088035, (
                0.0, 0.0029207698427912913, 0.011880329557571788, 0.03674640660495498,
                0.052705380014213016)),
            "premiums": (6182015.64849937, 35832.07412605126, (
                35832.07412605126, 24573.31857280039, 0.0, 0.0, 0.0)),
            "claims_lump": (1572908.2192547347, 9493.595185004895, (
                0.0, 397.8412325675063, 1375.9131437299932, 5115.539660946959, 0.0)),
            "claims_annuity": (2931792.088784835, 16786.986524736178, (
                0.0, 896.6559396846889, 2923.3491447381903, 9395.77697324389, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1973126.115985772, 9437.880192556919, (
                9.90503396290771, 851.9718016326258, 4014.1564686136353, 8186.720644797925,
                0.0)),
            "claims_lapse": (349936.58647358115, 1775.5627638386168, (
                0.0, 0.0, 1753.1494167789815, 1264.5608697942077, 0.0)),
            "claims_void": (3.6896169185695684, 1.6166444165595966, (
                0.8568911921703468, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (90220.72054561811, 195.80368374891398, (
                195.80368374891398, 167.6871580225382, 186.60129206034466,
                174.14765801388785, 0.0)),
            "claim_expenses": (24219.259143538708, 138.98808950711364, (
                0.0, 7.526722094915226, 24.19927544448273, 78.27084821533867, 0.0)),
            "commissions": (176054.08431318513, 1008.6647611327446, (
                0.0, 737.1995571840116, 0.0, 0.0, 0.0)),
            "net_cf": (-936245.1156188129, 35625.50851714727, (
                35625.50851714727, 21514.436161614103, -10277.368741365626,
                -24215.01665501221, 0.0)),
        },
        "result_pols": {
            "pols_if": (305.97130715336783, 0.97901841874457, (
                0.97901841874457, 0.6743229166406162, 0.6035049994114577,
                0.45298307388135356, 0.1984936188749103)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (293.14129882009405, 0.9789801426495296, (
                0.9789801426495296, 0.670995954720464, 0.5900283669975395,
                0.4091665769227622, 0.13884273957720267)),
            "pols_light": (1.79556332585013, 0.009288837852177316, (
                3.827609504041904e-05, 0.00040619207736075646, 0.001596302856346546,
                0.0070700903536363505, 0.006945499283494632)),
            "pols_care": (11.034445007423649, 0.059112233621088035, (
                0.0, 0.0029207698427912913, 0.011880329557571788, 0.03674640660495498,
                0.052705380014213016)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.142227991816256, 0.0008360542993327467, (
                1.380245023063613e-05, 3.628583570195402e-05, 0.0001301765994875294,
                0.00047764768298696667, 0.0)),
            "pols_entry_care": (0.15739065119131496, 0.0009493595185004895, (
                0.0, 3.9784123256750635e-05, 0.00013759131437299932, 0.0005115539660946959,
                0.0)),
            "pols_death": (0.39439438622862305, 0.0021516932739496604, (
                0.00011335890884608957, 0.00019328879263096456, 0.00048052802275872023,
                0.0011425516279078155, 0.0)),
            "pols_lapse": (0.3861105535373181, 0.006778272662102165, (
                0.006778272662102165, 0.00035499019101829093, 0.0003954750597082492,
                0.00027757031602545324, 0.0)),
            "ann_count": (9.417405184980728, 0.05419671080863897, (
                0.0, 0.00285387965383947, 0.009203343447409404, 0.030181029818991508, 0.0)),
            "mort_rate": (9.453394625, 0.076619291, (
                0.001388528, 0.0034026481, 0.0091268663, 0.025278646, 0.076619291)),
            "lapse_rate": (6.782630737871346, 0.08, (
                0.08, 0.006328503828288704, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (1.3964445819908724, 0.01820795054204217, (
                3.539058599100131e-05, 0.0001357446351347669, 0.0005447303044944986,
                0.00291324528500618, 0.01820795054204217)),
            "inc_rate_light": (5.668489101528744, 0.05928431882325443, (
                0.00016918566123248543, 0.000648930929255524, 0.002647532358146549,
                0.01400840762447119, 0.05928431882325443)),
            "prog_rate": (466.74040007438276, 1.0, (
                0.9298310604903333, 0.9510903820200848, 0.8329806810621682,
                0.6996579597585755, 1.0)),
            "av_pp": (3229659343.9953966, 9556991.314849373, (
                87377.64030841229, 4466232.407665557, 8866042.870426869, 9111643.40554519,
                0.0)),
            "cv_pp": (1137471148.3623405, 4778495.6574246865, (
                0.0, 0.0, 4433021.4352134345, 4555821.702772595, 0.0)),
        },
    },
    25: {"rows": 516, "months": (0, 128, 257, 386, 515),
        "result_cf": {
            "pols_if": (285.8529510512368, 0.8552445711692593, (
                0.8552445711692593, 0.666097858722451, 0.5936559333087906,
                0.4441678404542593, 0.1984936188749099)),
            "pols_act": (274.8203229317792, 0.8550205878359118, (
                0.8550205878359118, 0.6625438770815827, 0.5805246155055532,
                0.4058203018306078, 0.14578823886069697)),
            "pols_healthy": (273.0270865587249, 0.8548710769441816, (
                0.8548710769441816, 0.6620764079678122, 0.5786925013448034,
                0.39842465417544887, 0.13884273957720236)),
            "pols_light": (1.7932363730543122, 0.009288837852177297, (
                0.00014951089173022452, 0.0004674691137705421, 0.001832114160749773,
                0.0073956476551589505, 0.006945499283494619)),
            "pols_care": (11.032628119457605, 0.0591122336210879, (
                0.00022398333334731346, 0.003553981640868258, 0.013131317803237442,
                0.03834753862365138, 0.052705380014212905)),
            "premiums": (5445750.313260939, 31293.753514794374, (
                31293.753514794374, 24249.105901185925, 0.0, 0.0, 0.0)),
            "claims_lump": (1571659.0039673876, 9493.595185004882, (
                148.35675485097224, 456.343282613007, 1544.1439763460942, 5513.470203512515,
                0.0)),
            "claims_annuity": (2931448.21532578, 16786.986524736152, (
                44.42346249763494, 1043.9736560736617, 3216.5587696279413,
                9860.251456823224, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1972155.6247718665, 9437.880192556902, (
                85.50847244390387, 1038.767798056803, 4374.855243689665, 8738.72795530889,
                0.0)),
            "claims_lapse": (349936.5864735807, 1775.5627638386154, (
                0.0, 0.0, 1741.441498893926, 1226.927677394231, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (83091.40757117126, 181.62498926937644, (
                171.04891423385186, 162.39391459062477, 179.95686359428865,
                167.41046500839002, 0.0)),
            "claim_expenses": (24210.520745811344, 138.98808950711341, (
                0.7898421733088474, 8.53300436536917, 26.73964740242746, 83.38556697074202,
                0.0)),
            "commissions": (163372.50939782814, 938.8126054438312, (
                938.8126054438312, 727.4731770355777, 0.0, 0.0, 0.0)),
            "net_cf": (-1650123.5549924858, 31830.49611505525, (
                29904.81346315087, 20811.621068450877, -11083.695999554344,
                -25590.17332501799, 0.0)),
        },
        "result_pols": {
            "pols_if": (285.8529510512368, 0.8552445711692593, (
                0.8552445711692593, 0.666097858722451, 0.5936559333087906,
                0.4441678404542593, 0.1984936188749099)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (273.0270865587249, 0.8548710769441816, (
                0.8548710769441816, 0.6620764079678122, 0.5786925013448034,
                0.39842465417544887, 0.13884273957720236)),
            "pols_light": (1.7932363730543122, 0.009288837852177297, (
                0.00014951089173022452, 0.0004674691137705421, 0.001832114160749773,
                0.0073956476551589505, 0.006945499283494619)),
            "pols_care": (11.032628119457605, 0.0591122336210879, (
                0.00022398333334731346, 0.003553981640868258, 0.013131317803237442,
                0.03834753862365138, 0.052705380014212905)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1419214624296634, 0.0008360542993327453, (
                1.5389862319282272e-05, 4.045770492241118e-05, 0.00014870549022749397,
                0.0005400730809188574, 0.0)),
            "pols_entry_care": (0.15716590039673878, 0.0009493595185004882, (
                1.4835675485097223e-05, 4.56343282613007e-05, 0.00015441439763460942,
                0.0005513470203512515, 0.0)),
            "pols_death": (0.39195080212075806, 0.0021516932739496565, (
                0.00011540921630075833, 0.0002087787670533355, 0.0005210821331089524,
                0.0012440754432639228, 0.0)),
            "pols_lapse": (0.26480015017358993, 0.0036791524357454287, (
                0.0036791524357454287, 0.0002779774225350054, 0.00038801332342403906,
                0.00027053040706283846, 0.0)),
            "ann_count": (9.415360432939007, 0.05419671080863888, (
                0.00023923917235747836, 0.003280079538857972, 0.010142614474531977,
                0.03169235674873514, 0.0)),
            "mort_rate": (9.421313055399999, 0.076619291, (
                0.0016169776, 0.0037123873, 0.010005259, 0.027741928, 0.076619291)),
            "lapse_rate": (5.249922336582797, 0.05043879762725262, (
                0.05043879762725262, 0.00502502719266524, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (1.3956009834690386, 0.01820795054204217, (
                4.518971032843493e-05, 0.00015339054002425965, 0.0006320255743137057,
                0.0033978139765397032, 0.01820795054204217)),
            "inc_rate_light": (5.6644562557949225, 0.05928431882325443, (
                0.00021603064229466933, 0.0007332876586844597, 0.0030836167370115724,
                0.01626625486928927, 0.05928431882325443)),
            "prog_rate": (446.2671421561991, 1.0, (
                0.9323516693180288, 0.9541928402120075, 0.8117530790183939,
                0.711552473972826, 1.0)),
            "av_pp": (3220911810.2618484, 9556991.314849373, (
                741537.1472897105, 5056780.03965162, 8976194.34057834, 9070534.367763264,
                0.0)),
            "cv_pp": (1137471148.3623405, 4778495.6574246865, (
                0.0, 0.0, 4488097.17028917, 4535267.183881632, 0.0)),
        },
    },
    26: {"rows": 41, "months": (0, 10, 20, 30, 40),
        "result_cf": {
            "pols_if": (9.899894843721032, 0.28419054686551604, (
                0.28419054686551604, 0.2629685839503696, 0.24148208263035043,
                0.21992607409509946, 0.19849361887491015)),
            "pols_act": (7.563289300136532, 0.22521715041924067, (
                0.22521715041924067, 0.20416968506863395, 0.18385838066388405,
                0.16443381106531219, 0.14578823886069717)),
            "pols_healthy": (7.248804391040937, 0.21666611423863155, (
                0.21666611423863155, 0.19603881371576384, 0.17623501276218745,
                0.15723860678157817, 0.13884273957720253)),
            "pols_light": (0.31448490909559523, 0.00855103618060912, (
                0.00855103618060912, 0.008130871352870094, 0.007623367901696593,
                0.0071952042837340165, 0.006945499283494627)),
            "pols_care": (2.336605543584501, 0.059112233621088014, (
                0.058973396446275354, 0.05879889888173566, 0.0576237019664664,
                0.05549226302978728, 0.05270538001421295)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lump": (336784.4235807122, 9098.40726760033, (
                9034.525572002229, 8788.232465536179, 8457.559659133372, 8068.128074412587,
                0.0)),
            "claims_annuity": (657300.9818437337, 16786.98652473616, (
                16668.24953836055, 16784.910325351953, 16601.41502724559,
                16126.365138605202, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (75700.59007798915, 3725.4766541535996, (
                3725.4766541535996, 2788.1474242947525, 1842.2233981361708,
                907.4734302245276, 0.0)),
            "claims_lapse": (4782.608079424375, 265.0751565591802, (
                265.0751565591802, 180.08847989946082, 108.02662078208573,
                48.263866343879094, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1983.534138581673, 56.83810937310321, (
                56.83810937310321, 52.59371679007392, 49.26234485659149, 45.76221749770829,
                0.0)),
            "claim_expenses": (5234.010762479936, 138.9880895071135, (
                133.8760617530666, 135.01580244866244, 133.37334938211526,
                129.20637302154898, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1081786.148482921, 29884.041092201733, (
                -29884.041092201733, -28728.988214321078, -27191.860399535926,
                -25325.199100105452, 0.0)),
        },
        "result_pols": {
            "pols_if": (9.899894843721032, 0.28419054686551604, (
                0.28419054686551604, 0.2629685839503696, 0.24148208263035043,
                0.21992607409509946, 0.19849361887491015)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (7.248804391040937, 0.21666611423863155, (
                0.21666611423863155, 0.19603881371576384, 0.17623501276218745,
                0.15723860678157817, 0.13884273957720253)),
            "pols_light": (0.31448490909559523, 0.00855103618060912, (
                0.00855103618060912, 0.008130871352870094, 0.007623367901696593,
                0.0071952042837340165, 0.006945499283494627)),
            "pols_care": (2.336605543584501, 0.059112233621088014, (
                0.058973396446275354, 0.05879889888173566, 0.0576237019664664,
                0.05549226302978728, 0.05270538001421295)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.02729221836371801, 0.0007538292535732304, (
                0.0007429901898793843, 0.0007085753137902374, 0.0006654448022867201,
                0.000691456922688959, 0.0)),
            "pols_entry_care": (0.033678442358071214, 0.0009098407267600331, (
                0.0009034525572002229, 0.0008788232465536178, 0.0008457559659133373,
                0.0008068128074412587, 0.0)),
            "pols_death": (0.08078356251313203, 0.0021516932739496586, (
                0.0019090420692972148, 0.0019942954245285765, 0.002064371698268867,
                0.0021167476343950872, 0.0)),
            "pols_lapse": (0.004913365477473963, 0.00014939115870215406, (
                0.00014939115870215406, 0.0001353257797037074, 0.00012176336899162403,
                0.00010880227344048761, 0.0)),
            "ann_count": (2.121443435600421, 0.05419671080863891, (
                0.0538228104356989, 0.0541886393405066, 0.05358151634569797,
                0.05203163206952694, 0.0)),
            "mort_rate": (2.5921678430000004, 0.076619291, (
                0.053079936, 0.058202183, 0.063804657, 0.069928894, 0.076619291)),
            "lapse_rate": (0.328, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.5700643540782807, 0.01820795054204217, (
                0.010571078517940105, 0.012319027849632024, 0.014331452358287356,
                0.015813860580787133, 0.01820795054204217)),
            "inc_rate_light": (1.9213374502235703, 0.05928431882325443, (
                0.04115033082068774, 0.04337357283650567, 0.045310733107365574,
                0.05277001139925915, 0.05928431882325443)),
            "prog_rate": (41.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "av_pp": (72749160.74916077, 3548739.548739548, (
                3548739.548739548, 2661554.6615546616, 1774369.774369774, 887184.8871848866,
                0.0)),
            "cv_pp": (36374580.37458038, 1774369.774369774, (
                1774369.774369774, 1330777.3307773308, 887184.887184887, 443592.4435924433,
                0.0)),
        },
    },
    27: {"rows": 614, "months": (0, 153, 306, 459, 613),
        "result_cf": {
            "pols_if": (343.131321964273, 1.0, (
                0.0, 0.6782751073077083, 0.6069074713932757, 0.4598810894239239,
                0.21015642463627787)),
            "pols_act": (341.3953255755133, 1.0, (
                0.0, 0.677993776879183, 0.6053060520372404, 0.4554349664314245,
                0.19992266122190086)),
            "pols_healthy": (330.60765681689804, 1.0, (
                0.0, 0.676516572495522, 0.5978466335935183, 0.4243934421438808,
                0.14331491272386035)),
            "pols_light": (10.787668758615231, 0.058003788758721454, (
                0.0, 0.0014772043836610198, 0.007459418443722122, 0.031041524287543712,
                0.056607748498040504)),
            "pols_care": (1.7359963887597418, 0.01043181925429523, (
                0.0, 0.0002813304285252598, 0.001601419356035261, 0.00444612299249943,
                0.010233763414377015)),
            "premiums": (973533.0572109318, 5600.0, (
                0.0, 3796.7651505234253, 0.0, 0.0, 0.0)),
            "claims_lump": (268065.6927420289, 2152.150596681257, (
                0.0, 47.258192806427516, 126.38527956127224, 578.5182132856542, 0.0)),
            "claims_annuity": (546912.140206663, 3766.2633180625858, (
                0.0, 110.39054805945972, 480.64698076062524, 1278.978721012209, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (326783.93227652565, 1546.9335560646318, (
                0.0, 88.36184612024262, 488.26166624077916, 1294.4976502068716, 0.0)),
            "claims_lapse": (70149.77986107246, 281.9020008148449, (
                0.0, 0.0, 278.6348766865753, 210.90056579103538, 0.0)),
            "claims_void": (0.007271004685126334, 0.00389105143306567, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (138067.8191246646, 29324.0, (
                0.0, 172.04336785980624, 199.13920713064806, 195.20101614656542, 0.0)),
            "claim_expenses": (3774.584736573879, 26.42385900625367, (
                0.0, 0.7520615595399726, 3.0988419465890873, 8.87065517767162, 0.0)),
            "commissions": (70945.88263283457, 43680.0, (
                0.0, 113.90295451570276, 0.0, 0.0, 0.0)),
            "net_cf": (-451166.78164043603, 67404.00104033833, (
                0.0, 3264.0561796022466, -1576.166852326489, -3566.9668216200075, 0.0)),
        },
        "result_pols": {
            "pols_if": (343.131321964273, 1.0, (
                0.0, 0.6782751073077083, 0.6069074713932757, 0.4598810894239239,
                0.21015642463627787)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (330.60765681689804, 1.0, (
                0.0, 0.676516572495522, 0.5978466335935183, 0.4243934421438808,
                0.14331491272386035)),
            "pols_light": (10.787668758615231, 0.058003788758721454, (
                0.0, 0.0014772043836610198, 0.007459418443722122, 0.031041524287543712,
                0.056607748498040504)),
            "pols_care": (1.7359963887597418, 0.01043181925429523, (
                0.0, 0.0002813304285252598, 0.001601419356035261, 0.00444612299249943,
                0.010233763414377015)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.1454952447216318, 0.0008098229346160178, (
                0.0, 2.2547086059414477e-05, 9.758621987072656e-05, 0.0004449441949765152,
                0.0)),
            "pols_entry_care": (0.026808014544461415, 0.0002152150596681257, (
                0.0, 4.725819280642752e-06, 1.2638527956127225e-05, 5.785182132856541e-05,
                0.0)),
            "pols_death": (0.35430807215919224, 0.0018451794953420633, (
                0.0, 0.00012636960697270003, 0.0003574811695187808, 0.0009600074053260008,
                0.0)),
            "pols_lapse": (0.4355348769254338, 0.006923817895548719, (
                0.0, 0.0003585292613737418, 0.00040477884783903076, 0.00030407917584282106,
                0.0)),
            "ann_count": (1.4538795428996525, 0.01030587154656756, (
                0.0, 0.0002793071194435467, 0.001216119731493478, 0.003357719536849964,
                0.0)),
            "mort_rate": (9.525082238960001, 0.076619291, (
                0.0, 0.0022276182, 0.006939052, 0.023033884, 0.076619291)),
            "lapse_rate": (7.502630737871346, 0.08, (
                0.0, 0.006328503828288704, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (0.23769697341807974, 0.0034299302274682507, (
                0.0, 8.550721165660935e-06, 4.187834103151345e-05, 0.00033445391467750845,
                0.0034299302274682507)),
            "inc_rate_light": (5.891980261866399, 0.06515531402388164, (
                0.0, 0.0003999385140188338, 0.0019587542567730113, 0.012581085873395768,
                0.06515531402388164)),
            "prog_rate": (15.876131073865631, 0.03529594845265381, (
                0.0, 0.03447398840378825, 0.016975252323312637, 0.017791710314815953,
                0.03271881098903088)),
            "av_pp": (563653697.6979005, 1462271.89516821, (
                0.0, 700118.6792704415, 1376726.467670468, 1387142.4454271093, 0.0)),
            "cv_pp": (208781708.94206095, 731135.947584105, (
                0.0, 0.0, 688363.233835234, 693571.2227135546, 0.0)),
        },
    },
    28: {"rows": 554, "months": (0, 138, 276, 414, 553),
        "result_cf": {
            "pols_if": (308.95022878405325, 1.0, (
                0.0, 0.6814782130699512, 0.610511912002161, 0.4586927224227765,
                0.19849361887491015)),
            "pols_act": (297.9157837766296, 1.0, (
                0.0, 0.678978062148264, 0.5994693292584925, 0.4230135287033647,
                0.1457882388606972)),
            "pols_healthy": (296.12017973153587, 1.0, (
                0.0, 0.6786135800270877, 0.5980424372710172, 0.4161221389674949,
                0.13884273957720256)),
            "pols_light": (1.795604045093734, 0.009288837852177304, (
                0.0, 0.00036448212117619566, 0.0014268919874752001, 0.006891389735869836,
                0.006945499283494628)),
            "pols_care": (11.03444500742365, 0.059112233621087994, (
                0.0, 0.0025001509216871945, 0.01104258274366858, 0.03567919371941176,
                0.05270538001421296)),
            "premiums": (6291044.180182456, 36600.0, (
                0.0, 24850.59707462646, 0.0, 0.0, 0.0)),
            "claims_lump": (1572908.2192547335, 9493.595185004884, (
                0.0, 355.94618491788594, 1251.343731883687, 5028.234618194682, 0.0)),
            "claims_annuity": (2931792.0887848344, 16786.98652473616, (
                0.0, 780.3018786074651, 2728.667739051694, 9097.138842793176, 0.0)),
            "claims_dementia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1973136.1037544904, 9437.880192556913, (
                0.0, 713.5590707212183, 3675.425245677887, 8340.969021408944, 0.0)),
            "claims_lapse": (349936.58647358126, 1775.5627638386177, (
                0.0, 0.0, 1760.50532829335, 1289.0685230532722, 0.0)),
            "claims_void": (4.637926050662532, 1.6166444165595963, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (283555.7089420032, 190524.0, (
                0.0, 169.4665003723748, 192.54315696325827, 179.86956538345308, 0.0)),
            "claim_expenses": (24219.2591435387, 138.98808950711347, (
                0.0, 6.7606597382218245, 22.23069695395087, 76.76403352769286, 0.0)),
            "commissions": (461534.08431318507, 285480.0, (
                0.0, 745.5179122387938, 0.0, 0.0, 0.0)),
            "net_cf": (-1306042.508409962, 439404.1079412873, (
                0.0, 22079.0448680305, -9630.715898823828, -24012.04460436122, 0.0)),
        },
        "result_pols": {
            "pols_if": (308.95022878405325, 1.0, (
                0.0, 0.6814782130699512, 0.610511912002161, 0.4586927224227765,
                0.19849361887491015)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (296.12017973153587, 1.0, (
                0.0, 0.6786135800270877, 0.5980424372710172, 0.4161221389674949,
                0.13884273957720256)),
            "pols_light": (1.795604045093734, 0.009288837852177304, (
                0.0, 0.00036448212117619566, 0.0014268919874752001, 0.006891389735869836,
                0.006945499283494628)),
            "pols_care": (11.03444500742365, 0.059112233621087994, (
                0.0, 0.0025001509216871945, 0.01104258274366858, 0.03567919371941176,
                0.05270538001421296)),
            "pols_dem": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_entry_light": (0.14226999047765054, 0.0008360542993327459, (
                0.0, 3.24761001668308e-05, 0.00011309017319864702, 0.000485767378685293,
                0.0)),
            "pols_entry_care": (0.15739065119131487, 0.0009493595185004884, (
                0.0, 3.559461849178859e-05, 0.00012513437318836871, 0.0005028234618194682,
                0.0)),
            "pols_death": (0.3947393047925032, 0.0021516932739496586, (
                0.0, 0.00017889773112141592, 0.0004418514520176096, 0.0011496871331150972,
                0.0)),
            "pols_lapse": (0.4067352756989916, 0.0069235604648246836, (
                0.0, 0.00045247427707078533, 0.0004007554772701846, 0.00028210122569604317,
                0.0)),
            "ann_count": (9.417405184980726, 0.05419671080863891, (
                0.0, 0.0025461448605661563, 0.008580736886444083, 0.029209479197435818,
                0.0)),
            "mort_rate": (9.457560209, 0.076619291, (
                0.0, 0.0031209834, 0.0083276508, 0.025278646, 0.076619291)),
            "lapse_rate": (7.022630737871346, 0.08, (
                0.0, 0.007970098303771087, 0.008, 0.008, 0.008)),
            "inc_rate_direct": (1.396550753748845, 0.01820795054204217, (
                0.0, 0.00012012869871216769, 0.0004735923434947485, 0.00291324528500618,
                0.01820795054204217)),
            "inc_rate_light": (5.668996658512442, 0.05928431882325443, (
                0.0, 0.0005742785194284113, 0.00226920698901635, 0.01400840762447119,
                0.05928431882325443)),
            "prog_rate": (469.5298932558537, 1.0, (
                0.0, 0.9482343180211269, 0.8538727314880995, 0.6996579597585755, 1.0)),
            "av_pp": (3229746625.5075912, 9556991.314849373, (
                0.0, 4033442.4819267984, 8785932.71031671, 9139049.43073314, 0.0)),
            "cv_pp": (1137471148.3623405, 4778495.6574246865, (
                0.0, 0.0, 4392966.355158355, 4569524.71536657, 0.0)),
        },
    },
}
# END generated fingerprint: LTC_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points, among whose rows the claims
# total's order shows (test_the_all_total_is_its_kinds_in_s_order_on_every_committed_row);
# these hold what is LTC's own: the comparison on the splice grid (TestTheSplice, whose
# fixture builds it), its heavy pair, where the rider's min binds, and its capped pair,
# where the care-state, the light-grade and the rider's mortality caps bind, among it; at
# the contract's extremes, at the edges of the interface and counting no policy, on keys
# written as floats and at an infinite total; the mortality array; the refusals; the
# deepest calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _ltc_c4_also, the spec's c4_also, which
# the conventions' C4 passes on the committed points: every cell of a code at every code it
# takes, in every month of the frame and the month after it, the count at BEF_LAPSE and
# AFT_DECR, which no swept cell reads outside the frame's last month, among them
# (UKLIB-SEC-PLAN.md, M15).  TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row,
# which needs no compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _ltc_c4_also, the spec's c4_also,
# asks in every month of every row.  What each takes is derived in modelx, row by row, and
# this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _LTC_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code: each of a
    month and one more parameter, a timing or a kind, read from the space, so that such a
    cell added later, under whatever name, is held with the others.  ``care_surv`` and
    ``ann_carried``, of a month and the months survived or a cohort, take no code."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"
            and cells.parameters[1] in ("timing", "kind")}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {size[1] for key, size in sizes.items()
                if isinstance(size, tuple) and key in (("t", "timing"), ("t", "kind"))}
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
    of a code, the arguments of each call, over the point's frame; its References are the
    point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  An LTC row runs at most 961 months and holds about 190
# cached values a month, its cohorts' survivals keyed by the month and the months survived
# half of them, about 160 MiB a row in the parent.  At ten rows a chunk, as jplib's LTC's
# are (JPLIB-SEC-PLAN.md, *Record — M14*), the shard by default peaked at 4,870 MiB, and at
# five rows at 4,071 MiB, in the session itself, in the splice grid's comparison, with
# TestTheSplice's six models beside it; at five, the splice grid's comparison holding no S
# model, the shard's peak is 2,418 MiB, the conventions' C4's (KRLIB-SEC-PLAN.md §6.6,
# *Record — M14*).
C4_CHUNK = 5


# The contract's extremes (product-spec.md, held by proj_len() and Data): the longest cover,
# issued at 30, the youngest age the contract issues, to the 100세만기, the latest, 840
# months, made female on the 1~2등급 gate, which holds a light state, every module on, the
# 간병연금's cap at instalments_max, 120 months, as (the S point it changes, its changes).
EXTREMES = {31: (5, {"sex": "F", "benefit_grade": "g2", **SWITCHED_ON,
                     "policy_id": "LTC-009031"})}

# The months the extreme point is restated in force at: 600, its window holding the cap's
# 119 cohorts with 241 months to run, so that the cohort certified the month before the
# valuation date is paid to t = 118; and 839, its last covered month, the frame of two rows
# before the 만기 instant.
EXTREME_MTHS = (600, 839)


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, and their cohorts, built by the generator.

    :data:`EXTREMES`' point in a copy of S's table, its twin issued at the valuation date,
    the same issued ``future_horizon_mth``, 120 months, after it, and the same restated in
    force at :data:`EXTREME_MTHS`, opened with S's state there, its cohorts among it; so
    ``t`` reaches 962, the month after the 961-month frame's month after it, which the
    roll-forward residual reads; a cohort's survival 108 months survived, its last test;
    ``ann_carried`` the month 118 and the cohort 119; the attained age 100, which the frame
    reads at every age of the contract; and the policy month 840, the 만기's, the furthest
    ``spec_sec.py`` sizes for.  S's tables serve: the mortality table runs from 30 to 120.
    Returns ``(rows, cohorts)``.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=tuple((p, d) for p in EXTREMES
                                                       for d in EXTREME_MTHS),
                                   future=tuple((p, 120) for p in EXTREMES))
        sec_rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return sec_rows, companions[COHORTS]


# What the extremes reach in modelx, cache by cache, each the largest key a row caches:
# (the cache, the cell read, the position of the key, the largest key).  The cohorts are
# read to z 119 by their amount and paid lives, which the instalments of the year under way
# read, their live lives to 108 by the tests alone; and the policy month to 840 by the
# account's run-off, its accumulation only over the 납입기간.
EXTREME_REACH = (("t", "pols_if_at", 0, 962), ("s", "ann_amount_at", 0, 959),
                 ("k", "care_surv", 1, 108),
                 ("t of (t, z)", "ann_carried", 0, 118), ("z of (t, z)", "ann_carried", 1, 119),
                 ("z", "ann_amount_init", 0, 119), ("x", "prev_rate_at", 0, 100),
                 ("m", "av_ratio_m", 0, 840))


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest cover, every cell compiled.

    The rows of :func:`_contract_extremes`, the 100세만기 cover from 30, every module on,
    issued now and 120 months on and in force at 600 months, its window holding 119 cohorts,
    and in its last covered month, read every cache as far as ``spec_sec.py`` sizes it for
    (:data:`EXTREME_REACH`, asserted in modelx first): ``t`` to 962, the roll-forward's
    month after the month after the 961-month frame; the certification month ``s`` to 959,
    the last month of cover, three short of the size it takes, ``t``'s; a cohort's survival
    to 108 months survived; ``ann_carried`` to the month 118 and the cohort 119; the
    cohorts' readers to 119; the attained age to 100; and the policy month to 840; and every
    timing and kind.  modelx sweeps every row fully, and the compiled model must agree
    everywhere.  A cache one too small for the contract raises ``IndexError`` compiled where
    modelx reads on, and fails here, though the spec check passes it, which holds the caches
    to the spec and not the spec to the contract.  mx2cy sizes a cache from the larger of
    the spec and the sample's reach, and the sample reaches every size but the months' on
    the committed points (``model-sec.md``, *The sample and the spec*), so it is a month's
    size one short that this catches.
    """
    build = sec_build(SEC)
    rows, cohorts = _contract_extremes(tmp_path / "rows")
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits={COHORTS: cohorts})
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {name: set() for name, *_ in EXTREME_REACH}
        frames = []
        for key in point_keys(model):
            p = projection(model, key)
            frames.append(p.proj_len())
            full_sweep(p)
            _ltc_c4_also(p)
            for name, cell, at, _ in EXTREME_REACH:
                reach[name] |= {args[at] for args in _cached_args(p.cells[cell])}
            del p
            _release(model, key)
        assert max(frames) == 961, frames
        got = {name: max(keys) for name, keys in reach.items()}
        assert got == {name: most for name, _, _, most in EXTREME_REACH}, got
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, also=_ltc_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_edges_of_the_interface(
        sec_build, tmp_path):
    """C4 at the edges of the interface, counting no policy among them: compiled, every
    cell is modelx's.

    The committed table and cohorts as :func:`_interface_edges` edits them, which
    :func:`test_the_edges_of_the_in_force_interface_are_accepted` holds to project, every
    number finite and every check True: the anchor's one-row frame at its 만기 instant
    counting no policy; the oldest point at 84 at the largest healthy share its
    compartments' sum admits and a 예정이율 of 1, its cohorts' amounts at the range's two
    edges and its oldest cohort of no lives; the oldest point's twin at the smallest
    예정이율 whose monthly rate is above 0, where the account's accumulation divides by
    that rate, and a guarantee at the cap; the 1등급 twin valued in its first month, with
    amounts of 0, one year of cover paid all of it and the contract's least cap; the 표준형
    point at 63 with a 해약공제 of 0; a 납입기간 of all of a 30-year cover; the loaded
    rider's point at a loading of 1 and its ledger at 0; and the point issued 120 months
    on.  And the anchor in force 130 months, whose frame runs 471 months, counting no
    policy, its cohorts' lives 0, so that a compiled cell that divided by the count, or by
    a count it rebuilds, parts here.  The edited points go beside the build with their
    cohorts; modelx sweeps every row fully, and the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    edit, cohorts, labels = _interface_edges()
    counting_none = _label(_committed(), "derived", 1, 130)
    table = _set("policy_count", [counting_none], 0.0)(edit(_committed()))
    mine = cohorts["point_id"] == counting_none
    assert mine.sum() == 119
    cohorts = cohorts.assign(
        ann_live_init=cohorts["ann_live_init"].where(~mine, 0.0),
        ann_paid_init=cohorts["ann_paid_init"].where(~mine | cohorts["ann_paid_init"].isna(),
                                                     0.0))
    chosen = [*labels, counting_none]
    table = table.loc[chosen]
    folder = compiled_case(build, tmp_path / "edges", model_points=table,
                           edits={COHORTS: cohorts[cohorts["point_id"].isin(chosen)]})
    found = compiled_mismatches(build, folder, also=_ltc_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_total(
        sec_build, tmp_path):
    """C4 where the kinds pass the largest float: compiled, the claims total is modelx's
    infinity, by a kind's infinity and by the chain's own addition.

    The twin of :func:`_infinite_total_row`, S point 1's at a count of 1e305, goes beside
    the build.  modelx sweeps the row fully, the total in every month among it, and the
    compiled model must agree everywhere, so that a compiled chain that met an infinity
    otherwise than modelx's parts here (M2's review, finding 3).
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "infinite", model_points=_infinite_total_row(),
                           edits={COHORTS: _committed_cohorts().iloc[0:0]})
    found = compiled_mismatches(build, folder, also=_ltc_c4_also)
    assert not found, _mismatch_lines(found)


# The points C4 reads on the tables that move the arrays: a man's twin and a woman's with the
# rider, the women's in-force rows without the annuity and with the loaded rider, and the
# anchor in force with its cohorts, every sex, grade row, logistic and cohort array read.
MOVED_POINTS = (1, 8, 17, 23, 13)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_that_move_its_arrays(
        sec_build, tmp_path):
    """C4 on the tables that move the arrays: compiled, every cell is modelx's.

    The arrays are held to their tables in modelx
    (:func:`test_each_array_is_its_table_read_by_its_keys`,
    :func:`test_every_padded_array_holds_nan_and_no_reader_reads_it`), and the shipped
    incidence table gives each sex the same three ages, so the compiled scan of a sex
    holding fewer, past whose count the arrays are padding, is read by no other compiled
    test.  So the seven assumption tables and the cohorts go beside the build written in the
    reverse order of their lines, each cell as the file writes it (:data:`REVERSED`), the
    incidence table without its women's row at 50 (:func:`_women_at_two_ages`), and the
    points of :data:`MOVED_POINTS` with their cohorts; modelx sweeps them fully, and the
    compiled model must agree everywhere, every ``Data`` array included.
    """
    build = sec_build(SEC)
    table = _committed().loc[list(MOVED_POINTS)]
    edits = {file: _reversed_lines(file) for file in REVERSED if file != COHORTS}
    edits[INC] = _women_at_two_ages(_reversed_lines(INC))
    cohorts = _reversed_lines(COHORTS)
    edits[COHORTS] = cohorts[cohorts["point_id"].astype(int).isin(MOVED_POINTS)]
    folder = compiled_case(build, tmp_path / "moved", model_points=table, edits=edits)
    model = mx.read_model(folder, name=_name("moved_arrays"))
    try:
        assert list(model.Data.inc_table_count()) == [3, 2]
        assert set(model.Data.sex_code()) == {0, 1}
    finally:
        model.close()
    found = compiled_mismatches(build, folder, also=_ltc_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the payment period, the cap, the guarantee, the two windows
# and the surrender charge's years; the flags take True or False alone.  And the assumption
# tables' integer keys, the mortality's and the disclosed incidence's ages; the grade
# shares' band ages and the run-off's fractions are floats already, and the other tables are
# keyed by text.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "term_age", "prem_period_years",
                 "annuity_max_mths", "annuity_guar_mths", "wait_mths", "red_mths",
                 "surr_chg_years")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              INC: lambda t: t.assign(age=t["age"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``28.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the cohorts' labels and ``z`` as floats, their lives
    as the committed file writes them, and the assumption tables' integer keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every check of the same type, so that a key read as a
    float fails here, naming its cell, and not in the compiled sweep.  Then modelx sweeps
    every point, and the compiled model must agree everywhere, every ``Data`` array
    included, in dtype and shape: by default on :data:`KEYED_POINTS`, the oldest point at
    84 and the 180-day point issued 13 months on, and with the full grid on every point,
    :data:`C4_CHUNK` rows at a time, each chunk with its cohorts.  The grid is chosen
    inside the test, which carries no ``sec_full`` mark, since a skipped compile test
    fails the cython_kr job.
    """
    build = sec_build(SEC)
    rows = _committed()
    if not SEC_FULL:
        rows = rows.loc[list(KEYED_POINTS)]
    # The cohorts' lives and amounts go into both copies as the committed file writes them,
    # text for text, so that each reads the very floats the committed cohorts read: pandas'
    # default parser can read a float, written again, as the float an ulp away (T4 keeps
    # them so too), which on every committed point moves some life of the copy as written.
    text = pd.read_csv(model_path(SEC).parent / COHORTS,
                       dtype={c: str for c in COHORT_COLUMNS})
    text = text[text["point_id"].isin(rows.index)].reset_index(drop=True)
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows, cohorts=text),
                               name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    cohorts = text.assign(point_id=text["point_id"].astype(float),
                          z=text["z"].astype(float))
    folder = _sec_inputs(tmp_path / "floats", floats, FLOAT_KEYS, cohorts)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    assert all(pd.read_csv(folder.parent / COHORTS)[c].dtype == float
               for c in ("point_id", "z"))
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
    found = []
    for start in range(0, len(floats), C4_CHUNK):
        chunk = floats.iloc[start:start + C4_CHUNK]
        case = compiled_case(build, tmp_path / f"floats{start}", model_points=chunk,
                             edits={**FLOAT_KEYS,
                                    COHORTS: cohorts[cohorts["point_id"].isin(chunk.index)]})
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, also=_ltc_c4_also)]
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_table_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, and ``Data.mort_age_first()`` and
    ``Data.mort_age_last()`` the shipped ages moved, where an array padded from age 0 raised
    ``MemoryError`` (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`):
    read in a child, each space's class from an extension module.  Modelx's are read from
    the shipped model read afresh, no point swept, and closed: ``sec_model`` would sweep
    the committed model for them and hold it to the module's end.  And the first point's
    ``proj_len`` and ``result_cf`` on the moved table, asked in the same child, are
    modelx's, modelx's read from the moved table afresh and closed: each the frame's
    refusal of a table that does not hold the contract's ages, in modelx's words.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "moved", edits={MORT: _moved_mortality})
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {}, "calls": {0: [("proj_len", ()), ("result_cf", ())]},
                        "data": ["mort_age_first", "mort_age_last", "mort_table_array"]})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    model = mx.read_model(model_path(SEC), name=_name("shipped_mortality"))
    try:
        shipped = model.Data
        assert got["data"]["mort_age_first"] == ("ok",
                                                 shipped.mort_age_first() + MOVED_AGES)
        assert got["data"]["mort_age_last"] == ("ok", shipped.mort_age_last() + MOVED_AGES)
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
    assert [w[0] for w in want] == ["raised", "raised"], want
    assert want[1][1].startswith("ValueError: point_id 1: mort_table.csv holds ages "), want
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
# of the nine files by absolute path.  A refusal names a file by its Reference, so the
# child's names the path, and the test writes each path as the file's name (_named), as
# modelx, reading the files by name, writes it.  Each case's model is dropped as its case
# ends, and the collector run every 25 cases, as run_sec.py --block releases its points: a
# compiled ItemSpace, 2.5 MB, sits in reference cycles, which only the collector frees
# (JPLIB-SEC-PLAN.md, *Record — M14*: a child that held them filled 12 GB).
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
for n, (files, refs, calls, data) in enumerate(cases):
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
    if n % 25 == 24:
        gc.collect()
with open(result_path, "wb") as f:
    pickle.dump(results, f)
'''

# The files a case holds its own copy of, by the Data Reference that names each.
CASE_FILES = {"model_point_file": TABLE, "ann_cohorts_file": COHORTS,
              "mort_table_file": MORT, "prevalence_file": PREV, "grade_share_file": GRADE,
              "incidence_file": INC, "dementia_file": DEM, "lapse_table_file": LAPSE,
              "av_table_file": AV}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 30.5 to 30, and a
# NaN or an infinity cannot be set at all, which raises as it is set.  Each is a bound only
# refusals read (test_model_conventions_kr.py's
# test_every_int_reference_is_a_bound_only_refusals_read): sub65_age and
# dementia_wait_mths, which the projection computes with, are floats, so that every value
# of them the frame refuses is compared, compiled too (JPLIB-SEC-PLAN.md §4, *Settled by
# Term's C step*; M14's review, finding 1).  The Projection docstring and model-sec.md say
# to set each bound whole; the refusal test holds what the compiled model does with each
# such value (UNHELD), and compares every other case.
INT_REFERENCES = ("issue_age_min", "issue_age_max", "term_age_max", "instalments_max",
                  "Data.future_horizon_mth")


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
# engines, as (call, arguments), on the anchor's twin: the timings 4 and 7, inside the width
# the kinds' 8 gives every cache of t and a code, which pols_if_at refuses, ValueError("invalid
# timing"), in the frame's first month and in the cache's last.  Every kind inside its cache
# is a code claims takes, ALL its total.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (0, 7)), ("pols_if_at", (962, 4))]

# Projection's idx past the extract's last row, 28, and -1, beside the last row, 27, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(28, "point_id", ()), (28, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (27, "point_id", ()),
             (27, "proj_len", ()), (27, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, on the anchor's twin, as (call, arguments, what modelx does, None for a number):
# every cache at either end, a month past the t cache and before it, a certification month
# past the s cache and before it, a timing and a kind past their codes and below them, and
# a month past and before the caches of a code; a cohort's survival past its month cache,
# past its 108 months survived and below them; ann_carried past its month and its cohort,
# and below each; the cohorts' three readers past z 119 and below 0; every cell of the
# age-keyed basis past the attained age 100, and the mortality reader below 0; and the
# account's two cells of a policy month past 840 and below 0.  And each cell inside its
# cache that reads past another's (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*;
# M2's review, finding 7): the roll-forward residual at 962, the t cache's last month,
# which reads the count at 963, past it; every other cell that reads t + 1, the count after
# the decrements and the void's refund, answers 0.0 outside cover first; and a cohort's
# survival at more months survived than its month, care_surv(0, 1) and care_surv(107, 108),
# which recurses to a month below 0, where every formula asks it at no more than the months
# since the row's first on the books (WholeLife's C step: every cell called compiled at its
# cache's last arguments, which found them).  modelx answers a
# month outside cover with zero, refuses a code it does not take, computes a survival, a
# cohort's 0.0 outside its window, a rate, a share or a ratio at any age or month, and
# refuses an age below the mortality table's first.
_AGED_AT_101 = sorted(AGED_CELLS)
COMPILED_ONLY = [
    ("net_cf", (963,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (962,), ("ok", 0.0)),
    ("ann_amount_at", (963,), None), ("ann_amount_at", (-1,), None),
    ("pols_if_at", (0, 8), ("raised", "ValueError: invalid timing")),
    ("pols_if_at", (0, -1), ("raised", "ValueError: invalid timing")),
    ("pols_if_at", (963, 0), ("ok", 0.0)), ("pols_if_at", (-1, 0), ("ok", 0.0)),
    ("claims", (0, 8), ("raised", "ValueError: invalid kind")),
    ("claims", (0, -1), ("raised", "ValueError: invalid kind")),
    ("claims", (963, 0), ("ok", 0.0)), ("claims", (-1, 0), ("ok", 0.0)),
    ("care_surv", (964, 1), None), ("care_surv", (200, 109), None),
    ("care_surv", (-1, 1), None), ("care_surv", (200, -1), None),
    ("care_surv", (0, 1), None), ("care_surv", (107, 108), None),
    ("ann_carried", (119, 1), ("ok", 0.0)), ("ann_carried", (0, 120), ("ok", 0.0)),
    ("ann_carried", (-1, 1), ("ok", 0.0)), ("ann_carried", (0, -1), ("ok", 0.0)),
    *[(cell, (z,), ("ok", 0.0)) for cell in COHORT_COLUMNS for z in (120, -1)],
    *[(cell, (101,), None) for cell in _AGED_AT_101],
    ("mort_rate_at_age", (-1,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"mort_table.csv has no rate at age -1")),
    ("prem_accum_factor", (841,), None), ("prem_accum_factor", (-1,), ("ok", 0.0)),
    ("av_ratio_m", (841,), None), ("av_ratio_m", (-1,), None),
]

# A bound raised past what the caches hold: term_age_max at 101, which modelx accepts, and
# whose frame reads every age of the contract to it, past the attained age the x cache ends
# at, in the compiled model alone (model-sec.md, *The compiled model*): as (case, the
# References, the call).
RAISED_BOUND = ("term_age_max raised past the caches", {"term_age_max": 101},
                (0, "result_cf", ()))


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    cohorts, the edits, the References, [(position, cell, arguments)], the Data cells to
    read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    with its cohorts relabelled with it, so that a refusal naming a point by ``idx + 1``
    names another; a case that edits the committed table or its cohorts edits them first,
    by their own labels, and they are then relabelled.  A position, not a label, since a
    table ``Data`` refuses has no keys to give: each is the row's place in the table
    written, ``Projection``'s ``idx``, which the test indexes ``Projection`` by in modelx
    too.  A case that sets an int Reference to a value the compiled model cannot hold as set
    is left out (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed, cohorts = _committed(), _committed_cohorts()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        if table.index.name != "point_id":           # a table that lost its labels
            return table
        return table.rename(index=relabel)

    def held(edit=None):
        table = edit(cohorts.copy()) if edit is not None else cohorts
        if "point_id" not in table:                  # cohorts that lost the column
            return table
        return table.assign(point_id=table["point_id"].map(lambda p: relabel.get(p, p)))

    def at(point):
        return list(committed.index).index(point)

    anchor = _label(committed, "derived", 1, 130)
    future = _label(committed, "future", 9, -13)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), held(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in COHORTS_MALFORMED:
        cases.append((case, extract(), held(edit), None, {}, [(at(anchor), "result_cf", ())],
                      ("ann_cohorts",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (1, 7, anchor, future)]
            if ref.endswith("_tol"):
                calls += [(at(anchor), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), held(), None, {ref: value}, calls, ()))
    for case, ref, value, outcome, _ in DOMAINS:
        if outcome == "refused" and _held_compiled({ref: value}):
            cases.append((case, extract(), held(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in (1, 7, anchor, future)], ()))
    for case, refs, point, _ in ORDER:
        if _held_compiled(refs):
            cases.append((f"in order: {case}", extract(), held(), None, refs,
                          [(at(point), "result_cf", ())], ()))
    for first, second in ORDER_PAIRS:
        refs = {**second[1], **first[1]}
        point = first[2] if first[2] != 1 or second[2] == 1 else second[2]
        if _held_compiled(refs):
            cases.append((f"{first[0]} before {second[0]}", extract(), held(), None, refs,
                          [(at(point), "result_cf", ())], ()))
    at_16, healthy, _, _, past = _ledger_above_the_sum()
    cases.append(("the ledger above the sum at roll_fwd_tol the int 0",
                  extract(_then(_set("pols_healthy_init", [at_16], healthy),
                                _set("pols_dem_init", [at_16], past))), held(), None,
                  {"roll_fwd_tol": 0}, [(at(at_16), "result_cf", ())], ()))
    for case, file, edit, cell, point, _ in UNREADABLE:
        cases.append((case, extract(), held(), {file: edit}, {},
                      [(at(point), "result_cf", ())], (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), held(), None, refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, edits, point, _, _ in RATE_TABLES:
        cases.append((case, extract(), held(), edits, {}, [(at(point), "result_cf", ())],
                      ()))
    for case, edit, edits, refs, cohorts_edit, point, _ in PAST_THE_CAP:
        if _held_compiled(refs):
            cases.append((case, extract(edit), held(cohorts_edit), edits, refs,
                          [(at(point), "result_cf", ())], ()))
    cut = {MORT: _cut(31, 99)}
    cases.append(("an age outside the mortality table", extract(), held(), cut, {},
                  [(at(1), "result_cf", ()), (at(1), "mort_rate_at_age", (30,)),
                   (at(1), "mort_rate_at_age", (100,)), (at(anchor), "result_cf", ())], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), _not_held_cohorts(cohorts), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a code no cell takes, inside the caches", extract(), held(), None, {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, edits, refs, s_point, cell, args in ZERO_DIVISORS:
        cases.append((case, extract(), held(), edits, refs, [(at(s_point), cell, args)], ()))
    for case, edits, refs, s_point, cell, args in OVERFLOWS:
        calls = [(at(s_point), cell, args)]
        if cell == "inflation_factor":
            calls.append((at(s_point), "result_cf", ()))
        cases.append((case, extract(), held(), edits, refs, calls, ()))
    for horizon, kind, _ in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), held(), None,
                          {"Data.future_horizon_mth": horizon}, [(at(future), "result_cf", ())],
                          ("model_point_table",)))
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
    compiled model to modelx alone, both running this source, and most tests of each
    refusal of the frame and the readers read the committed table, whose labels are its
    positions plus one.  So a refusal that named its point by ``idx + 1``, the position
    ``Projection`` is keyed by, and not by :func:`point_id`, would pass both.  Here modelx
    runs every case of :func:`_refusal_cases` whose table is the extract,
    :data:`EXTRACT_LABELS`, that sets no ``Data`` Reference and that reads no ``Data``
    cell, cases that differ in their References alone on one model read for them;
    :data:`NOT_HELD`'s, whose labels are the vectors' bounds, are another test's, and
    ``Data``'s refusals are held to their labels by T5's tables, relabelled as the extract
    is (:func:`malformed`).  Every refusal of a call that names the point it projects,
    ``point_id 108: ...``, from :func:`proj_len`, the cohorts' count and the mortality
    table's reader, names that row's label, the References held alike on every point among
    them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    cases = [(case, table, (cohorts, edits), refs, calls)
             for case, table, cohorts, edits, refs, calls, cells in _refusal_cases()
             if set(table.index) <= set(EXTRACT_LABELS) and not cells
             and not any(ref.startswith("Data.") for ref in refs)]

    def read(folder, table, inputs):
        cohorts, edits = inputs
        return temp_inputs(folder, model_path(SEC), model_points=table,
                           model_point_file=TABLE, edits={**(edits or {}),
                                                          COHORTS: cohorts})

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


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each bound of NONFINITE_DOMAINS and Data's horizon
# at NaN and at either infinity, from HORIZONS, which modelx refuses by name on every point
# and a C long long cannot hold, so that each raises as it is set, before anything computes;
# and each bound at a value that is not whole, from ORDER and NOT_ISSUED, and the
# horizon at 12.5 and -0.5, which modelx refuses by name and the compiled model truncates
# toward 0 as it is set, 30.5 to 30 and -0.5 to 0.  The refusal test holds it to every value
# of an int Reference its cases leave out, and to no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half))) for ref, half in (
        ("issue_age_min", 30.5), ("issue_age_max", 69.5), ("term_age_max", 99.5),
        ("instalments_max", 119.5))],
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
    of :data:`MALFORMED` and :data:`COHORTS_MALFORMED`, refused by a projection and by the
    ``Data`` reader that checks the file; every value of :data:`NONFINITE_DOMAINS` but the
    int Reference's, by the reports of a twin, the oldest twin, a point in force and the
    point issued later, and under a tolerance by each check of the point in force; every
    refused value of :data:`DOMAINS` the compiled model holds as set, by the same four
    reports, each written as an int among them; every refusal of :data:`ORDER`, alone and
    with its neighbour of :data:`ORDER_PAIRS`, ``sub65_age`` and ``dementia_wait_mths``, the
    floats the projection computes with, among them; the rider's ledger above the
    compartments' sum at ``roll_fwd_tol`` the int 0 (:func:`_ledger_above_the_sum`); every
    case of :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks the
    table, so that a compiled ``Data`` cell refuses each value its modelx cell refuses;
    every case of :data:`NOT_ISSUED`, by ``result_cf`` and ``proj_len``, each bound written
    as a float or an int among them; every table of :data:`RATE_TABLES` and every row of
    :data:`PAST_THE_CAP`; an age outside the mortality table, below a table that starts at
    31 and past one cut at 99, by the frame and by its reader, inside the cache; a label the
    vectors cannot hold, by ``Data.point_id`` (:data:`NOT_HELD`); the timings of
    :data:`CODES_IN_CACHE`, inside the caches, which ``pols_if_at`` refuses by its own
    formula; and ``Data``'s ``future_horizon_mth`` below the future points, at 0 and below 0
    (:data:`HORIZONS`), by a projection and by the ``Data`` cell that reads it, a ``Data``
    Reference set as a ``Projection`` one is; the int Reference not finite or not whole held
    by :data:`UNHELD` instead.

    And every zero divisor of :data:`ZERO_DIVISORS`, which the model checks before it
    divides, so that compiled it raises Python's ``float division by zero`` as modelx does,
    where a division by a C double would raise Cython's words; and each power and
    exponential of :data:`OVERFLOWS` past the largest float: compiled, expense inflation
    calls Python's own power where C's gives an infinity, and the exponentials are Python's
    ``math.exp``, so that each raises the platform's ``OverflowError`` as modelx does, where
    it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): every
    cache at either end, the roll-forward residual in the ``t`` cache's last month, which
    reads the month after, past it, and a cohort's survival at more months survived than its
    month, which recurses below month 0, each raising ``IndexError`` compiled, beside what
    modelx does; and ``term_age_max`` raised to 101 (:data:`RAISED_BOUND`), which modelx
    projects and the compiled model refuses with ``IndexError`` as the frame reads the age
    101.  And ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the
    last row raises ``IndexError`` in both engines, compared by its type, the words being
    each engine's own, and ``-1`` is the last row in both, its every outcome the last row's
    and modelx's, which a build without bounds checks, or without Python's negative
    indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the nine files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract, held = _extract()
    assert len(extract) == 28
    cases.append(("compiled only", extract, held, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    case, refs, call = RAISED_BOUND
    cases.append((case, extract, held, None, refs, [call], ()))
    cases.append((IDX_CASE, extract, held, None, {}, IDX_EDGES, ()))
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
                if idx == 28:
                    for engine, did in (("modelx", modelx_did), ("compiled", compiled_did)):
                        if (did[0], str(did[1]).split(":")[0]) != ("raised", "IndexError"):
                            found.append(f"{where}: {engine} {did}, not IndexError")
                elif compiled_did != modelx_did:
                    found.append(f"{where}: compiled {compiled_did}, modelx {modelx_did}")
                continue
            if case in ("compiled only", RAISED_BOUND[0]):
                does = next(only)[2] if case == "compiled only" else ("ok", None)
                if does is not None and does[1] is None:
                    if modelx_did[0] != "ok":
                        found.append(f"{where}: modelx {modelx_did}, where it projects")
                elif does is not None and modelx_did != does:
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
        if idx == -1 and outcomes != edges[27, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[27, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    unheld = {(ref, repr(value))
              for refs in (*({ref: value} for _, ref, value, _ in NONFINITE_DOMAINS),
                           *({ref: value} for _, ref, value, _, _ in DOMAINS),
                           *(refs for _, refs, _, _ in ORDER),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *(refs for _, _, _, refs, *_ in PAST_THE_CAP),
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
# others bracket what the calls need, and the test reports the smallest that ran.
STACK_KIB = (64, 96, 128, 160, 192, 224, 256, 288, 320, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300


def _every_shape_rows():
    """The longest cover, issued now and 120 months on, and each chain head on a row of
    its own.

    The rows of :func:`_longest_rows`, the female 1~2등급 point from 30 to the 100세만기,
    every module on, each issued now and 120 months on, each copied once for each of
    :data:`CHAIN_HEADS` and of :data:`MATURITY_HEADS` under a label of its own, so that each
    head runs cold on an ItemSpace of its own: the count's chain, the three compartments'
    shares and the rider's ledger, the annuity's outgo, its tests and the ledger check's
    rebuild, and ``net_cf`` over them, in the last month of cover; and the count before
    lapses and the light grade's count after the month's certifications at the 만기
    instant.  Returns ``(rows, heads)``, each head ``(label, cell, its timing or None, the
    row's proj_len(), its t_entry(), the months before proj_len() it is called at)``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for _, label, months, entry in frames:
        last = [(cell, timing, 2) for cell, timing, _ in CHAIN_HEADS]
        maturity = [(cell, timing, 1) for cell, timing in MATURITY_HEADS]
        for cell, timing, back in last + maturity:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, months, entry, back))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_shape_rows`: the longest cover, the female 1~2등급 point from
    30 to the 100세만기, every module on, issued now and 120 months on.  Each chain head of
    :data:`CHAIN_HEADS`, cold in the last month of cover, the month before the 만기 instant,
    on a row of its own, runs its chain one cell a month from there back to ``t_entry()``,
    839 months on the row issued now, as many cells deep and at most :data:`CHAIN_OVERHEAD`
    more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`); and each head of
    :data:`MATURITY_HEADS` cold at the 만기 instant, the count before lapses there reading the
    light grade's count after the month's certifications, the deepest call compiled
    (:data:`DEEPEST_COMPILED`: 182 KiB on the C step's build, 180 on its rework's,
    KRLIB-SEC-PLAN.md §6.6, M14's review, finding 3), which the test asserts it runs.
    Compiled each runs on the C stack, which the interpreter's recursion limit does not
    count.  1 MiB is the stack MSVC gives an executable's main thread unless the executable
    asks for more: a host that embeds Python, where python.exe itself asks for 2,000,000
    bytes.  A thread whose stack is reserved at 1 MiB stands in for it on every platform
    (``kr_sec_support.run_compiled``), and in one each call runs cold and returns modelx's
    number, identically on x86-64 (``kr_sec_support.exact_here``) and to 1e-12 elsewhere. A
    stack too small kills the child, and the test fails naming the stack.  The thread's
    stack is read back too, from Windows or from glibc, and must be at most 1 MiB and a
    page: a stand-in larger than asked for would stand for nothing.  And the calls run again
    on the child's main thread, which is what ``run_sec.py --cython`` runs on.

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
    folder = compiled_case(build, tmp_path / "longest", model_points=rows,
                           edits={COHORTS: _cohorts_for(rows)})
    model = mx.read_model(folder, name=_name("longest"))
    try:
        calls, want = {}, {}
        for label, cell, timing, months, entry, back in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = _chain_args(proj, cell, timing, back)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    ran = {(cell, timing, back) for _, cell, timing, _, _, back in heads}
    assert ran == ({(cell, timing, 2) for cell, timing, _ in CHAIN_HEADS}
                   | {(cell, timing, 1) for cell, timing in MATURITY_HEADS}), ran
    assert DEEPEST_COMPILED in ran, ran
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
early = p[12]
values = [p.expenses(12), early.expenses(12)]
p.inflation_rate = 0.0
values += [p.expenses(12), early.expenses(12), p[13].expenses(12)]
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
    which moves ``expenses(12)``, on the first anniversary of the valuation date, on every
    point in cover then: the base ``Projection``, the anchor's twin at ``idx`` 0, the anchor
    in force 130 months, at ``idx`` 12, made before, and the anchor in force 240 months, at
    ``idx`` 13, made after, so that a modelx-cython that began to clear caches would be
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
        before = (p.expenses(12), projection(model, 12).expenses(12))
        p.inflation_rate = 0.0
        fresh = (p.expenses(12), projection(model, 12).expenses(12),
                 projection(model, 13).expenses(12))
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

    Each run in an interpreter of its own, as a user runs it.  With ``--build`` it runs a
    build, so nothing is built in the tree, and it checks for itself that the package it
    imported is compiled.  Line for line, the compiled model's output is modelx's: point
    14's, the anchor in force 240 months, with its opening state, its compartments and its
    cohorts, its first twelve rows and counts; point 8's, whose line names the rider and
    the 간편심사 loading; and the block's, on a copy of the inputs holding the core's points,
    :data:`CORE_POINTS`, and their cohorts, beside a case of the build that reads them, its
    lines for each point, its first twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("14",), ("8",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    table = _committed().loc[list(CORE_POINTS)]
    folder = compiled_case(build, tmp_path / "block", model_points=table,
                           edits={COHORTS: _cohorts_for(table)})
    copy = folder.parent / "run_sec.py"
    shutil.copy(runner, copy)
    expected = _run_sec(copy, "--block")
    assert _run_sec(copy, "--block", "--cython", "--build", str(folder.parent)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "14", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
