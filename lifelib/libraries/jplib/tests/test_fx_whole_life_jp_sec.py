"""In-force tests for FXWholeLife_JP_SEC: the splice, future business, counts, regeneration.

``FXWholeLife_JP_SEC`` is ``FXWholeLife_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M7, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1).  It runs on two clocks: ``t`` counts months from the valuation date, the same month for
every model point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at the
valuation date, in any month of any policy year, one issued at it, or one to be issued
after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with its two count
strands, the paying one, ``policy_count``, and the 自動振替貸付 cohort,
``pols_if_apl_init``, with the cohort's average advance; with the 積立金 and its 予定利率
benchmark, the 増加死亡保険金額 of the month before, which the ratchet holds, and on the
SINGLE shape the yen paid at issue, each history; and with its FX path, a copy of S's
re-based to its month, as uslib's FIA_US_SEC re-bases its index path (D7, D8).

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``FXWholeLife_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's eight new-business points (T1), so every
golden of ``test_fx_whole_life_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d`` and on its path re-based to ``d``, continues S's projection from ``d``
  on, in every cell of S's and in ``result_pols``.  The months straddle the product's
  events (JPLIB-SEC-PLAN.md §6.5): the first anniversary, the premium charge's step, the
  end of the 解約控除 and the 特別積立金 anniversaries, the 低解約返戻金 ramp's steps and
  払込満了, the APL's interceptions, the SINGLE lapse curve's step, the end of the trail
  commission, the 積立利率計算基準日, the target points' months before their hits, the
  mortality cap and each point's last month.  Eight variants of S's points, in a copy of
  S's table, add the target hit on the FX path, both elections, a target never met, the
  dynamic surrender at its cap with lives in force, the yen paid out at the plain TTM, the
  APL without the 低解約返戻金特則, a one-year 積立利率適用期間 and the ratchet on the
  prospective basis.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, on its path re-based to ``-k``, with zeros before issue and no
  rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1`` but the one read the module names (:data:`LOOK_AHEAD`); on the committed
  points no recursion runs backward over the frame; the policy clock is a closed form; each
  chain, called cold, runs one cell a month back to its base, at the longest frame
  ``proj_len()`` admits on each shape; and no cell a chain recurses through formats a
  refusal.
* T4, the count algebra: the two strands roll forward through new business, deaths,
  surrenders, the APL's interceptions and the target; ``result_pols`` is S's report with
  the new business beside it; multiplying both strands by 2.5 multiplies every flow and
  every counted cell by 2.5 and moves no per-policy value; and the checks, whose
  tolerances scale with the count on the books, close on ten billion policies.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point; each assumption table and the FX paths, malformed or holding a value that is not
  a number in its range, are refused before a value of them is read; the future horizon is
  a Reference that bounds future business; a point past its cover, one the contract does
  not issue, one whose cover reads below the mortality table, one whose history the
  contract does not give, and one under a Reference off its range are refused by the
  frame, each just past its bound, and a history it accepts is the one projected; a
  Reference not finite is refused on every point before anything else the frame refuses,
  and a value no point refuses fails a check or changes no number; the edges of the
  interface and of each bound are accepted; and so is every state ``FXWholeLife_JP_S``
  reaches, on each set of inputs on which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and ``fx_path_sec.csv`` are
  what the generator makes of ``FXWholeLife_JP_S`` and its tables as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; the APL cohort, its advance, the benchmark fund, the
  ratchet's uplift and the yen paid at issue read and not rebuilt from issue, at another
  APL rate, another charge basis, a ratchet above today's excess and another TTM
  (UKLIB-SEC-PLAN.md K14); the path read on the valuation clock; expense inflation on the
  valuation clock; acquisition and the initial commission on new business, the contract's
  windows on the policy clock; the caps and the floors and a NaN that reaches one; a NaN or
  an infinite input that reaches a number and a power past the largest float (M22); each
  check failing a residual that is not a number at either end of its range; the values
  outside cover; the block; an in-force extract, on which each kind of the frame's refusals
  names its point by its label; each input read out of order; the runner; the docstrings;
  the shared input tables; and what the default grid reaches.
* C4's also: the spec's ``c4_also``, which C4 passes from the C step on, asks the count and
  the fund at every timing and the claims at every kind and in total, in every month,
  which the full sweep leaves partly unasked (UKLIB-SEC-PLAN.md, M15).
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changes anything (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month run by default on a core, chosen so that between them they reach every
branch, every opening-state column, every kind of valuation month and both sides of every
``min`` and ``max`` the full grid reaches, which ``test_the_core_grid_reaches_every_branch``
asserts.  The other cases, and the rules test's scan of their rows, carry the ``sec_full``
marker and are skipped, with the reason shown, unless ``JPLIB_SEC_FULL=1`` is set.  So do
the slower tests' other cases (``GRIDS``), as in uklib's IP_UK_SEC module: over the
committed points, the default run takes four among which every flow and counted cell is
nonzero (``CORE_POINTS``), two where a test asks only how a table is read
(``KEYED_POINTS``), or fewer where it asks only that a scaling work or a block sum
(``MANY_POINTS``, ``BLOCK_POINTS``), and the full grid the rest; the cold chains run on one
shape by default and on the other with the full grid; the every-state test takes one set of
inputs on the points whose state is more than a count, at the edges of each window, by
default, and every set on every point and variant with the full grid; the inputs are read
out of order all at once by default, and each alone as well with the full grid; and so on,
each test's docstring saying which.  They are never dropped: one leg of the CI matrix sets
it, and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_fx_whole_life_jp_sec.py`` runs them alone.

**What the module holds** (JPLIB-SEC-PLAN.md J6).  The splice's two models are read for the
class of tests that read them (``TestTheSplice``), first, and closed as it ends, before the
committed model is swept; S as shipped, swept, is read for its own class (``TestBesideS``)
and closed as that ends.  Each splice row is released once it has been read (``_release``),
as ``run_sec.py --block`` releases its points, and so is each committed point once the cold
sweep has run (``sec_read``), each test recomputing the points it reads but the fingerprint,
which reads the core points' reports as the sweep kept them.  The splice's S points are
swept as the cases first need them (``_swept``), so the default run sweeps only the core's.
Each swept model is frozen out of the collector (``_freeze``), so that the collections after
it do not scan it, and a class's fixture releases its models' points as it closes them
(``_release_all``), so that their memory serves the tests after it.

Every test keeps four rules.  Each model is read under a name of its own and closed.  No
test writes inside the library tree: every changed input goes through
``jp_sec_support.temp_inputs`` into a temporary directory, because a CSV added beside the
models, even briefly, would fail a concurrent ``test_every_csv_beside_the_model_is_actually_read``.
No test indexes ``Projection`` by hand: the keys come from ``jp_registry.point_keys`` and
the ItemSpaces from ``jp_registry.projection``, and a generated row is found by what it is,
its kind, its S policy and its month (``_row``), so neither a renumbered table nor the C
step's positions can point a test at the wrong row.  And a timing or a kind is passed
through ``_code``, which gives the model's int Reference of its name where the model has
one, as at stage ``"EC"`` it will, and the string at stage ``"E"``; every comparison with S
passes ``jp_sec_support.codes``, ``{}`` at stage ``"E"``, and the spec's ``twin_arg_map``.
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

from jp_registry import model_path, point_keys, projection
from jp_sec_support import (
    FINGERPRINT_REPORTS, SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated,
    codes, fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from jp_sec_support import (
    compiled_case, compiled_mismatches, exact_here, reporting_cells, require_cython,
    run_compiled, spec_c4_also)
from jp_sec_support import _FX_WHOLE_LIFE_CODED, _FX_WHOLE_LIFE_PATH, _fx_whole_life_c4_also

SEC, TWIN = "FXWholeLife_JP_SEC", "FXWholeLife_JP_S"
TABLE, PATHS = "model_point_table_sec.csv", "fx_path_sec.csv"
MORT, LAPSE, CHARGE = "mort_table.csv", "lapse_table.csv", "charge_table.csv"
SPEC = SEC_SPECS[SEC]

# S's eight new-business points: the anchor cell, LEVEL, M40, a sum assured of $100,000 at
# $239.60 a month for 240 months, the declared rate at the 3% floor, the ratchet (1); the
# same at $225 with the 低解約返戻金特則 (2); SINGLE, M60, $100,000 paid once, a 15-year
# 積立利率適用期間 at 4.72%, the target at 110% converting (3); the same surrendering on the
# target, with dynamic surrender and a rate move of -1% (4); LEVEL F55, $50,000 at $120 a
# month for life, 終身払, at a declared 3.5% above the 3% floor, the ratchet (5); LEVEL M45,
# $200,000 at $560 for 240 months, the 低解約返戻金特則, the ratchet and the APL (6); LEVEL
# M35, $100,000 at $180 for 300 months at a declared 4%, the prospective uplift, the FX
# path and a mortality factor of 1.2 (7); and SINGLE F80, $50,000, paid in and out in US
# dollars, no target (8).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8)

# T2's months (JPLIB-SEC-PLAN.md §6.5).  On every point: 1, the first month after issue;
# 11, the last month before the first anniversary; 12 and 13, the first anniversary and the
# month after, the second lapse year and the renewal commission's first month; 119 to 121,
# the tenth anniversary, where the 解約控除 ends and the 特別積立金 falls; and each point's
# last month, a one-row frame.  On the LEVEL points: 23 to 25, the premium charge's step at
# policy month 24, and 239 to 241, the twentieth anniversary, its 特別積立金 and, on the
# points paying for 240 months, 払込満了.  On the SINGLE points: 47 and 48, the lapse curve's
# step into year 5, and 83 to 85, the end of the trail commission at 84.  Then each point's
# own: the anchor cell at 740, where its fund passes the sum assured, and 828, the first
# month at its terminal age, where every policy dies; the 低解約返戻金 points at 203, 204,
# 216 and 228, the ramp's steps to 0.775, 0.85 and 0.925, and point 2 at 657, its fund
# exhausted; the APL point at 2, 3, 7, 8 and 10, the months either side of its
# interceptions, the last where its advance passes the surrender value; the path point at
# 125, 299 to 301, its 払込満了, and 876, its terminal age; the target points at the months
# before their hits, 51 on point 3, converting at t = 0, and 32 on point 4, surrendering
# there, a point in force past its hit being one that left; and the SINGLE point without a
# target at 179 to 181 and 359 to 361, its 積立利率計算基準日.  A month at or past a target
# hit, or at or past a point's cover, is left out.  T3's: issued one month on, which puts
# the policy anniversaries a month off the valuation years, twelve, which puts them back
# on, and 120, the horizon; and later, more than a year after the valuation date.
SPLICE_MTHS = (1, 11, 12, 13, 119, 120, 121)
_LEVEL_MTHS = (23, 24, 25, 239, 240, 241)
_SINGLE_MTHS = (47, 48, 83, 84, 85)
_RAMP_MTHS = (203, 204, 216, 228)
POINT_MTHS = {1: (*_LEVEL_MTHS, 740, 828),
              2: (*_LEVEL_MTHS, *_RAMP_MTHS, 657),
              3: (*_SINGLE_MTHS, 51),
              4: (*_SINGLE_MTHS, 32),
              5: _LEVEL_MTHS,
              6: (*_LEVEL_MTHS, 2, 3, 7, 8, 10, *_RAMP_MTHS),
              7: (*_LEVEL_MTHS, 125, 299, 300, 301, 876),
              8: (*_SINGLE_MTHS, 179, 180, 181, 359, 360, 361)}
END_MTHS = (1,)
FUTURE_MTHS = (1, 12, 120)
LATE_FUTURES = ((7, 13), (4, 25))

# Eight more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (JPLIB-SEC-PLAN.md §6.5, *Variants*):
#
# 9, S point 3 on the FX path: its conversion at policy month 91 on a strengthening yen,
#   which the flat rate meets at 52;
# 10, S point 4 on the FX path: its surrender on the target at 71, the dynamic surrender
#   reading the path;
# 11, S point 6 without the 低解約返戻金特則: the APL intercepting from policy month 2 to
#   払込満了, which the suppressed value stops after month 7;
# 12, S point 4 paid out at the plain TTM, yen_out False: the target and the dynamic
#   surrender on a value converted without the spread, the hit a month earlier, at 32;
# 13, S point 3 at a target of 2,000%: a target never met, so that the SINGLE shape with
#   the election runs to its terminal age;
# 14, S point 4 without the target: the dynamic surrender at its cap from policy month 157
#   with lives in force, where S point 4 has left at 33;
# 15, S point 8 at a one-year 積立利率適用期間: no 市場価格調整, which a period of one year
#   never takes, outside rate_period_y_min to rate_period_y_max, 15 to 15, so that the
#   splice's SEC model admits it by its References (SPLICED_SEC_REFS);
# 16, S point 7 with the ratchet: the prospective uplift held by its running maximum.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    9: (3, {"policy_id": "FXWL-JP-9009", "fx_path": True}),
    10: (4, {"policy_id": "FXWL-JP-9010", "fx_path": True}),
    11: (6, {"policy_id": "FXWL-JP-9011", "low_cv": False}),
    12: (4, {"policy_id": "FXWL-JP-9012", "yen_out": False}),
    13: (3, {"policy_id": "FXWL-JP-9013", "target_g": 20.0}),
    14: (4, {"policy_id": "FXWL-JP-9014", "target_on": False, "target_action": "none"}),
    15: (8, {"policy_id": "FXWL-JP-9015", "rate_period_y": 1}),
    16: (7, {"policy_id": "FXWL-JP-9016", "idb_ratchet": True}),
}
VARIANT_MTHS = {9: (13, 90),
                10: (13, 70),
                11: (1, 2, 5, 12, 120, 239, 240),
                12: (13, 31),
                13: (60, 179, 180, 181),
                14: (60, 156, 157, 158),
                15: (11, 12, 13, 120),
                16: (12, 125, 300)}

# S's target month on each S point and variant with the election, the first policy month
# at which the yen surrender value meets the 目標額 (FXWholeLife_JP_S.target_month): a
# point in force at or past it has left the dollar ledger, so no splice month reaches it.
TARGET_MTHS = {3: 52, 4: 33, 9: 91, 10: 71, 12: 32}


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


# Each sex's terminal age in mort_table.csv, the first age whose rate is 1 (S's
# omega_age()).
OMEGA = {"M": 109, "F": 113}


def _cover(row):
    """The months of cover from issue of an S row: FXWholeLife_JP_S's proj_len(), on its
    columns, ``12 (omega - x + 1)``, to the end of the terminal age."""
    return 12 * (OMEGA[row["sex"]] - int(row["issue_age"]) + 1)


COVER = {p: _cover(row) for p, row in _s_table_with_variants().iterrows()}


def _in_force(p, d):
    """Whether S point ``p`` can be restated at month ``d``: inside its cover and before
    its target hit, where it has left."""
    return 0 < d < min(COVER[p], TARGET_MTHS.get(p, COVER[p]))


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last one, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *POINT_MTHS.get(p, ()),
                                  *(COVER[p] - e for e in END_MTHS)})
                 if _in_force(p, d))
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)
assert all(_in_force(p, d) for _, p, d in SPLICES)

# The default run's cases (the module docstring), each with what it is there for: the
# fewest among which the core-reach test finds every property and branch the full grid
# reaches.  The rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 2, 657): "the 低解約返戻金 point at 94, its cost of insurance capped at its fund",
    ("derived", 3, 1): "the converting target point in its second month, inside the dead zone",
    ("derived", 3, 51): "the converting target point the month before its hit, converting at 0",
    ("derived", 5, 240): "終身払 on its twentieth anniversary, its 特別積立金 at 0, its uplift carried",
    ("derived", 6, 7): "the APL point at its last interception, at t = 0",
    ("derived", 6, 239): "the APL point in its premium term's last month",
    ("derived", 6, 240): "the APL point at 払込満了, its cohort carried past it",
    ("derived", 7, 899): "the path point's last month: the prospective uplift, a path re-based",
    ("derived", 8, 360): "the SINGLE point on its second 積立利率計算基準日",
    ("derived", 12, 31): "the target surrendering at t = 0, paid out at the TTM, a rate move",
    ("derived", 15, 120): "a one-year 積立利率適用期間, on the tenth anniversary",
}
CORE_FUTURES = {
    (3, 120): "the converting target point issued at the horizon, on an anniversary",
    (6, 1): "the APL point issued a month on, the LEVEL shape off the anniversaries",
    (10, 1): "the surrendering target on the FX path a month on, the multiplier at its floor",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# The tests that run over every committed point run the core's by default and the rest on
# the full grid (GRIDS), as uklib's IP_UK_SEC does: the APL point at 5, its cohort and its
# advance carried, the 低解約返戻金 ramp and the ratchet in the frame; the converting target
# point at 24, its conversion in the frame; the surrendering one at 32, its surrender at
# t = 0, the dynamic surrender on; and the path point issued 13 months on, each by what it
# is, among which every flow and every counted cell is nonzero (CORE_POINTS, below the
# helpers).
CORE_ROWS = (("derived", 6, 5), ("derived", 3, 24), ("derived", 4, 32), ("future", 7, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one Reference FXWholeLife reads on the valuation clock (D7): S
# inflates from issue and SEC from the valuation date, so at the shipped 1% the expenses of
# a point opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.
# The clock itself is then asserted on its own, at the shipped rate.  The FX path, the
# other input on the valuation clock, is a table, and each row reads its own copy re-based
# to its month, which the generator makes from S's (D8).  No Reference ships off, and
# every module that ships off is on in the points and variants that switch it on.
# apl_int_rate applies from the valuation date in SEC and from issue in S, so the splice
# leaves it as shipped in both, the same rate before and after d, and the history tests
# change it at the valuation date.
SPLICED_REFS = {"inflation_rate": 0.0}

# What the splice sets in SEC alone: the menu of 積立利率適用期間 opened down to one year, so
# that variant 15, which FXWholeLife_JP_S projects without a menu, is projected here too.
# Every other row of the grid has the shipped 15 years, or 0 on the LEVEL shape, which the
# menu does not read.
SPLICED_SEC_REFS = {"rate_period_y_min": 1}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len and target_month count from the valuation date on SEC and from issue on S, so
# each differs by d, or by -k, by design; frame_mismatches asserts what proj_len must get
# right, that both frames end at the same instant, and every count asserts the month the
# target is met.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "target_month"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf", "net_cf_jpy")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "expenses_jpy", "net_cf",
                             "net_cf_jpy", "result_cf", "check_net_cf_resid",
                             "check_fx_ledger_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_av_roll_fwd_resid",
                       "check_cv_ledger_resid", "check_net_cf_resid",
                       "check_fx_ledger_resid"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("coi_rate", "coi_rate_mth", "mort_rate", "mort_rate_mth",
                   "lapse_rate_base", "lapse_dyn_factor", "lapse_rate", "lapse_rate_mth")

# The cells that scale with the count: both strands and everything they weight, the APL's
# aggregate advance among them.  Every other cell is a per-policy amount, a value, a rate,
# a clock, a rate of exchange or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_apl_init", "pols_if_init", "pols_new_biz", "pols_payer",
    "pols_if_apl", "pols_apl_new", "loan_total", "pols_if", "pols_if_at", "pols_death",
    "pols_lapse", "pols_target", "premiums", "claims", "conversions", "claim_expenses",
    "expenses", "commissions", "net_cf", "benefits_usd", "premiums_jpy", "benefits_jpy",
    "expenses_jpy", "net_cf_jpy", "fx_spread_jpy", "check_pols_roll_fwd_resid",
    "pols_exit_total", "check_cv_ledger_resid", "check_net_cf_resid",
    "check_fx_ledger_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the two
# strands, the month's decrements, then S's per-policy advance and rates, which no count
# moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_payer", "pols_if_apl", "pols_death",
               "pols_lapse", "pols_target", "loan_pp", "mort_rate", "lapse_rate"]
RATES = RESULT_POLS[7:]

# The five checks, in the model's order.
CHECKS = ("check_pols_roll_fwd", "check_av_roll_fwd", "check_cv_ledger", "check_net_cf",
          "check_fx_ledger")

# S's three timings of the count and BEF_NB, the one running in force adds; the fund's
# five; and the claims' kinds, in result_cf's order, and their total, ALL, the code S's
# claims(t) without a kind becomes (the Space docstring's *Codes*).
CODED = _FX_WHOLE_LIFE_CODED
TIMINGS = _FX_WHOLE_LIFE_CODED["pols_if_at"]
FUND_TIMINGS = _FX_WHOLE_LIFE_CODED["av_pp_at"]
KINDS = _FX_WHOLE_LIFE_CODED["claims"]
assert TIMINGS == ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
assert KINDS == ("DEATH", "LAPSE", "ALL")

# What each cell of a month holds outside cover, before issue and from the month cover has
# ended, as its docstring says: no flow, no rate read at an age or a policy year the policy
# does not have, no interception.  The type is part of the value: a count is a float in
# every branch and a flag a bool, because the C step types a cell by the values it returns
# (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing, and claims
# at each kind and at none, all 0.0.  The strands and their total are 0 before issue and
# the survivors of the terminal age, 0, at t = proj_len().
OUTSIDE_COVER = {
    "is_active": False, "coi_rate": 0.0, "coi_rate_mth": 0.0, "mort_rate": 0.0,
    "mort_rate_mth": 0.0, "lapse_rate_base": 0.0, "lapse_dyn_factor": 1.0,
    "lapse_rate": 0.0, "lapse_rate_mth": 0.0, "prem_charge_rate": 0.0, "prem_due_pp": 0.0,
    "charge_init": 0.0, "prem_to_av_pp": 0.0, "apl_intercept": False, "pols_apl_new": 0.0,
    "pols_new_biz": 0.0, "pols_payer": 0.0, "pols_if_apl": 0.0, "loan_total": 0.0,
    "loan_pp": 0.0, "pols_if": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_target": 0.0, "premiums": 0.0, "conversions": 0.0, "claim_expenses": 0.0,
    "expenses": 0.0, "commissions": 0.0, "check_cv_ledger_resid": 0.0}

# What each value at a time point holds before issue, ``t < t_entry()``, as its docstring
# says: no fund, no benchmark, no uplift, no charge or adjustment of a policy month the
# policy does not have, no rate of exchange and no target met.  From the end of cover each
# holds what FXWholeLife_JP_S holds there, which reads the values at t = proj_len(), the
# end of the terminal age: the surrender value of the last month's surrenders, the fund
# behind it and the 市場価格調整 of the month, which need not be 0 (OUTSIDE_COVER).  The guard
# test also calls av_pp_at before issue at each timing the month itself reads, all 0.0.
BEFORE_ISSUE = {
    "av_pp_bef_sr": 0.0, "av_pp": 0.0, "av0_pp": 0.0, "av0_pro_pp": 0.0, "idb_pp": 0.0,
    "special_reserve_pp": 0.0, "charge_coi": 0.0, "surr_charge_rate": 0.0, "mva_rem": 0.0,
    "mva_rate": 0.0, "low_cv_rate": 1.0, "cv_pp": 0.0, "fx_rate": 0.0, "target_hit": False}
BEFORE_ISSUE_TIMINGS = FUND_TIMINGS[:4]

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract, each an attained age or a policy year the policy does not have there.  The
# reads that guard themselves are held by their values in OUTSIDE_COVER.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state, in the table's order, and the cells running in force and compiling add
# to FXWholeLife_JP_S's, each of which the symbol map must name: the label of the point
# Projection takes by position, the decodes of its text columns, and the roll-forward's
# total, written out as the loop S's sum runs.
STATE = ("pols_if_apl_init", "loan_pp_init", "av_pp_init", "av0_pp_init", "idb_pp_init",
         "premium_jpy0_init")
DECODED_CELLS = ("shape_code", "is_single", "sex_code", "is_prospective", "is_convert",
                 "is_surrender", "fx_path_code")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "end_mth",
             "is_active", "pols_new_biz", *STATE, "point_id", *DECODED_CELLS,
             "pols_exit_total")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: measured at M7, the
# committed points' sweep runs at most 22 cells deep, the target's scan, the prospective
# benchmark's loop and the APL bound's included, but for one chain.  On the prospective
# basis nothing reads the 予定利率 benchmark, av0_pp, month by month, and the 特別積立金 of
# the tenth anniversary reads it first, cold, from the death benefit: its chain, one cell
# a month, runs from t_entry() to that anniversary, 128 deep on S point 7's twin and on
# the point issued 13 months on, 123 on the one restated at 125.  The limit passes it,
# and a backward recursion over the frame, through t + 1, which opens a chain as long as
# the frame, fails on every core point's, the shortest 568 months, and on the 24
# committed frames longer than 140 months, the longest 913.
CALL_DEPTH = 140

# The reads beyond t + 1 the model makes, as (reader, cell read): av0_pro_pp, the
# prospective benchmark, a discounted sum over the months to the end of cover, reads the
# monthly cost-of-insurance rate of every month after its own, as FXWholeLife_JP_S's does.
# Each rate is a closed form of the month, no state, guarded outside cover.  target_month,
# a cell without t, scans the frame forward from t_entry() and is read by every count from
# t on, so its read of later months is no read of one cell of t by another, and the rules
# test cannot see it: the counts read it as one value, as the C step will.  The rules test
# admits no other.
LOOK_AHEAD = frozenset({("av0_pro_pp", "coi_rate_mth")})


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


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`).

    A fixture does this as it closes its model, so that each point's caches are freed as
    the last reference to them goes, though they are frozen (:func:`_freeze`) and though
    pytest still holds the model while the fixture's teardown runs: closing alone leaves
    them for a collection that the freeze defers to the module's end.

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

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's
    S once more for each point it sweeps (:func:`_swept`), as uslib's ULSG_US_SEC module
    does, so that the collections after it no longer scan the objects a swept model
    holds.  The collection first means no garbage is frozen with them, and nothing released
    before it stays held.  :func:`_collector` undoes the freezes as the module ends; a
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


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the APL point at 5, which reads the lapse, mortality and charge
# tables on the LEVEL shape, and the path point issued 13 months on, whose duration_mth is
# below 0 and which reads its own path.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[3]

# The committed points the default run takes where a test asks only that the count checks'
# scaling work or that the runner's block sum, not how a flow is made.  The ten billion
# policies' default case takes the APL point at 5, on which every count check's residual
# passes its unscaled tolerance, beside its four rows of the scalings no committed point
# shows, the point issued at the horizon among them; the runner's block, the surrendering
# point at 32, in force, and the path point issued 13 months on, to be issued, their frames
# of two lengths.  The full grid takes the rest (JPLIB-SEC-PLAN.md §7, *Record — M19*, the
# Close's second part, the first finding of its review).
MANY_POINTS = CORE_POINTS[:1]
BLOCK_POINTS = CORE_POINTS[2], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed
    by ``edits``, as :func:`jp_sec_support.temp_inputs` takes them; its SEC folder.  A
    table the generator built brings its paths in ``edits``, under :data:`PATHS`."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=dict(edits or {}))


def _read_edited(tmp_path, edit, edits=None):
    """FXWholeLife_JP_SEC read from a copy whose SEC table is ``edit(_committed())``."""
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


def _refused_exactly(call, message):
    """``call()`` raises ``ValueError`` with ``message`` and nothing more, its whole line.

    For a message that ends in a number a refusal prints as the model holds it, a bound as
    an int: :func:`_refused` would pass "80.0" where "80" is meant, and "80" where "800"
    is printed.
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
    """Evaluate on an S point what the splice compares: the sweep, and the cells of a
    timing more.

    :func:`jp_sec_support.sweep` reaches ``FXWholeLife_JP_S``'s count at the timings no
    formula reads nowhere, ``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR``, nor its fund at
    ``BEF_PREM`` and ``AFT_INT``; a cell S never evaluates is compared nowhere.  They are
    evaluated here, at S's timings over the frame, so the splice and the future comparison
    see them too.  The scaling test runs it on SEC's points, whose timings are int codes
    from the C step on (:func:`_code`).
    """
    sweep(proj)
    for t in range(proj.proj_len()):
        for timing in TIMINGS[1:]:
            proj.cells["pols_if_at"](t, _code(proj, timing))
        for timing in FUND_TIMINGS:
            proj.cells["av_pp_at"](t, _code(proj, timing))


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`jp_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    spec's ``twin_arg_map``, ``None`` at stage ``"E"``.  Every comparison of a row with S
    goes through here, so each takes the C step's codes and map when they come
    (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried into Phase 1*).  FXWholeLife has no
    state keyed by an anniversary: its every state is a value of the month, so S's keys
    from ``d`` on are each a key SEC holds.
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map, **kwargs)


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock, ``result_av`` among them.
    Both to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at
    M11).  Then the cells of :data:`RESIDUALS` alone, at the floor of 1e-9: their exact
    value is 0.  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    found += _mismatches(s_proj, sec_proj, t_offset=month,
                         exempt=exempt | (set(s_proj.cells) - RESIDUALS))
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions.  The shipped 1% expense inflation runs from issue in S and from the
    valuation date here (D7), so :data:`INFLATED`'s three columns, and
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
    """The cases this run makes rows for: the core, or every one under JPLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Fixtures


@pytest.fixture(scope="module", autouse=True)
def _collector():
    """Undo, as the module ends, the freezes its module fixtures made (:func:`_freeze`).

    Set up before every other fixture of the module, it is torn down after them all, once
    every model the module read is closed, and then returns what was frozen to the
    collector and collects it, so that nothing frozen here outlives the module.
    """
    yield
    gc.unfreeze()
    gc.collect()


@pytest.fixture(scope="module")
def sec_read():
    """FXWholeLife_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(300)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then the committed points are
    swept (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    :data:`CORE_POINTS` by default and every one with ``JPLIB_SEC_FULL=1``, in table order
    and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2).  The reports of :data:`FINGERPRINT_REPORTS` the sweep computes on
    :data:`CORE_POINTS` are kept too, by key, for the fingerprint, which then computes
    the other points alone (J6).  Then every point is released (:func:`_release_all`), so
    that its caches serve the fixtures and tests after it, and each test recomputes the
    points it reads; the model is frozen out of the collector (:func:`_freeze`).  Returns
    ``(model, record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(300)": first.duration_mth(300),
              "keys": list(first.cells["duration_mth"].keys()), "deep": [], "reports": {}}
    del first
    labels = model.Data.model_point_table().index
    limit = mx.get_recursion()
    mx.set_recursion(CALL_DEPTH)
    try:
        for key, point_id in zip(point_keys(model), labels):
            if not (SEC_FULL or point_id in CORE_POINTS):
                continue
            try:
                swept = sweep(projection(model, key))
            except Exception as err:            # kept, so every point is swept
                record["deep"].append(f"point {point_id}: the sweep raised {_raised(err)}")
                continue
            if point_id in CORE_POINTS:
                record["reports"][key] = {name: swept[name] for name in FINGERPRINT_REPORTS}
    finally:
        mx.set_recursion(limit)
    _release_all(model)
    _freeze()
    yield model, record
    _release_all(model)
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """FXWholeLife_JP_SEC read in place, as committed, once swept cold (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """FXWholeLife_JP_S read in place, as committed, with every point a committed row
    continues swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it, the committed rows comparing every cell of the points they continue;
    the other points' reports are computed as a test asks for them.  It is frozen out of
    the collector once swept (:func:`_freeze`).  Scoped to :class:`TestBesideS`, which
    holds every test that reads it, so that S is closed as the class ends, its points
    released first (:func:`_release_all`), and its memory serves the tests after it.
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    table = _committed()
    continued = set(table.loc[table["row_kind"] != "twin", "source_policy_id"])
    try:
        for point_id, policy in model.Data.model_point_table()["policy_id"].items():
            if policy in continued:
                _sweep_s(_point(model, point_id))
        _freeze()
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both and
    :data:`SPLICED_SEC_REFS` in SEC.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table and FX paths of its
    own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with, and each
    row on the path reads S's path re-based to its own month.  Each S point is swept by the
    first case that compares a row of it (:func:`_swept`), and stays swept, frozen out of
    the collector, so the default run sweeps only the points its core reads; each SEC row
    is projected by the case that compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed before the committed model is swept, their points released first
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
    assert set(companions) == {PATHS}
    sec = mx.read_model(_sec_inputs(root / "sec", table, companions),
                        name=_name("sec_spliced"))
    for ref, value in {**SPLICED_REFS, **SPLICED_SEC_REFS}.items():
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
    :data:`LOOK_AHEAD`'s; and every call the full sweep found raising.  A precedent is a
    call's as modelx's dependency graph records it.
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


def _claim(x, t, kind):
    """Row ``x``'s claims of ``kind`` in month ``t``, the kind passed by :func:`_code`."""
    return x.claims(t, _code(x, kind))


def _paying(x, t):
    """Whether month ``t`` of row ``x`` is in cover and inside its premium term."""
    return x.is_active(t) and x.duration_mth(t) < x.prem_months_eff()


def _level(x):
    return x.shape() == "LEVEL"


def _risk(x, t):
    """The 保障部分 of row ``x`` in month ``t``, the benefit less the fund after the
    maintenance charge, which the cost of insurance is charged on, floored at 0."""
    return x.benefit_pp(t) - x.av_pp_at(t, _code(x, "AFT_CHARGE_MAINT"))


def _ramp(x, t, step):
    """Whether row ``x`` in month ``t`` is in cover at 低解約返戻金 step ``step``."""
    return x.low_cv() and x.is_active(t) and x.low_cv_rate(t) == x.charge_param(step)


def _apl_net_floored(x, t):
    """Whether row ``x``'s APL cohort surrenders in month ``t`` at a value net of its
    advance floored at 0: the surrender value at the month's end below the advance."""
    return (x.is_active(t) and x.pols_if_apl(t) > 0.0 and x.lapse_rate_mth(t) > 0.0
            and x.cv_pp(t + 1) < x.loan_pp(t))


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use and
# each event made at t = 0: a premium, 払込満了, a 特別積立金, an interception, a 積立利率計算基準日,
# a conversion and a surrender on the target, a target test inside the dead zone and a path
# re-based.  Later in the frame, every branch and both sides of every min and max the full
# grid reaches: the lapse table's last year, the premium charge's two rates, premiums and
# the months past them, each kind of claim, a conversion and a surrender on the target, the
# 解約控除 and its end, each step of the 低解約返戻金 ramp, the 市場価格調整 either side of 0
# and at a 積立利率計算基準日, each 特別積立金, the cost of insurance charged, nothing to charge
# it on and capped at the fund, the uplift on each basis, the SINGLE death benefit on
# either limb, the APL intercepting and its cohort past 払込満了, a death and a surrender net
# of the advance and one floored at 0, the dynamic multiplier at its floor, between and at
# its cap, the mortality cap, the path stepping, and each commission window.  The ratchet
# holding the uplift, its running maximum above the month's excess, binds on no row of the
# grid: at the shipped rates every fund on the ratchet grows faster than its benchmark, so
# that the excess never falls; an extract that carries a maximum above it is held by
# test_the_ratchet_s_maximum_is_read_from_the_model_point.
AT_VALUATION = {
    "an APL cohort carried": lambda x: x.pols_if_apl_init() > 0.0,
    "a fund above its benchmark carried": lambda x: x.av_pp_init() > x.av0_pp_init() > 0.0,
    "the ratchet's uplift carried": lambda x: x.idb_pp_init() > 0.0,
    "the yen paid at issue carried": lambda x: x.premium_jpy0_init() > 0.0,
    "a premium at t = 0": lambda x: x.duration_mth_init() > 0 and x.premiums(0) > 0.0,
    "払込満了 at t = 0": lambda x: (
        _level(x) and 0 < x.prem_months() == x.duration_mth_init()),
    "a 特別積立金 at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.special_reserve_pp(0) > 0.0),
    "an interception at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pols_apl_new(0) > 0.0),
    "a 積立利率計算基準日 at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.rate_period_y() > 1
        and x.duration_mth_init() % (12 * x.rate_period_y()) == 0),
    "a conversion at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.conversions(0) > 0.0),
    "a surrender on the target at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.target_action() == "surrender"
        and x.pols_target(0) > 0.0),
    "a target test inside the dead zone at t = 0": lambda x: (
        x.target_on() and 0 < x.duration_mth_init() < x.target_dead_zone_mths),
    "a path re-based": lambda x: x.fx_path() and x.duration_mth_init() > 0,
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: (
        x.is_active(t) and x.policy_year(t) <= x.data.lapse_last_year()),
    "past the lapse table's last year": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > x.data.lapse_last_year()),
    "the early premium charge": lambda x, t: (
        _paying(x, t) and x.prem_charge_rate(t) == x.charge_param("prem_charge_early")),
    "the late premium charge": lambda x, t: (
        _paying(x, t) and x.duration_mth(t) >= x.charge_param("prem_charge_early_months")),
    "a premium due": lambda x, t: x.premiums(t) > 0.0,
    "past the premium term": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) >= x.prem_months_eff()),
    "a death": lambda x, t: _claim(x, t, "DEATH") > 0.0,
    "a surrender": lambda x, t: x.pols_lapse(t) > 0.0 and _claim(x, t, "LAPSE") > 0.0,
    "a conversion": lambda x, t: x.conversions(t) > 0.0,
    "a surrender on the target": lambda x, t: (
        x.target_action() == "surrender" and x.pols_target(t) > 0.0),
    "the 解約控除": lambda x, t: x.is_active(t) and x.surr_charge_rate(t) > 0.0,
    "the 解約控除 ended": lambda x, t: x.is_active(t) and x.surr_charge_rate(t) == 0.0,
    **{f"the 低解約返戻金 step {step}": (lambda x, t, step=step: _ramp(x, t, step))
       for step in ("low_cv_ge4", "low_cv_3", "low_cv_2", "low_cv_1")},
    "a 市場価格調整 above 0": lambda x, t: x.is_active(t) and x.mva_rate(t) > 0.0,
    "a 市場価格調整 below 0": lambda x, t: x.is_active(t) and x.mva_rate(t) < 0.0,
    "a 積立利率計算基準日": lambda x, t: (
        x.is_active(t) and x.rate_period_y() > 1 and x.duration_mth(t) > 0
        and x.duration_mth(t) % (12 * x.rate_period_y()) == 0),
    "a 特別積立金": lambda x, t: x.special_reserve_pp(t) > 0.0,
    "the cost of insurance charged": lambda x, t: (
        x.is_active(t) and x.charge_coi(t) > 0.0),
    "no 保障部分 to charge": lambda x, t: (
        x.is_active(t) and x.coi_charged() and _risk(x, t) < 0.0),
    "the cost of insurance capped at the fund": lambda x, t: (
        x.is_active(t) and x.coi_charged() and 0.0 < x.charge_coi(t)
        == x.av_pp_at(t, _code(x, "AFT_CHARGE_MAINT"))),
    "the uplift on the fund basis": lambda x, t: (
        x.idb_basis() == "fund" and x.idb_pp(t) > 0.0),
    "the uplift on the prospective basis": lambda x, t: (
        x.idb_basis() == "prospective" and x.idb_pp(t) > 0.0),
    "the SINGLE death benefit the fund": lambda x, t: (
        not _level(x) and x.is_active(t) and x.av_pp(t) > x.cv_pp(t)),
    "the SINGLE death benefit the surrender value": lambda x, t: (
        not _level(x) and x.is_active(t) and x.cv_pp(t) > x.av_pp(t)),
    "an interception": lambda x, t: x.pols_apl_new(t) > 0.0,
    "the APL cohort past 払込満了": lambda x, t: (
        x.is_active(t) and x.pols_if_apl(t) > 0.0
        and x.duration_mth(t) >= x.prem_months_eff()),
    "a death net of the advance": lambda x, t: (
        x.pols_if_apl(t) > 0.0 and x.loan_pp(t) > 0.0 and _claim(x, t, "DEATH") > 0.0),
    "a surrender net of the advance": lambda x, t: (
        x.is_active(t) and x.pols_if_apl(t) > 0.0 and x.lapse_rate_mth(t) > 0.0
        and x.cv_pp(t + 1) > x.loan_pp(t) > 0.0),
    "a surrender net of the advance floored at 0": _apl_net_floored,
    "the dynamic multiplier at its floor": lambda x, t: (
        x.dyn_lapse() and x.is_active(t) and x.lapse_dyn_factor(t) == x.dyn_lapse_floor),
    "the dynamic multiplier between its floor and its cap": lambda x, t: (
        x.dyn_lapse() and x.is_active(t)
        and x.dyn_lapse_floor < x.lapse_dyn_factor(t) < x.dyn_lapse_cap),
    "the dynamic multiplier at its cap": lambda x, t: (
        x.dyn_lapse() and x.is_active(t) and x.lapse_dyn_factor(t) == x.dyn_lapse_cap),
    "the mortality cap": lambda x, t: x.is_active(t) and x.mort_rate(t) == 1.0,
    "the path stepping": lambda x, t: (
        x.fx_path() and x.t_entry() < t and x.fx_rate(t) != x.fx_rate(t - 1)),
    "the renewal commission": lambda x, t: (
        _level(x) and _paying(x, t) and x.duration_mth(t) >= x.comm_renewal_start),
    "the trail commission": lambda x, t: (
        not _level(x) and x.is_active(t)
        and x.duration_mth(t) < 12 * x.comm_trail_years),
    "past the commission windows": lambda x, t: (
        x.is_active(t) and x.commissions(t) == 0.0),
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


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from its values
    outside cover.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing, and ``claims`` at
    each kind and its total, in every month before issue and at ``t = proj_len()``, the
    first month after cover, which the count's look-ahead reads, against
    :data:`OUTSIDE_COVER`, the counts 0.0 there; a kind of claim the model does not know
    refused there as in cover; and every cell of :data:`BEFORE_ISSUE`, and the fund at
    each of :data:`BEFORE_ISSUE_TIMINGS`, in every month before issue.  Then whether any of
    :data:`IN_COVER_ONLY` was evaluated at a month outside cover on the way, which only a
    fresh ItemSpace can say: every read of the mortality and the lapse tables is keyed by
    one of them.  A cell that raises is reported as a fault too, so the scan goes on.
    """
    faults = []

    def ask(name, args, want):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # reported, so the scan goes on
            faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return
        if got != want or type(got) is not type(want):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")

    end = p.proj_len()
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        if t < p.t_entry():
            calls += [(name, (t,), want) for name, want in BEFORE_ISSUE.items()]
            calls += [("av_pp_at", (t, _code(p, timing)), 0.0)
                      for timing in BEFORE_ISSUE_TIMINGS]
        for name, args, want in calls:
            ask(name, args, want)
        try:
            got = p.cells["claims"](t, "ANNUITY")
        except Exception as err:            # the refusal, checked by its text
            if "invalid kind" not in str(err):
                faults.append(f"{where}: claims({t}, 'ANNUITY') raised {_raised(err)}")
        else:
            faults.append(f"{where}: claims({t}, 'ANNUITY') = {got!r}, not refused")
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


# ---------------------------------------------------------------------------
# The splice: T2, T3 and what their rows show
#
# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed before the committed model is swept (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, the guards on its future rows, the block and the core's reach."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records, kind,
                                                          s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a strand, a fund or a
        maximum the SEC row did not carry, or carried from the wrong instant, would make SEC
        part from S here, and nowhere else, because on a point issued at ``t = 0`` the two
        clocks coincide and the opening state is the issue value.  For the same reason it is
        the test that catches a policy month passed as ``t`` (R1a), and a path read on the
        wrong clock.  The frame comparisons read SEC row ``t`` against S row ``t + d`` in
        every column of ``result_cf`` and every column of ``result_pols`` both reports hold,
        and fail frames that end apart.  The cell comparison then evaluates every cell of
        S's but :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from
        month ``d`` on, moved onto SEC's clock: the count at every timing, the fund at every
        timing, the values, the rates of exchange, ``result_av`` and the claims of each kind
        among them.  Each compares to 1e-9 relative with no absolute floor, but the
        residuals, which keep the floor of 1e-9 (:func:`_compare`).  An S cell this model
        lacked would fail it.  The row is then recorded for the rules test and released
        (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
            assert sec_proj.target_month() == s_proj.target_month() - month
        finally:
            _settle(splice_records, (kind, s_point, month), sec, key)

    # ---------------------------------------------------------------------------
    # T3 -- future new business

    @pytest.mark.parametrize(
        "s_point, k",
        [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
         for case in FUTURES])
    def test_future_new_business_is_the_s_projection_k_months_on(self, spliced, splice_records,
                                                                 s_point, k):
        """Issued k months after the valuation date, the point is S's projection k months on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of the terminal
        age, in ``result_cf`` and in every column of ``result_pols`` S's has, and every cell
        of S's but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own
        frame, moved ``k`` later, the path among them, read on a copy re-based to ``-k``.
        Each compares as the splice compares, with no absolute floor but on the residuals
        (:func:`_compare`).  Before issue every column of ``result_cf`` and ``result_pols``
        is an exact zero, and the policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age or a policy year has been evaluated
        at a month before issue.  A count recursion based at ``t == 0`` rather than at
        ``t_entry()``, or a decrement count that evaluates its rate before asking whether
        the month is in cover, still gives the right numbers.  This is the only test that
        sees the first, and the guard test sees the second too.  The pre-issue rows are
        asserted present before they are asserted zero, in both reports.
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, "future", s_point, -k)
        sec_proj = projection(sec, key)
        try:
            df, pols = sec_proj.result_cf(), sec_proj.result_pols()
            assert _compare(s_proj, sec_proj, -k, FUTURE_EXEMPT) == []
            assert sec_proj.target_month() == s_proj.target_month() + k
            for report, frame in (("result_cf", df), ("result_pols", pols)):
                assert list(frame.index[:k]) == list(range(k)), report
                assert (frame.loc[:k - 1] == 0.0).all().all(), report
            assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == 1.0
            early = {name: sorted(args[0] for args in _cached_args(sec_proj.cells[name])
                                  if args[0] < k)
                     for name in (*DECREMENT_RATES, *IN_COVER_ONLY)}
            assert not any(early.values()), f"rates evaluated before issue: {early}"
        finally:
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2 on the splice's rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(self, spliced,
                                                                            splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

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
          precedents, but the one read :data:`LOOK_AHEAD` names, the prospective
          benchmark's discounted sum over the cost-of-insurance rates of every later month,
          each a closed form of its month that no state reaches.  The target's month, a
          cell without ``t`` that scans the frame forward, is read by each count as one
          value, and is no read of one month by another that the graph records.
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.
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
    # What else reads the splice: the guards on its future rows, the block and the core's
    # reach

    @pytest.mark.parametrize("grid", GRIDS)
    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced, grid):
        """Outside cover each cell holds its value there, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else, each cell of a month holds :data:`OUTSIDE_COVER`'s value,
        and before issue each value at a time point holds :data:`BEFORE_ISSUE`'s; the
        strands and their total are 0.0 before issue and the survivors at ``t =
        proj_len()``, which the terminal age makes 0.0, as ``FXWholeLife_JP_S``'s
        ``pols_if(proj_len())`` is.  So afterwards none of :data:`IN_COVER_ONLY` may hold a
        value from outside cover: ``is_active``'s docstring promises that outside cover no
        count evaluates a rate, and no table is read at an attained age or a policy year the
        policy does not have.

        The committed table's one point issued after the valuation date is the path point,
        so the same scan runs on the splice's future rows, the core's or, with
        ``JPLIB_SEC_FULL=1``, all of them: the SINGLE shape, the target and the APL among
        them.  Each row is made afresh first and released after.  The default run scans
        :data:`CORE_POINTS` and the future rows, and the full grid the other committed
        points.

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
                if _on_grid(grid, point_id):
                    faults += _outside_cover_faults(projection(model, key),
                                                    f"point {point_id}")
        finally:
            _release_all(model)
            model.close()
        if grid == "full":
            assert not faults, (
                f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))
            return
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

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 6's twin, the point restated at month 7 and the point issued a month on, the
        core's two rows of that point, summed as ``run_sec.py --block`` sums them, are
        indexed 0..780 and equal S's frame added to itself moved 7 months earlier and a
        month later.  A model whose frames sat on the policy clock would fail it.
        """
        s, sec = spliced
        cases = (("derived", 6, 7), ("future", 6, -1))
        keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
        assert len(keys) == 2, "the block's rows are the core's"
        twin = _row_key(sec, "twin", 6, 0)
        try:
            frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
        finally:
            for key in (twin, *keys):
                _release(sec, key)
        block = pd.concat(frames).groupby(level="t").sum()
        sdf = _point(s, 6).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 7).loc[0:],
                              sdf.set_axis(sdf.index + 1)]).groupby(level=0).sum()
        assert list(block.index) == list(range(781))
        assert frame_mismatches(expected, block) == []

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both shapes, both
        sexes, a premium term and 終身払, each module and election, the declared rate above
        its floor, a rate move, a mortality factor, the yen paid in and out at the TTM and a
        one-year 積立利率適用期間; and each kind of valuation month: the second month, an
        anniversary, mid-year, the month before an anniversary, inside the 解約控除 and past
        it, the premium term's last month, 払込満了 itself and after it, inside the target's
        dead zone, the month before a target hit, the terminal age and the last month of
        cover.  And of some core future case: issued off the valuation anniversaries and on
        them, more than a year on, each shape, the path, the target and the horizon.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, each event at ``t = 0``; and every branch and both sides of every ``min`` and
        ``max`` the full grid reaches.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        def level(p):
            return at(p, "shape") == "LEVEL"

        def prem_end(p):
            return int(at(p, "prem_months")) if level(p) else 1

        modules = {
            "the 低解約返戻金特則": lambda p: bool(at(p, "low_cv")),
            "the ratchet": lambda p: level(p) and bool(at(p, "idb_ratchet")),
            "the prospective uplift": lambda p: (
                level(p) and at(p, "idb_basis") == "prospective"),
            "the target converting": lambda p: (
                bool(at(p, "target_on")) and at(p, "target_action") == "convert"),
            "the target surrendering": lambda p: (
                bool(at(p, "target_on")) and at(p, "target_action") == "surrender"),
            "dynamic surrender": lambda p: bool(at(p, "dyn_lapse")),
            "the APL": lambda p: bool(at(p, "apl_on")),
            "the FX path": lambda p: bool(at(p, "fx_path")),
        }
        splices = {
            **{f"the {x} shape": (lambda k, p, d, x=x: at(p, "shape") == x)
               for x in ("LEVEL", "SINGLE")},
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "a premium term": lambda k, p, d: level(p) and at(p, "prem_months") > 0,
            "終身払": lambda k, p, d: level(p) and at(p, "prem_months") == 0,
            **{name: (lambda k, p, d, m=m: m(p)) for name, m in modules.items()},
            "a declared rate above its floor": lambda k, p, d: (
                at(p, "credit_rate") > at(p, "guar_floor")),
            "a rate move": lambda k, p, d: at(p, "mva_delta") != 0.0,
            "a mortality factor": lambda k, p, d: at(p, "mort_adj") != 1.0,
            "paid out at the TTM": lambda k, p, d: (
                bool(at(p, "yen_in")) and not at(p, "yen_out")),
            "paid in and out in US dollars": lambda k, p, d: (
                not at(p, "yen_in") and not at(p, "yen_out")),
            "a one-year 積立利率適用期間": lambda k, p, d: (
                not level(p) and at(p, "rate_period_y") == 1),
            "in the second month": lambda k, p, d: d == 1,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "mid-year": lambda k, p, d: d % 12 != 0,
            "in the month before an anniversary": lambda k, p, d: (d + 1) % 12 == 0,
            "inside the 解約控除": lambda k, p, d: d < 120,
            "past the 解約控除": lambda k, p, d: d >= 120,
            "in the premium term's last month": lambda k, p, d: (
                level(p) and d == prem_end(p) - 1),
            "at 払込満了": lambda k, p, d: level(p) and 0 < prem_end(p) == d,
            "after 払込満了": lambda k, p, d: level(p) and 0 < prem_end(p) < d,
            "inside the target's dead zone": lambda k, p, d: (
                bool(at(p, "target_on")) and d < 12),
            "in the month before a target hit": lambda k, p, d: (
                d == TARGET_MTHS.get(p, 0) - 1),
            "at the terminal age": lambda k, p, d: d >= COVER[p] - 12,
            "in the last month of cover": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            **{f"the {x} shape": (lambda p, k, x=x: at(p, "shape") == x)
               for x in ("LEVEL", "SINGLE")},
            "the FX path": lambda p, k: bool(at(p, "fx_path")),
            "the target": lambda p, k: bool(at(p, "target_on")),
            "at the horizon": lambda p, k: k == 120,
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
    # C4's also

    def test_the_c4_comparisons_ask_every_code_on_every_row(self, spliced):
        """C4's ``also`` asks every code its cells take, in every month of every row.

        The full sweep reaches a cell of a code only at the codes some swept cell asks of
        it, and no formula reads the count at ``BEF_DECR``, ``BEF_LAPSE`` or ``AFT_DECR``,
        nor the fund at ``BEF_PREM`` or ``AFT_INT``: the compiled model's values there
        would go uncompared but for the also, and nothing in a comparison shows what it
        leaves out.  So the cells of a code are read from the model, each of a month and a
        timing or a kind (:func:`_coded_cells`), and must be ``pols_if_at``, ``av_pp_at``
        and ``claims``; and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, its :data:`CORE_POINTS` by
        default and every committed point on the full grid, and on every row of the splice
        grid this run selects, the twins, the rows restated in force and the future rows
        among them, each such cell is asked every code in the caches' one inner width,
        0 to 8, in the row's first month on the books, and the codes it takes are those it
        does not refuse, ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the
        count's four timings, the fund's five, and the claims' two kinds and their total,
        ``ALL``, whose 3 to 8, inside the width, the cell refuses.  :data:`CODED` must name
        exactly the codes each takes, by the model's own References, row by row.

        Then :func:`_fx_whole_life_c4_also` is run on each of those rows, and raises
        nothing, and on a stand-in of each (:class:`_Asked`), one at a time, which records
        what the also itself asks: a cache would hold a code one cell asks of another,
        ``av_pp_at`` at ``AFT_CHARGE`` asking it at ``AFT_CHARGE_MAINT``, so that a code
        dropped from the also would still be found there.  It must ask each cell of a code
        at every code the cell takes on the row, in every month of the frame and the month
        after it, and no other, so that a code left out, or one too many, on one kind of
        row fails here, where a union over the rows would pass it.  And it must be the
        spec's ``c4_also``, which the conventions' C4 on the committed points passes
        (``jp_sec_support.spec_c4_also``).  Needs no compiler.
        """
        width, found, rows = _inner_width(), [], 0
        assert width == 9, width
        committed = list(_committed().index) if SEC_FULL else list(CORE_POINTS)
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            for name, model in (("committed", fresh), ("spliced", spliced[1])):
                for key, label in zip(point_keys(model),
                                      model.Data.model_point_table().index):
                    if name == "committed" and label not in committed:
                        continue
                    p = projection(model, key)
                    where = f"{name} row {label}"
                    coded = {cell: parameters[1]
                             for cell, parameters in _coded_cells(p).items()}
                    if coded != {"pols_if_at": "timing", "av_pp_at": "timing",
                                 "claims": "kind"}:
                        found.append(f"{where}: the cells of a code are {coded}")
                    taken, lines = _codes_taken(p, width)
                    found += [f"{where}: {line}" for line in lines]
                    named = {cell: {_code(p, n) for n in names}
                             for cell, names in CODED.items()}
                    if named != taken:
                        found.append(f"{where}: the cells of a code take {taken} in "
                                     f"modelx, CODED names {named}")
                    try:
                        _fx_whole_life_c4_also(p)
                    except Exception as err:        # a code the row cannot compute
                        found.append(f"{where}: the also raised {_raised(err)}")
                    stand_in = _Asked(p)
                    _fx_whole_life_c4_also(stand_in)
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
                    _release(model, key)
        finally:
            _release_all(fresh)
            fresh.close()
        spliced_rows = len(spliced[1].Data.model_point_table())
        assert rows == len(committed) + spliced_rows and not found, (rows, found[:10])
        assert SPEC.c4_also is _fx_whole_life_c4_also, SPEC.c4_also
        assert spec_c4_also(SEC) is _fx_whole_life_c4_also


# ---------------------------------------------------------------------------
# C4's also, the codes the caches take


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
    (width,) = {size[1] for key, size in sizes.items() if isinstance(size, tuple)}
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
    """A stand-in for a point, which records what :func:`_fx_whole_life_c4_also` asks of
    each cell of a code, the arguments of each call, over the point's frame; its
    References and its frame are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


# ---------------------------------------------------------------------------
# D3's closed-form clock, and R2's and D5's chains on the committed points


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(300)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 301 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, the committed points are swept, each column in ascending ``t``,
      :data:`CORE_POINTS` by default and every one with the full grid (:func:`sec_read`).
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow, and so do the target's scan, the prospective benchmark's loop and the
      APL bound's; the 予定利率 benchmark's chain on the prospective basis, which the
      特別積立金 reads first at the tenth anniversary, runs from ``t_entry()`` to it, as
      the limit allows.  A backward recursion over the frame, through ``t + 1``, opens a
      chain as long as the frame, which a compiled model would run on the C stack (F7), and
      fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(300)"] == 300
    assert record["keys"] == [300]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# its base (D5): the cells above the chain and those below it, the first month's rates and
# charges and Data's first reads of its tables.  Measured at M8 on a model just read, at
# the longest frame proj_len() admits on each shape (_longest_rows): a cold net_cf in the
# last month runs 11 cells beyond its chain on the LEVEL shape, 1,306 deep, the count
# before new business 11, the APL's cohort and its advance 9, the advance in the terminal
# age's first month too, the uplift 7, without the 保障部分 charge too, the fund and its
# benchmark 6 and the paying strand 5; on the SINGLE shape net_cf 8, 1,375 deep, the
# count before new business 7, the paying strand 5 and the fund and its benchmark 4; at
# M7, before the C step, the count before new business and the APL's two one fewer.  Each
# row issued 120 months on runs as deep as the one issued now, its chain stopping at
# t_entry().  FXWholeLife_JP_S's fund runs five cells a month, av_pp_bef_sr through
# av_pp_at at three timings, and its cold net_cf 5,762 deep over 1,152 months from issue
# at 18, 6,907 on the prospective basis (JPLIB-SEC-PLAN.md §6.5).  Any chain of two cells
# a month runs a frame's length beyond.
CHAIN_OVERHEAD = 14

# The longest frame proj_len() admits on each shape (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*): a female life, whose terminal age is 113, the later
# of the two, from the youngest issue age the contract writes, issue_age_min_level, 6, on
# the LEVEL shape, 1,296 months, and issue_age_min_single, 0, on the SINGLE shape, 1,368.
# Each reads ages below the shipped mortality table's 18, and so is read on the table
# carried down to 0 (_extended), as proj_len() admits any cover a table prices.  Each
# issued 120 months on, the shipped future_horizon_mth, adds 120.
YOUNGEST = {"LEVEL": 6, "SINGLE": 0}

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The two strands,
# their total before new business, the APL's aggregate advance and net_cf over them; the
# fund, its benchmark and the ratchet's uplift.  The APL and the ratchet are written on the
# LEVEL shape alone, so their chains head nothing on the SINGLE one, whose cells return 0
# there before any recursion.
CHAIN_HEADS = (("net_cf", None), ("pols_payer", None), ("pols_if_apl", None),
               ("loan_total", None), ("pols_if_at", "BEF_NB"), ("av_pp", None),
               ("av0_pp", None), ("idb_pp", None))
LEVEL_ONLY = frozenset({"pols_if_apl", "loan_total", "idb_pp"})

# The months before the frame's last at which a head is called instead: the APL's
# aggregate advance in the terminal age's first month, 11 before, the last its cohort is
# in force, the shipped table's q of 1 at 113 ending it; past it the advance per policy,
# 0 on an empty cohort before it reads the total, would cut any chain through it.
HEAD_BEFORE_LAST = {"loan_total": 11}


def _no_coi(table):
    """The charge table with no 保障部分 charged on the LEVEL shape, the uplift's inputs
    in the test below.  Charged, the fund's chain forms each month's uplift through the
    charge's amount at risk before the ratchet reads the month before, which then recurses
    through nothing; uncharged, the fund carries none of it, and the ratchet's chain runs
    alone."""
    at = (table["shape"] == "LEVEL") & (table["item"] == "coi_charged")
    return table.assign(value=table["value"].where(~at, 0.0))


def _extended(table):
    """The shipped mortality table with each sex carried down from its first age, 18, to
    0, at its rate there: the ages the youngest issue age of each shape reads."""
    rows = []
    for sex in ("M", "F"):
        first = table.loc[table["sex"] == sex].sort_values("age").iloc[0]
        rows += [{"sex": sex, "age": age, "mort_rate": float(first["mort_rate"]),
                  "provenance": "a test extension"} for age in range(int(first["age"]))]
    return pd.concat([pd.DataFrame(rows), table], ignore_index=True)


def _longest_rows():
    """The two shapes at the longest frame ``proj_len()`` admits, the LEVEL shape paying
    for life and for 240 months, issued now and 120 months on, and each row's frame and
    ``t_entry()``.

    S point 6's twin, the APL and the ratchet on the LEVEL shape, issued to a woman at
    :data:`YOUNGEST`'s 6, paying for 240 months and, without the 低解約返戻金特則, which a
    point paying for life cannot elect, for life; and S point 8's twin, the SINGLE shape,
    issued to a woman at 0; each issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 1,296 and 1,416 months on the LEVEL shape and 1,368
    and 1,488 on the SINGLE one, the longest ``proj_len()`` admits, whose chains stop at
    ``t_entry()``.  The rows are read on the mortality table carried down to 0
    (:func:`_extended`).  Returns ``(rows, frames)``, each frame ``(label, shape, months,
    t_entry(), the grid it runs on)``: the LEVEL shape paying for 240 months issued 120
    months on by default, the APL's chains the longest it runs, and the other five with the
    full grid.
    """
    committed = _committed()
    level, single = _label(committed, "twin", 6, 0), _label(committed, "twin", 8, 0)
    top = committed.index.max()
    labels = [level, *range(top + 1, top + 6)]
    rows = pd.concat([
        committed.loc[[level] * 4].assign(sex="F", issue_age=YOUNGEST["LEVEL"]),
        committed.loc[[single] * 2].assign(issue_age=YOUNGEST["SINGLE"])]).set_axis(
            labels).rename_axis("point_id")
    rows = _set("prem_months", [top + 2, top + 3], 0)(rows)
    rows = _set("low_cv", [top + 2, top + 3], False)(rows)
    rows = _set("duration_mth", [top + 1, top + 3, top + 5], -120)(rows)
    frames = ((level, "LEVEL", 1296, 0, "full"), (top + 1, "LEVEL", 1416, 120, "core"),
              (top + 2, "LEVEL", 1296, 0, "full"), (top + 3, "LEVEL", 1416, 120, "full"),
              (top + 4, "SINGLE", 1368, 0, "full"), (top + 5, "SINGLE", 1488, 120, "full"))
    return rows, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", GRIDS)
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path, grid, request):
    """Called cold, each chain runs one cell a month back to its base, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of five cells a month, which gives the same numbers, needs five times the stack
    on every platform (F7); ``FXWholeLife_JP_S``'s fund runs five cells a month, through
    ``av_pp_bef_sr`` and ``av_pp_at`` at three timings.  On a model just read, nothing is
    cached, so modelx's stack trace counts how deep a call runs, its deepest path's length,
    against one cell a month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of
    :data:`CHAIN_HEADS` in the last month of the frame, the APL's advance in the terminal
    age's first month, the last its cohort is in force (:data:`HEAD_BEFORE_LAST`), those of
    :data:`LEVEL_ONLY` on the LEVEL shape alone, the uplift on inputs that charge it no
    保障部分, whose chain the fund's would otherwise carry (:func:`_no_coi`), each on a read
    of its own (:func:`_cold_trace`), at the longest frame ``proj_len()`` admits on each
    shape, paying for life and for 240 months on the LEVEL one, issued now and 120 months
    on (:func:`_longest_rows`), each row's frame asserted first, as uslib's §7.5 *Record —
    M5* and uklib's M1 ask: the LEVEL row paying for 240 months issued 120 months on, 1,416
    months, by default, its traces the refusal scan reads too (:func:`cold_traces`), and
    the other five with the full grid.
    """
    if grid == "core":
        label, months, entry, traces = request.getfixturevalue("cold_traces")
        runs = [(label, months, entry, cell, trace) for cell, trace in traces.items()]
    else:
        rows, frames = _longest_rows()
        folder = _sec_inputs(tmp_path / "shipped", rows, {MORT: _extended})
        no_coi = _sec_inputs(tmp_path / "no_coi", rows, {MORT: _extended, CHARGE: _no_coi})
        runs = [(label, months, entry, cell,
                 _cold_trace(no_coi if cell == "idb_pp" else folder, label, cell, timing,
                             months))
                for label, shape, months, entry, on in frames if on == grid
                for cell, timing in CHAIN_HEADS
                if shape == "LEVEL" or cell not in LEVEL_ONLY]
    found = []
    for label, months, entry, cell, trace in runs:
        assert trace["frame"] == (months, entry), (label, cell, trace["frame"])
        args = trace["args"]
        depth, chain = len(trace["stack"]), args[0] - entry
        if not chain <= depth <= chain + CHAIN_OVERHEAD:
            found.append(f"point {label}: {cell}{args} cold runs {depth} cells deep, where "
                         f"one cell a month back to {entry} is {chain} and "
                         f"{CHAIN_OVERHEAD} more are allowed")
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
    (UKLIB-SEC-PLAN.md, M10): at stage E this model's timings and kinds were strings,
    ``"BEF_NB"`` and ``"DEATH"``, which its chain cells compared, and the half that refuses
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


def _cold_trace(folder, label, cell, timing, months):
    """``cell`` called cold on point ``label`` of a model just read from ``folder``, whose
    frame is ``months`` long, as the cold-chain test calls it: in the frame's last month,
    or :data:`HEAD_BEFORE_LAST`'s, at ``timing`` if it takes one.

    Returns ``{"frame": (proj_len(), t_entry()), "args": the call's arguments, "stack":
    the cells on the stack where it runs deepest (:func:`_deepest_stack`), whose number is
    how deep it runs, "faults": each such cell of ``Projection``'s, by its places that
    format text (:func:`_text_faults`)}``, the model closed.
    """
    fresh = mx.read_model(folder, name=_name("cold"))
    try:
        p = _point(fresh, label)
        month = months - 1 - HEAD_BEFORE_LAST.get(cell, 0)
        args = (month,) if timing is None else (month, _code(p, timing))
        frame = (p.proj_len(), p.t_entry())
        stack = _deepest_stack(p, cell, args)
        faults = {name: _text_faults(p.cells[name]) for name in set(stack)
                  if name in p.cells}
    finally:
        _release_all(fresh)
        fresh.close()
    return {"frame": frame, "args": args, "stack": stack, "faults": faults}


@pytest.fixture(scope="module")
def cold_traces(tmp_path_factory):
    """The default row's chains, each called cold once for the two tests that read it:
    ``(label, months, t_entry(), {head: trace})`` (J6).

    The row is :func:`_longest_rows`' on the core grid, the LEVEL shape paying for 240
    months issued 120 months on, 1,416 months, whose every chain runs; each of
    :data:`CHAIN_HEADS` is called on it as the cold-chain test calls it
    (:func:`_cold_trace`), the uplift on inputs that charge no 保障部分 (:func:`_no_coi`).
    One trace gives both what the cold-chain test asserts, how deep each call runs, and
    what the refusal scan reads, the cells its deepest path holds and how each formats
    text, so that the default run calls each head cold once, and either test, run alone,
    computes them.
    """
    rows, frames = _longest_rows()
    (label, shape, months, entry, _), = [f for f in frames if f[4] == "core"]
    root = tmp_path_factory.mktemp("cold")
    folder = _sec_inputs(root / "shipped", rows, {MORT: _extended})
    no_coi = _sec_inputs(root / "no_coi", rows, {MORT: _extended, CHARGE: _no_coi})
    traces = {cell: _cold_trace(no_coi if cell == "idb_pp" else folder, label, cell, timing,
                                months)
              for cell, timing in CHAIN_HEADS if shape == "LEVEL" or cell not in LEVEL_ONLY}
    return label, months, entry, traces


# The cells the chains recurse through, as each head's deepest path holds them: the two
# strands and the APL's aggregate advance, each of which reads its own month before, and
# the fund and its benchmark, each the same.  claims is held twice on net_cf's path too,
# its total calling a kind, which recurses through no month; and the uplift's chain,
# through idb_pp(t - 1), runs under its benchmark's, which the uplift reads first, and so
# is on no deepest path.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_payer", "pols_if_apl", "loan_total", "av_pp", "av0_pp"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", GRIDS)
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path, grid, request):
    """No cell a cold call's deepest path holds more than once formats a refusal
    (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, and the label accessors, each
    read once at a chain's foot.  On a model just read, at the longest frame ``proj_len()``
    admits on each shape (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` the shape
    writes is called cold as the cold-chain test calls it, under modelx's stack trace
    (:func:`_cold_trace`), and the cells on the stack at its deepest point are counted.  A
    cell held there twice or more is one a chain recurses through; none of them may raise
    other than one exception on one string constant, nor format text anywhere in its
    formula (:func:`_text_faults`).  :data:`CHAIN_CELLS` must be among the cells checked,
    or the test would check less than it says.  The default run reads the cold-chain
    test's traces of the LEVEL shape paying for 240 months issued 120 months on, whose
    every chain runs (:func:`cold_traces`), and the full grid traces the SINGLE shape
    issued now.
    """
    if grid == "core":
        label, _, _, traces = request.getfixturevalue("cold_traces")
        runs = [(label, cell, trace) for cell, trace in traces.items()]
    else:
        rows, frames = _longest_rows()
        folder = _sec_inputs(tmp_path, rows, {MORT: _extended})
        label, kind, months, _, _ = frames[4]     # the SINGLE shape issued now, fifth
        runs = [(label, cell, _cold_trace(folder, label, cell, timing, months))
                for cell, timing in CHAIN_HEADS
                if kind == "LEVEL" or cell not in LEVEL_ONLY]
    found, checked = set(), set()
    for label, cell, trace in runs:
        stack, faults = trace["stack"], trace["faults"]
        held = {name for name in stack if stack.count(name) > 1}
        checked |= held
        for name in sorted(held):
            if faults[name]:
                found.add(f"point {label}: {cell}{trace['args']}: {name}, held "
                          f"{stack.count(name)} times on the deepest path, formats text: "
                          f"{faults[name]}")
    want = CHAIN_CELLS if grid == "core" else CHAIN_CELLS - LEVEL_ONLY
    assert want <= checked, sorted(checked)
    assert not found, sorted(found)


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


@pytest.mark.parametrize("grid", GRIDS)
def test_the_count_rolls_forward_through_new_business_decrements_and_exits(sec_model, grid):
    """The count leaves month t by its deaths, its surrenders and the target.

    On the committed points, :data:`CORE_POINTS` by default and the others with the full
    grid, and at every ``t`` of each frame, the count weighting month ``t``,
    ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the three outflows of month ``t``, to 1e-12: the
    deaths on both strands, the surrenders not intercepted and the APL cohort's own, and
    the policies leaving on the target; the policies the APL intercepts move from the
    paying strand to the cohort, and leave neither the count nor the books.  The count
    carried into ``t = proj_len()`` is the survivors of the terminal age, 0, and so the step
    from the last row closes too.  The count carried into the next month is the
    end-of-month count, ``pols_if_at(t, "AFT_DECR")``, and from the first month on the books
    it is the two strands' sum, ``pols_payer(t + 1) + pols_if_apl(t + 1)``, no policy
    issued after it: the strands are carried separately.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t`` plus the new business of ``t + 1``, and row 0 opens from the two
    strands carried in, ``pols_if_init()`` and ``pols_if_apl_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        if not _on_grid(grid, point_id):
            continue
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = p.pols_death(t) + p.pols_lapse(t) + p.pols_target(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            carried = p.pols_if_at(t + 1, bef_nb)
            assert carried == p.pols_if_at(t, aft), (point_id, t)
            if t >= p.t_entry():
                strands = p.pols_payer(t + 1) + p.pols_if_apl(t + 1)
                assert carried == strands and p.pols_new_biz(t + 1) == 0.0, (point_id, t)
        assert p.pols_if_at(p.proj_len(), bef_nb) == 0.0, point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        outflows = ["pols_death", "pols_lapse", "pols_target"]
        carried = (pols["pols_if"] - pols[outflows].sum(axis=1)).shift(1)
        opening = p.pols_if_init() + p.pols_if_apl_init()
        expected = carried.fillna(opening) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id
        _release(sec_model, key)


# What T4 multiplies the counts by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf
# and net_cf_jpy, premiums less outgo, which cross 0.
CANCELLING = frozenset({"net_cf", "net_cf_jpy"})

# The per-policy cells that are a quotient of two counted ones, each scaled and rounded
# apart, so that T4 holds them to 1e-12 relative rather than bit for bit: loan_pp,
# FXWholeLife_JP_S's average advance, the cohort's balance, loan_total, over its count,
# pols_if_apl.  Measured at M7 at 2.5 times the counts: loan_pp moves on every month of
# the four APL points, by 6.3e-15 relative at most, and no other per-policy cell moves.
QUOTIENTS = frozenset({"loan_pp"})

# The residual in yen, whose floor in T4 is a dollar's 1e-9 at the point's first rate: the
# yen ledger's rounding is a yen amount's, the 目標額's conversion of some 1.6 * 10**7 yen
# among them.  Measured at M7 at 2.5 times the counts: 3.7e-9 yen at most, on the target
# points, 0.023 of that floor; the dollar residuals 2.3e-12 at most.
YEN_RESIDUALS = frozenset({"check_fx_ledger_resid"})


def _scaled(table, factor):
    """The table with both strands' counts multiplied by ``factor``."""
    return table.assign(policy_count=factor * table["policy_count"],
                        pols_if_apl_init=factor * table["pols_if_apl_init"])


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(sec_model, tmp_path,
                                                                    grid):
    """The counts are weights: 2.5 times every count, 2.5 times every flow, the same per
    policy.

    The committed model, and a copy of its table with both strands, ``policy_count`` and
    ``pols_if_apl_init``, multiplied by :data:`COUNT_FACTOR`, are each read.  Every module
    that ships off is on in the committed points that switch it on, the APL, the target,
    dynamic surrender and the path, so every flow is nonzero on some point.  On every point
    ``result_cf``'s flows and the counts of ``result_pols`` are 2.5 times the committed
    table's, element by element, to 1e-12 relative: a scaled count is a computed float,
    which may come back from the CSV within two ulps (``jp_sec_support``'s module
    docstring).  ``result_cf``'s fund and surrender value and ``result_pols``'s rates are
    the committed table's exactly, and its average advance, a quotient of two scaled counts,
    to 1e-12 relative (:data:`QUOTIENTS`).  So is every other cell of :data:`COUNTED`, at
    every argument the sweep of the committed point cached, :data:`CANCELLING`'s two to
    1e-12 of their largest magnitude on the point: the count at each timing, the APL's
    aggregate advance and the claims of each kind among them, and the residuals, a rounding
    about 0 on that many policies, to the residuals' floor of 1e-9, a dollar's, which the
    yen ledger's takes in yen at the point's first rate (:data:`YEN_RESIDUALS`); and so is
    the average advance, at every argument that sweep cached.  And every other cell outside
    :data:`COUNTED` (the fund, the values, every rate, both clocks, the target's month, the
    flags) agrees bit for bit at every argument that sweep cached.
    So a flow that dropped the count, or read it as whole policies, which a table of counts
    of 1 hides from every comparison with S and a count doubled hides here, fails, and so
    does an APL cohort carried as a share of the paying count, which would not follow its
    own.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    base = sec_model
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", _scaled(table, COUNT_FACTOR)),
                           name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    per_policy = {"result_cf": ("av_pp", "cv_pp"), "result_pols": tuple(RATES)}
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
                flows = [c for c in b.columns if c not in per_policy[report]]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                same = [c for c in per_policy[report] if c not in QUOTIENTS]
                assert d[same].equals(b[same]), (key, report)
                for c in QUOTIENTS & set(per_policy[report]):
                    assert ((d[c] - b[c]).abs() <= 1e-12 * b[c].abs()).all(), (key, report, c)
            residuals = {c for c in RESIDUALS if c in COUNTED}
            for name in counted:
                floor = 1e-9 if name in residuals else 0.0
                if name in YEN_RESIDUALS:
                    floor *= one.fx_rate(one.t_entry())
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
            for name in QUOTIENTS:
                for args in _cached_args(one.cells[name]):
                    want, got = one.cells[name](*args), many.cells[name](*args)
                    assert abs(got - want) <= 1e-12 * abs(want), (key, name, args, got, want)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED | QUOTIENTS,
                                   rtol=0.0, atol=0.0) == []
            _release(scaled, scaled_key)
            _release(base, key)
    finally:
        _release_all(scaled)
        scaled.close()
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


# The count the checks are run on below, where FXWholeLife_JP_S's checks give way, each of
# the four (JPLIB-SEC-PLAN.md H9).  Measured at M7 on the committed points: the
# roll-forward's worst residual passes its unscaled tolerance 17.6 times at 10**8 and 1,818
# times at 10**10, and the yen translation's, which S scales by the sum assured in yen, 7.8
# times at 10**8 and 2,007 times at 10**10; the cash flow statement's, which S scales by the
# sum assured, reaches 0.08 of its own at 10**8 and 4.9 times it at 10**10, and the
# surrender benefit's 0.01 of its own at 10**8 and 1.22 times it at 10**10, one rounding of
# 2**-12 USD on a sum assured of 200,000 USD, on the four APL points alone.
MANY = 1e10

# The cohort the APL point at 10 is run on below, wholly on the APL and beside one paying
# policy.  Measured at M7's rework: wholly on the APL, its roll-forward's and its yen
# ledger's worst residuals pass their unscaled tolerances 115,633 and 63 times, where at
# MANY the point at 241 passes the roll-forward's 1,967 times and reaches 0.49 of the yen
# ledger's.  Its surrender ledger's residual is 0 but in its first month, the one month
# its surrender value exceeds the advance, and there one rounding: 1.7 times its unscaled
# tolerance with the committed advance, and from 0.46 to 9.0 times with the advance or
# the fund a last bit or a few off.  Beside one paying policy, the surrender ledger's
# worst passes the tolerance 110 times, in 600 of the 770 months, for each such change.
MANY_APL = 1e12


def _many_edges(table):
    """The four rows of the ten-billion test that show a scaling no committed point shows,
    made from ``table``, the committed one: the APL point at 241 wholly on the APL at
    :data:`MANY`, at 10 wholly on it at :data:`MANY_APL`, and at 10 at :data:`MANY_APL`
    beside one paying policy, under a label past the table's; and the converting target
    point issued 120 months on at :data:`MANY` policies, under the next.  Returns
    ``(rows, (late, early, mixed, future))``, the rows and their labels; the compiled
    comparison reads them too."""
    late, early = _label(table, "derived", 6, 241), _label(table, "derived", 6, 10)
    future, mixed = table.index.max() + 1, table.index.max() + 2
    rows = pd.concat([
        table.loc[[late]].assign(policy_count=0.0, pols_if_apl_init=MANY),
        table.loc[[early]].assign(policy_count=0.0, pols_if_apl_init=MANY_APL),
        table.loc[[early]].set_axis([mixed]).assign(
            policy_count=1.0, pols_if_apl_init=MANY_APL),
        table.loc[[_label(table, "twin", 3, 0)]].set_axis([future]).assign(
            duration_mth=-120, policy_count=MANY)]).rename_axis("point_id")
    return rows, (late, early, mixed, future)


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_billion_policies(tmp_path, grid):
    """The count checks scale their tolerances with the count on the books, and close at
    10**10.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd`` holds its to
    ``roll_fwd_tol``, 1e-9, times ``max(policy_count() + pols_if_apl_init(), 1)``, both
    strands carried in, and ``check_cv_ledger``, ``check_net_cf`` and ``check_fx_ledger``
    theirs to ``FXWholeLife_JP_S``'s, ``roll_fwd_tol`` times the sum assured, in yen for the
    last, times the same, where ``FXWholeLife_JP_S``'s tolerances are a policy's, which at
    :data:`MANY` policies its residuals pass (H9): at the counts the other tests use, one
    policy or less, the two are one.  So every committed point is projected from a copy
    where both strands count :data:`MANY` times what they count: every check closes on
    each, and on some point the largest residual of each of the four exceeds its unscaled
    tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at
    M10).  The fund's check holds a per-policy amount, and keeps ``FXWholeLife_JP_S``'s
    tolerance.  The default run takes :data:`MANY_POINTS`, and the full grid the other
    committed points, each set showing every scaling at work.  And the default run takes
    four rows more, each a scaling no committed point shows.  The APL point at 241, its
    paying count set to 0 and its cohort to :data:`MANY`, and at 10, its cohort set to
    :data:`MANY_APL`, each wholly on the APL: there the count on the books is the cohort's
    alone, and a tolerance scaled by the paying count would refuse what the roll-forward
    closes at both and the yen ledger at 10, each worst residual past its unscaled
    tolerance.  The cash flow statement's residual is 0 on every row wholly on the APL,
    which has no premium to rebuild, so that no such row shows its scaling.  The surrender
    ledger's is 0 there in every month the advance is at least the surrender value, at 10
    every month but the first, where one rounding falls either side of the tolerance as
    the last bit of the advance does; so the APL point at 10 with one paying policy beside
    the same cohort, where a tolerance scaled by the paying count is the unscaled one,
    shows the surrender ledger's scaling, and the yen ledger's with it, past it in most
    months of the frame.  And the converting target point issued 120 months on, the
    shipped horizon, at :data:`MANY` policies: the yen ledger's tolerance is taken at the
    rate of the point's first month on the books, which a rate of 0 before its issue would
    leave at ``roll_fwd_tol`` times the count, and its worst residual is past that.
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, _scaled(table, MANY)), name=_name("many"))
    unscaled = {
        "check_pols_roll_fwd_resid": lambda p: p.roll_fwd_tol,
        "check_cv_ledger_resid": lambda p: p.roll_fwd_tol * max(1.0, p.sum_assured()),
        "check_net_cf_resid": lambda p: p.roll_fwd_tol * max(1.0, p.sum_assured()),
        "check_fx_ledger_resid": lambda p: p.roll_fwd_tol * max(
            1.0, p.sum_assured() * p.fx_rate(p.t_entry()))}
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id, MANY_POINTS):
                continue
            p = projection(model, key)
            for check in CHECKS:
                assert p.cells[check]() is True, (point_id, check)
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol(p):
                    past.add(check)
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past == set(unscaled), past
    if grid != "core":
        return
    rows, (late, early, mixed, future) = _many_edges(table)
    edges = mx.read_model(_sec_inputs(tmp_path / "edges", rows), name=_name("many_edges"))
    found = {}
    try:
        for label in rows.index:
            p = _point(edges, label)
            for check in CHECKS:
                assert p.cells[check]() is True, (label, check)
            worst = {check: max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                     for check in unscaled}
            found[label] = {
                "counts": (p.policy_count(), p.pols_if_apl_init(), p.t_entry()),
                "past": {check for check, tol in unscaled.items() if worst[check] > tol(p)},
                "worst": worst, "per_count": p.roll_fwd_tol * p.policy_count()}
            _release(edges, _key(edges, label))
    finally:
        _release_all(edges)
        edges.close()
    assert found[late]["counts"] == (0.0, MANY, 0), found[late]
    assert found[early]["counts"] == (0.0, MANY_APL, 0), found[early]
    assert found[mixed]["counts"] == (1.0, MANY_APL, 0), found[mixed]
    assert "check_pols_roll_fwd_resid" in found[late]["past"], found[late]
    assert {"check_pols_roll_fwd_resid",
            "check_fx_ledger_resid"} <= found[early]["past"], found[early]
    assert {"check_pols_roll_fwd_resid", "check_cv_ledger_resid",
            "check_fx_ledger_resid"} <= found[mixed]["past"], found[mixed]
    for label in (late, early):
        assert found[label]["worst"]["check_net_cf_resid"] == 0.0, found[label]
    assert found[future]["counts"] == (MANY, 0.0, 120), found[future]
    assert found[future]["worst"]["check_fx_ledger_resid"] > found[future]["per_count"], (
        found[future])


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration, an amount, a
# rate or a state that is not a number.  The point_ids are the committed table's: 1 to 8
# the twins of S's points; 9 and 10, the anchor cell at 125 and at 740, its fund past the
# sum assured; 11 and 12, the 低解約返戻金 point at 228, on the ramp, and at 657; 13 and
# 14, the 終身払 point at 120 and 240, its uplift carried; 15 to 17, the APL point at 5,
# its cohort opened, at 10, its advance past the surrender value, and at 241, past
# 払込満了; 18 to 20, the path point at 125, 300 and 876, each on its path re-based; 21 and
# 22, the converting target point at 24 and at 51, the month before its hit; 23, the
# surrendering target point at 32; 24 to 27, the SINGLE point without a target at 84, 180,
# 361 and 396, its last year; and 28, the path point issued 13 months on.  A {file} in a
# message is the table's filename: every case is read by one model, from a file of its own
# (the malformed fixture).
EVERY_POINT = list(range(1, 29))
FLAGS = ("low_cv", "idb_ratchet", "target_on", "dyn_lapse", "apl_on", "yen_in", "yen_out",
         "fx_path")


def _drop(column):
    return lambda table: table.drop(columns=column)


def _not_at(what, points):
    return f"{{file}}: {what}; it is not at point_id {points}"


NOT_IN_FORCE = "must be 0 on a policy not yet in force, duration_mth 0 or less"
WHOLE = "must be a whole number, 0 or more and below 2**53"
NO_UPLIFT = ("idb_pp_init must be 0 on the SINGLE shape and on a point without the "
             "ratchet, neither of which reads it")

MALFORMED = [
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "fx_path_id", "shape", "sex",
                     "issue_age", "currency", "sum_assured", "premium_mth",
                     "single_premium", "prem_months", "credit_rate", "guar_floor",
                     "rate_period_y", "mva_delta", "low_cv", "idb_ratchet", "idb_basis",
                     "target_on", "target_g", "target_action", "dyn_lapse", "apl_on",
                     "yen_in", "yen_out", "fx_ttm", "fx_spread", "fx_path", "mort_adj")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[14]].assign(policy_id="FXWL-JP-9099")]),
     "{file}: point_id [14] appears more than once"),
    ("a negative count", _set("policy_count", [11], -0.1),
     _not_at("policy_count must be a number, zero or more", [11])),
    ("a blank count", _set("policy_count", [12], float("nan")),
     _not_at("policy_count must be a number, zero or more", [12])),
    ("a text count", _set("policy_count", [13], "abc"),
     _not_at("policy_count must be a number, zero or more", [13])),
    ("an infinite count", _set("policy_count", [14], float("inf")),
     _not_at("policy_count must be a number, zero or more", [14])),
    ("a fractional duration", _set("duration_mth", [9], 125.5),
     _not_at("duration_mth must be a whole number of months", [9])),
    ("a blank duration", _set("duration_mth", [28], float("nan")),
     _not_at("duration_mth must be a whole number of months", [28])),
    ("a duration past int64", _set("duration_mth", [14], 1e19),
     _not_at("duration_mth must be below 2**53 months", [14])),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     _not_at("duration_mth must be below 2**53 months", [11, 13])),
    ("issued beyond the horizon", _set("duration_mth", [28], -121),
     _not_at("duration_mth must be -120 or more, a policy issued at most 120 months after "
             "the valuation date", [28])),
    # FXWholeLife_JP_S reads each flag with bool(), which reads a blank, NaN, as True; and
    # a text cell makes the column text, in which "False" is True too, on every point.
    *[(f"a blank {flag}", _set(flag, [point], float("nan")),
       _not_at(f"{flag} must be True or False, 1 or 0", [point]))
      for flag, point in zip(FLAGS, (2, 9, 21, 23, 16, 24, 25, 19))],
    ("a flag of 2", _set("dyn_lapse", [4], 2),
     _not_at("dyn_lapse must be True or False, 1 or 0", EVERY_POINT)),
    ("a flag written yes", _set("apl_on", [6], "yes"),
     _not_at("apl_on must be True or False, 1 or 0", EVERY_POINT)),
    ("an unknown shape", _set("shape", [5], "FLEX"),
     _not_at("shape must be LEVEL or SINGLE", [5])),
    ("an unknown sex", _set("sex", [2], "X"), _not_at("sex must be M or F", [2])),
    ("a blank sex", _set("sex", [9], float("nan")), _not_at("sex must be M or F", [9])),
    ("a point in Australian dollars", _set("currency", [7], "AUD"),
     _not_at("currency must be USD, the only currency the model projects", [7])),
    ("an unknown uplift basis", _set("idb_basis", [1], "reserve"),
     _not_at("idb_basis must be fund or prospective", [1])),
    ("an unknown target action", _set("target_action", [3], "hold"),
     _not_at("target_action must be convert, surrender or none", [3])),
    ("a blank issue age", _set("issue_age", [1], float("nan")),
     _not_at(f"issue_age {WHOLE}", [1])),
    ("a fractional issue age", _set("issue_age", [7], 35.5),
     _not_at(f"issue_age {WHOLE}", [7])),
    ("an issue age of 2**53", _set("issue_age", [8], 2.0 ** 53),
     _not_at(f"issue_age {WHOLE}", [8])),
    ("a negative premium term", _set("prem_months", [2], -1),
     _not_at(f"prem_months {WHOLE}", [2])),
    ("a text premium term", _set("prem_months", [6], "240m"),
     _not_at(f"prem_months {WHOLE}", [6])),
    ("a premium term of 2**53", _set("prem_months", [2], 2.0 ** 53),
     _not_at(f"prem_months {WHOLE}", [2])),
    ("a fractional rate period", _set("rate_period_y", [3], 15.5),
     _not_at(f"rate_period_y {WHOLE}", [3])),
    ("an infinite rate period", _set("rate_period_y", [26], float("inf")),
     _not_at(f"rate_period_y {WHOLE}", [26])),
    ("a rate period of 2**53", _set("rate_period_y", [3], 2.0 ** 53),
     _not_at(f"rate_period_y {WHOLE}", [3])),
    ("a sum assured of 0", _set("sum_assured", [1], 0.0),
     _not_at("sum_assured must be a number above 0", [1])),
    ("a text sum assured", _set("sum_assured", [9], "100k"),
     _not_at("sum_assured must be a number above 0", [9])),
    ("a blank premium on the LEVEL shape", _set("premium_mth", [2], float("nan")),
     _not_at("premium_mth must be a number above 0 on the LEVEL shape", [2])),
    ("an infinite premium", _set("premium_mth", [6], float("inf")),
     _not_at("premium_mth must be a number above 0 on the LEVEL shape", [6])),
    ("a single premium on the LEVEL shape", _set("single_premium", [5], 1000.0),
     _not_at("single_premium must be 0 on the LEVEL shape", [5])),
    ("no single premium on the SINGLE shape", _set("single_premium", [8], 0.0),
     _not_at("single_premium must be a number above 0 on the SINGLE shape", [8])),
    ("a monthly premium on the SINGLE shape", _set("premium_mth", [3], 100.0),
     _not_at("premium_mth must be 0 on the SINGLE shape", [3])),
    ("two premiums on the SINGLE shape", _set("prem_months", [4], 2),
     _not_at("prem_months must be 1 on the SINGLE shape, its one premium", [4])),
    ("the target rider on the LEVEL shape", _set("target_on", [1], True),
     _not_at("target_on must be False on the LEVEL shape: the target-value rider is a "
             "SINGLE-shape option", [1])),
    ("the dynamic surrender on the LEVEL shape", _set("dyn_lapse", [5], True),
     _not_at("dyn_lapse must be False on the LEVEL shape: the dynamic surrender is "
             "specified on the SINGLE shape only", [5])),
    ("the APL on the SINGLE shape", _set("apl_on", [8], True),
     _not_at("apl_on must be False on the SINGLE shape, which has no premium to advance",
             [8])),
    ("the 低解約返戻金特則 on a 終身払 point", _set("low_cv", [5], True),
     _not_at("low_cv must be False on a 終身払 point, prem_months 0, which has no 払込満了 "
             "to release the suppression at", [5])),
    ("no action where the target rider is set", _set("target_action", [21], "none"),
     _not_at("target_action must be convert or surrender where target_on is set", [21])),
    ("a negative declared rate", _set("credit_rate", [1], -0.01),
     _not_at("credit_rate must be a finite number, 0 or more", [1])),
    ("an infinite declared rate", _set("credit_rate", [7], float("inf")),
     _not_at("credit_rate must be a finite number, 0 or more", [7])),
    ("a blank guaranteed floor", _set("guar_floor", [3], float("nan")),
     _not_at("guar_floor must be a finite number, 0 or more", [3])),
    ("a declared rate below the floor", _set("credit_rate", [5], 0.029),
     _not_at("credit_rate must be guar_floor or more: the declared rate never breaches the "
             "guaranteed floor", [5])),
    ("a blank rate move", _set("mva_delta", [4], float("nan")),
     _not_at("mva_delta must be a finite number", [4])),
    ("an infinite rate move", _set("mva_delta", [8], -float("inf")),
     _not_at("mva_delta must be a finite number", [8])),
    ("a rate period on the LEVEL shape", _set("rate_period_y", [1], 15),
     _not_at("rate_period_y must be 0 on the LEVEL shape, which has no 積立利率適用期間", [1])),
    ("no rate period on the SINGLE shape", _set("rate_period_y", [8], 0),
     _not_at("rate_period_y must be 1 or more on the SINGLE shape", [8])),
    ("a target of 0 where the rider is set", _set("target_g", [3], 0.0),
     _not_at("target_g must be a number above 0 where target_on is set", [3])),
    ("a blank target where the rider is set", _set("target_g", [22], float("nan")),
     _not_at("target_g must be a number above 0 where target_on is set", [22])),
    ("a blank rate of exchange", _set("fx_ttm", [6], float("nan")),
     _not_at("fx_ttm must be a number above 0", [6])),
    ("a rate of exchange of 0", _set("fx_ttm", [1], 0.0),
     _not_at("fx_ttm must be a number above 0", [1])),
    ("a negative spread", _set("fx_spread", [2], -0.5),
     _not_at("fx_spread must be a finite number, 0 or more", [2])),
    ("a blank mortality factor", _set("mort_adj", [1], float("nan")),
     _not_at("mort_adj must be a finite number, 0 or more", [1])),
    ("a negative mortality factor", _set("mort_adj", [8], -0.5),
     _not_at("mort_adj must be a finite number, 0 or more", [8])),
    ("an unknown path", _set("fx_path_id", [18], "weakening"),
     _not_at(f"fx_path_id must name a path of {PATHS} on a point with fx_path", [18])),
    ("no path on a point on the path", _set("fx_path_id", [7], float("nan")),
     _not_at(f"fx_path_id must name a path of {PATHS} on a point with fx_path", [7])),
    *[(f"a negative {column}", _set(column, [point], -1.0),
       _not_at(f"{column} must be a finite number, 0 or more", [point]))
      for column, point in zip(STATE, (15, 16, 9, 18, 13, 21))],
    ("a blank fund", _set("av_pp_init", [19], float("nan")),
     _not_at("av_pp_init must be a finite number, 0 or more", [19])),
    ("an infinite benchmark", _set("av0_pp_init", [24], float("inf")),
     _not_at("av0_pp_init must be a finite number, 0 or more", [24])),
    *[(f"{column} on new business", _set(column, [point], 1.0),
       _not_at(f"{column} {NOT_IN_FORCE}", [point]))
      for column, point in zip(STATE, (6, 28, 1, 3, 5, 8))],
    ("an APL cohort on a point without the APL", _set("pols_if_apl_init", [9], 0.01),
     _not_at("pols_if_apl_init and loan_pp_init must be 0 on a point without the APL", [9])),
    ("an advance on a point without the APL", _set("loan_pp_init", [19], 100.0),
     _not_at("pols_if_apl_init and loan_pp_init must be 0 on a point without the APL",
             [19])),
    ("an advance without a cohort", _set("pols_if_apl_init", [16], 0.0),
     _not_at("loan_pp_init must be 0 where pols_if_apl_init is 0, an average over no "
             "policy", [16])),
    ("an uplift on the SINGLE shape", _set("idb_pp_init", [24], 10.0),
     _not_at(NO_UPLIFT, [24])),
    ("an uplift without the ratchet", _set("idb_pp_init", [18], 10.0),
     _not_at(NO_UPLIFT, [18])),
    ("a yen premium on the LEVEL shape", _set("premium_jpy0_init", [9], 1.0),
     _not_at("premium_jpy0_init must be 0 on the LEVEL shape", [9])),
    ("no yen premium on a SINGLE point in force", _set("premium_jpy0_init", [25], 0.0),
     _not_at("premium_jpy0_init must be above 0 on a SINGLE point in force", [25])),
]


@pytest.fixture(scope="module")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` at its own file, which clears the table, and
    reads it afresh.  Returns ``(model, {case: filename})``.
    """
    root = tmp_path_factory.mktemp("malformed")
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:02d}_sec.csv"
        temp_inputs(root, model_path(SEC), model_points=edit(_committed()),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files
    _release_all(model)
    model.close()


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_in_force_row_is_refused_naming_its_point(malformed, case, edit,
                                                               message):
    """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5)."""
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table, message.format(file=files[case]))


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
    cannot support it, and the message says so.  A negative horizon is itself refused.
    Setting the Reference clears the table, so each value is read afresh.  A horizon that
    is not a finite number is refused by name, which every point reads alike: at NaN or
    infinity no point would be refused, and at minus infinity the message's ``int()``
    would raise ``OverflowError`` in its place (JPLIB-SEC-PLAN.md §4, *Decided at the
    reviews of M10, M4 and Term's pool*).  And one that is not a whole number of months is
    refused by name, printed as a float, as CI_UK_SEC refuses it, before its sign is read:
    12.5, which the compiled model holds as 12, and -0.5, which it holds as 0
    (:data:`UNHELD`).  The horizons are :data:`HORIZONS`, which the compiled refusal test
    reads too.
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


# Each value the read_last_mth test sets, as (value, what modelx does): None, the paths held
# to it, the shipped 1,489, written as an int and as a whole float, and 2,000, wider than
# any frame reads; or the refusal's kind, "negative", "not finite" and "not whole".  The
# compiled refusal test sends each refused value the compiled model holds as set
# (_held_compiled), and UNHELD holds each other.
READ_LASTS = [(1489, None), (1489.0, None), (2000, None), (-1, "negative"),
              (-1.0, "negative"),
              *[(value, "not finite") for value in (math.nan, math.inf, -math.inf)],
              *[(value, "not whole") for value in (1489.5, -0.5)]]


def test_read_last_mth_is_a_whole_number_of_months_refused_on_every_point(tmp_path):
    """``Data.read_last_mth``, the last month the paths are held to, is an int Reference,
    refused by name, on every point, where it is not a finite whole number, 0 or more
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

    ``Data.fx_path_array`` is as wide as it and one, so at NaN or an infinity no array has
    a width, and below 0 none either; and a fraction, which the compiled model's
    ``long long`` would cut where modelx reads it, 1,489.5 as 1,489 and -0.5 as 0
    (:data:`UNHELD`), is refused before its sign is read, printed as a float.
    ``Data.model_point_table`` asks ``Data.fx_path_last``, which checks it, so every point
    refuses it first, and so does the cell itself, asked on its own.  At a whole value the
    paths are held to it: as shipped 1,489, the last month a frame reads, and wider at
    2,000, where every path keeps its last level to the end.  The values are
    :data:`READ_LASTS`, which the compiled refusal test reads too.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("read_last"))
    try:
        data = model.Data
        assert data.read_last_mth == 1489 and data.fx_path_last() == 1489
        refusals = {
            "negative": "read_last_mth must be 0 months or more, not -1",
            "not finite": "read_last_mth must be a finite number of months, not {}",
            "not whole": "read_last_mth must be a whole number of months, not {}"}
        for value, kind in READ_LASTS:
            data.read_last_mth = value
            if kind is None:
                assert len(data.model_point_table()) == len(_committed()), value
                assert data.fx_path_last() == int(value), value
                paths = data.fx_path_array()
                assert paths.shape == (len(data.fx_path_first()), int(value) + 1), value
                assert (paths[:, -1] == 120.0).all(), value
                assert list(data.fx_path_beyond()) == [-1] * len(paths), value
            else:
                for cell in ("model_point_table", "fx_path_last", "fx_path_array"):
                    _refused(data.cells[cell], refusals[kind].format(float(value)))
    finally:
        _release_all(model)
        model.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    With ``check=False`` the finished process is returned instead, whatever its exit code,
    for a test that expects the runner to fail.
    """
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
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

    The SINGLE point without a target in its last year, F80 at 396, is moved on to
    ``duration_mth`` 408, the first month of age 114, past its terminal age, 113.  That is
    a rule of the product, not of the table: it needs the frame the point's own columns
    and the mortality table give, read where the frame is defined, so the table reads, and
    the point is refused on its first projection, rather than projecting nothing.
    ``run_sec.py --block``, run beside the table, asks every point for its frame first: it
    fails naming the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 8, 396)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 408))
    message = (f"point_id {moved}: duration_mth 408 is at or past the end of cover, policy "
               f"month 408")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, moved).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert message in done.stderr.decode(errors="replace")


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an age and a period as
# FXWholeLife_JP_S does, so each reads.  The contract writes the LEVEL shape from an issue
# age of 6 to 80, and the SINGLE shape from 0 to 90 [S1] [S4], on a 積立利率適用期間 of 15
# years, the one period whose 市場価格調整 table is published [S3]; the compiled caches
# will be sized from them.  Each bound is refused just past it here, and accepted at it in
# the edges test; and each bound, moved past a committed twin, refuses it, which at the
# shipped bound projects its frame: the Reference is what refuses it.  Point 1 is the
# anchor cell, LEVEL M40; point 3, the converting target point, SINGLE M60 on the
# 15-year period.  Each bound is written as an int, and once as a float, which the
# compiled model will hold as an int, printed as it will.  The shape a point is not reads
# none of the other shape's bounds.
NOT_ISSUED = [
    ("a LEVEL issue age of 5", _set("issue_age", [1], 5), {}, 1,
     "point_id 1: the issue age, 5, is outside issue_age_min_level to issue_age_max_level, "
     "6 to 80, on the LEVEL shape", None),
    ("a LEVEL issue age of 81", _set("issue_age", [1], 81), {}, 1,
     "point_id 1: the issue age, 81, is outside issue_age_min_level to issue_age_max_level, "
     "6 to 80, on the LEVEL shape", None),
    ("a SINGLE issue age of 91", _set("issue_age", [3], 91), {}, 3,
     "point_id 3: the issue age, 91, is outside issue_age_min_single to "
     "issue_age_max_single, 0 to 90, on the SINGLE shape", None),
    ("a LEVEL issue age below a bound raised to 41", None, {"issue_age_min_level": 41}, 1,
     "point_id 1: the issue age, 40, is outside issue_age_min_level to issue_age_max_level, "
     "41 to 80, on the LEVEL shape", 840),
    ("a LEVEL issue age above a bound lowered to 39, written as a float", None,
     {"issue_age_max_level": 39.0}, 1,
     "point_id 1: the issue age, 40, is outside issue_age_min_level to issue_age_max_level, "
     "6 to 39, on the LEVEL shape", 840),
    ("a SINGLE issue age below a bound raised to 61, written as a float", None,
     {"issue_age_min_single": 61.0}, 3,
     "point_id 3: the issue age, 60, is outside issue_age_min_single to "
     "issue_age_max_single, 61 to 90, on the SINGLE shape", 600),
    ("a SINGLE issue age above a bound lowered to 59", None, {"issue_age_max_single": 59},
     3, "point_id 3: the issue age, 60, is outside issue_age_min_single to "
     "issue_age_max_single, 0 to 59, on the SINGLE shape", 600),
    ("a 積立利率適用期間 of 14 years", _set("rate_period_y", [3], 14), {}, 3,
     "point_id 3: the 積立利率適用期間, 14 years, is outside rate_period_y_min to "
     "rate_period_y_max, 15 to 15", None),
    ("a 積立利率適用期間 of 16 years", _set("rate_period_y", [3], 16), {}, 3,
     "point_id 3: the 積立利率適用期間, 16 years, is outside rate_period_y_min to "
     "rate_period_y_max, 15 to 15", None),
    ("a 積立利率適用期間 below a menu raised to 16 to 20", None,
     {"rate_period_y_min": 16, "rate_period_y_max": 20}, 3,
     "point_id 3: the 積立利率適用期間, 15 years, is outside rate_period_y_min to "
     "rate_period_y_max, 16 to 20", 600),
    ("a 積立利率適用期間 above a menu lowered to 1 to 14, written as floats", None,
     {"rate_period_y_min": 1.0, "rate_period_y_max": 14.0}, 3,
     "point_id 3: the 積立利率適用期間, 15 years, is outside rate_period_y_min to "
     "rate_period_y_max, 1 to 14", 600),
]

# The twin of each shape a NOT_ISSUED case does not edit, which projects under its
# References: the LEVEL anchor cell under the SINGLE shape's, the SINGLE target point
# under the LEVEL shape's.
OTHER_SHAPE = {1: (3, 600), 3: (1, 840)}


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's issue ages and its
    積立利率適用期間, naming it (§6.5).

    ``FXWholeLife_JP_S`` projects any age its mortality table holds and prices any period
    with the 15-year 市場価格調整 table.  The contract does not write them, and the
    compiled model's caches will be sized from the contract.  So the frame refuses such a
    point, naming it, as it refuses a point past its cover, and every report with it
    (:data:`NOT_ISSUED`): each value just past a bound, and each bound moved past a
    committed twin, which projects at the shipped bound, on a model read afresh, the
    refusal by its whole message, each bound printed as an int.  A bound off by one, or a
    refusal lost, lets a point through.  The table reads either way, and the twin of the
    other shape projects under the same References (:data:`OTHER_SHAPE`): neither shape
    reads the other's bounds.  Every Reference is set on a model just read, before its
    projection computes anything (K7).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, point).result_cf, message)
        other, months = OTHER_SHAPE[point]
        assert _point(model, other).proj_len() == months, case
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


def _ages_from(low):
    """An edit of the mortality table that keeps the ages from ``low`` on."""
    return lambda t: t[t["age"] >= low].reset_index(drop=True)


def _terminal(sex, age):
    """An edit of the mortality table that puts the terminal age of ``sex`` at ``age``,
    its rate there 1, the rates after it kept."""
    def edit(t):
        t = t.copy()
        t.loc[(t["sex"] == sex) & (t["age"] == age), "mort_rate"] = 1.0
        return t
    return edit


def _path_rows(path, *rows):
    """An edit of the paths that adds a row to ``path`` at each ``(month, level)``."""
    new = [{"fx_path_id": path, "month": month, "fx_ttm": level, "provenance": "a test row"}
           for month, level in rows]
    return lambda t: pd.concat([t, pd.DataFrame(new)], ignore_index=True)


# A cover the mortality table or the contract cannot give, refused by proj_len(), as (case,
# the mortality table's edit, or a dict of each table's, the model point table's edit, the
# References set, the point, its whole message, or None where the point projects, and its
# frame).  The shipped table gives rates from age 18 to the terminal age, the first rate of
# 1, 109 for M and 113 for F, which omega_age_max, 113, bounds: no frame runs past it.  Each
# rule is refused a year past its edge, and projects at it: a terminal age above
# omega_age_max, on the F55 終身払 point, and at it on the M40 anchor cell; a terminal age
# below the issue age, the F table reaching 1 at 60, on the F80 SINGLE point, and at the
# issue age, a frame of one year; an issue age below the table's first age, the M35 path
# point on a table cut to 36 and on one cut to 35; and a premium term past the end of cover,
# the anchor cell paying for 841 months, a month past its 840, and for all 840.  And a frame
# reading a path where it moves past the last month Data holds the paths to,
# Data.read_last_mth, at which fx_rate would read the level held in place of the path's: S
# point 7's twin, on S's own path, moving from 121 to 120 at month 228 and holding 120 at
# 240, its frame 900 months, refused with the paths held to 227, and projected with them
# held to 228, where the path holds its level to its end; and the same path given a level of
# 119 at month 900, the month after that frame, at which the compile tests' sweep reads
# every monthly cell: refused with the paths held to 899, and projected with them held to
# 900, the path moving again, to 118, at 901, which no frame reads.  As shipped the paths
# are held to 1,489, past every frame.
COVER_PAST = [
    ("a terminal age past omega_age_max", None, None, {"omega_age_max": 112}, 5,
     "point_id 5: the terminal age for sex F, 113, is above omega_age_max, 112", None),
    ("a terminal age at omega_age_max", None, None, {"omega_age_max": 109}, 1, None, 840),
    ("a terminal age below the issue age", _terminal("F", 60), None, {}, 8,
     "point_id 8: the terminal age for sex F, 60, is below the issue age, 80", None),
    ("a terminal age at the issue age", _terminal("F", 80), None, {}, 8, None, 12),
    ("a cover below the table's first age", _ages_from(36), None, {}, 7,
     "point_id 7: mort_table.csv gives rates from age 36, and the cover reads ages 35 to "
     "109", None),
    ("a cover from the table's first age", _ages_from(35), None, {}, 7, None, 900),
    ("a premium term past the end of cover", None, _set("prem_months", [1], 841), {}, 1,
     "point_id 1: the premium term, 841 months, runs past the end of cover, policy month "
     "840", None),
    ("a premium term to the end of cover", None, _set("prem_months", [1], 840), {}, 1,
     None, 840),
    ("a path read past the month it is held to", None, None, {"Data.read_last_mth": 227},
     7, f"point_id 7: {PATHS}'s path {_FX_WHOLE_LIFE_PATH} moves at month 228, past "
        f"read_last_mth, 227, the last month the paths are held to, and the frame reads "
        f"it to month 900", None),
    ("a path held to its last move", None, None, {"Data.read_last_mth": 228}, 7, None,
     900),
    ("a path moving in the month after the frame",
     {PATHS: _path_rows(_FX_WHOLE_LIFE_PATH, (900, 119.0))}, None,
     {"Data.read_last_mth": 899}, 7,
     f"point_id 7: {PATHS}'s path {_FX_WHOLE_LIFE_PATH} moves at month 900, past "
     f"read_last_mth, 899, the last month the paths are held to, and the frame reads it to "
     f"month 900", None),
    ("a path held to the month after the frame",
     {PATHS: _path_rows(_FX_WHOLE_LIFE_PATH, (900, 119.0), (901, 118.0))}, None,
     {"Data.read_last_mth": 900}, 7, None, 900),
]


@pytest.mark.parametrize("case, mort, edit, refs, point, message, frame", COVER_PAST,
                         ids=[c[0] for c in COVER_PAST])
def test_a_cover_the_tables_cannot_give_is_refused_by_proj_len(tmp_path, case, mort, edit,
                                                               refs, point, message,
                                                               frame):
    """``proj_len()`` refuses a point whose cover reads ``mort_table.csv`` where it cannot,
    or whose premiums run past it, naming the point and the ages or months (§6.5, T5).

    ``FXWholeLife_JP_S``'s frame ends at the first age its table gives a rate of 1, however
    late, and its lookup raises ``KeyError`` below the table's first age, naming no point,
    where the projection reaches the age; past the end of cover its 低解約返戻金 ramp,
    read by policy year from 払込満了, never releases.  Here the frame refuses each before
    any of it is read: a terminal age above ``omega_age_max``, below the issue age, an
    issue age below the table's first age, a premium term past the end of cover, and a
    path read where it moves past the last month ``Data`` holds the paths to, which no
    frame reads as shipped; and each projects at its edge (:data:`COVER_PAST`), by the
    whole message, on a model read for the case, each check closing.
    """
    tables = mort if isinstance(mort, dict) else ({MORT: mort} if mort else None)
    model = _read_edited(tmp_path, edit or (lambda t: t), tables)
    try:
        for ref, value in refs.items():
            _set_reference(model, ref, value)
        p = _point(model, point)
        if message is None:
            assert len(p.result_cf()) == frame, case
            assert all(p.cells[check]() is True for check in CHECKS), case
        else:
            _refused_exactly(p.result_cf, message)
    finally:
        _release_all(model)
        model.close()


def test_the_terminal_age_is_the_first_age_at_which_the_rate_is_1(tmp_path):
    """The end of cover is the first age at which the table's rate is 1, as
    ``FXWholeLife_JP_S`` reads it, on a table that reaches 1 at two ages (§6.5).

    ``Data`` asks only that each sex reach a rate of 1, and accepts a sex that reaches it at
    more than one age.  So on the shipped table with a second male row at 110, its rate 1,
    a year past the first, read by both models: each male point's terminal age is 109,
    and its frame ``FXWholeLife_JP_S``'s on the same table less the months it has run, the
    M40 anchor cell's 840 months issued now, its checks closing, and 715 at 125; the
    female points', the table untouched, end at 113.
    """
    edits = {MORT: _appended(sex="M", age=110, mort_rate=1.0, provenance="a test row")}
    sec = mx.read_model(temp_inputs(tmp_path / "sec", model_path(SEC), edits=edits),
                        name=_name("terminal"))
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("s_terminal"))
    try:
        male = sec.Data.mort_table().xs("M", level="sex")["mort_rate"]
        assert list(male[male >= 1.0].index) == [109, 110]
        anchor = _point(s, 1)
        assert (anchor.omega_age(), anchor.proj_len()) == (109, 840)
        p = _point(sec, _label(_committed(), "twin", 1, 0))
        assert (p.omega_age(), p.proj_len(), len(p.result_cf())) == (109, 840, 840)
        assert all(p.cells[check]() is True for check in CHECKS)
        later = _point(sec, _label(_committed(), "derived", 1, 125))
        assert (later.omega_age(), later.proj_len()) == (109, 840 - 125)
        assert {_point(sec, label).omega_age() for label in _committed().index
                if _point(sec, label).sex() == "F"} == {113}
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


def _base_refusal(point):
    """``proj_len()``'s whole message refusing a 市場価格調整 whose base is not above 0,
    its values read from the model the test edited."""
    def message(model):
        p = _point(model, point)
        base = 1.0 + (p.mva_delta(0) + p.charge_param("mva_spread")) / (
            1.0 + p.charge_param("mva_base_rate"))
        return (f"point_id {point}: the 市場価格調整's base, 1 + (mva_delta + mva_spread) / "
                f"(1 + mva_base_rate), must be above 0, not {base}")
    return message


def _without_first(path):
    """An edit of the paths that drops the first month of ``path``."""
    def edit(t):
        rows = t.index[t["fx_path_id"] == path]
        return t.drop(index=rows[:1]).reset_index(drop=True)
    return edit


# What the model cannot price, refused by proj_len(), as (case, the model point table's
# edit, the paths' edit, the point, its whole message, read from the model the edit makes,
# or None, and the frame it projects).  On a SINGLE point with a 市場価格調整, the
# 積立利率適用期間 longer than a year, the factor is a power of 1 + (mva_delta +
# mva_spread) / (1 + mva_base_rate), which FXWholeLife_JP_S takes to a fractional power:
# a fall in rates past the base turns it complex.  A move of -1.1 on the converting target
# point is refused, by the base it gives; -0.5 projects, each check closing.  Nearer the
# edge the factor grows without a bound the contract sets, and the checks, whose
# tolerances are the sum assured's, give way to rounding: measured at M7, at -0.9 the
# surrender value is 2.2 * 10**14 dollars a policy and the yen ledger's residual a whole
# yen, past its tolerance, and at -1.0 7.4 * 10**20.  A point on the FX path reads the
# level in force at each month from its first month on the books: a path that opens later
# leaves the months before it without one.  The path point issued 13 months on reads its
# path from month 13, and the one restated at 125 from 0: each, its path opening a step
# later, is refused, naming the path and both months; as shipped each projects, as C2's
# test, which computes every committed point, shows.
UNPRICED = [
    ("a rate move past the 市場価格調整's base", _set("mva_delta", [3], -1.1), None, 3,
     _base_refusal(3), None),
    ("a rate move inside the base", _set("mva_delta", [3], -0.5), None, 3, None, 600),
    ("a path opening after the point's issue month", None,
     _without_first(f"{_FX_WHOLE_LIFE_PATH}-F13"), 28,
     lambda model: (f"point_id 28: {PATHS}'s path {_FX_WHOLE_LIFE_PATH}-F13 starts at month "
                    f"25, after the point's first month on the books, 13"), None),
    ("a path opening after the valuation date", None,
     _without_first(f"{_FX_WHOLE_LIFE_PATH}-M125"), 18,
     lambda model: (f"point_id 18: {PATHS}'s path {_FX_WHOLE_LIFE_PATH}-M125 starts at "
                    f"month 7, after the point's first month on the books, 0"), None),
]


@pytest.mark.parametrize("case, edit, paths, point, message, frame", UNPRICED,
                         ids=[c[0] for c in UNPRICED])
def test_a_point_the_model_cannot_price_is_refused_by_proj_len(tmp_path, case, edit, paths,
                                                               point, message, frame):
    """``proj_len()`` refuses a point whose 市場価格調整 has no real value, or whose path
    holds no rate of exchange for its first month, naming it (§6.5, T5).

    ``FXWholeLife_JP_S`` takes the 市場価格調整's base to a fractional power, complex below
    0, and reads its path at policy year 1; restated on the valuation clock a path that
    opens after the point's first month would leave :func:`fx_rate` nothing to read.  Here
    the frame refuses each by its whole message, and the 市場価格調整 projects inside its
    edge, each check closing (:data:`UNPRICED`).  The table reads either way.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), {PATHS: paths} if paths else None)
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        p = _point(model, point)
        if message is None:
            assert len(p.result_cf()) == frame, case
            assert all(p.cells[check]() is True for check in CHECKS), case
        else:
            _refused_exactly(p.result_cf, message(model))
    finally:
        _release_all(model)
        model.close()


def _apl_most(model, point):
    """The most the APL cohort's average advance can be at the point's valuation date:
    every premium due from policy month 2, the first a cohort can owe (``proj_len()``), to
    the month before, advanced and compounded at ``apl_int_rate_max``, written as the
    contract states it, not as the model computes."""
    p = _point(model, point)
    r = (1.0 + model.Projection.apl_int_rate_max) ** (1.0 / 12.0)
    most = 0.0
    for s in range(2, p.duration_mth_init()):
        most = (most + (p.premium_mth_pp() if s < p.prem_months_eff() else 0.0)) * r
    return most


def _advance_refusal(point):
    """``proj_len()``'s whole message refusing an advance past :func:`_apl_most`."""
    def message(model):
        p = _point(model, point)
        d, cap = p.duration_mth_init(), float(model.Projection.apl_int_rate_max)
        return (f"point_id {point}: the 自動振替貸付 advance per policy, {p.loan_pp_init()}, "
                f"is above the premiums due from policy month 2 to {d - 1}, each advanced "
                f"and compounded at apl_int_rate_max, {cap}, which come to "
                f"{_apl_most(model, point)}")
    return message


def _benchmark_refusal(point):
    """``proj_len()``'s whole message refusing a SINGLE benchmark other than the single
    premium net of the 契約初期費用 rolled up at the guaranteed floor."""
    def message(model):
        p = _point(model, point)
        d = p.duration_mth_init()
        due = p.single_premium() - p.charge_param("prem_charge_early") * p.single_premium()
        for _ in range(d):
            due = due * (1.0 + p.guar_floor_mth())
        return (f"point_id {point}: the 予定利率 benchmark, {p.av0_pp_init()}, is not the "
                f"single premium net of the 契約初期費用 rolled up at guar_floor over {d} "
                f"months, {due}, to a cent")
    return message


def _target_refusal(point):
    """``proj_len()``'s whole message refusing a target met at the valuation date."""
    def message(model):
        return (f"point_id {point}: the yen surrender value meets the 目標額, "
                f"{_point(model, point).target_amount_jpy()}, at the valuation date, past "
                f"the dead zone, where FXWholeLife_JP_S converts the policy in the month "
                f"before")
    return message


_MOST = {}


def _advanced(point, past):
    """An edit that puts the APL point's average advance ``past`` the most it can be,
    :func:`_apl_most`, read once from the committed model."""
    def edit(table):
        if point not in _MOST:
            model = mx.read_model(model_path(SEC), name=_name("most"))
            try:
                _MOST[point] = _apl_most(model, point)
            finally:
                _release_all(model)
                model.close()
        return _set("loan_pp_init", [point], _MOST[point] + past)(table)
    return edit


def _moved(column, point, by):
    """An edit that moves ``column`` at ``point`` by ``by``, its committed value plus it."""
    return lambda table: _set(column, [point], float(table.at[point, column]) + by)(table)


def _scaled_fund(point, factor):
    """An edit that scales the fund the point opens with by ``factor``."""
    return lambda table: _set("av_pp_init", [point],
                              float(table.at[point, "av_pp_init"]) * factor)(table)


# A history the contract does not give a point in force, refused by proj_len(), as (case,
# the table's edit, the References set, the point, its whole message, read from the model
# the edit makes, or None where it projects).  Point 16 is the APL point at 10, its cohort
# opened at 3 with an average advance of $2,256.35, below the $4,611.68 the premiums from
# month 2 to 9 come to at the 年8% ceiling: an advance is held to at most that, refused two
# cents past it and read 0.9 of a cent past.  Point 17 is the same point at 241, past
# 払込満了 at 240, its advance $173,307.38 below the $317,515.88 the premiums from month 2
# to 239 come to at the ceiling, compounded on through month 240, which has none to
# advance: held the same way, so that a bound counting a premium past 払込満了, or
# compounding at the shipped APL rate there, fails.  Point 24 is the SINGLE point without a
# target at 84, whose benchmark is its single premium net of the 4.5% 契約初期費用 rolled
# up at its 0.01% floor: held to it within a cent either way.  Point 22 is the converting
# target point at 51, the month before its hit: its fund opening 10% higher meets the
# target at the valuation date, a conversion S would have made the month before, refused;
# inside a dead zone moved to 60 months it is not yet tested, and projects, converting at
# t = 9, when the dead zone ends.  Where a history projects, the state it carries is the one
# projected, none of it rebuilt from today's tables or References.
HISTORY = [
    ("an advance two cents past the premiums compounded at the ceiling",
     _advanced(16, 0.02), {}, 16, _advance_refusal(16)),
    ("an advance 0.9 of a cent past the premiums compounded at the ceiling",
     _advanced(16, 0.009), {}, 16, None),
    ("past 払込満了, an advance two cents past the premiums compounded at the ceiling",
     _advanced(17, 0.02), {}, 17, _advance_refusal(17)),
    ("past 払込満了, an advance 0.9 of a cent past the premiums compounded at the ceiling",
     _advanced(17, 0.009), {}, 17, None),
    ("a benchmark 1.1 cents above the premium rolled up", _moved("av0_pp_init", 24, 0.011),
     {}, 24, _benchmark_refusal(24)),
    ("a benchmark 1.1 cents below the premium rolled up", _moved("av0_pp_init", 24, -0.011),
     {}, 24, _benchmark_refusal(24)),
    ("a benchmark 0.9 of a cent above the premium rolled up",
     _moved("av0_pp_init", 24, 0.009), {}, 24, None),
    ("a target met at the valuation date", _scaled_fund(22, 1.1), {}, 22,
     _target_refusal(22)),
    ("a target met inside a dead zone of 60 months", _scaled_fund(22, 1.1),
     {"target_dead_zone_mths": 60.0}, 22, None),
]


@pytest.mark.parametrize("case, edit, refs, point, message", HISTORY,
                         ids=[c[0] for c in HISTORY])
def test_a_history_the_contract_does_not_give_is_refused_by_proj_len(tmp_path, case, edit,
                                                                     refs, point, message):
    """``proj_len()`` holds a point's history to the contract, and a history it accepts is
    the one projected (§6.5, after UKLIB-SEC-PLAN.md §6.4; K14).

    Three opening states are history the contract fixes.  The 自動振替貸付 cohort's average
    advance was made of premiums due from policy month 2, the first a cohort can owe
    (``proj_len()``), each compounded at the APL rates of its months, which no Reference
    gives: at most each at the 年8% ceiling, since entrants bring no advance and dilute the
    average, inside the premium term and past it.  No bound tied to the surrender value
    holds, ``FXWholeLife_JP_S`` letting the cohort borrow past it, so the bound is the
    premiums'.  The SINGLE shape's 予定利率 benchmark is its single premium net of the 契約初期費用
    rolled up at the guaranteed floor, all it can be.  And a target point in force past the
    dead zone has not met its target, which ``FXWholeLife_JP_S`` would have converted the
    month before.  Each is held to a cent (:data:`HISTORY`): refused past it, by the whole
    message, which names the point and every value it compares, and read inside it.  Where
    the history is accepted, the point projects, each check closing, and the state is the
    one its columns carry, by value: the cohort's balance at the valuation date,
    ``loan_pp_init`` times ``pols_if_apl_init``, and the benchmark, ``av0_pp_init``; the
    target point inside the dead zone converts in the month the dead zone ends.  Every
    Reference is set on a model just read, before its projection computes anything (K7).
    """
    model = _read_edited(tmp_path, edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, point)
        if message is None:
            row = model.Data.model_point_table().loc[point]
            assert len(p.result_cf()) == p.proj_len(), case
            assert all(p.cells[check]() is True for check in CHECKS), case
            assert p.loan_total(0) == row["loan_pp_init"] * row["pols_if_apl_init"], case
            assert p.av0_pp(0) == row["av0_pp_init"], case
            if refs:
                assert p.target_month() == 60 - p.duration_mth_init(), case
        else:
            _refused_exactly(p.result_cf, message(model))
    finally:
        _release_all(model)
        model.close()


# Each Reference with a range, at its edges, as (case, the Reference, its value, the
# points that read it, what the model does): "accepted", every such point projected and
# the twin of the S point that reads it S's in every cell under the same value;
# "refused", proj_len() refusing the Reference on every such point and on no other.
# target_dead_zone_mths is read by the target points, a whole number of months, 0 or more;
# dyn_lapse_floor by the dynamic surrender's clamp, from 0 to dyn_lapse_cap, which a cap
# below the floor refuses too; apl_nonpay_share, a share of the month's surrenders, and
# apl_int_rate, from 0 to the 約款's 年8%, apl_int_rate_max [S1], by the APL points; and
# comm_renewal_start, a whole number of months, by the LEVEL shape, comm_trail_years, a
# whole number of years, by the SINGLE.  Each is refused the float next outside each edge,
# and a whole number's half past it.  Each not a finite number is refused on every point
# first, a point that does not read it among them (NONFINITE_DOMAINS).
REFERENCES = [
    *[(f"target_dead_zone_mths at {case}", "target_dead_zone_mths", value, "target",
       outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("12.5", 12.5, "refused"))],
    *[(f"dyn_lapse_floor at {case}", "dyn_lapse_floor", value, "dyn", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("the cap, 2.5", 2.5, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above the cap", math.nextafter(2.5, 3.0), "refused"))],
    *[(f"dyn_lapse_cap at {case}", "dyn_lapse_cap", value, "dyn", outcome)
      for case, value, outcome in (
          ("the floor, 0.5", 0.5, "accepted"),
          ("the float below the floor", math.nextafter(0.5, 0.0), "refused"))],
    *[(f"apl_nonpay_share at {case}", "apl_nonpay_share", value, "apl", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above 1", math.nextafter(1.0, 2.0), "refused"))],
    *[(f"apl_int_rate at {case}", "apl_int_rate", value, "apl", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("the ceiling, 0.08", 0.08, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above the ceiling", math.nextafter(0.08, 1.0), "refused"))],
    *[(f"comm_renewal_start at {case}", "comm_renewal_start", value, "level", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("12.5", 12.5, "refused"))],
    *[(f"comm_trail_years at {case}", "comm_trail_years", value, "single", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("7.5", 7.5, "refused"))],
]

# The S point whose twin each Reference is compared on, which points read it, and the
# message each refusal gives, by Reference.
REFERENCE_TWIN = {"target": 3, "dyn": 4, "apl": 6, "level": 1, "single": 3}
REFERENCE_READERS = {
    "target": lambda p: p.target_on(),
    "dyn": lambda p: p.dyn_lapse(),
    "apl": lambda p: p.apl_on(),
    "level": lambda p: p.shape() == "LEVEL",
    "single": lambda p: p.shape() == "SINGLE",
}
REFERENCE_MESSAGES = {
    "target_dead_zone_mths": ("target_dead_zone_mths must be a whole number of months, 0 or "
                              "more, not {}"),
    "dyn_lapse_floor": "dyn_lapse_floor must be a number from 0 to dyn_lapse_cap, 2.5, not {}",
    "dyn_lapse_cap": "dyn_lapse_floor must be a number from 0 to dyn_lapse_cap, {}, not 0.5",
    "apl_nonpay_share": "apl_nonpay_share must be a number from 0 to 1, not {}",
    "apl_int_rate": "apl_int_rate must be a number from 0 to apl_int_rate_max, 0.08, not {}",
    "comm_renewal_start": ("comm_renewal_start must be a whole number of months, 0 or more, "
                           "not {}"),
    "comm_trail_years": "comm_trail_years must be a whole number of years, 0 or more, not {}",
}

# The cases inside a range that the default run takes beside the refusals, so that it keeps
# each kind of this test's cases (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*):
# the clamp's floor at its cap and its cap at its floor, the one edge where two References
# meet, which no other test reaches.  The other edges inside a range run with the full
# grid (J6), the APL rate at its ceiling held by default by the every-state test as well,
# and the dead zone at 0 by the order test.
DOMAIN_CORE = frozenset({"dyn_lapse_floor at the cap, 2.5", "dyn_lapse_cap at the floor, 0.5"})


@pytest.mark.parametrize(
    "case, ref, value, readers, outcome",
    [pytest.param(*c, id=c[0],
                  marks=FULL_ONLY if c[4] == "accepted" and c[0] not in DOMAIN_CORE else ())
     for c in REFERENCES])
def test_a_reference_off_its_domain_is_refused(case, ref, value, readers, outcome):
    """A Reference off its range is refused on the points that read it, and in it every
    such point projects (§6.5, T5).

    ``FXWholeLife_JP_S`` reads each as it is, a clamp whose floor passes its cap, a share
    past 1 and a loan rate past the 約款's ceiling among them, or raises naming nothing: a
    dead zone that is not an int, which its ``range()`` refuses.  This model keeps S's
    formulas, and its frame refuses each off its range on every point that reads it,
    naming the point and the Reference, by the whole message, the float next outside an
    edge and a whole number's half past it, and projects every other point
    (:data:`REFERENCES`).  Inside the range the frame refuses no point that reads it, and
    the twin of S's point is S's in every cell under the same value, held in S as S holds
    the Reference, the dead zone as an int: those cases run with the full grid, but the
    clamp's two where its floor and its cap meet (:data:`DOMAIN_CORE`), which the default
    run takes with the refusals.  A value that is not a finite number is refused on every
    point first, by name (:data:`NONFINITE_DOMAINS`).  The value is set in both models as
    each is read, before either computes anything (K7).
    """
    sec = mx.read_model(model_path(SEC), name=_name("refs"))
    s = mx.read_model(model_path(TWIN), name=_name("refs_s"))
    try:
        setattr(sec.Projection, ref, value)
        held = getattr(s.Projection, ref)        # S's dead zone is an int, its range()'s
        setattr(s.Projection, ref, int(value) if type(held) is int and value % 1 == 0
                else value)
        table = sec.Data.model_point_table()
        points = list(table.index)
        reads = [label for label in points
                 if REFERENCE_READERS[readers](_point(sec, label))]
        others = [label for label in points if label not in reads]
        assert reads and others
        if outcome == "refused":
            for label in reads:
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: "
                                 + REFERENCE_MESSAGES[ref].format(float(value)))
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, REFERENCE_TWIN[readers])
            twin = _point(sec, _label(table, "twin", REFERENCE_TWIN[readers], 0))
            _sweep_s(s_proj)
            assert _compare(s_proj, twin, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        for label in others:
            assert _point(sec, label).proj_len() > 0, label
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 128 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(128, 100, -1))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


# The bounds of the contract, which only refusals read, and the References any point reads,
# every point or some, that the frame refuses when not finite.
BOUNDS = ("issue_age_min_level", "issue_age_max_level", "issue_age_min_single",
          "issue_age_max_single", "omega_age_max", "rate_period_y_min", "rate_period_y_max")
FINITE = ("roll_fwd_tol", "target_dead_zone_mths", "dyn_lapse_beta", "dyn_lapse_floor",
          "dyn_lapse_cap", "apl_nonpay_share", "apl_int_rate", "apl_int_rate_max",
          "comm_init_rate", "comm_renewal_rate", "comm_renewal_start",
          "comm_init_single_rate", "comm_trail_rate", "comm_trail_years")

# Each Reference refused on every point, first in the frame, as (case, the Reference, the
# value, the message after the point): each bound not a whole number, at NaN, at which it
# bounds nothing, no comparison with NaN holding, at an infinity, at which it bounds
# nothing or its refusal's int() raises OverflowError in place of the message, and at a
# fraction, which would print as the whole number below it; and each Reference of FINITE
# not a finite number (JPLIB-SEC-PLAN.md §4): the tolerance, at infinity passing every
# check whatever it compares, and at NaN or minus infinity failing it; the dead zone, read
# as none at NaN; the clamp's beta, absorbed at an infinity, and its floor and cap, read
# as no bound at NaN; the APL's share, which every point reads, times a cohort of 0 where
# the APL is off; its rate and ceiling, the range of the first bounding nothing past the
# second's NaN; the four commission rates, each read by one shape alone, which an extract
# of the other shape would take at any value without a word (JPLIB-SEC-PLAN.md §4,
# *Decided at the review of M5*, item 1); and the two commission windows, read as never
# open at NaN.  Each is refused on every point, the points that do not read it among
# them.  Data's horizon not finite is Data's, in the horizon's own test.
NONFINITE_DOMAINS = [
    *[(f"{ref} at {case}", ref, value,
       f"{ref} must be a whole number of years, not {float(value)}")
      for ref in BOUNDS
      for case, value in (("NaN", math.nan), ("infinity", math.inf),
                          ("minus infinity", -math.inf), ("a fraction", 10.5))],
    *[(f"{ref} at {case}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in FINITE
      for case, value in (("NaN", math.nan), ("infinity", math.inf),
                          ("minus infinity", -math.inf))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (J6): the bounds at each of their four values in turn, and each of FINITE
# at a value at which it breaks: the tolerance at infinity, at which the W1 probe found
# it vacuous, every check True on every point; the clamp's beta at infinity, which the
# clamp absorbs; its floor and cap, the dead zone and the commission windows at NaN, read
# as no bound and no window; the share, the rate and the ceiling at an infinity each; and
# the commission rates, which the shape that does not read one takes at any value, at
# each value in turn.
NONFINITE_CORE = frozenset({
    "issue_age_min_level at NaN", "issue_age_max_level at infinity",
    "issue_age_min_single at minus infinity", "issue_age_max_single at a fraction",
    "omega_age_max at NaN", "rate_period_y_min at infinity",
    "rate_period_y_max at a fraction", "roll_fwd_tol at infinity",
    "target_dead_zone_mths at NaN", "dyn_lapse_beta at infinity", "dyn_lapse_floor at NaN",
    "dyn_lapse_cap at NaN", "apl_nonpay_share at minus infinity",
    "apl_int_rate at infinity", "apl_int_rate_max at infinity",
    "comm_init_rate at NaN", "comm_renewal_rate at infinity",
    "comm_renewal_start at NaN", "comm_init_single_rate at minus infinity",
    "comm_trail_rate at NaN", "comm_trail_years at NaN"})

# The extract's point the frame refuses otherwise in the test below: its first, the anchor
# cell, issued at 5, below issue_age_min_level, the first refusal after the Reference's.
NOT_ISSUED_AGE = 5


@pytest.mark.parametrize(
    "case, ref, value, message",
    [pytest.param(*c, id=c[0], marks=() if c[0] in NONFINITE_CORE else FULL_ONLY)
     for c in NONFINITE_DOMAINS])
def test_a_reference_not_finite_is_refused_on_every_point_first(tmp_path, case, ref, value,
                                                                message):
    """A Reference any point reads that is not a finite number, or a bound that is not a
    whole number, is refused by name on every point, before anything else the frame
    refuses (T5; JPLIB-SEC-PLAN.md §4).

    The seven bounds are read by ``proj_len()`` alone, which compares each and prints it as
    an int; ``roll_fwd_tol`` by the checks alone; each commission rate by one shape alone;
    and the rest by the points of the module each serves, and every point for the APL's
    share and rate (:data:`NONFINITE_DOMAINS`).  On a model read for the value, on the
    extract labelled otherwise than by position (:func:`_extract`), its first point issued
    at an age the contract does not write (:data:`NOT_ISSUED_AGE`), every point's reports
    are refused, naming the point by its label and the Reference, its value printed as
    ``float()`` prints it, by the whole message, the point not issued among them, so that
    no refusal of the frame comes before the Reference's; and under the tolerance each of
    the five checks of every point is refused with the same message, so that no check
    answers on a point whose reports are refused.  By default each Reference at one value
    (:data:`NONFINITE_CORE`), and every value with the full grid.
    """
    extract = _set("issue_age", [EXTRACT_LABELS[0]], NOT_ISSUED_AGE)(_extract())
    assert extract.at[EXTRACT_LABELS[0], "shape"] == "LEVEL"
    model = mx.read_model(_sec_inputs(tmp_path, extract), name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(extract.index):
            assert label != position + 1, label
            p = _point(model, label)
            _refused_exactly(p.result_cf, f"point_id {label}: {message}")
            for check in (CHECKS if ref == "roll_fwd_tol" else ()):
                _refused_exactly(p.cells[check], f"point_id {label}: {message}")
    finally:
        _release_all(model)
        model.close()


# apl_int_rate_max lowered below the shipped apl_int_rate, 2.75%, as (the bound, as the
# refusal prints it): written as a float, and as an int, which the compiled model will hold
# as a C double and the refusal prints as float() prints it.
APL_CEILINGS = [(0.02, "0.02"), (0, "0.0")]


@pytest.mark.parametrize("ceiling, printed", APL_CEILINGS,
                         ids=[f"apl_int_rate_max at {c!r}" for c, _ in APL_CEILINGS])
def test_apl_int_rate_max_bounds_the_apl_rate(ceiling, printed):
    """``apl_int_rate_max`` is the Reference that bounds ``apl_int_rate``: lowered below the
    shipped 2.75%, it refuses every APL point, naming the bound, by the whole message, the
    cohorts in force among them before their history is read, and every other point
    projects.  The bound is written as a float and as an int, each printed as ``float()``
    prints it (:data:`APL_CEILINGS`)."""
    model = mx.read_model(model_path(SEC), name=_name("ceiling"))
    try:
        model.Projection.apl_int_rate_max = ceiling
        table = model.Data.model_point_table()
        reads = [label for label in table.index
                 if REFERENCE_READERS["apl"](_point(model, label))]
        assert reads == [6, 15, 16, 17], reads
        for label in table.index:
            p = _point(model, label)
            if label in reads:
                _refused_exactly(p.result_cf,
                                 f"point_id {label}: apl_int_rate must be a number from 0 to "
                                 f"apl_int_rate_max, {printed}, not 0.0275")
            else:
                assert p.proj_len() > 0, label
    finally:
        _release_all(model)
        model.close()


# The References every point reads that no point refuses not finite, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): the
# three expenses and the expense inflation, each reaching the cash flow statement on every
# point that reads it.  The acquisition expense reaches new business alone, and, as
# FXWholeLife_JP_S forms it, times a count issued of 0 on a point in force, so that its
# residual is NaN, NaN itself or inf - inf; and the inflation reaches no month before the
# valuation date's first anniversary, NaN or an infinity to the power 0 being 1.  So each
# expense reaches every point, and the inflation every point but the SINGLE point at 396,
# whose 12 months end before the anniversary.  No cap, floor or switch reads any of them
# as another value (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's
# pool*).  The four commission rates, each read by one shape alone, are refused instead
# (NONFINITE_DOMAINS).  The default run asks each Reference at NaN on HELD_POINTS, and the
# full grid every value on every point (J6).
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, unchanged)
    for ref, unchanged in (
        ("expense_acq", ()), ("expense_maint", ()), ("expense_claim", ()),
        ("inflation_rate", (27,)))
    for name, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The committed points the default run asks HELD_NONFINITE on, the shortest frames of each
# kind: the SINGLE twin without a target, new business on that shape; the anchor cell at
# 740 and the 低解約返戻金 point at 657, LEVEL in force past their premiums; the path point
# at 876 in its terminal age; and the SINGLE point at 180, 361 and 396, in force past its
# trail commission, the last in its final year, which ends before the valuation date's
# first anniversary.
HELD_POINTS = (8, 10, 12, 20, 25, 26, 27)

# The two reports, which every number a point publishes is in.
REPORTS = ("result_cf", "result_pols")


@pytest.fixture(scope="module")
def keyed_reports(sec_model):
    """:data:`REPORTS` of each of :data:`KEYED_POINTS` on the committed model, ``{(point,
    report): frame}``, computed once for the tests that read the committed tables written
    in another form, and each point then released (:func:`_release`)."""
    frames = {}
    for point_id in KEYED_POINTS:
        p = _point(sec_model, point_id)
        frames.update({(point_id, report): p.cells[report]() for report in REPORTS})
        _release(sec_model, _key(sec_model, point_id))
    return frames


def _committed_report(sec_model, keyed_reports, point_id, report):
    """``report`` of committed point ``point_id``: :func:`keyed_reports`' frame, or the
    committed model's, which the caller releases (:func:`_release_held`)."""
    if (point_id, report) in keyed_reports:
        return keyed_reports[point_id, report]
    return _point(sec_model, point_id).cells[report]()


def _release_held(model, key):
    """:func:`_release`, where ``model`` holds the ItemSpace at ``key``."""
    if key in model.Projection.itemspaces:
        _release(model, key)


def _same_report(a, b):
    """Whether two reports hold the same numbers, NaN for NaN, under the same labels."""
    return (list(a.columns) == list(b.columns) and a.index.equals(b.index)
            and np.array_equal(a.to_numpy(dtype=float), b.to_numpy(dtype=float),
                               equal_nan=True))


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*case, id=case[0], marks=() if case[0].endswith(" NaN") else FULL_ONLY)
     for case in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        sec_model, case, ref, value, unchanged):
    """Each value of a Reference every point reads that no point refuses fails a check, or
    changes no number, on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the
    reviews of M10, M4 and Term's pool*).

    A Reference every point reads is held alike on every point: where any point refuses a
    value every point refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses
    must show where it reaches a number.  One model is read for each value of
    :data:`HELD_NONFINITE`, the Reference set before it computes anything; on each point
    asked ``check_net_cf`` is the bool False, or else every check is True and both reports
    are the shipped model's, NaN for NaN: on the points :data:`HELD_NONFINITE` names and
    no other.  So a value read silently as a number on a point, by a cap that absorbs an
    infinity or a switch that reads NaN as on, a check made vacuous, or a refusal of it on
    some points alone fails here.  The default run asks each Reference at NaN on
    :data:`HELD_POINTS`, and the full grid every value on every point.
    """
    model = mx.read_model(model_path(SEC), name=_name("held"))
    asked = [label for label in _committed().index if SEC_FULL or label in HELD_POINTS]
    left = []
    try:
        setattr(model.Projection, ref, value)
        for key, label in zip(point_keys(model), _committed().index):
            if label not in asked:
                continue
            p = projection(model, key)
            if p.check_net_cf() is False:
                _release(model, key)
                continue
            assert all(p.cells[check]() is True for check in CHECKS), (case, label)
            q = projection(sec_model, key)
            for report in REPORTS:
                assert _same_report(q.cells[report](), p.cells[report]()), (case, label,
                                                                            report)
            left.append(label)
            _release(model, key)
            _release(sec_model, key)
    finally:
        _release_all(model)
        model.close()
    assert left == [label for label in unchanged if label in asked], (case, left)


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A paying count of 0 is a point that projects its APL cohort alone, or nothing: the
    SINGLE point in its last year projects no flow, its per-policy fund and value carried,
    and the APL point at 241 its cohort, rolling forward without a premium.  That cohort's
    advance is put at one premium, $560, an interception at the last premium due, far
    below the value: past 払込満了 the APL intercepts nothing, though the net value covers
    what is due, nothing, as it does on no state S reaches, whose cohort owes more than its
    value from policy month 10 on.  A duration of
    ``125.0`` is a whole number of months, read back as the int the policy clock counts
    in; a policy issued 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits, on the path from its issue
    month.  A basis at 0, the least rate ``Data`` admits, declared and guaranteed, closes
    its checks.  And each issue age of the contract at its edge projects, on a mortality
    table carried below the shipped ages to the ages its cover reads (:func:`_extended`):
    6 and 80 on the LEVEL shape, the second on the APL point paying for 240 months of its
    360, and 0 and 90 on the SINGLE.
    """
    committed = _committed()
    gone = _label(committed, "derived", 8, 396)
    cohort = _label(committed, "derived", 6, 241)
    future = _label(committed, "future", 7, -13)
    mid = _label(committed, "derived", 1, 125)

    def edit(table):
        table = _set("policy_count", [gone, cohort], 0.0)(table)
        table = _set("loan_pp_init", [cohort], 560.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("issue_age", [1], 6)(table)
        table = _set("issue_age", [6], 80)(table)
        table = _set("issue_age", [3], 0)(table)
        table = _set("issue_age", [8], 90)(table)
        return _then(_set("credit_rate", [2], 0.0), _set("guar_floor", [2], 0.0))(table)

    model = _read_edited(tmp_path, edit, {MORT: _extended})
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, gone).result_cf()
        assert len(df) == 12
        assert (df.drop(columns=["av_pp", "cv_pp"]) == 0.0).all().all()
        assert (df[["av_pp", "cv_pp"]] > 0.0).all().all()
        c = _point(model, cohort)
        assert c.check_pols_roll_fwd() and c.pols_if_apl(0) > 0.0
        assert all(c.pols_payer(t) == 0.0 and c.premiums(t) == 0.0
                   for t in range(c.proj_len()))
        assert c.loan_pp(0) == 560.0 and c.cv_pp(0) > 560.0
        assert not any(c.apl_intercept(t) for t in range(c.proj_len()))
        p = _point(model, mid)
        assert p.duration_mth(0) == 125 and type(p.duration_mth(0)) is int
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 1020, 1.0)
        assert late.fx_rate(119) == 0.0 and late.fx_rate(120) > 0.0
        for point, months in ((1, 1248), (6, 360), (3, 1320), (8, 288), (2, 840)):
            q = _point(model, point)
            assert len(q.result_cf()) == months, point
            assert all(q.cells[check]() is True for check in CHECKS), point
            _release(model, _key(model, point))
        z = _point(model, 2)
        assert (z.credit_rate(), z.guar_floor()) == (0.0, 0.0)
    finally:
        _release_all(model)
        model.close()


def _every_state_months(p):
    """The S months S point ``p`` is restated at, each after the twin's month, 0, and
    before the month it leaves.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5), the months either side
    of each policy month at which ``Data``'s rules or ``proj_len()``'s turn, or a module
    starts or stops: the first policy year's first and last months and the first
    anniversary, through which the rules for a policy not yet in force end; the premium
    charge's step at 24; the tenth and twentieth anniversaries, the 特別積立金's and the
    解約控除's end; the 積立利率計算基準日 at 180 on the SINGLE shape and 払込満了 on the
    LEVEL; the last year's edges; and on a target point the month before its hit, past
    which it has left.  With ``JPLIB_SEC_FULL=1``, every anniversary and the months either
    side of it: every rule ``Data`` and ``proj_len()`` hold is anchored at a policy month
    on columns constant within a policy year, or at the APL's months, which the
    anniversaries' edges bracket, so these months reach every outcome of a rule that every
    month would.
    """
    end = p.proj_len()
    if p.target_on():
        end = min(end, p.target_month())
    if SEC_FULL:
        months = {m for m in range(1, end) if m % 12 in (11, 0, 1)} | {end - 1}
        return sorted(m for m in months if 0 < m < end)
    paid = p.prem_months_eff()
    months = {1, 11, 12, 13, 23, 24, 25, 119, 120, 121, 179, 180, 181, 239, 240, 241,
              paid - 1, paid, paid + 1, end - 13, end - 12, end - 1}
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        found += [(point_id, d) for d in _every_state_months(projection(s, key))]
    return found


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory,
    with the paths of the rows on the path: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    assert set(companions) == {PATHS}
    return _sec_inputs(root, table, companions), table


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


# The APL rate the every-state test's first set of inputs runs S at, the 約款's ceiling,
# at which the cohort's advance is compounded as fast as the bound compounds it.
CEILING = {"apl_int_rate": 0.08}

# The S points the every-state test's default run restates, each a rule of the state: the
# target points, 3 and 4, which must not have met the target; the 終身払 point, 5, whose
# uplift is carried; the APL point, 6, whose advance is bounded; and the SINGLE points, 3,
# 4 and 8, whose benchmark is rolled up.
STATEFUL_POINTS = (3, 4, 5, 6, 8)


def test_every_state_s_reaches_is_accepted_in_force(tmp_path):
    """Every state ``FXWholeLife_JP_S`` reaches is a valid opening state (T5).

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
    can be, so they must accept each state the S model reaches: a rule exercised only on
    the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the edges of its windows, or with
    ``JPLIB_SEC_FULL=1`` at every anniversary and the months either side of it
    (:func:`_every_state_months`), into one table beside the twins: ``Data`` reads it, and
    no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  A
    target point is restated before its hit alone: past it S has converted the policy,
    which an extract does not carry.  The test runs on each set of inputs on which the
    states differ (precised at M9), the default run on the first, and asserts which states
    each moves:

    * the ceiling's, under :data:`CEILING`, the 約款's 8%, at which the cohort's advance
      compounds as fast as the bound: by default on :data:`STATEFUL_POINTS`, and with
      ``JPLIB_SEC_FULL=1`` on S's eight points and eight variants, which add the target on
      the path and off, the 低解約返戻金特則 off on the APL point, the yen kept on the way
      out, a target out of reach, the dynamic surrender without a target, a one-year
      period and the ratchet on the prospective uplift;
    * and with ``JPLIB_SEC_FULL=1``, the splice's, the same points at the shipped APL rate,
      expense inflation at 0, which moves no state (:data:`SPLICED_REFS`), from which the
      ceiling moves the APL's states alone.

    The SEC model reads each with :data:`SPLICED_SEC_REFS` set too, which admits the
    one-year period.  S as shipped, under its own References, reaches the splice's states
    on its eight points, expense inflation moving no state, so it is not restated a third
    time.  ``FXWholeLife_JP_SEC`` refuses no state ``FXWholeLife_JP_S`` reaches on these
    inputs, so none is set aside.
    """
    points = (_s_table_with_variants() if SEC_FULL
              else _s_table().loc[list(STATEFUL_POINTS)])
    sets = {"ceiling": CEILING, **({"spliced": SPLICED_REFS} if SEC_FULL else {})}
    models = {tag: mx.read_model(temp_inputs(tmp_path / f"{tag}_s", model_path(TWIN),
                                             model_points=points), name=_name(f"{tag}_s"))
              for tag in sets}
    try:
        for tag, refs in sets.items():
            for ref, value in refs.items():
                setattr(models[tag].Projection, ref, value)
        found, states = {}, {}
        for tag, refs in sets.items():
            s = models[tag]
            reached = _states(s)
            folder, rows = _restated(tmp_path / tag, s, reached)
            assert len(rows) == len(s.Data.model_point_table()) + len(reached)
            states[tag] = rows.set_index(["source_policy_id", "source_mth"])
            refused = _refused_in_force(folder, {**refs, **SPLICED_SEC_REFS})
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
    finally:
        for model in models.values():
            _release_all(model)
            model.close()
    assert not found, found
    if SEC_FULL:
        apart = _states_apart(states["spliced"], states["ceiling"])
        assert apart == {"pols_if_apl_init", "loan_pp_init"}, apart


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds M at ages 18 to 109 on lines 2 to 93, then F at 18 to 113 on lines 94 to 189;
# lapse_table.csv the LEVEL shape's policy years 1 to 21 on lines 2 to 22, then the
# SINGLE shape's on lines 23 to 43; charge_table.csv the LEVEL shape's 17 items on lines 2
# to 18, then the SINGLE shape's on lines 19 to 35; and fx_path_sec.csv S's path on lines
# 2 to 22, each restated copy after it, the path point issued 13 months on last, on lines
# 36 to 56.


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


def _lapse(shape, year):
    return lambda t: (t["shape"] == shape) & (t["policy_year"] == year)


def _line(number):
    """The rows of a table on file line ``number``, the header line 1."""
    return lambda t: t.index == number - 2


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


def _appended(**row):
    return lambda table: pd.concat([table, pd.DataFrame([row])], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
VALUE = f"{CHARGE}: value must be a number in its item's range; it is not on line "
MONTH = f"{PATHS}: month must be a whole number, 0 or more; it is not on line "
TTM = f"{PATHS}: fx_ttm must be a number above 0; it is not on line "


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 18, the table's first, to its "
            f"last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years of each shape must run from 1 to 21, the table's last, "
         f"one row a year, without a gap or a repeat; ")
ITEMS = f"{CHARGE}: each shape must hold each item once; "


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table but the paths is read by every point; the paths by Data as it reads
# the model point table.  A value no point reads is refused too: no point reads F at 18.
# Each table's int key is refused at 2**53, which an int64 key cannot hold whole, the
# mortality age, the policy year and the path's month (JPLIB-SEC-PLAN.md §6.1, *Record --
# M2*, its *Carried*); and an age and a policy year far past the others, at 2**52, below
# that bound, are named at once by the span the table lacks, found from the keys it holds,
# where a range over the table's extent would build a set of 2**52 keys first.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[34]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[19]", 1),
    ("an infinite rate no point reads", MORT,
     _written("mort_rate", float("inf"), _mort("F", 18)), "mort_age_first", RATE + "[94]",
     1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[116]", 1),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 108)),
     "mort_age_first", RATE + "[92]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("F", 20)),
        _written("mort_rate", float("nan"), _mort("M", 20))),
     "mort_age_first", RATE + "[4, 96]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [19]", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 30)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [106]", 1),
    ("an age at 2**53", MORT, _written("age", 2 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [19]", 1),
    ("an age far past the others", MORT,
     _appended(sex="M", age=2 ** 52, mort_rate=1.0, provenance="x"), "mort_age_first",
     _ages_apart(f"no line holds sex M, ages 110 to {2 ** 52 - 1}"), 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 21)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [97]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("three ages missing", MORT,
     _dropped(lambda t: (t["sex"] == "F") & t["age"].between(50, 52)), "mort_age_first",
     _ages_apart("no line holds sex F, ages 50 to 52"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [116, 190]"), 1),
    ("an age below 0", MORT, _appended(sex="M", age=-1, mort_rate=0.001, provenance="x"),
     "mort_age_first", _ages_apart("age -1, below 0, is on lines [190]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F"), 1),
    ("a sex without a terminal age", MORT,
     _written("mort_rate", 0.99, _mort("M", 109)), "mort_age_first",
     f"{MORT}: sex M has no terminal age, no rate of 1", 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"), _lapse("LEVEL", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5, _lapse("SINGLE", 3)),
     "lapse_last_year", LAPSE_RATE + "[25]", 1),
    ("a negative lapse rate", LAPSE, _written("lapse_rate", -0.1, _lapse("LEVEL", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _lapse("SINGLE", 21)),
     "lapse_last_year", LAPSE_RATE + "[43]", 1),
    ("an unknown shape", LAPSE, _written("shape", "FLEX", _lapse("LEVEL", 5)),
     "lapse_last_year", f"{LAPSE}: shape must be LEVEL or SINGLE; it is not on line [6]",
     1),
    ("a policy year not whole", LAPSE, _written("policy_year", 2.5, _lapse("LEVEL", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]", 1),
    ("a policy year at 2**53", LAPSE, _written("policy_year", 2 ** 53, _lapse("LEVEL", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be below 2**53 in size; it is not on line [3]", 1),
    ("a policy year far past the others", LAPSE,
     _appended(shape="LEVEL", policy_year=2 ** 52, lapse_rate=0.04, provenance="x"),
     "lapse_last_year",
     f"{LAPSE}: the policy years of each shape must run from 1 to {2 ** 52}, the table's "
     f"last, one row a year, without a gap or a repeat; no line holds shape LEVEL, policy "
     f"years 22 to {2 ** 52 - 1}; no line holds shape SINGLE, policy years 22 to "
     f"{2 ** 52}", 1),
    ("a policy year missing", LAPSE, _dropped(_lapse("LEVEL", 2)), "lapse_last_year",
     YEARS + "no line holds shape LEVEL, policy_year 2", 1),
    ("a policy year twice", LAPSE, _repeated(_lapse("SINGLE", 3)), "lapse_last_year",
     YEARS + "shape SINGLE, policy_year 3 repeats on lines [25, 44]", 1),
    ("no policy year 1", LAPSE, _dropped(_lapse("SINGLE", 1)), "lapse_last_year",
     YEARS + "no line holds shape SINGLE, policy_year 1", 1),
    ("a shape's last policy years missing", LAPSE,
     _dropped(lambda t: (t["shape"] == "SINGLE") & (t["policy_year"] >= 20)),
     "lapse_last_year", YEARS + "no line holds shape SINGLE, policy years 20 to 21", 1),
    ("a policy year below 1", LAPSE,
     _appended(shape="LEVEL", policy_year=0, lapse_rate=0.04, provenance="x"),
     "lapse_last_year", YEARS + "policy_year 0, below 1, is on lines [44]", 1),
    ("an unknown shape of charges", CHARGE, _written("shape", "FLEX", _line(2)),
     "charge_item_count",
     f"{CHARGE}: shape must be LEVEL or SINGLE; it is not on line [2]", 1),
    ("an item the projection does not read", CHARGE,
     _written("item", "admin_fee", _line(5)), "charge_item_count",
     f"{CHARGE}: item must be one the projection reads; it is not on line [5]", 1),
    ("an item missing", CHARGE, _dropped(_line(33)), "charge_item_count",
     ITEMS + "no line holds shape SINGLE, item mva_damping", 1),
    ("an item twice", CHARGE, _repeated(_line(5)), "charge_item_count",
     ITEMS + "shape LEVEL, item maint_rate repeats on lines [5, 36]", 1),
    ("a share past 1", CHARGE, _written("value", 1.5, _line(2)), "charge_item_count",
     VALUE + "[2]", 1),
    ("a number of months not whole", CHARGE, _written("value", 120.5, _line(9)),
     "charge_item_count", VALUE + "[9]", 1),
    ("a number of months of 2**53", CHARGE, _written("value", 2.0 ** 53, _line(9)),
     "charge_item_count", VALUE + "[9]", 1),
    ("a cost of insurance switched to 2", CHARGE, _written("value", 2, _line(6)),
     "charge_item_count", VALUE + "[6]", 1),
    ("a negative surrender charge step", CHARGE, _written("value", -0.001, _line(25)),
     "charge_item_count", VALUE + "[25]", 1),
    ("an infinite spread", CHARGE, _written("value", float("inf"), _line(31)),
     "charge_item_count", VALUE + "[31]", 1),
    ("a base rate of -1", CHARGE, _written("value", -1.0, _line(15)), "charge_item_count",
     VALUE + "[15]", 1),
    ("a blank charge", CHARGE, _written("value", float("nan"), _line(23)),
     "charge_item_count", VALUE + "[23]", 1),
    ("no path id column", PATHS, lambda t: t.drop(columns="fx_path_id"),
     "fx_path_table", f"{PATHS} has no fx_path_id column", 1),
    ("no month column", PATHS, lambda t: t.drop(columns="month"),
     "fx_path_table", f"{PATHS} has no month column", 1),
    ("no rate of exchange column", PATHS, lambda t: t.drop(columns="fx_ttm"),
     "fx_path_table", f"{PATHS} has no fx_ttm column", 1),
    ("a blank path id", PATHS, _written("fx_path_id", float("nan"), _line(3)),
     "fx_path_table", f"{PATHS}: fx_path_id must be text; it is not on line [3]", 1),
    ("a month not whole", PATHS, _written("month", 12.5, _line(3)), "fx_path_table",
     MONTH + "[3]", 1),
    ("a negative month", PATHS, _written("month", -1, _line(2)), "fx_path_table",
     MONTH + "[2]", 1),
    ("a month written as text", PATHS, _written("month", "jan", _line(4)),
     "fx_path_table", MONTH + "[4]", 1),
    ("a month at 2**53", PATHS, _written("month", 2 ** 53, _line(3)), "fx_path_table",
     f"{PATHS}: month must be below 2**53; it is not on line [3]", 1),
    ("a month twice", PATHS, _repeated(_line(5)), "fx_path_table",
     f"{PATHS}: a path holds a month twice, on lines [5, 57]", 1),
    ("a rate of exchange of 0", PATHS, _written("fx_ttm", 0.0, _line(10)), "fx_path_table",
     TTM + "[10]", 1),
    ("a blank rate of exchange", PATHS, _written("fx_ttm", float("nan"), _line(36)),
     "fx_path_table", TTM + "[36]", 1),
    ("an infinite rate of exchange", PATHS, _written("fx_ttm", float("inf"), _line(22)),
     "fx_path_table", TTM + "[22]", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file, edit,
                                                                  cell, message, point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``FXWholeLife_JP_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; a key that is not whole, gapped or repeated, as a ``KeyError`` only where a
    projection reaches it, or as a wrong row; a sex without a rate of 1 as a frame with no
    end; and a charge outside its range as a fund it cannot hold.  Here the cell the
    projection asks first refuses each, naming the file, the column and its lines
    (:data:`UNREADABLE`), and so does a projection of a point that reads the table: the
    paths' as the model point table is read.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, point).result_cf(), message)
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_fxwholelife_jp_s_reads_it(sec_model, keyed_reports,
                                                                     tmp_path, grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``FXWholeLife_JP_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    The keys of each assumption table with a numeric key, the paths' months among them,
    and the model point table's ``duration_mth`` are written as floats, and every
    committed point projects what the committed tables project, exactly:
    :data:`KEYED_POINTS` by default, the APL point at 5 and the path point issued 13 months
    on, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year"), PATHS: as_float("month")}
    model = _read_edited(tmp_path, as_float("duration_mth"), edits=edits)
    try:
        for point_id in _committed().index:
            if not _on_grid(grid, point_id, KEYED_POINTS):
                continue
            for report in REPORTS:
                assert frame_mismatches(
                    _committed_report(sec_model, keyed_reports, point_id, report),
                    _point(model, point_id).cells[report](), rtol=0, atol=0) == [], (
                        point_id, report)
            _release(model, _key(model, point_id))
            _release_held(sec_model, _key(sec_model, point_id))
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# Beside S as shipped: T6, result_pols, the product's own facts and K14's history
#
# Every test that reads S as shipped, swept, is in this class, whose fixture s_model is,
# so that S is closed as the class ends (s_model).


def _restated_from(tmp_path, tag, s_table, refs, rows, edits=None):
    """S on ``s_table``, read from a copy of its inputs under ``refs`` and ``edits``, and
    the SEC table the generator restates from it at ``rows``, ``(S point, month)``, with
    its paths: ``(S model, SEC table, its companions)``; the caller closes the S model."""
    s = mx.read_model(temp_inputs(tmp_path / f"{tag}_s", model_path(TWIN),
                                  model_points=s_table, edits=dict(edits or {})),
                      name=_name(f"{tag}_s"))
    for ref, value in refs.items():
        setattr(s.Projection, ref, value)
    table, companions = build_sec_table(
        dataclasses.replace(SPEC, derived=tuple(rows), future=()), s)
    assert set(companions) == {PATHS}
    return s, table, companions


# The APL rate the K14 advance test takes the history at, the 約款's ceiling, where today's
# is the shipped 2.75%; and the factor on the mortality table the benchmark test takes its
# history at, so that the fund and its benchmark were charged a heavier cost of insurance
# than today's table charges.
HISTORY_RATE = 0.08
HISTORY_MORT = 1.5


def _heavier(table):
    """The shipped mortality table at :data:`HISTORY_MORT` times its rates, capped at 1."""
    return table.assign(mort_rate=(table["mort_rate"] * HISTORY_MORT).clip(upper=1.0))


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, K14's history tests, the path and
    inflation: the tests that read ``s_model``, with the product's facts between them."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` and ``fx_path_sec.csv`` are what
        FXWholeLife_JP_S and its tables generate today.

        Every row and column, the text cells, the opening state and each path re-based:
        an edit to an S row the table copies or derives from, to S's path, or to an S
        formula a row's state is read from, fails here until ``python
        tools/gen_sec_points.py FXWholeLife_JP_SEC`` regenerates both, in the same commit.
        Text and integers compare exactly, and a float by its value, to 1e-12, because
        the text the writer picks for a computed float depends on the platform's parser
        (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                     s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the
        spec's exempt), so it is compared here, on every twin, issued at the valuation
        date.  Every column S's report has agrees, to 1e-9 with no absolute floor, frames
        ending together, and ``pols_new_biz`` holds the count in the issue month and 0 in
        every other.  The counts and rates carry no inflation, so the shipped assumptions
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
            assert list(mine.columns) == RESULT_POLS, point_id
            assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
            assert list(mine["pols_new_biz"]) == [
                p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id
            _release(sec_model, _key(sec_model, point_id))

    # ---------------------------------------------------------------------------
    # The product's own facts

    def test_the_two_clocks_on_the_shipped_points(self, sec_model):
        """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

        On a twin of S's new business the two coincide, and its policies enter as new
        business at ``t = 0``.  The anchor cell valued at 125 is in policy year 11, at
        attained age 50 at ``t = 0``, with 715 months of cover left, to its terminal age,
        and no new business; it pays its monthly premium to 払込満了, policy month 240, at
        ``t = 115``, and none after.  The APL point valued at 5 opens with its two
        strands, the paying count and the cohort.  The path point issued 13 months on has
        nothing in force and nothing to do before ``t = 13``, no rate of exchange there,
        and a frame of 913 months; at 13 it reads the first level of its path, S's at
        issue.  The SINGLE point without a target in its last year, at age 113, has a
        frame of 12 months, its every policy dying in the first, none carried into
        ``t = 1``.  A timing the model does not know is refused rather than answered with
        another count or another fund, and so is a kind.
        """
        twin = _row(sec_model, "twin", 1, 0)
        assert [twin.duration_mth(t) for t in (0, 1, 839)] == [0, 1, 839]
        assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0),
                twin.pols_if(0)) == (0, 0.0, 1.0, 1.0)
        assert (twin.end_mth(), twin.proj_len()) == (840, 840)
        old = _row(sec_model, "derived", 1, 125)
        assert (old.duration_mth(0), old.policy_year(0), old.age(0), old.proj_len()) == (
            125, 11, 50, 715)
        assert [t for t in range(130) if old.premiums(t) > 0.0] == list(range(115))
        assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
        assert old.pols_new_biz(0) == 0.0
        apl = _row(sec_model, "derived", 6, 5)
        assert apl.pols_if(0) == apl.policy_count() + apl.pols_if_apl_init()
        assert (apl.pols_payer(0), apl.pols_if_apl(0)) == (apl.policy_count(),
                                                          apl.pols_if_apl_init())
        fut = _row(sec_model, "future", 7, -13)
        assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 913)
        assert not fut.is_active(12) and fut.is_active(13)
        assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0,
                                                                               1.0)
        assert (fut.fx_rate(12), fut.fx_rate(13)) == (0.0, 159.43)
        last = _row(sec_model, "derived", 8, 396)
        assert (last.proj_len(), last.age(0), last.policy_year(0)) == (12, 113, 34)
        assert last.mort_rate(0) == 1.0 and last.pols_death(0) == last.pols_if(0) > 0.0
        assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0
        _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")
        _refused(lambda: old.av_pp_at(0, "AFT_NOTHING"), "invalid timing")
        _refused(lambda: old.claims(0, "SURRENDER"), "invalid kind")

    @pytest.mark.parametrize("grid", GRIDS)
    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model, grid):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of itself,
        so each committed row is compared with its S point frame by frame and cell by cell,
        at the shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the
        nineteen derived rows from their months, and the row issued 13 months on from S's
        issue month, all to 1e-9 relative with no absolute floor but on the residuals,
        every cell but those expense inflation moves (:func:`_continues_s`), which the
        inflation test holds.  The default run compares :data:`CORE_POINTS`, three rows
        restated in force and the one issued later, and the full grid the other sixteen.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found = []
        for key, point_id in zip(point_keys(sec_model), table.index):
            kind, month = table.at[point_id, "row_kind"], int(table.at[point_id,
                                                                       "source_mth"])
            if kind == "twin" or not _on_grid(grid, point_id):
                continue
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), projection(sec_model, key), month)]
            _release(sec_model, key)
        assert not found, found[:20]

    def test_the_apl_advance_is_read_from_the_model_point_not_recompounded(self, s_model,
                                                                           tmp_path):
        """The 自動振替貸付 cohort and its average advance at the valuation instant are
        history, read and not recompounded from issue at today's rate
        (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.5).

        ``FXWholeLife_JP_S`` compounds every advance from issue at today's
        ``apl_int_rate``, which a carrier revises on the advances outstanding, so a model
        that dropped the columns and did the same would pass the splice, since S and the
        splice recompute alike.  So the APL point valued at 10, its cohort intercepted in
        policy months 3 to 7, is read from S run at :data:`HISTORY_RATE`, the 約款's 8%,
        until then, and projected at the shipped 2.75%: it opens with the cohort and the
        average advance that history left, above today's $2,256.35, the most the bound
        admits being $4,611.68; and its first month advances the cohort's premium of $560
        and compounds the sum at today's rate, ``(L + 560) x 1.0275^(1/12)``, with no
        entrant to dilute it, where S at 8% compounds it at ``1.08^(1/12)`` and S as
        shipped from $2,256.35.
        """
        history = _s_table().loc[[6]]
        s, table, companions = _restated_from(tmp_path, "apl", history,
                                              {"apl_int_rate": HISTORY_RATE}, [(6, 10)])
        model = None
        try:
            model = mx.read_model(_sec_inputs(tmp_path / "today", table, companions),
                                  name=_name("apl"))
            p, hist, shipped = _row(model, "derived", 6, 10), _point(s, 6), _point(s_model,
                                                                                  6)
            assert p.loan_pp_init() == hist.loan_pp(10)
            assert p.pols_if_apl_init() == hist.pols_if_apl(10)
            assert p.loan_total(0) == p.loan_pp_init() * p.pols_if_apl_init()
            assert shipped.loan_pp(10) == pytest.approx(2256.35, abs=0.01)
            assert p.loan_pp_init() > shipped.loan_pp(10) + 1.0
            assert p.prem_due_pp(0) == 560.0 and p.pols_apl_new(0) == 0.0
            assert p.loan_pp(1) == pytest.approx(
                (p.loan_pp_init() + 560.0) * 1.0275 ** (1.0 / 12.0), rel=1e-12)
            assert hist.loan_pp(11) == pytest.approx(
                (p.loan_pp_init() + 560.0) * 1.08 ** (1.0 / 12.0), rel=1e-12)
            assert all(p.cells[check]() is True for check in CHECKS)
        finally:
            if model is not None:
                _release_all(model)
                model.close()
            _release_all(s)
            s.close()

    def test_the_fund_and_its_benchmark_are_read_not_rebuilt(self, s_model, tmp_path):
        """The 積立金 and its 予定利率 benchmark at the valuation instant are history, read
        and not rebuilt from issue on today's tables (UKLIB-SEC-PLAN.md K14;
        JPLIB-SEC-PLAN.md §6.5).

        ``FXWholeLife_JP_S`` charges every month's cost of insurance since issue at
        today's mortality table, so a model that rebuilt the fund from issue would pass the
        splice.  So the 終身払 point valued at 120, on the fund basis with the ratchet, is
        read from S run on a table :data:`HISTORY_MORT` times as heavy until then, and
        projected on the shipped one: it opens with the fund, the benchmark and the uplift
        that history left, each below what today's table rebuilds, and its first month
        charges the cost of insurance at today's rate: the benchmark rolls at the floor,
        ``(AV0 + P' - maint - COI0) (1 + i_0)``, its COI today's monthly rate on the amount
        at risk.  The 特別積立金 due at the valuation date, its tenth anniversary, is read
        off the history's fund and benchmark, ``0.24 max(AV - AV0, 0)``, and is month 0's
        first event.
        """
        history = _s_table().loc[[5]]
        s, table, companions = _restated_from(tmp_path, "fund", history, {}, [(5, 120)],
                                              edits={MORT: _heavier})
        model = None
        try:
            model = mx.read_model(_sec_inputs(tmp_path / "today", table, companions),
                                  name=_name("fund"))
            p, hist, shipped = (_row(model, "derived", 5, 120), _point(s, 5),
                                _point(s_model, 5))
            assert p.av_pp_init() == hist.av_pp_bef_sr(120)
            assert p.av0_pp_init() == hist.av0_pp(120)
            assert p.idb_pp_init() == hist.idb_pp(119)
            assert p.av_pp_init() < shipped.av_pp_bef_sr(120) - 1.0
            assert p.av0_pp_init() < shipped.av0_pp(120) - 1.0
            assert p.coi_rate(0) == shipped.coi_rate(120) != hist.coi_rate(120)
            sr = p.special_reserve_pp(0)
            assert sr == pytest.approx(0.24 * max(p.av_pp_init() - p.av0_pp_init(), 0.0),
                                       rel=1e-15)
            assert p.av_pp(0) == p.av_pp_init() + sr
            gross = p.av0_pp(0) + p.prem_to_av_pp(0)
            fund = gross - p.maint_rate() / 12.0 * gross
            coi = p.coi_rate_mth(0) * max(0.0, p.sum_assured() - fund)
            assert p.av0_pp(1) == pytest.approx((fund - coi) * (1.0 + p.guar_floor_mth()),
                                                rel=1e-12)
            assert all(p.cells[check]() is True for check in CHECKS)
        finally:
            if model is not None:
                _release_all(model)
                model.close()
            _release_all(s)
            s.close()

    def test_the_uplift_carried_holds_above_today_s_excess(self, sec_model, tmp_path):
        """The ratchet's 増加死亡保険金額 of the month before is history, and holds where it
        is above today's excess of the fund over its benchmark (K14; §6.5).

        The ratchet keeps the highest uplift the policy has reached, which an extract
        carries in ``idb_pp_init``, and which a fund that has since fallen back leaves
        above today's excess: S's own states never show it, its fund rising month on
        month.  So the 終身払 point valued at 120, whose uplift S carries in at $277.95, is
        read with $2,000 carried instead: the uplift holds at $2,000, the death benefit at
        $52,000, until the excess passes it, and from then on is the excess, the ratchet
        rising with it; the checks close.
        """
        label = _label(_committed(), "derived", 5, 120)
        model = _read_edited(tmp_path, _set("idb_pp_init", [label], 2000.0))
        try:
            p = _point(model, label)
            assert p.idb_pp(0) == 2000.0 and p.benefit_pp(0) == 52000.0
            excess = [p.av_pp(t) - p.av0_pp(t) for t in range(p.proj_len())]
            passes = next(t for t, x in enumerate(excess) if x > 2000.0)
            assert passes > 1, passes
            assert all(p.idb_pp(t) == 2000.0 for t in range(passes))
            assert p.idb_pp(passes) == excess[passes]
            assert all(p.cells[check]() is True for check in CHECKS)
            q = _point(sec_model, label)
            assert q.idb_pp(0) < 2000.0
        finally:
            _release_all(model)
            model.close()

    def test_the_yen_paid_at_issue_is_read_not_rebuilt(self, sec_model, tmp_path):
        """The yen premium paid at issue is history, read and not rebuilt from today's TTM
        (K14; §6.5).

        Two cells read the yen the policyholder paid at issue, at that day's TTM, which
        ``FXWholeLife_JP_S`` rebuilds from its own ``fx_ttm``, the rate the model runs at
        today: the 目標額, a multiple of it, and the dynamic surrender, whose ratio is the
        yen surrender value over it.  A point in force carries the yen it paid in
        ``premium_jpy0_init``.  So the converting target point valued at 24, which paid
        ¥15,993,000 at 159.43 plus the 0.50 spread, is read having paid ¥17,000,000, at a
        TTM of 170: its 目標額 is 110% of that, ¥18,700,000, and it converts later than the
        committed row, while today's rate of exchange and every month's fund are the
        committed row's until then.  And the surrendering target point valued at 32, the
        dynamic surrender on, which paid the same ¥15,993,000, is read having paid
        ¥16,500,000, at a TTM of 164.50: at ``t = 0`` its multiplier is ``1 + beta
        (CV(0) (e(0) - s) / 16,500,000 - 1)`` inside the clamp, 1.12775 where the committed
        row's is 1.19521, and the month's surrenders are its paying count's survivors of
        mortality at the rate that gives, 0.0086679 where the committed row's are
        0.0092484, each by value off the yen carried; its checks close.
        """
        committed = _committed()
        label = _label(committed, "derived", 3, 24)
        dynamic = _label(committed, "derived", 4, 32)
        model = _read_edited(tmp_path, _then(
            _set("premium_jpy0_init", [label], 17000000.0),
            _set("premium_jpy0_init", [dynamic], 16500000.0)))
        try:
            p, q = _point(model, label), _point(sec_model, label)
            assert q.premium_jpy0() == 15993000.0
            assert (p.premium_jpy0(), p.target_amount_jpy()) == (17000000.0,
                                                                 pytest.approx(18700000.0))
            assert p.target_month() > q.target_month()
            assert all(p.fx_rate(t) == q.fx_rate(t) and p.av_pp(t) == q.av_pp(t)
                       for t in range(q.target_month()))
            assert all(p.cells[check]() is True for check in CHECKS)
            d, c = _point(model, dynamic), _point(sec_model, dynamic)
            assert (d.dyn_lapse(), c.premium_jpy0(), d.premium_jpy0()) == (
                True, 15993000.0, 16500000.0)
            ratio = d.cv_pp(0) * (d.fx_rate(0) - d.fx_spread()) / 16500000.0
            factor = min(d.dyn_lapse_cap,
                         max(d.dyn_lapse_floor, 1.0 + d.dyn_lapse_beta * (ratio - 1.0)))
            assert d.dyn_lapse_floor < factor < d.dyn_lapse_cap
            assert d.lapse_dyn_factor(0) == pytest.approx(factor, rel=1e-12)
            assert abs(c.lapse_dyn_factor(0) - factor) > 0.05
            rate = 1.0 - (1.0 - min(d.lapse_rate_base(0) * factor, 1.0)) ** (1.0 / 12.0)
            assert d.pols_lapse(0) == pytest.approx(
                d.pols_payer(0) * (1.0 - d.mort_rate_mth(0)) * rate, rel=1e-12)
            assert all(d.cells[check]() is True for check in CHECKS)
        finally:
            _release_all(model)
            model.close()

    def test_the_path_runs_on_the_valuation_clock(self, sec_model, s_model):
        """A point on the FX path reads S's path re-based to its own month (D7, D8).

        ``FXWholeLife_JP_S`` reads its path by policy year from issue.  The path point
        valued at 125 reads, at each month of its frame, the level S reads at its month
        ``125 + t``, and the one issued 13 months on, at ``13 + t``, the level S reads at
        ``t``, none before its issue month: every month the two models agree on the rate
        of exchange, which no splice row on the shipped path could show at a month off the
        valuation years.
        """
        s = _point(s_model, 7)
        old = _row(sec_model, "derived", 7, 125)
        assert all(old.fx_rate(t) == s.fx_rate(125 + t) for t in range(old.proj_len()))
        fut = _row(sec_model, "future", 7, -13)
        assert all(fut.fx_rate(t) == 0.0 for t in range(13))
        assert all(fut.fx_rate(13 + t) == s.fx_rate(t) for t in range(s.proj_len()))

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance is in valuation-date dollars, for every point alike (D7).

        At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point,
        whatever its duration, stepping on the valuation date's anniversaries.  So the
        anchor cell valued at 125 pays S's month-``125 + t`` maintenance deflated by the
        inflation S had applied by then, ``1.01^(t // 12 - (125 + t) // 12)``, and the
        path point issued 13 months on pays its maintenance inflated from the valuation
        date, ``1.01^(t // 12)``, where S inflates it from issue, ``1.01^((t - 13) //
        12)``.  Acquisition is not inflated on either.  This is the
        only test that sees inflation run on the valuation clock: the splice sets the rate
        to 0, and on a point issued at ``t = 0`` the clocks agree.
        """
        assert sec_model.Projection.inflation_rate == INFLATION
        p, s = _row(sec_model, "derived", 1, 125), _point(s_model, 1)
        fut = _row(sec_model, "future", 7, -13)
        for t in (0, 11, 12, 30):
            assert p.inflation_factor(t) == fut.inflation_factor(t) == (
                (1 + INFLATION) ** (t // 12))
        for t in range(p.proj_len()):
            assert p.expenses(t) == pytest.approx(
                s.expenses(125 + t) * (1 + INFLATION) ** (t // 12 - (125 + t) // 12),
                rel=1e-12), t
        s7 = _point(s_model, 7)
        acq = s7.expense_acq
        for t in range(13, fut.proj_len()):
            issued = acq if t == 13 else 0.0
            maint = (fut.expenses(t) - issued) / fut.pols_if(t) if fut.pols_if(t) else 0.0
            want = ((s7.expenses(t - 13) - issued) / s7.pols_if(t - 13)
                    if s7.pols_if(t - 13) else 0.0)
            assert maint == pytest.approx(
                want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t


# The committed points the acquisition test asks by default: CORE_POINTS, the LEVEL shape
# in force and issued 13 months on and the SINGLE in force, and the SINGLE twin without a
# target, new business at the valuation date.
ACQUIRED = (*CORE_POINTS, 8)


@pytest.mark.parametrize("grid", GRIDS)
def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model,
                                                                             grid):
    """$300 and the initial commission per policy issued, in the issue month.

    On every point asked, what ``expenses(t)`` holds beyond its maintenance part is ``300 *
    policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every other month,
    to 1e-9; and the commission beyond its renewal or trail part is, in the issue month,
    90% of a year's premium on the LEVEL shape, ``0.9 * 12 * premium_mth``, and 5.5% of the
    single premium on the SINGLE, times ``policy_count()``, and 0 elsewhere, the renewal
    part 3% of the premiums from policy month 12 to 払込満了 and the trail part 0.75% a year
    of the fund for 7 years.  The twins of S's new business bear both at ``t = 0``, the
    point issued 13 months on at ``t = 13``, and the points already in force never, though
    on the valuation clock their row 0 is ``t = 0``.  ``FXWholeLife_JP_S`` charges both at
    ``t = 0`` on the count in force there, which on a point issued at the valuation date is
    the issued count, so the twins agree with S at any count.  By default the points of
    :data:`ACQUIRED`, and every committed point with the full grid.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        if not _on_grid(grid, point_id, ACQUIRED):
            continue
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -table.at[point_id, "duration_mth"]
        acq = [p.expenses(t) - p.expense_maint / 12 * p.inflation_factor(t) * p.pols_if(t)
               for t in ts]
        assert acq == pytest.approx([p.expense_acq * p.policy_count() if t == issue
                                     else 0.0 for t in ts], abs=1e-9), point_id
        if p.shape() == "LEVEL":
            later = [p.comm_renewal_rate * p.premiums(t)
                     if p.comm_renewal_start <= p.duration_mth(t) < p.prem_months_eff()
                     else 0.0 for t in ts]
            first = p.comm_init_rate * 12.0 * p.premium_mth_pp()
        else:
            later = [p.comm_trail_rate / 12.0 * p.av_pp(t) * p.pols_if(t)
                     if 0 <= p.duration_mth(t) < 12 * p.comm_trail_years else 0.0
                     for t in ts]
            first = p.comm_init_single_rate * p.single_premium()
        init = [p.commissions(t) - later[t] for t in ts]
        assert init == pytest.approx([first * p.policy_count() if t == issue else 0.0
                                      for t in ts], abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id
        _release(sec_model, key)


def test_the_contract_runs_on_the_policy_clock(sec_model):
    """The premiums, the commissions, the charges, the 特別積立金, the 低解約返戻金 ramp,
    the 市場価格調整 and the APL fall where the policy clock puts them, wherever the frame
    opens (R1a).

    ``FXWholeLife_JP_S`` tests ``t`` for each, which is the policy's month only on a point
    issued at ``t = 0``.  The 終身払 point valued at 120 takes its 特別積立金 at ``t = 0``
    and 120, policy months 120 and 240, and in no other month.  The 低解約返戻金 point
    valued at 228 holds its value at 0.925 of the fund for its last 12 months before
    払込満了, ``t = 0`` to 11, and at the whole fund from ``t = 12``, policy month 240.  The
    converting target point valued at 24 bears the 解約控除 to policy month 119, ``t =
    95``, stepping down each anniversary, its 市場価格調整 vanishing at the
    積立利率計算基準日, policy month 180, ``t = 156``.  The SINGLE point valued at 84 pays
    no commission, its trail's seven years over at the valuation date, where its twin pays
    the trail to policy month 83.  The APL point valued at 5 pays renewal commission from
    policy month 12, ``t = 7``, its cohort's interceptions at ``t = 0`` to 2, policy months
    5 to 7, and none after.  And the path point issued 13 months on pays its first premium and
    the initial commission at ``t = 13``, its premiums to 払込満了, policy month 300, at
    ``t = 312``, and renewal commission from ``t = 25``.
    """
    fund = _row(sec_model, "derived", 5, 120)
    assert [t for t in range(fund.proj_len()) if fund.special_reserve_pp(t) > 0.0] == [
        0, 120]
    ramp = _row(sec_model, "derived", 2, 228)
    assert [ramp.low_cv_rate(t) for t in range(14)] == [0.925] * 12 + [1.0] * 2
    target = _row(sec_model, "derived", 3, 24)
    charged = [t for t in range(target.proj_len()) if target.surr_charge_rate(t) > 0.0]
    assert charged == list(range(96))
    assert [target.surr_charge_rate(t) for t in (0, 11, 12, 95)] == pytest.approx(
        [0.07 - 0.007 * 2, 0.07 - 0.007 * 2, 0.07 - 0.007 * 3, 0.07 - 0.007 * 9])
    assert target.mva_rate(156) == 0.0 and target.mva_rate(155) != 0.0
    trail = _row(sec_model, "derived", 8, 84)
    assert [t for t in range(trail.proj_len()) if trail.commissions(t) != 0.0] == []
    twin = _row(sec_model, "twin", 8, 0)
    assert [t for t in range(100) if twin.commissions(t) > 0.0] == list(range(84))
    apl = _row(sec_model, "derived", 6, 5)
    renewal = [t for t in range(20)
               if apl.commissions(t) > 0.0 and apl.pols_new_biz(t) == 0.0]
    assert renewal == list(range(7, 20))
    assert [t for t in range(apl.proj_len()) if apl.apl_intercept(t)] == [0, 1, 2]
    fut = _row(sec_model, "future", 7, -13)
    paying = [t for t in range(fut.proj_len()) if fut.premiums(t) > 0.0]
    assert paying == list(range(13, 313))
    assert fut.commissions(13) == pytest.approx(0.9 * 12.0 * 180.0, rel=1e-15)
    assert [t for t in range(13, 30) if fut.commissions(t) > 0.0] == [13, *range(25, 30)]
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-15)


# Where a mortality product passes 1 for more than one month, as (the S point, the first
# policy month capped, the end of cover): the path point, at a mortality factor of 1.2,
# from policy month 876, age 108, to its terminal age's last month.
CAPS = [pytest.param(7, 876, 900, id="the mortality cap")]


@pytest.mark.parametrize("s_point, first, until", CAPS)
def test_an_annual_mortality_past_1_is_capped_in_both_models(tmp_path, s_point, first,
                                                             until):
    """Where an annual mortality product passes 1, both models' rate is 1.

    On S's path point, ``FXWholeLife_JP_S``'s product of its factor, 1.2, and the table
    rate passes 1 in policy month 876, age 108, and stays past it to the end of cover.
    Both models cap it: the annual rate and the monthly one, ``1 - (1 - q)^(1/12)``, are
    1.0 in every one of those months, the float, not the int 1, which compares equal to
    it, and S's are floats below 1 in every month before.  So every policy in force leaves
    by death in the first capped month, and none is left after it.

    Two rows built from S by the generator, each with its path: restated in force in the
    month before the cap, opened with S's state there, compared with S in every cell, the
    capped months included, as T2 compares them, to 1e-9 relative with no absolute floor,
    but for the residuals, which keep the floor of 1e-9; and restated five months into the
    capped months, opened with one paying policy beside S's state, since S's count there
    is 0.  On each, the rate is 1.0 from its first capped month, every policy leaves in it,
    and the count is 0.0 after it; every report holds finite floats alone.  The twin is
    T1's.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[s_point]]),
                      name=_name("capped_s"))
    sec = None
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        sp = _point(s, s_point)
        capped = range(first, until)
        for cell in ("mort_rate", "mort_rate_mth"):
            assert all(type(sp.cells[cell](t)) is float and sp.cells[cell](t) < 1.0
                       for t in range(first))
            assert [(type(sp.cells[cell](t)), sp.cells[cell](t)) for t in capped] == [
                (float, 1.0)] * len(capped)
        _sweep_s(sp)
        assert sp.pols_if(first) > 0.0
        assert [sp.pols_if(t) for t in range(first + 1, sp.proj_len())] == [0.0] * (
            sp.proj_len() - first - 1)
        spec = dataclasses.replace(SPEC, derived=((s_point, first - 1),
                                                  (s_point, first + 5)), future=())
        rows, companions = build_sec_table(spec, s)
        assert set(companions) == {PATHS}
        at = rows["source_mth"] == first + 5
        assert (rows.loc[at, "policy_count"] == 0.0).all()
        rows.loc[at, "policy_count"] = 1.0
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions),
                            name=_name("capped"))
        for ref, value in {**SPLICED_REFS, **SPLICED_SEC_REFS}.items():
            setattr(sec.Projection, ref, value)
        cases = ((("derived", s_point, first - 1), 1, SPLICE_EXEMPT),
                 (("derived", s_point, first + 5), 0, None))
        for case, start, exempt in cases:
            p = _row(sec, *case)
            if exempt is not None:
                assert _compare(sp, p, case[2], exempt) == [], case
            end = p.proj_len()
            for cell in ("mort_rate", "mort_rate_mth"):
                assert [(type(p.cells[cell](t)), p.cells[cell](t))
                        for t in range(start, end)] == [(float, 1.0)] * (end - start), case
            assert p.pols_if(start) > 0.0 and p.pols_death(start) == p.pols_if(start), case
            later = range(start + 1, p.proj_len())
            assert [p.pols_if(t) for t in later] == [0.0] * len(later), case
            for report in REPORTS:
                frame = p.cells[report]()
                assert (frame.dtypes == "float64").all(), (case, report)
                assert np.isfinite(frame.to_numpy()).all(), (case, report)
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()


def _nan_in_month(t):
    """NaN, what a blank input carries: the formula a test puts in place of a cell of the
    month."""
    return float("nan")


def _nan_value():
    """NaN, as :func:`_nan_in_month`, for a cell without parameters."""
    return float("nan")


def _nan_surr_charge_start():
    """``Data.surr_charge_start`` with the 解約控除's first rate NaN on both shapes: the
    formula a test puts in place of the vector's, which ``surr_charge_rate`` reads."""
    return np.array([float("nan"), float("nan")])                   # noqa: F821


def _finite(p, value):
    """Whether ``value`` is a finite float: a count the NaN must not reach, so that the
    NaN of the claim it weights is the floor's."""
    return type(value) is float and math.isfinite(value)


# A NaN sent to each cap, clamp and floor, as (the cap or the floor, the cell whose formula
# is replaced by one returning NaN, the S point whose twin reads it, and the calls: each
# must give the float NaN, or, where it names one, what its predicate asks).  Every input
# that feeds them is a column or a table row Data refuses blank, so no input sends one, and
# the formula that feeds each is replaced on a model read for the test, which modelx
# allows: the table rate, the mortality cap's; the lapse table's, the surrender cap's; the
# yen paid at issue, the dynamic clamp's, on its point; the death benefit, the floors of
# the amount at risk and of the fund the cost of insurance is charged within; the sum
# assured, the benchmark's amount at risk, which no NaN reaches but through its floor, the
# benchmark's own fund being finite; the benchmark, the 特別積立金's floor, on the 終身払
# point, and the uplift's floor and its ratchet, on the anchor cell; the 解約控除's first
# rate, its floor; the 市場価格調整, through the value, the SINGLE death benefit's
# max(AV, CV); and the advance, the floors of the cohort's death benefit and surrender
# value net of it, on the APL point, whose counts stay finite.  A bound written first, or
# a max whose NaN operand is not first, would turn each NaN into the bound or the other
# operand, a blank input read as certain death, no clamp or a value of 0, and every flow
# finite.
NAN_CAPS = [
    ("the mortality cap, min(q f, 1.0)", "coi_rate", _nan_in_month, 1,
     [("mort_rate", (0,)), ("mort_rate", (839,)), ("mort_rate_mth", (0,)),
      ("pols_payer", (1,))]),
    ("the surrender cap, min(w d, 1.0)", "lapse_rate_base", _nan_in_month, 1,
     [("lapse_rate", (0,)), ("lapse_rate_mth", (0,)), ("pols_payer", (1,))]),
    ("the dynamic clamp, min(cap, max(floor, v))", "premium_jpy0", _nan_value, 4,
     [("lapse_dyn_factor", (0,)), ("lapse_rate", (0,)), ("pols_payer", (1,))]),
    ("the cost of insurance's floors, min(q_m max(B - F, 0), max(F, 0))", "benefit_pp",
     _nan_in_month, 1, [("charge_coi", (0,)), ("av_pp", (1,))]),
    ("the benchmark's floor, q_m max(SA - F0, 0)", "sum_assured", _nan_value, 1,
     [("av0_pp", (1,)), ("av0_pp", (2,))]),
    ("the 特別積立金's floor, r max(AV - AV0, 0)", "av0_pp", _nan_in_month, 5,
     [("special_reserve_pp", (120,)), ("special_reserve_pp", (240,))]),
    ("the uplift's floor and its ratchet, max(prev, max(AV - AV0, 0))", "av0_pp",
     _nan_in_month, 1, [("idb_pp", (1,)), ("idb_pp", (2,)), ("benefit_pp", (2,))]),
    ("the 解約控除's floor, max(s - k y, 0)", "Data.surr_charge_start",
     _nan_surr_charge_start, 1,
     [("surr_charge_rate", (0,)), ("surr_charge_rate", (119,)), ("cv_pp", (1,))]),
    ("the SINGLE death benefit, max(AV, CV)", "mva_rate", _nan_in_month, 8,
     [("benefit_pp", (1,)), ("claims", (1, "DEATH")), ("pols_death", (1,), _finite)]),
    ("the cohort's death benefit net of the advance, max(B - L, 0)", "loan_pp",
     _nan_in_month, 6, [("claims", (0, "DEATH")), ("claims", (5, "DEATH")),
                        ("pols_death", (0,), _finite)]),
    ("the cohort's surrender value net of the advance, max(CV - L, 0)", "loan_pp",
     _nan_in_month, 6, [("claims", (0, "LAPSE")), ("claims", (5, "LAPSE")),
                        ("pols_lapse", (0,), _finite)]),
]


@pytest.mark.parametrize("cap, cell, formula, s_point, calls", NAN_CAPS,
                         ids=[c[0] for c in NAN_CAPS])
def test_a_nan_that_reaches_a_cap_stays_nan(cap, cell, formula, s_point, calls):
    """A NaN that reaches a cap, a clamp or a floor stays NaN, and is not read as the bound
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).

    ``min`` and ``max`` keep their first argument unless a later one compares past it, in
    modelx and compiled alike, and no comparison with NaN holds, so with its bound first
    each cap would turn a NaN into 1.0, and each floor into 0.  The caps are written with
    the bound second, as ``FXWholeLife_JP_S`` writes them; the dynamic clamp returns a
    NaN before it clamps; and each floor takes S's operands in S's order where the value
    is a number, and the value itself where it is NaN (:data:`NAN_CAPS`).  The cell that
    feeds it is given a formula returning NaN on a model read for the test, on a point
    whose counts stay finite where a claim is asked, and every call must give the float
    NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        space, _, name = cell.rpartition(".")
        (model.Data if space == "Data" else model.Projection).cells[name].formula = formula
        p = _row(model, "twin", s_point, 0)
        lost = []
        for name, args, *want in calls:
            value = p.cells[name](*(_code(p, a) if isinstance(a, str) else a for a in args))
            if not (want[0](p, value) if want
                    else type(value) is float and math.isnan(value)):
                lost.append(f"{name}{args} = {value!r}")
        assert not lost, f"{cap} loses a NaN {cell}: {lost}"
    finally:
        _release_all(model)
        model.close()


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check's range, and 0 at every
    other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


# Each check of the five, its residual, and the formulas that make the residual NaN at the
# first and at the last month of the check's range, t = 0 to proj_len() - 1, the frame,
# over which each check reads its residual.
NAN_CHECKS = [(check, f"{check}_resid", _nan_at_the_first_month, _nan_in_the_last_month)
              for check in CHECKS]
NAN_INDEX = {
    _nan_at_the_first_month: lambda p: 0,
    _nan_in_the_last_month: lambda p: p.proj_len() - 1,
}


@pytest.mark.parametrize("check, resid, first, last", NAN_CHECKS,
                         ids=[c[0] for c in NAN_CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, first, last):
    """Each check returns False where its residual is NaN at one month of its range (USLIB
    §7.1, *Precised at M3*, item 11).

    A check is ``abs(resid) <= tolerance`` over its range, which no NaN passes, as
    ``FXWholeLife_JP_S``'s are; but no input the model accepts gives most residuals a NaN,
    so the residual's formula is replaced, on a model read for the test, by one that is NaN
    at one month and 0 at every other: the first of the check's range and then its last
    (:data:`NAN_CHECKS`), on the twin of S's SINGLE point without a target, whose frame is
    the shortest.  Then the check is the bool False each time, where with its own formula
    it is True.  A check that asked whether any residual was past its tolerance would pass
    NaN, and a loop that stopped a month short, or started one late, would pass the month
    it skips.
    """
    assert _row(sec_model, "twin", 8, 0).cells[check]() is True
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in (first, last):
            model.Projection.cells[resid].formula = formula
            key = _row_key(model, "twin", 8, 0)
            p = projection(model, key)
            assert math.isnan(p.cells[resid](NAN_INDEX[formula](p))), formula.__name__
            assert p.cells[check]() is False, formula.__name__
            _release(model, key)
    finally:
        _release_all(model)
        model.close()


def _nan_at_the_frame_s_end(t):
    """The count in force, ``pols_payer(t) + pols_if_apl(t)``, but NaN at ``t =
    proj_len()``, where every policy has left: the formula a test puts in place of
    ``pols_if``'s."""
    if t == proj_len():                                              # noqa: F821
        return float("nan")
    return pols_payer(t) + pols_if_apl(t)                            # noqa: F821


def test_the_count_check_fails_a_count_left_that_is_not_a_number():
    """The count check fails where the count left at the frame's end is NaN (USLIB-SEC-PLAN.md
    §7.1, *Precised at M3*, item 11).

    Beside its residual, ``check_pols_roll_fwd`` asks that no count is left at ``t =
    proj_len()``, which ``FXWholeLife_JP_S`` writes ``abs(pols_if(proj_len())) > tol``, a
    test a NaN passes; this model writes it so that a NaN fails it.  The residual reads the
    count carried into the month after the frame as ``pols_if_at(t + 1, "BEF_NB")``, 0
    there, so a NaN count at the end reaches that condition alone: on a model read for the
    test, ``pols_if`` NaN at ``proj_len()`` and its own sum elsewhere
    (:func:`_nan_at_the_frame_s_end`), on the twin of S's SINGLE point without a target,
    every residual is finite, every other check holds, and the count check is the bool
    False.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_end"))
    try:
        model.Projection.cells["pols_if"].formula = _nan_at_the_frame_s_end
        p = _row(model, "twin", 8, 0)
        assert math.isnan(p.pols_if(p.proj_len()))
        assert all(math.isfinite(p.check_pols_roll_fwd_resid(t)) for t in range(p.proj_len()))
        assert [p.cells[check]() for check in CHECKS] == [
            check != "check_pols_roll_fwd" for check in CHECKS]
    finally:
        _release_all(model)
        model.close()


# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN in some month): a NaN and an
# infinite expense inflation, which no refusal reads and which reach the expenses alone:
# from the valuation date's first anniversary each makes the maintenance expense NaN or
# infinite, Python's power and C's alike from a base that is not a finite number, and so
# the cash flow statement's residual and the yen ledger's NaN, inf - inf where the expense
# is infinite, and every other check holds.  Before it the power is 1, NaN to the power 0
# among them.  inflation_factor calls Python's own power only where its own is infinite
# from a finite base (OVERFLOWS): from these it carries the NaN or the infinity on, where
# without the finite-base half it would raise the float Python's power returns, which is
# no exception (USLIB-SEC-PLAN.md, *Record -- M22*; JPLIB-SEC-PLAN.md §4).  No input the
# frame accepts reaches the counts' residual, the fund's or the value's: Data refuses
# every column that feeds them not finite, and the frame every Reference.  The infinite
# inflation, the second value of the inflation whose NaN runs by default, runs on the full
# grid (J6).
NAN_INPUTS = [
    ("a NaN expense inflation", {"inflation_rate": math.nan}, 8,
     ("check_net_cf", "check_fx_ledger")),
    ("an infinite expense inflation", {"inflation_rate": math.inf}, 8,
     ("check_net_cf", "check_fx_ledger")),
]
NAN_INPUTS_FULL = frozenset({"an infinite expense inflation"})


@pytest.mark.parametrize(
    "case, refs, s_point, failing",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in NAN_INPUTS_FULL else ())
     for c in NAN_INPUTS])
def test_no_check_passes_a_residual_that_is_not_a_number(case, refs, s_point, failing):
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its range, and no comparison with NaN
    holds, so a NaN residual fails it, as ``FXWholeLife_JP_S``'s does.  Two inputs the
    frame accepts make a residual NaN (:data:`NAN_INPUTS`), a NaN and an infinite expense
    inflation, the second on the full grid, each set on a model read for the test before
    it computes anything.  On the twin of S's point, each check named there finds its
    residual NaN in some month and is the bool False; every other check, whose residual
    the input does not reach, stays the bool True, and so does every check on the shipped
    References.  :func:`test_a_check_fails_a_residual_that_is_not_a_number` holds every
    check with its residual NaN at the first and at the last month of its range.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_check"))
    shipped = mx.read_model(model_path(SEC), name=_name("nan_check_shipped"))
    try:
        for name, value in refs.items():
            setattr(model.Projection, name, value)
        p = _row(model, "twin", s_point, 0)
        q = _row(shipped, "twin", s_point, 0)
        for check in CHECKS:
            resid = f"{check}_resid"
            assert q.cells[check]() is True, check
            nan = any(math.isnan(p.cells[resid](t)) for t in range(p.proj_len()))
            assert nan == (check in failing), (case, check)
            assert p.cells[check]() is (check not in failing), (case, check)
    finally:
        _release_all(shipped)
        shipped.close()
        _release_all(model)
        model.close()


def _steep(table):
    """The charge table with the SINGLE shape's 市場価格調整 damped by 100, not 0.7."""
    at = (table["shape"] == "SINGLE") & (table["item"] == "mva_damping")
    return table.assign(value=table["value"].where(~at, 100.0))


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the table's edit, the inputs' edits, the S point and the call that meets
# it): expense inflation of 1e20 a year, past it at t = 192, (1e20)^16; and the
# 市場価格調整 on the converting target point at a rate move of -0.5 and a damping of 100,
# its base of about 0.5155 to the power -100 times the 14.9 years left at t = 1, past it.
# Python's float power raises OverflowError past the largest float, where C's pow gives an
# infinity, so each cell calls Python's own power where its is infinite from a finite base
# and power, and raises the platform's message in both engines (USLIB-SEC-PLAN.md, *Record
# -- M22*).
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, None, {}, 1,
     "inflation_factor", (192,)),
    ("a 市場価格調整 past the largest float", {}, _set("mva_delta", [3], -0.5),
     {CHARGE: _steep}, 3, "mva_rate", (1,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns S's value, the infinity FXWholeLife_JP_S's power
# gives; without that half it would raise the float Python's power returns, which is no
# exception, a TypeError in both engines.  It runs on the full grid, the NaN inflation of
# NAN_INPUTS holding the half by default (J6).
INFINITE_BASES = [
    ("expense inflation at infinity", {"inflation_rate": math.inf}, None, {}, 1,
     "inflation_factor", (192,)),
]


@pytest.mark.parametrize(
    "case, refs, edit, edits, s_point, cell, args",
    [*[pytest.param(*c, id=c[0]) for c in OVERFLOWS],
     *[pytest.param(*c, id=c[0], marks=FULL_ONLY) for c in INFINITE_BASES]])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, refs, edit,
                                                                 edits, s_point, cell, args):
    """Each power an accepted input pushes past the largest float raises what
    ``FXWholeLife_JP_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call (:data:`OVERFLOWS`), the S point's row and inputs edited alike.
    From its C step on, the compiled refusal test holds the compiled model, whose C power
    gives an infinity there, to the same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return, ``FXWholeLife_JP_S``'s values on the twin, the infinity
    its power gives and a report whose every column is S's to T1's 1e-9 over the months of
    cover, which are the frame's, each infinity and NaN in S's place: from the first
    anniversary the expenses are infinite in each month a policy is in force, and NaN,
    infinity times no policy, in each month none is, the eleven after the terminal age's
    first.  On the full grid; the NaN inflation of :data:`NAN_INPUTS` holds the
    finite-base half by default.
    """
    s_table = (edit or (lambda t: t))(_s_table())
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_table,
                                  edits=dict(edits)), name=_name("overflow_s"))
    sec = _read_edited(tmp_path / "sec", edit or (lambda t: t), edits)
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
        expenses = sec_report["expenses"].to_numpy(dtype=float)[12:]
        held = sec_report["pols_if"].to_numpy(dtype=float)[12:] > 0.0
        assert held.any() and not held.all(), held
        assert np.isinf(expenses[held]).all() and np.isnan(expenses[~held]).all()
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# An extract, the runner and the docstrings


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, keyed_reports,
                                                                 tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed, every point projects what the committed table projects,
    in ``result_cf`` and ``result_pols``, to 1e-12, and ``run_sec.py``, run beside that
    extract, prints the point without saying where it came from.  On every shipped row in
    force ``source_mth`` equals ``duration_mth``, so a formula that read the one for the
    other would pass every test that leaves ``duration_mth`` as generated.  And a refusal
    names the extract's label.  The default run compares :data:`KEYED_POINTS` and runs the
    runner and the moved row, and the full grid compares the other committed points.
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
        for key, base_key, label in zip(point_keys(model), point_keys(sec_model),
                                        _committed().index):
            if not _on_grid(grid, label, KEYED_POINTS):
                continue
            mine = projection(model, key)
            for report in REPORTS:
                assert frame_mismatches(
                    _committed_report(sec_model, keyed_reports, label, report),
                    mine.cells[report](), rtol=1e-12, atol=1e-12) == [], (key, report)
            _release(model, key)
            _release_held(sec_model, base_key)
    finally:
        _release_all(model)
        model.close()
    if grid != "core":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "FXWL-JP-0006-M5"][0]
    out = _run_sec(runner, str(label))
    p = _row(sec_model, "derived", 6, 5)
    assert out.splitlines()[:2] == [
        f"model point {label}: FXWL-JP-0006-M5 - {APL_POINT}",
        f"at the valuation date: {_standing(p)}"]
    last = extract.index[extract["policy_id"] == "FXWL-JP-0008-M396"][0]
    moved = _set("duration_mth", [last], 408)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused_exactly(_point(model, last).result_cf,
                         f"point_id {last}: duration_mth 408 is at or past the end of "
                         f"cover, policy month 408")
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
    paths = pd.read_csv(model_path(SEC).parent / PATHS)
    return {TABLE: (_committed(), MALFORMED),
            PATHS: (paths, [(case, edit, message)
                            for case, file, edit, _, message, _ in UNREADABLE
                            if file == PATHS])}


def _page_folder(tmp_path, tables, drop):
    """A copy of the product directory whose own tables are the committed ones of
    ``tables`` without the columns ``drop`` names, ``{file: [column]}``, ``run_sec.py``
    beside the model; its SEC folder."""
    reduced = {file: table.drop(columns=drop.get(file, []))
               for file, (table, _) in tables.items()}
    folder = _sec_inputs(tmp_path, reduced[TABLE], edits={PATHS: reduced[PATHS]})
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own tables that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name, :data:`MALFORMED`'s for the
    model point table and :data:`UNREADABLE`'s of the paths for the paths, each case's edit
    taking its column out of the committed file.  They are the columns the page names, table
    by table, in the file's order, and each count word of a list numbers the names after it
    there.  No formula of the model, the checks' among them, names one of them as a string
    constant, and ``run_sec.py`` names, of them, those the page says its report reads and no
    other, the page saying of each once whether the report reads it.  Read on the committed
    tables without every column the page names, the model answers every ``Data`` cell that
    takes no argument and projects its first point in force.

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


def _loan_refusal(model, label):
    """The APL bound's whole message on the extract's ``label``, the advance at $6,000."""
    return (f"point_id {label}: the 自動振替貸付 advance per policy, 6000.0, is above the "
            f"premiums due from policy month 2 to 9, each advanced and compounded at "
            f"apl_int_rate_max, 0.08, which come to {_apl_most(model, label)}")


# The labels of the extract, each the label of a committed point of each kind of refusal
# the frame makes on a table Data reads, as (case, the extract's edit, the References set,
# the committed point the edit is made on, the message, the label in it put as {label}, or
# None where the test reads it off the model).  Each names the extract's label.
REFUSALS_BY_LABEL = [
    ("past its cover", lambda t, label: _set("duration_mth", [label], 408)(t), {}, 27,
     "point_id {label}: duration_mth 408 is at or past the end of cover, policy month 408"),
    ("an issue age the contract does not write",
     lambda t, label: _set("issue_age", [label], 81)(t), {}, 9,
     "point_id {label}: the issue age, 81, is outside issue_age_min_level to "
     "issue_age_max_level, 6 to 80, on the LEVEL shape"),
    ("a terminal age past omega_age_max", lambda t, label: t, {"omega_age_max": 112}, 13,
     "point_id {label}: the terminal age for sex F, 113, is above omega_age_max, 112"),
    ("a Reference off its domain", lambda t, label: t, {"apl_int_rate": 0.09}, 16,
     "point_id {label}: apl_int_rate must be a number from 0 to apl_int_rate_max, 0.08, "
     "not 0.09"),
    ("a history the contract does not give",
     lambda t, label: _set("loan_pp_init", [label], 6000.0)(t), {}, 16, None),
    ("a path that opens after the valuation date",
     lambda t, label: _set("fx_path_id", [label], f"{_FX_WHOLE_LIFE_PATH}-F13")(t), {}, 18,
     f"point_id {{label}}: {PATHS}'s path {_FX_WHOLE_LIFE_PATH}-F13 starts at month 13, "
     f"after the point's first month on the books, 0"),
    ("a bound not whole", lambda t, label: t, {"issue_age_min_level": math.nan}, 9,
     "point_id {label}: issue_age_min_level must be a whole number of years, not nan"),
]


@pytest.mark.parametrize("case, edit, refs, point, message", REFUSALS_BY_LABEL,
                         ids=[c[0] for c in REFUSALS_BY_LABEL])
def test_each_refusal_of_the_frame_names_a_point_by_its_label(tmp_path, case, edit, refs,
                                                              point, message):
    """Each kind of refusal ``proj_len()`` makes names the point by its label, not its
    position (:data:`REFUSALS_BY_LABEL`).

    On the extract labelled otherwise than by position (:func:`_extract`), the committed
    point is edited under its extract label, or the References set, and its reports are
    refused naming that label, by the whole message: a point past its cover, one the
    contract does not issue, one whose terminal age is past the bound, one under a
    Reference off its domain, one whose history the contract does not give, one whose path
    opens after the valuation date, and one under a bound that is not whole.  A label read
    as a position, or a position read as a label, names another point or none.
    """
    extract = _extract()
    label = EXTRACT_LABELS[list(_committed().index).index(point)]
    model = mx.read_model(_sec_inputs(tmp_path, edit(extract, label)), name=_name("labels"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, label)
        want = _loan_refusal(model, label) if message is None else message.format(
            label=label)
        _refused_exactly(p.result_cf, want)
    finally:
        _release_all(model)
        model.close()


# Each input read out of order, as (case, the edit, the inputs' edits): the model point
# table's rows reversed and its columns, the mortality table's rows with each sex's ages
# descending, the lapse table's years reversed, the charge table's items reversed and the
# FX paths' rows reversed, each path's months descending.  Every reader reads by key, never
# by position.
OUT_OF_ORDER = [
    ("the model point rows reversed", lambda t: t.iloc[::-1], {}),
    ("the model point columns reversed", lambda t: t[t.columns[::-1]], {}),
    ("the mortality ages descending", lambda t: t,
     {MORT: lambda t: t.sort_values(["sex", "age"], ascending=[True, False])
      .reset_index(drop=True)}),
    ("the lapse years reversed", lambda t: t,
     {LAPSE: lambda t: t.iloc[::-1].reset_index(drop=True)}),
    ("the charge items reversed", lambda t: t,
     {CHARGE: lambda t: t.iloc[::-1].reset_index(drop=True)}),
    ("the path months descending", lambda t: t,
     {PATHS: lambda t: t.iloc[::-1].reset_index(drop=True)}),
]

# Every input read out of order at once, in one model, which the default run takes in
# place of the six (J6): each reader still reads its table out of order by default, at
# the cost of one model's read, and the full grid reads each input alone as well, which
# names the reader a failure is in (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*,
# the cuts that keep every kind taken first).  No two cases edit the same input.
EVERY_INPUT = ("every input out of order at once", _then(*(c[1] for c in OUT_OF_ORDER)),
               {name: e for _, _, edits in OUT_OF_ORDER for name, e in edits.items()})
assert len(EVERY_INPUT[2]) == sum(len(c[2]) for c in OUT_OF_ORDER)


@pytest.mark.parametrize(
    "case, edit, edits",
    [pytest.param(*EVERY_INPUT, id=EVERY_INPUT[0])]
    + [pytest.param(*c, id=c[0], marks=FULL_ONLY) for c in OUT_OF_ORDER])
def test_each_input_read_out_of_order_reads_the_same(keyed_reports, tmp_path, case, edit,
                                                     edits):
    """Each input table, written in another order, projects what the committed tables
    project, exactly (:data:`OUT_OF_ORDER`).

    An extract or an assumption table written by another tool need not keep the shipped
    order: the model point rows in another order, its columns, the mortality table's ages,
    the lapse table's years, the charge table's items, the FX paths' months.  Every reader
    reads by key, the paths in the order of their months, so every committed point
    projects what it projects on the shipped tables, in every report, exactly, and is
    found under its own label: :data:`KEYED_POINTS`, the APL point at 5 and the path point
    issued 13 months on.  By default every input is read out of order at once, in one
    model (:data:`EVERY_INPUT`); the full grid reads each alone as well.
    """
    model = _read_edited(tmp_path, edit, edits)
    try:
        assert sorted(model.Data.model_point_table().index) == list(_committed().index)
        for point_id in KEYED_POINTS:
            for report in REPORTS:
                assert frame_mismatches(keyed_reports[point_id, report],
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
            _release(model, _key(model, point_id))
    finally:
        _release_all(model)
        model.close()


# The converting target point issued at the valuation date at a target of 80% of the yen
# it paid, with no dead zone, in both models: its value meets the 目標額 at the start of
# month 1, so that it converts at the end of month 0, the month its premium is paid, and
# net_cf(0) takes its claims and its conversion off a premium.  There their order shows:
# S's, the claims first, gives $6,052.537604119323, the conversion first $6,052.537604119321.
# A conversion the shipped References allow falls past the dead zone's twelve months, and
# the SINGLE shape's premium is paid in policy month 0, so on S's points the two orders are
# one float operation, the negated sum of the claims and the conversion.
ORDER_TARGET = 0.8


def test_the_cash_flow_takes_s_terms_in_s_order_where_their_order_shows(tmp_path):
    """Where the order of ``net_cf``'s terms shows, this model is ``FXWholeLife_JP_S``
    bit for bit (JPLIB-SEC-PLAN.md §4, *Decided at the review of M6*; *Record — M5*, its
    order test).

    T1 compares every cell to 1e-9, which a sum's order, a last bit, passes unless a
    residual near 0 shows it, and on S's points the order of ``net_cf``'s terms shows
    nowhere: the conversion is the one term that can meet another out of order, and on
    every shipped point it falls in a month without a premium, where every order is one
    float operation.  A target met in the first month puts it beside the premium
    (:data:`ORDER_TARGET`): the twin of S's converting point at a target of 80%, with no
    dead zone, set in S as S holds it, an int.  There the claims first and the conversion
    first part in the last bit of ``net_cf(0)``, which the test asserts of S's own terms,
    and every cell S caches over its frame is this model's at rtol 0 and atol 0.
    """
    twin = _label(_committed(), "twin", 3, 0)
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_set("target_g", [3], ORDER_TARGET)(_s_table()))
    sec_folder = _sec_inputs(tmp_path / "sec",
                             _set("target_g", [twin], ORDER_TARGET)(_committed()))
    s = mx.read_model(s_folder, name=_name("order_s"))
    sec = mx.read_model(sec_folder, name=_name("order"))
    try:
        s.Projection.target_dead_zone_mths = 0
        sec.Projection.target_dead_zone_mths = 0.0
        sp, ep = s.Projection[3], _point(sec, twin)
        assert sp.target_month() == ep.target_month() == 1
        prem, claims, conv, *rest = (sp.cells[name](0) for name in (
            "premiums", "claims", "conversions", "claim_expenses", "expenses",
            "commissions"))
        assert prem > 0.0 and claims > 0.0 and conv > 0.0
        theirs, other = prem - claims - conv, prem - conv - claims
        for term in rest:
            theirs, other = theirs - term, other - term
        assert sp.net_cf(0) == theirs != other
        sweep(sp)
        assert _mismatches(sp, ep, exempt=TWIN_EXEMPT_DEFAULT | SPEC.exempt,
                           rtol=0.0, atol=0.0) == []
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    line = (f"in force {d} months: policy year {p.policy_year(0)}, attained age {p.age(0)}, "
            f"{p.pols_if(0):.6f} in force, {p.policy_count():.6f} paying")
    return line + (f", {p.pols_if_apl_init():.6f} on the APL" if p.apl_on() else "")


# What run_sec.py says of the product of each point the runner test prints, whole: the
# anchor cell, the APL point, the converting target point and the path point.
ANCHOR = ("gaika-date shushin hoken (USD whole life), LEVEL shape, insured M40, cover "
          "100,000 USD, premium 239.60 USD a month for 240 months, credited 3.00% over a "
          "floor of 3.00%, ratcheted death benefit uplift over the benchmark fund, premium "
          "and benefits in yen")
APL_POINT = ("gaika-date shushin hoken (USD whole life), LEVEL shape, insured M45, cover "
             "200,000 USD, premium 560.00 USD a month for 240 months, credited 3.00% over a "
             "floor of 3.00%, low surrender value, ratcheted death benefit uplift over the "
             "benchmark fund, APL, premium and benefits in yen")
TARGET_POINT = ("gaika-date shushin hoken (USD whole life), SINGLE shape, insured M60, cover "
                "100,000 USD, single premium 100,000.00 USD, credited 4.72% over a floor of "
                "0.01%, 15-year rate period, converts at a target of 110% of the yen paid, "
                "premium and benefits in yen")
PATH_POINT = ("gaika-date shushin hoken (USD whole life), LEVEL shape, insured M35, cover "
              "100,000 USD, premium 180.00 USD a month for 300 months, credited 4.00% over "
              "a floor of 3.00%, death benefit uplift over the prospective reserve, FX path "
              "strengthening-F13, mortality 120% of the table, premium and benefits in yen")


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, tmp_path, grid):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 15, the APL point restated
    at S's month 5, with its cohort and its advance carried; point 22, the converting
    target point the month before its hit, with its fund, its benchmark and the yen it
    paid; and point 28, the path point to be issued 13 months on: each with the lines that
    say where its row came from and where it stands, which only the committed table's
    generator columns can say.  And the block: a line for each point, in table order, its
    first twelve rows, which must be the points' frames summed row by row, as this test
    sums them, and those frames summed into projection years, each year's count the one
    in force in its first month.  Nothing else runs the runner on the committed table.
    The default run takes point 15 and the block of :data:`BLOCK_POINTS`, run beside a copy
    of the table holding them alone, and the full grid the anchor cell, points 22 and 28
    and the committed table's block, its 28 points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    apl = _row(sec_model, "derived", 6, 5)
    target = _row(sec_model, "derived", 3, 51)
    cases = (
        ("core", apl, [
            f"model point 15: FXWL-JP-0006-M5 (S's FXWL-JP-0006 at its month 5) - "
            f"{APL_POINT}",
            f"at the valuation date: {_standing(apl)}",
            "proj_len = 775 months from the valuation date (t = 0..774); cover ends at "
            "policy month 780",
            f"in force at t = 0: fund {apl.av_pp_init():,.2f} USD a policy, benchmark "
            f"{apl.av0_pp_init():,.2f}, uplift of the month before "
            f"{apl.idb_pp_init():,.2f}",
            f"APL at t = 0: {apl.pols_if_apl_init():.6f} on the APL, advance "
            f"{apl.loan_pp_init():,.2f} USD a policy"]),
        ("full", target, [
            f"model point 22: FXWL-JP-0003-M51 (S's FXWL-JP-0003 at its month 51) - "
            f"{TARGET_POINT}",
            f"at the valuation date: {_standing(target)}",
            "proj_len = 549 months from the valuation date (t = 0..548); cover ends at "
            "policy month 600",
            f"in force at t = 0: fund {target.av_pp_init():,.2f} USD a policy, benchmark "
            f"{target.av0_pp_init():,.2f}, yen paid at issue "
            f"{target.premium_jpy0_init():,.0f} JPY"]),
        ("full", _row(sec_model, "future", 7, -13), [
            f"model point 28: FXWL-JP-0007-F13 (S's FXWL-JP-0007, issued 13 months on) - "
            f"{PATH_POINT}",
            "at the valuation date: to be issued at t = 13, 13 months after the valuation "
            "date",
            "proj_len = 913 months from the valuation date (t = 0..912); cover ends at "
            "policy month 900"]))
    for on, p, lines in cases:
        if on != grid:
            continue
        point_id = int(lines[0].split(":")[0].split()[-1])
        assert p.model_point()["policy_id"] == sec_model.Data.model_point_table().at[
            point_id, "policy_id"]
        assert _run_sec(runner, str(point_id)).splitlines()[:len(lines)] == lines, point_id
    labels = list(sec_model.Data.model_point_table().index)
    if grid == "full":
        _runs_the_anchor_cell(runner, sec_model)
    else:
        labels = list(BLOCK_POINTS)
        folder = _sec_inputs(tmp_path, _committed().loc[labels])
        runner = folder.parent / "run_sec.py"
        shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [_point(sec_model, label) for label in labels]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<17} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(labels, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", [block.at[12 * (y - 1), "pols_if"] for y in annual.index])
    assert annual.head(12).round(2).to_string() in out
    for label in labels:
        _release(sec_model, _key(sec_model, label))


def _runs_the_anchor_cell(runner, sec_model):
    """``run_sec.py`` with no argument prints the anchor cell, its first lines and its
    first twelve rows of cash flows and counts."""
    out = _run_sec(runner)
    assert out.splitlines()[:3] == [
        f"model point 1: FXWL-JP-0001 (S's FXWL-JP-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 840 months from the valuation date (t = 0..839); cover ends at policy "
        "month 840"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out


# run_sec.py run as though it sat at /m/products/fx_whole_life, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/fx_whole_life/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library.

    The runner is Endowment_JP_SEC's as it stands, ``--cython``, ``--build`` and
    ``_tool()`` included, so that the C step changed nothing in it.  ``--cython`` builds
    with the ``build_sec_cy.py`` the library carries at its root, beside ``products/``, so
    that lifelib and every ``lifelib.create()`` copy of the library build as the source
    repository does; at stage E it stopped there with the tool's message that the model had
    no ``sample_sec.py``, and from the C step on it builds and runs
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


# The committed points whose frames the groupby test sums by default: the shortest of each
# kind, among which a plain running sum is not pandas' groupby sum.
SUMMED = (8, 10, 12, 20, 24, 25, 26, 27)


@pytest.mark.parametrize("grid", GRIDS)
def test_the_runner_sums_the_block_as_groupby_does(sec_model, grid):
    """``run_sec.py``'s running sum of the block is pandas' ``groupby`` sum, bit for bit.

    A block run keeps one point's frame at a time, so it sums the frames as it goes,
    compensated, with ``add``, so that the block is the frames concatenated and summed by
    ``t``, as a runner that kept every point would, to the last bit.  The printed block, to
    two decimals, cannot show a last bit, so ``add`` itself is read from the runner, which
    runs the model when imported, and run here on the committed points' frames: those of
    :data:`SUMMED` by default, and all 28 with the full grid.  A plain running sum differs
    from ``groupby``'s on them, so the comparison can fail.
    """
    tree = ast.parse((model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8"))
    found = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name == "add"]
    assert len(found) == 1
    space = {}
    exec(compile(ast.Module(found, []), "run_sec.py", "exec"), space)
    frames = []
    for key, label in zip(point_keys(sec_model), _committed().index):
        if grid == "full" or label in SUMMED:
            frames.append(projection(sec_model, key).result_cf())
            _release(sec_model, key)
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


def _padded(line):
    """``line`` with a NUL after each wide character, so that a character's index is its
    column on the page.

    docutils reads a table's columns on the page, where a wide character, 特別積立金's
    each, takes two, and pads each such character before it slices a row by its rule's
    spans; the symbol map's first column holds some.
    """
    return "".join(ch + "\0" if unicodedata.east_asian_width(ch) in "WF" else ch
                   for ch in line)


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans, on the page
    (:func:`_padded`).  A name is an identifier outside the parentheses of the column,
    ``pols_if_at`` of ``pols_if_at(t, timing)``; a cell of two names maps both.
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


# What only FXWholeLife_JP_S's docstrings may say: a reference into its Spaces, which the
# SEC pages would link to the wrong model; and its clock, t counting policy months from
# issue, t = 0 the month beginning at issue, the policy year 1 + t // 12 and the attained
# age the issue age plus t // 12.
STALE = re.compile(r"~\.FXWholeLife_JP_S\.|``t`` counts \*\*policy months\*\*"
                   r"|``t = 0`` is the month beginning at issue|t // 12 \+ 1"
                   r"|issue_age\(\) \+ t // 12|policy month t\b")


def test_the_docstrings_describe_the_valuation_clock(sec_model):
    """The docstrings say what this model is, and none says what only FXWholeLife_JP_S is.

    Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so that a
    phrase split across a line break still matches.  The Projection docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table and the paths, the APL
    cohort's opening count and the 自動振替貸付.  The symbol map in it maps every cell
    running in force adds, which are exactly the cells ``FXWholeLife_JP_S`` lacks, and
    names nothing the model lacks: every name in it is a cell or a Reference.  No row of
    a simple table in any docstring puts text between two of its columns
    (:func:`_table_overruns`), which would drop the table from the rendered page.  And no
    docstring says what :data:`STALE` matches.  S's cells are read off a model just read,
    which nothing evaluates.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, PATHS,
                   "pols_if_apl_init", "自動振替貸付"):
        assert phrase in flat["Projection"], phrase
    for phrase in ("valuation date", "US dollars", TABLE, PATHS):
        assert phrase in flat["model"], phrase
    s = mx.read_model(model_path(TWIN), name=_name("s_cells"))
    try:
        s_cells = set(s.Projection.cells)
    finally:
        _release_all(s)
        s.close()
    assert set(NEW_CELLS) == set(sec_model.Projection.cells) - s_cells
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
    assert not stale, f"docstrings that describe FXWholeLife_JP_S: {stale}"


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


def test_the_sec_model_reads_the_s_tables_in_place(sec_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's with
    ``model_point_file`` changed, to ``model_point_table_sec.csv``, and ``fx_path_file``,
    to ``fx_path_sec.csv``, the paths on the valuation clock: an edit to a table reaches
    both models, and the two can never drift apart.  S is read for it, and nothing of it
    evaluated but ``input_dir()``.
    """
    s = mx.read_model(model_path(TWIN), name=_name("s_tables"))
    try:
        assert sec_model.Data.input_dir() == s.Data.input_dir()
        files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
    finally:
        _release_all(s)
        s.close()
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE, "fx_path_file": PATHS}


# ---------------------------------------------------------------------------
# The C step's representation (JPLIB-SEC-PLAN.md §6.5, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8): the mortality
# table by sex and age, the lapse table by shape and policy year, each charge item a vector
# by shape and the 低解約返戻金 steps an array by shape and years, and the FX paths by path
# and month; a timing and a kind are int codes, and the claims' total is a code of its own
# (R9, R12); and the one sum FXWholeLife_JP_S takes with Python's sum, the roll-forward
# check's total of the frame's exits, is written out as the loop sum runs.  These tests
# hold the representation in modelx, with no compiler, in seconds: the compiled section
# after the fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_jp.py's SUM_COMPENSATES reads
# it.  The exits' total adds its terms as FXWholeLife_JP_S's sum() does, written out, so it
# is S's bits only where sum() compensates.  Python 3.11's sum() adds left to right, and
# there S's total parts from this on some points: the total's bit test holds the rest and
# skips the bits there, with this reason.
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


def _neumaier(terms, guard=True):
    """``terms`` summed as Python's ``sum`` adds floats from 3.12, written out in Python,
    so that it is that sum on any interpreter: from ``0``, each addition's error carried
    and added back at the end where it is a finite number other than zero.  Without its
    ``guard``, the error is added back wherever it is not zero, finite or not, as a loop
    without the test of its finiteness adds it."""
    total, c = 0, 0.0
    for x in terms:
        u = total + x
        if abs(total) >= abs(x):
            c += (total - u) + x
        else:
            c += (x - u) + total
        total = u
    if c != 0.0 and (math.isfinite(c) or not guard):
        total += c
    return float(total)


def _plain(terms):
    """``terms`` added left to right from ``0``, as Python 3.11's ``sum`` adds them."""
    total = 0
    for x in terms:
        total = total + x
    return float(total)


@pytest.mark.parametrize("grid", GRIDS)
def test_the_all_total_is_s_total_bit_for_bit(sec_model, grid):
    """``claims(t, ALL)`` is ``FXWholeLife_JP_S``'s ``claims(t)``, to the last bit, on every
    Python.

    S totals its two kinds as ``claims(t, "DEATH") + claims(t, "LAPSE")``, one addition
    and no ``sum``, its ``kind`` defaulted to ``None``, which compiles as a keyword the
    typing guard refuses: so the total is the code ``ALL``, the same addition, ``DEATH``
    first, which is S's float on any Python.  On every committed point, in every month of
    the frame and the month after it, the kinds non-zero together are counted, and none,
    one and two must each occur, so that the count is no vacuous one; and the total is
    compared by ``float.hex`` with the row's own two kinds so added.  Then, on every twin
    of S's points, in every month of its frame, the total is compared with S's
    ``claims(t)`` itself, by ``float.hex``.  T1 compares the totals to 1e-9; this compares
    their bits.  The default run takes :data:`CORE_POINTS` and the anchor cell's twin,
    and the full grid the other committed points and twins.
    """
    found, counts = [], {0: 0, 1: 0, 2: 0}
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        if not _on_grid(grid, label):
            continue
        p = projection(sec_model, key)
        total, death, lapse = (_code(p, kind) for kind in ("ALL", "DEATH", "LAPSE"))
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, death), p.claims(t, lapse)]
            counts[sum(v != 0.0 for v in values)] += 1
            got, want = p.claims(t, total), values[0] + values[1]
            if got.hex() != want.hex():
                found.append(f"point {label}, t = {t}: {got!r}, the kinds {want!r}")
        _release(sec_model, key)
    assert counts[0] and counts[1] and counts[2], counts
    assert not found, found[:10]
    s = mx.read_model(model_path(TWIN), name=_name("all_s"))
    bits, compared = [], 0
    try:
        table = sec_model.Data.model_point_table()
        anchor = (_label(table, "twin", 1, 0),)
        for point in S_POINTS:
            label = _label(table, "twin", point, 0)
            if not _on_grid(grid, label, core=anchor):
                continue
            sp, p = _point(s, point), _point(sec_model, label)
            total = _code(p, "ALL")
            for t in range(p.proj_len()):
                want, got = sp.claims(t), p.claims(t, total)
                compared += 1
                if got.hex() != float(want).hex():
                    bits.append(f"point {point}, t = {t}: {got!r}, S {want!r}")
            _release(sec_model, _key(sec_model, label))
    finally:
        _release_all(s)
        s.close()
    assert compared and not bits, bits[:10]


# The months' exits where their order shows, set as the deaths of the first four months of
# the anchor cell's twin, no surrender and no target in any month: 1, 2**-53, 2**-106 and
# 2**-106, which a compensated sum in S's order, from month 0, carries to 1.0, and in the
# reverse order to 1 + 2**-52.  The two formulas are set in place of pols_death and of
# pols_lapse and pols_target on a model read for the purpose.
ORDER_EXITS = (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)


def _order_deaths(t):
    return (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)[t] if 0 <= t < 4 else 0.0


def _no_exits(t):
    return 0.0


# The edges of the exits' total's loop, as (column, value), each set on every committed
# point: the count at the largest float, where the total overflows to inf and the error
# the loop carries is not finite, so that its test of the error's finiteness decides the
# total, NaN without it; and a mortality factor of 0.9, where the terminal age's rate is
# below 1 and the frame's last month holds an exit, so that a loop a month short parts.
# The default run takes the anchor cell's twin, which meets both, and the full grid every
# committed point.
EXIT_EDGES = (("policy_count", sys.float_info.max), ("mort_adj", 0.9))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_exit_total_is_s_sum_bit_for_bit(sec_model, grid, tmp_path):
    """``pols_exit_total()`` is the total ``FXWholeLife_JP_S``'s ``check_pols_roll_fwd``
    takes with ``sum``, to the last bit.

    S totals the frame's exits, ``sum(pols_death(t) + pols_lapse(t) + pols_target(t) for
    t in range(proj_len()))``, with Python's ``sum``, which compensates from Python 3.12,
    Neumaier's improvement of Kahan's summation, and adds left to right on 3.11.  A
    compiled cell cannot call ``sum``, so ``pols_exit_total`` is that loop written out,
    and nothing else sees it: T1 compares to 1e-9, the check compares the total with the
    count on the books at ``roll_fwd_tol``, the fingerprint covers the reports alone, and
    C4 compares two engines that run the same loop.

    First, what rests on no ``sum``: on every committed point the total is
    :func:`_neumaier` of the point's own exits month by month in ``t`` order, by
    ``float.hex``, that sum written out in Python, which no interpreter's ``sum`` decides;
    and the same exits added left to right (:func:`_plain`) must part from it on some
    point, so that the comparison can fail.  On a model whose exits are
    :data:`ORDER_EXITS`, where a compensated sum in the reverse order parts from one in
    S's, the total must be the sum in S's order, 1.0, which a loop over the months in
    another order fails.  And at the edges of the loop (:data:`EXIT_EDGES`), each set on
    every committed point, the total must be :func:`_neumaier` of its exits too: at the
    count at the largest float some point's total must be inf, by ``float.hex``, where
    the error carried is not finite and the sum without its guard parts from it, NaN; and
    at a mortality factor of 0.9 some point's must part from its exits less the frame's
    last month.  Then, where ``sum()`` adds left to right, on Python 3.11
    (:data:`SUM_COMPENSATES`), S's totals are plain and the bits skip, naming Python 3.11
    (:data:`SUM_311`).  Elsewhere each total at the edges must be ``sum`` of its exits,
    and, on every twin of S's points, the total must be S's own ``sum`` of S's exits, by
    ``float.hex``.  The default run takes :data:`CORE_POINTS` and the anchor cell's twin,
    and the edges on the twin alone, and the full grid the other committed points and
    twins.
    """
    found, apart, points = [], 0, 0
    table = sec_model.Data.model_point_table()
    for key, label in zip(point_keys(sec_model), table.index):
        if not _on_grid(grid, label):
            continue
        p = projection(sec_model, key)
        terms = [p.pols_death(t) + p.pols_lapse(t) + p.pols_target(t)
                 for t in range(p.proj_len())]
        want, got = _neumaier(terms), p.pols_exit_total()
        if got.hex() != want.hex():
            found.append(f"point {label}: {got!r}, the exits compensated {want!r}")
        apart += _plain(terms) != want
        points += 1
        _release(sec_model, key)
    assert points and not found, found[:10]
    assert apart, f"on no point of the {grid} grid do the exits added left to right part"
    assert _neumaier(ORDER_EXITS) == 1.0 != _neumaier(ORDER_EXITS[::-1]) == 1.0 + 2.0 ** -52
    model = mx.read_model(model_path(SEC), name=_name("exit_order"))
    try:
        model.Projection.cells["pols_death"].formula = _order_deaths
        for name in ("pols_lapse", "pols_target"):
            model.Projection.cells[name].formula = _no_exits
        p = _row(model, "twin", 1, 0)
        terms = [p.pols_death(t) + p.pols_lapse(t) + p.pols_target(t)
                 for t in range(p.proj_len())]
        assert terms[:4] == list(ORDER_EXITS) and not any(terms[4:]), terms[:6]
        assert p.pols_exit_total().hex() == (1.0).hex(), p.pols_exit_total()
    finally:
        _release_all(model)
        model.close()
    edges, found, anchor = [], [], (_label(table, "twin", 1, 0),)
    for column, value in EXIT_EDGES:
        model = _read_edited(tmp_path / column, _set(column, list(table.index), value))
        try:
            for key, label in zip(point_keys(model), table.index):
                if not _on_grid(grid, label, core=anchor):
                    continue
                p = projection(model, key)
                terms = [p.pols_death(t) + p.pols_lapse(t) + p.pols_target(t)
                         for t in range(p.proj_len())]
                got = p.pols_exit_total()
                if got.hex() != _neumaier(terms).hex():
                    found.append(f"{column} {value!r}, point {label}: {got!r}, the exits "
                                 f"compensated {_neumaier(terms)!r}")
                edges.append((column, label, terms, got))
                _release(model, key)
        finally:
            _release_all(model)
            model.close()
    assert edges and not found, found[:10]
    assert any(column == "policy_count" and got.hex() == math.inf.hex()
               and _neumaier(terms, guard=False).hex() != got.hex()
               for column, _, terms, got in edges), "no total at the largest count is inf"
    assert any(column == "mort_adj" and _neumaier(terms[:-1]).hex() != got.hex()
               for column, _, terms, got in edges), "no exit in a frame's last month"
    _hold_the_sums_bits()
    found = [f"{column}, point {label}: {got!r}, sum {sum(terms)!r}"
             for column, label, terms, got in edges if float(sum(terms)).hex() != got.hex()]
    assert not found, found[:10]
    s = mx.read_model(model_path(TWIN), name=_name("exit_s"))
    bits, compared = [], 0
    try:
        anchor = (_label(table, "twin", 1, 0),)
        for point in S_POINTS:
            label = _label(table, "twin", point, 0)
            if not _on_grid(grid, label, core=anchor):
                continue
            sp, p = _point(s, point), _point(sec_model, label)
            want = sum(sp.pols_death(t) + sp.pols_lapse(t) + sp.pols_target(t)
                       for t in range(sp.proj_len()))
            compared += 1
            if p.pols_exit_total().hex() != float(want).hex():
                bits.append(f"point {point}: {p.pols_exit_total()!r}, S {want!r}")
            _release(sec_model, _key(sec_model, label))
    finally:
        _release_all(s)
        s.close()
    assert compared and not bits, bits


# The text columns Data decodes and the flags it reads as 0 or 1, each with the S cell that
# reads it, and the SEC cells that read the decode: each label returns its column, as S's
# does, and each decode is S's reading of it.  Every value each column can hold is held by
# some twin of S's eight points, which the decode test asserts.
DECODED_COLUMNS = {
    "shape": ("LEVEL", "SINGLE"), "sex": ("M", "F"), "idb_basis": ("fund", "prospective"),
    "target_action": ("convert", "surrender", "none"), "currency": ("USD",),
    **{flag: (False, True) for flag in ("low_cv", "idb_ratchet", "target_on", "dyn_lapse",
                                        "apl_on", "yen_in", "yen_out", "fx_path")}}
DECODES = {
    "shape_code": lambda s: ("LEVEL", "SINGLE").index(s.shape()),
    "is_single": lambda s: s.shape() == "SINGLE",
    "sex_code": lambda s: ("M", "F").index(s.sex()),
    "is_prospective": lambda s: s.idb_basis() == "prospective",
    "is_convert": lambda s: s.target_action() == "convert",
    "is_surrender": lambda s: s.target_action() == "surrender"}


def test_every_decode_is_fxwholelife_jp_s_own_on_every_value():
    """``Data`` decodes every value a column can hold as ``FXWholeLife_JP_S``'s cells read
    it, and turns each table into arrays that hold S's numbers at every key.

    On the twin of each of S's eight points, issued at the valuation date, every cell of
    :data:`DECODED_COLUMNS` agrees with S's exactly, in value and in type: each label is
    ``str`` and is S's value of its column, so that it raises on no table ``Data`` accepts
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*), ``Data`` holding each column to
    its codes, and each flag is S's ``bool``; each decode of :data:`DECODES` is S's reading
    of the text, a row as an ``int`` and a flag as a ``bool``; and every value of every
    column is held by some twin, so that each comparison is made at every value.  On a
    twin on the FX path, :func:`fx_path_code` is the row of ``Data.fx_path_array`` that
    holds S's path, policy year ``y`` from month ``12 (y - 1)``, at every month of the
    array's width, and on every other point it is -1, a path no point reads.

    And the arrays, at every key S's tables hold: the mortality table's row of each sex at
    every age from the table's first to the sex's terminal age, S's ``omega_age()``,
    which its element of ``Data.mort_age_omega`` is, at the age less the first; the lapse
    table's row of each shape at every policy year; each charge vector's element of each
    shape, S's ``charge_param`` of the item, and the 低解約返戻金 array's of each shape at
    one to three years and from four, S's ``low_cv_%d`` and ``low_cv_ge4``; and SEC's own
    engine cell, ``charge_param``, S's at every item.  T1 and the splice see these through
    the cells that use them, at the values their points carry; this sees every value, on
    its own.
    """
    s = mx.read_model(model_path(TWIN), name=_name("decoded_s"))
    sec = mx.read_model(model_path(SEC), name=_name("decoded"))
    found, seen = [], {column: set() for column in DECODED_COLUMNS}
    try:
        table, data = sec.Data.model_point_table(), sec.Data
        rates = s.Data.mort_table()["mort_rate"]
        lapses = s.Data.lapse_table()["lapse_rate"]
        charges = s.Data.charge_table()["value"]
        path = s.Data.fx_path_table()["fx_ttm"]
        mort, omega, first = data.mort_table_array(), data.mort_age_omega(), \
            data.mort_age_first()
        paths = data.fx_path_array()
        for point in S_POINTS:
            label = _label(table, "twin", point, 0)
            sp, p = _point(s, point), _point(sec, label)
            case = f"S point {point}"
            for column in DECODED_COLUMNS:
                want, got = sp.cells[column](), p.cells[column]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {column}() is {got!r}, S {want!r}")
                seen[column].add(got)
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S's text gives {want!r}")
            row = p.sex_code()
            if omega[row] != sp.omega_age():
                found.append(f"{case}: Data.mort_age_omega()[{row}] is {omega[row]!r}, S's "
                             f"terminal age {sp.omega_age()!r}")
            if p.fx_path():
                code = p.fx_path_code()
                for m in range(paths.shape[1]):
                    want = path.loc[min(m // 12 + 1, int(path.index.max()))]
                    if paths[code, m] != want:
                        found.append(f"{case}: the path's row {code} at month {m} is "
                                     f"{paths[code, m]!r}, S's level {want!r}")
            elif p.fx_path_code() != -1:
                found.append(f"{case}: fx_path_code() is {p.fx_path_code()}, off the path")
            for item in sorted(set(charges.index.get_level_values("item"))):
                want = sp.charge_param(item)
                if p.charge_param(item) != want:
                    found.append(f"{case}: charge_param({item!r}) is "
                                 f"{p.charge_param(item)!r}, S {want!r}")
        missing = {column: sorted(set(values) - seen[column], key=str)
                   for column, values in DECODED_COLUMNS.items()
                   if set(values) - seen[column]}
        assert not missing, f"no twin holds {missing}"
        for (sex, a), want in rates.items():
            row = ("M", "F").index(sex)
            if mort[row, a - first] != want:
                found.append(f"sex {sex} at age {a}: {mort[row, a - first]!r}, S's rate "
                             f"{want!r}")
        for row, sex in enumerate(("M", "F")):
            ages = rates.loc[sex].index
            if (int(ages.min()), int(ages.max())) != (first, int(omega[row])):
                found.append(f"sex {sex}: S's table runs from {ages.min()} to {ages.max()}, "
                             f"the array from {first} to {omega[row]}")
        lapse = data.lapse_table_array()
        for (shape, y), want in lapses.items():
            row = ("LEVEL", "SINGLE").index(shape)
            if lapse[row, y] != want:
                found.append(f"{shape} policy year {y}: {lapse[row, y]!r}, S's rate "
                             f"{want!r}")
        steps = data.low_cv_array()
        for (shape, item), want in charges.items():
            row = ("LEVEL", "SINGLE").index(shape)
            if item.startswith("low_cv_"):
                years = 4 if item == "low_cv_ge4" else int(item[len("low_cv_"):])
                got = steps[row, years]
            else:
                got = data.cells[item]()[row]
            if got != float(want):
                found.append(f"{shape} {item}: {got!r}, S's value {want!r}")
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model):
    """The padding is NaN, and each array's one reader reads inside what the file holds.

    ``Data`` tables the mortality rates from the table's first age, 18 as shipped, and pads
    nothing below it (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`),
    each sex to the larger terminal age, the lapse rates from policy year 0, the 低解約返戻金
    steps from 0 years, and each FX path from month 0 to ``read_last_mth``, 1,489, the
    last month a frame reads, and pads what no file holds with NaN, as its docstring says,
    so that a read past a check, were one lost, would make every number after it NaN
    rather than another key's value: M's ages past its terminal age, 109; year 0; 0 years;
    and each path's months before its first.  Inside, nothing is NaN, and each path's last
    level is carried to the array's last month.  The charge vectors are dense, and hold no
    padding.

    The readers: every committed point's cover reads the mortality table from its issue
    age, the table's first or later, to its terminal age, the sex's own, and the lapse
    table from policy year 1, both in cover alone; the 低解約返戻金 ramp reads one to four
    years; and a point on the path reads it from its first month on the books, the path's
    first or later: so each read is inside what the file holds, and the readers' own
    refusals below the tables are met only where a reader is asked on its own
    (:func:`test_a_reader_asked_below_its_table_refuses_naming_its_point`).
    """
    data = sec_model.Data
    mort, omega, first = data.mort_table_array(), data.mort_age_omega(), data.mort_age_first()
    assert (first, list(omega)) == (18, [109, 113])
    assert mort.shape == (2, int(omega.max()) - first + 1) == (2, 96)
    assert np.isnan(mort[0, 110 - first:]).all()
    assert not np.isnan(mort[0, :110 - first]).any() and not np.isnan(mort[1]).any()
    lapse = data.lapse_table_array()
    assert lapse.shape == (2, data.lapse_last_year() + 1) and np.isnan(lapse[:, 0]).all()
    assert not np.isnan(lapse[:, 1:]).any()
    steps = data.low_cv_array()
    assert steps.shape == (2, 5) and np.isnan(steps[:, 0]).all()
    assert not np.isnan(steps[:, 1:]).any()
    paths, starts, last = data.fx_path_array(), data.fx_path_first(), data.fx_path_last()
    assert paths.shape == (len(starts), last + 1) and last == data.read_last_mth == 1489
    for code, start in enumerate(starts):
        assert np.isnan(paths[code, :start]).all(), code
        assert not np.isnan(paths[code, start:]).any(), code
    assert int(starts.max()) > 0 == int(starts.min()), starts
    for name in ("prem_charge_early", "prem_charge_late", "prem_charge_early_months",
                 "maint_rate", "coi_charged", "surr_charge_start", "surr_charge_step",
                 "surr_charge_months", "mva_spread", "mva_base_rate", "mva_damping",
                 "special_reserve_rate_10", "special_reserve_rate_20"):
        vector = data.cells[name]()
        assert vector.shape == (2,) and not np.isnan(vector.astype(float)).any(), name
    found = []
    for key, label in zip(point_keys(sec_model), data.model_point_table().index):
        p = projection(sec_model, key)
        x, w = p.issue_age(), p.omega_age()
        if not (first <= x <= w == omega[p.sex_code()]):
            found.append(f"point {label}: cover reads ages {x} to {w}")
        if p.fx_path() and not starts[p.fx_path_code()] <= p.t_entry():
            found.append(f"point {label}: the path starts at "
                         f"{starts[p.fx_path_code()]}, after its first month on the "
                         f"books, {p.t_entry()}")
        _release(sec_model, key)
    assert not found, found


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
        message = (f"point_id {p.point_id()}: the terminal age for sex M, "
                   f"{109 + MOVED_AGES}, is above omega_age_max, 113")
        _refused_exactly(p.result_cf, message)
    finally:
        _release_all(model)
        model.close()


# The reader's table: the committed points, beside two copies of S point 7's twin, M35 on
# the path, its frame 900 months, labelled 101 and 102, each on a test path of its own;
# and the committed paths, with those two paths and a row at FAR_MONTH, 2**40.  Point 101
# reads S's path with its last step moving the level, 120 at month 228 and 118 at 240, its
# last, where S's path holds 120, so that a read one month short of the last level, or a
# last level not carried, shows; point 102 a path of two rows, 150 from month 0 and 117 at
# 1,489, Data.read_last_mth itself, so that the array's last column holds a level of its
# own, which a read of the month before it, or a fill a month short, would not give; and
# the path point issued 13 months on reads S's path re-based by 13, which gains the row
# at 2**40, at 100, past every month a frame reads, which Data checks and holds nowhere.
FAR_MONTH = 2 ** 40
READER_PATHS = {101: f"{_FX_WHOLE_LIFE_PATH}-moved", 102: f"{_FX_WHOLE_LIFE_PATH}-last"}


def _reader_table():
    """The reader test's model point table and its paths, ``(table, paths)``."""
    committed = _committed()
    twin = committed.loc[[_label(committed, "twin", 7, 0)] * len(READER_PATHS)].copy()
    twin.index = pd.Index(list(READER_PATHS), name="point_id")
    twin["fx_path_id"] = list(READER_PATHS.values())
    paths = pd.read_csv(model_path(SEC).parent / PATHS)
    moved = paths[paths["fx_path_id"] == _FX_WHOLE_LIFE_PATH].copy()
    moved["fx_path_id"] = READER_PATHS[101]
    moved.loc[moved["month"] == 240, "fx_ttm"] = 118.0
    last = moved.iloc[[0, -1]].copy()
    last["fx_path_id"] = READER_PATHS[102]
    last["month"], last["fx_ttm"] = [0, 1489], [150.0, 117.0]
    far = paths[paths["fx_path_id"] == f"{_FX_WHOLE_LIFE_PATH}-F13"].iloc[[-1]].copy()
    far["month"], far["fx_ttm"] = FAR_MONTH, 100.0
    return (pd.concat([committed, twin]),
            pd.concat([paths, moved, last, far], ignore_index=True))


def _step(paths, path, t):
    """The level of ``path`` of ``paths`` in force at month ``t``, read from the table as
    ``FXWholeLife_JP_S``'s step function reads its own: the row at the last month at or
    before ``t``, the last carried forward (§6.5, D7)."""
    rows = paths[(paths["fx_path_id"] == path) & (paths["month"] <= t)]
    return float(rows.loc[rows["month"].idxmax(), "fx_ttm"])


def _reader_reads():
    """The reads of the reader test, as (label, its path, months): each test path at the
    month before its last step, at that step, past it, at 1,488 and 1,489, the last month
    held, and past that, at 1,490 and the month before the row at 2**40; and the path point
    issued 13 months on alike about its last step, 253, which reads S's path re-based."""
    future = _label(_committed(), "future", 7, -13)
    tail = (1488, 1489, 1490, FAR_MONTH - 1)
    return [(101, READER_PATHS[101], (239, 240, 241, *tail)),
            (102, READER_PATHS[102], (0, *tail)),
            (future, f"{_FX_WHOLE_LIFE_PATH}-F13", (252, 253, 254, *tail))]


def test_each_path_is_held_to_the_last_month_a_frame_reads(sec_model, keyed_reports,
                                                          tmp_path):
    """``Data`` holds each path by month to ``read_last_mth``, the last month a frame
    reads, and ``fx_rate`` reads it as ``FXWholeLife_JP_S``'s step function does, at a
    path's last step and past it (JPLIB-SEC-PLAN.md §6.5, *C*).

    On the reader's table (:func:`_reader_table`): the array is 1,490 months wide,
    whatever the file's last month, and a row at ``2**40``, which ``Data`` checks, is held
    nowhere, ``fx_path_beyond`` naming it as the month its path moves past the last held;
    ``fx_rate`` is the step function at each month of :func:`_reader_reads`, the last
    step of a path moving its level, a step at 1,489 itself, and the months past both to
    ``2**40 - 1``; and the path point issued 13 months on, whose path holds the row at
    ``2**40``, projects what it projects on the committed paths, every report, exactly, as
    the E step projected it, where an array as wide as the file's last month asked for
    40 TiB.  At ``2**40`` itself, which no frame reads, ``fx_rate`` reads the level held
    at 1,489, where the step function reads the row's.  Points 101 and 102 project their
    frames, each check closing.  The compiled model reads the same months as modelx, in
    :func:`test_the_compiled_model_holds_each_path_to_the_last_month_a_frame_reads`.
    """
    table, paths = _reader_table()
    model = mx.read_model(_sec_inputs(tmp_path, table, edits={PATHS: paths}),
                          name=_name("reader"))
    try:
        data = model.Data
        months = data.fx_path_table().index.get_level_values("month")
        assert (months == FAR_MONTH).sum() == 1
        assert data.fx_path_last() == data.read_last_mth == 1489
        assert data.fx_path_array().shape == (len(data.fx_path_first()), 1490)
        names = sorted(set(paths["fx_path_id"]))
        assert dict(zip(names, data.fx_path_beyond().tolist())) == {
            **{name: -1 for name in names}, f"{_FX_WHOLE_LIFE_PATH}-F13": FAR_MONTH}
        found = []
        for label, path, reads in _reader_reads():
            p = _point(model, label)
            for t in reads:
                if p.fx_rate(t) != _step(paths, path, t):
                    found.append(f"point {label}: fx_rate({t}) is {p.fx_rate(t)!r}, the "
                                 f"step function's {_step(paths, path, t)!r}")
        assert not found, found
        future = _point(model, _label(_committed(), "future", 7, -13))
        assert (future.fx_rate(FAR_MONTH), _step(paths, f"{_FX_WHOLE_LIFE_PATH}-F13",
                                                  FAR_MONTH)) == (120.0, 100.0)
        label = _label(_committed(), "future", 7, -13)
        for report in REPORTS:
            assert frame_mismatches(
                _committed_report(sec_model, keyed_reports, label, report),
                future.cells[report](), rtol=0, atol=0) == [], report
        for label in READER_PATHS:
            p = _point(model, label)
            assert len(p.result_cf()) == 900, label
            assert all(p.cells[check]() is True for check in CHECKS), label
    finally:
        _release_all(model)
        model.close()


# The two readers that refuse a key below their table, as (case, the file, its edit, the
# committed point, the reader, the cells that open on it, the message, the label put as
# {label}): the mortality table cut to start at 36, above the issue age of S point 7's
# twin, M35 on the path, whose first month reads age 35; and that point's path opening a
# year late, at month 12, its first month on the books 0.  proj_len() refuses each point
# first, so a report holds nothing of a reader's own refusal: the reader is asked at the
# first month, which the frame reads, and so is each cell that opens on it, the rates and
# the yen flows.
BELOW_THE_TABLE = [
    ("a read below the mortality table", MORT, _dropped(lambda t: t["age"] < 36), 7,
     "coi_rate", ("coi_rate_mth", "mort_rate", "mort_rate_mth"),
     "point_id {label}: mort_table.csv has no rate at attained age 35"),
    ("a read before the path's first month", PATHS, _without_first(_FX_WHOLE_LIFE_PATH), 7,
     "fx_rate", ("premiums_jpy", "net_cf_jpy"),
     "point_id {label}: fx_path_sec.csv's path has no level at month 0"),
]


@pytest.mark.parametrize("case, file, edit, point, reader, opening, message",
                         BELOW_THE_TABLE, ids=[c[0] for c in BELOW_THE_TABLE])
def test_a_reader_asked_below_its_table_refuses_naming_its_point(
        tmp_path, case, file, edit, point, reader, opening, message):
    """A reader asked below its table refuses, naming the point by its label, and so does
    every cell that opens on it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

    ``FXWholeLife_JP_S``'s lookups raise ``KeyError`` or ``IndexError``, naming no point;
    here the one cell that reads each array checks its key first (:data:`BELOW_THE_TABLE`).
    ``proj_len()`` refuses such a point before any report reads a rate, so a report holds
    nothing of the reader's own refusal: the reader is asked itself, at the first month of
    the frame, and each cell that opens on it, on an extract labelled otherwise than by
    position, so that the point is named by its label, ``proj_len()`` refusing it too, by
    its own words.  The compiled refusal test holds the same calls compiled.
    """
    extract = _extract()
    label = EXTRACT_LABELS[list(_committed().index).index(
        _label(_committed(), "twin", point, 0))]
    model = mx.read_model(_sec_inputs(tmp_path, extract, edits={file: edit}),
                          name=_name("below"))
    try:
        p = _point(model, label)
        for cell in (reader, *opening):
            _refused_exactly(lambda: p.cells[cell](0), message.format(label=label))
        with pytest.raises(Exception) as excinfo:
            p.proj_len()
        assert f"point_id {label}: " in str(excinfo.value), str(excinfo.value)
        assert message.format(label=label) not in str(excinfo.value)
    finally:
        _release_all(model)
        model.close()


# Data's readers, each a DataFrame or a path, which only the label accessors, the reports,
# the engine cell, a refusal naming a path and Data's own cells read.  Every other Data
# cell is a vector, an int or a float in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "mort_table", "lapse_table", "charge_table",
           "fx_path_table")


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
    each vector is of R5's kind, int64 for ages, months, years, flags, codes and counts of
    rows and keys, float64 for counts of policies, amounts, rates, factors and shares, as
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


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the dtype test.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents, ``[point]`` the table's points,
    ``[sex, age]`` the two sexes by the mortality table's ages, its first to its larger
    terminal age, ``[sex]``, ``[shape]``, ``[shape, policy year]`` the two shapes by the
    lapse table's last year and one, ``[shape, years]`` them by the 低解約返戻金's four steps
    and one, ``[path]`` the FX paths, ``[path, month]`` them by the last month the paths
    are held to and one, and ``scalar`` a number, and the vector must have that shape.
    The From column must name only columns of the model point table, or their values, on
    a vector by point, and only files ``Data`` reads; and where it names one column
    alone, as read or ``0/1``, on a vector by point, the vector must be that column,
    element by element.  And the *Codes* table must list exactly the timings and the
    kinds, each with the value the model's Reference of that name holds and the cell it
    is a code of.  A table the docutils build renders without a fault can still say what
    the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    ages = int(data.mort_age_omega().max()) - data.mort_age_first() + 1
    shapes = {"[point]": (len(table),), "[sex, age]": (2, ages),
              "[sex]": (2,), "[shape]": (2,),
              "[shape, policy year]": (2, data.lapse_last_year() + 1),
              "[shape, years]": (2, 5), "[path]": (len(data.fx_path_first()),),
              "[path, month]": (len(data.fx_path_first()), data.fx_path_last() + 1),
              "scalar": ()}
    files = {data.model_point_file, data.mort_table_file, data.lapse_table_file,
             data.charge_table_file, data.fx_path_file}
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
        if shape != "[point]":
            continue
        known = set(table.columns) | {
            v for c in table.columns if not pd.api.types.is_numeric_dtype(table[c])
            for v in table[c].dropna().unique() if isinstance(v, str)}
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0/1)?", came)
        if alone:
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.to_numpy(dtype=dtype), equal_nan=True):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes_ = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = sec_model.Projection.refs
    assert [c[0] for c in codes_] == [*TIMINGS, *FUND_TIMINGS, *KINDS], [c[0] for c in codes_]
    for code, value, meaning in codes_:
        cell = ("pols_if_at" if code in TIMINGS else "av_pp_at" if code in FUND_TIMINGS
                else "claims")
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
    assert {"point_id", "shape_code", "sex_code", "is_single", "is_prospective",
            "is_convert", "is_surrender", "fx_path_code", "issue_age", "prem_months",
            "rate_period_y", "duration_mth_init", "omega_age", "target_g", "low_cv",
            "fx_path", "pols_exit_total", "premium_jpy0", "target_month"} <= set(names)
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        found += [f"{key}: {name} {type(value).__name__}" for name in names
                  if type(value := proj.cells[name]()) not in (int, float, bool)]
        _release(sec_model, key)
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
    derivation from them: ``t`` to ``12 * (omega_age_max + 1 - issue_age_min_single) +
    future_horizon_mth + 2``, the longest cover, a SINGLE point issued at 0, at the
    horizon, its month after, where C4's full sweep evaluates every cell of ``t``, and the
    month after that, which the count's roll-forward residual reads there through the
    count carried in.  So ``t`` is 1,490, as JPLIB-SEC-PLAN.md §6.5's C list has it.  The
    two 2-D caches of ``t`` and a code share one inner width, the timings' 9, one family,
    the count's four and the fund's five, which the kinds' three are widened to, since gcc
    refuses two widths of one outer size (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*); and the
    codes are dense from 0, ints, as the caches index them.  No cell takes an age, a year,
    an item or a path's month, so none has a size; ``charge_param``, the engine cell of an
    item's name, keeps a dict.  And ``Data.read_last_mth``, the last month ``Data`` holds
    the paths to, is the last ``t``, 1,489, so that ``Data.fx_path_array`` is as wide as
    the ``t`` cache: no frame reads a path past it.  A change to a bound or a size is
    derived again in the comment and here.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max + 1 - issue_age_min_single) + future_horizon_mth "
                    "+ 2", "Data.read_last_mth, which is the last t, 1,489, 12 * "
                    "(omega_age_max + 1 - issue_age_min_single) + future_horizon_mth + 1"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in ((*TIMINGS, *FUND_TIMINGS), KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    t = (12 * (proj["omega_age_max"] + 1 - proj["issue_age_min_single"])
         + data["future_horizon_mth"] + 2)
    width = max(len(TIMINGS) + len(FUND_TIMINGS), len(KINDS))
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width)}, sizes
    assert (t, width) == (1490, 9)
    assert data["read_last_mth"] == t - 1


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the last month of
    the longest cover, a SINGLE female issued at 0 and covered to her terminal age, 120
    months on, needs the limit the comment states in the export, and the reports and checks
    the sample runs in ascending ``t`` less, from a script's top level (measured at M8).
    The limit is four times the first, rounded up to the thousand.  No build can tell a
    lower limit above the reports' need: a limit of 1,000 builds the same model.  So this
    holds the limit, read from the sample's code, to the value derived from its comment's
    need, and holds the call before the import of the export.  A change to the need is
    measured again and written in the comment.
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
# twin moved past its cover; a timing and a kind past the codes, outside the caches' width,
# and a timing of the other family, each refused by the cell, as FXWholeLife_JP_S's are,
# ValueError and its message.
NOT_HELD_POINT = 1
NOT_HELD = [
    ("a label with a fraction",
     lambda t: _set("duration_mth", [NOT_HELD_POINT], 840)(t).rename(
         index={NOT_HELD_POINT: 1.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [1.5] "
     "is not"),
    ("a label of 2**53", lambda t: _set("duration_mth", [NOT_HELD_POINT], 840)(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 9), "invalid timing"),
    ("a fund's timing in the count", None, "pols_if_at", (0, 4), "invalid timing"),
    ("a count's timing in the fund", None, "av_pp_at", (0, 3), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 9), "invalid kind"),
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
    the codes, or a timing of the other family, is refused by the cell, as
    ``FXWholeLife_JP_S``'s are (:data:`NOT_HELD`), on point 1: compiled, a code past a
    cache raises ``IndexError`` instead, which the compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[9]).result_cf()) == 100
    finally:
        _release_all(model)
        model.close()


# A divisor the inputs can bring to 0, as (case, the S table's edit, the SEC table's edit,
# the S point, the call that meets it): the yen paid at issue, which the dynamic surrender
# divides by, on S point 4's twin, a SINGLE point with the dynamic surrender issued at the
# valuation date, whose yen premium is its single premium times the TTM of its issue
# month: each 1e-200, without a spread, their product underflowing to 0.  S raises Python's
# own ZeroDivisionError, "float division by zero", and so does this model; compiled, where
# a division by a C double raises Cython's own words, "float division", the model checks
# the divisor first and raises Python's (USLIB-SEC-PLAN.md §7.3, *For M17 and later*, item
# 8; *Record -- M20*).  Every other division is by a constant, by 1 plus a rate of 0 or
# more, or more than -1, by one less a twelfth of a share from 0 to 1, or by the APL's
# count, checked above 0 first.
TINY = {"single_premium": 1e-200, "fx_ttm": 1e-200, "fx_spread": 0.0}
ZERO_DIVISORS = [
    ("the yen paid at issue at 0", 4, "lapse_dyn_factor", (0,)),
]


@pytest.mark.parametrize("case, s_point, cell, args", ZERO_DIVISORS,
                         ids=[c[0] for c in ZERO_DIVISORS])
def test_a_divisor_the_inputs_bring_to_0_raises_python_s_zero_division(
        tmp_path, case, s_point, cell, args):
    """Each divisor the inputs can bring to 0 raises what ``FXWholeLife_JP_S`` raises.

    ``FXWholeLife_JP_S`` raises ``ZeroDivisionError: float division by zero`` at each of
    :data:`ZERO_DIVISORS`, Python's words, where a compiled division by a C double raises
    Cython's, ``float division``.  So each divisor is checked before the division, and
    raises Python's words in both engines: here S and this model, each read with the
    point's columns set to :data:`TINY`, must raise the same error on the twin of the S
    point, through the same call, and so must every report.  The compiled refusal test
    holds the compiled model to the same.
    """
    s_table, table = _s_table(), _committed()
    twin = _label(table, "twin", s_point, 0)
    for column, value in TINY.items():
        s_table.loc[s_point, column] = value
        table.loc[twin, column] = value
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=s_table),
                      name=_name("zero_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table), name=_name("zero"))
    try:
        outcomes = []
        for proj in (_point(s, s_point), _point(sec, twin)):
            assert proj.premium_jpy0() == 0.0
            try:
                proj.cells[cell](*args)
                outcomes.append("returned")
            except Exception as err:            # the outcome compared
                outcomes.append(_raised(err))
        assert outcomes == ["ZeroDivisionError: float division by zero"] * 2, outcomes
        with pytest.raises(Exception) as excinfo:
            _point(sec, twin).result_cf()
        assert _raised(excinfo.value) == "ZeroDivisionError: float division by zero"
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


class _SweptProjection:
    """The committed model's ``Projection`` as ``fingerprint_mismatches`` reads it: its
    parameters, and at each key the reports :func:`sec_read`'s cold sweep kept, served as
    cells that return them, or else the point's ItemSpace, which computes its own."""

    def __init__(self, space, kept):
        self.parameters, self._space, self._kept = space.parameters, space, kept

    def __getitem__(self, key):
        if key not in self._kept:
            return self._space[key]
        return types.SimpleNamespace(cells={name: (lambda frame=frame: frame)
                                            for name, frame in self._kept[key].items()})


def test_the_phase_1_fingerprint_is_reproduced(sec_read):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M7 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  The core points' reports are those the committed
    model's cold sweep computed and kept (:func:`sec_read`), and every other point's are
    computed here (J6).  ``python tools/gen_sec_fingerprint.py FXWholeLife_JP_SEC
    --check`` runs the same comparison from the command line, on every point.
    """
    model, record = sec_read
    assert sorted(record["reports"]) == sorted(
        _key(model, point_id) for point_id in CORE_POINTS), sorted(record["reports"])
    swept = types.SimpleNamespace(
        name=model.name, Data=model.Data,
        Projection=_SweptProjection(model.Projection, record["reports"]))
    assert fingerprint_mismatches(FINGERPRINT, swept) == []


# FXWholeLife_JP_SEC's fingerprint, frozen from the model as M7 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: FXWholeLife_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 840, "months": (0, 209, 419, 629, 839),
        "result_cf": {
            "pols_if": (210.63573219265606, 1.0, (
                1.0, 0.3964481535852693, 0.18353053098814648, 0.022232770322040574, 0.0)),
            "premiums": (34036.03651337774, 239.6, (
                239.6, 94.98897759903052, 0.0, 0.0, 0.0)),
            "claims_death": (20911.807101621773, 64.53631671246134, (
                9.838655540561625, 16.656219592927215, 36.631448617636025,
                39.09836004394012, 0.0)),
            "claims_lapse": (23345.067205841715, 68.82059416998028, (
                0.895078678003133, 65.37486961058114, 35.107215175540254, 5.113122421346161,
                0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (31.367710652432663, 0.09680447506869201, (
                0.014757983310842437, 0.02498432938939082, 0.05494717292645403,
                0.058647540065910185, 0.0)),
            "expenses": (1536.7684272770955, 305.0, (
                305.0, 2.3475765255032632, 1.2870784951172791, 0.18649836231358807, 0.0)),
            "commissions": (3525.7596719438825, 2587.6800000000003, (
                2587.6800000000003, 2.8496693279709153, 0.0, 0.0, 0.0)),
            "net_cf": (-15314.733603959157, 2663.828492201876, (
                -2663.828492201876, 7.735658212658592, -73.08068946122002,
                -44.45662836766578, 0.0)),
            "net_cf_jpy": (-2402481.5230687885, 424569.00964463584, (
                -424569.00964463584, 1321.806022245428, -11615.384988905718,
                -7065.614519424313, 0.0)),
            "fx_spread_jpy": (39146.45541042062, 125.16686710928238, (
                125.16686710928238, 88.51003340126944, 35.869331896588136,
                22.10574123264314, 0.0)),
            "av_pp": (57669251.76064951, 122787.3381803839, (
                139.00804512792303, 48577.19710682691, 75608.29705589524, 92344.6494199538,
                122787.3381803839)),
            "cv_pp": (57634694.72283347, 122787.3381803839, (
                129.2774819689684, 48577.19710682691, 75608.29705589524, 92344.6494199538,
                122787.3381803839)),
        },
        "result_pols": {
            "pols_if": (210.63573219265606, 1.0, (
                1.0, 0.3964481535852693, 0.18353053098814648, 0.022232770322040574, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (210.63573219265606, 1.0, (
                1.0, 0.3964481535852693, 0.18353053098814648, 0.022232770322040574, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.20911807101621777, 0.0006453631671246134, (
                9.838655540561625e-05, 0.00016656219592927214, 0.0003663144861763602,
                0.00039098360043940124, 0.0)),
            "pols_lapse": (0.7908819289837834, 0.00692370136214431, (
                0.00692370136214431, 0.0013457933661099094, 0.0004643301931478024,
                5.536999115231163e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.49932, 1.0, (
                0.00118, 0.00503, 0.02369, 0.19177, 1.0)),
            "lapse_rate": (29.52000000000001, 0.08, (
                0.08, 0.04, 0.03, 0.03, 0.03)),
        },
    },
    2: {"rows": 840, "months": (0, 209, 419, 629, 839),
        "result_cf": {
            "pols_if": (210.63573219265606, 1.0, (
                1.0, 0.3964481535852693, 0.18353053098814648, 0.022232770322040574, 0.0)),
            "premiums": (31962.05432182801, 225.0, (
                225.0, 89.20083455668559, 0.0, 0.0, 0.0)),
            "claims_death": (20911.807101621773, 64.53631671246134, (
                9.838655540561625, 16.656219592927215, 36.631448617636025,
                39.09836004394012, 0.0)),
            "claims_lapse": (18450.2258095988, 64.08038271950711, (
                0.5856671221619946, 47.222784293890896, 31.87216601033366,
                2.2420418152796313, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (31.367710652432663, 0.09680447506869201, (
                0.014757983310842437, 0.02498432938939082, 0.05494717292645403,
                0.058647540065910185, 0.0)),
            "expenses": (1536.7684272770955, 305.0, (
                305.0, 2.3475765255032632, 1.2870784951172791, 0.18649836231358807, 0.0)),
            "commissions": (3310.9178889289387, 2430.0, (
                2430.0, 2.6760250367005676, 0.0, 0.0, 0.0)),
            "net_cf": (-12279.032616251025, 2520.4390806460347, (
                -2520.4390806460347, 20.273244778274258, -69.84564029601343,
                -41.58554776159925, 0.0)),
            "net_cf_jpy": (-1921984.1263923768, 401715.89046606596, (
                -401715.89046606596, 3308.7033342220175, -11101.238625079435,
                -6609.3136787021585, 0.0)),
            "fx_spread_jpy": (35662.0436165243, 117.71216133136181, (
                117.71216133136181, 76.53991922175186, 34.25180731398484,
                20.670200929609877, 0.0)),
            "av_pp": (31630224.33362077, 72677.21361664162, (
                129.93660900300748, 45276.359974542174, 68641.16630939899,
                40492.002411779846, 0.0)),
            "cv_pp": (30138475.13995883, 72677.21361664162, (
                84.58873246095786, 35089.17898027019, 68641.16630939899, 40492.002411779846,
                0.0)),
        },
        "result_pols": {
            "pols_if": (210.63573219265606, 1.0, (
                1.0, 0.3964481535852693, 0.18353053098814648, 0.022232770322040574, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (210.63573219265606, 1.0, (
                1.0, 0.3964481535852693, 0.18353053098814648, 0.022232770322040574, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.20911807101621777, 0.0006453631671246134, (
                9.838655540561625e-05, 0.00016656219592927214, 0.0003663144861763602,
                0.00039098360043940124, 0.0)),
            "pols_lapse": (0.7908819289837834, 0.00692370136214431, (
                0.00692370136214431, 0.0013457933661099094, 0.0004643301931478024,
                5.536999115231163e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.49932, 1.0, (
                0.00118, 0.00503, 0.02369, 0.19177, 1.0)),
            "lapse_rate": (29.52000000000001, 0.08, (
                0.08, 0.04, 0.03, 0.03, 0.03)),
        },
    },
    3: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (30.400961721676747, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1907.966232985386, 50.88405098254707, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (58285.19964241737, 2380.1995120170486, (
                2380.1995120170486, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (40787.910308134065, 40787.910308134065, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (2.817157059612909, 0.08187032089348456, (
                0.08187032089348456, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (454.04375145057014, 305.0, (
                305.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (7410.895541194961, 5500.0, (
                5500.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-8848.832633241982, 91814.71861766206, (
                91814.71861766206, 0.0, 0.0, 0.0, 0.0)),
            "net_cf_jpy": (-1310278.848625999, 14689210.688969871, (
                14689210.688969871, 0.0, 0.0, 0.0, 0.0)),
            "fx_spread_jpy": (100490.53809176841, 51190.09975600852, (
                51190.09975600852, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (224915161.34017223, 958263.7259790415, (
                95867.74404875094, 169970.59349664734, 302513.11679164984,
                538411.8743622759, 958263.7259790415)),
            "cv_pp": (223195436.51473707, 951776.4717228764, (
                88190.515097365, 169682.19355432034, 301487.4011456111, 535675.8487474202,
                951776.4717228764)),
        },
        "result_pols": {
            "pols_if": (30.400961721676747, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (30.400961721676747, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.018781047064086058, 0.0005458021392898971, (
                0.0005458021392898971, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6133842213367671, 0.026989291415173575, (
                0.026989291415173575, 0.0, 0.0, 0.0, 0.0)),
            "pols_target": (0.36783473159914676, 0.36783473159914676, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (119.78063999999999, 1.0, (
                0.00653, 0.01913, 0.08128, 0.30666, 1.0)),
            "lapse_rate": (54.120000000000005, 0.28, (
                0.28, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    4: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (22.740844346800515, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (100000.0, 100000.0, (
                100000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1319.6799173120326, 52.98419887740457, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (105343.13394177888, 51282.97194268121, (
                1227.804553858886, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1.991670798056091, 0.08187032089348456, (
                0.08187032089348456, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (414.54408304098723, 305.0, (
                305.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (6872.361951017224, 5500.0, (
                5500.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-13951.711563947207, 92967.11357582021, (
                92967.11357582021, 0.0, 0.0, 0.0, 0.0)),
            "net_cf_jpy": (-2120989.967710555, 14872360.819669947, (
                14872360.819669947, 0.0, 0.0, 0.0, 0.0)),
            "fx_spread_jpy": (103331.40692954547, 50613.902276929446, (
                50613.902276929446, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (224915161.34017223, 958263.7259790415, (
                95867.74404875094, 169970.59349664734, 302513.11679164984,
                538411.8743622759, 958263.7259790415)),
            "cv_pp": (235703580.1045267, 1018979.4534526558, (
                98357.32403645561, 172601.22966892636, 311949.5757405811, 563799.7944243373,
                1018979.4534526558)),
        },
        "result_pols": {
            "pols_if": (22.740844346800515, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (22.740844346800515, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01327780532037394, 0.0005458021392898971, (
                0.0005458021392898971, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.5331963991142407, 0.02524435155216605, (
                0.012483102462240705, 0.0, 0.0, 0.0, 0.0)),
            "pols_target": (0.45352579556538525, 0.45352579556538525, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (119.78063999999999, 1.0, (
                0.00653, 0.01913, 0.08128, 0.30666, 1.0)),
            "lapse_rate": (116.00980803587835, 0.2857004997327186, (
                0.14, 0.1935224731354412, 0.2, 0.2, 0.2)),
        },
    },
    5: {"rows": 708, "months": (0, 176, 353, 530, 707),
        "result_cf": {
            "pols_if": (188.11281233637067, 1.0, (
                1.0, 0.43620403303715244, 0.200147721493838, 0.01825619807021258, 0.0)),
            "premiums": (22573.537480364477, 120.0, (
                120.0, 52.34448396445829, 24.01772657926056, 2.1907437684255098, 0.0)),
            "claims_death": (14866.707572305608, 54.332269684670536, (
                11.26394593761737, 12.437880016839342, 39.05257917794397,
                27.926749716602767, 0.0)),
            "claims_lapse": (10815.996558800412, 32.07693153611997, (
                0.40755912030872504, 28.208446070893363, 23.952102124317392,
                4.308514780584756, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (40.35358229856128, 0.14426155493213796, (
                0.03379183781285211, 0.036754480392154724, 0.10827547290186787,
                0.06786403244970723, 0.0)),
            "expenses": (1375.2708560981594, 305.0, (
                305.0, 2.507026438432294, 1.3354895510981293, 0.1414232422962363, 0.0)),
            "commissions": (1931.6646893018508, 1296.0, (
                1296.0, 1.5703345189337488, 0.7205317973778168, 0.0657223130527653, 0.0)),
            "net_cf": (-6456.455778440111, 1492.705296895739, (
                -1492.705296895739, 7.584042438967391, -41.15125154437861,
                -30.319530316560726, 0.0)),
            "net_cf_jpy": (-1005224.623950972, 237916.16973155868, (
                -237916.16973155868, 1255.619291070666, -6517.232829779522,
                -4816.62971423647, 0.0)),
            "fx_spread_jpy": (24128.120805735252, 65.83575252896304, (
                65.83575252896304, 46.4954050260955, 43.511203940760964, 17.213004132806518,
                0.0)),
            "av_pp": (42687970.38751115, 170448.41240531244, (
                63.30302414753711, 19052.809578817138, 47377.900834225235,
                95461.72788333257, 170448.41240531244)),
            "cv_pp": (42671799.73484337, 170448.41240531244, (
                58.87181245720951, 19052.809578817138, 47377.900834225235,
                95461.72788333257, 170448.41240531244)),
        },
        "result_pols": {
            "pols_if": (188.11281233637067, 1.0, (
                1.0, 0.43620403303715244, 0.200147721493838, 0.01825619807021258, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (188.11281233637067, 1.0, (
                1.0, 0.43620403303715244, 0.200147721493838, 0.01825619807021258, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.2690238819904085, 0.0009617436995475863, (
                0.0002252789187523474, 0.0002450298692810315, 0.0007218364860124525,
                0.00045242688299804824, 0.0)),
            "pols_lapse": (0.7309761180095916, 0.006922822710867888, (
                0.006922822710867888, 0.00148053996730516, 0.0005055543133522429,
                4.5133425469213765e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.86084, 1.0, (
                0.0027, 0.00672, 0.04243, 0.26002, 1.0)),
            "lapse_rate": (25.560000000000002, 0.08, (
                0.08, 0.04, 0.03, 0.03, 0.03)),
        },
    },
    6: {"rows": 780, "months": (0, 194, 389, 584, 779),
        "result_cf": {
            "pols_if": (201.0882505854524, 1.0, (
                1.0, 0.4163602663083633, 0.1881712666310718, 0.01926008944437074, 0.0)),
            "premiums": (78820.4972598576, 560.0, (
                560.0, 230.11303119684652, 0.0, 0.0, 0.0)),
            "claims_death": (48305.047013966105, 151.3607844286393, (
                29.523958972932363, 49.21365076422779, 106.92468642499615,
                74.19978245491069, 0.0)),
            "claims_lapse": (41643.62340084408, 152.66551794566567, (
                1.4349091638799385, 99.10412421788166, 77.71132656877472,
                10.945855033923602, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (36.74112189275655, 0.1154133815050434, (
                0.022142969229699272, 0.03722993023104043, 0.08144103255726429,
                0.05665425945430253, 0.0)),
            "expenses": (1464.6047077633586, 305.0, (
                305.0, 2.441075784339655, 1.2936216451089095, 0.15525809230355642, 0.0)),
            "commissions": (8218.673332321923, 6048.0, (
                6048.0, 6.903390935905396, 0.0, 0.0, 0.0)),
            "net_cf": (-20848.19231693062, 5823.9810111060415, (
                -5823.9810111060415, 72.41355956426098, -186.01107567143703,
                -85.35754984059216, 0.0)),
            "net_cf_jpy": (-3239442.7172509152, 928221.813166568, (
                -928221.813166568, 11734.109204419603, -29563.427787800323,
                -13565.98135234119, 0.0)),
            "fx_spread_jpy": (84384.58383733389, 295.47943406840614, (
                295.47943406840614, 189.215403089478, 92.31800649688543, 42.57281874441715,
                0.0)),
            "av_pp": (130448612.2010369, 346965.36858869396, (
                318.36585098037517, 101513.7764833934, 165921.87557789794,
                232795.7286556522, 346965.36858869396)),
            "cv_pp": (126789431.71367526, 346965.36858869396, (
                207.2561689882242, 71059.64353837539, 165921.87557789794, 232795.7286556522,
                346965.36858869396)),
        },
        "result_pols": {
            "pols_if": (201.0882505854524, 1.0, (
                1.0, 0.4163602663083633, 0.1881712666310718, 0.01926008944437074, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (198.59276662589912, 1.0, (
                1.0, 0.4109161271372259, 0.1852888499225601, 0.01891862757451373, 0.0)),
            "pols_if_apl": (2.495483959553309, 0.009923218190098244, (
                0.0, 0.005444139171137405, 0.0028824167085117337, 0.0003414618698570114,
                0.0)),
            "pols_death": (0.244940812618377, 0.000769422543366956, (
                0.0001476197948646618, 0.0002481995348736029, 0.0005429402170484286,
                0.00037769506302868356, 0.0)),
            "pols_lapse": (0.7550591873816233, 0.006923360452356265, (
                0.006923360452356265, 0.001407595446009588, 0.0004734611338841714,
                4.7613193490687305e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (194596987.56889418, 570473.9150945517, (
                0.0, 131343.87205120694, 242173.32779897566, 376340.58532313845, 0.0)),
            "mort_rate": (120.41544, 1.0, (
                0.00177, 0.00713, 0.03408, 0.21153, 1.0)),
            "lapse_rate": (27.720000000000006, 0.08, (
                0.08, 0.04, 0.03, 0.03, 0.03)),
        },
    },
    7: {"rows": 900, "months": (0, 224, 449, 674, 899),
        "result_cf": {
            "pols_if": (217.53644821246297, 1.0, (
                1.0, 0.37847935589660464, 0.17157402892470763, 0.01806518898972208, 0.0)),
            "premiums": (29191.17714733979, 180.0, (
                180.0, 68.12628406138883, 0.0, 0.0, 0.0)),
            "claims_death": (25668.100818421615, 85.7947404867095, (
                7.703262876346262, 13.69030816183948, 41.47198368586908, 58.69708502426763,
                0.0)),
            "claims_lapse": (25185.64362638093, 59.84053093015804, (
                0.6792428988146224, 57.02790126846442, 42.38173224711062, 7.185229185942655,
                0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (28.647246693803808, 0.08597907719340801, (
                0.011554894314519393, 0.02053546224275922, 0.04975890113212265,
                0.05232372512930183, 0.0)),
            "expenses": (1588.667484123047, 305.0, (
                305.0, 2.2635856307761926, 1.239687961535579, 0.15769192162042733, 0.0)),
            "commissions": (2757.373109040117, 1944.0000000000002, (
                1944.0000000000002, 2.0437885218416647, 0.0, 0.0, 0.0)),
            "net_cf": (-26037.255137319724, 2077.3940606694755, (
                -2077.3940606694755, -6.9198349837756865, -85.1431627956474,
                -66.09232985696, 0.0)),
            "net_cf_jpy": (-2876114.6308075404, 331104.743839647, (
                -331104.743839647, -767.8777862910106, -10175.252677511198,
                -7898.138425730096, 0.0)),
            "fx_spread_jpy": (40022.460796071166, 94.19125288758045, (
                94.19125288758045, 69.42224674584637, 41.92685796648985, 32.94115710510514,
                0.0)),
            "av_pp": (95156116.6468537, 252998.6885126454, (
                105.48593487216675, 44384.14203115898, 97629.5644087251, 159985.1727931158,
                252998.6885126454)),
            "cv_pp": (95129274.73619229, 252998.6885126454, (
                98.10191943111508, 44384.14203115898, 97629.5644087251, 159985.1727931158,
                252998.6885126454)),
        },
        "result_pols": {
            "pols_if": (217.53644821246297, 1.0, (
                1.0, 0.37847935589660464, 0.17157402892470763, 0.01806518898972208, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (217.53644821246297, 1.0, (
                1.0, 0.37847935589660464, 0.17157402892470763, 0.01806518898972208, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.19098164462535872, 0.0005731938479560534, (
                7.703262876346262e-05, 0.0001369030816183948, 0.0003317260075474843,
                0.0003488248341953455, 0.0)),
            "pols_lapse": (0.809018355374641, 0.006923849224902997, (
                0.006923849224902997, 0.0012848710971686496, 0.000434107562640349,
                4.4911844394694036e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (141.709488, 1.0, (
                0.0009239999999999999, 0.004332, 0.022956, 0.20862, 1.0)),
            "lapse_rate": (31.320000000000007, 0.08, (
                0.08, 0.04, 0.03, 0.03, 0.03)),
        },
    },
    8: {"rows": 408, "months": (0, 101, 203, 305, 407),
        "result_cf": {
            "pols_if": (52.428664714031065, 1.0, (
                1.0, 0.1868544527205611, 0.02920297931349116, 0.000546103556804585, 0.0)),
            "premiums": (50000.0, 50000.0, (
                50000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (17862.628687892873, 94.68442018759266, (
                0.0, 81.83138844143419, 52.416913920807545, 4.271919305932373, 0.0)),
            "claims_lapse": (39649.44901132009, 1188.3273592131134, (
                1188.3273592131134, 89.19318190241167, 20.60169748144765,
                0.5539187532231035, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (36.85045658193283, 0.30514102679502497, (
                0.30514102679502497, 0.17436328965258616, 0.07546658486366835,
                0.004155797758057732, 0.0)),
            "expenses": (574.2239329551942, 305.0, (
                305.0, 1.0116829855246232, 0.17121394955574137, 0.003501703369194556, 0.0)),
            "commissions": (4016.0778363499494, 2750.0, (
                2750.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-12139.229925100037, 45756.36749976009, (
                45756.36749976009, -172.21061661902306, -73.2652919366746,
                -4.83349556028273, 0.0)),
            "net_cf_jpy": (-1935357.4269586995, 7294937.670486751, (
                7294937.670486751, -27455.53860757085, -11680.685493464034,
                -770.6041971758756, 0.0)),
            "fx_spread_jpy": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (47270327.37010809, 229076.69904098273, (
                47933.87202437547, 70668.4003983558, 104586.86523271898, 154785.056935595,
                229076.69904098273)),
            "cv_pp": (46759153.45451971, 227371.3937340056, (
                44095.2575486825, 69367.70612625785, 103667.35951760138, 154312.63720981937,
                227371.3937340056)),
        },
        "result_pols": {
            "pols_if": (52.428664714031065, 1.0, (
                1.0, 0.1868544527205611, 0.02920297931349116, 0.000546103556804585, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (52.428664714031065, 1.0, (
                1.0, 0.1868544527205611, 0.02920297931349116, 0.000546103556804585, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.24566971054621892, 0.002034273511966833, (
                0.002034273511966833, 0.001162421931017241, 0.000503110565757789,
                2.7705318387051546e-05, 0.0)),
            "pols_lapse": (0.7543302894537811, 0.026949096689165813, (
                0.026949096689165813, 0.0012858026722127583, 0.00019872887259127835,
                3.589587756639389e-06, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (119.52192000000001, 1.0, (
                0.02414, 0.07215, 0.18823, 0.46462, 1.0)),
            "lapse_rate": (38.760000000000005, 0.28, (
                0.28, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    9: {"rows": 715, "months": (0, 178, 357, 535, 714),
        "result_cf": {
            "pols_if": (119.39926152094304, 0.5417796040547572, (
                0.5417796040547572, 0.2873742183293689, 0.12973923090055994,
                0.010971616125498152, 0.0)),
            "premiums": (12175.778140435305, 129.81039313151982, (
                129.81039313151982, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (19585.457142603784, 64.53631671246134, (
                12.884104130049192, 24.42088656564073, 55.405912296467065,
                26.873577943420962, 0.0)),
            "claims_lapse": (19213.69780312598, 68.82059416998028, (
                48.40535140437325, 46.34800795633458, 26.78698926263296, 2.548451577528157,
                0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (29.378185713905676, 0.09680447506869201, (
                0.019326156195073784, 0.03663132984846109, 0.0831088684447006,
                0.04031036691513145, 0.0)),
            "expenses": (685.9891988103337, 2.7088980202737862, (
                2.7088980202737862, 1.6516462675946404, 0.8656875328982434,
                0.08499258825578411, 0.0)),
            "commissions": (365.27334421305915, 3.8943117939455942, (
                3.8943117939455942, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-27704.017534031755, 85.02242199136325, (
                61.898401626682904, -72.45717211941842, -83.14169796044297,
                -29.547332476120033, 0.0)),
            "net_cf_jpy": (-4391364.0489076, 13513.0365552456, (
                9964.012095675029, -11516.46250373789, -13214.184455053874,
                -4696.020201907343, 0.0)),
            "fx_spread_jpy": (25487.466543082533, 95.54992433297113, (
                95.54992433297113, 35.384447260987656, 41.09645077955001,
                14.711014760474558, 0.0)),
            "av_pp": (56160522.98335795, 122787.3381803839, (
                26314.76725597017, 63674.59561191415, 81794.65868185482, 93926.77777096436,
                122787.3381803839)),
            "cv_pp": (56160522.98335795, 122787.3381803839, (
                26314.76725597017, 63674.59561191415, 81794.65868185482, 93926.77777096436,
                122787.3381803839)),
        },
        "result_pols": {
            "pols_if": (119.39926152094304, 0.5417796040547572, (
                0.5417796040547572, 0.2873742183293689, 0.12973923090055994,
                0.010971616125498152, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (119.39926152094304, 0.5417796040547572, (
                0.5417796040547572, 0.2873742183293689, 0.12973923090055994,
                0.010971616125498152, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.19585457142603785, 0.0006453631671246134, (
                0.0001288410413004919, 0.0002442088656564073, 0.0005540591229646706,
                0.00026873577943420965, 0.0)),
            "pols_lapse": (0.3459250326287202, 0.0018394748064279865, (
                0.0018394748064279865, 0.0007278885324818994, 0.0003274906906430473,
                2.713232198534933e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.27147000000001, 1.0, (
                0.00285, 0.01015, 0.05006, 0.25739, 1.0)),
            "lapse_rate": (22.6, 0.04, (
                0.04, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    10: {"rows": 100, "months": (0, 24, 49, 74, 99),
        "result_cf": {
            "pols_if": (0.010343388118153031, 0.000578851458515792, (
                0.000578851458515792, 0.00015326453348045628, 2.7728322917089264e-05,
                2.150644687225396e-06, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (55.4034972393276, 2.645205690337323, (
                2.645205690337323, 0.8560432275760758, 0.19235738236335803,
                0.024131742357328064, 0.0)),
            "claims_lapse": (2.5655301758925937, 0.14041204127468176, (
                0.14041204127468176, 0.03863336998226373, 0.007251047804904256,
                0.0005646780108917691, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.0831052458589914, 0.003967808535505984, (
                0.003967808535505984, 0.0012840648413641135, 0.0002885360735450371,
                3.61976135359921e-05, 0.0)),
            "expenses": (0.052152841473621134, 0.00289425729257896, (
                0.00289425729257896, 0.0007817257530170673, 0.00014427102009048994,
                1.1414763361363717e-05, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-58.10428550255281, 2.7924797974400897, (
                -2.7924797974400897, -0.8967423881527207, -0.20004123726189782,
                -0.02474403274511719, 0.0)),
            "net_cf_jpy": (-9234.581723964386, 443.81224524006757, (
                -443.81224524006757, -142.52030064440908, -31.79277024158024,
                -3.9325929303699234, 0.0)),
            "fx_spread_jpy": (28.9845137076101, 1.3928088658060025, (
                1.3928088658060025, 0.44733829877916975, 0.09980421508413115,
                0.012348210184109917, 0.0)),
            "av_pp": (11115186.177124321, 122787.3381803839, (
                100268.57930709264, 105316.26802080727, 110844.67532232632,
                116663.28743138238, 122787.3381803839)),
            "cv_pp": (11115186.177124321, 122787.3381803839, (
                100268.57930709264, 105316.26802080727, 110844.67532232632,
                116663.28743138238, 122787.3381803839)),
        },
        "result_pols": {
            "pols_if": (0.010343388118153031, 0.000578851458515792, (
                0.000578851458515792, 0.00015326453348045628, 2.7728322917089264e-05,
                2.150644687225396e-06, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (0.010343388118153031, 0.000578851458515792, (
                0.000578851458515792, 0.00015326453348045628, 2.7728322917089264e-05,
                2.150644687225396e-06, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.000554034972393276, 2.645205690337323e-05, (
                2.645205690337323e-05, 8.560432275760757e-06, 1.9235738236335803e-06,
                2.4131742357328065e-07, 0.0)),
            "pols_lapse": (2.4816486122516086e-05, 1.400359337341778e-06, (
                1.400359337341778e-06, 3.6683193117544723e-07, 6.541629341976837e-08,
                4.840237433081891e-09, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (66.16592, 1.0, (
                0.42953, 0.49827, 0.578, 0.76026, 1.0)),
            "lapse_rate": (3.0, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    11: {"rows": 612, "months": (0, 152, 305, 458, 611),
        "result_cf": {
            "pols_if": (72.91081185260356, 0.36851219564772064, (
                0.36851219564772064, 0.21701410019289838, 0.08641375494683738,
                0.005159650540331794, 0.0)),
            "premiums": (973.9472453162086, 82.91524402073715, (
                82.91524402073715, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (18041.196732281827, 64.53631671246134, (
                18.41471741336639, 31.316548624361026, 60.83178647124153,
                15.509158790956436, 0.0)),
            "claims_lapse": (11573.051489289932, 64.08038271950711, (
                58.33280105475919, 36.01349547161825, 15.684142157051715, 0.0, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (27.061795098422742, 0.09680447506869201, (
                0.027622076120049587, 0.04697482293654154, 0.0912476797068623,
                0.023263738186434655, 0.0)),
            "expenses": (408.74383157893016, 1.8425609782386032, (
                1.8425609782386032, 1.2226845999446252, 0.5540988207670151,
                0.03765325246293931, 0.0)),
            "commissions": (29.21841735948626, 2.487457320622114, (
                2.487457320622114, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-29105.32502029239, 81.86535124564878, (
                1.8100851776308038, -68.59970351886045, -77.16127512876712,
                -15.57007578160581, 0.0)),
            "net_cf_jpy": (-4624967.870251771, 13011.254419477355, (
                368.41326111411047, -10903.185709963931, -12263.564129465196,
                -2474.5826024659364, 0.0)),
            "fx_spread_jpy": (15294.097733443983, 80.57671950871057, (
                79.83138124443136, 33.66502204798964, 38.25796431414662, 7.754579395478218,
                0.0)),
            "av_pp": (26412292.958178204, 72677.21361664162, (
                50415.237979684665, 65556.86838578033, 72104.05179134633, 0.0, 0.0)),
            "cv_pp": (26369558.625780243, 72677.21361664162, (
                46634.09513120832, 65556.86838578033, 72104.05179134633, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (72.91081185260356, 0.36851219564772064, (
                0.36851219564772064, 0.21701410019289838, 0.08641375494683738,
                0.005159650540331794, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (72.91081185260356, 0.36851219564772064, (
                0.36851219564772064, 0.21701410019289838, 0.08641375494683738,
                0.005159650540331794, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.18041196732281828, 0.0006453631671246134, (
                0.0001841471741336639, 0.0003131654862436103, 0.0006083178647124153,
                0.00015509158790956437, 0.0)),
            "pols_lapse": (0.18810022832490242, 0.0012508616472697868, (
                0.0012508616472697868, 0.0005493474041452198, 0.00021752095433469205,
                1.2686800235201961e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (119.85239999999999, 1.0, (
                0.00598, 0.01718, 0.08128, 0.30666, 1.0)),
            "lapse_rate": (18.480000000000004, 0.04, (
                0.04, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    12: {"rows": 183, "months": (0, 45, 91, 136, 182),
        "result_cf": {
            "pols_if": (0.37474245475974066, 0.011814816187348715, (
                0.011814816187348715, 0.002978082905768647, 0.00038245795395848496,
                2.020639584597605e-05, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1089.24387085136, 26.873577943420962, (
                25.87362746916472, 9.944783567032848, 1.929086729241266,
                0.17504877308473235, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1.63386580627704, 0.040310366915131436, (
                0.03881044120374708, 0.014917175350549275, 0.0028936300938618986,
                0.00026257315962709853, 0.0)),
            "expenses": (1.9066324779047903, 0.05907408093674357, (
                0.05907408093674357, 0.015341608979481716, 0.0020502334656670343,
                0.0001127181812277251, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1092.7843691355417, 26.968746390963585, (
                -25.97151199130521, -9.975042351362879, -1.9340305928007948,
                -0.1754240644255872, 0.0)),
            "net_cf_jpy": (-173677.99003585379, 4286.190448139613, (
                -4127.701343039207, -1585.3486102942675, -307.3779540456101,
                -27.880334204828998, 0.0)),
            "fx_spread_jpy": (544.62193542568, 13.436788971710481, (
                12.93681373458236, 4.972391783516424, 0.964543364620633,
                0.08752438654236618, 0.0)),
            "av_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "cv_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.37474245475974066, 0.011814816187348715, (
                0.011814816187348715, 0.002978082905768647, 0.00038245795395848496,
                2.020639584597605e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (0.37474245475974066, 0.011814816187348715, (
                0.011814816187348715, 0.002978082905768647, 0.00038245795395848496,
                2.020639584597605e-05, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0108924387085136, 0.0002687357794342096, (
                0.0002587362746916472, 9.94478356703285e-05, 1.9290867292412658e-05,
                1.7504877308473235e-06, 0.0)),
            "pols_lapse": (0.0009223774788351197, 2.9295224363967295e-05, (
                2.9295224363967295e-05, 7.29747984419442e-06, 9.206462196439349e-07,
                4.678662428435436e-08, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (93.6291, 1.0, (
                0.23334, 0.33473, 0.46263, 0.6629, 1.0)),
            "lapse_rate": (5.49, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    13: {"rows": 588, "months": (0, 146, 293, 440, 587),
        "result_cf": {
            "pols_if": (100.28283637887475, 0.541936581408136, (
                0.541936581408136, 0.3033968079652448, 0.12622867138443417,
                0.007243080985431936, 0.0)),
            "premiums": (12033.94036546497, 65.03238976897633, (
                65.03238976897633, 36.407616955829376, 15.1474405661321, 0.8691697182518323,
                0.0)),
            "claims_death": (13593.907606687088, 54.332269684670536, (
                11.030327581830747, 22.02469134775493, 50.3376365575251, 14.504945413418294,
                0.0)),
            "claims_lapse": (9007.083827405457, 32.07693153611997, (
                22.092151106395566, 24.81133871372434, 19.39251034144645, 1.885095892670724,
                0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (36.54172542216677, 0.14426155493213796, (
                0.03286012173507945, 0.06332342976550523, 0.1347911931108723,
                0.03414452423155131, 0.0)),
            "expenses": (559.4999713441399, 2.7096829070406803, (
                2.7096829070406803, 1.7093755863869022, 0.8013845884748254,
                0.05181587085490881, 0.0)),
            "commissions": (361.0182109639491, 1.9509716930692897, (
                1.9509716930692897, 1.0922285086748813, 0.454423216983963,
                0.02607509154755497, 0.0)),
            "net_cf": (-11524.11097635783, 60.26202570235334, (
                27.216396358904973, -13.293340630477186, -55.97330533140911,
                -15.632907074471202, 0.0)),
            "net_cf_jpy": (-1819971.5470609502, 9565.59264496547, (
                4388.187505728822, -2077.7354732083227, -8881.385275254002,
                -2483.724769370773, 0.0)),
            "fx_spread_jpy": (17317.465899778756, 49.07743422860132, (
                49.07743422860132, 41.62182350865432, 42.43879373255183, 8.629605512170425,
                0.0)),
            "av_pp": (42038042.1337876, 170448.41240531244, (
                12008.55201418994, 32304.097361317345, 61036.901689081664,
                105996.51104775314, 170448.41240531244)),
            "cv_pp": (42038042.1337876, 170448.41240531244, (
                12008.55201418994, 32304.097361317345, 61036.901689081664,
                105996.51104775314, 170448.41240531244)),
        },
        "result_pols": {
            "pols_if": (100.28283637887475, 0.541936581408136, (
                0.541936581408136, 0.3033968079652448, 0.12622867138443417,
                0.007243080985431936, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (100.28283637887475, 0.541936581408136, (
                0.541936581408136, 0.3033968079652448, 0.12622867138443417,
                0.007243080985431936, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.2436115028144451, 0.0009617436995475863, (
                0.00021906747823386297, 0.00042215619843670156, 0.000898607954072482,
                0.0002276301615436754, 0.0)),
            "pols_lapse": (0.29832507859369084, 0.0018397014960913117, (
                0.0018397014960913117, 0.0007680554709891001, 0.00031771780357120255,
                1.7784508886537386e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (121.43292, 1.0, (
                0.00484, 0.01657, 0.08216, 0.31831, 1.0)),
            "lapse_rate": (18.84, 0.04, (
                0.04, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    14: {"rows": 468, "months": (0, 116, 233, 350, 467),
        "result_cf": {
            "pols_if": (48.311181110652235, 0.33412423087595533, (
                0.33412423087595533, 0.1964880835820942, 0.059686052541399866,
                0.002156721727948133, 0.0)),
            "premiums": (5797.341733278269, 40.094907705114636, (
                40.094907705114636, 23.578570029851303, 7.1623263049679835,
                0.258806607353776, 0.0)),
            "claims_death": (11995.111516655943, 54.332269684670536, (
                18.68439460756489, 38.39729235107278, 47.081422271495676, 6.367925785185239,
                0.0)),
            "claims_lapse": (5649.5289643857905, 25.22461133284072, (
                23.962824593133448, 23.808744382526616, 11.56218830537947,
                0.612807337548163, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (31.828642882306546, 0.14426155493213796, (
                0.05415646808264778, 0.10629569005654647, 0.12057260298406668,
                0.014477172421924195, 0.0)),
            "expenses": (261.3544672418721, 1.6706211543797767, (
                1.6706211543797767, 1.074480616358551, 0.36053627145954037,
                0.014390767533117832, 0.0)),
            "commissions": (173.92025199834802, 1.202847231153439, (
                1.202847231153439, 0.707357100895539, 0.2148697891490395,
                0.007764198220613279, 0.0)),
            "net_cf": (-12314.40210988599, 60.1984100785798, (
                -5.479936349199565, -40.51560011105872, -52.17726293549981,
                -6.758558653555281, 0.0)),
            "net_cf_jpy": (-1951564.1372719635, 9555.450406067255, (
                -832.2951886999806, -6416.509822324368, -8285.718061365813,
                -1073.8972362712752, 0.0)),
            "fx_spread_jpy": (11720.99110716, 45.05048112368892, (
                41.37106345290648, 42.89230338172535, 32.90296844092157, 3.619769865043589,
                0.0)),
            "av_pp": (39677005.52054135, 170448.41240531244, (
                28321.306363566833, 47971.47871989473, 77458.56705183936,
                117334.77761458777, 170448.41240531244)),
            "cv_pp": (39677005.52054135, 170448.41240531244, (
                28321.306363566833, 47971.47871989473, 77458.56705183936,
                117334.77761458777, 170448.41240531244)),
        },
        "result_pols": {
            "pols_if": (48.311181110652235, 0.33412423087595533, (
                0.33412423087595533, 0.1964880835820942, 0.059686052541399866,
                0.002156721727948133, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (48.311181110652235, 0.33412423087595533, (
                0.33412423087595533, 0.1964880835820942, 0.059686052541399866,
                0.002156721727948133, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.21219095254871034, 0.0009617436995475863, (
                0.0003610431205509852, 0.0007086379337103098, 0.0008038173532271112,
                9.651448281282797e-05, 0.0)),
            "pols_lapse": (0.12193327832724486, 0.000846105906469052, (
                0.000846105906469052, 0.0004963104123086507, 0.0001492693286933832,
                5.2227255209965565e-06, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (120.5316, 1.0, (
                0.01289, 0.04243, 0.15016, 0.4227, 1.0)),
            "lapse_rate": (14.040000000000004, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    15: {"rows": 775, "months": (0, 193, 387, 580, 774),
        "result_cf": {
            "pols_if": (196.1564289060151, 0.9691835512694766, (
                0.9691835512694766, 0.40977652383559526, 0.18513850797764111,
                0.01883478118785137, 0.0)),
            "premiums": (76059.81574468955, 540.4792755373787, (
                540.4792755373787, 226.4622165618559, 0.0, 0.0, 0.0)),
            "claims_death": (48159.440113040575, 151.3607844286393, (
                28.61396778216974, 48.422708441687845, 105.19769123115509,
                72.56029521180433, 0.0)),
            "claims_lapse": (41626.22296253971, 152.66551794566567, (
                5.867564354097259, 99.99178486770198, 76.79116104562833, 10.725927968416869,
                0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (36.63191671706241, 0.1154133815050434, (
                0.02146060155369069, 0.03664122786735533, 0.08012844641882572,
                0.05540319961979341, 0.0)),
            "expenses": (1135.2994862950702, 4.845917756347383, (
                4.845917756347383, 2.40247600520343, 1.2727723289050643,
                0.15182962699248548, 0.0)),
            "commissions": (2170.673332321922, 15.428642880000009, (
                0.0, 6.793866496855677, 0.0, 0.0, 0.0)),
            "net_cf": (-17068.452066224796, 501.13036504321065, (
                501.13036504321065, 68.81473952253964, -183.3417530521073,
                -83.49345600683347, 0.0)),
            "net_cf_jpy": (-2638300.5735080848, 80182.6945026759, (
                80182.6945026759, 11158.572277014116, -29139.181262959075,
                -13269.718579579352, 0.0)),
            "fx_spread_jpy": (82922.73941013492, 287.48040383682286, (
                287.48040383682286, 187.43835493562287, 90.9944261383917, 41.6431115901106,
                0.0)),
            "av_pp": (130443822.70441493, 346965.36858869396, (
                1920.7152241888423, 104074.18932789244, 166648.85591349832,
                233272.62828030525, 346965.36858869396)),
            "cv_pp": (126786313.75137436, 346965.36858869396, (
                1250.3856109469361, 72851.9325295247, 166648.85591349832,
                233272.62828030525, 346965.36858869396)),
        },
        "result_pols": {
            "pols_if": (196.1564289060151, 0.9691835512694766, (
                0.9691835512694766, 0.40977652383559526, 0.18513850797764111,
                0.01883478118785137, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (193.66297820595616, 0.9651415634596048, (
                0.9651415634596048, 0.40439681528902843, 0.18229615512038208,
                0.01850060952190901, 0.0)),
            "pols_if_apl": (2.4934507000589066, 0.009923218190098244, (
                0.004041987809871885, 0.005379708546566822, 0.002842352857259023,
                0.00033417166594236107, 0.0)),
            "pols_death": (0.24421277811374936, 0.000769422543366956, (
                0.0001430706770246046, 0.00024427485244903557, 0.0005341896427921714,
                0.0003693546641319561, 0.0)),
            "pols_lapse": (0.7249707731557277, 0.006589368902619586, (
                0.004697004948953307, 0.0013853156385721078, 0.000465825507623821,
                4.656159528240107e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (194596987.5688942, 570473.9150945517, (
                280.9269263281741, 134789.68967891514, 243821.37004557412,
                377192.3493082721, 0.0)),
            "mort_rate": (120.40659, 1.0, (
                0.00177, 0.00713, 0.03408, 0.21153, 1.0)),
            "lapse_rate": (27.320000000000007, 0.08, (
                0.08, 0.04, 0.03, 0.03, 0.03)),
        },
    },
    16: {"rows": 770, "months": (0, 192, 384, 576, 769),
        "result_cf": {
            "pols_if": (191.3606331800966, 0.9413225906402077, (
                0.9413225906402077, 0.40329697479540305, 0.18314388081132674,
                0.018418864928437015, 0.0)),
            "premiums": (73395.36727092622, 521.6390130096602, (
                521.6390130096602, 222.86932323375405, 0.0, 0.0, 0.0)),
            "claims_death": (48017.8550172424, 151.3607844286393, (
                27.78829723722237, 47.64429108533728, 104.06188549675969, 70.95703339054394,
                0.0)),
            "claims_lapse": (41579.84959289347, 152.66551794566567, (
                14.867628175250172, 100.85205855979315, 76.18570940138866,
                10.51041973670544, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (36.525723559871466, 0.1154133815050434, (
                0.020843677159766923, 0.03606184222896615, 0.07926516639260417,
                0.05417976668921525, 0.0)),
            "expenses": (1106.790597955059, 4.706612953201039, (
                4.706612953201039, 2.364487101037104, 1.25905985875772, 0.14847687179468563,
                0.0)),
            "commissions": (2170.673332321922, 15.428642880000005, (
                0.0, 6.686079697012621, 0.0, 0.0, 0.0)),
            "net_cf": (-19516.326993046503, 474.25563096682686, (
                474.25563096682686, 65.28634494834493, -181.5859199232987,
                -81.67010976573329, 0.0)),
            "net_cf_jpy": (-3029991.476560874, 75892.72271425228, (
                75892.72271425228, 10594.284811554073, -28860.119415922436,
                -12979.931873387233, 0.0)),
            "fx_spread_jpy": (81496.53594053104, 282.1474692110664, (
                282.1474692110664, 185.68283643944224, 90.12379744907417, 40.73372656362469,
                0.0)),
            "av_pp": (130430986.18796791, 346965.36858869396, (
                3540.7398579219707, 106661.80844083027, 167139.5144561847,
                233750.50486984206, 346965.36858869396)),
            "cv_pp": (126777957.17916736, 346965.36858869396, (
                2305.021647507203, 74663.26590858118, 167139.5144561847, 233750.50486984206,
                346965.36858869396)),
        },
        "result_pols": {
            "pols_if": (191.3606331800966, 0.9413225906402077, (
                0.9413225906402077, 0.40329697479540305, 0.18314388081132674,
                0.018418864928437015, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (188.9050345028074, 0.9314982375172504, (
                0.9314982375172504, 0.39798093434598936, 0.18032792733970768,
                0.01809182782070532, 0.0)),
            "pols_if_apl": (2.455598677289244, 0.009824353122957395, (
                0.009824353122957395, 0.005316040449413713, 0.0028159534716190545,
                0.00032703710773169354, 0.0)),
            "pols_death": (0.24350482373247645, 0.000769422543366956, (
                0.00013895784773177949, 0.00024041228152644098, 0.0005284344426173611,
                0.00036119844459476836, 0.0)),
            "pols_lapse": (0.6978177669077318, 0.00649671033558352, (
                0.00649671033558352, 0.0013633886902286744, 0.0004608036396912133,
                4.553322329017998e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (194592480.84365627, 570473.9150945517, (
                2256.3463399027237, 138266.80876790985, 244926.29089073488,
                378046.04107349296, 0.0)),
            "mort_rate": (120.39774, 1.0, (
                0.00177, 0.00713, 0.03408, 0.21153, 1.0)),
            "lapse_rate": (26.92, 0.08, (
                0.08, 0.04, 0.03, 0.03, 0.03)),
        },
    },
    17: {"rows": 539, "months": (0, 134, 269, 403, 538),
        "result_cf": {
            "pols_if": (58.376886092571496, 0.34400437316018306, (
                0.34400437316018306, 0.20235068242920218, 0.06854118879695553,
                0.0033078036622275022, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (38806.18785481635, 151.3607844286393, (
                57.77214863768357, 100.97034568342298, 135.16560522469663,
                21.682006786021553, 0.0)),
            "claims_lapse": (23216.638113050318, 113.45634952407788, (
                113.45634952407788, 81.91949387145418, 33.839204922855735,
                2.093864410134694, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (29.576905620540053, 0.1154133815050434, (
                0.04384992410175418, 0.07689330301247052, 0.10310356628189707,
                0.016568741977954167, 0.0)),
            "expenses": (320.9953789283291, 1.7200218658009154, (
                1.7200218658009154, 1.1287812565619326, 0.42657152370876356,
                0.02296757074954319, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-62373.39825241556, 202.24337310387622, (
                -172.9923699516641, -184.09551411445153, -169.53448523754304,
                -23.815407508883744, 0.0)),
            "net_cf_jpy": (-9913179.470398678, 32142.98104312326, (
                -27494.55929231293, -29258.90289548957, -26944.38057634771,
                -3785.0024835432573, 0.0)),
            "fx_spread_jpy": (31011.412983933336, 100.67993082772358, (
                85.61424908088073, 91.44491977743857, 84.50240507377619, 11.887935598078123,
                0.0)),
            "av_pp": (115982830.26404512, 346965.36858869396, (
                132020.56387479228, 162566.5968923923, 200080.9366818022,
                263209.46746529447, 346965.36858869396)),
            "cv_pp": (115982830.26404512, 346965.36858869396, (
                132020.56387479228, 162566.5968923923, 200080.9366818022,
                263209.46746529447, 346965.36858869396)),
        },
        "result_pols": {
            "pols_if": (58.376886092571496, 0.34400437316018306, (
                0.34400437316018306, 0.20235068242920218, 0.06854118879695553,
                0.0033078036622275022, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (57.50143776853902, 0.3392892879113831, (
                0.3392892879113831, 0.1992834637774586, 0.06739154328496301,
                0.003246466518701528, 0.0)),
            "pols_if_apl": (0.8754483240324868, 0.0047150852487999806, (
                0.0047150852487999806, 0.0030672186517435827, 0.001149645511992519,
                6.133714352597436e-05, 0.0)),
            "pols_death": (0.19717937080360035, 0.000769422543366956, (
                0.00029233282734502785, 0.0005126220200831368, 0.0006873571085459805,
                0.00011045827985302779, 0.0)),
            "pols_lapse": (0.14682500235658297, 0.0008677438875759922, (
                0.0008677438875759922, 0.0005093425401623271, 0.00017114720782206066,
                8.060335908240187e-06, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (176053222.0534515, 570473.9150945517, (
                173307.3837511405, 234628.54133930843, 318365.8192242981,
                431012.84065399395, 0.0)),
            "mort_rate": (119.29949, 1.0, (
                0.01015, 0.02998, 0.11392, 0.33473, 1.0)),
            "lapse_rate": (16.17, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    18: {"rows": 775, "months": (0, 193, 387, 580, 774),
        "result_cf": {
            "pols_if": (126.16152500892836, 0.5440674304004277, (
                0.5440674304004277, 0.2800499166413694, 0.12399053367874044,
                0.008492525932274423, 0.0)),
            "premiums": (12743.69097070356, 97.93213747207699, (
                97.93213747207699, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (24631.627035919533, 85.7947404867095, (
                9.639381058116602, 22.347229086527918, 57.771628300929194,
                36.228274070451334, 0.0)),
            "claims_lapse": (21946.61286850363, 59.84053093015804, (
                39.158930802455146, 50.22859585890533, 35.46344387258586,
                3.5776612196764006, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (27.092536020050684, 0.08597907719340801, (
                0.014459071587174905, 0.03006943883530608, 0.06460402799573332,
                0.030707524015385866, 0.0)),
            "expenses": (732.1129663201681, 2.7203371520021387, (
                2.7203371520021387, 1.6419027588316588, 0.8523981425384013,
                0.06845935886703707, 0.0)),
            "commissions": (382.3107291211067, 2.9379641241623093, (
                2.9379641241623093, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-34976.065165180924, 108.53399592040522, (
                43.461065263753625, -74.24779714310023, -94.15207434404918,
                -39.90510217301016, 0.0)),
            "net_cf_jpy": (-4155775.934501743, 12970.129646368528, (
                5679.842643690542, -8873.44774469931, -11251.631385199145,
                -4768.709293116155, 0.0)),
            "fx_spread_jpy": (29660.965437563358, 73.36522466632437, (
                73.36522466632437, 36.28791247271663, 46.617536086757525,
                19.902967645063868, 0.0)),
            "av_pp": (93973037.7502864, 252998.6885126454, (
                21197.30085880315, 70801.14514484291, 113218.46903795331,
                170283.74072219495, 252998.6885126454)),
            "cv_pp": (93973037.7502864, 252998.6885126454, (
                21197.30085880315, 70801.14514484291, 113218.46903795331,
                170283.74072219495, 252998.6885126454)),
        },
        "result_pols": {
            "pols_if": (126.16152500892836, 0.5440674304004277, (
                0.5440674304004277, 0.2800499166413694, 0.12399053367874044,
                0.008492525932274423, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (126.16152500892836, 0.5440674304004277, (
                0.5440674304004277, 0.2800499166413694, 0.12399053367874044,
                0.008492525932274423, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1806169068003379, 0.0005731938479560534, (
                9.639381058116603e-05, 0.0002004629255687072, 0.00043069351997155545,
                0.0002047168267692391, 0.0)),
            "pols_lapse": (0.36345052360009017, 0.0018473545789294491, (
                0.0018473545789294491, 0.000709431969725195, 0.0003132302015203698,
                2.1009998984653997e-05, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (141.532116, 1.0, (
                0.002124, 0.008556, 0.040895999999999995, 0.253836, 1.0)),
            "lapse_rate": (24.400000000000006, 0.04, (
                0.04, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    19: {"rows": 600, "months": (0, 149, 299, 449, 599),
        "result_cf": {
            "pols_if": (55.36324183835305, 0.2967292008883927, (
                0.2967292008883927, 0.17157402892470763, 0.05957955505078739,
                0.0019231804632173378, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (22208.519854328642, 85.7947404867095, (
                21.40670091130366, 41.47198368586908, 76.26120387341633, 13.763178952794718,
                0.0)),
            "claims_lapse": (13293.87291815489, 50.87162324760307, (
                50.87162324760307, 42.38173224711062, 20.531666147162966,
                0.8723938198048189, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (23.51671973906211, 0.08597907719340801, (
                0.029169536422028807, 0.04975890113212265, 0.07610460426080964,
                0.010822487012473667, 0.0)),
            "expenses": (307.7768223148386, 1.4836460044419635, (
                1.4836460044419635, 0.9666695515647357, 0.37825112696049695,
                0.013895714188522045, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-35833.68631453743, 108.46263192519132, (
                -73.79113969977072, -84.87014438567655, -97.2472257518006,
                -14.660290973800532, 0.0)),
            "net_cf_jpy": (-4282291.161358249, 12961.56596694286, (
                -8818.797601893033, -10142.490468314698, -11621.270655205784,
                -1751.917130469764, 0.0)),
            "fx_spread_jpy": (17751.196386241765, 53.9498640800977, (
                36.139162079453364, 41.92685796648985, 48.39643501028965, 7.317786386299768,
                0.0)),
            "av_pp": (86545172.72459948, 252998.6885126454, (
                67672.73483093124, 97629.5644087251, 137105.482786005, 185914.25974425048,
                252998.6885126454)),
            "cv_pp": (86545172.72459948, 252998.6885126454, (
                67672.73483093124, 97629.5644087251, 137105.482786005, 185914.25974425048,
                252998.6885126454)),
        },
        "result_pols": {
            "pols_if": (55.36324183835305, 0.2967292008883927, (
                0.2967292008883927, 0.17157402892470763, 0.05957955505078739,
                0.0019231804632173378, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (55.36324183835305, 0.2967292008883927, (
                0.2967292008883927, 0.17157402892470763, 0.05957955505078739,
                0.0019231804632173378, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1567781315937474, 0.0005731938479560534, (
                0.0001944635761468587, 0.0003317260075474843, 0.0005073640284053977,
                7.214991341649112e-05, 0.0)),
            "pols_lapse": (0.1399510692946456, 0.0007517299747778352, (
                0.0007517299747778352, 0.000434107562640349, 0.0001497508759675855,
                4.692452429441998e-06, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (140.78097599999998, 1.0, (
                0.007836, 0.022956, 0.097536, 0.367992, 1.0)),
            "lapse_rate": (18.0, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    20: {"rows": 24, "months": (0, 5, 11, 17, 23),
        "result_cf": {
            "pols_if": (3.1665844398611624e-08, 3.1665844398611624e-08, (
                3.1665844398611624e-08, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0076582592966258495, 0.0076582592966258495, (
                0.0076582592966258495, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (4.749876659791744e-06, 4.749876659791744e-06, (
                4.749876659791744e-06, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1.5832922199305811e-07, 1.5832922199305811e-07, (
                1.5832922199305811e-07, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-0.007663167502507634, 0.007663167502507634, (
                -0.007663167502507634, 0.0, 0.0, 0.0, 0.0)),
            "net_cf_jpy": (-0.9157509706526031, 0.9157509706526031, (
                -0.9157509706526031, 0.0, 0.0, 0.0, 0.0)),
            "fx_spread_jpy": (0.0038291296483129247, 0.0038291296483129247, (
                0.0038291296483129247, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (5935994.664965807, 252998.6885126454, (
                241291.712755614, 243921.47740084358, 247480.7343701815, 250141.30317846654,
                252998.6885126454)),
            "cv_pp": (5935994.664965807, 252998.6885126454, (
                241291.712755614, 243921.47740084358, 247480.7343701815, 250141.30317846654,
                252998.6885126454)),
        },
        "result_pols": {
            "pols_if": (3.1665844398611624e-08, 3.1665844398611624e-08, (
                3.1665844398611624e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (3.1665844398611624e-08, 3.1665844398611624e-08, (
                3.1665844398611624e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (3.1665844398611624e-08, 3.1665844398611624e-08, (
                3.1665844398611624e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (24.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "lapse_rate": (0.72, 0.03, (
                0.03, 0.03, 0.03, 0.03, 0.03)),
        },
    },
    21: {"rows": 576, "months": (0, 143, 287, 431, 575),
        "result_cf": {
            "pols_if": (12.44910415030262, 0.5468527082541607, (
                0.5468527082541607, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (947.2126219262576, 37.31167981858572, (
                37.31167981858572, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (17568.190280871226, 881.3314067846686, (
                881.3314067846686, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (40787.910308134065, 40787.910308134065, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (1.289980918533425, 0.05344085802103036, (
                0.05344085802103036, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (62.64469194700888, 2.734263541270803, (
                2.734263541270803, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (855.4904232238032, 35.79422990997628, (
                35.79422990997628, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-60222.738307020896, 41134.644360663806, (
                -957.2250209125225, 0.0, 0.0, 0.0, 0.0)),
            "net_cf_jpy": (-9571659.511682877, 6537543.453419276, (
                -152151.06354078185, 0.0, 0.0, 0.0, 0.0)),
            "fx_spread_jpy": (29651.656605465774, 20552.89700135535, (
                459.3215433016272, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (222509511.03076214, 958263.7259790415, (
                105131.2370818548, 182145.41399830495, 316791.7359042159, 550971.8951152975,
                958263.7259790415)),
            "cv_pp": (220970811.38049713, 951776.4717228764, (
                98325.4950791462, 182021.72791895305, 315932.1406090668, 548358.2570662661,
                951776.4717228764)),
        },
        "result_pols": {
            "pols_if": (12.44910415030262, 0.5468527082541607, (
                0.5468527082541607, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (12.44910415030262, 0.5468527082541607, (
                0.5468527082541607, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.008599872790222833, 0.00035627238680686907, (
                0.00035627238680686907, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.17041810386479112, 0.008963406755035904, (
                0.008963406755035904, 0.0, 0.0, 0.0, 0.0)),
            "pols_target": (0.36783473159914676, 0.36783473159914676, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (119.61672, 1.0, (
                0.00779, 0.02129, 0.09175, 0.30666, 1.0)),
            "lapse_rate": (48.0, 0.18, (
                0.18, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    22: {"rows": 549, "months": (0, 137, 274, 411, 548),
        "result_cf": {
            "pols_if": (0.3706877228905734, 0.3706877228905734, (
                0.3706877228905734, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (33.48329984157296, 33.48329984157296, (
                33.48329984157296, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (284.4003947350633, 284.4003947350633, (
                284.4003947350633, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (40787.910308134065, 40787.910308134065, (
                40787.910308134065, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.043230493858583394, 0.043230493858583394, (
                0.043230493858583394, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1.853438614452867, 1.853438614452867, (
                1.853438614452867, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (26.91643472863935, 26.91643472863935, (
                26.91643472863935, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-41134.60710654766, 41134.60710654766, (
                -41134.60710654766, 0.0, 0.0, 0.0, 0.0)),
            "net_cf_jpy": (-6537537.513995538, 6537537.513995538, (
                -6537537.513995538, 0.0, 0.0, 0.0, 0.0)),
            "fx_spread_jpy": (20552.89700135535, 20552.89700135535, (
                20552.89700135535, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (219524204.8465796, 958263.7259790415, (
                116626.82433769251, 197455.89311498942, 334304.13583882, 565996.0484129825,
                958263.7259790415)),
            "cv_pp": (218160664.46951133, 951776.4717228764, (
                110886.51180602294, 195553.7867325063, 333661.3421013468, 563534.3955212844,
                951776.4717228764)),
        },
        "result_pols": {
            "pols_if": (0.3706877228905734, 0.3706877228905734, (
                0.3706877228905734, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (0.3706877228905734, 0.3706877228905734, (
                0.3706877228905734, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.00028820329239055595, 0.00028820329239055595, (
                0.00028820329239055595, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0025647879990361075, 0.0025647879990361075, (
                0.0025647879990361075, 0.0, 0.0, 0.0, 0.0)),
            "pols_target": (0.36783473159914676, 0.36783473159914676, (
                0.36783473159914676, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (119.39325, 1.0, (
                0.00929, 0.02637, 0.11392, 0.33473, 1.0)),
            "lapse_rate": (43.92, 0.08, (
                0.08, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    23: {"rows": 568, "months": (0, 141, 283, 425, 567),
        "result_cf": {
            "pols_if": (0.4630759341216433, 0.4630759341216433, (
                0.4630759341216433, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (33.32217898148743, 33.32217898148743, (
                33.32217898148743, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (51282.97194268121, 51282.97194268121, (
                51282.97194268121, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.045253822235527826, 0.045253822235527826, (
                0.045253822235527826, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2.315379670608216, 2.315379670608216, (
                2.315379670608216, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (31.257047771718362, 31.257047771718362, (
                31.257047771718362, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-51349.91180292726, 51349.91180292726, (
                -51349.91180292726, 0.0, 0.0, 0.0, 0.0)),
            "net_cf_jpy": (-8161058.291679861, 8161058.291679861, (
                -8161058.291679861, 0.0, 0.0, 0.0, 0.0)),
            "fx_spread_jpy": (25658.147060831347, 25658.147060831347, (
                25658.147060831347, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (221657038.13889194, 958263.7259790415, (
                108413.87407354875, 186394.4848097467, 321699.5017080898, 555223.3452876376,
                958263.7259790415)),
            "cv_pp": (232367642.7471732, 1018979.4534526558, (
                110816.3922952916, 186967.91151501195, 329028.2545475887, 579027.6599519087,
                1018979.4534526558)),
        },
        "result_pols": {
            "pols_if": (0.4630759341216433, 0.4630759341216433, (
                0.4630759341216433, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (0.4630759341216433, 0.4630759341216433, (
                0.4630759341216433, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.00030169214823685215, 0.00030169214823685215, (
                0.00030169214823685215, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.009248446408021183, 0.009248446408021183, (
                0.009248446408021183, 0.0, 0.0, 0.0, 0.0)),
            "pols_target": (0.45352579556538525, 0.45352579556538525, (
                0.45352579556538525, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (119.5544, 1.0, (
                0.00779, 0.02369, 0.10223, 0.33473, 1.0)),
            "lapse_rate": (108.1774021447944, 0.2190723868328775, (
                0.21513712187800596, 0.2, 0.2, 0.2, 0.2)),
        },
    },
    24: {"rows": 324, "months": (0, 80, 161, 242, 323),
        "result_cf": {
            "pols_if": (14.104740487448392, 0.23162083358223745, (
                0.23162083358223745, 0.06885449286101072, 0.008333849816871481,
                0.00014363181021092604, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (11801.740468460283, 88.83211293769936, (
                83.07567775549448, 73.24615167695224, 28.662848413248412,
                1.5070087203487201, 0.0)),
            "claims_lapse": (7708.235295125657, 102.81039876361052, (
                102.81039876361052, 42.37827011367597, 6.849056789296846,
                0.15611599699637085, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (20.23323469497795, 0.1889662920929101, (
                0.1889662920929101, 0.12250797747809708, 0.03511550177151037,
                0.0013523691980962835, 0.0)),
            "expenses": (73.09531484335956, 1.1581041679111872, (
                1.1581041679111872, 0.3654521581568779, 0.047423492383608164,
                0.0008762905211953433, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-19603.304313124274, 187.2331469791091, (
                -187.2331469791091, -116.11238192626318, -35.59444419670037,
                -1.6653533770643827, 0.0)),
            "net_cf_jpy": (-3125354.8066414036, 29850.580622879366, (
                -29850.580622879366, -18511.79705050414, -5674.822238279941,
                -265.5072889053745, 0.0)),
            "fx_spread_jpy": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (42527087.7411624, 229076.69904098273, (
                66198.7740698664, 90028.67058116503, 122908.20144380708, 167795.7242357846,
                229076.69904098273)),
            "cv_pp": (42275562.44454038, 227371.3937340056, (
                64453.56154679129, 89952.25946195872, 122117.60654016187, 167482.5701457065,
                227371.3937340056)),
        },
        "result_pols": {
            "pols_if": (14.104740487448392, 0.23162083358223745, (
                0.23162083358223745, 0.06885449286101072, 0.008333849816871481,
                0.00014363181021092604, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (14.104740487448392, 0.23162083358223745, (
                0.23162083358223745, 0.06885449286101072, 0.008333849816871481,
                0.00014363181021092604, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.13488823129985295, 0.0012597752806194006, (
                0.0012597752806194006, 0.0008167198498539805, 0.00023410334514340248,
                9.015794653975224e-06, 0.0)),
            "pols_lapse": (0.09673260228238441, 0.0015951081103403938, (
                0.0015951081103403938, 0.0004711195735066328, 5.608574376246342e-05,
                9.321327996134347e-07, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (116.30964, 1.0, (
                0.06335, 0.13341, 0.28959, 0.54064, 1.0)),
            "lapse_rate": (25.919999999999998, 0.08, (
                0.08, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    25: {"rows": 228, "months": (0, 56, 113, 170, 227),
        "result_cf": {
            "pols_if": (1.839922424734485, 0.04991806933038635, (
                0.04991806933038635, 0.011310175948590491, 0.0010610284836678442,
                2.2460659233926232e-05, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4160.033362487075, 72.88580956057349, (
                72.88580956057349, 33.15102241205768, 6.991263622315551, 0.3266131466574782,
                0.0)),
            "claims_lapse": (1335.7180810629166, 32.25707329327583, (
                32.25707329327583, 9.005065720145963, 1.0334792204382646,
                0.02633456919394499, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (5.615545554355452, 0.11463476947207275, (
                0.11463476947207275, 0.04204348269201846, 0.007122241179090846,
                0.0002672722685576115, 0.0)),
            "expenses": (9.392808641651396, 0.24959034665193175, (
                0.24959034665193175, 0.0588470722295441, 0.005802156132430701,
                0.0001290897430085785, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-5510.759797745998, 105.50710796997333, (
                -105.50710796997333, -42.256978687125205, -8.037667240065337,
                -0.3533440778629894, 0.0)),
            "net_cf_jpy": (-878580.4345546445, 16820.998223652852, (
                -16820.998223652852, -6737.030112088372, -1281.4452880836166,
                -56.3336463336964, 0.0)),
            "fx_spread_jpy": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (34855849.60514916, 229076.69904098273, (
                95738.58737950098, 118729.49986478749, 147808.4959278026,
                184009.46262992438, 229076.69904098273)),
            "cv_pp": (34657283.73533374, 227371.3937340056, (
                94773.40259937769, 117905.70033272794, 147257.3061627235, 183915.7407751123,
                227371.3937340056)),
        },
        "result_pols": {
            "pols_if": (1.839922424734485, 0.04991806933038635, (
                0.04991806933038635, 0.011310175948590491, 0.0010610284836678442,
                2.2460659233926232e-05, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (1.839922424734485, 0.04991806933038635, (
                0.04991806933038635, 0.011310175948590491, 0.0010610284836678442,
                2.2460659233926232e-05, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.037436970362369676, 0.0007642317964804851, (
                0.0007642317964804851, 0.0002802898846134564, 4.748160786060564e-05,
                1.78181512371741e-06, 0.0)),
            "pols_lapse": (0.012481098968016661, 0.0003403599787340298, (
                0.0003403599787340298, 7.637515145352443e-05, 7.018186379806791e-06,
                1.4318822893004173e-07, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (106.48572, 1.0, (
                0.16901, 0.26002, 0.4227, 0.62911, 1.0)),
            "lapse_rate": (18.24, 0.08, (
                0.08, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    26: {"rows": 47, "months": (0, 11, 23, 34, 46),
        "result_cf": {
            "pols_if": (7.833815166661497e-05, 8.282905789559773e-06, (
                8.282905789559773e-06, 2.710668767292137e-06, 5.679664268107219e-07,
                7.605085534363518e-08, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1.5408366566855518, 0.14295895907049527, (
                0.14295895907049527, 0.06272008510652011, 0.019130904115679227,
                0.002672252121749128, 0.0)),
            "claims_lapse": (0.09551234383680487, 0.009915293801241414, (
                0.009915293801241414, 0.0032913039703145776, 0.0006856747527135571,
                9.583640595313204e-05, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.0011691651145628497, 0.00011214272836128673, (
                0.00011214272836128673, 4.7163484330701354e-05, 1.3737417737456884e-05,
                1.8394438822958596e-06, 0.0)),
            "expenses": (0.0003927138113844352, 4.1414528947798864e-05, (
                4.1414528947798864e-05, 1.3553343836460686e-05, 2.8682304553941456e-06,
                3.8789738768021126e-07, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1.6379108794483037, 0.1530278101290458, (
                -0.1530278101290458, -0.06607210590500184, -0.019833184516585632,
                -0.0027703158689722364, 0.0)),
            "net_cf_jpy": (-261.1321315104431, 24.39722376887377, (
                -24.39722376887377, -10.533875844434444, -3.162004607479248,
                -0.4416714589902436, 0.0)),
            "fx_spread_jpy": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (9869125.378578182, 229076.69904098273, (
                191955.54164235294, 200244.75611515038, 209696.30860378567,
                218751.6224608313, 229076.69904098273)),
            "cv_pp": (9783306.160486115, 227371.3937340056, (
                190031.10619929474, 198360.69361639433, 207864.46899205376,
                216975.7418778858, 227371.3937340056)),
        },
        "result_pols": {
            "pols_if": (7.833815166661497e-05, 8.282905789559773e-06, (
                8.282905789559773e-06, 2.710668767292137e-06, 5.679664268107219e-07,
                7.605085534363518e-08, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (7.833815166661497e-05, 8.282905789559773e-06, (
                8.282905789559773e-06, 2.710668767292137e-06, 5.679664268107219e-07,
                7.605085534363518e-08, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (7.794434097085665e-06, 7.476181890752449e-07, (
                7.476181890752449e-07, 3.1442322887134236e-07, 9.158278491637922e-08,
                1.226295921530573e-08, 0.0)),
            "pols_lapse": (4.884716924741092e-07, 5.217721456003508e-08, (
                5.217721456003508e-08, 1.659252097938094e-08, 3.2986626143391977e-09,
                4.416917998467722e-10, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (39.27717, 1.0, (
                0.67863, 0.77225, 0.87877, 0.87877, 1.0)),
            "lapse_rate": (3.7600000000000007, 0.08, (
                0.08, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    27: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (6.334620432848267e-08, 6.334620432848267e-08, (
                6.334620432848267e-08, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.01385708497359092, 0.01385708497359092, (
                0.01385708497359092, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (9.501930649272401e-06, 9.501930649272401e-06, (
                9.501930649272401e-06, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3.1673102164241335e-07, 3.1673102164241335e-07, (
                3.1673102164241335e-07, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-0.013866903635261836, 0.013866903635261836, (
                -0.013866903635261836, 0.0, 0.0, 0.0, 0.0)),
            "net_cf_jpy": (-2.210800446569795, 2.210800446569795, (
                -2.210800446569795, 0.0, 0.0, 0.0, 0.0)),
            "fx_spread_jpy": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (2691659.599201562, 229076.69904098273, (
                219593.97436988453, 221288.4216701126, 223854.63940509816,
                226450.61682391015, 229076.69904098273)),
            "cv_pp": (2670797.527513917, 227371.3937340056, (
                217823.58531628668, 219529.22410921686, 222112.75703400004,
                224726.69430426628, 227371.3937340056)),
        },
        "result_pols": {
            "pols_if": (6.334620432848267e-08, 6.334620432848267e-08, (
                6.334620432848267e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (6.334620432848267e-08, 6.334620432848267e-08, (
                6.334620432848267e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (6.334620432848267e-08, 6.334620432848267e-08, (
                6.334620432848267e-08, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (12.0, 1.0, (
                1.0, 1.0, 1.0, 1.0, 1.0)),
            "lapse_rate": (0.9599999999999999, 0.08, (
                0.08, 0.08, 0.08, 0.08, 0.08)),
        },
    },
    28: {"rows": 913, "months": (0, 228, 456, 684, 912),
        "result_cf": {
            "pols_if": (217.536448212463, 1.0, (
                0.0, 0.391508006495243, 0.17620654988682624, 0.01926071248181597, 0.0)),
            "premiums": (29191.17714733979, 180.0, (
                0.0, 70.47144116914373, 0.0, 0.0, 0.0)),
            "claims_death": (25668.10081842161, 85.7947404867095, (
                0.0, 13.061155416375586, 37.97328302641707, 55.86084210176086, 0.0)),
            "claims_lapse": (25185.643626380926, 59.84053093015804, (
                0.0, 55.84832644040773, 42.91552928409171, 7.630671237349468, 0.0)),
            "conversions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (28.647246693803808, 0.08597907719340801, (
                0.0, 0.01959173312456338, 0.045843229838596754, 0.05003323893706492, 0.0)),
            "expenses": (1602.6110220361065, 305.05, (
                0.0, 2.3649216340860364, 1.2858912937319835, 0.16980898192716135, 0.0)),
            "commissions": (2757.373109040117, 1944.0000000000002, (
                0.0, 2.114143235074312, 0.0, 0.0, 0.0)),
            "net_cf": (-26051.198675232787, 2077.4440606694757, (
                0.0, -2.936697289924497, -82.22054683407936, -63.71135555997456, 0.0)),
            "net_cf_jpy": (-2877920.3765371367, 331112.71533964697, (
                0.0, -288.5866078578247, -9826.02121393427, -7613.616910527391, 0.0)),
            "fx_spread_jpy": (40022.460796071166, 94.19125288758045, (
                0.0, 69.69046151296352, 40.44440615525439, 31.745756669555163, 0.0)),
            "av_pp": (95156116.6468537, 252998.6885126454, (
                0.0, 42018.441547032475, 96240.98284030046, 159034.3921293605,
                252998.6885126454)),
            "cv_pp": (95129274.73619229, 252998.6885126454, (
                0.0, 42018.441547032475, 96240.98284030046, 159034.3921293605,
                252998.6885126454)),
        },
        "result_pols": {
            "pols_if": (217.536448212463, 1.0, (
                0.0, 0.391508006495243, 0.17620654988682624, 0.01926071248181597, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_payer": (217.536448212463, 1.0, (
                0.0, 0.391508006495243, 0.17620654988682624, 0.01926071248181597, 0.0)),
            "pols_if_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.19098164462535872, 0.0005731938479560534, (
                0.0, 0.00013061155416375586, 0.0003056215322573117, 0.0003335549262470995,
                0.0)),
            "pols_lapse": (0.8090183553746412, 0.006923849224902997, (
                0.0, 0.0013291384540736729, 0.00044591740459783656, 4.798126452511346e-05,
                0.0)),
            "pols_target": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "loan_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (141.709488, 1.0, (
                0.0, 0.0039959999999999996, 0.020616, 0.18911999999999998, 1.0)),
            "lapse_rate": (31.320000000000007, 0.08, (
                0.0, 0.04, 0.03, 0.03, 0.03)),
        },
    },
}
# END generated fingerprint: FXWholeLife_JP_SEC


# ---------------------------------------------------------------------------
# Compiled (JPLIB-SEC-PLAN.md J2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_jp CI job, which sets JPLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_jp.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# FXWholeLife's own: the comparison on the splice grid, at the contract's longest covers,
# where the mortality cap binds, on the rows the E tests build from S under References of
# their own or from a copy of the tables, on keys written as floats and on tables longer
# than the contract; the 2-D caches' unpickling; the checks on residuals that are not a
# number, and a NaN sent to each cap, clamp, floor and residual on a build of its own; the
# refusals; the deepest calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every compiled case carries FX paths: the committed ones, or those the generator wrote
# for its rows (_compiled_case), a point on the path reading its own.  Every C4 comparison
# here passes the model's also, _fx_whole_life_c4_also, the spec's c4_also, which the
# conventions' C4 passes on the committed points: every cell of a code at every code it
# takes, in every month of the frame and the month after it, the count at BEF_DECR,
# BEF_LAPSE and AFT_DECR and the fund at BEF_PREM and AFT_INT, which no formula reads, and
# the claims' total, ALL, among them (UKLIB-SEC-PLAN.md, M15).  TestTheSplice's
# test_the_c4_comparisons_ask_every_code_on_every_row, which needs no compiler, holds it
# to the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (jp_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


def _compiled_case(build, dest, table=None, paths=None, edits=None):
    """A directory where modelx and the compiled model read the same inputs
    (``jp_sec_support.compiled_case``); its model folder.

    Its SEC table is ``table``, by default the committed one, and its FX paths ``paths``,
    by default the committed ones, which the generator's rows replace with its own; every
    other input is changed by ``edits``, as :func:`jp_sec_support.temp_inputs` takes
    them.  ``table`` is indexed by ``point_id``, or holds it as a column on a default
    index, as the generator writes it.
    """
    edits = dict(edits or {})
    if paths is not None:
        edits[PATHS] = paths
    return compiled_case(build, dest, model_points=_committed() if table is None else table,
                         edits=edits)


# How many rows of a grid C4 compares at once, counting both processes, the pytest process
# and its child, which each hold a chunk at once (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*).  compiled_mismatches sweeps every row of its case
# in one modelx read and keeps every value of every row, in the parent and in the child,
# until it compares them.  A splice row of FXWholeLife's runs at most 1,020 months, the
# path point issued 120 months on, and the contract's longest 1,488, with one APL cohort
# and no cohort table, so ten rows hold about what Cancer's ten do; the shard's peaks, the
# process tree's among them, are in the record.  So every compiled comparison of more
# than one row goes through _chunked_mismatches, C4_CHUNK rows at a time, and the rows at
# the contract's extremes two at a time; and the grid's table is generated, its S closed
# and its points released, before the first chunk (_compiled_grid), so that no chunk
# holds S.
C4_CHUNK = 10


def _chunked_mismatches(build, root, table, *, paths=None, refs=None, edits=None,
                        size=C4_CHUNK):
    """C4 on the rows of ``table``, ``size`` at a time: each chunk beside the build in a
    directory of its own under ``root``, with the FX paths ``paths`` and the other inputs
    changed by ``edits`` (:func:`_compiled_case`), compared under ``refs`` with the
    model's ``also`` (``jp_sec_support.compiled_mismatches``), and removed, and
    collected, before the next, so that no comparison holds more than a chunk's values.
    The mismatches, each naming the chunk's first row."""
    found = []
    for start in range(0, len(table), size):
        chunk = table.iloc[start:start + size]
        case = _compiled_case(build, root / f"chunk{start}", chunk, paths, edits)
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, also=_fx_whole_life_c4_also)]
        shutil.rmtree(case.parent)
        gc.collect()
    return found


def _compiled_grid(tmp_path):
    """The splice grid this run selects, built from S as the splice builds it
    (:func:`spliced`), S closed and its points released before any comparison: the
    generated SEC table, indexed by ``point_id``, and its FX paths."""
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants()),
                      name=_name("grid_s"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
        spec = dataclasses.replace(SPEC, derived=tuple(derived),
                                   future=tuple(_selected(FUTURES, CORE_FUTURES)))
        table, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
        gc.collect()
    assert set(companions) == {PATHS}
    return table.set_index("point_id"), companions[PATHS]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the
    others return (sample_sec.py).  What the compiled model computes on them is held
    here: the splice grid's rows, S's points and its variants as twins, restated in force
    at T2's months and issued later, the SINGLE shape on the path, the APL with the
    低解約返戻金特則 off, ``yen_in`` apart from ``yen_out``, a target never reached, the
    dynamic surrender at its cap, a one-year 積立利率適用期間 and the prospective basis with
    the ratchet on among them, under the splice's References (:data:`SPLICED_REFS`, and
    :data:`SPLICED_SEC_REFS`, which opens the menu of periods to one year).  The grid is
    the one this run selects, the core by default and the full grid under
    ``JPLIB_SEC_FULL=1``, and the test carries no ``sec_full`` mark, since a skipped
    compile test fails the cython_jp job.  The grid's table and paths are generated first,
    its S released (:func:`_compiled_grid`); they then go beside the build
    :data:`C4_CHUNK` rows at a time, modelx sweeps every point fully, and the compiled
    model must agree at every argument modelx caches, identically on x86-64 and to 1e-12
    relative elsewhere, with every raise and every ``Data`` array
    (``jp_sec_support.compiled_mismatches``).
    """
    build = sec_build(SEC)
    table, paths = _compiled_grid(tmp_path / "grid")
    found = _chunked_mismatches(build, tmp_path / "chunks", table, paths=paths,
                                refs={**SPLICED_REFS, **SPLICED_SEC_REFS})
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_longest_rows`, the LEVEL shape from its youngest issue age, 6,
    paying for life and for 240 months, and the SINGLE shape from 0, a female to her
    terminal age, 113, each issued now and 120 months on, on the mortality table carried
    down to 0 (:func:`_extended`): frames of 1,296 and 1,416 months and of 1,368 and
    1,488, the longest ``proj_len()`` admits, as ``spec_sec.py`` derives its sizes from
    ``issue_age_min_single``, ``omega_age_max`` and ``future_horizon_mth``.  They read
    every cache as far as it is sized: ``t`` to 1,489, the count the roll-forward's
    residual reads in the month after the 1,488-month frame, beside it the timings at
    every code to 8, and the kinds at every code to 2 in that month, 1,488, whose cache
    takes the timings' width.  The reach is asserted in modelx first, each row released
    once read.  Then, two rows at a time (:func:`_chunked_mismatches`), modelx sweeps them
    fully, and the compiled model must agree everywhere.  A cache one too small for the
    contract raises ``IndexError`` compiled where modelx reads on, and fails here, though
    the spec check passes it, which holds the caches to the spec and not the spec to the
    contract; one the sample reaches the build raises to it, which the spec's derivation
    test alone sees.
    """
    build = sec_build(SEC)
    rows, frames = _longest_rows()
    assert sorted(months for _, _, months, *_ in frames) == [1296, 1296, 1368, 1416, 1416,
                                                             1488]
    folder = _compiled_case(build, tmp_path / "extremes", rows, edits={MORT: _extended})
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _fx_whole_life_c4_also(p)
            for name, cells in p.cells.items():
                params = tuple(cells.parameters)
                if not params or name == "charge_param":
                    continue
                for args in _cached_args(cells):
                    where = params[0] if len(params) == 1 else params
                    held = reach.get(where, args)
                    reach[where] = tuple(max(a, b) for a, b in zip(held, args))
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    shutil.rmtree(folder.parent)
    gc.collect()
    reach = {where: args[0] if len(args) == 1 else args for where, args in reach.items()}
    assert reach == {"t": 1489, ("t", "timing"): (1489, 8), ("t", "kind"): (1488, 2)}, reach
    found = _chunked_mismatches(build, tmp_path / "rows_c4", rows, edits={MORT: _extended},
                                size=2)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_cap_binds(sec_build,
                                                                              tmp_path):
    """C4 where ``mort_rate`` caps the annual rate at 1: compiled, every cell is modelx's.

    The rows of the cap's test, :data:`CAPS`: S's path point, its mortality factor of 1.2
    taking the annual rate past 1 from policy month 876, restated in force in the month
    before the cap and five months into the capped months, opened with one paying policy
    where S counts none, and issued 12 months on, built by the generator from S under
    :data:`SPLICED_REFS`, each with its path, go beside the build.  modelx sweeps them
    fully, and the compiled model must agree at every argument modelx caches,
    identically on x86-64 and to 1e-12 relative elsewhere
    (``jp_sec_support.compiled_mismatches``, which reads ``exact_here()``).  No other
    compiled test reaches the side of ``min(..., 1.0)`` that returns the bound below the
    terminal age, where the monthly rate is exactly 1 and every policy in force dies.
    """
    build = sec_build(SEC)
    (s_point, first, _), = [param.values for param in CAPS]
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[s_point]]),
                      name=_name("capped_s"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(SPEC, derived=((s_point, first - 1),
                                                  (s_point, first + 5)),
                                   future=((s_point, 12),))
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    assert set(companions) == {PATHS}
    at = rows["source_mth"] == first + 5
    assert at.sum() == 1 and (rows.loc[at, "policy_count"] == 0.0).all()
    rows.loc[at, "policy_count"] = 1.0
    found = _chunked_mismatches(build, tmp_path / "capped", rows.set_index("point_id"),
                                paths=companions[PATHS],
                                refs={**SPLICED_REFS, **SPLICED_SEC_REFS})
    assert not found, _mismatch_lines(found)


def _histories(tmp_path):
    """The rows the E tests build from S under References of their own, or from a copy of
    the tables, or write as an extract would carry them, as (case, the rows, their FX
    paths or None for the committed ones, the References they are projected under, the
    input edits), each built as its test builds it:

    * the APL's history, K14's: the APL point valued at 10, read from S at an APL rate of
      8%, :data:`HISTORY_RATE`, and projected at the shipped 2.75%
      (``test_the_apl_advance_is_read_from_the_model_point_not_recompounded``);
    * the fund's history, K14's: the 終身払 point valued at 120, read from S on a
      mortality table :data:`HISTORY_MORT` times as heavy, and projected on the shipped
      one (``test_the_fund_and_its_benchmark_are_read_not_rebuilt``);
    * the uplift carried, K14's: that point's committed row with $2,000 carried in
      ``idb_pp_init``, above today's excess
      (``test_the_uplift_carried_holds_above_today_s_excess``);
    * the yen paid at issue, K14's: the converting target point at 24 having paid
      ¥17,000,000, and the surrendering one at 32 ¥16,500,000, its dynamic surrender
      reading it (``test_the_yen_paid_at_issue_is_read_not_rebuilt``);
    * the cash flow's order: the twin of S's converting point at a target of 80%,
      :data:`ORDER_TARGET`, with no dead zone, where S's order of ``net_cf``'s terms shows
      in its last bit
      (``test_the_cash_flow_takes_s_terms_in_s_order_where_their_order_shows``);
    * the uplift's chain: the core points on the charge table without the LEVEL
      保障部分 (:func:`_no_coi`), the inputs the cold-chain test runs the uplift on;
    * the domain's edges: each Reference of :data:`REFERENCES` at an edge it accepts, on
      the twin that reads it (``test_a_reference_off_its_domain_is_refused``);
    * ten billion policies: the core points at :data:`MANY` and the four rows of
      :func:`_many_edges`, wholly on the APL, beside one paying policy and issued at the
      horizon (``test_the_checks_close_on_ten_billion_policies``);
    * and a second male age at q = 1: the anchor cell's twin and its row at 125 on the
      shipped table with a male row at 110 at a rate of 1, a year past the first
      (``test_the_terminal_age_is_the_first_age_at_which_the_rate_is_1``).
    """
    cases = []
    for case, tag, point, month, refs, edits in (
            ("the APL's history", "apl", 6, 10, {"apl_int_rate": HISTORY_RATE}, None),
            ("the fund's history", "fund", 5, 120, {}, {MORT: _heavier})):
        s, table, companions = _restated_from(tmp_path, tag, _s_table().loc[[point]], refs,
                                              [(point, month)], edits=edits)
        _release_all(s)
        s.close()
        table = table.set_index("point_id")
        cases.append((case, table[table["row_kind"] == "derived"], companions[PATHS], {},
                      None))
    committed = _committed()
    uplift = _label(committed, "derived", 5, 120)
    cases.append(("the uplift carried",
                  _set("idb_pp_init", [uplift], 2000.0)(committed).loc[[uplift]], None, {},
                  None))
    target, dynamic = _label(committed, "derived", 3, 24), _label(committed, "derived", 4, 32)
    yen = _then(_set("premium_jpy0_init", [target], 17000000.0),
                _set("premium_jpy0_init", [dynamic], 16500000.0))(committed)
    cases.append(("the yen paid at issue", yen.loc[[target, dynamic]], None, {}, None))
    twin = _label(committed, "twin", 3, 0)
    cases.append(("the cash flow's order",
                  _set("target_g", [twin], ORDER_TARGET)(committed).loc[[twin]], None,
                  {"target_dead_zone_mths": 0.0}, None))
    cases.append(("the uplift's chain", committed.loc[list(CORE_POINTS)], None, {},
                  {CHARGE: _no_coi}))
    for case, ref, value, readers, outcome in REFERENCES:
        if outcome == "accepted":
            point = _label(committed, "twin", REFERENCE_TWIN[readers], 0)
            cases.append((case, committed.loc[[point]], None, {ref: value}, None))
    edges, _ = _many_edges(committed)
    cases.append(("ten billion policies",
                  pd.concat([_scaled(committed.loc[list(CORE_POINTS)], MANY), edges]), None,
                  {}, None))
    anchor = [_label(committed, "twin", 1, 0), _label(committed, "derived", 1, 125)]
    cases.append(("a second male age at q = 1", committed.loc[anchor], None, {},
                  {MORT: _appended(sex="M", age=110, mort_rate=1.0,
                                   provenance="a test row")}))
    return cases


# The terms of net_cf, in S's order, and the cell itself, as the compiled order check asks
# them in the first month of the cash flow's order row.
NET_CF_TERMS = ("premiums", "claims", "conversions", "claim_expenses", "expenses",
                "commissions", "net_cf")


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_histories_of_their_own(
        sec_build, tmp_path):
    """C4 on the rows the E tests build from S under References of their own, or from a
    copy of the tables, each under the References and on the tables its test sets; and,
    compiled, the cash flow in S's order where the order shows.

    The K14 tests read their rows from S run under a Reference or a table of its own and
    project them under today's, so that each history carried departs from what today's
    References give: the APL point at 10, its cohort's advance compounded at 8%, and the
    終身払 point at 120, its fund and benchmark charged on a heavier table; and the
    extract's own columns carry what S never shows: an uplift above today's excess, and the
    yen paid at issue at another day's rate.  The order test projects S's converting point
    at a target met in the first month, beside the premium; the cold-chain test charges
    no 保障部分 on the LEVEL shape; the domain test projects each Reference at the edges it
    accepts; the ten-billion test the counts at which S's checks give way; and the
    terminal-age test a table reaching 1 twice.  Each set is built here as its test builds
    it (:func:`_histories`).  For each, modelx sweeps every row fully under the
    References, and the compiled model must agree at every argument modelx caches.  These
    are the S runs, copies and rows JPLIB-SEC-PLAN.md §6.5's *Record -- M7* left the C
    step, compared here under the References their tests set, the committed table
    unchanged.

    And the order row's first month is asked of the compiled model on its own: its
    ``net_cf(0)`` must be its own terms taken in ``FXWholeLife_JP_S``'s order, the claims
    before the conversion, bit for bit on every platform, and not the other order, which
    parts from it in the last bit (:data:`NET_CF_TERMS`).
    """
    build = sec_build(SEC)
    found = []
    order = None
    for case, table, paths, refs, edits in _histories(tmp_path / "s"):
        if case == "the cash flow's order":
            order = (table, refs)
        root = tmp_path / re.sub(r"\W+", "_", case)
        found += [f"{case}: {line}" for line in _chunked_mismatches(
            build, root, table, paths=paths, refs=refs, edits=edits)]
    assert not found, _mismatch_lines(found)
    table, refs = order
    folder = _compiled_case(build, tmp_path / "order", table)
    every = _references("Projection")["ALL"]
    calls = [(name, (0, every) if name == "claims" else (0,)) for name in NET_CF_TERMS]
    got = run_compiled(folder.parent, build.package.name, {"refs": refs, "calls": {0: calls}})
    assert got["exit"] == 0, got["stderr"]
    assert all(kind == "ok" for kind, _ in got["values"][0]), got["values"][0]
    prem, claims, conv, *rest, net = (value for _, value in got["values"][0])
    assert prem > 0.0 and claims > 0.0 and conv > 0.0, (prem, claims, conv)
    theirs, other = prem - claims - conv, prem - conv - claims
    for term in rest:
        theirs, other = theirs - term, other - term
    assert net.hex() == theirs.hex() != other.hex(), (net, theirs, other)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages and the years.  And the keys of the assumption tables and
# the paths.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "prem_months", "rate_period_y")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float)),
              PATHS: lambda t: t.assign(month=t["month"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                        tmp_path):
    """C4 on keys written as floats: the compiled model reads 40.0 as 40, as modelx does.

    The committed table with its labels written ``1.0`` to ``28.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), and the keys of the mortality and lapse tables and
    of the paths as floats (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first,
    in seconds, modelx's ``Data`` on the floats is held to its ``Data`` on the same rows as
    written: every array of the same dtype and values, and every scalar of the same type,
    so that a key read as a float fails here, naming its cell, and not in the compiled
    sweep.  Then, :data:`C4_CHUNK` points at a time (:func:`_chunked_mismatches`), modelx
    sweeps every point, and the compiled model must agree everywhere, every ``Data`` array
    included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    folder = _compiled_case(build, tmp_path / "floats", floats, edits=FLOAT_KEYS)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    for file, key in ((MORT, "age"), (LAPSE, "policy_year"), (PATHS, "month")):
        assert pd.read_csv(folder.parent / file)[key].dtype == float, file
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
    shutil.rmtree(folder.parent)
    found = _chunked_mismatches(build, tmp_path / "floats_c4", floats, edits=FLOAT_KEYS)
    assert not found, _mismatch_lines(found)


# The inputs longer than any contract reads: the mortality table carried past each sex's
# terminal age to 150, at 1; the lapse table to policy year 120 on each shape, its later
# years at the shape's last rate; and each FX path with a row at month 2**40, at a level
# 20 below its last, far past every month a cover reads.  Each is an input's keys, which
# the compiled model reads through Data's arrays, and through no cache sized from the
# contract (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*: a lookup an input keys reads
# its table, not a cache, and a case holds it).  The mortality and lapse arrays are sized
# from the file, every key from the first to the last held, so they grow with it; the
# paths are held to Data.read_last_mth, the last month a frame reads, so the row at 2**40
# is checked and held nowhere, where an array as wide as the file's last month would ask
# for 40 TiB.  So the frames read the same rates, and nothing reads past a cache.
def _long_mortality(table):
    more = [{"sex": sex, "age": age, "mort_rate": 1.0, "provenance": "a test extension"}
            for sex in ("M", "F")
            for age in range(int(table.loc[table["sex"] == sex, "age"].max()) + 1, 151)]
    return pd.concat([table, pd.DataFrame(more)], ignore_index=True)


def _long_lapse(table):
    more = []
    for shape, rows in table.groupby("shape", sort=False):
        last = rows.loc[rows["policy_year"].idxmax()]
        more += [{**last.to_dict(), "policy_year": year}
                 for year in range(int(last["policy_year"]) + 1, 121)]
    return pd.concat([table, pd.DataFrame(more)], ignore_index=True)


def _long_paths(table):
    more = []
    for _, rows in table.groupby("fx_path_id", sort=False):
        last = rows.loc[rows["month"].idxmax()].to_dict()
        more.append({**last, "month": FAR_MONTH, "fx_ttm": last["fx_ttm"] - 20.0})
    return pd.concat([table, pd.DataFrame(more)], ignore_index=True)


LONG_TABLES = {MORT: _long_mortality, LAPSE: _long_lapse, PATHS: _long_paths}


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_past_the_contract(
        sec_build, tmp_path):
    """C4 where an input's keys run past every cache: the mortality table to age 150, the
    lapse table to policy year 120 and the paths to month ``2**40`` (:data:`LONG_TABLES`).

    The inputs are ones the contract does not bound, and the model reads them through
    ``Data``'s arrays, never through a cache sized from the contract: ``coi_rate`` at the
    sex's row and the attained age, ``lapse_rate_base`` at the shape's row and the policy
    year, and ``fx_rate`` at the path's row and the month.  So first, in modelx, the
    mortality and lapse arrays are as the files are, ages 18 to 150 and years 0 to 120, the
    terminal ages unmoved; the paths are held to ``read_last_mth``, 1,489, the row at
    ``2**40`` read and checked, held nowhere, and named as the month each path moves at
    past it; and the points of :data:`KEYED_POINTS`, which read every table, project as on
    the shipped inputs, the rates they read being the same, where an array as wide as the
    paths' last month asked for 40 TiB.  Then, :data:`C4_CHUNK` points at a time
    (:func:`_chunked_mismatches`), modelx sweeps every committed point fully, and the
    compiled model must agree everywhere, every ``Data`` array included.
    """
    build = sec_build(SEC)
    folder = _sec_inputs(tmp_path / "long", _committed(), edits=LONG_TABLES)
    model = mx.read_model(folder, name=_name("long"))
    shipped = mx.read_model(model_path(SEC), name=_name("shipped"))
    try:
        months = model.Data.fx_path_table().index.get_level_values("month")
        paths = len(set(model.Data.fx_path_table().index.get_level_values("fx_path_id")))
        assert model.Data.mort_table_array().shape == (2, 133)
        assert list(model.Data.mort_age_omega()) == list(shipped.Data.mort_age_omega())
        assert model.Data.lapse_table_array().shape == (2, 121)
        assert (months == FAR_MONTH).sum() == paths
        assert model.Data.fx_path_array().shape == (paths, 1490)
        assert list(model.Data.fx_path_beyond()) == [FAR_MONTH] * paths
        for point_id in KEYED_POINTS:
            for report in REPORTS:
                assert frame_mismatches(_point(shipped, point_id).cells[report](),
                                        _point(model, point_id).cells[report](), rtol=0,
                                        atol=0) == [], (point_id, report)
            _release(shipped, _key(shipped, point_id))
            _release(model, _key(model, point_id))
    finally:
        _release_all(shipped)
        shipped.close()
        _release_all(model)
        model.close()
    found = _chunked_mismatches(build, tmp_path / "long_c4", _committed(),
                                edits=LONG_TABLES)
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
def test_the_compiled_model_holds_each_path_to_the_last_month_a_frame_reads(sec_build,
                                                                           tmp_path):
    """Compiled, each path of the reader's table is read as modelx reads it
    (:func:`test_each_path_is_held_to_the_last_month_a_frame_reads`).

    ``fx_rate`` at each month of :func:`_reader_reads` the ``t`` cache holds, to 1,489, the
    step at 1,489 among them, is modelx's, exactly, compiled in one child on the reader's
    table (:data:`REFUSALS_CHILD`); and the three points that read the test paths and the
    row at ``2**40``, swept fully (:func:`_chunked_mismatches`), are modelx's everywhere,
    so that the path point issued 13 months on projects compiled what modelx projects,
    which is what the E step projected.  The months past 1,489 raise ``IndexError``
    compiled alone, outside the cache, which the compiled refusal test holds.
    """
    build = sec_build(SEC)
    table, paths = _reader_table()
    root = tmp_path / "reader"
    _compiled_case(build, root / "base")
    folder = temp_inputs(root / "case", model_path(SEC), model_points=table,
                         model_point_file=TABLE, edits={PATHS: paths})
    files = {ref: str((folder.parent / name).resolve()) for ref, name in CASE_FILES.items()}
    position = {label: i for i, label in enumerate(table.index)}
    calls = [(position[label], "fx_rate", (t,)) for label, _, reads in _reader_reads()
             for t in reads if t <= 1489]
    model = mx.read_model(folder, name=_name("reader_compiled"))
    try:
        want = [_did(lambda: model.Projection[idx].cells[cell](*args))
                for idx, cell, args in calls]
    finally:
        _release_all(model)
        model.close()
    [(have, _)] = _run_cases(root / "base", build.package.name,
                             [(files, {}, calls, ())], tmp_path)
    found = [f"idx {idx}: {cell}{args}: compiled {got}, modelx {did}"
             for (idx, cell, args), did, got in zip(calls, want, have, strict=True)
             if got[0] != "ok" or not _as_modelx(got[1], did[1])]
    assert not found, found
    readers = table.loc[[label for label, *_ in _reader_reads()]]
    found = _chunked_mismatches(build, tmp_path / "reader_c4", readers, paths=paths)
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
    count's cache of its timings, the fund's of its timings and the claims' of the kinds,
    all 1,490 months long, take one inner width, the timings' 9, and there is no other 2-D
    cache.  Were two widths of one outer size apart, a cache would be read into a
    temporary of another's shape: gcc and clang refuse the build under
    ``-Werror=incompatible-pointer-types``, which the library's ``build_sec_cy.py`` passes
    on Linux and macOS, and the spec test holds the sizes, but MSVC, on the ``cython_jp``
    job's Windows legs, only warns, and the build would write past the narrower array.  So
    this reads the generated C, which Cython writes alike for every compiler: in
    ``__pyx_unpickle__c_Projection__set_state``, every 2-D member of the compiled
    ``Projection``'s struct, values and flags, the caches ``spec_sec.py`` sizes in two
    dimensions among them, at its sizes (:func:`_two_d_caches`), is read through a 2-D
    temporary declared with the member's own shape, by a converter of that width called
    with that length (:func:`_unpickle_faults`), so that a 2-D cache added later is held
    too.  A layout this cannot read fails here, rather than passing unread.
    """
    build = sec_build(SEC)
    caches = _two_d_caches()
    assert caches == {"pols_if_at": (1490, 9), "av_pp_at": (1490, 9),
                      "claims": (1490, 9)}, caches
    source = (build.package / "_mx_classes.c").read_text(encoding="utf-8", errors="replace")
    found = _unpickle_faults(source, caches)
    assert not found, found


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


@pytest.mark.cython
def test_no_compiled_check_passes_a_residual_that_is_not_a_number(sec_build, tmp_path):
    """Compiled, a residual NaN reaches its check, as in modelx
    (:func:`test_no_check_passes_a_residual_that_is_not_a_number`).

    Each input of :data:`NAN_INPUTS`, a NaN and an infinite expense inflation, which the
    frame accepts, set on the base ``Projection`` before any ItemSpace is made: on the
    twin of S's SINGLE point without a target the inflation factor in the last month
    before the valuation date's first anniversary and in that month is 1 and then NaN or
    an infinity, Python's power of the base, in the compiled model as in modelx; each
    residual is NaN in the months modelx's is, the cash flow statement's and the yen
    ledger's alone in some month; and each compiled check, a ``bint``, is modelx's bool,
    those two False and every other True.
    """
    build = sec_build(SEC)
    folder = _compiled_case(build, tmp_path / "nan")
    for case, refs, s_point, failing in NAN_INPUTS:
        model = mx.read_model(folder, name=_name("nan_input_compiled"))
        try:
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
            rate = refs["inflation_rate"]
            key = _row_key(model, "twin", s_point, 0)
            p = projection(model, key)
            calls = ([("inflation_factor", (t,)) for t in (11, 12)]
                     + [(f"{check}_resid", (t,)) for check in CHECKS
                        for t in range(p.proj_len())]
                     + [(check, ()) for check in CHECKS])
            want = [_did(lambda: p.cells[cell](*args)) for cell, args in calls]
        finally:
            _release_all(model)
            model.close()
        got = run_compiled(folder.parent, build.package.name,
                           {"refs": refs, "calls": {key: calls}})
        assert got["exit"] == 0, got["stderr"]
        nan = dict.fromkeys((f"{check}_resid" for check in CHECKS), False)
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
                assert type(c) is bool and c == m == (cell not in failing), (
                    case, cell, m, c)
        assert [check for check in CHECKS if nan[f"{check}_resid"]] == list(failing), (
            case, nan)


# Where the NaN build of nan_build makes a residual NaN, or the count at the frame's end,
# by the formula the modelx test puts in its cell's place, as an expression of the cell's
# month; and the month at which each is NaN on a point.
NAN_WHERE = {_nan_at_the_first_month: "t == 0",
             _nan_in_the_last_month: "t == proj_len() - 1",
             _nan_at_the_frame_s_end: "t == proj_len()"}
NAN_AT = {**NAN_INDEX, _nan_at_the_frame_s_end: lambda p: p.proj_len()}

# The cells the NaN build feeds a NaN through, each at a place of its own, from 1: each
# cell of NAN_CAPS, in every month, the 解約控除's first rate a Data vector among them;
# each check's residual at either end of its range; and the count in force at the frame's
# end, as (cell, its formula of NAN_WHERE), or the cell alone where every month is fed.
NAN_FEEDS = (*dict.fromkeys(cell for _, cell, *_ in NAN_CAPS),
             *((resid, formula) for _, resid, *ends in NAN_CHECKS for formula in ends),
             ("pols_if", _nan_at_the_frame_s_end))

# The Data vector of NAN_CAPS, which the NaN build feeds through a Data Reference of its
# own, the vector's two shapes NaN.
NAN_DATA = {"Data.surr_charge_start": "np.full(2, np.nan)"}


@pytest.fixture(scope="module")
def nan_build(tmp_path_factory):
    """``FXWholeLife_JP_SEC`` compiled with a switch that sends a NaN through one cell of
    :data:`NAN_FEEDS`, in a copy of the product directory of its own: the compiled form of
    :func:`test_a_nan_that_reaches_a_cap_stays_nan`'s,
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`'s and
    :func:`test_the_count_check_fails_a_count_left_that_is_not_a_number`'s models.

    The copy is the product directory's, its sample and spec among them, outside the
    tree, with an int Reference ``nan_feed``, 0, in ``Projection`` and in ``Data``, and at
    the head of each cell of :data:`NAN_FEEDS` a branch that returns NaN where
    ``nan_feed`` is the cell's place there, from 1, and, for a residual or the count, its
    month is the one the feed names (:data:`NAN_WHERE`); the ``Data`` vector's branch
    returns its two shapes NaN (:data:`NAN_DATA`); built by the library's
    ``build_sec_cy.py`` in place.  The sample runs at ``nan_feed`` 0, so no branch is
    taken where the cells are typed, and each returns the type its cell returns.  The
    session's own build is the committed model's and is left as it is.  Returns the copy's
    directory and its package, or skips, as every compile test does, where nothing can
    compile.
    """
    tool = require_cython()
    root = tmp_path_factory.mktemp("nan_build")
    product = root / "products" / "fx_whole_life"
    shutil.copytree(model_path(SEC).parent, product,
                    ignore=shutil.ignore_patterns("__pycache__", "*_nomx*", "build", "*.so",
                                                  "setup.py"))
    for space in ("Projection", "Data"):
        source = product / SEC / space / "__init__.py"
        text = source.read_text(encoding="utf-8")
        cells = {node.name: node for node in ast.parse(text).body
                 if isinstance(node, ast.FunctionDef)}
        branches = {}
        for place, feed in enumerate(NAN_FEEDS, start=1):
            cell, where = ((feed, None) if isinstance(feed, str)
                           else (feed[0], NAN_WHERE[feed[1]]))
            owner, _, name = cell.rpartition(".")
            if (owner or "Projection") != space:
                continue
            body = cells[name].body
            first = body[1] if isinstance(body[0], ast.Expr) else body[0]
            test = f"nan_feed == {place}" + ("" if where is None else f" and {where}")
            value = NAN_DATA.get(cell, 'float("nan")')
            branches.setdefault(first.lineno - 1, []).append(
                f"    if {test}:\n        return {value}\n")
        assert branches, space
        lines = text.splitlines(keepends=True)
        for line in sorted(branches, reverse=True):
            lines[line:line] = branches[line]
        text = "".join(lines)
        anchor = "\nidx = 0\n" if space == "Projection" else "\nfuture_horizon_mth = 120\n"
        assert text.count(anchor) == 1, space
        source.write_text(text.replace(anchor, f"{anchor}\nnan_feed = 0\n"), encoding="utf-8")
    package = tool.build(product, model=SEC)
    return product, package


def _fed_compiled(product, package, rows, tmp_path):
    """What the NaN build of :func:`nan_build` gives ``rows`` that is not as each row
    expects, or, compiled, not what modelx computes on the same copy: each row ``(case,
    the feed's place, the S point whose twin is read, the calls)``, a call ``(cell,
    arguments or a formula of NAN_AT, expect)``, ``expect`` None for the float NaN, a bool
    for that bool, or :func:`_finite` for a finite float.  The compiled calls run in one
    child (:data:`REFUSALS_CHILD`), on a fresh instance of the compiled model a row, its
    feed set in both spaces first; the lines found, in the rows' order.
    """
    committed = _committed()
    position = {p: list(committed.index).index(_label(committed, "twin", p, 0))
                for p in S_POINTS}
    models, jobs, asked, found = [], [], [], []
    try:
        for case, feed, s_point, calls in rows:
            model = mx.read_model(product / SEC, name=_name("nan_build"))
            models.append(model)
            model.Projection.nan_feed = feed
            model.Data.nan_feed = feed
            p = projection(model, position[s_point])
            these = []
            for name, args, expect in calls:
                args = ((NAN_AT[args](p),) if callable(args)
                        else tuple(_code(p, a) if isinstance(a, str) else a for a in args))
                these.append((name, args, expect, _did(lambda: p.cells[name](*args))))
            asked.append((case, these))
            jobs.append(({}, {"nan_feed": feed, "Data.nan_feed": feed},
                         [(position[s_point], name, args) for name, args, *_ in these], ()))
        got = _run_cases(product, package.name, jobs, tmp_path)
        for (case, these), (have, _) in zip(asked, got, strict=True):
            for (name, args, expect, modelx_did), compiled_did in zip(
                    these, have, strict=True):
                where = f"{case}: {name}{args}"
                for engine, (kind, value) in (("modelx", modelx_did),
                                              ("compiled", compiled_did)):
                    if kind != "ok":
                        found.append(f"{where}: {engine} raised {value}")
                    elif isinstance(expect, bool):
                        if value is not expect:
                            found.append(f"{where}: {engine} {value!r}, not {expect}")
                    elif expect is _finite:
                        if not (type(value) is float and math.isfinite(value)):
                            found.append(f"{where}: {engine} {value!r}, not finite")
                    elif not (type(value) is float and math.isnan(value)):
                        found.append(f"{where}: {engine} {value!r}, not NaN")
    finally:
        for model in models:
            _release_all(model)
            model.close()
    return found


@pytest.mark.cython
def test_a_nan_sent_to_a_compiled_cap_or_residual_stays_nan(nan_build, tmp_path):
    """Compiled, a NaN that reaches a cap, a clamp or a floor stays NaN, and a check fails
    a residual NaN at either end of its range and a count left NaN at the frame's end, as
    in modelx (:func:`test_a_nan_that_reaches_a_cap_stays_nan`,
    :func:`test_a_check_fails_a_residual_that_is_not_a_number`,
    :func:`test_the_count_check_fails_a_count_left_that_is_not_a_number`).

    ``min`` and ``max`` keep their first argument unless a later one compares past it, and
    no comparison with NaN holds, so each cap, written with its bound second, keeps a NaN
    that reaches it: the mortality and surrender caps; the dynamic clamp returns a NaN
    before it clamps; and each floor takes the value itself where it is NaN: the cost of
    insurance's, the benchmark's, the 特別積立金's, the uplift's and its ratchet's, the
    解約控除's, the SINGLE death benefit's and the cohort's two net of the advance
    (:data:`NAN_CAPS`).  Compiled, each is a C comparison of two doubles, which must keep
    Python's order: a ``fmin`` or a bound first would turn the NaN into the bound.  No
    input the model accepts sends a NaN there, nor makes a residual NaN at one month, so
    the build of :func:`nan_build` feeds each cell of :data:`NAN_CAPS` NaN in every month,
    each residual NaN at either end of its check's range, and the count in force NaN at
    the frame's end (:data:`NAN_FEEDS`), all in one child (:func:`_fed_compiled`): every
    call of each row of :data:`NAN_CAPS` must give the float NaN, or a finite count where
    the row asks one; each check of :data:`CHECKS` must be the bool False with its
    residual NaN at the first and at the last month of its range, on the twin of S's
    SINGLE point without a target, so that a compiled loop a month short, or late, fails;
    and with the count NaN at the frame's end, the count check False and every other
    True; each in modelx on the same copy at the same feed alike.
    """
    product, package = nan_build
    feeds = {feed: place for place, feed in enumerate(NAN_FEEDS, start=1)}
    rows = [(cap, feeds[cell], s_point,
             [(name, args, want[0] if want else None) for name, args, *want in calls])
            for cap, cell, _, s_point, calls in NAN_CAPS]
    rows += [(f"{check}, its residual NaN where {NAN_WHERE[formula]}",
              feeds[(resid, formula)], 8, [(resid, formula, None), (check, (), False)])
             for check, resid, *ends in NAN_CHECKS for formula in ends]
    rows.append(("the count left NaN at the frame's end",
                 feeds[("pols_if", _nan_at_the_frame_s_end)], 8,
                 [("pols_if", _nan_at_the_frame_s_end, None),
                  *[(check, (), check != "check_pols_roll_fwd") for check in CHECKS]]))
    assert len(rows) == len(NAN_CAPS) + 2 * len(CHECKS) + 1
    found = _fed_compiled(product, package, rows, tmp_path)
    assert not found, "\n".join(found[:40])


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
CASE_FILES = {"model_point_file": TABLE, "mort_table_file": MORT, "lapse_table_file": LAPSE,
              "charge_table_file": CHARGE, "fx_path_file": PATHS}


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
# the refusal test cannot set compiled: a bound is truncated as it is set, 10.5 to 10, and a
# NaN or an infinity cannot be set at all, which raises as it is set.  The Projection
# docstring and model-sec.md say to set each bound whole; the refusal test holds what the
# compiled model does with each such value (UNHELD), and compares every other case.  Data
# has two: the horizon and read_last_mth, the last month the paths are held to.
INT_REFERENCES = (*BOUNDS, "Data.future_horizon_mth", "Data.read_last_mth")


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


def _reading(table, readers):
    """The labels of ``table``'s points that read a Reference of :data:`REFERENCES`'
    ``readers``, by the columns :data:`REFERENCE_READERS` reads them by."""
    column = {"target": table["target_on"], "dyn": table["dyn_lapse"],
              "apl": table["apl_on"], "level": table["shape"] == "LEVEL",
              "single": table["shape"] == "SINGLE"}[readers]
    return list(table.index[column.astype(bool).to_numpy()])


# Codes no cell takes inside the caches spec_sec.py sizes, which each coded cell refuses by
# its own formula, ValueError("invalid timing") or ValueError("invalid kind"), in both
# engines, as (call, arguments), on the anchor cell's twin: the fund's timings in the
# count, 4 and 8, the count's in the fund, 0 and 3, and the kinds past ALL, 3 and 8,
# inside the width the timings' 9 gives every cache of t and a code, in the first month
# and in the caches' last, 1,489.
CODES_IN_CACHE = [("pols_if_at", (0, 4)), ("pols_if_at", (0, 8)), ("pols_if_at", (1489, 8)),
                  ("av_pp_at", (0, 0)), ("av_pp_at", (0, 3)), ("av_pp_at", (1489, 3)),
                  ("claims", (0, 3)), ("claims", (0, 8)), ("claims", (1489, 8))]

# Projection's idx past the extract's last row, 28, and -1, beside the last row, 27, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(28, "point_id", ()), (28, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (27, "point_id", ()),
             (27, "proj_len", ()), (27, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (the committed point, call, arguments, what modelx does): a month either side
# of the t cache, 1,490 and -1, of the cash flow and of each array's one reader, the
# mortality table's, the lapse table's, the 低解約返戻金 ramp's, on the point that elects
# it, and the path's, on the point on the path, each of which modelx answers outside cover
# with its value there, the path past its last month with its last level; and a code past
# the caches' width of each coded cell, which modelx refuses (JPLIB-SEC-PLAN.md §4,
# *Decided at the review of M6*).  The charge table's vectors are read at the shape's row
# alone, by no month.
COMPILED_ONLY = [
    (1, "net_cf", (1490,), ("ok", 0.0)), (1, "net_cf", (-1,), ("ok", 0.0)),
    (1, "coi_rate", (1490,), ("ok", 0.0)), (1, "coi_rate", (-1,), ("ok", 0.0)),
    (1, "lapse_rate_base", (1490,), ("ok", 0.0)), (1, "lapse_rate_base", (-1,), ("ok", 0.0)),
    (2, "low_cv_rate", (1490,), ("ok", 1.0)), (2, "low_cv_rate", (-1,), ("ok", 1.0)),
    (7, "fx_rate", (1490,), ("ok", 120.0)), (7, "fx_rate", (-1,), ("ok", 0.0)),
    (1, "pols_if_at", (0, 9), ("raised", "ValueError: invalid timing")),
    (1, "av_pp_at", (0, 9), ("raised", "ValueError: invalid timing")),
    (1, "claims", (0, 9), ("raised", "ValueError: invalid kind")),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits of the other inputs, the References, [(position, cell, arguments)], the Data
    cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another; a case that edits the
    committed table edits it first, by its own labels, and is then relabelled.  A
    position, not a label, since a table ``Data`` refuses has no keys to give: each is the
    row's place in the table written, ``Projection``'s ``idx``, which the test indexes
    ``Projection`` by in modelx too.  A case that sets an int Reference to a value the
    compiled model cannot hold as set is left out (:func:`_held_compiled`), and held by
    itself instead (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))
    everyone = range(len(committed))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def at(point):
        return list(committed.index).index(point)

    def frame(point):
        return [(at(point), cell, ()) for cell in ("result_cf", "proj_len")]

    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        if _held_compiled(refs):
            cases.append((case, extract(edit), None, refs, frame(point), ()))
    for case, mort, edit, refs, point, message, _ in COVER_PAST:
        if message is not None and _held_compiled(refs):
            tables = mort if isinstance(mort, dict) else (None if mort is None
                                                          else {MORT: mort})
            cases.append((case, extract(edit), tables, refs, frame(point), ()))
    for case, edit, paths, point, message, _ in UNPRICED:
        if message is not None:
            cases.append((case, extract(edit), None if paths is None else {PATHS: paths},
                          {}, frame(point), ()))
    for case, edit, refs, point, message in HISTORY:
        if message is not None:
            cases.append((case, extract(edit), None, refs, frame(point), ()))
    for case, ref, value, readers, outcome in REFERENCES:
        if outcome == "refused":
            cases.append((case, extract(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in _reading(committed, readers)],
                          ()))
    for case, ref, value, _ in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            cases.append((case, extract(), None, {ref: value},
                          [(i, "result_cf", ()) for i in everyone], ()))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(at(point), "result_cf", ())],
                      (cell,)))
    for case, edit, refs, point, _ in REFUSALS_BY_LABEL:
        if _held_compiled(refs):
            cases.append((f"by its label: {case}", edit(extract(), relabel[point]), None,
                          refs, [(at(point), "result_cf", ())], ()))
    for case, file, edit, point, reader, opening, _ in BELOW_THE_TABLE:
        twin = at(_label(committed, "twin", point, 0))
        cases.append((case, extract(), {file: edit}, {},
                      [(twin, cell, (0,)) for cell in (reader, *opening)]
                      + [(twin, "proj_len", ())], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), None, {}, [(NOT_HELD_POINT - 1, cell, args)],
                          ("point_id",)))
    cases.append(("a code no cell takes, inside the caches", extract(), None, {},
                  [(at(1), cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, refs, edit, edits, s_point, cell, args in OVERFLOWS:
        twin = at(_label(committed, "twin", s_point, 0))
        cases.append((case, extract(edit), edits, refs,
                      [(twin, cell, args), (twin, "result_cf", ())], ()))
    for case, s_point, cell, args in ZERO_DIVISORS:
        twin = _label(committed, "twin", s_point, 0)
        tiny = _then(*(_set(column, [twin], value) for column, value in TINY.items()))
        cases.append((case, extract(tiny), None, {},
                      [(at(twin), cell, args), (at(twin), "result_cf", ())], ()))
    future = at(_label(committed, "future", 7, -13))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), None,
                          {"Data.future_horizon_mth": horizon}, [(future, "result_cf", ())],
                          ("model_point_table",)))
    for value, kind in READ_LASTS:
        if kind is not None and _held_compiled({"Data.read_last_mth": value}):
            cases.append((f"read_last_mth at {value!r}", extract(), None,
                          {"Data.read_last_mth": value},
                          [(0, "result_cf", ()), (future, "result_cf", ())],
                          ("model_point_table", "fx_path_last", "fx_path_array")))
    return cases


def _unheld(value):
    """What the compiled model does as an int Reference is set to ``value``, NaN or an
    infinity: the error Python's ``int()`` of it raises."""
    if math.isnan(value):
        return ("raised", "ValueError: cannot convert float NaN to integer")
    return ("raised", "OverflowError: cannot convert float infinity to integer")


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each bound written with a fraction, from
# NONFINITE_DOMAINS, the horizon written with one, from HORIZONS, and read_last_mth, from
# READ_LASTS, held truncated toward 0, 10.5 as 10, 12.5 as 12, 1,489.5 as 1,489 and -0.5
# as 0, which modelx refuses as not whole; and each not finite, from NONFINITE_DOMAINS and
# REFUSALS_BY_LABEL, and the horizon and read_last_mth not finite, from HORIZONS and
# READ_LASTS, which modelx refuses by name, raising as it is set.  The refusal test holds
# it to every value of an int Reference its cases leave out, and to no other.
UNHELD = [*[(ref, 10.5, ("ok", 10)) for ref in BOUNDS],
          ("Data.future_horizon_mth", 12.5, ("ok", 12)),
          ("Data.future_horizon_mth", -0.5, ("ok", 0)),
          ("Data.read_last_mth", 1489.5, ("ok", 1489)),
          ("Data.read_last_mth", -0.5, ("ok", 0)),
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
    case of :data:`MALFORMED`, refused by a projection and by the ``Data`` reader that
    checks the table; every case of :data:`NOT_ISSUED`, each bound written as a whole
    float among them, every cover of :data:`COVER_PAST` the tables cannot give, every
    point of :data:`UNPRICED` the model cannot price and every history of :data:`HISTORY`
    the contract does not give, by ``result_cf`` and ``proj_len``; every Reference of
    :data:`REFERENCES` off its domain, by the frame on every point that reads it, and
    every one of :data:`NONFINITE_DOMAINS` the compiled model can hold, on every point;
    every case of :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks
    the table, so that a compiled ``Data`` cell refuses each value its modelx cell
    refuses; each refusal of :data:`REFUSALS_BY_LABEL` naming its point by its label; each
    reader of :data:`BELOW_THE_TABLE` asked below its table, and each cell that opens on
    it, at the first month, and ``proj_len()``; a label the vectors cannot hold, by
    ``Data.point_id`` (:data:`NOT_HELD`); the codes of :data:`CODES_IN_CACHE`, inside the
    caches, which each coded cell refuses by its own formula; the powers of
    :data:`OVERFLOWS` past the largest float, where the cell calls Python's own power
    where C's gives an infinity, so that it raises the platform's ``OverflowError`` as
    modelx does, where it would carry an infinity on; the divisor of
    :data:`ZERO_DIVISORS` brought to 0, which the cell checks first, raising Python's
    words, not Cython's; and ``Data``'s ``future_horizon_mth`` below the future point,
    at 0, below 0 and not finite, by a projection and by the reader, a ``Data`` Reference
    set as a ``Projection`` one is, and its ``read_last_mth`` below 0
    (:data:`READ_LASTS`), by projections and by the cells that read it.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, of the cash flow and of each array's one reader,
    and a code past the caches' width of each coded cell, each raising ``IndexError``
    compiled, beside what modelx does.  And ``Projection``'s ``idx`` at the table's edges
    (:data:`IDX_EDGES`): one past the last row raises ``IndexError`` in both engines,
    compared by its type, the words being each engine's own, and ``-1`` is the last row
    in both, its every outcome the last row's and modelx's, which a build without bounds
    checks, or without Python's negative indices, would part from.  And the bounds, the
    horizon and ``read_last_mth`` of :data:`UNHELD`, set as the compiled model cannot hold
    them, which it truncates or refuses as they are set, as the Projection and ``Data``
    docstrings say: every value of an int Reference the cases above leave out, the values
    of :data:`HORIZONS` and :data:`READ_LASTS` among them, and no other
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the five files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    committed = _committed()
    extract = committed.rename(index=dict(zip(committed.index, EXTRACT_LABELS)))
    position = {point: list(committed.index).index(point) for point in committed.index}
    cases.append(("compiled only", extract, None, {},
                  [(position[point], cell, args) for point, cell, args, _ in COMPILED_ONLY],
                  ()))
    cases.append((IDX_CASE, extract, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    _compiled_case(build, root / "base")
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
    got = _run_cases(root / "base", build.package.name, jobs, tmp_path)
    found, refused, edges = [], 0, {}
    only = iter(COMPILED_ONLY)
    for (case, *_, calls, data), (files, *_), (want, want_data), (have, have_data) in zip(
            cases, jobs, wants, got, strict=True):
        have = [_named(did, files) for did in have]
        have_data = [_named(did, files) for did in have_data]
        for (idx, cell, args), modelx_did, compiled_did in zip(
                calls, want, have, strict=True):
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
        if idx == -1 and outcomes != edges[27, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[27, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert refused == sum(len(calls) + len(data) for *_, calls, data in cases[:plain])
    left_out = {case for case, _, refs, *_ in NOT_ISSUED if not _held_compiled(refs)}
    left_out |= {case for case, ref, value, _ in NONFINITE_DOMAINS
                 if not _held_compiled({ref: value})}
    left_out |= {case for case, _, refs, *_ in REFUSALS_BY_LABEL if not _held_compiled(refs)}
    assert left_out == {
        *(f"{ref} at {case}" for ref in BOUNDS
          for case in ("NaN", "infinity", "minus infinity", "a fraction")),
        "a bound not whole"}, left_out
    unheld = {(ref, repr(value))
              for refs in (*(refs for _, _, refs, *_ in NOT_ISSUED),
                           *({ref: value} for _, ref, value, _ in NONFINITE_DOMAINS),
                           *(refs for _, _, refs, *_ in REFUSALS_BY_LABEL),
                           *(refs for _, _, _, refs, *_ in COVER_PAST),
                           *(refs for _, _, refs, *_ in HISTORY),
                           *({"Data.future_horizon_mth": horizon}
                             for horizon, kind in HORIZONS if kind is not None),
                           *({"Data.read_last_mth": value}
                             for value, kind in READ_LASTS if kind is not None))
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
STACK_KIB = (128, 192, 256, 288, 320, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300


def _every_shape_rows():
    """The contract's longest frames, and each chain head on a row of its own.

    The rows of :func:`_longest_rows`, the LEVEL shape from 6, paying for life and for
    240 months, and the SINGLE shape from 0, a female to her terminal age, each issued now
    and 120 months on, each copied once for each of :data:`CHAIN_HEADS` its shape runs
    (:data:`LEVEL_ONLY` on the LEVEL shape alone), under a label of its own, so that each
    head runs cold on an ItemSpace of its own: the cash flow, each count strand, the APL's
    aggregate advance in the terminal age's first month (:data:`HEAD_BEFORE_LAST`), the
    count before new business, the fund, its benchmark and the uplift.  The uplift's
    copies go into a table of their own, read on the charge table without the LEVEL
    保障部分 (:func:`_no_coi`), as the cold-chain test reads them.  Returns ``(rows, uplift,
    heads)``, the two tables and each head ``(label, cell, its timing or None, the row's
    proj_len(), its t_entry())``.
    """
    rows, frames = _longest_rows()
    top = int(_committed().index.max()) + 100
    copies, uplift, heads = [], [], []
    for label, shape, months, entry, _ in frames:
        for cell, timing in CHAIN_HEADS:
            if shape != "LEVEL" and cell in LEVEL_ONLY:
                continue
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            (uplift if cell == "idb_pp" else copies).append(row)
            heads.append((top, cell, timing, months, entry))
    return pd.concat(copies), pd.concat(uplift), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_shape_rows`: the contract's longest frames, the LEVEL
    shape from 6 paying for life and for 240 months, and the SINGLE shape from 0, a female
    to her terminal age, each issued now and 120 months on, frames of 1,296 and 1,416
    months and of 1,368 and 1,488, on the mortality table carried down to 0
    (:func:`_extended`).  Each chain head of :data:`CHAIN_HEADS`, cold in the last month
    of the frame, the APL's advance in the terminal age's first month, each on a row of
    its own, the uplift on the charge table without the LEVEL 保障部分, runs its chain one
    cell a month back to ``t_entry()``, as many cells deep and at most
    :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): 1,367 months on
    the SINGLE rows, the deepest chain the contract admits.  Compiled each runs on the C
    stack, which the interpreter's recursion limit does not count.  1 MiB is the stack
    MSVC gives an executable's main thread unless the executable asks for more: a host
    that embeds Python, where python.exe itself asks for 2,000,000 bytes.  A thread whose
    stack is reserved at 1 MiB stands in for it on every platform
    (``jp_sec_support.run_compiled``), and in one each call runs cold and returns modelx's
    number, identically on x86-64 (``jp_sec_support.exact_here``) and to 1e-12 elsewhere.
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
    rows, uplift, heads = _every_shape_rows()
    tables = {"shipped": (rows, {MORT: _extended}),
              "uplift": (uplift, {MORT: _extended, CHARGE: _no_coi})}
    folders, jobs, want, chains = {}, {}, {}, {}
    for tag, (table, edits) in tables.items():
        folder = _compiled_case(build, tmp_path / tag, table, edits=edits)
        model = mx.read_model(folder, name=_name(f"longest_{tag}"))
        try:
            calls = {}
            for label, cell, timing, months, entry in heads:
                if label not in table.index:
                    continue
                key = _key(model, label)
                proj = projection(model, key)
                assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
                last = months - 1 - HEAD_BEFORE_LAST.get(cell, 0)
                args = (last,) if timing is None else (last, _code(proj, timing))
                chains.setdefault(cell, []).append(last - entry)
                calls[key] = [(cell, args)]
                want[tag, key] = proj.cells[cell](*args)
                del proj
                _release(model, key)
        finally:
            _release_all(model)
            model.close()
        folders[tag], jobs[tag] = folder, {"refs": {}, "calls": calls}
    assert set(chains) == {cell for cell, _ in CHAIN_HEADS}, chains
    assert max(max(lengths) for lengths in chains.values()) == 1367, chains

    def child(timeout, **where):
        runs = {}
        for tag, folder in folders.items():
            try:
                runs[tag] = run_compiled(folder.parent, build.package.name, jobs[tag],
                                         timeout=timeout, **where)
            except subprocess.TimeoutExpired:
                runs[tag] = {"exit": f"none, timed out after {timeout} s", "stderr": ""}
        return runs

    runs = {f"a {kib} KiB thread": child(ASSERTED_TIMEOUT if kib == 1024
                                         else BRACKET_TIMEOUT, stack_kib=kib)
            for kib in STACK_KIB}
    runs["the main thread"] = child(ASSERTED_TIMEOUT, main_thread=True)

    def outcome(where):
        exits = {run["exit"] for run in runs[where].values()}
        return 0 if exits == {0} else next(e for e in exits if e != 0)

    ran = [kib for kib in STACK_KIB if outcome(f"a {kib} KiB thread") == 0]
    late = [kib for kib in STACK_KIB
            if str(outcome(f"a {kib} KiB thread")).startswith("none")]
    record = (f"the compiled cold chains at the longest cover ran on a thread of "
              f"{ran or 'no size'} KiB and not of "
              f"{[kib for kib in STACK_KIB if kib not in ran]} KiB"
              f"{f', timed out at {late} KiB' if late else ''}; on the main thread "
              f"{'they ran' if outcome('the main thread') == 0 else 'they failed'}")
    warnings.warn(record, UserWarning)
    for where in ("a 1024 KiB thread", "the main thread"):
        for tag, got in runs[where].items():
            assert got["exit"] == 0, (
                f"the compiled model's deepest cold calls failed on {where}, exit code "
                f"{got['exit']} ({record}):\n{got['stderr']}")
            assert all(got["compiled"].values()), got["compiled"]
            for (on, key), value in want.items():
                if on != tag:
                    continue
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
early = p[8]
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
    which moves ``expenses(12)`` on every point in cover from the valuation date's first
    anniversary: the base ``Projection``, the anchor cell's twin at ``idx`` 0, the anchor
    cell in force 125 months at ``idx`` 8, made before, and the 低解約返戻金 point in force
    228 months at ``idx`` 10, made after, so that a modelx-cython that began to clear
    caches would be seen here, and the advice changed with it.  A compiled value meets
    modelx's as C4 holds it (:func:`_as_modelx`), and one the compiled model kept, its own
    value of before, identically.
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
        assert [label for label in model.Data.model_point_table().index[[0, 8, 10]]] == [
            _label(_committed(), *row) for row in (("twin", 1, 0), ("derived", 1, 125),
                                                   ("derived", 2, 228))]
        before = (p.expenses(12), projection(model, 8).expenses(12))
        p.inflation_rate = 0.0
        fresh = (p.expenses(12), projection(model, 8).expenses(12),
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
    modelx's: point 9's description, the anchor cell in force 125 months, its first twelve
    rows and counts; the APL point's, in force 5 months, its cohort and its advance
    carried; and the block's lines for each point, its first twelve rows and its first
    twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    apl = _label(_committed(), "derived", 6, 5)
    for args in (("9",), (str(apl),), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "9", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
