"""In-force tests for WholeLife_KR_SEC: the splice, future business, counts, regeneration.

``WholeLife_KR_SEC`` is ``WholeLife_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M3, after JPLIB-SEC-PLAN.md's, UKLIB-SEC-PLAN.md's and
USLIB-SEC-PLAN.md's WholeLife steps), and represented to compile at its C step, M4, at
stage ``"EC"``: an ``idx`` parameter, the position of a point in the table, every column a
``Data`` vector, every table an array, every text decoded and every timing and kind an int
code, the numbers the E step left.  It runs on two clocks: ``t`` counts months from the
valuation date, the same month for every model point, and ``duration_mth(t)`` counts the
months the policy has been in force, ``duration_mth_init() + t``; the values keep
``WholeLife_KR_S``'s policy month-end ``d``.  A model point may be a policy already in
force at the valuation date, in any month of its life, one issued at it, or one to be
issued after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with four
columns of state beside its count, the waived strand, the 보험계약대출 balance and the
계약자적립액, each history, with three of the basis fixed at issue, the 예정이율, the
최저보증이율 and the loan's 가산금리, and with the 부활 (reinstatement) pipeline by lag in
a companion, ``reinstate_pipeline_sec.csv``, each measured at the valuation instant.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``WholeLife_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every
golden of ``test_whole_life_kr.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  every report, each check's residual at a tenth of its check's tolerance
  (``_residual_floor``). The months straddle the product's events (KRLIB-SEC-PLAN.md §6.2):
  the first months, whose 부활 come from the pipeline; the first anniversary and the first 부활;
  the surrender charge's end at 84 and the 7년납 point's bonus spike and 납입완료; the loan's draw
  at 108, off the value on the 저해지 point and of nothing on the 무해지 one inside its 납입기간; the
  10년납 cliff at 120; the 감액 at 179 and 180 and the 부활 after it; the 20년납 cliff at 240, the
  waiver's end with it; the 30년납 cliff at 360; and each point's terminal year, its first
  month and its last. Eight variants of S's points, in a copy of S's table, add every module
  on a 전기납 point and on the 30년납, the 감액 and a loan after the cliff on the 무해지 point, the
  금리연동형 floor and a loan inside 납입기간, the bonus with a loan after it, the mortality cap
  below the terminal age, the longest cover, issued at 15, and the female 감액 point; and a
  무해지 point's loan drawn at 납입완료 is restated with its balance.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, none reads beyond ``t + 1``,
  and none keyed by the policy month, a ledger, a value or a check's residual, reads a
  month-end before the one the row carries or past the frame's last, but the closed forms of
  the contract's terms read before it by design; on the committed points the values open at
  the month-end each carries, no recursion runs backward over the frame, the policy clock is
  a closed form, each chain, called cold, runs one cell a month back to its base, at the
  longest cover, and no cell a chain recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, decrements and
  reinstatements, ``result_pols`` is S's report with the new business beside it,
  multiplying ``policy_count``, the waived strand and the pipeline by 2.5 multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value, and the count checks,
  whose tolerances scale with the lives on the books, close on a trillion policies, and on
  a pipeline and on a waived strand carried at a paying count of 0.
* T5, validation: each malformed row of the table or of the pipeline is refused as it is
  read, naming its point or its line, a payment term or a unit of cover off the contract's
  menus, a loan drawn at or before the 감액's anniversary, each range one float past its edge
  and each int column at ``2**53`` among them, and each member of the menus is read; each
  assumption table, malformed or holding a value that is not a number in its range, is
  refused before a value of it is read, naming its lines, the terminal age is read with a
  table's rows out of order, and a read beyond the mortality table is refused naming the
  point; the future horizon is a Reference that bounds future business; a point past its
  cover, one the contract does not issue, one whose pipeline is not exactly its lags, one
  whose account is not its basis's, at the tolerance's edge and past it, and one under a
  Reference outside its domain are refused by the frame, each value just past a bound, and
  in the order of its refusals; each Reference that some point would read as another is
  refused on every point; the edges of the interface and of each bound are accepted; and so
  is every state ``WholeLife_KR_S`` reaches.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and
  ``reinstate_pipeline_sec.csv`` are what the generator makes of ``WholeLife_KR_S`` and its
  table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; the 보험계약대출 balance, the 금리연동형 account, the waived
  strand and the pipeline read rather than recomputed, a rate or an assumption changed at
  the valuation date reaching back over no month of them, and the basis fixed at issue
  read from the point (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.2, *Decided* 1 and 2);
  an event in the valuation month made at the valuation date, the loan's draw among them;
  the premiums paid, the bonus and the surrender charge derived from issue; the running
  totals of the decrement sum (*Decided* 6); expense inflation on the valuation clock;
  acquisition and the initial commission on new business, renewal commission, the
  premium's end and the cliff on the policy clock; the caps on mortality and on lapse,
  a NaN that reaches a bound or a floor, each floor no accepted input reaches held where a
  test reaches it, and each residual's floor a tenth of its check's tolerance; a
  금리연동형 point declared at its 예정이율; the values outside cover, an unknown kind and
  timing refused there; the block; an in-force extract; the runner; the docstrings; the
  shared input tables; and what the default grid reaches.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen near the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* The representation, in modelx, in seconds: the claims total, ``sum``'s loop written out,
  S's to the last bit on every twin, at an infinite total and where a plain sum parts;
  every decode on every value; the padding NaN and each reader refusing outside its array
  at both ends; the mortality array held from its first age; each vector's dtype, shape
  and source and each code as the docstrings state them; Python numbers from every cell;
  the spec's sizes and the sample's limit as their comments derive them; the runner's
  rebuild; what the vectors cannot hold; the one power past the largest float; and the
  two bands of S's annuity, each a cell of the age, S's at every key.
* The compiled model (C4, after the fingerprint): the splice grid, the contract's extremes,
  the caps, a point counting none, an infinite total, a plain sum's parting, a 20년납
  footing past the age cache and keys written as floats, each compared with modelx; the
  mortality array; every refusal, message for message, and those the compiled model's
  caches make alone; the deepest chains on a 1 MiB stack; a Reference set late; and the
  runner.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.  A value keyed by the policy month-end ``d``, or the
policy month ``u``, is on the same clock in both models, and is compared at the same key,
from the month-end the point opens at, :func:`d_base`, on: the month-ends before it are
history the row does not carry (:func:`_arg_map`).

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
and variant at every month, about 370 cases, run by default on a core, chosen so that
between them they reach every branch, every opening-state column, every kind of valuation
month and both sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases of T4's tests over the committed
points and of the float keys' test (``GRIDS``), as in jplib's WholeLife module: the default
run takes the points among which every counted cell is nonzero and each count check's
scaling shows (``CORE_POINTS``), or two where the test asks only how a table is read
(``KEYED_POINTS``), and the full grid the rest; and, from the C step, the domains' accepted
edges (``DOMAINS_CORE``) and the runner's block, the costed cut KR6's five minutes asked
for (KRLIB-SEC-PLAN.md §6.2, *Record — M3*, *Review and rework*).  They are never
dropped: one leg of the CI matrix sets it, and ``KRLIB_SEC_FULL=1 python -m pytest -m
sec_full lifelib/libraries/krlib/tests/test_whole_life_kr_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points, and S is swept without its O(T^2) decrement sum (``_sweep_s``).

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.whole_life`` reads S under its default name, and reading a model under a name in
use renames the open one.  No test writes inside the library tree: every changed input goes
through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added
beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name, as at stage ``"EC"``, and the string
where a model has none, as at stage ``"E"``; every comparison with S passes
``kr_sec_support.codes`` and the spec's ``twin_arg_map``, which maps S's total and its
monthly annuities' keys onto this model's.

What jplib's WholeLife module holds that this one does not, and why: the paid-up and
extended-term options, which the Korean contract writes nowhere (``WholeLife_KR_S``'s
notes, *감액완납 and 연장정기보험*); the automatic premium loan, which no Korean document
read shows; the half-yearly and annual premiums, since the contract writes 월납 alone.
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

from kr_registry import model_path, point_keys, projection
from kr_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from kr_sec_support import (
    compiled_case, compiled_mismatches, exact_here, reporting_cells, run_compiled)
from kr_sec_support import _WHOLE_LIFE_CODED, _whole_life_c4_also

SEC, TWIN = "WholeLife_KR_SEC", "WholeLife_KR_S"
TABLE, PIPE = "model_point_table_sec.csv", "reinstate_pipeline_sec.csv"
MORT, LAPSE = "mort_table.csv", "lapse_table.csv"
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, male 40, 종신 cover paid over 20 years, the
# 저해지 form at k = 0.5, 100,000,000 won (1); the same cell 표준형, k = 1 (2); the 무해지
# form, k = 0, with a loan elected at year 10, inside its 납입기간, where no value is lent
# against (3); female 30, paid over 30 years, 50,000,000 won (4); male 65, 전기납, the
# smallest cover, 10,000,000 won (5); the anchor cell with the loan drawn at year 10 (6);
# male 45 with the 납입면제 (7); male 40 paid over 7 years with the 유지보너스 and its lapse
# spike (8); female 45, 금리연동형 at a declared 2.75%, k = 1 (9); and male 50 paid over
# 10 years, the largest cover, 1,000,000,000 won, k = 0.3, on the flat lapse basis, with a
# 감액 of half at year 15, the 부활 at 0.2 and a best-estimate factor of 0.9 (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# T2's months (KRLIB-SEC-PLAN.md §6.2, *Splice months*): 1, a month in, the pipeline's
# first lag; 11 to 13, the first anniversary, lapse year 2, renewal commission's start and
# the first 부활, of month 0's lapses, at 12; 83 to 85, the 해약공제기간's end at 84 and the
# 7년납 point's bonus spike at 83, its 납입완료 and bonus at 84; 107 to 109, the loan's draw
# at 108 on points 3 and 6; 119 to 121, the 10년납 cliff at 120; 178 to 181, point 10's
# 감액, paid at 179 and the cover reduced from 180; 191 and 192, the 부활 after it, of
# lapses paid before the 감액 and after; 238 to 241, the 20년납 cliff at 240 and the
# waiver's end; 359 to 361, the 30년납 cliff at 360; and 600, late in life.  Then each
# point's own: T - 13 to T - 11, the year before the terminal age and its first month,
# where the uniform spread begins, and T - 1, the last covered month.  A month at or past a
# point's cover is left out.  T3's: issued one month on, which puts the policy
# anniversaries a month off the valuation years, and twelve, which puts them back on; and
# later, more than a year after the valuation date and at the horizon itself
# (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 11, 12, 13, 83, 84, 85, 107, 108, 109, 119, 120, 121, 178, 179, 180, 181,
               191, 192, 238, 239, 240, 241, 359, 360, 361, 600)
END_MTHS = (13, 12, 11, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((10, 13), (17, 120), (12, 7))

# Eight more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (§6.2, *Splice months*, its variants):
#
# 11, S point 5, the 전기납 point from 65, with every module a 전기납 point takes: the
#   waiver, the 부활, a 감액 of 0.3 at year 5 and the loan drawn at year 10, after it;
# 12, S point 4, the 30년납, with every module, on the 금리연동형 basis at 3%: the waiver,
#   the 부활, the bonus at 0.15 and its spike, a 감액 of 0.3 at year 12 and the loan at
#   year 16, the longest premium term with everything on;
# 13, S point 3, the 무해지 form, with the waiver, the 부활, a 감액 of half at year 10,
#   inside its 납입기간, which pays nothing, and the loan moved to year 22, after the
#   cliff, drawn off the full value;
# 14, S point 9, the 금리연동형 point, its declared rate 0.5% below the 최저보증이율 of
#   0.75%, the floor binding, with the loan at year 5, inside its 납입기간 at k = 1, and the
#   waiver;
# 15, S point 8, the 7년납 with the bonus, with the waiver, the 부활 and the loan at year 9,
#   after the bonus date, on the flat lapse basis;
# 16, S point 1 at a best-estimate factor of 1.2, which takes the annual rate past 1 at
#   attained age 114, the cap binding a year before the terminal age;
# 17, S point 1 issued at 15, the youngest issue age, 전기납, the longest cover, 1,212
#   months, with the waiver, the 부활 and the loan at year 30;
# 18, S point 10 female, its 감액, 부활 and flat lapse on the female table.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.  A variant whose age, sex or term moves carries the premium S's own
# loading rule gives it, prem_gross_calc_pp() to the won.
VARIANTS = {
    11: (5, {"policy_id": "WL-KR-9011", "waiver_rate": 0.004, "reinstate_rate": 0.2,
             "reduce_year": 5, "reduce_frac": 0.3, "loan_util": 1.0, "loan_year": 10}),
    12: (4, {"policy_id": "WL-KR-9012", "waiver_rate": 0.004, "reinstate_rate": 0.2,
             "bonus_rate": 0.15, "reduce_year": 12, "reduce_frac": 0.3, "loan_util": 1.0,
             "loan_year": 16, "int_basis": "linked", "decl_rate": 0.03}),
    13: (3, {"policy_id": "WL-KR-9013", "waiver_rate": 0.004, "reinstate_rate": 0.2,
             "reduce_year": 10, "reduce_frac": 0.5, "loan_year": 22}),
    14: (9, {"policy_id": "WL-KR-9014", "decl_rate": 0.005, "loan_util": 1.0,
             "loan_year": 5, "waiver_rate": 0.004}),
    15: (8, {"policy_id": "WL-KR-9015", "waiver_rate": 0.004, "reinstate_rate": 0.2,
             "loan_util": 1.0, "loan_year": 9, "lapse_basis": "flat"}),
    16: (1, {"policy_id": "WL-KR-9016", "mort_be_factor": 1.2}),
    17: (1, {"policy_id": "WL-KR-9017", "issue_age": 15, "prem_term": 0,
             "premium_annual": 732323, "waiver_rate": 0.004, "reinstate_rate": 0.2,
             "loan_util": 1.0, "loan_year": 30}),
    18: (10, {"policy_id": "WL-KR-9018", "sex": "F", "premium_annual": 49538226}),
}
VARIANT_MTHS = {11: (1, 12, 59, 60, 61, 71, 72, 107, 108, 109, 599, 611),
                12: (1, 12, 143, 144, 145, 155, 179, 180, 181, 358, 359, 360, 361, 1031),
                13: (1, 119, 120, 131, 239, 240, 241, 251, 252, 253, 911),
                14: (1, 47, 48, 49, 239, 240, 241, 851),
                15: (1, 12, 83, 84, 85, 95, 96, 97, 911),
                16: (887, 888, 889, 899, 900, 911),
                17: (1, 12, 347, 348, 349, 1199, 1200, 1211),
                18: (12, 119, 120, 179, 180, 191, 780, 791)}

# The default issue ages' terminal age, where the shipped table's rate is 1, for both sexes.
OMEGA = 115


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
    """The months of cover from issue of an S row: WholeLife_KR_S's proj_len(), on its
    columns, the shipped table's terminal age being :data:`OMEGA` for both sexes."""
    return 12 * (OMEGA - int(row["issue_age"]) + 1)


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
    ("derived", 1, 1): "the anchor cell's second month: the account a month in",
    ("derived", 1, 84): "the surrender charge run off at t = 0",
    ("derived", 1, 239): "the month whose close is 납입완료: the cliff at t = 0",
    ("derived", 1, 911): "the last covered month: every life dies in it",
    ("derived", 3, 108): "a 무해지 draw month inside 납입기간: nothing lent",
    ("derived", 6, 108): "the loan drawn at t = 0, off the value there",
    ("derived", 7, 120): "the waived strand carried in, entrants to come",
    ("derived", 8, 83): "the bonus spike at t = 0",
    ("derived", 8, 85): "the bonus credited, past the 7년납",
    ("derived", 9, 240): "a 금리연동형 account carried, at its cliff",
    ("derived", 10, 12): "the first 부활 at t = 0, out of a full pipeline",
    ("derived", 10, 179): "the 감액 at t = 0",
    ("derived", 10, 191): "a 부활 into the reduced contract",
    ("derived", 11, 60): "every 전기납 module, just past the 감액",
    ("derived", 12, 359): "every module on the 30년납: the spike, the loan carried",
    ("derived", 13, 1): "the pipeline partly filled; a 감액 paying nothing, at k = 0",
    ("derived", 13, 252): "the 무해지 loan drawn after the cliff, at t = 0",
    ("derived", 14, 49): "the 금리연동형 floor, a loan drawn inside 납입기간",
    ("derived", 15, 97): "the bonus, the waiver, the 부활 and a loan after the bonus",
    ("derived", 16, 888): "the mortality cap binding below the terminal age",
    ("derived", 18, 180): "the female table, the reduced cover",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (10, 13): "the 감액 point more than a year on, the 부활 after issue",
    (12, 7): "every module on the 30년납",
    (17, 120): "the longest cover, issued at the horizon",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), as jplib's WholeLife
# module's do, so that the default run stays within KR6's five minutes: the loan carried
# in, past its draw; the waived strand carried in; the 감액 point at 179, its pipeline
# full and its 감액 at t = 0; the 금리연동형 account; and the 감액 point issued 13 months on;
# each by what it is, among which every counted cell is nonzero and each count check's
# residual passes its unscaled tolerance at a billion policies (CORE_POINTS, below the
# helpers).
CORE_ROWS = (("derived", 6, 300), ("derived", 7, 120), ("derived", 10, 179),
             ("derived", 9, 240), ("future", 10, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input WholeLife reads on the valuation clock (D7): S
# inflates from issue and SEC from the valuation date, so at the shipped 2% the expenses of
# a point opened at d differ by 1.02^(d // 12), by design, and at 0 both factors are 1.  The
# clock itself is then asserted on its own, at the shipped rate.  There is no scenario
# table and no mortality improvement, so no input table moves with d.  Every module of
# WholeLife_KR_S is a column of the model point table, which the variants switch on, and
# no Reference ships one off.  The identity does not depend on the values, only on both
# models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0}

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
# residuals: a comparison with S holds each at an absolute floor, and every other cell at
# none (_compare).  Each floor is a tenth of its check's own tolerance on the row
# (_residual_floor; KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, as the review of
# M9 extended it to every residual a check holds): a floor at or above the tolerance
# compares nothing the check's bool does not.  The counts' at a tenth of roll_fwd_tol,
# 1e-11 a life on the books; those in won at a tenth of val_tol, 1e-8 of the cover, the
# prospective account's at a tenth of its twelvefold tolerance, 1.2e-7 of the cover, and
# the cash flow statement's at 1e-8 of the cover a life on the books.  On the full grid the
# residuals part from S's by at most 2.2e-16 of a life in the count's roll-forward and
# 3.3e-15 in the decrement sum, 2.0e-11 of the cover in the account's roll-forward and
# 9.77e-10 in the prospective account's, at the terminal month-end of (4, 239), and 1.2e-10
# won in the cash flow statement's, each over a hundred times inside its floor, the other
# four S's to the bit; and in T4 each counted residual parts from 2.5 times its own by at
# most 4.3e-4 of its floor.  The won residuals part because pandas' default parser, the
# reader of every SEC model, reads some opening accounts an ulp off, and the account's
# recursion in the terminal year divides by 1 - q near 0, which amplifies that ulp in each
# residual it closes, where S's own rounds at up to 0.77 won.
COUNT_RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_decrement_sum_resid"})
WON_RESIDUALS = frozenset({"check_pol_val_roll_fwd_resid", "check_pol_val_prosp_resid",
                           "check_surr_chg_cap_resid", "check_cv_cliff_resid",
                           "check_loan_roll_fwd_resid", "check_acq_cost_cap_resid",
                           "check_net_cf_resid"})
RESIDUALS = COUNT_RESIDUALS | WON_RESIDUALS

# The share of its check's tolerance at which each residual's floor sits: a tenth, which
# test_each_residual_floor_is_a_tenth_of_its_checks_tolerance holds (M4's review,
# finding 3).
FLOOR_SHARE = 0.1

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate_base",
                   "lapse_rate", "lapse_rate_mth", "waiver_rate", "waiver_rate_mth")

# The cells that scale with the count: policy_count, the waived strand and the pipeline.
# Every other cell is a per-policy amount, a rate, a share, a clock or a flag, and must not
# move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_if_pay", "pols_waived", "pols_waived_init", "pols_waiver", "pols_pay_exp",
    "pols_waived_exp", "pols_death", "pols_lapse", "pols_surr", "pols_reinstate",
    "pols_lapse_init", "pols_on_books", "pols_exit_cum", "pols_reinstate_cum", "premiums",
    "claims", "claim_expenses", "expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_decrement_sum_resid", "check_net_cf_resid",
    "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the two
# strands, the month's deaths, lapses and surrenders paid, its 부활, then S's rates, which no
# count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_if_pay", "pols_waived", "pols_death",
               "pols_lapse", "pols_surr", "pols_reinstate", "mort_rate", "mort_rate_mth",
               "lapse_rate", "lapse_rate_mth"]
RATES = RESULT_POLS[8:]

# S's three timings and BEF_NB, the one running in force adds; and S's kinds, in
# result_cf's order.  S's total, claims(t), its kind None, is the code ALL at stage "EC"
# (Projection.claims).
S_TIMINGS = ("BEF_DECR", "BEF_LAPSE", "AFT_DECR")
TIMINGS = ("BEF_NB", *S_TIMINGS)
KINDS = ("DEATH", "LAPSE", "REDUCTION")

# A timing and a kind no cell takes: the code past each family's, which pols_if_at and
# claims refuse in modelx, "invalid timing" and "invalid kind".  Both families hold four
# codes, 0 to 3, the caches' one inner width, so compiled each is past its cache and raises
# IndexError instead (the compiled refusal test's COMPILED_ONLY).
NO_TIMING, NO_KIND = 4, 4

# The checks, each refused under a tolerance the frame refuses.
CHECK_CELLS = ("check_pols_roll_fwd", "check_decrement_sum", "check_pol_val_roll_fwd",
               "check_pol_val_prosp", "check_surr_chg_cap", "check_cv_cliff",
               "check_loan_roll_fwd", "check_acq_cost_cap", "check_net_cf")

# What each cell of t holds outside cover, before issue and from the month cover has ended,
# as its docstring says: no flow, no rate read at an age or a policy year the policy does
# not have, no waiver, no 부활.  The type is part of the value.  A count is a float in every
# branch and a flag a bool, because the C step types a cell by the values it returns
# (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing but BEF_NB
# and BEF_DECR, and claims at each kind and at None, its total, all 0.0.  The counts
# BEF_NB and BEF_DECR, pols_if and the two strands are 0 before issue; at t = proj_len()
# every one of them is 0.0, every life having died in the frame's last month, as
# WholeLife_KR_S's pols_if(proj_len()) is (the guard test asserts each side).
OUTSIDE_COVER = {
    "is_active": False, "mort_rate_base": 0.0, "mort_rate": 0.0, "mort_rate_mth": 0.0,
    "lapse_rate_base": 0.0, "lapse_rate": 0.0, "lapse_rate_mth": 0.0,
    "waiver_rate": 0.0, "waiver_rate_mth": 0.0, "pols_waiver": 0.0, "pols_pay_exp": 0.0,
    "pols_waived_exp": 0.0, "pols_death": 0.0, "pols_lapse": 0.0, "pols_surr": 0.0,
    "pols_reinstate": 0.0, "premiums": 0.0, "claim_expenses": 0.0, "expenses": 0.0,
    "commissions": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract, each keyed by a policy year or an attained age the policy does not have there.
# The rates guard themselves, and are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state, in the table's order, the basis fixed at issue, and the cells running
# in force adds to WholeLife_KR_S's, each of which the symbol map must name: the clocks,
# the state's accessors, the basis's cells, which replace three References of S's, and the
# running totals of the decrement sum.
STATE = ("pols_waived_init", "loan_pp_init", "pol_val_init")
BASIS = ("prem_int_rate", "min_guar_rate", "loan_spread")
# And the cells compiling adds, from the C step: the label, point_id, by position (R4); the
# three decodes of a text column, sex_code, is_linked and lapse_basis_code (R6); and the
# 20년납 footing's annuity, annuity_due_20yr, the second band of S's annuity_due, a cell of
# the age (R15).
C_CELLS = ("point_id", "sex_code", "is_linked", "lapse_basis_code", "annuity_due_20yr")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "end_mth", "d_base", "pols_new_biz", *STATE, *BASIS, "pols_lapse_init",
             "pols_on_books", "pols_exit_cum", "pols_reinstate_cum", *C_CELLS)

INFLATION = 0.02        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about a dozen cells deep, but on the two loan twins, whose draw at policy month
# 108 reads the account there before any column has read it, 116 to 119 deep, the account's
# chain back to issue, one cell a month, and passes under this limit, as jplib's FX whole
# life's does at 140.  A backward recursion over the frame, through t + 1, opens a chain as
# long as the frame, and every committed frame longer than a month is 601 months or more,
# but the loan point's at 871, of 41.
CALL_DEPTH = 140

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The rules test
# admits no other.  S's surrenders read the 부활 twelve months ahead, pols_reinstate(t +
# 12), which pols_surr writes as what it reads, reinstate_rate() pols_lapse(t).
LOOK_AHEAD = frozenset()

# The state the model keeps as a ledger keyed by the policy month-end, d: the account and
# the loan, each opened at d_base() from the balance the point carries.  A month-end before
# it is history the row does not hold, which each refuses.  The rules test holds that no
# cell keyed by the policy month, d or u, is read before d_base() or past the frame's last
# month-end, end_mth(), the checks' residuals and the values they read among them, but the
# closed forms of the contract's terms read before it by design (KRLIB-SEC-PLAN.md §4,
# *Settled by Medical's E step*, as M9's review sharpened it, in the form a ledger kept by
# the month takes; M3's review, finding 10): as (cell, the one argument read before
# d_base(), None for any, or LOAN_DRAW for the month-end of the row's draw), the schedules
# fixed at issue, sa_factor at the month-ends either side of the 감액 and cum_prem_pp at
# 납입완료 for the bonus; the premium's pricing at issue, epv_death_mth and annuity_due_mth
# at u = 0; and, since M4's review (finding 2), the payable value at the draw's month-end,
# 12 (loan_year() - 1), which proj_len() reads on a 금리확정형 loan point valued past its
# draw to refuse a balance carried from a draw that lent nothing: the prospective account
# there, prosp_val_pp, with the two accrual-rate annuities of the month it reads,
# epv_death_acc_mth and annuity_due_acc_mth, and the value's other closed forms,
# surr_chg_pp, cv_mult and bonus_pp.
LEDGERS = frozenset({"pol_val_base_pp", "loan_pp"})
LOAN_DRAW = "the draw's month-end"
BEFORE_THE_BOOKS = {"sa_factor": None, "cum_prem_pp": None, "epv_death_mth": 0,
                    "annuity_due_mth": 0, "prosp_val_pp": LOAN_DRAW,
                    "epv_death_acc_mth": LOAN_DRAW, "annuity_due_acc_mth": LOAN_DRAW,
                    "surr_chg_pp": LOAN_DRAW, "cv_mult": LOAN_DRAW, "bonus_pp": LOAN_DRAW}


def _read_before_the_books(proj, name, month):
    """Whether cell ``name`` may be read at policy month or month-end ``month`` before the
    one its row, ``proj``, carries (:data:`BEFORE_THE_BOOKS`)."""
    if name not in BEFORE_THE_BOOKS:
        return False
    allowed = BEFORE_THE_BOOKS[name]
    if allowed is None:
        return True
    if allowed == LOAN_DRAW:
        return proj.loan_year() > 0 and month == 12 * (proj.loan_year() - 1)
    return month == allowed


def _month_ends_outside(proj):
    """Every cached call of a cell of ``proj`` keyed by the policy month, ``d`` or ``u``,
    before the month-end the row carries, ``d_base()``, but :data:`BEFORE_THE_BOOKS`', or
    past the frame's last month-end, ``end_mth()``."""
    first, last = proj.d_base(), proj.end_mth()
    found = []
    for name, cells in proj.cells.items():
        d_pos = [i for i, prm in enumerate(cells.parameters) if prm in ("d", "u")]
        if not d_pos:
            continue
        for args in _cached_args(cells):
            if any(args[i] > last
                   or (args[i] < first and not _read_before_the_books(proj, name, args[i]))
                   for i in d_pos):
                found.append(f"{name}{args}")
    return found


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


def _committed_pipe():
    """The committed pipeline as the file holds it, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / PIPE)


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the 감액 point at 179, whose frame reads the mortality table from
# attained age 64 and the flat lapse basis, and the 금리연동형 point, female, on the
# log-linear basis.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[2], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, pipe=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose pipeline is
    ``pipe`` (the committed one where ``None``), other inputs changed by ``edits``, as
    :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if pipe is not None:
        edits[PIPE] = pipe
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, pipe_edit=None, edits=None):
    """WholeLife_KR_SEC read from a copy whose SEC table is ``edit(_committed())`` and
    whose pipeline is ``pipe_edit(_committed_pipe())``."""
    pipe = None if pipe_edit is None else pipe_edit(_committed_pipe())
    folder = _sec_inputs(tmp_path, edit(_committed()), pipe, edits)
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
    """Evaluate on a point what the splice compares: the reports, the checks but S's
    decrement sum, and the cells no report reaches.

    :func:`kr_sec_support.sweep` calls every check, and ``WholeLife_KR_S``'s
    ``check_decrement_sum`` re-adds the whole history at every month, which modelx holds in
    memory as the square of the frame's months, 318 MiB on the anchor cell alone
    (KRLIB-SEC-PLAN.md §6.2, *Decided* 6): so on S its residual is evaluated at five months
    alone, the first two, the first anniversary, the middle of the frame and its last, and
    the check is left to the conventions' sweep, which runs it on every point.  Every other
    report and check is evaluated, and then what no report reaches, so that the splice and
    the future comparison see it too: the count at each timing over the frame, the waived
    strand's exposure, which SEC's chain forms inline, and the reporting cells no formula
    reads, ``disc_factor``, the premium recomputed on the basis, ``prem_gross_calc_pp``,
    with the net premium and the 저해지 ratio it reads, and the annual premium in force,
    ``premium_at_pp``, over the frame (M3's review, finding 9).  The timings are passed
    through :func:`_code`, so the same sweep serves an SEC point, on which it evaluates the
    decrement sum whole, as SEC's is a running total.
    """
    sec = "pols_new_biz" in proj.cells
    reports = [c for c in proj.cells if c.startswith("result_")]
    for name in reports:
        proj.cells[name]()
    for name in CHECK_CELLS:
        if sec or name != "check_decrement_sum":
            proj.cells[name]()
    end = proj.proj_len()
    for t in sorted({0, 1, 12, end // 2, end - 1} & set(range(end))):
        proj.check_decrement_sum_resid(t)
    for timing in (TIMINGS if sec else S_TIMINGS):
        code = _code(proj, timing)
        for t in range(end):
            proj.pols_if_at(t, code)
    for t in range(end):
        proj.pols_waived_exp(t)
        proj.premium_at_pp(t)
    proj.disc_factor()
    proj.prem_gross_calc_pp()


def _arg_map(sec_proj):
    """The arguments of an S call on ``sec_proj``'s row, or ``None`` to skip the key.

    The spec's ``twin_arg_map``, which maps S's total and its monthly annuities' keys onto
    this model's (``None`` at stage ``"E"``), then: a key whose policy month-end ``d`` or
    policy month ``u`` falls before the month-end the row opens at, :func:`d_base`, is
    skipped, the month-ends before it being history the row does not carry, which it
    refuses to compute (``pol_val_base_pp`` and ``loan_pp`` raise there).
    Every other key is compared at S's arguments: ``d`` and ``u`` are on the same clock in
    both models, only ``t`` moving.  On a twin or a future row ``d_base`` is 0, and nothing
    is skipped.
    """
    base = sec_proj.d_base()
    given = SPEC.twin_arg_map

    def mapped(name, args):
        if given is not None:
            args = given(name, args)
            if args is None:
                return None
        params = sec_proj.cells[name].parameters if name in sec_proj.cells else ()
        for param, value in zip(params, args):
            if param in ("d", "u") and isinstance(value, int) and value < base:
                return None
        return args
    return mapped


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step gave them (``{}`` at stage ``"E"``), and the row's
    argument map, :func:`_arg_map`.  Every comparison of a row with S goes through here, so
    each took the C step's codes and map when they came (USLIB-SEC-PLAN.md §7.1, *Record --
    M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_arg_map(sec_proj), **kwargs)


def _check_tolerance(proj, name):
    """The tolerance residual ``name``'s check holds it to on ``proj``, as the check forms
    it: ``roll_fwd_tol`` a life on the books for the counts, ``val_tol`` of the cover for
    the values, twelve times that for the prospective account, and ``val_tol`` of the cover
    a life on the books for the cash flow statement
    (``test_each_residual_floor_is_a_tenth_of_its_checks_tolerance`` holds each against
    its check)."""
    lives, cover = max(proj.pols_on_books(), 1.0), max(proj.sum_assured(), 1.0)
    if name in COUNT_RESIDUALS:
        return proj.roll_fwd_tol * lives
    if name == "check_pol_val_prosp_resid":
        return 12.0 * proj.val_tol * cover
    if name == "check_net_cf_resid":
        return proj.val_tol * cover * lives
    return proj.val_tol * cover


def _residual_floor(proj, name):
    """The floor at which residual ``name`` compares on ``proj``: a tenth of its check's
    tolerance (:data:`FLOOR_SHARE`, :func:`_check_tolerance`)."""
    return FLOOR_SHARE * _check_tolerance(proj, name)


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold),
    ``result_pols`` and ``result_val``, SEC row ``t`` against S row ``t + month``, frames
    ending together; then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every
    argument S cached inside its frame from ``month`` on, moved onto SEC's clock
    (:func:`_mismatches`).  Both to 1e-9 relative with no absolute floor
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor of 1e-9 passes an error of 1% in
    any value below 1e-7, and the counts late in a whole-life frame fall below 1e-6.  Then
    the cells of :data:`RESIDUALS` alone, whose exact value is 0 and whose computed one
    moves by an ulp of what it closes when an opening state comes back from the CSV one ulp
    off, each at a tenth of its check's tolerance on the SEC row
    (:func:`_residual_floor`).  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None),
                         ("result_val", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    for name in sorted(RESIDUALS - exempt):
        found += _mismatches(s_proj, sec_proj, t_offset=month,
                             atol=_residual_floor(sec_proj, name),
                             exempt=exempt | (set(s_proj.cells) - {name}))
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, ``result_cf``, ``result_pols`` and ``result_val``, then
    cell by cell over every cell of S's but :data:`SPLICE_EXEMPT`.  The shipped 2% expense
    inflation runs from issue in S and from the valuation date here (D7), so
    :data:`INFLATED`'s two columns, and :data:`INFLATION_CELLS`, differ by design and are
    left out; the inflation test holds them.  Every other column and cell must agree, to
    1e-9 relative, with no absolute floor but on the residuals.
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
    """WholeLife_KR_SEC read in place, as committed, and swept once, cold; what it met.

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
    """WholeLife_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """WholeLife_KR_S read in place, as committed, with every point swept
    (:func:`_sweep_s`).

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
    SEC runs on the same assumption tables, and on a model point table and a pipeline of its
    own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with.  No input
    table moves with ``d``: WholeLife's one valuation-clock input is the ``inflation_rate``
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
    assert set(companions) == {PIPE}
    sec_folder = _sec_inputs(root / "sec", table, companions[PIPE])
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
    """R1 and R2's look-ahead on one row, once it has run whole, and its checks.

    The row's reports and checks are run (:func:`kr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`kr_sec_support.full_sweep`): no report of a row need read every
    state, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...],
    "ahead": [...], "months": [...], "raised": [...], "checks": [...]}``: every cached call
    with a negative argument; every precedent keyed by a month before ``t_entry()`` of a
    call keyed by a month at or after it; every precedent keyed by a month beyond ``t + 1``
    of a call keyed by ``t``, but :data:`LOOK_AHEAD`'s, which is empty; every cached call
    of a cell keyed by the policy month, ``d`` or ``u``, past the frame's last month-end,
    ``end_mth()``, or before the month-end the row carries, ``d_base()``, but the closed
    forms read there by design (:func:`_month_ends_outside`); every call the full sweep
    found raising; and every check that is not the bool True, which the light sweep of S
    leaves the decrement sum's to compare with nothing (:func:`_sweep_s`).  A precedent is
    a call's as modelx's dependency graph records it.
    """
    swept = sweep(proj)
    checks = [name for name, value in swept.items()
              if name.startswith("check_") and value is not True]
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    entry = proj.t_entry()
    negative, early, ahead, months = [], [], [], _month_ends_outside(proj)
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
    return {"negative": negative, "early": early, "ahead": ahead, "months": months,
            "raised": raised, "checks": checks}


def _in_payment(x, t):
    """Whether month ``t`` of row ``x`` is in cover and inside its 납입기간."""
    return x.is_active(t) and x.duration_mth(t) < x.prem_period_mths()


def _loan_on(x):
    return x.loan_util() > 0.0 and x.loan_year() > 0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use,
# the account on each basis, the pipeline both partly and wholly filled, a 부활 at t = 0, a
# loan drawn at t = 0 and a 무해지 draw of nothing, the 감액 and the bonus spike at t = 0,
# the cliff at t = 0, a point past 납입완료 and one in its terminal year.  Later in the
# frame, every branch and both sides of each min and max the full grid reaches: the lapse
# curve in payment and past it, the flat basis and the spike, the mortality cap below the
# terminal age and the terminal year's spread, the cliff, the waiver's entrants and its end,
# a 부활 out of the opening pipeline and one out of the frame's lapses, the lapses of the
# last year paid whole, a loan drawn in the frame, a death and a surrender floored by the
# loan, a 감액 paid and one paying nothing, a 무해지 surrender paying nothing, the surrender
# charge running and the 표준형 value floored at 0, the 금리연동형 floor and its declared
# rate, renewal commission, and the frame's end at the terminal age.
AT_VALUATION = {
    "a paying count carried": lambda x: (
        x.duration_mth_init() > 0 and x.policy_count() > 0.0),
    "a waived strand carried": lambda x: x.pols_waived_init() > 0.0,
    "a loan carried": lambda x: x.loan_pp_init() > 0.0,
    "a 금리확정형 account carried": lambda x: (
        x.duration_mth_init() > 0 and x.int_basis() == "fixed" and x.pol_val_init() > 0.0),
    "a 금리연동형 account carried": lambda x: (
        x.duration_mth_init() > 0 and x.int_basis() == "linked"
        and x.pol_val_init() > 0.0),
    "the pipeline partly filled": lambda x: (
        x.reinstate_rate() > 0.0 and 0 < x.duration_mth_init() < 12),
    "the pipeline full": lambda x: (
        x.reinstate_rate() > 0.0 and x.duration_mth_init() >= 12),
    "a 부활 at t = 0": lambda x: x.pols_reinstate(0) > 0.0,
    "a loan drawn at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.loan_draw(x.duration_mth_init()) > 0.0),
    "a 무해지 draw of nothing at t = 0": lambda x: (
        _loan_on(x) and x.duration_mth_init() == 12 * (x.loan_year() - 1)
        and x.loan_draw(x.duration_mth_init()) == 0.0),
    "the 감액 at t = 0": lambda x: x.claims(0, _code(x, "REDUCTION")) > 0.0,
    "the bonus spike at t = 0": lambda x: (
        x.bonus_rate() > 0.0 and x.duration_mth_init() == x.prem_period_mths() - 1),
    "the cliff at t = 0": lambda x: (
        x.prem_term() > 0 and x.cv_floor_ratio() < 1.0
        and x.duration_mth_init() == x.prem_period_mths() - 1),
    "past 납입완료 at t = 0": lambda x: (
        x.prem_term() > 0 and x.duration_mth_init() >= x.prem_period_mths()),
    "the terminal year at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.age(0) == x.omega_age()),
}
IN_FRAME = {
    "the lapse curve in payment": lambda x, t: (
        _in_payment(x, t) and x.lapse_basis() == "loglinear" and x.policy_year(t) > 1),
    "the ultimate lapse past 납입완료": lambda x, t: (
        x.is_active(t) and x.prem_term() > 0 and x.policy_year(t) > x.prem_period()),
    "the flat basis": lambda x, t: x.is_active(t) and x.lapse_basis() == "flat",
    "the bonus spike": lambda x, t: (
        x.bonus_rate() > 0.0 and x.is_active(t)
        and x.duration_mth(t) == x.prem_period_mths() - 1),
    "the mortality cap below the terminal age": lambda x, t: (
        x.is_active(t) and x.age(t) < x.omega_age() and x.mort_rate(t) == 1.0),
    "the terminal year's spread": lambda x, t: (
        x.is_active(t) and x.age(t) == x.omega_age()),
    "the cliff in the frame": lambda x, t: (
        t > 0 and x.prem_term() > 0 and x.cv_floor_ratio() < 1.0
        and x.duration_mth(t) == x.prem_period_mths()),
    "a waiver entrant": lambda x, t: x.pols_waiver(t) > 0.0,
    "the waiver ended past 납입완료": lambda x, t: (
        x.is_active(t) and x.model_point()["waiver_rate"] > 0.0
        and x.waiver_rate(t) == 0.0),
    "a 부활 out of the opening pipeline": lambda x, t: (
        x.pols_reinstate(t) > 0.0 and t - 12 < x.t_entry()),
    "a 부활 out of the frame's lapses": lambda x, t: (
        x.pols_reinstate(t) > 0.0 and t - 12 >= x.t_entry()),
    "the last year's lapses paid whole": lambda x, t: (
        x.reinstate_rate() > 0.0 and x.pols_lapse(t) > 0.0
        and x.duration_mth(t) + 12 >= x.end_mth()),
    "a loan drawn in the frame": lambda x, t: (
        t > 0 and x.is_active(t) and x.loan_draw(x.duration_mth(t)) > 0.0),
    "a death claim floored by the loan": lambda x, t: (
        x.pols_death(t) > 0.0 and x.loan_pp(x.duration_mth(t)) > x.sum_assured_at(t)),
    "a surrender floored by the loan": lambda x, t: (
        x.pols_surr(t) > 0.0 and x.cv_pp(x.duration_mth(t) + 1) > 0.0
        and x.loan_pp(x.duration_mth(t)) > x.cv_pp(x.duration_mth(t) + 1)),
    "a 감액 paid in the frame": lambda x, t: (
        t > 0 and x.claims(t, _code(x, "REDUCTION")) > 0.0),
    "a 감액 paying nothing": lambda x, t: (
        x.is_active(t) and x.reduce_year() > 0
        and x.duration_mth(t) == 12 * x.reduce_year() - 1
        and x.pols_if_at(t, _code(x, "AFT_DECR")) > 0.0
        and x.claims(t, _code(x, "REDUCTION")) == 0.0),
    "a 무해지 surrender paying nothing": lambda x, t: (
        x.cv_floor_ratio() == 0.0 and x.pols_surr(t) > 0.0
        and x.claims(t, _code(x, "LAPSE")) == 0.0),
    "the surrender charge running": lambda x, t: (
        x.is_active(t) and x.surr_chg_pp(x.duration_mth(t) + 1) > 0.0),
    "the 표준형 value floored at 0": lambda x, t: (
        x.is_active(t) and x.pol_val_pp(x.duration_mth(t) + 1)
        < x.surr_chg_pp(x.duration_mth(t) + 1)),
    "the 금리연동형 floor": lambda x, t: (
        x.is_active(t) and x.int_basis() == "linked"
        and x.acc_int_rate() == x.min_guar_rate() > x.decl_rate()),
    "the 금리연동형 declared rate": lambda x, t: (
        x.is_active(t) and x.int_basis() == "linked"
        and x.acc_int_rate() == x.decl_rate() > x.min_guar_rate()),
    "renewal commission": lambda x, t: (
        x.is_active(t) and x.policy_year(t) >= 2 and x.commissions(t) > 0.0),
    "the frame's end at the terminal age": lambda x, t: (
        t == x.proj_len() - 1 and x.age(t) == x.omega_age()),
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
        record = {"negative": [], "early": [], "ahead": [], "months": [], "raised": [],
                  "checks": [], "branches": set(), "failed": _raised(err)}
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


def _every_state_months(p):
    """The S months S point ``p``, an ItemSpace, is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which the pipeline fills and
    ``Data``'s rules for a policy not yet in force end; each tenth anniversary and the
    month before it; the months either side of each event of the point's own, between which
    ``Data``'s and ``proj_len()``'s rules turn: the loan's draw, after which a balance is
    carried, the 감액, 납입완료, the waiver's end with it, and the surrender charge's end;
    and the last 13 months of the frame, the terminal year and the month before it.  With
    ``KRLIB_SEC_FULL=1``, every month.  Each after the twin's month, 0, and before the end
    of cover.
    """
    end = p.proj_len()
    if SEC_FULL:
        return list(range(1, end))
    events = [p.prem_period_mths(), p.surr_chg_period_mths()]
    if p.loan_util() > 0.0 and p.loan_year() > 0:
        events.append(12 * (p.loan_year() - 1))
    if p.reduce_year() > 0:
        events.append(12 * p.reduce_year())
    months = {*range(1, 14), *range(end - 13, end),
              *(m for a in range(120, end, 120) for m in (a - 1, a)),
              *(m for e in events for m in (e - 1, e, e + 1))}
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    return [(point_id, d) for key, point_id in zip(point_keys(s), labels)
            for d in _every_state_months(projection(s, key))]


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table, pipe)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    return _sec_inputs(root, table, companions[PIPE]), table, companions[PIPE]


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
            model.Data.reinstate_pipeline()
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
    carry the count, and ``claims`` at each kind of :data:`KINDS` and at ``ALL``, their
    total, in every month before issue and at ``t = proj_len()``, the first month after
    cover, which the count's look-ahead reads, against :data:`OUTSIDE_COVER`; the counts
    carried, ``pols_if``, ``BEF_NB`` and ``BEF_DECR``, and the two strands, 0 before issue,
    and 0.0 at ``t = proj_len()``, every life having died.  An unknown kind of claim and an
    unknown timing are refused there too, ``claims(t, NO_KIND)`` raising "invalid kind" and
    ``pols_if_at(t, NO_TIMING)`` "invalid timing", each before its guard, so that a bad
    argument is refused in every month (M3's review, finding 11).  Then whether any of
    :data:`IN_COVER_ONLY` was evaluated at a month outside cover on the way, which only a
    fresh ItemSpace can say.  A cell that raises is reported as a fault too, so the scan
    goes on.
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
        for name in ("pols_if", "pols_if_pay", "pols_waived"):
            ask(name, (t,), 0.0)
        for timing in ("BEF_NB", "BEF_DECR"):
            ask("pols_if_at", (t, _code(p, timing)), 0.0)
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0)
                  for timing in TIMINGS if timing not in ("BEF_NB", "BEF_DECR")]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in (*KINDS, "ALL")]
        for name, args, want in calls:
            ask(name, args, want)
        for name, args, text in (("claims", (t, NO_KIND), "invalid kind"),
                                 ("pols_if_at", (t, NO_TIMING), "invalid timing")):
            try:
                got = p.cells[name](*args)
            except Exception as err:            # the refusal asked for
                if _raised(err) != f"ValueError: {text}":
                    faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            else:
                faults.append(f"{where}: {name}{args} = {got!r}, not refused")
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
        ``t + d`` in every column of ``result_cf``, ``result_pols`` and ``result_val``
        both reports hold, and fail frames that end apart.  The cell comparison then
        evaluates every cell of S's but :data:`SPLICE_EXEMPT`, at every argument S cached
        inside its own frame from month ``d`` on, moved onto SEC's clock, and every value
        at a policy month-end from the row's :func:`d_base` on: the counts at every timing,
        the two strands, the 부활, the account, the surrender charge and values, the
        premiums paid, the bonus and the loan among them.  Each compares to 1e-9 relative
        with no absolute floor, but the residuals, which keep their floors
        (:func:`_compare`).  An S cell this model lacked would fail it.

        The months 1 to 13 are the ones that see the pipeline read at the wrong lag: the
        부활 of the frame's first 12 months return lapses that fell before the valuation
        date.  The row is then recorded for the rules test and released (:func:`_settle`).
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
        ``result_cf``, ``result_val`` and every column of ``result_pols`` S's has, and
        every cell of S's but :data:`FUTURE_EXEMPT` agrees at every argument S cached
        inside its own frame, moved ``k`` later.  Each compares as the splice compares,
        with no absolute floor but on the residuals (:func:`_compare`).  Before issue every
        column of ``result_cf``, ``result_pols`` and ``result_val`` is an exact zero, and
        the policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age or a policy year has been evaluated
        at a month before issue.  A count recursion based at ``t == 0`` rather than at
        ``t_entry()``, or a decrement count that evaluates its rate before asking whether
        the month is in cover, still gives the right numbers.  This is the only test that
        sees the first, and the guard test sees the second too.  The pre-issue rows are
        asserted present before they are asserted zero, in every report: a frame that
        opened at issue would have none, and its zeros would hold of nothing.
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, "future", s_point, -k)
        sec_proj = projection(sec, key)
        try:
            frames = {report: sec_proj.cells[report]()
                      for report in ("result_cf", "result_pols", "result_val")}
            assert _compare(s_proj, sec_proj, -k, FUTURE_EXEMPT) == []
            for report, frame in frames.items():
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
        """R1, its look-back and R2's look-ahead, and the ledgers' month-ends, on the rows
        T2 and T3 compare: core or rest; and every check closes on each.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it, and so does a 부활 read without the
          pipeline's branch.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`), its surrenders reading
          the 부활 of their own month where ``WholeLife_KR_S``'s read twelve months ahead.
        * The month-ends: no cell keyed by the policy month was evaluated past the frame's
          last month-end, ``end_mth()``, or before the one the row carries, ``d_base()``,
          the ledgers, the account and the loan (:data:`LEDGERS`), the values and the
          checks' residuals among them, but the closed forms of the contract's terms read
          there by design (:data:`BEFORE_THE_BOOKS`).  A recursion that opened below it
          would read history the row does not have, a check run from issue would read the
          month-ends before the books, and a compiled cache sized from the frame a
          month-end it does not hold (KRLIB-SEC-PLAN.md §4, *Settled by Medical's E step*,
          as M9's review sharpened it, whose year-keyed ledger this model keeps by the
          month; M3's review, finding 10).
        * No call of the full sweep raised, and every check of the row is the bool True:
          S's decrement sum is compared at five months alone (:func:`_sweep_s`), so this is
          where a row's check of it is asked whole.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``KRLIB_SEC_FULL=1``.  The
        new-business twins in the splice's table are no case's, and are left out: on them
        the clocks coincide, and T1 compares them with S cell by cell.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        negative, early, ahead, months, raised, checks, failed = [], [], [], [], [], [], []
        for case in cases:
            record, where = _record_of(spliced, splice_records, case), _case_id(*case)
            negative += [f"{where}: {call}" for call in record["negative"]]
            early += [f"{where}: {read}" for read in record["early"]]
            ahead += [f"{where}: {read}" for read in record["ahead"]]
            months += [f"{where}: {call}" for call in record["months"]]
            raised += [f"{where}: {call}" for call in record["raised"]]
            checks += [f"{where}: {check}" for check in record["checks"]]
            if record["failed"]:
                failed.append(f"{where}: {record['failed']}")
        assert cases, f"the {grid} grid has no rows"
        assert not failed, f"rows that raised: {failed[:10]}"
        assert not raised, f"calls the full sweep found raising: {raised[:10]}"
        assert not checks, f"checks that did not close: {checks[:10]}"
        assert not negative, f"called before the valuation date: {negative[:10]}"
        assert not early, f"read before issue from the books: {early[:10]}"
        assert not ahead, f"read beyond t + 1: {ahead[:10]}"
        assert not months, f"month-ends read outside the ledger: {months[:10]}"

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``WholeLife_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``KRLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table and one pipeline beside the twins:
        ``Data`` reads both, and no row's ``proj_len()`` refuses it, the account each
        금리확정형 row carries meeting its basis's prospective value among them
        (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  The splice's S serves alone: its
        References are the shipped ones but the expense inflation, which moves no state,
        and its table is S's ten points with the eight variants, which reach the states S's
        own points cannot: every module together, a loan after a 감액, the 금리연동형 floor,
        the mortality cap and the longest cover.  ``WholeLife_KR_SEC`` refuses no state
        ``WholeLife_KR_S`` reaches on these inputs, so none is set aside.
        """
        assert set(SPLICED_REFS) == {"inflation_rate"}
        s = spliced[0]
        reached = _states(s)
        folder, rows, pipe = _restated(tmp_path, s, reached)
        assert len(rows) == len(s.Data.model_point_table()) + len(reached)
        assert len(pipe) > 0
        refused = _refused_in_force(folder, SPLICED_REFS)
        assert not refused, f"{len(refused)} refused, first: {refused[:5]}"

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts carried and the two strands are 0 before issue,
        and 0.0 at ``t = proj_len()``, every life having died in the frame's last month,
        as ``WholeLife_KR_S``'s ``pols_if(proj_len())`` is.  So afterwards none of
        :data:`IN_COVER_ONLY` may hold a value from outside cover: ``is_active``'s
        docstring promises that outside cover no count evaluates a rate, and no table is
        read at an attained age or a policy year the policy does not have.

        The committed table's one point issued after the valuation date is the 감액 point,
        so the same scan runs on the splice's future rows, the core's or, with
        ``KRLIB_SEC_FULL=1``, all of them: every module on the 30년납 and the longest
        cover issued at the horizon among them.  Each row is made afresh first and
        released after.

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

        S point 1's twin, the point restated at month 1 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..923 and equal S's frame
        added to itself moved a month earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
        """
        s, sec = spliced
        cases = (("derived", 1, 1), ("future", 1, -12))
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
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 1).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(924))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, both
        interest bases and both lapse bases, 전기납 and a premium term, each of the three
        surrender forms, each module and every module together, the smallest and the
        largest cover and a best-estimate factor past 1; and each kind of valuation month:
        the first months, an anniversary, the surrender charge's end, a draw month, the
        month before 납입완료 and a month past it, a 감액 month, the terminal year and the
        last covered month.  And of some core future case: issued off the valuation
        anniversaries and on them, more than a year on, at the horizon itself, the waiver,
        the loan, the bonus, the 감액 and the longest cover, both sexes, both interest bases,
        전기납 and a premium term, as the splices ask, and the mortality table's ages below
        its first anchor, 20, extrapolated off the published grids it is built on, which
        only a point issued younger reads.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the account on each basis, the pipeline partly and wholly filled, and each
        event at ``t = 0``; and every branch and both sides of every ``min`` and ``max``
        the full grid reaches, the floors on the benefits and on the 표준형 value among them.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        def pay_months(p):
            return 12 * int(at(p, "prem_term"))

        def loan(p):
            return at(p, "loan_util") > 0 and int(at(p, "loan_year")) > 0

        def reduce(p):
            return int(at(p, "reduce_year")) > 0 and at(p, "reduce_frac") > 0

        modules = {"the waiver": lambda p: at(p, "waiver_rate") > 0, "the loan": loan,
                   "the bonus": lambda p: at(p, "bonus_rate") > 0, "the 감액": reduce,
                   "the 부활": lambda p: at(p, "reinstate_rate") > 0}
        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {b} basis": (lambda k, p, d, b=b: at(p, "int_basis") == b)
               for b in ("fixed", "linked")},
            **{f"the {b} lapse": (lambda k, p, d, b=b: at(p, "lapse_basis") == b)
               for b in ("loglinear", "flat")},
            "전기납": lambda k, p, d: int(at(p, "prem_term")) == 0,
            "a premium term": lambda k, p, d: int(at(p, "prem_term")) > 0,
            "the 무해지 form": lambda k, p, d: at(p, "cv_floor_ratio") == 0,
            "the 저해지 form": lambda k, p, d: 0 < at(p, "cv_floor_ratio") < 1,
            "the 표준형 form": lambda k, p, d: at(p, "cv_floor_ratio") == 1,
            **{name: (lambda k, p, d, has=has: has(p)) for name, has in modules.items()},
            "every module together": lambda k, p, d: all(
                has(p) for has in modules.values()),
            "the smallest cover": lambda k, p, d: at(p, "sum_assured") == 10000000,
            "the largest cover": lambda k, p, d: at(p, "sum_assured") == 1000000000,
            "a factor past 1": lambda k, p, d: at(p, "mort_be_factor") > 1,
            "in the second month": lambda k, p, d: d == 1,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "at the surrender charge's end": lambda k, p, d: d == 84,
            "in a draw month": lambda k, p, d: loan(p) and d == 12 * (
                int(at(p, "loan_year")) - 1),
            "the month before 납입완료": lambda k, p, d: (
                pay_months(p) > 0 and d == pay_months(p) - 1),
            "past 납입완료": lambda k, p, d: 0 < pay_months(p) < d,
            "in a 감액 month": lambda k, p, d: reduce(p) and d == 12 * int(
                at(p, "reduce_year")) - 1,
            "in the terminal year": lambda k, p, d: COVER[p] - 12 <= d < COVER[p],
            "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
            **{name: (lambda p, k, has=has: has(p)) for name, has in modules.items()},
            "the longest cover": lambda p, k: COVER[p] == 12 * (OMEGA - 15 + 1),
            **{f"sex {x}": (lambda p, k, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {b} basis": (lambda p, k, b=b: at(p, "int_basis") == b)
               for b in ("fixed", "linked")},
            "전기납": lambda p, k: int(at(p, "prem_term")) == 0,
            "a premium term": lambda p, k: int(at(p, "prem_term")) > 0,
            "the mortality table below its first anchor, 보험나이 20": lambda p, k: int(
                at(p, "issue_age")) < 20,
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

    # -----------------------------------------------------------------------
    # The compiled model on the grid (the C step)

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row, and
        the premiums paid at every month-end of its frame.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_whole_life_c4_also`, a code is simply not compared.  So the cells of a code
        are read from the model, each of a month and one more parameter, a timing or a kind
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the
        splice grid this run selects, the twins, the rows restated in force and the future
        rows among them, each such cell is asked every code in the caches' one inner width,
        0 to 3, and the code past it, in the row's first month on the books, and the codes
        it takes are those it does not refuse, ``invalid timing`` or ``invalid kind``
        (:func:`_codes_taken`): the count's four timings and the claims' three kinds and
        their total, ``ALL``, every code inside the width.  :data:`CODED` must name exactly
        the codes each takes, by the model's own References, row by row.  Then
        :func:`_whole_life_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time: it must ask each cell of a code at every code the
        cell takes on the row, in every month of the frame and the month after it, and no
        other, and ``cum_prem_pp`` at every month-end from ``d_base()`` to ``end_mth()``, so
        that a code or a month-end left out on one kind of row fails here, where a union
        over the rows would pass it.  And it must be the spec's ``c4_also``, which the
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
                    if named != taken or any(len(codes) != width
                                             for codes in taken.values()):
                        found.append(f"{where}: the cells of a code take {taken} in "
                                     f"modelx, CODED names {named}")
                    stand_in = _Asked(p)
                    _whole_life_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes}
                            for cell, codes in taken.items()}
                    want["cum_prem_pp"] = {(d,) for d in range(p.d_base(),
                                                               p.end_mth() + 1)}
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
        assert SPEC.c4_also is _whole_life_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, spliced, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the splice grid's rows, S's points and its variants as twins, restated in
        force at T2's months and issued later, every module on the 30년납, on the 전기납
        point from 15 and on the 감액 point, the longest cover issued at the horizon among
        them, under the splice's References (:data:`SPLICED_REFS`).  The grid is the one
        this run's ``spliced`` selects, the core by default and the full grid under
        ``KRLIB_SEC_FULL=1``, and the test carries no ``sec_full`` mark, since a skipped
        compile test fails the cython_kr job.  The grid's SEC table goes beside the build
        :data:`C4_CHUNK` rows at a time, each chunk with its points' rows of the pipeline,
        modelx sweeps every point fully, and the compiled model must agree at every
        argument modelx caches, identically on x86-64 and to 1e-12 relative elsewhere,
        with every raise and every ``Data`` array (``kr_sec_support.compiled_mismatches``).
        """
        build = sec_build(SEC)
        folder = spliced[1].Data.input_dir()
        table = pd.read_csv(folder / TABLE, index_col="point_id")
        pipe = pd.read_csv(folder / PIPE, dtype={"pols_lapse_init": str})
        found = []
        for start in range(0, len(table), C4_CHUNK):
            chunk = table.iloc[start:start + C4_CHUNK]
            rows = pipe[pipe["point_id"].isin(chunk.index)]
            case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk,
                                 edits={PIPE: rows})
            found += [f"rows {start} on: {line}" for line in compiled_mismatches(
                build, case, refs=SPLICED_REFS, also=_whole_life_c4_also)]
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
      model would run on the C stack (F7), and fails here: ``WholeLife_KR_S``'s
      expected-value annuities, each a backward recursion over the policy months, are
      loops in one cell here, and its premiums paid a loop, not a chain back to issue.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# its base (D5): the cells above the chain and those below it, the first month's rates and
# Data's first reads of its tables.  Measured at M3 on a model just read, at the longest
# cover with every module on, issued now and 120 months on: a cold net_cf in the last
# month runs 9 cells beyond its chain, 1,220 deep, the count's head 6, the waived strand 5,
# the decrement sum's residual 5 and its exits' running total 9, the account 3 and the loan
# 6, each back to its base.  Term's 16, as for uslib's, uklib's and jplib's WholeLife
# (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len() and Data): issued at
# issue_age_min, 15, to the terminal age, 115: 101 years, 1,212 months.
YOUNGEST = 15

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, or at the last month-end of cover but the one where the account is 0, each on a
# read of its own: (cell, the timing it takes, or None, and its clock, "t" or "d").  The
# count, whose paying strand's chain runs beside the waived strand's; the running totals of
# the decrement sum; net_cf over them all; and the account and the loan, on the policy
# clock, each back to the month-end the point opens at, d_base().
CHAIN_HEADS = (("net_cf", None, "t"), ("pols_if_at", "BEF_NB", "t"),
               ("pols_waived", None, "t"), ("check_decrement_sum_resid", None, "t"),
               ("pols_exit_cum", None, "t"), ("pol_val_base_pp", None, "d"),
               ("loan_pp", None, "d"))


def _chain_call(p, cell, timing, clock):
    """The cold call that heads chain ``cell`` on ``p``, and its chain's length: ``(args,
    the month or month-end it runs back to, the length)``."""
    if clock == "t":
        last, base = p.proj_len() - 1, p.t_entry()
    else:
        last, base = p.end_mth() - 1, p.d_base()
    args = (last,) if timing is None else (last, _code(p, timing))
    return args, base, last - base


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
    """The longest cover, every module on, an empty pipeline, and each row's frame and
    ``t_entry()``.

    S point 1's twin issued at 15, 전기납, at the premium S's loading rule gives it, with
    the waiver, the 부활, a 감액 at year 20 and the loan at year 30, after it, issued now and
    120 months on, the shipped ``future_horizon_mth``: frames of 1,212 and 1,332 months,
    whose chains stop at ``t_entry()``, or at ``d_base()``, 0, on the policy clock.  The
    shipped tables serve both: the mortality table runs from 15 to 115.  Returns ``(rows,
    pipe, frames)``.
    """
    committed = _committed()
    anchor = _label(committed, "twin", 1, 0)
    top = committed.index.max()
    rows = committed.loc[[anchor, anchor]].assign(
        issue_age=YOUNGEST, prem_term=0, premium_annual=732323, waiver_rate=0.004,
        reinstate_rate=0.2, reduce_year=20, reduce_frac=0.3, loan_util=1.0, loan_year=30,
    ).set_axis([anchor, top + 1]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1], -120)(rows)
    empty = _committed_pipe().iloc[0:0]
    cover = 12 * (OMEGA - YOUNGEST + 1)
    frames = ((anchor, cover, 0), (top + 1, cover + 120, 120))
    return rows, empty, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to its base, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``WholeLife_KR_S``'s count chain runs two cells a month, each
    strand's and its exposure's, its premiums paid a chain back to issue and its
    annuities a chain forward to the end of cover (KRLIB-SEC-PLAN.md §6.2,
    *Measurements*).  On a model just read, nothing is cached, so modelx's stack trace
    counts how deep a call runs, against one cell a month back to its base,
    ``t_entry()`` on the valuation clock and ``d_base()`` on the policy clock, and
    :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last month of the
    frame, or the last month-end of cover before the account's 0, each on a read of its
    own, at the longest cover, 101 years from issue age 15, issued now and 120 months on,
    every module on (:func:`_longest_rows`), each row's frame asserted first, as uslib's
    §7.5 *Record — M5* and uklib's M1 ask.
    """
    rows, pipe, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, pipe)
    found = []
    for label, months, entry in frames:
        for cell, timing, clock in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                args, base, chain = _chain_call(p, cell, timing, clock)
                depth = _cold_depth(p, cell, args)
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
    step*; KRLIB-SEC-PLAN.md §6.2, *Record — M3*, *Carried*).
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


# The cells the chains recurse through, one a chain: the two strands of the count, the
# running totals of the decrement sum, the account and the loan.  Each must be among those
# the test below checks.
CHAIN_CELLS = frozenset({"pols_if_pay", "pols_waived", "pols_exit_cum",
                         "pols_reinstate_cum", "pol_val_base_pp", "loan_pp"})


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
    through: ``proj_len()``, which every report reads first, ``pols_lapse_init``, which
    names a lag the pipeline lacks, and ``mort_rate_at_age``, which names an age outside
    the table, each held once at a chain's foot; the account's and the loan's refusal of a
    month-end before the valuation date, inside their chains, is one string constant.  On
    a model just read, at the longest cover, issued now (:func:`_longest_rows`), each of
    :data:`CHAIN_HEADS` is called cold, under modelx's stack trace, and the cells on the
    stack at its deepest point are counted.  A cell held there twice or more is one a chain
    recurses through; none of them may format text anywhere in its formula, at a raise, in
    an error branch or into a local, nor raise other than one exception on one string
    constant (:func:`_text_faults`): the frame holds a message's code whether or not its
    branch runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the test would
    check less than it says.
    """
    rows, pipe, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, pipe)
    found, checked = [], set()
    for label, months, entry in frames:
        if entry != 0:
            continue
        for cell, timing, clock in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                p = _point(fresh, label)
                args, base, chain = _chain_call(p, cell, timing, clock)
                stack = _deepest_stack(p, cell, args)
                assert len(stack) > chain, (label, cell, len(stack))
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
    """The count leaves month t by its deaths and lapses, and gains the next month's 부활.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, BEF_DECR)``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, BEF_NB)``, is the month's deaths and lapses less the 부활 at the
    start of ``t + 1``, to 1e-12, and the count carried in is the end-of-month count,
    ``pols_if_at(t, AFT_DECR)``, plus that 부활, to 1e-12, the two strands carried apart
    and summed.  The count carried into ``t = proj_len()`` is 0.0, every life of the last
    month having died, as S's ``pols_if(proj_len())`` is, and so the step from the last
    row closes too.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the deaths and lapses at ``t``, plus the 부활 and the new business of ``t + 1``, row 0
    opening from ``pols_if_init()`` and the month's new business; the two strands sum to
    the count, the paying one carrying the new business, and the surrenders paid are the
    lapses less those the 부활 will return.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = p.pols_death(t) + p.pols_lapse(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out - p.pols_reinstate(t + 1), abs=1e-12), (
                point_id, t)
            assert p.pols_if_at(t, aft) + p.pols_reinstate(t + 1) == pytest.approx(
                p.pols_if_at(t + 1, bef_nb), abs=1e-12), (point_id, t)
        end = p.proj_len()
        assert p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end), point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols["pols_death"] - pols["pols_lapse"]).shift(1)
        expected = ((carried + pols["pols_reinstate"]).fillna(p.pols_if_init())
                    + pols["pols_new_biz"])
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id
        strands = pols["pols_if_pay"] + pols["pols_waived"]
        assert ((pols["pols_if"] - strands).abs() <= 1e-12).all(), point_id
        assert (pols["pols_surr"] <= pols["pols_lapse"]).all(), point_id


# What T4 multiplies the counts by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the premium falls behind the claims.
CANCELLING = frozenset({"net_cf"})


def _scaled_floor(proj, name):
    """The absolute floor of T4's comparison of counted cell ``name`` on ``proj``: a
    residual's, a tenth of its check's tolerance on that many lives
    (:func:`_residual_floor`), and 0 for every other cell."""
    return _residual_floor(proj, name) if name in RESIDUALS else 0.0


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the lives, 2.5 times every flow, the same
    per policy.

    The committed table and pipeline, and a copy with every count multiplied by
    :data:`COUNT_FACTOR`, the waived strand, ``pols_waived_init``, and the pipeline's lives,
    ``pols_lapse_init``, with it, are each read.  On every point ``result_cf`` and the
    counts of ``result_pols`` are 2.5 times the committed table's, element by element, to
    1e-12 relative: a scaled count is a computed float, which may come back from the CSV
    within two ulps (``kr_sec_support``'s module docstring).  ``result_pols``'s rates and
    every column of ``result_val``, the account, the values and the loan, each per policy,
    are the committed table's exactly.  So is every other cell of :data:`COUNTED`, at
    every argument the sweep of the committed table's point cached, :data:`CANCELLING`'s
    ``net_cf`` to 1e-12 of its largest magnitude on the point, where it crosses 0: the
    count at each timing, both strands, the pipeline by lag and the claims of each kind,
    which no report shows, among them, and the residuals, a rounding about 0 on that many
    lives, to their floors (:func:`_scaled_floor`).  And every cell outside
    :data:`COUNTED` (the account, the values, the loan, the premiums paid, every rate, both
    clocks, the flags and the checks) agrees bit for bit at every argument that sweep
    cached.  So a flow that dropped the count, or read it as whole policies, which a table
    of counts of 1 hides from every comparison with S and a count doubled hides here,
    fails.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    # The pipeline's lives go back as the committed file writes them, text for text, so that
    # the base copy reads the very floats the committed table reads.
    pipe = _committed_pipe()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"],
        pols_waived_init=COUNT_FACTOR * table["pols_waived_init"]), pipe.assign(
        pols_lapse_init=COUNT_FACTOR * pipe["pols_lapse_init"])), name=_name("scaled"))
    reports = ("result_cf", "result_pols", "result_val")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if not _on_grid(grid, label):
                continue
            one, many = projection(base, key), projection(scaled, scaled_key)
            _sweep_s(one)
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = ([] if report == "result_val"
                         else [c for c in b.columns if c not in RATES])
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                rates = [c for c in b.columns if c not in flows]
                assert d[rates].equals(b[rates]), (key, report)
            for name in counted:
                floor = _scaled_floor(many, name)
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


# The count each point is read at by the tolerance test: a trillion, at which each of the
# three scaled residuals passes its unscaled tolerance on some committed point.  The count's
# roll-forward and the decrement sum pass roll_fwd_tol, 1e-10, from a million policies on;
# the cash flow statement's tolerance is in won on the cover, val_tol max(SA, 1), 10 won on
# the anchor cell, which its residual passes from about a hundred billion.
MANY_POLICIES = 1e12


def _many(table, pipe, count):
    """The committed table and pipeline with each point counting ``count`` policies, its
    waived strand and its pipeline's lives scaled with it."""
    per = count / table["policy_count"]
    return (table.assign(policy_count=count,
                         pols_waived_init=table["pols_waived_init"] * per),
            pipe.assign(pols_lapse_init=pipe["pols_lapse_init"]
                        * per.reindex(pipe["point_id"]).to_numpy()))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_trillion_policies(tmp_path, grid):
    """The count checks scale their tolerances with the lives on the books, and close at
    1e12.

    A residual is rounding on that many lives, so ``check_pols_roll_fwd`` and
    ``check_decrement_sum`` hold theirs to ``roll_fwd_tol``, 1e-10, times
    ``max(pols_on_books(), 1)``, the paying policies, the waived strand and the
    pipeline's lapses on the books at the valuation instant, and ``check_net_cf`` to
    ``val_tol max(SA, 1)`` times the same, where ``WholeLife_KR_S``'s tolerances are per
    policy: at the counts the other tests use, one policy or less, the two are one.  So
    every committed point is projected from a copy where each counts
    :data:`MANY_POLICIES`, its strand and its pipeline counted with it: every check closes
    on each, and on some point the largest residual of each of the three exceeds its
    unscaled tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4,
    precised at M10).  The account's, the values' and the loan's checks hold per-policy
    amounts, and keep ``WholeLife_KR_S``'s tolerances.  The default run takes
    :data:`CORE_POINTS`, and the full grid the other committed points, each set showing
    every scaling at work.
    """
    table, pipe = _many(_committed(), _committed_pipe(), MANY_POLICIES)
    model = mx.read_model(_sec_inputs(tmp_path, table, pipe), name=_name("many"))
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            assert p.policy_count() == MANY_POLICIES
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (point_id, check)
            unscaled = {"check_pols_roll_fwd_resid": p.roll_fwd_tol,
                        "check_decrement_sum_resid": p.roll_fwd_tol,
                        "check_net_cf_resid": p.val_tol * max(p.sum_assured(), 1.0)}
            for resid, tol in unscaled.items():
                worst = max(abs(p.cells[resid](t)) for t in range(p.proj_len()))
                if worst > tol:
                    past.add(resid)
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past == {"check_pols_roll_fwd_resid", "check_decrement_sum_resid",
                    "check_net_cf_resid"}, past


# ---------------------------------------------------------------------------
# The rows S is read beside, outside a class: the counting-none rows, read by the tests
# that need them


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        cells[where(table)] = value
        return table.assign(**{column: cells})
    return edit


def _key_is(column, value):
    return lambda t: t[column] == value


# Every policy lapsing in policy year 1: the flat basis's first-year rate at 1, on S's
# 감액 point, which reads the flat basis and the 부활, under the splice's References.
# Month 0's survivors all lapse, so through the first policy year S counts no policy and
# holds every one of them in its pipeline, and at month 12 its 부활 brings a fifth of them
# back: the rows of S's month 1, counting none, its pipeline one lag, and of month 12,
# counting none before the 부활 of its first month.
LAPSE_YEAR_1_AT_1 = {LAPSE: _written("first_year_rate", 1.0,
                                     _key_is("lapse_basis", "flat"))}
COUNTING_NONE_POINT = 10
COUNTING_NONE_MTHS = (1, 12)


def _counting_none(tmp_path, point=COUNTING_NONE_POINT, months=COUNTING_NONE_MTHS):
    """S on ``point`` alone, :data:`COUNTING_NONE_POINT` or a variant of
    :data:`VARIANTS`, on :data:`LAPSE_YEAR_1_AT_1`'s table under :data:`SPLICED_REFS`, and
    the rows the generator builds of it at ``months``, :data:`COUNTING_NONE_MTHS`, with
    their pipeline: ``(s, rows, pipe)``, S for the caller to close."""
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=_s_table_with_variants().loc[[point]],
                                  edits=LAPSE_YEAR_1_AT_1), name=_name("counting_none_s"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    spec = dataclasses.replace(SPEC, derived=tuple((point, d) for d in months), future=())
    rows, companions = build_sec_table(spec, s)
    return s, rows, companions[PIPE]


def test_a_reinstatement_point_counting_no_policy_takes_its_lapses_back(tmp_path):
    """A point counting no paying policy at the valuation instant takes back the lapses
    its pipeline holds, as ``WholeLife_KR_S`` does (JPLIB-SEC-PLAN.md §4, *Settled by
    Term's E step*; D6).

    The pipeline is the lives counted as the policies are, not a ratio to the count in
    force, so a point that counts 0 carries it, where a pipeline per policy in force would
    hold 0 there and drop S's 부활 and every premium and claim they bring.  The rows of S's
    감액 point restated at month 1 and month 12 under :data:`LAPSE_YEAR_1_AT_1`, generated
    from S and read by SEC on the same table under :data:`SPLICED_REFS`, hold that state:
    no paying policy, and month 0's lapses in the pipeline, a lag of one on the first and
    of twelve on the second.  Each takes them back, at ``t = 11`` and at ``t = 0``, its
    count above 0 from then, and continues S's projection from its month in every cell, as
    T2 compares a row (:func:`_compare`).
    """
    s, rows, pipe = _counting_none(tmp_path / "s")
    sec = None
    try:
        sp = _point(s, COUNTING_NONE_POINT)
        _sweep_s(sp)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, pipe, LAPSE_YEAR_1_AT_1),
                            name=_name("counting_none"))
        for ref, value in SPLICED_REFS.items():
            setattr(sec.Projection, ref, value)
        table = rows.set_index("point_id")
        for d in COUNTING_NONE_MTHS:
            label = _label(table, "derived", COUNTING_NONE_POINT, d)
            p = _point(sec, label)
            held = pipe[pipe["point_id"] == label]
            back = 12 - d
            assert p.policy_count() == 0.0 and p.pols_waived_init() == 0.0
            assert len(held) == d and (held["pols_lapse_init"] > 0.0).any(), held
            assert [p.pols_if(t) for t in range(back)] == [0.0] * back
            assert p.pols_reinstate(back) > 0.0 and p.pols_if(back) > 0.0
            assert p.pols_reinstate(back) == p.reinstate_rate() * p.pols_lapse_init(d)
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


def test_the_count_checks_close_on_a_waived_strand_carried_at_a_count_of_0(tmp_path):
    """The count checks' tolerances scale with the lives the waived strand holds, where the
    paying count is 0.

    The policies whose premium is waived are on the books as the paying ones are, and the
    residuals of the count, the decrement sum and the cash flows round on them as on the
    paying policies, so ``pols_on_books()`` counts the strand beside the paying count and
    the pipeline.  The waiver point valued at 120, read with no paying policy and
    :data:`MANY_POLICIES` in its waived strand: every check closes, and each of the three
    residuals the scale serves exceeds its unscaled tolerance, ``roll_fwd_tol``, 1e-10, or
    ``val_tol max(SA, 1)``, so the strand's lives in each scale are what close it.  A
    scale that left the strand out would read one life, and fail them.
    """
    label = _label(_committed(), "derived", 7, 120)
    row = _committed().loc[[label]].assign(policy_count=0.0,
                                           pols_waived_init=MANY_POLICIES)
    model = mx.read_model(_sec_inputs(tmp_path, row, _committed_pipe().iloc[0:0]),
                          name=_name("strand_at_0"))
    try:
        p = _point(model, label)
        assert p.policy_count() == 0.0 and p.pols_on_books() == MANY_POLICIES
        for check in CHECK_CELLS:
            assert p.cells[check]() is True, check
        for resid, tol in (("check_pols_roll_fwd_resid", p.roll_fwd_tol),
                           ("check_decrement_sum_resid", p.roll_fwd_tol),
                           ("check_net_cf_resid", p.val_tol * max(p.sum_assured(), 1.0))):
            assert max(abs(p.cells[resid](t)) for t in range(p.proj_len())) > tol, resid
        del p
    finally:
        _release_all(model)
        model.close()


# The lives the pipeline-at-0 test takes its row's pipeline at: the counting-none row of
# month 1, its lives multiplied so that each of the three residuals the scale serves
# passes its unscaled tolerance, the cash flow statement's from about a hundred billion
# lives (MANY_POLICIES).
PIPE_LIVES = 1e12


def test_the_count_checks_close_on_a_pipeline_carried_at_a_count_of_0(tmp_path):
    """The count checks' tolerances scale with the lives the pipeline holds, where the
    paying count is 0 (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*).

    A point counting no paying policy carries its pipeline, and the residuals of the count,
    the decrement sum and the cash flows then round on the pipeline's lives, taken back
    into the count, where ``max(policy_count(), 1)`` would be 1.  So each check's tolerance
    is scaled by the lives on the books at the valuation instant, the paying policies, the
    waived strand and the pipeline's, ``pols_on_books()``.  The counting-none row of
    :data:`COUNTING_NONE_POINT` at month 1 (:func:`_counting_none`), its pipeline's lives
    multiplied by :data:`PIPE_LIVES` and its count left at 0, is read under
    :data:`SPLICED_REFS` on that table: every check closes, and each of the three residuals
    the scale serves exceeds its unscaled tolerance, ``roll_fwd_tol``, 1e-10, or ``val_tol
    max(SA, 1)``, so the pipeline's lives in each scale are what close it.
    """
    s, rows, pipe = _counting_none(tmp_path / "s", months=(1,))
    _release_all(s)
    s.close()
    row = rows[rows["source_mth"] == 1]
    label = row["point_id"].iloc[0]
    held = pipe[pipe["point_id"] == label]
    model = mx.read_model(_sec_inputs(tmp_path / "sec", row, held.assign(
        pols_lapse_init=PIPE_LIVES * held["pols_lapse_init"]), LAPSE_YEAR_1_AT_1),
        name=_name("pipe_at_0"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(model.Projection, ref, value)
        p = _point(model, label)
        assert p.policy_count() == 0.0 and p.pols_on_books() > PIPE_LIVES / 10
        for check in CHECK_CELLS:
            assert p.cells[check]() is True, check
        for resid, tol in (("check_pols_roll_fwd_resid", p.roll_fwd_tol),
                           ("check_decrement_sum_resid", p.roll_fwd_tol),
                           ("check_net_cf_resid", p.val_tol * max(p.sum_assured(), 1.0))):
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
# coerce the column to numbers, so each is refused as a count, a duration, a rate or a
# state that is not a number.  The repeated point_id holds another policy under the same
# label, as a bad extract would, so that the check must look at the labels and not at whole
# rows.  The point_ids are the committed table's: 1 to 10 the twins of S's points; 11, the
# anchor cell at 15; 12, at 84, the surrender charge's end; 13, at 239, its cliff; 14, at
# 240, past it; 15, at 911, its last month; 16, the 무해지 point at 108, its draw month;
# 17, the 30년납 at 360; 18, the 전기납 point at 300; 19, the loan point at 108, its draw
# month; 20, at 300, and 21, at 871, each carrying its loan; 22, the waiver point at 120,
# and 23, at 240, each carrying its waived strand; 24, the bonus point at 83, and 25, at
# 85; 26, the 금리연동형 point at 240; 27 to 31, the 감액 point at 12, 30, 179, 180 and 191,
# each with its pipeline; 32, the 감액 point issued 13 months on.  A {file} in a message is
# the table's filename: every case is read by one model, from a file of its own (the
# malformed fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _count(points):
    return (f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
            f"{points}")


def _whole(column, points):
    return f"{{file}}: {column} must be a whole number; it is not at point_id {points}"


def _below(column, points):
    return f"{{file}}: {column} must be below 2**53 in size; it is not at point_id {points}"


def _above_0(column, points):
    return f"{{file}}: {column} must be a number above 0; it is not at point_id {points}"


def _share(column, points):
    return (f"{{file}}: {column} must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _zero_or_more(column, points):
    return (f"{{file}}: {column} must be a number, 0 or more; it is not at point_id "
            f"{points}")


def _menu(points):
    return (f"{{file}}: prem_term must be 0, 5, 7, 10, 15, 20 or 30, or run from issue to "
            f"age 60, 65 or 70; it is not at point_id {points}")


def _unit(points):
    return (f"{{file}}: sum_assured must be a whole number of 1,000,000 won; it is not at "
            f"point_id {points}")


def _not_yet(column, points):
    return (f"{{file}}: {column} must be 0 on a policy not yet in force, duration_mth 0 or "
            f"less; it is not at point_id {points}")


def _waived(points):
    return (f"{{file}}: pols_waived_init must be a number, zero or more; it is not at "
            f"point_id {points}")


def _no_waiver(points):
    return (f"{{file}}: pols_waived_init must be 0 where waiver_rate is 0, no policy "
            f"entering the waived strand; it is not at point_id {points}")


def _balance(points):
    return (f"{{file}}: loan_pp_init must be a number, zero or more; it is not at point_id "
            f"{points}")


def _no_balance(points):
    return (f"{{file}}: loan_pp_init must be 0 without the loan module, at or before the "
            f"draw month, and on a no-surrender-value point whose draw fell inside its "
            f"premium term; it is not at point_id {points}")


def _account(points):
    return (f"{{file}}: pol_val_init must be a finite number; it is not at point_id "
            f"{points}")


def _loan_at_reduction(points):
    return (f"{{file}}: a point may not draw its loan at or before its 감액's anniversary, "
            f"loan_year at most reduce_year + 1, which WholeLife_KR_S nets twice before it "
            f"and lends against the unreduced value at it; it does at point_id {points}")


# The columns a formula or a check reads, which Data refuses a table without, in its order.
READ_COLUMNS = ("policy_count", "duration_mth", "sex", "issue_age", "sum_assured",
                "prem_term", "premium_annual", "cv_floor_ratio", "prem_susp_ratio",
                "int_basis", "decl_rate", "lapse_basis", "waiver_rate", "loan_util",
                "loan_year", "bonus_rate", "reduce_year", "reduce_frac", "reinstate_rate",
                "mort_be_factor", "prem_int_rate", "min_guar_rate", "loan_spread",
                "pols_waived_init", "loan_pp_init", "pol_val_init")

MALFORMED = [
    ("a negative count", _set("policy_count", [11], -0.1), _count([11])),
    ("a count one float below 0", _set("policy_count", [12], math.nextafter(0.0, -1.0)),
     _count([12])),
    ("a blank count", _set("policy_count", [12], float("nan")), _count([12])),
    ("two bad counts", _set("policy_count", [11, 13], -1.0), _count([11, 13])),
    ("a text count", _set("policy_count", [14], "abc"), _count([14])),
    ("an infinite count", _set("policy_count", [14], float("inf")), _count([14])),
    ("a fractional duration", _set("duration_mth", [11], 15.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [11]"),
    ("a blank duration", _set("duration_mth", [32], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [32]"),
    ("a text duration", _set("duration_mth", [13], "x239"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [13]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [11], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11, 13]"),
    ("issued beyond the horizon", _set("duration_mth", [32], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [32]"),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in READ_COLUMNS],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="WL-KR-9099")]),
     "{file}: point_id [11] appears more than once"),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    ("an unknown interest basis", _set("int_basis", [9], "variable"),
     "{file}: int_basis must be fixed or linked; it is not at point_id [9]"),
    ("an unknown lapse basis", _set("lapse_basis", [10], "step"),
     "{file}: lapse_basis must be loglinear or flat; it is not at point_id [10]"),
    # WholeLife_KR_S reads each with int(), which cuts a fraction without a word.
    ("a blank issue age", _set("issue_age", [1], float("nan")), _whole("issue_age", [1])),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     _whole("issue_age", [2])),
    ("a text issue age", _set("issue_age", [3], "x40"), _whole("issue_age", [3])),
    ("an issue age of 40.5", _set("issue_age", [1], 40.5), _whole("issue_age", [1])),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age, a term or a year of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("issue_age", [1], 1e19), _below("issue_age", [1])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53), _below("issue_age", [1])),
    ("a premium term of 20.5 years", _set("prem_term", [1], 20.5),
     _whole("prem_term", [1])),
    ("a premium term of 2**53 years", _set("prem_term", [1], 2.0 ** 53),
     _below("prem_term", [1])),
    ("a blank loan year", _set("loan_year", [6], float("nan")), _whole("loan_year", [6])),
    # Each column WholeLife_KR_S reads with int() held at a half, refused as not whole
    # before its 2**53 bound (KRLIB-SEC-PLAN.md §4, *Decided at the review of M1*): the
    # issue age and the premium term above, the loan's year and the 감액's here.
    ("a loan year of 9.5", _set("loan_year", [6], 9.5), _whole("loan_year", [6])),
    ("a loan year of 2**53", _set("loan_year", [6], 2.0 ** 53), _below("loan_year", [6])),
    ("a 감액 year of 14.5", _set("reduce_year", [10], 14.5), _whole("reduce_year", [10])),
    ("a 감액 year of 2**53", _set("reduce_year", [10], 2.0 ** 53),
     _below("reduce_year", [10])),
    ("a negative sum assured", _set("sum_assured", [1], -1.0),
     _above_0("sum_assured", [1])),
    ("a sum assured of 0", _set("sum_assured", [2], 0.0), _above_0("sum_assured", [2])),
    ("a text sum assured", _set("sum_assured", [9], "100m"), _above_0("sum_assured", [9])),
    ("an infinite sum assured", _set("sum_assured", [8], float("inf")),
     _above_0("sum_assured", [8])),
    ("a premium of 0", _set("premium_annual", [4], 0.0), _above_0("premium_annual", [4])),
    ("a blank premium", _set("premium_annual", [5], float("nan")),
     _above_0("premium_annual", [5])),
    # Each a share or a probability, and each module's switch, which WholeLife_KR_S
    # compares with 0: a blank, NaN, compares false both ways.
    ("a blank waiver rate", _set("waiver_rate", [7], float("nan")),
     _share("waiver_rate", [7])),
    ("a waiver rate one float past 1", _set("waiver_rate", [7], math.nextafter(1.0, 2.0)),
     _share("waiver_rate", [7])),
    ("a negative suppression factor", _set("cv_floor_ratio", [1], -0.1),
     _share("cv_floor_ratio", [1])),
    ("a blank premium suspension ratio", _set("prem_susp_ratio", [3], float("nan")),
     _share("prem_susp_ratio", [3])),
    ("a text loan share", _set("loan_util", [6], "all"), _share("loan_util", [6])),
    ("a bonus rate past 1", _set("bonus_rate", [8], 1.5), _share("bonus_rate", [8])),
    ("a 부활 rate one float below 0",
     _set("reinstate_rate", [10], math.nextafter(0.0, -1.0)),
     _share("reinstate_rate", [10])),
    ("a 감액 of the whole cover", _set("reduce_frac", [10], 1.0),
     "{file}: reduce_frac must be a number from 0 to below 1; it is not at point_id [10]"),
    ("a negative 감액", _set("reduce_frac", [10], -0.5),
     "{file}: reduce_frac must be a number from 0 to below 1; it is not at point_id [10]"),
    # Each range below held one float past its edge, every value read back exactly by
    # pandas' default parser, and at its edge in the edges test (JPLIB-SEC-PLAN.md §4,
    # *Settled by Medical's E step*; M3's review, finding 6).
    ("a 감액 one float below 0", _set("reduce_frac", [10], math.nextafter(0.0, -1.0)),
     "{file}: reduce_frac must be a number from 0 to below 1; it is not at point_id [10]"),
    ("a negative mortality factor", _set("mort_be_factor", [10], -0.9),
     "{file}: mort_be_factor must be a number, 0 or more; it is not at point_id [10]"),
    ("a mortality factor one float below 0",
     _set("mort_be_factor", [10], math.nextafter(0.0, -1.0)),
     "{file}: mort_be_factor must be a number, 0 or more; it is not at point_id [10]"),
    ("an infinite mortality factor", _set("mort_be_factor", [1], float("inf")),
     "{file}: mort_be_factor must be a number, 0 or more; it is not at point_id [1]"),
    ("a negative 예정이율", _set("prem_int_rate", [1], -0.01),
     _zero_or_more("prem_int_rate", [1])),
    ("a blank 최저보증이율", _set("min_guar_rate", [9], float("nan")),
     _zero_or_more("min_guar_rate", [9])),
    ("an infinite 가산금리", _set("loan_spread", [6], float("inf")),
     _zero_or_more("loan_spread", [6])),
    ("a declared rate written as text", _set("decl_rate", [9], "3%"),
     _zero_or_more("decl_rate", [9])),
    *[(f"a {column} one float below 0", _set(column, [9], math.nextafter(0.0, -1.0)),
       _zero_or_more(column, [9]))
      for column in ("prem_int_rate", "min_guar_rate", "loan_spread", "decl_rate")],
    # The contract writes 전기납, a 5, 7, 10, 15, 20 or 30 year 납입기간, or a 세납 term to
    # 60, 65 or 70 (product-spec.md), menus Data holds as it holds a code.
    ("a premium term of 12 years", _set("prem_term", [1], 12), _menu([1])),
    ("a premium term of 8 years", _set("prem_term", [8], 8), _menu([8])),
    ("a premium term to age 75", _set("prem_term", [1], 35), _menu([1])),
    # A negative term whose issue age and it make 60, 65 or 70, which WholeLife_KR_S would
    # read as 전기납: the 세납 terms run from issue (M3's review, finding 5).
    ("a premium term of -5 years at 65", _set("prem_term", [5], -5), _menu([5])),
    ("a sum assured off the unit", _set("sum_assured", [1], 100500000), _unit([1])),
    ("a sum assured of 1,000 won", _set("sum_assured", [5], 1000), _unit([5])),
    ("a loan in its first year", _set("loan_year", [6], 1),
     "{file}: loan_year must be 0 or 2 or more; it is not at point_id [6]"),
    ("a negative loan year", _set("loan_year", [3], -1),
     "{file}: loan_year must be 0 or 2 or more; it is not at point_id [3]"),
    ("a negative 감액 year", _set("reduce_year", [10], -1),
     "{file}: reduce_year must be 0 or more; it is not at point_id [10]"),
    # WholeLife_KR_S pays the 감액 net of a share of the loan and keeps the whole balance
    # against the reduced contract (KRLIB-SEC-PLAN.md §6.2, *Decided* 3), and lends a loan
    # drawn at the 감액's anniversary, the start of policy year reduce_year + 1, against the
    # value before the reduction paid on it (M3's review, finding 1): S point 10, a 감액 of
    # half at year 15, with the loan at year 16 lends 80% of the unreduced value, 160% of
    # what is left.  The edges test reads the loan at year 17.
    ("a loan drawn at the 감액", _then(_set("loan_util", [10], 1.0),
                                    _set("loan_year", [10], 15)),
     _loan_at_reduction([10])),
    ("a loan drawn at the 감액's anniversary", _then(_set("loan_util", [10], 1.0),
                                                  _set("loan_year", [10], 16)),
     _loan_at_reduction([10])),
    ("a loan drawn before the 감액", _then(_set("loan_util", [27], 1.0),
                                        _set("loan_year", [27], 10)),
     _loan_at_reduction([27])),
    ("a waived strand on new business", _set("pols_waived_init", [7], 0.01),
     _not_yet("pols_waived_init", [7])),
    ("a loan on future business", _set("loan_pp_init", [32], 1000.0),
     _not_yet("loan_pp_init", [32])),
    ("an account on new business", _set("pol_val_init", [1], 1.0),
     _not_yet("pol_val_init", [1])),
    ("a negative waived strand", _set("pols_waived_init", [22], -0.1), _waived([22])),
    ("a waived strand one float below 0",
     _set("pols_waived_init", [22], math.nextafter(0.0, -1.0)), _waived([22])),
    ("a blank waived strand", _set("pols_waived_init", [22], float("nan")),
     _waived([22])),
    ("an infinite waived strand", _set("pols_waived_init", [23], float("inf")),
     _waived([23])),
    ("a waived strand without the waiver", _set("pols_waived_init", [11], 0.01),
     _no_waiver([11])),
    ("a waived strand one float above 0 without the waiver",
     _set("pols_waived_init", [11], math.nextafter(0.0, 1.0)), _no_waiver([11])),
    ("a negative loan", _set("loan_pp_init", [20], -1.0), _balance([20])),
    ("a loan one float below 0", _set("loan_pp_init", [20], math.nextafter(0.0, -1.0)),
     _balance([20])),
    ("a blank loan", _set("loan_pp_init", [20], float("nan")), _balance([20])),
    ("an infinite loan", _set("loan_pp_init", [21], float("inf")), _balance([21])),
    ("a loan without the module", _set("loan_pp_init", [11], 1000.0), _no_balance([11])),
    ("a loan one float above 0 without the module",
     _set("loan_pp_init", [11], math.nextafter(0.0, 1.0)), _no_balance([11])),
    # The draw is month 0's event at the draw month, so the balance entering it is 0.
    ("a loan carried into the draw month", _set("loan_pp_init", [19], 1000.0),
     _no_balance([19])),
    ("a 무해지 loan drawn inside the premium term",
     _then(_set("duration_mth", [16], 109), _set("loan_pp_init", [16], 1000.0)),
     _no_balance([16])),
    # The 전기납 point made 무해지, its loan drawn at year 10: its whole life is its premium
    # term, so WholeLife_KR_S holds its balance 0 for life (M3's review, finding 6).
    ("a 무해지 전기납 loan", _then(_set("cv_floor_ratio", [18], 0.0),
                                _set("loan_util", [18], 1.0), _set("loan_year", [18], 10),
                                _set("loan_pp_init", [18], 1000.0)),
     _no_balance([18])),
    ("a blank account", _set("pol_val_init", [11], float("nan")), _account([11])),
    ("an infinite account", _set("pol_val_init", [12], float("-inf")), _account([12])),
    # Data's rules are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    # M12*): each row below breaks two rules, one in each stretch of the list, and is named
    # by the first, as the docstring of Data.model_point_table numbers them.
    ("a repeated point_id whose copy counts below 0 (rules 2, 3)",
     lambda t: pd.concat([t, t.loc[[11]].assign(
         policy_id="WL-KR-9099", policy_count=-1.0)]),
     "{file}: point_id [11] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [16], 108.5)),
     _count([16])),
    ("a fractional duration beyond the horizon (rules 4, 5)",
     _set("duration_mth", [32], -121.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [32]"),
    ("issued beyond the horizon with an unknown sex (rules 5, 6)",
     _then(_set("duration_mth", [32], -121), _set("sex", [32], "X")),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [32]"),
    ("an unknown sex and an infinite issue age (rules 6, 7)",
     _then(_set("sex", [8], "X"), _set("issue_age", [8], float("inf"))),
     "{file}: sex must be M or F; it is not at point_id [8]"),
    ("a blank issue age and a sum assured of 0 (rules 7, 8)",
     _then(_set("issue_age", [2], float("nan")), _set("sum_assured", [2], 0.0)),
     _whole("issue_age", [2])),
    ("a sum assured of 0 and a waiver rate past 1 (rules 8, 9)",
     _then(_set("sum_assured", [3], 0.0), _set("waiver_rate", [3], 1.5)),
     _above_0("sum_assured", [3])),
    ("a 부활 rate past 1 and a negative factor (rules 9, 10)",
     _then(_set("reinstate_rate", [10], 1.5), _set("mort_be_factor", [10], -1.0)),
     _share("reinstate_rate", [10])),
    ("a negative factor and a negative 예정이율 (rules 10, 11)",
     _then(_set("mort_be_factor", [1], -1.0), _set("prem_int_rate", [1], -0.01)),
     "{file}: mort_be_factor must be a number, 0 or more; it is not at point_id [1]"),
    ("a negative 최저보증이율 and a premium term of 12 (rules 11, 12)",
     _then(_set("min_guar_rate", [1], -0.01), _set("prem_term", [1], 12)),
     _zero_or_more("min_guar_rate", [1])),
    ("a premium term of 12 off the unit (rules 12, 13)",
     _then(_set("prem_term", [1], 12), _set("sum_assured", [1], 100500000)), _menu([1])),
    ("a sum assured off the unit and a loan in its first year (rules 13, 14)",
     _then(_set("sum_assured", [6], 100500000), _set("loan_year", [6], 1)), _unit([6])),
    ("a loan in its first year before the 감액 (rules 14, 15)",
     _then(_set("loan_util", [10], 1.0), _set("loan_year", [10], 1)),
     "{file}: loan_year must be 0 or 2 or more; it is not at point_id [10]"),
    ("a loan at the 감액 of future business holding a strand (rules 15, 16)",
     _then(_set("loan_util", [32], 1.0), _set("loan_year", [32], 15),
           _set("pols_waived_init", [32], 0.01)),
     _loan_at_reduction([32])),
    ("a negative strand on future business (rules 16, 17)",
     _set("pols_waived_init", [32], -0.1), _not_yet("pols_waived_init", [32])),
    ("a negative strand and a negative loan (rules 17, 18)",
     _then(_set("pols_waived_init", [20], -0.1), _set("loan_pp_init", [20], -1.0)),
     _waived([20])),
    ("a loan without the module and a blank account (rules 18, 19)",
     _then(_set("loan_pp_init", [11], 1000.0), _set("pol_val_init", [11], float("nan"))),
     _no_balance([11])),
]


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 132 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(132, 100, -1))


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


# Each malformed pipeline is the committed one with one fault, on the committed table.  The
# lines are the file's, the header line 1: the committed pipeline holds each of points 27
# to 31 at lags 1 to 12, point 27's on lines 2 to 13, point 28's on 14 to 25, and so on,
# each point's lag k on line 2 + 12 (point - 27) + (k - 1), and a row appended is on line
# 62.
def _lines(edit_rows):
    """An edit of the pipeline by ``edit_rows(table)``, on a default index."""
    return lambda table: edit_rows(table.copy()).reset_index(drop=True)


def _cell(row, column, value):
    """An edit of the pipeline that writes ``value`` into ``column`` at its ``row``."""
    def edit(table):
        cells = table[column].astype(object)
        cells.iloc[row] = value
        return table.assign(**{column: cells})
    return _lines(edit)


def _extra(**row):
    """An edit of the pipeline that appends a row of its own."""
    return _lines(lambda table: pd.concat([table, pd.DataFrame([row])]))


LAG_RANGE = (f"{PIPE}: lag must be from 1 to 12 and to its point's duration_mth, the "
             f"months since issue at the valuation date; it is not on line ")
LIVES = f"{PIPE}: pols_lapse_init must be a number, zero or more; it is not on line "
NO_MODULE = (f"{PIPE}: a point without the 부활 module, reinstate_rate 0, holds no "
             f"pipeline; a line names one on line ")

MALFORMED_PIPE = [
    *[(f"no {column} column", _lines(lambda t, c=column: t.drop(columns=c)),
       f"{PIPE} has no {column} column")
      for column in ("point_id", "lag", "pols_lapse_init")],
    ("a fractional point_id", _cell(0, "point_id", 27.5),
     f"{PIPE}: point_id must be a whole number; it is not on line [2]"),
    ("a text lag", _cell(2, "lag", "three"),
     f"{PIPE}: lag must be a whole number; it is not on line [4]"),
    ("a blank lag", _cell(7, "lag", float("nan")),
     f"{PIPE}: lag must be a whole number; it is not on line [9]"),
    ("a lag of 2.5", _cell(1, "lag", 2.5),
     f"{PIPE}: lag must be a whole number; it is not on line [3]"),
    ("a lag past int64", _cell(1, "lag", 1e19),
     f"{PIPE}: lag must be below 2**53 in size; it is not on line [3]"),
    # Each int64 key of a companion is held below 2**53 at the bound itself
    # (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ("a lag of 2**53", _cell(1, "lag", 2.0 ** 53),
     f"{PIPE}: lag must be below 2**53 in size; it is not on line [3]"),
    ("a point_id of 2**53 in the pipeline", _cell(2, "point_id", 2.0 ** 53),
     f"{PIPE}: point_id must be below 2**53 in size; it is not on line [4]"),
    ("a point the table lacks", _extra(point_id=99, lag=1, pols_lapse_init=0.0),
     f"{PIPE}: point_id [99] on line [62] is no point of {TABLE}"),
    ("a lag twice", _extra(point_id=27, lag=3, pols_lapse_init=0.004),
     f"{PIPE}: each point_id and lag must have one row; point_id 27 lag 3 is on line "
     f"[4, 62]"),
    ("a lag of 0", _cell(0, "lag", 0), LAG_RANGE + "[2]"),
    ("a lag past the 12-month lag", _extra(point_id=28, lag=13, pols_lapse_init=0.0),
     LAG_RANGE + "[62]"),
    ("a lag of a point not yet in force", _extra(point_id=32, lag=1, pols_lapse_init=0.0),
     LAG_RANGE + "[62]"),
    ("a lag of a twin issued at the valuation date",
     _extra(point_id=10, lag=1, pols_lapse_init=0.0), LAG_RANGE + "[62]"),
    ("a pipeline without the 부활", _extra(point_id=11, lag=1, pols_lapse_init=0.0),
     NO_MODULE + "[62]"),
    ("negative lives", _cell(4, "pols_lapse_init", -0.01), LIVES + "[6]"),
    ("lives one float below 0", _cell(4, "pols_lapse_init", math.nextafter(0.0, -1.0)),
     LIVES + "[6]"),
    ("blank lives", _cell(9, "pols_lapse_init", float("nan")), LIVES + "[11]"),
    ("infinite lives", _cell(3, "pols_lapse_init", float("inf")), LIVES + "[5]"),
    ("text lives", _cell(40, "pols_lapse_init", "many"), LIVES + "[42]"),
    # Data's rules are held in their order: a lag of 0 on a point the table lacks is named
    # by the point (rule 3), a lag twice past 12 by the repeat (rule 4), a lag of 0 with
    # negative lives and a lag of 13 on a point without the 부활 by the lag (rule 5), and
    # negative lives on a point without the 부활 by the module (rule 6).
    ("a lag of 0 on a point the table lacks (rules 3, 5)",
     _extra(point_id=99, lag=0, pols_lapse_init=0.0),
     f"{PIPE}: point_id [99] on line [62] is no point of {TABLE}"),
    ("a lag twice past 12 (rules 4, 5)",
     _then(_extra(point_id=28, lag=13, pols_lapse_init=0.0),
           _extra(point_id=28, lag=13, pols_lapse_init=0.0)),
     f"{PIPE}: each point_id and lag must have one row; point_id 28 lag 13 is on line "
     f"[62, 63]"),
    ("a lag of 0 with negative lives (rules 5, 7)",
     _then(_cell(0, "lag", 0), _cell(0, "pols_lapse_init", -1.0)), LAG_RANGE + "[2]"),
    ("a lag of 13 on a point without the 부활 (rules 5, 6)",
     _extra(point_id=11, lag=13, pols_lapse_init=0.0), LAG_RANGE + "[62]"),
    ("negative lives without the 부활 (rules 6, 7)",
     _extra(point_id=11, lag=1, pols_lapse_init=-1.0), NO_MODULE + "[62]"),
]


@pytest.mark.parametrize("case, edit, message", MALFORMED_PIPE,
                         ids=[c[0] for c in MALFORMED_PIPE])
def test_a_malformed_pipeline_is_refused_naming_its_line(tmp_path, case, edit, message):
    """``Data.reinstate_pipeline()`` refuses the companion, naming the fault and its lines,
    and so does a projection of a point in force, which asks it first (D6, D8, T5)."""
    model = _read_edited(tmp_path, lambda t: t, edit)
    try:
        _refused(model.Data.reinstate_pipeline, message)
        _refused(_row(model, "derived", 10, 179).result_cf, message)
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
    future = _label(_committed(), "future", 10, -13)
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
                          timeout=600)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point whose cover has ended has no frame, and ``proj_len()`` refuses it by name.

    The anchor cell in its last covered month is moved on to ``duration_mth`` 912, the
    month its cover ends, the terminal age's year run out.  That is a rule of the product,
    not of the table: it needs the frame the point's own columns and the mortality table
    give, read where the frame is defined, so the table reads, and the point is refused on
    its first projection, rather than projecting nothing.  A loop over the block would meet
    the point only when it reached it, after projecting the points before it, so
    ``run_sec.py --block``, run beside the table, asks every point for its frame first: it
    fails naming the point, and prints nothing but its header before.
    """
    moved = _label(_committed(), "derived", 1, 911)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 912))
    message = (f"point_id {moved}: duration_mth 912 is at or past the end of cover, policy "
               f"month 912")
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
# WholeLife_KR_S does, so each reads.  product-spec.md writes issue ages from 15 to 65 and
# cover from 10,000,000 to 1,000,000,000 won, and the compiled caches will be sized from
# them and from the terminal age, 115; each bound is refused just outside it here, and
# accepted at it in the edges test.  And each bound, moved past a committed twin, refuses
# it, which at the shipped bound projects its frame: the Reference is what refuses it.
# Point 1 is the anchor cell, issued at 40; point 5 the 전기납 point issued at 65 at the
# floor of cover; point 6 the loan point; point 10 the 감액 point at the largest cover.  A
# premium term, a loan or a 감액 that the cover does not reach is held on a point issued
# past the contract's ages, the age bound raised to reach it.  A payment term or a unit of
# cover off the menus is Data's, in MALFORMED.  And a balance carried from a draw that
# lent nothing, which no cap and no history of the loan rate could have carried, on
# _LENT_NOTHING.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _cover_bounds(point, cover, low, high):
    return (f"point_id {point}: the sum assured, {cover}, is outside sum_assured_min to "
            f"sum_assured_max, {low} to {high}")


def _omega(point, bound):
    return (f"point_id {point}: mort_table.csv's terminal age for the point's sex, 115, is "
            f"past omega_age_max, {bound}")


def _lent_nothing(point, balance, draw):
    return (f"point_id {point}: loan_pp_init, {balance}, is carried from the draw at "
            f"policy month-end {draw}, which lent nothing, the payable value there "
            f"being 0")


# The anchor cell in force at 15 months, its loan drawn in full at year 2, off month-end
# 12, where the 해약공제 still exceeds the account by about 561,490 won, so that the payable
# value is 0 at every account the prospective check's tolerance, 120 won, allows: S's
# cv_pp(12) is 0.0, and S draws 0.0 and carries 0.0 for life (M4's review, finding 2).
_LENT_NOTHING = _label(_committed(), "derived", 1, 15)
_LOAN_AT_YEAR_2 = _then(_set("loan_util", [_LENT_NOTHING], 1.0),
                        _set("loan_year", [_LENT_NOTHING], 2))


NOT_ISSUED = [
    ("an issue age of 14", _set("issue_age", [1], 14), {}, 1, _age_bounds(1, 14, 15, 65),
     None),
    ("an issue age of 66", _set("issue_age", [5], 66), {}, 5, _age_bounds(5, 66, 15, 65),
     None),
    ("an issue age below a bound raised to 41", None, {"issue_age_min": 41}, 1,
     _age_bounds(1, 40, 41, 65), 912),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 5,
     _age_bounds(5, 65, 15, 64), 612),
    ("a sum assured of 9,000,000", _set("sum_assured", [5], 9000000), {}, 5,
     _cover_bounds(5, 9000000.0, 10000000.0, 1000000000.0), None),
    ("a sum assured of 1,001,000,000", _set("sum_assured", [10], 1001000000), {}, 10,
     _cover_bounds(10, 1001000000.0, 10000000.0, 1000000000.0), None),
    ("a sum assured below a bound raised to 20,000,000", None,
     {"sum_assured_min": 20000000.0}, 5,
     _cover_bounds(5, 10000000.0, 20000000.0, 1000000000.0), 612),
    ("a sum assured above a bound lowered to 900,000,000", None,
     {"sum_assured_max": 900000000.0}, 10,
     _cover_bounds(10, 1000000000.0, 10000000.0, 900000000.0), 792),
    # Each cover bound moved one float past a twin's cover, which refuses it (M3's review,
    # finding 6): the floor of cover on point 5, the largest cover on point 10.
    ("a sum assured one float below a bound raised past it", None,
     {"sum_assured_min": math.nextafter(1e7, math.inf)}, 5,
     _cover_bounds(5, 10000000.0, math.nextafter(1e7, math.inf), 1000000000.0), 612),
    ("a sum assured one float above a bound lowered past it", None,
     {"sum_assured_max": math.nextafter(1e9, 0.0)}, 10,
     _cover_bounds(10, 1000000000.0, 10000000.0, math.nextafter(1e9, 0.0)), 792),
    ("a terminal age past a bound lowered to 114", None, {"omega_age_max": 114}, 1,
     _omega(1, 114), 912),
    # Each age bound written as a float too, which a message prints as an int either way:
    # a refusal printing a bound as set would print 41.0 here, and 41 above.  And each
    # cover bound written as an int, which a message prints as the float a compiled model
    # holds.
    ("an issue age below a bound raised to 41, written as a float", None,
     {"issue_age_min": 41.0}, 1, _age_bounds(1, 40, 41, 65), 912),
    ("an issue age above a bound lowered to 64, written as a float", None,
     {"issue_age_max": 64.0}, 5, _age_bounds(5, 65, 15, 64), 612),
    ("a terminal age past a bound lowered to 114, written as a float", None,
     {"omega_age_max": 114.0}, 1, _omega(1, 114), 912),
    ("a sum assured below a bound raised to 20,000,000, written as an int", None,
     {"sum_assured_min": 20000000}, 5,
     _cover_bounds(5, 10000000.0, 20000000.0, 1000000000.0), 612),
    ("a sum assured above a bound lowered to 900,000,000, written as an int", None,
     {"sum_assured_max": 900000000}, 10,
     _cover_bounds(10, 1000000000.0, 10000000.0, 900000000.0), 792),
    # WholeLife_KR_S charges a premium term past cover for life, never reaching its cliff,
    # and projects a loan or a 감액 past cover as none.
    ("a premium term past cover", _then(_set("issue_age", [1], 90),
                                        _set("prem_term", [1], 30)),
     {"issue_age_max": 100}, 1,
     "point_id 1: the premium term, 30 years, does not end before cover does, at policy "
     "month 312", None),
    ("a loan drawn past cover", _then(_set("issue_age", [6], 107),
                                      _set("prem_term", [6], 5)),
     {"issue_age_max": 110}, 6,
     "point_id 6: the loan is drawn at policy month 108, past cover, which ends at policy "
     "month 108", None),
    ("a 감액 past cover", _set("issue_age", [10], 102), {"issue_age_max": 110}, 10,
     "point_id 10: the 감액 falls at policy month-end 180, past cover, which ends at policy "
     "month 168", None),
    # A balance carried from a draw that lent nothing (_LENT_NOTHING): ₩1,000,000 and the
    # float above a won, each refused, a won itself projecting (the test of a balance's
    # edges; M4's review, finding 2, after M5's, finding 1).
    ("a balance from a draw that lent nothing",
     _then(_LOAN_AT_YEAR_2, _set("loan_pp_init", [_LENT_NOTHING], 1000000.0)), {},
     _LENT_NOTHING, _lent_nothing(_LENT_NOTHING, "1000000.00", 12), None),
    ("a balance one float above a won from a draw that lent nothing",
     _then(_LOAN_AT_YEAR_2,
           _set("loan_pp_init", [_LENT_NOTHING], math.nextafter(1.0, 2.0))), {},
     _LENT_NOTHING, _lent_nothing(_LENT_NOTHING, "1.00", 12), None),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.2).

    ``WholeLife_KR_S`` enforces none of the product's bounds: issue age 14 raises
    ``KeyError`` at its first rate, and a sum assured of 0 projects, every check True
    (KRLIB-SEC-PLAN.md §6.2, *S's own defects met*).  The contract does not write them, and
    the compiled model's caches will be sized from the contract: a cover of at most 101
    years from issue age 15 to the terminal age, 115, and the horizon.  So the frame
    refuses such a point, naming it, as it refuses a point past its cover, and every report
    with it (:data:`NOT_ISSUED`): each value just past a bound, and each bound moved past a
    committed twin, which projects at the shipped bound, on a model read afresh.  A bound
    off by one, or a refusal lost, lets a point through.  The table reads either way.  Each
    message is asserted whole, so that a bound printed as set, ``41.0`` where the message
    ends ``41``, fails, as a substring would not (JPLIB-SEC-PLAN.md §4).  Every Reference is
    set on a model just read, before its projection computes anything (K7).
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


def test_an_account_off_the_point_s_basis_is_refused_by_proj_len(sec_model, tmp_path):
    """A 금리확정형 point's account must be the one its basis gives (KRLIB-SEC-PLAN.md §6.2,
    *Decided* 1).

    On a 금리확정형 point the account accrues at the point's 예정이율, so at every
    month-end it is the prospective value on the point's basis, whatever its history, which
    ``check_pol_val_prosp`` holds at every month-end of the frame.  An account carried from
    another basis or another edition of the table would fail that check from the first
    month-end, with no word of why, so ``proj_len()`` refuses it by name: the anchor cell's
    account at 84 written a hundredth higher is refused, naming the point, the account, the
    prospective value and the tolerance, ``12 val_tol max(SA, 1)``, and so is the account
    of the point issued at the valuation date's 예정이율 read at 3.5%, a contract of
    another vintage carried as this one, where its account is its own.  A 금리연동형
    account is history, which no prospective value gives, and is read as carried: the
    금리연동형 point's written a hundredth higher projects, its checks closing.  And the
    tolerance is held at its edge: the largest account the frame accepts, one at
    ``want + tol``, projects, and the float above it is refused, each as the file gives it
    back (M3's review, finding 6).
    """
    row = _label(_committed(), "derived", 1, 84)
    p = _point(sec_model, row)
    want, tol = p.prosp_val_pp(84), 12.0 * p.val_tol * max(p.sum_assured(), 1.0)
    linked = _label(_committed(), "derived", 9, 240)
    edits = _then(_set("pol_val_init", [row], 1.01 * p.pol_val_init()),
                  _set("pol_val_init", [linked],
                       1.01 * _point(sec_model, linked).pol_val_init()))
    model = _read_edited(tmp_path / "held", edits)
    try:
        # Each account as the copy's file gives it back, which the message prints.
        held, raised = model.Data.model_point_table().loc[[row, linked], "pol_val_init"]
        assert held == pytest.approx(1.01 * p.pol_val_init(), rel=1e-15)
        _refused_exactly(_point(model, row).result_cf,
                         f"point_id {row}: pol_val_init, {held}, is not the account the "
                         f"point's basis gives at month-end 84, {want}, to {tol}, "
                         f"12 val_tol max(sum_assured, 1)")
        q = _point(model, linked)
        assert q.pol_val_base_pp(240) == raised
        assert all(q.cells[check]() is True for check in CHECK_CELLS)
        del q
    finally:
        _release_all(model)
        model.close()
    inside = want + tol
    while not abs(inside - want) <= tol:
        inside = math.nextafter(inside, -math.inf)
    while abs(math.nextafter(inside, math.inf) - want) <= tol:
        inside = math.nextafter(inside, math.inf)
    outside = math.nextafter(inside, math.inf)
    for value, accepted in ((inside, True), (outside, False)):
        model = _read_edited(tmp_path / f"edge_{accepted}",
                             _set("pol_val_init", [row], value))
        try:
            assert model.Data.model_point_table().at[row, "pol_val_init"] == value
            q = _point(model, row)
            if accepted:
                assert q.proj_len() == 912 - 84
            else:
                _refused_exactly(q.result_cf,
                                 f"point_id {row}: pol_val_init, {value}, is not the "
                                 f"account the point's basis gives at month-end 84, "
                                 f"{want}, to {tol}, 12 val_tol max(sum_assured, 1)")
            del q
        finally:
            _release_all(model)
            model.close()
    vintage = _set("prem_int_rate", [row], 0.035)
    model = _read_edited(tmp_path / "vintage", vintage)
    try:
        q = _point(model, row)
        _refused(q.result_cf, f"point_id {row}: pol_val_init, {p.pol_val_init()}, is not "
                              f"the account the point's basis gives at month-end 84")
        del q
    finally:
        _release_all(model)
        model.close()


def test_a_linked_account_declared_at_its_valuation_rate_closes_its_checks(sec_model,
                                                                         tmp_path):
    """A 금리연동형 point declared, or floored, at its 예정이율 closes every check (M3's
    review, finding 2).

    The linked account is history, accrued at the rates declared before the valuation
    date, which no prospective value gives, so ``check_pol_val_prosp_resid`` is 0 on every
    금리연동형 point.  ``WholeLife_KR_S`` tests the rate instead, ``acc_int_rate() !=
    prem_int_rate``, and on a point declared at its 예정이율 computes the identity, which
    there holds, S accruing the account from issue at that one rate.  The 금리연동형 point
    valued at 240, its account carried from 2.75%, is read declared at its 예정이율, and
    declared below it under a 최저보증이율 at it, an ordinary state: on each the account
    accrues at the 예정이율 from the valuation date, its retrospective and prospective
    values stand apart by more than the prospective check's tolerance, the residual is 0 at
    every month-end, and every check is True.  On a 금리확정형 point the residual is the
    identity's, the account less its prospective value at each month-end of the check's
    range, a rounding about zero that is not 0 everywhere, which a vacuous check's is.
    """
    row = _label(_committed(), "derived", 9, 240)
    rate = float(_committed().at[row, "prem_int_rate"])
    cases = (("declared", _set("decl_rate", [row], rate)),
             ("floored", _then(_set("decl_rate", [row], rate - 0.005),
                               _set("min_guar_rate", [row], rate))))
    for case, edit in cases:
        model = _read_edited(tmp_path / case, edit)
        try:
            q = _point(model, row)
            assert q.int_basis() == "linked", case
            assert q.acc_int_rate() == q.prem_int_rate() == rate, case
            tol = 12.0 * q.val_tol * max(q.sum_assured(), 1.0)
            assert abs(q.pol_val_base_pp(240) - q.prosp_val_pp(240)) > tol, case
            assert all(q.check_pol_val_prosp_resid(d) == 0.0
                       for d in range(q.d_base(), q.end_mth())), case
            assert all(q.cells[check]() is True for check in CHECK_CELLS), case
            del q
        finally:
            _release_all(model)
            model.close()
    fixed = _point(sec_model, _label(_committed(), "derived", 1, 84))
    months = range(max(1, fixed.d_base()), fixed.end_mth())
    residuals = [fixed.check_pol_val_prosp_resid(d) for d in months]
    assert residuals == [fixed.pol_val_base_pp(d) - fixed.prosp_val_pp(d) for d in months]
    assert any(r != 0.0 for r in residuals)


def _drop_lag(point, lag):
    """An edit of the pipeline that drops ``point``'s row at ``lag``."""
    return _lines(lambda t: t[~((t["point_id"] == point) & (t["lag"] == lag))])


def _short(point, held, last, lags):
    """What ``proj_len()`` says of a point whose pipeline holds ``held`` lags, its last
    ``last``, where it must hold ``lags``."""
    return (f"point_id {point}: {PIPE} holds {held} lags, its last {last}, where this "
            f"point holds {lags}: one for each of its last min(12, duration_mth) policy "
            f"months on a reinstatement point in force, and none on any other")


# What proj_len() refuses of a point's pipeline, as (case, the table's edit, the
# pipeline's edit, the point, the message).  The committed 감액 points in force each hold 12
# lags, the 12-month lag of WholeLife_KR_S, in force 12 months or more.  A point's lags are
# a rule of the product, since a point switched to the 부활 must hold them: so a table
# whose point turns the module on refuses a pipeline Data accepts.  The count and the last
# lag are each checked: a pipeline with no row is refused by its count, and one missing a
# lag between by its count, its last lag being right.
SHORT_PIPE = [
    ("a point in force with no pipeline", None,
     _lines(lambda t: t[t["point_id"] != 29]), 29, _short(29, 0, 0, 12)),
    ("a pipeline with a gap, lags 1 to 2 and 4 to 12", None, _drop_lag(29, 3), 29,
     _short(29, 11, 12, 12)),
    ("a pipeline missing its last lag", None, _drop_lag(30, 12), 30,
     _short(30, 11, 11, 12)),
    ("a point switched to the 부활 without its pipeline",
     _set("reinstate_rate", [11], 0.2), None, 11, _short(11, 0, 0, 12)),
]


@pytest.mark.parametrize("case, edit, pipe_edit, point, message", SHORT_PIPE,
                         ids=[c[0] for c in SHORT_PIPE])
def test_a_pipeline_the_frame_does_not_read_whole_is_refused_by_proj_len(
        tmp_path, case, edit, pipe_edit, point, message):
    """``proj_len()`` refuses a point in force whose pipeline is not exactly its lags
    (§6.2).

    A reinstatement point in force reads its pipeline at every lag from 1 to ``min(12,
    duration_mth)`` in the frame's first twelve months, and a sparse companion would read
    as a ``KeyError`` there, naming nothing.  So the frame refuses it first, naming the
    point, the lags held and the last held, and so does every report and the pipeline's
    accessor, which asks the frame first (:data:`SHORT_PIPE`), each message whole.
    ``Data`` reads the companion either way.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), pipe_edit)
    try:
        model.Data.reinstate_pipeline()
        p = _point(model, point)
        _refused_exactly(p.result_cf, message)
        _refused_exactly(lambda: p.pols_lapse_init(1), message)
    finally:
        _release_all(model)
        model.close()


# proj_len()'s refusals are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the
# review of M11*; M3's review, finding 7): each row breaks two stretches of its list either
# side of a boundary, and is named by the first, as (case, the table's edit, the
# pipeline's edit, the References set, the point, the message).  The stretches, in order:
# the References not finite; the contract's bounds; the terminal age; past cover; the
# References' domains; a premium term, a loan or a 감액 past cover; the loan's limit on the
# points that read it; a balance from a draw that lent nothing (M4's review, finding 2);
# the bonus's spike on the points that read it; the pipeline; and the account's basis.
# Row 15 is the anchor cell in its last covered month, 21 the loan point at 871, 29 the
# 감액 and 부활 point at 179, which takes the loan at year 20 here, past the 감액's
# anniversary, and 11 the anchor at 15 months, its loan drawn at year 2 off a payable
# value of 0 (_LENT_NOTHING); each takes S point 8's bonus rate where its row must read
# the spike.
_PAST_COVER = _label(_committed(), "derived", 1, 911)
_LOAN_PAST_COVER = _label(_committed(), "derived", 6, 871)
_PIPELINE = _label(_committed(), "derived", 10, 179)
_LOAN_ON = _then(_set("loan_util", [_PIPELINE], 1.0), _set("loan_year", [_PIPELINE], 20))
REFUSAL_ORDER = [
    ("an issue age of 66 under issue_age_max at minus infinity",
     _set("issue_age", [5], 66), None, {"issue_age_max": -math.inf}, 5,
     "point_id 5: issue_age_max must be a finite number, not -inf"),
    ("an issue age of 66 under a terminal age bound of 114",
     _set("issue_age", [5], 66), None, {"omega_age_max": 114}, 5,
     _age_bounds(5, 66, 15, 65)),
    ("a point past cover under a terminal age bound of 114",
     _set("duration_mth", [_PAST_COVER], 912), None, {"omega_age_max": 114}, _PAST_COVER,
     _omega(_PAST_COVER, 114)),
    ("a point past cover under a 해약공제기간 of no years",
     _set("duration_mth", [_PAST_COVER], 912), None, {"surr_chg_max_years": 0},
     _PAST_COVER, f"point_id {_PAST_COVER}: duration_mth 912 is at or past the end of "
                  f"cover, policy month 912"),
    ("a premium term past cover under a negative loading",
     _then(_set("issue_age", [1], 90), _set("prem_term", [1], 30)), None,
     {"issue_age_max": 100, "prem_loading": -1.0}, 1,
     "point_id 1: prem_loading must be a number, 0 or more, not -1.0"),
    ("a loan drawn past cover under a loan limit of 1.5",
     _then(_set("issue_age", [6], 107), _set("prem_term", [6], 5)), None,
     {"issue_age_max": 110, "loan_limit": 1.5}, 6,
     "point_id 6: the loan is drawn at policy month 108, past cover, which ends at policy "
     "month 108"),
    ("the loan point past cover under a loan limit of 1.5",
     _set("duration_mth", [_LOAN_PAST_COVER], 912), None, {"loan_limit": 1.5},
     _LOAN_PAST_COVER, f"point_id {_LOAN_PAST_COVER}: duration_mth 912 is at or past the "
                       f"end of cover, policy month 912"),
    ("a loan limit of 1.5 on a 부활 point whose pipeline is short", _LOAN_ON,
     _drop_lag(_PIPELINE, 3), {"loan_limit": 1.5}, _PIPELINE,
     f"point_id {_PIPELINE}: loan_limit must be a number from 0 to 1, not 1.5"),
    ("a loan limit of 1.5 on a balance from a draw that lent nothing",
     _then(_LOAN_AT_YEAR_2, _set("loan_pp_init", [_LENT_NOTHING], 1000000.0)), None,
     {"loan_limit": 1.5}, _LENT_NOTHING,
     f"point_id {_LENT_NOTHING}: loan_limit must be a number from 0 to 1, not 1.5"),
    ("a balance from a draw that lent nothing on a bonus point under a spike of 1.5",
     _then(_LOAN_AT_YEAR_2, _set("loan_pp_init", [_LENT_NOTHING], 1000000.0),
           _set("bonus_rate", [_LENT_NOTHING], 0.138)), None, {"lapse_bonus_spike": 1.5},
     _LENT_NOTHING, _lent_nothing(_LENT_NOTHING, "1000000.00", 12)),
    ("a spike of 1.5 on a 부활 bonus point whose pipeline is short",
     _set("bonus_rate", [_PIPELINE], 0.138), _drop_lag(_PIPELINE, 3),
     {"lapse_bonus_spike": 1.5}, _PIPELINE,
     f"point_id {_PIPELINE}: lapse_bonus_spike must be a number from 0 to 1, not 1.5"),
    ("a fixed point off its basis whose pipeline is short",
     lambda t: _set("pol_val_init", [_PIPELINE],
                    1.01 * t.at[_PIPELINE, "pol_val_init"])(t),
     _drop_lag(_PIPELINE, 3), {}, _PIPELINE, _short(_PIPELINE, 11, 12, 12)),
]


@pytest.mark.parametrize("case, edit, pipe_edit, refs, point, message", REFUSAL_ORDER,
                         ids=[c[0] for c in REFUSAL_ORDER])
def test_the_frame_refuses_in_its_order(tmp_path, case, edit, pipe_edit, refs, point,
                                        message):
    """``proj_len()`` refuses each point by the first of its stretches the point breaks
    (:data:`REFUSAL_ORDER`; JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).

    Its docstring lists the refusals in their order, and each row here breaks two either
    side of a boundary between them, on a model read afresh with the References set before
    anything is computed: the message, asserted whole, is the earlier's.  A refusal moved
    past the next is named by the next, and fails.  ``Data`` reads each table.
    """
    model = _read_edited(tmp_path, edit, pipe_edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


def test_a_lag_the_pipeline_does_not_hold_is_refused_naming_its_point(sec_model):
    """``pols_lapse_init`` refuses a lag outside its point's pipeline by name.

    A point's pipeline holds lags 1 to its last, which ``proj_len()`` holds whole, and no
    formula reads another; asked for lag 0, or one past the last, the cell names the point
    and the lag, where a ``.loc`` would raise pandas' ``KeyError``, naming neither.
    """
    p = _row(sec_model, "derived", 10, 179)
    assert p.pols_lapse_init(12) > 0.0
    for lag in (0, 13):
        _refused_exactly(lambda: p.pols_lapse_init(lag),
                         f"point_id {p.point_id()}: {PIPE} holds no lag {lag}")


# Each Reference with a domain of its own, at the edges of it, as (case, the Reference,
# its value, the points that read it, what the model does, and the refusal after the
# point's label, or None): "accepted", every such point projected and the twin of the S
# point that reads it S's in every report; "refused", proj_len() refusing the Reference on
# every such point, the message whole.  The 표준해약공제액's years are whole numbers, 1 or
# more, an annuity of a fraction of a year or a run-off over none dividing by 0; an amount
# or a rate of one is 0 or more, and the first-year commission's share of the acquisition
# cost from 0 to 1; the loan's limit, a share of the value, and the bonus-date spike, a rate
# added to the year's, from 0 to 1, each on the points that read it.  Each a domain chosen
# (KRLIB-SEC-PLAN.md §6.2, *Decided* 5).  A value written as an int, which a compiled
# model will hold as a float, is refused in the same words.  NaN and the infinities are
# refused on every point, whether it reads the Reference or not (NONFINITE_DOMAINS).  The
# readers: "loan" and "bonus" the points with that module; "all" every point.
def _domain(ref, readers, values, edge):
    """The cases of ``ref``: each of ``values`` as (case, value, outcome), refused with
    ``edge``'s words, "a number, 0 or more" or the like."""
    return [(f"{ref} at {case}", ref, value, readers, outcome,
             None if outcome == "accepted" else f"{ref} must be {edge}, not {float(value)}")
            for case, value, outcome in values]


_TINY_BELOW_0 = ("the float below 0", math.nextafter(0.0, -1.0), "refused")
_AT_0 = ("0", 0.0, "accepted")
_SHARES = (_AT_0, ("1", 1.0, "accepted"), _TINY_BELOW_0,
           ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
           ("the int 2", 2, "refused"))
_YEARS = (("1", 1.0, "accepted"), ("the int 20", 20, "accepted"),
          ("0", 0.0, "refused"), ("19.5", 19.5, "refused"),
          ("the float below 1", math.nextafter(1.0, 0.0), "refused"))
_AMOUNTS = (_AT_0, _TINY_BELOW_0, ("the int -1", -1, "refused"))
_COEFFICIENT = (_AT_0, ("the int 20", 20, "accepted"), ("20.5", 20.5, "refused"),
                _TINY_BELOW_0, ("the int -1", -1, "refused"))

REFERENCE_DOMAINS = [
    *_domain("surr_chg_prem_years", "all", _YEARS, "a whole number of years, 1 or more"),
    *_domain("surr_chg_max_years", "all", _YEARS[:1] + _YEARS[2:],
             "a whole number of years, 1 or more"),
    *[case for ref in ("prem_loading", "surr_chg_prem_rate", "surr_chg_sa_rate",
                       "acq_cost_ratio", "acq_cost_tolerance", "comm_cap_rate")
      for case in _domain(ref, "all", _AMOUNTS, "a number, 0 or more")],
    # The 해약공제계수, shipped as the int 20, which a compiled model holds as an int, cutting
    # 20.5 to 20 as it is set: refused unless whole (JPLIB-SEC-PLAN.md §4, *Decided at the
    # review of M12*; M3's review, finding 4).
    *_domain("surr_chg_coef", "all", _COEFFICIENT, "a whole number, 0 or more"),
    *_domain("comm_init_share", "all", _SHARES, "a number from 0 to 1"),
    *_domain("loan_limit", "loan", _SHARES, "a number from 0 to 1"),
    *_domain("lapse_bonus_spike", "bonus", _SHARES, "a number from 0 to 1"),
]

# The S point whose twin each reader's value is compared on.
DOMAIN_TWIN = {"all": 1, "loan": 6, "bonus": 8}

# The default run asks each Reference refused at every value, each a refusal of the frame's
# first cells, about 0.9 s a case; the full grid asks it at every value, the edges accepted
# among them, each reading both models and comparing the twin with S under the edge, about
# 2 s a case.  The accepted edges ran by default until the C step, which moved them to the
# full grid, the default run standing past KR6's five minutes (KRLIB-SEC-PLAN.md §6.2,
# Record — M3, *Review and rework*, *Decided*: the costed cut, the first taken).
DOMAINS_CORE = frozenset(
    case for case, ref, value, readers, outcome, message in REFERENCE_DOMAINS
    if outcome == "refused")


def _readers(table, readers):
    """The labels of ``table``'s points that read a Reference of ``readers``
    (:data:`REFERENCE_DOMAINS`)."""
    if readers == "all":
        return list(table.index)
    if readers == "loan":
        return [label for label in table.index
                if table.at[label, "loan_util"] > 0 and table.at[label, "loan_year"] > 0]
    return [label for label in table.index if table.at[label, "bonus_rate"] > 0]


@pytest.mark.parametrize(
    "case, ref, value, readers, outcome, message",
    [pytest.param(*c, id=c[0], marks=() if c[0] in DOMAINS_CORE else FULL_ONLY)
     for c in REFERENCE_DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, readers, outcome,
                                                   message):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.2, T5).

    ``WholeLife_KR_S`` reads each as given: a 해약공제기간 of no years divides by 0, one of
    a fraction of a year runs the 표준해약공제액's annuity over a fraction, a negative
    loading or 표준해약공제액 rate turns the cap on the surrender charge and the acquisition
    cost below nothing, a share of the acquisition cost past 1 pays more commission than
    the cost, a loan limit past 1 lends more than the value, and a spike past 1 lapses more
    than the lives (KRLIB-SEC-PLAN.md §6.2, *S's own defects met*).  This model keeps S's
    formulas, and its frame refuses such a value on every point that reads it, naming the
    point and the Reference, the message whole; the float next outside an edge is refused,
    and so is a value written as an int, which the message prints as the float a compiled
    model holds (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*); NaN and the
    infinities are refused on every point (:data:`NONFINITE_DOMAINS`).  Inside it the frame
    refuses no such point, and the twin of S's point is S's in every report, to 1e-9
    relative.  A point that does not read the Reference takes whatever finite number it
    is.  The value is set in both models as each is read, before either computes anything,
    the form that runs compiled unchanged (K7).  By default each Reference is asked at
    every value refused, and with the full grid at every value, each edge accepted among
    them (:data:`DOMAINS_CORE`).
    """
    sec = mx.read_model(model_path(SEC), name=_name("domains"))
    s = mx.read_model(model_path(TWIN), name=_name("domains_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        reads = _readers(table, readers)
        others = [label for label in table.index if label not in reads]
        assert reads and (others or readers == "all")
        if outcome == "refused":
            for label in reads:
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: {message}")
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, DOMAIN_TWIN[readers])
            twin = _point(sec, _label(table, "twin", DOMAIN_TWIN[readers], 0))
            for report in ("result_cf", "result_val"):
                assert frame_mismatches(s_proj.cells[report](), twin.cells[report](),
                                        atol=0.0) == [], (case, report)
            del s_proj, twin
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
# passing every check and at NaN or minus infinity failing each; and every Reference of
# REFERENCE_DOMAINS not finite, on every point, its range refused on the points that read
# it.  Data's horizon not finite is Data's, in the horizon's own test.
_BOUNDS = ("issue_age_min", "issue_age_max", "omega_age_max")
_COVER_BOUNDS = ("sum_assured_min", "sum_assured_max")
_FINITE = ("roll_fwd_tol", "val_tol", "prem_loading", "surr_chg_prem_rate", "surr_chg_coef",
           "surr_chg_sa_rate", "surr_chg_prem_years", "surr_chg_max_years",
           "acq_cost_ratio", "acq_cost_tolerance", "comm_init_share", "comm_cap_rate",
           "loan_limit", "lapse_bonus_spike")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_COVER_BOUNDS, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip(_BOUNDS, (15.5, 64.5, 114.5))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing, each tolerance
# at infinity, the value at which it would be vacuous, and the rest at NaN, which only the
# points reading them would otherwise refuse.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity", "omega_age_max at minus infinity",
    "sum_assured_min at NaN", "sum_assured_max at infinity", "roll_fwd_tol at infinity",
    "val_tol at infinity", *[f"{ref} at NaN" for ref in _FINITE[2:]],
    "issue_age_min at 15.5"})


def _extract():
    """The committed table and pipeline as an administration extract would hold them:
    without the generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    relabel = dict(zip(extract.index, EXTRACT_LABELS))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    pipe = _committed_pipe()
    pipe["point_id"] = pipe["point_id"].map(relabel)
    return extract, pipe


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
    without a loan the loan's limit, those without the bonus its spike.  Under a tolerance
    each of the nine checks of every point is refused with the same message, each reading
    ``proj_len()`` first, so that no check answers on a point whose reports are refused.
    By default each Reference at one value (:data:`NONFINITE_CORE`), and every value with
    the full grid.
    """
    extract, pipe = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, extract, pipe), name=_name("nonfinite"))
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
# the infinities of the expense inflation, the three expenses and the renewal commission
# rate (JPLIB-SEC-PLAN.md §4).  Each fails a check on every committed point it reaches, and
# changes no number on the rest: the inflation on point 15, whose frame ends within a
# year, raising 1 + i to the power 0; and the renewal commission on the points past their
# premium term at the valuation date, on which no renewal commission falls.  Each expense
# reaches every point, a NaN or an infinity times a count, a premium or a death count of 0
# being NaN.  No cap, floor or switch reads any of them as another value.  The default run
# asks each Reference at NaN, and the full grid at both infinities too (KR6).
_PAST_PREMIUM_TERM = (14, 15, 17, 20, 21, 23, 25, 26, 29, 30, 31)
HELD_NONFINITE = [
    *[(f"{ref} at {name}", ref, value,
       {"inflation_rate": (15,), "comm_renewal_rate": _PAST_PREMIUM_TERM}.get(ref, ()))
      for ref in ("inflation_rate", "expense_maint_pp", "expense_maint_prem_rate",
                  "expense_claim_pp", "comm_renewal_rate")
      for name, value in _VALUES],
]

# The default run asks each Reference at NaN but the renewal commission rate, which leaves
# eleven committed points' frames to be compared whole, and the full grid every value
# (KR6).
HELD_CORE = frozenset(case for case, ref, _, _ in HELD_NONFINITE
                      if case.endswith(" NaN") and ref != "comm_renewal_rate")

# The checks in the order the held test asks them, the cash flow statement's first, which
# every value above reaches, so that a point stops at its first failing month.
CHECKS_FIRST_CASH = ("check_net_cf", *(c for c in CHECK_CELLS if c != "check_net_cf"))


@pytest.fixture(scope="module")
def held_model():
    """WholeLife_KR_SEC read once for :data:`HELD_NONFINITE`, each case setting its
    Reference and restoring the shipped value after it, modelx clearing every value as each
    is set."""
    model = mx.read_model(model_path(SEC), name=_name("held"))
    try:
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*c, id=c[0], marks=() if c[0] in HELD_CORE else FULL_ONLY)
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
    and no other.  So a value read silently as a number on a point, by a floor that
    absorbs an infinity, a check made vacuous, or a refusal of it on some points alone
    fails here.  The shipped value is then restored.  The default run asks each Reference
    at NaN but the renewal commission rate (:data:`HELD_CORE`), and the full grid every
    value.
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
            _release(model, _key(model, label))
        assert left == list(unchanged), (case, left)
    finally:
        setattr(model.Projection, ref, shipped)
        _release_all(model)


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, here in the last month of cover, where it
    has no month left to take a 부활 into; ``84.0`` is a whole number of months, read back
    as the int the policy clock counts in; a policy issued 120 months after the valuation
    date, the shipped ``future_horizon_mth``, is the last one the table admits.  A lag of
    the pipeline holding no lives is read, and a waived strand of 0 on a waiver point: each
    range's edge, as one float past it is refused (:data:`MALFORMED`,
    :data:`MALFORMED_PIPE`; §4, *Settled by Medical's E step*).  A 세납 premium term,
    running from issue to age 65, is on the contract's menu, and projects.  And each bound
    of the contract at its edge projects: an issue age of 15 and of 65, a sum assured of
    10,000,000 and of 1,000,000,000.  The 감액 point with its loan drawn at year 17, the
    first year ``Data`` accepts after its 감액 at year 15, projects with every check True,
    the loan lent against the reduced value (M3's review, finding 1).  So does each member
    of the 납입기간's menu no committed point holds, a 15-year term and 세납 terms to 60 and
    to 70 off the year menu, 22 years at 38 and 25 at 45 (finding 5); and each range at
    the edge one float past which ``MALFORMED`` refuses (finding 6): a 감액 of the float
    below 1, a mortality factor of 0, and the basis and the declared rate at 0.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 911)
    future = _label(committed, "future", 10, -13)
    surrender = _label(committed, "derived", 1, 84)
    strand = _label(committed, "derived", 7, 120)
    pipeline = _label(committed, "derived", 10, 30)
    reduced = _label(committed, "derived", 10, 180)
    unmortal = _label(committed, "derived", 1, 240)
    # Each edge point with the frame it projects, every check True.
    edges = {4: 1032, 3: 936, 7: 852, 9: 852, reduced: 612, unmortal: 672}

    def edit(table):
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("pols_waived_init", [strand], 0.0)(table)
        table = _set("prem_term", [1], 25)(table)
        table = _then(_set("loan_util", [10], 1.0), _set("loan_year", [10], 17))(table)
        table = _set("prem_term", [4], 15)(table)
        table = _then(_set("issue_age", [3], 38), _set("prem_term", [3], 22))(table)
        table = _set("prem_term", [7], 25)(table)
        table = _set("reduce_frac", [reduced], math.nextafter(1.0, 0.0))(table)
        table = _set("mort_be_factor", [unmortal], 0.0)(table)
        for column in ("prem_int_rate", "min_guar_rate", "loan_spread", "decl_rate"):
            table = _set(column, [9], 0.0)(table)
        return _set("issue_age", [2], 15)(table)

    def pipe(t):
        at = (t["point_id"] == pipeline) & (t["lag"] == 5)
        t.loc[at, "pols_lapse_init"] = 0.0
        return t

    model = _read_edited(tmp_path, edit, _lines(pipe))
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, surrender)
        assert p.duration_mth(0) == 84 and type(p.duration_mth(0)) is int
        assert frame_mismatches(_point(sec_model, surrender).result_cf(), p.result_cf(),
                                rtol=0, atol=0) == []
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 912, 1.0)
        none = _point(model, pipeline)
        assert none.pols_lapse_init(5) == 0.0 and none.check_pols_roll_fwd()
        waived = _point(model, strand)
        assert waived.pols_waived(0) == 0.0 and waived.pols_waived(1) > 0.0
        to_age = _point(model, 1)
        assert (to_age.prem_term(), to_age.prem_period_mths()) == (25, 300)
        lent = _point(model, 10)
        assert len(lent.result_cf()) == 792
        assert all(lent.cells[check]() is True for check in CHECK_CELLS)
        assert lent.sa_factor(192) == 1.0 - lent.reduce_frac() == 0.5
        assert lent.loan_draw(192) == pytest.approx(0.8 * lent.cv_pp(192), rel=1e-12)
        assert lent.loan_pp(193) > 0.0
        for point, months in ((1, 912), (2, 1212), *edges.items()):
            q = _point(model, point)
            assert len(q.result_cf()) == months, point
            assert all(q.cells[check]() is True for check in CHECK_CELLS), point
        # Each edge as the file gives it back.
        assert (read.at[4, "prem_term"], read.at[3, "issue_age"] + read.at[3, "prem_term"],
                read.at[7, "issue_age"] + read.at[7, "prem_term"]) == (15, 60, 70)
        assert read.at[reduced, "reduce_frac"] == math.nextafter(1.0, 0.0)
        assert read.at[unmortal, "mort_be_factor"] == 0.0
        assert _point(model, 9).acc_int_rate() == 0.0
        # The shipped points at the other edges, issued at 65 at the floor of cover and at
        # the largest cover, unedited: the committed model's, swept already.
        for point, months in ((5, 612), (10, 792)):
            q = _point(sec_model, point)
            assert len(q.result_cf()) == months, point
            assert all(q.cells[check]() is True for check in CHECK_CELLS), point
        del p, late, none, waived, to_age, lent, q
    finally:
        _release_all(model)
        model.close()


# The anchor cell in force at 84 months, its loan drawn in full at year 3, off month-end 24,
# where the payable value is ₩1,015,152.82, S's cv_pp(24), half the account's excess over
# the 해약공제 on the point's 저해지 multiplier: a balance of ₩1,000,000 lies within what a
# cap of 1 lent against it, about ₩1,235,235 at 84 accrued at the point's loan rate (M4's
# review, finding 2).
_LENT_AT_24 = _label(_committed(), "derived", 1, 84)


def test_a_balance_carried_past_its_draw_is_read_at_the_edges_of_lending_nothing(tmp_path):
    """A balance carried past a draw projects where the draw may have lent, and a won where
    it lent nothing (M4's review, finding 2, after M5's, finding 1).

    ``proj_len()`` refuses a 금리확정형 point's balance above a won where the payable value
    at the draw's month-end is 0 at every account within ``check_pol_val_prosp``'s
    tolerance of the prospective value there (:data:`NOT_ISSUED`).  :data:`_LENT_NOTHING`
    carrying a won projects, 897 months, every check True; and :data:`_LENT_AT_24`,
    drawing at year 3 off a prospective payable value above 0, carries ₩1,000,000 and
    projects, 828 months, every check True.  The value is read at the tolerance's top:
    under a ``val_tol`` at which the tolerance passes, by a thousandth, the gap of about
    561,490 won between the 해약공제 and the account at :data:`_LENT_NOTHING`'s draw, its
    ₩1,000,000 projects, and under one at which the tolerance falls short of it by a
    thousandth, it is refused, so that a refusal read at the prospective value alone, or
    at another share of the tolerance, fails here.  The most a draw could have lent is held
    on no point, the loan rate of the months a balance ran being history and no ceiling on
    it sourced, and no 금리연동형 point's balance, its account at the draw being history:
    the 금리연동형 point at 240 drawing at year 2, where the prospective payable value is
    0, carries ₩1,000,000 and projects, 612 months, every check True.
    """
    linked = _label(_committed(), "derived", 9, 240)

    def edit(table):
        table = _then(_LOAN_AT_YEAR_2, _set("loan_pp_init", [_LENT_NOTHING], 1.0))(table)
        table = _then(_set("loan_util", [linked], 1.0), _set("loan_year", [linked], 2),
                      _set("loan_pp_init", [linked], 1000000.0))(table)
        return _then(_set("loan_util", [_LENT_AT_24], 1.0),
                     _set("loan_year", [_LENT_AT_24], 3),
                     _set("loan_pp_init", [_LENT_AT_24], 1000000.0))(table)

    def payable(proj, d):
        """The payable value at month-end ``d`` on the prospective account."""
        return proj.cv_mult(d) * max(proj.prosp_val_pp(d) * proj.sa_factor(d)
                                     - proj.surr_chg_pp(d), 0.0) + proj.bonus_pp(d)

    model = _read_edited(tmp_path / "edges", edit)
    try:
        for label, frame in ((_LENT_NOTHING, 897), (_LENT_AT_24, 828), (linked, 612)):
            p = _point(model, label)
            assert p.proj_len() == frame, label
            assert all(p.cells[check]() is True for check in CHECK_CELLS), label
            del p
        assert payable(_point(model, _LENT_AT_24), 24) > 0.0
        assert _point(model, linked).is_linked()
        assert payable(_point(model, linked), 12) == 0.0
        none = _point(model, _LENT_NOTHING)
        gap = none.surr_chg_pp(12) - none.prosp_val_pp(12) * none.sa_factor(12)
        edge = gap / (12.0 * max(none.sum_assured(), 1.0))
        assert 561_000.0 < gap < 562_000.0 and none.cv_mult(12) > 0.0, gap
        del none
    finally:
        _release_all(model)
        model.close()
    carried = _then(_LOAN_AT_YEAR_2, _set("loan_pp_init", [_LENT_NOTHING], 1000000.0))
    for share, accepted in ((1.001, True), (0.999, False)):
        model = _read_edited(tmp_path / f"top_{accepted}", carried)
        try:
            model.Projection.val_tol = share * edge
            p = _point(model, _LENT_NOTHING)
            if accepted:
                assert p.proj_len() == 897
                assert all(p.cells[check]() is True for check in CHECK_CELLS)
            else:
                _refused_exactly(p.result_cf,
                                 _lent_nothing(_LENT_NOTHING, "1000000.00", 12))
            del p
        finally:
            _release_all(model)
            model.close()


# The month the 무해지 loan point's cliff test restates it at, ten months past its draw
# at 납입완료.
CLIFF_LOAN_MTH = 250


def test_a_no_surrender_value_loan_drawn_at_its_cliff_carries_its_balance(tmp_path):
    """A 무해지 point drawing its loan at 납입완료 carries its balance in force (``Data``'s
    rule 18; M3's review, finding 6).

    On a 무해지 point the payable value is 0 inside the 납입기간, so a loan drawn there
    lends nothing and ``Data`` holds the balance 0; drawn at the month-end of 납입완료,
    ``12 m``, the value is the 표준형's whole, the step the cliff makes, and the loan is
    lent against it.  S point 3, 무해지 on a 20년납, with its loan moved to year 21, its
    draw at month 240, is restated by the generator at :data:`CLIFF_LOAN_MTH` under
    :data:`SPLICED_REFS`: ``Data`` reads its balance, which a rule reading a draw at
    ``12 m`` as inside the 납입기간 would refuse; the frame projects with every check True;
    and the row continues S's projection from its month in every cell, as T2 compares a
    row (:func:`_compare`).
    """
    table = _s_table().copy()
    table.loc[3, "loan_year"] = 21
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("cliff_s"))
    sec = None
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(SPEC, derived=((3, CLIFF_LOAN_MTH),), future=())
        rows, companions = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[PIPE]),
                            name=_name("cliff"))
        for ref, value in SPLICED_REFS.items():
            setattr(sec.Projection, ref, value)
        p = _row(sec, "derived", 3, CLIFF_LOAN_MTH)
        assert (p.cv_floor_ratio(), p.loan_year(), p.prem_period_mths()) == (0.0, 21, 240)
        assert p.loan_pp_init() > 0.0
        assert all(p.cells[check]() is True for check in CHECK_CELLS)
        sp = _point(s, 3)
        _sweep_s(sp)
        assert sp.loan_draw(240) == pytest.approx(0.8 * sp.cv_pp(240), rel=1e-12)
        assert _compare(sp, p, CLIFF_LOAN_MTH, SPLICE_EXEMPT) == []
        del p, sp
    finally:
        for model in (sec, s):
            if model is not None:
                _release_all(model)
                model.close()


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point, which reads both tables.  The lines are the shipped files':
# mort_table.csv holds M at ages 15 to 115 on lines 2 to 102, then F on lines 103 to 203,
# so age a of M is on line a - 13 and of F on line a + 88; lapse_table.csv the loglinear
# and the flat bases on lines 2 and 3.


def _mort(sex, age):
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
BASES = f"{LAPSE}: the bases must be loglinear and flat, one line each; "


def _lapse_rate(column):
    return f"{LAPSE}: {column} must be a number from 0 to 1; it is not on line "


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 15 to 115, the table's first and "
            f"last, one row an age, none below 0; " + "; ".join(faults))


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message).  Every table is read by
# every point, each Data cell checking its whole table.  A value no point reads is refused
# too: the female rate at 80, which no female point reaches in force on the committed
# table before its frame does, and a terminal age a sex lacks.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[37]"),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[22]"),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _mort("F", 80)),
     "mort_age_first", RATE + "[168]"),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[128]"),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[47]"),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 60)),
     "mort_age_first", RATE + "[47]"),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _mort("F", 40)),
     "mort_age_first", RATE + "[128]"),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("M", 15)),
        _written("mort_rate", float("nan"), _mort("F", 15))),
     "mort_age_first", RATE + "[2, 103]"),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [22]"),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole, at the
    # bound itself.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [22]"),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 115)),
     "mort_age_first",
     f"{MORT}: the ages of each sex must run from 15 to 1000000000000000, the table's "
     f"first and last, one row an age, none below 0; no line holds sex M, ages 115 to "
     f"999999999999999; no line holds sex F, ages 116 to 1000000000000000"),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 15)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [103]"),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 20)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [108]"),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50")),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [128, 204]")),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F, ages 15 to 115")),
    ("a sex shorter", MORT, _dropped(_mort("F", 115)), "mort_age_first",
     _ages_apart("no line holds sex F, age 115")),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 15)), "mort_age_first",
     _ages_apart("age -1, below 0, is on lines [2]", "no line holds sex M, age 15")),
    # Without a rate of 1 a whole-life frame has no end.
    ("no terminal age", MORT, _written("mort_rate", 0.9, _mort("F", 115)),
     "mort_age_first",
     f"{MORT}: each sex must reach a mort_rate of 1, its terminal age; sex F does not"),
    ("a blank first-year lapse rate", LAPSE,
     _written("first_year_rate", float("nan"), _key_is("lapse_basis", "loglinear")),
     "lapse_bases", _lapse_rate("first_year_rate") + "[2]"),
    ("a completion lapse rate past 1", LAPSE,
     _written("completion_rate", 1.5, _key_is("lapse_basis", "flat")),
     "lapse_bases", _lapse_rate("completion_rate") + "[3]"),
    ("an ultimate lapse rate one float below 0", LAPSE,
     _written("ultimate_rate", math.nextafter(0.0, -1.0),
              _key_is("lapse_basis", "loglinear")),
     "lapse_bases", _lapse_rate("ultimate_rate") + "[2]"),
    ("an infinite ultimate lapse rate", LAPSE,
     _written("ultimate_rate", math.inf, _key_is("lapse_basis", "flat")),
     "lapse_bases", _lapse_rate("ultimate_rate") + "[3]"),
    ("a text completion lapse rate", LAPSE,
     _written("completion_rate", "low", _key_is("lapse_basis", "loglinear")),
     "lapse_bases", _lapse_rate("completion_rate") + "[2]"),
    ("a basis missing", LAPSE, _dropped(_key_is("lapse_basis", "flat")), "lapse_bases",
     BASES + "lapse_basis flat is on 0 lines"),
    ("a basis twice", LAPSE, _repeated(_key_is("lapse_basis", "loglinear")),
     "lapse_bases", BASES + "lapse_basis loglinear is on 2 lines, [2, 4]"),
    ("an unknown basis", LAPSE,
     _written("lapse_basis", "step", _key_is("lapse_basis", "flat")), "lapse_bases",
     BASES + "lines [3] name no basis; lapse_basis flat is on 0 lines"),
]


@pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``WholeLife_KR_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; an infinite one, which the cap reads as certain death; a key that is not whole,
    gapped or repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong
    row; a table whose sex never reaches a rate of 1 as a frame with no end; and a lapse
    rate past 1 as a complex rate its cap cannot compare.  Here the cell the projection
    asks first refuses each, naming the file, the column and its lines
    (:data:`UNREADABLE`), and so does a projection of the anchor cell, which reads both
    tables.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, 1).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# A table's rate at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it, its frame): each refused one float past the
# edge (:data:`UNREADABLE`).  The male rate at 40 is read by point 1, issued at 40, where 0
# takes no life; a male rate of 1 at 114 moves the male terminal age a year earlier, and
# point 1's frame ends with it, 900 months; the log-linear basis's completion rate of 0
# leaves no lapse after the first year on point 1, and its first-year rate of 0 reads the
# completion rate there, the curve's other branch; and a flat rate of 1 past 납입완료 lapses
# every survivor of point 10 at its eleventh anniversary's year.
def _reversed(sex):
    """An edit of the mortality table that writes ``sex``'s rows in the reverse of their
    order, each row where the sex's rows stand."""
    def edit(table):
        at = (table["sex"] == sex).to_numpy()
        order = np.arange(len(table))
        order[at] = order[at][::-1]
        return table.iloc[order].reset_index(drop=True)
    return edit


# Each table at the edge of a range, as (case, the file, its edit, the Data cell that checks
# it, each point that reads it with the frame it projects, and the terminal ages by sex,
# M then F, Data.omega_age() must hold, or None).  Data accepts a sex's ages in any order,
# so the terminal age, a scan of the rows, is read with them out of order too
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*; M3's review,
# finding 3): WholeLife_KR_S takes the first row of rate 1 in the file's order, which on
# the male rows reversed is 115, not 114, and its account divides by 1 - q at 0.  And each
# sex's terminal age is its own, moved for one sex alone and read by a man and a woman,
# point 1 issued at 40 and point 4 at 30 (M4's review, finding 6): a scan that took one
# sex's terminal age for both would give the women the men's 114, their frames a year
# short, or carry them past their own, the account dividing by 1 - q at 0.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("M", 40)),
     "mort_age_first", {1: 912}, None),
    ("a mortality rate of 1 a year before the terminal age", MORT,
     _written("mort_rate", 1.0, _mort("M", 114)), "mort_age_first", {1: 900, 4: 1032},
     [114, 115]),
    ("a mortality rate of 1 a year before the terminal age, the rows out of order", MORT,
     _then(_written("mort_rate", 1.0, _mort("M", 114)), _reversed("M")),
     "mort_age_first", {1: 900, 4: 1032}, [114, 115]),
    ("a female mortality rate of 1 a year before the terminal age", MORT,
     _written("mort_rate", 1.0, _mort("F", 114)), "mort_age_first", {1: 912, 4: 1020},
     [115, 114]),
    ("a completion lapse rate of 0", LAPSE,
     _written("completion_rate", 0.0, _key_is("lapse_basis", "loglinear")),
     "lapse_bases", {1: 912}, None),
    ("a first-year lapse rate of 0", LAPSE,
     _written("first_year_rate", 0.0, _key_is("lapse_basis", "loglinear")),
     "lapse_bases", {1: 912}, None),
    ("an ultimate lapse rate of 1", LAPSE,
     _written("ultimate_rate", 1.0, _key_is("lapse_basis", "flat")), "lapse_bases",
     {10: 792}, None),
]


@pytest.mark.parametrize("case, file, edit, cell, frames, omega", TABLE_EDGES,
                         ids=[c[0] for c in TABLE_EDGES])
def test_a_table_rate_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell,
                                                       frames, omega):
    """A rate at the edge of its range is read, and a point projects on it (§4, *Settled by
    Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's rate, and each
    point of :data:`TABLE_EDGES` that reads that row projects on it, over the frame the
    table gives it, every number finite and every check closing.  Where a sex's terminal
    age moves, ``Data.omega_age()`` holds each sex's own, and a man and a woman each
    project the frame of their own sex's (M4's review, finding 6).
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        model.Data.cells[cell]()
        if omega is not None:
            assert [int(age) for age in model.Data.omega_age()] == omega
        for point, frame in frames.items():
            p = _point(model, point)
            assert p.proj_len() == frame, point
            assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), point
            assert all(p.cells[check]() is True for check in CHECK_CELLS), point
            del p
    finally:
        _release_all(model)
        model.close()


def test_a_read_beyond_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read below the mortality table's ages is refused by the cell that reads it.

    ``WholeLife_KR_S``'s lookup raises ``KeyError`` beyond the table, naming no point.  Here
    the mortality rate at an attained age outside the table raises ``ValueError`` naming
    the point and the age: the table cut to ages 41 to 115 leaves the anchor cell issued at
    40 and the female point issued at 30 without the rate of their first year, which the
    count reads first.  The table's last age is the terminal age each sex reaches, so no
    frame reads above it.
    """
    cut = {MORT: _dropped(lambda t: t["age"] < 41)}
    model = _read_edited(tmp_path, lambda t: t, edits=cut)
    try:
        assert model.Data.mort_age_first() == 41
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 40")
        _refused(_point(model, 4).result_cf,
                 "point_id 4: mort_table.csv has no rate at attained age 30")
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_whole_life_kr_s_reads_it(sec_model, tmp_path,
                                                                    grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``WholeLife_KR_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    The mortality table's ages, the model point table's ``duration_mth``, ``issue_age``,
    ``prem_term``, ``loan_year`` and ``reduce_year``, and the pipeline's ``point_id`` and
    ``lag`` are written as floats, and every committed point projects what the committed
    tables project, exactly: :data:`KEYED_POINTS` by default, and the others with the full
    grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    model = _read_edited(tmp_path, as_float("duration_mth", "issue_age", "prem_term",
                                            "loan_year", "reduce_year"),
                         as_float("point_id", "lag"), edits={MORT: as_float("age")})
    try:
        for point_id in _committed().index:
            if not _on_grid(grid, point_id, KEYED_POINTS):
                continue
            for report in ("result_cf", "result_pols", "result_val"):
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The caps and the floors, and a NaN that reaches one


# The mortality cap, min(q f, 1.0), and the lapse cap, min(w + s, 1.0), each with its bound
# second (M0 item 0).  At the shipped tables neither binds below the terminal age, where
# the rate is 1 whatever the factor: the factor ships at 1.0 and 0.9, and the largest
# annual lapse with the bonus-date spike is 0.301.  So each binds through the product: a
# best-estimate factor of 1.2 on the anchor cell takes the annual rate past 1 at attained
# age 114, policy month 888, the year before the terminal age (CAPPED_FACTOR); and a spike
# of 1, a lapse at a bonus date at its rate's edge, takes the bonus point's annual and
# monthly lapse past 1 in the month whose end is its 납입완료, policy month 83
# (CAPPED_SPIKE).  S's points alone, in copies of S's table, and the same columns on the
# committed twins.
CAPPED_FACTOR = 1.2
CAPPED_MTH = 12 * (114 - 40)    # the first month at attained age 114, where q f passes 1
CAPPED_SPIKE = 1.0
SPIKE_MTH = 12 * 7 - 1          # the 7년납's last month, whose end is 납입완료


def test_the_mortality_and_the_lapse_caps_bind_in_both_models(sec_model, tmp_path):
    """Where the annual mortality product passes 1, both models' rate is 1; where the
    annual lapse with the bonus-date spike passes 1, both models' lapse is 1.

    On the anchor cell at a best-estimate factor of :data:`CAPPED_FACTOR`,
    ``WholeLife_KR_S``'s product of the factor and the table rate passes 1 in policy month
    :data:`CAPPED_MTH`, at attained age 114, and below it before; both models' ``mort_rate``
    is the float 1.0 through that year, the float, not the int 1, which compares equal to
    it, and the monthly rate spreads its deaths uniformly, ``1 / (12 - j)``, so that every
    life in force at its start dies in it and none is in force after it.  On the bonus point
    under a spike of :data:`CAPPED_SPIKE`, the annual lapse of its seventh policy year and
    the monthly lapse of policy month :data:`SPIKE_MTH` pass 1 in ``WholeLife_KR_S``, and
    both models' are 1.0: every survivor of the month's deaths lapses, none is in force
    after it but those the 부활 would bring back, of which the point has none.  The twins in
    SEC are S's in every report, to 1e-9 relative with no absolute floor, and every report
    holds finite floats alone.
    """
    s_table = _s_table().loc[[1, 8]].assign(
        mort_be_factor=[CAPPED_FACTOR, 1.0])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_table),
                      name=_name("capped_s"))
    rows = _committed().loc[[1, 8]].assign(mort_be_factor=[CAPPED_FACTOR, 1.0])
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, _committed_pipe().iloc[0:0]),
                        name=_name("capped"))
    try:
        for model in (s, sec):
            model.Projection.lapse_bonus_spike = CAPPED_SPIKE
        sp, p = _point(s, 1), _point(sec, 1)
        product = [sp.mort_be_factor() * sp.mort_rate_base(t) for t in range(912)]
        assert next(t for t in range(912) if product[t] > 1.0) == CAPPED_MTH
        assert sp.age(CAPPED_MTH) == 114
        year = range(CAPPED_MTH, CAPPED_MTH + 12)
        for proj in (sp, p):
            assert all(proj.mort_rate(t) < 1.0 for t in range(CAPPED_MTH))
            assert [(type(proj.mort_rate(t)), proj.mort_rate(t)) for t in year] == (
                [(float, 1.0)] * 12)
            assert [proj.mort_rate_mth(t) for t in year] == [1.0 / (12 - j)
                                                            for j in range(12)]
            assert proj.pols_if(CAPPED_MTH) > 0.0 == proj.pols_if(CAPPED_MTH + 12)
        sb, b = _point(s, 8), _point(sec, 8)
        assert sb.lapse_rate_base(SPIKE_MTH) + CAPPED_SPIKE > 1.0
        for proj in (sb, b):
            assert (type(proj.lapse_rate(SPIKE_MTH)), proj.lapse_rate(SPIKE_MTH)) == (
                float, 1.0)
            assert (type(proj.lapse_rate_mth(SPIKE_MTH)),
                    proj.lapse_rate_mth(SPIKE_MTH)) == (float, 1.0)
            assert proj.pols_if(SPIKE_MTH) > 0.0 == proj.pols_if(SPIKE_MTH + 1)
        for mine, theirs in ((p, sp), (b, sb)):
            for report in ("result_cf", "result_pols", "result_val"):
                frame = mine.cells[report]()
                assert frame_mismatches(theirs.cells[report](), frame, atol=0.0) == []
                assert np.isfinite(frame.to_numpy(dtype=float)).all(), report
        del sp, p, sb, b
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# Each cap at its bound and one float either side of it, as (the cap, the tables' edits,
# the twin's other columns, the column or Reference moved, the call on the committed twin,
# the twin, and (the value moved, the call's) one float inside the cap, at it and one float
# past it).  The mortality cap: the male rate at attained age 40, point 1's at issue,
# written at 0.8, so that a factor of 1.25 takes the product to exactly 1.0, and one float
# either side of 1.25 takes it one float either side of 1.0; the factor is a column, which
# the models read with pandas' default parser, and that parser reads each of the three
# exactly, where it reads the float below a power of two, 2.0's, as 2.0.
# The lapse cap: the flat basis's rates written at 0.25 and the bonus point put on it, so
# that its base rate in its seventh year is exactly 0.25 and a spike of 0.75 takes the
# year's lapse to exactly 1.0, and 0.75 one float below or two floats above it takes it
# one float either side of 1.0.
_FLAT_AT_A_QUARTER = _then(
    _written("first_year_rate", 0.25, _key_is("lapse_basis", "flat")),
    _written("completion_rate", 0.25, _key_is("lapse_basis", "flat")))
CAP_EDGES = [
    ("the mortality cap, min(q f, 1.0)", {MORT: _written("mort_rate", 0.8, _mort("M", 40))},
     {}, ("column", "mort_be_factor"), ("mort_rate", (0,)), 1,
     ((math.nextafter(1.25, 0.0), math.nextafter(1.0, 0.0)), (1.25, 1.0),
      (math.nextafter(1.25, 2.0), 1.0))),
    ("the lapse cap, min(w + s, 1.0)", {LAPSE: _FLAT_AT_A_QUARTER},
     {"lapse_basis": "flat"}, ("reference", "lapse_bonus_spike"),
     ("lapse_rate", (SPIKE_MTH,)), 8,
     ((0.75 - 2.0 ** -53, math.nextafter(1.0, 0.0)), (0.75, 1.0),
      (0.75 + 2.0 ** -52, 1.0))),
]


@pytest.mark.parametrize("cap, edits, columns, moved, call, s_point, cases", CAP_EDGES,
                         ids=[c[0] for c in CAP_EDGES])
def test_each_cap_is_held_at_its_bound_and_one_float_either_side(tmp_path, cap, edits,
                                                                 columns, moved, call,
                                                                 s_point, cases):
    """A cap keeps a value one float inside it, and gives its bound at the bound and one
    float past it (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    On :data:`CAP_EDGES`' tables, the value each cap bounds is one float inside the bound,
    exactly the bound, and one float past it, as the column or the Reference moves: the
    mortality rate is the product one float below 1.0, and 1.0 at and one float past it;
    the lapse is the rate and the spike one float below 1.0, and 1.0 at and one float past
    it.  Each is the float.  A cap compared with an offset, or one that kept the value at
    the bound only by a strict test that returns another number past it, would part at one
    of the three.  The twin's row is the committed one, edited for each value, read afresh.
    """
    kind, name = moved
    cell, args = call
    label = _label(_committed(), "twin", s_point, 0)
    fixed = _then(*(_set(column, [label], value) for column, value in columns.items()))
    for number, (value, want) in enumerate(cases):
        edit = _then(fixed, _set(name, [label], value) if kind == "column" else fixed)
        model = _read_edited(tmp_path / str(number), edit, edits=edits)
        try:
            if kind == "reference":
                setattr(model.Projection, name, value)
            p = _point(model, label)
            got = p.cells[cell](*args)
            assert (type(got), got) == (float, want), (value, got)
            del p
        finally:
            _release_all(model)
            model.close()


def _nan_at_age(y):
    """NaN at every age: a formula a test puts in place of a cell's, read in the Space's
    namespace."""
    return float("nan")


def _nan_in_month(t):
    """NaN in every month."""
    return float("nan")


def _nan_at_month_end(d):
    """NaN at every policy month-end."""
    return float("nan")


def _nan_value():
    """NaN, a cell of no argument's."""
    return float("nan")


def _zero_value():
    """0.0, a cell of no argument's: a formula a test puts in place of one feeding a term it
    keeps finite."""
    return 0.0


def _huge_balance(d):
    """A balance past every value at every policy month-end: a formula a test puts in place
    of the loan's, so that a floor no accepted input reaches is reached."""
    return 1e15


# A NaN sent to each cap and floor written with its value or its bound placed so that NaN
# stays NaN, as (the bound, the cells whose formulas are replaced, each with the formula,
# the committed point whose row reads it, and the calls that must give the float NaN).  The
# mortality cap reads the table rate, the lapse cap the base rate, the 표준형 value's floor
# the surrender charge, the death benefit's floor the loan carried, the acquisition
# expense's floor the commission, the loan draw's floor the value it is drawn off; the 감액
# claim's floor the value it is paid on; the surrender charge cap's residual the charge,
# and the acquisition check's two terms the cost and the commission, each alone, the other
# held finite; the charge's run-off its period; the loan's elected share, the commission's
# cap and the 금리연동형 account rate's floor the cells they read (M3's review, finding 8).
# No accepted input makes any of them NaN, Data refusing a NaN in a table or a column, so
# each formula is replaced.  A bound or a floor written the other way would turn each NaN
# into the bound: a blank input read as certain death, as every policy lapsing, as no
# value, no death benefit, no acquisition expense, no loan, no 감액 paid, no breach, no
# run-off, the whole value lent, the cap paid or the floor credited.  This form runs
# compiled unchanged, since a compiled ItemSpace takes the formulas it is built from.
NAN_BOUNDS = [
    ("the mortality cap, min(q f, 1.0)", [("mort_rate_at_age", _nan_at_age)],
     ("twin", 1, 0),
     [("mort_rate", (0,)), ("mort_rate_mth", (0,)), ("pols_if", (1,))]),
    ("the lapse cap, min(w + s, 1.0)", [("lapse_rate_base", _nan_in_month)],
     ("twin", 8, 0),
     [("lapse_rate", (SPIKE_MTH,)), ("lapse_rate_mth", (SPIKE_MTH,)),
      ("pols_if", (SPIKE_MTH + 1,))]),
    ("the 표준형 value's floor, max(V - SC, 0.0)", [("surr_chg_pp", _nan_at_month_end)],
     ("twin", 1, 0), [("cv_std_pp", (1,)), ("cv_pp", (1,)), ("claims", (0, "LAPSE"))]),
    ("the death benefit's floor, max(SA - L, 0.0)", [("loan_pp_init", _nan_value)],
     ("derived", 6, 300), [("loan_pp", (300,)), ("claims", (0, "DEATH"))]),
    ("the acquisition expense's floor, max(acq - comm, 0.0)",
     [("comm_init_pp", _nan_value)], ("twin", 1, 0), [("expenses", (0,))]),
    ("the loan draw's floor, max(share room, 0.0)", [("cv_pp", _nan_at_month_end)],
     ("twin", 6, 0), [("loan_draw", (108,)), ("loan_pp", (109,))]),
    ("the 감액 claim's floor, max(CV - L, 0.0)", [("cv_pp", _nan_at_month_end)],
     ("twin", 10, 0), [("claims", (179, "REDUCTION"))]),
    ("the surrender charge cap's residual floor, max(SC - cap, 0.0)",
     [("surr_chg_pp", _nan_at_month_end)], ("twin", 1, 0),
     [("check_surr_chg_cap_resid", (1,))]),
    ("the acquisition cap's residual floor, max(acq - tol cap, 0.0)",
     [("acq_cost_pp", _nan_value), ("comm_init_pp", _zero_value)], ("twin", 1, 0),
     [("check_acq_cost_cap_resid", (0,))]),
    ("the commission cap's residual floor, max(comm - cap prem, 0.0)",
     [("comm_init_pp", _nan_value)], ("twin", 1, 0),
     [("check_acq_cost_cap_resid", (0,))]),
    ("the surrender charge's run-off, max(1 - d / n, 0.0)",
     [("surr_chg_period_mths", _nan_value)], ("twin", 1, 0),
     [("surr_chg_pp", (1,)), ("cv_std_pp", (1,))]),
    ("the loan's elected share, min(util, 1.0)", [("loan_util", _nan_value)],
     ("twin", 6, 0), [("loan_draw", (108,)), ("loan_pp", (109,))]),
    ("the first-year commission's cap, min(share acq, cap prem)",
     [("acq_cost_pp", _nan_value)], ("twin", 1, 0), [("comm_init_pp", ())]),
    ("the 금리연동형 account rate's floor, max(decl, guar)", [("decl_rate", _nan_value)],
     ("twin", 9, 0), [("acc_int_rate", ()), ("acc_int_rate_mth", ())]),
]


@pytest.mark.parametrize("bound, replaced, row, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_or_a_floor_stays_nan(bound, replaced, row, calls):
    """A NaN that reaches a cap or a floor stays NaN, and is not read as the bound.

    ``min`` and ``max`` keep their first argument unless a later one compares past it, in
    modelx and compiled alike, and no comparison with NaN holds, so with the bound first
    each would turn a NaN into the bound.  Each cap is written with its bound second, as
    ``WholeLife_KR_S`` writes them since M0, and each floor with its value first, where
    ``WholeLife_KR_S`` wrote ``max(0.0, x)``, so that a NaN reaches the checks
    (:data:`NAN_BOUNDS`): the cells that feed it have their formulas replaced, on a model
    read for the test, one by NaN and any other by a finite number, so that the bound's
    own term alone carries the NaN, and every call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        for cell, formula in replaced:
            model.Projection.cells[cell].formula = formula
        p = _row(model, *row)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*(_code(p, a) if isinstance(a, str) else a
                                              for a in args))]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN: {lost}"
        del p
    finally:
        _release_all(model)
        model.close()


def test_a_floor_no_accepted_input_reaches_holds_where_it_is_reached():
    """The 감액 claim's floor and the loan draw's hold at 0 where a balance passes the value
    (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*; M3's review, finding 8).

    ``Data`` leaves no loan outstanding at the 감액 (rule 15) and none at the draw month
    (rule 18), and the value is 0 or more, so no accepted input reaches either floor: on a
    model read for the test the loan's formula is replaced by a balance past every value
    (:func:`_huge_balance`), and the 감액 point's reduction at the end of policy month 179
    and the loan point's draw at month 108, each off a value below the balance, are 0.0,
    where without the floor each would be the negative of most of the balance.
    """
    model = mx.read_model(model_path(SEC), name=_name("floors"))
    try:
        model.Projection.cells["loan_pp"].formula = _huge_balance
        reduced, lent = _row(model, "twin", 10, 0), _row(model, "twin", 6, 0)
        assert reduced.cv_pp(180) < _huge_balance(179)
        assert reduced.claims(179, _code(reduced, "REDUCTION")) == 0.0
        assert reduced.pols_if_at(179, _code(reduced, "AFT_DECR")) > 0.0
        assert 0.8 * lent.cv_pp(108) < _huge_balance(108)
        assert lent.loan_draw(108) == 0.0
        del reduced, lent
    finally:
        _release_all(model)
        model.close()


# The residual's formulas that are NaN at the first and at the last index of each check's
# range, and 0 elsewhere, each read in the Space's namespace: the frame, t = 0 to
# proj_len() - 1, for the checks of t; and for those of the policy month-end, the
# month-ends they read from d_base(), the account's and the loan's roll-forward to
# end_mth() - 2, the prospective account's from max(1, d_base()) to end_mth() - 1, and the
# surrender charge's and the cliff's to end_mth().
def _nan_at_the_first_month(t):
    """NaN at ``t = 0``, the first month of a check's range."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """NaN in the frame's last month, ``proj_len() - 1``."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_first_month_end(d):
    """NaN at ``d_base()``, the first month-end the value checks read."""
    return float("nan") if d == d_base() else 0.0                    # noqa: F821


def _nan_at_the_first_prospective_month_end(d):
    """NaN at ``max(1, d_base())``, the prospective check's first month-end."""
    return float("nan") if d == max(1, d_base()) else 0.0            # noqa: F821


def _nan_at_the_last_roll_month_end(d):
    """NaN at ``end_mth() - 2``, the last month-end the roll-forwards read."""
    return float("nan") if d == end_mth() - 2 else 0.0               # noqa: F821


def _nan_at_the_last_prospective_month_end(d):
    """NaN at ``end_mth() - 1``, the prospective check's last month-end."""
    return float("nan") if d == end_mth() - 1 else 0.0               # noqa: F821


def _nan_at_the_end_of_cover(d):
    """NaN at ``end_mth()``, the last month-end the surrender checks read."""
    return float("nan") if d == end_mth() else 0.0                   # noqa: F821


_IN_THE_FRAME = (_nan_at_the_first_month, _nan_in_the_last_month)

# Each check, its residual, and the formulas that make the residual NaN at the first and at
# the last index of the check's own range.
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid", _IN_THE_FRAME),
          ("check_decrement_sum", "check_decrement_sum_resid", _IN_THE_FRAME),
          ("check_pol_val_roll_fwd", "check_pol_val_roll_fwd_resid",
           (_nan_at_the_first_month_end, _nan_at_the_last_roll_month_end)),
          ("check_pol_val_prosp", "check_pol_val_prosp_resid",
           (_nan_at_the_first_prospective_month_end,
            _nan_at_the_last_prospective_month_end)),
          ("check_surr_chg_cap", "check_surr_chg_cap_resid",
           (_nan_at_the_first_month_end, _nan_at_the_end_of_cover)),
          ("check_cv_cliff", "check_cv_cliff_resid",
           (_nan_at_the_first_month_end, _nan_at_the_end_of_cover)),
          ("check_loan_roll_fwd", "check_loan_roll_fwd_resid",
           (_nan_at_the_first_month_end, _nan_at_the_last_roll_month_end)),
          ("check_acq_cost_cap", "check_acq_cost_cap_resid", _IN_THE_FRAME),
          ("check_net_cf", "check_net_cf_resid", _IN_THE_FRAME))
assert [check for check, _, _ in CHECKS] == list(CHECK_CELLS)


def _range_of(p, resid):
    """The arguments ``resid``'s check reads it at on ``p``, in its order."""
    end, base = p.end_mth(), p.d_base()
    return {"check_pol_val_roll_fwd_resid": range(base, end - 1),
            "check_loan_roll_fwd_resid": range(base, end - 1),
            "check_pol_val_prosp_resid": range(max(1, base), end),
            "check_surr_chg_cap_resid": range(base, end + 1),
            "check_cv_cliff_resid": range(base, end + 1)}.get(resid, range(p.proj_len()))


@pytest.mark.parametrize("check, resid, formulas", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, formulas):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its range, which no NaN passes, as
    ``WholeLife_KR_S``'s is; but no input the frame accepts gives most residuals a NaN, so
    each residual's formula is replaced, on a model read for the test, by one that is NaN
    at one index and 0 at every other: the first of the check's own range, then its last
    (:data:`CHECKS`), the frame's months for a check of ``t`` and the month-ends from
    :func:`d_base` for a check of the values.  On every committed point the residual is NaN
    at that index and at no other of the range (:func:`_range_of`), and the check is the
    bool False each time, where with its own formula it is True.  A check that asked
    whether any residual was past its tolerance, ``not abs(r) > tol``, would pass NaN, and
    a loop that stopped a month short, or started one late, would pass the month it skips.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for which, formula in enumerate(formulas):
            model.Projection.cells[resid].formula = formula
            for key in point_keys(model):
                p, shipped = projection(model, key), projection(sec_model, key)
                args = list(_range_of(p, resid))
                if not args:
                    # The last covered month's row rolls over no month-end of its own.
                    del p, shipped
                    _release(model, key)
                    continue
                index = args[0] if which == 0 else args[-1]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](index)), where
                assert sum(math.isnan(p.cells[resid](a)) for a in args) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                del p, shipped
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


def _at_the_probe_in_month(t):
    """``probe_tol`` in every month: a formula a test puts in place of a residual's, the
    Reference the test sets."""
    return probe_tol                                                 # noqa: F821


def _at_the_probe_at_month_end(d):
    """``probe_tol`` at every policy month-end."""
    return probe_tol                                                 # noqa: F821


# The lives twin 1 is read at by the tolerance test, so that a tolerance a life on the
# books is held at more than one.
PROBE_LIVES = 1000.0


def test_each_residual_floor_is_a_tenth_of_its_checks_tolerance(tmp_path):
    """Each residual's floor is a tenth of the tolerance its own check holds it to
    (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, as the review of M9 extended it;
    M3's rework).

    On a model read for the test, twin 1 counting :data:`PROBE_LIVES` policies, each
    residual's formula is replaced by one returning a Reference the test sets,
    ``probe_tol``: at the tolerance :func:`_check_tolerance` gives, on twin 1, twin 10 at
    the largest cover and the core's points, each check is True, and at the float above
    it False.  So the floors, a tenth of it (:func:`_residual_floor`), follow each check's
    own tolerance, its References, the cover and the lives on the books, and a check whose
    tolerance moved would part from its floor here.  And each floor is held ten times
    inside its tolerance, as Cancer's, Child's, CI's and LTC's are, so that a share of it
    wider than the rule's, :data:`FLOOR_SHARE` at 1, a floor comparing nothing the check's
    bool does not, fails here (M4's review, finding 3).
    """
    edit = _set("policy_count", [1], PROBE_LIVES)
    model = _read_edited(tmp_path, edit)
    try:
        model.Projection.probe_tol = 0.0
        for check, resid, _ in CHECKS:
            keyed = model.Projection.cells[resid].parameters[0]
            model.Projection.cells[resid].formula = (
                _at_the_probe_in_month if keyed == "t" else _at_the_probe_at_month_end)
        for label in (1, 10, *CORE_POINTS):
            for check, resid, _ in CHECKS:
                p = _point(model, label)
                if not list(_range_of(p, resid)):
                    continue
                tol = _check_tolerance(p, resid)
                if label == 1:
                    assert max(p.pols_on_books(), 1.0) == PROBE_LIVES
                floor = _residual_floor(p, resid)
                assert floor == FLOOR_SHARE * tol, (label, resid, floor, tol)
                assert floor * 10.0 <= tol * (1.0 + 1e-12), (label, resid, floor, tol)
                del p
                for value, held in ((tol, True), (math.nextafter(tol, math.inf), False)):
                    model.Projection.probe_tol = value
                    p = _point(model, label)
                    assert p.cells[check]() is held, (label, check, value)
                    del p
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


@pytest.mark.parametrize("grid", GRIDS)
def test_the_values_open_at_the_month_end_each_point_carries(grid):
    """The values open at the month-end the point carries, and no check reads one before
    it (KRLIB-SEC-PLAN.md §4, *Settled by Medical's E step*, as M9's review sharpened it;
    M3's review, finding 10).

    On a model read for the test, so that no other test's call is in its caches, each
    committed point's reports and checks are run: on a point in force ``result_val``'s
    first row holds the values of the month-end closing month 0, ``d_base() + 1``, and the
    loan opening it, the balance carried; the account and the loan hold the columns at
    ``d_base()``; and no cell keyed by the policy month, a check's residual, a value or a
    ledger, holds a key before ``d_base()`` or past ``end_mth()``, but the closed forms read
    before the books by design (:func:`_month_ends_outside`).  A check run over the
    month-ends from issue would read history the point does not carry, which the closed
    forms let no number show.  The default run takes :data:`CORE_POINTS`, and the full
    grid every other committed point.
    """
    model = mx.read_model(model_path(SEC), name=_name("books"))
    try:
        table = model.Data.model_point_table()
        for key, label in zip(point_keys(model), table.index):
            if not _on_grid(grid, label):
                continue
            p = projection(model, key)
            values = p.result_val()
            p.result_cf()
            assert all(p.cells[check]() is True for check in CHECK_CELLS), label
            if p.duration_mth_init() > 0:
                base = p.d_base()
                assert base == p.duration_mth_init(), label
                row = values.iloc[0]
                assert row["pol_val_pp"] == p.pol_val_pp(base + 1), label
                assert row["cv_pp"] == p.cv_pp(base + 1), label
                assert row["loan_pp"] == p.loan_pp(base) == p.loan_pp_init(), label
                assert p.pol_val_base_pp(base) == p.pol_val_init(), label
            assert _month_ends_outside(p) == [], (label, _month_ends_outside(p)[:10])
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 84 is in policy year 8 at attained 보험나이 47
    at ``t = 0``, has 828 months of cover left, its values opening at month-end 84, and is
    on the books from ``t = 0`` with no new business.  The 감액 point issued 13 months on
    has nothing in force and nothing to do before ``t = 13``, and a frame of 805 months.
    The anchor cell in its last covered month has a one-month frame, at the terminal age,
    in which every life dies, so that nothing is carried into ``t = 1``, as S carries
    nothing into its ``pols_if(912)``.  A timing or a kind the model does not know is
    refused rather than answered with another number.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 911)] == [0, 1, 911]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len(), twin.d_base()) == (912, 912, 0)
    old = _row(sec_model, "derived", 1, 84)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0), old.d_base()) == (
        84, 8, 47, 84)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (828, 0, 0.0)
    assert old.is_active(827) and not old.is_active(828)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
    fut = _row(sec_model, "future", 10, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len(), fut.d_base()) == (
        -13, 13, 805, 0)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 911)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 115, 76)
    bef_nb, aft = _code(last, "BEF_NB"), _code(last, "AFT_DECR")
    assert last.mort_rate_mth(0) == 1.0 and last.pols_death(0) == last.pols_if(0) > 0.0
    assert last.pols_if_at(0, aft) == 0.0
    assert last.pols_if_at(1, bef_nb) == 0.0 == last.pols_if(1)
    _refused(lambda: old.pols_if_at(0, NO_TIMING), "invalid timing")
    _refused(lambda: old.claims(0, NO_KIND), "invalid kind")


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """The acquisition cost not paid away as commission, and the commission, per policy
    issued, in the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part and
    its share of the premium is ``max(acq_cost_pp() - comm_init_pp(), 0) policy_count()``
    in the issue month, ``t = -duration_mth``, and 0 in every other month, to 1e-9, and the
    commission beyond its renewal part is ``comm_init_pp() policy_count()`` there and 0
    elsewhere: the twins of S's new business bear both at ``t = 0``, the point issued 13
    months on at ``t = 13``, and the points already in force never, though on the
    valuation clock their row 0 is ``t = 0``.  ``WholeLife_KR_S`` charges both at ``t = 0``
    on the count in force there, which on a point issued at the valuation date is the
    issued count, so the twins agree with S at any count.  Both are read from the point's
    own basis and cover, not from a month passed as ``t``: the point issued 13 months on
    bears what its twin issued now bears.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -table.at[point_id, "duration_mth"]
        acq = [p.expenses(t) - p.expense_maint_pp * p.inflation_factor(t) * p.pols_if(t)
               - p.expense_maint_prem_rate * p.premiums(t) for t in ts]
        per_policy = max(p.acq_cost_pp() - p.comm_init_pp(), 0.0)
        assert acq == pytest.approx([per_policy * p.policy_count() if t == issue
                                     else 0.0 for t in ts], abs=1e-9), point_id
        renew = [p.comm_renewal_rate * p.premiums(t)
                 if p.is_active(t) and 2 <= p.policy_year(t) <= p.prem_end() else 0.0
                 for t in ts]
        init = [p.commissions(t) - renew[t] for t in ts]
        assert init == pytest.approx([p.comm_init_pp() * p.policy_count() if t == issue
                                      else 0.0 for t in ts], abs=1e-9), point_id
        assert (issue in ts) == (sum(init) > 0.0), point_id
    fut, twin = _row(sec_model, "future", 10, -13), _row(sec_model, "twin", 10, 0)
    assert (fut.acq_cost_pp(), fut.comm_init_pp()) == (twin.acq_cost_pp(),
                                                        twin.comm_init_pp())
    assert fut.commissions(13) == twin.commissions(0)


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts in policy year 2 and ends at 납입완료, on the policy clock.

    ``WholeLife_KR_S`` tests ``policy_year(t)`` on its own clock, which is the policy's
    only on a point issued at ``t = 0``.  On the anchor cell valued at 15, in policy year
    2, renewal commission is paid from ``t = 0``; on the 감액 point issued 13 months on,
    from ``t = 25``, its first anniversary, and not at ``t = 14 .. 24``, though they are
    past the valuation date's twelfth month; and on the anchor cell valued at 239, its last
    paying month, at ``t = 0`` and never after, where the premium stops.
    """
    old, fut = _row(sec_model, "derived", 1, 15), _row(sec_model, "future", 10, -13)
    assert old.commissions(0) == pytest.approx(0.03 * old.premiums(0), rel=1e-12)
    assert all(fut.commissions(t) == 0.0 for t in range(14, 25))
    assert fut.premiums(25) > 0.0
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-12)
    end = _row(sec_model, "derived", 1, 239)
    assert end.premiums(0) > 0.0
    assert end.commissions(0) == pytest.approx(0.03 * end.premiums(0), rel=1e-12)
    assert end.commissions(1) == 0.0 == end.premiums(1)


def test_the_premium_and_the_cliff_run_on_the_policy_clock(sec_model):
    """The premium is payable to 납입완료, policy month ``12 m``, and the surrender value
    steps up there, wherever the frame opens.

    ``WholeLife_KR_S``'s ``premiums(t)`` tests ``t < 12 m`` and its cliff ``d < 12 m``, the
    policy's months only on a point issued at ``t = 0``.  The anchor cell valued at 239
    pays its last premium at ``t = 0`` and none from ``t = 1``, and its value steps from
    ``k W`` to ``W`` at month-end 240, which closes month 0, so that ``result_val``'s first
    row, the month-end closing it, holds the 표준형 value, where the month-end before holds
    half of it; the anchor cell valued at 240 pays nothing in its frame.  The 전기납 point
    pays for life, its last premium in its last month of cover, and its value is ``k W`` at
    every month-end.  Their twins pay to policy month 239, and step at 240.
    """
    cliff = _row(sec_model, "derived", 1, 239)
    assert cliff.premiums(0) > 0.0 == cliff.premiums(1)
    assert (cliff.cv_mult(239), cliff.cv_mult(240)) == (0.5, 1.0)
    assert cliff.result_val()["cv_pp"].iloc[0] == cliff.cv_std_pp(240) > 0.0
    assert cliff.cv_pp(239) == 0.5 * cliff.cv_std_pp(239)
    paid_up = _row(sec_model, "derived", 1, 240)
    assert all(paid_up.premiums(t) == 0.0 for t in range(paid_up.proj_len()))
    life = _row(sec_model, "derived", 5, 300)
    assert life.premiums(life.proj_len() - 1) > 0.0
    assert {life.cv_mult(d) for d in range(300, life.end_mth() + 1)} == {0.5}
    twin = _row(sec_model, "twin", 1, 0)
    assert twin.premiums(239) > 0.0 == twin.premiums(240)
    assert (twin.cv_mult(239), twin.cv_mult(240)) == (0.5, 1.0)


# ---------------------------------------------------------------------------
# An in-force extract, the runner and the page


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, boheom nai {p.age(0)}, "
            f"{p.pols_if(0):.6f} in force")


HEADER = ("WholeLife_KR_SEC - jongsin boheom (whole life), KRW, monthly grid, boheom nai, "
          "t = 0 the valuation date")
ANCHOR = ("M40 jongsin boheom to boheom nai 115, 20-year premium term, jeohaeji "
          "hwangeuphyeong (low surrender value), k = 0.50, cover 100,000,000 KRW, geumni "
          "hwakjeonghyeong (fixed rate) 2.50%")
REDUCTION = ("M50 jongsin boheom to boheom nai 115, 10-year premium term, jeohaeji "
             "hwangeuphyeong (low surrender value), k = 0.30, cover 1,000,000,000 KRW, "
             "geumni hwakjeonghyeong (fixed rate) 2.50%, gamaek (reduction) at year 15, "
             "buhwal (reinstatement)")


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path,
                                                                 grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed in the table and the pipeline together, every point
    projects what the committed table projects, in ``result_cf``, ``result_pols`` and
    ``result_val``, to 1e-12, and ``run_sec.py``, run beside that extract, prints the point
    without saying where it came from.  On every shipped row in force ``source_mth``
    equals ``duration_mth``, so a formula that read the one for the other would pass every
    test that leaves ``duration_mth`` as generated.  And a refusal names the extract's
    label.  The default run compares :data:`CORE_POINTS` and runs the runner and the
    refusal, and the full grid compares the other points.
    """
    extract, pipe = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract, pipe)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for key, base_key, label in zip(point_keys(model), point_keys(sec_model),
                                        _committed().index):
            if not _on_grid(grid, label):
                continue
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in ("result_cf", "result_pols", "result_val"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            del mine, base
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid != "core":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "WL-KR-0001-M84"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 84).pols_if(0)
    assert out.splitlines()[:3] == [
        HEADER,
        f"model point {label}: WL-KR-0001-M84 - {ANCHOR}",
        f"at the valuation date: in force 84 months: policy year 8, boheom nai 47, "
        f"{count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "WL-KR-0001-M911"][0]
    moved = _set("duration_mth", [last], 913)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, pipe),
                          name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 913 is at or past the end of cover, "
                 f"policy month 912")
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


def _page_tables():
    """The model's own tables, ``{file: (the committed table, its malformed cases)}``."""
    return {TABLE: (_committed(), MALFORMED),
            PIPE: (_committed_pipe(), MALFORMED_PIPE)}


def _page_folder(tmp_path, tables, drop):
    """A copy of the product directory whose own tables are the committed ones of
    ``tables`` without the columns ``drop`` names, ``{file: [column]}``, ``run_sec.py``
    beside the model; its SEC folder."""
    reduced = {file: table.drop(columns=drop.get(file, []))
               for file, (table, _) in tables.items()}
    folder = _sec_inputs(tmp_path, reduced[TABLE], reduced[PIPE])
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own tables that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name, :data:`MALFORMED`'s for the
    model point table and :data:`MALFORMED_PIPE`'s for the pipeline, each case's edit
    taking its column out of the committed file.  They are the columns the page names,
    table by table, in the file's order, and each count word of a list numbers the names
    after it there.  No formula of the model, the checks' among them, names one of them as
    a string constant, and ``run_sec.py`` names, of them, those the page says its report
    reads and no other, the page saying of each once whether the report reads it.  Read on
    the committed tables without every column the page names, the model answers every
    ``Data`` cell that takes no argument and projects its first point in force.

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


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, grid):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "jongsin boheom", the surrender forms "jeohaeji hwangeuphyeong" and their
    kin, the interest bases "geumni hwakjeonghyeong" and "geumni yeondonghyeong", the age
    basis "boheom nai", amounts in KRW, as ``run.py`` prints ``WholeLife_KR_S``.  The
    numbers are the model's.  The anchor cell, the runner's default, with its lines at the
    valuation date, each asserted whole, so that a longer number cannot pass for the one
    asserted, and its first twelve rows of cash flows, counts and values.  Point 20, the
    loan point restated in force at S's month 300, with the account and the loan it
    carries; point 23, the waiver point at 240, with the strand it carries; and point 32,
    to be issued 13 months on: each with the lines that say where its row came from and
    where it stands, which only the committed table's generator columns can say.  And, on
    the full grid, the block: a line for each of the 32 points, in table order, its first
    twelve rows, which must be the committed points' frames summed row by row, as this test
    sums them, and those frames summed into projection years, each year's count the one in
    force in its first month.  The block, the module's dearest call by default, 23.5 s,
    moved to the full grid at the C step, the default run standing past KR6's five minutes
    (KRLIB-SEC-PLAN.md §6.2, Record — M3, *Review and rework*, *Decided*); the runner's
    ``add``, which sums it, is held by default
    (:func:`test_the_runner_sums_the_block_as_groupby_does`).  Nothing else runs the runner
    on the committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER,
        f"model point 1: WL-KR-0001 (S's WL-KR-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 912 months from the valuation date (t = 0..911); cover ends at policy "
        "month 912"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    assert anchor.result_val().head(12).round(2).to_string() in out
    loan, waived = _row(sec_model, "derived", 6, 300), _row(sec_model, "derived", 7, 240)
    for point_id, lines in (
            ("20", [HEADER,
                    f"model point 20: WL-KR-0006-M300 (S's WL-KR-0006 at its month 300) - "
                    f"{ANCHOR}, policy loan at year 10",
                    f"at the valuation date: in force 300 months: policy year 26, boheom "
                    f"nai 65, {loan.pols_if(0):.6f} in force",
                    "proj_len = 612 months from the valuation date (t = 0..611); cover "
                    "ends at policy month 912",
                    f"carried in at policy month-end 300: account "
                    f"{loan.pol_val_init():,.0f} KRW, loan {loan.loan_pp_init():,.0f} KRW, "
                    f"waived 0.000000 per policy count"]),
            ("23", [HEADER,
                    "model point 23: WL-KR-0007-M240 (S's WL-KR-0007 at its month 240) - "
                    "M45 jongsin boheom to boheom nai 115, 20-year premium term, jeohaeji "
                    "hwangeuphyeong (low surrender value), k = 0.50, cover 100,000,000 "
                    "KRW, geumni hwakjeonghyeong (fixed rate) 2.50%, waiver",
                    f"at the valuation date: in force 240 months: policy year 21, boheom "
                    f"nai 65, {waived.pols_if(0):.6f} in force",
                    "proj_len = 612 months from the valuation date (t = 0..611); cover "
                    "ends at policy month 852",
                    f"carried in at policy month-end 240: account "
                    f"{waived.pol_val_init():,.0f} KRW, loan 0 KRW, waived "
                    f"{waived.pols_waived_init():.6f} per policy count"]),
            ("32", [HEADER,
                    f"model point 32: WL-KR-0010-F13 (S's WL-KR-0010, issued 13 months on) "
                    f"- {REDUCTION}",
                    "at the valuation date: to be issued at t = 13, 13 months after the "
                    "valuation date"])):
        assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    if grid == "core":
        return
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


# run_sec.py run as though it sat at /m/products/whole_life, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/whole_life/run_sec.py"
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


def _display(line):
    """``line`` with each wide character followed by a space, so that its indices are its
    display columns, as docutils measures a simple table's."""
    return "".join(ch + " " if unicodedata.east_asian_width(ch) in "WF" else ch
                   for ch in line)


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans, in display columns: a wide
    character, as each hangul syllable is, takes two (:func:`_display`).  A name is an
    identifier outside the parentheses of the column, ``mort_rate_at_age`` of
    ``mort_rate_at_age(y)``.
    """
    lines = doc.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("Notes symbol"))
    start, end = [m.span() for m in re.finditer("=+", lines[head + 1])][1]
    names = set()
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        bare = re.sub(r"\([^)]*\)", "", _display(line)[start:end])
        names.update(re.findall(r"[a-z_][a-z0-9_]*", bare))
    return names


_RULE = re.compile(r"^\s*=+(?:\s+=+)+\s*$")


def _table_overruns(doc):
    """The rows of the RST simple tables in ``doc`` that put text between two columns.

    A simple table's rule lines, runs of ``=`` apart, give its columns' spans, and a row
    whose text runs into the gap between two spans is what docutils rejects as a
    malformed table, dropping the whole table from the page.  Only the last column may run
    past its rule.  Each table runs from a rule line to the blank line that ends it, and a
    row is read in display columns, a hangul syllable taking two (:func:`_display`).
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
            row = _display(lines[i])
            taken = {j for j, ch in enumerate(row) if ch != " "}
            if not _RULE.match(lines[i]) and taken & gaps:
                found.append(lines[i].strip())
            i += 1
    return found


# What only WholeLife_KR_S's docstrings may say: a reference into its Spaces, which the
# SEC pages would link to the wrong model; its clock, t the policy month from issue, the
# 0-based policy-month index whose t = 0 is the first policy month; its months called
# periods; and its attained age and inflation read at t.
STALE = re.compile(r"~\.WholeLife_KR_S\.|policy-month index|``t = 0`` is the first policy "
                   r"month|\bperiod t\b|``x \+ t``|\(1 \+ pi\)\^t\b")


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
# Beside S: T6, result_pols, the committed rows, K14's history tests, the schedules fixed
# at issue, the decrement sum's totals and the clock of inflation.  Every test that reads S
# as shipped, swept, is in this class, whose fixture it is, so that S is closed as it ends
# (s_model).

# The K14 loan test's column: the 보험계약대출 balance of the loan point valued at 300
# written a tenth higher than S's, as though more had been drawn or the rate had run higher
# since the draw; and the 가산금리 revised at the valuation date, 2.5% where 1.5% ships
# (KRLIB-SEC-PLAN.md §6.2, *Decided* 2).
LOAN_HELD = 1.10
REVISED_SPREAD = 0.025

# The 공시이율 the K14 account test revises at the valuation date, 3.5% where the
# 금리연동형 point was declared 2.75%; and the 부활 and 납입면제 rates the pipeline and
# strand tests set there.
REVISED_DECL = 0.035
REVISED_REINSTATE = 0.3
REVISED_WAIVER = 0.01

# The S points and months restated by the count-issued test: the waiver point at 120,
# committed point 22, whose strand is carried, and the 감액 point at 179, committed point
# 29, whose pipeline is.
ISSUED_TWICE = ((7, 120), (10, 179))


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, K14's history tests, the
    schedules fixed at issue, the decrement sum's totals and inflation: the tests that read
    ``s_model``."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` and ``reinstate_pipeline_sec.csv`` are what
        WholeLife_KR_S and its table generate today.

        Every row and column, the text cells, the three opening-state columns, the three of
        the basis and the pipeline's lags included: an edit to an S row the table copies or
        derives from, or to an S formula a row's state is read from, fails here until
        ``python tools/gen_sec_points.py WholeLife_KR_SEC`` regenerates them, in the same
        commit.  Text and integers compare exactly, and a float by its value, to 1e-12,
        because the text the writer picks for a computed float depends on the platform's
        parser (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_the_generator_counts_as_s_counts(self, s_model, tmp_path):
        """Generated from S counting 2 policies issued on a point, the counted columns are
        twice S's at 1, and the per-policy ones the same.

        S counts 1.0 issued on every shipped point, so a generator that wrote a count, the
        waived strand or the pipeline's lives read per policy, or an account or a loan
        scaled by the count, would match every committed row.  Here S's points of
        :data:`ISSUED_TWICE` count 2.0 issued, in a copy of S's table, and their rows
        restated at the same months are generated from it and from the committed S: their
        ``policy_count``, ``pols_waived_init`` and pipeline lives are twice the committed
        S's, and their account, loan and basis the same, bit for bit, a count of 2 scaling
        S's numbers exactly.
        """
        points = [point for point, _ in ISSUED_TWICE]
        table = _s_table().loc[points].assign(pols_if_init=2.0)
        twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                              name=_name("issued_twice"))
        try:
            spec = dataclasses.replace(SPEC, derived=ISSUED_TWICE, future=())
            rows = {}
            for key, s in (("one", s_model), ("two", twice)):
                table, companions = build_sec_table(spec, s)
                pipe = companions[PIPE]
                for point, month in ISSUED_TWICE:
                    policy = _s_table().at[point, "policy_id"]
                    row = table[(table["source_policy_id"] == policy)
                                & (table["source_mth"] == month)].iloc[0]
                    own = pipe[pipe["point_id"] == row["point_id"]]
                    rows[key, point] = (row, own.sort_values("lag"))
        finally:
            _release_all(twice)
            twice.close()
        for point, _ in ISSUED_TWICE:
            (one, pipe_one), (two, pipe_two) = rows["one", point], rows["two", point]
            assert two["policy_count"] == 2.0 * one["policy_count"] > 0.0, point
            assert two["pols_waived_init"] == 2.0 * one["pols_waived_init"], point
            for column in ("pol_val_init", "loan_pp_init", *BASIS):
                assert two[column] == one[column], (point, column)
            assert list(pipe_two["pols_lapse_init"]) == list(
                2.0 * pipe_one["pols_lapse_init"]), point
        assert rows["one", 7][0]["pols_waived_init"] > 0.0
        assert len(rows["one", 10][1]) == 12
        assert (rows["one", 10][1]["pols_lapse_init"] > 0.0).all()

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

    @pytest.mark.parametrize("grid", GRIDS)
    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model, grid):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of
        itself, so each committed row is compared with its S point frame by frame and cell
        by cell, at the shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item
        11): the derived rows from their months, and the row issued 13 months on from S's
        issue month, all to 1e-9 relative with no absolute floor but on the residuals,
        every cell but those expense inflation moves (:func:`_continues_s`), which the
        inflation test holds.  :data:`CORE_POINTS` by default, and the others with the full
        grid.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found, compared = [], 0
        for point_id in table.index:
            if table.at[point_id, "row_kind"] == "twin":
                continue
            if not _on_grid(grid, point_id):
                continue
            month = int(table.at[point_id, "source_mth"])
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), _point(sec_model, point_id), month)]
            compared += 1
        assert compared and not found, found[:20]

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_the_loan_balance_is_read_from_the_model_point(self, sec_model, s_model,
                                                           tmp_path):
        """The 보험계약대출 balance is history, read and not recomputed (UKLIB-SEC-PLAN.md
        K14; KRLIB-SEC-PLAN.md §6.2, *Decided* 2).

        ``WholeLife_KR_S`` rebuilds the balance from issue, drawing it off the value at the
        draw month and compounding it at the 가산금리 of its References, so a model that
        did the same would pass the splice, since S and the splice rebuild alike.  But the
        balance is what the policyholder drew and owes, and the rate it ran at was the rate
        of each year, which a 가산금리 revised since would not rebuild.  So the loan point
        valued at 300 opens with S's balance there, and from it on its balance compounds at
        the point's loan rate; written :data:`LOAN_HELD` times S's, it compounds from that,
        and its death claims are settled net of it; and with its 가산금리 revised at the
        valuation date to :data:`REVISED_SPREAD`, the balance at ``t = 0`` is the one
        carried, the new rate running from it on, where S at that rate from issue carries a
        larger one.  Each reader of the balance is held to the written one: the death and
        the surrender claims, each net of it, and ``result_val``'s loan column.
        """
        row = _label(_committed(), "derived", 6, 300)
        p, s = _point(sec_model, row), _point(s_model, 6)
        assert p.loan_pp_init() == pytest.approx(s.loan_pp(300), rel=1e-12)
        assert p.loan_pp_init() > 0.0
        assert p.loan_pp(312) == pytest.approx(s.loan_pp(312), rel=1e-12)
        held = LOAN_HELD * p.loan_pp_init()
        model = _read_edited(tmp_path / "held", _set("loan_pp_init", [row], held))
        try:
            q = _point(model, row)
            assert q.loan_pp(300) == held
            assert q.loan_pp(301) == held * (1.0 + q.loan_int_rate_mth())
            assert q.claims(0, _code(q, "DEATH")) == max(
                q.sum_assured_at(0) - held, 0.0) * q.pols_death(0)
            assert q.claims(0, _code(q, "LAPSE")) == max(
                q.cv_pp(301) - held, 0.0) * q.pols_surr(0)
            assert q.result_val()["loan_pp"].iloc[0] == held
            assert q.pols_if(0) == p.pols_if(0)
            del q
        finally:
            _release_all(model)
            model.close()
        model = _read_edited(tmp_path / "spread",
                             _set("loan_spread", [row], REVISED_SPREAD))
        s_revised = mx.read_model(model_path(TWIN), name=_name("spread_s"))
        try:
            q = _point(model, row)
            rate = (1.0 + q.acc_int_rate() + REVISED_SPREAD) ** (1.0 / 12.0) - 1.0
            assert q.loan_pp(300) == p.loan_pp_init()
            assert q.loan_pp(301) == p.loan_pp_init() * (1.0 + rate)
            s_revised.Projection.loan_spread = REVISED_SPREAD
            assert _point(s_revised, 6).loan_pp(300) > 1.05 * p.loan_pp_init()
            del q
        finally:
            for each in (s_revised, model):
                _release_all(each)
                each.close()

    def test_the_rate_linked_account_is_read_from_the_model_point(self, sec_model,
                                                                  s_model, tmp_path):
        """The 금리연동형 account is history, read and not recomputed (K14; §6.2, *Decided*
        1).

        ``WholeLife_KR_S`` accrues the account from issue at the declared rate it reads,
        held flat, so a model that did the same would pass the splice.  But the 공시이율 is
        declared each month and revised, and the account a policy holds accrued at each
        month's: no prospective value gives it, and ``proj_len()`` reads it as carried.  So
        the 금리연동형 point valued at 240 opens with S's account there; with its declared
        rate revised at the valuation date to :data:`REVISED_DECL`, the account at
        month-end 240 is the one carried, and the next month-end accrues from it at the new
        rate, ``((V + 0) (1 + j') - q SA) / (1 - q)``, past its 납입기간; where S declared at
        that rate from issue holds another account.  Each reader of the account is held to
        the one carried: the payable value, the 표준형's past its surrender charge, the
        surrender claim net of the loan, and ``result_val``'s account.
        """
        row = _label(_committed(), "derived", 9, 240)
        p, s = _point(sec_model, row), _point(s_model, 9)
        assert p.pol_val_init() == pytest.approx(s.pol_val_base_pp(240), rel=1e-12)
        assert p.int_basis() == "linked" and p.acc_int_rate() == p.decl_rate()
        model = _read_edited(tmp_path / "sec", _set("decl_rate", [row], REVISED_DECL))
        s_table = _s_table().loc[[9]].assign(decl_rate=REVISED_DECL)
        s_revised = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                              model_points=s_table), name=_name("decl_s"))
        try:
            q = _point(model, row)
            v, j = p.pol_val_init(), (1.0 + REVISED_DECL) ** (1.0 / 12.0) - 1.0
            m = q.mort_rate_mth_at(240)
            assert q.pol_val_base_pp(240) == v
            assert q.pol_val_base_pp(241) == pytest.approx(
                (v * (1.0 + j) - m * q.sum_assured()) / (1.0 - m), rel=1e-12)
            # Each reader of the account: the 표준형 value past its surrender charge, the
            # surrender claim and result_val's account, each from the account carried.
            assert q.cv_pp(241) == q.pol_val_base_pp(241) == q.result_val()[
                "pol_val_pp"].iloc[0]
            assert q.claims(0, _code(q, "LAPSE")) == max(
                q.cv_pp(241) - q.loan_pp(240), 0.0) * q.pols_surr(0)
            assert all(q.cells[check]() is True for check in CHECK_CELLS)
            other = _point(s_revised, 9).pol_val_base_pp(240)
            assert abs(other / v - 1.0) > 0.05
            del q
        finally:
            for each in (s_revised, model):
                _release_all(each)
                each.close()

    def test_the_waived_strand_is_read_from_the_model_point(self, sec_model, s_model,
                                                            tmp_path):
        """The policies whose premium is waived entering the valuation month are the
        point's (K14; D6).

        The waiver point valued at 120 opens with S's waived strand there, and its chain
        goes on as S's from month 120.  Written 0.1, which no incidence rate gives in ten
        years, the strand is 0.1 at ``t = 0``, the premium is collected from the paying
        strand alone, unchanged, the count is the paying strand and the 0.1, and the chain
        goes on from it: ``(0.1 + entrants) (1 - q^m) (1 - w^m)``.  And with the incidence
        raised at the valuation date the opening strand is unmoved: the months already run
        keep theirs.
        """
        row = _label(_committed(), "derived", 7, 120)
        p, s = _point(sec_model, row), _point(s_model, 7)
        assert p.pols_waived(0) == pytest.approx(s.pols_waived(120), rel=1e-12)
        assert p.pols_waived(0) > 0.0
        assert p.pols_waived(10) == pytest.approx(s.pols_waived(130), rel=1e-12)
        model = _read_edited(tmp_path / "held", _set("pols_waived_init", [row], 0.1))
        try:
            q = _point(model, row)
            assert q.pols_waived(0) == 0.1
            assert q.premiums(0) == p.premiums(0)
            assert q.pols_if(0) == pytest.approx(p.policy_count() + 0.1, rel=1e-15)
            assert q.pols_waived(1) == (
                (0.1 + q.pols_waiver(0)) * (1.0 - q.mort_rate_mth(0))
                * (1.0 - q.lapse_rate_mth(0)))
            del q
        finally:
            _release_all(model)
            model.close()
        model = _read_edited(tmp_path / "incidence",
                             _set("waiver_rate", [row], REVISED_WAIVER))
        try:
            q = _point(model, row)
            assert q.pols_waived(0) == p.pols_waived(0)
            assert q.pols_waived(1) > p.pols_waived(1)
            del q
        finally:
            _release_all(model)
            model.close()

    def test_the_pipeline_is_measured_at_the_valuation_instant(self, sec_model, s_model,
                                                               tmp_path):
        """The committed pipeline is S's lapses of the twelve months before the valuation
        date, and a 부활 rate changed at the valuation date reaches back over no month
        (K14; D6; KRLIB-SEC-PLAN.md §6.2, *Decided* 5).

        The 감액 point valued at 179 opens with S's lapses of each of its last twelve
        months, lag ``k`` S's ``pols_lapse(179 - k)``, counted as S counts its policies,
        and its 부활 of the first twelve months are S's, a share of them each; from
        ``t = 12`` on, its own lapses return.  The lapses are history, not reinstatements
        already decided: with ``reinstate_rate`` raised from 0.2 to
        :data:`REVISED_REINSTATE` at the valuation date, the pipeline is the same lives, and
        each returns at the new rate, where a pipeline held as the 부활 to come would return
        them at the old.
        """
        row = _label(_committed(), "derived", 10, 179)
        p, s = _point(sec_model, row), _point(s_model, 10)
        for k in range(1, 13):
            assert p.pols_lapse_init(k) == pytest.approx(s.pols_lapse(179 - k),
                                                         rel=1e-12), k
        for t in (0, 5, 11, 12, 20):
            assert p.pols_reinstate(t) == pytest.approx(s.pols_reinstate(179 + t),
                                                        rel=1e-12), t
        model = _read_edited(tmp_path, _set("reinstate_rate", [row], REVISED_REINSTATE))
        try:
            q = _point(model, row)
            for k in range(1, 13):
                assert q.pols_lapse_init(k) == p.pols_lapse_init(k), k
            for t in (0, 5, 11):
                assert q.pols_reinstate(t) == REVISED_REINSTATE * p.pols_lapse_init(12 - t)
            assert q.pols_reinstate(12) == REVISED_REINSTATE * q.pols_lapse(0)
            del q
        finally:
            _release_all(model)
            model.close()

    def test_the_basis_fixed_at_issue_is_the_point_s_own(self, tmp_path):
        """The 예정이율, the 최저보증이율 and the 가산금리 are each point's, read from its
        columns (KRLIB-SEC-PLAN.md §6.2, I3; §9 item 11).

        ``WholeLife_KR_S`` holds each as a Reference, one value for the block, which is
        right for one vintage of contracts and wrong for a block of several.  Here each is a
        column, and a point carrying another value projects what ``WholeLife_KR_S``
        projects with its Reference set to that value: beside the anchor cell at the
        shipped 2.5%, a copy of it issued at 3.5%; the 금리연동형 point with a floor of 3%,
        above its declared 2.75%, the floor binding; and the loan point at a 가산금리 of
        2.5%; each the S point under the Reference, in every report, bit for bit, in one
        block with the shipped twins.
        """
        committed = _committed()
        twins = committed[committed["row_kind"] == "twin"]
        top = committed.index.max()
        cases = {top + 1: (1, "prem_int_rate", 0.035),
                 top + 2: (9, "min_guar_rate", 0.03),
                 top + 3: (6, "loan_spread", 0.025)}
        rows = [twins]
        for label, (point, column, value) in cases.items():
            row = twins.loc[[point]].assign(**{column: value})
            row.index = pd.Index([label], name="point_id")
            rows.append(row)
        model = mx.read_model(_sec_inputs(tmp_path, pd.concat(rows),
                                          _committed_pipe().iloc[0:0]),
                              name=_name("vintages"))
        try:
            for label, (point, ref, value) in cases.items():
                s = mx.read_model(model_path(TWIN), name=_name("vintage_s"))
                try:
                    setattr(s.Projection, ref, value)
                    mine, theirs = _point(model, label), _point(s, point)
                    for report in ("result_cf", "result_val"):
                        assert frame_mismatches(theirs.cells[report](),
                                                mine.cells[report](), rtol=0,
                                                atol=0) == [], (label, report)
                    assert getattr(mine, ref)() == value
                    del mine, theirs
                finally:
                    _release_all(s)
                    s.close()
            shipped = mx.read_model(model_path(TWIN), name=_name("vintage_shipped"))
            try:
                assert frame_mismatches(_point(shipped, 1).result_cf(),
                                        _point(model, 1).result_cf(), rtol=0, atol=0) == []
            finally:
                _release_all(shipped)
                shipped.close()
        finally:
            _release_all(model)
            model.close()

    # ---------------------------------------------------------------------------
    # The valuation month, and the schedules fixed at issue

    def test_an_event_in_the_valuation_month_is_month_0_s(self, sec_model, s_model):
        """An event that falls in the valuation month is the projection's first (D6).

        The opening state is measured before any month-0 event, and each is made at the
        valuation date's References and tables, as on a point issued then
        (USLIB-SEC-PLAN.md D6, precised at its M7).  So the loan point valued at its draw
        month, 108, carries no balance, and draws at ``t = 0`` what S draws there, 80% of
        the value at month-end 108; the 무해지 point valued at its draw month, inside its
        납입기간, draws nothing, its value being 0; the 감액 point valued at 179 pays S's
        reduction at ``t = 0`` and holds half its cover from ``t = 1`` on; and
        the bonus point valued at 83 lapses at S's spiked rate at ``t = 0``, its bonus
        credited at month-end 84.
        """
        loan, s6 = _row(sec_model, "derived", 6, 108), _point(s_model, 6)
        assert loan.loan_pp_init() == 0.0 == loan.loan_pp(108)
        assert loan.loan_draw(108) > 0.0
        assert loan.loan_draw(108) == pytest.approx(s6.loan_draw(108), rel=1e-12)
        assert loan.loan_draw(108) == pytest.approx(0.8 * loan.cv_pp(108), rel=1e-12)
        assert loan.loan_pp(109) == pytest.approx(s6.loan_pp(109), rel=1e-12)
        nil = _row(sec_model, "derived", 3, 108)
        assert nil.cv_pp(108) == 0.0 == nil.loan_draw(108) == nil.loan_pp(109)
        cut, s10 = _row(sec_model, "derived", 10, 179), _point(s_model, 10)
        reduction = _code(cut, "REDUCTION")
        assert cut.claims(0, reduction) > 0.0
        assert cut.claims(0, reduction) == pytest.approx(s10.claims(179, "REDUCTION"),
                                                         rel=1e-12)
        assert (cut.sum_assured_at(0), cut.sum_assured_at(1)) == (1e9, 5e8)
        bonus, s8 = _row(sec_model, "derived", 8, 83), _point(s_model, 8)
        assert bonus.lapse_rate_mth(0) == s8.lapse_rate_mth(83) > 0.3
        assert bonus.bonus_pp(84) == s8.bonus_pp(84) > 0.0 == bonus.bonus_pp(83)

    def test_the_schedules_fixed_at_issue_are_derived_from_issue(self, sec_model, s_model,
                                                                 tmp_path):
        """The premiums paid, the 유지보너스 and the surrender charge need no column: each is a
        schedule fixed at issue (KRLIB-SEC-PLAN.md §6.2, *Decided* 4).

        ``WholeLife_KR_S`` sums the premiums paid month by month from issue, and the bonus
        and the 해약공제액 are closed forms of them and of the policy month.  On the bonus
        point valued at 85, past its 7년납, the premiums paid at every month-end of its
        frame are S's, the same floats in the same order, and so is its bonus; on the 감액
        point valued at 191, the premiums paid before and after its 감액 are S's; and on
        the anchor cell valued at 15 the surrender charge running off is S's.  Written at
        another annual premium, the bonus point's premiums paid are 84 months of it, and
        its bonus a share of them, where a column of premiums paid would not follow the
        premium the point carries.
        """
        bonus, s8 = _row(sec_model, "derived", 8, 85), _point(s_model, 8)
        ends = range(85, bonus.end_mth() + 1)
        assert [bonus.cum_prem_pp(d) for d in ends] == [s8.cum_prem_pp(d) for d in ends]
        assert [bonus.bonus_pp(d) for d in ends] == [s8.bonus_pp(d) for d in ends]
        cut, s10 = _row(sec_model, "derived", 10, 191), _point(s_model, 10)
        ends = range(191, cut.end_mth() + 1)
        assert [cut.cum_prem_pp(d) for d in ends] == [s10.cum_prem_pp(d) for d in ends]
        early, s1 = _row(sec_model, "derived", 1, 15), _point(s_model, 1)
        ends = range(15, 100)
        assert [early.surr_chg_pp(d) for d in ends] == [s1.surr_chg_pp(d) for d in ends]
        assert early.surr_chg_pp(84) == 0.0 < early.surr_chg_pp(83)
        row = _label(_committed(), "derived", 8, 85)
        model = _read_edited(tmp_path, _set("premium_annual", [row], 7000000))
        try:
            q = _point(model, row)
            assert q.cum_prem_pp(85) == pytest.approx(84 * 7000000 / 12.0, rel=1e-14)
            assert q.bonus_pp(85) == pytest.approx(0.138 * q.cum_prem_pp(84), rel=1e-15)
            del q
        finally:
            _release_all(model)
            model.close()

    def test_the_decrement_sum_runs_on_left_to_right_totals(self, sec_model):
        """The decrement sum's two totals are left-to-right sums from ``t_entry()``, bit for
        bit (KRLIB-SEC-PLAN.md §6.2, *Decided* 6's alternative).

        ``WholeLife_KR_S``'s residual re-adds the history at every month with ``sum``, which
        modelx holds in memory as the square of the frame.  Here ``pols_exit_cum(t)`` and
        ``pols_reinstate_cum(t)`` carry the totals, one cell a month, each month's added to
        the total before it.  On every committed point, at every month of its frame, each
        is, by ``float.hex``, the sum of the month's terms from ``t_entry()``, the exits
        from it and the 부활 from the month after it, added left to right as ``sum`` adds
        on Python 3.11, and the residual is formed from them in ``WholeLife_KR_S``'s order.
        A total kept another way, compensated or re-added, would part from them in their
        last bits; on Python 3.12 and later ``sum`` compensates, and
        ``test_model_conventions_kr`` holds the twins' residuals to S's at its floor there.
        """
        for key, point_id in zip(point_keys(sec_model),
                                 sec_model.Data.model_point_table().index):
            p = projection(sec_model, key)
            entry, exits, back = p.t_entry(), 0.0, 0.0
            for t in range(entry, p.proj_len()):
                exits = exits + (p.pols_death(t) + p.pols_lapse(t))
                back = back + p.pols_reinstate(t + 1)
                assert p.pols_exit_cum(t).hex() == exits.hex(), (point_id, t)
                assert p.pols_reinstate_cum(t + 1).hex() == back.hex(), (point_id, t)
                resid = (p.pols_if(entry) + back - exits) - p.pols_if(t + 1)
                assert p.check_decrement_sum_resid(t).hex() == resid.hex(), (point_id, t)

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance is in valuation-date won, for every point alike (D7).

        At the shipped 2%, the factor at ``t`` is ``1.02^(t // 12)`` on every point,
        whatever its duration, stepping on the valuation date's anniversaries.  So the
        anchor cell valued at 84 pays S's month-``84 + t`` maintenance per policy deflated
        by the inflation S had applied by then, ``1.02^(t // 12 - (84 + t) // 12)``, and the
        감액 point issued 13 months on pays S's maintenance a year of inflation earlier than
        S's issue month would: its factor at ``t`` is ``1.02^(t // 12)``, where S's at
        ``t - 13`` is ``1.02^((t - 13) // 12)``.  The share of the premium and acquisition
        are not inflated on either.  This is the only test that sees inflation run on the
        policy clock: the splice sets the rate to 0, and on a point issued at ``t = 0`` the
        clocks agree.
        """
        assert sec_model.Projection.inflation_rate == INFLATION
        p, s = _row(sec_model, "derived", 1, 84), _point(s_model, 1)
        fut = _row(sec_model, "future", 10, -13)
        for t in (0, 11, 12, 30):
            assert p.inflation_factor(t) == fut.inflation_factor(t) == (
                1 + INFLATION) ** (t // 12)

        def maint(proj, t):
            return proj.expenses(t) - proj.expense_maint_prem_rate * proj.premiums(t)

        for t in range(p.proj_len()):
            assert maint(p, t) == pytest.approx(
                maint(s, 84 + t) * (1 + INFLATION) ** (t // 12 - (84 + t) // 12),
                rel=1e-12), t
        s10 = _point(s_model, 10)
        for t in range(14, fut.proj_len()):
            mine = maint(fut, t) / fut.pols_if(t)
            want = maint(s10, t - 13) / s10.pols_if(t - 13)
            assert mine == pytest.approx(
                want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only WholeLife_KR_S is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table, the
        pipeline and the 부활.  The symbol map in it maps every cell running in force adds,
        which are exactly the cells ``WholeLife_KR_S`` lacks, the three of the basis among
        them, and names nothing the model lacks: every name in it is a cell or a Reference.
        No row of a simple table in any docstring puts text between two of its columns
        (:func:`_table_overruns`), which would drop the table from the rendered page.  And
        no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, PIPE, "부활"):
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
        assert not stale, f"docstrings that describe WholeLife_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added,
        the pipeline's: an edit to a table reaches both models, and the two can never drift
        apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "reinstate_pipeline_file": PIPE}


# ---------------------------------------------------------------------------
# The representation: what the C step changed, held in modelx
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing and a
# kind are int codes, and the claims total is a code of its own (R9, R12); and the one sum
# WholeLife_KR_S takes with Python's sum, the claims total, is written out as the loop sum
# runs.  These tests hold the representation in modelx, with no compiler, in seconds: the
# compiled section after the fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The claims total sums its kinds as WholeLife_KR_S's sum() does, written out, so it
# is S's bits only where sum() compensates.  Python 3.11's sum() adds left to right, and
# there S's total parts from this one in a month all three kinds are paid: the bit tests
# hold the rest and skip the bits there, with this reason.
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


# A point on which a total added left to right parts from S's, of the test's own making,
# since none of the committed points, the twins and the variants is one (JPLIB-SEC-PLAN.md
# §4, *Decided at the reviews of M10, M4 and Term's pool* and *at the review of M5*): S
# point 10, the 감액 point, at 153 policies, under a point_id of its own.  In its 감액
# month, t = 179, its three kinds are paid together, about 47,408,123, 138,127,251 and
# 25,334,217,970 won, and sum in S's order to 25,519,753,343.15504 and left to right to
# 25,519,753,343.155037.  One count in 269 tried from 0.125 to 199 parts so (M4).
PLAIN_POINT, PLAIN_COUNT = 19, 153.0

# A row on which the claims total's order shows, of the test's own making (M4's review,
# finding 1; JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*): the compensated loop's
# total is fl(s + fl(e1 + e2)), s the plain sum and e1, e2 its two additions' exact errors,
# the same in every order wherever e1 + e2 is a float, and so it parts only where a kind
# lies near or below half an ulp of the total, beside a rounding tie, which random draws
# of three terms meet about once in 2**52 (none of the 6,400,000 drawn at M4).  S point
# 10's twin, issued at the valuation date, at a 부활 rate one float pair below 1, 1 - 2**-52,
# which pandas' default parser reads exactly (1 - 2**-53 it reads as 1.0), so that one ulp
# of the month's lapses goes unreinstated and is paid; at a 감액 share of
# 1.3235352765795051e-19; on a lapse table whose flat basis is 0.12% in all three columns:
# each a value Data accepts.  In its 감액 month, ORDER_MTH, the death claim is ₩505,555.56,
# 0x1.edb4e3df2c748p+18, the lapses' 0x1.11c1d79e7e73fp-36 and the 감액's
# 0x1.3b8f8a1860630p-34, and the loop gives 0x1.edb4e3df2c749p+18 in S's order, S's own
# claims(179), and 0x1.edb4e3df2c74ap+18 reversed.  Its frame is ORDER_LEN months.
ORDER_ROW = {"reinstate_rate": 1.0 - 2.0 ** -52, "reduce_frac": 1.3235352765795051e-19}
ORDER_FLAT, ORDER_MTH, ORDER_LEN = 0.0012, 179, 792


def _order_flat(table):
    """*lapse_table.csv* with its flat basis's three rates at :data:`ORDER_FLAT`."""
    table = table.copy()
    table.loc[table["lapse_basis"] == "flat",
              ["first_year_rate", "completion_rate", "ultimate_rate"]] = ORDER_FLAT
    return table


def _order_models(tmp_path):
    """S on its point 10 and SEC on that point's committed twin, each at
    :data:`ORDER_ROW` and on :func:`_order_flat`'s lapse table, read from copies: ``(s,
    sec)``, both for the caller to release and close."""
    twin = _label(_committed(), "twin", 10, 0)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[10]].assign(**ORDER_ROW),
                                  edits={LAPSE: _order_flat}), name=_name("order_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec",
                                    _committed().loc[[twin]].assign(**ORDER_ROW),
                                    _committed_pipe().iloc[0:0], {LAPSE: _order_flat}),
                        name=_name("order"))
    return s, sec


def _variant_twins(tmp_path, edits=None):
    """S on its table with the :data:`VARIANTS` and :data:`PLAIN_POINT` appended, read from
    a copy, and SEC on the twins the generator builds of it, each S point's issued at the
    valuation date under its own ``point_id``, the other inputs changed by ``edits`` in
    both, as :func:`kr_sec_support.temp_inputs` takes them: ``(s, sec)``, both for the
    caller to release and close."""
    table = _s_table_with_variants()
    plain = table.loc[[10]].assign(pols_if_init=PLAIN_COUNT, policy_id="WL-KR-9019")
    plain.index = pd.Index([PLAIN_POINT], name="point_id")
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=pd.concat([table, plain]), edits=edits),
                      name=_name("twins_s"))
    spec = dataclasses.replace(SPEC, derived=(), future=())
    twins, companions = build_sec_table(spec, s)
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, companions[PIPE], edits),
                        name=_name("twins"))
    return s, sec


def test_the_all_total_is_s_total_bit_for_bit(sec_model, tmp_path):
    """``claims(t, ALL)`` is ``WholeLife_KR_S``'s ``claims(t)``, its ``sum``, to the last
    bit.

    S totals its three kinds with Python's ``sum``, which compensates from Python 3.12, and
    in a 감액 month all three are paid, the death claim, the lapse's value and the 감액
    proceeds, where a total added left to right can part from ``sum``'s in its last bit
    (KRLIB-SEC-PLAN.md §6.2, *C*, *Sums*).  So the total here is ``sum``'s loop written out
    (``Projection.claims``, USLIB-SEC-PLAN.md R12).  First what rests on no ``sum``: in
    every month of every committed point's frame and the month after it, and of every twin
    of S's points, of the eight variants and of :data:`PLAIN_POINT`
    (:func:`_variant_twins`), every kind is 0 or more, the kinds non-zero together are
    counted, and the total is compared by ``float.hex`` with the row's own three kinds added
    as ``sum`` adds them from 3.12, written out in this test (:func:`_compensated`): three
    non-zero in some month, a 감액 month, and two in others, which is asserted, so that the
    count is no vacuous one.  On :data:`PLAIN_POINT`'s twin, in its 감액 month, the three
    kinds added left to right must part from the total, so that a total so written fails
    here.  And on :data:`ORDER_ROW`, the order row (:func:`_order_models`), whose every
    month is held as the rest's, accepted with every check True, the three kinds are
    each above 0 in its 감액 month, :data:`ORDER_MTH`, the total is the kinds in S's order
    added as ``sum`` adds them, and the kinds reversed must part from it, so that a loop
    run in another order fails here (M4's review, finding 1, which found the order shown on
    this accepted row where 6,400,000 random triples drawn at M4 had shown it nowhere).
    Then, where ``sum()`` compensates, the total on every twin and on the order row is
    compared with S's ``claims(t)`` itself by ``float.hex``, and a plain sum of S's three
    kinds must part from S's total in some month of the twins, so that the comparison can
    fail.  T1 compares the totals to 1e-9; this compares their bits.

    On Python 3.11 (:data:`SUM_COMPENSATES`) S's ``sum`` adds left to right and parts from
    this model's total where the three kinds part so: there the count and the total
    against its row's own kinds are held, and the twins' bits skip, naming Python 3.11
    (:data:`SUM_311`).
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS]
    assert kinds == list(range(3)) and total == 3, (kinds, total)
    found, counts, parted = [], {n: 0 for n in range(4)}, 0
    s, sec = _variant_twins(tmp_path)
    order_s, order = _order_models(tmp_path / "order")
    try:
        for model in (sec_model, sec, order):
            table = model.Data.model_point_table()
            for key, label in zip(point_keys(model), table.index):
                p = projection(model, key)
                for t in range(p.proj_len() + 1):
                    values = [p.claims(t, kind) for kind in kinds]
                    counts[sum(v != 0.0 for v in values)] += 1
                    if not all(v >= 0.0 for v in values):
                        found.append(f"{model.name} point {label}, t = {t}: a kind below "
                                     f"0, {values!r}")
                    if p.claims(t, total).hex() != float(_compensated(values)).hex():
                        found.append(f"{model.name} point {label}, t = {t}: "
                                     f"{p.claims(t, total)!r}, the kinds' sum "
                                     f"{_compensated(values)!r}")
                    if model is sec and label == PLAIN_POINT and t == 179:
                        parted = float(_plain(values)) != p.claims(t, total)
                        assert sum(v != 0.0 for v in values) == 3, values
                if model is sec:
                    _release(model, key)
        assert counts[3] > 0 and counts[2] > 0, counts
        assert not found, found[:10]
        assert parted, "a plain sum of the kinds does not part on PLAIN_POINT's 감액 month"
        op = projection(order, point_keys(order)[0])
        assert op.proj_len() == ORDER_LEN and all(op.cells[check]() is True
                                                  for check in CHECK_CELLS)
        values = [op.claims(ORDER_MTH, kind) for kind in kinds]
        have = op.claims(ORDER_MTH, total)
        assert all(v > 0.0 for v in values), values
        assert have.hex() == float(_compensated(values)).hex(), (have, values)
        assert float(_compensated(values[::-1])).hex() != have.hex(), (have, values)
        _hold_the_sums_bits()
        bits, plain = [], 0
        table = sec.Data.model_point_table()

        def rows():
            for key, label in zip(point_keys(sec), table.index):
                yield projection(sec, key), _point(s, label), label, key
            yield op, _point(order_s, 10), "the order row", None

        for p, sp, label, key in rows():
            for t in range(sp.proj_len()):
                want = sp.claims(t)
                if p.claims(t, total).hex() != float(want).hex():
                    bits.append(f"point {label}, t = {t}: {p.claims(t, total)!r}, S "
                                f"{want!r}")
                if key is not None:
                    plain += float(_plain(sp.claims(t, kind) for kind in KINDS)) != want
            if key is not None:
                _release(sec, key)
        assert not bits, bits[:10]
        assert plain > 0, "a plain sum of S's kinds parts from S's total in no month"
    finally:
        for model in (sec, s, order, order_s):
            _release_all(model)
            model.close()


# The death claim past the largest float: S point 1 and its twin at a count of 1e305, which
# Data accepts, every other column as committed, so that the deaths times the sum assured
# pass the largest float in every month (JPLIB-SEC-PLAN.md §4, *Decided at the review of
# M8*: a total's compensation is held at an infinite total).
INFINITE_COUNT = 1e305


def _infinite_total_row():
    """S point 1's twin at :data:`INFINITE_COUNT`, as committed but for its count, and an
    empty pipeline: ``(table, pipe)``."""
    return (_committed().loc[[1]].assign(policy_count=INFINITE_COUNT),
            _committed_pipe().iloc[0:0])


def test_the_all_total_is_s_total_at_an_infinite_total(tmp_path):
    """Where the death claim passes the largest float, ``claims(t, ALL)`` is
    ``WholeLife_KR_S``'s ``claims(t)``, an infinity, in every month.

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


# Each value a decoded column can hold, and each int column written as a float, as (the S
# point, the columns it changes): both sexes, both interest bases and both lapse bases, the
# female carrying the premium S's own loading rule gives it, as VARIANTS' 18 does; and the
# issue age, a premium term, the 전기납's 0, the loan's year and the 감액's, written as
# floats, as an extract may write a whole number.
DECODED = [
    (1, {"sex": "M"}), (10, {"sex": "F", "premium_annual": 49538226}),
    (1, {"int_basis": "fixed"}), (9, {"int_basis": "linked"}),
    (1, {"lapse_basis": "loglinear"}), (10, {"lapse_basis": "flat"}),
    (1, {"issue_age": 40.0}), (1, {"prem_term": 20.0}), (5, {"prem_term": 0.0}),
    (6, {"loan_year": 10.0}), (10, {"reduce_year": 15.0}),
]

# The cells each decoded point is compared on: every parameterless cell the two models
# share but the reports, the checks, model_point and pols_if_init, which a twin opens at
# 0 (D4), each WholeLife_KR_S's own, which read the text or the number themselves; and the
# decodes here, each against S's reading of the text.
DECODING_CELLS = (
    "sex", "int_basis", "lapse_basis", "age_at_entry", "prem_term", "prem_period",
    "prem_period_mths", "prem_end", "omega_age", "proj_years", "proj_len", "sum_assured",
    "premium_pp", "premium_mth_pp", "prem_susp_ratio", "cv_floor_ratio", "decl_rate",
    "acc_int_rate", "acc_int_rate_mth", "mort_be_factor", "loan_util", "loan_year",
    "bonus_rate", "reduce_year", "reduce_frac", "reinstate_rate", "lapse_spike",
    "loan_int_rate", "loan_int_rate_mth", "disc_factor", "disc_factor_prem",
    "prem_int_rate_mth", "prem_net_level_pp", "prem_net_level_mth_pp", "prem_net_20yr_pp",
    "prem_gross_calc_pp", "surr_chg_cap_pp", "surr_chg_period", "surr_chg_period_mths",
    "acq_cost_pp", "comm_init_pp")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_linked": lambda s: s.int_basis() == "linked",
           "lapse_basis_code": lambda s: ("loglinear", "flat").index(s.lapse_basis())}
LAPSE_PARAMS = ("first_year_rate", "completion_rate", "ultimate_rate")


def test_every_decode_is_wholelife_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``WholeLife_KR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels, the terminal
    age and the pricing basis among them; each decode of :data:`DECODES` is S's comparison
    of the text, as an int or a bool; each number S reads with ``int``, the issue age, the
    premium term, the loan's year and the 감액's, written as a float, is S's ``int`` of its
    column; the sex's row of the mortality array, ``sex_code()``, holds S's rate for that
    sex at every age of the table, at the age less the table's first, so that
    ``mort_rate_at_age`` and ``annuity_due_20yr`` read S's rates at every age; and the
    basis's row of the lapse array, ``lapse_basis_code()``, holds S's three parameters of
    that basis, in :data:`LAPSE_PARAMS`' order.  T1 and the splice see these through the
    cells that use them, at the values their points carry; this sees every value, on its
    own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"WL-KR-8{i:03d}")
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
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, companions[PIPE]),
                            name=_name("decoded"))
        mort, lapse = s.Data.mort_table(), s.Data.lapse_table()
        rates, params = sec.Data.mort_table_array(), sec.Data.lapse_table_array()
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
            for a in range(first, last + 1):
                want = mort.loc[(sp.sex(), a), "mort_rate"]
                if rates[row, a - first] != want:
                    found.append(f"{case}: mort_rate row {row} at age {a} is "
                                 f"{rates[row, a - first]!r}, S's rate {want!r}")
            basis = p.lapse_basis_code()
            for j, column in enumerate(LAPSE_PARAMS):
                want = lapse.loc[sp.lapse_basis(), column]
                if params[basis, j] != want:
                    found.append(f"{case}: lapse row {basis} column {j} is "
                                 f"{params[basis, j]!r}, S's {column} {want!r}")
            del sp, p
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


# A pipeline younger than the 부활 window: S point 10, the 부활 point, restated at policy
# month 5, holds lags 1 to 5 of the pipeline's twelve, whose lag 6 lies inside the array's
# width, where the array holds NaN.
YOUNG_PIPE = (10, 5)
YOUNG_LABEL = 100


def _young_pipe_row():
    """The row of :data:`YOUNG_PIPE`, generated from S and without the generator's columns,
    labelled :data:`YOUNG_LABEL`, and its pipeline's rows, labelled with it: ``(row,
    pipe)``."""
    s = mx.read_model(model_path(TWIN), name=_name("young_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=(YOUNG_PIPE,), future=())
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    row = rows[rows["row_kind"] == "derived"].set_index("point_id")
    assert len(row) == 1, row
    pipe = companions[PIPE]
    pipe = pipe[pipe["point_id"] == row.index[0]].assign(point_id=YOUNG_LABEL)
    row = row.drop(columns=list(generated_columns(SPEC)))
    row.index = pd.Index([YOUNG_LABEL], name="point_id")
    return row, pipe


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is NaN, each array holds its file's numbers in their places, and each
    array's reader refuses a key outside it, by name, at both ends.

    ``Data`` tables the pipeline by point and lag, and pads what no file holds with NaN, as
    its docstring says, so that a read past a check, were one lost, would make every number
    after it NaN rather than another key's value: NaN at lag 0, past a point's last lag and
    on a point with no pipeline.  Inside, each element is the pipeline's
    ``pols_lapse_init`` at that point's position and that lag, every row of the file.  The
    mortality table's array, the lapse table's and the terminal ages pad nothing: the first
    is held from the table's first age, 15 as shipped
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`).

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its array before it reads it, at both ends, naming the point and the key: a lag the
    point's pipeline does not hold, below 1 or past its last, on a point holding the 부활
    window's twelve lags, and on one holding fewer, :data:`YOUNG_PIPE`, 5, whose lag 6
    lies inside the width, where the array holds NaN; and an attained age below the
    mortality table's first and past its last, in each of its two readers:
    ``mort_rate_at_age``, and ``annuity_due_20yr``, which reads the ages a Reference
    decides, ``surr_chg_prem_years`` set past the table's last age from the issue age, and
    on a copy of the table cut to a terminal age of 56, inside the footing of the point's
    issue age, 50, each naming the first age it lacks.
    """
    data = sec_model.Data
    first, last = data.mort_age_first(), data.mort_age_last()
    assert (first, last) == (15, OMEGA)
    rates = data.mort_table_array()
    assert rates.shape == (2, last - first + 1) and not np.isnan(rates).any()
    assert list(data.omega_age()) == [OMEGA, OMEGA]
    assert data.lapse_table_array().shape == (2, 3)
    assert not np.isnan(data.lapse_table_array()).any()
    held, ends = data.reinstate_pipeline_count(), data.reinstate_pipeline_last()
    pipe = data.reinstate_pipeline_init()
    assert pipe.shape == (len(_committed()), 13) and max(ends) == 12
    for i in range(pipe.shape[0]):
        assert np.isnan(pipe[i, 0]) and np.isnan(pipe[i, ends[i] + 1:]).all(), i
        assert not np.isnan(pipe[i, 1:ends[i] + 1]).any() and held[i] == ends[i], i
    rows = list(_committed().index)
    for _, line in _committed_pipe().iterrows():
        at = rows.index(line["point_id"])
        assert pipe[at, int(line["lag"])] == line["pols_lapse_init"], line.to_dict()
    assert sum(held) == len(_committed_pipe()) > 0
    extract, moved = _extract()
    young, young_pipe = _young_pipe_row()
    assert YOUNG_LABEL not in extract.index and len(young_pipe) == YOUNG_PIPE[1]
    extract = pd.concat([extract, young])
    moved = pd.concat([moved, young_pipe], ignore_index=True)
    full = extract.index[extract["policy_id"] == "WL-KR-0010-M179"][0]
    model = mx.read_model(_sec_inputs(tmp_path, extract, moved), name=_name("padded"))
    try:
        p, q = _point(model, full), _point(model, YOUNG_LABEL)
        position = list(extract.index).index(full)
        assert p.point_id() == full != point_keys(model)[position] + 1
        row = list(extract.index).index(YOUNG_LABEL)
        assert np.isnan(model.Data.reinstate_pipeline_init()[row, 6:]).all()
        for point, lags in ((p, (0, 13)), (q, (0, 6))):
            for lag in lags:
                _refused_exactly(lambda: point.pols_lapse_init(lag),
                                 f"point_id {point.point_id()}: {PIPE} holds no lag {lag}")
        for point, lag in ((p, 12), (q, 5)):
            want = moved.loc[(moved["point_id"] == point.point_id())
                             & (moved["lag"] == lag), "pols_lapse_init"]
            assert point.pols_lapse_init(lag) == want.item()
        for age in (first - 1, last + 1):
            _refused_exactly(lambda: p.mort_rate_at_age(age),
                             f"point_id {full}: mort_table.csv has no rate at attained "
                             f"age {age}")
        assert p.mort_rate_at_age(first) > 0.0 and p.mort_rate_at_age(last) == 1.0
        x = p.age_at_entry()
        _refused_exactly(lambda: p.annuity_due_20yr(first - 1),
                         f"point_id {full}: mort_table.csv has no rate at attained age "
                         f"{first - 1}")
        model.Projection.surr_chg_prem_years = float(last - x + 2)
        p = _point(model, full)
        _refused_exactly(lambda: p.annuity_due_20yr(x),
                         f"point_id {full}: mort_table.csv has no rate at attained age "
                         f"{last + 1}")
    finally:
        _release_all(model)
        model.close()
    cut = {MORT: _then(_dropped(lambda t: t["age"] > 56),
                       _written("mort_rate", 1.0, lambda t: t["age"] == 56))}
    model = mx.read_model(_sec_inputs(tmp_path / "cut", extract, moved, cut),
                          name=_name("padded_cut"))
    try:
        p = _point(model, full)
        _refused_exactly(lambda: p.annuity_due_20yr(p.age_at_entry()),
                         f"point_id {full}: mort_table.csv has no rate at attained age 57")
    finally:
        _release_all(model)
        model.close()


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# array and its terminal ages, asked directly, are held from the table's first age
# (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, from its first, and pads
    nothing below it, and ``Data.omega_age()`` holds each sex's terminal age as the table
    states it (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
    M8*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), the array
    is the shipped table's, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` is the
    shipped first age moved, and each terminal age the shipped one moved, an int64 past
    2**32; and the first point's frame is refused by name, its whole message held, by
    ``proj_len``, which reads the terminal age against ``omega_age_max`` before any rate.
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
        assert list(data.omega_age()) == [OMEGA + MOVED_AGES] * 2
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, f"point_id {p.point_id()}: mort_table.csv's terminal "
                                      f"age for the point's sex, {OMEGA + MOVED_AGES}, is "
                                      f"past omega_age_max, {OMEGA}")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports and Data's own cells read.  Every other Data cell is a vector, an int or a
# float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "reinstate_pipeline", "mort_table",
           "lapse_table", "lapse_bases")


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
    each vector is of R5's kind, int64 for ages, months, terms, years, codes, flags, counts
    of rows and keys, float64 for counts of lives, amounts, rates, factors and shares, as
    the table states it: a month held as a float64 reads the same numbers, and compiled
    reads a double through ``int()``, Python arithmetic, which neither C3 nor C5 sees.
    Every cell is in the table, and every cell the table names is a cell.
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


def _references(space):
    """The References a space's ``__init__.py`` assigns, a name to a literal value."""
    source = (model_path(SEC) / space / "__init__.py").read_text(encoding="utf-8")
    return {node.targets[0].id: node.value.value for node in ast.parse(source).body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and isinstance(node.value, ast.Constant)}


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[point, lag]`` those by the 부활 window's twelve lags and lag 0, ``[sex, age]`` the
    two sexes by the mortality table's ages, its first to its last, ``[sex]`` the two
    sexes, ``[basis, param]`` the two lapse bases by their three parameters, and
    ``scalar`` an int, and the vector must have that shape.  The From column must name only
    columns of the table the vector reads, the model point table, the pipeline, the
    mortality table or the lapse table, or their values, and only files ``Data`` reads;
    and where it names one column alone, the vector must be that column, element by
    element.  And the *Codes* table must list exactly the timings and the kinds, each with
    the value the model's Reference of that name holds and the cell it is a code of.  A
    table the docutils build renders without a fault can still say what the model does not
    do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    pipe = data.reinstate_pipeline()
    mort = data.mort_table().reset_index()
    lapse = data.lapse_table().reset_index()
    n = len(table)
    ages = data.mort_age_last() - data.mort_age_first() + 1
    shapes = {"[point]": (n,), "[point, lag]": (n, 13), "[sex, age]": (2, ages),
              "[sex]": (2,), "[basis, param]": (2, len(LAPSE_PARAMS)), "scalar": ()}
    files = {data.model_point_file, data.reinstate_pipeline_file, data.mort_table_file,
             data.lapse_table_file}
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
        sources = ([pipe] if "reinstate_pipeline" in came
                   else [mort] if shape in ("[sex, age]", "[sex]")
                   else [lapse] if shape == "[basis, param]" else [table])
        known = set()
        for frame in sources:
            known |= set(frame.columns) | {
                v for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])
                for v in frame[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``", came)
        if alone:
            want = pd.to_numeric(table[alone.group(1)]).to_numpy(dtype=dtype)
            if not np.array_equal(value, want):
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
    assert {"point_id", "sex_code", "is_linked", "lapse_basis_code", "omega_age",
            "age_at_entry", "prem_term", "loan_year", "reduce_year", "duration_mth_init",
            "policy_count", "sum_assured", "premium_pp", "pols_waived_init",
            "loan_pp_init", "pol_val_init", "prem_int_rate"} <= set(names)
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        found += [f"{key}: {name} {type(value).__name__}" for name in names
                  if type(value := proj.cells[name]()) not in (int, float, bool)]
    assert not found, found


def _comment(file):
    """``file`` beside the model, and its comment lines joined into one line."""
    source = (model_path(SEC).parent / file).read_text(encoding="utf-8")
    return source, " ".join(line.lstrip("# ") for line in source.splitlines()
                            if line.startswith("#"))


# The cells of each parameter the spec sizes other than t, read from the model's source:
# lag the pipeline's accessor; y the ages' cells; d the policy month-ends'; u the policy
# months'; and the count and the claims, a month and a code.
PARAM_CELLS = {
    "lag": {"pols_lapse_init"},
    "y": {"mort_rate_at_age", "epv_death", "annuity_due", "annuity_due_20yr"},
    "d": {"surr_chg_pp", "sa_factor", "pol_val_base_pp", "pol_val_pp", "prosp_val_pp",
          "cv_std_pp", "cv_mult", "cum_prem_pp", "bonus_pp", "cv_pp", "cv_susp_pp",
          "refund_ratio", "loan_pp", "check_pol_val_roll_fwd_resid",
          "check_pol_val_prosp_resid", "check_surr_chg_cap_resid", "check_cv_cliff_resid",
          "check_loan_roll_fwd_resid"},
    "u": {"mort_rate_mth_at", "epv_death_mth", "annuity_due_mth", "epv_death_acc_mth",
          "annuity_due_acc_mth", "loan_draw"},
    ("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims"},
}


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (omega_age_max - issue_age_min + 1) +
    future_horizon_mth + 2``, the longest cover, issued at the horizon, its frame's month
    after it and the count's look-ahead past that; ``d`` to ``12 * (omega_age_max -
    issue_age_min + 1) + 1``, the month-ends 0 to the longest cover's last; ``u`` to ``12 *
    (omega_age_max - issue_age_min + 1)``, its months; ``y`` to ``omega_age_max + 1``, the
    ages 0 to the terminal age; and ``lag`` to ``12 + 1``, the 부활 window's lags and lag
    0.  The two 2-D caches of ``t`` share one inner width, 4, the timings' and the kinds'
    with their total, since gcc refuses two widths of one outer size and MSVC, which builds
    the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*); and the codes
    are dense from 0, ints, as the caches index them.  A change to a bound or a size is
    derived again in the comment and here.  And each cell takes the parameters the comment
    sizes it by, read from the model's source (:data:`PARAM_CELLS`), ``t`` every other cell
    with a parameter, so that a cell renamed off its cache is held here as well as by C3 on
    a build.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max - issue_age_min + 1) + future_horizon_mth + 2",
                    "12 * (omega_age_max - issue_age_min + 1) + 1",
                    "12 * (omega_age_max - issue_age_min + 1)", "omega_age_max + 1",
                    "12 + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, (*KINDS, "ALL")):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, omega = proj["issue_age_min"], proj["omega_age_max"]
    months = 12 * (omega - youngest + 1)
    t = months + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS) + 1)
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "d": months + 1, "u": months, "y": omega + 1, "lag": 12 + 1}, sizes
    assert (t, width, months) == (1334, 4, 1212)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    assert {key: names for key, names in taking.items() if key != "t"} == PARAM_CELLS, (
        taking)
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    for names in PARAM_CELLS.values():
        assert all(name in comment for name in names), names


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    on the longest cover, a 전기납 point issued at 15 with every module on, needs the limit
    the comment states in the export, each chain head the last month and the closing
    month-end read bisected, cold, one subprocess at a time, and the reports, checks and
    cells the sample runs in ascending ``t`` less, from a script's top level (measured at
    M4).  The limit is four times the first, rounded up to the thousand (JPLIB-SEC-PLAN.md
    §4, *Decided at the review of M18*).  No build can tell a lower limit above the
    sample's need: a limit of 1,000 builds the same model.  So this holds the limit, read
    from the sample's code, to the value derived from its comment's need, and holds the
    call before the import of the export.  A change to the need is measured again and
    written in the comment.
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
# cover, whose pipeline rows go with its label (_not_held_pipe); a timing and a kind no
# cell takes, each refused by the cell, as WholeLife_KR_S's are, ValueError and its
# message.  The point moved past its cover is the anchor cell valued at 15, the table's
# eleventh row, moved to policy month 912, the end of its cover.
NOT_HELD_POINT = 11


def _past_its_cover(table):
    """The committed table with :data:`NOT_HELD_POINT` moved to the end of its cover."""
    return _set("duration_mth", [NOT_HELD_POINT], 912)(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_cover(t).rename(index={NOT_HELD_POINT: 11.5}),
     "result_cf", (), f"{TABLE}: point_id must be a whole number; [11.5] is not"),
    ("a label of 2**53", lambda t: _past_its_cover(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"{TABLE}: point_id must be below 2**53 in size; [{2 ** 53}] is not"),
    ("a timing no cell takes", None, "pols_if_at", (0, NO_TIMING), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, NO_KIND), "invalid kind"),
]


def _not_held_pipe(pipe):
    """The committed pipeline without the rows of :data:`NOT_HELD_POINT`, whose label the
    cases change: a pipeline row naming a label the table no longer holds is refused by
    ``Data.reinstate_pipeline``, which every other point reads."""
    return pipe[pipe["point_id"] != NOT_HELD_POINT].reset_index(drop=True)


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor cell valued at 15, the table's eleventh row, moved past
    its cover, a refusal of ``proj_len()``'s, which meets the label's own first.  A
    projection that names no point reads no label, and runs.  And a timing or a kind no
    cell takes is refused by the cell, as ``WholeLife_KR_S``'s are (:data:`NOT_HELD`), on
    point 1: compiled, a code past a cache raises ``IndexError`` instead, which the
    compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t),
                         _not_held_pipe if edit is not None else None)
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 912
        del p
    finally:
        _release_all(model)
        model.close()


# No divisor an accepted input brings to 0 (§6.2, *C*, *Zero divisors*, measured at M4):
# the annuities' sums open with 1; the survivorship's 1 - q is below 1 only where q is a
# table rate below 1 at an age below the terminal age, which Data's check of the table
# holds; the monthly rates' roots divide by nothing; the surrender charge's run-off divides
# by its period, 12 months or more, ``surr_chg_period_mths``, from a payment period and a
# cap each a whole number of years, 1 or more, which proj_len holds; the cash value's
# ratio by a 해약공제액 cap of 1 or more; and the log-linear lapse basis by its first-year
# rate, which Data refuses at 0.  So no case is listed here, as Term_KR_SEC's
# ZERO_DIVISORS lists two, and the compiled division by a C double meets no 0 the model
# accepts.


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16.  Python's float power raises OverflowError past the
# largest float, where C's pow gives an infinity, so the cell calls Python's own power where
# its is infinite from a finite base and power, and raises the platform's message in both
# engines (USLIB-SEC-PLAN.md, *Record -- M22*).  Every other power of the model raises a
# base of 0 to infinity to a power of 1 or less, a month's root, and passes no float.
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns E's value, the infinity WholeLife_KR_S's power gives;
# without that half it would raise the float Python's power returns, which is no
# exception, a TypeError in both engines.
INFINITE_BASES = [
    ("expense inflation at infinity", {"inflation_rate": math.inf}, 1, "inflation_factor",
     (192,)),
]


@pytest.mark.parametrize(
    "case, refs, s_point, cell, args",
    [*[pytest.param(*c, id=c[0]) for c in OVERFLOWS],
     *[pytest.param(*c, id=c[0]) for c in INFINITE_BASES]])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``WholeLife_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call and through its report (:data:`OVERFLOWS`).  The compiled
    refusal test holds the compiled model, whose C power gives an infinity there, to the
    same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    returns ``WholeLife_KR_S``'s value on the twin, the infinity its power gives, and the
    report what S's gives, column by column, to T1's 1e-9 over the frame, each infinity
    and NaN in S's place, the expenses infinite from the first anniversary.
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
        assert len(sec_report) == len(s_report), (len(sec_report), len(s_report))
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


# The two bands of WholeLife_KR_S's annuity_due(y, n), each a cell of the age here (R15):
# the premium payment period's, n = x + m - y, annuity_due(y), which the net premiums read
# at the issue age, and the 20년납 footing's, n = x + 20 - y, annuity_due_20yr(y), which the
# 표준해약공제액's net premium reads.  T1 cannot compare them through the spec's argument
# map, which sees the cell and its arguments but not the point, whose x and m name the band
# (SEC_SPECS' exempt), so this holds them.
def test_each_annuity_band_is_s_annuity_due_at_every_key_of_it(tmp_path):
    """``annuity_due(y)`` and ``annuity_due_20yr(y)`` are ``WholeLife_KR_S``'s
    ``annuity_due(y, n)`` on their bands, bit for bit, at every age of each.

    On every twin of S's points and of the eight variants (:func:`_variant_twins`), each
    payment period, the 전기납's to the terminal age and the 7년납 to the 30년납, among them:
    ``annuity_due(y)`` at every age from the issue age to the last of the premium payment
    period, and on past it, where both are 0.0, to the terminal age, against S's
    ``annuity_due(y, x + m - y)``; and ``annuity_due_20yr(y)`` at every age from the issue
    age to the footing's last and one past it, against S's ``annuity_due(y, x + 20 - y)``,
    each by ``float.hex``, so that a band read at another age or another term fails here.
    The net premiums each band feeds are compared by T1, at 1e-9.
    """
    s, sec = _variant_twins(tmp_path)
    found, keys = [], 0
    try:
        table = sec.Data.model_point_table()
        for key, label in zip(point_keys(sec), table.index):
            p, sp = projection(sec, key), _point(s, label)
            x, m = sp.age_at_entry(), sp.prem_period()
            years = int(sec.Projection.surr_chg_prem_years)
            bands = (("annuity_due", range(x, OMEGA + 1), x + m),
                     ("annuity_due_20yr", range(x, x + years + 1), x + years))
            for cell, ages, end in bands:
                for y in ages:
                    want, got = sp.annuity_due(y, max(end - y, 0)), p.cells[cell](y)
                    keys += 1
                    if float(got).hex() != float(want).hex():
                        found.append(f"point {label}: {cell}({y}) is {got!r}, S's "
                                     f"annuity_due({y}, {max(end - y, 0)}) {want!r}")
            _release(sec, key)
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()
    assert keys > 1000 and not found, (keys, found[:10])


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M3 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    WholeLife_KR_SEC --check`` runs the same comparison from the command line.  Until the
    freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("WholeLife_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py WholeLife_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# WholeLife_KR_SEC's fingerprint, frozen from the model as M3 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: WholeLife_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "premiums": (37680384.40029175, 231345.0, (
                231345.0, 138392.70044509205, 0.0, 0.0, 0.0)),
            "claims_death": (50620740.89249737, 149364.67832727783, (
                7086.094381458796, 21200.832122794473, 78781.71018305996,
                120471.26059311478, 4.205570104892316)),
            "claims_lapse": (9294573.995749343, 21451.330958412454, (
                0.0, 1551.8860174591487, 20085.69268013647, 5855.180794073268, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (151862.22267749213, 448.09403498183343, (
                21.25828314437639, 63.60249636838341, 236.34513054917988,
                361.41378177934433, 0.012616710314676947)),
            "expenses": (4604344.667170115, 1096972.0882454016, (
                1096972.0882454016, 7039.8040208461225, 4342.55082346937,
                1486.2209764563004, 0.0009285552789104241)),
            "commissions": (3070402.823828621, 2019355.3495986033, (
                2019355.3495986033, 4151.781013352761, 0.0, 0.0, 0.0)),
            "net_cf": (-30061540.201631192, 2892089.7905086083, (
                -2892089.7905086083, 104384.79477427115, -103446.29881721498,
                -128174.07614542369, -4.219115370485903)),
        },
        "result_pols": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5062074089249737, 0.0014936467832727782, (
                7.086094381458796e-05, 0.0002120083212279447, 0.0007878171018305996,
                0.0012047126059311478, 4.205570104892316e-08)),
            "pols_lapse": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_surr": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.2674232, 1.0, (
                0.00085, 0.00424458, 0.0224148, 0.13785738, 1.0)),
            "mort_rate_mth": (16.12994785183419, 1.0, (
                7.086094381458796e-05, 0.0003544050005291899, 0.0018873691575832519,
                0.012285128150978597, 1.0)),
            "lapse_rate": (10.907419421842036, 0.1, (
                0.1, 0.0012742749857031343, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.9231367284100402, 0.008741610954696721, (
                0.008741610954696721, 0.00010625165193045571, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    2: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "premiums": (41867093.77810194, 257050.0, (
                257050.0, 153769.6671612134, 0.0, 0.0, 0.0)),
            "claims_death": (50620740.89249737, 149364.67832727783, (
                7086.094381458796, 21200.832122794473, 78781.71018305996,
                120471.26059311478, 4.205570104892316)),
            "claims_lapse": (10535636.921237469, 23094.034755848035, (
                0.0, 3103.7720349182973, 20085.69268013647, 5855.180794073268, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (151862.22267749213, 448.09403498183343, (
                21.25828314437639, 63.60249636838341, 236.34513054917988,
                361.41378177934433, 0.012616710314676947)),
            "expenses": (4688078.854726318, 1097486.1882454017, (
                1097486.1882454017, 7347.34335516855, 4342.55082346937, 1486.2209764563004,
                0.0009285552789104241)),
            "commissions": (3187185.8765208456, 2019355.3495986033, (
                2019355.3495986033, 4613.090014836402, 0.0, 0.0, 0.0)),
            "net_cf": (-27316410.989557546, 2866898.890508608, (
                -2866898.890508608, 117441.0271371273, -103446.29881721498,
                -128174.07614542369, -4.219115370485903)),
        },
        "result_pols": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5062074089249737, 0.0014936467832727782, (
                7.086094381458796e-05, 0.0002120083212279447, 0.0007878171018305996,
                0.0012047126059311478, 4.205570104892316e-08)),
            "pols_lapse": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_surr": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.2674232, 1.0, (
                0.00085, 0.00424458, 0.0224148, 0.13785738, 1.0)),
            "mort_rate_mth": (16.12994785183419, 1.0, (
                7.086094381458796e-05, 0.0003544050005291899, 0.0018873691575832519,
                0.012285128150978597, 1.0)),
            "lapse_rate": (10.907419421842036, 0.1, (
                0.1, 0.0012742749857031343, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.9231367284100402, 0.008741610954696721, (
                0.008741610954696721, 0.00010625165193045571, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    3: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "premiums": (32656333.14691952, 200499.0, (
                200499.0, 119940.34038574644, 0.0, 0.0, 0.0)),
            "claims_death": (50620740.89249737, 149364.67832727783, (
                7086.094381458796, 21200.832122794473, 78781.71018305996,
                120471.26059311478, 4.205570104892316)),
            "claims_lapse": (8053511.0702612195, 21451.330958412454, (
                0.0, 0.0, 20085.69268013647, 5855.180794073268, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (151862.22267749213, 448.09403498183343, (
                21.25828314437639, 63.60249636838341, 236.34513054917988,
                361.41378177934433, 0.012616710314676947)),
            "expenses": (4503863.642102669, 1096355.1682454017, (
                1096355.1682454017, 6670.756819659211, 4342.55082346937, 1486.2209764563004,
                0.0009285552789104241)),
            "commissions": (2930263.160597952, 2019355.3495986033, (
                2019355.3495986033, 3598.2102115723933, 0.0, 0.0, 0.0)),
            "net_cf": (-33603907.84121719, 2922318.8705086084, (
                -2922318.8705086084, 88406.93873535197, -103446.29881721498,
                -128174.07614542369, -4.219115370485903)),
        },
        "result_pols": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5062074089249737, 0.0014936467832727782, (
                7.086094381458796e-05, 0.0002120083212279447, 0.0007878171018305996,
                0.0012047126059311478, 4.205570104892316e-08)),
            "pols_lapse": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_surr": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.2674232, 1.0, (
                0.00085, 0.00424458, 0.0224148, 0.13785738, 1.0)),
            "mort_rate_mth": (16.12994785183419, 1.0, (
                7.086094381458796e-05, 0.0003544050005291899, 0.0018873691575832519,
                0.012285128150978597, 1.0)),
            "lapse_rate": (10.907419421842036, 0.1, (
                0.1, 0.0012742749857031343, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.9231367284100402, 0.008741610954696721, (
                0.008741610954696721, 0.00010625165193045571, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    4: {"rows": 1032, "months": (0, 257, 515, 773, 1031),
        "result_cf": {
            "pols_if": (370.5794819858315, 1.0, (
                1.0, 0.5015451780489119, 0.4161680981336492, 0.16624646380593092,
                1.0862717810033187e-07)),
            "premiums": (12450148.025651282, 59731.666666666664, (
                59731.666666666664, 29958.129393491585, 0.0, 0.0, 0.0)),
            "claims_death": (19604994.61834701, 70222.05146044202, (
                1274.9287835789326, 2239.684042342947, 13064.788440802919,
                65927.87330768997, 5.431358905016594)),
            "claims_lapse": (4265443.231473217, 8704.69759439363, (
                0.0, 1129.3967055468067, 8656.196526014755, 4807.075148873588, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (117629.96771008207, 421.33230876265213, (
                7.649572701473595, 13.438104254057682, 78.38873064481751, 395.5672398461398,
                0.03258815343009956)),
            "expenses": (4193397.2858545603, 517396.30000357406, (
                517396.30000357406, 4400.038319434964, 4780.199301868152, 2952.115964627189,
                0.0029236346593203987)),
            "commissions": (1069788.1786627432, 716780.0, (
                716780.0, 898.7438818047475, 0.0, 0.0, 0.0)),
            "net_cf": (-16801105.256396327, 1175727.2116931877, (
                -1175727.2116931877, 21276.82834010806, -26579.572999330645,
                -74082.63166103688, -5.466870693106014)),
        },
        "result_pols": {
            "pols_if": (370.5794819858315, 1.0, (
                1.0, 0.5015451780489119, 0.4161680981336492, 0.16624646380593092,
                1.0862717810033187e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (370.5794819858315, 1.0, (
                1.0, 0.5015451780489119, 0.4161680981336492, 0.16624646380593092,
                1.0862717810033187e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3920998923669402, 0.0014044410292088404, (
                2.549857567157865e-05, 4.479368084685894e-05, 0.0002612957688160584,
                0.0013185574661537993, 1.0862717810033187e-07)),
            "pols_lapse": (0.6079001076330603, 0.008741388056068302, (
                0.008741388056068302, 0.00014911600863736058, 0.00027829308941946834,
                0.0001103571673408682, 0.0)),
            "pols_surr": (0.6079001076330603, 0.008741388056068302, (
                0.008741388056068302, 0.00014911600863736058, 0.00027829308941946834,
                0.0001103571673408682, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (111.37205148, 1.0, (
                0.00030594, 0.00107121, 0.00750837, 0.09113212, 1.0)),
            "mort_rate_mth": (15.004570272966182, 1.0, (
                2.549857567157865e-05, 8.931135779455257e-05, 0.0006278611214743934,
                0.007931341431075656, 1.0)),
            "lapse_rate": (13.47887124010585, 0.1, (
                0.1, 0.003562247890262443, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (1.1425545315947185, 0.008741610954696721, (
                0.008741610954696721, 0.00029733976939072537, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    5: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (144.56550788607143, 1.0, (
                1.0, 0.37368885436947297, 0.16453108436014036, 0.018039001255253654,
                3.591481626671848e-08)),
            "premiums": (5081369.178064497, 35149.25, (
                35149.25, 13134.882964446198, 5783.144216945663, 634.0573648712245,
                0.0012623788556629545)),
            "claims_death": (3913715.95834218, 11451.763102572171, (
                6480.087194242757, 7052.888182695627, 10847.13805987737, 4884.180487833643,
                0.3591481626671848)),
            "claims_lapse": (431572.327848516, 2420.565994894752, (
                0.0, 1761.2430488706523, 442.61673950966474, 19.162903250724572, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (117411.4787502654, 343.55289307716515, (
                194.4026158272827, 211.5866454808688, 325.4141417963211, 146.5254146350093,
                0.010774444880015544)),
            "expenses": (1184586.6178588772, 180431.40645095246, (
                180431.40645095246, 2632.3367756567345, 1465.316300724056,
                204.1019001982232, 0.0005085870247626468)),
            "commissions": (464916.0629962309, 324495.6398374831, (
                324495.6398374831, 394.04648893338594, 173.49432650836988,
                19.021720946136735, 3.787136566988863e-05)),
            "net_cf": (-1030833.2677315724, 476452.2860985056, (
                -476452.2860985056, 1082.7818228089288, -7470.83535147012,
                -4638.935061992513, -0.36920668708196996)),
        },
        "result_pols": {
            "pols_if": (144.56550788607143, 1.0, (
                1.0, 0.37368885436947297, 0.16453108436014036, 0.018039001255253654,
                3.591481626671848e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (144.56550788607143, 1.0, (
                1.0, 0.37368885436947297, 0.16453108436014036, 0.018039001255253654,
                3.591481626671848e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3913715958342181, 0.0011451763102572172, (
                0.0006480087194242756, 0.0007052888182695627, 0.001084713805987737,
                0.0004884180487833643, 3.591481626671848e-08)),
            "pols_lapse": (0.6086284041657822, 0.008735946314576262, (
                0.008735946314576262, 0.001045179520605799, 0.00013683360085837068,
                4.422951509735028e-06, 0.0)),
            "pols_surr": (0.6086284041657822, 0.008735946314576262, (
                0.008735946314576262, 0.001045179520605799, 0.00013683360085837068,
                4.422951509735028e-06, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.36201132000001, 1.0, (
                0.00774845, 0.0224148, 0.07630657, 0.28063589, 1.0)),
            "mort_rate_mth": (16.0543527255094, 1.0, (
                0.0006480087194242756, 0.0018873691575832519, 0.006592759114219526,
                0.02707567020325574, 1.0)),
            "lapse_rate": (13.513663060582807, 0.1, (
                0.1, 0.03311311214825911, 0.010000000000000002, 0.003019951720402016,
                0.001)),
            "lapse_rate_mth": (1.1546668387698156, 0.008741610954696721, (
                0.008741610954696721, 0.0028022133336121913, 0.0008371773591205889,
                0.00025201165441068873, 8.337155219761971e-05)),
        },
    },
    6: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "premiums": (37680384.40029175, 231345.0, (
                231345.0, 138392.70044509205, 0.0, 0.0, 0.0)),
            "claims_death": (31361742.987696376, 86496.89730758654, (
                7086.094381458796, 18615.442417107875, 58540.710458068315,
                55259.87077262708, 0.0)),
            "claims_lapse": (6060873.1488807425, 15673.649087892667, (
                0.0, 777.0533515358749, 12923.251717647126, 2347.0016971695864, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (151862.22267749213, 448.09403498183343, (
                21.25828314437639, 63.60249636838341, 236.34513054917988,
                361.41378177934433, 0.012616710314676947)),
            "expenses": (4604344.667170115, 1096972.0882454016, (
                1096972.0882454016, 7039.8040208461225, 4342.55082346937,
                1486.2209764563004, 0.0009285552789104241)),
            "commissions": (3070402.823828621, 2019355.3495986033, (
                2019355.3495986033, 4151.781013352761, 0.0, 0.0, 0.0)),
            "net_cf": (-7568841.449961595, 2892089.7905086083, (
                -2892089.7905086083, 107745.01714588102, -76042.85812973398,
                -59454.507228032315, -0.013545265593587371)),
        },
        "result_pols": {
            "pols_if": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (338.8734130512744, 1.0, (
                1.0, 0.5982091700494588, 0.41741547945998425, 0.09806268124563144,
                4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5062074089249737, 0.0014936467832727782, (
                7.086094381458796e-05, 0.0002120083212279447, 0.0007878171018305996,
                0.0012047126059311478, 4.205570104892316e-08)),
            "pols_lapse": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_surr": (0.49379259107502715, 0.008740991515894012, (
                0.008740991515894012, 6.353818628334842e-05, 0.00027877543390972286,
                6.48099602467943e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.2674232, 1.0, (
                0.00085, 0.00424458, 0.0224148, 0.13785738, 1.0)),
            "mort_rate_mth": (16.12994785183419, 1.0, (
                7.086094381458796e-05, 0.0003544050005291899, 0.0018873691575832519,
                0.012285128150978597, 1.0)),
            "lapse_rate": (10.907419421842036, 0.1, (
                0.1, 0.0012742749857031343, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.9231367284100402, 0.008741610954696721, (
                0.008741610954696721, 0.00010625165193045571, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    7: {"rows": 852, "months": (0, 212, 425, 638, 851),
        "result_cf": {
            "pols_if": (309.58101869766955, 1.0, (
                1.0, 0.5905970775791018, 0.4005107795044967, 0.08246777639901696,
                4.4004003604743235e-08)),
            "premiums": (40673756.775955826, 261205.57563400615, (
                261205.57563400615, 143721.60180035493, 0.0, 0.0, 0.0)),
            "claims_death": (52577645.93234088, 156284.25349250343, (
                11079.165308769401, 29625.082020953476, 99934.72548567202,
                125853.67854157498, 4.400400360474324)),
            "claims_lapse": (8477093.045421937, 22445.1006944916, (
                0.0, 1984.4117247764923, 19998.170255504792, 4956.801098447893, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (157732.93779702266, 468.8527604775103, (
                33.2374959263082, 88.87524606286043, 299.80417645701607, 377.5610356247249,
                0.01320120108142297)),
            "expenses": (4404601.064246002, 1193011.0154071827, (
                1193011.0154071827, 7009.3244864084, 4004.8866182986985, 1177.7778770711682,
                0.0008799828722780161)),
            "commissions": (3327389.577745995, 2196604.2500897907, (
                2196604.2500897907, 4311.648054010648, 0.0, 0.0, 0.0)),
            "net_cf": (-28270705.781596012, 3139522.092667663, (
                -3139522.092667663, 100702.26026814306, -124237.58653593254,
                -132365.81855271876, -4.414481544428025)),
        },
        "result_pols": {
            "pols_if": (309.58101869766955, 1.0, (
                1.0, 0.5905970775791018, 0.4005107795044967, 0.08246777639901696,
                4.4004003604743235e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (292.3630637696678, 1.0, (
                1.0, 0.5502240962946885, 0.36965873911341934, 0.076115140468537,
                4.061429884258362e-08)),
            "pols_waived": (17.217954928001785, 0.04466003657341152, (
                0.0, 0.04037298128441334, 0.03085204039107738, 0.006352635930479968,
                3.3897047621596144e-09)),
            "pols_death": (0.5257764593234088, 0.0015628425349250342, (
                0.00011079165308769401, 0.00029625082020953475, 0.0009993472548567202,
                0.0012585367854157498, 4.4004003604743235e-08)),
            "pols_lapse": (0.47422354067659134, 0.0087406424571684, (
                0.0087406424571684, 7.993590420203127e-05, 0.00026732255906125043,
                5.433902512046503e-05, 0.0)),
            "pols_surr": (0.47422354067659134, 0.0087406424571684, (
                0.0087406424571684, 7.993590420203127e-05, 0.00026732255906125043,
                5.433902512046503e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.20595752, 1.0, (
                0.00132869, 0.00600277, 0.02953467, 0.16851597, 1.0)),
            "mort_rate_mth": (16.124823266952113, 1.0, (
                0.00011079165308769401, 0.0005016124045582604, 0.0024951819176829426,
                0.0152609520999617, 1.0)),
            "lapse_rate": (10.427419421842036, 0.1, (
                0.1, 0.001623776739188722, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.8829893077133213, 0.008741610954696721, (
                0.008741610954696721, 0.00013541553827889352, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    8: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (302.5694252019111, 1.0, (
                1.0, 0.5039783638290006, 0.3490028821360539, 0.08199063060380704,
                3.51629529774866e-08)),
            "premiums": (40339311.37027979, 562075.8333333334, (
                562075.8333333334, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (42539155.38408063, 124884.45156126964, (
                7086.094381458796, 17861.245229951724, 65869.7275651251, 100726.54041473172,
                3.5162952977486603)),
            "claims_lapse": (21970533.30127133, 11276393.147976408, (
                0.0, 19381.16918578155, 18312.421160524285, 5248.607587465851, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (127617.46615224189, 374.6533546838089, (
                21.25828314437639, 53.58373568985517, 197.60918269537532, 302.1796212441952,
                0.01054888589324598)),
            "expenses": (4309896.898901079, 1103586.7049120683, (
                1103586.7049120683, 3599.026034992, 3630.8254671671666, 1242.635766515781,
                0.0007763690723248621)),
            "commissions": (3036711.7686092765, 2019355.3495986033, (
                2019355.3495986033, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-31644603.44873477, 10853870.729936823, (
                -2567973.5738419415, -40895.02418641513, -88010.58337551192,
                -107519.96338995756, -3.527620552714231)),
        },
        "result_pols": {
            "pols_if": (302.5694252019111, 1.0, (
                1.0, 0.5039783638290006, 0.3490028821360539, 0.08199063060380704,
                3.51629529774866e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (302.5694252019111, 1.0, (
                1.0, 0.5039783638290006, 0.3490028821360539, 0.08199063060380704,
                3.51629529774866e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4253915538408063, 0.0012488445156126965, (
                7.086094381458796e-05, 0.00017861245229951723, 0.000658697275651251,
                0.0010072654041473172, 3.51629529774866e-08)),
            "pols_lapse": (0.5746084461591939, 0.24560080041067128, (
                0.008740991515894012, 0.00033710434275704715, 0.00023308534228077033,
                5.4187887201779465e-05, 0.0)),
            "pols_surr": (0.5746084461591939, 0.24560080041067128, (
                0.008740991515894012, 0.00033710434275704715, 0.00023308534228077033,
                5.4187887201779465e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.2674232, 1.0, (
                0.00085, 0.00424458, 0.0224148, 0.13785738, 1.0)),
            "mort_rate_mth": (16.12994785183419, 1.0, (
                7.086094381458796e-05, 0.0003544050005291899, 0.0018873691575832519,
                0.012285128150978597, 1.0)),
            "lapse_rate": (12.4530751051211, 0.301, (
                0.1, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (1.0459820916508342, 0.3000833715521976, (
                0.008741610954696721, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    9: {"rows": 852, "months": (0, 212, 425, 638, 851),
        "result_cf": {
            "pols_if": (338.11715523926273, 1.0, (
                1.0, 0.6093075073255821, 0.4659218530900681, 0.13459501028275203,
                1.4186649568965648e-07)),
            "premiums": (41608417.55405901, 254365.58333333334, (
                254365.58333333334, 154986.85953025098, 0.0, 0.0, 0.0)),
            "claims_death": (50683957.54480522, 183419.22408460677, (
                6020.576537102418, 12326.592381679464, 72770.0185668151, 172865.60883524068,
                14.186649568965647)),
            "claims_lapse": (12280766.742858555, 24192.246924446288, (
                0.0, 3837.332086593948, 24029.556116058575, 11401.6474900425, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (152051.87263441566, 550.2576722538204, (
                18.061729611307253, 36.97977714503839, 218.31005570044528,
                518.5968265057221, 0.042559948706896944)),
            "expenses": (4633948.9496222725, 1089724.9921910022, (
                1089724.9921910022, 7365.625234515879, 4658.961231759796,
                1922.2420246689394, 0.002837016546911292)),
            "commissions": (3166027.533130912, 2005041.406688052, (
                2005041.406688052, 4649.605785907529, 0.0, 0.0, 0.0)),
            "net_cf": (-29308335.088992357, 2846439.4538124343, (
                -2846439.4538124343, 126770.72426440915, -101676.84597033392,
                -186708.09517645783, -14.232046534219455)),
        },
        "result_pols": {
            "pols_if": (338.11715523926273, 1.0, (
                1.0, 0.6093075073255821, 0.4659218530900681, 0.13459501028275203,
                1.4186649568965648e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (338.11715523926273, 1.0, (
                1.0, 0.6093075073255821, 0.4659218530900681, 0.13459501028275203,
                1.4186649568965648e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5068395754480522, 0.0018341922408460678, (
                6.020576537102418e-05, 0.00012326592381679463, 0.000727700185668151,
                0.0017286560883524068, 1.4186649568965648e-07)),
            "pols_lapse": (0.493160424551947, 0.008741084659318618, (
                0.008741084659318618, 8.249301196043946e-05, 0.0003112724227051125,
                8.89040236380305e-05, 0.0)),
            "pols_surr": (0.493160424551947, 0.008741084659318618, (
                0.008741084659318618, 8.249301196043946e-05, 0.0003112724227051125,
                8.89040236380305e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (111.28916315999999, 1.0, (
                0.00072223, 0.00242496, 0.01858204, 0.14368668, 1.0)),
            "mort_rate_mth": (14.997661368519134, 1.0, (
                6.020576537102418e-05, 0.00020230494837958357, 0.0015618502992335026,
                0.012843389102767722, 1.0)),
            "lapse_rate": (10.427419421842036, 0.1, (
                0.1, 0.001623776739188722, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.8829893077133213, 0.008741610954696721, (
                0.008741610954696721, 0.00013541553827889352, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    10: {"rows": 792, "months": (0, 197, 395, 593, 791),
        "result_cf": {
            "pols_if": (251.4444469802633, 1.0, (
                1.0, 0.5458028868350012, 0.24070643882999412, 0.03427148424672665,
                1.4192193405797254e-07)),
            "premiums": (470229437.426733, 4667444.166666667, (
                4667444.166666667, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (179325769.1915166, 401753.18058701884, (
                155905.6166368089, 173440.62470866556, 325962.56323467556,
                260294.07873361814, 70.96096702898627)),
            "claims_lapse": (182890390.93960387, 988366.3414610788, (
                0.0, 437666.6644902879, 252783.56438305072, 42206.85975421301, 0.0)),
            "claims_reduction": (165583123.98524904, 165583123.98524904, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (95318.47093238405, 241.0519083522113, (
                46.771684991042676, 104.06437482519934, 195.5775379408053,
                156.1764472401709, 0.04257658021739176)),
            "expenses": (24071848.493689246, 13015453.124758638, (
                13015453.124758638, 3746.3520042213945, 2268.105273776158,
                452.1799840052656, 0.0025705774283863486)),
            "commissions": (36447946.32693669, 23988907.87693271, (
                23988907.87693271, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-118184959.98119484, 166799687.0530733, (
                -32492869.223346483, -614957.705578, -581209.8104294433, -303109.2949190766,
                -71.00611418663205)),
        },
        "result_pols": {
            "pols_if": (251.4444469802633, 1.0, (
                1.0, 0.5458028868350012, 0.24070643882999412, 0.03427148424672665,
                1.4192193405797254e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (251.4444469802633, 1.0, (
                1.0, 0.5458028868350012, 0.24070643882999412, 0.03427148424672665,
                1.4192193405797254e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3177282364412802, 0.0008035063611740377, (
                0.0001559056166368089, 0.00034688124941733114, 0.0006519251264693511,
                0.0005205881574672363, 1.4192193405797254e-07)),
            "pols_lapse": (0.8528396965236269, 0.0033955237351494505, (
                0.0033955237351494505, 0.0018523976126377164, 0.0008152378991774543,
                0.00011461983863026358, 0.0)),
            "pols_surr": (0.6822717635587189, 0.0027164189881195605, (
                0.0027164189881195605, 0.001481918090110173, 0.0006521903193419634,
                9.169587090421086e-05, 0.0)),
            "pols_reinstate": (0.17056793296490802, 0.0006791047470298901, (
                0.0, 0.00038546790833773024, 0.00017394609067739158, 2.8143089119337535e-05,
                1.1552280918886104e-09)),
            "mort_rate": (110.198889084, 1.0, (
                0.001869264, 0.007599915, 0.032020803, 0.167798043, 1.0)),
            "mort_rate_mth": (14.043494121778927, 1.0, (
                0.0001559056166368089, 0.0006355430830145004, 0.0027083825826935692,
                0.015190125811868183, 1.0)),
            "lapse_rate": (31.679999999999993, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "lapse_rate_mth": (2.689674133542707, 0.003396053198917559, (
                0.003396053198917559, 0.003396053198917559, 0.003396053198917559,
                0.003396053198917559, 0.003396053198917559)),
        },
    },
    11: {"rows": 897, "months": (0, 224, 448, 672, 896),
        "result_cf": {
            "pols_if": (324.7590172015044, 0.8808438074891927, (
                0.8808438074891927, 0.5948434384047636, 0.4084343736780205,
                0.09268778563261663, 4.205570104892316e-08)),
            "premiums": (34415089.49242671, 203778.8106435873, (
                203778.8106435873, 137614.05525775003, 0.0, 0.0, 0.0)),
            "claims_death": (50518949.8537526, 149364.67832727783, (
                6825.336939802008, 23055.895847632666, 84556.85301682481, 126822.098899709,
                4.205570104892316)),
            "claims_lapse": (9294329.271434627, 21451.330958412454, (
                885.7734156328637, 2579.0259950832383, 19850.784182583157,
                5540.135744867797, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (151556.84956125775, 448.09403498183343, (
                20.476010819406024, 69.167687542898, 253.67055905047445, 380.466296699127,
                0.012616710314676947)),
            "expenses": (3315118.5104388553, 8479.79525031771, (
                8479.79525031771, 7000.19564913986, 4249.11655898165, 1404.759991453084,
                0.0009103483126572786)),
            "commissions": (1032452.6847728011, 6113.364319307619, (
                6113.364319307619, 4128.4216577325005, 0.0, 0.0, 0.0)),
            "net_cf": (-29897317.677533433, 181454.06470770767, (
                181454.06470770767, 100781.34842061887, -108910.42431744009,
                -134147.460932729, -4.21909716351965)),
        },
        "result_pols": {
            "pols_if": (324.7590172015044, 0.8808438074891927, (
                0.8808438074891927, 0.5948434384047636, 0.4084343736780205,
                0.09268778563261663, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (324.7590172015044, 0.8808438074891927, (
                0.8808438074891927, 0.5948434384047636, 0.4084343736780205,
                0.09268778563261663, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5051894985375258, 0.0014936467832727782, (
                6.825336939802008e-05, 0.00023055895847632667, 0.0008455685301682482,
                0.00126822098899709, 4.205570104892316e-08)),
            "pols_lapse": (0.3756543089516676, 0.005978174870285723, (
                0.005978174870285723, 4.9573798716133096e-05, 0.0002727273205257305,
                6.117099536097145e-05, 0.0)),
            "pols_surr": (0.3756543089516676, 0.005978174870285723, (
                0.005978174870285723, 4.9573798716133096e-05, 0.0002727273205257305,
                6.117099536097145e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.25443488, 1.0, (
                0.00092944, 0.00464125, 0.02456228, 0.15238291, 1.0)),
            "mort_rate_mth": (16.128865061465785, 1.0, (
                7.748634754278783e-05, 0.0003875960355125274, 0.0020702677949305803,
                0.013682719684596778, 1.0)),
            "lapse_rate": (9.471991430736598, 0.07847599703514613, (
                0.07847599703514613, 0.001, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.7978752007880741, 0.0067873987218685095, (
                0.0067873987218685095, 8.337155219761971e-05, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    12: {"rows": 828, "months": (0, 206, 413, 620, 827),
        "result_cf": {
            "pols_if": (273.06982966027226, 0.6699120225772984, (
                0.6699120225772984, 0.5611417108329914, 0.3680458251145314,
                0.0715813298004734, 4.205570104892316e-08)),
            "premiums": (22457054.400700357, 154980.7968631451, (
                154980.7968631451, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (50013407.225441396, 149364.67832727783, (
                8875.206092216004, 33371.31351367816, 100906.84090357009,
                109239.92453365854, 4.205570104892316)),
            "claims_lapse": (8700921.404998489, 21451.33095841245, (
                8213.295121080177, 21233.58683700329, 18640.077257016364,
                4318.6500829624465, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (150040.2216763242, 448.09403498183343, (
                26.625618276648012, 100.11394054103447, 302.72052271071027,
                327.71977360097566, 0.012616710314676947)),
            "expenses": (2551990.6296141483, 6558.201141516863, (
                6449.1760501493945, 3928.6693277242653, 3608.093139939141,
                982.6039970202329, 0.0008083632494611513)),
            "commissions": (673711.6320210107, 4649.423905894353, (
                4649.423905894353, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-39633016.71305101, 162863.00475689338, (
                126767.07007552854, -58633.68361894675, -123457.7318232363,
                -114868.8983872422, -4.218995178456454)),
        },
        "result_pols": {
            "pols_if": (273.06982966027226, 0.6699120225772984, (
                0.6699120225772984, 0.5611417108329914, 0.3680458251145314,
                0.0715813298004734, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (273.06982966027226, 0.6699120225772984, (
                0.6699120225772984, 0.5611417108329914, 0.3680458251145314,
                0.0715813298004734, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5001340722544139, 0.0014936467832727782, (
                8.875206092216004e-05, 0.00033371313513678156, 0.0010090684090357008,
                0.0010923992453365854, 4.205570104892316e-08)),
            "pols_lapse": (0.16977795032288484, 0.0010318419047606647, (
                0.0010318419047606647, 0.00037524991022767267, 0.0002455929847102469,
                4.71658124909814e-05, 0.0)),
            "pols_surr": (0.16977795032288484, 0.0010318419047606647, (
                0.0010318419047606647, 0.00037524991022767267, 0.0002455929847102469,
                4.71658124909814e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.17257892, 1.0, (
                0.00158864, 0.00711315, 0.0324087, 0.16851597, 1.0)),
            "mort_rate_mth": (16.122039938765106, 1.0, (
                0.00013248315887914863, 0.0005947038487682521, 0.002741692311607369,
                0.0152609520999617, 1.0)),
            "lapse_rate": (6.354166403337998, 0.018329807108324363, (
                0.018329807108324363, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.5315686346415323, 0.0015404688821354373, (
                0.0015404688821354373, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    13: {"rows": 673, "months": (0, 168, 336, 504, 672),
        "result_cf": {
            "pols_if": (176.59296460832556, 0.5948434384047636, (
                0.5948434384047636, 0.4664160410341149, 0.26014123336189104,
                0.03337813217437369, 4.205570104892316e-08)),
            "premiums": (137614.05525775003, 137614.05525775003, (
                137614.05525775003, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (47734860.53808947, 149364.67832727783, (
                23055.895847632666, 61137.21113816337, 127198.52667562352,
                71394.43657179731, 4.205570104892316)),
            "claims_lapse": (8053511.0702612195, 21451.330958412454, (
                2579.0259950832383, 21050.0993314112, 14311.250439465164,
                2046.4189677211132, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (143204.58161426842, 448.09403498183343, (
                69.167687542898, 183.41163341449013, 381.59558002687055, 214.18330971539194,
                0.012616710314676947)),
            "expenses": (1210539.4280745855, 5726.498297178819, (
                5726.498297178819, 3077.130304481879, 2264.5609215349646,
                383.38864711913703, 0.0006373889055911298)),
            "commissions": (4128.4216577325005, 4128.4216577325005, (
                4128.4216577325005, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-57008629.98443952, 162311.157160328, (
                102055.04577257992, -85447.85240747094, -144155.9336166505,
                -74038.42749635295, -4.218824204112584)),
        },
        "result_pols": {
            "pols_if": (176.59296460832556, 0.5948434384047636, (
                0.5948434384047636, 0.4664160410341149, 0.26014123336189104,
                0.03337813217437369, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (176.59296460832556, 0.5948434384047636, (
                0.5948434384047636, 0.4664160410341149, 0.26014123336189104,
                0.03337813217437369, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4773486053808947, 0.0014936467832727782, (
                0.00023055895847632667, 0.0006113721113816337, 0.0012719852667562352,
                0.0007139443657179732, 4.205570104892316e-08)),
            "pols_lapse": (0.11749483302386965, 0.00039766774177218386, (
                4.9573798716133096e-05, 0.00031168093342894763, 0.0001732155434786448,
                2.185638149451232e-05, 0.0)),
            "pols_surr": (0.11749483302386965, 0.00039766774177218386, (
                4.9573798716133096e-05, 0.00031168093342894763, 0.0001732155434786448,
                2.185638149451232e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.72955657, 1.0, (
                0.00464125, 0.01561654, 0.05712264, 0.22853184, 1.0)),
            "mort_rate_mth": (16.08506768862038, 1.0, (
                0.0003875960355125274, 0.0013107870604667227, 0.004889594972384614,
                0.021389584114179683, 1.0)),
            "lapse_rate": (5.377000000000001, 0.008, (
                0.001, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.44973448335544985, 0.0006691236782786492, (
                8.337155219761971e-05, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    14: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (175.9981211699208, 0.5945633056475711, (
                0.5945633056475711, 0.4664160410341149, 0.26014123336189104,
                0.03337813217437369, 4.205570104892316e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (47711804.642241836, 149364.67832727783, (
                25203.75196787426, 61137.21113816337, 127198.52667562352, 71394.43657179731,
                4.205570104892316)),
            "claims_lapse": (8050932.044266135, 21451.330958412454, (
                20722.797705174373, 21050.0993314112, 14311.250439465164,
                2046.4189677211132, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (143135.4139267255, 448.09403498183343, (
                75.61125590362279, 183.41163341449013, 381.59558002687055,
                214.18330971539194, 0.012616710314676947)),
            "expenses": (1202852.8093394607, 3096.4506380471407, (
                2972.8165282378554, 3016.794416158705, 2220.1577662107493,
                375.87122266582065, 0.0006248910839128723)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-57108724.909774154, 162311.157160328, (
                -48974.97745719011, -85387.51651914777, -144111.5304613263,
                -74030.91007189963, -4.218811706290905)),
        },
        "result_pols": {
            "pols_if": (175.9981211699208, 0.5945633056475711, (
                0.5945633056475711, 0.4664160410341149, 0.26014123336189104,
                0.03337813217437369, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (175.9981211699208, 0.5945633056475711, (
                0.5945633056475711, 0.4664160410341149, 0.26014123336189104,
                0.03337813217437369, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4771180464224184, 0.0014936467832727782, (
                0.0002520375196787426, 0.0006113721113816337, 0.0012719852667562352,
                0.0007139443657179732, 4.205570104892316e-08)),
            "pols_lapse": (0.1174452592251535, 0.00039766774177218386, (
                0.00039766774177218386, 0.00031168093342894763, 0.0001732155434786448,
                2.185638149451232e-05, 0.0)),
            "pols_surr": (0.1174452592251535, 0.00039766774177218386, (
                0.00039766774177218386, 0.00031168093342894763, 0.0001732155434786448,
                2.185638149451232e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.72491532000001, 1.0, (
                0.005075, 0.01561654, 0.05712264, 0.22853184, 1.0)),
            "mort_rate_mth": (16.084680092584872, 1.0, (
                0.00042390358988642074, 0.0013107870604667227, 0.004889594972384614,
                0.021389584114179683, 1.0)),
            "lapse_rate": (5.376000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.44965111180325223, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    15: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (4.205570104892316e-08, 4.205570104892316e-08, (
                4.205570104892316e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_death": (4.205570104892316, 4.205570104892316, (
                4.205570104892316,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_reduction": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.012616710314676947, 0.012616710314676947, (
                0.012616710314676947,)),
            "expenses": (0.00021027850524461578, 0.00021027850524461578, (
                0.00021027850524461578,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-4.2183970937122375, 4.2183970937122375, (
                -4.2183970937122375,)),
        },
        "result_pols": {
            "pols_if": (4.205570104892316e-08, 4.205570104892316e-08, (
                4.205570104892316e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_if_pay": (4.205570104892316e-08, 4.205570104892316e-08, (
                4.205570104892316e-08,)),
            "pols_waived": (0.0, 0.0, (
                0.0,)),
            "pols_death": (4.205570104892316e-08, 4.205570104892316e-08, (
                4.205570104892316e-08,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_surr": (0.0, 0.0, (
                0.0,)),
            "pols_reinstate": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (1.0, 1.0, (
                1.0,)),
            "mort_rate_mth": (1.0, 1.0, (
                1.0,)),
            "lapse_rate": (0.008, 0.008, (
                0.008,)),
            "lapse_rate_mth": (0.0006691236782786492, 0.0006691236782786492, (
                0.0006691236782786492,)),
        },
    },
    16: {"rows": 804, "months": (0, 200, 401, 602, 803),
        "result_cf": {
            "pols_if": (257.2836776199041, 0.6460190821120291, (
                0.6460190821120291, 0.5482824985176394, 0.35278629966926206,
                0.06477463359791796, 4.205570104892316e-08)),
            "premiums": (16297672.78266519, 129526.17994437972, (
                129526.17994437972, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (49794576.945739776, 149364.67832727783, (
                10234.533715913829, 35529.18397471578, 106342.68898016092,
                110427.0038319745, 4.205570104892316)),
            "claims_lapse": (8053511.0702612195, 21451.330958412454, (
                0.0, 21351.278527336803, 18115.755245824446, 3915.2078189273448, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (149383.73083721934, 448.09403498183343, (
                30.703601147741487, 106.58755192414735, 319.0280669404828,
                331.2810114959235, 0.012616710314676947)),
            "expenses": (2270529.2974302713, 6042.090624855138, (
                5820.61900944774, 3763.3718815819016, 3390.6845205257778, 871.7331418989255,
                0.0007769735192821524)),
            "commissions": (488930.18347995565, 3885.7853983313917, (
                3885.7853983313917, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-44459258.445083246, 162768.5907235475, (
                109554.53821953901, -60750.42193555863, -128168.15681345164,
                -115545.2258042967, -4.218963788726275)),
        },
        "result_pols": {
            "pols_if": (257.2836776199041, 0.6460190821120291, (
                0.6460190821120291, 0.5482824985176394, 0.35278629966926206,
                0.06477463359791796, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (257.2836776199041, 0.6460190821120291, (
                0.6460190821120291, 0.5482824985176394, 0.35278629966926206,
                0.06477463359791796, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.49794576945739766, 0.0014936467832727782, (
                0.00010234533715913829, 0.0003552918397471578, 0.0010634268898016093,
                0.001104270038319745, 4.205570104892316e-08)),
            "pols_lapse": (0.14807331265463164, 0.0006107792914030354, (
                0.0006107792914030354, 0.0003666310679612569, 0.00023534610236892594,
                4.260334786233723e-05, 0.0)),
            "pols_surr": (0.14807331265463164, 0.0006107792914030354, (
                0.0006107792914030354, 0.0003666310679612569, 0.00023534610236892594,
                4.260334786233723e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.13267004, 1.0, (
                0.00189944, 0.00774845, 0.03557867, 0.18644227, 1.0)),
            "mort_rate_mth": (16.118711656293346, 1.0, (
                0.00015842463480264524, 0.0006480087194242756, 0.0030143656111322192,
                0.017047877803128775, 1.0)),
            "lapse_rate": (5.961594731443586, 0.011288378916846892, (
                0.011288378916846892, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.4986027928846619, 0.0009456006581478604, (
                0.0009456006581478604, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    17: {"rows": 672, "months": (0, 167, 335, 503, 671),
        "result_cf": {
            "pols_if": (162.14484889364783, 0.4870787470510135, (
                0.4870787470510135, 0.4093985121481469, 0.2693169775815359,
                0.04911851083503434, 1.0862717810033187e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (18941863.916925542, 70222.05146044202, (
                3930.559532154086, 14398.302386262545, 47039.692953529775,
                45808.21155712069, 5.431358905016594)),
            "claims_lapse": (3587685.712962417, 8704.69759439363, (
                7687.324785701191, 8684.235118354945, 7222.179658499727, 1501.5738465940433,
                0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (113651.18350155326, 421.33230876265213, (
                23.583357192924517, 86.38981431757527, 282.23815772117865,
                274.84926934272414, 0.03258815343009956)),
            "expenses": (1139005.707204003, 2706.6594617402507, (
                2435.3937352550674, 2648.00314906381, 2298.467534818897, 553.1236627214041,
                0.0016140535854234938)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-23782206.520593513, 76456.55799198567, (
                -14076.86141030327, -25816.930467998875, -56842.57830456958,
                -48137.75833577886, -5.465561112032116)),
        },
        "result_pols": {
            "pols_if": (162.14484889364783, 0.4870787470510135, (
                0.4870787470510135, 0.4093985121481469, 0.2693169775815359,
                0.04911851083503434, 1.0862717810033187e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (162.14484889364783, 0.4870787470510135, (
                0.4870787470510135, 0.4093985121481469, 0.2693169775815359,
                0.04911851083503434, 1.0862717810033187e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3788372783385108, 0.0014044410292088404, (
                7.861119064308172e-05, 0.0002879660477252509, 0.0009407938590705955,
                0.0009161642311424138, 1.0862717810033187e-07)),
            "pols_lapse": (0.10824146871250247, 0.00032586332222909293, (
                0.00032586332222909293, 0.00027374555342930096, 0.00017957685921476252,
                3.225333146125852e-05, 0.0)),
            "pols_surr": (0.10824146871250247, 0.00032586332222909293, (
                0.00032586332222909293, 0.00027374555342930096, 0.00017957685921476252,
                3.225333146125852e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (111.07485444000001, 1.0, (
                0.001935, 0.00840808, 0.04112302, 0.20223335, 1.0)),
            "mort_rate_mth": (14.979791781186877, 1.0, (
                0.0001613931856379036, 0.0007033881149549615, 0.0034932586408733535,
                0.018652117410875357, 1.0)),
            "lapse_rate": (5.376000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.44965111180325223, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    18: {"rows": 312, "months": (0, 77, 155, 233, 311),
        "result_cf": {
            "pols_if": (13.953574436288445, 0.1707772527185532, (
                0.1707772527185532, 0.0816106708825361, 0.019541555079493764,
                0.000834312414005489, 3.591481626671848e-08)),
            "premiums": (490457.67625471164, 6002.692350117606, (
                6002.692350117606, 2868.553873517982, 686.8710048778962, 29.325455617982435,
                0.0012623788556629545)),
            "claims_death": (1626818.0506154909, 11451.763102572171, (
                11258.93289361613, 10025.975502792935, 4696.831215562299, 502.4157032795897,
                0.3591481626671848)),
            "claims_lapse": (28806.298231905243, 453.2148741199607, (
                453.2148741199607, 148.0731221297478, 22.76345286814195, 0.5306139464979462,
                0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (48804.54151846473, 343.55289307716515, (
                337.7679868084839, 300.77926508378806, 140.90493646686895,
                15.072471098387691, 0.010774444880015544)),
            "expenses": (86254.71107592799, 973.9401105951181, (
                973.9401105951181, 516.9054302645343, 137.65450451035792, 6.663687342868823,
                0.0003198578913996479)),
            "commissions": (14713.730287641349, 180.08077050352819, (
                180.08077050352819, 86.05661620553946, 20.606130146336884,
                0.879763668539473, 3.787136566988863e-05)),
            "net_cf": (-1314939.6554747187, 8786.762697337072, (
                -7201.244285525614, -8209.236062958564, -4331.889234676108,
                -496.2367837179012, -0.369017957948607)),
        },
        "result_pols": {
            "pols_if": (13.953574436288445, 0.1707772527185532, (
                0.1707772527185532, 0.0816106708825361, 0.019541555079493764,
                0.000834312414005489, 3.591481626671848e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (13.953574436288445, 0.1707772527185532, (
                0.1707772527185532, 0.0816106708825361, 0.019541555079493764,
                0.000834312414005489, 3.591481626671848e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1626818050615491, 0.0011451763102572172, (
                0.001125893289361613, 0.0010025975502792935, 0.00046968312155622985,
                5.024157032795897e-05, 3.591481626671848e-08)),
            "pols_lapse": (0.008095447657004056, 0.00014202827705814844, (
                0.00014202827705814844, 3.8756578279544495e-05, 5.270746077648901e-06,
                1.136371196481077e-07, 0.0)),
            "pols_surr": (0.008095447657004056, 0.00014202827705814844, (
                0.00014202827705814844, 3.8756578279544495e-05, 5.270746077648901e-06,
                1.136371196481077e-07, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (111.96926496, 1.0, (
                0.07630657, 0.13785738, 0.2531895, 0.52540934, 1.0)),
            "mort_rate_mth": (15.34190631970116, 1.0, (
                0.006592759114219526, 0.012285128150978597, 0.024035094425473802,
                0.06021913312634519, 1.0)),
            "lapse_rate": (1.2394239145984371, 0.010000000000000002, (
                0.010000000000000002, 0.00575439937337157, 0.0033113112148259113,
                0.0017378008287493756, 0.001)),
            "lapse_rate_mth": (0.10355671355504681, 0.0008371773591205889, (
                0.0008371773591205889, 0.00048080268734118636, 0.0002763622831190027,
                0.000144932209333426, 8.337155219761971e-05)),
        },
    },
    19: {"rows": 804, "months": (0, 200, 401, 602, 803),
        "result_cf": {
            "pols_if": (257.2836776199041, 0.6460190821120291, (
                0.6460190821120291, 0.5482824985176394, 0.35278629966926206,
                0.06477463359791796, 4.205570104892316e-08)),
            "premiums": (18805007.056921374, 149453.28455120735, (
                149453.28455120735, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (30535579.040938772, 86496.89730758654, (
                10234.533715913829, 29883.281380527904, 73746.69572111999,
                45137.96069898239, 0.0)),
            "claims_lapse": (5270686.169735273, 15673.649087892667, (
                6374.535611363827, 15525.18553520556, 10901.963644419466,
                1396.3204818894083, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (149383.73083721934, 448.09403498183343, (
                30.703601147741487, 106.58755192414735, 319.0280669404828,
                331.2810114959235, 0.012616710314676947)),
            "expenses": (2320675.982915395, 6410.967835890637, (
                6219.161101584293, 3763.3718815819016, 3390.6845205257778,
                871.7331418989255, 0.0007769735192821524)),
            "commissions": (564150.2117076411, 4483.59853653622, (
                4483.59853653622, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-20035468.079212934, 127818.66494500294, (
                122110.75198466145, -49278.42634923951, -88358.37195300573,
                -47737.295334266644, -0.0133936838339591)),
        },
        "result_pols": {
            "pols_if": (257.2836776199041, 0.6460190821120291, (
                0.6460190821120291, 0.5482824985176394, 0.35278629966926206,
                0.06477463359791796, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (257.2836776199041, 0.6460190821120291, (
                0.6460190821120291, 0.5482824985176394, 0.35278629966926206,
                0.06477463359791796, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.49794576945739766, 0.0014936467832727782, (
                0.00010234533715913829, 0.0003552918397471578, 0.0010634268898016093,
                0.001104270038319745, 4.205570104892316e-08)),
            "pols_lapse": (0.14807331265463164, 0.0006107792914030354, (
                0.0006107792914030354, 0.0003666310679612569, 0.00023534610236892594,
                4.260334786233723e-05, 0.0)),
            "pols_surr": (0.14807331265463164, 0.0006107792914030354, (
                0.0006107792914030354, 0.0003666310679612569, 0.00023534610236892594,
                4.260334786233723e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.13267004, 1.0, (
                0.00189944, 0.00774845, 0.03557867, 0.18644227, 1.0)),
            "mort_rate_mth": (16.118711656293346, 1.0, (
                0.00015842463480264524, 0.0006480087194242756, 0.0030143656111322192,
                0.017047877803128775, 1.0)),
            "lapse_rate": (5.961594731443586, 0.011288378916846892, (
                0.011288378916846892, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.4986027928846619, 0.0009456006581478604, (
                0.0009456006581478604, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    20: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (141.49718844441213, 0.5540922524971593, (
                0.5540922524971593, 0.42063167931020995, 0.2141024203841909,
                0.022860198509681972, 4.205570104892316e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (27179517.109868217, 86496.89730758654, (
                30347.18789592274, 59190.78703911351, 81940.24789368492, 19084.301461768442,
                0.0)),
            "claims_lapse": (4162209.032070546, 15569.449650752937, (
                15569.449650752937, 13013.114472442638, 6121.666408652139,
                374.2615075492746, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (137916.22300017232, 448.09403498183343, (
                107.71698329507898, 238.16617746976183, 423.4577050093005,
                185.68655868873225, 0.012616710314676947)),
            "expenses": (926932.6193915023, 2804.5507439967964, (
                2770.4612624857964, 2667.313379091189, 1756.2885715585564,
                242.58085845581965, 0.0005659831074878997)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-32406574.984330438, 96482.2378387281, (
                -48794.81579245655, -75109.3810681171, -90241.66057890492,
                -19886.83038646227, -0.013182693422164847)),
        },
        "result_pols": {
            "pols_if": (141.49718844441213, 0.5540922524971593, (
                0.5540922524971593, 0.42063167931020995, 0.2141024203841909,
                0.022860198509681972, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (141.49718844441213, 0.5540922524971593, (
                0.5540922524971593, 0.42063167931020995, 0.2141024203841909,
                0.022860198509681972, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4597207433339077, 0.0014936467832727782, (
                0.0003590566109835966, 0.0007938872582325395, 0.001411525683364335,
                0.0006189551956291074, 4.205570104892316e-08)),
            "pols_lapse": (0.09437150916325164, 0.00037051599281634967, (
                0.00037051599281634967, 0.00028092340769820574, 0.00014231651379859392,
                1.4882142535789465e-05, 0.0)),
            "pols_surr": (0.09437150916325164, 0.00037051599281634967, (
                0.00037051599281634967, 0.00028092340769820574, 0.00014231651379859392,
                1.4882142535789465e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.36201132000001, 1.0, (
                0.00774845, 0.0224148, 0.07630657, 0.28063589, 1.0)),
            "mort_rate_mth": (16.0543527255094, 1.0, (
                0.0006480087194242756, 0.0018873691575832519, 0.006592759114219526,
                0.02707567020325574, 1.0)),
            "lapse_rate": (4.896000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.4095036911065333, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    21: {"rows": 41, "months": (0, 10, 20, 30, 40),
        "result_cf": {
            "pols_if": (0.00037261495717922516, 4.430095250192668e-05, (
                4.430095250192668e-05, 1.3023657314981839e-05, 2.8185515620403385e-06,
                4.657195851046346e-07, 4.205570104892316e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (13.22433682025515, 1.3496616863738393, (
                1.3496616863738393, 0.49825516692501204, 0.14606015365147534,
                0.0127014432301264, 0.012616710314676947)),
            "expenses": (1.8707016555255327, 0.2215047625096334, (
                0.2215047625096334, 0.06511828657490919, 0.014374612966405726,
                0.002422673281714309, 0.00022314923199362826)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-15.095038475780683, 1.5711664488834727, (
                -1.5711664488834727, -0.5633734534999212, -0.16043476661788106,
                -0.015124116511840709, -0.012839859546670575)),
        },
        "result_pols": {
            "pols_if": (0.00037261495717922516, 4.430095250192668e-05, (
                4.430095250192668e-05, 1.3023657314981839e-05, 2.8185515620403385e-06,
                4.657195851046346e-07, 4.205570104892316e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (0.00037261495717922516, 4.430095250192668e-05, (
                4.430095250192668e-05, 1.3023657314981839e-05, 2.8185515620403385e-06,
                4.657195851046346e-07, 4.205570104892316e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (4.408112273418383e-05, 4.498872287912798e-06, (
                4.498872287912798e-06, 1.6608505564167068e-06, 4.868671788382511e-07,
                4.233814410042133e-08, 4.205570104892316e-08)),
            "pols_lapse": (2.1982976774285486e-07, 2.6632514315942814e-08, (
                2.6632514315942814e-08, 7.603123053860595e-09, 1.560185231073064e-09,
                2.832945471196541e-10, 0.0)),
            "pols_surr": (2.1982976774285486e-07, 2.6632514315942814e-08, (
                2.6632514315942814e-08, 7.603123053860595e-09, 1.560185231073064e-09,
                2.832945471196541e-10, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (36.04936454999999, 1.0, (
                0.72336159, 0.80544969, 0.89726336, 1.0, 1.0)),
            "mort_rate_mth": (7.214121036366268, 1.0, (
                0.10155249568769742, 0.12752566473828653, 0.17273665857147202,
                0.09090909090909091, 1.0)),
            "lapse_rate": (0.328, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.027434070809424616, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    22: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (220.54277846100823, 0.6328087513062819, (
                0.6328087513062819, 0.5297939542986654, 0.3179914699485221,
                0.048332827176909704, 4.4004003604743235e-08)),
            "premiums": (17839280.124939397, 158799.19766260666, (
                158799.19766260666, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (51099958.69016671, 156284.25349250343, (
                17146.275459086453, 53122.24157134429, 127873.96196305945, 92205.3212304369,
                4.400400360474324)),
            "claims_lapse": (7510410.863123034, 22445.1006944916, (
                6084.04968300098, 22409.881175790702, 16978.06756131073, 2945.8899413395193,
                0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (153299.87607050012, 468.8527604775103, (
                51.43882637725936, 159.36672471403287, 383.6218858891784, 276.6159636913107,
                0.01320120108142297)),
            "expenses": (1935387.8449469642, 6340.027709783542, (
                6340.027709783542, 3565.1645446305743, 2879.987663686547, 589.1419299366625,
                0.0007218924531925262)),
            "commissions": (535178.4037481819, 4763.9759298782, (
                4763.9759298782, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-43394955.553116, 170035.18764955283, (
                124413.4300544802, -79256.6540164796, -148115.6390739459,
                -96016.96906540438, -4.414323454008939)),
        },
        "result_pols": {
            "pols_if": (220.54277846100823, 0.6328087513062819, (
                0.6328087513062819, 0.5297939542986654, 0.3179914699485221,
                0.048332827176909704, 4.4004003604743235e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (204.94350315886575, 0.6079471974408065, (
                0.6079471974408065, 0.4889830065953526, 0.29349603517643574,
                0.044609665622751746, 4.061429884258362e-08)),
            "pols_waived": (15.599275302142464, 0.04466003657341152, (
                0.02486155386547534, 0.04081094770331276, 0.024495434772086388,
                0.00372316155415796, 3.3897047621596144e-09)),
            "pols_death": (0.5109995869016671, 0.0015628425349250342, (
                0.00017146275459086453, 0.0005312224157134429, 0.0012787396196305945,
                0.000922053212304369, 4.4004003604743235e-08)),
            "pols_lapse": (0.1218091644046161, 0.0004689340057300877, (
                0.0004689340057300877, 0.0003541422259333273, 0.0002119199870753418,
                3.1723671465234334e-05, 0.0)),
            "pols_surr": (0.1218091644046161, 0.0004689340057300877, (
                0.0004689340057300877, 0.0003541422259333273, 0.0002119199870753418,
                3.1723671465234334e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.95968667999998, 1.0, (
                0.00324662, 0.01196622, 0.04720252, 0.20636987, 1.0)),
            "mort_rate_mth": (16.10428010903526, 1.0, (
                0.0002709550938366778, 0.001002696258428748, 0.004021301640064756,
                0.019077162793093683, 1.0)),
            "lapse_rate": (5.346134184441423, 0.008858667904100828, (
                0.008858667904100828, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.44710816429016864, 0.0007412367468943026, (
                0.0007412367468943026, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    23: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (148.0522886332522, 0.5797615274057965, (
                0.5797615274057965, 0.4401181640297398, 0.22402108259734804,
                0.0239192364539349, 4.4004003604743235e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (48101809.6055695, 156284.25349250343, (
                37569.05249456922, 83066.54484818975, 147691.70340709915, 64762.93577404337,
                4.400400360474324)),
            "claims_lapse": (7103108.880493963, 22445.1006944916, (
                22292.328583186263, 21094.279316845612, 12651.894910667983,
                1468.6381126042843, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (144305.4288167085, 468.8527604775103, (
                112.70715748370768, 249.19963454456922, 443.07511022129745,
                194.2888073221301, 0.01320120108142297)),
            "expenses": (969874.3644199014, 2934.4763722986418, (
                2898.8076370289823, 2790.8812508432497, 1837.6516549784387,
                253.81883320679813, 0.0005922032466691939)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-56319098.27930008, 169645.10844213466, (
                -62872.895872268185, -107200.90505042317, -162624.32508296688,
                -66679.68152717658, -4.414193764802416)),
        },
        "result_pols": {
            "pols_if": (148.0522886332522, 0.5797615274057965, (
                0.5797615274057965, 0.4401181640297398, 0.22402108259734804,
                0.0239192364539349, 4.4004003604743235e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (136.64756391009837, 0.5351014908323849, (
                0.5351014908323849, 0.4062150980740833, 0.20676434983900127,
                0.022076696160478845, 4.061429884258362e-08)),
            "pols_waived": (11.404724723153828, 0.04466003657341152, (
                0.04466003657341152, 0.03390306595565652, 0.017256732758346785,
                0.0018425402934560556, 3.3897047621596144e-09)),
            "pols_death": (0.481018096055695, 0.0015628425349250342, (
                0.00037569052494569225, 0.0008306654484818974, 0.0014769170340709916,
                0.0006476293577404337, 4.4004003604743235e-08)),
            "pols_lapse": (0.09874343135010256, 0.0003876807823162683, (
                0.0003876807823162683, 0.0002939376668725182, 0.00014890957064115262,
                1.5571583339661156e-05, 0.0)),
            "pols_surr": (0.09874343135010256, 0.0003876807823162683, (
                0.0003876807823162683, 0.0002939376668725182, 0.00014890957064115262,
                1.5571583339661156e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.36201132000001, 1.0, (
                0.00774845, 0.0224148, 0.07630657, 0.28063589, 1.0)),
            "mort_rate_mth": (16.0543527255094, 1.0, (
                0.0006480087194242756, 0.0018873691575832519, 0.006592759114219526,
                0.02707567020325574, 1.0)),
            "lapse_rate": (4.896000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.4095036911065333, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    24: {"rows": 829, "months": (0, 207, 414, 621, 828),
        "result_cf": {
            "pols_if": (231.61951620309833, 0.8185410536501042, (
                0.8185410536501042, 0.46917300388771127, 0.30772470127195495,
                0.059849458481550113, 3.51629529774866e-08)),
            "premiums": (460082.1448479271, 460082.1448479271, (
                460082.1448479271, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (41878600.90761611, 124884.45156126964, (
                9916.818244984954, 27901.8991150184, 84368.64475689932, 91335.97190955827,
                3.5162952977486603)),
            "claims_lapse": (21553539.869112555, 11276393.147976408, (
                11276393.147976408, 19797.745103022986, 16922.96760847861,
                3867.787486068053, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (125635.80272284833, 374.6533546838089, (
                29.75045473495486, 83.70569734505521, 253.10593427069796,
                274.00791572867485, 0.01054888589324598)),
            "expenses": (1788074.5594251587, 13294.348165209063, (
                13294.348165209063, 3284.7773640525093, 3016.7422312252843,
                821.5594385769388, 0.0006893935182389195)),
            "commissions": (13802.464345437813, 13802.464345437813, (
                13802.464345437813, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-64899571.45837417, 10853354.384338846, (
                -10853354.384338846, -51068.12727943895, -104561.46053087391,
                -96299.32674993193, -3.527533577160145)),
        },
        "result_pols": {
            "pols_if": (231.61951620309833, 0.8185410536501042, (
                0.8185410536501042, 0.46917300388771127, 0.30772470127195495,
                0.059849458481550113, 3.51629529774866e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (231.61951620309833, 0.8185410536501042, (
                0.8185410536501042, 0.46917300388771127, 0.30772470127195495,
                0.059849458481550113, 3.51629529774866e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.41878600907616104, 0.0012488445156126965, (
                9.916818244984954e-05, 0.000279018991150184, 0.0008436864475689932,
                0.0009133597190955828, 3.51629529774866e-08)),
            "pols_lapse": (0.3997550445739435, 0.24560080041067128, (
                0.24560080041067128, 0.00031374806789672034, 0.0002053413534331778,
                3.943553918732732e-05, 0.0)),
            "pols_surr": (0.3997550445739435, 0.24560080041067128, (
                0.24560080041067128, 0.00031374806789672034, 0.0002053413534331778,
                3.943553918732732e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.17403177999999, 1.0, (
                0.00145286, 0.00711315, 0.0324087, 0.16851597, 1.0)),
            "mort_rate_mth": (16.1221610911276, 1.0, (
                0.00012115236249621297, 0.0005947038487682521, 0.002741692311607369,
                0.0152609520999617, 1.0)),
            "lapse_rate": (6.9250000000000025, 0.301, (
                0.301, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.8541177771669192, 0.3000833715521976, (
                0.3000833715521976, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    25: {"rows": 827, "months": (0, 206, 413, 619, 826),
        "result_cf": {
            "pols_if": (230.2281340643912, 0.5723819425075946, (
                0.5723819425075946, 0.46858023682866434, 0.30667567347095276,
                0.059849458481550113, 3.51629529774866e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (41861094.909722716, 124884.45156126964, (
                7583.096782878937, 27866.647029874573, 84081.03361123231, 91335.97190955827,
                3.5162952977486603)),
            "claims_lapse": (10259522.307710074, 19865.158536490773, (
                17638.35481626816, 19801.18163927769, 16883.79890133726, 3867.787486068053,
                0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (125583.28472916811, 374.6533546838089, (
                22.749290348636812, 83.59994108962373, 252.24310083369693,
                274.00791572867485, 0.01054888589324598)),
            "expenses": (1766123.2913616234, 3343.4934685170383, (
                2861.9097125379726, 3280.6272791124575, 3006.458212893536,
                821.5594385769388, 0.0006758759982734504)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-54012323.79352357, 136866.83760175208, (
                -28106.11060203371, -51032.05588935435, -104223.5338262968,
                -96299.32674993193, -3.5275200596401795)),
        },
        "result_pols": {
            "pols_if": (230.2281340643912, 0.5723819425075946, (
                0.5723819425075946, 0.46858023682866434, 0.30667567347095276,
                0.059849458481550113, 3.51629529774866e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (230.2281340643912, 0.5723819425075946, (
                0.5723819425075946, 0.46858023682866434, 0.30667567347095276,
                0.059849458481550113, 3.51629529774866e-08)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.41861094909722707, 0.0012488445156126965, (
                7.583096782878937e-05, 0.00027866647029874575, 0.0008408103361123231,
                0.0009133597190955828, 3.51629529774866e-08)),
            "pols_lapse": (0.15377099341036776, 0.0003829435704548389, (
                0.0003829435704548389, 0.0003133516693018572, 0.00020464134856663168,
                3.943553918732732e-05, 0.0)),
            "pols_surr": (0.15377099341036776, 0.0003829435704548389, (
                0.0003829435704548389, 0.0003133516693018572, 0.00020464134856663168,
                3.943553918732732e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.17099028, 1.0, (
                0.00158864, 0.00711315, 0.0324087, 0.16851597, 1.0)),
            "mort_rate_mth": (16.121907455606227, 1.0, (
                0.00013248315887914863, 0.0005947038487682521, 0.002741692311607369,
                0.0152609520999617, 1.0)),
            "lapse_rate": (6.616000000000002, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.5533652819364429, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    26: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (174.53992514075026, 0.6036134986830801, (
                0.6036134986830801, 0.49770763693219255, 0.3031710582673574,
                0.045900019776454797, 1.4186649568965648e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (48715066.6011939, 183419.22408460677, (
                17142.91733317734, 55190.20480614443, 150113.52979830356,
                110737.37881701165, 14.186649568965647)),
            "claims_lapse": (9758166.20572023, 24192.246924446288, (
                21879.534732449334, 24187.068789849225, 19463.091688175162,
                6587.647124791929, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (146145.1998035817, 550.2576722538204, (
                51.42875199953202, 165.57061441843328, 450.3405893949107,
                332.21213645103495, 0.042559948706896944)),
            "expenses": (1171942.5245305034, 3201.6518390540195, (
                3018.067493415401, 3156.0681331518385, 2486.9212777082134,
                487.0677827139483, 0.0019092308076245096)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-59791320.53124821, 200014.54923596125, (
                -42091.94831104161, -82698.91234356393, -172513.88335358183,
                -118144.30586096855, -14.231118748480169)),
        },
        "result_pols": {
            "pols_if": (174.53992514075026, 0.6036134986830801, (
                0.6036134986830801, 0.49770763693219255, 0.3031710582673574,
                0.045900019776454797, 1.4186649568965648e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (174.53992514075026, 0.6036134986830801, (
                0.6036134986830801, 0.49770763693219255, 0.3031710582673574,
                0.045900019776454797, 1.4186649568965648e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.48715066601193896, 0.0018341922408460678, (
                0.0001714291733317734, 0.0005519020480614443, 0.0015011352979830356,
                0.0011073737881701164, 1.4186649568965648e-07)),
            "pols_lapse": (0.11646283267114109, 0.00040377737717844307, (
                0.00040377737717844307, 0.00033265867400299475, 0.00020185448848330454,
                2.9971820043514425e-05, 0.0)),
            "pols_surr": (0.11646283267114109, 0.00040377737717844307, (
                0.00040377737717844307, 0.00033265867400299475, 0.00020185448848330454,
                2.9971820043514425e-05, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (110.92749228000001, 1.0, (
                0.00340274, 0.0132258, 0.05782566, 0.25402179, 1.0)),
            "mort_rate_mth": (14.967497404196978, 1.0, (
                0.0002840048701789888, 0.0011088880441202376, 0.0049514465746239855,
                0.024125780197117974, 1.0)),
            "lapse_rate": (4.896000000000001, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "lapse_rate_mth": (0.4095036911065333, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    27: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (239.67608858141796, 0.9588846113070303, (
                0.9588846113070303, 0.5296224294014786, 0.23272972951207035,
                0.032481169017891075, 1.4192193405797254e-07)),
            "premiums": (415301281.66679966, 4475540.385551433, (
                4475540.385551433, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (177491016.01854166, 401753.18058701884, (
                163479.54261703903, 183555.93933813582, 346659.34713946976,
                246696.52194916017, 70.96096702898627)),
            "claims_lapse": (182863683.9961612, 988366.3414610788, (
                15177.340365273214, 430684.5736731332, 245977.4226383421, 40075.34310444684,
                0.0)),
            "claims_reduction": (165583123.98524904, 165583123.98524904, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (94768.04498049157, 241.0519083522113, (
                49.043862785111706, 110.1335636028815, 207.99560828368186,
                148.01791316949613, 0.04257658021739176)),
            "expenses": (9964176.331115462, 94305.23076756381, (
                94305.23076756381, 3635.29050088856, 2192.9431112710645, 420.15535226293815,
                0.002520173949398381)),
            "commissions": (12459038.450003989, 134266.21156654297, (
                134266.21156654297, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-133154525.15925232, 166799612.1391263, (
                4068263.016372228, -617985.9370757606, -595037.7084973665,
                -287340.0383190395, -71.00606378315305)),
        },
        "result_pols": {
            "pols_if": (239.67608858141796, 0.9588846113070303, (
                0.9588846113070303, 0.5296224294014786, 0.23272972951207035,
                0.032481169017891075, 1.4192193405797254e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (239.67608858141796, 0.9588846113070303, (
                0.9588846113070303, 0.5296224294014786, 0.23272972951207035,
                0.032481169017891075, 1.4192193405797254e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.31589348326830524, 0.0008035063611740377, (
                0.000163479542617039, 0.00036711187867627165, 0.0006933186942789395,
                0.0004933930438983204, 1.4192193405797254e-07)),
            "pols_lapse": (0.812879956256602, 0.0032558679663983983, (
                0.0032558679663983983, 0.0017973792141174416, 0.0007880079952231094,
                0.00010863218892273634, 0.0)),
            "pols_surr": (0.6503039713450991, 0.0026046943731187185, (
                0.0026046943731187185, 0.0014379033712939534, 0.0006304063961784875,
                8.690575113818908e-05, 0.0)),
            "pols_reinstate": (0.17056793296490802, 0.0006791047470298901, (
                0.0006791047470298901, 0.0003742004248128714, 0.00016840816377331375,
                2.6800164072878467e-05, 1.1552280918886104e-09)),
            "mort_rate": (110.17645791599999, 1.0, (
                0.002043954, 0.008286255000000001, 0.035168904, 0.167798043, 1.0)),
            "mort_rate_mth": (14.041623254379285, 1.0, (
                0.00017048927544494052, 0.0006931577257616173, 0.002979072315911324,
                0.015190125811868183, 1.0)),
            "lapse_rate": (31.199999999999996, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "lapse_rate_mth": (2.648921495155696, 0.003396053198917559, (
                0.003396053198917559, 0.003396053198917559, 0.003396053198917559,
                0.003396053198917559, 0.003396053198917559)),
        },
    },
    28: {"rows": 762, "months": (0, 190, 380, 570, 761),
        "result_cf": {
            "pols_if": (222.83002024827846, 0.9105565443554487, (
                0.9105565443554487, 0.5049590195568363, 0.22103729788766519,
                0.030239227946249846, 1.4192193405797254e-07)),
            "premiums": (336673198.2940197, 4249971.8313719975, (
                4249971.8313719975, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (174530920.2742474, 401753.18058701884, (
                169762.84873167882, 190966.68085720573, 362372.46216257225,
                256677.85500238396, 70.96096702898627)),
            "claims_lapse": (182085361.02627915, 988366.3414610787, (
                73848.59517250108, 419556.56290675304, 235912.54493444852,
                37332.47524679254, 0.0)),
            "claims_reduction": (165583123.98524904, 165583123.98524904, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (93880.0162572033, 241.0519083522113, (
                50.928854619503646, 114.58000851432344, 217.42347729754334,
                154.00671300143037, 0.04257658021739176)),
            "expenses": (8260918.251667178, 89552.2193492172, (
                89552.2193492172, 3398.0417828637055, 2041.9301972434043, 383.4853485299497,
                0.0024707587739199815)),
            "commissions": (10100195.948820591, 127499.15494115993, (
                127499.15494115993, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-203981201.20850083, 166799538.6940802, (
                3789258.084322821, -614035.8655553368, -600544.3607715617,
                -294547.8223107078, -71.00601436797758)),
        },
        "result_pols": {
            "pols_if": (222.83002024827846, 0.9105565443554487, (
                0.9105565443554487, 0.5049590195568363, 0.22103729788766519,
                0.030239227946249846, 1.4192193405797254e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (222.83002024827846, 0.9105565443554487, (
                0.9105565443554487, 0.5049590195568363, 0.22103729788766519,
                0.030239227946249846, 1.4192193405797254e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.312933387524011, 0.0008035063611740377, (
                0.00016976284873167883, 0.00038193336171441145, 0.0007247449243251445,
                0.0005133557100047679, 1.4192193405797254e-07)),
            "pols_lapse": (0.7556798646472814, 0.0030917219415881473, (
                0.0030917219415881473, 0.0017135706276734447, 0.0007481931502528451,
                0.00010095064349851476, 0.0)),
            "pols_surr": (0.6045438980576426, 0.0024733775532705176, (
                0.0024733775532705176, 0.0013708565021387556, 0.0005985545202022761,
                8.076051479881181e-05, 0.0)),
            "pols_reinstate": (0.15869678117775624, 0.0006400733619115152, (
                0.0006400733619115152, 0.00035704799803159745, 0.0001603013231506457,
                2.5068973377861546e-05, 1.1552280918886104e-09)),
            "mort_rate": (110.138520648, 1.0, (
                0.00223497, 0.009038718, 0.038644173, 0.18573288300000002, 1.0)),
            "mort_rate_mth": (14.038458751728419, 1.0, (
                0.00018643855758770922, 0.0007563650651286613, 0.0032788354329841285,
                0.016976482035760188, 1.0)),
            "lapse_rate": (30.479999999999997, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "lapse_rate_mth": (2.5877925375751802, 0.003396053198917559, (
                0.003396053198917559, 0.003396053198917559, 0.003396053198917559,
                0.003396053198917559, 0.003396053198917559)),
        },
    },
    29: {"rows": 613, "months": (0, 153, 306, 459, 612),
        "result_cf": {
            "pols_if": (113.05643520385141, 0.5791091760829179, (
                0.5791091760829179, 0.3278933714281083, 0.1302122679355838,
                0.013061783273043429, 1.4192193405797254e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (138712324.26123604, 401753.18058701884, (
                309857.01147248544, 278194.08934500883, 384871.94962424086,
                156531.78790858213, 70.96096702898627)),
            "claims_lapse": (107984750.06275372, 902792.4879516553, (
                902792.4879516553, 319108.9621421346, 149397.8726655372, 16333.643356338585,
                0.0)),
            "claims_reduction": (165583123.98524904, 165583123.98524904, (
                165583123.98524904, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (83134.43745329988, 241.0519083522113, (
                92.95710344174563, 166.91645360700528, 230.9231697745445, 93.91907274514928,
                0.04257658021739176)),
            "expenses": (717092.6058833826, 2895.5458804145896, (
                2895.5458804145896, 2079.240389025737, 1068.1351366398321,
                138.60503433497178, 0.0019481764317444054)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-413080425.3525755, 166798761.987657, (
                -166798761.987657, -599549.2083297762, -535568.8805961924,
                -173097.9553720008, -71.0054917856354)),
        },
        "result_pols": {
            "pols_if": (113.05643520385141, 0.5791091760829179, (
                0.5791091760829179, 0.3278933714281083, 0.1302122679355838,
                0.013061783273043429, 1.4192193405797254e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (113.05643520385141, 0.5791091760829179, (
                0.5791091760829179, 0.3278933714281083, 0.1302122679355838,
                0.013061783273043429, 1.4192193405797254e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.2771147915109996, 0.0008035063611740377, (
                0.0003098570114724854, 0.0005563881786900176, 0.0007697438992484817,
                0.0003130635758171643, 1.4192193405797254e-07)),
            "pols_lapse": (0.3830045718580771, 0.001965633279063887, (
                0.001965633279063887, 0.0011116538090882105, 0.0004395936978295596,
                4.329533030986855e-05, 0.0)),
            "pols_surr": (0.306403663826279, 0.0015725066232511096, (
                0.0015725066232511096, 0.0008893230472705683, 0.0003516749582636477,
                3.4636264247894845e-05, 0.0)),
            "pols_reinstate": (0.08141885690203543, 0.0004086696158768032, (
                0.0004086696158768032, 0.0002342411824654535, 9.713062026953863e-05,
                1.1653124403892076e-05, 1.1552280918886104e-09)),
            "mort_rate": (109.53221202299999, 1.0, (
                0.006401835000000001, 0.020173319999999998, 0.068675913, 0.252572301, 1.0)),
            "mort_rate_mth": (13.987829379568879, 1.0, (
                0.0005350580240643943, 0.0016968570491886492, 0.0059114545154015374,
                0.023967904632383297, 1.0)),
            "lapse_rate": (24.52, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "lapse_rate_mth": (2.081780610936464, 0.003396053198917559, (
                0.003396053198917559, 0.003396053198917559, 0.003396053198917559,
                0.003396053198917559, 0.003396053198917559)),
        },
    },
    30: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (112.4773260277685, 0.5772410369500091, (
                0.5772410369500091, 0.3278933714281083, 0.1302122679355838,
                0.013061783273043429, 1.4192193405797254e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (138402467.24976355, 401753.18058701884, (
                168265.62034746687, 278194.08934500883, 384871.94962424086,
                156531.78790858213, 70.96096702898627)),
            "claims_lapse": (107081957.57480207, 450629.44884751696, (
                450629.44884751696, 319108.9621421346, 149397.8726655372,
                16333.643356338585, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (83041.48034985813, 241.0519083522113, (
                100.95937220848013, 166.91645360700528, 230.9231697745445,
                93.91907274514928, 0.04257658021739176)),
            "expenses": (713045.2366763352, 2886.205184750045, (
                2886.205184750045, 2079.240389025737, 1068.1351366398321,
                138.60503433497178, 0.0019099768938670642)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-246280511.54159182, 621882.2337519423, (
                -621882.2337519423, -599549.2083297762, -535568.8805961924,
                -173097.9553720008, -71.00545358609753)),
        },
        "result_pols": {
            "pols_if": (112.4773260277685, 0.5772410369500091, (
                0.5772410369500091, 0.3278933714281083, 0.1302122679355838,
                0.013061783273043429, 1.4192193405797254e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (112.4773260277685, 0.5772410369500091, (
                0.5772410369500091, 0.3278933714281083, 0.1302122679355838,
                0.013061783273043429, 1.4192193405797254e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.27680493449952714, 0.0008035063611740377, (
                0.00033653124069493376, 0.0005563881786900176, 0.0007697438992484817,
                0.0003130635758171643, 1.4192193405797254e-07)),
            "pols_lapse": (0.38103893857901316, 0.0019591983920840697, (
                0.0019591983920840697, 0.0011116538090882105, 0.0004395936978295596,
                4.329533030986855e-05, 0.0)),
            "pols_surr": (0.30483115720302795, 0.0015673587136672557, (
                0.0015673587136672557, 0.0008893230472705683, 0.0003516749582636477,
                3.4636264247894845e-05, 0.0)),
            "pols_reinstate": (0.08101018728615862, 0.0004073511576274871, (
                0.0004073511576274871, 0.0002342411824654535, 9.713062026953863e-05,
                1.1653124403892076e-05, 1.1552280918886104e-09)),
            "mort_rate": (109.525810188, 1.0, (
                0.006973605, 0.020173319999999998, 0.068675913, 0.252572301, 1.0)),
            "mort_rate_mth": (13.987294321544814, 1.0, (
                0.0005829995082696771, 0.0016968570491886492, 0.0059114545154015374,
                0.023967904632383297, 1.0)),
            "lapse_rate": (24.48, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "lapse_rate_mth": (2.078384557737546, 0.003396053198917559, (
                0.003396053198917559, 0.003396053198917559, 0.003396053198917559,
                0.003396053198917559, 0.003396053198917559)),
        },
    },
    31: {"rows": 601, "months": (0, 150, 300, 450, 600),
        "result_cf": {
            "pols_if": (106.23059052414969, 0.556792369780837, (
                0.556792369780837, 0.3149458174117392, 0.12367622989255887,
                0.012054015324748675, 1.4192193405797254e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (136581545.38631332, 401753.18058701884, (
                162304.83889526807, 293073.41293362196, 365553.2038231029,
                144454.74487043152, 70.96096702898627)),
            "claims_lapse": (102166744.71334851, 442333.02387805196, (
                442333.02387805196, 310024.9641026356, 142681.08355210986,
                15093.927652742273, 0.0)),
            "claims_reduction": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (81948.92723178798, 241.0519083522113, (
                97.38290333716085, 175.84404776017317, 219.33192229386174,
                86.67284692225891, 0.04257658021739176)),
            "expenses": (669571.9436126216, 2783.961848904185, (
                2783.961848904185, 1997.1372433211598, 1014.519820672651,
                125.40304983974093, 0.0019099768938670642)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-239499810.9705062, 620784.0145513676, (
                -607519.2075255613, -605271.3583273389, -509468.1391181793,
                -159760.74841993582, -71.00545358609753)),
        },
        "result_pols": {
            "pols_if": (106.23059052414969, 0.556792369780837, (
                0.556792369780837, 0.3149458174117392, 0.12367622989255887,
                0.012054015324748675, 1.4192193405797254e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (106.23059052414969, 0.556792369780837, (
                0.556792369780837, 0.3149458174117392, 0.12367622989255887,
                0.012054015324748675, 1.4192193405797254e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.2731630907726266, 0.0008035063611740377, (
                0.00032460967779053616, 0.0005861468258672439, 0.0007311064076462058,
                0.00028890948974086305, 1.4192193405797254e-07)),
            "pols_lapse": (0.35983706038419533, 0.0018897941167924396, (
                0.0018897941167924396, 0.0010675821649038207, 0.00041752817990225197,
                3.995492530658192e-05, 0.0)),
            "pols_surr": (0.2878696546471736, 0.0015118352934339516, (
                0.0015118352934339516, 0.0008540657319230565, 0.0003340225439218016,
                3.1963940245265536e-05, 0.0)),
            "pols_reinstate": (0.07660090803179805, 0.00039312665581277745, (
                0.00039312665581277745, 0.0002252752504342454, 9.25664642322238e-05,
                1.0841031549173986e-05, 1.1552280918886104e-09)),
            "mort_rate": (109.44910053299999, 1.0, (
                0.006973605, 0.022106052, 0.068675913, 0.252572301, 1.0)),
            "mort_rate_mth": (13.980881326953847, 1.0, (
                0.0005829995082696771, 0.0018611036993101404, 0.0059114545154015374,
                0.023967904632383297, 1.0)),
            "lapse_rate": (24.04, 0.04, (
                0.04, 0.04, 0.04, 0.04, 0.04)),
            "lapse_rate_mth": (2.041027972549453, 0.003396053198917559, (
                0.003396053198917559, 0.003396053198917559, 0.003396053198917559,
                0.003396053198917559, 0.003396053198917559)),
        },
    },
    32: {"rows": 805, "months": (0, 201, 402, 603, 804),
        "result_cf": {
            "pols_if": (251.4444469802633, 1.0, (
                0.0, 0.5622961097666199, 0.24862024577533184, 0.036160903779749086,
                1.4192193405797254e-07)),
            "premiums": (470229437.426733, 4667444.166666667, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (179325769.1915166, 401753.18058701884, (
                0.0, 163909.17774794588, 336679.3716814516, 274644.33894262416,
                70.96096702898627)),
            "claims_lapse": (182890390.93960387, 988366.3414610788, (
                0.0, 444570.77493546804, 259264.21093081372, 44456.701630506956, 0.0)),
            "claims_reduction": (165583123.98524904, 165583123.98524904, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (95318.47093238405, 241.0519083522113, (
                0.0, 98.34550664876754, 202.00762300887098, 164.7866033655745,
                0.04257658021739176)),
            "expenses": (24109754.18652326, 13015553.124758638, (
                0.0, 3859.560307578389, 2389.5282204270393, 486.65127867027604,
                0.002674428756493157)),
            "commissions": (36447946.32693669, 23988907.87693271, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-118222865.67402886, 166799841.40576968, (
                0.0, -612437.858497641, -598535.1184557013, -319752.478455167,
                -71.00621803796015)),
        },
        "result_pols": {
            "pols_if": (251.4444469802633, 1.0, (
                0.0, 0.5622961097666199, 0.24862024577533184, 0.036160903779749086,
                1.4192193405797254e-07)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (251.4444469802633, 1.0, (
                0.0, 0.5622961097666199, 0.24862024577533184, 0.036160903779749086,
                1.4192193405797254e-07)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3177282364412802, 0.0008035063611740377, (
                0.0, 0.0003278183554958918, 0.0006733587433629032, 0.0005492886778852484,
                1.4192193405797254e-07)),
            "pols_lapse": (0.8528396965236269, 0.0033955237351494505, (
                0.0, 0.0019084742137369828, 0.0008420408188665687, 0.00012093893938530553,
                0.0)),
            "pols_surr": (0.6822717635587189, 0.0027164189881195605, (
                0.0, 0.0015267793709895863, 0.000673632655093255, 9.675115150824442e-05,
                0.0)),
            "pols_reinstate": (0.17056793296490802, 0.0006791047470298901, (
                0.0, 0.00039695591389765465, 0.00017940283918361165, 2.9553608397649483e-05,
                1.1552280918886104e-09)),
            "mort_rate": (110.198889084, 1.0, (
                0.0, 0.006973605, 0.032020803, 0.167798043, 1.0)),
            "mort_rate_mth": (14.043494121778927, 1.0, (
                0.0, 0.0005829995082696771, 0.0027083825826935692, 0.015190125811868183,
                1.0)),
            "lapse_rate": (31.679999999999993, 0.04, (
                0.0, 0.04, 0.04, 0.04, 0.04)),
            "lapse_rate_mth": (2.689674133542707, 0.003396053198917559, (
                0.0, 0.003396053198917559, 0.003396053198917559, 0.003396053198917559,
                0.003396053198917559)),
        },
    },
}
# END generated fingerprint: WholeLife_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# WholeLife's own: the comparison on the splice grid (TestTheSplice, whose fixture builds
# it), at the contract's extremes, where the caps on mortality and on the lapse bind, on a
# point counting no policy, at an infinite total, where a plain total parts from S's, at a
# 20년납 footing past the age cache and on keys written as floats; the refusals; the
# deepest calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _whole_life_c4_also, the spec's
# c4_also, which the conventions' C4 passes on the committed points: every cell of a code
# at every code it takes, in every month of the frame and the month after it, the count at
# AFT_DECR, which no swept cell reads outside the last month, among them, and the premiums
# paid at every month-end of the frame (UKLIB-SEC-PLAN.md, M15).
# TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _whole_life_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _WHOLE_LIFE_CODED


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

    Each such cell is asked every code of the caches' inner width, ``width``, and the code
    past it, in the point's first month on the books, and the codes it takes are those it
    does not refuse by its parameter's name, ``invalid timing`` or ``invalid kind``.  A
    refused call caches nothing.
    """
    taken, lines, t = {}, [], proj.t_entry()
    for cell, parameters in sorted(_coded_cells(proj).items()):
        taken[cell] = set()
        for code in range(width + 1):
            try:
                proj.cells[cell](t, code)
            except Exception as err:            # a code the cell does not take
                if _raised(err) != f"ValueError: invalid {parameters[-1]}":
                    lines.append(f"{cell}{(t, code)} raised {_raised(err)}")
                continue
            taken[cell].add(code)
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_whole_life_c4_also` asks of each
    cell of a code, and of ``cum_prem_pp``, the arguments of each call, over the point's
    frame; its References, its frame and its month-ends are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.base, self.end = proj.d_base(), proj.end_mth()
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months

    def d_base(self):
        return self.base

    def end_mth(self):
        return self.end

    def cum_prem_pp(self, d):
        self.asked.setdefault("cum_prem_pp", set()).add((d,))


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A WholeLife row runs up to 1,332 months, with its cells
# of the month-end and of the policy month besides, about 48,500 values on a committed
# point, so ten rows a chunk (M4, *Measured*).
C4_CHUNK = 10


# The contract's extremes (product-spec.md, held by proj_len() and Data): the longest cover,
# a 전기납 point issued at the youngest issue age, 15, to the terminal age, 115, 1,212
# months, every module on, issued now and future_horizon_mth, 120 months, after it, and
# restated in force in its last covered month, its pipeline twelve lags, opened with S's
# state there; and the oldest issue age, 65, on the 10년납 감액 point with every module
# on, to the same terminal age.  The variant 17 of VARIANTS, S point 1 issued at 15, is the
# first; the second is S point 10 at 65, the premium S's loading rule gives it.
EXTREMES = {
    17: (1, {"issue_age": YOUNGEST, "prem_term": 0, "premium_annual": 732323,
             "waiver_rate": 0.004, "reinstate_rate": 0.2, "reduce_year": 20,
             "reduce_frac": 0.3, "loan_util": 1.0, "loan_year": 30}),
    34: (10, {"issue_age": 65, "premium_annual": 113637190, "waiver_rate": 0.004,
              "loan_util": 1.0, "loan_year": 20, "bonus_rate": 0.15}),
}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, and their pipeline, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, read under :data:`SPLICED_REFS`, its
    twin issued at the valuation date, the same issued ``future_horizon_mth``, 120 months,
    after it, and the same restated in force in its last covered month, opened with S's
    state there; so ``t`` reaches 1,333, the policy month-end ``d`` 1,212, the policy month
    ``u`` 1,211, the attained age ``y`` 115 and the pipeline's ``lag`` 12, the furthest
    ``spec_sec.py`` sizes for.  S's tables serve: the mortality table runs from 15 to 115.
    Returns ``(rows, pipe)``.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(**changes, policy_id=f"WL-KR-70{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        last = {p: _point(s, p).proj_len() - 1 for p in EXTREMES}
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES))
        sec_rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return sec_rows, companions[PIPE]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, the 전기납 point from 15 and the 10년납 point
    from 65, each to the terminal age, every module on, issued now and 120 months on and
    in force in their last month, under :data:`SPLICED_REFS`, read every cache as far as
    ``spec_sec.py`` sizes it for, each read over every cell of its parameter: ``t`` to
    1,333, the roll-forward's month after the month after the 1,332-month frame; the
    policy month-end ``d`` to 1,212, the longest cover's last; the policy month ``u`` to
    1,211, the prospective account's annuities at its last month-end but one; the attained
    age ``y`` to 115, the terminal age; the pipeline's ``lag`` to 12, on the point in force
    in its last month; and every timing and kind.  modelx sweeps every row fully, and the
    compiled model must agree everywhere.  A cache one too small for the contract raises
    ``IndexError`` compiled where modelx reads on, and fails here, though the spec check
    passes it, which holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows, pipe = _contract_extremes(tmp_path / "rows")
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits={PIPE: pipe})
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(model.Projection, ref, value)
        reach = {"t": set(), "d": set(), "u": set(), "y": set(), "lag": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _whole_life_c4_also(p)
            for name, cells in (("t", {"pols_if_at", "claims"}), *PARAM_CELLS.items()):
                if name in reach:
                    reach[name] |= {args[0] for cell in cells
                                    for args in _cached_args(p.cells[cell])}
            del p
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 1333, "d": 1212, "u": 1211, "y": 115, "lag": 12}, {
            name: max(args) for name, args in reach.items()}
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, refs=SPLICED_REFS,
                                also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_caps_bind(sec_build,
                                                                              tmp_path):
    """C4 where ``mort_rate`` caps the annual rate at 1 and ``lapse_rate`` the annual lapse
    at 1: compiled, every cell is modelx's.

    The rows of the caps' test, the anchor cell's twin at a best-estimate factor of
    :data:`CAPPED_FACTOR` and the bonus point's twin, go beside the build, read under a
    bonus-date spike of :data:`CAPPED_SPIKE`; and the same two restated in force the month
    before each cap binds, by the generator from S under the same factor and spike.  modelx
    sweeps them fully, and the compiled model must agree at every argument modelx caches,
    identically on x86-64 and to 1e-12 relative elsewhere
    (``kr_sec_support.compiled_mismatches``, which reads ``exact_here()``).  No other
    compiled test reaches the side of ``min(..., 1.0)`` that returns 1, where every life
    in force dies in the year, nor the lapse's, where every survivor lapses.
    """
    build = sec_build(SEC)
    refs = {**SPLICED_REFS, "lapse_bonus_spike": CAPPED_SPIKE}
    table = _s_table().loc[[1, 8]].assign(mort_be_factor=[CAPPED_FACTOR, 1.0])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("capped_s"))
    try:
        for ref, value in refs.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(SPEC, derived=((1, CAPPED_MTH - 1), (8, SPIKE_MTH - 1)),
                                   future=())
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    folder = compiled_case(build, tmp_path / "capped", model_points=rows,
                           edits={PIPE: companions[PIPE]})
    found = compiled_mismatches(build, folder, refs=refs, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_counting_no_policy(sec_build,
                                                                            tmp_path):
    """C4 on a point counting no policy in force: compiled, its pipeline brings its lapses
    back as modelx's does.

    The rows of the count-0 test (:func:`_counting_none`), S's 감액 and 부활 point restated
    where it counts no policy in force and holds its lapses in its pipeline, at months 1
    and 12, built by the generator from S on :data:`LAPSE_YEAR_1_AT_1`'s table under
    :data:`SPLICED_REFS`, go beside the build with that table.  The pipeline's lives,
    counted as the policies are, come back into the count, with no ratio to it.  modelx
    sweeps every row fully, and the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    s, rows, pipe = _counting_none(tmp_path / "s")
    _release_all(s)
    s.close()
    held = rows[rows["row_kind"] == "derived"]
    assert (held["policy_count"] == 0.0).all() and (pipe["pols_lapse_init"] > 0.0).any()
    folder = compiled_case(build, tmp_path / "none", model_points=rows,
                           edits={**LAPSE_YEAR_1_AT_1, PIPE: pipe})
    found = compiled_mismatches(build, folder, refs=SPLICED_REFS,
                                also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_total(
        sec_build, tmp_path):
    """C4 where the death claim passes the largest float: compiled, the claims total is
    modelx's infinity, its carried error, NaN, not added back.

    The twin of :func:`_infinite_total_row`, S point 1's at a count of 1e305, goes beside
    the build.  modelx sweeps the row fully, the total in every month among it, and the
    compiled model must agree everywhere, so that a compiled loop whose finite guard
    compiled otherwise than modelx runs it parts here (JPLIB-SEC-PLAN.md §4, *Decided at
    the review of M8*).
    """
    build = sec_build(SEC)
    table, pipe = _infinite_total_row()
    folder = compiled_case(build, tmp_path / "infinite", model_points=table,
                           edits={PIPE: pipe})
    found = compiled_mismatches(build, folder, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_a_plain_total_parts(
        sec_build, tmp_path):
    """C4 on the point where a total added left to right parts from S's, and on the row
    where its order shows: compiled, the total is modelx's, the compensated loop's in S's
    order.

    The twin of :data:`PLAIN_POINT`, S point 10 at :data:`PLAIN_COUNT` policies, whose
    three kinds paid in its 감액 month sum to one float compensated and to another left to
    right (:func:`test_the_all_total_is_s_total_bit_for_bit`), goes beside the build, and
    so does the order row, :data:`ORDER_ROW` on S point 10's committed twin with
    :func:`_order_flat`'s lapse table, whose kinds in its 감액 month sum to one float in
    S's order and to another reversed (M4's review, finding 1).  modelx sweeps each row
    fully, and the compiled model must agree everywhere, so that a compiled loop that
    dropped the compensation, or ran the kinds in another order, parts here.
    """
    build = sec_build(SEC)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[10]].assign(
                                      pols_if_init=PLAIN_COUNT)),
                      name=_name("plain_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=())
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    folder = compiled_case(build, tmp_path / "plain", model_points=rows,
                           edits={PIPE: companions[PIPE]})
    found = compiled_mismatches(build, folder, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)
    twin = _label(_committed(), "twin", 10, 0)
    folder = compiled_case(build, tmp_path / "order",
                           model_points=_committed().loc[[twin]].assign(**ORDER_ROW),
                           edits={PIPE: _committed_pipe().iloc[0:0], LAPSE: _order_flat})
    found = compiled_mismatches(build, folder, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


# The mortality table run on past the terminal age, its rate 1 at every age from 115 to
# 145, and the 20년납 footing of the 표준해약공제액 set to 80 years: annuity_due_20yr at the
# issue age then reads the table to an attained age of x + 79, 119 on the anchor cell and
# 144 on the 전기납 point from 65, past the y cache, which spec_sec.py sizes from the
# contract to the terminal age, 115.  The
# annuity reads the table, not that cache (its docstring).  Every product that reads a key
# an input supplies carries a case whose key lies past the contract's cache
# (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*).
FOOTING_PAST_THE_CACHE = 80.0


def _run_on(table):
    """*mort_table.csv* with each sex's rate at its last age, 115, written again at every
    age from 116 to 145."""
    extra = [table[(table["sex"] == sex) & (table["age"] == OMEGA)].assign(age=a)
             for sex in ("M", "F") for a in range(OMEGA + 1, OMEGA + 31)]
    return pd.concat([table, *extra], ignore_index=True)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_a_footing_past_the_age_cache(
        sec_build, tmp_path):
    """C4 at a 20년납 footing past the attained-age cache: compiled, the 표준해약공제액 reads
    the mortality table at ages the cache does not hold, as modelx does.

    The committed table, on the mortality table of :func:`_run_on`, under a footing of
    :data:`FOOTING_PAST_THE_CACHE` years: each point's 20년납 net premium reads the
    annuity at its issue age, and the annuity the table's rates to 79 years past it, ages
    up to 144 on the 전기납 point from 65, 119 on the anchor cell.  Data
    accepts the table, its terminal age still 115, and the frame the footing.  modelx
    sweeps every point, every check closing, and the compiled model must agree
    everywhere: an annuity read through ``mort_rate_at_age``'s cache would raise
    ``IndexError`` there.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "footing", edits={MORT: _run_on})
    refs = {"surr_chg_prem_years": FOOTING_PAST_THE_CACHE}
    model = mx.read_model(folder, name=_name("footing"))
    try:
        model.Projection.surr_chg_prem_years = FOOTING_PAST_THE_CACHE
        assert (model.Data.mort_age_last(), list(model.Data.omega_age())) == (
            OMEGA + 30, [OMEGA, OMEGA])
        p = projection(model, point_keys(model)[0])
        assert p.age_at_entry() + int(FOOTING_PAST_THE_CACHE) - 1 > OMEGA
        assert all(p.cells[check]() is True for check in CHECK_CELLS)
        del p
    finally:
        _release_all(model)
        model.close()
    found = compiled_mismatches(build, folder, refs=refs, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


# The committed table's whole numbers, and its labels, written as floats, and the
# mortality table's ages.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "prem_term", "loan_year", "reduce_year",
                 "sum_assured", "premium_annual")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 40.0 as 40, as modelx does.

    The committed table with its labels written ``1.0`` to ``32.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the pipeline's labels and lags as floats, its lives
    as the committed file writes them, and the mortality table's ages as floats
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
    # The pipeline's lives go back as the committed file writes them, text for text, so that
    # the copy reads the very floats the committed pipeline reads: pandas' default parser
    # can read a float, written again, to the float an ulp away (T4 keeps them so too).
    pipe = pd.read_csv(model_path(SEC).parent / PIPE, dtype={"pols_lapse_init": str})
    pipe = pipe.assign(point_id=pipe["point_id"].astype(float),
                       lag=pipe["lag"].astype(float))
    folder = compiled_case(build, tmp_path / "floats", model_points=floats,
                           edits={**FLOAT_KEYS, PIPE: pipe})
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    assert all(pd.read_csv(folder.parent / PIPE)[c].dtype == float
               for c in ("point_id", "lag"))
    assert pd.read_csv(folder.parent / MORT)["age"].dtype == float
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
    found = compiled_mismatches(build, folder, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_table_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, ``Data.mort_age_first()`` the
    shipped first age moved and ``Data.omega_age()`` each terminal age moved, where an
    array padded from age 0 raised ``MemoryError``
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`): read in a child,
    each space's class from an extension module.  Modelx's are read from the shipped model
    read afresh, no point swept, and closed: ``sec_model`` would sweep the committed model
    for them and hold it to the module's end.  And the first point's ``proj_len`` and
    ``result_cf`` on the moved table, asked in the same child, are modelx's, modelx's read
    from the moved table afresh and closed: each refused, in modelx's words, by
    ``proj_len``, which reads the terminal age against ``omega_age_max``.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "moved", edits={MORT: _moved_mortality})
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {}, "calls": {0: [("proj_len", ()), ("result_cf", ())]},
                        "data": ["mort_age_first", "mort_table_array", "omega_age"]})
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
        kind, ages = got["data"]["omega_age"]
        assert kind == "ok" and list(ages) == [OMEGA + MOVED_AGES] * 2, ages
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
    assert want[0][0] == want[1][0] == "raised", want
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
# of the five files by absolute path.  A refusal names a file by its Reference, so the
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
CASE_FILES = {"model_point_file": TABLE, "reinstate_pipeline_file": PIPE,
              "mort_table_file": MORT, "lapse_table_file": LAPSE}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 15.5 to 15, and a
# NaN or an infinity cannot be set at all, which raises as it is set.  The Projection
# docstring and model-sec.md say to set each bound whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.  The
# bounds on the cover and every other Reference the model computes with are floats, as
# set (Projection's docstring).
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


# Projection's idx past the extract's last row, 32, and -1, beside the last row, 31, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(32, "point_id", ()), (32, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (13,)), (31, "point_id", ()),
             (31, "proj_len", ()), (31, "net_cf", (13,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first row, the anchor
# cell's twin, issued at 40 and covered 912 months: a month either side of the t cache; a
# timing and a kind past their codes; a policy month-end past the d cache and a policy
# month past the u cache, in cells of each; an attained age past the y cache, in each of
# its four cells; a lag past the lag cache.  And each cell inside its cache that reads past
# another's (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*), every one a compiled
# call of each cell at its cache's last argument found, on this row and on the longest
# cover's two (M4): the count's roll-forward and the decrement sum's residuals at 1,333,
# the t cache's last month, which read the count and the running totals at 1,334, past
# it; at the d cache's last month-end, 1,212, the prospective account and its residual,
# which read the annuity of the month 1,212, the account's roll-forward, which reads the
# month's rate there, and the loan's, which reads its draw there, each past the u cache;
# and the monthly rate in the u cache's last month, 1,211, which reads the annual rate at
# the attained age then, 140 on this row, past the y cache.  modelx answers a month
# outside cover with zero, the count's residual there among them, and the decrement sum's
# residual with the rounding about zero its running totals closed the frame on, -2.0e-15
# on this row (None: a float modelx computes); refuses a code it does not take, a lag the
# pipeline does not hold and an age past the table, the account's roll-forward and the
# monthly rate there among them; and computes 0.0 past cover at every month-end and
# month.
COMPILED_ONLY = [
    ("net_cf", (1334,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (1333,), ("ok", 0.0)),
    ("check_decrement_sum_resid", (1333,), None),
    ("pols_if_at", (0, NO_TIMING), ("raised", "ValueError: invalid timing")),
    ("claims", (0, NO_KIND), ("raised", "ValueError: invalid kind")),
    ("pol_val_pp", (1213,), ("ok", 0.0)), ("cv_pp", (1213,), ("ok", 0.0)),
    ("annuity_due_mth", (1212,), ("ok", 0.0)), ("loan_draw", (1212,), ("ok", 0.0)),
    ("mort_rate_at_age", (116,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                            f"mort_table.csv has no rate at attained age "
                                            f"116")),
    ("epv_death", (116,), ("ok", 0.0)), ("annuity_due", (116,), ("ok", 0.0)),
    ("annuity_due_20yr", (116,), ("ok", 0.0)),
    ("pols_lapse_init", (13,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                          f"{PIPE} holds no lag 13")),
    ("check_pol_val_roll_fwd_resid", (1212,), ("raised", f"ValueError: point_id "
                                                         f"{EXTRACT_LABELS[0]}: "
                                                         f"mort_table.csv has no rate at "
                                                         f"attained age 141")),
    ("prosp_val_pp", (1212,), ("ok", 0.0)),
    ("check_pol_val_prosp_resid", (1212,), ("ok", 0.0)),
    ("check_loan_roll_fwd_resid", (1212,), ("ok", 0.0)),
    ("mort_rate_mth_at", (1211,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                             f"mort_table.csv has no rate at attained age "
                                             f"140")),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    pipeline, the edits, the References, [(position, cell, arguments)], the Data cells to
    read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    with its pipeline relabelled with it, so that a refusal naming a point by ``idx + 1``
    names another; a case that edits the committed table edits it first, by its own labels,
    and is then relabelled.  A position, not a label, since a table ``Data`` refuses has
    no keys to give: each is the row's place in the table written, ``Projection``'s
    ``idx``, which the test indexes ``Projection`` by in modelx too.  A case that sets an
    int Reference to a value the compiled model cannot hold as set is left out
    (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed, pipe = _committed(), _committed_pipe()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def lines(edit=None):
        table = edit(pipe.copy()) if edit is not None else pipe
        if "point_id" not in table:          # a pipeline that lost the column
            return table
        return table.assign(point_id=table["point_id"].map(lambda p: relabel.get(p, p)))

    def at(point):
        return list(committed.index).index(point)

    held = _label(committed, "derived", 10, 179)
    future = _label(committed, "future", 10, -13)
    some = (1, 6, held, future)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), lines(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in MALFORMED_PIPE:
        cases.append((case, extract(), lines(edit), None, {},
                      [(at(held), "result_cf", ())], ("reinstate_pipeline",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in some]
            if ref.endswith("_tol"):
                calls += [(at(held), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), lines(), None, {ref: value}, calls, ()))
    for case, ref, value, readers, outcome, _ in REFERENCE_DOMAINS:
        if outcome == "refused":
            points = some if readers == "all" else _readers(committed, readers)
            cases.append((case, extract(), lines(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in points], ()))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, extract(), lines(), {file: edit}, {},
                      [(at(1), "result_cf", ())], (cell,)))
    for case, edit, refs, point, *_ in NOT_ISSUED:
        cases.append((case, extract(edit), lines(), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, edit, pipe_edit, point, _ in SHORT_PIPE:
        cases.append((case, extract(edit), lines(pipe_edit), None, {},
                      [(at(point), "result_cf", ()), (at(point), "pols_lapse_init", (1,))],
                      ()))
    for case, edit, pipe_edit, refs, point, _ in REFUSAL_ORDER:
        if _held_compiled(refs):
            cases.append((case, extract(edit), lines(pipe_edit), None, refs,
                          [(at(point), "result_cf", ())], ()))
    cases.append(("past its cover", extract(_set("duration_mth", [_PAST_COVER], 912)),
                  lines(), None, {},
                  [(at(_PAST_COVER), "result_cf", ()), (at(_PAST_COVER), "proj_len", ())],
                  ()))
    cases.append(("an age outside the mortality table", extract(), lines(), None, {},
                  [(at(1), "mort_rate_at_age", (14,)), (at(1), "mort_rate_at_age", (115,)),
                   (at(1), "annuity_due_20yr", (14,))], ()))
    cases.append(("a 20년납 footing past the terminal age", extract(), lines(), None,
                  {"surr_chg_prem_years": 200.0},
                  [(at(p), "result_cf", ()) for p in some]
                  + [(at(1), "annuity_due_20yr", (40,))], ()))
    terminal = {MORT: _then(_dropped(lambda t: t["age"] > 56),
                            _written("mort_rate", 1.0, lambda t: t["age"] == 56))}
    cases.append(("a terminal age inside the 20년납 footing", extract(), lines(), terminal,
                  {}, [(at(p), "result_cf", ()) for p in some], ()))
    cases.append(("a lag the pipeline does not hold", extract(), lines(), None, {},
                  [(at(point), "pols_lapse_init", (k,))
                   for point, k in ((held, 0), (1, 1), (1, 12))], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), _not_held_pipe(pipe), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(), lines(), None, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), lines(), None,
                          {"Data.future_horizon_mth": horizon},
                          [(at(future), "result_cf", ())], ("model_point_table",)))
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
    by T5's tables.  Every refusal of a call that names the point it projects, ``point_id
    108: ...``, from :func:`proj_len`, the pipeline's accessor, the mortality table's
    readers and the 20년납 footing's annuity, names that row's label, the References held
    alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    cases = [(case, table, (pipe, edits), refs, calls)
             for case, table, pipe, edits, refs, calls, cells in _refusal_cases()
             if set(table.index) <= set(EXTRACT_LABELS) and not cells]

    def read(folder, table, inputs):
        pipe, edits = inputs
        return temp_inputs(folder, model_path(SEC), model_points=table,
                           model_point_file=TABLE, edits={**(edits or {}), PIPE: pipe})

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
    *[(ref, half, ("ok", int(half))) for ref, half in zip(_BOUNDS, (15.5, 64.5, 114.5))],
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
    of :data:`MALFORMED` and :data:`MALFORMED_PIPE`, refused by a projection and by the
    ``Data`` reader that checks the file; every value of :data:`NONFINITE_DOMAINS` but the
    bounds', by the reports of a twin, the loan's twin, the 감액 point in force and the
    point issued later, and under a tolerance by each check of the point in force, the
    bounds not finite or not whole held by :data:`UNHELD` instead; every value of
    :data:`REFERENCE_DOMAINS` refused, each written as a float or an int, by the frame on
    points that read it; every case of :data:`UNREADABLE`, by a projection and by the
    ``Data`` cell that checks the table, so that a compiled ``Data`` cell refuses each
    value its modelx cell refuses; every case of :data:`NOT_ISSUED`, by ``result_cf`` and
    ``proj_len``, each bound written as a float or an int among them; every case of
    :data:`SHORT_PIPE`, by ``result_cf`` and the pipeline's accessor; every case of
    :data:`REFUSAL_ORDER` whose References the compiled model holds, by ``result_cf``, so
    that the compiled frame names the first of two faults as modelx does; a point past its
    cover; an age outside the mortality table, in ``mort_rate_at_age`` below it and in
    ``annuity_due_20yr`` below it, which would otherwise read the array held from its
    first age at a negative index, the last age read; a 20년납 footing run past the terminal
    age, by the frame and by the annuity, and a table whose terminal age lies inside the
    footing, by the frame; a lag the pipeline does not hold; a label the vectors cannot
    hold, by ``Data.point_id`` (:data:`NOT_HELD`); and ``Data``'s ``future_horizon_mth``
    below the future point, at 0 and below 0 (:data:`HORIZONS`), by a projection and by
    the ``Data`` cell that reads it, a ``Data`` Reference set as a ``Projection`` one is.
    No divisor an accepted input brings to 0 is left to the C division, which would raise
    Cython's words (the note above :data:`OVERFLOWS`).

    And each power of :data:`OVERFLOWS` past the largest float: compiled, the cell calls
    Python's own power where C's gives an infinity, so that it raises the platform's
    ``OverflowError`` as modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, a month-end
    past the ``d`` cache and a month past the ``u`` cache, an age past the ``y`` cache in
    each of its cells, a lag past the ``lag`` cache, and every cell inside a cache that
    reads past another's, the residuals, the prospective account and the monthly rate,
    each raising ``IndexError`` compiled, beside what modelx does.
    And ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the last
    row raises ``IndexError`` in both engines, compared by its type, the words being each
    engine's own, and ``-1`` is the last row in both, its every outcome the last row's and
    modelx's, which a build without bounds checks, or without Python's negative indices,
    would part from.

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
    extract, moved = _extract()
    assert len(extract) == 32
    cases.append(("compiled only", extract, moved, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, moved, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, pipe, edits, refs, calls, data) in enumerate(cases):
        folder = temp_inputs(root / f"case{i:03d}", model_path(SEC), model_points=table,
                             model_point_file=TABLE, edits={**(edits or {}), PIPE: pipe})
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
                if idx == 32:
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
                if case != "an age outside the mortality table" or args != (115,):
                    found.append(f"{where}: modelx returned, where a refusal was meant")
                elif compiled_did != modelx_did:
                    found.append(f"{where}: compiled {compiled_did}, modelx {modelx_did}")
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
        if idx == -1 and outcomes != edges[31, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[31, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    unheld = {(ref, repr(value))
              for refs in (*({ref: value} for _, ref, value, _ in NONFINITE_DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *(refs for _, _, _, refs, *_ in REFUSAL_ORDER),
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


def _every_head_rows():
    """The longest cover, and each chain head on a row of its own.

    The rows of :func:`_longest_rows`, the 전기납 point from 15 to the terminal age, every
    module on, issued now and 120 months on, each copied once for each of
    :data:`CHAIN_HEADS` under a label of its own, so that each head runs cold on an
    ItemSpace of its own.  Returns ``(rows, pipe, heads)``, each head ``(label, cell, its
    timing or None, its clock, the row's proj_len(), its t_entry())``.
    """
    rows, pipe, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry in frames:
        for cell, timing, clock in CHAIN_HEADS:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, clock, months, entry))
    return pd.concat(copies), pipe, heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_head_rows`: the longest cover, the 전기납 point from 15 to
    the terminal age, every module on, issued now and 120 months on.  Each chain head of
    :data:`CHAIN_HEADS`, cold in the last month or at the last month-end of cover but one,
    on a row of its own, runs its chain one cell a month back to its base, 1,211 months
    deep, as many cells and at most :data:`CHAIN_OVERHEAD` more in modelx on a model just
    read (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): the count's,
    ``net_cf``'s over it, the waived strand's, the decrement sum's and its running total's,
    the account's and the loan's.  Compiled each runs on the C stack, which the
    interpreter's recursion limit does not count.  1 MiB is the stack MSVC gives an
    executable's main thread unless the executable asks for more: a host that embeds
    Python, where python.exe itself asks for 2,000,000 bytes.  A thread whose stack is
    reserved at 1 MiB stands in for it on every platform (``kr_sec_support.run_compiled``),
    and in one each call runs cold and returns modelx's number, identically on x86-64
    (``kr_sec_support.exact_here``) and to 1e-12 elsewhere.  A stack too small kills the
    child, and the test fails naming the stack.  The thread's stack is read back too, from
    Windows or from glibc, and must be at most 1 MiB and a page: a stand-in larger than
    asked for would stand for nothing.  And the calls run again on the child's main thread,
    which is what ``run_sec.py --cython`` runs on.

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
    rows, pipe, heads = _every_head_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows,
                           edits={PIPE: pipe})
    model = mx.read_model(folder, name=_name("longest"))
    try:
        calls, want = {}, {}
        for label, cell, timing, clock, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args, _, _ = _chain_call(proj, cell, timing, clock)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, *_ in CHAIN_HEADS}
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
early = p[10]
values = [p.expenses(12), early.expenses(12)]
p.inflation_rate = 0.0
values += [p.expenses(12), early.expenses(12), p[11].expenses(12)]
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
    ``Projection``, the anchor cell's twin at ``idx`` 0, the anchor cell in force 15
    months, at ``idx`` 10, made before, and the anchor cell in force 84 months, at ``idx``
    11, made after, so that a modelx-cython that began to clear caches would be seen here,
    and the advice changed with it.  A compiled value meets modelx's as C4 holds it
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
        p.inflation_rate = 0.0
        fresh = (p.expenses(12), projection(model, 10).expenses(12),
                 projection(model, 11).expenses(12))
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
    modelx's: point 11's description, the anchor cell in force 15 months, its first
    twelve rows and counts; point 29's, the 감액 point at its 감액 month; and the block's
    lines for each point, its first twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.  The block runs on the full grid, as the
    runner's modelx block does (:func:`test_run_sec_prints_a_point_and_the_block`).
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("11",), ("29",), *((("--block",),) if SEC_FULL else ())):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "11", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
