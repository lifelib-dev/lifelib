"""In-force tests for Term_JP_SEC: the splice, future business, counts, regeneration.

``Term_JP_SEC`` is ``Term_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M1, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1), and represented so that it compiles under modelx-cython (milestone M2, the C step,
after their Phase 2).  It runs on two clocks: ``t`` counts months from the valuation date,
the same month for every model point, and ``duration_mth(t)`` counts the months the policy
has been in force, ``duration_mth_init() + t``.  A model point may be a policy already in
force at the valuation date, in any month of any 保険期間, one issued at it, or one to be
issued after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with three
columns of state beside its count, the premium of the term under way, history, the share
whose premium is waived and the share of the issued cohort in force, and with the 復活
pool by vintage in a companion, ``lapse_pool_sec.csv``, each measured at the valuation
instant.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Term_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's nine new-business points (T1), so every
golden of ``test_term_life_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (JPLIB-SEC-PLAN.md §6.1): the
  first vintage, the half-yearly and annual premiums, the anniversary, the first expiry
  from the pool, the ultimate lapse, each renewal and the month before it, the truncated
  final term, the living-needs bar and the last covered month.  Every switch that ships
  off is on, and five variants of S's points, in a copy of S's table, add every module on
  a 年満了 annual payer, the three modules on a 歳満了 half-yearly payer and on the
  truncated point, a 歳満了 point under ``current_term`` with living needs, and a 20-year
  term.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the longest cover of each term shape; and no cell a chain recurses
  through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, decrements and
  reinstatements, ``result_pols`` is S's report with the new business beside it,
  multiplying ``policy_count`` by 2.5 with every switch that ships off switched on
  multiplies every flow and every counted cell by 2.5 and moves no per-policy value, and
  the checks, whose tolerances scale with the count, close on a million policies.
* T5, validation: each malformed row of the table or of the pool is refused as it is read,
  naming its point or its line, a 歳満了 expiry off the contract's menu and a premium of 0
  among them; each assumption table, malformed or holding a value that is
  not a number in its range, is refused before a value of it is read, naming its lines, and
  a read beyond the mortality table is refused naming the point; the future horizon is a
  Reference that bounds future business; a point past its cover, one the contract does not
  issue, one whose pool is not exactly its lags, a living-needs point the contract would
  accelerate in part or bar wrongly, and a point under a module rate outside 0 to 1 are
  refused by the frame, each value just past a bound, a 年満了 term other than 10 years
  among them; the edges of the interface and of each bound are accepted; and so is every state ``Term_JP_S`` reaches, on each set of inputs on
  which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and ``lapse_pool_sec.csv``
  are what the generator makes of ``Term_JP_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; the premium of the term under way read rather than
  recomputed, a scale repriced at the valuation date reaching back over no month of it,
  and the elastic decline at its end dividing by it (UKLIB-SEC-PLAN.md K14); a renewal in
  the valuation month made at today's scale (D6, precised at uslib's M7); the pool
  measured at the valuation instant, a reinstatement rate changed at the valuation date
  reaching back over no month already run; the waived share read; the cohort's share
  carried from the issued cohort; ``current_term`` ending at the term in force at the
  valuation date; expense inflation on the valuation clock; acquisition and the initial
  commission on new business, renewal commission and the commission at 更新 on the policy
  clock; the half-yearly and annual premiums on the issue clock; the caps on mortality and
  on the decline and a NaN that reaches a bound; the values outside cover; the block; an
  in-force extract; the runner; the docstrings; the shared input tables; and what the
  default grid reaches.
* The C step's representation, in modelx: the claims total, a code of its own, is S's total
  to the last bit; the four sums S takes with ``sum``, the pool's two, ``qbar`` and the
  anchor's ``qbar``, are S's bits too, written out as ``sum`` compensates from Python 3.12:
  Python 3.11's ``sum`` adds left to right, and there S's sums, and the claims of the
  reinstatement point, whose count reads its pool, part from these, so their bits skip,
  naming 3.11, and the rest is held; each decode is S's reading of its text, on every value
  a column can hold; each padded array holds NaN where no file does, and its one reader
  refuses a key outside it at both ends; each ``Data`` vector is the int64 or float64 its
  docstring states, of the shape and from the source it states, and each code the value the
  *Codes* table states; each parameterless cell returns a Python number; the spec's sizes
  and the sample's recursion limit are what their comments derive; the runner rebuilds
  exactly when a source is newer; what the vectors cannot hold, or a cell cannot take, is
  refused; and a zero divisor and a power past the largest float raise Python's own error.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's extremes, where the caps bind, on keys written as floats and at a premium
  anchor past the contract's caches, each with the model's ``also``, every code no swept
  cell reads, which a test holds to the codes each cell takes in modelx, row by row; the
  refusals, message for message; the deepest cold call of each chain on a 1 MiB stack; a
  Reference set late; and the runner.
  ``test_compiled_conventions_jp.py`` holds C3, C4 on the committed points, with the same
  ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, about 200 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  So do the other cases of T4's two tests over the
committed points and of the float keys' test (``GRIDS``), as in WholeLife_JP_SEC's module:
the default run takes four points among which every counted cell is nonzero and each count
check's scaling shows (``CORE_POINTS``), or two where the test asks only how a table is read
(``KEYED_POINTS``), and the full grid the rest.  They are never dropped: one leg of the CI
matrix sets it, and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_term_life_jp_sec.py`` runs them alone.  Each splice row
is released once it has been read (``_release``), as ``run_sec.py --block`` releases its
points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.term_life`` reads S under its default name, and reading a model under a name in
use renames the open one.  No test writes inside the library tree: every changed input goes
through ``jp_sec_support.temp_inputs`` into a temporary directory, because a CSV added
beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``jp_registry.point_keys`` and the ItemSpaces from
``jp_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it does, and the string at stage ``"E"``; every comparison with S passes
``jp_sec_support.codes`` and the spec's ``twin_arg_map``, which turns S's
``claims(t, None)``, its total, into ``claims(t, ALL)``.
"""
import ast
import dataclasses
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

from jp_registry import model_path, point_keys, projection
from jp_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from jp_sec_support import (
    c4_expected, compiled_case, compiled_mismatches, exact_here, reporting_cells,
    run_compiled)
from jp_sec_support import _TERM_CODED, _term_c4_also

SEC, TWIN = "Term_JP_SEC", "Term_JP_S"
TABLE, POOL = "model_point_table_sec.csv", "lapse_pool_sec.csv"
MORT, LAPSE, PREM = "mort_table.csv", "lapse_table.csv", "prem_rate_table.csv"
SPEC = SEC_SPECS[SEC]

# S's nine new-business points: the anchor cell, a 年満了 10-year term renewing to 80 (1),
# the same cell female (2), 歳満了 to 65 paying annually (3), the truncated final term, 35
# to 80 (4), the anchor cell under current_term (5), 歳満了 to 60 with living needs (6), the
# waiver paying half-yearly from 50 (7), reinstatement from 20, the longest cover (8), and
# 歳満了 65 to 80 paying annually with living needs (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# T2's months (JPLIB-SEC-PLAN.md §6.1): 1, the first vintage in the pool; 6, the waiver
# point's half-yearly premium; 11 to 13, the anniversary, renewal commission's start and
# the annual premium; 35 to 37, the first expiry out of a full pool; 48, the ultimate
# lapse; 119 to 121, the first renewal: the decline reads the premium of the term under
# way, the price moves at 120 and the commission at 更新 falls there; 239/240, 359/360 and
# 479/480, the later renewals and the truncated point's five-year final term.  Then each
# point's own last months: T - 13 to T - 11, either side of the living-needs bar on a
# 歳満了 point, and T - 1, the last covered month.  A month at or past a point's cover is
# left out.  T3's: issued one month on, which puts the policy anniversaries a month off the
# valuation years, and twelve, which puts them back on; and later, more than a year after
# the valuation date (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 6, 11, 12, 13, 35, 36, 37, 48, 119, 120, 121, 239, 240, 359, 360, 479,
               480)
END_MTHS = (13, 12, 11, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((7, 13), (4, 25))

# Five more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot:
#
# 10, S point 1 paying annually with every module on: an annual premium on a renewing
#   term, the living-needs bar on a 年満了 ceiling, the waiver and the pool reinstating
#   together;
# 11, S point 3, 歳満了 to 65, paying half-yearly with the three modules on;
# 12, S point 4, the truncated final term, with the three modules on;
# 13, S point 6, 歳満了 to 60 with living needs, under current_term, which on a 歳満了 point
#   is its one term; a 年満了 point with living needs under current_term is refused;
# 14, S point 2 on a 20-year term: renewals at 240 and 480, and a final term of 10 years.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    10: (1, {"policy_id": "JP-TL-9010", "premium_mode": "annual", "living_needs": 1,
             "wop": 1, "reinstatement": 1}),
    11: (3, {"policy_id": "JP-TL-9011", "premium_mode": "semiannual", "living_needs": 1,
             "wop": 1, "reinstatement": 1}),
    12: (4, {"policy_id": "JP-TL-9012", "living_needs": 1, "wop": 1, "reinstatement": 1}),
    13: (6, {"policy_id": "JP-TL-9013", "contract_boundary": "current_term"}),
    14: (2, {"policy_id": "JP-TL-9014", "term_y": 20}),
}
VARIANT_MTHS = {10: (1, 6, 11, 12, 13, 36, 37, 119, 120, 121, 587, 588, 599),
                11: (5, 6, 7, 12, 36, 37, 287, 288, 299),
                12: (36, 119, 120, 480, 485, 527, 528, 539),
                13: (12, 60, 167, 168, 179),
                14: (12, 239, 240, 241, 479, 480, 599)}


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
    """The months of cover from issue of an S row: Term_JP_S's proj_len(), on its columns."""
    x = int(row["issue_age"])
    if row["term_type"] == "sai":
        return 12 * (int(row["expiry_age"]) - x)
    n, ceiling = int(row["term_y"]), 12 * (int(row["renew_ceiling"]) - x)
    return min(ceiling, 12 * n) if row["contract_boundary"] == "current_term" else ceiling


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
# rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the anchor cell in its second month: the first vintage",
    ("derived", 1, 12): "the first anniversary: renewal commission, lapse year 2",
    ("derived", 1, 36): "a full pool, its oldest vintage expiring at t = 0",
    ("derived", 1, 48): "the ultimate lapse rate",
    ("derived", 1, 119): "a term's last month: the decline reads the carried premium",
    ("derived", 1, 120): "the first renewal at t = 0, at today's scale, no premium carried",
    ("derived", 1, 121): "term 2 under way: its premium carried",
    ("derived", 1, 599): "the anchor cell in its last covered month",
    ("derived", 2, 239): "female, the end of term 2",
    ("derived", 3, 12): "an annual payer on its anniversary: a premium at t = 0",
    ("derived", 3, 13): "an annual payer between premiums",
    ("derived", 4, 480): "the truncated five-year final term at t = 0",
    ("derived", 4, 529): "the final term near its end, its premium carried",
    ("derived", 5, 48): "current_term mid-term",
    ("derived", 5, 119): "current_term's last month, with no decline",
    ("derived", 6, 167): "living needs in the month before the bar",
    ("derived", 6, 168): "living needs in the bar's first month",
    ("derived", 7, 6): "a half-yearly premium at t = 0, a share waived",
    ("derived", 7, 359): "the waiver point in its last covered month",
    ("derived", 8, 36): "the pool reinstating, its oldest vintage expiring at t = 0",
    ("derived", 8, 121): "the pool reinstating in term 2, its premium carried",
    ("derived", 8, 719): "the longest cover's last month",
    ("derived", 9, 169): "living needs inside the bar, an annual payer",
    ("derived", 10, 120): "every module on an annual payer renewing at t = 0",
    ("derived", 10, 588): "the living-needs bar on a 年満了 ceiling",
    ("derived", 11, 7): "a half-yearly 歳満了 payer with the three modules",
    ("derived", 12, 485): "the truncated final term with the three modules",
    ("derived", 13, 167): "a 歳満了 point under current_term with living needs",
    ("derived", 14, 239): "a 20-year term's last month: the decline at its cap",
    ("derived", 14, 240): "a 20-year term renewing at t = 0",
    ("derived", 14, 241): "a 20-year term's second term, its premium carried",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (3, 1): "a 歳満了 annual payer",
    (7, 13): "the waiver point, more than a year on",
    (4, 25): "the truncated point, more than two years on",
    (10, 1): "every module on an annual payer",
    (13, 1): "a 歳満了 point under current_term",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# The tests below that ran over every committed point by default, T4's two and the float
# keys', run the core's by default and the rest on the full grid (GRIDS), as
# WholeLife_JP_SEC's do, so that the default run stays within J6's five minutes
# (JPLIB-SEC-PLAN.md §7, *Record — M19*, the Close's second part, item 7): the waiver
# point at 64, a share waived beside its pool; the reinstatement point at 125, in its
# second term, reinstating from its pool; the 歳満了 annual payer with living needs, at
# issue; and the waiver point issued 13 months on; each by what it is, among which every
# counted cell is nonzero under the splice's switches and each of the four count checks'
# residuals passes its unscaled tolerance at a million policies (CORE_POINTS, below the
# helpers).
CORE_ROWS = (("derived", 7, 64), ("derived", 8, 125), ("twin", 9, 0), ("future", 7, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Term reads on the valuation clock (D7): S inflates
# from issue and SEC from the valuation date, so at the shipped 1% the expenses of a point
# opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.  The clock
# itself is then asserted on its own, at the shipped rate.  There is no scenario table and
# no mortality improvement, so no input table moves with d.  The rest are switches that
# ship off, each of which hides some of the state from any comparison:
#   sel_lapse_lambda, the selective-lapsation loading, without which the cohort's share in
#     force reaches no number;
#   decline_beta, at 1, the elasticity, without which the decline never reads the premium
#     of the term under way;
#   mort_age_shift, the age-basis shift, which reads the table at the next age;
#   comm_new_term_rate, at 0.5, the first-year rate, without which no commission falls at
#     a 更新.
# The identity does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "sel_lapse_lambda": 0.25, "decline_beta": 1.0,
                "mort_age_shift": True, "comm_new_term_rate": 0.5}

# The splice's switches, for T4, at the shipped inflation.
SWITCHED_ON = {ref: value for ref, value in SPLICED_REFS.items() if ref != "inflation_rate"}

# The contract's bound T2's 20-year variant, VARIANTS[14], is past: the 年満了 term of 10
# years, term_y_max, which each SEC model reading the splice's rows raises to 20.  S holds
# no bound, and has no such Reference.
SPLICE_BOUNDS = {"term_y_max": 20}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_lapse_pool_resid",
                       "check_pols_payer_resid", "check_prem_level_resid",
                       "check_net_cf_resid"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate",
                   "lapse_rate_mth", "decline_rate", "prem_rate_m")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_decline", "pols_lapse_pool", "pols_reinstate",
    "pols_lapse_expire", "lapse_pool_init", "pols_waived", "pols_payer", "premiums",
    "claims", "claim_expenses", "expenses", "comm_new_term", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_lapse_pool_resid", "check_pols_payer_resid",
    "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths, lapses and declines in processing order, its reinstatements, the pool and the
# payers, then S's rates, term index and premiums, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "pols_decline",
               "pols_reinstate", "pols_lapse_pool", "pols_payer", "mort_rate",
               "mort_rate_mth", "lapse_rate", "lapse_rate_mth", "decline_rate",
               "term_index", "prem_pp", "prem_due_pp"]
OUTFLOWS = RESULT_POLS[2:5]
RATES = RESULT_POLS[8:]

# S's four timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order, with ALL, their total, which S spells claims(t), its kind None.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_DECLINE", "AFT_DECR")
KINDS = ("DEATH", "LIVING_NEEDS", "LAPSE", "ALL")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age, a policy year or a term the policy
# does not have, no waiver, no reinstatement.  The type is part of the value.  A count is a
# float in every branch and a flag a bool, because the C step types a cell by the values it
# returns (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing but
# BEF_NB and BEF_DECR, and claims at each kind and at None, all 0.0.  The counts BEF_NB
# and BEF_DECR, pols_if, the cohort's share, the pool and its share are 0 before issue and
# carried into t = proj_len(), where they hold the survivors (the guard test asserts each
# side).
OUTSIDE_COVER = {
    "is_active": False, "term_index": 0, "mort_rate_base": 0.0, "lapse_rate": 0.0,
    "decline_rate": 0.0, "prem_rate_m": 0.0, "premium_mth_pp": 0.0, "prem_due_pp": 0.0,
    "prem_pp": 0.0, "premium_held": False, "wop_waived_frac": 0.0, "pols_waived": 0.0,
    "pols_payer": 0.0, "pols_death": 0.0, "pols_lapse": 0.0, "pols_decline": 0.0,
    "pols_reinstate": 0.0, "ln_available": False, "ln_share": 0.0, "ln_payout_pp": 0.0,
    "premiums": 0.0, "claim_expenses": 0.0, "expenses": 0.0, "comm_new_term": 0.0,
    "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have there.  The reads that guard themselves are held by their values in
# OUTSIDE_COVER instead.
IN_COVER_ONLY = ("duration", "policy_year", "age", "mort_rate", "mort_rate_mth",
                 "sel_lapse_factor", "lapse_rate_mth")

# The opening state, in the table's order, and the cells running in force adds to
# Term_JP_S's, then those compiling adds, the label, the decoded columns and the anchor's
# mean, each of which the symbol map must name.
STATE = ("premium_mth_pp_init", "wop_waived_frac_init", "cohort_frac_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "end_mth", "pols_new_biz", *STATE, "lapse_pool_init", "lapse_pool_frac_init",
             "premium_held", "premium_mth_pp_k", "prem_rate_m_k", "cohort_frac",
             "cohort_pool_frac",
             "point_id", "sex_code", "is_nen", "is_current_term", "mort_table_mean_anchor")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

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
    """The registry's key for the row labelled ``point_id`` (``jp_registry.point_keys``)."""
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
# not how a flow is made: the reinstatement point at 125, whose frame reads the premium
# table at each renewal, and the point issued 13 months on, whose duration_mth is below 0
# and whose issue reads it.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[1], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, pool=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose pool is
    ``pool`` (the committed one where ``None``), other inputs changed by ``edits``, as
    :func:`jp_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if pool is not None:
        edits[POOL] = pool
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, pool_edit=None, edits=None):
    """Term_JP_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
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

    :func:`jp_sec_support.sweep` reaches ``Term_JP_S``'s ``pols_if_at(t, "BEF_DECR")``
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
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`jp_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    spec's ``twin_arg_map``, ``None`` at stage ``"E"``.  Every comparison of a row with S
    goes through here, so each takes the C step's codes and map when they come
    (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into Phase 1*).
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
    every cell of S's but :data:`SPLICE_EXEMPT`.  The shipped 1% expense inflation runs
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
    """The cases this run makes rows for: the core, or every one under JPLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Fixtures


@pytest.fixture(scope="module")
def sec_read():
    """Term_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    in table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept:
    the sweep is paid once, not once for each.  Returns ``(model, record)``.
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
    yield model, record
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Term_JP_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def s_model():
    """Term_JP_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    for key in point_keys(model):
        _sweep_s(projection(model, key))
    yield model
    model.close()


@pytest.fixture(scope="module")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both, and
    :data:`SPLICE_BOUNDS` in SEC, whose 20-year variant the contract's term would refuse.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table and a pool of its
    own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with.  No input
    table moves with ``d``: Term's one valuation-clock input is the ``inflation_rate``
    Reference.  Every S point is then swept (:func:`_sweep_s`), and stays swept; each SEC
    row is projected by the case that compares it and released once compared
    (:func:`_settle`).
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
    for ref, value in {**SPLICED_REFS, **SPLICE_BOUNDS}.items():
        setattr(sec.Projection, ref, value)
    for key in point_keys(s):
        _sweep_s(projection(s, key))
    yield s, sec
    sec.close()
    s.close()


@pytest.fixture(scope="module")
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


def _excess(x, t):
    """The selective-lapse loading's argument in month ``t``, ``1 - l/l_ref``."""
    return 1.0 - x.cohort_frac(t) / x.sel_lapse_ref


def _held_premium(x):
    """Whether row ``x`` carries the premium of a term under way at the valuation date."""
    d = x.duration_mth_init()
    return d > 0 and d % x.term_months() != 0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use, a
# premium carried, a share waived, the cohort's share below 1 and the pool in force, the
# pool both partly and wholly filled, a renewal at t = 0 at today's scale, and the
# commission at 更新 at t = 0.  Later in the frame, every branch and both sides of each min
# and max the full grid reaches: the lapse table's last year, the selective-lapse
# argument's max, the decline below its cap and at it, both kinds of jump, a pool vintage
# expiring from the opening pool and one from the frame, reinstatements, a later renewal at
# today's scale, the living-needs bar and its absence, each payment mode's months between
# premiums, and the frame's end at a ceiling and at current_term.  The decline reaches its
# cap, decline_max, at one month of the grid alone: the 20-year variant's first renewal,
# month 239, where the splice's beta of 1 makes it 0.15 times the premium's jump from ¥1,077
# to ¥3,685, 0.513, which the cap takes to 0.5.
AT_VALUATION = {
    "a premium carried": lambda x: _held_premium(x) and x.premium_held(0),
    "a share waived at t = 0": lambda x: x.wop_waived_frac_init() > 0.0,
    "the cohort's share below 1": lambda x: x.cohort_frac_init() < 1.0,
    "the pool partly filled": lambda x: (
        0 < x.duration_mth_init() < x.reinstate_window_m()),
    "the pool full": lambda x: x.duration_mth_init() >= x.reinstate_window_m(),
    "a pool vintage in force": lambda x: (
        x.duration_mth_init() > 0 and x.lapse_pool_init(1) > 0.0),
    "a renewal at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.term_type() == "nen"
        and x.duration_mth_init() % x.term_months() == 0),
    "a commission at 更新 at t = 0": lambda x: x.comm_new_term(0) > 0.0,
    "the loading's argument past 0 at t = 0": lambda x: _excess(x, 0) > 0.0,
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: x.policy_year(t) <= x.data.lapse_last_year(),
    "past the lapse table's last year": lambda x, t: (
        x.policy_year(t) > x.data.lapse_last_year()),
    "the loading's argument at 0": lambda x, t: _excess(x, t) <= 0.0,
    "the loading's argument past 0": lambda x, t: _excess(x, t) > 0.0,
    "a decline from a carried premium": lambda x, t: (
        x.decline_rate(t) > 0.0 and x.premium_held(t)),
    "the decline below its cap": lambda x, t: 0.0 < x.decline_rate(t) < x.decline_max,
    "the decline at its cap": lambda x, t: (
        x.decline_rate(t) > 0.0 and x.decline_rate(t) == x.decline_max),
    "a decline from today's scale": lambda x, t: (
        x.decline_rate(t) > 0.0 and not x.premium_held(t)),
    "an expiry out of the opening pool": lambda x, t: (
        t < x.reinstate_window_m() and x.pols_lapse_expire(t) > 0.0
        and t - x.reinstate_window_m() < x.t_entry()),
    "an expiry out of the frame's pool": lambda x, t: (
        t - x.reinstate_window_m() >= x.t_entry() and x.pols_lapse_expire(t) > 0.0),
    "a reinstatement": lambda x, t: x.pols_reinstate(t) > 0.0,
    "a renewal in the frame": lambda x, t: (
        t > 0 and x.is_active(t) and x.term_index(t) > x.term_index(t - 1) >= 1),
    "the living-needs bar": lambda x, t: (
        x.living_needs() and x.is_active(t) and not x.ln_available(t)),
    "living needs available": lambda x, t: x.ln_available(t),
    "between half-yearly premiums": lambda x, t: (
        x.prem_mode_months() == 6 and x.is_active(t) and x.prem_due_pp(t) == 0.0),
    "between annual premiums": lambda x, t: (
        x.prem_mode_months() == 12 and x.is_active(t) and x.prem_due_pp(t) == 0.0),
    "an annual premium due": lambda x, t: (
        x.prem_mode_months() == 12 and x.prem_due_pp(t) > 0.0),
    "a waiver entrant": lambda x, t: x.wop() and x.wop_waived_frac(t) > 0.0,
    "the frame's end at current_term": lambda x, t: (
        x.contract_boundary() == "current_term" and t == x.proj_len() - 1),
    "the frame's end at a ceiling": lambda x, t: (
        x.contract_boundary() == "ceiling" and t == x.proj_len() - 1),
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
# T2 -- the splice


@pytest.mark.parametrize(
    "kind, s_point, month",
    [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
def test_an_in_force_point_continues_its_s_projection(spliced, splice_records, kind,
                                                      s_point, month):
    """Opened with S's state at month d, the point is S from d on, in every cell of S's.

    This is the test that says the opening state is complete: a state column the SEC row
    did not carry, or carried from the wrong instant, would make SEC part from S here, and
    nowhere else, because on a point issued at ``t = 0`` the two clocks coincide and the
    opening state is the issue value.  For the same reason it is the test that catches a
    policy month passed as ``t`` (R1a) and a look-back that stops at the wrong month.  The
    frame comparisons read SEC row ``t`` against S row ``t + d`` in every column of
    ``result_cf`` and every column of ``result_pols`` both reports hold, and fail frames
    that end apart.  The cell comparison then evaluates every cell of S's but
    :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month ``d``
    on, moved onto SEC's clock: the counts at every timing, the pool and its expiries, the
    waived share, the loading, the premium of each term and the decline among them.  Each
    compares to 1e-9 relative with no absolute floor, but the residuals, which keep the
    floor of 1e-9 (:func:`_compare`).  An S cell this model lacked would fail it.

    The months 1 to 37 are the ones that see the pool read at the wrong lag: the pool of
    the frame's first 36 months holds vintages that lapsed before the valuation date.  The
    row is then recorded for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced
    key = _row_key(sec, kind, s_point, month)
    s_proj, sec_proj = _point(s, s_point), projection(sec, key)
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
def test_future_new_business_is_the_s_projection_k_months_on(spliced, splice_records,
                                                             s_point, k):
    """Issued k months after the valuation date, the point is S's projection k months on.

    SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
    ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of S's but
    :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame, moved
    ``k`` later.  Each compares as the splice compares, with no absolute floor but on the
    residuals (:func:`_compare`).  Before issue every column of ``result_cf`` and
    ``result_pols`` is an exact zero, and the policies arrive in month ``k`` as new
    business.

    The last assertions are R1 and D4's base rule made testable.  After the reports, no
    decrement rate or read keyed by an attained age, a policy year or a term has been
    evaluated at a month before issue.  A count recursion based at ``t == 0`` rather than
    at ``t_entry()``, or a decrement count that evaluates its rate before asking whether
    the month is in cover, still gives the right numbers.  This is the only test that sees
    the first, and the guard test sees the second too.  The pre-issue rows are asserted
    present before they are asserted zero, in both reports: a frame that opened at issue
    would have none, and its zeros would hold of nothing.
    """
    s, sec = spliced
    key = _row_key(sec, "future", s_point, -k)
    s_proj, sec_proj = _point(s, s_point), projection(sec, key)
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
# D11's R1 and R2, and D3's closed-form clock


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(spliced,
                                                                        splice_records,
                                                                        grid):
    """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

    Each is a rule of how the model computes, not of what, so no number shows a breach,
    and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
    The splice's rows are points in force at every month T2 names, the variants among them,
    and points issued later, and on each the reports, the checks and the full sweep are run
    first (:func:`_rule_breaches`):

    * R1: no cell holds a negative argument.  modelx evaluates one without complaint, and
      a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy
      month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on
      a point in force past it, and so does a pool vintage read without the opening pool's
      branch.
    * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
      ``t_entry()`` on read a month before it.  On a point issued later a recursion based
      at ``t == 0`` reads the pre-issue zeros, so no number shows it and no argument goes
      negative.
    * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month beyond
      ``t + 1``, as modelx's dependency graph records each cached call's precedents; this
      model admits none (:data:`LOOK_AHEAD`).
    * And no call of the full sweep raised.

    Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a row
    no case has scanned is scanned here.  The core case covers the core's rows, the full
    case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.  The new-business
    twins in the splice's table are no case's, and are left out: on them the clocks
    coincide, and T1 compares them with S cell by cell.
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
# cover of each term shape with every switch and module on: a cold net_cf in the last month
# runs 9 cells beyond its chain on the 年満了 point and 10 on the 歳満了 point, the count's
# head 6, the cohort's share 6 and the waived share 3, issued now or 120 months on.  Term's
# 16, as for uslib's and uklib's Term (USLIB-SEC-PLAN.md D5).  Any chain of two cells a
# month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len() and Data): issued at
# issue_age_min, 20, a 年満了 term renewing to the ceiling at 80, or a 歳満了 term to the
# latest expiry the contract writes, 80: 60 years, 720 months.
YOUNGEST, CEILING = 20, 80

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The count, the
# cohort's share in force, which the loading reads and whose own chain runs beside the
# count's, and the waived share; and net_cf over them.  With every module on, every chain
# runs the frame's length.
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("cohort_frac", None),
               ("wop_waived_frac", None))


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
    """The two term shapes at their longest cover, every module on, an empty pool, and
    each row's frame and ``t_entry()``.

    S point 8's twin, the 年満了 point issued at 20 renewing to 80, and S point 3's twin
    made a 歳満了 point from 20 to 80, each with living needs, the waiver and reinstatement
    switched on and issued now and 120 months on, the shipped ``future_horizon_mth``:
    frames of 720 and 840 months, whose chains stop at ``t_entry()``.  The shipped tables
    serve both: the mortality table runs from 20 to 80.  Returns ``(rows, pool, frames)``.
    """
    committed = _committed()
    nen, sai = _label(committed, "twin", 8, 0), _label(committed, "twin", 3, 0)
    top = committed.index.max()
    rows = committed.loc[[nen, nen, sai, sai]].assign(
        issue_age=YOUNGEST, living_needs=1, wop=1, reinstatement=1,
        sum_assured=10000000,
    ).set_axis([nen, top + 1, sai, top + 2]).rename_axis("point_id")
    rows = _set("expiry_age", [sai, top + 2], CEILING)(rows)
    rows = _set("duration_mth", [top + 1, top + 2], -120)(rows)
    empty = _committed_pool().iloc[0:0]
    frames = ((nen, 720, 0), (top + 1, 840, 120), (sai, 720, 0), (top + 2, 840, 120))
    return rows, empty, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``Term_JP_S``'s count chain runs four cells a month, its cold
    ``net_cf`` 2,885 deep at the longest cover.  On a model just read, nothing is cached,
    so modelx's stack trace counts how deep a call runs, against one cell a month back to
    ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last
    month of the frame, each on a read of its own, with :data:`SWITCHED_ON` set, at the
    longest cover of each term shape, 60 years from issue age 20, issued now and 120 months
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
                depth, chain = _cold_depth(p, cell, args), last - p.t_entry()
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to t_entry() "
                                 f"{p.t_entry()} is {chain} and {CHAIN_OVERHEAD} more are "
                                 f"allowed")
            finally:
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
    :data:`TEXT_CALLS` or :data:`TEXT_METHODS`, or a ``+`` or ``%`` with text either side."""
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
    for the C step, which made them int codes.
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


# The cells the three chains recurse through, one a chain: the count, the cohort's share
# and the waived share.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_at", "cohort_frac", "wop_waived_frac"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path):
    """No cell a cold call's deepest path holds more than once builds text
    (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, and ``mort_rate_at_age``,
    which names an age outside the table, each held once at a chain's foot.  On a model
    just read, at the longest cover of each term shape, issued now (:func:`_longest_rows`),
    each of :data:`CHAIN_HEADS` is called cold in the last month, under modelx's stack
    trace, with :data:`SWITCHED_ON` set, and the cells on the stack at its deepest point
    are counted.  A cell held there twice or more is one a chain recurses through; none of
    them may build text anywhere in its formula, at a raise, in an error branch or into a
    local, a string constant among it, nor raise other than one exception on one string
    constant (:func:`_text_faults`): the frame holds a message's code whether or not its
    branch runs.  This is uklib's test whole, the half that refuses every string constant
    among it, which waited for the C step, which made the timings and kinds int codes.
    :data:`CHAIN_CELLS` must be among the cells checked, or the test would check less than
    it says.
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
                assert len(stack) > last, (label, cell, len(stack))
                held = {name for name in stack if stack.count(name) > 1}
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, held "
                                     f"{stack.count(name)} times on the deepest path, "
                                     f"builds text: {faults}")
            finally:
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
    """The count leaves month t by its deaths, lapses and declines, and gains its
    reinstatements.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the three outflows of month ``t`` less its
    reinstatements, to 1e-12.  The count carried into ``t = proj_len()`` is the survivors
    whose cover expires, S's ``pols_if(proj_len())``, and so the step from the last row
    closes too.  And the count carried into the next month is exactly the end-of-month
    count, ``pols_if_at(t, "AFT_DECR")``, plus the month's reinstatements, one sum in one
    order.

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
            out = p.pols_death(t) + p.pols_lapse(t) + p.pols_decline(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out - p.pols_reinstate(t), abs=1e-12), (
                point_id, t)
            assert p.pols_if_at(t, aft) + p.pols_reinstate(t) == p.pols_if_at(
                t + 1, bef_nb), (point_id, t)
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)
                   + pols["pols_reinstate"]).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


def test_result_pols_is_s_report_with_the_new_business_beside_it(sec_model, s_model):
    """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

    T1 skips the report as a whole, because its frame has a column S's lacks (the spec's
    exempt), so it is compared here, on every twin, issued at the valuation date.  Every
    column S's report has agrees, to 1e-9 with no absolute floor, frames ending together,
    and ``pols_new_biz`` holds the count in the issue month and 0 in every other.  The
    counts and rates carry no inflation, so the shipped assumptions serve.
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


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 in the months before each renewal.  Measured at M1,
# under the switches, point 1's net_cf of -0.0256 at t = 293 moves by 3.5e-12 of itself,
# 2.8e-16 of the column's largest magnitude; no other counted cell moves past 1e-12 of
# itself.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`, the
    復活 pool's lives counted, ``lapse_pool_init``, with it and its lives per policy issued,
    ``lapse_pool_frac_init``, left alone, are each read with :data:`SWITCHED_ON` set before
    either computes anything: the switches that ship off, at the splice's values, so that
    every flow is nonzero on some point, the selective-lapse loading reads the cohort's
    share and the commission at 更新 falls.  On every point ``result_cf`` and the counts of
    ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``jp_sec_support``'s module docstring).  ``result_pols``'s rates, term index
    and premiums are the committed table's exactly.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the committed table's point cached,
    :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its largest magnitude on the point, where it
    crosses 0: the count at each timing, the pool's expiries and the claims of each kind,
    which no report shows, among them, and the residuals, a rounding about 0 on that many
    policies, to the residuals' floor of 1e-9.  And every cell outside :data:`COUNTED` (the
    premium of each term, the waived share, the cohort's share and its pool, the pool per
    policy issued, the loading and every rate, both clocks, the flags) agrees bit for bit at
    every argument that sweep cached.  So a flow that dropped the count, or read it as whole
    policies, which a table of counts of 1 hides from every comparison with S and a count
    doubled hides here, fails, and so does a cohort's share taken as the count over the
    point's count: JPLIB-SEC-PLAN.md §6.1's
    ``cohort_frac_init * pols_if(t) / policy_count()``, written left to right, moves the
    mortality it loads by an ulp in 1,426 of the committed points' 5,940 months here
    (USLIB-SEC-PLAN.md §5.2, T4, precised at M11).

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    # The pool's lives per policy issued go back as the committed file writes them, text
    # for text, so that the scaled copy reads the very floats the committed table reads.
    pool = pd.read_csv(model_path(SEC).parent / POOL, dtype={"lapse_pool_frac_init": str})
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
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        scaled.close()
        base.close()
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_million_policies(tmp_path, grid):
    """The count checks scale their tolerances with the count, and close at 1e6.

    A residual is rounding on that many lives, so ``check_pols_roll_fwd``,
    ``check_lapse_pool`` and ``check_pols_payer`` hold theirs to ``roll_fwd_tol``, 1e-12,
    times ``max(policy_count() + pols_lapse_pool(t_entry()), 1)``, the policies in force
    and the lapses the pool holds at the valuation instant, and ``check_net_cf`` to
    ``cash_tol``, 1e-8, times the same, where ``Term_JP_S``'s tolerances are absolute: at
    the counts the other tests use, one policy or less, the two are one.  So every committed
    point is projected from a copy where each counts a million policies, its pool's lives
    counted with them: every check closes on each, and on some point the largest residual
    of each of the four exceeds its unscaled tolerance, so the scaling is
    what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).  The premium-level check
    holds a per-policy amount, and keeps ``Term_JP_S``'s tolerance.  The default run takes
    :data:`CORE_POINTS`, and the full grid the other committed points, each set showing
    every scaling at work.
    """
    table, pool = _committed(), _committed_pool()
    per_policy = (1e6 / table["policy_count"]).reindex(pool["point_id"]).to_numpy()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e6), pool.assign(
        lapse_pool_init=pool["lapse_pool_init"] * per_policy)), name=_name("million"))
    unscaled = {"check_pols_roll_fwd_resid": 1e-12, "check_lapse_pool_resid": 1e-12,
                "check_pols_payer_resid": 1e-12, "check_net_cf_resid": 1e-8}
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
            _release(model, key)
    finally:
        model.close()
    assert past == set(unscaled), past


# The variant every module is on, the waiver and living needs among them, whose count-0 row
# the tolerance test reads: each residual it has then rounds on the pool's lives.
POOL_AT_0_POINT = 10


def test_the_count_checks_close_on_a_pool_carried_at_a_count_of_0(tmp_path):
    """The count checks' tolerances scale with the lives the pool holds, where the counts
    part (§4, *Settled by WholeLife's E step*; the review's finding 3).

    A point counting no policy in force carries its pool, and the residuals of the count,
    the pool, the payers and the cash flows then round on the pool's lives, taken back into
    the count, where ``max(policy_count(), 1)`` is 1.  So each check's tolerance is scaled
    by the lives on the books at the valuation instant, the policies in force and the
    pool's, ``policy_count() + pols_lapse_pool(t_entry())``.  The variant of
    :data:`POOL_AT_0_POINT`, every module on, the waiver and living needs among them, is
    restated at S's month 1 as the count-0 test's row is (:func:`_counting_none`), its
    pool's lives multiplied by a million and its count left at 0, and read under
    :data:`SPLICED_REFS` on that table: every check closes, and each of the four residuals
    the scale serves, the count's, the pool's, the payers' and the cash flow statement's,
    exceeds its unscaled tolerance, ``roll_fwd_tol``, 1e-12, or ``cash_tol``, 1e-8, so the
    pool's lives in each scale are what close it.
    """
    s, rows, pool = _counting_none(tmp_path / "s", POOL_AT_0_POINT, (1,))
    s.close()
    row = rows[rows["source_mth"] == 1]
    label = row["point_id"].iloc[0]
    held = pool[pool["point_id"] == label]
    model = mx.read_model(_sec_inputs(tmp_path / "sec", row, held.assign(
        lapse_pool_init=1e6 * held["lapse_pool_init"]), LAPSE_YEAR_1_AT_1),
        name=_name("pool_at_0"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(model.Projection, ref, value)
        p = _point(model, label)
        assert p.policy_count() == 0.0 and p.pols_lapse_pool(0) > 1e5
        for check in ("check_pols_roll_fwd", "check_lapse_pool", "check_pols_payer",
                      "check_prem_level", "check_net_cf"):
            assert p.cells[check]() is True, check
        for resid, tol in (("check_pols_roll_fwd_resid", p.roll_fwd_tol),
                           ("check_lapse_pool_resid", p.roll_fwd_tol),
                           ("check_pols_payer_resid", p.roll_fwd_tol),
                           ("check_net_cf_resid", p.cash_tol)):
            assert max(abs(p.cells[resid](t)) for t in range(p.proj_len())) > tol, resid
    finally:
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
# point_ids are the committed table's: 1 to 9 the twins of S's points; 10, the anchor cell
# at 130, in its second term, its premium carried; 11, the anchor cell at 120, a renewal at
# t = 0; 12, the waiver point at 64, a share waived; 13, the reinstatement point at 125;
# 14, the truncated point at 485; 15, the oldest 歳満了 point at 170; 16, the current_term
# point at 60; 17, the anchor cell in its last month; 18, the waiver point issued 13 months
# on.  A {file} in a message is the table's filename: every case is read by one model, from
# a file of its own (the malformed fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _premium_where(rule):
    return (f"{{file}}: premium_mth_pp_init must be a whole number of yen, above 0, on a "
            f"point in force whose term under way began before the valuation month; it is "
            f"not at point_id {rule}")


def _expiry(points):
    return (f"{{file}}: expiry_age must be 60, 65, 70 or 80 on a sai point; it is not at "
            f"point_id {points}")


def _premium_blank(points):
    return (f"{{file}}: premium_mth_pp_init must be blank where no term under way began "
            f"before the valuation month, whose premium is today's scale; it is not at "
            f"point_id {points}")


MALFORMED = [
    ("a negative count", _set("policy_count", [10], -0.1),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [10]"),
    ("a count one float below 0", _set("policy_count", [11], math.nextafter(0.0, -1.0)),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [11]"),
    ("a blank count", _set("policy_count", [11], float("nan")),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [11]"),
    ("two bad counts", _set("policy_count", [10, 12], -1.0),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [10, 12]"),
    ("a text count", _set("policy_count", [13], "abc"),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [13]"),
    ("an infinite count", _set("policy_count", [13], float("inf")),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [13]"),
    ("a fractional duration", _set("duration_mth", [10], 130.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [10]"),
    ("a blank duration", _set("duration_mth", [18], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [18]"),
    ("a text duration", _set("duration_mth", [12], "x64"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 12], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10, 12]"),
    ("issued beyond the horizon", _set("duration_mth", [18], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [18]"),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "sex", "issue_age",
                     "term_type", "term_y", "expiry_age", "renew_ceiling", "sum_assured",
                     "premium_mode", "living_needs", "wop", "reinstatement",
                     "contract_boundary")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[10]].assign(policy_id="JP-TL-9099")]),
     "{file}: point_id [10] appears more than once"),
    # Term_JP_S reads each flag with bool(), which reads a blank, NaN, as True and any
    # text, "0" among it, as True too.
    ("a blank flag", _set("wop", [3], float("nan")),
     "{file}: wop must be 0 or 1; it is not at point_id [3]"),
    ("a flag written yes", _set("living_needs", [2], "yes"),
     "{file}: living_needs must be 0 or 1; it is not at point_id [2]"),
    ("a flag of 2", _set("reinstatement", [1], 2),
     "{file}: reinstatement must be 0 or 1; it is not at point_id [1]"),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    ("an unknown term shape", _set("term_type", [3], "both"),
     "{file}: term_type must be nen or sai; it is not at point_id [3]"),
    ("an unknown premium mode", _set("premium_mode", [4], "quarterly"),
     "{file}: premium_mode must be monthly or semiannual or annual; it is not at point_id "
     "[4]"),
    ("an unknown contract boundary", _set("contract_boundary", [5], "renewal"),
     "{file}: contract_boundary must be ceiling or current_term; it is not at point_id [5]"),
    ("a blank issue age", _set("issue_age", [1], float("nan")),
     "{file}: issue_age must be a finite number; it is not at point_id [1]"),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     "{file}: issue_age must be a finite number; it is not at point_id [2]"),
    ("a text issue age", _set("issue_age", [3], "x40"),
     "{file}: issue_age must be a finite number; it is not at point_id [3]"),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age or a term of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("issue_age", [1], 1e19),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    ("a blank renewal ceiling", _set("renew_ceiling", [4], float("nan")),
     "{file}: renew_ceiling must be a finite number; it is not at point_id [4]"),
    ("a renewal ceiling of 2**53", _set("renew_ceiling", [4], 2.0 ** 53),
     "{file}: renew_ceiling must be below 2**53 in size; it is not at point_id [4]"),
    ("a blank term on a nen point", _set("term_y", [1], float("nan")),
     "{file}: term_y must be a finite number on a nen point; it is not at point_id [1]"),
    ("a term of 2**53 years on a nen point", _set("term_y", [7], 2.0 ** 53),
     "{file}: term_y must be below 2**53 in size on a nen point; it is not at point_id [7]"),
    ("a blank expiry on a sai point", _set("expiry_age", [3], float("nan")),
     "{file}: expiry_age must be a finite number on a sai point; it is not at point_id [3]"),
    ("an expiry of 2**53 on a sai point", _set("expiry_age", [9], 2.0 ** 53),
     "{file}: expiry_age must be below 2**53 in size on a sai point; it is not at point_id "
     "[9]"),
    ("a negative sum assured", _set("sum_assured", [1], -1.0),
     "{file}: sum_assured must be a number above 0; it is not at point_id [1]"),
    ("a sum assured of 0", _set("sum_assured", [2], 0.0),
     "{file}: sum_assured must be a number above 0; it is not at point_id [2]"),
    ("a text sum assured", _set("sum_assured", [9], "30m"),
     "{file}: sum_assured must be a number above 0; it is not at point_id [9]"),
    # The contract writes a 歳満了 expiry of 60, 65, 70 or 80 alone (product-spec.md), a
    # menu Data holds as it holds a code: point 6 is 歳満了 45 to 60, point 3 40 to 65 and
    # point 9 65 to 80.  The set comes before the issue age, which 40 at 40 fails after it.
    ("a sai expiry of 59", _set("expiry_age", [6], 59), _expiry([6])),
    ("a sai expiry of 61", _set("expiry_age", [6], 61), _expiry([6])),
    ("a sai expiry of 75", _set("expiry_age", [3], 75), _expiry([3])),
    ("a sai expiry of 81", _set("expiry_age", [9], 81), _expiry([9])),
    ("a sai expiry of 60.5", _set("expiry_age", [6], 60.5), _expiry([6])),
    ("a sai expiry at the issue age", _set("expiry_age", [3], 40), _expiry([3])),
    ("a sai expiry of 65 at an issue age of 65", _set("expiry_age", [9], 65),
     "{file}: expiry_age must be above issue_age on a sai point; it is not at point_id [9]"),
    ("a nen ceiling below the issue age", _set("renew_ceiling", [7], 45),
     "{file}: renew_ceiling must be above issue_age on a nen point; it is not at point_id "
     "[7]"),
    ("a negative waived share", _set("wop_waived_frac_init", [12], -0.1),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[12]"),
    ("a waived share one float below 0",
     _set("wop_waived_frac_init", [12], math.nextafter(0.0, -1.0)),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[12]"),
    ("a waived share one float past 1",
     _set("wop_waived_frac_init", [12], math.nextafter(1.0, 2.0)),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[12]"),
    ("an infinite waived share", _set("wop_waived_frac_init", [12], float("inf")),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[12]"),
    ("a waived share past 1", _set("wop_waived_frac_init", [12], 1.5),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[12]"),
    ("a text waived share", _set("wop_waived_frac_init", [12], "x"),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[12]"),
    ("a negative cohort's share", _set("cohort_frac_init", [10], -0.1),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [10]"),
    ("a cohort's share past 1", _set("cohort_frac_init", [13], 1.01),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [13]"),
    ("a cohort's share one float below 0",
     _set("cohort_frac_init", [10], math.nextafter(0.0, -1.0)),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [10]"),
    ("a cohort's share one float past 1",
     _set("cohort_frac_init", [13], math.nextafter(1.0, 2.0)),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [13]"),
    ("an infinite cohort's share", _set("cohort_frac_init", [13], float("inf")),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [13]"),
    ("a blank cohort's share", _set("cohort_frac_init", [14], float("nan")),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [14]"),
    ("a waived share on new business", _set("wop_waived_frac_init", [7], 0.01),
     "{file}: wop_waived_frac_init must be 0 on a policy not yet in force, duration_mth 0 "
     "or less; it is not at point_id [7]"),
    ("a cohort's share below 1 on new business", _set("cohort_frac_init", [1], 0.9),
     "{file}: cohort_frac_init must be 1 on a policy not yet in force, duration_mth 0 or "
     "less; it is not at point_id [1]"),
    ("a cohort's share below 1 on future business", _set("cohort_frac_init", [18], 0.9),
     "{file}: cohort_frac_init must be 1 on a policy not yet in force, duration_mth 0 or "
     "less; it is not at point_id [18]"),
    ("a waived share without the waiver", _set("wop_waived_frac_init", [10], 0.01),
     "{file}: wop_waived_frac_init must be 0 unless the waiver module is on; it is not at "
     "point_id [10]"),
    ("no premium where the term under way began before",
     _set("premium_mth_pp_init", [10], float("nan")), _premium_where([10])),
    ("a premium not in whole yen", _set("premium_mth_pp_init", [13], 321.5),
     _premium_where([13])),
    ("a negative premium", _set("premium_mth_pp_init", [14], -1.0), _premium_where([14])),
    # Every premium holds the ¥248 policy fee, and the decline at the end of the term under
    # way divides by this one: 0 would raise ZeroDivisionError there, unnamed.
    ("a premium of 0", _set("premium_mth_pp_init", [10], 0.0), _premium_where([10])),
    ("a text premium", _set("premium_mth_pp_init", [15], "58098 yen"),
     _premium_where([15])),
    ("an infinite premium", _set("premium_mth_pp_init", [16], float("inf")),
     _premium_where([16])),
    ("a premium on new business", _set("premium_mth_pp_init", [1], 974.0),
     _premium_blank([1])),
    ("a premium in a renewal month", _set("premium_mth_pp_init", [11], 1823.0),
     _premium_blank([11])),
    ("a premium on future business", _set("premium_mth_pp_init", [18], 2091.0),
     _premium_blank([18])),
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
        files[case] = f"malformed_{number:02d}_sec.csv"
        temp_inputs(root, model_path(SEC),
                    model_points=edit(_committed()).rename(index=relabel),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files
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
    the rows at fault by the labels the file gives them (the review's finding 4).
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message.format(file=files[case])))


# Each malformed pool is the committed one with one fault, on the committed table.  The
# lines are the file's, the header line 1: the committed pool holds each of points 10 to 17
# at lags 1 to 36, point 10's on lines 2 to 37, point 11's on 38 to 73, and so on, each
# point's lag k on line 2 + 36 (point - 10) + (k - 1).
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


MALFORMED_POOL = [
    *[(f"no {column} column", _lines(lambda t, c=column: t.drop(columns=c)),
       f"{POOL} has no {column} column")
      for column in ("point_id", "lag", "lapse_pool_init", "lapse_pool_frac_init")],
    ("a fractional point_id", _cell(0, "point_id", 10.5),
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
     f"{POOL}: point_id [99] on line [290] is no point of {TABLE}"),
    ("a lag twice", _extra(point_id=10, lag=3, lapse_pool_init=0.004),
     f"{POOL}: each point_id and lag must have one row; point_id 10 lag 3 is on line "
     f"[4, 290]"),
    ("a lag of 0", _cell(0, "lag", 0),
     f"{POOL}: lag must be from 1 to its point's duration_mth, the months since issue at "
     f"the valuation date; it is not on line [2]"),
    ("a lag before issue", _extra(point_id=16, lag=61, lapse_pool_init=0.0),
     f"{POOL}: lag must be from 1 to its point's duration_mth, the months since issue at "
     f"the valuation date; it is not on line [290]"),
    ("a lag of a point not yet in force", _extra(point_id=18, lag=1, lapse_pool_init=0.0),
     f"{POOL}: lag must be from 1 to its point's duration_mth, the months since issue at "
     f"the valuation date; it is not on line [290]"),
    ("a lag of a twin issued at the valuation date",
     _extra(point_id=1, lag=1, lapse_pool_init=0.0),
     f"{POOL}: lag must be from 1 to its point's duration_mth, the months since issue at "
     f"the valuation date; it is not on line [290]"),
    ("negative lives", _cell(4, "lapse_pool_init", -0.01),
     f"{POOL}: lapse_pool_init must be a number, zero or more; it is not on line [6]"),
    ("lives one float below 0", _cell(4, "lapse_pool_init", math.nextafter(0.0, -1.0)),
     f"{POOL}: lapse_pool_init must be a number, zero or more; it is not on line [6]"),
    ("blank lives", _cell(9, "lapse_pool_init", float("nan")),
     f"{POOL}: lapse_pool_init must be a number, zero or more; it is not on line [11]"),
    ("infinite lives", _cell(3, "lapse_pool_init", float("inf")),
     f"{POOL}: lapse_pool_init must be a number, zero or more; it is not on line [5]"),
    ("text lives", _cell(40, "lapse_pool_init", "many"),
     f"{POOL}: lapse_pool_init must be a number, zero or more; it is not on line [42]"),
    # The same lives per policy issued are a share of the issued cohort, held to 1 as the
    # cohort's share in force is: the float above 1 is refused, and 1 itself is read
    # (test_the_edges_of_the_in_force_interface_are_accepted).
    ("lives per policy issued one float past 1",
     _cell(5, "lapse_pool_frac_init", math.nextafter(1.0, 2.0)),
     f"{POOL}: lapse_pool_frac_init must be a number from 0 to 1; it is not on line [7]"),
    ("lives per policy issued one float below 0",
     _cell(6, "lapse_pool_frac_init", math.nextafter(0.0, -1.0)),
     f"{POOL}: lapse_pool_frac_init must be a number from 0 to 1; it is not on line [8]"),
    ("blank lives per policy issued", _cell(8, "lapse_pool_frac_init", float("nan")),
     f"{POOL}: lapse_pool_frac_init must be a number from 0 to 1; it is not on line [10]"),
    ("infinite lives per policy issued", _cell(10, "lapse_pool_frac_init", float("inf")),
     f"{POOL}: lapse_pool_frac_init must be a number from 0 to 1; it is not on line [12]"),
    ("text lives per policy issued", _cell(41, "lapse_pool_frac_init", "most"),
     f"{POOL}: lapse_pool_frac_init must be a number from 0 to 1; it is not on line [43]"),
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
        model.close()


def _pool_scaled(point, column, factor, lags=None):
    """An edit of the pool that multiplies ``column`` by ``factor`` on ``point``'s rows, at
    every lag or at ``lags``."""
    def edit(table):
        at = table["point_id"] == point
        if lags is not None:
            at &= table["lag"].isin(lags)
        table.loc[at, column] = table.loc[at, column] * factor
        return table
    return edit


ONE_COUNT = (f"{POOL}: lapse_pool_init must be lapse_pool_frac_init times one count issued "
             f"for each point, policy_count over cohort_frac_init where that share is above "
             f"0, to 1e-12; it is not on line {{lines}}")
COUNTS_NONE = _then(_set("policy_count", [10], 0.0), _set("cohort_frac_init", [10], 0.0))

# The pool's two columns, the lives counted and the same per policy issued, held to one
# count issued for each point (Data.lapse_pool's eighth rule), as (case, the table's edit,
# the pool's, the lines refused, or None where the pool is read).  The committed pool holds
# point 10's 36 lags on lines 2 to 37 and point 13's on 110 to 145, each point's count
# issued 1, S's.  Point 13's lives per policy issued doubled, each still a share from 0 to
# 1, would load mortality at a cohort's share 2.4% off its count's at t = 60 under the
# loading; a lag 3e-12 off is refused and 5e-13 off read, the tolerance's two sides; a
# count and its lives doubled together state a count issued of 2.  A point counting none,
# its share 0, states its count issued by its pool alone, the ratio at its largest lag.
POOL_ISSUED = [
    ("point 13's lives per policy issued doubled", None,
     _pool_scaled(13, "lapse_pool_frac_init", 2.0), list(range(110, 146))),
    ("a lag's lives counted 3e-12 above", None,
     _pool_scaled(10, "lapse_pool_init", 1.0 + 3e-12, lags=[5]), [6]),
    ("a lag's lives counted 5e-13 above", None,
     _pool_scaled(10, "lapse_pool_init", 1.0 + 5e-13, lags=[5]), None),
    ("a count and its lives doubled together",
     lambda t: t.assign(policy_count=t["policy_count"].where(t.index != 10,
                                                             2.0 * t["policy_count"])),
     _pool_scaled(10, "lapse_pool_init", 2.0), None),
    ("a point counting none, its two columns one count issued", COUNTS_NONE,
     lambda t: t, None),
    ("a point counting none, a lag's lives per policy issued halved", COUNTS_NONE,
     _pool_scaled(10, "lapse_pool_frac_init", 0.5, lags=[7]), [8]),
]


@pytest.mark.parametrize("case, edit, pool_edit, lines", POOL_ISSUED,
                         ids=[c[0] for c in POOL_ISSUED])
def test_the_pool_s_two_columns_hold_one_count_issued(tmp_path, case, edit, pool_edit,
                                                      lines):
    """The lives counted are the lives per policy issued times one count issued for each
    point, on every lag (the review's finding 2; §4, *Settled by WholeLife's E step*).

    The two columns describe the same lives, the count reading the first and the cohort's
    share the second.  ``Data.lapse_pool`` reads each of :data:`POOL_ISSUED`'s pools, or
    refuses it naming the lines whose two columns do not keep one count issued for their
    point, ``policy_count`` over ``cohort_frac_init`` where that share is above 0, to
    1e-12, and a projection of a point refuses it too.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), _lines(pool_edit))
    try:
        if lines is None:
            model.Data.lapse_pool()
            assert _point(model, 10).check_lapse_pool()
        else:
            _refused(model.Data.lapse_pool, ONE_COUNT.format(lines=lines))
            _refused(_point(model, 1).result_cf, ONE_COUNT.format(lines=lines))
    finally:
        model.close()


# Each horizon the horizon test sets, as (horizon, what modelx does): None, the committed
# table read; or the refusal's kind, "later" the future point issued past it, "no future"
# the future point at 0, and "negative", "not finite" and "not whole" the horizon itself.
# The compiled refusal test sends each refused horizon the compiled model holds as set
# (_held_compiled), and UNHELD holds each other.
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
    and at minus infinity raising ``OverflowError`` from the message's ``int()``, as the W1
    probe found (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints it.
    And one that is not a whole number of months is refused by name, printed as a float,
    before its sign is read: 12.5, which the compiled model holds as 12, and -0.5, which it
    holds as 0 (:data:`UNHELD`; JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).
    Setting the Reference clears the table, so each value is read afresh.  The horizons are
    :data:`HORIZONS`, which the compiled refusal test reads too.
    """
    future = _label(_committed(), "future", 7, -13)
    later = (f"{TABLE}: duration_mth must be -12 or more, a policy issued at most 12 months "
             f"after the valuation date; it is not at point_id [{future}]")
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

    The anchor cell in its last covered month is moved on to ``duration_mth`` 600, the
    month its cover at the ceiling ends.  That is a rule of the product, not of the table:
    it needs the frame the point's own columns and its contract boundary give, read where
    the frame is defined, so the table reads, and the point is refused on its first
    projection, rather than projecting nothing.  A loop over the block would meet the point
    only when it reached it, after projecting the points before it, so ``run_sec.py
    --block``, run beside the table, asks every point for its frame first: it fails naming
    the point, and prints nothing before.  Policy month 600 would be a term's first month,
    whose premium is today's scale, so the premium the row carries is blanked with the move,
    as ``Data`` asks.
    """
    moved = _label(_committed(), "derived", 1, 599)
    model = _read_edited(tmp_path, _then(_set("duration_mth", [moved], 600),
                                         _set("premium_mth_pp_init", [moved], float("nan"))))
    message = (f"point_id {moved}: duration_mth 600 is at or past the end of cover, policy "
               f"month 600")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, moved).result_cf, message)
    finally:
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert message in done.stderr.decode(errors="replace")


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an age and a term as
# Term_JP_S does, so each reads.  product-spec.md writes issue ages from 20 to 65, a 年満了
# term of 10 years renewing to a ceiling of 80, and 歳満了 expiries from 60 to 80, and the
# compiled caches will be sized from them; each bound is refused just inside it here, and
# accepted at it in the edges test.  And each bound, moved past a committed twin, refuses
# it, which at the shipped bound projects its frame: the Reference is what refuses it.
# Point 1 is the anchor cell, issued at 30, 年満了 10 years to 80; point 4, 35 to 80; point 9,
# 歳満了 65 to 80.  A 歳満了 expiry off the contract's menu is Data's, in MALFORMED.
NOT_ISSUED = [
    ("an issue age of 19", _set("issue_age", [1], 19), {}, 1,
     "point_id 1: the issue age, 19, is outside issue_age_min to issue_age_max, 20 to 65",
     None),
    ("an issue age of 66", _set("issue_age", [9], 66), {}, 9,
     "point_id 9: the issue age, 66, is outside issue_age_min to issue_age_max, 20 to 65",
     None),
    ("an issue age below a bound raised to 31", None, {"issue_age_min": 31}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 65",
     600),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 9,
     "point_id 9: the issue age, 65, is outside issue_age_min to issue_age_max, 20 to 64",
     180),
    ("a nen term of 9 years", _set("term_y", [1], 9), {}, 1,
     "point_id 1: the term, 9 years, is below term_y_min, 10", None),
    ("a nen term below a bound raised to 11", None, {"term_y_min": 11}, 1,
     "point_id 1: the term, 10 years, is below term_y_min, 11", 600),
    ("a nen term of 15 years", _set("term_y", [1], 15), {}, 1,
     "point_id 1: the term, 15 years, is above term_y_max, 10", None),
    ("a nen term of 37 years", _set("term_y", [4], 37), {}, 4,
     "point_id 4: the term, 37 years, is above term_y_max, 10", None),
    ("a nen term above a bound lowered to 9", None, {"term_y_max": 9}, 1,
     "point_id 1: the term, 10 years, is above term_y_max, 9", 600),
    ("a ceiling of 81", _set("renew_ceiling", [1], 81), {}, 1,
     "point_id 1: the renewal ceiling, attained age 81, is above renew_ceiling_max, 80",
     None),
    ("a ceiling above a bound lowered to 79", None, {"renew_ceiling_max": 79}, 1,
     "point_id 1: the renewal ceiling, attained age 80, is above renew_ceiling_max, 79",
     600),
    # Each bound written as a float too, as it ships, which a message prints as an int
    # either way: a refusal printing a bound as set would print 31.0 here, and 31 above.
    ("an issue age below a bound raised to 31, written as a float", None,
     {"issue_age_min": 31.0}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 65",
     600),
    ("an issue age above a bound lowered to 64, written as a float", None,
     {"issue_age_max": 64.0}, 9,
     "point_id 9: the issue age, 65, is outside issue_age_min to issue_age_max, 20 to 64",
     180),
    ("a nen term below a bound raised to 11, written as a float", None,
     {"term_y_min": 11.0}, 1,
     "point_id 1: the term, 10 years, is below term_y_min, 11", 600),
    ("a nen term above a bound lowered to 9, written as a float", None,
     {"term_y_max": 9.0}, 1,
     "point_id 1: the term, 10 years, is above term_y_max, 9", 600),
    ("a ceiling above a bound lowered to 79, written as a float", None,
     {"renew_ceiling_max": 79.0}, 1,
     "point_id 1: the renewal ceiling, attained age 80, is above renew_ceiling_max, 79",
     600),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.1).

    ``Term_JP_S`` projects any age and term its tables hold, and an issue age of 85 or a
    歳満了 expiry at the issue age as an empty frame whose checks pass vacuously, a term of
    0 as ``ZeroDivisionError`` and a ceiling of 85 as ``KeyError``.  The contract does not
    write them, and the compiled model's caches will be sized from the contract: a frame of
    at most 60 years and the horizon, at most six terms, attained ages to 80.  So the frame
    refuses such a point, naming it, as it refuses a point past its cover, and every report
    with it (:data:`NOT_ISSUED`): each value just past a bound, and each bound moved past a
    committed twin, which projects at the shipped bound, on a model read afresh.  A bound
    off by one, or a refusal lost, lets a point through.  The table reads either way.
    Each message is asserted whole, so that a bound printed as set, ``64.0`` where the
    message ends ``64``, fails, as a substring would not (JPLIB-SEC-PLAN.md §4).  Every
    Reference is set on a model just read, before its projection computes anything (K7).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        model.close()
    if frame is not None:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert len(_point(shipped, point).result_cf()) == frame
        finally:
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
            f"{lags}, min(reinstate_window_m(), duration_mth), lags 1 to {lags}")


# What proj_len() refuses of a point's pool, as (case, the pool's edit, the References
# set, the point, the message).  The committed points in force each hold 36 lags, the
# window's months, in force 60 months or more.  A point's lags are a rule of the product,
# since the window is a Reference: so a window lengthened or shortened refuses a pool Data
# accepts.  The count and the last lag are each checked: a pool with no row is refused by
# its count, and one with lags 1 to 35 and 37, as many lags as it should hold, by its last.
# The window is a float, 3.0, as the compiled model holds it, so that one that is not a
# whole number of years, 2.5 or -0.5, is refused as set in both engines, the message
# printing it as the float it is; a whole number written as an int, 4, reads as 4.0.  Its
# domain is held at its edges (§4, *Settled by Medical's E step*): 0 years passes the
# window's rule and leaves the pool's, a point in force then holding no lag, and one float
# below 0 or past a whole number of years, NaN and infinity are refused as the window.
SHORT_POOL = [
    ("a point in force with no pool", _lines(lambda t: t[t["point_id"] != 10]), {}, 10,
     _short(10, 0, 0, 130, 36)),
    ("a pool with a gap, lags 1 to 35 and 37", _move_lag(10, 36, 37), {}, 10,
     _short(10, 36, 37, 130, 36)),
    ("a full pool missing a lag", _drop_lag(10, 3), {}, 10, _short(10, 35, 36, 130, 36)),
    ("a full pool missing its last lag", _drop_lag(16, 36), {}, 16,
     _short(16, 35, 35, 60, 36)),
    ("a window lengthened to 4 years", lambda t: t, {"reinstate_window": 4}, 10,
     _short(10, 36, 36, 130, 48)),
    ("a window shortened to 2 years", lambda t: t, {"reinstate_window": 2}, 10,
     _short(10, 36, 36, 130, 24)),
    ("a window lengthened past the months in force", lambda t: t, {"reinstate_window": 6},
     16, _short(16, 36, 36, 60, 60)),
    ("a negative window", lambda t: t, {"reinstate_window": -1}, 10,
     "point_id 10: reinstate_window must be a whole number of years, 0 or more, not -1.0"),
    ("a window of 2.5 years", lambda t: t, {"reinstate_window": 2.5}, 10,
     "point_id 10: reinstate_window must be a whole number of years, 0 or more, not 2.5"),
    ("a window of -0.5 years", lambda t: t, {"reinstate_window": -0.5}, 10,
     "point_id 10: reinstate_window must be a whole number of years, 0 or more, not -0.5"),
    ("a window of 0 years", lambda t: t, {"reinstate_window": 0.0}, 10,
     _short(10, 36, 36, 130, 0)),
    ("a window one float below 0", lambda t: t,
     {"reinstate_window": math.nextafter(0.0, -1.0)}, 10,
     "point_id 10: reinstate_window must be a whole number of years, 0 or more, not "
     "-5e-324"),
    ("a window one float past 3 years", lambda t: t,
     {"reinstate_window": math.nextafter(3.0, 4.0)}, 10,
     "point_id 10: reinstate_window must be a whole number of years, 0 or more, not "
     "3.0000000000000004"),
    ("a NaN window", lambda t: t, {"reinstate_window": math.nan}, 10,
     "point_id 10: reinstate_window must be a whole number of years, 0 or more, not nan"),
    ("an infinite window", lambda t: t, {"reinstate_window": math.inf}, 10,
     "point_id 10: reinstate_window must be a whole number of years, 0 or more, not inf"),
    ("a window lengthened to 4 years, written as a float", lambda t: t,
     {"reinstate_window": 4.0}, 10, _short(10, 36, 36, 130, 48)),
]


@pytest.mark.parametrize("case, edit, refs, point, message", SHORT_POOL,
                         ids=[c[0] for c in SHORT_POOL])
def test_a_pool_the_frame_does_not_read_whole_is_refused_by_proj_len(
        tmp_path, case, edit, refs, point, message):
    """``proj_len()`` refuses a point in force whose pool is not exactly its lags (§6.1).

    A point in force reads its pool at every lag from 1 to ``min(reinstate_window_m(),
    duration_mth)`` in the frame's first months, and a sparse companion would read as a
    ``KeyError`` there, naming nothing.  So the frame refuses it first, naming the point,
    the lags held and the last held, and so does every report and the pool's accessor,
    which asks the frame first, the pool's two accessors (:data:`SHORT_POOL`).  ``Data``
    reads the companion either way.
    """
    model = _read_edited(tmp_path, lambda t: t, edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        model.Data.lapse_pool()
        p = _point(model, point)
        _refused(p.result_cf, message)
        _refused(lambda: p.lapse_pool_init(1), message)
        _refused(lambda: p.lapse_pool_frac_init(1), message)
    finally:
        model.close()


# A living-needs point the contract would not accelerate whole, or would bar where the
# clause does not, as (case, the table's edit, the References set, the point, the message,
# or None for one that projects).  Point 6 is 歳満了 45 to 60 with living needs, 3,000,000;
# point 9 歳満了 65 to 80, 30,000,000, exactly ln_cap; point 5 the anchor cell under
# current_term.
LIVING_NEEDS = [
    ("a sum assured above ln_cap", _set("sum_assured", [6], 31000000.0), {}, 6,
     "point_id 6: the sum assured, 31000000.0, exceeds ln_cap, 30000000.0: a partial "
     "acceleration, which leaves a reduced contract in force at a reduced premium, is out "
     "of scope"),
    ("ln_cap lowered below the sum assured", None, {"ln_cap": 29000000.0}, 9,
     "point_id 9: the sum assured, 30000000.0, exceeds ln_cap, 29000000.0: a partial "
     "acceleration, which leaves a reduced contract in force at a reduced premium, is out "
     "of scope"),
    ("ln_cap lowered below the sum assured, written as an int", None,
     {"ln_cap": 29000000}, 9,
     "point_id 9: the sum assured, 30000000.0, exceeds ln_cap, 29000000.0: a partial "
     "acceleration, which leaves a reduced contract in force at a reduced premium, is out "
     "of scope"),
    ("the sum assured exactly at ln_cap", None, {}, 9, None),
    ("living needs on a nen point under current_term", _set("living_needs", [5], 1), {}, 5,
     "point_id 5: living needs on a nen point under current_term would bar the last "
     "twelve months of a term the contract renews; the clause bars only the year before a "
     "non-renewable expiry"),
    ("living needs on a sai point under current_term",
     _set("contract_boundary", [6], "current_term"), {}, 6, None),
]


@pytest.mark.parametrize("case, edit, refs, point, message", LIVING_NEEDS,
                         ids=[c[0] for c in LIVING_NEEDS])
def test_a_living_needs_point_the_clause_does_not_fit_is_refused_by_proj_len(
        tmp_path, case, edit, refs, point, message):
    """``proj_len()`` refuses a living-needs point the clause cannot be applied to (§6.1).

    A sum assured above ``ln_cap`` would be accelerated in part, a second transition out
    of scope, which ``Term_JP_S`` refuses only when ``ln_amount()`` is first reached; here
    the frame refuses it up front, and at ``ln_cap`` exactly the cap reduces nothing, a
    strict inequality, so point 9 projects.  And ``Term_JP_S`` bars the frame's last twelve
    months, which under ``current_term`` on a 年満了 point are the last year of a term the
    contract renews, barring an acceleration the clause allows: the frame refuses that
    combination, and accepts ``current_term`` on a 歳満了 point, whose one term is the
    frame (:data:`LIVING_NEEDS`).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, point)
        if message is None:
            assert len(p.result_cf()) == p.proj_len()
            assert not p.ln_available(p.proj_len() - 12) and p.ln_available(
                p.proj_len() - 13)
        else:
            _refused(p.result_cf, message)
    finally:
        model.close()


# Each module's annual rate, and each 年満了 decline's share, at the edges of its domain, as
# (case, the Reference, its value, the points it is read on, what the model does):
# "accepted", every such point projected and the twin of the S point that reads it S's in
# every cell; "refused", proj_len() refusing the Reference on every such point.  Each is
# one Reference with no factor, which Term_JP_S leaves uncapped, so that past 1 its monthly
# rate, 1 - (1 - r)^(1/12), is complex there, and below 0 negative; a decline's share past
# 1 takes more lives than are left: 0 and 1 are in the range, the float next outside each
# is not.  A rate written as an int, which the compiled model will hold as a float, is
# refused in the same words.  NaN and the infinities are refused on every point, whether
# it reads the Reference or not (NONFINITE_DOMAINS): decline_max is the cap's bound,
# written second, min(decline_base x jump^beta, decline_max), so a NaN there would be lost
# without a word, the cap reading as absent (min(x, nan) is x), and an infinity would cap
# nothing.
MODULE_RATES = [
    *[(f"{ref} at {case}", ref, value, module, outcome)
      for ref, module in (("wop_inc_rate", "wop"), ("wop_rec_rate", "wop"),
                          ("reinstate_rate", "reinstatement"),
                          ("ln_take_up", "living_needs"))
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
          ("the int 2", 2, "refused"))],
    *[(f"{ref} at {case}", ref, value, "nen", outcome)
      for ref in ("decline_base", "decline_max")
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
          ("the int 2", 2, "refused"))],
]

# The S point whose twin each module's rate is compared on.
MODULE_TWIN = {"wop": 7, "reinstatement": 8, "living_needs": 6, "nen": 1}


@pytest.mark.parametrize("case, ref, value, module, outcome", MODULE_RATES,
                         ids=[c[0] for c in MODULE_RATES])
def test_a_module_rate_outside_its_domain_is_refused(case, ref, value, module, outcome):
    """A module's rate outside 0 to 1 is refused on the points that read it, and inside it
    every such point projects (§6.1, T5).

    ``wop_inc_rate``, ``wop_rec_rate``, ``reinstate_rate`` and ``ln_take_up`` are each one
    Reference, with no factor and no annual-rate cell, so the caps never reached them and
    ``Term_JP_S`` leaves them uncapped: past 1, the monthly rate of each of the first three
    is complex there, below 0 negative, and a take-up below 0 or past 1 pays a death claim
    past the sum assured or a negative one.  ``decline_base`` and ``decline_max`` are
    shares of the survivors.  This model keeps S's formulas, and its frame refuses such a
    value on every point whose module reads it, naming the point and the Reference; the
    float next outside either edge is refused, and so is the int 2, which the message
    prints as the float the compiled model holds (§4, *Settled by IncomeTerm's C step*);
    NaN and the infinities are refused on every point (:data:`NONFINITE_DOMAINS`).  Inside
    it, at 0 and 1, the frame refuses no such point, and the twin of S's point is S's in
    every cell (:data:`MODULE_RATES`).  A point without the module reads none of them, and
    its frame takes whatever finite numbers they are.  The value is set in both models as
    each is read, before either computes anything, the form that runs compiled unchanged
    (K7).
    """
    sec = mx.read_model(model_path(SEC), name=_name("rates"))
    s = mx.read_model(model_path(TWIN), name=_name("rates_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        if module == "nen":
            reads = [label for label in table.index if table.at[label, "term_type"] == "nen"]
        else:
            reads = [label for label in table.index if table.at[label, module] == 1]
        others = [label for label in table.index if label not in reads]
        assert reads and others
        if outcome == "refused":
            for label in reads:
                _refused(_point(sec, label).result_cf,
                         f"point_id {label}: {ref} must be a number from 0 to 1, "
                         f"not {float(value)}")
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, MODULE_TWIN[module])
            _sweep_s(s_proj)
            twin = _label(table, "twin", MODULE_TWIN[module], 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        assert _point(sec, others[0]).proj_len() > 0
    finally:
        sec.close()
        s.close()


# The References every point reads, and those a module's points read, refused by name on
# every point, first in the frame, at each value the W1 probe found read as another, a
# check vacuous at, or a refusal unformable at (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*; the probe in the step's record), as (case, the
# Reference, the value, the message after the point's label).  A contract bound, which
# only refusals read, not finite, at NaN bounding nothing and at an infinity bounding
# nothing or its refusal's int() raising OverflowError, or not a whole number; a tolerance
# not finite, at infinity passing every check and at NaN or minus infinity failing each;
# the age-basis shift's flag other than 0 or 1, which `not` reads as on; an infinity of the
# five a cap, a floor or the commission's <= 0.0 absorbs, NaN in each staying accepted, the
# cap and NaN-input tests' route (HELD_NONFINITE); and ln_cap and the module References
# whose ranges the points that read them refuse, not finite, on every point.  The compiled
# model holds each bound as an int, and raises as it is set or truncates (UNHELD); the
# rest are doubles, which the compiled refusal test takes.  Data's horizon not finite is
# Data's, in the horizon's own test.
_BOUNDS = ("issue_age_min", "issue_age_max", "term_y_min", "term_y_max", "renew_ceiling_max")
_INFINITE_ONLY = ("mort_be_factor", "sel_lapse_lambda", "sel_lapse_ref", "decline_beta",
                  "comm_new_term_rate")
_FINITE = ("roll_fwd_tol", "cash_tol", "ln_cap", "ln_take_up", "wop_inc_rate",
           "wop_rec_rate", "reinstate_rate", "decline_base", "decline_max")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip(_BOUNDS, (20.5, 64.5, 10.5, 10.5, 79.5))],
    *[(f"{ref} at {name}", ref, value,
       f"{ref} must be a finite number or NaN, not {float(value)}")
      for ref in _INFINITE_ONLY for name, value in _VALUES[1:]],
    *[(f"mort_age_shift at {name}", "mort_age_shift", value,
       f"mort_age_shift must be 0 or 1, not {float(value)}")
      for name, value in (*_VALUES, ("2", 2.0), ("0.5", 0.5))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (J6): each bound at a value at which the probe found it bounding nothing,
# each tolerance at infinity, the value at which it was vacuous, each infinity-only
# Reference at infinity, which its cap or floor absorbed, the flag at NaN, which it read as
# on, and the rest at NaN, which only the points reading them refused.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity", "term_y_min at minus infinity",
    "term_y_max at NaN", "renew_ceiling_max at infinity", "roll_fwd_tol at infinity",
    "cash_tol at infinity", *[f"{ref} at NaN" for ref in _FINITE[2:]],
    *[f"{ref} at infinity" for ref in _INFINITE_ONLY], "mort_age_shift at NaN"})

# The checks, each refused under a tolerance the frame refuses.
CHECK_CELLS = ("check_pols_roll_fwd", "check_lapse_pool", "check_pols_payer",
               "check_prem_level", "check_net_cf")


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
    (:data:`NONFINITE_DOMAINS`), whether the point reads the Reference or not: the 歳満了
    points the 年満了 bounds and the decline, the points without a module its rates.  Under
    a tolerance each of the five checks of every point is refused with the same message,
    each reading ``proj_len()`` first, so that no check answers on a point whose reports
    are refused.  By default each Reference at one value (:data:`NONFINITE_CORE`), and every
    value with the full grid.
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
    finally:
        model.close()


# The values of the References every point reads, or a module's points read, that no
# point refuses, as (case, the Reference, the value, the committed points whose numbers it
# leaves as they are): NaN of the five whose infinities are refused, the mortality factor,
# the loading's two, the decline's elasticity and the commission at 更新, the route of the
# cap and NaN-input tests; and NaN and the infinities of the expense inflation, the three
# expenses, the initial and renewal commission rates and the living-needs discount rate
# (JPLIB-SEC-PLAN.md §4; the W1 probe in the step's record).  Each fails a check on every
# committed point it reaches, and changes no number on the rest: the inflation on points
# 15 and 17, whose frames end within a year, raising 1 + i to the power 0; the commission
# at 更新 and the decline's elasticity on the points with no renewal in their frames; the
# discount rate on the points without living needs.  No cap, floor or switch reads any of
# them as another value.  The default run asks each Reference at NaN, and the full grid at
# both infinities too (J6).
_NO_RENEWAL = (3, 5, 6, 9, 14, 15, 16, 17)
_NOT_LIVING_NEEDS = (1, 2, 3, 4, 5, 7, 8, 10, 11, 12, 13, 14, 16, 17, 18)
HELD_NONFINITE = [
    *[(f"{ref} at NaN", ref, math.nan, {"decline_beta": _NO_RENEWAL,
                                         "comm_new_term_rate": _NO_RENEWAL}.get(ref, ()))
      for ref in _INFINITE_ONLY],
    *[(f"{ref} at {name}", ref, value,
       {"inflation_rate": (15, 17), "ln_interest_rate": _NOT_LIVING_NEEDS}.get(ref, ()))
      for ref in ("inflation_rate", "expense_acq", "expense_maint", "expense_claim",
                  "comm_init_rate", "comm_renewal_rate", "ln_interest_rate")
      for name, value in _VALUES],
]

# The checks in the order the held test asks them, the cash flow statement's first, which
# every value above reaches, so that a point stops at its first failing month.
CHECKS_FIRST_CASH = ("check_net_cf", "check_pols_roll_fwd", "check_lapse_pool",
                     "check_pols_payer", "check_prem_level")


@pytest.fixture(scope="module")
def held_model():
    """Term_JP_SEC read once for :data:`HELD_NONFINITE`, each case setting its Reference
    and restoring the shipped value after it, modelx clearing every value as each is set."""
    model = mx.read_model(model_path(SEC), name=_name("held"))
    yield model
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
        assert left == list(unchanged), (case, left)
    finally:
        setattr(model.Projection, ref, shipped)


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A count of 0 is a point that projects zeros, and a cohort's share of 0 with it, a
    point whose lives have all left, here in the last month of cover, where its pool has no
    month left to return lives into; ``130.0`` is a whole number of months, read back as
    the int the policy clock counts in; a policy issued 120 months after the valuation date,
    the shipped ``future_horizon_mth``, is the last one the table admits.  A row valued in
    its first month, 1, holds a pool of one lag and a premium carried, the state a policy in
    force holds where one not yet in force holds none, its lives per policy issued at 1,
    the column's top, and its lives counted one count issued times that, read.  A waived
    share of 1, the whole of the waiver point's count, and a lag of the pool holding no
    lives in either column are read too: each range's edge, as one float past it is refused
    (:data:`MALFORMED`, :data:`MALFORMED_POOL`; §4, *Settled by Medical's E step*).  A row
    valued in a 歳満了 point's first month carries its premium, its one term having begun at
    issue.  The column a term is read from is read on its own shape alone: a 歳満了 point's
    ``term_y`` and a 年満了 point's ``expiry_age`` may hold anything, here a text and a
    blank.  And each bound of the contract at its edge projects: an issue age of 20 and of
    65, a 年満了 ceiling of 80, and 歳満了 expiries of 60 and 80.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 599)
    future = _label(committed, "future", 7, -13)
    second = _label(committed, "derived", 1, 130)
    mid = _label(committed, "derived", 8, 125)
    sai = _label(committed, "derived", 9, 170)
    waived = _label(committed, "derived", 7, 64)
    empty = _label(committed, "derived", 5, 60)

    def edit(table):
        table = _set("wop_waived_frac_init", [waived], 1.0)(table)
        table = _set("policy_count", [last], 0.0)(table)
        table = _set("cohort_frac_init", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("duration_mth", [mid], 1.0)(table)
        table = _set("duration_mth", [sai], 1.0)(table)
        table = _set("term_y", [3], "none")(table)
        table = _set("expiry_age", [1], float("nan"))(table)
        table = _set("issue_age", [2], 20)(table)
        table = _set("issue_age", [6], 60)(table)
        return _set("expiry_age", [6], 80)(table)

    def pool(t):
        keep = (~t["point_id"].isin([mid, sai])) | (t["lag"] == 1)
        t = t[keep].copy()
        t.loc[t["point_id"] == mid, "lapse_pool_frac_init"] = 1.0
        issued = committed.at[mid, "policy_count"] / committed.at[mid, "cohort_frac_init"]
        t.loc[t["point_id"] == mid, "lapse_pool_init"] = issued
        at = (t["point_id"] == empty) & (t["lag"] == 5)
        t.loc[at, ["lapse_pool_init", "lapse_pool_frac_init"]] = 0.0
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
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 480, 1.0)
        one = _point(model, mid)
        assert (one.duration_mth_init(), one.proj_len(), one.premium_held(0)) == (
            1, 719, True)
        assert one.lapse_pool_init(1) > 0.0 and one.check_lapse_pool()
        assert one.lapse_pool_frac_init(1) == 1.0 and one.cohort_pool_frac(0) == 1.0
        whole = _point(model, waived)
        assert (whole.wop_waived_frac(0), whole.pols_payer(0)) == (1.0, 0.0)
        assert whole.check_pols_payer()
        none = _point(model, empty)
        assert none.lapse_pool_init(5) == 0.0 == none.lapse_pool_frac_init(5)
        assert none.check_lapse_pool()
        first = _point(model, sai)
        assert (first.proj_len(), first.premium_held(0), first.premium_held(178)) == (
            179, True, True)
        for point, months in ((1, 600), (2, 720), (3, 300), (6, 240), (9, 180)):
            assert len(_point(model, point).result_cf()) == months, point
            assert _point(model, point).check_pols_roll_fwd(), point
    finally:
        model.close()


def _every_state_months(start, end, term):
    """The S months a point whose S frame runs from ``start`` to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which the pool fills and ``Data``'s
    rules for a policy not yet in force end; the months either side of the window's end,
    36, where the pool is first full; each anniversary and the month before it; each term's
    first month and the month before it, between which ``Data``'s rule for a premium carried
    turns; the last 13 months, either side of the living-needs bar; and the last month of the
    frame, before expiry.  With ``JPLIB_SEC_FULL=1``, every month.  Each after ``start``,
    the twin's month.
    """
    if SEC_FULL:
        return list(range(start + 1, end))
    months = {*range(1, 14), 35, 36, 37, *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a)),
              *(m for a in range(term, end, term) for m in (a - 1, a, a + 1))}
    return sorted(m for m in months if start < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        p = projection(s, key)
        found += [(point_id, d)
                  for d in _every_state_months(0, p.proj_len(), p.term_months())]
    return found


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table, pool)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    return _sec_inputs(root, table, companions[POOL]), table, companions[POOL]


def _states_apart(a, b, pool_a, pool_b):
    """The state columns, the count's and the pool's two among them, in which two tables
    of :func:`_restated` differ on the states, ``(S policy, month)``, they share, of which
    there must be some, the pools ``pool_a`` and ``pool_b`` compared lag by lag on the
    states and lags they share (:func:`_pool_by_state`)."""
    apart = set()
    for one, two, columns in ((a, b, ("policy_count", *STATE)),
                              (pool_a, pool_b, ("lapse_pool_init", "lapse_pool_frac_init"))):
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
        model.close()


def test_every_state_s_reaches_is_accepted_in_force(s_model, spliced, tmp_path):
    """Every state ``Term_JP_S`` reaches is a valid opening state (T5).

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
    can be, so they must accept each state the S model reaches: a rule exercised only on
    the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the edges of its windows, or with
    ``JPLIB_SEC_FULL=1`` at every month of its frame (:func:`_every_state_months`), into
    one table and one pool beside the twins: ``Data`` reads both, and no row's
    ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  The splice's
    switches move two of the states S reaches in the table, the count and the cohort's
    share, through the loading, the elasticity and the age shift, and the pool's lives,
    counted and per policy issued; they leave alone the premium of the term under way,
    which reads no count, and the waived share.  The caps' References move the count, to 0 once the cap
    binds, and the cohort's share with it.  Expense inflation moves no state.  So the test
    runs on each set of inputs on which those states differ (precised at M9), and asserts
    which states each moves:

    * S as shipped, its nine points under its own References, the switches off, as T1 and
      the committed rows read it (``s_model``);
    * the splice's, its points and five variants under :data:`SPLICED_REFS`, the switches
      on (``spliced``);
    * the caps', its point under :data:`CAPPED_REFS` on :data:`CAPPED`'s table, whose count
      falls to exactly 0 once the cap binds, which neither other set reaches.

    ``Term_JP_SEC`` refuses no state ``Term_JP_S`` reaches on these inputs, so none is set
    aside.
    """
    capped = _capped_s(tmp_path / "capped")
    try:
        sets = {"shipped": (s_model, {}),
                "spliced": (spliced[0], {**SPLICED_REFS, **SPLICE_BOUNDS}),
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
        capped.close()
    assert not found, found
    shipped, splice, cap = states["shipped"], states["spliced"], states["capped"]
    apart = _states_apart(shipped, splice, pools["shipped"], pools["spliced"])
    assert apart == {"policy_count", "cohort_frac_init", "lapse_pool_init",
                     "lapse_pool_frac_init"}, apart
    count = cap["policy_count"]
    assert (count == 0.0).any() and (count > 0.0).any()
    assert (cap.loc[count == 0.0, "cohort_frac_init"] == 0.0).all()


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds F at ages 20 to 80 on lines 2 to 62, then M on lines 63 to 123; lapse_table.csv
# policy years 1 to 5 on lines 2 to 6; prem_rate_table.csv M 30, M 40, M 50 and F 30 on
# lines 2 to 5, the M 50 and F 30 cells the anchors.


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


def _prem(sex, age):
    return lambda t: (t["sex"] == sex) & (t["issue_age"] == age)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 20 to 80, the table's first and "
            f"last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap or a "
         f"repeat; ")


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point.  A value no point reads is refused too: the
# female rate at 80, which no female point reaches.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[93]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[78]", 1),
    ("an infinite mortality rate", MORT, _written("mort_rate", float("inf"), _mort("F", 80)),
     "mort_age_first", RATE + "[62]", 1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[22]", 1),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[103]", 1),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 60)),
     "mort_age_first", RATE + "[103]", 1),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _mort("F", 40)),
     "mort_age_first", RATE + "[22]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("F", 20)),
        _written("mort_rate", float("nan"), _mort("M", 20))),
     "mort_age_first", RATE + "[2, 63]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [78]", 1),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole, at the
    # bound itself (the C step).
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [78]", 1),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 80)),
     "mort_age_first",
     f"{MORT}: the ages of each sex must run from 20 to 1000000000000000, the table's "
     f"first and last, one row an age, none below 0; no line holds sex M, ages 80 to "
     f"999999999999999; no line holds sex F, ages 81 to 1000000000000000", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 20)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [2]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 21)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [3]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [22, 124]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F, ages 20 to 80"), 1),
    ("a sex shorter", MORT, _dropped(_mort("F", 80)), "mort_age_first",
     _ages_apart("no line holds sex F, age 80"), 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]", 1),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5, _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]", 1),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", math.nextafter(1.0, 2.0), _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]", 1),
    ("a lapse rate one float below 0", LAPSE,
     _written("lapse_rate", math.nextafter(0.0, -1.0), _key_is("policy_year", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]", 1),
    ("an infinite lapse rate", LAPSE,
     _written("lapse_rate", float("inf"), _key_is("policy_year", 4)),
     "lapse_last_year", LAPSE_RATE + "[5]", 1),
    ("a negative lapse rate", LAPSE, _written("lapse_rate", -0.1, _key_is("policy_year", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a policy year not whole", LAPSE, _written("policy_year", 2.5,
                                                _key_is("policy_year", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]", 1),
    ("a policy year of 2**53", LAPSE, _written("policy_year", 2.0 ** 53,
                                               _key_is("policy_year", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be below 2**53 in size; it is not on line [3]", 1),
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 3)), "lapse_last_year",
     YEARS + "no line holds policy_year 3", 1),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 4)), "lapse_last_year",
     YEARS + "policy_year 4 repeats on lines [5, 7]", 1),
    ("no policy year 1", LAPSE, _dropped(_key_is("policy_year", 1)), "lapse_last_year",
     YEARS + "no line holds policy_year 1", 1),
    ("a blank premium rate", PREM, _written("rate_per_5m", float("nan"), _prem("M", 40)),
     "prem_anchor_table",
     f"{PREM}: rate_per_5m must be a number, zero or more; it is not on line [3]", 1),
    ("a negative premium rate", PREM, _written("rate_per_5m", -1.0, _prem("F", 30)),
     "prem_anchor_table",
     f"{PREM}: rate_per_5m must be a number, zero or more; it is not on line [5]", 1),
    ("an infinite policy fee", PREM, _written("policy_fee_m", float("inf"), _prem("M", 50)),
     "prem_anchor_table",
     f"{PREM}: policy_fee_m must be a number, zero or more; it is not on line [4]", 1),
    ("a text policy fee", PREM, _written("policy_fee_m", "248 yen", _prem("M", 30)),
     "prem_anchor_table",
     f"{PREM}: policy_fee_m must be a number, zero or more; it is not on line [2]", 1),
    ("an issue age not whole", PREM, _written("issue_age", 40.5, _prem("M", 40)),
     "prem_anchor_table",
     f"{PREM}: issue_age must be a whole number; it is not on line [3]", 1),
    ("a term written as text", PREM, _written("term_y", "ten", _prem("M", 30)),
     "prem_anchor_table", f"{PREM}: term_y must be a whole number; it is not on line [2]",
     1),
    ("an issue age of 2**53 in the premium table", PREM,
     _written("issue_age", 2.0 ** 53, _prem("M", 40)), "prem_anchor_table",
     f"{PREM}: issue_age must be below 2**53 in size; it is not on line [3]", 1),
    ("a term of 2**53 in the premium table", PREM,
     _written("term_y", 2.0 ** 53, _prem("M", 30)), "prem_anchor_table",
     f"{PREM}: term_y must be below 2**53 in size; it is not on line [2]", 1),
    ("an unknown sex in the premium table", PREM, _written("sex", "X", _prem("F", 30)),
     "prem_anchor_table", f"{PREM}: sex must be M or F; it is not on line [5]", 1),
    ("a premium cell twice", PREM, _repeated(_prem("M", 40)), "prem_anchor_table",
     f"{PREM}: each sex, issue_age and term_y must have one row; sex M, issue_age 40, "
     f"term_y 10 is on lines [3, 6]", 1),
    ("an anchor flag of 2", PREM, _written("is_anchor", 2, _prem("M", 30)),
     "prem_anchor_table", f"{PREM}: is_anchor must be 0 or 1; it is not on line [2]", 1),
    ("two male anchors", PREM, _written("is_anchor", 1, _prem("M", 40)),
     "prem_anchor_table",
     f"{PREM}: each sex must have exactly one is_anchor row; sex M has 2, on lines [3, 4]",
     1),
    ("no female anchor", PREM, _written("is_anchor", 0, _prem("F", 30)),
     "prem_anchor_table",
     f"{PREM}: each sex must have exactly one is_anchor row; sex F has 0", 2),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file, edit,
                                                                  cell, message, point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Term_JP_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; an infinite one, which the cap reads as certain death; a key that is not whole,
    gapped or repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong
    row; and a premium table with two anchors for a sex as a Series where a number is
    read.  Here the cell the projection asks first refuses each, naming the file, the
    column and its lines (:data:`UNREADABLE`), and so does a projection of a point that
    reads the table.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        model.close()


# A table's rate at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it): each refused one float past the edge
# (:data:`UNREADABLE`).  The male rate at 60 is read by point 1, issued at 30 and covered
# to 80, and the female rate at 40 by point 2, issued at 30; point 1 reads every year of
# the lapse table.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("F", 40)),
     "mort_age_first", 2),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _mort("M", 60)),
     "mort_age_first", 1),
    ("a lapse rate of 0", LAPSE, _written("lapse_rate", 0.0, _key_is("policy_year", 1)),
     "lapse_last_year", 1),
    ("a lapse rate of 1", LAPSE, _written("lapse_rate", 1.0, _key_is("policy_year", 5)),
     "lapse_last_year", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, point", TABLE_EDGES,
                         ids=[c[0] for c in TABLE_EDGES])
def test_a_table_rate_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell,
                                                       point):
    """A mortality or lapse rate of 0 or of 1 is read, and a point projects on it (§4,
    *Settled by Medical's E step*).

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
        assert all(p.cells[check]() for check, _ in CHECKS)
    finally:
        model.close()


def test_a_read_beyond_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read past the mortality table's ages is refused by the one cell that reads it.

    ``Term_JP_S``'s lookup raises ``KeyError`` beyond the table, naming no point.  Here the
    mortality rate at an attained age outside the table, above or below it, raises
    ``ValueError`` naming the point and the age: the table cut to ages 31 to 50 leaves the
    anchor cell issued at 30 without its first rate, and the truncated point, issued at 35,
    without its rate at 51.  The lapse table takes its last year for every later one, as
    ``Term_JP_S`` does, so no read is beyond it.
    """
    cut = {MORT: _dropped(lambda t: (t["age"] > 50) | (t["age"] < 31))}
    model = _read_edited(tmp_path, lambda t: t, edits=cut)
    try:
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 30")
        _refused(_point(model, 4).result_cf,
                 "point_id 4: mort_table.csv has no rate at attained age 51")
    finally:
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_term_jp_s_reads_it(sec_model, tmp_path, grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``Term_JP_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  Each
    assumption table's keys and the model point table's ``duration_mth`` are written as
    floats, and every committed point projects what the committed tables project, exactly:
    :data:`KEYED_POINTS` by default, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year"),
             PREM: as_float("issue_age", "term_y")}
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
        model.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates(s_model):
    """``model_point_table_sec.csv`` and ``lapse_pool_sec.csv`` are what Term_JP_S and its
    table generate today.

    Every row and column, the text cells, the three opening-state columns and the pool's
    vintages included: an edit to an S row the table copies or derives from, or to an S
    formula a row's state is read from, fails here until ``python tools/gen_sec_points.py
    Term_JP_SEC`` regenerates them, in the same commit.  Text and integers compare exactly,
    and a float by its value, to 1e-12, because the text the writer picks for a computed
    float depends on the platform's parser (§5).
    """
    assert check_generated(SEC, s_model=s_model) == []


# The S point and month restated by the count-issued test: the reinstatement point in its
# second term, committed point 13, whose pool reinstates.
ISSUED_TWICE = (8, 125)


def test_the_generator_counts_as_s_counts_and_divides_by_s_count_issued(s_model, tmp_path):
    """Generated from S counting 2 policies issued on a point, the counted columns are
    twice S's at 1, and the per-issued ones the same (the review's finding 6).

    S counts 1.0 issued on every shipped point, so a generator that wrote the lives per
    policy issued undivided, or the cohort's share as S's count, would match every
    committed row.  Here S's point :data:`ISSUED_TWICE` counts 2.0 issued, in a copy of
    S's table, and its row restated at the same month is generated from it and from the
    committed S: its ``policy_count`` and its pool's ``lapse_pool_init`` are twice the
    committed S's, and its ``cohort_frac_init`` and its pool's ``lapse_pool_frac_init``
    the same, bit for bit, a count of 2 scaling S's numbers exactly.
    """
    point, month = ISSUED_TWICE
    twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                      model_points=_s_table().loc[[point]].assign(
                                          pols_if_init=2.0)), name=_name("issued_twice"))
    try:
        spec = dataclasses.replace(SPEC, derived=((point, month),), future=())
        rows = {}
        for key, s in (("one", s_model), ("two", twice)):
            table, companions = build_sec_table(spec, s)
            row = table[table["source_mth"] == month].iloc[0]
            pool = companions[POOL]
            rows[key] = (row, pool[pool["point_id"] == row["point_id"]].sort_values("lag"))
    finally:
        twice.close()
    (one, pool_one), (two, pool_two) = rows["one"], rows["two"]
    assert len(pool_one) == 36 and (pool_one["lapse_pool_init"] > 0.0).all()
    assert two["policy_count"] == 2.0 * one["policy_count"]
    assert two["cohort_frac_init"] == one["cohort_frac_init"]
    assert list(pool_two["lapse_pool_init"]) == list(2.0 * pool_one["lapse_pool_init"])
    assert list(pool_two["lapse_pool_frac_init"]) == list(pool_one["lapse_pool_frac_init"])


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 130 is in policy year 11, its second term, at
    attained age 40 at ``t = 0``, has 470 months of cover left, and is on the books from
    ``t = 0`` with no new business; its next renewal falls at ``t = 110``, policy month 240.
    The point issued 13 months on has nothing in force and nothing to do before ``t = 13``,
    and a frame of 373 months.  The anchor cell in its last covered month has a one-month
    frame, after which its survivors' cover expires, carried into ``t = 1`` as S carries
    them into its ``pols_if(600)``.  A timing the model does not know is refused rather than
    answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 599)] == [0, 1, 599]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (600, 600)
    old = _row(sec_model, "derived", 1, 130)
    assert (old.duration_mth(0), old.duration(0), old.policy_year(0), old.age(0),
            old.term_index(0)) == (130, 10, 11, 40, 2)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (470, 0, 0.0)
    assert old.is_active(469) and not old.is_active(470)
    assert (old.term_index(109), old.term_index(110)) == (2, 3)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
    fut = _row(sec_model, "future", 7, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 373)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 599)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 79, 50)
    bef_nb = _code(last, "BEF_NB")
    assert last.pols_if_at(1, bef_nb) == pytest.approx(
        last.pols_if_at(0, _code(last, "AFT_DECR")), rel=1e-15) and last.pols_if(1) > 0.0
    assert last.pols_if_at(2, bef_nb) == 0.0
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


def test_the_committed_rows_continue_their_s_points(sec_model, s_model):
    """Each committed row in force, or issued later, is its S point from its month on.

    T6 compares a float to 1e-12, which pins a small count only to that much of itself, so
    each committed row is compared with its S point frame by frame and cell by cell, at the
    shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the eight
    derived rows from their months, and the row issued 13 months on from S's issue month,
    all to 1e-9 relative with no absolute floor but on the residuals, every cell but those
    expense inflation moves (:func:`_continues_s`), which the inflation test holds.
    """
    table = sec_model.Data.model_point_table()
    found = []
    for point_id in table.index:
        kind, month = table.at[point_id, "row_kind"], int(table.at[point_id, "source_mth"])
        if kind == "twin":
            continue
        policy = table.at[point_id, "source_policy_id"]
        s_point = int(s_model.Data.model_point_table().index[
            s_model.Data.model_point_table()["policy_id"] == policy][0])
        found += [f"point {point_id}: {line}" for line in _continues_s(
            _point(s_model, s_point), _point(sec_model, point_id), month)]
    assert not found, found[:20]


# The K14 premium test's column: the premium of the anchor cell's second term written as
# though that term had been priced on a scale ¥77 dearer than today's, ¥1,900 a month
# against the ¥1,823 the shipped tables give the term (248 + 2 x 787.5).
HELD_PREMIUM = 1900.0


def test_the_premium_of_the_term_under_way_is_read_from_the_model_point(sec_model,
                                                                        tmp_path):
    """The premium of the 保険期間 under way is history, read and not recomputed
    (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.1, §9 item 10).

    ``Term_JP_S`` prices every term from today's ``prem_rate_table.csv`` and, past the
    published cells, today's ``mort_table.csv``, so a model that dropped the column and did
    the same would pass the splice, since S and the splice recompute alike.  But the
    premium of a term was fixed when the term began, at the scale then in force, and rate
    cards are repriced.  So the anchor cell valued at 130, in its second term, is projected
    with a premium the shipped scale does not give, :data:`HELD_PREMIUM`, ¥1,900 against
    the shipped ¥1,823, the figures worked by hand:

    * every month of the term under way, ``t = 0 .. 109``, policy months 130 to 239, pays
      ¥1,900, 4.22% more than S's ¥1,823, ``1,900 / 1,823 = 1.042238``, the annualized
      ¥22,800, and ``premiums(t)`` is ¥1,900 on the payers;
    * the next term, from ``t = 110``, policy month 240, attained age 50, is priced at
      today's scale: the published male 50 ten-year cell, ``248 + 2 x 1,842.5 = 3,933``;
    * with the elasticity on, ``beta = 1``, the decline at the term's end, ``t = 109``,
      divides the renewed premium by the one carried: ``0.15 x 3,933 / 1,900 = 0.3105``,
      where S's ``0.15 x 3,933 / 1,823 = 0.32361492`` (both below ``decline_max``, 0.5);
    * the commission at issue, charged on new business alone, reads term 1's premium at
      today's scale and is unmoved, and so is everything before the term's end but the
      premiums and what they carry: the counts, the claims and the expenses at ``t =
      0 .. 109``.
    """
    row = _label(_committed(), "derived", 1, 130)
    model = _read_edited(tmp_path, _set("premium_mth_pp_init", [row], HELD_PREMIUM))
    try:
        model.Projection.decline_beta = 1.0
        q, p = _point(model, row), _point(sec_model, row)
        assert p.premium_mth_pp_init() == 1823.0 == p.premium_mth_pp_k(2)
        for t in (0, 50, 109):
            assert q.premium_held(t) and q.premium_mth_pp(t) == HELD_PREMIUM, t
            assert q.prem_pp(t) == 22800.0, t
            assert q.premiums(t) == pytest.approx(HELD_PREMIUM * q.pols_payer(t),
                                                  rel=1e-15), t
            assert q.pols_if(t) == p.pols_if(t), t
        assert HELD_PREMIUM / p.premium_mth_pp(0) == pytest.approx(1.042238, rel=1e-6)
        assert not q.premium_held(110) and q.premium_mth_pp(110) == 3933.0
        assert q.decline_rate(109) == pytest.approx(0.3105, rel=1e-12)
        shipped = mx.read_model(model_path(SEC), name=_name("beta_shipped"))
        try:
            shipped.Projection.decline_beta = 1.0
            r = _point(shipped, row)
            assert r.decline_rate(109) == pytest.approx(0.15 * 3933.0 / 1823.0, rel=1e-12)
            assert r.decline_rate(109) == pytest.approx(0.32361492, rel=1e-8)
        finally:
            shipped.close()
        assert q.comm_init_pp() == p.comm_init_pp() == 0.5 * 12.0 * 974.0
    finally:
        model.close()


# The scale the K14 repricing test sets at the valuation date: every rate of the premium
# table raised by a tenth.
REPRICED = 1.10


def test_a_scale_repriced_at_the_valuation_date_reaches_back_over_no_month_of_the_term(
        sec_model, tmp_path):
    """A rate card repriced at the valuation date prices the renewals from it on alone
    (K14; D6).

    The premium table is today's scale, an assumption from the valuation date on.  Raised by
    a tenth, the anchor cell valued at 130 still pays the premium its second term was
    priced at, ¥1,823, to the term's end at ``t = 109``, where ``Term_JP_S``'s form would
    pay ``248 + 2 x 787.5 x 1.1 = 1,980.5``, rounded half up to ¥1,981, from ``t = 0``;
    and its third term, from ``t = 110``, is priced on the repriced scale, ``248 + 2 x
    1,842.5 x 1.1 = 4,301.5``, rounded half up to ¥4,302.  The anchor cell valued at 120,
    in the first month of its second term, carries no premium, the 更新 being month 0's
    event (D6, precised at uslib's M7), and pays the repriced ¥1,981 from ``t = 0``.
    """
    repriced = {PREM: lambda t: t.assign(rate_per_5m=t["rate_per_5m"] * REPRICED)}
    model = _read_edited(tmp_path, lambda t: t, edits=repriced)
    try:
        held = _row(model, "derived", 1, 130)
        assert [held.premium_mth_pp(t) for t in (0, 109)] == [1823.0, 1823.0]
        assert held.premium_mth_pp(110) == float(int(248 + 2 * 1842.5 * REPRICED + 0.5))
        assert held.premium_mth_pp(110) == 4302.0
        renewed = _row(model, "derived", 1, 120)
        assert not renewed.premium_held(0) and renewed.premium_mth_pp_init() == 0.0
        assert renewed.premium_mth_pp(0) == float(int(248 + 2 * 787.5 * REPRICED + 0.5))
        assert renewed.premium_mth_pp(0) == 1981.0
    finally:
        model.close()


def test_a_renewal_at_the_valuation_date_is_made_at_today_s_scale(sec_model, s_model):
    """A 更新 in the valuation month is the projection's first event (D6).

    The anchor cell valued at 120 is in the first month of its second term: the opening
    state is measured before any month-0 event, and the renewal is one, made at today's
    scale and today's References, as on a point issued then (USLIB-SEC-PLAN.md D6,
    precised at its M7; UKLIB-SEC-PLAN.md §6.1, *Record — the anniversary at the valuation
    date*).  So it carries no premium, its count is S's at month 120, after the decline of
    month 119, and its premium from ``t = 0`` is today's, S's ¥1,823; with the commission
    at 更新 switched on, that commission falls at ``t = 0``, on the count then, where the
    point valued at 121 pays none, its 更新 being history.
    """
    p, s = _row(sec_model, "derived", 1, 120), _point(s_model, 1)
    assert not p.premium_held(0) and p.premium_mth_pp_init() == 0.0
    assert p.premium_mth_pp(0) == s.premium_mth_pp(120) == 1823.0
    assert p.policy_count() == s.pols_if(120)
    model = mx.read_model(model_path(SEC), name=_name("renewal"))
    try:
        model.Projection.comm_new_term_rate = 0.5
        q = _row(model, "derived", 1, 120)
        assert q.comm_new_term(0) == pytest.approx(0.5 * 12 * 1823.0 * q.pols_if(0),
                                                   rel=1e-15)
        assert all(q.comm_new_term(t) == 0.0 for t in range(1, 120))
        assert q.comm_new_term(120) > 0.0
        later = _row(model, "derived", 1, 130)
        assert all(later.comm_new_term(t) == 0.0 for t in range(110))
        assert later.comm_new_term(110) > 0.0
    finally:
        model.close()


def test_the_pool_is_measured_at_the_valuation_instant(sec_model, s_model):
    """The committed pool is S's pool at the valuation instant, vintage by vintage, and a
    reinstatement rate changed at the valuation date reaches back over no month (K14; D6).

    The reinstatement point valued at 125 opens with S's pool of the 36 months before it:
    each vintage ``k`` the lapses of S month ``125 - k`` after the ``k - 1`` months of
    reinstatement since, counted as S counts its policies, and the same per policy issued
    beside it; summed, at ``t = 0``, they are S's pool at 125, its reinstatements S's, and
    as each vintage leaves the window, at ``t = 36 - k``, its expiry is S's.  The vintages
    are history, not recomputed from the rate: with ``reinstate_rate`` raised from 0.10 to
    0.30 at the valuation date, the pool at ``t = 0`` is the same lives, and from it on each
    vintage is carried at the new rate alone, ``(1 - rho_m')^t``, as a rebuild from S's
    lapses, the old rate before 125 and the new from it, says; held as the incidence, the
    months already run would be run again at 0.30.
    """
    p, s = _row(sec_model, "derived", 8, 125), _point(s_model, 8)
    assert p.pols_lapse_pool(0) == pytest.approx(s.pols_lapse_pool(125), rel=1e-12)
    assert p.pols_reinstate(0) == pytest.approx(s.pols_reinstate(125), rel=1e-12)
    for t in (0, 1, 20, 35, 36, 40):
        assert p.pols_lapse_expire(t) == pytest.approx(s.pols_lapse_expire(125 + t),
                                                       rel=1e-12), t
    rho = s.reinstate_rate_mth()
    for k in (1, 2, 36):
        lives = s.pols_lapse(125 - k) * (1.0 - rho) ** (k - 1)
        assert p.lapse_pool_init(k) == lives, k
        assert p.lapse_pool_frac_init(k) == lives / s.pols_if_init(), k
    model = mx.read_model(model_path(SEC), name=_name("reinstate"))
    try:
        model.Projection.reinstate_rate = 0.3
        q = _row(model, "derived", 8, 125)
        new = 1.0 - (1.0 - 0.3) ** (1.0 / 12.0)
        assert q.pols_lapse_pool(0) == pytest.approx(p.pols_lapse_pool(0), rel=1e-12)
        opening = [s.pols_lapse(125 - k) * (1.0 - rho) ** (k - 1) for k in range(1, 37)]
        for t in (1, 12, 30):
            held = sum(v * (1.0 - new) ** t for k, v in enumerate(opening, 1) if k <= 36 - t)
            frame = sum(q.pols_lapse(u) * (1.0 - new) ** (t - 1 - u) for u in range(t))
            assert q.pols_lapse_pool(t) == pytest.approx(held + frame, rel=1e-12), t
    finally:
        model.close()


# Every survivor lapsing in policy year 1: the lapse table's first year at 1, on S's
# reinstatement point, under the splice's References.  Month 0's survivors all lapse, so
# entering month 1 S counts no policy and no share of the cohort in force and holds every
# one of them in its pool: the one month a reinstatement point counts none while its pool
# holds lives, since from month 2 its reinstatements, a share of the pool every month,
# bring lives back into the count.  The rows of S's month 1 and month 2, the second
# counting only the lives the first takes back.
LAPSE_YEAR_1_AT_1 = {LAPSE: _written("lapse_rate", 1.0, _key_is("policy_year", 1))}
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
    its 復活 pool holds, as ``Term_JP_S`` does (§4, *Settled by Term's E step*; D6).

    The pool is the lives counted as the policies are, beside the same per policy issued,
    neither a ratio to the count in force, so a point that counts 0 carries both, where a
    pool per policy in force, as Term's E step wrote it, held 0 there and dropped S's
    reinstatements and every premium and claim they bring.  The row of S's reinstatement
    point restated at month 1 under :data:`LAPSE_YEAR_1_AT_1`, generated from S and read by
    SEC on the same table under :data:`SPLICED_REFS`, holds that state: no policy and no
    share of the cohort in force, and month 0's lapses in both of the pool's columns.  It
    takes them back, its count above 0 from ``t = 1``, and its cohort's share is S's count
    per policy issued in every month of cover, the selective-lapse loading reading it; and
    it continues S's projection from month 1 in every cell, as T2 compares a row
    (:func:`_compare`), and so does the row of month 2, which counts only the lives month 1
    takes back.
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
                assert (p.policy_count(), p.cohort_frac_init()) == (0.0, 0.0)
                assert len(held) == 1 and (held["lapse_pool_init"] > 0.0).all() and (
                    held["lapse_pool_frac_init"] > 0.0).all(), held
                assert p.pols_reinstate(0) > 0.0 and p.pols_if(1) > 0.0
            for t in range(p.proj_len()):
                assert p.cohort_frac(t) == pytest.approx(
                    sp.pols_if(d + t) / sp.pols_if_init(), rel=1e-12, abs=0.0), (d, t)
            assert _compare(sp, p, d, SPLICE_EXEMPT) == [], d
            _release(sec, _key(sec, label))
    finally:
        if sec is not None:
            sec.close()
        s.close()


def test_the_waived_share_is_read_from_the_model_point(sec_model, s_model, tmp_path):
    """The waived share entering the valuation month is the point's (K14; D6).

    The waiver point valued at 64 opens with S's waived share there, and its chain goes on
    as S's from month 64.  Written 0.1, which no incidence rate gives in five years, the
    share is 0.1 at ``t = 0``, the premium is collected from the other 90%, and the chain
    goes on from it: ``u(1) = 0.1 (1 - rec_m) + 0.9 inc_m``.  And with the incidence raised
    at the valuation date the opening share is unmoved: the months already run keep theirs.
    """
    p, s = _row(sec_model, "derived", 7, 64), _point(s_model, 7)
    assert p.wop_waived_frac(0) == pytest.approx(s.wop_waived_frac(64), rel=1e-12)
    assert p.wop_waived_frac(10) == pytest.approx(s.wop_waived_frac(74), rel=1e-12)
    row = _label(_committed(), "derived", 7, 64)
    model = _read_edited(tmp_path, _set("wop_waived_frac_init", [row], 0.1))
    try:
        q = _point(model, row)
        assert q.wop_waived_frac(0) == 0.1
        assert q.pols_payer(0) == pytest.approx(0.9 * q.pols_if(0), rel=1e-15)
        inc, rec = q.wop_inc_rate_mth(), q.wop_rec_rate_mth()
        assert q.wop_waived_frac(1) == pytest.approx(0.1 * (1 - rec) + 0.9 * inc, rel=1e-15)
    finally:
        model.close()
    model = mx.read_model(model_path(SEC), name=_name("incidence"))
    try:
        model.Projection.wop_inc_rate = 0.01
        q = _row(model, "derived", 7, 64)
        assert q.wop_waived_frac(0) == p.wop_waived_frac(0)
        assert q.wop_waived_frac(1) > p.wop_waived_frac(1)
    finally:
        model.close()


def test_the_cohort_s_share_carries_on_from_the_issued_cohort(sec_model, s_model, tmp_path):
    """In force, the selective-lapse loading reads the share of the cohort issued.

    ``Term_JP_S`` loads mortality by its count against ``sel_lapse_ref = 1.0``, the cohort
    at issue, which on a point it counted from its valuation date, its count 1 there, would
    read the cohort as whole and load nothing (§6.1: point 1's deaths at λ = 0.25 run 0.4
    to 12.1% low without the share).  Here the anchor cell valued at 130 opens with S's
    share there, 0.4468, its count over its count at issue, and with the loading switched
    on at 0.25 the row restated by the generator from S run so is S's from month 130 in
    every cell, its mortality loaded from ``t = 0`` by ``1 + 0.25 (1 - 0.4468)``.  Written 1,
    as though the cohort were whole, the share loads nothing in the first month, and the
    deaths fall.  The share is its own chain, which holds no count, so the same row
    counting 2.5 policies loads the same mortality, bit for bit.
    """
    p, s = _row(sec_model, "derived", 1, 130), _point(s_model, 1)
    assert p.cohort_frac_init() == pytest.approx(s.pols_if(130) / s.pols_if_init(),
                                                 rel=1e-15)
    assert p.cohort_frac(0) == p.cohort_frac_init() < 0.45
    assert p.cohort_frac(10) == pytest.approx(s.pols_if(140), rel=1e-12)
    loaded = {"sel_lapse_lambda": 0.25, "inflation_rate": 0.0}
    s_on = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                     model_points=_s_table().loc[[1]]), name=_name("s_on"))
    on = whole = None
    try:
        for ref, value in loaded.items():
            setattr(s_on.Projection, ref, value)
        rows, companions = build_sec_table(
            dataclasses.replace(SPEC, derived=((1, 130),), future=()), s_on)
        restart = rows.assign(cohort_frac_init=rows["cohort_frac_init"].where(
            rows["row_kind"] != "derived", 1.0))
        on = mx.read_model(_sec_inputs(tmp_path / "on", rows, companions[POOL]),
                           name=_name("loaded"))
        whole = mx.read_model(_sec_inputs(tmp_path / "whole", restart, companions[POOL]),
                              name=_name("whole"))
        for model in (on, whole):
            for ref, value in loaded.items():
                setattr(model.Projection, ref, value)
        mine, theirs = _row(on, "derived", 1, 130), _point(s_on, 1)
        _sweep_s(theirs)
        assert _compare(theirs, mine, 130, SPLICE_EXEMPT) == []
        assert mine.sel_lapse_factor(0) == pytest.approx(
            1.0 + 0.25 * (1.0 - mine.cohort_frac_init()), rel=1e-15)
        restarted = _row(whole, "derived", 1, 130)
        assert restarted.sel_lapse_factor(0) == 1.0
        assert restarted.pols_death(0) < mine.pols_death(0)
    finally:
        for model in (whole, on, s_on):
            if model is not None:
                model.close()


def test_current_term_ends_at_the_term_in_force_at_the_valuation_date(s_model, tmp_path):
    """Under ``current_term`` the frame is the 保険期間 in force at the valuation date
    (§6.1).

    ``Term_JP_S``'s ``current_term`` truncates at the end of its first term, the term in
    force at issue.  A point in force in a later term is in another term: the current_term
    point, S's point 5, restated at 130 from S's ceiling run of the same cell, point 1, which
    current_term does not truncate before 120, projects to the end of its second term,
    policy month 240, 110 months, and every row of ``result_cf`` is S point 1's from month
    130; of ``result_pols`` every column but in the last month, ``t = 109``, the decline
    and the declines, which current_term does not take, the cover ending there rather than
    renewing.  The generator writes no such row as a twin, since S has none to compare
    whole.
    """
    rows, companions = build_sec_table(
        dataclasses.replace(SPEC, derived=((1, 130),), future=()), s_model)
    rows.loc[rows["row_kind"] == "derived", "contract_boundary"] = "current_term"
    model = mx.read_model(_sec_inputs(tmp_path, rows, companions[POOL]),
                          name=_name("current"))
    try:
        p, s = _row(model, "derived", 1, 130), _point(s_model, 1)
        assert (p.end_mth(), p.proj_len()) == (240, 110)
        keep = [c for c in s.result_cf().columns if c not in INFLATED]
        sdf = s.result_cf().loc[130:239]
        assert frame_mismatches(sdf, p.result_cf(), t_offset=130, columns=keep,
                                atol=0.0) == []
        mine, theirs = p.result_pols(), s.result_pols().loc[130:239]
        assert frame_mismatches(theirs.loc[:238], mine.loc[:108], t_offset=130,
                                atol=0.0) == []
        assert theirs.at[239, "decline_rate"] == 0.15 and mine.at[109, "decline_rate"] == 0.0
        assert mine.at[109, "pols_decline"] == 0.0
    finally:
        model.close()


def test_expense_inflation_runs_on_the_valuation_clock(sec_model, s_model):
    """Maintenance is in valuation-date yen, for every point alike (D7).

    At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point, whatever
    its duration, stepping on the valuation date's anniversaries.  So the anchor cell
    valued at 130 pays S's month-``130 + t`` maintenance deflated by the inflation S had
    applied by then, ``1.01^((130 + t) // 12 - t // 12)``, and the point issued 13 months on
    pays S's maintenance a year of inflation earlier than S's issue month would: its factor
    at ``t`` is ``1.01^(t // 12)``, where S's at ``t - 13`` is ``1.01^((t - 13) // 12)``.
    Acquisition is not inflated on either.  This is the only test that sees inflation run
    on the policy clock: the splice sets the rate to 0, and on a point issued at ``t = 0``
    the clocks agree.
    """
    assert sec_model.Projection.inflation_rate == INFLATION
    p, s = _row(sec_model, "derived", 1, 130), _point(s_model, 1)
    fut = _row(sec_model, "future", 7, -13)
    for t in (0, 11, 12, 30):
        assert p.inflation_factor(t) == fut.inflation_factor(t) == (1 + INFLATION) ** (t // 12)
    for t in range(p.proj_len()):
        assert p.expenses(t) == pytest.approx(
            s.expenses(130 + t) * (1 + INFLATION) ** (t // 12 - (130 + t) // 12),
            rel=1e-12), t
    s7 = _point(s_model, 7)
    acq = s7.expense_acq
    for t in range(13, fut.proj_len()):
        issued = acq if t == 13 else 0.0
        maint = (fut.expenses(t) - issued) / fut.pols_if(t)
        want = (s7.expenses(t - 13) - issued) / s7.pols_if(t - 13)
        assert maint == pytest.approx(
            want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """¥15,000 and 50% of the first year's premium per policy issued, in the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``15,000 * policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every
    other month, to 1e-9, and the commission beyond its renewal part and the commission at
    更新 is ``comm_init_pp() * policy_count()`` there and 0 elsewhere: the twins of S's new
    business bear both at ``t = 0``, the point issued 13 months on at ``t = 13``, and the
    points already in force never, though on the valuation clock their row 0 is ``t = 0``.
    ``Term_JP_S`` charges both at ``t = 0`` on the count in force there, which on a point
    issued at the valuation date is the issued count, so the twins agree with S at any
    count.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -table.at[point_id, "duration_mth"]
        acq = [p.expenses(t) - p.expense_maint / 12 * p.inflation_factor(t) * p.pols_if(t)
               for t in ts]
        assert acq == pytest.approx([p.expense_acq * p.policy_count() if t == issue
                                     else 0.0 for t in ts], abs=1e-9), point_id
        renew = [p.comm_renewal_rate * p.premiums(t) if p.duration_mth(t) >= 12 else 0.0
                 for t in ts]
        init = [p.commissions(t) - renew[t] - p.comm_new_term(t) for t in ts]
        assert init == pytest.approx([p.comm_init_pp() * p.policy_count() if t == issue
                                      else 0.0 for t in ts], abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts at policy month 12, wherever the frame opens.

    ``Term_JP_S`` tests ``t >= 12``, which is the policy's twelfth month only on a point
    issued at ``t = 0``.  On the anchor cell valued at 130, renewal commission is paid from
    ``t = 0``; on the point issued 13 months on, from ``t = 25``, its first anniversary,
    and not at ``t = 13 .. 24``, though they are past the valuation date's twelfth month.
    """
    old, fut = _row(sec_model, "derived", 1, 130), _row(sec_model, "future", 7, -13)
    assert old.commissions(0) == pytest.approx(0.05 * old.premiums(0), rel=1e-12)
    assert all(fut.commissions(t) == 0.0 for t in range(14, 25))
    assert fut.premiums(25) > 0.0
    assert fut.commissions(25) == pytest.approx(0.05 * fut.premiums(25), rel=1e-12)


def test_the_payment_modes_run_on_the_issue_clock(sec_model):
    """A half-yearly or annual premium falls where its period starts, from issue (§6.1).

    ``Term_JP_S`` pays where ``t % prem_mode_months() == 0``, its own policy months.  The
    waiver point valued at 64, half-yearly, pays nothing at ``t = 0`` and 1, and six months'
    premium, at the premium it carries, at ``t = 2``, policy month 66, then every sixth
    month; the oldest 歳満了 point valued at 170, annual, pays nothing in the ten months its
    cover has left, its last premium having fallen at policy month 168, before the valuation
    date, and the next, 180, being past its cover; and the point issued 13 months on,
    half-yearly, pays at ``t = 13``, 19 and 25.
    """
    half = _row(sec_model, "derived", 7, 64)
    due = [half.prem_due_pp(t) for t in range(9)]
    p6 = 6 * half.premium_mth_pp(0)
    assert due == [0.0, 0.0, p6, 0.0, 0.0, 0.0, 0.0, 0.0, p6]
    year = _row(sec_model, "derived", 9, 170)
    assert all(year.prem_due_pp(t) == 0.0 for t in range(year.proj_len()))
    fut = _row(sec_model, "future", 7, -13)
    assert [t for t in range(13, 26) if fut.prem_due_pp(t) > 0.0] == [13, 19, 25]


# ---------------------------------------------------------------------------
# The caps on mortality and on the renewal decline
#
# mort_rate caps the annual rate at 1 with its bound second, and decline_rate caps the
# decline at decline_max, each as Term_JP_S does since M0.  At the shipped tables the rate
# stays below 0.05 to the end of every frame, and the decline below 0.4 at the elasticity
# of 1, so neither the committed points nor the splice grid come near either cap, and Data
# refuses a table rate past 1.  So both bind through the product: CAPPED's table writes the
# male rates from attained age 60 at 0.96, a probability Data accepts, and CAPPED_REFS
# raise mort_be_factor to 1.25 beside the splice's switches, which takes the annual rate to
# 1.2 times the loading from attained age 60, policy month 360 on S point 1, where it stays;
# and the term priced on those rates, from 60 to 70, jumps the premium so far that the
# decline before it, at policy month 359, is capped at 0.5.  S point 1 alone, in a copy of
# S's table.
CAPPED = {MORT: _written("mort_rate", 0.96, lambda t: (t["sex"] == "M") & (t["age"] >= 60))}
CAPPED_REFS = {**SPLICED_REFS, "mort_be_factor": 1.25}
CAPPED_POINT = 1
CAPPED_MTH = 12 * (60 - 30)     # the first month at attained age 60, where it passes 1


def _capped_s(tmp_path):
    """Term_JP_S on :data:`CAPPED_POINT` alone, on :data:`CAPPED`'s table, under
    :data:`CAPPED_REFS`, read from a copy of S's inputs; the caller closes it."""
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=_s_table().loc[[CAPPED_POINT]],
                                  edits=CAPPED), name=_name("capped_s"))
    for ref, value in CAPPED_REFS.items():
        setattr(s.Projection, ref, value)
    return s


def test_an_annual_mortality_past_1_and_a_decline_past_its_cap_are_capped_in_both_models(
        tmp_path):
    """Where the annual mortality product passes 1, both models' rate is 1; where the
    elastic decline passes ``decline_max``, both models' decline is ``decline_max``.

    On :data:`CAPPED_POINT`, on :data:`CAPPED`'s table under :data:`CAPPED_REFS`,
    ``Term_JP_S``'s product of the factor, the table rate and the loading passes 1 in month
    :data:`CAPPED_MTH` and stays past it to the end of the frame, and its elastic decline
    at the end of the third term, in the month before, passes 0.5.  Both models cap both:
    ``mort_rate`` and the monthly rate, ``1 - (1 - q)^(1/12)``, are 1.0 in every one of
    those months, the float, not the int 1, which compares equal to it, and S's are floats
    below 1 in every month before; the decline is 0.5, the float.  So every policy in force
    at the start of the first capped month dies in it, none is in force after it but those
    the pool would reinstate, which S point 1 does not, and every report holds finite floats
    alone.

    Four rows of the point, built from S by the generator: issued at the valuation date and
    12 months after it, and restated in force in the month before the cap, opened with S's
    count and state there, each compared with S in every cell, the capped months included,
    as T1, T3 and the splice compare them, to 1e-9 relative with no absolute floor, but for
    the residuals, rounding around 0, which keep the floor of 1e-9 (USLIB-SEC-PLAN.md
    §5.1, step 6); and restated five months into the capped term, opened with S's state
    there and one policy, since S's count there is 0.  On each, the rate is 1.0 from its
    first capped month, every policy in force there dies in it, and the count is 0.0 after
    it.
    """
    s = _capped_s(tmp_path / "s")
    sec = None
    try:
        sp = _point(s, CAPPED_POINT)
        end = sp.proj_len()
        product = [sp.mort_be_factor * sp.mort_rate_base(t) * sp.sel_lapse_factor(t)
                   for t in range(end)]
        cap = next(t for t in range(end) if product[t] > 1)
        assert (cap, sp.age(cap)) == (CAPPED_MTH, 60)
        after = range(cap, end)
        assert all(product[t] > 1 for t in after)
        for rate in (sp.mort_rate, sp.mort_rate_mth):
            assert all(type(rate(t)) is float and rate(t) < 1.0 for t in range(cap))
            assert [(type(rate(t)), rate(t)) for t in after] == [(float, 1.0)] * len(after)
        jump = sp.prem_pp(cap) / sp.prem_pp(cap - 1)
        assert sp.decline_base * jump ** sp.decline_beta > sp.decline_max
        assert (type(sp.decline_rate(cap - 1)), sp.decline_rate(cap - 1)) == (float, 0.5)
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
            for rate in (p.mort_rate, p.mort_rate_mth):
                assert [(type(rate(t)), rate(t)) for t in capped] == (
                    [(float, 1.0)] * len(capped)), case
            if first > 0:
                assert (type(p.decline_rate(first - 1)), p.decline_rate(first - 1)) == (
                    float, 0.5), case
            assert p.pols_if(first) > 0.0 and p.pols_death(first) == p.pols_if(first), case
            assert [p.pols_if(t) for t in later] == [0.0] * len(later), case
            for report in ("result_cf", "result_pols"):
                frame = p.cells[report]()
                numbers = frame.drop(columns=[c for c in ("term_index",)
                                              if c in frame.columns])
                assert (numbers.dtypes == "float64").all(), (case, report)
                assert np.isfinite(frame.to_numpy(dtype=float)).all(), (case, report)
    finally:
        if sec is not None:
            sec.close()
        s.close()


# Each cap at its bound and one float either side of it, as (the cap, the table's edits,
# the Reference moved, the call on the twin of S point 1, and (the Reference's value, the
# call's) one float inside the cap, at it and one float past it).  The mortality cap: the
# male rate at attained age 30, point 1's at issue, written at 0.5, so that mort_be_factor
# at 2.0 takes the product to exactly 1.0, the loading being 1.0 at the shipped lambda of 0,
# and one float either side of 2.0 takes it one float either side of 1.0, a product by 0.5
# being exact.  The decline's cap: at the shipped decline_beta of 0 the elastic decline is
# decline_base times 1.0, 0.15, at the end of point 1's first term, policy month 119, and
# decline_max is put one float above 0.15, at it, and one float below it.
CAP_EDGES = [
    ("the mortality cap, min(q, 1.0)", {MORT: _written("mort_rate", 0.5, _mort("M", 30))},
     "mort_be_factor", ("mort_rate", (0,)),
     ((math.nextafter(2.0, 0.0), math.nextafter(1.0, 0.0)), (2.0, 1.0),
      (math.nextafter(2.0, 3.0), 1.0))),
    ("the decline's cap, min(d_0 jump^beta, d_max)", None, "decline_max",
     ("decline_rate", (119,)),
     ((math.nextafter(0.15, 1.0), 0.15), (0.15, 0.15),
      (math.nextafter(0.15, 0.0), math.nextafter(0.15, 0.0)))),
]


@pytest.mark.parametrize("cap, edits, ref, call, cases", CAP_EDGES,
                         ids=[c[0] for c in CAP_EDGES])
def test_each_cap_is_held_at_its_bound_and_one_float_either_side(tmp_path, cap, edits, ref,
                                                                 call, cases):
    """A cap keeps a value one float inside it, and gives its bound at the bound and one
    float past it (§4, *Settled by Medical's E step*).

    On :data:`CAP_EDGES`' inputs, the value each cap bounds is one float inside the bound,
    exactly the bound, and one float past it, as the Reference moves, set on a model read
    for the test before each read: the mortality rate is the product one float below 1.0,
    and 1.0 at and one float past it; the decline is 0.15 below a cap one float above it,
    and the cap at and one float past it.  Each is the float.  A cap compared with an
    offset, or one that kept the value at the bound only by a strict test that returns
    another number past it, would part at one of the three.
    """
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        cell, args = call
        for value, want in cases:
            setattr(model.Projection, ref, value)
            got = _point(model, 1).cells[cell](*args)
            assert (type(got), got) == (float, want), (value, got)
    finally:
        model.close()


# A NaN sent to each bound written with its bound second, as (the bound, the Reference that
# feeds it, set to NaN on a model read for the test before it computes anything, the S
# point whose twin reads it, and the calls that must give the float NaN).  The mortality
# cap reads mort_be_factor; the selective-lapse loading's max reads sel_lapse_ref, through
# 1 - l/l_ref, at the shipped loading of 0, since 0 x NaN is NaN; and the decline's cap
# reads decline_beta, through the jump's power, at the anchor cell's first boundary month.
# A bound written first would turn each NaN into the bound: a blank input read as certain
# death, as no loading, or as the decline's cap.  This form runs compiled unchanged, since
# a compiled ItemSpace takes the References when it is made (USLIB-SEC-PLAN.md §5.1, step
# 6, precised at M12).
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", "mort_be_factor", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (599,)), ("pols_if", (1,))]),
    ("the loading's max, max(1 - l/l_ref, 0.0)", "sel_lapse_ref", 1,
     [("sel_lapse_factor", (0,)), ("mort_rate", (0,)), ("pols_if", (1,))]),
    ("the decline's cap, min(d_0 jump^beta, d_max)", "decline_beta", 1,
     [("decline_rate", (119,)), ("pols_if", (120,))]),
]


@pytest.mark.parametrize("bound, ref, s_point, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, ref, s_point, calls):
    """A NaN that reaches a bound written second stays NaN, and is not read as the bound.

    ``min`` keeps its first argument unless a later one compares smaller, and ``max`` unless
    a later one compares larger, in modelx and compiled alike, and no comparison with NaN
    holds, so with its bound first each would turn a NaN into the bound.  Each is written
    with its bound second (:data:`NAN_BOUNDS`): the mortality cap and the decline's as
    ``Term_JP_S`` writes them since M0, and the selective-lapse loading's ``max``, which
    ``Term_JP_S`` writes bound first, here value first, its value a float that is never
    ``-0.0``.  The Reference that feeds it is set to NaN on a model read for the test, and
    every call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        setattr(model.Projection, ref, float("nan"))
        p = _row(model, "twin", s_point, 0)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN {ref}: {lost}"
    finally:
        model.close()


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing but the two that
    carry the count, and ``claims`` at each kind of :data:`KINDS`, the total ``ALL`` among
    them, in every month before issue
    and at ``t = proj_len()``, the first month after cover, which the count's look-ahead
    reads, against :data:`OUTSIDE_COVER`; the counts carried, ``pols_if``, ``"BEF_NB"`` and
    ``"BEF_DECR"``, the cohort's share and the two pools, 0 before issue, and ``pols_if``
    and the cohort's share the survivors, a number above 0, at ``t = proj_len()`` on a
    point whose count is not 0.  Then whether any of :data:`IN_COVER_ONLY` was evaluated at
    a month outside cover on the way, which only a fresh ItemSpace can say.  A cell that
    raises is reported as a fault too, so the scan goes on.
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
        for name in ("pols_if", "cohort_frac", "pols_lapse_pool", "cohort_pool_frac"):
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
    if p.policy_count() > 0.0:
        for name in ("pols_if", "cohort_frac"):
            got = ask(name, (end,), None)
            if got is not None and not got > 0.0:
                faults.append(f"{where}: {name}({end}) = {got!r}, not the survivors")
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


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
# infinite, Python's power and C's alike from a base that is not a finite number, and so
# the cash flow statement's residual NaN, inf - inf where the expense is infinite, and
# every check of the counts holds.  Before it the power is 1, NaN to the power 0 among
# them.  inflation_factor calls Python's own power only where its own is infinite from a
# finite base (OVERFLOWS): from these it carries the NaN or the infinity on, as E did,
# where without the finite-base half it would raise the float Python's power returns,
# which is no exception (USLIB-SEC-PLAN.md, *Record -- M22*; JPLIB-SEC-PLAN.md §4).  No
# input the frame accepts reaches the premium level's residual, a per-policy premium the
# tables give.  The infinite inflation, the second value of the inflation whose NaN runs
# by default, runs on the full grid (J6).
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
    holds, so a NaN residual fails it, as ``Term_JP_S``'s does; none writes a bound first,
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
    finally:
        shipped.close()
        model.close()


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
    ``Term_JP_S``'s is; but no input the frame accepts gives the premium level a NaN
    residual, so each residual's formula is replaced, on a model read for the test, by one
    that is NaN at one index and 0 at every other: the first of the check's own range,
    ``t = 0``, then its last, ``proj_len() - 1`` (the range :func:`_check_args`'s), as
    ``WholeLife_JP_SEC``'s test does.  On every committed point the residual is NaN at
    that index and at no other of the range, and the check is the bool False each time,
    where with its own formula it is True.  A check that asked whether any residual was
    past its tolerance, ``not abs(r) > tol``, would pass NaN, and a loop that stopped a
    month short, or started one late, would pass the month it skips.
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
                _release(model, key)
    finally:
        model.close()


def test_every_guarded_cell_holds_its_outside_cover_value(spliced):
    """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

    On every committed point, in every month before issue and in the first month after
    cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that evaluates
    nothing else; the count carried, the cohort's share and the pools are 0 before issue
    and the survivors at ``t = proj_len()``, as ``Term_JP_S``'s ``pols_if(proj_len())``
    is.  So afterwards none of :data:`IN_COVER_ONLY` may hold a value from before issue:
    ``is_active``'s docstring promises that outside cover no count evaluates a rate, and no
    table is read at an attained age, a policy year or a term the policy does not have.

    The committed table's one point issued after the valuation date is the waiver point, so
    the same scan runs on the splice's future rows, the core's or, with
    ``JPLIB_SEC_FULL=1``, all of them: a 歳満了 annual payer, the truncated point, every
    module on an annual payer and a 歳満了 point under current_term among them.  Each row
    is made afresh first and released after.

    Several of these guards change no number the frame shows: once the counts are zero
    outside cover, every cash flow is too, and an unguarded value multiplies a zero count.
    They are held here because they are what the docstrings promise a caller, and because
    the C step needs them: a table read at an age or a policy year the policy does not have
    would wrap round in a compiled model rather than fail (USLIB-SEC-PLAN.md F4, R1).
    """
    faults = []
    model = mx.read_model(model_path(SEC), name=_name("cover"))
    try:
        table = model.Data.model_point_table()
        for key, point_id in zip(point_keys(model), table.index):
            faults += _outside_cover_faults(projection(model, key), f"point {point_id}")
    finally:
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


def test_the_points_sum_row_by_row_into_a_block(spliced):
    """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

    S point 1's twin, the point restated at month 12 and the point issued 12 months on,
    summed as ``run_sec.py --block`` sums them, are indexed 0..611 and equal S's frame added
    to itself moved 12 months earlier and 12 months later.  A model whose frames sat on the
    policy clock would fail it.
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
    sdf = _point(s, 1).result_cf()
    expected = pd.concat([sdf, sdf.set_axis(sdf.index - 12).loc[0:],
                          sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
    assert list(block.index) == list(range(612))
    assert frame_mismatches(expected, block) == []


# The labels an extract carries in the test below: the committed points' in reverse, from
# 118 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(118, 100, -1))


def _extract():
    """The committed table and pool as an administration extract would hold them: without
    the generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    relabel = dict(zip(extract.index, EXTRACT_LABELS))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    pool = _committed_pool()
    pool["point_id"] = pool["point_id"].map(relabel)
    return extract, pool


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
            _release(model, key)
    finally:
        model.close()
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "JP-TL-0001-M130"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 130).pols_if(0)
    assert out.splitlines()[:2] == [
        f"model point {label}: JP-TL-0001-M130 - M30 nen manryo (renewable) 10-year term "
        f"to attained age 80, cover 10,000,000 JPY, monthly mode, ceiling boundary",
        f"at the valuation date: in force 130 months: policy year 11, term 2, attained age "
        f"40, {count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "JP-TL-0001-M599"][0]
    moved = _set("duration_mth", [last], 601)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, pool),
                          name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 601 is at or past the end of cover, "
                 f"policy month 600")
    finally:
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


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, term {p.term_index(0)}, "
            f"attained age {p.age(0)}, {p.pols_if(0):.6f} in force")


def test_run_sec_prints_a_point_and_the_block(sec_model):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 6, the 歳満了 living-needs
    point; point 10, restated in force at S's month 130, with its premium carried; and
    point 18, to be issued 13 months on: each with the lines that say where its row came
    from and where it stands, which only the committed table's generator columns can say.
    And the block: a line for each of the 18 points, in table order, its first twelve rows,
    which must be the committed points' frames summed row by row, as this test sums them,
    and those frames summed into projection years, each year's count the one in force in
    its first month.  Nothing else runs the runner on the committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:3] == [
        "model point 1: JP-TL-0001 (S's JP-TL-0001) - M30 nen manryo (renewable) 10-year "
        "term to attained age 80, cover 10,000,000 JPY, monthly mode, ceiling boundary",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 600 months from the valuation date (t = 0..599); cover ends at policy "
        "month 600"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    count = _row(sec_model, "derived", 1, 130).pols_if(0)
    for point_id, lines in (
            ("6", ["model point 6: JP-TL-0006 (S's JP-TL-0006) - F45 sai manryo (fixed) "
                   "15-year term, cover 3,000,000 JPY, monthly mode, ceiling boundary, "
                   "living needs",
                   "at the valuation date: issued at the valuation date, t = 0"]),
            ("10", ["model point 10: JP-TL-0001-M130 (S's JP-TL-0001 at its month 130) - "
                    "M30 nen manryo (renewable) 10-year term to attained age 80, cover "
                    "10,000,000 JPY, monthly mode, ceiling boundary",
                    f"at the valuation date: in force 130 months: policy year 11, term 2, "
                    f"attained age 40, {count:.6f} in force",
                    "proj_len = 470 months from the valuation date (t = 0..469); cover ends "
                    "at policy month 600",
                    "premium at t = 0: 1,823 JPY/month, the term under way's, carried"]),
            ("18", ["model point 18: JP-TL-0007-F13 (S's JP-TL-0007, issued 13 months on) "
                    "- M50 nen manryo (renewable) 10-year term to attained age 80, cover "
                    "5,000,000 JPY, semiannual mode, ceiling boundary, waiver",
                    "at the valuation date: to be issued at t = 13, 13 months after the "
                    "valuation date"])):
        assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [projection(sec_model, key) for key in point_keys(sec_model)]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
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

    The runner is uklib Term's as it stands, ``--cython``, ``--build`` and ``_tool()``
    included (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Carried into Phase 1*;
    UKLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changed nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root,
    beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the library
    build as the source repository does; at stage E it stopped there with the tool's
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
    outside the parentheses of the column, ``mort_rate_at_age`` of ``mort_rate_at_age(x)``;
    a cell of two names, ``decline_beta, decline_max``, maps both.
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


# What only Term_JP_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.Term_JP_S\.|``t = 0`` is the first projected month"
                   r"|unit is the \*\*policy month\*\*|``t >= 12``|``t == 0``")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only Term_JP_S is.

    Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so that a
    phrase split across a line break still matches.  The Projection docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table, the pool and the
    product.  The symbol map in it maps every cell running in force adds, which are exactly
    the cells ``Term_JP_S`` lacks, and names nothing the model lacks: every name in it is a
    cell or a Reference.  No row of a simple table in any docstring puts text between two of
    its columns (:func:`_table_overruns`), which would drop the table from the rendered
    page.  And no docstring says what :data:`STALE` matches.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, POOL,
                   "更新"):
        assert phrase in flat["Projection"], phrase
    for phrase in ("mechanics demonstration", "external", "once per model"):
        assert phrase in flat["model"], phrase
    assert set(NEW_CELLS) == set(sec_model.Projection.cells) - set(s_model.Projection.cells)
    mapped = _mapped_cells(sec_model.Projection.doc)
    missing = [cells for cells in NEW_CELLS if cells not in mapped]
    assert not missing, f"the symbol map does not map {missing}"
    known = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
    unknown = sorted(mapped - known)
    assert not unknown, f"the symbol map names what the model lacks: {unknown}"
    overruns = {where: rows for where, rows in ((where, _table_overruns(doc))
                                                for where, doc in _docs(sec_model)) if rows}
    assert not overruns, f"table rows that run into a column gap: {overruns}"
    stale = sorted(where for where, doc in flat.items() if STALE.search(doc))
    assert not stale, f"docstrings that describe Term_JP_S: {stale}"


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


def test_the_sec_model_reads_the_s_tables_in_place(sec_model, s_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's with
    ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added, the
    pool's: an edit to a table reaches both models, and the two can never drift apart.
    """
    assert sec_model.Data.input_dir() == s_model.Data.input_dir()
    files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE, "lapse_pool_file": POOL}


def test_the_core_grid_reaches_every_branch(spliced, splice_records):
    """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

    The default run thins the splice to a core (the module docstring), and this test is
    what keeps the thinning from costing a branch.  First, statically, over S's table with
    the variants, each property below holds of some core case: both term shapes, both
    sexes, every payment mode, both contract boundaries, each module, every module
    together, a 20-year term and the truncated final term; and each kind of valuation
    month: the first months, a full pool and its first expiry, an anniversary, a term's
    last month, its first and its second, the living-needs bar's edges and the last
    covered month.  And of some core future case: issued off the valuation anniversaries
    and on them, more than a year on, each term shape, the waiver, an annual payer and
    current_term.

    Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
    :data:`IN_FRAME`, what no column of the table shows: every opening-state column in use,
    the pool partly and wholly filled, a renewal and its commission at ``t = 0``; and every
    branch and both sides of every ``min`` and ``max`` the full grid reaches: the lapse
    table's last year, the loading's argument either side of 0, a decline from a carried
    premium and from today's scale, an expiry out of the opening pool and out of the
    frame's, a reinstatement, a renewal in the frame, the living-needs bar, each mode's
    months between premiums, a waiver entrant and the frame's end at each boundary.

    Each core row's branches were recorded by the T2 or T3 case that compared it
    (:func:`_settle`), and a row no case has recorded is evaluated here.  With
    ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach nothing
    the core does not.
    """
    s_table = _s_table_with_variants()

    def at(p, column):
        return s_table.at[p, column]

    def term_months(p):
        return 12 * (int(at(p, "term_y")) if at(p, "term_type") == "nen"
                     else int(at(p, "expiry_age")) - int(at(p, "issue_age")))

    splices = {
        **{f"the {s} shape": (lambda k, p, d, s=s: at(p, "term_type") == s)
           for s in ("nen", "sai")},
        **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
        **{f"{m} mode": (lambda k, p, d, m=m: at(p, "premium_mode") == m)
           for m in ("monthly", "semiannual", "annual")},
        **{f"the {b} boundary": (lambda k, p, d, b=b: at(p, "contract_boundary") == b)
           for b in ("ceiling", "current_term")},
        **{f"the {m} module": (lambda k, p, d, m=m: at(p, m) == 1)
           for m in ("living_needs", "wop", "reinstatement")},
        "every module together": lambda k, p, d: all(
            at(p, m) == 1 for m in ("living_needs", "wop", "reinstatement")),
        "a 20-year term": lambda k, p, d: at(p, "term_type") == "nen" and at(
            p, "term_y") == 20,
        "the truncated final term": lambda k, p, d: (
            at(p, "term_type") == "nen" and d >= 480 and COVER[p] == 540),
        "in the second month": lambda k, p, d: d == 1,
        "a full pool": lambda k, p, d: d >= 36,
        "on an anniversary": lambda k, p, d: d % 12 == 0,
        "in a term's last month": lambda k, p, d: (d + 1) % term_months(p) == 0,
        "in a renewal month": lambda k, p, d: (
            at(p, "term_type") == "nen" and d % term_months(p) == 0),
        "in a term's second month": lambda k, p, d: d % term_months(p) == 1,
        "the month before the living-needs bar": lambda k, p, d: (
            at(p, "living_needs") == 1 and d == COVER[p] - 13),
        "in the living-needs bar": lambda k, p, d: (
            at(p, "living_needs") == 1 and d >= COVER[p] - 12),
        "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
    }
    futures = {
        "issued off the anniversaries": lambda p, k: k % 12 != 0,
        "issued on them": lambda p, k: k % 12 == 0,
        "issued more than a year on": lambda p, k: k > 12,
        **{f"the {s} shape": (lambda p, k, s=s: at(p, "term_type") == s)
           for s in ("nen", "sai")},
        "the waiver": lambda p, k: at(p, "wop") == 1,
        "an annual payer": lambda p, k: at(p, "premium_mode") == "annual",
        "current_term": lambda p, k: at(p, "contract_boundary") == "current_term",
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
        assert beyond <= reached, f"the full grid alone reaches: {sorted(beyond - reached)}"


# ---------------------------------------------------------------------------
# The C step's representation (JPLIB-SEC-PLAN.md §6.1, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing and a
# kind are int codes, and the claims total is a code of its own (R9, R12); and every sum
# Term_JP_S takes with Python's sum is written out as the loop sum runs.  These tests hold
# the representation in modelx, with no compiler, in seconds: the compiled section after
# the fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_jp.py's SUM_COMPENSATES reads
# it.  The pool's two sums, qbar and the anchor's qbar sum their terms as Term_JP_S's sum()
# does, written out, so they are S's bits only where sum() compensates.  Python 3.11's
# sum() adds left to right, and there S's sums part from these in many of their months and
# keys: the sums' bit test holds the rest and skips the bits there, with this reason.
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


def test_the_all_total_is_s_total_bit_for_bit(sec_model, s_model):
    """``claims(t, ALL)`` is ``Term_JP_S``'s ``claims(t)``, its ``sum``, to the last bit.

    S totals its three kinds with Python's ``sum``, which compensates from Python 3.12, and
    the total here is written left to right from ``0.0`` (``Projection.claims``), which is
    ``sum``'s float wherever at most two kinds are non-zero in a month, on any Python
    (USLIB-SEC-PLAN.md R12; §6.2, *Record -- M4*: three or more take the compensated sum
    written out).  So the kinds non-zero together are counted, in every month of every
    committed point's frame and the month after it: never three, the lapse kind being 0.0
    in every month by the product's design, and two, the death claim and the living-needs
    acceleration, in some month, which is asserted, so that the count is no vacuous one.
    The total is compared by ``float.hex`` with ``sum`` of the row's own three kinds there;
    and on every twin of S's new business, whose kinds are S's to the last bit, with S's
    ``claims(t)`` itself.  T1 compares the totals to 1e-9; this compares their bits.

    The twins' kinds are S's bits only where ``sum`` compensates, from Python 3.12: the
    reinstatement point's counts read the 復活 pool's sum, which on Python 3.11
    (:data:`SUM_COMPENSATES`) adds left to right in S and parts from this model's in its
    last bits, and its claims with them.  There the kinds counted and the total against its
    row's own kinds are held, which at most two kinds non-zero leaves ``sum``'s on any
    Python, and the twins' bits skip, naming Python 3.11 (:data:`SUM_311`).
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS if kind != "ALL"]
    found, bits, counts = [], [], {0: 0, 1: 0, 2: 0, 3: 0}
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, kind) for kind in kinds]
            counts[sum(v != 0.0 for v in values)] += 1
            if values[2] != 0.0:
                found.append(f"point {point_id}, t = {t}: the lapse kind is {values[2]!r}")
            if p.claims(t, total).hex() != sum(values).hex():
                found.append(f"point {point_id}, t = {t}: {p.claims(t, total)!r}, the "
                             f"kinds' sum {sum(values)!r}")
    assert counts[3] == 0 and counts[2] > 0 and counts[1] > 0 and counts[0] > 0, counts
    assert not found, found[:10]
    _hold_the_sums_bits()
    for point_id in table.index[table["row_kind"] == "twin"]:
        s, p = _point(s_model, point_id), _point(sec_model, point_id)
        for t in range(p.proj_len()):
            if p.claims(t, total).hex() != s.claims(t).hex():
                bits.append(f"point {point_id}, t = {t}: {p.claims(t, total)!r}, S "
                            f"{s.claims(t)!r}")
    assert not bits, bits[:10]


def _plain(terms):
    """``terms`` added left to right from ``0``, as Python 3.11's ``sum`` adds them."""
    total = 0
    for x in terms:
        total = total + x
    return total


def test_the_sums_are_s_sums_bit_for_bit(sec_model, s_model):
    """The four sums ``Term_JP_S`` takes with ``sum`` are S's floats to the last bit.

    S sums with Python's ``sum``, which compensates from Python 3.12, Neumaier's
    improvement of Kahan's summation, and a compiled cell cannot call it, so each sum here
    is that loop written out (``Projection.mort_table_mean``): the 復活 pool's frame
    vintages, ``pols_lapse_pool``; the same on the issued cohort's share,
    ``cohort_pool_frac``, which on a twin, counting one policy issued, is S's pool; the
    premium extension's ``qbar``, ``mort_table_mean``; and the anchor cell's,
    ``mort_table_mean_anchor``, S's ``mort_table_mean`` at the anchor's ages.  Nothing else
    sees the loops: T1 and T2 compare to 1e-9, the fingerprint covers the reports alone,
    and C4 compares two engines that run the same loop; and a plain sum leaves every check
    closing.  So on every twin of S's points, each sum is compared with S's by
    ``float.hex``: the two pools in every month of the frame and the month after it, every
    ``qbar`` at each term start age and length S cached once its reports ran, and the
    anchor's of the point's sex.

    First, what rests on no ``sum``: each agrees with S's to 1e-12, and every kind is
    compared.  Then, where ``sum()`` adds left to right, on Python 3.11
    (:data:`SUM_COMPENSATES`), S's sums are plain and these are not, and the bits skip,
    naming Python 3.11 (:data:`SUM_311`).  Elsewhere every bit must agree, S's empty
    sum, the int 0 of the pool in a twin's first month, read as 0.0, and S's sums must part
    from a plain sum of the same terms on some month of the pool and some key of ``qbar``,
    so that the comparison can fail.
    """
    rows, apart, plain_apart = [], [], {"pool": 0, "qbar": 0}
    for point_id in _committed().index[_committed()["row_kind"] == "twin"]:
        s, p = _point(s_model, point_id), _point(sec_model, point_id)
        s.result_cf()
        rho = s.reinstate_rate_mth()
        w = s.reinstate_window_m()
        for t in range(p.proj_len() + 1):
            want = s.pols_lapse_pool(t)
            rows.append(("pool", point_id, t, p.pols_lapse_pool(t), want))
            rows.append(("cohort pool", point_id, t, p.cohort_pool_frac(t), want))
            terms = [s.pols_lapse(u) * (1.0 - rho) ** (t - 1 - u)
                     for u in range(max(0, t - w), t)]
            plain_apart["pool"] += float(_plain(terms)) != want
        for x, m in _cached_args(s.cells["mort_table_mean"]):
            want = s.mort_table_mean(x, m)
            rows.append(("qbar", point_id, (x, m), p.mort_table_mean(x, m), want))
            plain = _plain(s.mort_rate_at_age(a) for a in range(x, x + m)) / float(m)
            plain_apart["qbar"] += plain != want
        sex = p.sex()
        anchor = s_model.Data.prem_anchor_table().loc[sex]
        want = s.mort_table_mean(int(anchor["issue_age"]), int(anchor["term_y"]))
        rows.append(("anchor qbar", point_id, sex, p.mort_table_mean_anchor(), want))
    kinds = {row[0] for row in rows}
    assert kinds == {"pool", "cohort pool", "qbar", "anchor qbar"}, kinds
    assert all(mine == pytest.approx(want, rel=1e-12, abs=0.0)
               for _, _, _, mine, want in rows), "a sum parts from S's by more than 1e-12"
    _hold_the_sums_bits()
    apart = [f"{kind}, point {point_id}, {key}: {mine!r}, S {want!r}"
             for kind, point_id, key, mine, want in rows
             if float(mine).hex() != float(want).hex()]
    assert not apart, f"{len(apart)} sums apart, first: {apart[:10]}"
    assert plain_apart["pool"] and plain_apart["qbar"], plain_apart


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex; each term shape; each premium mode; each contract boundary; each
# module flag both ways; and the numbers Term_JP_S reads with int, the issue age, the
# 年満了 term and the ceiling, written with a fraction, which int truncates: each fraction
# above .5, so that a decode that rounded would part, the issue age on a 歳満了 point too,
# whose term is its expiry less it.
DECODED = [
    (1, {"sex": "M"}), (2, {"sex": "F"}),
    (1, {"term_type": "nen"}), (3, {"term_type": "sai"}),
    (1, {"premium_mode": "monthly"}), (7, {"premium_mode": "semiannual"}),
    (3, {"premium_mode": "annual"}),
    (1, {"contract_boundary": "ceiling"}), (5, {"contract_boundary": "current_term"}),
    (6, {"living_needs": 1}), (1, {"living_needs": 0}),
    (7, {"wop": 1}), (1, {"wop": 0}),
    (8, {"reinstatement": 1}), (1, {"reinstatement": 0}),
    (1, {"issue_age": 30.7}), (3, {"issue_age": 40.6}), (1, {"term_y": 10.6}),
    (4, {"renew_ceiling": 80.9}),
]

# The cells each decoded point is compared on, Term_JP_S's own, which read the text or
# the number themselves, and their decodes here, each against S's reading of the text.
DECODING_CELLS = ("sex", "term_type", "premium_mode", "contract_boundary", "living_needs",
                  "wop", "reinstatement", "prem_mode_months", "age_at_entry",
                  "policy_term", "renew_ceiling", "term_months", "horizon_ceiling",
                  "sum_assured")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_nen": lambda s: s.term_type() == "nen",
           "is_current_term": lambda s: s.contract_boundary() == "current_term"}


def test_every_decode_is_term_jp_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Term_JP_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's.  On each pair every cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels among them;
    each decode of :data:`DECODES` is S's comparison of the text, as an int or a bool;
    each number S reads with ``int``, the issue age, the term and the ceiling, is S's
    ``int`` of its column, a fraction truncated; and the sex's row of the mortality table,
    ``sex_code()``, holds S's rate for that sex at every age of the table, at the age less
    the table's first, so that ``mort_rate_at_age`` is S's at every age a frame reads.  T1
    and the splice see these through the cells that use them, at the values their points
    carry; this sees every value, on its own.
    """
    s_table = _s_table()
    rows = []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"JP-TL-8{i:03d}")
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
        rates = s.Data.mort_table()["mort_rate"]
        array = sec.Data.mort_table_array()
        for (base, changes), key, label in zip(DECODED, point_keys(sec), table.index):
            case = f"S point {base} with {changes}"
            sp, p = projection(s, label), projection(sec, key)
            for cell in DECODING_CELLS:
                want, got = sp.cells[cell](), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            row, first = p.sex_code(), sec.Data.mort_age_first()
            for a in range(first, sec.Data.mort_age_last() + 1):
                want = rates.loc[(sp.sex(), a)]
                if array[row, a - first] != want:
                    found.append(f"{case}: row {row} at age {a} is "
                                 f"{array[row, a - first]!r}, S's rate {want!r}")
    finally:
        if sec is not None:
            sec.close()
        s.close()
    assert not found, found[:20]


# A point holding fewer lags than the pool's width, which the padding test adds to the
# extract: S point 1 restated in force at its month 20, which holds lags 1 to 20 where the
# committed points in force hold 36, under a label of its own, below the extract's.
YOUNG_POOL = (1, 20)
YOUNG_LABEL = 100


def _young_pool_row(s_model):
    """The row of :data:`YOUNG_POOL`, generated from S and without the generator's columns,
    labelled :data:`YOUNG_LABEL`, and its pool's rows, labelled with it: ``(row, pool)``."""
    spec = dataclasses.replace(SPEC, derived=(YOUNG_POOL,), future=())
    rows, companions = build_sec_table(spec, s_model)
    row = rows[rows["row_kind"] == "derived"].set_index("point_id")
    assert len(row) == 1, row
    pool = companions[POOL]
    pool = pool[pool["point_id"] == row.index[0]].assign(point_id=YOUNG_LABEL)
    row = row.drop(columns=list(generated_columns(SPEC)))
    row.index = pd.Index([YOUNG_LABEL], name="point_id")
    return row, pool


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model, s_model, tmp_path):
    """The padding is NaN, and each array's one reader refuses a key outside it, by name, at
    both ends.

    ``Data`` tables the lapse rates from policy year 0, and pads what no file holds with
    NaN, as its docstring says, so that a read past a check, were one lost, would make
    every number after it NaN rather than another key's value: year 0.  The pool, by point
    and lag, in each of its two columns, the lives counted and per policy issued, holds NaN
    at lag 0, past a point's last lag and on a point not in force.  Inside, nothing is NaN.
    The mortality rates it tables from the table's first age, 20 as shipped, and pads
    nothing (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`).

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its array before it reads it, at both ends, naming the point and the key: a lag the
    point's pool does not hold, below 1 or past its last, in either column, on a point
    holding the pool's
    whole width, 36 lags, and on one holding fewer, :data:`YOUNG_POOL`, 20, whose lag 21
    lies inside the width, where the array holds NaN; an attained age below the mortality
    table's first and past its last; and an age of the anchor cell's term the table lacks
    on either side of it, on a copy of the table cut to the ages 31 to 55, the female
    anchor's from 30 below it and the male anchor's to 59 above it.
    """
    data = sec_model.Data
    mort = data.mort_table_array()
    first, last = data.mort_age_first(), data.mort_age_last()
    assert mort.shape == (2, last - first + 1) and (first, last) == (20, 80)
    assert not np.isnan(mort).any()
    lapse = data.lapse_table_array()
    assert lapse.shape == (data.lapse_last_year() + 1,) and np.isnan(lapse[0])
    assert not np.isnan(lapse[1:]).any()
    held = data.lapse_pool_count()
    for pool in (data.lapse_pool_init(), data.lapse_pool_frac_init()):
        assert pool.shape == (len(_committed()), data.lapse_pool_max() + 1) == (18, 37)
        for i in range(pool.shape[0]):
            assert np.isnan(pool[i, 0]) and np.isnan(pool[i, held[i] + 1:]).all(), i
            assert not np.isnan(pool[i, 1:held[i] + 1]).any(), i
    extract, moved = _extract()
    young, young_pool = _young_pool_row(s_model)
    assert YOUNG_LABEL not in extract.index and len(young_pool) == YOUNG_POOL[1]
    extract, moved = pd.concat([extract, young]), pd.concat([moved, young_pool],
                                                            ignore_index=True)
    renewed = extract.index[extract["policy_id"] == "JP-TL-0001-M130"][0]
    female = extract.index[extract["policy_id"] == "JP-TL-0002"][0]
    model = mx.read_model(_sec_inputs(tmp_path, extract, moved), name=_name("padded"))
    try:
        p, q = _point(model, renewed), _point(model, YOUNG_LABEL)
        position = list(extract.index).index(renewed)
        assert p.point_id() == renewed != point_keys(model)[position] + 1
        width = model.Data.lapse_pool_max() + 1
        row = list(extract.index).index(YOUNG_LABEL)
        assert width == 37 and np.isnan(model.Data.lapse_pool_init()[row, 21:]).all()
        assert np.isnan(model.Data.lapse_pool_frac_init()[row, 21:]).all()
        for column in ("lapse_pool_init", "lapse_pool_frac_init"):
            for point, lags in ((p, (0, 37)), (q, (0, 21))):
                for lag in lags:
                    _refused(lambda: point.cells[column](lag),
                             f"point_id {point.point_id()}: lapse_pool_sec.csv holds no "
                             f"lag {lag}")
            for point, lag in ((p, 36), (q, 20)):
                want = moved.loc[(moved["point_id"] == point.point_id())
                                 & (moved["lag"] == lag), column]
                assert point.cells[column](lag) == pytest.approx(want.item(), rel=1e-15)
        for age in (19, 81):
            _refused(lambda: p.mort_rate_at_age(age),
                     f"point_id {renewed}: mort_table.csv has no rate at attained age {age}")
    finally:
        model.close()
    cut = {MORT: _dropped(lambda t: (t["age"] < 31) | (t["age"] > 55))}
    model = mx.read_model(_sec_inputs(tmp_path / "cut", extract, moved, cut),
                          name=_name("padded_cut"))
    try:
        for point, age in ((female, 30), (renewed, 56)):
            _refused(lambda: _point(model, point).mort_table_mean_anchor(),
                     f"point_id {point}: mort_table.csv has no rate at attained age {age}")
    finally:
        model.close()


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
    before, by the mortality reader, its whole message held.  The compiled model's
    array and the first point's frame are held alike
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
                                      f"rate at attained age 30")
    finally:
        model.close()


# Data's readers and checks, each a DataFrame or a path, which only the label accessors,
# the reports and Data's own cells read.  Every other Data cell is a vector or an int in
# the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "lapse_pool", "mort_table", "lapse_table",
           "prem_rate_table", "prem_anchor_table")


def _vector_kinds():
    """The Data docstring's table of its vectors, as {cell: "int64", "float64" or "int"}.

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
    """Every ``Data`` cell but the readers is the int64 or float64 array, or the int, that
    the Data docstring's table of its vectors states.

    That is what compiles to a typed memoryview or a C ``long long`` (the Data docstring):
    an array of bools, objects or text compiles as a Python object, and so does a check
    returned as a numpy int.  The typing guard, C3, finds that in the compiled model's
    declarations; this finds it in seconds, in every run, naming the cell.  And each
    vector is of R5's kind, int64 for ages, months, terms, codes, flags and keys, float64
    for counts, amounts, rates and shares, as the table states it: a month held as a
    float64 reads the same numbers, and compiled reads a double through ``int()``, Python
    arithmetic, which neither C3 nor C5 sees.  Every cell is in the table, and every cell
    the table names is a cell.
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
        if kind == "int":
            if type(value) is not int:
                found.append(f"{name}: {type(value).__name__}, not an int")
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
    mortality table's ages, its first to its last, ``[policy year]``, ``[cell]`` the
    published premium cells, ``[sex]``, and ``scalar`` an int, and the vector must have
    that shape.  The From column must name only columns of the table the vector reads,
    the model point table or, for a premium vector, the premium table, or their values,
    and only files ``Data`` reads; and where it names one column alone, as read, ``0/1``
    or ``0.0 where blank``, the vector must be that column, element by element, the
    anchor's by sex.  And the *Codes* table must list exactly the timings and the kinds,
    each with the value the model's Reference of that name holds and the cell it is a
    code of.  A table the docutils build renders without a fault can still say what the
    model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    prem = data.prem_rate_table().reset_index()
    anchors = data.prem_anchor_table()
    n = len(table)
    ages = data.mort_age_last() - data.mort_age_first() + 1
    shapes = {"[point]": (n,), "[point, lag]": (n, data.lapse_pool_max() + 1),
              "[sex, age]": (2, ages),
              "[policy year]": (data.lapse_last_year() + 1,),
              "[cell]": (data.prem_cell_count(),), "[sex]": (2,), "scalar": ()}
    files = {data.model_point_file, data.lapse_pool_file, data.mort_table_file,
             data.lapse_table_file, data.prem_rate_file}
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
        source_table = prem if shape in ("[cell]", "[sex]") else table
        known = set(source_table.columns) | {
            v for c in source_table.columns
            if not pd.api.types.is_numeric_dtype(source_table[c])
            for v in source_table[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"(the anchor's )?``(\w+)``(, 0/1|, 0\.0 where blank)?", came)
        if alone:
            column = alone.group(2)
            if alone.group(1):
                want = anchors.loc[["M", "F"], column].to_numpy(dtype=dtype)
            else:
                cells = pd.to_numeric(source_table[column], errors="coerce")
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
    outside :func:`jp_sec_support.reporting_cells` returns exactly an ``int``, a ``float``
    or a ``bool``.
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cell in space.cells.items()
                   if not cell.parameters and name not in reporting)
    assert {"point_id", "sex_code", "is_nen", "is_current_term", "prem_mode_months",
            "policy_term", "duration_mth_init", "mort_table_mean_anchor"} <= set(names)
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


def _expiry_menu():
    """The 歳満了 expiries ``Data.model_point_table`` admits, read from its formula: the
    literal tuple of ints its ``isin`` holds the ``expiry_age`` column to."""
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    func = next(node for node in ast.parse(source).body
                if isinstance(node, ast.FunctionDef) and node.name == "model_point_table")
    found = [tuple(e.value for e in node.args[0].elts) for node in ast.walk(func)
             if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "isin"
             and node.args and isinstance(node.args[0], ast.Tuple)
             and all(isinstance(e, ast.Constant) and type(e.value) is int
                     for e in node.args[0].elts)]
    assert len(found) == 1, found
    return found[0]


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    extremes holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (renew_ceiling_max - issue_age_min) +
    future_horizon_mth + 2``; ``k`` to ``ceil((renew_ceiling_max - issue_age_min) /
    term_y_min) + 1``; ``lag`` to ``12 * (renew_ceiling_max - issue_age_min)``; ``x`` to
    ``renew_ceiling_max + 1``; and ``(x, m)`` to ``renew_ceiling_max`` by
    ``renew_ceiling_max - issue_age_min + 1``.  The 歳満了 menu ``Data`` holds, read from
    its formula, must end no later than ``renew_ceiling_max``, which the sizes take for the
    end of the longest cover on either shape.  The two 2-D caches of ``t`` share one inner
    width, the timings' 5, the wider, since gcc refuses two widths of one outer size and
    MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record --
    M8*), and the third 2-D cache, ``(x, m)``'s, has an outer size of its own; and the
    codes are dense from 0, ints, as the caches index them.  A change to a bound or a size
    is derived again in the comment and here.  And each cell takes the parameters the
    comment sizes it by, read from the model's source: ``lag`` the pool's two accessors
    alone, ``k`` the term's four cells, ``x`` and ``(x, m)`` the mortality table's two
    readers, ``(t, timing)`` and ``(t, kind)`` the count and the claims, and ``t`` every
    other cell with a parameter, so that a cell renamed off its cache is held here as well
    as by C3 on a build (the review's finding 8).
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (renew_ceiling_max - issue_age_min) + future_horizon_mth + 2",
                    "ceil((renew_ceiling_max - issue_age_min) / term_y_min) + 1",
                    "12 * (renew_ceiling_max - issue_age_min)", "renew_ceiling_max + 1",
                    "renew_ceiling_max by renew_ceiling_max - issue_age_min + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    assert max(_expiry_menu()) <= proj["renew_ceiling_max"], _expiry_menu()
    years = proj["renew_ceiling_max"] - proj["issue_age_min"]
    t = 12 * years + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS))
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     "k": -(-years // proj["term_y_min"]) + 1, "lag": 12 * years,
                     "x": proj["renew_ceiling_max"] + 1,
                     ("x", "m"): (proj["renew_ceiling_max"], years + 1)}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width) == (842, 5)
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    taking = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            key = params[0] if len(params) == 1 else params
            taking.setdefault(key, set()).add(node.name)
    cells = {"lag": {"lapse_pool_init", "lapse_pool_frac_init"},
             "k": {"term_start_age", "term_len", "prem_rate_m_k", "premium_mth_pp_k"},
             "x": {"mort_rate_at_age"}, ("x", "m"): {"mort_table_mean"},
             ("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims"}}
    assert {key: names for key, names in taking.items() if key != "t"} == cells, taking
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    for names in cells.values():
        assert all(name in comment for name in names), names


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the last month of
    the longest cover, a 歳満了 point issued at 20 and covered to 80, needs the limit the
    comment states in the export, and the reports and checks the sample runs in ascending
    ``t`` less, from a script's top level (measured at M2).  The limit is four times the
    first, rounded up to the thousand.  No build can tell a lower limit above the reports'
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
# cover, whose pool rows go with its label (_not_held_pool); a timing and a kind no cell
# takes, each refused by the cell, as Term_JP_S's are, ValueError and its message.
NOT_HELD_POINT = 17
NOT_HELD = [
    ("a label with a fraction",
     lambda t: _set("duration_mth", [NOT_HELD_POINT], 601)(t).rename(
         index={NOT_HELD_POINT: 17.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [17.5] "
     "is not"),
    ("a label of 2**53", lambda t: _set("duration_mth", [NOT_HELD_POINT], 601)(t).rename(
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
    names a point: here the anchor cell in its last covered month, the table's seventeenth
    row, moved past its cover, a refusal of ``proj_len()``'s, which meets the label's own
    first, before ``proj_len()`` reads the pool, which holds none of its rows
    (:func:`_not_held_pool`).  A projection that names no point reads no label, and runs.
    And a timing or a kind no cell takes is refused by the cell, as ``Term_JP_S``'s are
    (:data:`NOT_HELD`), on point 1: compiled, a code past a cache raises ``IndexError``
    instead, which the compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t),
                         _not_held_pool if edit is not None else None)
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 600
    finally:
        model.close()


# A divisor the inputs the model accepts can bring to 0, as (case, the tables' edits, the
# References, the S point and the call that meets it): sel_lapse_ref, a Reference, which
# the selective-lapse factor divides the cohort's share by in every month in cover; a
# premium of 0 at today's scale, from a premium table with no policy fee and a rate of 0,
# which the decline at the end of the term divides the next term's premium by; an anchor
# cell of no years, whose mean the extension divides by its years; and an anchor whose
# mean is 0, the mortality table's rates 0 over its ages, which the extension divides by.
# Each raises Python's own ZeroDivisionError, "float division by zero", in Term_JP_S as
# here; compiled, where a division by a C double raises Cython's own words, "float
# division", the model checks each divisor first and raises Python's (USLIB-SEC-PLAN.md
# §7.3, *For M17 and later*, item 8; *Record -- M20*).
ZERO_FEE = {PREM: _then(_written("policy_fee_m", 0, _prem("M", 50)),
                        _written("rate_per_5m", 0.0, _prem("M", 30)))}
ZERO_DIVISORS = [
    ("a selective-lapse reference of 0", {}, {"sel_lapse_ref": 0.0}, 1, "result_cf", ()),
    ("a premium of 0 at today's scale", ZERO_FEE, {}, 1, "decline_rate", (119,)),
    ("an anchor cell of no years", {PREM: _written("term_y", 0, _prem("M", 50))}, {}, 3,
     "result_cf", ()),
    ("an anchor cell whose mean rate is 0",
     {MORT: _written("mort_rate", 0.0,
                     lambda t: (t["sex"] == "M") & (t["age"] >= 50) & (t["age"] < 60))},
     {}, 3, "result_cf", ()),
]


@pytest.mark.parametrize("case, edits, refs, s_point, cell, args", ZERO_DIVISORS,
                         ids=[c[0] for c in ZERO_DIVISORS])
def test_a_divisor_the_inputs_bring_to_0_raises_python_s_zero_division(
        tmp_path, case, edits, refs, s_point, cell, args):
    """Each divisor the accepted inputs can bring to 0 raises what ``Term_JP_S`` raises.

    ``Term_JP_S`` raises ``ZeroDivisionError: float division by zero`` at each of
    :data:`ZERO_DIVISORS`, Python's words, where a compiled division by a C double raises
    Cython's, ``float division``.  So each divisor is checked before the division, and
    raises Python's words in both engines: here S and this model, each read on the same
    edited tables with the same References, must raise the same error on the twin of the
    S point, through the same call.  The compiled refusal test holds the compiled model to
    the same.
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
            try:
                proj.cells[cell](*args)
                outcomes.append("returned")
            except Exception as err:            # the outcome compared
                outcomes.append(_raised(err))
        assert outcomes == ["ZeroDivisionError: float division by zero"] * 2, outcomes
    finally:
        sec.close()
        s.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16; and the decline's elasticity at 2,000, the anchor cell's
# first jump, 1,823 / 974, to that power.  Python's float power raises OverflowError past
# the largest float, where C's pow gives an infinity, so each cell calls Python's own power
# where its is infinite from a finite base and power, and raises the platform's message in
# both engines (USLIB-SEC-PLAN.md, *Record -- M22*).
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
    ("the decline's elasticity past the largest float", {"decline_beta": 2000.0}, 1,
     "decline_rate", (119,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns E's value, the infinity Term_JP_S's power gives;
# without that half it would raise the float Python's power returns, which is no exception,
# a TypeError in both engines.  It runs on the full grid, the NaN inflation of NAN_INPUTS
# holding the half by default (J6).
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
    ``Term_JP_S`` raises: Python's ``OverflowError``, on the twin of the S point, through
    the same call (:data:`OVERFLOWS`).  The compiled refusal test holds the compiled model,
    whose C power gives an infinity there, to the same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return, ``Term_JP_S``'s values on the twin, the infinity its power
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
            assert outcomes[0].startswith("OverflowError") and outcomes[2] == outcomes[0], (
                outcomes)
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
        sec.close()
        s.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M1 committed it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Term_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Term_JP_SEC's fingerprint, frozen from the model as M1 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Term_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (168.33328713043952, 1.0, (
                1.0, 0.4112741125174556, 0.17957316762682585, 0.07472354239110478,
                0.026231431242012104)),
            "premiums": (457507.038406802, 1292.4627794768119, (
                974.0, 749.7527071193216, 706.261268276306, 670.7185165025564,
                626.4328094904911)),
            "claims_death": (302433.42736328964, 847.9953587314958, (
                453.44640374422875, 381.3083901501493, 467.55922275717165,
                600.4348539177838, 782.8786136927226)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (907.3002820898689, 2.5439860761944875, (
                1.3603392112326862, 1.1439251704504478, 1.402677668271515,
                1.8013045617533514, 2.348635841078168)),
            "expenses": (78752.06065804578, 15333.333333333334, (
                15333.333333333334, 154.47798807666035, 76.00342429413676,
                35.99374432370022, 14.237969159446502)),
            "commissions": (28159.60608662026, 5844.0, (
                5844.0, 37.487635355966084, 35.31306341381531, 33.535925825127826,
                31.321640474524557)),
            "net_cf": (47254.64401675641, 20658.140076288793, (
                -20658.140076288793, 175.33476836609537, 125.9828801429108,
                -1.047312125808773, -204.35404967728078)),
        },
        "result_pols": {
            "pols_if": (168.33328713043952, 1.0, (
                1.0, 0.4112741125174556, 0.17957316762682585, 0.07472354239110478,
                0.026231431242012104)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03024334273632897, 8.479953587314958e-05, (
                4.534464037442287e-05, 3.813083901501493e-05, 4.6755922275717164e-05,
                6.004348539177838e-05, 7.828786136927226e-05)),
            "pols_lapse": (0.7901570147815974, 0.007828065365578082, (
                0.007828065365578082, 0.001754052554661638, 0.0007657373749115009,
                0.00031846362388091633, 0.00011155149355369176)),
            "pols_decline": (0.1535580505949833, 0.08235591104914257, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (28.364753658741265, 0.20432750142445083, (
                0.0, 0.07102249771546214, 0.030005930575427515, 0.012596345288084483,
                0.0045880161815552625)),
            "pols_payer": (168.33328713043952, 1.0, (
                1.0, 0.4112741125174556, 0.17957316762682585, 0.07472354239110478,
                0.026231431242012104)),
            "mort_rate": (4.201344000000001, 0.035232000000000006, (
                0.0005440000000000001, 0.001112, 0.00312, 0.009600000000000001,
                0.035232000000000006)),
            "mort_rate_mth": (0.3529095611572477, 0.0029845059023652087, (
                4.534464037442287e-05, 9.271392935872314e-05, 0.00026037254281152666,
                0.0008035417416041302, 0.0029845059023652087)),
            "lapse_rate": (30.9, 0.09, (
                0.09, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.638902079012428, 0.007828420342483211, (
                0.007828420342483211, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.6, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1800.0, 5.0, (
                1.0, 2.0, 3.0, 4.0, 5.0)),
            "prem_pp": (57005280.0, 286572.0, (
                11688.0, 21876.0, 47196.0, 107712.0, 286572.0)),
            "prem_due_pp": (4750440.0, 23881.0, (
                974.0, 1823.0, 3933.0, 8976.0, 23881.0)),
        },
    },
    2: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (169.64511895873386, 1.0, (
                1.0, 0.4123232155819634, 0.18147184977385578, 0.07815416164868405,
                0.031135697921019695)),
            "premiums": (300908.3362819591, 770.0, (
                770.0, 570.6553303654373, 481.6262892998132, 368.4968721735453,
                377.3646588027587)),
            "claims_death": (182788.36545490776, 474.2595507875049, (
                246.70013744065855, 274.9829853857266, 307.57889596755444,
                297.60832895797415, 445.4071201965831)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (548.3650963647233, 1.4227786523625148, (
                0.7401004123219757, 0.8249489561571798, 0.9227366879026633,
                0.8928249868739224, 1.3362213605897493)),
            "expenses": (79362.80062816327, 15333.333333333334, (
                15333.333333333334, 154.8720399407522, 76.80703179701439, 37.64624671421818,
                16.899920658820925)),
            "commissions": (19222.857812157847, 4620.0, (
                4620.0, 28.532766518271867, 24.081314464990662, 18.424843608677264,
                18.868232940137936)),
            "net_cf": (18985.947290365482, 19430.773571186313, (
                -19430.773571186313, 111.44258956452947, 72.23631038235104,
                13.92462790580177, -105.146836353373)),
        },
        "result_pols": {
            "pols_if": (169.64511895873386, 1.0, (
                1.0, 0.4123232155819634, 0.18147184977385578, 0.07815416164868405,
                0.031135697921019695)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.018278836545490777, 4.742595507875049e-05, (
                2.4670013744065855e-05, 2.749829853857266e-05, 3.075788959675544e-05,
                2.9760832895797416e-05, 4.454071201965831e-05)),
            "pols_lapse": (0.7958238610495343, 0.007828227215245767, (
                0.007828227215245767, 0.0017585726648368268, 0.0007739040962350364,
                0.0003332254737852558, 0.00013261369665963787)),
            "pols_decline": (0.15493875889263573, 0.0825129526276766, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (28.55521014556206, 0.20439224979193626, (
                0.0, 0.07117386538746169, 0.030276565142850095, 0.013083123577279738,
                0.0053051396448953346)),
            "pols_payer": (169.64511895873386, 1.0, (
                1.0, 0.4123232155819634, 0.18147184977385578, 0.07815416164868405,
                0.031135697921019695)),
            "mort_rate": (2.153856, 0.017032000000000002, (
                0.00029600000000000004, 0.0008, 0.0020320000000000004, 0.004560000000000001,
                0.017032000000000002)),
            "mort_rate_mth": (0.18015135247731928, 0.001430535205365957, (
                2.4670013744065855e-05, 6.669112361223917e-05, 0.00016949124415210903,
                0.0003807965214901454, 0.001430535205365957)),
            "lapse_rate": (30.9, 0.09, (
                0.09, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.638902079012428, 0.007828420342483211, (
                0.007828420342483211, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.6, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1800.0, 5.0, (
                1.0, 2.0, 3.0, 4.0, 5.0)),
            "prem_pp": (31165920.0, 145440.0, (
                9240.0, 16608.0, 31848.0, 56580.0, 145440.0)),
            "prem_due_pp": (2597160.0, 12120.0, (
                770.0, 1384.0, 2654.0, 4715.0, 12120.0)),
        },
    },
    3: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (154.54535604985867, 1.0, (
                1.0, 0.6678210867235781, 0.47847199008350694, 0.33981580270691664,
                0.23762212140005118)),
            "premiums": (1693353.1025350592, 127968.0, (
                127968.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (967141.7021858045, 4675.265042551393, (
                2361.021709590405, 2606.3663154481815, 3190.5209563404214,
                3731.8857487063597, 4430.12983993476)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (967.1417021858044, 4.675265042551393, (
                2.361021709590405, 2.6063663154481813, 3.1905209563404213,
                3.7318857487063597, 4.43012983993476)),
            "expenses": (71595.35536032333, 15333.333333333334, (
                15333.333333333334, 236.30184685111203, 179.71807154771707,
                135.48993820210538, 100.57234693310065)),
            "commissions": (142253.25512675295, 63984.0, (
                63984.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (511395.64815999265, 107887.00300082269, (
                46287.28393536668, -2845.274528614742, -3373.429548844479,
                -3871.107572657171, -4535.132316707795)),
        },
        "result_pols": {
            "pols_if": (154.54535604985867, 1.0, (
                1.0, 0.6678210867235781, 0.47847199008350694, 0.33981580270691664,
                0.23762212140005118)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.032238056739526816, 0.00015584216808504643, (
                7.87007236530135e-05, 8.687887718160604e-05, 0.00010635069854468071,
                0.00012439619162354533, 0.000147670994664492)),
            "pols_lapse": (0.7313003970875914, 0.007827804240137197, (
                0.007827804240137197, 0.0028480992551468175, 0.0020403819442084835,
                0.0014488921347856662, 0.00101290423250499)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (25.612080391688792, 0.20420746659549108, (
                0.0, 0.11476758944359705, 0.07988796631994591, 0.05687735484405711,
                0.03995053688263412)),
            "pols_payer": (154.54535604985867, 1.0, (
                1.0, 0.6678210867235781, 0.47847199008350694, 0.33981580270691664,
                0.23762212140005118)),
            "mort_rate": (0.951744, 0.007432, (
                0.0009440000000000001, 0.00156, 0.002664, 0.004384, 0.007432)),
            "mort_rate_mth": (0.07946906643692087, 0.0006214530608279478, (
                7.87007236530135e-05, 0.00013009304274569367, 0.0002222715242455875,
                0.00036606947243955634, 0.0006214530608279478)),
            "lapse_rate": (15.899999999999999, 0.09, (
                0.09, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (1.3593064457442345, 0.007828420342483211, (
                0.007828420342483211, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (300.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (38390400.0, 127968.0, (
                127968.0, 127968.0, 127968.0, 127968.0, 127968.0)),
            "prem_due_pp": (3199200.0, 127968.0, (
                127968.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (164.96156494826357, 1.0, (
                1.0, 0.43762463004313445, 0.2028818508011645, 0.08968882818036135,
                0.03399622972233456)),
            "premiums": (305370.58516720636, 798.008828686219, (
                755.0, 636.7438367127606, 623.8616912135808, 639.3019672696157,
                523.9838887103426)),
            "claims_death": (194459.5884251329, 549.5057580529129, (
                256.7391607544156, 284.65959851384935, 340.79423226133235,
                392.0258005859435, 507.3097413223552)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1166.7575305507976, 3.2970345483174777, (
                1.5404349645264936, 1.707957591083096, 2.044765393567994, 2.352154803515661,
                3.0438584479341313)),
            "expenses": (77083.79826234755, 15333.333333333334, (
                15333.333333333334, 162.7479824867482, 84.17675244927652, 41.51666215257156,
                17.556985358029866)),
            "commissions": (19364.6541150732, 4530.0, (
                4530.0, 31.837191835638034, 31.19308456067904, 31.965098363480788,
                26.199194435517132)),
            "net_cf": (13295.786834101898, 19366.612929052277, (
                -19366.612929052277, 155.79110628544197, 165.65285654872486,
                171.44225136410418, -30.125890853493697)),
        },
        "result_pols": {
            "pols_if": (164.96156494826357, 1.0, (
                1.0, 0.43762463004313445, 0.2028818508011645, 0.08968882818036135,
                0.03399622972233456)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03889191768502659, 0.00010990115161058259, (
                5.134783215088312e-05, 5.693191970276987e-05, 6.815884645226647e-05,
                7.84051601171887e-05, 0.00010146194826447104)),
            "pols_lapse": (0.7757301640947832, 0.007828018370069459, (
                0.007828018370069459, 0.001866365719259861, 0.0008650650486408345,
                0.0003822170199734001, 0.0001445719894477986)),
            "pols_decline": (0.15162772243556635, 0.08212807029882942, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (27.821440058213852, 0.20430105065744147, (
                0.0, 0.08105733154326607, 0.03517915224139349, 0.015141248405257188,
                0.005946120539093268)),
            "pols_payer": (164.96156494826357, 1.0, (
                1.0, 0.43762463004313445, 0.2028818508011645, 0.08968882818036135,
                0.03399622972233456)),
            "mort_rate": (4.167456, 0.035232000000000006, (
                0.000616, 0.00156, 0.004024, 0.010440000000000001, 0.035232000000000006)),
            "mort_rate_mth": (0.3500848291726091, 0.0029845059023652087, (
                5.134783215088312e-05, 0.00013009304274569367, 0.0003359533944663484,
                0.0008741909299954109, 0.0029845059023652087)),
            "lapse_rate": (27.9, 0.09, (
                0.09, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.3829829523587893, 0.007828420342483211, (
                0.007828420342483211, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.6, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1500.0, 5.0, (
                1.0, 2.0, 3.0, 4.0, 5.0)),
            "prem_pp": (28972080.0, 184956.0, (
                9060.0, 17460.0, 36900.0, 85536.0, 184956.0)),
            "prem_due_pp": (2414340.0, 15413.0, (
                755.0, 1455.0, 3075.0, 7128.0, 15413.0)),
        },
    },
    5: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (87.69664748639323, 1.0, (
                1.0, 0.8236640902568882, 0.7152512271921588, 0.628137696434004,
                0.5514309852791669)),
            "premiums": (85416.534651747, 974.0, (
                974.0, 802.2488239102091, 696.6546952851627, 611.8061163267199,
                537.0937796619086)),
            "claims_death": (46353.25098773738, 453.44640374422875, (
                453.44640374422875, 384.4752674188075, 352.95305024878246, 381.197412098136,
                397.18762024601125)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (139.05975296321213, 1.3603392112326862, (
                1.3603392112326862, 1.1534258022564225, 1.0588591507463474,
                1.143592236294408, 1.1915628607380337)),
            "expenses": (45440.3807705875, 15333.333333333334, (
                15333.333333333334, 280.0732461570172, 248.0977650578605,
                224.48287677931899, 201.03064916721712)),
            "commissions": (9555.08089886751, 5844.0, (
                5844.0, 40.112441195510456, 34.832734764258134, 30.590305816336,
                26.85468898309543)),
            "net_cf": (-16071.237758408595, 20658.140076288793, (
                -20658.140076288793, 96.43444333661753, 59.71228606351525,
                -25.608070603365476, -89.17074159515326)),
        },
        "result_pols": {
            "pols_if": (87.69664748639323, 1.0, (
                1.0, 0.8236640902568882, 0.7152512271921588, 0.628137696434004,
                0.5514309852791669)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.004635325098773738, 4.534464037442287e-05, (
                4.534464037442287e-05, 3.844752674188075e-05, 3.5295305024878246e-05,
                3.81197412098136e-05, 3.971876202460112e-05)),
            "pols_lapse": (0.44632526790694127, 0.007828065365578082, (
                0.007828065365578082, 0.004235917249179565, 0.0030506239442887276,
                0.002679044918645667, 0.0023518595228585134)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (14.418777315368786, 0.20432750142445083, (
                0.0, 0.17513373253304848, 0.13394486319579216, 0.10459608331542669,
                0.09184383455326106)),
            "pols_payer": (87.69664748639323, 1.0, (
                1.0, 0.8236640902568882, 0.7152512271921588, 0.628137696434004,
                0.5514309852791669)),
            "mort_rate": (0.07795200000000002, 0.0008640000000000001, (
                0.0005440000000000001, 0.0005600000000000001, 0.0005920000000000001,
                0.000728, 0.0008640000000000001)),
            "mort_rate_mth": (0.006497986032268699, 7.202852774856883e-05, (
                4.534464037442287e-05, 4.6678648731535155e-05, 4.934672417611363e-05,
                6.068691853111652e-05, 7.202852774856883e-05)),
            "lapse_rate": (6.900000000000002, 0.09, (
                0.09, 0.06, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (0.5915490657833185, 0.007828420342483211, (
                0.007828420342483211, 0.005143012831822946, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (120.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (1402560.0, 11688.0, (
                11688.0, 11688.0, 11688.0, 11688.0, 11688.0)),
            "prem_due_pp": (116880.0, 974.0, (
                974.0, 974.0, 974.0, 974.0, 974.0)),
        },
    },
    6: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (116.14283952595581, 1.0, (
                1.0, 0.7629414422259465, 0.6246564251570118, 0.511489133200485,
                0.41802528122455457)),
            "premiums": (100463.55618995176, 865.0, (
                865.0, 659.9443475254437, 540.3278077608152, 442.4381002184195,
                361.5918682592397)),
            "claims_death": (44326.89065793221, 300.8254659283451, (
                219.69829569830068, 223.9809166154719, 250.94234239876246,
                263.5911393357007, 286.28847569802707)),
            "claims_living_needs": (4480.691168901911, 29.538241624570897, (
                24.124581632195515, 24.59484671817471, 27.55542096915833, 28.94435725236588,
                0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (488.60764163049146, 3.0082546592834514, (
                2.441092174425563, 2.488676851283021, 2.7882482488751386, 2.928790437063341,
                2.8628847569802707)),
            "expenses": (56120.19556657286, 15333.333333333334, (
                15333.333333333334, 262.01977695561163, 223.23874544387297,
                190.21741185835364, 160.1697604163436)),
            "commissions": (9716.169738254068, 5190.0, (
                5190.0, 32.99721737627219, 27.01639038804076, 22.121905010920976,
                18.079593412961984)),
            "net_cf": (-14668.998583339766, 19904.597302838258, (
                -19904.597302838258, 113.86291300863031, 8.786660312105468,
                -65.36550367598502, -105.80884602507324)),
        },
        "result_pols": {
            "pols_if": (116.14283952595581, 1.0, (
                1.0, 0.7629414422259465, 0.6246564251570118, 0.511489133200485,
                0.41802528122455457)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.016286921387683048, 0.00010027515530944838, (
                8.136973914751877e-05, 8.295589504276737e-05, 9.294160829583795e-05,
                9.762634790211137e-05, 9.542949189934236e-05)),
            "pols_lapse": (0.5675658309239605, 0.007827783345962007, (
                0.007827783345962007, 0.003587800949439442, 0.002663962354159027,
                0.0021812477968633547, 0.0017826040442984305)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (19.18024526370326, 0.20419624047737492, (
                0.0, 0.1726142754580688, 0.10417290287560388, 0.08535699314602437,
                0.06981471566596793)),
            "pols_payer": (116.14283952595581, 1.0, (
                1.0, 0.7629414422259465, 0.6246564251570118, 0.511489133200485,
                0.41802528122455457)),
            "mort_rate": (0.32563200000000003, 0.002736, (
                0.000976, 0.001304, 0.0017840000000000002, 0.002288, 0.002736)),
            "mort_rate_mth": (0.02716052378215572, 0.000228286412773393, (
                8.136973914751877e-05, 0.0001087316672702121, 0.00014878836517606686,
                0.00019086690520919714, 0.000228286412773393)),
            "lapse_rate": (9.899999999999999, 0.09, (
                0.09, 0.055, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (0.8474681924369571, 0.007828420342483211, (
                0.007828420342483211, 0.004703101576146285, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (180.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (1868400.0, 10380.0, (
                10380.0, 10380.0, 10380.0, 10380.0, 10380.0)),
            "prem_due_pp": (155700.0, 865.0, (
                865.0, 865.0, 865.0, 865.0, 865.0)),
        },
    },
    7: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (146.83334380912865, 1.0, (
                1.0, 0.6170717032643724, 0.3421832780433832, 0.18240351512604402,
                0.10340063094104741)),
            "premiums": (597882.4055901701, 15198.25832495148, (
                12546.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (407406.583174833, 1671.3395147780489, (
                950.9941985141879, 1036.5366667039862, 1063.254227521006,
                1171.3656428896068, 1542.998966759213)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (2444.439499048998, 10.028037088668293, (
                5.705965191085127, 6.219220000223916, 6.379525365126036, 7.028193857337641,
                9.257993800555278)),
            "expenses": (68874.93765613248, 15333.333333333334, (
                15333.333333333334, 220.52812928487342, 131.11028477066284,
                75.68018271723467, 45.99618094344187)),
            "commissions": (41215.33592788999, 12546.0, (
                12546.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (77941.10933226557, 16290.033497038608, (
                -16290.033497038608, -1263.2840159890834, -1200.744037656795,
                -1254.074019464179, -1598.2531415032104)),
        },
        "result_pols": {
            "pols_if": (146.83334380912865, 1.0, (
                1.0, 0.6170717032643724, 0.3421832780433832, 0.18240351512604402,
                0.10340063094104741)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0814813166349666, 0.00033426790295560977, (
                0.00019019883970283757, 0.0002073073333407972, 0.0002126508455042012,
                0.00023427312857792135, 0.0003085997933518426)),
            "pols_lapse": (0.698075310736761, 0.007826931386017364, (
                0.007826931386017364, 0.0026311232911732335, 0.0014586137375613044,
                0.0007770098885857814, 0.0004397203762711328)),
            "pols_decline": (0.11779106185684682, 0.08014330791879334, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (24.81181914916501, 0.20382638877027467, (
                0.0, 0.10321865106325517, 0.05753002115101006, 0.03212586759565682,
                0.0180853177077409)),
            "pols_payer": (145.68834081785775, 1.0, (
                1.0, 0.6134197949128245, 0.33812254367146605, 0.17916028256153155,
                0.10095432150615997)),
            "mort_rate": (3.9525120000000005, 0.035232000000000006, (
                0.0022800000000000003, 0.004024, 0.007432, 0.015304000000000002,
                0.035232000000000006)),
            "mort_rate_mth": (0.3321616818331572, 0.0029845059023652087, (
                0.00019019883970283757, 0.0003359533944663484, 0.0006214530608279478,
                0.0012843674005735828, 0.0029845059023652087)),
            "lapse_rate": (18.9, 0.09, (
                0.09, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (1.6152255723978732, 0.007828420342483211, (
                0.007828420342483211, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.3, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (720.0, 3.0, (
                1.0, 1.0, 2.0, 3.0, 3.0)),
            "prem_pp": (27025920.0, 144780.0, (
                25092.0, 25092.0, 55344.0, 144780.0, 144780.0)),
            "prem_due_pp": (2252160.0, 72390.0, (
                12546.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 720, "months": (0, 179, 359, 539, 719),
        "result_cf": {
            "pols_if": (214.73407768227523, 1.0, (
                1.0, 0.45382969443769283, 0.21981053113991642, 0.08677107849821485,
                0.032991678445552175)),
            "premiums": (96589.43101815786, 306.0, (
                306.0, 145.6793319144994, 89.24307564280606, 97.27037899649885,
                86.14127242133672)),
            "claims_death": (31919.934552406514, 105.15907467182633, (
                39.34184501130922, 22.39500875434676, 37.9900430988942, 53.924152324057744,
                98.4638590496855)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (957.5980365721954, 3.1547722401547897, (
                1.1802553503392765, 0.6718502626304028, 1.139701292966826,
                1.6177245697217324, 2.953915771490565)),
            "expenses": (99323.61182360961, 15333.333333333334, (
                15333.333333333334, 173.88851031921254, 97.77933530550703,
                44.81198553887762, 19.780816274627963)),
            "commissions": (6489.393371904051, 1836.0, (
                1836.0, 7.283966595724969, 4.4621537821403034, 4.863518949824943,
                4.3070636210668365)),
            "net_cf": (-42101.106766334495, 16903.855433694982, (
                -16903.855433694982, -58.56000401741529, -52.1281578367023,
                -7.94700238598319, -39.364382295534135)),
        },
        "result_pols": {
            "pols_if": (214.73407768227523, 1.0, (
                1.0, 0.45382969443769283, 0.21981053113991642, 0.08677107849821485,
                0.032991678445552175)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.031919934552406506, 0.00010515907467182633, (
                3.934184501130922e-05, 2.239500875434676e-05, 3.79900430988942e-05,
                5.3924152324057746e-05, 9.84638590496855e-05)),
            "pols_lapse": (0.9887302260787927, 0.007828112357983414, (
                0.007828112357983414, 0.0019356327956483374, 0.0009373999463324743,
                0.0003698763067681527, 0.00014030004583014078)),
            "pols_decline": (0.21378647773780943, 0.09563782933266117, (
                0.0, 0.0, 0.03282527117257276, 0.0, 0.0)),
            "pols_reinstate": (0.2672317141929682, 0.0015231824848029776, (
                0.0, 0.0005541250675198767, 0.00026891503806059547, 0.00010690400815508905,
                4.216128328658314e-05)),
            "pols_lapse_pool": (30.570076336946684, 0.1742450553675804, (
                0.0, 0.06338935356327595, 0.03076264082836035, 0.01222932577406128,
                0.00482305647152263)),
            "pols_payer": (214.73407768227523, 1.0, (
                1.0, 0.45382969443769283, 0.21981053113991642, 0.08677107849821485,
                0.032991678445552175)),
            "mort_rate": (4.264416000000001, 0.035232000000000006, (
                0.00047200000000000003, 0.0005920000000000001, 0.002072, 0.007432,
                0.035232000000000006)),
            "mort_rate_mth": (0.3581668299874572, 0.0029845059023652087, (
                3.934184501130922e-05, 4.934672417611363e-05, 0.00017283085984043378,
                0.0006214530608279478, 0.0029845059023652087)),
            "lapse_rate": (36.9, 0.09, (
                0.09, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (3.1507403323197054, 0.007828420342483211, (
                0.007828420342483211, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.75, 0.15, (
                0.0, 0.0, 0.15, 0.0, 0.0)),
            "term_index": (2520.0, 6.0, (
                1.0, 2.0, 3.0, 5.0, 6.0)),
            "prem_pp": (7750080.0, 31332.0, (
                3672.0, 3852.0, 4872.0, 13452.0, 31332.0)),
            "prem_due_pp": (645840.0, 2611.0, (
                306.0, 321.0, 406.0, 1121.0, 2611.0)),
        },
    },
    9: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (108.29109067176654, 1.0, (
                1.0, 0.7407162267825709, 0.581662975851606, 0.4471368242519072,
                0.3297322349108376)),
            "premiums": (6509406.499925043, 697176.0, (
                697176.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3810186.612995563, 31978.20990957553, (
                18338.34969407233, 17483.239993151175, 20170.86203621939, 24398.67366726037,
                29522.634038743992)),
            "claims_living_needs": (374106.5627177357, 2983.703440454284, (
                1993.5424343362629, 1900.5843708661387, 2192.752896371238,
                2652.353789115963, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (4192.559933963293, 31.97820990957553, (
                20.375944104524812, 19.42582221461242, 22.412068929132655,
                27.109637408067076, 29.52263403874399)),
            "expenses": (53242.66559294907, 15333.333333333334, (
                15333.333333333334, 254.38688972343652, 207.8738131407576,
                166.2854671487685, 126.33956710107265)),
            "commissions": (639199.5249962521, 348588.0, (
                348588.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (1628478.57368858, 577523.2506539134, (
                312902.39859415346, -19657.63707595536, -22593.900814660523,
                -27244.422560933166, -29678.49623988381)),
        },
        "result_pols": {
            "pols_if": (108.29109067176654, 1.0, (
                1.0, 0.7407162267825709, 0.581662975851606, 0.4471368242519072,
                0.3297322349108376)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.13975199779877642, 0.0010659403303191844, (
                0.0006791981368174937, 0.0006475274071537473, 0.0007470689643044218,
                0.0009036545802689025, 0.0009840878012914664)),
            "pols_lapse": (0.532902070736632, 0.007823103293972372, (
                0.007823103293972372, 0.003480618266489055, 0.0024777915258300783,
                0.0019033267177708442, 0.0014022156449546165)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (18.167566011082442, 0.2021561223801657, (
                0.0, 0.1699588165462054, 0.09878861775251782, 0.07673035070522324,
                0.05767191333915418)),
            "pols_payer": (108.29109067176654, 1.0, (
                1.0, 0.7407162267825709, 0.581662975851606, 0.4471368242519072,
                0.3297322349108376)),
            "mort_rate": (3.171648000000001, 0.035232000000000006, (
                0.00812, 0.010440000000000001, 0.015304000000000002, 0.023984000000000002,
                0.035232000000000006)),
            "mort_rate_mth": (0.26694250868805813, 0.0029845059023652087, (
                0.0006791981368174937, 0.0008741909299954109, 0.0012843674005735828,
                0.0020209800026664837, 0.0029845059023652087)),
            "lapse_rate": (9.899999999999999, 0.09, (
                0.09, 0.055, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (0.8474681924369571, 0.007828420342483211, (
                0.007828420342483211, 0.004703101576146285, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (180.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (125491680.0, 697176.0, (
                697176.0, 697176.0, 697176.0, 697176.0, 697176.0)),
            "prem_due_pp": (10457640.0, 697176.0, (
                697176.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 470, "months": (0, 117, 234, 351, 469),
        "result_cf": {
            "pols_if": (76.05997670136757, 0.446803919182696, (
                0.446803919182696, 0.22694234889206447, 0.1130602731896726,
                0.05383433498906481, 0.026231431242012104)),
            "premiums": (363747.24721055175, 1292.4627794768119, (
                814.5235446700549, 892.5642581924895, 1014.8290121505013,
                1285.6177538738566, 626.4328094904911)),
            "claims_death": (252478.30952050484, 847.9953587314958, (
                351.6379177068074, 431.64171438707206, 493.37146885037885, 557.29687846325,
                782.8786136927226)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (757.4349285615145, 2.5439860761944875, (
                1.0549137531204222, 1.294925143161216, 1.4801144065511365, 1.67189063538975,
                2.348635841078168)),
            "expenses": (28396.21799619703, 148.93463972756533, (
                148.93463972756533, 82.73450157721562, 45.5297093266781, 23.947376245108682,
                12.889447741367938)),
            "commissions": (18187.362360527586, 64.6231389738406, (
                40.726177233502746, 44.62821290962448, 50.74145060752507, 64.28088769369283,
                31.321640474524557)),
            "net_cf": (63927.922404760735, 641.8198697408349, (
                272.169896249059, 332.2649041754162, 423.7062689593681, 638.4207208364153,
                -203.0055282592022)),
        },
        "result_pols": {
            "pols_if": (76.05997670136757, 0.446803919182696, (
                0.446803919182696, 0.22694234889206447, 0.1130602731896726,
                0.05383433498906481, 0.026231431242012104)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.025247830952050486, 8.479953587314958e-05, (
                3.516379177068074e-05, 4.3164171438707206e-05, 4.9337146885037884e-05,
                5.5729687846325e-05, 7.828786136927226e-05)),
            "pols_lapse": (0.32431235679771586, 0.0019056111615963125, (
                0.0019056111615963125, 0.0009677973532020865, 0.00048202766757300685,
                0.00022938289502230964, 0.00011155149355369176)),
            "pols_decline": (0.07120213954584073, 0.04132003813213562, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (13.064765857633835, 0.08411477738423996, (
                0.08411477738423996, 0.04333715551827698, 0.021940316636736415,
                0.010670760598587785, 0.0045880161815552625)),
            "pols_payer": (76.05997670136757, 0.446803919182696, (
                0.446803919182696, 0.22694234889206447, 0.1130602731896726,
                0.05383433498906481, 0.026231431242012104)),
            "mort_rate": (4.113952000000001, 0.035232000000000006, (
                0.0009440000000000001, 0.0022800000000000003, 0.005224,
                0.012352000000000002, 0.035232000000000006)),
            "mort_rate_mth": (0.34562456788844886, 0.0029845059023652087, (
                7.87007236530135e-05, 0.00019019883970283757, 0.00043637915859506826,
                0.0010352071379287064, 0.0029845059023652087)),
            "lapse_rate": (23.5, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.0046998254535033, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.44999999999999996, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (1660.0, 5.0, (
                2.0, 3.0, 4.0, 5.0, 5.0)),
            "prem_pp": (55383960.0, 286572.0, (
                21876.0, 47196.0, 107712.0, 286572.0, 286572.0)),
            "prem_due_pp": (4615330.0, 23881.0, (
                1823.0, 3933.0, 8976.0, 23881.0, 23881.0)),
        },
    },
    11: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (80.63663964404627, 0.4666834959451412, (
                0.4666834959451412, 0.27669472952093394, 0.13617730147502377,
                0.06400537732069048, 0.026231431242012104)),
            "premiums": (372090.503755055, 1292.4627794768119, (
                850.7640131079924, 504.41449191666254, 535.5853267012685, 574.5122668305177,
                626.4328094904911)),
            "claims_death": (256080.17637555226, 847.9953587314958, (
                367.2832884780081, 478.2138801641927, 544.0875441304926, 609.0954710762479,
                782.8786136927226)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (768.2405291266568, 2.5439860761944875, (
                1.1018498654340243, 1.4346416404925781, 1.6322626323914777,
                1.8272864132287436, 2.348635841078168)),
            "expenses": (30156.629241024606, 155.56116531504705, (
                155.56116531504705, 100.8723169021427, 54.83900558640778, 28.47180805186998,
                12.889447741367938)),
            "commissions": (18604.525187752748, 64.6231389738406, (
                42.53820065539962, 25.22072459583313, 26.779266335063426,
                28.725613341525886, 31.321640474524557)),
            "net_cf": (66480.93242159867, 641.5791209461821, (
                284.27950879410355, -101.32707138599855, -91.75275198308674,
                -93.60791205235486, -203.0055282592022)),
        },
        "result_pols": {
            "pols_if": (80.63663964404627, 0.4666834959451412, (
                0.4666834959451412, 0.27669472952093394, 0.13617730147502377,
                0.06400537732069048, 0.026231431242012104)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.025608017637555228, 8.479953587314958e-05, (
                3.672832884780081e-05, 4.782138801641927e-05, 5.440875441304926e-05,
                6.090954710762479e-05, 7.828786136927226e-05)),
            "pols_lapse": (0.3438317468746561, 0.0019903972204017547, (
                0.0019903972204017547, 0.0011799872520134279, 0.0005806075303770942,
                0.0002727435391157845, 0.00011155149355369176)),
            "pols_decline": (0.07120213954584073, 0.04132003813213562, (
                0.0, 0.04132003813213562, 0.020331342778535048, 0.00955075863517006, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (13.945976343372475, 0.09144605093299661, (
                0.09144605093299661, 0.0461638442830857, 0.022808333804567066,
                0.010822382801268966, 0.0045880161815552625)),
            "pols_payer": (80.63663964404627, 0.4666834959451412, (
                0.4666834959451412, 0.27669472952093394, 0.13617730147502377,
                0.06400537732069048, 0.026231431242012104)),
            "mort_rate": (4.123392, 0.035232000000000006, (
                0.0009440000000000001, 0.002072, 0.004784, 0.011360000000000002,
                0.035232000000000006)),
            "mort_rate_mth": (0.346411575124979, 0.0029845059023652087, (
                7.87007236530135e-05, 0.00017283085984043378, 0.0003995434909027651,
                0.0009516317168547506, 0.0029845059023652087)),
            "lapse_rate": (24.000000000000004, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.0473530132291096, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.44999999999999996, 0.15, (
                0.0, 0.15, 0.15, 0.15, 0.0)),
            "term_index": (1680.0, 5.0, (
                2.0, 2.0, 3.0, 4.0, 5.0)),
            "prem_pp": (55602720.0, 286572.0, (
                21876.0, 21876.0, 47196.0, 107712.0, 286572.0)),
            "prem_due_pp": (4633560.0, 23881.0, (
                1823.0, 1823.0, 3933.0, 8976.0, 23881.0)),
        },
    },
    12: {"rows": 296, "months": (0, 73, 147, 221, 295),
        "result_cf": {
            "pols_if": (94.27325598320591, 0.6919236387308144, (
                0.6919236387308144, 0.41910889238168925, 0.2915732603868002,
                0.16665901602739727, 0.10340063094104741)),
            "premiums": (483650.05685720174, 15198.25832495148, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (348359.7510655312, 1671.3395147780489, (
                974.815203526616, 998.695754485937, 1171.4564272820198, 1192.0579485942053,
                1542.998966759213)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (2090.158506393187, 10.028037088668293, (
                5.848891221159695, 5.992174526915622, 7.028738563692119, 7.152347691565232,
                9.257993800555278)),
            "expenses": (34139.18937254223, 230.64121291027146, (
                230.64121291027146, 148.297511519743, 109.51734930701093, 66.44958710719823,
                43.763787928636354)),
            "commissions": (24182.502842860085, 759.912916247574, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (74878.45506987505, 13245.73672750459, (
                -1211.305307658047, -1152.9854405325955, -1288.002515152723,
                -1265.6598833929688, -1596.0207484884047)),
        },
        "result_pols": {
            "pols_if": (94.27325598320591, 0.6919236387308144, (
                0.6919236387308144, 0.41910889238168925, 0.2915732603868002,
                0.16665901602739727, 0.10340063094104741)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06967195021310624, 0.00033426790295560977, (
                0.00019496304070532318, 0.0001997391508971874, 0.00023429128545640398,
                0.00023841158971884107, 0.0003085997933518426)),
            "pols_lapse": (0.40180831588943633, 0.00295044330939818, (
                0.00295044330939818, 0.001786781077367327, 0.0012426535755431223,
                0.0007098369290810221, 0.0004397203762711328)),
            "pols_decline": (0.11779106185684682, 0.08014330791879334, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (16.31521041078153, 0.12572084782017584, (
                0.12572084782017584, 0.07707203197290105, 0.04916048931953599,
                0.02839437194662202, 0.0180853177077409)),
            "pols_payer": (93.23177087837584, 0.6889765438188088, (
                0.6889765438188088, 0.4152969406029093, 0.28749889017240676,
                0.1635211436291521, 0.10095432150615997)),
            "mort_rate": (3.7780160000000005, 0.035232000000000006, (
                0.003376, 0.005704000000000001, 0.009600000000000001, 0.017032000000000002,
                0.035232000000000006)),
            "mort_rate_mth": (0.31760187170455145, 0.0029845059023652087, (
                0.0002817695910244389, 0.00047658056063215604, 0.0008035417416041302,
                0.001430535205365957, 0.0029845059023652087)),
            "lapse_rate": (14.799999999999999, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (1.262534358157951, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.3, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (656.0, 3.0, (
                1.0, 2.0, 2.0, 3.0, 3.0)),
            "prem_pp": (25420032.0, 144780.0, (
                25092.0, 55344.0, 55344.0, 144780.0, 144780.0)),
            "prem_due_pp": (2114154.0, 72390.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 595, "months": (0, 148, 297, 445, 594),
        "result_cf": {
            "pols_if": (118.47569206520413, 0.5349376901746006, (
                0.5349376901746006, 0.2889038444469763, 0.15266022972329893,
                0.07722354797718929, 0.032991678445552175)),
            "premiums": (67093.89418230945, 171.7149985460468, (
                171.7149985460468, 117.29496084547239, 94.19136173927544, 86.56759728242919,
                86.14127242133672)),
            "claims_death": (27717.122620006827, 105.15907467182633, (
                24.256557183691708, 26.7854106255205, 43.015010494830825,
                62.052344234440795, 98.4638590496855)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (831.5136786002047, 3.1547722401547897, (
                0.7276967155107512, 0.803562318765615, 1.290450314844925,
                1.8615703270332238, 2.953915771490565)),
            "expenses": (45811.59833280481, 178.3125633915335, (
                178.3125633915335, 108.51469440806866, 64.61266104417143, 37.19797740732957,
                17.907314926599348)),
            "commissions": (3354.6947091154725, 8.58574992730234, (
                8.58574992730234, 5.86474804227362, 4.709568086963772, 4.32837986412146,
                4.3070636210668365)),
            "net_cf": (-10621.03515821787, 53.85922285507939, (
                -40.16756867199151, -24.673454549156006, -19.436328201535517,
                -18.872674550495855, -37.490880947505524)),
        },
        "result_pols": {
            "pols_if": (118.47569206520413, 0.5349376901746006, (
                0.5349376901746006, 0.2889038444469763, 0.15266022972329893,
                0.07722354797718929, 0.032991678445552175)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.027717122620006827, 0.00010515907467182633, (
                2.425655718369171e-05, 2.67854106255205e-05, 4.301501049483083e-05,
                6.205234423444079e-05, 9.84638590496855e-05)),
            "pols_lapse": (0.5052183716866367, 0.0022815763127778076, (
                0.0022815763127778076, 0.001232152744314242, 0.000650961071693528,
                0.000329118376227906, 0.00014030004583014078)),
            "pols_decline": (0.11814864840514827, 0.056243186560272815, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.14894152836115, 0.0007501084576271841, (
                0.0007501084576271841, 0.00035716216663152277, 0.0001870399923893357,
                9.538799076678869e-05, 4.216128328658314e-05)),
            "pols_lapse_pool": (17.03822431964056, 0.08580895003387944, (
                0.08580895003387944, 0.04085770557423692, 0.02139651299499233,
                0.01091194646629044, 0.00482305647152263)),
            "pols_payer": (118.47569206520413, 0.5349376901746006, (
                0.5349376901746006, 0.2889038444469763, 0.15266022972329893,
                0.07722354797718929, 0.032991678445552175)),
            "mort_rate": (4.198624000000001, 0.035232000000000006, (
                0.0005440000000000001, 0.001112, 0.003376, 0.009600000000000001,
                0.035232000000000006)),
            "mort_rate_mth": (0.3526828379553756, 0.0029845059023652087, (
                4.534464037442287e-05, 9.271392935872314e-05, 0.0002817695910244389,
                0.0008035417416041302, 0.0029845059023652087)),
            "lapse_rate": (29.75, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.537864672648584, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.6, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (2390.0, 6.0, (
                2.0, 3.0, 4.0, 5.0, 6.0)),
            "prem_pp": (7290180.0, 31332.0, (
                3852.0, 4872.0, 7404.0, 13452.0, 31332.0)),
            "prem_due_pp": (607515.0, 2611.0, (
                321.0, 406.0, 617.0, 1121.0, 2611.0)),
        },
    },
    14: {"rows": 55, "months": (0, 13, 27, 40, 54),
        "result_cf": {
            "pols_if": (2.2642233434852828, 0.04870526006544451, (
                0.04870526006544451, 0.04495416836412683, 0.04106822838708468,
                0.037593872066730094, 0.03399622972233456)),
            "premiums": (34898.47439313866, 750.6941733886963, (
                750.6941733886963, 692.8785969962868, 632.9846041301362, 579.434350164511,
                523.9838887103426)),
            "claims_death": (26600.609766648686, 549.5057580529129, (
                432.3153854972684, 454.25737650201296, 472.46850736846295,
                492.4977329607375, 507.3097413223552)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (159.6036585998921, 3.2970345483174777, (
                2.5938923129836104, 2.7255442590120778, 2.8348110442107775,
                2.954986397764425, 3.0438584479341313)),
            "expenses": (767.5388505617415, 16.235086688481502, (
                16.235086688481502, 15.134570015922698, 13.964566592555027,
                12.911001328074695, 11.79220432464751)),
            "commissions": (1744.9237196569334, 37.53470866943481, (
                37.53470866943481, 34.64392984981434, 31.64923020650681, 28.971717508225552,
                26.199194435517132)),
            "net_cf": (5625.798397671412, 262.01510022052804, (
                262.01510022052804, 186.1171763695247, 112.06748891840061,
                42.09891196970882, -24.36110982011134)),
        },
        "result_pols": {
            "pols_if": (2.2642233434852828, 0.04870526006544451, (
                0.04870526006544451, 0.04495416836412683, 0.04106822838708468,
                0.037593872066730094, 0.03399622972233456)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.005320121953329738, 0.00010990115161058259, (
                8.646307709945368e-05, 9.08514753004026e-05, 9.449370147369259e-05,
                9.84995465921475e-05, 0.00010146194826447104)),
            "pols_lapse": (0.009634942327492473, 0.0002073746677367971, (
                0.0002073746677367971, 0.00019135634794956497, 0.00017476603994132447,
                0.00015992971648177577, 0.0001445719894477986)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (0.41103998284950277, 0.009623117367117122, (
                0.009623117367117122, 0.008443624809605843, 0.007246811873259847,
                0.00653028140644939, 0.005946120539093268)),
            "pols_payer": (2.2642233434852828, 0.04870526006544451, (
                0.04870526006544451, 0.04495416836412683, 0.04106822838708468,
                0.037593872066730094, 0.03399622972233456)),
            "mort_rate": (1.5573359999999996, 0.035232000000000006, (
                0.021096000000000004, 0.023984000000000002, 0.027264, 0.030992,
                0.035232000000000006)),
            "mort_rate_mth": (0.13154434193058084, 0.0029845059023652087, (
                0.0017752307858180938, 0.0020209800026664837, 0.0023008954898918743,
                0.002620095807564282, 0.0029845059023652087)),
            "lapse_rate": (2.7499999999999987, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (0.23459253276583547, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (275.0, 5.0, (
                5.0, 5.0, 5.0, 5.0, 5.0)),
            "prem_pp": (10172580.0, 184956.0, (
                184956.0, 184956.0, 184956.0, 184956.0, 184956.0)),
            "prem_due_pp": (847715.0, 15413.0, (
                15413.0, 15413.0, 15413.0, 15413.0, 15413.0)),
        },
    },
    15: {"rows": 10, "months": (0, 2, 4, 6, 9),
        "result_cf": {
            "pols_if": (3.407618589529908, 0.3520071902762642, (
                0.3520071902762642, 0.34693060802313025, 0.34192723929541496,
                0.3369960282212665, 0.3297322349108376)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (305101.73380384257, 31517.026111635107, (
                31517.026111635107, 31062.493420685485, 30614.51591569821,
                30172.999059000074, 29522.634038743992)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (305.1017338038426, 31.517026111635108, (
                31.517026111635108, 31.062493420685485, 30.614515915698213,
                30.172999059000073, 29.52263403874399)),
            "expenses": (1135.872863176636, 117.33573009208806, (
                117.33573009208806, 115.64353600771008, 113.97574643180498,
                112.33200940708883, 109.91074497027918)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-306542.70840082306, 31665.87886783883, (
                -31665.87886783883, -31209.19945011388, -30759.106178045717,
                -30315.50406746616, -29662.067417753016)),
        },
        "result_pols": {
            "pols_if": (3.407618589529908, 0.3520071902762642, (
                0.3520071902762642, 0.34693060802313025, 0.34192723929541496,
                0.3369960282212665, 0.3297322349108376)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.010170057793461421, 0.0010505675370545036, (
                0.0010505675370545036, 0.0010354164473561829, 0.001020483863856607,
                0.0010057666353000024, 0.0009840878012914664)),
            "pols_lapse": (0.01449120101821131, 0.0014969418730788183, (
                0.0014969418730788183, 0.0014753532556960858, 0.0014540759853395003,
                0.001433105571820136, 0.0014022156449546165)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (0.5947368178134091, 0.06128896514825978, (
                0.06128896514825978, 0.06047731042212597, 0.0596701290303176,
                0.058867446977068666, 0.057671913339154175)),
            "pols_payer": (3.407618589529908, 0.3520071902762642, (
                0.3520071902762642, 0.34693060802313025, 0.34192723929541496,
                0.3369960282212665, 0.3297322349108376)),
            "mort_rate": (0.35232, 0.035232000000000006, (
                0.035232000000000006, 0.035232000000000006, 0.035232000000000006,
                0.035232000000000006, 0.035232000000000006)),
            "mort_rate_mth": (0.029845059023652087, 0.0029845059023652087, (
                0.0029845059023652087, 0.0029845059023652087, 0.0029845059023652087,
                0.0029845059023652087, 0.0029845059023652087)),
            "lapse_rate": (0.5, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (0.04265318777560645, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (10.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (6971760.0, 697176.0, (
                697176.0, 697176.0, 697176.0, 697176.0, 697176.0)),
            "prem_due_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 60, "months": (0, 14, 29, 44, 59),
        "result_cf": {
            "pols_if": (37.710450372410044, 0.7121653079428453, (
                0.7121653079428453, 0.6703095725801349, 0.628137696434004,
                0.5885664036524553, 0.5514309852791669)),
            "premiums": (36729.97866272738, 693.6490099363313, (
                693.6490099363313, 652.8815236930513, 611.8061163267199, 573.2636771574914,
                537.0937796619086)),
            "claims_death": (22885.703469260832, 416.63892510229414, (
                365.6814469593121, 375.4890253020141, 381.197412098136, 388.59490654142013,
                397.18762024601125)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (68.6571104077825, 1.2499167753068825, (
                1.0970443408779362, 1.1264670759060424, 1.143592236294408,
                1.1657847196242603, 1.1915628607380337)),
            "expenses": (12810.822074874071, 237.3884359809484, (
                237.3884359809484, 225.67088943531206, 213.58775471077578,
                202.1335180831761, 191.27376483991733)),
            "commissions": (1836.498933136369, 34.682450496816564, (
                34.682450496816564, 32.64407618465257, 30.590305816336, 28.66318385787457,
                26.85468898309543)),
            "net_cf": (-871.7029249516814, 83.30295921562711, (
                54.799632158376276, 17.951065695166584, -14.712948534822274,
                -47.293716044603656, -79.41385726785347)),
        },
        "result_pols": {
            "pols_if": (37.710450372410044, 0.7121653079428453, (
                0.7121653079428453, 0.6703095725801349, 0.628137696434004,
                0.5885664036524553, 0.5514309852791669)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0022885703469260827, 4.1663892510229416e-05, (
                3.656814469593121e-05, 3.754890253020141e-05, 3.81197412098136e-05,
                3.885949065414201e-05, 3.971876202460112e-05)),
            "pols_lapse": (0.16083733060163485, 0.003037456085901645, (
                0.003037456085901645, 0.0028589238486656605, 0.002679044918645667,
                0.002510257585224982, 0.0023518595228585134)),
            "pols_decline": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (6.414634310258891, 0.13186755677288597, (
                0.13186755677288597, 0.11505968209564786, 0.10459608331542669,
                0.0980172840918225, 0.09184383455326106)),
            "pols_payer": (37.710450372410044, 0.7121653079428453, (
                0.7121653079428453, 0.6703095725801349, 0.628137696434004,
                0.5885664036524553, 0.5514309852791669)),
            "mort_rate": (0.04406399999999999, 0.0008640000000000001, (
                0.000616, 0.0006720000000000001, 0.000728, 0.0007920000000000001,
                0.0008640000000000001)),
            "mort_rate_mth": (0.0036732540476300812, 7.202852774856883e-05, (
                5.134783215088312e-05, 5.601725540882452e-05, 6.068691853111652e-05,
                6.602397012978045e-05, 7.202852774856883e-05)),
            "lapse_rate": (2.999999999999999, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (0.2559191266536387, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "decline_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (60.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "prem_pp": (701280.0, 11688.0, (
                11688.0, 11688.0, 11688.0, 11688.0, 11688.0)),
            "prem_due_pp": (58440.0, 974.0, (
                974.0, 974.0, 974.0, 974.0, 974.0)),
        },
    },
    17: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.026231431242012104, 0.026231431242012104, (
                0.026231431242012104,)),
            "premiums": (626.4328094904911, 626.4328094904911, (
                626.4328094904911,)),
            "claims_death": (782.8786136927226, 782.8786136927226, (
                782.8786136927226,)),
            "claims_living_needs": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (2.348635841078168, 2.348635841078168, (
                2.348635841078168,)),
            "expenses": (8.743810414004034, 8.743810414004034, (
                8.743810414004034,)),
            "commissions": (31.321640474524557, 31.321640474524557, (
                31.321640474524557,)),
            "net_cf": (-198.85989093183832, 198.85989093183832, (
                -198.85989093183832,)),
        },
        "result_pols": {
            "pols_if": (0.026231431242012104, 0.026231431242012104, (
                0.026231431242012104,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_death": (7.828786136927226e-05, 7.828786136927226e-05, (
                7.828786136927226e-05,)),
            "pols_lapse": (0.00011155149355369176, 0.00011155149355369176, (
                0.00011155149355369176,)),
            "pols_decline": (0.0, 0.0, (
                0.0,)),
            "pols_reinstate": (0.0, 0.0, (
                0.0,)),
            "pols_lapse_pool": (0.0045880161815552625, 0.0045880161815552625, (
                0.0045880161815552625,)),
            "pols_payer": (0.026231431242012104, 0.026231431242012104, (
                0.026231431242012104,)),
            "mort_rate": (0.035232000000000006, 0.035232000000000006, (
                0.035232000000000006,)),
            "mort_rate_mth": (0.0029845059023652087, 0.0029845059023652087, (
                0.0029845059023652087,)),
            "lapse_rate": (0.05, 0.05, (
                0.05,)),
            "lapse_rate_mth": (0.004265318777560645, 0.004265318777560645, (
                0.004265318777560645,)),
            "decline_rate": (0.0, 0.0, (
                0.0,)),
            "term_index": (5.0, 5.0, (
                5.0,)),
            "prem_pp": (286572.0, 286572.0, (
                286572.0,)),
            "prem_due_pp": (23881.0, 23881.0, (
                23881.0,)),
        },
    },
    18: {"rows": 373, "months": (0, 93, 186, 279, 372),
        "result_cf": {
            "pols_if": (146.83334380912868, 1.0, (
                0.0, 0.6431428463952307, 0.3523845387255508, 0.18547131821350948,
                0.10340063094104741)),
            "premiums": (597882.4055901701, 15198.25832495148, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (407406.58317483304, 1671.3395147780489, (
                0.0, 989.9706707294755, 1094.9522508971904, 1191.0665742742049,
                1542.998966759213)),
            "claims_living_needs": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (2444.439499048998, 10.028037088668293, (
                0.0, 5.939824024376853, 6.569713505383142, 7.14639944564523,
                9.257993800555278)),
            "expenses": (69457.71750758888, 15336.666666666666, (
                0.0, 229.8453940250184, 136.36916993758052, 77.72256074078592,
                46.92070418040505)),
            "commissions": (41215.33592788998, 12546.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (77358.32948080916, 16293.36683037194, (
                0.0, -1225.7558887788707, -1237.8911343401542, -1275.935534460636,
                -1599.1776647401734)),
        },
        "result_pols": {
            "pols_if": (146.83334380912868, 1.0, (
                0.0, 0.6431428463952307, 0.3523845387255508, 0.18547131821350948,
                0.10340063094104741)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0814813166349666, 0.00033426790295560977, (
                0.0, 0.0001979941341458951, 0.00021899045017943807, 0.000238213314854841,
                0.0003085997933518426)),
            "pols_lapse": (0.6980753107367611, 0.007826931386017364, (
                0.0, 0.0027423647512851597, 0.0015020983258688815, 0.0007900782405500923,
                0.0004397203762711328)),
            "pols_decline": (0.11779106185684682, 0.08014330791879334, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_reinstate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_pool": (24.81181914916501, 0.20382638877027467, (
                0.0, 0.10887504496993695, 0.05922121353395876, 0.03313184898518178,
                0.0180853177077409)),
            "pols_payer": (145.68834081785775, 1.0, (
                0.0, 0.6397205164285485, 0.348342109361568, 0.18220999139674293,
                0.10095432150615997)),
            "mort_rate": (3.9525120000000005, 0.035232000000000006, (
                0.0, 0.0036880000000000003, 0.007432, 0.015304000000000002,
                0.035232000000000006)),
            "mort_rate_mth": (0.3321616818331572, 0.0029845059023652087, (
                0.0, 0.0003078540564598331, 0.0006214530608279478, 0.0012843674005735828,
                0.0029845059023652087)),
            "lapse_rate": (18.9, 0.09, (
                0.0, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (1.6152255723978732, 0.007828420342483211, (
                0.0, 0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645)),
            "decline_rate": (0.3, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "term_index": (720.0, 3.0, (
                0.0, 1.0, 2.0, 3.0, 3.0)),
            "prem_pp": (27025920.0, 144780.0, (
                0.0, 25092.0, 55344.0, 144780.0, 144780.0)),
            "prem_due_pp": (2252160.0, 72390.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Term_JP_SEC


# ---------------------------------------------------------------------------
# Compiled (JPLIB-SEC-PLAN.md J2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_jp CI job, which sets JPLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_jp.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is Term's
# own: the comparison on the splice grid, at the contract's extremes, where the caps on
# mortality and on the decline bind and on keys written as floats; the refusals; the
# deepest calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _term_c4_also, the spec's c4_also, which
# the conventions' C4 passes on the committed points: every cell of a code at every code it
# takes, in every month of the frame and the month after it, the count at AFT_DECR, which
# no swept cell reads, among them (UKLIB-SEC-PLAN.md, M15).
# test_the_c4_comparisons_ask_every_code_on_every_row, which needs no compiler, holds it to
# the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (jp_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _term_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that (test_the_c4_comparisons_ask_every_code_on_every_row).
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


def test_the_c4_comparisons_ask_every_code_on_every_row(spliced):
    """C4's ``also`` asks every code its cells take, in every month of every row.

    Nothing in a comparison shows what it leaves out: dropped from :func:`_term_c4_also`, a
    code is simply not compared.  So the cells of a code are read from the model, each of a
    month and one more parameter, a timing or a kind (:func:`_coded_cells`); and what each
    takes is derived in modelx, not read from :data:`CODED`: on a fresh read of the
    committed model, and on every row of the splice grid this run selects, the twins, the
    rows restated in force and the future rows among them, each such cell is asked every
    code in the caches' one inner width, 0 to 4, in the row's first month on the books, and
    the codes it takes are those it does not refuse, ``invalid timing`` or ``invalid kind``
    (:func:`_codes_taken`): the count's five timings, and the claims' three kinds and their
    total, ``ALL``, whose 4, inside the width, the cell refuses.  :data:`CODED` must name
    exactly the codes each takes, by the model's own References, row by row.  Then
    :func:`_term_c4_also` is run on a stand-in of each of those rows (:class:`_Asked`), one
    at a time: it must ask each cell of a code at every code the cell takes on the row, in
    every month of the frame and the month after it, and no other, so that a code left out
    on one kind of row fails here, where a union over the rows would pass it.  And it must
    be the spec's ``c4_also``, which the conventions' C4 on the committed points passes
    (``jp_sec_support.spec_c4_also``).  Needs no compiler.
    """
    width, found, rows = _inner_width(), [], 0
    fresh = mx.read_model(model_path(SEC), name=_name("codes"))
    try:
        for name, model in (("committed", fresh), ("spliced", spliced[1])):
            for key, label in zip(point_keys(model), model.Data.model_point_table().index):
                p = projection(model, key)
                where = f"{name} row {label}"
                taken, lines = _codes_taken(p, width)
                found += [f"{where}: {line}" for line in lines]
                named = {cell: {_code(p, n) for n in names}
                         for cell, names in CODED.items()}
                if named != taken:
                    found.append(f"{where}: the cells of a code take {taken} in modelx, "
                                 f"CODED names {named}")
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
                if name != "committed":
                    _release(model, key)
    finally:
        fresh.close()
    assert rows > len(_committed()) and not found, (rows, found[:10])
    assert SPEC.c4_also is _term_c4_also, SPEC.c4_also


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A Term row runs at most 840 months, so twenty rows hold
# what uklib's Term's twenty did, below WholeLife's chunk (USLIB-SEC-PLAN.md §7.2,
# *Record -- M15*).
C4_CHUNK = 20


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(spliced,
                                                                             sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the
    others return (sample_sec.py).  What the compiled model computes on them is held
    here: the splice grid's rows, S's points and its variants as twins, restated in force
    at T2's months and issued later, every module on an annual payer, a 歳満了 point under
    ``current_term`` and the 20-year term among them, under the splice's References, every
    switch that ships off on (:data:`SPLICED_REFS`), and the bound the 20-year term needs
    (:data:`SPLICE_BOUNDS`).  The grid is the one this run's ``spliced`` selects, the core
    by default and the full grid under ``JPLIB_SEC_FULL=1``, and the test carries no
    ``sec_full`` mark, since a skipped compile test fails the cython_jp job.  The grid's
    SEC table goes beside the build :data:`C4_CHUNK` rows at a time, each chunk with its
    points' rows of the pool, modelx sweeps every point fully, and the compiled model must
    agree at every argument modelx caches, identically on x86-64 and to 1e-12 relative
    elsewhere, with every raise and every ``Data`` array
    (``jp_sec_support.compiled_mismatches``).
    """
    build = sec_build(SEC)
    folder = spliced[1].Data.input_dir()
    table = pd.read_csv(folder / TABLE, index_col="point_id")
    pool = pd.read_csv(folder / POOL)
    found = []
    for start in range(0, len(table), C4_CHUNK):
        chunk = table.iloc[start:start + C4_CHUNK]
        rows = pool[pool["point_id"].isin(chunk.index)]
        case = compiled_case(build, tmp_path / f"chunk{start}", model_points=chunk,
                             edits={POOL: rows})
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs={**SPLICED_REFS, **SPLICE_BOUNDS}, also=_term_c4_also)]
    assert not found, _mismatch_lines(found)


# The contract's extremes (product-spec.md, held by proj_len() and Data): each shape at its
# longest cover from the youngest issue age, and the 年満了 point whose last term is the
# shortest, as (the S point it changes, its changes), every module on: S point 8, the
# 年満了 point from 20, renewing every 10 years to the ceiling at 80, six terms; S point 3
# made a 歳満了 point from 20 to the latest expiry, 80, one term of 60 years; and S point 1
# issued at 59, its third term from 79 to the ceiling, one year long.  Under a 60-year
# reinstatement window, EXTREME_WINDOW, every vintage a point in force has lapsed stays in
# its pool.
EXTREMES = {
    21: (8, {"issue_age": 20}),
    22: (3, {"issue_age": 20, "expiry_age": CEILING}),
    23: (1, {"issue_age": 59}),
}
EXTREME_WINDOW = {"reinstate_window": 60}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes, and their pool, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, living needs, the waiver and
    reinstatement on, read with :data:`SWITCHED_ON` and :data:`EXTREME_WINDOW` set, its
    twin issued at the valuation date, the same issued ``future_horizon_mth``, 120 months,
    after it, and the same restated in force in its last covered month, opened with S's
    state there; so ``t`` reaches 841, the term index 6, the pool's lag 719, the attained
    age the age-basis shift reads 80, and a term's start age 79 and length 60, the furthest
    ``spec_sec.py`` sizes for.  S's tables serve: the mortality table runs from 20 to 80.
    Returns ``(rows, pool)``.
    """
    s_table = _s_table()
    rows = []
    for point_id, (base, changes) in EXTREMES.items():
        row = s_table.loc[[base]].assign(**changes, living_needs=1, wop=1, reinstatement=1,
                                         policy_id=f"JP-TL-70{point_id}")
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("extremes_s"))
    try:
        for ref, value in {**SWITCHED_ON, **EXTREME_WINDOW}.items():
            setattr(s.Projection, ref, value)
        last = {p: s.Projection[p].proj_len() - 1 for p in EXTREMES}
        spec = dataclasses.replace(SPEC, derived=tuple(last.items()),
                                   future=tuple((p, 120) for p in EXTREMES))
        sec_rows, companions = build_sec_table(spec, s)
    finally:
        s.close()
    return sec_rows, companions[POOL]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, each shape at its longest cover from the
    youngest issue age and the 年満了 point with a one-year last term, issued now and 120
    months on and in force in its last month, with every switch that ships off on
    (:data:`SWITCHED_ON`) and a 60-year reinstatement window, read every cache as far as
    ``spec_sec.py`` sizes it for: ``t`` to 841, the roll-forward's month after the month
    after the 840-month frame; the term index ``k`` to 6; the pool's ``lag`` to 719 on each
    point in force 719 months; the attained age ``x`` to 80, the age-basis shift's next
    age in the last month; and ``(x, m)`` to a term's start age 79 and to a length of 60
    years; and every timing and kind.  modelx sweeps every row fully, and the compiled
    model must agree everywhere.  A cache one too small for the contract raises
    ``IndexError`` compiled where modelx reads on, and fails here, though the spec check
    passes it, which holds the caches to the spec and not the spec to the contract.
    """
    build = sec_build(SEC)
    rows, pool = _contract_extremes(tmp_path / "rows")
    years = rows["renew_ceiling"].where(rows["term_type"] == "nen", rows["expiry_age"])
    frames = 12 * (years - rows["issue_age"]) - rows["duration_mth"]
    assert frames.max() == 840 and pool["lag"].max() == 719, (frames, pool["lag"].max())
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits={POOL: pool})
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        for ref, value in {**SWITCHED_ON, **EXTREME_WINDOW}.items():
            setattr(model.Projection, ref, value)
        reach = {"k": set(), "lag": set(), "x": set(), "xm": set()}
        for key in point_keys(model):
            p = projection(model, key)
            sweep(p)
            for name, cell in (("k", "premium_mth_pp_k"), ("lag", "lapse_pool_init"),
                               ("x", "mort_rate_at_age")):
                reach[name] |= {arg for (arg,) in _cached_args(p.cells[cell])}
            reach["xm"] |= set(_cached_args(p.cells["mort_table_mean"]))
        assert (max(reach["k"]), max(reach["lag"]), max(reach["x"])) == (6, 719, 80), (
            {name: max(args) for name, args in reach.items() if name != "xm"})
        assert max(x for x, _ in reach["xm"]) == 79, reach["xm"]
        assert max(m for _, m in reach["xm"]) == 60, reach["xm"]
    finally:
        model.close()
    found = compiled_mismatches(build, folder, refs={**SWITCHED_ON, **EXTREME_WINDOW},
                                also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_caps_bind(sec_build,
                                                                              tmp_path):
    """C4 where ``mort_rate`` caps the annual rate at 1 and ``decline_rate`` the decline at
    ``decline_max``: compiled, every cell is modelx's.

    The rows of the caps' test, :data:`CAPPED_POINT`'s twin, its row issued 12 months on
    and its rows restated in force the month before the cap and five months into the
    capped term, built by the generator from S on :data:`CAPPED`'s table under
    :data:`CAPPED_REFS`, go beside the build with that table.  modelx sweeps them fully,
    and the compiled model must agree at every argument modelx caches, identically on
    x86-64 and to 1e-12 relative elsewhere (``jp_sec_support.compiled_mismatches``, which
    reads ``exact_here()``).  No other compiled test reaches the side of ``min(..., 1.0)``
    that returns 1, where the monthly rate is exactly 1 and every policy in force dies, nor
    the side of ``min(..., decline_max)`` that returns the cap.
    """
    build = sec_build(SEC)
    s = _capped_s(tmp_path / "s")
    try:
        spec = dataclasses.replace(
            SPEC, derived=((CAPPED_POINT, CAPPED_MTH - 1), (CAPPED_POINT, CAPPED_MTH + 5)),
            future=((CAPPED_POINT, 12),))
        rows, companions = build_sec_table(spec, s)
    finally:
        s.close()
    rows.loc[rows["source_mth"] == CAPPED_MTH + 5, "policy_count"] = 1.0
    folder = compiled_case(build, tmp_path / "capped", model_points=rows,
                           edits={**CAPPED, POOL: companions[POOL]})
    found = compiled_mismatches(build, folder, refs=CAPPED_REFS, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_counting_no_policy(sec_build,
                                                                            tmp_path):
    """C4 on a point counting no policy in force: compiled, its pool's two columns bring
    its lapses back as modelx's do.

    The rows of the count-0 test (:func:`_counting_none`), S's reinstatement point restated
    where it counts no policy and no share of the cohort in force and holds month 0's
    lapses in both of the pool's columns, and the row of the month after, built by the
    generator from S on :data:`LAPSE_YEAR_1_AT_1`'s table under :data:`SPLICED_REFS`, go
    beside the build with that table.  The counted column brings the lapses back into the
    count and the column per policy issued into the cohort's share, which the
    selective-lapse loading reads, neither dividing.  modelx sweeps every row fully, and
    the compiled model must agree everywhere.
    """
    build = sec_build(SEC)
    s, rows, pool = _counting_none(tmp_path / "s")
    s.close()
    held = rows[rows["source_mth"] == 1]
    assert (held["policy_count"] == 0.0).all() and (held["cohort_frac_init"] == 0.0).all()
    assert ((pool["lapse_pool_init"] > 0.0) & (pool["lapse_pool_frac_init"] > 0.0)).any()
    folder = compiled_case(build, tmp_path / "none", model_points=rows,
                           edits={**LAPSE_YEAR_1_AT_1, POOL: pool})
    found = compiled_mismatches(build, folder, refs=SPLICED_REFS, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


# The premium table's male anchor moved to an issue age of 20 and a term of 61 years: a
# cell the contract does not write, no term running past the 60 years from 20 to 80, and
# a key past mort_table_mean's cache, sized from the contract to (x, m) 80 by 61.  The
# anchor's mean reads the mortality table at its ages, 20 to 80, which it holds, and not
# that cache (model-sec.md, *What compiling changed*).  Every product that reads a key an
# input supplies carries a case whose key lies past the contract's cache.
ANCHOR_PAST_THE_CACHE = (20, 61)


def _male_anchor_at(issue_age, term_y):
    """An edit of the premium table that moves the male anchor's row to ``issue_age`` and
    ``term_y``, its rate and its fee as they are."""
    def edit(table):
        at = (table["sex"] == "M") & (table["is_anchor"] == 1)
        return table.assign(issue_age=table["issue_age"].where(~at, issue_age),
                            term_y=table["term_y"].where(~at, term_y))
    return edit


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_an_anchor_past_its_caches(
        sec_build, tmp_path):
    """C4 where an input's key lies past the contract's caches: the male anchor at (20, 61).

    The anchor's issue age and term are the premium table's, an input the contract does not
    bound.  ``mort_table_mean_anchor`` reads the mortality table itself at the anchor's
    ages, where ``mort_table_mean(x, m)``'s cache, sized from the contract, would raise
    ``IndexError`` compiled at a term of 61 years, one past its inner width, read here from
    ``spec_sec.py``.  So the committed points go beside the build with
    :data:`ANCHOR_PAST_THE_CACHE`'s table, whose ages, 20 to 80, the shipped mortality
    table holds: the male cell at 50 is no longer published, so point 1's third term,
    among others, is priced by the extension, which divides by that anchor's mean, as the
    sweep of point 1 shows first.  Then modelx sweeps every point fully, and the compiled
    model must agree everywhere.
    """
    build = sec_build(SEC)
    x, m = ANCHOR_PAST_THE_CACHE
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    assert m >= sizes[("x", "m")][1] and x < sizes[("x", "m")][0], sizes
    folder = compiled_case(build, tmp_path / "anchor",
                           edits={PREM: _male_anchor_at(x, m)})
    model = mx.read_model(folder, name=_name("anchor"))
    try:
        p = _point(model, 1)
        sweep(p)
        assert _cached_args(p.cells["mort_table_mean_anchor"]) == [()]
        assert p.mort_table_mean_anchor() > 0.0
    finally:
        model.close()
    found = compiled_mismatches(build, folder, also=_term_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the term, the expiry, the ceiling, the cover and the module
# flags.  And the assumption tables' keys, the premium table's flag and its policy fee.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "term_y", "expiry_age", "renew_ceiling",
                 "sum_assured", "living_needs", "wop", "reinstatement")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float)),
              PREM: lambda t: t.assign(**{c: t[c].astype(float) for c in (
                  "issue_age", "term_y", "policy_fee_m", "is_anchor")})}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``18.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the pool's labels and lags as floats, its lives as
    the committed file writes them, and the three assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value,
    so first, in seconds, modelx's ``Data`` on the floats is held to its ``Data`` on the
    same rows as written: every array of the same dtype and values, and every check of the
    same type, so that a key read as a float fails here, naming its cell, and not in the
    compiled sweep.  Then modelx sweeps every point, and the compiled model must agree
    everywhere, every ``Data`` array included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    # The pool's lives go back as the committed file writes them, text for text, so that
    # the copy reads the very floats the committed pool reads: pandas' default parser can
    # read a float, written again, to the float an ulp away (T4 keeps them so too).
    pool = pd.read_csv(model_path(SEC).parent / POOL,
                       dtype={"lapse_pool_init": str, "lapse_pool_frac_init": str})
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
    """Compiled, ``Data.mort_table_array()`` asked directly on the table moved whole by
    ``2**40`` is modelx's, the shipped table's array, and ``Data.mort_age_first()`` the
    shipped first age moved, where an array padded from age 0 raised ``MemoryError``
    (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`): both read in a
    child, each space's class from an extension module.  Modelx's are read from the shipped
    model read afresh, no point swept, and closed: ``sec_model`` would sweep the committed
    model for them and hold it to the module's end.  And the first point's ``proj_len`` and
    ``result_cf`` on the moved table, asked in the same child, are modelx's, modelx's
    read from the moved table afresh and closed: ``proj_len`` the same frame, and
    ``result_cf`` the mortality reader's refusal, in modelx's words.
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
    finally:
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
CASE_FILES = {"model_point_file": TABLE, "lapse_pool_file": POOL, "mort_table_file": MORT,
              "lapse_table_file": LAPSE, "prem_rate_file": PREM}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 20.5 to 20, and a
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


# A kind no cell takes, inside the caches spec_sec.py sizes, which claims refuses by its
# own formula, ValueError("invalid kind"), in both engines, as (call, arguments), on the
# anchor's twin: the kind 4, inside the width the timings' 5 gives every cache of t and a
# code.  Every timing inside its cache is a code the count takes.
CODES_IN_CACHE = [("claims", (0, 4)), ("claims", (841, 4))]

# Projection's idx past the extract's last row, 18, and -1, beside the last row, 17, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(18, "point_id", ()), (18, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (17, "point_id", ()),
             (17, "proj_len", ()), (17, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does): a month either side of the t cache; a
# timing and a kind past their codes; a term index past the k cache; a lag past the lag
# cache, in each of the pool's columns; an attained age past the x cache; and a start age
# and a length past the (x, m) cache.  modelx answers a month outside cover with zero,
# refuses a code it does not take, a lag the pool does not hold and an age past the table,
# and computes a premium and a mean at any term.  None is a number modelx computes.
COMPILED_ONLY = [
    ("net_cf", (842,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (0, 5), ("raised", "ValueError: invalid timing")),
    ("claims", (0, 5), ("raised", "ValueError: invalid kind")),
    ("premium_mth_pp_k", (7,), None),
    ("lapse_pool_init", (720,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"lapse_pool_sec.csv holds no lag 720")),
    ("lapse_pool_frac_init", (720,), ("raised", f"ValueError: point_id "
                                                f"{EXTRACT_LABELS[0]}: lapse_pool_sec.csv "
                                                f"holds no lag 720")),
    ("mort_rate_at_age", (81,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                           f"mort_table.csv has no rate at attained age "
                                           f"81")),
    ("mort_table_mean", (80, 1), None), ("mort_table_mean", (20, 61), None),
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

    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), lags(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in MALFORMED_POOL:
        cases.append((case, extract(), lags(edit), None, {}, [(at(10), "result_cf", ())],
                      ("lapse_pool",)))
    for case, edit, pool_edit, lines in POOL_ISSUED:
        if lines is not None:
            cases.append((case, extract(edit), lags(_lines(pool_edit)), None, {},
                          [(at(10), "result_cf", ())], ("lapse_pool",)))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            calls = [(at(p), "result_cf", ()) for p in (1, 6, 10, 18)]
            if ref.endswith("_tol"):
                calls += [(at(10), check, ()) for check in CHECK_CELLS]
            cases.append((case, extract(), lags(), None, {ref: value}, calls, ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), lags(), {file: edit}, {},
                      [(at(point), "result_cf", ())], (cell,)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        cases.append((case, extract(edit), lags(), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, edit, refs, point, _ in SHORT_POOL:
        cases.append((case, extract(), lags(edit), None, refs,
                      [(at(point), "result_cf", ()), (at(point), "lapse_pool_init", (1,)),
                       (at(point), "lapse_pool_frac_init", (1,))], ()))
    for case, edit, refs, point, message in LIVING_NEEDS:
        if message is not None:
            cases.append((case, extract(edit), lags(), None, refs,
                          [(at(point), "result_cf", ())], ()))
    for case, ref, value, module, outcome in MODULE_RATES:
        if outcome == "refused":
            reads = [p for p in committed.index if (committed.at[p, "term_type"] == "nen"
                                                    if module == "nen"
                                                    else committed.at[p, module] == 1)]
            cases.append((case, extract(), lags(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in reads], ()))
    moved = _label(committed, "derived", 1, 599)
    cases.append(("past its cover", extract(_then(
        _set("duration_mth", [moved], 600),
        _set("premium_mth_pp_init", [moved], float("nan")))), lags(), None, {},
        [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())], ()))
    cut = {MORT: _dropped(lambda t: (t["age"] > 50) | (t["age"] < 31))}
    cases.append(("an age outside the mortality table", extract(), lags(), cut, {},
                  [(at(1), "result_cf", ()), (at(4), "result_cf", ()),
                   (at(1), "mort_rate_at_age", (30,)), (at(1), "mort_rate_at_age", (51,)),
                   (at(2), "mort_table_mean_anchor", ())], ()))
    cut = {MORT: _dropped(lambda t: t["age"] > 55)}
    cases.append(("the male anchor's ages past a table cut at 55", extract(), lags(), cut,
                  {}, [(at(1), "mort_table_mean_anchor", ())], ()))
    renewed = _label(committed, "derived", 1, 130)
    cases.append(("a lag the pool does not hold", extract(), lags(), None, {},
                  [(at(point), cell, (k,))
                   for cell in ("lapse_pool_init", "lapse_pool_frac_init")
                   for point, k in ((renewed, 0), (renewed, 37), (1, 0), (1, 1))], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), _not_held_pool(pool), None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a kind no cell takes, inside the caches", extract(), lags(), None, {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, edits, refs, s_point, cell, args in ZERO_DIVISORS:
        cases.append((case, extract(), lags(), edits, refs,
                      [(at(s_point), cell, args)] + ([(at(s_point), "result_cf", ())]
                                                     if cell != "result_cf" else []), ()))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(), lags(), None, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    future = at(_label(committed, "future", 7, -13))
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
            model.close()
    return named


def test_every_refusal_naming_a_point_names_its_label_on_an_extract(tmp_path):
    """Every refusal of a projection naming its point names its label, in modelx, on an
    extract whose labels are no row's position plus one (Medical's C review).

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
    the pool's accessors and the mortality table's readers, names that row's label: 415 of
    them, the References held alike on every point among them.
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
    assert (len(named), by_row) == (415, 415), (len(named), by_row)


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
    *[(ref, half, ("ok", int(half))) for ref, half in zip(_BOUNDS, (20.5, 64.5, 10.5,
                                                                    10.5, 79.5))],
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
    ``Data`` reader that checks the file, and every refused pool of :data:`POOL_ISSUED`;
    every value of :data:`NONFINITE_DOMAINS` but the bounds', by the reports of a twin, a
    living-needs twin, a point in force and the point issued later, and under a tolerance
    by each check of the point in force, the bounds not finite or not whole held by
    :data:`UNHELD` instead; every case of :data:`UNREADABLE`, by a projection and by the
    ``Data`` cell that checks the table, so that a compiled ``Data`` cell refuses each
    value its modelx cell refuses; every case of :data:`NOT_ISSUED`, by ``result_cf`` and
    ``proj_len``, each bound written as a float among them; every case of
    :data:`SHORT_POOL`, by ``result_cf`` and the pool's accessor, the windows of 2.5 and
    -0.5 years among them, which the float window holds as set; every refused case of
    :data:`LIVING_NEEDS`; every module rate of :data:`MODULE_RATES` that is refused, by the
    frame on every point that reads it; a point past its cover; an age outside the
    mortality table, either side, by a report and by its reader, ``mort_rate_at_age``,
    which below the table would otherwise read the array held from its first age at a
    negative index, and the anchor cell's ages on either side of it, the female anchor
    below a table that starts at 31 and the male above one cut at 55; a lag the pool does
    not hold, in each of its two columns; a label the vectors cannot hold, by
    ``Data.point_id`` (:data:`NOT_HELD`); and the kind of :data:`CODES_IN_CACHE`, inside
    the caches, which ``claims`` refuses by its own formula; and ``Data``'s
    ``future_horizon_mth`` below the future point, at 0 and below 0 (:data:`HORIZONS`), by
    a projection and by the ``Data`` cell that reads it, a ``Data`` Reference set as a
    ``Projection`` one is.

    And every zero divisor of :data:`ZERO_DIVISORS`, which the model checks before it
    divides, so that compiled it raises Python's ``float division by zero`` as modelx does,
    where a division by a C double would raise Cython's words; and each power of
    :data:`OVERFLOWS` past the largest float: compiled, each cell calls Python's own power
    where C's gives an infinity, so that it raises the platform's ``OverflowError`` as
    modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, a term index
    past the ``k`` cache, a lag past the ``lag`` cache in either of the pool's columns, an
    age past the ``x`` cache and a
    start age and a length past the ``(x, m)`` cache, each raising ``IndexError``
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

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the five files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract, moved = _extract()
    assert len(extract) == 18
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
                          capture_output=True, text=True, timeout=900)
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
                if idx == 18:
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
        if idx == -1 and outcomes != edges[17, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[17, cell, args]}")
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
                          capture_output=True, text=True, timeout=300)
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
    """Each term shape at its longest cover, and each chain head on a row of its own.

    The rows of :func:`_longest_rows`, the 年満了 point renewing from 20 to the ceiling at
    80 and the 歳満了 point from 20 to 80, every module on, each issued now and 120 months
    on, each copied once for each of :data:`CHAIN_HEADS` under a label of its own, so that
    each head runs cold on an ItemSpace of its own: the count's chain, the cohort's share,
    whose chain runs beside the count's, and the waived share, and ``net_cf`` over them.
    Returns ``(rows, pool, heads)``, each head ``(label, cell, its timing or None, the
    row's proj_len(), its t_entry())``.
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

    On the rows of :func:`_every_shape_rows`: each term shape at its longest cover, the
    年満了 point renewing every 10 years from 20 to the ceiling at 80, and the 歳満了 point
    from 20 to 80, every module on, each issued now and 120 months on.  Each chain head
    of :data:`CHAIN_HEADS`, cold in the last month, on a row of its own, runs its chain
    one cell a month from the end of the frame back to ``t_entry()``, 720 months, as many
    cells deep and at most :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`), with every switch
    that ships off on (:data:`SWITCHED_ON`): the count's, ``net_cf``'s over it, the
    cohort's share, which the selective-lapse loading reads and whose chain is the second
    in the C stack, and the waived share.  Compiled each runs on the C stack, which the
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
    finally:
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
early = p[9]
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
    which moves ``expenses(12)`` on every point on the books then: the base
    ``Projection``, the anchor cell's twin at ``idx`` 0, the anchor cell in force 130
    months, made before, and the truncated point in force 485 months, made after, so that
    a modelx-cython that began to clear caches would be seen here, and the advice changed
    with it.  A compiled value meets modelx's as C4 holds it (:func:`_as_modelx`), and one
    the compiled model kept, its own value of before, identically.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "stale")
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
                 projection(model, 13).expenses(12))
    finally:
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
    modelx's: point 10's description, the anchor cell in force with its premium carried,
    its first twelve rows and counts; point 6's, whose line names its living-needs module;
    and the block's lines for each point, its first twelve rows and its first twelve
    projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("10",), ("6",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "10", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
