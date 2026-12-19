"""In-force tests for WholeLife_JP_SEC: the splice, future business, counts, regeneration.

``WholeLife_JP_SEC`` is ``WholeLife_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M3, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1).  It runs on two clocks: ``t`` counts months from the valuation date, the same month for
every model point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at the
valuation date, in any month of any policy year, one issued at it, or one to be issued
after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with its paying count
and, beside it, its 自動振替貸付 (APL) cohorts by entry anniversary in a companion,
``apl_cohort_sec.csv``, a vector whose length the point decides; with the 契約者貸付 and each
cohort's balance at two instants, the anniversary on or before the valuation date and the
start of month 0; with the 払済保険金額 where its conversion came before; and with the basis
fixed at issue, ``i_cv``, ``acq_dedn_rate`` and ``i_std``, its own.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``WholeLife_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every golden
of ``test_whole_life_jp.py`` holds on this model with no number copied.  The conventions
also hold the SEC family's other rules: every frame opens at ``t = 0``, ``pols_if`` is the
``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new business, new business
enters once, and nothing happens before issue.  This module holds the rest of the plan's
tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's, in
  ``result_pols`` and in ``result_val`` from the anniversary on or before ``d``.  The months
  straddle the product's events (JPLIB-SEC-PLAN.md §6.3): the first anniversary and cohort,
  an APL cohort exhausted, the dividend, the conversion, the cliffs, the dynamic surrender,
  the draw and the loan excess, and each point's last months.  Six variants of S's points,
  in a copy of S's table, add a 終身払 APL point issued at 15, the APL with a conversion and
  with a loan that outgrows its value, a female APL point, mortality past its cap, and
  dynamic surrender with the APL.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to its base,
  at the longest cover of each premium shape; and no cell a chain recurses through formats
  a refusal.
* T4, the count algebra: the count rolls forward through new business, decrements, APL
  exhaustions and the loan excess; ``result_pols`` is S's report with the new business
  beside it; multiplying ``policy_count`` and every APL cohort's count by 2.5 multiplies
  every flow and every counted cell by 2.5 and moves no per-policy value; and the checks,
  whose tolerances scale with the count on the books, close on ten billion policies.
* T5, validation: each malformed row of the table or of the companion is refused as it is
  read, naming its point or its line; each assumption table, malformed or holding a value
  that is not a number in its range, is refused before a value of it is read, and a read
  beyond the mortality table is refused naming the point; the future horizon is a Reference
  that bounds future business; a point past its cover, one the contract does not issue, one
  whose mortality table runs past the contract's terminal age, one whose cohorts are not
  exactly those it reached, one whose mid-year history the contract does not give, and one
  under a Reference off its domain are refused by the frame, each just past its bound; the
  edges of the interface and of each bound are accepted; and so is every state
  ``WholeLife_JP_S`` reaches, on each set of inputs on which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and ``apl_cohort_sec.csv``
  are what the generator makes of ``WholeLife_JP_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; each balance read and not recompounded from issue, at another
  loan rate (UKLIB-SEC-PLAN.md K14); a test already made at the valuation date's
  anniversary left made, and one at it made at today's rate (D6); the cohort counts read;
  the 払済保険金額 read; the basis the point's own (K17); expense inflation on the valuation
  clock; acquisition and the initial commission on new business, renewal commission, the
  premiums, the cliff and the dividend on the policy clock; the caps and a NaN that reaches
  a bound; each check failing a residual that is not a number at either end of its range;
  the death benefits floored where a balance passes the sum assured; the clawback switched
  off; the values outside cover; the block; an in-force extract, on which each kind of
  the frame's refusals names its point by its label; each input read out of order; the
  runner; the docstrings; the shared input tables; and what the default grid reaches.
* The C step's representation, in modelx: the claims total, a code of its own, and the APL
  cohorts' sums, the sums ``WholeLife_JP_S`` takes with ``sum``, are S's bits, written out
  as ``sum`` compensates from Python 3.12: Python 3.11's ``sum`` adds left to right, and
  there S's cohort sums part from these, so their bits skip, naming 3.11, and the rest is
  held; each decode is S's reading of its text, on every value a column can hold; each
  padded array holds NaN where no file does, and its one reader refuses a key outside it,
  at both ends, the cohorts' three columns among them; each ``Data`` vector is the int64
  or float64 its docstring states, and the docstrings' tables state each vector's shape
  and source and each code's value; each parameterless cell returns a Python number; the
  spec's sizes and the sample's recursion limit are what their comments derive; the runner
  rebuilds exactly when a source is newer; what the vectors cannot hold, or a cell cannot
  take, is refused; and a zero divisor and a power past the largest float raise Python's
  own error.
* C4's also: the spec's ``c4_also``, which C4 passes on every compiled comparison, asks
  every code each cell of a code takes, in every month, and the two cells no formula
  reads, ``cum_prem_pp`` at every anniversary and ``apl_advances`` at every cohort the
  frame can hold, which the full sweep leaves unasked (UKLIB-SEC-PLAN.md, M15); the
  splice's class holds it to what each row takes in modelx, row by row.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's extremes, where the cap on mortality binds, on the history tests' rows
  under their own References, on keys written as floats and on assumption tables longer
  than the contract, each with the model's ``also``; each 2-D cache unpickled through a
  temporary of its own shape; every check failing a residual that is not a number; the
  refusals, message for message; the deepest cold call of each chain on a 1 MiB stack; a
  Reference set late; and the runner.  ``test_compiled_conventions_jp.py`` holds C3, C4 on
  the committed points, with the same ``also``, and the release.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, about 250 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  So do the slower tests' other cases (``GRIDS``), as in
uklib's IP_UK_SEC module: over the committed points, the cold sweep among them, the default
run takes four among which every flow and counted cell is nonzero (``CORE_POINTS``), two
where a test asks only how a table is read (``KEYED_POINTS``), or two where it asks only
that a scaling work or a block sum (``LIGHT_POINTS``), and the full grid the rest; the cold
chains run on one premium shape by default and on the other three with the full grid; the
every-state test takes one set of inputs on the four points whose state is more than a
count, at the edges of each window, by default, and two sets on every point and variant,
at every anniversary and the months either side of it, with the full grid; and so on, each
test's docstring saying which.  They are never dropped: one leg of the CI matrix sets it,
and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_whole_life_jp_sec.py`` runs them alone.

**What the module holds** (JPLIB-SEC-PLAN.md J6).  The splice's two models are read for the
class of tests that read them (``TestTheSplice``), first, and closed as it ends, before the
committed model is swept; S as shipped, swept, is read for its own class (``TestBesideS``)
and closed as that ends.  Each splice row is released once it has been read
(``_release``), as ``run_sec.py --block`` releases its points, and so is each committed
point once the cold sweep, of the core by default, has run (``sec_read``), each test
recomputing the points it reads.
The splice's S points are swept as the cases first need them (``_swept``), so the default
run sweeps only the core's.  Each swept model is frozen out of the collector (``_freeze``),
so that the collections after it do not scan it, and a class's fixture releases its models'
points as it closes them (``_release_all``), so that their memory serves the tests after
it.

Every test keeps four rules.  Each model is read under a name of its own and closed.  No
test writes inside the library tree: every changed input goes through
``jp_sec_support.temp_inputs`` into a temporary directory, because a CSV added beside the
models, even briefly, would fail a concurrent ``test_every_csv_beside_the_model_is_actually_read``.
No test indexes ``Projection`` by hand: the keys come from ``jp_registry.point_keys`` and
the ItemSpaces from ``jp_registry.projection``, and a generated row is found by what it is,
its kind, its S policy and its month (``_row``), so neither a renumbered table nor the C
step's positions can point a test at the wrong row.  And a timing or a kind is passed
through ``_code``, which gives the model's int Reference of its name where the model has
one, as at stage ``"EC"`` it does, and the string at stage ``"E"``, as it did; every
comparison with S passes ``jp_sec_support.codes``, S's names to the model's codes, and the
spec's ``twin_arg_map``.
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

from jp_registry import model_path, point_keys, projection
from jp_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from jp_sec_support import (
    compiled_case, compiled_mismatches, exact_here, reporting_cells, run_compiled,
    spec_c4_also)
from jp_sec_support import _WHOLE_LIFE_CODED, _whole_life_c4_also

SEC, TWIN = "WholeLife_JP_SEC", "WholeLife_JP_S"
TABLE, COHORT = "model_point_table_sec.csv", "apl_cohort_sec.csv"
MORT, LAPSE = "mort_table.csv", "lapse_table.csv"
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, M30, 低解約返戻金型, 15-year premium term
# (1); the same cell on the ordinary form (2) and paying for life, 終身払 (3); F45, 20-year
# term, 払済保険 from policy year 10 (4); the APL on the suppressed form (5) and on the
# ordinary (6), a default rate of 1%; the 契約者貸付, 90% in policy year 40 (7); dynamic
# surrender, the cliff's spike at 0 (8); M60, 10-year term, the 5年ごと利差配当 and a mortality
# factor of 0.85 (9); and M80, 終身払, the oldest issue age (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# T2's months (JPLIB-SEC-PLAN.md §6.3).  On every point: 1, the first month after issue;
# 11, the last month before the first anniversary, its balances and cohorts still at
# issue's; 12 and 13, the first anniversary and the month after, the first renewal premium,
# an APL point's first cohort to advance and the second lapse year; 60, a dividend year's
# next; 120, point 9's cliff and a renewal anniversary on every other; 178, the month
# before a 15-year term's last month; 179 to 181, the cliff of a 15-year term, its last
# premium month's surge and the month after; 300 and 600, deep in
# the frame; and each point's own last months, T - 13, the anniversary at omega - 1, T - 12
# and T - 1, the terminal month.  On the points that hold an event: point 4's conversion at
# policy month 108, 96 and 107 to 109 and 115 after it; the APL points' cohorts, 24, 25 and
# 30 on point 5, whose cohort entering at 1 is exhausted at 24, and 160 and 167 to 169 on
# point 6, whose cohort entering at 1 is exhausted at 168, and on point 5 as well; point
# 7's draw at policy month 468, 467 to 469, 474, 479 and 480, and its loan excess at 624,
# 623 to 625; point 8's dynamic surrender before its cliff, 167 to 169 and 178; and point
# 9's dividend at 59, 58 and 59, and its cliff at 120, 119 and 121.  A month at or past a
# point's cover is left out.  T3's: issued one month on, which puts the policy
# anniversaries a month off the valuation years, twelve, which puts them back on, and 120,
# the horizon; and later, more than a year after the valuation date.
SPLICE_MTHS = (1, 11, 12, 13, 60, 120, 178, 179, 180, 181, 300, 600)
POINT_MTHS = {4: (96, 107, 108, 109, 115),
              5: (24, 25, 30, 160, 167, 168, 169),
              6: (24, 25, 160, 167, 168, 169),
              7: (467, 468, 469, 474, 479, 480, 623, 624, 625),
              8: (167, 168, 169, 178),
              9: (58, 59, 119, 121)}
END_MTHS = (13, 12, 1)
FUTURE_MTHS = (1, 12, 120)
LATE_FUTURES = ((6, 13), (5, 25))

# Six more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot:
#
# 11, S point 5 issued female at 15 and paying for life, 終身払, its premium the anchor's
#   [std] scaling, the published premium over the net level premium applied to this
#   cell's, ¥39,527: up to 44 APL cohorts in force at once and entry anniversaries to 98,
#   over the longest cover the contract writes, 1,177 months;
# 12, S point 5 converting to 払済保険 in policy year 10: the APL cohorts move onto the paid-up
#   sum assured, and the cohorts stop entering at the conversion;
# 13, S point 6 drawing a 契約者貸付 of 90% in policy year 20, which outgrows the value at
#   anniversary 35: the paying cohort leaves there and its APL cohorts carry on, a paying
#   count of 0 beside cohorts in force;
# 14, S point 5 female;
# 15, S point 1 with a mortality factor of 1.2, past which the table's rates from attained
#   age 108 take the annual rate past 1, capped;
# 16, S point 8, dynamic surrender with the cliff's spike at 0, with the APL at 1%.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    11: (5, {"policy_id": "WL-JP-9011", "sex": "F", "issue_age": 15, "prem_term": 0,
             "premium_annual": 39527}),
    12: (5, {"policy_id": "WL-JP-9012", "pua_year": 10}),
    13: (6, {"policy_id": "WL-JP-9013", "pol_loan_util": 0.9, "pol_loan_year": 20}),
    14: (5, {"policy_id": "WL-JP-9014", "sex": "F"}),
    15: (1, {"policy_id": "WL-JP-9015", "mort_adj": 1.2}),
    16: (8, {"policy_id": "WL-JP-9016", "default_rate": 0.01}),
}
VARIANT_MTHS = {11: (13, 25, 121, 481, 600, 1105, 1176),
                12: (96, 107, 108, 109, 115, 300),
                13: (168, 229, 234, 240, 420, 421, 600),
                14: (30, 167, 168, 180, 996),
                15: (935, 936, 937, 948),
                16: (167, 168, 178, 181)}

# The terminal age of the shipped mortality table, by sex, where the frame ends.
OMEGA = {"M": 109, "F": 113}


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
    """The months of cover from issue of an S row: WholeLife_JP_S's proj_len(), on its
    columns, ``12 (omega - x) + 1``."""
    return 12 * (OMEGA[row["sex"]] - int(row["issue_age"])) + 1


COVER = {p: _cover(row) for p, row in _s_table_with_variants().iterrows()}

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last ones, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *POINT_MTHS.get(p, ()),
                                  *(COVER[p] - e for e in END_MTHS)})
                 if 0 < d < COVER[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for: the
# fewest among which the core-reach test finds every property and branch the full grid
# reaches.  The rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the anchor cell in its second month",
    ("derived", 1, 12): "the first anniversary: a premium at t = 0, lapse year 2",
    ("derived", 1, 180): "払込満了 at t = 0: the cliff's surge in month 0",
    ("derived", 1, 948): "the anchor cell in its terminal month",
    ("derived", 4, 107): "the month before the conversion",
    ("derived", 4, 108): "the conversion at t = 0, made at today's basis",
    ("derived", 6, 168): "the ordinary APL point: cohort 1 exhausting at t = 0",
    ("derived", 7, 468): "the loan's draw at t = 0, at today's value",
    ("derived", 7, 624): "the loan excess at t = 0: the paying cohort leaves",
    ("derived", 9, 119): "the 10-year term's cliff at t = 1, a dividend at t = 0",
    ("derived", 10, 300): "the oldest issue age near its terminal age",
    ("derived", 12, 115): "the APL after its conversion: the cohorts on the paid-up sum",
    ("derived", 13, 421): "a paying count of 0 beside APL cohorts in force",
    ("derived", 13, 234): "the APL and a loan mid-year in its draw's year",
    ("derived", 15, 937): "mortality past its cap",
    ("derived", 16, 178): "dynamic surrender with the APL",
}
CORE_FUTURES = {
    (1, 12): "issued a year on, its anniversaries on the valuation years",
    (5, 120): "the APL point at the horizon",
    (3, 1): "終身払, issued a month on, its anniversaries a month off them",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# The tests that run over every committed point, and the cold sweep (sec_read), run the
# core's by default and the rest on the full grid (GRIDS), as uklib's IP_UK_SEC does: the
# suppressed APL point at 30, its cohorts carried and entering, its cliff in the frame; the
# loan point at its excess; the dividend point at a declaration; and the ordinary APL point
# issued 13 months on, each by what it is, among which every flow and every counted cell is
# nonzero (CORE_POINTS, below the helpers).
CORE_ROWS = (("derived", 5, 30), ("derived", 7, 624), ("derived", 9, 59),
             ("future", 6, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The full grid alone, for the modelx tests that run _longest_rows cold, each row ten
# seconds and more, which the compiled stack test runs in its shard by default (J6).
FULL_GRID = [pytest.param("full", id="full", marks=FULL_ONLY)]

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input WholeLife reads on the valuation clock (D7): S
# inflates from issue and SEC from the valuation date, so at the shipped 1% the expenses of
# a point opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.
# The clock itself is then asserted on its own, at the shipped rate.  There is no scenario
# table and no mortality improvement, so no input table moves with d, and every module
# that ships off is on in the points and variants that switch it on; no Reference ships
# off.  i_loan applies from the valuation date in SEC and from issue in S, so the splice
# leaves it as shipped in both, the same rate before and after d, and the history tests
# change it at the valuation date.
SPLICED_REFS = {"inflation_rate": 0.0}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  pols_exit_cum restarts at t_entry(), the count on the books,
# where S's counts from issue, and result_val starts at the anniversary on or before the
# valuation date, where S's starts at issue: both are compared otherwise, the first by its
# increments and the second from that anniversary on (_compare).
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "pols_exit_cum",
                                                      "result_val"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The balances and tests keyed by an anniversary, which carry state: a row restated at
# month d carries them from d0 = d // 12, the anniversary on or before d, and reads no
# anniversary before it.  So a comparison with S skips S's keys before d0 (_splice_map).
ANNIV_STATE = frozenset({"loan_pp", "loan_apl_pp", "apl_fires"})

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_decrement_sum_resid",
                       "check_pol_val_roll_fwd_resid", "check_reserve_identity_resid",
                       "check_loan_roll_fwd_resid", "check_net_cf_resid"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate_base",
                   "lapse_rate", "lapse_rate_mth", "lapse_dyn_factor", "default_rate")

# The cells that scale with the count: policy_count and every APL cohort's.  Every other
# cell is a per-policy amount, a balance, a value, a rate, a clock or a flag, and must not
# move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_if_pay", "pols_pay_bef_decr", "pols_default", "pols_apl_init", "pols_apl_in",
    "pols_if_apl", "pols_apl_exit_at", "pols_apl_carried", "pols_apl", "pols_apl_exit",
    "pols_loan_exit", "pols_death", "pols_lapse_base", "pols_lapse_spike", "pols_lapse",
    "pols_exit_cum", "premiums", "claims", "claim_expenses", "expenses", "commissions",
    "dividends", "net_cf", "check_pols_roll_fwd_resid", "check_decrement_sum_resid",
    "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the paying
# cohort and the APL's, the month's deaths, surrenders and the cliff's within them, the
# exits on the APL and on the loan, then S's rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_if_pay", "pols_apl", "pols_death",
               "pols_lapse", "pols_lapse_spike", "pols_apl_exit", "pols_loan_exit",
               "mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth",
               "lapse_spike_rate"]
RATES = RESULT_POLS[9:]

# S's four timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order, and their total, ALL, which S spells claims(t), its kind None (R12).
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_SPIKE", "AFT_DECR")
KINDS = ("DEATH", "LAPSE", "ALL")

# A code no cell takes, inside the caches' one inner width of 5: the kind 3, which claims
# refuses, ``invalid kind``, as pols_if_at refuses a timing it does not take (spec_sec.py).
UNKNOWN_KIND = 3

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age or a policy year the policy does not
# have, no default, no APL entry.  The type is part of the value: a count is a float in
# every branch and a flag a bool, because the C step types a cell by the values it returns
# (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing but BEF_NB
# and BEF_DECR, and claims at each kind and at None, all 0.0.  The counts BEF_NB and
# BEF_DECR, pols_if, the paying cohort and the cohorts carried are 0 before issue and the
# survivors of the terminal month, 0, at t = proj_len().
OUTSIDE_COVER = {
    "is_active": False, "mort_rate_base": 0.0, "mort_rate": 0.0, "lapse_rate_base": 0.0,
    "lapse_rate": 0.0, "lapse_dyn_factor": 1.0, "default_rate": 0.0, "pols_default": 0.0,
    "pols_pay_bef_decr": 0.0, "apl_entry_count": 0, "pols_apl": 0.0, "pols_apl_exit": 0.0,
    "pols_loan_exit": 0.0, "pols_death": 0.0, "pols_lapse_base": 0.0,
    "pols_lapse_spike": 0.0, "pols_lapse": 0.0, "premiums": 0.0, "claim_expenses": 0.0,
    "expenses": 0.0, "dividends": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does not
# have there.  The reads that guard themselves are held by their values in OUTSIDE_COVER.
IN_COVER_ONLY = ("duration", "policy_year", "age", "mort_rate_mth", "lapse_rate_mth",
                 "lapse_spike_rate", "is_paid_up", "sum_assured_at")

# The basis fixed at issue and the opening state, in the table's order, and the cells
# running in force and compiling add to WholeLife_JP_S's, each of which the symbol map must
# name: the label and the two decodes of the C step among them.
BASIS = ("i_cv", "acq_dedn_rate", "i_std")
STATE = ("loan_pp_prev_anniv_init", "loan_pp_init", "pua_sum_assured_init")
COHORT_STATE = ("pols_apl_init", "loan_apl_pp_prev_anniv_init", "loan_apl_pp_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "duration_init",
             "anniv_first", "t_entry", "is_active", "end_mth", "pols_new_biz", *BASIS,
             *STATE, *COHORT_STATE, "pua_held", "apl_cohorts_held", "apl_entry_count",
             "point_id", "sex_code", "is_five_year")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept, the core's by default (R2, F7).  A report evaluates each column in ascending
# t, so a forward recursion, through t - 1, finds the month before already cached: the
# committed points' sweep runs a few dozen cells deep, the anniversary loops and the value
# loops included, and passes under this limit.  A backward recursion over the frame,
# through t + 1, opens a chain as long as the frame, and the shortest committed frame longer
# than a month is 325, the loan point's, of the core.
CALL_DEPTH = 80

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
    does, so that the collections after it no longer scan the millions of objects a swept
    model holds.  The collection first means no garbage is frozen with them, and nothing
    released before it stays held.  :func:`_collector` undoes the freezes as the module
    ends; a fixture that closes its models before then releases their points first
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
    """The committed APL cohorts as the file holds them, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / COHORT)


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the APL point at 30, which reads the companion's keys, and the
# point issued 13 months on, whose duration_mth is below 0.  The full grid compares the
# rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[3]

# The committed points the default run takes where a test asks only that the count checks'
# scaling work or that the runner's block sum, not how a flow is made: the dividend point at
# 59, in force, and the APL point issued 13 months on, to be issued, on each of which every
# count check's residual at ten billion policies passes its unscaled tolerance, the second's
# count on the books read at its issue, and whose frames, of two lengths and two standings,
# the block sums.  The full grid takes the rest, the APL point at 30 and the loan point at
# its excess among them (JPLIB-SEC-PLAN.md §7, *Record — M19*, the Close's second part, the
# first finding of its review).
LIGHT_POINTS = CORE_POINTS[2], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, cohorts=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose APL cohorts
    are ``cohorts`` (the committed ones where ``None``), other inputs changed by ``edits``,
    as :func:`jp_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if cohorts is not None:
        edits[COHORT] = cohorts
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, cohort_edit=None, edits=None):
    """WholeLife_JP_SEC read from a copy whose SEC table is ``edit(_committed())`` and
    whose APL cohorts are ``cohort_edit(_committed_cohorts())``."""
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


def _refused_exactly(call, message):
    """``call()`` raises ``ValueError`` with ``message`` and nothing more, its whole line.

    For a message that ends in a number a refusal prints as the compiled model holds it, a
    bound as an int: :func:`_refused` would pass "112.0" where "112" is meant.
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
    """Evaluate on an S point what the splice compares: the sweep, and three cells more.

    :func:`jp_sec_support.sweep` reaches ``WholeLife_JP_S``'s ``pols_if_at(t, "BEF_DECR")``
    and ``"AFT_DECR"`` nowhere, since S's ``pols_if`` is a sum of its own, nor
    ``apl_advances``, which no report reads; a cell S never evaluates is compared nowhere.
    They are evaluated here, over the frame and every entry anniversary, so the splice and
    the future comparison see them too.  The scaling test runs it on SEC's points, whose
    timings are int codes (:func:`_code`).
    """
    sweep(proj)
    bef_decr, aft_decr = _code(proj, "BEF_DECR"), _code(proj, "AFT_DECR")
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, bef_decr)
        proj.pols_if_at(t, aft_decr)
    if proj.apl_active():
        for s in range(proj.prem_end()):
            proj.apl_advances(s)


def _splice_map(s_proj, month):
    """The ``arg_map`` that compares a row restated at S month ``month`` with S, on S's
    keys of the anniversary-keyed state from the valuation date on.

    The row carries its balances from ``d0 = month // 12``, the anniversary on or before
    the valuation date, and makes its anniversaries' events from ``a``, :func:`anniv_first`
    of the row, ``ceil(month / 12)``.  So S's keys of :data:`ANNIV_STATE` before ``d0`` are
    skipped, a history the row does not carry, and so are those of the loan roll-forward's
    residual before ``a``, a roll the projection does not make.  A cohort or a loan S
    exhausted at an anniversary before ``a`` has left the books, its count 0, and the row
    searches for no exhaustion before ``a``, so S's exhaustion keys for it are skipped too:
    the cohort's ``apl_fail_year``, ``apl_fail_month`` and the advances it made, and the
    loan's ``loan_fail_year`` and ``loan_fail_month``; and a cohort carried in counts its
    advances from ``a`` on, so S's count of them, from its entry, is skipped.  On a twin or
    a future row ``month`` is 0 or less and nothing is skipped.  Every other key passes,
    through the spec's ``twin_arg_map``.
    """
    d0, a = max(month, 0) // 12, -(-max(month, 0) // 12)

    def mapped(name, args):
        if name in ANNIV_STATE and args[0] < d0:
            return None
        if name == "check_loan_roll_fwd_resid" and args[0] < a:
            return None
        if name in ("apl_fail_year", "apl_fail_month") and s_proj.apl_fail_year(
                args[0]) < a:
            return None
        if name == "apl_advances" and args[0] < a:
            return None
        if name in ("loan_fail_year", "loan_fail_month") and s_proj.loan_fail_year() < a:
            return None
        return args if SPEC.twin_arg_map is None else SPEC.twin_arg_map(name, args)
    return mapped


def _mismatches(s_proj, sec_proj, *, arg_map=None, **kwargs):
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`jp_sec_support.codes`, which map S's timing and kind
    strings to the model's int codes, as they have been since its C step, and the spec's
    ``twin_arg_map``, ``jp_sec_support._whole_life_twin_args``, or ``arg_map``, which goes
    through it (:func:`_splice_map`).  Every comparison of a row with S goes through here,
    so each takes the C step's codes and map (USLIB-SEC-PLAN.md §7.1, *Record -- M14*,
    *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map if arg_map is None else arg_map,
                           **kwargs)


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in four passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock, its anniversary-keyed state
    from the row's own anniversary on (:func:`_splice_map`).  Both to 1e-9 relative with no
    absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11).  Then the cells of
    :data:`RESIDUALS` alone, at the floor of 1e-9: their exact value is 0.  Then the two
    cells a restated row holds otherwise than S, by design: ``pols_exit_cum``, which counts
    from the first month on the books, by its increments, each S's to 1e-9 relative, floored
    at 1e-12 of S's running total, which S's increment subtracts out of; and ``result_val``,
    from the anniversary on or before the valuation date, S's rows from it on, to 1e-9, and
    no anniversary before it.
    Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    amap = _splice_map(s_proj, month)
    found += _mismatches(s_proj, sec_proj, arg_map=amap, t_offset=month,
                         exempt=exempt | RESIDUALS, atol=0.0)
    found += _mismatches(s_proj, sec_proj, arg_map=amap, t_offset=month,
                         exempt=exempt | (set(s_proj.cells) - RESIDUALS))
    if "pols_exit_cum" in exempt:
        start = max(-month, 0)
        for t in range(start, sec_proj.proj_len()):
            mine = sec_proj.pols_exit_cum(t) - (
                sec_proj.pols_exit_cum(t - 1) if t > start else 0.0)
            u = t + month
            theirs = s_proj.pols_exit_cum(u) - (s_proj.pols_exit_cum(u - 1) if u > 0
                                                 else 0.0)
            floor = 1e-12 * abs(s_proj.pols_exit_cum(u))
            if not abs(mine - theirs) <= floor + 1e-9 * max(abs(mine), abs(theirs)):
                found.append(f"pols_exit_cum's increment at t={t} (S t={u}): S {theirs!r}, "
                             f"SEC {mine!r}")
                break
    if "result_val" in exempt:
        d0 = sec_proj.duration_init()
        theirs, mine = s_proj.result_val().loc[d0:], sec_proj.result_val()
        if list(mine.index) != list(theirs.index):
            found.append(f"result_val's anniversaries: SEC {mine.index[0]} to "
                         f"{mine.index[-1]}, where S's from d0 run {theirs.index[0]} to "
                         f"{theirs.index[-1]}")
        found += [f"result_val: {line}" for line in frame_mismatches(theirs, mine,
                                                                     atol=0.0)]
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions.  The shipped 1% expense inflation runs from issue in S and from the
    valuation date here (D7), so :data:`INFLATED`'s two columns, and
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
    """WholeLife_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then the committed points are
    swept (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    :data:`CORE_POINTS` by default and every one with ``JPLIB_SEC_FULL=1``, as
    FXWholeLife's module sweeps them (JPLIB-SEC-PLAN.md §7, *Record — M19*, the Close's
    second part, the first finding of its review), in table order and each column in
    ascending ``t``, under a recursion limit lowered to :data:`CALL_DEPTH`, and whatever
    that raises is kept, point by point, rather than raised.  So the record says what a
    cold model does, which the clock and depth test asserts (D3, R2).  Then every point is
    released (:func:`_release_all`), so that what its caches hold, 1.7 GiB on the full
    grid, serves the fixtures and tests after it, and each test recomputes the points it
    reads; the model is frozen out of the collector (:func:`_freeze`).  Returns ``(model,
    record)``.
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
            if not (SEC_FULL or point_id in CORE_POINTS):
                continue
            try:
                sweep(projection(model, key))
            except Exception as err:            # kept, so every point is swept
                record["deep"].append(f"point {point_id}: the sweep raised {_raised(err)}")
    finally:
        mx.set_recursion(limit)
    _release_all(model)
    _freeze()
    yield model, record
    _release_all(model)
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """WholeLife_JP_SEC read in place, as committed, once swept cold (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """WholeLife_JP_S read in place, as committed, with every point a committed row
    continues swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it, the committed rows comparing every cell of the points they continue;
    the other points' reports are computed as a test asks for them.  It is frozen out of
    the collector once swept (:func:`_freeze`).  Scoped
    to :class:`TestBesideS`, which holds every test that reads it, so that S is closed as
    the class ends, its points released first (:func:`_release_all`), and its 0.6 GiB serve
    the tests after it.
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
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table and APL cohorts of
    its own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with.  No input
    table moves with ``d``: WholeLife's one valuation-clock input is the
    ``inflation_rate`` Reference.  Each S point is swept by the first case that compares a
    row of it (:func:`_swept`), and stays swept, frozen out of the collector, so the default
    run sweeps only the points its core reads; each SEC row is projected by the case that
    compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models, 1.7 GiB once the core is swept, are closed before the committed model is swept,
    their points released first (:func:`_release_all`).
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
    assert set(companions) == {COHORT}
    sec_folder = _sec_inputs(root / "sec", table, companions[COHORT])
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


def _carried(x):
    """The entry anniversaries of the APL cohorts row ``x`` carries in, and each count."""
    return [(s, x.pols_apl_init(s)) for s in range(x.apl_cohorts_held())]


def _mid_year(x):
    """Whether row ``x`` is valued mid-year, in force off an anniversary."""
    return x.duration_mth_init() > 0 and x.duration_mth_init() % 12 != 0


def _held_draw(x):
    """Whether row ``x`` carries a draw made in the year under way, before month 0."""
    return x.loan_pp_init() > x.loan_pp_prev_anniv_init()


def _exhaust_floored(x, t):
    """Whether an APL cohort exhausting in month ``t`` owes more than its value, its
    settlement floored at 0."""
    d = x.duration(t)
    return any(x.pols_apl_exit_at(t, s) > 0.0 and x.apl_test_val(d) < x.loan_apl_pp(d, s)
               for s in range(x.apl_entry_count(t)))


def _exhaust_paid(x, t):
    """Whether an APL cohort exhausting in month ``t`` owes less than its value, the rest
    of the value paid."""
    d = x.duration(t)
    return any(x.pols_apl_exit_at(t, s) > 0.0 and x.apl_test_val(d) > x.loan_apl_pp(d, s)
               for s in range(x.apl_entry_count(t)))


def _surrender_floored(x, t):
    """Whether an APL cohort in force in month ``t`` owes more than its value at the end
    of the month, its surrender floored at 0."""
    if not x.is_active(t):
        return False
    d, u = x.duration(t), x.duration_mth(t) + 1
    return any(x.pols_if_apl(t, s) > 0.0 and x.apl_test_val_m(u) < x.loan_apl_pp(d, s)
               for s in range(x.apl_entry_count(t)))


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use, a
# 契約者貸付 carried and one drawn in the year under way, a 払済保険金額 carried, APL cohorts
# carried in force, exhausted and entered at the anniversary opening the year, a paying
# count of 0 beside cohorts, and each anniversary event made at t = 0: a premium, a
# default, an exhaustion, a draw, a loan excess, a conversion, the cliff and a dividend.
# Later in the frame, every branch and both sides of every min and max the full grid
# reaches: the lapse table's last year, a default and a cohort entering on the books, an
# advance, an exhaustion before 払込満了 and after it, a cohort on the APL once its advances
# have ended, a draw and the loan cap binding it, a loan excess, the cliff, a conversion, a
# dividend, the dynamic factor at 1 and above it, the mortality cap binding and the
# terminal age, an APL cohort's surrender floored at 0, its exhaustion's settlement floored
# at 0 and paid, the suppressed value paid, a paid-up month and the months between
# premiums.  The death benefits' floors at 0 bind nowhere the model accepts: at a basis
# rate of 0 or more, which Data holds, the value never passes the sum assured, and every
# balance is held within the value, by the continuation and loan-excess tests and, carried
# in, by their history rules (proj_len()).
AT_VALUATION = {
    "a 契約者貸付 carried": lambda x: x.loan_pp_init() > 0.0,
    "a draw in the year under way, carried": _held_draw,
    "a 払済保険金額 carried": lambda x: x.pua_held(),
    "an APL cohort carried in force": lambda x: any(n > 0.0 for _, n in _carried(x)),
    "an exhausted APL cohort carried": lambda x: any(n == 0.0 for _, n in _carried(x)),
    "a cohort entered at the year's anniversary, carried": lambda x: _mid_year(x) and any(
        s == x.duration_init() and n > 0.0 for s, n in _carried(x)),
    "a paying count of 0 beside cohorts in force": lambda x: (
        x.policy_count() == 0.0 and any(n > 0.0 for _, n in _carried(x))),
    "a premium at t = 0": lambda x: x.duration_mth_init() > 0 and x.premiums(0) > 0.0,
    "a default at t = 0": lambda x: x.duration_mth_init() > 0 and x.pols_default(0) > 0.0,
    "an APL exhaustion at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pols_apl_exit(0) > 0.0),
    "a draw at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pol_loan_draw(x.duration_init()) > 0.0
        and not _mid_year(x)),
    "a loan excess at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pols_loan_exit(0) > 0.0),
    "a conversion at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pua_year() > 0
        and x.duration_mth_init() == 12 * (x.pua_year() - 1)),
    "the cliff at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.lapse_spike_rate(0) > 0.0),
    "a dividend at t = 0": lambda x: x.duration_mth_init() > 0 and x.dividends(0) > 0.0,
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: x.policy_year(t) <= x.data.lapse_last_year(),
    "past the lapse table's last year": lambda x, t: (
        x.policy_year(t) > x.data.lapse_last_year()),
    "a premium due": lambda x, t: x.premiums(t) > 0.0,
    "between annual premiums": lambda x, t: (
        x.policy_year(t) <= x.prem_end() and x.duration_mth(t) % 12 != 0),
    "a default": lambda x, t: x.pols_default(t) > 0.0,
    "an APL advance": lambda x, t: x.duration_mth(t) % 12 == 0 and any(
        x.pols_if_apl(t, s) > 0.0 and x.apl_advance_due(x.duration(t)) > 0.0
        and x.apl_fires(x.duration(t), s) for s in range(x.apl_entry_count(t))),
    "an APL exhaustion before 払込満了": lambda x, t: (
        x.pols_apl_exit(t) > 0.0 and x.policy_year(t) <= x.prem_end()),
    "an APL exhaustion after 払込満了": lambda x, t: (
        x.pols_apl_exit(t) > 0.0 and x.policy_year(t) > x.prem_end()),
    "an APL cohort once its advances have ended": lambda x, t: (
        x.pols_apl(t) > 0.0 and x.policy_year(t) > x.prem_end()),
    "a draw": lambda x, t: (
        x.duration_mth(t) % 12 == 0 and x.pol_loan_draw(x.duration(t)) > 0.0),
    "the loan cap binding the draw": lambda x, t: (
        x.duration_mth(t) % 12 == 0 and x.pol_loan_draw(x.duration(t)) > 0.0
        and x.pol_loan_util() > x.loan_cap_rate(x.duration(t))),
    "a loan excess": lambda x, t: x.pols_loan_exit(t) > 0.0,
    "the cliff": lambda x, t: x.lapse_spike_rate(t) > 0.0,
    "a conversion": lambda x, t: (
        t > 0 and x.is_paid_up(t) and not x.is_paid_up(t - 1)),
    "a paid-up month": lambda x, t: x.is_active(t) and x.is_paid_up(t),
    "a dividend": lambda x, t: x.dividends(t) > 0.0,
    "the dynamic factor at 1": lambda x, t: (
        x.dyn_lapse() and x.is_active(t) and x.lapse_dyn_factor(t) == 1.0),
    "the dynamic factor above 1": lambda x, t: x.lapse_dyn_factor(t) > 1.0,
    "the mortality cap binding": lambda x, t: (
        x.is_active(t) and x.age(t) < x.omega_age() and x.mort_rate(t) == 1.0),
    "the terminal age": lambda x, t: x.is_active(t) and x.age(t) >= x.omega_age(),
    "the suppressed value paid": lambda x, t: (
        x.pols_lapse(t) > 0.0 and x.cv_mult_at_m(x.duration_mth(t) + 1) < 1.0),
    "an APL surrender floored at 0": _surrender_floored,
    "an APL settlement floored at 0": _exhaust_floored,
    "an APL settlement paid": _exhaust_paid,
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
# The splice: T2, T3 and what their rows show
#
# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed before the committed model is swept (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, the guards on its future rows, the block, the core's reach and the
    codes C4's also asks."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records, kind,
                                                          s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column or a cohort
        the SEC row did not carry, or carried from the wrong instant, would make SEC part from
        S here, and nowhere else, because on a point issued at ``t = 0`` the two clocks coincide
        and the opening state is the issue value.  For the same reason it is the test that
        catches a policy month passed as ``t`` (R1a) and a search that starts at the wrong
        anniversary.  The frame comparisons read SEC row ``t`` against S row ``t + d`` in every
        column of ``result_cf`` and every column of ``result_pols`` both reports hold, and fail
        frames that end apart.  The cell comparison then evaluates every cell of S's but
        :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month ``d``
        on, moved onto SEC's clock: the counts at every timing, each APL cohort at every month,
        the balances and the continuation tests at every anniversary from the row's own, the
        exhaustion of every cohort still in force, the values, the conversion and the claims of
        each kind among them (:func:`_splice_map`).  Each compares to 1e-9 relative with no
        absolute floor, but the residuals, which keep the floor of 1e-9 (:func:`_compare`).
        Then the cumulative exits by their increments, and ``result_val`` from the anniversary
        on or before ``d``.  An S cell this model lacked would fail it.  The row is then
        recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = spliced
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
    def test_future_new_business_is_the_s_projection_k_months_on(self, spliced, splice_records,
                                                                 s_point, k):
        """Issued k months after the valuation date, the point is S's projection k months on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of S's but
        :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame, moved
        ``k`` later, the anniversary-keyed cells at S's own anniversaries, the policy's.  Each
        compares as the splice compares, with no absolute floor but on the residuals
        (:func:`_compare`).  Before issue every column of ``result_cf`` and ``result_pols`` is
        an exact zero, and the policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age or a policy year has been evaluated at
        a month before issue.  A count recursion based at ``t == 0`` rather than at
        ``t_entry()``, or a decrement count that evaluates its rate before asking whether the
        month is in cover, still gives the right numbers.  This is the only test that sees the
        first, and the guard test sees the second too.  The pre-issue rows are asserted present
        before they are asserted zero, in both reports.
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
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2 on the splice's rows

    @pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                      pytest.param("full", id="full", marks=FULL_ONLY)])
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(self, spliced,
                                                                            splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among them,
        and points issued later, and on each the reports, the checks and the full sweep are run
        first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint, and
          a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy
          month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on
          a point in force past it, as the loan roll-forward's month of an anniversary before
          the valuation date would.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion based
          at ``t == 0`` reads the pre-issue zeros, so no number shows it and no argument goes
          negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month beyond
          ``t + 1``, as modelx's dependency graph records each cached call's precedents; this
          model admits none (:data:`LOOK_AHEAD`): every read ahead is of a closed form keyed by
          an anniversary or an elapsed month, which no month-keyed state reaches.
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a row
        no case has scanned is scanned here.  The core case covers the core's rows, the full
        case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.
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
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that evaluates
        nothing else; the counts carried are 0.0 before issue and the survivors at
        ``t = proj_len()``, which the terminal month's rate of 1 makes 0.0, as
        ``WholeLife_JP_S``'s ``pols_if(proj_len())`` is.  So afterwards none of
        :data:`IN_COVER_ONLY` may hold a value from outside cover: ``is_active``'s docstring
        promises that outside cover no count evaluates a rate, and no table is read at an
        attained age or a policy year the policy does not have.

        The committed table's one point issued after the valuation date is the ordinary APL
        point, so the same scan runs on the splice's future rows, the core's or, with
        ``JPLIB_SEC_FULL=1``, all of them: the conversion, the loan, 終身払 and the APL at the
        horizon among them.  Each row is made afresh first and released after.  The default
        run scans :data:`CORE_POINTS` and the future rows, and the full grid the other
        committed points.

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
                if _on_grid(grid, point_id):
                    faults += _outside_cover_faults(projection(model, key), f"point {point_id}")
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

        S point 1's twin, the point restated at month 12 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..960 and equal S's frame added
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
        assert list(block.index) == list(range(961))
        assert frame_mismatches(expected, block) == []

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table with
        the variants, each property below holds of some core case: both forms, both sexes, a
        premium term and 終身払, each module and the APL beside each other, the mortality factor
        and the oldest issue age; and each kind of valuation month: the second month, an
        anniversary, mid-year, the month before an anniversary, the last month of the premium
        term and 払込満了 itself, after it, the terminal year and the last covered month.  And of
        some core future case: issued off the valuation anniversaries and on them, more than a
        year on, the APL, 終身払 and the horizon.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in use,
        each anniversary event at ``t = 0``; and every branch and both sides of every ``min``
        and ``max`` the full grid reaches.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach nothing
        the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        def term(p):
            return 12 * int(at(p, "prem_term")) if int(at(p, "prem_term")) > 0 else None

        def module(p, name):
            return {"apl": at(p, "apl_elected") == 1 and at(p, "default_rate") > 0,
                    "loan": at(p, "pol_loan_util") > 0 and at(p, "pol_loan_year") > 0,
                    "conversion": at(p, "pua_year") > 0,
                    "dividend": at(p, "dividend_type") == "five_year",
                    "dynamic": at(p, "dyn_lapse") == 1}[name]

        modules = ("apl", "loan", "conversion", "dividend", "dynamic")
        splices = {
            "the suppressed form": lambda k, p, d: at(p, "low_cv") == 1,
            "the ordinary form": lambda k, p, d: at(p, "low_cv") == 0,
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "a premium term": lambda k, p, d: term(p) is not None,
            "終身払": lambda k, p, d: term(p) is None,
            **{f"the {m} module": (lambda k, p, d, m=m: module(p, m)) for m in modules},
            **{f"the APL beside the {m} module": (
                lambda k, p, d, m=m: module(p, "apl") and module(p, m))
               for m in modules if m != "apl" and m != "dividend"},
            "a mortality factor": lambda k, p, d: at(p, "mort_adj") != 1.0,
            "the oldest issue age": lambda k, p, d: at(p, "issue_age") == 80,
            "in the second month": lambda k, p, d: d == 1,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "mid-year": lambda k, p, d: d % 12 != 0,
            "in the month before an anniversary": lambda k, p, d: (d + 1) % 12 == 0,
            "in the premium term's last month": lambda k, p, d: (
                term(p) is not None and d == term(p) - 1),
            "at 払込満了": lambda k, p, d: term(p) is not None and d == term(p),
            "after 払込満了": lambda k, p, d: term(p) is not None and d > term(p),
            "in the terminal year": lambda k, p, d: d >= COVER[p] - 13,
            "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "the APL": lambda p, k: module(p, "apl"),
            "終身払": lambda p, k: term(p) is None,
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
        """C4's ``also`` asks every code its cells take, in every month of every row, and
        each cell no formula reads wherever the row computes it.

        Nothing in a comparison shows what it leaves out: dropped from
        :func:`_whole_life_c4_also`, a code is simply not compared.  So the cells of a code
        are read from the model, each of a month and a timing or a kind
        (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
        :data:`CODED`: on a fresh read of the committed model, and on every row of the
        splice grid this run selects, the twins, the rows restated in force and the future
        rows among them, each such cell is asked every code in the caches' one inner width,
        0 to 4, in the row's first month on the books, and the codes it takes are those it
        does not refuse, ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the
        count's five timings, and the claims' two kinds and their total, ``ALL``, whose 3
        and 4, inside the width, the cell refuses.  :data:`CODED` must name exactly the
        codes each takes, by the model's own References, row by row.

        Then :func:`_whole_life_c4_also` is run on a stand-in of each of those rows
        (:class:`_Asked`), one at a time: it must ask each cell of a code at every code the
        cell takes on the row, in every month of the frame and the month after it, and no
        other; ``cum_prem_pp`` at every anniversary ``0 .. proj_years()``; and
        ``apl_advances`` at the entry anniversary of every cohort a month of the frame sums
        over, ``range(apl_entry_count(t))``, and at no other, each of which modelx computes
        on the row: on a point in force no cohort but those its companion holds and those
        the projection opens, since the cohorts' readers refuse any other, and on a point
        that can hold no cohort, none, so that a code or a cohort left out, or one too many,
        on one kind of row fails here, where a union over the rows would pass it.  And it
        must be the spec's ``c4_also``, which the conventions' C4 on the committed points
        passes (``jp_sec_support.spec_c4_also``).  Needs no compiler.
        """
        width, found, rows, cohorts = _inner_width(), [], 0, 0
        fresh = mx.read_model(model_path(SEC), name=_name("codes"))
        try:
            for name, model in (("committed", fresh), ("spliced", spliced[1])):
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
                    _whole_life_c4_also(stand_in)
                    months = range(p.proj_len() + 1)
                    want = {cell: {(t, code) for t in months for code in codes}
                            for cell, codes in taken.items()}
                    want["cum_prem_pp"] = {(d,) for d in range(p.proj_years() + 1)}
                    held = {(s,) for t in months for s in range(p.apl_entry_count(t))}
                    if held:
                        want["apl_advances"] = held
                    if stand_in.asked != want:
                        apart = {cell: sorted(stand_in.asked.get(cell, set())
                                              ^ want.get(cell, set()))[:4]
                                 for cell in {*want, *stand_in.asked}
                                 if stand_in.asked.get(cell) != want.get(cell)}
                        found.append(f"{where}: asked or missed {apart}")
                    for (s,) in sorted(held):
                        try:
                            p.apl_advances(s)
                        except Exception as err:    # a cohort the row cannot compute
                            found.append(f"{where}: apl_advances({s}) raised "
                                         f"{_raised(err)}")
                    rows += 1
                    cohorts += len(held)
                    if name != "committed":
                        _release(model, key)
        finally:
            _release_all(fresh)
            fresh.close()
        assert rows > len(_committed()) and cohorts and not found, (rows, found[:10])
        assert SPEC.c4_also is _whole_life_c4_also, SPEC.c4_also
        assert spec_c4_also(SEC) is _whole_life_c4_also


# ---------------------------------------------------------------------------
# D3's closed-form clock, and R2's and D5's chains on the committed points


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, the committed points are swept, each column in ascending ``t``,
      :data:`CORE_POINTS` by default and every one with the full grid (:func:`sec_read`).
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow, and so do the annual loops and the value's age loops.  A backward
      recursion over the frame, through ``t + 1``, opens a chain as long as the frame,
      which a compiled model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# its base (D5): the cells above the chain and those below it, the first month's rates,
# the anniversary searches, the value's age loops and Data's first reads of its tables.
# Measured at M4's rework on a model just read, on the rows of _longest_rows, 1,176
# months from issue at 15 to the terminal month, issued now and 120 months on, the APL on:
# a cold net_cf in the last month runs 8 cells beyond its chain on the 終身払 shape and 9
# on the 歳満了 one, the paying cohort 10, the count before new business 11 and the
# cumulative exits 13; an APL cohort's own chain, from its last month in force back to its
# entry month, 3, over 527 months on the 終身払 shape and 695 on the 歳満了 one.  On the
# row whose first cohort lives to the end, the paying cohort, the count and the exits run
# a cell more, and the cohort's chain, over 1,175 months, 5.  WholeLife_JP_S's cold net_cf
# runs 2,359 deep at the longest cover, its paying cohort two cells a month.  Any chain of
# two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len() and Data): issued at
# issue_age_min, 15, female, to the female terminal age of 113: 98 years and the terminal
# month, 1,177 months.
YOUNGEST = 15

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The paying
# cohort, the count's two strands summed before decrements, the cumulative exits, and
# net_cf over them; and an APL cohort's own chain, the cohort's whose chain runs longest,
# which pols_apl_in heads from its last month in force back to its entry month
# (_cohort_head).
CHAIN_HEADS = (("net_cf", None), ("pols_if_pay", None), ("pols_if_at", "BEF_NB"),
               ("pols_exit_cum", None))

# What makes the first APL cohort live to the end of the longest cover, beside the two
# premium shapes there (_longest_rows): the 終身払 row issued 120 months on, on the ordinary
# form, its low_cv_rate 1, as Data holds the ordinary form, with no acquisition deduction,
# a premium of ¥1,000 and a default rate of 0.5 (M4's review, finding 1).  Its advances
# stay far inside the value at the shipped i_loan, the clawback reading the value itself on
# the ordinary form, so that the cohort entering at issue, s = 0, is in force to the month
# before the terminal one: its chain, 1,175 cells from there back to issue, is the longest
# a cohort's runs, every value accepted.
FIRST_COHORT_TO_THE_END = {"low_cv": False, "low_cv_rate": 1.0, "acq_dedn_rate": 0.0,
                           "premium_annual": 1000, "default_rate": 0.5}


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
    """The two premium shapes at their longest cover, the APL on, a row whose first cohort
    lives to the end beside them, and each row's frame and ``t_entry()``.

    S point 5's twin, the APL on the suppressed form, issued female at 15 at the [std]
    premium of variant 11, ¥39,527, paying for life, 終身払, ``prem_term`` 0, and to 80,
    歳満了, a premium term of 65 years, each issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 1,177 and 1,297 months, whose chains stop at
    ``t_entry()``.  On these the cohort whose chain runs longest enters late, at 54 on
    the 終身払 rows and 40 on the 歳満了 ones, an earlier one's advances outgrowing its
    value; so beside them the 終身払 row issued 120 months on is changed by
    :data:`FIRST_COHORT_TO_THE_END`, whose first cohort lives to the end.  Returns
    ``(rows, cohorts, frames)``, each frame ``(label, months, t_entry(), whether its first
    cohort lives to the end)``.  The modelx tests that run these rows cold, the cold-depth
    test and the chains' text test, run them with the full grid alone (:data:`FULL_GRID`),
    and the compiled stack test runs every one in its shard (J6).
    """
    committed = _committed()
    apl = _label(committed, "twin", 5, 0)
    top = committed.index.max()
    labels = [apl, top + 1, top + 2, top + 3, top + 4]
    rows = committed.loc[[apl] * 5].assign(
        sex="F", issue_age=YOUNGEST, premium_annual=39527, prem_term=0).set_axis(
        labels).rename_axis("point_id")
    rows = _set("prem_term", [top + 2, top + 3], 65)(rows)
    rows = _set("duration_mth", [top + 1, top + 3, top + 4], -120)(rows)
    for column, value in FIRST_COHORT_TO_THE_END.items():
        rows.loc[top + 4, column] = value
    empty = _committed_cohorts().iloc[0:0]
    frames = ((apl, 1177, 0, False), (top + 1, 1297, 120, False), (top + 2, 1177, 0, False),
              (top + 3, 1297, 120, False), (top + 4, 1297, 120, True))
    return rows, empty, frames


def _cohort_head(folder, label, last):
    """The APL cohort of row ``label`` whose chain runs longest, from its entry month to
    its last month in force at or before ``last``: ``(s, entry, its last month)``, from a
    read of its own.

    Each cohort's months come from its entry and its exhaustion, which read no count, and
    the cohorts are tried longest first, the first in force in its last month taken, so
    that a row with a cohort entering at every anniversary computes one cohort's counts,
    not every one's."""
    probe = mx.read_model(folder, name=_name("probe"))
    try:
        p = _point(probe, label)
        spans = []
        for s in range(p.apl_entry_count(last)):
            entry = 12 * s - p.duration_mth_init()
            end = min(p.apl_fail_month(s) - p.duration_mth_init() - 1, last)
            spans.append((end - entry, s, entry, end))
        for _, s, entry, end in sorted(spans, reverse=True):
            if p.pols_apl_in(end, s) > 0.0:
                return s, entry, end
        raise AssertionError(f"point {label}: no APL cohort is in force")
    finally:
        _release_all(probe)
        probe.close()


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", FULL_GRID)
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path, grid):
    """Called cold, each chain runs one cell a month back to its base, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``WholeLife_JP_S``'s paying cohort runs two cells a month, its
    cold ``net_cf`` 2,359 deep at the longest cover, and its value recursions 100 levels
    more under the first month that reads a value.  On a model just read, nothing is
    cached, so modelx's stack trace counts how deep a call runs, against one cell a month
    back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in
    the last month of the frame, and the APL cohort whose chain runs longest from its last
    month in force back to its entry month (:func:`_cohort_head`), each on a read of its
    own, at the longest cover of each premium shape, 1,177 months from issue at 15, issued
    now and 120 months on, the APL on, and on the row whose first cohort lives to the end
    (:func:`_longest_rows`), each row's frame asserted first, as uslib's §7.5 *Record —
    M5* and uklib's M1 ask, and on that row the cohort the first, entering at issue and in
    force to the month before the terminal one.  Every row with the full grid
    (:data:`FULL_GRID`): each costs ten seconds and more, and the compiled stack test runs
    them in its shard by default.
    """
    rows, cohorts, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, cohorts)
    found = []
    for label, months, entry, lives in frames:
        heads = [(cell, timing, entry, months - 1) for cell, timing in CHAIN_HEADS]
        s, opens, end = _cohort_head(folder, label, months - 1)
        if lives:
            assert (s, opens, end) == (0, entry, months - 2), (label, s, opens, end)
        heads.append(("pols_apl_in", s, opens, end))
        for cell, arg, base, last in heads:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                if cell == "pols_apl_in":
                    # The cohort opens on the month's defaults, which read the paying
                    # cohort there: its chain is read first, so that the depth is the
                    # cohort's own chain, from its last month in force back to its entry.
                    p.pols_if_pay(base)
                    args = (last, arg)
                else:
                    args = (last,) if arg is None else (last, _code(p, arg))
                depth, chain = _cold_depth(p, cell, args), last - base
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to {base} is {chain} "
                                 f"and {CHAIN_OVERHEAD} more are allowed")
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
           and isinstance(body[0].value, ast.Constant)
           and isinstance(body[0].value.value, str) else None)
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


# The cells the chains recurse through, one a chain: the paying cohort, an APL cohort, the
# cumulative exits, and the APL cohort's and the 契約者貸付's balances by anniversary,
# loan_apl_pp and loan_pp, each up to 99 deep from the last anniversary on a cold read.
# Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_pay", "pols_apl_in", "pols_exit_cum", "loan_apl_pp",
                         "loan_pp"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", FULL_GRID)
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path, grid):
    """No cell a cold call's deepest path holds more than once formats a refusal
    (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, and ``mort_rate_at_age``,
    which names an age outside the table, each held once at a chain's foot.  On a model
    just read, at the longest cover of each premium shape, issued now
    (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold in the last month,
    the APL cohort whose chain runs longest from its last month in force
    (:func:`_cohort_head`), the paying cohort of its entry month read first, as the
    cold-depth test reads it, and that cohort's balance at the last anniversary, and on the
    loan point's twin the 契約者貸付 at its last anniversary, under modelx's stack trace,
    and the cells on the stack at its deepest point are counted.  A cell held there twice
    or more is one a chain recurses through;
    none of them may raise other than one exception on one string constant, nor format text
    anywhere in its formula (:func:`_text_faults`).  :data:`CHAIN_CELLS` must be among the
    cells checked, or the test would check less than it says.  Both shapes run with the
    full grid (:data:`FULL_GRID`).
    """
    rows, cohorts, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, cohorts)
    found, checked = [], set()
    for label, months, entry, _ in (frames[0], frames[2]):    # 終身払 and 歳満了 issued now
        last = months - 1
        s, opens, end = _cohort_head(folder, label, last)
        heads = [(cell, (last,) if timing is None else (last, timing))
                 for cell, timing in CHAIN_HEADS]
        heads += [("pols_apl_in", (end, s)), ("loan_apl_pp", ((last - 1) // 12, s))]
        for cell, args in heads:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                p = _point(fresh, label)
                args = tuple(_code(p, a) if isinstance(a, str) else a for a in args)
                if cell == "pols_apl_in":
                    # The cohort opens on the paying cohort of its entry month, whose
                    # chain, read first, is the paying cohort's head's to hold: so the
                    # deepest path is the cohort's own, as the cold-depth test reads it.
                    p.pols_if_pay(opens)
                stack = _deepest_stack(p, cell, args)
                held = {name for name in stack if stack.count(name) > 1}
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, held "
                                     f"{stack.count(name)} times on the deepest path, "
                                     f"formats text: {faults}")
            finally:
                _release_all(fresh)
                fresh.close()
    fresh = mx.read_model(model_path(SEC), name=_name("deepest_loan"))
    try:
        p = _row(fresh, "twin", 7, 0)
        args = (p.proj_years() - 1,)
        stack = _deepest_stack(p, "loan_pp", args)
        held = {name for name in stack if stack.count(name) > 1}
        checked |= held
        for name in sorted(held):
            faults = _text_faults(p.cells[name])
            if faults:
                found.append(f"the loan point's twin: loan_pp{args}: {name}, held "
                             f"{stack.count(name)} times on the deepest path, formats "
                             f"text: {faults}")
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


@pytest.mark.parametrize("grid", GRIDS)
def test_the_count_rolls_forward_through_new_business_decrements_and_exits(sec_model, grid):
    """The count leaves month t by its deaths, surrenders, APL exhaustions and the loan
    excess.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the four outflows of month ``t``, to 1e-12.  The
    count carried into ``t = proj_len()`` is the survivors of the terminal month, 0, and so
    the step from the last row closes too.  And the count carried into the next month is
    the end-of-month count, ``pols_if_at(t, "AFT_DECR")``, to 1e-12 of it: the paying cohort
    and each APL cohort are carried separately, so that the two are one sum in two orders.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t`` plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()`` and the APL cohorts carried in.

    The default run takes :data:`CORE_POINTS`, among which each of the four outflows is
    nonzero somewhere, as the test asserts, the APL cohorts are carried in and enter, and a
    point is issued after the valuation date; and the full grid the other committed points,
    so that the default run stays within J6's five minutes (JPLIB-SEC-PLAN.md §7, *Record —
    M19*, the Close's second part, item 7).
    """
    table = sec_model.Data.model_point_table()
    outflows = ("pols_death", "pols_lapse", "pols_apl_exit", "pols_loan_exit")
    nonzero = set()
    for key, point_id in zip(point_keys(sec_model), table.index):
        if not _on_grid(grid, point_id):
            continue
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = (p.pols_death(t) + p.pols_lapse(t) + p.pols_apl_exit(t)
                   + p.pols_loan_exit(t))
            nonzero.update(name for name in outflows if p.cells[name](t) != 0.0)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            assert p.pols_if_at(t + 1, bef_nb) == pytest.approx(
                p.pols_if_at(t, aft), rel=1e-12, abs=1e-15), (point_id, t)
        assert p.pols_if_at(p.proj_len(), bef_nb) == 0.0, point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[list(outflows)].sum(axis=1)).shift(1)
        opening = p.pols_if_init() + sum(n for _, n in _carried(p))
        expected = carried.fillna(opening) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id
    if grid == "core":
        assert nonzero == set(outflows), f"0 on every core point: {set(outflows) - nonzero}"


# What T4 multiplies the counts by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 at every premium anniversary.
CANCELLING = frozenset({"net_cf"})


def _scaled(table, cohorts, factor):
    """The table and the APL cohorts with every count, the paying cohort's and each
    cohort's, multiplied by ``factor``."""
    return (table.assign(policy_count=factor * table["policy_count"]),
            cohorts.assign(pols_apl_init=factor * cohorts["pols_apl_init"]))


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(sec_model, tmp_path,
                                                                    grid):
    """The counts are weights: 2.5 times every count, 2.5 times every flow, the same per
    policy.

    The committed model, and a copy of its table and APL cohorts with every count,
    ``policy_count`` and each cohort's ``pols_apl_init``, multiplied by
    :data:`COUNT_FACTOR`, are each read.
    Every module that ships off is on in the committed points that switch it on, the APL,
    the 契約者貸付, the conversion, dynamic surrender and the dividend, so every flow is
    nonzero on some point.  On every point ``result_cf`` and the counts of ``result_pols``
    are 2.5 times the committed table's, element by element, to 1e-12 relative: a scaled
    count is a computed float, which may come back from the CSV within two ulps
    (``jp_sec_support``'s module docstring).  ``result_pols``'s rates are the committed
    table's exactly.  So is every other cell of :data:`COUNTED`, at every argument the
    sweep of the committed point cached, :data:`CANCELLING`'s ``net_cf`` to 1e-12
    of its largest magnitude on the point: the count at each timing, each APL cohort at
    every month and the claims of each kind among them, and the residuals, a rounding about
    0 on that many policies, to the residuals' floor of 1e-9.  And every cell outside
    :data:`COUNTED` (the balances, the tests and searches of the APL and the loan, the
    values, every rate, both clocks, the flags) agrees bit for bit at every argument that
    sweep cached.  So a flow that dropped the count, or read it as whole policies, which a
    table of counts of 1 hides from every comparison with S and a count doubled hides
    here, fails, and so does an APL cohort carried as a share of the paying count, which
    would not follow its own.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table, cohorts = _committed(), _committed_cohorts()
    base = sec_model
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled",
                                       *_scaled(table, cohorts, COUNT_FACTOR)),
                           name=_name("scaled"))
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
            _release(scaled, scaled_key)
    finally:
        _release_all(scaled)
        scaled.close()
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


# The count the checks are run on below, where WholeLife_JP_S's checks give way, each of
# the three by a margin (JPLIB-SEC-PLAN.md H9).  Measured at M3 on the committed points:
# the roll-forward's and the decrement sum's worst residuals pass their unscaled tolerance
# 283 and 4,723 times at 10**8, and the ledger's, which S scales by the sum assured, reaches
# 0.195 of its own there, 1.3 times it at 10**9 and 14 times it at 10**10.
MANY = 1e10


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_billion_policies(tmp_path, grid):
    """The count checks scale their tolerances with the count on the books, and close at
    10**10.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd`` and
    ``check_decrement_sum`` hold theirs to ``roll_fwd_tol``, 1e-10, times
    ``max(pols_if(t_entry()), 1)``, the paying cohort and every APL cohort carried in, and
    ``check_net_cf`` to ``val_tol`` times the sum assured times the same, where
    ``WholeLife_JP_S``'s tolerances are a policy's, the last scaled by the sum assured
    alone, which at :data:`MANY` policies its residuals pass (H9): at the counts the other
    tests use, one policy or less, the two are one.  So every committed point is projected from a
    copy where its paying count and each APL cohort count :data:`MANY` times what they
    count: every check closes on each, and on some point the largest residual of each of
    the three exceeds its unscaled tolerance, so the scaling is what closes it
    (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).  The value, reserve and loan checks hold
    per-policy amounts, and keep ``WholeLife_JP_S``'s tolerances.  The default run takes
    :data:`LIGHT_POINTS`, the point issued 13 months on among them, whose count on the
    books is read at its issue, and the full grid the other committed points, each set
    showing every scaling at work.  And the default run takes the splice's variant 13 at
    421, built from S and scaled the same, a paying count of 0 beside APL cohorts in force:
    there the count on the books is the cohorts' alone, and a tolerance scaled by the paying
    count would refuse what the roll-forward's closes.
    """
    table, cohorts = _committed(), _committed_cohorts()
    many_table, many_cohorts = _scaled(table, cohorts, MANY)
    model = mx.read_model(_sec_inputs(tmp_path, many_table, many_cohorts),
                          name=_name("many"))
    unscaled = {"check_pols_roll_fwd_resid": lambda p: p.roll_fwd_tol,
                "check_decrement_sum_resid": lambda p: p.roll_fwd_tol,
                "check_net_cf_resid": lambda p: p.val_tol * max(p.sum_assured(), 1.0)}
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id, LIGHT_POINTS):
                continue
            p = projection(model, key)
            for check in ("check_pols_roll_fwd", "check_decrement_sum",
                          "check_pol_val_roll_fwd", "check_reserve_identity",
                          "check_loan_roll_fwd", "check_net_cf"):
                assert getattr(p, check)() is True, (point_id, check)
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol(p):
                    past.add(check)
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past == set(unscaled), past
    if grid == "core":
        s = mx.read_model(temp_inputs(tmp_path / "v13_s", model_path(TWIN),
                                      model_points=_s_table_with_variants().loc[[13]]),
                          name=_name("many_s"))
        try:
            rows, companions = build_sec_table(
                dataclasses.replace(SPEC, derived=((13, 421),), future=()), s)
        finally:
            _release_all(s)
            s.close()
        model = mx.read_model(_sec_inputs(tmp_path / "v13",
                                          *_scaled(rows, companions[COHORT], MANY)),
                              name=_name("many_v13"))
        try:
            p = _row(model, "derived", 13, 421)
            assert p.policy_count() == 0.0 and p.pols_if(0) > 1e6
            assert p.check_pols_roll_fwd() is True and p.check_decrement_sum() is True
            worst = max(abs(p.check_pols_roll_fwd_resid(t)) for t in range(p.proj_len()))
            assert worst > p.roll_fwd_tol * max(p.policy_count(), 1.0), worst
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
# state that is not a number.  The point_ids are the committed table's: 1 to 10 the twins
# of S's points; 11, the anchor cell at 175, its cliff ahead; 12, the anchor cell at 180,
# its 払込満了 at t = 0; 13, the suppressed APL point at 30; 14, at 167; 15, the ordinary APL
# point at 168; 16, the loan point at 474, in its draw's year; 17, at 624, its loan excess
# at t = 0; 18, the conversion point at 108, the conversion at t = 0; 19, at 115, its
# 払済保険金額 carried; 20, the dividend point at 59; 21, the dynamic-surrender point at 178;
# 22, the anchor cell in its terminal month; 23, the ordinary APL point issued 13 months on.
# A {file} in a message is the table's filename: every case is read by one model, from a
# file of its own (the malformed fixture).
EVERY_POINT = list(range(1, 24))


def _drop(column):
    return lambda table: table.drop(columns=column)


def _not_at(what, points):
    return f"{{file}}: {what}; it is not at point_id {points}"


MENU = ("prem_term must be a premium term the contract writes: 0, 5, 10, 15, 20 to an issue "
        "age of 75, or ten years or more to 50, 55, 60, 65, 70, 75 or 80, and 5 on a sum "
        "assured of 10,000,000 or more")
BAND = "sum_assured must be a number from 2,000,000 to 50,000,000 in units of 1,000,000"
NO_LOAN = ("the 契約者貸付 must be 0 at both instants on a point that draws none and up to its "
           "draw anniversary, 12 (pol_loan_year - 1)")
PUA_HELD = ("pua_sum_assured_init must be a finite number, 0 or more, where the conversion "
            "was made before the valuation month, duration_mth above 12 (pua_year - 1)")
PUA_BLANK = ("pua_sum_assured_init must be blank where no conversion was made before the "
             "valuation month")

MALFORMED = [
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *BASIS, *STATE, "sex", "issue_age",
                     "sum_assured", "prem_term", "premium_annual", "low_cv", "low_cv_rate",
                     "apl_elected", "default_rate", "pol_loan_util", "pol_loan_year",
                     "dividend_type", "lapse_spike", "dyn_lapse", "mort_adj", "pua_year")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[14]].assign(policy_id="WL-JP-9099")]),
     "{file}: point_id [14] appears more than once"),
    ("a negative count", _set("policy_count", [11], -0.1),
     _not_at("policy_count must be a number, zero or more", [11])),
    ("a blank count", _set("policy_count", [12], float("nan")),
     _not_at("policy_count must be a number, zero or more", [12])),
    ("a text count", _set("policy_count", [13], "abc"),
     _not_at("policy_count must be a number, zero or more", [13])),
    ("an infinite count", _set("policy_count", [14], float("inf")),
     _not_at("policy_count must be a number, zero or more", [14])),
    ("a fractional duration", _set("duration_mth", [11], 175.5),
     _not_at("duration_mth must be a whole number of months", [11])),
    ("a blank duration", _set("duration_mth", [23], float("nan")),
     _not_at("duration_mth must be a whole number of months", [23])),
    ("a duration past int64", _set("duration_mth", [14], 1e19),
     _not_at("duration_mth must be below 2**53 months", [14])),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     _not_at("duration_mth must be below 2**53 months", [11, 13])),
    ("issued beyond the horizon", _set("duration_mth", [23], -121),
     _not_at("duration_mth must be -120 or more, a policy issued at most 120 months after "
             "the valuation date", [23])),
    # WholeLife_JP_S reads each flag with bool(), which reads a blank, NaN, as True; and a
    # text cell makes the column text, in which "False" is True too, on every point.
    ("a blank flag", _set("low_cv", [3], float("nan")),
     _not_at("low_cv must be True or False, 1 or 0", [3])),
    ("a flag of 2", _set("dyn_lapse", [8], 2),
     _not_at("dyn_lapse must be True or False, 1 or 0", EVERY_POINT)),
    ("a flag written yes", _set("apl_elected", [5], "yes"),
     _not_at("apl_elected must be True or False, 1 or 0", EVERY_POINT)),
    ("an unknown sex", _set("sex", [2], "X"), _not_at("sex must be M or F", [2])),
    ("an unknown dividend basis", _set("dividend_type", [9], "annual"),
     _not_at("dividend_type must be none or five_year", [9])),
    ("a blank issue age", _set("issue_age", [1], float("nan")),
     _not_at("issue_age must be a finite number", [1])),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     _not_at("issue_age must be a finite number", [2])),
    ("a text issue age", _set("issue_age", [3], "x30"),
     _not_at("issue_age must be a finite number", [3])),
    ("an issue age past int64", _set("issue_age", [1], 1e19),
     _not_at("issue_age must be below 2**53 in size", [1])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     _not_at("issue_age must be below 2**53 in size", [1])),
    ("a blank premium term", _set("prem_term", [4], float("nan")),
     _not_at("prem_term must be a finite number", [4])),
    ("a premium term of 2**53", _set("prem_term", [4], 2.0 ** 53),
     _not_at("prem_term must be below 2**53 in size", [4])),
    ("a conversion year of 2**53", _set("pua_year", [4], 2.0 ** 53),
     _not_at("pua_year must be below 2**53 in size", [4])),
    ("a blank loan year", _set("pol_loan_year", [7], float("nan")),
     _not_at("pol_loan_year must be a finite number", [7])),
    ("a loan year of 2**53", _set("pol_loan_year", [7], 2.0 ** 53),
     _not_at("pol_loan_year must be below 2**53 in size", [7])),
    ("a conversion in policy year 1", _set("pua_year", [4], 1),
     _not_at("pua_year must be 0 or 2 or more", [4])),
    ("a negative conversion year", _set("pua_year", [4], -1),
     _not_at("pua_year must be 0 or 2 or more", [4])),
    ("a loan in policy year 1", _set("pol_loan_year", [7], 1),
     _not_at("pol_loan_year must be 0 or 2 or more", [7])),
    ("a sum assured below the band", _set("sum_assured", [10], 1000000.0),
     _not_at(BAND, [10])),
    ("a sum assured above the band", _set("sum_assured", [4], 51000000.0),
     _not_at(BAND, [4])),
    ("a sum assured off the unit", _set("sum_assured", [1], 5500000.0),
     _not_at(BAND, [1])),
    ("a text sum assured", _set("sum_assured", [9], "3m"), _not_at(BAND, [9])),
    ("a premium of 0", _set("premium_annual", [1], 0.0),
     _not_at("premium_annual must be a number above 0", [1])),
    ("a blank premium", _set("premium_annual", [2], float("nan")),
     _not_at("premium_annual must be a number above 0", [2])),
    # The contract writes 終身払, 年満了 terms of 5, 10, 15 and 20 years, the last to an issue
    # age of 75, and 歳満了 terms to 50, 55, 60, 65, 70, 75 or 80 of ten years or more, a
    # five-year term on ¥10,000,000 or more [S5]: point 1 is M30, point 4 F45 on
    # ¥10,000,000, point 9 M60 and point 10 M80.
    ("a premium term of 7 years at 30", _set("prem_term", [1], 7), _not_at(MENU, [1])),
    ("a premium term of 33 years at 30, to 63", _set("prem_term", [1], 33),
     _not_at(MENU, [1])),
    ("a premium term of 12 years at 60, to 72", _set("prem_term", [9], 12),
     _not_at(MENU, [9])),
    ("a premium term of 20 years at 80", _set("prem_term", [10], 20), _not_at(MENU, [10])),
    ("a premium term of 7 years at 43, to 50, on 10,000,000",
     _then(_set("issue_age", [2], 43), _set("prem_term", [2], 7),
           _set("sum_assured", [2], 10000000.0)), _not_at(MENU, [2])),
    ("a premium term of 5 years on 5,000,000", _set("prem_term", [1], 5),
     _not_at(MENU, [1])),
    ("a negative premium term", _set("prem_term", [3], -5), _not_at(MENU, [3])),
    ("a suppression rate of 0", _set("low_cv_rate", [1], 0.0),
     _not_at("low_cv_rate must be a number above 0 and at most 1", [1])),
    ("a suppression rate past 1", _set("low_cv_rate", [1], 1.5),
     _not_at("low_cv_rate must be a number above 0 and at most 1", [1])),
    ("a suppression rate on the ordinary form", _set("low_cv_rate", [2], 0.7),
     _not_at("low_cv_rate must be 1 where low_cv is False", [2])),
    ("a default rate past 1", _set("default_rate", [5], 1.5),
     _not_at("default_rate must be a number from 0 to 1", [5])),
    ("a negative default rate", _set("default_rate", [6], -0.01),
     _not_at("default_rate must be a number from 0 to 1", [6])),
    ("a blank loan share", _set("pol_loan_util", [7], float("nan")),
     _not_at("pol_loan_util must be a number from 0 to 1", [7])),
    ("a negative cliff surge", _set("lapse_spike", [1], -0.5),
     _not_at("lapse_spike must be a number from 0 to 1", [1])),
    ("a blank cliff surge", _set("lapse_spike", [2], float("nan")),
     _not_at("lapse_spike must be a number from 0 to 1", [2])),
    ("a negative mortality factor", _set("mort_adj", [9], -0.5),
     _not_at("mort_adj must be a finite number, 0 or more", [9])),
    ("a blank mortality factor", _set("mort_adj", [1], float("nan")),
     _not_at("mort_adj must be a finite number, 0 or more", [1])),
    ("an infinite mortality factor", _set("mort_adj", [1], float("inf")),
     _not_at("mort_adj must be a finite number, 0 or more", [1])),
    ("a cash-value rate of -1", _set("i_cv", [1], -1.0),
     _not_at("i_cv must be a finite number, 0 or more", [1])),
    ("a cash-value rate the float below 0", _set("i_cv", [1], math.nextafter(0.0, -1.0)),
     _not_at("i_cv must be a finite number, 0 or more", [1])),
    ("a reserve rate the float below 0", _set("i_std", [12], math.nextafter(0.0, -1.0)),
     _not_at("i_std must be a finite number, 0 or more", [12])),
    ("a blank cash-value rate", _set("i_cv", [11], float("nan")),
     _not_at("i_cv must be a finite number, 0 or more", [11])),
    ("an infinite reserve rate", _set("i_std", [2], float("inf")),
     _not_at("i_std must be a finite number, 0 or more", [2])),
    ("a deduction rate past 1", _set("acq_dedn_rate", [3], 1.5),
     _not_at("acq_dedn_rate must be a number from 0 to 1", [3])),
    ("a negative loan balance", _set("loan_pp_init", [17], -1.0),
     _not_at("loan_pp_init must be a finite number, 0 or more", [17])),
    ("a blank year-opening loan", _set("loan_pp_prev_anniv_init", [17], float("nan")),
     _not_at("loan_pp_prev_anniv_init must be a finite number, 0 or more", [17])),
    ("a loan on new business", _set("loan_pp_init", [7], 100.0),
     _not_at("loan_pp_prev_anniv_init and loan_pp_init must be 0 on a policy not yet in "
             "force, duration_mth 0 or less", [7])),
    ("a loan on future business", _set("loan_pp_prev_anniv_init", [23], 100.0),
     _not_at("loan_pp_prev_anniv_init and loan_pp_init must be 0 on a policy not yet in "
             "force, duration_mth 0 or less", [23])),
    ("two loan balances apart on an anniversary", _set("loan_pp_init", [17], 4478840.0),
     _not_at("loan_pp_prev_anniv_init and loan_pp_init must be equal on a point valued on "
             "an anniversary, whose draw there is month 0's event", [17])),
    ("a loan on a point that draws none",
     _then(_set("loan_pp_prev_anniv_init", [11], 100.0), _set("loan_pp_init", [11], 100.0)),
     _not_at(NO_LOAN, [11])),
    ("a loan before its draw anniversary", _set("duration_mth", [16], 400),
     _not_at(NO_LOAN, [16])),
    ("a loan at its draw anniversary, the draw month 0's",
     _then(_set("duration_mth", [16], 468), _set("loan_pp_prev_anniv_init", [16], 3147760.0),
           _set("loan_pp_init", [16], 3147760.0)),
     _not_at(NO_LOAN, [16])),
    ("a year-opening loan in the draw's year", _set("loan_pp_prev_anniv_init", [16], 100.0),
     _not_at("loan_pp_prev_anniv_init must be 0 in the policy year of the draw", [16])),
    ("two loan balances apart after the draw's year", _then(
        _set("duration_mth", [17], 630), _set("loan_pp_init", [17], 4478900.0)),
     _not_at("loan_pp_prev_anniv_init and loan_pp_init must be equal after the policy year "
             "of the draw", [17])),
    ("no 払済保険金額 after the conversion", _set("pua_sum_assured_init", [19], float("nan")),
     _not_at(PUA_HELD, [19])),
    ("a negative 払済保険金額", _set("pua_sum_assured_init", [19], -1.0),
     _not_at(PUA_HELD, [19])),
    ("a 払済保険金額 at the conversion, month 0's",
     _set("pua_sum_assured_init", [18], 4700513.07), _not_at(PUA_BLANK, [18])),
    ("a 払済保険金額 on new business", _set("pua_sum_assured_init", [4], 4700513.07),
     _not_at(PUA_BLANK, [4])),
    ("a 払済保険金額 with no conversion", _set("pua_sum_assured_init", [11], 1.0),
     _not_at(PUA_BLANK, [11])),
    # Variant 105 of JPLIB-SEC-PLAN.md §6.3: drawn at anniversary 5, converted at 9.
    ("a loan drawn before a conversion",
     _then(_set("pol_loan_year", [7], 6), _set("pua_year", [7], 10)),
     _not_at("a 契約者貸付 must not be drawn before a 払済保険 conversion, pol_loan_year below "
             "pua_year: the conversion buys on the value net of the loan, which then stays",
             [7])),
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


# Each malformed companion is the committed one with one fault, on the committed table.
# The lines are the file's, the header line 1: point 13's cohorts s = 0 to 2 on lines 2 to
# 4, point 14's s = 0 to 13 on lines 5 to 18, point 15's s = 0 to 13 on lines 19 to 32; a
# row appended is line 33.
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


def _cohort(point_id, s, n=0.0, prev=0.0, init=0.0):
    return dict(point_id=point_id, s=s, pols_apl_init=n, loan_apl_pp_prev_anniv_init=prev,
                loan_apl_pp_init=init)


MALFORMED_COHORT = [
    *[(f"no {column} column", _lines(lambda t, c=column: t.drop(columns=c)),
       f"{COHORT} has no {column} column")
      for column in ("point_id", "s", *COHORT_STATE)],
    ("a fractional point_id", _cell(0, "point_id", 13.5),
     f"{COHORT}: point_id must be a whole number; it is not on line [2]"),
    ("a text entry anniversary", _cell(2, "s", "two"),
     f"{COHORT}: s must be a whole number; it is not on line [4]"),
    ("a blank entry anniversary", _cell(7, "s", float("nan")),
     f"{COHORT}: s must be a whole number; it is not on line [9]"),
    ("an entry anniversary past int64", _cell(1, "s", 1e19),
     f"{COHORT}: s must be below 2**53 in size; it is not on line [3]"),
    # Each int64 key of a companion is held below 2**53 at the bound itself
    # (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ("an entry anniversary of 2**53", _cell(1, "s", 2.0 ** 53),
     f"{COHORT}: s must be below 2**53 in size; it is not on line [3]"),
    ("a point_id of 2**53 in the cohorts", _cell(2, "point_id", 2.0 ** 53),
     f"{COHORT}: point_id must be below 2**53 in size; it is not on line [4]"),
    ("a point the table lacks", _extra(**_cohort(99, 0)),
     f"{COHORT}: point_id [99] on line [33] is no point of {TABLE} that elects the APL"),
    ("a point without the APL", _extra(**_cohort(16, 0)),
     f"{COHORT}: point_id [16] on line [33] is no point of {TABLE} that elects the APL"),
    ("a cohort twice", _extra(**_cohort(14, 3)),
     f"{COHORT}: each point_id and s must have one row; point_id 14 s 3 is on line "
     f"[8, 33]"),
    ("an entry anniversary below 0", _extra(**_cohort(13, -1)),
     f"{COHORT}: s must be from 0 to the last anniversary its point reached before the "
     f"valuation month, 12 s below its duration_mth; it is not on line [33]"),
    ("a cohort entering after the valuation month", _extra(**_cohort(13, 3)),
     f"{COHORT}: s must be from 0 to the last anniversary its point reached before the "
     f"valuation month, 12 s below its duration_mth; it is not on line [33]"),
    ("a cohort entering at an anniversary valuation", _extra(**_cohort(15, 14)),
     f"{COHORT}: s must be from 0 to the last anniversary its point reached before the "
     f"valuation month, 12 s below its duration_mth; it is not on line [33]"),
    ("a cohort on a point not yet in force", _extra(**_cohort(5, 0)),
     f"{COHORT}: s must be from 0 to the last anniversary its point reached before the "
     f"valuation month, 12 s below its duration_mth; it is not on line [33]"),
    ("a negative count", _cell(4, "pols_apl_init", -0.01),
     f"{COHORT}: pols_apl_init must be a finite number, zero or more; it is not on line "
     f"[6]"),
    ("a blank count", _cell(9, "pols_apl_init", float("nan")),
     f"{COHORT}: pols_apl_init must be a finite number, zero or more; it is not on line "
     f"[11]"),
    ("an infinite count", _cell(10, "pols_apl_init", float("inf")),
     f"{COHORT}: pols_apl_init must be a finite number, zero or more; it is not on line "
     f"[12]"),
    ("a text balance", _cell(12, "loan_apl_pp_init", "much"),
     f"{COHORT}: loan_apl_pp_init must be a finite number, zero or more; it is not on line "
     f"[14]"),
    ("a negative year-opening balance", _cell(20, "loan_apl_pp_prev_anniv_init", -1.0),
     f"{COHORT}: loan_apl_pp_prev_anniv_init must be a finite number, zero or more; it is "
     f"not on line [22]"),
    ("two balances apart on an anniversary", _cell(20, "loan_apl_pp_init", 2600000.0),
     f"{COHORT}: loan_apl_pp_prev_anniv_init and loan_apl_pp_init must be equal on a point "
     f"valued on an anniversary, whose advance there is month 0's event; they are not on "
     f"line [22]"),
]


@pytest.mark.parametrize("case, edit, message", MALFORMED_COHORT,
                         ids=[c[0] for c in MALFORMED_COHORT])
def test_a_malformed_companion_is_refused_naming_its_line(tmp_path, case, edit, message):
    """``Data.apl_cohort()`` refuses the companion, naming the fault and its lines, and so
    does a projection of a point in force that reads it (D6, D8, T5)."""
    model = _read_edited(tmp_path, lambda t: t, edit)
    try:
        _refused(model.Data.apl_cohort, message)
        _refused(_row(model, "derived", 5, 167).result_cf, message)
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
            *[(value, "not whole") for value in (12.5, -0.5)], (120, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, the shortest horizon that admits it, and is refused at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused, and
    so is one that is not finite, which every point reads: at NaN no comparison would refuse
    a point, and an infinity no message could print as the int a compiled model holds,
    which cannot hold one at all.  And one that is not a whole number of months is refused
    by name, printed as a float, before its sign is read: 12.5, which the compiled model
    holds as 12, and -0.5, which it holds as 0 (:data:`UNHELD`; JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M12*).  Each refusal is held by its whole message, the horizon
    written as an int and as a float, which a compiled model holds as an int and the
    message prints as one.  Setting the Reference clears the table, so each value is read
    afresh.  The horizons are :data:`HORIZONS`, which the compiled refusal test reads too.
    """
    future = _label(_committed(), "future", 6, -13)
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
                _refused_exactly(model.Data.model_point_table,
                                 refusals[kind].format(horizon))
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

    The anchor cell in its terminal month is moved on to ``duration_mth`` 949, the month
    after its cover ends.  That is a rule of the product, not of the table: it needs the
    frame the point's own columns and the mortality table give, read where the frame is
    defined, so the table reads, and the point is refused on its first projection, rather
    than projecting nothing.  ``run_sec.py --block``, run beside the table, asks every
    point for its frame first: it fails naming the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 1, 948)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 949))
    message = (f"point_id {moved}: duration_mth 949 is at or past the end of cover, policy "
               f"month 949")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, moved).result_cf, message)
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
# point projects at the shipped References, or None).  Data reads an age as
# WholeLife_JP_S does, so each reads.  product-spec.md writes issue ages from 15 to 80
# [S5], and the compiled caches will be sized from them; each bound is refused just past
# it here, and accepted at it in the edges test.  And each bound, moved past a committed
# twin, refuses it, which at the shipped bound projects its frame: the Reference is what
# refuses it.  Point 1 is the anchor cell, issued at 30; point 10, at 80.  A premium term or
# a sum assured off the contract's menu is Data's, in MALFORMED.
NOT_ISSUED = [
    ("an issue age of 14", _set("issue_age", [1], 14), {}, 1,
     "point_id 1: the issue age, 14, is outside issue_age_min to issue_age_max, 15 to 80",
     None),
    ("an issue age of 81", _set("issue_age", [10], 81), {}, 10,
     "point_id 10: the issue age, 81, is outside issue_age_min to issue_age_max, 15 to 80",
     None),
    ("an issue age below a bound raised to 31", None, {"issue_age_min": 31}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 80",
     949),
    ("an issue age above a bound lowered to 79", None, {"issue_age_max": 79}, 10,
     "point_id 10: the issue age, 80, is outside issue_age_min to issue_age_max, 15 to 79",
     349),
    # Each bound written as a float, which the compiled model will hold as an int, printed
    # as it will.
    ("an issue age below a bound raised to 31, written as a float", None,
     {"issue_age_min": 31.0}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 80",
     949),
    ("an issue age above a bound lowered to 79, written as a float", None,
     {"issue_age_max": 79.0}, 10,
     "point_id 10: the issue age, 80, is outside issue_age_min to issue_age_max, 15 to 79",
     349),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's issue ages, naming it (§6.3).

    ``WholeLife_JP_S`` projects any age its tables hold: 81 projects, and below the
    table's first age the lookup raises ``KeyError``.  The contract does not write them,
    and the compiled model's caches will be sized from the contract.  So the frame refuses
    such a point, naming it, as it refuses a point past its cover, and every report with it
    (:data:`NOT_ISSUED`): each value just past a bound, and each bound moved past a
    committed twin, which projects at the shipped bound, on a model read afresh, each by
    its whole message, so that a bound written as a float and printed as set, 79.0 where
    79 is meant, fails.  A bound off by one, or a refusal lost, lets a point through.  The
    table reads either way.
    Every Reference is set on a model just read, before its projection computes anything
    (K7).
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


def _female_to_114(table):
    """The mortality table with the female terminal age at 114, a year past
    ``omega_age_max``: her rate at 113 that of 112, and a rate of 1 at 114, on a row after
    hers, which ``Data`` accepts, each sex running from the table's first age to its own
    last, with a rate of 1 there alone."""
    female = table["sex"] == "F"
    last = table.index[female & (table["age"] == 113)][0]
    out = table.copy()
    out.loc[last, "mort_rate"] = out.loc[female & (out["age"] == 112), "mort_rate"].iloc[0]
    row = out.loc[[last]].assign(age=114, mort_rate=1.0)
    return pd.concat([out.loc[:last], row, out.loc[last + 1:]], ignore_index=True)


# A terminal age past the contract's, refused by proj_len() as an issue age outside it is,
# as (case, the tables' edits, the References set, the point, the message, the point of the
# other sex that projects beside it, or None).  Cover runs to the mortality table's terminal
# age for the point's sex, so the table bounds the frame, and the compiled caches are sized
# from omega_age_max, 113, the shipped table's female terminal age: a table to 114 would run
# a female frame past them.  Point 4 is F45; point 1, the anchor cell, M30, whose terminal
# age is 109.  At the shipped bound each point refused projects, point 4 over 817 months and
# point 1 over 949 (the edges test), the female's terminal age at the bound itself.
TERMINAL_AGES = [
    ("a female terminal age of 114", {MORT: _female_to_114}, {}, 4,
     "point_id 4: mort_table.csv's terminal age for the point's sex, 114, is past "
     "omega_age_max, 113", 1),
    ("a terminal age above a bound lowered to 112", None, {"omega_age_max": 112}, 4,
     "point_id 4: mort_table.csv's terminal age for the point's sex, 113, is past "
     "omega_age_max, 112", 1),
    # The bound written as a float, which the compiled model holds as an int, printed as it
    # will.
    ("a terminal age above a bound lowered to 112, written as a float", None,
     {"omega_age_max": 112.0}, 4,
     "point_id 4: mort_table.csv's terminal age for the point's sex, 113, is past "
     "omega_age_max, 112", 1),
    ("a male terminal age above a bound lowered to 108", None, {"omega_age_max": 108}, 1,
     "point_id 1: mort_table.csv's terminal age for the point's sex, 109, is past "
     "omega_age_max, 108", None),
]


@pytest.mark.parametrize("case, edits, refs, point, message, beside", TERMINAL_AGES,
                         ids=[c[0] for c in TERMINAL_AGES])
def test_a_terminal_age_past_omega_age_max_is_refused_by_proj_len(tmp_path, case, edits,
                                                                  refs, point, message,
                                                                  beside):
    """``proj_len()`` refuses a point whose sex's terminal age is past ``omega_age_max``,
    naming it.

    ``WholeLife_JP_S`` projects to whatever terminal age its table gives.  The compiled
    model's caches are sized from the contract, cover to at most ``omega_age_max``, 113,
    the shipped table's female terminal age (``spec_sec.py``), so the frame refuses a
    point whose table runs past it, naming the point, the terminal age and the bound, as it
    refuses an issue age outside the contract, and every report with it
    (:data:`TERMINAL_AGES`): a female table to 114, on the shipped bound; the bound lowered
    to 112, below the shipped female 113, and to 108, below the male 109; and the bound
    written as a float, each by its whole message, the bound printed as the int the
    compiled model holds.  A point of the other sex, whose terminal age the bound admits,
    projects beside it.  ``Data`` reads the table either way.  Every Reference is set on a
    model just read, before its projection computes anything (K7).
    """
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.mort_table()) > 0
        _refused_exactly(_point(model, point).result_cf, message)
        _refused_exactly(_point(model, point).proj_len, message)
        if beside is not None:
            assert _point(model, beside).proj_len() == {1: 949}[beside]
    finally:
        _release_all(model)
        model.close()


def _drop_cohort(point, s):
    """An edit of the companion that drops ``point``'s row at entry anniversary ``s``."""
    return _lines(lambda t: t[~((t["point_id"] == point) & (t["s"] == s))])


def _cohorts_held(point, held, last, want):
    """What ``proj_len()`` says of a point whose companion holds ``held`` cohorts, its last
    at ``last``, where it holds ``want``."""
    return (f"point_id {point}: apl_cohort_sec.csv holds {held} cohorts, its last at s = "
            f"{last}, where this point holds one for each entry anniversary s from 0 to "
            f"{want - 1}, min(anniv_first(), prem_end()) - 1 on a point in force that can "
            f"hold a cohort, and none on any other")


# What proj_len() refuses of a point's APL cohorts, as (case, the table's edit, the
# companion's edit, the point, the message).  Point 13 is the suppressed APL point at 30,
# holding cohorts 0 to 2; point 14 at 167, 0 to 13; point 18 the conversion point at 108,
# the APL elected and a default rate of 0, holding none.  Which anniversaries a point
# reached is Data's, the last a premium is due the product's: a point that holds any
# cohort holds every one, an exhausted cohort at 0, so that one dropped from an extract is
# refused rather than read as no lives.  The count and the last anniversary are each
# checked: point 14 moved past its premium term to 200, where it reached anniversary 16
# and its premiums stopped at 15, holds one cohort for each of 0 to 14, and fifteen
# cohorts that skip the first for one entering at 15, when no premium fell due, have the
# count and not the last.
SHORT_COHORT = [
    ("an APL point in force with no cohort", None,
     _lines(lambda t: t[t["point_id"] != 14]), 14, _cohorts_held(14, 0, -1, 14)),
    ("a cohort missing, s = 5", None, _drop_cohort(14, 5), 14,
     _cohorts_held(14, 13, 13, 14)),
    ("the last cohort missing", None, _drop_cohort(14, 13), 14,
     _cohorts_held(14, 13, 12, 14)),
    ("the first cohort missing", None, _drop_cohort(13, 0), 13, _cohorts_held(13, 2, 2, 3)),
    ("one cohort on a point with no default", None, _extra(**_cohort(18, 0)), 18,
     _cohorts_held(18, 1, 0, 9)),
    ("a cohort past the last premium in place of the first",
     _set("duration_mth", [14], 200),
     _then(_lines(lambda t: t.assign(s=t["s"].where(t["point_id"] != 14, t["s"] + 1))),
           _extra(**_cohort(14, 15))), 14, _cohorts_held(14, 15, 15, 15)),
]


@pytest.mark.parametrize("case, edit, cohort_edit, point, message", SHORT_COHORT,
                         ids=[c[0] for c in SHORT_COHORT])
def test_cohorts_the_frame_does_not_read_whole_are_refused_by_proj_len(
        tmp_path, case, edit, cohort_edit, point, message):
    """``proj_len()`` refuses a point in force whose APL cohorts are not exactly those it
    reached (§6.3).

    A point in force reads each cohort it carries in, from every entry anniversary ``s`` it
    reached before the valuation month to the last a premium is due, ``0`` to
    ``min(anniv_first(), prem_end()) - 1``: one missing would read as a ``KeyError``, or, if
    the model read a missing cohort as empty, as lives lost without a word.  So the frame
    refuses it first, naming the point, the cohorts held and the last held, and so does
    every report and each cohort's accessor, which asks the frame first
    (:data:`SHORT_COHORT`).  ``Data`` reads the companion either way.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), cohort_edit)
    try:
        model.Data.apl_cohort()
        p = _point(model, point)
        _refused(p.result_cf, message)
        _refused(lambda: p.pols_apl_init(0), message)
    finally:
        _release_all(model)
        model.close()


def _cohort_cell(point, s, column, value):
    """An edit of the companion that writes ``value`` into ``column`` at ``(point, s)``."""
    def edit(table):
        at = (table["point_id"] == point) & (table["s"] == s)
        cells = table[column].astype(object)
        cells[at] = value(table.loc[at].iloc[0]) if callable(value) else value
        return table.assign(**{column: cells})
    return _lines(edit)


def _committed_value(kind, s_point, month, d):
    """``cv_pp(d)`` of that committed row, read once from the committed model."""
    key = (kind, s_point, month, d)
    if key not in _VALUES:
        model = mx.read_model(model_path(SEC), name=_name("value"))
        try:
            _VALUES[key] = _row(model, kind, s_point, month).cv_pp(d)
        finally:
            _release_all(model)
            model.close()
    return _VALUES[key]


_VALUES = {}


def _advance_refusal(point, s):
    """``proj_len()``'s whole message refusing APL cohort ``s``'s balance entering month 0
    off its year's advance, its values read from the model the test edited."""
    def message(model):
        cohort, p = model.Data.apl_cohort().loc[(point, s)], _point(model, point)
        d0, adv = p.duration_init(), p.apl_advance_due(p.duration_init())
        prev, init = (float(cohort["loan_apl_pp_prev_anniv_init"]),
                      float(cohort["loan_apl_pp_init"]))
        return (f"point_id {point}: APL cohort s = {s} enters month 0 with a balance of "
                f"{init}, where its balance at anniversary {d0}, {prev}, and the premium "
                f"advanced there, {adv}, give {prev + adv}")
    return message


def _value_refusal(point, s):
    """``proj_len()``'s whole message refusing APL cohort ``s``'s balance past the value
    its last test was made against."""
    def message(model):
        cohort, p = model.Data.apl_cohort().loc[(point, s)], _point(model, point)
        d0, adv = p.duration_init(), p.apl_advance_due(p.duration_init())
        prev = float(cohort["loan_apl_pp_prev_anniv_init"])
        return (f"point_id {point}: APL cohort s = {s} is in force with a balance at "
                f"anniversary {d0}, {prev}, and the premium advanced there, {adv}, "
                f"together {prev + adv}, above the value at anniversary {d0 + 1}, "
                f"{p.cv_pp(d0 + 1)}, which the continuation test made at {d0} would have "
                f"refused")
    return message


def _draw_refusal(point):
    """``proj_len()``'s whole message refusing a draw past the elected share of the
    value."""
    def message(model):
        p = _point(model, point)
        d0, util = p.duration_init(), p.pol_loan_util()
        prev, init, cv = p.loan_pp_prev_anniv_init(), p.loan_pp_init(), p.cv_pp(p.duration_init())
        return (f"point_id {point}: the 契約者貸付 enters month 0 at {init}, where its balance "
                f"at anniversary {d0}, {prev}, and the draw made there, at most the elected "
                f"{util} of the value, {cv}, give at most {prev + util * cv}")
    return message


def _excess_refusal(point):
    """``proj_len()``'s whole message refusing a paying cohort in force past its loan's
    excess."""
    def message(model):
        p = _point(model, point)
        d0 = p.duration_init()
        return (f"point_id {point}: a paying cohort is in force with a 契約者貸付 of "
                f"{p.loan_pp_prev_anniv_init()} at anniversary {d0}, above the value "
                f"there, {p.cv_pp(d0)}, which the loan-excess test made there would have "
                f"ended")
    return message


def _paid_up_refusal(point):
    """``proj_len()``'s whole message refusing a 払済保険金額 off the value bought."""
    def message(model):
        p = _point(model, point)
        q = p.pua_year()
        due = max(p.cv_base_pp(q - 1), 0.0) / p.epv_death(p.age_at_entry() + q - 1)
        return (f"point_id {point}: the 払済保険金額 carried, {p.pua_sum_assured_init()}, is "
                f"not the {due} the conversion at anniversary {q - 1} buys on the point's "
                f"basis")
    return message


def _within_value(point, s, past):
    """An edit of the companion that puts APL cohort ``s`` of row ``point``, the APL point
    at 167, at a year-opening balance and advance ``past`` the value at anniversary 14,
    ``cv_pp(14)``, its balance entering month 0 that plus the advance."""
    cv = lambda r: _committed_value("derived", 5, 167, 14)          # noqa: E731
    return _then(_cohort_cell(point, s, "loan_apl_pp_prev_anniv_init",
                              lambda r: cv(r) - P + past),
                 _cohort_cell(point, s, "loan_apl_pp_init", lambda r: cv(r) + past))


# A mid-year history the contract does not give, refused by proj_len(), as (case, the
# table's edit, the companion's edit, the point, its whole message, read from the model the
# edit makes, or None where it projects).  Point 13 is the suppressed APL point at 30, d0 2,
# its cohort s = 2 entered at anniversary 2 and in force; point 14 at 167, d0 13, its
# cohorts 5 to 13 in force, each advanced the ¥174,960 premium at anniversary 13 and each
# within the value at 14, ``cv_pp(14)``, with it; point 16 the loan point at 474, in its
# draw's policy year, its draw at anniversary 39 80% of the value, the cap once paid up,
# below the 90% it elects; point 17 the loan point moved to 630, mid-year after its loan
# excess at anniversary 52, the loan above the value there; point 19 the conversion point
# at 115, its 払済保険金額 carried.  Each edge is a cent apart: an APL balance held to the
# year-opening balance plus that year's advance, and that sum to the value its last test
# was made against, a draw to at most the elected share of the value, whatever the cap it
# was made under, and a 払済保険金額 to the value the conversion buys, are refused two cents
# past and read 0.9 of a cent past.
P = 174960.0
HISTORY = [
    ("an APL cohort missing its year's advance",
     None, _cohort_cell(14, 5, "loan_apl_pp_init",
                        lambda r: r["loan_apl_pp_prev_anniv_init"]), 14,
     _advance_refusal(14, 5)),
    ("an APL cohort two cents past its advance",
     None, _cohort_cell(14, 5, "loan_apl_pp_init",
                        lambda r: r["loan_apl_pp_prev_anniv_init"] + P + 0.02), 14,
     _advance_refusal(14, 5)),
    ("an APL cohort 0.9 of a cent past its advance",
     None, _cohort_cell(14, 5, "loan_apl_pp_init",
                        lambda r: r["loan_apl_pp_prev_anniv_init"] + P + 0.009), 14, None),
    ("an APL cohort two cents past the value its test was made against",
     None, _within_value(14, 5, 0.02), 14, _value_refusal(14, 5)),
    ("an APL cohort 0.9 of a cent past the value its test was made against",
     None, _within_value(14, 5, 0.009), 14, None),
    ("an exhausted APL cohort off its advance, read as no lives",
     None, _cohort_cell(14, 2, "loan_apl_pp_init", 0.0), 14, None),
    ("a cohort entered at the year's anniversary holding a balance there",
     None, _then(_cohort_cell(13, 2, "loan_apl_pp_prev_anniv_init", 100.0),
                 _cohort_cell(13, 2, "loan_apl_pp_init", 100.0 + P)), 13,
     lambda model: "point_id 13: APL cohort s = 2 entered at the anniversary that opened "
                   "the year under way, so its balance there is 0, not 100.0"),
    ("a draw two cents past the elected share of the value",
     lambda t: t.assign(loan_pp_init=t["loan_pp_init"].where(
         t.index != 16, t.at[16, "loan_pp_init"] * 9 / 8 + 0.02)),
     None, 16, _draw_refusal(16)),
    ("a draw 0.9 of a cent past the elected share of the value",
     lambda t: t.assign(loan_pp_init=t["loan_pp_init"].where(
         t.index != 16, t.at[16, "loan_pp_init"] * 9 / 8 + 0.009)), None, 16, None),
    ("a draw below the cap, made under a lower one",
     lambda t: t.assign(loan_pp_init=t["loan_pp_init"].where(
         t.index != 16, t.at[16, "loan_pp_init"] / 2)), None, 16, None),
    ("a paying cohort in force past its loan's excess",
     _set("duration_mth", [17], 630), None, 17, _excess_refusal(17)),
    ("no paying cohort left past its loan's excess",
     _then(_set("duration_mth", [17], 630), _set("policy_count", [17], 0.0)), None, 17,
     None),
    ("a 払済保険金額 two cents off the value bought",
     lambda t: t.assign(pua_sum_assured_init=t["pua_sum_assured_init"].where(
         t.index != 19, t.at[19, "pua_sum_assured_init"] + 0.02)), None, 19,
     _paid_up_refusal(19)),
    ("a 払済保険金額 0.9 of a cent off the value bought",
     lambda t: t.assign(pua_sum_assured_init=t["pua_sum_assured_init"].where(
         t.index != 19, t.at[19, "pua_sum_assured_init"] - 0.009)), None, 19, None),
]


@pytest.mark.parametrize("case, edit, cohort_edit, point, message", HISTORY,
                         ids=[c[0] for c in HISTORY])
def test_a_history_the_contract_does_not_give_is_refused_by_proj_len(
        tmp_path, case, edit, cohort_edit, point, message):
    """``proj_len()`` holds a mid-year history to the contract, to a cent (§6.3, after
    UKLIB-SEC-PLAN.md §6.4, *Record — M5*, *Carried*).

    Mid-year the balances at the two instants differ by what the anniversary opening the
    year added, history the contract fixes: an APL cohort in force was advanced the premium
    then due, :func:`apl_advance_due`, since its test passed, its being in force records,
    and so held a balance which, with that advance, lay within the value at the next
    anniversary, the test's value, at any loan rate from 0 to 8%; a cohort that entered then
    opens at 0; the 契約者貸付 drew at most its elected share of the value there, in its
    draw's year alone; and a paying cohort in force held a loan within the value there, or
    the loan-excess test would have ended it.  The rate the balances grew at before, the
    cap the draw was made under and the test made at that anniversary are history no
    Reference gives, so none is checked again against today's References, which a
    sensitivity may move.  And a 払済保険金額 carried from before the valuation month is what
    the conversion buys on the point's own basis, ``CV(p - 1) / A(x + p - 1)``, the
    契約者貸付 that alone could make it history refused before a conversion.  Each is held to
    a cent (:data:`HISTORY`): refused two cents off, by the whole message, which names the
    point and every value it compares, and read 0.9 of a cent off; an exhausted cohort's
    balances, which nothing reads, are held to nothing but their sign.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), cohort_edit)
    try:
        p = _point(model, point)
        if message is None:
            assert len(p.result_cf()) == p.proj_len() and p.check_pols_roll_fwd(), case
        else:
            want = message(model)
            with pytest.raises(Exception) as excinfo:
                p.result_cf()
            assert f"ValueError: {want}" in str(excinfo.value).splitlines(), str(
                excinfo.value)
    finally:
        _release_all(model)
        model.close()


# Each Reference with a domain, at its edges, as (case, the Reference, its value, the
# points it is read on, what the model does): "accepted", every such point projected and
# the twin of the S point that reads it S's in every cell under the same value; "refused",
# proj_len() refusing the Reference on every such point.  i_loan is the loans' rate, which
# the 約款 caps at 年8%, i_loan_max [S1] [S7] [S10], and which every point reads, the
# 契約者貸付's roll reading it at a balance of 0: a NaN or an infinity there would turn every
# death and surrender benefit to 0 through the floors, so that a value not finite is
# refused on every point, and one off its range on the points with the APL or a loan;
# loan_cap_pay and loan_cap_paidup are shares of the value, read by the draw alone;
# lapse_beta and lapse_dyn_cap feed a clamp, min(cap, max(1, ...)), which keeps no NaN in
# either order, read on a dynamic-surrender point alone; div_period counts years, a float
# refused when not whole, so that 2.5 is refused rather than read as a five-year period cut
# short, and div_spread is a share of the value, both read by the dividend alone.  Each of
# the four but i_loan is read on its readers only, each read behind its module's test, so a
# point that reads none takes whatever they are.  And each Reference a refusal prints has a
# refused case written as an int, which the compiled model holds as a C double and prints
# as float() prints it, "not -1.0" (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C
# step*): a refusal that printed one as set would pass every float case.  lapse_beta and
# lapse_dyn_cap are refused only where they are not finite, which no int is.  The bounds,
# i_loan_max and the tolerances not finite are NONFINITE_DOMAINS'.
REFERENCES = [
    *[(f"i_loan at {case}", "i_loan", value, readers, outcome)
      for case, value, readers, outcome in (
          ("0", 0.0, "loan", "accepted"), ("the ceiling, 0.08", 0.08, "loan", "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "loan", "refused"),
          ("the float above the ceiling", math.nextafter(0.08, 1.0), "loan", "refused"),
          ("the int -1", -1, "loan", "refused"),
          ("NaN", math.nan, "every", "refused"), ("infinity", math.inf, "every", "refused"),
          ("minus infinity", -math.inf, "every", "refused"))],
    *[(f"{ref} at {case}", ref, value, "loan_cap", outcome)
      for ref in ("loan_cap_pay", "loan_cap_paidup")
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
          ("the int 2", 2, "refused"), ("NaN", math.nan, "refused"))],
    *[(f"{ref} at {case}", ref, value, "dyn", outcome)
      for ref in ("lapse_beta", "lapse_dyn_cap")
      for case, value, outcome in (
          ("1", 1.0, "accepted"), ("NaN", math.nan, "refused"),
          ("infinity", math.inf, "refused"), ("minus infinity", -math.inf, "refused"))],
    *[(f"div_period at {case}", "div_period", value, "dividend", outcome)
      for case, value, outcome in (
          ("10", 10.0, "accepted"), ("2.5", 2.5, "refused"), ("0", 0.0, "refused"),
          ("-5", -5.0, "refused"), ("the int 0", 0, "refused"),
          ("NaN", math.nan, "refused"))],
    *[(f"div_spread at {case}", "div_spread", value, "dividend", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
          ("the int 2", 2, "refused"), ("NaN", math.nan, "refused"))],
]

# The S point whose twin each Reference is compared on, which points read it, and the
# message each refusal gives, by Reference and readers.
REFERENCE_TWIN = {"loan": 5, "loan_cap": 7, "dyn": 8, "dividend": 9}
REFERENCE_READERS = {
    "every": lambda p: True,
    "loan": lambda p: p.apl_active() or (p.pol_loan_util() > 0.0 and p.pol_loan_year() > 0),
    "loan_cap": lambda p: p.pol_loan_util() > 0.0 and p.pol_loan_year() > 0,
    "dyn": lambda p: p.dyn_lapse(),
    "dividend": lambda p: p.dividend_type() == "five_year",
}
REFERENCE_MESSAGES = {
    ("i_loan", "every"): "i_loan must be a finite number, not {}",
    ("i_loan", "loan"): "i_loan must be a number from 0 to i_loan_max, 0.08, not {}",
    ("loan_cap_pay", "loan_cap"): "loan_cap_pay must be a number from 0 to 1, not {}",
    ("loan_cap_paidup", "loan_cap"): "loan_cap_paidup must be a number from 0 to 1, not {}",
    ("lapse_beta", "dyn"): "lapse_beta must be a finite number, not {}",
    ("lapse_dyn_cap", "dyn"): "lapse_dyn_cap must be a finite number, not {}",
    ("div_period", "dividend"): "div_period must be a whole number of years above 0, not {}",
    ("div_spread", "dividend"): "div_spread must be a number from 0 to 1, not {}",
}


@pytest.mark.parametrize(
    "case, ref, value, readers, outcome",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[4] == "accepted" else ())
     for c in REFERENCES])
def test_a_reference_off_its_domain_is_refused(case, ref, value, readers, outcome):
    """A Reference off its domain is refused on the points that read it, and on it every
    such point projects (§6.3, T5).

    ``WholeLife_JP_S`` reads each as it is: a loan rate past the 約款's ceiling, or not a
    number, which its floors read as no loan on every point; a share of the value past 1;
    a NaN that a clamp loses at its floor; a dividend period of 2.5 or of 0, which divides
    by zero.  This model keeps S's formulas, and its frame refuses such a value on every
    point that reads it, naming the point and the Reference, the float next outside an
    edge among them, and NaN, which no comparison passes (:data:`REFERENCES`): a loan rate
    not finite on every point, a point with neither the APL nor a loan among them.  Inside
    each domain the frame refuses no such point, and the twin of S's point is S's in every
    cell under the same value: those cases run with the full grid, the refusals by
    default.  A point without the module reads none of the others.  The value is set in
    both models as each is read, before either computes anything (K7).
    """
    sec = mx.read_model(model_path(SEC), name=_name("refs"))
    s = mx.read_model(model_path(TWIN), name=_name("refs_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        points = [label for label in table.index]
        reads = [label for label in points
                 if REFERENCE_READERS[readers](_point(sec, label))]
        others = [label for label in points if label not in reads]
        assert reads and (others or readers == "every")
        if readers == "every":
            neither = _label(table, "twin", 2, 0)
            assert not REFERENCE_READERS["loan"](_point(sec, neither))
        if outcome == "refused":
            for label in reads:
                _refused(_point(sec, label).result_cf,
                         f"point_id {label}: "
                         + REFERENCE_MESSAGES[ref, readers].format(float(value)))
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, REFERENCE_TWIN[readers])
            twin = _point(sec, _label(table, "twin", REFERENCE_TWIN[readers], 0))
            _sweep_s(s_proj)
            assert _compare(s_proj, twin, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        if others:
            assert _point(sec, others[0]).proj_len() > 0
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# The contract's bounds, i_loan_max and the two tolerances not finite, as (case, the
# Reference, the value), each refused by name on every point, first in the frame, a point
# that does not read it among them (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10,
# M4 and Term's pool* and *Decided at the review of M5*): at NaN a bound bounds nothing, no
# comparison with NaN holding, and at an infinity it bounds nothing or its refusal's int()
# raises OverflowError in place of the message; i_loan_max bounds nothing at +inf, and at
# NaN or -inf refuses the points with the APL or a loan, which read it as i_loan's ceiling,
# in words that blame i_loan; and a tolerance at infinity passes every check whatever it
# compares, and at NaN or minus infinity fails it whatever it compares.  The compiled model
# holds each bound of the contract as an int and raises as it is set (UNHELD); i_loan_max
# and each tolerance are doubles, which the compiled refusal test takes.  Data's horizon
# not finite is Data's, in the horizon's own test.
NONFINITE_DOMAINS = [
    (f"{ref} at {case}", ref, value)
    for ref in ("issue_age_min", "issue_age_max", "omega_age_max", "i_loan_max",
                "roll_fwd_tol", "val_tol")
    for case, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (J6): each bound at a value at which it breaks, i_loan_max at infinity, at
# which it bounds nothing, and each tolerance at infinity, the value at which the W1 probe
# found it vacuous, every check True on every point, where at NaN and minus infinity every
# check reading it failed already.
NONFINITE_CORE = frozenset({"issue_age_min at NaN", "issue_age_max at infinity",
                            "omega_age_max at minus infinity", "i_loan_max at infinity",
                            "roll_fwd_tol at infinity", "val_tol at infinity"})

# The int References the compiled model holds as C long long s, the contract's bounds of
# NONFINITE_DOMAINS and Data's horizon, and so the values of them the refusal test cannot
# set compiled: one is truncated as it is set, 12.5 to 12, and a NaN or an infinity cannot
# be set at all, which raises as it is set.  The Projection and Data docstrings and
# model-sec.md say to set each whole; the refusal test holds what the compiled model does
# with each such value (UNHELD), and compares every other case.
INT_REFERENCES = ("issue_age_min", "issue_age_max", "omega_age_max",
                  "Data.future_horizon_mth")


def _held_compiled(refs):
    """Whether the compiled model holds every Reference of ``refs`` as set: a value of an
    int Reference (:data:`INT_REFERENCES`) that is a whole, finite number."""
    return all(ref not in INT_REFERENCES
               or (isinstance(value, (int, float)) and math.isfinite(value)
                   and value == int(value))
               for ref, value in refs.items())


# The extract's point the frame refuses otherwise in the test below: its first, issued at
# 5, below issue_age_min, the first refusal after the Reference's.
NOT_ISSUED_AGE = 5


@pytest.mark.parametrize(
    "case, ref, value",
    [pytest.param(*c, id=c[0], marks=() if c[0] in NONFINITE_CORE else FULL_ONLY)
     for c in NONFINITE_DOMAINS])
def test_a_bound_or_a_tolerance_not_finite_is_refused_on_every_point(tmp_path, case, ref,
                                                                     value):
    """A bound of the contract, ``i_loan_max`` or a tolerance that is not finite is
    refused by name on every point, before anything else the frame refuses (T5;
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*).

    ``issue_age_min``, ``issue_age_max`` and ``omega_age_max`` are read by ``proj_len()``
    alone, which compares each and prints it as an int; ``i_loan_max`` by ``proj_len()``
    alone, which compares ``i_loan`` with it on a point with the APL or a loan; and
    ``roll_fwd_tol`` and ``val_tol`` by the checks alone (:data:`NONFINITE_DOMAINS`).  On a
    model read for the value, on the extract labelled otherwise than by position
    (:func:`_extract`), its first point issued at an age the contract does not write
    (:data:`NOT_ISSUED_AGE`), every point's reports are refused, naming the point by its
    label and the Reference, its value printed as ``float()`` prints it, by the whole
    message, the point not issued among them, so that no refusal of the frame comes before
    the Reference's; and under a tolerance each of the six checks of every point is
    refused with the same message, so that no check answers on a point whose reports are
    refused, those over the anniversaries asking ``proj_len()`` as those over the months
    do.  By default each Reference at one value (:data:`NONFINITE_CORE`), and every value
    with the full grid.
    """
    extract, cohorts = _extract()
    extract = _set("issue_age", [EXTRACT_LABELS[0]], NOT_ISSUED_AGE)(extract)
    model = mx.read_model(_sec_inputs(tmp_path, extract, cohorts), name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(extract.index):
            assert label != position + 1, label
            message = f"point_id {label}: {ref} must be a finite number, not {float(value)}"
            p = _point(model, label)
            _refused_exactly(p.result_cf, message)
            for check in (CHECKS if ref.endswith("_tol") else ()):
                _refused_exactly(p.cells[check], message)
    finally:
        _release_all(model)
        model.close()


# i_loan_max lowered below the shipped i_loan, as (the bound, as the refusal prints it):
# written as a float, and as an int, which the compiled model holds as a C double and the
# refusal prints as float() prints it.
LOAN_CEILINGS = [(0.02, "0.02"), (0, "0.0")]


@pytest.mark.parametrize("ceiling, printed", LOAN_CEILINGS,
                         ids=[f"i_loan_max at {c!r}" for c, _ in LOAN_CEILINGS])
def test_i_loan_max_bounds_the_loan_rate(ceiling, printed):
    """``i_loan_max`` is the Reference that bounds ``i_loan``: lowered below the shipped
    2.75%, it refuses every point that reads the rate, naming the bound, and at the shipped
    8% the same points project.  The bound is written as a float and as an int, each
    printed as ``float()`` prints it (:data:`LOAN_CEILINGS`)."""
    model = mx.read_model(model_path(SEC), name=_name("ceiling"))
    try:
        model.Projection.i_loan_max = ceiling
        table = model.Data.model_point_table()
        reads = [label for label in table.index
                 if REFERENCE_READERS["loan"](_point(model, label))]
        assert reads
        for label in reads:
            _refused(_point(model, label).result_cf,
                     f"point_id {label}: i_loan must be a number from 0 to i_loan_max, "
                     f"{printed}, not 0.0275")
    finally:
        _release_all(model)
        model.close()


# The References every point reads that no point refuses not finite, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): the
# three expenses and the two commission rates reach the cash flow statement in every month
# of cover, the acquisition expense and the initial commission times a count issued of 0 on
# a point in force, so that its residual is NaN, NaN itself or inf - inf, and check_net_cf
# fails on every committed point, but the renewal commission's, which reaches no month of
# the six points past their premiums, 12, 16, 17, 18, 19 and 22, where no number changes;
# and the inflation reaches no month before the valuation date's first anniversary, NaN or
# an infinity to the power 0 being 1, so point 22, whose frame is one month, changes no
# number, and every other fails check_net_cf (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*; the W1 probe in M4's record).  No cap, floor or
# switch reads any of them as another value.  The default run asks each Reference at NaN,
# and the full grid at both infinities too (J6).
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value,
     {"inflation_rate": (22,), "comm_renewal_rate": (12, 16, 17, 18, 19, 22)}.get(ref, ()))
    for ref in ("expense_acq", "expense_maint", "expense_claim", "inflation_rate",
                "comm_init_rate", "comm_renewal_rate")
    for name, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The three reports, which every number a point publishes is in.
REPORTS = ("result_cf", "result_pols", "result_val")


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
    :data:`HELD_NONFINITE`, the Reference set before it computes anything; on each
    committed point ``check_net_cf`` is the bool False, or else every check is True and
    every report, ``result_cf``, ``result_pols`` and ``result_val``, is the shipped
    model's, NaN for NaN: on the points :data:`HELD_NONFINITE` names and no other.  So a
    value read silently as a number on a point, by a cap that absorbs an infinity or a
    switch that reads NaN as on, a check made vacuous, or a refusal of it on some points
    alone fails here.  The default run asks each Reference at NaN, and the full grid at
    both infinities too.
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
            assert all(p.cells[check]() is True for check in CHECKS), (case, label)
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


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A paying count of 0 is a point that projects its APL cohorts alone, or nothing; a
    duration of ``175.0`` is a whole number of months, read back as the int the policy
    clock counts in; a policy issued 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits.  A point that elects the APL
    and carries every cohort it reached, with no default to come, carries them, its
    ``default_rate`` 0.  A 契約者貸付 exactly at the value at the year's anniversary is
    accepted mid-year, and a 年満了 five-year term on a sum assured of ¥10,000,000.  A
    basis whose two rates differ is accepted, and on it the reserve identity is 0 by
    definition; and a basis at 0, the least rate ``Data`` admits, on the oldest issue age,
    where every value stays within the sum assured, as at every rate of 0 or more.  And
    each bound of the contract at its edge projects: an issue age of 15 and of 80, and sums
    assured of ¥2,000,000 and ¥50,000,000.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 948)
    future = _label(committed, "future", 6, -13)
    cliff = _label(committed, "derived", 1, 175)
    apl = _label(committed, "derived", 5, 167)
    dyn = _label(committed, "derived", 8, 178)
    excess = _label(committed, "derived", 7, 624)
    probe = _row(sec_model, "derived", 7, 624)
    at_value = probe.cv_pp(52)

    def edit(table):
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("duration_mth", [excess], 630.0)(table)
        table = _set("loan_pp_prev_anniv_init", [excess], at_value)(table)
        table = _set("loan_pp_init", [excess], at_value)(table)
        table = _set("issue_age", [2], 15)(table)
        table = _set("sum_assured", [3], 50000000.0)(table)
        table = _set("prem_term", [4], 5)(table)
        table = _set("i_cv", [10], 0.0)(table)
        table = _set("i_std", [10], 0.0)(table)
        return _set("i_std", [cliff], 0.01)(table)

    def cohorts(t):
        rows = [_cohort(dyn, s) for s in range(15)]
        return pd.concat([t, pd.DataFrame(rows)], ignore_index=True)

    model = _read_edited(tmp_path, edit, _lines(cohorts))
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, cliff)
        assert p.duration_mth(0) == 175 and type(p.duration_mth(0)) is int
        assert p.i_std() != p.i_cv() and p.check_reserve_identity_resid(15) == 0.0
        assert p.check_reserve_identity()
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 1069, 1.0)
        held = _point(model, dyn)
        assert held.default_rate(2) == 0.0 and held.apl_cohorts_held() == 15
        assert held.apl_active() and held.check_pols_roll_fwd()
        q = _point(model, excess)
        assert q.loan_pp(52) == q.cv_pp(52) and q.proj_len() == 319
        assert q.loan_fail_year() == 53 and q.check_pols_roll_fwd()
        assert _point(model, apl).check_pols_roll_fwd()
        for point, months in ((1, 949), (2, 1129), (3, 949), (4, 817), (10, 349)):
            assert len(_point(model, point).result_cf()) == months, point
            assert _point(model, point).check_pols_roll_fwd(), point
        z = _point(model, 10)
        assert (z.i_cv(), z.i_std()) == (0.0, 0.0) and z.check_reserve_identity()
        assert all(z.cv_pp(d) <= z.sum_assured() for d in range(z.proj_years() + 1))
    finally:
        _release_all(model)
        model.close()


def _every_state_months(p):
    """The S months S point ``p`` is restated at, each after the twin's month, 0.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5), the months either side
    of each anniversary at which its state moves otherwise than by a month's decrements, and
    the anniversary itself, where the two instants of every balance meet: the first policy
    year's first and last months and the first anniversary, through which ``Data``'s rules
    for a policy not yet in force end; 払込満了, where the suppression ends; the last
    anniversary a premium is due, past which no cohort enters and the advances end; the
    conversion; the draw and the anniversary after it, between which the two instants of
    the 契約者貸付 part; the loan excess; the APL cohorts' exhaustions, the first two and the
    last two and every tenth between, of S's own exhaustion anniversaries; and the terminal
    year's edges, its first two months and its last.  With ``JPLIB_SEC_FULL=1``, every
    anniversary and the months either side of it, the edges of every window: every rule
    ``Data`` and ``proj_len()`` hold is anchored at an anniversary, on columns constant
    within a policy year, and a count crosses 0 only in an anniversary's month or the month
    after it, so these months reach every outcome of a rule that every month would.
    """
    end = p.proj_len()
    if SEC_FULL:
        return [m for m in range(1, end) if m % 12 in (11, 0, 1)]
    events = {12 * p.prem_end()}
    if p.prem_term() > 0:
        events.add(p.prem_period_months())
    if p.pua_year() > 0:
        events.add(12 * (p.pua_year() - 1))
    if p.pol_loan_util() > 0.0 and p.pol_loan_year() > 0:
        events |= {12 * (p.pol_loan_year() - 1), 12 * p.pol_loan_year(),
                   12 * p.loan_fail_year()}
    if p.apl_active():
        fails = sorted({p.apl_fail_year(s) for s in range(p.prem_end())})
        events |= {12 * d for d in (*fails[:2], *fails[2:-2:10], *fails[-2:])}
    months = {1, 11, 12, 13, end - 13, end - 12, end - 1,
              *(m for a in events for m in (a - 1, a, a + 1))}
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
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table, cohorts)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    return _sec_inputs(root, table, companions[COHORT]), table, companions[COHORT]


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
            model.Data.apl_cohort()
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


# The loan rate the every-state test's first set of inputs runs S at, the 約款's ceiling,
# under which the balances grow faster and the APL cohorts and the 契約者貸付 exhaust sooner.
CEILING = {"i_loan": 0.08}

# The S points whose opening state is more than a count, which the every-state test's
# default run restates: the conversion point, the two APL points and the loan point.
STATEFUL_POINTS = (4, 5, 6, 7)


def test_every_state_s_reaches_is_accepted_in_force(tmp_path):
    """Every state ``WholeLife_JP_S`` reaches is a valid opening state (T5).

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
    can be, so they must accept each state the S model reaches: a rule exercised only on
    the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the edges of its windows, or with
    ``JPLIB_SEC_FULL=1`` at every anniversary and the months either side of it
    (:func:`_every_state_months`), into one table and one companion beside the twins:
    ``Data`` reads both, and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5,
    precised at M10).  The test runs on each set of inputs on which the states differ
    (precised at M9), the default run on the first, and asserts which states each moves:

    * the ceiling's, under :data:`CEILING`, the 約款's 8%, under which every balance grows
      faster, the APL cohorts exhaust sooner and the loan outgrows the value sooner: by
      default on :data:`STATEFUL_POINTS`, the points whose state is more than a count, and
      with ``JPLIB_SEC_FULL=1`` on S's ten points and six variants, which add cohorts by
      the dozen, a conversion under the APL, a loan that outgrows the value beside the APL,
      capped mortality;
    * and with ``JPLIB_SEC_FULL=1``, the splice's, the same points at the shipped loan rate,
      expense inflation at 0, which moves no state (:data:`SPLICED_REFS`), from which the
      ceiling moves the 契約者貸付's balances and the paying count after its excess.

    S as shipped, under its own References, reaches the splice's states on its ten points,
    as M3 found restating every month of both (``_states_apart`` empty), so it is not
    restated a third time.  ``WholeLife_JP_SEC`` refuses no state ``WholeLife_JP_S`` reaches
    on these inputs, so none is set aside.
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
            folder, rows, cohorts = _restated(tmp_path / tag, s, reached)
            assert len(rows) == len(s.Data.model_point_table()) + len(reached)
            states[tag] = rows.set_index(["source_policy_id", "source_mth"])
            refused = _refused_in_force(folder, refs)
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
    finally:
        for model in models.values():
            _release_all(model)
            model.close()
    assert not found, found
    if SEC_FULL:
        apart = _states_apart(states["spliced"], states["ceiling"])
        assert apart == {"policy_count", "loan_pp_prev_anniv_init", "loan_pp_init"}, apart


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds F at ages 15 to 113 on lines 2 to 100, then M at 15 to 109 on lines 101 to 195, each
# sex's last age its terminal age, at a rate of 1; lapse_table.csv policy years 1 to 3 on
# lines 2 to 4.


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
TERMINAL = (f"{MORT}: each sex must give a rate of 1 at its last age, its terminal age, and "
            f"at no other; ")


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 15, the table's first, to its own "
            f"last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap or a "
         f"repeat; ")


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point.  A value no point reads is refused too.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[136]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[121]", 1),
    ("an infinite terminal rate", MORT, _written("mort_rate", float("inf"), _mort("F", 113)),
     "mort_age_first", RATE + "[100]", 1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[27]", 1),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[146]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("F", 20)),
        _written("mort_rate", float("nan"), _mort("M", 20))),
     "mort_age_first", RATE + "[7, 106]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [121]", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 15)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [2]", 1),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole, at the
    # bound itself (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [121]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 21)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [8]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [27, 196]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F"), 1),
    ("a sex without its terminal age", MORT, _dropped(_mort("F", 113)), "mort_age_first",
     TERMINAL + "sex F gives a rate of 1 on lines [], where its last age, 112, is on line "
     "[99]", 1),
    ("a rate of 1 before the terminal age", MORT, _written("mort_rate", 1.0, _mort("M", 100)),
     "mort_age_first", TERMINAL + "sex M gives a rate of 1 on lines [186, 195], where its "
     "last age, 109, is on line [195]", 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5, _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]", 1),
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
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 2)), "lapse_last_year",
     YEARS + "no line holds policy_year 2", 1),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 3)), "lapse_last_year",
     YEARS + "policy_year 3 repeats on lines [4, 5]", 1),
    ("no policy year 1", LAPSE, _dropped(_key_is("policy_year", 1)), "lapse_last_year",
     YEARS + "no line holds policy_year 1", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file, edit,
                                                                  cell, message, point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``WholeLife_JP_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; an infinite one, which the cap reads as certain death; a key that is not whole,
    gapped or repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong
    row; and a sex whose table ends before its rate reaches 1, or reaches it early, as a
    frame that leaves lives in force past it or one cut short.  Here the cell the
    projection asks first refuses each, naming the file, the column and its lines
    (:data:`UNREADABLE`), and so does a projection of a point that reads the table.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


def test_a_read_below_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read before the mortality table's first age is refused by the one cell that reads
    it.

    ``WholeLife_JP_S``'s lookup raises ``KeyError`` beyond the table, naming no point.  Here
    the rate at an attained age the table does not hold raises ``ValueError`` naming the
    point and the age: the table cut to ages 31 and up leaves the anchor cell issued at 30
    without its first rate.  No read is past the table: each sex ends at its terminal age,
    where the frame ends, which ``Data`` holds.
    """
    cut = {MORT: _dropped(lambda t: t["age"] < 31)}
    model = _read_edited(tmp_path, lambda t: t, edits=cut)
    try:
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 30")
        assert len(_point(model, 9).result_cf()) == 589
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_whole_life_jp_s_reads_it(sec_model, tmp_path,
                                                                     grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``WholeLife_JP_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    Each assumption table's keys, the model point table's ``duration_mth`` and the
    companion's keys are written as floats, and every committed point projects what the
    committed tables project, exactly: :data:`KEYED_POINTS` by default, and the others with
    the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year")}
    model = _read_edited(tmp_path, as_float("duration_mth"), as_float("point_id", "s"),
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
# Beside S as shipped: T6, result_pols, the product's own facts and K14's history
#
# Every test that reads S as shipped, swept, is in this class, whose fixture s_model is,
# so that S is closed as the class ends (s_model).


def _restated_from(tmp_path, tag, s_table, refs, rows):
    """S on ``s_table``, read from a copy of its inputs under ``refs``, and the SEC table
    and cohorts the generator restates from it at ``rows``, ``(S point, month)``: ``(S
    model, SEC folder)``; the caller closes the S model."""
    s = mx.read_model(temp_inputs(tmp_path / f"{tag}_s", model_path(TWIN),
                                  model_points=s_table), name=_name(f"{tag}_s"))
    for ref, value in refs.items():
        setattr(s.Projection, ref, value)
    table, companions = build_sec_table(
        dataclasses.replace(SPEC, derived=tuple(rows), future=()), s)
    return s, _sec_inputs(tmp_path / f"{tag}_sec", table, companions[COHORT])


# The loan rate the K14 balance tests take the history at, where today's is the shipped
# 2.75%.
HISTORY_RATE = 0.04


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, K14's history tests, the basis and
    inflation: the tests that read ``s_model``, with the product's facts between them."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` and ``apl_cohort_sec.csv`` are what WholeLife_JP_S
        and its table generate today.

        Every row and column, the text cells, the basis, the opening state and each cohort's
        count and balances included: an edit to an S row the table copies or derives from, or
        to an S formula a row's state is read from, fails here until ``python
        tools/gen_sec_points.py WholeLife_JP_SEC`` regenerates them, in the same commit.  Text
        and integers compare exactly, and a float by its value, to 1e-12, because the text the
        writer picks for a computed float depends on the platform's parser (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model, s_model):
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

    # ---------------------------------------------------------------------------
    # The product's own facts

    def test_the_two_clocks_on_the_shipped_points(self, sec_model):
        """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

        On a twin of S's new business the two coincide, and its policies enter as new business
        at ``t = 0``.  The anchor cell valued at 175 is in policy year 15, at attained age 44 at
        ``t = 0``, its anniversary on or before the valuation date 14 and the first it makes
        15, policy month 180, at ``t = 5``, where its cliff falls; it has 774 months of cover
        left and no new business.  Valued at 180, its anniversary is the valuation date's, 15,
        both the anniversary on or before it and the first it makes.  The point issued 13
        months on has nothing in force and nothing to do before ``t = 13``, and a frame of 962
        months.  The anchor cell in its terminal month has a one-month frame, its policies
        dying there, none carried into ``t = 1``.  A timing the model does not know is refused
        rather than answered with another count, and so is a kind.
        """
        twin = _row(sec_model, "twin", 1, 0)
        assert [twin.duration_mth(t) for t in (0, 1, 948)] == [0, 1, 948]
        assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
            0, 0.0, 1.0, 1.0)
        assert (twin.end_mth(), twin.proj_len(), twin.duration_init(),
                twin.anniv_first()) == (949, 949, 0, 0)
        old = _row(sec_model, "derived", 1, 175)
        assert (old.duration_mth(0), old.duration(0), old.policy_year(0), old.age(0)) == (
            175, 14, 15, 44)
        assert (old.duration_init(), old.anniv_first(), old.proj_len()) == (14, 15, 774)
        assert [old.lapse_spike_rate(t) for t in (4, 5, 6)] == [0.0, 0.15, 0.0]
        assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
        on = _row(sec_model, "derived", 1, 180)
        assert (on.duration_init(), on.anniv_first()) == (15, 15)
        fut = _row(sec_model, "future", 6, -13)
        assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 962)
        assert not fut.is_active(12) and fut.is_active(13)
        assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
        last = _row(sec_model, "derived", 1, 948)
        assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 109, 80)
        assert last.mort_rate(0) == 1.0 and last.pols_if(0) > 0.0
        assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0
        _refused(lambda: old.pols_if_at(0, 9), "invalid timing")
        _refused(lambda: old.claims(0, UNKNOWN_KIND), "invalid kind")

    @pytest.mark.parametrize("grid", GRIDS)
    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model, grid):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of itself, so
        each committed row is compared with its S point frame by frame and cell by cell, at the
        shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the twelve
        derived rows from their months, and the row issued 13 months on from S's issue month,
        all to 1e-9 relative with no absolute floor but on the residuals, every cell but those
        expense inflation moves (:func:`_continues_s`), which the inflation test holds.  The
        default run compares :data:`CORE_POINTS`, three rows restated in force and the one
        issued later, and the full grid the other nine, as FXWholeLife's module compares its
        rows; the fingerprint holds every committed row by default (C2; JPLIB-SEC-PLAN.md §7,
        *Record — M19*, the Close's second part, the first finding of its review).
        """
        table = sec_model.Data.model_point_table()
        found = []
        for point_id in table.index:
            kind, month = table.at[point_id, "row_kind"], int(table.at[point_id, "source_mth"])
            if kind == "twin" or not _on_grid(grid, point_id):
                continue
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_model.Data.model_point_table().index[
                s_model.Data.model_point_table()["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), _point(sec_model, point_id), month)]
        assert not found, found[:20]

    def test_the_policy_loan_is_read_from_the_model_point_not_recompounded(self, sec_model,
                                                                           s_model, tmp_path):
        """The 契約者貸付 at the valuation instant is history, read and not recompounded from
        issue at today's rate (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.3, §9 item 10).

        ``WholeLife_JP_S`` compounds the loan from its draw at today's ``i_loan``, which
        carriers revise on existing loans [S7] [S11], so a model that dropped the columns and
        did the same would pass the splice, since S and the splice recompute alike.  So the
        loan point valued mid-year at 500, d0 41, two years after its draw at anniversary 39 of
        ¥3,147,760.62, 80% of a value of ¥3,934,700.78 (the cap once paid up), is read from S
        run at a rate of 4% until then and projected at the shipped 2.75%, the figures worked by
        hand:

        * its year-opening balance is the draw at 4% for two years, ``3,147,760.62 x 1.04^2 =
          3,404,617.89``, where today's rate gives ``x 1.0275^2 = 3,323,267.95``; it is the
          balance the valuation year's benefits are netted off, and the month-0 surrender pays
          the value less it;
        * at anniversary 42 it is that balance a year on at today's rate, ``x 1.0275``,
          ¥3,498,244.88;
        * the loan outgrows the value at anniversary 51, where ``3,404,617.89 x 1.0275^10 =
          4,465,670.57`` passes the value of ¥4,421,862.21, where S at 2.75% throughout runs to
          52 and S at 4% throughout outgrows it at 47; the paying cohort leaves there, at
          ``t = 112``, policy month 612.
        """
        old = _row(sec_model, "derived", 7, 474)
        assert old.pol_loan_draw(39) == pytest.approx(0.8 * old.cv_pp(39), rel=1e-15)
        assert old.pol_loan_draw(39) == pytest.approx(3147760.62, abs=0.01)
        s, folder = _restated_from(tmp_path, "loan", _s_table().loc[[7]],
                                   {"i_loan": HISTORY_RATE}, [(7, 500)])
        model = mx.read_model(folder, name=_name("loan"))
        try:
            assert _point(s, 7).loan_fail_year() == 47
            assert _point(s_model, 7).loan_fail_year() == 52
            p = _row(model, "derived", 7, 500)
            assert p.loan_pp_prev_anniv_init() == p.loan_pp_init()
            assert p.loan_pp(41) == pytest.approx(3147760.62 * 1.04 ** 2, abs=0.05)
            assert p.loan_pp(41) == pytest.approx(3404617.89, abs=0.01)
            assert _point(s_model, 7).loan_pp(41) == pytest.approx(3323267.95, abs=0.01)
            assert p.loan_pp(42) == pytest.approx(p.loan_pp(41) * 1.0275, rel=1e-15)
            assert p.loan_pp(42) == pytest.approx(3498244.88, abs=0.01)
            surrender = p.cv_at_m(501) - p.loan_pp(41)
            assert p.claims(0, _code(p, "LAPSE")) == pytest.approx(
                surrender * p.pols_pay_bef_decr(0) * (1.0 - p.mort_rate_mth(0))
                * p.lapse_rate_mth(0), rel=1e-12)
            assert p.loan_fail_year() == 51
            assert p.loan_pp(51) == pytest.approx(4465670.57, abs=0.01)
            assert p.loan_pp(50) < p.cv_pp(50)
            assert p.cv_pp(51) == pytest.approx(4421862.21, abs=0.01)
            assert p.pols_loan_exit(112) > 0.0 and p.pols_if_pay(113) == 0.0
        finally:
            _release_all(model)
            model.close()
            _release_all(s)
            s.close()

    def test_the_apl_balances_are_read_from_the_model_point_not_recompounded(self, s_model,
                                                                             tmp_path):
        """Each APL cohort's balance at the valuation instant is history, read and not
        recompounded (K14; §6.3).

        The suppressed APL point valued mid-year at 167, d0 13, is read from S run at a loan
        rate of 4% until then and projected at the shipped 2.75%.  Each cohort in force opens
        with S-at-4%'s balances: the year-opening one, which the valuation year's benefits are
        netted off, and the one entering month 0, that plus the ¥174,960 advanced at
        anniversary 13; at anniversary 14 the balance is the second with a year's interest at
        today's rate, ``x 1.0275``, not 1.04; and each cohort's exhaustion is searched for from
        14 on those balances at today's rate.  So the balances depart from both S at 2.75%
        throughout, which compounds less before the valuation, and S at 4% throughout, which
        compounds more after it: on cohort 5, at anniversary 14, by hand from its balances.
        """
        s, folder = _restated_from(tmp_path, "apl", _s_table().loc[[5]],
                                   {"i_loan": HISTORY_RATE}, [(5, 167)])
        model = mx.read_model(folder, name=_name("apl"))
        try:
            hist, p = _point(s, 5), _row(model, "derived", 5, 167)
            shipped = _point(s_model, 5)
            live = [k for k in range(p.apl_cohorts_held()) if p.pols_apl_init(k) > 0.0]
            assert live == list(range(5, 14))
            for k in live:
                assert p.loan_apl_pp_prev_anniv_init(k) == pytest.approx(
                    hist.loan_apl_pp(13, k), rel=1e-12), k
                assert p.loan_apl_pp_init(k) == pytest.approx(
                    hist.loan_apl_pp(13, k) + 174960.0, rel=1e-12), k
                assert p.loan_apl_pp(14, k) == pytest.approx(
                    p.loan_apl_pp_init(k) * 1.0275, rel=1e-15), k
            k = 5
            assert p.loan_apl_pp(14, k) > shipped.loan_apl_pp(14, k)
            assert p.loan_apl_pp(14, k) < hist.loan_apl_pp(14, k)
            assert p.loan_apl_pp(13, k) == pytest.approx(hist.loan_apl_pp(13, k), rel=1e-12)
            assert p.check_pols_roll_fwd() and p.check_loan_roll_fwd()
        finally:
            _release_all(model)
            model.close()
            _release_all(s)
            s.close()

    def test_a_test_made_before_the_valuation_month_is_not_made_again(self, tmp_path):
        """A continuation test the valuation year opened with is history; one at the valuation
        date is month 0's, at today's rate (D6, precised at uslib's M7; JPLIB-SEC-PLAN.md §6.3).

        Variant 11, the 終身払 APL point issued female at 15, defaults into a cohort at
        anniversary 2; its continuation test at anniversary 3 passes at the shipped 2.75%, by
        ¥714.38, and would fail at the 約款's ceiling of 8%, by ¥1,360.78.  Restated from S at
        2.75% and projected at 8% from the valuation date:

        * valued mid-year at 42, the test at 3 is history, which the cohort's being in force
          records: carried with cohorts 0 to 3, the first two exhausted, the cohort is in force
          through months 0 to 5, its next test at anniversary 4, ``t = 6``, at 8%, which it
          fails, and leaves no earlier.  Searched from anniversary 3
          again, as a model with one balance would, the cohort would be counted in month 0 and
          gone in month 1 with no exit, failing the roll-forward, which closes in each of the
          first 13 months;
        * valued on anniversary 3 itself, 36, the test is month 0's, made at today's 8%, and
          fails: the cohort exhausts at ``t = 0``, every life of it leaving then, and is paid
          the value less its balance where that is above 0.
        """
        table = _s_table_with_variants().loc[[11]]
        s, folder = _restated_from(tmp_path, "flip", table, {}, [(11, 42), (11, 36)])
        model = mx.read_model(folder, name=_name("flip"))
        try:
            model.Projection.i_loan = 0.08
            sp = _point(s, 11)
            margin = sp.apl_test_val(4) - sp.loan_apl_pp(3, 2) - sp.apl_advance_due(3) * 1.0275
            assert margin == pytest.approx(714.38, abs=0.01)
            assert sp.apl_test_val(4) - sp.loan_apl_pp(3, 2) - 39527 * 1.08 == pytest.approx(
                -1360.78, abs=0.01)
            mid = _row(model, "derived", 11, 42)
            n = mid.pols_apl_init(2)
            assert n > 0.0
            assert mid.apl_fail_year(2) == 4 and mid.pols_apl_exit_at(6, 2) > 0.0
            assert all(mid.pols_if_apl(t, 2) > 0.0 for t in range(6))
            assert all(mid.pols_apl_exit_at(t, 2) == 0.0 for t in range(6))
            assert all(abs(mid.check_pols_roll_fwd_resid(t)) <= 1e-12 for t in range(13))
            on = _row(model, "derived", 11, 36)
            assert on.apl_fail_year(2) == 3
            assert on.pols_apl_exit_at(0, 2) == on.pols_apl_init(2) > 0.0
            assert on.pols_if_apl(0, 2) == 0.0 and on.pols_apl_in(1, 2) == 0.0
            assert all(abs(on.check_pols_roll_fwd_resid(t)) <= 1e-12 for t in range(13))
        finally:
            _release_all(model)
            model.close()
            _release_all(s)
            s.close()

    def test_the_apl_cohorts_are_read_from_the_companion(self, sec_model, tmp_path):
        """Each APL cohort's count is the companion's, read and not recomputed (K14; §6.3).

        The cohorts a point in force carries are what its defaults made before the valuation
        date, at the default rates of their day, which ``default_rate``, an assumption from the
        valuation date on, need not give.  The suppressed APL point valued at 167 carries
        cohort 5 at 0.006868, the companion's count, in force at ``t = 0``; written at twice
        its count, that cohort's deaths and surrenders
        double in every month it is in force, and its exhaustion with them, while every other
        cohort and the paying count are as they were.  And with ``default_rate`` set to 0 at the
        valuation date, the cohorts carried are carried still, and no cohort enters from then
        on.
        """
        row = _label(_committed(), "derived", 5, 167)
        doubled = _cohort_cell(row, 5, "pols_apl_init", lambda r: 2.0 * r["pols_apl_init"])
        model = _read_edited(tmp_path / "double", lambda t: t, doubled)
        try:
            p, q = _point(sec_model, row), _point(model, row)
            held = _committed_cohorts()
            written = held.loc[(held["point_id"] == row) & (held["s"] == 5), "pols_apl_init"]
            assert p.pols_apl_init(5) == written.iloc[0] > 0.0
            assert p.pols_if_apl(0, 5) == p.pols_apl_init(5)
            assert q.pols_apl_init(5) == pytest.approx(2.0 * p.pols_apl_init(5), rel=1e-15)
            for t in (0, 1, 100):
                assert q.pols_if_apl(t, 5) == pytest.approx(2.0 * p.pols_if_apl(t, 5), rel=1e-12)
                assert q.pols_if_apl(t, 6) == p.pols_if_apl(t, 6)
                assert q.pols_if_pay(t) == p.pols_if_pay(t)
            assert q.pols_death(0) - p.pols_death(0) == pytest.approx(
                p.pols_apl_init(5) * p.mort_rate_mth(0), rel=1e-9)
        finally:
            _release_all(model)
            model.close()
        model = _read_edited(tmp_path / "stop", _set("default_rate", [row], 0.0))
        try:
            q = _point(model, row)
            assert q.apl_active() and q.apl_cohorts_held() == 14
            assert q.pols_default(1) == 0.0 and q.pols_apl_in(13, 14) == 0.0
            assert q.pols_if_apl(0, 5) == _point(sec_model, row).pols_if_apl(0, 5)
            assert q.check_pols_roll_fwd()
        finally:
            _release_all(model)
            model.close()

    def test_the_paid_up_sum_assured_is_read_from_the_model_point(self, sec_model, tmp_path):
        """The 払済保険金額 converted to before the valuation month is the point's (K14; §6.3).

        The conversion point valued at 115 converted at anniversary 9, policy month 108, to
        ¥4,700,513.07, the value bought on its basis, which ``proj_len()`` holds the column to,
        to a cent.  Written 0.9 of a cent off, the sum assured in force from ``t = 0`` is the
        column, not the formula, and so is every death benefit and value read off it.  Valued
        on the conversion anniversary, 108, the conversion is month 0's event, at today's
        basis, and the column is blank.
        """
        row = _label(_committed(), "derived", 4, 115)
        p = _point(sec_model, row)
        assert p.pua_held() and p.pua_sum_assured_init() == pytest.approx(4700513.07, abs=0.01)
        written = p.pua_sum_assured_init() - 0.009
        model = _read_edited(tmp_path, _set("pua_sum_assured_init", [row], written))
        try:
            q = _point(model, row)
            assert q.pua_sum_assured_init() == pytest.approx(written, abs=1e-6)
            assert q.pua_sum_assured() == q.pua_sum_assured_init() == q.sum_assured_at(0)
            assert q.claims(0, _code(q, "DEATH")) == pytest.approx(
                q.pua_sum_assured_init() * q.pols_death(0), rel=1e-12)
            assert q.prosp_val_pp(10) == pytest.approx(
                q.pua_sum_assured_init() * q.epv_death(55), rel=1e-12)
            assert q.pua_sum_assured() != p.pua_sum_assured()
        finally:
            _release_all(model)
            model.close()
        at = _row(sec_model, "derived", 4, 108)
        assert not at.pua_held() and at.pua_sum_assured_init() == 0.0
        assert at.is_paid_up(0) and at.pua_sum_assured() == pytest.approx(
            at.cv_base_pp(9) / at.epv_death(54), rel=1e-15)

    def test_the_basis_is_the_point_s_own(self, s_model, tmp_path):
        """The cash-value basis fixed at issue is each point's, not one Reference's
        (JPLIB-SEC-PLAN.md H3, K17, §9 item 11).

        ``WholeLife_JP_S`` holds ``i_cv``, ``acq_dedn_rate`` and ``i_std`` as References, one
        vintage's for every point.  Here each is a column, every generated row carrying S's.
        The anchor cell written with a cash-value rate of 2%, a reserve rate of 1% and an
        acquisition deduction of 1.2% of the sum assured, beside the anchor cell at the
        shipped basis in the same table, projects what S projects with its three References
        set to match, in every cell, while the anchor cell beside it projects what S projects
        as shipped, in its reports: one block holds two vintages, each column read.  The
        reserve identity, which holds only where the two rates are one, is then 0 by definition
        on the first, and holds on the second.
        """
        table = _committed()
        other = table.loc[[1]].assign(policy_id="WL-JP-0001-B", i_cv=0.02, i_std=0.01,
                                      acq_dedn_rate=0.012)
        other.index = pd.Index([table.index.max() + 1], name="point_id")
        model = mx.read_model(_sec_inputs(tmp_path / "sec", pd.concat([table, other])),
                              name=_name("basis"))
        s = mx.read_model(model_path(TWIN), name=_name("basis_s"))
        try:
            s.Projection.i_cv, s.Projection.i_std, s.Projection.acq_dedn_rate = 0.02, 0.01, 0.012
            sp = _point(s, 1)
            _sweep_s(sp)
            mine = _point(model, other.index[0])
            assert (mine.i_cv(), mine.i_std(), mine.acq_dedn_rate()) == (0.02, 0.01, 0.012)
            assert _point(model, 1).acq_dedn_rate() == 0.009
            assert _compare(sp, mine, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt) == []
            assert mine.check_reserve_identity_resid(10) == 0.0
            shipped = _point(s_model, 1)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(shipped.cells[report](), _point(model, 1).cells[report](),
                                        atol=0.0) == [], report
            assert _point(model, 1).cv_pp(10) != mine.cv_pp(10)
        finally:
            _release_all(s)
            s.close()
            _release_all(model)
            model.close()

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance is in valuation-date yen, for every point alike (D7).

        At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point, whatever
        its duration, stepping on the valuation date's anniversaries.  So the anchor cell
        valued at 175 pays S's month-``175 + t`` maintenance deflated by the inflation S had
        applied by then, ``1.01^(t // 12 - (175 + t) // 12)``, and the point issued 13 months
        on pays S's maintenance a year of inflation earlier than S's issue month would.
        Acquisition is not inflated on either.  This is the only test that sees inflation run
        on the policy clock: the splice sets the rate to 0, and on a point issued at ``t = 0``
        the clocks agree.
        """
        assert sec_model.Projection.inflation_rate == INFLATION
        p, s = _row(sec_model, "derived", 1, 175), _point(s_model, 1)
        fut = _row(sec_model, "future", 6, -13)
        for t in (0, 11, 12, 30):
            assert p.inflation_factor(t) == fut.inflation_factor(t) == (1 + INFLATION) ** (t // 12)
        for t in range(p.proj_len()):
            assert p.expenses(t) == pytest.approx(
                s.expenses(175 + t) * (1 + INFLATION) ** (t // 12 - (175 + t) // 12),
                rel=1e-12), t
        s6 = _point(s_model, 6)
        acq = s6.expense_acq
        for t in range(13, fut.proj_len()):
            issued = acq if t == 13 else 0.0
            maint = (fut.expenses(t) - issued) / fut.pols_if(t) if fut.pols_if(t) else 0.0
            want = ((s6.expenses(t - 13) - issued) / s6.pols_if(t - 13)
                    if s6.pols_if(t - 13) else 0.0)
            assert maint == pytest.approx(
                want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """¥50,000 and 90% of the annual premium per policy issued, in the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``50,000 * policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every
    other month, to 1e-9, and the commission beyond its renewal part is ``0.9 *
    premium_pp() * policy_count()`` there and 0 elsewhere: the twins of S's new business
    bear both at ``t = 0``, the point issued 13 months on at ``t = 13``, and the points
    already in force never, though on the valuation clock their row 0 is ``t = 0``.
    ``WholeLife_JP_S`` charges both at ``t = 0`` on the count in force there, which on a
    point issued at the valuation date is the issued count, so the twins agree with S at
    any count.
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
        renew = [p.comm_renewal_rate * p.premiums(t)
                 if p.is_active(t) and 2 <= p.policy_year(t) <= p.prem_end() else 0.0
                 for t in ts]
        init = [p.commissions(t) - renew[t] for t in ts]
        assert init == pytest.approx([p.comm_init_rate * p.premium_pp() * p.policy_count()
                                      if t == issue else 0.0 for t in ts],
                                     abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id


def test_the_contract_runs_on_the_policy_clock(sec_model):
    """The premiums, renewal commission, the cliff and the dividend fall where the policy
    clock puts them, wherever the frame opens (R1a).

    ``WholeLife_JP_S`` tests ``t % 12 == 0`` for a premium and a default, ``t ==
    prem_period_months()`` for the cliff's surge, ``(t + 1) % 12 == 0`` for a dividend and
    ``policy_year(t)`` for renewal commission, each of which is the policy's month only on
    a point issued at ``t = 0``.  The suppressed APL point valued at 30 pays its annual
    premiums at ``t = 6``, 18 and 30, policy months 36, 48 and 60, with renewal commission
    on each, 3%; the ordinary APL point issued 13 months on at ``t = 13``, its first
    premium and the initial commission, and at 25, its first renewal premium, with renewal
    commission; the anchor cell valued at 175 meets its cliff at ``t = 5``, policy month
    180, and pays no premium, its last having fallen at policy month 168; and the dividend
    point valued at 59 declares at ``t = 0``, 60, ... 480, the last months of its fifth,
    tenth, ... forty-fifth policy years, and in no other month.
    """
    apl = _row(sec_model, "derived", 5, 30)
    assert [t for t in range(40) if apl.premiums(t) > 0.0] == [6, 18, 30]
    for t in (6, 18, 30):
        assert apl.commissions(t) == pytest.approx(0.03 * apl.premiums(t), rel=1e-15)
    fut = _row(sec_model, "future", 6, -13)
    assert [t for t in range(40) if fut.premiums(t) > 0.0] == [13, 25, 37]
    assert fut.commissions(13) == pytest.approx(0.9 * 174960.0, rel=1e-15)
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-15)
    cliff = _row(sec_model, "derived", 1, 175)
    assert [t for t in range(cliff.proj_len()) if cliff.lapse_spike_rate(t) > 0.0] == [5]
    assert all(cliff.premiums(t) == 0.0 for t in range(cliff.proj_len()))
    div = _row(sec_model, "derived", 9, 59)
    assert [t for t in range(div.proj_len()) if div.dividends(t) > 0.0] == list(
        range(0, 481, 60))


# ---------------------------------------------------------------------------
# The cap on mortality, a NaN that reaches a cap, and the clawback switched off
#
# mort_rate caps the annual rate at 1 with its bound second, as WholeLife_JP_S does since
# M0, and holds it at 1 at the table's terminal age whatever the factor.  At the shipped
# tables and factors the product stays below 1 short of the terminal age on every point,
# and Data refuses a table rate past 1, so the cap binds through the factor alone: variant
# 15, S point 1 with a mortality factor of 1.2, takes the annual rate past 1 at attained
# age 108, policy month 936, where it stays to the terminal age.  Variant 15 alone, in a
# copy of S's table.
CAPPED_POINT = 15
CAPPED_MTH = 936        # the first month at attained age 108, where 1.2 q passes 1


def test_an_annual_mortality_past_1_is_capped_in_both_models(tmp_path):
    """Where the annual mortality product passes 1, both models' rate is 1.

    On :data:`CAPPED_POINT`, ``WholeLife_JP_S``'s product of the factor and the table rate
    passes 1 in month :data:`CAPPED_MTH`, at attained age 108, and stays past it to the
    end of the frame.  Both models cap it: ``mort_rate`` and the monthly rate, ``1 - (1 -
    q)^(1/12)``, are 1.0 in every one of those months, the float, not the int 1, which
    compares equal to it, and S's are floats below 1 in every month before.  So every
    policy in force at the start of the first capped month dies in it, none is in force
    after it, and every report holds finite floats alone.

    Four rows of the point, built from S by the generator: issued at the valuation date and
    12 months after it, and restated in force in the month before the cap, opened with S's
    count there, each compared with S in every cell, the capped months included, as T1, T3
    and the splice compare them, to 1e-9 relative with no absolute floor, but for the
    residuals, which keep the floor of 1e-9; and restated five months into the capped year,
    opened with one policy, since S's count there is 0.  On each, the rate is 1.0 from its
    first capped month, every policy in force there dies in it, and the count is 0.0 after
    it.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants().loc[[CAPPED_POINT]]),
                      name=_name("capped_s"))
    sec = None
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        sp = _point(s, CAPPED_POINT)
        end = sp.proj_len()
        product = [sp.mort_rate_base(t) * sp.mort_be_factor() for t in range(end)]
        cap = next(t for t in range(end) if product[t] > 1)
        assert (cap, sp.age(cap)) == (CAPPED_MTH, 108)
        after = range(cap, end)
        assert all(product[t] > 1 for t in after)
        for rate in (sp.mort_rate, sp.mort_rate_mth):
            assert all(type(rate(t)) is float and rate(t) < 1.0 for t in range(cap))
            assert [(type(rate(t)), rate(t)) for t in after] == [(float, 1.0)] * len(after)
        _sweep_s(sp)
        assert sp.pols_if(cap) > 0.0 and sp.pols_death(cap) == sp.pols_if(cap)
        assert [sp.pols_if(t) for t in range(cap + 1, end)] == [0.0] * (len(after) - 1)
        spec = dataclasses.replace(
            SPEC, derived=((CAPPED_POINT, cap - 1), (CAPPED_POINT, cap + 5)),
            future=((CAPPED_POINT, 12),))
        rows, companions = build_sec_table(spec, s)
        at = rows["source_mth"] == cap + 5
        assert (rows.loc[at, "policy_count"] == 0.0).all()
        rows.loc[at, "policy_count"] = 1.0
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[COHORT]),
                            name=_name("capped"))
        for ref, value in SPLICED_REFS.items():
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
                assert _compare(sp, p, case[2], exempt) == [], case
            capped, later = range(first, p.proj_len()), range(first + 1, p.proj_len())
            for rate in (p.mort_rate, p.mort_rate_mth):
                assert [(type(rate(t)), rate(t)) for t in capped] == (
                    [(float, 1.0)] * len(capped)), case
            assert p.pols_if(first) > 0.0 and p.pols_death(first) == p.pols_if(first), case
            assert [p.pols_if(t) for t in later] == [0.0] * len(later), case
            for report in ("result_cf", "result_pols"):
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
    """NaN, what a blank rate carries: the formula a test puts in place of a cell's."""
    return float("nan")


def _nan_value():
    """NaN, as :func:`_nan_in_month`, for a cell without parameters."""
    return float("nan")


# A NaN sent to each cap written with its bound second, as (the cap, the cells whose
# formula is replaced by one returning NaN, the S point whose twin reads it, and the calls
# that must give the float NaN).  Every input that feeds a cap is a column or a table row
# Data refuses blank, so no input sends one, and the formula that feeds it is replaced on
# a model read for the test, which modelx allows: the table rate, the mortality cap's; the
# lapse table's, the lapse cap's; the spike, the cliff's, at the anchor cell's 払込満了,
# policy month 180.  The mortality rate at the terminal age is held at 1 whatever feeds
# it, so the last month read is the one before.  A bound written first would turn each NaN
# into the bound, a blank input read as certain death or certain surrender, and every flow
# finite.
NAN_CAPS = [
    ("the mortality cap, min(q, 1.0)", "mort_rate_base", _nan_in_month, 1,
     [("mort_rate", (0,)), ("mort_rate", (947,)), ("mort_rate_mth", (0,)), ("pols_if", (1,))]),
    ("the lapse cap, min(w, 1.0)", "lapse_rate_base", _nan_in_month, 1,
     [("lapse_rate", (0,)), ("lapse_rate_mth", (0,)), ("pols_if", (1,))]),
    ("the cliff's cap, min(s, 1.0)", "lapse_spike", _nan_value, 1,
     [("lapse_spike_rate", (180,)), ("pols_if", (181,))]),
]


@pytest.mark.parametrize("cap, cell, formula, s_point, calls", NAN_CAPS,
                         ids=[c[0] for c in NAN_CAPS])
def test_a_nan_that_reaches_a_cap_stays_nan(cap, cell, formula, s_point, calls):
    """A NaN that reaches a cap written with its bound second stays NaN, and is not read as
    the bound.

    ``min`` keeps its first argument unless a later one compares smaller, in modelx and
    compiled alike, and no comparison with NaN holds, so with its bound first each cap
    would turn a NaN into 1.0.  Each is written with its bound second, as
    ``WholeLife_JP_S`` writes it since M0 (:data:`NAN_CAPS`).  The cells that feeds it is
    given a formula returning NaN on a model read for the test, and every call must give
    the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        model.Projection.cells[cell].formula = formula
        p = _row(model, "twin", s_point, 0)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{cap} loses a NaN {cell}: {lost}"
    finally:
        _release_all(model)
        model.close()


def _nan_at_entry(t):
    """A residual NaN in the first month on the books and 0 in every other: one of the
    formulas a test puts in place of a residual's, each read in the Space's namespace."""
    return float("nan") if t == t_entry() else 0.0                    # noqa: F821


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_issue(d):
    """A residual NaN at anniversary 0, the first a value check reads, and 0 elsewhere."""
    return float("nan") if d == 0 else 0.0


def _nan_in_the_last_year(d):
    """A residual NaN at ``proj_years() - 1``, the value roll's last year, 0 elsewhere."""
    return float("nan") if d == proj_years() - 1 else 0.0            # noqa: F821


def _nan_at_the_last_anniversary(d):
    """A residual NaN at ``proj_years()``, the reserve identity's last, 0 elsewhere."""
    return float("nan") if d == proj_years() else 0.0                # noqa: F821


def _nan_at_the_first_roll(d):
    """A residual NaN at ``anniv_first()``, the loan roll's first year, 0 elsewhere."""
    return float("nan") if d == anniv_first() else 0.0               # noqa: F821


def _nan_at_the_last_roll(d):
    """A residual NaN at ``proj_years() - 2``, the loan roll's last year, 0 elsewhere."""
    return float("nan") if d == proj_years() - 2 else 0.0            # noqa: F821


# Each check of the six, its residual, and the formulas that make the residual NaN at the
# first and at the last index of the check's own range, which NAN_INDEX gives on a point:
# the three monthly checks from t_entry() to proj_len() - 1; the value roll from
# anniversary 0 to proj_years() - 1 and the reserve identity to proj_years(); the loan roll
# from anniv_first() to proj_years() - 2, since it reads loan_pp(d + 1).
NAN_CHECKS = [
    ("check_pols_roll_fwd", "check_pols_roll_fwd_resid", _nan_at_entry,
     _nan_in_the_last_month),
    ("check_decrement_sum", "check_decrement_sum_resid", _nan_at_entry,
     _nan_in_the_last_month),
    ("check_net_cf", "check_net_cf_resid", _nan_at_entry, _nan_in_the_last_month),
    ("check_pol_val_roll_fwd", "check_pol_val_roll_fwd_resid", _nan_at_issue,
     _nan_in_the_last_year),
    ("check_reserve_identity", "check_reserve_identity_resid", _nan_at_issue,
     _nan_at_the_last_anniversary),
    ("check_loan_roll_fwd", "check_loan_roll_fwd_resid", _nan_at_the_first_roll,
     _nan_at_the_last_roll),
]
NAN_INDEX = {
    _nan_at_entry: lambda p: p.t_entry(),
    _nan_in_the_last_month: lambda p: p.proj_len() - 1,
    _nan_at_issue: lambda p: 0,
    _nan_in_the_last_year: lambda p: p.proj_years() - 1,
    _nan_at_the_last_anniversary: lambda p: p.proj_years(),
    _nan_at_the_first_roll: lambda p: p.anniv_first(),
    _nan_at_the_last_roll: lambda p: p.proj_years() - 2,
}


@pytest.mark.parametrize("check, resid, first, last", NAN_CHECKS,
                         ids=[c[0] for c in NAN_CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, first, last):
    """Each check returns False where its residual is NaN at one index of its range (USLIB
    §7.1, *Precised at M3*, item 11).

    A check is ``abs(resid) <= tolerance`` over its range, which no NaN passes, as
    ``WholeLife_JP_S``'s are; but no input the model accepts gives a NaN residual, so the
    residual's formula is replaced, on a model read for the test, by one that is NaN at one
    index and 0 at every other: the first of the check's own range and then its last
    (:data:`NAN_CHECKS`), on the twin of S's oldest point, whose frame is the shortest of a
    whole cover.  Then the check is the bool False each time, where with its own formula
    it is True.  A check that asked whether any residual was past its tolerance would pass
    NaN, and a loop that stopped an index short, or started one late, would pass the index
    it skips.  And a NaN reaches each residual: every floor a residual reads, and its own
    floor and cap, are written with the value first.
    """
    assert _row(sec_model, "twin", 10, 0).cells[check]() is True
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in (first, last):
            model.Projection.cells[resid].formula = formula
            key = _row_key(model, "twin", 10, 0)
            p = projection(model, key)
            assert math.isnan(p.cells[resid](NAN_INDEX[formula](p))), formula.__name__
            assert p.cells[check]() is False, formula.__name__
            _release(model, key)
    finally:
        _release_all(model)
        model.close()


def _no_cover(t):
    """A sum assured in force of 0 in every month: the formula a test puts in place of
    ``sum_assured_at``'s, read in the Space's namespace, which only the death benefits read."""
    return 0.0


def test_a_death_benefit_is_floored_where_a_balance_passes_the_sum_assured():
    """The death benefit is ``(SA - L) D(t)`` floored at 0, the paying cohort's and each
    APL cohort's, as ``WholeLife_JP_S`` writes them.

    No input the model accepts takes a balance past the sum assured in force (``claims``):
    at a basis rate of 0 or more, which ``Data`` holds, the value never passes it, and every
    balance is held within the value.  So the floors are held here by a formula put in place
    of ``sum_assured_at``'s, the sum assured in force, which only the death benefits read,
    0 in every month, on a model read for the test.  On the loan point valued in its draw's
    year, a 契約者貸付 of ¥3,147,760.62 carried, the year from the anniversary after the
    draw, ``t = 6``, the first whose benefits are netted off it; and on the suppressed APL
    point valued at 167, nine cohorts in force with their balances, its first year: each
    month holds deaths beside a positive balance, and pays no death benefit.  A floor
    removed would pay each balance's negative.
    """
    model = mx.read_model(model_path(SEC), name=_name("floors"))
    try:
        model.Projection.cells["sum_assured_at"].formula = _no_cover
        loan, apl = _row(model, "derived", 7, 474), _row(model, "derived", 5, 167)
        for t in range(6, 18):
            assert loan.loan_pp(loan.duration(t)) > 0.0, t
            assert loan.pols_pay_bef_decr(t) * loan.mort_rate_mth(t) > 0.0, t
            assert loan.claims(t, _code(loan, "DEATH")) == 0.0, t
        for t in range(12):
            assert any(apl.pols_if_apl(t, s) > 0.0 and apl.loan_apl_pp(apl.duration(t), s) > 0.0
                       for s in range(apl.apl_entry_count(t))), t
            assert apl.mort_rate_mth(t) > 0.0, t
            assert apl.claims(t, _code(apl, "DEATH")) == 0.0, t
    finally:
        _release_all(model)
        model.close()


# The clawback switched off: the rows each compared with S under apl_clawback False, as
# (S point, month): S's suppressed APL point restated mid-year before an exhaustion, and,
# with the full grid, the ordinary one on an exhaustion and the first mid-year early on.
CLAWBACK_ROWS = ((5, 167), (6, 168), (5, 30))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_clawback_switched_off_continues_s_in_force(tmp_path, grid):
    """``apl_clawback`` switched off is S's switch, in force as at issue (§6.3).

    The clawback tests the APL on the suppressed value, the basis the low-period premiums
    went unpaid on; off, on the payable one.  It ships on, so the splice runs with it on
    alone.  So S's two APL points are run with it off, and restated in force by the
    generator at :data:`CLAWBACK_ROWS`, opened with S's state under it, and each row, and
    each twin, is compared with S in every cell, at the splice's switches: S's
    exhaustions differ from the shipped ones, so the comparison sees the switch.  The
    default run compares the first row, and the full grid the other two and the twins.
    """
    shipped = mx.read_model(model_path(TWIN), name=_name("clawback_on"))
    s, sec = None, None
    try:
        s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                      model_points=_s_table().loc[[5, 6]]),
                          name=_name("clawback_s"))
        refs = {**SPLICED_REFS, "apl_clawback": False}
        for ref, value in refs.items():
            setattr(s.Projection, ref, value)
        moved = [(p, k) for p in (5, 6) for k in range(_point(s, p).prem_end())
                 if _point(s, p).apl_fail_year(k) != _point(shipped, p).apl_fail_year(k)]
        assert moved, "the clawback moves no exhaustion"
        rows, companions = build_sec_table(
            dataclasses.replace(SPEC, derived=CLAWBACK_ROWS, future=()), s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[COHORT]),
                            name=_name("clawback"))
        for ref, value in refs.items():
            setattr(sec.Projection, ref, value)
        rows = CLAWBACK_ROWS[:1] if grid == "core" else CLAWBACK_ROWS[1:]
        for p in sorted({p for p, _ in rows} | ({5, 6} if grid == "full" else set())):
            _sweep_s(_point(s, p))
        if grid == "full":
            for p in (5, 6):
                assert _compare(_point(s, p), _row(sec, "twin", p, 0), 0,
                                TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], p
        for p, month in rows:
            assert _compare(_point(s, p), _row(sec, "derived", p, month), month,
                            SPLICE_EXEMPT) == [], (p, month)
    finally:
        for model in (sec, s, shipped):
            if model is not None:
                _release_all(model)
                model.close()


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing but the two that
    carry the count, and ``claims`` at each kind and their total, in every month before
    issue and at ``t = proj_len()``, the first month after cover, which the count's
    look-ahead reads, against :data:`OUTSIDE_COVER`; the counts carried, ``pols_if``, the
    paying cohort, ``"BEF_NB"`` and ``"BEF_DECR"`` and the cohorts carried, 0.0 before issue
    and at ``t = proj_len()``, where they are the survivors of the terminal month; and a
    kind of claim the model does not know refused there as in cover.  Then whether any of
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
            return
        if got != want or type(got) is not type(want):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")

    end = p.proj_len()
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [(name, (t,), 0.0) for name in ("pols_if", "pols_if_pay",
                                                  "pols_apl_carried")]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        for name, args, want in calls:
            ask(name, args, want)
        try:
            got = p.cells["claims"](t, UNKNOWN_KIND)
        except Exception as err:            # the refusal, checked by its text
            if "invalid kind" not in str(err):
                faults.append(f"{where}: claims({t}, {UNKNOWN_KIND}) raised {_raised(err)}")
        else:
            faults.append(f"{where}: claims({t}, {UNKNOWN_KIND}) = {got!r}, not refused")
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


# The labels an extract carries in the test below: the committed points' in reverse, from
# 123 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(123, 100, -1))


def _extract():
    """The committed table and cohorts as an administration extract would hold them:
    without the generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    relabel = dict(zip(extract.index, EXTRACT_LABELS))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    cohorts = _committed_cohorts()
    cohorts["point_id"] = cohorts["point_id"].map(relabel)
    return extract, cohorts


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed in the table and the companion together, every point
    projects what the committed table projects, in ``result_cf`` and ``result_pols``, to
    1e-12, and ``run_sec.py``, run beside that extract, prints the point without saying
    where it came from.  On every shipped row in force ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.  The
    default run compares :data:`KEYED_POINTS` and runs the runner and the moved row, and the
    full grid compares the other committed points.
    """
    extract, cohorts = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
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
            if not _on_grid(grid, label, KEYED_POINTS):
                continue
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid != "core":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "WL-JP-0005-M167"][0]
    out = _run_sec(runner, str(label))
    p = _row(sec_model, "derived", 5, 167)
    assert out.splitlines()[:2] == [
        f"model point {label}: WL-JP-0005-M167 - M30 shushin hoken (whole life), cover "
        f"5,000,000 JPY, 15-year premium term, tei kaiyaku henreikin form, k 0.70, premium "
        f"174,960 JPY a year, APL elected, default rate 0.01",
        f"at the valuation date: in force 167 months: policy year 14, attained age 43, "
        f"{p.pols_if(0):.6f} in force, {p.pols_if_init():.6f} paying"]
    last = extract.index[extract["policy_id"] == "WL-JP-0001-M948"][0]
    moved = _set("duration_mth", [last], 949)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, cohorts),
                          name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 949 is at or past the end of cover, "
                 f"policy month 949")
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
            COHORT: (_committed_cohorts(), MALFORMED_COHORT)}


def _page_folder(tmp_path, tables, drop):
    """A copy of the product directory whose own tables are the committed ones of
    ``tables`` without the columns ``drop`` names, ``{file: [column]}``, ``run_sec.py``
    beside the model; its SEC folder."""
    reduced = {file: table.drop(columns=drop.get(file, []))
               for file, (table, _) in tables.items()}
    folder = _sec_inputs(tmp_path, reduced[TABLE], reduced[COHORT])
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own tables that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those the
    module's malformed cases hold it refused without, by name, :data:`MALFORMED`'s for the
    model point table and :data:`MALFORMED_COHORT`'s for the APL cohorts, each case's edit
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


def test_each_refusal_of_the_frame_names_the_point_by_its_label(tmp_path):
    """Every kind of refusal ``proj_len()`` makes names its point by its label,
    ``point_id()``, on an extract whose labels are neither positions plus one nor in the
    rows' order (:data:`EXTRACT_LABELS`).

    The compiled refusal test compares the compiled model with modelx running the same
    formulas, so a refusal that named ``idx + 1`` would pass it in both engines, and on the
    committed table, labelled 1 to 23, the two are one.  So, on the extract, each kind of
    refusal the frame makes, on a row of its own, in one read: an issue age below the
    contract's and one above it, a point past its cover, cohorts not whole, an APL cohort
    off its year's advance, a 契約者貸付 drawn past its share, a paying cohort in force past
    its loan's excess and a 払済保険金額 off the value bought (the cases of
    :data:`NOT_ISSUED`, :data:`SHORT_COHORT` and :data:`HISTORY`); in a second, under
    References set together, a terminal age past ``omega_age_max`` on the female points, a
    loan cap off its domain on the loan points, a dynamic surrender's Reference not finite
    on its points and a dividend's off its domain on the dividend points, a point reading
    none of them projecting; and in a third, a loan rate not finite on every point.  Each
    message is the whole of its case's, naming the row's own label, which ``idx + 1`` is
    not on any row of the extract.
    """
    committed, cohorts = _committed(), _committed_cohorts()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def label(*row):
        return relabel[_label(committed, *row)]

    young, old = _label(committed, "twin", 1, 0), _label(committed, "twin", 10, 0)
    ended = _label(committed, "derived", 1, 948)
    few, apl = _label(committed, "derived", 5, 30), _label(committed, "derived", 5, 167)
    draw = _label(committed, "derived", 7, 474)
    excess = _label(committed, "derived", 7, 624)
    paid_up = _label(committed, "derived", 4, 115)
    table = _then(
        _set("issue_age", [young], 14), _set("issue_age", [old], 81),
        _set("duration_mth", [ended], 949), _set("duration_mth", [excess], 630),
        lambda t: t.assign(loan_pp_init=t["loan_pp_init"].where(
            t.index != draw, t.at[draw, "loan_pp_init"] * 9 / 8 + 0.02)),
        lambda t: t.assign(pua_sum_assured_init=t["pua_sum_assured_init"].where(
            t.index != paid_up, t.at[paid_up, "pua_sum_assured_init"] + 0.02)))(committed)
    held = _then(_drop_cohort(few, 0),
                 _cohort_cell(apl, 5, "loan_apl_pp_init",
                              lambda r: r["loan_apl_pp_prev_anniv_init"]))(cohorts)
    table = table.rename(index=relabel)
    held = held.assign(point_id=held["point_id"].map(relabel))
    model = mx.read_model(_sec_inputs(tmp_path / "rows", table, held), name=_name("named"))
    try:
        bound = "is outside issue_age_min to issue_age_max, 15 to 80"
        for point, message in (
                (relabel[young], f"point_id {relabel[young]}: the issue age, 14, {bound}"),
                (relabel[old], f"point_id {relabel[old]}: the issue age, 81, {bound}"),
                (relabel[ended], f"point_id {relabel[ended]}: duration_mth 949 is at or "
                                 f"past the end of cover, policy month 949"),
                (relabel[few], _cohorts_held(relabel[few], 2, 2, 3)),
                (relabel[apl], _advance_refusal(relabel[apl], 5)(model)),
                (relabel[draw], _draw_refusal(relabel[draw])(model)),
                (relabel[excess], _excess_refusal(relabel[excess])(model)),
                (relabel[paid_up], _paid_up_refusal(relabel[paid_up])(model))):
            assert point != list(table.index).index(point) + 1
            _refused(_point(model, point).proj_len, message)
    finally:
        _release_all(model)
        model.close()
    extract, extract_cohorts = _extract()
    folder = _sec_inputs(tmp_path / "refs", extract, extract_cohorts)
    refs = {"omega_age_max": 112, "loan_cap_pay": 2.0, "lapse_beta": math.nan,
            "div_spread": 2.0}
    model = mx.read_model(folder, name=_name("named_refs"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        refused = {
            label("twin", 4, 0): "terminal", label("derived", 4, 108): "terminal",
            label("derived", 4, 115): "terminal",
            label("twin", 7, 0): "loan_cap_pay", label("derived", 7, 474): "loan_cap_pay",
            label("derived", 7, 624): "loan_cap_pay",
            label("twin", 8, 0): "lapse_beta", label("derived", 8, 178): "lapse_beta",
            label("twin", 9, 0): "div_spread", label("derived", 9, 59): "div_spread"}
        readers = {"loan_cap_pay": "loan_cap", "lapse_beta": "dyn",
                   "div_spread": "dividend"}
        for point, ref in refused.items():
            if ref == "terminal":
                message = (f"point_id {point}: mort_table.csv's terminal age for the "
                           f"point's sex, 113, is past omega_age_max, 112")
            else:
                message = f"point_id {point}: " + REFERENCE_MESSAGES[
                    ref, readers[ref]].format(float(refs[ref]))
            _refused(_point(model, point).proj_len, message)
        assert _point(model, label("twin", 1, 0)).proj_len() == 949
    finally:
        _release_all(model)
        model.close()
    model = mx.read_model(folder, name=_name("named_loan"))
    try:
        model.Projection.i_loan = math.nan
        for point in extract.index:
            _refused(_point(model, point).proj_len,
                     f"point_id {point}: i_loan must be a finite number, not nan")
    finally:
        _release_all(model)
        model.close()


# Each input Data reads whatever its rows' order, its rows reversed: the APL cohorts, the
# mortality table and the lapse table.  The model point table's rows, whose order is the
# vectors' and Projection's idx, are read in another order by the extract test, which
# labels them otherwise.
OUT_OF_ORDER = {name: (lambda t: t.iloc[::-1].reset_index(drop=True))
                for name in (COHORT, MORT, LAPSE)}


def test_each_input_read_out_of_order_gives_the_same_arrays(sec_model, tmp_path):
    """``Data`` builds every array by key, whatever the order of a file's rows.

    The APL cohorts, the mortality table and the lapse table, each with its rows reversed
    (:data:`OUT_OF_ORDER`), which ``Data`` accepts, as each table's rules ask nothing of
    the order: every ``Data`` cell but the readers of a file as it stands, and the
    cohorts' reader, which sorts by point and entry anniversary, must give what the
    committed files give, element for element, in dtype and value, NaN where they hold
    NaN.  A construction that took the rows in the file's order, a cumulative count, a
    point's cohorts as a run of rows or a sex's first row as its first age, would part
    here; on the committed files, each sorted, it would not.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed(), edits=OUT_OF_ORDER),
                          name=_name("order"))
    try:
        for name in (COHORT, MORT, LAPSE):
            read = pd.read_csv(model.Data.input_dir() / name)
            assert read.iloc[0].tolist() != pd.read_csv(
                sec_model.Data.input_dir() / name).iloc[0].tolist(), name
        apart = []
        for name, cells in sec_model.Data.cells.items():
            if cells.parameters or name in ("input_dir", "model_point_table", "mort_table",
                                            "lapse_table"):
                continue
            want, got = cells(), model.Data.cells[name]()
            if isinstance(want, pd.DataFrame):
                same = isinstance(got, pd.DataFrame) and want.equals(got)
            elif isinstance(want, np.ndarray):
                same = (isinstance(got, np.ndarray) and got.dtype == want.dtype
                        and np.array_equal(got, want, equal_nan=want.dtype.kind == "f"))
            else:
                same = type(got) is type(want) and got == want
            if not same:
                apart.append(name)
        assert not apart, apart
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
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age {p.age(0)}, "
            f"{p.pols_if(0):.6f} in force, {p.pols_if_init():.6f} paying")


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, tmp_path, grid):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 14, the suppressed APL point
    restated at S's month 167, with its cohorts carried; point 16, the loan point in its
    draw's year, with the 契約者貸付 at both instants; point 19, the conversion point after
    its conversion, with the 払済保険金額 carried; and point 23, to be issued 13 months on:
    each with the lines that say where its row came from and where it stands, which only
    the committed table's generator columns can say.  And the block: a line for each
    point, in table order, its first twelve rows, which must be the points' frames summed
    row by row, as this test sums them, and those frames summed into projection years,
    each year's count the one in force in its first month.  Nothing else runs the runner on
    the committed table.  The default run takes point 14 and the block of
    :data:`LIGHT_POINTS`, run beside a copy of the table holding them alone, and the full
    grid the anchor cell, points 16, 19 and 23 and the committed table's block, its 23
    points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    apl = _row(sec_model, "derived", 5, 167)
    loan = _row(sec_model, "derived", 7, 474)
    pua = _row(sec_model, "derived", 4, 115)
    live = "".join(f", s = {s} {apl.pols_apl_init(s):.6f}" for s in range(5, 14))
    cases = (
        ("core", "derived", 5, 167, [
            "model point 14: WL-JP-0005-M167 (S's WL-JP-0005 at its month 167) - M30 "
            "shushin hoken (whole life), cover 5,000,000 JPY, 15-year premium term, tei "
            "kaiyaku henreikin form, k 0.70, premium 174,960 JPY a year, APL elected, "
            "default rate 0.01",
            f"at the valuation date: {_standing(apl)}",
            "proj_len = 782 months from the valuation date (t = 0..781); cover ends at "
            "policy month 949",
            f"APL cohorts carried: 14 held, 9 in force{live}"]),
        ("full", "derived", 7, 474, [
            "model point 16: WL-JP-0007-M474 (S's WL-JP-0007 at its month 474) - M30 "
            "shushin hoken (whole life), cover 5,000,000 JPY, 15-year premium term, tei "
            "kaiyaku henreikin form, k 0.70, premium 174,960 JPY a year, policy loan 90% "
            "in policy year 40",
            f"at the valuation date: {_standing(loan)}",
            "proj_len = 475 months from the valuation date (t = 0..474); cover ends at "
            "policy month 949",
            f"policy loan at t = 0: {loan.loan_pp_init():,.0f} JPY a policy; 0 at "
            f"anniversary 39, the one on or before the valuation date"]),
        ("full", "derived", 4, 115, [
            "model point 19: WL-JP-0004-M115 (S's WL-JP-0004 at its month 115) - F45 "
            "shushin hoken (whole life), cover 10,000,000 JPY, 20-year premium term, "
            "ordinary form, premium 373,648 JPY a year, APL elected, default rate 0, "
            "paid-up from policy year 10",
            f"at the valuation date: {_standing(pua)}",
            "proj_len = 702 months from the valuation date (t = 0..701); cover ends at "
            "policy month 817",
            f"paid-up sum assured carried: {pua.pua_sum_assured_init():,.2f} JPY"]),
        ("full", "future", 6, -13, [
            "model point 23: WL-JP-0006-F13 (S's WL-JP-0006, issued 13 months on) - M30 "
            "shushin hoken (whole life), cover 5,000,000 JPY, 15-year premium term, "
            "ordinary form, premium 174,960 JPY a year, APL elected, default rate 0.01",
            "at the valuation date: to be issued at t = 13, 13 months after the "
            "valuation date"]))
    for on, kind, s_point, month, lines in cases:
        if on != grid:
            continue
        point_id = _label(sec_model.Data.model_point_table(), kind, s_point, month)
        assert lines[0].startswith(f"model point {point_id}: "), point_id
        assert _run_sec(runner, str(point_id)).splitlines()[:len(lines)] == lines, point_id
    labels = list(sec_model.Data.model_point_table().index)
    if grid == "full":
        _runs_the_anchor_cell(runner, sec_model)
    else:
        labels = list(LIGHT_POINTS)
        cohorts = _committed_cohorts()
        folder = _sec_inputs(tmp_path, _committed().loc[labels],
                             cohorts[cohorts["point_id"].isin(labels)])
        runner = folder.parent / "run_sec.py"
        shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [_point(sec_model, label) for label in labels]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(labels, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", [block.at[12 * (y - 1), "pols_if"] for y in annual.index])
    assert annual.head(12).round(2).to_string() in out


def _runs_the_anchor_cell(runner, sec_model):
    """``run_sec.py`` with no argument prints the anchor cell, its first lines and its
    first twelve rows of cash flows and counts."""
    out = _run_sec(runner)
    assert out.splitlines()[:3] == [
        "model point 1: WL-JP-0001 (S's WL-JP-0001) - M30 shushin hoken (whole life), cover "
        "5,000,000 JPY, 15-year premium term, tei kaiyaku henreikin form, k 0.70, premium "
        "174,960 JPY a year, APL elected, default rate 0",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 949 months from the valuation date (t = 0..948); cover ends at policy "
        "month 949"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out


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

    The runner is Term_JP_SEC's as it stands, ``--cython``, ``--build`` and ``_tool()``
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
    outside the parentheses of the column, ``mort_rate_at_age`` of ``mort_rate_at_age(y)``;
    a cell of two names, ``prem_term(), prem_period()``, maps both.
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


# What only WholeLife_JP_S's docstrings may say: a reference into its Spaces, which the
# SEC pages would link to the wrong model; and its clock, t counting policy months from
# issue, t = 0 the first policy month and the policy year 1 + t // 12.
STALE = re.compile(r"~\.WholeLife_JP_S\.|``t = 0`` is the first policy month"
                   r"|policy-month index|in policy month t\b|1 \+ t // 12")


def test_the_docstrings_describe_the_valuation_clock(sec_model):
    """The docstrings say what this model is, and none says what only WholeLife_JP_S is.

    Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so that a
    phrase split across a line break still matches.  The Projection docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table, the companion and the
    APL.  The symbol map in it maps every cell running in force adds, which are exactly the
    cells ``WholeLife_JP_S`` lacks, and names nothing the model lacks: every name in it is
    a cell or a Reference.  No row of a simple table in any docstring puts text between two
    of its columns (:func:`_table_overruns`), which would drop the table from the rendered
    page.  And no docstring says what :data:`STALE` matches.  S's cells are read off a model
    just read, which nothing evaluates.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, COHORT,
                   "自動振替貸付"):
        assert phrase in flat["Projection"], phrase
    for phrase in ("mechanics demonstration", "external", "once per model"):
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
    assert not stale, f"docstrings that describe WholeLife_JP_S: {stale}"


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
    ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added, the APL
    cohorts': an edit to a table reaches both models, and the two can never drift apart.
    S is read for it, and nothing of it evaluated but ``input_dir()``.
    """
    s = mx.read_model(model_path(TWIN), name=_name("s_tables"))
    try:
        assert sec_model.Data.input_dir() == s.Data.input_dir()
        files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
    finally:
        _release_all(s)
        s.close()
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE, "apl_cohort_file": COHORT}


# ---------------------------------------------------------------------------
# The C step's representation (JPLIB-SEC-PLAN.md §6.3, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns
# each table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing and a
# kind are int codes, and the claims total is a code of its own (R9, R12); the annuity-due
# is keyed by the age alone (R15); and every sum WholeLife_JP_S takes with Python's sum is
# written out as the loop sum runs.  These tests hold the representation in modelx, with no
# compiler, in seconds: the compiled section after the fingerprint holds the compiled model
# to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself as test_model_conventions_jp.py's SUM_COMPENSATES reads
# it.  The APL cohorts' sums add their terms as WholeLife_JP_S's sum() does, written out,
# so they are S's bits only where sum() compensates.  Python 3.11's sum() adds left to
# right, and there S's sums part from these on some of their months: the sums' bit test
# holds the rest and skips the bits there, with this reason.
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


def _neumaier(terms):
    """``terms`` summed as Python's ``sum`` adds floats from 3.12, written out in Python,
    so that it is that sum on any interpreter: from ``0``, each addition's error carried
    and added back at the end where it is a finite number other than zero."""
    total, c = 0, 0.0
    for x in terms:
        u = total + x
        if abs(total) >= abs(x):
            c += (total - u) + x
        else:
            c += (x - u) + total
        total = u
    if c != 0.0 and math.isfinite(c):
        total += c
    return float(total)


def _plain(terms):
    """``terms`` added left to right from ``0``, as Python 3.11's ``sum`` adds them."""
    total = 0
    for x in terms:
        total = total + x
    return total


@pytest.mark.parametrize("grid", GRIDS)
def test_the_all_total_is_s_total_bit_for_bit(sec_model, grid):
    """``claims(t, ALL)`` is ``WholeLife_JP_S``'s ``claims(t)``, its ``sum``, to the last
    bit, on every Python.

    S totals its two kinds with Python's ``sum``, which compensates from Python 3.12, and a
    compensated sum of two terms is their rounded sum, the error it carries being exactly
    the rounding the one addition made; on Python 3.11 ``sum`` adds them left to right.
    So the total here is ``0.0 + DEATH + LAPSE``, left to right, which is ``sum``'s float
    on any Python (USLIB-SEC-PLAN.md R12: at most two kinds non-zero together).  On every
    committed point, in every month of the frame and the month after it, the kinds
    non-zero together are counted, and none, one and two must each occur, so that the
    count is no vacuous one; and the total is compared by ``float.hex`` with ``0.0`` plus
    the row's own two kinds, left to right, and with :func:`_neumaier` of them, that sum
    written out in Python, which no interpreter's ``sum`` decides.  Then, on every twin of
    S's new business that holds no APL cohort, whose kinds take no sum, the total is
    compared with S's ``claims(t)`` itself, by ``float.hex``, on every Python.  On the APL
    twins each kind takes a cohort sum, which the sums' bit test holds to S's by its bits,
    where ``sum`` compensates.  T1 compares the totals to 1e-9; this compares their bits.
    The default run takes :data:`CORE_POINTS` and the anchor cell's twin, and the full grid
    the other committed points and twins.
    """
    found, counts = [], {0: 0, 1: 0, 2: 0}
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        if not _on_grid(grid, label):
            continue
        p = projection(sec_model, key)
        total = _code(p, "ALL")
        kinds = [_code(p, kind) for kind in KINDS if kind != "ALL"]
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, kind) for kind in kinds]
            counts[sum(v != 0.0 for v in values)] += 1
            got = p.claims(t, total)
            for want, how in ((0.0 + values[0] + values[1], "left to right"),
                              (_neumaier(values), "compensated")):
                if got.hex() != want.hex():
                    found.append(f"point {label}, t = {t}: {got!r}, the kinds {how} "
                                 f"{want!r}")
    assert counts[0] and counts[1] and counts[2], counts
    assert not found, found[:10]
    s = mx.read_model(model_path(TWIN), name=_name("all_s"))
    bits, compared = [], 0
    try:
        table = sec_model.Data.model_point_table()
        anchor = (_label(table, "twin", 1, 0),)
        for label in table.index[table["row_kind"] == "twin"]:
            if not _on_grid(grid, label, core=anchor):
                continue
            sp, p = _point(s, label), _point(sec_model, label)
            if p.apl_active():
                continue
            for t in range(p.proj_len()):
                want = sp.claims(t)
                compared += 1
                if p.claims(t, _code(p, "ALL")).hex() != float(want).hex():
                    bits.append(f"point {label}, t = {t}: "
                                f"{p.claims(t, _code(p, 'ALL'))!r}, S {want!r}")
    finally:
        _release_all(s)
        s.close()
    assert compared and not bits, bits[:10]


# The APL cohorts' sums, each a cell of a month, and the cohort cell it sums over the entry
# anniversaries in S's order (_cohort_terms): the cohorts carried into the month, those
# exposed to its decrements, and those that exhaust at its start.  Beside them the claims'
# three, the deaths, the surrenders and the settlements of the cohorts, inside claims(t,
# DEATH) and claims(t, LAPSE), which add the paying cohort's part and the loan excess's to
# them (_claims_terms).
COHORT_SUMS = {"pols_apl_carried": "pols_apl_in", "pols_apl": "pols_if_apl",
               "pols_apl_exit": "pols_apl_exit_at"}
CLAIMS_SUMS = ("deaths", "surrenders", "settlements")


def _cohort_terms(p, cell, t):
    """The terms ``p``'s cohort sum ``cell`` adds in month ``t``, in its order: each
    cohort's value, ``s`` ascending, over the anniversaries the cell runs over, none where
    the cell returns 0 before it sums."""
    if cell == "pols_apl_carried":
        if (not p.apl_active() or t < p.t_entry() or p.duration_mth(t) > p.end_mth()
                or p.duration_mth(t) <= 0):
            return []
        held = min((p.duration_mth(t) - 1) // 12, p.prem_end() - 1) + 1
    else:
        held = p.apl_entry_count(t)
    return [p.cells[COHORT_SUMS[cell]](t, s) for s in range(held)]


def _claims_terms(p, t):
    """``claims(t, DEATH)`` and ``claims(t, LAPSE)`` of ``p`` built from their parts, the
    cohorts' three sums as lists of terms: ``{kind: (parts added before, [terms], ...)}``
    in the order the cell adds them, so that a caller sums the lists as it chooses and adds
    them left to right."""
    if not p.is_active(t):
        return {"DEATH": (0.0, []), "LAPSE": (0.0, [], [], 0.0)}
    d, u = p.duration(t), p.duration_mth(t) + 1
    q = p.mort_rate_mth(t)
    pay = max(p.sum_assured_at(t) - p.loan_pp(d), 0.0) * (p.pols_pay_bef_decr(t) * q)
    held = range(p.apl_entry_count(t))
    deaths = [max(p.sum_assured_at(t) - p.loan_apl_pp(d, s), 0.0) * p.pols_if_apl(t, s) * q
              for s in held if p.pols_if_apl(t, s) != 0.0]
    surv = 1.0 - q
    exit_rate = 1.0 - (1.0 - p.lapse_rate_mth(t)) * (1.0 - p.lapse_spike_rate(t))
    paid = (max(p.cv_at_m(u) - p.loan_pp(d), 0.0)
            * (p.pols_pay_bef_decr(t) * surv * exit_rate))
    lapses = [max(p.apl_test_val_m(u) - p.loan_apl_pp(d, s), 0.0) * p.pols_if_apl(t, s)
              * surv * exit_rate for s in held if p.pols_if_apl(t, s) != 0.0]
    settled = [max(p.apl_test_val(d) - p.loan_apl_pp(d, s), 0.0) * p.pols_apl_exit_at(t, s)
               for s in held if p.pols_apl_exit_at(t, s) != 0.0]
    excess = max(p.cv_pp(d) - p.loan_pp(d), 0.0) * p.pols_loan_exit(t)
    return {"DEATH": (pay, deaths), "LAPSE": (paid, lapses, settled, excess)}


def _claims_of(parts, add, plain=None):
    """``claims(t, kind)`` of :func:`_claims_terms`'s parts, each list summed by ``add``
    but the one of :data:`CLAIMS_SUMS` named ``plain``, added left to right."""
    def total(name, terms):
        return float(_plain(terms)) if name == plain else add(terms)
    pay, deaths = parts["DEATH"]
    paid, lapses, settled, excess = parts["LAPSE"]
    return {"DEATH": pay + total("deaths", deaths),
            "LAPSE": (paid + total("surrenders", lapses) + total("settlements", settled)
                      + excess)}


# The rows the sums' bit test reads: the committed points that hold APL cohorts, the twins
# of S's two APL points, 5 and 6, the rows restated in force at 30, 167 and 168, and the row
# issued 13 months on, by what each is.  The default run takes those of CORE_ROWS, at 30 and
# issued 13 months on, and the full grid the rest; and S's own sums on the twin of S point 5
# by default, of 6 with the full grid.
APL_ROWS = (("twin", 5, 0), ("twin", 6, 0), ("derived", 5, 30), ("derived", 5, 167),
            ("derived", 6, 168), ("future", 6, -13))
APL_TWINS = {"core": (5,), "full": (6,)}

# A companion beside them on which the exits and the settlements part from a plain sum,
# which no committed row's do, no month of theirs holding three cohorts that exhaust (M4's
# review, finding 2), as (the row, its cohorts' counts by entry anniversary, their
# balance): the suppressed APL point at 167, its eight cohorts carried with a balance, s =
# 5 to 12, counting these, each with a year-opening balance of ¥1,658,251.63 at
# anniversary 13 and so ¥1,833,211.63 entering month 0, with the year's advance, ¥174,960,
# within the value its test there was made against.  At the anniversary that opens month
# 1 every one fails its test and exhausts, owing less than its value: in month 1 the exits
# and the settlements each part from a plain sum by an ulp, and claims(1, LAPSE) with the
# settlements, every check True.  Both runs read it, which takes a second and a half.
EXHAUSTING = (("derived", 5, 167),
              dict(zip(range(5, 13), (0.006557, 0.00214, 0.001016, 0.008843, 0.002885,
                                      0.002939, 0.009842, 0.008852))),
              1658251.63)

# A companion on which the cohorts' order shows, which the shipped rows cannot show (M4's
# review, finding 3), as (the row, the sum, the month, its cohorts' counts by entry
# anniversary, the rest 0): on the ordinary APL point at 168, counts of 1, 2**-53, 2**-106
# and 2**-106 at s = 1 to 4, which Data and proj_len() accept, so that the cohorts carried
# into month 0 sum, compensated, to 1 in S's order and to 1 + 2**-52 in reverse, as
# Python's sum() gives them.  Compensated sums of terms of 0 or more part with their order
# only where the terms are this far apart, about 2**-53 and 2**-106 of each other.
COHORT_ORDER = (("derived", 6, 168), "pols_apl_carried", 0,
                {1: 1.0, 2: 2.0 ** -53, 3: 2.0 ** -106, 4: 2.0 ** -106})


def _sums_companions(tmp_path):
    """The SEC folder of a copy whose companion holds :data:`EXHAUSTING`'s cohorts and
    :data:`COHORT_ORDER`'s, every other row as committed: each cohort's count, and the
    first's two balances, the year-opening one and that plus the advance due at
    anniversary 13, the premium, to a cent."""
    committed, cohorts = _committed(), _committed_cohorts().copy()
    (row, counts, balance), (order_row, *_, order) = EXHAUSTING, COHORT_ORDER
    point = cohorts["point_id"] == _label(committed, *row)
    advance = float(committed.at[_label(committed, *row), "premium_annual"])
    for s, count in counts.items():
        at = point & (cohorts["s"] == s)
        cohorts.loc[at, "pols_apl_init"] = count
        cohorts.loc[at, "loan_apl_pp_prev_anniv_init"] = balance
        cohorts.loc[at, "loan_apl_pp_init"] = round(balance + advance, 2)
    point = cohorts["point_id"] == _label(committed, *order_row)
    cohorts.loc[point, "pols_apl_init"] = [order.get(s, 0.0)
                                           for s in cohorts.loc[point, "s"]]
    return _sec_inputs(tmp_path, committed, cohorts)


@pytest.mark.parametrize("grid", GRIDS)
def test_the_sums_are_s_sums_bit_for_bit(grid, tmp_path):
    """The APL cohorts' sums are ``WholeLife_JP_S``'s ``sum`` to the last bit.

    S sums its cohorts with Python's ``sum``, which compensates from Python 3.12,
    Neumaier's improvement of Kahan's summation: the cohorts carried into a month, those
    exposed to its decrements and those that exhaust at its start, and inside ``claims``
    the cohorts' deaths, surrenders and settlements.  A compiled cell cannot call ``sum``,
    so each is that loop written out (``Projection.pols_apl_carried``), and nothing else
    sees it: T1 and T2 compare to 1e-9, the fingerprint covers the reports alone, and C4
    compares two engines that run the same loop; and a plain sum leaves every check
    closing.  Left to right the cohort sums part from S's in 595 of 1,898 APL months of
    JPLIB-SEC-PLAN.md §6.3's analysis.

    First, what rests on no ``sum``: on the committed rows that hold cohorts
    (:data:`APL_ROWS`), and on the companion of :data:`EXHAUSTING`
    (:func:`_sums_companions`), in every month of the frame and the month after it, each
    of the three cells of :data:`COHORT_SUMS` is :func:`_neumaier` of its own cohort
    cell's terms in its order (:func:`_cohort_terms`), and each of ``claims(t, DEATH)``
    and ``claims(t, LAPSE)`` is its parts with each cohort sum :func:`_neumaier`'s
    (:func:`_claims_terms`), all by ``float.hex``, that sum written out in Python, which
    no interpreter's ``sum`` decides.
    Each of the six sums, the three cells and the claims' three (:data:`CLAIMS_SUMS`), must
    part in some month from the same terms added left to right, the claims with that sum
    alone so added, so that each comparison can fail: the exits and the settlements part
    on the companion alone.  And on the companion of :data:`COHORT_ORDER`, where a
    compensated sum of the cohorts in reverse parts from one in S's order, the cell must be
    :func:`_neumaier` of them in S's order, which a loop over them in another order fails.
    Then, where ``sum()`` adds left to right, on Python 3.11 (:data:`SUM_COMPENSATES`),
    S's sums are plain and these are not, and the bits skip, naming Python 3.11
    (:data:`SUM_311`).  Elsewhere, on the twins of S's APL points, every month's sum of
    each cell and each kind of claim must be S's own, by ``float.hex``.  The default run
    takes the rows of :data:`APL_ROWS` among :data:`CORE_ROWS` and the twin of S point 5,
    and the full grid the other rows and the twin of S point 6 (:data:`APL_TWINS`); each
    takes both companions.
    """
    model = mx.read_model(model_path(SEC), name=_name("sums"))
    companions = mx.read_model(_sums_companions(tmp_path), name=_name("sums_companions"))
    found, months = [], 0
    plain_apart = dict.fromkeys([*COHORT_SUMS, *CLAIMS_SUMS], 0)
    try:
        rows = [(row, _row(model, *row)) for row in APL_ROWS
                if (row in CORE_ROWS) == (grid == "core")]
        rows.append(("the companion exhausting", _row(companions, *EXHAUSTING[0])))
        for row, p in rows:
            for t in range(p.proj_len() + 1):
                for cell in COHORT_SUMS:
                    terms = _cohort_terms(p, cell, t)
                    want = _neumaier(terms)
                    if p.cells[cell](t).hex() != want.hex():
                        found.append(f"{row}, {cell}({t}): {p.cells[cell](t)!r}, the terms "
                                     f"compensated {want!r}")
                    plain_apart[cell] += float(_plain(terms)) != want
                parts = _claims_terms(p, t)
                wants = _claims_of(parts, _neumaier)
                for kind, want in wants.items():
                    got = p.claims(t, _code(p, kind))
                    if got.hex() != want.hex():
                        found.append(f"{row}, claims({t}, {kind}): {got!r}, the parts "
                                     f"compensated {want!r}")
                for name in CLAIMS_SUMS:
                    plain_apart[name] += _claims_of(parts, _neumaier, plain=name) != wants
                months += 1
        assert months > 1800 and not found, (months, found[:10])
        assert all(plain_apart.values()), f"no month's plain sum parts: {plain_apart}"
        row, cell, t, _ = COHORT_ORDER
        p = _row(companions, *row)
        terms = _cohort_terms(p, cell, t)
        want = _neumaier(terms).hex()
        assert _neumaier(terms[::-1]).hex() != want, terms
        assert p.cells[cell](t).hex() == want, (p.cells[cell](t), want)
        _hold_the_sums_bits()
        s = mx.read_model(model_path(TWIN), name=_name("sums_s"))
        bits, compared = [], 0
        try:
            for point in APL_TWINS[grid]:
                sp, p = _point(s, point), _row(model, "twin", point, 0)
                for t in range(p.proj_len()):
                    pairs = [(cell, p.cells[cell](t), sp.cells[cell](t))
                             for cell in COHORT_SUMS]
                    pairs += [(f"claims {kind}", p.claims(t, _code(p, kind)),
                               sp.claims(t, kind)) for kind in ("DEATH", "LAPSE")]
                    for name, mine, theirs in pairs:
                        compared += 1
                        if float(mine).hex() != float(theirs).hex():
                            bits.append(f"point {point}, t = {t}, {name}: {mine!r}, S "
                                        f"{theirs!r}")
        finally:
            _release_all(s)
            s.close()
        assert compared and not bits, bits[:10]
    finally:
        _release_all(companions)
        companions.close()
        _release_all(model)
        model.close()


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex; each participation basis; each module flag both ways; and the
# columns WholeLife_JP_S reads with int, written with a fraction, which int truncates: the
# issue age, the premium term, the conversion's and the loan's policy years, each fraction
# above .5, so that a decode that rounded would part.
DECODED = [
    (1, {"sex": "M"}), (4, {"sex": "F"}),
    (1, {"dividend_type": "none"}), (9, {"dividend_type": "five_year"}),
    (1, {"low_cv": True}), (2, {"low_cv": False}),
    (5, {"apl_elected": True}), (10, {"apl_elected": False}),
    (8, {"dyn_lapse": True}), (1, {"dyn_lapse": False}),
    (1, {"issue_age": 30.7}), (9, {"issue_age": 60.6}),
    (1, {"prem_term": 15.6}), (4, {"pua_year": 10.6}), (7, {"pol_loan_year": 40.7}),
]

# The cells each decoded point is compared on, WholeLife_JP_S's own, which read the text or
# the number themselves, and their decodes here, each against S's reading of the text.
DECODING_CELLS = ("sex", "dividend_type", "low_cv", "apl_elected", "dyn_lapse",
                  "age_at_entry", "prem_term", "prem_period", "prem_end", "pua_year",
                  "pol_loan_year", "omega_age", "proj_years", "sum_assured", "premium_pp",
                  "low_cv_rate", "pol_loan_util", "lapse_spike", "mort_be_factor")
DECODES = {"sex_code": lambda s: ("M", "F").index(s.sex()),
           "is_five_year": lambda s: s.dividend_type() == "five_year"}


def test_every_decode_is_whole_life_jp_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``WholeLife_JP_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin
    into a copy of SEC's: the committed twin of the S point, changed in the same columns.
    A twin issued at the valuation date opens with no state those columns move, so it is
    what the generator, which projects every S point, would write.  On each pair every
    cell of
    :data:`DECODING_CELLS` agrees exactly, in value and in type, the labels among them;
    each decode of :data:`DECODES` is S's reading of the text, the sex's row as an int and
    the participation basis's flag as a bool; each column S reads with ``int`` is S's
    ``int`` of it, a fraction truncated; the sex's row of the mortality table,
    ``sex_code()``, holds S's rate for that sex at every age of the table, at the age less
    the table's first, so that ``mort_rate_at_age`` is S's at every age a frame reads, and
    NaN past the sex's terminal age, which its element of ``Data.mort_age_last`` is; and
    the lapse table's vector holds S's rate at every policy year.  T1 and the splice see
    these through the cells that use them, at the values their points carry; this sees
    every value, on its own.
    """
    s_table, committed = _s_table(), _committed()
    rows, twin_rows = [], []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"WL-JP-8{i:03d}")
        twin = committed.loc[[_label(committed, "twin", base, 0)]].assign(
            **changes, policy_id=f"WL-JP-8{i:03d}", source_policy_id=f"WL-JP-8{i:03d}")
        row.index = twin.index = pd.Index([i], name="point_id")
        rows.append(row)
        twin_rows.append(twin)
    table, twins = pd.concat(rows), pd.concat(twin_rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table),
                      name=_name("decoded_s"))
    sec = None
    found = []
    try:
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins,
                                        _committed_cohorts().iloc[0:0]),
                            name=_name("decoded"))
        rates = s.Data.mort_table()["mort_rate"]
        lapses = s.Data.lapse_table()["lapse_rate"]
        mort, omega = sec.Data.mort_table_array(), sec.Data.mort_age_last()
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
            row = p.sex_code()
            if omega[row] != sp.omega_age():
                found.append(f"{case}: Data.mort_age_last()[{row}] is {omega[row]!r}, S's "
                             f"terminal age {sp.omega_age()!r}")
            first = sec.Data.mort_age_first()
            for a in range(first, int(omega[row]) + 1):
                want = rates.loc[(sp.sex(), a)]
                if mort[row, a - first] != want:
                    found.append(f"{case}: row {row} at age {a} is "
                                 f"{mort[row, a - first]!r}, S's rate {want!r}")
            if not np.isnan(mort[row, int(omega[row]) + 1 - first:]).all():
                found.append(f"{case}: row {row} holds a number past age {omega[row]}")
        lapse = sec.Data.lapse_table_array()
        for y, want in lapses.items():
            if lapse[y] != want:
                found.append(f"policy year {y}: {lapse[y]!r}, S's rate {want!r}")
    finally:
        if sec is not None:
            _release_all(sec)
            sec.close()
        _release_all(s)
        s.close()
    assert not found, found[:20]


def test_every_padded_array_holds_nan_and_no_reader_reads_it(sec_model, tmp_path):
    """The padding is NaN, and each array's one reader refuses a key outside it, by name, at
    both ends.

    ``Data`` tables the mortality rates from the table's first age, 15 as shipped, and pads
    nothing below it (:func:`test_the_mortality_array_is_held_from_the_table_s_first_age`),
    each sex to the largest terminal age, the lapse rates from policy year 0, and the APL
    cohorts by point and entry anniversary, and pads what no file holds with NaN, as its
    docstring says, so that a read past a check, were one lost, would make every number
    after it NaN rather than another key's value: the male's ages past his terminal age,
    110 to 113, inside the array; year 0; and the cohorts wherever a point holds none.
    Inside, nothing is NaN.

    And on the extract labelled otherwise than by position (:func:`_extract`), where a
    label read as ``idx + 1`` would name another point, each reader refuses a key outside
    its array before it reads it, at both ends, naming the point and the key: an entry
    anniversary the point does not hold, below 0 and past its last, in each of the
    cohorts' three columns, on a point holding the cohorts' whole width, 14, and on one
    holding fewer, the suppressed APL point at 30, 3, whose ``s`` of 3 lies inside the
    width, where the arrays hold NaN; an attained age past a male's terminal age, 110,
    which the array's width, the female's 113, holds as padding, refused by
    ``mort_rate_at_age``, the one cell that reads the table; and, on a copy of the
    mortality table cut to the ages from 31, an attained age below its first, the anchor's
    twin at 30 in its first month.
    """
    data = sec_model.Data
    n = len(_committed())
    mort = data.mort_table_array()
    first, last = data.mort_age_first(), data.mort_age_last()
    assert (first, last.tolist()) == (15, [109, 113]) and mort.shape == (2, 99)
    assert np.isnan(mort[0, 110 - first:]).all()
    assert not np.isnan(mort[0, :110 - first]).any() and not np.isnan(mort[1]).any()
    lapse = data.lapse_table_array()
    assert lapse.shape == (data.lapse_last_year() + 1,) and np.isnan(lapse[0])
    assert not np.isnan(lapse[1:]).any()
    held = data.apl_cohort_count()
    arrays = {name: data.cells[name]() for name in COHORT_STATE}
    for name, array in arrays.items():
        assert array.shape == (n, data.apl_cohort_max()) == (n, 14), name
        for i in range(n):
            assert not np.isnan(array[i, :held[i]]).any(), (name, i)
            assert np.isnan(array[i, held[i]:]).all(), (name, i)
    extract, cohorts = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, extract, cohorts), name=_name("padded"))
    try:
        full = extract.index[extract["policy_id"] == "WL-JP-0005-M167"][0]
        few = extract.index[extract["policy_id"] == "WL-JP-0005-M30"][0]
        p, q = _point(model, full), _point(model, few)
        at = list(extract.index).index(full)
        assert p.point_id() == full != point_keys(model)[at] + 1
        assert (p.apl_cohorts_held(), q.apl_cohorts_held()) == (14, 3)
        for name in COHORT_STATE:
            for point, outside in ((p, (-1, 14)), (q, (-1, 3))):
                for s in outside:
                    _refused(lambda: point.cells[name](s),
                             f"point_id {point.point_id()}: apl_cohort_sec.csv holds no "
                             f"cohort s = {s}")
            for point, s in ((p, 13), (q, 2)):
                want = cohorts.loc[(cohorts["point_id"] == point.point_id())
                                   & (cohorts["s"] == s), name]
                assert point.cells[name](s) == want.item(), (name, s)
        male = _point(model, extract.index[extract["policy_id"] == "WL-JP-0010"][0])
        assert male.sex_code() == 0 and male.omega_age() == 109
        assert male.mort_rate_at_age(109) == 1.0
        _refused(lambda: male.mort_rate_at_age(110),
                 f"point_id {male.point_id()}: mort_table.csv has no rate at attained age "
                 f"110")
    finally:
        _release_all(model)
        model.close()
    cut = {MORT: _dropped(lambda t: t["age"] < 31)}
    model = mx.read_model(_sec_inputs(tmp_path / "cut", extract, cohorts, cut),
                          name=_name("padded_cut"))
    try:
        anchor = extract.index[extract["policy_id"] == "WL-JP-0001"][0]
        r = _point(model, anchor)
        assert r.age(0) == 30 and r.is_active(0)
        _refused(lambda: r.mort_rate_base(0),
                 f"point_id {anchor}: mort_table.csv has no rate at attained age 30")
        assert r.mort_rate_base(12) > 0.0
    finally:
        _release_all(model)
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
        message = (f"point_id {p.point_id()}: mort_table.csv's terminal age for the "
                   f"point's sex, {109 + MOVED_AGES}, is past omega_age_max, 113")
        _refused_exactly(p.result_cf, message)
    finally:
        _release_all(model)
        model.close()


# Data's readers, each a DataFrame or a path, which only the label accessors, the reports
# and Data's own cells read.  Every other Data cell is a vector or an int in the Data
# docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "apl_cohort", "mort_table", "lapse_table")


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
    declarations; this finds it in seconds, in every run, naming the cell.  And each vector
    is of R5's kind, int64 for ages, months, years, codes, flags and keys, float64 for
    counts, amounts, rates and balances, as the table states it: a month held as a float64
    reads the same numbers, and compiled reads a double through ``int()``, Python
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
                found.append(f"{name}: {type(value).__name__}, not {kind}")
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
    ``[point, s]`` those by the cohorts' width, ``[sex]`` the two sexes, ``[sex, age]``
    the two by the mortality table's ages, its first to its largest terminal age,
    ``[policy year]``, and ``scalar`` an int, and the vector must have that shape.  The
    From column must name only columns of the model point table or their values, and only
    files ``Data`` reads; and where it names one column alone, as read, ``0/1`` aside, the
    vector must be that column, element by element.  And the *Codes* table must list
    exactly the timings and the kinds, each with the value the model's Reference of that
    name holds and the cell it is a code of.  A table the docutils build renders without a
    fault can still say what the model does not do.
    """
    data = sec_model.Data
    source = (model_path(SEC) / "Data" / "__init__.py").read_text(encoding="utf-8")
    rows = {re.match(r"(\w+)\(\)", cells[0]).group(1): cells[1:]
            for cells in _docstring_table(source, ("Cells", "dtype"))}
    assert set(rows) == set(_vector_kinds()), set(rows) ^ set(_vector_kinds())
    table = data.model_point_table()
    n = len(table)
    ages = int(data.mort_age_last().max()) - data.mort_age_first() + 1
    shapes = {"[point]": (n,), "[point, s]": (n, data.apl_cohort_max()), "[sex]": (2,),
              "[sex, age]": (2, ages),
              "[policy year]": (data.lapse_last_year() + 1,), "scalar": ()}
    files = {data.model_point_file, data.apl_cohort_file, data.mort_table_file,
             data.lapse_table_file}
    known = set(table.columns) | {
        v for c in table.columns if not pd.api.types.is_numeric_dtype(table[c])
        for v in table[c].dropna().unique() if isinstance(v, str)}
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
        for column in re.findall(r"``(\w+)``", came):
            if column not in known:
                found.append(f"{name}: From names {column}, no column or value of its "
                             f"table")
        alone = re.fullmatch(r"``(\w+)``(, 0/1)?", came)
        if alone:
            cells = pd.to_numeric(table[alone.group(1)], errors="coerce")
            if not np.array_equal(value, cells.to_numpy(dtype=dtype)):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
    proj_source = (model_path(SEC) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    codes_table = _docstring_table(proj_source, ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes_table] == [*TIMINGS, *KINDS], [c[0] for c in codes_table]
    for code, value, meaning in codes_table:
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
    assert {"point_id", "sex_code", "is_five_year", "age_at_entry", "duration_mth_init",
            "omega_age", "pua_held", "apl_cohorts_held", "low_cv"} <= set(names)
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
    size above the comment's.  And mx2cy raises a spec's size to the largest argument the
    sample passes, plus one, so a size below what the sample reaches builds the shipped
    model, and C4 cannot see it either (JPLIB-SEC-PLAN.md §6.2, *Record -- M16*).  So this
    reads the spec as mx2cy does, and the bounds of the contract from the model's own
    References, ``issue_age_min`` and ``omega_age_max`` from ``Projection`` and
    ``future_horizon_mth`` from ``Data``, and holds each size to the comment's derivation
    from them, ``W`` the longest cover's policy years, ``omega_age_max - issue_age_min``:
    ``t`` to ``12 W + 1 + future_horizon_mth + 2``; ``(t, s)`` to one month fewer, an
    outer size of its own, by ``W + 1``; ``u`` to ``12 W + 2``; ``d`` to ``W + 2``; ``s``
    to ``W + 1``; ``(d, s)`` to ``W + 1`` by ``W + 1``; and ``y`` to
    ``omega_age_max + 2``.  The two 2-D caches of ``t`` and a code share one inner width,
    the timings' 5, the wider, since gcc refuses two widths of one outer size and MSVC,
    which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md §6.3, *Record -- M8*);
    every 2-D cache of one outer size has one width; and the codes are dense from 0, ints,
    as the caches index them.  A change to a bound or a size is derived again in the
    comment and here.
    """
    source, comment = _comment("spec_sec.py")
    for formula in ("12 * (omega_age_max - issue_age_min) + 1 + future_horizon_mth + 2",
                    "12 * (omega_age_max - issue_age_min) + 1 + future_horizon_mth + 1",
                    "12 * (omega_age_max - issue_age_min) + 2",
                    "omega_age_max - issue_age_min + 2",
                    "omega_age_max - issue_age_min + 1 by omega_age_max - issue_age_min "
                    "+ 1",
                    "omega_age_max + 2"):
        assert formula in comment, formula
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    years = proj["omega_age_max"] - proj["issue_age_min"]
    t = 12 * years + 1 + data["future_horizon_mth"] + 2
    width = max(len(TIMINGS), len(KINDS))
    assert sizes == {"t": t, ("t", "timing"): (t, width), ("t", "kind"): (t, width),
                     ("t", "s"): (t - 1, years + 1), "u": 12 * years + 2, "d": years + 2,
                     "s": years + 1, ("d", "s"): (years + 1, years + 1),
                     "y": proj["omega_age_max"] + 2}, sizes
    outer = {}
    for size in sizes.values():
        if isinstance(size, tuple):
            outer.setdefault(size[0], set()).add(size[1])
    assert all(len(widths) == 1 for widths in outer.values()), outer
    assert (t, width, years) == (1299, 5, 98)


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the last month of
    the longest cover, a female point issued at 15 and covered to the first month of her
    terminal year, paying to 80, needs the limit the comment states in the export, and the
    calls the sample runs in ascending ``t`` less, from a script's top level (measured at
    M4 and at its rework).  The limit is four times the first, rounded up to the thousand.
    No build can tell a lower limit above the calls' need: a limit of 1,000 builds the same
    model.  So this holds the limit, read from the sample's code, to the value derived from
    its comment's need, and holds the call before the import of the export.  A change to the
    need is measured again and written in the comment.
    """
    source, comment = _comment("sample_sec.py")
    need = re.search(r"needs a limit of ([\d,]+) in the export", comment)
    calls = re.search(r"ascending t, need ([\d,]+)", comment)
    assert need and calls, comment
    need, calls = (int(m.group(1).replace(",", "")) for m in (need, calls))
    tree = ast.parse(source)
    found = [(node.lineno, node.args[0].value) for node in ast.walk(tree)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr == "setrecursionlimit"
             and isinstance(node.args[0], ast.Constant)]
    imports = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
               and node.module == f"{SEC}_nomx"]
    assert len(found) == 1 and len(imports) == 1, (found, imports)
    (line, limit), = found
    assert calls < need and line < imports[0], (calls, need, line, imports)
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
# cover, the anchor cell in its terminal month moved on a month, which holds no cohort; a
# timing and a kind no cell takes, each refused by the cell, as WholeLife_JP_S's are,
# ValueError and its message.
NOT_HELD_POINT = 22
NOT_HELD = [
    ("a label with a fraction",
     lambda t: _set("duration_mth", [NOT_HELD_POINT], 949)(t).rename(
         index={NOT_HELD_POINT: 22.5}),
     "result_cf", (), "model_point_table_sec.csv: point_id must be a whole number; [22.5] "
     "is not"),
    ("a label of 2**53", lambda t: _set("duration_mth", [NOT_HELD_POINT], 949)(t).rename(
        index={NOT_HELD_POINT: 2 ** 53}), "result_cf", (),
     f"model_point_table_sec.csv: point_id must be below 2**53 in size; [{2 ** 53}] is "
     f"not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 9), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 9), "invalid kind"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole
    number, or is ``2**53`` or more in size, naming every such label, when a refusal first
    names a point: here the anchor cell in its terminal month, the table's 22nd row, moved
    past its cover, a refusal of ``proj_len()``'s, which meets the label's own first.  A
    projection that names no point reads no label, and runs.  And a timing or a kind no
    cell takes is refused by the cell, as ``WholeLife_JP_S``'s are (:data:`NOT_HELD`), on
    point 1: compiled, a code past a cache raises ``IndexError`` instead, which the
    compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused(lambda: p.cells[cell](*args), message)
        if edit is not None:
            assert len(projection(model, keys[0]).result_cf()) == 949
    finally:
        _release_all(model)
        model.close()


# The mortality table that brings a divisor to 0: every female rate from age 54 to 112, the
# year before her terminal age, at 0, which Data accepts, a rate being a number from 0 to 1,
# so that A(54) = v^60, beside a cash-value basis rate of 1e200, a finite rate of 0 or more,
# which Data accepts too: v^60 = 1e-12000, 0 in a double.
ZERO_RATES = {MORT: lambda t: t.assign(mort_rate=t["mort_rate"].where(
    ~((t["sex"] == "F") & (t["age"] >= 54) & (t["age"] <= 112)), 0.0))}

# A divisor the inputs can bring to 0, as (case, the tables' edits, S's References, the
# SEC table's edit, the S point, its row, and the call that meets it): the annuity the
# 払済保険金額 divides the value by, A(x + p - 1), which pua_sum_assured() reads on the
# conversion point and proj_len() on a point carrying its conversion; on S, whose basis is
# its References, i_cv set, and on SEC, whose basis is the point's, its column.  Each is 0
# only where its products underflow, which the inputs above bring about: S raises Python's
# own ZeroDivisionError, "float division by zero", and so does this model; compiled, where a
# division by a C double raises Cython's own words, "float division", the model checks the
# divisor first and raises Python's (USLIB-SEC-PLAN.md §7.3, *For M17 and later*, item 8;
# *Record -- M20*).  Every other division is by a constant, by an annuity of at least 1,
# its first year's payment, by the premium term, at least 5 years, by 1 + a basis rate of 0
# or more, or by the premiums paid, which lapse_dyn_factor checks above 0 first.
ZERO_DIVISORS = [
    ("the paid-up annuity at 0, converting", ZERO_RATES, {"i_cv": 1e200},
     lambda t: t.assign(i_cv=1e200), 4, ("twin", 4, 0), "pua_sum_assured", ()),
]


@pytest.mark.parametrize("case, edits, refs, edit, s_point, row, cell, args", ZERO_DIVISORS,
                         ids=[c[0] for c in ZERO_DIVISORS])
def test_a_divisor_the_inputs_bring_to_0_raises_python_s_zero_division(
        tmp_path, case, edits, refs, edit, s_point, row, cell, args):
    """Each divisor the inputs can bring to 0 raises what ``WholeLife_JP_S`` raises.

    ``WholeLife_JP_S`` raises ``ZeroDivisionError: float division by zero`` at each of
    :data:`ZERO_DIVISORS`, Python's words, where a compiled division by a C double raises
    Cython's, ``float division``.  So each divisor is checked before the division, and
    raises Python's words in both engines: here S and this model, each read on the same
    edited tables, S under the References and this model with its point's columns set to
    them, must raise the same error on the twin of the S point, through the same call; and
    on a point carrying its conversion, the conversion point at 115, whose ``proj_len()``
    holds the 払済保険金額 carried to the value bought, so do ``proj_len()`` and every report.
    The compiled refusal test holds the compiled model to the same.
    """
    folder = _sec_inputs(tmp_path / "sec", edit(_committed()), edits=edits)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits),
                      name=_name("zero_s"))
    sec = mx.read_model(folder, name=_name("zero"))
    try:
        for ref, value in refs.items():
            setattr(s.Projection, ref, value)
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, *row)):
            try:
                proj.cells[cell](*args)
                outcomes.append("returned")
            except Exception as err:            # the outcome compared
                outcomes.append(_raised(err))
        assert outcomes == ["ZeroDivisionError: float division by zero"] * 2, outcomes
        held = _row(sec, "derived", 4, 115)
        for name in ("proj_len", "result_cf"):
            with pytest.raises(Exception) as excinfo:
                held.cells[name]()
            assert _raised(excinfo.value) == "ZeroDivisionError: float division by zero"
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# A power an input pushes past the largest float, as (case, the References, the S point and
# the call that meets it): expense inflation of 1e20 a year, past it at t = 192, (1e20)^16.
# Python's float power raises OverflowError past the largest float, where C's pow gives an
# infinity, so the cell calls Python's own power where its is infinite from a finite base,
# and raises the platform's message in both engines (USLIB-SEC-PLAN.md, *Record -- M22*).
# Every other power is a decrement's monthly rate, 1 - (1 - q)^(1/12), whose base lies
# from 0 to 1 at a rate Data and the caps hold from 0 to 1, or a little past 1 where a
# dynamic surrender's cap is below 0, which a twelfth's power brings nearer 1.
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
]

# The same powers from a base that is not finite, as OVERFLOWS's cases, with what the call
# returns: expense inflation of +inf, which no refusal reads, whose power Python's float
# power returns as an infinity, raising nothing, as WholeLife_JP_S's and the E step's do,
# so that the expenses are infinite from month 12 and check_net_cf fails; M22's raise is
# for a power past the largest float from a finite base alone (M4's review, finding 4).
INFINITE_BASES = [
    ("expense inflation of +inf", {"inflation_rate": math.inf}, 1, "inflation_factor",
     (192,), math.inf),
]


@pytest.mark.parametrize("case, refs, s_point, cell, args, returns",
                         [(*c, None) for c in OVERFLOWS] + INFINITE_BASES,
                         ids=[c[0] for c in OVERFLOWS + INFINITE_BASES])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args, returns):
    """Each power an input pushes past the largest float raises what ``WholeLife_JP_S``
    raises: Python's ``OverflowError``, on the twin of the S point, through the same call
    (:data:`OVERFLOWS`).  The compiled refusal test holds the compiled model, whose C power
    gives an infinity there, to the same.  And a power from an infinite base returns what
    ``WholeLife_JP_S`` returns, the infinity Python's power gives (:data:`INFINITE_BASES`),
    where a raise that took the infinite base for a finite one would raise no exception
    but a ``TypeError``."""
    s = mx.read_model(model_path(TWIN), name=_name("overflow_s"))
    sec = mx.read_model(model_path(SEC), name=_name("overflow"))
    try:
        for model in (s, sec):
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            try:
                outcomes.append(f"returned {proj.cells[cell](*args)!r}")
            except Exception as err:            # the outcome compared
                outcomes.append(_raised(err))
        if returns is None:
            assert outcomes[0].startswith("OverflowError") and outcomes[1] == outcomes[0], (
                outcomes)
        else:
            assert outcomes == [f"returned {returns!r}"] * 2, outcomes
            assert _row(sec, "twin", s_point, 0).check_net_cf() is False
    finally:
        _release_all(sec)
        sec.close()
        _release_all(s)
        s.close()


# ---------------------------------------------------------------------------
# C4's also
#
# The spec's c4_also, _whole_life_c4_also, which C4 passes on every compiled comparison,
# asks what the full sweep leaves unasked.  TestTheSplice holds it to what each row takes in
# modelx (test_the_c4_comparisons_ask_every_code_on_every_row), with these.


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _whole_life_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that
# (test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _WHOLE_LIFE_CODED

# The cells no formula reads, which C4's also asks beside the cells of a code: the premiums
# paid by an anniversary, which the dynamic surrender reads by the elapsed month instead,
# and the advances a cohort makes, which no report reads.
UNREAD = ("cum_prem_pp", "apl_advances")


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code: each of a
    month and a timing or a kind, read from the space, so that such a cell added later,
    under whatever name, is held with the others.  The cells of a month and an entry
    anniversary, the APL cohorts', take no code."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"
            and cells.parameters[1] in ("timing", "kind")}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    source, _ = _comment("spec_sec.py")
    sizes = ast.literal_eval(source)["spaces"]["Projection"]["cells_param_size"]
    (width,) = {size[1] for key, size in sizes.items()
                if isinstance(size, tuple) and key[0] == "t" and key[1] != "s"}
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
    """A stand-in for a point, which records what :func:`_whole_life_c4_also` asks of each
    cell of a code and of each cell of :data:`UNREAD`, the arguments of each call, over the
    point's frame; its References, its frame, its policy years and the count of its APL
    cohorts in each month are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.years = proj.refs, proj.proj_len(), proj.proj_years()
        self.entries = [proj.apl_entry_count(t) for t in range(self.months + 1)]
        self.asked = {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}
        for name in UNREAD:
            setattr(self, name, self._cell(name))

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months

    def proj_years(self):
        return self.years

    def apl_entry_count(self, t):
        return self.entries[t]


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M3 committed it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    WholeLife_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# WholeLife_JP_SEC's fingerprint, frozen from the model as M3 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: WholeLife_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 949, "months": (0, 237, 474, 711, 948),
        "result_cf": {
            "pols_if": (333.9070857365006, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0694835971816129,
                4.135777050790357e-07)),
            "premiums": (2212542.206229184, 174960.0, (
                174960.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1516800.5713219512, 4979.899624250135, (
                283.42167727180015, 582.566103458979, 1880.8505199552512, 4387.130905576794,
                2.0678885253951784)),
            "claims_lapse": (1667588.9101288558, 313122.86791338236, (
                26.530688600805718, 2830.701244150558, 2101.1964191162765,
                538.0221410497875, 0.0)),
            "claim_expenses": (6067.202285287805, 19.91959849700054, (
                1.1336867090872005, 2.330264413835916, 7.523402079821005,
                17.548523622307176, 0.008271554101580715)),
            "expenses": (326003.3408613957, 50666.666666666664, (
                50666.666666666664, 434.26561199171476, 310.367600909876, 83.32054231299891,
                0.000605137948739919)),
            "commissions": (218591.4661868755, 157464.0, (
                157464.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1522509.2845551819, 314191.5230197195, (
                -33481.752719248354, -3849.8632240150873, -4299.937942061225,
                -5026.022112561888, -2.076765217445499)),
        },
        "result_pols": {
            "pols_if": (333.9070857365006, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0694835971816129,
                4.135777050790357e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (333.9070857365006, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0694835971816129,
                4.135777050790357e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.30336011426439025, 0.000995979924850027, (
                5.6684335454360024e-05, 0.0001165132206917958, 0.00037617010399105025,
                0.0008774261811153589, 4.135777050790357e-07)),
            "pols_lapse": (0.6966398857356095, 0.10679807721707327, (
                0.003395860695898811, 0.0009067958794428207, 0.0005306146776459789,
                0.00011540535962046466, 0.0)),
            "pols_lapse_spike": (0.10561172178952423, 0.10561172178952423, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.00068, 0.00259, 0.0142, 0.14144, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                5.6684335454360024e-05, 0.00021608997024835652, 0.0011911054626697615,
                0.012627817451966172, 1.0)),
            "lapse_rate": (19.34, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.6271550830371568, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 949, "months": (0, 237, 474, 711, 948),
        "result_cf": {
            "pols_if": (333.9070857365006, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0694835971816129,
                4.135777050790357e-07)),
            "premiums": (2643416.337748621, 209032.0, (
                209032.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1516800.5713219512, 4979.899624250135, (
                283.42167727180015, 582.566103458979, 1880.8505199552512, 4387.130905576794,
                2.0678885253951784)),
            "claims_lapse": (1767501.6156643282, 313122.86791338236, (
                37.900983715436745, 2830.701244150558, 2101.1964191162765,
                538.0221410497875, 0.0)),
            "claim_expenses": (6067.202285287805, 19.91959849700054, (
                1.1336867090872005, 2.330264413835916, 7.523402079821005,
                17.548523622307176, 0.008271554101580715)),
            "expenses": (326003.3408613957, 50666.666666666664, (
                50666.666666666664, 434.26561199171476, 310.367600909876, 83.32054231299891,
                0.000605137948739919)),
            "commissions": (261160.33013245865, 188128.80000000002, (
                188128.80000000002, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1234116.7225168005, 314191.5230197195, (
                -30085.923014363012, -3849.8632240150873, -4299.937942061225,
                -5026.022112561888, -2.076765217445499)),
        },
        "result_pols": {
            "pols_if": (333.9070857365006, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0694835971816129,
                4.135777050790357e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (333.9070857365006, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0694835971816129,
                4.135777050790357e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.30336011426439025, 0.000995979924850027, (
                5.6684335454360024e-05, 0.0001165132206917958, 0.00037617010399105025,
                0.0008774261811153589, 4.135777050790357e-07)),
            "pols_lapse": (0.6966398857356095, 0.10679807721707327, (
                0.003395860695898811, 0.0009067958794428207, 0.0005306146776459789,
                0.00011540535962046466, 0.0)),
            "pols_lapse_spike": (0.10561172178952423, 0.10561172178952423, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.00068, 0.00259, 0.0142, 0.14144, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                5.6684335454360024e-05, 0.00021608997024835652, 0.0011911054626697615,
                0.012627817451966172, 1.0)),
            "lapse_rate": (19.34, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.6271550830371568, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 949, "months": (0, 237, 474, 711, 948),
        "result_cf": {
            "pols_if": (366.2149055868096, 1.0, (
                1.0, 0.6343393778384223, 0.3715481772092105, 0.08174540844895638,
                4.865620059753362e-07)),
            "premiums": (2023108.338161777, 65301.0, (
                65301.0, 0.0, 0.0, 0.0, 0.031772985552195425)),
            "claims_death": (1773559.2922576023, 5858.705440294284, (
                283.42167727180015, 685.3718864223283, 2212.765317594416, 5161.330477149172,
                2.4328100298766806)),
            "claims_lapse": (672944.8459440536, 1312.2399364275325, (
                3.6707511008002554, 1019.320345571348, 1296.5719996346056,
                409.5288704992156, 0.0)),
            "claim_expenses": (7094.23716903041, 23.434821761177137, (
                1.1336867090872005, 2.741487545689313, 8.851061270377665, 20.64532190859669,
                0.009731240119506723)),
            "expenses": (355737.03405159793, 50666.666666666664, (
                50666.666666666664, 510.90071999025275, 365.1383540116193,
                98.02416742705758, 0.0007119269985175518)),
            "commissions": (117505.12014485331, 58770.9, (
                58770.9, 0.0, 0.0, 0.0, 0.0009531895665658627)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-903732.1914053606, 59803.289520850354, (
                -44424.79278174835, -2218.334439529618, -3883.3267325110187,
                -5689.528836984042, -2.4124334010090753)),
        },
        "result_pols": {
            "pols_if": (366.2149055868096, 1.0, (
                1.0, 0.6343393778384223, 0.3715481772092105, 0.08174540844895638,
                4.865620059753362e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (366.2149055868096, 1.0, (
                1.0, 0.6343393778384223, 0.3715481772092105, 0.08174540844895638,
                4.865620059753362e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.3547118584515204, 0.0011717410880588569, (
                5.6684335454360024e-05, 0.00013707437728446565, 0.00044255306351888323,
                0.0010322660954298344, 4.865620059753362e-07)),
            "pols_lapse": (0.6452881415484799, 0.003395860695898811, (
                0.003395860695898811, 0.0010668186816974363, 0.0006242525619364466,
                0.00013577101131819375, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.00068, 0.00259, 0.0142, 0.14144, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                5.6684335454360024e-05, 0.00021608997024835652, 0.0011911054626697615,
                0.012627817451966172, 1.0)),
            "lapse_rate": (19.34, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.6271550830371568, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 817, "months": (0, 204, 408, 612, 816),
        "result_cf": {
            "pols_if": (326.0941439544767, 1.0, (
                1.0, 0.6598335801764855, 0.40213521562762994, 0.07411760385948335,
                3.601229383183983e-07)),
            "premiums": (3008708.0249715303, 373648.0, (
                373648.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2059869.1823497696, 7371.886415445436, (
                1017.2355962756452, 1053.9119676332211, 3386.780388839647,
                6002.095655602771, 1.6927625788831582)),
            "claims_lapse": (1577869.694453277, 3844.7721544389756, (
                63.10910765783319, 3531.738223580568, 2635.7342011896267, 543.8450923053701,
                0.0)),
            "claim_expenses": (8446.578661443566, 31.366305351944334, (
                2.0344711925512904, 4.484242258750895, 14.410258358532005,
                25.538044738558206, 0.007202458766367966)),
            "expenses": (313451.4886436369, 50666.666666666664, (
                50666.666666666664, 520.962555314454, 376.01706584510157, 82.07675437652436,
                0.00047229455983810236)),
            "commissions": (415335.00074914587, 336283.2, (
                336283.2, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1366263.9198857422, 345191.23348346294, (
                -14384.245841792726, -5111.096988786994, -6412.941914232907,
                -6653.555547023224, -1.7004373322093642)),
        },
        "result_pols": {
            "pols_if": (326.0941439544767, 1.0, (
                1.0, 0.6598335801764855, 0.40213521562762994, 0.07411760385948335,
                3.601229383183983e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (326.0941439544767, 1.0, (
                1.0, 0.6598335801764855, 0.40213521562762994, 0.07411760385948335,
                3.601229383183983e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4223289330721782, 0.0015683152675972168, (
                0.00010172355962756452, 0.0002242121129375448, 0.0007205129179266003,
                0.0012769022369279103, 3.601229383183983e-07)),
            "pols_lapse": (0.5776710669278211, 0.0033957077402974804, (
                0.0033957077402974804, 0.0011095569862053537, 0.0006752367527232976,
                0.00012252844377070703, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (111.085, 1.0, (
                0.00122, 0.00407, 0.02129, 0.18823, 1.0)),
            "mort_rate_mth": (13.928390586187096, 1.0, (
                0.00010172355962756452, 0.0003398010038797583, 0.0017917180339505068,
                0.01722805609513145, 1.0)),
            "lapse_rate": (16.7, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.405112266075533, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 949, "months": (0, 237, 474, 711, 948),
        "result_cf": {
            "pols_if": (316.6872040400696, 1.0, (
                1.0, 0.5076352423855168, 0.29141749285753893, 0.06283971979818297,
                3.6658902106113137e-07)),
            "premiums": (2052049.9189913983, 173210.4, (
                173210.4, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1362523.593350866, 4430.119060960457, (
                280.5874604990821, 538.0940050361647, 1700.8175558075525, 3895.358710798538,
                1.7785048027329733)),
            "claims_lapse": (1487978.4265497043, 278629.30650906503, (
                26.265381714797662, 2515.1163738420973, 1850.367652792831,
                469.91615029432677, 0.014849472889809845)),
            "claim_expenses": (5545.1946552630225, 18.01492782205961, (
                1.1223498419963285, 2.1938976884820716, 6.942179353202817,
                15.87057020688318, 0.0071140192109318936)),
            "expenses": (310732.3627639756, 50666.666666666664, (
                50666.666666666664, 408.8524532576763, 286.3900570619104, 75.35360494788881,
                0.0005363851230643935)),
            "commissions": (213829.18556974197, 157464.0, (
                157464.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1328558.8438981525, 279635.24660844484, (
                -35228.241858722526, -3464.2567298244203, -3844.517445015497,
                -4456.4990362476365, -1.8010046799567794)),
        },
        "result_pols": {
            "pols_if": (316.6872040400696, 1.0, (
                1.0, 0.5076352423855168, 0.29141749285753893, 0.06283971979818297,
                3.6658902106113137e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (297.40807728813013, 1.0, (
                1.0, 0.4637335493497082, 0.2716201468664448, 0.05975994826657603,
                3.557009605465947e-07)),
            "pols_apl": (19.33699894488576, 0.06555620870299741, (
                0.0, 0.04390169303580862, 0.019797345991094138, 0.0030797715316069306,
                0.0)),
            "pols_death": (0.27725973276315113, 0.0009007463911029806, (
                5.611749209981643e-05, 0.00010969488442410358, 0.0003471089676601408,
                0.000793528510344159, 3.557009605465947e-07)),
            "pols_lapse": (0.6621409412101665, 0.10156390878188855, (
                0.003361902088939823, 0.000853730320054038, 0.0004896218785834084,
                0.00010437053860069309, 0.0)),
            "pols_lapse_spike": (0.10043569657464456, 0.10043569657464456, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.060599326026682325, 0.01, (
                0.01, 0.0, 0.0, 0.0, 1.0888060514536688e-08)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.00068, 0.00259, 0.0142, 0.14144, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                5.6684335454360024e-05, 0.00021608997024835652, 0.0011911054626697615,
                0.012627817451966172, 1.0)),
            "lapse_rate": (19.34, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.6271550830371568, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 949, "months": (0, 237, 474, 711, 948),
        "result_cf": {
            "pols_if": (324.78950923634085, 1.0, (
                1.0, 0.5284586205865218, 0.30033782664677483, 0.06411562064910005,
                3.7029194046578925e-07)),
            "premiums": (2052049.9189913983, 173210.4, (
                173210.4, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1372776.7384667357, 4453.2550440908935, (
                280.5874604990821, 548.5525602338587, 1717.036080729955, 3908.8431835965525,
                1.7785048027329733)),
            "claims_lapse": (1622806.328575234, 288454.06432541204, (
                37.521973878282374, 2599.8768136053154, 1897.1719679814228,
                478.127639695387, 0.03344368254377893)),
            "claim_expenses": (5682.431778118538, 18.38070382824162, (
                1.1223498419963285, 2.283892152000581, 7.154680519306748,
                16.192807067526967, 0.0071140192109318936)),
            "expenses": (317578.0901829592, 50666.666666666664, (
                50666.666666666664, 425.62372631307954, 295.1565002766265,
                76.88358835617673, 0.0005418031546104985)),
            "commissions": (213829.18556974197, 157464.0, (
                157464.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1480622.8555813907, 289483.4767807622, (
                -35239.49845088602, -3576.3369923042546, -3916.519229507311,
                -4480.047218715643, -1.8196043076422945)),
        },
        "result_pols": {
            "pols_if": (324.78950923634085, 1.0, (
                1.0, 0.5284586205865218, 0.30033782664677483, 0.06411562064910005,
                3.7029194046578925e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (297.40807728813013, 1.0, (
                1.0, 0.4637335493497082, 0.2716201468664448, 0.05975994826657603,
                3.557009605465947e-07)),
            "pols_apl": (27.46289772675103, 0.08933579176843641, (
                0.0, 0.0647250712368137, 0.028717679780329994, 0.004355672382524019, 0.0)),
            "pols_death": (0.28412158890592687, 0.0009190351914120811, (
                5.611749209981643e-05, 0.00011419460760002903, 0.00035773402596533737,
                0.0008096403533763483, 3.557009605465947e-07)),
            "pols_lapse": (0.6788726706614564, 0.1046727954804535, (
                0.003361902088939823, 0.0008887506414419085, 0.0005046092787722223,
                0.00010648968329832984, 0.0)),
            "pols_lapse_spike": (0.10351004852591268, 0.10351004852591268, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0370057404326167, 0.01, (
                0.01, 0.0, 0.0, 0.0, 1.459097991919459e-08)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.00068, 0.00259, 0.0142, 0.14144, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                5.6684335454360024e-05, 0.00021608997024835652, 0.0011911054626697615,
                0.012627817451966172, 1.0)),
            "lapse_rate": (19.34, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.6271550830371568, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 949, "months": (0, 237, 474, 711, 948),
        "result_cf": {
            "pols_if": (320.4273770634341, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0, 0.0)),
            "premiums": (2212542.206229184, 174960.0, (
                174960.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (468724.8240020997, 1913.5809406569956, (
                283.42167727180015, 582.566103458979, 1880.8505199552512, 0.0, 0.0)),
            "claims_lapse": (1346588.065940527, 313122.86791338236, (
                26.530688600805718, 2830.701244150558, 2101.1964191162765, 0.0, 0.0)),
            "claim_expenses": (3201.878263921748, 17.361301463896794, (
                1.1336867090872005, 2.330264413835916, 7.523402079821005, 0.0, 0.0)),
            "expenses": (310214.81195630936, 50666.666666666664, (
                50666.666666666664, 434.26561199171476, 310.367600909876, 0.0, 0.0)),
            "commissions": (218591.4661868755, 157464.0, (
                157464.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-134778.84012054917, 314191.5230197195, (
                -33481.752719248354, -3849.8632240150873, -4299.937942061225, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (320.4273770634341, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (320.4273770634341, 1.0, (
                1.0, 0.5391884711626589, 0.3158159506278285, 0.0, 0.0)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.1600939131960874, 0.0008680650731948397, (
                5.6684335454360024e-05, 0.0001165132206917958, 0.00037617010399105025, 0.0,
                0.0)),
            "pols_lapse": (0.673926887677578, 0.10679807721707327, (
                0.003395860695898811, 0.0009067958794428207, 0.0005306146776459789, 0.0,
                0.0)),
            "pols_lapse_spike": (0.10561172178952423, 0.10561172178952423, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.16597919912633435, 0.16597919912633435, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.00068, 0.00259, 0.0142, 0.14144, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                5.6684335454360024e-05, 0.00021608997024835652, 0.0011911054626697615,
                0.012627817451966172, 1.0)),
            "lapse_rate": (19.34, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.6271550830371568, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 949, "months": (0, 237, 474, 711, 948),
        "result_cf": {
            "pols_if": (326.92942414016204, 1.0, (
                1.0, 0.6155577297932, 0.27200958533811403, 0.03501376949093864,
                1.0507225388396298e-07)),
            "premiums": (2212542.206229184, 174960.0, (
                174960.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1048880.04805998, 2892.3633049892555, (
                283.42167727180015, 665.0792575857923, 1619.9605149738215,
                2210.7374471839785, 0.5253612694198149)),
            "claims_lapse": (2081077.8959994586, 4516.384798758772, (
                26.530688600805718, 4472.0631241328765, 3686.762610261878,
                702.3382618426925, 0.0)),
            "claim_expenses": (4195.520192239921, 11.569453219957023, (
                1.1336867090872005, 2.6603170303431694, 6.479842059895286,
                8.842949788735913, 0.0021014450776792597)),
            "expenses": (315650.38462224894, 50666.666666666664, (
                50666.666666666664, 495.77386858524386, 267.3169681836887,
                41.986402269618694, 0.00015373944824388067)),
            "commissions": (218591.4661868755, 157464.0, (
                157464.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1455853.108831619, 161635.25041254214, (
                -33481.752719248354, -5635.576567334256, -5580.519935479284,
                -2963.905061085026, -0.5276164539457381)),
        },
        "result_pols": {
            "pols_if": (326.92942414016204, 1.0, (
                1.0, 0.6155577297932, 0.27200958533811403, 0.03501376949093864,
                1.0507225388396298e-07)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (326.92942414016204, 1.0, (
                1.0, 0.6155577297932, 0.27200958533811403, 0.03501376949093864,
                1.0507225388396298e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.209776009611996, 0.0005784726609978511, (
                5.6684335454360024e-05, 0.00013301585151715846, 0.0003239921029947643,
                0.00044214748943679566, 1.0507225388396298e-07)),
            "pols_lapse": (0.7902239903880055, 0.003395860695898811, (
                0.003395860695898811, 0.0014325949875324219, 0.0009310173652514201,
                0.00015065104853308902, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.00068, 0.00259, 0.0142, 0.14144, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                5.6684335454360024e-05, 0.00021608997024835652, 0.0011911054626697615,
                0.012627817451966172, 1.0)),
            "lapse_rate": (37.14306363237395, 0.05510534862019187, (
                0.04, 0.027578906889961043, 0.040355569914730535, 0.051056552385179574,
                0.04884656956850921)),
            "lapse_rate_mth": (3.157986649247866, 0.004712348358578811, (
                0.003396053198917559, 0.002327815173942094, 0.0034268190453724534,
                0.004357650576144345, 0.004164628246369206)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 589, "months": (0, 147, 294, 441, 588),
        "result_cf": {
            "pols_if": (204.60522496536322, 1.0, (
                1.0, 0.5723425774743698, 0.28555560668454405, 0.03319715078347333,
                1.4334643013639938e-05)),
            "premiums": (2015630.7150323142, 233282.0, (
                233282.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1554392.5616638665, 5591.299656288548, (
                1391.1676582119003, 2344.1662698115265, 5095.554338296489,
                2239.0646882360415, 43.003929040919814)),
            "claims_lapse": (841617.059300569, 262919.0089802744, (
                38.90982722577862, 2352.6882313569477, 1299.9797821576835,
                157.13852564093713, 0.0)),
            "claim_expenses": (10362.617077759109, 37.27533104192366, (
                9.274451054746002, 15.627775132076845, 33.97036225530992, 14.92709792157361,
                0.2866928602727988)),
            "expenses": (203488.74371006363, 50666.666666666664, (
                50666.666666666664, 429.95329473891064, 241.71989859327812,
                31.66496469678429, 0.015561194755778437)),
            "commissions": (263424.26145096944, 209953.80000000002, (
                209953.80000000002, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (79917.65281526382, 21743.840292033507, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-937572.1809861773, 265872.5178751898, (
                -28777.818603159103, -5142.435571039462, -6671.224381302761,
                -2442.7952764953366, -43.30618309594839)),
        },
        "result_pols": {
            "pols_if": (204.60522496536322, 1.0, (
                1.0, 0.5723425774743698, 0.28555560668454405, 0.03319715078347333,
                1.4334643013639938e-05)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (204.60522496536322, 1.0, (
                1.0, 0.5723425774743698, 0.28555560668454405, 0.03319715078347333,
                1.4334643013639938e-05)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5181308538879554, 0.0018637665520961828, (
                0.0004637225527373001, 0.0007813887566038422, 0.0016985181127654961,
                0.0007463548960786805, 1.4334643013639938e-05)),
            "pols_lapse": (0.48186914611204423, 0.11005705820262784, (
                0.0033944783724589255, 0.0009614473970365682, 0.0004774880875833549,
                5.4586864632452904e-05, 0.0)),
            "pols_lapse_spike": (0.10883450072087297, 0.10883450072087297, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (92.613544, 1.0, (
                0.0055505, 0.0162605, 0.069088, 0.23880749999999998, 1.0)),
            "mort_rate_mth": (10.722514676137685, 1.0, (
                0.0004637225527373001, 0.001365246597679226, 0.0059481168396103845,
                0.022482498601965606, 1.0)),
            "lapse_rate": (12.139999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.0215837640509102, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 349, "months": (0, 87, 174, 261, 348),
        "result_cf": {
            "pols_if": (90.63358713624989, 1.0, (
                1.0, 0.4739761544876107, 0.10883504646808664, 0.005077269915248947,
                2.0796004289868288e-06)),
            "premiums": (1964609.731565351, 244813.0, (
                244813.0, 0.0, 0.0, 0.0, 0.5091132198215526)),
            "claims_death": (1640721.8251200335, 10016.208579640781, (
                8541.119276240128, 9506.426275548289, 4766.82396619903, 464.03695019207106,
                4.159200857973658)),
            "claims_lapse": (81696.09175210017, 574.2760796411677, (
                27.48996600751329, 569.6688183581997, 217.31174045239982,
                12.303338814155634, 0.0)),
            "claim_expenses": (16407.218251200335, 100.16208579640781, (
                85.41119276240127, 95.06426275548289, 47.668239661990306, 4.64036950192071,
                0.04159200857973658)),
            "expenses": (113588.85483301777, 50666.666666666664, (
                50666.666666666664, 338.77772752126737, 83.40205294105598,
                4.171457681680911, 0.0018501565561292034)),
            "commissions": (271925.60194696055, 220331.7, (
                220331.7, 0.0, 0.0, 0.0, 0.015273396594646577)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-159729.86033796167, 206789.85213348814, (
                -34839.38710167672, -10509.937084183237, -5115.205999254476,
                -485.1521161898283, -3.708803199882617)),
        },
        "result_pols": {
            "pols_if": (90.63358713624989, 1.0, (
                1.0, 0.4739761544876107, 0.10883504646808664, 0.005077269915248947,
                2.0796004289868288e-06)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (90.63358713624989, 1.0, (
                1.0, 0.4739761544876107, 0.10883504646808664, 0.005077269915248947,
                2.0796004289868288e-06)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.8203609125600166, 0.00500810428982039, (
                0.004270559638120064, 0.004753213137774145, 0.002383411983099515,
                0.00023201847509603552, 2.0796004289868288e-06)),
            "pols_lapse": (0.17963908743998347, 0.0033815501511973533, (
                0.0033815501511973533, 0.0007892998763661854, 0.0001790668241758763,
                8.150403626203915e-06, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (104.34508, 1.0, (
                0.05006, 0.11392, 0.23334, 0.42953, 1.0)),
            "mort_rate_mth": (13.014395604830106, 1.0, (
                0.004270559638120064, 0.010028380315698748, 0.021899305972165828,
                0.04569748683228303, 1.0)),
            "lapse_rate": (7.339999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (0.6178695513934125, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 774, "months": (0, 193, 386, 579, 773),
        "result_cf": {
            "pols_if": (187.3291732641629, 0.711815007647388, (
                0.711815007647388, 0.41253422363692954, 0.23375793846032258,
                0.033596455251776715, 4.135777050790357e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1457896.9512025795, 4979.899624250135, (
                483.8025733272962, 1125.8103089566648, 2960.9355695137247,
                2954.1219663747393, 2.0678885253951784)),
            "claims_lapse": (1444097.4338098988, 313122.86791338236, (
                2393.2513278760803, 2482.4023072322643, 1673.0126269684622,
                262.9144547356623, 0.0)),
            "claim_expenses": (5831.587804810319, 19.91959849700054, (
                1.9352102933091848, 4.50324123582666, 11.843742278054899,
                11.816487865498956, 0.008271554101580715)),
            "expenses": (148562.73228962263, 474.543338431592, (
                474.543338431592, 322.4858806245606, 214.26886567911095, 36.11005418307095,
                0.0005212352543458518)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3056388.7051069112, 314115.82805235346, (
                -3353.532449928278, -3935.2017380493166, -4860.060804439353,
                -3264.9629631589714, -2.076681314751105)),
        },
        "result_pols": {
            "pols_if": (187.3291732641629, 0.711815007647388, (
                0.711815007647388, 0.41253422363692954, 0.23375793846032258,
                0.033596455251776715, 4.135777050790357e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (187.3291732641629, 0.711815007647388, (
                0.711815007647388, 0.41253422363692954, 0.23375793846032258,
                0.033596455251776715, 4.135777050790357e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.29157939024051593, 0.000995979924850027, (
                9.676051466545925e-05, 0.00022516206179133298, 0.000592187113902745,
                0.0005908243932749479, 4.135777050790357e-07)),
            "pols_lapse": (0.42023561740687176, 0.10679807721707327, (
                0.0011972115490631729, 0.0006935626173556612, 0.00039221803218130743,
                5.552017614710021e-05, 0.0)),
            "pols_lapse_spike": (0.10561172178952423, 0.10561172178952423, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.42358999999999, 1.0, (
                0.00163, 0.00653, 0.02998, 0.19177, 1.0)),
            "mort_rate_mth": (13.441985977785338, 1.0, (
                0.00013593491795749202, 0.0005458021392898971, 0.002533334772727991,
                0.017585914610551145, 1.0)),
            "lapse_rate": (15.479999999999997, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.3019783358204302, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 769, "months": (0, 192, 384, 576, 768),
        "result_cf": {
            "pols_if": (183.78301444547986, 0.705368627063075, (
                0.705368627063075, 0.40887158284994096, 0.2308171421920912,
                0.032316200796868484, 4.135777050790357e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1455486.71716217, 4979.899624250135, (
                520.6318601550963, 1218.6770076089595, 3329.942757040956,
                3168.6429941238566, 2.0678885253951784)),
            "claims_lapse": (1430978.4974576603, 313122.86791338236, (
                313122.86791338236, 2470.0647387550916, 1655.2493608375153,
                252.53655705669624, 0.0)),
            "claim_expenses": (5821.94686864868, 19.91959849700054, (
                2.0825274406203853, 4.874708030435838, 13.319771028163824,
                12.674571976495427, 0.008271554101580715)),
            "expenses": (145599.81816454476, 470.2457513753833, (
                470.2457513753833, 319.6227243773277, 211.57325206813508,
                34.734014437556155, 0.0005212352543458518)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3037886.979653024, 314115.82805235346, (
                -314115.82805235346, -4013.2391787718147, -5210.08514097477,
                -3468.5881375946046, -2.076681314751105)),
        },
        "result_pols": {
            "pols_if": (183.78301444547986, 0.705368627063075, (
                0.705368627063075, 0.40887158284994096, 0.2308171421920912,
                0.032316200796868484, 4.135777050790357e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (183.78301444547986, 0.705368627063075, (
                0.705368627063075, 0.40887158284994096, 0.2308171421920912,
                0.032316200796868484, 4.135777050790357e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.291097343432434, 0.000995979924850027, (
                0.00010412637203101927, 0.00024373540152179189, 0.0006659885514081912,
                0.0006337285988247713, 4.135777050790357e-07)),
            "pols_lapse": (0.4142712836306406, 0.10679807721707327, (
                0.10679807721707327, 0.0006873702904273611, 0.0003871470491010964,
                5.3294434660317825e-05, 0.0)),
            "pols_lapse_spike": (0.10561172178952423, 0.10561172178952423, (
                0.10561172178952423, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.41544, 1.0, (
                0.00177, 0.00713, 0.03408, 0.21153, 1.0)),
            "mort_rate_mth": (13.441306303195546, 1.0, (
                0.0001476197948646618, 0.0005961172449865382, 0.0028853513438527045,
                0.019610244496505946, 1.0)),
            "lapse_rate": (15.379999999999999, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.2935676230567323, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.15, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 919, "months": (0, 229, 459, 688, 918),
        "result_cf": {
            "pols_if": (288.3302959438374, 0.9019431212469247, (
                0.9019431212469247, 0.48659055401860357, 0.2788523184882807,
                0.05681752744775225, 3.6658902106113137e-07)),
            "premiums": (1556465.0131304474, 153055.62372075376, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1354399.8266819369, 4430.119060960457, (
                263.15118204220005, 612.846061216975, 1769.625072339843, 3522.0502443430128,
                1.7785048027329733)),
            "claims_lapse": (1478613.8110161028, 278629.30650906503, (
                449.2404425668266, 2466.0488041744925, 1793.9327354944776,
                426.11120285434964, 0.014849472889809845)),
            "claim_expenses": (5512.699588587306, 18.01492782205961, (
                1.0526047281688002, 2.5013645703237093, 7.2270870371707, 14.349627293645858,
                0.0071140192109318936)),
            "expenses": (235751.93847901968, 601.2954141646164, (
                601.2954141646164, 391.9029356741011, 271.32836912995026, 66.78968219637183,
                0.0005206101159412576)),
            "commissions": (46693.95039391342, 4591.668711622613, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1564507.2130291122, 279619.9774781787, (
                -1314.7396435018118, -3473.2991656358927, -3842.1132640014416,
                -4029.3007566873803, -1.8009889049496561)),
        },
        "result_pols": {
            "pols_if": (288.3302959438374, 0.9019431212469247, (
                0.9019431212469247, 0.48659055401860357, 0.2788523184882807,
                0.05681752744775225, 3.6658902106113137e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (269.20857086716575, 0.8929236900344554, (
                0.8929236900344554, 0.44450886355861463, 0.2599085832464501,
                0.05403290326273253, 3.557009605465947e-07)),
            "pols_apl": (19.170191794882548, 0.06555620870299741, (
                0.009019431212469245, 0.04208169045998895, 0.018943735241830573,
                0.0027846241850197203, 0.0)),
            "pols_death": (0.2756349794293653, 0.0009007463911029806, (
                5.263023640844001e-05, 0.00012506822851618546, 0.000361354351858535,
                0.0007174813646822929, 3.557009605465947e-07)),
            "pols_lapse": (0.5849150702507754, 0.10156390878188855, (
                0.0015171083728399775, 0.0008183042940866344, 0.0004684615013273463,
                9.436827472698304e-05, 0.0)),
            "pols_lapse_spike": (0.10043569657464456, 0.10043569657464456, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.041393071566783825, 0.008382036009722732, (
                0.0, 0.0, 0.0, 0.0, 1.0888060514536688e-08)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.57612000000005, 1.0, (
                0.0007, 0.00308, 0.01544, 0.14144, 1.0)),
            "mort_rate_mth": (13.454703405651294, 1.0, (
                5.83520569852336e-05, 0.0002570297090300766, 0.0012958628202107692,
                0.012627817451966172, 1.0)),
            "lapse_rate": (18.379999999999995, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.5458890059676684, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 782, "months": (0, 195, 390, 585, 781),
        "result_cf": {
            "pols_if": (179.71509636608505, 0.6868475678532926, (
                0.6868475678532926, 0.3896870099280039, 0.2171771844103231,
                0.03127186321246918, 3.6658902106113137e-07)),
            "premiums": (108483.88517576721, 108483.88517576721, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1309470.459517802, 4430.119060960457, (
                426.6034010917925, 1041.8948329214231, 2701.3008642172376, 2713.7098131535,
                1.7785048027329733)),
            "claims_lapse": (1294526.3773739086, 278629.30650906503, (
                2113.4744913993945, 2210.430876899174, 1489.3869168921374,
                238.2856939209015, 0.014849472889809845)),
            "claim_expenses": (5331.875768486326, 18.01492782205961, (
                1.7297638464593428, 4.253840073443758, 11.003650262196617,
                10.998886323346373, 0.0071140192109318936)),
            "expenses": (142503.79280561555, 457.8983785688617, (
                457.8983785688617, 304.62577736383116, 199.07049686306857,
                33.611542245907835, 0.00046663519449784347)),
            "commissions": (3254.5165552730164, 3254.5165552730164, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2646603.1368453186, 279567.7334379578, (
                -2999.7060349065077, -3561.2053272578723, -4400.76192823464,
                -2996.605935643656, -1.8009349300282127)),
        },
        "result_pols": {
            "pols_if": (179.71509636608505, 0.6868475678532926, (
                0.6868475678532926, 0.3896870099280039, 0.2171771844103231,
                0.03127186321246918, 3.6658902106113137e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (166.06447954591204, 0.6274470996261732, (
                0.6274470996261732, 0.35958162089854584, 0.20446800802511952,
                0.03003962702716367, 3.557009605465947e-07)),
            "pols_apl": (13.6388895648272, 0.06555620870299741, (
                0.05940046822711945, 0.030105389029458085, 0.012709176385203583,
                0.0012322361853055054, 0.0)),
            "pols_death": (0.26659378842431625, 0.0009007463911029806, (
                8.648819232296714e-05, 0.0002126920036721879, 0.0005501825131098309,
                0.0005499443161673186, 3.557009605465947e-07)),
            "pols_lapse": (0.4022633963970868, 0.10156390878188855, (
                0.0011552300356630894, 0.0006551513233797397, 0.00036439749796369884,
                5.1678647077283366e-05, 0.0)),
            "pols_lapse_spike": (0.10043569657464456, 0.10043569657464456, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.017990383031889122, 0.005455645041304696, (
                0.0, 0.0, 0.0, 0.0, 1.0888060514536688e-08)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.43650999999998, 1.0, (
                0.00151, 0.00653, 0.02998, 0.19177, 1.0)),
            "mort_rate_mth": (13.443063442715633, 1.0, (
                0.00012592050459359072, 0.0005458021392898971, 0.002533334772727991,
                0.017585914610551145, 1.0)),
            "lapse_rate": (15.639999999999997, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.3154354762423468, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 781, "months": (0, 195, 390, 585, 780),
        "result_cf": {
            "pols_if": (184.63631930262568, 0.7137296454368018, (
                0.7137296454368018, 0.4007209804410311, 0.22288243561958693,
                0.03129297035937616, 3.7029194046578925e-07)),
            "premiums": (108483.88517576721, 108483.88517576721, (
                108483.88517576721, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1318481.8584271395, 4453.2550440908935, (
                465.84505075135587, 1052.1382141477, 2712.029936822472, 2674.982883938856,
                1.7785048027329733)),
            "claims_lapse": (1340626.1925965827, 288454.06432541204, (
                3063.991418098763, 2271.657476231209, 1517.7915328736815,
                237.60933739791275, 0.03344368254377893)),
            "claim_expenses": (5462.682500751902, 18.38070382824162, (
                1.9210114597663743, 4.3742873676611955, 11.292716487708146,
                11.006310093009942, 0.0071140192109318936)),
            "expenses": (146304.02295317623, 475.8197636245345, (
                475.8197636245345, 313.2512428253601, 204.30008484230564, 33.63422857435378,
                0.000471348681310953)),
            "commissions": (3254.5165552730164, 3254.5165552730164, (
                3254.5165552730164, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2705645.387857156, 289413.8970218559, (
                101221.79137655978, -3641.4212205719305, -4445.414271026167,
                -2957.232760004133, -1.819533853168995)),
        },
        "result_pols": {
            "pols_if": (184.63631930262568, 0.7137296454368018, (
                0.7137296454368018, 0.4007209804410311, 0.22288243561958693,
                0.03129297035937616, 3.7029194046578925e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (165.43703244628585, 0.6263127686083931, (
                0.6263127686083931, 0.35878082307291403, 0.20360694909965485,
                0.029461710409146528, 3.557009605465947e-07)),
            "pols_apl": (19.178544243593283, 0.08654270806012467, (
                0.08654270806012467, 0.041940157368117056, 0.019275486519932074,
                0.0018312599502296287, 0.0)),
            "pols_death": (0.27313412503759515, 0.0009190351914120811, (
                9.605057298831872e-05, 0.00021871436838305977, 0.0005646358243854073,
                0.0005503155046504971, 3.557009605465947e-07)),
            "pols_lapse": (0.4135897799665896, 0.1046727954804535, (
                0.0011884274869075244, 0.0006737019042294283, 0.0003739702312669458,
                5.1713527915319875e-05, 0.0)),
            "pols_lapse_spike": (0.10351004852591268, 0.10351004852591268, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.027005740432616703, 0.0071372964543680115, (
                0.0071372964543680115, 0.0, 0.0, 0.0, 1.459097991919459e-08)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.43499999999999, 1.0, (
                0.00163, 0.00653, 0.02998, 0.19177, 1.0)),
            "mort_rate_mth": (13.44293752221104, 1.0, (
                0.00013593491795749202, 0.0005458021392898971, 0.002533334772727991,
                0.017585914610551145, 1.0)),
            "lapse_rate": (15.619999999999997, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.3137533336896072, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 475, "months": (0, 118, 237, 355, 474),
        "result_cf": {
            "pols_if": (36.84232636186165, 0.3158159506278285, (
                0.3158159506278285, 0.20139909084491184, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (109707.37972060892, 1880.8505199552512, (
                1880.8505199552512, 657.337370520789, 0.0, 0.0, 0.0)),
            "claims_lapse": (41389.64394534284, 2101.1964191162765, (
                2101.1964191162765, 79.70837005172723, 0.0, 0.0, 0.0)),
            "claim_expenses": (1765.8084867957846, 17.361301463896794, (
                7.523402079821005, 15.089756849204068, 0.0, 0.0, 0.0)),
            "expenses": (25871.157141723845, 210.543967085219, (
                210.543967085219, 146.84481305939983, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-178733.9892944714, 4200.114308236568, (
                -4200.114308236568, -898.9803104811201, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (36.84232636186165, 0.3158159506278285, (
                0.3158159506278285, 0.20139909084491184, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (36.84232636186165, 0.3158159506278285, (
                0.3158159506278285, 0.20139909084491184, 0.0, 0.0, 0.0)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.08829042433978923, 0.0008680650731948397, (
                0.00037617010399105025, 0.0007544878424602035, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.06154632716170502, 0.0005306146776459789, (
                0.0005306146776459789, 0.00033751282468796233, 0.0, 0.0, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.16597919912633435, 0.16597919912633435, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (107.66956000000002, 1.0, (
                0.0142, 0.04404, 0.14144, 0.36537, 1.0)),
            "mort_rate_mth": (13.295279580772622, 1.0, (
                0.0011911054626697615, 0.0037462326135384583, 0.012627817451966172,
                0.03718381280485061, 1.0)),
            "lapse_rate": (9.5, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (0.7990177125512976, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 325, "months": (0, 81, 162, 243, 324),
        "result_cf": {
            "pols_if": (0.16597919912633435, 0.16597919912633435, (
                0.16597919912633435, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (110.65279941755622, 110.65279941755622, (
                110.65279941755622, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-110.65279941755622, 110.65279941755622, (
                -110.65279941755622, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.16597919912633435, 0.16597919912633435, (
                0.16597919912633435, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (0.16597919912633435, 0.16597919912633435, (
                0.16597919912633435, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.16597919912633435, 0.16597919912633435, (
                0.16597919912633435, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (103.06624, 1.0, (
                0.06379, 0.12693, 0.25739, 0.46263, 1.0)),
            "mort_rate_mth": (12.905120135751858, 1.0, (
                0.00547789702814605, 0.011247892664802417, 0.02449372784832171,
                0.05043918447178286, 1.0)),
            "lapse_rate": (6.5, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (0.5466963296403615, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 709, "months": (0, 177, 354, 531, 708),
        "result_cf": {
            "pols_if": (230.597772938785, 0.7954436221110471, (
                0.7954436221110471, 0.5567701334159809, 0.32390182536804857,
                0.04251828854363717, 3.601229383183983e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1918899.8526529996, 7371.886415445436, (
                792.3430582807295, 1353.8353953348342, 4756.233748181559, 4379.508950247292,
                1.6927625788831582)),
            "claims_lapse": (1358302.32223451, 3841.6777451455173, (
                3841.6777451455173, 3243.584424631226, 2216.8372118107695, 313.363625716508,
                0.0)),
            "claim_expenses": (8164.640002050024, 31.366305351944334, (
                3.3713045628939042, 5.760372856175756, 20.237083381821368,
                18.634174115490552, 0.007202458766367966)),
            "expenses": (180385.2637591648, 530.2957480740314, (
                530.2957480740314, 426.66194070836053, 288.16549438724263,
                43.916221034281456, 0.00043183772483183764)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3465752.0786487246, 8914.081743277487, (
                -5167.687856063172, -5029.842133530597, -7281.473537761392,
                -4755.422971113571, -1.700396875374358)),
        },
        "result_pols": {
            "pols_if": (230.597772938785, 0.7954436221110471, (
                0.7954436221110471, 0.5567701334159809, 0.32390182536804857,
                0.04251828854363717, 3.601229383183983e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (230.597772938785, 0.7954436221110471, (
                0.7954436221110471, 0.5567701334159809, 0.32390182536804857,
                0.04251828854363717, 3.601229383183983e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.40823200010250127, 0.0015683152675972168, (
                0.00016856522814469522, 0.0002880186428087878, 0.0010118541690910684,
                0.0009317087057745275, 3.601229383183983e-07)),
            "pols_lapse": (0.38721162200854603, 0.0013377660143151153, (
                0.0013377660143151153, 0.0009360822450984603, 0.0005431469604066218,
                6.995455556817037e-05, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (110.89132, 1.0, (
                0.00254, 0.00619, 0.03685, 0.23347, 1.0)),
            "mort_rate_mth": (13.912236698066318, 1.0, (
                0.00021191348256377474, 0.0005173026093222566, 0.003123953277945568,
                0.02191312815468338, 1.0)),
            "lapse_rate": (14.179999999999998, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.192639069892358, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 702, "months": (0, 175, 350, 525, 701),
        "result_cf": {
            "pols_if": (225.0612008900907, 0.7849590180218919, (
                0.7849590180218919, 0.550627525702383, 0.31925918207882265,
                0.041516625282294474, 3.601229383183983e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1913384.8616372799, 7371.886415445436, (
                781.8993221843652, 1453.8932969308134, 4688.0603235091485,
                4276.334684103395, 1.6927625788831582)),
            "claims_lapse": (1331475.6750983568, 3819.9600325581396, (
                3819.9600325581396, 3224.203948233845, 2190.0621917698913,
                306.0762330885809, 0.0)),
            "claim_expenses": (8141.174516763944, 31.366305351944334, (
                3.326867983577199, 6.1861046861940086, 19.94701536738718, 18.19518260721774,
                0.007202458766367966)),
            "expenses": (175679.14755870553, 523.3060120145946, (
                523.3060120145946, 421.95476126248366, 284.03507740924874, 42.4570541649389,
                0.00042756210379389864)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3428680.8588111065, 8912.275523923716, (
                -5128.492234740676, -5106.238111113336, -7182.104608055675,
                -4643.063153964134, -1.70039259975332)),
        },
        "result_pols": {
            "pols_if": (225.0612008900907, 0.7849590180218919, (
                0.7849590180218919, 0.550627525702383, 0.31925918207882265,
                0.041516625282294474, 3.601229383183983e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (225.0612008900907, 0.7849590180218919, (
                0.7849590180218919, 0.550627525702383, 0.31925918207882265,
                0.041516625282294474, 3.601229383183983e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.40705872583819724, 0.0015683152675972168, (
                0.00016634339917885995, 0.00030930523430970045, 0.000997350768369359,
                0.0009097591303608869, 3.601229383183983e-07)),
            "pols_lapse": (0.37790029218369486, 0.0013201331530611684, (
                0.0013201331530611684, 0.0009257136961972645, 0.0005353617693601375,
                6.830653748756777e-05, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (110.87354, 1.0, (
                0.00254, 0.00672, 0.03685, 0.23347, 1.0)),
            "mort_rate_mth": (13.910753303688372, 1.0, (
                0.00021191348256377474, 0.0005617322416185955, 0.003123953277945568,
                0.02191312815468338, 1.0)),
            "lapse_rate": (14.04, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.1808640720231809, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 530, "months": (0, 132, 264, 396, 529),
        "result_cf": {
            "pols_if": (150.58367323186366, 0.8495732090744704, (
                0.8495732090744704, 0.49471452185564896, 0.22258126553371793,
                0.022962094799544235, 1.4334643013639938e-05)),
            "premiums": (932527.0505676882, 197726.08170061748, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1464770.4643153667, 5591.299656288548, (
                1683.2645518744448, 2801.088908387973, 5039.322968790364,
                1711.9979879609705, 43.003929040919814)),
            "claims_lapse": (804324.823773175, 262919.0089802744, (
                1124.1834343351982, 2109.048500812326, 1026.6664957488115,
                108.77997435972475, 0.0)),
            "claim_expenses": (9765.13642876911, 37.27533104192366, (
                11.221763679162965, 18.67392605591982, 33.59548645860242,
                11.413319919739804, 0.2866928602727988)),
            "expenses": (111209.12941971915, 566.3821393829802, (
                566.3821393829802, 367.95822178000964, 184.70028752883317,
                21.258155590815026, 0.014805942868289266)),
            "commissions": (27975.811517030645, 5931.782451018524, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (79917.65281526382, 21743.840292033507, (
                11934.00889351679, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1565435.9677016363, 265846.51292847487, (
                -15319.060782788576, -5296.769557036228, -6284.285238526612,
                -1853.44943783125, -43.30542784406091)),
        },
        "result_pols": {
            "pols_if": (150.58367323186366, 0.8495732090744704, (
                0.8495732090744704, 0.49471452185564896, 0.22258126553371793,
                0.022962094799544235, 1.4334643013639938e-05)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (150.58367323186366, 0.8495732090744704, (
                0.8495732090744704, 0.49471452185564896, 0.22258126553371793,
                0.022962094799544235, 1.4334643013639938e-05)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.4882568214384556, 0.0018637665520961828, (
                0.0005610881839581483, 0.000933696302795991, 0.0016797743229301212,
                0.0005706659959869902, 1.4334643013639938e-05)),
            "pols_lapse": (0.3613163876360149, 0.11005705820262784, (
                0.001428159416341606, 0.0008306097383893303, 0.0003715877983292932,
                3.766557520710221e-05, 0.0)),
            "pols_lapse_spike": (0.10883450072087297, 0.10883450072087297, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (92.22109049999999, 1.0, (
                0.007896499999999999, 0.0224145, 0.0868955, 0.260661, 1.0)),
            "mort_rate_mth": (10.689708542958245, 1.0, (
                0.0006604353550289099, 0.0018873436326343196, 0.00754679114121426,
                0.024852523298454332, 1.0)),
            "lapse_rate": (10.6, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (0.8915355529519742, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 771, "months": (0, 192, 385, 577, 770),
        "result_cf": {
            "pols_if": (178.2199462088278, 0.7079401439168993, (
                0.7079401439168993, 0.41343929744753305, 0.16773658440410327,
                0.014721762521994891, 1.0507225388396298e-07)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (988527.6570616598, 2892.3633049892555, (
                481.168926910794, 1128.280265066878, 2124.664609647692, 1294.4782931430711,
                0.5253612694198149)),
            "claims_lapse": (1850374.035945531, 4516.384798758772, (
                2425.7861955081685, 4350.048114535267, 2744.5913879347827,
                305.4017616631588, 0.0)),
            "claim_expenses": (3954.1106282466385, 11.569453219957023, (
                1.924675707643176, 4.513121060267513, 8.49865843859077, 5.177913172572285,
                0.0021014450776792597)),
            "expenses": (137848.35305960552, 471.9600959445995, (
                471.9600959445995, 323.1933941061562, 153.75190211671094,
                15.823206298272359, 0.00013242339300527137)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2980704.1566950423, 5891.603718325358, (
                -3380.839894071205, -5806.034894768569, -5031.506558137777,
                -1620.8811742770747, -0.5275951378904994)),
        },
        "result_pols": {
            "pols_if": (178.2199462088278, 0.7079401439168993, (
                0.7079401439168993, 0.41343929744753305, 0.16773658440410327,
                0.014721762521994891, 1.0507225388396298e-07)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (178.2199462088278, 0.7079401439168993, (
                0.7079401439168993, 0.41343929744753305, 0.16773658440410327,
                0.014721762521994891, 1.0507225388396298e-07)),
            "pols_apl": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.19770553141233196, 0.0005784726609978511, (
                9.62337853821588e-05, 0.0002256560530133756, 0.00042493292192953845,
                0.00025889565862861425, 1.0507225388396298e-07)),
            "pols_lapse": (0.5102346125045687, 0.0014672620628042713, (
                0.0011906943619297919, 0.0012129464148985798, 0.0006424252559575121,
                6.447093574516248e-05, 0.0)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.4187, 1.0, (
                0.00163, 0.00653, 0.02998, 0.19177, 1.0)),
            "mort_rate_mth": (13.441578173031463, 1.0, (
                0.00013593491795749202, 0.0005458021392898971, 0.002533334772727991,
                0.017585914610551145, 1.0)),
            "lapse_rate": (33.22306363237396, 0.05510534862019187, (
                0.02, 0.034661608540258564, 0.045115600841835544, 0.05220005467196392,
                0.04884656956850921)),
            "lapse_rate_mth": (2.827763474372921, 0.004712348358578811, (
                0.001682142552739574, 0.002935397802466322, 0.0038396922764578623,
                0.004457687148352596, 0.004164628246369206)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (4.135777050790357e-07, 4.135777050790357e-07, (
                4.135777050790357e-07,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_death": (2.0678885253951784, 2.0678885253951784, (
                2.0678885253951784,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claim_expenses": (0.008271554101580715, 0.008271554101580715, (
                0.008271554101580715,)),
            "expenses": (0.00027571847005269045, 0.00027571847005269045, (
                0.00027571847005269045,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "dividends": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-2.0764357979668118, 2.0764357979668118, (
                -2.0764357979668118,)),
        },
        "result_pols": {
            "pols_if": (4.135777050790357e-07, 4.135777050790357e-07, (
                4.135777050790357e-07,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_if_pay": (4.135777050790357e-07, 4.135777050790357e-07, (
                4.135777050790357e-07,)),
            "pols_apl": (0.0, 0.0, (
                0.0,)),
            "pols_death": (4.135777050790357e-07, 4.135777050790357e-07, (
                4.135777050790357e-07,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_lapse_spike": (0.0, 0.0, (
                0.0,)),
            "pols_apl_exit": (0.0, 0.0, (
                0.0,)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (1.0, 1.0, (
                1.0,)),
            "mort_rate_mth": (1.0, 1.0, (
                1.0,)),
            "lapse_rate": (0.02, 0.02, (
                0.02,)),
            "lapse_rate_mth": (0.001682142552739574, 0.001682142552739574, (
                0.001682142552739574,)),
            "lapse_spike_rate": (0.0, 0.0, (
                0.0,)),
        },
    },
    23: {"rows": 962, "months": (0, 240, 480, 720, 961),
        "result_cf": {
            "pols_if": (324.78950923634085, 1.0, (
                0.0, 0.5385832144316713, 0.3064143874386348, 0.06782009709888139,
                3.7029194046578925e-07)),
            "premiums": (2052049.9189913983, 173210.4, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1372776.7384667355, 4453.2550440908935, (
                0.0, 509.9190680897136, 1610.8454209278843, 3686.3780859122153,
                1.7785048027329733)),
            "claims_lapse": (1622806.3285752337, 288454.06432541204, (
                0.0, 2623.939875454377, 1925.5145632412166, 506.12736127051056,
                0.03344368254377893)),
            "claim_expenses": (5682.431778118538, 18.38070382824162, (
                0.0, 2.120722203232387, 6.704710590342357, 15.256663453693912,
                0.0071140192109318936)),
            "expenses": (320475.428779034, 50673.333333333336, (
                0.0, 438.1159159551237, 304.13951260468906, 82.1390309972226,
                0.0005472211861566036)),
            "commissions": (213829.18556974197, 157464.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "dividends": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1483520.1941774655, 289488.8275457466, (
                0.0, -3574.095581702447, -3847.204207364133, -4289.901141633643,
                -1.8196097256738406)),
        },
        "result_pols": {
            "pols_if": (324.78950923634085, 1.0, (
                0.0, 0.5385832144316713, 0.3064143874386348, 0.06782009709888139,
                3.7029194046578925e-07)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (297.40807728813013, 1.0, (
                0.0, 0.47261809329815274, 0.27711567952430427, 0.06321276239755472,
                3.557009605465947e-07)),
            "pols_apl": (27.46289772675103, 0.08933579176843641, (
                0.0, 0.06596512113351856, 0.029298707914330507, 0.004607334701326663, 0.0)),
            "pols_death": (0.28412158890592687, 0.0009190351914120811, (
                0.0, 0.00010603611016161935, 0.00033523552951711784, 0.0007628331726846956,
                3.557009605465947e-07)),
            "pols_lapse": (0.6788726706614564, 0.1046727954804535, (
                0.0, 0.0009057953753337472, 0.000514868765932767, 0.00011279987712054386,
                0.0)),
            "pols_lapse_spike": (0.10351004852591268, 0.10351004852591268, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_apl_exit": (0.0370057404326167, 0.01, (
                0.0, 0.0, 0.0, 0.0, 1.459097991919459e-08)),
            "pols_loan_exit": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (109.59676000000002, 1.0, (
                0.0, 0.00236, 0.01305, 0.12693, 1.0)),
            "mort_rate_mth": (13.456423948327403, 1.0, (
                0.0, 0.0001968797157436697, 0.0010940593629411577, 0.011247892664802417,
                1.0)),
            "lapse_rate": (19.34, 0.04, (
                0.0, 0.02, 0.02, 0.02, 0.02)),
            "lapse_rate_mth": (1.6271550830371568, 0.003396053198917559, (
                0.0, 0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574)),
            "lapse_spike_rate": (0.15, 0.15, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: WholeLife_JP_SEC


# ---------------------------------------------------------------------------
# Compiled (JPLIB-SEC-PLAN.md J2, the C step, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_jp CI job, which sets JPLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_jp.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is
# WholeLife's own: the comparison on the splice grid, at the contract's extremes, where the
# cap on mortality binds, on histories under References of their own, on keys written as
# floats and on tables longer than the contract; the 2-D caches' unpickling; the checks on
# residuals that are not a number; the refusals; the deepest calls on a 1 MiB stack; a
# Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _whole_life_c4_also, the spec's
# c4_also, which the conventions' C4 passes on the committed points: every cell of a code at
# every code it takes, in every month of the frame and the month after it, the count at
# AFT_DECR, which no swept cell reads, among them, and the two cells no formula reads, the
# premiums paid by an anniversary and a cohort's advances (UKLIB-SEC-PLAN.md, M15).
# test_the_c4_comparisons_ask_every_code_on_every_row, which needs no compiler, holds it to
# the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (jp_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A WholeLife row runs up to 1,297 months, its APL cohorts
# a value for each month and entry anniversary a cohort is in force at, up to 44 in force
# at once and 99 entry anniversaries on variant 11, so a row holds several times what one
# of Term's or IncomeTerm's twenty did (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*: a
# longer frame or a larger grid lowers this before a runner's 7 GB nears); the shard's peak
# is measured in the record.  So every compiled comparison of more than one row goes
# through _chunked_mismatches, C4_CHUNK rows at a time, and the rows at the contract's
# extremes one at a time; and the grid's table is generated, its S closed and its points
# released, before the first chunk (_compiled_grid), so that no chunk holds S.
C4_CHUNK = 8


def _chunked_mismatches(build, root, table, cohorts, *, refs=None, edits=None,
                        size=C4_CHUNK):
    """C4 on the rows of ``table``, ``size`` at a time: each chunk beside the build in a
    directory of its own under ``root``, with its points' APL cohorts out of ``cohorts`` and
    the other inputs changed by ``edits``, compared under ``refs`` with the model's
    ``also`` (``jp_sec_support.compiled_mismatches``), and removed, and collected, before
    the next, so that no comparison holds more than a chunk's values.  The mismatches, each
    naming the chunk's first row."""
    found = []
    for start in range(0, len(table), size):
        chunk = table.iloc[start:start + size]
        case = compiled_case(
            build, root / f"chunk{start}", model_points=chunk,
            edits={**(edits or {}), COHORT: cohorts[cohorts["point_id"].isin(chunk.index)]})
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=refs, also=_whole_life_c4_also)]
        shutil.rmtree(case.parent)
        gc.collect()
    return found


def _compiled_grid(tmp_path):
    """The splice grid this run selects, built from S as ``spliced`` builds it, S closed
    and its points released before any comparison: ``(table, cohorts)``, the generated SEC
    table, indexed by ``point_id``, and its APL cohorts."""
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
    return table.set_index("point_id"), companions[COHORT]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the
    others return (sample_sec.py).  What the compiled model computes on them is held
    here: the splice grid's rows, S's points and its variants as twins, restated in force
    at T2's months and issued later, the 終身払 APL point at the longest cover, the APL with
    a conversion and with a loan that outgrows its value, a paying count of 0 beside
    cohorts in force, mortality past its cap and dynamic surrender with the APL among them,
    under the splice's References (:data:`SPLICED_REFS`).  The grid is the one this run
    selects, the core by default and the full grid under ``JPLIB_SEC_FULL=1``, and the test
    carries no ``sec_full`` mark, since a skipped compile test fails the cython_jp job.  The
    grid's table is generated first, its S released (:func:`_compiled_grid`); it then goes
    beside the build :data:`C4_CHUNK` rows at a time, each chunk with its points' APL
    cohorts, modelx sweeps every point fully, and the compiled model must agree at every
    argument modelx caches, identically on x86-64 and to 1e-12 relative elsewhere, with
    every raise and every ``Data`` array (``jp_sec_support.compiled_mismatches``).
    """
    build = sec_build(SEC)
    table, cohorts = _compiled_grid(tmp_path / "grid")
    found = _chunked_mismatches(build, tmp_path / "chunks", table, cohorts,
                                refs=SPLICED_REFS)
    assert not found, _mismatch_lines(found)


# The contract's extremes (product-spec.md, held by proj_len() and Data): the longest
# cover, a female issued at issue_age_min, 15, to the female terminal age, 113, the
# shipped table's and omega_age_max, with the APL on, S point 5 so changed, as the
# cold-depth test's rows are (_longest_rows), 終身払, so that cohorts enter at every
# anniversary to 98: issued at the valuation date, issued future_horizon_mth, 120 months,
# after it, and restated in force in its last covered month, 1,176, carrying 98 cohorts;
# and 歳満了 to 80 issued 120 months on.
EXTREME_POINT = 5
EXTREME_CHANGES = {"sex": "F", "issue_age": YOUNGEST, "prem_term": 0,
                   "premium_annual": 39527, "policy_id": "WL-JP-7001"}


def _contract_extremes(tmp_path):
    """The rows at the contract's extremes and their APL cohorts, built by the generator.

    :data:`EXTREME_POINT` changed by :data:`EXTREME_CHANGES` in a copy of S's table, and
    the same paying to 80, ``prem_term`` 65, as point 2 of the copy: the 終身払 twin issued
    at the valuation date, the same issued ``future_horizon_mth``, 120 months, after it,
    and the same restated in force in its last covered month, 1,176, opened with S's state
    there and 98 cohorts; and the 歳満了 one issued 120 months on.  So ``t`` reaches 1,298,
    the cohorts' month 1,297 at their entry anniversary 98, the elapsed month ``u`` 1,177,
    the anniversary ``d`` 99, a cohort's test and loan at anniversary 98 for the cohort
    entering there, ``s`` 98, and the attained age ``y`` 114, ``omega + 1``, the furthest
    ``spec_sec.py`` sizes for.  S's tables serve.  Returns ``(rows, cohorts)``.
    """
    table = _s_table()
    row = table.loc[[EXTREME_POINT]].assign(**EXTREME_CHANGES)
    other = row.assign(prem_term=65, policy_id="WL-JP-7002")
    row.index, other.index = pd.Index([1], name="point_id"), pd.Index([2], name="point_id")
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=pd.concat([row, other])),
                      name=_name("extremes_s"))
    try:
        last = _point(s, 1).proj_len() - 1
        spec = dataclasses.replace(SPEC, derived=((1, last),), future=((1, 120), (2, 120)))
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    return rows, companions[COHORT]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_contract_extremes(
        sec_build, tmp_path):
    """C4 where the caches end: the contract's longest cover, every cell compiled.

    The rows of :func:`_contract_extremes`, the longest cover from the youngest issue age
    to the latest terminal age, 終身払 with the APL on, issued now and 120 months on and in
    force in its last covered month, and 歳満了 issued 120 months on, read every cache as
    far as ``spec_sec.py`` sizes it for: ``t`` to 1,298, the roll-forward's month after
    the month after the 1,297-month frame; the cohorts' ``(t, s)`` to 1,297 by 98, those
    carried into the month after the frame; the elapsed month ``u`` to 1,177, the end of
    the last month of cover; the anniversary ``d`` to 99, the value at the end of cover; a
    cohort's ``(d, s)`` to 98 by 98, the test of the cohort entering at the last
    anniversary; the entry anniversary ``s`` to 98; and the attained age ``y`` to 114,
    where the value construction reads ``A(omega + 1)``; and every timing and kind.  The
    reach is asserted in modelx first, each row released once read.  Then, a row at a time
    (:func:`_chunked_mismatches`), since each holds a value for every month and cohort of
    up to 98, modelx sweeps it fully, and the compiled model must agree everywhere.  A
    cache one too small for the contract raises
    ``IndexError`` compiled where modelx reads on, and fails here, though the spec check
    passes it, which holds the caches to the spec and not the spec to the contract; one the
    sample reaches the build raises to it, which the spec's derivation test alone sees.
    """
    build = sec_build(SEC)
    rows, cohorts = _contract_extremes(tmp_path / "rows")
    frames = rows["duration_mth"].map(lambda d: 1177 - d)
    assert frames.max() == 1297 and cohorts["s"].max() == 97, (frames, cohorts)
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows,
                           edits={COHORT: cohorts})
    model = mx.read_model(folder, name=_name("extremes"))
    try:
        reach = {"t": set(), "ts": set(), "u": set(), "d": set(), "ds": set(), "s": set(),
                 "y": set()}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _whole_life_c4_also(p)
            reach["t"] |= {args[0] for args in _cached_args(p.cells["pols_if_at"])}
            reach["ts"] |= set(_cached_args(p.cells["pols_apl_in"]))
            reach["u"] |= {args[0] for args in _cached_args(p.cells["cv_at_m"])}
            reach["d"] |= {args[0] for args in _cached_args(p.cells["loan_pp"])}
            reach["ds"] |= set(_cached_args(p.cells["apl_fires"]))
            reach["s"] |= {args[0] for args in _cached_args(p.cells["apl_fail_year"])}
            reach["y"] |= {args[0] for args in _cached_args(p.cells["epv_death"])}
            _release(model, key)
        assert {name: max(args) for name, args in reach.items()} == {
            "t": 1298, "ts": (1297, 98), "u": 1177, "d": 99, "ds": (98, 98), "s": 98,
            "y": 114}, {name: max(args) for name, args in reach.items()}
    finally:
        _release_all(model)
        model.close()
    shutil.rmtree(folder.parent)
    gc.collect()
    found = _chunked_mismatches(build, tmp_path / "rows_c4", rows.set_index("point_id"),
                                cohorts, size=1)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_the_cap_binds(sec_build,
                                                                              tmp_path):
    """C4 where ``mort_rate`` caps the annual rate at 1: compiled, every cell is modelx's.

    The rows of the cap's test, :data:`CAPPED_POINT`'s twin, its row issued 12 months on,
    its row restated in force in the month before the cap and five months into the capped
    year, opened with one policy where S counts none, built by the generator from S under
    :data:`SPLICED_REFS`, go beside the build.  modelx sweeps them fully, and the compiled
    model must agree at every argument modelx caches, identically on x86-64 and to 1e-12
    relative elsewhere (``jp_sec_support.compiled_mismatches``, which reads
    ``exact_here()``).  No other compiled test reaches the side of ``min(..., 1.0)`` that
    returns the bound below the terminal age, where the monthly rate is exactly 1 and every
    policy in force dies.
    """
    build = sec_build(SEC)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants().loc[[CAPPED_POINT]]),
                      name=_name("capped_s"))
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        spec = dataclasses.replace(
            SPEC, derived=((CAPPED_POINT, CAPPED_MTH - 1), (CAPPED_POINT, CAPPED_MTH + 5)),
            future=((CAPPED_POINT, 12),))
        rows, companions = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    at = rows["source_mth"] == CAPPED_MTH + 5
    rows.loc[at, "policy_count"] = 1.0
    folder = compiled_case(build, tmp_path / "capped", model_points=rows,
                           edits={COHORT: companions[COHORT]})
    found = compiled_mismatches(build, folder, refs=SPLICED_REFS, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


# The loan rate the flip test runs at, the 約款's ceiling, at which the cohort the flip test
# carries fails its next test
# (test_a_test_made_before_the_valuation_month_is_not_made_again).
FLIP_RATE = 0.08


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_histories_of_their_own(
        sec_build, tmp_path):
    """C4 on the history tests' rows, under the References they set, and on the committed
    points under the flip test's loan rate.

    The K14 tests read their rows from S run under a Reference of its own and project them
    under another, so that each balance carried departs from what today's References give:
    the loan point valued mid-year at 500 and the suppressed APL point at 167, each read
    from S at a loan rate of 4%, :data:`HISTORY_RATE`, and projected at the shipped 2.75%;
    and the flip test's two rows of variant 11, at 42, mid-year after a test passed at
    anniversary 3, and on that anniversary, 36, read from S as shipped and projected at the
    約款's 8%, :data:`FLIP_RATE`, where that test fails, so that the first row carries a
    cohort its next test ends and the second makes the test at ``t = 0``.  Each set is built
    here as its test builds it (:func:`_restated_from`), and the committed points are
    compared under :data:`FLIP_RATE` too, every balance and search rolling at the ceiling.
    For each, modelx sweeps every row fully under the References, and the compiled model
    must agree at every argument modelx caches.  These are the S runs JPLIB-SEC-PLAN.md
    §6.3's *Record -- M3* left the C step: compared here under the References their tests
    set, the committed table unchanged.
    """
    build = sec_build(SEC)
    cases = []
    for tag, s_table, s_refs, rows, refs in (
            ("k14", _s_table().loc[[5, 7]], {"i_loan": HISTORY_RATE}, [(7, 500), (5, 167)],
             {}),
            ("flip", _s_table_with_variants().loc[[11]], {}, [(11, 42), (11, 36)],
             {"i_loan": FLIP_RATE})):
        s, folder = _restated_from(tmp_path / tag, tag, s_table, s_refs, rows)
        try:
            table = pd.read_csv(folder.parent / TABLE, index_col="point_id")
            held = pd.read_csv(folder.parent / COHORT)
        finally:
            _release_all(s)
            s.close()
        derived = table[table["row_kind"] == "derived"]
        assert len(derived) == 2 and (held["point_id"].isin(derived.index)).any(), tag
        cases.append((tag, derived, held, refs))
    cases.append(("committed at 8%", _committed(), _committed_cohorts(),
                  {"i_loan": FLIP_RATE}))
    found = []
    for tag, table, held, refs in cases:
        found += [f"{tag}: {line}" for line in _chunked_mismatches(
            build, tmp_path / f"{tag}_c4".replace(" ", "_"), table, held, refs=refs)]
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the premium term, the years, the amounts and the module
# flags.  And the assumption tables' keys.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "sum_assured", "prem_term",
                 "premium_annual", "pua_year", "pol_loan_year", "low_cv", "apl_elected",
                 "dyn_lapse")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                        tmp_path):
    """C4 on keys written as floats: the compiled model reads 60.0 as 60, as modelx does.

    The committed table with its labels written ``1.0`` to ``23.0`` and its whole numbers
    as floats (:data:`FLOAT_COLUMNS`), the APL cohorts' labels and entry anniversaries as
    floats, and the two assumption tables' keys as floats (:data:`FLOAT_KEYS`).  ``Data``
    reads each by value, so first, in seconds, modelx's ``Data`` on the floats is held to
    its ``Data`` on the same rows as written: every array of the same dtype and values, and
    every check of the same type, so that a key read as a float fails here, naming its
    cell, and not in the compiled sweep.  Then, :data:`C4_CHUNK` points at a time
    (:func:`_chunked_mismatches`), modelx sweeps every point, and the compiled model must
    agree everywhere, every ``Data`` array included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    cohorts = _committed_cohorts()
    cohorts = cohorts.assign(point_id=cohorts["point_id"].astype(float),
                             s=cohorts["s"].astype(float))
    folder = compiled_case(build, tmp_path / "floats", model_points=floats,
                           edits={**FLOAT_KEYS, COHORT: cohorts})
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    assert all(pd.read_csv(folder.parent / COHORT)[c].dtype == float
               for c in ("point_id", "s"))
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
    found = _chunked_mismatches(build, tmp_path / "floats_c4", floats, cohorts,
                                edits=FLOAT_KEYS)
    assert not found, _mismatch_lines(found)


# The assumption tables longer than any contract reads: the mortality table from age 0 for
# each sex, its rates below 15 the table's first, and the lapse table to policy year 120,
# its later years at the last rate.  Each is an input's keys, which the compiled model reads
# through Data's arrays, sized from the file, and through no cache sized from the contract:
# so the arrays grow with the tables, the frames read the same rates, and nothing reads
# past a cache (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*: a lookup an input keys
# reads its table, not a cache, and a case holds it).  The terminal ages stay the table's,
# which omega_age_max bounds.
def _long_mortality(table):
    rows = []
    for sex, group in table.groupby("sex", sort=False):
        group = group.set_index("age")
        for age in range(0, int(group.index.max()) + 1):
            near = group.loc[max(age, group.index.min())]
            rows.append({"sex": sex, "age": age, "mort_rate": near["mort_rate"],
                         "provenance": near["provenance"]})
    return pd.DataFrame(rows, columns=table.columns)


def _long_lapse(table):
    last = table.iloc[[-1]]
    more = pd.concat([last] * (120 - int(last["policy_year"].iloc[0])), ignore_index=True)
    more["policy_year"] = range(int(last["policy_year"].iloc[0]) + 1, 121)
    return pd.concat([table, more], ignore_index=True)


LONG_TABLES = {MORT: _long_mortality, LAPSE: _long_lapse}


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_tables_past_the_contract(
        sec_build, tmp_path):
    """C4 where an input's keys run past every cache: the mortality table from age 0 and
    the lapse table to policy year 120 (:data:`LONG_TABLES`).

    The tables are inputs the contract does not bound, but for the terminal ages, which
    ``omega_age_max`` does, and the model reads them through ``Data``'s arrays, which
    ``Data`` sizes from each file, never through a cache sized from the contract:
    ``mort_rate_at_age`` at the sex's row and the attained age, and ``lapse_rate_base`` at
    the policy year.  So first, in modelx, the arrays are as the files are, ages 0 to 113
    and years 0 to 120, and the committed points project as on the shipped tables, the rates
    they read being the same, each point of both released once compared; then,
    :data:`C4_CHUNK` points at a time (:func:`_chunked_mismatches`), modelx sweeps every
    point fully, and the compiled model must agree everywhere, every ``Data`` array
    included.
    """
    build = sec_build(SEC)
    folder = _sec_inputs(tmp_path / "long", _committed(), edits=LONG_TABLES)
    model = mx.read_model(folder, name=_name("long"))
    shipped = mx.read_model(model_path(SEC), name=_name("shipped"))
    try:
        assert model.Data.mort_table_array().shape == (2, 114)
        assert model.Data.mort_age_first() == 0
        assert model.Data.lapse_table_array().shape == (121,)
        for key in point_keys(model):
            assert frame_mismatches(projection(shipped, key).result_cf(),
                                    projection(model, key).result_cf(), rtol=0,
                                    atol=0) == [], key
            _release(shipped, key)
            _release(model, key)
    finally:
        _release_all(shipped)
        shipped.close()
        _release_all(model)
        model.close()
    found = _chunked_mismatches(build, tmp_path / "long_c4", _committed(),
                                _committed_cohorts(), edits=LONG_TABLES)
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
    for their values, and another for their flags (``spec_sec.py``).  That is why the APL
    cohorts' cache of months takes an outer size of its own, 1,298 by 99, beside the
    timings' and kinds' 1,299 by 5, and the cohorts' loans and tests by anniversary their
    own, 99 by 99.  Were two outer sizes one, a cache would be read into a temporary of
    another's shape: gcc and clang refuse the build under
    ``-Werror=incompatible-pointer-types``, which the library's ``build_sec_cy.py`` passes
    on Linux and macOS, and the spec test holds the sizes, but MSVC, on the ``cython_jp``
    job's Windows legs, only warns, and the build would write 1,298 x 99 doubles into a
    1,299 by 5 temporary.  So this reads the generated C, which Cython writes alike for
    every compiler: in ``__pyx_unpickle__c_Projection__set_state``, every 2-D member of the
    compiled ``Projection``'s struct, values and flags, the caches ``spec_sec.py`` sizes in
    two dimensions among them, at its sizes (:func:`_two_d_caches`), is read through a 2-D
    temporary declared with the member's own shape, by a converter of that width called
    with that length (:func:`_unpickle_faults`), so that a 2-D cache added later is held
    too.  A layout this cannot read fails here, rather than passing unread.
    """
    build = sec_build(SEC)
    caches = _two_d_caches()
    assert set(caches) == {"pols_if_at", "claims", "pols_apl_in", "pols_if_apl",
                           "pols_apl_exit_at", "loan_apl_pp", "apl_fires"}, caches
    source = (build.package / "_mx_classes.c").read_text(encoding="utf-8", errors="replace")
    found = _unpickle_faults(source, caches)
    assert not found, found


# What makes a residual NaN on inputs the model accepts, compiled and in modelx alike, as
# (case, the References set, the table's edit, the cohorts' edit, the checks that must
# fail): a NaN maintenance expense, a Reference with no domain, which every month's
# net_cf reads, so that the cash-flow statement's residual is NaN in every month in
# cover; a NaN expense inflation, which no refusal reads either and whose power is NaN
# from month 12, where inflation_factor raises nothing, its base not finite (M22), so that
# the residual is NaN from there, as at stage E (M4's review, finding 4; Term's case), and
# an infinite one, whose power is infinite there, the expenses with it, and the residual
# an infinity less another (INFINITE_BASES, in modelx); and the suppressed APL point at
# 167 counting the largest finite float of paying policies beside a cohort counting as
# many, which Data accepts, each a number, zero or more, so that the count weighting a
# month passes the largest float and every residual of the count, an infinity less
# another, is NaN.  The other three checks hold per-policy values, which no accepted input
# makes NaN: their verdicts are compiled from the same formulas, which the modelx test
# holds against a residual made NaN at both ends of each check's range
# (test_a_check_fails_a_residual_that_is_not_a_number).
NAN_ROW = ("derived", 5, 167)
NAN_INPUTS = [
    ("a NaN maintenance expense", {"expense_maint": math.nan}, None, None,
     {"check_net_cf"}),
    ("a NaN expense inflation", {"inflation_rate": math.nan}, None, None,
     {"check_net_cf"}),
    ("an infinite expense inflation", {"inflation_rate": math.inf}, None, None,
     {"check_net_cf"}),
    ("counts past the largest float", {},
     lambda t: _set("policy_count", [_label(t, *NAN_ROW)], 1.7e308)(t),
     lambda c: _cohort_cell(_label(_committed(), *NAN_ROW), 5, "pols_apl_init",
                            lambda r: 1.7e308)(c),
     {"check_pols_roll_fwd", "check_decrement_sum", "check_net_cf"}),
]
CHECKS = ("check_pols_roll_fwd", "check_decrement_sum", "check_pol_val_roll_fwd",
          "check_reserve_identity", "check_loan_roll_fwd", "check_net_cf")


@pytest.mark.cython
@pytest.mark.parametrize("case, refs, edit, cohort_edit, failing", NAN_INPUTS,
                         ids=[c[0] for c in NAN_INPUTS])
def test_the_compiled_checks_fail_a_residual_that_is_not_a_number(case, refs, edit,
                                                                  cohort_edit, failing,
                                                                  sec_build, tmp_path):
    """Compiled, every check fails a residual that is not a number, as in modelx
    (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A check is ``all(abs(r) <= tol ...)``, which a NaN residual fails, since no comparison
    with NaN holds; written ``not abs(r) > tol``, it would pass it, in either engine.  On
    the inputs of :data:`NAN_INPUTS`, each accepted, the residuals named are NaN: on the
    suppressed APL point at 167 the checks of :data:`CHECKS` named must be False in modelx
    and the rest True, and the compiled model must return each verdict modelx returns.  And
    C4 compares every check and every residual of the point, NaN meeting NaN.
    """
    build = sec_build(SEC)
    table = edit(_committed()) if edit else _committed()
    cohorts = cohort_edit(_committed_cohorts()) if cohort_edit else _committed_cohorts()
    label = _label(_committed(), *NAN_ROW)
    folder = compiled_case(build, tmp_path / "nan", model_points=table.loc[[label]],
                           edits={COHORT: cohorts[cohorts["point_id"] == label]})
    model = mx.read_model(folder, name=_name("nan"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = projection(model, point_keys(model)[0])
        want = {check: p.cells[check]() for check in CHECKS}
    finally:
        _release_all(model)
        model.close()
    assert {check for check, ok in want.items() if not ok} == failing, want
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": refs, "calls": {0: [(check, ()) for check in CHECKS]}})
    assert got["exit"] == 0, got["stderr"]
    assert dict(zip(CHECKS, got["values"][0])) == {
        check: ("ok", ok) for check, ok in want.items()}, got["values"]
    found = compiled_mismatches(build, folder, refs=refs, also=_whole_life_c4_also)
    assert not found, _mismatch_lines(found)


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome compared with the compiled one
        return ("raised", _raised(err))


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the four files by absolute path, and whose References, Data's named "Data.<name>",
# are set before anything computes.  A refusal names a file by its Reference, so the
# child's names the path, and the test writes each path as the file's name (_named), as
# modelx, reading the files by name, writes it.
REFUSALS_CHILD = '''\\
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
CASE_FILES = {"model_point_file": TABLE, "apl_cohort_file": COHORT, "mort_table_file": MORT,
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


# Codes no cell takes, inside the caches spec_sec.py sizes, which claims refuses by its own
# formula, ValueError("invalid kind"), in both engines, as (call, arguments), on the anchor
# cell's twin: the kinds 3 and 4, inside the width the timings' 5 gives every cache of t and
# a code, in the first month and the last the cache holds.  Every timing inside its cache
# is a code pols_if_at takes.
CODES_IN_CACHE = [("claims", (0, 3)), ("claims", (0, 4)), ("claims", (1298, 3)),
                  ("claims", (1298, 4))]

# Projection's idx past the extract's last row, 23, and -1, beside the last row, 22, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(23, "point_id", ()), (23, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (22, "point_id", ()),
             (22, "proj_len", ()), (22, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (position, call, arguments, what modelx does), on the extract's twin of point
# 1, a point without the APL, and on its suppressed APL point at 167: a month either side
# of the t cache; a timing and a kind past their codes; a month past the cohorts' cache,
# on an APL point; an elapsed month past the u cache; an anniversary past the d cache; an
# entry anniversary past the s cache, and one below it, -1, in each of the cohort's three
# accessors, which modelx refuses as a cohort the point does not hold; an anniversary past
# the cohorts' loans' and tests' cache; and an attained age past the y cache.  modelx
# answers a month outside the frame with zero, refuses a code it does not take, a cohort a
# point does not hold and an age past the table, and computes a value, a test or a search
# at any anniversary.  None is a number modelx computes for a projection.
APL_AT = 13         # the position of the suppressed APL point at 167 in the table
NO_COHORT = (f"ValueError: point_id {EXTRACT_LABELS[APL_AT]}: apl_cohort_sec.csv holds no "
             f"cohort s = -1")
COMPILED_ONLY = [
    (0, "net_cf", (1299,), ("ok", 0.0)), (0, "net_cf", (-1,), ("ok", 0.0)),
    (0, "pols_if_at", (0, 5), ("raised", "ValueError: invalid timing")),
    (0, "claims", (0, 5), ("raised", "ValueError: invalid kind")),
    (APL_AT, "pols_apl_in", (1298, 0), ("ok", 0.0)),
    (0, "cv_at_m", (1178,), None), (0, "cv_pp", (100,), None),
    (APL_AT, "apl_fail_year", (99,), None),
    *[(APL_AT, cell, (-1,), ("raised", NO_COHORT)) for cell in COHORT_STATE],
    (APL_AT, "apl_fires", (99, 0), ("ok", False)),
    (0, "epv_death", (115,), ("ok", 0.0)),
]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    cohorts, the edits, the References, [(position, cell, arguments)], the Data cells to
    read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    with its cohorts relabelled with it, so that a refusal naming a point by ``idx + 1``
    names another; a case that edits the committed table or cohorts edits them first, by
    their own labels, and is then relabelled.  A position, not a label, since a table
    ``Data`` refuses has no keys to give: each is the row's place in the table written,
    ``Projection``'s ``idx``, which the test indexes ``Projection`` by in modelx too.  A
    case that sets an int Reference to a value the compiled model cannot hold as set is
    left out (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed, cohorts = _committed(), _committed_cohorts()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def keyed(edit=None):
        table = edit(cohorts.copy()) if edit is not None else cohorts
        if "point_id" not in table:          # a companion that lost the column
            return table
        return table.assign(point_id=table["point_id"].map(lambda p: relabel.get(p, p)))

    def at(point):
        return list(committed.index).index(point)

    every = list(committed.index)
    model = mx.read_model(model_path(SEC), name=_name("readers"))
    try:
        reading = {readers: [label for label in every if read(_point(model, label))]
                   for readers, read in REFERENCE_READERS.items()}
    finally:
        _release_all(model)
        model.close()
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), keyed(), None, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in MALFORMED_COHORT:
        cases.append((case, extract(), keyed(edit), None, {},
                      [(at(_label(committed, *APL_ROWS[3])), "result_cf", ())],
                      ("apl_cohort",)))
    for case, file, edit, cell, _, point in UNREADABLE:
        cases.append((case, extract(), keyed(), {file: edit}, {},
                      [(at(point), "result_cf", ())], (cell,)))
    for horizon, kind in HORIZONS:
        if kind is not None and _held_compiled({"Data.future_horizon_mth": horizon}):
            cases.append((f"a future horizon of {horizon}", extract(), keyed(), None,
                          {"Data.future_horizon_mth": horizon}, [(0, "result_cf", ())],
                          ("model_point_table",)))
    for case, edit, refs, point, _, _ in NOT_ISSUED:
        cases.append((case, extract(edit), keyed(), None, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, edits, refs, point, _, _ in TERMINAL_AGES:
        cases.append((case, extract(), keyed(), edits, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    for case, edit, cohort_edit, point, _ in SHORT_COHORT:
        cases.append((case, extract(edit), keyed(cohort_edit), None, {},
                      [(at(point), "result_cf", ()), (at(point), "pols_apl_init", (0,))],
                      ()))
    for case, edit, cohort_edit, point, message in HISTORY:
        if message is not None:
            cases.append((case, extract(edit), keyed(cohort_edit), None, {},
                          [(at(point), "result_cf", ()), (at(point), "proj_len", ())], ()))
    for case, ref, value, readers, outcome in REFERENCES:
        if outcome == "refused":
            cases.append((case, extract(), keyed(), None, {ref: value},
                          [(at(p), "result_cf", ()) for p in reading[readers]], ()))
    for case, ref, value in NONFINITE_DOMAINS:
        if _held_compiled({ref: value}):
            cases.append((case, extract(), keyed(), None, {ref: value},
                          [(at(p), cell, ()) for p in every
                           for cell in ("result_cf", "check_pol_val_roll_fwd")], ()))
    for ceiling, _ in LOAN_CEILINGS:
        cases.append((f"i_loan_max at {ceiling!r}", extract(), keyed(), None,
                      {"i_loan_max": ceiling},
                      [(at(p), "result_cf", ()) for p in reading["loan"]], ()))
    moved = _label(committed, "derived", 1, 948)
    cases.append(("past its cover", extract(_set("duration_mth", [moved], 949)), keyed(),
                  None, {}, [(at(moved), "result_cf", ()), (at(moved), "proj_len", ())],
                  ()))
    cut = {MORT: _dropped(lambda t: t["age"] < 31)}
    cases.append(("an age outside the mortality table, either side", extract(), keyed(),
                  cut, {},
                  [(at(1), "result_cf", ()), (at(1), "mort_rate_at_age", (30,)),
                   (at(10), "mort_rate_at_age", (110,))], ()))
    full, few = _label(committed, *APL_ROWS[3]), _label(committed, *APL_ROWS[2])
    cases.append(("a cohort the point does not hold", extract(), keyed(), None, {},
                  [(at(point), cell, (s,)) for point, s in ((full, 14), (few, 3))
                   for cell in COHORT_STATE]
                  + [(at(1), "pols_apl_init", (0,))], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), cohorts, None, {},
                          [(NOT_HELD_POINT - 1, cell, args)], ("point_id",)))
    cases.append(("a kind no cell takes, inside the caches", extract(), keyed(), None, {},
                  [(0, cell, args) for cell, args in CODES_IN_CACHE], ()))
    for case, edits, _, edit, _, row, cell, args in ZERO_DIVISORS:
        cases.append((case, extract(edit), keyed(), edits, {},
                      [(at(_label(committed, *row)), cell, args),
                       (at(_label(committed, "derived", 4, 115)), "proj_len", ()),
                       (at(_label(committed, "derived", 4, 115)), "result_cf", ())], ()))
    for case, refs, s_point, cell, args in OVERFLOWS:
        cases.append((case, extract(), keyed(), None, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    return cases


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each of the contract's bounds of NONFINITE_DOMAINS
# and Data's horizon at NaN and at either infinity, from HORIZONS, which modelx refuses by
# name on every point and a C long long cannot hold, so that each raises as it is set,
# before anything computes; and the horizon at 12.5 and -0.5, which modelx refuses as not
# whole and the compiled model truncates toward 0 as it is set, 12.5 to 12 and -0.5 to 0.
# The refusal test holds it to every value of an int Reference its cases leave out, and to
# no other.
UNHELD = [
    *[(ref, value, ("raised", "ValueError: cannot convert float NaN to integer"
                    if math.isnan(value) else
                    "OverflowError: cannot convert float infinity to integer"))
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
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
    of :data:`MALFORMED` and :data:`MALFORMED_COHORT`, refused by a projection and by the
    ``Data`` reader that checks the file; every case of :data:`UNREADABLE`, by a projection
    and by the ``Data`` cell that checks the table, so that a compiled ``Data`` cell refuses
    each value its modelx cell refuses; ``Data.future_horizon_mth`` moved past the future
    row, to 0 and below 0, written as an int and as a float (:data:`HORIZONS`); every case
    of :data:`NOT_ISSUED` and :data:`TERMINAL_AGES`, by ``result_cf`` and ``proj_len``,
    each bound written as a float among them; every case of :data:`SHORT_COHORT`, by
    ``result_cf`` and a cohort's accessor; every refused case of :data:`HISTORY`, by
    ``result_cf`` and ``proj_len``, each message whole; every Reference of
    :data:`REFERENCES` that is refused, by the frame on every point that reads it, each
    written as an int among them, and ``i_loan_max`` at each of :data:`LOAN_CEILINGS`;
    ``i_loan_max`` and each tolerance of :data:`NONFINITE_DOMAINS` not finite, on every
    point, by a report and by a check over the anniversaries, the bounds not finite held by
    :data:`UNHELD` instead; a point past its cover; an age below the mortality table and
    one past a male's terminal age; a cohort a point does not hold, past its last, in each
    of the cohorts' columns, on a point holding the cohorts' whole width and on one holding
    fewer, inside the width, and on a point that holds none; a label the vectors cannot
    hold, by ``Data.point_id`` (:data:`NOT_HELD`); and the kinds of :data:`CODES_IN_CACHE`,
    inside the caches, which ``claims`` refuses by its own formula.

    And every zero divisor of :data:`ZERO_DIVISORS`, which the model checks before it
    divides, so that compiled it raises Python's ``float division by zero`` as modelx does,
    where a division by a C double would raise Cython's words, on the conversion point's
    twin and through ``proj_len`` and the reports of the point carrying its conversion; and
    the power of :data:`OVERFLOWS` past the largest float: compiled, the cell calls Python's
    own power where C's gives an infinity, so that it raises the platform's
    ``OverflowError`` as modelx does, where it would carry an infinity on.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, a month past the
    cohorts' cache, an elapsed month past the ``u`` cache, an anniversary past the ``d``
    cache, an entry anniversary past the ``s`` cache and below it, in each of the cohort's
    three accessors, a cohort's anniversary past its loans' and tests' cache and an age past
    the ``y`` cache, each raising ``IndexError`` compiled, beside what modelx does.  And
    ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the last row
    raises ``IndexError`` in both engines, compared by its type, the words being each
    engine's own, and ``-1`` is the last row in both, its every outcome the last row's and
    modelx's, which a build without bounds checks, or without Python's negative indices,
    would part from.  And the int References of :data:`UNHELD`, set as the compiled model
    cannot hold them: NaN and the infinities, on which it raises as each is set, and the
    horizon that is not whole, which it truncates, as the Projection and ``Data``
    docstrings say: every value of an int Reference the cases above leave out, the horizons
    of :data:`HORIZONS` among them, and no other.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the four files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    cases = _refusal_cases()
    plain = len(cases)
    extract, cohorts = _extract()
    assert len(extract) == 23
    cases.append(("compiled only", extract, cohorts, None, {},
                  [(idx, cell, args) for idx, cell, args, _ in COMPILED_ONLY], ()))
    cases.append((IDX_CASE, extract, cohorts, None, {}, IDX_EDGES, ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (case, table, held, edits, refs, calls, data) in enumerate(cases):
        folder = temp_inputs(root / f"case{i:03d}", model_path(SEC), model_points=table,
                             model_point_file=TABLE, edits={**(edits or {}), COHORT: held})
        model = mx.read_model(folder, name=_name("refused"))
        try:
            for ref, value in refs.items():
                if ref.startswith("Data."):
                    setattr(model.Data, ref[len("Data."):], value)
                else:
                    setattr(model.Projection, ref, value)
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
                          capture_output=True, text=True, timeout=1800)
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
                *_, does = next(only)
                if does is not None and modelx_did != does:
                    found.append(f"{where}: modelx {modelx_did}, not {does}")
                if does is None and (modelx_did[0] != "ok" or type(modelx_did[1]) not in
                                     (int, float)):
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
              for refs in (*({ref: value} for _, ref, value in NONFINITE_DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *(refs for _, _, refs, *_ in TERMINAL_AGES),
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
STACK_KIB = (128, 192, 256, 320, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the two runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300


def _every_shape_rows(tmp_path):
    """The contract's longest cover, and each chain head on a row of its own.

    The rows of :func:`_longest_rows`, S point 5's twin made a female issued at 15 with the
    APL, 終身払 and to 80, each issued now and 120 months on, and the row whose first
    cohort lives to the end, each copied once for each of :data:`CHAIN_HEADS` and once for
    the APL cohort whose chain runs longest (:func:`_cohort_head`), under a label of its
    own, so that each head runs cold on an ItemSpace of its own: the paying cohort, the
    count before new business, the cumulative exits, ``net_cf`` over them, and the cohort's
    own chain.  Returns ``(rows, cohorts, heads)``, each head ``(label, cell, its timing or
    entry anniversary or None, the month it is called at, the month its chain starts at,
    the row's proj_len())``.
    """
    rows, cohorts, frames = _longest_rows()
    folder = _sec_inputs(tmp_path / "probe", rows, cohorts)
    top = int(_committed().index.max()) + 100
    copies, heads = [], []
    for label, months, entry, *_ in frames:
        s, opens, end = _cohort_head(folder, label, months - 1)
        for cell, arg, base, last in [*((cell, timing, entry, months - 1)
                                        for cell, timing in CHAIN_HEADS),
                                      ("pols_apl_in", s, opens, end)]:
            top += 1
            row = rows.loc[[label]]
            row.index = pd.Index([top], name="point_id")
            copies.append(row)
            heads.append((top, cell, arg, last, base, months))
    return pd.concat(copies), cohorts, heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_every_shape_rows`: the contract's longest cover, a female issued
    at 15 to her terminal year, 1,177 months, with the APL, 終身払 and paying to 80, issued
    now and 120 months on, frames of 1,177 and 1,297 months, and the 終身払 row issued 120
    months on whose first cohort lives to the end.  Each chain head of
    :data:`CHAIN_HEADS`, cold in the last month of the frame, and the APL cohort whose
    chain runs longest, cold from its last month in force, each on a row of its own, runs
    its chain one cell a month back to its base, as many cells deep and at most
    :data:`CHAIN_OVERHEAD` more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): the paying
    cohort, the count before new business, the cumulative exits and ``net_cf`` over them,
    1,176 cells back to ``t_entry()``, and the cohort's own chain back to its entry month,
    whose base reads the paying cohort's chain there, 1,175 cells on the row whose first
    cohort, entering at issue, is in force to the month before the terminal one, the
    deepest chain the contract admits.  Compiled each runs on the C stack, which the
    interpreter's recursion limit does not count.  1 MiB is the stack MSVC gives
    an executable's main thread unless the executable asks for more: a host that embeds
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
    rows, cohorts, heads = _every_shape_rows(tmp_path)
    folder = compiled_case(build, tmp_path / "longest", model_points=rows,
                           edits={COHORT: cohorts})
    model = mx.read_model(folder, name=_name("longest"))
    try:
        calls, want = {}, {}
        for label, cell, arg, last, base, months in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert proj.proj_len() == months, label
            if cell == "pols_apl_in":
                args = (last, arg)
            else:
                args = (last,) if arg is None else (last, _code(proj, arg))
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            # Each row's caches freed once its value is read: a row whose APL cohorts
            # enter at every anniversary holds a value for each month and each of up to
            # 98 cohorts, and the twenty-five together held 3.4 GB.
            del proj
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert {cell for _, cell, *_ in heads} == {cell for cell, _ in CHAIN_HEADS} | {
        "pols_apl_in"}
    assert max(last - base for _, cell, _, last, base, _ in heads
               if cell != "pols_apl_in") == 1176, heads
    assert max(last - base for _, cell, _, last, base, _ in heads
               if cell == "pols_apl_in") == 1175, heads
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
early = p[13]
values = [p.expenses(12), early.expenses(12)]
p.inflation_rate = 0.0
values += [p.expenses(12), early.expenses(12), p[16].expenses(12)]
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
    which moves ``expenses(12)`` on every point in cover then: the base ``Projection``, the
    anchor cell's twin at ``idx`` 0, the suppressed APL point in force 167 months at
    ``idx`` 13, made before, and the loan point in force 624 months at ``idx`` 16, made
    after, so that a modelx-cython that began to clear caches would be seen here, and the
    advice changed with it.  A compiled value meets modelx's as C4 holds it
    (:func:`_as_modelx`), and one the compiled model kept, its own value of before,
    identically.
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
        assert [label for label in model.Data.model_point_table().index[[0, 13, 16]]] == [
            _label(_committed(), *row) for row in (("twin", 1, 0), ("derived", 5, 167),
                                                   ("derived", 7, 624))]
        before = (p.expenses(12), projection(model, 13).expenses(12))
        p.inflation_rate = 0.0
        fresh = (p.expenses(12), projection(model, 13).expenses(12),
                 projection(model, 16).expenses(12))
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
    modelx's: point 14's description, the suppressed APL point in force with its cohorts
    carried, its first twelve rows and counts; point 19's, the conversion point after its
    conversion, its 払済保険金額 carried; and the block's lines for each point, its first
    twelve rows and its first twelve projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("14",), ("19",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "14", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr
