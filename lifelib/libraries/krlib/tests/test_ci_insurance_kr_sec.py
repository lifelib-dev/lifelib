"""In-force tests for CI_KR_SEC: the splice, future business, counts, regeneration.

``CI_KR_SEC`` is ``CI_KR_S`` taught to run in force at a valuation date (KRLIB-SEC-PLAN.md,
milestone M5, after uklib's ``IP_UK_SEC`` for cohorts read over a companion and jplib's
``WholeLife_JP_SEC`` for a loan carried as a balance), and represented to compile at its C
step, M6, at stage ``"EC"``: an ``idx`` parameter, the position of a point in the table,
every column a ``Data`` vector, every table an array, every text decoded and every timing,
kind, cause and cohort flag an int code, the numbers the E step left.  It runs on two
clocks: ``t`` counts months from the
valuation date, the same month for every model point, and ``duration_mth(t)`` counts the
months the policy has been in force, ``duration_mth_init() + t``; the values keep
``CI_KR_S``'s policy month-end ``d``, and a post-CI cohort its label ``s``, the month-end
its acceleration was paid at, with a flag for the first-year 감액.  A model point may be a
policy already in force at the valuation date, in any month of its life, one issued at it,
or one to be issued after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens
with its pre-CI count, the share of it whose premium is waived and the 보험계약대출 balance, each
history, with the basis fixed at issue, the 예정이율 and the 보험계약대출이율, and with the post-CI
cohorts holding lives at the valuation instant in a companion, ``ci_cohort_sec.csv``, each
with its count and the nominal residual its claim fixed.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``CI_KR_S``, and ``test_model_conventions_kr.py`` asserts
that cell by cell on the twins of S's nine new-business points (T1), so every golden of
``test_ci_insurance_kr.py`` holds on this model with no number copied.  The conventions also
hold the SEC family's other rules: every frame opens at ``t = 0``, ``pols_if`` is the
``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new business, new business
enters once, and nothing happens before issue.  This module holds the rest of the plan's
tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  every report.  The months straddle the product's events (KRLIB-SEC-PLAN.md §6.3, *Splice
  months*): the 90-day 보장개시일 and the first 감액 cohort; the first anniversary, where the
  감액 ends and lapse year 2 and renewal commission begin; the surrender charge's end; the
  full cohorts' and the 감액 cohorts' crossings of the floor; 납입완료, where the premium, the
  waiver and the suppressed surrender value end; the CI cover's end at the 100세
  계약해당일; the value's passing of the cover and the post-CI mortality cap; each point's
  terminal year and its last month; and on the loan point its draw and the ends of the
  window in which the post-CI deaths are paid cohort by cohort under the loan.  Seventeen
  variants of S's points, in a copy of S's table, add a loan on every point and at an early
  year, the 감액 alone in the first year with a loan after 납입완료, the 전기납 point from 15,
  the premiums paid binding the benefit from month-end 61, the 110% floor with a 1% waiver
  on a 50% point, the post-CI mortality factor at 5, the mortality cap below the terminal
  age with the cohort bound nearly met, and a 납입기간 of one year on the log-linear curve,
  at its target rate.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month or label, none on the books reads a month before them, and none reads
  beyond ``t + 1``; on the committed points no recursion runs backward over the frame; the
  policy clock is a closed form; each chain, called cold, runs one cell a month back to its
  base, and each pricing recursion one cell a policy year, at the longest cover; and no
  cell a chain recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, accelerations,
  deaths and lapses, the pre-CI and the post-CI states each, ``result_pols`` is S's report
  with the new business beside it, multiplying ``policy_count`` and the cohorts' counts by
  2.5 multiplies every flow and every counted cell by 2.5 and moves no per-policy value,
  and the count checks, whose tolerances scale with the lives on the books, close on a
  trillion policies, and on cohorts carried at a pre-CI count of 0.
* T5, validation: each malformed row of the table or of the companion is refused as it is
  read, naming its point or its line, a payment term, an acceleration rate or a floor off
  the contract's menus among them; each assumption table, malformed or holding a value
  that is not a number in its range, is refused before a value of it is read, naming its
  lines, and a read beyond a table is refused naming the point; the future horizon is a
  Reference that bounds future business; a point past its cover, one the contract does not
  issue, one whose 납입기간, CI cover or loan does not end before cover does, one carrying
  a loan balance from a draw that lent nothing, one whose companion is not its cohorts or
  carries a cohort ``CI_KR_S`` forms none at, one whose post-CI lives would all die in a
  month inside CI cover and one under a Reference outside its domain are refused by the
  frame, in the order its docstring lists them, at each boundary of the list; each
  threshold of the rules, of the tables' ranges and of the frame's bounds is held at its
  edge and one float past it; each Reference that some point would read as another is
  refused on every point; the edges of the interface and of each bound are accepted; and
  so is every state ``CI_KR_S`` reaches.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and ``ci_cohort_sec.csv``
  are what the generator makes of ``CI_KR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; the 보험계약대출 balance, the cohorts' nominals and the waived
  share read rather than recomputed, a rate changed at the valuation date reaching back
  over no month of them, and the basis fixed at issue read from the point
  (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.3, *Decided* 4); the cohort defect refused;
  an event in the valuation month made at the valuation date, the loan's draw and
  납입완료 among them; the running totals of the decrement sum; expense inflation on the
  valuation clock; acquisition and the initial commission on new business, renewal
  commission and the premium's end on the policy clock; the caps on mortality, incidence
  and lapse, and a NaN that reaches a bound or a floor; the values outside cover; the
  block; an in-force extract; the runner; the docstrings; the shared input tables; and
  what the default grid reaches.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen near the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* The representation, in modelx, in seconds but for the twins' sums: the claims' total, its
  five kinds left to right in S's order, S's to the last bit, and its order shown on a
  committed row; the three sums S takes with ``sum`` over many terms, the payable post-CI
  residual's, the post-CI deaths' under the loan and the decrement sum's total, each
  ``sum``'s loop written out, S's to the last bit on the anchor's and the loan point's
  twins by default and on every twin with the full grid, each loop's order, block by block,
  shown on rows of the test's making, and each at an infinite total; the totals the model
  forms of its own, the carried cohorts' and the causes', in S's order; every decode on
  every value; the padding and each reader refusing outside its array at both ends; the age
  arrays held from their tables' first ages; each vector's dtype, shape and source and each
  code as the docstrings state them; Python numbers from every cell; the spec's sizes and
  the sample's limit as their comments derive them; the runner's rebuild; what the vectors
  cannot hold and the codes no cell takes; and the one power past the largest float.
* The compiled model (the C step), each test marked ``cython``: C4 on the splice grid's
  core, at the contract's extremes, where the caps bind, on points counting no pre-CI
  policy, at an infinite total, where a sum's order shows and on keys written as floats;
  the age arrays held from the tables' first ages; every refusal modelx makes, made alike;
  the deepest cold calls on a 1 MiB stack; a Reference set late; and the runner.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.  A value keyed by the policy month-end ``d``, or the
policy month ``u``, is on the same clock in both models, and is compared at the same key,
from the month-end the point opens at, :func:`d_base`, on: the month-ends before it are
history the row does not carry (:func:`_arg_map`).  A cohort's label is S's month-end, and
S's sign, negative for a 감액 cohort, is the flag here (``kr_sec_support``'s
``twin_arg_map``, KRLIB-SEC-PLAN.md §6.3, *Decided* 7).  Two cells of S's are compared only
where the two models' label sets agree, the nominal bounds, which this model takes over the
cohorts carried and formed since and S over every label formed (*Decided* 2), and
``ci_surv``, the post-CI survival, which this model bases at the valuation date and S at
issue, is compared as S's ratio to its value at ``d`` (:func:`_compare`).

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
and variant at every month, about 450 cases, run by default on a core, chosen so that
between them they reach every opening-state column, every kind of valuation month, and
every branch and side of a ``min`` or a ``max`` that the reach test's predicates name,
which ``test_the_core_grid_reaches_every_branch`` asserts, the full grid reaching none of
them the core does not.  The other cases, and the rules test's scan of their rows, carry
the ``sec_full`` marker and are skipped, with the reason shown, unless ``KRLIB_SEC_FULL=1``
is set.  So do the other cases of T4's tests over the committed points and of the float
keys' test (``GRIDS``), as in jplib's WholeLife module: the default run takes the points
among which every counted cell is nonzero and each count check's scaling shows
(``CORE_POINTS``), or two where the test asks only how a table is read (``KEYED_POINTS``),
and the full grid the rest.  They are never dropped: one leg of the CI matrix sets it, and
``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_ci_insurance_kr_sec.py`` runs them alone.  Each splice
row is released once it has been read (``_release``), as ``run_sec.py --block`` releases
its points, S is swept without its O(T^2) decrement sum (``_sweep_s``), and the splice
holds one S point swept at a time (``_Splice``), since S's cohorts hold the square of each
frame.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.ci_insurance`` reads S under its default name, and reading a model under a name
in use renames the open one.  No test writes inside the library tree: every changed input
goes through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added
beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing, a kind, a cause or a flag is passed
through ``_code``, which gives the model's int Reference of its name, as at stage ``"EC"``,
and the string where a model has none, as at stage ``"E"``; every comparison with S passes
``kr_sec_support.codes`` and the spec's ``twin_arg_map``, which maps S's total, its causes
and its signed cohort labels onto this model's.

What uklib's CI module holds that this one does not, and why: the stand-alone cover and the
annual renewal, which this contract writes nowhere (``CI_KR_S``'s notes).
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
from kr_sec_support import _CI_CODED, _ci_c4_also, _float_texts

SEC, TWIN = "CI_KR_SEC", "CI_KR_S"
TABLE, COHORTS = "model_point_table_sec.csv", "ci_cohort_sec.csv"
MORT, INCIDENCE, LAPSE = "mort_table.csv", "ci_incidence_table.csv", "lapse_table.csv"
SPEC = SEC_SPECS[SEC]

# S's nine new-business points: the anchor cell, male 40, CI cover to 100 and death cover to
# the terminal age, paid over 20 years, 100,000,000 won, 80% accelerated, the 저해지 form at
# 50%, the first-year 감액 on breast cancer alone, the 105% floor, the log-linear lapse
# curve, the waiver at 0.03% (1); the same cell female (2); male 40, 50% accelerated, 표준형,
# on the lapse table (3); female 35, the 무해지 form, 50,000,000 won, every first-year claim
# a 감액 (4); male 15, the smallest cover, 10,000,000 won, paid over 30 years, the longest
# cover (5); female 60, the largest cover, 200,000,000 won, paid over 10 years, 표준형, on
# the lapse table (6); male 45, 150,000,000 won, with the 보험계약대출 at half the room
# drawn at year 12 (7); male 50, 50% accelerated, on the lapse table (8); and female 30,
# the 110% floor, the waiver at 0.05%, best-estimate factors of 0.85 and 0.75 and a post-CI
# mortality factor of 2 (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# T2's months (KRLIB-SEC-PLAN.md §6.3, *Splice months*): 1 to 4, the 90-day 보장개시일,
# no cancer or 장기요양 cover in months 0 and 1, 4.1% of month 2, and the first 감액
# cohort, of month 2's claims; 6; 11 to 13, the first anniversary, the last 감액 cohort,
# renewal commission from 12, lapse year 2; 77 to 79, the full cohorts' crossing of the
# floor on the anchor, 83 to 85, the 해약공제's run-off ending at 84, and 209 to 212, the
# 감액 cohorts' crossing; 729 to 733, the month-end at which the value first passes the
# cover on the anchor, 730, and the post-CI cap's first month, 732, at attained age 101.
# Then each point's own: 12m - 1 to 12m + 1, 납입완료, where the premium, the waiver and the
# suppression of the surrender value end and the lapse goes ultimate; n - 1 to n + 1, the
# CI cover's end at the 100세 계약해당일; T - 13 to T - 11, the year before the terminal age
# and its first month, and T - 1, the last covered month; and on the loan point the draw,
# 143 to 145, and the ends of the window in which the post-CI deaths are paid cohort by
# cohort under the loan, 424 to 426 and 682 to 684.  A month at or past a point's cover is
# left out.  T3's: issued one month on, which puts the policy anniversaries a month off the
# valuation years, and twelve, which puts them back on; and later, more than a year after
# the valuation date and at the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record — M14*,
# *Splice grid*).
SPLICE_MTHS = (1, 2, 3, 4, 6, 11, 12, 13, 77, 78, 79, 83, 84, 85, 209, 210, 211, 212, 729,
               730, 731, 732, 733)
END_MTHS = (13, 12, 11, 1)
POINT_MTHS = {7: (143, 144, 145, 424, 425, 426, 682, 683, 684)}
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((7, 13), (13, 13), (12, 120))

# Seventeen more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (§6.3, *Splice months*, its variants):
#
# 10, S point 1 with the loan at half the room drawn at year 3, early in the frame;
# 11, S point 2 with every first-year claim a 감액 and the loan at 30% drawn at year 21,
#   after 납입완료, off the full value;
# 12, S point 5, from 15, 전기납, so that the suppression's only exit is a CI claim and the
#   premium and the waiver run for life, with the loan at year 10;
# 13, S point 6 at the smallest cover, 10,000,000 won, its premium at 2,000,000 won a year,
#   so that the premiums paid bind the benefit from month-end 61 and every label carries a
#   nominal of its own, with the loan at year 2;
# 14, S point 8, 50% accelerated, at the 110% floor with a 1% waiver;
# 15, S point 9 at a post-CI mortality factor of 5, every first-year claim a 감액;
# 16, S point 1 at a mortality factor of 1.2, which takes the annual rate past 1 at
#   attained age 109, the cap binding a year before the terminal age, and the cohort bound
#   to 0.9954 at 99, the last age inside CI cover;
# 17 to 25, S points 1 to 9 with the loan at half the room drawn at year 5;
# 26, S point 1 issued at 54 on a 세납 term to 55, a 납입기간 of a year, so that the
#   log-linear curve runs at its target rate, CI_KR_S's branch for a term of a year or less
#   (M5's review, finding 9).
#
# S's variant of mortality and incidence factors of 3, which meets S's cohort defect, is
# refused here, and a test of its own (TestBesideS).  Each variant is (the S point it
# changes, the columns it changes); the policy_id keeps the generated ids apart.
VARIANTS = {
    10: (1, {"policy_id": "CI-KR-9010", "pol_loan_util": 0.5, "pol_loan_year": 3}),
    11: (2, {"policy_id": "CI-KR-9011", "first_year_scope": "all", "pol_loan_util": 0.3,
             "pol_loan_year": 21}),
    12: (5, {"policy_id": "CI-KR-9012", "prem_term": 0, "pol_loan_util": 0.5,
             "pol_loan_year": 10}),
    13: (6, {"policy_id": "CI-KR-9013", "sum_assured": 10000000,
             "premium_annual": 2000000, "pol_loan_util": 0.5, "pol_loan_year": 2}),
    14: (8, {"policy_id": "CI-KR-9014", "resid_floor_mult": 1.1, "waiver_rate": 0.01}),
    15: (9, {"policy_id": "CI-KR-9015", "mort_ci_factor": 5.0, "first_year_scope": "all"}),
    16: (1, {"policy_id": "CI-KR-9016", "mort_adj": 1.2}),
    **{16 + p: (p, {"policy_id": f"CI-KR-90{16 + p}", "pol_loan_util": 0.5,
                    "pol_loan_year": 5}) for p in S_POINTS},
    26: (1, {"policy_id": "CI-KR-9026", "issue_age": 54, "prem_term": 1}),
}
VARIANT_MTHS = {10: (1, 2, 35, 36, 37, 239, 240, 241, 719, 720, 851),
                11: (1, 2, 3, 12, 13, 239, 240, 251, 252, 253, 720, 851),
                12: (1, 12, 119, 120, 121, 1019, 1020, 1021, 1151),
                13: (1, 23, 24, 25, 60, 61, 62, 119, 120, 121, 479, 480, 481, 611),
                14: (1, 12, 13, 84, 239, 240, 241, 599, 600, 601, 731),
                15: (1, 2, 3, 12, 13, 239, 240, 241, 839, 840, 841, 971),
                16: (719, 720, 721, 827, 828, 829, 840, 851),
                **{16 + p: (59, 60, 61, 300) for p in S_POINTS},
                26: (1, 11, 12, 13)}

# The shipped mortality table's terminal age, where its rate is 1, for both sexes, and the
# CI cover's end, ci_cover_end_age, the 100세 계약해당일.
OMEGA = 110
CI_END_AGE = 100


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
    """The months of cover from issue of an S row: CI_KR_S's proj_len(), on its columns,
    the shipped table's terminal age being :data:`OMEGA` for both sexes."""
    return 12 * (OMEGA - int(row["issue_age"]) + 1)


def _events(row):
    """The S months of an S row's own events, each with the months either side: 납입완료,
    where the row has a premium term, and the CI cover's end."""
    events = [12 * (CI_END_AGE - int(row["issue_age"]))]
    if int(row["prem_term"]) > 0:
        events.append(12 * int(row["prem_term"]))
    return {m for e in events for m in (e - 1, e, e + 1)}


S_TABLE = _s_table_with_variants()
COVER = {p: _cover(row) for p, row in S_TABLE.iterrows()}

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own, then each variant at its months.  T3's cases, as (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *(COVER[p] - e for e in END_MTHS),
                                  *_events(S_TABLE.loc[p]), *POINT_MTHS.get(p, ())})
                 if 0 < d < COVER[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 2): "inside the 90-day wait: no cancer cover yet, no cohort carried",
    ("derived", 1, 6): "past the wait, inside the first year: the 감액 cohorts forming",
    ("derived", 1, 13): "the 감액 over: every 감액 cohort carried, the full ones beside",
    ("derived", 1, 240): "납입완료 at t = 0: the premium, the waiver and the cliff end",
    ("derived", 1, 720): "the CI cover's end at t = 0",
    ("derived", 1, 851): "the last covered month: every life dies in it",
    ("derived", 11, 252): "a loan drawn after 납입완료, every first-year claim a 감액",
    ("derived", 12, 1020): "전기납 from 15 at its CI cover's end, the loan carried",
    ("derived", 13, 61): "the premiums paid binding the benefit, a loan carried",
    ("derived", 14, 84): ("50% and 110% with a 1% waiver, on the lapse table, the 해약공제 "
                          "run off"),
    ("derived", 15, 13): "the post-CI factor at 5, every 감액 cohort carried",
    ("derived", 16, 828): "the mortality cap binding below the terminal age",
    ("derived", 20, 60): "a 무해지 draw of nothing, inside its 납입기간",
    ("derived", 22, 60): "the loan drawn at t = 0 at the largest cover, 10년납 표준형",
    ("derived", 25, 60): ("the 110% floor drawn at year 5: the post-CI deaths cohort by "
                          "cohort, a carried 감액 and a formed full nominal above the floor"),
    ("derived", 26, 1): "a 납입기간 of a year: the log-linear curve at its target rate",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (13, 13): "the premiums paid binding, a loan, a year and a month on",
    (12, 120): "the longest cover, 전기납, issued at the horizon",
    (15, 1): "the post-CI factor at 5, every first-year claim a 감액",
    (25, 1): "the 110% floor's loan issued a month on: a formed 감액 nominal above the floor",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), as jplib's WholeLife
# module's do, to keep the default run short, which S's cohorts, the square of each frame,
# keep past KR6's five minutes all the same (KRLIB-SEC-PLAN.md §6.3, *Record — M5*, says
# what a cut would cost): the loan carried in, past its draw, with the post-CI deaths paid
# cohort by cohort under it; the anchor at 240, its waived share and its cohorts carried to
# 납입완료; the 무해지 point at 98, every first-year claim a 감액; and the loan point issued
# 13 months on; each by what it is, among which every counted cell is nonzero and each count
# check's residual passes its unscaled tolerance at a trillion policies (CORE_POINTS, below
# the helpers).
CORE_ROWS = (("derived", 7, 425), ("derived", 1, 240), ("derived", 4, 98),
             ("future", 7, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The S points the every-state test restates by default, each at the edges of its windows:
# the anchor, the 무해지 point whose first-year claims are all 감액, and the loan point.  The
# full grid restates every S point and variant, at more months each.
EVERY_STATE_POINTS = (1, 4, 7)

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input CI reads on the valuation clock (D7): S inflates from
# issue and SEC from the valuation date, so at the shipped 1% the expenses of a point opened
# at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.  The clock itself
# is then asserted on its own, at the shipped rate.  There is no scenario table and no
# mortality improvement, so no input table moves with d.  Every module of CI_KR_S is a
# column of the model point table, which the variants switch on, and no Reference ships one
# off.  The identity does not depend on the values, only on both models having the same
# ones.
SPLICED_REFS = {"inflation_rate": 0.0}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole and S's
# four cells keyed by a signed label or a cohort list (SPEC.exempt).  proj_len counts from
# the valuation date on SEC and from issue on S, so it differs by d, or by -k, by design;
# frame_mismatches asserts what it must get right, that both frames end at the same
# instant.  ci_surv, the post-CI survival the cohorts are scaled by, is based at the
# valuation date on SEC and at issue on S: it is compared as S's ratio to its value at d
# (_compare).  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "ci_surv"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The nominal bounds, which this model takes over the cohorts carried and formed since and
# S over every label it formed, a full label with no entrants among them (KRLIB-SEC-PLAN.md
# §6.3, *Decided* 2): compared only on the rows whose companion carries every label S
# formed by d (_same_labels).
BOUNDS = frozenset({"resid_nom_min_pp", "resid_nom_max_pp"})

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds each at an absolute floor of its own, and every other
# cell at none (_compare, and T4's scaling of the count).  Each residual's check holds it to
# a tolerance, by what the tolerance scales with (RESIDUAL_SCALES): the three counts',
# roll_fwd_tol, 1e-10, times the lives on the books, max(pols_on_books(), 1); the four per
# policy in won, val_tol, 1e-8, times the cover, max(sum_assured(), 1); and the two in won
# on the lives, the post-CI death benefit's floor and the cash flow statement, val_tol times
# the cover times the lives.  The floor is FLOOR_SHARE of that, a tenth, so that a residual
# parting from S's by less than its check's bool can see is still compared, and the floor
# compares what the check would not (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*,
# as extended at the review of M9, for every residual a check holds).  The splice's floor
# test holds each floor at least ten times above the largest parting the grid it runs
# measures.  On the full grid, 448 rows, the largest parting of each, at the row where it is
# the largest share of its tolerance, every count on the grid one policy or less, so that
# each count's tolerance is roll_fwd_tol itself, as the floors test prints them:
#
#   residual                       tolerance    floor        largest parting
#   check_decrement_sum_resid      1e-10        1e-11        2.67e-15, variant 20 at 300
#   check_pols_roll_fwd_resid      1e-10        1e-11        2.2e-16, S point 6 at 2
#   check_ci_state_roll_fwd_resid  1e-10        1e-11        1.1e-16, S point 3 at 12
#   check_net_cf_resid             1e-8 of SA   1e-9 of SA   1.18e-11 won, 1.18e-18 of the
#                                                            cover, variant 13 at 120
#   the other five, check_resid_floor_resid among them: 1e-8 and 1e-9 of the cover, and 0,
#   S's to the bit.  No residual's tenth lies within ten times its parting, and no check's
#   tolerance scales with a month's own amounts (§4, as refined in d1ee7aa).
RESIDUAL_SCALES = {
    "check_pols_roll_fwd_resid": "lives", "check_ci_state_roll_fwd_resid": "lives",
    "check_decrement_sum_resid": "lives", "check_pol_val_roll_fwd_resid": "cover",
    "check_accel_complement_resid": "cover", "check_cv_carve_out_resid": "cover",
    "check_loan_roll_fwd_resid": "cover", "check_resid_floor_resid": "cover and lives",
    "check_net_cf_resid": "cover and lives"}
RESIDUALS = frozenset(RESIDUAL_SCALES)
FLOOR_SHARE = 0.1

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "mort_rate_ci", "mort_rate_ci_mth",
                   "ci_rate", "ci_rate_mth", "ci_reduced_share", "lapse_rate",
                   "lapse_rate_mth", "lapse_rate_ci", "lapse_rate_ci_mth", "waiver_rate",
                   "waiver_rate_mth")

# The cells that scale with the count: policy_count and the cohorts' counts.  Every other
# cell is a per-policy amount, a rate, a share, a survival, a clock or a flag, and must not
# move when the count does: the waived share among them, a share of the pre-CI count.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_if_pre", "pols_if_pay", "pols_waived", "pols_ci", "pols_ci_in", "pols_if_ci",
    "pols_if_ci_init", "pols_death", "pols_death_ci", "pols_lapse", "pols_lapse_ci",
    "pols_on_books", "pols_exit_cum", "pols_exit_run", "pols_exit_err",
    "resid_nom_total_pp", "resid_db_total_pp",
    "premiums", "claims", "claim_expenses", "expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_ci_state_roll_fwd_resid",
    "check_decrement_sum_resid", "check_resid_floor_resid", "check_net_cf_resid",
    "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the two
# states, the paying count, the month's accelerations, the deaths and lapses of each
# state, then S's rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_if_pre", "pols_if_ci", "pols_if_pay",
               "pols_ci", "pols_death", "pols_death_ci", "pols_lapse", "pols_lapse_ci",
               "mort_rate_mth", "ci_rate_mth", "lapse_rate_mth"]
RATES = RESULT_POLS[10:]

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order.  S's total, claims(t), its kind None, is claims(t, ALL) here, a code of its own
# since the C step (M6).
S_TIMINGS = ("BEF_DECR", "BEF_LAPSE", "AFT_DECR")
TIMINGS = ("BEF_NB", *S_TIMINGS)
KINDS = ("CI", "DEATH", "DEATH_CI", "LAPSE", "LAPSE_CI")

# The checks, each refused under a tolerance the frame refuses.
CHECK_CELLS = ("check_pols_roll_fwd", "check_ci_state_roll_fwd", "check_decrement_sum",
               "check_pol_val_roll_fwd", "check_accel_complement", "check_resid_floor",
               "check_cv_carve_out", "check_loan_roll_fwd", "check_net_cf")

# What each cell of t holds outside cover, before issue and from the month cover has ended,
# as its docstring says: no flow, no rate read at an age or a policy year the policy does
# not have, no waiver.  The type is part of the value.  A count is a float in every branch
# and a flag a bool, because the C step types a cell by the values it returns
# (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing but BEF_NB
# and BEF_DECR, pols_ci_in with each flag, and claims at each kind and at ALL, its total,
# all 0.0.  The counts BEF_NB and BEF_DECR, pols_if and the two states are 0 before issue;
# at t = proj_len() every one of them is 0.0, every life having died in the frame's last
# month, as CI_KR_S's pols_if(proj_len()) is (the guard test asserts each side).
OUTSIDE_COVER = {
    "is_active": False, "mort_rate": 0.0, "mort_rate_mth": 0.0, "mort_rate_ci": 0.0,
    "mort_rate_ci_mth": 0.0, "ci_rate": 0.0, "ci_rate_mth": 0.0, "ci_reduced_share": 0.0,
    "lapse_rate": 0.0, "lapse_rate_mth": 0.0, "lapse_rate_ci": 0.0,
    "lapse_rate_ci_mth": 0.0, "waiver_rate": 0.0, "waiver_rate_mth": 0.0, "pols_ci": 0.0,
    "pols_death": 0.0, "pols_death_ci": 0.0, "pols_lapse": 0.0, "pols_lapse_ci": 0.0,
    "pols_if_pay": 0.0, "premiums": 0.0, "claim_expenses": 0.0, "expenses": 0.0,
    "commissions": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract, each keyed by a policy year or an attained age the policy does not have there.
# The rates guard themselves, and are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state, in the table's order, the basis fixed at issue, the companion's
# columns, and the cells running in force adds to CI_KR_S's, each of which the symbol map
# must name: the clocks, the state's and the companion's accessors, the basis's cells, which
# replace two References of S's, the lives on the books, and the running totals of the
# decrement sum.
STATE = ("waived_frac_init", "loan_pp_init")
BASIS = ("prem_int_rate", "i_loan")
COHORT_COLUMNS = ("point_id", "s", "reduced", "pols_if_ci_init", "resid_nominal_pp_init")
# And the cells compiling adds, from the C step: the label, point_id, by position (R4); the
# three decodes of a text column, sex_code, is_scope_all and is_log_linear (R6); a carried
# cohort's label and flag, ci_cohort_s_init and ci_cohort_reduced_init, read from the
# companion's arrays; and the decrement sum's running sum and carried error, pols_exit_run
# and pols_exit_err, which carry sum()'s loop a month at a time (R12).
C_CELLS = ("point_id", "sex_code", "is_scope_all", "is_log_linear", "ci_cohort_s_init",
           "ci_cohort_reduced_init", "pols_exit_run", "pols_exit_err")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "end_mth", "d_base", "pols_new_biz", *STATE, *BASIS, "ci_cohorts_held",
             "ci_cohorts_reduced_held", "pols_if_ci_init", "resid_nominal_pp_init",
             "pols_on_books", "pols_exit_cum", "ci_reduced_share_at", *C_CELLS)

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about a dozen cells deep, and the pricing, a recursion by policy year from
# the month it is asked at to the end of cover, 96 years on the point issued at 15, about
# a hundred, and passes under this limit, as jplib's FX whole life's does at 140.  A
# backward recursion over the frame, through t + 1, opens a chain as long as the frame,
# and every committed frame longer than a month is 612 months or more.
CALL_DEPTH = 140

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The rules test
# admits no other.
LOOK_AHEAD = frozenset()

# The cells keyed by the policy month or month-end that a row reads before the month-end it
# carries, d_base(), by design: the pricing basis's closed forms, the net premium fixed at
# issue reading its EPVs from policy month 0 a year at a time, and the decrements and the
# waiting period's share they are made of.  Every other cell keyed by the policy month, or
# by a cohort's label, is read from d_base() on alone: the account, the surrender charge
# and values, the benefit, the premiums paid, the nominals, the loan, a ledger kept by the
# month-end whose history before d_base() the row does not hold, and each check's residual,
# so that no check is cached before the first period the frame prices (KRLIB-SEC-PLAN.md
# §4, *Settled by Medical's E step*, as M9's review sharpened it, in the form a month-keyed
# ledger takes, after M3's review, finding 10).  The rules test holds it, and that no such
# cell is read past the frame's last month-end, end_mth().  And on the lapse table's points
# the table at 납입완료's policy month, 12 m, alone: the ultimate rate the post-CI surrender
# reads, lapse_rate_ult(), a fixed month of the contract's (READ_AT_PREMIUM_END).
READ_BEFORE_BASE = frozenset({
    "annuity_due", "epv_ben", "epv_resid", "mort_rate_base", "mort_rate_base_mth",
    "mort_rate_ci_base", "mort_rate_ci_base_mth", "ci_rate_base", "ci_rate_mth_base",
    "ci_wait_factor_mth", "ci_wait_share", "ci_reduced_share_at"})
READ_AT_PREMIUM_END = frozenset({"lapse_rate_base"})
# And on a loan point valued past its draw, the value at the draw's month-end, 12
# pol_loan_year(), which proj_len() reads to hold a balance carried from a draw that lent
# nothing (M5's review, finding 1): a closed form of the contract's terms, as the pricing's.
READ_AT_DRAW = frozenset({"cv_pp", "cv_mult", "cv_std_pp", "pol_val_pp", "surr_chg_pp"})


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


def _committed_cohorts():
    """The committed companion as the file holds it, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / COHORTS)


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the anchor at 240, male, on the log-linear basis, and the 무해지
# point at 98, female, every first-year claim a 감액.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[1], CORE_POINTS[2]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, cohorts=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose companion is
    ``cohorts`` (the committed one where ``None``), other inputs changed by ``edits``, as
    :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if cohorts is not None:
        edits[COHORTS] = cohorts
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, cohort_edit=None, edits=None):
    """CI_KR_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
    companion is ``cohort_edit(_committed_cohorts())``."""
    cohorts = None if cohort_edit is None else cohort_edit(_committed_cohorts())
    folder = _sec_inputs(tmp_path, edit(_committed()), cohorts, edits)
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

    :func:`kr_sec_support.sweep` calls every check, and ``CI_KR_S``'s
    ``check_decrement_sum`` re-adds the whole history at every month, which modelx holds in
    memory as the square of the frame's months: so on S its residual is evaluated at five
    months alone, the first two, the first anniversary, the middle of the frame and its
    last, and the check is left to the conventions' sweep, which runs it on every point.
    Every other report and check is evaluated, and then what no report reaches, so that the
    splice and the future comparison see it too: the count at each timing over the frame,
    the incidence before its factor, ``ci_rate``, and four reporting cells no formula
    reads, the waiting period's share of the first year, the annual net premium, the
    post-CI loan room at every month-end and ``disc_factor``.  The timings are passed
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
        proj.ci_rate(t)
    last = proj.end_mth() if sec else end
    for d in range(proj.d_base() if sec else 0, last + 1):
        proj.loan_avail_ci_pp(d)
    proj.ci_wait_factor()
    proj.prem_net_level_pp()
    proj.disc_factor()


def _arg_map(sec_proj):
    """The arguments of an S call on ``sec_proj``'s row, or ``None`` to skip the key.

    The spec's ``twin_arg_map``, which maps S's signed cohort label to this model's label
    and flag and skips S's calls of ``pols_ci_in`` at a label no month forms, then: a key
    whose policy month-end ``d`` or policy month ``u`` falls before the month-end the row
    opens at, :func:`d_base`, is skipped, the month-ends before it being history the row
    does not carry, which it refuses to compute (``loan_pp`` raises there).  Every other key
    is compared at S's arguments: ``d``, ``u`` and a label are on the same clock in both
    models, only ``t`` moving.  On a twin or a future row ``d_base`` is 0, and nothing is
    skipped.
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

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing, kind and
    cause names to the int codes the C step gave them (``{}`` at stage ``"E"``), and the
    row's argument map, :func:`_arg_map`.  Every comparison of a row with S goes through
    here, so each took the C step's codes and map when they came (USLIB-SEC-PLAN.md §7.1,
    *Record -- M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_arg_map(sec_proj), **kwargs)


def _tolerance(proj, name):
    """The tolerance the check of residual ``name`` holds it to on ``proj``, as the check
    scales it (:data:`RESIDUAL_SCALES`)."""
    scale = RESIDUAL_SCALES[name]
    if scale == "lives":
        return proj.roll_fwd_tol * max(proj.pols_on_books(), 1.0)
    tol = proj.val_tol * max(proj.sum_assured(), 1.0)
    if scale == "cover and lives":
        tol = tol * max(proj.pols_on_books(), 1.0)
    return tol


def _residual_floor(proj, name):
    """The floor a comparison holds residual ``name`` to on ``proj``: :data:`FLOOR_SHARE`
    of its check's tolerance (:func:`_tolerance`)."""
    return FLOOR_SHARE * _tolerance(proj, name)


def _s_labels(s_proj, month):
    """The labels S has formed by its month-end ``month``, as this model writes them,
    ``(s, reduced)``: every full label to ``month``, and a 감액 label in the first year
    where its month's 감액 share is above 0, the labels S's nominal bounds run over."""
    full = {(s, 0) for s in range(1, month + 1)}
    return full | {(s, 1) for s in range(1, min(month, 12) + 1)
                   if s_proj.ci_reduced_share(s - 1) > 0.0}


def _same_labels(s_proj, sec_proj, month):
    """Whether the row carries every label S formed by ``month``: then its nominal bounds
    run over S's labels, and are compared (:data:`BOUNDS`)."""
    cohorts, point = sec_proj.data.ci_cohorts(), sec_proj.point_id()
    held = {(int(cohorts.at[(point, j), "s"]), int(cohorts.at[(point, j), "reduced"]))
            for j in range(1, sec_proj.ci_cohorts_held() + 1)}
    return held == _s_labels(s_proj, month)


def _survival_faults(s_proj, sec_proj, month):
    """Where the row's post-CI survival parts from S's from S month ``month`` on, as S's
    ratio to its value at ``month``, to 1e-9 relative: the cohorts are scaled by
    ``ci_surv(t) / ci_surv(u + 1)``, a ratio the two bases leave the same.  Skipped once
    S's survival at ``month`` is 0, every post-CI life having died."""
    base = s_proj.ci_surv(max(month, 0))
    if base <= 0.0:
        return []
    faults = []
    for t in range(sec_proj.t_entry(), sec_proj.proj_len()):
        want = s_proj.ci_surv(t + month) / base
        got = sec_proj.ci_surv(t)
        if abs(got - want) > 1e-9 * abs(want):
            faults.append(f"ci_surv({t}) = {got!r}, S's ratio {want!r}")
            if len(faults) >= 5:
                break
    return faults


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold),
    ``result_pols`` and ``result_val``, SEC row ``t`` against S row ``t + month``, frames
    ending together; then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every
    argument S cached inside its frame from ``month`` on, moved onto SEC's clock
    (:func:`_mismatches`), the nominal bounds only where the row carries S's labels
    (:func:`_same_labels`).  Both to 1e-9 relative with no absolute floor
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor of 1e-9 passes an error of 1% in
    any value below 1e-7, and the counts late in a frame fall below 1e-6.  Then the cells
    of :data:`RESIDUALS` alone, whose exact value is 0 and whose computed one moves by an
    ulp of what it closes when an opening state comes back from the CSV one ulp off, each
    at a tenth of its check's tolerance on the row (:func:`_residual_floor`).  Then the
    post-CI survival, as S's ratio to its value at
    ``month`` (:func:`_survival_faults`).  Returns the mismatch lines, empty when the row
    is S's.
    """
    if month > 0 and not _same_labels(s_proj, sec_proj, month):
        exempt = exempt | BOUNDS
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None),
                         ("result_val", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    floors = {}
    for name in sorted(RESIDUALS):
        floors.setdefault(_residual_floor(sec_proj, name), set()).add(name)
    for atol, names in sorted(floors.items()):
        found += _mismatches(s_proj, sec_proj, t_offset=month, atol=atol,
                             exempt=exempt | (set(s_proj.cells) - names))
    return found + _survival_faults(s_proj, sec_proj, month)


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, ``result_cf``, ``result_pols`` and ``result_val``, then
    cell by cell over every cell of S's but :data:`SPLICE_EXEMPT`.  The shipped 1% expense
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
# default run's among them; ordered by S point, a point's restated rows by month and then
# its future ones, so that the splice builds each point's models once (_Splice).
GRID = tuple(sorted((*SPLICES, *(("future", p, -k) for p, k in FUTURES)),
                    key=lambda case: (case[1], case[0] == "future", abs(case[2]))))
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

    Each fixture that sweeps a model it keeps calls this once its sweep is done, so that the
    collections after it no longer scan the objects a swept model holds.  The collection
    first means no garbage is frozen with them.  The splice's models, built and closed point
    by point, are not frozen (:class:`_Splice`).  :func:`_collector` undoes the freezes as
    the module ends; a fixture that closes its models before then releases their points
    first (:func:`_release_all`).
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
    """CI_KR_SEC read in place, as committed, and swept once, cold; what it met.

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
    """CI_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """CI_KR_S read in place, as committed, its points projected as the tests ask them.

    T6 regenerates the SEC inputs from it, and the in-force tests read S's months off it.
    ``CI_KR_S`` holds each cohort's count at every month-end, the square of its frame, so
    no point is swept ahead of a test: a test that compares a row with its S point sweeps
    the one it needs (:func:`_s_swept`), and the tests that project many release them.
    Scoped to :class:`TestBesideS`, which holds every test that reads it, so that S is
    closed as the class ends, its points released first (:func:`_release_all`).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    try:
        yield model
    finally:
        _release_all(model)
        model.close()


def _group(root, s_point):
    """The splice's two models for S point ``s_point``: ``(S, SEC)``.

    S is read from a copy of the product directory whose table is the point's row alone, of
    S's table with the variants appended (:data:`S_TABLE`), under its own ``point_id``, and
    swept (:func:`_sweep_s`).  SEC runs on the same assumption tables, and on a model point
    table and a companion of its own, built by the generator from the registered spec with
    its rows replaced by the point's cases this run selects, the core or the full grid
    (:func:`_selected`), out of this S model, so each row opens with the state of the very
    run it is compared with, beside the point's twin.  :data:`SPLICED_REFS` are set in
    both.  No input table moves with ``d``: CI's one valuation-clock input is the
    ``inflation_rate`` Reference.
    """
    s = mx.read_model(temp_inputs(root / "s", model_path(TWIN),
                                  model_points=S_TABLE.loc[[s_point]]),
                      name=_name("s_spliced"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        _sweep_s(projection(s, _key(s, s_point)))
        spec = dataclasses.replace(
            SPEC, derived_refs={},
            derived=tuple((p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)
                          if p == s_point),
            future=tuple((p, k) for p, k in _selected(FUTURES, CORE_FUTURES)
                         if p == s_point))
        table, companions = build_sec_table(spec, s)
        assert set(companions) == {COHORTS}
        sec = mx.read_model(_sec_inputs(root / "sec", table, companions[COHORTS]),
                            name=_name("sec_spliced"))
    except BaseException:
        _release_all(s)
        s.close()
        raise
    for ref, value in SPLICED_REFS.items():
        setattr(sec.Projection, ref, value)
    return s, sec


class _Splice:
    """The splice's models, built for one S point at a time (:func:`_group`).

    ``CI_KR_S`` holds each cohort's count at every month-end, the square of its frame, a
    swept point taking 200 to 700 MiB, so the splice holds one S point swept at a time,
    with its SEC rows: asked for another, it releases and closes the two it holds first
    (:func:`_release_all`), and collects them.  Its models are not frozen out of the
    collector (:func:`_freeze`), which would keep what they held once closed.  The cases
    are ordered by point, so each point is built once for T2 and once for T3.
    """

    def __init__(self, root):
        self.root, self.point, self.models_held = root, None, None
        self.built = itertools.count(1)

    def models(self, s_point):
        """``(S, SEC)`` for S point ``s_point``, built if they are not the ones held."""
        if self.point != s_point:
            self.close()
            self.models_held = _group(self.root / f"group{next(self.built)}", s_point)
            self.point = s_point
        return self.models_held

    def s_point(self, s_point):
        """The ItemSpace of S point ``s_point``, swept, in its group's S."""
        s = self.models(s_point)[0]
        return projection(s, _key(s, s_point))

    def close(self):
        """Release and close the models held, if any, and collect them."""
        if self.models_held is not None:
            for model in reversed(self.models_held):
                _release_all(model)
                model.close()
        self.point = self.models_held = None
        gc.collect()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """The splice's models, one S point at a time (:class:`_Splice`).

    Each S point is swept by the first case that compares a row of it, and released when a
    case asks for another; each SEC row is projected by the case that compares it and
    released once compared (:func:`_settle`).  Scoped to :class:`TestTheSplice`, which
    holds every test that reads it, so that the models it holds are closed as the class
    ends.
    """
    splice = _Splice(tmp_path_factory.mktemp("spliced"))
    try:
        yield splice
    finally:
        splice.close()


@pytest.fixture(scope="class")
def splice_records():
    """What each splice row was found to do once compared, by case (:func:`_settle`)."""
    return {}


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
    with a negative argument, a cohort's label among them; every precedent keyed by a month
    before ``t_entry()`` of a call keyed by a month at or after it; every precedent keyed by
    a month beyond ``t + 1`` of a call keyed by ``t``, but :data:`LOOK_AHEAD`'s, which is
    empty; every cached call of a cell keyed by the policy month, ``d`` or ``u``, or by a
    cohort's label, ``s``, past the frame's last month-end, ``end_mth()``, or before the
    month-end the row carries, ``d_base()``, but :data:`READ_BEFORE_BASE`'s, the lapse
    table at 납입완료's month (:data:`READ_AT_PREMIUM_END`) and the value at the loan's draw
    (:data:`READ_AT_DRAW`), and of
    ``result_val``'s first row at a month-end other than ``d_base() + 1``; every call the
    full sweep found raising; and every check that is not the bool True, which the light
    sweep of S leaves the decrement sum's to compare with nothing (:func:`_sweep_s`).  A
    precedent is a call's as modelx's dependency graph records it.
    """
    swept = sweep(proj)
    checks = [name for name, value in swept.items()
              if name.startswith("check_") and value is not True]
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    entry, first, last = proj.t_entry(), proj.d_base(), proj.end_mth()
    paid_up, drawn = proj.prem_period_mths(), 12 * proj.pol_loan_year()
    negative, early, ahead, months = [], [], [], []
    for name, cells in proj.cells.items():
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        d_pos = [i for i, prm in enumerate(cells.parameters) if prm in ("d", "u", "s")]
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if any(args[i] > last
                   or (args[i] < first and name not in READ_BEFORE_BASE
                       and not (name in READ_AT_PREMIUM_END and args[i] == paid_up)
                       and not (name in READ_AT_DRAW and args[i] == drawn))
                   for i in d_pos):
                months.append(f"{name}{args}")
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
    if proj.duration_mth_init() > 0:
        frame, d = proj.result_val(), first
        row = frame.iloc[0]
        if not (frame.index[0] == 0 and row["pol_val_pp"] == proj.pol_val_pp(d + 1)
                and row["cv_pp"] == proj.cv_pp(d + 1)
                and row["loan_pp"] == proj.loan_pp(d)):
            months.append(f"result_val's first row is not month-end {d + 1}")
    return {"negative": negative, "early": early, "ahead": ahead, "months": months,
            "raised": raised, "checks": checks}


def _in_payment(x, t):
    """Whether month ``t`` of row ``x`` is in cover and inside its 납입기간."""
    return x.is_active(t) and x.duration_mth(t) < x.prem_period_mths()


def _loan_on(x):
    return x.pol_loan_util() > 0.0 and x.pol_loan_year() > 0


def _floor_at(x, t):
    """The floor on the post-CI death benefit in month ``t``: ``c V(d + 1)``."""
    return x.resid_floor_mult() * x.pol_val_pp(x.duration_mth(t) + 1)


def _post_ci_loan(x, t):
    """``(loan, the least of the floor and the smallest nominal, the greatest of the floor
    and the largest)`` in month ``t``, the three ``claims(t, "DEATH_CI")`` reads."""
    floor = _floor_at(x, t)
    return (x.loan_pp(x.duration_mth(t)), min(x.resid_nom_min_pp(t), floor),
            max(x.resid_nom_max_pp(t), floor))


def _cohort_by_cohort(x, t):
    """Whether month ``t`` of row ``x`` pays a post-CI death cohort by cohort under the
    loan: the loan between the floor-widened bounds of the cohorts' nominals."""
    if not x.pols_death_ci(t) > 0.0:
        return False
    loan, low, high = _post_ci_loan(x, t)
    return low < loan < high


# The running greatest nominal of the cohorts row x forms from t_entry() on, by flag, which
# _branches reads for its row and clears: {(id(x), flag): [the greatest by month u]}.
_FORMED = {}


def _formed_above_floor(x, t, flag):
    """Whether a cohort of ``flag``, ``"FULL"`` or ``"REDUCED"``, formed since ``t_entry()``
    has a nominal above the floor of month ``t``, which ``max(resid_nominal_pp(...),
    floor)`` in the post-CI deaths' loop then takes: a 감액 cohort is formed in a month of
    the first policy year alone, as the loop reads it."""
    first = x.t_entry()
    if t <= first:
        return False
    runs = _FORMED.get((id(x), flag))
    if runs is None:
        code, best, runs = _code(x, flag), -math.inf, []
        for u in range(first, x.proj_len()):
            if flag == "FULL" or x.duration_mth(u) < 12:
                best = max(best, x.resid_nominal_pp(x.duration_mth(u) + 1, code))
            runs.append(best)
        _FORMED[id(x), flag] = runs
    return runs[t - 1 - first] > _floor_at(x, t)


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use,
# the cohorts of each kind, the first months and the first year past them, a loan drawn
# at t = 0 and a 무해지 draw of nothing, 납입완료 and the CI cover's end at t = 0, a point past
# that cover and one in its terminal year.  Later in the frame, the branches and the sides
# of a min or a max each predicate names: the waiting period's partial month, each kind of
# acceleration and the 감액 alone in year 1, the nominals above, below and about the floor,
# the post-CI deaths and lapses, the two mortality caps and the terminal year's spread,
# each lapse basis in payment, a one-year 납입기간's at the curve's target, and the ultimate
# past it, the waiver's entrants and its end, a loan drawn in the frame, the post-CI deaths
# paid cohort by cohort under it and that loop taking a carried 감액, a formed 감액 and a
# formed full cohort's nominal above the floor, a 무해지 surrender paying nothing, the
# surrender charge running and the value below it, the premiums paid and the floor binding
# the benefit, renewal commission, the CI cover ended and the frame's end at the terminal
# age.  The predicates are coarser than the model's branches: M6's review, instrumenting
# every branch and both sides of every min and max, found four the full grid reached and
# the core did not, which the four named after M6 now ask (finding 6).
AT_VALUATION = {
    "a pre-CI count carried": lambda x: (
        x.duration_mth_init() > 0 and x.policy_count() > 0.0),
    "a waived share carried": lambda x: x.waived_frac_init() > 0.0,
    "a loan carried": lambda x: x.loan_pp_init() > 0.0,
    "full cohorts carried": lambda x: x.ci_cohorts_held() > x.ci_cohorts_reduced_held(),
    "감액 cohorts carried": lambda x: x.ci_cohorts_reduced_held() > 0,
    "inside the 90-day wait": lambda x: 0 < x.duration_mth_init() < 3,
    "inside the first year, past the wait": lambda x: 3 <= x.duration_mth_init() < 12,
    "a loan drawn at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pol_loan_draw(x.duration_mth_init()) > 0.0),
    "a 무해지 draw of nothing at t = 0": lambda x: (
        _loan_on(x) and x.duration_mth_init() == 12 * x.pol_loan_year()
        and x.pol_loan_draw(x.duration_mth_init()) == 0.0),
    "납입완료 at t = 0": lambda x: (
        x.prem_term() > 0 and x.duration_mth_init() == x.prem_period_mths()),
    "the CI cover's end at t = 0": lambda x: x.duration_mth_init() == x.ci_cover_end(),
    "past the CI cover at t = 0": lambda x: x.duration_mth_init() > x.ci_cover_end(),
    "the terminal year at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.age(0) == x.omega_age()),
}
IN_FRAME = {
    "the 90-day wait's partial month": lambda x, t: (
        x.is_active(t) and 0.0 < x.ci_wait_factor_mth(x.duration_mth(t)) < 1.0),
    "a 감액 acceleration": lambda x, t: x.pols_ci_in(t, 1) > 0.0,
    "a full acceleration": lambda x, t: x.pols_ci_in(t, 0) > 0.0,
    "every first-year claim a 감액": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) < 12 and x.ci_reduced_share(t) == 1.0),
    "the nominals all at or above the floor": lambda x, t: (
        x.pols_if_ci(t) > 0.0 and _floor_at(x, t) <= x.resid_nom_min_pp(t)),
    "the nominals all at or below the floor": lambda x, t: (
        x.pols_if_ci(t) > 0.0 and _floor_at(x, t) >= x.resid_nom_max_pp(t)),
    "the floor among the nominals": lambda x, t: (
        x.pols_if_ci(t) > 0.0
        and x.resid_nom_min_pp(t) < _floor_at(x, t) < x.resid_nom_max_pp(t)),
    "a post-CI death": lambda x, t: x.pols_death_ci(t) > 0.0,
    "a post-CI lapse": lambda x, t: x.pols_lapse_ci(t) > 0.0,
    "the post-CI mortality cap": lambda x, t: (
        x.is_active(t) and x.age(t) < x.omega_age() and x.mort_rate_ci(t) == 1.0),
    "the mortality cap below the terminal age": lambda x, t: (
        x.is_active(t) and x.age(t) < x.omega_age() and x.mort_rate(t) == 1.0),
    "the terminal year's spread": lambda x, t: (
        x.is_active(t) and x.age(t) == x.omega_age()),
    "the log-linear lapse in payment": lambda x, t: (
        _in_payment(x, t) and x.lapse_basis() == "log_linear" and x.policy_year(t) > 1),
    # The curve's branch for a 납입기간 of a year or less, its target rate in the paying
    # year, which a policy year past the first never reaches (M6's review, finding 6).
    "a one-year 납입기간's lapse in payment, at the curve's target": lambda x, t: (
        _in_payment(x, t) and x.lapse_basis() == "log_linear" and x.prem_end() <= 1),
    "the lapse table in payment": lambda x, t: (
        _in_payment(x, t) and x.lapse_basis() == "table" and x.policy_year(t) > 1),
    "the ultimate lapse past 납입완료": lambda x, t: (
        x.is_active(t) and x.prem_term() > 0
        and x.duration_mth(t) >= x.prem_period_mths()),
    "a waiver entrant": lambda x, t: x.waiver_rate(t) > 0.0 and x.pols_if_pre(t) > 0.0,
    "the waiver ended past 납입완료": lambda x, t: (
        x.is_active(t) and x.model_point()["waiver_rate"] > 0.0
        and x.waiver_rate(t) == 0.0),
    "a loan drawn in the frame": lambda x, t: (
        t > 0 and x.is_active(t) and x.pol_loan_draw(x.duration_mth(t)) > 0.0),
    "a post-CI death under a loan below every amount": lambda x, t: (
        x.pols_death_ci(t) > 0.0
        and 0.0 < _post_ci_loan(x, t)[0] <= _post_ci_loan(x, t)[1]),
    "a post-CI death paid cohort by cohort under the loan": _cohort_by_cohort,
    # Inside that loop, each side of max(nominal, floor) a cohort's block takes the nominal
    # on (M6's review, finding 6): the core's loan rows hold every such cohort at the floor.
    "cohort by cohort, a carried 감액 cohort's nominal above the floor": lambda x, t: (
        _cohort_by_cohort(x, t)
        and any(x.resid_nominal_pp_init(j) > _floor_at(x, t)
                for j in range(1, x.ci_cohorts_reduced_held() + 1))),
    "cohort by cohort, a 감액 cohort formed since above the floor": lambda x, t: (
        _cohort_by_cohort(x, t) and _formed_above_floor(x, t, "REDUCED")),
    "cohort by cohort, a full cohort formed since above the floor": lambda x, t: (
        _cohort_by_cohort(x, t) and _formed_above_floor(x, t, "FULL")),
    "a 무해지 surrender paying nothing": lambda x, t: (
        x.cv_floor_ratio() == 0.0 and x.pols_lapse(t) > 0.0
        and x.claims(t, _code(x, "LAPSE")) == 0.0),
    "the surrender charge running": lambda x, t: (
        x.is_active(t) and x.surr_chg_pp(x.duration_mth(t) + 1) > 0.0),
    "the value below the surrender charge": lambda x, t: (
        x.is_active(t) and x.pol_val_pp(x.duration_mth(t) + 1)
        < x.surr_chg_pp(x.duration_mth(t) + 1)),
    "the premiums paid binding the benefit": lambda x, t: (
        x.is_active(t) and x.base_benefit_pp(x.duration_mth(t) + 1)
        == x.cum_prem_pp(x.duration_mth(t) + 1) > x.sum_assured()),
    "the floor binding the benefit": lambda x, t: (
        x.is_active(t) and x.base_benefit_pp(x.duration_mth(t) + 1)
        == _floor_at(x, t) > x.sum_assured()),
    "renewal commission": lambda x, t: (
        x.is_active(t) and x.policy_year(t) >= 2 and x.commissions(t) > 0.0),
    "the CI cover ended": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) >= x.ci_cover_end()),
    "the frame's end at the terminal age": lambda x, t: (
        t == x.proj_len() - 1 and x.age(t) == x.omega_age()),
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``."""
    _FORMED.clear()
    try:
        reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
        frame = range(x.t_entry(), x.proj_len())
        return reached | {what for what, holds in IN_FRAME.items()
                          if any(holds(x, t) for t in frame)}
    finally:
        _FORMED.clear()


# The residuals keyed by the policy clock, a policy month or month-end, which the two models
# key alike, and the arguments each check reads them at on a row: from d_base() on.
POLICY_CLOCK = {
    "check_pol_val_roll_fwd_resid": lambda x: range(x.d_base(), x.end_mth()),
    "check_cv_carve_out_resid": lambda x: range(x.d_base(), x.end_mth() + 1),
    "check_loan_roll_fwd_resid": lambda x: range(x.d_base(), x.end_mth() - 1)}


def _partings(s_proj, sec_proj, month):
    """``{residual: (parting, tolerance)}``: the largest absolute parting of each residual
    of :data:`RESIDUALS` between S point ``s_proj`` and SEC row ``sec_proj``, at every
    argument S cached that the row's check reads, moved onto SEC's clock but for those on
    the policy clock (:data:`POLICY_CLOCK`); and the tolerance the row's check holds the
    residual to (:func:`_tolerance`).  A NaN parting is kept as NaN."""
    found = {}
    frame = range(sec_proj.proj_len())
    for name in sorted(RESIDUALS):
        reach = POLICY_CLOCK[name](sec_proj) if name in POLICY_CLOCK else frame
        shift = 0 if name in POLICY_CLOCK else month
        parting = 0.0
        for (a,) in _cached_args(s_proj.cells[name]):
            if a - shift in reach:
                gap = abs(s_proj.cells[name](a) - sec_proj.cells[name](a - shift))
                if parting == parting and not gap <= parting:
                    parting = gap
        found[name] = (parting, _tolerance(sec_proj, name))
    return found


def _scan(proj):
    """What the rules test and the core grid's reach need of row ``proj``, scanned before
    anything else asks the row for a value: :func:`_rule_breaches`'s record, with the row's
    :func:`_branches`; a row that raises is recorded as raising, which the rules test
    reports; and what C4's also misses of the codes the row's cells take
    (:func:`_codes_lines`).  A comparison with S asks the row for values the model itself
    never reads, a cohort's label before the valuation date among them, so the scan comes
    first."""
    try:
        record = _rule_breaches(proj)
        record["branches"] = _branches(proj)
        record["codes"] = _codes_lines(proj)
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {**_scan_failed(), "failed": _raised(err)}
    return record


def _settle(records, case, model, key, s_proj=None, record=None):
    """Record what the rules, the floors and the core grid's reach need of a row, and
    release it.

    ``case`` is the row's (row_kind, S point, source_mth) and ``key`` its registry key in
    ``model``, the splice's SEC model, ``s_proj`` the S point it was compared with, and
    ``record`` the row's :func:`_scan`, taken before the comparison.  A T2 or T3 case
    calls this once it has compared the row, whatever the comparison found, so the row is
    released either way.  A row no case has scanned is scanned here, on its first
    projection.  The record gains the residuals' :func:`_partings` from S, read after the
    comparison; a row whose partings raise is recorded as raising.
    """
    try:
        proj = projection(model, key)
        if record is None:
            record = _scan(proj)
        record["partings"] = {}
        if s_proj is not None and record["failed"] is None:
            record["partings"] = _partings(s_proj, proj, case[2])
    except Exception as err:                    # recorded, and reported by the rules test
        record = {**(record or _scan_failed()), "partings": {}, "failed": _raised(err)}
    finally:
        _release(model, key)
    records[case] = record
    return record


def _scan_failed():
    """An empty record, for a row that raised before its scan."""
    return {"negative": [], "early": [], "ahead": [], "months": [], "raised": [],
            "checks": [], "branches": set(), "codes": [], "failed": None}


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    if case not in records:
        sec = spliced.models(case[1])[1]
        _settle(records, case, sec, _row_key(sec, *case), spliced.s_point(case[1]))
    return records[case]


# ---------------------------------------------------------------------------
# Helpers of the every-state test, which TestTheSplice holds


def _every_state_months(p):
    """The S months S point ``p``, an ItemSpace, is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which the waiting period and the
    first-year 감액 run and ``Data``'s rules for a policy not yet in force end; each tenth
    anniversary and the month before it; the months either side of each event of the
    point's own, between which ``Data``'s and ``proj_len()``'s rules turn: the loan's draw,
    after which a balance is carried, 납입완료, the waiver's end with it, the surrender
    charge's end and the CI cover's end; and the last 13 months of the frame, the terminal
    year and the month before it.  With ``KRLIB_SEC_FULL=1``, every month of the first
    three years and every anniversary with the months either side, where WholeLife's full
    grid takes every month: a row restated at ``d`` carries a cohort for each month-end
    it has paid a claim at, up to ``d`` of them, so every month of S's frames would make
    about nine million companion rows.  Each after the twin's month, 0, and before the end
    of cover.
    """
    end = p.proj_len()
    events = [p.prem_period_mths(), p.surr_chg_period_mths(), p.ci_cover_end()]
    if _loan_on(p):
        events.append(12 * p.pol_loan_year())
    step = 12 if SEC_FULL else 120
    months = {*range(1, 37 if SEC_FULL else 14), *range(end - 13, end),
              *(m for a in range(step, end, step) for m in (a - 1, a, a + 1)),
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
    ``(folder, table, cohorts)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=(), derived_refs={})
    table, companions = build_sec_table(spec, s)
    return _sec_inputs(root, table, companions[COHORTS]), table, companions[COHORTS]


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
            model.Data.ci_cohorts()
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
    carry the count, ``pols_ci_in`` with each flag, and ``claims`` at each kind of
    :data:`KINDS` and at ``ALL``, its total, in every month before issue and at ``t =
    proj_len()``, the first month after cover, which the count's look-ahead reads, against
    :data:`OUTSIDE_COVER`; the counts carried, ``pols_if``, ``"BEF_NB"`` and
    ``"BEF_DECR"``, the two states and the waived count, 0 before issue, and 0.0 at ``t =
    proj_len()``, every life having died; and in each such month an unknown kind of claim
    and an unknown timing of the count are refused, ``"invalid kind"`` and ``"invalid
    timing"``, a code no cell takes, :data:`NO_KIND` and :data:`NO_TIMING`, as inside
    cover, so that a guard moved before the kind's check would answer
    0.0 to a bad kind outside cover alone.  Then whether any of :data:`IN_COVER_ONLY` was
    evaluated at a month outside cover on the way, which only a fresh ItemSpace can say.  A
    cell that raises is reported as a fault too, so the scan goes on.
    """
    faults = []

    def refused(name, args, message):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # modelx's FormulaError, unwrapped to its line
            if _raised(err) != f"ValueError: {message}":
                faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return
        faults.append(f"{where}: {name}{args} = {got!r}, not refused")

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
        for name in ("pols_if", "pols_if_pre", "pols_if_ci", "pols_waived"):
            ask(name, (t,), 0.0)
        for timing in ("BEF_NB", "BEF_DECR"):
            ask("pols_if_at", (t, _code(p, timing)), 0.0)
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0)
                  for timing in TIMINGS if timing not in ("BEF_NB", "BEF_DECR")]
        calls += [("pols_ci_in", (t, _code(p, flag)), 0.0) for flag in ("FULL", "REDUCED")]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in (*KINDS, "ALL")]
        for name, args, want in calls:
            ask(name, args, want)
        refused("claims", (t, NO_KIND), "invalid kind")
        refused("pols_if_at", (t, NO_TIMING), "invalid timing")
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


def _future_rows(futures):
    """The splice's future points ``futures``, ``(S point, k)``, as rows of an extract:
    each the committed twin of its S point, or of the S point its variant changes with the
    variant's columns, issued ``k`` months on, labelled from 1 in turn."""
    committed = _committed()
    rows = []
    for number, (p, k) in enumerate(futures, start=1):
        base, changes = VARIANTS.get(p, (p, {}))
        row = committed.loc[[_label(committed, "twin", base, 0)]].assign(**changes)
        row = row.assign(duration_mth=-k, source_mth=-k)
        row.index = pd.Index([number], name="point_id")
        rows.append(row)
    return pd.concat(rows)


# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed as it ends (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, every state S reaches, the guards on its future rows, the block and
    the core's reach."""

    # ---------------------------------------------------------------------------
    # T2 and T3 -- the splice and future new business

    @pytest.mark.parametrize("kind, s_point, month",
                             [_case(case, CORE_GRID, _case_id(*case)) for case in GRID])
    def test_a_point_continues_its_s_projection_from_its_month(self, spliced,
                                                               splice_records, kind,
                                                               s_point, month):
        """T2: opened with S's state at month d, the point is S from d on, in every cell of
        S's; and T3: issued k months after the valuation date, the point is S's projection
        k months on.

        The two run as one test, its cases ordered by S point (:data:`GRID`), so that the
        splice builds each S point's models once (:class:`_Splice`): ``CI_KR_S`` holds the
        square of its frame, and a point swept for T2 and again for T3 doubled the
        default run's time.

        T2 is the test that says the opening state is complete: a state column the SEC row
        did not carry, a cohort the companion dropped, or a state carried from the wrong
        instant, would make SEC part from S here, and nowhere else, because on a point
        issued at ``t = 0`` the two clocks coincide and the opening state is the issue
        value.  For the same reason it is the test that catches a policy month passed as
        ``t`` (R1a) and a look-back that stops at the wrong month.  The frame comparisons
        read SEC row ``t`` against S row ``t + d`` in every column of ``result_cf``,
        ``result_pols`` and ``result_val`` both reports hold, and fail frames that end
        apart.  The cell comparison then evaluates every cell of S's but
        :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month
        ``d`` on, moved onto SEC's clock, and every value at a policy month-end from the
        row's :func:`d_base` on, and at every cohort's label: the counts at every timing,
        the two states and the waived count, the accelerations of each kind, the payable
        and the nominal post-CI totals, the account, the surrender charge and values, the
        premiums paid, the benefit and the loan among them.  Each compares to 1e-9
        relative with no absolute floor, but the residuals, which keep their floors, the
        nominal bounds, compared where the row carries S's labels, and the post-CI
        survival, compared as S's ratio (:func:`_compare`).  An S cell this model lacked
        would fail it.  The months 1 to 13 are the ones that see a cohort carried at the
        wrong label or flag: the 감액 cohorts are formed in them, and each is paid at its own
        nominal.

        T3: SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf``, ``result_val`` and every column of ``result_pols`` S's has, and
        every cell of S's but :data:`FUTURE_EXEMPT` agrees at every argument S cached
        inside its own frame, moved ``k`` later, as the splice compares.  Before issue
        every column of ``result_cf``, ``result_pols`` and ``result_val`` is an exact zero,
        and the policies arrive in month ``k`` as new business.  The last assertions are R1
        and D4's base rule made testable.  After the reports, no decrement rate or read
        keyed by an attained age or a policy year has been evaluated at a month before
        issue.  A count recursion based at ``t == 0`` rather than at ``t_entry()``, or a
        decrement count that evaluates its rate before asking whether the month is in
        cover, still gives the right numbers.  This is the only test that sees the first,
        and the guard test sees the second too.  The pre-issue rows are asserted present
        before they are asserted zero, in every report: a frame that opened at issue would
        have none, and its zeros would hold of nothing.

        Each row is scanned for the rules test before it is compared, so that the scan sees
        what the model reads and not what the comparison asks of it (:func:`_scan`), and is
        recorded and released after (:func:`_settle`); a future row's reports, and the
        rates they read, are taken before the scan, whose full sweep asks every month.
        """
        s_proj = spliced.s_point(s_point)
        sec = spliced.models(s_point)[1]
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        if kind == "future":
            k = -month
            frames = {report: sec_proj.cells[report]()
                      for report in ("result_cf", "result_pols", "result_val")}
            early = {name: sorted(args[0] for args in _cached_args(sec_proj.cells[name])
                                  if args[0] < k)
                     for name in DECREMENT_RATES}
        record = _scan(sec_proj)
        try:
            if kind != "future":
                assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
            else:
                assert _compare(s_proj, sec_proj, month, FUTURE_EXEMPT) == []
                for report, frame in frames.items():
                    assert list(frame.index[:k]) == list(range(k)), report
                    assert (frame.loc[:k - 1] == 0.0).all().all(), report
                assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == 1.0
                assert not any(early.values()), f"rates evaluated before issue: {early}"
        finally:
            del sec_proj
            _settle(splice_records, (kind, s_point, month), sec, key, s_proj, record)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, and the ledger's month-ends, on the rows
        T2 and T3 compare: core or rest; and every check closes on each.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it, and so does ``CI_KR_S``'s signed label of a
          감액 cohort, which this model writes as a label and a flag (KRLIB-SEC-PLAN.md
          §6.3, *Decided* 7).
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * The month-ends: no cell keyed by the policy month, or by a cohort's label, was
          evaluated past the frame's last month-end, ``end_mth()``, nor at a month-end
          before the one the row carries, ``d_base()``, but the pricing basis's closed
          forms (:data:`READ_BEFORE_BASE`), the lapse table's ultimate rate at 납입완료's
          month (:data:`READ_AT_PREMIUM_END`) and the value the loan was drawn against
          (:data:`READ_AT_DRAW`): no check's residual, no value of a month the row prices
          and not the loan,
          a ledger kept by the month-end; and ``result_val``'s first row is the month-end
          after it, ``d_base() + 1``, its loan at ``d_base()``.  A recursion that opened
          below it would read history the row does not have, a check cached there would
          close what the row does not price, and a compiled cache sized from the frame a
          month-end it does not hold (KRLIB-SEC-PLAN.md §4, *Settled by Medical's E step*,
          as M9's review sharpened it, whose year-keyed ledger this model keeps by the
          month).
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
        assert not months, f"month-ends read outside the row's: {months[:10]}"

    @pytest.mark.parametrize("grid", GRIDS)
    def test_each_residual_floor_is_inside_its_check_and_above_its_partings(
            self, spliced, splice_records, grid):
        """Each residual's floor in the comparisons with S is ten times inside its check's
        tolerance and at least ten times above the largest parting the grid measures
        (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, as extended at the review of
        M9 to every residual a check holds).

        A floor at or above the check's tolerance compares nothing the check's bool does
        not, and one below the parting the two models' roundings leave fails rows that
        continue S.  So on every row the case runs, the core by default and the rest of the
        full grid under ``KRLIB_SEC_FULL=1``, each residual's largest parting from S is
        recorded with the tolerance its check holds it to on the row (:func:`_partings`,
        :func:`_settle`), and the floor, :data:`FLOOR_SHARE` of that tolerance
        (:func:`_residual_floor`), is held to at most a tenth of the tolerance and to at
        least ten times the parting, at the row where the parting is the largest share of
        its tolerance.  The three figures are printed, a line a residual, which ``pytest
        -rP`` shows; the comment above :data:`RESIDUAL_SCALES` states the full grid's.  And
        the shipped tolerances are pinned: ``roll_fwd_tol`` 1e-10 and ``val_tol`` 1e-8.
        """
        shipped = mx.read_model(model_path(SEC), name=_name("tolerances"))
        try:
            proj = shipped.Projection
            assert (proj.roll_fwd_tol, proj.val_tol) == (1e-10, 1e-08)
        finally:
            shipped.close()
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        worst = {}
        for case in cases:
            record = _record_of(spliced, splice_records, case)
            for name, (parting, tol) in record["partings"].items():
                held = worst.get(name)
                if held is None or (held[0] == held[0]
                                    and not parting * held[1] <= held[0] * tol):
                    worst[name] = (parting, tol, case)
        assert set(worst) == RESIDUALS, sorted(RESIDUALS - set(worst))
        for name, (parting, tol, case) in sorted(worst.items()):
            floor = FLOOR_SHARE * tol
            print(f"{name}: tolerance {float(tol):.3e}, floor {float(floor):.3e}, largest "
                  f"parting {float(parting):.3e} at {_case_id(*case)}")
            assert floor * 10.0 <= tol * (1.0 + 1e-12), (name, floor, tol)
            assert parting * 10.0 <= floor, (name, _case_id(*case), parting, floor)

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, tmp_path):
        """Every state ``CI_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows (:func:`_every_state_months`), into one table and one companion beside its
        twin: ``Data`` reads both, and no row's ``proj_len()`` refuses it, the companion's
        labels within each point's frame and its cohorts' deaths short of certain inside CI
        cover among them (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  S is read as the
        splice reads it, under the shipped References but the expense inflation, which
        moves no state, one point at a time, each closed before the next is read: by
        default the anchor, the 무해지 point whose first-year claims are all 감액 and the
        loan point (:data:`EVERY_STATE_POINTS`), and with ``KRLIB_SEC_FULL=1`` S's nine
        points and the seventeen variants, which reach the states S's own points cannot: a
        loan at every early year, a loan after 납입완료, 전기납 from 15, the premiums paid
        binding, the post-CI factor at 5, the mortality cap below the terminal age and a
        one-year 납입기간 on the log-linear curve, at more months each.  ``CI_KR_SEC`` refuses
        no state ``CI_KR_S`` reaches on these inputs, so none is set aside: S's cohort
        defect is met only past the bound this model refuses (TestBesideS).
        """
        assert set(SPLICED_REFS) == {"inflation_rate"}
        points = [*S_POINTS, *VARIANTS] if SEC_FULL else EVERY_STATE_POINTS
        refused, restated = [], 0
        for p in points:
            s = mx.read_model(temp_inputs(tmp_path / f"s{p}", model_path(TWIN),
                                          model_points=S_TABLE.loc[[p]]),
                              name=_name("every_s"))
            try:
                for ref, value in SPLICED_REFS.items():
                    setattr(s.Projection, ref, value)
                reached = _states(s)
                folder, rows, cohorts = _restated(tmp_path / f"sec{p}", s, reached)
            finally:
                _release_all(s)
                s.close()
                gc.collect()
            assert len(rows) == 1 + len(reached), p
            restated += len(reached)
            if any(d > 12 for _, d in reached):
                assert len(cohorts) > 0, p
            refused += _refused_in_force(folder, SPLICED_REFS)
        assert restated > 100
        assert not refused, f"{len(refused)} refused, first: {refused[:5]}"

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, tmp_path):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts carried, the two states and the waived count are
        0 before issue, and 0.0 at ``t = proj_len()``, every life having died in the
        frame's last month, as ``CI_KR_S``'s ``pols_if(proj_len())`` is.  So afterwards
        none of :data:`IN_COVER_ONLY` may hold a value from outside cover: ``is_active``'s
        docstring promises that outside cover no count evaluates a rate, and no table is
        read at an attained age or a policy year the policy does not have.

        The committed table's one point issued after the valuation date is the loan point,
        so the same scan runs on the splice's future points, the core's or, with
        ``KRLIB_SEC_FULL=1``, all of them, 전기납 at the longest cover issued at the horizon
        among them, each written from its committed twin as an extract would hold it
        (:func:`_future_rows`), so that no S point is projected for them.  Each row is made
        afresh and released after.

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
        futures = _selected(FUTURES, CORE_FUTURES)
        model = mx.read_model(_sec_inputs(tmp_path, _future_rows(futures),
                                          _committed_cohorts().iloc[0:0]),
                              name=_name("cover_future"))
        try:
            for key, (s_point, k) in zip(point_keys(model), futures):
                faults += _outside_cover_faults(projection(model, key),
                                                _case_id("future", s_point, -k))
                _release(model, key)
        finally:
            _release_all(model)
            model.close()
        assert futures and not faults, (
            f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))

    # ---------------------------------------------------------------------------
    # The block

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 1's twin, the point restated at month 2 and the point issued a month on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..852 and equal S's frame
        added to itself moved two months earlier and a month later.  A model whose frames
        sat on the policy clock would fail it.
        """
        sec = spliced.models(1)[1]
        cases = (("derived", 1, 2), ("future", 1, -1))
        keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
        assert len(keys) == 2, "the block's rows are the core's"
        twin = _row_key(sec, "twin", 1, 0)
        try:
            frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
        finally:
            for key in (twin, *keys):
                _release(sec, key)
        block = pd.concat(frames).groupby(level="t").sum()
        sdf = spliced.s_point(1).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 2).loc[0:],
                              sdf.set_axis(sdf.index + 1)]).groupby(level=0).sum()
        assert list(block.index) == list(range(COVER[1] + 1))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, both
        lapse bases, both acceleration rates and both floors, 전기납 and a premium term,
        each of the three surrender forms, each first-year scope, the loan, the waiver
        above S's, the post-CI factor at 5 and a mortality factor past 1, the smallest and
        the largest cover and the premiums paid above it; and each kind of valuation month:
        inside the wait, the first anniversary, the surrender charge's end, a draw month,
        납입완료, the CI cover's end, the terminal year and the last covered month.  And of
        some core future case: issued off the valuation anniversaries, more than a year on,
        at the horizon itself, the loan, the 감액 alone in year 1, the longest cover,
        전기납, both sexes, and the incidence and the mortality tables' ages below their
        first anchor, 20, extrapolated off the published grids they are built on, which
        only a point issued younger reads.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the cohorts of each kind, and each event at ``t = 0``; and later in the frame
        each branch and each side of a ``min`` or a ``max`` they name, the nominals about
        the floor, the post-CI deaths paid cohort by cohort under the loan, that loop taking
        a carried 감액, a formed 감액 and a formed full cohort's nominal above the floor, and
        a one-year 납입기간's lapse at the curve's target among them.  The predicates are
        coarser than the model's branches, so this holds the core to what they name, which
        M6's review held to every branch the full grid reaches by instrumenting each, the
        last four of these being the ones the core then missed (its finding 6).

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach none
        of them the core does not.
        """
        def at(p, column):
            return S_TABLE.at[p, column]

        def pay_months(p):
            return 12 * int(at(p, "prem_term"))

        def ci_end(p):
            return 12 * (CI_END_AGE - int(at(p, "issue_age")))

        def loan(p):
            return at(p, "pol_loan_util") > 0 and int(at(p, "pol_loan_year")) > 0

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            **{f"the {b} lapse": (lambda k, p, d, b=b: at(p, "lapse_basis") == b)
               for b in ("log_linear", "table")},
            **{f"{a:.0%} accelerated": (lambda k, p, d, a=a: at(p, "accel_rate") == a)
               for a in (0.5, 0.8)},
            **{f"the {f:.0%} floor": (lambda k, p, d, f=f: at(p, "resid_floor_mult") == f)
               for f in (1.05, 1.1)},
            **{f"the first-year scope {x}": (
                lambda k, p, d, x=x: at(p, "first_year_scope") == x)
               for x in ("breast", "all")},
            "전기납": lambda k, p, d: int(at(p, "prem_term")) == 0,
            "a premium term": lambda k, p, d: int(at(p, "prem_term")) > 0,
            "the 무해지 form": lambda k, p, d: at(p, "cv_floor_ratio") == 0,
            "the 저해지 form": lambda k, p, d: 0 < at(p, "cv_floor_ratio") < 1,
            "the 표준형 form": lambda k, p, d: at(p, "cv_floor_ratio") == 1,
            "the loan": lambda k, p, d: loan(p),
            "a waiver above S's": lambda k, p, d: at(p, "waiver_rate") > 0.0005,
            "the post-CI factor at 5": lambda k, p, d: at(p, "mort_ci_factor") == 5.0,
            "a mortality factor past 1": lambda k, p, d: at(p, "mort_adj") > 1,
            "the smallest cover": lambda k, p, d: at(p, "sum_assured") == 10000000,
            "the largest cover": lambda k, p, d: at(p, "sum_assured") == 200000000,
            "the premiums paid above the cover": lambda k, p, d: (
                at(p, "premium_annual") * int(at(p, "prem_term")) > at(p, "sum_assured")),
            "inside the wait": lambda k, p, d: d < 3,
            "on the first anniversary": lambda k, p, d: 12 <= d <= 13,
            "at the surrender charge's end": lambda k, p, d: d == 84,
            "in a draw month": lambda k, p, d: loan(p) and d == 12 * int(
                at(p, "pol_loan_year")),
            "at 납입완료": lambda k, p, d: pay_months(p) > 0 and d == pay_months(p),
            "at the CI cover's end": lambda k, p, d: d == ci_end(p),
            "in the terminal year": lambda k, p, d: COVER[p] - 12 <= d < COVER[p],
            "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
            "the loan": lambda p, k: loan(p),
            "the 감액 alone in year 1": lambda p, k: at(p, "first_year_scope") == "all",
            "the longest cover": lambda p, k: COVER[p] == 12 * (OMEGA - 15 + 1),
            "전기납": lambda p, k: int(at(p, "prem_term")) == 0,
            **{f"sex {x}": (lambda p, k, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "the tables below their first anchor, 보험나이 20": lambda p, k: int(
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

    # The compiled model on the grid (the C step)

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced, splice_records):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        Nothing in a comparison shows what it leaves out: dropped from :func:`_ci_c4_also`,
        a code is simply not compared.  So the cells of a code are read from the model,
        each of a month and one more parameter, a timing, a kind or a flag
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the
        splice grid this run selects, the rows restated in force and the future rows, each
        such cell is asked every code in the caches' one inner width, 0 to 5, and the code
        past it, in the row's first month on the books, and the codes it takes are those it
        does not refuse, ``invalid timing``, ``invalid kind`` or ``invalid flag``
        (:func:`_codes_taken`): the count's four timings, the claims' five kinds and their
        total, ``ALL``, and a month's entrants' two flags.  :data:`CODED` must name exactly
        the codes each takes, by the model's own References, row by row.  Then
        :func:`_ci_c4_also` is run on a stand-in of each of those rows (:class:`_Asked`),
        one at a time: it must ask each cell of a code at every code the cell takes on the
        row, in every month of the frame and the month after it, and no other, so that a
        code left out on one kind of row fails here, where a union over the rows would pass
        it (:func:`_codes_lines`).  A splice row's lines were recorded by the T2 or T3 case
        that compared it (:func:`_scan`), and a row no case has recorded is evaluated here.
        And it must be the spec's ``c4_also``, which the conventions' C4 on the committed
        points passes (``kr_sec_support.spec_c4_also``).  Needs no compiler.
        """
        found, rows = [], 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            for key, label in zip(point_keys(fresh),
                                  fresh.Data.model_point_table().index):
                p = projection(fresh, key)
                found += [f"committed row {label}: {line}" for line in _codes_lines(p)]
                rows += 1
                del p
        finally:
            _release_all(fresh)
            fresh.close()
        for case in GRID:
            if SEC_FULL or case in CORE_GRID:
                record = _record_of(spliced, splice_records, case)
                assert record["failed"] is None, (case, record["failed"])
                found += [f"{_case_id(*case)}: {line}" for line in record["codes"]]
                rows += 1
        assert rows > len(_committed()) and not found, (rows, found[:10])
        assert SPEC.c4_also is _ci_c4_also, SPEC.c4_also

    @pytest.mark.cython
    def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(
            self, sec_build, tmp_path):
        """C4 on the branches: compiled, every cell of the splice grid's core is modelx's.

        The sample traces the committed points alone, and they leave branches untaken,
        which are typed all the same, because every branch of a cell returns the one type
        the others return (sample_sec.py).  What the compiled model computes on them is
        held here: the core's rows of the splice grid (:data:`CORE_GRID`), S's points and
        its variants restated in force at T2's months, with the cohorts S carries, and
        issued later, under the splice's References (:data:`SPLICED_REFS`): the loan on
        every kind of point, the 전기납 point from 15 at its CI cover's end, the premiums paid
        binding, the post-CI factor at 5 and the mortality cap below the terminal age among
        them.  The core reaches each predicate of :data:`AT_VALUATION` and :data:`IN_FRAME`
        the full grid reaches, which :meth:`test_the_core_grid_reaches_every_branch` holds,
        the four branches M6's review found the core alone missing among them, a one-year
        납입기간's lapse and the post-CI deaths' loop taking a carried 감액, a formed 감액 and a
        formed full cohort's nominal above the floor, which its last three rows reach; and
        it is compared in both runs: the full grid's rows, swept and compared, would take
        the shard past the cython_kr job's hour, as Cancer's did (KRLIB-SEC-PLAN.md §6.5,
        *Record — M12*, *Decided* 1; §6.3, *Record — M6*, measures this model's).  The test
        carries no ``sec_full`` mark, since a skipped compile test fails the cython_kr job.
        The rows are built by the generator from S one S point at a time
        (:func:`_grid_groups`), as the splice builds them, and go beside the build with
        their cohorts :data:`C4_CHUNK` rows at a time (:func:`_chunked_mismatches`); modelx
        sweeps every point fully, and the compiled model must agree at every argument
        modelx caches, identically on x86-64 and to 1e-12 relative elsewhere, with every
        raise and every ``Data`` array (``kr_sec_support.compiled_mismatches``).
        """
        build = sec_build(SEC)
        found, rows = [], 0
        for s_point, table, cohorts in _grid_groups(tmp_path / "rows", sorted(CORE_GRID)):
            rows += len(table)
            found += [f"S point {s_point}: {line}" for line in _chunked_mismatches(
                build, tmp_path / f"grid{s_point}", table, cohorts, refs=SPLICED_REFS)]
        assert rows == len(CORE_GRID), rows
        assert not found, _mismatch_lines(found)


# ---------------------------------------------------------------------------
# Beside S: T6, result_pols, the committed rows, K14's history tests, the basis fixed at
# issue, an event in the valuation month, the decrement sum's totals and the clock of
# inflation.  Every test that reads S as shipped is in this class, whose fixture it is, so
# that S is closed as it ends (s_model).

# The K14 loan test's column: the 보험계약대출 balance of the loan point valued at 425
# written a tenth higher than S's, as though more had been drawn or the rate had run higher
# since the draw; and the 보험계약대출이율 revised at the valuation date, 5% where the
# point's 4% ships (KRLIB-SEC-PLAN.md §6.3, *Decided* 4).
LOAN_HELD = 1.10
REVISED_LOAN_RATE = 0.05

# The K14 nominal test's share: each cohort's nominal residual carried at 90% of S's, as a
# 중도인출 before the claim would leave it, an argument of the 기본보험금 S holds at 0
# (§6.3, *K14 and K17*).
NOMINAL_HELD = 0.9

# The waived share the strand test writes, twice S's, and the waiver rate it revises at the
# valuation date, 1% where 0.03% ships.
WAIVED_HELD = 2.0
REVISED_WAIVER = 0.01

# The basis the per-point test writes on a twin: the 예정이율 of an older vintage, 4.0%
# where 2.50% ships, and a loan rate of 6%, where 4% ships (§6.3, *K14 and K17*).
OLD_PREM_INT_RATE = 0.04
OLD_LOAN_RATE = 0.06

# The S points and months restated by the count-issued test: the anchor at 240, committed
# point 13, whose waived share and 250 cohorts are carried, and the loan point at 425,
# committed point 15, whose loan and 435 cohorts are.
ISSUED_TWICE = ((1, 240), (7, 425))

# The S points and months the event test restates at the valuation date's month: the loan
# point at its draw's month-end, 144, and the anchor at 납입완료, 240.
AT_THE_EVENT = ((7, 144), (1, 240))

# The S point each s_model holds swept, by model name (_s_swept).
_S_SWEPT = {}


def _s_swept(model, s_point):
    """The ItemSpace of S point ``s_point`` in ``model``, swept (:func:`_sweep_s`), the
    point swept before it released: S holds the square of each frame, so the class holds
    one point swept at a time, as the splice does (:class:`_Splice`)."""
    held = _S_SWEPT.get(model.name)
    if held is not None and held != s_point:
        key = _key(model, held)
        if key in model.Projection.itemspaces:
            _release(model, key)
        del _S_SWEPT[model.name]
        gc.collect()
    proj = _point(model, s_point)
    if _S_SWEPT.get(model.name) != s_point:
        _sweep_s(proj)
        _S_SWEPT[model.name] = s_point
    return proj


def _s_copy(tmp_path, points, **columns):
    """``CI_KR_S`` read from a copy of its directory whose table is S's ``points`` alone,
    with ``columns`` written on each; the model, for the caller to close."""
    table = _s_table().loc[list(points)].assign(**columns)
    return mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                         name=_name("s_copy"))


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, K14's history tests, the basis
    fixed at issue, an event in the valuation month, the decrement sum's totals and
    inflation: the tests that read ``s_model``."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` and ``ci_cohort_sec.csv`` are what CI_KR_S and its
        table generate today.

        Every row and column, the text cells, the opening state, the basis and every
        cohort, regenerated from the S model through the registered spec, equals the
        committed files, so a change to S, its table or its assumptions that moves any
        opening state fails here until the generator is run again (T6, D8).  The row read
        from S under a loan rate of its own, ``derived_refs``, is regenerated under it.
        ``check_generated`` releases what it projected; so does this class after it, S's
        cohorts holding the square of each frame.
        """
        try:
            assert check_generated(SEC, s_model=s_model) == []
        finally:
            _release_all(s_model)
            _S_SWEPT.pop(s_model.name, None)
            gc.collect()

    def test_the_generator_counts_as_s_counts(self, tmp_path):
        """The generator reads each count off S, and every share and amount per policy.

        The anchor at 240 and the loan point at 425 (:data:`ISSUED_TWICE`), restated from
        S's table and from a copy whose two points count 2.0 issued, give rows whose
        ``policy_count`` is twice, whose waived share, loan and basis are the same, and
        whose cohorts are the same labels at twice the count and the same nominal: the
        count and the cohorts are lives, the waived share a share of them, and the loan
        and the nominals per policy.  So a state column written per policy where it should
        be counted, or the reverse, fails here, which T4's scaling of the committed table
        cannot see.
        """
        points = [point for point, _ in ISSUED_TWICE]
        spec = dataclasses.replace(SEC_SPECS[SEC], derived=ISSUED_TWICE, future=(),
                                   derived_refs={})
        rows = {}
        for tag, count in (("one", 1.0), ("two", 2.0)):
            s = _s_copy(tmp_path / tag, points, pols_if_init=count)
            try:
                table, companions = build_sec_table(spec, s)
            finally:
                _release_all(s)
                s.close()
            cohorts = companions[COHORTS]
            for point, month in ISSUED_TWICE:
                policy = _s_table().at[point, "policy_id"]
                row = table[(table["source_policy_id"] == policy)
                            & (table["source_mth"] == month)].iloc[0]
                own = cohorts[cohorts["point_id"] == row["point_id"]]
                rows[tag, point] = (row, own.reset_index(drop=True))
        for point in points:
            (one, held_one), (two, held_two) = rows["one", point], rows["two", point]
            assert two["policy_count"] == 2.0 * one["policy_count"] > 0.0, point
            for column in (*STATE, *BASIS):
                assert two[column] == one[column], (point, column)
            assert held_two[["s", "reduced", "resid_nominal_pp_init"]].equals(
                held_one[["s", "reduced", "resid_nominal_pp_init"]]), point
            assert list(held_two["pols_if_ci_init"]) == list(
                2.0 * held_one["pols_if_ci_init"]), point
        assert rows["one", 1][0]["waived_frac_init"] > 0.0
        assert rows["one", 7][0]["loan_pp_init"] > 0.0
        assert (len(rows["one", 1][1]), len(rows["one", 7][1])) == (250, 435)

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols`` holds S's columns, with ``pols_new_biz`` second, on the twins.

        On each twin of S's new business, ``result_pols`` is S's, column for column, with
        the month's new business inserted after the count it is part of: the count of
        ``policy_count`` at ``t = 0`` and nothing after.  The columns are compared to
        1e-9 relative with no absolute floor.
        """
        for point_id in S_POINTS:
            p = _point(sec_model, point_id)
            mine, theirs = p.result_pols(), _point(s_model, point_id).result_pols()
            assert list(mine.columns) == [theirs.columns[0], "pols_new_biz",
                                          *theirs.columns[1:]], point_id
            assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
            assert list(mine["pols_new_biz"]) == [
                p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id
        _release_all(s_model)
        gc.collect()

    @pytest.mark.parametrize("grid", GRIDS)
    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model, grid):
        """Every committed row in force, and the one issued later, continues its S point.

        At the shipped assumptions, each derived row from its month and the row issued 13
        months on from S's ``t = -13``, compared as the splice compares a row, but the
        expense inflation, which runs on the valuation clock here and on the policy clock in
        S, and which its own test holds (:func:`_continues_s`).  The row read from S under a
        loan rate of its own continues no S point at the shipped rate, by design (K14), and
        is its own test's.  By default :data:`CORE_POINTS`, and the others on the full
        grid, each S point swept once (:func:`_s_swept`).
        """
        table, s_table = sec_model.Data.model_point_table(), _s_table()
        committed = _committed()
        cases = []
        for point_id in table.index:
            if table.at[point_id, "row_kind"] == "twin":
                continue
            if isinstance(committed.at[point_id, "source_refs"], str):
                continue
            if not _on_grid(grid, point_id):
                continue
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            cases.append((s_point, point_id, int(table.at[point_id, "source_mth"])))
        found = []
        for s_point, point_id, month in sorted(cases):
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _s_swept(s_model, s_point), _point(sec_model, point_id), month)]
        assert cases and not found, found[:20]

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_the_loan_balance_is_read_from_the_model_point(self, sec_model, s_model,
                                                           tmp_path):
        """The 보험계약대출 balance is the point's history, and a rate revised at the
        valuation date reaches back over no month of it (UKLIB-SEC-PLAN.md K14).

        ``CI_KR_S`` compounds the balance from its draw at today's loan rate, so a loan
        that ran at another rate cannot be rebuilt from the References.  The committed row
        read from S at a loan rate of 6% (``derived_refs``) carries S's 6% history into its
        month-end 300, where S at the shipped 4% holds less: from there it rolls at the
        point's own rate, 4%, ``loan_pp(300) = loan_pp_init() (1 + i)``, bit for bit.  The
        loan point at 425 with its balance written :data:`LOAN_HELD` times S's rolls that
        balance on, and pays its deaths and surrenders net of it, less than the committed
        row; and with the loan rate revised to :data:`REVISED_LOAN_RATE` at the valuation
        date, the carried balance is the same and only its accrual from month-end 425 on
        moves.
        """
        history = _row(sec_model, "derived", 7, 300)
        s7 = _point(s_model, 7)
        assert history.loan_pp_init() > s7.loan_pp(299) > 0.0
        assert history.i_loan() == s7.i_loan == 0.04
        assert history.loan_pp(300) == history.loan_pp_init() * (1.0 + history.i_loan_mth())
        _release_all(s_model)
        gc.collect()
        label = _label(_committed(), "derived", 7, 425)
        shipped = _point(sec_model, label)
        held = _committed().at[label, "loan_pp_init"] * LOAN_HELD
        model = _read_edited(tmp_path, _then(
            _set("loan_pp_init", [label], held),
            _set("i_loan", [label], REVISED_LOAN_RATE)))
        try:
            p = _point(model, label)
            assert p.loan_pp_init() == held
            assert p.i_loan_mth() == (1.0 + REVISED_LOAN_RATE) ** (1.0 / 12.0) - 1.0
            assert p.loan_pp(425) == held * (1.0 + p.i_loan_mth())
            assert p.loan_pp(425) > shipped.loan_pp(425)
            for kind in ("DEATH", "LAPSE"):
                assert p.claims(0, _code(p, kind)) < shipped.claims(0, _code(p, kind)), kind
            assert all(p.cells[check]() is True for check in CHECK_CELLS)
            del p
        finally:
            _release_all(model)
            model.close()

    def test_the_cohorts_nominals_are_read_from_the_companion(self, sec_model, tmp_path):
        """Each cohort's nominal residual is the one its claim fixed, read from the
        companion, not recomputed (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.3).

        ``CI_KR_S`` rebuilds a cohort's nominal, ``r B(s)``, from today's References and
        columns, which a 중도인출 before the claim or a basis since revised would move.  On
        the anchor at 13, every cohort's nominal carried at :data:`NOMINAL_HELD` of S's,
        each above the floor of the account, the post-CI death claims of month 0 are that
        share of the committed row's, to 1e-12, and the nominal total with them; the
        cohorts formed in the frame keep theirs, so that the share fades as they join.
        """
        label = _label(_committed(), "derived", 1, 13)
        shipped = _point(sec_model, label)

        def held(cohorts):
            at = cohorts["point_id"] == label
            cohorts.loc[at, "resid_nominal_pp_init"] = (
                cohorts.loc[at, "resid_nominal_pp_init"] * NOMINAL_HELD)
            return cohorts

        model = _read_edited(tmp_path, lambda t: t, _lines(held))
        try:
            p = _point(model, label)
            floor = p.resid_floor_mult() * p.pol_val_pp(14)
            assert p.resid_nom_min_pp(0) > floor
            death_ci = _code(p, "DEATH_CI")
            assert p.claims(0, death_ci) == pytest.approx(
                NOMINAL_HELD * shipped.claims(0, death_ci), rel=1e-12)
            assert p.resid_nom_total_pp(0) == pytest.approx(
                NOMINAL_HELD * shipped.resid_nom_total_pp(0), rel=1e-12)
            later = p.claims(24, death_ci) / shipped.claims(24, death_ci)
            assert NOMINAL_HELD < later < 1.0
            assert all(p.cells[check]() is True for check in CHECK_CELLS)
            del p
        finally:
            _release_all(model)
            model.close()

    def test_the_waived_share_is_read_from_the_model_point(self, sec_model, tmp_path):
        """The waived share of the pre-CI count is the point's history, and a waiver rate
        revised at the valuation date reaches back over no month of it.

        On the anchor at 211, inside its 납입기간, the share written :data:`WAIVED_HELD` times
        S's is the waived count at ``t = 0``, that share of the pre-CI count, and the
        premium falls with it, ``premiums(0) = P (n - w n)``; with the waiver rate revised
        to :data:`REVISED_WAIVER` at the valuation date the count waived at ``t = 0`` is the
        same, and only the entrants from month 0 on move.
        """
        label = _label(_committed(), "derived", 1, 211)
        share = _committed().at[label, "waived_frac_init"] * WAIVED_HELD
        assert 0.0 < share < 1.0
        for revised in (False, True):
            edit = _set("waived_frac_init", [label], share)
            if revised:
                edit = _then(edit, _set("waiver_rate", [label], REVISED_WAIVER))
            model = _read_edited(tmp_path / str(revised), edit)
            try:
                p = _point(model, label)
                count = p.policy_count()
                assert p.pols_waived(0) == share * count
                assert p.premiums(0) == p.premium_mth_pp() * (count - share * count)
                if revised:
                    assert p.pols_waived(1) > _point(sec_model, label).pols_waived(1)
                assert all(p.cells[check]() is True for check in CHECK_CELLS)
                del p
            finally:
                _release_all(model)
                model.close()

    # ---------------------------------------------------------------------------
    # K17 -- the basis fixed at issue, the point's own

    def test_the_basis_fixed_at_issue_is_the_point_s_own(self, tmp_path):
        """The 예정이율 and the 보험계약대출이율 are the point's columns, each S's Reference of
        that name for a point that holds it (KRLIB-SEC-PLAN.md §6.3, *Decided* 4).

        ``CI_KR_S`` holds each as one Reference for the whole block, which a block of
        vintages cannot share: the anchor's twin with an older vintage's 예정이율,
        :data:`OLD_PREM_INT_RATE`, is ``CI_KR_S`` run at that Reference, its net premium,
        values, floors and every flow, in every report, bit for bit; and the loan point's
        twin at a loan rate of :data:`OLD_LOAN_RATE` is S at that Reference.  The other
        points of the block keep the shipped basis.
        """
        rows = _committed().loc[[1, 7]].assign(prem_int_rate=[OLD_PREM_INT_RATE, 0.025],
                                              i_loan=[0.04, OLD_LOAN_RATE])
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows,
                                        _committed_cohorts().iloc[0:0]),
                            name=_name("basis"))
        try:
            for point, ref, value in ((1, "prem_int_rate", OLD_PREM_INT_RATE),
                                      (7, "i_loan", OLD_LOAN_RATE)):
                s = _s_copy(tmp_path / f"s{point}", [point])
                try:
                    setattr(s.Projection, ref, value)
                    sp, p = _point(s, point), _point(sec, point)
                    for report in ("result_cf", "result_pols", "result_val"):
                        theirs, mine = sp.cells[report](), p.cells[report]()
                        if report == "result_pols":
                            mine = mine.drop(columns="pols_new_biz")
                        assert frame_mismatches(theirs, mine, rtol=0, atol=0) == [], (
                            point, report)
                    del sp, p
                finally:
                    _release_all(s)
                    s.close()
            assert _point(sec, 7).prem_int_rate() == 0.025
        finally:
            _release_all(sec)
            sec.close()

    # ---------------------------------------------------------------------------
    # An event in the valuation month, made at the valuation date

    def test_an_event_in_the_valuation_month_is_month_0_s(self, tmp_path):
        """An event falling in the valuation month is made at the valuation date, in month
        0, as S makes it in its month ``d``.

        The loan point restated at 144, its draw's month-end: the balance carried in is
        S's ``loan_pp(143)``, 0, no balance yet, and the draw is month 0's, at the room and
        the rate of the valuation date, so that ``loan_pp(144)`` is S's, bit for bit, and so
        are month 0's deaths net of it.  The anchor restated at 240, 납입완료: no premium at
        ``t = 0`` or after, the waiver and the suppression ended, the value whole from
        month-end 240.  And the cohort formed in the month before the valuation date,
        labelled ``d``, is carried.
        """
        s = _s_copy(tmp_path / "s", sorted({point for point, _ in AT_THE_EVENT}))
        try:
            for ref, value in SPLICED_REFS.items():
                setattr(s.Projection, ref, value)
            spec = dataclasses.replace(SEC_SPECS[SEC], derived=AT_THE_EVENT, future=(),
                                       derived_refs={})
            table, companions = build_sec_table(spec, s)
            sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, companions[COHORTS]),
                                name=_name("event"))
            try:
                for ref, value in SPLICED_REFS.items():
                    setattr(sec.Projection, ref, value)
                labels = table.set_index("point_id")
                draw = _point(sec, _label(labels, "derived", 7, 144))
                s7 = _point(s, 7)
                assert draw.loan_pp_init() == 0.0 == s7.loan_pp(143)
                assert draw.pol_loan_draw(144) > 0.0
                assert draw.loan_pp(144) == s7.loan_pp(144)
                assert draw.claims(0, _code(draw, "DEATH")) == s7.claims(144, "DEATH")
                held = companions[COHORTS]
                assert ((held["point_id"] == draw.point_id()) & (held["s"] == 144)).any()
                paid = _point(sec, _label(labels, "derived", 1, 240))
                assert all(paid.premiums(t) == 0.0 for t in range(paid.proj_len()))
                assert paid.waiver_rate(0) == 0.0 and paid.cv_mult(240) == 1.0
                assert _point(s, 1).premiums(240) == 0.0 < _point(s, 1).premiums(239)
                del draw, s7, paid
            finally:
                _release_all(sec)
                sec.close()
        finally:
            _release_all(s)
            s.close()

    # ---------------------------------------------------------------------------
    # The decrement sum's totals and the clock of inflation

    def test_the_decrement_sum_runs_on_compensated_totals(self, sec_model):
        """The decrement sum's total is ``sum``'s from ``t_entry()``, bit for bit, carried
        one cell a month.

        ``CI_KR_S``'s residual re-adds the history at every month with ``sum``, which modelx
        holds in memory as the square of the frame, and which compensates from Python 3.12.
        Here the total is carried as ``sum`` carries it, Neumaier's way, a month at a time
        (M6): ``pols_exit_run(t)``, the running sum of each month's exits, the deaths and
        the lapses of both states, from ``0`` plus the first, and ``pols_exit_err(t)``, the
        rounding error of each addition, carried, ``pols_exit_cum(t)`` their sum where the
        error is a finite number other than 0.  On every committed point, at every month of
        its frame, the running sum, the carried error and the total are, by ``float.hex``,
        those of the months' exits from ``t_entry()`` taken in turn, and the residual is
        formed from the total in ``CI_KR_S``'s order.  A total kept another way, left to
        right or re-added, would part from it in its last bits; the representation's bits
        test holds it to S's own ``sum`` on the twins where ``sum`` compensates
        (:func:`test_the_sums_are_s_sums_bit_for_bit`).  At stage ``"E"`` the total ran
        left to right, which moved the residual's last bits at the C step and no other
        number.
        """
        for key, point_id in zip(point_keys(sec_model),
                                 sec_model.Data.model_point_table().index):
            p = projection(sec_model, key)
            entry, run, err = p.t_entry(), 0.0, 0.0
            for t in range(entry, p.proj_len()):
                x = (p.pols_death(t) + p.pols_death_ci(t) + p.pols_lapse(t)
                     + p.pols_lapse_ci(t))
                if t == entry:
                    run = 0.0 + x
                else:
                    nxt = run + x
                    err = err + ((run - nxt) + x if abs(run) >= abs(x)
                                 else (x - nxt) + run)
                    run = nxt
                total = run + err if err != 0.0 and math.isfinite(err) else run
                assert p.pols_exit_run(t).hex() == run.hex(), (point_id, t)
                assert p.pols_exit_err(t).hex() == err.hex(), (point_id, t)
                assert p.pols_exit_cum(t).hex() == total.hex(), (point_id, t)
                resid = p.pols_if(entry) - total - p.pols_if(t + 1)
                assert p.check_decrement_sum_resid(t).hex() == resid.hex(), (point_id, t)

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance is in valuation-date won, for every point alike (D7).

        At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point,
        whatever its duration, stepping on the valuation date's anniversaries.  So the
        anchor cell valued at 13 pays S's month-``13 + t`` maintenance per policy deflated
        by the inflation S had applied by then, ``1.01^(t // 12 - (13 + t) // 12)``, and the
        loan point issued 13 months on pays S's maintenance a year of inflation earlier
        than S's issue month would: its factor at ``t`` is ``1.01^(t // 12)``, where S's at
        ``t - 13`` is ``1.01^((t - 13) // 12)``.  Acquisition is not inflated on either.
        This is the only test that sees inflation run on the policy clock: the splice sets
        the rate to 0, and on a point issued at ``t = 0`` the clocks agree.
        """
        assert sec_model.Projection.inflation_rate == INFLATION
        p, s = _row(sec_model, "derived", 1, 13), _point(s_model, 1)
        fut = _row(sec_model, "future", 7, -13)
        for t in (0, 11, 12, 30):
            assert p.inflation_factor(t) == fut.inflation_factor(t) == (
                1 + INFLATION) ** (t // 12)

        def maint(proj, t):
            """The month's expenses but acquisition, which S charges at its t = 0 alone and
            no month asked of it here is."""
            if "pols_new_biz" in proj.cells:
                return proj.expenses(t) - proj.expense_acq * proj.pols_new_biz(t)
            assert t > 0
            return proj.expenses(t)

        for t in range(p.proj_len()):
            assert maint(p, t) == pytest.approx(
                maint(s, 13 + t) * (1 + INFLATION) ** (t // 12 - (13 + t) // 12),
                rel=1e-12), t
        s7 = _point(s_model, 7)
        for t in range(14, fut.proj_len()):
            mine = maint(fut, t) / fut.pols_if(t)
            want = maint(s7, t - 13) / s7.pols_if(t - 13)
            assert mine == pytest.approx(
                want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t
        _release_all(s_model)
        gc.collect()

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only CI_KR_S is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table, the
        companion and the 감액.  The symbol map in it maps every cell running in force adds,
        which are exactly the cells ``CI_KR_S`` lacks, the two of the basis among them, and
        names nothing the model lacks: every name in it is a cell or a Reference.  No row of
        a simple table in any docstring puts text between two of its columns
        (:func:`_table_overruns`), which would drop the table from the rendered page.  And
        no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, COHORTS,
                       "감액"):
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
        assert not stale, f"docstrings that describe CI_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added,
        the companion's: an edit to a table reaches both models, and the two can never drift
        apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "ci_cohort_file": COHORTS}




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
      model would run on the C stack (F7), and fails here: ``CI_KR_S``'s pricing, its
      expected values and its annuity, each a backward recursion over the policy months,
      recurses here by policy year, a loop over the year's months in each cell
      (KRLIB-SEC-PLAN.md §6.3, *Decided* 3).
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# its base, or one cell a policy year for the pricing (D5): the cells above the chain and
# those below it, the first month's rates and Data's first reads of its tables.  Measured
# at M5 on a model just read, at the longest cover with every module on, issued now and
# 120 months on: a cold net_cf in the last month runs 8 cells beyond its chain, 1,159
# deep, the count's head 6, the waived count 4, the post-CI count 6 and its survival 4, the
# nominal total 7 and its bounds 4, the decrement sum's residual 7 and its exits' running
# total 6, the loan 2, each back to its base, and the pricing 4 beyond one cell a year.
# Term's 16, as for uslib's, uklib's and jplib's WholeLife (USLIB-SEC-PLAN.md D5).  Any
# chain of two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len() and Data): issued at
# issue_age_min, 15, to the terminal age, 110: 96 years, 1,152 months.
YOUNGEST = 15

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, or at the last month-end the loan is rolled to, each on a read of its own: (cell,
# the timing it takes, or None, and its clock, "t", "d" or "y").  The count, whose pre-CI
# state's chain runs beside the waived count's and the post-CI state's; the post-CI
# survival and the nominal total and bounds; the decrement sum's running sum and carried
# error, and its total and residual over them; net_cf over them all; the loan, on the
# policy clock, back to the month-end the point opens at, d_base(); and the pricing, from
# the month-end of issue to the end of cover, one cell a policy year.
CHAIN_HEADS = (("net_cf", None, "t"), ("pols_if_at", "BEF_NB", "t"),
               ("pols_waived", None, "t"), ("pols_if_ci", None, "t"),
               ("ci_surv", None, "t"), ("resid_nom_total_pp", None, "t"),
               ("resid_nom_min_pp", None, "t"), ("resid_nom_max_pp", None, "t"),
               ("check_decrement_sum_resid", None, "t"), ("pols_exit_cum", None, "t"),
               ("pols_exit_run", None, "t"), ("pols_exit_err", None, "t"),
               ("loan_pp", None, "d"), ("annuity_due", None, "y"),
               ("epv_ben", None, "y"), ("epv_resid", None, "y"))

# The loan's draw reads the value at its month-end, 12 pol_loan_year, and the value the
# net premium, whose pricing runs from issue to the end of cover, one cell a policy year:
# read cold at the draw, that chain stands on the loan's at the draw's month-end.  So a
# draw within the pricing's years of the month-end the point opens at runs up to the
# pricing's chain beyond the loan's: measured at M5, the draw at year 1, 93 cells beyond,
# 1,244 deep; at year 5, 43; at year 8, 7.  The row at the longest cover drawing at year 1
# holds the loan to its chain, the pricing's and the overhead (EARLY_DRAW).
EARLY_DRAW = 1


def _chain_call(p, cell, timing, clock):
    """The cold call that heads chain ``cell`` on ``p``, and its chain's length: ``(args,
    the month, month-end or policy year it runs back to, the length)``."""
    if clock == "t":
        last, base = p.proj_len() - 1, p.t_entry()
    elif clock == "d":
        last, base = p.end_mth() - 1, p.d_base()
    else:
        return (0,), p.proj_years(), p.proj_years()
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
    """The longest cover, every module on, no cohort carried, and each row's frame,
    ``t_entry()`` and the loan's year.

    S point 5's twin, issued at 15, 전기납, so that the premium, the waiver and the
    suppressed value run for life, every first-year claim a 감액, the waiver at 1% and the
    loan at half the room at year 30, issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 1,152 and 1,272 months, whose chains stop at
    ``t_entry()``, or at ``d_base()``, 0, on the policy clock; and the same issued now with
    the loan drawn at year :data:`EARLY_DRAW`.  The shipped tables serve them: the
    mortality table runs from 15 to 110, the incidence from 15 to 100.  Returns ``(rows,
    cohorts, frames)``, ``frames`` as ``(label, months, t_entry, loan year)``.
    """
    committed = _committed()
    young = _label(committed, "twin", 5, 0)
    top = committed.index.max()
    rows = committed.loc[[young, young, young]].assign(
        prem_term=0, first_year_scope="all", waiver_rate=0.01, pol_loan_util=0.5,
        pol_loan_year=30,
    ).set_axis([young, top + 1, top + 2]).rename_axis("point_id")
    rows = _then(_set("duration_mth", [top + 1], -120),
                 _set("pol_loan_year", [top + 2], EARLY_DRAW))(rows)
    empty = _committed_cohorts().iloc[0:0]
    cover = 12 * (OMEGA - YOUNGEST + 1)
    frames = ((young, cover, 0, 30), (top + 1, cover + 120, 120, 30),
              (top + 2, cover, 0, EARLY_DRAW))
    return rows, empty, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to its base, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``CI_KR_S``'s pricing runs a chain of a cell a month from issue to
    the end of cover, which this model blocks by policy year (KRLIB-SEC-PLAN.md §6.3,
    *Decided* 3).  On a model just read, nothing is cached, so modelx's stack trace counts
    how deep a call runs, against one cell a month back to its base, ``t_entry()`` on the
    valuation clock and ``d_base()`` on the policy clock, or one cell a policy year for the
    pricing, and :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last month
    of the frame, or at the last month-end the loan is rolled to, or for the pricing at
    issue, each on a read of its own, at the longest cover, 96 years from issue age 15,
    issued now and 120 months on, every module on (:func:`_longest_rows`), each row's frame
    asserted first, as uslib's §7.5 *Record — M5* and uklib's M1 ask.  On the row drawing
    its loan at year :data:`EARLY_DRAW` the loan alone is called, and held to its chain,
    the pricing's and the overhead, the pricing standing on the loan's chain at the draw.
    """
    rows, cohorts, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, cohorts)
    found = []
    for label, months, entry, year in frames:
        heads = CHAIN_HEADS if year != EARLY_DRAW else (("loan_pp", None, "d"),)
        for cell, timing, clock in heads:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                assert p.pol_loan_year() == year, label
                args, base, chain = _chain_call(p, cell, timing, clock)
                allowed = CHAIN_OVERHEAD + (p.proj_years() if year == EARLY_DRAW else 0)
                depth = _cold_depth(p, cell, args)
                if not chain <= depth <= chain + allowed:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where its chain back to its base {base} is "
                                 f"{chain} and {allowed} more are allowed")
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
    step*; KRLIB-SEC-PLAN.md §6.3, *Record — M5*, *Carried*).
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


def _recurring(proj, cell, args):
    """The cells ``cell(*args)`` on ``proj`` enters while already on modelx's stack, each by
    name, and the deepest the stack runs: the cells a chain recurses through, wherever the
    call's chains run, not only on its deepest path."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, held, deepest = [], set(), 0
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            name = re.search(r"\.(\w+)\(", text).group(1)
            if name in stack:
                held.add(name)
            stack.append(name)
            deepest = max(deepest, len(stack))
        else:
            stack.pop()
    return held, deepest


# The cells the chains recurse through, one a chain: the two states of the count and the
# waived count, the post-CI survival, the nominal total and its two bounds, the decrement
# sum's running sum and carried error, the loan, and the pricing's three.  Each must be
# among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_pre", "pols_waived", "pols_if_ci", "ci_surv",
                         "resid_nom_total_pp", "resid_nom_min_pp", "resid_nom_max_pp",
                         "pols_exit_run", "pols_exit_err", "loan_pp", "annuity_due",
                         "epv_ben", "epv_resid"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path):
    """No cell a cold call's stack holds more than once formats text (KRLIB-SEC-PLAN.md
    §4, after JPLIB-SEC-PLAN.md §0 and UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, the companion's accessors,
    which name a cohort the point does not hold, and ``mort_rate_at_age`` and
    ``ci_rate_at_age``, which name an age outside their tables, each held once at a
    chain's foot; the loan's refusal of a month-end before the valuation date, inside its
    chain, is one string constant.  On a model just read, at the longest cover, issued now
    (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold, under modelx's
    stack trace, and every cell the call enters while it is already on the stack is
    taken (:func:`_recurring`): one a chain recurses through, wherever on the call's
    tree its chain runs, where WholeLife's module reads the deepest path alone, which here
    the pre-CI count's chain, a cell deeper, would take from the post-CI count's.  None of
    them may format text anywhere in its formula, at a raise, in an error branch or into a
    local, nor raise other than one exception on one string constant
    (:func:`_text_faults`): the frame holds a message's code whether or not its branch
    runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the test would check
    less than it says.
    """
    rows, cohorts, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, cohorts)
    found, checked = [], set()
    for label, months, entry, year in frames:
        if entry != 0 or year == EARLY_DRAW:
            continue
        for cell, timing, clock in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                p = _point(fresh, label)
                args, base, chain = _chain_call(p, cell, timing, clock)
                held, deepest = _recurring(p, cell, args)
                assert deepest > chain, (label, cell, deepest)
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, held twice "
                                     f"on a stack, formats text: {faults}")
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


def test_the_count_rolls_forward_through_new_business_accelerations_and_decrements(
        sec_model):
    """The count leaves month t by its deaths and lapses, each state rolling on its own.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the month's deaths and lapses of both states, to
    1e-12, an acceleration moving a policy from one state to the other and out of neither;
    the count carried in is the end-of-month count, ``pols_if_at(t, "AFT_DECR")``,
    exactly; the pre-CI state carried in is the month's less its accelerations, deaths and
    lapses, and the post-CI state the month's with its accelerations and less its deaths
    and lapses, each to 1e-12; and the count is the two states summed.  The count carried
    into ``t = proj_len()`` is 0.0, every life of the last month having died, as S's
    ``pols_if(proj_len())`` is, and so the step from the last row closes too.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the deaths and lapses of both states at ``t``, plus the new business of ``t + 1``, row
    0 opening from ``pols_if_init()`` and the month's new business; the two states sum to
    the count, the pre-CI one carrying the new business; the paying count is the pre-CI
    one less its waived share, and no more of it accelerates than it holds.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = (p.pols_death(t) + p.pols_death_ci(t) + p.pols_lapse(t)
                   + p.pols_lapse_ci(t))
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
            pre = p.pols_if_pre(t) - p.pols_ci(t) - p.pols_death(t) - p.pols_lapse(t)
            assert p.pols_if_pre(t + 1) - p.pols_new_biz(t + 1) == pytest.approx(
                pre, abs=1e-12), (point_id, t)
            post = p.pols_if_ci(t) + p.pols_ci(t) - p.pols_death_ci(t) - p.pols_lapse_ci(t)
            assert p.pols_if_ci(t + 1) == pytest.approx(post, abs=1e-12), (point_id, t)
            assert p.pols_if(t) == pytest.approx(p.pols_if_pre(t) + p.pols_if_ci(t),
                                                 abs=1e-12), (point_id, t)
        end = p.proj_len()
        assert p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end), point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols["pols_death"] - pols["pols_death_ci"]
                   - pols["pols_lapse"] - pols["pols_lapse_ci"]).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id
        states = pols["pols_if_pre"] + pols["pols_if_ci"]
        assert ((pols["pols_if"] - states).abs() <= 1e-12).all(), point_id
        assert (pols["pols_if_pay"] <= pols["pols_if_pre"]).all(), point_id
        assert (pols["pols_ci"] <= pols["pols_if_pre"]).all(), point_id


# What T4 multiplies the counts by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the premium falls behind the claims.
CANCELLING = frozenset({"net_cf"})

# The per-policy cells that are a ratio of two counted ones, the payable post-CI residual
# per policy, the cohorts' total over their count: each side scales by 2.5 and the ratio
# rounds within an ulp or two of the committed table's, so T4 holds it to 1e-12 relative
# where it holds every other per-policy cell bit for bit.
RATIOS = frozenset({"resid_db_avg_pp"})


def _scaled_floor(proj, name):
    """The absolute floor of T4's comparison of counted cell ``name`` on ``proj``: a
    residual's, a tenth of its check's tolerance on that many lives
    (:func:`_residual_floor`); the decrement sum's carried error's, ``pols_exit_err``, a
    rounding about 0 on that many lives too, which no count scales, the decrement sum's
    residual's floor; and 0 for every other cell."""
    if name == "pols_exit_err":
        return _residual_floor(proj, "check_decrement_sum_resid")
    return _residual_floor(proj, name) if name in RESIDUALS else 0.0


def _scaled(table, cohorts, factor):
    """The committed table and companion with every count multiplied by ``factor``."""
    return (table.assign(policy_count=factor * table["policy_count"]),
            cohorts.assign(pols_if_ci_init=factor * cohorts["pols_if_ci_init"]))


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the lives, 2.5 times every flow, the same
    per policy.

    The committed table and companion, and a copy with every count multiplied by
    :data:`COUNT_FACTOR`, the pre-CI count, ``policy_count``, and each cohort's,
    ``pols_if_ci_init``, are each read; the waived share, a share of the count, is left as
    it is.  On every point ``result_cf`` and the counts of ``result_pols`` are 2.5 times the
    committed table's, element by element, to 1e-12 relative: a scaled count is a computed
    float, which may come back from the CSV within two ulps (``kr_sec_support``'s module
    docstring).  ``result_pols``'s rates and every column of ``result_val``, the account,
    the values, the benefits and the loan, each per policy, are the committed table's
    exactly, but :data:`RATIOS`'s, to 1e-12 relative.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the committed table's point cached,
    :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its largest magnitude on the point, where it
    crosses 0: the count at each timing, both states, the accelerations by flag, the payable
    and the nominal post-CI totals and the claims of each kind, which no report shows, among
    them, and the residuals and the decrement sum's carried error, each a rounding about 0
    on that many lives, to their floors (:func:`_scaled_floor`).  And every cell outside :data:`COUNTED` (the account, the
    values, the loan, the bounds, the survival, every rate, both clocks, the flags and the
    checks) agrees bit for bit at every argument that sweep cached, :data:`RATIOS` to 1e-12,
    and ``result_val`` column by column as above.  So a flow that dropped the count, or read
    it as whole policies, which a table of counts of 1 hides from every comparison with S
    and a count doubled hides here, fails; so does a cohort's flow that read the pre-CI
    count.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table, cohorts = _committed(), _committed_cohorts()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled",
                                       *_scaled(table, cohorts, COUNT_FACTOR)),
                           name=_name("scaled"))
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
                ratios = [c for c in b.columns if c in RATIOS]
                bad = ((d[ratios] - b[ratios]).abs() > 1e-12 * b[ratios].abs()).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                rates = [c for c in b.columns if c not in flows and c not in RATIOS]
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
            for name in RATIOS:
                for args in _cached_args(one.cells[name]):
                    want = one.cells[name](*args)
                    assert abs(many.cells[name](*args) - want) <= 1e-12 * abs(want), (
                        key, name, args)
            assert twin_mismatches(one, many, rtol=0.0, atol=0.0,
                                   exempt=TWIN_EXEMPT_DEFAULT | COUNTED | RATIOS
                                   | {"result_val"}) == []
            del one, many
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        for model in (scaled, base):
            _release_all(model)
            model.close()
    want = set(counted) - RESIDUALS - {"pols_exit_err"}
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


# The count each point is read at by the tolerance test: a trillion, at which each of the
# scaled residuals passes its unscaled tolerance on some committed point.  The count's
# roll-forward, the two states' and the decrement sum pass roll_fwd_tol, 1e-10, from a
# million policies on; the cash flow statement's and the post-CI floor's tolerances are in
# won on the cover, val_tol max(SA, 1), 1 won on the anchor cell, which their residuals
# pass from about ten billion.
MANY_POLICIES = 1e12

# The residuals whose checks scale their tolerances with the lives on the books, each with
# its unscaled tolerance as the References give it: the counts' in lives, the cash flows'
# and the post-CI floor's in won.  The post-CI floor's residual takes each limb's shortfall
# against an amount the benefit paid is built from, min(x, 0): on every committed point at
# a trillion it is 0 in every month, a property of these points, which nothing holds where
# the loop's closed-form counts and the total's recursion round apart, and so it passes
# its unscaled tolerance where the other four pass theirs by orders of magnitude
# (UNSCALED_AT_0).  Its scaling by the lives is held by
# test_each_residual_floor_is_a_tenth_of_its_checks_tolerance, on a row of a thousand.
SCALED_RESIDUALS = {"check_pols_roll_fwd_resid": "roll_fwd_tol",
                    "check_ci_state_roll_fwd_resid": "roll_fwd_tol",
                    "check_decrement_sum_resid": "roll_fwd_tol",
                    "check_resid_floor_resid": "val_tol",
                    "check_net_cf_resid": "val_tol"}


UNSCALED_AT_0 = frozenset({"check_resid_floor_resid"})


def _unscaled(p, resid):
    """The tolerance ``resid``'s check would hold on one policy."""
    if SCALED_RESIDUALS[resid] == "roll_fwd_tol":
        return p.roll_fwd_tol
    return p.val_tol * max(p.sum_assured(), 1.0)


def _many(table, cohorts, count):
    """The committed table and companion with each point counting ``count`` pre-CI
    policies, its cohorts scaled with it."""
    per = count / table["policy_count"]
    return (table.assign(policy_count=count),
            cohorts.assign(pols_if_ci_init=cohorts["pols_if_ci_init"]
                           * per.reindex(cohorts["point_id"]).to_numpy()))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_trillion_policies(tmp_path, grid):
    """The count checks scale their tolerances with the lives on the books, and close at
    1e12.

    A residual is rounding on that many lives, so ``check_pols_roll_fwd``,
    ``check_ci_state_roll_fwd`` and ``check_decrement_sum`` hold theirs to
    ``roll_fwd_tol``, 1e-10, times ``max(pols_on_books(), 1)``, the pre-CI policies and the
    cohorts' on the books at the valuation instant, and ``check_net_cf`` and
    ``check_resid_floor`` to ``val_tol max(SA, 1)`` times the same, where ``CI_KR_S``'s
    tolerances are per policy: at the counts the other tests use, one policy or less, the
    two are one.  So every committed point is projected from a copy where each counts
    :data:`MANY_POLICIES` pre-CI policies, its cohorts counted with it: every check closes
    on each, and on some point the largest residual of each of :data:`SCALED_RESIDUALS`
    but the post-CI floor's, which is 0 at every month (:data:`UNSCALED_AT_0`), exceeds its
    unscaled tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4,
    precised at M10).  The account's, the acceleration's, the values' and the
    loan's checks hold per-policy amounts, and keep ``CI_KR_S``'s tolerances.  The default
    run takes :data:`CORE_POINTS`, and the full grid the other committed points, each set
    showing every scaling at work.
    """
    table, cohorts = _many(_committed(), _committed_cohorts(), MANY_POLICIES)
    model = mx.read_model(_sec_inputs(tmp_path, table, cohorts), name=_name("many"))
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            assert p.policy_count() == MANY_POLICIES
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (point_id, check)
            for resid in SCALED_RESIDUALS:
                worst = max(abs(p.cells[resid](t)) for t in range(p.proj_len()))
                if worst > _unscaled(p, resid):
                    past.add(resid)
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past == set(SCALED_RESIDUALS) - UNSCALED_AT_0, past


# ---------------------------------------------------------------------------
# The rows S is read beside, outside a class: the claimants-alone rows, read by the tests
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


def _reversed_rows(where):
    """An edit of a table that reverses the order of the rows ``where`` picks, in place."""
    def edit(table):
        picked = where(table)
        out = table.copy()
        out.loc[picked, :] = table.loc[picked].iloc[::-1].to_numpy()
        return out
    return edit


# Every pre-CI policy lapsing in policy year 1: the lapse table's first-year rate at 1, on
# S's 표준형 point at 50%, which reads the lapse table, under the splice's References.  In
# month 0 the accelerations come first, then the deaths, and every survivor lapses, so
# from month 1 S counts no pre-CI policy, and the post-CI cohorts formed in month 0 hold
# every life: the rows of S's month 1 and of month 12, claimants alone, each carrying its
# cohorts.
LAPSE_YEAR_1_AT_1 = {LAPSE: _written("lapse_rate", 1.0, _key_is("policy_year", 1))}
CLAIMANTS_POINT = 3
CLAIMANTS_MTHS = (1, 12)


def _claimants(tmp_path, point=CLAIMANTS_POINT, months=CLAIMANTS_MTHS):
    """S on ``point`` alone, :data:`CLAIMANTS_POINT` or a variant of :data:`VARIANTS`, on
    :data:`LAPSE_YEAR_1_AT_1`'s table under :data:`SPLICED_REFS`, and the rows the
    generator builds of it at ``months``, :data:`CLAIMANTS_MTHS`, with their companion:
    ``(s, rows, cohorts)``, S for the caller to close."""
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=S_TABLE.loc[[point]],
                                  edits=LAPSE_YEAR_1_AT_1), name=_name("claimants_s"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    spec = dataclasses.replace(SPEC, derived=tuple((point, d) for d in months), future=(),
                               derived_refs={})
    rows, companions = build_sec_table(spec, s)
    return s, rows, companions[COHORTS]


def test_a_point_of_claimants_alone_carries_its_cohorts(tmp_path):
    """A point counting no pre-CI policy at the valuation instant carries its post-CI
    cohorts, as ``CI_KR_S`` does (JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*; D6;
    KRLIB-SEC-PLAN.md §9 item 13).

    The cohorts are lives counted as the policies are, a stock beside the pre-CI count, not
    a ratio to it, so a point that counts 0 carries them, where cohorts per policy in force
    would hold 0 there and drop every post-CI death and lapse S pays.  An extract groups
    policies by state, and a point of claimants alone is one.  The rows of S's 표준형 point
    restated at month 1 and month 12 under :data:`LAPSE_YEAR_1_AT_1`, generated from S and
    read by SEC on the same table under :data:`SPLICED_REFS`, hold that state: no pre-CI
    policy, and month 0's cohorts in the companion.  Each pays its post-CI deaths, its
    count the cohorts' alone, and continues S's projection from its month in every cell, as
    T2 compares a row (:func:`_compare`).
    """
    s, rows, cohorts = _claimants(tmp_path / "s")
    sec = None
    try:
        sp = _point(s, CLAIMANTS_POINT)
        _sweep_s(sp)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, cohorts, LAPSE_YEAR_1_AT_1),
                            name=_name("claimants"))
        for ref, value in SPLICED_REFS.items():
            setattr(sec.Projection, ref, value)
        table = rows.set_index("point_id")
        for d in CLAIMANTS_MTHS:
            label = _label(table, "derived", CLAIMANTS_POINT, d)
            p = _point(sec, label)
            held = cohorts[cohorts["point_id"] == label]
            assert p.policy_count() == 0.0 and p.waived_frac_init() == 0.0
            assert len(held) > 0 and (held["pols_if_ci_init"] > 0.0).all(), held
            assert p.pols_if(0) == p.pols_if_ci(0) == held["pols_if_ci_init"].sum()
            assert p.pols_death_ci(0) > 0.0 and p.claims(0, _code(p, "DEATH_CI")) > 0.0
            assert p.premiums(0) == 0.0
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


# The lives the cohorts-at-0 test takes its row's cohorts at, in all: the claimants-alone
# row of month 12, its cohorts scaled so that each residual of the count passes its
# unscaled tolerance (MANY_POLICIES).
COHORT_LIVES = 1e12


def test_the_count_checks_close_on_cohorts_carried_at_a_count_of_0(tmp_path):
    """The count checks' tolerances scale with the lives the cohorts hold, where the pre-CI
    count is 0 (JPLIB-SEC-PLAN.md §4, *Settled by WholeLife's E step*).

    A point counting no pre-CI policy carries its cohorts, and the residuals of the count,
    the two states, the decrement sum, the post-CI floor and the cash flows then round on
    the cohorts' lives, where ``max(policy_count(), 1)`` would be 1.  So each check's
    tolerance is scaled by the lives on the books at the valuation instant, the pre-CI
    policies and the cohorts', ``pols_on_books()``.  The claimants-alone row of
    :data:`CLAIMANTS_POINT` at month 12 (:func:`_claimants`), its cohorts' lives scaled to
    :data:`COHORT_LIVES` in all and its count left at 0, is read under
    :data:`SPLICED_REFS` on that table: every check closes, and each residual of the count
    exceeds its unscaled tolerance, ``roll_fwd_tol``, 1e-10, so the cohorts' lives in each
    scale are what close it.  The waived share needs no such test: it is a share of the
    pre-CI count, which holds no lives here.
    """
    s, rows, cohorts = _claimants(tmp_path / "s", months=(12,))
    _release_all(s)
    s.close()
    row = rows[rows["source_mth"] == 12]
    label = row["point_id"].iloc[0]
    held = cohorts[cohorts["point_id"] == label]
    lives = COHORT_LIVES / held["pols_if_ci_init"].sum()
    model = mx.read_model(_sec_inputs(tmp_path / "sec", row, held.assign(
        pols_if_ci_init=lives * held["pols_if_ci_init"]), LAPSE_YEAR_1_AT_1),
        name=_name("cohorts_at_0"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(model.Projection, ref, value)
        p = _point(model, label)
        assert p.policy_count() == 0.0 and p.pols_on_books() > COHORT_LIVES / 10
        for check in CHECK_CELLS:
            assert p.cells[check]() is True, check
        for resid in ("check_pols_roll_fwd_resid", "check_ci_state_roll_fwd_resid",
                      "check_decrement_sum_resid"):
            assert max(abs(p.cells[resid](t)) for t in range(p.proj_len())) > _unscaled(
                p, resid), resid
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
# rows.  The point_ids are the committed table's: 1 to 9 the twins of S's points; 10, the
# anchor cell at 13, its 감액 cohorts carried; 11, the 무해지 point at 98; 12, the anchor at
# 211; 13, at 240, 납입완료; 14, the loan point at 145, its draw behind it, and 15, at 425,
# each carrying its loan; 16, the 110% point at 840, its CI cover's end; 17, the point
# issued at 15 at 1,020, its CI cover's end; 18, the anchor in its last month; 19, the loan
# point issued 13 months on; 20, the loan point at 300 under a loan rate of 6%.  A {file}
# in a message is the table's filename: every case is read by one model, from a file of
# its own (the malformed fixture).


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


def _code_of(column, codes, points):
    return (f"{{file}}: {column} must be {' or '.join(codes)}; it is not at point_id "
            f"{points}")


def _menu(points):
    return (f"{{file}}: prem_term must be 0, 15, 20, 25 or 30, 5 or 10 on the 기본환급형 "
            f"alone, cv_floor_ratio 1, or run from issue to age 55, 60, 65, 70, 75 or "
            f"80; it is not at point_id {points}")


def _accel(points):
    return f"{{file}}: accel_rate must be 0.5 or 0.8; it is not at point_id {points}"


def _floor(points):
    return f"{{file}}: resid_floor_mult must be 1.05 or 1.1; it is not at point_id {points}"


def _not_yet(column, points):
    return (f"{{file}}: {column} must be 0 on a policy not yet in force, duration_mth 0 or "
            f"less; it is not at point_id {points}")


def _waived(points):
    return (f"{{file}}: waived_frac_init must be a number from 0 to 1; it is not at "
            f"point_id {points}")


def _no_waiver(points):
    return (f"{{file}}: waived_frac_init must be 0 where waiver_rate is 0, no policy "
            f"entering the waived subset; it is not at point_id {points}")


def _balance(points):
    return (f"{{file}}: loan_pp_init must be a number, zero or more; it is not at point_id "
            f"{points}")


def _no_balance(points):
    return (f"{{file}}: loan_pp_init must be 0 without the loan module, at or before the "
            f"draw's month-end, and on a no-surrender-value point whose draw fell inside "
            f"its premium term; it is not at point_id {points}")


# The floats one past the edges of the ranges, and the least float above 0.
_BELOW_0 = math.nextafter(0.0, -1.0)
_ABOVE_1 = math.nextafter(1.0, 2.0)
_LEAST = math.nextafter(0.0, 1.0)

# The columns a formula or a check reads, which Data refuses a table without, in its order.
READ_COLUMNS = ("policy_count", "duration_mth", "sex", "issue_age", "sum_assured",
                "prem_term", "premium_annual", "accel_rate", "cv_floor_ratio",
                "first_year_scope", "resid_floor_mult", "lapse_basis", "waiver_rate",
                "pol_loan_util", "pol_loan_year", "mort_adj", "ci_adj", "mort_ci_factor",
                "prem_int_rate", "i_loan", "waived_frac_init", "loan_pp_init")

MALFORMED = [
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in READ_COLUMNS],
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    ("a repeated point_id", lambda t: pd.concat([t, t.loc[[12]]]),
     "{file}: point_id [12] appears more than once"),
    ("a negative count", _set("policy_count", [10], -0.1), _count([10])),
    ("a count one float below 0", _set("policy_count", [12], math.nextafter(0.0, -1.0)),
     _count([12])),
    ("a blank count", _set("policy_count", [12], float("nan")), _count([12])),
    ("two bad counts", _set("policy_count", [10, 13], -1.0), _count([10, 13])),
    ("a text count", _set("policy_count", [14], "abc"), _count([14])),
    ("an infinite count", _set("policy_count", [14], float("inf")), _count([14])),
    ("a fractional duration", _set("duration_mth", [10], 13.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [10]"),
    ("a blank duration", _set("duration_mth", [19], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [19]"),
    ("a text duration", _set("duration_mth", [13], "x240"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [13]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 13], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10, 13]"),
    ("issued beyond the horizon", _set("duration_mth", [19], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [19]"),
    ("a blank sex", _set("sex", [3], float("nan")), _code_of("sex", ("M", "F"), [3])),
    ("a sex in lower case", _set("sex", [2], "f"), _code_of("sex", ("M", "F"), [2])),
    ("a first-year scope off its two", _set("first_year_scope", [4], "cancer"),
     _code_of("first_year_scope", ("breast", "all"), [4])),
    ("a lapse basis off its two", _set("lapse_basis", [8], "flat"),
     _code_of("lapse_basis", ("log_linear", "table"), [8])),
    ("a fractional issue age", _set("issue_age", [1], 40.5), _whole("issue_age", [1])),
    ("a text premium term", _set("prem_term", [12], "20y"), _whole("prem_term", [12])),
    ("a fractional loan year", _set("pol_loan_year", [14], 12.5),
     _whole("pol_loan_year", [14])),
    ("an issue age of 2**53", _set("issue_age", [5], 2.0 ** 53), _below("issue_age", [5])),
    ("a loan year past int64", _set("pol_loan_year", [7], 1e19),
     _below("pol_loan_year", [7])),
    ("a sum assured of 0", _set("sum_assured", [6], 0), _above_0("sum_assured", [6])),
    ("a blank premium", _set("premium_annual", [9], float("nan")),
     _above_0("premium_annual", [9])),
    ("an infinite premium", _set("premium_annual", [9], float("inf")),
     _above_0("premium_annual", [9])),
    ("a floor ratio above 1", _set("cv_floor_ratio", [3], 1.5),
     _share("cv_floor_ratio", [3])),
    ("a loan share one float above 1", _set("pol_loan_util", [7],
                                            math.nextafter(1.0, 2.0)),
     _share("pol_loan_util", [7])),
    ("a negative loan share", _set("pol_loan_util", [14], -0.5),
     _share("pol_loan_util", [14])),
    ("a waiver rate of 1", _set("waiver_rate", [1], 1.0),
     "{file}: waiver_rate must be a number from 0 to below 1; it is not at point_id [1]"),
    ("a negative waiver rate", _set("waiver_rate", [9], -0.0005),
     "{file}: waiver_rate must be a number from 0 to below 1; it is not at point_id [9]"),
    *[(f"a negative {column}", _set(column, [9], -0.5), _zero_or_more(column, [9]))
      for column in ("mort_adj", "ci_adj", "mort_ci_factor", "prem_int_rate", "i_loan")],
    ("an infinite mortality factor", _set("mort_adj", [9], float("inf")),
     _zero_or_more("mort_adj", [9])),
    ("a blank loan rate", _set("i_loan", [20], float("nan")),
     _zero_or_more("i_loan", [20])),
    ("a premium term of 12 years", _set("prem_term", [1], 12), _menu([1])),
    ("a 10-year term on the 저해지 form", _set("prem_term", [1], 10), _menu([1])),
    ("a 세납 term to 63", _set("prem_term", [2], 23), _menu([2])),
    ("an acceleration of 60%", _set("accel_rate", [3], 0.6), _accel([3])),
    ("a blank acceleration", _set("accel_rate", [3], float("nan")), _accel([3])),
    ("a floor of 1.2", _set("resid_floor_mult", [9], 1.2), _floor([9])),
    ("a negative loan year", _set("pol_loan_year", [7], -1),
     "{file}: pol_loan_year must be 0 or more; it is not at point_id [7]"),
    ("a waived share on a point not yet in force", _set("waived_frac_init", [19], 0.1),
     _not_yet("waived_frac_init", [19])),
    ("a loan on a twin", _set("loan_pp_init", [7], 5.0), _not_yet("loan_pp_init", [7])),
    ("a waived share above 1", _set("waived_frac_init", [13], 1.5), _waived([13])),
    ("a blank waived share", _set("waived_frac_init", [13], float("nan")), _waived([13])),
    ("a waived share without the waiver", _set("waiver_rate", [13], 0.0), _no_waiver([13])),
    ("a negative loan balance", _set("loan_pp_init", [15], -1.0), _balance([15])),
    ("an infinite loan balance", _set("loan_pp_init", [15], float("inf")), _balance([15])),
    ("a loan balance without the module", _set("loan_pp_init", [10], 1000.0),
     _no_balance([10])),
    ("a loan balance before the draw", _then(_set("pol_loan_year", [15], 36),
                                             _set("pol_loan_util", [15], 0.5)),
     _no_balance([15])),
    ("a loan balance on a 무해지 draw inside 납입기간",
     _then(_set("pol_loan_util", [11], 0.5), _set("pol_loan_year", [11], 5),
           _set("loan_pp_init", [11], 1000.0)), _no_balance([11])),
    # Each range one float past its edge, as pandas' default parser reads each back
    # exactly, the edge itself accepted in the edges test (JPLIB-SEC-PLAN.md §4, *Settled
    # by Medical's E step*; M3's review, finding 6); and the int columns at 2**53 and a
    # negative term whose age it runs to is on the menu (findings 5 and 12).
    ("a floor ratio one float below 0", _set("cv_floor_ratio", [3], _BELOW_0),
     _share("cv_floor_ratio", [3])),
    ("a floor ratio one float above 1", _set("cv_floor_ratio", [3], _ABOVE_1),
     _share("cv_floor_ratio", [3])),
    ("a loan share one float below 0", _set("pol_loan_util", [14], _BELOW_0),
     _share("pol_loan_util", [14])),
    ("a waiver rate one float below 0", _set("waiver_rate", [9], _BELOW_0),
     "{file}: waiver_rate must be a number from 0 to below 1; it is not at point_id [9]"),
    *[(f"{column} one float below 0", _set(column, [9], _BELOW_0),
       _zero_or_more(column, [9]))
      for column in ("mort_adj", "ci_adj", "mort_ci_factor", "prem_int_rate", "i_loan")],
    ("a premium of 0", _set("premium_annual", [9], 0.0), _above_0("premium_annual", [9])),
    ("a waived share one float above 1", _set("waived_frac_init", [13], _ABOVE_1),
     _waived([13])),
    ("a waived share one float below 0", _set("waived_frac_init", [13], _BELOW_0),
     _waived([13])),
    ("the least waived share without the waiver",
     _then(_set("waiver_rate", [13], 0.0), _set("waived_frac_init", [13], _LEAST)),
     _no_waiver([13])),
    ("a loan balance one float below 0", _set("loan_pp_init", [15], _BELOW_0),
     _balance([15])),
    ("the least loan balance without the module", _set("loan_pp_init", [10], _LEAST),
     _no_balance([10])),
    ("a loan balance on a 무해지 draw a year before 납입완료",
     _then(_set("duration_mth", [11], 239), _set("pol_loan_util", [11], 0.5),
           _set("pol_loan_year", [11], 19), _set("loan_pp_init", [11], 1000.0)),
     _no_balance([11])),
    ("a loan balance on a 무해지 전기납 point",
     _then(_set("prem_term", [11], 0), _set("pol_loan_util", [11], 0.5),
           _set("pol_loan_year", [11], 5), _set("loan_pp_init", [11], 1000.0)),
     _no_balance([11])),
    # Rule 17's edges: the balance at the draw's month-end itself, the draw month 0's event;
    # and each condition of the loan module alone, a share drawn in year 0 and a year drawn
    # at a share of 0 (M5's review, finding 5).
    ("a loan balance at the draw's month-end", _set("duration_mth", [14], 144),
     _no_balance([14])),
    ("a loan balance from a share drawn in year 0",
     _then(_set("pol_loan_util", [10], 0.5), _set("loan_pp_init", [10], 1000.0)),
     _no_balance([10])),
    ("a loan balance from a year drawn at a share of 0", _set("pol_loan_util", [14], 0.0),
     _no_balance([14])),
    ("a premium term of 2**53", _set("prem_term", [12], 2.0 ** 53),
     _below("prem_term", [12])),
    ("a loan year of 2**53", _set("pol_loan_year", [7], 2.0 ** 53),
     _below("pol_loan_year", [7])),
    ("a negative term to age 55", _set("prem_term", [6], -5), _menu([6])),
    # Data's rules are held in their order: each row breaks two rules and is named by the
    # first, one row for each two rules in turn.
    ("no loan balance column and a repeated point_id (rules 1, 2)",
     _then(_drop("loan_pp_init"), lambda t: pd.concat([t, t.loc[[12]]])),
     "{file} has no loan_pp_init column"),
    ("a repeated point_id and a negative count (rules 2, 3)",
     _then(lambda t: pd.concat([t, t.loc[[12]]]), _set("policy_count", [10], -1.0)),
     "{file}: point_id [12] appears more than once"),
    ("a fractional duration and one past the horizon (rules 4, 5)",
     _then(_set("duration_mth", [12], 1.5), _set("duration_mth", [19], -121)),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    ("a duration past the horizon and a bad sex (rules 5, 6)",
     _then(_set("duration_mth", [19], -121), _set("sex", [19], "X")),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [19]"),
    ("a negative factor and a negative 예정이율 (rules 10, 11)",
     _then(_set("mort_adj", [6], -1.0), _set("prem_int_rate", [7], -1.0)),
     _zero_or_more("mort_adj", [6])),
    ("a negative 예정이율 and a term off the menu (rules 11, 12)",
     _then(_set("prem_int_rate", [6], -1.0), _set("prem_term", [6], 12)),
     _zero_or_more("prem_int_rate", [6])),
    ("a negative loan year and a waived share not yet in force (rules 14, 15)",
     _then(_set("pol_loan_year", [19], -1), _set("waived_frac_init", [19], 0.1)),
     "{file}: pol_loan_year must be 0 or more; it is not at point_id [19]"),
    ("a waived share above 1 not yet in force (rules 15, 16)",
     _set("waived_frac_init", [19], 1.5), _not_yet("waived_frac_init", [19])),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [12], -1.0), _set("duration_mth", [12], 1.5)),
     _count([12])),
    ("a fractional duration and a bad sex (rules 4, 6)",
     _then(_set("duration_mth", [12], 1.5), _set("sex", [12], "X")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    ("a bad sex and a fractional age (rules 6, 7)",
     _then(_set("sex", [5], "X"), _set("issue_age", [5], 15.5)),
     _code_of("sex", ("M", "F"), [5])),
    ("a fractional age and a cover of 0 (rules 7, 8)",
     _then(_set("issue_age", [5], 15.5), _set("sum_assured", [5], 0)),
     _whole("issue_age", [5])),
    ("a cover of 0 and a floor ratio of 2 (rules 8, 9)",
     _then(_set("sum_assured", [6], 0), _set("cv_floor_ratio", [6], 2.0)),
     _above_0("sum_assured", [6])),
    ("a floor ratio of 2 and a negative factor (rules 9, 10)",
     _then(_set("cv_floor_ratio", [6], 2.0), _set("mort_adj", [6], -1.0)),
     _share("cv_floor_ratio", [6])),
    ("a negative factor and a term off the menu (rules 10, 12)",
     _then(_set("mort_adj", [6], -1.0), _set("prem_term", [6], 12)),
     _zero_or_more("mort_adj", [6])),
    ("a term off the menu and an acceleration off it (rules 12, 13)",
     _then(_set("prem_term", [6], 12), _set("accel_rate", [6], 0.6)), _menu([6])),
    ("an acceleration off the menu and a negative loan year (rules 13, 14)",
     _then(_set("accel_rate", [6], 0.6), _set("pol_loan_year", [6], -1)), _accel([6])),
    ("a waived share above 1 and a balance without the loan (rules 16, 17)",
     _then(_set("waived_frac_init", [10], 1.5), _set("loan_pp_init", [10], 1000.0)),
     _waived([10])),
]


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 120 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(120, 100, -1))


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


# Each malformed companion is the committed one with one fault, on the committed table.
# The lines are the file's, the header line 1: the committed companion holds point 10's
# cohorts on lines 2 to 24, its 감액 cohorts first, labels 3 to 12, then its full ones, 1 to
# 13; point 11's on 25 to 122, and so on, point 20's ending on line 3,373; a row appended is
# on line 3,374 (_cohort_lines asserts the layout).
def _lines(edit_rows):
    """An edit of the companion by ``edit_rows(table)``, on a default index."""
    return lambda table: edit_rows(table.copy()).reset_index(drop=True)


def _cell(row, column, value):
    """An edit of the companion that writes ``value`` into ``column`` at its ``row``."""
    def edit(table):
        cells = table[column].astype(object)
        cells.iloc[row] = value
        return table.assign(**{column: cells})
    return _lines(edit)


def _extra(**row):
    """An edit of the companion that appends a row of its own."""
    return _lines(lambda table: pd.concat([table, pd.DataFrame([row])]))


APPENDED = 3374
WHOLE = f"{COHORTS}: {{}} must be a whole number; it is not on line "
LABEL_RANGE = (f"{COHORTS}: s must be from 1 to its point's duration_mth, a cohort formed "
               f"before the valuation date; it is not on line ")
FIRST_YEAR = (f"{COHORTS}: a 감액 cohort, reduced 1, is formed in the first policy year, s "
              f"at most 12; it is not on line ")
LIVES = f"{COHORTS}: pols_if_ci_init must be a number above 0; it is not on line "
NOMINAL = f"{COHORTS}: resid_nominal_pp_init must be a number above 0; it is not on line "

MALFORMED_COHORTS = [
    *[(f"no {column} column", _lines(lambda t, c=column: t.drop(columns=c)),
       f"{COHORTS} has no {column} column") for column in COHORT_COLUMNS],
    ("a fractional point_id", _cell(0, "point_id", 10.5), WHOLE.format("point_id") + "[2]"),
    ("a text label", _cell(2, "s", "five"), WHOLE.format("s") + "[4]"),
    ("a blank label", _cell(7, "s", float("nan")), WHOLE.format("s") + "[9]"),
    ("a flag of 0.5", _cell(1, "reduced", 0.5), WHOLE.format("reduced") + "[3]"),
    ("a label past int64", _cell(1, "s", 1e19),
     f"{COHORTS}: s must be below 2**53 in size; it is not on line [3]"),
    # Each int64 key of a companion is held below 2**53 at the bound itself
    # (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ("a label of 2**53", _cell(1, "s", 2.0 ** 53),
     f"{COHORTS}: s must be below 2**53 in size; it is not on line [3]"),
    ("a point_id of 2**53 in the companion", _cell(2, "point_id", 2.0 ** 53),
     f"{COHORTS}: point_id must be below 2**53 in size; it is not on line [4]"),
    ("a point the table lacks", _extra(point_id=99, s=1, reduced=0, pols_if_ci_init=0.1,
                                       resid_nominal_pp_init=1.0),
     f"{COHORTS}: point_id [99] on line [{APPENDED}] is no point of {TABLE}"),
    ("a cohort twice", _extra(point_id=10, s=3, reduced=1, pols_if_ci_init=0.1,
                              resid_nominal_pp_init=1.0),
     f"{COHORTS}: each point_id, s and reduced must have one row; point_id 10 s 3 reduced "
     f"1 is on line [2, {APPENDED}]"),
    ("a flag of 2", _cell(0, "reduced", 2), f"{COHORTS}: reduced must be 0 or 1; it is not "
                                            f"on line [2]"),
    ("a label of 0", _cell(0, "s", 0), LABEL_RANGE + "[2]"),
    ("a label past the valuation date", _extra(point_id=10, s=14, reduced=0,
                                               pols_if_ci_init=0.1,
                                               resid_nominal_pp_init=1.0),
     LABEL_RANGE + f"[{APPENDED}]"),
    ("a cohort of a point not yet in force", _extra(point_id=19, s=1, reduced=0,
                                                    pols_if_ci_init=0.1,
                                                    resid_nominal_pp_init=1.0),
     LABEL_RANGE + f"[{APPENDED}]"),
    ("a cohort of a twin issued at the valuation date",
     _extra(point_id=1, s=1, reduced=0, pols_if_ci_init=0.1, resid_nominal_pp_init=1.0),
     LABEL_RANGE + f"[{APPENDED}]"),
    ("a 감액 cohort past the first year", _extra(point_id=11, s=13, reduced=1,
                                                pols_if_ci_init=0.1,
                                                resid_nominal_pp_init=1.0),
     FIRST_YEAR + f"[{APPENDED}]"),
    ("a cohort of no lives", _cell(4, "pols_if_ci_init", 0.0), LIVES + "[6]"),
    ("lives one float below 0", _cell(4, "pols_if_ci_init", math.nextafter(0.0, -1.0)),
     LIVES + "[6]"),
    ("blank lives", _cell(9, "pols_if_ci_init", float("nan")), LIVES + "[11]"),
    ("infinite lives", _cell(3, "pols_if_ci_init", float("inf")), LIVES + "[5]"),
    ("text lives", _cell(40, "pols_if_ci_init", "many"), LIVES + "[42]"),
    ("a nominal of 0", _cell(5, "resid_nominal_pp_init", 0.0), NOMINAL + "[7]"),
    ("a nominal one float below 0", _cell(5, "resid_nominal_pp_init", _BELOW_0),
     NOMINAL + "[7]"),
    ("a flag of 2**53", _cell(1, "reduced", 2.0 ** 53),
     f"{COHORTS}: reduced must be below 2**53 in size; it is not on line [3]"),
    ("a blank nominal", _cell(5, "resid_nominal_pp_init", float("nan")), NOMINAL + "[7]"),
    ("an infinite nominal", _cell(5, "resid_nominal_pp_init", float("inf")),
     NOMINAL + "[7]"),
    # Data's rules are held in their order: a label of 0 on a point the table lacks is
    # named by the point (rule 3), a cohort twice past its point's months by the repeat
    # (rule 4), a flag of 2 at a label of 0 by the flag (rule 5), a label of 0 with no
    # lives by the label (rule 6), and no lives with a nominal of 0 by the lives (rule 7).
    ("no nominal column and a fractional label (rules 1, 2)",
     _then(_cell(0, "s", 1.5), _lines(lambda t: t.drop(columns="resid_nominal_pp_init"))),
     f"{COHORTS} has no resid_nominal_pp_init column"),
    ("a fractional label on a point the table lacks (rules 2, 3)",
     _extra(point_id=99, s=1.5, reduced=0, pols_if_ci_init=0.1, resid_nominal_pp_init=1.0),
     WHOLE.format("s") + f"[{APPENDED}]"),
    ("a point the table lacks, twice (rules 3, 4)",
     _then(*[_extra(point_id=99, s=1, reduced=0, pols_if_ci_init=0.1,
                    resid_nominal_pp_init=1.0)] * 2),
     f"{COHORTS}: point_id [99] on line [{APPENDED}, {APPENDED + 1}] is no point of "
     f"{TABLE}"),
    ("a flag of 2, twice (rules 4, 5)",
     _then(*[_extra(point_id=10, s=3, reduced=2, pols_if_ci_init=0.1,
                    resid_nominal_pp_init=1.0)] * 2),
     f"{COHORTS}: each point_id, s and reduced must have one row; point_id 10 s 3 reduced "
     f"2 is on line [{APPENDED}, {APPENDED + 1}]"),
    ("a label of 0 on a point the table lacks (rules 3, 6)",
     _extra(point_id=99, s=0, reduced=0, pols_if_ci_init=0.1, resid_nominal_pp_init=1.0),
     f"{COHORTS}: point_id [99] on line [{APPENDED}] is no point of {TABLE}"),
    ("a cohort twice past its point's months (rules 4, 6)",
     _then(_extra(point_id=10, s=14, reduced=0, pols_if_ci_init=0.1,
                  resid_nominal_pp_init=1.0),
           _extra(point_id=10, s=14, reduced=0, pols_if_ci_init=0.1,
                  resid_nominal_pp_init=1.0)),
     f"{COHORTS}: each point_id, s and reduced must have one row; point_id 10 s 14 reduced "
     f"0 is on line [{APPENDED}, {APPENDED + 1}]"),
    ("a flag of 2 at a label of 0 (rules 5, 6)",
     _then(_cell(0, "reduced", 2), _cell(0, "s", 0)),
     f"{COHORTS}: reduced must be 0 or 1; it is not on line [2]"),
    ("a label of 0 with no lives (rules 6, 7)",
     _then(_cell(0, "s", 0), _cell(0, "pols_if_ci_init", 0.0)), LABEL_RANGE + "[2]"),
    ("no lives at a nominal of 0 (rules 7, 8)",
     _then(_cell(0, "pols_if_ci_init", 0.0), _cell(0, "resid_nominal_pp_init", 0.0)),
     LIVES + "[2]"),
]


def test_the_committed_companion_is_laid_out_as_the_cases_read_it():
    """The committed companion holds the lines :data:`MALFORMED_COHORTS` names: point 10's
    cohorts first, its 감액 cohorts labelled 3 to 12 on lines 2 to 11 and its full ones
    labelled 1 to 13 on lines 12 to 24, and 3,372 rows in all, so that a row appended is on
    line :data:`APPENDED`.  A regenerated companion that moved them would point the cases
    at other rows; T6 holds the file to the generator."""
    cohorts = _committed_cohorts()
    assert list(cohorts.columns) == list(COHORT_COLUMNS)
    assert len(cohorts) + 2 == APPENDED
    first = cohorts[cohorts["point_id"] == 10]
    assert list(first.index) == list(range(23))
    assert list(first["reduced"]) == [1] * 10 + [0] * 13
    assert list(first["s"]) == [*range(3, 13), *range(1, 14)]
    assert cohorts.loc[40, "point_id"] == 11


@pytest.mark.parametrize("case, edit, message", MALFORMED_COHORTS,
                         ids=[c[0] for c in MALFORMED_COHORTS])
def test_a_malformed_companion_is_refused_naming_its_line(tmp_path, case, edit, message):
    """``Data.ci_cohorts()`` refuses the companion, naming the fault and its lines, and so
    does a projection of a point in force, which asks it first (D6, D8, T5)."""
    model = _read_edited(tmp_path, lambda t: t, edit)
    try:
        _refused(model.Data.ci_cohorts, message)
        _refused(_row(model, "derived", 1, 13).result_cf, message)
    finally:
        _release_all(model)
        model.close()


def test_a_companion_read_in_another_order_is_put_in_s_s(tmp_path):
    """The companion's rows are put in ``CI_KR_S``'s order, whatever order the file holds
    them in (KRLIB-SEC-PLAN.md §6.3, *Decided* 1).

    A cohort's sums, the payable residual and the post-CI deaths under a loan, round in the
    order they add, and ``CI_KR_S`` adds its 감액 cohorts first, then its full ones, each by
    its label.  So ``Data.ci_cohorts()`` sorts the rows so, and numbers each point's from 1:
    the committed companion with its lines shuffled, each line's text as committed, reads
    as the committed one, index for index, the anchor at 13 holding its ten 감액 cohorts,
    labelled 3 to 12, as its cohorts 1 to 10 and its full ones, 1 to 13, after them, as
    ``CI_KR_S``'s ``ci_cohort_ids`` lists them; and every point's ``result_cf`` is the
    committed model's, bit for bit, on :data:`KEYED_POINTS`.
    """
    folder = _sec_inputs(tmp_path, _committed())
    lines = (model_path(SEC).parent / COHORTS).read_text(encoding="utf-8").splitlines()
    body = lines[1:]
    order = np.random.default_rng(5).permutation(len(body))
    assert list(order) != list(range(len(body)))
    (folder.parent / COHORTS).write_text(
        "\n".join([lines[0], *(body[i] for i in order)]) + "\n", encoding="utf-8")
    model = mx.read_model(folder, name=_name("shuffled"))
    shipped = mx.read_model(model_path(SEC), name=_name("unshuffled"))
    try:
        assert model.Data.ci_cohorts().equals(shipped.Data.ci_cohorts())
        held = model.Data.ci_cohorts().loc[_label(_committed(), "derived", 1, 13)]
        assert list(held.index) == list(range(1, 24))
        assert list(held["reduced"]) == [1] * 10 + [0] * 13
        assert list(held["s"]) == [*range(3, 13), *range(1, 14)]
        for label in KEYED_POINTS:
            assert frame_mismatches(_point(shipped, label).result_cf(),
                                    _point(model, label).result_cf(), rtol=0,
                                    atol=0) == [], label
    finally:
        for each in (model, shipped):
            _release_all(each)
            each.close()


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
        model.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    With ``check=False`` the finished process is returned instead, whatever its exit code,
    for a test that expects the runner to fail.  The runner writes UTF-8 on every
    platform, as the harness's own runs do: a pipe on Windows takes the ANSI code page
    otherwise, which writes a refusal's Korean as backslash escapes no message test finds.
    """
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
                          timeout=900,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point whose cover has ended has no frame, and ``proj_len()`` refuses it by name.

    The anchor cell in its last covered month is moved on to ``duration_mth`` 852, the
    month its cover ends, the terminal age's year run out.  That is a rule of the product,
    not of the table: it needs the frame the point's own columns and the mortality table
    give, read where the frame is defined, so the table reads, and the point is refused on
    its first projection, rather than projecting nothing.  A loop over the block would meet
    the point only when it reached it, after projecting the points before it, so
    ``run_sec.py --block``, run beside the table, asks every point for its frame first: it
    fails naming the point, and prints nothing but its header before.
    """
    moved = _label(_committed(), "derived", 1, 851)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 852))
    message = (f"point_id {moved}: duration_mth 852 is at or past the end of cover, policy "
               f"month 852")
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
# CI_KR_S does, so each reads.  product-spec.md writes issue ages from 15 to 60 and cover
# from 10,000,000 to 200,000,000 won, and the compiled caches will be sized from them and
# from the terminal age, 110; each bound is refused just outside it here, and accepted at
# it in the edges test.  And each bound, moved past a committed twin, refuses it, which at
# the shipped bound projects its frame: the Reference is what refuses it.  Point 1 is the
# anchor cell, issued at 40; point 5 the point issued at 15 at the floor of cover; point 6
# the point issued at 60 at the largest cover; point 7 the loan point.  A premium term or a
# loan that the cover does not reach is held on a point issued past the contract's ages,
# the age bound raised to reach it.  A payment term, an acceleration rate or a floor off
# the menus is Data's, in MALFORMED.
def _mort_from(sex, age):
    """The rows of ``sex`` from ``age`` on, to the table's last."""
    return lambda t: (t["sex"] == sex) & (t["age"] >= age)


# The male table at a rate of 1 from 99, so that its terminal age falls where CI cover ends,
# at the 100세 계약해당일 of a point issued at 40, and from 100, a year past it.
FROM_99 = {MORT: _written("mort_rate", 1.0, _mort_from("M", 99))}
FROM_100 = {MORT: _written("mort_rate", 1.0, _mort_from("M", 100))}


def _ci_cover_past(point, cover_age, omega):
    return (f"point_id {point}: CI cover, to ci_cover_end_age, {cover_age}, does not end "
            f"before cover does, at the mortality table's terminal age for the point's sex, "
            f"{omega}: the accelerations of cover's last month would enter the post-CI count "
            f"past the frame")


def _lent_nothing(point, balance, draw):
    return (f"point_id {point}: loan_pp_init, {balance}, is carried from the draw at policy "
            f"month-end {draw}, which lent nothing, the payable value there being 0")


def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _cover_bounds(point, cover, low, high):
    return (f"point_id {point}: the sum assured, {cover}, is outside sum_assured_min to "
            f"sum_assured_max, {low} to {high}")


def _omega(point, bound):
    return (f"point_id {point}: mort_table.csv's terminal age for the point's sex, 110, is "
            f"past omega_age_max, {bound}")


NOT_ISSUED = [
    ("an issue age of 14", _set("issue_age", [5], 14), {}, 5, _age_bounds(5, 14, 15, 60),
     None),
    ("an issue age of 61", _set("issue_age", [6], 61), {}, 6, _age_bounds(6, 61, 15, 60),
     None),
    ("an issue age below a bound raised to 41", None, {"issue_age_min": 41}, 1,
     _age_bounds(1, 40, 41, 60), 852),
    ("an issue age above a bound lowered to 59", None, {"issue_age_max": 59}, 6,
     _age_bounds(6, 60, 15, 59), 612),
    ("a sum assured of 9,000,000", _set("sum_assured", [5], 9000000), {}, 5,
     _cover_bounds(5, 9000000.0, 10000000.0, 200000000.0), None),
    ("a sum assured of 201,000,000", _set("sum_assured", [6], 201000000), {}, 6,
     _cover_bounds(6, 201000000.0, 10000000.0, 200000000.0), None),
    ("a sum assured below a bound raised to 20,000,000", None,
     {"sum_assured_min": 20000000.0}, 5,
     _cover_bounds(5, 10000000.0, 20000000.0, 200000000.0), 1152),
    ("a sum assured above a bound lowered to 190,000,000", None,
     {"sum_assured_max": 190000000.0}, 6,
     _cover_bounds(6, 200000000.0, 10000000.0, 190000000.0), 612),
    ("a terminal age past a bound lowered to 109", None, {"omega_age_max": 109}, 1,
     _omega(1, 109), 852),
    # Each age bound written as a float too, which a message prints as an int either way:
    # a refusal printing a bound as set would print 41.0 here, and 41 above.  And each
    # cover bound written as an int, which a message prints as the float a compiled model
    # holds.
    ("an issue age below a bound raised to 41, written as a float", None,
     {"issue_age_min": 41.0}, 1, _age_bounds(1, 40, 41, 60), 852),
    ("an issue age above a bound lowered to 59, written as a float", None,
     {"issue_age_max": 59.0}, 6, _age_bounds(6, 60, 15, 59), 612),
    ("a terminal age past a bound lowered to 109, written as a float", None,
     {"omega_age_max": 109.0}, 1, _omega(1, 109), 852),
    ("a sum assured below a bound raised to 20,000,000, written as an int", None,
     {"sum_assured_min": 20000000}, 5,
     _cover_bounds(5, 10000000.0, 20000000.0, 200000000.0), 1152),
    ("a sum assured above a bound lowered to 190,000,000, written as an int", None,
     {"sum_assured_max": 190000000}, 6,
     _cover_bounds(6, 200000000.0, 10000000.0, 190000000.0), 612),
    # Each cover bound moved one float past a twin's cover refuses it (M3's review, finding
    # 6), as the bound at the cover accepts it.
    ("a sum assured one float below a bound raised past it", None,
     {"sum_assured_min": math.nextafter(1e7, math.inf)}, 5,
     _cover_bounds(5, 10000000.0, math.nextafter(1e7, math.inf), 200000000.0), 1152),
    ("a sum assured one float above a bound lowered past it", None,
     {"sum_assured_max": math.nextafter(2e8, 0.0)}, 6,
     _cover_bounds(6, 200000000.0, 10000000.0, math.nextafter(2e8, 0.0)), 612),
    # CI_KR_S charges a premium term past cover for life, and projects a loan past cover as
    # none.
    ("a premium term past cover", _then(_set("issue_age", [1], 85),
                                        _set("prem_term", [1], 30)),
     {"issue_age_max": 100}, 1,
     "point_id 1: the premium term, 30 years, does not end before cover does, at policy "
     "month 312", None),
    ("a loan drawn past cover", _then(_set("issue_age", [7], 107),
                                      _set("prem_term", [7], 0)),
     {"issue_age_max": 110}, 7,
     "point_id 7: the loan is drawn at policy month-end 144, past cover, which ends at "
     "policy month 48", None),
    # Each at its edge: a 납입기간 ending with cover, from 81 on 30 years, and a loan drawn at
    # the end of cover, from 107 at year 4, each refused where a year before projects
    # (test_the_frames_last_bounds_are_held_at_their_edges; M5's review, finding 5).
    ("a premium term ending with cover", _then(_set("issue_age", [1], 81),
                                               _set("prem_term", [1], 30)),
     {"issue_age_max": 100}, 1,
     "point_id 1: the premium term, 30 years, does not end before cover does, at policy "
     "month 360", None),
    ("a loan drawn at the end of cover", _then(_set("issue_age", [7], 107),
                                               _set("prem_term", [7], 0),
                                               _set("pol_loan_year", [7], 4)),
     {"issue_age_max": 110}, 7,
     "point_id 7: the loan is drawn at policy month-end 48, past cover, which ends at "
     "policy month 48", None),
    # A balance carried from a draw that lent nothing: the anchor drawing half its room at
    # year 1, where the 해약공제 still exceeds the account and the payable value is 0, at
    # ₩1,000,000 and at the float above a won, each refused, a won itself projecting (M5's
    # review, finding 1).
    ("a balance from a draw that lent nothing",
     _then(_set("pol_loan_util", [10], 0.5), _set("pol_loan_year", [10], 1),
           _set("loan_pp_init", [10], 1000000.0)), {}, 10,
     _lent_nothing(10, "1000000.00", 12), None),
    ("a balance one float above a won from a draw that lent nothing",
     _then(_set("pol_loan_util", [10], 0.5), _set("pol_loan_year", [10], 1),
           _set("loan_pp_init", [10], math.nextafter(1.0, 2.0))), {}, 10,
     _lent_nothing(10, "1.00", 12), None),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.3).

    ``CI_KR_S`` enforces none of the product's bounds: an issue age below the tables' first
    raises ``KeyError`` at its first rate, and a sum assured of 0 projects, every check
    True.  The contract does not write them, and the compiled model's caches will be sized
    from the contract: a cover of at most 96 years from issue age 15 to the terminal age,
    110, and the horizon.  So the frame refuses such a point, naming it, as it refuses a
    point past its cover, and every report with it (:data:`NOT_ISSUED`): each value just
    past a bound, and each bound moved past a committed twin, which projects at the shipped
    bound, on a model read afresh.  A bound off by one, or a refusal lost, lets a point
    through.  The table reads either way.  Each message is asserted whole, so that a bound
    printed as set, ``41.0`` where the message ends ``41``, fails, as a substring would not
    (JPLIB-SEC-PLAN.md §4).  Every Reference is set on a model just read, before its
    projection computes anything (K7).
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


# proj_len()'s refusals held in their order, as its docstring lists them: each row sets at
# fault the input of one refusal and of the next after it, and is refused by the first
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*; M3's review, finding 7; M5's,
# finding 4), as (case, the table's edit, the References set, the point, the message, and
# the companion's edit and the tables' edits, if any), one row at each boundary of the
# docstring's list: the References not finite, the issue age, the sum assured, the terminal
# age, past cover, the References' domains, a 납입기간, a CI cover and a loan past cover, the
# loan's cap, a balance from a draw that lent nothing, the first-year factor, the breast
# share, the log-linear curve, the post-CI surrender, the post-CI mortality, a cohort past
# CI cover and a cohort CI_KR_S leaves empty.  Point 1 is the anchor, issued at 40 and
# moved to 85 where its premium term must pass cover; point 2 the female anchor; point 5
# issued at 15; point 6 at 60; point 7 the loan point; point 10 the anchor at 13; point 14
# the loan point at 145, past its draw, carrying a balance and first-year cohorts, which
# read the first year's References; point 18 the anchor in its last month.  A few rows
# span several boundaries, as the review found them.
REFUSAL_ORDER = [
    ("a bound not finite and an issue age past it", _set("issue_age", [6], 61),
     {"issue_age_max": -math.inf}, 6,
     "point_id 6: issue_age_max must be a finite number, not -inf"),
    ("an issue age below its bound and a cover below its",
     _then(_set("issue_age", [5], 14), _set("sum_assured", [5], 9000000)), {}, 5,
     _age_bounds(5, 14, 15, 60)),
    ("a cover below its bound and a terminal age past omega_age_max",
     _set("sum_assured", [5], 9000000), {"omega_age_max": 109}, 5,
     _cover_bounds(5, 9000000.0, 10000000.0, 200000000.0)),
    ("an issue age below its bound and a terminal age past omega_age_max",
     _set("issue_age", [5], 14), {"omega_age_max": 109}, 5, _age_bounds(5, 14, 15, 60)),
    ("a terminal age past omega_age_max and a point past its cover",
     _set("duration_mth", [18], 852), {"omega_age_max": 109}, 18, _omega(18, 109)),
    ("a point past its cover and a Reference off its domain",
     _set("duration_mth", [18], 852), {"surr_chg_years_cap": -1}, 18,
     "point_id 18: duration_mth 852 is at or past the end of cover, policy month 852"),
    ("a Reference off its domain and a premium term past cover",
     _then(_set("issue_age", [1], 85), _set("prem_term", [1], 30)),
     {"issue_age_max": 100, "surr_chg_years_cap": -1}, 1,
     "point_id 1: surr_chg_years_cap must be a whole number of years, 0 or more, not -1.0"),
    ("a premium term past cover and a CI cover past it",
     _then(_set("issue_age", [1], 85), _set("prem_term", [1], 30)),
     {"issue_age_max": 100}, 1,
     "point_id 1: the premium term, 30 years, does not end before cover does, at policy "
     "month 180", None, FROM_99),
    ("a CI cover past cover and a loan drawn past it",
     _then(_set("issue_age", [7], 88), _set("prem_term", [7], 0)),
     {"issue_age_max": 100}, 7, _ci_cover_past(7, 100, 99), None, FROM_99),
    ("a premium term past cover and a loan drawn past it",
     _then(_set("issue_age", [7], 85), _set("prem_term", [7], 30),
           _set("pol_loan_year", [7], 30)),
     {"issue_age_max": 100}, 7,
     "point_id 7: the premium term, 30 years, does not end before cover does, at policy "
     "month 312"),
    ("a loan drawn past cover and a loan cap past 1",
     _then(_set("issue_age", [7], 107), _set("prem_term", [7], 0)),
     {"issue_age_max": 110, "loan_cap_rate": 1.5}, 7,
     "point_id 7: the loan is drawn at policy month-end 144, past cover, which ends at "
     "policy month 48"),
    ("a premium term past cover and a loan cap past 1",
     _then(_set("issue_age", [7], 85), _set("prem_term", [7], 30)),
     {"issue_age_max": 100, "loan_cap_rate": 1.5}, 7,
     "point_id 7: the premium term, 30 years, does not end before cover does, at policy "
     "month 312"),
    ("a loan cap past 1 and a balance from a draw that lent nothing",
     _then(_set("pol_loan_util", [10], 0.5), _set("pol_loan_year", [10], 1),
           _set("loan_pp_init", [10], 1000000.0)),
     {"loan_cap_rate": 1.5}, 10,
     "point_id 10: loan_cap_rate must be a number from 0 to 1, not 1.5"),
    ("a loan cap past 1 and a first-year factor past 1", None,
     {"loan_cap_rate": 1.5, "first_year_factor": 1.5}, 7,
     "point_id 7: loan_cap_rate must be a number from 0 to 1, not 1.5"),
    ("a balance from a draw that lent nothing and a first-year factor past 1",
     _set("pol_loan_year", [14], 1), {"first_year_factor": 1.5}, 14,
     _lent_nothing(14, f"{_committed().loc[14, 'loan_pp_init']:.2f}", 12)),
    ("a loan cap past 1 and the post-CI surrender reaching 1", None,
     {"loan_cap_rate": 1.5, "lapse_ci_factor": 126}, 7,
     "point_id 7: loan_cap_rate must be a number from 0 to 1, not 1.5"),
    ("a first-year factor past 1 and a breast share past 1", None,
     {"first_year_factor": 1.5, "breast_share_f": 1.5}, 2,
     "point_id 2: first_year_factor must be a number from 0 to 1, not 1.5"),
    ("a breast share past 1 and a log-linear first rate past 1", None,
     {"breast_share_f": 1.5, "lapse_ll_first": 2}, 2,
     "point_id 2: breast_share_f must be a number from 0 to 1, not 1.5"),
    ("a log-linear first rate past 1 and the post-CI surrender reaching 1", None,
     {"lapse_ll_first": 2, "lapse_ci_factor": 126}, 1,
     "point_id 1: lapse_ll_first must be a number above 0 and at most 1, not 2.0"),
    ("the post-CI surrender reaching 1 and the post-CI lives dying inside CI cover",
     _set("mort_adj", [7], 3.0), {"lapse_ci_factor": 126}, 7,
     "point_id 7: the post-CI annual surrender rate, lapse_ci_factor times the ultimate "
     "rate, reaches 1, where CI_KR_S's cohort closed form would read every cohort formed "
     "after it as empty"),
    ("the post-CI lives dying inside CI cover and a cohort paid past it",
     _set("mort_adj", [18], 3.0), {}, 18,
     "point_id 18: the post-CI annual mortality, mort_adj times mort_ci_factor times the "
     "table rate, reaches 1 at attained age 92, inside CI cover, which ends at "
     "ci_cover_end_age, 100: CI_KR_S's cohort closed form would read every cohort formed "
     "after it as empty",
     _extra(point_id=18, s=800, reduced=0, pols_if_ci_init=1e-6,
            resid_nominal_pp_init=20000000.0)),
    ("a cohort paid past CI cover and a 감액 cohort CI_KR_S leaves empty", None, {}, 18,
     "point_id 18: ci_cohort_sec.csv carries a cohort paid at policy month-end 800, past "
     "CI cover, which ends at policy month 720",
     _then(_extra(point_id=18, s=800, reduced=0, pols_if_ci_init=1e-6,
                  resid_nominal_pp_init=20000000.0),
           _extra(point_id=18, s=1, reduced=1, pols_if_ci_init=1e-6,
                  resid_nominal_pp_init=20000000.0))),
]


@pytest.mark.parametrize("case, edit, refs, point, message, cohort_edit, edits",
                         [(*c, None, None)[:7] for c in REFUSAL_ORDER],
                         ids=[c[0] for c in REFUSAL_ORDER])
def test_proj_len_refuses_in_the_order_its_docstring_lists(tmp_path, case, edit, refs,
                                                           point, message, cohort_edit,
                                                           edits):
    """A refusal decided first is held first: each row of :data:`REFUSAL_ORDER` breaks two
    of ``proj_len()``'s refusals in turn, and is refused by the first, its message whole
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).

    Every case of :data:`NOT_ISSUED`, :data:`REFERENCE_DOMAINS` and
    :data:`NONFINITE_DOMAINS` sets one fault, so a refusal moved after the next would pass
    them all: here the next one's input is at fault too, at each boundary of the
    docstring's list.  The Data rules' order is :data:`MALFORMED`'s.  Every Reference is
    set on a model just read, before its projection computes anything (K7).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), cohort_edit, edits)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


def test_the_frames_last_bounds_are_held_at_their_edges(tmp_path):
    """Each of the frame's last bounds projects a year before the edge it is refused at,
    and the first year's References are read up to a point valued at 11 months alone (M5's
    review, findings 1 and 5).

    A 납입기간 from 80 on 30 years ends a year before cover does, 360 against 372, where
    from 81 it ends with it (:data:`NOT_ISSUED`); the loan point issued at 107 on 전기납
    draws at year 3, a year before cover ends, where at year 4 it draws at the end; the
    anchor drawing half its room at year 1, off a payable value of 0, carries a won and
    projects, where a float more is refused; and the anchor at 211 drawing at year 2, off
    a value above 0, carries ₩1,000,000.  Each projects, every check True.  And under a
    ``first_year_factor`` of 1.5 the twin moved to 11 months, in its first policy year, is
    refused by it, and the twin moved to 12, past it, projects.
    """
    def edit(table):
        table = _then(_set("issue_age", [1], 80), _set("prem_term", [1], 30))(table)
        table = _then(_set("issue_age", [7], 107), _set("prem_term", [7], 0),
                      _set("pol_loan_year", [7], 3))(table)
        table = _then(_set("pol_loan_util", [10], 0.5), _set("pol_loan_year", [10], 1),
                      _set("loan_pp_init", [10], 1.0))(table)
        return _then(_set("pol_loan_util", [12], 0.5), _set("pol_loan_year", [12], 2),
                     _set("loan_pp_init", [12], 1000000.0))(table)

    model = _read_edited(tmp_path / "edges", edit)
    try:
        model.Projection.issue_age_max = 110
        for label, frame in ((1, 372), (7, 48), (10, 839), (12, 641)):
            p = _point(model, label)
            assert p.proj_len() == frame, label
            assert all(p.cells[check]() is True for check in CHECK_CELLS), label
            del p
        assert _point(model, 12).cv_pp(24) > 0.0
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path / "first", _then(_set("duration_mth", [2], 11),
                                                   _set("duration_mth", [3], 12)))
    try:
        model.Projection.first_year_factor = 1.5
        _refused_exactly(_point(model, 2).result_cf,
                         "point_id 2: first_year_factor must be a number from 0 to 1, not "
                         "1.5")
        assert _point(model, 3).proj_len() == 852 - 12
    finally:
        _release_all(model)
        model.close()


def test_a_ci_cover_that_does_not_end_before_cover_is_refused(tmp_path):
    """A CI cover that does not end before cover does is refused by ``proj_len()``, naming
    the point, the Reference and the terminal age, whatever the post-CI factor (M5's
    review, finding 2).

    With the male table at a rate of 1 from 99, the anchor's cover ends at the 100세
    계약해당일, where CI cover does: cover's last month's accelerations would enter the
    post-CI count past the frame, which carries nothing there, and leave the books by no
    decrement, the roll-forward failing by them, as ``CI_KR_S``'s does.  So the anchor is
    refused at its committed post-CI factor of 3 and at 0.5, by the cover and not by the
    post-CI bound, which no longer reads the terminal age.  From 100, CI cover ends a year
    before cover does, and the anchor projects every check True; and there
    ``ci_cover_end_age`` at 101, its domain's edge, takes CI cover to the end, refused.
    """
    message = _ci_cover_past(1, 100, 99)
    for factor in (3.0, 0.5):
        model = _read_edited(tmp_path / str(factor), _set("mort_ci_factor", [1], factor),
                             edits=FROM_99)
        try:
            _refused_exactly(_point(model, 1).result_cf, message)
        finally:
            _release_all(model)
            model.close()
    model = _read_edited(tmp_path / "100", lambda t: t, edits=FROM_100)
    try:
        p = _point(model, 1)
        assert p.proj_len() == 732 and p.ci_cover_end() == 720
        assert all(p.cells[check]() is True for check in CHECK_CELLS)
        del p
        _release_all(model)
        model.Projection.ci_cover_end_age = 101
        _refused_exactly(_point(model, 1).result_cf, _ci_cover_past(1, 101, 100))
    finally:
        _release_all(model)
        model.close()


# ci_cover_end_age at 0, the least value of its domain, as (case, the point, the refusal or
# None): no point has CI cover, the anchor's twin projects with no CI claim, and the
# anchor at 13, point 10, carrying cohorts paid up to month-end 13, is refused by them,
# past CI cover (M6's review, finding 7).
CI_COVER_AT_0 = [
    ("the anchor's twin projects", 1, None),
    ("the anchor at 13 is refused by its cohorts past CI cover", 10,
     f"point_id 10: {COHORTS} carries a cohort paid at policy month-end 13, past CI cover, "
     f"which ends at policy month 0"),
]


@pytest.mark.parametrize("case, point, message", CI_COVER_AT_0,
                         ids=[c[0] for c in CI_COVER_AT_0])
def test_ci_cover_end_age_at_its_least_value_is_read(case, point, message):
    """``ci_cover_end_age`` at 0, the least whole age of its domain, is read: no point has
    CI cover (M6's review, finding 7).

    The domain's cases ask its greatest value, 101, and values past either end
    (:data:`REFERENCE_DOMAINS`); here its least, on the committed points
    (:data:`CI_COVER_AT_0`): the anchor's twin projects its 852 months, its CI cover ending
    at policy month 0 and no life accelerating, every check True; and the anchor at 13,
    whose cohorts were paid at month-ends up to 13, is refused by them, past CI cover, the
    message whole, as a cohort paid past a CI cover's end is refused at any age.
    """
    model = mx.read_model(model_path(SEC), name=_name("cover_at_0"))
    try:
        model.Projection.ci_cover_end_age = 0.0
        p = _point(model, point)
        if message is None:
            assert (p.proj_len(), p.ci_cover_end()) == (852, 0)
            assert not any(p.pols_ci(t) for t in range(p.proj_len()))
            assert all(p.cells[check]() is True for check in CHECK_CELLS)
        else:
            _refused_exactly(p.result_cf, message)
        del p
    finally:
        _release_all(model)
        model.close()


# The cohorts a companion may carry where CI_KR_S forms none, as (case, the companion's
# edit, the References set, the point, the label in the message, its kind): a full cohort
# in the first year of an all point, below a first_year_factor of 1, where every claim is a
# 감액 (point 11, S point 4 at 98); a 감액 cohort inside the 90-day wait of a breast point,
# where no 중대한 암 is covered (point 10, the anchor at 13); and at a first_year_factor of 1
# the anchor's committed 감액 cohorts, the first of them labelled 3.
EMPTY_COHORTS = [
    ("a full cohort in the first year of an all point",
     _extra(point_id=11, s=5, reduced=0, pols_if_ci_init=1e-6,
            resid_nominal_pp_init=20000000.0), {}, 11, 5, "full"),
    ("a 감액 cohort inside the wait of a breast point",
     _extra(point_id=10, s=1, reduced=1, pols_if_ci_init=1e-6,
            resid_nominal_pp_init=20000000.0), {}, 10, 1, "감액"),
    ("a 감액 cohort inside the wait, labelled 2",
     _extra(point_id=10, s=2, reduced=1, pols_if_ci_init=1e-6,
            resid_nominal_pp_init=20000000.0), {}, 10, 2, "감액"),
    ("the anchor's 감액 cohorts at a first-year factor of 1", None,
     {"first_year_factor": 1.0}, 10, 3, "감액"),
]


@pytest.mark.parametrize("case, cohort_edit, refs, point, label, kind", EMPTY_COHORTS,
                         ids=[c[0] for c in EMPTY_COHORTS])
def test_a_cohort_s_leaves_empty_is_refused_by_proj_len(tmp_path, case, cohort_edit, refs,
                                                        point, label, kind):
    """A carried cohort at a label ``CI_KR_S`` forms none at is refused by ``proj_len()``,
    naming the point and the label (M5's review, finding 3).

    ``CI_KR_S`` splits each month's claims by the month's reduced share,
    ``ci_reduced_share``: a full cohort where it is 1, every first-year claim of an ``all``
    point, and a 감액 cohort where it is 0, the wait on a ``breast`` point, a factor of 1 or
    more, are each a history no contract writes, an extract's claim under the wrong kind.
    ``Data``'s companion rules read neither the scope nor the wait; the frame reads the
    share at the cohort's claim month (:data:`EMPTY_COHORTS`).  The committed cohorts, a
    full one from month-end 13 on the ``all`` point and 감액 ones from 3 on the anchor, are
    read, every committed point projecting.
    """
    message = (f"point_id {point}: ci_cohort_sec.csv carries a full cohort paid at policy "
               f"month-end {label}, where CI_KR_S pays every claim of the month at the "
               f"reduced first-year rate") if kind == "full" else (
        f"point_id {point}: ci_cohort_sec.csv carries a 감액 cohort paid at policy month-end "
        f"{label}, where CI_KR_S's reduced share of the month's claims is 0")
    model = _read_edited(tmp_path, lambda t: t, cohort_edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


def _cohort_defect_age(row, mort, ci_factor, mort_factor):
    """The first attained age inside CI cover at which ``mort_factor`` times
    ``ci_factor`` times the table rate of ``row``'s sex reaches 1, each cap read second,
    as ``proj_len()`` reads it, or ``None``."""
    rates = mort.set_index(["sex", "age"])["mort_rate"]
    for y in range(int(row["issue_age"]), CI_END_AGE):
        q = min(float(rates.loc[(row["sex"], y)]) * mort_factor, 1.0)
        if not min(q * ci_factor, 1.0) < 1.0:
            return y
    return None


def test_a_point_whose_post_ci_lives_all_die_inside_ci_cover_is_refused(tmp_path):
    """A point whose post-CI mortality reaches 1 inside CI cover is refused by
    ``proj_len()``, naming the age (KRLIB-SEC-PLAN.md §6.3, *Decided* 6).

    ``CI_KR_S`` counts a cohort as its entrants times the post-CI survival from the cohort's
    claim to the month, ``ci_surv(t) / ci_surv(s)``, a closed form that reads a cohort
    formed after the survival has reached 0 as empty, though its entrants live: at
    mortality and incidence factors of 3 on the 표준형 point S's post-CI count parts from
    the companion's by 2.5e-11 at 720, its claims with it (§6.3, *S's own defects*).  The
    survival reaches 0 where ``mort_adj × mort_ci_factor × q(a)`` reaches 1, and this model
    keeps S's closed form, so its frame refuses a point on which that happens at an
    attained age inside CI cover, naming the point and the age, the first such, before
    anything is projected; S is left as it is.  The bound is held on each side: at a
    mortality factor of 3 the point is refused at the age the table gives, and at 1.2, the
    variant whose bound reaches 0.9954 at 99, the last age inside cover, it projects,
    every check closing.
    """
    mort = pd.read_csv(model_path(TWIN).parent / MORT)
    row = _s_table().loc[3]
    age = _cohort_defect_age(row, mort, float(row["mort_ci_factor"]), 3.0)
    assert age is not None and age < CI_END_AGE
    assert _cohort_defect_age(row, mort, float(row["mort_ci_factor"]), 1.2) is None
    model = _read_edited(tmp_path, _then(_set("mort_adj", [3], 3.0),
                                         _set("ci_adj", [3], 3.0),
                                         _set("mort_adj", [1], 1.2)))
    try:
        _refused_exactly(
            _point(model, 3).result_cf,
            f"point_id 3: the post-CI annual mortality, mort_adj times mort_ci_factor "
            f"times the table rate, reaches 1 at attained age {age}, inside CI cover, "
            f"which ends at ci_cover_end_age, 100: CI_KR_S's cohort closed form would read "
            f"every cohort formed after it as empty")
        edge = _point(model, 1)
        assert edge.proj_len() == COVER[1]
        assert all(edge.cells[check]() is True for check in CHECK_CELLS)
        del edge
    finally:
        _release_all(model)
        model.close()


def test_each_post_ci_bound_of_the_frame_is_held_at_its_edge(tmp_path):
    """The frame's two post-CI bounds refuse a rate of exactly 1 and accept the float below
    it (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*; M3's review, finding 6).

    The male rate at 40 written 0.8 takes the post-CI annual mortality there to exactly 1.0
    at a post-CI factor of 1.25, which the anchor, issued at 40, is refused at, naming the
    age, and to the float below 1.0 at the float below 1.25, on which the anchor's 표준형
    twin, issued at 40 too, projects its frame.  And the log-linear curve's ultimate rate,
    ``lapse_post_paidup``, set to 0.8, takes the post-CI surrender to exactly 1.0 at a
    ``lapse_ci_factor`` of 1.25, refused on the anchor, and to the float below at the float
    below, on which it projects.  A bound compared with an offset, or written ``x > 1.0``,
    would part at one of the two; the rates of 0.8 and the factors of 1.25 are each read
    exactly, and their products are 1.0 and the float below it.
    """
    below = math.nextafter(1.25, 0.0)
    model = _read_edited(tmp_path / "mortality",
                         _then(_set("mort_ci_factor", [1], 1.25),
                               _set("mort_ci_factor", [3], below)),
                         edits={MORT: _written("mort_rate", 0.8, _mort("M", 40))})
    try:
        _refused_exactly(
            _point(model, 1).result_cf,
            "point_id 1: the post-CI annual mortality, mort_adj times mort_ci_factor times "
            "the table rate, reaches 1 at attained age 40, inside CI cover, which ends at "
            "ci_cover_end_age, 100: CI_KR_S's cohort closed form would read every cohort "
            "formed after it as empty")
        edge = _point(model, 3)
        assert edge.proj_len() == 852
        assert edge.mort_rate_ci(0) == math.nextafter(1.0, 0.0)
        del edge
    finally:
        _release_all(model)
        model.close()
    for number, (factor, refused) in enumerate(((1.25, True), (below, False))):
        model = mx.read_model(model_path(SEC), name=_name("surrender_edge"))
        try:
            model.Projection.lapse_post_paidup = 0.8
            model.Projection.lapse_ci_factor = factor
            p = _point(model, 1)
            if refused:
                _refused_exactly(
                    p.result_cf,
                    "point_id 1: the post-CI annual surrender rate, lapse_ci_factor "
                    "times the ultimate rate, reaches 1, where CI_KR_S's cohort closed "
                    "form would read every cohort formed after it as empty")
            else:
                assert p.proj_len() == 852
                assert p.lapse_rate_ci(0) == math.nextafter(1.0, 0.0)
            del p
        finally:
            _release_all(model)
            model.close()


def test_a_companion_the_frame_does_not_read_whole_is_refused_by_proj_len(tmp_path):
    """A cohort paid past the CI cover's end is refused by ``proj_len()``, naming its
    point.

    No acceleration is paid from the 100세 계약해당일 on, so a point's cohorts are paid at
    month-ends up to the CI cover's end, ``ci_cover_end()``, and no further.  ``Data``
    holds a cohort to its point's months in force, which a point past its CI cover may
    pass: the anchor in its last month, carrying no cohort, given one paid at month-end
    800, past its cover's end at 720, is refused when it is projected, naming the
    month-ends, before anything is computed; at month-end 720 it projects.
    """
    point = _label(_committed(), "derived", 1, 851)

    def carried(s):
        return _extra(point_id=point, s=s, reduced=0, pols_if_ci_init=1e-6,
                      resid_nominal_pp_init=20000000.0)
    model = _read_edited(tmp_path / "past", lambda t: t, carried(800))
    try:
        _refused_exactly(_point(model, point).result_cf,
                         f"point_id {point}: ci_cohort_sec.csv carries a cohort paid at "
                         f"policy month-end 800, past CI cover, which ends at policy month "
                         f"720")
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path / "at", lambda t: t, carried(720))
    try:
        p = _point(model, point)
        assert p.proj_len() == 1 and p.ci_cohorts_held() == 1
        del p
    finally:
        _release_all(model)
        model.close()


def test_a_cohort_the_companion_does_not_hold_is_refused_naming_its_point(sec_model):
    """Each accessor of the companion refuses a cohort its point does not hold, naming the
    point and the cohort.

    ``pols_if_ci_init(j)`` and ``resid_nominal_pp_init(j)`` read the companion's ``j``-th
    cohort of the point, counted from 1 in ``CI_KR_S``'s order, which the model's loops
    read up to ``ci_cohorts_held()``; a ``j`` outside that is no cohort of the point, which
    a lookup by position would read off another point's rows, and each refuses it: on the
    anchor at 13, 0 and 24, and on its twin, which carries none, 1.
    """
    carrying = _row(sec_model, "derived", 1, 13)
    label = _label(_committed(), "derived", 1, 13)
    assert carrying.ci_cohorts_held() == 23 and carrying.ci_cohorts_reduced_held() == 10
    for cell in ("pols_if_ci_init", "resid_nominal_pp_init"):
        for j in (0, 24):
            _refused_exactly(lambda c=cell, j=j: carrying.cells[c](j),
                             f"point_id {label}: ci_cohort_sec.csv holds no cohort {j} "
                             f"for this point")
    twin = _row(sec_model, "twin", 1, 0)
    assert twin.ci_cohorts_held() == 0
    _refused_exactly(lambda: twin.pols_if_ci_init(1),
                     "point_id 1: ci_cohort_sec.csv holds no cohort 1 for this point")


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
# The log-linear curve's rates are open at 0: a millionth is accepted, where the float
# above 0 overflows CI_KR_S's formula itself, exp(-lam y) past 1e308 at a first rate of
# 5e-324 against the 0.1% target, an OverflowError S and SEC both raise by name.
_OPEN_SHARES = (("1", 1.0, "accepted"), ("a millionth", 1e-6, "accepted"),
                ("0", 0.0, "refused"),
                ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
                ("the int -1", -1, "refused"))
_WHOLE = (_AT_0, ("the int 7", 7, "accepted"), ("7.5", 7.5, "refused"),
          ("the int -1", -1, "refused"), ("the float below 0", math.nextafter(0.0, -1.0),
                                          "refused"))
_AMOUNTS = (_AT_0, _TINY_BELOW_0, ("the int -1", -1, "refused"))
_COVER_AGES = (("101", 101.0, "accepted"), ("the int 100", 100, "accepted"),
               ("102", 102.0, "refused"), ("100.5", 100.5, "refused"),
               ("the int -1", -1, "refused"))
_LAST_AGE = ("a whole age, 0 or more and at most ci_incidence_table.csv's last age plus "
             "one, 101")

REFERENCE_DOMAINS = [
    *_domain("surr_chg_years_cap", "all", _WHOLE, "a whole number of years, 0 or more"),
    *_domain("surr_chg_coef_cap", "all", _WHOLE, "a whole number of years, 0 or more"),
    *[case for ref in ("net_prem_ratio", "surr_chg_rate", "surr_chg_sa_rate",
                       "lapse_ci_factor")
      for case in _domain(ref, "all", _AMOUNTS, "a number, 0 or more")],
    *_domain("ci_cover_end_age", "all", _COVER_AGES, _LAST_AGE),
    *_domain("ci_wait_days", "all", _WHOLE, "a whole number of days, 0 or more"),
    *_domain("loan_cap_rate", "loan", _SHARES, "a number from 0 to 1"),
    *_domain("first_year_factor", "first year", _SHARES, "a number from 0 to 1"),
    *_domain("breast_share_m", "breast M", _SHARES, "a number from 0 to 1"),
    *_domain("breast_share_f", "breast F", _SHARES, "a number from 0 to 1"),
    *[case for ref in ("lapse_ll_first", "lapse_ll_target")
      for case in _domain(ref, "log-linear", _OPEN_SHARES,
                          "a number above 0 and at most 1")],
    *_domain("lapse_post_paidup", "log-linear", _SHARES, "a number from 0 to 1"),
    # The post-CI surrender, lapse_ci_factor times the ultimate rate, must stay below 1:
    # the ultimate rate is the lapse table's level tail, 2.8%, on the points on the table,
    # and lapse_post_paidup, 0.8%, on the log-linear ones, so 35 is 0.98 and 0.28, 36 is
    # 1.008 on the table's points alone, and 126 is past 1 on every point (§6.3, *Decided*
    # 6, for the surrender).
    ("lapse_ci_factor at 35", "lapse_ci_factor", 35, "all", "accepted", None),
    *[(f"lapse_ci_factor at {value}", "lapse_ci_factor", value, readers, "refused",
       "the post-CI annual surrender rate, lapse_ci_factor times the ultimate rate, "
       "reaches 1, where CI_KR_S's cohort closed form would read every cohort formed "
       "after it as empty") for value, readers in ((36, "table"), (126, "all"))],
]

# The S point whose twin each reader's value is compared on, the shortest frame among the
# points that read it: S's cohorts hold the square of each frame, and the comparison
# projects S's point whole.
DOMAIN_TWIN = {"all": 6, "loan": 7, "first year": 6, "breast M": 8, "breast F": 6,
               "log-linear": 7, "table": 6}

# The default run asks each Reference refused at every value, each a refusal of the frame's
# first cells, and accepted at its first value accepted; the full grid at every value
# (KR6).
DOMAINS_CORE = frozenset(
    case for case, ref, value, readers, outcome, message in REFERENCE_DOMAINS
    if outcome == "refused"
    or case == next(c for c, r, _, _, o, _ in REFERENCE_DOMAINS
                    if r == ref and o == "accepted"))


def _first_year_cohorts(cohorts):
    """The labels of the points ``cohorts``, a companion as ``Data`` reads it, carries a
    cohort paid in the first policy year for, whose claim month ``proj_len()`` reads the
    first year's References at (M5's review, finding 3)."""
    paid = cohorts[cohorts["s"] <= 12]
    return set(paid.index.get_level_values("point_id"))


def _readers(table, readers, firsts=frozenset()):
    """The labels of ``table``'s points that read a Reference of ``readers``
    (:data:`REFERENCE_DOMAINS`): every point, the loan's, those whose first policy year is
    at or after the valuation date or that carry a cohort paid in it (``firsts``), those
    of them on which the first-year 감액 takes the breast cancers of a sex, the log-linear
    lapse's, or the lapse table's."""
    first = (table["duration_mth"] < 12) | table.index.isin(sorted(firsts))
    breast = first & (table["first_year_scope"] == "breast")
    picked = {
        "all": table["duration_mth"] == table["duration_mth"],
        "loan": (table["pol_loan_util"] > 0) & (table["pol_loan_year"] > 0),
        "first year": first,
        "breast M": breast & (table["sex"] == "M"),
        "breast F": breast & (table["sex"] == "F"),
        "log-linear": table["lapse_basis"] == "log_linear",
        "table": table["lapse_basis"] == "table"}[readers]
    return list(table.index[picked])


@pytest.mark.parametrize(
    "case, ref, value, readers, outcome, message",
    [pytest.param(*c, id=c[0], marks=() if c[0] in DOMAINS_CORE else FULL_ONLY)
     for c in REFERENCE_DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, readers, outcome,
                                                   message):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.3, T5).

    ``CI_KR_S`` reads each as given: a 해약공제 cap of a fraction of a year runs the
    표준해약공제액's run-off over a fraction, a negative ratio or rate turns the surrender
    charge or the net premium below nothing, a CI cover ending past the incidence table's
    last age raises ``KeyError`` there, a waiting period of a fraction of a day or of
    negative days moves the first claims, a loan cap past 1 lends more than the value, a
    first-year factor or a breast share past 1 accelerates more than the benefit, and a
    log-linear lapse at 0 divides by it or past 1 lapses more than the lives; a post-CI
    lapse at 1 empties every cohort formed after it (KRLIB-SEC-PLAN.md §6.3, *S's own
    defects*).  This model keeps S's formulas, and its frame refuses such a value on every
    point that reads it, naming the point and the Reference, the message whole; the float
    next outside an edge is refused, and so is a value written as an int, which the message
    prints as the float a compiled model holds (JPLIB-SEC-PLAN.md §4, *Settled by
    IncomeTerm's C step*); NaN and the infinities are refused on every point
    (:data:`NONFINITE_DOMAINS`).  The first year's References are read on the points in
    their first policy year and on those carrying a cohort paid in it, at whose claim month
    ``proj_len()`` reads them (:func:`_first_year_cohorts`).  Inside its domain the frame
    refuses no such point but one carrying a 감액 cohort the value leaves empty, at a
    ``first_year_factor`` of 1 or a breast share of 0, each refused by that cohort (M5's
    review, finding 3); and the twin of S's point is S's cell by cell, as T1 has it, every
    cell of S's but the splice's exemptions, and in every report, to 1e-9 relative, the
    cohorts' split by flag at a factor of 1 among them (M5's review, finding 9).  A point
    that does not read the Reference takes whatever finite number it is.  The value is set
    in both models as each is read, before either computes anything, the form that runs
    compiled unchanged (K7).  By default each Reference is asked at every value refused and
    at its first edge accepted, and with the full grid at every value
    (:data:`DOMAINS_CORE`).
    """
    sec = mx.read_model(model_path(SEC), name=_name("domains"))
    s = mx.read_model(model_path(TWIN), name=_name("domains_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        cohorts = sec.Data.ci_cohorts()
        reads = _readers(table, readers, _first_year_cohorts(cohorts))
        others = [label for label in table.index if label not in reads]
        assert reads and (others or readers == "all")
        if outcome == "refused":
            for label in reads:
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: {message}")
        else:
            emptied = ((ref == "first_year_factor" and value >= 1.0)
                       or (ref.startswith("breast_share") and value == 0.0))
            for label in reads:
                reduced = (cohorts.loc[label].query("reduced == 1")["s"].tolist()
                           if label in cohorts.index.get_level_values("point_id") else [])
                if emptied and reduced:
                    _refused_exactly(
                        _point(sec, label).result_cf,
                        f"point_id {label}: ci_cohort_sec.csv carries a 감액 cohort paid at "
                        f"policy month-end {reduced[0]}, where CI_KR_S's reduced share of "
                        f"the month's claims is 0")
                else:
                    assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, DOMAIN_TWIN[readers])
            twin = _point(sec, _label(table, "twin", DOMAIN_TWIN[readers], 0))
            assert _compare(s_proj, twin, 0, SPLICE_EXEMPT) == [], case
            del s_proj, twin
        for label in others[:1]:
            assert _point(sec, label).proj_len() > 0
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


# The References every point reads, and those some points read, refused by name on every
# point, first in the frame, at each value read as another, a check vacuous at, or a
# refusal unformable at (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
# Term's pool*), as (case, the Reference, the value, the message after the point's label).
# A contract bound on an age, which only refusals read, not finite, at NaN bounding nothing
# and at an infinity bounding nothing or its refusal's int() raising OverflowError, or not
# a whole number; a bound on the cover not finite; a tolerance not finite, at infinity
# passing every check and at NaN or minus infinity failing each; every Reference of
# REFERENCE_DOMAINS not finite, on every point, its range refused on the points that read
# it; and the renewal commission rate, which the points past their premium term never
# read, so that a NaN would fail a check on some points and pass on others.  Data's
# horizon not finite is Data's, in the horizon's own test.
_BOUNDS = ("issue_age_min", "issue_age_max", "omega_age_max")
_COVER_BOUNDS = ("sum_assured_min", "sum_assured_max")
_FINITE = ("roll_fwd_tol", "val_tol", "loan_cap_rate", "net_prem_ratio", "surr_chg_rate",
           "surr_chg_coef_cap", "surr_chg_sa_rate", "surr_chg_years_cap",
           "ci_cover_end_age", "ci_wait_days", "first_year_factor", "breast_share_m",
           "breast_share_f", "lapse_ll_first", "lapse_ll_target", "lapse_post_paidup",
           "lapse_ci_factor", "comm_renewal_rate")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_COVER_BOUNDS, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip(_BOUNDS, (15.5, 59.5, 109.5))],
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
    """The committed table and companion as an administration extract would hold them:
    without the generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    relabel = dict(zip(extract.index, EXTRACT_LABELS))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    cohorts = _committed_cohorts()
    cohorts["point_id"] = cohorts["point_id"].map(relabel)
    return extract, cohorts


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
    without a loan the loan's cap, those past their first year the first-year factor, those
    on the lapse table the log-linear curve's, and those past their premium term the
    renewal commission's rate.  Under a tolerance each of the nine checks of every point is
    refused with the same message, each reading ``proj_len()`` first, so that no check
    answers on a point whose reports are refused.  By default each Reference at one value
    (:data:`NONFINITE_CORE`), and every value with the full grid.
    """
    extract, cohorts = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, extract, cohorts), name=_name("nonfinite"))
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
# the infinities of the expense inflation, the three expenses and the initial commission
# rate (JPLIB-SEC-PLAN.md §4).  Each fails a check on every committed point it reaches, and
# changes no number on the rest: the inflation on point 18, whose frame ends within a
# year, raising 1 + i to the power 0.  Each expense and the initial commission reach every
# point, a NaN or an infinity times a count, a premium or a death count of 0 being NaN.
# No cap, floor or switch reads any of them as another value.  The default run asks each
# Reference at NaN, and the full grid at both infinities too (KR6).
HELD_NONFINITE = [
    *[(f"{ref} at {name}", ref, value, {"inflation_rate": (18,)}.get(ref, ()))
      for ref in ("inflation_rate", "expense_acq", "expense_maint", "expense_claim",
                  "comm_init_rate")
      for name, value in _VALUES],
]

# The default run asks each Reference at NaN, and the full grid every value (KR6).
HELD_CORE = frozenset(case for case, ref, _, _ in HELD_NONFINITE if case.endswith(" NaN"))

# The checks in the order the held test asks them, the cash flow statement's first, which
# every value above reaches, so that a point stops at its first failing month.
CHECKS_FIRST_CASH = ("check_net_cf", *(c for c in CHECK_CELLS if c != "check_net_cf"))


@pytest.fixture(scope="module")
def held_model():
    """CI_KR_SEC read once for :data:`HELD_NONFINITE`, each case setting its Reference and
    restoring the shipped value after it, modelx clearing every value as each is set."""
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
    at NaN (:data:`HELD_CORE`), and the full grid every value.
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

    A count of 0 is a point that projects zeros, here in the last month of cover, carrying
    no cohort; ``13.0`` is a whole number of months, read back as the int the policy clock
    counts in; a policy issued 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits.  A waived share of 0 on a
    waiver point and of 1, every pre-CI policy waived, and a loan balance of 0 past the
    draw, each range's edge, as one float past it is refused (:data:`MALFORMED`; §4,
    *Settled by Medical's E step*).  A 세납 premium term, running from issue to age 75, and
    a 10-year term on the 기본환급형, are on the contract's menu, and project.  And each
    bound of the contract at its edge projects: an issue age of 15 and of 60, a sum assured
    of 10,000,000 and of 200,000,000.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 851)
    future = _label(committed, "future", 7, -13)
    early = _label(committed, "derived", 1, 13)
    waiving = _label(committed, "derived", 1, 211)
    unwaived = _label(committed, "derived", 1, 240)
    repaid = _label(committed, "derived", 7, 425)

    def edit(table):
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("waived_frac_init", [unwaived], 0.0)(table)
        table = _set("waived_frac_init", [waiving], 1.0)(table)
        table = _set("loan_pp_init", [repaid], 0.0)(table)
        table = _set("prem_term", [1], 35)(table)
        table = _set("prem_term", [3], 10)(table)
        return _set("issue_age", [2], 15)(table)

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, early)
        assert p.duration_mth(0) == 13 and type(p.duration_mth(0)) is int
        assert frame_mismatches(_point(sec_model, early).result_cf(), p.result_cf(),
                                rtol=0, atol=0) == []
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 912, 1.0)
        none = _point(model, unwaived)
        assert none.pols_waived(0) == 0.0 and none.pols_waived(1) == 0.0
        whole = _point(model, waiving)
        assert whole.pols_if_pay(0) == 0.0 and whole.premiums(0) == 0.0
        assert whole.check_pols_roll_fwd() and whole.check_net_cf()
        paid = _point(model, repaid)
        assert paid.loan_pp(paid.d_base()) == 0.0 and paid.check_loan_roll_fwd()
        to_age = _point(model, 1)
        assert (to_age.prem_term(), to_age.prem_period_mths()) == (35, 420)
        for point, months in ((1, 852), (2, 1152), (3, 852)):
            q = _point(model, point)
            assert len(q.result_cf()) == months, point
            assert all(q.cells[check]() is True for check in CHECK_CELLS), point
        # The shipped points at the other edges, issued at 15 at the floor of cover and at
        # 60 at the largest cover, unedited: the committed model's, swept already.
        for point, months in ((5, 1152), (6, 612)):
            q = _point(sec_model, point)
            assert len(q.result_cf()) == months, point
            assert all(q.cells[check]() is True for check in CHECK_CELLS), point
        del p, late, none, whole, paid, to_age, q
    finally:
        _release_all(model)
        model.close()


# The menu's members no committed row or variant takes, and each range's edge, each on a
# committed row moved to its last policy year, so that a frame of twelve months projects
# it, as (what, the row's label, its columns).  The terms: 15 and 25 years, each from an
# issue age it does not take to a 세납 age, so that only the year menu admits it; 5 on the
# 기본환급형; and a 세납 term to 55, 60, 65, 70 and 80, each off the year menu, which only the
# 세납 rule admits (the edges test holds 75).  The ranges at their edges: a loan share of 1
# with its balance, the float below 1 of the waiver rate that every pandas' default parser
# reads back exactly, two floats below (3.0.5's reads the first as 1.0, 3.1.2's exactly),
# each factor and each basis rate at
# 0, the least premium, a 무해지 point drawing at 납입완료, policy year m, with its balance,
# the draw lending the full value, a waiver rate of 0, and a cohort holding the least count
# at the least nominal (M3's review, findings 1, 5 and 6).
_LAST_YEAR = {p: (OMEGA + 1 - int(row["issue_age"])) * 12 - 12
              for p, row in S_TABLE.iterrows()}
_WAIVER_BELOW_1 = math.nextafter(math.nextafter(1.0, 0.0), 0.0)
MENU_AND_EDGES = [
    ("a 15-year term from 42, to 57", 2,
     {"issue_age": 42, "prem_term": 15, "duration_mth": (OMEGA + 1 - 42) * 12 - 12}),
    ("a 25-year term from 37, to 62", 4,
     {"issue_age": 37, "prem_term": 25, "duration_mth": (OMEGA + 1 - 37) * 12 - 12}),
    ("a 5-year term on the 기본환급형", 3, {"prem_term": 5, "duration_mth": _LAST_YEAR[3]}),
    ("a 세납 term to 55, 13 years from 42", 8,
     {"issue_age": 42, "prem_term": 13, "duration_mth": (OMEGA + 1 - 42) * 12 - 12}),
    ("a 세납 term to 60, 22 years from 38", 9,
     {"issue_age": 38, "prem_term": 22, "duration_mth": (OMEGA + 1 - 38) * 12 - 12}),
    ("a 세납 term to 65, 22 years from 43", 6,
     {"issue_age": 43, "prem_term": 22, "duration_mth": (OMEGA + 1 - 43) * 12 - 12}),
    ("a 세납 term to 70, 22 years from 48", 5,
     {"issue_age": 48, "prem_term": 22, "duration_mth": (OMEGA + 1 - 48) * 12 - 12}),
    ("a 세납 term to 80, 40 years from 40", 1,
     {"prem_term": 40, "duration_mth": _LAST_YEAR[1]}),
    ("a loan share of 1 with its balance", 15, {"pol_loan_util": 1.0, "duration_mth": 780}),
    ("the float below 1 of the waiver rate that reads back", 7,
     {"waiver_rate": _WAIVER_BELOW_1, "duration_mth": _LAST_YEAR[7]}),
    ("a mortality factor of 0", 16, {"mort_adj": 0.0, "duration_mth": 960}),
    ("an incidence and a post-CI factor of 0", 17,
     {"ci_adj": 0.0, "mort_ci_factor": 0.0, "duration_mth": 1140}),
    ("a 예정이율 of 0", 12, {"prem_int_rate": 0.0, "duration_mth": 840}),
    ("a loan rate of 0", 14, {"i_loan": 0.0, "duration_mth": 780}),
    ("the least premium", 10, {"premium_annual": _LEAST, "duration_mth": 840}),
    ("a 무해지 point drawing at 납입완료 with its balance", 11,
     {"pol_loan_util": 0.5, "pol_loan_year": 20, "loan_pp_init": 1000000.0,
      "duration_mth": 900}),
    ("a waiver rate of 0 with no waived share", 13,
     {"waiver_rate": 0.0, "waived_frac_init": 0.0, "duration_mth": 840}),
    ("a cohort of the least count at the least nominal", 18, {}),
    # The log-linear curve's one-year 납입기간, read at the target rate from its first
    # month: the loan point's future row moved to new business at 54 on a 세납 term to 55,
    # its whole frame (M5's review, finding 9).
    ("a one-year 세납 term on the log-linear curve", 19,
     {"issue_age": 54, "prem_term": 1, "duration_mth": 0}),
]

# The frame each row of MENU_AND_EDGES projects: twelve months, its last policy year, but
# the cohort's row in its last month and the one-year term's from issue.
MENU_FRAMES = {18: 1, 19: (OMEGA + 1 - 54) * 12}


def test_each_menu_member_and_range_edge_is_read_and_projects(tmp_path):
    """The contract's menu members no committed row takes, and each range's edge, are read
    by ``Data`` and project, every check True (M3's review, findings 1, 5 and 6).

    A member dropped from a menu, or a range's edge refused as one float past it, would
    refuse an input the contract writes, and no other test reads them: the committed rows
    and the variants take the terms 0, 10, 20 and 30 years and a 세납 term to 75 only.  Each
    row of :data:`MENU_AND_EDGES` is a committed row moved to its last policy year, so that
    its frame is twelve months, the menu's member or the edge written into it; the 무해지
    point draws at 납입완료, the month-end its full value is first payable, lent against
    that value as ``CI_KR_S`` lends it.  The one-year 세납 term on the log-linear curve
    projects its whole frame at the curve's target rate, ``CI_KR_S``'s branch for a
    납입기간 of a year or less, where the curve's slope would divide by 0 (M5's review,
    finding 9).  And the least cover is read by ``Data``, its range open at 0, and refused
    by ``proj_len()`` by the contract's bound: the two refusals are each the other's edge.
    """
    edits = [_set(column, [label], value) for _, label, columns in MENU_AND_EDGES
             for column, value in columns.items()]
    edits.append(_set("sum_assured", [20], _LEAST))
    cohort = _extra(point_id=18, s=700, reduced=0, pols_if_ci_init=_LEAST,
                    resid_nominal_pp_init=_LEAST)
    model = _read_edited(tmp_path, _then(*edits), cohort)
    try:
        read = model.Data.model_point_table()
        assert read.loc[7, "waiver_rate"] == _WAIVER_BELOW_1
        assert read.loc[10, "premium_annual"] == _LEAST
        for what, label, columns in MENU_AND_EDGES:
            p = _point(model, label)
            assert p.proj_len() == MENU_FRAMES.get(label, 12), what
            assert all(p.cells[check]() is True for check in CHECK_CELLS), what
            del p
        assert _point(model, 18).ci_cohorts_held() == 1
        one_year = _point(model, 19)
        assert one_year.prem_end() == 1
        assert [one_year.lapse_rate(t) for t in (0, 11)] == [model.Projection.lapse_ll_target] * 2
        del one_year
        _refused_exactly(_point(model, 20).result_cf,
                         _cover_bounds(20, _LEAST, 10000000.0, 200000000.0))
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
# a point that reads it.  The lines are the shipped files':
# mort_table.csv holds M at ages 15 to 110 on lines 2 to 97, then F on lines 98 to 193, so
# age a of M is on line a - 13 and of F on line a + 83; ci_incidence_table.csv holds M at
# ages 15 to 100 on lines 2 to 431, five causes an age in the order cancer, ami, stroke,
# other and ltc, then F on lines 432 to 861, so cause k of age a of M is on line 2 + 5 (a -
# 15) + k and of F on line 432 + 5 (a - 15) + k; lapse_table.csv policy years 1 to 7 on
# lines 2 to 8.


def _mort(sex, age):
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _incidence(sex, age, cause=None):
    return lambda t: ((t["sex"] == sex) & (t["age"] == age)
                      & ((t["cause"] == cause) if cause else True))


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
CI_RATE = f"{INCIDENCE}: ci_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 15 to 110, the table's first and "
            f"last, one row an age, none below 0; " + "; ".join(faults))


def _causes_apart(*faults):
    """The message of an incidence table whose sexes and causes do not run one row an age,
    naming ``faults``."""
    return (f"{INCIDENCE}: the ages of each sex and cause must run from 15 to 100, the "
            f"table's first and last, one row an age, none below 0; " + "; ".join(faults))


def _years_apart(last, *faults):
    """The message of a lapse table whose years do not run one row a year."""
    return (f"{LAPSE}: the policy years must run from 1 to {last}, the table's last, one "
            f"row a year; " + "; ".join(faults))


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message).  The mortality and the
# incidence tables are read by every point, the lapse table by the points on it, each Data
# cell checking its whole table.  A value no point reads is refused too: the female rate at
# 105, past every female point's CI cover, the 장기요양 incidence at 15, which no point reads,
# and a terminal age a sex lacks.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[37]"),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[22]"),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _mort("F", 105)),
     "mort_age_first", RATE + "[188]"),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[123]"),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[47]"),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 60)),
     "mort_age_first", RATE + "[47]"),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _mort("F", 40)),
     "mort_age_first", RATE + "[123]"),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("M", 15)),
        _written("mort_rate", float("nan"), _mort("F", 15))),
     "mort_age_first", RATE + "[2, 98]"),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [22]"),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole, at the
    # bound itself.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [22]"),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 110)),
     "mort_age_first",
     f"{MORT}: the ages of each sex must run from 15 to 1000000000000000, the table's "
     f"first and last, one row an age, none below 0; no line holds sex M, ages 110 to "
     f"999999999999999; no line holds sex F, ages 111 to 1000000000000000"),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 15)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [98]"),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 20)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [103]"),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50")),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [123, 194]")),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F, ages 15 to 110")),
    ("a sex shorter", MORT, _dropped(_mort("F", 110)), "mort_age_first",
     _ages_apart("no line holds sex F, age 110")),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 15)), "mort_age_first",
     _ages_apart("age -1, below 0, is on lines [2]", "no line holds sex M, age 15")),
    # Without a rate of 1 a whole-life frame has no end.
    ("no terminal age", MORT, _written("mort_rate", 0.9, _mort("F", 110)),
     "mort_age_first",
     f"{MORT}: each sex must reach a mort_rate of 1, its terminal age; sex F does not"),
    ("a blank incidence", INCIDENCE,
     _written("ci_rate", float("nan"), _incidence("M", 40, "cancer")),
     "ci_age_first", CI_RATE + "[127]"),
    ("an incidence past 1", INCIDENCE,
     _written("ci_rate", 1.5, _incidence("F", 60, "stroke")),
     "ci_age_first", CI_RATE + "[659]"),
    ("an incidence one float below 0", INCIDENCE,
     _written("ci_rate", math.nextafter(0.0, -1.0), _incidence("M", 15, "ltc")),
     "ci_age_first", CI_RATE + "[6]"),
    ("an incidence one float past 1", INCIDENCE,
     _written("ci_rate", math.nextafter(1.0, 2.0), _incidence("M", 40, "ami")),
     "ci_age_first", CI_RATE + "[128]"),
    ("an infinite incidence", INCIDENCE,
     _written("ci_rate", math.inf, _incidence("F", 100, "ltc")),
     "ci_age_first", CI_RATE + "[861]"),
    ("an incidence age not whole", INCIDENCE,
     _written("age", 40.5, _incidence("M", 40, "ami")), "ci_age_first",
     f"{INCIDENCE}: age must be a whole number; it is not on line [128]"),
    ("an incidence age of 2**53", INCIDENCE,
     _written("age", 2.0 ** 53, _incidence("M", 40, "ami")), "ci_age_first",
     f"{INCIDENCE}: age must be below 2**53 in size; it is not on line [128]"),
    ("an unknown incidence sex", INCIDENCE,
     _written("sex", "X", _incidence("F", 15, "cancer")), "ci_age_first",
     f"{INCIDENCE}: sex must be M or F; it is not on line [432]"),
    ("an unknown cause", INCIDENCE,
     _written("cause", "flu", _incidence("M", 15, "other")), "ci_age_first",
     f"{INCIDENCE}: cause must be cancer, ami, stroke, other or ltc; it is not on line "
     f"[5]"),
    ("a cause missing an age", INCIDENCE, _dropped(_incidence("F", 70, "ami")),
     "ci_age_first", _causes_apart("no line holds sex F, cause ami, age 70")),
    ("a cause twice at an age", INCIDENCE, _repeated(_incidence("M", 99, "cancer")),
     "ci_age_first",
     _causes_apart("sex M, cause cancer, age 99 repeats on lines [422, 862]")),
    ("a cause missing", INCIDENCE, _dropped(lambda t: t["cause"] == "ltc"),
     "ci_age_first", _causes_apart("no line holds sex M, cause ltc, ages 15 to 100",
                                   "no line holds sex F, cause ltc, ages 15 to 100")),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]"),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5, _key_is("policy_year", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]"),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", math.nextafter(1.0, 2.0), _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]"),
    ("a lapse rate one float below 0", LAPSE,
     _written("lapse_rate", math.nextafter(0.0, -1.0), _key_is("policy_year", 7)),
     "lapse_last_year", LAPSE_RATE + "[8]"),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "low", _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]"),
    ("a policy year not whole", LAPSE,
     _written("policy_year", 2.5, _key_is("policy_year", 2)), "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]"),
    ("a policy year of 2**53", LAPSE,
     _written("policy_year", 2.0 ** 53, _key_is("policy_year", 7)), "lapse_last_year",
     f"{LAPSE}: policy_year must be below 2**53 in size; it is not on line [8]"),
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 4)),
     "lapse_last_year", _years_apart(7, "no line holds year 4")),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 2)), "lapse_last_year",
     _years_apart(7, "year 2 repeats on lines [3, 9]")),
    ("a policy year of 0", LAPSE, _written("policy_year", 0, _key_is("policy_year", 1)),
     "lapse_last_year",
     _years_apart(7, "year 0, below 1, is on lines [2]", "no line holds year 1")),
]


@pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``CI_KR_S`` reads a blank rate as NaN, which its cap would keep and every flow carry; an
    infinite one, which the cap reads as certain death; a key that is not whole, gapped or
    repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong row; a
    cause it does not sum as nothing; a table whose sex never reaches a rate of 1 as a
    frame with no end; and a lapse rate past 1 as a complex rate its cap cannot compare.
    Here the cell the projection asks first refuses each, naming the file, the column and
    its lines (:data:`UNREADABLE`), and so does a projection of a point that reads the
    table: the anchor cell, which reads the mortality and the incidence tables, or the
    표준형 point at 50%, on the lapse table.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, 3 if file == LAPSE else 1).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# A table's rate at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, each point that projects on it with its frame, and the terminal ages by
# sex, M then F, Data.omega_age() must hold, or None): each refused one float past the edge
# (:data:`UNREADABLE`).  The male rate at 40 is read by point 1, issued at 40, where 0 takes
# no life; a male rate of 1 at 109 moves the male terminal age a year earlier, and point
# 1's frame ends with it, 840 months, while point 2, the same cell female, keeps her 852;
# a female rate of 1 at 109 moves hers alone, point 2 to 840 and point 1 at 852 (M6's
# review, finding 5: a scan that took one sex's terminal age for both would carry the
# women past their own, or cut their frames short); an incidence of 0 at 40 for every
# cause pays no claim in point 1's first year, and one of 1, the cap at its edge, every
# life a claim the first month the wait lets it; and a lapse rate of 0 at the level tail
# leaves no surrender on the table points past their sixth year, and of 1 in year 2 lapses
# every survivor of point 3 there.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("M", 40)),
     "mort_age_first", {1: 852}, None),
    ("a mortality rate of 1 a year before the terminal age", MORT,
     _written("mort_rate", 1.0, _mort("M", 109)), "mort_age_first", {1: 840, 2: 852},
     [109, 110]),
    # The terminal age is the least age at which the rate is 1, whatever order the file
    # holds the sex's rows in, which Data accepts: read in the file's order, the first
    # such row of the reversed rows is 110, and the frame a year longer (M3's review,
    # finding 3).
    ("a mortality rate of 1 a year before the terminal age, the sex's rows reversed",
     MORT, _then(_written("mort_rate", 1.0, _mort("M", 109)),
                 _reversed_rows(lambda t: t["sex"] == "M")), "mort_age_first",
     {1: 840, 2: 852}, [109, 110]),
    ("a female mortality rate of 1 a year before the terminal age", MORT,
     _written("mort_rate", 1.0, _mort("F", 109)), "mort_age_first", {1: 852, 2: 840},
     [110, 109]),
    ("an incidence of 0 for every cause", INCIDENCE,
     _written("ci_rate", 0.0, _incidence("M", 40)), "ci_age_first", {1: 852}, None),
    ("an incidence of 1", INCIDENCE,
     _written("ci_rate", 1.0, _incidence("M", 40, "ami")), "ci_age_first", {1: 852}, None),
    ("a lapse rate of 0", LAPSE, _written("lapse_rate", 0.0, _key_is("policy_year", 7)),
     "lapse_last_year", {3: 852}, None),
    ("a lapse rate of 1", LAPSE, _written("lapse_rate", 1.0, _key_is("policy_year", 2)),
     "lapse_last_year", {3: 852}, None),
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
    project the frame of their own sex's (M6's review, finding 5).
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


def test_a_read_beyond_a_table_is_refused_naming_its_point(tmp_path):
    """A read below a table's ages is refused by the cell that reads it.

    ``CI_KR_S``'s lookups raise ``KeyError`` beyond a table, naming no point.  Here a rate
    at an attained age outside the table raises ``ValueError`` naming the point and the
    age: the mortality table cut to ages 41 to 110 leaves the anchor cell issued at 40 and
    the female point issued at 35 without the rate of their first year, and the incidence
    table cut likewise leaves them without their first year's incidence.  Each table's
    last age is read by the frame's last year at most, the mortality table's the terminal
    age each sex reaches, and the incidence table's the year before the CI cover ends.
    """
    for file, first in ((MORT, "mort_age_first"), (INCIDENCE, "ci_age_first")):
        cut = {file: _dropped(lambda t: t["age"] < 41)}
        model = _read_edited(tmp_path / first, lambda t: t, edits=cut)
        try:
            assert model.Data.cells[first]() == 41
            for point, age in ((1, 40), (4, 35)):
                _refused(_point(model, point).result_cf,
                         f"point_id {point}: {file} has no rate at attained age {age}")
        finally:
            _release_all(model)
            model.close()


def _float_keys(source, target, columns):
    """Write ``source``'s text to ``target`` with each whole number in ``columns`` written
    with a decimal point, ``35`` as ``35.0``, and every other cell's text as it is, so that
    no value but the keys passes through a parser and back."""
    import csv
    with open(source, encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    at = [rows[0].index(column) for column in columns]
    for row in rows[1:]:
        for i in at:
            if re.fullmatch(r"-?\d+", row[i]):
                row[i] = row[i] + ".0"
    with open(target, "w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, lineterminator="\n").writerows(rows)


FLOAT_KEYS = {TABLE: ("duration_mth", "issue_age", "prem_term", "pol_loan_year"),
              COHORTS: ("point_id", "s", "reduced"), MORT: ("age",), INCIDENCE: ("age",),
              LAPSE: ("policy_year",)}


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_ci_kr_s_reads_it(sec_model, tmp_path, grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``CI_KR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  The
    mortality and the incidence tables' ages, the lapse table's policy years, the model
    point table's ``duration_mth``, ``issue_age``, ``prem_term`` and ``pol_loan_year``, and
    the companion's ``point_id``, ``s`` and ``reduced`` are written as floats, every other
    cell's text as committed (:func:`_float_keys`), and every committed point projects
    what the committed tables project, exactly: :data:`KEYED_POINTS` by default, and the
    others with the full grid.
    """
    folder = _sec_inputs(tmp_path, _committed())
    for file, columns in FLOAT_KEYS.items():
        _float_keys(model_path(SEC).parent / file, folder.parent / file, columns)
    model = mx.read_model(folder, name=_name("float_keys"))
    try:
        assert model.Data.model_point_table()["duration_mth"].dtype == float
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


# The mortality caps, min(q f, 1.0) on the table rate and min(q c, 1.0) on the post-CI
# rate, each with its bound second (M0 item 0).  At the shipped tables the first binds only
# at the terminal age, where the rate is 1 whatever the factor, and the second from
# attained age 101 on the anchor, past its CI cover, where the table rate times 3 passes 1.
# So the first binds through the product: a mortality factor of 1.2 on the anchor cell
# takes the annual rate past 1 at attained age 109, policy month 828, the year before the
# terminal age (CAPPED_FACTOR), where the post-CI factor, 3, has the cohort bound at 0.9954
# at 99, the last age inside CI cover, below 1; and the post-CI cap's first month on the
# 표준형 point at the shipped factors, POST_CI_CAP, a year past the CI cover's end.  S's
# points alone, in copies of S's table, and the same columns on the committed twins.
CAPPED_FACTOR = 1.2
CAPPED_MTH = 12 * (109 - 40)    # the first month at attained age 109, where q f passes 1
POST_CI_CAP = 12 * (101 - 40)   # the first month at attained age 101, where q c passes 1


def test_the_mortality_caps_bind_in_both_models(tmp_path):
    """Where an annual mortality product passes 1, both models' rate is 1.

    On the anchor cell at a mortality factor of :data:`CAPPED_FACTOR`, ``CI_KR_S``'s
    product of the factor and the table rate passes 1 in policy month :data:`CAPPED_MTH`,
    at attained age 109, and below it before; both models' ``mort_rate`` is the float 1.0
    through that year, the float, not the int 1, which compares equal to it, and the
    monthly rate spreads its deaths uniformly, ``1 / (12 - j)``, so that every pre-CI life
    in force at its start dies in it and none is in force after it.  On the 표준형 point at
    50%, male 40 at the shipped factors, the post-CI rate, the table's times 3, passes 1 at
    attained age 101, policy month :data:`POST_CI_CAP`, a year past the CI cover's end, so
    no cohort is formed after it: both models' ``mort_rate_ci`` is the float 1.0 through
    that year, every post-CI life dying in it (on the anchor at 1.2 it binds at 100, the
    first age past CI cover).  The twins in SEC are S's in every report, to 1e-9 relative
    with no absolute floor, and every report holds finite floats alone.
    """
    s_table = _s_table().loc[[1, 3]].assign(mort_adj=[CAPPED_FACTOR, 1.0])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_table),
                      name=_name("capped_s"))
    rows = _committed().loc[[1, 3]].assign(mort_adj=[CAPPED_FACTOR, 1.0])
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows,
                                    _committed_cohorts().iloc[0:0]),
                        name=_name("capped"))
    try:
        sp, p = _point(s, 1), _point(sec, 1)
        product = [sp.mort_be_factor() * sp.mort_rate_base(t) for t in range(852)]
        assert next(t for t in range(852) if product[t] > 1.0) == CAPPED_MTH
        assert sp.age(CAPPED_MTH) == 109
        year = range(CAPPED_MTH, CAPPED_MTH + 12)
        for proj in (sp, p):
            assert all(proj.mort_rate(t) < 1.0 for t in range(CAPPED_MTH))
            assert [(type(proj.mort_rate(t)), proj.mort_rate(t)) for t in year] == (
                [(float, 1.0)] * 12)
            assert [proj.mort_rate_mth(t) for t in year] == [1.0 / (12 - j)
                                                            for j in range(12)]
            assert proj.pols_if(CAPPED_MTH) > 0.0 == proj.pols_if(CAPPED_MTH + 12)
        sq, q = _point(s, 3), _point(sec, 3)
        assert sq.age(POST_CI_CAP) == 101
        post = range(POST_CI_CAP, POST_CI_CAP + 12)
        for proj in (sq, q):
            assert all(proj.mort_rate_ci(t) < 1.0 for t in range(POST_CI_CAP))
            assert [(type(proj.mort_rate_ci(t)), proj.mort_rate_ci(t)) for t in post] == (
                [(float, 1.0)] * 12)
            assert proj.pols_if_ci(POST_CI_CAP) > 0.0 == proj.pols_if_ci(POST_CI_CAP + 12)
        for mine, theirs in ((p, sp), (q, sq)):
            for report in ("result_cf", "result_pols", "result_val"):
                frame = mine.cells[report]()
                assert frame_mismatches(theirs.cells[report](), frame, atol=0.0) == []
                assert np.isfinite(frame.to_numpy(dtype=float)).all(), report
        del sp, p, sq, q
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# Each cap at its bound and one float either side of it, as (the cap, the tables' edits,
# the twin's other columns, the column moved, the call on the committed twin, the twin, and
# (the value moved, the call's) one float inside the cap, at it and one float past it).
# Each rate it bounds is written at 0.8, so that a factor of 1.25 takes the product to
# exactly 1.0, and one float either side of 1.25 takes it one float either side of 1.0;
# the factor is a column, which the models read with pandas' default parser, and that
# parser reads each of the three exactly, in 3.0.5, which reads the float below a power of
# two, 2.0's, as 2.0, and in 3.1.2, which reads every float exactly.  The mortality cap: the male rate at attained age 40, point 1's at issue,
# the post-CI factor put at 0.5 so that the cohort bound stays below 1.  The post-CI cap:
# the male rate at 101, past the CI cover, read at POST_CI_CAP, the post-CI factor moved,
# its cohort bound inside the cover at most 0.35.  The incidence cap: the male cancer
# incidence at 40 and every other cause there at 0, so that the year's total is 0.8, read
# by ci_rate, the incidence factor moved.
CAP_EDGES = [
    ("the mortality cap, min(q f, 1.0)", {MORT: _written("mort_rate", 0.8, _mort("M", 40))},
     {"mort_ci_factor": 0.5}, "mort_adj", ("mort_rate", (0,)), 1,
     ((math.nextafter(1.25, 0.0), math.nextafter(1.0, 0.0)), (1.25, 1.0),
      (math.nextafter(1.25, 2.0), 1.0))),
    ("the post-CI mortality cap, min(q c, 1.0)",
     {MORT: _written("mort_rate", 0.8, _mort("M", 101))}, {}, "mort_ci_factor",
     ("mort_rate_ci", (POST_CI_CAP,)), 1,
     ((math.nextafter(1.25, 0.0), math.nextafter(1.0, 0.0)), (1.25, 1.0),
      (math.nextafter(1.25, 2.0), 1.0))),
    ("the pricing's post-CI mortality cap, min(q c, 1.0)",
     {MORT: _written("mort_rate", 0.8, _mort("M", 101))}, {}, "mort_ci_factor",
     ("mort_rate_ci_base", (POST_CI_CAP,)), 1,
     ((math.nextafter(1.25, 0.0), math.nextafter(1.0, 0.0)), (1.25, 1.0),
      (math.nextafter(1.25, 2.0), 1.0))),
    ("the incidence cap, min(i f, 1.0)",
     {INCIDENCE: _then(_written("ci_rate", 0.0, _incidence("M", 40)),
                       _written("ci_rate", 0.8, _incidence("M", 40, "cancer")))},
     {}, "ci_adj", ("ci_rate", (0,)), 1,
     ((math.nextafter(1.25, 0.0), math.nextafter(1.0, 0.0)), (1.25, 1.0),
      (math.nextafter(1.25, 2.0), 1.0))),
]


@pytest.mark.parametrize("cap, edits, columns, moved, call, s_point, cases", CAP_EDGES,
                         ids=[c[0] for c in CAP_EDGES])
def test_each_cap_is_held_at_its_bound_and_one_float_either_side(tmp_path, cap, edits,
                                                                 columns, moved, call,
                                                                 s_point, cases):
    """A cap keeps a value one float inside it, and gives its bound at the bound and one
    float past it (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    On :data:`CAP_EDGES`' tables, the value each cap bounds is one float inside the bound,
    exactly the bound, and one float past it, as the column moves: each rate is the product
    one float below 1.0, and 1.0 at and one float past it, the float.  A cap compared with
    an offset, or one that kept the value at the bound only by a strict test that returns
    another number past it, would part at one of the three.  The twin's row is the
    committed one, edited for each value, read afresh.  The lapse caps take no such test:
    the table's rate past 1 is ``Data``'s to refuse, the post-CI surrender reaching 1 the
    frame's, and the log-linear curve is held below 1 by its domain.
    """
    cell, args = call
    label = _label(_committed(), "twin", s_point, 0)
    fixed = _then(*(_set(column, [label], value) for column, value in columns.items()))
    for number, (value, want) in enumerate(cases):
        model = _read_edited(tmp_path / str(number),
                             _then(fixed, _set(moved, [label], value)), edits=edits)
        try:
            p = _point(model, label)
            got = p.cells[cell](*args)
            assert (type(got), got) == (float, want), (value, got)
            del p
        finally:
            _release_all(model)
            model.close()


def _nan_in_month(u):
    """NaN in every month: a formula a test puts in place of a cell's, read in the Space's
    namespace."""
    return float("nan")


def _nan_at_month_end(d):
    """NaN at every policy month-end."""
    return float("nan")


def _nan_value():
    """NaN, a cell of no argument's."""
    return float("nan")


def _nan_in_month_t(t):
    """NaN in every month of the valuation clock."""
    return float("nan")


def _nan_at_age_and_cause(y, cause):
    """NaN at every attained age and cause."""
    return float("nan")


def _nan_of_cohort(j):
    """NaN for every cohort carried."""
    return float("nan")


def _nan_of_label(s, reduced):
    """NaN for every cohort formed, full or 감액."""
    return float("nan")


def _nan_of_full_cohort(j):
    """NaN for every full cohort carried, and each 감액 cohort's nominal as the companion
    holds it."""
    if j > ci_cohorts_reduced_held():                                # noqa: F821
        return float("nan")
    return float(data.resid_nominal_pp_init()[idx, j])               # noqa: F821


# A NaN sent to each cap and floor written with the value first, its bound second, so that a
# NaN stays NaN, as (the bound, the cell whose formula is replaced by one that returns NaN,
# or the Reference set to NaN, the committed point whose row reads it, and the calls that
# must give the float NaN).  The mortality caps read the table rate, the incidence caps the
# causes' total and the year's, the 감액's share its breast share, the lapse caps the curve,
# the table and the ultimate rate, the waiting period's clamp its days, the benefit's floors
# the sum assured, the value's floor the surrender charge, the post-CI death benefit's floor
# its nominal, carried and formed, the death benefits' and the surrenders' floors the loan
# carried, the post-CI deaths cohort by cohort under it, and the checks' residuals each
# limb they cap; no accepted input makes any of them NaN, Data refusing a NaN in a table or
# a column and proj_len() a Reference not finite, so each formula is replaced, or the
# Reference set where nothing asks proj_len() first.  A bound or a floor written the other
# way would turn each NaN into the bound: a blank input read as certain death, as every
# life a claim, as no lapse, as no wait, as no value, or as no death benefit and no
# surrender (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*; M3's review, finding 8).
# The table rate is replaced at the policy month, mort_rate_base, rather than at the age
# the frame's bound on the post-CI mortality reads, which refuses a NaN there (its test).
# This form runs compiled unchanged, since a compiled ItemSpace takes the formulas it is
# built from.
NAN_BOUNDS = [
    ("the mortality caps, min(q f, 1.0) and min(q c, 1.0)",
     ("mort_rate_base", _nan_in_month), ("twin", 1, 0),
     [("mort_rate", (0,)), ("mort_rate_mth", (0,)), ("mort_rate_ci", (0,)),
      ("mort_rate_ci_base", (0,)), ("pols_if", (1,))]),
    ("the incidence cap, min(i f, 1.0)", ("ci_rate_base", _nan_in_month), ("twin", 1, 0),
     [("ci_rate", (0,)), ("ci_rate_mth", (2,)), ("pols_ci", (2,))]),
    ("the value's floor, max(V - SC, 0.0)", ("surr_chg_pp", _nan_at_month_end),
     ("twin", 1, 0), [("cv_std_pp", (1,)), ("cv_pp", (1,)), ("cv_pp_ci", (1,)),
                      ("claims", (0, "LAPSE"))]),
    ("the benefits' floors under the loan, max(B - L, 0.0)", ("loan_pp_init", _nan_value),
     ("derived", 7, 425), [("loan_pp", (425,)), ("claims", (0, "DEATH")),
                           ("claims", (0, "DEATH_CI")), ("claims", (0, "LAPSE")),
                           ("claims", (0, "LAPSE_CI"))]),
    ("the causes' total's cap, min(total, 1.0)", ("ci_rate_at_age", _nan_at_age_and_cause),
     ("twin", 1, 0), [("ci_rate_base", (0,)), ("ci_rate_mth_base", (3,))]),
    ("the 감액's share's cap, min(b c / i, 1.0)", ("breast_share", _nan_value),
     ("twin", 1, 0), [("ci_reduced_share", (3,)), ("pols_ci_in", (3, 1))]),
    ("the log-linear lapse's cap, min(l e^(-lam y), 1.0)", ("prem_end", _nan_value),
     ("twin", 1, 0), [("lapse_rate", (0,)), ("lapse_rate_mth", (0,))]),
    ("the lapse table's cap, min(l, 1.0)", ("lapse_rate_base", _nan_in_month),
     ("twin", 3, 0), [("lapse_rate", (0,)), ("lapse_rate_mth", (0,))]),
    ("the post-CI lapse's cap, min(c l, 1.0)", ("lapse_rate_ult", _nan_value),
     ("twin", 1, 0), [("lapse_rate_ci", (0,)), ("lapse_rate_ci_mth", (0,))]),
    ("the waiting period's clamp, min(max(x, 0.0), 1.0)", ("ci_wait_days", math.nan),
     ("twin", 1, 0), [("ci_wait_factor_mth", (2,)), ("ci_rate_mth_base", (2,))]),
    ("the benefit's floors, max(SA, P paid, c V)", ("sum_assured", _nan_value),
     ("twin", 1, 0), [("base_benefit_pp", (1,)), ("accel_benefit_pp", (1, 0)),
                      ("claims", (0, "DEATH"))]),
    ("the post-CI benefit's floor on a cohort carried, max(N, c V)",
     ("resid_nominal_pp_init", _nan_of_cohort), ("derived", 1, 13),
     [("resid_db_total_pp", (0,)), ("claims", (0, "DEATH_CI")),
      ("check_resid_floor_resid", (11,))]),
    ("the post-CI benefit's floor on a cohort formed, max(N, c V)",
     ("resid_nominal_pp", _nan_of_label), ("twin", 1, 0),
     [("resid_db_total_pp", (5,)), ("claims", (5, "DEATH_CI")),
      ("check_resid_floor_resid", (12,))]),
    ("the carve-out residual's cap, min(CV' - CV, 0.0)", ("cv_pp_ci", _nan_at_month_end),
     ("twin", 1, 0), [("check_cv_carve_out_resid", (1,))]),
    ("the post-CI floor residual's caps, min(D - N, 0.0) and min(D - c V n, 0.0)",
     ("resid_db_total_pp", _nan_in_month_t), ("twin", 1, 0),
     [("check_resid_floor_resid", (5,))]),
    # Each limb and each loop's floor alone, the NaN reaching it by no other path (M5's
    # review, finding 6): the nominal limb at 211, where the floor binds every cohort and the
    # benefit paid is the floor times the count; the floor limb at 13, off the cohorts'
    # anniversaries, where the benefit takes each nominal, max(N, NaN) being N; a formed
    # cohort's floor under the loan in the post-CI deaths, on the loan point at 425, whose
    # loan falls among the residuals from month 0; and a carried full cohort's floor in the
    # benefit paid, at the first month the anchor's floor lies between its nominals.
    ("the post-CI floor residual's nominal limb, min(D - N, 0.0)",
     ("resid_nom_total_pp", _nan_in_month_t), ("twin", 1, 0),
     [("check_resid_floor_resid", (211,))]),
    ("the post-CI floor residual's floor limb, min(D - c V n, 0.0)",
     ("resid_floor_mult", _nan_value), ("twin", 1, 0),
     [("check_resid_floor_resid", (13,))]),
    ("a formed cohort's floor under the loan, max(max(N, c V) - L, 0.0)",
     ("resid_nominal_pp", _nan_of_label), ("derived", 7, 425),
     [("claims", (1, "DEATH_CI"))]),
    ("a carried full cohort's floor in the benefit paid, max(N, c V)",
     ("resid_nominal_pp_init", _nan_of_full_cohort), ("derived", 1, 13),
     [("resid_db_total_pp", (65,))]),
]


@pytest.mark.parametrize("bound, replaced, row, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_or_a_floor_stays_nan(bound, replaced, row, calls):
    """A NaN that reaches a cap or a floor stays NaN, and is not read as the bound.

    ``min`` and ``max`` keep their first argument unless a later one compares past it, in
    modelx and compiled alike, and no comparison with NaN holds, so with the bound first
    each would turn a NaN into the bound.  Each cap is written with its bound second, as
    ``CI_KR_S`` writes them since M0, and each floor with its value first, where
    ``CI_KR_S`` wrote ``max(0.0, x)``, and the waiting period's clamp, which ``CI_KR_S``
    writes ``min(1.0, max(0.0, x))``, so that a NaN reaches the checks
    (:data:`NAN_BOUNDS`): the cell that feeds it has its formula replaced by NaN, or the
    Reference is set to NaN, on a model read for the test, and every call must give the
    float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        cell, formula = replaced
        if cell in model.Projection.cells:
            model.Projection.cells[cell].formula = formula
        else:
            setattr(model.Projection, cell, formula)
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


def test_a_nan_reaching_a_bound_of_the_frame_is_refused():
    """A NaN that reaches the frame's bound on the post-CI mortality, or on the post-CI
    surrender, is refused, not read as within it.

    Each bound is written ``not x < 1.0``, which a NaN fails, where ``x >= 1.0`` would pass
    it: with the table rate at an age replaced by NaN, on a model read for the test, the
    anchor is refused at its issue age, its first age inside CI cover; and with the
    ultimate lapse rate replaced by NaN, on another, at the post-CI surrender.
    """
    for cell, formula, message in (
            ("mort_rate_at_age", _nan_in_month,
             "reaches 1 at attained age 40, inside CI cover"),
            ("lapse_rate_ult", _nan_value, "the post-CI annual surrender rate")):
        model = mx.read_model(model_path(SEC), name=_name("nan_bound"))
        try:
            model.Projection.cells[cell].formula = formula
            _refused(_point(model, 1).proj_len, message)
        finally:
            _release_all(model)
            model.close()


# The residual's formulas that are NaN at the first and at the last index of each check's
# range, and 0 elsewhere, each read in the Space's namespace: the frame, t = 0 to
# proj_len() - 1, for the checks of t; and for those of the policy month-end, the
# month-ends they read from d_base(), the account's roll-forward to end_mth() - 1, the
# loan's to end_mth() - 2, and the carve-out to end_mth().
def _nan_at_the_first_month(t):
    """NaN at ``t = 0``, the first month of a check's range."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """NaN in the frame's last month, ``proj_len() - 1``."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_first_month_end(d):
    """NaN at ``d_base()``, the first month-end the value checks read."""
    return float("nan") if d == d_base() else 0.0                    # noqa: F821


def _nan_at_the_last_account_month_end(d):
    """NaN at ``end_mth() - 1``, the last month-end the account's roll-forward reads."""
    return float("nan") if d == end_mth() - 1 else 0.0               # noqa: F821


def _nan_at_the_last_loan_month_end(d):
    """NaN at ``end_mth() - 2``, the last month-end the loan's roll-forward reads."""
    return float("nan") if d == end_mth() - 2 else 0.0               # noqa: F821


def _nan_at_the_end_of_cover(d):
    """NaN at ``end_mth()``, the last month-end the carve-out reads."""
    return float("nan") if d == end_mth() else 0.0                   # noqa: F821


_IN_THE_FRAME = (_nan_at_the_first_month, _nan_in_the_last_month)

# Each check, its residual, and the formulas that make the residual NaN at the first and at
# the last index of the check's own range.
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid", _IN_THE_FRAME),
          ("check_ci_state_roll_fwd", "check_ci_state_roll_fwd_resid", _IN_THE_FRAME),
          ("check_decrement_sum", "check_decrement_sum_resid", _IN_THE_FRAME),
          ("check_pol_val_roll_fwd", "check_pol_val_roll_fwd_resid",
           (_nan_at_the_first_month_end, _nan_at_the_last_account_month_end)),
          ("check_accel_complement", "check_accel_complement_resid", _IN_THE_FRAME),
          ("check_resid_floor", "check_resid_floor_resid", _IN_THE_FRAME),
          ("check_cv_carve_out", "check_cv_carve_out_resid",
           (_nan_at_the_first_month_end, _nan_at_the_end_of_cover)),
          ("check_loan_roll_fwd", "check_loan_roll_fwd_resid",
           (_nan_at_the_first_month_end, _nan_at_the_last_loan_month_end)),
          ("check_net_cf", "check_net_cf_resid", _IN_THE_FRAME))
assert [check for check, _, _ in CHECKS] == list(CHECK_CELLS)


def _range_of(p, resid):
    """The arguments ``resid``'s check reads it at on ``p``, in its order."""
    end, base = p.end_mth(), p.d_base()
    return {"check_pol_val_roll_fwd_resid": range(base, end),
            "check_loan_roll_fwd_resid": range(base, end - 1),
            "check_cv_carve_out_resid": range(base, end + 1)}.get(resid,
                                                                   range(p.proj_len()))


@pytest.mark.parametrize("check, resid, formulas", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, formulas):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its range, which no NaN passes, as
    ``CI_KR_S``'s is; but no input the frame accepts gives most residuals a NaN, so each
    residual's formula is replaced, on a model read for the test, by one that is NaN at one
    index and 0 at every other: the first of the check's own range, then its last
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
                    # The last covered month's row rolls the loan over no month-end.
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


# The residual's formulas that are NaN at the index just outside each end of a check's
# range, and 0 elsewhere: the month before the frame and the month after it for the checks
# of t; the month-end before d_base() for the checks of the policy month-end, and after each
# one's last, end_mth() for the account's roll-forward, end_mth() - 1 for the loan's and
# end_mth() + 1 for the carve-out.
def _nan_before_the_frame(t):
    """NaN at ``t = -1``, the month before every frame."""
    return float("nan") if t == -1 else 0.0


def _nan_after_the_frame(t):
    """NaN at ``t = proj_len()``, the month after the frame."""
    return float("nan") if t == proj_len() else 0.0                  # noqa: F821


def _nan_before_the_first_month_end(d):
    """NaN at ``d_base() - 1``, history before the month-end the point opens at."""
    return float("nan") if d == d_base() - 1 else 0.0                # noqa: F821


def _nan_past_the_account_roll(d):
    """NaN at ``end_mth()``, past the account's roll-forward."""
    return float("nan") if d == end_mth() else 0.0                   # noqa: F821


def _nan_past_the_loan_roll(d):
    """NaN at ``end_mth() - 1``, past the loan's roll-forward."""
    return float("nan") if d == end_mth() - 1 else 0.0               # noqa: F821


def _nan_past_the_end_of_cover(d):
    """NaN at ``end_mth() + 1``, past the carve-out's last month-end."""
    return float("nan") if d == end_mth() + 1 else 0.0               # noqa: F821


_OUTSIDE_THE_FRAME = (_nan_before_the_frame, _nan_after_the_frame)

# Each check, its residual, and the formulas NaN just outside its range, either end.
OUTSIDE = tuple(
    (check, resid, {"check_pol_val_roll_fwd_resid": (_nan_before_the_first_month_end,
                                                      _nan_past_the_account_roll),
                    "check_loan_roll_fwd_resid": (_nan_before_the_first_month_end,
                                                  _nan_past_the_loan_roll),
                    "check_cv_carve_out_resid": (_nan_before_the_first_month_end,
                                                 _nan_past_the_end_of_cover)}.get(
        resid, _OUTSIDE_THE_FRAME))
    for check, resid, _ in CHECKS)


@pytest.mark.parametrize("check, resid, formulas", OUTSIDE, ids=[c[0] for c in OUTSIDE])
def test_a_check_reads_no_residual_outside_its_range(check, resid, formulas):
    """Each check reads its residual over its own range and no index outside it.

    The month-ends before :func:`d_base` are history the point does not carry, and the
    months outside the frame are no part of it, so a check whose loop began a month early
    or ran a month late would hold a residual the row has no business closing.  On a model
    read for the test, each residual's formula is replaced by one that is NaN just outside
    one end of the check's range and 0 everywhere else (:data:`OUTSIDE`), and on every
    committed point the check is still the bool True: no NaN reached it.  With
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`, which puts the NaN at
    each end inside, this holds each range exactly.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_outside"))
    try:
        for formula in formulas:
            model.Projection.cells[resid].formula = formula
            for key in point_keys(model):
                p = projection(model, key)
                assert p.cells[check]() is True, (key, formula.__name__)
                del p
                _release(model, key)
    finally:
        _release_all(model)
        model.close()




def _at_the_probe_in_month(t):
    """``probe_tol`` in every month: a formula a test puts in place of a residual's, the
    Reference the test sets."""
    return probe_tol                                                 # noqa: F821


def _at_the_probe_in_policy_month(u):
    """``probe_tol`` in every policy month."""
    return probe_tol                                                 # noqa: F821


def _at_the_probe_at_month_end(d):
    """``probe_tol`` at every policy month-end."""
    return probe_tol                                                 # noqa: F821


# The formula put in place of a residual's, by the residual's own parameter; and the lives
# twin 1 is read at by the tolerance test, so that a tolerance scaled by the lives on the
# books is held at more than one.
PROBES = {"t": _at_the_probe_in_month, "u": _at_the_probe_in_policy_month,
          "d": _at_the_probe_at_month_end}
PROBE_LIVES = 1000.0


def test_each_residual_floor_is_a_tenth_of_its_checks_tolerance(tmp_path):
    """Each residual's floor is a tenth of the tolerance its own check holds it to
    (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, as the review of M9 extended it;
    M5's review, finding 7, after WholeLife's rework).

    On a model read for the test, twin 1 counting :data:`PROBE_LIVES` policies, each
    residual's formula is replaced by one returning a Reference the test sets,
    ``probe_tol`` (:data:`PROBES`): at the tolerance :func:`_tolerance` gives, on twin 1,
    twin 6 at the largest cover and the core's points, each check is True, and at the
    float above it False.  So the floors, a tenth of it (:func:`_residual_floor`), follow
    each check's own tolerance, its References, the cover and the lives on the books, the
    post-CI floor's and the cash flows' among them on a row of more than one life; and a
    check whose tolerance moved would part from its floor here.
    """
    model = _read_edited(tmp_path, _set("policy_count", [1], PROBE_LIVES))
    try:
        model.Projection.probe_tol = 0.0
        for check, resid, _ in CHECKS:
            keyed = model.Projection.cells[resid].parameters[0]
            model.Projection.cells[resid].formula = PROBES[keyed]
        for label in (1, 6, *CORE_POINTS):
            for check, resid, _ in CHECKS:
                p = _point(model, label)
                if not list(_range_of(p, resid)):
                    continue
                tol = _tolerance(p, resid)
                if label == 1:
                    assert max(p.pols_on_books(), 1.0) == PROBE_LIVES
                assert _residual_floor(p, resid) == FLOOR_SHARE * tol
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


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 13 is in policy year 2 at attained 보험나이 41
    at ``t = 0``, has 839 months of cover left, its values opening at month-end 13, and is
    on the books from ``t = 0`` with no new business, its count the pre-CI policies and the
    cohorts'.  The loan point issued 13 months on has nothing in force and nothing to do
    before ``t = 13``, and a frame of 805 months.  The anchor cell in its last covered
    month has a one-month frame, at the terminal age, in which every life dies, so that
    nothing is carried into ``t = 1``, as S carries nothing into its ``pols_if(852)``.  A
    timing or a kind the model does not know is refused rather than answered with another
    number.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 851)] == [0, 1, 851]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len(), twin.d_base()) == (852, 852, 0)
    old = _row(sec_model, "derived", 1, 13)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0), old.d_base()) == (
        13, 2, 41, 13)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (839, 0, 0.0)
    assert old.is_active(838) and not old.is_active(839)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count() + old.pols_if_ci(0)
    assert old.pols_if_ci(0) > 0.0
    fut = _row(sec_model, "future", 7, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len(), fut.d_base()) == (
        -13, 13, 805, 0)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 851)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 110, 71)
    bef_nb, aft = _code(last, "BEF_NB"), _code(last, "AFT_DECR")
    assert last.mort_rate_mth(0) == 1.0 and last.pols_death(0) == last.pols_if(0) > 0.0
    assert last.pols_if_at(0, aft) == 0.0
    assert last.pols_if_at(1, bef_nb) == 0.0 == last.pols_if(1)
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")
    _refused(lambda: old.claims(0, "MATURITY"), "invalid kind")


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """The acquisition expense and the initial commission, per policy issued, in the issue
    month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``expense_acq policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in
    every other month, to 1e-9, and the commission beyond its renewal part is
    ``comm_init_rate premium_pp() policy_count()`` there and 0 elsewhere: the twins of S's
    new business bear both at ``t = 0``, the point issued 13 months on at ``t = 13``, and
    the points already in force never, though on the valuation clock their row 0 is ``t =
    0``.  ``CI_KR_S`` charges both at ``t = 0`` on the count in force there, which on a
    point issued at the valuation date is the issued count, so the twins agree with S at
    any count.  Both are read from the point's own premium, not from a month passed as
    ``t``: the point issued 13 months on bears what its twin issued now bears.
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
        renew = [p.comm_renewal_rate * p.premiums(t)
                 if p.is_active(t) and 12 <= p.duration_mth(t) < p.prem_period_mths()
                 else 0.0 for t in ts]
        init = [p.commissions(t) - renew[t] for t in ts]
        assert init == pytest.approx(
            [p.comm_init_rate * p.premium_pp() * p.policy_count() if t == issue else 0.0
             for t in ts], abs=1e-9), point_id
        assert (issue in ts) == (sum(init) > 0.0), point_id
    fut, twin = _row(sec_model, "future", 7, -13), _row(sec_model, "twin", 7, 0)
    assert fut.premium_pp() == twin.premium_pp()
    assert fut.commissions(13) == twin.commissions(0)
    maint = fut.expense_maint * fut.inflation_factor(13) * fut.pols_if(13)
    assert (fut.expenses(13) - maint
            == twin.expenses(0) - twin.expense_maint * twin.pols_if(0))


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts in policy year 2 and ends at 납입완료, on the policy clock.

    ``CI_KR_S`` tests its own month, which is the policy's only on a point issued at ``t =
    0``.  On the anchor cell valued at 13, in policy year 2, renewal commission is paid
    from ``t = 0``; on the loan point issued 13 months on, from ``t = 25``, its first
    anniversary, and not at ``t = 14 .. 24``, though they are past the valuation date's
    twelfth month; and the anchor cell valued at 240, 납입완료, pays none, where the
    premium has stopped, as its twin pays its last at policy month 239.
    """
    old, fut = _row(sec_model, "derived", 1, 13), _row(sec_model, "future", 7, -13)
    assert old.premiums(0) > 0.0
    assert old.commissions(0) == pytest.approx(0.03 * old.premiums(0), rel=1e-12)
    assert all(fut.commissions(t) == 0.0 for t in range(14, 25))
    assert fut.premiums(25) > 0.0
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-12)
    end = _row(sec_model, "derived", 1, 240)
    assert end.commissions(0) == 0.0 == end.premiums(0)
    twin = _row(sec_model, "twin", 1, 0)
    assert twin.commissions(239) == pytest.approx(0.03 * twin.premiums(239), rel=1e-12)
    assert twin.premiums(239) > 0.0 == twin.premiums(240) == twin.commissions(240)


def test_the_premium_and_the_suppression_run_on_the_policy_clock(sec_model):
    """The premium is payable to 납입완료, policy month ``12 m``, and the 저해지 surrender
    value steps up there, wherever the frame opens.

    ``CI_KR_S``'s premium tests its month against ``12 m`` and its suppression its
    month-end, the policy's only on a point issued at ``t = 0``.  The anchor cell valued at
    240 pays nothing in its frame, and its value is the 표준형 value at every month-end of
    it, ``result_val``'s first row holding the month-end 241; the anchor valued at 211 pays
    to ``t = 28``, policy month 239, and none from ``t = 29``, its value suppressed to half
    at month-end 239 and whole at 240; and the point issued at 15, valued at 1,020, past its
    30년납, pays nothing.  Their twins pay to policy month 239, and step at 240.
    """
    paid_up = _row(sec_model, "derived", 1, 240)
    assert all(paid_up.premiums(t) == 0.0 for t in range(paid_up.proj_len()))
    assert {paid_up.cv_mult(d) for d in range(240, paid_up.end_mth() + 1)} == {1.0}
    assert paid_up.result_val()["cv_pp"].iloc[0] == paid_up.cv_std_pp(241) > 0.0
    paying = _row(sec_model, "derived", 1, 211)
    assert paying.premiums(28) > 0.0 == paying.premiums(29)
    assert (paying.cv_mult(239), paying.cv_mult(240)) == (0.5, 1.0)
    assert paying.cv_pp(239) == 0.5 * paying.cv_std_pp(239)
    young = _row(sec_model, "derived", 5, 1020)
    assert all(young.premiums(t) == 0.0 for t in range(young.proj_len()))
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


HEADER = ("CI_KR_SEC - CI boheom (jungdae jilbyeong boheom, critical illness), KRW, "
          "monthly grid, boheom nai, t = 0 the valuation date")
ANCHOR = ("M40 CI boheom to boheom nai 110, CI cover to 100, 20-year premium term, "
          "jeohaeji hwangeup-hyeong (low surrender value), k = 0.50, cover 100,000,000 "
          "KRW, seonjigeup biyul 80%, floor 1.05 x account, gamaek on first-year breast "
          "cancer, yejeong iyul 2.50%, waiver")
LOAN_POINT = ("M45 CI boheom to boheom nai 110, CI cover to 100, 20-year premium term, "
              "jeohaeji hwangeup-hyeong (low surrender value), k = 0.50, cover "
              "150,000,000 KRW, seonjigeup biyul 80%, floor 1.05 x account, gamaek on "
              "first-year breast cancer, yejeong iyul 2.50%, waiver, policy loan at year "
              "12")


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path,
                                                                 grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed in the table and the companion
    together, every point projects what the committed table projects, in ``result_cf``,
    ``result_pols`` and ``result_val``, to 1e-12, and ``run_sec.py``, run beside that
    extract, prints the point without saying where it came from.  On every shipped row in
    force ``source_mth`` equals ``duration_mth``, so a formula that read the one for the
    other would pass every test that leaves ``duration_mth`` as generated.  And a refusal
    names the extract's label.  The default run compares :data:`CORE_POINTS` and runs the
    runner and the refusal, and the full grid compares the other points.
    """
    extract, cohorts = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract, cohorts)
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
    label = extract.index[extract["policy_id"] == "CI-KR-0001-M13"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 13).pols_if(0)
    assert out.splitlines()[:3] == [
        HEADER,
        f"model point {label}: CI-KR-0001-M13 - {ANCHOR}",
        f"at the valuation date: in force 13 months: policy year 2, boheom nai 41, "
        f"{count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "CI-KR-0001-M851"][0]
    moved = _set("duration_mth", [last], 853)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, cohorts),
                          name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 853 is at or past the end of cover, "
                 f"policy month 852")
    finally:
        _release_all(model)
        model.close()


# The columns no cell or check reads (JPLIB-SEC-PLAN.md §4, *Decided at the review of the
# Close's first part*, its first item: a column nothing reads is accepted, and the page
# names it).  ``Data`` refuses by name a table without any column a formula or a check
# reads, as the malformed cases hold, and accepts one without any other; and the page says
# which of those it names ``run_sec.py``'s report reads.

# The count words that number a page's list, "four" before four names, "the three" before
# three.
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
    must take out that column and no other.  Each column is held once by a case of its
    own, named for it, ``"no ... column"``, and may be held again by a case of the rules'
    order, which breaks rule 1 beside a later one; it is counted once.
    """
    refused = []
    for case, edit, message in cases:
        found = re.fullmatch(r"(?:\{file\}|" + re.escape(file) + r") has no (\w+) column",
                             message)
        if found is not None:
            gone = set(_columns(committed)) - set(_columns(edit(committed.copy())))
            assert gone == {found.group(1)}, (case, gone)
            if case == f"no {found.group(1)} column":
                assert found.group(1) not in refused, (case, refused)
                refused.append(found.group(1))
            else:
                assert case.endswith("(rules 1, 2)"), case
    return refused


def _page_tables():
    """The model's own tables, ``{file: (the committed table, its malformed cases)}``."""
    return {TABLE: (_committed(), MALFORMED),
            COHORTS: (_committed_cohorts(), MALFORMED_COHORTS)}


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
    model point table and :data:`MALFORMED_COHORTS`' for the companion, each case's edit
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
    romanized "CI boheom", the surrender forms "jeohaeji hwangeup-hyeong" and their kin,
    the acceleration "seonjigeup biyul", the age basis "boheom nai", amounts in KRW, as
    ``run.py`` prints ``CI_KR_S``.  The numbers are the model's.  By default the anchor
    cell, the runner's default, with its lines at the valuation date, each asserted whole,
    so that a longer number cannot pass for the one asserted, and its first twelve rows of
    cash flows, counts and values.  With the full grid, point 14, the loan point restated
    in force at S's month 145, with the state it carries, its loan and its cohorts; point
    20, the loan point at 300 read from S under a loan rate of 6%; and point 19, to be
    issued 13 months on: each with the lines that say where its row came from and where it
    stands, which only the committed table's generator columns can say.  And the block: a
    line for each of the 20 points, in table order, its first twelve rows, which must be
    the committed points' frames summed row by row, as this test sums them, and those
    frames summed into projection years, each year's count the one in force in its first
    month.  Nothing else runs the runner on the committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    if grid == "core":
        out = _run_sec(runner)
        assert out.splitlines()[:4] == [
            HEADER,
            f"model point 1: CI-KR-0001 (S's CI-KR-0001) - {ANCHOR}",
            "at the valuation date: issued at the valuation date, t = 0",
            "proj_len = 852 months from the valuation date (t = 0..851); cover ends at "
            "policy month 852"]
        anchor = _row(sec_model, "twin", 1, 0)
        assert anchor.result_cf().head(12).round(2).to_string() in out
        assert anchor.result_pols().head(12).round(6).to_string() in out
        assert anchor.result_val().head(12).round(2).to_string() in out
        return
    loan, refs = _row(sec_model, "derived", 7, 145), _row(sec_model, "derived", 7, 300)
    for point_id, lines in (
            ("14", [HEADER,
                    f"model point 14: CI-KR-0007-M145 (S's CI-KR-0007 at its month 145) - "
                    f"{LOAN_POINT}",
                    f"at the valuation date: in force 145 months: policy year 13, boheom "
                    f"nai 57, {loan.pols_if(0):.6f} in force",
                    "proj_len = 647 months from the valuation date (t = 0..646); cover "
                    "ends at policy month 792",
                    f"carried in at policy month-end 145: {loan.policy_count():.6f} "
                    f"pre-CI, "
                    f"waived share {loan.waived_frac_init():.6f}, loan "
                    f"{loan.loan_pp_init():,.0f} KRW, {loan.ci_cohorts_held()} post-CI "
                    f"cohorts holding {loan.pols_if_ci(0):.6f}"]),
            ("20", [HEADER,
                    f"model point 20: CI-KR-0007-M300 (S's CI-KR-0007 at its month 300) - "
                    f"{LOAN_POINT}",
                    f"at the valuation date: in force 300 months: policy year 26, boheom "
                    f"nai 70, {refs.pols_if(0):.6f} in force"]),
            ("19", [HEADER,
                    f"model point 19: CI-KR-0007-F13 (S's CI-KR-0007, issued 13 months on) "
                    f"- {LOAN_POINT}",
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


# run_sec.py run as though it sat at /m/products/ci_insurance, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/ci_insurance/run_sec.py"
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


# What only CI_KR_S's docstrings may say: a reference into its Spaces, which the SEC pages
# would link to the wrong model; its clock, t the policy month from issue; its months
# called periods; its attained age and inflation read at t; and its signed labels.
STALE = re.compile(r"~\.CI_KR_S\.|policy-month index|``t = 0`` is the first policy "
                   r"month|\bperiod t\b|``x \+ t``|\(1 \+ pi\)\^t\b|``-\(t \+ 1\)``")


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
# The representation: what the C step changed, held in modelx
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing, a kind,
# a cause and a cohort's flag are int codes, and the claims total is a code of its own (R9,
# R12); and the sums CI_KR_S takes with Python's sum, the payable post-CI residual's loop,
# the post-CI deaths' loop under the loan, the decrement sum's total and the CI claim's two
# cohorts, are written out as the loop sum runs.  These tests hold the representation in
# modelx, with no compiler, in seconds: the compiled section after the fingerprint holds
# the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_kr.py's SUM_COMPENSATES reads
# it.  The three sums CI_KR_S takes with sum() over many terms are written out as sum()
# runs them from 3.12, so they are S's bits only where sum() compensates.  Python 3.11's
# sum() adds left to right, and there S's sums part from these in their last bits: the bit
# tests hold the rest and skip the bits there, with this reason.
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


def _left_to_right(terms):
    """``terms`` added left to right from the first, as ``CI_KR_S`` writes its claims'
    total, ``claims(t, "CI") + claims(t, "DEATH") + ...``, with no start of 0."""
    terms = list(terms)
    total = terms[0]
    for x in terms[1:]:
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


def _payable_blocks(p, t):
    """The terms of ``resid_db_total_pp(t)``'s loop on ``p``, as ``CI_KR_S``'s ``sum``
    takes them, in its four blocks, in its order: the 감액 cohorts carried, the 감액 cohorts
    formed since, the full cohorts carried and the full cohorts formed since.  Each term is
    a cohort's count at ``t`` times its payable residual at the month-end closing ``t``,
    the count where it joined the books times the post-CI survival's ratio, as
    ``CI_KR_S``'s ``pols_if_ci_at(t, s) * resid_db_pp(t + 1, s)``, from the model's own
    cells, in the model's operations."""
    first, surv = p.t_entry(), p.ci_surv(t)
    floor = p.resid_floor_mult() * p.pol_val_pp(p.duration_mth(t) + 1)
    base, held, red = p.ci_surv(first), p.ci_cohorts_held(), p.ci_cohorts_reduced_held()
    full, reduced = _code(p, "FULL"), _code(p, "REDUCED")

    def formed(u, flag):
        w = (p.pols_ci_in(u, flag) * surv / p.ci_surv(u + 1)
             if p.ci_surv(u + 1) > 0.0 else 0.0)
        return w * max(p.resid_nominal_pp(p.duration_mth(u) + 1, flag), floor)
    return ([p.pols_if_ci_init(j) * surv / base * max(p.resid_nominal_pp_init(j), floor)
             for j in range(1, red + 1)],
            [formed(u, reduced) for u in range(first, t) if p.duration_mth(u) < 12],
            [p.pols_if_ci_init(j) * surv / base * max(p.resid_nominal_pp_init(j), floor)
             for j in range(red + 1, held + 1)],
            [formed(u, full) for u in range(first, t)])


def _death_ci_blocks(p, t):
    """The terms of ``claims(t, DEATH_CI)``'s loop under the loan on ``p``, in
    ``CI_KR_S``'s four blocks and order, as :func:`_payable_blocks` takes the payable
    residual's: each cohort's count at ``t`` times the month's post-CI mortality times its
    payable residual net of the loan, floored at 0."""
    first, surv, q = p.t_entry(), p.ci_surv(t), p.mort_rate_ci_mth(t)
    d = p.duration_mth(t)
    loan = p.loan_pp(d)
    floor = p.resid_floor_mult() * p.pol_val_pp(d + 1)
    base, held, red = p.ci_surv(first), p.ci_cohorts_held(), p.ci_cohorts_reduced_held()
    full, reduced = _code(p, "FULL"), _code(p, "REDUCED")

    def carried(j):
        return (p.pols_if_ci_init(j) * surv / base * q
                * max(max(p.resid_nominal_pp_init(j), floor) - loan, 0.0))

    def formed(u, flag):
        w = (p.pols_ci_in(u, flag) * surv / p.ci_surv(u + 1)
             if p.ci_surv(u + 1) > 0.0 else 0.0)
        return w * q * max(max(p.resid_nominal_pp(p.duration_mth(u) + 1, flag), floor)
                           - loan, 0.0)
    return ([carried(j) for j in range(1, red + 1)],
            [formed(u, reduced) for u in range(first, t) if p.duration_mth(u) < 12],
            [carried(j) for j in range(red + 1, held + 1)],
            [formed(u, full) for u in range(first, t)])


def _payable_terms(p, t):
    """The terms of ``resid_db_total_pp(t)``'s loop on ``p``, in ``CI_KR_S``'s order, its
    four blocks one after another (:func:`_payable_blocks`)."""
    return [x for block in _payable_blocks(p, t) for x in block]


def _death_ci_terms(p, t):
    """The terms of ``claims(t, DEATH_CI)``'s loop under the loan on ``p``, in
    ``CI_KR_S``'s order, its four blocks one after another (:func:`_death_ci_blocks`)."""
    return [x for block in _death_ci_blocks(p, t) for x in block]


def _in_order(blocks, order):
    """The terms of ``blocks``, a loop's four, taken block by block in ``order``, a
    permutation of ``(0, 1, 2, 3)``: ``(2, 3, 0, 1)`` the full cohorts first, ``(0, 1, 3,
    2)`` the full cohorts formed since before those carried."""
    return [x for i in order for x in blocks[i]]


def _loop_cases(p, t):
    """Whether each cohort loop runs in month ``t`` on ``p``: ``(the payable residual's,
    the post-CI deaths' under the loan)``, by the cases ``resid_db_total_pp`` and
    ``claims`` choose among, read from the model's cells: the first where the floor of the
    account falls strictly between the cohorts' least and greatest nominal, the second
    where the loan falls strictly between those, each widened to the floor, in a month on
    the books."""
    if p.pols_if_ci(t) <= 0.0:
        return False, False
    d = p.duration_mth(t)
    floor = p.resid_floor_mult() * p.pol_val_pp(d + 1)
    low, high = p.resid_nom_min_pp(t), p.resid_nom_max_pp(t)
    loan = p.loan_pp(d)
    return (low < floor < high,
            p.is_active(t) and min(low, floor) < loan < max(high, floor))


def _prefixes(terms):
    """For each prefix of ``terms``, ``(its sum as sum() adds it from 3.12, its sum added
    left to right from 0)``, as :func:`_compensated` and :func:`_plain` give them, in one
    pass: the decrement sum's total at each month is that of the months' exits from
    ``t_entry()``."""
    total, plain, c = 0, 0, 0.0
    for k, x in enumerate(terms):
        plain = plain + x
        if k == 0:
            total = total + x
        else:
            u = total + x
            if abs(total) >= abs(x):
                c = c + ((total - u) + x)
            else:
                c = c + ((x - u) + total)
            total = u
        yield (total + c if c and math.isfinite(c) else total), plain


# The S points whose twins the bits tests compare with S's own sums by default: the
# anchor's, whose payable loop runs over its 감액 and full cohorts, and the loan point's, the
# one twin whose post-CI deaths are paid cohort by cohort under the loan.  S and this model
# form the same terms with the same libm calls on any one platform, and CPython's sum is
# the same loop everywhere, so a parting would come from a term formed otherwise, which
# these two twins and the committed points meet first; the full grid compares S's nine and
# the variants (KRLIB-SEC-PLAN.md §6.3, *Record — M6*, *Departures* 11, the cut taken at
# its review).
TWIN_POINTS = (1, 7)


def _twin_points():
    """The S points whose twins the bits tests compare with S's own sums: the anchor's and
    the loan point's by default (:data:`TWIN_POINTS`), and on the full grid S's nine and
    the variants of :data:`VARIANTS`, ten more lending.  What rests on no ``sum`` is held
    on every committed point either way (:func:`_every_point`)."""
    return S_POINTS + tuple(VARIANTS) if SEC_FULL else TWIN_POINTS


class _Twins:
    """S on the points of :func:`_twin_points`, read from a copy, and SEC on the twins the
    generator builds of the variants among them, each issued at the valuation date under
    its S point's ``point_id``; S's own points' twins are the committed table's, which the
    module holds swept (``sec_model``)."""

    def __init__(self, s, sec):
        self.s, self.sec, self._sums = s, sec, None

    def points(self, sec_model):
        """``(label, the twin's ItemSpace)`` for each point of :func:`_twin_points`, a
        variant's twin released once the caller has read it."""
        for label in _twin_points():
            if label in S_POINTS:
                yield label, _row(sec_model, "twin", label, 0)
            else:
                yield label, _point(self.sec, label)
                _release(self.sec, _key(self.sec, label))

    def sums(self):
        """S's values the bits tests compare, ``{S point: {name: [its value in each month
        of the frame]}}``, read once: S's total, ``claims(t)``, its five kinds, its
        payable residual and its decrement sum's residual.  S holds the square of each
        frame, so each point is released once read."""
        if self._sums is None:
            sums = {}
            for label in _twin_points():
                sp = _point(self.s, label)
                months = range(sp.proj_len())
                sums[label] = {
                    "ALL": [sp.claims(t) for t in months],
                    **{kind: [sp.claims(t, kind) for t in months] for kind in KINDS},
                    "resid_db_total_pp": [sp.resid_db_total_pp(t) for t in months],
                    "check_decrement_sum_resid": [sp.check_decrement_sum_resid(t)
                                                  for t in months]}
                del sp
                _release(self.s, _key(self.s, label))
                gc.collect()
            self._sums = sums
        return self._sums


@pytest.fixture(scope="module")
def twins(tmp_path_factory):
    """The bits tests' twins and S beside them (:class:`_Twins`), closed at the module's
    end.

    The variants' twins are built by the generator one S point at a time, each S read on
    its point alone and closed before the next, since the generator projects its S
    points and S holds the square of each frame; the S beside them, read on every point
    of :func:`_twin_points`, computes nothing until :meth:`_Twins.sums` asks it, point by
    point."""
    tmp_path = tmp_path_factory.mktemp("twins")
    sec = s = None
    try:
        variants = [p for p in _twin_points() if p not in S_POINTS]
        if variants:
            spec = dataclasses.replace(SPEC, derived=(), future=(), derived_refs={})
            tables, companions = [], []
            for point in variants:
                one = mx.read_model(temp_inputs(tmp_path / f"s{point}", model_path(TWIN),
                                                model_points=S_TABLE.loc[[point]]),
                                    name=_name("twin_s"))
                try:
                    rows, made = build_sec_table(spec, one)
                finally:
                    _release_all(one)
                    one.close()
                    gc.collect()
                tables.append(rows)
                companions.append(made[COHORTS])
            sec = mx.read_model(_sec_inputs(tmp_path / "sec",
                                            pd.concat(tables, ignore_index=True),
                                            pd.concat(companions, ignore_index=True)),
                                name=_name("twins"))
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                      model_points=S_TABLE.loc[list(_twin_points())]),
                          name=_name("twins_s"))
        yield _Twins(s, sec)
    finally:
        for model in (sec, s):
            if model is not None:
                _release_all(model)
                model.close()


def _every_point(sec_model, twins):
    """``(where, the ItemSpace)`` for every committed point and every variant's twin
    (:class:`_Twins`), the committed table holding S's own points' twins."""
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        yield f"point {label}", projection(sec_model, key)
    if twins.sec is not None:
        for key, label in zip(point_keys(twins.sec),
                              twins.sec.Data.model_point_table().index):
            yield f"the twin of S point {label}", projection(twins.sec, key)
            _release(twins.sec, key)


# Where the claims' total shows the order its five kinds are added in: the anchor's twin in
# month 18, all five paid, about 17,630, 5,052, 13.2, 4,060 and 1.7 won, whose total added
# left to right in S's order, CI to LAPSE_CI, is 0x1.a21428bfae470p+14, 26,746.04 won, and
# in the reverse order 0x1.a21428bfae46fp+14, an ulp less.  Of the committed points, each
# of the 17 that pay all five kinds in some month shows the order, reversed, in 108 to 422
# of its months (M6): five kinds added left to right show their order on the committed
# points.
ALL_ORDER_ROW = ("twin", 1, 0, 18)


def test_the_all_total_is_s_total_bit_for_bit(sec_model, twins):
    """``claims(t, ALL)`` is ``CI_KR_S``'s ``claims(t)``, its five kinds added left to
    right, to the last bit.

    S writes its total as an expression, ``claims(t, "CI") + claims(t, "DEATH") + ...``,
    in :func:`result_cf`'s order, with no ``sum`` (KRLIB-SEC-PLAN.md §6.3, *C*, *Sums*), so
    the total here is that expression, and all five kinds are paid together in many of a
    point's months.  First what rests on no ``sum``: in every month of every committed
    point's frame and the month after it, and of every variant's twin on the full grid
    (:func:`_every_point`), every kind is 0 or more, the kinds non-zero together are
    counted, and the total is compared by ``float.hex`` with the row's own five kinds added
    left to right in S's order (:func:`_left_to_right`): five paid together in some month
    and four in others, which is asserted, so that the count is no vacuous one; and the
    kinds added as ``sum`` adds them from 3.12 must part from the total in some month, so
    that a total so written fails here.  On :data:`ALL_ORDER_ROW`, the anchor's twin in
    month 18, all five are paid, the total is the value S's order gives, and the kinds
    added in the reverse order part from it, so that a total added in another order fails
    here too (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*; KRLIB-SEC-PLAN.md §6.2's
    C-step review, finding 1).  Then, where ``sum()`` compensates, the total on every twin
    of :func:`_twin_points`, the anchor's and the loan point's by default and every S point
    and variant on the full grid, is compared with S's ``claims(t)`` itself by
    ``float.hex`` in every month of its frame.  T1 compares the totals to 1e-9; this
    compares their bits.

    On Python 3.11 (:data:`SUM_COMPENSATES`) S's post-CI deaths, which ``CI_KR_S`` takes
    with ``sum`` over the cohorts, part from this model's compensated loops on the twins,
    and with them S's total: there the rest is held and the twins' bits skip, naming Python
    3.11 (:data:`SUM_311`).
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS]
    assert kinds == list(range(5)) and total == 5, (kinds, total)
    found, counts, compensated = [], {n: 0 for n in range(6)}, 0
    for where, p in _every_point(sec_model, twins):
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, kind) for kind in kinds]
            counts[sum(v != 0.0 for v in values)] += 1
            if not all(v >= 0.0 for v in values):
                found.append(f"{where}, t = {t}: a kind below 0, {values!r}")
            want = _left_to_right(values)
            if p.claims(t, total).hex() != want.hex():
                found.append(f"{where}, t = {t}: {p.claims(t, total)!r}, the kinds left "
                             f"to right {want!r}")
            compensated += float(_compensated(values)) != want
        del p
    assert counts[5] > 0 and counts[4] > 0, counts
    assert not found, found[:10]
    assert compensated > 0, "the kinds added as sum() adds them part in no month"
    kind, s_point, month, t = ALL_ORDER_ROW
    p = _row(sec_model, kind, s_point, month)
    values = [p.claims(t, k) for k in kinds]
    assert all(v > 0.0 for v in values), values
    assert p.claims(t, total).hex() == "0x1.a21428bfae470p+14", p.claims(t, total).hex()
    assert _left_to_right(values[::-1]).hex() != p.claims(t, total).hex(), values
    del p
    _hold_the_sums_bits()
    bits, sums = [], twins.sums()
    for label, p in twins.points(sec_model):
        for t, want in enumerate(sums[label]["ALL"]):
            if p.claims(t, total).hex() != float(want).hex():
                bits.append(f"point {label}, t = {t}: {p.claims(t, total)!r}, S {want!r}")
        del p
    assert not bits, bits[:10]


# The rows on which each cohort loop's order shows, of the test's own making, since no
# committed point, twin or variant is one (M6's order search, and its review's, finding 2;
# JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*: rows at extreme accepted inputs and
# tables that let the order through).  Each count and nominal is a float that pandas'
# parser reads exactly as the harness writes it, which each test asserts of what it read.
#
# ORDER_LABEL, the blocks of 감액 and full cohorts: the anchor restated at 742, in the year
# after CI cover in which its post-CI mortality is capped at 1, so that the month's rate
# is exactly 1/2; a 보험계약대출 balance of 2**29 won carried from a draw at year 25 at a loan
# rate of 0, so that the balance is the one carried; and four cohorts carried: a full one
# at label 600, of a count of 2**-200 at a nominal of 1,000 won, below the floor of the
# account, so that both loops run, a 감액 one at label 3, as the anchor forms them, and full
# ones at 602 and 603, of counts 1 - 2**-53, 2**-53 - 3 * 2**-106 and 2**-53 + 2 * 2**-105
# at a nominal of 2**30 won, above the loan.  The payable residual's terms at t = 0 are
# then those counts times 2**30, and the post-CI deaths' those counts times 2**28, the
# 1,000-won cohort's 0.0 under the loan: the three-term order the WholeLife C step's review
# found, scaled, where Neumaier's loop gives the correctly rounded sum in CI_KR_S's order,
# the 감액 block first, and an ulp less with the full cohorts first, and reversed.
#
# FORMED_LABEL, the payable loop's blocks carried and formed since: the anchor restated at
# 24 at a pre-CI count of 2**-52 and a ci_adj of 10**6, so that the projection's CI rate,
# capped at 1, takes every pre-CI life in month 0, the pricing basis untouched, with no
# death (mort_adj 0) and, under ORDER_REFS, no post-CI surrender, so that the post-CI
# survival is exactly 1 and the month's entrants are the pre-CI count, 2**-52; and full
# cohorts carried at labels 13 to 15, of 2**-200 at 1,000 won, below the floor, and of
# 1 - 2**-53 and FORMED_B at 2**25 won, above it.  Read at t = 1, the loop's terms are
# 2**-200 times the floor, (1 - 2**-53) 2**25, FORMED_B 2**25 and the entrants' 2**-52 r
# B(25) = 2**-28 (1 + phi), FORMED_F, and FORMED_B is 2**-53 (1 - phi) + 2**-106: in
# CI_KR_S's order their sum is 0x1.0000000000001p+25, and an ulp less with the cohorts
# formed since first.  Every term is a product of exact floats, no libm call, but the
# 2**-200 cohort's, which lies 200 binades below the others and moves nothing, so the row
# shows the order on every platform.
#
# REDUCED_LABEL, the payable loop's 감액 blocks carried and formed since: S point 4's twin,
# all, every first-year claim a 감액, at a 50% acceleration, restated at 6 as FORMED_LABEL is
# at 24, its month-0 entrants every pre-CI life and all 감액, and 감액 cohorts carried at
# labels 3 to 5, of 2**-200 at 1 won and of 1 - 2**-53 and REDUCED_B at 2**26 won: read at
# t = 1, its terms 2**-200 times the floor, (1 - 2**-53) 2**26, REDUCED_B 2**26 and the
# entrants' 2**-52 (1 - a f) B(7), REDUCED_F, the full cohorts formed since adding 0.0, sum
# to 0x1.0000000000001p+26 in CI_KR_S's order, an ulp less with the 감액 cohorts formed since
# first.
#
# DEATHS_LABEL, the post-CI deaths' blocks carried and formed since: those deaths carry the
# month's post-CI mortality, 1 - (1 - q')^(1/12) by the platform's pow, wherever a cohort
# formed since has a nominal above the floor, early in the policy where q' is below 1, so
# its loan and its two carried counts are solved on the platform the test runs on
# (_deaths_order_row): the anchor at DEATHS_MTH at the same CI rate and pre-CI count
# 2**-50, a loan carried from a draw at year 2 at a loan rate of 0, two full cohorts at
# labels 13 and 14 of a nominal of the loan plus 2**24, read at t = 1, where the loop's
# terms are the two carried, A and B, and the entrants' F, solved so that A is 2**m (1 -
# 2**-53) and B 2**(m - 53) (1 - phi) plus an odd multiple of 2**(m - 106), where F is
# 2**(m - 53) (1 + phi), as FORMED_B is: in CI_KR_S's order the sum is an ulp above the sum
# with F first.
ORDER_LABEL = 9101
ORDER_LABELS = (600, 3, 602, 603)
ORDER_FLAGS = (0, 1, 0, 0)
ORDER_COUNTS = (2.0 ** -200, 1 - 2 ** -53, 2 ** -53 - 3 * 2 ** -106,
                2 ** -53 + 2 * 2 ** -105)
ORDER_NOMINALS = (1000.0, 2.0 ** 30, 2.0 ** 30, 2.0 ** 30)
FORMED_LABEL = 9102
FORMED_MTH = 24
FORMED_COUNT = 2.0 ** -52
FORMED_F = float.fromhex("0x1.312cfffffffffp-28")
FORMED_B = float.fromhex("0x1.9da6000000003p-54")
FORMED_COUNTS = (2.0 ** -200, 1 - 2 ** -53, FORMED_B)
FORMED_NOMINALS = (1000.0, 2.0 ** 25, 2.0 ** 25)
DEATHS_LABEL = 9103
DEATHS_MTH = 35
DEATHS_COUNT = 2.0 ** -50
REDUCED_LABEL = 9104
REDUCED_MTH = 6
REDUCED_F = float.fromhex("0x1.1e1a300000000p-27")
REDUCED_B = float.fromhex("0x1.c3cba00000001p-54")
REDUCED_COUNTS = (2.0 ** -200, 1 - 2 ** -53, REDUCED_B)
REDUCED_NOMINALS = (1.0, 2.0 ** 26, 2.0 ** 26)
ORDER_REFS = {"lapse_ci_factor": 0.0}


def _order_row():
    """The row of :data:`ORDER_LABEL` and its four cohorts: ``(row, cohorts)``."""
    table = _committed()
    row = table.loc[[_label(table, "twin", 1, 0)]].assign(
        duration_mth=742, policy_count=0.25, pol_loan_util=0.5, pol_loan_year=25,
        loan_pp_init=2.0 ** 29, i_loan=0.0, row_kind="derived", source_mth=742,
        policy_id="CI-KR-9101")
    row.index = pd.Index([ORDER_LABEL], name="point_id")
    cohorts = pd.DataFrame({"point_id": [ORDER_LABEL] * 4, "s": list(ORDER_LABELS),
                            "reduced": list(ORDER_FLAGS),
                            "pols_if_ci_init": list(ORDER_COUNTS),
                            "resid_nominal_pp_init": list(ORDER_NOMINALS)})
    return row, cohorts


def _formed_row(label, month, count, s_point=1, **columns):
    """The twin of S point ``s_point``, the anchor's unless named, restated at policy month
    ``month`` under ``label``, every pre-CI life accelerating in its first month, at a
    pre-CI count of ``count``, with ``columns``."""
    table = _committed()
    row = table.loc[[_label(table, "twin", s_point, 0)]].assign(
        duration_mth=month, policy_count=count, ci_adj=1e6, row_kind="derived",
        source_mth=month, policy_id=f"CI-KR-{label}", **columns)
    row.index = pd.Index([label], name="point_id")
    return row


def _full_cohorts(label, labels, counts, nominals, flag=0):
    """Cohorts carried by ``label``, full unless ``flag`` is 1, at ``labels``, ``counts``
    and ``nominals``."""
    return pd.DataFrame({"point_id": [label] * len(labels), "s": list(labels),
                         "reduced": [flag] * len(labels), "pols_if_ci_init": list(counts),
                         "resid_nominal_pp_init": list(nominals)})


def _read_back(value):
    """``value`` as ``Data`` reads it back from a table ``kr_sec_support.temp_inputs``
    writes: the house writer's text for it (``_float_texts``), read by pandas' default
    parser, which the models read their tables with and which cannot produce every
    double."""
    text = _float_texts([value])[0]
    return float(pd.read_csv(io.StringIO(f"x\n{text}\n"))["x"].iloc[0])


def _carried_count(target, surv, q, nominal):
    """A count read back exactly whose carried post-CI deaths' term, ``count * surv / 1.0 *
    q * nominal``, as ``claims`` forms it from a base survival of 1, is ``target``, or
    ``None``: the floats either side of ``target / nominal / (surv * q)``, nearest
    first."""
    up = down = target / nominal / (surv * q)
    tried = [up]
    for _ in range(400):
        up, down = math.nextafter(up, math.inf), math.nextafter(down, 0.0)
        tried += [up, down]
    for x in tried:
        if x * surv / 1.0 * q * nominal == target and _read_back(x) == x:
            return x
    return None


def _deaths_order_row(tmp_path):
    """The row of :data:`DEATHS_LABEL` and its two cohorts, ``(row, cohorts)``, its loan and
    counts solved on this platform's rates.

    A provisional read gives what the row's terms at ``t = 1`` rest on and the carried
    cohorts do not move: the post-CI survival and mortality, the floor, the entrants of
    month 0, every pre-CI life, and their nominal.  Then, for loans from the floor up to
    that nominal, whole numbers of won, the entrants' term ``F = 2**(m - 53) (1 + phi)`` is
    formed as ``claims`` forms it, and for the first loan at which ``phi`` lies inside
    ``(1/16, 7/16)`` and two counts read back exactly give the carried terms ``A = 2**m (1
    - 2**-53)`` and ``B = 2**(m - 53) (1 - phi)`` plus an odd multiple of ``2**(m - 106)``,
    whose compensated sum in ``CI_KR_S``'s order parts from the sum with ``F`` first, the
    row is that loan and those counts."""
    def row_of(loan):
        return _formed_row(DEATHS_LABEL, DEATHS_MTH, DEATHS_COUNT, pol_loan_util=0.5,
                           pol_loan_year=2, loan_pp_init=loan, i_loan=0.0)

    def cohorts_of(loan, counts):
        return _full_cohorts(DEATHS_LABEL, (13, 14), counts, (loan + 2.0 ** 24,) * 2)
    first = 2.0 ** 24
    folder = _sec_inputs(tmp_path, row_of(first), cohorts_of(first, (1.0, 1.0)))
    model = mx.read_model(folder, name=_name("deaths_order"))
    try:
        for ref, value in ORDER_REFS.items():
            setattr(model.Projection, ref, value)
        p = _point(model, DEATHS_LABEL)
        surv, q = p.ci_surv(1), p.mort_rate_ci_mth(1)
        floor = p.resid_floor_mult() * p.pol_val_pp(DEATHS_MTH + 2)
        entrants = p.pols_ci_in(0, _code(p, "FULL")) * surv / p.ci_surv(1)
        nominal = p.resid_nominal_pp(DEATHS_MTH + 1, _code(p, "FULL"))
        del p
    finally:
        _release_all(model)
        model.close()
    unit = 2.0 ** -53
    for loan in range(math.floor(floor) + 1, math.ceil(nominal), 9973):
        loan = float(loan)
        f = entrants * q * max(max(nominal, floor) - loan, 0.0)
        exponent = math.frexp(f)[1] - 1
        phi = f / 2.0 ** exponent - 1.0
        if not 1 / 16 < phi < 7 / 16:
            continue
        m = exponent + 53
        a = 2.0 ** m * (1 - unit)
        count_a = _carried_count(a, surv, q, 2.0 ** 24)
        for j in (0, 1, -1, 2, -2):
            b = 2.0 ** m * (unit * (1 - phi) + (1 + 2 * j) * 2.0 ** -106)
            if float(_compensated([a, b, f])) == float(_compensated([f, a, b])):
                continue
            count_b = _carried_count(b, surv, q, 2.0 ** 24)
            if count_a is not None and count_b is not None:
                return row_of(loan), cohorts_of(loan, (count_a, count_b))
    raise AssertionError(f"no loan from {floor} to {nominal} shows the post-CI deaths' "
                         f"order")


def _held(p):
    """``(label, flag, count, nominal)`` of each cohort ``p`` carries, in the order ``Data``
    reads them into, ``CI_KR_S``'s."""
    return [(p.ci_cohort_s_init(j), p.ci_cohort_reduced_init(j), p.pols_if_ci_init(j),
             p.resid_nominal_pp_init(j)) for j in range(1, p.ci_cohorts_held() + 1)]


def _order_rows(tmp_path):
    """The four order rows, :data:`ORDER_LABEL`, :data:`FORMED_LABEL`,
    :data:`DEATHS_LABEL` and :data:`REDUCED_LABEL`, and their cohorts: ``(rows,
    cohorts)``, each read under :data:`ORDER_REFS`."""
    rows, cohorts = zip(_order_row(),
                        (_formed_row(FORMED_LABEL, FORMED_MTH, FORMED_COUNT, mort_adj=0.0),
                         _full_cohorts(FORMED_LABEL, (13, 14, 15), FORMED_COUNTS,
                                       FORMED_NOMINALS)),
                        _deaths_order_row(tmp_path),
                        (_formed_row(REDUCED_LABEL, REDUCED_MTH, FORMED_COUNT, 4,
                                     mort_adj=0.0, accel_rate=0.5),
                         _full_cohorts(REDUCED_LABEL, (3, 4, 5), REDUCED_COUNTS,
                                       REDUCED_NOMINALS, flag=1)))
    return pd.concat(rows), pd.concat(cohorts, ignore_index=True)


def test_the_sums_are_s_sums_bit_for_bit(sec_model, twins, tmp_path):
    """Each sum ``CI_KR_S`` takes with Python's ``sum`` is that ``sum``, to the last bit.

    Three of S's sums run over many terms, and are compensated from Python 3.12
    (KRLIB-SEC-PLAN.md §6.3, *C*, *Sums*): the payable post-CI residual's, over the
    cohorts, ``resid_db_total_pp``, in the months the floor of the account falls among the
    cohorts' nominals; the post-CI deaths' under the loan, ``claims(t, DEATH_CI)``, in the
    months the loan does; and the decrement sum's total of the months' exits, which this
    model carries one cell a month as ``sum`` carries it, its running sum and its error
    (``pols_exit_cum``).  The CI claim's ``sum`` takes two terms, the full cohort's and the
    감액's, whose sum is the same in either order and the left-to-right pair's.  Each is the
    loop ``sum`` runs, written out (USLIB-SEC-PLAN.md R12).  First what rests on no
    ``sum``: in every month of every committed point and every variant's twin
    (:func:`_every_point`), each loop's total, in the months it runs (:func:`_loop_cases`),
    the exits' total and the CI claim are compared by ``float.hex`` with their own terms
    taken in ``CI_KR_S``'s order (:func:`_payable_terms`, :func:`_death_ci_terms`, the
    months' exits) and added as ``sum`` adds them from 3.12, written out in this test
    (:func:`_compensated`, :func:`_prefixes`); each loop must run in some month, and a
    plain sum of each loop's terms and of the exits must part from its total in some month,
    so that a sum written plain fails here.  On the rows of :func:`_order_rows` each loop's
    order shows, its blocks' with it: on :data:`ORDER_LABEL`'s, at ``t = 0``, each loop's
    total is its terms in ``CI_KR_S``'s order added so, and parts from its terms reversed
    and from its full cohorts taken before its 감액 cohort; on :data:`FORMED_LABEL`'s, at
    ``t = 1``, the payable residual's parts from its full cohorts formed since taken before
    those carried, on :data:`DEATHS_LABEL`'s the post-CI deaths' likewise, and on
    :data:`REDUCED_LABEL`'s the payable residual's from its 감액 cohorts formed since taken
    before those carried, so that a loop in another order, or a block moved, fails here too
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*; M6's review, finding 2).  Unheld:
    where the 감액 cohorts formed since stand against the full blocks, and the post-CI
    deaths' two 감액 blocks against each other.  A month forms a 감액 cohort in a first policy
    year alone, where only an all point's 감액 share is exact, 1, a breast point's being
    libm's; an all point forms no full cohort there and carries none, and a loan lends from
    month-end 12 on.  The exits' total runs a month at a time, in the months' order, which
    no loop could reverse, and the CI claim's two terms show no order.  Then, where
    ``sum()`` compensates, on every twin of :func:`_twin_points`, the anchor's and the loan
    point's by default, S's own ``resid_db_total_pp(t)``, ``claims(t, "DEATH_CI")``,
    ``claims(t, "CI")`` and ``check_decrement_sum_resid(t)``, whose ``sum`` over every exit
    from issue is this model's total on a twin, are compared with this model's by
    ``float.hex`` in every month.

    On Python 3.11 (:data:`SUM_COMPENSATES`) S's ``sum`` adds left to right and parts from
    these loops in their last bits: there the rest is held and the twins' bits skip,
    naming Python 3.11 (:data:`SUM_311`).
    """
    death_ci, ci = _code(sec_model.Projection, "DEATH_CI"), _code(sec_model.Projection, "CI")
    full = _code(sec_model.Projection, "FULL")
    reduced = _code(sec_model.Projection, "REDUCED")
    assert (full, reduced) == (0, 1), (full, reduced)
    found, ran = [], {"payable": 0, "death_ci": 0}
    plain = {"payable": 0, "death_ci": 0, "exits": 0}
    for where, p in _every_point(sec_model, twins):
        entry, end = p.t_entry(), p.proj_len()
        exits = [p.pols_death(u) + p.pols_death_ci(u) + p.pols_lapse(u) + p.pols_lapse_ci(u)
                 for u in range(entry, end)]
        for t, (total, flat) in zip(range(entry, end), _prefixes(exits)):
            if p.pols_exit_cum(t).hex() != float(total).hex():
                found.append(f"{where}: pols_exit_cum({t}) {p.pols_exit_cum(t)!r}, the "
                             f"exits {total!r}")
            plain["exits"] += float(flat) != p.pols_exit_cum(t)
            payable, deaths = _loop_cases(p, t)
            for name, runs, value, terms in (
                    ("payable", payable, p.resid_db_total_pp(t), _payable_terms),
                    ("death_ci", deaths, p.claims(t, death_ci), _death_ci_terms)):
                if not runs:
                    continue
                ran[name] += 1
                values = terms(p, t)
                if value.hex() != float(_compensated(values)).hex():
                    found.append(f"{where}: {name} at t = {t}, {value!r}, its terms "
                                 f"{_compensated(values)!r}")
                plain[name] += float(_plain(values)) != value
            pair = [p.pols_ci_in(t, flag) * p.accel_benefit_pp(p.duration_mth(t) + 1, flag)
                    for flag in (full, reduced)]
            if p.claims(t, ci).hex() != float(_compensated(pair)).hex():
                found.append(f"{where}: claims({t}, CI) {p.claims(t, ci)!r}, its two "
                             f"{pair!r}")
        del p
    assert not found, found[:10]
    assert all(ran.values()), ran
    assert all(plain.values()), plain
    rows, cohorts = _order_rows(tmp_path / "rows")
    model = mx.read_model(_sec_inputs(tmp_path / "order", rows, cohorts),
                          name=_name("order"))
    try:
        for ref, value in ORDER_REFS.items():
            setattr(model.Projection, ref, value)
        p = _point(model, ORDER_LABEL)
        assert (p.proj_len(), p.t_entry()) == (852 - 742, 0)
        written = list(zip(ORDER_LABELS, ORDER_FLAGS, ORDER_COUNTS, ORDER_NOMINALS))
        assert _held(p) == ([c for c in written if c[1] == reduced]
                            + [c for c in written if c[1] == full]), _held(p)
        assert (p.mort_rate_ci_mth(0), p.loan_pp(742)) == (0.5, 2.0 ** 29)
        assert _loop_cases(p, 0) == (True, True)
        for value, blocks, want in (
                (p.resid_db_total_pp(0), _payable_blocks(p, 0), "0x1.0000000000001p+30"),
                (p.claims(0, death_ci), _death_ci_blocks(p, 0), "0x1.0000000000001p+28")):
            terms = _in_order(blocks, (0, 1, 2, 3))
            full_first = _in_order(blocks, (2, 3, 0, 1))
            assert value.hex() == float(_compensated(terms)).hex() == want, (value, blocks)
            assert value.hex() != float(_compensated(terms[::-1])).hex(), (value, blocks)
            assert value.hex() != float(_compensated(full_first)).hex(), (value, blocks)
        assert all(p.cells[check]() is True for check in CHECK_CELLS)
        del p
        p = _point(model, FORMED_LABEL)
        assert _held(p) == [(s, full, n, b) for s, n, b in zip(
            (13, 14, 15), FORMED_COUNTS, FORMED_NOMINALS)], _held(p)
        assert (p.ci_surv(1), p.pols_ci_in(0, full), p.pols_if_pre(1)) == (
            1.0, FORMED_COUNT, 0.0)
        blocks = _payable_blocks(p, 1)
        assert _loop_cases(p, 1)[0] and blocks[3] == [FORMED_F], blocks
        value, formed_first = p.resid_db_total_pp(1), _in_order(blocks, (0, 1, 3, 2))
        assert value.hex() == float(_compensated(_payable_terms(p, 1))).hex() == (
            "0x1.0000000000001p+25"), (value, blocks)
        assert value.hex() != float(_compensated(formed_first)).hex(), (value, blocks)
        assert all(p.cells[check]() is True for check in CHECK_CELLS)
        del p
        p = _point(model, DEATHS_LABEL)
        mine = cohorts[cohorts["point_id"] == DEATHS_LABEL]
        assert _held(p) == [(s, full, n, b) for s, n, b in zip(
            mine["s"], mine["pols_if_ci_init"], mine["resid_nominal_pp_init"])], _held(p)
        blocks = _death_ci_blocks(p, 1)
        assert _loop_cases(p, 1)[1] and len(blocks[2]) == 2 and blocks[3][0] > 0.0, blocks
        value, formed_first = p.claims(1, death_ci), _in_order(blocks, (0, 1, 3, 2))
        assert value.hex() == float(_compensated(_death_ci_terms(p, 1))).hex(), (
            value, blocks)
        assert value.hex() != float(_compensated(formed_first)).hex(), (value, blocks)
        assert all(p.cells[check]() is True for check in CHECK_CELLS)
        del p
        p = _point(model, REDUCED_LABEL)
        assert _held(p) == [(s, reduced, n, b) for s, n, b in zip(
            (3, 4, 5), REDUCED_COUNTS, REDUCED_NOMINALS)], _held(p)
        assert (p.ci_surv(1), p.pols_ci_in(0, reduced), p.pols_ci_in(0, full)) == (
            1.0, FORMED_COUNT, 0.0)
        blocks = _payable_blocks(p, 1)
        assert _loop_cases(p, 1)[0] and blocks[1] == [REDUCED_F], blocks
        value, formed_first = p.resid_db_total_pp(1), _in_order(blocks, (1, 0, 2, 3))
        assert value.hex() == float(_compensated(_payable_terms(p, 1))).hex() == (
            "0x1.0000000000001p+26"), (value, blocks)
        assert value.hex() != float(_compensated(formed_first)).hex(), (value, blocks)
        assert all(p.cells[check]() is True for check in CHECK_CELLS)
        del p
    finally:
        _release_all(model)
        model.close()
    _hold_the_sums_bits()
    bits, sums = [], twins.sums()
    for label, p in twins.points(sec_model):
        for name, cell in (("resid_db_total_pp", p.resid_db_total_pp),
                           ("DEATH_CI", lambda t: p.claims(t, death_ci)),
                           ("CI", lambda t: p.claims(t, ci)),
                           ("check_decrement_sum_resid", p.check_decrement_sum_resid)):
            for t, want in enumerate(sums[label][name]):
                if cell(t).hex() != float(want).hex():
                    bits.append(f"point {label}, t = {t}: {name} {cell(t)!r}, S {want!r}")
        del p
    assert not bits, bits[:10]


# The sums past the largest float: S points 1 and 7, the loan point, and their twins at a
# count of 1e305, which Data accepts, every other column as committed, so that the deaths
# times the sum assured pass the largest float in most months, the payable residual's loop
# in each of the months it runs, 133 and 128, and the post-CI deaths' loop on the loan
# point in 240 of the 259 it runs (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*: a
# sum's compensation is held at an infinite total; M6).  And the decrement sum's, whose
# exits each month a count can keep finite while their running total passes the largest
# float: the anchor at 13, committed row 10, at 1e308 pre-CI policies with its 23 cohorts
# scaled to 1e308 lives, every column finite, its count on the books infinite, so that the
# exits' running sum overflows at month 578 and the error it carries is minus infinity in
# the 261 months from there, which added back would make the total NaN (M6's review,
# finding 1).
INFINITE_COUNT = 1e305
INFINITE_POINTS = (1, 7)
INFINITE_EXITS_POINT = 10
INFINITE_LIVES = 1e308


def _infinite_total_rows():
    """The twins of :data:`INFINITE_POINTS` at :data:`INFINITE_COUNT`, as committed but for
    their count, and no cohort; and committed row :data:`INFINITE_EXITS_POINT` at
    :data:`INFINITE_LIVES` pre-CI policies, its cohorts' lives scaled to as many in all:
    ``(table, cohorts)``."""
    table, cohorts = _committed(), _committed_cohorts()
    twins = table.loc[[_label(table, "twin", q, 0) for q in INFINITE_POINTS]].assign(
        policy_count=INFINITE_COUNT)
    exits = table.loc[[INFINITE_EXITS_POINT]].assign(policy_count=INFINITE_LIVES)
    mine = cohorts[cohorts["point_id"] == INFINITE_EXITS_POINT]
    scaled = mine.assign(pols_if_ci_init=mine["pols_if_ci_init"]
                         / mine["pols_if_ci_init"].sum() * INFINITE_LIVES)
    return pd.concat([twins, exits]), scaled.reset_index(drop=True)


def test_each_sum_is_s_sum_at_an_infinite_total(tmp_path):
    """Where a sum passes the largest float, it is ``CI_KR_S``'s, an infinity, not NaN.

    Each compensated loop adds back its carried error unless it is not a finite number, as
    Python's ``sum`` does: past the largest float the error is NaN, and added back it would
    turn an infinite sum into NaN.  So on the twins of :func:`_infinite_total_rows`, S
    points 1 and 7, the loan point, at a count of 1e305, and on S's points at the same
    count, in every month in which S's value is not a finite number, the claims' total, the
    CI claim, the payable residual and the post-CI deaths' claim are compared with S's by
    ``float.hex`` and by ``repr``: the death claim must be infinite in some month, and the
    payable residual's loop, and on the loan point the post-CI deaths', must run at an
    infinite value in some month (:func:`_loop_cases`), so that the case is the one it
    names.  On any Python: S's ``sum`` gives the infinity whether it adds left to right or
    compensates, and S's total is an expression; the finite months are the bits tests'.

    And the decrement sum, whose exits stay finite on those twins: on committed row
    :data:`INFINITE_EXITS_POINT` at :data:`INFINITE_LIVES` pre-CI policies and as many
    post-CI lives, its count on the books infinite, ``pols_exit_cum`` in every month of the
    frame is compared by ``float.hex`` and by ``repr`` with the months' exits from
    ``t_entry()`` added as ``sum`` adds them from 3.12, written out (:func:`_prefixes`, its
    finite guard among it), and the error it carries must be no finite number in some
    month, so that the case is the one it names (M6's review, finding 1).  It rests on no
    ``sum`` and runs on any Python.  The compiled section holds the compiled loops and the
    decrement sum on the same rows.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[list(INFINITE_POINTS)].assign(
                                      pols_if_init=INFINITE_COUNT)),
                      name=_name("infinite_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", *_infinite_total_rows()),
                        name=_name("infinite"))
    try:
        total, death = _code(sec.Projection, "ALL"), _code(sec.Projection, "DEATH")
        ci, death_ci = _code(sec.Projection, "CI"), _code(sec.Projection, "DEATH_CI")
        apart, infinite = [], {"DEATH": 0, "payable": 0, "death_ci": 0}
        for q in INFINITE_POINTS:
            sp, p = _point(s, q), _point(sec, q)
            for t in range(sp.proj_len()):
                infinite["DEATH"] += math.isinf(p.claims(t, death))
                payable, deaths = _loop_cases(p, t)
                infinite["payable"] += payable and math.isinf(p.resid_db_total_pp(t))
                infinite["death_ci"] += deaths and math.isinf(p.claims(t, death_ci))
                for name, have, want in (
                        ("claims ALL", p.claims(t, total), sp.claims(t)),
                        ("claims CI", p.claims(t, ci), sp.claims(t, "CI")),
                        ("claims DEATH_CI", p.claims(t, death_ci), sp.claims(t, "DEATH_CI")),
                        ("resid_db_total_pp", p.resid_db_total_pp(t),
                         sp.resid_db_total_pp(t))):
                    if math.isfinite(want):
                        continue
                    if (float(want).hex(), repr(want)) != (float(have).hex(), repr(have)):
                        apart.append(f"S point {q}, t = {t}: {name} {have!r}, S {want!r}")
            del sp, p
        assert all(infinite.values()) and not apart, (infinite, apart[:10])
        p = _point(sec, INFINITE_EXITS_POINT)
        entry, end = p.t_entry(), p.proj_len()
        exits = [p.pols_death(u) + p.pols_death_ci(u) + p.pols_lapse(u) + p.pols_lapse_ci(u)
                 for u in range(entry, end)]
        apart, carried = [], 0
        for t, (want, _) in zip(range(entry, end), _prefixes(exits)):
            have = p.pols_exit_cum(t)
            if (float(have).hex(), repr(have)) != (float(want).hex(), repr(want)):
                apart.append(f"t = {t}: pols_exit_cum {have!r}, the exits {want!r}")
            carried += not math.isfinite(p.pols_exit_err(t))
        assert math.isinf(p.pols_if(entry)) and carried and not apart, (carried, apart[:10])
        del p
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


# The totals of the model's own that show their order on committed rows (M6's review,
# finding 3): the cohorts carried at the valuation date, summed from 0.0 in the companion's
# order, CI_KR_S's, the 감액 cohorts first, into their count, pols_if_ci(t_entry()), and their
# count times nominal, resid_nom_total_pp(t_entry()), where CI_KR_S rolls both forward from
# issue and holds no such sum: reversed, the count parts on point 11, the 무해지 point at 98,
# 0x1.fa4acab0169f3p-7 against 0x1.fa4acab0169ecp-7, and the nominal total on point 10, the
# anchor at 13, 0x1.9b5d333432388p+15 against 0x1.9b5d33343238ap+15, as on 8 of the 9
# committed rows carrying cohorts; and the five causes' total, CI_KR_S's own loop in
# ci_rate_base, which parts reversed at the anchor's issue age, 40, 0x1.6cd697fcb6748p-9
# against 0x1.6cd697fcb6747p-9, as at 50 of the incidence table's 172 ages by sex.
CARRIED_TOTALS = {"pols_if_ci": 11, "resid_nom_total_pp": 10}


def test_the_carried_totals_and_the_causes_total_add_in_s_order(sec_model):
    """The totals the model forms of its own, plain sums, hold ``CI_KR_S``'s order, to the
    last bit.
 The cohorts carried at the valuation date are summed at ``t_entry()`` left to right from
``0.0`` in the companion's order, ``CI_KR_S``'s, into ``pols_if_ci`` and
``resid_nom_total_pp``, and the five causes of the annual incidence into ``ci_rate_base``,
``CI_KR_S``'s own loop, cancer to ltc (:data:`CARRIED_TOTALS`).  On the committed rows
where each total's order shows, each is compared by ``float.hex`` with its own terms added
so, and must part from them added reversed, so that a total added in another order fails
here; and the anchor's ``ci_rate_base(0)`` is ``CI_KR_S``'s to the bit.  It rests on no
``sum`` and runs on any Python.  Every flow on a row carrying cohorts rests on the first
two, through the count in force and the lives on the books, and the third moves ``ci_rate``
by an ulp where it parts, the monthly rate absorbing it (M6's review, finding 3).
    """
    for cell, label in CARRIED_TOTALS.items():
        p = _point(sec_model, label)
        held = range(1, p.ci_cohorts_held() + 1)
        terms = [p.pols_if_ci_init(j) if cell == "pols_if_ci"
                 else p.pols_if_ci_init(j) * p.resid_nominal_pp_init(j) for j in held]
        total = p.cells[cell](p.t_entry())
        assert len(terms) > 1 and total.hex() == _plain(terms).hex(), (cell, label, total)
        assert _plain(terms[::-1]).hex() != total.hex(), (cell, label, total)
        del p
    p = _point(sec_model, 1)
    rates = [p.ci_rate_at_age(p.age_at_entry(), _code(p, cause)) for cause in CAUSE_CODES]
    total = p.ci_rate_base(0)
    assert 0.0 < total < 1.0 and total.hex() == _plain(rates).hex(), (total, rates)
    assert _plain(rates[::-1]).hex() != total.hex(), (total, rates)
    del p
    s = mx.read_model(model_path(TWIN), name=_name("causes_s"))
    try:
        assert _point(s, 1).ci_rate_base(0).hex() == total.hex()
    finally:
        _release_all(s)
        s.close()


# Each value a decoded column can hold, and each int column written as a float, as (the S
# point, the columns it changes): both sexes, both 감액 scopes and both lapse bases; and the
# issue age, a premium term, the 전기납's 0 and the loan's year, written as floats, as an
# extract may write a whole number.
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"first_year_scope": "breast"}), (4, {"first_year_scope": "all"}),
    (1, {"lapse_basis": "log_linear"}), (3, {"lapse_basis": "table"}),
    (1, {"issue_age": 40.0}), (1, {"prem_term": 20.0}), (5, {"prem_term": 0.0}),
    (7, {"pol_loan_year": 12.0}),
]

# The cells each decoded point is compared on: every parameterless cell the two models
# share but the reports, the checks, model_point and pols_if_init, which a twin opens at 0
# (D4), each CI_KR_S's own, which read the text or the number themselves; and the decodes
# here, each against S's reading of the text.
DECODING_CELLS = (
    "sex", "first_year_scope", "lapse_basis", "age_at_entry", "sum_assured", "prem_term",
    "prem_period", "prem_period_mths", "prem_end", "premium_pp", "premium_mth_pp",
    "accel_rate", "resid_rate", "resid_floor_mult", "cv_floor_ratio", "breast_share",
    "mort_be_factor", "ci_be_factor", "mort_ci_factor", "pol_loan_util", "pol_loan_year",
    "omega_age", "proj_years", "proj_len", "ci_cover_end", "ci_wait_factor",
    "lapse_rate_ult", "prem_int_rate_mth", "i_loan_mth", "disc_factor_mth", "disc_factor",
    "prem_net_level_mth_pp", "prem_net_level_pp", "surr_chg_cap_pp",
    "surr_chg_period_mths")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_scope_all": lambda s: s.first_year_scope() == "all",
           "is_log_linear": lambda s: s.lapse_basis() == "log_linear"}
CAUSES = ("cancer", "ami", "stroke", "other", "ltc")


def test_every_decode_is_ci_kr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``CI_KR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin, the
    committed twin of its S point with the same columns changed, into a copy of SEC's: a
    twin opens with S's state at issue, which none of the columns changed moves, and T6
    holds the committed twins to the generator.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels, the terminal
    age and the pricing basis among them; each decode of :data:`DECODES` is S's comparison
    of the text, as an int or a bool; each number S reads with ``int``, the issue age, the
    premium term and the loan's year, written as a float, is S's ``int`` of its column; the
    sex's row of the mortality array, ``sex_code()``, holds S's rate for that sex at every
    age of the table, at the age less the table's first; the sex's plane of the incidence
    array holds S's rate of each cause, in :data:`CAUSES`' order, the order S sums them
    in, at every age of the table; and the lapse array holds S's rate of each policy year
    at the year less 1.  T1 and the splice see these through the cells that use them, at
    the values their points carry; this sees every value, on its own.
    """
    s_table, committed = _s_table(), _committed()
    rows, twins = [], []
    for i, (base, changes) in enumerate(DECODED, start=1):
        policy = f"CI-KR-8{i:03d}"
        row = s_table.loc[[base]].assign(**changes, policy_id=policy)
        row.index = pd.Index([i], name="point_id")
        rows.append(row)
        twin = committed.loc[[_label(committed, "twin", base, 0)]].assign(
            **changes, policy_id=policy, source_policy_id=policy)
        twin.index = pd.Index([i], name="point_id")
        twins.append(twin)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("decoded_s"))
    sec = None
    found = []
    try:
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", pd.concat(twins),
                                        _committed_cohorts().iloc[0:0]),
                            name=_name("decoded"))
        mort, incidence = s.Data.mort_table(), s.Data.ci_incidence_table()
        lapse = s.Data.lapse_table()
        rates, causes = sec.Data.mort_table_array(), sec.Data.ci_incidence_array()
        years = sec.Data.lapse_table_array()
        first, last = sec.Data.mort_age_first(), sec.Data.mort_age_last()
        ci_first, ci_last = sec.Data.ci_age_first(), sec.Data.ci_age_last()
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
            for a in range(ci_first, ci_last + 1):
                for c, cause in enumerate(CAUSES):
                    want = incidence.loc[(sp.sex(), a, cause), "ci_rate"]
                    if causes[row, a - ci_first, c] != want:
                        found.append(f"{case}: ci_rate row {row} at age {a}, cause {c}, "
                                     f"is {causes[row, a - ci_first, c]!r}, S's {cause} "
                                     f"{want!r}")
            del sp, p
        for y in lapse.index:
            if years[y - 1] != lapse.loc[y, "lapse_rate"]:
                found.append(f"lapse_rate at year {y} is {years[y - 1]!r}, S's "
                             f"{lapse.loc[y, 'lapse_rate']!r}")
        assert len(years) == lapse.index.max(), (len(years), lapse.index.max())
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


# A point carrying fewer cohorts than the companion's arrays are wide: the anchor restated
# at 13, 23 cohorts, the ten 감액 ones among them, whose cohort 24 lies inside the width,
# 1,031 as committed, where the arrays hold their padding.
FEW_COHORTS = ("derived", 1, 13)


def test_every_padded_array_holds_its_padding_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is what ``Data``'s docstring says, each array holds its file's numbers
    in their places, and each array's reader refuses a key outside it, by name, at both
    ends.

    ``Data`` tables the companion by point and cohort, ``j`` its point's cohorts counted
    from 1 in ``CI_KR_S``'s order, as wide as the most cohorts a point holds, and one
    more, and pads what no file holds, so that a read past a check, were one lost, would
    make every number after it NaN, or a label of 0 or a flag of -1, rather than another
    cohort's: column 0, which is no cohort, past each point's last and on a point with no
    cohort.  Inside, each element is the companion's column at that point's position and
    that cohort, every row of the file, the 감액 cohorts first and each kind by its label.
    The mortality table's array, the incidence table's, the lapse table's and the
    terminal ages pad nothing: each is held from its table's first key.

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its array before it reads it, at both ends, naming the point and the key: a cohort the
    point does not hold, below 1 or past its last, in each of the companion's four readers,
    on the point carrying the most cohorts, and on one carrying fewer,
    :data:`FEW_COHORTS`, whose next cohort lies inside the width, where the arrays hold
    their padding; an attained age below the mortality table's first and past its last;
    and an attained age below the incidence table's first and, with CI cover run to the
    table's last age plus one, past its last, and a cause outside the five, ``CANCER`` to
    ``LTC``, each in its one reader.
    """
    data = sec_model.Data
    first, last = data.mort_age_first(), data.mort_age_last()
    assert (first, last) == (YOUNGEST, OMEGA)
    rates = data.mort_table_array()
    assert rates.shape == (2, last - first + 1) and not np.isnan(rates).any()
    assert list(data.omega_age()) == [OMEGA, OMEGA]
    incidence = data.ci_incidence_array()
    assert incidence.shape == (2, data.ci_age_last() - data.ci_age_first() + 1, 5)
    assert not np.isnan(incidence).any()
    years = data.lapse_table_array()
    assert years.shape == (data.lapse_last_year(),) and not np.isnan(years).any()
    held, reduced = data.ci_cohort_count(), data.ci_cohort_reduced_count()
    labels, flags = data.ci_cohort_s(), data.ci_cohort_reduced()
    counts, nominals = data.pols_if_ci_init(), data.resid_nominal_pp_init()
    width = max(held) + 1
    assert labels.shape == flags.shape == counts.shape == nominals.shape == (
        len(_committed()), width)
    assert max(held) == 1030
    for i in range(len(held)):
        n = held[i]
        assert labels[i, 0] == 0 and flags[i, 0] == -1, i
        assert np.isnan(counts[i, 0]) and np.isnan(nominals[i, 0]), i
        assert (labels[i, n + 1:] == 0).all() and (flags[i, n + 1:] == -1).all(), i
        assert np.isnan(counts[i, n + 1:]).all() and np.isnan(nominals[i, n + 1:]).all(), i
        assert (labels[i, 1:n + 1] > 0).all() and not np.isnan(counts[i, 1:n + 1]).any(), i
        assert list(flags[i, 1:n + 1]) == [1] * reduced[i] + [0] * (n - reduced[i]), i
        assert data.ci_cohort_last()[i] == (max(labels[i, 1:n + 1]) if n else 0), i
    rows = list(_committed().index)
    for point_id, group in _committed_cohorts().groupby("point_id"):
        at = rows.index(point_id)
        group = group.sort_values(["reduced", "s"], ascending=[False, True])
        for j, (_, line) in enumerate(group.iterrows(), start=1):
            assert (labels[at, j], flags[at, j]) == (line["s"], line["reduced"]), line
            assert counts[at, j] == line["pols_if_ci_init"], line.to_dict()
            assert nominals[at, j] == line["resid_nominal_pp_init"], line.to_dict()
    assert sum(held) == len(_committed_cohorts()) > 0
    extract, moved = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, extract, moved), name=_name("padded"))
    try:
        held = model.Data.ci_cohort_count()
        most = int(np.argmax(held))
        few = list(extract.index).index(EXTRACT_LABELS[
            list(_committed().index).index(_label(_committed(), *FEW_COHORTS))])
        p, q = (projection(model, point_keys(model)[i]) for i in (most, few))
        assert p.point_id() != point_keys(model)[most] + 1
        assert held[few] + 1 < max(held) + 1 and held[few] == q.ci_cohorts_held() == 23
        for point in (p, q):
            n = point.ci_cohorts_held()
            for j in (0, n + 1):
                for cell in ("pols_if_ci_init", "resid_nominal_pp_init",
                             "ci_cohort_s_init", "ci_cohort_reduced_init"):
                    _refused_exactly(lambda: point.cells[cell](j),
                                     f"point_id {point.point_id()}: {COHORTS} holds no "
                                     f"cohort {j} for this point")
            for j in (1, n):
                at = list(model.Data.model_point_table().index).index(point.point_id())
                assert point.pols_if_ci_init(j) == model.Data.pols_if_ci_init()[at, j]
                assert point.ci_cohort_s_init(j) == model.Data.ci_cohort_s()[at, j]
        for age in (first - 1, last + 1):
            _refused_exactly(lambda: p.mort_rate_at_age(age),
                             f"point_id {p.point_id()}: {MORT} has no rate at attained "
                             f"age {age}")
        assert p.mort_rate_at_age(first) > 0.0 and p.mort_rate_at_age(last) == 1.0
        cancer, ltc = _code(p, "CANCER"), _code(p, "LTC")
        ci_first = model.Data.ci_age_first()
        _refused_exactly(lambda: p.ci_rate_at_age(ci_first - 1, cancer),
                         f"point_id {p.point_id()}: {INCIDENCE} has no rate at attained "
                         f"age {ci_first - 1}")
        for cause in (cancer - 1, ltc + 1):
            _refused_exactly(lambda: p.ci_rate_at_age(40, cause), "invalid cause")
        assert p.ci_rate_at_age(ci_first, cancer) > 0.0
    finally:
        _release_all(model)
        model.close()
    top = sec_model.Data.ci_age_last() + 1
    model = mx.read_model(_sec_inputs(tmp_path / "top", extract, moved),
                          name=_name("padded_top"))
    try:
        model.Projection.ci_cover_end_age = float(top)
        p = projection(model, point_keys(model)[0])
        _refused_exactly(lambda: p.ci_rate_at_age(top, _code(p, "CANCER")),
                         f"point_id {p.point_id()}: {INCIDENCE} has no rate at attained "
                         f"age {top}")
        del p
    finally:
        _release_all(model)
        model.close()


# The mortality and incidence tables moved whole by MOVED_AGES, every age that far past any
# a frame reads and no gap in it, so that every frame refuses them by name before a rate of
# them is read: their arrays and the terminal ages, asked directly, are held from the
# tables' first ages (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
# review of M8*).
MOVED_AGES = 2 ** 40


def _moved_ages(table):
    """A table of ages with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


def test_the_age_arrays_are_held_from_the_tables_first_ages(sec_model, tmp_path):
    """``Data.mort_table_array()`` and ``Data.ci_incidence_array()`` hold their tables'
    ages alone, from the first, and pad nothing below it, and ``Data.omega_age()`` holds
    each sex's terminal age as the table states it (KRLIB-SEC-PLAN.md §4, after
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).

    Asked directly on the tables moved whole by ``2**40`` (:data:`MOVED_AGES`), each array
    is the shipped table's, every rate in its place, where an array padded from age 0
    would ask for 16 TiB and raise an unnamed ``MemoryError``; each first age is the
    shipped one moved, and each terminal age the shipped one moved, an int64 past 2**32;
    and the first point's frame is refused by name, its whole message held: by ``proj_len``
    on the moved mortality table, which reads the terminal age against ``omega_age_max``
    before any rate, and on the moved incidence table by the first read of a rate, the
    issue age's, which the table no longer holds.  The compiled model's arrays and the
    first point's frame are held alike
    (:func:`test_the_compiled_age_arrays_are_held_from_the_tables_first_ages`).
    """
    shipped = sec_model.Data
    model = mx.read_model(temp_inputs(tmp_path / "mort", model_path(SEC),
                                      edits={MORT: _moved_ages}),
                          name=_name("moved_mortality"))
    try:
        data = model.Data
        assert data.mort_age_first() == shipped.mort_age_first() + MOVED_AGES
        np.testing.assert_array_equal(data.mort_table_array(), shipped.mort_table_array())
        assert list(data.omega_age()) == [OMEGA + MOVED_AGES] * 2
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, f"point_id {p.point_id()}: {MORT}'s terminal age "
                                      f"for the point's sex, {OMEGA + MOVED_AGES}, is past "
                                      f"omega_age_max, {OMEGA}")
        del p
    finally:
        _release_all(model)
        model.close()
    model = mx.read_model(temp_inputs(tmp_path / "incidence", model_path(SEC),
                                      edits={INCIDENCE: _moved_ages}),
                          name=_name("moved_incidence"))
    try:
        data = model.Data
        assert data.ci_age_first() == shipped.ci_age_first() + MOVED_AGES
        np.testing.assert_array_equal(data.ci_incidence_array(),
                                      shipped.ci_incidence_array())
        p = projection(model, point_keys(model)[0])
        _refused_exactly(p.result_cf, f"point_id {p.point_id()}: {INCIDENCE} has no rate "
                                      f"at attained age {p.age_at_entry()}")
        del p
    finally:
        _release_all(model)
        model.close()


# Data's readers, each a DataFrame or a path, which only the label accessors, the reports
# and Data's own cells read.  Every other Data cell is a vector, an int or a float in the
# Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "ci_cohorts", "mort_table",
           "ci_incidence_table", "lapse_table")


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
    each vector is of R5's kind, int64 for ages, months, terms, years, labels, codes,
    flags and counts of rows, float64 for counts of lives, amounts, rates, factors and
    shares, as the table states it: a month held as a float64 reads the same numbers, and
    compiled reads a double through ``int()``, Python arithmetic, which neither C3 nor C5
    sees.  Every cell is in the table, and every cell the table names is a cell.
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


# The int codes the Projection docstring's *Codes* table lists, in its order, each with the
# cell it is a code of: the timings, the kinds and their total, the causes and the flags.
CAUSE_CODES = ("CANCER", "AMI", "STROKE", "OTHER", "LTC")
FLAGS = ("FULL", "REDUCED")
CODE_CELLS = {**{c: "pols_if_at" for c in TIMINGS}, **{c: "claims" for c in KINDS},
              "ALL": "claims", **{c: "ci_rate_at_age" for c in CAUSE_CODES},
              **{c: "pols_ci_in" for c in FLAGS}}


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[point, j]`` those by the most cohorts a point holds and ``j`` 0, ``[sex, age]`` the
    two sexes by the mortality table's ages, its first to its last, ``[sex]`` the two
    sexes, ``[sex, age, cause]`` the two sexes by the incidence table's ages and the five
    causes, ``[year]`` the lapse table's policy years, and ``scalar`` an int, and the
    vector must have that shape.  The From column must name only columns of the table the
    vector reads, the model point table, the companion, the mortality, incidence or lapse
    table, or their values, and only files ``Data`` reads; and where it names one column
    alone, the vector must be that column, element by element.  And the *Codes* table must
    list exactly the timings, the kinds, the total, the causes and the flags, each with
    the value the model's Reference of that name holds and the cell it is a code of.  A
    table the docutils build renders without a fault can still say what the model does
    not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    cohorts = data.ci_cohorts().reset_index()
    mort = data.mort_table().reset_index()
    incidence = data.ci_incidence_table().reset_index()
    lapse = data.lapse_table().reset_index()
    n = len(table)
    shapes = {"[point]": (n,), "[point, j]": (n, max(data.ci_cohort_count()) + 1),
              "[sex, age]": (2, data.mort_age_last() - data.mort_age_first() + 1),
              "[sex]": (2,),
              "[sex, age, cause]": (2, data.ci_age_last() - data.ci_age_first() + 1, 5),
              "[year]": (data.lapse_last_year(),), "scalar": ()}
    files = {data.model_point_file, data.ci_cohort_file, data.mort_table_file,
             data.ci_incidence_file, data.lapse_table_file}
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
        sources = ([cohorts] if data.ci_cohort_file in came
                   else [mort] if data.mort_table_file in came
                   else [incidence] if data.ci_incidence_file in came
                   else [lapse] if data.lapse_table_file in came else [table])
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
    assert [c[0] for c in codes] == list(CODE_CELLS), [c[0] for c in codes]
    for code, value, meaning in codes:
        cell = CODE_CELLS[code]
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
    assert {"point_id", "sex_code", "is_scope_all", "is_log_linear", "omega_age",
            "age_at_entry", "prem_term", "pol_loan_year", "duration_mth_init",
            "policy_count", "sum_assured", "premium_pp", "accel_rate", "cv_floor_ratio",
            "resid_floor_mult", "mort_be_factor", "ci_be_factor", "mort_ci_factor",
            "pol_loan_util", "waived_frac_init", "loan_pp_init", "prem_int_rate", "i_loan",
            "ci_cohorts_held", "ci_cohorts_reduced_held"} <= set(names)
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


# The cells of each parameter the spec sizes other than t, read from the model's source: d
# the policy month-ends'; u the policy months'; a cohort's label and flag; the ages', and an
# age and a cause; a carried cohort's four readers; and a month and a code, a timing, a kind
# or a flag.
PARAM_CELLS = {
    "d": {"pol_val_pp", "cum_prem_pp", "base_benefit_pp", "surr_chg_pp", "cv_std_pp",
          "cv_mult", "cv_pp", "cv_pp_ci", "loan_avail_pp", "loan_avail_ci_pp",
          "pol_loan_draw", "loan_pp", "check_cv_carve_out_resid",
          "check_loan_roll_fwd_resid"},
    "u": {"mort_rate_base", "mort_rate_base_mth", "mort_rate_ci_base",
          "mort_rate_ci_base_mth", "ci_wait_factor_mth", "ci_wait_share", "ci_rate_base",
          "ci_rate_mth_base", "ci_reduced_share_at", "lapse_rate_base", "epv_resid",
          "epv_ben", "annuity_due", "check_pol_val_roll_fwd_resid"},
    ("s", "reduced"): {"accel_benefit_pp", "resid_nominal_pp"},
    "y": {"mort_rate_at_age"}, ("y", "cause"): {"ci_rate_at_age"},
    "j": {"ci_cohort_s_init", "ci_cohort_reduced_init", "pols_if_ci_init",
          "resid_nominal_pp_init"},
    ("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims"},
    ("t", "reduced"): {"pols_ci_in"},
}


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (omega_age_max - issue_age_min + 1) +
    future_horizon_mth + 2``, the longest cover, issued at the horizon, its frame's month
    after it and the counts' look-ahead past that; ``d`` and ``u`` to ``12 *
    (omega_age_max - issue_age_min + 1) + 1``, the month-ends and the months 0 to the
    longest cover's last month-end; a cohort's label likewise, beside its flag's 2; ``y``
    to ``omega_age_max + 1``, the ages 0 to the terminal age, beside the cause's 5; and
    ``j`` to ``12 * (ci_cover_end_age - issue_age_min) + 13``, the most cohorts a point
    can hold, every full label of the longest CI cover and the first year's twelve 감액
    labels, and ``j`` 0.  The three 2-D caches of ``t`` share one inner width, 6, the
    kinds' with their total, the widest, since gcc refuses two widths of one outer size and
    MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record --
    M8*); and the codes are dense from 0, ints, as the caches index them.  A change to a
    bound or a size is derived again in the comment and here.  And each cell takes the
    parameters the comment sizes it by, read from the model's source (:data:`PARAM_CELLS`),
    ``t`` every other cell with a parameter, so that a cell renamed off its cache is held
    here as well as by C3 on a build.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max - issue_age_min + 1) + future_horizon_mth + 2",
                    "12 * (omega_age_max - issue_age_min + 1) + 1", "omega_age_max + 1",
                    "12 * (ci_cover_end_age - issue_age_min) + 13"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, (*KINDS, "ALL"), CAUSE_CODES, FLAGS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    youngest, omega = proj["issue_age_min"], proj["omega_age_max"]
    assert type(proj["ci_cover_end_age"]) is float and proj["ci_cover_end_age"] % 1 == 0
    months = 12 * (omega - youngest + 1)
    t = months + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS) + 1, len(FLAGS))
    cohorts = 12 * (int(proj["ci_cover_end_age"]) - youngest) + 13
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     ("t", "reduced"): (t, width), "d": months + 1, "u": months + 1,
                     ("s", "reduced"): (months + 1, len(FLAGS)), "y": omega + 1,
                     ("y", "cause"): (omega + 1, len(CAUSE_CODES)), "j": cohorts}, sizes
    assert (t, width, months, cohorts) == (1274, 6, 1152, 1033)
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
    the comment states in the export, every cell the last month and the frame's closing
    time read bisected, cold, one subprocess at a time, and the reports, checks and cells
    the sample runs in ascending ``t`` less, from a script's top level (measured at M6).
    The limit is four times the first, rounded up to the thousand (JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M18*).  No build can tell a lower limit above the sample's
    need: a limit of 1,000 builds the same model.  So this holds the limit, read from the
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
# which Data.point_id refuses when a refusal first names a point, here a point past its
# cover, whose companion rows go with its label (_not_held_cohorts); and a code no cell
# takes, each refused by the cell, ValueError and its message: a timing and a flag inside
# the caches' width, 6, which the cells' own refusals hold, and which the compiled refusal
# test asks compiled too; and a kind, a cause and a flag of a label past the codes, and a
# cause below them, which compiled meet their caches' ends first (the compiled refusal
# test's COMPILED_ONLY).  The point moved past its cover is the anchor cell valued
# at 13, the table's tenth row, moved to policy month 852, the end of its cover.
NOT_HELD_POINT = 10
NO_TIMING, NO_KIND, NO_CAUSE = 4, 6, 5


def _past_its_cover(table):
    """The committed table with :data:`NOT_HELD_POINT` moved to the end of its cover."""
    return _set("duration_mth", [NOT_HELD_POINT], 852)(table)


NOT_HELD = [
    ("a label with a fraction",
     lambda t: _past_its_cover(t).rename(index={NOT_HELD_POINT: 10.5}),
     "result_cf", (), f"{TABLE}: point_id must be a whole number; [10.5] is not"),
    ("a label of 2**53", lambda t: _past_its_cover(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"{TABLE}: point_id must be below 2**53 in size; [{2 ** 53}] is not"),
    ("a timing no cell takes", None, "pols_if_at", (0, NO_TIMING), "invalid timing"),
    ("the last code of the timings' width", None, "pols_if_at", (0, 5), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, NO_KIND), "invalid kind"),
    ("a cause no cell takes", None, "ci_rate_at_age", (40, NO_CAUSE), "invalid cause"),
    ("a cause below the codes", None, "ci_rate_at_age", (40, -1), "invalid cause"),
    ("a flag no month's entrants take", None, "pols_ci_in", (0, 2), "invalid flag"),
    ("the last code of the flags' width", None, "pols_ci_in", (0, 5), "invalid flag"),
    ("a flag no label takes", None, "accel_benefit_pp", (1, 2), "invalid flag"),
    ("a flag no nominal takes", None, "resid_nominal_pp", (1, 2), "invalid flag"),
]


def _not_held_cohorts(cohorts):
    """The committed companion without the rows of :data:`NOT_HELD_POINT`, whose label the
    cases change: a companion row naming a label the table no longer holds is refused by
    ``Data.ci_cohorts``, which every other point reads."""
    return cohorts[cohorts["point_id"] != NOT_HELD_POINT].reset_index(drop=True)


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor cell valued at 13, the table's tenth row, moved past its
    cover, a refusal of ``proj_len()``'s, which meets the label's own first.  A projection
    that names no point reads no label, and runs.  And a timing, a kind, a cause or a flag
    no cell takes is refused by the cell, before any guard, as ``CI_KR_S``'s timings and
    kinds are (:data:`NOT_HELD`), on point 1: the codes inside the caches' width that no
    cell takes, a timing's 4 and 5 and a month's flags 2 and 5, are refused alike in both
    engines, which the compiled refusal test asks of each; compiled, a code outside a
    cache, past it or below it, raises ``IndexError`` instead, which that test holds
    (:data:`COMPILED_ONLY`).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t),
                         _not_held_cohorts if edit is not None else None)
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused_exactly(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 852
        del p
    finally:
        _release_all(model)
        model.close()


# No divisor an accepted input brings to 0 (§6.3, *C*; measured at M6): the annuity's sum
# opens with 1 and runs while a premium is due, a year or more; the survivorship's 1 - q is
# below 1 only where q is a table rate below 1 at an age below the terminal age, which
# Data's check of the table holds; the monthly rates' roots and the terminal year's spread,
# 1 / (12 - u % 12), divide by 1 to 12; the surrender charge's run-off divides by its
# period, guarded where it is 0; the waiting period's share and the 감액's share divide by
# the causes' total and the month's base rate, each guarded where it is 0; the post-CI
# survival's ratios divide by the survival at a cohort's first month, guarded where it is
# 0, and at the valuation date, 1; the in-force mean residual by the post-CI count,
# guarded; and the log-linear curve by its target rate and its years less 1, which
# proj_len refuses at 0 and guards where the premium term is a year.  So no case is listed
# here, as Term_KR_SEC's ZERO_DIVISORS lists two, and the compiled division by a C double
# meets no 0 the model accepts.


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16.  Python's float power raises OverflowError past the
# largest float, where C's pow gives an infinity, so the cell calls Python's own power where
# its is infinite from a finite base and power, and raises the platform's message in both
# engines (USLIB-SEC-PLAN.md, *Record -- M22*).  Every other power of the model raises a
# base of 0 to 2 to a power of 1/12, a month's root, or a base of 1 or more from a rate
# Data holds finite, and passes no float.
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns E's value, the infinity CI_KR_S's power gives; without
# that half it would raise the float Python's power returns, which is no exception, a
# TypeError in both engines.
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
    """Each power an accepted input pushes past the largest float raises what ``CI_KR_S``
    raises: Python's ``OverflowError``, on the twin of the S point, through the same call
    and through its report (:data:`OVERFLOWS`).  The compiled refusal test holds the
    compiled model, whose C power gives an infinity there, to the same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    returns ``CI_KR_S``'s value on the twin, the infinity its power gives, and the report
    what S's gives, column by column, to T1's 1e-9 over the frame, each infinity and NaN in
    S's place, the expenses infinite from the first anniversary.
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
            _release_all(s if model is s else sec)
            model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M5 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-10 relative, floored at 1e-10 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py CI_KR_SEC
    --check`` runs the same comparison from the command line.  Until the freeze, the block
    below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("CI_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py CI_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# CI_KR_SEC's fingerprint, frozen from the model as M5 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: CI_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 852, "months": (0, 212, 425, 638, 851),
        "result_cf": {
            "pols_if": (315.74783207631845, 1.0, (
                1.0, 0.6124241144715347, 0.44317597625578387, 0.03866522292232448,
                1.0220119934657986e-08)),
            "premiums": (47558554.65143698, 306740.0, (
                306740.0, 163731.4273844577, 0.0, 0.0, 0.0)),
            "claims_ci": (34187433.62715351, 96051.05700667937, (
                11751.633242638076, 56451.97224717155, 77661.45981996448,
                14017.033646827842, 0.0)),
            "claims_death": (14003973.110035002, 40134.85858757938, (
                5667.600878534925, 9528.109333680597, 31550.44288571217, 23873.822511857816,
                1.0220119934657985)),
            "claims_death_ci": (36093568.46071236, 175566.74549858304, (
                0.0, 2450.1305620412572, 78288.9090757385, 79645.60468995738, 0.0)),
            "claims_lapse": (6186437.79922257, 22667.506484184076, (
                0.0, 2089.543577753895, 11989.498468094986, 1196.1766590550349, 0.0)),
            "claims_lapse_ci": (1713420.6575955208, 5808.845311786763, (
                0.0, 1457.3263053544722, 5787.587410280615, 560.8202169380567, 0.0)),
            "claim_expenses": (291563.23275384074, 855.0188419940148, (
                61.071427295497564, 252.43333782863354, 665.7027100829595,
                369.8713070793887, 0.0030660359803973956)),
            "expenses": (2441629.8412937047, 505000.0, (
                505000.0, 3626.4829632414226, 3139.0215468539564, 327.58449152052833,
                0.00010254681152739542)),
            "commissions": (4266347.864799766, 2944704.0, (
                2944704.0, 4911.942821533731, 0.0, 0.0, 0.0)),
            "net_cf": (-51625819.94212931, 3160444.3055484686, (
                -3160444.3055484686, 82963.48623585215, -209082.62191672766,
                -119990.91352323604, -1.0251805762577233)),
        },
        "result_pols": {
            "pols_if": (315.74783207631845, 1.0, (
                1.0, 0.6124241144715347, 0.44317597625578387, 0.03866522292232448,
                1.0220119934657986e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (246.94864450195263, 1.0, (
                1.0, 0.5366161521482414, 0.22543825351068705, 0.019714759595774248,
                1.0220119934657986e-08)),
            "pols_if_ci": (68.79918757436582, 0.2178167855295592, (
                0.0, 0.07580796232329327, 0.2177377227450968, 0.018950463326550232, 0.0)),
            "pols_if_pay": (155.04516741030503, 1.0, (
                1.0, 0.5337791855788541, 0.0, 0.0, 0.0)),
            "pols_ci": (0.4273447323445126, 0.0012006382125834922, (
                0.00014689541553297594, 0.0007056496530896444, 0.000970768247749556,
                0.00017521292058534803, 0.0)),
            "pols_death": (0.1400281093587748, 0.0004013485858757938, (
                5.667600878534925e-05, 9.528109333680597e-05, 0.0003155044288571217,
                0.00023873822511857816, 1.0220119934657986e-08)),
            "pols_death_ci": (0.404504600809515, 0.0019092662085767903, (
                0.0, 4.0513713002328155e-05, 0.0009327363570031871, 0.0008189532112273696,
                0.0)),
            "pols_lapse": (0.43262715829671117, 0.008739831412503838, (
                0.008739831412503838, 7.255770662415129e-05, 0.00014998539790914514,
                1.2914627943862686e-05, 0.0)),
            "pols_lapse_ci": (0.022840131534997577, 7.243709700229945e-05, (
                0.0, 2.530223720752239e-05, 7.240116031332394e-05, 6.054945471744176e-06,
                0.0)),
            "mort_rate_mth": (14.694161648942943, 1.0, (
                5.6684335454360024e-05, 0.00017779292044695083, 0.001405568510234545,
                0.012218206956752242, 1.0)),
            "ci_rate_mth": (2.9384524626577573, 0.014285577108854808, (
                0.00014689541553297594, 0.0013149989061356226, 0.0043061380783077086,
                0.008887398283208281, 0.0)),
            "lapse_rate_mth": (0.8829893077133213, 0.008741610954696721, (
                0.008741610954696721, 0.00013541553827889352, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    2: {"rows": 852, "months": (0, 212, 425, 638, 851),
        "result_cf": {
            "pols_if": (353.3406603939899, 1.0, (
                1.0, 0.6191594285925806, 0.5011818041956762, 0.1588680584121897,
                3.873507779807891e-05)),
            "premiums": (41191446.77340465, 262050.0, (
                262050.0, 145963.96770024468, 0.0, 0.0, 0.0)),
            "claims_ci": (29122153.123276122, 58474.592071101295, (
                5591.406629663704, 35170.147756874605, 57111.62545061287, 40730.2301830926,
                0.0)),
            "claims_death": (17508802.86052702, 55275.705979469974, (
                3000.285401527274, 5264.159654659476, 25125.907089626584,
                52265.021772028194, 3873.5077798078905)),
            "claims_death_ci": (30246688.868315153, 146209.9264605106, (
                0.0, 874.2603480537074, 27631.834084797356, 141583.2183760765, 0.0)),
            "claims_lapse": (7558298.483623188, 20941.56681120284, (
                0.0, 1884.178865003487, 16456.072570296943, 4929.897214184696, 0.0)),
            "claims_lapse_ci": (1496364.6480585895, 4403.132309969327, (
                0.0, 982.9029107394093, 3909.84762806375, 2176.8923903286977, 0.0)),
            "claim_expenses": (264722.28039741423, 810.8762270526553, (
                29.96863106582071, 152.69764987136202, 398.25409329566344,
                764.9035131191202, 11.620523339423672)),
            "expenses": (2735419.693916054, 505000.0, (
                505000.0, 3666.3662750426392, 3549.877625481591, 1345.982466940916,
                0.3886606759856506)),
            "commissions": (3661601.076705013, 2515680.0, (
                2515680.0, 4378.91903100734, 0.0, 0.0, 0.0)),
            "net_cf": (-51402604.26141392, 2767251.6606622566, (
                -2767251.6606622566, 93590.33520899265, -134183.41854217477,
                -243796.1459157707, -3885.5169638232996)),
        },
        "result_pols": {
            "pols_if": (353.3406603939899, 1.0, (
                1.0, 0.6191594285925806, 0.5011818041956762, 0.1588680584121897,
                3.873507779807891e-05)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (289.8176074511048, 1.0, (
                1.0, 0.5599685063955596, 0.3396055324913545, 0.08396952375144105,
                3.873507779807891e-05)),
            "pols_if_ci": (63.523052942885116, 0.1699786056966913, (
                0.0, 0.05919092219702097, 0.16157627170432162, 0.07489853466074864, 0.0)),
            "pols_if_pay": (157.18926454266227, 1.0, (
                1.0, 0.5570080812831318, 0.0, 0.0, 0.0)),
            "pols_ci": (0.3642377747995721, 0.0007309324008887662, (
                6.98925828707963e-05, 0.0004396268469609326, 0.0007138953181326608,
                0.0005091278772886575, 0.0)),
            "pols_death": (0.1750307319142379, 0.0005527570597946998, (
                3.000285401527274e-05, 5.2641596546594755e-05, 0.00025125907089626584,
                0.000522650217720282, 3.873507779807891e-05)),
            "pols_death_ci": (0.343139094610904, 0.0015823654208817792, (
                0.0, 1.672372273034611e-05, 0.0003623592552899516, 0.0015179002820547946,
                0.0)),
            "pols_lapse": (0.46073149328619123, 0.008740737707651314, (
                0.008740737707651314, 7.576177591652745e-05, 0.0002265922954095006,
                5.549560944177091e-05, 0.0)),
            "pols_lapse_ci": (0.021098680188667954, 5.655701989251433e-05, (
                0.0, 1.9760987519357378e-05, 5.383674293849872e-05, 2.4505170116497793e-05,
                0.0)),
            "mort_rate_mth": (8.008354380754074, 1.0, (
                3.0004951138806746e-05, 9.408200089522367e-05, 0.0007414141965617072,
                0.006262254237427434, 1.0)),
            "ci_rate_mth": (1.8141971764957507, 0.011240745739034774, (
                6.98925828707963e-05, 0.0007850920934656669, 0.0021021310015049144,
                0.006063245979526233, 0.0)),
            "lapse_rate_mth": (0.8829893077133213, 0.008741610954696721, (
                0.008741610954696721, 0.00013541553827889352, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    3: {"rows": 852, "months": (0, 212, 425, 638, 851),
        "result_cf": {
            "pols_if": (253.53151089632456, 1.0, (
                1.0, 0.5057532680658584, 0.2654367551699297, 0.016438818997202218,
                2.783268066452943e-09)),
            "premiums": (46558040.53790194, 313227.5, (
                313227.5, 136853.0238409614, 0.0, 0.0, 0.0)),
            "claims_ci": (14280624.747854942, 40845.09031562942, (
                7344.770776648797, 28879.655984653687, 27239.339225296106,
                3424.846851216138, 0.0)),
            "claims_death": (7877865.304558066, 19653.917198603507, (
                5667.600878534925, 7799.012400447014, 17705.836969112737, 9333.12287507941,
                0.2783268066452943)),
            "claims_death_ci": (20089507.210010845, 94453.48204029014, (
                0.0, 2035.2580750699128, 48885.412260501085, 36585.24480480483, 0.0)),
            "claims_lapse": (18748775.518133253, 58525.51732621897, (
                0.0, 56527.22049123812, 23262.705642024153, 1646.9419910528, 0.0)),
            "claims_lapse_ci": (3879913.307207421, 12745.813199689097, (
                0.0, 4256.522811802381, 12707.203225585215, 905.818495933739, 0.0)),
            "claim_expenses": (178523.8760370569, 456.6831766373246, (
                61.071427295497564, 207.3397437806259, 395.0870994751008,
                161.75078753459263, 0.000834980419935883)),
            "expenses": (2011943.8782361478, 505000.0, (
                505000.0, 2994.829182758702, 1880.0921946285969, 139.2750837933808,
                2.7926802000912096e-05)),
            "commissions": (4295854.538802537, 3006984.0, (
                3006984.0, 4105.590715228842, 0.0, 0.0, 0.0)),
            "net_cf": (-24804967.84293834, 3211829.9430824793, (
                -3211829.9430824793, 30047.594435982108, -132075.676616623,
                -52197.00088941489, -0.2791897138672311)),
        },
        "result_pols": {
            "pols_if": (253.53151089632456, 1.0, (
                1.0, 0.5057532680658584, 0.2654367551699297, 0.016438818997202218,
                2.783268066452943e-09)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (206.52591877138906, 1.0, (
                1.0, 0.4392346769248975, 0.12651400735389812, 0.007707197859438781,
                2.783268066452943e-09)),
            "pols_if_ci": (47.00559212493549, 0.14176618435777472, (
                0.0, 0.06651859114096093, 0.13892274781603162, 0.008731621137763436, 0.0)),
            "pols_if_pay": (148.63969650781596, 1.0, (
                1.0, 0.4369125438889031, 0.0, 0.0, 0.0)),
            "pols_ci": (0.28561431854389596, 0.0008169018063125885, (
                0.00014689541553297594, 0.0005775931196930738, 0.0005447867845059222,
                6.849693702432276e-05, 0.0)),
            "pols_death": (0.0787749949746322, 0.00019653917198603508, (
                5.667600878534925e-05, 7.799012400447015e-05, 0.00017705836969112739,
                9.333122875079411e-05, 2.783268066452943e-09)),
            "pols_death_ci": (0.23069027327166153, 0.0010434675927390544, (
                0.0, 3.5549235571209134e-05, 0.0005951118440532865, 0.00037734112600685865,
                0.0)),
            "pols_lapse": (0.6356106864814722, 0.00782682669980393, (
                0.00782682669980393, 0.0010367240650684595, 0.000297350611619031,
                1.7835930745357066e-05, 0.0)),
            "pols_lapse_ci": (0.054924045272234184, 0.00016593053623898665, (
                0.0, 7.806574592133706e-05, 0.00016242713591617757, 9.809766251093001e-06,
                0.0)),
            "mort_rate_mth": (14.694161648942943, 1.0, (
                5.6684335454360024e-05, 0.00017779292044695083, 0.001405568510234545,
                0.012218206956752242, 1.0)),
            "ci_rate_mth": (2.9384524626577573, 0.014285577108854808, (
                0.00014689541553297594, 0.0013149989061356226, 0.0043061380783077086,
                0.008887398283208281, 0.0)),
            "lapse_rate_mth": (2.1836264078989096, 0.007828420342483211, (
                0.007828420342483211, 0.002363824632785727, 0.002363824632785727,
                0.002363824632785727, 0.002363824632785727)),
        },
    },
    4: {"rows": 912, "months": (0, 227, 455, 683, 911),
        "result_cf": {
            "pols_if": (381.75556538667604, 1.0, (
                1.0, 0.6184943674378, 0.5043696311459851, 0.18160600692969775,
                3.672423050603949e-05)),
            "premiums": (17385254.21240525, 109066.66666666667, (
                109066.66666666667, 61966.45444784175, 0.0, 0.0, 0.0)),
            "claims_ci": (14104864.341099951, 27719.50542038478, (
                783.246643130887, 13512.747291287684, 26797.14737543126, 19375.933657429032,
                0.0)),
            "claims_death": (8359881.685276601, 26203.093980552123, (
                1307.6368767820684, 1857.808577130849, 9256.75301654164, 23291.96444450051,
                1836.2115253019745)),
            "claims_death_ci": (14620555.965884611, 70331.87278833143, (
                0.0, 239.96686998550214, 8622.426947767392, 62463.92780294692, 0.0)),
            "claims_lapse": (3545847.4561408805, 9991.124694558512, (
                0.0, 0.0, 8330.292392611256, 2771.5706745120096, 0.0)),
            "claims_lapse_ci": (752916.6499441855, 2141.130122765343, (
                0.0, 389.0091548308487, 1739.8875301042187, 1249.6575691778485, 0.0)),
            "claim_expenses": (255745.3850819689, 775.862401993982, (
                19.594520907655717, 115.25309663627087, 326.72762847797026,
                690.945679587977, 11.017269151811847)),
            "expenses": (2970504.733412612, 505000.0, (
                505000.0, 3699.0523816857253, 3644.2634343581412, 1585.247750624127,
                0.38728060019379323)),
            "commissions": (1531197.966464843, 1047040.0, (
                1047040.0, 1858.9936334352524, 0.0, 0.0, 0.0)),
            "net_cf": (-28756259.970900405, 1445083.811374154, (
                -1445083.811374154, 40293.623442849625, -58717.49832529189,
                -111429.24757877842, -1847.6160750539802)),
        },
        "result_pols": {
            "pols_if": (381.75556538667604, 1.0, (
                1.0, 0.6184943674378, 0.5043696311459851, 0.18160600692969775,
                3.672423050603949e-05)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (317.6515481388076, 1.0, (
                1.0, 0.5713860042273424, 0.35565382381613986, 0.09515003380268666,
                3.672423050603949e-05)),
            "pols_if_ci": (64.10401724786843, 0.16575228944596251, (
                0.0, 0.04710836321045756, 0.14871580732984527, 0.08645597312701109, 0.0)),
            "pols_if_pay": (159.4002525587278, 1.0, (
                1.0, 0.5681520884582067, 0.0, 0.0, 0.0)),
            "pols_ci": (0.3533188543758923, 0.0006929876355096195, (
                3.916233215654435e-05, 0.0003378186822821921, 0.0006699286843857815,
                0.00048439834143572575, 0.0)),
            "pols_death": (0.16714331144756028, 0.0005240618796110425, (
                2.6152737535641368e-05, 3.715617154261698e-05, 0.00018513506033083279,
                0.0004658392888900102, 3.672423050603949e-05)),
            "pols_death_ci": (0.33202245111644374, 0.0015223415561483095, (
                0.0, 9.202134962760539e-06, 0.00023402835020995314, 0.0013529146349675208,
                0.0)),
            "pols_lapse": (0.4795378341765454, 0.008741039995767995, (
                0.008741039995767995, 6.0670865141446215e-05, 0.00023740425138769463,
                6.303131410794916e-05, 0.0)),
            "pols_lapse_ci": (0.021296403259448576, 5.515272012755089e-05, (
                0.0, 1.5728576950466466e-05, 4.958489775815639e-05, 2.8419826885379274e-05,
                0.0)),
            "mort_rate_mth": (8.010004240592203, 1.0, (
                2.615376177794726e-05, 6.506661343674836e-05, 0.0005215308718783396,
                0.00492089116203831, 1.0)),
            "ci_rate_mth": (1.8256941171672638, 0.011240745739034774, (
                3.916233215654435e-05, 0.0005912267360118628, 0.001883653821565856,
                0.005090889851287139, 0.0)),
            "lapse_rate_mth": (0.9231367284100402, 0.008741610954696721, (
                0.008741610954696721, 0.00010625165193045571, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    5: {"rows": 1152, "months": (0, 287, 575, 863, 1151),
        "result_cf": {
            "pols_if": (397.4320203823159, 1.0, (
                1.0, 0.497809314629152, 0.4112547455440557, 0.11597975629427132,
                7.032032584311421e-09)),
            "premiums": (2563266.8626734875, 12438.333333333334, (
                12438.333333333334, 6041.27435148943, 0.0, 0.0, 0.0)),
            "claims_ci": (2437977.381578284, 6608.867282839085, (
                28.043674394011166, 697.6623726425545, 5499.261187024086, 2265.704712833368,
                0.0)),
            "claims_death": (1043286.2760007195, 2761.5099936108054, (
                419.52865219025, 260.23310560890565, 966.5431644109651, 2367.197952158931,
                0.07032032584311422)),
            "claims_death_ci": (2562536.213576603, 12363.966399679313, (
                0.0, 5.4410778222947185, 634.0474746635944, 10801.751111873662, 0.0)),
            "claims_lapse": (758248.2654104134, 1647.6706675215287, (
                0.0, 199.28124325963634, 1467.4810564878842, 269.1523016646464, 0.0)),
            "claims_lapse_ci": (130659.14998568583, 414.8166612261998, (
                0.0, 10.8333479034106, 218.86132094940174, 204.0201303365495, 0.0)),
            "claim_expenses": (208932.27340131183, 598.3471565067484, (
                13.63749735548292, 34.382022410817974, 261.3176478884042, 504.1420080380484,
                0.0021096097752934264)),
            "expenses": (3226547.0014100336, 505000.0, (
                505000.0, 3129.1373027057407, 3282.3545808752137, 1175.3568283541772,
                9.048599954481226e-05)),
            "commissions": (192039.05670770287, 119408.0, (
                119408.0, 181.2382305446829, 0.0, 0.0, 0.0)),
            "net_cf": (-7996958.755397266, 612430.8764906065, (
                -612430.8764906065, 1523.0656485913867, -12329.866432299548,
                -17587.325045259386, -0.07252042161795245)),
        },
        "result_pols": {
            "pols_if": (397.4320203823159, 1.0, (
                1.0, 0.497809314629152, 0.4112547455440557, 0.11597975629427132,
                7.032032584311421e-09)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (345.11714241909124, 1.0, (
                1.0, 0.4891960006877483, 0.3167477775398112, 0.04589811817506815,
                7.032032584311421e-09)),
            "pols_if_ci": (52.31487796322469, 0.15583165452035327, (
                0.0, 0.008613313941403685, 0.0945069680042445, 0.07008163811920316, 0.0)),
            "pols_if_pay": (206.07800048292808, 1.0, (
                1.0, 0.4856980585412914, 0.0, 0.0, 0.0)),
            "pols_ci": (0.30474732895723217, 0.0008261084103548857, (
                3.5054592992513956e-06, 8.72077965803193e-05, 0.0006874076483780108,
                0.00028321308910417097, 0.0)),
            "pols_death": (0.10432063117087484, 0.00027615099936108056, (
                4.1952865219025e-05, 2.6023310560890563e-05, 9.665431644109651e-05,
                0.00023671979521589312, 7.032032584311421e-09)),
            "pols_death_ci": (0.28737295120959916, 0.001346082067206535, (
                0.0, 1.3756342281833698e-06, 8.699686147557343e-05, 0.0011605404758067638,
                0.0)),
            "pols_lapse": (0.5909320398718928, 0.00874121357570913, (
                0.00874121357570913, 0.00010580614690075001, 0.00021141880356812765,
                3.0363618255355447e-05, 0.0)),
            "pols_lapse_ci": (0.017374377747632997, 5.183226562458676e-05, (
                0.0, 2.8759224424393168e-06, 3.153117269752268e-05, 2.3015925613986854e-05,
                0.0)),
            "mort_rate_mth": (14.707851256678659, 1.0, (
                4.195301228360204e-05, 5.320556681687183e-05, 0.00030580966691362566,
                0.005189527299679364, 1.0)),
            "ci_rate_mth": (2.9582664470268134, 0.014285577108854808, (
                3.5054592992513956e-06, 0.00017826759919892243, 0.0021702051194080196,
                0.0061704727854836605, 0.0)),
            "lapse_rate_mth": (1.2228493729881564, 0.008741610954696721, (
                0.008741610954696721, 0.00021633587090275075, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    6: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (203.84719735965376, 1.0, (
                1.0, 0.5705480036328864, 0.30544558352999307, 0.03967994505847194,
                2.134329651729021e-05)),
            "premiums": (130969456.19149502, 1543910.8333333333, (
                1543910.8333333333, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (50703057.62088553, 153130.0249855532, (
                76273.07436859825, 137025.82473669367, 95297.02830891452, 35638.13460599895,
                0.0)),
            "claims_death": (30736523.789338417, 93782.45386340047, (
                25593.983447686973, 47333.9269551665, 86084.50409424887, 50738.169285574666,
                4268.659303458042)),
            "claims_death_ci": (47422405.56724103, 232051.1699825512, (
                0.0, 26782.694837765684, 161843.42286216424, 135827.87832455465, 0.0)),
            "claims_lapse": (39845305.62002076, 168094.32430320437, (
                0.0, 149949.56110300004, 69446.3292571364, 9360.89670113695, 0.0)),
            "claims_lapse_ci": (7092237.679298188, 25816.866791863136, (
                0.0, 19002.87434674819, 24201.004845814605, 3603.1076375153884, 0.0)),
            "claim_expenses": (222104.4725115484, 663.4622252287845, (
                181.4029896126522, 382.63752815963534, 588.5377789086709, 355.4773247456405,
                6.4029889551870625)),
            "expenses": (1661417.5344070266, 505000.0, (
                505000.0, 3214.538856926812, 1958.5659452778607, 289.5698027072445,
                0.17550932317692597)),
            "commissions": (18220733.895586014, 14821544.0, (
                14821544.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-64934329.987793475, 13884681.627472565, (
                -13884681.627472565, -383692.05836446054, -439419.3930924651,
                -235813.2336822335, -4275.237801736405)),
        },
        "result_pols": {
            "pols_if": (203.84719735965376, 1.0, (
                1.0, 0.5705480036328864, 0.30544558352999307, 0.03967994505847194,
                2.134329651729021e-05)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (162.49724468370894, 1.0, (
                1.0, 0.4546543503903558, 0.17938479360440102, 0.022165428271896583,
                2.134329651729021e-05)),
            "pols_if_ci": (41.34995267594477, 0.1415841494352715, (
                0.0, 0.1158936532425306, 0.12606078992559208, 0.017514516786575354, 0.0)),
            "pols_if_pay": (84.82967627653046, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.31746815903013664, 0.0009570626561597075, (
                0.00047670671480373907, 0.0008564114046043355, 0.0005956064269307158,
                0.00022273834128749343, 0.0)),
            "pols_death": (0.15364974701412243, 0.00046891226931700233, (
                0.00012796991723843486, 0.0002366696347758325, 0.00043042252047124436,
                0.0002536908464278733, 2.134329651729021e-05)),
            "pols_death_ci": (0.26923033566090226, 0.0012603666386201274, (
                0.0, 0.0001823773878186164, 0.0009357636489602763, 0.000708495228103435,
                0.0)),
            "pols_lapse": (0.5288820939557414, 0.007823686679636309, (
                0.007823686679636309, 0.0010721393009693982, 0.00042160884136944674,
                5.1268990295654634e-05, 0.0)),
            "pols_lapse_ci": (0.04823782336923437, 0.00016562386122220244, (
                0.0, 0.00013587054385932643, 0.00014692436190890176, 1.9733973827479477e-05,
                0.0)),
            "mort_rate_mth": (7.994523511794997, 1.0, (
                0.00012803095045221813, 0.0005215308718783396, 0.0024074303780127204,
                0.01156151990618004, 1.0)),
            "ci_rate_mth": (1.6913299512568751, 0.011240745739034774, (
                0.00047670671480373907, 0.001883653821565856, 0.003320272666167079,
                0.010048907630172077, 0.0)),
            "lapse_rate_mth": (1.616308496030335, 0.007828420342483211, (
                0.007828420342483211, 0.002363824632785727, 0.002363824632785727,
                0.002363824632785727, 0.002363824632785727)),
        },
    },
    7: {"rows": 792, "months": (0, 197, 395, 593, 791),
        "result_cf": {
            "pols_if": (285.3069012219161, 1.0, (
                1.0, 0.6106357587833932, 0.4136444847025637, 0.026505361040176343,
                1.0865369905080406e-08)),
            "premiums": (78919481.36004525, 528406.6666666666, (
                528406.6666666666, 265570.40765489714, 0.0, 0.0, 0.0)),
            "claims_ci": (52920416.90543988, 153172.89877574134, (
                27270.31781937938, 120592.67262506124, 107528.46920646394,
                17028.714456345882, 0.0)),
            "claims_death": (17580631.511070117, 49880.89247052587, (
                10575.82306473306, 18609.517290078544, 42538.29577526743, 20044.56980516187,
                0.5482684182707038)),
            "claims_death_ci": (41637896.33965745, 201543.8448611649, (
                0.0, 6488.64766490491, 120730.41526913615, 55374.40205981194, 0.0)),
            "claims_lapse": (6554071.143060375, 27116.981291310316, (
                0.0, 2459.1923640095774, 12437.08616648105, 856.4557393905939, 0.0)),
            "claims_lapse_ci": (1982140.692434317, 7087.404410672348, (
                0.0, 2495.117345389046, 6917.96667694034, 322.5932935246964, 0.0)),
            "claim_expenses": (301625.95673178416, 895.7385812071982, (
                89.32744067791458, 368.5414101947296, 728.8771087842654, 279.2080228764912,
                0.003259610971524122)),
            "expenses": (2215353.5704110386, 505000.0, (
                505000.0, 3580.0922528809288, 2843.6831423379454, 215.7998030501737,
                0.00010372986589189324)),
            "commissions": (7259344.586652644, 5072704.0, (
                5072704.0, 7967.112229646914, 0.0, 0.0, 0.0)),
            "net_cf": (-51531999.34541235, 5087232.801658124, (
                -5087232.801658124, 103009.51447273127, -293724.7933454111,
                -94121.74318016166, -0.5516317591081199)),
        },
        "result_pols": {
            "pols_if": (285.3069012219161, 1.0, (
                1.0, 0.6106357587833932, 0.4136444847025637, 0.026505361040176343,
                1.0865369905080406e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (217.1638897714978, 1.0, (
                1.0, 0.5050688835485759, 0.19571419579843014, 0.014921540829278712,
                1.0865369905080406e-08)),
            "pols_if_ci": (68.14301145041831, 0.2237942125573895, (
                0.0, 0.10556687523481723, 0.21793028890413357, 0.01158382021089763, 0.0)),
            "pols_if_pay": (149.35368218930859, 1.0, (
                1.0, 0.5025871632736727, 0.0, 0.0, 0.0)),
            "pols_ci": (0.44100675980777815, 0.0012764408231311778, (
                0.00022725264849482815, 0.001004938938542177, 0.0008960705767205328,
                0.00014190595380288236, 0.0)),
            "pols_death": (0.14602270318828534, 0.00042668783481036095, (
                7.05054870982204e-05, 0.00013712091911071195, 0.0003466381621796203,
                0.0002047727223321281, 1.0865369905080406e-08)),
            "pols_death_ci": (0.41839039277655043, 0.0019870351694618576, (
                0.0, 8.641150966287637e-05, 0.0011868816237140646, 0.0005840147334532936,
                0.0)),
            "pols_lapse": (0.4129705370039362, 0.008739008068916771, (
                0.008739008068916771, 8.697369453029e-05, 0.00013012547674159144,
                9.752385374315786e-06, 0.0)),
            "pols_lapse_ci": (0.02261636703122763, 7.441503684471928e-05, (
                0.0, 3.522478007225414e-05, 7.23805962159711e-05, 3.6733411581328944e-06,
                0.0)),
            "mort_rate_mth": (14.690470876134892, 1.0, (
                7.052151329889345e-05, 0.0002720308019983353, 0.0017792911300482661,
                0.013855059618009369, 1.0)),
            "ci_rate_mth": (2.9210844646375813, 0.014285577108854808, (
                0.00022725264849482815, 0.001989706694028648, 0.004578464904218871,
                0.009510140770746522, 0.0)),
            "lapse_rate_mth": (0.8428418870166023, 0.008741610954696721, (
                0.008741610954696721, 0.0001725919130346476, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    8: {"rows": 732, "months": (0, 182, 365, 548, 731),
        "result_cf": {
            "pols_if": (219.67697618328066, 1.0, (
                1.0, 0.5359957760301285, 0.25009632222515726, 0.008374138531690903,
                3.904809875731092e-09)),
            "premiums": (52129572.98523079, 383365.8333333333, (
                383365.8333333333, 155102.7001717352, 0.0, 0.0, 0.0)),
            "claims_ci": (17828546.387284145, 57303.97081114005, (
                17689.603443216507, 56666.46588532077, 26045.232369776986,
                2547.673307730294, 0.0)),
            "claims_death": (10215966.096400272, 27573.63219839374, (
                9679.812897253501, 17610.990735568856, 26237.936691914398,
                7761.575289250417, 0.39048098757310923)),
            "claims_death_ci": (25628592.32097657, 123869.83444192301, (
                0.0, 9415.989118772732, 99396.4641783128, 19778.1790100053, 0.0)),
            "claims_lapse": (10371281.373421451, 49525.81434533343, (
                0.0, 25299.213262440608, 20160.7352779984, 1075.84950248258, 0.0)),
            "claims_lapse_ci": (4177835.419098663, 16110.608179213743, (
                0.0, 8028.2801981387065, 14076.984926292333, 350.871652573054, 0.0)),
            "claim_expenses": (226243.70882206623, 609.7874269188645, (
                135.17705935105954, 443.7468699771446, 578.4877945313717, 98.86603510179376,
                0.0011714429627193276)),
            "expenses": (1767702.4773518844, 505000.0, (
                505000.0, 3111.3722809021506, 1685.460283199636, 65.51970986594024,
                3.5469276048805676e-05)),
            "commissions": (5112426.302567436, 3680312.0, (
                3680312.0, 4653.081005152056, 0.0, 0.0, 0.0)),
            "net_cf": (-23199021.100691695, 3829450.760066488, (
                -3829450.760066488, 29873.560815462177, -188181.30152202593,
                -31678.53450700938, -0.39168789981187735)),
        },
        "result_pols": {
            "pols_if": (219.67697618328066, 1.0, (
                1.0, 0.5359957760301285, 0.25009632222515726, 0.008374138531690903,
                3.904809875731092e-09)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (167.29365980639824, 1.0, (
                1.0, 0.4064267553762666, 0.10394492414030175, 0.004984821612957173,
                3.904809875731092e-09)),
            "pols_if_ci": (52.38331637688245, 0.177809342689254, (
                0.0, 0.12956902065386192, 0.1461513980848555, 0.00338931691873373, 0.0)),
            "pols_if_pay": (135.9786617705824, 1.0, (
                1.0, 0.40458143810868696, 0.0, 0.0, 0.0)),
            "pols_ci": (0.35657692298390564, 0.001146079416222801, (
                0.0003537920688643301, 0.0011333293177064154, 0.0005209046473955397,
                5.0953466154605874e-05, 0.0)),
            "pols_death": (0.10215452884189855, 0.0002757363219839374, (
                9.679812897253501e-05, 0.00017610990735568855, 0.00026237936691914397,
                7.761575289250417e-05, 3.904809875731092e-09)),
            "pols_death_ci": (0.29541424424774987, 0.0013645915859152257, (
                0.0, 0.00016971700819504488, 0.001145008634123222, 0.00020098423129220246,
                0.0)),
            "pols_lapse": (0.5412685481741959, 0.007824892933012341, (
                0.007824892933012341, 0.0009576262910862603, 0.0002438560260883847,
                1.1479329031749264e-05, 0.0)),
            "pols_lapse_ci": (0.061162678736155746, 0.0002080633146470787, (
                0.0, 0.0001519433057105897, 0.00017026946468455157, 3.7438053728754853e-06,
                0.0)),
            "mort_rate_mth": (14.685688724467918, 1.0, (
                9.683238750324286e-05, 0.00043452446063174666, 0.002536928734791055,
                0.015731217491655847, 1.0)),
            "ci_rate_mth": (2.8923468565358834, 0.014285577108854808, (
                0.0003537920688643301, 0.0027885204473243608, 0.005011352422485182,
                0.01022172308476621, 0.0)),
            "lapse_rate_mth": (1.8999674519646224, 0.007828420342483211, (
                0.007828420342483211, 0.002363824632785727, 0.002363824632785727,
                0.002363824632785727, 0.002363824632785727)),
        },
    },
    9: {"rows": 972, "months": (0, 242, 485, 728, 971),
        "result_cf": {
            "pols_if": (427.42354887698144, 1.0, (
                1.0, 0.6177565396318895, 0.5103283854011368, 0.274188169837116,
                0.00013261550969784945)),
            "premiums": (33202408.791987143, 205341.66666666666, (
                205341.66666666666, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (23881054.458299674, 44653.4165361022, (
                1322.252412902628, 17066.20440058175, 42234.10672152203, 40954.88704494216,
                0.0)),
            "claims_death": (19118990.202273864, 59690.69990080949, (
                2050.8224179566573, 2569.488045049956, 14104.889714929011,
                53571.75408899522, 13096.644702384065)),
            "claims_death_ci": (26464868.245403837, 132845.35506402352, (
                0.0, 127.2917353585092, 5600.908103655579, 92801.96661943181,
                33.014414196046445)),
            "claims_lapse": (9943408.650339141, 19544.477494461393, (
                0.0, 18915.82060579679, 18149.216531141057, 8384.18119561585, 0.0)),
            "claims_lapse_ci": (1519456.2434292347, 4053.216989545321, (
                0.0, 443.181550306668, 2418.687600069124, 3703.169639414652, 0.0)),
            "claim_expenses": (229921.0572597896, 712.1372339196723, (
                11.110913802254828, 72.43067884824431, 223.34245599376888,
                605.9433192519765, 39.78465290935484)),
            "expenses": (3374381.7725908197, 505000.0, (
                505000.0, 3768.901883857766, 3799.047126221926, 2490.583714642095,
                1.4698540919159782)),
            "commissions": (2896922.1930342442, 1971280.0, (
                1971280.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-54226594.030643456, 2274322.519077995, (
                -2274322.519077995, -42963.318899799684, -86530.1982535325,
                -202512.48562229375, -13170.913623581382)),
        },
        "result_pols": {
            "pols_if": (427.42354887698144, 1.0, (
                1.0, 0.6177565396318895, 0.5103283854011368, 0.274188169837116,
                0.00013261550969784945)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (365.23374530342096, 1.0, (
                1.0, 0.5900649229225816, 0.40285826360306665, 0.1454340790038087,
                0.00013096644702384065)),
            "pols_if_ci": (62.18980357356046, 0.14945891009294623, (
                0.0, 0.02769161670930784, 0.10747012179807014, 0.1287540908333073,
                1.649062674008794e-06)),
            "pols_if_pay": (161.69348058270594, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.2985324958445001, 0.0005581677067012775, (
                1.652815516128285e-05, 0.00021332755500727188, 0.0005279263340190254,
                0.000511936088061777, 0.0)),
            "pols_death": (0.19001378000288816, 0.0005969069990080949, (
                2.0508224179566574e-05, 2.569488045049956e-05, 0.00014104889714929012,
                0.0005357175408899522, 0.00013096644702384065)),
            "pols_death_ci": (0.27785724835191045, 0.0013335027339051043, (
                0.0, 2.4131607030429457e-06, 7.549962214424735e-05, 0.0009721574352215258,
                1.649062674008794e-06)),
            "pols_lapse": (0.5114537241526108, 0.008741287197077353, (
                0.008741287197077353, 0.00039466647607796086, 0.00026911437599967696,
                9.661237604032998e-05, 0.0)),
            "pols_lapse_ci": (0.02067524749258949, 4.974875904458854e-05, (
                0.0, 9.246699065685736e-06, 3.586400565081779e-05, 4.267226690321807e-05,
                0.0)),
            "mort_rate_mth": (7.173479441883035, 1.0, (
                2.0508563148280423e-05, 4.356160202378945e-05, 0.0003505798198234489,
                0.0036965885965500878, 1.0)),
            "ci_rate_mth": (1.3743671010907859, 0.00843055930427608, (
                1.652815516128285e-05, 0.000361532344526877, 0.0013104517933860416,
                0.0035200559013982557, 0.0)),
            "lapse_rate_mth": (0.9632841491067592, 0.008741610954696721, (
                0.008741610954696721, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    10: {"rows": 839, "months": (0, 209, 419, 628, 838),
        "result_cf": {
            "pols_if": (303.41186261184185, 0.8933667978133064, (
                0.8933667978133064, 0.6100806479110145, 0.43294750035995394,
                0.03553526843228525, 1.0220119934657986e-08)),
            "premiums": (43779698.17163517, 273137.18818002584, (
                273137.18818002584, 160913.87465703592, 0.0, 0.0, 0.0)),
            "claims_ci": (33976942.6292984, 96051.05700667937, (
                18269.195429395368, 61674.23779460002, 76601.87124559676,
                13126.111193540135, 0.0)),
            "claims_death": (13933957.171543395, 40134.85858757938, (
                5235.311187885978, 10350.877805484206, 33938.08044312006,
                22356.402702679203, 1.0220119934657985)),
            "claims_death_ci": (36093517.840944275, 175566.74549858304, (
                9.292678894851024, 3115.119266002241, 88622.05859878147, 71860.70859553955,
                0.0)),
            "claims_lapse": (6186437.79922257, 22667.506484184076, (
                0.0, 1701.5985644882646, 11528.09237528292, 1121.7607523100978, 0.0)),
            "claims_lapse_ci": (1713420.657595521, 5808.845311786763, (
                0.0, 1675.9604966500094, 5808.359260052044, 506.0032922187676, 0.0)),
            "claim_expenses": (290562.5426905515, 855.0188419940148, (
                84.35442384451872, 276.96520828650876, 703.9908365474824,
                337.64495170468456, 0.0030660359803973956)),
            "expenses": (1859769.3327385169, 4466.833989066532, (
                4466.833989066532, 3612.606074079431, 3036.2110011225705, 298.0856308502843,
                0.00010153149656177763)),
            "commissions": (1313390.9451490554, 8194.115645400774, (
                8194.115645400774, 4827.416239711078, 0.0, 0.0, 0.0)),
            "net_cf": (-51588300.747547105, 269066.1476922814, (
                236878.0848255378, 73679.09320773417, -220238.66376050332,
                -109606.71711884272, -1.0251795609427576)),
        },
        "result_pols": {
            "pols_if": (303.41186261184185, 0.8933667978133064, (
                0.8933667978133064, 0.6100806479110145, 0.43294750035995394,
                0.03553526843228525, 1.0220119934657986e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (234.62742312938138, 0.8907412972394735, (
                0.8907412972394735, 0.5275137388691601, 0.21557457675711275,
                0.01846168976462495, 1.0220119934657986e-08)),
            "pols_if_ci": (68.78443948246044, 0.2178167855295592, (
                0.002625500573832905, 0.08256690904185436, 0.2173729236028412,
                0.0170735786676603, 0.0)),
            "pols_if_pay": (142.72575527037614, 0.8904518099368386, (
                0.8904518099368386, 0.5245937101683378, 0.0, 0.0, 0.0)),
            "pols_ci": (0.42471178286623, 0.0012006382125834922, (
                0.0002283649428674421, 0.0007709279724325002, 0.0009575233905699595,
                0.00016407638991925168, 0.0)),
            "pols_death": (0.13932794997385875, 0.0004013485858757938, (
                5.2353111878859785e-05, 0.00010350877805484206, 0.0003393808044312006,
                0.00022356402702679203, 1.0220119934657986e-08)),
            "pols_death_ci": (0.40450207612841604, 0.0019092662085767903, (
                4.633580687604629e-07, 4.8780610467686876e-05, 0.0010497319268237815,
                0.0007378427554029047, 0.0)),
            "pols_lapse": (0.32670156439938314, 0.006043910997032709, (
                0.006043910997032709, 5.5956295821611325e-05, 0.0001433782644377481,
                1.2093774380908727e-05, 0.0)),
            "pols_lapse_ci": (0.0228352073116469, 7.243709700229945e-05, (
                8.766207062542854e-07, 2.7556599803575275e-05, 7.22402668912294e-05,
                5.455253840436684e-06, 0.0)),
            "mort_rate_mth": (14.693422647078531, 1.0, (
                5.87898389570185e-05, 0.000196507243978572, 0.0015813319543231952,
                0.012218206956752242, 1.0)),
            "ci_rate_mth": (2.935661602908561, 0.014285577108854808, (
                0.0002563762829624894, 0.0014614367657705962, 0.004441726872314811,
                0.008887398283208281, 0.0)),
            "lapse_rate_mth": (0.7713025775350921, 0.0067873987218685095, (
                0.0067873987218685095, 0.00010625165193045571, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    11: {"rows": 814, "months": (0, 203, 406, 609, 813),
        "result_cf": {
            "pols_if": (306.40340295482724, 0.6609078401160919, (
                0.6609078401160919, 0.589402004946645, 0.46353475501555497,
                0.13427125850696786, 3.672423050603949e-05)),
            "premiums": (9251637.876623694, 70225.55727902586, (
                70225.55727902586, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (13502934.959743699, 27719.50542038478, (
                7922.2079068067305, 20164.863250749626, 27255.777282253588,
                17170.926291917553, 0.0)),
            "claims_death": (8252667.64041556, 26203.093980552123, (
                1091.3628359799905, 3288.9652180712865, 14058.356337276246,
                22033.72857110676, 1836.2115253019745)),
            "claims_death_ci": (14619707.782109847, 70331.87278833143, (
                18.42096929828788, 875.8646832338475, 18044.449650682407, 60343.03052657719,
                0.0)),
            "claims_lapse": (3545847.4561408805, 9991.124694558512, (
                0.0, 9923.405819064019, 7436.056160192825, 2090.5040431089233, 0.0)),
            "claims_lapse_ci": (751517.757887275, 2141.130122765343, (
                49.17025596366811, 723.9489257452818, 2013.2593695483952, 927.795578242586,
                0.0)),
            "claim_expenses": (250359.52552200953, 775.862401993982, (
                66.43530232625476, 179.63855338816435, 427.7518630685074, 646.8832193527974,
                11.017269151811847)),
            "expenses": (1918590.959117225, 3489.8868237860456, (
                3304.5392005804597, 3455.601021378241, 3218.5305924483573,
                1104.1339224979274, 0.3576471366718481)),
            "commissions": (277549.13629871083, 2106.766718370776, (
                2106.766718370776, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-33867537.34061151, 124368.34263885446, (
                55666.654089699696, -38612.287471630465, -72454.18125547032,
                -104317.00215280375, -1847.5864415904582)),
        },
        "result_pols": {
            "pols_if": (306.40340295482724, 0.6609078401160919, (
                0.6609078401160919, 0.589402004946645, 0.46353475501555497,
                0.13427125850696786, 3.672423050603949e-05)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (242.9928724540648, 0.6454570297135322, (
                0.6454570297135322, 0.5142807055173143, 0.30054998894472124,
                0.07079923175597128, 3.672423050603949e-05)),
            "pols_if_ci": (63.4105305007624, 0.16575228944596251, (
                0.015450810402559667, 0.07512129942933063, 0.1629847660708337,
                0.06347202675099657, 0.0)),
            "pols_if_pay": (84.82553065364023, 0.6438773589152738, (
                0.6438773589152738, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.33757337399359244, 0.0006929876355096195, (
                0.00019805519767016825, 0.0005041215812687407, 0.0006813944320563397,
                0.0004292731572979388, 0.0)),
            "pols_death": (0.16499903055033943, 0.0005240618796110425, (
                2.1827256719599808e-05, 6.577930436142573e-05, 0.0002811671267455249,
                0.0004406745714221352, 3.672423050603949e-05)),
            "pols_death_ci": (0.33195934719609976, 0.0015223415561483095, (
                1.5685533644144491e-06, 2.889429233038144e-05, 0.0004632779847598269,
                0.0012863296691225838, 0.0)),
            "pols_lapse": (0.14288462516959863, 0.0007785977273993949, (
                0.0007785977273993949, 0.00034373606316663694, 0.0002004610413785041,
                4.679133974770672e-05, 0.0)),
            "pols_lapse_ci": (0.02106483720005238, 5.515272012755089e-05, (
                5.159212684530425e-06, 2.5076809132539394e-05, 5.427340260623269e-05,
                2.0766665465715574e-05, 0.0)),
            "mort_rate_mth": (8.007164603963032, 1.0, (
                3.382712613331229e-05, 0.00012803095045221813, 0.000937634456860903,
                0.006262254237427434, 1.0)),
            "ci_rate_mth": (1.8043549262427092, 0.011240745739034774, (
                0.00030684489989685204, 0.000980245954904424, 0.0022671584000013567,
                0.006063245979526233, 0.0)),
            "lapse_rate_mth": (0.5106696388606995, 0.0012066845976037577, (
                0.0012066845976037577, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    12: {"rows": 641, "months": (0, 160, 320, 480, 640),
        "result_cf": {
            "pols_if": (169.223511082526, 0.6126574858887089, (
                0.6126574858887089, 0.509808552834701, 0.23833693510911758,
                0.006545592332717174, 1.0220119934657986e-08)),
            "premiums": (4640013.970291419, 164002.47989023227, (
                164002.47989023227, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (27825533.2964533, 96051.05700667937, (
                56544.012977267084, 88638.21457660185, 43806.22272175888, 4556.898549471061,
                0.0)),
            "claims_death": (12722013.077772986, 40134.85858757938, (
                9543.644205264221, 23926.61020546749, 38891.08740904919, 9578.997012086807,
                1.0220119934657985)),
            "claims_death_ci": (35992019.213084735, 175566.74549858304, (
                2415.9016888896494, 38324.09975346972, 166748.95426689077,
                15139.910441002548, 0.0)),
            "claims_lapse": (4657834.749847995, 22667.506484184076, (
                2081.3250976614127, 15639.502825273325, 5503.938989735888,
                291.63097815959014, 0.0)),
            "claims_lapse_ci": (1632802.4862936628, 5808.845311786763, (
                1436.9671302071195, 5145.600410516053, 4074.659877896769, 51.67776744560995,
                0.0)),
            "claim_expenses": (263180.01241670735, 855.0188419940148, (
                252.72223837701512, 547.5990576303351, 830.3680377618638, 91.53292237185515,
                0.0030660359803973956)),
            "expenses": (965143.7797552987, 3100.02069978798, (
                3063.2874294435446, 2901.048441442964, 1543.5371014503073,
                48.727475195178634, 8.658821905151139e-05)),
            "commissions": (139200.4191087426, 4920.0743967069675, (
                4920.0743967069675, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-79557713.06444201, 268791.79945027246, (
                83744.54472641526, -175122.67527040173, -261398.76840454366,
                -29759.37514573265, -1.0251646176652474)),
        },
        "result_pols": {
            "pols_if": (169.223511082526, 0.6126574858887089, (
                0.6126574858887089, 0.509808552834701, 0.23833693510911758,
                0.006545592332717174, 1.0220119934657986e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (106.69579711041939, 0.5374910647590627, (
                0.5374910647590627, 0.30750148361434626, 0.09579531371469387,
                0.0047580737112387, 1.0220119934657986e-08)),
            "pols_if_ci": (62.52771397210661, 0.2178167855295592, (
                0.07516642112964625, 0.20230706922035466, 0.14254162139442372,
                0.0017875186214784747, 0.0)),
            "pols_if_pay": (15.12686304457006, 0.5346628411365726, (
                0.5346628411365726, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.3478191662056663, 0.0012006382125834922, (
                0.0007068001622158386, 0.0011079776822075231, 0.000547577784021986,
                5.696123186838827e-05, 0.0)),
            "pols_death": (0.1272085090361546, 0.0004013485858757938, (
                9.543644205264221e-05, 0.0002392661020546749, 0.00038891087409049195,
                9.578997012086808e-05, 1.0220119934657986e-08)),
            "pols_death_ci": (0.4022390328138704, 0.0019092662085767903, (
                4.017085698823634e-05, 0.0004780864078389191, 0.0018314048010937343,
                0.0001523585392502608, 0.0)),
            "pols_lapse": (0.062463389517240855, 0.0003405688984958376, (
                7.267600655285005e-05, 0.00020485505107570957, 6.347228593905064e-05,
                3.0815303370484455e-06, 0.0)),
            "pols_lapse_ci": (0.02074655452144222, 7.243709700229945e-05, (
                2.5088111580575333e-05, 6.739998366239856e-05, 4.698961550201548e-05,
                5.460551863850232e-07, 0.0)),
            "mort_rate_mth": (14.673888377817804, 1.0, (
                0.00017779292044695083, 0.0007809111401586577, 0.004083150851728057,
                0.020376021748302997, 1.0)),
            "ci_rate_mth": (2.809635632152121, 0.014285577108854808, (
                0.0013149989061356226, 0.0036031620699336075, 0.005716122874787288,
                0.011971490003159113, 0.0)),
            "lapse_rate_mth": (0.41245624724746466, 0.0006691236782786492, (
                0.00013541553827889352, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    13: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (151.55239315809513, 0.6057192382956312, (
                0.6057192382956312, 0.4866184950718777, 0.20636205814670333,
                0.004928484952552572, 1.0220119934657986e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (25997361.865286168, 96051.05700667937, (
                73741.60735135252, 85529.66603628431, 39105.32279493506, 3901.938758584374,
                0.0)),
            "claims_death": (12415370.626099728, 40134.85858757938, (
                12319.65034269708, 27014.23513054489, 37699.5882788949, 8581.504313382153,
                1.0220119934657985)),
            "claims_death_ci": (35893976.55670787, 175566.74549858304, (
                4868.12028627141, 51855.815788845364, 166127.09590092706,
                12511.749266137756, 0.0)),
            "claims_lapse": (4608886.992948825, 22667.506484184076, (
                22667.506484184076, 14216.200498835718, 4777.197453416808,
                228.58701774180335, 0.0)),
            "claims_lapse_ci": (1581904.730027033, 5808.845311786764, (
                2125.47528536849, 5488.7801376977595, 3571.8643074215006, 33.69145494530018,
                0.0)),
            "claim_expenses": (254954.10160154407, 855.0188419940148, (
                334.38748622148603, 592.33243478085, 801.816327145956, 78.08839180721318,
                0.0030660359803973956)),
            "expenses": (855345.7187158224, 3028.596191478156, (
                3028.596191478156, 2741.669501860712, 1323.2265296246958, 35.96629010582683,
                8.404167233799774e-05)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-81607800.59138699, 268760.47608342004, (
                -119085.34342757321, -187438.69952884957, -253406.11159236595,
                -25371.525492704426, -1.0251620711185339)),
        },
        "result_pols": {
            "pols_if": (151.55239315809513, 0.6057192382956312, (
                0.6057192382956312, 0.4866184950718777, 0.20636205814670333,
                0.004928484952552572, 1.0220119934657986e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (91.4836413339521, 0.510022468889015, (
                0.510022468889015, 0.27459205218493593, 0.08240226674695952,
                0.003738468531562385, 1.0220119934657986e-08)),
            "pols_if_ci": (60.06875182414304, 0.21781678552955921, (
                0.09569676940661619, 0.21202644288694175, 0.1239597913997438,
                0.001190016420990187, 0.0)),
            "pols_if_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.3249670233160771, 0.0012006382125834922, (
                0.0009217700918919064, 0.0010691208254535538, 0.0004888165349366883,
                4.877423448230468e-05, 0.0)),
            "pols_death": (0.12414208451942203, 0.0004013485858757938, (
                0.0001231965034269708, 0.0002701423513054489, 0.000376995882788949,
                8.581504313382152e-05, 1.0220119934657986e-08)),
            "pols_death_ci": (0.400737897502981, 0.0019092662085767903, (
                6.965835875274309e-05, 0.0006351782725104973, 0.0018069086727608827,
                0.00012570536174125107, 0.0)),
            "pols_lapse": (0.06091336105351536, 0.0003405688984958376, (
                0.0003405688984958376, 0.00018283991128105096, 5.4557972234576076e-05,
                2.4114409424726346e-06, 0.0)),
            "pols_lapse_ci": (0.019925895219712334, 7.243709700229946e-05, (
                3.1934292253236724e-05, 7.059326952374113e-05, 4.079246788733748e-05,
                3.554224324250026e-07, 0.0)),
            "mort_rate_mth": (14.668027858043567, 1.0, (
                0.0002419884783463333, 0.0009876405973084923, 0.004602368497641618,
                0.023258036093053325, 1.0)),
            "ci_rate_mth": (2.766025116254939, 0.014285577108854808, (
                0.0018073127129081268, 0.003893487873907975, 0.005932076315785628,
                0.013046581526773182, 0.0)),
            "lapse_rate_mth": (0.4095036911065333, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    14: {"rows": 647, "months": (0, 161, 323, 484, 646),
        "result_cf": {
            "pols_if": (179.81384145781283, 0.6296720769834947, (
                0.6296720769834947, 0.5377834434401143, 0.25752168140382176,
                0.0075230069102414365, 1.0865369905080406e-08)),
            "premiums": (25465819.18305953, 297005.61979049764, (
                297005.61979049764, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (44698970.926214255, 153172.89877574134, (
                89017.9461587562, 144973.60507973545, 72092.0276454596, 7767.348016716345,
                0.0)),
            "claims_death": (16018877.358755508, 49880.89247052587, (
                13817.561273638044, 33812.16195965251, 49224.80856912324, 9946.784218380364,
                0.5482684182707038)),
            "claims_death_ci": (41563915.49399756, 201543.8448611647, (
                1812.8018735340738, 47516.3505777138, 199087.7719279457, 16296.548873482561,
                0.0)),
            "claims_lapse": (4472685.724996616, 27116.981291310316, (
                4705.014120035669, 20907.051005565358, 6627.498762274523, 291.5385131048678,
                0.0)),
            "claims_lapse_ci": (1926505.9602157543, 7087.4044106723495, (
                1065.640155440299, 6314.277506061208, 4782.016807765428, 53.82124648124456,
                0.0)),
            "claim_expenses": (277474.0023952397, 895.7385812071982, (
                263.1041513979902, 584.2573380287586, 895.7385812071982, 106.18494708533825,
                0.003259610971524122)),
            "expenses": (1028586.1738182053, 3212.8408956647345, (
                3148.3603849174733, 3060.2386165373505, 1667.782920396623,
                56.00366078096027, 9.205498912261893e-05)),
            "commissions": (763974.5754917858, 8910.168593714929, (
                8910.168593714929, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-85285171.03282541, 336873.5386494066, (
                174265.02307906296, -257167.94208329445, -334377.64521417225,
                -34518.22947603169, -0.5516200842313506)),
        },
        "result_pols": {
            "pols_if": (179.81384145781283, 0.6296720769834947, (
                0.6296720769834947, 0.5377834434401143, 0.25752168140382176,
                0.0075230069102414365, 1.0865369905080406e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (115.83797539949039, 0.5641192662050227, (
                0.5641192662050227, 0.33529254366477135, 0.10510041687441031,
                0.005406837421425575, 1.0865369905080406e-08)),
            "pols_if_ci": (63.97586605832243, 0.22379421255738952, (
                0.06555281077847201, 0.20249089977534296, 0.15242126452941146,
                0.002116169488815861, 0.0)),
            "pols_if_pay": (48.19359934215982, 0.5620777301393454, (
                0.5620777301393454, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.37249142438511884, 0.0012764408231311778, (
                0.000741816217989635, 0.001208113375664462, 0.0006007668970454967,
                6.472790013930288e-05, 0.0)),
            "pols_death": (0.13560297199884874, 0.00042668783481036095, (
                0.0001001645221471506, 0.00026089025336632207, 0.00042668783481036095,
                0.0001088509397875456, 1.0865369905080406e-08)),
            "pols_death_ci": (0.41681894493349814, 0.0019870351694618576, (
                3.503309785651504e-05, 0.0004785208310650777, 0.001958340538834803,
                0.00018037098369094568, 0.0)),
            "pols_lapse": (0.056024869821054986, 0.00029939104243819763, (
                0.0002567269598483257, 0.00022336923500471462, 6.963768323818064e-05,
                3.501697231435734e-06, 0.0)),
            "pols_lapse_ci": (0.02122529023009269, 7.441503684471929e-05, (
                2.187940048913683e-05, 6.746122806898608e-05, 5.024649323126208e-05,
                6.464521883872073e-07, 0.0)),
            "mort_rate_mth": (14.674955135340484, 1.0, (
                0.00017779292044695083, 0.0007809111401586577, 0.004083150851728057,
                0.020376021748302997, 1.0)),
            "ci_rate_mth": (2.817525625588935, 0.014285577108854808, (
                0.0013149989061356226, 0.0036031620699336075, 0.005716122874787288,
                0.011971490003159113, 0.0)),
            "lapse_rate_mth": (0.3906359511761658, 0.0006691236782786492, (
                0.0004557736774996046, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    15: {"rows": 367, "months": (0, 91, 183, 274, 366),
        "result_cf": {
            "pols_if": (29.6574330681567, 0.3544325521820887, (
                0.3544325521820887, 0.1457805129097491, 0.016330691075024273,
                0.00037906257700782894, 1.0865369905080406e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (9397815.30447043, 93454.27677204147, (
                93454.27677204147, 48424.192404805224, 12471.16834264621, 0.0, 0.0)),
            "claims_death": (7430505.924501813, 49880.89247052587, (
                47035.987474920454, 43071.48786633443, 15081.714769341133,
                1405.542958292108, 0.5482684182707038)),
            "claims_death_ci": (27131759.603550363, 201543.8448611647, (
                158949.7842136076, 184861.88993447795, 34051.00017753434, 0.0, 0.0)),
            "claims_lapse": (789365.5099078477, 9871.33987591589, (
                9871.33987591589, 3703.294566955704, 570.7904235161458, 17.171242261467093,
                0.0)),
            "claims_lapse_ci": (525727.8648832848, 6307.640782676815, (
                6307.640782676815, 2624.192303159678, 166.75185010179294, 0.0, 0.0)),
            "claim_expenses": (125632.75047278503, 895.7385812071983, (
                819.0980201161909, 792.1893946800096, 188.31732898863143, 5.385066275072168,
                0.003259610971524122)),
            "expenses": (155107.95188669712, 1772.1627609104435, (
                1772.1627609104435, 781.482207694172, 94.79712678920546, 2.3591260071984976,
                7.322438520626713e-05)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-45555914.90967322, 336498.75847519684, (
                -318210.2899001889, -284258.72867810715, -62624.54001891746,
                -1430.4583928358459, -0.5516012536274343)),
        },
        "result_pols": {
            "pols_if": (29.6574330681567, 0.3544325521820887, (
                0.3544325521820887, 0.1457805129097491, 0.016330691075024273,
                0.00037906257700782894, 1.0865369905080406e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (12.700680403181345, 0.1554042849336875, (
                0.1554042849336875, 0.059949718727675495, 0.010167209774081067,
                0.00037906257700782894, 1.0865369905080406e-08)),
            "pols_if_ci": (16.956752664975355, 0.19902826724840117, (
                0.19902826724840117, 0.08583079418207362, 0.0061634813009432046, 0.0, 0.0)),
            "pols_if_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.07831512753725359, 0.0007787856397670123, (
                0.0007787856397670123, 0.0004035349367067102, 0.00010392640285538509, 0.0,
                0.0)),
            "pols_death": (0.06868919548175698, 0.00042668783481036095, (
                0.00039227387229016084, 0.0003934121056096474, 0.00015830769939291487,
                1.7950220916907227e-05, 1.0865369905080406e-08)),
            "pols_death_ci": (0.2717715118902729, 0.001987035169461858, (
                0.001559267221663463, 0.0018436842732836747, 0.00036549032771380477, 0.0,
                0.0)),
            "pols_lapse": (0.008399961914676917, 0.00010320110310690133, (
                0.00010320110310690133, 3.958052017048463e-05, 6.627653754797275e-06,
                2.416288279794269e-07, 0.0)),
            "pols_lapse_ci": (0.005571882895381794, 6.594398480418327e-05, (
                6.594398480418327e-05, 2.8047160307808302e-05, 1.9362159558293267e-06, 0.0,
                0.0)),
            "mort_rate_mth": (14.434979206077312, 1.0, (
                0.002536928734791055, 0.00660683994444855, 0.015731217491655847,
                0.04735424176820413, 1.0)),
            "ci_rate_mth": (1.9151672557968085, 0.014285577108854808, (
                0.005011352422485182, 0.006731223186213553, 0.01022172308476621, 0.0, 0.0)),
            "lapse_rate_mth": (0.24556838992826424, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    16: {"rows": 132, "months": (0, 32, 65, 98, 131),
        "result_cf": {
            "pols_if": (2.8707264018687715, 0.07511054754564951, (
                0.07511054754564951, 0.03583915093357586, 0.013587202185549905,
                0.004151180602710467, 0.00013261550969784945)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3260356.755951314, 40770.49627066855, (
                40770.49627066855, 33428.667080937536, 25511.342375190627,
                14838.899222788232, 13096.644702384065)),
            "claims_death_ci": (4308915.380985803, 115223.12946510299, (
                115223.12946510299, 56868.1998147262, 19560.511651053614,
                2979.5915658491554, 33.01441419604645)),
            "claims_lapse": (100661.23927502724, 1962.9763638243635, (
                1962.9763638243635, 1244.979359615901, 636.9793248497788,
                241.47382858122106, 0.0)),
            "claims_lapse_ci": (36691.98491740295, 1261.9111947993679, (
                1261.9111947993679, 466.61418490044724, 99.35014893619797,
                8.265386798757056, 0.0)),
            "claim_expenses": (22090.994139479757, 466.20424317238536, (
                466.20424317238536, 264.2505280714875, 129.42754077239817,
                50.20289366066771, 39.78465290935484)),
            "expenses": (14664.462830884824, 375.55273772824756, (
                375.55273772824756, 182.79758933670368, 71.40143024876818,
                22.475668759591223, 0.7324501309246434)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-7743380.818099912, 160060.27027529594, (
                -160060.27027529594, -92455.50855758825, -46009.012471051385,
                -18140.908566437625, -13170.17621962039)),
        },
        "result_pols": {
            "pols_if": (2.8707264018687715, 0.07511054754564951, (
                0.07511054754564951, 0.03583915093357586, 0.013587202185549905,
                0.004151180602710467, 0.00013261550969784945)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (1.6420352802055564, 0.03255382494829749, (
                0.03255382494829749, 0.020291140953794095, 0.010267514191165452,
                0.003867506226019554, 0.00013096644702384065)),
            "pols_if_ci": (1.2286911216632146, 0.04255672259735202, (
                0.04255672259735202, 0.01554800997978177, 0.003319687994384453,
                0.00028367437669091233, 1.6490626740087974e-06)),
            "pols_if_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0314761617068424, 0.0004061571590500985, (
                0.0004061571590500985, 0.0003260926332054866, 0.0002441930688052752,
                0.00013936004056304077, 0.00013096644702384065)),
            "pols_death_ci": (0.04216048542475678, 0.0011478569848578527, (
                0.0011478569848578527, 0.0005547424603661384, 0.00018723206710271868,
                2.798293830585161e-05, 1.6490626740087974e-06)),
            "pols_lapse": (0.0010776632414550786, 2.1510765719221268e-05, (
                2.1510765719221268e-05, 1.3359086569283216e-05, 6.706841497961719e-06,
                2.494590888773177e-06, 0.0)),
            "pols_lapse_ci": (0.00039623717259525446, 1.3828325480652886e-05, (
                1.3828325480652886e-05, 5.0069418760996654e-06, 1.0460711607415388e-06,
                8.538713582962972e-08, 0.0)),
            "mort_rate_mth": (6.00524158382782, 1.0, (
                0.012476480404227885, 0.016070689861553245, 0.02378307585056838,
                0.03603356592562501, 1.0)),
            "ci_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.08832432553278169, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    17: {"rows": 132, "months": (0, 32, 65, 98, 131),
        "result_cf": {
            "pols_if": (0.028685302769887705, 0.0012588306451171176, (
                0.0012588306451171176, 0.0003366433785431957, 5.590662073747283e-05,
                2.8898065122731624e-06, 7.032032584311421e-09)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10595.182587626136, 326.61101204926865, (
                326.61101204926865, 138.44550105498357, 37.5672311135832, 3.660528567649858,
                0.07032032584311422)),
            "claims_death_ci": (1887.9646988943296, 379.4638590804528, (
                379.4638590804528, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (170.84322616045068, 6.580080027031928, (
                6.580080027031928, 2.0794846802484948, 0.3405282608558633,
                0.016709032798463256, 0.0)),
            "claims_lapse_ci": (2.447571970117636, 0.47946995223232663, (
                0.47946995223232663, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (372.2175929094236, 21.228015602792663, (
                21.228015602792663, 4.110417984440135, 1.101668490352874,
                0.10620481510013002, 0.0021096097752934264)),
            "expenses": (145.23374253004067, 6.294153225585588, (
                6.294153225585588, 1.71704955225957, 0.29379210131106515,
                0.015646231798913446, 3.883869389621464e-05)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13173.889420090496, 740.656589937364, (
                -740.656589937364, -146.35245327193178, -39.30321996610299,
                -3.7990886473473644, -0.07246877431230386)),
        },
        "result_pols": {
            "pols_if": (0.028685302769887705, 0.0012588306451171176, (
                0.0012588306451171176, 0.0003366433785431957, 5.590662073747283e-05,
                2.8898065122731624e-06, 7.032032584311421e-09)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (0.027724922612543727, 0.0010693696336096033, (
                0.0010693696336096033, 0.0003366433785431957, 5.590662073747283e-05,
                2.8898065122731624e-06, 7.032032584311421e-09)),
            "pols_if_ci": (0.0009603801573439747, 0.00018946101150751424, (
                0.00018946101150751424, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0010515218295654965, 3.266110120492686e-05, (
                3.266110120492686e-05, 1.3701393281467117e-05, 3.6722283011762466e-06,
                3.540160503337667e-07, 7.032032584311421e-09)),
            "pols_death_ci": (0.00018920348013258206, 3.809895080438202e-05, (
                3.809895080438202e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (1.7847804044106994e-05, 6.936862265054772e-07, (
                6.936862265054772e-07, 2.1608812904893716e-07, 3.495126879962522e-08,
                1.6967574412368032e-09, 0.0)),
            "pols_lapse_ci": (2.575313749321809e-07, 5.054675634953189e-08, (
                5.054675634953189e-08, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_mth": (11.991049157980838, 1.0, (
                0.03054238700857903, 0.04070002309494125, 0.06568503430783901,
                0.12250510504085366, 1.0)),
            "ci_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.08832432553278169, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
    18: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (1.0220119934657986e-08, 1.0220119934657986e-08, (
                1.0220119934657986e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_ci": (0.0, 0.0, (
                0.0,)),
            "claims_death": (1.0220119934657985, 1.0220119934657985, (
                1.0220119934657985,)),
            "claims_death_ci": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_lapse_ci": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.0030660359803973956, 0.0030660359803973956, (
                0.0030660359803973956,)),
            "expenses": (5.110059967328993e-05, 5.110059967328993e-05, (
                5.110059967328993e-05,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-1.0251291300458691, 1.0251291300458691, (
                -1.0251291300458691,)),
        },
        "result_pols": {
            "pols_if": (1.0220119934657986e-08, 1.0220119934657986e-08, (
                1.0220119934657986e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_if_pre": (1.0220119934657986e-08, 1.0220119934657986e-08, (
                1.0220119934657986e-08,)),
            "pols_if_ci": (0.0, 0.0, (
                0.0,)),
            "pols_if_pay": (0.0, 0.0, (
                0.0,)),
            "pols_ci": (0.0, 0.0, (
                0.0,)),
            "pols_death": (1.0220119934657986e-08, 1.0220119934657986e-08, (
                1.0220119934657986e-08,)),
            "pols_death_ci": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_lapse_ci": (0.0, 0.0, (
                0.0,)),
            "mort_rate_mth": (1.0, 1.0, (
                1.0,)),
            "ci_rate_mth": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0006691236782786492, 0.0006691236782786492, (
                0.0006691236782786492,)),
        },
    },
    19: {"rows": 805, "months": (0, 201, 402, 603, 804),
        "result_cf": {
            "pols_if": (285.30690122191606, 1.0, (
                0.0, 0.6137261187048941, 0.4241748693487738, 0.029090197274433093,
                1.0865369905080406e-08)),
            "premiums": (78919481.36004525, 528406.6666666666, (
                0.0, 271339.48582234286, 0.0, 0.0, 0.0)),
            "claims_ci": (52920416.905439876, 153172.89877574134, (
                0.0, 111892.44123845555, 112167.22666220754, 18309.715324112483, 0.0)),
            "claims_death": (17580631.511070117, 49880.89247052587, (
                0.0, 16964.833937923842, 44564.96945805773, 21664.397018686937,
                0.5482684182707038)),
            "claims_death_ci": (41637896.33965744, 201543.8448611649, (
                0.0, 5049.188006568677, 121768.32137767157, 62570.91469593275, 0.0)),
            "claims_lapse": (6554071.143060374, 27116.981291310316, (
                0.0, 3002.4659725851375, 12964.266606344032, 924.2652308627697, 0.0)),
            "claims_lapse_ci": (1982140.6924343167, 7087.404410672348, (
                0.0, 2182.966429974294, 6979.191054584542, 364.6519258852743, 0.0)),
            "claim_expenses": (301625.95673178416, 895.7385812071982, (
                0.0, 338.4748865840448, 748.3705193171389, 309.14971747959095,
                0.003259610971524122)),
            "expenses": (2233921.591925008, 505050.0, (
                0.0, 3598.2107031263295, 2945.237177525125, 239.21332070624425,
                0.0001058148361963203)),
            "commissions": (7259344.586652644, 5072704.0, (
                0.0, 8140.184574670286, 0.0, 0.0, 0.0)),
            "net_cf": (-51550567.36692632, 5087282.801658124, (
                0.0, 120170.7200724547, -302137.5828557077, -104382.30723366606,
                -0.5516338440784243)),
        },
        "result_pols": {
            "pols_if": (285.30690122191606, 1.0, (
                0.0, 0.6137261187048941, 0.4241748693487738, 0.029090197274433093,
                1.0865369905080406e-08)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (217.16388977149776, 1.0, (
                0.0, 0.5159245567525992, 0.20415726851819185, 0.016044027602999767,
                1.0865369905080406e-08)),
            "pols_if_ci": (68.14301145041831, 0.2237942125573895, (
                0.0, 0.09780156195229492, 0.22001760083058192, 0.013046169671433327, 0.0)),
            "pols_if_pay": (149.35368218930859, 1.0, (
                0.0, 0.5135050387119949, 0.0, 0.0, 0.0)),
            "pols_ci": (0.44100675980777815, 0.0012764408231311778, (
                0.0, 0.0009324370103204628, 0.0009347268888517295, 0.0001525809610342707,
                0.0)),
            "pols_death": (0.14602270318828534, 0.00042668783481036095, (
                0.0, 0.00012462215941678672, 0.0003615920657469494, 0.00022017694064084672,
                1.0865369905080406e-08)),
            "pols_death_ci": (0.4183903927765504, 0.0019870351694618576, (
                0.0, 7.119045220956622e-05, 0.0011982494431251175, 0.0006577411565901858,
                0.0)),
            "pols_lapse": (0.4129705370039361, 0.008739008068916771, (
                0.0, 0.00011326409512725435, 0.00013573906475109097, 1.0486017625847097e-05,
                0.0)),
            "pols_lapse_ci": (0.02261636703122763, 7.441503684471928e-05, (
                0.0, 3.26366676908081e-05, 7.307384946904001e-05, 4.137066281896962e-06,
                0.0)),
            "mort_rate_mth": (14.690470876134892, 1.0, (
                0.0, 0.0002419884783463333, 0.0017792911300482661, 0.013855059618009369,
                1.0)),
            "ci_rate_mth": (2.9210844646375813, 0.014285577108854808, (
                0.0, 0.0018073127129081268, 0.004578464904218871, 0.009510140770746522,
                0.0)),
            "lapse_rate_mth": (0.8428418870166023, 0.008741610954696721, (
                0.0, 0.0002199868813995698, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492)),
        },
    },
    20: {"rows": 492, "months": (0, 122, 245, 368, 491),
        "result_cf": {
            "pols_if": (87.40112767764232, 0.5439782213438682, (
                0.5439782213438682, 0.3608608313399253, 0.08792627050147458,
                0.0013306800104342096, 1.0865369905080406e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ci": (24837928.876165103, 149442.70714628423, (
                149442.70714628423, 95791.3752079417, 34647.21333814507, 0.0, 0.0)),
            "claims_death": (11463625.700263707, 46088.57023828568, (
                33449.64309208096, 44963.53691653806, 30186.285367292687,
                2533.9915015998613, 0.2443765749545971)),
            "claims_death_ci": (35281016.952372015, 181432.88939172216, (
                43797.398291432844, 147749.91552854225, 119021.57212231634,
                628.7995258979413, 0.0)),
            "claims_lapse": (2507125.279869958, 20209.0569817239, (
                20209.0569817239, 9233.491735398502, 2029.5875371600648, 47.84579886892249,
                0.0)),
            "claims_lapse_ci": (1255957.0994442215, 6565.252142013665, (
                5799.853097911953, 5829.632302010458, 1265.3234711186678,
                0.7421104703523629, 0.0)),
            "claim_expenses": (212257.687697074, 895.7385812071982, (
                594.906860623069, 833.8581246403467, 598.223722171445, 14.666947662519814,
                0.003259610971524122)),
            "expenses": (473694.4698024636, 2719.8911067193408, (
                2719.8911067193408, 1993.0742924618125, 536.4337975783502,
                8.967778043594647, 8.088527601847555e-05)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-76031606.06561454, 314688.5381438836, (
                -256013.4565767763, -306394.8841075331, -188284.63935578262,
                -3235.0136625431915, -0.24771707120213973)),
        },
        "result_pols": {
            "pols_if": (87.40112767764232, 0.5439782213438682, (
                0.5439782213438682, 0.3608608313399253, 0.08792627050147458,
                0.0013306800104342096, 1.0865369905080406e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pre": (43.530671460240626, 0.34562860862615846, (
                0.34562860862615846, 0.15929062511838163, 0.038819594421719665,
                0.0012823203688357605, 1.0865369905080406e-08)),
            "pols_if_ci": (43.87045621740169, 0.22379421255738932, (
                0.19834961271770976, 0.2015702062215437, 0.04910667607975491,
                4.835964159844899e-05, 0.0)),
            "pols_if_pay": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ci": (0.2069827406347092, 0.0012453558928857019, (
                0.0012453558928857019, 0.0007982614600661809, 0.0002887267778178756, 0.0,
                0.0)),
            "pols_death": (0.10973038523777626, 0.00042668783481036095, (
                0.0002689327185434872, 0.00040208383160973406, 0.0003248045106874126,
                3.9165124973965606e-05, 1.0865369905080406e-08)),
            "pols_death_ci": (0.39081249978442784, 0.001987035169461857, (
                0.0004687342573143743, 0.001579181790458574, 0.0013805477853995286,
                9.724700567767108e-06, 0.0)),
            "pols_lapse": (0.028915482753672693, 0.00023025503955661182, (
                0.00023025503955661182, 0.00010578194953774626, 2.5564581496242696e-05,
                8.318246094441953e-07, 0.0)),
            "pols_lapse_ci": (0.014519853567991067, 7.441503684471922e-05, (
                6.6081529964014e-05, 6.67862047930096e-05, 1.5937950152071103e-05,
                1.2901984432456908e-08, 0.0)),
            "mort_rate_mth": (14.616013727647829, 1.0, (
                0.0007809111401586577, 0.002536928734791055, 0.008429722208417978,
                0.03054238700857903, 1.0)),
            "ci_rate_mth": (2.44849944368169, 0.014285577108854808, (
                0.0036031620699336075, 0.005011352422485182, 0.007437655702459689, 0.0,
                0.0)),
            "lapse_rate_mth": (0.3292088497130954, 0.0006691236782786492, (
                0.0006691236782786492, 0.0006691236782786492, 0.0006691236782786492,
                0.0006691236782786492, 0.0006691236782786492)),
        },
    },
}
# END generated fingerprint: CI_KR_SEC


# ---------------------------------------------------------------------------
# Compiled (KRLIB-SEC-PLAN.md KR2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_kr CI job, which sets KRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_kr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is CI's
# own: the comparison on the splice grid's core (TestTheSplice, which builds its rows), at
# the contract's extremes, where the caps bind, on a point counting no pre-CI policy, at an
# infinite total, where the order of a sum shows and on keys written as floats; the arrays
# held from the tables' first ages; the refusals; the deepest calls on a 1 MiB stack; a
# Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _ci_c4_also, the spec's c4_also, which
# the conventions' C4 passes on the committed points: every cell of a code at every code
# it takes, in every month of the frame and the month after it, the count at AFT_DECR and
# a month's entrants at both flags among them (UKLIB-SEC-PLAN.md, M15).
# TestTheSplice.test_the_c4_comparisons_ask_every_code_on_every_row, which needs no
# compiler, holds it to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (kr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _ci_c4_also, the spec's c4_also,
# asks in every month of every row.  What each takes is derived in modelx, row by row, and
# this must name exactly that (TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _CI_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code: each of a
    month and one more parameter, a timing, a kind or a flag, read from the space, so that
    such a cell added later, under whatever name, is held with the others."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {size[1] for key, size in sizes.items()
                if isinstance(size, tuple) and key[0] == "t"}
    return width


# What each cell of a code says of a code it does not take, by its parameter's name.
REFUSED_CODE = {"timing": "invalid timing", "kind": "invalid kind", "reduced": "invalid flag"}


def _codes_taken(proj, width):
    """``({cell: codes}, lines)``: the codes each cell of :func:`_coded_cells` takes on
    point ``proj``, in modelx, and a line for each other raise.

    Each such cell is asked every code of the caches' inner width, ``width``, and the code
    past it, in the point's first month on the books, and the codes it takes are those it
    does not refuse by its parameter's name, ``invalid timing``, ``invalid kind`` or
    ``invalid flag``.  A refused call caches nothing.
    """
    taken, lines, t = {}, [], proj.t_entry()
    for cell, parameters in sorted(_coded_cells(proj).items()):
        taken[cell] = set()
        for code in range(width + 1):
            try:
                proj.cells[cell](t, code)
            except Exception as err:            # a code the cell does not take
                if _raised(err) != f"ValueError: {REFUSED_CODE[parameters[-1]]}":
                    lines.append(f"{cell}{(t, code)} raised {_raised(err)}")
                continue
            taken[cell].add(code)
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_ci_c4_also` asks of each cell of
    a code, the arguments of each call, over the point's frame; its References and its
    frame are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


def _codes_lines(proj):
    """What :func:`_ci_c4_also` misses or asks beyond the codes ``proj``'s cells take, a
    line each, empty where it asks each cell of a code at every code it takes on the row,
    in every month of the frame and the month after it, and no other (TestTheSplice's
    test_the_c4_comparisons_ask_every_code_on_every_row)."""
    taken, lines = _codes_taken(proj, _inner_width())
    named = {cell: {_code(proj, n) for n in names} for cell, names in CODED.items()}
    if named != taken:
        lines.append(f"the cells of a code take {taken} in modelx, CODED names {named}")
    stand_in = _Asked(proj)
    _ci_c4_also(stand_in)
    months = range(proj.proj_len() + 1)
    want = {cell: {(t, code) for t in months for code in codes}
            for cell, codes in taken.items()}
    if stand_in.asked != want:
        apart = {cell: sorted(stand_in.asked.get(cell, set()) ^ want.get(cell, set()))[:4]
                 for cell in {*want, *stand_in.asked}
                 if stand_in.asked.get(cell) != want.get(cell)}
        lines.append(f"asked or missed {apart}")
    return lines


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A CI row runs up to 1,272 months, with its cohorts' and
# the account's cells beside, so six rows a chunk, as Cancer's (§6.5, *Record — M12*).
C4_CHUNK = 6


def _grid_groups(root, cases):
    """The SEC rows of ``cases``, (row_kind, S point, source_mth), as the splice builds
    them (:func:`_group`), by S point: ``(S point, rows, cohorts)`` for each, built by the
    generator out of S under :data:`SPLICED_REFS`, without the twins, one S point at a
    time, each S read released and closed before the next, since S holds the square of
    each frame."""
    for s_point in sorted({p for _, p, _ in cases}):
        mine = [case for case in cases if case[1] == s_point]
        s = mx.read_model(temp_inputs(root / f"s{s_point}", model_path(TWIN),
                                      model_points=S_TABLE.loc[[s_point]]),
                          name=_name("grid_s"))
        try:
            for ref, value in SPLICED_REFS.items():
                setattr(s.Projection, ref, value)
            spec = dataclasses.replace(
                SPEC, derived_refs={},
                derived=tuple((p, d) for kind, p, d in mine if kind == "derived"),
                future=tuple((p, -d) for kind, p, d in mine if kind == "future"))
            rows, companions = build_sec_table(spec, s)
        finally:
            _release_all(s)
            s.close()
            gc.collect()
        table = rows.set_index("point_id")
        labels = [_label(table, *case) for case in mine]
        cohorts = companions[COHORTS]
        yield (s_point, table.loc[labels],
               cohorts[cohorts["point_id"].isin(labels)].reset_index(drop=True))


def _chunked_mismatches(build, root, table, cohorts, refs=None, edits=None):
    """C4 on ``table``'s rows, :data:`C4_CHUNK` at a time, each chunk beside the build
    with its rows of the companion ``cohorts`` and the other inputs ``edits`` changes."""
    found = []
    for start in range(0, len(table), C4_CHUNK):
        chunk = table.iloc[start:start + C4_CHUNK]
        rows = cohorts[cohorts["point_id"].isin(chunk.index)]
        case = compiled_case(build, root / f"chunk{start}", model_points=chunk,
                             edits={**(edits or {}), COHORTS: rows})
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, also=_ci_c4_also)]
    return found


# The contract's extremes (product-spec.md, held by proj_len() and Data), each a variant of
# VARIANTS: 12, S point 5 from 15, 전기납, with the loan at year 10, the longest cover,
# 1,152 months to the terminal age, 110; and 22, S point 6 at the oldest issue age, 60, the
# largest cover, 10년납 표준형, with the loan at year 5.  Each is issued now and
# future_horizon_mth, 120 months, after it, and restated in force in its last covered
# month and at its CI cover's end, the second holding every cohort it formed, under a CI
# wait of 0 days, a Reference on its domain, so that the 감액 cohorts of the first two
# months are formed too: 1,032 on the longest CI cover, its 1,020 full labels and twelve
# 감액 ones.  In its last covered month a point holds no cohort: the post-CI mortality,
# capped at 1 from attained age 101, has taken every post-CI life by then.
EXTREMES = (12, 22)
EXTREME_REFS = {**SPLICED_REFS, "ci_wait_days": 0.0}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, and their cohorts, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table with the variants, read under
    :data:`EXTREME_REFS`, its twin issued at the valuation date, the same issued
    ``future_horizon_mth``, 120 months, after it, and the same restated in force in its
    last covered month and at its CI cover's end, opened with S's state there; so ``t``
    reaches 1,273, the policy month-end ``d`` and month ``u`` and a cohort's label ``s``
    1,152, the attained age ``y`` 110 and the carried cohort ``j`` 1,032, the furthest
    ``spec_sec.py`` sizes for.  Returns ``(rows, cohorts)``.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=S_TABLE.loc[list(EXTREMES)]),
                      name=_name("extremes_s"))
    try:
        for ref, value in EXTREME_REFS.items():
            setattr(s.Projection, ref, value)
        months = [(p, month) for p in EXTREMES
                  for month in (_point(s, p).proj_len() - 1, _point(s, p).ci_cover_end())]
        spec = dataclasses.replace(SPEC, derived=tuple(months), derived_refs={},
                                   future=tuple((p, 120) for p in EXTREMES))
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return rows.set_index("point_id"), companions[COHORTS]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, the 전기납 point from 15 and the 10년납 point
    from 60, each to the terminal age, the loan on, issued now and 120 months on and in
    force in their last month and at their CI cover's end, under :data:`EXTREME_REFS`, read every cache as far as
    ``spec_sec.py`` sizes it for, each read over every cell of its parameter: ``t`` to
    1,273, the roll-forwards' month after the month after the 1,272-month frame; the
    policy month-end ``d`` and the policy month ``u`` to 1,152, the longest cover's last
    month-end; a cohort's label ``s`` to 1,152, at both flags; the attained age ``y`` to
    110, the terminal age, at every cause; the carried cohort ``j`` to 1,032, every label
    a point can carry; and every timing, kind and flag.  modelx sweeps every row fully,
    and the compiled model must agree everywhere.  A cache one too small for the contract
    raises ``IndexError`` compiled where modelx reads on, and fails here, though the spec
    check passes it, which holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows, cohorts = _contract_extremes(tmp_path / "rows")
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits={COHORTS: cohorts})
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in EXTREME_REFS.items():
            setattr(model.Projection, ref, value)
        reach = {name: set() for name in ("t", "d", "u", "s", "y", "j")}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _ci_c4_also(p)
            for name, cells in (("t", {"pols_if_at", "claims", "pols_ci_in"}),
                                ("s", PARAM_CELLS[("s", "reduced")]),
                                ("y", PARAM_CELLS["y"] | PARAM_CELLS[("y", "cause")]),
                                *((k, PARAM_CELLS[k]) for k in ("d", "u", "j"))):
                reach[name] |= {args[0] for cell in cells
                                for args in _cached_args(p.cells[cell])}
            del p
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 1273, "d": 1152, "u": 1152, "s": 1152, "y": 110, "j": 1032}, {
            name: max(args) for name, args in reach.items()}
    finally:
        _release_all(model)
        model.close()
    found = _chunked_mismatches(build, tmp_path / "chunks", rows, cohorts,
                                refs=EXTREME_REFS)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_caps_bind(sec_build,
                                                                              tmp_path):
    """C4 where ``mort_rate`` caps the annual rate at 1 and ``mort_rate_ci`` the post-CI
    rate: compiled, every cell is modelx's.

    The rows of the caps' test, the anchor cell's twin at a mortality factor of
    :data:`CAPPED_FACTOR` and the 표준형 point's twin, go beside the build; and the same two
    restated in force the month before each cap binds, :data:`CAPPED_MTH` and
    :data:`POST_CI_CAP`, by the generator from S under the same factor.  modelx sweeps
    them fully, and the compiled model must agree at every argument modelx caches,
    identically on x86-64 and to 1e-12 relative elsewhere
    (``kr_sec_support.compiled_mismatches``, which reads ``exact_here()``).  No other
    compiled test reaches the side of ``min(..., 1.0)`` that returns 1, where every life
    in force dies in the year.
    """
    build = sec_build(SEC)
    table = _s_table().loc[[1, 3]].assign(mort_adj=[CAPPED_FACTOR, 1.0])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("capped_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=((1, CAPPED_MTH - 1), (3, POST_CI_CAP - 1)),
                                   future=(), derived_refs={})
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    found = _chunked_mismatches(build, tmp_path / "capped", rows.set_index("point_id"),
                                companions[COHORTS])
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_counting_no_policy(sec_build,
                                                                            tmp_path):
    """C4 on points counting no pre-CI policy: compiled, their cohorts carry their lives
    as modelx's do.

    The claimants-alone rows of :data:`CLAIMANTS_POINT` at months 1 and 12
    (:func:`_claimants`), on :data:`LAPSE_YEAR_1_AT_1`'s table under
    :data:`SPLICED_REFS`, each counting no pre-CI policy and carrying the cohorts its first
    month formed, and the month-12 row with its cohorts' lives scaled to
    :data:`COHORT_LIVES` under a label of its own, go beside the build.  The cohorts'
    lives, counted as the policies are, close every check, with no ratio to a count of 0.
    modelx sweeps every row fully, and the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    s, rows, cohorts = _claimants(tmp_path / "s")
    _release_all(s)
    s.close()
    table = rows.set_index("point_id")
    label = _label(table, "derived", CLAIMANTS_POINT, 12)
    held = cohorts[cohorts["point_id"] == label]
    many = table.loc[[label]].rename(index={label: table.index.max() + 1})
    lives = COHORT_LIVES / held["pols_if_ci_init"].sum()
    scaled = held.assign(point_id=many.index[0],
                         pols_if_ci_init=lives * held["pols_if_ci_init"])
    assert (table["policy_count"] == 0.0).sum() == 2 and len(held) > 0
    found = _chunked_mismatches(build, tmp_path / "none", pd.concat([table, many]),
                                pd.concat([cohorts, scaled], ignore_index=True),
                                refs=SPLICED_REFS, edits=LAPSE_YEAR_1_AT_1)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_infinite_total(
        sec_build, tmp_path):
    """C4 where the sums pass the largest float: compiled, each is modelx's infinity, its
    carried error, NaN or an infinity, not added back.

    The rows of :func:`_infinite_total_rows`, the twins of S points 1 and 7 at a count of
    1e305 and the anchor at 13 at 1e308 policies and as many post-CI lives, go beside the
    build.  modelx sweeps the rows fully, the claims' total, the payable residual's loop
    and the post-CI deaths' under the loan in every month among them, and the decrement
    sum where its carried error is minus infinity, and the compiled model must agree
    everywhere, so that a compiled loop or decrement sum whose finite guard compiled
    otherwise than modelx runs it parts here (JPLIB-SEC-PLAN.md §4, *Decided at the review
    of M8*; M6's review, finding 1).
    """
    build = sec_build(SEC)
    table, cohorts = _infinite_total_rows()
    found = _chunked_mismatches(build, tmp_path / "infinite", table, cohorts)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_a_sum_s_order_shows(
        sec_build, tmp_path):
    """C4 on the rows where each cohort loop's order shows: compiled, each loop adds its
    cohorts in ``CI_KR_S``'s order, block by block, as modelx does.

    The rows of :func:`_order_rows`, on which the payable residual and the post-CI deaths
    under the loan sum to one float in ``CI_KR_S``'s order and to another with a block
    moved or the terms reversed (:func:`test_the_sums_are_s_sums_bit_for_bit`), go beside
    the build, read under :data:`ORDER_REFS`.  modelx sweeps the rows fully, and the
    compiled model must agree everywhere, so that a compiled loop that ran its cohorts in
    another order, moved a block or dropped the compensation, parts here.
    """
    build = sec_build(SEC)
    rows, cohorts = _order_rows(tmp_path / "rows")
    found = _chunked_mismatches(build, tmp_path / "order", rows, cohorts, refs=ORDER_REFS)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 40.0 as 40, as modelx does.

    The committed table with its labels written ``1.0`` to ``20.0`` and its whole numbers
    as floats, the companion's labels and flags, the mortality and incidence tables' ages
    and the lapse table's years as floats, every other cell's text as committed
    (:func:`_float_keys`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the committed files: every array of
    the same dtype and values, and every count of the same type, so that a key read as a
    float fails here, naming its cell, and not in the compiled sweep.  Then modelx sweeps
    every point, and the compiled model must agree everywhere, every ``Data`` array
    included, in dtype and shape.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "floats")
    keys = {**FLOAT_KEYS, TABLE: ("point_id", *FLOAT_KEYS[TABLE])}
    for file, columns in keys.items():
        _float_keys(model_path(SEC).parent / file, folder.parent / file, columns)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in keys[TABLE])
    assert all(pd.read_csv(folder.parent / COHORTS)[c].dtype == float
               for c in keys[COHORTS])
    model = mx.read_model(folder, name=_name("floats"))
    as_written = mx.read_model(model_path(SEC), name=_name("ints"))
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
    found = compiled_mismatches(build, folder, also=_ci_c4_also)
    assert not found, _mismatch_lines(found)


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


@pytest.mark.cython
def test_the_compiled_age_arrays_are_held_from_the_tables_first_ages(sec_build, tmp_path):
    """Compiled, ``Data.mort_table_array()`` and ``Data.ci_incidence_array()`` asked
    directly on the tables moved whole by ``2**40`` are modelx's, the shipped tables'
    arrays, each first age the shipped one moved and ``Data.omega_age()`` each terminal
    age moved, where an array padded from age 0 raised ``MemoryError``
    (:func:`test_the_age_arrays_are_held_from_the_tables_first_ages`): read in a child,
    each space's class from an extension module.  Modelx's are read from the shipped model
    read afresh, no point swept, and closed.  And the first point's ``proj_len`` and
    ``result_cf`` on each moved table, asked in the same child, are modelx's, modelx's read
    from the moved tables afresh and closed: on the moved mortality table each refused, in
    modelx's words, by ``proj_len``, which reads the terminal age against
    ``omega_age_max``, and on the moved incidence table the report by the first rate it
    reads.
    """
    build = sec_build(SEC)
    shipped = mx.read_model(model_path(SEC), name=_name("shipped_ages"))
    try:
        mort, omega = shipped.Data.mort_table_array(), list(shipped.Data.omega_age())
        incidence = shipped.Data.ci_incidence_array()
        firsts = {"mort_age_first": shipped.Data.mort_age_first(),
                  "ci_age_first": shipped.Data.ci_age_first()}
    finally:
        shipped.close()
    for file, array, first, cells in (
            (MORT, mort, "mort_age_first", ("mort_table_array", "omega_age")),
            (INCIDENCE, incidence, "ci_age_first", ("ci_incidence_array",))):
        folder = compiled_case(build, tmp_path / file.split(".")[0],
                               edits={file: _moved_ages})
        got = run_compiled(folder.parent, build.package.name,
                           {"refs": {}, "calls": {0: [("proj_len", ()), ("result_cf", ())]},
                            "data": [first, *cells]})
        assert got["exit"] == 0, got["stderr"]
        assert all(got["compiled"].values()), got["compiled"]
        assert got["data"][first] == ("ok", firsts[first] + MOVED_AGES), got["data"][first]
        kind, have = got["data"][cells[0]]
        assert kind == "ok", have
        np.testing.assert_array_equal(have, array)
        if file == MORT:
            kind, ages = got["data"]["omega_age"]
            assert kind == "ok" and list(ages) == [age + MOVED_AGES for age in omega], ages
        moved = mx.read_model(folder, name=_name("moved"))
        try:
            p = projection(moved, point_keys(moved)[0])
            want = [_did(p.proj_len), _did(p.result_cf)]
            del p
        finally:
            _release_all(moved)
            moved.close()
        assert want[1][0] == "raised", want
        assert want[1][1].startswith("ValueError: point_id "), want
        assert got["values"][0] == want, (got["values"], want)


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
CASE_FILES = {"model_point_file": TABLE, "ci_cohort_file": COHORTS,
              "mort_table_file": MORT, "ci_incidence_file": INCIDENCE,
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


# Projection's idx past the extract's last row, 20, and -1, beside the last row, 19, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(20, "point_id", ()), (20, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (13,)), (19, "point_id", ()),
             (19, "proj_len", ()), (19, "net_cf", (13,))]

# Calls outside the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first row, the anchor
# cell's twin, issued at 40 and covered 852 months: a month either side of the t cache; a
# timing, a kind and a flag past the caches' width, 6; a policy month-end past the d
# cache and a policy month past the u cache, in cells of each; a label past its cache and
# a flag past its width, 2; an attained age past the y cache, in each of its two cells, and
# a cause past its width, 5; a carried cohort past the j cache.  Below them, as past them
# (M6's review, finding 4): a key of -1 in every cache, the month in each of the three of
# a month and a code, the month-end, the policy month, the label, the age in each of its
# two caches and the carried cohort; and every cell of a code at the code -1, the timing,
# the kind, the month's flag, the label's flag in its two cells and the cause.  And each
# cell inside its
# cache that reads past another's (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*),
# every one a compiled call of each cell at its cache's last argument found, on this row
# and on the longest cover's three (M6): at 1,273, the t cache's last month, the two
# roll-forwards' residuals and the decrement sum's, which read the counts at 1,274, and the
# nominals' total and bounds, which read the cohorts formed in 1,273, at 1,274, past it; at
# the d cache's last month-end, 1,152, the loan's roll-forward residual, which reads the
# month-end 1,153; and at the u cache's last month, 1,152, the pricing's annual mortality,
# its monthly rate and the account's roll-forward residual over it, which read the table at
# the attained age then, 136 on this row and 111 on the longest cover, past the y cache.
# modelx answers a month outside cover with zero, the residuals there among them, and the
# decrement sum's residual with the rounding about zero its running totals closed the frame
# on, 1.4e-15 on this row, and the nominals' least with its own float (None: a float modelx
# computes); refuses a code it does not take, a cohort the point does not hold and an age
# past the mortality table, the pricing's mortality and the account's roll-forward there
# among them; computes 0.0 past cover at every month-end and month, and past CI cover at
# every age; and the benefit and the lapse table's ultimate rate where the cover gives them.
# Below the caches modelx answers a month before issue with zero, the lapse table's first
# year at its first rate, a label with the cover's benefit, an age or a cohort it has not
# with its refusal, and a code it does not take with its own.
COMPILED_ONLY = [
    ("net_cf", (1274,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (1273,), ("ok", 0.0)),
    ("check_ci_state_roll_fwd_resid", (1273,), ("ok", 0.0)),
    ("check_decrement_sum_resid", (1273,), None),
    ("resid_nom_total_pp", (1273,), ("ok", 0.0)), ("resid_nom_min_pp", (1273,), None),
    ("resid_nom_max_pp", (1273,), ("ok", 60000000.0)),
    ("pols_if_at", (0, 6), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 6), ("raised", "ValueError: invalid kind")),
    ("pols_ci_in", (0, 6), ("raised", "ValueError: invalid flag")),
    ("pol_val_pp", (1153,), ("ok", 0.0)), ("cv_pp", (1153,), ("ok", 0.0)),
    ("loan_pp", (1153,), ("ok", 0.0)), ("check_loan_roll_fwd_resid", (1152,), ("ok", 0.0)),
    ("annuity_due", (1153,), ("ok", 0.0)), ("lapse_rate_base", (1153,), ("ok", 0.028)),
    ("mort_rate_base", (1152,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"{MORT} has no rate at attained age 136")),
    ("mort_rate_base_mth", (1152,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                               f"{MORT} has no rate at attained age 136")),
    ("check_pol_val_roll_fwd_resid", (1152,), ("raised", f"ValueError: point_id "
                                                         f"{EXTRACT_LABELS[0]}: {MORT} has "
                                                         f"no rate at attained age 136")),
    ("accel_benefit_pp", (1153, 0), ("ok", 80000000.0)),
    ("accel_benefit_pp", (1, 2), ("raised", "ValueError: invalid flag")),
    ("resid_nominal_pp", (1, 2), ("raised", "ValueError: invalid flag")),
    ("mort_rate_at_age", (111,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                            f"{MORT} has no rate at attained age 111")),
    ("ci_rate_at_age", (111, 0), ("ok", 0.0)),
    ("ci_rate_at_age", (40, 5), ("raised", "ValueError: invalid cause")),
    ("pols_if_ci_init", (1033,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                            f"{COHORTS} holds no cohort 1033 for this "
                                            f"point")),
    ("pols_if_at", (-1, 0), ("ok", 0.0)), ("claims", (-1, 0), ("ok", 0.0)),
    ("pols_ci_in", (-1, 0), ("ok", 0.0)),
    ("pols_if_at", (0, -1), ("raised", "ValueError: invalid timing")),
    ("claims", (0, -1), ("raised", "ValueError: invalid kind")),
    ("pols_ci_in", (0, -1), ("raised", "ValueError: invalid flag")),
    ("pol_val_pp", (-1,), ("ok", 0.0)), ("annuity_due", (-1,), ("ok", 0.0)),
    ("lapse_rate_base", (-1,), ("ok", 0.09)),
    ("accel_benefit_pp", (-1, 0), ("ok", 80000000.0)),
    ("accel_benefit_pp", (1, -1), ("raised", "ValueError: invalid flag")),
    ("resid_nominal_pp", (1, -1), ("raised", "ValueError: invalid flag")),
    ("mort_rate_at_age", (-1,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"{MORT} has no rate at attained age -1")),
    ("ci_rate_at_age", (-1, 0), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"{INCIDENCE} has no rate at attained age -1")),
    ("ci_rate_at_age", (40, -1), ("raised", "ValueError: invalid cause")),
    ("pols_if_ci_init", (-1,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                          f"{COHORTS} holds no cohort -1 for this point")),
]


def _cache_of(cell):
    """The key ``spec_sec.py`` sizes ``cell``'s cache by: its parameters', ``t`` for a cell
    of a month alone (:data:`PARAM_CELLS`)."""
    return next((key for key, cells in PARAM_CELLS.items() if cell in cells), "t")


def _inside_cache(cell, args, sizes):
    """Whether every argument of the call ``cell(*args)`` lies inside the cache ``sizes``,
    the spec's ``cells_param_size``, gives the cell, from 0 to its size less 1."""
    size = sizes[_cache_of(cell)]
    return all(0 <= arg < bound for arg, bound in zip(
        args, size if isinstance(size, tuple) else (size,)))


def test_the_compiled_only_calls_meet_every_cache_below_and_every_code_outside():
    """:data:`COMPILED_ONLY` asks each cache below its first key, and every cell of a code
    below the codes, and every code :data:`NOT_HELD` asks is refused compiled as modelx
    refuses it or listed there (M6's review, finding 4).

    Compiled, a cache checks ``0 <= key < size`` and raises ``IndexError`` outside it,
    below as past, where modelx answers a month before issue with zero or refuses an age,
    a cohort or a code by name, so a list that stopped at the caches' far ends would leave
    the near ones unasked.  So, read from ``spec_sec.py`` and :data:`PARAM_CELLS`: for every
    cache the spec sizes, :data:`COMPILED_ONLY` holds a call of one of its cells whose
    first argument is -1; for every cell of a month and a code, and of a label or an age
    and a code, a call at the code -1; and each code :data:`NOT_HELD` asks of a cell is,
    inside the cell's cache, among the compiled refusal test's cases
    (:func:`_refusal_cases`), which compare its refusal with modelx's word for word, and
    outside it in :data:`COMPILED_ONLY`, by call and arguments.  Needs no compiler.
    """
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    listed = {(cell, args) for cell, args, _ in COMPILED_ONLY}
    below = {_cache_of(cell) for cell, args in listed if args[0] == -1}
    assert below == set(sizes), sorted(map(str, set(sizes) - below))
    coded = {cell for key, cells in PARAM_CELLS.items()
             if isinstance(key, tuple) for cell in cells}
    assert coded == {cell for cell, args in listed if len(args) == 2 and args[1] == -1}, (
        coded)
    refused = {(cell, args) for _, _, _, _, _, calls, _ in _refusal_cases()
               for _, cell, args in calls}
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is None:
            held = refused if _inside_cache(cell, args, sizes) else listed
            assert (cell, args) in held, (case, cell, args)


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    companion, the edits, the References, [(position, cell, arguments)], the Data cells to
    read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    with its companion relabelled with it, so that a refusal naming a point by ``idx + 1``
    names another; a case that edits the committed table or companion edits it first, by
    its own labels, and is then relabelled.  A position, not a label, since a table
    ``Data`` refuses has no keys to give: each is the row's place in the table written,
    ``Projection``'s ``idx``, which the test indexes ``Projection`` by in modelx too.  A
    case that sets an int Reference to a value the compiled model cannot hold as set is
    left out (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed, companion = _committed(), _committed_cohorts()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def lines(edit=None):
        table = edit(companion.copy()) if edit is not None else companion
        if "point_id" not in table:          # a companion that lost the column
            return table
        return table.assign(point_id=table["point_id"].map(lambda p: relabel.get(p, p)))

    def at(point):
        return list(committed.index).index(point)

    held = _label(committed, "derived", 7, 425)
    future = _label(committed, "future", 7, -13)
    first = _label(committed, "derived", 1, 13)
    some = (1, 7, first, held, future)
    firsts = set(companion.loc[companion["s"] <= 12, "point_id"])
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), lines(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in MALFORMED_COHORTS:
        cases.append((case, extract(), lines(edit), None, {},
                      [(at(first), "result_cf", ())], ("ci_cohorts",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in some]
            if ref.endswith("_tol"):
                calls += [(at(held), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), lines(), None, {ref: value}, calls, ()))
    for case, ref, value, readers, outcome, _ in REFERENCE_DOMAINS:
        if outcome == "refused":
            points = some if readers == "all" else _readers(committed, readers, firsts)
            cases.append((case, extract(), lines(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in points], ()))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, extract(), lines(), {file: edit}, {},
                      [(at(3 if file == LAPSE else 1), "result_cf", ())], (cell,)))
    for case, edit, refs, point, *_ in NOT_ISSUED:
        cases.append((case, extract(edit), lines(), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, edit, refs, point, _, cohort_edit, edits in (
            (*c, None, None)[:7] for c in REFUSAL_ORDER):
        if _held_compiled(refs):
            cases.append((case, extract(edit), lines(cohort_edit), edits, refs,
                          [(at(point), "result_cf", ())], ()))
    for case, cohort_edit, refs, point, *_ in EMPTY_COHORTS:
        cases.append((case, extract(), lines(cohort_edit), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, point, message in CI_COVER_AT_0:
        if message is not None:
            calls = [(at(point), cell, ()) for cell in ("result_cf", "proj_len")]
            cases.append((f"ci_cover_end_age at 0: {case}", extract(), lines(), None,
                          {"ci_cover_end_age": 0.0}, calls, ()))
    cases.append(("past its cover", extract(_set("duration_mth", [NOT_HELD_POINT], 852)),
                  lines(), None, {},
                  [(at(NOT_HELD_POINT), "result_cf", ()),
                   (at(NOT_HELD_POINT), "proj_len", ())], ()))
    cases.append(("an age outside the tables", extract(), lines(), None, {},
                  [(at(1), "mort_rate_at_age", (14,)), (at(1), "mort_rate_at_age", (110,)),
                   (at(1), "ci_rate_at_age", (14, 0)), (at(1), "ci_rate_at_age", (99, 4))],
                  ()))
    cases.append(("a cohort the companion does not hold", extract(), lines(), None, {},
                  [(at(point), cell, (j,)) for point, j in ((1, 1), (first, 0), (first, 24))
                   for cell in ("pols_if_ci_init", "resid_nominal_pp_init",
                                "ci_cohort_s_init", "ci_cohort_reduced_init")], ()))
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), _not_held_cohorts(companion), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
        elif _inside_cache(cell, args, sizes):
            cases.append((case, extract(), lines(), None, {}, [(at(1), cell, args)], ()))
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


def _refusals_named(cases, tmp_path):
    """Run ``cases``, (the case, the table, the companion, the edits, the References, the
    calls), in modelx, each table and inputs read once for every case that differs from
    another in its References alone, and return each refusal of a call that names a point,
    as (the case, the position called, the labels of the table, the error's text)."""
    groups = {}
    for case, table, cohorts, edits, refs, calls in cases:
        key = (table.to_csv(), cohorts.to_csv(), repr(edits))
        groups.setdefault(key, (table, cohorts, edits, []))[3].append((case, refs, calls))
    named = []
    for i, (table, cohorts, edits, members) in enumerate(groups.values()):
        model = mx.read_model(_sec_inputs(tmp_path / f"case{i:03d}", table, cohorts, edits),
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
    108: ...``, from :func:`proj_len`, the companion's accessors and the tables' readers,
    names that row's label, the References held alike on every point among them.
    """
    committed = _committed()
    positions = set(range(1, len(committed) + 1))
    assert not positions & set(EXTRACT_LABELS)
    cases = [(case, table, cohorts, edits, refs, calls)
             for case, table, cohorts, edits, refs, calls, cells in _refusal_cases()
             if set(table.index) <= set(EXTRACT_LABELS) and not cells
             and not any(ref.startswith("Data.") for ref in refs)]
    named = _refusals_named(cases, tmp_path)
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
    *[(ref, half, ("ok", int(half))) for ref, half in zip(_BOUNDS, (15.5, 59.5, 109.5))],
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
    of :data:`MALFORMED`, by a projection and by ``Data.model_point_table``; every case of
    :data:`MALFORMED_COHORTS`, by the anchor's row at 13, which carries cohorts, and by
    ``Data.ci_cohorts``; every value of :data:`NONFINITE_DOMAINS` but the bounds' not
    finite or not whole, held by :data:`UNHELD` instead, by the reports of two twins, the
    loan's among them, the anchor carrying its 감액 cohorts, the loan point in force and the
    point issued later, and under a tolerance by each check of the point in force; every
    value of :data:`REFERENCE_DOMAINS` refused, each written as a float or an int, by the
    frame on points that read it; every case of :data:`UNREADABLE`, by a projection and by
    the ``Data`` cell that checks the table, so that a compiled ``Data`` cell refuses each
    value its modelx cell refuses, the projection the anchor's twin's or, on the lapse
    table, the 표준형 point's, which reads it; every case of :data:`NOT_ISSUED` and of
    :data:`EMPTY_COHORTS`, by ``result_cf`` and ``proj_len``, each bound written as a float
    or an int among them; every case of :data:`REFUSAL_ORDER` whose References the compiled
    model holds, by ``result_cf``, so that the compiled frame names the first of two faults
    as modelx does; the anchor at 13 at a ``ci_cover_end_age`` of 0, by its cohorts past CI
    cover (:data:`CI_COVER_AT_0`); a point past its cover; an age outside the mortality and
    the incidence tables, in their readers, below the first age, which would otherwise read
    an array held from its first age at a negative index, the last ages read; a cohort the
    companion does not hold, in each of its four accessors, 0 and past the last on a point
    carrying cohorts, and 1 on a point carrying none; a label the vectors cannot hold, by
    ``Data.point_id``, and each code no cell takes inside the cell's cache, by the cell on
    the extract's first row (:data:`NOT_HELD`); and ``Data``'s ``future_horizon_mth`` below
    the future point, at 0 and below 0 (:data:`HORIZONS`), by a projection and by the
    ``Data`` cell that reads it, a ``Data`` Reference set as a ``Projection`` one is.  No
    divisor an accepted input brings to 0 is left to the C division, which would raise
    Cython's words (the note above :data:`OVERFLOWS`).

    And each power of :data:`OVERFLOWS` past the largest float: compiled, the cell calls
    Python's own power where C's gives an infinity, so that it raises the platform's
    ``OverflowError`` as modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a code past a cache's width, a month-end past the
    ``d`` cache and a month past the ``u`` cache, a label past its cache, an age past the
    ``y`` cache in each of its cells, a cohort past the ``j`` cache, and every cell inside
    a cache that reads past another's, the residuals, the nominals and the pricing's
    mortality; and below them, a key of -1 in every cache and every cell of a code at the
    code -1 (M6's review, finding 4); each raising ``IndexError`` compiled, beside what
    modelx does.  And ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`):
    one past the last row raises ``IndexError`` in both engines, compared by its type, the
    words being each engine's own, and ``-1`` is the last row in both, its every outcome
    the last row's and modelx's, which a build without bounds checks, or without Python's
    negative indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN and the infinities, on which it raises as each is set, and a bound or the horizon
    that is not whole, which it truncates, as the Projection and ``Data`` docstrings say:
    every value of an int Reference the cases above leave out, the horizons of
    :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the five files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract, moved = _extract()
    assert len(extract) == 20
    cases.append(("compiled only", extract, moved, None, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, moved, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, cohorts, edits, refs, calls, data) in enumerate(cases):
        folder = _sec_inputs(root / f"case{i:03d}", table, cohorts, edits)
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
    accepted = {("an age outside the tables", (110,)), ("an age outside the tables", (99, 4))}
    for (case, *_, calls, data), (files, *_), (want, want_data), (have, have_data) in zip(
            cases, jobs, wants, got, strict=True):
        have = [_named(did, files) for did in have]
        have_data = [_named(did, files) for did in have_data]
        for (idx, cell, args), modelx_did, compiled_did in zip(calls, want, have,
                                                              strict=True):
            where = f"{case}: idx {idx}: {cell}{args}"
            if case == IDX_CASE:
                edges[idx, cell, args] = (modelx_did, compiled_did)
                if idx == 20:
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
                if (case, args) not in accepted:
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
        if idx == -1 and outcomes != edges[19, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[19, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    unheld = {(ref, repr(value))
              for refs in (*({ref: value} for _, ref, value, _ in NONFINITE_DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *(refs for _, _, refs, *_ in REFUSAL_ORDER),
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
    ItemSpace of its own; and the row drawing its loan at year :data:`EARLY_DRAW`, once,
    for the loan, whose draw stands the pricing's chain on the loan's.  Returns ``(rows,
    cohorts, heads)``, each head ``(label, cell, its timing or None, its clock, the row's
    proj_len(), its t_entry())``.
    """
    rows, cohorts, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry, year in frames:
        chains = CHAIN_HEADS if year != EARLY_DRAW else (("loan_pp", None, "d"),)
        for cell, timing, clock in chains:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, timing, clock, months, entry))
    return pd.concat(copies), cohorts, heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_head_rows`: the longest cover, the 전기납 point from 15 to
    the terminal age, every module on, issued now and 120 months on.  Each chain head of
    :data:`CHAIN_HEADS`, cold in the last month of the frame, or at the last month-end the
    loan is rolled to, or for the pricing at issue, on a row of its own, runs its chain one
    cell a month back to its base, 1,271 months deep at most, or one cell a policy year, as
    many cells and at most :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): the counts', the
    post-CI survival's and the nominals', the decrement sum's running sum and error, and
    its total and residual over them, ``net_cf``'s over them all, the loan's and the
    pricing's; and the loan drawn at year :data:`EARLY_DRAW`, whose draw stands the
    pricing's chain on the loan's, the deepest of them in modelx.  Compiled each runs on the
    C stack, which the interpreter's recursion limit does not count.  1 MiB is the stack
    MSVC gives an executable's main thread unless the executable asks for more: a host that
    embeds Python, where python.exe itself asks for 2,000,000 bytes.  A thread whose stack
    is reserved at 1 MiB stands in for it on every platform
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
    rows, cohorts, heads = _every_head_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows,
                           edits={COHORTS: cohorts})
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
    ``Projection``, the anchor cell's twin at ``idx`` 0, the 무해지 point at 98, at
    ``idx`` 10, made before, and the anchor at 211, at ``idx`` 11, made after, so that a
    modelx-cython that began to clear caches would be seen here, and the advice changed
    with it.  A compiled value meets modelx's as C4 holds it (:func:`_as_modelx`), and one
    the compiled model kept, its own value of before, identically.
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
    modelx's: the anchor cell's twin, the runner's default, its lines at the valuation date
    and its first twelve rows of cash flows, counts and values; point 14, the loan point
    restated in force at S's month 145, carrying its loan and its cohorts; and the block's
    lines for each point, its first twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.  The block runs on the full grid, as the
    runner's modelx block does (:func:`test_run_sec_prints_a_point_and_the_block`).
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in ((), ("14",), *((("--block",),) if SEC_FULL else ())):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "1", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
