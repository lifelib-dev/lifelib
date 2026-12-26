"""In-force tests for Child_KR_SEC: the splice, future business, counts, regeneration.

``Child_KR_SEC`` is ``Child_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M7, after Term's M1, WholeLife's M3, Cancer's M11, LTC's M13
and JPLIB-SEC-PLAN.md's Endowment and Medical), and made to compile at its C step (M8), at
stage ``"EC"``: int codes for its timings, kinds, causes, covers and the 태아 module's
terms, an ``idx`` parameter and ``Data``'s vectors and arrays, the numbers left as the E
step computed them, which the fingerprint holds.  It runs on two clocks: ``t`` counts months from the
valuation date, the same month for every model point, and ``duration_mth(t)`` counts the
months since the 계약일 (the contract date), ``duration_mth_init() + t``.  A model point
may be a policy already in force at the valuation date, in any month, before its child is
born among them, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  A policy in force opens with its state beside its count, each
measured at the valuation instant: the paying policies, ``policy_count``, and beside them
the **waived strand**, the policies a waiver on the child or on the 계약자 (the
policyholder, a second life) has stopped paying, a count of its own; the four 최초 1회한
(once-only) diagnosis ledgers, each the share of the policies in force whose line is still
open; and the 표준해약공제액 (the statutory surrender-charge cap) fixed at issue.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Child_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every golden
of ``test_child_kr.py`` holds on this model with no number copied, but those of the pricing
diagnostics, which this model does not carry (KRLIB-SEC-PLAN.md §6.7, *Decided* 1).  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (KRLIB-SEC-PLAN.md §6.7,
  *Splice months*): the first months and the first anniversary; the 누수 (water-leak) gate
  of the liability block's cycle; the surrender charge's end; the disclosed lapse's steps;
  납입완료 (the end of the premium term), where the premium, both waivers and renewal
  commission end, the lapse moves to its ultimate and the 무해지 (no-surrender-value) form's
  cliff stands; the graded ladder's steps; the taper's nodes; the frame's last two rows; and
  on the 태아 (foetal) points the months in utero, the birth, the module's block and its
  premium's end, the P코드 (perinatal) carve-out lifting and the incidence pivot at 만나이 5;
  and on the points issued at 15 and 30 the 면책기간 and the 감액기간.  The variants reach
  what the shipped points do not: the 110세만기 30년납 태아 point born at six months, the
  longest cover, and the same issued at 0; the point issued at 15 with the 계약자's waiver;
  the 미지급형 point with the 2026 discount and the 계약자's waiver; the graded 10년납 태아
  point; the 30세만기 태아 point; the broad definitions on the disclosed lapse with a female
  계약자 of 40; and the point born in its first month on the flat lapse.  A second pair of
  models runs where the cap's formula limb binds, ``surr_chg_cap_months`` 100.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1`` but the cap of a point issued at or after the valuation date, which reads its
  own first policy year in one cell; on the committed points no recursion runs backward
  over the frame; the policy clock is a closed form; each chain, called cold, runs one cell
  a month back to ``t_entry()``, at the contract's longest cover; and no cell a chain
  recurses through formats a refusal.
* T4, the count algebra: both strands roll forward through new business, the void, the
  waiver, deaths, lapses and the maturity at the terminal 계약해당일, ``result_pols`` is S's
  report with the new business beside it, multiplying both strands by 2.5 multiplies every
  flow and every counted cell by 2.5 and moves no value per policy, a point every one of
  whose policies is waived counts 0 and projects, and the checks, whose tolerances scale with
  both strands, close on ten billion policies.
* T5, validation: each malformed row of the table is refused as it is read, naming its point,
  a code, a flag, a menu or a state no policy can hold among them, each range read at its
  edge and refused one float past it, and each rule held in its order; each assumption table,
  malformed or holding a value that is not a number in its range, is refused before a value
  of it is read, naming its lines; the future horizon is a Reference held to its domain; a
  point past its frame, one the contract does not issue, a rate a factor would carry past 1
  and a Reference outside its domain are refused by the frame, each just past its bound and
  in its order; each Reference that some point would read as another is refused on every
  point; the edges of the interface and every member of the contract's menus are accepted;
  and so is every state ``Child_KR_S`` reaches, on each set of inputs on which those states
  differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``Child_KR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; expense inflation on
  the valuation clock; acquisition and the initial commission on new business alone, and
  every contractual month on the policy clock; the committed rows continuing their S points;
  the state read rather than recomputed, each column by value and in each of its readers,
  from rows read from ``Child_KR_S`` under References of their own (UKLIB-SEC-PLAN.md K14);
  the claims' total in S's order; the floors keeping a NaN, and each check failing one; the
  values outside the frame; the block; an in-force extract; the runner; the docstrings; the
  shared input tables; and what the default grid reaches.
* The C step's representation, in modelx: every decode on every value a column can hold
  and every array against the table it is formed from; the padding and the readers; the
  mortality array from its table's first age; the vectors' dtypes and the docstring
  tables; every parameterless cell a Python number; the claims total and the four other
  sums ``Child_KR_S`` takes with ``sum``, by their bits, the order of the total, the
  benefit cost and the risk premium on rows where each shows, and the total, the risk
  premium, the benefit cost and the exit identity's residual at an infinite total; the int
  References, each a bound only refusals read; the spec's sizes and the sample's limit
  against their
  comments; what the vectors cannot hold; the zero divisor and the power past the largest
  float; and the runner's rebuild.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled (KR2), after the fingerprint, marked ``cython``: C4 on the splice grid's core,
  at the contract's extremes, at the interface's edges and counting no paying policy, at
  infinite totals, where the totals' order shows and on keys written as floats; the
  residuals NaN; the mortality array; the refusals; the deepest cold chains on a 1 MiB
  stack; a Reference set late; and the runner.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
and variant at every month, about 700 cases, run by default on a core, chosen so that
between them they reach every branch, every opening-state column, every kind of valuation
month and both sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The core's rows are taken where the
frames are short, on the 30세만기 points and late in cover, as far as each event allows
(KRLIB-SEC-PLAN.md §6.7, *Decided* 10).  The other cases, and the rules test's scan of their
rows, carry the ``sec_full`` marker and are skipped, with the reason shown, unless
``KRLIB_SEC_FULL=1`` is set.  So do the other cases of the tests over the committed points
and of the Reference tests beyond one a Reference (``GRIDS``).  They are never dropped: one
leg of the CI matrix sets it, and ``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_child_kr_sec.py`` runs them alone.

**Memory.**  A point of this model holds about a hundred cached values a month, and its
committed points run 1 to 1,441 months, the longest frames in krlib.  So no fixture holds
the committed model swept: one pass, ``committed``, sweeps each committed point once, in
table order, records what the tests over the committed points read of it, its reports
among them, and its comparison with S, and releases it before the next; the tests assert on
the record (KRLIB-SEC-PLAN.md §6.5, *Decided* 7).  The splice's models, the cold chains' and
the history's are scoped to the classes that read them, and each row is released once read
(``_release``), as ``run_sec.py --block`` releases its points; and each of the splice's S
points once no test of its class has a row of it left to compare (``_done_with``).

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest`` reads S under its default name, and reading a model under a name in use renames
the open one.  No test writes inside the library tree: every changed input goes through
``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added beside the
models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions can
point a test at the wrong row.  And a timing, a kind, a cause, a cover or a term is passed
through ``_code``, which gives the model's int Reference of its name, as at stage ``"EC"``,
and the string at stage ``"E"``; every comparison with S passes ``kr_sec_support.codes``
and the spec's ``twin_arg_map``, which maps S's text keys onto the codes.

What jplib's Endowment module holds that this one does not, and why: the waived strand's
own surrender and the 契約者's decrement ending a policy at ``1 - wv_frac``, the policy loan
and the APL, the staged benefits and their schedule, and the annual premium, none of which
``Child_KR_S`` has, its 계약자's decrement moving every paying policy it reaches to the
waived strand and the waived strand taking no lapse; and what jplib's Medical module holds of
its own ledgers' memory, the annual limits, which ``Child_KR_S``'s once-only lines do not
have.  The 부활 (reinstatement), a pool or pipeline of lapses, a cohort of the issued and a
loan are not here either: ``Child_KR_S``'s lapse is absorbing.  What it holds in their
place: the two strands and the 계약자 as a second life; the four ledgers as columns;
the cap fixed at issue, carried on every point in force and computed on new business; the
pre-birth months, their void and its refund; and the terminal 계약해당일, a frame of one row.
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
import struct
import subprocess
import sys
import types
import warnings

import modelx as mx
import numpy as np
import pandas as pd
import pytest

import kr_registry
from kr_registry import model_path, point_keys, projection
from kr_sec_support import (
    _CHILD_CODED, SEC_SPECS, TWIN_EXEMPT_DEFAULT, _child_c4_also, _float_texts, _write_csv,
    build_sec_table, check_generated, codes, compiled_case, compiled_mismatches,
    exact_here, fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns,
    reporting_cells, run_compiled, sweep, temp_inputs, twin_mismatches)

SEC, TWIN = "Child_KR_SEC", "Child_KR_S"
TABLE = "model_point_table_sec.csv"
MORT, INC, BASIS, NEO = ("mort_table.csv", "incidence_table.csv", "basis_table.csv",
                         "neonatal_table.csv")
LAPSE, AV = "lapse_table.csv", "av_table.csv"
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, a male 태아 born at policy month 5, to the
# 100세 계약해당일, 20년납, the 표준형, both waivers on, the 계약자 male 33 (1); the
# calibration cell, male 5, the child's waiver alone (2); its female twin (3); the anchor on
# the 미지급형 (4); a male issued at 0 on the graded 미지급형Ⅲ, both waivers, the disclosed
# lapse (5); a female 태아 born at 3 to 110세, both waivers, her 계약자 female 31 (6); a
# male issued at 15, the 면책기간 3 and the 감액기간 12, the child's waiver (7); a male
# issued at 30, the pre-2023 envelope's top, the broad definitions, the 면책기간 3, no
# waiver, the flat lapse, no liability block (8); a female issued at 0 to 30세, small
# amounts (9); and a male 태아 born at 5, 30년납, the 2026 discount, a mortality factor of
# 1.1 (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# The variants, each an S point with columns of its own, under its own point_id, in the
# splice's copy of S's table, for what the shipped points leave unreached (§6.7,
# *Variants*): the 110세만기 30년납 태아 point born at six months, the longest cover (11, the
# note's 101); the same issued at 0, not in utero (12, 102); issued at 15 with the 면책기간 3
# and the 감액기간 12 and the 계약자's waiver (13, 103); issued at 5 on the 미지급형, with the
# 2026 discount and the 계약자's waiver (14, 104); the 태아 point on the graded ladder,
# 10년납 (15, 105); the 30세만기 태아 point with both waivers (16, 106); the broad
# definitions on the disclosed lapse, a female 계약자 of 40 (17, 107); and the 태아 point born
# in its first month on the flat lapse (18, 108).  Each is (the S point it changes, the
# columns it changes); the policy_id keeps the generated ids apart.
VARIANTS = {
    11: (1, {"policy_id": "CH-KR-9011", "term_age": 110, "prem_period_years": 30,
             "birth_month": 6}),
    12: (1, {"policy_id": "CH-KR-9012", "term_age": 110, "prem_period_years": 30,
             "foetal": 0, "birth_month": 0, "premium_foetal_mth": 0, "sa_neonatal": 0}),
    13: (7, {"policy_id": "CH-KR-9013", "waiver_payer": 1}),
    14: (2, {"policy_id": "CH-KR-9014", "cv_form": "susp", "cv_floor_ratio": 0.5,
             "prem_discount_rate": 0.05, "prem_discount_mths": 12, "waiver_payer": 1}),
    15: (1, {"policy_id": "CH-KR-9015", "cv_form": "graded", "cv_floor_ratio": 0.5,
             "prem_period_years": 10}),
    16: (1, {"policy_id": "CH-KR-9016", "term_age": 30}),
    17: (1, {"policy_id": "CH-KR-9017", "broad_def": 1, "lapse_basis": "disclosed",
             "payer_sex": "F", "payer_age": 40}),
    18: (1, {"policy_id": "CH-KR-9018", "birth_month": 1, "lapse_basis": "flat"}),
}

# And a second pair of models under the cap's formula limb: the References every point
# reads, so a pair of its own, as LTC's capped pair.  At surr_chg_cap_months 100 the
# 13-month limb no longer binds and the formula's does, on S's ten points and the variants
# the note names, 11, 14 and 15 (KRLIB-SEC-PLAN.md §6.7, *Variants*: "One Reference
# variant, surr_chg_cap_months 100, makes the formula limb bind and the cap history").
CAP_POINTS = (*S_POINTS, 11, 14, 15)
CAP_REFS = {"surr_chg_cap_months": 100.0}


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


def _s_table_with_variants():
    """The splice's S table: S's committed table with the :data:`VARIANTS` appended."""
    return _with(_s_table(), VARIANTS)


def _s_cap_table():
    """The formula pair's S table: :data:`CAP_POINTS` alone, from the splice's table."""
    return _s_table_with_variants().loc[list(CAP_POINTS)]


def _frame(row):
    """The frame from issue of an S row: ``Child_KR_S``'s ``proj_len()``, ``12 (term_age -
    issue_age) + 1``, its last row the terminal 계약해당일."""
    return 12 * (int(row["term_age"]) - int(row["issue_age"])) + 1


S_ALL = _s_table_with_variants()
FRAME = {p: _frame(row) for p, row in S_ALL.iterrows()}


def _events(p):
    """S point or variant ``p``'s own months (KRLIB-SEC-PLAN.md §6.7, *Splice months*): the
    premium term's end either side, ``m - 1`` to ``m + 1``; the graded ladder's first step,
    ``m + 23`` to ``m + 25``, and its last, ``m + 216``; the taper's three nodes, ``0.85 n``,
    ``0.9 n`` and ``0.95 n``, each with the month after, ``n`` the terminal 계약해당일's
    policy month; on a 태아 point the months either side of the birth, ``b - 2`` to
    ``b + 1``, of the block's end, ``f - 2`` to ``f + 1``, ``f = b + 12``, and of 만나이 5,
    ``b + 59`` and ``b + 60``; and on a point with a 면책기간 or a 감액기간 the windows' ends,
    2 to 4, 11 and 12."""
    row = S_ALL.loc[p]
    m, n = 12 * int(row["prem_period_years"]), FRAME[p] - 1
    months = {m - 1, m, m + 1, m + 23, m + 24, m + 25, m + 216}
    for share in (0.85, 0.9, 0.95):
        node = round(share * n)
        months |= {node, node + 1}
    if int(row["foetal"]):
        b = int(row["birth_month"])
        f = b + 12
        months |= {b - 2, b - 1, b, b + 1, f - 2, f - 1, f, f + 1, b + 59, b + 60}
    if int(row["waiting_mths"]) or int(row["reduction_mths"]):
        months |= {2, 3, 4, 11, 12}
    return months


# T2's months (KRLIB-SEC-PLAN.md §6.7, *Splice months*), on every S point and variant: 1,
# 2 and 11 to 13, the first months and the first anniversary; 35 to 39, the 누수 gate on at
# 36 to 38 and off at 39; 83 to 85, the surrender charge's end at 84; 119 to 121 and 179 to
# 181, the disclosed lapse's steps; 360 and 600; and the frame's last two rows, the terminal
# 계약해당일 a frame of one row.  Then each point's own (_events).  A month at or past a
# point's frame is left out.  T3's, on every S point and variant, as the note's prototype
# ran them: issued one month on, which puts the policy anniversaries a month off the
# valuation years, and twelve, which puts them back on; thirteen, more than a year after the
# valuation date; and 120, the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record — M14*,
# *Splice grid*).
SPLICE_MTHS = (1, 2, 11, 12, 13, 35, 36, 37, 38, 39, 83, 84, 85, 119, 120, 121, 179, 180,
               181, 360, 600)
END_MTHS = (2, 1)
FUTURE_MTHS = (1, 12, 13, 120)

# The formula pair's months, on its thirteen points: its issue, month 0, where its twin
# computes the cap from the formula's limb over its own first year; the first month, the
# first anniversary, month 22, where the account first takes point 8's gross, the
# surrender charge in it, under the formula limb, the third year, 74 to 85, where it takes
# the anchor's and the charge runs off at 84, and the 20년납's end (KRLIB-SEC-PLAN.md §6.7,
# *Variants*: "It ran on 13 points at 21 months from 1 to 240").
CAP_MTHS = (0, 1, 12, 22, 24, 36, 60, 74, 83, 84, 85, 120, 239, 240)

# T2's cases, as (row_kind, S point, source_mth), each S point and variant restated in force
# at each of its months and its own last ones; then the formula pair's.  T3's cases, as (S
# point, k).  A case of the formula pair is its own kind, "cap", that the two grids may hold
# one point at one month apart; at month 0 it compares the pair's twin.
SPLICES = tuple(("derived", p, d) for p in S_ALL.index
                for d in sorted({*SPLICE_MTHS, *_events(p),
                                 *(FRAME[p] - e for e in END_MTHS)})
                if 0 < d < FRAME[p])
CAP_SPLICES = tuple(("cap", p, d) for p in CAP_POINTS for d in CAP_MTHS
                    if 0 <= d < FRAME[p])
FUTURES = tuple((p, k) for p in S_ALL.index for k in FUTURE_MTHS)

# The default run's cases (the module docstring), each with what it is there for, on the
# shortest frames each event allows: the 30세만기 points, 9 and the 태아 variant 16, 361
# months, and late in cover.  The rest of SPLICES, CAP_SPLICES and FUTURES run with
# KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 16, 3): "in utero: the void and both premium streams at t = 0, the waived "
                        "strand from the 계약자 alone",
    ("derived", 16, 5): "the birth at t = 0: the module's birth limbs and its block's first "
                        "month, cover attaching",
    ("derived", 16, 16): "the module's last premium month and the block's last month at "
                         "t = 0",
    ("derived", 16, 17): "the P코드 carve-out lifting at t = 0",
    ("derived", 16, 239): "the 20년납's last month, both waivers paying",
    ("derived", 16, 240): "납입완료 at t = 0: premiums, both waivers and renewal commission "
                          "ending, the ultimate lapse",
    ("derived", 16, 342): "the taper's last node",
    ("derived", 16, 359): "the last month of cover",
    ("derived", 16, 360): "the terminal 계약해당일, a frame of one row maturing",
    ("derived", 9, 1): "an ordinary point a month in, the child's waiver alone",
    ("derived", 9, 36): "the 누수 gate shut at t = 0 to 2",
    ("derived", 9, 84): "the surrender charge run off at t = 0",
    ("derived", 9, 120): "mid-term, the block's row in force",
    ("derived", 9, 239): "the child's waiver's last month",
    ("derived", 9, 306): "the taper's first node",
    ("derived", 9, 307): "the taper below 1",
    ("derived", 18, 1): "born in policy month 1: the birth at t = 0 on the flat lapse",
    ("derived", 7, 2): "issued at 15: the 면책기간's last month, the 감액기간 open",
    ("derived", 7, 12): "the 감액기간 ended at t = 0",
    ("derived", 13, 3): "the 면책기간 ended at t = 0, the 계약자's waiver on a point issued "
                        "at 15",
    ("derived", 8, 600): "the broad definitions on the flat lapse, issued at 30, late",
    ("derived", 17, 119): "the disclosed lapse's two steps, at t = 1 and 61, the broad "
                          "definitions, a female 계약자",
    ("derived", 5, 264): "the graded ladder's first step at t = 0, on the disclosed lapse",
    ("derived", 5, 456): "the graded ladder's last step at t = 0",
    ("derived", 15, 144): "the graded 10년납's first step at t = 0, in utero issued",
    ("derived", 4, 240): "the 미지급형's cliff at t = 0",
    ("derived", 14, 11): "the 2026 discount's last month, on the 미지급형, the 계약자's "
                         "waiver issued at 5",
    ("derived", 10, 360): "the 30년납's end at t = 0, a mortality factor of 1.1",
    ("derived", 11, 1319): "the longest cover's last month of cover",
    ("derived", 12, 1320): "the longest ordinary cover's terminal 계약해당일",
    ("cap", 9, 0): "the cap computed on new business from its formula limb",
    ("cap", 8, 22): "the cap's formula limb carried, the account taking it at t = 0",
    ("cap", 1, 74): "the anchor's cap under the formula limb taken by its account",
}
CORE_FUTURES = {
    (9, 1): "issued a month off the valuation anniversaries",
    (9, 12): "issued on them, a year on",
    (9, 13): "more than a year on, no renewal commission before issue",
    (16, 120): "a 태아 point issued at the horizon",
    (16, 1): "a 태아 point issued a month on, its pre-birth months on the valuation clock",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= {*SPLICES, *CAP_SPLICES}
assert set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Child reads on the valuation clock (D7): S runs it from
# issue and SEC from the valuation date, so at the shipped 2% the maintenance expense of a
# point opened at d differs between the two by design, and at 0 both factors are 1; the
# inflation test holds the clock on its own.  No other Reference of S's ships at 0 or off:
# the modules that ship off are columns, which the variants switch on.  The identity does
# not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0}

# The tests below that would run over every committed point run the core's by default and
# the rest on the full grid (GRIDS), so that the default run stays near KR6's five minutes:
# the 30세만기 point in its last month of cover, 359; the 미지급형 point at its cliff, 240;
# the point issued at 30 at 300, on the broad definitions; and the anchor issued 13 months
# on, in utero for five months; each by what it is, among which every counted cell is
# nonzero (CORE_POINTS, below the helpers), the shortest frames that hold them.
CORE_ROWS = (("derived", 9, 359), ("derived", 4, 240), ("derived", 8, 300),
             ("future", 1, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column too.  On a row
# in force, the two cells of the cap's formula, risk_prem_ann_pp and sa_notional_pp, are NaN
# where S's sum the first policy year, which lies before the valuation date and which the
# row carries in surr_chg_cap_pp_init, read in their place (IN_FORCE_EXEMPT).
FUTURE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
IN_FORCE_EXEMPT = frozenset({"risk_prem_ann_pp", "sa_notional_pp"})
SPLICE_EXEMPT = FUTURE_EXEMPT | IN_FORCE_EXEMPT

# The cells the shipped expense inflation moves on a row restated in force, and the
# result_cf columns made of them: at the shipped References the only places a committed row
# departs from S, by design (D7).  The factor, the expenses and the net cash flow, and the
# cash flow statement's residual, which closes them; no count is among them (_continues_s).
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})
INFLATED = ("expenses", "net_cf")

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at a floor, a tenth of their check's tolerance,
# and every other cell at none (_compare).
RESIDUALS = frozenset({
    "check_pols_roll_fwd_resid", "check_waiver_split_resid", "check_exit_total_resid",
    "check_cover_at_birth_resid", "check_once_only_resid", "check_neonatal_term_resid",
    "check_cv_floor_resid", "check_av_bounds_resid", "check_surr_chg_cap_resid",
    "check_acq_cost_cap_resid", "check_refund_grid_resid", "check_net_cf_resid"})

# Each residual's check and the tolerance it holds the residual to, as the check states it,
# by what it scales with: the count's roll-forward, roll_fwd_tol times both strands at the
# valuation instant, max(pols_on_books(), 1); the exit total, that times proj_len(); the
# strands' split and the ledgers, roll_fwd_tol, a share or an identity; the cash flow
# statement, a residual of money, val_tol times the 기본계약's cover, max(sum_assured(
# "disability"), 1), times both strands; and the pre-birth gate, the module's term, the
# surrender value's floor, the account's bounds, the two caps and the 환급률 grid, money per
# policy or a ratio, val_tol, as Child_KR_S holds them.  A comparison with S holds each
# residual to a floor of FLOOR_SHARE of that tolerance, ten times inside it, so that the
# floor compares what the check would not (KRLIB-SEC-PLAN.md §4, *Decided at the review of
# M15*, refined), and the splice's floor test holds it at least ten times above the largest
# parting the grid it runs measures.  No check's tolerance scales with a month's own
# amounts, each one figure for the row.  The full grid's figures are the record's.
RESIDUAL_SCALES = {
    "check_pols_roll_fwd_resid": "count", "check_exit_total_resid": "exits",
    "check_waiver_split_resid": "share", "check_once_only_resid": "share",
    "check_net_cf_resid": "money",
    "check_cover_at_birth_resid": "per policy", "check_neonatal_term_resid": "per policy",
    "check_cv_floor_resid": "per policy", "check_av_bounds_resid": "per policy",
    "check_surr_chg_cap_resid": "per policy", "check_acq_cost_cap_resid": "per policy",
    "check_refund_grid_resid": "per policy"}
assert set(RESIDUAL_SCALES) == RESIDUALS
FLOOR_SHARE = 0.1

# The decrement rates and the reads keyed by an attained age, none of which a count may
# evaluate before issue (R1, D4).  Each guards itself, answering 0 outside the frame before
# any table is read, and the guard test holds those values (OUTSIDE_COVER); a recursion
# based at t == 0 rather than at t_entry() would still evaluate them before issue, and give
# the right numbers.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "mort_rate_payer", "lapse_rate",
                   "lapse_rate_mth", "void_rate_mth", "inc_rate", "inc_rate_mth",
                   "waiver_rate_child", "waiver_rate_payer", "waiver_rate",
                   "waiver_rate_mth")

# The cells that scale with the two strands.  Every other cell is a value per policy, a
# share per policy, a rate, a clock or a flag, and must not move when the count does: the
# account, the surrender value, the cap and the four ledgers among them.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_new_biz", "pols_on_books", "pols_waived_init",
    "pols_pay", "pols_waived", "pols_waiver_entry", "pols_if", "pols_if_at", "pols_pay_at",
    "pols_waived_at", "pols_void", "pols_death", "pols_lapse", "pols_maturity",
    "premiums", "claims", "claim_expenses", "expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_waiver_split_resid", "check_exit_total_resid",
    "check_cover_at_birth_resid", "check_neonatal_term_resid", "check_net_cf_resid",
    "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the two
# strands, the month's voids, deaths, lapses and maturities, the two ages and S's three
# rates; and the outflows the count leaves by.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_pay", "pols_waived", "pols_void",
               "pols_death", "pols_lapse", "pols_maturity", "age", "age_man", "mort_rate",
               "lapse_rate", "waiver_rate"]
OUTFLOWS = ["pols_void", "pols_death", "pols_lapse", "pols_maturity"]
PER_POLICY = ["age", "age_man", "mort_rate", "lapse_rate", "waiver_rate"]

# S's three timings and BEF_NB, the one running in force adds, on the total and on each
# strand; the kinds, in result_cf's order; the benefits per policy in force; and the four
# causes of the ledgers, as S names them and as their codes, INC_CANCER to INC_CARDIAC.
# S's total, claims(t), its kind None, is the code ALL, claims(t, ALL), from the C step.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL", "EVENT", "LIABILITY", "NEONATAL",
         "DEATH", "LAPSE", "MATURITY", "VOID")
BENEFITS = KINDS[:7]
CAUSES = ("cancer", "minor_cancer", "cerebral", "cardiac")
CAUSE_CODES = tuple("INC_" + cause.upper() for cause in CAUSES)
LEDGERS = tuple(f"frac_open_{cause}_init" for cause in CAUSES)

# What each cell holds outside the frame, before issue and from t = proj_len() on, as its
# docstring says: no flow, no count, and no rate or value read at an age or a policy month
# the policy does not have.  The type is part of the value: a count is a float in every
# branch and a flag a bool, because the C step types a cell by the values it returns
# (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at and each strand's at each
# timing, claims at each kind and at None, its total, and benefit_pp at each kind, all 0.0,
# and frac_open at each cause, 1.0 before issue.
OUTSIDE_COVER = {
    "is_active": False, "in_cover": False, "mort_rate": 0.0, "mort_rate_mth": 0.0,
    "mort_rate_payer": 0.0, "lapse_rate": 0.0, "lapse_rate_mth": 0.0, "void_rate_mth": 0.0,
    "waiver_rate_child": 0.0, "waiver_rate_payer": 0.0, "waiver_rate": 0.0,
    "waiver_rate_mth": 0.0, "pols_pay": 0.0, "pols_waived": 0.0, "pols_waiver_entry": 0.0,
    "pols_if": 0.0, "pols_void": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_maturity": 0.0, "claim_count_pp": 0.0, "benefit_cost_pp": 0.0,
    "cum_prem_pp": 0.0, "refund_ratio": 0.0, "cv_std_pp": 0.0, "cv_pp": 0.0,
    "surr_chg_pp": 0.0, "av_pp": 0.0, "unearned_prem_pp": 0.0, "premium_mth_pp": 0.0,
    "prem_foetal_paid_pp": 0.0, "premiums": 0.0, "claim_expenses": 0.0, "expenses": 0.0,
    "commissions": 0.0, "net_cf": 0.0, "check_cv_floor_resid": 0.0,
    "check_av_bounds_resid": 0.0, "check_surr_chg_cap_resid": 0.0,
    "check_refund_grid_resid": 0.0, "check_neonatal_term_resid": 0.0}

# The clocks of the contract, which no guarded cell may evaluate at a month outside the
# frame: the policy year, the attained 보험나이 and the 만나이 the policy does not have
# there, at which a compiled model would read a table by an index past its bounds.  The
# reads that guard themselves are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age", "age_man")

# The opening state's columns, in the table's order, and the cells running in force and the
# C step add to Child_KR_S's, each of which the symbol map must name: the C step's label
# and decodes, the 기준연령's rate and the 환급률 progression keyed by the policy month (M8).
STATE = ("pols_waived_init", *LEDGERS, "surr_chg_cap_pp_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "end_mth",
             "is_active", "in_cover", "pols_new_biz", "pols_on_books", *STATE,
             "inc_rate_by_age", "waiver_rate_child_by_age", "pols_pay_at",
             "pols_waived_at", "point_id", "sex_code", "payer_sex_code", "cv_form_code",
             "lapse_basis_code", "ref_mort_rate", "refund_build_at", "refund_taper_at")

# The S cells this model does not carry, the pricing diagnostics (§6.7, *Decided* 1).
DROPPED = frozenset({"pv_factor", "epv_outgo_pp", "epv_prem_unit_pp",
                     "equiv_premium_mth_pp", "check_equiv_premium_resid",
                     "check_equiv_premium"})
assert DROPPED <= SPEC.exempt

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about two dozen cells deep, the cap of a point not yet in force, its first
# year's benefits and their ledgers twelve months on, the deepest.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame, and every committed
# frame but one runs 361 months or more.
CALL_DEPTH = 60

# The reads beyond t + 1 the model makes, as (reader, cell read): none keyed by t.  The cap
# of a point issued at or after the valuation date reads its first policy year in one cell,
# risk_prem_ann_pp(), a parameterless cell, which the rules test reads no t of.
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
    row, ``-k`` for a future one.  The twins keep S's ``point_id`` and ``policy_id``, so the
    S policy is the twin's.  A variant's twin is the twin of its own S row, under its own
    ``policy_id``.  A row read under References of its own, the spec's ``derived_refs``, is
    found only by its kind and months where no plain row is: none shares them here.
    """
    policy = table.at[s_point, "policy_id"]
    plain = (table["source_refs"].isna() if "source_refs" in table.columns
             else pd.Series(True, index=table.index))
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month) & plain].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _row_kind(kind, month):
    """The ``row_kind`` a case of ``kind`` at ``month`` reads in its model's table: the
    formula pair's ``"cap"`` case is a derived row, or at month 0 the twin."""
    if kind == "cap":
        return "twin" if month == 0 else "derived"
    return kind


def _row_key(model, kind, s_point, month):
    """The registry's key for that row of ``model``'s table (:func:`_label`)."""
    return _key(model, _label(model.Data.model_point_table(), _row_kind(kind, month),
                              s_point, month))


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


def _cause(proj, name):
    """The code of the incidence table's cause ``name``, ``Child_KR_S``'s lower-case text,
    on ``proj``: its ``INC_`` Reference, ``INC_CANCER`` for ``"cancer"``."""
    return _code(proj, "INC_" + name.upper())


def _cover(proj, name):
    """The code of the cover ``name``, a ``sa_*`` column's, on ``proj``: its ``SA_``
    Reference, ``SA_LIABILITY`` for ``"liability"``."""
    return _code(proj, "SA_" + name.upper())


def _limb_term(proj, name):
    """The code of the 태아 module's term ``name``, ``"birth"`` or ``"block"``, on
    ``proj``: its Reference, ``BIRTH`` or ``BLOCK``."""
    return _code(proj, name.upper())


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


def _spec(derived=(), future=(), derived_refs=None):
    """The registered spec with its rows replaced: ``derived`` and ``future`` as given, and
    no row read under References of its own unless ``derived_refs`` names some."""
    return dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(future),
                               derived_refs=dict(derived_refs or {}))


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is
# read, not how a flow is made: the 30세만기 point in its last month of cover, whose frame
# reads the mortality table at 만나이 29 and 30, and the anchor issued 13 months on, whose
# duration_mth is below 0 and whose policy months read every table from its issue.  The
# full grid compares the rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed by
    ``edits``, as :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=dict(edits or {}))


def _read_edited(tmp_path, edit, edits=None):
    """Child_KR_SEC read from a copy whose SEC table is ``edit(_committed())``, other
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
    """Evaluate on an S point what the splice compares: the sweep, and over the frame the
    cells no report or check of S's reads.

    :func:`kr_sec_support.sweep` reaches ``Child_KR_S``'s ``pols_if_at`` nowhere, no S
    formula reading it, nor ``policy_year``, nor ``acq_cost_months``, which ``run.py`` alone
    prints, and ``benefit_cost_pp`` only in the first policy year, which the cap's notional
    보험가입금액 sums: so a cell S never evaluates, or evaluates in a month only, would be
    compared nowhere else (M3's review, finding 9; M11's, finding 7).  Each is evaluated
    here, the count at ``"BEF_DECR"``, ``"BEF_LAPSE"`` and ``"AFT_DECR"``, over the frame, so
    the splice, the future comparison and the committed rows see it too.  The timing is
    passed through :func:`_code`, so the same sweep serves an SEC point, and the SEC
    model's own timings of each strand, which S lacks, with it where the Space has them.
    ``policy_id``, the label, stays unread, as in S; and the pricing diagnostics, which this
    model drops, are S's alone.
    """
    sweep(proj)
    proj.acq_cost_months()
    for t in range(proj.proj_len()):
        proj.policy_year(t)
        proj.benefit_cost_pp(t)
        for timing in ("BEF_DECR", "BEF_LAPSE", "AFT_DECR"):
            code = _code(proj, timing)
            proj.pols_if_at(t, code)
            if "pols_pay_at" in proj.cells:
                proj.pols_pay_at(t, code)
                proj.pols_waived_at(t, code)


def _mismatches(s_proj, sec_proj, month=0, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    spec's ``twin_arg_map``, ``None`` at stage ``"E"``.  Every comparison of a row with S
    goes through here, so each takes the C step's codes and map when they come
    (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map, t_offset=month, **kwargs)


def _close(a, b, rtol=1e-9):
    """Whether two numbers agree to ``rtol`` relative with no absolute floor, NaNs
    together."""
    return a == b or (a != a and b != b) or abs(a - b) <= rtol * max(abs(a), abs(b))


def _tolerance(proj, name):
    """The tolerance the check of residual ``name`` holds it to on ``proj``
    (:data:`RESIDUAL_SCALES`)."""
    scale = RESIDUAL_SCALES[name]
    lives = max(proj.pols_on_books(), 1.0)
    if scale == "count":
        return proj.roll_fwd_tol * lives
    if scale == "exits":
        return proj.roll_fwd_tol * proj.proj_len() * lives
    if scale == "share":
        return proj.roll_fwd_tol
    if scale == "money":
        return proj.val_tol * max(proj.sum_assured(_cover(proj, "disability")), 1.0) * lives
    return proj.val_tol


def _floor(proj, name):
    """The floor a comparison holds residual ``name`` to on ``proj``: :data:`FLOOR_SHARE`
    of its check's tolerance (:func:`_tolerance`)."""
    return FLOOR_SHARE * _tolerance(proj, name)


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold),
    ``result_pols`` and ``result_val``, SEC row ``t`` against S row ``t + month``, frames
    ending together; then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every
    argument S cached inside its frame from ``month`` on, moved onto SEC's clock
    (:func:`_mismatches`).  Both to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md
    §5.2, T2, precised at M11): a floor of 1e-9 passes an error of 1% in any value below
    1e-7, and the waived strand of a young point lies below 1e-3.  Then the cells of
    :data:`RESIDUALS` alone: their exact value is 0, and the computed one moves by an ulp of
    what it closes when an opening state comes back from the CSV one ulp off, each to its
    floor, a tenth of the tolerance its check holds it to (:func:`_floor`), as
    KRLIB-SEC-PLAN.md §4's *Decided at the review of M15* has it.  Returns the mismatch
    lines, empty when the row is S's.
    """
    found = []
    for report in ("result_cf", "result_pols", "result_val"):
        keep = columns if report == "result_cf" else None
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, month, exempt=exempt | RESIDUALS, atol=0.0)
    for name in sorted(RESIDUALS - exempt):
        found += _mismatches(s_proj, sec_proj, month,
                             exempt=set(s_proj.cells) - {name},
                             atol=_floor(sec_proj, name))
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`, :data:`IN_FORCE_EXEMPT`'s two on a twin and a future row
    compared too.  The shipped 2% expense inflation runs from issue in S and from the
    valuation date here (D7), so :data:`INFLATED`'s two columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out on a row in force, and on a
    future row; the inflation test holds them.  Every other column and cell must agree, to
    1e-9 relative, with no absolute floor but on the residuals.
    """
    if month == 0:
        return _compare(s_proj, sec_proj, month, FUTURE_EXEMPT)
    keep = [c for c in s_proj.result_cf().columns if c not in INFLATED]
    exempt = (SPLICE_EXEMPT if month > 0 else FUTURE_EXEMPT) | INFLATION_CELLS
    return _compare(s_proj, sec_proj, month, exempt, keep)


def _case_id(kind, s_point, month):
    """A case's id: ``point2-d12``, ``point2-k3`` if issued later, ``cap8-d22`` on the
    formula pair."""
    if kind == "future":
        return f"point{s_point}-k{-month}"
    if kind == "cap":
        return f"cap{s_point}-d{month}"
    return f"point{s_point}-d{month}"


def _case(case, core, case_id):
    """One parametrized case: run by default if it is in ``core``, else on the full grid."""
    return pytest.param(*case, id=case_id, marks=() if case in core else FULL_ONLY)


def _selected(cases, core):
    """The cases this run makes rows for: the core, or every one under KRLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's and the formula
# pair's included, and the default run's among them.
GRID = (*SPLICES, *CAP_SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Memory: models scoped to the classes that read them
#
# A module's models are scoped to classes, each fixture releasing its points as it closes,
# since pytest holds a fixture's value through its teardown (JPLIB-SEC-PLAN.md §4, *Settled
# by WholeLife's E step*): the splice's two pairs of models are read for the class of tests
# that read them (TestTheSplice) and closed as it ends.  The committed model is the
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
    """Child_KR_SEC read in place, as committed, and never held swept.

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


def _splice_pair(root, tag, s_table, cases, refs=None):
    """An S model on ``s_table`` under the References ``refs`` sets, and the SEC model of
    the splice's rows of its points among ``cases``, the core's or the full grid's:
    ``(s, sec)``.

    SEC runs on the same assumption tables and References, and on a model point table of its
    own, built by the generator from the registered spec with its rows replaced by the cases
    this run selects (:func:`_selected`), out of this S model, so each row opens with the
    state of the very run it is compared with.  :data:`SPLICED_REFS` is set in both, before
    either computes anything.
    """
    refs = {**SPLICED_REFS, **(refs or {})}
    s_folder = temp_inputs(root / f"s_{tag}", model_path(TWIN), model_points=s_table)
    s = mx.read_model(s_folder, name=_name(f"s_{tag}"))
    for ref, value in refs.items():
        setattr(s.Projection, ref, value)
    points = set(s_table.index)
    derived = [(p, d) for kind, p, d in cases if kind != "future" and d > 0
               and p in points]
    futures = [(p, -d) for kind, p, d in cases if kind == "future" and p in points]
    table, companions = build_sec_table(_spec(derived, futures), s)
    assert companions == {}
    sec_folder = _sec_inputs(root / f"sec_{tag}", table)
    sec = mx.read_model(sec_folder, name=_name(f"sec_{tag}"))
    for ref, value in refs.items():
        setattr(sec.Projection, ref, value)
    return s, sec


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs: ``(s, sec, s_cap, sec_cap)``.

    S is read from a copy of the product directory whose table has the variants appended
    (:func:`_s_table_with_variants`), and the formula pair's S, under :data:`CAP_REFS`, from
    a second copy of :data:`CAP_POINTS` alone.  Each SEC model reads the rows of its S
    model's cases (:func:`_splice_pair`).  No input table moves with ``d``: Child's one
    valuation-clock input is the ``inflation_rate`` Reference.  Each S point is swept by the
    first case that compares a row of it (:func:`_swept`), and stays swept, frozen out of
    the collector, until T2 has compared its last core row of it, and no later test reads
    it (:func:`_done_with`), so the default run sweeps only the points its core reads and
    holds no point it is done with; each SEC row is projected by the case that compares it
    and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its
    models are closed as the class ends, their points released first (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    main = _selected([*SPLICES, *(("future", p, -k) for p, k in FUTURES)], CORE_GRID)
    cap = _selected(CAP_SPLICES, CORE_GRID)
    models = []
    try:
        models += _splice_pair(root, "main", _s_table_with_variants(), main)
        models += _splice_pair(root, "cap", _s_cap_table(), cap, CAP_REFS)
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


def _pair_of(kind):
    """The index of the splice's pair that holds a case of ``kind``: the formula pair's for
    ``"cap"``, and the main one for every other."""
    return 2 if kind == "cap" else 0


def _s_of(spliced, kind):
    """The splice's S model that holds a case of ``kind`` (:func:`_pair_of`)."""
    return spliced[_pair_of(kind)]


def _sec_of(spliced, kind):
    """The splice's SEC model that reads a case of ``kind``'s rows, beside its S model."""
    return spliced[_pair_of(kind) + 1]


# The splice's S points swept so far, as (model name, S point) (_swept).
_SWEPT = set()

# The S points a test after T2 reads, by the index of their pair in the splice
# (_pair_of): T3's core futures read points 9 and 16 of the main pair, and the block point
# 9.  The every-state test, which reads every point of both pairs through the generator,
# runs before T2.  So T2 releases every other S point once it has compared the point's last
# core row (_done_with), and the class holds no more S points than it has rows of left to
# compare: as written first, every point held swept to the class's end, the default run
# peaked at 4,766 MiB, past KR6's 4.5 GiB (KRLIB-SEC-PLAN.md §6.7, the review of M7,
# finding 7).  Under KRLIB_SEC_FULL=1 T3 reads every point, and none is released.
_S_LATER = {0: frozenset({9, 16}), 2: frozenset()}
_T2_LAST = {(_pair_of(kind), p): (kind, p, d)
            for kind, p, d in (*SPLICES, *CAP_SPLICES) if (kind, p, d) in CORE_SPLICES}


def _done_with(spliced, case):
    """Release ``case``'s S point if ``case`` is T2's last core row of it and no test after
    T2 reads the point (:data:`_S_LATER`).  A test that reads it after all, run alone or in
    another order, sweeps it afresh (:func:`_swept`)."""
    kind, s_point, _ = case
    pair = _pair_of(kind)
    if SEC_FULL or _T2_LAST.get((pair, s_point)) != case or s_point in _S_LATER[pair]:
        return
    s = spliced[pair]
    _release(s, _key(s, s_point))
    _SWEPT.discard((s.name, s_point))


def _swept(model, s_point):
    """The ItemSpace of S point ``s_point`` in ``model``, a splice's S, swept.

    The first case to ask for a point sweeps it (:func:`_sweep_s`), and the heap is then
    frozen out of the collector (:func:`_freeze`), so that the point stays swept for every
    case after it, until T2 releases it (:func:`_done_with`), and the collections its rows
    trigger do not scan it.  A case asks before it projects its SEC row, so no row is frozen
    with the point.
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
    precedent is a call's as modelx's dependency graph records it.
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


def _account_at_gross(x, t):
    """Whether the account's ``min`` takes its gross in month ``t``: the surrender value and
    the whole unamortised charge below the cap of the net premiums."""
    if not x.is_active(t):
        return False
    gross = x.cv_std_pp(t) + x.surr_chg_pp(t)
    return x.av_pp(t) == gross and gross < max(
        x.cv_std_pp(t), x.data.net_prem_ratio() * x.cum_prem_pp(t))


def _account_at_cap(x, t):
    """Whether the account's ``min`` takes its cap in month ``t``, the larger of the
    surrender value and the net premiums, below the gross."""
    if not x.is_active(t):
        return False
    gross = x.cv_std_pp(t) + x.surr_chg_pp(t)
    return 0.0 < x.av_pp(t) < gross


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every kind of state the opening
# columns hold: a point in utero, one valued at its birth, inside the module's block and at
# the P코드 window's end, an ordinary point, the waived strand held, the ledgers drained, the
# cap carried from each limb, inside the 면책기간, the 감액기간, the discount and the
# surrender charge's run, 납입완료 at t = 0, a point paid up and the terminal 계약해당일 alone;
# and a new-business row computing its cap from each limb.  In the frame, every branch and
# both sides of each min and max the full grid reaches: a void, the birth, the module's
# block and premium, the P코드 carve-out lifting, each waiver firing and its entries, the
# waived strand, the 면책기간 and the 감액기간 ending, the 누수 gate shut and open, each
# lapse basis's branches, the discount, premiums payable and stopped, each surrender form's
# branches, the graded ladder below and at its cap, the surrender charge running off, the
# account at its gross and at its cap, the taper below 1, a 환급률 node, renewal commission's
# start in the frame and the maturity.
AT_VALUATION = {
    "in utero": lambda x: x.foetal() and 0 < x.duration_mth_init() < x.birth_month(),
    "at the birth": lambda x: x.foetal() and x.duration_mth_init() == x.birth_month(),
    "inside the module's block": lambda x: (
        x.foetal() and x.birth_month() < x.duration_mth_init() < x.foetal_cover_end()),
    "at the P코드 window's end": lambda x: (
        x.foetal() and x.duration_mth_init() == x.foetal_cover_end()),
    "an ordinary point in force": lambda x: not x.foetal() and x.duration_mth_init() > 0,
    "the waived strand held": lambda x: x.pols_waived_init() > 0.0,
    "the ledgers drained": lambda x: any(
        x.cells[c]() < 1.0 for c in LEDGERS),
    "the cap carried from its 13-month limb": lambda x: (
        x.duration_mth_init() > 0
        and x.surr_chg_cap_pp_init() == x.surr_chg_cap_months * x.premium_mth()),
    "the cap carried from its formula limb": lambda x: (
        x.duration_mth_init() > 0
        and x.surr_chg_cap_pp_init() < x.surr_chg_cap_months * x.premium_mth()),
    "the cap computed from its 13-month limb": lambda x: (
        x.duration_mth_init() <= 0
        and x.surr_chg_cap_pp() == x.surr_chg_cap_months * x.premium_mth()),
    "the cap computed from its formula limb": lambda x: (
        x.duration_mth_init() <= 0
        and x.surr_chg_cap_pp() < x.surr_chg_cap_months * x.premium_mth()),
    "inside the 면책기간": lambda x: 0 < x.duration_mth_init() < x.waiting_mths(),
    "inside the 감액기간": lambda x: 0 < x.duration_mth_init() < x.reduction_mths(),
    "inside the discount": lambda x: (
        x.prem_discount_rate() > 0.0
        and 0 < x.duration_mth_init() < x.prem_discount_mths()),
    "inside the surrender charge's run": lambda x: (
        0 < x.duration_mth_init() < x.surr_chg_period()),
    "납입완료 at t = 0": lambda x: x.duration_mth_init() == x.prem_period_mths(),
    "paid up": lambda x: x.duration_mth_init() > x.prem_period_mths(),
    "the terminal 계약해당일 alone": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "a void": lambda x, t: x.pols_void(t) > 0.0,
    "the birth in the frame": lambda x, t: (
        t > x.t_entry() and x.foetal() and x.duration_mth(t) == x.birth_month()),
    "the module's block": lambda x, t: (
        x.foetal() and x.birth_month() < x.duration_mth(t) < x.foetal_cover_end()),
    "the module's premium": lambda x, t: (
        x.in_cover(t) and x.foetal() and x.duration_mth(t) <= x.foetal_prem_end()),
    "the P코드 carve-out lifting in the frame": lambda x, t: (
        t > x.t_entry() and x.foetal() and x.waiver_child()
        and x.duration_mth(t) == x.foetal_cover_end()),
    "the child's waiver firing": lambda x, t: x.waiver_rate_child(t) > 0.0,
    "the 계약자's waiver firing": lambda x, t: x.waiver_rate_payer(t) > 0.0,
    "waiver entries": lambda x, t: x.pols_waiver_entry(t) > 0.0,
    "the waived strand": lambda x, t: x.pols_waived(t) > 0.0,
    "the 면책기간 ending in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.waiting_mths() > 0),
    "the 감액기간 ending in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.reduction_mths() > 0),
    "the 누수 gate shut": lambda x, t: (
        x.in_cover(t) and x.born(t) and x.sum_assured(_cover(x, "liability")) > 0.0
        and x.duration_mth(t) % x.liability_cycle_mths < 3),
    "the 누수 gate open": lambda x, t: (
        x.in_cover(t) and x.born(t) and x.sum_assured(_cover(x, "liability")) > 0.0
        and x.duration_mth(t) % x.liability_cycle_mths >= 3),
    "the log-linear lapse": lambda x, t: (
        x.lapse_basis() == "loglinear" and x.in_cover(t)
        and x.duration_mth(t) < x.prem_period_mths()),
    "the disclosed lapse's first ten years": lambda x, t: (
        x.lapse_basis() == "disclosed" and x.in_cover(t) and x.duration_mth(t) < 120),
    "the disclosed lapse's next five": lambda x, t: (
        x.lapse_basis() == "disclosed" and x.in_cover(t)
        and 120 <= x.duration_mth(t) < 180),
    "the disclosed lapse at its completion rate": lambda x, t: (
        x.lapse_basis() == "disclosed" and x.in_cover(t)
        and 180 <= x.duration_mth(t) < x.prem_period_mths()),
    "the flat lapse": lambda x, t: (
        x.lapse_basis() == "flat" and x.in_cover(t)
        and x.duration_mth(t) < x.prem_period_mths()),
    "the ultimate lapse": lambda x, t: (
        x.in_cover(t) and x.duration_mth(t) >= x.prem_period_mths()),
    "the discount": lambda x, t: x.premiums(t) > 0.0 and x.prem_discount_factor(t) < 1.0,
    "premiums payable": lambda x, t: x.premiums(t) > 0.0,
    "premiums stopped in cover": lambda x, t: (
        x.in_cover(t) and x.duration_mth(t) > x.prem_end()),
    "the 표준형's value": lambda x, t: x.cv_form() == "std" and x.cv_pp(t) > 0.0,
    "the 미지급형's nil value while paying": lambda x, t: (
        x.cv_form() == "susp" and x.is_active(t)
        and x.duration_mth(t) < x.prem_period_mths() and x.cv_std_pp(t) > 0.0),
    "the 미지급형's value after paying": lambda x, t: (
        x.cv_form() == "susp" and x.cv_pp(t) > 0.0),
    "the graded ladder below its cap": lambda x, t: (
        x.cv_form() == "graded" and x.is_active(t)
        and x.duration_mth(t) >= x.prem_period_mths()
        and x.cv_grade_ratio(t) < x.cv_floor_ratio()),
    "the graded ladder at its cap": lambda x, t: (
        x.cv_form() == "graded" and x.is_active(t)
        and x.duration_mth(t) >= x.prem_period_mths()
        and x.cv_grade_ratio(t) == x.cv_floor_ratio()),
    "the surrender charge running off": lambda x, t: x.surr_chg_pp(t) > 0.0,
    "the account at its gross": lambda x, t: _account_at_gross(x, t),
    "the account at its cap": lambda x, t: _account_at_cap(x, t),
    "the taper below 1": lambda x, t: (
        x.is_active(t) and x.refund_taper_at(x.duration_mth(t)) < 1.0),
    "a 환급률 node": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) in (12, 36, 60, 120, 180, 240, 360, 480,
                                                  600, 720)
        and x.refund_taper_at(x.duration_mth(t)) == 1.0),
    "renewal commission starting in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == 12),
    "the maturity": lambda x, t: x.pols_maturity(t) > 0.0,
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``, the
    latter in some month of its frame on the books."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    reached |= {what for what, holds in IN_FRAME.items()
                if any(holds(x, t) for t in frame)}
    return reached


def _partings(s_proj, sec_proj, month):
    """``{residual: (parting, tolerance)}``: the largest absolute parting of each residual
    of :data:`RESIDUALS` between S point ``s_proj`` and SEC row ``sec_proj``, at every
    argument S cached inside the row's frame, on SEC's clock; and the tolerance the row's
    check holds the residual to (:func:`_tolerance`).  The two parameterless residuals, the
    exits' total and the acquisition cost's cap, are compared at their one value, the exits'
    on a row issued at or after the valuation date alone, whose frame holds S's whole."""
    found = {}
    end = sec_proj.proj_len()
    for name in sorted(RESIDUALS):
        parting = 0.0
        for args in _cached_args(s_proj.cells[name]):
            if not args:
                if name == "check_exit_total_resid" and month > 0:
                    continue
                parting = max(parting, abs(s_proj.cells[name]()
                                           - sec_proj.cells[name]()))
                continue
            t = args[0] - month
            if 0 <= t < end:
                parting = max(parting, abs(s_proj.cells[name](args[0])
                                           - sec_proj.cells[name](t)))
        found[name] = (parting, _tolerance(sec_proj, name))
    return found


def _settle(records, case, model, key, s_proj=None):
    """Record what the rules and the core grid's reach need of a row, and release it.

    ``case`` is the row's (kind, S point, source_mth) and ``key`` its registry key in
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
        s, sec = _s_of(spliced, case[0]), _sec_of(spliced, case[0])
        _settle(records, case, sec, _row_key(sec, *case), _swept(s, case[1]))
    return records[case]


# ---------------------------------------------------------------------------
# Helpers of the every-state test, which TestTheSplice holds


def _every_state_months(end):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first 30, through which the birth, the module's block and the P코드 window, the
    면책기간 and the 감액기간 end and ``Data``'s rules for each hold; each anniversary and
    the months either side of it, where the 납입기간, the discount, the surrender charge, the
    누수 cycle and the lapse's steps end; and the last 13 months of the frame.  With
    ``KRLIB_SEC_FULL=1``, every month.  Each after the twin's month, 0, and before ``end``.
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

    First ``frac_open`` at each cause in every month before issue, on the point as made:
    the issue value 1.0, without a read of its column, so that the four ledgers' accessors,
    :data:`LEDGERS`, hold no value after.  Then every cell of :data:`OUTSIDE_COVER`,
    ``pols_if_at``, ``pols_pay_at`` and ``pols_waived_at`` at each timing, ``claims`` at
    each kind of :data:`KINDS` and at ``ALL``, its total, and ``benefit_pp`` at each of
    :data:`BENEFITS`, in every month before issue and at ``t = proj_len()``, the first
    month after the frame, which the count's look-ahead reads, against
    :data:`OUTSIDE_COVER`, the counts all 0.0.  Then whether any of :data:`IN_COVER_ONLY`
    was evaluated at a month outside the frame on the way.  A cell that raises is reported
    as a fault too, so the scan goes on.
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
        for cause in CAUSE_CODES:
            ask("frac_open", (t, _code(p, cause)), 1.0)
    opened = [name for name in LEDGERS if list(p.cells[name].keys())]
    if opened:
        faults.append(f"{where}: a ledger before issue read its column: {opened}")
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        for cell in ("pols_if_at", "pols_pay_at", "pols_waived_at"):
            calls += [(cell, (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in (*KINDS, "ALL")]
        calls += [("benefit_pp", (t, _code(p, kind)), 0.0) for kind in BENEFITS]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside the frame: {read}")
    return faults


# An argument each cell of a timing, a kind, a cause or a cover does not know, and its
# refusal, each a code, an int, as the C step passes them: a timing past AFT_DECR, inside
# the width the kinds give every cache of t and a code, which no count has; a claim kind
# past ALL; a claim kind that is no benefit per policy, which benefit_pp does not take; a
# cause past the incidence table's, inside the width, in each cell of a cause; a cause of
# the incidence table that keeps no ledger; and a cover past the sa_ columns, inside the
# width.  Each is the name of a code the model holds, or a number.
UNKNOWN = (("pols_if_at", 4, "invalid timing"),
           ("pols_pay_at", 4, "invalid timing"),
           ("pols_waived_at", 4, "invalid timing"),
           ("claims", 12, "invalid kind"),
           ("benefit_pp", "DEATH", "invalid kind"),
           ("inc_rate", 11, "invalid cause"),
           ("inc_rate_mth", 11, "invalid cause"),
           ("frac_open", "INC_DISABILITY", "invalid cause"),
           ("cover_open", 11, "invalid cover"))


def _unknown_faults(p, where):
    """Where ``p`` does not refuse each of :data:`UNKNOWN`'s arguments, in the first month
    of its frame, in the month before it where it has one, and at ``t = proj_len()``: an
    unknown timing, kind or cause raises in every month, as each docstring says, rather than
    reading as 0 outside the frame, where the C step's code would index past its cache."""
    faults = []
    entry, end = p.t_entry(), p.proj_len()
    for t in sorted({entry, end, *([entry - 1] if entry > 0 else [])}):
        for cell, arg, message in UNKNOWN:
            arg = _code(p, arg) if isinstance(arg, str) else arg
            try:
                got = p.cells[cell](t, arg)
            except Exception as err:            # the refusal, compared below
                if _raised(err) != f"ValueError: {message}":
                    faults.append(f"{where}: {cell}({t}, {arg!r}) raised {_raised(err)}")
            else:
                faults.append(f"{where}: {cell}({t}, {arg!r}) = {got!r}, not refused")
    return faults


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: every state S reaches, first, which reads every S point through the generator,
    so that T2 can release the points it is done with (:func:`_done_with`); then the rules,
    the residuals' floors, the guards on its future rows, the block and the core's reach."""

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches, first, before T2 releases the S points it is done with

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Child_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
        can be, so they must accept each state the S model reaches: a rule exercised only on
        the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So
        each point of S is restated in force by the generator at the edges of its windows,
        or with ``KRLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside the twins: ``Data`` reads it,
        and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at
        M10).  Of the inputs, the modules a point carries move the states it reaches, the
        waived strand by its waivers and the ledgers by its birth, and the cap's limb moves
        the cap; the inflation, the one Reference the splice sets, moves none.  So the test
        runs on each set of inputs on which those states differ (precised at M9):

        * the splice's main pair, the variants beside S's points: by default the points
          whose states meet each of ``Data``'s state rules at its edge, the 30세만기 points 9
          and 16, the child's waiver alone on an ordinary point and both waivers on a 태아
          point, point 10, the child's waiver alone on a 태아 point, which fires first at the
          P코드 carve-out's end, point 8, neither waiver, and point 18, born in its first
          month; every point with ``KRLIB_SEC_FULL=1``;
        * the formula pair, the cap carried from the formula's limb: point 9 by default,
          every point of the pair with ``KRLIB_SEC_FULL=1``.

        And the rules are met at their edges: on point 10 the waived strand is 0 at the
        carve-out's end and above 0 the month after, and on point 16 each ledger is 1 at the
        birth and below 1 the month after.  ``Child_KR_SEC`` refuses no state
        ``Child_KR_S`` reaches on these inputs, so none is set aside.
        """
        short = (8, 9, 10, 16, 18)
        sets = {"spliced": (spliced[0], SPLICED_REFS, None if SEC_FULL else short),
                "cap": (spliced[2], {**SPLICED_REFS, **CAP_REFS},
                        None if SEC_FULL else (9,))}
        found, states = {}, {}
        for tag, (s, refs, points) in sets.items():
            reached = _states(s, points)
            table, companions = build_sec_table(_spec(reached), s)
            assert companions == {}
            assert len(table) == len(s.Data.model_point_table()) + len(reached)
            folder = _sec_inputs(tmp_path / tag, table)
            states[tag] = table
            refused = _refused_in_force(folder, refs)
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
        assert not found, found
        main = states["spliced"]

        def state(s_point, month, column):
            policy = S_ALL.at[s_point, "policy_id"]
            hit = main[(main["source_policy_id"] == policy) & (main["source_mth"] == month)
                       & (main["row_kind"] == "derived")]
            assert len(hit) == 1, (s_point, month)
            return float(hit[column].iloc[0])

        f = int(S_ALL.at[10, "birth_month"]) + 12
        assert state(10, f, "pols_waived_init") == 0.0 < state(10, f + 1, "pols_waived_init")
        b = int(S_ALL.at[16, "birth_month"])
        for column in LEDGERS:
            assert state(16, b, column) == 1.0 > state(16, b + 1, column), column

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in (*SPLICES, *CAP_SPLICES)])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records,
                                                          kind, s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column the SEC
        row did not carry, or carried from the wrong instant, would make SEC part from S
        here, and nowhere else, because on a point issued at ``t = 0`` the two clocks
        coincide and the opening state is the issue value.  For the same reason it is the
        test that catches a policy month passed as ``t`` (R1a) and a recursion that opens at
        the wrong month.  The frame comparisons read SEC row ``t`` against S row ``t + d`` in
        every column of ``result_cf``, ``result_val`` and every column of ``result_pols``
        both reports hold, failing frames that end apart.  The cell comparison then
        evaluates every cell of S's but :data:`SPLICE_EXEMPT`, at every argument S cached
        inside its own frame from month ``d`` on, moved onto SEC's clock: the count at every
        timing, both strands and the month's waiver entries, the voids, deaths, lapses and
        maturities, the four ledgers, the seven benefits and the eleven kinds of claim, the
        account, the surrender charge and the surrender value among them (:func:`_sweep_s`).
        Each compares to 1e-9 relative with no absolute floor, but the residuals, at a tenth
        of their checks' tolerances (:func:`_compare`).  An S cell this model lacked would
        fail it.

        The months straddle each event the opening state carries: the waived strand in
        utero, where the 계약자's waiver alone has fired, at the P코드 carve-out's end, where
        the child's starts, and at 납입완료, where both stop; the ledgers before the birth,
        where they are 1, and late in cover, where a ledger restarted at 1 overstates the
        diagnoses by 28% (KRLIB-SEC-PLAN.md §6.7, *Measurements*); and the cap inside the
        surrender charge's run, carried from the 13-month limb on the main pair and from the
        formula's on the formula pair (:data:`CAP_MTHS`), whose twins compute it, at month
        0, against S's own.  The row is then recorded for the rules test and released
        (:func:`_settle`).
        """
        s, sec = _s_of(spliced, kind), _sec_of(spliced, kind)
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        exempt = FUTURE_EXEMPT if month == 0 else SPLICE_EXEMPT
        try:
            assert _compare(s_proj, sec_proj, month, exempt) == []
        finally:
            del sec_proj
            _settle(splice_records, (kind, s_point, month), sec, key, s_proj)
            del s_proj
            _done_with(spliced, (kind, s_point, month))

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

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the terminal 계약해당일,
        in ``result_cf``, ``result_val`` and every column of ``result_pols`` S's has, and
        every cell of S's but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside
        its own frame, moved ``k`` later, the cap and the two cells of its formula among
        them.  Each compares as the splice compares (:func:`_compare`).  Before issue every
        column of the three reports is an exact zero, and the policies arrive in month ``k``
        as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate has been evaluated at a month before issue.  A recursion based at
        ``t == 0`` rather than at ``t_entry()`` still gives the right numbers, each rate
        answering 0 outside the frame, and this is the only test that sees it.  The
        pre-issue rows are asserted present before they are asserted zero, in each report:
        a frame that opened at issue would have none, and its zeros would hold of nothing.
        """
        s, sec = _s_of(spliced, "future"), _sec_of(spliced, "future")
        s_proj = _swept(s, s_point)
        key = _row_key(sec, "future", s_point, -k)
        sec_proj = projection(sec, key)
        try:
            frames = {name: sec_proj.cells[name]()
                      for name in ("result_cf", "result_pols", "result_val")}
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
        No tolerance of this model scales with a month's own amounts, so one figure a row
        suffices.  The three figures, the tolerance, the floor and the largest parting, are
        printed, a line a residual, which ``pytest -rP`` shows.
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
          on a point in force past it, and so does a ledger, a strand or the cap's first
          policy year read from issue rather than from ``t_entry()``.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion based
          at ``t == 0`` reads the pre-issue zeros, so no number shows it and no argument goes
          negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).  The cap of a point
          issued at or after the valuation date reads its first policy year in
          ``risk_prem_ann_pp()``, a cell of no month, which this scan reads no ``t`` of.
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``KRLIB_SEC_FULL=1``.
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
    # The guards outside cover, on the committed points and the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside the frame each cell holds :data:`OUTSIDE_COVER`'s value, and reads no
        rate.

        On every committed point, in every month before issue and in the first month after
        the frame, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts at every timing, the claims of every kind and
        their total, and the benefits are 0, and before issue each ledger is 1, its issue
        value; and an unknown timing, kind or cause raises there as in the frame.  So
        afterwards none of :data:`IN_COVER_ONLY` may hold a value from outside the frame:
        ``is_active``'s docstring promises that outside it no count evaluates a rate, and no
        table is read at an attained age or a policy year the policy does not have; and
        before issue each ledger is 1 without a read of its column, which on a point not yet
        in force holds 1 too and so gives the same number, its accessors holding no value
        after the ledgers are asked there first.  The committed table's points issued after
        the valuation date are two, so the same scan runs on the splice's future rows, the
        core's or, with ``KRLIB_SEC_FULL=1``, all of them.  Each row is made afresh first
        and released after.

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
                p = projection(model, key)
                faults += _outside_cover_faults(p, f"point {point_id}")
                faults += _unknown_faults(p, f"point {point_id}")
                del p
                _release(model, key)
        finally:
            _release_all(model)
            model.close()
        futures = _selected(FUTURES, CORE_FUTURES)
        for s_point, k in futures:
            sec = _sec_of(spliced, "future")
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

        S point 9's twin, the point restated at month 120 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..372 and equal S's frame
        added to itself moved 120 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
        """
        s, sec = spliced[0], spliced[1]
        cases = (("derived", 9, 120), ("future", 9, -12))
        keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
        assert len(keys) == 2, "the block's rows are the core's"
        twin = _row_key(sec, "twin", 9, 0)
        try:
            frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
        finally:
            for key in (twin, *keys):
                _release(sec, key)
        block = pd.concat(frames).groupby(level="t").sum()
        sdf = _swept(s, 9).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 120).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(373))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over the splice's
        S table, each property below holds of some core case: both sexes of the insured and
        of the 계약자; each issue age of the shipped points and the variants; 태아 and not, and
        the earliest and the latest birth months; each term, 납입기간, surrender form and
        lapse basis; each waiver off and on; the broad definitions, the 면책기간, the
        감액기간, the discount and a mortality factor above 1; a point without the liability
        block; the formula pair; and each kind of valuation month: in utero, at the birth,
        inside the module's block, at the P코드 window's end, inside the 면책기간, at
        납입완료, an anniversary, the month before one and the months between, the frame's
        last covered month and the terminal 계약해당일 alone.  And of some core future case:
        issued off the valuation anniversaries and on them, more than a year on, and the
        horizon itself, on a 태아 point and on an ordinary one.

        Then, on the splice's models, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the cap from each limb, carried and computed; and every branch and both sides
        of every ``min`` and ``max`` the full grid reaches.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        def at(p, column):
            return S_ALL.at[p, column]

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"payer_sex {x}": (lambda k, p, d, x=x: at(p, "payer_sex") == x
                                  and at(p, "waiver_payer") == 1) for x in ("M", "F")},
            **{f"issue_age {v}": (lambda k, p, d, v=v: at(p, "issue_age") == v)
               for v in (0, 5, 15, 30)},
            **{f"foetal {v}": (lambda k, p, d, v=v: at(p, "foetal") == v) for v in (0, 1)},
            **{f"birth_month {v}": (lambda k, p, d, v=v: at(p, "foetal") == 1
                                    and at(p, "birth_month") == v) for v in (1, 6)},
            **{f"{c} {v}": (lambda k, p, d, c=c, v=v: at(p, c) == v)
               for c, vs in (("term_age", (30, 100, 110)),
                             ("prem_period_years", (10, 20, 30)),
                             ("cv_form", ("std", "susp", "graded")),
                             ("lapse_basis", ("loglinear", "disclosed", "flat")),
                             ("waiver_child", (0, 1)), ("waiver_payer", (0, 1)),
                             ("broad_def", (1,)), ("waiting_mths", (3,)),
                             ("reduction_mths", (12,)), ("sa_liability", (0,)))
               for v in vs},
            "the discount": lambda k, p, d: at(p, "prem_discount_rate") > 0,
            "a mortality factor above 1": lambda k, p, d: at(p, "mort_be_factor") > 1,
            "the formula pair": lambda k, p, d: k == "cap",
            "in utero": lambda k, p, d: at(p, "foetal") == 1 and 0 < d < at(p, "birth_month"),
            "at the birth": lambda k, p, d: at(p, "foetal") == 1 and d == at(p, "birth_month"),
            "inside the module's block": lambda k, p, d: (
                at(p, "foetal") == 1 and at(p, "birth_month") < d < at(p, "birth_month") + 12),
            "at the P코드 window's end": lambda k, p, d: (
                at(p, "foetal") == 1 and d == at(p, "birth_month") + 12),
            "inside the 면책기간": lambda k, p, d: 0 < d < at(p, "waiting_mths"),
            "at 납입완료": lambda k, p, d: d == 12 * at(p, "prem_period_years"),
            "on an anniversary": lambda k, p, d: d > 0 and d % 12 == 0,
            "in the month before one": lambda k, p, d: (d + 1) % 12 == 0,
            "between them": lambda k, p, d: d % 12 not in (0, 11),
            "in the last covered month": lambda k, p, d: d == FRAME[p] - 2,
            "at the terminal 계약해당일 alone": lambda k, p, d: d == FRAME[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
            "a 태아 point issued later": lambda p, k: at(p, "foetal") == 1,
            "an ordinary point issued later": lambda p, k: at(p, "foetal") == 0,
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

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_child_c4_also`, a code is simply not compared.  So the cells of a code are
        read from the model, each of a month and one more parameter, a timing, a kind, a
        cause or a cover (:func:`_coded_cells`); and what each takes is derived in modelx,
        not read from :data:`CODED`: on a fresh read of the committed model, and on every
        row of the splice grid this run selects, of both pairs, the twins, the rows
        restated in force and the future rows among them, each such cell is asked every
        code in the caches' one inner width, 0 to 11, in the row's first month on the
        books, and the codes it takes are those it does not refuse by its parameter's name
        (:func:`_codes_taken`): the counts' four timings, the claims' eleven kinds and their
        total, ``ALL``, the benefits' seven, the incidence's eleven causes and its monthly
        probability's nine, the ledgers' four and the eleven covers.  :data:`CODED` must
        name exactly the codes each takes, by the model's own References, row by row.  Then
        :func:`_child_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time: it must ask each cell of a code at every code the
        cell takes on the row, in every month of the frame and the month after it, and no
        other, so that a code left out on one kind of row fails here, where a union over
        the rows would pass it.  And it must be the spec's ``c4_also``, which the
        conventions' C4 on the committed points passes.  Needs no compiler.
        """
        width, found, rows = _inner_width(), [], 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            for name, model in (("committed", fresh), ("spliced", spliced[1]),
                                ("capped", spliced[3])):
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
                    _child_c4_also(stand_in)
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
                    _release(model, key)
        finally:
            _release_all(fresh)
            fresh.close()
        assert rows > len(_committed()) and not found, (rows, found[:10])
        assert SPEC.c4_also is _child_c4_also, SPEC.c4_also


# ---------------------------------------------------------------------------
# D5 -- the chains, cold
#
# How many cells deeper than one a month a cold chain may run, the overhead of its head
# and its foot: the cells above the chain and those below it, the first month's rates and
# Data's first reads of its tables.  KRLIB-SEC-PLAN.md §6.7 measured 1,330 for a cold
# net_cf in the last month of cover on its prototype at the longest cover, issued at 0 in
# utero to the 110세만기 with every module on, ``T + 10``, issued now or 120 months on; and
# Child_KR_S's own ran ``T + 7`` to ``T + 10`` on its points.  Term's 16, as for uslib's,
# uklib's and jplib's Term (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month runs a
# frame's length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold in the last month of
# cover, each on a read of its own: (cell, the timing or cause it takes, or None, and the
# months before its own its deepest chain starts, or "none").  The count's head; the two
# strands, each one cell a month; the four ledgers, each one cell a month; the
# roll-forward's residual, which reads the count carried a month on; net_cf over them all;
# and the cap of a point not yet in force, which sums its first policy year's benefit cost
# in ascending months, each month's ledgers finding the month before cached, so that it
# runs no chain at all: it may run at most CHAIN_OVERHEAD deep.  Each chain runs back to
# t_entry() from where it starts.
CHAIN_HEADS = (("net_cf", None, 0), ("pols_if_at", "BEF_NB", 0), ("pols_pay", None, 0),
               ("pols_waived", None, 0), *(("frac_open", cause, 0) for cause in CAUSE_CODES),
               ("check_pols_roll_fwd_resid", None, 0), ("surr_chg_cap_pp", None, "none"))


def _chain_start(p, args, back):
    """The month the deepest chain of a head called at ``args`` starts from: its own, or
    ``back`` months before it; ``"none"`` for a head that runs no chain, whose depth is held
    to the overhead alone, ``t_entry()``."""
    if back == "none":
        return p.t_entry()
    return args[0] - back

# The rows the default run calls cold, of the two the full grid does (_longest_rows): the
# longest cover issued 120 months on, whose frame is the longest proj_len() admits.
COLD_CORE = ("longest later",)


def _chain_args(p, cell, timing):
    """The arguments the chain head ``cell`` is called at on ``p``: none for a cell of no
    month; else the last month of cover, the month before the terminal 계약해당일, whose
    flows are the last a frame holds, with the timing or cause where it takes one."""
    if not p.cells[cell].parameters:
        return ()
    last = p.proj_len() - 2
    if timing is None:
        return (last,)
    return (last, _code(p, timing))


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

    S point 1's twin, the anchor, a 태아 point with both waivers, the liability block and
    the 태아 module, made the note's variant 101: to the 110세만기, the longest term the
    contract issues, 30년납, born in policy month 6, the latest birth month it issues, each
    issued now and 120 months on, the shipped ``future_horizon_mth``: frames of 1,321 and
    1,441 months, the longest ``proj_len()`` admits, whose chains stop at ``t_entry()``.
    Returns ``(rows, frames)``, ``frames`` as ``(name, label, months, t_entry)``.
    """
    committed = _committed()
    anchor = _label(committed, "twin", 1, 0)
    top = committed.index.max()
    labels = [anchor, top + 1]
    rows = committed.loc[[anchor] * 2].set_axis(labels).rename_axis("point_id")
    rows = _then(_set("term_age", labels, 110), _set("prem_period_years", labels, 30),
                 _set("birth_month", labels, 6), _set("duration_mth", [top + 1], -120),
                 _set("policy_id", [top + 1], "CH-COLD"))(rows)
    frames = (("longest now", anchor, 1321, 0),
              ("longest later", top + 1, 1441, 120))
    return rows, frames


@pytest.fixture(scope="class")
def cold_folder(tmp_path_factory):
    """The inputs of :func:`_longest_rows`'s rows, in a folder of their own."""
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows)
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
    """Each place ``cells``' formula formats text, or raises other than a constant, as
    ``(line, what)``.

    Every ``raise`` must call one exception on one string constant, ``raise
    ValueError("invalid cause")``, nothing else: a message built anywhere, at the raise or
    into a local before it, is code in the cell's frame.  And nothing else in the formula
    may format text: no f-string, no call of :data:`TEXT_CALLS` or :data:`TEXT_METHODS` and
    no name of the first, and no ``+`` or ``%`` with text either side (:func:`_is_text`).
    A ``%`` or ``+`` on numbers formats none.  This is the half of uklib's form
    (UKLIB-SEC-PLAN.md, M10) that stage ``"E"`` can hold, as jplib's Term held it from its
    M1's rework: this model's timings, kinds and causes are strings, which its chain cells
    compare, so the other half, which refuses every other string constant, waits for the C
    step, which makes them int codes (JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*).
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


# The cells the chains recurse through, one a chain: the two strands and the ledgers.  Each
# must be among those the chain-refusal test checks.
CHAIN_CELLS = frozenset({"pols_pay", "pols_waived", "frac_open"})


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
        on every platform (F7).  On a model just read, nothing is cached, so modelx's stack
        trace counts how deep a call runs, against one cell a month back to ``t_entry()``
        from the month its deepest chain starts, and :data:`CHAIN_OVERHEAD` more: each of
        :data:`CHAIN_HEADS` in the last month of cover, each on a read of its own, at the
        contract's longest cover, issued in utero and run to the 110세만기, issued now and
        120 months on, every module on (:func:`_longest_rows`), each row's frame asserted
        first, as uslib's §7.5 *Record — M5* and uklib's M1 ask.  The cap of a point not
        yet in force runs no chain, and is held to the overhead.  The default run takes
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
                    assert p.age(p.proj_len() - 1) == 110, label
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
        through: ``proj_len()``, which every report reads first.  On a model just read, at
        the contract's longest cover, issued 120 months on (:func:`_longest_rows`), each of
        :data:`CHAIN_HEADS` is called cold in the last month of cover, under modelx's stack
        trace, and the cells on each stack it builds are counted.  A cell some stack holds
        twice or more is one a chain recurses through; none of them may format text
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
# point_ids are the committed table's: 1 to 10 the twins of S's points; 11 to 19, the anchor
# at 3, 5, 17, 36, 83, 240, 900, 1,020 and 1,200; 20, the 미지급형 point at 240; 21, the
# graded point at 264; 22, the 110세만기 태아 point at 14; 23, the point issued at 15 at 2;
# 24, the point issued at 30 at 300; 25, the 30세만기 point at 359; 26 and 27, the 30년납
# 태아 point at 11 and 360; 28 and 29, the anchor issued 13 months on and the 110세만기
# point issued 120 months on; and 30, the point issued at 30 at 24 under the cap's formula
# limb.  A {file} in a message is the table's filename: every case is read by one model,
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
    return f"{{file}}: {column} must be 0 or 1; it is not at point_id {points}"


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


def _at_birth(column, points):
    return (f"{{file}}: {column} must be 1 at a duration_mth at or before birth_month, no "
            f"diagnosis having been made; it is not at point_id {points}")


NAN = float("nan")
FLAGS = ("foetal", "waiver_child", "waiver_payer", "broad_def")
INTS = ("issue_age", "birth_month", "term_age", "prem_period_years", "payer_age",
        "waiting_mths", "reduction_mths", "prem_discount_mths")
COVERS = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral", "cardiac",
          "surgery", "fracture", "burn", "liability", "neonatal")
AMOUNTS = ("premium_foetal_mth", "hosp_daily", *(f"sa_{c}" for c in COVERS),
           "mort_be_factor")
# Every column Data reads, in the order it asks for them.
READ = ("point_id", "policy_count", "duration_mth", "pols_waived_init", *LEDGERS,
        "surr_chg_cap_pp_init", "policy_id", "sex", "payer_sex", "cv_form", "lapse_basis",
        *FLAGS, *INTS, "premium_mth", "premium_foetal_mth", "cv_floor_ratio", "hosp_daily",
        *(f"sa_{c}" for c in COVERS), "prem_discount_rate", "mort_be_factor")
LADDER = ("{file}: term_age must be 10, 20, 30, 80, 90, 100 or 110, the contract's 만기 "
          "ladder; it is not at point_id {points}")
PAYING = ("{file}: prem_period_years must be 10, 15, 20, 25 or 30, at most the years of "
          "cover, term_age - issue_age; it is not at point_id {points}")
FOETAL = ("{file}: a foetal point must be issued at issue_age 0, its gyeyak nai, and born "
          "in policy month 1 or later; it is not at point_id {points}")
NOT_FOETAL = ("{file}: birth_month must be 0 on a point that is not foetal; it is not at "
              "point_id {points}")
WAITING = ("{file}: waiting_mths must be 0 below boheom nai 15 and on a foetal point, where "
           "the contract writes no waiting period; it is not at point_id {points}")
PREMIUM = "{file}: premium_mth must be a number above 0; it is not at point_id {points}"
CAP_ISSUED = ("{file}: surr_chg_cap_pp_init must be blank on a policy not yet in force, "
              "duration_mth 0 or less, whose cap the model computes; it is not at point_id "
              "{points}")
CAP_HELD = ("{file}: surr_chg_cap_pp_init must be a number, 0 or more, on a policy in "
            "force, the cap fixed at its gyeyagil; it is not at point_id {points}")
FIRST_WAIVER = ("{file}: pols_waived_init must be 0 at a duration_mth at or before the first "
                "policy month a waiver of the point can fire; it is not at point_id "
                "{points}")
WHOLE_MONTHS = ("{file}: duration_mth must be a whole number of months; it is not at "
                "point_id {points}")
HORIZON_121 = ("{file}: duration_mth must be -120 or more, a policy issued at most 120 "
               "months after the valuation date; it is not at point_id [29]")


def _p(message, points):
    """``message`` with its ``{points}`` written, its ``{file}`` left for the case."""
    return message.replace("{points}", str(points))


MALFORMED = [
    # Rule 1: each column Data reads.
    *[(f"no {c} column", _drop(c), f"{{file}} has no {c} column") for c in READ],
    # Rule 2.
    ("a repeated point_id", lambda t: pd.concat([t, t.loc[[16]]]),
     "{file}: point_id [16] appears more than once"),
    # Rule 3.
    ("a negative count", _set("policy_count", [16], -0.1), _count([16])),
    ("a count one float below 0", _set("policy_count", [17], math.nextafter(0.0, -1.0)),
     _count([17])),
    ("a blank count", _set("policy_count", [17], NAN), _count([17])),
    ("two bad counts", _set("policy_count", [16, 18], -1.0), _count([16, 18])),
    ("a text count", _set("policy_count", [19], "abc"), _count([19])),
    ("an infinite count", _set("policy_count", [19], float("inf")), _count([19])),
    # Rule 4.
    ("a fractional duration", _set("duration_mth", [17], 900.5), _p(WHOLE_MONTHS, [17])),
    ("a blank duration", _set("duration_mth", [28], NAN), _p(WHOLE_MONTHS, [28])),
    ("a duration at 2**53", _set("duration_mth", [17], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [17]"),
    ("a duration at -2**53", _set("duration_mth", [28], -2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [28]"),
    # Rule 5.
    ("a policy issued 121 months on", _set("duration_mth", [29], -121), HORIZON_121),
    # Rule 6: each flag, at a blank, a text, a half, 2, -1 and one float past each value.
    *[(f"{flag} at {name}", _set(flag, [p], value), _flag(flag, [p]))
      for flag, p in (("foetal", 1), ("waiver_child", 8), ("waiver_payer", 2),
                      ("broad_def", 8))
      for name, value in (("a blank", NAN), ("the text on", "on"), ("0.5", 0.5),
                          ("2", 2), ("-1", -1))],
    *[(f"{flag} one float {name}", _set(flag, [p], value), _flag(flag, [p]))
      for flag, p in (("foetal", 1), ("waiver_payer", 5))
      for name, value in (("past 1", math.nextafter(1.0, 2.0)),
                          ("below 1", math.nextafter(1.0, 0.0)),
                          ("past 0", math.nextafter(0.0, 1.0)),
                          ("below 0", math.nextafter(0.0, -1.0)))],
    # Rule 7.
    ("a blank policy_id", _set("policy_id", [16], NAN),
     "{file}: policy_id must be text; it is not at point_id [16]"),
    ("an unknown sex", _set("sex", [16], "X"), _code_set("sex", ("M", "F"), [16])),
    ("a blank sex", _set("sex", [2], NAN), _code_set("sex", ("M", "F"), [2])),
    ("an unknown 계약자 sex", _set("payer_sex", [6], "W"),
     _code_set("payer_sex", ("M", "F"), [6])),
    ("an unknown surrender form", _set("cv_form", [20], "standard"),
     _code_set("cv_form", ("std", "susp", "graded"), [20])),
    ("an unknown lapse basis", _set("lapse_basis", [21], "level"),
     _code_set("lapse_basis", ("loglinear", "disclosed", "flat"), [21])),
    # Rule 8: each int column at a fraction, a blank, a text and an infinity, and at 2**53.
    *[(f"{c} of {value}", _set(c, [p], value), _whole(c, [p]))
      for c, p, value in (("issue_age", 2, 5.5), ("issue_age", 2, NAN),
                          ("issue_age", 2, "five"), ("issue_age", 2, float("inf")),
                          ("birth_month", 1, 5.5), ("term_age", 16, 100.5),
                          ("prem_period_years", 16, 19.5), ("payer_age", 1, 33.5),
                          ("waiting_mths", 23, 2.5), ("reduction_mths", 23, 11.5),
                          ("prem_discount_mths", 26, 11.5))],
    *[(f"{c} at 2**53", _set(c, [p], 2.0 ** 53), _below(c, [p]))
      for c, p in (("issue_age", 2), ("birth_month", 1), ("term_age", 16),
                   ("prem_period_years", 16), ("payer_age", 1), ("waiting_mths", 23),
                   ("reduction_mths", 23), ("prem_discount_mths", 26))],
    # And the issue age 0 or more, the 계약나이 of a 태아 point, which the committed 태아
    # points hold.
    ("an issue age of -1", _set("issue_age", [2], -1), _zero_up("issue_age", [2])),
    # Rule 9.
    *[(f"a term age of {age}", _set("term_age", [p], age), _p(LADDER, [p]))
      for p, age in ((2, 50), (16, 120), (8, 105))],
    *[(f"a paying period of {years}", _set("prem_period_years", [p], years),
       _p(PAYING, [p])) for p, years in ((2, 12), (16, 0), (17, 35))],
    ("a paying period past the cover", _set("term_age", [23], 30), _p(PAYING, [23])),
    ("a term at the issue age", _set("term_age", [24], 30), _p(PAYING, [24])),
    ("a term below the issue age", _set("term_age", [24], 20), _p(PAYING, [24])),
    # Rule 10.
    ("a 태아 point issued at 5", _set("issue_age", [1], 5), _p(FOETAL, [1])),
    ("a 태아 point born at the 계약일", _set("birth_month", [12], 0), _p(FOETAL, [12])),
    ("a 태아 point born before it", _set("birth_month", [28], -1), _p(FOETAL, [28])),
    ("an ordinary point born at 3", _set("birth_month", [2], 3), _p(NOT_FOETAL, [2])),
    # Rule 11.
    *[(f"{c} of -1", _set(c, [p], -1), _zero_up(c, [p]))
      for c, p in (("waiting_mths", 23), ("reduction_mths", 23),
                   ("prem_discount_mths", 26))],
    ("a 면책기간 issued at 14", _then(_set("issue_age", [7], 14)), _p(WAITING, [7])),
    ("a 면책기간 issued at 5", _set("waiting_mths", [2], 3), _p(WAITING, [2])),
    ("a 면책기간 on a 태아 point", _set("waiting_mths", [11], 3), _p(WAITING, [11])),
    # Rule 12.
    ("a premium of 0", _set("premium_mth", [16], 0.0), _p(PREMIUM, [16])),
    ("a premium one float below 0", _set("premium_mth", [16], math.nextafter(0.0, -1.0)),
     _p(PREMIUM, [16])),
    ("a blank premium", _set("premium_mth", [9], NAN), _p(PREMIUM, [9])),
    ("an infinite premium", _set("premium_mth", [9], float("inf")), _p(PREMIUM, [9])),
    *[(f"{c} one float below 0", _set(c, [p], math.nextafter(0.0, -1.0)), _amount(c, [p]))
      for c, p in zip(AMOUNTS, itertools.cycle((1, 11, 22)))],
    ("a blank mortality factor", _set("mort_be_factor", [10], NAN),
     _amount("mort_be_factor", [10])),
    ("an infinite sum assured", _set("sa_cancer", [10], float("inf")),
     _amount("sa_cancer", [10])),
    *[(f"{c} {name}", _set(c, [p], value), _unit(c, [p]))
      for c, p in (("cv_floor_ratio", 20), ("prem_discount_rate", 26))
      for name, value in (("one float past 1", math.nextafter(1.0, 2.0)),
                          ("one float below 0", math.nextafter(0.0, -1.0)),
                          ("blank", NAN))],
    # Rule 13.
    *[(f"pols_waived_init {name}", _set("pols_waived_init", [p], value),
       _amount("pols_waived_init", [p]))
      for name, p, value in (("one float below 0", 11, math.nextafter(0.0, -1.0)),
                             ("blank", 16, NAN), ("infinite", 16, float("inf")),
                             ("text", 22, "abc"))],
    *[(f"{c} {name}", _set(c, [p], value), _unit(c, [p]))
      for c, p in zip(LEDGERS, (14, 17, 18, 19))
      for name, value in (("one float past 1", math.nextafter(1.0, 2.0)),
                          ("one float below 0", math.nextafter(0.0, -1.0)),
                          ("blank", NAN))],
    # Rule 14.
    ("a twin partly waived", _set("pols_waived_init", [1], 1e-9),
     _issued("pols_waived_init", 0, [1])),
    ("a future point partly waived", _set("pols_waived_init", [28], 1e-9),
     _issued("pols_waived_init", 0, [28])),
    *[(f"a twin with {c} drained", _set(c, [p], math.nextafter(1.0, 0.0)),
       _issued(c, 1, [p])) for c, p in zip(LEDGERS, (2, 3, 9, 29))],
    ("a twin carrying a cap", _set("surr_chg_cap_pp_init", [3], 1.0), _p(CAP_ISSUED, [3])),
    ("a future point carrying a cap of 0", _set("surr_chg_cap_pp_init", [28], 0.0),
     _p(CAP_ISSUED, [28])),
    # Rule 15.
    ("an in-force point without its cap", _set("surr_chg_cap_pp_init", [11], NAN),
     _p(CAP_HELD, [11])),
    ("a cap one float below 0", _set("surr_chg_cap_pp_init", [20], math.nextafter(0.0, -1.0)),
     _p(CAP_HELD, [20])),
    ("an infinite cap", _set("surr_chg_cap_pp_init", [25], float("inf")),
     _p(CAP_HELD, [25])),
    ("a text cap", _set("surr_chg_cap_pp_init", [24], "abc"), _p(CAP_HELD, [24])),
    # Rule 16.
    ("a waived strand before the P코드 carve-out's end", _set("pols_waived_init", [26], 1e-9),
     _p(FIRST_WAIVER, [26])),
    ("a waived strand at the carve-out's end",
     _then(_set("duration_mth", [26], 17), _set("pols_waived_init", [26], 1e-9)),
     _p(FIRST_WAIVER, [26])),
    ("a waived strand without a waiver", _set("pols_waived_init", [24], 1e-9),
     _p(FIRST_WAIVER, [24])),
    # Rule 17.
    *[(f"{c} drained in utero", _set(c, [11], math.nextafter(1.0, 0.0)), _at_birth(c, [11]))
      for c in LEDGERS],
    ("a ledger drained at the birth", _set(LEDGERS[0], [12], 0.999),
     _at_birth(LEDGERS[0], [12])),
    # Each row below breaks two rules and is named by the first, one in each stretch of the
    # list (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*).
    ("a missing column and a repeated point_id (rules 1, 2)",
     lambda t: pd.concat([t, t.loc[[16]]]).drop(columns="mort_be_factor"),
     "{file} has no mort_be_factor column"),
    ("a repeated point_id and a negative count (rules 2, 3)",
     lambda t: pd.concat([t, t.loc[[16]]]).assign(policy_count=-1.0),
     "{file}: point_id [16] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [17], 0.5)),
     _count([16])),
    ("a duration at 2**53 and one past the horizon (rules 4, 5)",
     _then(_set("duration_mth", [17], 2.0 ** 53), _set("duration_mth", [29], -121)),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [17]"),
    ("one past the horizon and a blank flag (rules 5, 6)",
     _then(_set("duration_mth", [29], -121), _set("foetal", [1], NAN)), HORIZON_121),
    ("a blank flag and an unknown sex (rules 6, 7)",
     _then(_set("broad_def", [16], NAN), _set("sex", [17], "X")),
     _flag("broad_def", [16])),
    ("an unknown code and an issue age of 5.5 (rules 7, 8)",
     _then(_set("cv_form", [16], "x"), _set("issue_age", [2], 5.5)),
     _code_set("cv_form", ("std", "susp", "graded"), [16])),
    ("a 면책기간 of 2.5 and a term off the ladder (rules 8, 9)",
     _then(_set("waiting_mths", [23], 2.5), _set("term_age", [2], 50)),
     _whole("waiting_mths", [23])),
    ("a term off the ladder and a 태아 point issued at 5 (rules 9, 10)",
     _then(_set("term_age", [2], 50), _set("issue_age", [1], 5)), _p(LADDER, [2])),
    ("a 태아 point issued at 5 and a 면책기간 issued at 5 (rules 10, 11)",
     _then(_set("issue_age", [1], 5), _set("waiting_mths", [2], 3)), _p(FOETAL, [1])),
    ("a 면책기간 issued at 5 and a premium of 0 (rules 11, 12)",
     _then(_set("waiting_mths", [2], 3), _set("premium_mth", [16], 0.0)), _p(WAITING, [2])),
    ("a premium of 0 and a waived strand below 0 (rules 12, 13)",
     _then(_set("premium_mth", [16], 0.0), _set("pols_waived_init", [11], -1.0)),
     _p(PREMIUM, [16])),
    ("a waived strand below 0 and a twin partly waived (rules 13, 14)",
     _then(_set("pols_waived_init", [11], -1.0), _set("pols_waived_init", [1], 1e-9)),
     _amount("pols_waived_init", [11])),
    ("a twin partly waived and a point without its cap (rules 14, 15)",
     _then(_set("pols_waived_init", [1], 1e-9), _set("surr_chg_cap_pp_init", [11], NAN)),
     _issued("pols_waived_init", 0, [1])),
    ("a point without its cap and a waived strand without a waiver (rules 15, 16)",
     _then(_set("surr_chg_cap_pp_init", [11], NAN), _set("pols_waived_init", [24], 1e-9)),
     _p(CAP_HELD, [11])),
    ("a waived strand without a waiver and a ledger drained in utero (rules 16, 17)",
     _then(_set("pols_waived_init", [24], 1e-9), _set(LEDGERS[0], [11], 0.5)),
     _p(FIRST_WAIVER, [24])),
    # And inside a rule, its columns in the order it reads them.
    ("issue_age and birth_month both fractional (rule 8's order)",
     _then(_set("birth_month", [1], 5.5), _set("issue_age", [2], 5.5)),
     _whole("issue_age", [2])),
    ("an issue age of -1 and prem_discount_mths fractional (rule 8's order)",
     _then(_set("issue_age", [2], -1), _set("prem_discount_mths", [26], 11.5)),
     _whole("prem_discount_mths", [26])),
    ("hosp_daily and sa_cancer both below 0 (rule 12's order)",
     _then(_set("sa_cancer", [1], -1.0), _set("hosp_daily", [2], -1.0)),
     _amount("hosp_daily", [2])),
    ("the waived strand and a ledger both past their ranges (rule 13's order)",
     _then(_set(LEDGERS[3], [14], 2.0), _set("pols_waived_init", [16], -1.0)),
     _amount("pols_waived_init", [16])),
    ("a twin partly waived and a twin carrying a cap (rule 14's order)",
     _then(_set("surr_chg_cap_pp_init", [3], 1.0), _set("pols_waived_init", [1], 1e-9)),
     _issued("pols_waived_init", 0, [1])),
    ("a twin partly waived and a twin with a ledger drained (rule 14's order)",
     _then(_set(LEDGERS[1], [2], math.nextafter(1.0, 0.0)),
           _set("pols_waived_init", [1], 1e-9)),
     _issued("pols_waived_init", 0, [1])),
    ("a twin with a ledger drained and a twin carrying a cap (rule 14's order)",
     _then(_set("surr_chg_cap_pp_init", [3], 1.0),
           _set(LEDGERS[1], [2], math.nextafter(1.0, 0.0))),
     _issued(LEDGERS[1], 1, [2])),
]


EXTRACT_LABELS = tuple(range(130, 100, -1))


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
    """One model, and beside it every table of :data:`MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` at its own file, which clears the table, and
    reads it afresh.  Each table is edited by its committed labels and then relabelled as an
    extract is, :data:`EXTRACT_LABELS`, no row's position plus one, so that a refusal naming
    a row by its position names another (:func:`_relabelled`).  Returns ``(model, {case:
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
    model = mx.read_model(root / SEC, name=_name("malformed"))
    try:
        yield model, files
    finally:
        model.close()


class TestMalformed:
    """T5's malformed tables, on the one model the class's fixture reads."""

    @pytest.mark.parametrize("case, edit, message", MALFORMED,
                             ids=[c[0] for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                   edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each of ``Data``'s eighteen rules but the last, the lapse basis held to the lapse
        table, which needs a table of its own (the next test), is broken here: a column
        missing, a label repeated, a count or a duration not a number in its range, a policy
        issued past the horizon, a flag that is not 0 or 1, a code off its menu, an integer
        column that is not whole or not below ``2**53``, an issue age below 0, a term off
        the 만기 ladder or a 납입기간 off its menu or past the cover, a 태아 point not issued at 0
        or born at or before the 계약일, an ordinary point with a birth month, a 면책기간 the
        contract does not write, an amount or a share outside its range, an opening state no
        policy not yet in force holds, a point in force without its cap, a waived strand
        before the first month a waiver can fire, and a ledger drained before the birth.
        Each range is read one float past each edge, and each state rule at its edge month:
        the carve-out's end, the birth.  Each table is relabelled off its positions
        (:func:`malformed`), and each message names the rows at fault by the labels the file
        gives them.  The last cases hold the rules' order, each breaking two rules and named
        by the first, and inside a rule its columns' order.
        """
        model, files = malformed
        model.Data.model_point_file = files[case]
        _refused_exactly(model.Data.model_point_table,
                         _relabelled(message.format(file=files[case])))


# The lapse basis's cases: the rule broken alone, and beside the rule before it, a ledger
# drained in utero on the anchor in utero (rules 17, 18), which names the table, as every
# row of MALFORMED's breaking two rules does; the lapse table is read by the rule alone, so
# the malformed tables, which share one lapse table, cannot hold it.
LAPSE_BASIS_CASES = [
    ("alone", lambda t: t,
     f"{TABLE}: lapse_basis must be a basis {LAPSE} holds, ['disclosed', 'loglinear']; it "
     f"is not at point_id [8, 24, 30]"),
    ("beside a ledger drained in utero (rules 17, 18)",
     _set(LEDGERS[0], [11], math.nextafter(1.0, 0.0)),
     _at_birth(LEDGERS[0], [11]).format(file=TABLE)),
]


@pytest.mark.parametrize("case, edit, message", LAPSE_BASIS_CASES,
                         ids=[c[0] for c in LAPSE_BASIS_CASES])
def test_a_lapse_basis_the_lapse_table_lacks_is_refused(tmp_path, case, edit, message):
    """``Data``'s eighteenth rule: each point's ``lapse_basis`` is one *lapse_table.csv*
    holds, read through ``Data.lapse_params``, which checks that table first, where
    ``Child_KR_S`` raised a bare ``invalid lapse_basis`` in its first lapse month.

    A lapse table without its ``flat`` row is read: the table names the three points on the
    flat basis, 8, 24 and 30, by label, and the lapse table's rows it holds.  Beside a
    ledger drained in utero, which the seventeenth rule refuses, the table is named by that
    rule, the last before it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*).
    """
    model = _read_edited(tmp_path, edit, {LAPSE: lambda m: m[m["lapse_basis"] != "flat"]})
    try:
        _refused_exactly(model.Data.model_point_table, message)
    finally:
        model.close()


HORIZONS = [(120, None, []), (121, None, []), (119, "later", [29]), (13, "later", [29]),
            (12, "later", [28, 29]), (0, "no future", [28, 29]), (-1, "negative", []),
            (12.0, "later", [28, 29]), (-1.0, "negative", []),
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
    shipped 120 months and past it; the second is refused at 119 and 13, and both at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused, and
    so is one that is not a finite number, at NaN or plus infinity admitting any issue date
    and at minus infinity raising ``OverflowError`` from the message's ``int()``, as jplib's
    W1 probe found (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints
    it.  And one that is not a whole number of months is refused by name, printed as a
    float, before its sign is read: 12.5, which a compiled model would hold as 12, and
    -0.5, which it would hold as 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).
    Setting the Reference clears the table, so each value is read afresh.
    """
    committed = _committed()
    assert [_label(committed, "future", p, -k) for p, k in ((1, 13), (6, 120))] == [28, 29]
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
    its terminal 계약해당일 is a frame of one row.

    The 30세만기 point at its terminal 계약해당일, policy month 360, the frame's last row,
    projects one row whose count matures at nil, no other cash flow, every check closing;
    moved on to ``duration_mth`` 361, the month after it, it is refused.  That is a rule of
    the product, not of the table: it needs the frame the point's own columns give, read
    where the frame is defined, so the table reads, and the point is refused on its first
    projection, rather than projecting nothing.  A loop over the block would meet the point
    only when it reached it, after projecting the points before it, so ``run_sec.py
    --block``, run beside the table, asks every point for its frame first: it fails naming
    the point, and prints nothing but its header before.
    """
    moved = _label(_committed(), "derived", 9, 359)
    model = _read_edited(tmp_path / "at", _set("duration_mth", [moved], 360))
    try:
        p = _point(model, moved)
        df = p.result_cf()
        assert len(df) == 1 and p.pols_maturity(0) == p.pols_if(0) > 0.0
        assert p.claims(0, _code(p, "MATURITY")) == 0.0 == p.av_pp(0)
        assert (df.drop(columns=["pols_if"]) == 0.0).all().all()
        assert all(p.cells[c]() is True for c in CHECK_CELLS)
        del p
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 361))
    message = (f"point_id {moved}: duration_mth 361 is past the end of the frame, whose last "
               f"row, the terminal 계약해당일, is policy month 360")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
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
# point projects at the shipped References, or None).  Data reads an issue age as
# Child_KR_S does, but whole, so each reads.  The contract issues at 0 to 30, the
# pre-2023 envelope's top (KRLIB-SEC-PLAN.md §6.7, *Decided* 8, and §9 item 7), to at most
# the 110세만기, a 태아 point born by its sixth policy month [S8 제61조], and a 계약자 of 20
# to 47 where the 계약자's waiver is attached; and the compiled caches will be sized from
# them; each bound is refused just outside it here, and accepted at it in the edges test.
# And each bound, moved past a committed twin, refuses it, which at the shipped bound
# projects its frame: the Reference is what refuses it.  Point 8 is the oldest, issued at
# 30; point 6 the longest, to 110세; point 1 the anchor, its 계약자 33, born at 5; point 7
# issued at 15.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _term(point, age, bound):
    return (f"point_id {point}: the term age, {age}, is above term_age_max, {bound}: a "
            f"frame would outrun the contract's longest cover")


def _birth(point, month, bound):
    return (f"point_id {point}: the birth month, {month}, is past birth_month_max, {bound}, "
            f"the pre-birth period's cap")


def _payer(point, age, low, high):
    return (f"point_id {point}: the 계약자's age, {age}, is outside payer_age_min to "
            f"payer_age_max, {low} to {high}, where the 계약자's waiver is attached")


NOT_ISSUED = [
    ("an issue age of 31", _set("issue_age", [8], 31), {}, 8, _age_bounds(8, 31, 0, 30),
     None),
    ("an issue age above a bound lowered to 29", None, {"issue_age_max": 29}, 8,
     _age_bounds(8, 30, 0, 29), 841),
    ("an issue age below a bound raised to 1", None, {"issue_age_min": 1}, 9,
     _age_bounds(9, 0, 1, 30), 361),
    ("a term past a bound lowered to 100", None, {"term_age_max": 100}, 6,
     _term(6, 110, 100), 1321),
    ("a birth month of 7", _set("birth_month", [1], 7), {}, 1, _birth(1, 7, 6), None),
    ("a birth month past a bound lowered to 4", None, {"birth_month_max": 4}, 1,
     _birth(1, 5, 4), 1201),
    ("a 계약자 of 19", _set("payer_age", [1], 19), {}, 1, _payer(1, 19, 20, 47), None),
    ("a 계약자 of 48", _set("payer_age", [6], 48), {}, 6, _payer(6, 48, 20, 47), None),
    ("a 계약자 above a bound lowered to 32", None, {"payer_age_max": 32}, 1,
     _payer(1, 33, 20, 32), 1201),
    ("a 계약자 below a bound raised to 34", None, {"payer_age_min": 34}, 1,
     _payer(1, 33, 34, 47), 1201),
    # Each bound written as a float too, which a message prints as an int either way: a
    # refusal printing a bound as set would print 29.0 here, and 29 above.
    ("an issue age above a bound lowered to 29, written as a float", None,
     {"issue_age_max": 29.0}, 8, _age_bounds(8, 30, 0, 29), 841),
    ("a term past a bound lowered to 100, written as a float", None,
     {"term_age_max": 100.0}, 6, _term(6, 110, 100), 1321),
    ("a birth month past a bound lowered to 4, written as a float", None,
     {"birth_month_max": 4.0}, 1, _birth(1, 5, 4), 1201),
    ("a 계약자 above a bound lowered to 32, written as a float", None,
     {"payer_age_max": 32.0}, 1, _payer(1, 33, 20, 32), 1201),
    ("an issue age below a bound raised to 1, written as a float", None,
     {"issue_age_min": 1.0}, 9, _age_bounds(9, 0, 1, 30), 361),
    ("a 계약자 below a bound raised to 34, written as a float", None,
     {"payer_age_min": 34.0}, 1, _payer(1, 33, 34, 47), 1201),
    ("a bound of half a year", None, {"issue_age_max": 29.5}, 1,
     "point_id 1: issue_age_max must be a whole number of years, not 29.5", 1201),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.7,
    *Decided* 8; §9 item 7).

    ``Child_KR_S`` enforces none of them: an issue age of 31 projects, as does a birth
    month of 7, past the 임신 6개월 cap the 약관 writes, and a 계약자 of 19 or 48, outside
    the ages the 계약자's waiver is sold at.  The compiled model's caches will be sized from
    the contract.  So the frame refuses such a point, naming it, as it refuses a point past
    its frame, and every report with it (:data:`NOT_ISSUED`): each value just past a bound,
    and each bound moved past a committed twin, which projects at the shipped bound, on a
    model read afresh.  A bound off by one, or a refusal lost, lets a point through.  The
    table reads either way.  Each message is asserted whole, so that a bound printed as
    set, ``29.0`` where the message ends ``29``, fails, as a substring would not
    (JPLIB-SEC-PLAN.md §4).  Every Reference is set on a model just read, before its
    projection computes anything (K7).  The 계약자's bounds are read only where the
    계약자's waiver is attached: point 2, its 계약자 33 but no waiver of theirs, projects
    under every bound here.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, point).result_cf, message)
        if "payer_age_max" in refs or "payer_age_min" in refs:
            assert _point(model, 2).proj_len() == 1141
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
    """The mortality table is held to every age from 0 to 120, which the clamp reads.

    ``Child_KR_S`` reads the rate at ``min(max(x, 0), 120)``, so a table cut at 110 raises a
    bare ``KeyError`` at 111 on a 계약자 or a 110세만기 point, and one starting at 1 raises
    at 0 on every child.  This model's ``Data`` checks the table's ages, each sex from the
    first to the last, and ``proj_len()`` refuses, on every point whatever its ages, a table
    that does not hold every age from 0 to 120, naming both ends.
    """
    def cut(low, high):
        return lambda m: m[(m["age"] >= low) & (m["age"] <= high)]

    for low, high in ((0, 110), (1, 120)):
        model = _read_edited(tmp_path / f"m{low}_{high}", lambda t: t,
                             {MORT: cut(low, high)})
        try:
            for point in (1, 8, 25):
                _refused_exactly(
                    _point(model, point).result_cf,
                    f"point_id {point}: mort_table.csv holds ages {low} to {high}, where the "
                    f"model reads every age from 0 to 120")
        finally:
            _release_all(model)
            model.close()


# ---------------------------------------------------------------------------
# The References' domains, the frame's order and the rates' bounds


def _from_0(ref, value):
    return f"{ref} must be a finite number, 0 or more, not {float(value)}"


def _share(ref, value):
    return f"{ref} must be a number from 0 to 1, not {float(value)}"


def _inflation_said(value):
    return (f"inflation_rate must be -1 or more, below which (1 + inflation_rate) ** "
            f"(t / 12) has no real value, not {float(value)}")


def _zero_or_more(ref):
    return [(f"{ref} at {case}", ref, value, outcome,
             None if outcome == "accepted" else _from_0(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 0", 0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the int -1", -1, "refused"))]


# A share from 0 to 1: each edge accepted, the float past either refused, and a refused
# value written as an int, the int 2, which the message prints as the float the compiled
# model holds, 2.0, where a refusal printing the share as set would print 2
# (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*; M8's review, finding 4).
def _zero_to_one(ref):
    return [(f"{ref} at {case}", ref, value, outcome,
             None if outcome == "accepted" else _share(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 1", 1, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the float past 1", math.nextafter(1.0, 2.0), "refused"),
                ("the int 2", 2, "refused"))]


def _whole_from(ref, low, unit, cases):
    """The cases of a Reference held to whole numbers of ``unit``, ``low`` or more."""
    said = f"{ref} must be a whole number{unit}, {low} or more, not {{}}"
    return [(f"{ref} at {case}", ref, value, outcome,
             None if outcome == "accepted" else said.format(float(value)))
            for case, value, outcome in cases]


DOMAINS = [
    *_zero_or_more("surr_chg_prem_rate"), *_zero_or_more("surr_chg_sa_rate"),
    *_zero_or_more("surr_chg_cap_months"), *_zero_or_more("acq_cost_ratio"),
    *_zero_or_more("comm_renewal_rate"), *_zero_to_one("comm_init_share"),
    *_whole_from("surr_chg_max_coef", 0, "", (("0", 0, "accepted"),
                                              ("19.5", 19.5, "refused"),
                                              ("the int -1", -1, "refused"))),
    *_whole_from("surr_chg_max_years", 0, " of years", (("0", 0, "accepted"),
                                                        ("6.5", 6.5, "refused"),
                                                        ("the int -1", -1, "refused"))),
    *_whole_from("liability_cycle_mths", 1, " of months",
                 (("1", 1, "accepted"), ("0", 0, "refused"), ("35.5", 35.5, "refused"))),
    *_whole_from("issue_age_min", 0, " of years", (("0", 0, "accepted"),
                                                   ("the int -1", -1, "refused"))),
    *[(f"inflation_rate at {case}", "inflation_rate", value, outcome,
       None if outcome == "accepted" else _inflation_said(value))
      for case, value, outcome in (("-1", -1.0, "accepted"),
                                   ("the float below -1", math.nextafter(-1.0, -2.0),
                                    "refused"),
                                   ("the int -2", -2, "refused"),
                                   ("minus infinity", -math.inf, "refused"))],
    *[(f"ref_age at {case}", "ref_age", value, outcome,
       None if outcome == "accepted"
       else f"ref_age must be a whole number of years from 0 to 120, not {float(value)}")
      for case, value, outcome in (("0", 0, "accepted"), ("120", 120, "accepted"),
                                   ("40.5", 40.5, "refused"), ("121", 121, "refused"),
                                   ("-1", -1, "refused"))],
    # The 기준연령's sex, a float the projection computes with, 0.0 as shipped, held to 0
    # or 1, each written as a float and the F as an int too, a fraction and a value not
    # finite refused in both engines, the compiled model holding each as set
    # (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*; M8's review, finding 3).
    *[(f"ref_sex at {case}", "ref_sex", value, outcome,
       None if outcome == "accepted"
       else f"ref_sex must be 0, for M, or 1, for F, not {float(value)}")
      for case, value, outcome in (("0.0, M", 0.0, "accepted"), ("1.0, F", 1.0, "accepted"),
                                   ("the int 1, F", 1, "accepted"), ("0.5", 0.5, "refused"),
                                   ("NaN", math.nan, "refused"),
                                   ("infinity", math.inf, "refused"),
                                   ("minus infinity", -math.inf, "refused"),
                                   ("the int 2", 2, "refused"),
                                   ("the int -1", -1, "refused"))],
    # The bound written as a float too, which the message prints as an int either way: a
    # refusal printing it as set would print 121.0 (JPLIB-SEC-PLAN.md §4, *Decided at the
    # reviews of M10, M4 and Term's pool*; M8's review, finding 5).
    *[(f"term_age_max at {case}", "term_age_max", value, outcome,
       None if outcome == "accepted"
       else f"term_age_max must be at most 120, the age mort_rate_at_age clamps to, not "
            f"{int(value)}")
      for case, value, outcome in (("120", 120, "accepted"), ("121", 121, "refused"),
                                   ("121.0", 121.0, "refused"))],
]

# The twin of S's point every case compares with S at an accepted value: the 30세만기 point,
# the shortest frame.
DOMAIN_TWIN = 9

# The accepted cases whose twin the default run compares with S, two: a twin's comparison
# costs most, and the frame's acceptance, asked of every point, costs little.  The full grid
# compares every accepted case's twin (KR6).  At a cap of 0 months the cap, the surrender
# charge, the acquisition cost and the initial commission are 0, and the account takes the
# other side of its min; at an inflation of -1, the edge of its domain, the factor is
# 0.0 ** (t / 12), 1 at t = 0 and 0 in every month after, and every expense but the first
# month's is 0, in both models.
DOMAINS_COMPARED = frozenset({"surr_chg_cap_months at 0", "inflation_rate at -1"})


@pytest.mark.parametrize("case, ref, value, outcome, message", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, outcome, message):
    """A Reference outside its domain is refused on every point, and inside it every point
    projects (§6.7, T5).

    This model keeps S's formulas, and its frame refuses such a value on every point, naming
    the point and the Reference, the message whole; the float next outside an edge is
    refused, and so is a value written as an int, which the message prints as the float a
    compiled model holds (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*); NaN and
    the infinities are refused on every point (:data:`NONFINITE_DOMAINS`).  The 기준연령
    the notional 보험가입금액 is read at is a whole age the mortality table holds, at a sex
    it holds, where ``Child_KR_S``'s lookup raised a bare ``KeyError``; the cap's months and
    rates, the acquisition ratio and the renewal commission are numbers 0 or more, the
    initial commission's share a share, the 해약공제계수's cap and the 해약공제기간's whole
    numbers 0 or more, the liability block's cycle a whole number of months, 1 or more,
    which ``Child_KR_S`` divided by without a word at 0, the youngest issue age a whole
    number of years, 0 or more, the 계약나이 of a 태아 point, and the expense inflation -1
    or more, below which its power ``(1 + r) ** (t / 12)`` has no real value, minus infinity
    among the refused.  Inside it the frame refuses no point, and the twin of S's 30세만기
    point is S's in every cell.  The value is set in both
    models as each is read, before either computes anything, the form that runs compiled
    unchanged (K7).  Every case runs by default; the twin's comparison with S runs by
    default on :data:`DOMAINS_COMPARED`, and on every accepted case with the full grid.
    """
    sec = mx.read_model(model_path(SEC), name=_name("domain"))
    s = mx.read_model(model_path(TWIN), name=_name("domain_s"))
    try:
        setattr(sec.Projection, ref, value)
        # S holds the 기준연령's sex as its letter, this model as the letter's code.
        setattr(s.Projection, ref, ("M", "F")[int(value)]
                if ref == "ref_sex" and outcome == "accepted" else value)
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
            assert _compare(s_proj, _point(sec, twin), 0, FUTURE_EXEMPT) == [], case
            del s_proj
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


# The rate bounds' breaks, each a set of edits that carries one rate past 1 on a point: the
# insured's mortality times mort_be_factor; the 계약자's times 1 + payer_disab_ratio; the
# broad definitions' cerebral incidence times broad_def_factor, broad_def set on the point;
# and the child's waiver, its sum of cancer, cerebral and cardiac incidences carried past 1
# at the 만나이 10 pivot of the male table, inside the window of every male point with the
# child's waiver issued below 10.  Each breaks at the youngest age of its window but the
# child's waiver, at 10.  Each is (the table's edit of a label, the input tables' edits).
_FACTOR = 1e6


def _break_insured(label):
    return _set("mort_be_factor", [label], _FACTOR), {}


def _break_payer(label):
    return (lambda t: t), {BASIS: _basis_set("payer_disab_ratio", _FACTOR)}


def _break_broad(label):
    return _set("broad_def", [label], 1), {BASIS: _basis_set("broad_def_factor", _FACTOR)}


def _break_waiver(label):
    return (lambda t: t), {INC: _inc_set("M", 10, {"cancer": 0.9, "cerebral": 0.2})}


def _basis_set(param, value):
    """An edit of *basis_table.csv* that writes ``value`` as ``param``'s."""
    def edit(table):
        return table.assign(value=table["value"].where(table["param"] != param, value))
    return edit


def _inc_set(sex, age, rates):
    """An edit of *incidence_table.csv* that writes each of ``rates``, ``{cause: rate}``, at
    ``sex`` and the pivot ``age``."""
    def edit(table):
        rate = table["rate"]
        for cause, value in rates.items():
            hit = ((table["cause"] == cause) & (table["sex"] == sex)
                   & (table["age"] == age))
            assert hit.sum() == 1, (cause, sex, age)
            rate = rate.where(~hit, value)
        return table.assign(rate=rate)
    return edit


def _insured_said(p):
    y = p.issue_age_man()
    r = p.mort_rate_at_age(y, p.sex_code()) * p.mort_be_factor()
    return (f"mort_be_factor, {p.mort_be_factor()!r}, carries the insured's annual "
            f"mortality past 1 at 만나이 {y}, {r!r}")


def _payer_said(p):
    g = 1.0 + p.data.payer_disab_ratio()
    r = p.mort_rate_at_age(p.payer_age(), p.payer_sex_code()) * g
    return (f"1 + payer_disab_ratio, {g!r}, carries the 계약자's annual waiver rate past 1 at "
            f"age {p.payer_age()}, {r!r}")


def _broad_said(p):
    y = p.issue_age_man()
    return (f"broad_def_factor carries the cerebral incidence past 1 at 만나이 {y}, "
            f"{p.inc_rate_by_age(y, _cause(p, 'cerebral'))!r}")


def _waiver_said(p):
    return (f"the child's annual waiver rate passes 1 at 만나이 10, "
            f"{p.waiver_rate_child_by_age(10)!r}")


# proj_len()'s refusals in the order it makes them, each as (case, the References that break
# it, the edits that break it, the point it is asked of, the message after the point's label,
# or a callable that gives it from the point).  A pair of consecutive refusals broken
# together must give the first's message, so that the order the docstring states is the
# order the frame keeps (§6.4's review: proj_len()'s order of refusals held by no test).  The
# References each refusal reads are disjoint from its neighbour's.  Each refusal that needs a
# table's edit takes the label it is asked of, so that a pair breaks both on the first's
# point: the anchor's twin, which reads every bound and rate but the broad definitions, set
# on it, and the past frame's, the 30세만기 point at its terminal 계약해당일 moved a month on.
_PAST = _label(_committed(), "derived", 9, 359)
ORDER = [
    ("issue_age_min not whole", {"issue_age_min": 0.5}, None, 1,
     "issue_age_min must be a whole number of years, 0 or more, not 0.5"),
    ("issue_age_max not whole", {"issue_age_max": 29.5}, None, 1,
     "issue_age_max must be a whole number of years, not 29.5"),
    ("term_age_max not whole", {"term_age_max": 109.5}, None, 1,
     "term_age_max must be a whole number of years, not 109.5"),
    ("birth_month_max not whole", {"birth_month_max": 5.5}, None, 1,
     "birth_month_max must be a whole number of months, not 5.5"),
    ("payer_age_min not whole", {"payer_age_min": 19.5}, None, 1,
     "payer_age_min must be a whole number of years, not 19.5"),
    ("payer_age_max not whole", {"payer_age_max": 47.5}, None, 1,
     "payer_age_max must be a whole number of years, not 47.5"),
    ("term_age_max past 120", {"term_age_max": 121}, None, 1,
     "term_age_max must be at most 120, the age mort_rate_at_age clamps to, not 121"),
    ("ref_age past 120", {"ref_age": 121}, None, 1,
     "ref_age must be a whole number of years from 0 to 120, not 121.0"),
    ("ref_sex not 0 or 1", {"ref_sex": 2}, None, 1,
     "ref_sex must be 0, for M, or 1, for F, not 2.0"),
    ("surr_chg_max_coef not whole", {"surr_chg_max_coef": 19.5}, None, 1,
     "surr_chg_max_coef must be a whole number, 0 or more, not 19.5"),
    ("surr_chg_max_years not whole", {"surr_chg_max_years": 6.5}, None, 1,
     "surr_chg_max_years must be a whole number of years, 0 or more, not 6.5"),
    ("liability_cycle_mths 0", {"liability_cycle_mths": 0}, None, 1,
     "liability_cycle_mths must be a whole number of months, 1 or more, not 0.0"),
    ("roll_fwd_tol not finite", {"roll_fwd_tol": math.nan}, None, 1,
     "roll_fwd_tol must be a finite number, not nan"),
    ("val_tol not finite", {"val_tol": math.inf}, None, 1,
     "val_tol must be a finite number, not inf"),
    *[(f"{ref} below 0", {ref: -1.0}, None, 1, _from_0(ref, -1.0))
      for ref in ("surr_chg_prem_rate", "surr_chg_sa_rate", "surr_chg_cap_months",
                  "acq_cost_ratio")],
    ("comm_init_share past 1", {"comm_init_share": 1.5}, None, 1,
     _share("comm_init_share", 1.5)),
    ("comm_renewal_rate below 0", {"comm_renewal_rate": -1.0}, None, 1,
     _from_0("comm_renewal_rate", -1.0)),
    ("inflation_rate below -1", {"inflation_rate": -1.5}, None, 1, _inflation_said(-1.5)),
    ("the issue age below its bound", {"issue_age_min": 1}, None, 1,
     "the issue age, 0, is outside issue_age_min to issue_age_max, 1 to 30"),
    ("the term above its bound", {"term_age_max": 90}, None, 1,
     "the term age, 100, is above term_age_max, 90: a frame would outrun the contract's "
     "longest cover"),
    ("the birth month past its bound", {"birth_month_max": 4}, None, 1,
     "the birth month, 5, is past birth_month_max, 4, the pre-birth period's cap"),
    ("the 계약자 above their bound", {"payer_age_max": 32}, None, 1,
     "the 계약자's age, 33, is outside payer_age_min to payer_age_max, 20 to 32, where the "
     "계약자's waiver is attached"),
    ("a mortality table short of 120", {},
     lambda label: ((lambda t: t), {MORT: lambda m: m[m["age"] <= 110]}), 1,
     "mort_table.csv holds ages 0 to 110, where the model reads every age from 0 to 120"),
    ("a point past its frame", {},
     lambda label: (_set("duration_mth", [label], 361), {}), _PAST,
     "duration_mth 361 is past the end of the frame, whose last row, the terminal "
     "계약해당일, is policy month 360"),
    ("the insured's mortality past 1", {}, _break_insured, 1, _insured_said),
    ("the 계약자's waiver rate past 1", {}, _break_payer, 1, _payer_said),
    ("the broad definitions' incidence past 1", {}, _break_broad, 1, _broad_said),
    ("the child's waiver rate past 1", {}, _break_waiver, 1, _waiver_said),
    ("no mortality at the 기준연령", {},
     lambda label: ((lambda t: t), {MORT: _mort_set("M", 40, 0.0)}), 1,
     "mort_table.csv holds a rate of 0 at ref_age, 40, and ref_sex, M, the notional "
     "보험가입금액's divisor"),
]


def _mort_set(sex, age, rate):
    """An edit of *mort_table.csv* that writes ``rate`` at ``sex`` and ``age``."""
    def edit(table):
        hit = (table["sex"] == sex) & (table["age"] == age)
        assert hit.sum() == 1, (sex, age)
        return table.assign(mort_rate=table["mort_rate"].where(~hit, rate))
    return edit


# The pairs of consecutive refusals, each broken on the first's point, or on the second's
# where the first is asked of the anchor and the second of another.
ORDER_PAIRS = list(zip(ORDER, ORDER[1:]))
assert all(not set(a[1]) & set(b[1]) for a, b in ORDER_PAIRS)


def _order_model(tmp_path, entries, label):
    """Child_KR_SEC read with every entry of ``entries`` broken on ``label``: their table
    edits and input edits composed, in order, and their References set."""
    edits, inputs = [], {}
    for _, refs, breaks, _, _ in entries:
        if breaks is None:
            continue
        edit, files = breaks(label)
        edits.append(edit)
        for name, each in files.items():
            before = inputs.get(name)
            inputs[name] = each if before is None else (
                lambda m, a=before, b=each: b(a(m)))
    model = _read_edited(tmp_path, _then(*edits), inputs)
    for _, refs, _, _, _ in entries:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
    return model


def _said(message, p):
    return message(p) if callable(message) else message


@pytest.mark.parametrize("case", ORDER, ids=[c[0] for c in ORDER])
def test_each_refusal_of_the_frame_is_made_alone(tmp_path, case):
    """Each of :data:`ORDER`'s refusals, broken alone, gives its own message, whole, on its
    point: the order test below asserts each pair's first message, so each must be shown to
    be that refusal's own."""
    _, refs, breaks, point, message = case
    model = _order_model(tmp_path, [case], point)
    try:
        p = _point(model, point)
        _refused_exactly(p.result_cf, f"point_id {point}: {_said(message, p)}")
        del p
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("first, second", ORDER_PAIRS,
                         ids=[f"{a[0]} before {b[0]}" for a, b in ORDER_PAIRS])
def test_proj_len_refuses_in_the_order_it_states(tmp_path, first, second):
    """``proj_len()``'s refusals come in the order its docstring states, each pair of
    consecutive ones broken together giving the first's message, whole (§6.4's review).

    A refusal moved later would let the one after it speak first: so each pair of
    :data:`ORDER`'s neighbours is broken at once, on a point that reads both, and its message
    is the first's.  The References are set, and the tables edited, on a model read for the
    test (:func:`_order_model`).
    """
    label = first[3] if first[3] != 1 else second[3]
    model = _order_model(tmp_path, [first, second], label)
    try:
        p = _point(model, label)
        _refused_exactly(p.result_cf, f"point_id {label}: {_said(first[4], p)}")
        del p
    finally:
        _release_all(model)
        model.close()


def _largest(ok, start):
    """The largest float ``x`` with ``ok(x)``, ``ok`` holding up to an edge and failing past
    it, found float by float from ``start``, a guess within a few floats of the edge."""
    x, steps = start, 0
    while not ok(x):
        x, steps = math.nextafter(x, -math.inf), steps + 1
    while ok(math.nextafter(x, math.inf)):
        x, steps = math.nextafter(x, math.inf), steps + 1
    assert steps < 1000, (start, x)
    return x


def _held(x, ok):
    """``x``, or the nearest float to it on the side ``ok`` keeps, that a table holds as
    itself (:func:`_read_back`): the edge a test can write."""
    while _read_back(x) != x:
        x = math.nextafter(x, -math.inf if ok(x) else math.inf)
    return x


def _read_back(x):
    """``x`` as ``Data`` reads it back from a table ``kr_sec_support.temp_inputs`` writes:
    the house writer's text for it (``_float_texts``), read by pandas' default parser,
    which ``Child_KR_S`` reads its tables with.  pandas 3.0's parser cannot produce every
    double, and the writer gives the nearest it can where it cannot; 3.1's reads each one
    exactly, and then this is ``x``.  No test asserts which: each edge is written as the
    table holds it, whatever the parser."""
    text = _float_texts([x])[0]
    return float(pd.read_csv(io.StringIO(f"x\n{text}\n"))["x"].iloc[0])


def _rate_edges():
    """Each rate bound's edge and the float past it, from the shipped model's own values, as
    ``{bound: (the label, the edit at a value, the edge, the float past it)}``.

    The insured's mortality times ``mort_be_factor`` on the 110세만기 point, female, whose
    cover reads 만나이 0 to 109; the 계약자's times ``1 + payer_disab_ratio`` on the anchor,
    its 계약자 male, 33 to 52 over the 20년납; the broad definitions' factor on the point
    issued at 30, 만나이 30 to 100, both causes; and the child's waiver on the point issued
    at 5, its window 만나이 5 to 24, through the cancer incidence at the male pivot 10.  Each
    edge is the largest value at which every product the point reads is at most 1, in its
    cell's own arithmetic, and the float past it the next a table holds.
    """
    model = mx.read_model(model_path(SEC), name=_name("edges"))
    try:
        found = {}
        p = _point(model, 6)
        q = max(p.mort_rate_at_age(y, p.sex_code()) for y in range(0, 110))
        edge = _largest(lambda f: q * f <= 1.0, 1.0 / q)
        found["insured"] = (6, lambda f: (_set("mort_be_factor", [6], f), {}), edge)
        p = _point(model, 1)
        q = max(p.mort_rate_at_age(a, p.payer_sex_code()) for a in range(33, 53))
        g = _largest(lambda g: q * g <= 1.0, 1.0 / q)
        found["payer"] = (1, lambda r: ((lambda t: t),
                                        {BASIS: _basis_set("payer_disab_ratio", r)}),
                          g - 1.0)
        p = _point(model, 8)
        m = max(p.inc_rate_at(min(y, 100), c) for y in range(30, 101)
                for c in ("cerebral", "cardiac"))
        edge = _largest(lambda f: m * f <= 1.0, 1.0 / m)
        found["broad"] = (8, lambda f: ((lambda t: t),
                                        {BASIS: _basis_set("broad_def_factor", f)}), edge)
        p = _point(model, 2)
        share = p.data.waiver_disab_share()
        rest = {c: p.inc_rate_at(10, c) for c in ("cerebral", "cardiac", "disability",
                                                  "disease_disab")}

        def total(c):
            return (c + rest["cerebral"] + rest["cardiac"]
                    + share * (rest["disability"] + rest["disease_disab"]))
        guess = 1.0 - (rest["cerebral"] + rest["cardiac"]
                       + share * (rest["disability"] + rest["disease_disab"]))
        edge = _largest(lambda c: total(c) <= 1.0, guess)
        found["waiver"] = (2, lambda c: ((lambda t: t),
                                         {INC: _inc_set("M", 10, {"cancer": c})}), edge)
        return found
    finally:
        _release_all(model)
        model.close()


RATE_BOUNDS = ("insured", "payer", "broad", "waiver")


@pytest.mark.parametrize("bound", RATE_BOUNDS)
def test_a_rate_a_factor_carries_past_1_is_refused_one_float_past_its_edge(tmp_path,
                                                                           bound):
    """Each rate a factor or a sum would carry past 1 at an age the point's cover reads is
    refused by ``proj_len()``, naming the point, the factor and the age, one float past its
    edge, and accepted at it (§6.7; JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).

    ``Child_KR_S`` caps none of them: past 1, its monthly rate ``1 - (1 - r)^(1/12)`` is
    complex, a negative number to a fractional power, and the projection runs on with a
    complex count.  The insured's mortality times ``mort_be_factor``, the 계약자's times
    ``1 + payer_disab_ratio``, each cerebral and cardiac incidence times
    ``broad_def_factor`` on the broad definitions, and the child's waiver rate, the sum of
    three incidences and a share of two, are each held at or below 1 at every age the
    point's cover reads, each product as its cell forms it, float for float
    (:func:`_rate_edges`).  At the edge the point projects, every number of its frame finite
    and every check True; one float past it, written so that the table holds it, the point
    is refused, the message whole, at the oldest age of its window, or at 만나이 10, the
    child's waiver's pivot.  The factor's edge is the largest the point accepts, so the
    float past it is the first it refuses.
    """
    label, edit_at, edge = _rate_edges()[bound]

    def ok_at(value):
        return value <= edge
    at = _held(edge, ok_at)
    past = _held(math.nextafter(edge, math.inf), ok_at)
    assert at <= edge < past
    for value, refused in ((at, False), (past, True)):
        edit, inputs = edit_at(value)
        model = _read_edited(tmp_path / ("past" if refused else "at"), edit, inputs)
        try:
            p = _point(model, label)
            if refused:
                with pytest.raises(Exception) as excinfo:
                    p.proj_len()
                said = _raised(excinfo.value)
                assert said.startswith(f"ValueError: point_id {label}: "), said
                assert "past 1" in said or "passes 1" in said, said
            else:
                df = p.result_cf()
                assert np.isfinite(df.to_numpy(dtype=float)).all(), (bound, label)
                failed = [c for c in CHECK_CELLS if p.cells[c]() is not True]
                assert not failed, (bound, failed)
            del p
        finally:
            _release_all(model)
            model.close()


@pytest.mark.parametrize("bound", RATE_BOUNDS)
def test_a_rate_past_1_is_refused_naming_its_age_and_its_value(tmp_path, bound):
    """Each rate bound's message, whole, at a factor of a million, or the child's waiver
    carried past 1 at the male pivot 10: the youngest age of the window for a factor, and
    the pivot for the waiver, the value the cell forms printed as ``repr`` prints it."""
    breaks = {"insured": _break_insured, "payer": _break_payer, "broad": _break_broad,
              "waiver": _break_waiver}[bound]
    said = {"insured": _insured_said, "payer": _payer_said, "broad": _broad_said,
            "waiver": _waiver_said}[bound]
    label = 2 if bound == "waiver" else 1
    edit, inputs = breaks(label)
    model = _read_edited(tmp_path, edit, inputs)
    try:
        p = _point(model, label)
        _refused_exactly(p.result_cf, f"point_id {label}: {said(p)}")
        del p
    finally:
        _release_all(model)
        model.close()


# The insured's rate bound reads every 만나이 the cover reads, the last
# issue_age_man() + (end_mth() - 1 - birth_month()) // 12, the terminal 계약해당일's: on a
# 태아 point born in policy month 1 each year of age starts a month after an anniversary,
# so that the month after the frame is a 만나이 older than the terminal row, an age no
# frame reads (M8's review, finding 6).  The committed twin of S point 1, the 100세만기
# 태아 point, male, born in policy month 1 instead of its sixth, its cover reading 만나이 0
# to 99, as the splice grid's variant 18 is.  The rate tests above read no point born in
# month 1.
BORN_FIRST = 1


def test_the_insured_s_rate_bound_ends_at_the_last_age_its_cover_reads(tmp_path):
    """``proj_len()`` holds the insured's mortality times ``mort_be_factor`` at or below 1
    at every 만나이 the cover reads and at no older one, where a birth in policy month 1
    moves the month after the frame a 만나이 on (§6.7; M8's review, finding 6).

    On the twin of S point 1 born in policy month 1 (:data:`BORN_FIRST`), whose cover reads
    만나이 0 to 99, at the largest factor that holds every rate of those ages at or below 1,
    in the cell's own arithmetic, written as the table holds it: there the rate at 만나이 100,
    the month after the frame's, is past 1, and the point projects, every number of its
    frame finite and every check True, so that a bound reading the month after the frame,
    a 만나이 older, refuses it; and one float past the edge it is refused at 만나이 99, the
    message whole.
    """
    born = _set("birth_month", [BORN_FIRST], 1)
    model = _read_edited(tmp_path / "shipped", born)
    try:
        p = _point(model, BORN_FIRST)
        last = p.issue_age_man() + (p.end_mth() - 1 - p.birth_month()) // 12
        assert (p.foetal(), p.birth_month(), p.end_mth(), last) == (True, 1, 1201, 99)
        rates = [p.mort_rate_at_age(y, p.sex_code()) for y in range(0, last + 1)]
        after = p.mort_rate_at_age(last + 1, p.sex_code())
        edge = _largest(lambda f: max(rates) * f <= 1.0, 1.0 / max(rates))
        at = _held(edge, lambda v: v <= edge)
        past = _held(math.nextafter(edge, math.inf), lambda v: v <= edge)
        assert at <= edge < past and after * at > 1.0, (at, edge, past, after)
        first = min(y for y, r in enumerate(rates) if r * past > 1.0)
        assert first == last, (first, last)
        del p
    finally:
        _release_all(model)
        model.close()
    for value, refused in ((at, False), (past, True)):
        model = _read_edited(tmp_path / ("past" if refused else "at"),
                             _then(born, _set("mort_be_factor", [BORN_FIRST], value)))
        try:
            p = _point(model, BORN_FIRST)
            if refused:
                _refused_exactly(p.result_cf, (
                    f"point_id {BORN_FIRST}: mort_be_factor, {value!r}, carries the "
                    f"insured's annual mortality past 1 at 만나이 {last}, "
                    f"{rates[last] * value!r}"))
            else:
                assert p.proj_len() == 1201, p.proj_len()
                df = p.result_cf()
                assert np.isfinite(df.to_numpy(dtype=float)).all()
                failed = [c for c in CHECK_CELLS if p.cells[c]() is not True]
                assert not failed, failed
            del p
        finally:
            _release_all(model)
            model.close()


# The child's waiver held at each end of its window, on an ordinary point and on a 태아
# point, each by an incidence table whose waiver rate passes 1 at one 만나이 alone, as
# (case, the point, the 만나이, refused): the male point issued at 5, 20년납, whose window
# runs to its last paying 만나이, 24, and not to 25; and the male 태아 anchor, whose window
# opens at the P코드 carve-out's end, 만나이 1, and not at the birth, 만나이 0, which the
# carve-out keeps (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step* and *Decided at the
# review of M11*).  The rate tests above break it at the male pivot 10, inside every window.
WAIVER_WINDOW = [
    ("the ordinary point's last paying 만나이", 2, 24, True),
    ("the 만나이 after the ordinary point's 납입완료", 2, 25, False),
    ("the 태아 point's 만나이 inside the carve-out", 1, 0, False),
    ("the 태아 point's first 만나이 after the carve-out", 1, 1, True),
]


def _inc_pivots(sex, age, rates):
    """An edit of *incidence_table.csv* that writes each of ``rates``, ``{cause: rate}``, at
    ``sex`` and ``age``, adding the pivot where the cause has none there."""
    def edit(table):
        for cause, value in rates.items():
            mine = (table["cause"] == cause) & (table["sex"] == sex)
            hit = mine & (table["age"] == age)
            if hit.any():
                assert hit.sum() == 1, (cause, sex, age)
                table = table.assign(rate=table["rate"].where(~hit, value))
            else:
                row = table[mine].iloc[[0]].assign(age=age, rate=value)
                table = pd.concat([table, row], ignore_index=True)
        return table
    return edit


@pytest.mark.parametrize("case, label, age, refused", WAIVER_WINDOW,
                         ids=[c[0] for c in WAIVER_WINDOW])
def test_the_child_s_waiver_rate_past_1_is_refused_in_its_window_alone(tmp_path, case,
                                                                       label, age,
                                                                       refused):
    """The child's waiver rate is held at or below 1 at both ends of its window and no
    further: from the birth on an ordinary point, or from the P코드 carve-out's end,
    ``birth_month + 12``, on a 태아 point, to the last 만나이 of the 납입기간 (§6.7; KRLIB-SEC-
    PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    Each case writes the male cancer and cerebral incidences at one 만나이, 0.9 and 0.2,
    adding the pivots where the table has none, so that the waiver rate passes 1 there and
    at no other age from 0 to 100, which the test asserts first.  At the last paying 만나이
    of the point issued at 5, 24, and at the 태아 anchor's first 만나이 after the carve-out,
    1, the point is refused, naming the age and the rate, the message whole; at the 만나이
    after 납입완료, 25, which no premium month reads, and at the 태아 anchor's 만나이 0,
    inside the carve-out, which the waiver does not read, the point projects, every number
    finite and every check True.  So a window closed a year early or opened at the birth
    fails one case, and one held a year past its end or read inside the carve-out another.
    """
    model = _read_edited(tmp_path, lambda t: t,
                         {INC: _inc_pivots("M", age, {"cancer": 0.9, "cerebral": 0.2})})
    try:
        p = _point(model, label)
        passing = [y for y in range(0, 101) if p.waiver_rate_child_by_age(y) > 1.0]
        assert passing == [age], (case, passing)
        if refused:
            r = p.waiver_rate_child_by_age(age)
            _refused_exactly(p.result_cf, f"point_id {label}: the child's annual waiver "
                                          f"rate passes 1 at 만나이 {age}, {r!r}")
        else:
            assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), case
            failed = [c for c in CHECK_CELLS if p.cells[c]() is not True]
            assert not failed, (case, failed)
        del p
    finally:
        _release_all(model)
        model.close()


def test_no_mortality_at_the_reference_age_is_refused_on_new_business_alone(tmp_path):
    """A mortality rate of 0 at ``ref_age`` and ``ref_sex``, the notional 보험가입금액's
    divisor, is refused on every point issued at or after the valuation date, whose cap the
    model computes, and on no point in force, which carries its cap; the least positive
    rate is accepted.

    ``Child_KR_S`` divided by it: at 0 its notional 보험가입금액 is infinite, and its cap
    the 13-month limb whatever the formula's, or NaN where the risk premium is 0 too.  The
    committed table's points not yet in force are the ten twins and the two future rows.
    """
    table = _committed()
    model = _read_edited(tmp_path / "zero", lambda t: t, {MORT: _mort_set("M", 40, 0.0)})
    try:
        for label in table.index:
            p = _point(model, label)
            if table.at[label, "duration_mth"] <= 0:
                _refused_exactly(p.result_cf,
                                 f"point_id {label}: mort_table.csv holds a rate of 0 at "
                                 f"ref_age, 40, and ref_sex, M, the notional 보험가입금액's "
                                 f"divisor")
            else:
                assert p.proj_len() > 0, label
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()
    least = math.nextafter(0.0, 1.0)
    assert _read_back(least) == least
    model = _read_edited(tmp_path / "least", lambda t: t, {MORT: _mort_set("M", 40, least)})
    try:
        p = _point(model, 9)
        assert p.mort_rate_at_age(40, 0) == p.ref_mort_rate() == least
        assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all()
        assert all(p.cells[c]() is True for c in CHECK_CELLS)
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
# the 기준연령 and the three whole numbers of the surrender charge and the liability block;
# the two tolerances not finite, at infinity passing every check and at NaN or minus
# infinity failing each; and every other Reference the projection reads but the expenses
# and the inflation, not finite, on every point, the cap's three on the points in force,
# which never read them, among them.  Data's horizon not finite is Data's, in its own test.
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
_NONFINITE_MESSAGES = {
    "issue_age_min": "issue_age_min must be a whole number of years, 0 or more, not {}",
    **{ref: f"{ref} must be a whole number of years, not {{}}"
       for ref in ("issue_age_max", "term_age_max", "payer_age_min", "payer_age_max")},
    "birth_month_max": "birth_month_max must be a whole number of months, not {}",
    "ref_age": "ref_age must be a whole number of years from 0 to 120, not {}",
    "surr_chg_max_coef": "surr_chg_max_coef must be a whole number, 0 or more, not {}",
    "surr_chg_max_years": "surr_chg_max_years must be a whole number of years, 0 or more, "
                          "not {}",
    "liability_cycle_mths": "liability_cycle_mths must be a whole number of months, 1 or "
                            "more, not {}",
    **{ref: f"{ref} must be a finite number, not {{}}" for ref in ("roll_fwd_tol",
                                                                   "val_tol")},
    **{ref: f"{ref} must be a finite number, 0 or more, not {{}}"
       for ref in ("surr_chg_prem_rate", "surr_chg_sa_rate", "surr_chg_cap_months",
                   "acq_cost_ratio", "comm_renewal_rate")},
    "comm_init_share": "comm_init_share must be a number from 0 to 1, not {}",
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
CHECK_CELLS = ("check_pols_roll_fwd", "check_waiver_split", "check_exit_total",
               "check_cover_at_birth", "check_once_only", "check_neonatal_term",
               "check_cv_floor", "check_av_bounds", "check_surr_chg_cap",
               "check_acq_cost_cap", "check_refund_grid", "check_net_cf")


def _extract():
    """The committed table relabelled as an extract is, :data:`EXTRACT_LABELS`."""
    return _relabel(_committed())[0]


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
    (:data:`NONFINITE_DOMAINS`), whether the point reads the Reference or not: the points in
    force the cap's three, the points without the 계약자's waiver its bounds.  Under each
    tolerance each of the twelve checks of every point is refused with the same message,
    each reading ``proj_len()`` first, so that no check answers on a point whose reports are
    refused.  By default each Reference at NaN and at infinity (:data:`NONFINITE_CORE`),
    and every value with the full grid.
    """
    table = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("nonfinite"))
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
# the infinities of the three expenses, and NaN and infinity of the inflation, whose minus
# infinity its bound refuses (DOMAINS) (JPLIB-SEC-PLAN.md §4).  Each fails
# check_net_cf on every committed point it reaches: a NaN or an infinity times a count, a
# premium or a factor, or an infinity less itself, is NaN in the statement's residual, and
# the expenses are read on every point in cover.  Each leaves the one-row frame, the
# 30세만기 point at its terminal 계약해당일, as it is: no flow is read outside cover, the
# terminal 계약해당일 among it.  The inflation leaves the 30세만기 point at 359 as it is
# too: its one month of cover is t = 0, where the factor is (1 + r)^0, 1 whatever r, NaN and
# the infinities among them.  No cap, floor or switch reads any of them as another value.
# And the three rates of the published grid no cell reads, decl_rate, min_guar_rate and
# avg_decl_rate, change no number on any point.  The default run asks each Reference at NaN
# on the 30세만기 point in its last month and the one-row frame, and the full grid every
# value on the core's points and the one-row frame (KR6).
_HELD = ("expense_maint_pp", "expense_maint_prem_rate", "expense_claim_pp",
         "inflation_rate")
_UNREAD = ("decl_rate", "min_guar_rate", "avg_decl_rate")
ONE_ROW = ("the one-row frame",)
LAST_MONTH = ("the one-row frame", "the 30세만기 point at 359")
HELD_NONFINITE = [(f"{ref} at {name}", ref, value,
                   LAST_MONTH if ref == "inflation_rate" else ONE_ROW)
                  for ref in _HELD for name, value in _VALUES
                  if not (ref == "inflation_rate" and value == -math.inf)]
HELD_NONFINITE += [(f"{ref} at {name}", ref, value, ("every point",))
                   for ref in _UNREAD for name, value in _VALUES]


def _one_row_edit(table):
    """The committed table with a row of its own beside it: the 30세만기 point at 359 moved
    to its terminal 계약해당일, 360, a frame of one row, under the next label."""
    row = table.loc[[_label(table, "derived", 9, 359)]]
    row = row.assign(duration_mth=360, policy_id="CH-ONE-ROW", source_mth=360)
    row.index = pd.Index([table.index.max() + 1], name="point_id")
    return pd.concat([table, row])


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*c, id=c[0]) for c in HELD_NONFINITE if c[0].endswith(" NaN")]
    + [pytest.param(*c, id=f"{c[0]}, full", marks=FULL_ONLY) for c in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        tmp_path, case, ref, value, unchanged, request):
    """Each value of a Reference that no point refuses fails a check, or changes no number,
    on each point the test reads: by default the 30세만기 point at 359, the anchor issued 13
    months on and a one-row frame, and on the full grid the core's four points and the
    one-row frame (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's
    pool*, asks every committed point; the narrowing is recorded, as Cancer's was, every
    committed point costing the full grid some three quarters of an hour more).

    A Reference is held alike on every point: where any point refuses a value every point
    refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses must show where it
    reaches a number.  On a model read for the case, with a row beside the committed ones,
    the 30세만기 point at its terminal 계약해당일, a frame of one row, the value is set; on
    each point ``check_net_cf`` is the bool False, or else every check is True and
    ``result_cf``, ``result_pols`` and ``result_val`` are the unchanged model's, bit for bit,
    on the points the case names and no other: the one-row frame for the expenses, and with
    it for the inflation the 30세만기 point at 359, whose one month of cover is ``t = 0``,
    where the factor is 1 whatever the rate, and every point for the three rates no cell
    reads.  So a value read silently as a number on a point, a check made vacuous, or a
    refusal of it on some points alone fails here, on the points read.  By default each
    Reference at NaN on :data:`KEYED_POINTS` and the one-row frame, and on the full grid
    every value on :data:`CORE_POINTS` and the one-row frame; each point is released once
    read.
    """
    full = request.node.callspec.id.endswith(", full")
    table = _one_row_edit(_committed())
    folder = _sec_inputs(tmp_path, table)
    one_row = table.index.max()
    points = sorted({*CORE_POINTS, one_row} if full else {*KEYED_POINTS, one_row})
    model = mx.read_model(folder, name=_name("held"))
    plain = mx.read_model(folder, name=_name("held_plain"))
    try:
        setattr(model.Projection, ref, value)
        left = []
        for label in points:
            p = _point(model, label)
            if p.check_net_cf() is False:
                pass
            else:
                assert all(p.cells[c]() is True for c in CHECK_CELLS), (case, label)
                q = _point(plain, label)
                for report in ("result_cf", "result_pols", "result_val"):
                    assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                            atol=0) == [], (case, label, report)
                del q
                _release(plain, _key(plain, label))
                left.append(label)
            del p
            _release(model, _key(model, label))
        want = {ONE_ROW: [one_row], LAST_MONTH: [_label(table, "derived", 9, 359), one_row]
                }.get(unchanged, points)
        assert left == [label for label in points if label in want], (case, left)
    finally:
        for each in (model, plain):
            _release_all(each)
            each.close()


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the anchor's twin, which reads every table.  The lines are the shipped files':
# mort_table.csv holds M at ages 0 to 120 on lines 2 to 122, then F on lines 123 to 243, so
# age a of M is on line a + 2 and of F on line a + 123; incidence_table.csv holds each
# cause's fourteen pivots, ages 0, 1, 5, 10, 15, 20, 30 and on to 100, M's then F's, in the
# order disability, disease_disab, cancer, minor_cancer, cerebral, cardiac, fracture, burn,
# hosp_acc, hosp_dis and liability, from line 2, so cancer M's pivots are on lines 58 to 71
# and its pivot 10 on line 61; basis_table.csv its thirteen parameters on lines 2 to 14,
# hosp_cap_factor on 8, void_rate_ann on 12 and broad_def_factor on 13; neonatal_table.csv
# its nine limbs on lines 2 to 10, the five of the block first; lapse_table.csv loglinear,
# disclosed and flat on lines 2 to 4; and av_table.csv the build's twelve keys, 0 to 100
# years, on lines 2 to 14, and the taper's five, 0 to 1, on lines 15 to 19.


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~where(table), value)})
    return edit


def _line(n):
    """The row on line ``n`` of a file, the header line 1."""
    return lambda t: t.index == n - 2


def _sex_age(sex, age):
    """The row of ``sex`` at ``age``."""
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _dropped(where):
    """An edit that drops the rows ``where`` picks."""
    return lambda t: t[~where(t)].reset_index(drop=True)


MORT_AGES = (f"{MORT}: the ages of each sex must run from 0 to 120, the table's first and "
             f"last, one row an age, none below 0; ")
CAUSES_SAID = ("disability, disease_disab, cancer, minor_cancer, cerebral, cardiac, "
               "fracture, burn, liability, hosp_acc, hosp_dis")
SHARES_SAID = ("disab_severity, disease_disab_severity, surgery_rate_cancer, "
               "surgery_rate_cerebral, surgery_rate_cardiac, hosp_cap_factor, "
               "waiver_disab_share, leak_share, void_rate_ann, net_prem_ratio")
FACTORS_SAID = "liability_severity, payer_disab_ratio, broad_def_factor"
INC_RATE = (f"{INC}: rate must be a finite number above 0, the logarithm's domain; it is "
            f"not on line ")

UNREADABLE = [
    # The mortality table.
    ("no mortality rate column", MORT, lambda t: t.drop(columns="mort_rate"),
     "mort_age_first", f"{MORT} has no mort_rate column"),
    ("a mortality age not whole", MORT, _written("age", 40.5, _sex_age("M", 40)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [42]"),
    ("a mortality age of 2**53", MORT, _written("age", 2.0 ** 53, _sex_age("M", 40)),
     "mort_age_first", f"{MORT}: age must be below 2**53 in size; it is not on line [42]"),
    ("a mortality sex code", MORT, _written("sex", "X", _sex_age("F", 40)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [163]"),
    ("a mortality age twice", MORT, _written("age", 40, _sex_age("M", 41)),
     "mort_age_first",
     MORT_AGES + "sex M, age 40 repeats on lines [42, 43]; no line holds sex M, age 41"),
    # A rate the table lacks raises an unnamed KeyError in Child_KR_S where a frame reads it.
    ("a mortality age missing", MORT, _dropped(_sex_age("F", 50)), "mort_age_first",
     MORT_AGES + "no line holds sex F, age 50"),
    ("a negative mortality age", MORT, _written("age", -1, _sex_age("M", 0)),
     "mort_age_first",
     MORT_AGES + "age -1, below 0, is on lines [2]; no line holds sex M, age 0"),
    # A rate past 1 gives Child_KR_S a complex monthly rate.
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _sex_age("M", 40)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [42]"),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _sex_age("M", 5)), "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [7]"),
    ("a blank mortality rate", MORT, _written("mort_rate", NAN, _sex_age("F", 70)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [193]"),
    # The incidence table.
    ("no incidence rate column", INC, lambda t: t.drop(columns="rate"), "incidence_rates",
     f"{INC} has no rate column"),
    ("an unknown cause", INC, _written("cause", "liver", _line(2)), "incidence_rates",
     f"{INC}: cause must be one of {CAUSES_SAID}; it is not on line [2]"),
    ("an incidence sex code", INC, _written("sex", "X", _line(16)), "incidence_rates",
     f"{INC}: sex must be M or F; it is not on line [16]"),
    ("an incidence age not whole", INC, _written("age", 10.5, _line(61)),
     "incidence_rates",
     f"{INC}: age must be a whole number, 0 or more; it is not on line [61]"),
    ("a negative incidence age", INC, _written("age", -1, _line(58)), "incidence_rates",
     f"{INC}: age must be a whole number, 0 or more; it is not on line [58]"),
    ("an incidence age of 2**53", INC, _written("age", 2.0 ** 53, _line(61)),
     "incidence_rates",
     f"{INC}: age must be below 2**53 in size; it is not on line [61]"),
    # A pivot twice would hang the rate read on the sort's order.
    ("an incidence pivot twice", INC, _written("age", 1, _line(60)), "incidence_rates",
     f"{INC}: each cause, sex and age must have one row; cause cancer sex M age 1 is on "
     f"line [59, 60]"),
    # A cause without a sex read an empty list's first pivot in Child_KR_S.
    ("a cause without a sex", INC,
     _dropped(lambda t: (t["cause"] == "burn") & (t["sex"] == "F")), "incidence_rates",
     f"{INC}: each cause must hold both sexes, at least one age each; no line holds "
     f"['burn F']"),
    # A rate of 0 met math.log unnamed in Child_KR_S.
    ("an incidence rate of 0", INC, _written("rate", 0.0, _line(61)), "incidence_rates",
     INC_RATE + "[61]"),
    ("an infinite incidence rate", INC, _written("rate", float("inf"), _line(268)),
     "incidence_rates", INC_RATE + "[268]"),
    ("a blank incidence rate", INC, _written("rate", NAN, _line(100)), "incidence_rates",
     INC_RATE + "[100]"),
    ("a probability one float past 1", INC,
     _written("rate", math.nextafter(1.0, 2.0), _line(141)), "incidence_rates",
     f"{INC}: rate must be at most 1 on a cause that is a probability, every cause but "
     f"hosp_acc and hosp_dis; it is not on line [141]"),
    # The basis.
    ("no basis value column", BASIS, lambda t: t.drop(columns="value"), "basis_params",
     f"{BASIS} has no value column"),
    ("an unknown parameter", BASIS, _written("param", "liver_rate", _line(2)),
     "basis_params",
     f"{BASIS}: param must be one of {SHARES_SAID}, {FACTORS_SAID}; it is not on line [2]"),
    ("a parameter twice", BASIS, _written("param", "disab_severity", _line(3)),
     "basis_params",
     f"{BASIS}: each param must have one row; disab_severity is on line [2, 3]"),
    ("a parameter missing", BASIS, _dropped(_line(12)), "basis_params",
     f"{BASIS}: no line holds ['void_rate_ann']"),
    ("an infinite basis value", BASIS, _written("value", float("inf"), _line(7)),
     "basis_params", f"{BASIS}: value must be a finite number; it is not on line [7]"),
    ("a blank basis value", BASIS, _written("value", NAN, _line(10)), "basis_params",
     f"{BASIS}: value must be a finite number; it is not on line [10]"),
    ("a share one float past 1", BASIS,
     _written("value", math.nextafter(1.0, 2.0), _line(8)), "basis_params",
     f"{BASIS}: value must be from 0 to 1 on a share or a probability, {SHARES_SAID}; it "
     f"is not on line [8]"),
    ("a probability one float below 0", BASIS,
     _written("value", math.nextafter(0.0, -1.0), _line(12)), "basis_params",
     f"{BASIS}: value must be from 0 to 1 on a share or a probability, {SHARES_SAID}; it "
     f"is not on line [12]"),
    ("a factor one float below 0", BASIS,
     _written("value", math.nextafter(0.0, -1.0), _line(13)), "basis_params",
     f"{BASIS}: value must be 0 or more on {FACTORS_SAID}; it is not on line [13]"),
    # The 태아 module's limbs.
    ("no units column", NEO, lambda t: t.drop(columns="units"), "neonatal_limbs",
     f"{NEO} has no units column"),
    ("a limb twice", NEO, _written("item", "incubator", _line(3)), "neonatal_limbs",
     f"{NEO}: each item must have one row; incubator is on line [2, 3]"),
    ("an unknown timing", NEO, _written("timing", "later", _line(5)), "neonatal_limbs",
     f"{NEO}: timing must be birth or block; it is not on line [5]"),
    ("a frequency one float below 0", NEO,
     _written("freq", math.nextafter(0.0, -1.0), _line(7)), "neonatal_limbs",
     f"{NEO}: freq must be a finite number, 0 or more; it is not on line [7]"),
    ("an infinite amount", NEO, _written("amount", float("inf"), _line(4)),
     "neonatal_limbs",
     f"{NEO}: amount must be a finite number, 0 or more; it is not on line [4]"),
    ("a blank amount ratio", NEO, _written("amount_ratio", NAN, _line(6)),
     "neonatal_limbs",
     f"{NEO}: amount_ratio must be a finite number, 0 or more; it is not on line [6]"),
    ("a text of units", NEO, _written("units", "two", _line(9)), "neonatal_limbs",
     f"{NEO}: units must be a finite number, 0 or more; it is not on line [9]"),
    # The lapse bases.
    ("no ultimate rate column", LAPSE, lambda t: t.drop(columns="ultimate_rate"),
     "lapse_params", f"{LAPSE} has no ultimate_rate column"),
    ("an unknown lapse basis", LAPSE, _written("lapse_basis", "level", _line(4)),
     "lapse_params",
     f"{LAPSE}: lapse_basis must be loglinear, disclosed or flat; it is not on line [4]"),
    ("a lapse basis twice", LAPSE, _written("lapse_basis", "disclosed", _line(4)),
     "lapse_params",
     f"{LAPSE}: each lapse_basis must have one row; disclosed is on line [3, 4]"),
    ("a lapse rate one float past 1", LAPSE,
     _written("first_year_rate", math.nextafter(1.0, 2.0), _line(3)), "lapse_params",
     f"{LAPSE}: first_year_rate must be a number from 0 to 1; it is not on line [3]"),
    ("a blank ultimate rate", LAPSE, _written("ultimate_rate", NAN, _line(2)),
     "lapse_params",
     f"{LAPSE}: ultimate_rate must be a number from 0 to 1; it is not on line [2]"),
    # A log-linear rate of 0 met math.log unnamed in Child_KR_S.
    *[(f"a log-linear {c} of 0", LAPSE, _written(c, 0.0, _line(2)), "lapse_params",
       f"{LAPSE}: {c} must be above 0 on the loglinear basis, the logarithm's domain; it "
       f"is not on line [2]") for c in ("first_year_rate", "completion_rate")],
    # The 환급률 progression.
    ("no key column", AV, lambda t: t.drop(columns="key"), "av_curves",
     f"{AV} has no key column"),
    ("an unknown curve", AV, _written("curve", "grow", _line(2)), "av_curves",
     f"{AV}: curve must be build or taper; it is not on line [2]"),
    ("a blank key", AV, _written("key", NAN, _line(5)), "av_curves",
     f"{AV}: key must be a finite number; it is not on line [5]"),
    # Two equal keys divided by zero in Child_KR_S's interpolation.
    ("a key twice", AV, _written("key", 1.0, _line(4)), "av_curves",
     f"{AV}: each curve and key must have one row; curve build key 1.0 is on line [3, 4]"),
    ("a curve without keys", AV, _dropped(lambda t: t["curve"] == "taper"), "av_curves",
     f"{AV}: each curve must hold at least one key; no line holds ['taper']"),
    ("a 환급률 one float below 0", AV,
     _written("value", math.nextafter(0.0, -1.0), _line(6)), "av_curves",
     f"{AV}: value must be a finite number, 0 or more; it is not on line [6]"),
    ("an infinite 환급률", AV, _written("value", float("inf"), _line(12)), "av_curves",
     f"{AV}: value must be a finite number, 0 or more; it is not on line [12]"),
    ("a taper one float past 1", AV, _written("value", math.nextafter(1.0, 2.0), _line(16)),
     "av_curves", f"{AV}: value must be at most 1 on the taper; it is not on line [16]"),
    # Each row below breaks two of a checker's rules and is named by the first, one in each
    # stretch of each checker's list, and one inside the basis's fifth rule, so that the
    # order each docstring states is the order each checker keeps (JPLIB-SEC-PLAN.md §4,
    # *Decided at the review of M17*).  The mortality table.
    ("no mortality rate column and an age not whole (rules 1, 2)", MORT,
     _then(_written("age", 40.5, _sex_age("M", 40)), lambda t: t.drop(columns="mort_rate")),
     "mort_age_first", f"{MORT} has no mort_rate column"),
    ("a mortality age not whole and a sex code (rules 2, 3)", MORT,
     _then(_written("sex", "X", _sex_age("F", 40)),
           _written("age", 40.5, _sex_age("M", 40))),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [42]"),
    ("a mortality sex code and an age missing (rules 3, 4)", MORT,
     _then(_written("sex", "X", _sex_age("F", 40)), _dropped(_sex_age("F", 50))),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [163]"),
    ("a mortality age missing and a rate past 1 (rules 4, 5)", MORT,
     _then(_written("mort_rate", 1.5, _sex_age("M", 40)), _dropped(_sex_age("F", 50))),
     "mort_age_first", MORT_AGES + "no line holds sex F, age 50"),
    # The incidence table.
    ("no incidence rate column and an unknown cause (rules 1, 2)", INC,
     _then(_written("cause", "liver", _line(2)), lambda t: t.drop(columns="rate")),
     "incidence_rates", f"{INC} has no rate column"),
    ("an unknown cause and an incidence age not whole (rules 2, 3)", INC,
     _then(_written("age", 10.5, _line(61)), _written("cause", "liver", _line(2))),
     "incidence_rates",
     f"{INC}: cause must be one of {CAUSES_SAID}; it is not on line [2]"),
    ("an incidence age not whole and a pivot twice (rules 3, 4)", INC,
     _then(_written("age", 1, _line(60)), _written("age", 10.5, _line(61))),
     "incidence_rates",
     f"{INC}: age must be a whole number, 0 or more; it is not on line [61]"),
    ("an incidence pivot twice and a cause without a sex (rules 4, 5)", INC,
     _then(_written("age", 1, _line(60)),
           _dropped(lambda t: (t["cause"] == "burn") & (t["sex"] == "F"))),
     "incidence_rates",
     f"{INC}: each cause, sex and age must have one row; cause cancer sex M age 1 is on "
     f"line [59, 60]"),
    ("a cause without a sex and an incidence rate of 0 (rules 5, 6)", INC,
     _then(_written("rate", 0.0, _line(61)),
           _dropped(lambda t: (t["cause"] == "burn") & (t["sex"] == "F"))),
     "incidence_rates",
     f"{INC}: each cause must hold both sexes, at least one age each; no line holds "
     f"['burn F']"),
    # The basis.
    ("no basis value column and an unknown parameter (rules 1, 2)", BASIS,
     _then(_written("param", "liver_rate", _line(2)), lambda t: t.drop(columns="value")),
     "basis_params", f"{BASIS} has no value column"),
    ("a parameter twice and a parameter missing (rules 2, 3)", BASIS,
     _then(_dropped(_line(12)), _written("param", "disab_severity", _line(3))),
     "basis_params",
     f"{BASIS}: each param must have one row; disab_severity is on line [2, 3]"),
    ("a parameter missing and a blank basis value (rules 3, 4)", BASIS,
     _then(_written("value", NAN, _line(10)), _dropped(_line(12))), "basis_params",
     f"{BASIS}: no line holds ['void_rate_ann']"),
    ("a blank basis value and a share past 1 (rules 4, 5)", BASIS,
     _then(_written("value", math.nextafter(1.0, 2.0), _line(8)),
           _written("value", NAN, _line(10))),
     "basis_params", f"{BASIS}: value must be a finite number; it is not on line [10]"),
    ("a share past 1 and a factor below 0 (rule 5's order)", BASIS,
     _then(_written("value", -1.0, _line(13)),
           _written("value", math.nextafter(1.0, 2.0), _line(8))),
     "basis_params",
     f"{BASIS}: value must be from 0 to 1 on a share or a probability, {SHARES_SAID}; it "
     f"is not on line [8]"),
    # The 태아 module's limbs.
    ("no units column and a limb twice (rules 1, 2)", NEO,
     _then(_written("item", "incubator", _line(3)), lambda t: t.drop(columns="units")),
     "neonatal_limbs", f"{NEO} has no units column"),
    ("a limb twice and an unknown timing (rules 2, 3)", NEO,
     _then(_written("timing", "later", _line(5)), _written("item", "incubator", _line(3))),
     "neonatal_limbs", f"{NEO}: each item must have one row; incubator is on line [2, 3]"),
    ("an unknown timing and a frequency below 0 (rules 3, 4)", NEO,
     _then(_written("freq", math.nextafter(0.0, -1.0), _line(7)),
           _written("timing", "later", _line(5))),
     "neonatal_limbs", f"{NEO}: timing must be birth or block; it is not on line [5]"),
    # The lapse bases.
    ("no ultimate rate column and an unknown lapse basis (rules 1, 2)", LAPSE,
     _then(_written("lapse_basis", "level", _line(4)),
           lambda t: t.drop(columns="ultimate_rate")),
     "lapse_params", f"{LAPSE} has no ultimate_rate column"),
    ("an unknown lapse basis and a lapse rate past 1 (rules 2, 3)", LAPSE,
     _then(_written("first_year_rate", math.nextafter(1.0, 2.0), _line(3)),
           _written("lapse_basis", "level", _line(4))),
     "lapse_params",
     f"{LAPSE}: lapse_basis must be loglinear, disclosed or flat; it is not on line [4]"),
    ("a lapse rate past 1 and a log-linear rate of 0 (rules 3, 4)", LAPSE,
     _then(_written("completion_rate", 0.0, _line(2)),
           _written("first_year_rate", math.nextafter(1.0, 2.0), _line(3))),
     "lapse_params",
     f"{LAPSE}: first_year_rate must be a number from 0 to 1; it is not on line [3]"),
    # The 환급률 progression.
    ("no key column and an unknown curve (rules 1, 2)", AV,
     _then(_written("curve", "grow", _line(2)), lambda t: t.drop(columns="key")),
     "av_curves", f"{AV} has no key column"),
    ("an unknown curve and a blank key (rules 2, 3)", AV,
     _then(_written("key", NAN, _line(5)), _written("curve", "grow", _line(2))),
     "av_curves", f"{AV}: curve must be build or taper; it is not on line [2]"),
    ("a key twice and a curve without keys (rules 3, 4)", AV,
     _then(_written("key", 1.0, _line(4)), _dropped(lambda t: t["curve"] == "taper")),
     "av_curves",
     f"{AV}: each curve and key must have one row; curve build key 1.0 is on line [3, 4]"),
    ("a curve without keys and a 환급률 below 0 (rules 4, 5)", AV,
     _then(_written("value", math.nextafter(0.0, -1.0), _line(6)),
           _dropped(lambda t: t["curve"] == "taper")),
     "av_curves",
     f"{AV}: each curve must hold at least one key; no line holds ['taper']"),
]

# Each range UNREADABLE refuses one float past its edge, held at the edge, as (case, file,
# edit, the Data cell that checks it, the twin and the row in force a point projects on):
# a mortality rate of 0 and of 1 below 120; an incidence probability of 1, and the least
# positive rate; a share of 1 and of 0, a factor of 0; a limb of 0; the lapse bases'
# first-year rates at 1, the disclosed basis's at 0 off the log-linear curve; and a
# 환급률 of 0 and a taper of 1.  A twin projects on each, every number finite and every
# check closing, and with the full grid a row in force (EDGE_GRIDS): the anchor's, which
# reads every table, its module's among them, at its birth.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _sex_age("M", 60)),
     "mort_age_first"),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _sex_age("M", 60)),
     "mort_age_first"),
    ("an incidence probability of 1", INC, _written("rate", 1.0, _line(71)),
     "incidence_rates"),
    ("the least positive incidence", INC,
     _written("rate", math.nextafter(0.0, 1.0), _line(58)), "incidence_rates"),
    ("a share of 1 and of 0, a factor of 0", BASIS,
     _then(_written("value", 1.0, _line(8)), _written("value", 0.0, _line(11)),
           _written("value", 0.0, _line(13))), "basis_params"),
    ("a limb of 0", NEO, _written("freq", 0.0, _line(2)), "neonatal_limbs"),
    ("first-year rates of 1 and 0", LAPSE,
     _then(_written("first_year_rate", 1.0, _line(2)),
           _written("first_year_rate", 0.0, _line(3))), "lapse_params"),
    ("a 환급률 of 0 and a taper of 1", AV,
     _then(_written("value", 0.0, _line(6)), _written("value", 1.0, _line(17))),
     "av_curves"),
]


# The Data Reference that names each table's file.
TABLE_REFS = {MORT: "mort_table_file", INC: "incidence_file", BASIS: "basis_file",
              NEO: "neonatal_file", LAPSE: "lapse_table_file", AV: "av_table_file"}

# The points a table's case is asked through: the anchor's twin, which reads every table,
# by default; and with the full grid the anchor at its birth, 5, in force, which reads them
# all too, the module's limbs at t = 0.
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

    @pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                             ids=[c[0] for c in UNREADABLE])
    def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(
            self, tables, case, file, edit, cell, message):
        """``Data`` refuses an assumption table before a value of it is read (§6.7, T5).

        ``Child_KR_S`` reads a blank rate as NaN, which every flow would carry; a rate past
        1 as a complex count; an incidence or a log-linear lapse rate of 0 as an unnamed
        ``ValueError`` from ``math.log``; two equal keys of the 환급률 progression as
        ``ZeroDivisionError``; a cause without a sex as an ``IndexError``; and a key that is
        not whole, missing or repeated, as a ``KeyError`` only where a projection reaches
        it, or as a wrong row (KRLIB-SEC-PLAN.md §6.7, *S's own defects met*).  Here the
        cell the projection asks first refuses each, naming the file, the column and its
        lines (:data:`UNREADABLE`), the message whole, the file the case's own, and so does
        a projection of the anchor's twin, which reads every table.
        """
        model, files = tables
        message = message.replace(f"{file}:", f"{files[case]}:", 1).replace(
            f"{file} has", f"{files[case]} has", 1)
        setattr(model.Data, TABLE_REFS[file], files[case])
        try:
            _refused_exactly(model.Data.cells[cell], message)
            _refused_exactly(lambda: _point(model, 1).result_cf(), message)
        finally:
            setattr(model.Data, TABLE_REFS[file], file)
            _release_all(model)

    @pytest.mark.parametrize("grid", EDGE_GRIDS)
    @pytest.mark.parametrize("case, file, edit, cell", TABLE_EDGES,
                             ids=[c[0] for c in TABLE_EDGES])
    def test_a_table_value_at_the_edge_of_its_range_is_read(self, tables, case, file, edit,
                                                            cell, grid):
        """A value at the edge of its range is read, and a point projects on it (§4,
        *Settled by Medical's E step*).

        Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge
        too: the cell that checks the table reads a copy of it holding the edge's value,
        and a point projects on it, every number finite and every check closing: by default
        the anchor's twin, which reads every value an edge moves, and with the full grid the
        anchor in force at its birth (:data:`EDGE_GRIDS`).
        """
        model, files = tables
        setattr(model.Data, TABLE_REFS[file], files[case])
        try:
            model.Data.cells[cell]()
            label = 1 if grid == "core" else _label(_committed(), "derived", 1, 5)
            p = _point(model, label)
            assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), label
            failed = [check for check in CHECK_CELLS if p.cells[check]() is not True]
            assert not failed, (label, failed)
            del p
        finally:
            setattr(model.Data, TABLE_REFS[file], file)
            _release_all(model)


def test_a_key_written_as_a_float_reads_as_child_kr_s_reads_it(committed, tmp_path):
    """A table's key written as a float, ``40.0`` for 40, reads as the whole number it is.

    ``Child_KR_S`` looks an age up in a float index as it would in an int one, and the
    checks of ``Data`` read a key by its value, so a table an extract writes with float
    keys, every age of the mortality and incidence tables and every key of the 환급률
    progression, reads as the shipped one: on the points the default run compares,
    :data:`KEYED_POINTS`, the 30세만기 point in its last month of cover, and the anchor
    issued 13 months on, every report is the committed pass's, bit for bit.
    """
    def floated(column):
        return lambda t: t.assign(**{column: t[column].astype(float)})

    edits = {MORT: floated("age"), INC: floated("age"), AV: floated("key")}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        assert model.Data.mort_table().index.get_level_values("age").dtype == float
        for label in KEYED_POINTS:
            p = _point(model, label)
            for report in REPORTS:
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

    Each table this model reads by key, or scans in order, the incidences' pivots by age and
    the 환급률 progression's keys, sorted as ``Child_KR_S`` sorts them, and the mortality,
    basis and lapse tables by their keys, is read with its lines reversed: on
    :data:`KEYED_POINTS` and the anchor at its birth, every report is the committed pass's,
    bit for bit.  The 태아 module's limbs are summed in the file's order, as
    ``Child_KR_S`` sums them, so a reversed file sums them in another and may round
    otherwise: it is the one table read in file order, and the next test holds it.
    """
    edits = {name: (lambda t: t.iloc[::-1].reset_index(drop=True))
             for name in (MORT, INC, BASIS, LAPSE, AV)}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        for label in (*KEYED_POINTS, _label(_committed(), "derived", 1, 5)):
            p = _point(model, label)
            for report in REPORTS:
                assert frame_mismatches(committed[label]["frames"][report],
                                        p.cells[report](), rtol=0, atol=0) == [], (
                    label, report)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()


def _limbs_apart(table):
    """The 태아 module's limbs with amounts whose sum turns on the order they are added in:
    each timing's limbs ``10**16``, 1, 1 and then 0 won, at a frequency and units of 1 and
    no ratio to the 가입금액, so that ``10**16 + 1 + 1`` is ``10**16`` and ``1 + 1 + 10**16``
    is ``10**16 + 2``, each a float."""
    amounts = []
    for timing in table["timing"]:
        seen = sum(1 for each in amounts if each[0] == timing)
        amounts.append((timing, (1e16, 1.0, 1.0)[seen] if seen < 3 else 0.0))
    return table.assign(freq=1.0, units=1.0, amount_ratio=0.0,
                        amount=[amount for _, amount in amounts])


def test_the_module_s_limbs_are_summed_in_the_file_s_order(tmp_path):
    """The 태아 module's cost is ``Child_KR_S``'s sum over its limbs in the file's order, at
    each of its two timings (M11's review: a value read in file order held by no test).

    ``neonatal_cost_pp`` adds the limbs of a timing one by one as the file lists them, so
    the order of the file is part of the number.  On the anchor's twin it is asserted equal,
    bit for bit, to the sum formed here in the file's order, each limb ``freq x units x
    (amount + amount_ratio x 가입금액)``: on the shipped file and on its lines reversed; and
    on a file whose amounts make the order show (:func:`_limbs_apart`), as written and
    reversed, where the two sums are asserted apart, ``10**16`` and ``10**16 + 2``.  A reader
    that sorted the limbs, or summed them by another route, fails one of the two.
    """
    def reverse(table):
        return table.iloc[::-1].reset_index(drop=True)

    files = (("shipped", lambda t: t), ("reversed", reverse),
             ("apart", _limbs_apart), ("apart, reversed", lambda t: reverse(_limbs_apart(t))))
    sums = {}
    for number, (tag, edit) in enumerate(files):
        model = _read_edited(tmp_path / str(number), lambda t: t, {NEO: edit})
        try:
            p = _point(model, 1)
            limbs = edit(pd.read_csv(model_path(SEC).parent / NEO))
            for timing in ("birth", "block"):
                total = 0.0
                for _, row in limbs[limbs["timing"] == timing].iterrows():
                    amount = (float(row["amount"]) + float(row["amount_ratio"])
                              * p.sum_assured(_cover(p, "neonatal")))
                    total += float(row["freq"]) * float(row["units"]) * amount
                assert p.neonatal_cost_pp(_limb_term(p, timing)) == total, (tag, timing)
                sums[tag, timing] = total
            del p
        finally:
            _release_all(model)
            model.close()
    for timing in ("birth", "block"):
        assert (sums["apart", timing], sums["apart, reversed", timing]) == (1e16, 1e16 + 2.0)


# ---------------------------------------------------------------------------
# The bounds written value first, and the checks that NaN fails


def _nan_cv_std_at_the_first_month(t):
    """``cv_std_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if not is_active(t):                                             # noqa: F821
        return 0.0
    return refund_ratio(t) * cum_prem_pp(t)                          # noqa: F821


def _nan_surr_chg_period():
    """``surr_chg_period``'s own formula, but NaN: the run-off's divisor."""
    return float("nan")


def _nan_cv_floor_ratio():
    """``cv_floor_ratio``'s own formula, but NaN: the 미지급형's floor after 납입완료, which
    the surrender value alone reads."""
    return float("nan")


def _nan_cap():
    """``surr_chg_cap_pp``'s own formula, but NaN: the cap of a point not yet in force."""
    return float("nan")


def _nan_risk_premium():
    """``risk_prem_ann_pp``'s own formula, but NaN: the first year's benefit cost that the
    cap's formula limb reads."""
    return float("nan")


def _nan_ledger_in_the_last_month(t, cause):
    """``frac_open``'s own formula, but NaN for the cancer ledger in the frame's last
    month, which no other month reads."""
    if t == proj_len() - 1 and cause == INC_CANCER:                  # noqa: F821
        return float("nan")
    if not (cause == INC_CANCER or cause == INC_MINOR_CANCER         # noqa: F821
            or cause == INC_CEREBRAL or cause == INC_CARDIAC):       # noqa: F821
        raise ValueError("invalid cause")
    if t < t_entry():                                                # noqa: F821
        return 1.0
    if t == t_entry():                                               # noqa: F821
        if cause == INC_CANCER:                                      # noqa: F821
            return frac_open_cancer_init()                           # noqa: F821
        if cause == INC_MINOR_CANCER:                                # noqa: F821
            return frac_open_minor_cancer_init()                     # noqa: F821
        if cause == INC_CEREBRAL:                                    # noqa: F821
            return frac_open_cerebral_init()                         # noqa: F821
        return frac_open_cardiac_init()                              # noqa: F821
    return frac_open(t - 1, cause) * (1.0 - inc_rate_mth(t - 1, cause))  # noqa: F821


# Each bound written value first that a NaN can reach, as (case, the row, the cell made
# NaN, its formula, which is the cell's own but NaN at one month or wholly where it has no
# month, the calls whose value must then be NaN, the calls whose value must stay a number,
# the check that must fail).  Each NaN reaches the bound it holds by a path of its own, so
# that the check's False is that bound's order (JPLIB-SEC-PLAN.md §4, *Decided at the
# review of M5*): the surrender value's floor, max(0.0, x), by a NaN 표준형 value, which
# reaches the account and its bounds' three floors too; the surrender charge's run-off
# floor by a NaN 해약공제기간, and through the charge the account's min, min(gross, cap),
# by its gross alone, the cap a number; the acquisition expense's floor, net of the initial
# commission, by a NaN cap on a point not yet in force; the cap's own min, formula first,
# by a NaN first-year benefit cost; and the checks' own: the account's bounds' first floor,
# the surrender value less the account, by a NaN 미지급형 floor after 납입완료, which the
# surrender value alone reads, the account a number; the cap's, the acquisition cost's and
# the ledgers' worst, each by the NaN its own case gives, the ledgers' worst in a month
# after the first, where the month before is compared too, and in the first, on a frame of
# one row, where it is not.  Three bounds written value first take no NaN of their own: the
# account's max, max(cv_std, net_prem_ratio x premiums), no NaN of whose value reaches it
# without reaching the gross beside it, cv_std an operand of both; and the account's
# bounds' second and third floors, the account less its gross and less nothing, which no
# NaN reaches without the first, the account in each.  Their order cannot be seen while the
# min and the first floor are written value first (the review of M7: its faults N2 and N4
# are equivalent, as Cancer's review named F08).  No accepted input reaches any of them, a
# 해약공제기간 and a cap fixed at issue being numbers Data holds and every rate a finite
# number in its range; each is held here where a NaN reaches it.  On numbers the two
# orders agree bit for bit, which T1 and T2 assert.  check_cv_floor_resid's last floor, the
# floor less the value, is reached only where the value is a number and the floor NaN, which
# no cell's NaN gives, cv_pp reading what its floor reads; its first branch takes a NaN value.
FLOORS = [
    ("the surrender value's floor and the account's bounds", ("derived", 9, 359),
     "cv_std_pp", _nan_cv_std_at_the_first_month,
     (("cv_pp", (0,)), ("av_pp", (0,)), ("check_cv_floor_resid", (0,)),
      ("check_av_bounds_resid", (0,))), (), "check_cv_floor"),
    ("the surrender charge's run-off floor and the account's min", ("twin", 9, 0),
     "surr_chg_period", _nan_surr_chg_period,
     (("surr_chg_pp", (0,)), ("check_surr_chg_cap_resid", (0,)), ("av_pp", (0,)),
      ("check_av_bounds_resid", (0,))), (("cv_std_pp", (0,)), ("cum_prem_pp", (0,))),
     "check_surr_chg_cap"),
    ("the acquisition expense's floor", ("twin", 9, 0), "surr_chg_cap_pp", _nan_cap,
     (("expenses", (0,)), ("check_acq_cost_cap_resid", ())), (), "check_acq_cost_cap"),
    ("the cap's min", ("twin", 9, 0), "risk_prem_ann_pp", _nan_risk_premium,
     (("surr_chg_cap_pp", ()), ("surr_chg_pp", (0,)), ("check_surr_chg_cap_resid", (0,))),
     (), "check_surr_chg_cap"),
    ("the account's bounds' first floor", ("derived", 4, 240), "cv_floor_ratio",
     _nan_cv_floor_ratio, (("cv_pp", (0,)), ("check_av_bounds_resid", (0,))),
     (("av_pp", (0,)), ("cv_std_pp", (0,))), "check_av_bounds"),
    ("the ledgers' check", ("derived", 9, 359), "frac_open", _nan_ledger_in_the_last_month,
     (("check_once_only_resid", ("last",)),), (), "check_once_only"),
    ("the ledgers' check in its first month", ("derived", 1, 1200), "frac_open",
     _nan_ledger_in_the_last_month, (("check_once_only_resid", (0,)),), (),
     "check_once_only"),
]


@pytest.mark.parametrize("case, row, cell, formula, calls, numbers, check", FLOORS,
                         ids=[c[0] for c in FLOORS])
def test_a_nan_that_reaches_a_bound_written_value_first_stays_nan(case, row, cell, formula,
                                                                   calls, numbers, check):
    """Each ``max`` and ``min`` that a NaN can reach keeps it, so that a check fails, and
    that alone (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step* and *Decided at the
    review of M5*; KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 2).

    Python's ``max(0.0, nan)`` is 0.0 and ``max(nan, 0.0)`` NaN: a bound written bound first
    reads a NaN as the bound, and every check passes on numbers no input gave.
    ``Child_KR_S``'s surrender value, run-off and acquisition floors and its checks' own
    are written bound first; here each keeps its operand where it is a number and the NaN
    where not, and its caps and its account's bounds take their value first.  On the
    30세만기 point in force or its twin the check is True on the shipped model; on a model
    read for the case, the cell of :data:`FLOORS` takes its own formula but NaN at one
    month, a recursion's in the frame's last month, which no other month reads, or wholly
    where the cell has no month, and every other key the shipped point's sweep cached is
    asserted the shipped value, bit for bit and in type, so that the check's False is the
    NaN's alone.  Each call named is then NaN, each beside it that the NaN must not reach a
    number, so that the NaN reaches the bound by its own path, and the check is the bool
    False.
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
        p = _point(model, label)
        nan_keys = [args for args, want in shipped.items()
                    if math.isnan(p.cells[cell](*args))]
        assert len(nan_keys) == 1, (cell, nan_keys)
        for args, want in shipped.items():
            if args not in nan_keys:
                got = p.cells[cell](*args)
                assert got == want and type(got) is type(want), (cell, args, got, want)
        for name, args in calls:
            args = tuple(p.proj_len() - 1 if a == "last" else a for a in args)
            assert math.isnan(p.cells[name](*args)), (name, args)
        for name, args in numbers:
            value = p.cells[name](*args)
            assert value - value == 0.0, (name, args, value)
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


def _nan_at_the_birth(t):
    """A residual NaN in the month of the birth on the valuation clock, the last of
    ``check_cover_at_birth``'s range, and 0 in every other."""
    return (float("nan") if t == birth_month() - duration_mth_init()   # noqa: F821
            else 0.0)


def _nan_scalar():
    """A residual of no month, NaN."""
    return float("nan")


# The checks and their residuals, and where each check reads its residual: over the frame,
# t = 0 .. proj_len() - 1, first and last; check_cover_at_birth over its range, from
# t_entry() to the month of the birth, empty on a point valued after the birth, where the
# check holds of nothing; and the two checks of a residual of no month.
CHECKS = [(check, f"{check}_resid") for check in CHECK_CELLS]
SCALAR_CHECKS = ("check_exit_total", "check_acq_cost_cap")


@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(committed, check, resid):
    """Each check returns False where its residual is NaN in one month of its range, either
    end, or where it has no month (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11;
    JPLIB-SEC-PLAN.md §4).

    A check is ``abs(resid) <= tolerance`` over every month of its range, which no NaN
    passes; but no input the frame accepts gives most residuals a NaN, so each residual's
    formula is replaced, on a model read for the test, by one that is NaN in one month and 0
    in every other: the first month on the books, then the range's last month, the frame's
    or, for ``check_cover_at_birth``, the birth's.  On every committed point whose range
    holds the month, the residual is NaN there and in no other month of the range, and the
    check is the bool False each time, where the committed pass found it True with its own
    formula; on a point valued after its birth ``check_cover_at_birth``'s range is empty, and
    it stays True.  A residual of no month is made NaN, and its check is False on every
    point.  A check that asked whether any residual was past its tolerance, ``not abs(r) >
    tol``, would pass NaN, and a loop that stopped a month short, or started one late, would
    pass the month it skips.
    """
    if check in SCALAR_CHECKS:
        formulas = (_nan_scalar,)
    elif check == "check_cover_at_birth":
        formulas = (_nan_on_the_books, _nan_at_the_birth)
    else:
        formulas = (_nan_on_the_books, _nan_in_the_last_month)
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        labels = model.Data.model_point_table().index
        for formula in formulas:
            model.Projection.cells[resid].formula = formula
            for key, label in zip(point_keys(model), labels):
                p = projection(model, key)
                assert committed[label]["checks"][check] is True, label
                if formula is _nan_scalar:
                    assert math.isnan(p.cells[resid]()), key
                    assert p.cells[check]() is False, key
                    del p
                    _release(model, key)
                    continue
                if check == "check_cover_at_birth":
                    months = list(range(p.t_entry(),
                                        p.birth_month() - p.duration_mth_init() + 1))
                else:
                    months = list(range(p.proj_len()))
                if not months:
                    assert p.cells[check]() is True, key
                    del p
                    _release(model, key)
                    continue
                month = (p.t_entry() if formula is _nan_on_the_books
                         else p.birth_month() - p.duration_mth_init()
                         if formula is _nan_at_the_birth else months[-1])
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


# The shares of its tolerance a check's residual is set to, either side of the edge.
TOLERANCE_SIDES = (0.9, 1.1)

# The scales a count enters, and the checks whose tolerance takes one.
COUNT_SCALES = ("count", "exits", "money")
COUNT_SCALED = tuple(check for check in CHECK_CELLS
                     if RESIDUAL_SCALES[f"{check}_resid"] in COUNT_SCALES)
assert COUNT_SCALED == ("check_pols_roll_fwd", "check_exit_total", "check_net_cf")


def test_each_check_holds_its_residual_to_the_tolerance_it_states(tmp_path):
    """Each check holds its residual to the tolerance it states, scaled as
    :data:`RESIDUAL_SCALES` says, no tighter and no looser (§6.7; KRLIB-SEC-PLAN.md §4, after
    JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).

    No input the frame accepts brings a residual near its tolerance, so each residual's
    formula is replaced, on a model read for the test, by one that is a share of the
    tolerance :func:`_tolerance` gives in the first month on the books, ``t_entry()``, and 0
    in every other, or that share where the residual has no month: at 0.9 of it the check is
    the bool True, and at 1.1 False (:data:`TOLERANCE_SIDES`).  The points are the anchor's
    twin with ten thousand policies, so that the count's tolerances scale with them, the
    exits' with its frame of 1,201 months too, and the statement's with its 기본계약's
    ₩100,000,000 of cover; and, its two strands parting, the anchor at 납입완료 with ten
    thousand paying policies and ten thousand waived, on which each of the three checks a
    count's tolerance enters (:data:`COUNT_SCALED`) counts both strands,
    ``pols_on_books()``: a tolerance that dropped a factor, the lives, the frame or the
    cover, or took one more, or counted the paying strand alone, fails one side or the
    other on one point or both.  The anchor at 납입완료 is past its birth, where
    ``check_cover_at_birth``'s range is empty, and is read for those three alone.
    """
    table = _committed()
    parted = _label(table, "derived", 1, 240)
    model = mx.read_model(_sec_inputs(tmp_path, _then(
        _set("policy_count", [1, parted], 1e4), _set("pols_waived_init", [parted], 1e4))(
            table)), name=_name("tolerance"))
    try:
        tolerances = {}
        for label, held, checks in ((1, (1e4, 1e4, 1201), CHECK_CELLS),
                                    (parted, (1e4, 2e4, 961), COUNT_SCALED)):
            p = _point(model, label)
            assert (p.policy_count(), p.pols_on_books(), p.proj_len()) == held, label
            tolerances[label] = {check: _tolerance(p, f"{check}_resid") for check in checks}
            del p
        for check in CHECK_CELLS:
            resid = f"{check}_resid"
            for share in TOLERANCE_SIDES:
                for label, tol in ((label, each[check])
                                   for label, each in tolerances.items() if check in each):
                    value = share * tol
                    if check in SCALAR_CHECKS:
                        source = f"def {resid}():\n    return {value!r}\n"
                    else:
                        source = (f"def {resid}(t):\n    return {value!r} if t == "
                                  f"t_entry() else 0.0\n")
                    model.Projection.cells[resid].formula = source
                    _release_all(model)
                    p = _point(model, label)
                    assert p.cells[check]() is (share < 1.0), (label, check, share, tol)
                    del p
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The committed pass
#
# The committed model swept whole would hold some 2.6 million cached values, about a hundred
# a month over its 24,000 rows (the module docstring's *Memory*), so one pass sweeps each
# committed point once, cold, and keeps what the tests over the committed points read: its
# checks, its three reports, where its count fails to roll forward, and, on the rows the
# run compares, where it departs from its S point.  The tests assert on the record.

# The reports the pass records of each point.
REPORTS = ("result_cf", "result_pols", "result_val")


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
    """Where SEC point ``p``'s two strands fail to roll forward, a line a fault (T4).

    At every ``t`` of the frame the count weighting month ``t``, ``pols_if_at(t,
    "BEF_DECR")``, less the count carried into ``t + 1``, ``pols_if_at(t + 1, "BEF_NB")``,
    is the month's voids, deaths, lapses and maturities, to 1e-12 of the larger of the count
    on the books and 1; at each timing the total is its two strands, exactly where the
    total is their sum by definition, ``BEF_NB`` and ``AFT_DECR``, and to the same
    tolerance where the two round apart; the count carried is exactly the end-of-month
    count, on the total and on each strand; and in each month of cover the lapses are the
    paying strand's, after the void, the waiver's exit and mortality, times the lapse rate,
    exactly, and the waived strand carried is the waived strand after the month's deaths
    and waivers, exactly, the waived strand taking no lapse.  The count carried into ``t =
    proj_len()`` is 0.0, the survivors of the frame's last row, the terminal 계약해당일,
    having matured there; and ``result_pols()`` sets the same movement out row by row, in
    :data:`RESULT_POLS`'s columns, row 0 opening from ``pols_if_init()``.
    """
    found = []
    code = {timing: _code(p, timing) for timing in TIMINGS}
    tol = 1e-12 * max(p.pols_on_books(), 1.0)
    end = p.proj_len()
    for t in range(end):
        out = p.pols_death(t) + p.pols_lapse(t) + p.pols_void(t) + p.pols_maturity(t)
        moved = p.pols_if_at(t, code["BEF_DECR"]) - p.pols_if_at(t + 1, code["BEF_NB"])
        if not abs(moved - out) <= tol:
            found.append(f"t = {t}: {moved!r} left, the outflows {out!r}")
        for cell in ("pols_if_at", "pols_pay_at", "pols_waived_at"):
            if p.cells[cell](t, code["AFT_DECR"]) != p.cells[cell](t + 1, code["BEF_NB"]):
                found.append(f"t = {t}: {cell} at AFT_DECR is not the count carried")
        for timing in TIMINGS:
            total = p.pols_if_at(t, code[timing])
            parts = p.pols_pay_at(t, code[timing]) + p.pols_waived_at(t, code[timing])
            exact = timing in ("BEF_NB", "AFT_DECR")
            if not (total == parts if exact else abs(total - parts) <= tol):
                found.append(f"t = {t}: the total at {timing}, {total!r}, is not its "
                             f"strands, {parts!r}")
        if p.in_cover(t):
            paying = p.pols_pay_at(t, code["BEF_LAPSE"])
            if p.pols_lapse(t) != paying * p.lapse_rate_mth(t):
                found.append(f"t = {t}: the lapses are not the paying strand's")
            if p.pols_waived_at(t, code["AFT_DECR"]) != p.pols_waived_at(t, code["BEF_LAPSE"]):
                found.append(f"t = {t}: the waived strand lapsed")
            if p.pols_pay_at(t, code["AFT_DECR"]) != paying * (1.0 - p.lapse_rate_mth(t)):
                found.append(f"t = {t}: the paying strand carried is not its survivors")
    if not p.pols_if_at(end, code["BEF_NB"]) == 0.0 == p.pols_if(end):
        found.append(f"the count carried into t = {end} is not 0.0")
    if not (p.pols_if_at(end - 1, code["AFT_DECR"]) == 0.0
            and p.pols_maturity(end - 1) == p.pols_if(end - 1)):
        found.append("the terminal 계약해당일's count does not mature")
    pols = p.result_pols()
    if list(pols.columns) != RESULT_POLS or list(pols.index) != list(range(end)):
        found.append(f"result_pols is {list(pols.columns)} over {len(pols)} rows")
    else:
        left = pols[OUTFLOWS].sum(axis=1)
        carried = (pols["pols_if"] - left).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        if not ((pols["pols_if"] - expected).abs() <= tol).all():
            found.append("result_pols does not roll forward")
        if not ((pols["pols_pay"] + pols["pols_waived"] - pols["pols_if"]).abs()
                <= tol).all():
            found.append("result_pols's strands do not sum to its count")
    return found[:20]


def _compared(label):
    """Whether the pass compares committed row ``label`` with its S point: the core's rows
    by default, and every row with the full grid."""
    return label in CORE_POINTS or SEC_FULL


@pytest.fixture(scope="module")
def committed(sec_model):
    """Each committed point swept once, cold, and released; what the tests read of it.

    First ``duration_mth(500)`` is asked of the anchor's twin on the model just read, and
    the keys it leaves in ``duration_mth`` kept (D3).  Then every committed point is swept
    (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks) under a
    recursion limit lowered to :data:`CALL_DEPTH`, whatever that raises kept rather than
    raised (R2); the counts at every timing and the cells no report reads are evaluated over
    the frame (:func:`_sweep_s`), its roll-forward is read (:func:`_roll_faults`), and on
    the rows :func:`_compared` names, the point is compared with its S point from its month
    on (:func:`_continues_s`), S's point swept once for all its rows and released after
    them; the row read under References of its own, the cap's formula limb, is compared
    with its S point under them; and every parameterless cell but the reporting ones is
    read for its type (:func:`_python_number_faults`).  The points are taken grouped by S
    point, each released once read.  Returns a :class:`_Pass`.
    """
    model = sec_model
    table = model.Data.model_point_table()
    record = _Pass()
    first = _row(model, "twin", 1, 0)
    record.cold = {"duration_mth(500)": first.duration_mth(500),
                   "keys": list(first.cells["duration_mth"].keys()), "deep": []}
    del first
    _release(model, _row_key(model, "twin", 1, 0))
    s = mx.read_model(model_path(TWIN), name=_name("pass_s"))
    order = sorted(table.index, key=lambda label: (_s_point(table, label),
                                                   str(table.at[label, "source_refs"]),
                                                   label))
    held = None
    limit = mx.get_recursion()
    reporting = reporting_cells(SEC, model.Projection)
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
            entry["frames"] = {name: p.cells[name]() for name in REPORTS}
            entry["roll"] = _roll_faults(p)
            entry["numbers"], entry["asked"] = _python_number_faults(p, reporting)
            entry["vs_s"] = None
            if _compared(label):
                s_point = _s_point(table, label)
                refs = _source_refs(table, label)
                if held != (s_point, tuple(refs.items())):
                    if held is not None:
                        _release_all(s)
                    for ref, value in {**SHIPPED_REFS, **refs}.items():
                        setattr(s.Projection, ref, value)
                    _sweep_s(_point(s, s_point))
                    held = (s_point, tuple(refs.items()))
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


# The References a row read under References of its own sets, as the generator writes them
# in source_refs, "name value; ...", and their shipped values, restored after.
SHIPPED_REFS = {"surr_chg_cap_months": 13.0}


def _source_refs(table, label):
    """The References committed row ``label`` was read from S under, ``{}`` for a row read
    at the shipped ones."""
    text = table.at[label, "source_refs"] if "source_refs" in table.columns else None
    if not isinstance(text, str):
        return {}
    refs = {}
    for part in text.split(";"):
        name, value = part.split()
        refs[name] = float(value)
    assert set(refs) <= set(SHIPPED_REFS), refs
    return refs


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
    """The two strands leave month t by their voids, waivers, deaths, lapses and
    maturities, on every committed point, and every check closes (T4).

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t`` less the count carried into ``t + 1`` is the month's four outflows, the total is
    its two strands at every timing, the count carried is exactly the end-of-month count,
    the lapses are the paying strand's alone and the waived strand carries its survivors,
    and nothing is carried past the terminal 계약해당일, where every survivor matures
    (:func:`_roll_faults`); ``result_pols`` sets the movement out row by row.  And each of
    the twelve checks is the bool True.
    """
    for label, entry in committed.items():
        assert entry["roll"] == [], (label, entry["roll"])
        assert entry["checks"] is not None, label
        failed = [c for c in CHECK_CELLS if entry["checks"][c] is not True]
        assert not failed, (label, failed)


def test_result_pols_is_s_report_with_the_new_business_beside_it(committed):
    """``result_pols`` is ``Child_KR_S``'s report with ``pols_new_biz`` beside the count.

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
    1e-9 relative with no absolute floor but on the residuals; the row read under the cap's
    formula limb, ``surr_chg_cap_months`` 100, S's under it.  The default run compares
    :data:`CORE_POINTS`; the full grid every row.
    """
    rows = [label for label in _committed().index if _on_grid(grid, label)]
    for label in rows:
        assert committed[label]["vs_s"] == [], (label, committed[label]["vs_s"])


# What T4 multiplies policy_count and pols_waived_init by: not a whole number, because a
# count of policies need not be one, so that a flow which read the count as whole policies
# would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value: net_cf, premiums less outgo.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(sec_model, tmp_path,
                                                                     grid):
    """``policy_count`` and ``pols_waived_init`` are weights: 2.5 times both, 2.5 times every
    flow, the same per policy (T4).

    The committed table, and a copy with both strands multiplied by :data:`COUNT_FACTOR`,
    are each read at the shipped References.  On every point ``result_cf`` and the counts of
    ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps.  ``result_pols``'s values per policy, :data:`PER_POLICY`, are the committed
    table's exactly, and so is ``result_val``.  So is every other cell of :data:`COUNTED`,
    at every argument the sweep of the committed table's point cached, :data:`CANCELLING`'s
    to 1e-12 of their largest magnitude on the point: the count at each timing and each
    strand, the claims of each kind, the voids and the waivers' entries among them, and the
    residuals to their floor, a tenth of the scaled point's check tolerance
    (:func:`_floor`).  And every cell outside :data:`COUNTED`, the four ledgers, the cap,
    the account, the surrender value, every rate, both clocks and the flags, agrees bit for
    bit at every argument that sweep cached.  The sweep is the reports' and the checks',
    then every cell of a month at every month of the frame (``kr_sec_support.full_sweep``),
    so that a count no report reads is compared too.  So a flow that dropped either strand,
    or read it as whole policies, fails, and so does a share or a value per policy that read
    it.  The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    scaled = mx.read_model(_sec_inputs(
        tmp_path, table.assign(policy_count=COUNT_FACTOR * table["policy_count"],
                               pols_waived_init=COUNT_FACTOR * table["pols_waived_init"])),
        name=_name("scaled"))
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
def test_the_checks_close_on_ten_billion_policies(tmp_path, grid):
    """The checks scale their tolerances with the policies, and close at 1e10 (T4).

    A residual is rounding on that many lives, so each check whose residual carries a
    count holds it to ``roll_fwd_tol`` times ``max(pols_on_books(), 1)``, both strands at
    the valuation instant or the count issued, the exits' total that times the frame, and
    ``check_net_cf`` to ``val_tol`` times the 기본계약's cover times the same, where
    ``Child_KR_S``'s tolerances are absolute (§6.7, *Measurements*, T4: at 1e10 S's
    roll-forward and exits' checks fail on every point it ran): at the counts the other
    tests use, one policy or less, the two are one.  The strands' split, the cover before
    birth and the module's term are identically 0 at any count, and keep S's tolerance.  So
    every committed point is projected from a copy where its two strands sum to ten billion
    policies, in their proportion: every check closes on each, and on some point the largest
    roll-forward residual exceeds its unscaled tolerance, so the scaling is what closes it.
    Beside them, on both grids, the anchor at 납입완료 made wholly waived at ten billion
    policies, ``policy_count`` 0, where the strands part wholly: its roll-forward residual,
    about 1e-6, closes on both strands' tolerance and would fail one scaled by the paying
    strand alone, ``max(policy_count(), 1)``.  The default run takes :data:`CORE_POINTS`,
    and the full grid the other committed points.
    """
    table = _committed()
    factor = 1e10 / (table["policy_count"] + table["pols_waived_init"])
    waived = table.loc[[_label(table, "derived", 1, 240)]].assign(
        policy_count=0.0, pols_waived_init=1e10, policy_id="CH-WAIVED-1E10")
    waived.index = pd.Index([table.index.max() + 1], name="point_id")
    model = mx.read_model(_sec_inputs(tmp_path, pd.concat([table.assign(
        policy_count=factor * table["policy_count"],
        pols_waived_init=factor * table["pols_waived_init"]), waived])),
        name=_name("ten_billion"))
    past = set()
    try:
        for label in [*table.index, *waived.index]:
            if label in table.index and not _on_grid(grid, label):
                continue
            p = _point(model, label)
            assert abs(p.pols_on_books() - 1e10) <= 1e-5, label
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (label, check)
            frame = range(p.proj_len())
            worst = max(abs(p.check_pols_roll_fwd_resid(t)) for t in frame)
            if worst > p.roll_fwd_tol:
                past.add(label)
            if label in waived.index:
                assert p.policy_count() == 0.0 and worst > p.roll_fwd_tol, worst
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()
    assert past, "no point's roll-forward residual passes its unscaled tolerance"


def _counting_none():
    """The count test's edit of the committed table, and the labels of the rows it edits
    (:func:`test_a_wholly_waived_point_and_an_empty_one_project`): the anchor at 240 and
    at 83 counting no paying policy, and at 1,020 none at all.  ``(edit, (waived, empty,
    paying))``."""
    table = _committed()
    waived, empty, paying = (_label(table, "derived", 1, d) for d in (240, 1020, 83))
    edit = _then(_set("policy_count", [waived, paying], 0.0),
                 _set("policy_count", [empty], 0.0), _set("pols_waived_init", [empty], 0.0))
    return edit, (waived, empty, paying)


def test_a_wholly_waived_point_and_an_empty_one_project(tmp_path):
    """A point every one of whose policies is waived, ``policy_count`` 0, projects, and so
    does a point of no policies at all (§6.7, *Decided* 6).

    A policy whose premium is waived stays in force, its cover whole: a block can hold
    such policies alone, as an extract of a waived block would.  The anchor at 240, at
    납입완료, made wholly waived, its paying strand 0 and its waived strand the one it
    carries, projects: no premium, no lapse, every count its waived strand's, its deaths,
    claims and maturity read off it, and every check True; and the same point with both
    strands 0 projects zeros, every check True.  The anchor at 83, inside the 납입기간, made
    wholly waived, pays no premium and no renewal commission in any month.
    """
    edit, (waived, empty, paying) = _counting_none()
    model = _read_edited(tmp_path, edit)
    try:
        p = _point(model, waived)
        assert p.pols_on_books() == p.pols_waived_init() > 0.0
        frame = range(p.proj_len())
        assert all(p.pols_pay(t) == 0.0 and p.pols_lapse(t) == 0.0 for t in frame)
        assert p.pols_if(0) == p.pols_waived(0) == p.pols_waived_init()
        assert sum(p.pols_death(t) for t in frame) > 0.0
        assert sum(p.claims(t, _code(p, "DIAGNOSIS")) for t in frame) > 0.0
        assert all(p.cells[c]() is True for c in CHECK_CELLS)
        q = _point(model, paying)
        assert all(q.premiums(t) == 0.0 == q.commissions(t) for t in range(q.proj_len()))
        assert all(q.cells[c]() is True for c in CHECK_CELLS)
        z = _point(model, empty)
        assert (z.result_cf() == 0.0).all().all()
        assert all(z.cells[c]() is True for c in CHECK_CELLS)
        del p, q, z
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On each kind of committed row: the anchor's twin, issued at ``t = 0``; the anchor in
    force 240 months; and the anchor issued 13 months on.  ``duration_mth(t)`` is
    ``duration_mth_init() + t``, an int; ``t_entry()`` is 0 on a point in force or issued
    now and ``-duration_mth_init()`` on one issued later; the frame runs from the valuation
    date to the terminal 계약해당일, ``end_mth() - duration_mth_init()`` months,
    ``end_mth()`` the policy months from issue to it and its own; and the policy year, the
    attained 보험나이 and the 만나이 read the policy clock, the 만나이 from the birth, -1
    before it.  The frame's rows are each active, the last the terminal 계약해당일 alone,
    outside cover.
    """
    table = sec_model.Data.model_point_table()
    for kind, s_point, month, entry, frame in (("twin", 1, 0, 0, 1201),
                                               ("derived", 1, 240, 0, 961),
                                               ("future", 1, -13, 13, 1214)):
        label = _label(table, kind, s_point, month)
        p = _point(sec_model, label)
        d0 = p.duration_mth_init()
        assert d0 == month and type(d0) is int
        assert [p.duration_mth(t) for t in (0, 1, 12)] == [d0, d0 + 1, d0 + 12]
        assert (p.t_entry(), p.proj_len()) == (entry, frame)
        assert p.end_mth() == 12 * (p.term_age() - p.issue_age()) + 1
        assert p.proj_len() == p.end_mth() - d0
        for t in (entry, entry + 4, entry + 5, frame - 1):
            u = p.duration_mth(t)
            assert p.policy_year(t) == u // 12 + 1
            assert p.age(t) == p.issue_age() + u // 12
            assert p.age_man(t) == (-1 if u < p.birth_month()
                                    else p.issue_age_man() + (u - p.birth_month()) // 12)
            assert p.born(t) is (u >= p.birth_month())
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

    ``inflation_factor(t)`` is ``(1 + 0.02)^(t / 12)`` on every point, whatever its
    duration: on the anchor in force 240 months as on its twin, so that a block's
    maintenance charge is in valuation-date won, the charge times that factor times the
    count in force, beside the premium's share.  ``Child_KR_S`` inflates from issue, so its
    factor at its month 240 + t is ``1.02^((240 + t) / 12)``, and the committed rows depart
    from S there alone, by design (:data:`INFLATION_CELLS`).
    """
    table = sec_model.Data.model_point_table()
    twin, late = (_point(sec_model, _label(table, *row))
                  for row in (("twin", 1, 0), ("derived", 1, 240)))
    for t in (0, 11, 12, 13, 120):
        want = 1.02 ** (t / 12.0)
        assert twin.inflation_factor(t) == want == late.inflation_factor(t), t
        assert late.expenses(t) == (0.0 + late.expense_maint_pp * want * late.pols_if(t)
                                    + late.expense_maint_prem_rate * late.premiums(t)), t
    del twin, late
    _release_all(sec_model)


def test_acquisition_and_the_initial_commission_are_paid_on_new_business_alone(sec_model):
    """The acquisition expense and the initial commission are paid on the policies issued
    in the month, ``pols_new_biz(t)``, and never on a point already in force (D4).

    On the anchor's twin both fall at ``t = 0``, the issue month, as S pays them, the
    acquisition expense net of the commission; on the anchor issued 13 months on at ``t =
    13`` and nowhere before; and on every point in force they are 0 in every month,
    ``pols_new_biz`` being 0 there: its commission is the renewal commission alone, which
    starts at policy month 12 on the policy clock, so the anchor in force at 3 months pays
    none until ``t = 9``, and the point issued later pays none until its own policy month
    12, ``t = 25``.
    """
    table = sec_model.Data.model_point_table()
    twin, early, future = (_point(sec_model, _label(table, *row)) for row in
                           (("twin", 1, 0), ("derived", 1, 3), ("future", 1, -13)))
    acq = twin.acq_cost_pp() - twin.comm_init_pp()
    assert twin.pols_new_biz(0) == 1.0 and twin.expenses(0) == (
        acq * 1.0 + twin.expense_maint_pp * 1.0 * twin.pols_if(0)
        + twin.expense_maint_prem_rate * twin.premiums(0))
    assert twin.commissions(0) == twin.comm_init_pp() * 1.0 + 0.0
    assert future.pols_new_biz(13) == 1.0 and future.expenses(12) == 0.0
    assert future.commissions(12) == 0.0
    assert future.commissions(13) == future.comm_init_pp() * 1.0 + 0.0
    assert future.commissions(24) == 0.0 * future.comm_init_pp() + 0.0
    assert future.commissions(25) == (0.0 * future.comm_init_pp()
                                      + future.comm_renewal_rate * future.premiums(25))
    assert future.premiums(25) > 0.0
    for t in range(0, 14):
        assert early.pols_new_biz(t) == 0.0
        assert early.expenses(t) == (
            (early.acq_cost_pp() - early.comm_init_pp()) * 0.0
            + early.expense_maint_pp * early.inflation_factor(t) * early.pols_if(t)
            + early.expense_maint_prem_rate * early.premiums(t)), t
        assert early.commissions(t) == (
            early.comm_init_pp() * 0.0
            + (early.comm_renewal_rate * early.premiums(t) if t >= 9 else 0.0)), t
    del twin, early, future
    _release_all(sec_model)


def test_the_contract_s_months_run_on_the_policy_clock(sec_model):
    """The birth, the module's block and premium, the P코드 carve-out, the 면책기간, the
    감액기간, the discount, 납입완료 and the terminal 계약해당일 read the policy clock (D3).

    The anchor in force 3 months is in utero until policy month 5: its voids, refunded, run
    until ``t = 1`` and its module pays at its birth, ``t = 2``, and over its block to
    policy month 16, ``t = 13``, as its module's premium does, the child's waiver starting at
    the carve-out's end, policy month 17, ``t = 14``.  The point issued at 15 in force 2
    months is inside its 면책기간 until policy month 3, ``t = 1``, and its 감액기간 until 12,
    ``t = 10``.  The 30년납 태아 point at 11 is in the discount's last month.  The anchor at
    240 is at 납입완료: no premium, no waiver.  And the anchor in force 1,200 months is at its
    terminal 계약해당일, its count maturing there.
    """
    table = sec_model.Data.model_point_table()
    utero = _point(sec_model, _label(table, "derived", 1, 3))
    assert [utero.pols_void(t) > 0.0 for t in (0, 1, 2)] == [True, True, False]
    assert utero.claims(1, _code(utero, "VOID")) == (
        (utero.cum_prem_pp(1) + utero.prem_foetal_paid_pp(1)) * utero.pols_void(1)) > 0.0
    birth = utero.benefit_pp(2, _code(utero, "NEONATAL"))
    assert birth == (utero.neonatal_cost_pp(_limb_term(utero, "birth"))
                     + utero.neonatal_cost_pp(_limb_term(utero, "block")) / 12.0) > 0.0
    assert [utero.benefit_pp(t, _code(utero, "NEONATAL")) for t in (1, 13, 14)] == [
        0.0, utero.neonatal_cost_pp(_limb_term(utero, "block")) / 12.0, 0.0]
    assert [utero.premium_mth_pp(t) for t in (13, 14)] == [
        utero.premium_mth() + utero.premium_foetal_mth(), utero.premium_mth()]
    assert [utero.waiver_rate_child(t) > 0.0 for t in (13, 14)] == [False, True]
    assert [utero.born(t) for t in (1, 2)] == [False, True]
    waiting = _point(sec_model, _label(table, "derived", 7, 2))
    assert [waiting.cover_open(t, _cover(waiting, "cancer")) for t in (0, 1)] == [0.0, 1.0]
    assert [waiting.reduction_factor(t) for t in (9, 10)] == [0.5, 1.0]
    discount = _point(sec_model, _label(table, "derived", 10, 11))
    assert [discount.prem_discount_factor(t) for t in (0, 1)] == [0.95, 1.0]
    paid = _point(sec_model, _label(table, "derived", 1, 240))
    assert paid.premiums(0) == 0.0 and paid.pols_pay(0) > 0.0
    assert paid.waiver_rate(0) == 0.0 and paid.pols_waiver_entry(0) == 0.0
    assert paid.lapse_rate(0) == paid.lapse_param("ultimate_rate") == float(
        paid.data.lapse_table_array()[paid.lapse_basis_code(), 2])
    at_end = _point(sec_model, _label(table, "derived", 1, 1200))
    assert at_end.proj_len() == 1
    assert at_end.pols_maturity(0) == at_end.pols_if(0) > 0.0
    del utero, waiting, discount, paid, at_end
    _release_all(sec_model)


# The S point the claims' total test and the sums' test read on: the anchor, whose twin pays
# every kind in some month of its cover, the void and the module's among them, but the
# maturity, nil at the terminal 계약해당일, and is born in its sixth month.
ALONE_POINT = 1


# ---------------------------------------------------------------------------
# K14: the state read, not recomputed
#
# Each opening-state column is history: set at the valuation date by everything the
# policy met before it, on the tables and References then in force.  A model that
# recomputed a column from today's would pass the splice, since S and the splice recompute
# alike.  So rows are read from S on tables of their own, and under a Reference of their
# own, and projected on today's (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.7,
# *Measurements*, K14): the anchor at 200 with the 계약자's disability ratio at 1.0, which
# moves the waived strand and the paying one; the anchor at 360 with the four diagnosis
# incidences doubled, which moves the four ledgers and both strands, the child's waiver
# reading three of them; and the point issued at 30 at 24 with the per-stay cap at half,
# under the cap's formula limb, which moves the cap alone.  Each is (S point, month): (the
# input tables' edits, the References).
HISTORY = {
    (1, 200): ({BASIS: _basis_set("payer_disab_ratio", 1.0)}, {}),
    (1, 360): ({INC: lambda t: t.assign(rate=t["rate"].where(
        ~t["cause"].isin(CAUSES), 2.0 * t["rate"]))}, {}),
    (8, 24): ({BASIS: _basis_set("hosp_cap_factor", 0.5)}, CAP_REFS),
}

# The columns each history moves, and the cells that read each column.
MOVED = {(1, 200): ("policy_count", "pols_waived_init"),
         (1, 360): ("policy_count", "pols_waived_init", *LEDGERS),
         (8, 24): ("surr_chg_cap_pp_init",)}
# The cap's readers whose values move with it on a point in force: the run-off, the
# account where it takes its gross, the death and maturity claims on it, the acquisition
# cost and the initial commission, and the cash flows and reports on them.  The expenses
# and the commissions read the acquisition cost and the initial commission times the
# month's new business, 0 on a point in force, and do not move.
CAP_READERS = frozenset({"surr_chg_cap_pp", "surr_chg_pp", "av_pp", "acq_cost_pp",
                         "comm_init_pp", "acq_cost_months", "claims", "net_cf",
                         "result_cf", "result_val"})


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """The K14 rows of :data:`HISTORY`, each read from S on its own tables and under its
    own References, and the model reading them on today's.  Returns ``(model, {(s_point,
    month): label}, {(s_point, month): state today})``, the last S's state at the same
    month on today's tables and References, the columns a model that recomputed them would
    hold."""
    root = tmp_path_factory.mktemp("history")
    rows, today = [], {}
    shipped = mx.read_model(model_path(TWIN), name=_name("history_today"))
    try:
        for (s_point, month), (edits, refs) in HISTORY.items():
            for ref, value in refs.items():
                setattr(shipped.Projection, ref, value)
            point = _point(shipped, s_point)
            today[(s_point, month)] = {c: f(point, month)
                                       for c, f in SPEC.state.items()}
            _release_all(shipped)
            for ref in refs:
                setattr(shipped.Projection, ref, SHIPPED_REFS[ref])
            folder = temp_inputs(root / f"s_{s_point}_{month}", model_path(TWIN),
                                 edits=edits)
            s = mx.read_model(folder, name=_name("history_s"))
            try:
                for ref, value in refs.items():
                    setattr(s.Projection, ref, value)
                table, companions = build_sec_table(_spec(derived=[(s_point, month)]), s)
                assert companions == {}
            finally:
                _release_all(s)
                s.close()
            built = table.set_index("point_id")
            rows.append(built[built["row_kind"] == "derived"])
    finally:
        _release_all(shipped)
        shipped.close()
    committed = _committed()
    labels = {}
    extra = []
    for number, (row, built) in enumerate(zip(HISTORY, rows)):
        label = committed.index.max() + 1 + number
        labels[row] = label
        extra.append(built.set_axis(pd.Index([label], name="point_id")).assign(
            policy_id=f"CH-K14-{number + 1}", source_refs="history"))
    folder = _sec_inputs(root / "sec", pd.concat([committed, *extra]))
    model = mx.read_model(folder, name=_name("history"))
    try:
        yield model, labels, today
    finally:
        _release_all(model)
        model.close()


class TestHistory:
    def test_each_column_is_read_by_value_and_in_each_of_its_readers(self, history):
        """Each opening-state column is read as the row holds it, and each reader reads it,
        on today's tables (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.10, *Review and
        rework*, finding 1).

        On each row of :data:`HISTORY`: the paying strand opens at ``policy_count``, in
        ``pols_pay``, in ``pols_pay_at`` at ``BEF_NB``, in the count on the books and in the
        premium of the first month, which reads the paying strand alone; the waived strand
        opens at ``pols_waived_init``, in ``pols_waived`` and ``pols_waived_at``, and the two
        make the count at ``BEF_NB``, ``pols_if_init()`` and the month's voids and deaths;
        each ledger opens at its column, in ``frac_open``, and the diagnoses, the surgeries
        and the claim count of the first month read it, each as its formula forms it from the
        ledger, bit for bit; and the cap is ``surr_chg_cap_pp_init``, read by the run-off,
        the acquisition cost and the initial commission.  Each column the history moves
        (:data:`MOVED`) differs from what S carries at the same month on today's tables
        and References, so a model that recomputed it would fail; and every check closes on
        each row.
        """
        model, labels, today = history
        table = model.Data.model_point_table()
        for row, label in labels.items():
            p = _point(model, label)
            count, waived = p.policy_count(), p.pols_waived_init()
            assert count == float(table.at[label, "policy_count"])
            assert waived == float(table.at[label, "pols_waived_init"])
            assert p.pols_pay(0) == count == p.pols_pay_at(0, _code(p, "BEF_NB"))
            assert p.pols_waived(0) == waived == p.pols_waived_at(0, _code(p, "BEF_NB"))
            assert p.pols_if_at(0, _code(p, "BEF_NB")) == count + waived
            assert p.pols_on_books() == count + waived == p.pols_if_init()
            assert p.premiums(0) == p.premium_mth_pp(0) * p.prem_discount_factor(0) * count
            assert p.pols_death(0) == ((count + waived) - p.pols_void(0)) * p.mort_rate_mth(0)
            for cause, column in zip(CAUSES, LEDGERS):
                assert p.frac_open(0, _cause(p, cause)) == float(table.at[label, column]), (
                    row, cause)
            diagnosis = 0.0
            for cause in CAUSES:
                diagnosis += (p.sum_assured(_cover(p, cause))
                              * p.inc_rate_mth(0, _cause(p, cause))
                              * p.frac_open(0, _cause(p, cause))
                              * p.cover_open(0, _cover(p, cause)))
            assert p.benefit_pp(0, _code(p, "DIAGNOSIS")) == (
                diagnosis * p.reduction_factor(0)), row
            surgery = 0.0
            for cause in ("cancer", "cerebral", "cardiac"):
                surgery += (p.basis_param("surgery_rate_" + cause)
                            * p.inc_rate_mth(0, _cause(p, cause))
                            * p.frac_open(0, _cause(p, cause))
                            * p.cover_open(0, _cover(p, cause)))
            assert p.benefit_pp(0, _code(p, "SURGERY")) == (
                p.sum_assured(_cover(p, "surgery")) * surgery), row
            assert p.born(0) and p.in_cover(0), row
            events = (p.inc_rate_mth(0, _cause(p, "disability"))
                      + p.inc_rate_mth(0, _cause(p, "disease_disab")))
            for cause in CAUSES:
                events += (p.inc_rate_mth(0, _cause(p, cause))
                           * p.frac_open(0, _cause(p, cause))
                           * p.cover_open(0, _cover(p, cause)))
            events += (p.inc_rate_mth(0, _cause(p, "fracture"))
                       + p.inc_rate_mth(0, _cause(p, "burn"))
                       + p.inc_rate_mth(0, _cause(p, "liability")))
            assert p.claim_count_pp(0) == events, row
            cap = p.surr_chg_cap_pp_init()
            assert cap == float(table.at[label, "surr_chg_cap_pp_init"])
            assert p.surr_chg_cap_pp() == cap
            n = p.surr_chg_period()
            for t in (0, 1):
                x = 1.0 - p.duration_mth(t) / n
                assert p.surr_chg_pp(t) == cap * max(0.0, x), (row, t)
            assert p.acq_cost_pp() == p.acq_cost_ratio * cap
            assert p.comm_init_pp() == p.comm_init_share * p.acq_cost_pp()
            for column in MOVED[row]:
                mine = float(table.at[label, column])
                assert mine != today[row][column], (row, column, mine)
            failed = [c for c in CHECK_CELLS if p.cells[c]() is not True]
            assert not failed, (row, failed)
            del p
            _release(model, _key(model, label))

    def test_the_cap_fixed_at_issue_moves_its_readers_and_nothing_else(self, history):
        """The cap fixed at issue is read by every cell that reads it, and by nothing else
        (§6.7, *Decided* 2; K14).

        The point issued at 30 at 24, read from S with the per-stay cap at half under the
        cap's formula limb, carries a cap of ₩1,033,953.93 where the committed row at the
        same month, read under the formula limb on today's tables, carries ₩1,156,135.75
        (KRLIB-SEC-PLAN.md §6.7, *Measurements*, K14): the per-stay cap moves the first
        year's hospital benefit, which the formula reads, and nothing the counts or the
        ledgers read.  So the two rows hold the same strands and ledgers, and differ in the
        cap alone: projected on today's tables, each cell that reads the cap, the run-off,
        the account where it takes its gross, the death and maturity claims on it, the
        acquisition cost and the initial commission, the cash flows and the checks'
        residuals on them, differs in some month, and every other cell agrees bit for bit at
        every argument the full sweep caches.  A model that read the cap in one reader alone,
        or recomputed it, fails one or the other.  The expenses and the commissions read
        the cap through the acquisition cost and the initial commission times the month's
        new business, none on a point in force, and agree.
        """
        model, labels, _ = history
        table = model.Data.model_point_table()
        mine = _point(model, labels[(8, 24)])
        (base_label,) = table.index[(table["source_policy_id"] == "CH-KR-0008")
                                    & (table["source_mth"] == 24)
                                    & (table["source_refs"]
                                       == "surr_chg_cap_months 100.0")].tolist()
        base = _point(model, base_label)
        for column in ("policy_count", "pols_waived_init", *LEDGERS):
            assert table.at[labels[(8, 24)], column] == table.at[base_label, column], column
        assert mine.surr_chg_cap_pp() < base.surr_chg_cap_pp()
        for p in (mine, base):
            sweep(p)
            full_sweep(p)
            SPEC.c4_also(p)
        assert twin_mismatches(base, mine, exempt=TWIN_EXEMPT_DEFAULT | CAP_READERS
                               | {"surr_chg_cap_pp_init", "policy_id", "point_id",
                                  "check_net_cf_resid"}, rtol=0.0, atol=0.0) == []
        moved = set()
        for name in CAP_READERS:
            for args in _cached_args(base.cells[name]):
                a, b = base.cells[name](*args), mine.cells[name](*args)
                if isinstance(a, pd.DataFrame):
                    if not a.equals(b):
                        moved.add(name)
                elif a != b:
                    moved.add(name)
        unmoved = sorted(CAP_READERS - moved)
        assert not unmoved, f"cells that read the cap and did not move: {unmoved}"
        assert mine.claims(0, _code(mine, "DEATH")) < base.claims(0, _code(base, "DEATH"))
        del mine, base
        _release_all(model)


# Each code the contract takes and its members, every member of which a committed point
# holds, so that the committed pass projects it, every check True (KRLIB-SEC-PLAN.md
# §6.10, *Review and rework*, finding 3: a menu member no test accepts).  And the
# contract's menus of numbers, the 만기 ladder and the 납입기간s, every member of which
# projects on a point of its own in the next test.
MENUS = {"sex": ("M", "F"), "payer_sex": ("M", "F"), "cv_form": ("std", "susp", "graded"),
         "lapse_basis": ("loglinear", "disclosed", "flat"), "foetal": (0, 1),
         "waiver_child": (0, 1), "waiver_payer": (0, 1), "broad_def": (0, 1)}
LADDER = (10, 20, 30, 80, 90, 100, 110)
PAYMENT_TERMS = (10, 15, 20, 25, 30)


def test_every_menu_member_is_a_committed_point_that_projects(committed):
    """Each member of each code the contract takes is a committed point's, and projects
    with every check True, so that ``Data``'s codes refuse no member the contract sells
    (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 3).

    ``MALFORMED`` refuses a value outside each code; this holds every value on it: both
    sexes of each life, the three surrender forms, the three lapse bases, and each flag off
    and on, each on a point the committed pass swept.
    """
    table = _committed()
    for column, members in MENUS.items():
        assert set(table[column]) == set(members), column
        for member in members:
            held = table.index[table[column] == member].tolist()
            assert held, (column, member)
            for label in held:
                checks = committed[label]["checks"]
                assert checks and all(v is True for v in checks.values()), (column, label)


@pytest.mark.parametrize("grid", GRIDS)
def test_every_term_and_payment_term_of_the_contract_projects(tmp_path, grid):
    """Each 만기 on the ladder and each 납입기간 on the menu projects, every check True
    (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 3; §6.7, *Decided* 8).

    ``Data`` refuses a term off the 만기 ladder, 10 to 110, and a 납입기간 off its menu, 10
    to 30 years, or past the cover (:data:`MALFORMED`); the committed points hold 30, 100 and
    110, and 20 and 30.  Each other member is a twin of its own here: the anchor's,
    issued at 0 in utero, at each term with a 10년납, which every term admits, and at the
    100세만기 with each 납입기간; and a point issued at 0 at a 10세만기 paying its whole
    cover, the shortest frame the contract issues, 121 months.  By default the members the
    committed points lack at the shortest frames, 10세만기 and 20세만기, and the 15년납 and
    the 25년납 at the 30세만기; with the full grid every member at the 100세만기 and every
    term with a 10년납.
    """
    committed = _committed()
    anchor = committed.loc[[1]]
    if grid == "core":
        cases = [(10, 10), (20, 10), (30, 15), (30, 25)]
    else:
        cases = sorted({*((term, 10) for term in LADDER),
                        *((100, years) for years in PAYMENT_TERMS)})
    rows = []
    for number, (term, years) in enumerate(cases):
        rows.append(anchor.assign(term_age=term, prem_period_years=years,
                                  policy_id=f"CH-MENU-{number}").set_axis(
            pd.Index([100 + number], name="point_id")))
    model = mx.read_model(_sec_inputs(tmp_path, pd.concat([committed, *rows])),
                          name=_name("menus"))
    try:
        for number, (term, years) in enumerate(cases):
            p = _point(model, 100 + number)
            assert p.proj_len() == 12 * term + 1, (term, years)
            assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), (term, years)
            failed = [c for c in CHECK_CELLS if p.cells[c]() is not True]
            assert not failed, (term, years, failed)
            del p
            _release(model, _key(model, 100 + number))
    finally:
        _release_all(model)
        model.close()


def _interface_edges():
    """The edges test's edit of the committed table, and the labels of the rows it edits,
    the point counting no policy and the point issued at the horizon among them
    (:func:`test_the_edges_of_the_in_force_interface_are_accepted`): ``(edit, labels)``."""
    committed = _committed()
    zero = _label(committed, "derived", 1, 1020)
    whole = _label(committed, "derived", 1, 83)
    future = _label(committed, "future", 1, -13)
    carve = _label(committed, "derived", 10, 11)
    born = _label(committed, "derived", 1, 5)
    edges = {
        2: _then(_set("premium_mth", [2], math.nextafter(0.0, 1.0)),
                 *[_set(c, [2], 0.0) for c in AMOUNTS],
                 _set("cv_floor_ratio", [2], 0.0), _set("prem_discount_rate", [2], 1.0),
                 _set("prem_discount_mths", [2], 12)),
        4: _then(_set("cv_floor_ratio", [4], 1.0), _set("prem_discount_rate", [4], 0.0)),
        8: _then(_set("issue_age", [8], 30), _set("payer_age", [8], 20),
                 _set("waiver_payer", [8], 1)),
        6: _then(_set("birth_month", [6], 6), _set("payer_age", [6], 47)),
        9: _set("prem_period_years", [9], 30),
        7: _set("waiting_mths", [7], 3),
        whole: _then(*[_set(c, [whole], 0.0) for c in LEDGERS[:2]],
                     *[_set(c, [whole], 1.0) for c in LEDGERS[2:]],
                     _set("surr_chg_cap_pp_init", [whole], 0.0)),
        carve: _then(_set("duration_mth", [carve], 18),
                     _set("pols_waived_init", [carve], 1e-9)),
        born: _then(_set("duration_mth", [born], 6),
                    *[_set(c, [born], 0.999) for c in LEDGERS]),
    }

    def edit(table):
        for each in edges.values():
            table = each(table)
        table = _then(_set("policy_count", [zero], 0.0),
                      _set("pols_waived_init", [zero], 0.0))(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        return _set("duration_mth", [future], -120.0)(table)

    return edit, (*edges, zero, future)


def test_the_edges_of_the_in_force_interface_are_accepted(tmp_path):
    """A zero count, whole numbers in any type, the horizon, each range's edge and each
    contract bound at its edge are read, and each such point projects.

    A count of 0 with no policy waived is a point that projects zeros, here the anchor at
    1,020; ``83.0`` is a whole number of months, read back as the int the policy clock
    counts in; a policy issued 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits, and ``2**53 - 1`` is a
    ``duration_mth`` the table reads, refused only by the frame.  Each state rule at its
    edge month is read one month past it (:data:`MALFORMED` refuses it at the edge): the
    30년납 태아 point, its child's waiver alone, waived a month past the carve-out's end, 18,
    and the anchor's ledgers drained a month past the birth, 6.  Each range's edge is read
    too, as one float past it is refused (:data:`MALFORMED`; JPLIB-SEC-PLAN.md §4, *Settled
    by Medical's E step*): a premium of the least positive float, amounts and the mortality
    factor of 0, a floor ratio and a discount of 0 and of 1, the 1회한 ledgers at 0 and at
    1, a cap of 0, a 면책기간 at 보험나이 15, and a 납입기간 of all of a 30-year cover; and
    the contract's bounds at their edges, an issue age of 30 on the 30세만기, impossible, so
    on the 100세만기, a birth month of 6, a 계약자 of 20 and of 47.  Each such point
    projects, every number finite and every check True.
    """
    edit, edited = _interface_edges()
    committed = _committed()
    zero = _label(committed, "derived", 1, 1020)
    whole = _label(committed, "derived", 1, 83)
    future = _label(committed, "future", 1, -13)
    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, zero).result_cf()
        assert (df == 0.0).all().all()
        p = _point(model, whole)
        assert p.duration_mth(0) == 83 and type(p.duration_mth(0)) is int
        q = _point(model, future)
        assert (q.t_entry(), q.proj_len()) == (120, 1321)
        assert q.pols_new_biz(120) == 1.0
        assert _point(model, 9).prem_period_years() == 30
        for label in edited:
            x = _point(model, label)
            assert np.isfinite(x.result_cf().to_numpy(dtype=float)).all(), label
            failed = [c for c in CHECK_CELLS if x.cells[c]() is not True]
            assert not failed, (label, failed)
            del x
            _release(model, _key(model, label))
        del p, q
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path / "big", _set("duration_mth", [whole], 2 ** 53 - 1))
    try:
        assert model.Data.model_point_table().at[whole, "duration_mth"] == 2 ** 53 - 1
        with pytest.raises(Exception) as excinfo:
            _point(model, whole).proj_len()
        assert "is past the end of the frame" in _raised(excinfo.value)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The extract, the page, the runner and the docstrings


def _plain_extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    return _extract().drop(columns=list(generated_columns(SPEC)))


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(committed, tmp_path,
                                                                 grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed, every point projects what the
    committed pass recorded, in each report, to 1e-12: by default the core's points, and
    every point on the full grid.  On every shipped row in force ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.
    """
    extract = _plain_extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    model = mx.read_model(_sec_inputs(tmp_path, extract), name=_name("extract"))
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    try:
        table = model.Data.model_point_table()
        assert list(table.index) == list(EXTRACT_LABELS)
        for label in _committed().index:
            if not _on_grid(grid, label):
                continue
            mine = _point(model, relabel[label])
            for report in REPORTS:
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

    The four columns that record where the generator took each shipped row from are read
    by no cell and no check: an extract without them reads and projects, and
    ``model-sec.md`` names each.  ``run_sec.py`` reads ``policy_id`` and the generator's
    columns where the table carries them.  ``Child_KR_S``'s table has no note column.
    """
    unread = generated_columns(SPEC)
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    for column in unread:
        assert f"`{column}`" in page, column
    table = _committed().drop(columns=list(unread))
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("unread"))
    try:
        assert not set(unread) & set(model.Data.model_point_table().columns)
        assert len(_point(model, CORE_POINTS[0]).result_cf()) == 2
    finally:
        _release_all(model)
        model.close()


HEADER = ("Child_KR_SEC - eorini boheom (children's insurance), KRW, monthly grid, boheom "
          "nai, t = 0 the valuation date")
ANCHOR = ("sex M, taea gaip (written in utero), birth at policy month 5, to boheom nai 100, "
          "20-year pay, premium 28,000 KRW a month, napip myeonje on: child + gyeyakja "
          "(M33, man nai), pyojunhyeong (standard surrender value)")


def test_run_sec_prints_a_point(sec_model, committed):
    """The runner prints one point, saying where it came from (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "eorini boheom", the 태아가입 "taea gaip", the waivers "napip myeonje", the
    계약자 "gyeyakja", the end of cover "gyeyak haedangil", the age basis "boheom nai" and
    "man nai", amounts in KRW, as ``run.py`` prints ``Child_KR_S``.  The numbers are the
    model's.  The anchor cell, the runner's default, with its lines at the valuation date,
    each asserted whole, and its first twelve rows of cash flows and counts, the committed
    pass's; the anchor in force 240 months, at 보험나이 20 and 만나이 19, its child born in
    its fifth policy month, with its opening state, both strands, the four ledgers and the
    cap; and the point issued 13 months on.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER, f"model point 1: CH-KR-0001 (S's CH-KR-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 1201 months from the valuation date (t = 0..1200); the frame ends at "
        "the gyeyak haedangil, policy month 1200"]
    frames = committed[1]["frames"]
    assert frames["result_cf"].head(12).round(2).to_string() in out
    assert frames["result_pols"].head(12).round(6).to_string() in out
    table = sec_model.Data.model_point_table()
    late = _label(table, "derived", 1, 240)
    p = _point(sec_model, late)
    lines = _run_sec(runner, str(late)).splitlines()
    assert lines[:5] == [
        HEADER, f"model point {late}: CH-KR-0001-M240 (S's CH-KR-0001 at its month 240) - "
                f"{ANCHOR}",
        f"at the valuation date: in force 240 months: policy year 21, boheom nai 20, man "
        f"nai 19, {p.pols_if(0):.6f} in force",
        "proj_len = 961 months from the valuation date (t = 0..960); the frame ends at "
        "the gyeyak haedangil, policy month 1200",
        f"opening state: paying {p.policy_count():.6f} and waived "
        f"{p.pols_waived_init():.6f} (napip myeonje); choecho 1hoehan ledgers open: cancer "
        f"{p.frac_open_cancer_init():.6f}, yusaam {p.frac_open_minor_cancer_init():.6f}, "
        f"cerebral {p.frac_open_cerebral_init():.6f}, cardiac "
        f"{p.frac_open_cardiac_init():.6f}; pyojun haeyak gongjeaek "
        f"{p.surr_chg_cap_pp_init():,.2f} KRW"]
    del p
    _release_all(sec_model)
    future = _label(table, "future", 1, -13)
    assert _run_sec(runner, str(future)).splitlines()[2] == (
        "at the valuation date: to be issued at t = 13, 13 months after the valuation date")


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_the_block(committed, tmp_path, grid):
    """The runner prints the block (D8): a line for each point, in table order, its first
    twelve rows, which must be the points' frames summed row by row, as the committed pass
    recorded them, and those frames summed into projection years, each year's count the one
    in force in its first month.

    By default the runner runs beside a copy of the inputs holding the core's points,
    :data:`CORE_POINTS`, the block's kinds, points in force, a point issued later and a
    terminal 계약해당일 a month on; with the full grid it runs the shipped block, all 30
    points.
    """
    table = _committed()
    if grid == "core":
        table = table.loc[list(CORE_POINTS)]
        folder = _sec_inputs(tmp_path, table)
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


# run_sec.py run as though it sat at /m/products/child, in a products/ folder whose parent
# carries no build tool: the source compiled under that name, so that its own __file__ is
# it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/child/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library, and at
    stage ``"E"`` inside one, saying the model has no ``sample_sec.py``.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changes nothing in it.  A
    product directory taken out of its library has no tool above it: beside a copy of the
    model and its inputs, and in a ``products/`` folder whose parent carries no tool, each
    exits nonzero having printed nothing, and says why.  In its library at stage ``"E"``
    the tool stops, the model having no ``sample_sec.py`` until its C step brings one.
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
    sample = model_path(SEC).parent / "sample_sec.py"
    if not sample.is_file():
        done = _run_sec(runner, "1", "--cython", check=False)
        stderr = done.stderr.decode(errors="replace")
        assert done.returncode != 0 and done.stdout == b"", stderr
        assert f"no sample {sample}" in stderr, stderr
        assert "the build failed; build_sec_cy.py printed why" in stderr, stderr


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
    outside the parentheses of the column, ``frac_open`` of ``frac_open(t, cause)``.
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


# What only Child_KR_S's docstrings may say: a reference into its Spaces, which the SEC pages
# would link to the wrong model; its clock, t counting policy months from issue and t = 0
# the first projected month; and its policy year and age read off t.
STALE = re.compile(r"~\.Child_KR_S\.|``t`` counts \*\*policy months\*\*"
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
    """The docstrings say what this model is, and none says what only Child_KR_S is.

    Whitespace is collapsed first, so that a phrase split across a line break still
    matches.  The Projection docstring names the valuation date, BasicTerm_SE, the policy
    clock, the SEC table and the terminal 계약해당일.  The symbol map in it maps every cell
    running in force adds, which are exactly the cells ``Child_KR_S`` lacks, and names
    nothing the model lacks.  The cells ``Child_KR_S`` has and this model drops are its
    pricing diagnostics, and no others (§6.7, *Decided* 1).  No row of a simple table in
    any docstring puts text between two of its columns.  And no docstring says what
    :data:`STALE` matches.
    """
    s = mx.read_model(model_path(TWIN), name=_name("doc_s"))
    try:
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE,
                       "계약해당일"):
            assert phrase in flat["Projection"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s.Projection.cells))
        assert DROPPED == set(s.Projection.cells) - set(sec_model.Projection.cells)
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
        assert not stale, f"docstrings that describe Child_KR_S: {stale}"
    finally:
        s.close()


def test_the_sec_model_reads_the_s_tables_in_place(sec_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's
    with ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a table
    reaches both models, and the two can never drift apart.
    """
    s = mx.read_model(model_path(TWIN), name=_name("tables_s"))
    try:
        assert sec_model.Data.input_dir() == s.Data.input_dir()
        files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE}
    finally:
        s.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """``model_point_table_sec.csv`` is what Child_KR_S and its table generate today (T6).

    Every row and column of it, the text cells and the opening state included:
    ``kr_sec_support.check_generated`` rebuilds it from S as it stands, writes it as the
    generator writes it, and compares the text, so that a change to S or to its table that
    the committed input does not follow fails here, and ``python tools/gen_sec_points.py
    Child_KR_SEC --check`` says the same from the command line.  It reads S afresh, and
    runs alone.
    """
    assert check_generated(SEC) == []


# ---------------------------------------------------------------------------
# The representation: what the C step changed, held in modelx
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers, the incidence formed at every whole 만나이
# and the log-linear lapse at every policy month of the 납입기간 (USLIB-SEC-PLAN.md R5-R8);
# a timing, a kind, a cause, a cover and the 태아 module's two terms are int codes, and the
# claims total is a code of its own, ALL (R9, R12); the five sums Child_KR_S takes with
# Python's sum and this model keeps, the claims total, the benefit cost, the risk premium
# and two residuals, are written out as the loop sum runs; and Child_KR_S's cells of a
# text or a float parameter are kept as engine cells, which no compiled cell calls (R14).
# These tests hold the representation in modelx, with no compiler, in seconds: the
# compiled section after the fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  Each of the five sums adds its terms as Child_KR_S's sum() does, written out, so it
# is S's bits only where sum() compensates.  Python 3.11's sum() adds left to right, and
# there S's sums part from these in their last bits in many months: the bit tests hold the
# rest and skip the bits there, with this reason.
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


def _float_key(x):
    """The int64 whose bits are ``x``'s: consecutive floats of one sign, consecutive
    ints."""
    return struct.unpack(">q", struct.pack(">d", x))[0]


def _key_float(k):
    """The float whose bits are the int64 ``k`` (:func:`_float_key`)."""
    return struct.unpack(">d", struct.pack(">q", k))[0]


def _least_reaching(f, target, low, high):
    """The least float ``x`` from ``low`` to ``high`` with ``f(x) >= target``, ``f`` rising,
    found by halving the floats between them, ``f(low) < target <= f(high)``."""
    a, b = _float_key(low), _float_key(high)
    assert f(_key_float(a)) < target <= f(_key_float(b)), (low, high, target)
    while b - a > 1:
        mid = (a + b) // 2
        if f(_key_float(mid)) >= target:
            b = mid
        else:
            a = mid
    return _key_float(b)


# The row on which the claims total's order shows, of the test's own making, since none of
# the committed points shows it: no month of theirs, 28,205 in all, has a total that the
# compensated loop gives apart in S's order and reversed (M8).  It is the committed row of
# S point 5, the graded 미지급형 point, restated in force at policy month 264, at t = 0,
# its sums assured set so that the 후유장해 claim is a float B with an even last bit, the
# diagnosis claim exactly half an ulp of B, the tie, and the death and lapse claims each
# under half an ulp of the tie and together over it, every other kind 0: in S's order the
# tie and both exits are carried in the compensation, which rounds them to the tie, and the
# total rounds to B, to even; reversed, the two exits add to more than half an ulp of the
# tie first, and the total rounds up, B's next float (:func:`_order_row`).
ORDER_ROW = ("derived", 5, 264)


def _order_row(model):
    """The committed row of :data:`ORDER_ROW` with its sums assured set as the data comment
    says, each a value the table holds as written (:func:`_read_back`), whatever pandas'
    parser, from the claims' factors read on ``model``, the committed model, at ``t = 0``;
    and its label.  ``(row, label)``."""
    label = _label(_committed(), *ORDER_ROW)
    p = _point(model, label)
    death, lapse = p.claims(0, _code(p, "DEATH")), p.claims(0, _code(p, "LAPSE"))
    count, reduced = p.pols_if(0), p.reduction_factor(0)
    severity = p.data.disab_severity()
    injury = p.inc_rate_mth(0, _cause(p, "disability"))
    cancer = [p.inc_rate_mth(0, _cause(p, "cancer")), p.frac_open(0, _cause(p, "cancer")),
              p.cover_open(0, _cover(p, "cancer"))]
    minor = [p.inc_rate_mth(0, _cause(p, "minor_cancer")),
             p.frac_open(0, _cause(p, "minor_cancer")),
             p.cover_open(0, _cover(p, "minor_cancer"))]
    del p
    _release(model, _key(model, label))
    k = math.floor(math.log2(death + lapse))
    assert max(death, lapse) < 2.0 ** k < death + lapse, (death, lapse)
    big, tie = 2.0 ** (k + 106), 2.0 ** (k + 53)

    def disability(v):
        return (((v * severity) * injury) + 0.0) * count

    sa_disability = 1.5 * big / (severity * injury * count)
    while not (big <= disability(sa_disability) < 2.0 * big
               and _float_key(disability(sa_disability)) % 2 == 0
               and _read_back(sa_disability) == sa_disability):
        sa_disability = math.nextafter(sa_disability, math.inf)

    def outer(y):
        return (y * reduced) * count

    scale = reduced * count
    y = _least_reaching(outer, tie, tie / scale / 2, tie / scale * 2)
    assert outer(y) == tie, (outer(y), tie)

    def first(v):
        return ((v * cancer[0]) * cancer[1]) * cancer[2]

    scale = math.prod(cancer)
    sa_cancer = math.nextafter(_least_reaching(first, y, y / scale / 2, y / scale * 2),
                               -math.inf)
    while _read_back(sa_cancer) != sa_cancer:
        sa_cancer = math.nextafter(sa_cancer, -math.inf)
    a = first(sa_cancer)

    def diagnosis(v):
        return (((0.0 + a) + ((v * minor[0]) * minor[1]) * minor[2]) + 0.0) + 0.0

    scale = math.prod(minor)
    sa_minor = _least_reaching(diagnosis, y, (y - a) / scale / 4, (y - a) / scale * 4)
    while _read_back(sa_minor) != sa_minor:
        sa_minor = math.nextafter(sa_minor, math.inf)
        assert diagnosis(sa_minor) == y, "no float the table holds gives the tie"
    covers = {f"sa_{cover}": 0.0 for cover in COVERS}
    covers.update(sa_disability=sa_disability, sa_cancer=sa_cancer,
                  sa_minor_cancer=sa_minor)
    return _committed().loc[[label]].assign(**covers, hosp_daily=0.0), label


# The row on which the benefit cost's order shows, of the test's own making as ORDER_ROW is:
# the same committed row at t = 0, its sums assured set so that the 후유장해 benefit per
# policy is a float B with an even last bit, the diagnosis benefit exactly half an ulp of
# B, the tie, and the surgery and hospital benefits each three quarters of a won, under
# half an ulp of the tie and together over it, every other benefit 0: in S's order the
# total rounds to B, to even, and reversed to B's next float (_benefit_order_row).  None
# of the committed points and none of the splice grid's rows shows the order of any total
# of the model's, the claims', the benefit cost's, the risk premium's, the exit identity's
# or the gate's (M8, every month of the committed points and the full grid searched, S's
# order against the reverse), so the tests make the rows where each can show: the claims
# total's (ORDER_ROW), the benefit cost's here, and the risk premium's on a row of M8's
# review's making (RISK_ORDER_COLUMNS), where eleven months each pay one small benefit and
# the twelfth a large one beside it.  The exit identity's order was searched for on rows
# of the review's making too, and none shows it: each month's exits, added to the count the
# frame opens on, are counts of one magnitude, which sum within a few ulps of that count on
# every frame; and the gate's terms are each 0 before the birth, which no order shows.
def _benefit_order_row(model):
    """The committed row of :data:`ORDER_ROW` with its sums assured set as the comment
    above :func:`_benefit_order_row` says, each a value the table holds as written, from
    the benefits' factors read on ``model``, the committed model, at ``t = 0``; and its
    label.  ``(row, label)``."""
    label = _label(_committed(), *ORDER_ROW)
    p = _point(model, label)
    reduced, severity = p.reduction_factor(0), p.data.disab_severity()
    injury = p.inc_rate_mth(0, _cause(p, "disability"))
    cancer = [p.inc_rate_mth(0, _cause(p, "cancer")), p.frac_open(0, _cause(p, "cancer")),
              p.cover_open(0, _cover(p, "cancer"))]
    minor = [p.inc_rate_mth(0, _cause(p, "minor_cancer")),
             p.frac_open(0, _cause(p, "minor_cancer")),
             p.cover_open(0, _cover(p, "minor_cancer"))]
    surgery = 0.0
    for name in ("cancer", "cerebral", "cardiac"):
        rate = p.data.cells[f"surgery_rate_{name}"]()
        surgery += (((rate * p.inc_rate_mth(0, _cause(p, name)))
                     * p.frac_open(0, _cause(p, name))) * p.cover_open(0, _cover(p, name)))
    days = (p.inc_rate(0, _cause(p, "hosp_acc"))
            + p.inc_rate(0, _cause(p, "hosp_dis"))) / 12.0
    cap = p.data.hosp_cap_factor()
    del p
    _release(model, _key(model, label))
    big, tie = 2.0 ** 106, 2.0 ** 53

    def disability(v):
        return ((v * severity) * injury) + 0.0

    sa_disability = 1.5 * big / (severity * injury)
    while not (big <= disability(sa_disability) < 2.0 * big
               and _float_key(disability(sa_disability)) % 2 == 0
               and _read_back(sa_disability) == sa_disability):
        sa_disability = math.nextafter(sa_disability, math.inf)
    y = _least_reaching(lambda y: y * reduced, tie, tie / reduced / 2, tie / reduced * 2)
    assert y * reduced == tie, (y, tie)

    def first(v):
        return ((v * cancer[0]) * cancer[1]) * cancer[2]

    scale = math.prod(cancer)
    sa_cancer = math.nextafter(_least_reaching(first, y, y / scale / 2, y / scale * 2),
                               -math.inf)
    while _read_back(sa_cancer) != sa_cancer:
        sa_cancer = math.nextafter(sa_cancer, -math.inf)
    a = first(sa_cancer)

    def diagnosis(v):
        return (((0.0 + a) + ((v * minor[0]) * minor[1]) * minor[2]) + 0.0) + 0.0

    scale = math.prod(minor)
    sa_minor = _least_reaching(diagnosis, y, (y - a) / scale / 4, (y - a) / scale * 4)
    while _read_back(sa_minor) != sa_minor:
        sa_minor = math.nextafter(sa_minor, math.inf)
        assert diagnosis(sa_minor) == y, "no float the table holds gives the tie"
    sa_surgery = _held(0.75 / surgery, lambda v: True)
    hosp_daily = _held(0.75 / (days * cap), lambda v: True)
    assert all(0.5 < x < 1.0 for x in (sa_surgery * surgery, (hosp_daily * days) * cap))
    covers = {f"sa_{cover}": 0.0 for cover in COVERS}
    covers.update(sa_disability=sa_disability, sa_cancer=sa_cancer,
                  sa_minor_cancer=sa_minor, sa_surgery=sa_surgery)
    return _committed().loc[[label]].assign(**covers, hosp_daily=hosp_daily), label


# The row on which the risk premium's order shows, of M8's review's making (finding 2), as
# the columns it changes on S point 7's twin, issued at 보험나이 15 so that a 면책기간 is
# admitted: its 면책기간 11 months and its 감액 off, every sum assured 0 but the cancer one,
# and its 입원일당.  Months 0 to 10 each pay the 입원일당 alone, X, the same float each
# month, the 만나이 15 all year and the cancer cover closed; month 11 pays the cancer
# diagnosis besides, the benefit cost there H, 0x1.8p+17, whose last bit is even and whose
# half-ulp is the power of two, 2**-36, that eleven Xs pass by a hair.  In S's order the
# loop gives H, and reversed H's next float, 0x1.8000000000001p+17; the point is accepted,
# 1,021 months, every check True.  Each value is a float the table holds as written,
# under either parser (_read_back).
RISK_ORDER_POINT = 7
RISK_ORDER_COLUMNS = {"waiting_mths": 11, "reduction_mths": 0,
                      "sa_cancer": 19661881450.307903, "hosp_daily": 3.1373155361193354e-11}


def _risk_order_row():
    """The twin of :data:`RISK_ORDER_POINT` with :data:`RISK_ORDER_COLUMNS` and every
    other sum assured 0, its label, and S's row of the same: ``(row, label, s_row)``."""
    for column in ("sa_cancer", "hosp_daily"):
        value = RISK_ORDER_COLUMNS[column]
        assert _read_back(value) == value, (column, value, _read_back(value))
    columns = {**{f"sa_{cover}": 0.0 for cover in COVERS}, **RISK_ORDER_COLUMNS}
    label = _label(_committed(), "twin", RISK_ORDER_POINT, 0)
    return (_committed().loc[[label]].assign(**columns), label,
            _s_table().loc[[RISK_ORDER_POINT]].assign(**columns))


def test_the_all_total_is_s_total_bit_for_bit(sec_model, tmp_path):
    """``claims(t, ALL)`` is ``Child_KR_S``'s ``claims(t)``, its ``sum`` of the eleven
    kinds in its order, to the last bit (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    M12*).

    S totals the kinds with Python's ``sum``, which compensates from Python 3.12, so the
    total here is ``sum``'s loop written out over ``DISABILITY`` to ``VOID``, in S's order
    (``Projection.claims``, USLIB-SEC-PLAN.md R12).  First what rests on no ``sum``: in
    every month of the anchor's twin's frame and the month after it, every kind is 0 or
    more and the total is compared by ``float.hex`` with the month's own kinds added as
    ``sum`` adds them from 3.12, written out in this test (:func:`_compensated`), and the
    twin pays every kind in some month but the maturity, which the taper's last node, 0,
    makes nil.  The order is held where it shows, on :func:`_order_row`, the row of
    :data:`ORDER_ROW` with sums assured of the test's making, none of the committed points
    showing it: there the total is the kinds added in S's order, and the same added in the
    reverse order is not, so that a total in another order fails here.  Then, where
    ``sum()`` compensates, the total on the twin is compared with S's ``claims(t)`` itself
    by ``float.hex``, and ``net_cf``, which reads it, with S's, and a plain sum of S's
    kinds must part from S's total in some month, so that the comparison can fail.  T1
    compares the totals to 1e-9; this compares their bits.

    On Python 3.11 (:data:`SUM_COMPENSATES`) S's ``sum`` adds left to right and parts from
    this model's total in many months: there the total against its row's own kinds and the
    order are held, and S's bits skip, naming Python 3.11 (:data:`SUM_311`).
    """
    codes = [_code(sec_model.Projection, kind) for kind in KINDS]
    total = _code(sec_model.Projection, "ALL")
    assert codes == list(range(11)) and total == 11, (codes, total)
    found, paid = [], set()
    twin = _row(sec_model, "twin", ALONE_POINT, 0)
    for t in range(twin.proj_len() + 1):
        parts = [twin.claims(t, kind) for kind in codes]
        paid |= {kind for kind, part in zip(KINDS, parts) if part != 0.0}
        if not all(part >= 0.0 for part in parts):
            found.append(f"t = {t}: a kind below 0, {parts!r}")
        if twin.claims(t, total).hex() != float(_compensated(parts)).hex():
            found.append(f"t = {t}: {twin.claims(t, total)!r}, the kinds' sum "
                         f"{_compensated(parts)!r}")
    del twin
    assert not found, found[:10]
    assert paid == set(KINDS) - {"MATURITY"}, sorted(set(KINDS) - paid)
    row, label = _order_row(sec_model)
    _release_all(sec_model)
    model = mx.read_model(_sec_inputs(tmp_path, row), name=_name("order"))
    try:
        p = _point(model, label)
        parts = [p.claims(0, kind) for kind in codes]
        assert [part != 0.0 for part in parts] == [
            kind in ("DISABILITY", "DIAGNOSIS", "DEATH", "LAPSE") for kind in KINDS], parts
        ordered, reversed_ = _compensated(parts), _compensated(parts[::-1])
        assert p.claims(0, total).hex() == float(ordered).hex() != float(reversed_).hex(), (
            p.claims(0, total), ordered, reversed_)
        del p
    finally:
        _release_all(model)
        model.close()
    _hold_the_sums_bits()
    s = mx.read_model(model_path(TWIN), name=_name("claims_s"))
    try:
        bits, plain = [], 0
        twin, sp = _row(sec_model, "twin", ALONE_POINT, 0), _point(s, ALONE_POINT)
        for t in range(sp.proj_len()):
            want = sp.claims(t)
            if not (twin.claims(t, total).hex() == float(want).hex()
                    and twin.net_cf(t).hex() == float(sp.net_cf(t)).hex()):
                bits.append(f"t = {t}: {twin.claims(t, total)!r}, S {want!r}")
            plain += float(_plain(sp.claims(t, kind) for kind in KINDS)) != want
        del twin, sp
        assert not bits, bits[:10]
        assert plain > 0, "a plain sum of S's kinds parts from S's total in no month"
    finally:
        _release_all(sec_model)
        _release_all(s)
        s.close()


# The other four sums S takes with Python's sum, each written out as sum's loop, as (the
# cell, its terms on a point at its arguments, the arguments a frame asks of it): the
# benefit cost, the seven benefits per policy in S's order; the risk premium of the
# 표준해약공제액 on new business, the benefit cost over the first policy year's months,
# min(12, proj_len() - 1) of them; the exit identity's residual, the four exits of each
# month of the frame added left to right, less the count the frame opens on; and the gate's
# residual before the birth, the claims of the seven kinds on the child's own life,
# DISABILITY to LIABILITY and DEATH.
def _benefit_cost_terms(p, t):
    return [p.benefit_pp(t, _code(p, kind)) for kind in BENEFITS]


def _risk_premium_terms(p):
    return [p.benefit_cost_pp(t) for t in range(0, min(12, p.proj_len() - 1))]


def _exit_terms(p):
    return [p.pols_void(t) + p.pols_death(t) + p.pols_lapse(t) + p.pols_maturity(t)
            for t in range(p.proj_len())]


def _gate_terms(p, t):
    return [p.claims(t, _code(p, kind)) for kind in (*BENEFITS[:6], "DEATH")]


SUMS = ("benefit_cost_pp", "risk_prem_ann_pp", "check_exit_total_resid",
        "check_cover_at_birth_resid")


def _sums_apart(p, s_proj=None):
    """Where point ``p``'s four sums of :data:`SUMS` are not their terms added as ``sum``
    adds them from 3.12 (:func:`_compensated`), a line each; with ``s_proj``, its S point,
    where they are not S's own cells, by ``float.hex``.  And how many of the sums a plain
    sum of the same terms parts from, so that the comparison can fail."""
    found, plain = [], 0
    opening = p.pols_if_at(p.t_entry(), _code(p, "BEF_DECR"))

    def held(cell, args, terms, less=0.0):
        nonlocal plain
        have = p.cells[cell](*args)
        want = float(_compensated(terms)) - less
        plain += float(_plain(terms)) - less != want
        if have.hex() != want.hex():
            found.append(f"{cell}{args}: {have!r}, the terms' sum {want!r}")
        if s_proj is not None:
            theirs = s_proj.cells[cell](*args)
            if have.hex() != float(theirs).hex():
                found.append(f"{cell}{args}: {have!r}, S's {theirs!r}")

    for t in range(p.proj_len()):
        held("benefit_cost_pp", (t,), _benefit_cost_terms(p, t))
        if not p.born(t):
            held("check_cover_at_birth_resid", (t,), _gate_terms(p, t))
    if p.duration_mth_init() <= 0:
        held("risk_prem_ann_pp", (), _risk_premium_terms(p))
    held("check_exit_total_resid", (), _exit_terms(p), opening)
    return found, plain


def test_the_sums_are_s_sums_bit_for_bit(sec_model, tmp_path):
    """The benefit cost, the risk premium and the two residuals S sums with ``sum`` are its
    sums, to the last bit (USLIB-SEC-PLAN.md R12).

    Each of :data:`SUMS` is ``sum``'s loop written out, over S's terms in S's order.  First
    what rests on no ``sum``: the benefit cost's order, held where it shows, on
    :func:`_benefit_order_row`'s row, the seven benefits added in S's order and the reverse
    parting from them; the risk premium's, on :func:`_risk_order_row`'s, the first policy
    year's twelve benefit costs added in S's order and the reverse parting; then on the
    anchor's twin, which is born in its sixth month, every month of the frame's benefit cost
    and, before the birth, the gate's residual, the risk premium and the exit identity's
    residual, each by ``float.hex`` against its terms added as ``sum`` adds them from 3.12,
    written out in this test (:func:`_compensated`), the exit residual less the count the
    frame opens on.  Then, where ``sum()`` compensates, each against S's own cell, by
    ``float.hex``, the risk premium on its order row among them, and a plain sum of the same
    terms must part from one in some month, so that the comparison can fail.  On Python 3.11
    the bits against S skip (:data:`SUM_311`).  No row of M8's review's making shows the
    exit identity's order, and none can show the gate's (the comment above
    :func:`_benefit_order_row`).
    """
    row, label = _benefit_order_row(sec_model)
    _release_all(sec_model)
    model = mx.read_model(_sec_inputs(tmp_path, row), name=_name("benefit_order"))
    try:
        p = _point(model, label)
        parts = _benefit_cost_terms(p, 0)
        assert [part != 0.0 for part in parts] == [
            kind in ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL") for kind in BENEFITS]
        ordered, reversed_ = _compensated(parts), _compensated(parts[::-1])
        assert p.benefit_cost_pp(0).hex() == float(ordered).hex() != float(
            reversed_).hex(), (p.benefit_cost_pp(0), ordered, reversed_)
        del p
    finally:
        _release_all(model)
        model.close()
    row, label, s_row = _risk_order_row()
    model = mx.read_model(_sec_inputs(tmp_path / "risk", row), name=_name("risk_order"))
    try:
        p = _point(model, label)
        terms = _risk_premium_terms(p)
        assert len(terms) == 12 and len(set(terms[:11])) == 1, terms
        assert terms[11] > terms[0] > 0.0, terms
        ordered, reversed_ = _compensated(terms), _compensated(terms[::-1])
        risk = p.risk_prem_ann_pp()
        assert risk.hex() == float(ordered).hex() != float(reversed_).hex(), (
            risk, ordered, reversed_)
        del p
    finally:
        _release_all(model)
        model.close()
    s = mx.read_model(model_path(TWIN), name=_name("sums_s"))
    try:
        twin = _row(sec_model, "twin", ALONE_POINT, 0)
        assert twin.birth_month() == 5 and not twin.born(0)
        found, plain = _sums_apart(twin)
        assert not found, found[:10]
        assert plain > 0, "a plain sum parts from no sum on the anchor's twin"
        _hold_the_sums_bits()
        found, _ = _sums_apart(twin, _point(s, ALONE_POINT))
        assert not found, found[:10]
        del twin
    finally:
        _release_all(sec_model)
        _release_all(s)
        s.close()
    s = mx.read_model(temp_inputs(tmp_path / "risk_s", model_path(TWIN),
                                  model_points=s_row), name=_name("risk_order_s"))
    try:
        want = _point(s, RISK_ORDER_POINT).risk_prem_ann_pp()
        assert risk.hex() == float(want).hex(), (risk, want)
    finally:
        _release_all(s)
        s.close()


# The count past the largest float that makes every claim of a month of cover infinite: S
# point 9, the 30세만기 point issued at 0, a frame of 361 months, and its twin, at a count of
# 1e308, which both models' tables accept, every other column as committed
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a total's compensation is held at an
# infinite total).
INFINITE_POINT, INFINITE_COUNT = 9, 1e308


def test_the_all_total_is_s_total_at_an_infinite_total(tmp_path):
    """Where the claims pass the largest float, ``claims(t, ALL)`` is ``Child_KR_S``'s
    ``claims(t)``, an infinity, in every month.

    The total adds back its carried error unless that is not a finite number, as Python's
    ``sum`` does: past the largest float the error is NaN, and added back it would turn the
    infinite total into NaN.  So on the twin of :data:`INFINITE_POINT` at
    :data:`INFINITE_COUNT`, and on S's point at the same count, the total is compared with
    S's ``claims(t)`` in every month by ``float.hex`` and by ``repr``, and the 후유장해 claim
    must be infinite in every month of cover after the birth and the death claim in some
    month, so that the case is the one it names.  On any Python: S's ``sum`` gives the
    infinity whether it adds left to right or compensates.  The compiled section holds the
    compiled loop on the same row.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[INFINITE_POINT]].assign(
                                      pols_if_init=INFINITE_COUNT)),
                      name=_name("infinite_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _infinite_total_row()),
                        name=_name("infinite"))
    try:
        sp, p = _point(s, INFINITE_POINT), _point(sec, INFINITE_POINT)
        total = _code(p, "ALL")
        death, injury = _code(p, "DEATH"), _code(p, "DISABILITY")
        apart, infinite = [], 0
        for t in range(sp.proj_len()):
            want, have = sp.claims(t), p.claims(t, total)
            infinite += math.isinf(p.claims(t, death))
            if p.in_cover(t) and p.born(t) and not math.isinf(p.claims(t, injury)):
                apart.append(f"t = {t}: the 후유장해 claim is finite, "
                             f"{p.claims(t, injury)!r}")
            if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"t = {t}: {have!r}, S {want!r}")
        assert infinite > 0 and not apart, (infinite, apart[:10])
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


def _infinite_total_row():
    """The twin of :data:`INFINITE_POINT` at :data:`INFINITE_COUNT`, as committed but for
    its count."""
    return _committed().loc[[INFINITE_POINT]].assign(policy_count=INFINITE_COUNT)


# The rows past the largest float where another of the model's sums is infinite, each of
# M8's review's making (finding 1), as (case, the S point whose twin it is, the columns it
# changes in both models' tables, the count, or None for the committed one, the cell): S
# point 9's twin, the 30세만기 point issued at 0, at an 입원일당 of the largest float and a
# 상해후유장해 sum assured of 1e308, so that check_net_cf's tolerance scales with the
# money, where each month of the first policy year costs about 3e307 a policy and the risk
# premium's twelve pass the largest float, the notional sum assured infinite and the cap
# the 13 months' limb, every check True; S point 6's twin, the 110세만기 태아 point, at the
# same 입원일당, where from month 1,011 the 입원 days pass 13 a year and the 입원일당
# benefit itself is infinite, and the benefit cost with it, check_net_cf False in both
# models, its residual inf - inf; and S point 9's twin at a count of the largest float,
# which Data accepts, where the exits' sum passes it, check_exit_total False in both.  Each
# sum adds back its carried error unless that is not a finite number, as Python's sum
# does: past the largest float the error is NaN, and added back it would turn the infinity
# into NaN.  A sum reaches an infinite total wherever an amount or a count it adds can be
# the largest float.
LARGEST = sys.float_info.max
INFINITE_SUMS = [
    ("the risk premium", 9, {"hosp_daily": LARGEST, "sa_disability": 1e308}, None,
     "risk_prem_ann_pp"),
    ("the benefit cost", 6, {"hosp_daily": LARGEST}, None, "benefit_cost_pp"),
    ("the exit identity's residual", 9, {}, LARGEST, "check_exit_total_resid"),
]


def _infinite_sum_rows(point, columns, count):
    """The twin of S point ``point`` and S's row of it, each as committed but for
    ``columns`` and, unless it is None, the count, each value written as the table holds
    it (:func:`_held`): ``(row, label, s_row)``."""
    held = {column: _held(value, lambda v: True) for column, value in columns.items()}
    label = _label(_committed(), "twin", point, 0)
    row = _committed().loc[[label]].assign(**held)
    s_row = _s_table().loc[[point]].assign(**held)
    if count is not None:
        count = _held(count, lambda v: True)
        row, s_row = row.assign(policy_count=count), s_row.assign(pols_if_init=count)
    return row, label, s_row


@pytest.mark.parametrize("case, point, columns, count, cell", INFINITE_SUMS,
                         ids=[c[0] for c in INFINITE_SUMS])
def test_the_sums_are_s_sums_at_an_infinite_total(tmp_path, case, point, columns, count,
                                                  cell):
    """Where another of the model's sums passes the largest float, it is
    ``Child_KR_S``'s infinity, by ``float.hex`` and by ``repr`` (JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M8*; M8's review, finding 1).

    Each adds back its carried error unless that is not a finite number, as Python's
    ``sum`` does: past the largest float the error is NaN, and added back it would turn the
    infinite sum into NaN, and every value that reads it.  So on each row of
    :data:`INFINITE_SUMS` (:func:`_infinite_sum_rows`), and on S's point at the same
    columns: the risk premium is S's ``risk_prem_ann_pp()``, an infinity, and the cap the
    13 months' limb, ``surr_chg_cap_months`` months of premium, as S's is; the benefit cost
    is S's in every month in which either model's is not finite, an infinity in each; and
    the exit identity's residual is S's, an infinity.  On any Python: S's ``sum`` gives the
    infinity whether it adds left to right or compensates.  The compiled section holds the
    compiled loops on the same rows.
    """
    row, label, s_row = _infinite_sum_rows(point, columns, count)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_row),
                      name=_name("infinite_sums_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", row), name=_name("infinite_sums"))
    try:
        sp, p = _point(s, point), _point(sec, label)
        if cell == "benefit_cost_pp":
            calls = [(t,) for t in range(sp.proj_len())
                     if not (math.isfinite(sp.benefit_cost_pp(t))
                             and math.isfinite(p.benefit_cost_pp(t)))]
        else:
            calls = [()]
        apart, infinite = [], 0
        for args in calls:
            want, have = sp.cells[cell](*args), p.cells[cell](*args)
            infinite += math.isinf(want)
            if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                apart.append(f"{cell}{args}: {have!r}, S {want!r}")
        assert infinite == len(calls) > 0 and not apart, (infinite, len(calls), apart[:10])
        if cell == "risk_prem_ann_pp":
            cap = p.surr_chg_cap_months * p.premium_mth()
            assert p.surr_chg_cap_pp() == cap == sp.surr_chg_cap_pp(), (
                p.surr_chg_cap_pp(), cap, sp.surr_chg_cap_pp())
        del sp, p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# Each value a decoded column can hold, and each int column and flag written as a float, as
# (the S point, the columns it changes): S's ten points between them hold both sexes of the
# child and of the 계약자, the three surrender-value forms and the three lapse bases; and
# the issue age, the 면책기간 and the 감액기간, the 계약자's age, the birth month, the term,
# the 납입기간 and the three flags of the anchor, the 2026 discount's months and the broad
# definitions' flag are written as floats, as an extract may write a whole number, which
# makes the column a float column on every point of the table.
DECODED = [
    *((p, {}) for p in S_POINTS),
    (7, {"issue_age": 15.0, "waiting_mths": 3.0, "reduction_mths": 12.0,
         "payer_age": 45.0}),
    (1, {"birth_month": 5.0, "term_age": 100.0, "prem_period_years": 20.0, "foetal": 1.0,
         "waiver_child": 1.0, "waiver_payer": 1.0}),
    (10, {"prem_discount_mths": 12.0}),
    (8, {"broad_def": 1.0}),
]

# The decodes, each against S's reading of the text it decodes.
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "payer_sex_code": lambda s: ("M", "F").index(s.payer_sex()),
           "cv_form_code": lambda s: ("std", "susp", "graded").index(s.cv_form()),
           "lapse_basis_code": lambda s: ("loglinear", "disclosed", "flat").index(
               s.lapse_basis())}
LAPSE_PARAMS = ("first_year_rate", "completion_rate", "ultimate_rate")
INC_CAUSES = ("disability", "disease_disab", "cancer", "minor_cancer", "cerebral",
              "cardiac", "fracture", "burn", "liability", "hosp_acc", "hosp_dis")

# The parameterless cells whose value is a sum S takes with Python's sum, or is made of
# one: on Python 3.11, whose sum adds left to right, they part from S's in their last bits,
# so the decode test compares them to 1e-12, the rest exactly, on any Python, and the sums
# test holds their bits where sum() compensates.
SUMMED = frozenset({"risk_prem_ann_pp", "sa_notional_pp", "surr_chg_cap_pp"})


def test_every_decode_is_child_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Child_KR_S``'s cells read it, and
    holds every table as S reads it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's.  On each pair every parameterless cell the two
    models share but the reports, the checks, ``model_point`` and ``pols_if_init``, which a
    twin opens at 0 (D4), agrees exactly, in value and in type, the labels among them, the
    sums of :data:`SUMMED` to 1e-12, whose bits the sums test holds;
    each decode of :data:`DECODES` is S's comparison of the text, as an int; each number S
    reads with ``int``, written as a float, is S's ``int`` of its column, and the column is
    a float column in both tables, so that the case is the one it names; each of the eleven
    sums assured is S's ``sum_assured`` of its cover; the sex's row of the incidence array,
    ``sex_code()``, holds S's ``inc_rate_at`` at every whole 만나이 from 0 to 100 for every
    cause; the basis's row of the lapse array, ``lapse_basis_code()``, holds S's three
    parameters of that basis, in :data:`LAPSE_PARAMS`' order; and on the log-linear basis
    the curve's row holds S's lapse rate at every policy month of the 납입기간.  And once:
    each sex's row of the mortality array holds S's rates at every age of the table, at the
    age less the table's first, the 태아 module's vectors the limbs of S's table in the
    file's order, the timing decoded, and the 환급률 progression's vectors each curve's
    keys of S's table, sorted, and their values.  T1
    and the splice see these through the cells that use them, at the values their points
    carry; this sees every value, on its own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"CH-KR-8{i:03d}")
        row.index = pd.Index([100 + i], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    floated = sorted({c for _, changes in DECODED for c in changes})
    assert all(table[c].dtype.kind == "f" for c in floated), table.dtypes
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("decoded_s"))
    sec = None
    found = []
    try:
        twins, _ = build_sec_table(_spec(), s)
        assert all(twins[c].dtype.kind == "f" for c in floated), twins.dtypes
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins.set_index("point_id")),
                            name=_name("decoded"))
        data = sec.Data
        shared = sorted(
            name for name, cells in sec.Projection.cells.items()
            if not cells.parameters and name in s.Projection.cells
            and not s.Projection.cells[name].parameters
            and name not in ("model_point", "pols_if_init")
            and not name.startswith(("result_", "check_")))
        assert {"sex", "payer_sex", "cv_form", "lapse_basis", "policy_id", "issue_age",
                "foetal", "birth_month", "prem_period_mths", "proj_len",
                "risk_prem_ann_pp", "surr_chg_cap_pp", "surr_chg_coef",
                "surr_chg_period"} <= set(shared), shared
        rates, incidence = data.mort_table_array(), data.inc_rate_array()
        lapse, curve = data.lapse_table_array(), data.lapse_curve()
        first, last = data.mort_age_first(), data.mort_age_last()
        for (base, changes), key, label in zip(DECODED, point_keys(sec), table.index):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), projection(sec, key)
            for cell in shared:
                want, got = sp.cells[cell](), p.cells[cell]()
                same = (got == want if cell not in SUMMED
                        else got == pytest.approx(want, rel=1e-12, abs=0.0))
                if not same or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                if got != want or type(got) is not int:
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            for cover in COVERS:
                want = sp.sum_assured(cover)
                got = p.sum_assured(_cover(p, cover))
                if got != want or type(got) is not float:
                    found.append(f"{case}: sum_assured of {cover} is {got!r}, S {want!r}")
            row = p.sex_code()
            for c, cause in enumerate(INC_CAUSES):
                for y in range(0, 101):
                    want = sp.inc_rate_at(y, cause)
                    if incidence[c, row, y] != want:
                        found.append(f"{case}: incidence {cause} row {row} at {y} is "
                                     f"{incidence[c, row, y]!r}, S's {want!r}")
            basis = p.lapse_basis_code()
            for j, column in enumerate(LAPSE_PARAMS):
                want = sp.lapse_param(column)
                if lapse[basis, j] != want:
                    found.append(f"{case}: lapse row {basis} column {j} is "
                                 f"{lapse[basis, j]!r}, S's {column} {want!r}")
            if sp.lapse_basis() == "loglinear":
                at = list(table.index).index(label)
                for u in range(sp.prem_period_mths()):
                    if curve[at, u] != sp.lapse_rate(u):
                        found.append(f"{case}: the curve at policy month {u} is "
                                     f"{curve[at, u]!r}, S's {sp.lapse_rate(u)!r}")
            del sp, p
        for row, sex in enumerate(("M", "F")):
            series = _point(s, table.index[0]).mort_series(sex)
            for a in range(first, last + 1):
                if rates[row, a - first] != series[a]:
                    found.append(f"mort_rate row {row} at age {a} is "
                                 f"{rates[row, a - first]!r}, S's {series[a]!r}")
        limbs = s.Data.neonatal_table()
        assert data.neonatal_count() == len(limbs) > 0
        for i, (_, limb) in enumerate(limbs.iterrows()):
            want = (("birth", "block").index(limb["timing"]), float(limb["freq"]),
                    float(limb["amount"]), float(limb["amount_ratio"]),
                    float(limb["units"]))
            got = (data.neonatal_timing()[i], data.neonatal_freq()[i],
                   data.neonatal_amount()[i], data.neonatal_amount_ratio()[i],
                   data.neonatal_units()[i])
            if got != want:
                found.append(f"limb {i}: {got!r}, the file's {want!r}")
        curves = s.Data.av_table()
        for name in ("build", "taper"):
            keyed = curves.loc[name].sort_index()
            count, keys, values = (data.cells[f"av_{name}_{part}"]()
                                   for part in ("count", "keys", "values"))
            if not (count == len(keyed) and list(keys) == [float(k) for k in keyed.index]
                    and list(values) == [float(v) for v in keyed["value"]]):
                found.append(f"the {name} curve: {count}, {list(keys)}, {list(values)}, "
                             f"the file's {keyed.to_dict()}")
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is NaN, each array holds its file's numbers in their places, and each
    reader refuses a key outside its array, by name.

    ``Data`` pads what no file holds with NaN, as its docstring says, so that a read past a
    check, were one lost, would make every number after it NaN rather than another key's
    value: the log-linear curve past each point's 납입기간 and on every point of another
    basis, and the lapse table's row of a basis the file lacks.  Inside, each element is
    the curve's value at that point and month, every policy month of the 납입기간 on the
    log-linear basis.  The mortality table's array, the incidence's and the sums assured
    pad nothing: the first is held from the table's first age, 0 as shipped
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`), the second
    formed at every whole 만나이 from 0 to 100, and the third holds every point's eleven.

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, the mortality reader refuses an age
    its table lacks before it reads the array, naming the point and the age: 0 on a copy of
    the table that starts at 1, where the array read at the age less the first would read
    its last age, and 111 on one cut at 110, past the array; neither is a table a frame
    reads, ``proj_len()`` refusing both
    (:func:`test_a_mortality_table_short_of_the_contract_s_ages_is_refused`), so each is
    called alone.  Each cell of a code refuses a code it does not take before it reads its
    array: a sex past F, a cover past the eleventh and a cause past the eleventh.  The lapse
    table without the ``flat`` basis holds NaN in that row alone, and refuses the point on
    it by name (:func:`test_a_lapse_basis_the_lapse_table_lacks_is_refused`).
    """
    data = sec_model.Data
    table = data.model_point_table()
    first, last = data.mort_age_first(), data.mort_age_last()
    assert (first, last) == (0, 120)
    rates = data.mort_table_array()
    assert rates.shape == (2, 121) and not np.isnan(rates).any()
    incidence = data.inc_rate_array()
    assert incidence.shape == (11, 2, 101) and not np.isnan(incidence).any()
    assert data.sum_assured().shape == (len(table), 11)
    assert not np.isnan(data.sum_assured()).any()
    lapse = data.lapse_table_array()
    assert lapse.shape == (3, 3) and not np.isnan(lapse).any()
    curve = data.lapse_curve()
    assert curve.shape == (len(table), 360)
    for i, (label, row) in enumerate(table.iterrows()):
        m = 12 * int(row["prem_period_years"])
        if row["lapse_basis"] == "loglinear":
            assert not np.isnan(curve[i, :m]).any() and np.isnan(curve[i, m:]).all(), label
            first_rate, completion = lapse[0, 0], lapse[0, 1]
            for u in (0, m // 2, m - 1):
                want = math.exp(math.log(first_rate) + u / m * (
                    math.log(completion) - math.log(first_rate)))
                assert curve[i, u] == want, (label, u)
        else:
            assert np.isnan(curve[i]).all(), label
    extract = _extract()
    for case, edit, age in (("from 1", lambda m: m[m["age"] >= 1], 0),
                            ("to 110", lambda m: m[m["age"] <= 110], 111)):
        model = mx.read_model(_sec_inputs(tmp_path / case.replace(" ", ""), extract,
                                          {MORT: edit}), name=_name("padded"))
        try:
            label = extract.index[0]
            p = _point(model, label)
            assert p.point_id() == label != point_keys(model)[0] + 1
            _refused_exactly(lambda: p.mort_rate_at_age(age, 0),
                             f"point_id {label}: mort_table.csv has no rate at 만나이 {age}")
            inside = 60
            assert p.mort_rate_at_age(inside, 1) == float(
                model.Data.mort_table_array()[1, inside - model.Data.mort_age_first()])
            for call, message in ((lambda: p.mort_rate_at_age(40, 2), "invalid sex"),
                                  (lambda: p.sum_assured(11), "invalid cover"),
                                  (lambda: p.inc_rate_by_age(40, 11), "invalid cause"),
                                  (lambda: p.neonatal_cost_pp(2), "invalid timing")):
                _refused_exactly(call, message)
            del p
        finally:
            _release_all(model)
            model.close()
    model = mx.read_model(_sec_inputs(tmp_path / "noflat", _committed(),
                                      {LAPSE: lambda t: t[t["lapse_basis"] != "flat"]}),
                          name=_name("noflat"))
    try:
        held = model.Data.lapse_table_array()
        assert np.isnan(held[2]).all() and np.array_equal(held[:2], lapse[:2])
    finally:
        _release_all(model)
        model.close()


# The mortality table moved whole by MOVED_AGES, every age that far past any a frame reads
# and no gap in it, so that every frame refuses it by name before a rate of it is read: its
# array, asked directly, is held from the table's first age (KRLIB-SEC-PLAN.md §4, after
# JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved_mortality(table):
    """*mort_table.csv* with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_mortality_array_is_held_from_the_table_s_first_age(sec_model, tmp_path):
    """``Data.mort_table_array()`` holds the table's ages alone, from its first, and pads
    nothing below it (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M8*).

    Asked directly on the table moved whole by ``2**40`` (:data:`MOVED_AGES`), the array
    is the shipped table's, every rate in its place, where an array padded from age 0 asked
    for 16 TiB and raised an unnamed ``MemoryError``; ``Data.mort_age_first()`` and
    ``Data.mort_age_last()`` are the shipped ages moved, ints past 2**32; and the first
    point's frame is refused by name by ``proj_len``, which reads the table's ends before
    any rate, its whole message held.  The compiled model's array and the first point's
    frame are held alike
    (:func:`test_the_compiled_mortality_array_is_held_from_the_table_s_first_age`).
    """
    shipped = sec_model.Data
    model = mx.read_model(_sec_inputs(tmp_path, _committed(), {MORT: _moved_mortality}),
                          name=_name("moved_mortality"))
    try:
        data = model.Data
        assert data.mort_age_first() == shipped.mort_age_first() + MOVED_AGES
        assert data.mort_age_last() == shipped.mort_age_last() + MOVED_AGES
        assert type(data.mort_age_first()) is int
        np.testing.assert_array_equal(data.mort_table_array(), shipped.mort_table_array())
        label = _committed().index[0]
        p = _point(model, label)
        _refused_exactly(p.result_cf,
                         f"point_id {label}: mort_table.csv holds ages {MOVED_AGES} to "
                         f"{MOVED_AGES + 120}, where the model reads every age from 0 to "
                         f"120")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the engine cells, the reports and Data's own cells read.  Every other Data cell is a
# vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_table", "mort_rates", "incidence_table",
           "incidence_rates", "basis_table", "basis_params", "neonatal_table",
           "neonatal_limbs", "lapse_table", "lapse_params", "av_table", "av_curves")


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
    each vector is of R5's kind, int64 for ages, months, terms, codes and flags, float64
    for counts, amounts, rates, shares and keys of a duration in years, as the table states
    it: a month held as a float64 reads the same numbers, and compiled reads a double
    through ``int()``, Python arithmetic, which neither C3 nor C5 sees.  Every cell is in
    the table, and every cell the table names is a cell.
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


# The code families of the Projection docstring's *Codes* table, in its order, each with
# the cell it names as the code's reader.
CODE_FAMILIES = (
    (TIMINGS, "pols_if_at"), ((*KINDS, "ALL"), "claims"),
    (tuple("INC_" + cause.upper() for cause in INC_CAUSES), "inc_rate"),
    (tuple("SA_" + cover.upper() for cover in COVERS), "sum_assured"),
    (("BIRTH", "BLOCK"), "neonatal_cost_pp"), (("STD", "SUSP", "GRADED"), "cv_form_code"),
    (("LOGLINEAR", "DISCLOSED", "FLAT"), "lapse_basis_code"))


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[point, cover]`` those by the eleven covers, ``[point, month]`` those by the longest
    납입기간's 360 months, ``[sex, age]`` the two sexes by the mortality table's ages, its
    first to its last, ``[cause, sex, age]`` the eleven causes by the two sexes by the
    만나이 from 0 to 100, ``[basis, rate]`` the three bases by their three rates,
    ``[limb]`` the 태아 module's limbs, ``[key]`` its curve's keys, and ``scalar`` an int or
    a float, and the vector must have that shape.  The From column must name only files
    ``Data`` reads, and only columns of them, values in them or ``Projection``'s codes; and
    where it names one column alone, as read, ``0/1`` or ``0.0 where blank``, the vector
    must be that column of the model point table, element by element.  And the *Codes*
    table must list exactly the codes, family by family, each with the value the model's
    Reference of that name holds, the values of a family running from 0, and the cell it is
    a code of.  A table the docutils build renders without a fault can still say what the
    model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    frames = [table, data.mort_table(), data.incidence_table(), data.basis_table(),
              data.neonatal_table(), data.lapse_table(), data.av_table()]
    n = len(table)
    ages = data.mort_age_last() - data.mort_age_first() + 1
    shapes = {"[point]": (n,), "[point, cover]": (n, 11), "[point, month]": (n, 360),
              "[sex, age]": (2, ages), "[cause, sex, age]": (11, 2, 101),
              "[basis, rate]": (3, 3), "[limb]": (data.neonatal_count(),), "scalar": ()}
    files = {data.model_point_file, data.mort_table_file, data.incidence_file,
             data.basis_file, data.neonatal_file, data.lapse_table_file, data.av_table_file}
    known = {name for names, _ in CODE_FAMILIES for name in names}
    for frame in frames:
        flat = frame.reset_index()
        known |= set(flat.columns) | {
            v for c in flat.columns if not pd.api.types.is_numeric_dtype(flat[c])
            for v in flat[c].dropna().unique() if isinstance(v, str)}
    found = []
    for name, (dtype, shape, came) in rows.items():
        value = data.cells[name]()
        want = ((data.cells[name.replace("keys", "count").replace("values", "count")](),)
                if shape == "[key]" else shapes.get(shape))
        if want is None:
            found.append(f"{name}: the Shape {shape!r} is none this test knows")
        elif np.shape(value) != want:
            found.append(f"{name}: the Shape {shape} is {want}, the vector "
                         f"{np.shape(value)}")
        if not came:
            found.append(f"{name}: no From")
        for file in re.findall(r"\*([\w.]+\.csv)\*", came):
            if file not in files:
                found.append(f"{name}: From names {file}, which Data does not read")
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column, value or code")
        alone = re.fullmatch(r"``(\w+)``(, 0/1|, 0\.0 where blank)?", came)
        if alone:
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.fillna(0.0).to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    listed = [name for names, _ in CODE_FAMILIES for name in names]
    assert [c[0] for c in codes] == listed, [c[0] for c in codes]
    cell_of = {name: cell for names, cell in CODE_FAMILIES for name in names}
    for names, _ in CODE_FAMILIES:
        values = [refs[name] for name in names]
        if values != list(range(len(names))) or not all(type(v) is int for v in values):
            found.append(f"*Codes*: {names} hold {values}, not 0 to {len(names) - 1}")
    for code, value, meaning in codes:
        cell = cell_of[code]
        if int(value) != refs[code] or not meaning.startswith(f":func:`{cell}`"):
            found.append(f"*Codes*: {code} {value} {meaning!r}, the model's {code} "
                         f"{refs[code]}, a code of {cell}")
    assert not found, found


# The parameterless cells the Python-number test must find, those the C step added or
# changed among them.
PYTHON_NUMBERS = ("point_id", "sex_code", "payer_sex_code", "cv_form_code",
                  "lapse_basis_code", "ref_mort_rate", "issue_age", "foetal", "birth_month",
                  "term_age", "prem_period_mths", "payer_age", "proj_len", "end_mth",
                  "t_entry", "duration_mth_init", "policy_count", "pols_waived_init",
                  "frac_open_cancer_init", "surr_chg_cap_pp_init", "surr_chg_coef",
                  "surr_chg_period", "risk_prem_ann_pp", "sa_notional_pp", "mort_be_factor")


def _python_number_faults(p, reporting):
    """The parameterless cells of point ``p`` outside ``reporting`` whose value is not
    exactly a Python ``int``, ``float`` or ``bool``, a line each, and the names asked."""
    names = sorted(name for name, cell in p.cells.items()
                   if not cell.parameters and name not in reporting)
    return [f"{name} {type(value).__name__}" for name in names
            if type(value := p.cells[name]()) not in (int, float, bool)], names


def test_every_parameterless_cell_returns_a_python_number(committed):
    """Every parameterless cell but the reporting ones returns a Python int, float or bool.

    R11: a ``Projection`` cell that reads a ``Data`` vector converts the element, ``int()``,
    ``float()`` or ``bool()``, so that modelx returns a Python number, as the compiled cell
    does, and not a numpy scalar, whose arithmetic and printing differ, and which C4
    compares as a kind of its own.  A conversion left out moves no number and still
    compiles, so it is asserted here: on every committed point, read by the committed pass
    once the point is swept, each parameterless cell outside
    :func:`kr_sec_support.reporting_cells` returns exactly an ``int``, a ``float`` or a
    ``bool``, those of :data:`PYTHON_NUMBERS` among the cells asked.
    """
    found = [f"{label}: {line}" for label, entry in committed.items()
             for line in entry["numbers"]]
    asked = set().union(*(entry["asked"] for entry in committed.values()))
    assert set(PYTHON_NUMBERS) <= asked, set(PYTHON_NUMBERS) - asked
    assert not found, found[:20]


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
    literal tuple of ints its ``isin`` holds the column's numbers to."""
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    func = next(node for node in ast.parse(source).body
                if isinstance(node, ast.FunctionDef) and node.name == "model_point_table")
    found = [tuple(e.value for e in node.args[0].elts) for node in ast.walk(func)
             if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "isin"
             and node.args and isinstance(node.args[0], ast.Tuple)
             and all(isinstance(e, ast.Constant) and type(e.value) is int
                     for e in node.args[0].elts)
             and column in ast.unparse(node.func.value)]
    assert len(found) == 1, (column, found)
    return found[0]


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References and ``Data``'s menus, read from its formula,
    and holds each size to the comment's derivation from them: ``t`` to ``12 * 110 + 1 +
    future_horizon_mth + 2``, 110 the 만기 ladder's top and 0 ``issue_age_min``; ``u`` to
    the longest cover, ``12 * 110 + 1``; ``(x, s)`` to the mortality clamp's 120 + 1 by
    the two sexes; ``(x, cause)`` to the ladder's top + 1 by the eleven causes; ``x`` to
    the child's waiver's last 만나이, the ladder's top less one, + 1; ``cover`` to the
    eleven covers and ``timing`` to the module's two terms.  The four 2-D caches of ``t``
    share one inner width, the kinds' 12 with ``ALL``, the widest, since gcc refuses two
    widths of one outer size and MSVC, which builds the Windows leg, accepts them
    (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*), and each other 2-D cache has an outer size of
    its own; and the codes are dense from 0, ints, as the caches index them.  The clamps
    the ages are read under are the formulas' own, read from the source.  A change to a
    bound, a menu or a size is derived again in the comment and here.  And each cell takes
    the parameters the comment sizes it by, read from the model's source, the engine cells
    alone taking a parameter no size names, so that a cell renamed off its cache is held
    here as well as by C3 on a build.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("1,443, which is 12 * 110 + 1 + future_horizon_mth + 2",
                    "1,321, which is 12 * 110 + 1", "121 by 2, which is 120 + 1 by 2",
                    "111 by 11, which is 110 + 1 by 11", "110, which is 110 - 1 + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names, _ in CODE_FAMILIES:
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    ladder, menu = _menu("term_age"), _menu("prem_period_years")
    top, youngest = max(ladder), proj["issue_age_min"]
    assert (top, youngest, max(menu)) == (110, 0, 30), (top, youngest, menu)
    model = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    assert "a = min(max(x, 0), 120)" in model and "min(max(x, 0), 100)]" in model
    cover = 12 * (top - youngest) + 1
    t = cover + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS) + 1, len(INC_CAUSES), len(COVERS))
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     ("t", "cause"): (t, width), ("t", "cover"): (t, width),
                     "cover": len(COVERS), ("x", "s"): (120 + 1, 2),
                     ("x", "cause"): (top + 1, len(INC_CAUSES)), "x": top - 1 + 1,
                     "u": cover, "timing": 2}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (1443, 12)
    taking = {}
    for node in ast.parse(model).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    cells = {("t", "timing"): {"pols_if_at", "pols_pay_at", "pols_waived_at"},
             ("t", "kind"): {"claims", "benefit_pp"},
             ("t", "cause"): {"inc_rate", "inc_rate_mth", "frac_open"},
             ("t", "cover"): {"cover_open"}, "cover": {"sum_assured"},
             ("x", "s"): {"mort_rate_at_age"}, ("x", "cause"): {"inc_rate_by_age"},
             "x": {"waiver_rate_child_by_age"}, "u": {"refund_build_at", "refund_taper_at"},
             "timing": {"neonatal_cost_pp"}}
    engine = {"name": {"basis_param", "mort_series", "lapse_param", "inc_pivots"},
              ("x", "name"): {"inc_rate_at"}, "d": {"refund_build"},
              "r": {"refund_taper"}}
    assert {key: names for key, names in taking.items() if key != "t"} == {
        **cells, **engine}, taking
    assert set(taking) - set(engine) == set(sizes), (set(taking), set(sizes))
    assert set().union(*engine.values()) == set(kr_registry.meta(SEC)["engine"])
    for names in cells.values():
        assert all(name in comment for name in names), names


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: the deepest call the contract allows,
    in the last month of the longest frame, a 110세만기 point issued at 0, 1,321 months,
    needs the limit the comment states in the export, each cell the last month reads that
    opens a chain bisected, and the reports and checks the sample runs in ascending ``t``
    less, from a script's top level (measured at M8).  The limit is four times the first,
    rounded up to the thousand.  No build can tell a lower limit above the reports' need: a
    limit of 1,000 builds the same model.  So this holds the limit, read from the sample's
    code, to the value derived from its comment's need, and holds the call before the
    import of the export.  A change to the need is measured again and written in the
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
# the References, the call, its arguments, the message): a point_id that is not a whole
# number below 2**53, which Data.point_id refuses when a refusal first names a point, here
# the 110세만기 point's twin, S point 6's, which a term_age_max of 100 refuses; and a code
# past each cell's cache, each refused by the cell in modelx, as Child_KR_S's are,
# ValueError and its message: a timing, a kind, a cause and a cover at 12, past the inner
# width of the caches of t, a cover of sum_assured's at 11 and a term of the module's at 2,
# past their caches, a sex at 2, past the mortality cache's width, and a cause by age at
# 11, past the incidence cache's.
NOT_HELD_POINT = 6
NOT_HELD = [
    ("a label with a fraction",
     lambda t: t.rename(index={NOT_HELD_POINT: 6.5}), {"term_age_max": 100},
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [6.5] "
     "is not"),
    ("a label of 2**53", lambda t: t.rename(index={NOT_HELD_POINT: 2 ** 53}),
     {"term_age_max": 100}, "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing past the width", None, {}, "pols_if_at", (0, 12), "invalid timing"),
    ("a kind past the width", None, {}, "claims", (0, 12), "invalid kind"),
    ("a cause past the width", None, {}, "inc_rate_mth", (0, 12), "invalid cause"),
    ("a cover past the width", None, {}, "cover_open", (0, 12), "invalid cover"),
    ("a cover past the sums assured", None, {}, "sum_assured", (11,), "invalid cover"),
    ("a term past the module's", None, {}, "neonatal_cost_pp", (2,), "invalid timing"),
    ("a sex past F", None, {}, "mort_rate_at_age", (40, 2), "invalid sex"),
    ("a cause past the incidence's", None, {}, "inc_rate_by_age", (40, 11),
     "invalid cause"),
]


@pytest.mark.parametrize("case, edit, refs, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, refs, cell,
                                                        args, message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the 110세만기 point's twin, its label changed, which ``proj_len()``
    refuses under a ``term_age_max`` of 100, the label's own refusal met first.  A
    projection that names no point reads no label, and runs: the anchor's twin, whose term
    is 100.  And a code past each cell's cache is refused by the cell, as ``Child_KR_S``'s
    are (:data:`NOT_HELD`), on the anchor's twin: compiled, a code past a cache raises
    ``IndexError`` instead, which the compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        keys = point_keys(model)
        labels = list(model.Data.model_point_table().index)
        label = 6.5 if case.endswith("fraction") else 2 ** 53 if edit else 1
        p = projection(model, keys[labels.index(label)])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            anchor = projection(model, keys[labels.index(1)])
            assert len(anchor.result_cf()) == anchor.proj_len() == 1201
            del anchor
        del p
    finally:
        _release_all(model)
        model.close()


# A divisor the inputs the model accepts can bring to 0, as (case, the tables' edits, the S
# point, the committed row of its, and the call that meets it): the mortality at the
# 기준연령 요건, 남자 만 40세, at 0, the notional 보험가입금액's divisor, which proj_len
# refuses on every point not yet in force (test_no_mortality_at_the_reference_age_is_
# refused_on_new_business_alone) and accepts on a point in force, which carries its cap and
# whose sa_notional_pp(), a cell the sweep evaluates, divides by it.  Child_KR_S, all new
# business, raises Python's own ZeroDivisionError there, "float division by zero"; this
# model raises the same, the divisor checked first, compiled as in modelx, where a
# compiled division by a C double raises Cython's own words, "float division"
# (USLIB-SEC-PLAN.md §7.3, *For M17 and later*, item 8; *Record -- M20*).
ZERO_DIVISORS = [
    ("the mortality at the reference age at 0", {MORT: _mort_set("M", 40, 0.0)}, 5,
     ("derived", 5, 264), "sa_notional_pp", ()),
]


@pytest.mark.parametrize("case, edits, s_point, row, cell, args", ZERO_DIVISORS,
                         ids=[c[0] for c in ZERO_DIVISORS])
def test_a_divisor_the_inputs_bring_to_0_raises_python_s_zero_division(
        tmp_path, case, edits, s_point, row, cell, args):
    """Each divisor the accepted inputs can bring to 0 raises what ``Child_KR_S`` raises.

    ``Child_KR_S`` raises ``ZeroDivisionError: float division by zero`` at each of
    :data:`ZERO_DIVISORS`, Python's words, where a compiled division by a C double raises
    Cython's, ``float division``.  So each divisor is checked before the division, and
    raises Python's words in both engines: here S and this model, each read on the same
    edited tables, must raise the same error through the same call, S on its point and
    this model on the committed row of it in force, whose report, which reads the cap
    carried and not the divisor, returns.  The compiled refusal test holds the compiled
    model to the same.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("zero_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t, edits)
    try:
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, *row)):
            try:
                proj.cells[cell](*args)
                outcomes.append("returned")
            except Exception as err:            # the outcome compared
                outcomes.append(_raised(err))
        assert outcomes == ["ZeroDivisionError: float division by zero"] * 2, outcomes
        p = _row(sec, *row)
        assert p.duration_mth_init() > 0 and len(p.result_cf()) == p.proj_len()
        del p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16.  Python's float power raises OverflowError past the
# largest float, where C's pow gives an infinity, so inflation_factor calls Python's own
# power where its is infinite from a finite base and power, and raises the platform's
# message in both engines (USLIB-SEC-PLAN.md, *Record -- M22*).  KRLIB-SEC-PLAN.md §6.7's C
# list names it; it is the model's one power of an input, the incidence's interpolation
# formed in Data, which reads only the tables' rates, each above 0.
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns E's value, the infinity Child_KR_S's power gives;
# without that half it would raise the float Python's power returns, which is no exception,
# a TypeError in both engines.  It runs on the full grid, the NaN inflation of
# HELD_NONFINITE holding the half by default (KR6).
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
    ``Child_KR_S`` raises: Python's ``OverflowError``, on the twin of the S point, through
    the same call and through its report (:data:`OVERFLOWS`).  The compiled refusal test
    holds the compiled model, whose C power gives an infinity there, to the same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return, ``Child_KR_S``'s values on the twin, the infinity its power
    gives and a report whose every column is S's to T1's 1e-9 over the frame, each
    infinity and NaN in S's place, the expenses infinite in every month of cover but the
    first, where the factor is 1, and 0 outside it.  On the full grid; the NaN inflation of
    :data:`HELD_NONFINITE` holds the finite-base half by default.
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
        apart = [column for column in s_report.columns
                 if not np.isclose(sec_report[column].to_numpy(dtype=float),
                                   s_report[column].to_numpy(dtype=float),
                                   rtol=1e-9, atol=0.0, equal_nan=True).all()]
        assert not apart, apart
        expenses = sec_report["expenses"].to_numpy(dtype=float)
        assert [math.isinf(x) for x in expenses] == [
            t > 0 and proj.in_cover(t) for t in range(len(expenses))], expenses
        assert all(x == 0.0 for t, x in enumerate(expenses) if not proj.in_cover(t))
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


class _Recorded:
    """A model whose points are the committed pass's frames, for
    ``kr_sec_support.fingerprint_mismatches``: its ``Data`` gives the committed table, and
    each point's ``cells`` its recorded reports."""

    def __init__(self, record):
        table = _committed()
        self.name = SEC
        self.Data = type("Data", (), {"model_point_table": staticmethod(lambda: table)})
        self.record = record


def test_the_phase_1_fingerprint_is_reproduced(committed, monkeypatch):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2), so before it changes anything the model as M7 commits it is
    frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each column of ``result_cf()``
    and ``result_pols()``, its sum, its largest absolute value and its values at five fixed
    months.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``, krlib's C2 at
    1e-10, KRLIB-SEC-PLAN.md §4, *Decided at the first CI run*), with the same points,
    frames and columns exactly.  The comparison reads the committed pass's frames
    (:class:`_Recorded`), so that no point is projected twice and none held swept;
    ``python tools/gen_sec_fingerprint.py Child_KR_SEC --check`` runs the same comparison
    on the model itself.  Until the freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Child_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Child_KR_SEC in a commit of its own")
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


# Child_KR_SEC's fingerprint, frozen from the model as M7 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Child_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 1201, "months": (0, 300, 600, 900, 1200),
        "result_cf": {
            "pols_if": (651.7356182951658, 1.0, (
                1.0, 0.7372197790634444, 0.5935620501678152, 0.39474874557654216,
                0.01573467415662562)),
            "premiums": (5458037.934536929, 31000.0, (
                31000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (957652.5232309299, 1727.497865524383, (
                0.0, 507.76869059494254, 753.7697990734333, 1537.9857108835736, 0.0)),
            "claims_diagnosis": (2844503.4397637304, 6942.610760739235, (
                0.0, 286.79038536010546, 2415.7974046145637, 6430.588669446018, 0.0)),
            "claims_surgery": (1094506.2989921651, 2741.2995262871573, (
                0.0, 98.1552803815481, 908.7948908063316, 2519.599412191008, 0.0)),
            "claims_hospital": (5033285.216605633, 10877.562362571945, (
                0.0, 1620.2084403929261, 2921.8469454248448, 8912.361255608652, 0.0)),
            "claims_event": (466414.7324455577, 825.1950652773655, (
                0.0, 450.6730205916036, 291.566662050189, 404.2381457288703, 0.0)),
            "claims_liability": (195939.3565259581, 397.01457635880297, (
                0.0, 221.7764817426186, 165.0762316382964, 59.34844177411267, 0.0)),
            "claims_neonatal": (106330.71566469799, 50960.77033702015, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3693345.7286916473, 15452.174005445037, (
                0.0, 159.13694229455666, 1143.9559642439542, 8114.6177218317, 0.0)),
            "claims_lapse": (2695713.6444463665, 3634.35967471753, (
                66.04130186148664, 2908.2762933831414, 3634.35967471753, 2628.6226663610496,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (306.8990721102326, 122.13295817708449, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (79991.41628495834, 112.94038430248042, (
                30.166276173829722, 51.36377355329385, 49.73791530012319, 97.10411891861341,
                0.0)),
            "expenses": (1009668.2371368839, 116610.0, (
                116610.0, 483.7948755077805, 639.0498034976318, 697.2582026336269, 0.0)),
            "commissions": (365814.72547928203, 212940.0, (
                212940.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13085434.99980299, 298646.2075780353, (
                -298646.2075780353, -6787.944183802517, -12923.9552913669,
                -31401.724345377224, 0.0)),
        },
        "result_pols": {
            "pols_if": (651.7356182951658, 1.0, (
                1.0, 0.7372197790634444, 0.5935620501678152, 0.39474874557654216,
                0.01573467415662562)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (623.4132824294888, 1.0, (
                1.0, 0.7038168508549348, 0.5610152893055143, 0.3686086711809636,
                0.014479502541251158)),
            "pols_waived": (28.32233586567702, 0.033465443388170354, (
                0.0, 0.0334029282085095, 0.03254676086230093, 0.026140074395578573,
                0.0012551716153744623)),
            "pols_void": (0.004975732986288799, 0.0010055425391276573, (
                0.0010055425391276573, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4688979472027066, 0.001597648034567177, (
                0.0, 2.5768327098320616e-05, 0.00011813431110215646, 0.0007599322838779724,
                0.0)),
            "pols_lapse": (0.5103916456543808, 0.004260729152353977, (
                0.004260729152353977, 0.00047092405911302747, 0.00037531390183709334,
                0.00024616997310013126, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "age_man": (58999.0, 99.0, (
                -1.0, 24.0, 49.0, 74.0, 99.0)),
            "mort_rate": (36.607094960000005, 0.28419724, (
                0.0, 0.00041936, 0.0023857, 0.02285821, 0.28419724)),
            "lapse_rate": (10.71868384958151, 0.05000000000000001, (
                0.05000000000000001, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.5142852979545227, 0.0041887834992132555, (
                0.0008464124999999489, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 1141, "months": (0, 285, 570, 855, 1140),
        "result_cf": {
            "pols_if": (620.0842160454463, 1.0, (
                1.0, 0.7471570954422966, 0.5986939856449541, 0.3844192050805088,
                0.013870861632093355)),
            "premiums": (5323087.494669037, 27000.0, (
                27000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (975414.2475967158, 1774.26218706988, (
                257.33586660897646, 548.2198426059437, 847.3747447091328,
                1668.5364585951309, 0.0)),
            "claims_diagnosis": (2932128.4970704014, 7168.042638108919, (
                112.50556955499924, 407.5404905882867, 3122.1760861118332,
                6469.330657922964, 0.0)),
            "claims_surgery": (1128131.2024666937, 2830.4238974701343, (
                44.87734736177695, 138.51682658063348, 1190.887132448181,
                2525.0991245034006, 0.0)),
            "claims_hospital": (4980147.341121169, 11172.023984844396, (
                2146.666666666667, 1764.977735084163, 3455.6216831348324, 9951.86000360442,
                0.0)),
            "claims_event": (462858.18459226144, 886.0151695174262, (
                722.9259031555913, 397.4744505979679, 307.38638536497575,
                435.94203326399685, 0.0)),
            "claims_liability": (187967.62249402562, 446.19068158715584, (
                271.12019638765975, 224.7659065071914, 161.93306920845333,
                96.32574755979589, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3778316.9546383778, 15936.730379366505, (
                0.13500742556954437, 181.63269708407574, 1380.0563973504516,
                9430.24805475626, 0.0)),
            "claims_lapse": (2512590.650478327, 3607.9909760285163, (
                57.5802986645691, 2884.5872070445685, 3573.8237535575195,
                2619.4113532356128, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (79710.97465716061, 115.89315478739034, (
                83.20169290916834, 48.549223116202604, 55.16457136114643, 106.045886476381,
                0.0)),
            "expenses": (934675.2689003486, 112315.0, (
                112315.0, 478.32821122579605, 613.4413477458527, 630.4161141570717, 0.0)),
            "commissions": (355522.06134803034, 205335.0, (
                205335.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13004375.510694472, 294346.34854873497, (
                -294346.34854873497, -7074.592590434829, -14707.86517099238,
                -33933.215434075035, 0.0)),
        },
        "result_pols": {
            "pols_if": (620.0842160454463, 1.0, (
                1.0, 0.7471570954422966, 0.5986939856449541, 0.3844192050805088,
                0.013870861632093355)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (616.598112911781, 1.0, (
                1.0, 0.7427345747825059, 0.5944107627030252, 0.3810959313532166,
                0.013726009832872093)),
            "pols_waived": (3.4861031336652997, 0.004430290312888127, (
                0.0, 0.0044225206597906805, 0.004283222941928964, 0.0033232737272921816,
                0.00014485179922126164)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4803433625723939, 0.001634387076124768, (
                1.0000550042188472e-05, 3.129191984854332e-05, 0.00015354842556437328,
                0.0009158497127974987, 0.0)),
            "pols_lapse": (0.505785775795512, 0.0042652073084866, (
                0.0042652073084866, 0.000496960476434426, 0.0003976323081120902,
                0.0002543927923878296, 0.0)),
            "pols_maturity": (0.013870861632093355, 0.013870861632093355, (
                0.0, 0.0, 0.0, 0.0, 0.013870861632093355)),
            "age": (59380.0, 100.0, (
                5.0, 28.0, 52.0, 76.0, 100.0)),
            "age_man": (59380.0, 100.0, (
                5.0, 28.0, 52.0, 76.0, 100.0)),
            "mort_rate": (38.01457828, 0.31, (
                0.00012, 0.00050246, 0.00307333, 0.02821744, 0.31)),
            "lapse_rate": (10.23868384958151, 0.05000000000000001, (
                0.05000000000000001, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.06611698565194635, 0.0005160398901536967, (
                0.0001935840000000244, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 1141, "months": (0, 285, 570, 855, 1140),
        "result_cf": {
            "pols_if": (657.1237461842825, 1.0, (
                1.0, 0.7492678000675378, 0.611450264772808, 0.4550606637790885,
                0.04912710547390049)),
            "premiums": (4852080.136590699, 24600.0, (
                24600.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (872746.1575156902, 1776.1550846267407, (
                181.32169655038498, 377.224879680257, 615.4869010192281, 1455.444042180378,
                0.0)),
            "claims_diagnosis": (2774097.13665555, 4983.626037154369, (
                104.17135765217189, 952.4659798939986, 3133.481373129891, 4832.692896268477,
                0.0)),
            "claims_surgery": (997677.3887263957, 1869.9376239097696, (
                41.33530730307533, 281.3003207615078, 1108.6977857775246,
                1825.2481766959409, 0.0)),
            "claims_hospital": (6058152.214616425, 13367.559462165687, (
                1901.3333333333333, 2398.198304798715, 3705.6982233206204,
                10733.847823812157, 0.0)),
            "claims_event": (487679.3253870258, 809.6822124538865, (
                513.0732293658014, 226.2155849446576, 304.14905913715626, 698.9329753639993,
                0.0)),
            "claims_liability": (167227.43005627292, 381.51385359087504, (
                231.8192706696598, 191.51136009422382, 141.45682613351894,
                98.03139658107217, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2400466.736018211, 12484.819178419162, (
                0.10250469821678765, 73.08598139165888, 536.8034517869504,
                4613.454384763942, 0.0)),
            "claims_lapse": (2463664.7423045547, 3373.8496355924426, (
                52.46223213983138, 2633.0285601489336, 3322.0037208566405,
                2824.689817717483, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (80504.0248206167, 144.49220822949803, (
                63.246245454809944, 36.83239491723875, 53.283876171354365, 107.963257355558,
                0.0)),
            "expenses": (968716.0249442998, 102367.0, (
                102367.0, 479.67947935130314, 626.5118466117851, 746.2623395864679, 0.0)),
            "commissions": (323984.6155301299, 187083.0, (
                187083.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-12742835.659984473, 267938.8651771673, (
                -267938.8651771673, -7649.542845982494, -13547.57306394467,
                -27936.567110325475, 0.0)),
        },
        "result_pols": {
            "pols_if": (657.1237461842825, 1.0, (
                1.0, 0.7492678000675378, 0.611450264772808, 0.4550606637790885,
                0.04912710547390049)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (652.7367365947684, 1.0, (
                1.0, 0.7440875123522702, 0.6063417445079529, 0.4504677411058904,
                0.04852832377954905)),
            "pols_waived": (4.3870095895141255, 0.005184322675927269, (
                0.0, 0.005180287715267563, 0.005108520264855128, 0.004592922673198084,
                0.0005987816943514475)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4209051347313302, 0.001855142226829097, (
                8.333715302177858e-06, 1.3819773250160324e-05, 6.555298764697432e-05,
                0.0004917631532636237, 0.0)),
            "pols_lapse": (0.5299677597947707, 0.004265222125189543, (
                0.004265222125189543, 0.00049787739002171, 0.00040567412178814903,
                0.0003010929026067471, 0.0)),
            "pols_maturity": (0.04912710547390049, 0.04912710547390049, (
                0.0, 0.0, 0.0, 0.0, 0.04912710547390049)),
            "age": (59380.0, 100.0, (
                5.0, 28.0, 52.0, 76.0, 100.0)),
            "age_man": (59380.0, 100.0, (
                5.0, 28.0, 52.0, 76.0, 100.0)),
            "mort_rate": (24.551771639999995, 0.24, (
                0.0001, 0.00022131, 0.00128575, 0.01289105, 0.24)),
            "lapse_rate": (10.23868384958151, 0.05000000000000001, (
                0.05000000000000001, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.07797984209942932, 0.0007829665599948799, (
                0.0001719040000000005, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 1201, "months": (0, 300, 600, 900, 1200),
        "result_cf": {
            "pols_if": (651.7356182951658, 1.0, (
                1.0, 0.7372197790634444, 0.5935620501678152, 0.39474874557654216,
                0.01573467415662562)),
            "premiums": (4257269.588938804, 24180.0, (
                24180.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (957652.5232309299, 1727.497865524383, (
                0.0, 507.76869059494254, 753.7697990734333, 1537.9857108835736, 0.0)),
            "claims_diagnosis": (2844503.4397637304, 6942.610760739235, (
                0.0, 286.79038536010546, 2415.7974046145637, 6430.588669446018, 0.0)),
            "claims_surgery": (1094506.2989921651, 2741.2995262871573, (
                0.0, 98.1552803815481, 908.7948908063316, 2519.599412191008, 0.0)),
            "claims_hospital": (5033285.216605633, 10877.562362571945, (
                0.0, 1620.2084403929261, 2921.8469454248448, 8912.361255608652, 0.0)),
            "claims_event": (466414.7324455577, 825.1950652773655, (
                0.0, 450.6730205916036, 291.566662050189, 404.2381457288703, 0.0)),
            "claims_liability": (195939.3565259581, 397.01457635880297, (
                0.0, 221.7764817426186, 165.0762316382964, 59.34844177411267, 0.0)),
            "claims_neonatal": (106330.71566469799, 50960.77033702015, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2880809.668379484, 12052.695724247127, (
                0.0, 124.12681498975421, 892.2856521102843, 6329.401823028726, 0.0)),
            "claims_lapse": (974690.7704068889, 1417.4002731398368, (
                51.512215451959584, 1134.2277544194253, 1417.4002731398368,
                1025.1628398808093, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (239.3812762459814, 95.2637073781259, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (79991.41628495834, 112.94038430248042, (
                30.166276173829722, 51.36377355329385, 49.73791530012319, 97.10411891861341,
                0.0)),
            "expenses": (924404.6198569776, 91043.79999999999, (
                91043.79999999999, 483.7948755077805, 639.0498034976318, 697.2582026336269,
                0.0)),
            "commissions": (285335.48587383993, 166093.2, (
                166093.2, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-11586834.036368264, 233038.6784916258, (
                -233038.6784916258, -4978.885517533999, -10455.325577655536,
                -28013.04862009401, 0.0)),
        },
        "result_pols": {
            "pols_if": (651.7356182951658, 1.0, (
                1.0, 0.7372197790634444, 0.5935620501678152, 0.39474874557654216,
                0.01573467415662562)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (623.4132824294888, 1.0, (
                1.0, 0.7038168508549348, 0.5610152893055143, 0.3686086711809636,
                0.014479502541251158)),
            "pols_waived": (28.32233586567702, 0.033465443388170354, (
                0.0, 0.0334029282085095, 0.03254676086230093, 0.026140074395578573,
                0.0012551716153744623)),
            "pols_void": (0.004975732986288799, 0.0010055425391276573, (
                0.0010055425391276573, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4688979472027066, 0.001597648034567177, (
                0.0, 2.5768327098320616e-05, 0.00011813431110215646, 0.0007599322838779724,
                0.0)),
            "pols_lapse": (0.5103916456543808, 0.004260729152353977, (
                0.004260729152353977, 0.00047092405911302747, 0.00037531390183709334,
                0.00024616997310013126, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "age_man": (58999.0, 99.0, (
                -1.0, 24.0, 49.0, 74.0, 99.0)),
            "mort_rate": (36.607094960000005, 0.28419724, (
                0.0, 0.00041936, 0.0023857, 0.02285821, 0.28419724)),
            "lapse_rate": (10.71868384958151, 0.05000000000000001, (
                0.05000000000000001, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.5142852979545227, 0.0041887834992132555, (
                0.0008464124999999489, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 1201, "months": (0, 300, 600, 900, 1200),
        "result_cf": {
            "pols_if": (473.8859535228639, 1.0, (
                1.0, 0.4786703582970143, 0.4140543004469843, 0.2931856406950727,
                0.011007484228122415)),
            "premiums": (4334457.63292205, 28000.0, (
                28000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (705193.3920068499, 1317.952095389109, (
                425.65754417589477, 334.91884037370977, 543.4333876514, 1205.48021712098,
                0.0)),
            "claims_diagnosis": (2100260.55445179, 5149.216022413897, (
                190.01305782917476, 202.56869291974954, 1849.502603823204,
                4887.040028121077, 0.0)),
            "claims_surgery": (808513.8628504428, 2033.1751166027434, (
                72.67207996297653, 69.2077575352748, 698.8416312858309, 1912.2416768074306,
                0.0)),
            "claims_hospital": (3793539.750299043, 8298.769216786075, (
                7666.666666666668, 1070.668877240878, 2133.207755902863, 7088.050107687931,
                0.0)),
            "claims_event": (342527.1558569672, 625.2179666837384, (
                233.85446309731606, 282.6087609529319, 204.83488805252577,
                315.9362573116382, 0.0)),
            "claims_liability": (144004.91491170932, 348.8062259644129, (
                120.22056386719714, 143.99753098384338, 114.15297981040827,
                44.07895179092733, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2845397.2871385603, 12414.743814983645, (
                2.9200140282448217, 108.10469406478602, 869.7626258770288,
                6704.141453576265, 0.0)),
            "claims_lapse": (484860.1761258519, 795.118709932448, (
                59.695615904252264, 175.31355174172785, 786.8796180852929,
                608.3525958629622, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (59327.136211364224, 86.65053508069755, (
                48.72381512511459, 32.73443509248717, 35.722194519778675, 76.42383670161783,
                0.0)),
            "expenses": (779230.7873532879, 116460.0, (
                116460.0, 314.1237836778649, 445.78543938782, 517.8638188462496, 0.0)),
            "commissions": (333143.7854078477, 212940.0, (
                212940.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-8061541.169691665, 310220.42382065684, (
                -310220.42382065684, -2734.2469245832535, -7682.123124396152,
                -23359.60894382708, 0.0)),
        },
        "result_pols": {
            "pols_if": (473.8859535228639, 1.0, (
                1.0, 0.4786703582970143, 0.4140543004469843, 0.2931856406950727,
                0.011007484228122415)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (452.06069828852503, 1.0, (
                1.0, 0.4531784668338817, 0.38923617516389275, 0.2734243228771303,
                0.010174006942616783)),
            "pols_waived": (21.825255234338776, 0.025540879081365438, (
                0.0, 0.025491891463132656, 0.0248181252830916, 0.01976131781794237,
                0.000833477285505632)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.36047128188398964, 0.001249123365198625, (
                0.00020857243058891584, 1.7504905381235106e-05, 8.981884953787763e-05,
                0.000627841470898913, 0.0)),
            "pols_lapse": (0.628521233887888, 0.004263972564589448, (
                0.004263972564589448, 0.00018925154988786965, 0.00016251933554849743,
                0.00011394419143946518, 0.0)),
            "pols_maturity": (0.011007484228122415, 0.011007484228122415, (
                0.0, 0.0, 0.0, 0.0, 0.011007484228122415)),
            "age": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "age_man": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "mort_rate": (38.05388392, 0.31, (
                0.0025, 0.00043875, 0.0026, 0.02539685, 0.31)),
            "lapse_rate": (13.204999999999998, 0.05, (
                0.05, 0.005, 0.005, 0.005, 0.005)),
            "waiver_rate": (0.5212759307971657, 0.0041887834992132555, (
                0.0012840629533810155, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 1321, "months": (0, 330, 660, 990, 1320),
        "result_cf": {
            "pols_if": (685.9667451621023, 1.0, (
                1.0, 0.7241307161213203, 0.5734220503184037, 0.37286112274637273,
                0.0008271759867115375)),
            "premiums": (3631234.5259069935, 20442.0, (
                20442.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (863526.7845587027, 1708.8933295561164, (
                0.0, 358.5646002552202, 623.946351095469, 1655.4729301983673, 0.0)),
            "claims_diagnosis": (2687523.2925295974, 4788.8245738146725, (
                0.0, 821.2108850829051, 3109.8451100286466, 4492.117620115217, 0.0)),
            "claims_surgery": (966651.9847024131, 1796.7553564685602, (
                0.0, 242.0208530754932, 1114.8515794241773, 1675.2818150696198, 0.0)),
            "claims_hospital": (6114140.923396649, 12859.190980060912, (
                0.0, 2258.050239125141, 3837.326630608933, 12571.491967758082, 0.0)),
            "claims_event": (490536.2917241045, 778.7608794369789, (
                0.0, 223.33675907958778, 310.12645159604506, 769.9674927658809, 0.0)),
            "claims_liability": (173826.89684701085, 338.2943530669774, (
                0.0, 185.08637141206123, 130.31518207069075, 76.63120979655338, 0.0)),
            "claims_neonatal": (107374.15003142251, 51476.63355170895, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2704571.6921356223, 12568.348094397994, (
                0.0, 54.80610477719584, 481.8876362385644, 6148.383392490459, 0.0)),
            "claims_lapse": (2008247.6833017194, 2508.3363415310296, (
                43.550813867361974, 2028.7928912499851, 2508.1231007253114,
                1696.2466111386655, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (61.12866191956053, 40.6816149557701, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (81904.19017292294, 139.1112968050115, (
                30.166276173829722, 35.25243377368098, 52.941425173701745,
                125.82724018316688, 0.0)),
            "expenses": (950736.4417406875, 76942.09, (
                76942.09, 499.32313034969127, 681.6223582075968, 764.0490932613602, 0.0)),
            "commissions": (242013.52266685327, 140251.41, (
                140251.41, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13759880.45656263, 196825.2170900412, (
                -196825.2170900412, -6706.444268180962, -12850.985825169135,
                -29975.469372777374, 0.0)),
        },
        "result_pols": {
            "pols_if": (685.9667451621023, 1.0, (
                1.0, 0.7241307161213203, 0.5734220503184037, 0.37286112274637273,
                0.0008271759867115375)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (672.4535101870151, 1.0, (
                1.0, 0.709524620766908, 0.5590684560430457, 0.36129244888982737,
                0.0007954112374912272)),
            "pols_waived": (13.513234975087183, 0.014625954204156515, (
                0.0, 0.014606095354412277, 0.014353594275358001, 0.011568673856545359,
                3.176474922031034e-05)),
            "pols_void": (0.003000839204897909, 0.0010055425391276573, (
                0.0010055425391276573, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4532014523454687, 0.0017870431695127063, (
                0.0, 1.2825000748633555e-05, 7.186441448916891e-05, 0.0008742140544303343,
                0.0)),
            "pols_lapse": (0.5429705324629199, 0.004260915161663436, (
                0.004260915161663436, 0.00047475131565872196, 0.0003740390592033179,
                0.0002411825243442719, 0.0)),
            "pols_maturity": (0.0008271759867115375, 0.0008271759867115375, (
                0.0, 0.0, 0.0, 0.0, 0.0008271759867115375)),
            "age": (72050.0, 110.0, (
                0.0, 27.0, 55.0, 82.0, 110.0)),
            "age_man": (71719.0, 109.0, (
                -1.0, 27.0, 54.0, 82.0, 109.0)),
            "mort_rate": (63.575908319999996, 0.44785584, (
                0.0, 0.00021251, 0.00150287, 0.02777533, 0.44785584)),
            "lapse_rate": (11.67868384958151, 0.05000000000000001, (
                0.05000000000000001, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.2212529353747129, 0.0018095779933740008, (
                0.00032284999999998565, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 1021, "months": (0, 255, 510, 765, 1020),
        "result_cf": {
            "pols_if": (559.6440269511603, 1.0, (
                1.0, 0.7595968964694452, 0.6128153420280347, 0.378241501695295,
                0.015103877328804095)),
            "premiums": (6676817.548466918, 34000.0, (
                34000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (1024506.6291610696, 1929.1594278050327, (
                439.68157480450685, 659.6441539422552, 1053.0175920275567,
                1831.0996386501083, 0.0)),
            "claims_diagnosis": (3173829.9413814, 7795.732726094749, (
                9.166743820676615, 906.6855831148677, 4713.319909557334, 6485.4807442887495,
                0.0)),
            "claims_surgery": (1221511.8040923001, 3078.451840628053, (
                4.750038729794959, 317.75170330336886, 1832.5944870436545,
                2517.6313183307093, 0.0)),
            "claims_hospital": (5205884.9400757095, 12147.367821449074, (
                1686.666666666667, 2215.8142591255796, 4709.653153568508,
                11228.134135616052, 0.0)),
            "claims_event": (399544.8363609788, 972.216095349987, (
                972.216095349987, 360.6613316757784, 345.37703626073045, 475.12662104336795,
                0.0)),
            "claims_liability": (153302.58925543487, 396.4269806799548, (
                240.8845241803137, 228.50814916498342, 158.02061059736977, 94.7777710567521,
                0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5236434.522397103, 22819.24219016806, (
                0.226683290588503, 365.82399564181054, 2493.664450853379,
                14468.704235479143, 0.0)),
            "claims_lapse": (2646035.7457812186, 4265.080912128868, (
                72.508127896349, 3478.8378302475458, 4215.875600832779, 3215.860271135871,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (75623.27258853319, 126.04139250787384, (
                97.85848047947354, 49.71792690516597, 67.8147470078723, 117.34276540276203,
                0.0)),
            "expenses": (928676.3404011418, 141330.0, (
                141330.0, 462.80370058057986, 568.7179302336438, 534.6752981206412, 0.0)),
            "commissions": (446904.9143837047, 258570.0, (
                258570.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13835437.987411676, 369423.95893521834, (
                -369423.95893521834, -9046.248633701936, -20158.05551798283,
                -40968.83279912416, 0.0)),
        },
        "result_pols": {
            "pols_if": (559.6440269511603, 1.0, (
                1.0, 0.7595968964694452, 0.6128153420280347, 0.378241501695295,
                0.015103877328804095)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (553.4578709090689, 1.0, (
                1.0, 0.7502953489963224, 0.6039347899097799, 0.3717575953027924,
                0.014797751770179397)),
            "pols_waived": (6.186156042091376, 0.009310729090590256, (
                0.0, 0.009301547473122751, 0.008880552118254798, 0.0064839063925026495,
                0.0003061255586246985)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5211592507020832, 0.001778063617248877, (
                1.3334311211088412e-05, 5.278936946120431e-05, 0.00023893364635106497,
                0.0011158750906569016, 0.0)),
            "pols_lapse": (0.46373687196911223, 0.004265183993902882, (
                0.004265183993902882, 0.0005020054936373423, 0.00040394950873391997,
                0.00024801795054972536, 0.0)),
            "pols_maturity": (0.015103877328804095, 0.015103877328804095, (
                0.0, 0.0, 0.0, 0.0, 0.015103877328804095)),
            "age": (58240.0, 100.0, (
                15.0, 36.0, 57.0, 78.0, 100.0)),
            "age_man": (58240.0, 100.0, (
                15.0, 36.0, 57.0, 78.0, 100.0)),
            "mort_rate": (38.001251679999996, 0.31, (
                0.00016, 0.00083364, 0.00466872, 0.03483317, 0.31)),
            "lapse_rate": (9.278683849581512, 0.05000000000000001, (
                0.05000000000000001, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.14107288491789083, 0.0011756760260708266, (
                0.00021916799999999181, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 841, "months": (0, 210, 420, 630, 840),
        "result_cf": {
            "pols_if": (307.9125092039986, 1.0, (
                1.0, 0.5758948425385383, 0.31161538014345064, 0.1184568004361084,
                0.0038864971551818965)),
            "premiums": (12676535.194125881, 71000.0, (
                71000.0, 40888.53382023622, 0.0, 0.0, 0.0)),
            "claims_disability": (531876.2984607454, 811.343055548201, (
                757.565522481407, 685.2082529980923, 766.5820684944879, 698.4321896697999,
                0.0)),
            "claims_diagnosis": (2658370.5603819527, 5944.357895496193, (
                366.71128619714113, 2925.637873778549, 5695.91477821241, 3533.7567388302355,
                0.0)),
            "claims_surgery": (944201.365418284, 2167.8551366936967, (
                101.67837159147375, 1018.762906519916, 2081.1644307292095,
                1236.5297171974858, 0.0)),
            "claims_hospital": (2562388.234648188, 4917.022340733723, (
                2453.3333333333335, 2588.7407044833276, 3901.8412436329463,
                4431.669618935567, 0.0)),
            "claims_event": (189083.48646535137, 496.3744134383941, (
                496.3744134383941, 278.9132199129368, 219.8301753921369, 178.91974566751338,
                0.0)),
            "claims_liability": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4265023.982657531, 15985.842067471613, (
                1.627493638107158, 1160.7779384674664, 4715.851125198695, 13677.52919406106,
                0.0)),
            "claims_lapse": (8649699.969639838, 18936.265645399108, (
                89.9901000157111, 17560.780734927397, 15044.084938860582, 7528.260870785599,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (39372.3812058428, 63.42945091479056, (
                61.047816401145205, 48.6616716678688, 54.38495571975754, 51.06352138891553,
                0.0)),
            "expenses": (1115390.6842239208, 294695.0, (
                294695.0, 2370.1930143609598, 249.27853727913075, 134.0074696431618, 0.0)),
            "commissions": (895050.7584745155, 539955.0, (
                539955.0, 1226.6560146070865, 0.0, 0.0, 0.0)),
            "net_cf": (-9173922.52745029, 767978.3283370967, (
                -767978.3283370967, 11024.201488512617, -32728.932253519353,
                -31470.169066179336, 0.0)),
        },
        "result_pols": {
            "pols_if": (307.9125092039986, 1.0, (
                1.0, 0.5758948425385383, 0.31161538014345064, 0.1184568004361084,
                0.0038864971551818965)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (307.9125092039986, 1.0, (
                1.0, 0.5758948425385383, 0.31161538014345064, 0.1184568004361084,
                0.0038864971551818965)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.21609799458509465, 0.0006087047459637877, (
                4.584489121428614e-05, 9.648549705708373e-05, 0.00024743122628177695,
                0.0005430797706765368, 0.0)),
            "pols_lapse": (0.7800155082597211, 0.0025349323948087635, (
                0.0025349323948087635, 0.001459676826867449, 0.0007893328872956415,
                0.00029891701412522947, 0.0)),
            "pols_maturity": (0.0038864971551818965, 0.0038864971551818965, (
                0.0, 0.0, 0.0, 0.0, 0.0038864971551818965)),
            "age": (54280.0, 100.0, (
                30.0, 47.0, 65.0, 82.0, 100.0)),
            "age_man": (54280.0, 100.0, (
                30.0, 47.0, 65.0, 82.0, 100.0)),
            "mort_rate": (37.93588996, 0.31, (
                0.00055, 0.00200863, 0.00948683, 0.05364922, 0.31)),
            "lapse_rate": (25.230000000000008, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 361, "months": (0, 90, 180, 270, 360),
        "result_cf": {
            "pols_if": (286.8568613720672, 1.0, (
                1.0, 0.8152116724100097, 0.7782561771978332, 0.7556069527028679,
                0.7105645954754889)),
            "premiums": (595617.236360535, 3026.0, (
                3026.0, 2462.518413184361, 2347.6725600982936, 0.0, 0.0)),
            "claims_disability": (18114.935372616812, 73.35072505205017, (
                70.35407887404644, 30.312471266720543, 46.91205856998925, 68.92341160946191,
                0.0)),
            "claims_diagnosis": (21933.302496643253, 204.30709517115375, (
                33.83539672308089, 16.05915867162272, 27.33410461170223, 96.65526153780847,
                0.0)),
            "claims_surgery": (6748.857400592644, 60.424638265597196, (
                12.909188030979513, 6.244031367311203, 8.398927062808763,
                28.240566789571385, 0.0)),
            "claims_hospital": (177151.8059728035, 1679.0, (
                1679.0, 341.1775658285071, 340.0979494354531, 517.9428446384454, 0.0)),
            "claims_event": (32090.84280547002, 138.96033051782166, (
                52.18819932814034, 117.60710051588042, 108.75439066038321,
                64.83007147613833, 0.0)),
            "claims_liability": (86900.81423298371, 339.829019459542, (
                102.15929613299313, 327.71941379092385, 159.26123583931863,
                193.13163490508254, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1137.465575229876, 8.11774460339711, (
                0.2713466600988106, 1.1013176974491798, 2.775890993173738,
                6.923797877938383, 0.0)),
            "claims_lapse": (50520.87439661, 330.94461209996706, (
                6.452062282661372, 146.98392267494162, 73.66975051479943,
                318.81492774040225, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (16343.870276984284, 61.76801621123803, (
                42.925949594920795, 55.507412675004176, 49.67993037313897,
                36.046192387622256, 0.0)),
            "expenses": (196532.74238720167, 12942.77, (
                12942.77, 501.42185073146516, 536.3557672032097, 471.91067483285775, 0.0)),
            "commissions": (39816.996134833054, 23012.730000000003, (
                23012.730000000003, 73.87555239553083, 70.43017680294881, 0.0, 0.0)),
            "net_cf": (-51675.27069143389, 34929.59551762693, (
                -34929.59551762693, 844.5086155690044, 924.0023780313676,
                -1803.4193837953287, 0.0)),
        },
        "result_pols": {
            "pols_if": (286.8568613720672, 1.0, (
                1.0, 0.8152116724100097, 0.7782561771978332, 0.7556069527028679,
                0.7105645954754889)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (285.99305522756407, 1.0, (
                1.0, 0.8137866533986653, 0.7758336285850276, 0.7519568655053605,
                0.7069200525431335)),
            "pols_waived": (0.8638061445031258, 0.0036515965073942343, (
                0.0, 0.0014250190113444053, 0.0024225486128056466, 0.003650087197507477,
                0.003644542932355428)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.005262076166559797, 0.00017934346338321916, (
                0.00017934346338321916, 5.890138396235056e-06, 6.4857654129280255e-06,
                1.09269455832615e-05, 0.0)),
            "pols_lapse": (0.28417332835795206, 0.004264416578097404, (
                0.004264416578097404, 0.0007861089026192356, 0.00017212661485732118,
                0.0005031448675951406, 0.0)),
            "pols_maturity": (0.7105645954754889, 0.7105645954754889, (
                0.0, 0.0, 0.0, 0.0, 0.7105645954754889)),
            "age": (5250.0, 30.0, (
                0.0, 7.0, 15.0, 22.0, 30.0)),
            "age_man": (5250.0, 30.0, (
                0.0, 7.0, 15.0, 22.0, 30.0)),
            "mort_rate": (0.07443923999999999, 0.00215, (
                0.00215, 8.67e-05, 0.0001, 0.00017352, 0.00024)),
            "lapse_rate": (3.9986838495815085, 0.05000000000000001, (
                0.05000000000000001, 0.01153071539079969, 0.002659147948472495, 0.008,
                0.008)),
            "waiver_rate": (0.053415547369735084, 0.00043517636087020417, (
                0.0003861172000000357, 0.00016143450276540072, 0.00022360799999998626, 0.0,
                0.0)),
        },
    },
    10: {"rows": 1201, "months": (0, 300, 600, 900, 1200),
        "result_cf": {
            "pols_if": (607.5678148625808, 1.0, (
                1.0, 0.6782664489327138, 0.5583578312987981, 0.35977022484977444,
                0.010114940801653169)),
            "premiums": (6429264.38796641, 25650.0, (
                25650.0, 16170.328045171416, 0.0, 0.0, 0.0)),
            "claims_disability": (867081.6609515934, 1543.7081534121746, (
                0.0, 467.1638993280545, 709.0636441298452, 1401.705442311618, 0.0)),
            "claims_diagnosis": (2588430.9037877605, 6394.012323355765, (
                0.0, 263.85658902608344, 2272.5162420954816, 5860.776905431379, 0.0)),
            "claims_surgery": (996249.2562836062, 2524.6846693768944, (
                0.0, 90.30608694867651, 854.8941836537346, 2296.3387653870373, 0.0)),
            "claims_hospital": (4534281.976752633, 9720.290857351973, (
                0.0, 1490.64506488444, 2748.551938880165, 8122.640663973986, 0.0)),
            "claims_event": (428962.60734224913, 773.3872489813942, (
                0.0, 414.6340046583864, 274.2738169587254, 368.41877323592905, 0.0)),
            "claims_liability": (182961.84320815382, 372.08900529772757, (
                0.0, 204.04165894660767, 155.2855454126118, 54.08960124843798, 0.0)),
            "claims_neonatal": (106240.86103133664, 50948.9132534496, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4639169.316834105, 19139.040753393238, (
                0.0, 172.87234872881623, 1522.090700258028, 10470.654258242866, 0.0)),
            "claims_lapse": (3092201.3627012605, 4597.1412517185845, (
                57.523902544172714, 714.9405063425946, 4597.1412517185845,
                3251.8213088294196, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (267.2771096414506, 106.35884358228873, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (73883.58611763085, 103.76290383113061, (
                30.166276173829722, 47.327499543224974, 47.12174014650639,
                90.60198810081846, 0.0)),
            "expenses": (993039.8357742383, 99962.5, (
                99962.5, 1253.6236030438974, 601.1477018653384, 635.4744458363552, 0.0)),
            "commissions": (366407.30140510725, 182520.0, (
                182520.0, 485.10984135514246, 0.0, 0.0, 0.0)),
            "net_cf": (-12439913.401332907, 256920.190178718, (
                -256920.190178718, 10565.80694236549, -13782.08676511902,
                -32552.52215259785, 0.0)),
        },
        "result_pols": {
            "pols_if": (607.5678148625808, 1.0, (
                1.0, 0.6782664489327138, 0.5583578312987981, 0.35977022484977444,
                0.010114940801653169)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (602.5753769178273, 1.0, (
                1.0, 0.673763668548809, 0.5519488420979579, 0.35473518198153153,
                0.009942436499182937)),
            "pols_waived": (4.992437944753522, 0.006577580719513222, (
                0.0, 0.004502780383904835, 0.00640898920084021, 0.0050350428682429255,
                0.00017250430247023153)),
            "pols_void": (0.0049754984431953815, 0.0010055425391276573, (
                0.0010055425391276573, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.44526238130970563, 0.0014867000171672727, (
                0.0, 2.607898092095345e-05, 0.00012225392444306519, 0.0007626691503393459,
                0.0)),
            "pols_lapse": (0.5396471794454458, 0.004261029818086868, (
                0.004261029818086868, 0.0001078536848815162, 0.0003692411754085531,
                0.00023685853180644562, 0.0)),
            "pols_maturity": (0.010114940801653169, 0.010114940801653169, (
                0.0, 0.0, 0.0, 0.0, 0.010114940801653169)),
            "age": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "age_man": (58999.0, 99.0, (
                -1.0, 24.0, 49.0, 74.0, 99.0)),
            "mort_rate": (40.267804456000015, 0.31261696400000005, (
                0.0, 0.00046129600000000004, 0.00262427, 0.025144031, 0.31261696400000005)),
            "lapse_rate": (11.261720309123083, 0.05000000000000001, (
                0.05000000000000001, 0.0019193831036664845, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.11176577149130817, 0.0007401156244647433, (
                0.0, 0.0005160398901536967, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 1198, "months": (0, 299, 598, 897, 1197),
        "result_cf": {
            "pols_if": (648.75131894635, 0.9844932381645236, (
                0.9844932381645236, 0.7362267432079168, 0.5930686019548759,
                0.39474874557654216, 0.01573467415662562)),
            "premiums": (5365531.196508739, 30512.77608717432, (
                30512.77608717432, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (957652.5232309297, 1727.497865524383, (
                0.0, 507.084725608659, 753.1431647388844, 1537.9857108835736, 0.0)),
            "claims_diagnosis": (2844503.43976373, 6942.610760739235, (
                0.0, 286.389332192488, 2413.1511537366055, 6430.588669446018, 0.0)),
            "claims_surgery": (1094506.2989921654, 2741.2995262871573, (
                0.0, 98.01792600544246, 907.7792014645682, 2519.599412191008, 0.0)),
            "claims_hospital": (5033285.216605633, 10877.562362571945, (
                0.0, 1618.0260178366805, 2919.417915210911, 8912.361255608652, 0.0)),
            "claims_event": (466414.7324455577, 825.1950652773655, (
                0.0, 450.0659635357892, 291.32427282011497, 404.2381457288703, 0.0)),
            "claims_liability": (195939.3565259581, 397.01457635880297, (
                0.0, 221.47774857709916, 164.9389981822868, 59.34844177411267, 0.0)),
            "claims_neonatal": (106330.71566469797, 50960.77033702015, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3693345.728691647, 15452.174005445037, (
                0.0, 159.45866736988393, 1143.9832381638316, 8114.6177218317, 0.0)),
            "claims_lapse": (2695519.8026570594, 3634.35967471753, (
                61.83063293557774, 2913.9790506840877, 3634.3128919118517,
                2628.6226663610496, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (214.1982924096752, 122.13295817708449, (
                92.0653342325907, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (79901.39108661658, 112.94038430248042, (
                29.698494913738934, 51.29451142364288, 49.69439294266161, 97.10411891861341,
                0.0)),
            "expenses": (886120.8956228793, 1919.4360996245255, (
                1919.4360996245255, 482.34656870294657, 636.4146228323866, 693.814847023377,
                0.0)),
            "commissions": (152874.72547928197, 880.9294783452093, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-12841077.828549828, 36465.96561739212, (
                28409.745525467883, -6788.140511936719, -12914.159852004103,
                -31398.280989766972, 0.0)),
        },
        "result_pols": {
            "pols_if": (648.75131894635, 0.9844932381645236, (
                0.9844932381645236, 0.7362267432079168, 0.5930686019548759,
                0.39474874557654216, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (620.4291941059988, 0.9842830995862684, (
                0.9842830995862684, 0.7028261500494473, 0.560528318745875,
                0.3686086711809636, 0.014479502541251158)),
            "pols_waived": (28.322124840351172, 0.033465443388170354, (
                0.00021013857825521033, 0.03340059315846956, 0.03254028320900085,
                0.026140074395578573, 0.0012551716153744623)),
            "pols_void": (0.0019748930415634846, 0.0009899498304579645, (
                0.0009899498304579645, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4688979472027065, 0.001597648034567177, (
                0.0, 2.573361713329756e-05, 0.0001180361020527678, 0.0007599322838779724,
                0.0)),
            "pols_lapse": (0.4978857237636296, 0.003989073092617919, (
                0.003989073092617919, 0.00047026118091663305, 0.0003749881231563658,
                0.00024616997310013126, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "age_man": (59002.0, 99.0, (
                -1.0, 24.0, 49.0, 74.0, 99.0)),
            "mort_rate": (36.607094960000005, 0.28419724, (
                0.0, 0.00041936, 0.0023857, 0.02285821, 0.28419724)),
            "lapse_rate": (10.571095974646617, 0.04761380393642567, (
                0.04761380393642567, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.5117460604545229, 0.0041887834992132555, (
                0.0008464124999999489, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 1196, "months": (0, 298, 597, 896, 1195),
        "result_cf": {
            "pols_if": (646.787311492944, 0.9746262555490346, (
                0.9746262555490346, 0.735730748409867, 0.5925755777296668,
                0.3937426433195641, 0.01573467415662562)),
            "premiums": (5304662.1383646, 30202.62417449816, (
                30202.62417449816, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (957652.5232309299, 1727.497865524383, (
                414.8570184263501, 506.7431034271874, 752.5170688301768, 1534.065822822473,
                0.0)),
            "claims_diagnosis": (2844503.4397637304, 6942.610760739235, (
                185.19171505747076, 286.1890243299619, 2410.5078883032093,
                6405.295799986839, 0.0)),
            "claims_surgery": (1094506.2989921654, 2741.2995262871573, (
                70.82811717727583, 97.94932377049278, 906.7646772032037, 2509.430089793724,
                0.0)),
            "claims_hospital": (5033285.216605633, 10877.562362571945, (
                7472.134625875933, 1616.9359562552993, 2916.9909721035474,
                8889.646182097335, 0.0)),
            "claims_event": (466414.7324455577, 825.1950652773655, (
                227.92069971196705, 449.76275480457633, 291.08209185923073,
                403.20785769038537, 0.0)),
            "claims_liability": (195939.35652595814, 397.01457635880297, (
                195.28353000313322, 221.3285393664973, 164.80188264199765,
                59.197179479080276, 0.0)),
            "claims_neonatal": (106330.71566469799, 50960.77033702015, (
                50960.77033702015, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3693345.728691647, 15452.174005445037, (
                24.495260127794133, 159.6191010936917, 1144.0097027092636,
                8093.935869651207, 0.0)),
            "claims_lapse": (2695397.475268664, 3634.35967471753, (
                59.243229704060596, 2916.822244859089, 3634.263452004407, 2621.806807399189,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (79842.14429536968, 112.94038430248042, (
                47.48750949145385, 51.25991688393686, 49.65091036045269, 96.82973631598534,
                0.0)),
            "expenses": (880257.9878321404, 1899.9817109445219, (
                1899.9817109445219, 481.2268273488118, 634.8370795494828, 690.9054238706856,
                0.0)),
            "commissions": (152874.72547928197, 880.9294783452093, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-12895688.206431175, 36464.04187171983, (
                -31355.56957904195, -6787.836792139545, -12905.425725564972,
                -31304.3207691069, 0.0)),
        },
        "result_pols": {
            "pols_if": (646.787311492944, 0.9746262555490346, (
                0.9746262555490346, 0.735730748409867, 0.5925755777296668,
                0.3937426433195641, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (618.4656761013491, 0.97427819917736, (
                0.97427819917736, 0.7023313227152043, 0.5600417708847443,
                0.3676528912787967, 0.014479502541251158)),
            "pols_waived": (28.321635391594825, 0.033465443388170354, (
                0.0003480563716745785, 0.033399425694662664, 0.03253380684492252,
                0.02608975204076739, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.46889794720270656, 0.001597648034567177, (
                0.00020328016703563597, 2.5716280435940568e-05, 0.00011793797738798292,
                0.0007579954326668471, 0.0)),
            "pols_lapse": (0.4899936341897041, 0.003822143851874877, (
                0.003822143851874877, 0.00046993009180372144, 0.00037466262725692685,
                0.0002455316693075149, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "age_man": (59004.0, 99.0, (
                0.0, 24.0, 49.0, 74.0, 99.0)),
            "mort_rate": (36.607094960000005, 0.28419724, (
                0.0025, 0.00041936, 0.0023857, 0.02285821, 0.28419724)),
            "lapse_rate": (10.476638185240052, 0.04608661340430839, (
                0.04608661340430839, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.510053235454523, 0.0041887834992132555, (
                0.0008464124999999489, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 1184, "months": (0, 295, 591, 887, 1183),
        "result_cf": {
            "pols_if": (635.3408279650209, 0.9311920157360853, (
                0.9311920157360853, 0.7312741700736817, 0.589594648258166,
                0.3907397610455796, 0.01573467415662562)),
            "premiums": (4950090.602445211, 26040.42158459633, (
                26040.42158459633, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (952780.2411629844, 1727.497865524383, (
                223.63870354369675, 511.66213405751256, 773.8246329000406,
                1522.366254221923, 0.0)),
            "claims_diagnosis": (2842328.6066539017, 6942.610760739235, (
                130.35353773987413, 309.4079625822472, 2631.303211717076, 6330.030471652639,
                0.0)),
            "claims_surgery": (1093674.5206752757, 2741.2995262871573, (
                52.06356903564813, 105.7091346419887, 994.1748961999723, 2479.1732851371194,
                0.0)),
            "claims_hospital": (4945528.842891555, 10877.562362571945, (
                3512.4562833565137, 1635.6820117577086, 3037.5916278260706,
                8821.849205074075, 0.0)),
            "claims_event": (463737.921185783, 825.1950652773655, (
                358.2943612518654, 431.7469915134618, 291.6756416778072, 400.13278886273224,
                0.0)),
            "claims_liability": (193645.85201925228, 397.01457635880297, (
                280.1287959733288, 219.98787503263318, 162.5486944738467, 97.90951931282645,
                0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3692786.0040792497, 15452.174005445037, (
                6.782053667757746, 168.49628825465882, 1246.9828976862493,
                8032.207385418888, 0.0)),
            "claims_lapse": (2694513.210142333, 3634.35967471753, (
                177.0175557812771, 2942.128536013436, 3633.651051494205, 2601.465085981784,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (79284.4284021678, 112.94038430248042, (
                50.124665900873474, 50.008735304645555, 50.85904846972655, 96.0114745269374,
                0.0)),
            "expenses": (845940.6231414096, 1674.4978855242507, (
                1674.4978855242507, 475.94976212896955, 625.4203141788272,
                675.5284238287142, 0.0)),
            "commissions": (148502.71807335631, 781.2126475378899, (
                781.2126475378899, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13002632.36598206, 36452.631782553566, (
                18793.851525283353, -6850.779431287262, -13448.032016623822,
                -31056.67389401764, 0.0)),
        },
        "result_pols": {
            "pols_if": (635.3408279650209, 0.9311920157360853, (
                0.9311920157360853, 0.7312741700736817, 0.589594648258166,
                0.3907397610455796, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (607.0278846200786, 0.9300150565927261, (
                0.9300150565927261, 0.6978856275336264, 0.5571014177605793,
                0.3648003955603515, 0.014479502541251158)),
            "pols_waived": (28.31294334494237, 0.033465443388170354, (
                0.0011769591433592537, 0.033388542540055306, 0.03249323049758671,
                0.025939365485228103, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.46651052631159173, 0.001597648034567177, (
                1.9402056913845515e-05, 2.6742590037167277e-05, 0.00012789799053667525,
                0.0007522145727901354, 0.0)),
            "pols_lapse": (0.44894681526786984, 0.002989151566722004, (
                0.002989151566722004, 0.00046695472102236654, 0.0003726888866398209,
                0.00024362667127253063, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59495.0, 100.0, (
                1.0, 26.0, 50.0, 75.0, 100.0)),
            "age_man": (59004.0, 99.0, (
                1.0, 25.0, 50.0, 74.0, 99.0)),
            "mort_rate": (36.57709496, 0.28419724, (
                0.00025, 0.00043875, 0.0026, 0.02285821, 0.28419724)),
            "lapse_rate": (9.970220785965969, 0.03789887301434437, (
                0.03789887301434437, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.4995925354545233, 0.0041887834992132555, (
                0.0011521488557719728, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 1165, "months": (0, 291, 582, 873, 1164),
        "result_cf": {
            "pols_if": (618.110141871586, 0.8829830939807148, (
                0.8829830939807148, 0.723892854516511, 0.5845973994865673,
                0.38545159375490423, 0.01573467415662562)),
            "premiums": (4468686.025190712, 24642.926713406127, (
                24642.926713406127, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (948635.4994604083, 1727.497865524383, (
                212.9875470780712, 514.5577847007806, 796.6605228337951, 1584.846617411774,
                0.0)),
            "claims_diagnosis": (2839963.320766149, 6942.610760739235, (
                116.99897415143478, 333.17479908922246, 2822.773069754818,
                6388.794056949376, 0.0)),
            "claims_surgery": (1092729.9284998216, 2741.2995262871573, (
                46.71439601123124, 113.627952398711, 1071.8200463877795, 2498.794319249576,
                0.0)),
            "claims_hospital": (4883794.505801698, 10877.562362571945, (
                2869.5283021668056, 1648.421155977683, 3187.6923504800116,
                9318.669918983005, 0.0)),
            "claims_event": (456753.10262783535, 825.1950652773655, (
                389.9544288784663, 412.7847080669492, 294.62230700031404,
                415.36186293784294, 0.0)),
            "claims_liability": (188261.42017458935, 397.01457635880297, (
                176.43024593137318, 217.76736733412704, 159.63831383300789,
                96.58443809741505, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3692628.689354465, 15452.174005445037, (
                10.438159807473244, 178.8341146445741, 1355.8211305959087,
                8813.944645832447, 0.0)),
            "claims_lapse": (2684398.9695792147, 3634.35967471753, (
                978.3142395036323, 2983.2724362288004, 3632.0666767370603,
                2565.130430747881, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (78326.93414290703, 112.94038430248042, (
                51.77194403587414, 48.62713236225099, 52.100045050965456,
                100.36523594619509, 0.0)),
            "expenses": (796619.237834929, 1585.3395732625922, (
                1585.3395732625922, 468.04590115203894, 610.9774771969744,
                651.1669243873389, 0.0)),
            "commissions": (134060.58075572134, 739.2878014021837, (
                739.2878014021837, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13327486.163807027, 36435.021613249184, (
                17465.161101176986, -6919.113351955138, -13984.171939870635,
                -32433.658450542855, 0.0)),
        },
        "result_pols": {
            "pols_if": (618.110141871586, 0.8829830939807148, (
                0.8829830939807148, 0.723892854516511, 0.5845973994865673,
                0.38545159375490423, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (589.8348640038464, 0.8801045254787903, (
                0.8801045254787903, 0.6905231867062916, 0.5521752006289401,
                0.3597832162643961, 0.014479502541251158)),
            "pols_waived": (28.275277867739632, 0.033465443388170354, (
                0.0028785685019246344, 0.03336966781021936, 0.032422198857627184,
                0.02566837749050815, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4661733193695829, 0.001597648034567177, (
                1.5313123206513104e-05, 2.7696538940684663e-05, 0.00013788893986800668,
                0.0008254241067525667, 0.0)),
            "pols_lapse": (0.4010751004545079, 0.0020654879562536574, (
                0.0020654879562536574, 0.0004620277365138011, 0.000369386353615146,
                0.00024022393826866637, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59464.0, 100.0, (
                3.0, 27.0, 51.0, 75.0, 100.0)),
            "age_man": (58978.0, 99.0, (
                2.0, 26.0, 51.0, 75.0, 99.0)),
            "mort_rate": (36.57263833000001, 0.28419724, (
                0.00020809, 0.00045903, 0.00282677, 0.02539685, 0.28419724)),
            "lapse_rate": (9.345914119858147, 0.02780510271114782, (
                0.02780510271114782, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.4770230828323595, 0.0041887834992132555, (
                0.0012723565826939787, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 1118, "months": (0, 279, 558, 837, 1117),
        "result_cf": {
            "pols_if": (578.345629969679, 0.8170273276017082, (
                0.8170273276017082, 0.7068754296866167, 0.5729024884041755,
                0.37361992951492146, 0.01573467415662562)),
            "premiums": (3361903.9235856747, 22670.657633382078, (
                22670.657633382078, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (938663.6913694417, 1727.497865524383, (
                213.587392955326, 527.0022248853114, 842.4306491724013, 1621.6631890772244,
                0.0)),
            "claims_diagnosis": (2835221.9113086555, 6942.610760739235, (
                89.15143487425097, 419.5724155068044, 3235.319084946874, 6284.057015583269,
                0.0)),
            "claims_surgery": (1090838.9761018571, 2741.2995262871573, (
                35.391863205535515, 142.34130722522718, 1239.5577026502876,
                2452.6761417977527, 0.0)),
            "claims_hospital": (4784240.993959142, 10877.562362571945, (
                1648.7354334777376, 1701.4686840300808, 3500.7464696231364,
                9672.287918888822, 0.0)),
            "claims_event": (432315.36011608026, 825.1950652773655, (
                633.5799287227791, 363.235387217458, 299.6678712399471, 423.6953554559659,
                0.0)),
            "claims_liability": (172873.12834566797, 397.01457635880297, (
                377.0831602713796, 127.58882787330232, 153.4835580119468, 93.61972174679941,
                0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3692103.5157250143, 15452.174005445037, (
                12.115404932089909, 211.38131798513163, 1601.4175915565268,
                9504.785966959858, 0.0)),
            "claims_lapse": (2623277.046931292, 3634.35967471753, (
                1373.8266972225792, 3075.604777949421, 3625.1369662695774,
                2484.569075963612, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (75398.72217098456, 112.94038430248042, (
                71.24488390999018, 45.234072598185215, 54.66166349595249,
                103.05605569661253, 0.0)),
            "expenses": (683219.714057176, 1460.3438127097872, (
                1460.3438127097872, 448.08135302375644, 575.504451028652, 594.7740416543352,
                0.0)),
            "commissions": (100857.11770757026, 680.1197290014622, (
                680.1197290014622, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-14067106.254207209, 36393.759793547695, (
                16075.477892099161, -7061.510368294678, -15127.926007995302,
                -33235.184482824254, 0.0)),
        },
        "result_pols": {
            "pols_if": (578.345629969679, 0.8170273276017082, (
                0.8170273276017082, 0.7068754296866167, 0.5729024884041755,
                0.37361992951492146, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (550.3069318036665, 0.8096663440493599, (
                0.8096663440493599, 0.6735542412975354, 0.5406636979302085,
                0.34856792007931314, 0.014479502541251158)),
            "pols_waived": (28.03869816601241, 0.033465443388170354, (
                0.007360983552348226, 0.03332118838908126, 0.03223879047396699,
                0.02505200943560831, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4656797895568535, 0.001597648034567177, (
                7.713819373722413e-06, 3.097390898685143e-05, 0.00015976904991600862,
                0.0008901212546600005, 0.0)),
            "pols_lapse": (0.33561286388823036, 0.0008771287829338788, (
                0.0008771287829338788, 0.0004506713430485447, 0.0003616699928675962,
                0.0002326793839307827, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59254.0, 100.0, (
                6.0, 30.0, 53.0, 76.0, 100.0)),
            "age_man": (58788.0, 99.0, (
                6.0, 29.0, 53.0, 76.0, 99.0)),
            "mort_rate": (36.565669580000005, 0.28419724, (
                0.00011329, 0.00052569, 0.00334139, 0.02821744, 0.28419724)),
            "lapse_rate": (8.425530820056402, 0.012924374819812975, (
                0.012924374819812975, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.4129836565855016, 0.0041887834992132555, (
                0.0014707936199414018, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 961, "months": (0, 240, 480, 720, 960),
        "result_cf": {
            "pols_if": (455.41865418255236, 0.767494654137964, (
                0.767494654137964, 0.6509080758136925, 0.5298765721029904,
                0.325865108958036, 0.01573467415662562)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (892189.0041762732, 1727.497865524383, (
                459.62097772454854, 606.6704275863865, 986.1042944189952,
                1666.7921760277752, 0.0)),
            "claims_diagnosis": (2819140.4542466444, 6942.610760739235, (
                183.5124600594829, 1056.837340098752, 4738.113109316316, 5671.894119983669,
                0.0)),
            "claims_surgery": (1084895.5025687278, 2741.2995262871573, (
                63.88680138921682, 375.68609338239384, 1853.0961541525787,
                2196.323088351154, 0.0)),
            "claims_hospital": (4568290.118554072, 10877.562362571945, (
                1515.2489675306142, 2073.6008823227376, 4570.187388512865,
                10358.583385249356, 0.0)),
            "claims_event": (318334.3737884829, 575.2275491969658, (
                575.2275491969658, 302.2677415091141, 310.020570343021, 430.85307706984594,
                0.0)),
            "claims_liability": (121443.85051816131, 244.59789161218754, (
                244.59789161218754, 195.81148945190637, 80.42889821656246,
                81.65356935656564, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3686242.882734101, 15452.174005445037, (
                106.26266612733816, 458.5000753469724, 2608.6827774855537,
                11426.393835052048, 0.0)),
            "claims_lapse": (2492784.164321984, 3634.35967471753, (
                2726.203236329083, 3402.8646810949217, 3560.37268936846, 2161.109860705949,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (63527.70466652271, 112.94038430248042, (
                60.90759823744007, 43.92935658666629, 63.500154771101904,
                107.53054873016009, 0.0)),
            "expenses": (354322.67963259213, 483.68462188578053, (
                306.9978616551856, 386.8860641106552, 467.9953952094715, 427.6693821381466,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-16401170.735207563, 36276.98372645108, (
                -6242.4660098620625, -8903.054151490505, -19238.501431794928,
                -34528.80304266467, 0.0)),
        },
        "result_pols": {
            "pols_if": (455.41865418255236, 0.767494654137964, (
                0.767494654137964, 0.6509080758136925, 0.5298765721029904,
                0.325865108958036, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (430.23893453274957, 0.7340292107497937, (
                0.7340292107497937, 0.6178315505697329, 0.4985355954039674,
                0.30346301187435915, 0.014479502541251158)),
            "pols_waived": (25.179719649802742, 0.033465443388170354, (
                0.033465443388170354, 0.033076525243959584, 0.03134097669902303,
                0.02240209708367683, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.464175648407802, 0.001597648034567177, (
                1.9143942790725917e-05, 5.569728806450101e-05, 0.00024430260660020844,
                0.0010700794370384983, 0.0)),
            "pols_lapse": (0.28758433157353724, 0.0004911440743415418, (
                0.0004911440743415418, 0.00041337034512814886, 0.0003334281714848044,
                0.00020238749482172347, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (57220.0, 100.0, (
                20.0, 40.0, 60.0, 80.0, 100.0)),
            "age_man": (56819.0, 99.0, (
                19.0, 39.0, 59.0, 79.0, 99.0)),
            "mort_rate": (36.54250544, 0.28419724, (
                0.00029928, 0.00102634, 0.00551866, 0.03870176, 0.28419724)),
            "lapse_rate": (7.688000000000003, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 301, "months": (0, 75, 150, 225, 300),
        "result_cf": {
            "pols_if": (58.67514159505832, 0.39474874557654216, (
                0.39474874557654216, 0.3061466162485075, 0.19278698402575797,
                0.07902570220064402, 0.01573467415662562)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (351569.10850093415, 1727.497865524383, (
                1537.9857108835736, 1655.0265025020867, 1414.8304986103958,
                706.8468722727214, 0.0)),
            "claims_diagnosis": (982826.0129060695, 6496.546462068373, (
                6430.588669446018, 5376.937628465976, 3198.5694527478036,
                1209.0569103584894, 0.0)),
            "claims_surgery": (376350.9087523122, 2542.0227435418155, (
                2519.599412191008, 2075.576711915897, 1204.5523801559539,
                445.04095173810157, 0.0)),
            "claims_hospital": (2217960.2985180765, 10877.562362571945, (
                8912.361255608652, 10421.230817099195, 9133.413078032609, 4609.276412309662,
                0.0)),
            "claims_event": (89574.26499983166, 444.74824883951385, (
                404.2381457288703, 426.09033183803894, 357.5410594641115, 173.9110472821096,
                0.0)),
            "claims_liability": (13134.667484554491, 98.15969229791867, (
                59.34844177411267, 76.71261290617204, 41.307939858238484,
                14.522728242352041, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2444667.269331083, 15452.174005445037, (
                8114.6177218317, 11951.538792157779, 12966.176867526256, 2746.9386349312294,
                0.0)),
            "claims_lapse": (333661.9551977823, 2628.6226663610496, (
                2628.6226663610496, 2028.1734527123176, 981.8676796076799,
                109.42238938724975, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (25335.10488867705, 112.94038430248042, (
                97.10411891861341, 107.50214393236999, 104.68444263413384,
                63.31901233036047, 0.0)),
            "expenses": (27682.93492393602, 157.89949823061687, (
                157.89949823061687, 138.5927551848983, 98.77336456507796,
                45.822794957235445, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-6862762.525503257, 36014.99818154746, (
                -30862.365640974214, -34257.38174871473, -29501.716763202257,
                -10124.157753809512, 0.0)),
        },
        "result_pols": {
            "pols_if": (58.67514159505832, 0.39474874557654216, (
                0.39474874557654216, 0.3061466162485075, 0.19278698402575797,
                0.07902570220064402, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (54.54582992154979, 0.3686086711809636, (
                0.3686086711809636, 0.2849024584907087, 0.1787704360035476,
                0.07300688392119531, 0.014479502541251158)),
            "pols_waived": (4.129311673508543, 0.026140074395578573, (
                0.026140074395578573, 0.021244157757798747, 0.014016548022210367,
                0.006018818279448705, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3427385370389575, 0.001597648034567177, (
                0.0007599322838779724, 0.0011192591544695093, 0.001566812647667752,
                0.001207605864423356, 0.0)),
            "pols_lapse": (0.03627553438095949, 0.00024616997310013126, (
                0.00024616997310013126, 0.00018993802750235227, 0.00011864736340273324,
                4.810413943832675e-05, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (26200.0, 100.0, (
                75.0, 81.0, 87.0, 93.0, 100.0)),
            "age_man": (26074.0, 99.0, (
                74.0, 80.0, 87.0, 93.0, 99.0)),
            "mort_rate": (33.59441461000001, 0.28419724, (
                0.02285821, 0.043, 0.09328265, 0.16872089, 0.28419724)),
            "lapse_rate": (2.4080000000000004, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 181, "months": (0, 45, 90, 135, 180),
        "result_cf": {
            "pols_if": (19.822702950530115, 0.2403662052573067, (
                0.2403662052573067, 0.1683150060766711, 0.09895673114075788,
                0.046428847822661566, 0.01573467415662562)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (155577.12792016723, 1564.738045986385, (
                1546.3799959296878, 1290.9548828249954, 866.1008991399949,
                433.7340177512609, 0.0)),
            "claims_diagnosis": (319083.5346804566, 4056.656545473403, (
                4056.656545473403, 2762.1524828618453, 1548.668459315965, 680.4084243436405,
                0.0)),
            "claims_surgery": (119314.80752293994, 1544.391290764372, (
                1544.391290764372, 1035.5609575326948, 572.189793944701, 248.5827679368123,
                0.0)),
            "claims_hospital": (1007936.2524775587, 10035.11961194755, (
                9883.241289647085, 8359.656331396496, 5645.688684596903, 2830.3392728066765,
                0.0)),
            "claims_event": (38898.22956928545, 397.6623980671256, (
                394.068459743615, 325.28489089408765, 214.36134467677306,
                105.45625950553381, 0.0)),
            "claims_liability": (3933.593507898833, 55.0758735342958, (
                55.0758735342958, 35.26702378331829, 18.71718114100917, 8.054508598978492,
                0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1053865.201471916, 15444.188404986815, (
                14775.69856754137, 10868.102183889267, 4780.527985240494, 692.6990737989324,
                0.0)),
            "claims_lapse": (75954.90692492224, 1585.6662042039457, (
                1585.6662042039457, 731.518899964395, 209.7202041995325, 22.682637058146206,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (12572.021582481982, 110.40007796478734, (
                106.76903072671875, 98.12125985109388, 74.82174273983912, 42.06749855063582,
                0.0)),
            "expenses": (8733.038006091561, 96.14648210292268, (
                96.14648210292268, 72.5159385939851, 45.92050127684439, 23.205975532597343,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2795868.7136637187, 34598.72295492735, (
                -34044.09373966741, -25579.134851592178, -13976.716796272058,
                -5087.230435883214, 0.0)),
        },
        "result_pols": {
            "pols_if": (19.822702950530115, 0.2403662052573067, (
                0.2403662052573067, 0.1683150060766711, 0.09895673114075788,
                0.046428847822661566, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (18.3561809262047, 0.22321304583542328, (
                0.22321304583542328, 0.15596326713772915, 0.09148952116415379,
                0.04282653689265649, 0.014479502541251158)),
            "pols_waived": (1.4665220243254176, 0.017153159421883408, (
                0.017153159421883408, 0.012351738938941946, 0.007467209976604088,
                0.0036023109300050773, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.2124902088882818, 0.001597648034567177, (
                0.0013837411376896756, 0.0015362951524730696, 0.0013760426140135694,
                0.000858935796938256, 0.0)),
            "pols_lapse": (0.012141322212399218, 0.00014849731451758609, (
                0.00014849731451758609, 0.00010340618085314673, 6.036654086936937e-05,
                2.8126107966841713e-05, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (16660.0, 100.0, (
                85.0, 88.0, 92.0, 96.0, 100.0)),
            "age_man": (16584.0, 99.0, (
                84.0, 88.0, 92.0, 95.0, 99.0)),
            "mort_rate": (28.654307150000005, 0.28419724, (
                0.06693579, 0.10419536, 0.15467746, 0.2007486, 0.28419724)),
            "lapse_rate": (1.4480000000000004, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.01573467415662562, 0.01573467415662562, (
                0.01573467415662562,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_disability": (0.0, 0.0, (
                0.0,)),
            "claims_diagnosis": (0.0, 0.0, (
                0.0,)),
            "claims_surgery": (0.0, 0.0, (
                0.0,)),
            "claims_hospital": (0.0, 0.0, (
                0.0,)),
            "claims_event": (0.0, 0.0, (
                0.0,)),
            "claims_liability": (0.0, 0.0, (
                0.0,)),
            "claims_neonatal": (0.0, 0.0, (
                0.0,)),
            "claims_death": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (0.0, 0.0, (
                0.0,)),
            "claims_void": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.0, 0.0, (
                0.0,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (0.0, 0.0, (
                0.0,)),
        },
        "result_pols": {
            "pols_if": (0.01573467415662562, 0.01573467415662562, (
                0.01573467415662562,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_pay": (0.014479502541251158, 0.014479502541251158, (
                0.014479502541251158,)),
            "pols_waived": (0.0012551716153744623, 0.0012551716153744623, (
                0.0012551716153744623,)),
            "pols_void": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.01573467415662562,)),
            "age": (100.0, 100.0, (
                100.0,)),
            "age_man": (99.0, 99.0, (
                99.0,)),
            "mort_rate": (0.28419724, 0.28419724, (
                0.28419724,)),
            "lapse_rate": (0.008, 0.008, (
                0.008,)),
            "waiver_rate": (0.0, 0.0, (
                0.0,)),
        },
    },
    20: {"rows": 961, "months": (0, 240, 480, 720, 960),
        "result_cf": {
            "pols_if": (455.41865418255236, 0.767494654137964, (
                0.767494654137964, 0.6509080758136925, 0.5298765721029904,
                0.325865108958036, 0.01573467415662562)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (892189.0041762732, 1727.497865524383, (
                459.62097772454854, 606.6704275863865, 986.1042944189952,
                1666.7921760277752, 0.0)),
            "claims_diagnosis": (2819140.4542466444, 6942.610760739235, (
                183.5124600594829, 1056.837340098752, 4738.113109316316, 5671.894119983669,
                0.0)),
            "claims_surgery": (1084895.5025687278, 2741.2995262871573, (
                63.88680138921682, 375.68609338239384, 1853.0961541525787,
                2196.323088351154, 0.0)),
            "claims_hospital": (4568290.118554072, 10877.562362571945, (
                1515.2489675306142, 2073.6008823227376, 4570.187388512865,
                10358.583385249356, 0.0)),
            "claims_event": (318334.3737884829, 575.2275491969658, (
                575.2275491969658, 302.2677415091141, 310.020570343021, 430.85307706984594,
                0.0)),
            "claims_liability": (121443.85051816131, 244.59789161218754, (
                244.59789161218754, 195.81148945190637, 80.42889821656246,
                81.65356935656564, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2875269.4485325986, 12052.695724247127, (
                82.88487957932375, 357.6300587706384, 2034.7725664387317, 8912.587191340597,
                0.0)),
            "claims_lapse": (972185.8240855738, 1417.4002731398368, (
                1063.2192621683423, 1327.1172256270193, 1388.5453488536994,
                842.8328456753201, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (63527.70466652271, 112.94038430248042, (
                60.90759823744007, 43.92935658666629, 63.500154771101904,
                107.53054873016009, 0.0)),
            "expenses": (354322.67963259213, 483.68462188578053, (
                306.9978616551856, 386.8860641106552, 467.9953952094715, 427.6693821381466,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-14069598.960769651, 32122.008962629105, (
                -4556.104249153307, -6726.436679446269, -16492.763880233342,
                -30696.719383922587, 0.0)),
        },
        "result_pols": {
            "pols_if": (455.41865418255236, 0.767494654137964, (
                0.767494654137964, 0.6509080758136925, 0.5298765721029904,
                0.325865108958036, 0.01573467415662562)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (430.23893453274957, 0.7340292107497937, (
                0.7340292107497937, 0.6178315505697329, 0.4985355954039674,
                0.30346301187435915, 0.014479502541251158)),
            "pols_waived": (25.179719649802742, 0.033465443388170354, (
                0.033465443388170354, 0.033076525243959584, 0.03134097669902303,
                0.02240209708367683, 0.0012551716153744623)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.464175648407802, 0.001597648034567177, (
                1.9143942790725917e-05, 5.569728806450101e-05, 0.00024430260660020844,
                0.0010700794370384983, 0.0)),
            "pols_lapse": (0.28758433157353724, 0.0004911440743415418, (
                0.0004911440743415418, 0.00041337034512814886, 0.0003334281714848044,
                0.00020238749482172347, 0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (57220.0, 100.0, (
                20.0, 40.0, 60.0, 80.0, 100.0)),
            "age_man": (56819.0, 99.0, (
                19.0, 39.0, 59.0, 79.0, 99.0)),
            "mort_rate": (36.54250544, 0.28419724, (
                0.00029928, 0.00102634, 0.00551866, 0.03870176, 0.28419724)),
            "lapse_rate": (7.688000000000003, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 937, "months": (0, 234, 468, 702, 936),
        "result_cf": {
            "pols_if": (304.62567697749324, 0.4861212981468612, (
                0.4861212981468612, 0.4375160545128422, 0.37584282811028313,
                0.2379396567570338, 0.011007484228122415)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (644802.2582830107, 1317.952095389109, (
                324.49824556461044, 430.70977801233556, 763.3524377422326,
                1286.300148453986, 0.0)),
            "claims_diagnosis": (2075817.9239917975, 5149.216022413897, (
                159.98797193646618, 862.0959919555659, 3829.3961551903035,
                4204.360006414882, 0.0)),
            "claims_surgery": (799331.761016561, 2033.1751166027434, (
                54.950661858728566, 310.06013640324574, 1504.2142551618297,
                1623.783187805729, 0.0)),
            "claims_hospital": (3362562.1072947355, 8298.769216786075, (
                1032.354822681271, 1501.1927176676472, 3657.6841659090055,
                8099.465916009431, 0.0)),
            "claims_event": (217800.0772219306, 339.3097601893394, (
                318.6302943618693, 203.1021486284542, 231.7116762022148, 331.160894565425,
                0.0)),
            "claims_liability": (80459.94508012431, 146.23898363134853, (
                146.23898363134853, 130.47378196905345, 94.17672401442283,
                59.62167084353251, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2838315.940612184, 12414.743814983645, (
                90.04173742627971, 369.5256387341729, 2205.849810666113, 9288.833803787827,
                0.0)),
            "claims_lapse": (476480.6975623957, 795.118709932448, (
                111.5772397413387, 727.4320683278759, 784.6925155913593, 492.0422299786393,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (45404.48051283114, 86.65053508069755, (
                35.23142144644012, 30.450151319025235, 49.120712970879644, 83.6279554217325,
                0.0)),
            "expenses": (236366.2254699276, 341.36882010442156, (
                194.44851925874448, 257.48820199399523, 325.44151833438616,
                303.135549463111, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-10777341.417045498, 26874.278565617187, (
                -2467.9598979070965, -4822.530615011371, -13445.639971782748,
                -25772.331362744295, 0.0)),
        },
        "result_pols": {
            "pols_if": (304.62567697749324, 0.4861212981468612, (
                0.4861212981468612, 0.4375160545128422, 0.37584282811028313,
                0.2379396567570338, 0.011007484228122415)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (286.1421559613933, 0.46059870765888056, (
                0.46059870765888056, 0.41232252452480567, 0.35211866328918784,
                0.22148474235580737, 0.010174006942616783)),
            "pols_waived": (18.483521016099875, 0.025522590487980647, (
                0.025522590487980647, 0.025193529988036537, 0.02372416482109528,
                0.016454914401226425, 0.000833477285505632)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3557563243080559, 0.001249123365198625, (
                1.5522553370466706e-05, 4.3732252533356444e-05, 0.00020657738195126025,
                0.0008698973789096755, 0.0)),
            "pols_lapse": (0.11935748961068257, 0.0001923512038217063, (
                0.0001923512038217063, 0.00017217881293406744, 0.00014697258600635308,
                9.215930766179674e-05, 0.0)),
            "pols_maturity": (0.011007484228122415, 0.011007484228122415, (
                0.0, 0.0, 0.0, 0.0, 0.011007484228122415)),
            "age": (56728.0, 100.0, (
                22.0, 41.0, 61.0, 80.0, 100.0)),
            "age_man": (56728.0, 100.0, (
                22.0, 41.0, 61.0, 80.0, 100.0)),
            "mort_rate": (37.979203840000004, 0.31, (
                0.00038311, 0.00119881, 0.00657575, 0.043, 0.31)),
            "lapse_rate": (4.6850000000000005, 0.005, (
                0.005, 0.005, 0.005, 0.005, 0.005)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 1307, "months": (0, 326, 653, 979, 1306),
        "result_cf": {
            "pols_if": (672.369224634609, 0.942904562923, (
                0.942904562923, 0.719269459568894, 0.5702849123824982, 0.36952494794287444,
                0.0008271759867115375)),
            "premiums": (3353323.0941768694, 19267.31045053467, (
                19267.31045053467, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (859793.3673003258, 1708.8933295561164, (
                331.6859099529151, 362.12197470530907, 645.4055503587313,
                1640.6605865651102, 0.0)),
            "claims_diagnosis": (2685727.8784148656, 4788.8245738146725, (
                159.49829441077026, 914.7134945992132, 3193.4220580679907,
                4441.6362906530185, 0.0)),
            "claims_surgery": (965966.9852222691, 1796.7553564685602, (
                60.852602682370275, 270.0469482423845, 1151.7443814678477,
                1656.0642857185042, 0.0)),
            "claims_hospital": (6042862.525019359, 12859.190980060912, (
                6332.547044590868, 2302.1819414582146, 4010.4177771636314,
                12459.008546487732, 0.0)),
            "claims_event": (488320.7519609689, 778.7608794369789, (
                196.8339651089543, 217.1586200748767, 321.6383853245244, 763.0782088149081,
                0.0)),
            "claims_liability": (172019.83137954233, 338.2943530669774, (
                160.54411078133535, 183.8438439018196, 128.452198846681, 75.94555206586324,
                0.0)),
            "claims_neonatal": (4985.607876455362, 4985.607876455362, (
                4985.607876455362, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2704342.66192003, 12568.348094397994, (
                34.47383275045435, 57.60281869768097, 521.118607298352, 6093.37073360774,
                0.0)),
            "claims_lapse": (2007699.437685918, 2508.3363415310296, (
                63.77802363513638, 2047.2456106581615, 2508.2955136153146,
                1680.9646105239094, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (81358.58267200034, 139.1112968050115, (
                40.47501381889242, 35.36321227627165, 54.300094163170606,
                124.67008822545883, 0.0)),
            "expenses": (840107.4090176504, 1340.5273476959335, (
                1340.5273476959335, 492.7079970208707, 670.107615112812, 743.5915319915671,
                0.0)),
            "commissions": (100599.69282530609, 578.0193135160401, (
                578.0193135160401, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13600461.63711782, 32529.67659811494, (
                4982.467115135639, -6882.986461634802, -13204.902181419056,
                -29678.99043465381, 0.0)),
        },
        "result_pols": {
            "pols_if": (672.369224634609, 0.942904562923, (
                0.942904562923, 0.719269459568894, 0.5702849123824982, 0.36952494794287444,
                0.0008271759867115375)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (658.8583907402817, 0.9425354882367024, (
                0.9425354882367024, 0.7046659615896214, 0.5559444892903398,
                0.35803745554759475, 0.0007954112374912272)),
            "pols_waived": (13.510833894327321, 0.014625954204156515, (
                0.0003690746862975065, 0.014603497979272607, 0.014340423092158473,
                0.011487492395279708, 3.176474922031034e-05)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.45129804036968063, 0.0017870431695127063, (
                0.0001691037699544513, 1.3266472729925783e-05, 7.72746160309018e-05,
                0.0008663920243946675, 0.0)),
            "pols_lapse": (0.4907793465666056, 0.003183784203784495, (
                0.003183784203784495, 0.0004714999834956024, 0.0003719452155268876,
                0.00023900963777159166, 0.0)),
            "pols_maturity": (0.0008271759867115375, 0.0008271759867115375, (
                0.0, 0.0, 0.0, 0.0, 0.0008271759867115375)),
            "age": (72048.0, 110.0, (
                1.0, 28.0, 55.0, 82.0, 110.0)),
            "age_man": (71722.0, 109.0, (
                0.0, 28.0, 55.0, 82.0, 109.0)),
            "mort_rate": (63.55225832, 0.44785584, (
                0.00215, 0.00022131, 0.00162481, 0.02777533, 0.44785584)),
            "lapse_rate": (11.047695418702366, 0.039798199136690735, (
                0.039798199136690735, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.2166838603747131, 0.0018095779933740008, (
                0.00034743749999999185, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    23: {"rows": 1019, "months": (0, 254, 509, 763, 1018),
        "result_cf": {
            "pols_if": (557.6483054694653, 0.9915316236718916, (
                0.9915316236718916, 0.7590421016063466, 0.6121724588729496,
                0.3782415016952949, 0.01510387732880408)),
            "premiums": (6608963.639119396, 33710.83582134569, (
                33710.83582134569, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (1023629.1471971266, 1929.159427805032, (
                435.95818576452695, 659.1623626266493, 1051.912908078747,
                1831.0996386501076, 0.0)),
            "claims_diagnosis": (3173811.647127807, 7795.732726094747, (
                9.089088565846723, 905.9564078745304, 4705.759502334946, 6485.480744288748,
                0.0)),
            "claims_surgery": (1221502.3243449796, 3078.4518406280527, (
                4.709799649946259, 317.4950469947324, 1829.578327201269, 2517.631318330709,
                0.0)),
            "claims_hospital": (5202518.823176583, 12147.36782144907, (
                1672.3833385932576, 2214.1958713013832, 4704.712421065463,
                11228.134135616048, 0.0)),
            "claims_event": (397604.5638146392, 963.9830035823192, (
                963.9830035823192, 360.3979116235612, 345.0147132842357, 475.12662104336783,
                0.0)),
            "claims_liability": (152821.8508359203, 396.42698067995474, (
                238.84462337793747, 228.34125123804066, 157.8548366982159,
                94.77777105675207, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (5236433.731430256, 22819.242190168054, (
                0.8990546047060225, 366.22399716425434, 2494.5542103896023,
                14468.704235479137, 0.0)),
            "claims_lapse": (2645892.2357803527, 4265.080912128867, (
                69.53228922126405, 3482.613128009961, 4217.338938190012, 3215.8602711358694,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (75427.97431695808, 126.04139250787382, (
                97.0297778729658, 49.68130927008972, 67.73540129408978, 117.342765402762,
                0.0)),
            "expenses": (783756.1122343069, 2082.154440536041, (
                2082.154440536041, 461.70313745131483, 567.1845567232772, 532.9135443903726,
                0.0)),
            "commissions": (188334.9143837046, 972.9268146245932, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13492769.685523236, 44485.08449638785, (
                28136.25221957688, -9045.770423554519, -20141.645815259857,
                -40967.071045393874, 0.0)),
        },
        "result_pols": {
            "pols_if": (557.6483054694653, 0.9915316236718916, (
                0.9915316236718916, 0.7590421016063466, 0.6121724588729496,
                0.3782415016952949, 0.01510387732880408)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (551.4621676929653, 0.9914951712160496, (
                0.9914951712160496, 0.7497412005587535, 0.6032953692376871,
                0.3717575953027923, 0.014797751770179382)),
            "pols_waived": (6.186137776500023, 0.009310729090590253, (
                3.645245584202965e-05, 0.0093009010475931, 0.008877089635262441,
                0.006483906392502647, 0.0003061255586246985)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5211326391307554, 0.0017780636172488764, (
                1.3221391245676801e-05, 5.2750813128049954e-05, 0.00023868298941432149,
                0.0011158750906569012, 0.0)),
            "pols_lapse": (0.4552951072123313, 0.004090134660074356, (
                0.004090134660074356, 0.0005016347255653793, 0.0004035218240390132,
                0.00024801795054972526, 0.0)),
            "pols_maturity": (0.01510387732880408, 0.01510387732880408, (
                0.0, 0.0, 0.0, 0.0, 0.01510387732880408)),
            "age": (58210.0, 100.0, (
                15.0, 36.0, 57.0, 78.0, 100.0)),
            "age_man": (58210.0, 100.0, (
                15.0, 36.0, 57.0, 78.0, 100.0)),
            "mort_rate": (38.00093168, 0.31, (
                0.00016, 0.00083364, 0.00466872, 0.03483317, 0.31)),
            "lapse_rate": (9.17949224798979, 0.048396273343171224, (
                0.048396273343171224, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.14063454891789084, 0.0011756760260708266, (
                0.00021916799999999181, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    24: {"rows": 541, "months": (0, 135, 270, 405, 540),
        "result_cf": {
            "pols_if": (99.99984967372772, 0.4487190810560834, (
                0.4487190810560834, 0.2963528027854651, 0.1704498146794499,
                0.059155207140433076, 0.0038864971551818965)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (321568.55603849475, 811.343055548201, (
                712.8310547748222, 765.4654091813007, 781.2115521297364, 453.71298306984846,
                0.0)),
            "claims_diagnosis": (1967939.0385286245, 5944.357895496193, (
                4361.846755148312, 5688.677664969155, 4727.347016647999, 1769.0343954764016,
                0.0)),
            "claims_surgery": (706211.5560373008, 2167.8551366936967, (
                1567.4797376071504, 2077.6961486782166, 1684.7192183817413,
                604.6985849302214, 0.0)),
            "claims_hospital": (1804292.3055931325, 4917.022340733723, (
                3074.2388138950023, 3952.452840167061, 4725.130767710667,
                2938.0458310492495, 0.0)),
            "claims_event": (88573.13247815729, 243.6235812714214, (
                243.6235812714214, 216.24806879995876, 203.42973285070266,
                114.32311086824694, 0.0)),
            "claims_liability": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4025806.9950287803, 15985.842067471613, (
                2317.0092615173526, 5034.355376808128, 10679.202572593522,
                14449.483842649897, 0.0)),
            "claims_lapse": (5012381.05882107, 17807.489821184503, (
                17807.489821184503, 14646.692426676193, 10185.352628683926,
                3976.532885046734, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (23668.95765992135, 57.32435910454202, (
                50.2319451650482, 54.24052062400705, 55.32680569771701, 36.880552429298945,
                0.0)),
            "expenses": (52880.24393854145, 179.48763242243336, (
                179.48763242243336, 148.12247585216753, 106.45360896003497,
                46.164567136015286, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-14003321.844124023, 34082.620669442374, (
                -30314.238602986046, -32583.950931756186, -33148.17390365605,
                -24388.876752655913, 0.0)),
        },
        "result_pols": {
            "pols_if": (99.99984967372772, 0.4487190810560834, (
                0.4487190810560834, 0.2963528027854651, 0.1704498146794499,
                0.059155207140433076, 0.0038864971551818965)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (99.99984967372772, 0.4487190810560834, (
                0.4487190810560834, 0.2963528027854651, 0.1704498146794499,
                0.059155207140433076, 0.0038864971551818965)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.19182423983415903, 0.0006087047459637877, (
                0.00014795943625683615, 0.00025800099609890094, 0.00045184842537654825,
                0.0005399391301568793, 0.0)),
            "pols_lapse": (0.25300834406674283, 0.0011371496000695095, (
                0.0011371496000695095, 0.0007506147168403817, 0.00043095310870744466,
                0.00014859255391911662, 0.0)),
            "pols_maturity": (0.0038864971551818965, 0.0038864971551818965, (
                0.0, 0.0, 0.0, 0.0, 0.0038864971551818965)),
            "age": (41680.0, 100.0, (
                55.0, 66.0, 77.0, 88.0, 100.0)),
            "age_man": (41680.0, 100.0, (
                55.0, 66.0, 77.0, 88.0, 100.0)),
            "mort_rate": (37.45785952, 0.31, (
                0.00394968, 0.01039717, 0.03135128, 0.10419536, 0.31)),
            "lapse_rate": (16.23, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    25: {"rows": 2, "months": (0, 1),
        "result_cf": {
            "pols_if": (1.4216161818038973, 0.7110515863284084, (
                0.7110515863284084, 0.7105645954754889)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0)),
            "claims_disability": (72.7999950679334, 72.7999950679334, (
                72.7999950679334, 0.0)),
            "claims_diagnosis": (202.49511412583374, 202.49511412583374, (
                202.49511412583374, 0.0)),
            "claims_surgery": (59.90971287651592, 59.90971287651592, (
                59.90971287651592, 0.0)),
            "claims_hospital": (584.0773648979357, 584.0773648979357, (
                584.0773648979357, 0.0)),
            "claims_event": (52.538316711296936, 52.538316711296936, (
                52.538316711296936, 0.0)),
            "claims_liability": (181.74337183932678, 181.74337183932678, (
                181.74337183932678, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0)),
            "claims_death": (0.056067766758253236, 0.056067766758253236, (
                0.056067766758253236, 0.0)),
            "claims_lapse": (1.943208281488617, 1.943208281488617, (
                1.943208281488617, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0)),
            "claim_expenses": (35.37353971283024, 35.37353971283024, (
                35.37353971283024, 0.0)),
            "expenses": (284.42063453136336, 284.42063453136336, (
                284.42063453136336, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0)),
            "net_cf": (-1475.3573258112829, 1475.3573258112829, (
                -1475.3573258112829, 0.0)),
        },
        "result_pols": {
            "pols_if": (1.4216161818038973, 0.7110515863284084, (
                0.7110515863284084, 0.7105645954754889)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0)),
            "pols_pay": (1.4143270259370007, 0.707406973393867, (
                0.707406973393867, 0.7069200525431335)),
            "pols_waived": (0.007289155866896728, 0.0036446129345413, (
                0.0036446129345413, 0.0036445429323554283)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0)),
            "pols_death": (1.3657188350169926e-05, 1.3657188350169926e-05, (
                1.3657188350169926e-05, 0.0)),
            "pols_lapse": (0.0004733336645692871, 0.0004733336645692871, (
                0.0004733336645692871, 0.0)),
            "pols_maturity": (0.7105645954754889, 0.7105645954754889, (
                0.0, 0.7105645954754889)),
            "age": (59.0, 30.0, (
                29.0, 30.0)),
            "age_man": (59.0, 30.0, (
                29.0, 30.0)),
            "mort_rate": (0.00047046, 0.00024, (
                0.00023046, 0.00024)),
            "lapse_rate": (0.016, 0.008, (
                0.008, 0.008)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0)),
        },
    },
    26: {"rows": 1190, "months": (0, 297, 594, 891, 1189),
        "result_cf": {
            "pols_if": (596.8344525199502, 0.9503676559204332, (
                0.9503676559204332, 0.6772241686389492, 0.555904706680624,
                0.357773948625664, 0.010114940801653169)),
            "premiums": (6153953.643877935, 25557.204925523307, (
                24376.93037435911, 16139.636451787956, 0.0, 0.0, 0.0)),
            "claims_disability": (864619.1091325942, 1543.7081534121746, (
                404.5311624832933, 473.8441169420983, 729.6076327107004, 1393.9277246062095,
                0.0)),
            "claims_diagnosis": (2587331.6575454604, 6394.012323355765, (
                180.56872630456357, 286.57084799216227, 2483.1216615151006,
                5812.091072220518, 0.0)),
            "claims_surgery": (995828.8414801508, 2524.6846693768944, (
                69.05958190205352, 97.90702446129413, 938.2570151711319, 2276.7923412280657,
                0.0)),
            "claims_hospital": (4489928.096023908, 9720.290857351973, (
                7286.152028723322, 1514.7853375686525, 2864.0210488185744,
                8077.570134745908, 0.0)),
            "claims_event": (427609.69173823635, 773.3872489813942, (
                222.2477179203277, 399.83566951450103, 275.00904648948955,
                366.3745083503791, 0.0)),
            "claims_liability": (181802.65874056562, 372.08900529772757, (
                190.4228924598348, 203.72811166653545, 153.26052329300563,
                53.78947139475439, 0.0)),
            "claims_neonatal": (29854.370592335963, 5025.068980679291, (
                5025.068980679291, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4638972.479217187, 19139.040753393238, (
                46.12129327355446, 187.89342665690074, 1658.7746404986774,
                10412.555180823829, 0.0)),
            "claims_lapse": (3091616.416121317, 4597.1412517185845, (
                48.416979827584875, 680.5742378050529, 4596.263214239729, 3233.717129499062,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (73448.81539953795, 103.76290383113061, (
                46.90090915466628, 46.38696280769345, 48.32246643294831, 90.05043100788613,
                0.0)),
            "expenses": (866430.6947967692, 1657.1108348288712, (
                1598.9935810861289, 1249.2102852556436, 592.6098211502652,
                622.6320307334164, 0.0)),
            "commissions": (183887.30140510725, 766.7161477656991, (
                0.0, 484.18909355363866, 0.0, 0.0, 0.0)),
            "net_cf": (-12277376.488315236, 38040.096998880384, (
                9258.44652054449, 10514.711337563782, -14339.247070319621,
                -32339.500024610028, 0.0)),
        },
        "result_pols": {
            "pols_if": (596.8344525199502, 0.9503676559204332, (
                0.9503676559204332, 0.6772241686389492, 0.555904706680624,
                0.357773948625664, 0.010114940801653169)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (591.8420145751967, 0.9503676559204332, (
                0.9503676559204332, 0.6724848521578315, 0.549502730733681,
                0.3527602304883658, 0.009942436499182937)),
            "pols_waived": (4.992437944753522, 0.006577580719513222, (
                0.0, 0.004739316481117719, 0.00640197594694289, 0.005013718137298173,
                0.00017250430247023153)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4439349119654333, 0.0014867000171672727, (
                0.0002180675804896192, 2.7243136324624264e-05, 0.0001326646128849058,
                0.0007584372873709174, 0.0)),
            "pols_lapse": (0.49631780315334706, 0.003586442950191472, (
                0.003586442950191472, 9.867815532156275e-05, 0.00036759754167144364,
                0.0002355398463903356, 0.0)),
            "pols_maturity": (0.010114940801653169, 0.010114940801653169, (
                0.0, 0.0, 0.0, 0.0, 0.010114940801653169)),
            "age": (59500.0, 100.0, (
                0.0, 25.0, 50.0, 75.0, 100.0)),
            "age_man": (59004.0, 99.0, (
                0.0, 25.0, 50.0, 74.0, 99.0)),
            "mort_rate": (40.251304456, 0.31261696400000005, (
                0.0027500000000000003, 0.00048262500000000004, 0.00286, 0.025144031,
                0.31261696400000005)),
            "lapse_rate": (10.740498867336571, 0.044366690288294604, (
                0.044366690288294604, 0.0017595709302061847, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.11176577149130817, 0.0007401156244647433, (
                0.0, 0.0005536713808935723, 0.0, 0.0, 0.0)),
        },
    },
    27: {"rows": 841, "months": (0, 210, 420, 630, 840),
        "result_cf": {
            "pols_if": (340.18583040928246, 0.6717619418194699, (
                0.6717619418194699, 0.5729643854427491, 0.4574952366030967,
                0.25217993718824444, 0.010114940801653169)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (749527.7761831969, 1543.7081534121746, (
                500.8237987407309, 681.7215515401656, 1072.2583861920707,
                1486.8761022814983, 0.0)),
            "claims_diagnosis": (2531684.4441134008, 6394.012323355765, (
                398.76061550742804, 1946.4294842629456, 5364.5938619721, 4383.355025773379,
                0.0)),
            "claims_surgery": (975947.8864823049, 2524.6846693768944, (
                135.2809437607933, 725.5068337232611, 2112.507252410995, 1682.358312494812,
                0.0)),
            "claims_hospital": (3908884.7689231406, 9720.290857351973, (
                1616.9495488558575, 2575.567824633993, 5378.33407740208, 9434.478746916742,
                0.0)),
            "claims_event": (240147.40466947498, 397.4774203067992, (
                345.1919515195542, 277.493962152613, 312.0306833871402, 380.8981000504601,
                0.0)),
            "claims_liability": (88847.99455957953, 201.65433861599632, (
                121.25095196000476, 162.15234575977385, 114.63675614648263,
                60.42577455765815, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4611473.588774986, 19139.040753393238, (
                283.11699236805407, 1265.5211774474594, 5005.710254592031,
                17505.087458890725, 0.0)),
            "claims_lapse": (2684733.1857493054, 4597.1412517185845, (
                3891.5422482808044, 4541.815676687127, 4145.078521155683,
                2270.6749554774015, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (52669.159559498454, 103.76290383113061, (
                43.07559228510635, 45.80193107215637, 69.37839864759651, 102.853349300967,
                0.0)),
            "expenses": (237193.63374378375, 366.97245056105913, (
                268.704776727788, 324.1086522548572, 365.9759776301487, 285.2853964732524,
                0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-16081109.842758672, 37817.01520823213, (
                -7604.697420006122, -12546.119439534352, -23940.504169536325,
                -37592.29322221689, 0.0)),
        },
        "result_pols": {
            "pols_if": (340.18583040928246, 0.6717619418194699, (
                0.6717619418194699, 0.5729643854427491, 0.4574952366030967,
                0.25217993718824444, 0.010114940801653169)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (336.0795983155317, 0.6651843610999567, (
                0.6651843610999567, 0.5665170116558399, 0.451580292949341,
                0.24843474845246954, 0.009942436499182937)),
            "pols_waived": (4.106232093750755, 0.006577580719513222, (
                0.006577580719513222, 0.006447373786909237, 0.0059149436537557255,
                0.0037451887357748976, 0.00017250430247023153)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.43706300013219584, 0.0014867000171672727, (
                3.237961503257828e-05, 0.00010560371917870467, 0.00036460957382001484,
                0.0012750483255024943, 0.0)),
            "pols_lapse": (0.22458400088562197, 0.00044506915260860466, (
                0.00044506915260860466, 0.00037900007983249944, 0.00030192225202460224,
                0.00016539307824317367, 0.0)),
            "pols_maturity": (0.010114940801653169, 0.010114940801653169, (
                0.0, 0.0, 0.0, 0.0, 0.010114940801653169)),
            "age": (54280.0, 100.0, (
                30.0, 47.0, 65.0, 82.0, 100.0)),
            "age_man": (53929.0, 99.0, (
                29.0, 47.0, 64.0, 82.0, 99.0)),
            "mort_rate": (40.140902395000005, 0.31261696400000005, (
                0.000578259, 0.0022094930000000003, 0.00952182, 0.059014142,
                0.31261696400000005)),
            "lapse_rate": (6.728000000000002, 0.008, (
                0.008, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    28: {"rows": 1214, "months": (0, 303, 606, 909, 1213),
        "result_cf": {
            "pols_if": (651.7356182951658, 1.0, (
                0.0, 0.7422025078453695, 0.597028090223788, 0.39879903900317576,
                0.01573467415662562)),
            "premiums": (5458037.93453693, 31000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (957652.5232309299, 1727.497865524383, (
                0.0, 503.24523860355237, 758.171354590388, 1553.766111669775, 0.0)),
            "claims_diagnosis": (2844503.4397637304, 6942.610760739235, (
                0.0, 265.5093795087027, 2434.405041501846, 6532.793656954433, 0.0)),
            "claims_surgery": (1094506.2989921651, 2741.2995262871573, (
                0.0, 91.03250283152522, 915.9374525677175, 2560.700024977739, 0.0)),
            "claims_hospital": (5033285.216605633, 10877.562362571945, (
                0.0, 1603.1871057843496, 2938.9087480576127, 9003.805949515541, 0.0)),
            "claims_event": (466414.7324455577, 825.1950652773655, (
                0.0, 469.8055381886979, 293.26923338096486, 408.385804518891, 0.0)),
            "claims_liability": (195939.35652595814, 397.01457635880297, (
                0.0, 133.9652561733524, 166.04017606666008, 99.92897090056658, 0.0)),
            "claims_neonatal": (106330.71566469797, 50960.77033702015, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3693345.728691647, 15452.174005445037, (
                0.0, 150.54925788659284, 1140.5748909241493, 8197.877220909719, 0.0)),
            "claims_lapse": (2695713.6444463665, 3634.35967471753, (
                0.0, 2879.424595886751, 3624.5469971203534, 2656.063753974769, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (306.8990721102326, 122.13295817708449, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (79991.41628495834, 112.94038430248042, (
                0.0, 52.72218626870429, 50.0436886417363, 98.20986179480309, 0.0)),
            "expenses": (1023158.3723287045, 116618.67384517119, (
                0.0, 489.48202243394735, 649.1774572650257, 714.9523621959561, 0.0)),
            "commissions": (365814.725479282, 212940.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13098925.134994812, 298654.88142320653, (
                0.0, -6638.923083566176, -12971.075040116453, -31826.483717412193, 0.0)),
        },
        "result_pols": {
            "pols_if": (651.7356182951658, 1.0, (
                0.0, 0.7422025078453695, 0.597028090223788, 0.39879903900317576,
                0.01573467415662562)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (623.4132824294888, 1.0, (
                0.0, 0.7087880567940755, 0.5644359496686131, 0.3724567026882991,
                0.014479502541251158)),
            "pols_waived": (28.32233586567702, 0.033465443388170354, (
                0.0, 0.033414451051293974, 0.032592140555174946, 0.02634233631487666,
                0.0012551716153744623)),
            "pols_void": (0.004975732986288799, 0.0010055425391276573, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4688979472027065, 0.001597648034567177, (
                0.0, 2.4795974959580607e-05, 0.00011882414336846976, 0.0007677295188750898,
                0.0)),
            "pols_lapse": (0.5103916456543809, 0.004260729152353977, (
                0.0, 0.00047425102707176304, 0.00037760229114164047, 0.00024873982532204003,
                0.0)),
            "pols_maturity": (0.01573467415662562, 0.01573467415662562, (
                0.0, 0.0, 0.0, 0.0, 0.01573467415662562)),
            "age": (59500.0, 100.0, (
                0.0, 24.0, 49.0, 74.0, 100.0)),
            "age_man": (58999.0, 99.0, (
                0.0, 23.0, 49.0, 74.0, 99.0)),
            "mort_rate": (36.60709496000001, 0.28419724, (
                0.0, 0.00040083, 0.0023857, 0.02285821, 0.28419724)),
            "lapse_rate": (10.71868384958151, 0.05000000000000001, (
                0.0, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.5142852979545227, 0.0041887834992132555, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    29: {"rows": 1441, "months": (0, 360, 720, 1080, 1440),
        "result_cf": {
            "pols_if": (685.9667451621023, 1.0, (
                0.0, 0.7692315245852609, 0.6001307101665907, 0.40265237717628155,
                0.0008271759867115375)),
            "premiums": (3631234.5259069935, 20442.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_disability": (863526.7845587025, 1708.8933295561164, (
                0.0, 314.59180982476454, 540.2195865481889, 1532.6044313249117, 0.0)),
            "claims_diagnosis": (2687523.292529597, 4788.8245738146725, (
                0.0, 315.23919785770306, 2791.977098167063, 4643.722256491843, 0.0)),
            "claims_surgery": (966651.9847024132, 1796.7553564685602, (
                0.0, 92.93088310260448, 966.9392379303648, 1744.6805359822733, 0.0)),
            "claims_hospital": (6114140.923396649, 12859.190980060912, (
                0.0, 1844.7582492533177, 3170.381770462911, 11607.15835265547, 0.0)),
            "claims_event": (490536.2917241045, 778.7608794369789, (
                0.0, 300.806651765453, 265.1292579308093, 729.0184801493516, 0.0)),
            "claims_liability": (173826.89684701085, 338.2943530669774, (
                0.0, 208.2872445796195, 142.49709051164214, 86.7413468425864, 0.0)),
            "claims_neonatal": (107374.15003142251, 51476.63355170895, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2704571.6921356223, 12568.348094397994, (
                0.0, 34.13615622298089, 324.41459999053905, 4424.429846400336, 0.0)),
            "claims_lapse": (2008247.683301719, 2508.3363415310296, (
                0.0, 1845.9521548887105, 2499.2944750233914, 1834.34283622755, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (61.12866191956053, 40.6816149557701, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (81904.19017292296, 139.1112968050115, (
                0.0, 38.55716448972275, 48.11672531508318, 114.42792176943848, 0.0)),
            "expenses": (1102642.956016212, 77029.6877679979, (
                0.0, 557.3425731659987, 787.6189348400741, 957.2066724727991, 0.0)),
            "commissions": (242013.5226668533, 140251.41, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13911786.970838156, 196912.81485803908, (
                0.0, -5552.602085150876, -11536.588776720067, -27674.33268031656, 0.0)),
        },
        "result_pols": {
            "pols_if": (685.9667451621023, 1.0, (
                0.0, 0.7692315245852609, 0.6001307101665907, 0.40265237717628155,
                0.0008271759867115375)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (672.4535101870151, 1.0, (
                0.0, 0.7546055703811044, 0.5856856738202589, 0.3904001825954083,
                0.0007954112374912272)),
            "pols_waived": (13.513234975087183, 0.014625954204156515, (
                0.0, 0.014625954204156515, 0.01444503634633179, 0.012252194580873248,
                3.176474922031034e-05)),
            "pols_void": (0.003000839204897909, 0.0010055425391276573, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.45320145234546866, 0.0017870431695127063, (
                0.0, 9.337170960591611e-06, 5.086477770134487e-05, 0.0006290919917727334,
                0.0)),
            "pols_lapse": (0.54297053246292, 0.004260915161663436, (
                0.0, 0.0005049183259732361, 0.00039186293676663023, 0.00026081787450541025,
                0.0)),
            "pols_maturity": (0.0008271759867115375, 0.0008271759867115375, (
                0.0, 0.0, 0.0, 0.0, 0.0008271759867115375)),
            "age": (72050.0, 110.0, (
                0.0, 20.0, 50.0, 80.0, 110.0)),
            "age_man": (71719.0, 109.0, (
                0.0, 19.0, 49.0, 79.0, 109.0)),
            "mort_rate": (63.575908319999996, 0.44785584, (
                0.0, 0.00014565, 0.0010166, 0.01858817, 0.44785584)),
            "lapse_rate": (11.67868384958151, 0.05000000000000001, (
                0.0, 0.008, 0.008, 0.008, 0.008)),
            "waiver_rate": (0.2212529353747129, 0.0018095779933740008, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    30: {"rows": 817, "months": (0, 204, 408, 612, 816),
        "result_cf": {
            "pols_if": (284.61171034328237, 0.9398281683209537, (
                0.9398281683209537, 0.548418939639566, 0.2993993638664453,
                0.11349374774377656, 0.0038864971551818965)),
            "premiums": (11022178.47501503, 66727.79995078771, (
                66727.79995078771, 38937.744714409186, 0.0, 0.0, 0.0)),
            "claims_disability": (514028.17488231463, 811.343055548201, (
                744.6281846445855, 696.4421560025737, 773.3345337602794, 698.9586295676769,
                0.0)),
            "claims_diagnosis": (2637324.9901170777, 5944.357895496193, (
                1071.2414815334187, 3352.115301375317, 5762.497563210336,
                3417.1484845753903, 0.0)),
            "claims_surgery": (937483.0678330809, 2167.8551366936967, (
                347.0608942387468, 1176.6058444080911, 2105.155977371532,
                1191.5847464316978, 0.0)),
            "claims_hospital": (2504408.214548845, 4917.022340733723, (
                2441.564284205615, 2699.627112525068, 3993.084779140081, 4451.317000247913,
                0.0)),
            "claims_event": (177559.56851062717, 459.64884862996854, (
                459.64884862996854, 269.3916829598596, 218.47113854672946,
                178.59144877716147, 0.0)),
            "claims_liability": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_neonatal": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4264609.303059512, 15985.842067471613, (
                61.8596521656223, 1448.1508333122488, 5062.458313423379, 14755.251840544131,
                0.0)),
            "claims_lapse": (8643388.435938146, 18936.265645399108, (
                1010.1596691171271, 18441.8174698794, 14728.453652907088, 7244.939546743834,
                0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (37887.347179401564, 60.81826173270449, (
                60.81826173270449, 49.325688468034315, 54.84467589023296,
                51.828990136415946, 0.0)),
            "expenses": (725389.3559365219, 3712.3212648677672, (
                3712.3212648677672, 2254.0548014616234, 234.81006269423108,
                124.63519242315431, 0.0)),
            "commissions": (330665.3542504508, 2001.8339985236312, (
                2001.8339985236312, 1168.1323414322756, 0.0, 0.0, 0.0)),
            "net_cf": (-9750565.33724095, 54816.663411128524, (
                54816.663411128524, 7382.081482584696, -32933.110696943884,
                -32114.255879447373, 0.0)),
        },
        "result_pols": {
            "pols_if": (284.61171034328237, 0.9398281683209537, (
                0.9398281683209537, 0.548418939639566, 0.2993993638664453,
                0.11349374774377656, 0.0038864971551818965)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_pay": (284.61171034328237, 0.9398281683209537, (
                0.9398281683209537, 0.548418939639566, 0.2993993638664453,
                0.11349374774377656, 0.0038864971551818965)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_void": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.21499201705238347, 0.0006087047459637877, (
                4.949472029710657e-05, 0.00010914965606608154, 0.0002606532935841319,
                0.0005829531003387641, 0.0)),
            "pols_lapse": (0.7209496541133862, 0.0023823846238246256, (
                0.0023823846238246256, 0.0013899919730507569, 0.0007583311735826258,
                0.0002862343534480459, 0.0)),
            "pols_maturity": (0.0038864971551818965, 0.0038864971551818965, (
                0.0, 0.0, 0.0, 0.0, 0.0038864971551818965)),
            "age": (53548.0, 100.0, (
                32.0, 49.0, 66.0, 83.0, 100.0)),
            "age_man": (53548.0, 100.0, (
                32.0, 49.0, 66.0, 83.0, 100.0)),
            "mort_rate": (37.9222162, 0.31, (
                0.00063178, 0.0023857, 0.01039717, 0.0599254, 0.31)),
            "lapse_rate": (24.510000000000005, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
            "waiver_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Child_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# Child's own: the comparison on the splice grid's core, built as TestTheSplice builds
# it, at the contract's extremes, at the interface's edges and on points counting
# no paying policy, where the claims pass the largest float, where the claims total's order
# shows and on keys written as floats; the residuals NaN; the mortality array from the
# table's first age; the refusals; the deepest calls on a 1 MiB stack; a Reference set
# late; and the runner.
#
# Every C4 comparison here passes the model's also, _child_c4_also, the spec's c4_also,
# which the conventions' C4 passes on the committed points: every cell of a code at every
# code it takes, in every month of the frame and the month after it, the counts at
# AFT_DECR, the seven benefits, the incidence, the four ledgers and the covers among them
# (UKLIB-SEC-PLAN.md, M15).  TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_
# row, which needs no compiler, holds it to the codes each cell takes in modelx, row by
# row.  Each compares C4_CHUNK rows at a time (_chunked_mismatches): a Child row runs up to
# 1,441 months.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _child_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _CHILD_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code beside a
    month: each of a month and a timing, a kind, a cause or a cover, read from the space, so
    that such a cell added later, under whatever name, is held with the others."""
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
    by its parameter's name, ``invalid timing``, ``invalid kind``, ``invalid cause`` or
    ``invalid cover``.  A refused call caches nothing.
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
    """A stand-in for a point, which records what :func:`_child_c4_also` asks of each cell
    of a code, the arguments of each call, over the point's frame; its References and its
    frame are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A Child row runs up to 1,441 months, and caches about 170
# values a month swept with C4's also, so each comparison takes a few rows, removed and
# collected before the next (KRLIB-SEC-PLAN.md §6.7, *Record — M8*, after §6.5's *Record
# — M12*).
C4_CHUNK = 6


def _chunked_mismatches(build, root, table, *, refs=None, edits=None, size=C4_CHUNK):
    """C4 on the rows of ``table``, ``size`` at a time: each chunk beside the build in a
    directory of its own under ``root``, the other inputs changed by ``edits``
    (``kr_sec_support.compiled_case``), compared under ``refs`` with the model's ``also``
    (``kr_sec_support.compiled_mismatches``), and removed, and collected, before the next,
    so that no comparison holds more than a chunk's values.  The mismatches, each naming
    the chunk's first row."""
    found = []
    for start in range(0, len(table), size):
        chunk = table.iloc[start:start + size]
        case = compiled_case(build, root / f"chunk{start}", model_points=chunk,
                             edits=dict(edits or {}))
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, also=_child_c4_also)]
        shutil.rmtree(case.parent)
        gc.collect()
    return found


# The contract's extremes (product-spec.md, held by proj_len() and Data), each a variant of
# S's table, as (the S point or variant it changes, the columns it changes): the longest
# cover, the 110세만기 from 계약나이 0, 1,321 months, the 태아 variant born at six months, male, and
# the variant born at 0, female, her 계약자 too, both waivers on, the 계약자 at payer_age_max, 47,
# and the broad definitions on; and a point issued at 80, 30년납 to 110세, its child's waiver's
# window to 만나이 109, under issue_age_max 80 and ref_age 120, the 기준연령 at the mortality
# clamp's top (EXTREME_REFS).  Each is issued now and future_horizon_mth, 120 months, after
# the valuation date, and restated in force in its last month.
EXTREMES = {
    41: (11, {"payer_age": 47, "broad_def": 1}),
    42: (12, {"payer_age": 47, "broad_def": 1, "sex": "F", "payer_sex": "F"}),
    43: (2, {"issue_age": 80, "term_age": 110, "prem_period_years": 30}),
}
EXTREME_REFS = {"issue_age_max": 80, "ref_age": 120.0}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, built by the generator from a copy of S's table
    with :data:`EXTREMES` appended, read under :data:`EXTREME_REFS` where S has them: each
    twin, the same issued 120 months on, and the same restated in its last month, opened
    with S's state there.  So ``t`` reaches 1,442, the policy month ``u`` 1,320, the
    mortality's age 120, the incidence's 만나이 110 and the child's waiver's 109, the
    furthest ``spec_sec.py`` sizes for."""
    table = _with(_s_table_with_variants(), {
        point: (base, {**changes, "policy_id": f"CH-KR-70{point}"})
        for point, (base, changes) in EXTREMES.items()}).loc[list(EXTREMES)]
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        last = {p: _point(s, p).proj_len() - 1 for p in EXTREMES}
        rows, _ = build_sec_table(_spec(tuple(last.items()),
                                        tuple((p, 120) for p in EXTREMES)), s)
    finally:
        _release_all(s)
        s.close()
    return rows.set_index("point_id")


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, under :data:`EXTREME_REFS`, read every cache as
    far as ``spec_sec.py`` sizes it for, each read over every cell of its parameter: ``t``
    to 1,442, the roll-forward's month after the month after the frame of 1,441 months
    issued at the horizon, in the cells of ``t`` and the counts' timings, and every other
    cell of ``t`` and a code to 1,441, the month after the frame; the policy month ``u`` to
    1,320, the longest cover's last; the mortality's ``x`` to 120 with both sexes, the
    계약자's age clamped and the 기준연령's;
    the incidence's ``x`` to 110, the insured's 만나이 at the terminal 계약해당일, with every
    cause; the child's waiver's ``x`` to 109; every cover and both of the module's terms;
    and every timing, kind and cause beside ``t``.  modelx sweeps every row fully, and the
    compiled model must agree everywhere.  A cache one too small for the contract raises
    ``IndexError`` compiled where modelx reads on, and fails here, though the spec check
    passes it, which holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    table = _contract_extremes(tmp_path / "s")
    folder = _sec_inputs(tmp_path / "rows", table)
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in EXTREME_REFS.items():
            setattr(model.Projection, ref, value)
        reach = {}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _child_c4_also(p)
            for cells in p.cells.values():
                params = tuple(cells.parameters)
                for args in _cached_args(cells):
                    for param, arg in zip(params, args):
                        reach.setdefault((params, param), set()).add(arg)
            del p
            _release(model, key)
        top = {key: max(args) for key, args in reach.items()
               if key[1] != "name" and all(type(a) is int for a in args)}
        assert top == {
            (("t",), "t"): 1442, (("t", "timing"), "t"): 1442,
            **{(("t", code), "t"): 1441 for code in ("kind", "cause", "cover")},
            **{(("t", code), code): value for code, value in (
                ("timing", 3), ("kind", 11), ("cause", 10), ("cover", 10))},
            (("cover",), "cover"): 10, (("x", "s"), "x"): 120, (("x", "s"), "s"): 1,
            (("x", "cause"), "x"): 110, (("x", "cause"), "cause"): 10,
            (("x",), "x"): 109, (("u",), "u"): 1320, (("timing",), "timing"): 1}, top
    finally:
        _release_all(model)
        model.close()
    found = _chunked_mismatches(build, tmp_path / "extremes", table, refs=EXTREME_REFS)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_interface_s_edges(
        sec_build, tmp_path):
    """C4 at the in-force interface's edges and on points counting no paying policy:
    compiled, every cell is modelx's.

    The committed table with the edits of the edges test (:func:`_interface_edges`): a
    premium of the least positive float, amounts of 0, the ratios and the ledgers at their
    ends, the contract's bounds at their edges, a state one month past its rule's edge, a
    point counting no policy at all, the months written as floats and a point issued at the
    horizon; and with the edits of the count's test (:func:`_counting_none`), the anchor at
    납입완료 and inside its 납입기간 counting no paying policy, every policy waived.  The
    frame accepts each.  modelx sweeps every row fully, and the compiled model must agree
    everywhere: the edited rows by default, every row on the full grid.
    """
    build = sec_build(SEC)
    edit, edited = _interface_edges()
    table = edit(_committed())
    if not SEC_FULL:
        table = table.loc[list(edited)]
    found = _chunked_mismatches(build, tmp_path / "edges", table)
    none_edit, none = _counting_none()
    found += _chunked_mismatches(build, tmp_path / "none",
                                 none_edit(_committed()).loc[list(none)])
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_total(
        sec_build, tmp_path):
    """C4 where the claims, the risk premium, the benefit cost and the exits pass the
    largest float: compiled, each sum is modelx's infinity, its carried error, NaN, not
    added back.

    The twin of :data:`INFINITE_POINT` at :data:`INFINITE_COUNT`
    (:func:`_infinite_total_row`) and the rows of :data:`INFINITE_SUMS`
    (:func:`_infinite_sum_rows`) go beside the build, each in a case of its own.  modelx
    sweeps each row fully, every sum in every month among it, and the compiled model must
    agree everywhere, so that a compiled loop whose finite guard compiled otherwise than
    modelx runs it parts here (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*; M8's
    review, finding 1).
    """
    build = sec_build(SEC)
    found = _chunked_mismatches(build, tmp_path / "infinite", _infinite_total_row())
    for i, (case, point, columns, count, _) in enumerate(INFINITE_SUMS):
        row, _, _ = _infinite_sum_rows(point, columns, count)
        found += [f"{case}: {line}" for line in _chunked_mismatches(
            build, tmp_path / f"sums{i}", row)]
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_a_total_s_order_shows(
        sec_build, sec_model, tmp_path):
    """C4 on the rows where the claims total's, the benefit cost's and the risk
    premium's order shows: compiled, each total is modelx's, in S's order.

    The rows of :func:`_order_row`, :func:`_benefit_order_row` and :func:`_risk_order_row`,
    on which the representation tests hold the claims total, the benefit cost and the risk
    premium to their terms added in S's order, the reverse parting from each, go beside the
    build.  modelx sweeps each row fully, and the compiled model must agree everywhere: a
    compiled loop over the terms in another order gives the other bits (M8's review,
    finding 2).
    """
    build = sec_build(SEC)
    row, _ = _order_row(sec_model)
    benefits, _ = _benefit_order_row(sec_model)
    _release_all(sec_model)
    risk, _, _ = _risk_order_row()
    found = _chunked_mismatches(build, tmp_path / "order", row)
    found += _chunked_mismatches(build, tmp_path / "benefits", benefits)
    found += _chunked_mismatches(build, tmp_path / "risk", risk)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the terms, the waits and the flags.  And every assumption
# table's numeric key the arrays are keyed by: the mortality's and the incidence's ages.
FLOAT_COLUMNS = ("duration_mth", *INTS, *FLAGS)


def _floated(column):
    return lambda t: t.assign(**{column: t[column].astype(float)})


FLOAT_KEYS = {MORT: _floated("age"), INC: _floated("age")}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 40.0 as 40, as modelx does.

    The committed table with its labels written ``1.0`` to ``30.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), and the assumption tables' ages as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every number of the same type, so that a key read as
    a float fails here, naming its cell, and not in the compiled sweep.  Then modelx sweeps
    the core's points by default, every point on the full grid, and the compiled model must
    agree everywhere, every ``Data`` array included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    folder = _sec_inputs(tmp_path / "floats", floats, FLOAT_KEYS)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    assert all(pd.read_csv(folder.parent / file)["age"].dtype == float
               for file in FLOAT_KEYS)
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
    table = floats if SEC_FULL else floats.loc[[float(p) for p in CORE_POINTS]]
    found = _chunked_mismatches(build, tmp_path / "compared", table, edits=FLOAT_KEYS)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_mortality_array_is_held_from_the_table_s_first_age(sec_build,
                                                                         tmp_path):
    """Compiled, ``Data.mort_table_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, and ``Data.mort_age_first()`` the
    shipped first age moved, where an array padded from age 0 raised ``MemoryError``
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`): read in a child,
    each space's class from an extension module.  modelx's are read from the shipped model
    read afresh, no point swept, and closed: ``sec_model`` would sweep the committed model
    for them and hold it to the module's end.  And the first point's ``proj_len`` and
    ``result_cf`` on the moved table, asked in the same child, are modelx's, modelx's read
    from the moved table afresh and closed: each ``proj_len()``'s refusal of a table that
    does not hold every age from 0 to 120, in modelx's words.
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
    refusal = (f"ValueError: point_id 1: mort_table.csv holds ages {MOVED_AGES} to "
               f"{MOVED_AGES + 120}, where the model reads every age from 0 to 120")
    assert want == [("raised", refusal)] * 2, want
    assert got["values"][0] == want, got["values"]


def _core_grid_tables(root):
    """The core's rows of the splice grid (:data:`CORE_GRID`), each pair's built by the
    generator as :func:`_splice_pair` builds it, from its own copy of S's table read under
    the pair's References, S closed before any comparison: ``[(table, the References)]``,
    the main pair's and the formula pair's.  The class's ``spliced`` holds four models,
    two S models among them carrying the generator's sweeps, which a compiled comparison
    has no use for (KRLIB-SEC-PLAN.md §6.8, *Record — M14*)."""
    pairs = []
    for pair, s_table, refs in ((0, _s_table_with_variants(), SPLICED_REFS),
                                (2, _s_cap_table(), {**SPLICED_REFS, **CAP_REFS})):
        cases = [case for case in sorted(CORE_GRID) if _pair_of(case[0]) == pair]
        s = mx.read_model(temp_inputs(root / f"s{pair}", model_path(TWIN),
                                      model_points=s_table), name=_name(f"core_s{pair}"))
        try:
            for ref, value in refs.items():
                setattr(s.Projection, ref, value)
            derived = [(p, d) for kind, p, d in cases if kind != "future" and d > 0]
            futures = [(p, -d) for kind, p, d in cases if kind == "future"]
            table, _ = build_sec_table(_spec(derived, futures), s)
        finally:
            _release_all(s)
            s.close()
        table = table.set_index("point_id")
        core = [_label(table, _row_kind(kind, d), p, d) for kind, p, d in cases]
        pairs.append((table.loc[core], refs))
    return pairs


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid's core is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the others
    return (sample_sec.py).  What the compiled model computes on them is held here: the
    core's rows of the splice grid (:data:`CORE_GRID`), S's points and its variants
    restated in force at T2's months and issued later, the months in utero, the birth and
    the waivers among them, under the splice's References (:data:`SPLICED_REFS`), and the
    formula pair's under :data:`CAP_REFS` too, each built as T2 builds them
    (:func:`_core_grid_tables`).  The core reaches every branch the full grid reaches,
    which :meth:`TestTheSplice.test_the_core_grid_reaches_every_branch` holds, and it is
    compared in both runs: the full grid's rows, each up to 1,441 months, would add hours
    to the shard, past the cython_kr job's hour (KRLIB-SEC-PLAN.md §6.7, *Record — M8*,
    after §6.5's *Record — M12*).  The test carries no ``sec_full`` mark, since a skipped
    compile test fails the cython_kr job.  The rows go beside the build :data:`C4_CHUNK`
    at a time (:func:`_chunked_mismatches`), modelx sweeps every point fully, and the
    compiled model must agree at every argument modelx caches, identically on x86-64 and
    to 1e-12 relative elsewhere, with every raise and every ``Data`` array
    (``kr_sec_support.compiled_mismatches``).
    """
    build = sec_build(SEC)
    found, compared = [], 0
    for pair, (table, refs) in enumerate(_core_grid_tables(tmp_path / "grid")):
        compared += len(table)
        found += _chunked_mismatches(build, tmp_path / f"pair{pair}", table, refs=refs)
    assert compared == len(CORE_GRID), compared
    assert not found, _mismatch_lines(found)


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


# The inputs the frame accepts that send a residual a NaN, as (case, the References, the S
# point whose twin is asked, the checks that fail): each of the three expenses and the
# inflation at NaN, held, not refused (HELD_NONFINITE), each failing the cash flow
# statement alone.  Each on the anchor's twin.
NAN_INPUTS = [(ref, {ref: NAN}, 1, ("check_net_cf",)) for ref in _HELD]


@pytest.mark.cython
def test_no_compiled_check_passes_a_residual_that_is_not_a_number(sec_build, tmp_path):
    """Compiled, a residual NaN reaches its check as in modelx, and the check fails it
    (:func:`test_a_check_fails_a_residual_that_is_not_a_number`).

    The NaN tests replace residuals' and floors' formulas, which no compiled model can, and
    stay on modelx (KRLIB-SEC-PLAN.md §6.4, *Record — M9*, *Carried*); the compiled model
    runs the same source, each ``max`` and ``min`` in it written value first, which C4
    holds.  What an input the frame accepts does compiled is held here: each input of
    :data:`NAN_INPUTS`, an expense or the inflation at NaN, set on the base ``Projection``
    before any ItemSpace is made.  On the anchor's twin, each residual is NaN at each month
    modelx's is, and each check is the bool modelx's is, the cash flow statement's False,
    every other True.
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
            calls = ([(resid, (t,)) for check, resid in CHECKS
                      if p.cells[resid].parameters for t in range(p.proj_len())]
                     + [(resid, ()) for check, resid in CHECKS
                        if not p.cells[resid].parameters]
                     + [(check, ()) for check, _ in CHECKS])
            want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
            del p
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
            if cell in nan:
                assert math.isnan(c) == math.isnan(m), (case, cell, args, m, c)
                nan[cell] = nan[cell] or math.isnan(c)
            else:
                assert type(c) is bool and c == m == (cell not in failing), (case, cell, m,
                                                                            c)
        assert [check for check, resid in CHECKS if nan[resid]] == list(failing), (
            case, nan)


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the files by absolute path.  A refusal names a file by its Reference, so the child's
# names the path, and the test writes each path as the file's name (_named), as modelx,
# reading the files by name, writes it.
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

# The files a case may hold its own copy of, each with the Data Reference that names it.
CASE_FILES = {TABLE: "model_point_file", MORT: "mort_table_file", INC: "incidence_file",
              BASIS: "basis_file", NEO: "neonatal_file", LAPSE: "lapse_table_file",
              AV: "av_table_file"}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 29.5 to 29, and a
# NaN or an infinity cannot be set at all, which raises as it is set.  Each is a bound only
# refusals read (test_model_conventions_kr.py's
# test_every_int_reference_is_a_bound_only_refusals_read).  The Projection
# docstring and model-sec.md say to set each bound whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.  The
# 기준연령 and its sex, the surrender charge's years and the liability block's cycle, which
# the frame reads as whole numbers, are floats, as set, and so is every other Reference the
# model computes with (Projection's docstring), so that every value of them the frame
# refuses is compared, compiled too (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*; M8's
# review, finding 3).
INT_REFERENCES = ("issue_age_min", "issue_age_max", "term_age_max", "birth_month_max",
                  "payer_age_min", "payer_age_max", "Data.future_horizon_mth")


def _set_reference(model, ref, value):
    """Set ``ref`` on ``model``'s ``Projection``, or, named ``"Data.<name>"``, on its
    ``Data``, as the compiled refusals' child sets it."""
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)


def _reference(model, ref):
    """The value of ``ref`` on ``model``, named as :func:`_set_reference` names it."""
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


def _order_inputs(entries, label):
    """What :func:`_order_model` reads for ``entries`` broken on ``label``, as ``(the
    table's edit, {file: its edit}, the References)``."""
    edits, inputs, refs = [], {}, {}
    for _, entry_refs, breaks, _, _ in entries:
        refs.update(entry_refs)
        if breaks is None:
            continue
        edit, files = breaks(label)
        edits.append(edit)
        for name, each in files.items():
            before = inputs.get(name)
            inputs[name] = each if before is None else (
                lambda m, a=before, b=each: b(a(m)))
    return _then(*edits), inputs, refs


# Projection's idx past the extract's last row, 30, and -1, beside the last row, 29, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(30, "point_id", ()), (30, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (13,)), (29, "point_id", ()),
             (29, "proj_len", ()), (29, "net_cf", (13,))]

# Calls outside the caches spec_sec.py sizes, either side of each, which raise IndexError
# in the compiled model alone, as (call, arguments, what modelx does), on the extract's
# first row, the anchor's twin, a 태아 point covered 1,201 months, male: a month either side
# of the t cache; a code either side of the inner width in each cell of a code, a cover
# either side of the sums assured's cache and a term either side of the module's; an age
# either side of each age cache, and a sex either side of the mortality's width; a policy
# month either side of the u cache, in each of its cells (JPLIB-SEC-PLAN.md §4, *Decided at
# the review of M6*; M8's review, finding 7).  And each cell inside its cache that reads
# past another's (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*), every one a
# compiled call of each cell at its cache's last argument found, on this row, the
# 110세만기 point's and the point issued at the horizon (M8): the counts at AFT_DECR in the
# t cache's last month, 1,442, and the roll-forward's residual there, each of which reads
# the count carried into 1,443, past it.  modelx answers a month outside the frame with
# zero, the residual there among them; refuses a code it does not take, -1 among them; and
# reads an age past its cache at the clamp's top and one below 0 at its foot, the policy
# months past the frame and before the 계약일 at the progression's ends, and the child's
# waiver at a 만나이 past its window or below 0 at 0's: past the caches each a float it
# computes (None), and below them the number it reads, the mortality's at 0, male, the
# cancer incidence's at 0, male, the child's waiver's at 0, the 환급률's first value and the
# taper's.
COMPILED_ONLY = [
    ("net_cf", (1443,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    *[(cell, (1442, 3), ("ok", 0.0)) for cell in ("pols_if_at", "pols_pay_at",
                                                   "pols_waived_at")],
    ("check_pols_roll_fwd_resid", (1442,), ("ok", 0.0)),
    *[(cell, (0, code), ("raised", f"ValueError: invalid {parameter}"))
      for code in (12, -1)
      for cell, parameter in (("pols_if_at", "timing"), ("pols_pay_at", "timing"),
                              ("pols_waived_at", "timing"), ("claims", "kind"),
                              ("benefit_pp", "kind"), ("inc_rate", "cause"),
                              ("inc_rate_mth", "cause"), ("frac_open", "cause"),
                              ("cover_open", "cover"))],
    ("sum_assured", (11,), ("raised", "ValueError: invalid cover")),
    ("sum_assured", (-1,), ("raised", "ValueError: invalid cover")),
    ("neonatal_cost_pp", (2,), ("raised", "ValueError: invalid timing")),
    ("neonatal_cost_pp", (-1,), ("raised", "ValueError: invalid timing")),
    ("mort_rate_at_age", (121, 0), None),
    ("mort_rate_at_age", (-1, 0), ("ok", 0.0025)),
    ("mort_rate_at_age", (40, 2), ("raised", "ValueError: invalid sex")),
    ("mort_rate_at_age", (40, -1), ("raised", "ValueError: invalid sex")),
    ("inc_rate_by_age", (111, 2), None),
    ("inc_rate_by_age", (-1, 2), ("ok", 0.00018)),
    ("inc_rate_by_age", (40, 11), ("raised", "ValueError: invalid cause")),
    ("inc_rate_by_age", (40, -1), ("raised", "ValueError: invalid cause")),
    ("waiver_rate_child_by_age", (110,), None),
    ("waiver_rate_child_by_age", (-1,), ("ok", 0.0004380212)),
    ("refund_build_at", (1321,), None), ("refund_taper_at", (1321,), None),
    ("refund_build_at", (-1,), ("ok", 0.0)), ("refund_taper_at", (-1,), ("ok", 1.0)),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table or
    None, {file: its edit}, the References, [(position, cell, arguments)], the Data cells
    to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another; None is the committed
    table so labelled (:func:`_extract`); a case that edits the committed table edits it
    first, by its own labels, and is then relabelled, but :data:`NOT_HELD`'s, whose labels
    are the case.  A position, not a label, since a table ``Data`` refuses has no keys to
    give: each is the row's place in the table written, ``Projection``'s ``idx``, which the
    test indexes ``Projection`` by in modelx too.  A case that sets an int Reference to a
    value the compiled model cannot hold as set is left out (:func:`_held_compiled`), and
    held by itself instead (:data:`UNHELD`).
    """
    committed = _committed()

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return _relabel(table)[0] if table.index.name == "point_id" else table

    def at(label):
        return list(committed.index).index(label)

    held = _label(committed, "derived", 1, 240)
    future = _label(committed, "future", 1, -13)
    some = (1, held, future)
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), {}, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in LAPSE_BASIS_CASES:
        cases.append((f"a lapse basis the lapse table lacks, {case}", extract(edit),
                      {LAPSE: lambda m: m[m["lapse_basis"] != "flat"]}, {},
                      [(0, "result_cf", ())], ("model_point_table",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in some]
            if ref.endswith("_tol"):
                calls += [(at(held), check, ()) for check in CHECK_CELLS]
            cases.append((case, None, {}, {ref: value}, calls, ()))
    for case, ref, value, outcome, _ in DOMAINS:
        if outcome == "refused" and _held_compiled({ref: value}):
            cases.append((case, None, {}, {ref: value},
                          [(at(p), "result_cf", ()) for p in some], ()))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, None, {file: edit}, {}, [(at(1), "result_cf", ())], (cell,)))
    for case, edit, refs, point, *_ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit) if edit is not None else None, {}, refs,
                          [(at(point), cell, ()) for cell in ("result_cf", "proj_len")],
                          ()))
    for first, second in ORDER_PAIRS:
        label = first[3] if first[3] != 1 else second[3]
        edit, inputs, refs = _order_inputs([first, second], label)
        if _held_compiled(refs):
            cases.append((f"{first[0]} before {second[0]}", extract(edit), inputs, refs,
                          [(at(label), "result_cf", ())], ()))
    edges = _rate_edges()
    for bound in RATE_BOUNDS:
        label, edit_at, edge = edges[bound]
        past = _held(math.nextafter(edge, math.inf), lambda v, edge=edge: v <= edge)
        edit, inputs = edit_at(past)
        cases.append((f"the {bound} rate one float past its edge", extract(edit), inputs,
                      {}, [(at(label), cell, ()) for cell in ("result_cf", "proj_len")],
                      ()))
    moved = _label(committed, "derived", 9, 359)
    cases.append(("past its frame", extract(_set("duration_mth", [moved], 361)), {}, {},
                  [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    for low, high, age in ((0, 110, 111), (1, 120, 0)):
        cases.append((f"a mortality table of ages {low} to {high}", None,
                      {MORT: lambda m, low=low, high=high: m[(m["age"] >= low)
                                                              & (m["age"] <= high)]}, {},
                      [*[(at(p), "result_cf", ()) for p in (1, 8, 25)],
                       (at(1), "mort_rate_at_age", (age, 0))], ()))
    for case, edit, refs, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), {}, refs,
                          [(at(NOT_HELD_POINT), cell, args)], ("point_id",)))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, None, {}, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    for case, edits, _, row, cell, args in ZERO_DIVISORS:
        cases.append((case, None, edits, {},
                      [(at(_label(committed, *row)), cell, args), (at(1), "result_cf", ())],
                      ()))
    for horizon, kind, _ in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", None, {},
                          {"Data.future_horizon_mth": horizon},
                          [(at(future), "result_cf", ())], ("model_point_table",)))
    return cases


def _case_folder(root, cases):
    """One folder for ``cases``: the extract (:func:`_extract`) as the SEC table beside the
    shipped tables, and each case's own table and edited tables beside them, named by the
    case's number.  Returns the model folder and each case's files, ``{Data Reference: file
    name}``, which modelx and the compiled child each set before the case runs."""
    folder = temp_inputs(root, model_path(SEC), model_points=_extract(),
                         model_point_file=TABLE)
    files = []
    for i, (_, table, edits, *_) in enumerate(cases):
        named = {}
        if table is not None:
            named["model_point_file"] = f"case{i:03d}_sec.csv"
            _write_csv(table, folder.parent / named["model_point_file"])
        for file, edit in edits.items():
            named[CASE_FILES[file]] = f"case{i:03d}_{file}"
            _write_csv(edit(pd.read_csv(folder.parent / file)),
                       folder.parent / named[CASE_FILES[file]])
        files.append(named)
    return folder, files


def _modelx_outcomes(folder, cases, files):
    """Each case of ``cases`` in modelx, on one read of ``folder``: its files and its
    References set, its calls made on fresh ItemSpaces and its ``Data`` cells read, and
    both set back.  ``[(calls' outcomes, Data cells' outcomes)]``, each outcome as
    :func:`_did` gives it."""
    model = mx.read_model(folder, name=_name("refused"))
    shipped = {ref: getattr(model.Data, ref) for ref in CASE_FILES.values()}
    outcomes = []
    try:
        for (_, _, _, refs, calls, data), named in zip(cases, files, strict=True):
            for ref, name in named.items():
                setattr(model.Data, ref, name)
            kept = {ref: _reference(model, ref) for ref in refs}
            for ref, value in refs.items():
                _set_reference(model, ref, value)
            want = [_did(lambda: model.Projection[idx].cells[cell](*args))
                    for idx, cell, args in calls]
            outcomes.append((want, [_did(model.Data.cells[name]) for name in data]))
            _release_all(model)
            for ref, value in kept.items():
                _set_reference(model, ref, value)
            for ref in named:
                setattr(model.Data, ref, shipped[ref])
    finally:
        _release_all(model)
        model.close()
    return outcomes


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
    :data:`EXTRACT_LABELS`, and that reads no ``Data`` cell, on one read of a folder that
    holds them all (:func:`_case_folder`); :data:`NOT_HELD`'s, whose labels are the
    vectors' bounds, are another test's, and ``Data``'s refusals are held to their labels
    by T5's tables.  Every refusal of a call that names the point it projects, ``point_id
    108: ...``, from :func:`proj_len`, the mortality reader and the refusals of the rates,
    names that row's label, the References held alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    cases = [case for case in _refusal_cases()
             if (case[1] is None or set(case[1].index) <= set(EXTRACT_LABELS))
             and not case[5]]
    folder, files = _case_folder(tmp_path / "named", cases)
    named, by_row = [], 0
    for (case, table, _, _, calls, _), (want, _) in zip(
            cases, _modelx_outcomes(folder, cases, files), strict=True):
        labels = list((table if table is not None else _extract()).index)
        for (idx, cell, args), (did, text) in zip(calls, want, strict=True):
            if did != "raised" or not NAMED.search(text):
                continue
            named.append(case)
            ids = {int(n) for found in NAMED.findall(text)
                   for n in re.findall(r"-?\d+", found)}
            assert not ids & positions, (case, idx, text)
            head = re.match(r"\w+: point_id (-?\d+): ", text)
            if head:
                by_row += 1
                assert int(head.group(1)) == labels[idx], (case, idx, text)
    assert named and by_row == len(named), (len(named), by_row)


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each bound of NONFINITE_DOMAINS and Data's horizon
# at NaN and at either infinity, from HORIZONS, which modelx refuses by name on every point
# and a C long long cannot hold, so that each raises as it is set, before anything
# computes; and each bound at the value that is not whole that ORDER and NOT_ISSUED set it
# to, and the horizon at 12.5 and -0.5, which modelx refuses by name and the compiled
# model truncates toward 0 as it is set, 29.5 to 29 and -0.5 to 0.  The refusal test holds
# it to every value of an int Reference its cases leave out, and to no other.
_BOUNDS = ("issue_age_min", "issue_age_max", "term_age_max", "birth_month_max",
           "payer_age_min", "payer_age_max")
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in (*_BOUNDS, "Data.future_horizon_mth")
      for value in (math.nan, math.inf, -math.inf)],
    *[(ref, half, ("ok", int(half)))
      for ref, half in zip(_BOUNDS, (0.5, 29.5, 109.5, 5.5, 19.5, 47.5))],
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
    of :data:`MALFORMED` and of :data:`LAPSE_BASIS_CASES`, refused by a projection and by
    the ``Data`` reader that checks the table; every value of :data:`NONFINITE_DOMAINS` but
    the bounds', by the reports of a twin, the anchor at 납입완료 and the point issued later,
    and under a tolerance by each check of the point in force, the bounds not finite or
    not whole held by :data:`UNHELD` instead; every value of :data:`DOMAINS` refused, each
    written as a float or an int, by the frame; every case of :data:`UNREADABLE`, by a
    projection and by the ``Data`` cell that checks the table, so that a compiled ``Data``
    cell refuses each value its modelx cell refuses; every case of :data:`NOT_ISSUED`, by
    ``result_cf`` and ``proj_len``; every pair of :data:`ORDER` whose References the
    compiled model holds, by ``result_cf``, so that the compiled frame names the first of
    two faults as modelx does; each rate bound one float past its edge
    (:data:`RATE_BOUNDS`); a point past its frame; a mortality table short of the
    contract's ages, by the frame and by the reader, which would otherwise read the array
    held from its first age at a negative index, the last age read, or past its end; a
    label the vectors cannot hold, by ``Data.point_id`` (:data:`NOT_HELD`); each divisor
    of :data:`ZERO_DIVISORS`, raising Python's words where the C division would raise
    Cython's; and ``Data``'s ``future_horizon_mth`` below the future point, at 0 and below
    0 (:data:`HORIZONS`), by a projection and by the ``Data`` cell that reads it, a
    ``Data`` Reference set as a ``Projection`` one is.

    And each power of :data:`OVERFLOWS` past the largest float: compiled, the cell calls
    Python's own power where C's gives an infinity, so that it raises the platform's
    ``OverflowError`` as modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a code past each cell's cache, an age past each age
    cache and a sex past the mortality's, a policy month past the ``u`` cache, and every
    cell inside a cache that reads past another's, the counts at ``AFT_DECR`` and the
    roll-forward's residual in the ``t`` cache's last month, each raising ``IndexError``
    compiled, beside what modelx does.  And ``Projection``'s ``idx`` at the table's edges
    (:data:`IDX_EDGES`): one past the last row raises ``IndexError`` in both engines,
    compared by its type, the words being each engine's own, and ``-1`` is the last row in
    both, its every outcome the last row's and modelx's, which a build without bounds
    checks, or without Python's negative indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS` among them, and no other.

    modelx runs every case on one read of a folder that holds them all
    (:func:`_case_folder`, :func:`_modelx_outcomes`); the compiled model runs every case in
    one child, each on a fresh instance of the model that reads the case's own copies of
    the files by absolute path (:data:`REFUSALS_CHILD`), each path in a message written as
    the file's name, as modelx names it (:func:`_named`).
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    cases.append(("compiled only", None, {}, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, None, {}, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    folder, files = _case_folder(root, cases)
    shutil.copytree(build.package, root / build.package.name,
                    ignore=shutil.ignore_patterns("__pycache__", "*.c", "*.html"))
    wants = _modelx_outcomes(folder, cases, files)
    jobs = []
    for (_, _, _, refs, calls, data), named in zip(cases, files, strict=True):
        paths = {ref: str((root / name).resolve()) for ref, name in named.items()}
        jobs.append((paths, refs, calls, data))
    job, result = tmp_path / "cases.pickle", tmp_path / "results.pickle"
    job.write_bytes(pickle.dumps(jobs))
    child = tmp_path / "refusals_child.py"
    child.write_text(REFUSALS_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(root),
                           build.package.name, str(job), str(result)],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=3000,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stderr[-4000:]
    got = pickle.loads(result.read_bytes())
    found, refused, edges = [], 0, {}
    only = iter(COMPILED_ONLY)
    for (case, *_, calls, data), (paths, *_), (want, want_data), (have, have_data) in zip(
            cases, jobs, wants, got, strict=True):
        have = [_named(did, paths) for did in have]
        have_data = [_named(did, paths) for did in have_data]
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
                           *({ref: value} for _, ref, value, _, _ in DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *(_order_inputs([a, b], 1)[2] for a, b in ORDER_PAIRS),
                           *({"Data.future_horizon_mth": horizon}
                             for horizon, kind, _ in HORIZONS if kind is not None))
              for ref, value in refs.items() if not _held_compiled({ref: value})}
    assert unheld == {(ref, repr(value)) for ref, value, _ in UNHELD}, unheld
    done = subprocess.run([sys.executable, "-P", "-c", UNHELD_CHILD, str(root),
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
STACK_KIB = (128, 192, 256, 320, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300


def _every_head_rows():
    """The longest cover, and each chain head on a row of its own.

    The rows of :func:`_longest_rows`, the anchor made the 110세만기 30년납 태아 point born
    in its sixth month, both waivers, issued now and 120 months on, each copied once for
    each of :data:`CHAIN_HEADS` under a label of its own, so that each head runs cold on an
    ItemSpace of its own.  Returns ``(rows, heads)``, each head ``(label, cell, its timing
    or cause or None, where its chain starts, the row's proj_len(), its t_entry())``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for _, label, months, entry in frames:
        for cell, timing, back in CHAIN_HEADS:
            top += 1
            row = rows.loc[[label]].assign(policy_id=f"CH-HEAD-{top}")
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, back, months, entry))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_head_rows`: the longest cover, the anchor made the
    110세만기 30년납 태아 point born in its sixth month, both waivers on, issued now and 120
    months on.  Each chain head of :data:`CHAIN_HEADS`, cold in the last month of cover, on
    a row of its own, runs its chain one cell a month back to ``t_entry()``, 1,320 months
    deep, as many cells and at most :data:`CHAIN_OVERHEAD` more in modelx on a model just
    read (``TestTheColdChains``' cold-start test): the count's, ``net_cf``'s over it, each
    strand's, the four ledgers', the roll-forward's residual's and the cap's, which runs
    none.  Compiled each runs on the C stack, which the interpreter's recursion limit does
    not count.  1 MiB is the stack MSVC gives an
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
    need on the compiler at hand (292 KiB measured on gcc at M8, the ledgers' chains the
    deepest).  A size below the need kills its child on a stack overflow, by design.  Each
    bracketing child is waited for :data:`BRACKET_TIMEOUT` seconds and the two asserted
    runs :data:`ASSERTED_TIMEOUT`, so that an overflow that hangs, rather than ends its
    child, costs minutes, not the job's hour, and a bracketing size that timed out is
    recorded as such.
    """
    build = sec_build(SEC)
    rows, heads = _every_head_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows)
    model = mx.read_model(folder, name=_name("longest"))
    try:
        calls, want = {}, {}
        for label, cell, timing, back, months, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
            args = _chain_args(proj, cell, timing)
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            del proj
            _release(model, key)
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
    ``Projection``, the anchor's twin at ``idx`` 0, the anchor in utero at its third
    month, at ``idx`` 10, made before, and the anchor at its birth month, at ``idx`` 11,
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
    modelx's: point 11's description, the anchor in utero in its third month, its first
    twelve rows and counts; point 21's, the graded point at its ladder's first step; and
    the block's lines for each point, its first twelve rows and its first twelve
    projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.  The block runs on the full grid, as the
    runner's modelx block does (:func:`test_run_sec_prints_the_block`).
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("11",), ("21",), *((("--block",),) if SEC_FULL else ())):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "11", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
